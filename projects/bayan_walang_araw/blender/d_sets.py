# Blender 4.2+ EEVEE Next PBR sets for "bayan_walang_araw"
# ("Ang Bayan na Ilang Taon Nang Walang Araw" — Rjukan, Norway: the town in the shadow, Krossobanen 1928,
#  Martin Andersen's Solspeilet sun mirrors, 2013)
#
#   1. valley     (SET_X =   0) -> snowy Rjukan town square deep in a mountain gorge (shadow -> golden finale)
#   2. cablecar   (SET_X = 100) -> red Krossobanen gondola on a treadmill mountainside (shadow -> sun burst)
#   3. kafe       (SET_X = 200) -> cosy log-cabin Kafe Sola at night (moody interior, fire, pendant lamps)
#   4. classroom  (SET_X = 300) -> sunny Nordic classroom, watch-glare analogy (window sun shafts)
#
# Coordinates: three.js Y-up, set-local (ROOT rotates +90 deg X). Only characters are 2D cards.

SETS = {}
SET_X = {}
SET_LOOK = {}
PROP = {}

_WHITE_CARD = {'card_lit_mix': 0.10, 'card_emit_gain': 1.14, 'card_tint': (1.0, 1.0, 1.0)}

ANIM = {
    'snow': [], 'clouds': [], 'smoke': [], 'lamps': [], 'flag': None,
    'mirror_heads': [], 'mirror_glow': [], 'beams': [], 'pool_mat': None, 'pool_spot': None,
    'sparks': [],
    'c_world': None, 'c_clouds': [], 'c_sun': None, 'c_sun_mats': [], 'c_rays': [], 'c_gond': None, 'c_lantern': None,
    'k_flames': [], 'k_fire_light': None, 'k_lamps': [], 'k_steam': [],
    'x_glint_mats': [], 'x_shafts': [], 'x_flakes': [], 'x_dust': [],
}

_RJ = random.Random(2013)


class _Batch:
    """Merge hundreds of static bmeshes into a single multi-material Blender object (huge Workbench/EEVEE speedup)."""
    def __init__(self):
        self.mats = []
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new()

    def add(self, src_bm, mat, loc=(0, 0, 0), rot=(0, 0, 0), scale=1.0, smooth=False):
        if mat not in self.mats:
            self.mats.append(mat)
        mi = self.mats.index(mat)
        M = Matrix.LocRotScale(Vector(loc), Euler(rot, 'ZYX'), Vector((scale, scale, scale)))
        src_uv = src_bm.loops.layers.uv.active
        vmap = {v: self.bm.verts.new(M @ v.co) for v in src_bm.verts}
        for f in src_bm.faces:
            try:
                nf = self.bm.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                continue
            nf.material_index = mi
            nf.smooth = smooth
            if src_uv:
                for l, sl in zip(nf.loops, f.loops):
                    l[self.uv].uv = sl[src_uv].uv
        src_bm.free()

    def build(self, name, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), shadow=True):
        if not self.bm.faces:
            self.bm.free()
            return None
        return obj(name, self.bm, self.mats, loc=loc, rot=rot, parent=parent, smooth=False, shadow=shadow)


# ------------------------------------------------------------------------------
# Shared helpers
# ------------------------------------------------------------------------------
def _mat_screen(name, emit_s=0.42, rough=0.55):
    key = ('bwa_scr', name, emit_s, rough)
    if key in MATS:
        return MATS[key]
    p = os.path.join(DATA, 'tex', name + '.png')
    if not os.path.exists(p):
        return mat_emit('#ffe066', s=emit_s)
    m = bpy.data.materials.new('bwa_scr_' + name)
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
    MATS[key] = m
    return m


def _mat_mountain(name, rock='#5d6270', rock2='#363a45', snow='#f3f6fb', thr=0.42, scale=0.22):
    """Rock + snow mountain shader: snow settles on up-facing normals (Blender world Z = three.js Y)."""
    key = ('bwa_mtn', name)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new('bwa_mtn_' + name)
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Normal'], sep.inputs[0])
    noi = nt.nodes.new('ShaderNodeTexNoise')
    noi.inputs['Scale'].default_value = scale
    noi.inputs['Detail'].default_value = 7.0
    noi.inputs['Roughness'].default_value = 0.62
    nt.links.new(geo.outputs['Position'], noi.inputs['Vector'])
    noi2 = nt.nodes.new('ShaderNodeTexNoise')
    noi2.inputs['Scale'].default_value = scale * 9.0
    noi2.inputs['Detail'].default_value = 4.0
    nt.links.new(geo.outputs['Position'], noi2.inputs['Vector'])
    rk = _mix_rgba(nt, noi.outputs['Fac'], rock2, rock)
    rk2 = _mix_rgba(nt, _range(nt, noi2.outputs['Fac'], 0.35, 0.75, 0.0, 0.45), rk, '#262931')
    jitter = _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', noi.outputs['Fac'], 0.5), 0.9)
    mask_in = _math(nt, 'ADD', sep.outputs['Z'], jitter)
    snow_mask = _range(nt, mask_in, thr - 0.06, thr + 0.06, 0.0, 1.0)
    col = _mix_rgba(nt, snow_mask, rk2, snow)
    _inject_ao(nt, col, b.inputs['Base Color'], dist=1.6, strength=0.55, floor_val=0.25)
    b.inputs['Roughness'].default_value = 0.82
    nt.links.new(_bump(nt, noi2.outputs['Fac'], strength=0.45, dist=0.08), b.inputs['Normal'])
    MATS[key] = m
    return m


def _blob_point(c, r, seed, amp, sx, sy, sz, p):
    """Exact surface point of g_blob(r, seed, amp, sx, sy, sz) placed at c, in direction p (unit sphere dir)."""
    p = Vector(p).normalized()
    ph1, ph2, ph3 = seed * 1.73, seed * 2.91, seed * 4.17
    d = (math.sin(p.x * 3.1 + ph1) * math.cos(p.y * 2.7 + ph2) * 0.55
         + math.sin(p.z * 4.3 + ph3) * math.cos(p.x * 3.8 - ph1) * 0.30
         + math.sin((p.x + p.y - p.z) * 5.2 + ph2) * 0.15)
    k = 1.0 + amp * d
    return (c[0] + p.x * r * k * sx, c[1] + p.y * r * k * sy, c[2] + p.z * r * k * sz)


def _mountain(parent, name, c, r, seed, amp, sx, sy, sz, u=56, v=28, mat=None):
    o = obj(name, g_blob(r, u, v, seed=seed, amp=amp, sx=sx, sy=sy, sz=sz), mat or _mat_mountain('main'), c, parent=parent, smooth=True)
    return o, (c, r, seed, amp, sx, sy, sz)


def _quat_to(d, axis=(0, -1, 0)):
    return Vector(axis).rotation_difference(Vector(d).normalized())


_PINE_M = {}
def _pine_mats():
    if not _PINE_M:
        _PINE_M['f1'] = mat_foliage('#1d4a2c', '#2c6338', '#3f7a45', scale=6.0)
        _PINE_M['f2'] = mat_foliage('#183f27', '#245a31', '#356d3c', scale=6.0)
        _PINE_M['sn'] = mat_stucco('#f4f7fb', '#d6dee9', scale=6.0, bump=0.18, world_space=False)
        _PINE_M['tr'] = mat_wood('#4a3020', '#2b1a10', scale=6.0)
    return _PINE_M


def _pine_into(batch_sh, batch_nosh, loc, h=3.2, seed=1, snow=True, ry=0.0):
    """Append a 4-tier snowy Nordic spruce into batched meshes (same geometry, 1/9th objects)."""
    pm = _pine_mats()
    sc = h / 3.2
    M = Matrix.LocRotScale(Vector(loc), Euler((0, ry, 0), 'ZYX'), Vector((sc, sc, sc)))
    fm = pm['f1'] if seed % 2 else pm['f2']
    def xform(lp):
        return tuple(M @ Vector(lp))
    batch_sh.add(g_cyl(0.07, 0.11, 0.9, 8), pm['tr'], loc=xform((0, 0.45, 0)), rot=(0, ry, 0), scale=sc)
    for k, (y, rr, hh) in enumerate([(0.55, 1.0, 1.25), (1.25, 0.82, 1.1), (1.9, 0.62, 0.95), (2.5, 0.42, 0.8)]):
        batch_sh.add(g_cone(rr, hh, 10), fm, loc=xform((0, y + hh * 0.5, 0)), rot=(0, ry + seed * 0.7 + k, 0), scale=sc)
        if snow:
            batch_nosh.add(g_cone(rr * 0.78, hh * 0.62, 10), pm['sn'], loc=xform((0, y + hh * 0.5 + hh * 0.26, 0)), rot=(0, ry + seed * 0.7 + k + 0.3, 0), scale=sc)


def _pine(parent, loc, h=3.2, seed=1, snow=True, ry=0.0):
    b1, b2 = _Batch(), _Batch()
    _pine_into(b1, b2, (0, 0, 0), h=h, seed=seed, snow=snow, ry=0.0)
    g = grp('pine', loc, (0, ry, 0), parent)
    b1.build('pine_m', g, shadow=True)
    b2.build('pine_s', g, shadow=False)
    return g


def _gable(parent, w, d, y0, pitch, m_roof, m_snow, over=0.3, thick=0.16):
    """Gable roof (ridge along local X) with snow layers."""
    hd = d / 2 + over
    L = hd / math.cos(pitch)
    rise = hd * math.tan(pitch)
    for s in (-1, 1):
        obj('rf', g_rbox(w + over * 2, thick, L, r=0.02, seg=1), m_roof,
            (0, y0 + rise * 0.5, s * hd * 0.5), (s * pitch, 0, 0), parent=parent)
        obj('rs', g_rbox(w + over * 2 - 0.1, 0.12, L - 0.12, r=0.05, seg=2), m_snow,
            (0, y0 + rise * 0.5 + 0.13 / math.cos(pitch), s * hd * 0.5), (s * pitch, 0, 0), parent=parent, shadow=False)
    return y0 + rise


def _window(parent, loc, w, h, m_frame, m_glow, ry=0.0, m_snow=None):
    g = grp('win', loc, (0, ry, 0), parent)
    obj('fr', g_rbox(w + 0.16, h + 0.16, 0.10, r=0.015, seg=1), m_frame, (0, 0, 0), parent=g)
    obj('gl', g_plane(w, h), m_glow, (0, 0, 0.056), parent=g, shadow=False)
    obj('mv', g_box(0.05, h, 0.04), m_frame, (0, 0, 0.07), parent=g, shadow=False)
    obj('mh', g_box(w, 0.05, 0.04), m_frame, (0, h * 0.12, 0.07), parent=g, shadow=False)
    if m_snow is not None:
        obj('sl', g_rbox(w + 0.3, 0.07, 0.22, r=0.02, seg=1), m_frame, (0, -h / 2 - 0.1, 0.08), parent=g)
        obj('ss', g_blob(0.12, 10, 6, seed=3, amp=0.2, sx=(w + 0.25) / 0.24, sy=0.35, sz=0.8), m_snow, (0, -h / 2 - 0.04, 0.1), parent=g, shadow=False)
    return g


def _framed_board(parent, name, tex_name, w, h, loc, rot=(0, 0, 0), frame_col='#3a2618', emit_s=0.40, depth=0.07):
    g = grp('brd_' + name, loc, rot, parent)
    obj('bk', g_rbox(w + 0.14, h + 0.14, depth, r=0.018, seg=2), mat_wood(frame_col, '#1e120a', scale=5.0), (0, 0, -depth * 0.5 - 0.004), parent=g)
    obj('face', g_plane(w, h), _mat_screen(tex_name, emit_s=emit_s, rough=0.52), (0, 0, 0.006), parent=g, shadow=False)
    return g


