# Blender 4.2+ EEVEE Next PBR Sets for "orange_juice_jackpot"
# ("The $5 Orange Juice That Paid Out $315 Million" — Tayeb Souami, May 2018)
# 5 dense, semi-realistic procedural PBR sets with mandatory time-of-day shifts:
#   1. shoprite     (SET_X =   0) -> 'morning_crisp'   (vivid blue Nishita sky, Hackensack NJ brick street)
#   2. kitchen      (SET_X = 100) -> warm morning int  (sunlit NJ suburban kitchen, cabinets, island, window)
#   3. corner_store (SET_X = 200) -> 'golden_hour'     (purple-peach-gold sunset, car wash + scanner kiosk)
#   4. domino_lab   (SET_X = 300) -> 'moody_interior'  (dramatic dark-walnut spotlit orange-domino cutaway)
#   5. plaza        (SET_X = 400) -> 'golden_hour'     (sunset NJ Lottery press-conference finale + cash rain)
#
# Coordinates: three.js Y-up, set-local (ROOT rotates +90 deg X).
# ZERO flat blockouts. Every prop, coin, domino, banknote, confetti, orange, and bottle is real 3D geometry.

SETS = {}
SET_X = {}
SET_LOOK = {}
PROP = {}

_MORT = '#cfc5b5'
_TRIM = '#dcd3c2'
_FRM  = '#f2ece0'
_GOLD = '#dba944'
_CR   = '#f4ecde'

# ---- Local helpers for glowing LED/printed textured 3D props ----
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
    if 'Coat Weight' in b.inputs:
        b.inputs['Coat Weight'].default_value = 0.0
    MATS[key] = m
    return m

def _framed_board(parent, name, tex_name, w, h, loc, rot=(0, 0, 0),
                  frame_col='#242c36', emit_s=0.32, depth=0.07, posts=False, post_h=1.4):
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

def _make_oj_bottle(parent, name, loc=(0, 0, 0), scale=1.0, glow=0.18):
    """Multi-part beveled 3D $5.00 orange juice carafe with ribbed green cap & crisp wrap label."""
    g = grp('oj_' + name, loc, (0, 0, 0), parent)
    m_juice = mat_car_paint('#e65c00', rough=0.22, metallic=0.0, coat=0.45)
    if glow > 0:
        bsdf = m_juice.node_tree.nodes.get('Principled BSDF')
        if bsdf and 'Emission Strength' in bsdf.inputs:
            bsdf.inputs['Emission Color'].default_value = (0.95, 0.34, 0.0, 1.0)
            bsdf.inputs['Emission Strength'].default_value = glow * 0.25
    m_cap = mat_painted_metal('#186e3c', rough=0.32, metallic=0.05)
    m_lbl = mat_tex('oj_label', unlit=True, rough=0.68)
    # Lathe bottle body (base at y = 0, height = 0.42 m before scale)
    prof = [
        (0.00, 0.00), (0.115, 0.00), (0.125, 0.03), (0.125, 0.24),
        (0.112, 0.29), (0.068, 0.34), (0.056, 0.37), (0.056, 0.40),
    ]
    obj('body', g_lathe(prof, seg=24), m_juice, parent=g, smooth=True)
    # Ribbed screw cap
    obj('cap', g_cyl(0.064, 0.066, 0.052, 20), m_cap, (0, 0.422, 0), parent=g, smooth=True)
    obj('cap_ring', g_torus(0.064, 0.008, 20, 6), m_cap, (0, 0.394, 0), (P2, 0, 0), parent=g, smooth=True)
    # Front & back crisp curved-feel label plaques so "$5.00" is razor-sharp from any angle
    obj('lbl_f', g_plane(0.185, 0.195), m_lbl, (0, 0.145, 0.129), parent=g, shadow=False)
    obj('lbl_b', g_plane(0.185, 0.195), m_lbl, (0, 0.145, -0.129), (0, math.pi, 0), parent=g, shadow=False)
    g.scale = (scale, scale, scale)
    return g

def _make_orange_fruit(parent, name, loc=(0, 0, 0), r=0.14):
    """Dimpled 3D orange with green leaf & stem."""
    g = grp('org_' + name, loc, (0, 0, 0), parent)
    m_peel = mat_stucco('#ff860d', '#d95d00', scale=28.0, bump=0.32, ao_strength=0.45, world_space=False)
    m_leaf = mat_foliage('#268a40', '#165c29', scale=12.0)
    m_stem = mat_wood('#4d331d', '#2b1b0e', scale=8.0)
    obj('ball', g_sphere(r, 24, 16), m_peel, parent=g, smooth=True)
    obj('stem', g_cyl(r * 0.08, r * 0.11, r * 0.32, 8), m_stem, (0, r * 1.05, 0), (0.15, 0, 0.2), parent=g)
    obj('leaf', g_blob(r * 0.36, 10, 6, seed=3, amp=0.08, sx=1.35, sy=0.22, sz=0.65), m_leaf,
        (r * 0.34, r * 1.08, 0), (0.2, 0.3, -0.35), parent=g, smooth=True)
    return g

def _make_coin_3d(parent, name, loc=(0, 0, 0), r=0.18, thick=0.032):
    g = grp('coin_' + name, loc, (0, 0, 0), parent)
    mg = mat_chrome('#f5c23b', rough=0.14, metallic=0.98)
    mi = mat_chrome('#d99b18', rough=0.24, metallic=0.95)
    obj('rim', g_cyl(r, r, thick, 24), mg, rot=(P2, 0, 0), parent=g, smooth=True)
    obj('ring', g_torus(r * 0.88, thick * 0.32, 24, 6), mi, (0, 0, thick * 0.45), parent=g, smooth=True)
    obj('ring2', g_torus(r * 0.88, thick * 0.32, 24, 6), mi, (0, 0, -thick * 0.45), parent=g, smooth=True)
    make_text_3d('h_lbl', 'H', mat_emit('#fff3b0', s=0.9), size=r * 1.05, extrude=0.008,
                 loc=(0, 0, thick * 0.54), parent=g)
    return g

def _make_paper_card(parent, name, tex_name, w, h, loc=(0, 0, 0), rot=(0, 0, 0), emit_s=0.35, thick=0.012):
    g = grp('card3d_' + name, loc, rot, parent)
    edge_m = mat_concrete('#f5eedc', '#d8cfb8')
    obj('slab', g_rbox(w, h, thick, r=0.004, seg=1), edge_m, parent=g)
    fm = _mat_screen(tex_name, emit_s=emit_s, rough=0.35) if emit_s > 0.45 else mat_tex(tex_name, unlit=True, rough=0.45)
    obj('front', g_plane(w * 0.98, h * 0.98), fm, (0, 0, thick * 0.5 + 0.002), parent=g, shadow=False)
    obj('back', g_plane(w * 0.98, h * 0.98), fm, (0, 0, -thick * 0.5 - 0.002), (0, math.pi, 0), parent=g, shadow=False)
    return g

def _no_shadow(light_obj):
    if light_obj and getattr(light_obj, 'data', None):
        light_obj.data.use_shadow = False
    return light_obj

def _make_halo_ring(parent, name='halo', loc=(0, 0.14, 0), glow_col='#ffd859',
                    emit_energy=12.0, spot_energy=380.0, scale=1.0, ring_r=0.38):
    """Clean ring-only glowing golden halo + orbiting sparkle diamonds + shadowless spot/point
    (avoids b_props.make_clue_highlight's default briefcase mesh blocking hero props!)."""
    g = grp(f'clue_{name}', loc, (0, 0, 0), parent)
    g.scale = (scale,) * 3
    m_glow = mat_emit(glow_col, s=emit_energy, unique=True)
    m_soft = mat_emit('#fff3c4', s=emit_energy * 0.65, unique=True)
    m_rim_base = m_glow.node_tree.nodes['Emission'].inputs[1]
    m_soft_in = m_soft.node_tree.nodes['Emission'].inputs[1]
    obj('cl_ring1', g_torus(ring_r, 0.016, 42, 8), m_glow, (0, 0.012, 0), (P2, 0, 0), g, smooth=True, shadow=False)
    obj('cl_ring2', g_torus(ring_r * 1.24, 0.008, 42, 6), m_soft, (0, 0.009, 0), (P2, 0, 0), g, smooth=True, shadow=False)
    sparks = []
    for k in range(6):
        a = k * (math.pi / 3.0)
        sp = obj('cl_spk', g_octa(0.026 if k % 2 == 0 else 0.018), m_soft,
                 (math.cos(a) * (ring_r * 0.84), 0.18 + (k % 3) * 0.16, math.sin(a) * (ring_r * 0.84)),
                 parent=g, shadow=False)
        sparks.append(sp)
    sp_data = bpy.data.lights.new(f'spot_{name}', 'SPOT')
    sp_data.energy = spot_energy
    sp_data.color = hexc(glow_col)[:3]
    sp_data.spot_size = math.radians(38.0)
    sp_data.spot_blend = 0.55
    sp_data.shadow_soft_size = 0.18
    sp_data.use_shadow = False
    sp_obj = bpy.data.objects.new(f'spot_{name}', sp_data)
    S.collection.objects.link(sp_obj)
    sp_obj.parent = g
    sp_obj.location = (0, 2.35, 0.25)
    sp_obj.rotation_euler = (-P2 + 0.10, 0, 0)
    pt_data = bpy.data.lights.new(f'pt_{name}', 'POINT')
    pt_data.energy = spot_energy * 0.28
    pt_data.color = hexc(glow_col)[:3]
    pt_data.shadow_soft_size = 0.14
    pt_data.use_shadow = False
    pt_obj = bpy.data.objects.new(f'pt_{name}', pt_data)
    S.collection.objects.link(pt_obj)
    pt_obj.parent = g
    pt_obj.location = (0, 0.28, 0.08)
    info = {
        'group': g,
        'emit_main': m_rim_base,
        'emit_soft': m_soft_in,
        'base_emit': float(emit_energy),
        'spot': sp_data,
        'base_spot': float(spot_energy),
        'point': pt_data,
        'sparks': sparks,
        'ring_r': ring_r,
    }
    CLUE_PROPS[name] = info
    return info

