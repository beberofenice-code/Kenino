# Project sets for "The Man Who Bought 12,000 Puddings And Never Ate One" (pudding_guy)
# Built on blender/parts/a_lib.py + b_props.py + c_fx.py (Blender 4.2 EEVEE Next, procedural PBR, AO contact shadows).
#   1. market   (SET_X =   0)  bright fluorescent supermarket: pudding aisle + checkout + Y2K TV        (interior day)
#   2. lot      (SET_X = 100)  morning street of 6 grocery stores, wagon, kids                            (morning_crisp)
#   3. home     (SET_X = 200)  NIGHT garage + living room buried in pudding cases                         (moody night: time shift)
#   4. hall     (SET_X = 300)  golden charity hall: peeling tables, bunting, bottle-return machine          (golden_hour)
#   5. office   (SET_X = 400)  moody frequent-flyer office: flip counter, moon model, tax form              (moody_interior)
#   6. cabin    (SET_X = 500)  first-class cabin at sunset, clouds streaming past real window openings     (golden_hour)
#   7. lot_dusk (SET_X = 600)  the same street at dusk + jet flyover finale                                (golden_hour)
# Coordinates: three.js Y-up, set-local. Only characters are 2D cards; every prop/FX here is real 3D geometry.

SETS = {}
SET_X = {}
SET_LOOK = {}
PROP = {}

_MORT, _TRIM, _FRM, _GOLD, _CR = '#cfc5b5', '#dcd3c2', '#f2ece0', '#dba944', '#f4ecde'

# ------------------------------------------------------------------ shared helpers
def _mat_screen(name, emit_s=1.45, rough=0.18):
    key = ('scr', name, emit_s, rough)
    if key in MATS:
        return MATS[key]
    p = os.path.join(DATA, 'tex', name + '.png')
    if not os.path.exists(p):
        return mat_emit('#ffe066', s=emit_s)
    m = bpy.data.materials.new('scr_' + name)
    m.use_nodes = True
    nt = m.node_tree
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img(p)
    b = nt.nodes['Principled BSDF']
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = emit_s
    b.inputs['Roughness'].default_value = max(rough, 0.62)
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = 0.06
    MATS[key] = m
    return m

def _emit_socket(m):
    b = m.node_tree.nodes.get('Principled BSDF')
    if b is not None and 'Emission Strength' in b.inputs:
        return b.inputs['Emission Strength']
    e = m.node_tree.nodes.get('Emission')
    return e.inputs[1] if e is not None else None

def _framed_board(parent, name, tex_name, w, h, loc, rot=(0, 0, 0), frame_col='#242c36', emit_s=0.32, depth=0.07, posts=False, post_h=1.4):
    g = grp('brd_' + name, loc, rot, parent)
    fm = mat_painted_metal(frame_col, rough=0.34, metallic=0.55)
    obj('bk', g_rbox(w + 0.12, h + 0.12, depth, r=0.018, seg=2), fm, (0, 0, -depth * 0.5 - 0.005), parent=g)
    bm_m = _mat_screen(tex_name, emit_s=emit_s, rough=0.32) if emit_s > 0.45 else mat_tex(tex_name, unlit=True, rough=0.45)
    obj('face', g_plane(w, h), bm_m, (0, 0, 0.006), parent=g, shadow=False)
    if posts:
        pm = mat_chrome('#47525e', rough=0.28, metallic=0.85)
        for sx in (-w * 0.38, w * 0.38):
            obj('pst', g_cyl(0.032, 0.036, post_h, 12), pm, (sx, -h * 0.5 - post_h * 0.5, -depth * 0.5), parent=g)
    return g

def _hang_wires(parent, x0, x1, y, z, top=4.15):
    m = mat_chrome('#9aa4ad', rough=0.3)
    for x in (x0, x1):
        obj('wire', g_cyl(0.006, 0.006, top - y, 6), m, (x, (top + y) / 2, z), parent=parent, shadow=False)

def _halo(parent, name, loc, col='#ffd859', energy=8.0, spot=90.0, scale=0.7, ring_r=0.38):
    g = grp(f'clue_{name}', loc, (0, 0, 0), parent)
    g.scale = (scale,) * 3
    m_glow = mat_emit(col, s=energy, unique=True)
    m_soft = mat_emit('#fff3c4', s=energy * 0.65, unique=True)
    obj('cl_r1', g_torus(ring_r, 0.016, 42, 8), m_glow, (0, 0.012, 0), (P2, 0, 0), g, smooth=True, shadow=False)
    obj('cl_r2', g_torus(ring_r * 1.24, 0.008, 42, 6), m_soft, (0, 0.009, 0), (P2, 0, 0), g, smooth=True, shadow=False)
    sparks = [obj('cl_s', g_octa(0.026 if k % 2 == 0 else 0.018), m_soft, (0, 0.2, 0), parent=g, shadow=False) for k in range(6)]
    sp = bpy.data.lights.new(f'spot_{name}', 'SPOT'); sp.energy = spot; sp.color = hexc(col)[:3]
    sp.spot_size = math.radians(38.0); sp.spot_blend = 0.55; sp.use_shadow = False
    so = bpy.data.objects.new(f'spot_{name}', sp); S.collection.objects.link(so); so.parent = g
    so.location = (0, 2.35, 0.25); so.rotation_euler = (-P2 + 0.10, 0, 0)
    pt = bpy.data.lights.new(f'pt_{name}', 'POINT'); pt.energy = spot * 0.28; pt.color = hexc(col)[:3]; pt.use_shadow = False
    po = bpy.data.objects.new(f'pt_{name}', pt); S.collection.objects.link(po); po.parent = g; po.location = (0, 0.28, 0.08)
    info = {'group': g, 'emit_main': m_glow.node_tree.nodes['Emission'].inputs[1], 'emit_soft': m_soft.node_tree.nodes['Emission'].inputs[1],
            'base_emit': float(energy), 'spot': sp, 'base_spot': float(spot), 'point': pt, 'sparks': sparks, 'ring_r': ring_r}
    CLUE_PROPS[name] = info
    set_clue_glow(info, strength=0.0, visible=False)
    return info

# ---- pudding cup: textured tapered body + foil lid (shared meshes -> hundreds stay cheap) ----
def _cup(parent, loc, s=1.0, rot=(0, 0, 0), name='cup'):
    g = grp(name, loc, rot, parent)
    g.scale = (s, s, s)
    obj('cb', g_cyl(0.056, 0.044, 0.10, 16), mat_tex('cup_label', rough=0.32), (0, 0.05, 0), parent=g, share='cup_body')
    obj('cl', g_cyl(0.061, 0.061, 0.008, 16), mat_chrome('#dfe5ec', rough=0.22, metallic=0.85), (0, 0.104, 0), parent=g, share='cup_lid', shadow=False)
    obj('cr', g_torus(0.058, 0.005, 16, 5), mat_toon('#f4f1ea', rough=0.4), (0, 0.1, 0), (P2, 0, 0), g, share='cup_rim', shadow=False)
    return g

# ---- shipping case of 48 cups (printed cardboard, beveled) ----
def _case(parent, loc, ry=0.0, s=1.0):
    g = grp('case', loc, (0, ry, 0), parent)
    g.scale = (s, s, s)
    obj('cs', g_rbox(0.52, 0.30, 0.38, r=0.012, seg=1), mat_tex('case_print', rough=0.82), (0, 0.15, 0), parent=g, share='case_box')
    obj('ct', g_box(0.53, 0.012, 0.05), mat_toon('#c9a46a', rough=0.7), (0, 0.302, 0), parent=g, share='case_tape', shadow=False)
    return g

def _paper_plane(parent, name, s=1.0, col='#fbfaf4'):
    bm = bmesh.new()
    pts = [(0, 0, 0.22), (-0.16, 0.0, -0.1), (-0.015, -0.035, -0.08), (0, -0.06, -0.1), (0.015, -0.035, -0.08), (0.16, 0.0, -0.1)]
    vs = [bm.verts.new((p[0] * s, p[1] * s, p[2] * s)) for p in pts]
    for tri in ((0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)):
        bm.faces.new([vs[i] for i in tri])
    bm.normal_update()
    return obj(name, bm, mat_toon(col, rough=0.5), parent=parent, share=f'pplane_{s}_{col}')

def _bottle(parent, loc, s=1.0, liquid='#5a2f17'):
    g = grp('bottle', loc, (0, 0, 0), parent)
    g.scale = (s, s, s)
    prof = [(0.0, 0.0), (0.06, 0.0), (0.065, 0.02), (0.065, 0.2), (0.05, 0.26), (0.022, 0.31), (0.02, 0.36), (0.0, 0.36)]
    obj('glass', g_lathe(prof, 18), mat_glass_reflective('#bfe6d3') if 'mat_glass_reflective' in globals() else mat_toon('#bfe6d3'), (0, 0, 0), parent=g, smooth=True, share='bottle_glass')
    obj('liq', g_cyl(0.058, 0.058, 0.22, 16), mat_toon(liquid, rough=0.25, spec=0.6), (0, 0.12, 0), parent=g, share='bottle_liq')
    obj('cap', g_cyl(0.024, 0.024, 0.03, 12), mat_painted_metal('#c0392b', rough=0.3), (0, 0.37, 0), parent=g, share='bottle_cap')
    obj('lbl', g_cyl(0.067, 0.067, 0.08, 18, caps=False), mat_toon('#f2c14e', rough=0.5), (0, 0.12, 0), parent=g, share='bottle_lbl')
    return g

def _coin(parent, loc, r=0.05):
    return obj('coin', g_cyl(r, r, r * 0.18, 18), mat_chrome('#d9a83a', rough=0.2, metallic=0.95), loc, (P2, 0, 0), parent, share=f'coin_{r}', smooth=True)

def _fly(parent, name):
    g = grp(name, (0, 2, 0), parent=parent)
    obj('fb', g_sphere(0.018, 8, 6), mat_toon('#1b1b1f', rough=0.3, spec=0.7), parent=g, share='fly_body', smooth=True)
    wl = obj('fw', g_sphere(0.016, 6, 4), mat_toon('#cfe8ff', rough=0.1), (-0.018, 0.012, 0), (0, 0, 0.6), g, share='fly_wing', shadow=False)
    wr = obj('fw', g_sphere(0.016, 6, 4), mat_toon('#cfe8ff', rough=0.1), (0.018, 0.012, 0), (0, 0, -0.6), g, share='fly_wing', shadow=False)
    wl.scale = wr.scale = (1.0, 0.25, 1.6)
    return g, wl, wr

def _bird(parent, name):
    g = grp(name, (0, 8, -10), parent=parent)
    obj('bb', g_sphere(0.09, 8, 6), mat_toon('#2b2a33', rough=0.5), parent=g, share='bird_b', smooth=True)
    wl = obj('bw', g_rbox(0.28, 0.015, 0.09, r=0.005, seg=1), mat_toon('#3a3946', rough=0.5), (-0.15, 0, 0), parent=g, share='bird_w')
    wr = obj('bw', g_rbox(0.28, 0.015, 0.09, r=0.005, seg=1), mat_toon('#3a3946', rough=0.5), (0.15, 0, 0), parent=g, share='bird_w')
    return g, wl, wr

