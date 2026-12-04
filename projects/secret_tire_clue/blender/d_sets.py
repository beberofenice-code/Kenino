# Blender stage, part 4 (project "secret_tire_clue"): "The Secret Tire Clue" (12s, 24fps, 288 frames).
# Uses the upgraded Blender 4.2+ EEVEE Next procedural PBR library, AO contact shadows,
# hybrid Nishita/gradient sky with real-time morning_crisp -> golden_hour -> dimmed amber reveal
# transitions, AgX - Medium High Contrast, Compositor FOG_GLOW bloom, and subtle Camera DOF.
#
# Hero props built specifically for this story:
#  - Glossy teal retro sedan parallel-parked at (-1.65, 0.0, 1.05), ry = +P2
#    -> camera-facing front wheel center at (-0.23, 0.34, 1.915), outer face at z = 2.025
#  - White chalk mark arc on the front rubber tire that fades away as the driver scrubs + 3D chalk dust puffs
#  - Small vivid RED tire valve stem locked exactly at 3:00 on the front wheel + pulsing amber FOG_GLOW halo
#    + luminous 3:00 clock-overlay ring & focused warm amber reveal spotlight
#  - Vintage sidewalk parking meter with animated red EXPIRED flag that flips up at golden hour
#  - Animated close-up 3D spiral notebook cutaway with hinged cover, left "TIRE LOG" page, and right
#    3:00 clock-face diagram with animated red pointer snapping onto 3:00
#  - Five fanned bright yellow parking tickets ($75 FINE) tucked under the articulated windshield wiper blade

SETS = {}
SET_X = {}
SET_LOOK = {}
PROP = {}

S.render.fps = 24

# Fast clean CPU EEVEE Next tuning (keeps exact requested --samples 16-24 TAA, real ShaderNodeAmbientOcclusion
# contact shadows with 1 jittered AO ray/sample -> 16-24 converged AO samples/px, crisp directional SUN shadows,
# glossy World Nishita/gradient reflections, AgX - Medium High Contrast, DOF, and Compositor FOG_GLOW!).
FAST_CPU = arg('--fast-cpu', '1') not in ('0', 'false', 'False', 'no')

# ======================= SMOOTH LIGHTING TRANSITION HELPER =======================
def _lerp_num(a, b, t):
    return a + (b - a) * t

def _lerp_seq(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(len(a)))

def _hex_to_srgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))

def _lerp_hex(h1, h2, t):
    c1, c2 = _hex_to_srgb(h1), _hex_to_srgb(h2)
    r = int(round(c1[0] + (c2[0] - c1[0]) * t))
    g = int(round(c1[1] + (c2[1] - c1[1]) * t))
    b = int(round(c1[2] + (c2[2] - c1[2]) * t))
    return f'#{max(0,min(255,r)):02x}{max(0,min(255,g)):02x}{max(0,min(255,b)):02x}'

def _sample_stops(stops, pos):
    if pos <= stops[0][0]:
        return stops[0][1]
    if pos >= stops[-1][0]:
        return stops[-1][1]
    for (p0, c0), (p1, c1) in zip(stops, stops[1:]):
        if p0 <= pos <= p1:
            u = (pos - p0) / max(1e-5, p1 - p0)
            return _lerp_hex(c0, c1, u)
    return stops[-1][1]

def build_blended_mood(golden_t=0.0, dim_t=0.0):
    """Smoothly interpolate morning_crisp -> golden_hour (golden_t in 0..1),
    then optionally dim the street (dim_t in 0..1) so the warm amber valve-stem glow pops!
    """
    t = max(0.0, min(1.0, float(golden_t)))
    d = max(0.0, min(1.0, float(dim_t)))
    A = LIGHTING_PRESETS['morning_crisp']
    B = LIGHTING_PRESETS['golden_hour']
    sample_pos = (0.00, 0.32, 0.56, 0.78, 1.00)
    stops = [(p, _lerp_hex(_sample_stops(A['sky_stops'], p), _sample_stops(B['sky_stops'], p), t)) for p in sample_pos]
    cfg = {'preset': 'golden_hour' if t > 0.5 else 'morning_crisp', 'sky_stops': stops}
    for k in (
        'nishita_elev', 'nishita_rot', 'air', 'dust', 'ozone', 'nishita_scale', 'gradient_mix',
        'cam_strength', 'gi_strength', 'wisp_strength', 'z_max',
        'sun_energy', 'sun_angle', 'sun_elev', 'sun_azim',
        'fill_energy', 'fill_size', 'rim_energy', 'rim_size',
        'practical_scale', 'headlight_scale', 'window_glow_scale',
        'glass_sky_boost', 'cloud_emit', 'exposure', 'glare_threshold', 'glare_mix',
        'card_lit_mix', 'card_emit_gain',
    ):
        cfg[k] = _lerp_num(A[k], B[k], t)
    for k in ('sun_color', 'fill_color', 'fill_offset', 'rim_color', 'rim_offset', 'lift', 'gamma', 'gain', 'card_tint'):
        cfg[k] = _lerp_seq(A[k], B[k], t)
    for k in ('wisp_col', 'glass_sky_col', 'cloud_col', 'cloud_tint'):
        cfg[k] = _lerp_hex(A[k], B[k], t)
    cfg['glare_size'] = int(round(_lerp_num(A['glare_size'], B['glare_size'], t)))

    if d > 1e-4:
        # Dramatic subtle dimming during Beat 3 valve-stem clue reveal while boosting FOG_GLOW bloom!
        cfg['sun_energy'] *= (1.0 - 0.64 * d)
        cfg['gi_strength'] *= (1.0 - 0.62 * d)
        cfg['fill_energy'] *= (1.0 - 0.50 * d)
        cfg['cam_strength'] *= (1.0 - 0.42 * d)
        cfg['exposure'] -= 0.24 * d
        cfg['glare_threshold'] = _lerp_num(cfg['glare_threshold'], 1.05, d)
        cfg['glare_mix'] = _lerp_num(cfg['glare_mix'], -0.04, d)
        cfg['glare_size'] = 8
        cfg['practical_scale'] *= (1.0 + 0.35 * d)
    return cfg

# ======================= SUNLIT RED-BRICK URBAN STREET =======================
SET_X['street'] = 0
ST = grp('set_street', (0, 0, 0))
SETS['street'] = ST
SET_LOOK['street'] = 'morning_crisp'