def _make_cash_register(parent, loc=(0, 0, 0), ry=0.0):
    g = grp('reg', loc, (0, ry, 0), parent)
    m_body = mat_painted_metal('#2d3748', rough=0.28, metallic=0.65)
    m_ch = mat_chrome('#dce3ea', rough=0.14, metallic=0.92)
    m_led = mat_emit('#4dff88', s=3.4)
    obj('drawer', g_rbox(0.44, 0.11, 0.38, r=0.014, seg=2), m_body, (0, 0.055, 0), parent=g)
    obj('top', g_rbox(0.40, 0.16, 0.30, r=0.018, seg=2, top_z=0.72), m_body, (0, 0.18, -0.02), parent=g)
    obj('pole', g_cyl(0.018, 0.018, 0.16, 10), m_ch, (0.12, 0.30, -0.08), parent=g)
    obj('disp', g_rbox(0.20, 0.085, 0.05, r=0.008, seg=1), m_body, (0.12, 0.40, -0.08), parent=g)
    obj('scr', g_plane(0.16, 0.052), m_led, (0.12, 0.40, -0.052), parent=g, shadow=False)
    obj('key', g_rbox(0.28, 0.02, 0.16, r=0.004, seg=1), m_ch, (-0.02, 0.24, 0.06), (0.35, 0, 0), parent=g)
    return g

# ==============================================================================
# SET 1: SHOPRITE BRICK URBAN STREET — Hackensack, NJ (morning_crisp)
# ==============================================================================
SET_X['shoprite'] = 0
SR = grp('set_shoprite', (0, 0, 0))
SETS['shoprite'] = SR
SET_LOOK['shoprite'] = 'morning_crisp'

make_road(SR, length=64.0, width=12.6, z_center=5.75, double_yellow=True, yellow_z=3.25, crosswalk_x=-11.8)
make_sidewalk(SR, x0=-28.0, x1=28.0, z_center=-2.10, width=3.80, height=0.14, curb_side=1,
              paver_c1='#b4684d', paver_c2='#804634', paver_c3='#cc8968', pattern='herringbone', scale=4.4)
make_sidewalk(SR, x0=-28.0, x1=28.0, z_center=11.6, width=3.20, height=0.14, curb_side=-1,
              paver_c1='#9e5944', paver_c2='#703c2e', paver_c3='#b87759', pattern='herringbone', scale=4.2)
obj('sr_far_gnd', g_plane(92, 48), mat_asphalt('#2c2e33', '#3d4046'), (0, -0.02, -16), (-P2, 0, 0), SR, shadow=False)

_SR_BLDGS = [
    (-14.1, 4.6, 3, '#73322d', '#4c1e1b', '#1d2938', ('#244666', _CR), ('RIVER ST', 'CLEANERS'), 'SAME DAY', '#182636', 'other', None, 11),
    (-9.4,  4.6, 3, '#a67b49', '#75532f', '#331d1c', ('#9e2622', _CR), ('GARDEN', 'BAKERY'), 'EST. 1962', '#331d1c', 'bakery', 'BREAD', 12),
    (-4.7,  4.6, 2, '#9e4531', '#6b2c1e', '#1a3828', ('#1a7244', _CR), ('FRESH', 'PRODUCE'), 'LOCAL DAILY', '#143322', 'cafe', 'FRESH', 13),
    (0.0,   4.8, 2, '#a85a3a', '#703822', '#173826', ('#1b7a46', _CR), ('SHOPRITE', 'MARKET'), 'HACKENSACK NJ', '#123321', 'bakery', 'LOTTO', 14),
    (4.8,   4.6, 2, '#4e606b', '#324049', '#1d2938', ('#b82e24', _CR), ('JERSEY', 'NEWS & DELI'), 'OPEN 6AM', '#2b1818', 'bookshop', 'NEWS', 15),
    (9.5,   4.6, 3, '#9e4531', '#6b2c1e', '#1d2938', ('#244666', _CR), ('BERGEN', 'BOOKS'), 'RARE & USED', '#182636', 'bookshop', None, 16),
    (14.2,  4.6, 3, '#a67b49', '#75532f', '#1d322b', ('#1f5c3e', _CR), ('MAIN ST', 'PHARMACY'), 'RX', '#173028', 'other', None, 17),
]
for (bx, bw, bfl, c1, c2, scol, awc, stxt, ssub, sbg, disp, blt, bsd) in _SR_BLDGS:
    make_building(
        SR, bx, -6.15, w=bw, d=4.3, floors=bfl,
        brick_c1=c1, brick_c2=c2, mortar=_MORT, trim_col=_TRIM, frame_col=_FRM,
        store_col=scol, awning_cols=awc, sign_text=stxt, sign_sub=ssub,
        sign_bg=sbg, sign_fg='#faf0d7', sign_border=_GOLD, display=disp, blade_text=blt,
        seed=bsd, lit=1.0,
    )

# Opposite-side brick facades behind camera (real window/car reflections!)
for idx, (bx, c1, c2) in enumerate(((-9.8, '#9e4531', '#6b2c1e'), (-4.6, '#a67b49', '#75532f'), (0.6, '#4e606b', '#324049'), (5.8, '#a85a3a', '#703822'), (11.0, '#73322d', '#4c1e1b'))):
    make_building(SR, bx, 15.3, w=5.0, d=4.2, floors=2 + (idx % 2),
                  brick_c1=c1, brick_c2=c2, mortar=_MORT, trim_col=_TRIM, frame_col=_FRM,
                  store_col='#1d2938', sign_text=None, awning_cols=('#244666', _CR),
                  ry=math.pi, seed=50 + idx, lit=1.0)

# Customer Service Outdoor Return Desk right on the wide herringbone sidewalk (x = 0.0, z = -2.05)
_sr_desk = grp('sr_ret_desk', (0.0, 0.14, -2.05), parent=SR)
_mw_sr = mat_wood('#8a5732', '#523018', scale=3.6, axis='X')
_mt_sr = mat_concrete('#ebe4d6', '#cfc6b4', scale=5.0)
obj('base', g_rbox(2.35, 0.92, 0.72, r=0.025, seg=2), _mw_sr, (0, 0.46, 0), parent=_sr_desk)
obj('top', g_rbox(2.48, 0.075, 0.84, r=0.02, seg=2), _mt_sr, (0, 0.955, 0), parent=_sr_desk)
obj('trim', g_rbox(2.38, 0.08, 0.74, r=0.01, seg=1), mat_painted_metal('#1a7244', rough=0.35, metallic=0.2), (0, 0.12, 0), parent=_sr_desk)
_make_cash_register(_sr_desk, loc=(0.72, 0.99, -0.06), ry=-0.18)
# Fresh orange produce crate right next to the return counter (vivid warm citrus pop!)
make_crate(SR, -1.62, -2.25, y=0.14, w=0.62, h=0.42, d=0.44, ry=0.14)
for ox, oy, oz in ((-1.76, 0.62, -2.30), (-1.58, 0.62, -2.28), (-1.42, 0.62, -2.24), (-1.66, 0.62, -2.14), (-1.50, 0.62, -2.12), (-1.60, 0.74, -2.22)):
    _make_orange_fruit(SR, 'cr_o', (ox, oy, oz), r=0.082)
make_crate(SR, 1.65, -2.55, y=0.14, w=0.52, h=0.36, d=0.40, ry=-0.22)

# In-world readable signs on ShopRite street
_framed_board(SR, 'sr_refund', 'sign_refund', 1.85, 0.56, (0.0, 2.38, -2.95), frame_col='#123321', emit_s=0.35)
# Glowing giant POWERBALL $315 MILLION LED marquee board!
PROP['pb_sign'] = _framed_board(SR, 'pb_marquee', 'powerball_sign', 2.85, 1.18, (4.45, 2.86, -3.55),
                                rot=(0, -0.18, 0), frame_col='#1a1e2e', emit_s=1.55)
# 28 heads sign (shown during coin-flip odds beat)
PROP['sign_28'] = _framed_board(SR, 'odds_28', 'sign_28heads', 1.95, 0.72, (4.35, 1.85, -2.45),
                                rot=(0, -0.16, 0), frame_col='#1c2b4a', emit_s=0.95, posts=True, post_h=1.15)

# Hero animated 3D props on ShopRite set
PROP['sr_oj'] = _make_oj_bottle(SR, 'sr_hero', loc=(-0.18, 1.13, -1.96), scale=1.08, glow=0.22)
PROP['sr_ticket'] = _make_paper_card(SR, 'sr_tkt', 'lotto_ticket', 0.36, 0.50, loc=(0.25, 1.38, -1.82), emit_s=0.85)
PROP['coin_hero'] = _make_coin_3d(SR, 'hero', loc=(3.85, 2.15, -1.45), r=0.22, thick=0.036)
SR_COINS = [_make_coin_3d(SR, f'c{i}', loc=(3.2 + i * 0.34, 1.9, -1.6), r=0.11, thick=0.022) for i in range(6)]
# 16 3D $100 banknotes for Hook explosion ("...accidentally won 315 million dollars!")
SR_BILLS = [_make_paper_card(SR, f'bill{i}', 'banknote', 0.28, 0.13, loc=(0, -5, 0), emit_s=0.28, thick=0.004) for i in range(16)]

# Hero Golden Halo Ring on ShopRite counter (used on Hook payoff & ticket win flash — no briefcase!)
SR_CLUE = _make_halo_ring(SR, name='sr_clue', loc=(0.0, 1.13, -1.92),
                          glow_col='#ffd24c', emit_energy=8.5, spot_energy=95.0, scale=0.72, ring_r=0.38)
set_clue_glow(SR_CLUE, strength=0.0, visible=False)

# Glossy PBR cars (Tayeb's parked sedan + burgundy neighbor + animated passing street car!)
SR_CAR_TAYEB, _ = make_car(SR, body='#1d5a78', roof='#f2e8d2', loc=(-3.65, 0.0, 1.05), ry=P2 * 0.92,
                           style='retro', headlights=0.8, taillights=0.9, interior_col='#6d3d24', plate='NJ-315', whitewall=True)
make_car(SR, body='#82242a', roof='#efe5d1', loc=(-10.2, 0.0, 1.05), ry=P2,
         style='retro', headlights=0.6, taillights=0.8, interior_col='#3d2b22', plate='HCK-518', whitewall=True)
SR_PASS_CAR, SR_PASS_W = make_car(SR, body='#c97a26', roof='#f4ebd6', loc=(-18.0, 0.0, 7.45), ry=P2,
                                  style='modern', headlights=0.9, taillights=0.9, interior_col='#2d2a26', plate='NJ-2018', whitewall=False)

