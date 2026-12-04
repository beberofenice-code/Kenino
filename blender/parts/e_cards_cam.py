# Blender stage, part 5: 2D cartoon character cards (crisp thick outlines + subtle
# directional shading + real opaque cast shadows + soft foot contact shadow),
# Depth of Field controls, and smooth eased dolly / whip-zoom / cutaway camera rigs.

# ---------------- Character Cards ----------------
CM = 2.25
CARD_BM = None
CARDS = []
CARD_CONTACTS = []
CARD_MAT_CONTROLS = []   # list of (lit_mix_in, emit_gain_in, tint_rgb_node)

_CARD_STATE = {'lit_mix': 0.22, 'emit_gain': 1.06, 'tint': (1.0, 0.995, 0.985)}

def set_card_lighting(lit_mix=0.22, emit_gain=1.06, tint=(1.0, 0.995, 0.985)):
    """Tune subtle directional shading on all 2D cartoon character cards to match the active mood preset.
    Keeps faces clean bright white and thick ink outlines jet-black while grounding cards in scene light.
    """
    _CARD_STATE['lit_mix'] = float(lit_mix)
    _CARD_STATE['emit_gain'] = float(emit_gain)
    _CARD_STATE['tint'] = tuple(tint)
    t_rgba = (float(tint[0]), float(tint[1]), float(tint[2]), 1.0)
    for lm_in, eg_in, t_node in CARD_MAT_CONTROLS:
        lm_in.default_value = _CARD_STATE['lit_mix']
        eg_in.default_value = _CARD_STATE['emit_gain']
        t_node.outputs[0].default_value = t_rgba

def card_mat(i):
    """Hybrid toon-card shader:
    - Keeps thick dark brush outlines jet-black and white heads crisp & bright under AgX.
    - Blends subtle directional Principled BSDF shading (with gentle parabolic wrap normal) so
      characters naturally catch morning sun, golden-hour amber, or moody practical rim light.
    - Casts a solid, clean alpha-thresholded directional shadow silhouette onto ground & props.
    """
    m = bpy.data.materials.new(f'card{i}')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()

    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tex = nt.nodes.new('ShaderNodeTexImage')
    tex.name = 'IMG'
    tex.interpolation = 'Linear'
    tex.extension = 'CLIP'

    # Subtle mood tint applied gently to the unlit emission channel
    tint_n = nt.nodes.new('ShaderNodeRGB')
    tr_, tg_, tb_ = _CARD_STATE['tint']
    tint_n.outputs[0].default_value = (tr_, tg_, tb_, 1.0)
    em_col = _mix_rgba(nt, 0.35, tex.outputs['Color'], tint_n.outputs[0], blend='MULTIPLY')

    emit = nt.nodes.new('ShaderNodeEmission')
    nt.links.new(em_col, emit.inputs['Color'])
    emit.inputs['Strength'].default_value = _CARD_STATE['emit_gain']

    # Subtle directional lit BSDF with gentle horizontal parabolic normal wrap across UV.x
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.88
    bsdf.inputs['Specular IOR Level'].default_value = 0.04

    uv_tc = nt.nodes.new('ShaderNodeTexCoord')
    uv_sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(uv_tc.outputs['UV'], uv_sep.inputs['Vector'])
    # Parabolic dome height h(u) = 1 - (2u - 1)^2 so left/right sides curve gently toward/away from sun
    u_ctr = _math(nt, 'SUBTRACT', _math(nt, 'MULTIPLY', uv_sep.outputs['X'], 2.0), 1.0)
    dome = _math(nt, 'SUBTRACT', 1.0, _math(nt, 'MULTIPLY', u_ctr, u_ctr), clamp=True)
    nt.links.new(_bump(nt, dome, strength=0.32, dist=0.22), bsdf.inputs['Normal'])

    # Protect pure dark outlines from picking up bright ambient/specular lift
    rgb_bw = nt.nodes.new('ShaderNodeRGBToBW')
    nt.links.new(tex.outputs['Color'], rgb_bw.inputs['Color'])
    ink_keep = _range(nt, rgb_bw.outputs['Val'], 0.02, 0.14, 0.0, 1.0, clamp=True)

    lit_ctrl = nt.nodes.new('ShaderNodeValue')
    lit_ctrl.outputs[0].default_value = _CARD_STATE['lit_mix']
    lit_fac = _math(nt, 'MULTIPLY', lit_ctrl.outputs[0], ink_keep, clamp=True)

    sh_vis = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lit_fac, sh_vis.inputs[0])
    nt.links.new(emit.outputs[0], sh_vis.inputs[1])
    nt.links.new(bsdf.outputs[0], sh_vis.inputs[2])

    # Crisp tightened alpha cutout for camera & glossy rays (eliminates dither speckle on thin limbs)
    alpha_crisp = _range(nt, tex.outputs['Alpha'], 0.28, 0.72, 0.0, 1.0, clamp=True)
    transp = nt.nodes.new('ShaderNodeBsdfTransparent')
    vis_alpha = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(alpha_crisp, vis_alpha.inputs[0])
    nt.links.new(transp.outputs[0], vis_alpha.inputs[1])
    nt.links.new(sh_vis.outputs[0], vis_alpha.inputs[2])

    # Hard crisp alpha silhouette for shadow rays so EEVEE Next casts sharp full character shadows
    sh_cut = _math(nt, 'GREATER_THAN', tex.outputs['Alpha'], 0.38)
    sh_diff = nt.nodes.new('ShaderNodeBsdfDiffuse')
    sh_diff.inputs['Color'].default_value = (0.0, 0.0, 0.0, 1.0)
    shad_mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(sh_cut, shad_mix.inputs[0])
    nt.links.new(transp.outputs[0], shad_mix.inputs[1])
    nt.links.new(sh_diff.outputs[0], shad_mix.inputs[2])

    lp = nt.nodes.new('ShaderNodeLightPath')
    final_mix = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(lp.outputs['Is Shadow Ray'], final_mix.inputs[0])
    nt.links.new(vis_alpha.outputs[0], final_mix.inputs[1])
    nt.links.new(shad_mix.outputs[0], final_mix.inputs[2])
    nt.links.new(final_mix.outputs[0], out.inputs['Surface'])

    try:
        m.surface_render_method = 'DITHERED'
    except Exception:
        pass
    CARD_MAT_CONTROLS.append((lit_ctrl.outputs[0], emit.inputs['Strength'], tint_n))
    return m

