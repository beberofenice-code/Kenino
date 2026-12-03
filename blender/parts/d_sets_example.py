# Blender stage, part 4: EXAMPLE SETS (dense semi-realistic PBR urban brick street + moody study).
# One group per set, each at its own X offset so they never overlap.
# Replace this file per project via: python3 blender/build.py out.py projects/<slug>/blender/d_sets.py
SETS = {}            # name -> group (shown only while a shot uses it)
SET_X = {}           # name -> x offset (must match SET in your story.js)
SET_LOOK = {}        # name -> preset name ('morning_crisp'|'golden_hour'|'moody_interior'), dict, or legacy 4-tuple
PROP = {}            # name -> object moved by story.propsAt (set-local coords, three.js axes)

# ======================= SUNLIT BRICK URBAN STREET =======================
SET_X['street'] = 0
ST = grp('set_street', (0, 0, 0))
SETS['street'] = ST
SET_LOOK['street'] = 'morning_crisp'

# Weathered asphalt road with double-yellow center lines, curb grates & manholes
make_road(ST, length=64.0, width=12.6, z_center=5.75, double_yellow=True, yellow_z=3.25, crosswalk_x=-13.2)

# Wide herringbone brick paver sidewalk with segmented beveled concrete curb stones
make_sidewalk(ST, x0=-28.0, x1=28.0, z_center=-2.10, width=3.60, height=0.14, curb_side=1,
              paver_c1='#b06249', paver_c2='#7f4332', paver_c3='#c98462', pattern='herringbone', scale=4.4)
# Far-side sidewalk (behind camera, catches authentic reflections in storefront glass & car paint!)
make_sidewalk(ST, x0=-28.0, x1=28.0, z_center=11.6, width=3.20, height=0.14, curb_side=-1,
              paver_c1='#9e5944', paver_c2='#703c2e', paver_c3='#b87759', pattern='herringbone', scale=4.2)

# Ground backing beyond buildings so horizon never cracks open
obj('far_ground', g_plane(90, 45), mat_asphalt('#2c2e33', '#3d4046'), (0, -0.02, -16), (-P2, 0, 0), ST, shadow=False)

# Dense row of multi-story PBR brick buildings (front facade flush with z = -3.90)
# Uses 5 distinct rich brick palettes + shared limestone trim for fast shader reuse;
# world-space Position coordinates automatically give every building unique brick/weathering variation.
_MORT = '#cfc5b5'
_TRIM = '#dcd3c2'
_FRM  = '#f2ece0'
_GOLD = '#dba944'
_CR   = '#f4ecde'
_BLDG_SPECS = [
    (-16.45, 4.6, 3, '#73322d', '#4c1e1b', _MORT, _TRIM, _FRM, '#1d2938', ('#244666', _CR), ('MAPLE', 'TAILOR'), 'BESPOKE', '#182636', '#faf0d7', _GOLD, 'other', None, 1),
    (-11.75, 4.6, 3, '#a67b49', '#75532f', _MORT, _TRIM, _FRM, '#1d2938', ('#244666', _CR), ('OAK ST.', 'PRESS'), 'EST. 1938', '#182636', '#faf0d7', _GOLD, 'bookshop', 'PRINT', 2),
    (-7.05,  4.6, 3, '#73322d', '#4c1e1b', _MORT, _TRIM, _FRM, '#331d1c', ('#9e2622', _CR), ('CORNER', 'DINER'), 'OPEN 24H', '#331d1c', '#faf0d7', _GOLD, 'cafe', 'EAT', 3),
    (-2.35,  4.6, 2, '#9e4531', '#6b2c1e', _MORT, _TRIM, _FRM, '#1d322b', ('#9e2622', _CR), ("MARLOWE'S", 'BAKERY'), 'FRESH DAILY', '#173028', '#faf0d7', _GOLD, 'bakery', 'CAFE', 4),
    (2.35,   4.6, 2, '#a8653c', '#744022', _MORT, _TRIM, _FRM, '#1d2938', ('#1f5c3e', _CR), ('BELL & CO.', 'BOOKS'), 'RARE & USED', '#182636', '#faf0d7', _GOLD, 'bookshop', 'BOOKS', 5),
    (7.05,   4.6, 3, '#4e606b', '#324049', _MORT, _TRIM, _FRM, '#1d2938', ('#244666', _CR), ('METRO', 'WATCH'), 'REPAIR', '#182636', '#faf0d7', _GOLD, 'other', None, 6),
    (11.75,  4.6, 3, '#9e4531', '#6b2c1e', _MORT, _TRIM, _FRM, '#331d1c', ('#9e2622', _CR), ('CITY', 'HARDWARE'), 'TOOLS', '#331d1c', '#faf0d7', _GOLD, 'other', None, 7),
    (16.45,  4.6, 3, '#a67b49', '#75532f', _MORT, _TRIM, _FRM, '#1d322b', ('#1f5c3e', _CR), ('GRAND', 'PHARMACY'), 'RX', '#173028', '#faf0d7', _GOLD, 'other', None, 8),
]
for (bx, bw, bfl, c1, c2, mort, trim, fcol, scol, awc, stxt, ssub, sbg, sfg, sbd, disp, blt, bsd) in _BLDG_SPECS:
    make_building(
        ST, bx, -6.05, w=bw, d=4.3, floors=bfl,
        brick_c1=c1, brick_c2=c2, mortar=mort, trim_col=trim, frame_col=fcol,
        store_col=scol, awning_cols=awc, sign_text=stxt, sign_sub=ssub,
        sign_bg=sbg, sign_fg=sfg, sign_border=sbd, display=disp, blade_text=blt,
        seed=bsd, lit=1.0,
    )