# Street furniture & lush parallax framing props (keep x=1..6 unobstructed for Powerball marquee & coins!)
for lx, has_l in ((-9.8, False), (-3.95, True), (7.65, True), (12.2, False)):
    make_streetlamp(SR, lx, -0.45, y=0.14, h=3.85, arm_dir=1, lit=0.8, add_light=has_l)
make_hydrant(SR, 2.48, -0.52, y=0.14, col='#ba251e', ry=-0.25)
make_street_sign(SR, -2.85, -0.55, y=0.14, label='RIVER ST', sub_label='HACKENSACK', h=2.75, ry=0.28)
make_bench(SR, -5.85, -3.10, y=0.14, ry=0.04, w=1.64)
make_bistro_set(SR, 6.45, -2.55, y=0.14, ry=-0.16)
make_planter(SR, -2.35, -3.50, y=0.14, w=0.76, h=0.42, seed=1)
make_planter(SR, 2.38, -3.50, y=0.14, w=0.78, h=0.42, seed=3)
make_trash_bin(SR, 5.85, -0.68, y=0.14)
make_bollard(SR, -4.65, -0.48, y=0.14)
make_bollard(SR, 5.25, -0.48, y=0.14)
make_newsbox(SR, 3.62, -2.95, y=0.14, col='#bf2e26', label='NJ NEWS', ry=-0.14)

SR_TREES = [
    make_tree(SR, -6.95, -1.75, y=0.14, h=5.70, spread=2.10, seed=11, planter=True),
    make_tree(SR, 7.65, -1.65, y=0.14, h=5.55, spread=2.05, seed=22, planter=True),
    make_tree(SR, -13.5, -1.35, y=0.14, h=5.85, spread=2.25, seed=33, planter=True),
    make_tree(SR, 13.0, -1.35, y=0.14, h=5.65, spread=2.20, seed=44, planter=True),
    make_tree(SR, -2.2, 10.8, y=0.14, h=5.80, spread=2.30, seed=55, planter=True),
]
SR_CLOUDS = [
    make_cloud(SR, (-14.0, 19.6, -28.0), scale=1.55, seed=1),
    make_cloud(SR, (-5.2,  20.8, -27.0), scale=1.65, seed=2),
    make_cloud(SR, (2.6,   19.2, -29.0), scale=1.50, seed=3),
    make_cloud(SR, (10.5,  20.4, -28.0), scale=1.60, seed=4),
    make_cloud(SR, (-9.0,  24.2, -34.0), scale=1.80, seed=5),
]

# ==============================================================================
# SET 2: WARM SUNLIT SUBURBAN NJ KITCHEN (bright morning interior)
# ==============================================================================
SET_X['kitchen'] = 100
KT = grp('set_kitchen', (100, 0, 0))
SETS['kitchen'] = KT
SET_LOOK['kitchen'] = {
    'preset': 'morning_crisp',
    'sun_energy': 2.8,
    'sun_elev': 32.0,
    'sun_azim': -32.0,
    'fill_energy': 240.0,
    'fill_color': (0.94, 0.96, 1.0),
    'rim_energy': 90.0,
    'exposure': 0.14,
    'practical_scale': 1.25,
}

room(
    KT, 10.0, 9.0, 3.8,
    mat_stucco('#e8e1cf', '#cfc5ae', scale=3.2, bump=0.22),
    mat_wood('#9a6a40', '#634022', scale=2.4, axis='X', world_space=True),
    ceilcol='#f2ede0', ink_trim='#5c3a22', wainscot=True,
)
obj('kt_ceil_solid', g_plane(10.2, 9.2), mat_stucco('#f2ece0', '#dfd6c4', scale=2.5, bump=0.08), (0, 3.80, 0), (P2, 0, 0), KT, shadow=False)
# Woven warm terracotta + gold runner rug under kitchen island
obj('kt_rug', g_rbox(4.6, 0.018, 2.7, r=0.008, seg=1), mat_fabric('#b84b39', '#7d2f22', scale=28.0), (0, 0.009, -0.85), parent=KT)
obj('kt_rug_b', g_rbox(4.1, 0.020, 2.2, r=0.006, seg=1), mat_fabric('#e2b659', '#b08632', scale=32.0), (0, 0.010, -0.85), parent=KT, shadow=False)
obj('kt_rug_i', g_rbox(3.8, 0.022, 1.9, r=0.006, seg=1), mat_fabric('#2b6b68', '#1b4745', scale=30.0), (0, 0.011, -0.85), parent=KT, shadow=False)

# Back-wall kitchen cabinetry + marble counter + tile backsplash
_cab_m = mat_wood('#365e5b', '#223e3c', scale=4.2)
_cnt_m = mat_concrete('#f0ebe1', '#d6cec0', scale=6.0)
_brs_m = mat_chrome('#d9b04c', rough=0.20, metallic=0.94)
_stl_m = mat_chrome('#cfd6de', rough=0.22, metallic=0.92)
obj('bcab', g_rbox(6.2, 0.88, 0.72, r=0.016, seg=2), _cab_m, (-0.5, 0.44, -4.12), parent=KT)
obj('bcnt', g_rbox(6.32, 0.06, 0.78, r=0.014, seg=2), _cnt_m, (-0.5, 0.91, -4.10), parent=KT)
for i in range(6):
    dx = -3.0 + i * 1.0
    obj('cdoor', g_rbox(0.86, 0.56, 0.026, r=0.008, seg=1), mat_wood('#41706c', '#294a47', scale=5.0), (dx, 0.40, -3.75), parent=KT)
    obj('cpull', g_cyl(0.010, 0.010, 0.14, 8), _brs_m, (dx + 0.30, 0.52, -3.72), parent=KT)
    obj('cdrw', g_rbox(0.86, 0.18, 0.026, r=0.006, seg=1), mat_wood('#41706c', '#294a47', scale=5.0), (dx, 0.78, -3.75), parent=KT)
    obj('dpull', g_cyl(0.009, 0.009, 0.12, 8), _brs_m, (dx, 0.78, -3.72), (0, 0, P2), parent=KT)

# Upper cabinets flanking bright recessed sunlit backyard window
for ux in (-2.55, 1.55):
    obj('ucab', g_rbox(1.95, 1.05, 0.44, r=0.014, seg=2), _cab_m, (ux, 2.28, -4.26), parent=KT)
    for sx in (-0.46, 0.46):
        obj('udr', g_rbox(0.84, 0.90, 0.024, r=0.006, seg=1), mat_wood('#41706c', '#294a47', scale=5.0), (ux + sx, 2.28, -4.03), parent=KT)
        obj('upl', g_cyl(0.009, 0.009, 0.13, 8), _brs_m, (ux + sx * 0.32, 2.02, -4.00), parent=KT)

# Sunlit recessed kitchen window with venetian blinds + sky glow + potted basil
make_window_unit(KT, w=1.75, h=1.42, loc=(-0.5, 2.05, -4.42), depth=0.20, frame_col='#f4efe4',
                 blinds=True, blind_open=0.68, lit=0.85, interior_col='#8ecae6', mullions=(2, 2))
obj('herb_pot', g_cyl(0.11, 0.08, 0.16, 14), mat_stucco('#b85538', '#803823'), (-0.5, 1.02, -4.18), parent=KT)
obj('herb_l', g_blob(0.14, 12, 8, seed=7, amp=0.22, sy=0.75), mat_foliage('#34a04b', '#1c632b'), (-0.5, 1.18, -4.18), parent=KT, smooth=True)
# Toaster & red kettle on back counter
obj('toast', g_rbox(0.32, 0.20, 0.20, r=0.03, seg=2), _stl_m, (-2.35, 1.04, -4.05), parent=KT)
obj('kettle', g_lathe([(0, 0), (0.11, 0), (0.12, 0.08), (0.08, 0.21), (0.04, 0.24)], 18),
    mat_car_paint('#c9342b', rough=0.18, coat=0.9), (1.35, 0.94, -4.05), parent=KT, smooth=True)

# Stainless steel French-door refrigerator on right side of back wall
_fr = grp('fridge', (3.35, 0, -4.02), parent=KT)
obj('fbody', g_rbox(1.18, 2.18, 0.84, r=0.028, seg=2), _stl_m, (0, 1.09, 0), parent=_fr)
obj('fsplit', g_box(0.02, 1.48, 0.02), mat_painted_metal('#2a2e36'), (0, 1.42, 0.425), parent=_fr)
obj('ffrz', g_box(1.16, 0.025, 0.02), mat_painted_metal('#2a2e36'), (0, 0.68, 0.425), parent=_fr)
for sx in (-0.08, 0.08):
    obj('fhd', g_cyl(0.014, 0.014, 0.62, 10), mat_chrome('#f0f4f8', rough=0.08), (sx, 1.38, 0.46), parent=_fr)
# Colorful fridge sticky notes
for nx, ny, nc in ((-0.34, 1.65, '#ffe066'), (-0.22, 1.42, '#ff8fa3'), (0.30, 1.72, '#72efdd'), (0.28, 1.36, '#ffd166')):
    obj('note', g_box(0.14, 0.14, 0.008), mat_toon(nc, rough=0.75), (nx, ny, 0.426), (0, 0, (nx + ny) * 0.4), parent=_fr, shadow=False)

# Wall storytelling props: May 19 Calendar, ticking Clock, & ironic FAMILY BUDGET sign!
make_cutaway_calendar(KT, loc=(-3.88, 2.08, -4.43), month='MAY', day='19', note='NJ 2018', scale=1.08)
KT_CLK, KT_HH, KT_MH = make_cutaway_clock(KT, loc=(-4.92, 2.28, -1.65), rot=(0, P2, 0), r=0.40, hour=10, minute=12)
_framed_board(KT, 'kt_budget', 'sign_budget', 1.48, 0.56, (3.35, 2.74, -4.40), frame_col='#5c1d1d', emit_s=0.35)
# Side bookshelf for depth & zero empty wall corners
shelf(KT, 4.68, -1.25, ry=-P2, rows=4, w=1.55, h=2.15)

