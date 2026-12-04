# Blender stage, part 2: detailed multi-part beveled 3D PBR prop generators.
# Raw primitive blockouts (single-cone trees, plain spheres, untextured boxes) are banned here.
# Includes: cars (chassis, pillars, hollow interior seats, recessed reflective glass, wipers,
# mirrors, chrome trim, tires with hubcaps & valve stems), multi-story brick buildings
# (recessed windows, venetian blinds, sills/lintels, awnings, crisp readable signboards),
# street dressing (herringbone sidewalks, curbs, double-yellow roads, streetlamps, hydrants,
# street signs, benches, multi-branch layered trees, planters, bins, bistro sets, clouds),
# indoor furniture, animated cutaway props (notebook, calendar, clock), and clue highlights.

DARKW = mat_wood('#3b2416', '#21130b', scale=4.0)
CLUE_PROPS = {}

def g_rbox(w, h, d, r=0.04, seg=3, top_x=1.0, top_z=1.0, top_dz=0.0, top_dx=0.0):
    """Beveled / tapered 3D box (safe clamp_overlap, UV layer included)."""
    bm = g_box(w, h, d)
    for v in bm.verts:
        if v.co.y > 0:
            v.co.x = v.co.x * top_x + top_dx
            v.co.z = v.co.z * top_z + top_dz
    if r > 0:
        off = min(r, abs(w) * 0.42, abs(h) * 0.42, abs(d) * 0.42)
        if off > 1e-5:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=off, segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def sign_mat(name, lines, bg, fg, w=1024, h=320, border='#f0c75a'):
    """Load exporter-generated sign texture if present, otherwise return a PBR painted backing material."""
    p = os.path.join(DATA, 'tex', name + '.png')
    return mat_tex(name, unlit=True) if os.path.exists(p) else mat_painted_metal(bg, rough=0.45, metallic=0.18)

def make_signboard(
    parent,
    name,
    lines,
    w=2.8,
    h=0.68,
    bg='#1c362e',
    fg='#f7ebd2',
    border='#d4a64a',
    loc=(0, 0, 0),
    rot=(0, 0, 0),
    depth=0.09,
    lit=0.0,
    font_style='display',
    lamps=False,
    subtitle=None,
):
    """Crisp beveled framed signboard with readable extruded 3D typography (or DATA/tex/<name>.png)."""
    g = grp(f'sign_{name}', loc, rot, parent)
    m_frame = mat_painted_metal(border, rough=0.32, metallic=0.68)
    m_back = mat_painted_metal(bg, rough=0.44, metallic=0.14)
    m_dark = mat_painted_metal('#1a1f24', rough=0.42, metallic=0.75)

    # Outer beveled metal/wood molding box + recessed inner panel
    bt = max(0.022, min(0.055, h * 0.085))
    obj('s_back', g_rbox(w, h, depth * 0.65, r=0.012, seg=2), m_back, (0, 0, -depth * 0.18), parent=g)
    obj('s_top', g_rbox(w + bt * 1.4, bt, depth, r=0.008, seg=2), m_frame, (0, h / 2, 0), parent=g)
    obj('s_bot', g_rbox(w + bt * 1.4, bt, depth, r=0.008, seg=2), m_frame, (0, -h / 2, 0), parent=g)
    obj('s_lft', g_rbox(bt, h + bt, depth, r=0.008, seg=2), m_frame, (-w / 2, 0, 0), parent=g)
    obj('s_rgt', g_rbox(bt, h + bt, depth, r=0.008, seg=2), m_frame, (w / 2, 0, 0), parent=g)
    # Corner rivets / rosettes
    for sx in (-1, 1):
        for sy in (-1, 1):
            obj('s_riv', g_cyl(bt * 0.30, bt * 0.30, depth * 0.25, 10), m_frame, (sx * (w / 2 - bt * 0.8), sy * (h / 2 - bt * 0.8), depth * 0.20), (P2, 0, 0), g, shadow=False)

    tex_path = os.path.join(DATA, 'tex', name + '.png')
    if os.path.exists(tex_path):
        obj('s_face', g_plane(w - bt, h - bt), mat_tex(name, unlit=(lit > 0)), (0, 0, depth * 0.18), parent=g, shadow=False)
    else:
        txt_lines = [lines] if isinstance(lines, str) else list(lines)
        text_body = '\n'.join(txt_lines)
        n_ln = max(1, len(txt_lines))
        pad_w = (w - bt * 2.0) * 0.94
        avail_h = (h - bt * 1.8) * (0.74 if subtitle else 0.86)
        fsize = avail_h / (n_ln * 0.92)
        y_off = h * 0.09 if subtitle else 0.0

        rlit = round(float(lit), 2)
        skey = ('sfg', fg, rlit)
        if skey in MATS:
            m_fg = MATS[skey]
        else:
            m_fg = bpy.data.materials.new(f'sfg_{fg}')
            m_fg.use_nodes = True
            _fb = m_fg.node_tree.nodes['Principled BSDF']
            _fb.inputs['Base Color'].default_value = hexc(fg)
            _fb.inputs['Roughness'].default_value = 0.34
            _fb.inputs['Specular IOR Level'].default_value = 0.45
            _fb.inputs['Emission Color'].default_value = hexc(fg)
            _fb.inputs['Emission Strength'].default_value = 0.24 + (rlit * 0.9 if rlit > 0 else 0.0)
            if rlit > 0:
                register_practical_emit(_fb.inputs['Emission Strength'], 0.35 + rlit * 1.15, kind='window')
            MATS[skey] = m_fg
        m_sh = mat_toon('#0c0f12', rough=0.85, ao=False)
        # Drop shadow offset slightly behind and down-right for instant street readability
        make_text_3d(f'{name}_sh', text_body, m_sh, size=fsize, extrude=0.004, bevel=0.001,
                     loc=(fsize * 0.045, y_off - fsize * 0.045, depth * 0.16), parent=g,
                     style=font_style, max_width=pad_w)
        make_text_3d(f'{name}_tx', text_body, m_fg, size=fsize, extrude=0.011, bevel=0.002,
                     loc=(0, y_off, depth * 0.175), parent=g,
                     style=font_style, max_width=pad_w)
        if subtitle:
            sub_m = mat_toon(border, rough=0.35, emit=border, emit_s=0.12, ao=False)
            make_text_3d(f'{name}_sub', subtitle, sub_m, size=min(fsize * 0.42, h * 0.16),
                         extrude=0.005, bevel=0.001,
                         loc=(0, -h * 0.27, depth * 0.17), parent=g,
                         style='sans', spacing=1.18, max_width=pad_w * 0.88)

    if lamps:
        n_l = 2 if w < 3.4 else 3
        for i in range(n_l):
            lx = -w * 0.34 + (w * 0.68) * (i / max(1, n_l - 1))
            arm_pts = [(lx, h / 2 + 0.04, -0.02), (lx, h / 2 + 0.18, 0.12), (lx, h / 2 + 0.22, 0.32), (lx, h / 2 + 0.12, 0.40)]
            obj('sl_arm', g_tube(arm_pts, 0.013, 8), m_dark, parent=g)
            shade_p = [(0.022, 0.05), (0.045, 0.03), (0.095, -0.02), (0.105, -0.04)]
            obj('sl_sh', g_lathe(shade_p, 16), m_dark, (lx, h / 2 + 0.09, 0.40), (-0.42, 0, 0), g, smooth=True)
            bm_bulb = mat_emit('#ffdfa0', s=4.2, practical_kind='lamp')
            obj('sl_blb', g_sphere(0.032, 10, 8), bm_bulb, (lx, h / 2 + 0.06, 0.38), parent=g, smooth=True, shadow=False)
    return g

# ---------------- Upgraded Indoor Furniture & Rooms ----------------
def room(parent, w, d, h, wallmat, floormat, ceilcol='#2f2724', ink_trim='#5c3a22', wainscot=True):
    """Detailed interior room with floor, walls, baseboard, crown molding, and optional wood wainscoting."""
    obj('fl', g_plane(w, d), floormat, (0, 0, 0), (-P2, 0, 0), parent)
    obj('wb', g_plane(w, h), wallmat, (0, h / 2, -d / 2), (0, 0, 0), parent)
    obj('wl', g_plane(d, h), wallmat, (-w / 2, h / 2, 0), (0, P2, 0), parent)
    obj('wr', g_plane(d, h), wallmat, (w / 2, h / 2, 0), (0, -P2, 0), parent)
    obj('NOCEIL', g_plane(w, d), mat_stucco(ceilcol, '#1e1917'), (0, h, 0), (P2, 0, 0), parent)
    trim_m = mat_wood(ink_trim, '#2c1a0e', scale=4.5)
    # Baseboards + crown molding on all three visible walls
    for nm, dims, loc in (
        ('bb_b', (w, 0.16, 0.045), (0, 0.08, -d / 2 + 0.022)),
        ('bb_l', (0.045, 0.16, d), (-w / 2 + 0.022, 0.08, 0)),
        ('bb_r', (0.045, 0.16, d), (w / 2 - 0.022, 0.08, 0)),
        ('cr_b', (w, 0.14, 0.08), (0, h - 0.07, -d / 2 + 0.04)),
        ('cr_l', (0.08, 0.14, d), (-w / 2 + 0.04, h - 0.07, 0)),
        ('cr_r', (0.08, 0.14, d), (w / 2 - 0.04, h - 0.07, 0)),
    ):
        obj(nm, g_rbox(*dims, r=0.008, seg=2), trim_m, loc, parent=parent)
    if wainscot:
        wh = 0.96
        obj('ws_rail_b', g_rbox(w, 0.055, 0.05, r=0.008, seg=2), trim_m, (0, wh, -d / 2 + 0.025), parent=parent)
        obj('ws_rail_l', g_rbox(0.05, 0.055, d, r=0.008, seg=2), trim_m, (-w / 2 + 0.025, wh, 0), parent=parent)
        obj('ws_rail_r', g_rbox(0.05, 0.055, d, r=0.008, seg=2), trim_m, (w / 2 - 0.025, wh, 0), parent=parent)
        panel_m = mat_wood('#4d301d', '#2f1c10', scale=5.0)
        n_pan = max(3, int(w / 0.95))
        pw = (w - 0.4) / n_pan
        for i in range(n_pan):
            px = -w / 2 + 0.2 + (i + 0.5) * pw
            obj('ws_p', g_rbox(pw * 0.80, wh - 0.30, 0.025, r=0.008, seg=2), panel_m, (px, 0.54, -d / 2 + 0.015), parent=parent)

def lamp(parent, x, y, z, energy=95, col=(1.0, 0.80, 0.55), r=0.18, practical_kind='lamp'):
    """Practical warm point light with realistic inverse-square falloff, registered with mood presets."""
    L = bpy.data.lights.new('pl', 'POINT')
    L.energy = energy
    L.color = col
    L.shadow_soft_size = r
    lo = bpy.data.objects.new('pl', L)
    S.collection.objects.link(lo)
    lo.parent = parent
    lo.location = (x, y, z)
    if practical_kind:
        register_practical_light(L, energy, kind=practical_kind)
    return lo

def desk(parent, x, z, col='#6f4425', w=1.55, d=0.78, h=0.76, banker_lamp=True):
    """Beveled executive wood desk with side drawer pedestals, brass pulls, leather blotter, and optional lamp."""
    g = grp('desk', (x, 0, z), parent=parent)
    mw = mat_wood(col, '#3d2211', scale=3.8, axis='X')
    md = mat_wood('#472a16', '#28160b', scale=4.2, axis='Y')
    mbr = mat_chrome('#d4a84a', rough=0.22, metallic=0.92)
    obj('d_top', g_rbox(w, 0.055, d, r=0.014, seg=3), mw, (0, h, 0), parent=g)
    obj('d_mod', g_rbox(w - 0.14, 0.04, d - 0.10, r=0.008, seg=2), md, (0, h - 0.045, 0), parent=g)
    # Modesty panel + two drawer pedestals
    obj('d_back', g_rbox(w - 0.86, h - 0.18, 0.035, r=0.006, seg=2), md, (0, (h - 0.10) / 2, -d / 2 + 0.10), parent=g)
    for sx in (-1, 1):
        px = sx * (w / 2 - 0.24)
        obj('d_ped', g_rbox(0.40, h - 0.09, d - 0.12, r=0.012, seg=2), md, (px, (h - 0.09) / 2 + 0.04, 0), parent=g)
        for row in range(3):
            dy = 0.16 + row * 0.20
            obj('d_drw', g_rbox(0.34, 0.165, 0.025, r=0.006, seg=2), mw, (px, dy, d / 2 - 0.055), parent=g)
            obj('d_hdl', g_rbox(0.09, 0.018, 0.025, r=0.005, seg=2), mbr, (px, dy, d / 2 - 0.032), parent=g)
    # Leather writing blotter
    obj('d_pad', g_rbox(w * 0.44, 0.008, d * 0.54, r=0.003, seg=1), mat_fabric('#1d3d30', '#122920', scale=48.0), (0, h + 0.031, 0.04), parent=g)
    if banker_lamp:
        lx, lz = -w * 0.34, -d * 0.20
        obj('bl_base', g_lathe([(0.095, 0), (0.092, 0.02), (0.055, 0.04), (0.018, 0.06)], 18), mbr, (lx, h + 0.028, lz), parent=g, smooth=True)
        obj('bl_stem', g_cyl(0.012, 0.014, 0.30, 12), mbr, (lx, h + 0.19, lz), parent=g, smooth=True)
        sh_m = mat_toon('#1c7a48', rough=0.18, spec=0.65, emit='#2fd474', emit_s=0.85, ao=False)
        obj('bl_shade', g_rbox(0.24, 0.075, 0.12, r=0.028, seg=3, top_x=0.86, top_z=0.72), sh_m, (lx, h + 0.34, lz + 0.02), (0.28, 0, 0), g, smooth=True)
        obj('bl_bulb', g_sphere(0.028, 10, 8), mat_emit('#ffe29c', s=7.0, practical_kind='lamp'), (lx, h + 0.30, lz + 0.02), parent=g, smooth=True, shadow=False)
        lamp(g, lx, h + 0.26, lz + 0.06, energy=85.0, col=(1.0, 0.78, 0.46), r=0.14)
    return g

def books(parent, x, y, z, n=9, w=1.05):
    """Row of varied beveled leather-bound books with gold spine bands and subtle lean."""
    cols = ['#7f2424', '#23406e', '#265c3b', '#8c6523', '#522c6b', '#8c4b27', '#1c5459', '#4a3a30']
    m_gold = mat_chrome('#d4a84a', rough=0.25, metallic=0.9)
    bw_slot = w / max(1, n)
    for i in range(n):
        hgt = 0.21 + ((i * 37 + int(abs(x) * 13)) % 9) * 0.014
        thick = bw_slot * (0.74 + (i % 3) * 0.09)
        dep = 0.16 + (i % 2) * 0.025
        lean = 0.14 if (i == n - 1 and n > 5) else ((i * 19 % 5) - 2) * 0.012
        bx = x - w / 2 + (i + 0.5) * bw_slot
        bm_col = mat_fabric(cols[i % len(cols)], '#1b1412', scale=55.0, rough_min=0.58, rough_max=0.78)
        b_o = obj('bk', g_rbox(thick, hgt, dep, r=0.005, seg=2), bm_col, (bx, y + hgt / 2, z), (0, 0, lean), parent)
        if i % 2 == 0:
            obj('bks', g_box(thick + 0.003, 0.012, 0.008), m_gold, (0, hgt * 0.28, dep / 2 + 0.001), parent=b_o, shadow=False)

