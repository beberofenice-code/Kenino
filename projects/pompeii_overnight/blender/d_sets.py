# Blender 4.2+ EEVEE Next PBR Sets for "pompeii_overnight"
# ("The City That Disappeared Overnight — What happened to Pompeii.")
#
# 6 dense, cinematic procedural PBR sets matching story.js SX offsets:
#   1. street       (SET_X =   0) -> 'morning_crisp'   (Sunlit Pompeii Via dell'Abbondanza + green Vesuvius behind)
#   2. street_ash   (SET_X = 100) -> dark ash storm    (Eruption cloud + 3D falling pumice + rising ash + measuring post)
#   3. street_dawn  (SET_X = 200) -> crimson dawn      (Red dawn pyroclastic surge + open-top comparison roadster)
#   4. bakery       (SET_X = 300) -> 'moody_interior'  (Modestus' stone bakery: glowing dome oven, millstones, door ash)
#   5. vineyard     (SET_X = 400) -> 'morning_crisp'   (Lush Mt. Vesuvius hillside vineyard + steam fissure)
#   6. dig          (SET_X = 500) -> 'golden_hour'     (1748 Bourbon excavation pit: breakable wall + 81 carbonised loaves)
#
# Coordinates: three.js Y-up, set-local (ROOT rotates +90 deg X).
# ONLY characters are 2D cards (faces pure bright white via _WHITE_CARD); ALL props, amphorae,
# loaves, clouds, falling ash, steam, dust, wall bricks, birds, vines, mountains, signs are real 3D!

SETS = {}
SET_X = {}
SET_LOOK = {}
PROP = {}

_WHITE_CARD = {'card_lit_mix': 0.08, 'card_emit_gain': 1.15, 'card_tint': (1.0, 1.0, 1.0)}

_GLOW_RINGS = {}


def _make_glow_ring(parent, name, loc, col='#ffcf40', r=0.48):
    g = grp('grng_' + name, loc, (0, 0, 0), parent)
    m1 = mat_emit(col, s=3.4, unique=True)
    m2 = mat_emit(col, s=2.0, unique=True)
    obj('r1', g_torus(r, 0.018, 32, 8), m1, (0, 0.012, 0), (P2, 0, 0), parent=g, shadow=False)
    obj('r2', g_torus(r * 1.18, 0.010, 32, 6), m2, (0, 0.008, 0), (P2, 0, 0), parent=g, shadow=False)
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


def _mat_screen(name, emit_s=0.40, rough=0.52):
    key = ('pom_scr', name, emit_s, rough)
    if key in MATS:
        return MATS[key]
    p = os.path.join(DATA, 'tex', name + '.png')
    if not os.path.exists(p):
        return mat_emit('#ffe066', s=emit_s)
    m = bpy.data.materials.new('pom_scr_' + name)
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


def _pt_light(parent, name, loc, energy=45.0, col=(1.0, 0.80, 0.50), radius=0.25, shadow=False, kind='lamp'):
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


def _framed_board(parent, name, tex_name, w, h, loc=(0, 0, 0), rot=(0, 0, 0),
                  frame_col='#59341a', trim_col='#d9a643', emit_s=0.38, depth=0.07):
    g = grp('brd_' + name, loc, rot, parent)
    fm = mat_wood(frame_col, rough_min=0.40, rough_max=0.58)
    tm = mat_chrome(trim_col, rough=0.28, metallic=0.82)
    obj('bk', g_rbox(w + 0.14, h + 0.14, depth, r=0.018, seg=2), fm, (0, 0, -depth * 0.5 - 0.004), parent=g)
    for sx_s in (-1, 1):
        for sy_s in (-1, 1):
            obj('st', g_sphere(0.026, 8, 6), tm, (sx_s * (w * 0.5 + 0.03), sy_s * (h * 0.5 + 0.03), 0.008), parent=g, shadow=False)
    obj('face', g_plane(w, h), _mat_screen(tex_name, emit_s=emit_s, rough=0.52), (0, 0, 0.008), parent=g, shadow=False)
    return g


def _make_amphora(parent, name, loc, scale=1.0, col='#b55736', shadow=True):
    """Roman clay amphora / dolium vessel with two curved ear handles."""
    g = grp('amp_' + name, loc, (0, 0, 0), parent)
    g.scale = (scale, scale, scale)
    m = mat_stucco(col, '#7d341c', scale=4.2, bump=0.28)
    prof = [
        (0.0, 0.0), (0.08, 0.0), (0.14, 0.08), (0.17, 0.24),
        (0.14, 0.36), (0.065, 0.44), (0.06, 0.54), (0.095, 0.58),
        (0.072, 0.59), (0.045, 0.52), (0.0, 0.50),
    ]
    obj('body', g_lathe(prof, seg=14), m, parent=g, smooth=True, shadow=shadow)
    for sgn in (-1, 1):
        pts = [(sgn * 0.065, 0.51, 0), (sgn * 0.145, 0.49, 0), (sgn * 0.155, 0.36, 0), (sgn * 0.125, 0.31, 0)]
        obj('hdl', g_tube(pts, 0.015, seg=6, r_end=0.014, cap_ends=True), m, parent=g, shadow=False)
    return g


def _make_loaf(parent, name, loc, r=0.14, h=0.072, charred=False, share_prefix=None, shadow=True):
    """Authentic Pompeian panis quadratus scored round loaf (golden or carbonised)."""
    g = grp('lf_' + name, loc, (0, 0, 0), parent)
    if charred:
        mc = mat_concrete('#2a221d', '#14100d', scale=5.0, bump=0.45, rough_min=0.82, rough_max=0.96)
        ms = mat_concrete('#14100d', '#0b0807', scale=6.0, bump=0.35)
    else:
        mc = mat_stucco('#cc8335', '#8c4b14', scale=4.8, bump=0.32)
        ms = mat_wood('#7a3b10', '#4a2007', scale=6.0)
    sh_b = (share_prefix + '_b') if share_prefix else None
    sh_g = (share_prefix + '_g') if share_prefix else None
    prof = [(0.0, 0.0), (r * 0.88, 0.0), (r, h * 0.35), (r * 0.94, h * 0.72), (r * 0.62, h * 0.96), (0.0, h)]
    obj('dome', g_lathe(prof, seg=14), mc, parent=g, share=sh_b, smooth=True, shadow=shadow)
    obj('belt', g_torus(r * 0.94, r * 0.075, 14, 6), ms, (0, h * 0.36, 0), (P2, 0, 0), parent=g, share=sh_g, shadow=False)
    for k in range(4):
        obj('sc', g_box(r * 1.72, 0.012, 0.014), ms, (0, h * 0.88, 0), (0, k * math.pi / 4.0, 0), parent=g, shadow=False)
    return g


def _make_cypress(parent, name, loc, h=4.8, scale=1.0, seed=1):
    g = grp('cyp_' + name, loc, (0, 0, 0), parent)
    g.scale = (scale, scale, scale)
    mt = mat_wood('#5e3d24', '#3b2413')
    mf = mat_foliage('#235425', '#347330', '#4d8c3e', scale=4.0)
    obj('tr', g_cyl(0.11, 0.16, h * 0.32, 8), mt, (0, h * 0.16, 0), parent=g, shadow=False)
    obj('c1', g_blob(0.58, 10, 8, seed=seed, amp=0.18, sx=0.72, sy=1.85, sz=0.72), mf, (0, h * 0.48, 0), parent=g, smooth=True, shadow=False)
    obj('c2', g_blob(0.46, 10, 8, seed=seed + 3, amp=0.16, sx=0.68, sy=2.05, sz=0.68), mf, (0, h * 0.78, 0), parent=g, smooth=True, shadow=False)
    return g


def _make_stone_pine(parent, name, loc, h=5.4, scale=1.0, seed=1):
    g = grp('pin_' + name, loc, (0, 0, 0), parent)
    g.scale = (scale, scale, scale)
    mt = mat_wood('#7a4b2b', '#4d2b16')
    mf = mat_foliage('#2d692c', '#458a3c', '#69ab52', scale=4.2)
    pts = [(0, 0, 0), (0.18, h * 0.35, 0.10), (-0.12, h * 0.72, -0.05)]
    obj('tr', g_tube(pts, 0.18, seg=8, r_end=0.11), mt, parent=g, smooth=True, shadow=False)
    for k, (dx, dy, dz, rad) in enumerate([
        (-0.55, h * 0.78, 0.22, 1.05), (0.65, h * 0.80, -0.18, 0.98), (0.05, h * 0.92, 0.05, 1.25),
    ]):
        obj('cr', g_blob(rad, 12, 8, seed=seed + k * 5, amp=0.18, sx=1.45, sy=0.45, sz=1.35), mf, (dx, dy, dz), parent=g, smooth=True, shadow=False)
    return g


def _make_vesuvius(parent, name, loc=(4.0, 0.0, -58.0), base_r=22.0, height=17.5, green=True, crater_glow=False):
    """Iconic Somma-Vesuvius volcanic cone + shoulder ridge silhouetted clearly against sky."""
    g = grp('vesuv_' + name, loc, (0, 0, 0), parent)
    if green:
        m_low = mat_foliage('#447d33', '#5c9c40', '#7bb854', scale=0.8)
        m_mid = mat_foliage('#35662b', '#4a8037', '#679c4b', scale=1.1)
        m_top = mat_concrete('#7a6c52', '#5c4e38', scale=0.5, bump=0.42)
    else:
        m_low = mat_concrete('#4f4742', '#332d2a', scale=0.6, bump=0.48)
        m_mid = mat_concrete('#3d3836', '#252120', scale=0.8, bump=0.50)
        m_top = mat_concrete('#2e2928', '#1b1716', scale=1.0, bump=0.52)

    # Tiered volcanic cone + Monte Somma secondary ridge
    obj('base', g_cone(base_r, height * 0.58, 22), m_low, (0, height * 0.29, 0), parent=g, smooth=True, shadow=False)
    obj('mid', g_cone(base_r * 0.68, height * 0.56, 22), m_mid, (0, height * 0.56, 0), parent=g, smooth=True, shadow=False)
    obj('summit', g_cyl(base_r * 0.16 if not green else base_r * 0.11, base_r * 0.34, height * 0.34, 20), m_top,
        (0, height * 0.84, 0), parent=g, smooth=True, shadow=False)
    obj('somma', g_blob(base_r * 0.36, 14, 10, seed=19, amp=0.14, sx=1.35, sy=0.72, sz=0.90),
        m_mid, (-base_r * 0.42, height * 0.38, 1.8), (0, 0, -0.22), parent=g, smooth=True, shadow=False)

    if green:
        # Organic vineyard grove clumps on sunlit lower volcanic slope (no horizontal bars!)
        m_vrow = mat_foliage('#65a83e', '#457828', '#89c75a', scale=1.6)
        for k, (vx, vy, vz, vr) in enumerate((
            (-7.0, height * 0.24, base_r * 0.58, 2.8),
            ( 5.5, height * 0.22, base_r * 0.62, 3.0),
            (-2.0, height * 0.36, base_r * 0.46, 2.4),
            ( 8.5, height * 0.34, base_r * 0.44, 2.5),
            ( 0.5, height * 0.16, base_r * 0.72, 3.4),
        )):
            obj(f'vg_{k}', g_blob(vr, 10, 8, seed=k + 12, amp=0.22, sx=1.6, sy=0.55, sz=0.9),
                m_vrow, (vx, vy, vz), parent=g, smooth=True, shadow=False)
    if crater_glow:
        m_lava = mat_emit('#ff5514', s=6.5)
        obj('lava', g_cyl(base_r * 0.14, base_r * 0.12, 1.2, 16), m_lava, (0, height * 0.99, 0), parent=g, shadow=False)
    return g