# Opposite-side buildings behind camera (reuses exact front palettes for zero extra shaders,
# providing genuine EEVEE Next reflections in storefront windows & glossy car paint!)
for idx, (bx, c1, c2) in enumerate(((-10.0, '#9e4531', '#6b2c1e'), (-4.8, '#a67b49', '#75532f'), (0.4, '#4e606b', '#324049'), (5.6, '#a8653c', '#744022'), (10.8, '#73322d', '#4c1e1b'))):
    make_building(
        ST, bx, 15.3, w=5.0, d=4.2, floors=2 + (idx % 2),
        brick_c1=c1, brick_c2=c2, mortar=_MORT, trim_col=_TRIM, frame_col=_FRM,
        store_col='#1d2938', sign_text=None, awning_cols=('#244666', _CR),
        ry=math.pi, seed=40 + idx, lit=1.0,
    )

# Hero glossy parked retro sedan + secondary flanking cars for urban depth
CAR, WHEELS = make_car(
    ST, body='#196e87', roof='#f4ebd6',
    loc=(-2.05, 0.0, 0.96), ry=P2 * 0.90,
    style='retro', headlights=1.0, taillights=1.0, interior_col='#7a4124', plate='KNO-402', whitewall=True,
)
PROP['car'] = CAR
CAR2, WHEELS2 = make_car(
    ST, body='#82242a', roof='#efe5d1',
    loc=(-9.25, 0.0, 1.02), ry=P2,
    style='retro', headlights=0.8, taillights=0.9, interior_col='#3d2b22', plate='MPL-108', whitewall=True,
)
CAR3, WHEELS3 = make_car(
    ST, body='#45634a', roof='#ede4d2',
    loc=(7.85, 0.0, 1.02), ry=-P2,
    style='modern', headlights=0.8, taillights=0.9, interior_col='#36302a', plate='OAK-719', whitewall=False,
)

# Cast-iron streetlamps spaced cleanly so they frame hero characters & signs against the sky
for lx, has_l in ((-10.8, False), (-4.75, True), (2.48, True), (9.4, False)):
    make_streetlamp(ST, lx, -0.62, y=0.14, h=3.85, arm_dir=1, lit=1.0, add_light=has_l)
for lx in (-5.5, 4.5):
    make_streetlamp(ST, lx, 10.35, y=0.14, h=3.85, arm_dir=-1, lit=0.8, add_light=False)