def shelf(parent, x, z, ry=0.0, rows=5, w=1.55, h=2.45):
    """Multi-part beveled wood bookcase with cornice cap, side stiles, backing, and varied books."""
    g = grp('shelf', (x, 0, z), (0, ry, 0), parent)
    m_dark = mat_wood('#4d2e1b', '#2b180c', scale=4.0, axis='Y')
    m_brd = mat_wood('#6f4425', '#432714', scale=3.8, axis='X')
    d = 0.36
    obj('sh_bk', g_rbox(w - 0.04, h - 0.04, 0.03, r=0.004, seg=1), m_dark, (0, h / 2, -d / 2 + 0.015), parent=g)
    for sx in (-1, 1):
        obj('sh_sd', g_rbox(0.06, h, d, r=0.008, seg=2), m_dark, (sx * (w / 2 - 0.03), h / 2, 0), parent=g)
    obj('sh_top', g_rbox(w + 0.10, 0.08, d + 0.08, r=0.014, seg=2), m_dark, (0, h + 0.02, 0.02), parent=g)
    obj('sh_bot', g_rbox(w + 0.04, 0.12, d + 0.03, r=0.010, seg=2), m_dark, (0, 0.06, 0.01), parent=g)
    step = (h - 0.26) / max(1, rows)
    for r in range(rows):
        ry_h = 0.16 + r * step
        obj('sh_b', g_rbox(w - 0.08, 0.036, d - 0.03, r=0.006, seg=2), m_brd, (0, ry_h, 0.01), parent=g)
        books(g, 0, ry_h + 0.018, 0.02, 8 + (r * 3) % 4, w - 0.18)
    return g

# ---------------- Detailed Multi-Part Vehicles (Cars & Tires) ----------------
def tire(parent, loc, R_=0.34, white=True, width=0.22, side=1):
    """Detailed rubber wheel: sculpted lathe tire profile, tread shoulder blocks,
    optional outward whitewall, steel rim, chrome hubcap, 5 lug nuts, and visible valve stem.
    """
    w = grp('wheel', loc, parent=parent)
    hw = width * 0.5
    rim_r = R_ * 0.56
    m_rub = mat_rubber_tire('#1b1d21', rough=0.85, tread_scale=24.0, bump=0.50)
    m_chr = mat_chrome('#eef3f8', rough=0.07)
    m_rim = mat_painted_metal('#2d333b', rough=0.35, metallic=0.82)
    m_brass = mat_chrome('#c9a24b', rough=0.20, metallic=0.95)
    m_ww = mat_concrete('#efeae0', '#d4cec2', bump=0.10, rough_min=0.55, rough_max=0.68, ao_strength=0.45, world_space=False)

    # Full rounded rubber tire cross-section via surface of revolution around X axis
    t_prof = [
        (rim_r, -hw * 0.78),
        (rim_r + (R_ - rim_r) * 0.42, -hw * 0.98),
        (R_ * 0.96, -hw * 0.96),
        (R_, -hw * 0.72),
        (R_ * 1.004, 0.0),
        (R_, hw * 0.72),
        (R_ * 0.96, hw * 0.96),
        (rim_r + (R_ - rim_r) * 0.42, hw * 0.98),
        (rim_r, hw * 0.78),
    ]
    obj('tyre', g_lathe(t_prof, seg=32, axis='X', cap_ends=False), m_rub, parent=w, smooth=True)

    # Raised shoulder tread lugs around circumference (catches grazing sunlit highlights)
    n_lug = 24
    for i in range(n_lug):
        a = i / n_lug * 2.0 * math.pi
        for sx in (-1, 1):
            obj('lug', g_box(width * 0.24, 0.016, 0.036), m_rub,
                (sx * hw * 0.58, math.cos(a) * (R_ - 0.002), math.sin(a) * (R_ - 0.002)),
                (a, 0, 0), w, share='tyre_lug', shadow=False)

    # Inner dark wheel barrel
    obj('barrel', g_cyl(rim_r * 1.01, rim_r * 1.01, width * 0.74, 24), m_rim, (0, 0, 0), (0, 0, P2), w, smooth=True)

    # Outward-facing details (both sides if side == 0, else facing side * +X)
    s_dir = 1 if side >= 0 else -1
    if white:
        ww_prof = [
            (rim_r * 1.03, s_dir * hw * 0.84),
            (rim_r * 1.24, s_dir * hw * 0.96),
            (rim_r * 1.28, s_dir * hw * 0.94),
            (rim_r * 1.03, s_dir * hw * 0.80),
        ]
        obj('ww', g_lathe(ww_prof, seg=28, axis='X', cap_ends=False), m_ww, parent=w, smooth=True, shadow=False)

    # Outer steel lip + sculpted dished chrome hubcap
    lip_prof = [
        (rim_r * 0.74, s_dir * hw * 0.66),
        (rim_r * 0.98, s_dir * hw * 0.80),
        (rim_r * 1.03, s_dir * hw * 0.84),
        (rim_r * 0.94, s_dir * hw * 0.84),
        (rim_r * 0.72, s_dir * hw * 0.72),
    ]
    obj('rim_lip', g_lathe(lip_prof, seg=28, axis='X', cap_ends=False), m_chr, parent=w, smooth=True)

    cap_r = rim_r * 0.66
    cap_prof = [
        (cap_r, s_dir * hw * 0.68),
        (cap_r * 0.90, s_dir * hw * 0.84),
        (cap_r * 0.56, s_dir * hw * 0.95),
        (cap_r * 0.22, s_dir * hw * 0.99),
        (0.004, s_dir * hw * 1.00),
    ]
    obj('hubcap', g_lathe(cap_prof, seg=24, axis='X', cap_ends=True), m_chr, parent=w, smooth=True)
    # Center color emblem ring (also makes wheel rotation easy to spot)
    obj('hub_med', g_cyl(cap_r * 0.28, cap_r * 0.28, 0.016, 16), mat_car_paint('#a82024', rough=0.14), (s_dir * hw * 0.97, 0, 0), (0, 0, P2), w, smooth=True, shadow=False)
    # 5 chrome lug nuts circling the hub
    for k in range(5):
        a = k * (2.0 * math.pi / 5.0)
        lr = rim_r * 0.78
        obj('lugnut', g_cyl(0.014, 0.015, 0.022, 6), m_chr, (s_dir * hw * 0.76, math.cos(a) * lr, math.sin(a) * lr), (0, 0, P2), w, shadow=False)
    # Visible rubber/brass valve stem + ribbed screw cap near the rim lip
    va = math.radians(28.0)
    vr = rim_r * 0.88
    vy, vz = math.cos(va) * vr, math.sin(va) * vr
    obj('vstem_base', g_cyl(0.0085, 0.011, 0.026, 8), m_rub, (s_dir * hw * 0.83, vy, vz), (0, 0, s_dir * -P2 + s_dir * 0.28), w, shadow=False)
    obj('vstem_cap', g_cyl(0.0095, 0.0095, 0.014, 8), m_brass, (s_dir * hw * 0.91, vy * 0.96, vz * 0.96), (0, 0, s_dir * -P2 + s_dir * 0.28), w, shadow=False)
    return w

