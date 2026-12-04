# Blender stage, part 3: 3D FX pool + cinematic lighting rig & time-of-day preset controller.
# Presets: 'morning_crisp', 'golden_hour', 'moody_interior' (plus legacy 4-tuple SET_LOOK support).
FXG = grp('FXG')
COINM = [mat_chrome('#e0ac3a', rough=0.20, metallic=0.92), mat_tex('coin', rough=0.24)]
COINS = []
for i in range(64):
    o = obj('coin', g_cyl(0.065, 0.065, 0.014, 22), COINM, parent=FXG, ink=0.004, share='coin')
    COINS.append({'o': o, 'r': [R() for _ in range(5)]})
# put the $ texture on the coin caps only (faces whose normal points along the axis)
me = MESHES['coin']
for p in me.polygons:
    p.material_index = 1 if abs(p.normal.y) > 0.9 else 0

BILLS = [
    {'o': obj('bill', g_plane(0.2, 0.094), mat_tex('bill'), parent=FXG, ink=0, share='bill'), 'r': [R() for _ in range(4)]}
    for i in range(12)
]
PUFFS = []
for i in range(26):
    m = mat_fade('#f1eadf')
    o = obj('puff', g_blob(1.0, 14, 10, seed=i + 1, amp=0.18, sy=0.88), m, parent=FXG, ink=0.0, smooth=True, shadow=False)
    PUFFS.append({'o': o, 'm': m, 'r': [R(), R(), R()]})
SMOKE, SLAMP, CRASHP = PUFFS[:6], PUFFS[6:14], PUFFS[14:26]

SW = mat_car_paint('#68c4ff', rough=0.10, metallic=0.1, coat=1.0, coat_rough=0.02)
SWEAT = []
for i in range(2):
    g = grp('drop', parent=FXG)
    obj('dr', g_sphere(0.03, 12, 10), SW, parent=g, smooth=True)
    obj('dc', g_cone(0.029, 0.06, 12), SW, (0, 0.04, 0), parent=g, smooth=True)
    SWEAT.append(g)

RINGS = []
for i in range(4):
    m = mat_fade('#7af0ff', emit=True, emit_s=3.2)
    RINGS.append({'o': obj('ring', g_torus(1.0, 0.06, 40, 8, math.pi * 0.9), m, parent=FXG, ink=0, shadow=False), 'm': m})

TAG = grp('TAG', parent=FXG)
obj('tagp', g_plane(0.3, 0.13), mat_tex('tag', alpha=True, unlit=True), (-0.15, 0, 0), parent=TAG, ink=0)
obj('tags', g_cyl(0.003, 0.003, 0.12, 4), DARKW, (0.02, 0.05, 0), (0, 0, 1.0), TAG, ink=0)

BANG = grp('BANG', parent=FXG)
BM = mat_emit('#ffd84a', s=2.8)
obj('bang1', g_cyl(0.07, 0.035, 0.32, 14), BM, (0, 0.2, 0), parent=BANG, smooth=True)
obj('bang2', g_sphere(0.05, 12, 10), BM, (0, -0.04, 0), parent=BANG, smooth=True)

AMB = [
    {'o': obj('spark', g_octa(1.0), mat_emit('#fff3c4', 6.0), parent=FXG, ink=0, share='spark', shadow=False),
     'p': ((R() - 0.5) * 6.0, 1.4 + R() * 3.2, -4.5 + R() * 5.5), 'k': R() * 6.0}
    for i in range(14)
]

FLY = grp('FLY', parent=FXG)
obj('flyb', g_sphere(0.018, 10, 8), mat_painted_metal('#1a1418', rough=0.25, metallic=0.5), parent=FLY, smooth=True)
WM = mat_fade('#e8f4ff')
set_alpha(WM, 0.72)
WINGS = [obj('wing', g_plane(0.03, 0.018), WM, (s * 0.016, 0.01, 0), parent=FLY, ink=0, shadow=False) for s in (-1, 1)]

# ---------------- Cinematic Key / Fill / Rim / Clue Spotlight Rig ----------------
def _to_blender_world(p):
    """Convert three.js Y-up (x, y, z) to Blender Z-up (x, -z, y)."""
    return Vector((float(p[0]), -float(p[2]), float(p[1])))

sun_d = bpy.data.lights.new('sun', 'SUN')
sun = bpy.data.objects.new('sun', sun_d)
S.collection.objects.link(sun)
sun.data.use_shadow = True
sun.data.energy = 4.4
sun.data.color = (1.0, 0.95, 0.86)
sun.data.angle = 0.028   # crisp diagonal shadow penumbra (0.02-0.06 rad)