# Street dressing: fire hydrant, street sign, bench, bistro table, planters, trash bin, bollards, newsbox, crate
make_hydrant(ST, 2.02, -0.64, y=0.14, col='#ba251e', ry=-0.22)
make_street_sign(ST, -3.72, -0.68, y=0.14, label='MAPLE ST', sub_label='ONE WAY', h=2.72, ry=0.34)
make_bench(ST, 3.65, -3.05, y=0.14, ry=-0.04, w=1.64)
make_bistro_set(ST, -2.55, -2.55, y=0.14, ry=0.18)
make_planter(ST, -0.32, -3.42, y=0.14, w=0.72, h=0.40, seed=1)
make_planter(ST, 4.38, -3.40, y=0.14, w=0.80, h=0.42, seed=3)
make_planter(ST, -4.40, -3.40, y=0.14, w=0.80, h=0.42, seed=4)
make_trash_bin(ST, 4.65, -0.82, y=0.14)
make_bollard(ST, -4.95, -0.62, y=0.14)
make_bollard(ST, 5.15, -0.62, y=0.14)
make_newsbox(ST, -5.05, -2.95, y=0.14, col='#bf2e26', label='DAILY', ry=0.16)
make_crate(ST, -0.46, -2.65, y=0.14, w=0.48, h=0.34, d=0.36, ry=-0.24)

# Multi-branch trees with layered organic foliage clusters (zero single cones or plain spheres!)
TREES_ST = [
    make_tree(ST, -5.65, -2.05, y=0.14, h=5.65, spread=2.05, seed=11, planter=True),
    make_tree(ST, 5.45, -1.75, y=0.14, h=5.55, spread=2.05, seed=22, planter=True),
    make_tree(ST, -12.4, -1.35, y=0.14, h=5.80, spread=2.25, seed=33, planter=True),
    make_tree(ST, 12.2, -1.35, y=0.14, h=5.60, spread=2.20, seed=44, planter=True),
    # Opposite-side canopy for rich reflections in storefront windows & dappled light context
    make_tree(ST, -2.4, 10.8, y=0.14, h=5.90, spread=2.35, seed=55, planter=True),
    make_tree(ST, 6.2, 10.8, y=0.14, h=5.60, spread=2.20, seed=66, planter=True),
]

# Hero reveal clue highlight prop: open unobstructed spot on the herringbone sidewalk beside the car front!
CLUE = make_clue_highlight(
    ST, name='clue', loc=(0.62, 0.14, -0.78),
    kind='briefcase', glow_col='#ffd24c', emit_energy=15.0, spot_energy=540.0, scale=0.96, rot=(0, 0.42, 0),
)
PROP['clue'] = CLUE['group']
set_clue_glow(CLUE, strength=0.0, visible=False)

# Soft multi-lobe 3D atmospheric clouds drifting clearly in the open sky above the brick skyline (zero ink outlines!)
CLOUDS = [
    make_cloud(ST, (-14.5, 19.8, -28.0), scale=1.55, seed=1),
    make_cloud(ST, (-5.8,  20.6, -27.0), scale=1.65, seed=2),
    make_cloud(ST, (1.8,   19.2, -29.0), scale=1.45, seed=3),
    make_cloud(ST, (9.8,   20.2, -28.0), scale=1.60, seed=4),
    make_cloud(ST, (-10.5, 24.5, -34.0), scale=1.85, seed=5),
    make_cloud(ST, (4.6,   24.0, -34.0), scale=1.75, seed=6),
]

# ======================= MOODY DETECTIVE STUDY (INDOORS) =======================
SET_X['study'] = 60
SD = grp('set_study', (60, 0, 0))
SETS['study'] = SD
SET_LOOK['study'] = 'moody_interior'

room(
    SD, 9.2, 8.2, 3.6,
    mat_stucco('#4a3c33', '#2e241e', scale=2.8, bump=0.28),
    mat_wood('#633b20', '#382010', scale=2.6, axis='X', world_space=True),
    ceilcol='#261f1c', ink_trim='#4d2e1b', wainscot=True,
)
# Woven area rug under the desk
obj('rug', g_rbox(4.2, 0.018, 2.8, r=0.008, seg=1), mat_fabric('#6e2524', '#451514', scale=30.0), (0, 0.009, -1.4), parent=SD)
obj('rug_bd', g_rbox(3.7, 0.020, 2.3, r=0.006, seg=1), mat_fabric('#b0863a', '#785921', scale=34.0), (0, 0.010, -1.4), parent=SD, shadow=False)
obj('rug_in', g_rbox(3.4, 0.022, 2.0, r=0.006, seg=1), mat_fabric('#5c1e1d', '#3a1110', scale=32.0), (0, 0.011, -1.4), parent=SD, shadow=False)