def make_car(
    parent,
    body='#1b758c',
    roof='#f3ead6',
    loc=(0, 0, 0),
    ry=0.0,
    style='retro',
    headlights=1.0,
    taillights=1.0,
    interior_col='#6b3a24',
    plate='MAP-402',
    whitewall=True,
):
    """Detailed multi-part retro/modern sedan with beveled bodywork, wheel-arch wells,
    hollow cabin interior (seats, dash, steering wheel, mirror), slanted A/B/C pillars,
    recessed reflective glass windows/windshield, windshield wipers, side mirrors,
    chrome side trim & bumpers, grille, headlights/taillights, and 4 detailed wheels.
    Returns (car_group, wheels_list) for full compatibility with existing callers.
    """
    car = grp('car', loc, (0, ry, 0), parent)
    m_body = mat_car_paint(body, rough=0.14, metallic=0.40, coat=1.0, coat_rough=0.03)
    m_roof = mat_car_paint(roof, rough=0.16, metallic=0.18, coat=1.0, coat_rough=0.04)
    m_chr = mat_chrome('#edf2f7', rough=0.075, metallic=1.0)
    m_dark = mat_painted_metal('#1a1d22', rough=0.52, metallic=0.45)
    m_under = mat_rubber_tire('#131417', rough=0.92, bump=0.15)
    m_rub = mat_rubber_tire('#1d1f24', rough=0.84, bump=0.18)
    m_seat = mat_fabric(interior_col, '#3d1f12', scale=42.0, rough_min=0.68, rough_max=0.84, sheen=0.35)
    m_dash = mat_painted_metal('#24262b', rough=0.42, metallic=0.25)
    m_glass = mat_glass_reflective('#13222e', rough=0.02, alpha_base=0.30, alpha_edge=0.88, reflect_strength=0.40)
    m_amber = mat_toon('#e68a19', rough=0.16, spec=0.8, emit='#ff9c2a', emit_s=0.6, ao=False)
    m_hl_key = ('hl_lens', round(float(headlights), 2))
    if m_hl_key in MATS:
        m_hl = MATS[m_hl_key]
    else:
        m_hl = bpy.data.materials.new('pbr_headlight')
        m_hl.use_nodes = True
        _hb = m_hl.node_tree.nodes['Principled BSDF']
        _hb.inputs['Base Color'].default_value = hexc('#f2f4f7')
        _hb.inputs['Metallic'].default_value = 0.72
        _hb.inputs['Roughness'].default_value = 0.06
        _hb.inputs['Coat Weight'].default_value = 1.0
        _hb.inputs['Coat Roughness'].default_value = 0.02
        _hb.inputs['Emission Color'].default_value = hexc('#fff1c2')
        _hs = 5.4 * max(0.2, headlights)
        _hb.inputs['Emission Strength'].default_value = _hs
        register_practical_emit(_hb.inputs['Emission Strength'], _hs, kind='headlight')
        MATS[m_hl_key] = m_hl
    m_tl = mat_emit('#ff2d2a', s=3.6 * max(0.2, taillights), practical_kind='headlight')

    def _wn(o):
        md = o.modifiers.new('wn', 'WEIGHTED_NORMAL')
        md.weight = 100
        md.keep_sharp = False
        return o

    # ---- Undercarriage & recessed dark wheel wells ----
    obj('chassis', g_rbox(1.56, 0.16, 4.35, r=0.04, seg=2), m_under, (0, 0.29, 0.0), parent=car)
    for sx in (-1, 1):
        for wz in (1.42, -1.42):
            obj('wwell', g_cyl(0.41, 0.41, 0.30, 20), m_under, (sx * 0.78, 0.37, wz), (0, 0, P2), car, smooth=True)
            # Outer sculpted chrome fender arch lip
            obj('warch', g_torus(0.42, 0.024, 24, 8, math.pi * 0.92), m_chr, (sx * 0.945, 0.34, wz), (0, P2, 0), car, smooth=True)

    # ---- Sculpted lower body sections (front, mid cabin tub, rear deck) ----
    # Center sill between wheel arches
    _wn(obj('rocker', g_rbox(1.88, 0.24, 2.02, r=0.06, seg=3), m_body, (0, 0.41, 0.0), parent=car, smooth=True))
    # Main upper belt body
    _wn(obj('body_mid', g_rbox(1.92, 0.40, 2.38, r=0.11, seg=4, top_x=0.95), m_body, (0, 0.70, -0.04), parent=car, smooth=True))
    # Tapered front hood & sculpted fenders
    _wn(obj('hood', g_rbox(1.88, 0.48, 1.56, r=0.13, seg=5, top_x=0.91, top_z=0.92, top_dz=-0.04), m_body, (0, 0.67, 1.56), parent=car, smooth=True))
    _wn(obj('hood_crest', g_rbox(0.58, 0.055, 1.30, r=0.025, seg=3, top_x=0.72), m_body, (0, 0.915, 1.52), parent=car, smooth=True))
    obj('cowl_vent', g_rbox(0.95, 0.022, 0.14, r=0.008, seg=2), m_dark, (0, 0.915, 0.84), parent=car)
    # Lower front/rear valence aprons
    _wn(obj('val_f', g_rbox(1.78, 0.26, 0.54, r=0.08, seg=3), m_body, (0, 0.44, 2.06), parent=car, smooth=True))
    _wn(obj('val_r', g_rbox(1.78, 0.26, 0.56, r=0.08, seg=3), m_body, (0, 0.44, -2.06), parent=car, smooth=True))
    # Rear trunk deck
    _wn(obj('trunk', g_rbox(1.88, 0.46, 1.38, r=0.12, seg=5, top_x=0.90, top_z=0.90, top_dz=0.04), m_body, (0, 0.66, -1.62), parent=car, smooth=True))
    _wn(obj('trunk_lid', g_rbox(1.26, 0.04, 0.96, r=0.018, seg=2), m_body, (0, 0.895, -1.64), (-0.06, 0, 0), car, smooth=True))

    # Sculpted rear fender shoulders / gentle retro fins
    for sx in (-1, 1):
        fin_h = 0.24 if style == 'retro' else 0.10
        _wn(obj('fend_f', g_rbox(0.32, 0.34, 1.46, r=0.10, seg=4, top_x=0.72), m_body, (sx * 0.80, 0.74, 1.56), parent=car, smooth=True))
        _wn(obj('fend_r', g_rbox(0.28, fin_h, 1.34, r=0.07, seg=3, top_x=0.58, top_z=0.78, top_dz=-0.16), m_body, (sx * 0.81, 0.88 + (0.06 if style == 'retro' else 0.0), -1.66), parent=car, smooth=True))

    # ---- Hollow Interior Cabin (visible through recessed reflective glass!) ----
    obj('cab_floor', g_box(1.52, 0.04, 1.92), m_under, (0, 0.58, -0.14), parent=car)
    obj('cab_dash', g_rbox(1.48, 0.26, 0.36, r=0.04, seg=2), m_dash, (0, 0.88, 0.58), parent=car)
    obj('cab_gauge', g_rbox(0.46, 0.10, 0.14, r=0.03, seg=2), m_dark, (-0.38, 1.00, 0.58), parent=car)
    # Tilted steering column + classic rimmed steering wheel (left-hand drive)
    obj('steer_col', g_cyl(0.022, 0.026, 0.36, 10), m_dark, (-0.38, 0.95, 0.42), (0.95, 0, 0), car)
    obj('steer_whl', g_torus(0.16, 0.017, 24, 8), mat_wood('#5e3219', '#381c0d'), (-0.38, 1.03, 0.28), (0.52, 0, 0), car, smooth=True)
    obj('steer_hub', g_cyl(0.042, 0.042, 0.03, 14), m_chr, (-0.38, 1.03, 0.28), (0.52 + P2, 0, 0), car)
    # Front seats with sculpted backrests & headrests
    for sx in (-1, 1):
        obj('seat_fb', g_rbox(0.56, 0.14, 0.48, r=0.04, seg=2), m_seat, (sx * 0.38, 0.72, 0.04), parent=car, smooth=True)
        obj('seat_fk', g_rbox(0.54, 0.46, 0.13, r=0.045, seg=2), m_seat, (sx * 0.38, 0.98, -0.16), (-0.18, 0, 0), car, smooth=True)
        obj('seat_fh', g_rbox(0.24, 0.14, 0.09, r=0.035, seg=2), m_seat, (sx * 0.38, 1.24, -0.21), (-0.12, 0, 0), car, smooth=True)
    # Rear bench seat
    obj('seat_rb', g_rbox(1.36, 0.14, 0.46, r=0.04, seg=2), m_seat, (0, 0.72, -0.68), parent=car, smooth=True)
    obj('seat_rk', g_rbox(1.34, 0.42, 0.13, r=0.045, seg=2), m_seat, (0, 0.96, -0.88), (-0.20, 0, 0), car, smooth=True)
    obj('rear_shelf', g_box(1.40, 0.03, 0.28), m_dash, (0, 0.93, -1.04), parent=car)
    # Interior rearview mirror hanging from windshield header
    obj('int_mir_s', g_cyl(0.008, 0.008, 0.09, 6), m_dark, (0, 1.32, 0.40), parent=car, shadow=False)
    obj('int_mir', g_rbox(0.20, 0.055, 0.022, r=0.008, seg=2), m_dark, (0, 1.27, 0.40), parent=car, shadow=False)

    # ---- Separate Slanted A / B / C Pillars & Beveled Roof Cap ----
    # Roof sits at y = 1.40..1.49, spanning z = -0.96..+0.44
    obj('roof', g_rbox(1.54, 0.095, 1.48, r=0.042, seg=3, top_x=0.90, top_z=0.88), m_roof, (0, 1.41, -0.26), parent=car, smooth=True)
    obj('headliner', g_box(1.38, 0.02, 1.28), mat_fabric('#d6ccb8', '#b5aa96'), (0, 1.365, -0.26), parent=car, shadow=False)
    for sx in (-1, 1):
        # Slanted A-pillar (front windshield post)
        ap_pts = [(sx * 0.81, 0.88, 0.76), (sx * 0.72, 1.38, 0.42)]
        obj('pillar_a', g_tube(ap_pts, 0.034, 8, r_end=0.028, cap_ends=True), m_roof, parent=car, smooth=True)
        # B-pillar (center door post)
        bp_pts = [(sx * 0.83, 0.88, -0.20), (sx * 0.74, 1.38, -0.22)]
        obj('pillar_b', g_tube(bp_pts, 0.036, 8, r_end=0.030, cap_ends=True), m_roof, parent=car, smooth=True)
        # Sculpted thick C-pillar (rear quarter sail panel)
        cp_pts = [(sx * 0.81, 0.88, -1.14), (sx * 0.72, 1.38, -0.90)]
        obj('pillar_c', g_tube(cp_pts, 0.058, 10, r_end=0.048, cap_ends=True), m_roof, parent=car, smooth=True)
        # Chrome drip-rail molding along roof edge & window sill belt
        obj('drip_r', g_rbox(0.022, 0.022, 1.38, r=0.006, seg=1), m_chr, (sx * 0.755, 1.385, -0.25), parent=car)
        obj('win_sill', g_rbox(0.030, 0.026, 1.94, r=0.008, seg=1), m_chr, (sx * 0.86, 0.895, -0.20), parent=car)

    # ---- Recessed Angled Reflective Windshields & Side Windows (shadow=False so sun lights interior!) ----
    # Front windshield frame rubber gasket + angled glass
    ws_ang = -0.60
    obj('ws_glass', g_plane(1.44, 0.59), m_glass, (0, 1.135, 0.585), (ws_ang, 0, 0), car, shadow=False)
    obj('ws_top', g_rbox(1.46, 0.036, 0.036, r=0.008, seg=2), m_chr, (0, 1.375, 0.425), parent=car)
    obj('ws_bot', g_rbox(1.56, 0.030, 0.032, r=0.008, seg=2), m_chr, (0, 0.90, 0.755), parent=car)
    # Rear window glass
    rw_ang = 0.46
    obj('rw_glass', g_plane(1.40, 0.54), m_glass, (0, 1.13, -1.01), (rw_ang, math.pi, 0), car, shadow=False)
    obj('rw_top', g_rbox(1.42, 0.034, 0.034, r=0.008, seg=2), m_chr, (0, 1.375, -0.895), parent=car)
    obj('rw_bot', g_rbox(1.54, 0.028, 0.030, r=0.008, seg=2), m_chr, (0, 0.90, -1.125), parent=car)
    # Recessed side windows (slightly tilted inward along the pillars!)
    for sx in (-1, 1):
        obj('sw_front', g_plane(0.74, 0.49), m_glass, (sx * 0.775, 1.13, 0.16), (0, sx * P2, sx * 0.17), car, shadow=False)
        obj('sw_rear', g_plane(0.68, 0.49), m_glass, (sx * 0.775, 1.13, -0.58), (0, sx * P2, sx * 0.17), car, shadow=False)
        # Quarter vent-window divider bar
        obj('vent_bar', g_cyl(0.010, 0.010, 0.49, 6), m_chr, (sx * 0.785, 1.13, 0.36), (0, 0, sx * 0.17), car, shadow=False)

    # ---- Windshield Wipers (dual articulated blades resting on lower windshield glass) ----
    for wx in (-0.36, 0.16):
        wp = grp('wiper', (wx, 0.925, 0.745), (ws_ang, 0, -0.18), car)
        obj('wp_piv', g_cyl(0.014, 0.016, 0.025, 8), m_chr, (0, 0, 0), (P2, 0, 0), wp, shadow=False)
        obj('wp_arm', g_box(0.28, 0.012, 0.010), m_dark, (0.14, 0.03, 0.012), (0, 0, 0.18), wp, shadow=False)
        obj('wp_bld', g_box(0.38, 0.014, 0.014), m_rub, (0.28, 0.055, 0.010), (0, 0, 0.04), wp, shadow=False)

    # ---- Side Mirrors (stalk + beveled chrome housing + reflective glass face) ----
    for sx in (-1, 1):
        mg = grp('smirror', (sx * 0.93, 0.92, 0.56), (0, sx * 0.18, 0), car)
        obj('sm_base', g_rbox(0.04, 0.024, 0.09, r=0.008, seg=2), m_chr, (0, 0, 0), parent=mg)
        obj('sm_stk', g_tube([(0, 0.01, 0), (sx * 0.11, 0.08, -0.02)], 0.012, 8), m_chr, parent=mg)
        obj('sm_head', g_rbox(0.16, 0.095, 0.065, r=0.024, seg=3), m_chr, (sx * 0.16, 0.10, -0.02), parent=mg, smooth=True)
        obj('sm_face', g_plane(0.125, 0.068), mat_chrome('#d8e6f2', rough=0.03), (sx * 0.16, 0.10, -0.054), (0, math.pi, 0), mg, shadow=False)

    # ---- Chrome Side Trim, Door Handles, Seam Lines & Fuel Cap ----
    for sx in (-1, 1):
        # Full-length sculpted side spear trim
        obj('trim_hi', g_rbox(0.036, 0.046, 4.18, r=0.014, seg=2), m_chr, (sx * 0.955, 0.72, 0.02), parent=car, smooth=True)
        obj('trim_in', g_rbox(0.022, 0.095, 2.30, r=0.008, seg=2), m_roof, (sx * 0.956, 0.65, -0.25), parent=car)
        obj('trim_lo', g_rbox(0.030, 0.032, 1.94, r=0.010, seg=2), m_chr, (sx * 0.945, 0.32, 0.0), parent=car)
        # Front & rear chrome door handles
        for hz in (-0.02, -0.78):
            obj('dhandle', g_rbox(0.035, 0.026, 0.145, r=0.008, seg=2), m_chr, (sx * 0.968, 0.79, hz), parent=car)
            obj('dlock', g_cyl(0.011, 0.011, 0.014, 10), m_chr, (sx * 0.962, 0.74, hz - 0.04), (0, 0, P2), car, shadow=False)
        # Subtle recessed dark door panel seam gaps
        for sz in (0.64, -0.20, -0.96):
            obj('dseam', g_box(0.012, 0.56, 0.010), m_dark, (sx * 0.956, 0.61, sz), parent=car, shadow=False)
    obj('fuelcap', g_cyl(0.055, 0.055, 0.014, 16), m_chr, (0.945, 0.76, -1.58), (0, 0, P2), car, shadow=False)

    # ---- Front Fascia (recessed chrome grille, quad/dual headlights, turn signals, wrap-around bumper) ----
    obj('gr_rec', g_rbox(1.18, 0.25, 0.07, r=0.02, seg=2), m_dark, (0, 0.57, 2.31), parent=car)
    obj('gr_top', g_rbox(1.24, 0.038, 0.06, r=0.012, seg=2), m_chr, (0, 0.70, 2.33), parent=car)
    obj('gr_bot', g_rbox(1.24, 0.038, 0.06, r=0.012, seg=2), m_chr, (0, 0.44, 2.33), parent=car)
    for sx in (-1, 1):
        obj('gr_sd', g_rbox(0.04, 0.28, 0.06, r=0.012, seg=2), m_chr, (sx * 0.60, 0.57, 2.33), parent=car)
    for i in range(5):
        obj('gbar', g_rbox(1.14, 0.018, 0.038, r=0.005, seg=1), m_chr, (0, 0.48 + i * 0.045, 2.34), parent=car)
    for i in range(-3, 4):
        obj('gvbar', g_box(0.014, 0.22, 0.024), m_chr, (i * 0.16, 0.57, 2.325), parent=car, shadow=False)
    obj('gr_badge', g_cyl(0.052, 0.052, 0.028, 16), mat_car_paint('#b82428'), (0, 0.57, 2.36), (P2, 0, 0), car)

    for sx in (-1, 1):
        # Sculpted headlight bezel + glowing reflector bulb + amber turn indicator
        obj('hl_pod', g_cyl(0.135, 0.145, 0.10, 22), m_chr, (sx * 0.72, 0.70, 2.31), (P2, 0, 0), car, smooth=True)
        obj('hl_ring', g_torus(0.125, 0.024, 24, 8), m_chr, (sx * 0.72, 0.70, 2.355), parent=car, smooth=True)
        obj('hl_bulb', g_sphere(0.108, 16, 12), m_hl, (sx * 0.72, 0.70, 2.325), parent=car, smooth=True, shadow=False)
        obj('hl_turn', g_rbox(0.15, 0.048, 0.04, r=0.014, seg=2), m_amber, (sx * 0.72, 0.52, 2.33), parent=car)
        # Rear taillight pod + chrome bezel + glowing ruby lens + backup light
        ty = 0.90 if style == 'retro' else 0.74
        obj('tl_pod', g_cyl(0.095, 0.105, 0.10, 20), m_chr, (sx * 0.80, ty, -2.30), (P2, 0, 0), car, smooth=True)
        obj('tl_lens', g_sphere(0.082, 14, 10), m_tl, (sx * 0.80, ty, -2.34), parent=car, smooth=True, shadow=False)
        obj('tl_rev', g_rbox(0.12, 0.045, 0.03, r=0.01, seg=2), mat_emit('#fff8e6', s=0.8), (sx * 0.62, 0.62, -2.31), parent=car, shadow=False)
        # Twin chrome exhaust tips under rear bumper
        obj('exh', g_cyl(0.032, 0.032, 0.22, 14, caps=False), m_chr, (sx * 0.52, 0.25, -2.34), (P2, 0, 0), car, smooth=True)

    # Wrap-around beveled chrome bumpers + bumperette guards + license plates
    for sz in (1, -1):
        bz = sz * 2.42
        _wn(obj('bumper', g_rbox(2.00, 0.16, 0.18, r=0.055, seg=4), m_chr, (0, 0.37, bz), parent=car, smooth=True))
        for sx in (-1, 1):
            _wn(obj('bwrap', g_rbox(0.12, 0.145, 0.34, r=0.042, seg=3), m_chr, (sx * 0.955, 0.37, bz - sz * 0.15), parent=car, smooth=True))
            _wn(obj('bguard', g_rbox(0.075, 0.23, 0.12, r=0.025, seg=3), m_chr, (sx * 0.44, 0.40, bz + sz * 0.06), parent=car, smooth=True))
        if plate:
            make_signboard(car, f'plate_{sz}', plate, w=0.34, h=0.16, bg='#f2e9c9', fg='#1c2838',
                           border='#262c34', loc=(0, 0.39 if sz > 0 else 0.56, bz + sz * 0.095 if sz > 0 else -2.32),
                           rot=(0, 0 if sz > 0 else math.pi, 0), depth=0.02, font_style='sans')

    if style == 'retro':
        obj('orn_base', g_rbox(0.045, 0.04, 0.24, r=0.012, seg=2), m_chr, (0, 0.935, 2.08), parent=car)
        obj('orn_tip', g_cone(0.032, 0.18, 12), m_chr, (0, 0.96, 2.18), (P2 * 0.92, 0, 0), car, smooth=True)
    # Angled thin radio antenna with chrome ball tip
    obj('ant_base', g_cyl(0.020, 0.026, 0.025, 10), m_chr, (0.78, 0.91, 1.12), parent=car)
    obj('ant_rod', g_cyl(0.004, 0.007, 0.78, 6), m_chr, (0.78, 1.28, 1.00), (-0.30, 0, 0), car, shadow=False)
    obj('ant_tip', g_sphere(0.011, 8, 6), m_chr, (0.78, 1.65, 0.89), parent=car, shadow=False)

    # ---- 4 Detailed Wheels (outward-facing whitewalls, chrome hubcaps, lug nuts, valve stems!) ----
    wheels = [
        tire(car, (sx * 0.865, 0.34, wz), R_=0.34, white=whitewall, width=0.22, side=sx)
        for sx in (-1, 1) for wz in (1.42, -1.42)
    ]
    return car, wheels

