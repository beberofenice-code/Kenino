# Blender 4.2+ EEVEE Next PBR Sets for "isla_san_juan"
# ("Ang Isla sa Pilipinas na Biglang Nawala sa Mapa" — Isla de San Juan, 1734)
#
# 5 dense, cinematic procedural PBR sets with mandatory time-of-day lighting shifts:
#   1. manila_studio  (SET_X =   0) -> 'morning_crisp'   (Sunlit Intramuros stone-arch cartography terrace, Manila 1734)
#   2. europe_hall    (SET_X = 100) -> 'moody_interior'  (Rich Royal European Geography Hall: Spain/France/Britain + 5'2" stage)
#   3. mindanao_sea   (SET_X = 200) -> 'morning_crisp'   (1734 Spanish-Filipino survey galleon deck on animated 3D ocean waves)
#   4. exam_cutaway   (SET_X = 300) -> 'moody_interior'  (Spotlit vintage 1601 classroom analogy cutaway + chalkboard + 3 desks)
#   5. siargao_finale (SET_X = 400) -> 'golden_hour'     (Purple-peach-gold sunset harbor pier + lush 3D Siargao palm island + shatter FX!)
#
# Coordinates: three.js Y-up, set-local (ROOT rotates +90 deg X).
# ZERO flat solid-color blockouts. ONLY characters are 2D cards; ALL props, waves, palms, birds, islands,
# erasable dust puffs, exam papers, giant ?, books, and celebration sparkles are real 3D geometry.

SETS = {}
SET_X = {}
SET_LOOK = {}
PROP = {}

# Keep character faces pure bright white in every lighting mood (Rule #20)
_WHITE_CARD = {'card_lit_mix': 0.08, 'card_emit_gain': 1.15, 'card_tint': (1.0, 1.0, 1.0)}



_GLOW_RINGS = {}
def _make_glow_ring(parent, name, loc, col='#ffcf40', r=0.45):
    g = grp('grng_' + name, loc, (0, 0, 0), parent)
    m1 = mat_emit(col, s=3.6, unique=True)
    m2 = mat_emit(col, s=2.2, unique=True)
    obj('r1', g_torus(r, 0.018, 36, 8), m1, (0, 0.012, 0), (P2, 0, 0), parent=g, shadow=False)
    obj('r2', g_torus(r * 1.18, 0.010, 36, 6), m2, (0, 0.008, 0), (P2, 0, 0), parent=g, shadow=False)
    _GLOW_RINGS[name] = (g, m1, m2)
    return g

def _set_glow_ring(name, strength=1.0, visible=True, frame=0):
    item = _GLOW_RINGS.get(name)
    if not item:
        return
    g, m1, m2 = item
    show(g, bool(visible and strength > 0.04))
    if not visible or strength <= 0.04:
        return
    pulse = 1.0 + 0.14 * math.sin(frame * 0.22)
    g.scale = (1.0 + 0.03 * math.sin(frame * 0.18), 1.0, 1.0 + 0.03 * math.sin(frame * 0.18))
    for mat_, base_ in ((m1, 3.2), (m2, 1.8)):
        for nd in mat_.node_tree.nodes:
            if nd.type == 'EMISSION':
                nd.inputs['Strength'].default_value = base_ * strength * pulse
            elif nd.type == 'BSDF_PRINCIPLED' and 'Emission Strength' in nd.inputs:
                nd.inputs['Emission Strength'].default_value = base_ * strength * pulse

def _mat_screen(name, emit_s=0.42, rough=0.55):
    key = ('isj_scr', name, emit_s, rough)
    if key in MATS:
        return MATS[key]
    p = os.path.join(DATA, 'tex', name + '.png')
    if not os.path.exists(p):
        return mat_emit('#ffe066', s=emit_s)
    m = bpy.data.materials.new('isj_scr_' + name)
    m.use_nodes = True
    nt = m.node_tree
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img(p)
    b = nt.nodes['Principled BSDF']
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
    b.inputs['Emission Strength'].default_value = emit_s
    b.inputs['Roughness'].default_value = rough
    if 'Specular IOR Level' in b.inputs:
        b.inputs['Specular IOR Level'].default_value = 0.08
    if 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = 0.0
    MATS[key] = m
    return m


def _pt_light(parent, name, loc, energy=45.0, col=(1.0, 0.84, 0.56), radius=0.25, shadow=False, kind='lamp'):
    ld = bpy.data.lights.new(name, 'POINT')
    ld.energy = float(energy)
    ld.color = col
    ld.shadow_soft_size = float(radius)
    ld.use_shadow = bool(shadow)
    lo = bpy.data.objects.new(name, ld)
    S.collection.objects.link(lo)
    lo.parent = parent
    lo.location = loc
    PRACTICAL_LIGHTS.append((ld, float(energy), kind))
    return lo


def _framed_board(parent, name, tex_name, w, h, loc, rot=(0, 0, 0),
                  frame_col='#4a2e18', trim_col='#d9a942', emit_s=0.40, depth=0.07):
    g = grp('brd_' + name, loc, rot, parent)
    fm = mat_wood(frame_col, rough_min=0.40, rough_max=0.56)
    tm = mat_chrome(trim_col, rough=0.28, metallic=0.82)
    obj('bk', g_rbox(w + 0.14, h + 0.14, depth, r=0.018, seg=2), fm, (0, 0, -depth * 0.5 - 0.004), parent=g)
    # Corner brass studs
    for sx in (-1, 1):
        for sy in (-1, 1):
            obj('st', g_sphere(0.028, 8, 6), tm, (sx * (w * 0.5 + 0.03), sy * (h * 0.5 + 0.03), 0.008), parent=g, shadow=False)
    obj('face', g_plane(w, h), _mat_screen(tex_name, emit_s=emit_s, rough=0.52), (0, 0, 0.006), parent=g, shadow=False)
    return g


def _make_barrel(parent, name, loc, r=0.24, h=0.62, ry=0.0):
    g = grp('brl_' + name, loc, (0, ry, 0), parent)
    mw = mat_wood('#7a4b26', rough_min=0.60, rough_max=0.76)
    mi = mat_painted_metal('#2d3138', rough=0.38, metallic=0.78)
    prof = [(0.0, 0.0), (r * 0.84, 0.0), (r * 0.96, h * 0.25), (r, h * 0.5),
            (r * 0.96, h * 0.75), (r * 0.84, h), (0.0, h)]
    obj('b', g_lathe(prof, seg=18), mw, parent=g, smooth=True)
    for fy in (0.16, 0.50, 0.84):
        rr = r * (1.01 if abs(fy - 0.5) < 0.1 else 0.93)
        obj('hp', g_cyl(rr, rr, 0.038, 18, caps=False), mi, (0, h * fy, 0), parent=g, shadow=False)
    return g


def _make_scroll_rack(parent, name, loc, ry=0.0):
    g = grp('scrk_' + name, loc, (0, ry, 0), parent)
    _make_barrel(g, 'base', (0, 0, 0), r=0.22, h=0.52)
    mp1 = mat_fabric('#f0dfb6', rough_min=0.70, rough_max=0.86)
    mp2 = mat_fabric('#e2c995', rough_min=0.70, rough_max=0.86)
    mg = mat_chrome('#d8a63c', rough=0.26, metallic=0.82)
    for i, (dx, dz, rx, rz, hh) in enumerate([
        (-0.07, -0.04, 0.14, 0.18, 0.48),
        (0.06, -0.05, -0.10, -0.22, 0.54),
        (0.01, 0.06, 0.18, -0.08, 0.44),
        (-0.08, 0.06, -0.15, 0.12, 0.50),
        (0.09, 0.04, 0.08, -0.16, 0.42),
    ]):
        sg = grp(f's{i}', (dx, 0.50, dz), (rx, 0, rz), g)
        obj('p', g_cyl(0.036, 0.036, hh, 12), mp1 if i % 2 == 0 else mp2, (0, hh * 0.5, 0), parent=sg, shadow=False)
        obj('r', g_cyl(0.040, 0.040, 0.028, 12), mg, (0, hh * 0.72, 0), parent=sg, shadow=False)
    return g


def _make_palm(parent, name, loc, h=3.2, curve=0.55, ry=0.0, scale=1.0, seed=1):
    """Curved multi-segment tropical coconut palm with layered drooping fronds & coconuts."""
    g = grp('palm_' + name, loc, (0, ry, 0), parent)
    g.scale = (scale, scale, scale)
    mt = mat_wood('#7d5a3b', rough_min=0.76, rough_max=0.92)
    mf1 = mat_foliage('#2c8c42', rough_min=0.47, rough_max=0.63)
    mf2 = mat_foliage('#3ba64d', rough_min=0.44, rough_max=0.60)
    mc = mat_wood('#5e3b1e', rough_min=0.54, rough_max=0.70)
    pts = []
    segs = 7
    for i in range(segs + 1):
        t = i / segs
        pts.append((curve * (t ** 1.7), h * t, 0.14 * math.sin(t * 3.1 + seed)))
    obj('trunk', g_tube(pts, 0.11, seg=10, r_end=0.062, cap_ends=True), mt, parent=g, smooth=True)
    # Bark rings
    for i in range(1, segs):
        p = pts[i]
        rr = 0.11 - 0.045 * (i / segs)
        obj('rg', g_torus(rr, 0.015, 10, 5), mt, p, (P2, 0, 0), parent=g, shadow=False)
    top = pts[-1]
    # Coconuts cluster
    for k in range(3):
        a = k * 2.1 + seed
        obj('cn', g_sphere(0.068, 8, 6), mc, (top[0] + math.cos(a) * 0.09, top[1] - 0.07, top[2] + math.sin(a) * 0.09), parent=g, smooth=True, shadow=False)
    # 7 arching multi-segment palm fronds
    for k in range(7):
        a = k * (2 * math.pi / 7.0) + seed * 0.4
        fl = 1.25 + (k % 3) * 0.16
        fgrp = grp(f'fr{k}', top, (0, a, 0), g)
        spine = [(0, 0, 0), (fl * 0.35, 0.28, 0), (fl * 0.72, 0.16, 0), (fl, -0.26, 0)]
        obj('sp', g_tube(spine, 0.026, seg=6, r_end=0.008), mf1, parent=fgrp, shadow=False)
        for j, (fx, fy, fw, pitch) in enumerate([
            (fl * 0.25, 0.22, 0.28, -0.35),
            (fl * 0.50, 0.24, 0.36, 0.05),
            (fl * 0.74, 0.10, 0.32, 0.45),
            (fl * 0.92, -0.14, 0.20, 0.85),
        ]):
            bm = g_bevel_box(fl * 0.27, 0.025, fw, r=0.008, seg=1)
            obj('lf', bm, mf1 if (k + j) % 2 == 0 else mf2, (fx, fy, 0), (0, 0, -pitch), parent=fgrp, shadow=(j == 1))
    return g


def _make_mini_island(parent, name, loc, r=0.38, h=0.26, col_rock='#9c6b3d', col_top='#3c9c4a', flag_col='#d63333', with_palms=True, seed=1):
    """3D raised diorama island model with terraced sand beach, jagged volcanic peaks, tiny palms & flag."""
    g = grp('isl_' + name, loc, (0, 0, 0), parent)
    msand = mat_stucco('#e8cf8a')
    mrock = mat_concrete(col_rock, rough_min=0.76, rough_max=0.92)
    mgr = mat_foliage(col_top, rough_min=0.50, rough_max=0.66)
    # Sand beach skirt + turquoise shallow ring
    msh = mat_car_paint('#32c4c0', rough=0.18, metallic=0.0, coat=0.85)
    obj('ring', g_cyl(r * 1.18, r * 1.24, 0.022, 24), msh, (0, 0.011, 0), parent=g, shadow=False)
    obj('sand', g_blob(r, 18, 10, seed=seed, amp=0.14, sx=1.08, sy=0.16, sz=0.92), msand, (0, 0.032, 0), parent=g, smooth=True)
    obj('grass', g_blob(r * 0.84, 16, 10, seed=seed + 3, amp=0.18, sx=1.02, sy=0.28, sz=0.88), mgr, (0, 0.072, 0), parent=g, smooth=True)
    # Twin sculpted peaks
    obj('pk1', g_blob(r * 0.44, 14, 9, seed=seed + 7, amp=0.22, sx=0.95, sy=h / (r * 0.44), sz=0.86), mrock, (-r * 0.16, h * 0.42, -r * 0.06), parent=g, smooth=True)
    obj('pk2', g_blob(r * 0.34, 12, 8, seed=seed + 11, amp=0.20, sx=0.9, sy=h * 0.72 / (r * 0.34), sz=0.85), mgr, (r * 0.22, h * 0.32, r * 0.12), parent=g, smooth=True)
    if with_palms:
        for k, (px, pz, sc) in enumerate([(-r * 0.46, r * 0.22, 0.075), (r * 0.42, -r * 0.18, 0.068), (r * 0.06, r * 0.38, 0.060)]):
            _make_palm(g, f'mp{k}', (px, 0.08, pz), h=2.6, curve=0.45, ry=k * 2.1, scale=sc, seed=seed + k)
    if flag_col:
        mpole = mat_chrome('#e0b446', rough=0.22, metallic=0.88)
        mflg = mat_emit(flag_col, s=0.9)
        obj('pole', g_cyl(0.007, 0.008, 0.15, 8), mpole, (-r * 0.16, h * 0.72 + 0.07, -r * 0.06), parent=g, shadow=False)
        obj('flg', g_bevel_box(0.12, 0.064, 0.010, r=0.003, seg=1), mflg, (-r * 0.16 + 0.06, h * 0.72 + 0.12, -r * 0.06), parent=g, shadow=False)
    return g