# Weathered asphalt road with double-yellow center lines, storm grates & manholes
make_road(ST, length=52.0, width=12.6, z_center=5.75, double_yellow=True, yellow_z=3.45, crosswalk_x=-11.8)

# Wide interlocking herringbone brick paver sidewalk + segmented beveled concrete curbstones
make_sidewalk(ST, x0=-24.0, x1=24.0, z_center=-2.10, width=3.60, height=0.14, curb_side=1,
              paver_c1='#b06249', paver_c2='#7f4332', paver_c3='#c98462', pattern='herringbone', scale=4.4)
obj('far_ground', g_plane(72, 36), mat_asphalt('#2c2e33', '#3d4046'), (0, -0.02, -15), (-P2, 0, 0), ST, shadow=False)

# Dense stepped multi-story PBR brick buildings (front facade at z = -3.90)
_MORT = '#cfc5b5'
_TRIM = '#dcd3c2'
_FRM  = '#f2ece0'
_GOLD = '#dba944'
_CR   = '#f4ecde'
_BLDG_SPECS = [
    (-11.75, 4.6, 3, '#a67b49', '#75532f', _MORT, _TRIM, _FRM, '#1d2938', ('#244666', _CR), ('OAK ST.', 'PRESS'), 'EST. 1938', '#182636', '#faf0d7', _GOLD, 'bookshop', None, 2),
    (-7.05,  4.6, 3, '#73322d', '#4c1e1b', _MORT, _TRIM, _FRM, '#331d1c', ('#9e2622', _CR), ('CORNER', 'DINER'), 'OPEN 24H', '#331d1c', '#faf0d7', _GOLD, 'cafe', 'EAT', 3),
    (-2.35,  4.6, 2, '#9e4531', '#6b2c1e', _MORT, _TRIM, _FRM, '#1d322b', ('#9e2622', _CR), ("MARLOWE'S", 'BAKERY'), 'FRESH DAILY', '#173028', '#faf0d7', _GOLD, 'bakery', 'CAFE', 4),
    (2.35,   4.6, 2, '#a8653c', '#744022', _MORT, _TRIM, _FRM, '#1d2938', ('#1f5c3e', _CR), ('BELL & CO.', 'BOOKS'), 'RARE & USED', '#182636', '#faf0d7', _GOLD, 'bookshop', 'BOOKS', 5),
    (7.05,   4.6, 3, '#4e606b', '#324049', _MORT, _TRIM, _FRM, '#1d2938', ('#244666', _CR), ('METRO', 'WATCH'), 'REPAIR', '#182636', '#faf0d7', _GOLD, 'other', None, 6),
    (11.75,  4.6, 3, '#9e4531', '#6b2c1e', _MORT, _TRIM, _FRM, '#331d1c', ('#9e2622', _CR), ('CITY', 'HARDWARE'), 'TOOLS', '#331d1c', '#faf0d7', _GOLD, 'other', None, 7),
]
for (bx, bw, bfl, c1, c2, mort, trim, fcol, scol, awc, stxt, ssub, sbg, sfg, sbd, disp, blt, bsd) in _BLDG_SPECS:
    if FAST_CPU and abs(bx) > 9.0:
        continue   # >9m off-center buildings never enter the 9:16 frustum or cast visible shadows
    make_building(
        ST, bx, -6.05, w=bw, d=4.3, floors=bfl,
        brick_c1=c1, brick_c2=c2, mortar=mort, trim_col=trim, frame_col=fcol,
        store_col=scol, awning_cols=awc, sign_text=stxt, sign_sub=ssub,
        sign_bg=sbg, sign_fg=sfg, sign_border=sbd, display=disp, blade_text=blt,
        seed=bsd, lit=1.0,
    )

# ----------------------- HERO GLOSSY PARKED RETRO SEDAN -----------------------
# Parallel-parked along curb at (-1.65, 0.0, 1.05), ry = +P2 (front pointing +X right).
# Camera-facing front wheel (car-local x=-0.865, y=0.34, z=+1.42) is at WORLD (-0.23, 0.34, 1.915)!
CAR, WHEELS = make_car(
    ST, body='#196e87', roof='#f4ebd6',
    loc=(-1.65, 0.0, 1.05), ry=P2,
    style='retro', headlights=1.0, taillights=1.0, interior_col='#7a4124', plate='KNO-402', whitewall=True,
)
PROP['car'] = CAR

# Secondary parked burgundy sedan further down the block (outside 9:16 frustum; skipped under FAST_CPU)
CAR2 = None
if not FAST_CPU:
    CAR2, _ = make_car(
        ST, body='#82242a', roof='#efe5d1',
        loc=(-8.95, 0.0, 1.05), ry=P2,
        style='retro', headlights=0.8, taillights=0.9, interior_col='#3d2b22', plate='MPL-108', whitewall=True,
    )

# ----------------------- HERO FRONT WHEEL: CHALK MARK + RED 3:00 VALVE STEM -----------------------
WX, WY, WZ = -0.23, 0.34, 2.020   # exact outward camera-facing face of front wheel!

# 1) White chalk smear on upper-right tire sidewall (fades out as driver wipes, f006..f046)
CHALK_MAT = mat_fade('#f6f5f0', emit=True, emit_s=0.35)
set_alpha(CHALK_MAT, 1.0)
CHALK_GRP = grp('chalk_mark', (WX, WY, WZ + 0.008), parent=ST)
for k, (ang_deg, rr_, lw, lh) in enumerate((
    (52, 0.285, 0.068, 0.022),
    (44, 0.292, 0.082, 0.026),
    (36, 0.286, 0.075, 0.024),
    (28, 0.278, 0.064, 0.020),
    (40, 0.268, 0.072, 0.018),
    (48, 0.304, 0.056, 0.016),
)):
    a = math.radians(ang_deg)
    obj('chk', g_rbox(lw, lh, 0.012, r=0.004, seg=1), CHALK_MAT,
        (math.cos(a) * rr_, math.sin(a) * rr_, 0.002 * (k % 2)),
        (0, 0, a - P2 + 0.08 * (k - 2.5)), CHALK_GRP, shadow=False)

# 3D white chalk-dust puffs poofing off the tire while driver scrubs
CHALK_PUFFS = []
for i in range(6):
    pm = mat_fade('#f8f7f2', emit=True, emit_s=0.22)
    set_alpha(pm, 0.0)
    po = obj(f'cpuff_{i}', g_blob(0.045, 10, 8, seed=70 + i, amp=0.24), pm,
             (WX + 0.19, WY + 0.18, WZ + 0.04), parent=ST, smooth=True, shadow=False)
    po.hide_render = True
    CHALK_PUFFS.append((po, pm))