def _house(parent, name, loc, ry, w, d, h, col, roof_col='#2d2a2e', m_glow=None, m_snow=None, smoke=True, seed=1):
    """Painted Norwegian wooden house batched into 2 meshes (structure + lit windows)."""
    g = grp('house_' + name, loc, (0, ry, 0), parent)
    mb = mat_wood(col, '#1c1410', scale=2.2, rough_min=0.55, rough_max=0.75, axis='X')
    mt = mat_stucco('#f2eee4', '#cfc8b8', scale=5.0)
    mr = mat_painted_metal(roof_col, rough=0.6, metallic=0.2)
    m_st = mat_concrete('#7d7a76', '#5a5753')
    m_dw = mat_wood('#3a2416', '#20140c', scale=5.0)
    m_br = mat_chrome('#d9b45a', rough=0.3)
    m_ch = mat_brick_wall('#7a3b2c', '#5a2a1f', mortar='#d9d2c8')
    b = _Batch()
    bg = _Batch()

    b.add(g_rbox(w + 0.12, 0.45, d + 0.12, r=0.03, seg=1), m_st, (0, 0.22, 0))
    b.add(g_rbox(w, h, d, r=0.03, seg=1), mb, (0, 0.45 + h / 2, 0))
    for k in range(int(h / 0.42)):
        b.add(g_box(w + 0.02, 0.03, d + 0.02), mb, (0, 0.6 + k * 0.42, 0))
    for sx in (-1, 1):
        for sz in (-1, 1):
            b.add(g_box(0.12, h, 0.12), mt, (sx * (w / 2), 0.45 + h / 2, sz * (d / 2)))
    # gable along local Z (ridge runs front-back)
    pitch = 0.6
    over = 0.3
    hd_r = w / 2 + over
    L_r = hd_r / math.cos(pitch)
    rise = hd_r * math.tan(pitch)
    y0 = 0.45 + h
    for s in (-1, 1):
        rm_rf = g_rbox(d + over * 2, 0.16, L_r, r=0.02, seg=1)
        bmesh.ops.rotate(rm_rf, verts=rm_rf.verts, cent=(0, 0, 0), matrix=Euler((s * pitch, 0, 0), 'ZYX').to_matrix())
        b.add(rm_rf, mr, (s * hd_r * 0.5, y0 + rise * 0.5, 0), (0, P2, 0))
        if m_snow is not None:
            rm_sn = g_rbox(d + over * 2 - 0.1, 0.12, L_r - 0.12, r=0.05, seg=2)
            bmesh.ops.rotate(rm_sn, verts=rm_sn.verts, cent=(0, 0, 0), matrix=Euler((s * pitch, 0, 0), 'ZYX').to_matrix())
            b.add(rm_sn, m_snow, (s * hd_r * 0.5, y0 + rise * 0.5 + 0.13 / math.cos(pitch), 0), (0, P2, 0))
    ytop = y0 + rise
    hw = w / 2
    for sz in (-1, 1):
        tri = bmesh.new()
        vs = [tri.verts.new(p) for p in [(-hw, 0, 0), (hw, 0, 0), (0, ytop - y0, 0)]]
        tri.faces.new(vs)
        b.add(tri, mb, (0, y0, sz * (d / 2 + 0.005)), (0, 0 if sz > 0 else math.pi, 0))

    def add_win(loc_w, ww, hh, ry_w=0.0):
        Mw = Matrix.LocRotScale(Vector(loc_w), Euler((0, ry_w, 0), 'ZYX'), Vector((1, 1, 1)))
        def add_sub(bm_, mat_, lp, rr=(0, 0, 0)):
            b.add(bm_, mat_, tuple(Mw @ Vector(lp)), (rr[0], ry_w + rr[1], rr[2]))
        add_sub(g_rbox(ww + 0.16, hh + 0.16, 0.10, r=0.015, seg=1), mt, (0, 0, 0))
        bg.add(g_plane(ww, hh), m_glow, tuple(Mw @ Vector((0, 0, 0.056))), (0, ry_w, 0))
        add_sub(g_box(0.05, hh, 0.04), mt, (0, 0, 0.07))
        add_sub(g_box(ww, 0.05, 0.04), mt, (0, hh * 0.12, 0.07))
        if m_snow is not None:
            add_sub(g_rbox(ww + 0.3, 0.07, 0.22, r=0.02, seg=1), mt, (0, -hh / 2 - 0.1, 0.08))
            add_sub(g_blob(0.12, 10, 6, seed=3, amp=0.2, sx=(ww + 0.25) / 0.24, sy=0.35, sz=0.8), m_snow, (0, -hh / 2 - 0.04, 0.1))

    nwx = max(1, int(w / 1.4))
    for i in range(nwx):
        wx = -w / 2 + (i + 0.5) * (w / nwx)
        for wy in ([1.35, 1.35 + 1.5] if h > 2.6 else [1.35]):
            if i == nwx // 2 and wy < 2 and nwx >= 2:
                continue
            add_win((wx, wy, d / 2 + 0.03), 0.62, 0.82)
    dx = (-w / 2 + (nwx // 2 + 0.5) * (w / nwx)) if nwx >= 2 else w * 0.3
    b.add(g_rbox(0.8, 1.7, 0.08, r=0.02, seg=1), m_dw, (dx, 0.45 + 0.85, d / 2 + 0.04))
    b.add(g_sphere(0.04, 8, 6), m_br, (dx + 0.28, 1.3, d / 2 + 0.1))
    b.add(g_rbox(1.1, 0.18, 0.5, r=0.02, seg=1), mat_concrete('#8a8680', '#64605b'), (dx, 0.09, d / 2 + 0.3))
    b.add(g_rbox(1.2, 0.6, 0.12, r=0.05, seg=2), mt, (dx, 0.45 + 1.95, d / 2 + 0.08))
    for sx in (-1, 1):
        add_win((sx * (w / 2 + 0.03), 1.35, 0.0), 0.62, 0.82, ry_w=sx * P2)
    cx, cz = w * 0.22, -d * 0.15
    b.add(g_rbox(0.42, 1.6, 0.42, r=0.02, seg=1), m_ch, (cx, ytop - 0.2, cz))
    if m_snow is not None:
        b.add(g_blob(0.26, 10, 6, seed=seed, amp=0.15, sx=1.0, sy=0.35, sz=1.0), m_snow, (cx, ytop + 0.62, cz))
    b.build('h_body', g, shadow=True)
    bg.build('h_win', g, shadow=False)
    if smoke:
        ANIM['smoke'].append((g, (cx, ytop + 0.7, cz), seed))
    return g


def _lamp_post(parent, name, x, z, h=3.6, y=0.0):
    g = grp('lp_' + name, (x, y, z), (0, 0, 0), parent)
    mi = mat_painted_metal('#1c2228', rough=0.36, metallic=0.8)
    b = _Batch()
    b.add(g_lathe([(0.0, 0.0), (0.17, 0.0), (0.17, 0.1), (0.11, 0.2), (0.08, 0.5), (0.0, 0.5)], seg=14), mi)
    b.add(g_cyl(0.05, 0.065, h, 10), mi, (0, h / 2, 0))
    b.add(g_cone(0.24, 0.2, 6), mi, (0, h + 0.42, 0))
    b.build('lp_post', g, shadow=True)
    me = mat_emit('#ffd27a', s=6.0)
    obj('gl', g_cyl(0.16, 0.12, 0.34, 6), me, (0, h + 0.17, 0), parent=g, shadow=False, share='lamp_gl')
    obj('sn', g_blob(0.2, 8, 6, seed=2, amp=0.2, sx=1.1, sy=0.4, sz=1.1), mat_stucco('#f4f7fb', '#d6dee9'), (0, h + 0.55, 0), parent=g, shadow=False, share='lamp_sn')
    ld = bpy.data.lights.new('lpl_' + name, 'POINT')
    ld.energy = 0.0
    ld.color = (1.0, 0.78, 0.48)
    ld.shadow_soft_size = 0.2
    ld.use_shadow = False
    lo = bpy.data.objects.new('lpl_' + name, ld)
    S.collection.objects.link(lo)
    lo.parent = g
    lo.location = (0, h + 0.1, 0)
    ANIM['lamps'].append((me, ld))
    return g


def _question_mark(parent, name, loc=(0, 0, 0)):
    g = grp('qm_' + name, loc, (0, 0, 0), parent)
    mg = mat_emit('#ffd43b', s=3.4)
    mrim = mat_chrome('#f0a818', rough=0.18, metallic=0.92)
    make_text_3d('qtxt', '?', mg, size=0.92, extrude=0.075, bevel=0.018, loc=(0, 0.12, 0), parent=g)
    obj('qhalo', g_torus(0.56, 0.024, 28, 8), mrim, (0, 0.14, -0.04), (0, 0, 0), parent=g, shadow=False)
    return g


def _kicksled(parent, loc, ry=0.0):
    """Norwegian spark (kick-sled): chair on long steel runners."""
    g = grp('spark', loc, (0, ry, 0), parent)
    ms = mat_chrome('#b9c2cc', rough=0.25, metallic=0.9)
    mw = mat_wood('#9b3a2a', '#5a1f15', scale=5.0)
    b = _Batch()
    for sx in (-0.22, 0.22):
        b.add(g_tube([(sx, 0.03, 1.1), (sx, 0.03, -0.6), (sx, 0.1, -0.75)], 0.018, seg=6), ms)
        b.add(g_tube([(sx, 0.03, 0.1), (sx, 1.0, 0.25), (sx, 1.05, 0.33)], 0.02, seg=6), ms)
        b.add(g_cyl(0.018, 0.018, 0.45, 6), ms, (sx, 0.24, -0.25))
    b.add(g_rbox(0.5, 0.05, 0.42, r=0.01, seg=1), mw, (0, 0.46, -0.25))
    b.add(g_rbox(0.5, 0.38, 0.04, r=0.01, seg=1), mw, (0, 0.68, -0.05), (-0.18, 0, 0))
    b.add(g_cyl(0.022, 0.022, 0.5, 8), mat_painted_metal('#1d1d1f', rough=0.5), (0, 1.03, 0.3), (0, 0, P2))
    b.build('spark_m', g, shadow=True)
    return g


def _flag_norway(parent, loc):
    g = grp('flagpole', loc, (0, 0, 0), parent)
    obj('pole', g_cyl(0.04, 0.06, 6.0, 10), mat_stucco('#f2f2ee', '#c9c9c4'), (0, 3.0, 0), parent=g)
    obj('kn', g_sphere(0.09, 10, 8), mat_chrome('#e2b64a', rough=0.25), (0, 6.05, 0), parent=g, shadow=False)
    fg = grp('flag', (0.0, 5.45, 0), (0, 0, 0), g)
    mr = mat_fabric('#ba0c2f', '#8f0a24', scale=20.0)
    mw = mat_fabric('#f4f4f2', '#d8d8d4', scale=20.0)
    mb = mat_fabric('#00205b', '#00143a', scale=20.0)
    W, H = 1.6, 1.15
    fb = _Batch()
    fb.add(g_box(W, H, 0.02), mr, (W / 2 + 0.05, 0, 0))
    fb.add(g_box(0.26, H, 0.03), mw, (0.05 + W * 0.36, 0, 0))
    fb.add(g_box(W, 0.26, 0.03), mw, (W / 2 + 0.05, 0, 0))
    fb.add(g_box(0.13, H, 0.04), mb, (0.05 + W * 0.36, 0, 0))
    fb.add(g_box(W, 0.13, 0.04), mb, (W / 2 + 0.05, 0, 0))
    fb.build('flag_cloth', fg, shadow=True)
    ANIM['flag'] = fg
    return g


def _mirror_unit(parent, name, loc, yaw, gm, gm2):
    """Solspeilet heliostat: concrete footing, steel post, yoke, computer-steered mirror panel + glow."""
    g = grp('mir_' + name, loc, (0, 0, 0), parent)
    ms = mat_painted_metal('#4b535c', rough=0.4, metallic=0.85)
    bbase = _Batch()
    bbase.add(g_rbox(0.8, 0.3, 0.8, r=0.03, seg=1), mat_concrete('#9a968f', '#6f6b65'), (0, 0.15, 0))
    bbase.add(g_cyl(0.09, 0.12, 1.15, 12), ms, (0, 0.85, 0))
    bbase.add(g_cyl(0.17, 0.17, 0.25, 12), mat_painted_metal('#d8dde2', rough=0.35, metallic=0.6), (0, 1.45, 0))
    bbase.build('m_base', g, shadow=True)
    head = grp('head', (0, 1.55, 0), (0, yaw, 0), g)
    obj('yk', g_tube([(-0.85, 0.0, 0), (-0.85, 0.15, 0), (0.85, 0.15, 0), (0.85, 0.0, 0)], 0.04, seg=6), ms, (0, -0.05, 0), parent=head, shadow=False)
    tilt = grp('tilt', (0, 0.2, 0), (-0.35, 0, 0), head)
    bt = _Batch()
    bt.add(g_rbox(1.78, 1.22, 0.08, r=0.02, seg=1), ms, (0, 0, -0.03))
    bt.add(g_plane(1.66, 1.1), mat_chrome('#eef4fa', rough=0.04, metallic=1.0), (0, 0, 0.016))
    for sx in (-0.42, 0.0, 0.42):
        bt.add(g_box(0.012, 1.1, 0.01), ms, (sx, 0, 0.024))
    bt.build('m_panel', tilt, shadow=True)
    obj('gw', g_plane(1.7, 1.14), gm, (0, 0, 0.03), parent=tilt, shadow=False)
    obj('hl', g_circle(0.82, 32), gm2, (0, 0, 0.05), parent=tilt, shadow=False)
    ANIM['mirror_heads'].append((head, tilt, yaw))
    return g


# ==============================================================================
# SET 1: VALLEY — Rjukan town square in the gorge (SET_X = 0)
# ==============================================================================
MIR = (-14.5, 12.0, -16.0)
POOL = (0.0, 0.0, -2.3)


def build_valley():
    sx = 0.0
    g = grp('SET_valley', (sx, 0, 0), parent=ROOT)
    SETS['valley'] = g
    SET_X['valley'] = sx
    SET_LOOK['valley'] = {'preset': 'morning_crisp', 'sun_elev': 9.0, 'sun_azim': 180.0, **_WHITE_CARD}

    m_snow = mat_stucco('#f2f5fa', '#cfd9e6', scale=1.6, bump=0.24)
    m_snow_l = mat_stucco('#f4f7fb', '#d6dee9', scale=4.0, bump=0.2, world_space=False)
    m_pave = mat_brick_paver('#8f8b86', '#6e6a66', '#a6a199', mortar='#e9eef4', scale=2.6, rot_deg=0.0)
    m_stone = mat_concrete('#9c968d', '#6f6a63')
    m_glow = mat_emit('#ffc670', s=1.5, practical_kind='window')
    m_mtn = _mat_mountain('main')

    # ---- Ground, plaza, curbs, snow drifts ----
    obj('gnd', g_bevel_box(110, 0.4, 110, r=0.05, seg=1), m_snow, (0, -0.22, -25), parent=g)
    obj('plaza', g_bevel_box(13.0, 0.06, 10.5, r=0.02, seg=1), m_pave, (0, -0.03, -3.6), parent=g)
    for (cx, cz, w, d) in [(0, 1.7, 13.2, 0.3), (0, -8.9, 13.2, 0.3), (-6.6, -3.6, 0.3, 10.8), (6.6, -3.6, 0.3, 10.8)]:
        obj('curb', g_rbox(w, 0.16, d, r=0.03, seg=1), m_stone, (cx, 0.05, cz), parent=g)
    for i in range(14):
        a = i / 14 * 2 * math.pi
        px = math.cos(a) * 7.4
        pz = -3.6 + math.sin(a) * 6.2
        obj('drift', g_blob(0.9 + (i % 3) * 0.3, 12, 8, seed=i + 4, amp=0.25, sx=1.4, sy=0.38, sz=1.0), m_snow_l, (px, 0.05, pz), (0, a, 0), parent=g, smooth=True)
    # shovelled snow banks near the front
    for (px, pz, s) in [(-4.6, 0.9, 1.0), (4.9, 0.6, 1.2), (-2.9, -8.2, 0.8), (3.2, -8.3, 0.9)]:
        obj('bank', g_blob(0.75 * s, 12, 8, seed=int(px * 10), amp=0.28, sx=1.5, sy=0.55, sz=1.0), m_snow_l, (px, 0.1, pz), parent=g, smooth=True)

    # ---- Mountains: back wall, side walls, far peaks ----
    _mountain(g, 'mtn_back', (0, -4, -44), 20, 3, 0.18, 2.2, 1.3, 0.6, u=72, v=32, mat=m_mtn)
    _, LW = _mountain(g, 'mtn_left', (-24, -4, -12), 16, 7, 0.12, 0.7, 1.35, 2.2, u=48, v=36, mat=m_mtn)
    _, RW = _mountain(g, 'mtn_right', (24, -4, -12), 16, 11, 0.12, 0.7, 1.35, 2.2, u=48, v=36, mat=m_mtn)
    _mountain(g, 'mtn_far1', (-34, -8, -78), 22, 5, 0.2, 1.4, 1.5, 0.7, u=40, v=20, mat=m_mtn)
    _mountain(g, 'mtn_far2', (36, -8, -82), 24, 9, 0.2, 1.3, 1.6, 0.7, u=40, v=20, mat=m_mtn)

    # pines growing on the gorge walls (batched into 2 objects instead of ~1,000)
    vp_sh, vp_sn = _Batch(), _Batch()
    k = 0
    for W, side in ((LW, 1), (RW, -1)):
        for i in range(40):
            el = _RJ.uniform(0.05, 0.55)          # elevation of direction
            az = _RJ.uniform(-0.75, 0.55)          # along z
            dirv = (side * math.cos(el) * math.cos(az), math.sin(el) * 1.0, math.cos(el) * math.sin(az))
            p = _blob_point(*W, dirv)
            if p[1] < 0.2 or p[2] > 12 or p[2] < -40:
                continue
            hh = _RJ.uniform(2.4, 4.2)
            _pine_into(vp_sh, vp_sn, (p[0] + side * 0.45, p[1] - 0.35, p[2]), h=hh, seed=k, ry=_RJ.uniform(0, 6))
            k += 1
    # pines on the back wall
    for i in range(22):
        dirv = (_RJ.uniform(-0.8, 0.8), _RJ.uniform(0.18, 0.45), 1.0)
        p = _blob_point((0, -4, -44), 20, 3, 0.18, 2.2, 1.3, 0.6, dirv)
        if p[1] < 0.3:
            continue
        _pine_into(vp_sh, vp_sn, (p[0], p[1] - 0.4, p[2] + 0.2), h=_RJ.uniform(3.0, 4.6), seed=k, ry=_RJ.uniform(0, 6))
        k += 1
    # pines at ground level along the town edges
    for (px, pz, hh) in [(-10.5, 3.0, 3.6), (-11.2, -2.0, 4.2), (-10.8, -7.5, 3.8), (-9.8, -13.0, 4.4), (-6.0, -14.5, 3.4),
                         (10.6, 2.5, 3.8), (11.0, -3.2, 4.4), (10.2, -9.0, 3.6), (8.4, -15.0, 4.0), (5.2, -16.0, 3.2),
                         (-8.6, 6.5, 3.0), (8.9, 6.8, 3.2), (-2.5, -17.5, 3.6), (2.8, -18.0, 3.8)]:
        _pine_into(vp_sh, vp_sn, (px, 0.0, pz), h=hh, seed=k, ry=px)
        k += 1
    vp_sh.build('valley_pines', g, shadow=True)
    vp_sn.build('valley_pine_snow', g, shadow=False)

    # ---- Town hall + clock tower (z = -9.5) ----
    th = grp('townhall', (0, 0, -10.0), parent=g)
    m_hall = mat_stucco('#d8c39a', '#b8a378', scale=3.0)
    m_slate = mat_painted_metal('#30343c', rough=0.62, metallic=0.25)
    obj('base', g_rbox(9.4, 0.7, 3.4, r=0.03, seg=1), m_stone, (0, 0.35, 0), parent=th)
    obj('body', g_rbox(9.0, 5.4, 3.0, r=0.04, seg=1), m_hall, (0, 3.4, 0), parent=th)
    obj('belt', g_rbox(9.2, 0.18, 3.2, r=0.02, seg=1), m_stone, (0, 3.15, 0), parent=th)
    obj('corn', g_rbox(9.5, 0.26, 3.5, r=0.03, seg=1), m_stone, (0, 6.1, 0), parent=th)
    _gable(th, 9.0, 3.0, 6.2, 0.55, m_slate, m_snow_l, over=0.25)
    for wx in (-3.4, -1.9, 1.9, 3.4):
        for wy in (1.9, 4.4):
            _window(th, (wx, wy, 1.53), 0.78, 1.25, m_stone, m_glow, m_snow=m_snow_l)
    obj('door', g_rbox(1.6, 2.4, 0.12, r=0.03, seg=1), mat_wood('#4a2a18', '#2a170c', scale=4.0), (0, 1.9, 1.52), parent=th)
    obj('dseam', g_box(0.05, 2.35, 0.04), mat_wood('#2a170c', '#180d06', scale=5.0), (0, 1.9, 1.59), parent=th, shadow=False)
    for hx in (-0.14, 0.14):
        obj('dhl', g_cyl(0.025, 0.025, 0.22, 8), mat_chrome('#e2b64a', rough=0.25), (hx, 1.8, 1.60), parent=th, shadow=False)
    obj('darch', g_torus(0.82, 0.12, 20, 8, math.pi), m_stone, (0, 3.1, 1.55), parent=th)
    obj('steps', g_rbox(3.2, 0.3, 1.2, r=0.02, seg=1), m_stone, (0, 0.15, 2.2), parent=th)
    tw = grp('tower', (0, 0, 0.3), parent=th)
    obj('tb', g_rbox(2.2, 5.2, 1.8, r=0.03, seg=1), m_hall, (0, 8.6, 0), parent=tw)
    obj('tc', g_rbox(2.5, 0.25, 2.1, r=0.02, seg=1), m_stone, (0, 11.25, 0), parent=tw)
    obj('tsp', g_cone(1.55, 3.6, 4), m_slate, (0, 13.2, 0), (0, math.pi / 4, 0), parent=tw)
    obj('tss', g_cone(1.2, 1.4, 4), m_snow_l, (0, 12.0, 0), (0, math.pi / 4, 0), parent=tw, shadow=False)
    obj('tball', g_sphere(0.18, 12, 8), mat_chrome('#e2b64a', rough=0.22), (0, 15.1, 0), parent=tw, shadow=False)
    obj('clk_r', g_torus(0.8, 0.07, 32, 8), mat_chrome('#d9ab45', rough=0.25), (0, 9.3, 0.93), parent=tw, shadow=False)
    obj('clk', g_circle(0.78, 40), _mat_screen('clock_noon', emit_s=0.65), (0, 9.3, 0.915), parent=tw, shadow=False)
    for sx2 in (-1, 1):
        obj('louv', g_rbox(0.12, 1.0, 0.6, r=0.01, seg=1), m_slate, (sx2 * 1.12, 10.4, 0), parent=tw)
    # banners flanking upper central facade cleanly clear of all windows
    for bx in (-1.12, 1.12):
        obj('ban', g_rbox(0.42, 1.55, 0.04, r=0.01, seg=1), mat_fabric('#ba0c2f', '#8f0a24'), (bx, 4.65, 1.56), parent=th, shadow=False)

    # ---- Painted wooden houses lining the square ----
    cols = ['#b8322a', '#d9a22e', '#3f6e9e', '#4f7f4a', '#e3dccb', '#8c3a5a', '#c7642e', '#2f5d6b']
    hi = 0
    for side in (-1, 1):
        for j, hz in enumerate([2.6, -1.4, -5.4]):
            hw, hd = 3.4, 3.6
            hh = 2.9 + ((j + side) % 2) * 1.4
            _house(g, f'{side}_{j}', (side * 8.6, 0, hz), -side * P2, hw, hd, hh, cols[hi % len(cols)], m_glow=m_glow, m_snow=m_snow_l, seed=hi)
            hi += 1
    # back-row houses climbing the slope behind the town hall
    for (px, pz, ry, hh, w) in [(-7.6, -12.5, 0.2, 3.2, 3.6), (7.4, -12.8, -0.25, 3.6, 3.4), (-11.4, -16.0, 0.4, 2.8, 3.2),
                                (11.0, -16.5, -0.4, 3.0, 3.2), (-4.6, -17.0, 0.1, 3.4, 3.4), (4.4, -17.6, -0.1, 2.9, 3.2)]:
        _house(g, f'bk{hi}', (px, 0, pz), ry, w, 3.2, hh, cols[hi % len(cols)], m_glow=m_glow, m_snow=m_snow_l, seed=hi, smoke=(hi % 2 == 0))
        hi += 1
    # Norsk Hydro factory with tall chimney (back right)
    fc = grp('factory', (13.5, 0, -24.0), (0, -0.35, 0), g)
    m_brick = mat_brick_wall('#7d3a2a', '#5c281c', mortar='#d4ccc0')
    obj('fb', g_rbox(8.0, 6.5, 5.0, r=0.04, seg=1), m_brick, (0, 3.25, 0), parent=fc)
    _gable(fc, 8.0, 5.0, 6.5, 0.4, m_slate, m_snow_l)
    for wx in (-2.8, -0.95, 0.95, 2.8):
        _window(fc, (wx, 3.4, 2.53), 1.0, 2.6, m_stone, m_glow)
    obj('fch', g_cyl(0.45, 0.65, 13.0, 16), m_brick, (2.8, 6.5, -1.2), parent=fc)
    ANIM['smoke'].append((fc, (2.8, 13.2, -1.2), 99))

    # ---- Sam Eyde style bronze statue ----
    stt = grp('statue', (3.6, 0, -5.4), (0, -0.4, 0), g)
    m_br = mat_chrome('#6b5a3a', rough=0.42, metallic=0.85)
    obj('ped', g_rbox(1.1, 1.5, 1.1, r=0.04, seg=2), m_stone, (0, 0.75, 0), parent=stt)
    obj('pedc', g_rbox(1.3, 0.16, 1.3, r=0.03, seg=1), m_stone, (0, 1.55, 0), parent=stt)
    obj('body', g_lathe([(0.0, 0.0), (0.32, 0.0), (0.3, 0.6), (0.24, 1.2), (0.27, 1.45), (0.0, 1.55)], seg=16), m_br, (0, 1.63, 0), parent=stt, smooth=True)
    obj('head', g_sphere(0.17, 14, 10), m_br, (0, 3.33, 0), parent=stt, smooth=True)
    obj('hat', g_cyl(0.14, 0.16, 0.2, 14), m_br, (0, 3.52, 0), parent=stt)
    obj('arm', g_tube([(0.22, 2.9, 0), (0.45, 3.1, 0.15), (0.62, 3.3, 0.2)], 0.06, seg=8), m_br, parent=stt)
    obj('sn1', g_blob(0.17, 10, 6, seed=5, amp=0.2, sx=1.1, sy=0.45, sz=1.1), m_snow_l, (0, 3.64, 0), parent=stt, shadow=False)
    obj('sn2', g_blob(0.6, 10, 6, seed=6, amp=0.2, sx=1.1, sy=0.18, sz=1.1), m_snow_l, (0, 1.64, 0), parent=stt, shadow=False)

    # ---- RJUKAN TORG sign, flag, benches, kicksleds, lamps, firewood ----
    sg = grp('torg_sign', (-3.9, 0, -4.8), (0, 0.35, 0), g)
    mpost = mat_wood('#3a2618', '#1e120a', scale=5.0)
    for px in (-1.0, 1.0):
        obj('p', g_cyl(0.06, 0.07, 2.6, 10), mpost, (px, 1.3, 0), parent=sg)
    _framed_board(sg, 'rjukan', 'sign_rjukan', 2.2, 0.64, (0, 2.3, 0.08), emit_s=0.45)
    obj('sgs', g_blob(0.3, 10, 6, seed=8, amp=0.2, sx=4.0, sy=0.3, sz=0.4), m_snow_l, (0, 2.7, 0.08), parent=sg, shadow=False)
    _flag_norway(g, (-5.7, 0, -7.6))
    make_bench(g, -5.2, -2.6, y=0.0, ry=P2)
    make_bench(g, 5.3, -2.2, y=0.0, ry=-P2)
    _kicksled(g, (-2.9, 0, 0.4), ry=0.5)
    _kicksled(g, (4.3, 0, -0.6), ry=-0.9)
    for (lx, lz) in [(-3.0, -0.8), (3.2, -1.0), (-2.7, -6.6), (2.9, -6.8), (5.6, 2.4), (-5.4, 2.2)]:
        _lamp_post(g, f'{lx}_{lz}', lx, lz)
    wp = grp('woodpile', (-6.2, 0, 0.6), (0, 0.4, 0), g)
    mlog = mat_wood('#8a5a34', '#5a3a1e', scale=6.0)
    for r_ in range(3):
        for c_ in range(5 - r_):
            obj('lg', g_cyl(0.11, 0.11, 0.9, 10), mlog, (-0.46 + c_ * 0.23 + r_ * 0.115, 0.11 + r_ * 0.2, 0), (P2, 0, 0), parent=wp, share='logm')
    obj('ws', g_blob(0.6, 10, 6, seed=12, amp=0.2, sx=1.0, sy=0.25, sz=0.8), m_snow_l, (0, 0.72, 0), parent=wp, shadow=False)
    # parked old Volvo-ish car under snow (rounded body)
    car = grp('oldcar', (6.0, 0, 5.2), (0, 0.25, 0), g)
    obj('cb', g_rbox(3.6, 0.8, 1.6, r=0.25, seg=3), mat_car_paint('#7a1f1c', rough=0.2), (0, 0.65, 0), parent=car, smooth=True)
    obj('ct', g_rbox(2.0, 0.6, 1.4, r=0.22, seg=3, top_x=0.82), mat_car_paint('#7a1f1c', rough=0.2), (-0.2, 1.3, 0), parent=car, smooth=True)
    obj('cs', g_blob(1.0, 12, 8, seed=14, amp=0.18, sx=1.0, sy=0.25, sz=0.75), m_snow_l, (-0.2, 1.62, 0), parent=car, shadow=False)
    for wx_ in (-1.15, 1.15):
        for wz_ in (-0.8, 0.8):
            obj('wh', g_cyl(0.3, 0.3, 0.2, 14), mat_rubber_tire(), (wx_, 0.3, wz_), (P2, 0, 0), parent=car)

    # ---- Mirror ledge on the left gorge wall (Solspeilet) ----
    ld = grp('mirror_ledge', (0, 0, 0), parent=g)
    m_rock = _mat_mountain('ledge', thr=0.55)
    m_strut = mat_painted_metal('#3b424a', rough=0.45, metallic=0.8)
    obj('slab', g_rbox(5.0, 0.4, 4.0, r=0.12, seg=2), m_rock, (-13.6, 11.0, -15.4), parent=ld)
    obj('sup', g_blob(5.0, 24, 16, seed=17, amp=0.16, sx=0.95, sy=1.42, sz=0.95), m_rock, (-14.7, 5.2, -15.4), parent=ld, smooth=True)
    for bz in (-16.8, -14.0):
        obj('strut', g_box(0.24, 5.6, 0.24), m_strut, (-14.2, 9.2, bz), (0, 0, -0.58), parent=ld)
    obj('lsnow', g_blob(1.6, 14, 8, seed=19, amp=0.2, sx=1.4, sy=0.12, sz=1.1), m_snow_l, (-14.4, 11.22, -16.4), parent=ld, shadow=False)
    mrail = mat_painted_metal('#e0b13a', rough=0.4, metallic=0.6)
    for rz in (-17.2, -15.4, -13.6):
        obj('rp', g_cyl(0.03, 0.03, 1.0, 6), mrail, (-11.3, 11.7, rz), parent=ld, shadow=False)
    obj('rr', g_cyl(0.025, 0.025, 3.7, 6), mrail, (-11.3, 12.15, -15.4), (P2, 0, 0), parent=ld, shadow=False)
    # control cabinet with solar panel
    obj('cab', g_rbox(0.6, 1.0, 0.45, r=0.03, seg=1), mat_painted_metal('#cfd5db', rough=0.35, metallic=0.5), (-15.6, 11.7, -14.2), parent=ld)
    obj('cabl', g_box(0.12, 0.06, 0.02), mat_emit('#5cff7a', s=4.0), (-15.45, 11.95, -13.97), parent=ld, shadow=False)
    obj('solp', g_rbox(0.9, 0.04, 0.6, r=0.01, seg=1), mat_glass_reflective('#14213a'), (-15.6, 12.35, -14.2), (0.5, 0, 0), parent=ld)
    _framed_board(ld, 'mirror', 'sign_mirror', 1.5, 0.44, (-12.0, 11.65, -13.55), rot=(0, 0.7, 0), emit_s=0.45)
    yaw0 = math.atan2(POOL[0] - MIR[0], POOL[2] - MIR[2])
    gm_sh = mat_fade('#fff4cc', emit=True, emit_s=1.2)
    gm2_sh = mat_fade('#ffe7a8', emit=True, emit_s=1.2)
    ANIM['mirror_glow'].append((gm_sh, gm2_sh))
    for i, (mx, mz) in enumerate([(-15.3, -16.4), (-14.0, -16.8), (-12.7, -16.5)]):
        _mirror_unit(ld, str(i), (mx, 11.2, mz), yaw0, gm_sh, gm2_sh)

    # ---- Sun beams from the 3 mirrors into the square + golden pool ----
    for i, (mx, mz) in enumerate([(-15.3, -16.4), (-14.0, -16.8), (-12.7, -16.5)]):
        src = Vector((mx, 12.95, mz))
        dst = Vector((POOL[0] + (i - 1) * 0.5, 0.0, POOL[2] + (i - 1) * 0.2))
        d = dst - src
        L = d.length
        bg = grp(f'beam{i}', tuple(src), (0, 0, 0), g)
        bg.rotation_mode = 'QUATERNION'
        bg.rotation_quaternion = _quat_to(d)
        mcore = mat_fade('#ffebb0', emit=True, emit_s=1.8)
        mhalo = mat_fade('#ffd27a', emit=True, emit_s=1.0)
        obj('bc', g_cyl(0.22, 0.68, L, 20, caps=False), mcore, (0, -L / 2, 0), parent=bg, shadow=False)
        obj('bh', g_cyl(0.40, 1.15, L, 20, caps=False), mhalo, (0, -L / 2, 0), parent=bg, shadow=False)
        ANIM['beams'].append((bg, mcore, mhalo))
    mpool = mat_fade('#ffd780', emit=True, emit_s=2.0)
    obj('pool', g_circle(2.6, 48), mpool, (POOL[0], 0.015, POOL[2]), (-P2, 0, 0), parent=g, shadow=False)
    ANIM['pool_mat'] = mpool
    sd = bpy.data.lights.new('pool_spot', 'SPOT')
    sd.energy = 0.0
    sd.color = (1.0, 0.86, 0.6)
    sd.spot_size = math.radians(15.0)
    sd.spot_blend = 0.35
    sd.shadow_soft_size = 0.6
    sd.use_shadow = True
    so = bpy.data.objects.new('pool_spot', sd)
    S.collection.objects.link(so)
    so.parent = g
    src = Vector((MIR[0], MIR[1], MIR[2]))
    dvec = Vector(POOL) - src
    so.location = tuple(src + dvec.normalized() * 2.2)
    so.rotation_mode = 'QUATERNION'
    so.rotation_quaternion = dvec.normalized().to_track_quat('-Z', 'Y')
    ANIM['pool_spot'] = sd
    # rising golden sparkles inside the pool
    mspk = mat_emit('#ffe38a', s=6.0)
    for i in range(18):
        ANIM['sparks'].append(obj(f'spk{i}', g_octa(0.035), mspk, POOL, parent=g, shadow=False, share='spk_oct'))

    # ---- Big sinking sun (prop) ----
    sun = grp('sunprop', (0, -40, 0), parent=g)
    obj('core', g_sphere(3.2, 24, 16), mat_emit('#fff1c4', s=9.0), parent=sun, smooth=True, shadow=False)
    hm = mat_fade('#ffd98a', emit=True, emit_s=2.5)
    set_alpha(hm, 0.35)
    obj('halo', g_circle(6.5, 48), hm, (0, 0, 0.5), parent=sun, shadow=False)
    PROP['v_sun'] = sun

    # ---- "100 TAON" 3D text + golden "?" ----
    hund = grp('hundred', (0, -40, 0), parent=g)
    make_text_3d('h100', '100\nTAON', mat_emit('#ffbe2e', s=1.45), size=0.72, extrude=0.14, bevel=0.02, loc=(0, 1.58, 0), parent=hund)
    PROP['v_hundred'] = hund
    PROP['v_qmark'] = _question_mark(g, 'teka', (0, -40, 0))

    # ---- Snowfall (56 clusters = 224 flakes!), clouds ----
    mfl = mat_emit('#ffffff', s=0.9)
    def _flake_cluster():
        cb = _Batch()
        for dx, dy, dz in ((0.0, 0.0, 0.0), (0.65, 0.35, -0.45), (-0.55, -0.30, 0.50), (0.25, -0.48, 0.65)):
            cb.add(g_octa(0.03), mfl, (dx, dy, dz))
        return cb.bm
    for i in range(44):
        bx = _RJ.uniform(-7.2, 7.2)
        bz = _RJ.uniform(-9.8, 5.8)
        ph = _RJ.uniform(0, 9.0)
        o = obj(f'fl{i}', _flake_cluster(), mfl, (bx, 4, bz), parent=g, shadow=False, share='flake_cl')
        ANIM['snow'].append((o, bx, bz, ph, _RJ.uniform(0.6, 1.2)))
    for i in range(12):
        bx = _RJ.uniform(-15.5, -9.5)
        bz = _RJ.uniform(-16.5, -9.5)
        ph = _RJ.uniform(0, 9.0)
        o = obj(f'flh{i}', _flake_cluster(), mfl, (bx, 12, bz), parent=g, shadow=False, share='flake_cl')
        ANIM['snow'].append((o, bx, bz, ph + 100.0, _RJ.uniform(0.6, 1.2)))
    for i, (cx, cy, cz, cs) in enumerate([(-14, 27, -40, 3.0), (6, 30, -52, 3.6), (18, 26, -36, 2.6), (-4, 24, -30, 2.2), (-22, 22, -20, 2.0)]):
        cl = make_cloud(g, (cx, cy, cz), scale=cs, seed=30 + i)
        ANIM['clouds'].append((cl, cx, cy, cz, 0.02 + i * 0.006))
    mpuff = mat_cloud('#e8ecf2', '#a9b4c4', emit_s=0.1)
    for (pg, base, seed) in ANIM['smoke']:
        pl = []
        for k2 in range(5):
            pl.append(obj('sm', g_blob(0.28, 10, 7, seed=seed * 7 + k2, amp=0.25), mpuff, base, parent=pg, smooth=True, shadow=False))
        ANIM.setdefault('smoke_puffs', []).append((pl, base, seed))


# ==============================================================================
# SET 2: CABLECAR — Krossobanen 1928 gondola (SET_X = 100)
# ==============================================================================
C_SLOPE = 0.32


def build_cablecar():
    sx = 100.0
    g = grp('SET_cablecar', (sx, 0, 0), parent=ROOT)
    SETS['cablecar'] = g
    SET_X['cablecar'] = sx
    SET_LOOK['cablecar'] = {'preset': 'morning_crisp', 'sun_elev': 6.0, 'sun_azim': 200.0, **_WHITE_CARD}

    m_red = mat_car_paint('#c4302a', rough=0.22, metallic=0.15, coat=0.8)
    m_cream = mat_stucco('#efe6d2', '#cfc4ab', scale=5.0)
    m_steel = mat_painted_metal('#2b3036', rough=0.38, metallic=0.85)
    m_glass = mat_glass_reflective('#2d4560', alpha_base=0.18, alpha_edge=0.6, reflect_strength=0.22)
    m_floor = mat_wood('#6b4a2e', '#3c2716', scale=5.0)
    m_snow_l = mat_stucco('#f4f7fb', '#d6dee9', scale=4.0, bump=0.2, world_space=False)

    # ---- Gondola (floor top y=0; z -1.85..0.35) ----
    gd = grp('gondola', (0, 0, 0), parent=g)
    ANIM['c_gond'] = gd
    obj('floor', g_rbox(3.3, 0.16, 2.3, r=0.04, seg=1), m_floor, (0, -0.08, -0.75), parent=gd)
    obj('under', g_rbox(3.4, 0.35, 2.4, r=0.12, seg=2, top_x=1.0), m_red, (0, -0.33, -0.75), parent=gd, smooth=True)
    obj('bwall', g_rbox(3.3, 1.0, 0.08, r=0.02, seg=1), m_red, (0, 0.5, -1.86), parent=gd)
    obj('bglass', g_plane(3.1, 1.5), m_glass, (0, 1.8, -1.86), parent=gd, shadow=False)
    for s in (-1, 1):
        obj('swall', g_rbox(0.08, 1.0, 2.3, r=0.02, seg=1), m_red, (s * 1.66, 0.5, -0.75), parent=gd)
        obj('sglass', g_plane(2.1, 1.5), m_glass, (s * 1.66, 1.8, -0.75), (0, -s * P2, 0), parent=gd, shadow=False)
        obj('sbar', g_rbox(0.1, 0.09, 2.3, r=0.02, seg=1), m_cream, (s * 1.66, 1.03, -0.75), parent=gd)
    obj('bbar', g_rbox(3.3, 0.09, 0.1, r=0.02, seg=1), m_cream, (0, 1.03, -1.86), parent=gd)
    obj('fpanel', g_rbox(3.3, 0.42, 0.06, r=0.02, seg=1), m_red, (0, 0.21, 0.36), parent=gd)
    obj('frail', g_cyl(0.03, 0.03, 3.2, 8), m_cream, (0, 0.95, 0.36), (0, 0, P2), parent=gd, shadow=False)
    for (px, pz) in [(-1.64, 0.36), (1.64, 0.36), (-1.64, -1.86), (1.64, -1.86)]:
        obj('post', g_rbox(0.12, 2.75, 0.12, r=0.02, seg=1), m_cream, (px, 1.375, pz), parent=gd)
    obj('roof', g_rbox(3.6, 0.16, 2.6, r=0.04, seg=1), m_cream, (0, 2.8, -0.75), parent=gd)
    obj('roofc', g_rbox(3.4, 0.32, 2.4, r=0.15, seg=2, top_x=0.86, top_z=0.8), m_red, (0, 3.02, -0.75), parent=gd, smooth=True)
    obj('rsnow', g_blob(1.3, 14, 8, seed=41, amp=0.18, sx=1.25, sy=0.14, sz=0.85), m_snow_l, (0, 3.2, -0.75), parent=gd, shadow=False)
    _framed_board(gd, 'cable', 'sign_cable', 2.3, 0.42, (0, 2.48, 0.42), emit_s=0.5)
    # bench + grab pole + lantern inside
    obj('bench', g_rbox(2.9, 0.08, 0.38, r=0.02, seg=1), m_floor, (0, 0.46, -1.62), parent=gd)
    obj('pole', g_cyl(0.025, 0.025, 2.75, 8), mat_chrome('#c9ced4', rough=0.2), (1.25, 1.375, -0.2), parent=gd, shadow=False)
    lan = grp('lantern', (-1.1, 2.72, -1.2), parent=gd)
    obj('ch', g_cyl(0.01, 0.01, 0.3, 6), m_steel, (0, -0.15, 0), parent=lan, shadow=False)
    obj('gl', g_cyl(0.09, 0.07, 0.2, 6), mat_emit('#ffcf70', s=6.0, practical_kind='lamp'), (0, -0.4, 0), parent=lan, shadow=False)
    obj('cp', g_cone(0.13, 0.1, 6), m_steel, (0, -0.27, 0), parent=lan)
    lamp(lan, 0, -0.45, 0.1, energy=35, col=(1.0, 0.8, 0.5))
    ANIM['c_lantern'] = lan
    # skis rack on the side
    for k in range(3):
        obj('ski', g_rbox(0.08, 1.7, 0.03, r=0.015, seg=1), mat_car_paint(['#f2c230', '#2f6fb8', '#e04b36'][k], rough=0.3), (1.52, 0.95, -1.5 + k * 0.12), (0.06, 0, -0.1), parent=gd)
    # hanger + carriage on the cable
    obj('hang', g_tube([(0, 3.15, -0.75), (0, 3.7, -0.75), (0.15, 4.3, -0.75)], 0.07, seg=8), m_steel, parent=gd)
    car = grp('carriage', (0.15, 4.55, -0.75), (0, 0, C_SLOPE), gd)
    obj('cb', g_rbox(1.6, 0.3, 0.5, r=0.05, seg=2), m_steel, (0, 0, 0), parent=car)
    for wx in (-0.55, 0.55):
        obj('wh', g_cyl(0.16, 0.16, 0.12, 16), mat_chrome('#9aa3ad', rough=0.3), (wx, 0.2, 0.15), (P2, 0, 0), parent=car)
        obj('wh2', g_cyl(0.16, 0.16, 0.12, 16), mat_chrome('#9aa3ad', rough=0.3), (wx, 0.2, -0.15), (P2, 0, 0), parent=car)
    # cables along the slope
    mcab = mat_painted_metal('#1a1c1f', rough=0.45, metallic=0.9)
    for cz, cy in ((-0.6, 4.78), (-0.9, 4.78), (-0.75, 5.35)):
        obj('cable', g_cyl(0.025, 0.025, 160.0, 6), mcab, (0.15, cy, cz), (0, 0, -(P2 - C_SLOPE)), parent=g, shadow=False)

    # ---- Treadmill world (moves down-slope while the gondola stays put; batched!) ----
    W = grp('c_world', (0, 0, 0), parent=g)
    ANIM['c_world'] = W
    tanA = math.tan(C_SLOPE)
    m_tsnow = mat_stucco('#eef2f8', '#cdd6e2', scale=1.2, bump=0.25, world_space=False)
    obj('slope', g_box(280.0, 1.0, 46.0), m_tsnow, (0, -10.0, -10.0), (0, 0, C_SLOPE), parent=W)
    m_rk = _mat_mountain('crag', thr=0.6)
    m_sad = mat_chrome('#9aa3ad', rough=0.3)
    w_sh, w_nosh = _Batch(), _Batch()
    P = 20.0
    for per in range(-6, 7):
        base = per * P
        rr = random.Random(77)
        for i in range(9):
            u = base + rr.uniform(0, P)
            zz = rr.choice([rr.uniform(-15.0, -3.5), rr.uniform(4.0, 9.0)])
            xx = u * math.cos(C_SLOPE)
            yy = -9.5 + xx * tanA
            _pine_into(w_sh, w_nosh, (xx, yy, zz), h=rr.uniform(3.6, 5.6), seed=i + per * 9, ry=rr.uniform(0, 6))
        xx = (base + 6.0) * math.cos(C_SLOPE)
        w_sh.add(g_blob(2.2, 14, 8, seed=per + 50, amp=0.3, sx=1.4, sy=0.8, sz=1.0), m_rk, (xx, -9.6 + xx * tanA, -8.5), smooth=True)
        if per % 2 == 0:
            xp = (base + 14.0) * math.cos(C_SLOPE)
            yb = -9.5 + xp * tanA
            hgt = 4.6 + xp * tanA - yb + 0.6
            for lx in (-0.6, 0.6):
                for lz in (-0.6, 0.6):
                    w_sh.add(g_tube([(lx * 1.8, 0, lz * 1.8), (lx * 0.6, hgt, lz * 0.6)], 0.08, seg=6), m_steel, (xp, yb, -4.2))
            for k in range(1, 6):
                yk = hgt * k / 6.0
                wk = 1.8 - 1.2 * (k / 6.0)
                w_nosh.add(g_box(wk * 1.2, 0.08, 0.08), m_steel, (xp, yb + yk, -4.2 + 0.6 * wk))
                w_nosh.add(g_box(0.08, 0.08, wk * 1.2), m_steel, (xp + 0.6 * wk, yb + yk, -4.2))
            w_sh.add(g_box(0.12, 0.12, 3.6), m_steel, (xp, yb + hgt, -4.2 + 1.6))
            w_nosh.add(g_cyl(0.2, 0.2, 0.3, 12), m_sad, (xp, yb + hgt + 0.1, -4.2 + 3.4), (P2, 0, 0))
    w_sh.build('W_terrain_sh', W, shadow=True)
    w_nosh.build('W_terrain_nosh', W, shadow=False)

    # ---- Far valley below + opposite mountain wall + sea of clouds ----
    m_mtn = _mat_mountain('cable_far', thr=0.38)
    obj('vfloor', g_plane(600, 400), mat_stucco('#e4ebf3', '#b9c6d6', scale=0.3, bump=0.1), (0, -70, -150), (-P2, 0, 0), parent=g, shadow=False)
    obj('opp', g_blob(55, 56, 28, seed=23, amp=0.16, sx=2.6, sy=1.35, sz=0.5), m_mtn, (0, -62, -150), parent=g, smooth=True, shadow=False)
    obj('opp2', g_blob(40, 40, 20, seed=27, amp=0.2, sx=1.6, sy=1.7, sz=0.5), m_mtn, (-120, -60, -170), parent=g, smooth=True, shadow=False)
    m_glow = mat_emit('#ffc670', s=1.8, practical_kind='window')
    rr = random.Random(5)
    btown = _Batch()
    for i in range(40):
        hx = rr.uniform(-60, 40)
        hz = rr.uniform(-115, -80)
        btown.add(g_box(1.6, 1.4, 1.6), mat_stucco(rr.choice(['#b8322a', '#d9a22e', '#3f6e9e', '#e3dccb'])), (hx, -69.3, hz))
        if i % 3 == 0:
            btown.add(g_box(0.4, 0.4, 0.05), m_glow, (hx, -69.2, hz + 0.82))
    btown.build('c_far_town', g, shadow=False)
    for i, (cx, cy, cz, cs) in enumerate([(-30, -22, -40, 5.0), (10, -26, -55, 6.0), (40, -20, -38, 4.5), (-60, -24, -70, 6.5), (25, -18, -28, 3.8)]):
        cl = make_cloud(g, (cx, cy, cz), scale=cs, seed=60 + i)
        ANIM['c_clouds'].append((cl, cx, cy, cz, 0.05 + i * 0.01))
    for i, (cx, cy, cz, cs) in enumerate([(-20, 30, -90, 6.0), (30, 36, -110, 7.0)]):
        cl = make_cloud(g, (cx, cy, cz), scale=cs, seed=70 + i)
        ANIM['c_clouds'].append((cl, cx, cy, cz, 0.02))

    # ---- The sun bursting over the ridge ----
    sun = grp('c_sunprop', (-10, -10, -200), parent=g)
    msc = mat_emit('#fff4cf', s=12.0, unique=True)
    obj('core', g_sphere(7.0, 24, 16), msc, parent=sun, smooth=True, shadow=False)
    mh = mat_fade('#ffd98a', emit=True, emit_s=3.0)
    obj('halo', g_circle(16.0, 48), mh, (0, 0, 1.0), parent=sun, shadow=False)
    ANIM['c_sun'] = sun
    ANIM['c_sun_mats'] = [msc, mh]
    mr_ray = mat_fade('#ffe7a6', emit=True, emit_s=2.0)
    for i in range(7):
        a = i / 7 * 2 * math.pi
        rg = grp(f'ray{i}', (0, 0, 2.0), (0, 0, a), sun)
        obj('r', g_plane(4.0, 60.0), mr_ray, (0, 34.0, 0), parent=rg, shadow=False, share='c_ray')
        ANIM['c_rays'].append((rg, mr_ray, a))


# ==============================================================================
# SET 3: KAFE — cosy log-cabin cafe at night (SET_X = 200)
# ==============================================================================
def build_kafe():
    sx = 200.0
    g = grp('SET_kafe', (sx, 0, 0), parent=ROOT)
    SETS['kafe'] = g
    SET_X['kafe'] = sx
    SET_LOOK['kafe'] = {'preset': 'moody_interior', **_WHITE_CARD}

    m_log = mat_wood('#9a6a3e', '#6a4424', scale=1.6, rough_min=0.55, rough_max=0.78, axis='X')
    m_logz = mat_wood('#946338', '#633f20', scale=1.6, rough_min=0.55, rough_max=0.78, axis='Z')
    m_floor = mat_wood('#6e4a2c', '#452c18', scale=2.4, axis='X')
    m_dark = mat_wood('#3e2717', '#22140a', scale=4.0)
    m_stone = mat_concrete('#8d8780', '#5f5a54', scale=2.0)
    m_red = mat_fabric('#9e2824', '#6e1a17')
    m_snow_l = mat_stucco('#f4f7fb', '#d6dee9', scale=4.0, bump=0.2, world_space=False)
    W, D, H = 9.0, 7.0, 3.4

    obj('floor', g_rbox(W + 0.4, 0.1, D + 0.4, r=0.02, seg=1), m_floor, (0, -0.05, 0), parent=g)
    for k in range(int(W / 0.3)):
        obj('fseam', g_box(0.012, 0.012, D), m_dark, (-W / 2 + k * 0.3, 0.004, 0), parent=g, shadow=False)
    obj('NOCEIL', g_plane(W, D), mat_stucco('#3a2a1e', '#22180f'), (0, H, 0), (P2, 0, 0), parent=g)
    # log walls: back (along X), sides (along Z) — tall enough that upward camera shots never see black sky above
    nlog = int((H + 2.2) / 0.25)
    for k in range(nlog):
        y = 0.125 + k * 0.25
        obj('lb', g_cyl(0.13, 0.13, W + 0.5, 12), m_log, (0, y, -D / 2 - 0.05), (0, 0, P2), parent=g, share='klog_b')
        for s in (-1, 1):
            obj('ls', g_cyl(0.13, 0.13, D + 0.5, 12), m_logz, (s * (W / 2 + 0.05), y, 0), (P2, 0, 0), parent=g, share='klog_s')
    # back window (dark snowy night) behind Martin
    wg = grp('kwin', (0, 1.75, -D / 2 + 0.12), parent=g)
    obj('fr', g_rbox(2.0, 1.45, 0.14, r=0.03, seg=1), m_dark, parent=wg)
    obj('night', g_plane(1.8, 1.25), mat_emit('#1f3358', s=0.55), (0, 0, 0.075), parent=wg, shadow=False)
    for i in range(14):
        obj('wf', g_octa(0.018), mat_emit('#dfe8ff', s=1.5), (_RJ.uniform(-0.8, 0.8), _RJ.uniform(-0.55, 0.55), 0.085), parent=wg, shadow=False, share='kflake')
    obj('mv', g_box(0.05, 1.25, 0.05), m_dark, (0, 0, 0.1), parent=wg, shadow=False)
    obj('mh', g_box(1.8, 0.05, 0.05), m_dark, (0, 0.1, 0.1), parent=wg, shadow=False)
    obj('sill', g_rbox(2.2, 0.08, 0.3, r=0.02, seg=1), m_dark, (0, -0.75, 0.12), parent=wg)
    obj('ssn', g_blob(0.15, 10, 6, seed=3, amp=0.2, sx=5.8, sy=0.35, sz=0.5), m_snow_l, (0, -0.6, 0.08), parent=wg, shadow=False)
    for s in (-1, 1):
        obj('cur', g_rbox(0.4, 1.7, 0.06, r=0.03, seg=2), m_red, (s * 1.2, 0.05, 0.16), parent=wg)
    _framed_board(g, 'kafe', 'sign_kafe', 2.0, 0.58, (0, 2.95, -D / 2 + 0.16), emit_s=0.6)
    _framed_board(g, 'bp_wall', 'blueprint', 1.3, 0.92, (-2.5, 1.85, -D / 2 + 0.16), rot=(0, 0, 0.03), emit_s=0.35)
    # fireplace (right back)
    fp = grp('fireplace', (3.1, 0, -D / 2 + 0.35), parent=g)
    obj('fb', g_rbox(1.8, 1.3, 0.7, r=0.04, seg=2), m_stone, (0, 0.65, 0), parent=fp)
    obj('fo', g_rbox(1.0, 0.75, 0.2, r=0.02, seg=1), mat_painted_metal('#120c08', rough=0.9, metallic=0.0), (0, 0.55, 0.28), parent=fp)
    obj('mant', g_rbox(2.1, 0.12, 0.5, r=0.02, seg=1), m_dark, (0, 1.36, 0.08), parent=fp)
    obj('chim', g_rbox(1.2, H + 2.2 - 1.4, 0.55, r=0.03, seg=1), m_stone, (0, 1.4 + (H + 2.2 - 1.4) / 2, -0.05), parent=fp)
    for i in range(4):
        obj('lg', g_cyl(0.06, 0.06, 0.7, 8), m_dark, (0, 0.28 + (i % 2) * 0.08, 0.3 + (i - 1.5) * 0.04), (0, 0.3 * i, P2), parent=fp, shadow=False)
    mfl = mat_emit('#ff9a2e', s=10.0, unique=True)
    mfl2 = mat_emit('#ffd36a', s=12.0, unique=True)
    for i in range(6):
        fl = obj('fl', g_blob(0.09, 8, 6, seed=i + 1, amp=0.2, sx=0.8, sy=2.0, sz=0.6), mfl if i % 2 else mfl2, (-0.3 + i * 0.12, 0.48, 0.32), parent=fp, smooth=True, shadow=False)
        ANIM['k_flames'].append((fl, i))
    fll = lamp(fp, 0, 0.7, 0.8, energy=120, col=(1.0, 0.55, 0.22))
    ANIM['k_fire_light'] = (fll.data, 120.0, mfl, mfl2)
    for i, cx in enumerate((-0.7, 0.7)):
        _cand = obj('cd', g_cyl(0.035, 0.035, 0.2, 10), mat_stucco('#f5ecd8'), (cx, 1.52, 0.1), parent=fp)
        obj('cf', g_blob(0.025, 6, 4, seed=i, amp=0.1, sx=0.8, sy=1.8, sz=0.8), mat_emit('#ffcf5c', s=9.0, practical_kind='lamp'), (cx, 1.66, 0.1), parent=fp, shadow=False)
    # antlers + painting above
    obj('ant', g_tube([(-0.4, 2.3, 0.3), (0, 2.1, 0.3), (0.4, 2.3, 0.3)], 0.03, seg=6), mat_stucco('#e8dcc2'), parent=fp, shadow=False)
    # pendant lamps above the table
    for lx in (-0.75, 0.75):
        lg = grp('pend', (lx, H, -1.2), parent=g)
        obj('cord', g_cyl(0.008, 0.008, 0.9, 6), m_dark, (0, -0.45, 0), parent=lg, shadow=False)
        obj('shade', g_cone(0.26, 0.24, 18, open_end=True), mat_painted_metal('#2f5a45', rough=0.4, metallic=0.4), (0, -1.0, 0), parent=lg)
        obj('bulb', g_sphere(0.06, 10, 8), mat_emit('#ffd27a', s=10.0, practical_kind='lamp'), (0, -1.1, 0), parent=lg, shadow=False)
        lamp(lg, 0, -1.18, 0, energy=55, col=(1.0, 0.78, 0.5))
        ANIM['k_lamps'].append(lg)
    # wall sconces
    for (lx, lz) in [(-4.35, -1.0), (4.35, 0.5)]:
        obj('sc', g_cyl(0.09, 0.06, 0.18, 10), mat_emit('#ffcf70', s=5.0, practical_kind='lamp'), (lx, 2.1, lz), parent=g, shadow=False)
        lamp(g, lx * 0.95, 2.1, lz, energy=25, col=(1.0, 0.78, 0.5))
    # table + chairs + rug
    obj('rug', g_rbox(3.6, 0.02, 2.6, r=0.01, seg=1), mat_fabric('#7a2420', '#4f1512', scale=12.0), (0, 0.01, -1.2), parent=g)
    tb = grp('table', (0, 0, -1.2), parent=g)
    obj('top', g_rbox(2.5, 0.08, 1.25, r=0.02, seg=2), m_log, (0, 0.74, 0), parent=tb)
    for lx in (-1.1, 1.1):
        for lz in (-0.5, 0.5):
            obj('leg', g_cyl(0.05, 0.045, 0.7, 10), m_dark, (lx, 0.35, lz), parent=tb)
    obj('runner', g_rbox(2.3, 0.006, 0.24, r=0.002, seg=1), mat_fabric('#e9e2d0', '#cfc6b0', scale=30.0), (0, 0.785, 0.45), parent=tb, shadow=False)
    mmug = [mat_car_paint(c, rough=0.25, metallic=0.0) for c in ('#2f5a45', '#c4302a', '#e9dfc8', '#2f6fb8')]
    for i, (mx, mz) in enumerate([(-0.95, 0.45), (-0.55, 0.48), (0.45, 0.46), (1.18, 0.48)]):
        mg = grp('mug', (mx, 0.78, mz), parent=tb)
        obj('m', g_cyl(0.05, 0.045, 0.11, 14, caps=True), mmug[i % 4], (0, 0.055, 0), parent=mg)
        obj('h', g_torus(0.032, 0.009, 12, 6), mmug[i % 4], (0.055, 0.06, 0), (0, 0, 0), parent=mg, shadow=False)
        obj('c', g_cyl(0.044, 0.044, 0.005, 14), mat_car_paint('#3a2214', rough=0.1, metallic=0.0), (0, 0.1, 0), parent=mg, shadow=False)
        ANIM['k_steam'].append((mx, 0.92, mz - 1.2))
    obj('plate', g_cyl(0.15, 0.13, 0.02, 20), mat_stucco('#f2eee4'), (-0.22, 0.79, 0.44), parent=tb)
    for i in range(3):
        obj('bun', g_torus(0.035, 0.03, 12, 8), mat_wood('#c9843e', '#8a5426', scale=8.0), (-0.27 + i * 0.06, 0.82, 0.42 + (i % 2) * 0.04), (P2, 0, 0), parent=tb, smooth=True)
    obj('cand', g_cyl(0.04, 0.04, 0.16, 10), mat_stucco('#f5ecd8'), (-0.65, 0.86, 0.18), parent=tb)
    obj('cfl', g_blob(0.025, 6, 4, seed=4, amp=0.1, sx=0.8, sy=1.8, sz=0.8), mat_emit('#ffcf5c', s=9.0, practical_kind='lamp'), (-0.65, 0.98, 0.18), parent=tb, shadow=False)
    # chairs
    for (cx, cz, ry) in [(-1.6, -0.3, 0.6), (1.65, -0.25, -0.5), (-0.6, 0.2, 0.1), (0.7, 0.25, -0.15)]:
        ch = grp('chair', (cx, 0, cz), (0, ry, 0), g)
        obj('s', g_rbox(0.48, 0.06, 0.46, r=0.02, seg=1), m_dark, (0, 0.46, 0), parent=ch)
        for lx in (-0.2, 0.2):
            for lz in (-0.19, 0.19):
                obj('l', g_cyl(0.022, 0.022, 0.46, 8), m_dark, (lx, 0.23, lz), parent=ch, shadow=False)
        obj('b', g_rbox(0.48, 0.5, 0.05, r=0.02, seg=1), m_dark, (0, 0.74, 0.21), parent=ch)
    # mountain model + comb prop
    mm = grp('mtn_model', (0.85, 0.78, -1.05), parent=g)
    obj('mb', g_cyl(0.3, 0.32, 0.04, 24), m_dark, (0, 0.02, 0), parent=mm)
    obj('mp', g_blob(0.22, 20, 12, seed=33, amp=0.22, sx=1.1, sy=1.25, sz=0.9), _mat_mountain('model', thr=0.35, scale=6.0), (0, 0.06, 0), parent=mm, smooth=True)
    for i in range(4):
        obj('hs', g_box(0.04, 0.035, 0.04), mat_car_paint(['#b8322a', '#d9a22e', '#3f6e9e', '#e3dccb'][i], rough=0.3, metallic=0.0), (-0.2 + i * 0.1, 0.06, 0.2), parent=mm, shadow=False)
    comb = grp('comb', (0, -40, 0), parent=g)
    mpink = mat_car_paint('#ff6fa8', rough=0.2, metallic=0.0, coat=0.9)
    obj('sp', g_rbox(0.62, 0.09, 0.04, r=0.02, seg=2), mpink, (0, 0.05, 0), parent=comb)
    for i in range(16):
        obj('t', g_rbox(0.018, 0.16, 0.03, r=0.006, seg=1), mpink, (-0.27 + i * 0.036, -0.07, 0), parent=comb, shadow=False, share='combt')
    PROP['k_comb'] = comb
    # blueprint roll on the table
    bp = grp('bp_roll', (0, 0.795, -1.36), parent=g)
    obj('pl', g_plane(0.9, 0.62), _mat_screen('blueprint', emit_s=0.35), (0, 0.004, 0), (-P2, 0, 0), parent=bp, shadow=False)
    for s in (-1, 1):
        obj('rl', g_cyl(0.035, 0.035, 0.64, 14), _mat_screen('blueprint', emit_s=0.3), (s * 0.47, 0.035, 0), (P2, 0, 0), parent=bp)
    PROP['k_bp'] = bp
    # shelves (left wall), coat rack, skis, plants
    for k in range(3):
        obj('sh', g_rbox(0.3, 0.05, 2.2, r=0.01, seg=1), m_dark, (-4.3, 1.3 + k * 0.5, -1.2), parent=g)
        for j in range(7):
            col = ['#2f5a45', '#c4302a', '#e9dfc8', '#2f6fb8', '#d9a22e'][(j + k) % 5]
            if (j + k) % 3 == 0:
                obj('jar', g_cyl(0.07, 0.07, 0.2, 10), mat_glass_reflective('#6a4a2a', alpha_base=0.6), (-4.28, 1.43 + k * 0.5, -2.1 + j * 0.3), parent=g, shadow=False)
            else:
                obj('cup', g_cyl(0.06, 0.05, 0.12, 10), mat_car_paint(col, rough=0.3, metallic=0.0), (-4.28, 1.39 + k * 0.5, -2.1 + j * 0.3), parent=g, shadow=False)
    cr = grp('coatrack', (-3.7, 0, 1.6), parent=g)
    obj('p', g_cyl(0.035, 0.05, 1.9, 10), m_dark, (0, 0.95, 0), parent=cr)
    for i, col in enumerate(['#c63b2f', '#1f3a6b']):
        obj('coat', g_blob(0.25, 12, 8, seed=i + 9, amp=0.15, sx=0.9, sy=2.2, sz=0.5), mat_fabric(col, '#222222'), (0.18 * (1 - 2 * i), 1.35, 0.05), parent=cr, smooth=True)
    for k in range(3):
        obj('ski', g_rbox(0.08, 1.8, 0.03, r=0.015, seg=1), mat_car_paint(['#f2c230', '#2f6fb8', '#e04b36'][k], rough=0.3), (4.3, 0.9, 1.2 + k * 0.14), (0.0, 0, 0.12), parent=g)
    for (px, pz) in [(-3.9, -3.0), (2.0, -3.1)]:
        obj('pot', g_cyl(0.18, 0.14, 0.32, 14), mat_car_paint('#c7642e', rough=0.4, metallic=0.0), (px, 0.16, pz), parent=g)
        obj('pl', g_blob(0.3, 12, 8, seed=int(px * 3), amp=0.3, sx=1.0, sy=1.3, sz=1.0), mat_foliage(), (px, 0.65, pz), parent=g, smooth=True)
    # FG: wooden post + lantern on the camera side
    obj('fgpost', g_cyl(0.13, 0.13, H, 12), m_log, (-4.0, H / 2, 2.6), parent=g)
    obj('fgpost2', g_cyl(0.13, 0.13, H, 12), m_log, (4.0, H / 2, 2.6), parent=g)


# ==============================================================================
# SET 4: CLASSROOM — sunny Nordic classroom (SET_X = 300)
# ==============================================================================
def build_classroom():
    sx = 300.0
    g = grp('SET_classroom', (sx, 0, 0), parent=ROOT)
    SETS['classroom'] = g
    SET_X['classroom'] = sx
    SET_LOOK['classroom'] = {'preset': 'morning_crisp', 'sun_elev': 24.0, 'sun_azim': -78.0, **_WHITE_CARD}

    W, D, H = 8.4, 6.4, 3.4
    m_wall = mat_stucco('#cfe3d2', '#a9c4ae', scale=3.0, bump=0.15)
    m_wain = mat_wood('#b88a5a', '#8a6038', scale=3.0, axis='X')
    m_floor = mat_wood('#c49a68', '#8f6a40', scale=2.6, axis='Z')
    m_trim = mat_wood('#7a5230', '#4a3018', scale=4.0)
    m_metal = mat_painted_metal('#3e4a56', rough=0.4, metallic=0.7)
    m_desk = mat_wood('#d6ae7a', '#a27a4a', scale=4.0)
    m_snow_l = mat_stucco('#f4f7fb', '#d6dee9', scale=4.0, bump=0.2, world_space=False)

    obj('floor', g_rbox(W + 0.4, 0.1, D + 2.0, r=0.02, seg=1), m_floor, (0, -0.05, 0.6), parent=g)
    obj('ceil', g_box(W + 0.4, 0.12, D + 0.4), mat_stucco('#f2efe6', '#d6d2c6'), (0, H + 0.06, 0), parent=g)
    obj('wb', g_box(W, H, 0.12), m_wall, (0, H / 2, -D / 2 - 0.06), parent=g)
    obj('wr', g_box(0.12, H, D), m_wall, (W / 2 + 0.06, H / 2, 0), parent=g)
    # left wall with window opening z [-2.6, 0.6], y [0.9, 2.8]
    wx = -W / 2 - 0.06
    obj('wl_lo', g_box(0.12, 0.9, D), m_wall, (wx, 0.45, 0), parent=g)
    obj('wl_hi', g_box(0.12, H - 2.8, D), m_wall, (wx, 2.8 + (H - 2.8) / 2, 0), parent=g)
    obj('wl_a', g_box(0.12, 1.9, 0.6), m_wall, (wx, 1.85, -D / 2 + 0.3), parent=g)
    obj('wl_b', g_box(0.12, 1.9, D / 2 - 0.6), m_wall, (wx, 1.85, 0.6 + (D / 2 - 0.6) / 2), parent=g)
    # window frame + mullions (glass & mullions shadow=False so chalkboard stays razor clean!)
    mwf = mat_stucco('#f4f2ea', '#d6d2c6', scale=5.0)
    for zz in (-2.6, -1.53, -0.47, 0.6):
        obj('wm', g_box(0.16, 1.9, 0.08), mwf, (wx + 0.02, 1.85, zz), parent=g, shadow=False)
    for yy in (0.9, 2.15, 2.8):
        obj('wh', g_box(0.16, 0.08, 3.2), mwf, (wx + 0.02, yy, -1.0), parent=g, shadow=False)
    obj('sill', g_rbox(0.4, 0.06, 3.4, r=0.01, seg=1), mwf, (wx + 0.2, 0.9, -1.0), parent=g)
    gl = obj('glass', g_plane(3.2, 1.9), mat_glass_reflective('#bcd6ea', alpha_base=0.08, alpha_edge=0.3, reflect_strength=0.12), (wx, 1.85, -1.0), (0, P2, 0), parent=g, shadow=False)
    # wainscot + baseboard + crown
    obj('wsb', g_box(W, 0.95, 0.03), m_wain, (0, 0.475, -D / 2 + 0.015), parent=g)
    obj('wsr', g_box(0.03, 0.95, D), m_wain, (W / 2 - 0.015, 0.475, 0), parent=g)
    for (dims, loc) in [((W, 0.06, 0.06), (0, 0.97, -D / 2 + 0.03)), ((0.06, 0.06, D), (W / 2 - 0.03, 0.97, 0)),
                        ((W, 0.12, 0.08), (0, H - 0.06, -D / 2 + 0.04)), ((0.08, 0.12, D), (W / 2 - 0.04, H - 0.06, 0))]:
        obj('tr', g_rbox(*dims, r=0.008, seg=1), m_trim, loc, parent=g)
    # radiator + outside pines batched
    cb_st = _Batch()
    mrad = mat_painted_metal('#e8e6e0', rough=0.4, metallic=0.4)
    for k in range(10):
        cb_st.add(g_rbox(0.12, 0.6, 0.06, r=0.02, seg=1), mrad, (wx + 0.25, 0.45, -1.6 + k * 0.13))
    for i, pz in enumerate((-2.2, -1.0, 0.2)):
        cb_st.add(g_cyl(0.09, 0.07, 0.16, 12), mat_car_paint('#c7642e', rough=0.4, metallic=0.0), (wx + 0.22, 1.01, pz))
        cb_st.add(g_blob(0.14, 10, 8, seed=i + 40, amp=0.3, sx=1.0, sy=1.2, sz=1.0), mat_foliage(), (wx + 0.22, 1.22, pz), smooth=True)
    # outside: snowy ground, pines and a sunny mountain
    m_mtn = _mat_mountain('class', thr=0.4)
    obj('out_g', g_plane(60, 60), mat_stucco('#f2f5fa', '#cfd9e6', scale=1.0), (-34, -0.3, 0), (-P2, 0, 0), parent=g, shadow=False)
    obj('out_m', g_blob(18, 40, 20, seed=44, amp=0.18, sx=0.6, sy=1.0, sz=1.8), m_mtn, (-48, -6, -6), parent=g, smooth=True, shadow=False)
    cp_sh, cp_sn = _Batch(), _Batch()
    for i, (px, pz, hh) in enumerate([(-8, -4, 4.0), (-10, 1.5, 4.6), (-13, -1.5, 5.0), (-9, 5, 3.6), (-15, -6, 5.2)]):
        _pine_into(cp_sh, cp_sn, (px, -0.3, pz), h=hh, seed=i + 60)
    cp_sh.build('class_pines', g, shadow=True)
    cp_sn.build('class_pine_snow', g, shadow=False)
    # chalkboard
    cb = grp('chalkboard', (0, 1.7, -D / 2 + 0.02), parent=g)
    obj('fr', g_rbox(3.85, 1.75, 0.08, r=0.02, seg=1), m_trim, (0, 0, 0.0), parent=cb)
    obj('bd', g_plane(3.6, 1.55), _mat_screen('chalkboard', emit_s=0.22, rough=0.85), (0, 0, 0.045), parent=cb, shadow=False)
    obj('tray', g_rbox(3.7, 0.04, 0.12, r=0.01, seg=1), m_trim, (0, -0.86, 0.08), parent=cb)
    for i in range(3):
        cb_st.add(g_cyl(0.012, 0.012, 0.09, 8), mat_stucco(['#ffffff', '#ffe28a', '#ff9ab8'][i]), (-1.2 + i * 0.12, 1.7 - 0.83, -D / 2 + 0.12), (0, 0, P2))
    cb_st.add(g_rbox(0.2, 0.05, 0.08, r=0.01, seg=1), mat_fabric('#3a3f46', '#222222'), (1.2, 1.7 - 0.82, -D / 2 + 0.12))
    # clock, posters, alphabet strip, flag
    obj('clk_r', g_torus(0.3, 0.03, 28, 8), m_metal, (2.6, 2.9, -D / 2 + 0.06), parent=g, shadow=False)
    obj('clk', g_circle(0.29, 32), _mat_screen('clock_noon', emit_s=0.4), (2.6, 2.9, -D / 2 + 0.05), parent=g, shadow=False)
    for i, col in enumerate(['#e04b36', '#f2c230', '#2f6fb8', '#4f7f4a', '#8c3a5a', '#c7642e', '#2f5d6b', '#e04b36', '#f2c230']):
        cb_st.add(g_rbox(0.34, 0.34, 0.02, r=0.01, seg=1), mat_car_paint(col, rough=0.5, metallic=0.0), (-2.9 + i * 0.4, 2.95, -D / 2 + 0.02))
    # Norwegian flag poster on right wall
    pxf, pyf, pzf = W / 2 - 0.02, 2.0, -1.4
    cb_st.add(g_box(1.0, 0.72, 0.01), mat_fabric('#ba0c2f', '#8f0a24'), (pxf, pyf, pzf), (0, -P2, 0))
    cb_st.add(g_box(0.16, 0.72, 0.015), mat_fabric('#f4f4f2', '#dddddd'), (pxf - 0.005, pyf, pzf + 0.14), (0, -P2, 0))
    cb_st.add(g_box(1.0, 0.16, 0.015), mat_fabric('#f4f4f2', '#dddddd'), (pxf - 0.005, pyf, pzf), (0, -P2, 0))
    cb_st.add(g_box(0.08, 0.72, 0.02), mat_fabric('#00205b', '#00143a'), (pxf - 0.01, pyf, pzf + 0.14), (0, -P2, 0))
    cb_st.add(g_box(1.0, 0.08, 0.02), mat_fabric('#00205b', '#00143a'), (pxf - 0.01, pyf, pzf), (0, -P2, 0))
    cb_st.build('class_decor', g, shadow=False)
    # bookshelf right wall + coat hooks
    shelf(g, W / 2 - 0.35, 0.6, ry=-P2, rows=4, w=1.4, h=1.8)
    for i, col in enumerate(['#e0a52a', '#c2364a', '#2f6fb8']):
        obj('hk', g_cyl(0.015, 0.015, 0.12, 6), m_metal, (W / 2 - 0.06, 1.6, 1.4 + i * 0.45), (0, 0, P2), parent=g, shadow=False)
        obj('jk', g_blob(0.2, 12, 8, seed=i + 70, amp=0.15, sx=0.5, sy=1.8, sz=0.9), mat_fabric(col, '#222222'), (W / 2 - 0.14, 1.25, 1.4 + i * 0.45), parent=g, smooth=True)
    # desks (batched into one static mesh)
    bdk = _Batch()
    def desk_unit(x, z, books=True):
        bdk.add(g_rbox(0.95, 0.05, 0.55, r=0.015, seg=1), m_desk, (x, 0.56, z))
        bdk.add(g_rbox(0.9, 0.12, 0.5, r=0.01, seg=1), m_desk, (x, 0.47, z))
        for lx in (-0.42, 0.42):
            for lz in (-0.22, 0.22):
                bdk.add(g_cyl(0.018, 0.018, 0.42, 6), m_metal, (x + lx, 0.21, z + lz))
        if books:
            bdk.add(g_rbox(0.24, 0.04, 0.3, r=0.005, seg=1), mat_car_paint('#2f6fb8', rough=0.5, metallic=0.0), (x - 0.22, 0.605, z), (0, 0.2, 0))
            bdk.add(g_cyl(0.035, 0.035, 0.1, 10), mat_car_paint('#e04b36', rough=0.4, metallic=0.0), (x + 0.3, 0.635, z - 0.1))
            for k in range(3):
                bdk.add(g_cyl(0.006, 0.006, 0.14, 6), mat_car_paint(['#f2c230', '#4f7f4a', '#2f6fb8'][k], rough=0.4, metallic=0.0), (x + 0.3 + (k - 1) * 0.012, 0.7, z - 0.1), (0.1 * (k - 1), 0, 0.1))
    desk_unit(-1.0, -1.05)
    desk_unit(1.0, -1.05)
    desk_unit(-2.7, -1.05)
    desk_unit(2.6, 0.9, books=False)
    desk_unit(-2.4, 0.95)
    bdk.build('kdesks', g, shadow=True)
    # teacher desk + globe
    td = grp('tdesk', (2.6, 0, -2.0), parent=g)
    obj('top', g_rbox(1.5, 0.06, 0.75, r=0.02, seg=1), m_trim, (0, 0.76, 0), parent=td)
    obj('bd', g_rbox(1.45, 0.7, 0.7, r=0.02, seg=1), m_trim, (0, 0.38, 0), parent=td)
    obj('gb', g_cyl(0.05, 0.08, 0.06, 12), m_metal, (-0.45, 0.82, 0.0), parent=td)
    obj('gl', g_sphere(0.16, 20, 14), mat_car_paint('#3f8fd0', rough=0.3, metallic=0.0), (-0.45, 1.02, 0.0), parent=td, smooth=True)
    obj('gr', g_torus(0.18, 0.008, 24, 6, math.pi), m_metal, (-0.45, 1.02, 0.0), (0, 0, 0.4), parent=td, shadow=False)
    obj('ap', g_sphere(0.06, 12, 8), mat_car_paint('#d63333', rough=0.3, metallic=0.0), (0.35, 0.85, 0.15), parent=td, smooth=True)
    # paper snowflakes hanging from the ceiling
    mpap = mat_stucco('#ffffff', '#e6e6e6', scale=8.0)
    for i, (px, pz) in enumerate([(-2.0, -1.8), (-0.4, -2.4), (1.2, -1.6), (2.6, -0.6), (-1.6, 0.2), (0.6, 0.6)]):
        fg = grp('pflake', (px, 2.75 - (i % 2) * 0.25, pz), parent=g)
        fb = _Batch()
        fb.add(g_cyl(0.003, 0.003, 0.5, 4), mpap, (0, 0.4, 0))
        for k in range(3):
            fb.add(g_box(0.36, 0.03, 0.006), mpap, (0, 0, 0), (0, 0, k * math.pi / 3))
        fb.add(g_circle(0.07, 6), mpap, (0, 0, 0.004))
        fb.build(f'pf_{i}', fg, shadow=False)
        ANIM['x_flakes'].append((fg, i))
    # FG: front desk edge parallax
    obj('fgcol', g_box(0.3, H, 0.3), m_wall, (W / 2 - 0.15, H / 2, 3.0), parent=g)

    # ---- Watch glare spot (prop) ----
    gg = grp('glint', (0, -40, 0), parent=g)
    m1 = mat_emit('#fffbe8', s=3.2, unique=True)
    m2 = mat_fade('#ffe79a', emit=True, emit_s=1.4)
    set_alpha(m2, 0.25)
    obj('core', g_circle(0.032, 24), m1, (0, 0, 0.002), parent=gg, shadow=False)
    obj('halo', g_circle(0.085, 24), m2, (0, 0, 0.0), parent=gg, shadow=False)
    for k in range(2):
        obj('st', g_box(0.22, 0.008, 0.002), m1, (0, 0, 0.003), (0, 0, k * P2 + 0.4), parent=gg, shadow=False)
    PROP['x_glint'] = gg
    ANIM['x_glint_mats'] = [m1, m2]
    # ---- Sun shafts hugging the left window panes (stop clear of Lars so ink stays pure black!) ----
    sdir = Vector((-0.894, 0.407, 0.19)).normalized()
    ms_shaft = mat_fade('#fff2c4', emit=True, emit_s=1.0)
    set_alpha(ms_shaft, 0.035)
    for i, pz in enumerate((-2.07, -1.0, 0.07)):
        src = Vector((wx + 0.15, 1.85, pz))
        tlen = 1.9
        mid = src - sdir * (tlen * 0.5)
        sg = grp(f'shaft{i}', tuple(mid), (0, 0, 0), g)
        sg.rotation_mode = 'QUATERNION'
        sg.rotation_quaternion = _quat_to(-sdir, axis=(0, 1, 0))
        obj('b', g_box(0.75, tlen, 1.25), ms_shaft, (0, 0, 0), parent=sg, shadow=False, share='x_shaft_b')
    ANIM['x_shafts'].append(ms_shaft)
    # dust motes in the window light (clear of character faces)
    md = mat_emit('#fff4d0', s=2.0)
    for i in range(24):
        ANIM['x_dust'].append((obj(f'du{i}', g_octa(0.008), md, (0, 1, 0), parent=g, shadow=False, share='dust'),
                               _RJ.uniform(-3.6, -1.8), _RJ.uniform(0.6, 2.6), _RJ.uniform(-2.4, 0.2), _RJ.uniform(0, 6)))


build_valley()
build_cablecar()
build_kafe()
build_classroom()


# ==============================================================================
# PER-FRAME LIVING ENVIRONMENT + FX
# ==============================================================================
def _set_emit(m, s):
    for nd in m.node_tree.nodes:
        if nd.type == 'EMISSION':
            nd.inputs['Strength'].default_value = s
        elif nd.type == 'BSDF_PRINCIPLED':
            nd.inputs['Emission Strength'].default_value = s


def animate_sets(f, setname, PR):
    t = f / 30.0
    if setname == 'valley':
        # snowfall
        sn = float(PR.get('v_snow', 0.5))
        nshow = int(len(ANIM['snow']) * clamp(sn / 1.4, 0.0, 1.0))
        for i, (o, bx, bz, ph, spd) in enumerate(ANIM['snow']):
            vis = i < nshow
            show(o, vis)
            if vis:
                hi = ph >= 100.0
                span = 7.0
                y = (span - ((t * 0.9 * spd + ph) % span)) + (9.5 if hi else 0.0)
                o.location = (bx + math.sin(t * 1.3 + ph) * 0.35, y, bz + math.cos(t * 0.9 + ph) * 0.2)
                o.rotation_euler = (t * 2 + ph, t * 3, 0)
        for cl, cx, cy, cz, spd in ANIM['clouds']:
            cl.location = (cx + ((f * spd) % 10.0) - 5.0, cy, cz)
        for (pl, base, seed) in ANIM.get('smoke_puffs', []):
            for k, o in enumerate(pl):
                u = ((t * 0.35 + k / len(pl) + seed * 0.13) % 1.0)
                o.location = (base[0] + u * 0.9 + math.sin(t + k) * 0.1, base[1] + u * 2.4, base[2] + u * 0.3)
                sc = 0.4 + u * 1.4
                o.scale = (sc, sc, sc)
        if ANIM['flag'] is not None:
            ANIM['flag'].rotation_euler = (0, 0.25 * math.sin(t * 2.2), 0.04 * math.sin(t * 3.1))
        lam = float(PR.get('v_lamps', 1.0))
        for i, (me, ld) in enumerate(ANIM['lamps']):
            fl = 1.0 + 0.04 * math.sin(t * 13 + i)
            _set_emit(me, (0.15 + 6.5 * lam) * fl)
            ld.energy = 75.0 * lam * fl
        # mirrors
        mv = float(PR.get('v_mirror', 0.0))
        for i, (head, tilt, yaw) in enumerate(ANIM['mirror_heads']):
            head.rotation_euler = (0, yaw - 0.5 + 0.5 * clamp(mv, 0, 1) + 0.02 * math.sin(t * 1.5 + i), 0)
            tilt.rotation_euler = (-0.75 + 0.4 * clamp(mv, 0, 1) + 0.015 * math.sin(t * 2.0 + i), 0, 0)
        fl_ = float(PR.get('v_flash', 0.3))
        for i, (gm, gm2) in enumerate(ANIM['mirror_glow']):
            pul = 1.0 + 0.12 * math.sin(t * 9 + i * 2)
            set_alpha(gm, clamp(0.14 * fl_, 0.02, 0.34))
            _set_emit(gm, 0.6 + 1.0 * fl_ * pul)
            set_alpha(gm2, clamp(0.045 * fl_, 0.0, 0.13))
            _set_emit(gm2, 1.1 * fl_)
        bm = float(PR.get('v_beam', 0.0))
        for i, (bg, mc, mh) in enumerate(ANIM['beams']):
            show(bg, bm > 0.01)
            if bm > 0.01:
                bg.scale = (1.0, max(0.01, bm), 1.0)
                pul = 1.0 + 0.08 * math.sin(t * 7 + i)
                set_alpha(mc, 0.045 * pul)
                set_alpha(mh, 0.015 * pul)
        pool = float(PR.get('v_pool', 0.0))
        if ANIM['pool_spot'] is not None:
            ANIM['pool_spot'].energy = 18000.0 * pool
        set_alpha(ANIM['pool_mat'], 0.24 * pool)
        for i, o in enumerate(ANIM['sparks']):
            show(o, pool > 0.05)
            if pool > 0.05:
                u = (t * 0.4 + i * 0.137) % 1.0
                a = i * 2.4 + t * 0.6
                r = 0.4 + (i % 5) * 0.4
                o.location = (POOL[0] + math.cos(a) * r, 0.1 + u * 3.2, POOL[2] + math.sin(a) * r * 0.8)
                sc = pool * math.sin(u * math.pi) * 1.4
                o.scale = (sc, sc, sc)
                o.rotation_euler = (t * 3 + i, t * 2, 0)

    elif setname == 'cablecar':
        rise = float(PR.get('c_rise', t))
        P2M = 40.0
        off = (rise * 2.6) % P2M
        if ANIM['c_world'] is not None:
            ANIM['c_world'].location = (-off * math.cos(C_SLOPE), -off * math.sin(C_SLOPE), 0)
        if ANIM['c_gond'] is not None:
            ANIM['c_gond'].location = (0, 0.012 * math.sin(t * 9.0), 0)
        if ANIM['c_lantern'] is not None:
            ANIM['c_lantern'].rotation_euler = (0.08 * math.sin(t * 2.3), 0, 0.12 * math.sin(t * 1.9))
        for cl, cx, cy, cz, spd in ANIM['c_clouds']:
            cl.location = (cx - ((f * spd) % 16.0) + 8.0, cy - ((f * spd * 0.3) % 5.0), cz)
        cs = float(PR.get('c_sun', 0.0))
        sun = ANIM['c_sun']
        if sun is not None:
            show(sun, cs > 0.01)
            if cs > 0.01:
                e = 1.0 - (1.0 - cs) ** 3
                sun.location = (-12.0, -18.0 + 46.0 * e, -200.0)
                _set_emit(ANIM['c_sun_mats'][0], 6.0 + 10.0 * e)
                set_alpha(ANIM['c_sun_mats'][1], 0.4 * e)
                for (rg, mr, a) in ANIM['c_rays']:
                    rg.rotation_euler = (0, 0, a + t * 0.15)
                    set_alpha(mr, 0.10 * e * (0.8 + 0.2 * math.sin(t * 4 + a)))

    elif setname == 'kafe':
        fire = float(PR.get('k_fire', 1.0))
        for (fl, i) in ANIM['k_flames']:
            sc = 0.8 + 0.3 * math.sin(t * 13.0 + i * 1.7) + 0.1 * math.sin(t * 23 + i)
            fl.scale = (sc, (0.85 + 0.35 * math.cos(t * 11.0 + i)) * fire, sc)
        if ANIM['k_fire_light'] is not None:
            ld, base, m1, m2 = ANIM['k_fire_light']
            fk = 0.85 + 0.15 * math.sin(t * 17.0) + 0.08 * math.sin(t * 29.0)
            ld.energy = base * fire * fk
        for i, lg in enumerate(ANIM['k_lamps']):
            lg.rotation_euler = (0.02 * math.sin(t * 1.4 + i), 0, 0.025 * math.cos(t * 1.2 + i))

    elif setname == 'classroom':
        for (fg, i) in ANIM['x_flakes']:
            fg.rotation_euler = (0, t * 0.6 * (1 if i % 2 else -1) + i, 0.05 * math.sin(t + i))
        sh = float(PR.get('x_shaft', 1.0))
        for i, ms in enumerate(ANIM['x_shafts']):
            set_alpha(ms, 0.035 * sh * (0.85 + 0.15 * math.sin(t * 1.3 + i)))
        for (o, bx, by, bz, ph) in ANIM['x_dust']:
            o.location = (bx + math.sin(t * 0.4 + ph) * 0.3, by + math.sin(t * 0.3 + ph * 2) * 0.25, bz + math.cos(t * 0.35 + ph) * 0.3)
        if ANIM['x_glint_mats']:
            m1, m2 = ANIM['x_glint_mats']
            _set_emit(m1, 5.0 + 1.5 * math.sin(t * 15))