# ---------------- Architectural Builders (Recessed Windows, Storefronts, Awnings, Buildings) ----------------
def make_window_unit(
    parent,
    w=1.02,
    h=1.42,
    loc=(0, 0, 0),
    rot=(0, 0, 0),
    depth=0.18,
    frame_col='#efe8da',
    sill_mat=None,
    blinds=True,
    blind_open=0.38,
    lit=0.0,
    interior_col='#1e222b',
    mullions=(2, 2),
    flower_box=False,
):
    """Recessed window assembly with dark/lit interior room, tilted venetian blinds,
    reflective sky glass pane, beveled perimeter frame & mullions, concrete sill & lintel.
    """
    g = grp('win_unit', loc, rot, parent)
    m_frame = mat_painted_metal(frame_col, rough=0.40, metallic=0.12)
    m_sill = sill_mat or mat_concrete('#d4cbb9', '#a69d8c', bump=0.28)
    m_blind = mat_painted_metal('#ece4d4', rough=0.52, metallic=0.08)
    m_glass = mat_glass_reflective('#152635', rough=0.025, alpha_base=0.34, alpha_edge=0.90, reflect_strength=0.38)
    ft = 0.065

    # Deep recessed interior backing box (proud of facade plane so brick never clips through!)
    if lit > 0.02:
        m_int = mat_emit('#ffcf84', s=1.65 * lit, practical_kind='window')
    else:
        m_int = mat_stucco(interior_col, '#0d1016', bump=0.12, ao_strength=0.85)
    obj('w_back', g_plane(w - ft * 0.8, h - ft * 0.8), m_int, (0, 0, 0.012), parent=g, shadow=False)
    # Interior dark reveal jambs (casts authentic deep window recess shadow onto blinds & glass!)
    m_jamb = mat_stucco('#22242a', '#111318', ao_strength=0.85)
    obj('w_jt', g_box(w, 0.045, depth), m_jamb, (0, h / 2 - 0.022, depth * 0.50), parent=g)
    obj('w_jb', g_box(w, 0.045, depth), m_jamb, (0, -h / 2 + 0.022, depth * 0.50), parent=g)
    obj('w_jl', g_box(0.045, h, depth), m_jamb, (-w / 2 + 0.022, 0, depth * 0.50), parent=g)
    obj('w_jr', g_box(0.045, h, depth), m_jamb, (w / 2 - 0.022, 0, depth * 0.50), parent=g)

    # Interior venetian blinds batched into one mesh (clearly visible behind reflective glass!)
    if blinds:
        cover_h = max(0.22, (h - ft * 1.4) * (1.0 - max(0.10, min(0.78, blind_open))))
        n_slat = max(5, int(cover_h / 0.064))
        top_y = h / 2 - ft * 0.85
        bm_bl = bmesh.new()
        rx_m = Matrix.Rotation(0.32, 4, 'X')
        sw_ = w - ft * 1.5
        for i in range(n_slat):
            sy = top_y - (i + 0.5) * (cover_h / n_slat)
            mat_x = Matrix.Translation((0, sy, 0.056)) @ rx_m @ Matrix.Diagonal((sw_, 0.013, 0.048, 1.0))
            bmesh.ops.create_cube(bm_bl, size=1.0, matrix=mat_x)
        bmesh.ops.create_cube(bm_bl, size=1.0, matrix=Matrix.Translation((0, top_y - cover_h, 0.058)) @ Matrix.Diagonal((w - ft * 1.4, 0.024, 0.052, 1.0)))
        for cx in (-w * 0.28, w * 0.28):
            bmesh.ops.create_cube(bm_bl, size=1.0, matrix=Matrix.Translation((cx, top_y - cover_h / 2, 0.078)) @ Matrix.Diagonal((0.010, cover_h, 0.005, 1.0)))
        obj('blinds', bm_bl, m_blind, parent=g, shadow=False)

    # Reflective glass pane (recessed behind outer frame; shadow=False so light illuminates blinds!)
    obj('w_glass', g_plane(w - ft * 0.95, h - ft * 0.95), m_glass, (0, 0, depth * 0.68), parent=g, shadow=False)

    # Outer beveled perimeter window sash & cross mullions
    fz = depth * 0.86
    obj('wf_t', g_rbox(w + 0.06, ft, depth * 0.72, r=0.010, seg=2), m_frame, (0, h / 2, fz), parent=g)
    obj('wf_b', g_rbox(w + 0.06, ft, depth * 0.72, r=0.010, seg=2), m_frame, (0, -h / 2, fz), parent=g)
    obj('wf_l', g_rbox(ft, h + 0.05, depth * 0.72, r=0.010, seg=2), m_frame, (-w / 2, 0, fz), parent=g)
    obj('wf_r', g_rbox(ft, h + 0.05, depth * 0.72, r=0.010, seg=2), m_frame, (w / 2, 0, fz), parent=g)
    mx, my = mullions
    for ix in range(1, mx):
        ux = -w / 2 + w * (ix / mx)
        obj('wm_v', g_rbox(0.028, h - ft, 0.044, r=0.005, seg=1), m_frame, (ux, 0, depth * 0.78), parent=g)
    for iy in range(1, my):
        uy = -h / 2 + h * (iy / my)
        mh = 0.048 if iy == my // 2 else 0.026
        obj('wm_h', g_rbox(w - ft, mh, 0.048, r=0.006, seg=1), m_frame, (0, uy, depth * 0.80), parent=g)

    # Projecting beveled concrete windowsill (underneath) + lintel & keystone (above)
    obj('w_sill', g_rbox(w + 0.24, 0.11, depth + 0.14, r=0.018, seg=2), m_sill, (0, -h / 2 - 0.06, depth * 0.68), parent=g)
    obj('w_sill_b', g_rbox(w + 0.14, 0.055, depth + 0.06, r=0.010, seg=2), m_sill, (0, -h / 2 - 0.12, depth * 0.56), parent=g)
    obj('w_lintel', g_rbox(w + 0.26, 0.17, depth + 0.09, r=0.018, seg=2), m_sill, (0, h / 2 + 0.10, depth * 0.62), parent=g)
    obj('w_key', g_rbox(0.18, 0.22, depth + 0.12, r=0.016, seg=2, top_x=1.22), m_sill, (0, h / 2 + 0.11, depth * 0.66), parent=g)

    if flower_box:
        m_box = mat_wood('#5e3820', '#381f10', scale=5.0)
        obj('fbox', g_rbox(w * 0.88, 0.18, 0.22, r=0.015, seg=2), m_box, (0, -h / 2 + 0.08, depth + 0.10), parent=g)
        m_lf = mat_foliage('#2f6b28', '#52963a', '#82bd50', scale=9.0)
        fl_cols = ('#d93b38', '#f2be35', '#e8688c', '#f5f0e4')
        for k in range(5):
            fx = -w * 0.34 + k * (w * 0.68 / 4.0)
            obj('flf', g_blob(0.11, 10, 8, seed=k + 3, amp=0.25, sy=0.72), m_lf, (fx, -h / 2 + 0.21, depth + 0.11), parent=g, smooth=True)
            obj('fbl', g_sphere(0.032, 8, 6), mat_toon(fl_cols[k % len(fl_cols)], rough=0.45), (fx + 0.02, -h / 2 + 0.27, depth + 0.14), parent=g, smooth=True, shadow=False)
    return g

def make_storefront_window(
    parent,
    w=2.45,
    h=2.05,
    loc=(0, 0, 0),
    frame_col='#1d2b28',
    bulk_col='#243530',
    lit=0.9,
    display='cafe',
):
    """Large ground-floor recessed display window with real 3D interior room/shelves/pendant lamp,
    upper transom venetian blinds, paneled bulkhead knee wall, and crisp reflective glass.
    """
    g = grp('store_win', loc, parent=parent)
    m_fr = mat_painted_metal(frame_col, rough=0.34, metallic=0.55)
    m_bk = mat_wood(bulk_col, '#151e1b', scale=4.5)
    m_pl = mat_concrete('#a8a092', '#7c7568', bump=0.32)
    m_glass = mat_glass_reflective('#11202c', rough=0.02, alpha_base=0.26, alpha_edge=0.88, reflect_strength=0.42)
    m_wall_in = mat_stucco('#3d3228' if display in ('cafe', 'bakery') else '#2b323b', '#221c16', ao_strength=0.75)
    m_shelf_in = mat_wood('#7a4e2c', '#4c2e16', scale=4.5)
    m_pend = mat_emit('#ffd58a', s=3.6 * max(0.2, lit), practical_kind='window')

    bh = 0.52   # knee wall bulkhead height
    gh = h - bh
    rec = 0.58  # real interior depth behind the glass!

    # Bulkhead knee wall with concrete base plinth + recessed wooden panel
    obj('sw_plinth', g_rbox(w + 0.08, 0.14, 0.18, r=0.014, seg=2), m_pl, (0, 0.07, 0.08), parent=g)
    obj('sw_bulk', g_rbox(w + 0.02, bh - 0.12, 0.14, r=0.012, seg=2), m_bk, (0, 0.12 + (bh - 0.12) / 2, 0.06), parent=g)
    for k in range(2):
        px = (-0.25 if k == 0 else 0.25) * w
        obj('sw_bpan', g_rbox(w * 0.41, bh - 0.24, 0.03, r=0.008, seg=2), m_fr, (px, 0.32, 0.135), parent=g)
    obj('sw_sill', g_rbox(w + 0.14, 0.075, 0.24, r=0.014, seg=2), m_pl, (0, bh + 0.01, 0.11), parent=g)

    # Deep recessed interior display room (z goes from +0.06 back to -rec)
    cy = bh + gh / 2
    obj('si_back', g_plane(w, gh), m_wall_in, (0, cy, -rec), parent=g)
    if lit > 0.1:
        m_wglow = mat_emit('#f2b86b', s=0.95 * lit, practical_kind='window')
        obj('si_glow', g_plane(w * 0.86, gh * 0.65), m_wglow, (0, cy + 0.08, -rec + 0.02), parent=g, shadow=False)
    obj('si_floor', g_plane(w, rec + 0.12), m_shelf_in, (0, bh + 0.04, -rec / 2), (-P2, 0, 0), g)
    obj('si_ceil', g_plane(w, rec + 0.12), m_wall_in, (0, h - 0.02, -rec / 2), (P2, 0, 0), g)
    for sx in (-1, 1):
        obj('si_side', g_plane(rec + 0.12, gh), m_wall_in, (sx * (w / 2 - 0.02), cy, -rec / 2), (0, -sx * P2, 0), g)

    # Interior display dressing (visible right through the reflective glass!)
    obj('si_ctr', g_rbox(w * 0.88, 0.24, 0.36, r=0.015, seg=2), m_shelf_in, (0, bh + 0.16, -0.22), parent=g)
    if display in ('cafe', 'bakery'):
        # Tiered pastry stands, golden bread loaves, coffee jars
        for i in range(4):
            px = -w * 0.30 + i * (w * 0.20)
            obj('pstand', g_cyl(0.14, 0.08, 0.08, 14), mat_chrome('#d8cfc0', rough=0.25, metallic=0.2), (px, bh + 0.32, -0.20), parent=g)
            obj('loaf', g_blob(0.095, 10, 8, seed=i + 9, amp=0.16, sx=1.25, sy=0.68), mat_toon('#c47d35', rough=0.58), (px, bh + 0.40, -0.20), parent=g, smooth=True)
        # Back wall wooden shelves with jars
        for sy in (bh + 0.72, bh + 1.08):
            obj('ish', g_box(w * 0.86, 0.03, 0.16), m_shelf_in, (0, sy, -rec + 0.10), parent=g)
            for j in range(6):
                jx = -w * 0.35 + j * (w * 0.14)
                obj('ijar', g_cyl(0.055, 0.055, 0.16, 10), mat_toon(('#d45d3b', '#e6b84c', '#3c7a57', '#d8cfc2')[j % 4], rough=0.35), (jx, sy + 0.095, -rec + 0.11), parent=g)
    elif display == 'bookshop':
        for sy in (bh + 0.36, bh + 0.76, bh + 1.14):
            obj('ish', g_box(w * 0.88, 0.035, 0.22), m_shelf_in, (0, sy, -rec + 0.14), parent=g)
            books(g, 0, sy + 0.018, -rec + 0.16, n=10, w=w * 0.80)
        # Featured tilted books in front window
        for i in range(3):
            px = -w * 0.28 + i * (w * 0.28)
            obj('fbk', g_rbox(0.22, 0.30, 0.04, r=0.008, seg=2), mat_fabric(('#8f2424', '#264f7a', '#b58428')[i], '#1f1612'), (px, bh + 0.42, -0.20), (-0.28, 0.15 * (i - 1), 0), g)
    else:
        for sy in (bh + 0.62, bh + 1.04):
            obj('ish', g_box(w * 0.84, 0.035, 0.20), m_shelf_in, (0, sy, -rec + 0.12), parent=g)
            for j in range(4):
                jx = -w * 0.30 + j * (w * 0.20)
                obj('iprop', g_rbox(0.18, 0.22, 0.14, r=0.015, seg=2), mat_painted_metal(('#b83c2a', '#2b5f7a', '#c99732', '#4c6e4b')[j], rough=0.38), (jx, sy + 0.13, -rec + 0.12), parent=g)

    # Warm hanging interior pendant lamps (bloom cleanly at golden hour!)
    for px in (-w * 0.24, w * 0.24):
        obj('pcord', g_cyl(0.008, 0.008, 0.36, 6), m_fr, (px, h - 0.20, -0.24), parent=g, shadow=False)
        obj('pshade', g_lathe([(0.025, 0.06), (0.11, -0.02), (0.13, -0.05)], 14), mat_chrome('#c9973e', rough=0.25, metallic=0.88), (px, h - 0.38, -0.24), parent=g, smooth=True)
        obj('pbulb', g_sphere(0.055, 12, 8), m_pend, (px, h - 0.44, -0.24), parent=g, smooth=True, shadow=False)

    # Subtle Venetian blinds across upper transom strip
    m_bl = mat_painted_metal('#ebe2d0', rough=0.52, metallic=0.08)
    for i in range(4):
        obj('tslat', g_box(w - 0.12, 0.010, 0.045), m_bl, (0, h - 0.08 - i * 0.065, -0.02), (0.32, 0, 0), g, shadow=False)

    # Large crisp reflective glass pane
    obj('sw_glass', g_plane(w - 0.08, gh - 0.06), m_glass, (0, cy, 0.07), parent=g, shadow=False)

    # Beveled metallic perimeter frame + vertical & transom mullions
    obj('swf_t', g_rbox(w + 0.10, 0.085, 0.16, r=0.012, seg=2), m_fr, (0, h, 0.09), parent=g)
    obj('swf_tr', g_rbox(w + 0.02, 0.055, 0.11, r=0.008, seg=2), m_fr, (0, h - 0.34, 0.085), parent=g)
    for sx in (-1, 1):
        obj('swf_s', g_rbox(0.08, gh + 0.08, 0.16, r=0.012, seg=2), m_fr, (sx * w / 2, cy, 0.09), parent=g)
    if w > 1.8:
        for mx in (-w * 0.18, w * 0.18):
            obj('swf_m', g_rbox(0.038, gh, 0.075, r=0.006, seg=1), m_fr, (mx, cy, 0.085), parent=g)
    return g

def make_awning(parent, w=3.1, depth=1.08, drop=0.56, loc=(0, 0, 0), col1='#9e2824', col2='#f2eadc', stripes=11):
    """Multi-stripe sloped woven-fabric storefront awning with valance fringe, side gussets, and iron brackets."""
    g = grp('awning', loc, parent=parent)
    m1 = mat_fabric(col1, '#1a1210' if col1 == '#222222' else col1, scale=38.0, ao_strength=0.55)
    m2 = mat_fabric(col2, '#cfc6b6', scale=38.0, ao_strength=0.55)
    m_iron = mat_painted_metal('#1d2226', rough=0.38, metallic=0.78)
    slope_len = math.hypot(depth, drop)
    pitch = math.atan2(drop, depth)
    sw = w / stripes

    # Mounting wall ledger bar
    obj('aw_bar', g_rbox(w + 0.08, 0.07, 0.06, r=0.01, seg=2), m_iron, (0, 0, 0.02), parent=g)
    for i in range(stripes):
        sx = -w / 2 + (i + 0.5) * sw
        mat_s = m1 if i % 2 == 0 else m2
        # Slightly crowned sloped fabric stripe rib
        obj('aw_rib', g_rbox(sw + 0.004, 0.032, slope_len, r=0.008, seg=2), mat_s,
            (sx, -drop / 2, depth / 2), (pitch, 0, 0), g)
        # Hanging front valance flap with rounded scalloped bottom edge
        obj('aw_val', g_rbox(sw + 0.003, 0.21, 0.024, r=0.008, seg=2), mat_s,
            (sx, -drop - 0.095, depth), parent=g)
        obj('aw_sc', g_cyl(sw * 0.48, sw * 0.48, 0.022, 10), mat_s,
            (sx, -drop - 0.19, depth), (P2, 0, 0), g, shadow=False)

    # Side fabric gusset triangles & cast-iron diagonal support brackets
    for sx in (-1, 1):
        bm = bmesh.new()
        v0 = bm.verts.new((0, 0, 0))
        v1 = bm.verts.new((0, -drop, depth))
        v2 = bm.verts.new((0, -drop, 0))
        bm.faces.new([v0, v1, v2] if sx > 0 else [v0, v2, v1])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        obj('aw_gus', bm, m1, (sx * (w / 2 - 0.01), 0, 0), parent=g)
        obj('aw_arm', g_tube([(sx * (w / 2 - 0.04), -drop - 0.34, 0.02), (sx * (w / 2 - 0.04), -drop - 0.02, depth - 0.06)], 0.016, 8), m_iron, parent=g)
    obj('aw_front_rod', g_cyl(0.016, 0.016, w, 10), m_iron, (0, -drop - 0.02, depth - 0.03), (0, 0, P2), g)
    return g