def _make_3d_eraser(parent, name, loc=(0, 0, 0), scale=1.0):
    """Iconic beveled multi-part red-pink & blue cartographer's rubber eraser with 'PAMBURA 1734' sleeve!"""
    g = grp('er_' + name, loc, (0, 0, 0), parent)
    g.scale = (scale, scale, scale)
    mpink = mat_fabric('#ef5b6c', rough_min=0.64, rough_max=0.80)
    mblue = mat_fabric('#2a72c4', rough_min=0.64, rough_max=0.80)
    mslv = _mat_screen('eraser_wrap', emit_s=0.30, rough=0.58)
    mtrim = mat_stucco('#f7efdc')
    # Beveled pink half + blue half + wrap sleeve
    obj('pink', g_rbox(0.30, 0.13, 0.18, r=0.022, seg=2), mpink, (-0.11, 0.065, 0), parent=g, smooth=True)
    obj('blue', g_rbox(0.20, 0.13, 0.18, r=0.022, seg=2), mblue, (0.14, 0.065, 0), parent=g, smooth=True)
    obj('slv', g_rbox(0.20, 0.142, 0.192, r=0.012, seg=2), mtrim, (0.02, 0.066, 0), parent=g)
    obj('lblt', g_plane(0.185, 0.175), mslv, (0.02, 0.140, 0), (-P2, 0, 0), parent=g, shadow=False)
    obj('lblf', g_plane(0.185, 0.125), mslv, (0.02, 0.066, 0.098), (0, 0, 0), parent=g, shadow=False)
    obj('lblb', g_plane(0.185, 0.125), mslv, (0.02, 0.066, -0.098), (0, math.pi, 0), parent=g, shadow=False)
    return g


def _make_atlas_book(parent, name, col, label, loc=(0, 0, 0), w=0.40, h=0.11, d=0.52):
    g = grp('bk_' + name, loc, (0, 0, 0), parent)
    mcov = mat_fabric(col, rough_min=0.47, rough_max=0.63)
    mpg = mat_stucco('#f5ebd0')
    mgld = mat_chrome('#f0c24b', rough=0.22, metallic=0.88)
    obj('pg', g_bevel_box(w * 0.92, h * 0.76, d * 0.94, r=0.008, seg=1), mpg, (0.015, h * 0.5, 0), parent=g)
    obj('bot', g_rbox(w, h * 0.16, d, r=0.006, seg=1), mcov, (0, h * 0.08, 0), parent=g)
    obj('top', g_rbox(w, h * 0.16, d, r=0.006, seg=1), mcov, (0, h * 0.92, 0), parent=g)
    obj('sp', g_rbox(h * 0.28, h, d, r=0.012, seg=2), mcov, (-w * 0.5 + 0.01, h * 0.5, 0), parent=g)
    obj('rim', g_bevel_box(w * 0.72, 0.008, d * 0.74, r=0.002, seg=1), mgld, (0.02, h + 0.004, 0), parent=g, shadow=False)
    make_text_3d(f'bt_{name}', label, mgld, size=0.075, extrude=0.006, loc=(0.02, h + 0.010, 0), rot=(-P2, 0, 0), parent=g, max_width=w * 0.65)
    return g


def _make_seagull(parent, name, loc=(0, 0, 0), scale=1.0):
    g = grp('gull_' + name, loc, (0, 0, 0), parent)
    g.scale = (scale, scale, scale)
    mw = mat_stucco('#fafaf8')
    mtip = mat_painted_metal('#2d3748', rough=0.55, metallic=0.1)
    mbk = mat_painted_metal('#f59e0b', rough=0.4, metallic=0.1)
    obj('bd', g_blob(0.11, 10, 8, seed=1, amp=0.08, sx=0.75, sy=0.55, sz=1.9), mw, parent=g, smooth=True, shadow=False)
    obj('hd', g_sphere(0.062, 8, 6), mw, (0, 0.03, 0.21), parent=g, smooth=True, shadow=False)
    obj('bk', g_cone(0.022, 0.09, 6), mbk, (0, 0.02, 0.29), (P2, 0, 0), parent=g, shadow=False)
    wl = grp('wl', (-0.06, 0.03, 0.02), (0, 0, 0), g)
    wr = grp('wr', (0.06, 0.03, 0.02), (0, 0, 0), g)
    obj('w1', g_bevel_box(0.36, 0.024, 0.14, r=0.008, seg=1), mw, (-0.18, 0, 0), parent=wl, shadow=False)
    obj('w2', g_bevel_box(0.16, 0.020, 0.10, r=0.006, seg=1), mtip, (-0.42, -0.01, -0.02), parent=wl, shadow=False)
    obj('w3', g_bevel_box(0.36, 0.024, 0.14, r=0.008, seg=1), mw, (0.18, 0, 0), parent=wr, shadow=False)
    obj('w4', g_bevel_box(0.16, 0.020, 0.10, r=0.006, seg=1), mtip, (0.42, -0.01, -0.02), parent=wr, shadow=False)
    return {'g': g, 'wl': wl, 'wr': wr, 'base': loc}


def _make_candle_sconce(parent, name, loc, ry=0.0, add_pt=False, energy=26.0):
    g = grp('cnd_' + name, loc, (0, ry, 0), parent)
    mbr = mat_chrome('#d9a83c', rough=0.26, metallic=0.86)
    mwax = mat_stucco('#faf1dc')
    mflm = mat_emit('#ffcf5c', s=9.0, practical_kind='lamp')
    obj('plt', g_cyl(0.075, 0.085, 0.024, 14), mbr, (0, 0, 0), parent=g, shadow=False)
    obj('st', g_cyl(0.026, 0.028, 0.18, 12), mwax, (0, 0.10, 0), parent=g, shadow=False)
    fl = obj('fl', g_blob(0.030, 8, 6, seed=3, amp=0.14, sx=0.75, sy=1.7, sz=0.75), mflm, (0, 0.23, 0), parent=g, smooth=True, shadow=False)
    if add_pt:
        _pt_light(g, f'pt_{name}', (0, 0.30, 0.06), energy=energy, col=(1.0, 0.80, 0.48), radius=0.22, shadow=False)
    return fl


def _make_hanging_lantern(parent, name, loc, chain_len=0.75, energy=38.0, add_pt=True):
    g = grp('lan_' + name, loc, (0, 0, 0), parent)
    mi = mat_painted_metal('#20262e', rough=0.35, metallic=0.82)
    mgl = mat_emit('#ffd56b', s=7.5, practical_kind='lamp')
    obj('ch', g_cyl(0.012, 0.012, chain_len, 8), mi, (0, chain_len * 0.5, 0), parent=g, shadow=False)
    obj('cap', g_cone(0.20, 0.14, 6), mi, (0, -0.02, 0), parent=g)
    obj('gls', g_cyl(0.115, 0.092, 0.24, 6), mgl, (0, -0.18, 0), parent=g, shadow=False)
    for k in range(6):
        a = k * math.pi / 3.0
        obj('rib', g_cyl(0.009, 0.009, 0.25, 6), mi, (math.cos(a) * 0.122, -0.18, math.sin(a) * 0.122), parent=g, shadow=False)
    obj('bot', g_cyl(0.11, 0.05, 0.08, 6), mi, (0, -0.32, 0), parent=g)
    if add_pt:
        _pt_light(g, f'lpt_{name}', (0, -0.22, 0), energy=energy, col=(1.0, 0.82, 0.50), radius=0.28, shadow=False)
    return g


def _make_question_mark(parent, name, loc=(0, 0, 0)):
    """Bold glowing 3D golden '?' symbol for the 'Teka... saan napunta?' mystery beat."""
    g = grp('qm_' + name, loc, (0, 0, 0), parent)
    mg = mat_emit('#ffd43b', s=3.4)
    mrim = mat_chrome('#f0a818', rough=0.18, metallic=0.92)
    make_text_3d('qtxt', '?', mg, size=0.92, extrude=0.075, bevel=0.018, loc=(0, 0.12, 0), parent=g)
    obj('qhalo', g_torus(0.56, 0.024, 28, 8), mrim, (0, 0.14, -0.04), (0, 0, 0), parent=g, shadow=False)
    return g


def _make_bangka(parent, name, loc, ry=0.0, scale=1.0):
    """Traditional Filipino wooden outrigger boat (bangka) with bamboo katig & colorful sail trim."""
    g = grp('bgk_' + name, loc, (0, ry, 0), parent)
    g.scale = (scale, scale, scale)
    mhull = mat_wood('#5e371b', rough_min=0.50, rough_max=0.66)
    mstripe = mat_car_paint('#e04b36', rough=0.28, metallic=0.0, coat=0.6)
    mbamb = mat_wood('#c9a45c', rough_min=0.57, rough_max=0.73)
    msail = mat_fabric('#faf0d7', rough_min=0.70, rough_max=0.86)
    pts = [(-1.35, 0.24, 0), (-0.75, 0.06, 0), (0, 0.04, 0), (0.75, 0.06, 0), (1.35, 0.28, 0)]
    obj('hull', g_tube(pts, 0.24, seg=10, r_end=0.14, cap_ends=True), mhull, parent=g, smooth=True)
    obj('trim', g_bevel_box(1.9, 0.08, 0.42, r=0.02, seg=1), mstripe, (0, 0.20, 0), parent=g, shadow=False)
    for sz in (-0.88, 0.88):
        obj('kt', g_cyl(0.042, 0.042, 2.35, 8), mbamb, (0, 0.03, sz), (0, 0, P2), parent=g, shadow=False)
    for sx in (-0.48, 0.48):
        obj('arm', g_cyl(0.026, 0.026, 1.82, 6), mbamb, (sx, 0.18, 0), (P2, 0, 0), parent=g, shadow=False)
    obj('mst', g_cyl(0.026, 0.032, 1.65, 8), mbamb, (0.05, 0.96, 0), parent=g, shadow=False)
    obj('sl', g_bevel_box(0.03, 1.05, 0.78, r=0.008, seg=1), msail, (0.09, 1.12, 0.12), (0, 0.35, 0.08), parent=g, shadow=False)
    return g


# Global animated object handles
ANIM = {
    'manila_clouds': [], 'manila_gulls': [], 'manila_lanterns': [],
    'manila_water_drops': [], 'manila_dust': [], 'manila_sparks': [],
    'eu_flames': [], 'eu_globe': None, 'eu_sparks': [], 'eu_chandeliers': [],
    'sea_waves': [], 'sea_gulls': [], 'sea_clouds': [], 'sea_deck': None,
    'sea_sail': None, 'sea_lantern': None, 'sea_buoy': None, 'sea_splash': [],
    'ex_papers': [], 'ex_clock_sec': None, 'ex_flames': [], 'ex_sparks': [],
    'fin_waves': [], 'fin_gulls': [], 'fin_clouds': [], 'fin_bangkas': [],
    'fin_gems': [], 'fin_rings': [], 'fin_lanterns': [], 'fin_palms': [],
}