# 2) Remove the stock tiny brass valve stem on the hero front-left wheel (index 0: sx=-1, wz=+1.42)
#    so f_drive's show() cannot unhide it, and install our crisp HERO SMALL RED TIRE VALVE STEM at 3:00 (+X)!
_hero_whl = WHEELS[0]
for _ch in list(_hero_whl.children):
    if _ch.name.startswith('vstem'):
        bpy.data.objects.remove(_ch, do_unlink=True)

VALVE_X = WX + 0.168
VALVE_Y = WY           # exact horizontal 3:00!
VALVE_Z = WZ - 0.008
VALVE_GRP = grp('hero_red_valve', (VALVE_X, VALVE_Y, VALVE_Z), parent=ST)
_m_vred = bpy.data.materials.new('pbr_red_valve')
_m_vred.use_nodes = True
_vb = _m_vred.node_tree.nodes['Principled BSDF']
_vb.inputs['Base Color'].default_value = hexc('#d90f0f')
_vb.inputs['Roughness'].default_value = 0.20
_vb.inputs['Metallic'].default_value = 0.25
_vb.inputs['Coat Weight'].default_value = 1.0
_vb.inputs['Coat Roughness'].default_value = 0.05
_vb.inputs['Emission Color'].default_value = hexc('#ff1a0d')
_vb.inputs['Emission Strength'].default_value = 0.06
VALVE_EMIT_IN = _vb.inputs['Emission Strength']

_m_vcap = mat_car_paint('#e0120c', rough=0.14, metallic=0.35, coat=1.0)
_m_vnut = mat_chrome('#e5ebf0', rough=0.08)
# Chrome collar nut seated on rim lip
obj('vn_nut', g_cyl(0.017, 0.020, 0.014, 6), _m_vnut, (0, 0, 0.004), (P2, 0, 0), VALVE_GRP)
# Small red rubber/anodized valve stem pointing cleanly right (3:00) and slightly outward (+Z)
obj('vn_stem', g_cyl(0.012, 0.015, 0.048, 14), _m_vred, (0.018, 0, 0.018), (0.65, 0, -P2), VALVE_GRP, smooth=True)
# Ribbed bright red screw cap with chrome tip ring
obj('vn_cap', g_cyl(0.015, 0.015, 0.024, 10), _m_vred, (0.036, 0, 0.028), (0.65, 0, -P2), VALVE_GRP, smooth=True)
obj('vn_tip', g_sphere(0.0145, 10, 8), _m_vcap, (0.045, 0, 0.033), parent=VALVE_GRP, smooth=True, shadow=False)

# 3) Warm amber Compositor FOG_GLOW reveal halo & 3:00 clock-overlay ticks around the wheel!
GLOW_GRP = grp('valve_glow_fx', (WX, WY, WZ + 0.026), parent=ST)
_m_amb1 = mat_emit('#ffb024', s=9.5, unique=True)
_m_amb2 = mat_emit('#ffd96e', s=6.5, unique=True)
_m_amb_red = mat_emit('#ff4518', s=8.0, unique=True)
AMB1_IN = _m_amb1.node_tree.nodes['Emission'].inputs[1]
AMB2_IN = _m_amb2.node_tree.nodes['Emission'].inputs[1]
AMBR_IN = _m_amb_red.node_tree.nodes['Emission'].inputs[1]

# Tight pulsing concentric amber rings centered right on the red 3:00 valve stem!
VALVE_RING1 = obj('vr1', g_torus(0.056, 0.0070, 36, 8), _m_amb1, (0.188, 0.0, 0.012), parent=GLOW_GRP, smooth=True, shadow=False)
VALVE_RING2 = obj('vr2', g_torus(0.094, 0.0042, 36, 6), _m_amb2, (0.188, 0.0, 0.010), parent=GLOW_GRP, smooth=True, shadow=False)
# Subtle dashed/thin clock-face circle around rim + 12/3/6/9 ticks + glowing horizontal 3:00 needle!
obj('vc_ring', g_torus(0.245, 0.0032, 48, 6), _m_amb2, (0, 0, 0.004), parent=GLOW_GRP, smooth=True, shadow=False)
for _hr in range(12):
    _a = _hr * (math.pi / 6.0)
    _is_3 = (_hr == 3)
    _is_q = (_hr % 3 == 0)
    _tl = 0.044 if _is_3 else (0.028 if _is_q else 0.016)
    _tw = 0.010 if _is_3 else (0.006 if _is_q else 0.0035)
    obj('vc_tk', g_box(_tw, _tl, 0.004), _m_amb_red if _is_3 else _m_amb2,
        (math.sin(_a) * 0.245, math.cos(_a) * 0.245, 0.006), (0, 0, -_a), GLOW_GRP, shadow=False)
# Glowing "3:00" badge label tucked cleanly right of the red valve stem
make_text_3d('vc_lbl_3', '3:00', _m_amb1, size=0.062, extrude=0.003, bevel=0.001,
             loc=(0.370, 0.0, 0.012), parent=GLOW_GRP, style='display')
# Crisp tiny pointer line from hub center pointing right at the 3:00 valve stem
obj('vc_hand', g_rbox(0.115, 0.0080, 0.004, r=0.002, seg=1), _m_amb_red, (0.070, 0.0, 0.011), parent=GLOW_GRP, shadow=False)
# 6 orbiting golden sparkle diamonds around the red valve stem
VALVE_SPARKS = []
for k in range(6):
    sp = obj(f'vspk_{k}', g_octa(0.011 if k % 2 == 0 else 0.008), _m_amb2, (0.188, 0, 0.018), parent=GLOW_GRP, shadow=False)
    VALVE_SPARKS.append(sp)

# Focused warm amber spotlight highlighting the wheel & red 3:00 valve stem during Beat 3
_vsp_d = bpy.data.lights.new('valve_spot', 'SPOT')
_vsp_d.energy = 0.0
_vsp_d.color = (1.0, 0.72, 0.28)
_vsp_d.spot_size = math.radians(28.0)
_vsp_d.spot_blend = 0.55
_vsp_d.shadow_soft_size = 0.08
_vsp_d.use_shadow = False   # clean soft warm glow pool without extra shadow-map CPU cost!
VALVE_SPOT = bpy.data.objects.new('valve_spot', _vsp_d)
S.collection.objects.link(VALVE_SPOT)
aim_area_at(VALVE_SPOT, (WX + 0.16, 1.35, WZ + 1.35), (VALVE_X, VALVE_Y, VALVE_Z))
VALVE_SPOT.hide_render = True