# Recessed back-wall window with venetian blinds & cool moonlight sky glow
make_window_unit(SD, w=1.45, h=1.85, loc=(0, 2.05, -4.02), depth=0.18, frame_col='#4a2e1c',
                 blinds=True, blind_open=0.32, lit=0.0, interior_col='#1d2e4c', mullions=(2, 3))
shelf(SD, -2.95, -3.72, rows=5, w=1.65, h=2.55)
shelf(SD, 2.95, -3.72, rows=5, w=1.65, h=2.55)
desk(SD, 0, -1.55, w=1.65, d=0.82, h=0.76, banker_lamp=True)

# Animated storytelling cutaway props inside the study (notebook, flip calendar, wall clock)
PROP['notebook'] = make_cutaway_notebook(SD, loc=(0.12, 0.79, -1.48), rot=(0, -0.16, 0),
                                         title='CLUE #3', lines=('CHECK THE', 'TEAL SEDAN', 'AT 5:15 PM'))
PROP['calendar'] = make_cutaway_calendar(SD, loc=(-1.42, 2.15, -4.05), month='OCT', day='17', note='5:15 PM')
STUDY_CLK, STUDY_HH, STUDY_MH = make_cutaway_clock(SD, loc=(1.42, 2.25, -4.04), r=0.38, hour=5, minute=15)
PROP['clock'] = STUDY_CLK

# Brass desk globe on stand
gb = grp('globe_grp', (0.58, 0.79, -1.72), parent=SD)
m_br = mat_chrome('#caa045', rough=0.22, metallic=0.92)
obj('gb_base', g_lathe([(0.10, 0), (0.08, 0.03), (0.02, 0.07), (0.018, 0.14)], 16), m_br, parent=gb, smooth=True)
obj('gb_arc', g_torus(0.20, 0.010, 24, 6, math.pi * 1.15), m_br, (0, 0.28, 0), (0, 0.2, -1.35), gb, smooth=True)
obj('gb_ball', g_sphere(0.175, 22, 16), mat_car_paint('#2e658f', rough=0.28, metallic=0.15, coat=0.7), (0, 0.28, 0), (0, 0, 0.4), gb, smooth=True)

# Warm overhead pendant & accent practicals with real falloff leaving moody dark corners
lamp(SD, 0, 2.85, -1.15, energy=130, col=(1.0, 0.76, 0.46), r=0.26)
lamp(SD, -2.7, 2.35, -2.55, energy=55, col=(1.0, 0.70, 0.38), r=0.22)
lamp(SD, 2.7, 2.35, -2.55, energy=55, col=(1.0, 0.70, 0.38), r=0.22)

def animate_sets(f, setname, props=None):
    """Per-frame life for each set (called every frame). Keeps ambient world motion alive."""
    P = props or {}
    if setname == 'street':
        for i, c in enumerate(CLOUDS):
            base_x = (-14.5, -5.8, 1.8, 9.8, -10.5, 5.2)[i]
            c.location = (base_x + f * 0.012, c.location[1], c.location[2])
        # Subtle breeze sway in tree canopies
        for i, tr in enumerate(TREES_ST):
            tr.rotation_euler = (0.008 * math.sin(f * 0.045 + i), 0.0, 0.010 * math.sin(f * 0.038 + i * 1.7))
        # Optional car driving spin if story supplies wspin
        if 'wspin' in P:
            ws = float(P['wspin'])
            for w in WHEELS:
                w.rotation_euler = (ws, 0, 0)
        # Toggle or pulse hero clue glow (automatically visible if mood is golden_hour and not explicitly disabled)
        clue_spec = P.get('clue_glow')
        if clue_spec is not None:
            s_val = float(clue_spec)
            set_clue_glow(CLUE, strength=s_val, visible=(s_val > 0.01), frame=f)
        elif ACTIVE_MOOD == 'golden_hour':
            pulse = 0.92 + 0.14 * math.sin(f * 0.18)
            set_clue_glow(CLUE, strength=pulse, visible=True, frame=f)
        else:
            set_clue_glow(CLUE, strength=0.0, visible=False, frame=f)
    elif setname == 'study':
        # Subtle clock ticking
        mins = 15.0 + float(P.get('clockmin', f / 60.0))
        STUDY_MH.rotation_euler = (0, 0, -(mins / 60.0) * 2.0 * math.pi)
        STUDY_HH.rotation_euler = (0, 0, -((5.0 + mins / 60.0) * math.pi / 6.0))