# ==============================================================================
# SET 1: MANILA STUDIO — Sunlit 1734 Intramuros Cartography Terrace (SET_X = 0)
# ==============================================================================
def build_manila_studio():
    sx = 0.0
    g = grp('SET_manila_studio', (sx, 0, 0), parent=ROOT)
    SETS['manila_studio'] = g
    SET_X['manila_studio'] = sx
    SET_LOOK['manila_studio'] = {
        'preset': 'morning_crisp',
        'sky_stops': [(0.0, '#78c9f0'), (0.28, '#38a3e0'), (0.68, '#1a73c9'), (1.0, '#0f4c9c')], 'gradient_mix': 0.78,
        'sun_energy': 4.8,
        'sun_elev': 36.0,
        'sun_azim': -42.0,
        'exposure': 0.18,
        'fill_energy': 85.0,
        'glare_threshold': 1.25,
        'glare_mix': -0.72,
        **_WHITE_CARD,
    }

    m_floor = mat_brick_paver('#b88963', '#a0724d', '#c79b73', mortar='#e2d5be', rough_min=0.64, rough_max=0.80, scale=4.2)
    m_adobe = mat_stucco('#e5cfa8')
    m_brick = mat_brick_wall('#9e4934', '#823826', mortar='#d8cbb4', rough_min=0.70, rough_max=0.86)
    m_stone = mat_concrete('#cfc2a9', rough_min=0.72, rough_max=0.88)
    m_tile  = mat_brick_wall('#a83c26', '#8d2f1c', mortar='#592014', rough_min=0.60, rough_max=0.76)
    m_mahog = mat_wood('#5c321a', rough_min=0.32, rough_max=0.48)
    m_oak   = mat_wood('#7a4b29', rough_min=0.44, rough_max=0.60)
    m_brass = mat_chrome('#e0b143', rough=0.22, metallic=0.88)
    m_sea   = mat_car_paint('#167ba8', rough=0.14, metallic=0.05, coat=1.0)
    m_glass = mat_glass_reflective('#2b4a62')

    # Cobblestone/terracotta herringbone terrace floor (y = 0)
    obj('flr', g_bevel_box(16.0, 0.24, 12.0, r=0.02, seg=2), m_floor, (0, -0.12, 0.0), parent=g)
    # Stone floor border trim
    obj('ftrim', g_bevel_box(15.6, 0.05, 0.35, r=0.01, seg=1), m_stone, (0, 0.025, -4.15), parent=g)

    # Rear Spanish-colonial Intramuros open-arch colonnade (z = -4.2) showing vivid blue sky & Manila Bay!
    for px in (-4.8, -2.4, 0.0, 2.4, 4.8):
        obj('col_b', g_rbox(0.56, 0.36, 0.56, r=0.02, seg=2), m_stone, (px, 0.18, -4.2), parent=g)
        obj('col_s', g_rbox(0.42, 3.65, 0.42, r=0.02, seg=2), m_adobe, (px, 2.12, -4.2), parent=g)
        obj('col_c', g_rbox(0.60, 0.26, 0.60, r=0.02, seg=2), m_stone, (px, 4.02, -4.2), parent=g)
    # Upper stone entablature beam + barrel terracotta roof overhang
    obj('entab', g_rbox(12.4, 0.58, 0.72, r=0.02, seg=2), m_adobe, (0, 4.44, -4.2), parent=g)
    obj('corn', g_rbox(12.8, 0.18, 0.92, r=0.02, seg=2), m_stone, (0, 4.78, -4.16), parent=g)
    obj('roof', g_rbox(13.2, 0.22, 1.9, r=0.03, seg=2), m_tile, (0, 5.18, -3.9), (0.28, 0, 0), parent=g)
    # Curved stone balustrades between pillars (z = -4.2)
    for bx in (-3.6, -1.2, 1.2, 3.6):
        obj('brail', g_rbox(2.05, 0.12, 0.28, r=0.015, seg=2), m_stone, (bx, 0.92, -4.2), parent=g)
        obj('bbase', g_rbox(2.05, 0.16, 0.32, r=0.015, seg=2), m_stone, (bx, 0.08, -4.2), parent=g)
        for k in range(-3, 4):
            obj('bal', g_cyl(0.048, 0.062, 0.74, 10), m_stone, (bx + k * 0.26, 0.50, -4.2), parent=g, shadow=False)
        # Arch curve spandrel
        obj('arch', g_torus(1.02, 0.14, 18, 8, math.pi), m_brick, (bx, 3.45, -4.2), (0, 0, 0), parent=g)

    # Crisp readable hero arch plaque: MANILA · 1734 / CARTA HYDROGRAPHICA
    _framed_board(g, 'manila_sign', 'sign_manila', 2.85, 0.78, (0, 4.22, -3.76), emit_s=0.38)

    # Side colonial brick workshop walls with recessed arched windows & packed atlas shelves
    for sgn in (-1, 1):
        wx = sgn * 5.2
        obj('swall', g_rbox(0.45, 5.0, 9.6, r=0.02, seg=2), m_brick, (wx, 2.5, 0.2), parent=g)
        obj('swain', g_rbox(0.52, 1.15, 9.5, r=0.02, seg=1), m_oak, (wx - sgn * 0.04, 0.58, 0.2), parent=g)
        # Tall recessed window with reflective glass & capiz wooden mullions
        wg = grp(f'win_{sgn}', (wx - sgn * 0.18, 2.45, -1.2), (0, -sgn * P2, 0), g)
        obj('wf', g_rbox(1.65, 2.15, 0.18, r=0.02, seg=2), m_stone, parent=wg)
        obj('gl', g_plane(1.38, 1.88), m_glass, (0, 0, 0.08), parent=wg, shadow=False)
        for mx in (-0.42, 0.0, 0.42):
            obj('mv', g_box(0.045, 1.88, 0.05), m_oak, (mx, 0, 0.10), parent=wg, shadow=False)
        for my in (-0.52, 0.0, 0.52):
            obj('mh', g_box(1.38, 0.045, 0.05), m_oak, (0, my, 0.10), parent=wg, shadow=False)

    # Packed tall wooden bookshelves flanking the rear corners
    shelf(g, -3.9, -3.35, ry=0.22, rows=5, w=1.55, h=2.55)
    shelf(g,  3.9, -3.35, ry=-0.22, rows=5, w=1.55, h=2.55)
    # Scroll barrels & crates (clutter in every corner!)
    _make_scroll_rack(g, 'm1', (-2.55, 0.0, -3.15), ry=0.3)
    _make_scroll_rack(g, 'm2', ( 2.55, 0.0, -3.05), ry=-0.5)
    _make_barrel(g, 'mb1', (-3.25, 0.0, -2.25), r=0.26, h=0.68)
    _make_barrel(g, 'mb2', ( 3.45, 0.0, -2.10), r=0.24, h=0.62)
    make_crate(g, -3.55, -1.35, y=0.0, w=0.62, h=0.48, d=0.46, ry=0.28)
    make_crate(g,  3.55, -1.15, y=0.0, w=0.58, h=0.44, d=0.44, ry=-0.32)
    # Lush potted tropical palms framing colonnade + distant skyline!
    for px, pz, sc, ry in [(-2.65, -3.72, 0.62, 0.5), (2.75, -3.65, 0.58, -1.1), (-4.2, -0.3, 0.52, 1.4), (4.2, -0.1, 0.55, -0.8)]:
        make_planter(g, px, pz, y=0.0, w=0.68, h=0.42, seed=int(abs(px * 10)))
        _make_palm(g, f'tp_{px}', (px, 0.36, pz), h=2.7, curve=0.35, ry=ry, scale=sc, seed=int(abs(px * 7)))

    # Hanging wrought-iron terrace lanterns (animated sway!)
    for lx in (-2.45, 2.45):
        ANIM['manila_lanterns'].append(_make_hanging_lantern(g, f'ml_{lx}', (lx, 3.62, -2.25), chain_len=0.7, energy=24.0, add_pt=False))

    # Opposite background beyond the stone balustrade: Manila Bay turquoise sea + Intramuros towers + palms + 3D clouds!
    obj('bay', g_plane(140.0, 75.0), m_sea, (0, -0.55, -42.0), (-P2, 0, 0), parent=g, shadow=False)
    m_shut = mat_wood('#235c47', rough_min=0.48, rough_max=0.66)
    m_wgl = mat_stucco('#264661')
    for tx, tz, tw, th, tc in [
        (-8.5, -13.5, 4.2, 4.6, '#d8b78c'), (-3.2, -16.0, 3.8, 3.9, '#c77a58'),
        (4.5, -15.2, 4.4, 5.2, '#e2c496'), (9.6, -13.0, 3.9, 4.3, '#ba6b4f'),
    ]:
        bg = grp(f'bgb_{tx}', (tx, -0.5, tz), (0, tx * 0.03, 0), g)
        obj('w', g_rbox(tw, th, 3.0, r=0.05, seg=1), mat_stucco(tc), (0, th * 0.5, 0), parent=bg, shadow=False)
        obj('crn', g_rbox(tw + 0.34, 0.24, 3.34, r=0.03, seg=1), m_stone, (0, th - 0.05, 0), parent=bg, shadow=False)
        obj('belt', g_rbox(tw + 0.20, 0.16, 3.18, r=0.02, seg=1), m_stone, (0, th * 0.52, 0), parent=bg, shadow=False)
        for wy in (th * 0.30, th * 0.74):
            for wx in (-tw * 0.26, tw * 0.26):
                obj('wf', g_box(0.76, 0.98, 0.10), m_stone, (wx, wy, 1.50), parent=bg, shadow=False)
                obj('wp', g_box(0.56, 0.78, 0.12), m_wgl, (wx, wy, 1.51), parent=bg, shadow=False)
                obj('ws', g_box(0.88, 0.10, 0.22), m_stone, (wx, wy - 0.50, 1.56), parent=bg, shadow=False)
                for sgn_s in (-1, 1):
                    obj('sh', g_box(0.24, 0.80, 0.06), m_shut, (wx + sgn_s * 0.44, wy, 1.54), parent=bg, shadow=False)
        obj('rf', g_cone(tw * 0.76, 1.65, 4), m_tile, (0, th + 0.86, 0), (0, math.pi / 4, 0), parent=bg, shadow=False)
    for px, pz in [(-6.2, -9.2), (6.5, -8.8), (0.8, -11.5)]:
        _make_palm(g, f'bgp_{px}', (px, -0.4, pz), h=4.8, curve=0.8, ry=px, scale=0.95, seed=int(abs(px * 3)))
    for i, (cx, cy, cz, cs) in enumerate([
        (-8.0, 7.6, -24.0, 2.2), (1.2, 8.8, -28.0, 2.6), (9.5, 7.2, -23.0, 2.0), (-2.5, 6.9, -20.0, 1.6)
    ]):
        cl = make_cloud(g, (cx, cy, cz), scale=cs, seed=10 + i)
        ANIM['manila_clouds'].append((cl, cx, cy, cz, 0.012 + i * 0.003))
    for i, (gx, gy, gz, sc) in enumerate([(-2.8, 5.1, -9.5, 0.85), (2.2, 5.8, -11.5, 0.78), (0.2, 4.9, -13.0, 0.72)]):
        ANIM['manila_gulls'].append(_make_seagull(g, f'mg_{i}', (gx, gy, gz), scale=sc))

    # Foreground parallax elements (close to camera +Z edge, Layer G!)
    _make_barrel(g, 'fg_bl', (-2.85, 0.0, 2.45), r=0.28, h=0.72)
    _make_scroll_rack(g, 'fg_sr', (2.75, 0.0, 2.35), ry=-0.4)
    # Ornate wooden chair & small brass astrolabe side stool
    obj('fg_colL', g_rbox(0.36, 4.4, 0.36, r=0.02, seg=2), m_adobe, (-3.65, 2.2, 2.95), parent=g)
    obj('fg_colR', g_rbox(0.36, 4.4, 0.36, r=0.02, seg=2), m_adobe, (3.65, 2.2, 2.95), parent=g)

    # ---- HERO CENTERPIECE: Carved Mahogany Cartography Map Table (center at x=0, z=-0.95, top y=0.86) ----
    tbl = grp('map_table', (0, 0, -0.95), parent=g)
    obj('top', g_rbox(2.55, 0.11, 1.48, r=0.025, seg=2), m_mahog, (0, 0.82, 0), parent=tbl)
    obj('apron', g_rbox(2.26, 0.16, 1.22, r=0.018, seg=2), m_oak, (0, 0.70, 0), parent=tbl)
    obj('rim_g', g_bevel_box(2.58, 0.028, 1.51, r=0.006, seg=1), m_brass, (0, 0.855, 0), parent=tbl, shadow=False)
    for lx in (-1.06, 1.06):
        for lz in (-0.54, 0.54):
            obj('leg', g_cyl(0.068, 0.052, 0.78, 12), m_mahog, (lx, 0.39, lz), parent=tbl)
            obj('foot', g_sphere(0.064, 10, 8), m_brass, (lx, 0.05, lz), parent=tbl, shadow=False)
    obj('stretcher', g_rbox(2.12, 0.07, 0.10, r=0.01, seg=1), m_oak, (0, 0.22, 0), parent=tbl)
    # Huge crisp parchment map resting flat on the table (top at y = 0.880)
    obj('map_base', g_rbox(2.18, 0.018, 1.24, r=0.005, seg=1), mat_stucco('#ead6ab'), (0, 0.882, 0), parent=tbl)
    obj('map_tex', g_plane(2.14, 1.20), _mat_screen('map_philippines', emit_s=0.30, rough=0.58), (0, 0.894, 0), (-P2, 0, 0), parent=tbl, shadow=False)
    # Brass corner map weights + inkwell + brass armillary compass
    for wx in (-0.98, 0.98):
        for wz in (-0.52, 0.52):
            obj('wt', g_cyl(0.042, 0.048, 0.045, 12), m_brass, (wx, 0.912, wz), parent=tbl, shadow=False)
    obj('ink', g_cyl(0.044, 0.056, 0.075, 12), mat_car_paint('#172554', rough=0.14, coat=1.0), (-1.12, 0.915, 0.42), parent=tbl, shadow=False)
    # Small glowing brass armillary sphere on left corner of table
    arm = grp('armillary', (-1.08, 1.06, -0.44), parent=tbl)
    obj('ab', g_cyl(0.06, 0.08, 0.14, 12), m_brass, (0, -0.11, 0), parent=arm, shadow=False)
    obj('ar1', g_torus(0.13, 0.012, 20, 6), m_brass, (0, 0.04, 0), (0.3, 0.4, 0), parent=arm, shadow=False)
    obj('ar2', g_torus(0.11, 0.010, 18, 6), m_brass, (0, 0.04, 0), (-0.7, 0.2, 0.6), parent=arm, shadow=False)

    # Dynamic table props driven by story.js propsAt:
    # 1. Miniature Bohol island (smaller comparison model!)
    PROP['m_bohol'] = _make_mini_island(g, 'bohol', (-0.08, 0.892, -0.82), r=0.17, h=0.11, col_rock='#a1854a', col_top='#7eb046', flag_col='#38bdf8', with_palms=False, seed=21)
    # 2. Giant raised PHANTOM ISLA DE SAN JUAN (3x bigger than Bohol!)
    PROP['m_sanjuan'] = _make_mini_island(g, 'sanjuan', (0.48, 0.892, -0.88), r=0.35, h=0.28, col_rock='#c96a36', col_top='#e8923c', flag_col='#ef4444', with_palms=True, seed=7)
    # 3. Clue glow ring under San Juan island
    PROP['m_clue'] = _make_glow_ring(g, 'm_sj_glow', (0.48, 0.894, -0.88), col='#ffcf40', r=0.44)
    # 4. Giant 3D Red-Blue Eraser ("PAMBURA 1734")
    PROP['m_eraser'] = _make_3d_eraser(g, 'manila', loc=(0.48, 1.24, -0.86), scale=1.08)
    # 5. Three giant slamming leather Atlases (Act 3 mockery beat!)
    PROP['m_atlas1'] = _make_atlas_book(g, 'a1', '#9e202c', 'ATLAS I', loc=(-0.58, 0.895, -0.78))
    PROP['m_atlas2'] = _make_atlas_book(g, 'a2', '#1d5ea8', 'ATLAS II', loc=(0.02, 0.895, -0.72))
    PROP['m_atlas3'] = _make_atlas_book(g, 'a3', '#196b52', 'ATLAS III', loc=(0.62, 0.895, -0.78))
    # 6. Giant glowing spinning 3D '?' (Act 3 "Teka... saan napunta?")
    PROP['m_qmark'] = _make_question_mark(g, 'manila_q', loc=(0.25, 1.68, -0.88))
    # 7. Manila table-edge label plate
    obj('pb_bg', g_rbox(0.34, 0.095, 0.025, r=0.008, seg=1), m_mahog, (-0.12, 0.945, -0.55), (-0.35, 0, 0), parent=g, shadow=False)
    make_text_3d('lbl_bohol', 'BOHOL', mat_emit('#fef08a', s=1.6), size=0.068, extrude=0.006, loc=(-0.12, 0.950, -0.532), rot=(-0.35, 0, 0), parent=g)
    obj('ps_bg', g_rbox(0.56, 0.115, 0.025, r=0.008, seg=1), mat_painted_metal('#6b1714', rough=0.4), (0.48, 0.955, -0.40), (-0.35, 0, 0), parent=g, shadow=False)
    make_text_3d('lbl_sj', 'SAN JUAN', mat_emit('#ffe082', s=1.8), size=0.082, extrude=0.006, loc=(0.48, 0.960, -0.382), rot=(-0.35, 0, 0), parent=g)

    # 3D animated dust puffs, sparkles & water droplets around the table (Rule D22b: ALL 3D!)
    mdust = mat_stucco('#f7efe0')
    mwat = mat_car_paint('#4fc3f7', rough=0.08, coat=1.0)
    mspk = mat_emit('#ffe066', s=5.5)
    for i in range(10):
        ANIM['manila_dust'].append(obj(f'md_{i}', g_blob(0.048, 10, 8, seed=i + 2, amp=0.22), mdust, (0.48, 0.96, -0.88), parent=g, smooth=True, shadow=False))
    for i in range(10):
        ANIM['manila_water_drops'].append(obj(f'mw_{i}', g_sphere(0.036, 8, 6), mwat, (0.48, 1.1, -0.88), parent=g, smooth=True, shadow=False))
    for i in range(14):
        ANIM['manila_sparks'].append(obj(f'ms_{i}', g_octa(0.022), mspk, (0.48, 1.15, -0.88), parent=g, shadow=False))