# ----------------------- FIVE FANNED PARKING TICKETS UNDER WINDSHIELD WIPER -----------------------
# Mounted directly under CAR's front windshield wiper blade (car-local x=-0.10, y=0.985, z=0.715)
# Rotated to lie flat along the angled windshield glass (ws_ang = -0.60 rad).
TICKET_PIV = grp('ticket_fan', (-0.04, 1.005, 0.705), (-0.60, 0, 0), parent=CAR)
_m_t_pap = mat_toon('#ffe34a', rough=0.52, spec=0.25, emit='#ffda33', emit_s=0.28, ao=False)
_m_t_alt = mat_toon('#ffc524', rough=0.52, spec=0.25, emit='#ffb51a', emit_s=0.26, ao=False)
_m_t_hdr = mat_toon('#c9201a', rough=0.42, emit='#d62922', emit_s=0.20, ao=False)
_m_t_ink = mat_toon('#1c1e24', rough=0.72, ao=False)
_m_t_wht = mat_toon('#fffdf5', rough=0.45, emit='#fffdf5', emit_s=0.25, ao=False)

TICKETS = []
# Positive Z rotation tilts +Y toward -X (left); negative tilts toward +X (right) -> true outward fan!
_fan_angles = (0.48, 0.24, 0.0, -0.24, -0.48)
for k, fa in enumerate(_fan_angles):
    bx = (k - 2) * 0.130   # tops spaced ~0.21m apart (>0.145m width) -> all 5 slips 100% countable!
    tg = grp(f'ticket_{k}', (bx, 0.0, 0.018 + k * 0.007), (0.0, 0.0, fa), parent=TICKET_PIV)
    # Pivot at bottom edge (tucked under wiper blade!), body fans UP & OUT along +Y
    tw, th = 0.142, 0.340
    obj('tk_body', g_rbox(tw, th, 0.0045, r=0.004, seg=1), _m_t_pap if k % 2 == 0 else _m_t_alt,
        (0, th * 0.50, 0), parent=tg, shadow=True)
    # Bold red TICKET header strip at top of each slip
    obj('tk_hdr', g_box(tw - 0.010, 0.068, 0.0055), _m_t_hdr, (0, th - 0.044, 0.001), parent=tg, shadow=False)
    make_text_3d(f'tk_h_{k}', 'TICKET', _m_t_wht, size=0.031, extrude=0.001, bevel=0.0,
                 loc=(0, th - 0.044, 0.005), parent=tg, style='display', max_width=tw - 0.018)
    make_text_3d(f'tk_f_{k}', '$75', _m_t_hdr, size=0.048, extrude=0.001, bevel=0.0,
                 loc=(0, th * 0.58, 0.0045), parent=tg, style='display')
    for row in range(4):
        obj('tk_ln', g_box(tw * (0.74 if row != 3 else 0.48), 0.0065, 0.0015), _m_t_ink,
            (0, th * 0.40 - row * 0.028, 0.0035), parent=tg, shadow=False)
    TICKETS.append((tg, fa))
# Subtle extra glossy wiper clamp arm crossing RIGHT OVER the bottom of the 5 fanned tickets!
obj('tk_clamp', g_rbox(0.84, 0.020, 0.016, r=0.004, seg=1), mat_painted_metal('#1a1d22', rough=0.35),
    (0.0, 0.030, 0.058), (0, 0, 0.02), TICKET_PIV, shadow=False)

# ----------------------- VINTAGE PARKING METER WITH ANIMATED RED EXPIRED FLAG -----------------------
def make_parking_meter(parent, x, z, y=0.14):
    g = grp('parking_meter', (x, y, z), (0, -0.20, 0), parent)
    m_post = mat_painted_metal('#8d969e', rough=0.32, metallic=0.86)
    m_head = mat_painted_metal('#59636c', rough=0.28, metallic=0.84)
    m_face = mat_concrete('#f2ede2', '#d6cfc0', world_space=False)
    m_gl = mat_glass_reflective('#1c2a34', rough=0.02, alpha_base=0.18, alpha_edge=0.72, reflect_strength=0.28)
    obj('pm_shoe', g_cyl(0.065, 0.082, 0.07, 14), m_post, (0, 0.035, 0), parent=g, smooth=True)
    obj('pm_pole', g_cyl(0.032, 0.036, 1.08, 12), m_post, (0, 0.56, 0), parent=g, smooth=True)
    obj('pm_neck', g_rbox(0.14, 0.16, 0.11, r=0.022, seg=2), m_head, (0, 1.15, 0), parent=g, smooth=True)
    obj('pm_dome', g_cyl(0.125, 0.125, 0.11, 22), m_head, (0, 1.30, 0), (P2, 0, 0), g, smooth=True)
    obj('pm_dial', g_circle(0.095, 22), m_face, (0, 1.30, 0.052), parent=g, shadow=False)
    for k in range(7):
        a = -0.9 + k * 0.3
        obj('pm_tk', g_box(0.006, 0.022, 0.002), mat_toon('#202428', ao=False),
            (math.sin(a) * 0.068, 1.30 + math.cos(a) * 0.068, 0.054), (0, 0, -a), g, shadow=False)
    # Animated red EXPIRED flag pivoting inside the meter dome!
    flag = grp('pm_flag', (0, 1.24, 0.057), (0, 0, -1.45), g)
    obj('pm_fl_b', g_rbox(0.135, 0.062, 0.004, r=0.004, seg=1), mat_emit('#e0221c', s=0.95), (0, 0.048, 0), parent=flag, shadow=False)
    make_text_3d('pm_fl_t', 'EXPIRED', mat_toon('#ffffff', emit='#ffffff', emit_s=0.35, ao=False),
                 size=0.026, extrude=0.001, bevel=0.0, loc=(0, 0.048, 0.004), parent=flag, style='display', max_width=0.122)
    obj('pm_gl', g_circle(0.098, 22), m_gl, (0, 1.30, 0.064), parent=g, shadow=False)
    return g, flag

METER_GRP, METER_FLAG = make_parking_meter(ST, 1.28, -0.60, y=0.14)

