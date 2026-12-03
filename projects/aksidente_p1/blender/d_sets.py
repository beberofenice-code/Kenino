# Blender stage, part 4 (project "aksidente_p1"): the two sets.
#   street (SET_X 0):  a busy Manila barangay street: bakery, sari-sari store, tambay bench, corner posts, tangled wires, jeepney, bike.
#   other  (SET_X 100): the strange place: shiny blue stone road, singing ube trees, three moons, floating islands, mushroom village, gate.
# Coordinates are three.js Y-up, set-local. Props named in PROP are moved by story.propsAt every frame.
SETS = {}; SET_X = {}; SET_LOOK = {}; PROP = {}
RR = random.Random(7); rr = RR.random
def g_uvbox(w, h, d):   # a box WITH a UV layer (create_cube only writes UVs into an existing layer)
    bm = bmesh.new(); bm.loops.layers.uv.new(); bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True); bmesh.ops.scale(bm, vec=(w, h, d), verts=bm.verts); return bm
def M(c, r=0.62, s=0.18): return mat_toon(c, r, s)
def sign(parent, name, w, h, loc, rot=(0, 0, 0), border='#2e211d'):
    g = grp('sign_' + name, loc, rot, parent)
    obj('sgb', g_box(w + 0.08, h + 0.08, 0.05), M(border), (0, 0, -0.03), parent=g, ink=0.008)
    obj('sgf', g_plane(w, h), mat_tex(name, unlit=True), (0, 0, 0.0), parent=g, ink=0)
    return g

# ======================= STREET =======================
SET_X['street'] = 0; ST = grp('set_street', (0, 0, 0)); SETS['street'] = ST
SET_LOOK['street'] = ('#a9d4f5', 1.0, 2.6, (1.0, 0.95, 0.86))
ASP = M('#7a7580', 0.9, 0.05)
obj('road', g_plane(90, 60), ASP, (0, 0, -6), (-P2, 0, 0), ST, ink=0)
for i in range(-22, 23):   # lane dashes (3D)
    if abs(i * 2.0 - 17) > 2.4: obj('dash', g_box(1.0, 0.012, 0.12), M('#f2d04a', 0.7), (i * 2.0, 0.006, 0.0), parent=ST, ink=0, share='dash')
for i in range(7): obj('zebra', g_box(0.5, 0.012, 3.6), M('#f4f2ec', 0.7), (14.2 + i * 0.95, 0.007, 0.0) if False else (17 - 1.5 + i * 0.5, 0.007, 3.0), parent=ST, ink=0, share='zebra')
for i in range(-12, 4):     # cross street dashes
    obj('dash2', g_box(0.12, 0.012, 1.0), M('#f2d04a', 0.7), (17, 0.006, -3.0 + i * 2.0 - 2), parent=ST, ink=0, share='dash2')
# sidewalks with tiles and a painted curb
for sz, z in ((-1, -3.35), (1, 3.35)):
    for seg in ((-40, 14.9), (19.1, 40)):
        w = seg[1] - seg[0]; cx = (seg[0] + seg[1]) / 2
        obj('walk', g_box(w, 0.14, 2.3), M('#d9cfba', 0.85), (cx, 0.07, z), parent=ST, ink=0.006)
        obj('curb', g_box(w, 0.16, 0.12), M('#f2f0ea', 0.7), (cx, 0.08, z - sz * 1.15), parent=ST, ink=0.004)
        for k in range(int(w)):
            obj('tile', g_box(0.02, 0.005, 2.3), M('#b8ab92'), (seg[0] + k + 0.5, 0.142, z), parent=ST, ink=0, share='tile')
        for k in range(int(w / 0.8)):   # yellow/black curb paint
            if k % 2: obj('cpaint', g_box(0.4, 0.165, 0.125), M('#2b2b30'), (seg[0] + k * 0.8 + 0.4, 0.083, z - sz * 1.15), parent=ST, ink=0, share='cpaint')
