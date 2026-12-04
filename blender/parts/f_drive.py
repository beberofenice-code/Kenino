# Blender stage, part 6: the per-frame driver. Reads data/frames.json (exported from story.js),
# shows the active set, applies lighting mood presets (with per-frame/CLI mood override),
# animates sets & clue spotlight highlights, drives camera/DOF/rigs, places grounded character
# cards, renders, and mixes moving dissolves. Resumable.
import time

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, x))

def _build_desc_cache():
    kids = {}
    for o_ in S.objects:
        p_ = o_.parent
        if p_ is not None:
            kids.setdefault(p_, []).append(o_)
    cache = {}
    def collect(o_):
        res = cache.get(o_)
        if res is not None:
            return res
        out = []
        for ch_ in kids.get(o_, ()):
            out.append(ch_)
            out.extend(collect(ch_))
        cache[o_] = out
        return out
    for o_ in list(kids.keys()):
        collect(o_)
    return cache

_DESC_CACHE = _build_desc_cache()

def show(o, v):
    nv = not v
    if o.hide_render != nv:
        o.hide_render = nv
    ds = _DESC_CACHE.get(o)
    if ds:
        for c in ds:
            if c.hide_render != nv:
                c.hide_render = nv

for o_ in _DESC_CACHE.get(FXG, ()):
    o_.hide_render = True          # FX start hidden; reveal them in animate_sets
NOCEIL = [o for o in S.objects if o.name.startswith('NOCEIL')]   # ceilings stay open so camera can look in
SET_OBJS = {k_: [g_] + _DESC_CACHE.get(g_, []) for k_, g_ in SETS.items()}
_LAST_SET = None
_LAST_LOOK = None
CS = 1.28
IMG_CACHE = {}

def _resolve_card_path(actor):
    if 'path' in actor and actor['path']:
        p = actor['path']
        return p if os.path.isabs(p) else os.path.join(DATA, p)
    for ext in ('.webp', '.png'):
        p = os.path.join(DATA, 'cards', f"c{actor['id']}{ext}")
        if os.path.exists(p):
            return p
    return os.path.join(DATA, 'cards', f"c{actor['id']}.webp")