# ----------------------- ANIMATED 3D CLOCK NOTEBOOK CUTAWAY -----------------------
# Placed cleanly above-right of the wheel so background golden-hour brick storefronts & glowing lamps
# melt into warm creamy Camera DOF bokeh while the warden's notebook flips open toward the lens!
NB_ROOT = grp('notebook_cutaway', (0.38, 1.26, 2.55), (-0.10, 0.14, -0.04), parent=ST)
_m_nb_cov = mat_fabric('#2a1d18', '#17100d', scale=46.0, rough_min=0.45, rough_max=0.68)
_m_nb_pap = mat_concrete('#faf3e2', '#e6dcc5', scale=5.0, bump=0.07, rough_min=0.76, rough_max=0.88, world_space=False)
_m_nb_ink = mat_toon('#1c2028', rough=0.62, ao=False)
_m_nb_red = mat_toon('#cc1e1a', rough=0.42, emit='#e0241e', emit_s=0.22, ao=False)
_m_nb_blu = mat_toon('#6b8eb3', rough=0.72, ao=False)
_m_nb_chr = mat_chrome('#dce3ea', rough=0.10)

# Right (fixed) side: back leather cover + paper stack + crisp 3:00 CLOCK-FACE DIAGRAM!
_pw, _ph = 0.255, 0.345
obj('nb_rcov', g_rbox(_pw + 0.024, _ph + 0.026, 0.014, r=0.006, seg=2), _m_nb_cov, (_pw * 0.5 + 0.008, 0, -0.014), parent=NB_ROOT)
obj('nb_rpag', g_rbox(_pw, _ph, 0.018, r=0.004, seg=1), _m_nb_pap, (_pw * 0.5 + 0.006, 0, 0.0), parent=NB_ROOT)

# Clock diagram centered on right page
_cx, _cy, _cz = _pw * 0.5 + 0.008, 0.024, 0.011
_cr = 0.090
obj('nc_ring', g_torus(_cr, 0.0048, 36, 8), _m_nb_ink, (_cx, _cy, _cz), parent=NB_ROOT, smooth=True, shadow=False)
obj('nc_bg', g_circle(_cr - 0.003, 36), mat_toon('#fffcf2', rough=0.7, emit='#fffcf2', emit_s=0.12, ao=False), (_cx, _cy, _cz - 0.001), parent=NB_ROOT, shadow=False)
for _hr in range(12):
    _a = _hr * (math.pi / 6.0)
    _is_q = (_hr % 3 == 0)
    _tl = 0.018 if _is_q else 0.010
    _tw = 0.0052 if _is_q else 0.0030
    obj('nc_tk', g_box(_tw, _tl, 0.0025), _m_nb_red if _hr == 3 else _m_nb_ink,
        (_cx + math.sin(_a) * (_cr - 0.014), _cy + math.cos(_a) * (_cr - 0.014), _cz + 0.0015),
        (0, 0, -_a), NB_ROOT, shadow=False)
make_text_3d('nc_12', '12', _m_nb_ink, size=0.021, extrude=0.001, bevel=0.0, loc=(_cx, _cy + _cr - 0.032, _cz + 0.002), parent=NB_ROOT, style='display')
make_text_3d('nc_3', '3', _m_nb_red, size=0.028, extrude=0.0012, bevel=0.0, loc=(_cx + _cr - 0.030, _cy, _cz + 0.0025), parent=NB_ROOT, style='display')
make_text_3d('nc_6', '6', _m_nb_ink, size=0.021, extrude=0.001, bevel=0.0, loc=(_cx, _cy - _cr + 0.032, _cz + 0.002), parent=NB_ROOT, style='display')
make_text_3d('nc_9', '9', _m_nb_ink, size=0.021, extrude=0.001, bevel=0.0, loc=(_cx - _cr + 0.030, _cy, _cz + 0.002), parent=NB_ROOT, style='display')
# Red circle drawn around the 3:00 valve mark on outer clock rim
obj('nc_dot3', g_sphere(0.0105, 12, 8), _m_nb_red, (_cx + _cr + 0.002, _cy, _cz + 0.004), parent=NB_ROOT, smooth=True, shadow=False)
obj('nc_cir3', g_torus(0.022, 0.0035, 24, 6), _m_nb_red, (_cx + _cr - 0.006, _cy, _cz + 0.0035), parent=NB_ROOT, smooth=True, shadow=False)

# Animated RED clock arrow hand (sweeps from 12:00 down onto 3:00!)
NB_HAND = grp('nc_hand', (_cx, _cy, _cz + 0.005), (0, 0, 0.0), parent=NB_ROOT)
obj('nch_bar', g_rbox(0.0095, _cr * 0.72, 0.0035, r=0.002, seg=1), _m_nb_red, (0, _cr * 0.34, 0), parent=NB_HAND, shadow=False)
obj('nch_tip', g_cone(0.013, 0.024, 3), _m_nb_red, (0, _cr * 0.72, 0.001), (0, 0, 0), NB_HAND, shadow=False)
obj('nc_pin', g_sphere(0.009, 10, 8), _m_nb_ink, (_cx, _cy, _cz + 0.007), parent=NB_ROOT, smooth=True, shadow=False)

make_text_3d('nc_hdr', 'WHEEL CLOCK', _m_nb_ink, size=0.024, extrude=0.001, bevel=0.0,
             loc=(_cx, 0.138, _cz + 0.002), parent=NB_ROOT, style='display', max_width=0.22)
make_text_3d('nc_lbl', 'VALVE = 3:00', _m_nb_red, size=0.029, extrude=0.0012, bevel=0.0,
             loc=(_cx, -0.105, _cz + 0.0025), parent=NB_ROOT, style='display', max_width=0.22)
obj('nc_ul', g_box(0.185, 0.0045, 0.002), _m_nb_red, (_cx, -0.125, _cz + 0.002), parent=NB_ROOT, shadow=False)

# Hinged LEFT leather cover + "TIRE LOG" notes page (swings open around spine X=0!)
NB_LEFT = grp('nb_left_hinge', (0, 0, 0.002), (0, 0, 0), parent=NB_ROOT)
obj('nb_lcov', g_rbox(_pw + 0.024, _ph + 0.026, 0.014, r=0.006, seg=2), _m_nb_cov, (-_pw * 0.5 - 0.008, 0, -0.014), parent=NB_LEFT)
obj('nb_lpag', g_rbox(_pw, _ph, 0.014, r=0.004, seg=1), _m_nb_pap, (-_pw * 0.5 - 0.006, 0, -0.002), parent=NB_LEFT)
for _r in range(8):
    obj('nb_rl', g_box(0.20, 0.0022, 0.001), _m_nb_blu, (-_pw * 0.5 - 0.006, 0.10 - _r * 0.032, 0.0065), parent=NB_LEFT, shadow=False)