_CONTACT_MAT = None
def _get_contact_shadow_mat():
    """Soft radial dark contact-shadow disc beneath each character's shoes so feet lock to the ground."""
    global _CONTACT_MAT
    if _CONTACT_MAT is not None:
        return _CONTACT_MAT
    m = bpy.data.materials.new('card_contact_ao')
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Location'].default_value = (-1.0, -1.0, 0.0)
    mp.inputs['Scale'].default_value = (2.0, 2.0, 1.0)
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])

    grad = nt.nodes.new('ShaderNodeTexGradient')
    grad.gradient_type = 'QUADRATIC_SPHERE'
    nt.links.new(mp.outputs['Vector'], grad.inputs['Vector'])

    alpha = _range(nt, grad.outputs['Fac'], 0.0, 0.95, 0.0, 0.48, clamp=True)
    dark = nt.nodes.new('ShaderNodeBsdfDiffuse')
    dark.inputs['Color'].default_value = (0.015, 0.012, 0.014, 1.0)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(alpha, mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1])
    nt.links.new(dark.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    _CONTACT_MAT = m
    return m

def get_card(i):
    while len(CARDS) <= i:
        k = len(CARDS)
        bm = g_plane(CM * 0.6, CM)
        bmesh.ops.translate(bm, vec=(0, CM / 2 - CM * 0.025, 0), verts=bm.verts)
        o = obj(f'card{k}', bm, card_mat(k), parent=ROOT, ink=0, shadow=True)
        CARDS.append(o)
        # Soft ground AO disc right beneath shoes (offset +0.004m above ground plane)
        cm = _get_contact_shadow_mat()
        co = obj(f'card_ao{k}', g_plane(0.76, 0.34), cm, (0, 0.004, 0), (-P2, 0, 0), parent=ROOT, ink=0, shadow=False)
        CARD_CONTACTS.append(co)
    return CARDS[i]

def get_card_contact(i):
    get_card(i)
    return CARD_CONTACTS[i]

# ---------------- Camera, Depth of Field & Eased Rig Helpers ----------------
camd = bpy.data.cameras.new('cam')
cam = bpy.data.objects.new('cam', camd)
S.collection.objects.link(cam)
S.camera = cam
camd.sensor_fit = 'VERTICAL'
camd.clip_start = 0.05
camd.clip_end = 400.0
camd.dof.use_dof = USE_DOF
camd.dof.aperture_blades = 6
camd.dof.aperture_ratio = 1.0

def B(p):
    return Vector((float(p[0]), -float(p[2]), float(p[1])))

def _lerp(a, b, t):
    return a + (b - a) * t

def _lerp3(a, b, t):
    return [a[i] + (b[i] - a[i]) * t for i in range(3)]

def ease_cubic(t):
    t = max(0.0, min(1.0, float(t)))
    return 4 * t * t * t if t < 0.5 else 1 - ((-2 * t + 2) ** 3) / 2

def ease_quint(t):
    t = max(0.0, min(1.0, float(t)))
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)

def ease_out_expo(t):
    t = max(0.0, min(1.0, float(t)))
    return 1.0 if t >= 1.0 else 1.0 - (2.0 ** (-10.0 * t))

def ease_whip(t, sharp=3.6):
    """Fast snappy whip-zoom/pan easing curve with cushioned settle."""
    t = max(0.0, min(1.0, float(t)))
    s = 1.0 / (1.0 + math.exp(-sharp * (t * 2.0 - 1.0)))
    s0 = 1.0 / (1.0 + math.exp(sharp))
    return (s - s0) / (1.0 - 2.0 * s0)