def _shopping_cart(parent, loc):
    g = grp('cart', loc, (0, 0, 0), parent)
    m = mat_chrome('#c3ccd4', rough=0.22, metallic=0.9)
    red = mat_painted_metal('#c0392b', rough=0.35, metallic=0.2)
    W, D, H0, H1 = 0.56, 0.92, 0.48, 0.98
    for x in (-W / 2, W / 2):
        for z in (-D / 2, D / 2):
            obj('cp', g_cyl(0.011, 0.011, H1 - 0.12, 8), m, (x, (H1 + 0.12) / 2, z), parent=g)
    for y in (H0, (H0 + H1) / 2, H1):
        for z in (-D / 2, D / 2):
            obj('cr', g_cyl(0.008, 0.008, W, 6), m, (0, y, z), (0, 0, P2), g)
        for x in (-W / 2, W / 2):
            obj('cr', g_cyl(0.008, 0.008, D, 6), m, (x, y, 0), (P2, 0, 0), g)
    for i in range(1, 9):
        z = -D / 2 + i * D / 9
        for x in (-W / 2, W / 2):
            obj('cv', g_cyl(0.005, 0.005, H1 - H0, 5), m, (x, (H0 + H1) / 2, z), parent=g, shadow=False)
    for i in range(1, 6):
        obj('cb', g_cyl(0.005, 0.005, D, 5), m, (-W / 2 + i * W / 6, H0, 0), (P2, 0, 0), g, shadow=False)
    obj('handle', g_cyl(0.02, 0.02, W + 0.06, 10), red, (0, H1 + 0.06, D / 2 + 0.1), (0, 0, P2), g)
    for x in (-W / 2, W / 2):
        obj('hs', g_cyl(0.01, 0.01, 0.16, 6), m, (x, H1 + 0.02, D / 2 + 0.05), (0.8, 0, 0), g)
    obj('base', g_rbox(W - 0.08, 0.02, D - 0.1, r=0.005, seg=1), m, (0, 0.14, 0), parent=g)
    for x in (-W / 2 + 0.05, W / 2 - 0.05):
        for z in (-D / 2 + 0.06, D / 2 - 0.06):
            obj('cw', g_cyl(0.045, 0.045, 0.03, 12), mat_rubber_tire(), (x, 0.05, z), (0, 0, P2), g, smooth=True)
    heap = []
    rr = random.Random(7)
    for i in range(34):
        lay = i // 9
        heap.append(_cup(g, (rr.uniform(-0.2, 0.2), H0 + 0.02 + lay * 0.1 + rr.uniform(0, 0.03), rr.uniform(-0.36, 0.36)), 1.0,
                         (rr.uniform(-0.5, 0.5), rr.uniform(0, 6.3), rr.uniform(-0.5, 0.5))))
    return g, heap

def _clock(parent, loc, r=0.32, face='#fbf6ea'):
    g = grp('clock', loc, (0, 0, 0), parent)
    obj('rim', g_cyl(r + 0.03, r + 0.03, 0.06, 32), mat_painted_metal('#2b2f38', rough=0.3), (0, 0, 0), (P2, 0, 0), g, smooth=True)
    obj('face', g_cyl(r, r, 0.062, 32), mat_toon(face, rough=0.6), (0, 0, 0.002), (P2, 0, 0), g, smooth=True)
    for k in range(12):
        a = k * math.pi / 6
        obj('tick', g_box(0.02, 0.06 if k % 3 == 0 else 0.035, 0.01), mat_toon('#1b1f24'), (math.sin(a) * r * 0.82, math.cos(a) * r * 0.82, 0.036), (0, 0, -a), g, shadow=False)
    hh = grp('hh', (0, 0, 0.04), parent=g)
    obj('h', g_box(0.026, r * 0.55, 0.01), mat_toon('#1b1f24'), (0, r * 0.25, 0), parent=hh, shadow=False)
    mh = grp('mh', (0, 0, 0.045), parent=g)
    obj('m', g_box(0.018, r * 0.8, 0.01), mat_toon('#1b1f24'), (0, r * 0.38, 0), parent=mh, shadow=False)
    sh = grp('sh', (0, 0, 0.05), parent=g)
    obj('s', g_box(0.008, r * 0.85, 0.008), mat_toon('#c0392b'), (0, r * 0.38, 0), parent=sh, shadow=False)
    return hh, mh, sh

def _ceiling_fan(parent, loc):
    g = grp('fan', loc, (0, 0, 0), parent)
    mm = mat_chrome('#b08d57', rough=0.3, metallic=0.85)
    obj('rod', g_cyl(0.015, 0.015, 0.4, 8), mm, (0, 0.2, 0), parent=g)
    obj('hub', g_cyl(0.11, 0.09, 0.12, 16), mm, (0, -0.02, 0), parent=g, smooth=True)
    rot = grp('rot', (0, -0.04, 0), parent=g)
    for k in range(4):
        a = k * P2
        obj('bl', g_rbox(0.62, 0.012, 0.13, r=0.006, seg=1), mat_wood('#6b4428', '#3d2414', scale=6.0), (math.cos(a) * 0.38, 0, math.sin(a) * 0.38), (0, -a, 0.08), rot)
    obj('light', g_sphere(0.08, 12, 8), mat_emit('#fff2cc', s=3.0, practical_kind='lamp'), (0, -0.14, 0), parent=g, shadow=False)
    return rot

def _bunting(parent, x0, x1, y, z, sag=0.35, n=16):
    cols = ['#e63946', '#f2c14e', '#2a9d8f', '#457b9d', '#f4a261', '#9b5de5']
    flags = []
    for i in range(n):
        u = (i + 0.5) / n
        x = lerp_f(x0, x1, u)
        yy = y - sag * 4 * u * (1 - u)
        bm = bmesh.new()
        vs = [bm.verts.new(p) for p in [(-0.11, 0, 0), (0.11, 0, 0), (0, -0.24, 0)]]
        bm.faces.new(vs)
        flags.append(obj('flag', bm, mat_fabric(cols[i % len(cols)], scale_hex(cols[i % len(cols)], 0.7), scale=40.0), (x, yy, z), parent=parent, shadow=False))
    m = mat_toon('#f4f1ea')
    obj('str', g_cyl(0.005, 0.005, abs(x1 - x0), 6), m, ((x0 + x1) / 2, y - sag * 0.7, z), (0, 0, P2), parent, shadow=False)
    return flags

def lerp_f(a, b, t):
    return a + (b - a) * t

def _fluoro(parent, x, z, y=4.12, L=1.8):
    obj('fx_h', g_rbox(L + 0.08, 0.06, 0.34, r=0.01, seg=1), mat_painted_metal('#e7e9ec', rough=0.4, metallic=0.2), (x, y, z), parent=parent)
    return obj('fx_t', g_rbox(L, 0.02, 0.28, r=0.005, seg=1), mat_emit('#f4fbff', s=6.0, practical_kind='lamp'), (x, y - 0.035, z), parent=parent, shadow=False)

def _window_glow(parent, loc, w, h, col_top='#bfe3ff', col_bot='#fff6e0', s=2.2, ry=0.0, mull=2, frame='#f2ece0'):
    g = grp('win', loc, (0, ry, 0), parent)
    obj('sky', g_plane(w, h), mat_emit(col_top, s=s, practical_kind='window'), (0, 0, -0.06), parent=g, shadow=False)
    fm = mat_painted_metal(frame, rough=0.4, metallic=0.1)
    for sx in (-1, 1):
        obj('fs', g_rbox(0.08, h + 0.12, 0.1, r=0.01, seg=1), fm, (sx * (w / 2 + 0.02), 0, 0), parent=g)
    for sy in (-1, 1):
        obj('fh', g_rbox(w + 0.12, 0.08, 0.1, r=0.01, seg=1), fm, (0, sy * (h / 2 + 0.02), 0), parent=g)
    for k in range(1, mull + 1):
        obj('mul', g_rbox(0.04, h, 0.06, r=0.005, seg=1), fm, (-w / 2 + k * w / (mull + 1), 0, 0), parent=g)
    obj('mulh', g_rbox(w, 0.04, 0.06, r=0.005, seg=1), fm, (0, 0, 0), parent=g)
    obj('sill', g_rbox(w + 0.3, 0.05, 0.22, r=0.01, seg=1), fm, (0, -h / 2 - 0.05, 0.08), parent=g)
    return g

def _plant(parent, x, z, y=0.0, s=1.0, seed=1):
    g = grp('plant', (x, y, z), parent=parent)
    obj('pot', g_lathe([(0.0, 0), (0.15 * s, 0), (0.2 * s, 0.32 * s), (0.0, 0.32 * s)], 18), mat_toon('#b8653a', rough=0.6), parent=g, smooth=True)
    rr = random.Random(seed)
    for k in range(7):
        obj('leaf', g_blob(0.14 * s, 10, 8, seed=seed * 7 + k, amp=0.3, sx=1.0, sy=0.7, sz=0.6), mat_foliage('#3f8f3a', '#22541f'),
            (rr.uniform(-0.12, 0.12) * s, (0.42 + rr.uniform(0, 0.38)) * s, rr.uniform(-0.12, 0.12) * s), (rr.uniform(-0.5, 0.5), rr.uniform(0, 6), 0), g, smooth=True)
    return g

# ==================================================================== 1. MARKET
SET_X['market'] = 0
MK = grp('set_market', (0, 0, 0))
SETS['market'] = MK
SET_LOOK['market'] = {'preset': 'morning_crisp', 'sun_energy': 1.6, 'sun_elev': 40.0, 'sun_azim': -30.0, 'fill_energy': 260.0,
                      'fill_color': (0.95, 0.98, 1.0), 'rim_energy': 70.0, 'exposure': 0.22, 'practical_scale': 1.0}
room(MK, 14.0, 9.6, 4.25, mat_concrete('#eae6dc', '#d3cdbf', scale=4.0), mat_tex('floor_tiles', rep=(9, 6), rough=0.35), ceilcol='#f1efe9', ink_trim='#9aa3ab', wainscot=False)
obj('mk_ceil', g_plane(14.0, 9.6), mat_stucco('#f3f2ee', '#dcd9d0', scale=6.0, bump=0.08), (0, 4.25, 0), (P2, 0, 0), MK, shadow=False)
# drop-ceiling grid + fluorescent troffers
_gm = mat_painted_metal('#cfd3d8', rough=0.4, metallic=0.3)
for gx in range(-6, 7, 2):
    obj('cg', g_box(0.03, 0.03, 9.6), _gm, (gx, 4.22, 0), parent=MK, shadow=False)
for gz in (-4, -2, 0, 2, 4):
    obj('cg', g_box(14.0, 0.03, 0.03), _gm, (0, 4.22, gz), parent=MK, shadow=False)
MK_TUBES = [_fluoro(MK, x, z) for x in (-5, -2, 1, 4) for z in (-1.0, 1.8)]
for x, z in ((-4.0, -0.5), (0.0, -0.5), (4.5, -0.5), (-2.0, 2.0), (3.0, 2.0)):
    lamp(MK, x, 3.6, z, energy=180.0, col=(0.96, 0.98, 1.0), r=0.6, practical_kind='lamp')
# wall band + store graphics on back wall
obj('band', g_rbox(14.0, 0.5, 0.04), mat_painted_metal('#1d7a46', rough=0.4, metallic=0.1), (0, 3.55, -4.78), parent=MK)
make_text_3d('mk_name', 'VALLEY FOODS', mat_emit('#ffffff', s=1.6), size=0.36, loc=(-3.0, 3.55, -4.72), parent=MK)
make_text_3d('mk_dept', 'DAIRY  ·  DESSERTS  ·  DELI', mat_toon('#1d4f91'), size=0.24, loc=(3.4, 3.0, -4.75), parent=MK)

# ---- pudding gondola (aisle 7) along the back, front face z = -2.3 ----
MK_GOND = grp('gondola', (0, 0, -2.6), parent=MK)
_sm = mat_painted_metal('#dfe3e6', rough=0.35, metallic=0.4)
_edge = mat_painted_metal('#1d4f91', rough=0.4, metallic=0.2)
obj('g_back', g_rbox(7.6, 2.3, 0.06, r=0.01, seg=1), mat_painted_metal('#c9cfd4', rough=0.45, metallic=0.3), (-1.9, 1.15, -0.28), parent=MK_GOND)
for k in range(9):
    obj('g_hole', g_box(7.5, 0.008, 0.005), mat_toon('#aab2b9'), (-1.9, 0.3 + k * 0.22, -0.245), parent=MK_GOND, shadow=False)
for x in (-5.7, -3.8, -1.9, 0.0, 1.9):
    obj('g_up', g_rbox(0.06, 2.35, 0.6, r=0.01, seg=1), _sm, (x, 1.17, 0), parent=MK_GOND)
SHELF_Y = (0.12, 0.6, 1.05, 1.5, 1.95)
for y in SHELF_Y:
    obj('g_sh', g_rbox(7.6, 0.035, 0.56, r=0.008, seg=1), _sm, (-1.9, y, 0.02), parent=MK_GOND)
    obj('g_ed', g_rbox(7.6, 0.07, 0.02, r=0.004, seg=1), _edge, (-1.9, y - 0.02, 0.31), parent=MK_GOND)