def _make_bird(parent, name, loc, scale=1.0):
    g = grp('brd_' + name, loc, (0, 0, 0), parent)
    g.scale = (scale, scale, scale)
    mw = mat_stucco('#faf7f0')
    mtip = mat_painted_metal('#2d3748', rough=0.55, metallic=0.1)
    mbk = mat_painted_metal('#f59e0b', rough=0.4, metallic=0.1)
    obj('bd', g_blob(0.11, 10, 8, seed=1, amp=0.08, sx=0.75, sy=0.55, sz=1.8), mw, parent=g, smooth=True, shadow=False)
    obj('hd', g_sphere(0.06, 8, 6), mw, (0, 0.03, 0.20), parent=g, smooth=True, shadow=False)
    obj('bk', g_cone(0.02, 0.08, 6), mbk, (0, 0.02, 0.27), (P2, 0, 0), parent=g, shadow=False)
    wl = grp('wl', (-0.05, 0.03, 0.02), (0, 0, 0), g)
    wr = grp('wr', (0.05, 0.03, 0.02), (0, 0, 0), g)
    obj('w1', g_bevel_box(0.34, 0.024, 0.13, r=0.008, seg=1), mw, (-0.17, 0, 0), parent=wl, shadow=False)
    obj('w2', g_bevel_box(0.15, 0.020, 0.09, r=0.006, seg=1), mtip, (-0.39, -0.01, -0.02), parent=wl, shadow=False)
    obj('w3', g_bevel_box(0.34, 0.024, 0.13, r=0.008, seg=1), mw, (0.17, 0, 0), parent=wr, shadow=False)
    obj('w4', g_bevel_box(0.15, 0.020, 0.09, r=0.006, seg=1), mtip, (0.39, -0.01, -0.02), parent=wr, shadow=False)
    return {'g': g, 'wl': wl, 'wr': wr, 'base': loc}


def _make_question_mark(parent, name, loc=(0, 0, 0)):
    g = grp('qm_' + name, loc, (0, 0, 0), parent)
    mg = mat_emit('#ffd43b', s=3.6)
    mrim = mat_chrome('#f0a818', rough=0.18, metallic=0.92)
    make_text_3d('qtxt', '?', mg, size=1.05, extrude=0.08, bevel=0.018, loc=(0, 0.12, 0), parent=g)
    obj('qhalo', g_torus(0.62, 0.026, 28, 8), mrim, (0, 0.14, -0.05), (0, 0, 0), parent=g, shadow=False)
    return g


def _make_hanging_lantern(parent, name, loc, chain_len=0.65, energy=36.0, add_pt=True):
    g = grp('hlan_' + name, loc, (0, 0, 0), parent)
    mi = mat_painted_metal('#24272c', rough=0.38, metallic=0.78)
    mgl = mat_emit('#ffcf66', s=6.5, practical_kind='lamp')
    obj('ch', g_cyl(0.012, 0.012, chain_len, 8), mi, (0, -chain_len * 0.5, 0), parent=g, shadow=False)
    obj('cap', g_cone(0.16, 0.11, 8), mi, (0, -chain_len, 0), parent=g, shadow=False)
    obj('core', g_cyl(0.085, 0.072, 0.20, 8), mgl, (0, -chain_len - 0.14, 0), parent=g, shadow=False)
    obj('bot', g_cone(0.095, 0.07, 8), mi, (0, -chain_len - 0.25, 0), (math.pi, 0, 0), parent=g, shadow=False)
    if add_pt:
        _pt_light(g, 'lpt', (0, -chain_len - 0.16, 0.04), energy=energy, col=(1.0, 0.78, 0.44), radius=0.22)
    return g


def _make_brazier(parent, name, loc, energy=32.0, add_pt=True):
    g = grp('brz_' + name, loc, (0, 0, 0), parent)
    mbr = mat_chrome('#4e3824', rough=0.35, metallic=0.82)
    mcoal = mat_emit('#ff5e14', s=5.5, practical_kind='lamp')
    obj('bwl', g_cone(0.26, 0.18, 12), mbr, (0, 0.62, 0), (math.pi, 0, 0), parent=g)
    obj('rim', g_torus(0.25, 0.025, 16, 6), mbr, (0, 0.70, 0), (P2, 0, 0), parent=g, shadow=False)
    for k in range(3):
        a = k * (2 * math.pi / 3.0)
        obj('leg', g_cyl(0.022, 0.028, 0.66, 8), mbr, (math.cos(a) * 0.16, 0.33, math.sin(a) * 0.16),
            (math.sin(a) * 0.14, 0, -math.cos(a) * 0.14), parent=g)
    obj('coal', g_blob(0.16, 10, 8, seed=3, amp=0.18, sx=1.0, sy=0.45, sz=1.0), mcoal, (0, 0.71, 0), parent=g, shadow=False)
    if add_pt:
        _pt_light(g, 'bpt', (0, 0.90, 0), energy=energy, col=(1.0, 0.60, 0.24), radius=0.18)
    return g


def _apply_tr(o, v):
    if o is None or not isinstance(v, list):
        return
    o.location = v[0:3]
    if len(v) >= 6:
        o.rotation_euler = (v[3], v[4], v[5])
    sc_ = v[6] if len(v) > 6 else 1.0
    o.scale = (max(sc_, 1e-4),) * 3
    show(o, sc_ > 1e-3)


# Global animated object handles
ANIM = {
    'street_birds': [], 'street_clouds': [], 'street_steam': [], 'street_fountain_drops': [],
    'ash_flakes': [], 'ash_plume': None, 'ash_layer': None, 'ash_plume_glow': None, 'ash_flash_pt': None,
    'dawn_plume': None, 'dawn_layer': None, 'dawn_pcloud_glow': [], 'dawn_wheels': [], 'dawn_embers': [],
    'bakery_flames': [], 'bakery_oven_pt': None, 'bakery_lamps': [], 'bakery_door_ash': [], 'bakery_door_pt': None,
    'vine_clouds': [], 'vine_birds': [], 'vine_steam': [], 'vine_grapes': [],
    'dig_wall_bricks': [], 'dig_wall_orig': [], 'dig_dust': [], 'dig_loaf_pt': None, 'dig_clouds': [], 'dig_lanterns': [],
}