fill_d = bpy.data.lights.new('fill', 'AREA')
fill = bpy.data.objects.new('fill', fill_d)
S.collection.objects.link(fill)
fill.data.energy = 65.0
fill.data.size = 8.0
fill.data.color = (0.72, 0.86, 1.0)
fill.data.use_shadow = False   # soft sky bounce never produces competing double hard shadows

rim_d = bpy.data.lights.new('rim', 'AREA')
rim = bpy.data.objects.new('rim', rim_d)
S.collection.objects.link(rim)
rim.data.energy = 18.0
rim.data.size = 6.0
rim.data.color = (0.86, 0.94, 1.0)
rim.data.use_shadow = False

clue_spot_d = bpy.data.lights.new('clue_spot', 'SPOT')
clue_spot = bpy.data.objects.new('clue_spot', clue_spot_d)
S.collection.objects.link(clue_spot)
clue_spot.data.energy = 0.0
clue_spot.data.spot_size = math.radians(34.0)
clue_spot.data.spot_blend = 0.55
clue_spot.data.shadow_soft_size = 0.16
clue_spot.hide_render = True

def aim_sun(sun_obj, elevation_deg=33.0, azimuth_deg=-46.0):
    """Aim SUN light from (elevation_deg, azimuth_deg) in three.js horizontal coords.
    azimuth=0 means sun directly behind camera (+Z); negative = front-left (-X, +Z) casting shadows right & back.
    """
    el = math.radians(elevation_deg)
    az = math.radians(azimuth_deg)
    # Direction FROM origin TOWARD the sun in three.js coords
    src_tjs = Vector((math.cos(el) * math.sin(az), math.sin(el), math.cos(el) * math.cos(az)))
    ray_dir = _to_blender_world(-src_tjs).normalized()
    sun_obj.rotation_mode = 'QUATERNION'
    sun_obj.rotation_quaternion = ray_dir.to_track_quat('-Z', 'Y')

def aim_area_at(light_obj, pos_tjs, target_tjs):
    p = _to_blender_world(pos_tjs)
    t = _to_blender_world(target_tjs)
    light_obj.location = p
    d = (t - p)
    if d.length > 1e-6:
        light_obj.rotation_mode = 'QUATERNION'
        light_obj.rotation_quaternion = d.normalized().to_track_quat('-Z', 'Y')

def set_clue_spotlight(target_tjs, height=3.2, energy=280.0, color='#ffd859', cone_deg=34.0, offset=(0.35, 0.0, 0.45), visible=True):
    """Aim the global hero reveal spotlight directly onto any 3D clue position (three.js coords)."""
    clue_spot.hide_render = not visible
    if not visible:
        clue_spot.data.energy = 0.0
        return
    src = (target_tjs[0] + offset[0], target_tjs[1] + height + offset[1], target_tjs[2] + offset[2])
    aim_area_at(clue_spot, src, target_tjs)
    clue_spot.data.energy = float(energy)
    clue_spot.data.color = hexc(color)[:3]
    clue_spot.data.spot_size = math.radians(cone_deg)

ACTIVE_MOOD = 'morning_crisp'