# ==============================================================================
# SET 2: EUROPE HALL — Royal 17th-Century Geography Hall (SET_X = 100)
# ==============================================================================
def build_europe_hall():
    sx = 100.0
    g = grp('SET_europe_hall', (sx, 0, 0), parent=ROOT)
    SETS['europe_hall'] = g
    SET_X['europe_hall'] = sx
    SET_LOOK['europe_hall'] = {
        'preset': 'moody_interior',
        'sun_energy': 1.2,
        'sun_elev': 26.0,
        'sun_azim': -32.0,
        'exposure': 0.55,     # Bright, rich, warm royal interior — zero dark grey mud! (Rule G34)
        'fill_energy': 115.0,
        'fill_color': (0.86, 0.91, 1.0),
        'rim_energy': 48.0,
        'rim_color': (1.0, 0.86, 0.65),
        'glare_threshold': 1.15,
        'glare_mix': -0.68,
        **_WHITE_CARD,
    }

    m_walnut = mat_wood('#4d2e1b', rough_min=0.37, rough_max=0.53)
    m_parquet = mat_wood('#7a4f2d', rough_min=0.34, rough_max=0.50)
    m_plaster = mat_stucco('#2c3c52')   # rich royal slate-blue walls for high contrast!
    m_gold = mat_chrome('#eab949', rough=0.22, metallic=0.88)
    m_cream = mat_stucco('#efe4cb')
    m_glass = mat_glass_reflective('#4a7aa8')

    # Room bounds: X in [-6.0, 6.0], Z in [-4.4, 4.4], H = 5.2 (open NOCEIL ceiling for bright bounce)
    room(g, 12.0, 8.8, 5.2, m_plaster, m_parquet, ceilcol='#352820', ink_trim='#422616', wainscot=True)
    # Royal Persian runner rug down center of hall
    obj('rug', g_plane(7.6, 3.8), _mat_screen('rug_royal', emit_s=0.14, rough=0.88), (0, 0.008, -0.75), (-P2, 0, 0), parent=g, shadow=False)

    # Ornate rear arched golden wainscoting trim & 3 empire velvet banners (ESPANYA / PRANSYA / BRITANYA)
    obj('eu_ceil_beam', g_rbox(12.2, 0.45, 5.2, r=0.02, seg=1), m_walnut, (0, 5.25, -2.0), parent=g, shadow=False)
    obj('eu_crn', g_rbox(12.0, 0.24, 0.28, r=0.02, seg=1), m_gold, (0, 4.98, -4.25), parent=g, shadow=False)
    _framed_board(g, 'eu_title', 'sign_200yrs', 3.4, 0.88, (0, 4.18, -4.22), emit_s=0.48)
    for bx, tex, col in [
        (-2.65, 'banner_spain', '#9e202c'),
        ( 0.00, 'banner_france', '#1d5ea8'),
        ( 2.65, 'banner_britain', '#196b52'),
    ]:
        bg = grp(f'bn_{bx}', (bx, 2.55, -4.22), parent=g)
        obj('rod', g_cyl(0.032, 0.032, 1.56, 10), m_gold, (0, 0.96, 0.06), (0, 0, P2), parent=bg, shadow=False)
        obj('fl', g_sphere(0.055, 8, 6), m_gold, (-0.80, 0.96, 0.06), parent=bg, shadow=False)
        obj('fr', g_sphere(0.055, 8, 6), m_gold, ( 0.80, 0.96, 0.06), parent=bg, shadow=False)
        obj('cloth', g_bevel_box(1.32, 1.92, 0.04, r=0.01, seg=1), mat_fabric(col, rough_min=0.64, rough_max=0.80), (0, -0.02, 0.04), parent=bg)
        obj('face', g_plane(1.26, 1.84), _mat_screen(tex, emit_s=0.32, rough=0.65), (0, -0.02, 0.066), parent=bg, shadow=False)

    # Tall arched glowing daylight-blue windows between banners (adds cool complementary hue family!)
    for wx in (-1.32, 1.32):
        wg = grp(f'ew_{wx}', (wx, 2.55, -4.25), parent=g)
        obj('frm', g_rbox(0.98, 2.35, 0.14, r=0.02, seg=1), m_cream, parent=wg)
        obj('sky', g_plane(0.80, 2.15), mat_emit('#4da6e8', s=1.45), (0, 0, 0.06), parent=wg, shadow=False)
        obj('sill', g_rbox(1.14, 0.12, 0.28, r=0.02, seg=1), m_cream, (0, -1.18, 0.09), parent=wg, shadow=False)
        for my in (-0.6, 0.0, 0.6):
            obj('mh', g_box(0.82, 0.045, 0.05), m_walnut, (0, my, 0.09), parent=wg, shadow=False)
        obj('mv', g_box(0.045, 2.16, 0.05), m_walnut, (0, 0, 0.09), parent=wg, shadow=False)

    # Towering atlas bookshelves along left & right walls
    shelf(g, -5.25, -2.5, ry=P2, rows=5, w=2.0, h=2.85)
    shelf(g, -5.25,  0.4, ry=P2, rows=5, w=2.0, h=2.85)
    shelf(g,  5.25, -2.5, ry=-P2, rows=5, w=2.0, h=2.85)
    shelf(g,  5.25,  0.4, ry=-P2, rows=5, w=2.0, h=2.85)

    # Three angled oak drafting lecterns holding Spain / France / Britain maps!
    for lx, tex, lbl, col in [
        (-2.55, 'map_spain', 'ATLAS I', '#9e202c'),
        ( 0.00, 'map_france', 'ATLAS II', '#1d5ea8'),
        ( 2.55, 'map_britain', 'ATLAS III', '#196b52'),
    ]:
        lg = grp(f'lec_{lx}', (lx, 0, -1.75), parent=g)
        obj('base', g_rbox(0.86, 0.12, 0.68, r=0.02, seg=2), m_walnut, (0, 0.06, 0), parent=lg)
        obj('ped', g_rbox(0.26, 0.84, 0.26, r=0.02, seg=2), m_walnut, (0, 0.50, 0), parent=lg)
        top = grp('top', (0, 0.98, 0.04), (0.42, 0, 0), lg)
        obj('brd', g_rbox(1.18, 0.06, 0.88, r=0.015, seg=2), m_walnut, parent=top)
        obj('mp', g_plane(1.06, 0.76), _mat_screen(tex, emit_s=0.45, rough=0.52), (0, 0.036, 0), (-P2, 0, 0), parent=top, shadow=False)
        # Side candle holder on each lectern
        ANIM['eu_flames'].append(_make_candle_sconce(lg, f'lc_{lx}', (0.64, 0.96, -0.22), add_pt=True, energy=36.0))
        _make_scroll_rack(g, f'es_{lx}', (lx - 0.82, 0, -2.55), ry=lx)

    # Hero spotlighted spinning 3D terrestrial brass globe at center-left foreground-mid!
    gg = grp('eu_globe_stand', (-1.28, 0, -0.62), parent=g)
    obj('gb', g_cyl(0.28, 0.34, 0.14, 18), m_walnut, (0, 0.07, 0), parent=gg)
    obj('gp', g_cyl(0.065, 0.085, 0.64, 14), m_gold, (0, 0.44, 0), parent=gg)
    obj('gm', g_torus(0.42, 0.026, 26, 8), m_gold, (0, 1.12, 0), (0, 0, 0.32), parent=gg)
    gl_ball = grp('gl_ball', (0, 1.12, 0), (0, 0, 0.32), gg)
    obj('sph', g_sphere(0.36, 22, 16), mat_car_paint('#1f7ea6', rough=0.22, coat=0.8), parent=gl_ball, smooth=True)
    # Raised golden-green continents on globe so spin reads clearly!
    mcont = mat_foliage('#d4a942', rough_min=0.40, rough_max=0.56)
    for ca, cb, cr in [(0.2, 0.2, 0.14), (1.8, 0.1, 0.16), (3.4, -0.1, 0.13), (4.9, 0.25, 0.15), (0.9, -0.3, 0.10)]:
        obj('ct', g_blob(cr, 10, 8, seed=int(ca * 10), amp=0.18, sy=0.35), mcont,
            (math.cos(ca) * 0.34, cb * 0.45, math.sin(ca) * 0.34), (cb, -ca, 0), parent=gl_ball, shadow=False)
    ANIM['eu_globe'] = gl_ball

    # Hero golden clue glow ring over center lectern map (for e3_name macro!)
    PROP['eu_clue'] = _make_glow_ring(g, 'eu_map_glow', (0.22, 1.04, -1.68), col='#ffd24c', r=0.25)

    # Comedy 5'2" Height-Chart Stage on right wing (x = 3.75, z = -1.65) for "pati tangkad ng tao roon, inimbento!"
    hg = grp('height_stage', (3.72, 0, -2.55), (0, -0.25, 0), g)
    obj('plat', g_rbox(1.75, 0.14, 1.15, r=0.02, seg=2), m_walnut, (0, 0.07, 0.45), parent=hg)
    obj('trim', g_bevel_box(1.78, 0.03, 1.18, r=0.008, seg=1), m_gold, (0, 0.135, 0.45), parent=hg, shadow=False)
    _framed_board(hg, 'hchart', 'height_chart', 1.48, 2.22, (0, 1.28, -0.05), emit_s=0.46)
    PROP['eu_fake_ring'] = _make_glow_ring(g, 'eu_fake_glow', (3.68, 0.145, -2.12), col='#ff5c5c', r=0.52)
    PROP['eu_stamp'] = _framed_board(g, 'fake_tag', 'tag', 0.82, 0.36, (3.62, 2.38, -1.78), rot=(0, -0.25, -0.14), emit_s=0.85)

    # Two warm overhead brass chandeliers + main fill lights
    for cx in (-1.9, 1.9):
        ch = grp(f'ch_{cx}', (cx, 3.68, -1.45), parent=g)
        obj('rod', g_cyl(0.022, 0.022, 1.4, 8), m_gold, (0, 0.7, 0), parent=ch, shadow=False)
        obj('ring', g_torus(0.58, 0.032, 22, 8), m_gold, (0, 0, 0), (P2, 0, 0), parent=ch, shadow=False)
        for k in range(5):
            a = k * (2 * math.pi / 5.0)
            ANIM['eu_flames'].append(_make_candle_sconce(ch, f'cf_{cx}_{k}', (math.cos(a) * 0.58, 0.04, math.sin(a) * 0.58)))
        _pt_light(ch, f'chpt_{cx}', (0, -0.15, 0), energy=145.0, col=(1.0, 0.87, 0.64), radius=0.65, shadow=False)
        ANIM['eu_chandeliers'].append(ch)
    _pt_light(g, 'eu_stage_pt', (3.5, 2.8, -0.6), energy=130.0, col=(1.0, 0.90, 0.72), radius=0.55, shadow=False)
    _pt_light(g, 'eu_front_fill', (0.0, 2.6, 2.2), energy=95.0, col=(0.90, 0.93, 1.0), radius=1.2, shadow=False)

    # Foreground parallax pedestals & golden dust motes
    for px in (-2.9, 1.55):
        obj('fgp', g_cyl(0.14, 0.18, 1.15, 12), m_walnut, (px, 0.57, 1.65), parent=g, shadow=False)
        ANIM['eu_flames'].append(_make_candle_sconce(g, f'fgc_{px}', (px, 1.16, 1.65)))
    mspk = mat_emit('#ffe899', s=4.8)
    for i in range(18):
        ANIM['eu_sparks'].append((obj(f'espk_{i}', g_octa(0.028), mspk, (0, 2.0, -1.0), parent=g, shadow=False),
                                  -4.2 + (i % 9) * 1.05, 0.9 + (i % 5) * 0.62, -3.2 + (i % 4) * 1.3, i * 0.7))