# ==============================================================================
# SETS 1-3: POMPEII VIA DELL'ABBONDANZA (sunny / ash / dawn variants)
# ==============================================================================
def build_pompeii_street(set_name, sx, variant='sunny'):
    g = grp('SET_' + set_name, (sx, 0, 0), parent=ROOT)
    SETS[set_name] = g
    SET_X[set_name] = sx

    if variant == 'sunny':
        SET_LOOK[set_name] = {
            'preset': 'morning_crisp',
            'sky_stops': [(0.00, '#8ad5f7'), (0.32, '#41a6e3'), (0.68, '#1c6dc4'), (1.00, '#0e4796')],
            'gradient_mix': 0.76, 'sun_energy': 4.9, 'sun_elev': 37.0, 'sun_azim': -44.0,
            'exposure': 0.16, 'fill_energy': 84.0, 'glare_threshold': 1.25, 'glare_mix': -0.68,
            **_WHITE_CARD,
        }
    elif variant == 'ash':
        SET_LOOK[set_name] = {
            'preset': 'morning_crisp',
            'sky_stops': [(0.00, '#805238'), (0.26, '#4c3e3c'), (0.62, '#2a2a31'), (1.00, '#14151b')],
            'gradient_mix': 0.90, 'cam_strength': 0.85, 'gi_strength': 0.25,
            'wisp_strength': 0.08, 'wisp_col': '#594b45',
            'sun_energy': 1.45, 'sun_color': (1.0, 0.56, 0.26), 'sun_elev': 28.0, 'sun_azim': -32.0,
            'fill_energy': 46.0, 'fill_color': (0.62, 0.65, 0.74),
            'rim_energy': 56.0, 'rim_color': (1.0, 0.46, 0.18), 'rim_offset': (4.0, 8.0, -14.0),
            'practical_scale': 1.85, 'cloud_col': '#474240', 'cloud_tint': '#211e1d', 'cloud_emit': 0.10,
            'exposure': 0.08, 'glare_threshold': 1.05, 'glare_mix': -0.24, 'glare_size': 7,
            'lift': (0.98, 0.98, 1.00), 'gamma': (1.01, 0.99, 0.97), 'gain': (1.03, 0.98, 0.94),
            **_WHITE_CARD,
        }
    else:  # 'dawn'
        SET_LOOK[set_name] = {
            'preset': 'golden_hour',
            'sky_stops': [(0.00, '#ffa359'), (0.30, '#e35539'), (0.64, '#6e2347'), (1.00, '#22102b')],
            'gradient_mix': 0.88, 'cam_strength': 1.15, 'gi_strength': 0.24,
            'sun_energy': 4.4, 'sun_color': (1.0, 0.44, 0.18), 'sun_elev': 12.5, 'sun_azim': -52.0,
            'fill_energy': 48.0, 'fill_color': (0.64, 0.48, 0.82),
            'rim_energy': 72.0, 'rim_color': (1.0, 0.55, 0.22),
            'practical_scale': 1.75, 'cloud_col': '#f29a6b', 'cloud_tint': '#4c2638', 'cloud_emit': 0.24,
            'exposure': 0.12, 'glare_threshold': 1.06, 'glare_mix': -0.22, 'glare_size': 8,
            **_WHITE_CARD,
        }

    # Materials (cached globally across street variants)
    m_road  = mat_concrete('#595550', '#3d3935', scale=1.8, bump=0.45, rough_min=0.72, rough_max=0.90)
    m_paver = mat_brick_paver('#ba7855', '#965c3e', '#d1926e', mortar='#d8cbb2', rough_min=0.66, rough_max=0.82, scale=4.0)
    m_curb  = mat_concrete('#cbbda4', '#9e9078', scale=2.2, bump=0.30)
    m_stuc  = mat_stucco('#e0c39b', '#b89a72')
    m_ochre = mat_stucco('#dba968', '#ad7d42')
    m_red   = mat_brick_wall('#9e3628', '#78261b', mortar='#d4c6af', rough_min=0.70, rough_max=0.86)
    m_pom_r = mat_stucco('#8f271e', '#631812')
    m_tile  = mat_brick_wall('#a83c26', '#882b18', mortar='#592014', rough_min=0.58, rough_max=0.76)
    m_wood  = mat_wood('#6b3f20', '#40220f', rough_min=0.52, rough_max=0.72)
    m_darkw = mat_wood('#3d2210', '#241207')
    m_marb  = mat_concrete('#ece2ce', '#cfc0a6', scale=2.5, bump=0.16, rough_min=0.45, rough_max=0.65)
    m_water = mat_car_paint('#1f8fbf', rough=0.10, metallic=0.0, coat=0.9)
    m_hill  = mat_foliage('#657a3c', '#4a5c2c', '#82944f', scale=1.4) if variant == 'sunny' else mat_concrete('#4f4640', '#352e2a', scale=0.8)

    # ---- GROUND, ROAD, STEPPING STONES & SIDEWALK (y=0 road, y=0.30 raised Roman sidewalk) ----
    obj('road', g_bevel_box(36.0, 0.24, 15.0, r=0.02, seg=2), m_road, (0, -0.12, 3.2), parent=g)
    # Recessed basalt wheel ruts & curb edge stones
    for rz in (-1.0, 0.8):
        obj('rut', g_box(28.0, 0.015, 0.22), mat_concrete('#403c38', '#2c2926'), (0, 0.005, rz), parent=g, shadow=False)
    for cx_s in range(-12, 13, 2):
        obj('curb', g_rbox(1.94, 0.30, 0.34, r=0.025, seg=2), m_curb, (cx_s, 0.15, -2.50), parent=g)
    # Raised Roman Sidewalk (z = -4.35 .. -2.35, top flush at y = 0.30!)
    obj('sw_base', g_bevel_box(28.0, 0.30, 2.05, r=0.02, seg=2), m_paver, (0, 0.15, -3.38), parent=g)
    # Iconic Pompeian travertine crossing stepping stones along z ~ -1.35..-0.55 (keeping e3_car clear at z=0.25!)
    for sx_s, sz_s in ((0.75, -1.65), (1.30, -1.10), (1.85, -1.65)):
        obj('step', g_rbox(0.46, 0.24, 0.72, r=0.05, seg=2), m_curb, (sx_s, 0.12, sz_s), parent=g)

    # Far hillside valley floor behind city (so Vesuvius & horizon never crack open)
    obj('valley', g_plane(180.0, 120.0), m_hill, (0, -0.25, -62.0), (-P2, 0, 0), parent=g, shadow=False)

    # ---- LEFT BUILDING: THERMOPOLIUM "VINUM FELIX" (x = -6.0 .. -1.35, z = -4.35) ----
    tg = grp('thermopolium', (0, 0, -4.35), parent=g)
    # Side walls & rear interior alcove behind counter (t_rgt ends at world z=-3.85 so never blocks Gaius!)
    obj('t_back', g_rbox(4.65, 4.45, 0.35, r=0.02, seg=2), m_stuc, (-3.65, 2.52, -0.55), parent=tg)
    obj('t_dado', g_rbox(4.50, 1.35, 0.08, r=0.01, seg=1), m_pom_r, (-3.65, 0.97, -0.36), parent=tg)
    obj('t_lft', g_rbox(0.38, 4.45, 2.15, r=0.02, seg=2), m_red, (-5.85, 2.52, 0.35), parent=tg)
    obj('t_rgt', g_rbox(0.32, 4.45, 1.05, r=0.02, seg=2), m_red, (-1.45, 2.52, -0.05), parent=tg)
    obj('t_hdr', g_rbox(4.78, 1.05, 0.55, r=0.02, seg=2), m_stuc, (-3.65, 4.18, 0.20), parent=tg)
    obj('t_corn', g_rbox(5.05, 0.20, 0.72, r=0.02, seg=2), m_curb, (-3.65, 4.78, 0.24), parent=tg)
    obj('t_roof', g_rbox(5.25, 0.20, 2.45, r=0.03, seg=2), m_tile, (-3.65, 5.18, 0.45), (0.28, 0, 0), parent=tg)
    # Decorative arched lintel + upper fresco panel behind Felix
    obj('t_arch', g_torus(1.38, 0.16, 18, 8, math.pi), m_red, (-2.62, 2.55, 0.18), parent=tg)
    _framed_board(tg, 'fresco', 'fresco_vinum', 2.10, 1.05, (-2.65, 2.25, -0.33), frame_col='#5e2a16', trim_col='#e0b143', emit_s=0.34)
    _framed_board(tg, 'th_sign', 'sign_thermopolium', 2.25, 0.74, (-3.45, 3.82, 0.56), frame_col='#4f2314', trim_col='#e8b84b', emit_s=0.40)
    # Wooden shelf with mini wine bottles inside shop
    obj('shf', g_rbox(1.75, 0.06, 0.30, r=0.01, seg=1), m_wood, (-3.85, 1.85, -0.22), parent=tg)
    for bx_i, bcol in ((-4.35, '#a84728'), (-3.95, '#2b6e5e'), (-3.55, '#c46c35'), (-3.15, '#7a2520')):
        _make_amphora(tg, f'sh_{bx_i}', (bx_i, 1.88, -0.22), scale=0.42, col=bcol, shadow=False)

    # Iconic Thermopolium Counter (counter slab top at y=1.10 so smaller jars stay below Felix's face!)
    cnt = grp('thermo_counter', (-2.62, 0.30, -3.32), parent=g)
    obj('c_body', g_rbox(2.25, 0.74, 0.72, r=0.02, seg=2), m_pom_r, (0, 0.37, 0), parent=cnt)
    obj('c_trim', g_rbox(2.30, 0.10, 0.76, r=0.015, seg=1), m_ochre, (0, 0.08, 0), parent=cnt)
    obj('c_top', g_rbox(2.38, 0.06, 0.84, r=0.015, seg=2), m_marb, (0, 0.77, 0), parent=cnt)  # top y = 0.30+0.80 = 1.10
    for jx_o in (-0.48, 0.0, 0.46):
        obj('rim', g_torus(0.14, 0.022, 16, 6), mat_stucco('#b35232', '#7d331c'), (jx_o, 0.805, 0.0), (P2, 0, 0), parent=cnt, shadow=False)
    if variant == 'sunny':
        PROP['jar_a'] = _make_amphora(g, 'ja', (-3.10, 1.10, -3.35), scale=0.42, col='#c45b35')
        PROP['jar_b'] = _make_amphora(g, 'jb', (-2.62, 1.10, -3.30), scale=0.44, col='#a84426')
        PROP['jar_c'] = _make_amphora(g, 'jc', (-2.16, 1.10, -3.35), scale=0.40, col='#d46d3d')
        # Dynamic ruby wine stream pouring from Felix toward Gaius's cup
        ws = grp('wine_stream', (-2.30, 1.38, -3.05), (0, 0, 0), g)
        m_wine = mat_car_paint('#780b18', rough=0.06, metallic=0.0, coat=1.0)
        obj('w_arc', g_tube([(0, 0.16, 0), (0.14, 0.12, 0.04), (0.24, -0.02, 0.06), (0.26, -0.22, 0.06)], 0.018, seg=8, r_end=0.014, cap_ends=True), m_wine, parent=ws, smooth=True, shadow=False)
        obj('w_spl', g_sphere(0.032, 8, 6), mat_emit('#d9384a', s=1.6), (0.26, -0.24, 0.06), parent=ws, shadow=False)
        PROP['wine_stream'] = ws
    else:
        for jx_w, sc_j, jcol in ((-3.10, 0.42, '#a85338'), (-2.62, 0.44, '#8f442d'), (-2.16, 0.40, '#b56340')):
            _make_amphora(g, f'sj_{jx_w}', (jx_w, 1.10, -3.32), scale=sc_j, col=jcol)

    # ---- PUBLIC STONE FOUNTAIN (NYMPHAEUM) + BRAZIER ON FAR LEFT SIDEWALK ----
    fnt = grp('fountain', (-4.85, 0.30, -2.65), parent=g)
    obj('fb_b', g_rbox(0.84, 0.52, 0.72, r=0.02, seg=2), m_curb, (0, 0.26, 0), parent=fnt)
    obj('fb_w', g_box(0.68, 0.06, 0.56), m_water, (0, 0.48, 0), parent=fnt, shadow=False)
    obj('fb_p', g_rbox(0.28, 0.96, 0.24, r=0.02, seg=2), m_curb, (0, 0.48, -0.32), parent=fnt)
    obj('fb_l', g_sphere(0.08, 10, 8), mat_chrome('#b8893c', rough=0.35, metallic=0.8), (0, 0.74, -0.19), parent=fnt, shadow=False)
    _make_brazier(g, 'st_brz1', (-1.55, 0.30, -3.55), energy=26.0, add_pt=(variant != 'sunny'))

    # ---- CENTRAL OPEN FORUM OVERLOOK (x = -1.25 .. +2.10, wide open view to Mt. Vesuvius!) ----
    # Low travertine balustrade across z = -4.38
    obj('bal_b', g_rbox(3.35, 0.14, 0.34, r=0.015, seg=2), m_curb, (0.42, 0.37, -4.38), parent=g)
    obj('bal_t', g_rbox(3.35, 0.12, 0.34, r=0.015, seg=2), m_marb, (0.42, 0.96, -4.38), parent=g)
    for kx in (-0.95, -0.45, 0.05, 0.55, 1.05, 1.55):
        obj('bal_p', g_cyl(0.048, 0.064, 0.50, 10), m_marb, (kx, 0.66, -4.38), parent=g, shadow=False)
    # Framing fluted Forum travertine pillars at left & right of overlook
    for px_c in (-1.28, 2.08):
        obj('fc_b', g_rbox(0.50, 0.32, 0.50, r=0.02, seg=2), m_curb, (px_c, 0.46, -4.32), parent=g)
        obj('fc_s', g_cyl(0.18, 0.21, 3.65, 14), m_marb, (px_c, 2.44, -4.32), parent=g, smooth=True)
        obj('fc_c', g_rbox(0.54, 0.24, 0.54, r=0.02, seg=2), m_curb, (px_c, 4.38, -4.32), parent=g)
    # Cantilevered wrought-iron arm + hero POMPEII · 79 AD plaque at (-0.40, 3.45, -4.10) — leaves x=+0.5..+2.0 open for Vesuvius!
    obj('p_arm', g_box(1.10, 0.08, 0.08), mat_painted_metal('#24272c'), (-0.75, 3.84, -4.14), parent=g, shadow=False)
    obj('p_chn1', g_cyl(0.014, 0.014, 0.22, 6), mat_painted_metal('#24272c'), (-0.92, 3.72, -4.10), parent=g, shadow=False)
    obj('p_chn2', g_cyl(0.014, 0.014, 0.22, 6), mat_painted_metal('#24272c'), (0.12, 3.72, -4.10), parent=g, shadow=False)
    _framed_board(g, 'pompeii_hero', 'sign_pompeii', 1.66, 0.52, (-0.40, 3.45, -4.10), frame_col='#4a2614', trim_col='#e8b84b', emit_s=0.45)

    if variant == 'sunny':
        PROP['pop_sign'] = _framed_board(g, 'pop_sign', 'sign_pop', 1.72, 0.58, (0.15, 3.05, -4.05), frame_col='#6e241b', trim_col='#f2c44d', emit_s=0.52)

    # ---- RIGHT BUILDING: PISTRINUM MODESTUS BAKERY (x = +2.15 .. +6.45, z = -4.35) ----
    bk = grp('bakery_ext', (0, 0, -4.35), parent=g)
    # Arched doorway opening at x = +2.85 (width 1.35, height 2.35)
    obj('b_dark', g_box(1.45, 2.40, 0.15), mat_concrete('#1f1510', '#120c08'), (2.85, 1.50, -0.45), parent=bk, shadow=False)
    obj('b_door_l', g_rbox(0.55, 2.55, 0.45, r=0.02, seg=2), m_red, (2.32, 1.58, 0.12), parent=bk)
    obj('b_door_r', g_rbox(2.75, 2.55, 0.45, r=0.02, seg=2), m_red, (4.92, 1.58, 0.12), parent=bk)
    obj('b_upper', g_rbox(4.20, 1.95, 0.50, r=0.02, seg=2), m_ochre, (4.20, 3.78, 0.14), parent=bk)
    obj('b_corn', g_rbox(4.45, 0.20, 0.72, r=0.02, seg=2), m_curb, (4.20, 4.82, 0.20), parent=bk)
    obj('b_roof', g_rbox(4.70, 0.22, 2.40, r=0.03, seg=2), m_tile, (4.20, 5.20, 0.45), (0.28, 0, 0), parent=bk)
    obj('b_arch', g_torus(0.68, 0.13, 16, 8, math.pi), m_curb, (2.88, 2.35, 0.34), parent=bk)
    make_awning(bk, w=2.30, depth=0.95, drop=0.45, loc=(4.45, 2.85, 0.72), col1='#a62c22', col2='#f4e6cb', stripes=9)
    _framed_board(bk, 'bk_sign', 'sign_bakery', 1.95, 0.64, (4.15, 3.56, 0.52), frame_col='#593218', trim_col='#e8b84b', emit_s=0.42)
    # Outdoor bread display counter + golden loaves + sacks beside bakery doorway
    obj('b_cnt', g_rbox(1.35, 0.85, 0.62, r=0.02, seg=2), m_wood, (4.45, 0.72, 0.82), parent=bk)
    for lx_o in (-0.36, 0.0, 0.36):
        _make_loaf(bk, f'ext_lf_{lx_o}', (4.45 + lx_o, 1.15, 0.82), r=0.14, h=0.075, share_prefix='ext_lf')
    _make_amphora(bk, 'bk_amp', (5.45, 0.30, 0.72), scale=0.72)

    # ---- MIDGROUND TOWNHOUSES, AQUEDUCT & MOUNT VESUVIUS ----
    for bx, bz, bw, bh, bc in (
        (-10.5, -14.0, 5.6, 5.2, '#d8b489'), (-5.0, -16.5, 4.8, 4.4, '#c47958'),
        (6.4, -15.8, 5.2, 5.0, '#dec094'), (11.8, -13.5, 5.0, 4.6, '#b8684a'),
    ):
        bgb = grp(f'bg_{bx}', (bx, 0, bz), (0, bx * 0.02, 0), g)
        obj('w', g_rbox(bw, bh, 3.6, r=0.04, seg=1), mat_stucco(bc), (0, bh * 0.5, 0), parent=bgb, shadow=False)
        obj('rf', g_cone(bw * 0.75, 1.85, 4), m_tile, (0, bh + 0.90, 0), (0, math.pi / 4, 0), parent=bgb, shadow=False)
        for wx_s in (-bw * 0.24, bw * 0.24):
            obj('wn', g_box(0.68, 0.86, 0.10), m_darkw, (wx_s, bh * 0.66, 1.81), parent=bgb, shadow=False)

    # Distant Roman aqueduct arches framing left & right valley at z = -26 (keep center x=-4..+7.5 open for Vesuvius!)
    for ax_s in (-12.0, -8.5, -5.0):
        obj('aq_p', g_rbox(0.95, 5.8, 1.1, r=0.02, seg=1), m_curb, (ax_s, 2.9, -26.0), parent=g, shadow=False)
        if ax_s < -5.5:
            obj('aq_a', g_torus(1.4, 0.34, 12, 6, math.pi), m_curb, (ax_s + 1.75, 4.6, -26.0), parent=g, shadow=False)
    obj('aq_topL', g_box(9.5, 0.75, 1.25), m_curb, (-9.0, 6.2, -26.0), parent=g, shadow=False)
    for ax_s in (8.5, 12.0, 15.5):
        obj('aq_p', g_rbox(0.95, 5.8, 1.1, r=0.02, seg=1), m_curb, (ax_s, 2.9, -26.0), parent=g, shadow=False)
        if ax_s < 15.0:
            obj('aq_a', g_torus(1.4, 0.34, 12, 6, math.pi), m_curb, (ax_s + 1.75, 4.6, -26.0), parent=g, shadow=False)
    obj('aq_topR', g_box(9.5, 0.75, 1.25), m_curb, (12.5, 6.2, -26.0), parent=g, shadow=False)

    # Cypresses & Mediterranean Stone Pines flanking vista (keep center clear for Vesuvius)
    for tx, tz, sc in ((-3.8, -9.2, 0.95), (-6.8, -11.0, 1.10), (4.2, -9.6, 1.0), (8.2, -11.5, 1.08)):
        _make_cypress(g, f'cyp_{tx}', (tx, 0.0, tz), h=5.0, scale=sc, seed=int(abs(tx * 5)))
    for tx, tz, sc in ((-5.2, -13.0, 0.95), (6.0, -13.5, 0.90)):
        _make_stone_pine(g, f'pin_{tx}', (tx, 0.0, tz), h=5.2, scale=sc, seed=int(abs(tx * 7)))

    # Towering Mount Vesuvius clearly silhouetted in the valley sky at (2.8, 0, -56)
    _make_vesuvius(g, set_name, loc=(2.8, 0.0, -56.0), base_r=21.0, height=17.5,
                   green=(variant == 'sunny'), crater_glow=(variant != 'sunny'))

    # Wing Foreground Parallax (placed outside e3_car x=-6..+6 sweep at z=4.6!)
    make_crate(g, -4.45, 2.05, y=0.0, w=0.68, h=0.52, d=0.52, ry=0.35)
    _make_amphora(g, 'fg_a1', (-4.40, 0.52, 2.05), scale=0.82)
    make_planter(g, 4.45, 1.95, y=0.0, w=0.85, h=0.48, seed=14)
    _make_cypress(g, 'fg_cyp', (4.45, 0.44, 1.95), h=3.2, scale=0.65, seed=9)

    # Variant-specific animated props & FX
    if variant == 'sunny':
        for i, (cx, cy, cz, cs) in enumerate((
            (-11.0, 11.5, -36.0, 2.6), (1.5, 13.5, -42.0, 3.0), (14.0, 10.8, -34.0, 2.4), (-4.0, 9.8, -30.0, 1.8)
        )):
            cl = make_cloud(g, (cx, cy, cz), scale=cs, seed=20 + i)
            ANIM['street_clouds'].append((cl, cx, cy, cz, 0.015 + i * 0.004))
        for i, (bx, by, bz, sc) in enumerate(((-2.2, 6.2, -11.0, 0.9), (1.8, 7.0, -13.5, 0.8), (0.2, 5.8, -15.0, 0.75))):
            ANIM['street_birds'].append(_make_bird(g, f'sb_{i}', (bx, by, bz), scale=sc))
        m_st = mat_cloud('#ffffff', '#dbe8f5', emit_s=0.18)
        for i in range(6):
            ANIM['street_steam'].append(obj(f'sst_{i}', g_blob(0.75, 10, 8, seed=i + 4, amp=0.22), m_st, (2.8, 17.5, -56.0), parent=g, smooth=True, shadow=False))
        m_drop = mat_car_paint('#56ccf2', rough=0.08, coat=1.0)
        for i in range(6):
            ANIM['street_fountain_drops'].append(obj(f'fdr_{i}', g_sphere(0.025, 6, 4), m_drop, (-4.85, 0.92, -2.65), parent=g, shadow=False))

    elif variant == 'ash':
        # Giant 3D Plinian ash plume column anchored at Vesuvius crater
        pl = grp('ash_plume', (2.8, 16.5, -56.0), parent=g)
        m_pdk = mat_concrete('#29262a', '#171518', scale=0.45, bump=0.42)
        m_pmd = mat_concrete('#474044', '#2c282b', scale=0.55, bump=0.38)
        m_pem = mat_emit('#ff5e18', s=3.4)
        for i, (lx, ly, lz, lr, sx_p, sy_p, sz_p) in enumerate((
            (0.0, 2.0, 0.0, 3.8, 0.9, 1.35, 0.9),
            (0.0, 6.5, 0.2, 5.2, 1.05, 1.25, 1.0),
            (-2.6, 10.5, 1.0, 6.2, 1.25, 0.85, 1.1),
            (2.8, 11.2, -0.5, 6.4, 1.28, 0.88, 1.1),
            (0.0, 14.5, 0.5, 7.6, 1.45, 0.80, 1.25),
            (-4.2, 16.0, 1.2, 6.8, 1.35, 0.72, 1.1),
            (4.5, 16.2, 0.8, 6.9, 1.38, 0.74, 1.15),
        )):
            obj(f'pl_{i}', g_blob(lr, 12, 8, seed=i + 30, amp=0.20, sx=sx_p, sy=sy_p, sz=sz_p),
                m_pdk if i % 2 == 0 else m_pmd, (lx, ly, lz), parent=pl, smooth=True, shadow=False)
        ANIM['ash_plume_glow'] = obj('pl_core', g_blob(3.4, 10, 8, seed=99, amp=0.22), m_pem, (0, 2.2, 1.4), parent=pl, smooth=True, shadow=False)
        ANIM['ash_plume'] = pl

        m_ash = mat_concrete('#6e6d70', '#4f4e52', scale=2.6, bump=0.52, rough_min=0.88, rough_max=0.98)
        al = grp('ash_layer', (0, 0.05, -0.8), parent=g)
        obj('al_slab', g_bevel_box(24.0, 0.42, 9.0, r=0.04, seg=2), m_ash, (0, -0.19, 0), parent=al, shadow=False)
        ANIM['ash_layer'] = al

        ap = grp('ash_post', (1.65, 0, -1.40), parent=g)
        obj('stk', g_rbox(0.11, 1.85, 0.11, r=0.015, seg=1), m_wood, (0, 0.925, 0), parent=ap)
        obj('tip', g_cone(0.09, 0.18, 6), m_darkw, (0, 1.92, 0), parent=ap, shadow=False)
        _framed_board(ap, 'ash_board', 'sign_ash_measure', 1.12, 0.76, (0, 1.38, 0.08), frame_col='#3d2412', trim_col='#e8c04a', emit_s=0.58)
        PROP['ash_post'] = ap

        PROP['qmark'] = _make_question_mark(g, 'ash_qmark', (0, 2.38, -2.15))
        ANIM['ash_flash_pt'] = _pt_light(g, 'erupt_flash', (1.0, 12.0, -28.0), energy=10.0, col=(1.0, 0.58, 0.25), radius=4.0, shadow=False, kind='lamp')

        m_flk1 = mat_concrete('#7a787c', '#59575b', scale=4.0, bump=0.3)
        m_flk2 = mat_concrete('#969396', '#706d70', scale=4.0, bump=0.3)
        for i in range(36):
            ANIM['ash_flakes'].append(obj(f'afl_{i}', g_blob(0.036, 8, 6, seed=i + 1, amp=0.25), m_flk1 if i % 2 == 0 else m_flk2, (0, 2.5, -1.5), parent=g, shadow=False))

    else:  # 'dawn'
        pl = grp('dawn_plume', (2.8, 15.5, -56.0), parent=g)
        m_pdk = mat_concrete('#362c2e', '#1c1618', scale=0.5, bump=0.40)
        for i, (lx, ly, lz, lr, sy_p) in enumerate((
            (0, 2.5, 0, 4.2, 1.2), (-2.5, 7.5, 0.5, 5.4, 0.95), (2.8, 8.2, -0.4, 5.2, 1.0), (0, 12.0, 0, 6.8, 0.85)
        )):
            obj(f'dpl_{i}', g_blob(lr, 10, 8, seed=i + 50, amp=0.20, sx=1.25, sy=sy_p, sz=1.1), m_pdk, (lx, ly, lz), parent=pl, smooth=True, shadow=False)
        ANIM['dawn_plume'] = pl

        m_ash = mat_concrete('#686366', '#4a4648', scale=2.6, bump=0.48)
        al = grp('dawn_ash_layer', (0, 0.22, -0.8), parent=g)
        obj('dl_slab', g_bevel_box(26.0, 0.42, 9.5, r=0.04, seg=2), m_ash, (0, -0.19, 0), parent=al, shadow=False)
        ANIM['dawn_layer'] = al

        # Dramatic 3D churning fiery pyroclastic surge wall PROP['pcloud']
        pc = grp('pcloud', (0, 6, -45), parent=g)
        m_cdrk = mat_concrete('#3a2e2c', '#201817', scale=0.5, bump=0.45)
        m_cbrm = mat_concrete('#594036', '#38251e', scale=0.6, bump=0.40)
        for i, (lx, ly, lz, rad, sx_c, sy_c, sz_c) in enumerate((
            (0.0, 0.5, 0.0, 3.2, 1.35, 0.95, 1.15),
            (-2.8, 0.2, 0.5, 2.8, 1.25, 0.88, 1.10),
            (2.9, 0.3, 0.4, 2.9, 1.25, 0.90, 1.12),
            (-1.6, 2.3, -0.3, 2.5, 1.20, 0.95, 1.05),
            (1.7, 2.4, -0.2, 2.6, 1.22, 0.95, 1.05),
            (0.0, 3.2, -0.6, 2.7, 1.30, 0.92, 1.05),
            (-4.6, -0.3, 0.8, 2.2, 1.15, 0.85, 1.00),
            (4.7, -0.2, 0.7, 2.2, 1.15, 0.85, 1.00),
            (0.0, -0.8, 1.1, 2.4, 1.45, 0.70, 1.05),
        )):
            obj(f'pcl_{i}', g_blob(rad, 12, 8, seed=i + 70, amp=0.22, sx=sx_c, sy=sy_c, sz=sz_c),
                m_cdrk if i % 2 == 0 else m_cbrm, (lx, ly, lz), parent=pc, smooth=True, shadow=False)
        for i, (lx, ly, lz, rad) in enumerate(((-1.8, 0.6, 1.95, 1.35), (1.9, 0.7, 1.85, 1.25), (0.0, 1.6, 2.05, 1.45))):
            m_em = mat_emit('#ff5e18', s=4.8, unique=True)
            obj(f'pcm_{i}', g_blob(rad, 10, 8, seed=i + 88, amp=0.24), m_em, (lx, ly, lz), parent=pc, smooth=True, shadow=False)
            ANIM['dawn_pcloud_glow'].append(m_em)
        PROP['pcloud'] = pc

        # Open-top retro red convertible comparison roadster for e3_car ("faster than a car.")
        # Removing roof/headliner/side-glass leaves driver Felix cleanly visible from chest to head!
        car_g, wheels = make_car(g, body='#c82824', roof='#f2e5cb', loc=(0, 0, 0.25), ry=math.pi * 0.5, style='retro', plate='79-AD')
        for ch in list(car_g.children):
            nm = ch.name.lower()
            if any(nm.startswith(pref) for pref in ('roof', 'headliner', 'sw_front', 'sw_rear', 'pillar_b', 'pillar_c', 'rw_', 'drip_r', 'int_mir', 'vent_bar')):
                ch.hide_render = True
        PROP['car'] = car_g
        ANIM['dawn_wheels'] = wheels

        # Swirling hot embers in dawn air
        m_em2 = mat_emit('#ff6e24', s=5.0)
        for i in range(18):
            ANIM['dawn_embers'].append(obj(f'de_{i}', g_octa(0.024), m_em2, (0, 1.8, -1.0), parent=g, shadow=False))