make_text_3d('nb_lt', 'TIRE LOG', _m_nb_red, size=0.032, extrude=0.001, bevel=0.0,
             loc=(-_pw * 0.5 - 0.006, 0.132, 0.008), parent=NB_LEFT, style='display')
make_text_3d('nb_lb', 'KNO-402\nMAPLE ST.\n11:00 AM\nNO MOVE!', _m_nb_ink, size=0.025, extrude=0.001, bevel=0.0,
             loc=(-_pw * 0.5 - 0.006, -0.005, 0.008), parent=NB_LEFT, style='sans', space_line=1.28, max_width=0.20)
# Outer cover gold badge (visible briefly while flipping open!)
make_text_3d('nb_out_lbl', 'WARDEN\nLOG', mat_chrome('#e5bc54', rough=0.22), size=0.034, extrude=0.0015, bevel=0.0,
             loc=(-_pw * 0.5 - 0.008, 0.02, -0.023), rot=(0, math.pi, 0), parent=NB_LEFT, style='display')

# Chrome spiral coil rings along notebook spine
for k in range(10):
    obj('nb_sp', g_torus(0.018, 0.0036, 14, 6), _m_nb_chr, (0, -0.140 + k * 0.031, 0.006), (P2, 0, 0), NB_ROOT, shadow=False)

# Warm tiny fill card light near the notebook so its pages stay crisp & legible in golden hour
_nbl_d = bpy.data.lights.new('nb_fill', 'POINT')
_nbl_d.energy = 0.0
_nbl_d.color = (1.0, 0.90, 0.72)
_nbl_d.shadow_soft_size = 0.25
_nbl_d.use_shadow = False
NB_LIGHT = bpy.data.objects.new('nb_fill', _nbl_d)
S.collection.objects.link(NB_LIGHT)
NB_LIGHT.parent = NB_ROOT
NB_LIGHT.location = (0.04, 0.12, 0.55)
NB_LIGHT.hide_render = True

# ----------------------- STREET DRESSING (FG / MG / BG) -----------------------
for lx, has_l in ((-10.2, False), (-4.75, True), (2.78, True), (9.2, False)):
    if FAST_CPU and abs(lx) > 8.5:
        continue
    make_streetlamp(ST, lx, -0.62, y=0.14, h=3.85, arm_dir=1, lit=1.0, add_light=has_l)

make_hydrant(ST, 2.22, -0.64, y=0.14, col='#ba251e', ry=-0.22)
make_street_sign(ST, -3.95, -0.68, y=0.14, label='MAPLE ST', sub_label='2 HR ZONE', h=2.72, ry=0.28)
make_bench(ST, 3.65, -3.05, y=0.14, ry=-0.04, w=1.64)
make_bistro_set(ST, -2.65, -2.55, y=0.14, ry=0.18)
make_planter(ST, -0.32, -3.42, y=0.14, w=0.72, h=0.40, seed=1)
make_planter(ST, 4.38, -3.40, y=0.14, w=0.80, h=0.42, seed=3)
make_planter(ST, -4.40, -3.40, y=0.14, w=0.80, h=0.42, seed=4)
make_trash_bin(ST, 4.75, -0.82, y=0.14)
make_bollard(ST, -4.95, -0.62, y=0.14)
make_newsbox(ST, -5.05, -2.95, y=0.14, col='#bf2e26', label='DAILY', ry=0.16)
make_crate(ST, -0.46, -2.65, y=0.14, w=0.48, h=0.34, d=0.36, ry=-0.24)

# Multi-branch leafy trees framing left & right (visible forked branches + layered foliage clusters!)
TREES_ST = [
    make_tree(ST, -5.25, -1.75, y=0.14, h=5.55, spread=2.10, seed=11, planter=True),
    make_tree(ST, 5.25, -1.65, y=0.14, h=5.55, spread=2.10, seed=22, planter=True),
]
if not FAST_CPU:
    TREES_ST.extend([
        make_tree(ST, -11.8, -1.45, y=0.14, h=5.80, spread=2.25, seed=33, planter=True),
        make_tree(ST, 11.6, -1.45, y=0.14, h=5.65, spread=2.20, seed=44, planter=True),
    ])

# Soft multi-lobe 3D atmospheric clouds drifting in the open sky above the 2-story roofline (no ink outline!)
_CLOUD_BASE = [(-14.0, 19.6, -28.0), (-5.4, 20.5, -27.0), (1.9, 19.2, -29.0), (9.6, 20.2, -28.0), (-10.2, 24.4, -34.0), (4.8, 24.0, -34.0)]
CLOUDS = [make_cloud(ST, loc, scale=sc, seed=i + 1) for i, (loc, sc) in enumerate(zip(_CLOUD_BASE, (1.55, 1.65, 1.48, 1.60, 1.85, 1.75)))]

# Disable shadows on secondary streetlamp point lights so only the crisp directional SUN casts clean shadows
for _ld, _be, _kd in PRACTICAL_LIGHTS:
    _ld.use_shadow = False

# Apply clean CPU EEVEE Next optimization while keeping 16-24 TAA samples, real PBR + AO contact shadows,
# crisp SUN diagonal shadows, DOF, AgX - Medium High Contrast, and Compositor FOG_GLOW!
if ENGINE == 'EEVEE' and FAST_CPU:
    for _k, _v in (
        ('shadow_ray_count', 1),
        ('shadow_step_count', 4),
        ('shadow_resolution_scale', 0.65),
        ('shadow_pool_size', '128'),
        ('use_raytracing', False),
        ('bokeh_max_size', 22.0),
        ('use_bokeh_high_quality_slight_defocus', False),
        ('volumetric_tile_size', '16'),
        ('volumetric_samples', 8),
    ):
        if hasattr(S.eevee, _k):
            try:
                setattr(S.eevee, _k, _v)
            except (TypeError, AttributeError):
                pass
    if S.world:
        for _wk, _wv in (('probe_resolution', '128'), ('use_sun_shadow', False)):
            if hasattr(S.world, _wk):
                try:
                    setattr(S.world, _wk, _wv)
                except (TypeError, AttributeError):
                    pass
    for _m in bpy.data.materials:
        if _m.use_nodes and _m.node_tree:
            for _n in _m.node_tree.nodes:
                if _n.type == 'AMBIENT_OCCLUSION':
                    _n.samples = 1
                elif _n.type in ('TEX_NOISE', 'TEX_WAVE') and 'Detail' in _n.inputs:
                    if _n.inputs['Detail'].default_value > 2.0:
                        _n.inputs['Detail'].default_value = 2.0
    if S.world and S.world.use_nodes and S.world.node_tree:
        for _n in S.world.node_tree.nodes:
            if _n.type in ('TEX_NOISE', 'TEX_WAVE') and 'Detail' in _n.inputs:
                if _n.inputs['Detail'].default_value > 2.0:
                    _n.inputs['Detail'].default_value = 2.0
    if GLARE_NODE is not None:
        GLARE_NODE.quality = 'MEDIUM'