# Center Butcher-Block Kitchen Island (x = 0.0, z = -0.78, h = 0.88)
_isl = grp('kt_island', (0.0, 0, -0.78), parent=KT)
obj('ibase', g_rbox(2.55, 0.84, 1.05, r=0.022, seg=2), mat_wood('#f2ece0', '#d8cfbe', scale=5.0), (0, 0.42, 0), parent=_isl)
obj('itop', g_rbox(2.74, 0.08, 1.22, r=0.02, seg=2), mat_wood('#c48c52', '#8c5d2f', scale=3.2, axis='X'), (0, 0.88, 0), parent=_isl)
for sx in (-0.82, 0.0, 0.82):
    obj('ipan', g_rbox(0.68, 0.62, 0.024, r=0.008, seg=1), mat_wood('#e6dfd0', '#c7beac', scale=5.0), (sx, 0.42, 0.53), parent=_isl)
# Wooden fruit bowl full of oranges + steaming coffee mug + grocery bag
obj('fbowl', g_lathe([(0, 0), (0.14, 0), (0.24, 0.08), (0.26, 0.14), (0.23, 0.14), (0.13, 0.03), (0, 0.03)], 20),
    mat_wood('#7a4622', '#4a2912'), (-0.98, 0.92, -0.18), parent=_isl, smooth=True)
for ox, oz in ((-1.05, -0.22), (-0.90, -0.20), (-0.97, -0.08)):
    _make_orange_fruit(_isl, 'fb_o', (ox, 1.02, oz), r=0.068)
obj('mug', g_cyl(0.055, 0.048, 0.11, 16), mat_car_paint('#2b6b8f', rough=0.16, coat=0.9), (0.95, 0.975, 0.25), parent=_isl, smooth=True)
KT_STEAM = [obj(f'stm{i}', g_sphere(0.032 + i * 0.008, 10, 8), mat_cloud('#ffffff', '#e8eef5', emit_s=0.35),
                (0.95, 1.09 + i * 0.12, 0.25), parent=_isl, shadow=False, smooth=True) for i in range(4)]
# Foreground kitchen stools (great lens parallax as camera glides!)
for stx, stz in ((-1.15, 0.62), (1.18, 0.68)):
    st = grp('stool', (stx, 0, stz), parent=KT)
    obj('seat', g_cyl(0.22, 0.21, 0.055, 18), mat_wood('#8f5a30', '#5c361a'), (0, 0.62, 0), parent=st, smooth=True)
    for lx, lz in ((-0.13, -0.13), (0.13, -0.13), (-0.13, 0.13), (0.13, 0.13)):
        obj('sleg', g_cyl(0.018, 0.015, 0.62, 8), mat_painted_metal('#242a32'), (lx, 0.31, lz), parent=st)

# Hero animated 3D Kitchen props
PROP['k_oj'] = _make_oj_bottle(KT, 'k_hero', loc=(-0.22, 0.92, -0.68), scale=1.06, glow=0.22)
PROP['k_mortgage'] = _make_paper_card(KT, 'k_mort', 'mortgage_doc', 0.48, 0.60, loc=(-0.35, 0.96, -0.72), rot=(-P2 + 0.15, 0.18, 0), emit_s=0.22)
PROP['k_flyer'] = _make_paper_card(KT, 'k_fly', 'sale_flyer', 0.44, 0.56, loc=(0.55, 1.38, -0.60), rot=(0, -0.20, -0.12), emit_s=0.38)
# Literal submarine hatch wheel gag ("Money was tighter than a submarine hatch!")
_hatch = grp('k_hatch', (0.0, 1.42, -0.78), parent=KT)
_m_sub = mat_painted_metal('#4a5c6a', rough=0.32, metallic=0.80)
obj('hplate', g_cyl(0.56, 0.58, 0.08, 24), _m_sub, rot=(P2, 0, 0), parent=_hatch, smooth=True)
obj('hrim', g_torus(0.52, 0.036, 24, 8), mat_chrome('#b8892b', rough=0.22, metallic=0.92), (0, 0, 0.05), parent=_hatch, smooth=True)
for i in range(8):
    ang = i * math.pi / 4.0
    obj('bolt', g_cyl(0.028, 0.028, 0.04, 6), _stl_m, (math.cos(ang) * 0.44, math.sin(ang) * 0.44, 0.05), (P2, 0, 0), parent=_hatch)
KT_WHEEL = grp('hwheel', (0, 0, 0.11), parent=_hatch)
obj('wring', g_torus(0.28, 0.026, 20, 8), mat_car_paint('#c9342b', rough=0.22, coat=0.85), parent=KT_WHEEL, smooth=True)
for i in range(4):
    obj('wsp', g_cyl(0.016, 0.016, 0.54, 8), mat_car_paint('#c9342b', rough=0.24), rot=(0, 0, i * math.pi / 4.0), parent=KT_WHEEL)
obj('whub', g_cyl(0.06, 0.06, 0.06, 14), _brs_m, rot=(P2, 0, 0), parent=KT_WHEEL)
PROP['k_hatch'] = _hatch

# Hanging brass pendant fixtures + soft interior practical lights (shadow off on secondaries)
for px in (-0.82, 0.82):
    obj('pcord', g_cyl(0.008, 0.008, 0.95, 6), mat_painted_metal('#222222'), (px, 3.32, -0.78), parent=KT, shadow=False)
    obj('pshade', g_cone(0.22, 0.18, 18, open_end=True), _brs_m, (px, 2.82, -0.78), parent=KT, smooth=True)
    obj('pbulb', g_sphere(0.055, 10, 8), mat_emit('#fff1cc', s=5.0, practical_kind='lamp'), (px, 2.74, -0.78), parent=KT, shadow=False)
_no_shadow(lamp(KT, 0.0, 2.95, -0.45, energy=160, col=(1.0, 0.90, 0.72), r=0.45))
_no_shadow(lamp(KT, -2.5, 2.55, 1.2, energy=95, col=(0.90, 0.95, 1.0), r=0.55))
_no_shadow(lamp(KT, 2.6, 2.45, -2.6, energy=75, col=(1.0, 0.85, 0.65), r=0.40))

# ==============================================================================
# SET 3: CORNER STORE & CAR WASH AT GOLDEN HOUR (MANDATORY TIME-OF-DAY SHIFT!)
# ==============================================================================
SET_X['corner_store'] = 200
CS_G = grp('set_corner_store', (200, 0, 0))
SETS['corner_store'] = CS_G
SET_LOOK['corner_store'] = 'golden_hour'

make_road(CS_G, length=64.0, width=12.6, z_center=5.75, double_yellow=True, yellow_z=3.25, crosswalk_x=10.5)
make_sidewalk(CS_G, x0=-28.0, x1=28.0, z_center=-2.10, width=3.90, height=0.14, curb_side=1,
              paver_c1='#a86048', paver_c2='#703c2d', paver_c3='#c47e5e', pattern='herringbone', scale=4.4)
make_sidewalk(CS_G, x0=-28.0, x1=28.0, z_center=11.6, width=3.20, height=0.14, curb_side=-1,
              paver_c1='#8c4f3d', paver_c2='#5e3226', paver_c3='#a6684f', pattern='herringbone', scale=4.2)
obj('cs_far_gnd', g_plane(92, 48), mat_asphalt('#24262b', '#363940'), (0, -0.02, -16), (-P2, 0, 0), CS_G, shadow=False)

_CS_BLDGS = [
    (-13.8, 4.6, 3, '#4e606b', '#324049', '#1d2938', ('#244666', _CR), ('AUTO', 'REPAIR'), 'TIRES & OIL', '#182636', 'other', None, 21),
    (-9.1,  4.6, 2, '#506878', '#334552', '#17324a', ('#1565c0', _CR), ('SPARKLE', 'CAR WASH'), 'OPEN DAILY', '#112a45', 'other', 'WASH', 22),
    (-4.4,  4.6, 2, '#9e4531', '#6b2c1e', '#1a3828', ('#f28c28', '#1c8c58'), ('LOTTO', 'EXPRESS'), 'SCAN HERE', '#143322', 'cafe', 'WIN', 23),
    (0.3,   4.8, 2, '#8c352c', '#59201a', '#2b1917', ('#cc362b', _CR), ('QUICK', 'MART 7'), 'OPEN 24 HOURS', '#143825', 'bakery', '24H', 24),
    (5.1,   4.6, 3, '#a67b49', '#75532f', '#331d1c', ('#9e2622', _CR), ('SUNSET', 'DINER'), 'COFFEE & PIE', '#331d1c', 'cafe', 'OPEN', 25),
    (9.8,   4.6, 3, '#73322d', '#4c1e1b', '#1d2938', ('#1f5c3e', _CR), ('CORNER', 'BARBER'), 'WALK INS', '#182636', 'other', None, 26),
]
for (bx, bw, bfl, c1, c2, scol, awc, stxt, ssub, sbg, disp, blt, bsd) in _CS_BLDGS:
    make_building(
        CS_G, bx, -6.15, w=bw, d=4.3, floors=bfl,
        brick_c1=c1, brick_c2=c2, mortar=_MORT, trim_col=_TRIM, frame_col=_FRM,
        store_col=scol, awning_cols=awc, sign_text=stxt, sign_sub=ssub,
        sign_bg=sbg, sign_fg='#faf0d7', sign_border=_GOLD, display=disp, blade_text=blt,
        seed=bsd, lit=1.35,
    )
for idx, (bx, c1, c2) in enumerate(((-8.0, '#73322d', '#4c1e1b'), (-2.8, '#4e606b', '#324049'), (2.4, '#a67b49', '#75532f'), (7.6, '#9e4531', '#6b2c1e'))):
    make_building(CS_G, bx, 15.3, w=5.0, d=4.2, floors=2 + (idx % 2),
                  brick_c1=c1, brick_c2=c2, mortar=_MORT, trim_col=_TRIM, frame_col=_FRM,
                  store_col='#1d2938', sign_text=None, awning_cols=('#9e2622', _CR),
                  ry=math.pi, seed=60 + idx, lit=1.25)

# Car wash banner + Tayeb's freshly washed glossy sedan + drifting 3D soap bubbles!
_framed_board(CS_G, 'cs_wash', 'sign_carwash', 2.25, 0.72, (-6.2, 2.75, -3.55), frame_col='#0d3b66', emit_s=1.15)
CS_CAR, _ = make_car(CS_G, body='#1d5a78', roof='#f2e8d2', loc=(-4.55, 0.0, 1.02), ry=P2 * 0.88,
                     style='retro', headlights=1.35, taillights=1.35, interior_col='#6d3d24', plate='NJ-315', whitewall=True)