# ==============================================================================
# SET 4: MODESTUS' BAKERY INTERIOR (SET_X = 300, BOUNDS: x[-3.7,3.7] y[0.35,3.25] z[-3,3.3])
# ==============================================================================
def build_bakery():
    sx = 300.0
    g = grp('SET_bakery', (sx, 0, 0), parent=ROOT)
    SETS['bakery'] = g
    SET_X['bakery'] = sx
    SET_LOOK['bakery'] = {
        'preset': 'moody_interior',
        'sun_energy': 0.45, 'fill_energy': 30.0, 'fill_color': (0.95, 0.80, 0.62),
        'rim_energy': 75.0, 'rim_color': (1.0, 0.68, 0.36), 'exposure': 0.24,
        'practical_scale': 1.55, 'glare_threshold': 1.10, 'glare_mix': -0.22,
        **_WHITE_CARD,
    }

    m_wall = mat_stucco('#d4b48a', '#9e7d57', scale=2.6, bump=0.32)
    m_flr  = mat_concrete('#5c5247', '#3b342d', scale=2.2, bump=0.40)
    m_brk  = mat_brick_wall('#9e4028', '#752b18', mortar='#cbbba2', rough_min=0.68, rough_max=0.86)
    m_stone = mat_concrete('#736e66', '#524e47', scale=2.8, bump=0.45)
    m_wood  = mat_wood('#6b3f20', '#3d210f', rough_min=0.52, rough_max=0.72)
    m_sack  = mat_fabric('#d4c29a', '#ab956c', scale=22.0)

    # 8.4 x 7.4 x 3.7 room keeps BOUNDS.bakery strictly inside walls & ceiling!
    room(g, w=8.4, d=7.4, h=3.7, wallmat=m_wall, floormat=m_flr, ceilcol='#38261a', ink_trim='#59341a', wainscot=True)
    # Dark interior overhead timber beams (y=3.52 -> above BOUNDS y_max=3.25)
    for bz_b in (-2.4, -0.6, 1.2):
        obj('beam', g_rbox(8.3, 0.18, 0.22, r=0.015, seg=1), m_wood, (0, 3.55, bz_b), parent=g, shadow=False)

    # ---- CENTERPIECE ROMAN BRICK DOME OVEN (at x=0, z=-2.95, mouth facing +Z at z=-2.20, y=0.92..1.52) ----
    ov = grp('dome_oven', (0, 0, -2.95), parent=g)
    obj('ov_base', g_rbox(2.25, 0.90, 1.65, r=0.03, seg=2), m_brk, (0, 0.45, 0), parent=ov)
    obj('ov_hrth', g_rbox(2.38, 0.08, 1.82, r=0.02, seg=2), m_stone, (0, 0.92, 0.10), parent=ov)
    # Vaulted dome walls surrounding glowing firebox
    obj('ov_dome', g_blob(1.05, 16, 12, seed=5, amp=0.04, sx=1.05, sy=0.95, sz=0.92), m_brk, (0, 1.18, -0.05), parent=ov, smooth=True)
    obj('ov_chim', g_rbox(0.62, 1.65, 0.56, r=0.02, seg=2), m_brk, (0, 2.55, -0.15), parent=ov)
    # Recessed dark firebox mouth + brick arch ring
    obj('ov_dark', g_rbox(0.86, 0.54, 0.62, r=0.02, seg=1), mat_concrete('#140d0a', '#090604'), (0, 1.20, 0.55), parent=ov, shadow=False)
    obj('ov_arch', g_torus(0.46, 0.09, 16, 8, math.pi), m_brk, (0, 1.22, 0.80), parent=ov)
    # Glowing inner coals & 3D dancing fire flames inside mouth
    m_coal = mat_emit('#ff4d0a', s=5.0)
    obj('coals', g_blob(0.32, 10, 6, seed=7, amp=0.18, sx=1.1, sy=0.25, sz=0.7), m_coal, (0, 0.97, 0.52), parent=ov, shadow=False)
    for k in range(5):
        m_fl = mat_emit('#ffae24' if k % 2 == 0 else '#ff5b14', s=6.5)
        fl = obj(f'ofl_{k}', g_cone(0.055, 0.24, 7), m_fl, ((k - 2) * 0.11, 1.10, 0.50 + (k % 2) * 0.06), parent=ov, shadow=False)
        ANIM['bakery_flames'].append((fl, (k - 2) * 0.11, 1.10, 0.50 + (k % 2) * 0.06, k * 1.3))
    ANIM['bakery_oven_pt'] = _pt_light(g, 'oven_pt', (0.0, 1.28, -2.05), energy=85.0, col=(1.0, 0.62, 0.22), radius=0.28, shadow=False, kind='lamp')

    # Fresh loaves baking inside the mouth & stacked on hearth lip
    for lx_l, lz_l in ((-0.26, -2.35), (0.24, -2.38), (-0.72, -2.18), (0.72, -2.18)):
        _make_loaf(g, f'ov_lf_{lx_l}', (lx_l, 0.96, lz_l), r=0.13, h=0.068, share_prefix='bk_lf')

    # Animated Baker's Peel + Loaf Prop (origin at blade center; h4_bread slides z=-2.55 -> -1.45 at y=1.02)
    peel = grp('peel', (0.05, 1.02, -2.0), parent=g)
    obj('p_bld', g_rbox(0.34, 0.022, 0.38, r=0.008, seg=1), m_wood, (0, 0, 0), parent=peel)
    obj('p_hdl', g_cyl(0.020, 0.022, 1.25, 8), m_wood, (0, 0.005, 0.78), (P2, 0, 0), parent=peel)
    _make_loaf(peel, 'peel_loaf', (0, 0.012, 0.0), r=0.135, h=0.072)
    PROP['peel'] = peel

    # ---- LEFT SIDE: ROMAN HOURGLASS GRAIN MILLSTONES (MOLAE), FLOUR SACKS & DOUGH TABLE ----
    for mx_m, mz_m in ((-2.75, -2.15), (-2.75, -0.85)):
        ml = grp(f'mola_{mz_m}', (mx_m, 0, mz_m), parent=g)
        obj('m_base', g_cyl(0.46, 0.50, 0.42, 14), m_brk, (0, 0.21, 0), parent=ml)
        obj('m_con', g_cone(0.38, 0.58, 14), m_stone, (0, 0.71, 0), parent=ml)
        obj('m_top', g_cyl(0.44, 0.24, 0.52, 14), m_stone, (0, 1.06, 0), parent=ml)
        obj('m_bar', g_cyl(0.032, 0.032, 1.35, 8), m_wood, (0, 1.05, 0), (0, 0.4, P2), parent=ml)
    for sk_i, (sx_k, sz_k, sy_k) in enumerate(((-3.45, -2.95, 0.26), (-3.05, -3.15, 0.26), (-3.25, -3.05, 0.66))):
        obj(f'sack_{sk_i}', g_blob(0.28, 10, 8, seed=sk_i + 10, amp=0.16, sx=0.95, sy=1.18, sz=0.85), m_sack, (sx_k, sy_k, sz_k), parent=g, smooth=True)
    # Dough counter & flour bowl on left wall
    obj('d_tbl', g_rbox(1.55, 0.84, 0.72, r=0.02, seg=2), m_wood, (-2.80, 0.42, -3.10), parent=g)
    _make_loaf(g, 'd_lf1', (-2.95, 0.85, -3.05), r=0.13, h=0.068, share_prefix='bk_lf')
    _make_loaf(g, 'd_lf2', (-2.55, 0.85, -3.12), r=0.13, h=0.068, share_prefix='bk_lf')

    # ---- BACK & RIGHT WALL: SIGNS, BREAD RACK, SHUTTERS & ASH-SEEPING DOORWAY (x=+4.14, z=-1.55) ----
    _framed_board(g, 'bk_int_sign', 'sign_bakery', 1.85, 0.60, (-2.15, 2.38, -3.60), frame_col='#4f2c15', trim_col='#e8b84b', emit_s=0.45)
    shelf(g, 2.25, -3.28, ry=-0.12, rows=4, w=1.45, h=2.15)
    for rx_l in (1.85, 2.25, 2.65):
        _make_loaf(g, f'r_lf_{rx_l}', (rx_l, 1.14, -3.15), r=0.13, h=0.068, share_prefix='bk_lf')
    _make_amphora(g, 'bk_in_a1', (3.45, 0, -2.95), scale=0.75)

    # Barred heavy timber door on right wall (characters look toward +X in d2_hid!)
    dr = grp('bk_door', (4.12, 0, -1.55), (0, -P2, 0), g)
    obj('d_frm', g_rbox(1.48, 2.38, 0.16, r=0.02, seg=2), m_stone, (0, 1.19, 0), parent=dr)
    obj('d_pnl', g_rbox(1.18, 2.15, 0.08, r=0.015, seg=1), m_wood, (0, 1.10, -0.02), parent=dr)
    obj('d_bar', g_rbox(1.32, 0.10, 0.10, r=0.01, seg=1), mat_wood('#3d2210'), (0, 1.18, 0.06), parent=dr)
    # Eerie crack glow along door frame + 18 3D drifting grey ash puffs entering crack during d2_hid/d3_waitout
    obj('d_crk', g_box(1.22, 0.035, 0.02), mat_emit('#d69468', s=2.2), (0, 2.18, 0.05), parent=dr, shadow=False)
    ANIM['bakery_door_pt'] = _pt_light(g, 'door_pt', (3.70, 1.55, -1.55), energy=6.0, col=(0.82, 0.66, 0.56), radius=0.35, shadow=False, kind='lamp')
    m_dash = mat_concrete('#7a787c', '#5e5c60', scale=3.0)
    for i in range(18):
        ANIM['bakery_door_ash'].append(obj(f'da_{i}', g_blob(0.032, 6, 4, seed=i + 4, amp=0.22), m_dash, (3.85, 1.2, -1.55), parent=g, shadow=False))

    # Hanging oil lamps (sway smoothly every frame!)
    for lx_o in (-1.65, 1.65):
        ANIM['bakery_lamps'].append(_make_hanging_lantern(g, f'bl_{lx_o}', (lx_o, 3.45, -1.25), chain_len=0.55, energy=36.0, add_pt=True))