# ==============================================================================
# SET 3: MINDANAO SEA — 1734 Survey Galleon Deck & Living 3D Ocean (SET_X = 200)
# ==============================================================================
def build_mindanao_sea():
    sx = 200.0
    g = grp('SET_mindanao_sea', (sx, 0, 0), parent=ROOT)
    SETS['mindanao_sea'] = g
    SET_X['mindanao_sea'] = sx
    SET_LOOK['mindanao_sea'] = {
        'preset': 'morning_crisp',
        'sky_stops': [(0.0, '#78c9f0'), (0.28, '#38a3e0'), (0.68, '#1a73c9'), (1.0, '#0f4c9c')], 'gradient_mix': 0.78,
        'sun_energy': 5.0,
        'sun_elev': 40.0,
        'sun_azim': -36.0,
        'exposure': 0.22,
        'fill_energy': 90.0,
        'fill_color': (0.68, 0.88, 1.0),
        **_WHITE_CARD,
    }

    m_deck = mat_wood('#8f6036', rough_min=0.54, rough_max=0.70)
    m_darkw = mat_wood('#4d2f18', rough_min=0.50, rough_max=0.66)
    m_rail = mat_wood('#6b3f1e', rough_min=0.42, rough_max=0.58)
    m_sail = mat_fabric('#faf2de', rough_min=0.72, rough_max=0.88)
    m_rope = mat_fabric('#c8a76d', rough_min=0.80, rough_max=0.96)
    m_brass = mat_chrome('#e5b84b', rough=0.20, metallic=0.90)
    m_red = mat_painted_metal('#b83034', rough=0.42, metallic=0.1)
    m_water1 = mat_car_paint('#0e7ca6', rough=0.14, metallic=0.05, coat=1.0)
    m_water2 = mat_car_paint('#189ec4', rough=0.12, metallic=0.05, coat=1.0)
    m_foam = mat_stucco('#edf8ff')

    # Living deep ocean horizon base + 14 animated 3D wave-ridge bands + whitecap foam crests!
    obj('ocean_base', g_plane(180.0, 140.0), m_water1, (0, -0.68, -42.0), (-P2, 0, 0), parent=g, shadow=False)
    for i in range(14):
        wz = 4.5 - i * 3.6
        ww = 42.0 + i * 5.0
        wg = grp(f'wv_{i}', (0, -0.38, wz), parent=g)
        obj('crest', g_blob(1.0, 18, 6, seed=30 + i, amp=0.16, sx=ww * 0.5, sy=0.28 + (i % 3) * 0.06, sz=1.55),
            m_water2 if i % 2 == 0 else m_water1, parent=wg, smooth=True, shadow=False)
        if i < 10:
            for fx in (-6.5, -1.8, 3.2, 7.8):
                obj('fm', g_blob(0.45, 8, 5, seed=i * 5 + int(abs(fx)), amp=0.28, sx=2.6, sy=0.14, sz=0.65),
                    m_foam, (fx + (i % 2) * 1.4, 0.22, 0.35), parent=wg, smooth=True, shadow=False)
        ANIM['sea_waves'].append((wg, wz, i * 0.72))

    # Pitching wooden galleon/caravel deck (deck floor top at y = 0.20!)
    deck = grp('galleon_deck', (0, 0, 0), parent=g)
    obj('hull', g_rbox(5.4, 1.25, 7.6, r=0.12, seg=2), m_darkw, (0, -0.44, 0.4), parent=deck)
    obj('stripe', g_bevel_box(5.52, 0.16, 7.65, r=0.02, seg=1), m_red, (0, -0.02, 0.4), parent=deck)
    obj('planks', g_rbox(5.15, 0.12, 7.35, r=0.02, seg=2), m_deck, (0, 0.14, 0.4), parent=deck)
    # Visible dark plank seam ribs across deck
    for px in (-2.0, -1.2, -0.4, 0.4, 1.2, 2.0):
        obj('sm', g_box(0.028, 0.015, 7.2), m_darkw, (px, 0.202, 0.4), parent=deck, shadow=False)
    # Pointed wooden bow prow & bowsprit spar jutting toward horizon (-Z)
    obj('prow', g_cone(2.55, 2.6, 4), m_darkw, (0, -0.22, -4.45), (-P2, math.pi / 4, 0), parent=deck)
    obj('sprit', g_cyl(0.07, 0.13, 2.1, 12), m_rail, (0, 0.92, -4.15), (-1.34, 0, 0), parent=deck)
    # Carved wooden perimeter bulwark railings & balusters
    for sx_r in (-2.52, 2.52):
        obj('top_r', g_rbox(0.18, 0.12, 7.2, r=0.02, seg=1), m_rail, (sx_r, 1.02, 0.4), parent=deck)
        obj('wall_r', g_rbox(0.14, 0.72, 7.1, r=0.02, seg=1), m_darkw, (sx_r, 0.56, 0.4), parent=deck)
        for pz in (-2.8, -1.4, 0.0, 1.4, 2.8):
            obj('post', g_rbox(0.22, 0.96, 0.22, r=0.02, seg=1), m_rail, (sx_r, 0.66, pz), parent=deck)
    # Front bow railing (z = -3.18) with clear gap view over the turquoise sea!
    obj('bow_r', g_rbox(5.15, 0.13, 0.18, r=0.02, seg=1), m_rail, (0, 0.98, -3.18), parent=deck)
    for bx in (-2.0, -1.2, -0.4, 0.4, 1.2, 2.0):
        obj('bp', g_cyl(0.048, 0.056, 0.78, 10), m_rail, (bx, 0.58, -3.18), parent=deck, shadow=False)
    # Tall timber mainmast, yardarm, billowing cream canvas sail & rope rigging!
    obj('mast', g_cyl(0.14, 0.20, 6.8, 14), m_darkw, (-1.18, 3.55, -2.25), parent=deck)
    obj('yard', g_cyl(0.065, 0.085, 4.4, 12), m_rail, (-1.18, 5.25, -2.05), (0, 0.18, P2), parent=deck)
    obj('crow', g_cyl(0.46, 0.36, 0.48, 12), m_rail, (-1.18, 5.95, -2.25), parent=deck)
    # Billowing multi-curve sail (animated wind breath!)
    sail = grp('sail', (-1.18, 3.85, -1.85), (0, 0.18, 0), deck)
    obj('sc', g_blob(1.0, 16, 12, seed=42, amp=0.06, sx=1.85, sy=1.25, sz=0.34), m_sail, parent=sail, smooth=True)
    # Red Spanish-expedition cross stripe on sail
    obj('sx1', g_box(1.15, 0.18, 0.04), m_red, (0, 0.05, 0.33), parent=sail, shadow=False)
    obj('sx2', g_box(0.18, 1.15, 0.04), m_red, (0, 0.05, 0.33), parent=sail, shadow=False)
    ANIM['sea_sail'] = sail
    # Rope shrouds & coiled deck ropes
    for rz in (-2.8, -2.1, -1.4):
        obj('shd', g_tube([(-2.45, 1.0, rz), (-1.22, 5.65, -2.25)], 0.018, seg=6), m_rope, parent=deck, shadow=False)
    obj('coil', g_torus(0.24, 0.055, 16, 8), m_rope, (-1.85, 0.25, -0.55), (P2, 0, 0), parent=deck, shadow=False)
    # Brass ship's wheel & compass binnacle
    wh = grp('wheel', (1.42, 1.12, -1.15), (0, -0.35, 0), deck)
    obj('wp', g_rbox(0.28, 0.92, 0.28, r=0.02, seg=1), m_darkw, (0, -0.46, -0.18), parent=wh)
    obj('wr', g_torus(0.42, 0.036, 20, 8), m_rail, parent=wh)
    for k in range(8):
        a = k * math.pi / 4.0
        obj('ws', g_cyl(0.018, 0.018, 0.98, 6), m_brass, (0, 0, 0), (0, 0, a), parent=wh, shadow=False)
    # Labeled expedition crate + barrels + swaying ship lantern
    cg = grp('exp_crate', (1.72, 0.20, -2.25), (0, -0.42, 0), deck)
    obj('cb', g_rbox(0.86, 0.62, 0.62, r=0.02, seg=1), m_rail, (0, 0.31, 0), parent=cg)
    obj('clbl', g_plane(0.76, 0.38), _mat_screen('sign_crate', emit_s=0.22, rough=0.72), (0, 0.31, 0.316), parent=cg, shadow=False)
    _make_barrel(deck, 'sb1', (-1.95, 0.20, -2.35), r=0.25, h=0.64)
    _make_barrel(deck, 'sb2', (-1.92, 0.20, 1.15), r=0.28, h=0.70)
    _make_barrel(deck, 'sb3', ( 1.98, 0.20, 0.95), r=0.26, h=0.66)
    ANIM['sea_lantern'] = _make_hanging_lantern(deck, 'sl_1', (1.58, 2.38, -2.85), chain_len=0.55, energy=26.0, add_pt=False)
    obj('lpost', g_cyl(0.045, 0.055, 2.15, 8), m_rail, (1.88, 1.85, -2.85), parent=deck)
    obj('larm', g_cyl(0.03, 0.03, 0.42, 6), m_rail, (1.72, 2.90, -2.85), (0, 0, P2), parent=deck)
    ANIM['sea_deck'] = deck

    # Lonely bobbing phantom buoy in open water ("WALANG ISLA! 0° LAND · PURO ALON")
    buoy = grp('phantom_buoy', (0.35, -0.15, -8.6), parent=g)
    obj('bf', g_cyl(0.68, 0.58, 0.42, 16), m_red, (0, 0.12, 0), parent=buoy)
    obj('bstr', g_cyl(0.70, 0.70, 0.12, 16), mat_stucco('#ffffff'), (0, 0.22, 0), parent=buoy, shadow=False)
    obj('bpole', g_cyl(0.06, 0.07, 1.75, 10), m_darkw, (0, 1.05, 0), parent=buoy)
    _framed_board(buoy, 'no_isl_sign', 'sign_walang_isla', 2.45, 0.98, (0, 1.88, 0.08), emit_s=0.35)
    # Dashed red floating ring around empty ocean spot
    for k in range(12):
        a = k * (2 * math.pi / 12.0)
        obj('dr', g_bevel_box(0.45, 0.10, 0.16, r=0.02, seg=1), mat_emit('#ff6b6b', s=1.4),
            (math.cos(a) * 2.1, 0.18, math.sin(a) * 1.4), (0, -a + P2, 0), parent=buoy, shadow=False)
    ANIM['sea_buoy'] = buoy

    # Animated 3D bow water-splash puffs!
    for i in range(12):
        ANIM['sea_splash'].append(obj(f'sp_{i}', g_blob(0.18, 9, 7, seed=i + 50, amp=0.25), m_foam, (0, 0.4, -3.5), parent=g, smooth=True, shadow=False))

    # Vivid tropical clouds & 5 soaring animated seagulls
    for i, (cx, cy, cz, cs) in enumerate([
        (-10.5, 7.8, -32.0, 2.8), (-1.5, 9.2, -38.0, 3.2), (8.8, 7.4, -30.0, 2.5), (3.5, 6.6, -24.0, 1.9)
    ]):
        ANIM['sea_clouds'].append((make_cloud(g, (cx, cy, cz), scale=cs, seed=60 + i), cx, cy, cz, 0.018 + i * 0.004))
    for i, (gx, gy, gz, sc) in enumerate([
        (-3.2, 4.4, -7.8, 0.95), (2.4, 5.1, -9.2, 0.88), (-0.8, 5.6, -12.0, 0.82), (4.2, 4.0, -10.5, 0.78), (-4.5, 5.2, -13.5, 0.75)
    ]):
        ANIM['sea_gulls'].append(_make_seagull(g, f'sg_{i}', (gx, gy, gz), scale=sc))