def cam_dolly(u, pos_a, pos_b, look_a, look_b, fov_a=46.0, fov_b=46.0, roll_a=0.0, roll_b=0.0, ease=ease_quint):
    """Smooth eased camera dolly / push-in."""
    e = ease(u)
    return {
        'pos': _lerp3(pos_a, pos_b, e),
        'look': _lerp3(look_a, look_b, e),
        'fov': _lerp(fov_a, fov_b, e),
        'roll': _lerp(roll_a, roll_b, e),
    }

def cam_whip_zoom(u, pos_a, pos_b, look_a, look_b, fov_a=48.0, fov_b=28.0, roll_peak=3.5):
    """Snappy eased whip-zoom with slight mid-move Dutch roll accent."""
    e = ease_whip(u, sharp=4.2)
    bell = math.sin(max(0.0, min(1.0, u)) * math.pi)
    return {
        'pos': _lerp3(pos_a, pos_b, e),
        'look': _lerp3(look_a, look_b, e),
        'fov': _lerp(fov_a, fov_b, e),
        'roll': roll_peak * bell,
    }

def cam_orbit(u, center, radius_a, radius_b, ang_a_deg, ang_b_deg, y_a=1.7, y_b=1.7, look_y=1.45, fov=46.0, roll_a=-1.2, roll_b=1.2):
    """Smooth eased orbital arc around a hero character or clue prop."""
    e = ease_quint(u)
    a = math.radians(_lerp(ang_a_deg, ang_b_deg, e))
    r = _lerp(radius_a, radius_b, e)
    return {
        'pos': [center[0] + r * math.sin(a), _lerp(y_a, y_b, e), center[2] + r * math.cos(a)],
        'look': [center[0], look_y, center[2]],
        'fov': fov,
        'roll': _lerp(roll_a, roll_b, e),
    }

def cam_cutaway_push(u, prop_loc, normal=(0, 0.35, 1.0), dist_start=1.35, dist_end=0.82, fov=36.0, roll=1.5):
    """Slow macro push-in for visual storytelling cutaway props (notebooks, calendars, clocks, signs)."""
    nv = Vector(normal).normalized()
    e = ease_cubic(u)
    d = _lerp(dist_start, dist_end, e)
    p = [prop_loc[i] + nv[i] * d for i in range(3)]
    return {'pos': p, 'look': list(prop_loc), 'fov': fov, 'roll': _lerp(-roll * 0.5, roll * 0.5, e)}

def cam_eval_rig(f, rig):
    """Evaluate a declarative camera rig dictionary from frames.json ('dolly', 'whip_zoom', 'orbit', 'cutaway')."""
    fa = float(rig.get('f0', 0))
    fb = float(rig.get('f1', fa + 30))
    u = (f - fa) / max(1e-4, fb - fa)
    kind = rig.get('type', 'dolly')
    if kind == 'whip_zoom':
        return cam_whip_zoom(u, rig['pos_a'], rig['pos_b'], rig['look_a'], rig['look_b'],
                             rig.get('fov_a', 48.0), rig.get('fov_b', 28.0), rig.get('roll_peak', 3.2))
    if kind == 'orbit':
        return cam_orbit(u, rig['center'], rig.get('r_a', 6.5), rig.get('r_b', 5.8),
                         rig.get('ang_a', -22.0), rig.get('ang_b', 18.0),
                         rig.get('y_a', 1.7), rig.get('y_b', 1.65),
                         rig.get('look_y', 1.45), rig.get('fov', 46.0))
    if kind == 'cutaway':
        return cam_cutaway_push(u, rig['target'], rig.get('normal', (0, 0.35, 1.0)),
                                rig.get('dist_a', 1.35), rig.get('dist_b', 0.82), rig.get('fov', 36.0))
    return cam_dolly(u, rig['pos_a'], rig['pos_b'], rig['look_a'], rig['look_b'],
                     rig.get('fov_a', 46.0), rig.get('fov_b', 46.0),
                     rig.get('roll_a', 0.0), rig.get('roll_b', 0.0))

def apply_dof(focus_dist=6.0, fstop=None, cinf=0.0, enabled=True):
    """Apply subtle cinematic Depth of Field keeping foreground characters/hero props tack-sharp
    while softening distant buildings naturally.
    """
    camd.dof.use_dof = bool(USE_DOF and enabled)
    if not camd.dof.use_dof:
        return
    camd.dof.focus_distance = max(0.25, float(focus_dist))
    if fstop is not None:
        camd.dof.aperture_fstop = max(1.4, min(16.0, float(fstop)))
    else:
        # Balanced cinematic f-stops: foreground characters stay tack-sharp, distant street softens gently
        camd.dof.aperture_fstop = 3.2 if cinf > 5 else 5.6