def make_building(
    parent,
    x,
    z,
    w=4.6,
    d=4.4,
    floors=3,
    brick_c1='#9c4632',
    brick_c2='#6d2f21',
    mortar='#c9bfb0',
    trim_col='#d8cebc',
    frame_col='#f0eadc',
    store_col='#1d2f2a',
    awning_cols=('#9e2824', '#f2eadc'),
    sign_text=('MARLOWE', 'BAKERY'),
    sign_sub='EST. 1954',
    sign_bg='#1a332b',
    sign_fg='#f6ebd0',
    sign_border='#d4a64a',
    display='bakery',
    blade_text=None,
    ry=0.0,
    seed=1,
    lit=0.9,
):
    """Multi-story PBR brick building with recessed storefront & upper windows, venetian blinds,
    concrete sills/lintels, striped fabric awning, crisp signboard, pilasters, cornice, downspout, and chimney.
    """
    hs = grp(f'bldg_{seed}', (x, 0, z), (0, ry, 0), parent)
    m_brick = mat_brick_wall(brick_c1, brick_c2, mortar, scale=1.85, bump=0.58, ao_dist=0.68)
    m_trim = mat_concrete(trim_col, '#9b9180', bump=0.30, ao_dist=0.58)
    m_dark_m = mat_painted_metal('#20262c', rough=0.36, metallic=0.76)
    m_door = mat_wood('#5c331c', '#331a0c', scale=4.5, axis='Y')
    m_brass = mat_chrome('#d4a84a', rough=0.22, metallic=0.92)
    m_glass = mat_glass_reflective('#13222e', rough=0.025, alpha_base=0.30, alpha_edge=0.88, reflect_strength=0.38)

    gf_h = 3.25
    uf_h = 2.65
    tot_h = gf_h + max(1, floors - 1) * uf_h
    fz = d / 2   # front facade local Z

    # Foundation concrete plinth + split brick shell carving a TRUE 0.72m-deep recessed ground storefront bay!
    rec_d = 0.72
    obj('plinth', g_rbox(w + 0.08, 0.20, d + 0.08, r=0.018, seg=2), m_trim, (0, 0.10, 0), parent=hs)
    obj('shell_gf_bk', g_rbox(w, gf_h, d - rec_d, r=0.02, seg=2), m_brick, (0, gf_h / 2, -rec_d / 2), parent=hs)
    for sx in (-1, 1):
        obj('shell_gf_sd', g_rbox(0.30, gf_h, rec_d + 0.04, r=0.014, seg=2), m_brick, (sx * (w / 2 - 0.15), gf_h / 2, fz - rec_d / 2), parent=hs)
    if floors > 1:
        up_h = tot_h - gf_h
        obj('shell_up', g_rbox(w, up_h, d, r=0.025, seg=2), m_brick, (0, gf_h + up_h / 2, 0), parent=hs)

    # Corner brick/stone pilasters framing the facade
    for sx in (-1, 1):
        obj('pil_g', g_rbox(0.32, gf_h, 0.22, r=0.018, seg=2), m_trim, (sx * (w / 2 - 0.14), gf_h / 2, fz + 0.06), parent=hs)
        if floors > 1:
            obj('pil_u', g_rbox(0.28, tot_h - gf_h, 0.14, r=0.016, seg=2), m_brick, (sx * (w / 2 - 0.13), gf_h + (tot_h - gf_h) / 2, fz + 0.04), parent=hs)
            for q in range(int((tot_h - gf_h) / 0.55)):
                if q % 2 == 0:
                    obj('quoin', g_rbox(0.30, 0.24, 0.16, r=0.012, seg=2), m_trim, (sx * (w / 2 - 0.13), gf_h + 0.32 + q * 0.55, fz + 0.05), parent=hs)

    # Ground floor storefront window (left/center) + paneled recessed door (right)
    door_w = 0.98
    win_w = max(1.6, w - door_w - 0.95)
    win_x = -door_w / 2 - 0.08
    door_x = win_w / 2 + 0.18
    # Narrow dark divider pier between storefront window and entry door
    pier_x = (win_x + win_w / 2 + door_x - door_w / 2) * 0.5
    obj('gf_pier', g_rbox(0.24, gf_h, rec_d + 0.04, r=0.012, seg=2), m_trim, (pier_x, gf_h / 2, fz - rec_d / 2), parent=hs)
    obj('gf_door_bk', g_rbox(door_w + 0.22, gf_h, rec_d, r=0.01, seg=1), mat_stucco('#261e18', '#14100d'), (door_x, gf_h / 2, fz - rec_d / 2 - 0.04), parent=hs)

    # Stone cornice belt ABOVE the signboard (never clips top line of store name!)
    obj('gf_band', g_rbox(w + 0.18, 0.20, 0.28, r=0.022, seg=2), m_trim, (0, gf_h + 0.22, fz + 0.09), parent=hs)
    obj('gf_fascia', g_rbox(w - 0.36, 0.80, 0.18, r=0.014, seg=2), mat_painted_metal(store_col, rough=0.42, metallic=0.25), (0, gf_h - 0.28, fz + 0.04), parent=hs)

    make_storefront_window(hs, w=win_w, h=2.16, loc=(win_x, 0.14, fz - 0.02), frame_col=store_col, bulk_col=store_col, lit=lit, display=display)

    # Recessed paneled entry door with transom glass, brass kickplate & handle, concrete doorstep
    dg = grp('door_unit', (door_x, 0.14, fz + 0.02), parent=hs)
    obj('d_step', g_rbox(door_w + 0.18, 0.12, 0.34, r=0.014, seg=2), m_trim, (0, 0.02, 0.14), parent=dg)
    obj('d_fr_l', g_rbox(0.08, 2.26, 0.18, r=0.01, seg=2), mat_painted_metal(store_col, rough=0.36, metallic=0.4), (-door_w / 2, 1.13, 0.05), parent=dg)
    obj('d_fr_r', g_rbox(0.08, 2.26, 0.18, r=0.01, seg=2), mat_painted_metal(store_col, rough=0.36, metallic=0.4), (door_w / 2, 1.13, 0.05), parent=dg)
    obj('d_fr_t', g_rbox(door_w + 0.08, 0.09, 0.18, r=0.01, seg=2), mat_painted_metal(store_col, rough=0.36, metallic=0.4), (0, 2.24, 0.05), parent=dg)
    obj('d_leaf', g_rbox(door_w - 0.10, 1.88, 0.06, r=0.008, seg=2), m_door, (0, 0.94, -0.02), parent=dg)
    obj('d_win_bk', g_plane(door_w * 0.56, 0.72), mat_emit('#ffcf84', s=1.25 * lit, practical_kind='window') if lit > 0 else m_dark_m, (0, 1.38, 0.014), parent=dg, shadow=False)
    obj('d_win', g_plane(door_w * 0.58, 0.74), m_glass, (0, 1.38, 0.026), parent=dg, shadow=False)
    obj('d_pan', g_rbox(door_w * 0.58, 0.46, 0.025, r=0.008, seg=2), mat_wood('#452412', '#261308'), (0, 0.54, 0.018), parent=dg)
    obj('d_kick', g_rbox(door_w - 0.14, 0.16, 0.012, r=0.003, seg=1), m_brass, (0, 0.10, 0.016), parent=dg)
    obj('d_hdl', g_rbox(0.028, 0.18, 0.045, r=0.008, seg=2), m_brass, (-door_w * 0.34, 0.96, 0.036), parent=dg)
    obj('d_trans_bk', g_plane(door_w - 0.14, 0.24), mat_emit('#ffcf84', s=1.35 * lit, practical_kind='window'), (0, 2.06, 0.010), parent=dg, shadow=False)
    obj('d_trans', g_plane(door_w - 0.14, 0.24), m_glass, (0, 2.06, 0.026), parent=dg, shadow=False)

    # Readable crisp storefront signboard + overhead gooseneck lamps (unobstructed below gf_band!)
    if sign_text:
        make_signboard(
            hs, f'bldg_sign_{seed}', sign_text,
            w=min(w - 0.62, 3.72), h=0.72,
            bg=sign_bg, fg=sign_fg, border=sign_border,
            loc=(0, gf_h - 0.26, fz + 0.18),
            depth=0.10, lit=0.35 if lit > 0 else 0.0,
            lamps=True, subtitle=sign_sub,
        )

    # Sloped striped fabric awning above the storefront window
    if awning_cols:
        make_awning(hs, w=win_w + 0.36, depth=1.06, drop=0.46, loc=(win_x, 2.38, fz + 0.08),
                    col1=awning_cols[0], col2=awning_cols[1], stripes=11)

    # Optional projecting wrought-iron blade sign
    if blade_text:
        bx = w / 2 - 0.18
        obj('bl_rod', g_tube([(bx, 2.86, fz + 0.08), (bx, 2.86, fz + 0.90)], 0.018, 8), m_dark_m, parent=hs)
        obj('bl_br', g_tube([(bx, 3.20, fz + 0.08), (bx, 2.86, fz + 0.64)], 0.013, 6), m_dark_m, parent=hs)
        make_signboard(hs, f'blade_{seed}', blade_text, w=0.68, h=0.46, bg=sign_bg, fg=sign_fg, border=sign_border,
                       loc=(bx, 2.58, fz + 0.56), rot=(0, P2, 0), depth=0.05)

    # Upper floors: recessed window grids with staggered venetian blinds, sills, lintels & flower boxes
    n_win = 3 if w >= 4.2 else 2
    span = w - 1.15
    for fl in range(1, floors):
        wy = gf_h + (fl - 1) * uf_h + uf_h * 0.54
        for iw in range(n_win):
            wx = -span / 2 + (span * iw / max(1, n_win - 1)) if n_win > 1 else 0.0
            open_amt = 0.22 + (((seed * 17 + fl * 31 + iw * 13) % 7) / 7.0) * 0.50
            is_lit = lit * (1.05 if ((seed + fl * 3 + iw) % 2 == 0) else 0.0)
            has_fb = (fl == 1 and (seed + iw) % 2 == 0)
            make_window_unit(
                hs, w=0.90 if n_win == 3 else 1.04, h=1.24,
                loc=(wx, wy, fz + 0.008), depth=0.19,
                frame_col=frame_col, sill_mat=m_trim,
                blinds=True, blind_open=open_amt, lit=is_lit,
                mullions=(2, 2), flower_box=has_fb,
            )

    # Decorative overhanging roof cornice, corbel brackets, stepped brick parapet & coping cap
    obj('corn_1', g_rbox(w + 0.22, 0.16, d + 0.22, r=0.02, seg=2), m_trim, (0, tot_h + 0.04, 0.05), parent=hs)
    obj('corn_2', g_rbox(w + 0.42, 0.20, d + 0.36, r=0.025, seg=2), m_trim, (0, tot_h + 0.20, 0.12), parent=hs)
    n_corb = max(5, int(w / 0.58))
    for i in range(n_corb):
        cx = -w / 2 + 0.24 + (w - 0.48) * (i / max(1, n_corb - 1))
        obj('corb', g_rbox(0.11, 0.22, 0.20, r=0.012, seg=2, top_z=1.35), m_trim, (cx, tot_h - 0.06, fz + 0.12), parent=hs)
    par_h = 0.48 + (seed % 3) * 0.14
    obj('parapet', g_rbox(w + 0.04, par_h, 0.28, r=0.018, seg=2), m_brick, (0, tot_h + 0.30 + par_h / 2, fz - 0.08), parent=hs)
    obj('coping', g_rbox(w + 0.16, 0.10, 0.36, r=0.016, seg=2), m_trim, (0, tot_h + 0.30 + par_h + 0.04, fz - 0.08), parent=hs)

    # Drainpipe downspout running vertically down the corner with iron wall brackets
    dx = -w / 2 + 0.08 if seed % 2 == 0 else w / 2 - 0.08
    obj('dp_pipe', g_cyl(0.042, 0.042, tot_h + 0.1, 10), m_dark_m, (dx, tot_h / 2, fz + 0.14), parent=hs)
    obj('dp_boot', g_tube([(dx, 0.35, fz + 0.14), (dx, 0.20, fz + 0.26)], 0.044, 8), m_dark_m, parent=hs)
    for by in range(1, int(tot_h), 2):
        obj('dp_clip', g_rbox(0.12, 0.04, 0.08, r=0.005, seg=1), m_dark_m, (dx, float(by), fz + 0.13), parent=hs)

    # Rooftop brick chimney with twin terracotta clay flue pots + HVAC box
    chx = (0.30 if seed % 2 == 0 else -0.28) * w
    obj('chim', g_rbox(0.68, 1.05, 0.62, r=0.02, seg=2), m_brick, (chx, tot_h + 0.72, -0.55), parent=hs)
    obj('chim_cap', g_rbox(0.80, 0.10, 0.74, r=0.015, seg=2), m_trim, (chx, tot_h + 1.26, -0.55), parent=hs)
    m_clay = mat_concrete('#b56343', '#8a452b', bump=0.35)
    for fx in (-0.16, 0.16):
        obj('flue', g_cyl(0.10, 0.12, 0.34, 12), m_clay, (chx + fx, tot_h + 1.46, -0.55), parent=hs)
    if seed % 2 == 1:
        obj('hvac', g_rbox(0.95, 0.58, 0.75, r=0.025, seg=2), mat_painted_metal('#7a828a', rough=0.45, metallic=0.6), (-chx * 0.7, tot_h + 0.56, -0.35), parent=hs)
    return hs