# ==============================================================================
# SET 5: VESUVIUS HILLSIDE VINEYARD (SET_X = 400, morning_crisp)
# ==============================================================================
def build_vineyard():
    sx = 400.0
    g = grp('SET_vineyard', (sx, 0, 0), parent=ROOT)
    SETS['vineyard'] = g
    SET_X['vineyard'] = sx
    SET_LOOK['vineyard'] = {
        'preset': 'morning_crisp',
        'sky_stops': [(0.00, '#96dcf8'), (0.32, '#42a8e6'), (0.72, '#1d71c7'), (1.00, '#0f4799')],
        'gradient_mix': 0.78, 'sun_energy': 5.0, 'sun_elev': 34.0, 'sun_azim': -40.0,
        'exposure': 0.18, 'fill_energy': 82.0, 'glare_threshold': 1.30, 'glare_mix': -0.70,
        **_WHITE_CARD,
    }

    m_earth = mat_concrete('#6e4e32', '#4c3420', scale=2.0, bump=0.44, rough_min=0.78, rough_max=0.94)
    m_grass = mat_foliage('#4e8c36', '#376b25', '#76b34d', scale=3.2)
    m_stone = mat_concrete('#b5a78c', '#857862', scale=2.2, bump=0.38)
    m_wood  = mat_wood('#6e4323', '#422510', rough_min=0.58, rough_max=0.78)
    m_leaf  = mat_foliage('#35782c', '#4c993b', '#76c252', scale=4.2)
    m_grp_p = mat_car_paint('#692382', rough=0.22, metallic=0.0, coat=0.75)
    m_grp_g = mat_car_paint('#7bbf32', rough=0.24, metallic=0.0, coat=0.70)

    # Terraced hillside soil + grassy turf patches + stone retaining terrace walls
    obj('soil', g_bevel_box(42.0, 0.30, 32.0, r=0.04, seg=2), m_earth, (0, -0.15, -4.0), parent=g)
    obj('grass_fg', g_bevel_box(38.0, 0.08, 12.0, r=0.02, seg=1), m_grass, (0, -0.02, 2.2), parent=g, shadow=False)
    obj('valley_far', g_plane(160.0, 110.0), m_grass, (0, -0.35, -60.0), (-P2, 0, 0), parent=g, shadow=False)
    obj('t_wall1', g_rbox(26.0, 0.65, 0.42, r=0.02, seg=2), m_stone, (0, 0.32, -4.9), parent=g)
    obj('t_wall2', g_rbox(30.0, 0.90, 0.45, r=0.02, seg=2), m_stone, (0, 0.45, -8.8), parent=g)

    # 4 Lush Roman Vineyard Trellis Rows (leaving hero stage x=-2.6..+2.2 completely open in rows z=-1.2,-3.4!)
    for row_i, rz in enumerate((-1.2, -3.4, -5.8, -8.0)):
        for seg_x in (-5.2, -3.0, -1.1, 2.1, 4.3, 6.4):
            if rz >= -3.6 and -2.6 <= seg_x <= 2.0:
                continue
            p_x = seg_x
            obj(f'vp_{row_i}_{p_x}', g_cyl(0.052, 0.064, 1.85, 8), m_wood, (p_x, 0.92, rz), parent=g)
            obj(f'vr_{row_i}_{p_x}', g_cyl(0.028, 0.028, 1.85, 6), m_wood, (p_x + 0.90, 1.78, rz), (0, 0, P2), parent=g, shadow=False)
            obj(f'vl_{row_i}_{p_x}', g_blob(0.38, 10, 8, seed=row_i * 11 + int(abs(p_x)), amp=0.22, sx=2.1, sy=0.45, sz=0.68),
                m_leaf, (p_x + 0.90, 1.84, rz), parent=g, smooth=True, shadow=False)
            cg = grp(f'grp_{row_i}_{p_x}', (p_x + 0.88, 1.56, rz + 0.14), (0, 0, 0), g)
            gm = m_grp_p if (row_i + int(abs(p_x))) % 2 == 0 else m_grp_g
            for gx, gy in ((-0.05, 0.0), (0.05, 0.0), (0.0, -0.06), (-0.03, -0.11), (0.03, -0.11)):
                obj('gb', g_sphere(0.036, 7, 5), gm, (gx, gy, 0), parent=cg, shadow=False)
            ANIM['vine_grapes'].append((cg, cg.location.copy(), row_i * 0.9 + p_x * 0.4))

    # Add foreground-right grape cluster arbor post at (2.15, 0, -1.2) safely framing right edge!
    obj('hero_vp', g_cyl(0.055, 0.065, 1.85, 8), m_wood, (1.95, 0.92, -1.65), parent=g)
    obj('hero_vr', g_cyl(0.03, 0.03, 1.20, 6), m_wood, (2.45, 1.78, -1.65), (0, 0, P2), parent=g, shadow=False)
    obj('hero_vl', g_blob(0.35, 10, 8, seed=71, amp=0.20, sx=1.8, sy=0.42, sz=0.62), m_leaf, (2.45, 1.84, -1.65), parent=g, smooth=True, shadow=False)

    # Harvest baskets, oak wine barrels & VINUM VESUVINUM sign at (-1.55, 0, -3.15)
    for bx_v, bz_v in ((-2.45, -2.35), (-3.05, -2.60), (2.75, -2.25)):
        obj(f'brl_{bx_v}', g_cyl(0.24, 0.22, 0.64, 14), m_wood, (bx_v, 0.32, bz_v), parent=g)
    make_crate(g, -1.55, -2.55, y=0.0, w=0.58, h=0.40, d=0.45, ry=0.28)
    _make_amphora(g, 'vn_a', (-2.10, 0, -2.85), scale=0.75)
    sg_v = grp('vine_sign_g', (-1.55, 0, -3.15), (0, 0.25, 0), g)
    obj('sp1', g_cyl(0.055, 0.062, 1.75, 8), m_wood, (-0.52, 0.87, -0.04), parent=sg_v)
    obj('sp2', g_cyl(0.055, 0.062, 1.75, 8), m_wood, (0.52, 0.87, -0.04), parent=sg_v)
    _framed_board(sg_v, 'vn_sign', 'sign_vineyard', 1.48, 0.62, (0, 1.48, 0.04), frame_col='#4a2a12', trim_col='#a5c94f', emit_s=0.38)

    # Rustic Roman villa portico far left + Cypresses & Pines
    vl = grp('villa', (-6.8, 0, -6.5), (0, 0.35, 0), g)
    obj('vw', g_rbox(3.8, 2.9, 3.2, r=0.04, seg=1), mat_stucco('#e0c294'), (0, 1.45, 0), parent=vl)
    obj('vrf', g_cone(2.9, 1.3, 4), mat_brick_wall('#9c3b25', '#782818'), (0, 3.55, 0), (0, math.pi / 4, 0), parent=vl)
    for tx, tz, sc in ((-3.8, -6.4, 0.95), (3.8, -6.2, 1.0), (6.5, -8.5, 1.15), (-7.2, -9.0, 1.1)):
        _make_cypress(g, f'vcyp_{tx}', (tx, 0, tz), h=4.8, scale=sc, seed=int(abs(tx * 3)))
    _make_stone_pine(g, 'vpin', (4.8, 0, -9.8), h=5.5, scale=1.0, seed=17)

    # Iconic Green Mount Vesuvius rising clearly behind the vineyard
    _make_vesuvius(g, 'vine_vesuv', loc=(1.5, 0.0, -44.0), base_r=22.0, height=18.5, green=True, crater_glow=False)

    # Rocky volcanic steam vent fissure behind Rufus (at x=1.55, z=-4.35) + rising 3D white steam puffs!
    fiss = grp('fissure', (1.55, 0.0, -4.35), parent=g)
    m_rock = mat_concrete('#594c44', '#3b322c', scale=2.5, bump=0.52)
    for k, (rx_o, rz_o, rr, sy_r) in enumerate(((-0.28, 0.1, 0.32, 0.65), (0.28, -0.05, 0.35, 0.72), (0.0, -0.22, 0.30, 0.58))):
        obj(f'rk_{k}', g_blob(rr, 10, 8, seed=k + 40, amp=0.22, sx=1.1, sy=sy_r, sz=0.95), m_rock, (rx_o, rr * 0.4, rz_o), parent=fiss, smooth=True)
    m_vstm = mat_cloud('#ffffff', '#d8e6f5', emit_s=0.22)
    for i in range(12):
        ANIM['vine_steam'].append(obj(f'vs_{i}', g_blob(0.16, 10, 8, seed=i + 15, amp=0.22), m_vstm, (1.55, 0.35, -4.35), parent=g, smooth=True, shadow=False))

    # Wing parallax vine posts + sky birds & clouds
    obj('fg_vpL', g_cyl(0.08, 0.09, 2.3, 8), m_wood, (-3.9, 1.15, 2.0), parent=g)
    obj('fg_vpR', g_cyl(0.08, 0.09, 2.3, 8), m_wood, (3.6, 1.15, 1.9), parent=g)
    for i, (cx, cy, cz, cs) in enumerate(((-9.5, 11.2, -32.0, 2.4), (3.5, 12.8, -36.0, 2.8), (11.0, 10.5, -28.0, 2.1))):
        cl = make_cloud(g, (cx, cy, cz), scale=cs, seed=40 + i)
        ANIM['vine_clouds'].append((cl, cx, cy, cz, 0.015 + i * 0.004))
    for i, (bx, by, bz, sc) in enumerate(((-1.8, 5.2, -8.5, 0.85), (2.4, 5.8, -10.5, 0.78))):
        ANIM['vine_birds'].append(_make_bird(g, f'vb_{i}', (bx, by, bz), scale=sc))