WALLC = ['#f2b9a0', '#9fd3c7', '#f6dc8a', '#b9c8f2', '#f2a7c3', '#c9e59a', '#f5c48a', '#d3b8f0']
LAUNDRY = []
def house(x, w, col, z=-6.2, d=3.2, floors=2, kind='house'):
    hs = grp('house', (x, 0, z), parent=ST)
    h1 = 2.6; h2 = 2.3
    obj('w1', g_rbox(w, h1, d, 0.03, 2), M(col, 0.8), (0, h1 / 2, 0), parent=hs, ink=0.014)
    if floors > 1:
        wood = M('#b57a46', 0.8)
        obj('w2', g_rbox(w + 0.25, h2, d + 0.3, 0.03, 2), M(['#e9e2cf', '#c98f5a', '#8fb8d8', '#e8c07a'][int(x * 7) % 4], 0.8), (0, h1 + h2 / 2, 0.15), parent=hs, ink=0.014)
        obj('beam', g_box(w + 0.4, 0.16, d + 0.5), wood, (0, h1 + 0.02, 0.2), parent=hs, ink=0.008)
        # capiz windows: frame + grid of pale panes
        for wx in ((-w / 4, w / 4) if w > 2.6 else (0,)):
            fr = grp('capiz', (wx, h1 + 1.15, d / 2 + 0.32), parent=hs)
            obj('cf', g_box(1.0, 1.0, 0.06), wood, (0, 0, 0), parent=fr, ink=0.008)
            for i in range(4):
                for j in range(4): obj('pane', g_box(0.2, 0.2, 0.03), M('#fbf3dc', 0.4), (-0.36 + i * 0.24, -0.36 + j * 0.24, 0.04), parent=fr, ink=0.002, share='pane')
            obj('sill', g_box(1.15, 0.06, 0.2), wood, (0, -0.55, 0.08), parent=fr, ink=0.005)
            # iron grille balcony
            for k in range(9): obj('bar', g_cyl(0.012, 0.012, 0.5, 6), M('#2d3a3a'), (-0.5 + k * 0.125, -0.85, 0.22), parent=fr, ink=0, share='bar')
            obj('rail', g_box(1.1, 0.04, 0.04), M('#2d3a3a'), (0, -0.6, 0.22), parent=fr, ink=0.003)
        # corrugated roof
        rf = grp('roof', (0, h1 + h2 + 0.05, 0.1), (0.18, 0, 0), hs)
        obj('rfp', g_box(w + 0.7, 0.06, d + 0.9), M('#a7b0b8', 0.35, 0.5), (0, 0, 0), parent=rf, ink=0.01)
        for k in range(int((w + 0.7) / 0.2)): obj('rib', g_cyl(0.035, 0.035, d + 0.9, 6), M('#c7cfd6', 0.35, 0.5), (-(w + 0.7) / 2 + k * 0.2, 0.04, 0), (P2, 0, 0), rf, ink=0, share='rib')
        if int(x) % 3 == 0: obj('tank', g_cyl(0.45, 0.45, 0.9, 16), M('#2f6fd6', 0.4), (w / 4, 0.75, -0.6), parent=rf, ink=0.008)
        if int(x) % 3 == 1: obj('dish', g_sphere(0.3, 12, 8), M('#e9eef2', 0.4), (-w / 4, 0.6, 0.2), parent=rf, ink=0.006)
    # ground floor: door, awning, aircon, plants
    obj('door', g_box(0.8, 1.9, 0.06), M('#6b3e22'), (w / 2 - 0.7, 0.95, d / 2 + 0.03), parent=hs, ink=0.006)
    obj('knob', g_sphere(0.03, 8, 6), M('#e0b04a', 0.3, 0.8), (w / 2 - 0.42, 0.95, d / 2 + 0.08), parent=hs, ink=0)
    aw = grp('awn', (0, h1 - 0.25, d / 2 + 0.45), (0.35, 0, 0), hs)
    for k in range(int(w / 0.3)): obj('stripe', g_box(0.3, 0.03, 0.9), M(('#d62f2f', '#f4f2ec')[k % 2] if int(x) % 2 else ('#2f8a4a', '#f4f2ec')[k % 2]), (-w / 2 + 0.15 + k * 0.3, 0, 0), parent=aw, ink=0.002)
    obj('ac', g_rbox(0.6, 0.4, 0.35, 0.03), M('#eef0f2', 0.5), (-w / 2 + 0.6, 2.0, d / 2 + 0.18), parent=hs, ink=0.006)
    for k in range(3): obj('acg', g_box(0.5, 0.02, 0.01), M('#9aa3ab'), (-w / 2 + 0.6, 1.9 + k * 0.08, d / 2 + 0.36), parent=hs, ink=0)
    for k in range(2):
        pg = grp('pot', (-w / 2 + 0.4 + k * 0.5, 0.14, d / 2 + 0.4), parent=hs)
        obj('pt', g_cyl(0.14, 0.1, 0.24, 12), M('#c46a3a'), (0, 0.12, 0), parent=pg, ink=0.005)
        for j in range(5): obj('lf', g_cone(0.06, 0.4, 6), M('#3f9a45'), (math.cos(j * 1.3) * 0.05, 0.4, math.sin(j * 1.3) * 0.05), (math.cos(j * 1.3) * 0.4, 0, math.sin(j * 1.3) * 0.4), pg, ink=0.003)
    # laundry line under the window
    if floors > 1 and int(x * 3) % 2 == 0:
        ln = grp('line', (0, h1 + 0.35, d / 2 + 0.9), parent=hs)
        obj('rope', g_cyl(0.008, 0.008, w, 4), M('#f2f2f2'), (0, 0, 0), (0, 0, P2), ln, ink=0)
        for k in range(4):
            c = grp('cloth', (-w / 2 + 0.4 + k * (w - 0.8) / 3, 0, 0), parent=ln); LAUNDRY.append(c)
            obj('cl', g_box(0.34, 0.42, 0.02), M(['#f2c14e', '#d62f2f', '#4f7fb8', '#f4f2ec', '#7ac06a'][(k + int(x)) % 5]), (0, -0.22, 0), parent=c, ink=0.004)
    return hs
# row of houses (far side), skipping the bakery / store slots and the cross street
for x, w in [(-34, 3.4), (-30.5, 3.2), (-27, 3.4), (-23.6, 3.0), (-14.4, 3.2), (-7.6, 3.4), (-4.2, 3.2), (-0.8, 3.4), (2.6, 3.2), (6.0, 3.4), (9.4, 3.2), (12.7, 3.0), (21.3, 3.2), (24.7, 3.4), (28.1, 3.2), (31.5, 3.4)]:
    house(x, w, WALLC[int(abs(x) * 3) % len(WALLC)])
# near-side houses (behind the camera side, seen on reverse angles / foreground)
for x, w in [(-22, 3.2), (-16, 3.4), (-9, 3.2), (-2, 3.4), (5, 3.2), (11, 3.4), (22, 3.2)]:
    hs = house(x, w, WALLC[int(abs(x) * 5) % len(WALLC)], z=7.4); hs.rotation_euler = (0, math.pi, 0)
# cross-street houses (depth for the jeep shots)
for k in range(5):
    for sx in (-1, 1):
        hs = house(17 + sx * 4.6, 3.0, WALLC[(k * 3 + (sx > 0)) % len(WALLC)], z=-10 - k * 3.6, d=3.0); hs.rotation_euler = (0, -sx * P2, 0); hs.location = (17 + sx * 4.4, 0, -10.5 - k * 3.5)