# ---------------- Street Dressing Generators ----------------
def make_sidewalk(
    parent,
    x0=-24.0,
    x1=24.0,
    z_center=-2.15,
    width=3.6,
    height=0.14,
    curb_side=1,
    paver_c1='#a85b44',
    paver_c2='#7d4232',
    paver_c3='#c47e5c',
    pattern='herringbone',
    scale=4.5,
):
    """Herringbone brick paver sidewalk with segmented beveled concrete curb stones and gutter lip."""
    g = grp('sidewalk', (0, 0, 0), parent=parent)
    w_len = x1 - x0
    cx = (x0 + x1) * 0.5
    m_paver = mat_brick_paver(paver_c1, paver_c2, paver_c3, mortar='#4e4942', scale=scale, pattern=pattern, bump=0.52, ao_dist=0.58)
    m_curb = mat_concrete('#c2bbb0', '#8c857a', scale=1.2, bump=0.36, ao_dist=0.62)

    curb_d = 0.24
    walk_d = width - curb_d
    walk_z = z_center - curb_side * (curb_d * 0.5)
    curb_z = z_center + curb_side * (width * 0.5 - curb_d * 0.5)

    obj('sw_bricks', g_rbox(w_len, height, walk_d, r=0.008, seg=1), m_paver, (cx, height * 0.5, walk_z), parent=g)
    # Segmented beveled concrete curb stones (expansion joints every 1.45 m!)
    seg_l = 1.45
    n_seg = max(1, int(round(w_len / seg_l)))
    act_l = w_len / n_seg
    for i in range(n_seg):
        sx = x0 + (i + 0.5) * act_l
        obj('curb_blk', g_rbox(act_l - 0.018, height + 0.016, curb_d, r=0.022, seg=3), m_curb, (sx, (height + 0.016) * 0.5, curb_z), parent=g)
    # Concrete drainage gutter apron meeting the asphalt road
    gutter_z = curb_z + curb_side * (curb_d * 0.5 + 0.20)
    obj('gutter', g_rbox(w_len, 0.014, 0.40, r=0.004, seg=1), mat_concrete('#9f988d', '#6e685e', scale=1.4, bump=0.38, ao_dist=0.65), (cx, 0.005, gutter_z), parent=g)
    return g

def make_road(parent, length=68.0, width=12.5, z_center=5.2, double_yellow=True, yellow_z=3.8, crosswalk_x=None):
    """Weathered PBR asphalt road with double-yellow center lines, white shoulder lines, grates & manholes."""
    g = grp('road_grp', (0, 0, 0), parent=parent)
    m_asph = mat_asphalt('#2f3238', '#4a4d55', scale=1.0, bump=0.46, ao_dist=0.80)
    m_yel = mat_concrete('#e3b128', '#b88918', scale=3.2, bump=0.25, rough_min=0.68, rough_max=0.84, ao_dist=0.45, ao_strength=0.45)
    m_wht = mat_concrete('#e8e4da', '#c0bbb0', scale=3.2, bump=0.25, rough_min=0.70, rough_max=0.86, ao_dist=0.45, ao_strength=0.45)
    m_iron = mat_painted_metal('#2d3136', rough=0.48, metallic=0.75, bump=0.32)

    obj('asphalt', g_plane(length, width), m_asph, (0, 0.0, z_center), (-P2, 0, 0), g)
    if double_yellow:
        for dz in (-0.11, 0.11):
            obj('dy_line', g_box(length, 0.006, 0.11), m_yel, (0, 0.003, yellow_z + dz), parent=g, shadow=False)
    # White parking / shoulder edge line
    obj('edge_ln', g_box(length, 0.005, 0.09), m_wht, (0, 0.0025, 0.25), parent=g, shadow=False)

    if crosswalk_x is not None:
        for k in range(7):
            zz = 0.8 + k * 0.95
            obj('xwalk', g_box(2.1, 0.006, 0.48), m_wht, (crosswalk_x, 0.003, zz), parent=g, shadow=False)

    # Storm drain grates along the gutter + cast-iron manhole covers
    for gx in (-6.5, 4.6):
        gg = grp('grate', (gx, 0.011, -0.04), parent=g)
        obj('g_fr', g_rbox(0.68, 0.012, 0.36, r=0.004, seg=1), m_iron, parent=gg, shadow=False)
        for s in range(7):
            obj('g_bar', g_box(0.035, 0.016, 0.28), m_iron, (-0.26 + s * 0.086, 0.002, 0), parent=gg, shadow=False)
    for mx in (-1.2, 10.4):
        obj('manhole', g_cyl(0.38, 0.40, 0.016, 24), m_iron, (mx, 0.007, 2.35), parent=g, shadow=False)
        obj('mhring', g_torus(0.34, 0.014, 24, 6), m_iron, (mx, 0.014, 2.35), (P2, 0, 0), g, shadow=False)
    return g

def make_streetlamp(parent, x, z, y=0.14, h=3.85, arm_dir=1, col='#1c2329', lit=1.0, add_light=True):
    """Ornate cast-iron streetlamp with stepped pedestal base, tapered fluted post,
    curved gooseneck arm, hexagonal beveled lantern with glass panes, and warm practical light.
    """
    g = grp('streetlamp', (x, y, z), parent=parent)
    m_iron = mat_painted_metal(col, rough=0.34, metallic=0.80, bump=0.16)
    m_glass = mat_glass_reflective('#2b3640', rough=0.06, alpha_base=0.22, alpha_edge=0.72, reflect_strength=0.22)
    m_bulb = mat_emit('#ffdb8c', s=7.2 * max(0.25, lit), practical_kind='lamp')

    base_prof = [
        (0.18, 0.0), (0.18, 0.08), (0.145, 0.14), (0.135, 0.46),
        (0.115, 0.56), (0.095, 0.68), (0.11, 0.72), (0.072, 0.78),
    ]
    obj('lp_base', g_lathe(base_prof, 16), m_iron, parent=g, smooth=True)
    obj('lp_post', g_cyl(0.044, 0.068, h - 0.76, 12), m_iron, (0, 0.76 + (h - 0.76) / 2, 0), parent=g, smooth=True)
    for ry in (1.75, h - 0.12):
        obj('lp_ring', g_torus(0.062, 0.016, 16, 8), m_iron, (0, ry, 0), (P2, 0, 0), g, smooth=True)
    # Crossbar ladder rest (classic city detail!)
    obj('lp_cross', g_cyl(0.014, 0.014, 0.46, 8), m_iron, (0, h - 0.34, 0), (0, 0, P2), g)
    for sx in (-1, 1):
        obj('lp_cball', g_sphere(0.026, 8, 6), m_iron, (sx * 0.24, h - 0.34, 0), parent=g, smooth=True)

    # Graceful curved gooseneck or upright crown bracket
    if arm_dir != 0:
        d_ = 1 if arm_dir > 0 else -1
        pts = [(0, h - 0.06, 0), (0, h + 0.28, d_ * 0.12), (0, h + 0.46, d_ * 0.42), (0, h + 0.38, d_ * 0.68), (0, h + 0.20, d_ * 0.76)]
        obj('lp_arm', g_tube(pts, 0.026, 10, r_end=0.018), m_iron, parent=g, smooth=True)
        lz, ly = d_ * 0.76, h - 0.02
    else:
        lz, ly = 0.0, h + 0.22

    # Hexagonal beveled lantern cage + peaked cap + finial + glowing glass globe
    lg = grp('lantern', (0, ly, lz), parent=g)
    cap_prof = [(0.21, 0.14), (0.18, 0.20), (0.07, 0.29), (0.032, 0.34), (0.018, 0.40), (0.004, 0.44)]
    obj('lt_cap', g_lathe(cap_prof, 6), m_iron, parent=lg)
    obj('lt_bot', g_lathe([(0.02, -0.18), (0.08, -0.14), (0.13, -0.10)], 6), m_iron, parent=lg)
    for k in range(6):
        a = k * (math.pi / 3.0)
        obj('lt_rib', g_tube([(math.cos(a) * 0.12, -0.10, math.sin(a) * 0.12), (math.cos(a) * 0.19, 0.14, math.sin(a) * 0.19)], 0.010, 6), m_iron, parent=lg)
    obj('lt_glass', g_cyl(0.175, 0.115, 0.23, 6, caps=False), m_glass, (0, 0.02, 0), parent=lg, shadow=False)
    obj('lt_bulb', g_sphere(0.082, 12, 10), m_bulb, (0, 0.02, 0), parent=lg, smooth=True, shadow=False)
    if add_light:
        lamp(g, 0, ly - 0.16, lz, energy=160.0 * lit, col=(1.0, 0.78, 0.45), r=0.22, practical_kind='lamp')
    return g

def make_hydrant(parent, x, z, y=0.14, col='#b82620', ry=0.0):
    """Multi-part cast-iron fire hydrant: bolted flange, fluted barrel, dome bonnet, side hose nozzles & caps."""
    g = grp('hydrant', (x, y, z), (0, ry, 0), parent)
    m_red = mat_painted_metal(col, rough=0.30, metallic=0.55, bump=0.18)
    m_cap = mat_painted_metal('#cfd4d9', rough=0.28, metallic=0.82)
    prof = [
        (0.185, 0.00), (0.185, 0.055), (0.145, 0.09), (0.138, 0.50),
        (0.165, 0.53), (0.165, 0.57), (0.148, 0.62), (0.112, 0.70),
        (0.055, 0.745), (0.042, 0.76),
    ]
    obj('hy_body', g_lathe(prof, 16), m_red, parent=g, smooth=True)
    obj('hy_nut', g_cyl(0.036, 0.040, 0.065, 5), m_cap, (0, 0.79, 0), parent=g)
    # Base flange bolts
    for k in range(6):
        a = k * (math.pi / 3.0)
        obj('hy_bolt', g_cyl(0.015, 0.015, 0.025, 6), m_cap, (math.cos(a) * 0.155, 0.065, math.sin(a) * 0.155), parent=g, shadow=False)
    # Left & right hose nozzles with threaded rings & hex caps
    for sx in (-1, 1):
        obj('hy_noz', g_cyl(0.062, 0.068, 0.14, 14), m_red, (sx * 0.145, 0.41, 0), (0, 0, P2), g, smooth=True)
        obj('hy_cap', g_cyl(0.068, 0.068, 0.042, 6), m_cap, (sx * 0.21, 0.41, 0), (0, 0, P2), g)
        obj('hy_cnut', g_cyl(0.024, 0.024, 0.030, 5), m_cap, (sx * 0.24, 0.41, 0), (0, 0, P2), g, shadow=False)
    # Large front pumper nozzle
    obj('hy_pnoz', g_cyl(0.082, 0.088, 0.13, 16), m_red, (0, 0.36, 0.13), (P2, 0, 0), g, smooth=True)
    obj('hy_pcap', g_cyl(0.088, 0.088, 0.045, 6), m_cap, (0, 0.36, 0.195), (P2, 0, 0), g)
    return g

def make_street_sign(parent, x, z, y=0.14, label='MAPLE ST', sub_label='ONE WAY', h=2.75, ry=0.0):
    """Galvanized street-sign post with readable beveled street-name blade and secondary sign."""
    g = grp('street_sign', (x, y, z), (0, ry, 0), parent)
    m_galv = mat_painted_metal('#9aa3ab', rough=0.34, metallic=0.86)
    obj('ss_shoe', g_rbox(0.16, 0.08, 0.16, r=0.014, seg=2), m_galv, (0, 0.04, 0), parent=g)
    obj('ss_pole', g_cyl(0.032, 0.036, h, 12), m_galv, (0, h / 2, 0), parent=g, smooth=True)
    obj('ss_cap', g_sphere(0.040, 10, 8), m_galv, (0, h + 0.02, 0), parent=g, smooth=True)
    make_signboard(g, f'st_{label}', label, w=0.96, h=0.26, bg='#1a633b', fg='#f7f5ee', border='#f2f0e8',
                   loc=(0.0, h - 0.16, 0.04), depth=0.028, font_style='sans')
    if sub_label:
        make_signboard(g, f'st_{sub_label}', sub_label, w=0.78, h=0.22, bg='#1d2126', fg='#f7f5ee', border='#e8e6de',
                       loc=(0.0, h - 0.46, 0.04), rot=(0, 0.22, 0), depth=0.024, font_style='sans')
    return g

def make_bench(parent, x, z, y=0.14, ry=0.0, w=1.68):
    """Classic city bench with curved beveled wooden slats and cast-iron leg/armrest frames."""
    g = grp('bench', (x, y, z), (0, ry, 0), parent)
    m_wood = mat_wood('#854f2a', '#4f2c15', scale=4.2, axis='X')
    m_iron = mat_painted_metal('#1d2328', rough=0.36, metallic=0.80)
    # 5 contoured seat slats
    for i, (sy, sz, rx) in enumerate(((0.41, 0.22, 0.18), (0.43, 0.11, 0.04), (0.43, 0.0, -0.02), (0.42, -0.11, -0.08), (0.41, -0.21, -0.12))):
        obj('bslat', g_rbox(w, 0.032, 0.088, r=0.008, seg=2), m_wood, (0, sy, sz), (rx, 0, 0), g)
    # 3 angled backrest slats
    for sy, sz in ((0.61, -0.26), (0.73, -0.30), (0.85, -0.34)):
        obj('bback', g_rbox(w, 0.095, 0.030, r=0.008, seg=2), m_wood, (0, sy, sz), (-0.28, 0, 0), g)
    # Cast-iron side frames + scrolled armrests
    for sx in (-1, 1):
        lx = sx * (w * 0.41)
        obj('bl_f', g_tube([(lx, 0.0, 0.24), (lx, 0.41, 0.20), (lx, 0.62, 0.18), (lx, 0.62, -0.22)], 0.024, 8), m_iron, parent=g, smooth=True)
        obj('bl_b', g_tube([(lx, 0.0, -0.26), (lx, 0.42, -0.20), (lx, 0.89, -0.35)], 0.024, 8), m_iron, parent=g, smooth=True)
        obj('bl_s', g_tube([(lx, 0.41, 0.22), (lx, 0.40, -0.22)], 0.024, 8), m_iron, parent=g)
        for fz in (0.24, -0.26):
            obj('bfoot', g_rbox(0.08, 0.025, 0.11, r=0.006, seg=1), m_iron, (lx, 0.012, fz), parent=g)
    obj('b_str', g_cyl(0.016, 0.016, w * 0.82, 8), m_iron, (0, 0.26, -0.02), (0, 0, P2), g)
    return g