obj('g_top', g_rbox(7.7, 0.08, 0.66, r=0.01, seg=1), _sm, (-1.9, 2.33, 0), parent=MK_GOND)
# stock: pudding cups (front rows on 4 shelves) — hidden progressively by shelf_stock
MK_STOCK = []
_rr = random.Random(3)
for si, y in enumerate(SHELF_Y[1:]):
    x = -5.55
    while x < 1.75:
        for dz in (0.17, 0.02, -0.13):
            c = _cup(MK_GOND, (x + _rr.uniform(-0.01, 0.01), y + 0.02, dz), 1.0, (0, _rr.uniform(0, 6.3), 0))
            MK_STOCK.append((x, c))
            if si % 2 == 0 and dz > 0.1:
                c2 = _cup(MK_GOND, (x, y + 0.125, dz - 0.05), 1.0, (0, _rr.uniform(0, 6.3), 0))
                MK_STOCK.append((x, c2))
        x += 0.13
# bottom shelf: gelatin boxes in 4 colours
for i in range(40):
    col = ('#e63946', '#f2c14e', '#2a9d8f', '#9b5de5')[i % 4]
    obj('gel', g_rbox(0.15, 0.2, 0.08, r=0.008, seg=1), mat_toon(col, rough=0.45), (-5.5 + i * 0.185, 0.24, 0.12), (0, _rr.uniform(-0.1, 0.1), 0), MK_GOND)
# shelf-edge price tag (glows on "25 cents")
_framed_board(MK, 'ptag', 'price_tag', 0.28, 0.14, (-2.0, 1.0, -2.27), frame_col='#ffe14d', emit_s=0.6, depth=0.01)
MK_PRICE_CLUE = _halo(MK, 'mk_price', (-2.0, 0.92, -2.2), col='#ffe14d', energy=7.0, spot=70.0, scale=0.45, ring_r=0.32)
# aisle sign (hanging), Y2K banner, 1999 calendar
_framed_board(MK, 'aisle7', 'aisle7', 1.1, 0.56, (-1.3, 2.72, -1.55), frame_col='#13345f', emit_s=0.7)
_hang_wires(MK, -1.75, -0.85, 3.0, -1.55)
_framed_board(MK, 'y2k', 'y2k_banner', 2.9, 0.62, (-2.1, 3.2, -2.42), frame_col='#7a1d16', emit_s=0.6)
_framed_board(MK, 'cal', 'cal_1999', 0.62, 0.78, (-0.45, 2.85, -2.3), frame_col='#3a2a1d', emit_s=0.4)
# dangling SALE shelf-talkers (sway)
MK_TALKERS = []
for i, x in enumerate((-4.8, -3.2, -0.9, 1.2)):
    t = grp('talker', (x, 1.42, -2.25), parent=MK)
    obj('tk', g_cyl(0.11, 0.11, 0.012, 18), mat_toon(('#ffe14d', '#e63946')[i % 2], rough=0.5), (0, -0.14, 0.01), (P2, 0, 0), t, shadow=False)
    obj('tk_s', g_box(0.006, 0.1, 0.006), mat_chrome('#c8d0d8'), (0, -0.04, 0), parent=t, shadow=False)
    make_text_3d('tkt', 'SALE', mat_toon('#1b1f24'), size=0.07, loc=(0, -0.14, 0.02), parent=t)
    MK_TALKERS.append(t)
# opposite gondola behind camera line (cereal / snacks) for reflections & FG parallax
MK_G2 = grp('gondola2', (-1.0, 0, 3.3), (0, math.pi, 0), MK)
obj('g2b', g_rbox(8.0, 2.0, 0.06), mat_painted_metal('#c9cfd4', rough=0.45, metallic=0.3), (0, 1.0, -0.28), parent=MK_G2)
for y in (0.12, 0.62, 1.12, 1.62):
    obj('g2s', g_rbox(8.0, 0.035, 0.56, r=0.008, seg=1), _sm, (0, y, 0.02), parent=MK_G2)
    for i in range(30):
        col = ('#f4a261', '#e76f51', '#2a9d8f', '#e9c46a', '#264653', '#d62828')[(i + int(y * 10)) % 6]
        obj('box', g_rbox(0.2, 0.34, 0.08, r=0.008, seg=1), mat_toon(col, rough=0.5), (-3.8 + i * 0.26, y + 0.19, 0.12), (0, _rr.uniform(-0.1, 0.1), 0), MK_G2)
# end-cap pyramid of cases + dump bin with loose cups (midground clutter)
for i, (x, y, z) in enumerate(((2.55, 0, -2.2), (3.1, 0, -2.2), (2.82, 0.3, -2.2), (2.55, 0, -1.75), (3.1, 0, -1.75))):
    _case(MK, (x, y, z), ry=0.05 * i)
obj('bin', g_rbox(0.9, 0.7, 0.6, r=0.03, seg=2), mat_painted_metal('#c0392b', rough=0.4, metallic=0.2), (-4.4, 0.35, -1.6), parent=MK)
for i in range(18):
    _cup(MK, (-4.4 + _rr.uniform(-0.35, 0.35), 0.72 + _rr.uniform(0, 0.1), -1.6 + _rr.uniform(-0.22, 0.22)), 1.0, (_rr.uniform(-0.6, 0.6), _rr.uniform(0, 6), _rr.uniform(-0.6, 0.6)))
make_crate(MK, -3.6, 0.55, y=0.0, w=0.6, h=0.42, d=0.45, ry=0.3)
_case(MK, (-3.6, 0.42, 0.55), ry=0.4)
_plant(MK, 6.2, -4.2, s=1.4, seed=2)
# hero props
MK_CART, MK_HEAP = _shopping_cart(MK, (-0.4, 0, -1.2))
PROP['cart'] = MK_CART
PROP['hero_cup'] = _cup(MK, (0, -30, 0), 1.0)
PROP['label_card'] = grp('label_card', (0, -30, 0), parent=MK)
obj('lc', g_rbox(0.6, 0.73, 0.012, r=0.006, seg=1), mat_toon('#f7eedd'), (0, 0, -0.008), parent=PROP['label_card'])
obj('lcf', g_plane(0.58, 0.71), _mat_screen('label_macro', emit_s=0.55), (0, 0, 0.0), parent=PROP['label_card'], shadow=False)
MK_LABEL_CLUE = _halo(MK, 'mk_label', (-0.95, 1.0, -1.45), col='#fff2a8', energy=6.0, spot=120.0, scale=0.8, ring_r=0.42)
MK_FLY = [_cup(MK, (0, -30, 0), 1.1) for _ in range(12)]
MK_PLANES = [_paper_plane(MK, f'mkp{i}', s=1.0 + (i % 3) * 0.3, col=('#fbfaf4', '#cfe8ff', '#ffe9a8')[i % 3]) for i in range(12)]
# checkout lane (x 3.8..6.6)
_ck = grp('checkout', (5.0, 0, -1.6), parent=MK)
obj('ck_base', g_rbox(2.6, 0.86, 0.75, r=0.03, seg=2), mat_painted_metal('#2b3f73', rough=0.45, metallic=0.2), (0, 0.43, 0), parent=_ck)
obj('ck_top', g_rbox(2.7, 0.05, 0.82, r=0.012, seg=2), mat_concrete('#e9e4da', '#cfc8b8', scale=6.0), (0, 0.885, 0), parent=_ck)
obj('belt', g_rbox(1.6, 0.02, 0.5, r=0.006, seg=1), mat_rubber_tire('#24262b', tread_scale=40.0), (-0.45, 0.92, 0.05), parent=_ck)
obj('divider', g_rbox(0.04, 0.06, 0.5, r=0.01, seg=1), mat_toon('#f2c14e'), (0.2, 0.96, 0.05), parent=_ck)
MK_BELT = [_cup(_ck, (-1.2 + i * 0.2, 0.93, 0.05), 1.0) for i in range(8)]
_reg = grp('reg', (0.75, 0.91, -0.1), (0, -0.3, 0), _ck)
obj('r_d', g_rbox(0.44, 0.11, 0.38, r=0.014, seg=2), mat_painted_metal('#2d3748', rough=0.28, metallic=0.65), (0, 0.055, 0), parent=_reg)
obj('r_t', g_rbox(0.4, 0.16, 0.3, r=0.018, seg=2, top_z=0.72), mat_painted_metal('#2d3748', rough=0.28, metallic=0.65), (0, 0.18, -0.02), parent=_reg)
obj('r_s', g_plane(0.16, 0.052), mat_emit('#4dff88', s=3.2), (0.12, 0.4, -0.052), parent=_reg, shadow=False)
obj('r_p', g_cyl(0.018, 0.018, 0.16, 10), mat_chrome(), (0.12, 0.3, -0.08), parent=_reg)
obj('r_dp', g_rbox(0.2, 0.085, 0.05, r=0.008, seg=1), mat_painted_metal('#2d3748', rough=0.28), (0.12, 0.4, -0.08), parent=_reg)
obj('scanner', g_rbox(0.3, 0.02, 0.26, r=0.006, seg=1), mat_emit('#ff3b3b', s=1.6), (0.2, 0.92, 0.05), parent=_ck, shadow=False)
# gum & candy rack
_rack = grp('rack', (3.75, 0, -1.25), parent=MK)
obj('rk', g_rbox(0.5, 1.3, 0.32, r=0.02, seg=1), mat_painted_metal('#3d3d45', rough=0.4, metallic=0.4), (0, 0.65, 0), parent=_rack)
for r_ in range(4):
    for c_ in range(3):
        col = ('#e63946', '#2a9d8f', '#f2c14e', '#9b5de5', '#f4a261')[(r_ * 3 + c_) % 5]
        obj('gum', g_rbox(0.13, 0.18, 0.06, r=0.006, seg=1), mat_toon(col, rough=0.45), (-0.15 + c_ * 0.15, 0.35 + r_ * 0.25, 0.17), parent=_rack)
_framed_board(MK, 'ck_sign', 'checkout_sign', 1.0, 0.34, (4.2, 2.55, -1.2), frame_col='#13345f', emit_s=0.85, posts=True, post_h=1.7)
for i in range(4):
    obj('bag', g_rbox(0.3, 0.42, 0.2, r=0.01, seg=1, top_x=1.05), mat_fabric('#c8a77a', '#a98a5d', scale=30.0), (6.3, 1.12, -1.75 + i * 0.05), (0, 0.2 * i, 0), MK)
# wall TV (CRT on bracket) above the checkout
_tv = grp('tv', (6.35, 2.55, -3.2), (0, -0.55, 0), MK)
obj('tv_box', g_rbox(0.9, 0.66, 0.62, r=0.05, seg=2, top_x=0.92, top_z=0.92), mat_painted_metal('#2b2b30', rough=0.4, metallic=0.2), (0, 0, -0.1), parent=_tv)
obj('tv_br', g_rbox(0.1, 0.5, 0.1, r=0.01, seg=1), mat_chrome('#8a939c'), (0, 0.5, -0.3), parent=_tv)
MK_TV = {0: obj('tv0', g_plane(0.72, 0.5), mat_emit('#30405a', s=1.2), (0, 0, 0.215), parent=_tv, shadow=False),
         1: obj('tv1', g_plane(0.72, 0.5), _mat_screen('tv_y2k', emit_s=1.8), (0, 0, 0.216), parent=_tv, shadow=False),
         2: obj('tv2', g_plane(0.72, 0.5), _mat_screen('tv_globe', emit_s=2.2), (0, 0, 0.217), parent=_tv, shadow=False)}
# store-front windows (right wall) with bright parking-lot daylight
for z in (-3.0, -0.6, 1.8):
    _window_glow(MK, (6.98, 2.0, z), 2.0, 1.8, col_top='#cfe9ff', s=2.6, ry=-P2, mull=1, frame='#3a4048')
MK_FLY_BUG = _fly(MK, 'mk_fly')

# ==================================================================== 2/7. LOT (built twice: morning + dusk)
_LOT_SIGNS = (('VALLEY', 'FOODS', '#1b7a46'), ('SAV-MORE', 'GROCERY', '#b82e24'), ('DAVIS', 'MARKET', '#1d4f91'),
              ('PANTRY', 'PLUS', '#6d3fa0'), ('CORNER', 'STORE', '#a6602a'), ('SUPER', 'SAVER', '#127a7a'))