# ==============================================================================
# SET 4: EXAM CUTAWAY — Vintage 1601 Classroom Analogy (SET_X = 300)
# ("Parang kaklaseng nangongopya ng exam — isang typo noong 1601, kinopya ng Europa!")
# ==============================================================================
def build_exam_cutaway():
    sx = 300.0
    g = grp('SET_exam_cutaway', (sx, 0, 0), parent=ROOT)
    SETS['exam_cutaway'] = g
    SET_X['exam_cutaway'] = sx
    SET_LOOK['exam_cutaway'] = {
        'preset': 'moody_interior',
        'sun_energy': 1.0,
        'sun_elev': 28.0,
        'sun_azim': -38.0,
        'exposure': 0.58,
        'fill_energy': 125.0,
        'fill_color': (0.92, 0.94, 1.0),
        'rim_energy': 42.0,
        'rim_color': (1.0, 0.88, 0.62),
        'glare_threshold': 1.15,
        'glare_mix': -0.68,
        **_WHITE_CARD,
    }

    m_wall = mat_stucco('#d9c7a3')      # bright vintage warm cream-ochre schoolroom wall!
    m_floor = mat_wood('#825733', rough_min=0.38, rough_max=0.54)
    m_oak = mat_wood('#7a4d28', rough_min=0.40, rough_max=0.56)
    m_dark = mat_wood('#452915', rough_min=0.38, rough_max=0.54)
    m_iron = mat_painted_metal('#262d36', rough=0.38, metallic=0.78)
    m_red = mat_car_paint('#dc2626', rough=0.22, coat=0.7)
    m_gold = mat_chrome('#f0c24b', rough=0.22, metallic=0.88)

    # Room bounds: X in [-5.6, 5.6], Z in [-3.8, 3.8], H = 4.6
    room(g, 11.2, 7.6, 4.6, m_wall, m_floor, ceilcol='#4a3624', ink_trim='#4d3018', wainscot=True)

    # GIANT green-slate 3D chalkboard on rear wall ("GEOGRAPHY EXAM · 1601")
    obj('ex_ceil_cap', g_rbox(11.4, 0.35, 4.5, r=0.02, seg=1), m_dark, (0, 4.65, -1.6), parent=g, shadow=False)
    _framed_board(g, 'chalkboard', 'chalkboard_1601', 5.2, 2.55, (0, 2.48, -3.62), frame_col='#5e381c', emit_s=0.42, depth=0.10)
    # Chalk tray + colored 3D chalk sticks + eraser!
    obj('ctray', g_rbox(5.32, 0.08, 0.18, r=0.012, seg=1), m_oak, (0, 1.16, -3.50), parent=g)
    for cx, cc in [(-0.8, '#ffffff'), (-0.5, '#fde047'), (0.4, '#fda4af'), (0.7, '#93c5fd')]:
        obj('chk', g_cyl(0.016, 0.016, 0.14, 8), mat_stucco(cc), (cx, 1.22, -3.48), (0, 0.2, P2), parent=g, shadow=False)

    # Wall clock (make_cutaway_clock) + 1601 wall calendar flanking the chalkboard!
    make_cutaway_clock(g, loc=(-3.55, 3.05, -3.58), r=0.44, hour=4, minute=1)
    # Ticking red second hand overlay (animated!)
    sh_grp = grp('clk_sec', (-3.55, 3.05, -3.51), parent=g)
    obj('sh', g_box(0.022, 0.34, 0.015), mat_emit('#ef4444', s=1.2), (0, 0.14, 0), parent=sh_grp, shadow=False)
    ANIM['ex_clock_sec'] = sh_grp
    make_cutaway_calendar(g, loc=(3.55, 2.98, -3.58), month='1601', day='01', note='TYPO DAY', scale=1.18)

    # Side bookcase + tall twilight classroom window showing saturated blue sky (complementary hue!)
    shelf(g, -4.95, -1.2, ry=P2, rows=5, w=1.9, h=2.65)
    wg = grp('ex_win', (5.45, 2.35, -0.8), (0, -P2, 0), g)
    obj('wf', g_rbox(2.2, 2.2, 0.16, r=0.02, seg=1), m_oak, parent=wg)
    obj('ws', g_plane(1.98, 1.98), mat_emit('#3b82c4', s=1.4), (0, 0, 0.06), parent=wg, shadow=False)
    for mx in (-0.5, 0.5):
        obj('mv', g_box(0.05, 2.0, 0.05), m_oak, (mx, 0, 0.09), parent=wg, shadow=False)
    obj('mh', g_box(2.0, 0.05, 0.05), m_oak, (0, 0, 0.09), parent=wg, shadow=False)

    # 3 Vintage Iron-and-Oak School Exam Desks in a horizontal copy-chain row (z = -0.85, x = -1.65, 0.0, +1.65)
    for i, (dx, tag, badge_col) in enumerate([
        (-1.62, '1. SPAIN (1601)', '#9e202c'),
        ( 0.00, '2. FRANCE', '#1d5ea8'),
        ( 1.62, '3. BRITAIN', '#196b52'),
    ]):
        dg = grp(f'desk_{i}', (dx, 0, -0.85), parent=g)
        # Wrought iron side legs + under-desk cubby box
        for lx in (-0.52, 0.52):
            obj('lg', g_rbox(0.065, 0.86, 0.58, r=0.014, seg=1), m_iron, (lx, 0.43, 0), parent=dg)
        obj('cub', g_rbox(1.16, 0.18, 0.68, r=0.015, seg=1), m_dark, (0, 0.78, 0), parent=dg)
        top = grp('top', (0, 0.90, 0), (0.14, 0, 0), dg)
        obj('plk', g_rbox(1.26, 0.06, 0.78, r=0.015, seg=2), m_oak, parent=top)
        # Colored front desk name plate
        obj('np', g_bevel_box(0.92, 0.14, 0.03, r=0.006, seg=1), mat_painted_metal(badge_col, rough=0.38), (0, 0.77, 0.36), parent=dg, shadow=False)
        make_text_3d(f'nt_{i}', tag, mat_emit('#fff8dc', s=1.0), size=0.072, extrude=0.005, loc=(0, 0.77, 0.38), parent=dg, max_width=0.84)
        # Inkwell + wooden pencil + glowing exam paper flat on desk!
        obj('ink', g_cyl(0.034, 0.042, 0.06, 10), mat_car_paint('#1e3a8a', rough=0.14, coat=1.0), (0.44, 0.06, -0.22), parent=top, shadow=False)
        obj('sht', g_plane(0.56, 0.68), _mat_screen('exam_sheet', emit_s=0.52, rough=0.50), (0, 0.036, 0.02), (-P2, 0, 0), parent=top, shadow=False)
        # Red apple on desk 0!
        if i == 0:
            obj('apl', g_sphere(0.065, 10, 8), m_red, (-0.46, 0.09, -0.22), parent=top, smooth=True, shadow=False)
        # Popping floating copy sheet above each desk (driven by propsAt!)
        ps = grp(f'pop_sheet_{i}', (dx, 1.38, -0.62), (0, 0, 0), g)
        obj('pb', g_bevel_box(0.52, 0.64, 0.014, r=0.004, seg=1), mat_stucco('#faf2db'), parent=ps)
        obj('pf', g_plane(0.50, 0.62), _mat_screen('exam_sheet', emit_s=0.72, rough=0.45), (0, 0, 0.010), parent=ps, shadow=False)
        PROP[f'ex_sheet{i}'] = ps

    # Giant glowing red-gold clue highlight over Spain's 1601 TYPO desk!
    PROP['ex_clue'] = _make_glow_ring(g, 'ex_typo_glow', (-1.62, 0.935, -0.84), col='#ff5252', r=0.38)
    # 3 overhead hanging warm vintage schoolhouse pendant lamps
    for lx in (-1.62, 0.0, 1.62):
        pg = grp(f'pnd_{lx}', (lx, 3.25, -0.85), parent=g)
        obj('cord', g_cyl(0.014, 0.014, 1.2, 6), m_iron, (0, 0.6, 0), parent=pg, shadow=False)
        obj('shd', g_cone(0.32, 0.18, 16), mat_painted_metal('#1d5e43', rough=0.32, metallic=0.4), (0, 0, 0), parent=pg)
        obj('blb', g_sphere(0.095, 10, 8), mat_emit('#ffe28a', s=9.5, practical_kind='lamp'), (0, -0.09, 0), parent=pg, shadow=False)
        _pt_light(pg, f'expt_{lx}', (0, -0.22, 0), energy=130.0, col=(1.0, 0.90, 0.68), radius=0.48, shadow=False)
    _pt_light(g, 'ex_front', (0.0, 2.4, 2.0), energy=105.0, col=(0.94, 0.95, 1.0), radius=1.1, shadow=False)

    # Flying 3D copied exam papers & glowing chalk sparks
    mpap = _mat_screen('bill', emit_s=0.45, rough=0.65)
    for i in range(8):
        ANIM['ex_papers'].append(obj(f'ep_{i}', g_bevel_box(0.28, 0.008, 0.20, r=0.002, seg=1), mpap, (0, 1.8, -0.6), parent=g, shadow=False))
    mspk = mat_emit('#ffd859', s=5.2)
    for i in range(14):
        ANIM['ex_sparks'].append((obj(f'xsp_{i}', g_octa(0.032), mspk, (0, 1.6, -0.8), parent=g, shadow=False),
                                  -2.4 + (i % 7) * 0.8, 1.1 + (i % 4) * 0.45, -1.6 + (i % 3) * 0.8, i * 0.8))

    # Foreground parallax teacher's corner desk + apple + stacked books
    fgd = grp('fg_tdesk', (-2.75, 0, 1.45), (0, 0.28, 0), g)
    obj('t', g_rbox(1.1, 0.92, 0.62, r=0.02, seg=1), m_dark, (0, 0.46, 0), parent=fgd, shadow=False)
    obj('a', g_sphere(0.08, 10, 8), m_red, (0.32, 0.99, 0.05), parent=fgd, smooth=True, shadow=False)
    make_crate(g, 2.85, 1.45, y=0.0, w=0.62, h=0.52, d=0.48, ry=-0.3)