# ---- bakery (x=-20) ----
BK = grp('bakery', (-20.0, 0, -6.2), parent=ST)
obj('bw', g_rbox(4.4, 3.0, 3.2, 0.03, 2), M('#f4e3c0', 0.8), (0, 1.5, 0), parent=BK, ink=0.014)
obj('bw2', g_rbox(4.6, 2.0, 3.4, 0.03, 2), M('#c98f5a', 0.8), (0, 4.0, 0.1), parent=BK, ink=0.014)
obj('chimney', g_box(0.4, 1.4, 0.4), M('#a85a3a'), (1.4, 5.6, -0.6), parent=BK, ink=0.008)
sign(BK, 'bakery', 2.6, 0.76, (0, 3.35, 1.72))
obj('counter', g_rbox(2.6, 1.0, 0.6, 0.03), M('#8a5a34'), (-0.5, 0.5, 1.9), parent=BK, ink=0.01)
obj('glass', g_box(2.4, 0.5, 0.5), mat_toon('#cfeaf5', 0.08, 0.6, '#cfeaf5', 0.15), (-0.5, 1.25, 1.9), parent=BK, ink=0.006)
for i in range(18): obj('bread', g_sphere(0.07, 10, 8), M('#c98a3a', 0.6), (-1.55 + (i % 9) * 0.26, 1.08 + (i // 9) * 0.12, 1.85 + (i % 2) * 0.1), parent=BK, ink=0.003, smooth=True, share='bread')
cal = grp('cal', (-1.3, 1.95, 1.62), parent=BK); obj('calp', g_plane(0.5, 0.62), mat_tex('calendar', unlit=True), (0, 0, 0), parent=cal, ink=0); obj('calb', g_box(0.54, 0.66, 0.02), M('#2e211d'), (0, 0, -0.012), parent=cal, ink=0)
CLK = grp('clock', (1.4, 2.55, 1.66), parent=BK)
obj('clkf', g_circle(0.42), mat_tex('clock', unlit=True), (0, 0, 0.0), parent=CLK, ink=0)
obj('clkr', g_torus(0.43, 0.04, 40, 8), M('#d62f2f', 0.4), (0, 0, 0.0), parent=CLK, ink=0.004)
HH = grp('hourh', (0, 0, 0.03), parent=CLK); obj('hh', g_box(0.04, 0.22, 0.02), M('#2e211d'), (0, 0.1, 0), parent=HH, ink=0)
MH = grp('minh', (0, 0, 0.045), parent=CLK); obj('mh', g_box(0.03, 0.34, 0.02), M('#2e211d'), (0, 0.16, 0), parent=MH, ink=0)
HH.rotation_euler = (0, 0, -0.35 * 2)
# ---- sari-sari store (x=-11) ----
SS = grp('sari', (-11.0, 0, -6.2), parent=ST)
obj('sw', g_rbox(3.6, 3.0, 3.2, 0.03, 2), M('#f6dc8a', 0.8), (0, 1.5, -0.2), parent=SS, ink=0.014)
obj('sw2', g_rbox(3.8, 2.0, 3.4, 0.03, 2), M('#9fd3c7', 0.8), (0, 4.0, -0.1), parent=SS, ink=0.014)
sign(SS, 'sari', 2.8, 0.82, (0, 3.35, 1.52), border='#ffd84a')
obj('ctr', g_rbox(3.0, 1.0, 0.7, 0.03), M('#2f6fd6', 0.6), (0, 0.5, 2.0), parent=SS, ink=0.012)
obj('ctrt', g_box(3.1, 0.06, 0.8), M('#e9e2cf'), (0, 1.02, 2.0), parent=SS, ink=0.006)
for k in range(14): obj('gr', g_cyl(0.015, 0.015, 1.3, 6), M('#2d3a3a'), (-1.4 + k * 0.215, 1.7, 1.45), parent=SS, ink=0, share='grille')
for k in range(6):   # candy jars
    obj('jar', g_cyl(0.11, 0.11, 0.28, 14), mat_toon('#dff2fb', 0.1, 0.6), (-1.2 + k * 0.32, 1.19, 2.15), parent=SS, ink=0.004)
    obj('cand', g_cyl(0.09, 0.09, 0.16, 12), M(['#d62f2f', '#f2b733', '#3aa65a', '#e3739a', '#2f6fd6', '#f27a2e'][k]), (-1.2 + k * 0.32, 1.14, 2.15), parent=SS, ink=0)
    obj('lid', g_cyl(0.115, 0.115, 0.04, 14), M('#d62f2f'), (-1.2 + k * 0.32, 1.35, 2.15), parent=SS, ink=0.003)
SNACKS = []
for k in range(10):   # hanging snack strips
    s_ = grp('snack', (-1.35 + k * 0.3, 2.35, 1.55), parent=SS); SNACKS.append(s_)
    for j in range(4): obj('pk', g_box(0.2, 0.17, 0.02), M(['#f2c14e', '#d62f2f', '#2f6fd6', '#3aa65a', '#f27a2e'][(k + j) % 5], 0.3, 0.5), (0, -j * 0.19, 0), parent=s_, ink=0.003)
# sleeping turtle on the counter
TUR = grp('turtle', (-10.3, 1.0, -4.0), parent=ST); PROP['turtle'] = TUR
obj('shell', g_sphere(0.17, 16, 10), M('#4f9a45', 0.5), (0, 0.06, 0), parent=TUR, ink=0.006, smooth=True).scale = (1, 0.55, 1.2)
for i in range(5): obj('hex', g_cyl(0.045, 0.045, 0.02, 6), M('#7fc06a'), (math.cos(i * 1.256) * 0.08, 0.15, math.sin(i * 1.256) * 0.1), (0.3 * math.sin(i * 1.256), 0, 0.3 * math.cos(i * 1.256)), TUR, ink=0.002)
obj('thead', g_sphere(0.065, 12, 8), M('#9fd07a'), (0, 0.06, 0.22), parent=TUR, ink=0.005, smooth=True)
for s_ in (-1, 1): obj('teye', g_box(0.03, 0.006, 0.01), M('#2e211d'), (s_ * 0.025, 0.08, 0.28), parent=TUR, ink=0)
obj('pillow', g_rbox(0.3, 0.06, 0.2, 0.03), M('#f2a7c3'), (0, 0.0, 0.25), parent=TUR, ink=0.004)
for k in range(4): obj('tleg', g_sphere(0.04, 8, 6), M('#9fd07a'), ((k % 2 - 0.5) * 0.25, 0.0, ((k // 2) - 0.5) * 0.25), parent=TUR, ink=0.003)
def zletter(name, col):
    g = grp(name, parent=ST); m = M(col, 0.4)
    obj('z1', g_box(0.1, 0.022, 0.02), m, (0, 0.05, 0), parent=g, ink=0.003); obj('z2', g_box(0.1, 0.022, 0.02), m, (0, -0.05, 0), parent=g, ink=0.003)
    obj('z3', g_box(0.13, 0.022, 0.02), m, (0, 0, 0), (0, 0, 0.8), g, ink=0.003); return g
for i in range(3): PROP['zz' + str(i)] = zletter('zz' + str(i), '#5f8fe8')
# ---- tambay bench (x=-5) + basketball hoop ----
BN = grp('bench', (-5.0, 0.14, -3.55), parent=ST)
obj('seat', g_box(2.2, 0.08, 0.45), M('#a8743f'), (0, 0.46, 0), parent=BN, ink=0.008)
obj('back', g_box(2.2, 0.35, 0.05), M('#a8743f'), (0, 0.75, -0.22), parent=BN, ink=0.008)
for sx in (-1, 1): obj('bl', g_box(0.08, 0.46, 0.4), M('#6b4a2a'), (sx * 0.95, 0.23, 0), parent=BN, ink=0.005)
obj('crate', g_box(0.5, 0.32, 0.36), M('#d62f2f'), (1.5, 0.16, 0.2), parent=BN, ink=0.006)
for k in range(6): obj('btl', g_cyl(0.035, 0.035, 0.24, 8), M('#5a2a1a', 0.2, 0.6), (1.32 + (k % 3) * 0.17, 0.42, 0.1 + (k // 3) * 0.17), parent=BN, ink=0.002)
obj('stool', g_cyl(0.18, 0.15, 0.4, 14), M('#2f6fd6', 0.4), (-1.6, 0.2, 0.3), parent=BN, ink=0.006)
HP = grp('hoop', (-1.6, 0, -4.4), parent=ST)
obj('hpost', g_cyl(0.06, 0.06, 3.2, 10), M('#2f6fd6'), (0, 1.6, 0), parent=HP, ink=0.006)
obj('bboard', g_box(1.0, 0.7, 0.04), M('#f4f2ec'), (0, 3.1, 0.25), parent=HP, ink=0.008)
obj('bsq', g_box(0.4, 0.3, 0.045), M('#d62f2f'), (0, 3.0, 0.25), parent=HP, ink=0)
obj('rim', g_torus(0.2, 0.015, 24, 6), M('#f27a2e'), (0, 2.85, 0.5), (P2, 0, 0), HP, ink=0)
# ---- electric posts with sagging tangled wires, corner signs on the near side ----
POSTS = []
for side, z in ((-1, -2.35), (1, 2.45)):
    for x in range(-34, 36, 6):
        if abs(x - 17) < 2 or (side > 0 and x == 14): continue
        p = grp('post', (x + (0.5 if side > 0 else 0), 0, z), parent=ST); POSTS.append((x + (0.5 if side > 0 else 0), z))
        obj('pole', g_cyl(0.09, 0.12, 6.2, 10), M('#bfb8ad'), (0, 3.1, 0), parent=p, ink=0.008)
        obj('arm', g_box(1.2, 0.08, 0.08), M('#6b5a48'), (0, 5.6, 0), parent=p, ink=0.004)
        if x % 12 == 0: obj('xfmr', g_cyl(0.22, 0.22, 0.6, 12), M('#8a949c', 0.4, 0.4), (0.25, 4.8, 0), parent=p, ink=0.006)
    pts = sorted([pp for pp in POSTS if pp[1] == z])
    for a, b in zip(pts, pts[1:]):
        for k in range(4):
            y0 = 5.55 - k * 0.18; sag = 0.5 + (k % 2) * 0.3
            path = [(a[0] + (b[0] - a[0]) * t, y0 - sag * 4 * t * (1 - t) + 0.05 * math.sin(t * 9 + k), z + (k - 1.5) * 0.08) for t in [i / 10 for i in range(11)]]
            obj('wire', g_tube(path, 0.012, 5), M('#1e1a1a'), (0, 0, 0), parent=ST, ink=0)
for name, x in (('kanto1', 2.5), ('kanto2', 7.0), ('kanto3', 12.0)):
    kp = grp('kp', (x, 0, 2.3), parent=ST)
    obj('kpole', g_cyl(0.05, 0.05, 2.8, 8), M('#2f8a4a'), (0, 1.4, 0), parent=kp, ink=0.005)
    sign(kp, name, 0.9, 0.35, (0, 2.55, 0.08), border='#ffffff')
# ---- trees, banana plants, a tricycle (foreground parallax) ----
for x, z in ((-26, -3.9), (-13.5, -4.0), (4.6, -3.9), (23.5, -3.9), (-18.5, 3.9), (8.5, 4.0), (-1.0, 3.9)):
    tr_ = grp('tree', (x, 0, z), parent=ST)
    obj('trunk', g_cyl(0.1, 0.16, 2.2, 8), M('#6a4428'), (0, 1.1, 0), parent=tr_, ink=0.008)
    for k in range(4): obj('crown', g_sphere(0.75 - k * 0.08, 12, 9), M(['#3f9a45', '#4fae50', '#5bbf5a', '#3a8a40'][k]), (math.cos(k * 1.7) * 0.45, 2.5 + (k % 2) * 0.35, math.sin(k * 1.7) * 0.35), parent=tr_, ink=0.012, smooth=True)
for x in (-24.5, -8.8, 14.0, 26.0):
    bp = grp('banana', (x, 0.14, -4.1), parent=ST)
    obj('bt', g_cyl(0.07, 0.1, 1.4, 8), M('#7fae5a'), (0, 0.7, 0), parent=bp, ink=0.006)
    for k in range(5): obj('bl', g_box(0.24, 0.02, 1.1), M('#5bbf5a'), (math.cos(k * 1.25) * 0.4, 1.45, math.sin(k * 1.25) * 0.4), (0.5, -k * 1.25, 0), bp, ink=0.004)
TRI = grp('trike', (-13.6, 0, 2.55), parent=ST)
obj('sidecar', g_rbox(1.2, 1.1, 1.0, 0.12, 3), M('#d62f2f', 0.4, 0.4), (0, 0.85, 0.45), parent=TRI, ink=0.012)
obj('sroof', g_rbox(1.4, 0.08, 1.2, 0.03), M('#f2c14e'), (0, 1.75, 0.45), parent=TRI, ink=0.008)
obj('moto', g_rbox(1.5, 0.45, 0.35, 0.1, 2), M('#2f6fd6', 0.4, 0.5), (0, 0.65, -0.35), parent=TRI, ink=0.01)
for p_ in ((-0.6, -0.35), (0.65, -0.35), (0.3, 0.9)): tire(TRI, (p_[0], 0.3, p_[1]), 0.3, False).rotation_euler = (0, P2, 0)
# ---- bike (Rodel's): length along +x, wheels spin about local z ----
def make_bike(parent, name):
    b = grp(name, parent=parent); fr = M('#2a9d9a', 0.35, 0.5); ch = M('#e8edf2', 0.15, 0.9)
    wh = []
    for x in (-0.52, 0.52):
        w = grp('bw', (x, 0.34, 0), parent=b); wh.append(w)
        obj('tyre', g_torus(0.3, 0.035, 32, 8), M('#1a1418', 0.8), (0, 0, 0), parent=w, ink=0.004, smooth=True)
        for k in range(4): obj('spoke', g_box(0.58, 0.012, 0.012), ch, (0, 0, 0), (0, 0, k * 0.785), w, ink=0)
        obj('hubb', g_cyl(0.04, 0.04, 0.08, 10), ch, (0, 0, 0), (P2, 0, 0), w, ink=0)
    for path in ([(-0.52, 0.34, 0), (-0.12, 0.9, 0), (0.38, 0.95, 0), (0.52, 0.34, 0)], [(-0.52, 0.34, 0), (0.0, 0.38, 0), (0.38, 0.95, 0)], [(0.0, 0.38, 0), (-0.14, 0.92, 0)]):
        obj('tube', g_tube(path, 0.03, 8), fr, (0, 0, 0), parent=b, ink=0.006)
    obj('seat', g_rbox(0.26, 0.06, 0.14, 0.03), M('#2e211d'), (-0.15, 0.96, 0), parent=b, ink=0.004)
    obj('bar', g_cyl(0.02, 0.02, 0.56, 8), ch, (0.4, 1.05, 0), (P2, 0, 0), b, ink=0.003)
    obj('stem', g_cyl(0.02, 0.02, 0.14, 6), ch, (0.39, 0.99, 0), parent=b, ink=0)
    obj('basket', g_rbox(0.3, 0.22, 0.34, 0.03), M('#c98f5a'), (0.68, 0.95, 0), parent=b, ink=0.005)
    obj('rack', g_box(0.5, 0.03, 0.3), ch, (-0.52, 0.94, 0), parent=b, ink=0.003)
    obj('lamp', g_sphere(0.05, 10, 8), mat_emit('#fff6c8', 2), (0.6, 1.0, 0), parent=b, ink=0.003)
    return b, wh
BIKE, BWH = make_bike(ST, 'bike'); PROP['bike'] = BIKE
BOXM = mat_tex('boxlabel', rough=0.7)
for i in range(12): PROP['sbox' + str(i)] = obj('sbox', g_uvbox(0.3, 0.14, 0.24), BOXM, parent=ST, ink=0.004, share='sbox')
# crash puffs (each its own fading material)
for i in range(10):
    m = mat_fade('#f4efe6'); PROP['puff' + str(i)] = obj('puffs', g_sphere(1.0, 12, 9), m, parent=ST, ink=0, smooth=True, shadow=False)
# taho yoke + buckets that follow the taho vendor
TY = grp('taho', parent=ST); PROP['taholoads'] = TY
obj('yoke', g_cyl(0.025, 0.025, 1.4, 6), M('#b07a3a'), (0, 1.25, 0.2), (0, 0, P2), TY, ink=0.003)
for sx in (-1, 1):
    obj('buck', g_cyl(0.2, 0.17, 0.4, 14), M('#d8dde3', 0.3, 0.7), (sx * 0.62, 0.55, 0.2), parent=TY, ink=0.006)
    obj('lidb', g_cyl(0.21, 0.21, 0.04, 14), M('#d62f2f'), (sx * 0.62, 0.77, 0.2), parent=TY, ink=0.003)
    obj('rope', g_cyl(0.006, 0.006, 0.5, 4), M('#2e211d'), (sx * 0.62, 1.0, 0.2), parent=TY, ink=0)
# ---- jeepney: length along z, front at +z ----
JP = grp('jeep', parent=ST); PROP['jeep'] = JP
SIL = mat_toon('#f2b733', 0.35, 0.4); SILV = mat_toon('#dfe5ea', 0.2, 0.8); CHR = mat_toon('#f2f6fa', 0.1, 0.95)
obj('jbody', g_rbox(1.9, 1.0, 4.6, 0.08, 3), SIL, (0, 1.0, -0.3), parent=JP, ink=0.016)
obj('jhood', g_rbox(1.7, 0.6, 1.2, 0.1, 3, 0.9, 0.9), SILV, (0, 0.85, 2.5), parent=JP, ink=0.014)
obj('jroof', g_rbox(2.05, 0.12, 4.8, 0.05, 2), M('#d62f2f', 0.4), (0, 2.08, -0.2), parent=JP, ink=0.012)
for sx in (-1, 1):
    obj('jside', g_plane(4.4, 0.55), mat_tex('jeepside', unlit=True), (sx * 0.96, 1.15, -0.3), (0, sx * P2, 0), JP, ink=0)
    for k in range(5): obj('jwin', g_box(0.04, 0.42, 0.7), mat_toon('#2a3440', 0.2, 0.5), (sx * 0.96, 1.74, -2.1 + k * 0.85), parent=JP, ink=0.004)
    for k in range(6): obj('jpost', g_box(0.05, 0.5, 0.06), CHR, (sx * 0.97, 1.78, -2.5 + k * 0.85), parent=JP, ink=0)
    obj('hl', g_sphere(0.13, 12, 9), mat_emit('#fff6c8', 4), (sx * 0.6, 0.95, 3.1), parent=JP, ink=0.004)
    obj('hlr', g_torus(0.14, 0.03, 20, 6), CHR, (sx * 0.6, 0.95, 3.08), parent=JP, ink=0)
    obj('mirror', g_sphere(0.08, 10, 8), CHR, (sx * 1.05, 1.6, 1.7), parent=JP, ink=0.003)
    for k in range(3): obj('horse', g_cone(0.05, 0.28, 8), CHR, (sx * (0.2 + k * 0.18), 1.32, 2.6 + k * 0.05), (-0.4, 0, 0), JP, ink=0.003)
obj('grille', g_box(1.2, 0.5, 0.05), mat_toon('#2a2a30'), (0, 0.75, 3.12), parent=JP, ink=0.004)
for k in range(6): obj('gbar', g_box(1.18, 0.03, 0.04), CHR, (0, 0.55 + k * 0.08, 3.15), parent=JP, ink=0)
obj('bumper', g_rbox(2.0, 0.18, 0.2, 0.06), CHR, (0, 0.45, 3.2), parent=JP, ink=0.006)
sign(JP, 'jeepsign', 1.7, 0.42, (0, 2.42, 1.95), border='#2f6fd6')
obj('wshield', g_box(1.7, 0.05, 0.05), CHR, (0, 1.55, 1.95), parent=JP, ink=0.003)
obj('wheel_s', g_torus(0.17, 0.025, 20, 6), M('#2e211d'), (0.45, 1.3, 1.75), (1.0, 0, 0), JP, ink=0)
obj('seat_s', g_rbox(0.6, 0.5, 0.45, 0.06), M('#8a2a2a'), (0.45, 1.05, 1.35), parent=JP, ink=0.005)
for i in range(3): obj('rrail', g_cyl(0.025, 0.025, 4.4, 6), CHR, (-0.9 + i * 0.9, 2.22, -0.3), (P2, 0, 0), JP, ink=0)
JWH = [tire(JP, (sx * 0.95, 0.38, z), 0.38, False) for sx in (-1, 1) for z in (1.9, -1.8)]
# ---- clouds, birds, background hills ----
CLOUDS = []
for i in range(10):
    c = grp('cloud', (-40 + i * 9, 11 + (i % 3) * 1.5, -30 - (i % 2) * 8), parent=ST); CLOUDS.append(c)
    for k in range(4): obj('cp', g_sphere(1.6 - k * 0.25, 12, 8), M('#ffffff', 0.9), (k * 1.3 - 1.8, 0.3 * (k % 2), 0), parent=c, ink=0.012, smooth=True)
for i in range(6): obj('hill', g_sphere(9.0, 16, 10), M(['#7fb86a', '#6aa85a'][i % 2]), (-45 + i * 18, -4.5, -48), parent=ST, ink=0.02, smooth=True).scale = (1.4, 0.8, 0.5)
BIRDS = []
for i in range(6):
    b_ = grp('bird', parent=ST); BIRDS.append(b_)
    obj('bb', g_sphere(0.07, 8, 6), M('#2e211d'), (0, 0, 0), parent=b_, ink=0)
    for s_ in (-1, 1): obj('bw', g_box(0.22, 0.012, 0.09), M('#2e211d'), (s_ * 0.12, 0, 0), parent=b_, ink=0)

# ======================= THE OTHER WORLD =======================
SET_X['other'] = 100; OW = grp('set_other', (100, 0, 0)); SETS['other'] = OW
SET_LOOK['other'] = ('#8f9cf0', 1.0, 2.2, (0.95, 0.9, 1.0))
obj('ground', g_plane(120, 120), M('#4fb89a', 0.85), (0, 0, -20), (-P2, 0, 0), OW, ink=0)
for i in range(160):   # grass tufts + tiny glowing flowers
    x = (rr() - 0.5) * 30; z = 6 - rr() * 40
    if abs(x) < 1.6: continue
    obj('tuft', g_cone(0.07, 0.25 + rr() * 0.2, 5), M(['#3a9a7a', '#5fd0a8', '#2f8a6a'][i % 3]), (x, 0.1, z), parent=OW, ink=0.003, share='tuft%d' % (i % 3))
    if i % 4 == 0: obj('flw', g_sphere(0.05, 8, 6), mat_emit(['#ff8ad8', '#ffe27a', '#7af0ff'][i % 3], 2.5), (x + 0.1, 0.28, z), parent=OW, ink=0, share='flw%d' % (i % 3))
# shiny blue stone road
STONE = [mat_toon(c, 0.14, 0.85) for c in ('#3f7fe0', '#4f8ff0', '#356fd0', '#5a9af5')]
for row in range(44):
    z = 4.5 - row * 0.58; off = 0.0 if row % 2 else 0.29
    for k in range(5):
        x = -1.2 + off + k * 0.58
        if x > 1.25: continue
        obj('stone', g_rbox(0.52, 0.09, 0.5, 0.06, 2), STONE[(row * 3 + k) % 4], (x, 0.045, z), (0, (rr() - 0.5) * 0.1, 0), OW, ink=0.004, share='stone%d' % ((row * 3 + k) % 4))
for sx in (-1, 1):   # glowing mushroom edging
    for k in range(16):
        mg = grp('mush', (sx * (1.6 + (k % 2) * 0.3), 0, 4 - k * 1.5), parent=OW)
        obj('mst', g_cyl(0.05, 0.07, 0.3, 8), M('#f4efe6'), (0, 0.15, 0), parent=mg, ink=0.004)
        obj('mcap', g_sphere(0.16, 12, 8), mat_toon(['#ff6ad5', '#7af0ff', '#ffd84a'][k % 3], 0.3, 0.3, ['#ff6ad5', '#7af0ff', '#ffd84a'][k % 3], 1.2), (0, 0.32, 0), parent=mg, ink=0.006, smooth=True).scale = (1, 0.6, 1)
# singing ube trees (faces on the +z side, turned toward the road)
TREES = []
for sx, z, s in ((1, -4.2, 1.0), (-1, -5.5, 1.1), (1, -9.0, 1.2), (-1, -11.0, 1.0), (1, -13.5, 1.1), (-1, -15.5, 1.2), (1, 0.8, 0.9), (-1, -1.2, 1.0)):
    tg = grp('ube', (sx * (2.6 + (s - 1) * 2), 0, z), (0, -sx * 0.5, 0), OW)
    obj('utr', g_tube([(0, 0, 0), (0.15, 0.8, 0), (-0.1, 1.5, 0), (0.05, 2.0, 0)], 0.14 * s, 8), M('#6a4a7a'), (0, 0, 0), parent=tg, ink=0.008)
    for k in range(5): obj('ucr', g_sphere((0.95 - k * 0.12) * s, 14, 10), M(['#8a4fd0', '#9d62e0', '#7a3fc0', '#b07af0', '#8a4fd0'][k]), (math.cos(k * 1.3) * 0.5 * s, (2.6 + (k % 2) * 0.3) * s, math.sin(k * 1.3) * 0.3 * s - 0.2), parent=tg, ink=0.012, smooth=True)
    fy = 2.6 * s; fz = 0.95 * s
    for ex in (-1, 1):
        obj('ueye', g_sphere(0.14 * s, 12, 8), M('#ffffff', 0.4), (ex * 0.25 * s, fy + 0.25 * s, fz - 0.05), parent=tg, ink=0.005, smooth=True)
        obj('upup', g_sphere(0.07 * s, 10, 6), M('#1a1418'), (ex * 0.25 * s, fy + 0.25 * s, fz + 0.07), parent=tg, ink=0, smooth=True)
    mo = obj('umouth', g_sphere(0.22 * s, 14, 8), M('#3a1030'), (0, fy - 0.2 * s, fz), parent=tg, ink=0.006, smooth=True); mo.scale = (1, 0.25, 0.4)
    for k in range(5): obj('fruit', g_sphere(0.1, 10, 8), mat_toon('#ffe27a', 0.3, 0.3, '#ffe27a', 0.8), (math.cos(k * 2.1) * 0.8 * s, (2.1 + (k % 3) * 0.5) * s, math.sin(k * 2.1) * 0.6 * s + 0.3), parent=tg, ink=0.003, smooth=True)
    TREES.append((tg, mo, s))
NOTES = []
for i in range(14):
    ng = grp('note', parent=OW); col = ['#ffe27a', '#ff8ad8', '#7af0ff', '#ffffff'][i % 4]; m = mat_toon(col, 0.3, 0.3, col, 1.4)
    obj('nh', g_sphere(0.09, 10, 8), m, (0, 0, 0), parent=ng, ink=0.004, smooth=True).scale = (1.25, 0.9, 0.8)
    obj('ns', g_box(0.025, 0.3, 0.025), m, (0.1, 0.15, 0), parent=ng, ink=0.003)
    obj('nf', g_box(0.12, 0.04, 0.025), m, (0.15, 0.29, 0), (0, 0, -0.4), ng, ink=0.003)
    NOTES.append(ng)
# three moons (+ craters), stars, floating islands
MOONS = []
for (x, y, z, r, col) in ((-9, 13, -60, 4.2, '#fff4c2'), (3, 19, -62, 3.0, '#ffb8e6'), (12, 11, -58, 2.2, '#b8f4ff')):
    mg = grp('moon', (x, y, z), parent=OW)
    obj('mn', g_sphere(r, 24, 16), mat_toon(col, 0.6, 0.1, col, 0.35), (0, 0, 0), parent=mg, ink=0.05, smooth=True)
    for k in range(5): obj('cr', g_sphere(r * 0.2, 12, 8), mat_toon('#c9a8b8', 0.7, 0.1, col, 0.1), (math.cos(k * 1.9) * r * 0.55, math.sin(k * 1.9) * r * 0.5, r * 0.82), parent=mg, ink=0.02, smooth=True).scale = (1, 1, 0.3)
    MOONS.append((mg, (x, y, z)))
for i in range(70):
    a = rr() * math.pi - math.pi / 2; e = 0.15 + rr() * 0.9
    obj('star', g_octa(0.12 + rr() * 0.15), mat_emit(['#ffffff', '#ffe27a', '#7af0ff'][i % 3], 4), (math.sin(a) * 70 * math.cos(e), 70 * math.sin(e), -math.cos(a) * 70 * math.cos(e) - 10), parent=OW, ink=0, share='star%d' % (i % 3), shadow=False)
ISL = []
for i, (x, y, z) in enumerate(((-12, 8, -30), (10, 10, -36), (-5, 13, -45), (16, 6, -22))):
    ig = grp('isl', (x, y, z), parent=OW); ISL.append((ig, (x, y, z)))
    obj('rock', g_cone(1.6, 2.4, 9), M('#8a6a5a'), (0, -1.2, 0), (math.pi, 0, 0), ig, ink=0.02)
    obj('top', g_cyl(1.7, 1.6, 0.35, 12), M('#5fd0a8'), (0, 0.15, 0), parent=ig, ink=0.015)
    obj('itree', g_sphere(0.7, 12, 8), M('#b07af0'), (0.4, 1.0, 0), parent=ig, ink=0.012, smooth=True)
    obj('fall', g_box(0.25, 2.5, 0.05), mat_toon('#9fe6ff', 0.1, 0.5, '#9fe6ff', 0.6), (1.4, -1.0, 0.6), parent=ig, ink=0)
# gate + lanterns + mushroom village beyond
GT = grp('gate', (0, 0, -20.2), parent=OW)
for sx in (-1, 1):
    obj('pil', g_rbox(0.7, 3.4, 0.7, 0.08, 2), M('#b8a6e8'), (sx * 2.0, 1.7, 0), parent=GT, ink=0.014)
    obj('cap', g_rbox(0.9, 0.25, 0.9, 0.06, 2), M('#8a74d0'), (sx * 2.0, 3.5, 0), parent=GT, ink=0.01)
    obj('orb', g_sphere(0.22, 14, 10), mat_emit('#7af0ff', 3), (sx * 2.0, 3.85, 0), parent=GT, ink=0.005)
obj('arch', g_torus(2.0, 0.22, 40, 10, math.pi), M('#9d86e0'), (0, 3.4, 0), parent=GT, ink=0.014)
for k in range(5):
    a = math.pi * (0.15 + 0.7 * k / 4)
    lg = grp('lant', (math.cos(a) * 2.0, 3.4 + math.sin(a) * 2.0 - 0.45, 0.1), parent=GT)
    obj('lstr', g_cyl(0.008, 0.008, 0.3, 4), M('#2e211d'), (0, 0.2, 0), parent=lg, ink=0)
    obj('lbody', g_sphere(0.16, 12, 9), mat_toon(['#ff8ad8', '#ffe27a', '#7af0ff'][k % 3], 0.3, 0.2, ['#ff8ad8', '#ffe27a', '#7af0ff'][k % 3], 2.5), (0, 0, 0), parent=lg, ink=0.004, smooth=True).scale = (1, 1.3, 1)
lamp(GT, 0, 2.6, 1.2, energy=260, col=(0.6, 0.9, 1.0), r=0.6)
for i in range(9):
    x = -9 + i * 2.3 + (i % 2) * 0.5; z = -26 - (i % 3) * 3.5
    mh = grp('mhouse', (x, 0, z), parent=OW); col = ['#ff8ad8', '#ffd84a', '#7af0ff', '#b07af0'][i % 4]
    obj('mstem', g_cyl(0.8, 1.0, 2.2, 14), M('#f4efe6'), (0, 1.1, 0), parent=mh, ink=0.012)
    obj('mcap', g_sphere(1.6, 16, 10), M(col), (0, 2.4, 0), parent=mh, ink=0.016, smooth=True).scale = (1, 0.55, 1)
    obj('mwin', g_circle(0.25), mat_emit('#fff1a8', 2.5), (0.0, 1.4, 0.98), parent=mh, ink=0)
    obj('mdoor', g_box(0.5, 0.9, 0.05), M('#6a4a7a'), (0.35, 0.45, 0.99), parent=mh, ink=0.004)
# welcome board (on two posts, left of the old man)
WB = grp('wboard', (-0.8, 0, -18.75), parent=OW)
for sx in (-1, 1): obj('wpost', g_cyl(0.05, 0.06, 2.3, 8), M('#8a5a34'), (sx * 0.5, 1.15, -0.04), parent=WB, ink=0.005)
sign(WB, 'welcome', 1.1, 1.2, (0, 1.7, 0.0), border='#7b4fb8')
# fallen bike + floating boxes
BIKE2, BWH2 = make_bike(OW, 'bike2'); PROP['bike2'] = BIKE2
for i in range(12): PROP['obox' + str(i)] = obj('obox', g_uvbox(0.3, 0.14, 0.24), mat_tex('boxlabel', rough=0.7, unlit=True), parent=OW, ink=0.004, share='obox')
# ice crystals (nanlamig) around Rodel's spot near the old man
ICE = []
for i in range(9):
    ICE.append(obj('ice', g_octa(0.09), mat_toon('#dff6ff', 0.05, 0.9, '#bfefff', 0.6), (0, 0, 0), parent=OW, ink=0.004, share='ice'))
# light rings for the final spectacle
ORINGS = []
for i in range(3):
    m = mat_fade(['#7af0ff', '#ff8ad8', '#ffe27a'][i], emit=True); ORINGS.append((obj('oring', g_torus(1.0, 0.05, 48, 8), m, (0, 7, -22), parent=OW, ink=0, shadow=False), m))
lamp(OW, 2.5, 2.5, -4.5, energy=180, col=(0.85, 0.6, 1.0), r=0.8)
lamp(OW, -2.0, 2.2, 1.5, energy=120, col=(0.6, 0.95, 1.0), r=0.8)
lamp(OW, 0.6, 2.4, -16.5, energy=160, col=(1.0, 0.85, 0.7), r=0.8)

def animate_sets(f, setname, props=None):
    """Per-frame life for each set. Something always moves (clouds, birds, laundry, wires; trees, notes, moons, islands, fireflies)."""
    P = props or {}
    for k_, o_ in PROP.items():     # props the story doesn't place this frame stay hidden
        if k_ not in P and k_ not in ('turtle',): show(o_, False)
    if setname == 'street':
        for i, c in enumerate(CLOUDS): c.location = (-40 + i * 9 + f * 0.012, c.location[1], c.location[2])
        for i, b_ in enumerate(BIRDS):
            a = f * 0.02 + i * 1.05; b_.location = (math.cos(a) * 9 + (i - 3) * 4, 7.5 + math.sin(a * 1.7) * 0.8 + i * 0.3, -9 + math.sin(a) * 4); b_.rotation_euler = (0, -a, 0)
            for k, w in enumerate(b_.children[1:]): w.rotation_euler = (0, 0, (1 if k else -1) * 0.6 * math.sin(f * 0.6 + i))
        for i, c in enumerate(LAUNDRY): c.rotation_euler = (0.18 * math.sin(f * 0.09 + i), 0, 0.05 * math.sin(f * 0.07 + i * 2))
        for i, s_ in enumerate(SNACKS): s_.rotation_euler = (0.06 * math.sin(f * 0.11 + i), 0, 0.05 * math.sin(f * 0.08 + i))
        ws = P.get('wspin', f * 0.2)
        for w in BWH: w.rotation_euler = (0, 0, -ws)
        js = P.get('jspin', 0)
        for w in JWH: w.rotation_euler = (js, P2, 0) if False else (js, 0, 0)
        if 'clockmin' in P: MH.rotation_euler = (0, 0, P['clockmin'] * 2 * math.pi / 2)
        # bakery chimney smoke (fx pool puffs)
        for i, p in enumerate(SMOKE):
            t = ((f * 0.012 + i / len(SMOKE)) % 1.0); o = p['o']; o.hide_render = False
            o.location = (-18.6 + t * 0.6, 7.2 + t * 2.0 - 6.2 + 6.2, -6.8); o.scale = (0.25 + t * 0.5,) * 3; set_alpha(p['m'], 0.7 * (1 - t))
    else:
        for o in SMOKE: o['o'].hide_render = True
    if setname == 'other':
        sing = P.get('sing', 0)
        for i, (tg, mo, s) in enumerate(TREES):
            tg.rotation_euler = (0.03 * math.sin(f * 0.05 + i), tg.rotation_euler[1], 0.04 * math.sin(f * 0.04 + i))
            op = 0.25 + (0.9 * abs(math.sin(f * 0.22 + i * 0.9)) if sing else 0.05 * math.sin(f * 0.1 + i))
            mo.scale = (1.0, op, 0.4)
        for i, ng in enumerate(NOTES):
            tg, mo, s = TREES[i % 4] if i % 2 == 0 else TREES[[0, 2, 6, 7][i % 4]]
            t = ((f * 0.012 + i * 0.37) % 1.0)
            base = tg.location
            show(ng, bool(sing))
            ng.location = (base[0] + 0.6 * math.sin(t * 6 + i), (2.4 + t * 2.2) * s, base[2] + 1.0 + t * 0.3); ng.rotation_euler = (0, 0, 0.4 * math.sin(f * 0.2 + i)); ng.scale = (min(1, t * 6) * (1 - max(0, t - 0.85) * 6),) * 3
        al = P.get('align', 0)
        for i, (mg, (x, y, z)) in enumerate(MOONS):
            tx, ty = (0, 9 + i * 7.5)[0], 9 + i * 7.5
            mg.location = (x + (tx - x) * al, y + (ty - y) * al + 0.3 * math.sin(f * 0.02 + i), z)
            mg.rotation_euler = (0, f * 0.003 * (i + 1), 0)
        for i, (ig, (x, y, z)) in enumerate(ISL): ig.location = (x, y + 0.4 * math.sin(f * 0.03 + i * 1.7), z); ig.rotation_euler = (0, f * 0.002 * (1 + i % 2), 0)
        for i, (r_, m) in enumerate(ORINGS):
            t = P.get('rings', -1) - i * 0.18
            show(r_, t > 0)
            if t > 0: r_.location = (0, 8.5, -22); r_.scale = (1.5 + t * 14,) * 3; set_alpha(m, max(0.0, 0.9 - t * 0.8))
        fr = P.get('frost', 0)
        for i, o in enumerate(ICE):
            show(o, fr > 0.01); a = i * 0.7 + f * 0.05
            o.location = (-0.25 + math.cos(a) * 0.75, 0.25 + (i % 4) * 0.2 + 0.05 * math.sin(f * 0.2 + i), -16.9 + math.sin(a) * 0.35); o.scale = (fr,) * 3; o.rotation_euler = (f * 0.05, f * 0.07 + i, 0)
        ws = P.get('wspin2', f * 0.05)
        for w in BWH2: w.rotation_euler = (0, 0, -ws)
        for i, a_ in enumerate(AMB):   # fireflies
            o = a_['o']; o.hide_render = False; px, py, pz = a_['p']
            o.location = (px + 0.3 * math.sin(f * 0.03 + a_['k']), py * 0.6 + 0.2 * math.sin(f * 0.05 + a_['k']) - 0.2, pz * 2.5 - 4 + 0.3 * math.cos(f * 0.04 + a_['k'])); o.scale = (0.03 + 0.015 * math.sin(f * 0.3 + a_['k']),) * 3
    else:
        for a_ in AMB: a_['o'].hide_render = True

# render speed on CPU (measured: 4 samples + half shadow resolution + no raytracing = ~9.5 s/frame at 1080x1920, same look)
if ENGINE == 'EEVEE':
    for k_, v_ in [('use_raytracing', False), ('use_gtao', False), ('shadow_ray_count', 1), ('shadow_step_count', 2), ('shadow_resolution_scale', 0.5)]:
        try: setattr(S.eevee, k_, v_)
        except Exception: pass