def build_lot(key, sx, look):
    SET_X[key] = sx
    G = grp('set_' + key, (sx, 0, 0))
    SETS[key] = G
    SET_LOOK[key] = look
    make_road(G, length=70.0, width=12.6, z_center=5.75, double_yellow=True, yellow_z=3.25, crosswalk_x=8.5)
    make_sidewalk(G, x0=-30.0, x1=30.0, z_center=-2.10, width=3.80, height=0.14, curb_side=1, paver_c1='#b9a98f', paver_c2='#8f7f66', paver_c3='#d0c2a6', pattern='herringbone', scale=4.4)
    make_sidewalk(G, x0=-30.0, x1=30.0, z_center=11.6, width=3.20, height=0.14, curb_side=-1, paver_c1='#a89a80', paver_c2='#7e705a', paver_c3='#c4b698', pattern='herringbone', scale=4.2)
    obj('far_gnd', g_plane(96, 50), mat_asphalt('#2c2e33', '#3d4046'), (0, -0.02, -16), (-P2, 0, 0), G, shadow=False)
    cols = (('#9e4531', '#6b2c1e'), ('#a67b49', '#75532f'), ('#4e606b', '#324049'), ('#a85a3a', '#703822'), ('#73322d', '#4c1e1b'), ('#8a6a4a', '#5a4430'))
    for i, (bx, (a, b), (t1, t2, sbg)) in enumerate(zip((-11.6, -6.95, -2.3, 2.35, 7.0, 11.65), cols, _LOT_SIGNS)):
        make_building(G, bx, -6.15, w=4.6, d=4.3, floors=2 + (i % 2), brick_c1=a, brick_c2=b, mortar=_MORT, trim_col=_TRIM, frame_col=_FRM,
                      store_col='#1d2938', awning_cols=(sbg, _CR), sign_text=(t1, t2), sign_sub='OPEN 7AM - 10PM', sign_bg=sbg,
                      sign_fg='#faf0d7', sign_border=_GOLD, display=('bakery', 'cafe', 'bookshop', 'other')[i % 4], blade_text='PUDDING?' if i == 2 else None, seed=60 + i, lit=1.0)
    for idx, bx in enumerate((-9.8, -4.6, 0.6, 5.8, 11.0)):
        make_building(G, bx, 15.3, w=5.0, d=4.2, floors=2 + (idx % 2), brick_c1=cols[idx][0], brick_c2=cols[idx][1], mortar=_MORT, trim_col=_TRIM,
                      frame_col=_FRM, store_col='#1d2938', sign_text=None, awning_cols=('#244666', _CR), ry=math.pi, seed=80 + idx, lit=1.0)
    # PUDDING GUY sign taped in the DAVIS MARKET window (x=-2.3 building, glass face ~z=-3.95)
    _framed_board(G, 'pg_sign', 'pudding_guy', 0.95, 0.72, (-1.5, 1.55, -3.86), rot=(0, 0, -0.04), frame_col='#fffdf2', emit_s=0.5, depth=0.01)
    clue = _halo(G, key + '_sign', (-1.5, 1.05, -3.6), col='#fff2a8', energy=5.0, spot=60.0, scale=0.6)
    _framed_board(G, 'wk2', 'week2', 1.5, 0.47, (-7.6, 2.3, -3.2), frame_col='#1b1f24', emit_s=0.6, posts=True, post_h=2.0)
    for lx in (-9.0, -4.2, 4.8, 9.6):
        make_streetlamp(G, lx, -0.45, y=0.14, h=3.85, arm_dir=1, lit=0.8, add_light=(lx in (-4.2, 4.8)))
    make_hydrant(G, 3.1, -0.52, y=0.14, col='#ba251e', ry=-0.25)
    make_street_sign(G, -5.6, -0.55, y=0.14, label='MAIN ST', sub_label='DAVIS CA', h=2.75, ry=0.28)
    make_bench(G, 5.6, -3.1, y=0.14, ry=0.04, w=1.64)
    make_trash_bin(G, 4.2, -0.68, y=0.14)
    make_newsbox(G, -3.6, -3.0, y=0.14, col='#bf2e26', label='Y2K NEWS', ry=-0.14)
    make_planter(G, -0.4, -3.55, y=0.14, w=0.76, h=0.42, seed=1)
    for (x, z, r) in ((-6.4, -2.9, 0.2), (-6.9, -2.6, -0.3), (8.2, -3.0, 0.1)):
        make_crate(G, x, z, y=0.14, w=0.58, h=0.4, d=0.44, ry=r)
    # shopping carts corral
    for i in range(3):
        c_, _ = (None, None)
        cg = grp('corral_cart', (7.6 + i * 0.22, 0.14, -1.2), (0, 0.1, 0), G)
        obj('cc', g_rbox(0.56, 0.5, 0.9, r=0.02, seg=1), mat_chrome('#c3ccd4', rough=0.3, metallic=0.85), (0, 0.72, 0), parent=cg)
    trees = [make_tree(G, x, -1.6, y=0.14, h=5.6, spread=2.1, seed=s, planter=True) for x, s in ((-8.2, 11), (6.3, 22), (-13.8, 33), (13.6, 44))]
    trees.append(make_tree(G, -1.0, 10.8, y=0.14, h=5.8, spread=2.3, seed=55, planter=True))
    clouds = [make_cloud(G, (x, y, z), scale=s, seed=k + 1) for k, (x, y, z, s) in enumerate(((-14, 19.6, -28, 1.55), (-5.2, 20.8, -27, 1.65), (2.6, 19.2, -29, 1.5), (10.5, 20.4, -28, 1.6), (-9, 24.2, -34, 1.8)))]
    birds = [_bird(G, f'bird{i}') for i in range(4)]
    # David's wagon (front faces +x); roof rack + overloaded trunk of pudding cases
    car, wheels = make_car(G, body='#6e4a2c', roof='#efe3c8', loc=(4.0, 0.0, 1.2), ry=P2, style='retro', headlights=0.7, taillights=0.9,
                           interior_col='#5a3a24', plate='PUDDNG', whitewall=True)
    rack = grp('rack', (0, 1.45, 0), parent=car)
    for i in range(6):
        _case(rack, ((i % 2) * 0.55 - 0.27, (i // 4) * 0.3, -0.7 + (i % 3) * 0.5), ry=0.06 * i, s=0.95)
    tail = grp('tail', (0, 0.6, -2.0), parent=car)
    for i in range(5):
        _case(tail, (-0.5 + i * 0.25, 0.25 + (i % 2) * 0.3, -0.25 + (i % 3) * 0.08), ry=0.2 * i, s=0.8)
    for i in range(10):
        _cup(tail, (-0.6 + i * 0.13, 0.6 + (i % 3) * 0.05, -0.2), 1.0, (0.3 * (i % 2), i, 0))
    sparks = [obj('spark', g_octa(0.03 if i % 2 else 0.02), mat_emit('#ffb347', s=12.0), (0, -30, 0), parent=G, shadow=False) for i in range(16)]
    pass_car, _ = make_car(G, body='#2a7ab8', roof='#f4ebd6', loc=(-18.0, 0.0, 7.45), ry=-P2, style='modern', headlights=0.9, taillights=0.9, interior_col='#2d2a26', plate='Y2K-99', whitewall=False)
    return {'G': G, 'clue': clue, 'trees': trees, 'clouds': clouds, 'birds': birds, 'car': car, 'wheels': wheels, 'sparks': sparks, 'pass': pass_car}

LOT = build_lot('lot', 100, 'morning_crisp')
DUSK = build_lot('lot_dusk', 600, 'golden_hour')
# finale jet ("PUDDING AIRWAYS") for lot_dusk
JET = grp('jet', (0, -40, 0), parent=DUSK['G'])
_jw = mat_car_paint('#f4f6f8', rough=0.18, metallic=0.3, coat=1.0, coat_rough=0.05)
_jr = mat_car_paint('#c0392b', rough=0.2, metallic=0.3, coat=1.0, coat_rough=0.05)
obj('fus', g_lathe([(0.0, -5.0), (0.5, -4.5), (0.95, -3.2), (1.0, 2.0), (0.8, 3.8), (0.35, 5.0), (0.0, 5.3)], 28, axis='Y'), _jw, (0, 0, 0), (0, 0, -P2), JET, smooth=True)
obj('stripe', g_cyl(1.01, 1.01, 7.0, 28, caps=False), _jr, (0, -0.1, 0), (0, 0, -P2), JET, smooth=True)
for s_ in (-1, 1):
    obj('wing', g_rbox(2.2, 0.16, 6.2, r=0.05, seg=2, top_x=0.9, top_z=0.92), _jw, (-0.4, -0.35, s_ * 3.4), (0, s_ * 0.32, s_ * 0.06), JET)
    obj('eng', g_cyl(0.42, 0.38, 1.6, 20), mat_painted_metal('#8d96a0', rough=0.25, metallic=0.8), (0.4, -0.85, s_ * 2.3), (0, 0, P2), JET, smooth=True)
    obj('htail', g_rbox(1.0, 0.1, 2.4, r=0.03, seg=1, top_x=0.8), _jw, (-4.3, 0.4, s_ * 1.3), (0, s_ * 0.35, 0), JET)
obj('fin', g_rbox(1.6, 2.2, 0.14, r=0.04, seg=2, top_x=0.5, top_dx=-0.6), _jr, (-4.2, 1.6, 0), parent=JET)
for i in range(16):
    obj('jwin', g_cyl(0.11, 0.11, 0.02, 12), mat_emit('#ffe9b0', s=4.0), (-2.6 + i * 0.33, 0.3, 1.0), (P2, 0, 0), JET, shadow=False)
make_text_3d('livery', 'PUDDING AIRWAYS', mat_toon('#1d4f91'), size=0.42, loc=(0.4, -0.15, 1.02), parent=JET)
JET_TRAIL = [obj('trail', g_blob(0.5, 10, 8, seed=90 + i, amp=0.2), mat_cloud(), (0, -40, 0), parent=DUSK['G'], smooth=True, shadow=False) for i in range(10)]
DUSK_CUP = _cup(DUSK['G'], (0, -40, 0), 1.4)

# ==================================================================== 3. HOME (night: time-of-day shift)
SET_X['home'] = 200
HM = grp('set_home', (200, 0, 0))
SETS['home'] = HM
SET_LOOK['home'] = {'preset': 'moody_interior', 'exposure': 0.62, 'fill_energy': 120.0, 'fill_color': (0.55, 0.62, 1.0), 'rim_energy': 140.0,
                    'practical_scale': 2.2, 'sun_energy': 0.9, 'card_lit_mix': 0.18}
room(HM, 11.6, 8.8, 3.3, mat_stucco('#c9d4e6', '#a6b3c9', scale=3.2, bump=0.2), mat_wood('#9a6a40', '#634022', scale=2.4, axis='X', world_space=True), ceilcol='#e8e6e0', ink_trim='#5c3a22', wainscot=False)
obj('hm_ceil', g_plane(11.6, 8.8), mat_stucco('#e8e6e0', '#cfcac0', scale=4.0, bump=0.08), (0, 3.3, 0), (P2, 0, 0), HM, shadow=False)
# garage half: concrete slab, oil stain, pegboard, workbench, garage door panels on left wall
obj('slab', g_plane(6.2, 8.8), mat_concrete('#a9a49b', '#8a857c', scale=3.0), (-2.7, 0.004, 0), (-P2, 0, 0), HM, shadow=False)
obj('oil', g_circle(0.5), mat_toon('#4a4640', rough=0.2, spec=0.7), (-3.6, 0.006, 0.6), (-P2, 0, 0), HM, shadow=False)
_gd = grp('gdoor', (-5.78, 1.2, 0.4), (0, P2, 0), HM)
for r_ in range(4):
    obj('gp', g_rbox(3.4, 0.56, 0.06, r=0.02, seg=2), mat_painted_metal('#e9e6df', rough=0.4, metallic=0.2), (0, -0.85 + r_ * 0.6, 0), parent=_gd)
    for c_ in range(4):
        obj('gpi', g_rbox(0.7, 0.36, 0.02, r=0.02, seg=1), mat_painted_metal('#dcd8cf', rough=0.45, metallic=0.2), (-1.2 + c_ * 0.8, -0.85 + r_ * 0.6, 0.04), parent=_gd)
obj('peg', g_rbox(2.4, 1.2, 0.03), mat_wood('#c49a6c', '#a07a50', scale=10.0), (-3.6, 1.7, -4.36), parent=HM)
for i in range(7):
    obj('tool', g_rbox(0.05, 0.4 + (i % 3) * 0.1, 0.03, r=0.01, seg=1), mat_painted_metal(('#c0392b', '#2b3f73', '#f2c14e')[i % 3], rough=0.3, metallic=0.6), (-4.6 + i * 0.32, 1.75, -4.32), (0, 0, 0.1 * (i % 2)), HM)
obj('wb', g_rbox(2.2, 0.08, 0.7, r=0.01, seg=1), mat_wood('#8a5732', '#523018', scale=4.0), (-3.6, 0.9, -4.0), parent=HM)
for x in (-4.6, -2.6):
    obj('wbl', g_rbox(0.08, 0.9, 0.6), mat_wood('#6e4824', '#452b14', scale=4.0), (x, 0.45, -4.0), parent=HM)
obj('vise', g_rbox(0.2, 0.15, 0.18, r=0.02, seg=1), mat_painted_metal('#2f5d8a', rough=0.35, metallic=0.7), (-2.9, 1.02, -3.85), parent=HM)
# step ladder (David on top step in g1)
_ld = grp('ladder', (-1.55, 0, -1.85), parent=HM)
_lm = mat_painted_metal('#c9ccd2', rough=0.3, metallic=0.8)
for s_ in (-1, 1):
    obj('lr', g_rbox(0.05, 1.3, 0.05), _lm, (s_ * 0.25, 0.62, 0.2), (-0.18, 0, 0), _ld)
    obj('lb', g_rbox(0.05, 1.3, 0.05), _lm, (s_ * 0.25, 0.62, -0.2), (0.18, 0, 0), _ld)
for k in range(3):
    obj('step', g_rbox(0.55, 0.04, 0.16), _lm, (0, 0.2 + k * 0.2, 0.12 - k * 0.04), parent=_ld)
obj('top', g_rbox(0.6, 0.05, 0.4, r=0.01, seg=1), mat_painted_metal('#e67e22', rough=0.4, metallic=0.3), (0, 0.6, 0), parent=_ld)
# partition wall with doorway between garage and living room
obj('part', g_rbox(0.14, 3.3, 2.4), mat_stucco('#c9d4e6', '#a6b3c9', scale=3.2), (0.4, 1.65, -3.2), parent=HM)
obj('dframe', g_rbox(0.2, 0.12, 1.0), mat_wood('#f2ece0', '#d8cfbe', scale=6.0), (0.4, 2.2, -1.5), parent=HM)
# pudding towers (grow by y-scale; reach the ceiling at the BONK)
HM_TOWERS = []
for (x, z, n) in ((-2.6, -2.9, 10), (-4.4, -2.0, 9), (-0.8, -3.4, 10), (-4.8, 1.4, 8), (1.3, -3.9, 9), (4.8, -3.6, 8), (5.0, -0.5, 7), (2.6, 1.2, 6)):
    t = grp('tower', (x, 0, z), parent=HM)
    for k in range(n):
        _case(t, (0.02 * math.sin(k * 1.7), k * 0.305, 0.02 * math.cos(k * 2.3)), ry=0.12 * math.sin(k * 3.1))
    HM_TOWERS.append(t)
HM_BONK = [obj('bonk', g_octa(0.05 + 0.02 * (k % 2)), mat_emit('#fff2a8', s=8.0), (-2.6, 3.2, -2.9), parent=HM, shadow=False) for k in range(8)]
_rh = random.Random(11)
for i in range(60):
    _cup(HM, (_rh.uniform(-4.5, 5.2), 0.0, _rh.uniform(-2.8, 2.6)), 1.0, (_rh.uniform(-1.5, 1.5), _rh.uniform(0, 6.3), _rh.uniform(-1.5, 1.5)))
# living room: rug, sofa buried in cups, CRT TV, floor lamp, night window with moon
obj('rug', g_rbox(3.6, 0.01, 2.4, r=0.005, seg=1), mat_fabric('#8f2943', '#5c1628', scale=24.0), (3.0, 0.006, -2.0), parent=HM, shadow=False)
_sf = grp('sofa', (3.1, 0, -3.3), parent=HM)
_sfm = mat_fabric('#2a9d8f', '#1d6b62', scale=30.0)
obj('sb', g_rbox(2.2, 0.42, 0.9, r=0.08, seg=3), _sfm, (0, 0.25, 0), parent=_sf)
obj('sbk', g_rbox(2.2, 0.62, 0.24, r=0.08, seg=3), _sfm, (0, 0.72, -0.36), parent=_sf)
for s_ in (-1, 1):
    obj('sa', g_rbox(0.24, 0.6, 0.9, r=0.08, seg=3), _sfm, (s_ * 1.1, 0.4, 0), parent=_sf)
    obj('sc', g_rbox(0.95, 0.16, 0.7, r=0.06, seg=3), mat_fabric('#34b3a4', '#1d6b62', scale=30.0), (s_ * 0.5, 0.52, 0.05), parent=_sf)
for i in range(22):
    _cup(_sf, (_rh.uniform(-0.9, 0.9), 0.62 + _rh.uniform(0, 0.25), _rh.uniform(-0.2, 0.3)), 1.0, (_rh.uniform(-1, 1), _rh.uniform(0, 6), _rh.uniform(-1, 1)))
_tvh = grp('tvh', (5.1, 0, -1.9), (0, -1.1, 0), HM)
obj('tvst', g_rbox(0.9, 0.5, 0.5, r=0.02, seg=1), mat_wood('#5a3a22', '#3a2414', scale=5.0), (0, 0.25, 0), parent=_tvh)
obj('tvb', g_rbox(0.8, 0.62, 0.6, r=0.06, seg=2, top_x=0.9, top_z=0.9), mat_painted_metal('#3a3a40', rough=0.4, metallic=0.2), (0, 0.82, 0), parent=_tvh)
HM_TVSCR = obj('tvs', g_plane(0.62, 0.46), mat_emit('#9fb8d9', s=2.4, unique=True), (0, 0.82, 0.305), parent=_tvh, shadow=False)
obj('ant', g_cyl(0.008, 0.008, 0.5, 6), mat_chrome(), (0.15, 1.3, 0), (0, 0, -0.5), _tvh)
obj('ant2', g_cyl(0.008, 0.008, 0.5, 6), mat_chrome(), (-0.15, 1.3, 0), (0, 0, 0.5), _tvh)
_fl = grp('flamp', (1.4, 0, -4.0), parent=HM)
obj('fl_p', g_cyl(0.02, 0.02, 1.6, 8), mat_chrome('#b08d57', rough=0.3), (0, 0.8, 0), parent=_fl)
obj('fl_b', g_cyl(0.18, 0.2, 0.04, 16), mat_chrome('#b08d57', rough=0.3), (0, 0.02, 0), parent=_fl)
obj('fl_s', g_cyl(0.18, 0.26, 0.3, 18, caps=False), mat_emit('#ffd9a0', s=2.5, practical_kind='lamp'), (0, 1.7, 0), parent=_fl, smooth=True, shadow=False)
lamp(HM, 1.4, 1.6, -3.85, energy=160.0, col=(1.0, 0.78, 0.5), r=0.2)
lamp(HM, -2.4, 3.0, -1.0, energy=140.0, col=(1.0, 0.9, 0.75), r=0.3)
obj('bulb', g_sphere(0.07, 12, 8), mat_emit('#fff2cc', s=8.0, practical_kind='lamp'), (-2.4, 3.15, -1.0), parent=HM, shadow=False)
_window_glow(HM, (3.2, 1.9, -4.37), 1.8, 1.2, col_top='#2b4a9a', s=1.8, mull=1)
obj('moon_w', g_circle(0.14), mat_emit('#f6f1d0', s=6.0), (3.6, 2.2, -4.42), parent=HM, shadow=False)
for i in range(14):
    obj('star', g_octa(0.012), mat_emit('#ffffff', s=6.0), (2.4 + (i * 0.37) % 1.6, 1.4 + (i * 0.53) % 0.95, -4.43), parent=HM, shadow=False)
HM_TALLY = {k: _framed_board(HM, f'tally{k}', f'tally{k}', 1.6, 1.0, (1.95, 2.05, -3.95 + 0.002 * k), frame_col='#6b4a2b', emit_s=0.75) for k in range(4)}
HM_CLUE = _halo(HM, 'hm_tally', (1.95, 1.4, -3.7), col='#ffd166', energy=5.0, spot=80.0, scale=0.7)
HM_HH, HM_MH, HM_SH = _clock(HM, (-1.0, 2.55, -4.36), r=0.3)
PROP['qmark'] = grp('qmark', (0, -30, 0), parent=HM)
make_text_3d('q', '?', mat_toon('#f2c14e', rough=0.3, spec=0.6), size=0.9, extrude=0.08, loc=(0, 0, 0), parent=PROP['qmark'])
HM_MOTHS = [_fly(HM, f'moth{i}') for i in range(3)]

# ==================================================================== 4. HALL (golden hour)
SET_X['hall'] = 300
HL = grp('set_hall', (300, 0, 0))
SETS['hall'] = HL
SET_LOOK['hall'] = {'preset': 'golden_hour', 'exposure': 0.38, 'fill_energy': 220.0, 'fill_color': (1.0, 0.9, 0.78), 'rim_energy': 120.0, 'practical_scale': 1.4}
room(HL, 12.4, 8.8, 4.0, mat_stucco('#f1dcb8', '#d6bd94', scale=3.0, bump=0.2), mat_wood('#b07a48', '#7a4f2a', scale=2.0, axis='X', world_space=True), ceilcol='#f2ead8', ink_trim='#6b4428', wainscot=True)
obj('hl_ceil', g_plane(12.4, 8.8), mat_wood('#d9b98c', '#b8956a', scale=2.0, axis='X'), (0, 4.0, 0), (P2, 0, 0), HL, shadow=False)
for x in (-4.5, -1.5, 1.5, 4.5):
    obj('beam', g_rbox(0.22, 0.26, 8.8, r=0.02, seg=1), mat_wood('#7a4f2a', '#4d2f17', scale=3.0), (x, 3.86, 0), parent=HL)
for x in (-1.8, 1.4, 4.6):
    _window_glow(HL, (x, 2.2, -4.36), 1.6, 1.9, col_top='#ffcf8a', s=3.2, mull=1, frame='#f6efe0')
# double doors (swing open on "You see")
HL_DOORS = []
for s_ in (-1, 1):
    hinge = grp('hinge', (-4.2 + s_ * 0.75, 0, -4.32), parent=HL)
    obj('door', g_rbox(0.74, 2.3, 0.06, r=0.02, seg=2), mat_wood('#8a4f2a', '#5a3018', scale=4.0, axis='Y'), (-s_ * 0.37, 1.15, 0), parent=hinge)
    obj('dwin', g_plane(0.4, 0.6), mat_emit('#ffd08a', s=3.0), (-s_ * 0.37, 1.65, 0.035), parent=hinge, shadow=False)
    obj('knob', g_sphere(0.04, 10, 8), mat_chrome('#d4a84a'), (-s_ * 0.66, 1.05, 0.06), parent=hinge, smooth=True)
    HL_DOORS.append((hinge, s_))
obj('doorlight', g_plane(1.5, 2.3), mat_emit('#ffd08a', s=4.5, practical_kind='window'), (-4.2, 1.15, -4.42), parent=HL, shadow=False)
obj('dlintel', g_rbox(1.8, 0.16, 0.12, r=0.02, seg=1), mat_wood('#f2ece0', '#d8cfbe', scale=6.0), (-4.2, 2.4, -4.32), parent=HL)
_framed_board(HL, 'fdrive', 'food_drive', 3.4, 0.8, (0.9, 3.35, -4.3), frame_col='#7a1d16', emit_s=0.7)
HL_FLAGS = _bunting(HL, -5.8, 5.8, 3.6, -2.4) + _bunting(HL, -5.8, 5.8, 3.5, 0.2)
# long peeling table with cloth, cups, peeled labels, scissors, label bin
_tb = grp('table', (0, 0, -1.9), parent=HL)
obj('cloth', g_rbox(4.2, 0.04, 1.0, r=0.01, seg=1), mat_fabric('#f4efe2', '#d8d0bd', scale=30.0), (0, 0.76, 0), parent=_tb)
obj('skirt', g_rbox(4.2, 0.6, 0.02), mat_fabric('#c0392b', '#8f2a20', scale=30.0), (0, 0.46, 0.5), parent=_tb)
for x in (-1.9, 1.9):
    for z in (-0.4, 0.4):
        obj('tl', g_cyl(0.025, 0.025, 0.74, 8), mat_chrome('#8a939c'), (x, 0.37, z), parent=_tb)
_rt = random.Random(21)
for i in range(46):
    _cup(_tb, (_rt.uniform(-1.9, 1.9), 0.78, _rt.uniform(-0.4, 0.3)), 1.0, (0, _rt.uniform(0, 6.3), 0))
for i in range(30):
    obj('lbl', g_rbox(0.08, 0.004, 0.05), mat_tex('cup_label', rough=0.5), (_rt.uniform(-1.8, 1.8), 0.785, _rt.uniform(-0.4, 0.4)), (0, _rt.uniform(0, 6.3), 0), _tb, shadow=False, share='peeled_lbl')
_framed_board(HL, 'peel', 'peel_station', 1.1, 0.37, (0, 1.2, -1.75), frame_col='#13345f', emit_s=0.6)
obj('lbin', g_cyl(0.28, 0.24, 0.6, 20), mat_painted_metal('#2b3f73', rough=0.4, metallic=0.3), (2.6, 0.3, -2.2), parent=HL, smooth=True)
make_text_3d('lbint', 'LABELS', mat_toon('#ffffff'), size=0.09, loc=(2.6, 0.4, -1.93), parent=HL)
HL_LABELS = [obj('flbl', g_rbox(0.1, 0.004, 0.06), mat_tex('cup_label', rough=0.5), (0, -30, 0), parent=HL, shadow=False, share='peeled_lbl') for _ in range(14)]
# folding chairs, crates & a case pyramid by the door, donation sign, plants, fan
for i, x in enumerate((-1.2, 0.0, 1.2)):
    ch = grp('chair', (x, 0, -2.7), (0, math.pi + 0.1 * i, 0), HL)
    obj('cs', g_rbox(0.42, 0.04, 0.4, r=0.01, seg=1), mat_painted_metal('#6b7a8c', rough=0.4, metallic=0.5), (0, 0.46, 0), parent=ch)
    obj('cb', g_rbox(0.42, 0.36, 0.03, r=0.01, seg=1), mat_painted_metal('#6b7a8c', rough=0.4, metallic=0.5), (0, 0.72, -0.19), parent=ch)
for (x, z, n) in ((-5.4, -3.6, 6), (-3.0, -3.8, 4), (5.6, -1.2, 5)):
    t = grp('tw', (x, 0, z), parent=HL)
    for k in range(n):
        _case(t, (0, k * 0.305, 0), ry=0.1 * math.sin(k * 2.0))
for (x, z) in ((-5.2, -1.4), (-4.6, 0.8), (5.4, 1.0)):
    make_crate(HL, x, z, y=0.0, w=0.6, h=0.42, d=0.45, ry=0.2 * x)
_plant(HL, -5.6, -2.6, s=1.5, seed=4)
_plant(HL, 5.7, -3.9, s=1.5, seed=6)
HL_FAN = _ceiling_fan(HL, (0.0, 3.6, -0.6))
HL_MOTES = [obj('mote', g_sphere(0.012 + (i % 3) * 0.006, 6, 4), mat_emit('#ffe9b0', s=5.0), (0, -30, 0), parent=HL, shadow=False) for i in range(16)]
# bottle-return machine (analogy) at (4.3, 0, -3.1)
_bm = grp('bmach', (4.3, 0, -3.1), parent=HL)
obj('bm_body', g_rbox(0.95, 1.9, 0.7, r=0.04, seg=2), mat_painted_metal('#1b7a46', rough=0.35, metallic=0.4), (0, 0.95, 0), parent=_bm)
obj('bm_trim', g_rbox(0.97, 0.06, 0.72, r=0.01, seg=1), mat_chrome('#d9dee3'), (0, 1.9, 0), parent=_bm)
obj('bm_hole_r', g_torus(0.14, 0.03, 24, 8), mat_chrome('#d9dee3'), (0, 1.25, 0.36), parent=_bm, smooth=True)
obj('bm_hole', g_circle(0.13), mat_toon('#0b0f16', rough=0.9), (0, 1.25, 0.352), parent=_bm, shadow=False)
HL_MSCR = obj('bm_scr', g_plane(0.4, 0.22), mat_emit('#5dff8a', s=2.5, unique=True), (0, 1.62, 0.352), parent=_bm, shadow=False)
obj('bm_slot', g_rbox(0.5, 0.08, 0.12, r=0.01, seg=1), mat_painted_metal('#0b0f16', rough=0.5), (0, 0.8, 0.36), parent=_bm)
obj('bm_tray', g_rbox(0.5, 0.06, 0.3, r=0.01, seg=1), mat_chrome('#c3ccd4'), (0, 0.6, 0.48), parent=_bm)
_framed_board(HL, 'bret', 'bottle_return', 0.9, 0.54, (4.3, 2.3, -2.75), frame_col='#13345f', emit_s=0.8)
for i in range(3):
    cr = grp('bcrate', (3.3 + i * 0.05, 0.3 * i, -3.7), parent=HL)
    obj('bc', g_rbox(0.6, 0.3, 0.42, r=0.02, seg=1), mat_painted_metal('#e9c46a', rough=0.5, metallic=0.1), (0, 0.15, 0), parent=cr)
    for k in range(6):
        _bottle(cr, (-0.2 + (k % 3) * 0.2, 0.05, -0.1 + (k // 3) * 0.2), 0.8)
PROP['bottle'] = _bottle(HL, (0, -30, 0), 1.6)
HL_COINS = [_coin(HL, (0, -30, 0), 0.05) for _ in range(10)]
HL_PLANES = [_paper_plane(HL, f'hlp{i}', s=1.3 + (i % 3) * 0.3, col=('#fbfaf4', '#cfe8ff', '#ffe9a8')[i % 3]) for i in range(14)]
HL_CLUE = _halo(HL, 'hl_mach', (4.3, 0.62, -2.5), col='#9be04a', energy=6.0, spot=70.0, scale=0.7)

# ==================================================================== 5. OFFICE (moody)
SET_X['office'] = 400
OF = grp('set_office', (400, 0, 0))
SETS['office'] = OF
SET_LOOK['office'] = {'preset': 'moody_interior', 'exposure': 0.72, 'fill_energy': 110.0, 'fill_color': (0.6, 0.68, 1.0), 'rim_energy': 160.0, 'practical_scale': 2.2, 'card_lit_mix': 0.18}
room(OF, 9.4, 7.6, 3.5, mat_stucco('#2e5e57', '#1f443f', scale=3.0, bump=0.2), mat_wood('#6f4425', '#432714', scale=2.2, axis='X', world_space=True), ceilcol='#d8d2c4', ink_trim='#3a2414', wainscot=True)
obj('of_ceil', g_plane(9.4, 7.6), mat_stucco('#d8d2c4', '#bdb6a6', scale=4.0, bump=0.08), (0, 3.5, 0), (P2, 0, 0), OF, shadow=False)
desk(OF, 0.0, -2.0, col='#7a4a26', w=1.8, d=0.8, h=0.76, banker_lamp=True)
# barcode mountain on the desk + adding machine with spilling tape
_ro = random.Random(31)
for i in range(70):
    obj('bc', g_rbox(0.09, 0.004, 0.06), mat_tex('cup_label', rough=0.5), (_ro.uniform(-0.6, 0.6), 0.79 + _ro.uniform(0, 0.25) * (1 - abs(_ro.uniform(-1, 1))), -2.0 + _ro.uniform(-0.3, 0.3)),
        (_ro.uniform(-0.4, 0.4), _ro.uniform(0, 6.3), _ro.uniform(-0.4, 0.4)), OF, shadow=False, share='peeled_lbl')
_am = grp('addm', (0.55, 0.79, -1.85), (0, -0.3, 0), OF)
obj('am_b', g_rbox(0.34, 0.12, 0.38, r=0.02, seg=2, top_z=0.8), mat_painted_metal('#8a8f96', rough=0.35, metallic=0.6), (0, 0.06, 0), parent=_am)
for r_ in range(3):
    for c_ in range(4):
        obj('key', g_cyl(0.018, 0.018, 0.02, 10), mat_toon('#f4f1ea' if c_ < 3 else '#e67e22'), (-0.1 + c_ * 0.065, 0.13, 0.08 - r_ * 0.06), parent=_am, shadow=False)
obj('am_roll', g_cyl(0.05, 0.05, 0.12, 14), mat_toon('#fffdf4'), (0, 0.2, -0.15), (0, 0, P2), _am)
OF_TAPE = obj('tape', g_plane(0.1, 1.0), mat_toon('#fffdf4', rough=0.6), (0, 0, 0), parent=_am, shadow=False)
OF_TAPE.rotation_euler = (-0.25, 0, 0)
# flip counter board (5 states)
OF_CNT = {k: obj(f'cnt{k}', g_plane(2.6, 0.85), _mat_screen(f'cnt{k}', emit_s=1.4) if k < 4 else mat_tex('cnt4', unlit=True), (0, 2.45, -3.74 + 0.003 * k), parent=OF, shadow=False) for k in range(5)}
_cnt_glow = _mat_screen('cnt4', emit_s=1.6)
OF_CNT[4].data.materials[0] = _cnt_glow
OF_CNT_SOCK = _emit_socket(_cnt_glow)
obj('cnt_frame', g_rbox(2.8, 1.05, 0.08, r=0.03, seg=2), mat_painted_metal('#2a1f18', rough=0.4, metallic=0.3), (0, 2.45, -3.79), parent=OF)
_framed_board(OF, 'dept', 'miles_dept', 1.9, 0.52, (2.9, 2.85, -3.75), frame_col='#1a2a4a', emit_s=0.8)
# filing cabinets + shelves + window with city night + wall clock + fan + posters
for i in range(3):
    fc = grp('fcab', (-4.3, 0, -3.0 + i * 0.75), (0, P2, 0), OF)
    obj('fcb', g_rbox(0.7, 1.35, 0.6, r=0.02, seg=1), mat_painted_metal('#7d8a7a', rough=0.35, metallic=0.5), (0, 0.675, 0), parent=fc)
    for k in range(3):
        obj('fd', g_rbox(0.6, 0.36, 0.02, r=0.01, seg=1), mat_painted_metal('#8d9a8a', rough=0.35, metallic=0.5), (0, 0.25 + k * 0.42, 0.31), parent=fc)
        obj('fh', g_rbox(0.14, 0.03, 0.03, r=0.005, seg=1), mat_chrome('#d4a84a'), (0, 0.36 + k * 0.42, 0.33), parent=fc)
shelf(OF, 3.6, -3.55, rows=4, w=1.4, h=2.0)
_window_glow(OF, (4.68, 1.9, -0.8), 1.5, 1.3, col_top='#25407a', s=1.6, ry=-P2, mull=1, frame='#3a2a1d')
for i in range(10):
    obj('city', g_box(0.05, 0.08, 0.02), mat_emit('#ffd27a', s=6.0), (4.66, 1.4 + (i * 0.17) % 0.8, -1.4 + (i * 0.31) % 1.2), parent=OF, shadow=False)
OF_HH, OF_MH, OF_SH = _clock(OF, (-1.8, 2.75, -3.76), r=0.26)
OF_FAN = _ceiling_fan(OF, (1.5, 3.1, -1.0))
_framed_board(OF, 'moonp', 'moon_poster', 0.75, 0.96, (-4.66, 1.9, 0.6), rot=(0, P2, 0), frame_col='#0f1b3d', emit_s=0.6)
_plant(OF, 2.2, -3.4, s=1.2, seed=9)
lamp(OF, 0.0, 3.0, -1.0, energy=150.0, col=(1.0, 0.85, 0.65), r=0.3)
lamp(OF, -2.7, 2.0, -1.4, energy=90.0, col=(0.7, 0.8, 1.0), r=0.3)
# moon model + orbiting toy plane (hanging on a wire)
OF_MOON = grp('moon', (-2.7, 2.5, -2.4), parent=OF)
obj('moon_s', g_sphere(0.42, 28, 18), mat_concrete('#d9d6cc', '#9c978a', scale=3.0), (0, 0, 0), parent=OF_MOON, smooth=True)
for i in range(9):
    obj('crater', g_cyl(0.06 + (i % 3) * 0.03, 0.04, 0.02, 14), mat_concrete('#a9a498', '#7c776b', scale=6.0), (0, 0, 0), (0, 0, 0), OF_MOON).location = (
        0.41 * math.cos(i * 1.9) * math.cos(i * 0.7), 0.41 * math.sin(i * 0.7), 0.41 * math.sin(i * 1.9) * math.cos(i * 0.7))
obj('mwire', g_cyl(0.004, 0.004, 0.6, 6), mat_chrome(), (0, 0.72, 0), parent=OF_MOON, shadow=False)
obj('orbit_ring', g_torus(0.85, 0.006, 64, 4), mat_emit('#9fd2f5', s=2.0), (0, 0, 0), (0.25, 0, 0), OF_MOON, shadow=False)
OF_PLANE_PIV = grp('opiv', (0, 0, 0), (0.25, 0, 0), OF_MOON)
OF_TOY = grp('toy', (0.85, 0, 0), parent=OF_PLANE_PIV)
obj('tf', g_cyl(0.035, 0.03, 0.32, 12), mat_toon('#f4f6f8', rough=0.3), (0, 0, 0), (P2, 0, 0), OF_TOY, smooth=True)
obj('tw', g_rbox(0.34, 0.012, 0.08, r=0.004, seg=1), mat_toon('#c0392b'), (0, 0, 0.02), parent=OF_TOY)
obj('tt', g_rbox(0.12, 0.08, 0.012, r=0.004, seg=1), mat_toon('#c0392b'), (0, 0.04, -0.13), parent=OF_TOY)
OF_STARS = [obj('star', g_octa(0.03), mat_emit('#fff2a8', s=7.0), (-2.7 + 0.9 * math.cos(i), 2.5 + 0.6 * math.sin(i * 1.7), -2.4 + 0.5 * math.sin(i)), parent=OF, shadow=False) for i in range(8)]
# tax form + DEDUCTED stamp overlay
PROP['taxform'] = grp('taxform', (0, -30, 0), parent=OF)
obj('tfp', g_rbox(0.56, 0.72, 0.006, r=0.003, seg=1), mat_toon('#f4f7f1'), (0, 0, -0.005), parent=PROP['taxform'])
obj('tff', g_plane(0.55, 0.71), mat_tex('tax_form', unlit=True), (0, 0, 0.0), parent=PROP['taxform'], shadow=False)
OF_STAMP = obj('stamp', g_plane(0.5, 0.22), mat_tex('stamp', unlit=True, alpha=True), (0, -0.05, 0.01), (0, 0, 0.25), PROP['taxform'], shadow=False)
OF_DUST = [obj('dust', g_sphere(0.01, 6, 4), mat_emit('#ffe9b0', s=4.0), (0, -30, 0), parent=OF, shadow=False) for _ in range(12)]

# ==================================================================== 6. CABIN (first class at sunset)
SET_X['cabin'] = 500
CB = grp('set_cabin', (500, 0, 0))
SETS['cabin'] = CB
SET_LOOK['cabin'] = {'preset': 'golden_hour', 'exposure': 0.42, 'fill_energy': 200.0, 'fill_color': (1.0, 0.9, 0.8), 'rim_energy': 110.0, 'practical_scale': 1.4, 'sun_elev': 12.0, 'sun_azim': 160.0}
obj('cb_floor', g_plane(14.0, 3.4), mat_fabric('#22305e', '#141d3d', scale=26.0), (0, 0, 0), (-P2, 0, 0), CB)
_wall = mat_painted_metal('#efe9df', rough=0.5, metallic=0.05)
# window wall at z=-1.55 with real openings (x centers), y 1.0..1.5
_WX = (-4.5, -3.0, -1.5, 0.0, 1.5, 3.0, 4.5)
obj('w_low', g_box(14.0, 1.0, 0.1), _wall, (0, 0.5, -1.6), parent=CB)
obj('w_high', g_box(14.0, 0.75, 0.1), _wall, (0, 1.88, -1.6), (0.35, 0, 0), CB)
for i in range(len(_WX) + 1):
    xa = -7.0 if i == 0 else _WX[i - 1] + 0.22
    xb = 7.0 if i == len(_WX) else _WX[i] - 0.22
    obj('pier', g_box(xb - xa, 0.52, 0.1), _wall, ((xa + xb) / 2, 1.26, -1.6), parent=CB)
for x in _WX:
    obj('wring', g_torus(0.25, 0.04, 28, 8), mat_toon('#f7f4ee', rough=0.4), (x, 1.26, -1.54), parent=CB, smooth=True).scale = (0.9, 1.15, 1.0)
    obj('shade', g_rbox(0.44, 0.1, 0.03, r=0.01, seg=1), mat_toon('#d9d2c3'), (x, 1.47, -1.53), parent=CB)
obj('bins', g_rbox(14.0, 0.42, 0.62, r=0.04, seg=2), mat_painted_metal('#f4f1ea', rough=0.45, metallic=0.1), (0, 2.12, -1.18), parent=CB)
for x in _WX:
    obj('latch', g_rbox(0.16, 0.05, 0.02, r=0.01, seg=1), mat_chrome('#c3ccd4'), (x, 1.98, -0.86), parent=CB)
obj('ceil', g_plane(14.0, 3.4), mat_painted_metal('#f4f1ea', rough=0.5), (0, 2.3, 0.2), (P2, 0, 0), CB, shadow=False)
obj('strip', g_rbox(14.0, 0.02, 0.08, r=0.005, seg=1), mat_emit('#ffe6c4', s=4.0, practical_kind='lamp'), (0, 2.28, 0.1), parent=CB, shadow=False)
obj('aisle_w', g_box(14.0, 2.3, 0.1), _wall, (0, 1.15, 1.7), parent=CB)
obj('bulk', g_rbox(0.1, 2.3, 3.3), mat_wood('#7a4a26', '#4d2f17', scale=4.0), (3.4, 1.15, 0.05), parent=CB)
_framed_board(CB, 'fc', 'first_class', 1.4, 0.37, (3.33, 1.85, 0.2), rot=(0, -P2, 0), frame_col='#22305e', emit_s=0.9)
CB_BELT = obj('belt_sign', g_rbox(0.3, 0.12, 0.02, r=0.01, seg=1), mat_emit('#ffd23f', s=3.0, unique=True), (1.2, 2.23, -0.85), parent=CB, shadow=False)
# backdrop sky + streaming 3D clouds outside the windows
obj('skyback', g_plane(60, 16), _mat_screen('sunset_window', emit_s=1.9), (0, 2.0, -14.0), parent=CB, shadow=False)
CB_CLOUDS = [make_cloud(CB, (-20 + i * 6.5, -0.5 + (i % 3) * 0.9, -6.0 - (i % 4) * 1.8), scale=0.55 + (i % 3) * 0.2, seed=40 + i) for i in range(8)]
# first-class seats (David's at x=0)
def _seat(x, z, ry=0.35):
    g = grp('seat', (x, 0, z), (0, ry, 0), CB)
    lm = mat_fabric('#7a2f2a', '#4d1b18', scale=18.0)
    obj('base', g_rbox(0.72, 0.42, 0.72, r=0.06, seg=2), lm, (0, 0.23, 0), parent=g)
    obj('back', g_rbox(0.7, 0.95, 0.2, r=0.08, seg=3), lm, (0, 0.82, -0.32), (-0.12, 0, 0), g)
    obj('head', g_rbox(0.5, 0.2, 0.16, r=0.06, seg=2), mat_fabric('#f4efe2', '#d8d0bd', scale=20.0), (0, 1.25, -0.4), (-0.12, 0, 0), g)
    for s_ in (-1, 1):
        obj('arm', g_rbox(0.12, 0.2, 0.68, r=0.04, seg=2), mat_wood('#7a4a26', '#4d2f17', scale=5.0), (s_ * 0.42, 0.55, 0), parent=g)
    obj('tbl', g_rbox(0.4, 0.03, 0.34, r=0.01, seg=1), mat_wood('#a57446', '#6e4824', scale=5.0), (0.62, 0.62, 0.05), parent=g)
    return g
for x in (-3.0, -1.5, 0.0, 1.6):
    _seat(x, -0.95)
obj('glass_c', g_cyl(0.03, 0.025, 0.1, 12), mat_toon('#e9f6ff', rough=0.1, spec=0.8), (0.55, 0.69, -0.85), parent=CB, smooth=True)
# Gloria's trolley + unrolling receipt + pudding on tray
_tr = grp('trolley', (1.65, 0, 0.45), parent=CB)
obj('tb', g_rbox(0.4, 1.0, 0.75, r=0.03, seg=2), mat_chrome('#c3ccd4', rough=0.25, metallic=0.85), (0, 0.5, 0), parent=_tr)
for k in range(3):
    obj('tdr', g_rbox(0.02, 0.26, 0.6, r=0.01, seg=1), mat_painted_metal('#22305e', rough=0.4), (0.21, 0.25 + k * 0.3, 0), parent=_tr)
for k in range(4):
    _bottle(_tr, (-0.1 + (k % 2) * 0.2, 1.0, -0.2 + (k // 2) * 0.3), 0.55, liquid='#c0392b')
CB_RECEIPT = obj('receipt', g_plane(0.22, 1.0), mat_tex('receipt', unlit=True), (1.25, 1.05, 0.3), parent=CB, shadow=False)
CB_TRAYCUP = _cup(CB, (0, -30, 0), 1.0)

# ==================================================================== per-frame life (layer F) + story props
def _flap(wl, wr, t, sp=40.0):
    a = 0.7 * math.sin(t * sp)
    wl.rotation_euler = (0, 0, 0.6 + a)
    wr.rotation_euler = (0, 0, -0.6 - a)

def _lot_life(L, f, t, P, dusk=False):
    for i, c in enumerate(L['clouds']):
        c.location = ((-14, -5.2, 2.6, 10.5, -9)[i] + ((f * 0.014 + i * 4.0) % 28.0) - 5.0, c.location[1], c.location[2])
    for i, tr in enumerate(L['trees']):
        tr.rotation_euler = (0.012 * math.sin(f * 0.05 + i), 0.0, 0.014 * math.sin(f * 0.042 + i * 1.4))
    for i, (bg, wl, wr) in enumerate(L['birds']):
        bg.location = (14.0 - ((t * (1.8 + i * 0.25) + i * 6.0) % 30.0), 7.5 + (i % 2) * 1.3 + 0.3 * math.sin(t * 2 + i), -9.0 - i)
        _flap(wl, wr, t, 9.0)
    L['pass'].location = (22.0 - ((f * 0.2) % 46.0), 0.0, 7.45)
    cx = float(P.get('car_x', 4.0))
    sag = float(P.get('car_sag', 0.15))
    L['car'].location = (cx, -0.05 * sag, 1.2)
    L['car'].rotation_euler = (-0.07 * sag, P2, 0)
    for w in L['wheels']:
        w.rotation_euler = (cx * 2.9, 0, 0)
    sp = float(P.get('sparks', 0))
    for i, s in enumerate(L['sparks']):
        show(s, sp > 0.5)
        if sp > 0.5:
            ph = (t * 2.4 + i * 0.137) % 1.0
            s.location = (cx - 2.25 - ph * 0.9, 0.05 + 0.35 * math.sin(ph * math.pi) * (0.6 + (i % 3) * 0.3), 1.2 + ((i * 37) % 10 - 5) * 0.09)
            s.scale = (1 - ph,) * 3
    g = float(P.get('sign_glow', 0))
    set_clue_glow(L['clue'], strength=g, visible=g > 0.01, frame=f)

def animate_sets(f, setname, P=None):
    P = P or {}
    t = f / 30.0
    if setname == 'market':
        for i, tb in enumerate(MK_TUBES):
            if i == 3:
                s = 0.25 if (f % 47) in (3, 4, 9) else 1.0  # one flickering tube (living environment)
                tb.hide_render = s < 0.5
        for i, tk in enumerate(MK_TALKERS):
            tk.rotation_euler = (0.18 * math.sin(t * 2.2 + i), 0.25 * math.sin(t * 1.6 + i * 2), 0)
        g, wl, wr = MK_FLY_BUG
        g.location = (-1.0 + 1.6 * math.sin(t * 0.9), 2.4 + 0.4 * math.sin(t * 2.3), -1.2 + 0.8 * math.cos(t * 1.3))
        _flap(wl, wr, t)
        fill = float(P.get('cart_fill', 0.5))
        n = int(round(fill * len(MK_HEAP)))
        for i, c in enumerate(MK_HEAP):
            show(c, i < n)
        stock = float(P.get('shelf_stock', 1.0))
        thr = -5.6 + (1.0 - stock) * 7.5
        for x, c in MK_STOCK:
            show(c, x >= thr)
        fc = float(P.get('fly_cups', 0))
        cart = PROP['cart'].location
        for i, c in enumerate(MK_FLY):
            on = fc > 0.01 and i < int(12 * fc)
            show(c, on)
            if on:
                ph = (t * 1.6 + i * 0.083) % 1.0
                sx0 = -2.4 + (i % 6) * 0.35
                c.location = (lerp_f(sx0, cart[0], ph), 1.3 + (i % 3) * 0.2 + 0.9 * math.sin(ph * math.pi) - 0.4 * ph, lerp_f(-2.2, cart[2], ph))
                c.rotation_euler = (t * 7 + i, t * 5 + i, t * 3)
        pl = float(P.get('planes', 0))
        for i, p in enumerate(MK_PLANES):
            show(p, pl > 0.01)
            if pl > 0.01:
                a = i * 0.52 + t * 0.6
                r = 0.2 + pl * (1.2 + (i % 4) * 0.35)
                p.location = (-0.85 + r * math.cos(a), 1.55 + pl * (0.3 + (i % 3) * 0.35) + 0.08 * math.sin(t * 4 + i), -1.4 + 0.6 * pl * math.sin(a))
                p.rotation_euler = (0.2 * math.sin(t * 3 + i), -a - P2, 0.3 * math.sin(t * 2 + i))
        set_clue_glow(MK_PRICE_CLUE, strength=float(P.get('price_glow', 0)), visible=float(P.get('price_glow', 0)) > 0.01, frame=f)
        set_clue_glow(MK_LABEL_CLUE, strength=float(P.get('label_glow', 0)), visible=float(P.get('label_glow', 0)) > 0.01, frame=f)
        mode = int(P.get('tv_mode', 0))
        for k, o_ in MK_TV.items():
            show(o_, k == mode)
        for i, c in enumerate(MK_BELT):
            c.location = (-1.2 + ((i * 0.2 + t * 0.25) % 1.6), 0.93, 0.05)
    elif setname == 'lot':
        _lot_life(LOT, f, t, P)
    elif setname == 'lot_dusk':
        _lot_life(DUSK, f, t, P, dusk=True)
        ju = float(P.get('jet_u', -1))
        show(JET, ju >= 0)
        if ju >= 0:
            JET.location = (lerp_f(-34.0, 30.0, ju), 9.5 - 2.0 * math.sin(ju * math.pi), -5.5)
            JET.rotation_euler = (0.12 * math.sin(ju * 6.28), 0.0, 0.05)
            for i, tr in enumerate(JET_TRAIL):
                show(tr, True)
                tr.location = (JET.location[0] - 6.0 - i * 2.4, JET.location[1] + 0.2 * math.sin(i), -5.5 + 0.3 * math.cos(i))
                s = 0.5 + i * 0.18
                tr.scale = (s * 1.6, s, s)
        else:
            for tr in JET_TRAIL:
                show(tr, False)
        cd = float(P.get('cup_drop', 0))
        show(DUSK_CUP, cd > 0)
        if cd > 0:
            DUSK_CUP.location = (-0.75, lerp_f(9.0, 1.7, cd * cd), -1.15)
            DUSK_CUP.rotation_euler = (t * 6 * (1 - cd), t * 4 * (1 - cd), 0)
    elif setname == 'home':
        g_ = float(P.get('towers', 1.0))
        for i, tw in enumerate(HM_TOWERS):
            k = max(0.05, min(1.0, g_ * (1.0 + 0.08 * i))) if i < 4 else 1.0
            tw.scale = (1.0, k, 1.0)
        b = float(P.get('bonk', 0))
        for i, s in enumerate(HM_BONK):
            show(s, b > 0.01)
            if b > 0.01:
                a = i * 0.785 + t * 3
                s.location = (-2.6 + (0.25 + (1 - b) * 0.5) * math.cos(a), 3.15 - 0.15 * (1 - b), -2.9 + (0.25 + (1 - b) * 0.5) * math.sin(a))
                s.rotation_euler = (t * 5, t * 4, 0)
        tl = int(P.get('tally', -1))
        for k, brd in HM_TALLY.items():
            show(brd, k == tl)
            for c in brd.children_recursive:
                show(c, k == tl)
        hg = float(P.get('home_glow', 0))
        set_clue_glow(HM_CLUE, strength=hg, visible=hg > 0.01, frame=f)
        sec = t * 6.0
        HM_SH.rotation_euler = (0, 0, -sec * math.pi / 30.0)
        HM_MH.rotation_euler = (0, 0, -(11.0 + t / 60.0) * math.pi / 30.0)
        HM_HH.rotation_euler = (0, 0, -(11.9 * math.pi / 6.0))
        sk = _emit_socket(HM_TVSCR.active_material)
        if sk is not None:
            sk.default_value = 1.8 + 0.9 * abs(math.sin(f * 1.7)) * abs(math.cos(f * 0.9))
        for i, (g2, wl, wr) in enumerate(HM_MOTHS):
            g2.location = (1.4 + 0.35 * math.sin(t * 3 + i * 2), 1.85 + 0.2 * math.sin(t * 4.3 + i), -3.9 + 0.3 * math.cos(t * 2.7 + i))
            _flap(wl, wr, t, 30.0)
    elif setname == 'hall':
        d = float(P.get('doors', 1.0))
        for hinge, s_ in HL_DOORS:
            hinge.rotation_euler = (0, s_ * 1.6 * d, 0)
        for i, fl in enumerate(HL_FLAGS):
            fl.rotation_euler = (0.25 * math.sin(t * 2.0 + i * 0.7), 0, 0.08 * math.sin(t * 1.7 + i))
        HL_FAN.rotation_euler = (0, t * 4.0, 0)
        for i, m in enumerate(HL_MOTES):
            m.location = (-3.5 + (i % 8) * 0.9 + 0.2 * math.sin(t * 0.8 + i), 0.6 + ((t * 0.1 + i * 0.137) % 1.0) * 2.8, -3.2 + (i // 8) * 1.5 + 0.2 * math.cos(t * 0.7 + i))
        lf = float(P.get('labels_fly', 0))
        for i, l_ in enumerate(HL_LABELS):
            show(l_, lf > 0.01)
            if lf > 0.01:
                ph = (t * 0.7 + i * 0.071) % 1.0
                x0 = -1.5 + (i % 7) * 0.45
                l_.location = (lerp_f(x0, 2.6, ph), 0.85 + 0.9 * math.sin(ph * math.pi), lerp_f(-1.9, -2.2, ph))
                l_.rotation_euler = (t * 6 + i, t * 3 + i, t * 4)
        c = float(P.get('coins', 0))
        for i, cn in enumerate(HL_COINS):
            on = c > 0.05 and i < int(10 * c)
            show(cn, on)
            if on:
                ph = (t * 1.2 + i * 0.1) % 1.0
                cn.location = (4.3 + 0.15 * math.sin(i * 2.1), 0.8 - 0.18 * ph, -2.62 + 0.25 * ph)
                cn.rotation_euler = (P2, t * 8 + i, 0)
        pl = float(P.get('planes2', 0))
        for i, p in enumerate(HL_PLANES):
            show(p, pl > 0.01)
            if pl > 0.01:
                ph = min(1.0, pl * (1.0 + (i % 5) * 0.12))
                a = -0.9 + i * 0.13
                p.location = (4.3 + (-2.5 - i * 0.12) * ph * math.cos(a) * 0.7, 0.85 + ph * (1.2 + (i % 4) * 0.45) + 0.06 * math.sin(t * 5 + i), -2.6 + ph * (1.4 + (i % 3) * 0.5))
                p.rotation_euler = (0.25 * math.sin(t * 4 + i), math.pi * 0.75 + 0.2 * math.sin(i), 0.35 * math.sin(t * 3 + i))
        mg = float(P.get('machine_glow', 0.2))
        sk = _emit_socket(HL_MSCR.active_material)
        if sk is not None:
            sk.default_value = 1.5 + 2.0 * mg
        set_clue_glow(HL_CLUE, strength=max(0.0, mg - 0.3), visible=mg > 0.35, frame=f)
    elif setname == 'office':
        st = int(P.get('count_stage', 0))
        for k, o_ in OF_CNT.items():
            show(o_, k == st)
        if OF_CNT_SOCK is not None:
            OF_CNT_SOCK.default_value = 1.2 * float(P.get('count_glow', 0.3)) + 0.6
        ob = float(P.get('orbit', 0))
        OF_PLANE_PIV.rotation_euler = (0.25, ob * 2 * math.pi + t * 0.3, 0)
        OF_MOON.rotation_euler = (0, t * 0.15, 0)
        for i, s in enumerate(OF_STARS):
            s.scale = ((0.6 + 0.4 * abs(math.sin(t * 3 + i))),) * 3
        OF_FAN.rotation_euler = (0, t * 3.2, 0)
        sec = t * 6.0
        OF_SH.rotation_euler = (0, 0, -sec * math.pi / 30.0)
        OF_MH.rotation_euler = (0, 0, -(52 + t / 60.0) * math.pi / 30.0)
        OF_HH.rotation_euler = (0, 0, -(11.85 * math.pi / 6.0))
        tl = float(P.get('tape_len', 0.4))
        OF_TAPE.scale = (1.0, max(0.05, tl * 1.4), 1.0)
        OF_TAPE.location = (0, 0.22 - 0.5 * max(0.05, tl * 1.4) * 0.97, 0.15 + 0.12 * tl)
        sp = float(P.get('stamp', 0))
        show(OF_STAMP, sp > 0.01)
        if sp > 0.01:
            k = 1.0 + 1.6 * (1.0 - sp)
            OF_STAMP.scale = (k, k, k)
        for i, dd in enumerate(OF_DUST):
            dd.location = (-0.3 + (i % 6) * 0.12 + 0.05 * math.sin(t + i), 0.9 + ((t * 0.08 + i * 0.11) % 1.0) * 0.8, -1.95 + (i // 6) * 0.15)
    elif setname == 'cabin':
        for i, c in enumerate(CB_CLOUDS):
            c.location = (14.0 - ((t * 2.4 + i * 3.5) % 28.0), c.location[1], c.location[2])
        sk = _emit_socket(CB_BELT.active_material)
        if sk is not None:
            sk.default_value = 3.0 if int(t * 2) % 2 == 0 else 0.6
        r = float(P.get('receipt', 0))
        show(CB_RECEIPT, r > 0.01)
        if r > 0.01:
            CB_RECEIPT.scale = (1.0, r, 1.0)
            CB_RECEIPT.location = (1.25, 1.05 - 0.5 * r, 0.3)
            CB_RECEIPT.rotation_euler = (0.1 * math.sin(t * 3), 0.3, 0.05 * math.sin(t * 2))
        tc = float(P.get('tray_cup', 0))
        show(CB_TRAYCUP, tc > 0.5)
        if tc > 0.5:
            CB_TRAYCUP.location = (0.85, 1.2 + 0.02 * math.sin(t * 6), 0.2)