CS_PASS_CAR, _ = make_car(CS_G, body='#593b6b', roof='#f4ebd6', loc=(18.0, 0.0, 7.45), ry=-P2,
                          style='modern', headlights=1.4, taillights=1.4, interior_col='#242228', plate='SUN-99', whitewall=False)
_m_bub = mat_cloud('#e8f7ff', '#9cd8f5', emit_s=0.45)
CS_BUBBLES = [obj(f'bub{i}', g_sphere(0.055 + (i % 3) * 0.025, 10, 8), _m_bub,
                  (-5.6 + (i % 5) * 0.55, 0.95 + (i // 5) * 0.6, 0.55 + (i % 3) * 0.35),
                  parent=CS_G, shadow=False, smooth=True) for i in range(12)]

# Hero 3D Lottery Self-Scanner Kiosk (x = -1.25, z = -1.85)
_kiosk = grp('scanner_kiosk', (-1.25, 0.14, -1.85), (0, 0.22, 0), CS_G)
_km = mat_painted_metal('#202938', rough=0.28, metallic=0.68)
obj('kbase', g_rbox(0.68, 0.12, 0.58, r=0.02, seg=2), _km, (0, 0.06, 0), parent=_kiosk)
obj('kcol', g_rbox(0.46, 1.15, 0.38, r=0.024, seg=2), _km, (0, 0.66, -0.02), parent=_kiosk)
obj('khead', g_rbox(0.74, 0.58, 0.42, r=0.03, seg=2), mat_car_paint('#cc362b', rough=0.22, coat=0.9), (0, 1.46, 0.02), (-0.12, 0, 0), parent=_kiosk)
obj('kbezel', g_rbox(0.66, 0.44, 0.04, r=0.012, seg=1), _km, (0, 1.48, 0.23), (-0.12, 0, 0), parent=_kiosk)
# Red barcode scan bay + glowing laser line
obj('kbay', g_rbox(0.44, 0.18, 0.22, r=0.01, seg=1), mat_painted_metal('#0f1218'), (0, 1.06, 0.18), parent=_kiosk)
obj('klaser', g_box(0.36, 0.012, 0.012), mat_emit('#ff2a2a', s=8.0), (0, 1.12, 0.25), parent=_kiosk, shadow=False)
# Top beacon light
obj('kbeacon', g_cyl(0.065, 0.075, 0.09, 14), mat_emit('#ffd23f', s=4.8, practical_kind='lamp'), (0, 1.80, -0.02), parent=_kiosk, shadow=False)
# Two swappable glowing scanner LED faces (toggled by story.propsAt!)
PROP['scan_zero'] = obj('scr_zero', g_plane(0.60, 0.38), _mat_screen('scanner_zero', emit_s=1.95),
                        (-1.25 + math.sin(0.22) * 0.255, 1.62, -1.85 + math.cos(0.22) * 0.255), (-0.12, 0.22, 0), CS_G, shadow=False)
PROP['scan_see'] = obj('scr_see', g_plane(0.60, 0.38), _mat_screen('scanner_see', emit_s=2.25),
                       (-1.25 + math.sin(0.22) * 0.258, 1.62, -1.85 + math.cos(0.22) * 0.258), (-0.12, 0.22, 0), CS_G, shadow=False)

# Cashier Checkout Counter (x = 1.65, z = -1.95) w/ register, glowing snack stripes, neon cooler behind
_cnt = grp('cs_counter', (1.65, 0.14, -1.95), (0, -0.10, 0), CS_G)
obj('cbody', g_rbox(2.35, 0.94, 0.72, r=0.022, seg=2), mat_wood('#3b2c26', '#211815', scale=4.0), (0, 0.47, 0), parent=_cnt)
obj('cstripe_o', g_box(2.37, 0.10, 0.74), mat_toon('#f28c28', rough=0.35), (0, 0.72, 0), parent=_cnt)
obj('cstripe_g', g_box(2.37, 0.08, 0.74), mat_toon('#1c8c58', rough=0.35), (0, 0.61, 0), parent=_cnt)
obj('ctop', g_rbox(2.48, 0.07, 0.84, r=0.018, seg=2), mat_concrete('#ebe4d6', '#cfc6b4'), (0, 0.97, 0), parent=_cnt)
_make_cash_register(_cnt, loc=(-0.62, 1.005, -0.05), ry=0.22)
# Small snack display jar + glowing warm lamp
obj('cjar', g_cyl(0.09, 0.09, 0.22, 14), mat_glass_reflective('#e8f6ff'), (0.76, 1.11, 0.10), parent=_cnt, smooth=True)
obj('cjar_cap', g_cyl(0.096, 0.096, 0.04, 14), mat_car_paint('#cc362b'), (0.76, 1.24, 0.10), parent=_cnt)

# Hero animated 3D Corner Store props: scanned ticket, flipping JACKPOT slip, 4 shaking claim forms, cash rain!
PROP['cs_ticket'] = _make_paper_card(CS_G, 'cs_tkt', 'lotto_ticket', 0.34, 0.48, loc=(-1.20, 1.25, -1.42), emit_s=0.95)
PROP['cs_slip'] = _make_paper_card(CS_G, 'cs_slp', 'jackpot_slip', 0.48, 0.64, loc=(1.55, 1.56, -1.52), emit_s=0.40)
CS_FORMS = [_make_paper_card(CS_G, f'frm{i}', 'claim_form', 0.30, 0.38, loc=(0, -5, 0), emit_s=0.35) for i in range(4)]
CS_BILLS = [_make_paper_card(CS_G, f'cb{i}', 'banknote', 0.28, 0.13, loc=(0, -5, 0), emit_s=0.35, thick=0.004) for i in range(18)]

# Dramatic golden FOG_GLOW halo ring beneath JACKPOT slip (no briefcase!)
CS_CLUE = _make_halo_ring(CS_G, name='cs_clue', loc=(1.55, 1.18, -1.62),
                          glow_col='#ffd23f', emit_energy=9.5, spot_energy=105.0, scale=0.88, ring_r=0.40)
set_clue_glow(CS_CLUE, strength=0.0, visible=False)

# Streetlamps, street dressing, glowing practicals, trees, sunset clouds
for lx, has_l in ((-8.8, False), (-3.15, True), (3.45, True), (9.2, False)):
    make_streetlamp(CS_G, lx, -0.45, y=0.14, h=3.85, arm_dir=1, lit=1.45, add_light=has_l)
make_hydrant(CS_G, 0.15, -0.48, y=0.14, col='#ba251e', ry=0.15)
make_newsbox(CS_G, -2.55, -2.95, y=0.14, col='#1c8c58', label='LOTTO', ry=0.18)
make_trash_bin(CS_G, 4.15, -0.62, y=0.14)
make_bollard(CS_G, -3.75, -0.48, y=0.14)
make_bollard(CS_G, 4.85, -0.48, y=0.14)
make_planter(CS_G, 3.25, -3.45, y=0.14, w=0.82, h=0.42, seed=2)
make_bench(CS_G, 5.75, -3.05, y=0.14, ry=-0.05, w=1.64)
_no_shadow(lamp(CS_G, 1.55, 2.55, -1.25, energy=130, col=(1.0, 0.78, 0.42), r=0.32))
_no_shadow(lamp(CS_G, -1.25, 2.35, -1.10, energy=85, col=(1.0, 0.68, 0.32), r=0.28))

CS_TREES = [
    make_tree(CS_G, -7.85, -1.65, y=0.14, h=5.60, spread=2.10, seed=14, planter=True),
    make_tree(CS_G, 7.45, -1.75, y=0.14, h=5.70, spread=2.15, seed=28, planter=True),
    make_tree(CS_G, 12.6, -1.35, y=0.14, h=5.55, spread=2.10, seed=42, planter=True),
]
CS_CLOUDS = [
    make_cloud(CS_G, (-12.5, 19.8, -28.0), scale=1.65, seed=7),
    make_cloud(CS_G, (-3.6,  20.6, -27.0), scale=1.75, seed=8),
    make_cloud(CS_G, (4.8,   19.4, -29.0), scale=1.55, seed=9),
    make_cloud(CS_G, (12.2,  20.8, -28.0), scale=1.65, seed=10),
]

# ==============================================================================
# SET 4: ROLLING-ORANGE DOMINO MACHINE — MOODY INTERIOR CUTAWAY (moody_interior)
# ==============================================================================
SET_X['domino_lab'] = 300
DL = grp('set_domino_lab', (300, 0, 0))
SETS['domino_lab'] = DL
SET_LOOK['domino_lab'] = 'moody_interior'

room(
    DL, 10.0, 9.0, 3.8,
    mat_stucco('#2c3342', '#1a1e29', scale=3.0, bump=0.26),
    mat_wood('#52311a', '#2c180c', scale=2.6, axis='X', world_space=True),
    ceilcol='#1b191d', ink_trim='#3d2414', wainscot=True,
)
obj('dl_ceil_solid', g_plane(10.2, 9.2), mat_stucco('#1a1d24', '#101218', scale=2.5, bump=0.08), (0, 3.80, 0), (P2, 0, 0), DL, shadow=False)
obj('dl_rug', g_rbox(5.8, 0.018, 3.2, r=0.008, seg=1), mat_fabric('#6b2224', '#3d1214', scale=30.0), (0, 0.009, -0.8), parent=DL)
obj('dl_rug_b', g_rbox(5.3, 0.020, 2.7, r=0.006, seg=1), mat_fabric('#c99a3c', '#876420', scale=34.0), (0, 0.010, -0.8), parent=DL, shadow=False)

shelf(DL, -3.55, -4.12, rows=5, w=1.70, h=2.65)
shelf(DL, 3.55, -4.12, rows=5, w=1.70, h=2.65)
make_window_unit(DL, w=1.55, h=1.80, loc=(0.0, 2.25, -4.42), depth=0.18, frame_col='#3d2414',
                 blinds=True, blind_open=0.25, lit=0.0, interior_col='#162544', mullions=(2, 3))

# Long beveled dark-oak domino workbench (y top = 0.88)
_wb = grp('dl_bench', (0.0, 0, -0.78), parent=DL)
obj('wtop', g_rbox(5.6, 0.10, 1.55, r=0.024, seg=2), mat_wood('#7a4b28', '#472812', scale=3.0, axis='X'), (0, 0.83, 0), parent=_wb)
obj('wfelt', g_rbox(5.2, 0.014, 1.22, r=0.006, seg=1), mat_fabric('#0d3b27', '#072116', scale=38.0, rough_min=0.88, rough_max=0.98), (0, 0.887, 0), parent=_wb)
for lx in (-2.45, 0.0, 2.45):
    for lz in (-0.58, 0.58):
        obj('wleg', g_rbox(0.11, 0.80, 0.11, r=0.012, seg=1), mat_wood('#422512', '#261409'), (lx, 0.40, lz), parent=_wb)

# Glowing red LED Millisecond Timestamp Clock overhead on brushed brass gantry!
_framed_board(DL, 'dl_msclk', 'ms_clock', 2.08, 0.68, (0.0, 2.26, -1.62), frame_col='#1a1d24', emit_s=1.25, posts=True, post_h=1.18)

# Rotating decorative brass clockwork gears behind the gantry (always-on Layer F!)
_mg_br = mat_chrome('#d4a33b', rough=0.20, metallic=0.94)
DL_GEARS = []
for gx, gy, gz, gr in ((-1.75, 2.12, -2.15, 0.34), (1.75, 2.12, -2.15, 0.34), (-2.25, 1.65, -2.25, 0.22), (2.25, 1.65, -2.25, 0.22)):
    gg = grp('gear', (gx, gy, gz), parent=DL)
    obj('gring', g_torus(gr, gr * 0.14, 24, 6), _mg_br, parent=gg, smooth=True)
    obj('ghub', g_cyl(gr * 0.28, gr * 0.28, 0.05, 12), _mg_br, rot=(P2, 0, 0), parent=gg)
    for k in range(8):
        a = k * math.pi / 4.0
        obj('gt', g_box(gr * 0.22, gr * 0.16, 0.05), _mg_br, (math.cos(a) * gr * 1.12, math.sin(a) * gr * 1.12, 0), (0, 0, a), parent=gg)
    for k in range(2):
        obj('gsp', g_box(gr * 1.85, gr * 0.10, 0.03), _mg_br, rot=(0, 0, k * P2), parent=gg)
    DL_GEARS.append(gg)

# Starter oak-and-brass ramp on left side of workbench (x = -2.45 -> -1.62)
obj('ramp', g_rbox(1.02, 0.06, 0.38, r=0.012, seg=1), _mg_br, (-2.05, 1.07, -0.78), (0, 0, -0.34), parent=DL)
obj('rpost', g_rbox(0.16, 0.34, 0.36, r=0.01, seg=1), mat_wood('#4a2a14', '#2b160a'), (-2.44, 1.06, -0.78), parent=DL)

# Rolling 3D Textured Orange (animated by animate_sets via story.propsAt!)
PROP['orange_ball'] = _make_orange_fruit(DL, 'dl_roll', loc=(-2.40, 1.38, -0.78), r=0.145)

# 7 Tall Beveled Labelled 3D Dominoes pivoted at their BOTTOM edge & angled (-0.58 rad Y) so labels read crisply!
DL_DOMS = []
DL_DOM_XS = [-1.42, -0.96, -0.50, -0.04, 0.42, 0.88, 1.34]
for i, dx in enumerate(DL_DOM_XS):
    dz = -0.78 + 0.14 * math.sin(i * 0.85)
    piv = grp(f'dom_piv_{i}', (dx, 0.894, dz), (0, -0.58, 0), DL)
    obj('dbody', g_rbox(0.09, 0.58, 0.34, r=0.014, seg=2), mat_painted_metal('#18202c', rough=0.25, metallic=0.4),
        (0, 0.29, 0), parent=piv)
    dm = _mat_screen(f'dom_{i + 1}', emit_s=1.05, rough=0.25)
    # Put bright readable label on BOTH broad X faces so camera sees every domino label crisply!
    obj('dface_f', g_plane(0.32, 0.54), dm, (-0.049, 0.29, 0), (0, -P2, 0), parent=piv, shadow=False)
    obj('dface_b', g_plane(0.32, 0.54), dm, (0.049, 0.29, 0), (0, P2, 0), parent=piv, shadow=False)
    obj('dtrim', g_rbox(0.096, 0.03, 0.35, r=0.005, seg=1), _mg_br, (0, 0.57, 0), parent=piv, shadow=False)
    DL_DOMS.append(piv)

# Chrome-and-Red Quick Pick Ticket Printer at end of domino chain (x = 1.96, z = -0.76)
_pr = grp('qp_printer', (1.98, 0.894, -0.76), (0, -0.22, 0), DL)
obj('pbody', g_rbox(0.64, 0.46, 0.54, r=0.032, seg=2), mat_car_paint('#b82424', rough=0.18, coat=1.0), (0, 0.23, 0), parent=_pr)
obj('ptop', g_rbox(0.56, 0.14, 0.46, r=0.022, seg=2), mat_chrome('#dce3ea', rough=0.12, metallic=0.95), (0, 0.50, 0), parent=_pr)
obj('pbtn', g_cyl(0.085, 0.095, 0.08, 16), mat_emit('#38ff7a', s=5.5), (-0.34, 0.28, 0), (0, 0, P2), parent=_pr, shadow=False)
obj('pslot', g_box(0.36, 0.03, 0.06), mat_painted_metal('#0b0d12'), (0, 0.57, 0.08), parent=_pr)
make_text_3d('plbl', 'PRINT', mat_emit('#fff3b0', s=1.4), size=0.095, extrude=0.008, loc=(0, 0.32, 0.275), parent=_pr)
PROP['lab_ticket'] = _make_paper_card(DL, 'dl_tkt', 'lotto_ticket', 0.38, 0.54, loc=(1.98, 1.56, -0.70), rot=(0, -0.22, 0), emit_s=1.45)

DL_CLUE = _make_halo_ring(DL, name='dl_clue', loc=(1.98, 1.46, -0.70),
                          glow_col='#ffd23f', emit_energy=9.5, spot_energy=110.0, scale=0.76, ring_r=0.34)
set_clue_glow(DL_CLUE, strength=0.0, visible=False)

# Floating glowing golden dust motes in the warm spotlight cone!
DL_MOTES = [obj(f'mote{i}', g_sphere(0.018 + (i % 3) * 0.008, 8, 6), mat_emit('#ffe58f', s=4.0),
                (-2.4 + i * 0.32, 1.2 + (i % 4) * 0.42, -0.6 + ((i * 7) % 5 - 2) * 0.28),
                parent=DL, shadow=False) for i in range(16)]

# Warm dramatic spotlight lamps leaving rich moody dark corners
_no_shadow(lamp(DL, -1.2, 2.85, 0.15, energy=68, col=(1.0, 0.78, 0.44), r=0.45))
_no_shadow(lamp(DL, 1.6, 2.75, 0.15, energy=78, col=(1.0, 0.84, 0.52), r=0.45))
_no_shadow(lamp(DL, 0.0, 2.40, 2.25, energy=36, col=(0.55, 0.72, 1.0), r=0.65))

# ==============================================================================
# SET 5: GRAND PRESS-CONFERENCE PLAZA FINALE (golden_hour spectacle!)
# ==============================================================================
SET_X['plaza'] = 400
PL = grp('set_plaza', (400, 0, 0))
SETS['plaza'] = PL
SET_LOOK['plaza'] = 'golden_hour'

make_road(PL, length=64.0, width=12.0, z_center=6.8, double_yellow=True, yellow_z=4.4)
make_sidewalk(PL, x0=-28.0, x1=28.0, z_center=-1.2, width=5.6, height=0.14, curb_side=1,
              paver_c1='#c27e5d', paver_c2='#8a4f36', paver_c3='#d99d7a', pattern='herringbone', scale=4.0)
obj('pl_far_gnd', g_plane(92, 48), mat_asphalt('#26282e', '#363940'), (0, -0.02, -16), (-P2, 0, 0), PL, shadow=False)

_PL_BLDGS = [
    (-11.4, 4.8, 3, '#73322d', '#4c1e1b', '#1d2938', ('#244666', _CR), ('STATE', 'BANK'), 'EST. 1924', '#182636', 'other', None, 31),
    (-6.2,  5.0, 3, '#a67b49', '#75532f', '#1a3828', ('#1b7a46', _CR), ('GARDEN', 'STATE HALL'), 'NEW JERSEY', '#143322', 'bookshop', 'NJ', 32),
    (0.0,   6.4, 3, '#9c4632', '#692a1c', '#182848', ('#c88a00', _CR), ('NJ LOTTERY', 'HEADQUARTERS'), 'TRENTON · PRESS', '#162542', 'cafe', 'WIN', 33),
    (6.2,   5.0, 3, '#4e606b', '#324049', '#1d2938', ('#9e2622', _CR), ('CITIZEN', 'PRESS'), 'LIVE NEWS', '#2e1818', 'bookshop', 'LIVE', 34),
    (11.4,  4.8, 3, '#a85a3a', '#703822', '#1d322b', ('#1f5c3e', _CR), ('CIVIC', 'PLAZA'), 'MAIN AVE', '#173028', 'other', None, 35),
]
for (bx, bw, bfl, c1, c2, scol, awc, stxt, ssub, sbg, disp, blt, bsd) in _PL_BLDGS:
    make_building(
        PL, bx, -6.45, w=bw, d=4.3, floors=bfl,
        brick_c1=c1, brick_c2=c2, mortar=_MORT, trim_col=_TRIM, frame_col=_FRM,
        store_col=scol, awning_cols=awc, sign_text=stxt, sign_sub=ssub,
        sign_bg=sbg, sign_fg='#faf0d7', sign_border=_GOLD, display=disp, blade_text=blt,
        seed=bsd, lit=1.40,
    )

# Red carpet runner + sweeping raised press-conference stage deck (y = 0.28)
obj('stage', g_rbox(7.2, 0.14, 3.0, r=0.02, seg=2), mat_concrete('#dfd6c5', '#bfb4a0'), (0, 0.21, -2.0), parent=PL)
obj('carpet', g_rbox(6.6, 0.02, 5.2, r=0.008, seg=1), mat_fabric('#a61c24', '#6b0f14', scale=26.0), (0, 0.15, 0.2), parent=PL)
obj('carpet_s', g_rbox(6.8, 0.022, 2.7, r=0.008, seg=1), mat_fabric('#b82029', '#751117', scale=26.0), (0, 0.29, -2.0), parent=PL, shadow=False)

# Brass stanchions & velvet rope bordering press area (gorgeous FG parallax!)
_m_brs = mat_chrome('#e5ba45', rough=0.14, metallic=0.96)
_m_rope = mat_fabric('#a61c24', '#5c0c10', scale=20.0)
for sx in (-3.1, -1.6, 1.6, 3.1):
    obj('stb', g_cyl(0.14, 0.15, 0.04, 16), _m_brs, (sx, 0.16, 0.65), parent=PL)
    obj('stp', g_cyl(0.024, 0.024, 0.88, 12), _m_brs, (sx, 0.60, 0.65), parent=PL)
    obj('stk', g_sphere(0.048, 12, 8), _m_brs, (sx, 1.06, 0.65), parent=PL, smooth=True)
for x0_, x1_ in ((-3.1, -1.6), (1.6, 3.1)):
    pts = [(x0_ + (x1_ - x0_) * t, 0.96 - 0.18 * math.sin(t * math.pi), 0.65) for t in [k / 10.0 for k in range(11)]]
    obj('rope', g_tube(pts, 0.022, 8), _m_rope, parent=PL, smooth=True)

# Overhead golden press truss arch + ironic BEST $5 EVER RETURNED banner + 3 WEEKS coworkers sign!
for px in (-2.95, 2.95):
    obj('truss_p', g_cyl(0.065, 0.075, 3.35, 12), _m_brs, (px, 1.95, -3.20), parent=PL)
_framed_board(PL, 'pl_best5', 'sign_best5', 4.65, 1.12, (0.0, 3.35, -3.12), frame_col='#c88a00', emit_s=0.40)
PROP['pl_3wks'] = _framed_board(PL, 'pl_cowork', 'sign_3weeks', 2.25, 0.72, (-2.35, 2.18, -2.55),
                                rot=(0, 0.22, 0), frame_col='#1e4030', emit_s=0.38, posts=True, post_h=1.55)

# GIANT CEREMONIAL $315,300,000 CHECK on tall polished mahogany easel (raised clear above shoulders!)
_chk = grp('pl_check_grp', (1.92, 1.84, -2.55), (0, -0.22, 0), PL)
_framed_board(_chk, 'giant_chk', 'giant_check', 2.75, 1.22, (0, 0.16, 0), frame_col='#156b38', emit_s=0.34)
for ex in (-0.85, 0.85):
    obj('eleg', g_rbox(0.07, 2.15, 0.07, r=0.01, seg=1), mat_wood('#5a321a', '#30190c'), (ex, -0.62, -0.10), (-0.10, 0, 0), parent=_chk)
PROP['giant_check'] = _chk

# Speaker's podium + bouquet of 5 broadcast microphones + glowing $5 OJ bottle on top!
_pod = grp('podium', (0.0, 0.28, -1.18), parent=PL)
obj('pcol', g_rbox(0.68, 1.06, 0.48, r=0.025, seg=2), mat_wood('#5e361c', '#331b0c', scale=3.5), (0, 0.53, 0), parent=_pod)
obj('ptop', g_rbox(0.84, 0.07, 0.58, r=0.018, seg=2), mat_wood('#7a4826', '#472814'), (0, 1.08, 0.02), (0.14, 0, 0), parent=_pod)
obj('pseal', g_cyl(0.16, 0.16, 0.024, 20), _m_brs, (0, 0.68, 0.245), (P2, 0, 0), parent=_pod, smooth=True)
for i, mx in enumerate((-0.24, -0.12, 0.0, 0.12, 0.24)):
    ang = (i - 2) * 0.14
    obj('mstem', g_cyl(0.008, 0.008, 0.24, 6), mat_chrome('#dce3ea'), (mx, 1.20, 0.04), (-0.28, 0, -ang), parent=_pod)
    obj('mhead', g_sphere(0.028, 8, 6), mat_painted_metal(['#222222', '#1d5fa7', '#c9342b', '#1b7a46', '#e09f3e'][i]),
        (mx + math.sin(ang) * 0.03, 1.32, 0.0), parent=_pod, smooth=True)
_make_oj_bottle(_pod, 'pl_pod_oj', loc=(0.30, 1.11, 0.10), scale=0.68, glow=0.35)

# Broadcast TV Camera on tripod (foreground far-left parallax, clear of coworkers!)
_tv = grp('tv_cam', (-3.75, 0.14, 1.75), (0, 0.65, 0), PL)
for a in (0.0, 2.09, 4.18):
    obj('tleg', g_cyl(0.018, 0.014, 1.48, 8), mat_painted_metal('#1f242c'),
        (math.cos(a) * 0.28, 0.68, math.sin(a) * 0.28), (math.sin(a) * 0.34, 0, -math.cos(a) * 0.34), parent=_tv)
obj('tbody', g_rbox(0.28, 0.26, 0.54, r=0.025, seg=2), mat_painted_metal('#252b34', rough=0.25, metallic=0.6), (0, 1.48, 0), parent=_tv)
obj('tlens', g_cyl(0.095, 0.075, 0.26, 16), mat_chrome('#1c2026', rough=0.14, metallic=0.88), (0, 1.48, -0.34), (P2, 0, 0), parent=_tv, smooth=True)
obj('trec', g_sphere(0.026, 8, 6), mat_emit('#ff2626', s=9.0), (0.09, 1.63, -0.18), parent=_tv, shadow=False)
PL_FLASH = obj('tflash', g_sphere(0.08, 10, 8), mat_emit('#ffffff', s=0.0), (0, 1.68, -0.26), parent=_tv, shadow=False)

# 28 Raining 3D $100 Banknotes + 24 Spinning Metallic 3D Confetti Cards!
PL_BILLS = [_make_paper_card(PL, f'pbill{i}', 'banknote', 0.30, 0.14, loc=(0, 3.0, 0), emit_s=0.32, thick=0.004) for i in range(28)]
_conf_cols = ('#ffd23f', '#ff8c14', '#2ec4b6', '#ff4d6d', '#80ed99', '#4cc9f0')
PL_CONF = [obj(f'conf{i}', g_box(0.09, 0.055, 0.006), mat_emit(_conf_cols[i % len(_conf_cols)], s=1.6),
               (0, 3.0, 0), parent=PL, shadow=False) for i in range(24)]

PL_CLUE = _make_halo_ring(PL, name='pl_clue', loc=(0.0, 0.30, -1.62),
                          glow_col='#ffd24c', emit_energy=9.5, spot_energy=140.0, scale=1.05, ring_r=0.48)
set_clue_glow(PL_CLUE, strength=0.0, visible=False)

# Flanking plaza streetlamps, planters, trees, sunset clouds, warm stage lights
for lx, has_l in ((-5.8, False), (-3.85, True), (3.85, True), (5.8, False)):
    make_streetlamp(PL, lx, 0.65, y=0.14, h=4.05, arm_dir=1, lit=1.5, add_light=has_l)
for px in (-3.65, 3.65):
    make_planter(PL, px, -2.55, y=0.14, w=0.88, h=0.46, seed=int(abs(px)))
PL_TREES = [
    make_tree(PL, -7.2, -1.25, y=0.14, h=5.85, spread=2.25, seed=19, planter=True),
    make_tree(PL, 7.2, -1.25, y=0.14, h=5.85, spread=2.25, seed=31, planter=True),
]
PL_CLOUDS = [
    make_cloud(PL, (-12.0, 20.0, -28.0), scale=1.70, seed=12),
    make_cloud(PL, (-2.8,  21.0, -27.0), scale=1.80, seed=13),
    make_cloud(PL, (5.6,   19.6, -29.0), scale=1.60, seed=14),
    make_cloud(PL, (13.0,  20.6, -28.0), scale=1.65, seed=15),
]
# Festive Celyxi-style triangular bunting flags draped across the plaza arch
_bunt_cols = ('#e63946', '#ffd166', '#2a9d8f', '#4cc9f0', '#ff8c14')
for _bi in range(17):
    _bu = _bi / 16.0
    _bx = -3.8 + _bu * 7.6
    _by = 2.72 - 0.34 * math.sin(_bu * math.pi)
    obj(f'bunt_{_bi}', g_cone(0.14, 0.28, 3), mat_fabric(_bunt_cols[_bi % len(_bunt_cols)], '#33221a', scale=20.0),
        (_bx, _by, -2.95), (math.pi, 0, 0), parent=PL, shadow=False)

# Animated 3D soaring birds with flapping wings across ShopRite & Plaza skies (Rule #49: living world!)
def _make_bird(parent, loc):
    bg = grp('bird', loc, parent=parent)
    bm = mat_toon('#252932', rough=0.55)
    obj('bb', g_rbox(0.18, 0.06, 0.08, r=0.02, seg=1), bm, parent=bg, shadow=False)
    wl = obj('wl', g_box(0.08, 0.02, 0.24), bm, (0, 0.02, 0.14), parent=bg, shadow=False)
    wr = obj('wr', g_box(0.08, 0.02, 0.24), bm, (0, 0.02, -0.14), parent=bg, shadow=False)
    return (bg, wl, wr)

SR_BIRDS = [_make_bird(SR, (-8.0 + i * 3.8, 7.6 + (i % 2) * 1.4, -10.5 - i * 1.2)) for i in range(4)]
PL_BIRDS = [_make_bird(PL, (-7.0 + i * 3.6, 8.2 + (i % 2) * 1.3, -11.0 - i * 1.0)) for i in range(4)]

_no_shadow(lamp(PL, 0.0, 3.45, 1.65, energy=72, col=(1.0, 0.85, 0.54), r=0.75))
_no_shadow(lamp(PL, 1.9, 2.85, 1.15, energy=45, col=(1.0, 0.90, 0.66), r=0.65))

# ==============================================================================
# PER-FRAME WORLD ANIMATION (Layers E + F always alive on every single frame!)
# ==============================================================================
def animate_sets(f, setname, props=None):
    P = props or {}
    t = f / 30.0

    if setname == 'shoprite':
        for i, c in enumerate(SR_CLOUDS):
            bx = (-14.0, -5.2, 2.6, 10.5, -9.0)[i]
            c.location = (bx + ((f * 0.014 + i * 3.0) % 30.0) - 6.0, c.location[1], c.location[2])
        for i, (bg, wl, wr) in enumerate(SR_BIRDS):
            bg.location = (-12.0 + ((t * (1.8 + i * 0.25) + i * 5.2) % 26.0), 7.6 + (i % 2) * 1.3 + 0.35 * math.sin(t * 2.2 + i), -10.5 - i * 1.1)
            fl = 0.55 * math.sin(t * 9.5 + i * 1.9)
            wl.rotation_euler = (fl, 0, 0); wr.rotation_euler = (-fl, 0, 0)
        for i, tr in enumerate(SR_TREES):
            tr.rotation_euler = (0.011 * math.sin(f * 0.055 + i), 0.0, 0.013 * math.sin(f * 0.044 + i * 1.6))
        # Passing orange sedan cruising along far road lane (Layer F!)
        px = -20.0 + ((f * 0.16) % 42.0)
        SR_PASS_CAR.location = (px, 0.0, 7.45)
        for w in SR_PASS_W:
            w.rotation_euler = (f * 0.25, 0, 0)
        # Orbiting gold coins during "flipping 28 heads in a row" beat
        c_show = float(P.get('sr_coins', 0.0))
        for i, co in enumerate(SR_COINS):
            show(co, c_show > 0.01)
            if c_show > 0.01:
                ang = t * 2.8 + i * (math.pi * 2.0 / 6.0)
                co.location = (3.85 + math.cos(ang) * 0.88, 2.05 + 0.24 * math.sin(t * 4.5 + i), -1.45 + math.sin(ang) * 0.35)
                co.rotation_euler = (t * 9.0 + i * 0.9, ang, 0.25 * math.sin(t * 5.0 + i))
                co.scale = (c_show,) * 3
        # Hook cash burst (frames ~100-239)
        b_amt = float(P.get('sr_bills', 0.0))
        for i, bl in enumerate(SR_BILLS):
            show(bl, b_amt > 0.01)
            if b_amt > 0.01:
                ph = ((t * 0.55 + i * 0.19) % 1.0)
                rx = ((i * 73) % 100) / 100.0 - 0.5
                rz = ((i * 41) % 100) / 100.0 - 0.5
                bl.location = (rx * 4.2 + 0.35 * math.sin(t * 3.4 + i), 3.9 - ph * 3.5, -1.6 + rz * 2.2)
                bl.rotation_euler = (t * 2.6 + i, t * 1.9 + i * 0.7, 0.8 * math.sin(t * 3.8 + i))
        cg = float(P.get('sr_clue', 0.0))
        set_clue_glow(SR_CLUE, strength=cg, visible=(cg > 0.01), frame=f)

    elif setname == 'kitchen':
        # Ticking kitchen wall clock
        mins = 12.0 + t * 0.8
        KT_MH.rotation_euler = (0, 0, -(mins / 60.0) * 2.0 * math.pi)
        KT_HH.rotation_euler = (0, 0, -((10.0 + mins / 60.0) * math.pi / 6.0))
        # Rising 3D coffee steam puffs
        for i, st in enumerate(KT_STEAM):
            ph = (t * 0.65 + i * 0.25) % 1.0
            st.location = (0.95 + 0.045 * math.sin(t * 3.0 + i * 1.7), 1.05 + ph * 0.52, 0.25 + 0.03 * math.cos(t * 2.5 + i))
            sc = max(0.05, math.sin(ph * math.pi) * (0.7 + 0.6 * ph))
            st.scale = (sc, sc, sc)
        # Spinning submarine hatch crank wheel
        KT_WHEEL.rotation_euler = (0, 0, float(P.get('hatch_spin', t * 3.2)))

    elif setname == 'corner_store':
        for i, c in enumerate(CS_CLOUDS):
            bx = (-12.5, -3.6, 4.8, 12.2)[i]
            c.location = (bx + ((f * 0.014 + i * 4.0) % 28.0) - 5.0, c.location[1], c.location[2])
        for i, tr in enumerate(CS_TREES):
            tr.rotation_euler = (0.012 * math.sin(f * 0.05 + i), 0.0, 0.014 * math.sin(f * 0.042 + i * 1.4))
        CS_PASS_CAR.location = (22.0 - ((f * 0.18) % 44.0), 0.0, 7.45)
        # Drifting soap bubbles off washed car
        for i, b in enumerate(CS_BUBBLES):
            ph = (t * 0.42 + i * 0.17) % 1.0
            b.location = (-5.7 + (i % 5) * 0.58 + 0.18 * math.sin(t * 2.6 + i),
                          0.55 + ph * 2.4,
                          0.62 + (i % 3) * 0.35 + 0.12 * math.cos(t * 2.2 + i))
            sc = 0.65 + 0.45 * math.sin(ph * math.pi)
            b.scale = (sc, sc, sc)
        # Scanner screens toggle
        sz = float(P.get('show_zero', 1.0))
        ss = float(P.get('show_see', 0.0))
        show(PROP['scan_zero'], sz > 0.5)
        show(PROP['scan_see'], ss > 0.5)
        # 4 shaking claim forms
        fa = float(P.get('cs_forms', 0.0))
        for i, fm in enumerate(CS_FORMS):
            show(fm, fa > 0.01)
            if fa > 0.01:
                vis = clamp((fa * 4.0) - i, 0.0, 1.0)
                show(fm, vis > 0.02)
                jit_x = 0.045 * math.sin(f * 1.8 + i * 2.1)
                jit_r = 0.22 * math.sin(f * 2.1 + i * 1.7)
                fm.location = (0.72 + i * 0.42 + jit_x, 1.24 + 0.12 * math.sin(t * 4.0 + i), -1.16 + (i % 2) * 0.16)
                fm.rotation_euler = (0.12, -0.15, jit_r)
                fm.scale = (max(vis, 0.01),) * 3
        # Golden JACKPOT cash burst
        ba = float(P.get('cs_bills', 0.0))
        for i, bl in enumerate(CS_BILLS):
            show(bl, ba > 0.01)
            if ba > 0.01:
                ph = ((t * 0.52 + i * 0.16) % 1.0)
                rx = ((i * 67) % 100) / 100.0 - 0.5
                rz = ((i * 37) % 100) / 100.0 - 0.5
                bl.location = (1.45 + rx * 3.8 + 0.32 * math.sin(t * 3.5 + i), 3.85 - ph * 3.3, -1.5 + rz * 2.0)
                bl.rotation_euler = (t * 2.8 + i, t * 2.1 + i * 0.6, 0.9 * math.sin(t * 3.6 + i))
        cg = float(P.get('cs_clue', 0.0))
        set_clue_glow(CS_CLUE, strength=cg, visible=(cg > 0.01), frame=f)

    elif setname == 'domino_lab':
        for i, gg in enumerate(DL_GEARS):
            sgn = 1.0 if i % 2 == 0 else -1.0
            gg.rotation_euler = (0, 0, sgn * t * (0.9 + 0.25 * (i // 2)))
        for i, mt in enumerate(DL_MOTES):
            mt.location = (-2.4 + i * 0.32 + 0.16 * math.sin(t * 1.4 + i),
                           1.15 + ((t * 0.18 + i * 0.23) % 1.0) * 1.65,
                           -0.55 + 0.28 * math.cos(t * 1.2 + i * 1.3))
        # Sequential domino cascade driven by normalized progress P['dom_prog'] in [0..1]
        prog = float(P.get('dom_prog', 0.0))
        for i, dp in enumerate(DL_DOMS):
            u = clamp((prog - i * 0.115) / 0.16, 0.0, 1.0)
            ease_u = u * u * (3.0 - 2.0 * u)
            max_tilt = 1.24 if i < 6 else 1.06
            dp.rotation_euler = (0.0, -0.58, -ease_u * max_tilt)
        cg = float(P.get('dl_clue', 0.0))
        set_clue_glow(DL_CLUE, strength=cg, visible=(cg > 0.01), frame=f)

    elif setname == 'plaza':
        for i, c in enumerate(PL_CLOUDS):
            bx = (-12.0, -2.8, 5.6, 13.0)[i]
            c.location = (bx + ((f * 0.015 + i * 4.0) % 28.0) - 5.0, c.location[1], c.location[2])
        for i, (bg, wl, wr) in enumerate(PL_BIRDS):
            bg.location = (12.0 - ((t * (1.7 + i * 0.22) + i * 5.0) % 26.0), 8.2 + (i % 2) * 1.2 + 0.30 * math.sin(t * 2.1 + i), -11.0 - i * 1.0)
            fl = 0.55 * math.sin(t * 9.0 + i * 1.7)
            wl.rotation_euler = (fl, 0, 0); wr.rotation_euler = (-fl, 0, 0)
        for i, tr in enumerate(PL_TREES):
            tr.rotation_euler = (0.012 * math.sin(f * 0.05 + i), 0.0, 0.014 * math.sin(f * 0.04 + i * 1.7))
        # Continuous celebratory raining $100 banknotes + tumbling metallic confetti!
        for i, bl in enumerate(PL_BILLS):
            ph = (t * (0.34 + (i % 4) * 0.06) + i * 0.13) % 1.0
            rx = ((i * 83) % 100) / 100.0 - 0.5
            rz = ((i * 53) % 100) / 100.0 - 0.5
            bl.location = (rx * 6.8 + 0.42 * math.sin(t * 2.8 + i), 4.6 - ph * 4.3, -1.3 + rz * 3.6)
            bl.rotation_euler = (t * 2.4 + i, t * 1.7 + i * 0.8, 0.85 * math.sin(t * 3.2 + i))
        for i, cf in enumerate(PL_CONF):
            ph = (t * (0.42 + (i % 5) * 0.07) + i * 0.11) % 1.0
            rx = ((i * 97) % 100) / 100.0 - 0.5
            rz = ((i * 61) % 100) / 100.0 - 0.5
            cf.location = (rx * 6.4 + 0.36 * math.cos(t * 3.4 + i), 4.8 - ph * 4.4, -1.2 + rz * 3.4)
            cf.rotation_euler = (t * 5.2 + i, t * 4.1 + i * 0.5, t * 3.7)
        # Subtle literal camera-bulb flash glint on photographer shutter cue
        fl_e = float(P.get('cam_flash', 0.0))
        if PL_FLASH.active_material:
            em = PL_FLASH.active_material.node_tree.nodes.get('Principled BSDF')
            if em and 'Emission Strength' in em.inputs:
                em.inputs['Emission Strength'].default_value = fl_e * 28.0
        cg = float(P.get('pl_clue', 0.95))
        set_clue_glow(PL_CLUE, strength=cg, visible=(cg > 0.01), frame=f)