# Merge static (non-animated, modifier-free, single-material) meshes by (material, visible_shadow)
# to collapse thousands of CPU OpenGL draw calls into ~40 batched buffers with zero visual change.
def _batch_static_meshes(root_grp, dynamic_roots):
    bpy.context.view_layer.update()
    skip = set()
    for dr in dynamic_roots:
        skip.add(dr)
        for ch in dr.children_recursive:
            skip.add(ch)
    root_inv = root_grp.matrix_world.inverted()
    buckets = {}
    to_remove = []
    for o in list(root_grp.children_recursive):
        if o in skip or o.type != 'MESH' or o.hide_render or o.modifiers:
            continue
        if len(o.data.materials) != 1:
            continue
        mat = o.data.materials[0]
        if mat is None:
            continue
        key = (mat.name, bool(getattr(o, 'visible_shadow', True)))
        buckets.setdefault(key, (mat, bool(getattr(o, 'visible_shadow', True)), []))[2].append(o)
    merged_cnt = 0
    for (mname, vshad), (mat, shad_flag, objs) in buckets.items():
        if len(objs) < 2:
            continue
        bm_all = bmesh.new()
        for o in objs:
            rel = root_inv @ o.matrix_world
            me_tmp = o.data
            bm_o = bmesh.new()
            bm_o.from_mesh(me_tmp)
            bmesh.ops.transform(bm_o, matrix=rel, verts=bm_o.verts)
            # Preserve per-object smooth shading
            vert_map = [bm_all.verts.new(v.co) for v in bm_o.verts]
            uv_src = bm_o.loops.layers.uv.active
            uv_dst = bm_all.loops.layers.uv.verify() if uv_src else None
            for f in bm_o.faces:
                try:
                    nf = bm_all.faces.new([vert_map[v.index] for v in f.verts])
                    nf.smooth = f.smooth
                    if uv_src and uv_dst:
                        for ls, ld in zip(f.loops, nf.loops):
                            ld[uv_dst].uv = ls[uv_src].uv
                except ValueError:
                    pass
            bm_o.free()
            to_remove.append(o)
        me_new = bpy.data.meshes.new(f'batch_{mname}')
        bm_all.to_mesh(me_new)
        bm_all.free()
        me_new.materials.append(mat)
        bo = bpy.data.objects.new(f'batch_{mname}', me_new)
        S.collection.objects.link(bo)
        bo.parent = root_grp
        if not shad_flag:
            try:
                bo.visible_shadow = False
            except Exception:
                pass
        merged_cnt += len(objs)
    for o in to_remove:
        bpy.data.objects.remove(o, do_unlink=True)
    # Remove unused orphan meshes
    for me in list(bpy.data.meshes):
        if me.users == 0:
            bpy.data.meshes.remove(me)
    print(f'[batch] merged {merged_cnt} static meshes -> {len(bpy.data.objects)} total objects', flush=True)

_dyn = [CHALK_GRP, VALVE_GRP, GLOW_GRP, TICKET_PIV, METER_FLAG, NB_ROOT] + [po for po, _ in CHALK_PUFFS] + list(CLOUDS) + list(TREES_ST)
_dyn.append(CAR)
if CAR2 is not None:
    _dyn.append(CAR2)
_batch_static_meshes(ST, _dyn)
_batch_static_meshes(CAR, [TICKET_PIV])
if CAR2 is not None:
    _batch_static_meshes(CAR2, [])
for _tr in TREES_ST:
    _batch_static_meshes(_tr, [])
for _cl in CLOUDS:
    _batch_static_meshes(_cl, [])

def _set_vis(o, v):
    o.hide_render = not v
    for c in o.children_recursive:
        c.hide_render = not v

_ORIG_APPLY_MOOD = apply_lighting_preset
_LAST_MOOD_STATE = None
_LAST_MOOD_CFG = None

def apply_lighting_preset(look_spec, set_x=0.0, overrides=None):
    """Defer f_drive's per-frame base 'morning_crisp' reset when animate_sets drives blended moods."""
    global _LAST_MOOD_STATE
    if isinstance(look_spec, str) and look_spec == 'morning_crisp' and overrides is None:
        return None
    _LAST_MOOD_STATE = None
    return _ORIG_APPLY_MOOD(look_spec, set_x=set_x, overrides=overrides)