# ==============================================================================
# SET 6: 1748 BOURBON EXCAVATION DIG (SET_X = 500, golden_hour)
# ==============================================================================
def build_dig():
    sx = 500.0
    g = grp('SET_dig', (sx, 0, 0), parent=ROOT)
    SETS['dig'] = g
    SET_X['dig'] = sx
    SET_LOOK['dig'] = {
        'preset': 'golden_hour',
        'exposure': 0.14, 'sun_energy': 5.8, 'fill_energy': 58.0, 'rim_energy': 66.0,
        'glare_threshold': 1.06, 'glare_mix': -0.22, 'glare_size': 8,
        **_WHITE_CARD,
    }

    m_dirt  = mat_concrete('#736352', '#524538', scale=2.2, bump=0.46, rough_min=0.80, rough_max=0.95)
    m_tuff  = mat_concrete('#5c5550', '#3d3834', scale=1.5, bump=0.52, rough_min=0.82, rough_max=0.96)
    m_brk   = mat_brick_wall('#8f3f2a', '#632819', mortar='#b5a38d', rough_min=0.72, rough_max=0.88)
    m_wood  = mat_wood('#6b4425', '#3d2410', rough_min=0.58, rough_max=0.78)
    m_iron  = mat_painted_metal('#2d3138', rough=0.42, metallic=0.76)

    # Excavation dirt floor + distant volcanic valley
    obj('d_flr', g_bevel_box(34.0, 0.28, 22.0, r=0.04, seg=2), m_dirt, (0, -0.14, -2.0), parent=g)
    obj('d_far', g_plane(160.0, 110.0), m_tuff, (0, -0.35, -62.0), (-P2, 0, 0), parent=g, shadow=False)

    # Towering volcanic ash & tuff excavation cliffs (left, right, and rear ruins embankment)
    for cx_c, cz_c, sx_c, sy_c, sz_c, rad in (
        (-5.2, -3.5, 1.35, 1.65, 2.2, 2.2), (-4.6, -7.2, 1.5, 1.9, 2.0, 2.4),
        ( 4.9, -3.8, 1.35, 1.60, 2.1, 2.2), ( 4.4, -7.5, 1.5, 1.85, 2.0, 2.4),
        (-1.8, -8.4, 2.2, 1.80, 1.4, 2.4), ( 2.0, -8.6, 2.3, 1.90, 1.4, 2.5),
    ):
        obj('cliff', g_blob(rad, 12, 8, seed=int(abs(cx_c * 7 + cz_c)), amp=0.22, sx=sx_c, sy=sy_c, sz=sz_c),
            m_tuff, (cx_c, rad * sy_c * 0.58, cz_c), parent=g, smooth=True)

    # Half-buried ancient Pompeian archway wall on left rear (beside breakable brick partition)
    obj('ruin_w', g_rbox(2.4, 2.4, 0.45, r=0.03, seg=2), m_brk, (-2.85, 1.20, -2.95), parent=g)

    # ---- BREAKABLE MASONRY WALL AT (-1.40, 0, -2.65) FOR "diggers broke in" (f2_broke) ----
    # Frame rim stays planted; 14 individual tuff/brick stones fly apart with wall_break (0..1)!
    obj('wf_l', g_rbox(0.24, 2.15, 0.42, r=0.02, seg=2), m_brk, (-2.05, 1.07, -2.65), parent=g)
    obj('wf_r', g_rbox(0.24, 2.15, 0.42, r=0.02, seg=2), m_brk, (-0.75, 1.07, -2.65), parent=g)
    obj('wf_t', g_rbox(1.56, 0.28, 0.44, r=0.02, seg=2), m_brk, (-1.40, 2.22, -2.65), parent=g)
    for r_i in range(4):
        for c_i in range(3 if r_i % 2 == 0 else 4):
            w_b = 0.36 if r_i % 2 == 0 else 0.27
            bx_0 = -1.40 + (c_i - (1.0 if r_i % 2 == 0 else 1.5)) * (w_b + 0.03)
            by_0 = 0.26 + r_i * 0.46
            bz_0 = -2.65
            bo = obj(f'wbr_{r_i}_{c_i}', g_rbox(w_b, 0.41, 0.34, r=0.025, seg=2), m_brk if (r_i + c_i) % 2 == 0 else m_tuff, (bx_0, by_0, bz_0), parent=g)
            ANIM['dig_wall_bricks'].append(bo)
            ANIM['dig_wall_orig'].append((bx_0, by_0, bz_0, r_i * 4 + c_i))

    # ---- UNEARTHED ROMAN BAKERY OVEN AT (0.80, 0, -3.00) WITH 81 CARBONISED LOAVES! ----
    dov = grp('dig_oven', (0.80, 0.0, -3.00), parent=g)
    obj('do_bs', g_rbox(2.15, 0.88, 1.55, r=0.03, seg=2), m_brk, (0, 0.44, 0), parent=dov)
    obj('do_hr', g_rbox(2.34, 0.08, 1.92, r=0.02, seg=2), m_tuff, (0, 0.90, 0.22), parent=dov)
    obj('do_dm', g_blob(0.92, 16, 12, seed=9, amp=0.04, sx=1.02, sy=0.78, sz=0.88), m_brk, (0, 1.16, -0.08), parent=dov, smooth=True)
    obj('do_dk', g_rbox(0.88, 0.48, 0.56, r=0.02, seg=1), mat_concrete('#141110', '#0a0807'), (0, 1.16, 0.54), parent=dov, shadow=False)
    obj('do_ar', g_torus(0.46, 0.08, 16, 8, math.pi), m_brk, (0, 1.18, 0.78), parent=dov)

    # Exact 81 mini carbonised scored loaves visibly tiered on slanted stone tray spilling out of oven mouth!
    idx_81 = 0
    for row in range(5):
        for col in range(9):
            lx_8 = -0.36 + col * 0.090
            lz_8 = 0.36 + row * 0.115
            ly_8 = 0.945 + (4 - row) * 0.020
            _make_loaf(dov, f'c81_{idx_81}', (lx_8, ly_8, lz_8), r=0.048, h=0.032, charred=True, share_prefix='c81', shadow=False)
            idx_81 += 1
    for row in range(4):
        for col in range(9):
            lx_8 = -0.36 + col * 0.090
            lz_8 = 0.40 + row * 0.115
            ly_8 = 0.985 + (3 - row) * 0.020
            _make_loaf(dov, f'c81_{idx_81}', (lx_8, ly_8, lz_8), r=0.048, h=0.032, charred=True, share_prefix='c81', shadow=False)
            idx_81 += 1

    _make_glow_ring(g, 'dig_loaf_glow', (0.80, 0.95, -2.25), col='#ffd24c', r=0.54)
    ANIM['dig_loaf_pt'] = _pt_light(g, 'loaf_pt', (0.80, 1.55, -2.05), energy=65.0, col=(1.0, 0.80, 0.35), radius=0.28, shadow=False, kind='lamp')

    # Floating "81 LOAVES" sign plaque cleanly ABOVE & IN FRONT of oven dome!
    PROP['num81'] = _framed_board(g, 'num81_brd', 'sign_81_loaves', 1.44, 0.48, (0.80, 2.22, -2.18), frame_col='#5e1714', trim_col='#ffd24c', emit_s=0.65)

    # ---- 1748 EXCAVATION PROPS, LADDERS, WHEELBARROW, GRID STAKES & SIGNS ----
    _framed_board(g, 'scavi_brd', 'sign_scavi', 1.65, 0.58, (-2.85, 1.88, -2.65), rot=(0, 0.25, 0), frame_col='#4a2c16', trim_col='#c9933b', emit_s=0.40)
    # Timber wooden ladder leaning on right excavation bank
    lad = grp('ladder', (2.65, 0.0, -3.65), (0.28, -0.35, 0), g)
    for sx_l in (-0.22, 0.22):
        obj('l_rail', g_rbox(0.06, 3.1, 0.06, r=0.01, seg=1), m_wood, (sx_l, 1.55, 0), parent=lad)
    for ry_l in range(7):
        obj('l_rng', g_cyl(0.02, 0.02, 0.44, 6), m_wood, (0, 0.32 + ry_l * 0.40, 0), (0, 0, P2), parent=lad, shadow=False)
    # Wooden wheelbarrow full of tuff rubble at (-2.65, 0, -1.55)
    wb = grp('wheelbarrow', (-2.65, 0.0, -1.55), (0, 0.65, 0), g)
    obj('wb_tray', g_rbox(0.58, 0.30, 0.72, r=0.03, seg=2), m_wood, (0, 0.46, 0), parent=wb)
    obj('wb_whl', g_torus(0.18, 0.045, 14, 6), m_iron, (0, 0.22, 0.48), (0, P2, 0), parent=wb)
    obj('wb_rub', g_blob(0.24, 8, 6, seed=12, amp=0.22, sx=1.0, sy=0.55, sz=1.1), m_tuff, (0, 0.62, 0), parent=wb)
    # Excavation grid string stakes & baskets
    for sx_s, sz_s in ((-0.2, -1.35), (2.2, -1.35)):
        obj('stk', g_cyl(0.028, 0.032, 0.58, 6), m_wood, (sx_s, 0.29, sz_s), parent=g)
    obj('g_str', g_cyl(0.008, 0.008, 2.4, 6), mat_emit('#fff2c2', s=0.8), (1.0, 0.48, -1.35), (0, 0, P2), parent=g, shadow=False)
    _make_amphora(g, 'dig_a1', (2.35, 0, -2.55), scale=0.72, col='#96573b')
    make_crate(g, 2.55, -1.85, y=0.0, w=0.62, h=0.45, d=0.46, ry=-0.35)
    ANIM['dig_lanterns'].append(_make_hanging_lantern(g, 'dgl1', (-2.15, 2.75, -2.25), chain_len=0.55, energy=44.0, add_pt=True))

    # Distant golden-hour Mt. Vesuvius silhouette + 3D clouds + swirling golden dust motes
    _make_vesuvius(g, 'dig_vesuv', loc=(2.8, 0.0, -58.0), base_r=22.0, height=18.0, green=False, crater_glow=False)
    for i, (cx, cy, cz, cs) in enumerate(((-10.0, 12.0, -38.0, 2.5), (5.0, 14.0, -45.0, 3.0))):
        cl = make_cloud(g, (cx, cy, cz), scale=cs, seed=60 + i)
        ANIM['dig_clouds'].append((cl, cx, cy, cz, 0.014 + i * 0.004))
    m_dst = mat_emit('#ffe28a', s=3.6)
    for i in range(24):
        ANIM['dig_dust'].append(obj(f'dd_{i}', g_octa(0.018), m_dst, (0, 1.5, -2.0), parent=g, shadow=False))

    # Side parallax foreground props
    make_crate(g, -2.95, 1.85, y=0.0, w=0.65, h=0.48, d=0.48, ry=0.28)
    _make_amphora(g, 'dig_fg_a', (2.95, 0, 1.75), scale=0.78, col='#a35c3d')