def apply(f, st):
    global _LAST_SET, _LAST_LOOK
    setname = st.get('set') or st['sid']
    if setname != _LAST_SET:
        for k_, objs_ in SET_OBJS.items():
            nv = (k_ != setname)
            if _LAST_SET is not None and k_ != setname and k_ != _LAST_SET:
                continue
            for o_ in objs_:
                if o_.hide_render != nv:
                    o_.hide_render = nv
        for o_ in NOCEIL:
            if not o_.hide_render:
                o_.hide_render = True
        _LAST_SET = setname

    sx = SET_X[setname]
    FXG.location = (sx, 0, 0)

    # Ensure any newly needed actor cards exist BEFORE applying/caching card lighting preset
    _need_cards = len(st.get('actors') or [])
    if _need_cards > len(CARDS):
        get_card(_need_cards - 1)
        _LAST_LOOK = None

    # Apply lighting mood preset only when mood / set_x / overrides change (avoids rebuilding world shader per frame)
    look_spec = MOOD_OVERRIDE if MOOD_OVERRIDE else (st.get('mood') or st.get('lighting') or SET_LOOK[setname])
    look_ov = st.get('mood_overrides')
    look_key = (sx, json.dumps(look_spec, sort_keys=True, default=str), json.dumps(look_ov, sort_keys=True, default=str))
    if look_key != _LAST_LOOK:
        apply_lighting_preset(look_spec, set_x=sx, overrides=look_ov)
        _LAST_LOOK = look_key

    # Generic per-frame 3D prop transforms from story.propsAt: [x, y, z, rx, ry, rz, scale, alpha]
    PR = st.get('props') or {}
    for k_, v_ in PR.items():
        o_ = PROP.get(k_)
        if o_ is None or not isinstance(v_, list):
            continue
        o_.location = v_[0:3]
        if len(v_) >= 6:
            o_.rotation_euler = (v_[3], v_[4], v_[5])
        sc_ = v_[6] if len(v_) > 6 else 1.0
        o_.scale = (max(sc_, 1e-4),) * 3
        show(o_, sc_ > 1e-3)
        if len(v_) > 7 and o_.active_material:
            set_alpha(o_.active_material, v_[7])

    animate_sets(f, setname, PR)

    # Optional per-frame reveal clue highlight & dynamic spotlight control
    clue_cfg = st.get('clue')
    if isinstance(clue_cfg, dict):
        if 'name' in clue_cfg:
            set_clue_glow(clue_cfg['name'], strength=clue_cfg.get('glow', 1.0), visible=clue_cfg.get('visible', True), frame=f)
        if 'spot_target' in clue_cfg:
            set_clue_spotlight(
                clue_cfg['spot_target'],
                height=clue_cfg.get('height', 3.0),
                energy=clue_cfg.get('spot_energy', 320.0),
                color=clue_cfg.get('color', '#ffd859'),
                cone_deg=clue_cfg.get('cone_deg', 34.0),
                visible=clue_cfg.get('visible', True),
            )
        else:
            set_clue_spotlight((0, 0, 0), visible=False)
    else:
        set_clue_spotlight((0, 0, 0), visible=False)

    # Camera transform (direct 'cam' or declarative eased 'cam_rig')
    C = cam_eval_rig(f, st['cam_rig']) if 'cam_rig' in st else st['cam']
    cam.location = B(C['pos'])
    d = B(C['look']) - B(C['pos'])
    q = d.to_track_quat('-Z', 'Y')
    q = q @ Quaternion((0, 0, 1), math.radians(C.get('roll', 0.0)))
    cam.rotation_mode = 'QUATERNION'
    cam.rotation_quaternion = q
    camd.angle_y = math.radians(C['fov'])

    # Subtle Depth of Field keeping hero characters & props tack-sharp while softening background
    D = st.get('dof') or {'focus': 6.0, 'cinf': 0.0}
    apply_dof(
        focus_dist=D.get('focus', 6.0),
        fstop=D.get('fstop'),
        cinf=D.get('cinf', 0.0),
        enabled=D.get('enabled', True),
    )

    # 2D cartoon character cards (billboarded to camera, with grounded foot contact shadow discs)
    used = set()
    actors = st.get('actors') or []
    for i, a in enumerate(actors):
        o = get_card(i)
        co = get_card_contact(i)
        show(o, True)
        show(co, a.get('contact', True))
        ax, ay, az = float(a['x']), float(a['y']), float(a['z'])
        asc = float(a.get('s', 1.0))
        o.location = (ax, ay, az)
        o.scale = (asc * CS,) * 3
        yaw = math.atan2(C['pos'][0] - ax, C['pos'][2] - az)
        o.rotation_euler = (0.0, yaw, 0.0)
        # Keep contact shadow slightly above the surface under the character's feet
        co.location = (ax, ay + 0.004, az)
        co.scale = (asc * 1.05, asc * 1.05, 1.0)
        co.rotation_euler = (-P2, 0.0, yaw)
        path = _resolve_card_path(a)
        if path not in IMG_CACHE:
            IMG_CACHE[path] = bpy.data.images.load(path, check_existing=True)
        o.active_material.node_tree.nodes['IMG'].image = IMG_CACHE[path]
        used.add(path)
    for j in range(len(actors), len(CARDS)):
        show(CARDS[j], False)
        show(CARD_CONTACTS[j], False)
    return used