def make_tree(
    parent,
    x,
    z,
    y=0.14,
    h=5.1,
    spread=1.95,
    seed=1,
    col1='#2b5e24',
    col2='#4b8a35',
    col_tip='#7ab54c',
    planter=True,
):
    """Multi-branch deciduous street tree with flared bark trunk, forked limbs, and layered
    organically displaced foliage clusters (never a single cone or plain sphere!).
    """
    rr = random.Random(seed * 97 + 13)
    g = grp(f'tree_{seed}', (x, y, z), parent=parent)
    m_bark = mat_wood('#543824', '#2e1d11', scale=5.5, rough_min=0.78, rough_max=0.94, bump=0.58, axis='Y')
    m_f1 = mat_foliage(col1, col2, col_tip, scale=4.2, ao_strength=0.72)
    m_f2 = mat_foliage('#356d2a', '#5a993f', '#89c255', scale=5.0, ao_strength=0.64)
    m_f3 = mat_foliage('#25501f', '#3f782d', '#6ba342', scale=3.8, ao_strength=0.76)
    fmats = (m_f1, m_f2, m_f3)

    if planter:
        m_curb = mat_concrete('#b8b0a2', '#827b6f', bump=0.35)
        m_soil = mat_asphalt('#30241c', '#453528', scale=2.5, bump=0.65, rough_min=0.88, rough_max=0.96)
        pw = 1.24
        obj('tp_soil', g_rbox(pw - 0.14, 0.06, pw - 0.14, r=0.01, seg=1), m_soil, (0, 0.03, 0), parent=g)
        for sx in (-1, 1):
            obj('tp_cx', g_rbox(0.11, 0.13, pw, r=0.016, seg=2), m_curb, (sx * pw / 2, 0.065, 0), parent=g)
            obj('tp_cz', g_rbox(pw + 0.10, 0.13, 0.11, r=0.016, seg=2), m_curb, (0, 0.065, sx * pw / 2), parent=g)

    # Organic gently-curved root-flared main trunk
    tr_h = h * 0.50
    bx1, bz1 = rr.uniform(-0.10, 0.10), rr.uniform(-0.10, 0.10)
    trunk_pts = [
        (0, 0.0, 0),
        (bx1 * 0.4, tr_h * 0.32, bz1 * 0.4),
        (bx1, tr_h * 0.68, bz1),
        (bx1 * 0.7, tr_h, bz1 * 0.6),
    ]
    obj('trunk', g_tube(trunk_pts, 0.22, 12, r_end=0.125, cap_ends=True), m_bark, parent=g, smooth=True)
    # Visible root flare buttresses at trunk base
    for k in range(4):
        a = k * P2 + rr.uniform(-0.25, 0.25)
        rpts = [(math.cos(a) * 0.28, 0.0, math.sin(a) * 0.28), (math.cos(a) * 0.14, 0.26, math.sin(a) * 0.14), (0, 0.55, 0)]
        obj('root', g_tube(rpts, 0.085, 7, r_end=0.045, cap_ends=True), m_bark, parent=g, smooth=True)

    # 5-6 forked primary limbs + secondary twigs + clustered organic foliage blobs
    top_pt = trunk_pts[-1]
    n_br = 6
    tips = [(top_pt[0], h * 0.88, top_pt[2], spread * 0.46)]
    for i in range(n_br):
        a = (i / n_br) * 2.0 * math.pi + rr.uniform(-0.22, 0.22)
        elev_y = tr_h + h * rr.uniform(0.18, 0.34)
        rad = spread * rr.uniform(0.46, 0.78)
        mid = (
            top_pt[0] + math.cos(a) * rad * 0.52,
            tr_h + (elev_y - tr_h) * 0.58,
            top_pt[2] + math.sin(a) * rad * 0.52,
        )
        end = (top_pt[0] + math.cos(a) * rad, elev_y, top_pt[2] + math.sin(a) * rad)
        b_start = (top_pt[0], tr_h * rr.uniform(0.84, 0.99), top_pt[2])
        obj('branch', g_tube([b_start, mid, end], 0.085, 8, r_end=0.032, cap_ends=True), m_bark, parent=g, smooth=True)
        tips.append((end[0], end[1] + 0.14, end[2], spread * rr.uniform(0.32, 0.44)))

        # Forked secondary twig branching upward-outward
        a2 = a + rr.choice((-1, 1)) * rr.uniform(0.45, 0.80)
        end2 = (mid[0] + math.cos(a2) * spread * 0.36, mid[1] + h * rr.uniform(0.12, 0.22), mid[2] + math.sin(a2) * spread * 0.36)
        obj('twig', g_tube([mid, end2], 0.048, 6, r_end=0.018, cap_ends=True), m_bark, parent=g, smooth=True)
        tips.append((end2[0], end2[1] + 0.10, end2[2], spread * rr.uniform(0.26, 0.38)))

    # 18+ overlapping organically displaced foliage puffs (rich internal shadow depth & dappled light!)
    for idx, (tx, ty, tz, rad) in enumerate(tips):
        obj('fol', g_blob(rad, u=14, v=10, seed=seed * 31 + idx, amp=0.25, sx=1.12, sy=0.76, sz=1.08),
            fmats[idx % 3], (tx, ty, tz), (rr.uniform(-0.2, 0.2), rr.uniform(0, 6.28), rr.uniform(-0.2, 0.2)), g, smooth=True)
        if idx % 2 == 0:
            ox, oy, oz = rr.uniform(-0.32, 0.32), rr.uniform(0.14, 0.38), rr.uniform(-0.32, 0.32)
            obj('fol_hi', g_blob(rad * 0.74, u=12, v=8, seed=seed * 53 + idx + 7, amp=0.28, sx=1.08, sy=0.74, sz=1.05),
                m_f2, (tx + ox, ty + oy, tz + oz), (0, rr.uniform(0, 6.28), 0), g, smooth=True)
    return g

def make_planter(parent, x, z, y=0.14, w=0.82, h=0.44, seed=1):
    """Beveled stone/terracotta sidewalk planter box with lush layered leafy shrub & flower accents."""
    g = grp(f'planter_{seed}', (x, y, z), parent=parent)
    m_pot = mat_concrete('#b86848' if seed % 2 == 0 else '#bdb5a6', '#7d4129' if seed % 2 == 0 else '#857d70', bump=0.35)
    m_soil = mat_asphalt('#2b2018', '#3d2e22', scale=3.0, bump=0.6)
    m_lf = mat_foliage('#2b6324', '#4d8f37', '#7eba4e', scale=7.5)
    obj('pl_box', g_rbox(w, h, w * 0.62, r=0.025, seg=2, top_x=1.08, top_z=1.08), m_pot, (0, h / 2, 0), parent=g)
    obj('pl_rim', g_rbox(w * 1.14, 0.07, w * 0.72, r=0.018, seg=2), m_pot, (0, h, 0), parent=g)
    obj('pl_soil', g_box(w * 0.96, 0.04, w * 0.56), m_soil, (0, h - 0.01, 0), parent=g)
    for k in range(5):
        ox = -w * 0.30 + k * (w * 0.15)
        oz = (0.06 if k % 2 else -0.05)
        obj('pl_lf', g_blob(0.18 + (k % 2) * 0.04, 12, 8, seed=seed * 19 + k, amp=0.28, sy=0.86), m_lf, (ox, h + 0.18 + (k % 3) * 0.04, oz), parent=g, smooth=True)
        if k in (1, 3):
            obj('pl_fl', g_sphere(0.036, 8, 6), mat_toon(('#e8564a', '#f5c542')[k % 2], rough=0.4), (ox, h + 0.34, oz + 0.08), parent=g, smooth=True, shadow=False)
    return g

def make_trash_bin(parent, x, z, y=0.14):
    """Slatted cast-iron city waste receptacle with domed hooded lid."""
    g = grp('trash_bin', (x, y, z), parent=parent)
    m_iron = mat_painted_metal('#202b28', rough=0.38, metallic=0.78)
    m_in = mat_painted_metal('#14181a', rough=0.65, metallic=0.45)
    obj('tb_base', g_cyl(0.24, 0.27, 0.08, 16), m_iron, (0, 0.04, 0), parent=g)
    obj('tb_in', g_cyl(0.22, 0.20, 0.72, 16), m_in, (0, 0.42, 0), parent=g)
    for k in range(12):
        a = k * (2.0 * math.pi / 12.0)
        obj('tb_slat', g_rbox(0.055, 0.70, 0.022, r=0.005, seg=1), m_iron, (math.cos(a) * 0.245, 0.42, math.sin(a) * 0.245), (0, -a + P2, 0), g)
    for ry in (0.14, 0.72):
        obj('tb_ring', g_torus(0.255, 0.018, 20, 8), m_iron, (0, ry, 0), (P2, 0, 0), g, smooth=True)
    obj('tb_lid', g_lathe([(0.28, 0.76), (0.26, 0.88), (0.17, 0.98), (0.04, 1.02)], 18), m_iron, parent=g, smooth=True)
    return g

def make_bollard(parent, x, z, y=0.14, col='#1f252b'):
    """Cast-iron decorative sidewalk bollard."""
    m = mat_painted_metal(col, rough=0.32, metallic=0.80)
    prof = [(0.11, 0.0), (0.11, 0.06), (0.08, 0.12), (0.072, 0.72), (0.088, 0.76), (0.076, 0.82), (0.048, 0.88), (0.004, 0.90)]
    return obj('bollard', g_lathe(prof, 16), m, (x, y, z), parent=parent, smooth=True)

def make_newsbox(parent, x, z, y=0.14, col='#c9342b', label='DAILY', ry=0.0):
    """Vintage coin-op sidewalk newspaper vending box with reflective window door."""
    g = grp('newsbox', (x, y, z), (0, ry, 0), parent)
    m_c = mat_car_paint(col, rough=0.22, metallic=0.25, coat=0.8)
    m_chr = mat_chrome('#dce3ea', rough=0.12)
    m_gl = mat_glass_reflective('#1a242c', rough=0.03, alpha_base=0.28, alpha_edge=0.82)
    obj('nb_ped', g_rbox(0.42, 0.34, 0.36, r=0.015, seg=2), mat_painted_metal('#24292e'), (0, 0.17, 0), parent=g)
    obj('nb_box', g_rbox(0.48, 0.56, 0.42, r=0.025, seg=2), m_c, (0, 0.60, 0), parent=g)
    obj('nb_cap', g_rbox(0.50, 0.16, 0.40, r=0.02, seg=2), m_c, (0, 0.94, -0.01), parent=g)
    obj('nb_pap', g_rbox(0.34, 0.34, 0.04, r=0.004, seg=1), mat_concrete('#ebe4d4', '#ccc3b0', world_space=False), (0, 0.60, 0.19), parent=g)
    obj('nb_gl', g_plane(0.36, 0.36), m_gl, (0, 0.60, 0.214), parent=g, shadow=False)
    obj('nb_hdl', g_rbox(0.24, 0.026, 0.04, r=0.008, seg=2), m_chr, (0, 0.82, 0.225), parent=g)
    make_signboard(g, f'nb_{label}', label, w=0.40, h=0.11, bg='#f2ece0', fg='#181c20', border=col, loc=(0, 0.94, 0.195), depth=0.016, font_style='serif')
    return g

def make_bistro_set(parent, x, z, y=0.14, ry=0.0):
    """Sidewalk café round bistro table with ceramic coffee cup and two wrought-iron chairs."""
    g = grp('bistro', (x, y, z), (0, ry, 0), parent)
    m_iron = mat_painted_metal('#1d2428', rough=0.35, metallic=0.82)
    m_top = mat_concrete('#ebe4d8', '#c8c0b2', scale=4.0, bump=0.18, rough_min=0.32, rough_max=0.46, world_space=False)
    m_wood = mat_wood('#7a4826', '#4a2914', scale=5.0)
    obj('bt_base', g_lathe([(0.24, 0), (0.22, 0.03), (0.045, 0.08), (0.03, 0.72)], 16), m_iron, parent=g, smooth=True)
    obj('bt_top', g_cyl(0.38, 0.38, 0.035, 24), m_top, (0, 0.73, 0), parent=g, smooth=True)
    obj('bt_rim', g_torus(0.38, 0.016, 28, 8), mat_chrome('#c9a24b', rough=0.22), (0, 0.73, 0), (P2, 0, 0), g, smooth=True)
    # Ceramic coffee saucer & mug
    obj('cup_s', g_cyl(0.068, 0.045, 0.012, 16), mat_toon('#f5f2eb', rough=0.18, spec=0.7), (0.10, 0.752, 0.06), parent=g, smooth=True)
    obj('cup_b', g_cyl(0.040, 0.032, 0.068, 16), mat_toon('#f5f2eb', rough=0.18, spec=0.7), (0.10, 0.788, 0.06), parent=g, smooth=True)
    for sx in (-1, 1):
        ch = grp('bchair', (sx * 0.56, 0, 0.04), (0, -sx * 1.32, 0), g)
        obj('cs_seat', g_cyl(0.19, 0.19, 0.026, 18), m_wood, (0, 0.45, 0), parent=ch, smooth=True)
        for lx in (-0.13, 0.13):
            for lz in (-0.13, 0.13):
                obj('cs_leg', g_cyl(0.012, 0.010, 0.45, 6), m_iron, (lx, 0.225, lz), parent=ch)
        obj('cs_bk', g_torus(0.16, 0.013, 20, 6, math.pi * 1.1), m_iron, (0, 0.72, -0.17), (0.12, 0, -0.15), ch, smooth=True)
        for lx in (-0.14, 0.14):
            obj('cs_bp', g_cyl(0.012, 0.012, 0.34, 6), m_iron, (lx, 0.61, -0.16), (-0.10, 0, 0), ch)
    return g

def make_crate(parent, x, z, y=0.14, w=0.52, h=0.38, d=0.40, ry=0.18):
    """Slatted beveled wooden delivery crate."""
    g = grp('crate', (x, y, z), (0, ry, 0), parent)
    mw = mat_wood('#99693b', '#664222', scale=4.5, axis='X')
    md = mat_wood('#6e4824', '#452b14', scale=5.0, axis='Y')
    obj('cr_in', g_box(w - 0.06, h - 0.05, d - 0.06), md, (0, h / 2, 0), parent=g)
    for sx in (-1, 1):
        for sz in (-1, 1):
            obj('cr_p', g_rbox(0.05, h, 0.05, r=0.006, seg=1), md, (sx * (w / 2 - 0.025), h / 2, sz * (d / 2 - 0.025)), parent=g)
    for r in range(3):
        ry_h = 0.065 + r * ((h - 0.13) / 2.0)
        for sz in (-1, 1):
            obj('cr_sf', g_rbox(w, 0.088, 0.022, r=0.005, seg=1), mw, (0, ry_h, sz * (d / 2 - 0.01)), parent=g)
        for sx in (-1, 1):
            obj('cr_ss', g_rbox(0.022, 0.088, d, r=0.005, seg=1), mw, (sx * (w / 2 - 0.01), ry_h, 0), parent=g)
    obj('cr_top', g_rbox(w + 0.02, 0.024, d + 0.02, r=0.005, seg=1), mw, (0, h + 0.01, 0), parent=g)
    return g

def make_cloud(parent, loc, scale=1.0, seed=1):
    """Soft atmospheric multi-lobe 3D cloud (no black outline, responds cleanly to Nishita/golden sky)."""
    rr = random.Random(seed * 41 + 5)
    g = grp(f'cloud_{seed}', loc, parent=parent)
    mc = mat_cloud()
    lobes = [
        (0.0, 0.28, 0.0, 1.45, 1.35, 0.62, 0.85),
        (-1.25, 0.08, 0.15, 1.15, 1.25, 0.56, 0.80),
        (1.30, 0.12, -0.10, 1.20, 1.30, 0.58, 0.82),
        (-2.25, -0.10, 0.05, 0.88, 1.25, 0.46, 0.72),
        (2.32, -0.08, 0.10, 0.92, 1.20, 0.48, 0.74),
        (-0.55, 0.56, -0.12, 0.98, 1.15, 0.62, 0.78),
        (0.62, 0.48, 0.12, 0.92, 1.10, 0.58, 0.76),
    ]
    for k, (lx, ly, lz, rad, sx, sy, sz) in enumerate(lobes):
        obj('cpuff', g_blob(rad * scale, u=14, v=10, seed=seed * 17 + k, amp=0.18, sx=sx, sy=sy, sz=sz),
            mc, (lx * scale, ly * scale, lz * scale), (0, rr.uniform(-0.3, 0.3), 0), g, smooth=True, shadow=False)
    return g