# Build all 6 Pompeii sets
build_pompeii_street('street',       0.0, variant='sunny')
build_pompeii_street('street_ash', 100.0, variant='ash')
build_pompeii_street('street_dawn',200.0, variant='dawn')
build_bakery()
build_vineyard()
build_dig()


# ==============================================================================
# PER-FRAME LIVING ENVIRONMENT & 3D FX ANIMATION (Layer E + Layer F)
# ==============================================================================
def _anim_birds(birds, f, radius=1.35):
    t = f / 30.0
    for i, bd in enumerate(birds):
        bx, by, bz = bd['base']
        ph = t * (1.2 + i * 0.16) + i * 1.5
        bd['g'].location = (bx + math.sin(ph) * radius, by + math.cos(ph * 1.3) * 0.25, bz + math.cos(ph * 0.7) * 0.6)
        bd['g'].rotation_euler = (0.08 * math.sin(ph), math.cos(ph) * 0.45, -0.18 * math.sin(ph))
        flap = math.sin(t * (7.2 + i * 0.6) + i) * 0.56
        bd['wl'].rotation_euler = (0, 0, -flap)
        bd['wr'].rotation_euler = (0, 0, flap)


def animate_sets(f, setname, PR):
    t = f / 30.0

    if setname == 'street':
        for cl, cx, cy, cz, spd in ANIM['street_clouds']:
            cl.location = (cx + math.sin(t * spd * 10.0 + cx) * 1.5 + (f * spd) % 7.0 - 3.5, cy, cz)
        _anim_birds(ANIM['street_birds'], f, radius=1.45)
        st_p = float(PR.get('steam', 0.25))
        for i, o in enumerate(ANIM['street_steam']):
            u = (t * 0.35 + i * 0.167) % 1.0
            o.location = (2.8 + math.sin(t + i) * 0.6, 17.8 + u * 5.2, -56.0 + math.cos(t + i) * 0.5)
            sc = (0.65 + u * 1.1) * max(0.3, st_p * 2.0)
            o.scale = (sc, sc, sc)
        for i, o in enumerate(ANIM['street_fountain_drops']):
            u = (t * 1.8 + i * 0.16) % 1.0
            o.location = (-4.85 + math.sin(i * 1.2) * 0.08 * u, 0.96 - u * u * 0.22, -2.76 + u * 0.26)
            sc = max(0.01, math.sin(u * math.pi))
            o.scale = (sc, sc, sc)

    elif setname == 'street_ash':
        _apply_tr(ANIM['ash_plume'], PR.get('plume'))
        _apply_tr(ANIM['ash_layer'], PR.get('ash_layer'))
        flash = max(float(PR.get('flash', 0.0)), float(PR.get('lightning', 0.0)) * 0.75)
        if ANIM['ash_flash_pt'] is not None:
            ANIM['ash_flash_pt'].data.energy = 12.0 + flash * 420.0
        if ANIM['ash_plume_glow'] is not None:
            s_gl = 1.0 + 0.35 * flash + 0.12 * math.sin(t * 11.0)
            ANIM['ash_plume_glow'].scale = (s_gl, s_gl, s_gl)
        af = float(PR.get('ash_fx', 1.15))
        for i, o in enumerate(ANIM['ash_flakes']):
            show(o, af > 0.05)
            if af > 0.05:
                u = (t * (0.42 + (i % 5) * 0.08) + i * 0.09) % 1.0
                x_f = -3.4 + ((i * 1.37) % 6.8) + math.sin(t * 2.5 + i) * 0.28
                y_f = 3.8 * (1.0 - u) + 0.15
                z_f = -3.5 + ((i * 0.71) % 5.2)
                o.location = (x_f, y_f, z_f)
                o.rotation_euler = (t * 4.0 + i, t * 3.2, i)
                sc = min(1.8, af) * (0.75 + 0.35 * (i % 3))
                o.scale = (sc, sc, sc)

    elif setname == 'street_dawn':
        _apply_tr(ANIM['dawn_plume'], PR.get('plume'))
        _apply_tr(ANIM['dawn_layer'], PR.get('ash_layer'))
        sg = float(PR.get('surge_glow', 1.0))
        for m_em in ANIM['dawn_pcloud_glow']:
            for nd in m_em.node_tree.nodes:
                if nd.type == 'EMISSION':
                    nd.inputs['Strength'].default_value = 3.8 * sg * (0.9 + 0.15 * math.sin(t * 14.0))
        ws = float(PR.get('wspin', 0.0))
        for w in ANIM['dawn_wheels']:
            w.rotation_euler = (ws, 0, 0)
        for i, o in enumerate(ANIM['dawn_embers']):
            u = (t * 0.9 + i * 0.11) % 1.0
            o.location = (-3.5 + ((i * 1.43 + t * 2.2) % 7.0), 0.4 + math.sin(u * math.pi) * 2.4, -3.2 + ((i * 0.89) % 4.5))
            o.rotation_euler = (t * 6.0 + i, t * 5.0, i)
            sc = 0.7 + 0.5 * math.sin(t * 9.0 + i)
            o.scale = (sc, sc, sc)

    elif setname == 'bakery':
        fp = float(PR.get('fire', 1.0))
        for fl, bx, by, bz, ph in ANIM['bakery_flames']:
            fl.location = (bx + math.sin(t * 9.0 + ph) * 0.02, by, bz)
            sc = 0.82 + 0.34 * math.sin(t * 14.0 + ph) * min(1.4, fp)
            fl.scale = (sc, 0.85 + 0.40 * math.cos(t * 11.0 + ph), sc)
        if ANIM['bakery_oven_pt'] is not None:
            ANIM['bakery_oven_pt'].data.energy = 75.0 * fp
        for i, lan in enumerate(ANIM['bakery_lamps']):
            lan.rotation_euler = (0.03 * math.sin(t * 2.0 + i), 0, 0.04 * math.cos(t * 1.7 + i))
        da = float(PR.get('door_ash', 0.0))
        if ANIM['bakery_door_pt'] is not None:
            ANIM['bakery_door_pt'].data.energy = 6.0 + da * 32.0
        for i, o in enumerate(ANIM['bakery_door_ash']):
            show(o, da > 0.05)
            if da > 0.05:
                u = (t * 0.65 + i * 0.11) % 1.0
                o.location = (3.95 - u * 0.95, 2.15 - u * 1.85 + math.sin(t * 3 + i) * 0.08, -2.05 + (i % 5) * 0.25)
                sc = max(0.01, math.sin(u * math.pi) * (0.7 + 0.4 * (i % 3)))
                o.scale = (sc, sc, sc)

    elif setname == 'vineyard':
        for cl, cx, cy, cz, spd in ANIM['vine_clouds']:
            cl.location = (cx + ((f * spd) % 7.0) - 3.5, cy, cz)
        _anim_birds(ANIM['vine_birds'], f, radius=1.2)
        for cg, base, ph in ANIM['vine_grapes']:
            cg.rotation_euler = (0.06 * math.sin(t * 2.1 + ph), 0, 0.08 * math.cos(t * 1.8 + ph))
        st_p = float(PR.get('steam', 0.4))
        for i, o in enumerate(ANIM['vine_steam']):
            u = (t * (0.55 + st_p * 0.35) + i * 0.083) % 1.0
            o.location = (1.55 + math.sin(t * 3.0 + i) * 0.14 * (0.5 + u), 0.22 + u * (1.2 + st_p * 1.5), -4.35 + math.cos(t * 2.5 + i) * 0.10)
            sc = max(0.01, math.sin(u * math.pi) * (0.65 + u * 1.45) * (0.6 + st_p * 0.85))
            o.scale = (sc, sc, sc)

    elif setname == 'dig':
        for cl, cx, cy, cz, spd in ANIM['dig_clouds']:
            cl.location = (cx + ((f * spd) % 6.0) - 3.0, cy, cz)
        for i, lan in enumerate(ANIM['dig_lanterns']):
            lan.rotation_euler = (0.04 * math.sin(t * 2.2 + i), 0, 0.05 * math.cos(t * 1.9 + i))
        wb = clamp(float(PR.get('wall_break', 0.0)), 0.0, 1.0)
        for bo, (bx0, by0, bz0, idx) in zip(ANIM['dig_wall_bricks'], ANIM['dig_wall_orig']):
            if wb <= 0.01:
                bo.location = (bx0, by0, bz0)
                bo.rotation_euler = (0, 0, 0)
                bo.scale = (1, 1, 1)
                show(bo, True)
            else:
                side = -1.0 if (idx % 2 == 0) else 1.0
                bo.location = (
                    bx0 + side * wb * (0.45 + (idx % 3) * 0.25),
                    max(0.14, by0 + math.sin(wb * math.pi) * 0.45 - wb * wb * (0.35 + by0 * 0.72)),
                    bz0 - wb * (0.85 + (idx % 4) * 0.30),
                )
                bo.rotation_euler = (wb * (2.5 + idx * 0.3), wb * 1.8 * side, wb * 2.2)
                sc = max(0.01, 1.0 - max(0.0, (wb - 0.65) * 2.8))
                bo.scale = (sc, sc, sc)
                show(bo, sc > 0.05)

        lg = float(PR.get('loaf_glow', 0.0))
        _set_glow_ring('dig_loaf_glow', strength=lg, visible=(lg > 0.05), frame=f)
        if ANIM['dig_loaf_pt'] is not None:
            ANIM['dig_loaf_pt'].data.energy = 24.0 + lg * 65.0

        dst = float(PR.get('dust', 0.15))
        for i, o in enumerate(ANIM['dig_dust']):
            show(o, dst > 0.02)
            if dst > 0.02:
                u = (t * 0.45 + i * 0.042) % 1.0
                cx_d = 0.78 if lg > 0.2 else 0.0
                o.location = (
                    cx_d + math.sin(t * 2.2 + i * 0.9) * (0.65 if lg > 0.2 else 1.8),
                    0.85 + u * 1.55,
                    -2.35 + math.cos(t * 1.9 + i * 0.7) * (0.45 if lg > 0.2 else 1.1),
                )
                o.rotation_euler = (t * 5.0 + i, t * 4.0, i)
                sc = (1.3 + dst * 1.1) * (0.65 + 0.45 * math.sin(t * 6.0 + i))
                o.scale = (sc, sc, sc)