# ==============================================================================
# SET 5: SIARGAO FINALE — Golden-Hour Sunset Pier & Emerald Island (SET_X = 400)
# ==============================================================================
def build_siargao_finale():
    sx = 400.0
    g = grp('SET_siargao_finale', (sx, 0, 0), parent=ROOT)
    SETS['siargao_finale'] = g
    SET_X['siargao_finale'] = sx
    SET_LOOK['siargao_finale'] = {
        'preset': 'golden_hour',
        'sun_energy': 5.4,
        'sun_elev': 16.0,
        'sun_azim': -52.0,
        'exposure': 0.24,
        'fill_energy': 78.0,
        'fill_color': (0.86, 0.74, 1.0),
        'glare_threshold': 1.05,
        'glare_mix': -0.58,
        'glare_size': 7,
        **_WHITE_CARD,
    }

    m_pier = mat_brick_paver('#9e7454', '#865f42', '#b08666', mortar='#d9c5aa', rough_min=0.64, rough_max=0.80, scale=4.0)
    m_stone = mat_concrete('#cbb89e', rough_min=0.70, rough_max=0.86)
    m_wood = mat_wood('#5e371b', rough_min=0.37, rough_max=0.53)
    m_oak = mat_wood('#7a4b29', rough_min=0.42, rough_max=0.58)
    m_brass = mat_chrome('#f0c24b', rough=0.18, metallic=0.92)
    m_sea1 = mat_car_paint('#126c94', rough=0.12, metallic=0.08, coat=1.0)
    m_sea2 = mat_car_paint('#1f95a8', rough=0.10, metallic=0.08, coat=1.0)
    m_sand = mat_stucco('#f2d68a')
    m_foam = mat_stucco('#ffeedb')
    m_lush = mat_foliage('#268a40', rough_min=0.44, rough_max=0.60)

    # Golden-hour stone & brick harbor pier (y = 0)
    obj('pier', g_rbox(14.0, 0.45, 7.6, r=0.04, seg=2), m_pier, (0, -0.225, 0.4), parent=g)
    obj('curb', g_rbox(14.2, 0.20, 0.44, r=0.02, seg=2), m_stone, (0, 0.08, -3.28), parent=g)
    # Stone harbor bollards & low balustrade posts leaving wide ocean vista!
    for bx in (-4.2, -2.6, -1.1, 1.1, 2.6, 4.2):
        obj('bol', g_cyl(0.14, 0.18, 0.66, 12), m_stone, (bx, 0.36, -3.28), parent=g)
        obj('bcap', g_sphere(0.15, 10, 8), m_brass, (bx, 0.72, -3.28), parent=g, shadow=False)
    # Glowing vintage cast-iron harbor streetlamps (FOG_GLOW bloom in golden_hour!)
    for lx in (-3.25, 3.25):
        make_streetlamp(g, lx, -3.10, y=0.0, h=3.65, arm_dir=(1 if lx < 0 else -1), lit=1.6, add_light=True)
    # Framed ironic final sign: "BURADO NA! / ERROR 1601 · SIARGAO PALA!"
    PROP['fin_sign'] = _framed_board(g, 'burado_sign', 'sign_burado', 2.48, 0.78, (0, 2.75, -3.25), emit_s=0.62)
    for sx_p in (-0.98, 0.98):
        obj('spst', g_cyl(0.045, 0.052, 2.50, 10), m_wood, (sx_p, -1.55, -0.04), parent=PROP['fin_sign'], shadow=False)

    # Hero Sunset Map Table with ERASED Velarde 1734 map!
    tbl = grp('fin_table', (0, 0, -0.95), parent=g)
    obj('top', g_rbox(2.35, 0.11, 1.38, r=0.025, seg=2), m_wood, (0, 0.82, 0), parent=tbl)
    obj('rim', g_bevel_box(2.38, 0.028, 1.41, r=0.006, seg=1), m_brass, (0, 0.855, 0), parent=tbl, shadow=False)
    for lx in (-0.98, 0.98):
        for lz in (-0.50, 0.50):
            obj('leg', g_cyl(0.062, 0.050, 0.78, 12), m_wood, (lx, 0.39, lz), parent=tbl)
    obj('mp', g_plane(1.98, 1.12), _mat_screen('map_erased', emit_s=0.45, rough=0.52), (0, 0.885, 0), (-P2, 0, 0), parent=tbl, shadow=False)
    _make_scroll_rack(g, 'fs1', (-2.15, 0, -2.25), ry=0.4)
    _make_barrel(g, 'fb1', (2.35, 0, -2.18), r=0.25, h=0.64)
    make_planter(g, -3.55, -2.4, y=0.0, w=0.72, h=0.44, seed=91)
    _make_palm(g, 'fpL', (-3.55, 0.38, -2.4), h=3.1, curve=0.55, ry=0.4, scale=0.68, seed=91)
    make_planter(g,  3.55, -2.4, y=0.0, w=0.72, h=0.44, seed=92)
    _make_palm(g, 'fpR', ( 3.55, 0.38, -2.4), h=3.1, curve=0.55, ry=-2.6, scale=0.68, seed=92)

    # Dynamic table finale props: vanishing 3D San Juan island + sweeping giant eraser + golden shatter fountain!
    PROP['fin_sanjuan'] = _make_mini_island(g, 'fin_sj', (0.42, 0.885, -0.88), r=0.35, h=0.28, col_rock='#d97032', col_top='#f29f3d', flag_col='#ef4444', with_palms=True, seed=7)
    PROP['fin_eraser'] = _make_3d_eraser(g, 'fin_er', loc=(0.42, 1.24, -0.88), scale=1.18)
    PROP['fin_clue'] = _make_glow_ring(g, 'fin_glow', (0.42, 0.890, -0.88), col='#ffd43b', r=0.46)

    # Sparkling golden-hour shatter confetti gems & expanding energy rings (spectacle finale!)
    gem_cols = ['#ffe066', '#ff9f43', '#48dbfb', '#ff6b6b', '#55efc4']
    for i in range(28):
        mg = mat_emit(gem_cols[i % len(gem_cols)], s=4.8)
        o = obj(f'fgem_{i}', g_octa(0.042), mg, (0.42, 1.1, -0.88), parent=g, shadow=False)
        ANIM['fin_gems'].append((o, i * 0.88, 0.55 + (i % 5) * 0.32, 0.85 + (i % 4) * 0.42))
    for i in range(3):
        mr = mat_emit('#ffd859' if i % 2 == 0 else '#5eead4', s=4.2)
        ANIM['fin_rings'].append(obj(f'fring_{i}', g_torus(0.45, 0.030, 32, 8), mr, (0.42, 1.05, -0.88), (P2, 0, 0), parent=g, shadow=False))

    # Glistening golden-hour ocean lagoon & LUSH 3D SIARGAO PALM ISLAND rising behind the pier!
    obj('f_ocean', g_plane(180.0, 140.0), m_sea1, (0, -0.62, -46.0), (-P2, 0, 0), parent=g, shadow=False)
    for i in range(9):
        wz = -5.2 - i * 3.8
        wg = grp(f'fwv_{i}', (0, -0.44, wz), parent=g)
        obj('cr', g_blob(1.0, 16, 6, seed=80 + i, amp=0.14, sx=28.0 + i * 3.0, sy=0.22, sz=1.4),
            m_sea2 if i % 2 == 0 else m_sea1, parent=wg, smooth=True, shadow=False)
        ANIM['fin_waves'].append((wg, wz, i * 0.85))

    # Hero 3D emerald SIARGAO ISLAND with sandbar, lagoon foam, lush hill, 6 swaying palms & "SIARGAO ✓" sign!
    siar = grp('siargao_island', (-0.2, -0.45, -13.5), parent=g)
    obj('lagoon', g_cyl(4.8, 5.1, 0.08, 28), mat_car_paint('#2dd4bf', rough=0.12, coat=1.0), (0, 0.02, 0), parent=siar, shadow=False)
    obj('sfoam', g_torus(4.2, 0.16, 28, 6), m_foam, (0, 0.10, 0), (P2, 0, 0), parent=siar, shadow=False)
    obj('sand', g_blob(3.8, 20, 10, seed=99, amp=0.14, sx=1.22, sy=0.22, sz=0.82), m_sand, (0, 0.24, 0), parent=siar, smooth=True)
    obj('hill1', g_blob(2.4, 18, 10, seed=101, amp=0.18, sx=1.18, sy=0.58, sz=0.78), m_lush, (-0.75, 0.72, -0.2), parent=siar, smooth=True)
    obj('hill2', g_blob(1.8, 16, 10, seed=103, amp=0.18, sx=1.05, sy=0.52, sz=0.80), mat_foliage('#34a853', rough_min=0.42, rough_max=0.58), (1.35, 0.58, 0.15), parent=siar, smooth=True)
    for k, (px, py, pz, ry, sc) in enumerate([
        (-2.2, 0.82, 0.4, 0.3, 0.78), (-1.1, 1.45, -0.2, 1.8, 0.88), (0.2, 1.12, 0.5, -0.9, 0.82),
        (1.4, 1.18, 0.1, 2.4, 0.85), (2.5, 0.72, 0.3, -1.6, 0.74), (-0.4, 1.38, -0.7, 0.9, 0.80),
    ]):
        ANIM['fin_palms'].append((_make_palm(siar, f'sp_{k}', (px, py, pz), h=3.4, curve=0.72, ry=ry, scale=sc, seed=120 + k), ry))
    _framed_board(siar, 'siar_lbl', 'siargao_sign', 3.0, 1.02, (0.0, 2.55, 1.65), emit_s=0.68)

    # Two bobbing Filipino bangka outrigger boats in the golden lagoon!
    ANIM['fin_bangkas'].append((_make_bangka(g, 'bk1', (-3.4, -0.35, -7.8), ry=0.35, scale=0.85), -3.4, -0.35, -7.8, 0.0))
    ANIM['fin_bangkas'].append((_make_bangka(g, 'bk2', ( 3.8, -0.35, -8.8), ry=-0.45, scale=0.78),  3.8, -0.35, -8.8, 1.9))

    # Sunset multi-lobe pink-gold 3D clouds & soaring golden-hour seagulls!
    for i, (cx, cy, cz, cs) in enumerate([
        (-9.5, 7.2, -32.0, 2.8), (0.0, 8.6, -38.0, 3.4), (9.2, 6.9, -29.0, 2.6), (-3.5, 5.9, -24.0, 2.0)
    ]):
        ANIM['fin_clouds'].append((make_cloud(g, (cx, cy, cz), scale=cs, seed=140 + i), cx, cy, cz, 0.015 + i * 0.003))
    for i, (gx, gy, gz, sc) in enumerate([
        (-2.8, 4.2, -9.8, 0.88), (2.6, 4.8, -11.2, 0.82), (0.0, 5.2, -14.2, 0.78), (4.4, 3.8, -12.4, 0.72)
    ]):
        ANIM['fin_gulls'].append(_make_seagull(g, f'fg_{i}', (gx, gy, gz), scale=sc))

    # Foreground parallax harbor bollards/crates
    _make_barrel(g, 'fg_fbL', (-2.75, 0, 2.15), r=0.28, h=0.72)
    _make_scroll_rack(g, 'fg_fsR', (2.65, 0, 2.10), ry=-0.5)