def animate_sets(f, setname, props=None):
    """Per-frame animation for The Secret Tire Clue (24 fps, frames 0..287)."""
    global _LAST_MOOD_STATE, _LAST_MOOD_CFG
    if setname != 'street':
        return
    P = props or {}

    # 1) Smooth real-time lighting transition (morning_crisp -> golden_hour -> dimmed amber reveal!)
    #    Only mutate S.world ColorRamp/Nishita when (golden_t, dim_t) actually changed to avoid extra probe rebakes.
    golden_t = float(P.get('golden_t', 0.0))
    dim_t = float(P.get('dim_t', 0.0))
    mood_key = (round(golden_t, 3), round(dim_t, 3))
    if mood_key != _LAST_MOOD_STATE:
        _LAST_MOOD_CFG = build_blended_mood(golden_t, dim_t)
        _ORIG_APPLY_MOOD(_LAST_MOOD_CFG, set_x=0.0)
        _LAST_MOOD_STATE = mood_key
    elif _LAST_MOOD_CFG is not None and 'set_card_lighting' in globals():
        set_card_lighting(
            lit_mix=_LAST_MOOD_CFG['card_lit_mix'],
            emit_gain=_LAST_MOOD_CFG['card_emit_gain'],
            tint=_LAST_MOOD_CFG['card_tint'],
        )

    # 2) Living environment: drifting 3D clouds + gentle breeze sway on multi-branch trees
    cloud_shift = f * 0.022 + golden_t * 3.2   # clouds accelerate gently during "Hours later" time-lapse!
    for i, c in enumerate(CLOUDS):
        bx, by, bz = _CLOUD_BASE[i]
        c.location = (bx + cloud_shift, by, bz)
    for i, tr in enumerate(TREES_ST):
        tr.rotation_euler = (0.009 * math.sin(f * 0.06 + i), 0.0, 0.012 * math.sin(f * 0.05 + i * 1.6))

    # 3) White chalk mark on tire fading away + animated 3D chalk dust puffs while driver scrubs
    chalk_a = float(P.get('chalk', 0.0))
    _set_vis(CHALK_GRP, chalk_a > 0.02)
    if chalk_a > 0.02:
        set_alpha(CHALK_MAT, chalk_a)
        CHALK_GRP.scale = (0.72 + 0.28 * chalk_a, 0.72 + 0.28 * chalk_a, 1.0)

    wipe_on = float(P.get('dust', 0.0))
    for i, (po, pm) in enumerate(CHALK_PUFFS):
        if wipe_on > 0.05:
            u = ((f * 0.095 + i / len(CHALK_PUFFS)) % 1.0)
            po.hide_render = False
            ang = 0.2 + i * 0.55
            po.location = (
                WX + 0.18 + math.cos(ang) * u * 0.24,
                WY + 0.20 + u * 0.16 + math.sin(ang) * u * 0.10,
                WZ + 0.04 + u * 0.08,
            )
            sc = (0.45 + u * 1.15) * wipe_on
            po.scale = (sc, sc, sc)
            set_alpha(pm, max(0.0, (1.0 - u) * 0.62 * wipe_on))
        else:
            po.hide_render = True

    # 4) Vintage parking meter EXPIRED red flag flip (hidden completely until expired!)
    exp_t = float(P.get('meter_expired', 0.0))
    _set_vis(METER_FLAG, exp_t > 0.04)
    if exp_t > 0.04:
        METER_FLAG.rotation_euler = (0.0, 0.0, -1.45 * (1.0 - exp_t))

    # 5) Close-up animated 3D Clock Notebook Cutaway (Beat 2: f128..f188)
    nb_vis = float(P.get('nb_vis', 0.0))
    _set_vis(NB_ROOT, nb_vis > 0.02)
    NB_LIGHT.hide_render = not (nb_vis > 0.02)
    if nb_vis > 0.02:
        nb_open = float(P.get('nb_open', 1.0))   # 0 = closed cover, 1 = wide flat open
        NB_LEFT.rotation_euler = (0.0, math.pi * 0.92 * (1.0 - nb_open), 0.0)
        hand_t = float(P.get('nb_hand', 1.0))    # 0 = 12:00, 1 = 3:00 (-pi/2)
        NB_HAND.rotation_euler = (0.0, 0.0, -P2 * hand_t)
        nb_bob = 0.008 * math.sin(f * 0.16)
        NB_ROOT.location = (0.38, 1.26 + nb_bob, 2.55)
        NB_ROOT.rotation_euler = (-0.08 + 0.02 * math.sin(f * 0.12), 0.12 + 0.03 * math.cos(f * 0.10), -0.03 * (1.0 - nb_vis))
        NB_ROOT.scale = (nb_vis,) * 3
        NB_LIGHT.data.energy = 12.0 * nb_vis
    else:
        NB_LIGHT.data.energy = 0.0

    # 6) Warm amber Compositor FOG_GLOW reveal on the small RED tire valve stem at 3:00 (Beat 3a)
    vg = float(P.get('valve_glow', 0.0))
    _set_vis(GLOW_GRP, vg > 0.02)
    VALVE_SPOT.hide_render = not (vg > 0.02)
    if vg > 0.02:
        pulse = 0.92 + 0.18 * math.sin(f * 0.34)
        AMB1_IN.default_value = 9.5 * vg * pulse
        AMB2_IN.default_value = 6.5 * vg * pulse
        AMBR_IN.default_value = 8.0 * vg * pulse
        VALVE_EMIT_IN.default_value = 0.06 + 0.45 * vg * pulse
        rs = 0.94 + 0.12 * math.sin(f * 0.34)
        VALVE_RING1.scale = (rs, rs, 1.0)
        VALVE_RING2.scale = (1.0 / rs * 1.04, 1.0 / rs * 1.04, 1.0)
        VALVE_SPOT.data.energy = 210.0 * vg
        for k, sp in enumerate(VALVE_SPARKS):
            a = k * (math.pi / 3.0) + f * 0.085
            rr_ = 0.082 + 0.024 * math.sin(f * 0.22 + k * 1.7)
            sp.location = (0.188 + math.cos(a) * rr_, math.sin(a) * rr_, 0.018)
            sp.rotation_euler = (f * 0.09, f * 0.13 + k, 0)
            sc = vg * (0.75 + 0.35 * math.sin(f * 0.30 + k * 2.1))
            sp.scale = (sc, sc, sc)
    else:
        VALVE_EMIT_IN.default_value = 0.08
        VALVE_SPOT.data.energy = 0.0

    # 7) Five fanned parking tickets under the windshield wiper (Beat 3b: f250..f287)
    tk_t = float(P.get('tickets', 0.0))   # 0 = hidden, 0..1 = staggered fan pop-in!
    _set_vis(TICKET_PIV, tk_t > 0.01)
    if tk_t > 0.01:
        for k, (tg, base_ang) in enumerate(TICKETS):
            u = max(0.0, min(1.0, (tk_t * 1.55) - k * 0.12))
            if u <= 0.01:
                _set_vis(tg, False)
            else:
                _set_vis(tg, True)
                # Snappy ease-out pop with subtle elastic overshoot + breeze flutter!
                pop = 1.0 - (1.0 - u) ** 3 + 0.10 * math.sin(u * math.pi) * (1.0 - u)
                flutter = 0.065 * math.sin(f * 0.42 + k * 1.35)
                tg.scale = (pop, pop, 1.0)
                tg.rotation_euler = (flutter, 0.04 * math.cos(f * 0.31 + k), base_ang * min(1.0, pop))