if DEMO:   # no browser export: showcase morning_crisp street, golden_hour street + clue, and moody_interior study
    FRAMES = [
        {
            'f': 0, 'sid': 'street_morning', 'set': 'street', 'mood': 'morning_crisp', 'actors': [],
            'dof': {'focus': 8.2, 'fstop': 4.8},
            'cam': {'pos': [2.45, 1.54, 7.75], 'look': [-0.30, 2.90, -2.20], 'fov': 56, 'roll': 0.0},
        },
        {
            'f': 1, 'sid': 'street_golden', 'set': 'street', 'mood': 'golden_hour', 'actors': [],
            'props': {'clue_glow': 1.25},
            'dof': {'focus': 8.2, 'fstop': 4.4},
            'cam': {'pos': [2.45, 1.54, 7.75], 'look': [-0.30, 2.90, -2.20], 'fov': 56, 'roll': 0.0},
        },
        {
            'f': 2, 'sid': 'street_wide', 'set': 'street', 'mood': 'morning_crisp', 'actors': [],
            'dof': {'focus': 8.0, 'fstop': 5.6},
            'cam': {'pos': [-3.8, 2.2, 6.8], 'look': [0.8, 1.9, -2.5], 'fov': 50, 'roll': -1.0},
        },
    ]
    if 'study' in SET_X:
        sx_s = SET_X['study']
        FRAMES.append({
            'f': 3, 'sid': 'study_moody', 'set': 'study', 'mood': 'moody_interior', 'actors': [],
            'dof': {'focus': 4.4, 'fstop': 2.8},
            'cam': {'pos': [sx_s + 1.4, 1.65, 2.6], 'look': [sx_s, 1.35, -1.6], 'fov': 46, 'roll': 0.0},
        })
    FR = [fr['f'] for fr in FRAMES]

BYF = {fr['f']: fr for fr in FRAMES}
if not DEMO:
    _pending = [f for f in FR if not (RESUME and os.path.exists(os.path.join(OUT, f'f{f:04d}.jpg')))]
    _needed_sets = set()
    for _f in _pending:
        _fr = BYF[_f]
        _needed_sets.add(_fr.get('set') or _fr['sid'])
        if 'blend' in _fr:
            _needed_sets.add(_fr['blend'].get('set') or _fr['blend']['sid'])
    _unlinked = 0
    for _sn in list(SETS):
        if _sn not in _needed_sets:
            for _o in SET_OBJS.pop(_sn, ()):
                try:
                    S.collection.objects.unlink(_o)
                    _unlinked += 1
                except RuntimeError:
                    pass
            SETS.pop(_sn, None)
    if _unlinked:
        print(f'unlinked {_unlinked} unused-set objects (active sets: {sorted(_needed_sets)}, remaining: {len(S.objects)})', flush=True)

def render_to(p):
    S.render.filepath = p
    bpy.ops.render.render(write_still=True)

def mix(pa, pb, w, outp):
    import numpy as np
    A = bpy.data.images.load(pa)
    Bi = bpy.data.images.load(pb)
    n = A.size[0] * A.size[1] * 4
    a = np.empty(n, np.float32)
    b = np.empty(n, np.float32)
    A.pixels.foreach_get(a)
    Bi.pixels.foreach_get(b)
    A.pixels.foreach_set(a * (1.0 - w) + b * w)
    A.save_render(outp, scene=S)
    bpy.data.images.remove(A)
    bpy.data.images.remove(Bi)

t0 = time.time()
n = 0
for f in FR:
    outp = os.path.join(OUT, f'f{f:04d}.jpg')
    if RESUME and os.path.exists(outp):
        continue
    fr = BYF[f]
    S.frame_set(f)
    used = apply(f, fr)
    if 'blend' in fr:     # moving dissolve between shots: render both states and mix
        _pid = os.getpid()
        ta, tb = os.path.join(OUT, f'_a_{_pid}.jpg'), os.path.join(OUT, f'_b_{_pid}.jpg')
        render_to(ta)
        used |= apply(f, fr['blend'])
        render_to(tb)
        mix(ta, tb, fr['blend']['w'], outp)
    else:
        render_to(outp)
    for pth in list(IMG_CACHE):
        if pth not in used:
            bpy.data.images.remove(IMG_CACHE.pop(pth))
    n += 1
    if n % 25 == 0:
        print(f'frame {f}  avg {(time.time() - t0) / n:.2f} s/frame', flush=True)
print(f'done {n} frames, {(time.time() - t0) / max(n, 1):.2f} s/frame')