# Build all 5 procedural PBR sets
build_manila_studio()
build_europe_hall()
build_mindanao_sea()
build_exam_cutaway()
build_siargao_finale()


# ==============================================================================
# PER-FRAME LIVING ENVIRONMENT & 3D FX ANIMATION (Layer E + Layer F)
# ==============================================================================
def _anim_gulls(gulls, f, radius=1.25):
    t = f / 30.0
    for i, gl in enumerate(gulls):
        bx, by, bz = gl['base']
        ph = t * (1.2 + i * 0.15) + i * 1.4
        gl['g'].location = (bx + math.sin(ph) * radius, by + math.cos(ph * 1.3) * 0.28, bz + math.cos(ph * 0.7) * 0.65)
        gl['g'].rotation_euler = (0.08 * math.sin(ph), math.cos(ph) * 0.45, -0.18 * math.sin(ph))
        flap = math.sin(t * (7.5 + i * 0.6) + i) * 0.58
        gl['wl'].rotation_euler = (0, 0, -flap)
        gl['wr'].rotation_euler = (0, 0, flap)


def animate_sets(f, setname, PR):
    t = f / 30.0

    if setname == 'manila_studio':
        for cl, cx, cy, cz, spd in ANIM['manila_clouds']:
            cl.location = (cx + math.sin(t * spd * 12.0 + cx) * 1.2 + (f * spd) % 6.0 - 3.0, cy, cz)
        _anim_gulls(ANIM['manila_gulls'], f, radius=1.15)
        for i, lan in enumerate(ANIM['manila_lanterns']):
            lan.rotation_euler = (0.04 * math.sin(t * 2.1 + i), 0, 0.05 * math.cos(t * 1.8 + i))
        # Glowing clue ring under San Juan island
        g_pow = float(PR.get('m_glow', 0.0))
        _set_glow_ring('m_sj_glow', strength=max(0.0, g_pow), visible=(g_pow > 0.05), frame=f)
        # 3D dust puffs during erasing / atlas slam!
        dust_p = float(PR.get('m_dust', 0.0))
        for i, o in enumerate(ANIM['manila_dust']):
            show(o, dust_p > 0.02)
            if dust_p > 0.02:
                a = i * (2 * math.pi / 10.0) + t * 2.4
                r = 0.18 + dust_p * (0.42 + (i % 3) * 0.14)
                sc = max(0.01, math.sin(min(1.0, dust_p) * math.pi) * (0.85 + (i % 3) * 0.35))
                o.location = (0.38 + math.cos(a) * r, 0.96 + dust_p * (0.38 + (i % 4) * 0.08), -0.85 + math.sin(a) * r * 0.65)
                o.scale = (sc, sc, sc)
        # Playful blue water droplets ("Pero walang lumubog!")
        wat_p = float(PR.get('m_water', 0.0))
        for i, o in enumerate(ANIM['manila_water_drops']):
            show(o, wat_p > 0.02)
            if wat_p > 0.02:
                a = i * (2 * math.pi / 10.0) + 0.3
                u = (wat_p + i * 0.07) % 1.0
                r = 0.16 + u * 0.56
                o.location = (0.48 + math.cos(a) * r, 1.04 + math.sin(u * math.pi) * 0.58, -0.88 + math.sin(a) * r * 0.65)
                sc = max(0.01, (1.0 - u) * 1.25)
                o.scale = (sc, sc * 1.35, sc)
        # Golden ink sparks continuously orbiting active clue / eraser!
        spk_p = float(PR.get('m_sparks', 0.6))
        for i, o in enumerate(ANIM['manila_sparks']):
            show(o, spk_p > 0.05)
            if spk_p > 0.05:
                a = t * (2.6 + (i % 3) * 0.5) + i * 0.45
                r = 0.25 + (i % 5) * 0.13
                y = 0.98 + ((t * 0.65 + i * 0.19) % 0.85)
                sc = spk_p * (0.55 + 0.45 * math.sin(t * 7.0 + i))
                o.location = (0.46 + math.cos(a) * r, y, -0.88 + math.sin(a) * r * 0.68)
                o.rotation_euler = (t * 4 + i, t * 3, i)
                o.scale = (sc, sc, sc)

    elif setname == 'europe_hall':
        if ANIM['eu_globe'] is not None:
            ANIM['eu_globe'].rotation_euler = (0, t * 0.95, 0.32)
        for i, fl in enumerate(ANIM['eu_flames']):
            sc = 0.88 + 0.22 * math.sin(t * 14.0 + i * 1.7)
            fl.scale = (sc, 0.92 + 0.28 * math.cos(t * 11.0 + i), sc)
        for i, ch in enumerate(ANIM['eu_chandeliers']):
            ch.rotation_euler = (0.015 * math.sin(t * 1.3 + i), t * 0.08 * (1 if i == 0 else -1), 0.018 * math.cos(t * 1.1 + i))
        for o, bx, by, bz, ph in ANIM['eu_sparks']:
            o.location = (bx + math.sin(t * 1.1 + ph) * 0.28, by + math.cos(t * 0.9 + ph) * 0.22, bz + math.sin(t * 0.8 + ph) * 0.24)
            sc = 0.55 + 0.45 * math.sin(t * 4.2 + ph)
            o.scale = (sc, sc, sc)
        _set_glow_ring('eu_map_glow', strength=float(PR.get('eu_glow', 1.0)), visible=(float(PR.get('eu_glow', 1.0)) > 0.05), frame=f)
        fk = float(PR.get('eu_fake_glow', 0.0))
        _set_glow_ring('eu_fake_glow', strength=fk, visible=(fk > 0.05), frame=f)

    elif setname == 'mindanao_sea':
        for wg, wz, ph in ANIM['sea_waves']:
            wg.location = (math.sin(t * 1.8 + ph) * 0.85, -0.36 + math.sin(t * 2.8 + ph) * 0.22, wz + math.cos(t * 1.6 + ph) * 0.28)
            wg.rotation_euler = (0.04 * math.sin(t * 2.6 + ph), 0, 0.015 * math.cos(t * 2.0 + ph))
        if ANIM['sea_deck'] is not None:
            ANIM['sea_deck'].location = (0, math.sin(t * 2.4) * 0.06, 0)
            ANIM['sea_deck'].rotation_euler = (0.018 * math.sin(t * 2.4), 0, 0.022 * math.cos(t * 1.9))
        if ANIM['sea_sail'] is not None:
            b = 1.0 + 0.14 * math.sin(t * 3.8)
            ANIM['sea_sail'].scale = (1.0, 1.0, b)
        if ANIM['sea_lantern'] is not None:
            ANIM['sea_lantern'].rotation_euler = (0.14 * math.sin(t * 3.2), 0, 0.18 * math.cos(t * 2.7))
        if ANIM['sea_buoy'] is not None:
            ANIM['sea_buoy'].location = (0.35 + math.sin(t * 1.5) * 0.25, -0.14 + math.sin(t * 2.9 + 0.8) * 0.18, -8.6)
            ANIM['sea_buoy'].rotation_euler = (0.08 * math.sin(t * 2.5), math.sin(t * 0.9) * 0.14, 0.11 * math.cos(t * 2.2))
        _anim_gulls(ANIM['sea_gulls'], f, radius=1.85)
        for cl, cx, cy, cz, spd in ANIM['sea_clouds']:
            cl.location = (cx + ((f * spd) % 8.0) - 4.0, cy, cz)
        spl = float(PR.get('sea_splash', 0.6))
        for i, o in enumerate(ANIM['sea_splash']):
            u = (t * 1.45 + i * 0.13) % 1.0
            side = -1 if i % 2 == 0 else 1
            o.location = (side * (0.45 + u * 2.2), 0.12 + math.sin(u * math.pi) * (0.65 + spl * 0.85), -3.35 - (i % 4) * 0.48)
            sc = max(0.01, math.sin(u * math.pi) * (0.6 + spl * 0.9))
            o.scale = (sc, sc, sc)

    elif setname == 'exam_cutaway':
        if ANIM['ex_clock_sec'] is not None:
            ANIM['ex_clock_sec'].rotation_euler = (0, 0, -t * 1.25)
        pf = float(PR.get('ex_fly', 0.4))
        for i, o in enumerate(ANIM['ex_papers']):
            show(o, pf > 0.05)
            if pf > 0.05:
                u = (t * 0.72 + i * 0.14) % 1.0
                o.location = (-2.1 + u * 4.4, 1.38 + math.sin(u * math.pi * 2 + i) * 0.36 + (i % 3) * 0.22, -0.95 + math.cos(u * 5 + i) * 0.45)
                o.rotation_euler = (math.sin(t * 5 + i) * 0.65, t * 2.6 + i, math.cos(t * 4.2 + i) * 0.55)
                sc = pf * (0.85 + 0.25 * math.sin(i))
                o.scale = (sc, sc, sc)
        for o, bx, by, bz, ph in ANIM['ex_sparks']:
            o.location = (bx + math.sin(t * 1.6 + ph) * 0.22, by + math.cos(t * 1.3 + ph) * 0.20, bz)
            sc = 0.6 + 0.4 * math.sin(t * 5.0 + ph)
            o.scale = (sc, sc, sc)
        _set_glow_ring('ex_typo_glow', strength=float(PR.get('ex_glow', 1.2)), visible=(float(PR.get('ex_glow', 1.2)) > 0.05), frame=f)

    elif setname == 'siargao_finale':
        for wg, wz, ph in ANIM['fin_waves']:
            wg.location = (math.sin(t * 1.5 + ph) * 0.75, -0.44 + math.sin(t * 2.4 + ph) * 0.16, wz)
        for bgk, bx, by, bz, ph in ANIM['fin_bangkas']:
            bgk.location = (bx + math.sin(t * 0.8 + ph) * 0.35, by + math.sin(t * 2.3 + ph) * 0.09, bz)
            bgk.rotation_euler = (0.04 * math.sin(t * 2.1 + ph), 0.35 if bx < 0 else -0.45, 0.06 * math.cos(t * 1.9 + ph))
        for pm, bry in ANIM['fin_palms']:
            pm.rotation_euler = (0.03 * math.sin(t * 2.0 + bry), bry, 0.04 * math.cos(t * 1.7 + bry))
        _anim_gulls(ANIM['fin_gulls'], f, radius=1.9)
        for cl, cx, cy, cz, spd in ANIM['fin_clouds']:
            cl.location = (cx + ((f * spd) % 7.0) - 3.5, cy, cz)
        _set_glow_ring('fin_glow', strength=float(PR.get('fin_glow', 1.2)), visible=(float(PR.get('fin_glow', 1.2)) > 0.05), frame=f)
        # Spectacular golden shatter fountain on "naglaho ang buong isla."!
        burst = float(PR.get('fin_burst', 0.0))
        for i, (o, ang, spd, hmul) in enumerate(ANIM['fin_gems']):
            show(o, burst > 0.01)
            if burst > 0.01:
                u = clamp(burst * 1.15 - (i % 4) * 0.04, 0.0, 1.0)
                r = 0.12 + u * spd * 2.1
                y = 0.96 + u * hmul * 2.2 - 0.55 * (u ** 2)
                sc = max(0.01, math.sin(min(1.0, u * 1.15) * math.pi * 0.88) * 1.45)
                o.location = (0.42 + math.cos(ang + t * 1.8) * r, y, -0.88 + math.sin(ang + t * 1.8) * r * 0.72)
                o.rotation_euler = (t * 6.0 + i, t * 5.0, i)
                o.scale = (sc, sc, sc)
        for i, o in enumerate(ANIM['fin_rings']):
            u = clamp(burst * 1.4 - i * 0.22, 0.0, 1.0)
            show(o, burst > 0.02 and 0.0 < u < 0.98)
            if burst > 0.02 and 0.0 < u < 0.98:
                sc = 0.4 + u * 3.6
                o.location = (0.42, 0.92 + u * 0.24, -0.88)
                o.scale = (sc, sc, max(0.12, 1.0 - u))