def apply_lighting_preset(look_spec, set_x=0.0, overrides=None):
    """Apply a lighting mood preset ('morning_crisp', 'golden_hour', 'moody_interior'),
    a dict {'preset': ..., ...overrides}, or a legacy 4-tuple (hex_sky, sky_s, sun_e, sun_col).
    Updates world sky, sun/fill/rim lights, practical lamps/windows/headlights, reflective glass
    sky tint, cloud shading, AgX exposure, Compositor FOG_GLOW glare, color grade, and card lighting.
    """
    global ACTIVE_MOOD

    # Legacy 4-tuple compatibility for existing projects (e.g. projects/aksidente_p1)
    if isinstance(look_spec, (tuple, list)) and len(look_spec) == 4:
        c_, s_, e_, col_ = look_spec
        set_legacy_world(c_, s_)
        sun.data.energy = e_
        sun.data.color = col_
        sun.data.angle = 0.045
        aim_sun(sun, 38.0, -38.0)
        aim_area_at(fill, (set_x + 5.0, 4.5, 8.5), (set_x, 1.2, -1.5))
        fill.data.energy = 90.0
        fill.data.color = (0.85, 0.90, 1.0)
        rim.data.energy = 0.0
        S.view_settings.exposure = 0.15
        if 'set_card_lighting' in globals():
            set_card_lighting(lit_mix=0.16, emit_gain=1.08, tint=(1.0, 1.0, 1.0))
        ACTIVE_MOOD = 'legacy'
        return ACTIVE_MOOD

    if isinstance(look_spec, dict):
        pname = look_spec.get('preset', 'morning_crisp')
        cfg = dict(LIGHTING_PRESETS.get(pname, LIGHTING_PRESETS['morning_crisp']))
        cfg.update(look_spec)
    else:
        pname = str(look_spec or 'morning_crisp')
        cfg = dict(LIGHTING_PRESETS.get(pname, LIGHTING_PRESETS['morning_crisp']))

    if overrides:
        cfg.update(overrides)

    ACTIVE_MOOD = pname

    # 1) World sky (Nishita + artistic gradient + high-altitude wisps)
    set_world_sky(
        stops=cfg['sky_stops'],
        nishita_elev=cfg['nishita_elev'],
        nishita_rot=cfg['nishita_rot'],
        air=cfg['air'],
        dust=cfg['dust'],
        ozone=cfg['ozone'],
        nishita_scale=cfg['nishita_scale'],
        gradient_mix=cfg['gradient_mix'],
        cam_strength=cfg['cam_strength'],
        gi_strength=cfg['gi_strength'],
        wisp_strength=cfg['wisp_strength'],
        wisp_col=cfg['wisp_col'],
        z_max=cfg['z_max'],
    )

    # 2) Directional SUN light casting crisp diagonal shadows (angle 0.02-0.06 rad)
    sun.data.energy = float(cfg['sun_energy'])
    sun.data.color = tuple(cfg['sun_color'])
    sun.data.angle = max(0.015, min(0.08, float(cfg['sun_angle'])))
    aim_sun(sun, cfg['sun_elev'], cfg['sun_azim'])

    # 3) Soft cool/complementary sky fill & edge rim light
    fx, fy, fz = cfg['fill_offset']
    aim_area_at(fill, (set_x + fx, fy, fz), (set_x, 1.4, -1.8))
    fill.data.energy = float(cfg['fill_energy'])
    fill.data.color = tuple(cfg['fill_color'])
    fill.data.size = float(cfg['fill_size'])

    rx, ry, rz = cfg['rim_offset']
    aim_area_at(rim, (set_x + rx, ry, rz), (set_x, 1.5, -1.0))
    rim.data.energy = float(cfg['rim_energy'])
    rim.data.color = tuple(cfg['rim_color'])
    rim.data.size = float(cfg['rim_size'])

    # 4) Practical emitters & interior/street point lights scaled by time of day
    scale_map = {
        'lamp': float(cfg['practical_scale']),
        'headlight': float(cfg['headlight_scale']),
        'window': float(cfg['window_glow_scale']),
    }
    for sock, base_s, kind in PRACTICAL_EMIT:
        sock.default_value = base_s * scale_map.get(kind, scale_map['lamp'])
    for ldata, base_e, kind in PRACTICAL_LIGHTS:
        ldata.energy = base_e * scale_map.get(kind, scale_map['lamp'])

    # 5) Reflective glass sky tint + 3D cloud mood response
    g_col = hexc(cfg['glass_sky_col'])
    g_boost = float(cfg['glass_sky_boost'])
    for col_node, boost_in, orig_s in GLASS_REFLECT_NODES:
        col_node.outputs[0].default_value = g_col
        boost_in.default_value = orig_s * (g_boost / 0.34)
    c_top_v = hexc(cfg['cloud_col'])
    c_bot_v = hexc(cfg['cloud_tint'])
    c_em = float(cfg['cloud_emit'])
    for n_top, n_bot, n_em in CLOUD_MAT_NODES:
        n_top.outputs[0].default_value = c_top_v
        n_bot.outputs[0].default_value = c_bot_v
        n_em.default_value = c_em

    # 6) AgX exposure + Blender 4.2 Compositor FOG_GLOW & subtle split-tone color grade
    S.view_settings.exposure = float(cfg['exposure'])
    if GLARE_NODE is not None:
        GLARE_NODE.mute = not USE_BLOOM
        GLARE_NODE.threshold = float(cfg['glare_threshold'])
        GLARE_NODE.mix = float(cfg['glare_mix'])
        GLARE_NODE.size = int(cfg['glare_size'])
    if GRADE_NODE is not None:
        GRADE_NODE.lift = tuple(cfg['lift'])
        GRADE_NODE.gamma = tuple(cfg['gamma'])
        GRADE_NODE.gain = tuple(cfg['gain'])

    # 7) Sync subtle directional character card shading with current mood
    if 'set_card_lighting' in globals():
        set_card_lighting(
            lit_mix=cfg['card_lit_mix'],
            emit_gain=cfg['card_emit_gain'],
            tint=cfg['card_tint'],
        )
    return ACTIVE_MOOD

aim_sun(sun, 33.0, -46.0)