# ---------------- Storytelling Cutaways & Glowing Clue Highlights ----------------
def make_cutaway_notebook(parent, loc=(0, 0, 0), rot=(0, 0, 0), title='CASE NOTE', lines=('CHECK THE', 'TEAL SEDAN', 'AT 5:15 PM'), scale=1.0):
    """Close-up ready open leather/spiral detective notebook with crisp readable text & brass pen."""
    g = grp('cut_notebook', loc, rot, parent)
    g.scale = (scale,) * 3
    m_cov = mat_fabric('#4a2618', '#2a140c', scale=45.0)
    m_pap = mat_concrete('#f5eedc', '#e0d6be', scale=6.0, bump=0.10, rough_min=0.80, rough_max=0.92, world_space=False)
    m_ink = mat_toon('#1c2028', rough=0.65, ao=False)
    m_red = mat_toon('#b82420', rough=0.55, ao=False)
    m_chr = mat_chrome('#d8e0e8', rough=0.12)

    obj('nb_cov', g_rbox(0.56, 0.022, 0.38, r=0.008, seg=2), m_cov, (0, 0, 0), parent=g)
    for sx in (-1, 1):
        obj('nb_pg', g_rbox(0.255, 0.026, 0.345, r=0.005, seg=2), m_pap, (sx * 0.132, 0.018, 0), (0, 0, -sx * 0.035), g)
    for k in range(10):
        obj('nb_ring', g_torus(0.022, 0.004, 14, 6), m_chr, (0, 0.026, -0.145 + k * 0.032), (0, P2, 0), g, shadow=False)
    make_text_3d('nb_title', title, m_red, size=0.036, extrude=0.001, bevel=0.0,
                 loc=(0.132, 0.034, -0.105), rot=(-P2, 0, 0), parent=g, style='display', max_width=0.21)
    make_text_3d('nb_body', '\n'.join(lines), m_ink, size=0.028, extrude=0.001, bevel=0.0,
                 loc=(0.132, 0.034, 0.02), rot=(-P2, 0, 0), parent=g, style='sans', max_width=0.21)
    # Ruled lines on left page
    for r in range(7):
        obj('nb_ln', g_box(0.20, 0.0015, 0.003), mat_toon('#7e9cb8', ao=False), (-0.132, 0.032, -0.11 + r * 0.036), parent=g, shadow=False)
    # Resting gold-clipped pen
    pen = grp('nb_pen', (-0.06, 0.044, 0.03), (0, 0.32, 0), g)
    obj('pen_b', g_cyl(0.009, 0.009, 0.24, 12), mat_car_paint('#1c3a5c', rough=0.14), (0, 0, 0), (P2, 0, 0), pen, smooth=True)
    obj('pen_t', g_cone(0.009, 0.032, 10), mat_chrome('#d4a84a', rough=0.18), (0, 0, 0.136), (P2, 0, 0), pen, smooth=True)
    return g

def make_cutaway_calendar(parent, loc=(0, 0, 0), rot=(0, 0, 0), month='OCT', day='17', note='DEADLINE', scale=1.0):
    """Readable wall flip-calendar cutaway prop with circled red reveal date."""
    g = grp('cut_calendar', loc, rot, parent)
    g.scale = (scale,) * 3
    m_pap = mat_concrete('#f6f0e2', '#dfd7c5', scale=5.0, bump=0.08, world_space=False)
    m_top = mat_painted_metal('#a82422', rough=0.38, metallic=0.15)
    m_blk = mat_toon('#1b1d22', rough=0.6, ao=False)
    m_wht = mat_toon('#faf6ee', rough=0.5, emit='#faf6ee', emit_s=0.1, ao=False)
    obj('cal_bk', g_rbox(0.46, 0.56, 0.032, r=0.010, seg=2), mat_wood('#3d2516', '#21130b'), (0, 0, -0.016), parent=g)
    obj('cal_pg', g_rbox(0.42, 0.50, 0.024, r=0.005, seg=1), m_pap, (0, -0.01, 0.006), parent=g)
    obj('cal_hd', g_rbox(0.42, 0.13, 0.026, r=0.005, seg=1), m_top, (0, 0.175, 0.008), parent=g)
    for sx in (-0.12, 0.12):
        obj('cal_rg', g_torus(0.024, 0.005, 14, 6), mat_chrome('#dce2e8'), (sx, 0.245, 0.015), (0, P2, 0), g, shadow=False)
    make_text_3d('cal_mo', month, m_wht, size=0.082, extrude=0.002, bevel=0.0, loc=(0, 0.175, 0.024), parent=g)
    make_text_3d('cal_dy', day, m_blk, size=0.19, extrude=0.003, bevel=0.0, loc=(0, -0.02, 0.022), parent=g)
    obj('cal_cir', g_torus(0.125, 0.009, 28, 6), mat_emit('#d62b24', s=0.9), (0, -0.02, 0.023), parent=g, shadow=False)
    if note:
        make_text_3d('cal_nt', note, m_top, size=0.044, extrude=0.002, bevel=0.0, loc=(0, -0.195, 0.022), parent=g, style='sans')
    return g

def make_cutaway_clock(parent, loc=(0, 0, 0), rot=(0, 0, 0), r=0.40, hour=5, minute=15):
    """Beveled brass wall clock cutaway prop with reflective crystal lens. Returns (group, hour_hand, min_hand)."""
    g = grp('cut_clock', loc, rot, parent)
    m_br = mat_chrome('#caa045', rough=0.22, metallic=0.92)
    m_face = mat_concrete('#f7f1e1', '#e2d9c4', scale=4.0, bump=0.06, world_space=False)
    m_hand = mat_painted_metal('#1a1c20', rough=0.32, metallic=0.8)
    m_gl = mat_glass_reflective('#1d2a34', rough=0.02, alpha_base=0.14, alpha_edge=0.58, reflect_strength=0.25)

    obj('clk_case', g_cyl(r * 1.04, r * 1.08, 0.08, 32), m_br, (0, 0, -0.03), (P2, 0, 0), g, smooth=True)
    obj('clk_bezel', g_torus(r, r * 0.085, 36, 10), m_br, (0, 0, 0.01), parent=g, smooth=True)
    obj('clk_face', g_circle(r * 0.96, 36), m_face, (0, 0, 0.002), parent=g, shadow=False)
    for k in range(12):
        a = k * (math.pi / 6.0)
        tl = r * (0.16 if k % 3 == 0 else 0.09)
        tw = r * (0.045 if k % 3 == 0 else 0.024)
        obj('clk_tk', g_box(tw, tl, 0.008), m_hand, (math.sin(a) * (r * 0.80), math.cos(a) * (r * 0.80), 0.008), (0, 0, -a), g, shadow=False)
    hh = grp('clk_h', (0, 0, 0.018), (0, 0, -((hour % 12) + minute / 60.0) * math.pi / 6.0), g)
    obj('hh_b', g_rbox(r * 0.055, r * 0.52, 0.010, r=0.003, seg=1), m_hand, (0, r * 0.22, 0), parent=hh, shadow=False)
    mh = grp('clk_m', (0, 0, 0.026), (0, 0, -(minute / 60.0) * 2.0 * math.pi), g)
    obj('mh_b', g_rbox(r * 0.036, r * 0.74, 0.008, r=0.002, seg=1), m_hand, (0, r * 0.33, 0), parent=mh, shadow=False)
    obj('clk_pin', g_sphere(r * 0.055, 12, 8), m_br, (0, 0, 0.032), parent=g, smooth=True, shadow=False)
    obj('clk_glass', g_circle(r * 0.96, 36), m_gl, (0, 0, 0.042), parent=g, shadow=False)
    return g, hh, mh

def make_clue_highlight(
    parent,
    name='clue',
    loc=(0, 0.14, 0),
    kind='briefcase',
    glow_col='#ffd859',
    emit_energy=9.5,
    spot_energy=320.0,
    scale=1.0,
    rot=(0, 0.28, 0),
):
    """Hero storytelling reveal clue prop with glowing emissive rim halo (triggers Blender 4.2
    Compositor FOG_GLOW bloom cleanly), floating golden sparkle motes, and a focused spotlight pool.
    """
    g = grp(f'clue_{name}', loc, rot, parent)
    g.scale = (scale,) * 3

    m_glow = mat_emit(glow_col, s=emit_energy, unique=True)
    m_soft = mat_emit('#fff3c4', s=emit_energy * 0.65, unique=True)
    m_rim_base = m_glow.node_tree.nodes['Emission'].inputs[1]
    m_soft_in = m_soft.node_tree.nodes['Emission'].inputs[1]

    m_gold = mat_chrome('#f2c44e', rough=0.14, metallic=0.96)
    m_env = mat_concrete('#f7eccd', '#dfd0a8', scale=5.0, bump=0.10, world_space=False)
    m_wax = mat_car_paint('#b82022', rough=0.18, metallic=0.1, coat=1.0)

    if kind == 'envelope':
        # Glowing sealed evidence envelope resting on the ground/crate with red wax seal & brass key
        obj('cl_env', g_rbox(0.38, 0.022, 0.26, r=0.006, seg=2), m_env, (0, 0.015, 0), parent=g)
        obj('cl_seal', g_cyl(0.036, 0.038, 0.016, 16), m_wax, (0, 0.028, 0.01), parent=g, smooth=True)
        make_text_3d('cl_txt', 'EVIDENCE', mat_toon('#9c1e1c', ao=False), size=0.042, extrude=0.001, bevel=0.0,
                     loc=(0, 0.028, -0.068), rot=(-P2, 0, 0), parent=g, style='display')
        # Luminous golden outline bevel frame beneath the envelope
        obj('cl_edge', g_rbox(0.41, 0.012, 0.29, r=0.005, seg=1), m_glow, (0, 0.008, 0), parent=g, shadow=False)
        # Ornate glowing brass key resting beside it
        obj('cl_kb', g_torus(0.045, 0.012, 18, 8), m_gold, (0.24, 0.022, 0.04), (P2, 0, 0.4), g, smooth=True)
        obj('cl_ks', g_cyl(0.010, 0.010, 0.16, 10), m_gold, (0.31, 0.022, -0.02), (P2, 0, 0.65), g, smooth=True)
        ring_r = 0.34
    elif kind == 'key':
        # Giant tilted glowing golden key hovering slightly inside a glowing halo ring
        kg = grp('cl_key', (0, 0.24, 0), (0.32, 0.25, -0.22), g)
        obj('k_bow', g_torus(0.11, 0.026, 24, 10), m_gold, (-0.18, 0, 0), parent=kg, smooth=True)
        obj('k_sh', g_cyl(0.022, 0.022, 0.40, 14), m_gold, (0.08, 0, 0), (0, 0, P2), kg, smooth=True)
        obj('k_t1', g_rbox(0.036, 0.09, 0.024, r=0.005, seg=1), m_gold, (0.20, -0.05, 0), parent=kg)
        obj('k_t2', g_rbox(0.036, 0.065, 0.024, r=0.005, seg=1), m_gold, (0.26, -0.038, 0), parent=kg)
        obj('k_core', g_sphere(0.055, 12, 8), m_soft, (-0.18, 0, 0), parent=kg, smooth=True, shadow=False)
        ring_r = 0.36
    else:
        # Locked leather evidence briefcase with glowing golden seam, brass clasps & wax-sealed dossier on top
        m_case = mat_fabric('#4a2818', '#29150b', scale=46.0, rough_min=0.45, rough_max=0.65)
        obj('bc_bot', g_rbox(0.56, 0.14, 0.40, r=0.025, seg=3), m_case, (0, 0.075, 0), parent=g)
        obj('bc_glow', g_rbox(0.57, 0.028, 0.41, r=0.010, seg=2), m_glow, (0, 0.150, 0), parent=g, shadow=False)
        obj('bc_top', g_rbox(0.56, 0.09, 0.40, r=0.025, seg=3), m_case, (0, 0.205, -0.015), (-0.14, 0, 0), g)
        for sx in (-0.17, 0.17):
            obj('bc_cl', g_rbox(0.055, 0.06, 0.025, r=0.006, seg=1), m_gold, (sx, 0.155, 0.205), parent=g)
        obj('bc_hdl', g_torus(0.075, 0.014, 18, 8, math.pi), m_gold, (0, 0.13, 0.22), (P2, 0, 0), g, smooth=True)
        # Dossier envelope tucked on top
        obj('bc_env', g_rbox(0.32, 0.018, 0.22, r=0.005, seg=1), m_env, (0.02, 0.258, -0.01), (-0.14, 0.22, 0), g)
        obj('bc_seal', g_cyl(0.032, 0.034, 0.014, 16), m_wax, (0.02, 0.270, 0.00), (-0.14, 0, 0), g, smooth=True)
        ring_r = 0.46

    # Concentric glowing ground halo rings (clean bloom cue!)
    obj('cl_ring1', g_torus(ring_r, 0.018, 42, 8), m_glow, (0, 0.018, 0), (P2, 0, 0), g, smooth=True, shadow=False)
    obj('cl_ring2', g_torus(ring_r * 1.24, 0.009, 42, 6), m_soft, (0, 0.014, 0), (P2, 0, 0), g, smooth=True, shadow=False)
    # Floating golden sparkle diamonds orbiting softly around the reveal clue
    sparks = []
    for k in range(6):
        a = k * (math.pi / 3.0)
        sp = obj('cl_spk', g_octa(0.028 if k % 2 == 0 else 0.020), m_soft,
                 (math.cos(a) * (ring_r * 0.78), 0.22 + (k % 3) * 0.18, math.sin(a) * (ring_r * 0.78)),
                 parent=g, shadow=False)
        sparks.append(sp)

    # Focused overhead golden spotlight + tight warm point glow casting real falloff onto ground & nearby car!
    sp_data = bpy.data.lights.new(f'spot_{name}', 'SPOT')
    sp_data.energy = spot_energy
    sp_data.color = hexc(glow_col)[:3]
    sp_data.spot_size = math.radians(38.0)
    sp_data.spot_blend = 0.55
    sp_data.shadow_soft_size = 0.18
    sp_obj = bpy.data.objects.new(f'spot_{name}', sp_data)
    S.collection.objects.link(sp_obj)
    sp_obj.parent = g
    sp_obj.location = (0, 2.35, 0.25)
    sp_obj.rotation_euler = (-P2 + 0.10, 0, 0)

    pt_data = bpy.data.lights.new(f'pt_{name}', 'POINT')
    pt_data.energy = spot_energy * 0.28
    pt_data.color = hexc(glow_col)[:3]
    pt_data.shadow_soft_size = 0.14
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

def set_clue_glow(clue_or_name, strength=1.0, visible=True, frame=0):
    """Enable/pulse/hide a clue highlight prop and its spotlight."""
    info = CLUE_PROPS.get(clue_or_name) if isinstance(clue_or_name, str) else clue_or_name
    if info is None:
        return
    g = info['group']
    nv = not visible
    if g.hide_render != nv:
        g.hide_render = nv
    ch = info.get('_children')
    if ch is None:
        ch = info['_children'] = list(g.children_recursive)
    for c in ch:
        if c.hide_render != nv:
            c.hide_render = nv
    k = max(0.0, float(strength)) if visible else 0.0
    info['emit_main'].default_value = info['base_emit'] * k
    info['emit_soft'].default_value = info['base_emit'] * 0.65 * k
    info['spot'].energy = info['base_spot'] * k
    info['point'].energy = info['base_spot'] * 0.28 * k
    if visible and info['sparks']:
        rr_ = info['ring_r'] * 0.78
        for idx, sp in enumerate(info['sparks']):
            a = idx * (math.pi / 3.0) + frame * 0.04
            sp.location = (math.cos(a) * rr_, 0.24 + (idx % 3) * 0.18 + 0.06 * math.sin(frame * 0.12 + idx), math.sin(a) * rr_)
            sp.rotation_euler = (frame * 0.05, frame * 0.08 + idx, 0)
