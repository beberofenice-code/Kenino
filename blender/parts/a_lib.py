# Blender stage, part 1: Blender 4.2+ EEVEE Next render setup, AgX + compositor FOG_GLOW,
# hybrid Nishita/gradient world sky, procedural PBR material library with AO contact shadows,
# subtle ink outline material, and beveled geometry helpers.
#
# The 3D world uses three.js Y-up coordinates under ROOT (rotated +90 deg on X) so browser
# camera plans drop straight in. Only the characters are 2D cards; everything else is real 3D.
#
# Run (after build.py):
#   blender -b -P scene.py -- --data data --out frames --frames 0-1049 \
#       [--engine EEVEE|CYCLES|WORKBENCH] [--scale 1.0] [--samples 16] \
#       [--mood morning_crisp|golden_hour|moody_interior] [--dof 1|0] [--bloom 1|0] [--resume]
# Demo:
#   blender -b -P scene.py -- --demo --out demo
import bpy, bmesh, json, math, os, sys, random
from mathutils import Vector, Quaternion, Matrix, Euler

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
def arg(k, d):
    return argv[argv.index(k) + 1] if k in argv else d

DATA = os.path.abspath(arg('--data', 'out'))
OUT = os.path.abspath(arg('--out', 'frames'))
ENGINE = arg('--engine', 'EEVEE').upper()
SCALE = float(arg('--scale', '1'))
SAMPLES = int(arg('--samples', '16'))
MOOD_OVERRIDE = arg('--mood', '').strip()
USE_DOF = arg('--dof', '1') not in ('0', 'false', 'False', 'no')
USE_BLOOM = arg('--bloom', '1') not in ('0', 'false', 'False', 'no')
spec = arg('--frames', '0-1049')
FR = []
for part in spec.split(','):
    part = part.strip()
    if not part:
        continue
    if '-' in part:
        a, b = map(int, part.split('-'))
        FR += list(range(a, b + 1))
    else:
        FR.append(int(part))
RESUME = '--resume' in argv
# Subtle world accent ink for legacy props; semi-realistic PBR props use ink=0 (bevels + AO crevices).
# 2D cartoon characters keep their thick dark-brown/black brush outlines from characters/rick.js.
INKX = float(arg('--ink', '0.25'))
os.makedirs(OUT, exist_ok=True)
DEMO = '--demo' in argv
FRAMES = [] if DEMO else json.load(open(os.path.join(DATA, 'frames.json'), encoding='utf-8'))
ASPECT = arg('--aspect', '9:16')   # 9:16 Shorts or 16:9 longform

# Resolve repo root (for bundled fonts such as tools/fonts/LilitaOne.ttf)
_HERE = os.path.dirname(os.path.abspath(__file__)) if '__file__' in globals() else os.getcwd()
REPO_ROOT = _HERE
for _cand in (_HERE, os.path.dirname(_HERE), os.path.dirname(os.path.dirname(_HERE)), os.getcwd()):
    if os.path.isdir(os.path.join(_cand, 'tools', 'fonts')):
        REPO_ROOT = _cand
        break

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.resolution_x, S.render.resolution_y = (
    (int(720 * SCALE), int(1280 * SCALE)) if ASPECT == '9:16' else (int(1280 * SCALE), int(720 * SCALE))
)
S.render.fps = 30
S.render.fps_base = 1.0
S.render.image_settings.file_format = 'JPEG'
S.render.image_settings.quality = 95

# ---------------- Color Management (AgX + Medium High Contrast) ----------------
def configure_color_management(exposure=0.0, gamma=1.0):
    for vt in ('AgX', 'Filmic', 'Standard'):
        try:
            S.view_settings.view_transform = vt
            break
        except TypeError:
            pass
    vt_active = S.view_settings.view_transform
    looks = (
        ('AgX - Medium High Contrast', 'Medium High Contrast', 'AgX - Base Contrast', 'None')
        if vt_active == 'AgX'
        else ('Medium High Contrast', 'None')
    )
    for lk in looks:
        try:
            S.view_settings.look = lk
            break
        except TypeError:
            pass
    S.view_settings.exposure = exposure
    S.view_settings.gamma = gamma

configure_color_management(exposure=0.0, gamma=1.0)

# ---------------- Render Engine Setup (Blender 4.2+ EEVEE Next) ----------------
if ENGINE == 'WORKBENCH':   # fast motion proxy for the QA gate only
    S.render.engine = 'BLENDER_WORKBENCH'
    S.display.shading.light = 'STUDIO'
    S.display.shading.color_type = 'TEXTURE'
    S.display.render_aa = 'OFF'
elif ENGINE == 'CYCLES':
    S.render.engine = 'CYCLES'
    S.cycles.samples = SAMPLES
    S.cycles.use_denoising = True
    try:
        pref = bpy.context.preferences.addons['cycles'].preferences
        pref.compute_device_type = 'CUDA'
        pref.get_devices()
        for d in pref.devices:
            d.use = True
        S.cycles.device = 'GPU' if any(d.type != 'CPU' for d in pref.devices) else 'CPU'
    except Exception:
        S.cycles.device = 'CPU'
else:
    # Blender 4.2 uses 'BLENDER_EEVEE_NEXT'; Blender 4.3+/5.0 fall back to 'BLENDER_EEVEE'.
    # Never touch deprecated 3.x/4.1 properties (e.g. legacy bloom/cascade/gtao flags).
    try:
        S.render.engine = 'BLENDER_EEVEE_NEXT'
    except TypeError:
        S.render.engine = 'BLENDER_EEVEE'
    ee = S.eevee
    ee.taa_render_samples = SAMPLES
    for k, v in (
        ('use_shadows', True),
        ('shadow_ray_count', 3),
        ('shadow_step_count', 8),
        ('shadow_resolution_scale', 1.0),
        ('shadow_pool_size', '512'),
        ('use_raytracing', True),
    ):
        if hasattr(ee, k):
            try:
                setattr(ee, k, v)
            except (TypeError, AttributeError):
                pass
    rto = getattr(ee, 'ray_tracing_options', None)
    if rto is not None:
        for k, v in (
            ('resolution_scale', '2'),
            ('use_denoise', True),
            ('denoise_spatial', True),
            ('denoise_bilateral', True),
            ('trace_max_roughness', 0.28),
            ('screen_trace_quality', 0.55),
            ('screen_trace_thickness', 0.12),
        ):
            if hasattr(rto, k):
                try:
                    setattr(rto, k, v)
                except (TypeError, AttributeError):
                    pass

# ---------------- Blender 4.2+ Compositor (FOG_GLOW glare + subtle grading) ----------------
GLARE_NODE = None
GRADE_NODE = None
def setup_compositor(enable_bloom=True, threshold=1.65, size=7, mix=-0.38):
    global GLARE_NODE, GRADE_NODE
    S.use_nodes = True
    ct = S.node_tree
    ct.nodes.clear()
    rl = ct.nodes.new('CompositorNodeRLayers')
    gl = ct.nodes.new('CompositorNodeGlare')
    gl.glare_type = 'FOG_GLOW'
    gl.quality = 'HIGH'
    gl.threshold = threshold
    gl.size = int(size)
    gl.mix = mix
    gl.mute = not enable_bloom

    cb = ct.nodes.new('CompositorNodeColorBalance')
    cb.correction_method = 'LIFT_GAMMA_GAIN'
    cb.lift = (1.0, 1.0, 1.0)
    cb.gamma = (1.0, 1.0, 1.0)
    cb.gain = (1.0, 1.0, 1.0)

    comp = ct.nodes.new('CompositorNodeComposite')
    ct.links.new(rl.outputs['Image'], gl.inputs['Image'])
    ct.links.new(gl.outputs['Image'], cb.inputs['Image'])
    ct.links.new(cb.outputs['Image'], comp.inputs['Image'])
    GLARE_NODE = gl
    GRADE_NODE = cb

if ENGINE != 'WORKBENCH':
    setup_compositor(enable_bloom=USE_BLOOM)

# ---------------- Color Helpers ----------------
def hexc(h, a=1.0):
    if isinstance(h, (tuple, list)):
        if len(h) == 4:
            return tuple(float(v) for v in h)
        return (float(h[0]), float(h[1]), float(h[2]), float(a))
    h = h.lstrip('#')
    c = [int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c) + (a,)

def scale_hex(h, k):
    r, g, b, a = hexc(h)
    return (max(0.0, r * k), max(0.0, g * k), max(0.0, b * k), a)

# ---------------- Hybrid World Sky (Nishita + Artistic Gradient) ----------------
W = bpy.data.worlds.new('W')
S.world = W
W.use_nodes = True
_wnt = W.node_tree
_wnt.nodes.clear()

_w_out = _wnt.nodes.new('ShaderNodeOutputWorld')
_w_tc = _wnt.nodes.new('ShaderNodeTexCoord')
_w_sep = _wnt.nodes.new('ShaderNodeSeparateXYZ')
_w_mapz = _wnt.nodes.new('ShaderNodeMapRange')
_w_mapz.clamp = True
_w_mapz.inputs['From Min'].default_value = -0.02
_w_mapz.inputs['From Max'].default_value = 0.62
_w_ramp = _wnt.nodes.new('ShaderNodeValToRGB')
_w_ramp.color_ramp.interpolation = 'B_SPLINE'
# Default morning crisp sky stops (updated dynamically per preset)
_w_ramp.color_ramp.elements[0].position = 0.0
_w_ramp.color_ramp.elements[0].color = hexc('#f3ead8')
_w_ramp.color_ramp.elements[1].position = 1.0
_w_ramp.color_ramp.elements[1].color = hexc('#2c76c7')
_e_mid = _w_ramp.color_ramp.elements.new(0.28)
_e_mid.color = hexc('#92c7ed')
_e_mid2 = _w_ramp.color_ramp.elements.new(0.60)
_e_mid2.color = hexc('#4f9ae0')

_w_sky = _wnt.nodes.new('ShaderNodeTexSky')
_w_sky.sky_type = 'NISHITA'
_w_sky.sun_disc = False
_w_sky.sun_elevation = math.radians(34.0)
_w_sky.sun_rotation = math.radians(-48.0)
_w_sky.air_density = 1.15
_w_sky.dust_density = 0.85
_w_sky.ozone_density = 1.8

# Normalize Nishita high-dynamic-range output before blending with gradient stops
_w_sky_gain = _wnt.nodes.new('ShaderNodeVectorMath')
_w_sky_gain.operation = 'SCALE'
_w_sky_gain.inputs['Scale'].default_value = 0.085

_w_blend = _wnt.nodes.new('ShaderNodeMix')
_w_blend.data_type = 'RGBA'
_w_blend.clamp_factor = True
_w_blend.inputs[0].default_value = 0.45   # 0 = pure Nishita, 1 = pure gradient

# Subtle high-altitude wisp noise in the sky dome so the sky is never flat
_w_wisp_map = _wnt.nodes.new('ShaderNodeMapping')
_w_wisp_map.inputs['Scale'].default_value = (2.2, 2.2, 10.0)
_w_wisp_noise = _wnt.nodes.new('ShaderNodeTexNoise')
_w_wisp_noise.inputs['Scale'].default_value = 2.6
_w_wisp_noise.inputs['Detail'].default_value = 5.0
_w_wisp_noise.inputs['Roughness'].default_value = 0.58
_w_wisp_rng = _wnt.nodes.new('ShaderNodeMapRange')
_w_wisp_rng.clamp = True
_w_wisp_rng.inputs['From Min'].default_value = 0.56
_w_wisp_rng.inputs['From Max'].default_value = 0.84
_w_wisp_rng.inputs['To Min'].default_value = 0.0
_w_wisp_rng.inputs['To Max'].default_value = 0.14
_w_wisp_mix = _wnt.nodes.new('ShaderNodeMix')
_w_wisp_mix.data_type = 'RGBA'
_w_wisp_mix.clamp_factor = True
_w_wisp_mix.inputs[7].default_value = hexc('#fff9f0')

# Split camera-visible sky vs GI / reflection ambient light
_w_bg_cam = _wnt.nodes.new('ShaderNodeBackground')
_w_bg_cam.inputs[1].default_value = 1.15
_w_bg_gi = _wnt.nodes.new('ShaderNodeBackground')
_w_bg_gi.inputs[1].default_value = 0.55
_w_lp = _wnt.nodes.new('ShaderNodeLightPath')
_w_cam_or_gloss = _wnt.nodes.new('ShaderNodeMath')
_w_cam_or_gloss.operation = 'MAXIMUM'
_w_sh_mix = _wnt.nodes.new('ShaderNodeMixShader')

# Legacy solid background override node (kept compatible with 4-tuple SET_LOOK)
bg = _wnt.nodes.new('ShaderNodeBackground')
bg.inputs[0].default_value = hexc('#bcd3e6')
bg.inputs[1].default_value = 0.65
_w_mode_mix = _wnt.nodes.new('ShaderNodeMixShader')
_w_mode_mix.inputs[0].default_value = 0.0   # 0 = procedural Nishita/gradient sky, 1 = legacy solid bg

_wnt.links.new(_w_tc.outputs['Generated'], _w_sep.inputs['Vector'])
_wnt.links.new(_w_sep.outputs['Z'], _w_mapz.inputs['Value'])
_wnt.links.new(_w_mapz.outputs['Result'], _w_ramp.inputs['Fac'])
_wnt.links.new(_w_sky.outputs['Color'], _w_sky_gain.inputs[0])
_wnt.links.new(_w_sky_gain.outputs['Vector'], _w_blend.inputs[6])
_wnt.links.new(_w_ramp.outputs['Color'], _w_blend.inputs[7])

_wnt.links.new(_w_tc.outputs['Generated'], _w_wisp_map.inputs['Vector'])
_wnt.links.new(_w_wisp_map.outputs['Vector'], _w_wisp_noise.inputs['Vector'])
_wnt.links.new(_w_wisp_noise.outputs['Fac'], _w_wisp_rng.inputs['Value'])
_wnt.links.new(_w_wisp_rng.outputs['Result'], _w_wisp_mix.inputs[0])
_wnt.links.new(_w_blend.outputs[2], _w_wisp_mix.inputs[6])

_wnt.links.new(_w_wisp_mix.outputs[2], _w_bg_cam.inputs[0])
_wnt.links.new(_w_blend.outputs[2], _w_bg_gi.inputs[0])
_wnt.links.new(_w_lp.outputs['Is Camera Ray'], _w_cam_or_gloss.inputs[0])
_wnt.links.new(_w_lp.outputs['Is Glossy Ray'], _w_cam_or_gloss.inputs[1])
_wnt.links.new(_w_cam_or_gloss.outputs['Value'], _w_sh_mix.inputs[0])
_wnt.links.new(_w_bg_gi.outputs[0], _w_sh_mix.inputs[1])
_wnt.links.new(_w_bg_cam.outputs[0], _w_sh_mix.inputs[2])

_wnt.links.new(_w_sh_mix.outputs[0], _w_mode_mix.inputs[1])
_wnt.links.new(bg.outputs[0], _w_mode_mix.inputs[2])
_wnt.links.new(_w_mode_mix.outputs[0], _w_out.inputs['Surface'])

WORLD_NODES = {
    'sky': _w_sky,
    'sky_gain': _w_sky_gain,
    'ramp': _w_ramp,
    'mapz': _w_mapz,
    'blend': _w_blend,
    'wisp_rng': _w_wisp_rng,
    'wisp_mix': _w_wisp_mix,
    'bg_cam': _w_bg_cam,
    'bg_gi': _w_bg_gi,
    'mode_mix': _w_mode_mix,
}

def set_world_sky(
    stops,
    nishita_elev=34.0,
    nishita_rot=-48.0,
    air=1.15,
    dust=0.85,
    ozone=1.8,
    nishita_scale=0.085,
    gradient_mix=0.55,
    cam_strength=1.15,
    gi_strength=0.48,
    wisp_strength=0.14,
    wisp_col='#fff8ef',
    z_max=0.58,
):
    """Configure the hybrid Nishita + artistic gradient sky dome."""
    WORLD_NODES['mode_mix'].inputs[0].default_value = 0.0
    sky = WORLD_NODES['sky']
    sky.sun_elevation = math.radians(nishita_elev)
    sky.sun_rotation = math.radians(nishita_rot)
    sky.air_density = air
    sky.dust_density = dust
    sky.ozone_density = ozone
    WORLD_NODES['sky_gain'].inputs['Scale'].default_value = nishita_scale
    WORLD_NODES['blend'].inputs[0].default_value = gradient_mix
    WORLD_NODES['bg_cam'].inputs[1].default_value = cam_strength
    WORLD_NODES['bg_gi'].inputs[1].default_value = gi_strength
    WORLD_NODES['wisp_rng'].inputs['To Max'].default_value = wisp_strength
    WORLD_NODES['wisp_mix'].inputs[7].default_value = hexc(wisp_col)
    WORLD_NODES['mapz'].inputs['From Max'].default_value = z_max

    cr = WORLD_NODES['ramp'].color_ramp
    while len(cr.elements) > 2:
        cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = stops[0][0]
    cr.elements[0].color = hexc(stops[0][1])
    cr.elements[1].position = stops[-1][0]
    cr.elements[1].color = hexc(stops[-1][1])
    for pos, col in stops[1:-1]:
        el = cr.elements.new(pos)
        el.color = hexc(col)

def set_legacy_world(hex_col, strength):
    """Fallback solid background for legacy 4-tuple SET_LOOK entries."""
    WORLD_NODES['mode_mix'].inputs[0].default_value = 1.0
    bg.inputs[0].default_value = hexc(hex_col)
    bg.inputs[1].default_value = strength

# ---------------- Lighting Mood Presets ----------------
LIGHTING_PRESETS = {
    'morning_crisp': {
        'sky_stops': [(0.00, '#f7f0e0'), (0.34, '#c7e6fa'), (0.62, '#6cb2eb'), (1.00, '#2a72c9')],
        'nishita_elev': 34.0, 'nishita_rot': -46.0, 'air': 1.10, 'dust': 0.75, 'ozone': 1.9,
        'nishita_scale': 0.085, 'gradient_mix': 0.66, 'cam_strength': 1.28, 'gi_strength': 0.42,
        'wisp_strength': 0.18, 'wisp_col': '#ffffff', 'z_max': 0.62,
        'sun_energy': 4.4, 'sun_color': (1.0, 0.95, 0.86), 'sun_angle': 0.028,
        'sun_elev': 33.0, 'sun_azim': -46.0,
        'fill_energy': 65.0, 'fill_color': (0.72, 0.86, 1.0), 'fill_offset': (7.5, 5.5, 6.5), 'fill_size': 8.0,
        'rim_energy': 18.0, 'rim_color': (0.86, 0.94, 1.0), 'rim_offset': (4.0, 6.0, -7.0), 'rim_size': 6.0,
        'practical_scale': 0.18, 'headlight_scale': 0.08, 'window_glow_scale': 0.22,
        'glass_sky_col': '#9fd2f5', 'glass_sky_boost': 0.34,
        'cloud_col': '#ffffff', 'cloud_tint': '#c2d8f0', 'cloud_emit': 0.12,
        'exposure': 0.02, 'glare_threshold': 1.75, 'glare_mix': -0.45, 'glare_size': 7,
        'lift': (0.99, 1.00, 1.015), 'gamma': (1.00, 1.00, 1.00), 'gain': (1.02, 1.00, 0.98),
        'card_lit_mix': 0.22, 'card_emit_gain': 1.06, 'card_tint': (1.0, 0.995, 0.985),
    },
    'golden_hour': {
        'sky_stops': [(0.00, '#ffd073'), (0.34, '#ffa259'), (0.56, '#e07569'), (0.78, '#7a4278'), (1.00, '#2d1c50')],
        'nishita_elev': 8.5, 'nishita_rot': -56.0, 'air': 1.6, 'dust': 2.8, 'ozone': 2.4,
        'nishita_scale': 0.075, 'gradient_mix': 0.84, 'cam_strength': 1.38, 'gi_strength': 0.24,
        'wisp_strength': 0.22, 'wisp_col': '#ffd8a3', 'z_max': 0.60,
        'sun_energy': 5.8, 'sun_color': (1.0, 0.56, 0.24), 'sun_angle': 0.036,
        'sun_elev': 17.5, 'sun_azim': -52.0,
        'fill_energy': 38.0, 'fill_color': (0.48, 0.46, 0.88), 'fill_offset': (8.0, 5.0, 6.0), 'fill_size': 9.0,
        'rim_energy': 54.0, 'rim_color': (1.0, 0.68, 0.35), 'rim_offset': (-7.0, 4.0, -5.0), 'rim_size': 5.0,
        'practical_scale': 1.45, 'headlight_scale': 1.35, 'window_glow_scale': 1.55,
        'glass_sky_col': '#f59c6c', 'glass_sky_boost': 0.46,
        'cloud_col': '#ffd2a6', 'cloud_tint': '#744b7d', 'cloud_emit': 0.32,
        'exposure': 0.00, 'glare_threshold': 1.18, 'glare_mix': -0.16, 'glare_size': 8,
        'lift': (0.98, 0.97, 1.035), 'gamma': (1.015, 0.99, 0.985), 'gain': (1.06, 0.98, 0.91),
        'card_lit_mix': 0.26, 'card_emit_gain': 1.05, 'card_tint': (1.0, 0.95, 0.88),
    },
    'moody_interior': {
        'sky_stops': [(0.00, '#1e2740'), (0.40, '#141a2e'), (1.00, '#0a0e1a')],
        'nishita_elev': -2.0, 'nishita_rot': 48.0, 'air': 1.2, 'dust': 1.0, 'ozone': 2.0,
        'nishita_scale': 0.02, 'gradient_mix': 0.95, 'cam_strength': 0.42, 'gi_strength': 0.10,
        'wisp_strength': 0.04, 'wisp_col': '#3c4e78', 'z_max': 0.55,
        'sun_energy': 0.45, 'sun_color': (0.56, 0.72, 1.0), 'sun_angle': 0.052,
        'sun_elev': 26.0, 'sun_azim': 52.0,
        'fill_energy': 14.0, 'fill_color': (0.38, 0.50, 0.82), 'fill_offset': (-5.0, 3.5, 5.5), 'fill_size': 5.0,
        'rim_energy': 95.0, 'rim_color': (0.52, 0.78, 1.0), 'rim_offset': (4.2, 3.2, -3.6), 'rim_size': 3.2,
        'practical_scale': 1.65, 'headlight_scale': 1.0, 'window_glow_scale': 1.5,
        'glass_sky_col': '#38527d', 'glass_sky_boost': 0.25,
        'cloud_col': '#4a5875', 'cloud_tint': '#1a2030', 'cloud_emit': 0.04,
        'exposure': 0.18, 'glare_threshold': 1.15, 'glare_mix': -0.20, 'glare_size': 7,
        'lift': (0.96, 0.985, 1.03), 'gamma': (1.00, 0.995, 1.00), 'gain': (1.05, 0.99, 0.94),
        'card_lit_mix': 0.30, 'card_emit_gain': 1.02, 'card_tint': (0.99, 0.97, 0.95),
    },
}

# ---------------- Procedural PBR Shader Node Helpers ----------------
MATS = {}
GLASS_REFLECT_NODES = []   # updated by lighting presets so glass reflects sky mood crisply
CLOUD_MAT_NODES = []       # updated by lighting presets so 3D clouds match morning/golden/night sky
PRACTICAL_EMIT = []        # list of (emission_strength_socket, base_strength, kind)
PRACTICAL_LIGHTS = []      # list of (light_data, base_energy, kind)

def register_practical_emit(socket, base_strength, kind='lamp'):
    PRACTICAL_EMIT.append((socket, float(base_strength), kind))

def register_practical_light(light_data, base_energy, kind='lamp'):
    PRACTICAL_LIGHTS.append((light_data, float(base_energy), kind))

def _mix_rgba(nt, fac, a, b, blend='MIX', clamp_fac=True, clamp_res=False):
    mx = nt.nodes.new('ShaderNodeMix')
    mx.data_type = 'RGBA'
    mx.blend_type = blend
    mx.clamp_factor = clamp_fac
    mx.clamp_result = clamp_res
    if isinstance(fac, (int, float)):
        mx.inputs[0].default_value = float(fac)
    else:
        nt.links.new(fac, mx.inputs[0])
    if isinstance(a, (tuple, list)):
        mx.inputs[6].default_value = a
    elif isinstance(a, str):
        mx.inputs[6].default_value = hexc(a)
    else:
        nt.links.new(a, mx.inputs[6])
    if isinstance(b, (tuple, list)):
        mx.inputs[7].default_value = b
    elif isinstance(b, str):
        mx.inputs[7].default_value = hexc(b)
    else:
        nt.links.new(b, mx.inputs[7])
    return mx.outputs[2]

def _mix_val(nt, fac, a, b, clamp_fac=True):
    mx = nt.nodes.new('ShaderNodeMix')
    mx.data_type = 'FLOAT'
    mx.clamp_factor = clamp_fac
    if isinstance(fac, (int, float)):
        mx.inputs[0].default_value = float(fac)
    else:
        nt.links.new(fac, mx.inputs[0])
    if isinstance(a, (int, float)):
        mx.inputs[2].default_value = float(a)
    else:
        nt.links.new(a, mx.inputs[2])
    if isinstance(b, (int, float)):
        mx.inputs[3].default_value = float(b)
    else:
        nt.links.new(b, mx.inputs[3])
    return mx.outputs[0]

def _math(nt, op, a, b=None, clamp=False):
    n = nt.nodes.new('ShaderNodeMath')
    n.operation = op
    n.use_clamp = clamp
    if isinstance(a, (int, float)):
        n.inputs[0].default_value = float(a)
    else:
        nt.links.new(a, n.inputs[0])
    if b is not None:
        if isinstance(b, (int, float)):
            n.inputs[1].default_value = float(b)
        else:
            nt.links.new(b, n.inputs[1])
    return n.outputs[0]

def _range(nt, val, fmin=0.0, fmax=1.0, tmin=0.0, tmax=1.0, clamp=True):
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.clamp = clamp
    mr.inputs['From Min'].default_value = float(fmin)
    mr.inputs['From Max'].default_value = float(fmax)
    mr.inputs['To Min'].default_value = float(tmin)
    mr.inputs['To Max'].default_value = float(tmax)
    nt.links.new(val, mr.inputs['Value'])
    return mr.outputs['Result']

def _bump(nt, height, strength=0.35, dist=0.015, prev_normal=None):
    bp = nt.nodes.new('ShaderNodeBump')
    bp.inputs['Strength'].default_value = float(strength)
    bp.inputs['Distance'].default_value = float(dist)
    nt.links.new(height, bp.inputs['Height'])
    if prev_normal is not None:
        nt.links.new(prev_normal, bp.inputs['Normal'])
    return bp.outputs['Normal']

def _inject_ao(nt, color_out, bsdf_base_input, dist=0.55, strength=0.72, samples=4, floor_val=0.16):
    """Multiply ShaderNodeAmbientOcclusion into Base Color for grounded contact shadows."""
    if strength <= 0.0 or dist <= 0.0:
        if isinstance(color_out, (tuple, list)):
            bsdf_base_input.default_value = color_out
        else:
            nt.links.new(color_out, bsdf_base_input)
        return
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion')
    ao.samples = int(samples)
    ao.inputs['Distance'].default_value = float(dist)
    # Tighten contact shadow curve so crevices go richly dark while flat sunlit areas stay clean
    ao_pow = _math(nt, 'POWER', ao.outputs['AO'], 1.45, clamp=True)
    ao_shaped = _range(nt, ao_pow, 0.0, 0.96, floor_val, 1.0, clamp=True)
    comb = nt.nodes.new('ShaderNodeCombineColor')
    nt.links.new(ao_shaped, comb.inputs[0])
    nt.links.new(ao_shaped, comb.inputs[1])
    nt.links.new(ao_shaped, comb.inputs[2])
    out = _mix_rgba(nt, strength, color_out, comb.outputs[0], blend='MULTIPLY', clamp_fac=True, clamp_res=True)
    nt.links.new(out, bsdf_base_input)

def _coords_3d(nt, world_space=True):
    if world_space:
        g = nt.nodes.new('ShaderNodeNewGeometry')
        return g.outputs['Position'], g.outputs['Normal']
    tc = nt.nodes.new('ShaderNodeTexCoord')
    g = nt.nodes.new('ShaderNodeNewGeometry')
    return tc.outputs['Object'], g.outputs['Normal']

def _wall_uv(nt, world_space=True):
    """Triplanar-style 2D wall coordinates: wraps bricks horizontally around all 4 vertical walls without stretching."""
    pos, nrm = _coords_3d(nt, world_space=world_space)
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(pos, sp.inputs['Vector'])
    sn = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(nrm, sn.inputs['Vector'])
    ax = _math(nt, 'ABSOLUTE', sn.outputs['X'])
    ay = _math(nt, 'ABSOLUTE', sn.outputs['Y'])
    side = _math(nt, 'GREATER_THAN', ax, ay)
    if world_space:
        # Blender world Z-up: front/back wall uses (X, Z), side wall uses (Y, Z)
        u = _mix_val(nt, side, sp.outputs['X'], sp.outputs['Y'])
        v = sp.outputs['Z']
    else:
        # Local three.js Y-up: front/back wall uses (X, Y), side wall uses (Z, Y)
        u = _mix_val(nt, side, sp.outputs['X'], sp.outputs['Z'])
        v = sp.outputs['Y']
    cb = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(u, cb.inputs['X'])
    nt.links.new(v, cb.inputs['Y'])
    cb.inputs['Z'].default_value = 0.0
    return cb.outputs['Vector'], pos

def _ground_uv(nt, world_space=True, rot_deg=0.0):
    """Horizontal ground coordinates in real-world meters."""
    pos, _ = _coords_3d(nt, world_space=world_space)
    sp = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(pos, sp.inputs['Vector'])
    cb = nt.nodes.new('ShaderNodeCombineXYZ')
    if world_space:
        nt.links.new(sp.outputs['X'], cb.inputs['X'])
        nt.links.new(sp.outputs['Y'], cb.inputs['Y'])
    else:
        nt.links.new(sp.outputs['X'], cb.inputs['X'])
        nt.links.new(sp.outputs['Z'], cb.inputs['Y'])
    vec = cb.outputs['Vector']
    if abs(rot_deg) > 1e-4:
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Rotation'].default_value = (0.0, 0.0, math.radians(rot_deg))
        nt.links.new(vec, mp.inputs['Vector'])
        vec = mp.outputs['Vector']
    return vec, pos

def _herringbone_pattern(nt, vec_in, scale=6.2, mortar=0.075):
    """Exact procedural 2:1 interlocking herringbone brick tiling via d = (floor(u) + floor(v)) mod 4.
    Returns (mortar_mask [0=brick, 1=mortar], brick_rand [0..1 per brick], bevel_height [0..1]).
    """
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, 1.0)
    nt.links.new(vec_in, mp.inputs['Vector'])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(mp.outputs['Vector'], sep.inputs['Vector'])
    u, v = sep.outputs['X'], sep.outputs['Y']
    ix = _math(nt, 'FLOOR', u)
    iy = _math(nt, 'FLOOR', v)
    fx = _math(nt, 'FRACT', u)
    fy = _math(nt, 'FRACT', v)

    # Positive modulo 4: fract((ix + iy) * 0.25) * 4 -> exact {0, 1, 2, 3}
    s_xy = _math(nt, 'ADD', ix, iy)
    q = _math(nt, 'FRACT', _math(nt, 'MULTIPLY', s_xy, 0.25))
    d = _math(nt, 'ROUND', _math(nt, 'MULTIPLY', q, 4.0))
    d = _math(nt, 'MODULO', d, 4.0)

    is0 = _math(nt, 'COMPARE', d, 0.0); is0.node.inputs[2].default_value = 0.25   # H_L (open right)
    is1 = _math(nt, 'COMPARE', d, 1.0); is1.node.inputs[2].default_value = 0.25   # H_R (open left)
    is2 = _math(nt, 'COMPARE', d, 2.0); is2.node.inputs[2].default_value = 0.25   # V_B (open top)
    is3 = _math(nt, 'COMPARE', d, 3.0); is3.node.inputs[2].default_value = 0.25   # V_T (open bottom)

    # Distance to each brick boundary (set to 1.0 on the shared interior edge of each 2x1 pair)
    d_left = _mix_val(nt, is1, fx, 1.0)
    d_right = _mix_val(nt, is0, _math(nt, 'SUBTRACT', 1.0, fx), 1.0)
    d_bot = _mix_val(nt, is3, fy, 1.0)
    d_top = _mix_val(nt, is2, _math(nt, 'SUBTRACT', 1.0, fy), 1.0)
    edge_d = _math(nt, 'MINIMUM', _math(nt, 'MINIMUM', d_left, d_right), _math(nt, 'MINIMUM', d_bot, d_top))

    # Smooth beveled brick edge height (0 inside mortar groove, 1 across brick crown)
    height = _range(nt, edge_d, mortar * 0.55, mortar * 1.55, 0.0, 1.0, clamp=True)
    mortar_mask = _range(nt, edge_d, mortar * 0.55, mortar * 1.15, 1.0, 0.0, clamp=True)

    # Shared integer Brick ID per 2x1 brick pair -> WhiteNoise for per-brick color/roughness
    bx = _math(nt, 'SUBTRACT', ix, is1)
    by = _math(nt, 'SUBTRACT', iy, is3)
    idv = nt.nodes.new('ShaderNodeCombineXYZ')
    nt.links.new(bx, idv.inputs['X'])
    nt.links.new(by, idv.inputs['Y'])
    idv.inputs['Z'].default_value = 0.37
    wn = nt.nodes.new('ShaderNodeTexWhiteNoise')
    wn.noise_dimensions = '3D'
    nt.links.new(idv.outputs['Vector'], wn.inputs['Vector'])
    return mortar_mask, wn.outputs['Value'], height

# ---------------- PBR Procedural Material Library ----------------
def mat_brick_wall(
    col1='#9c4834',
    col2='#6e3123',
    mortar='#c4bab0',
    scale=1.9,
    brick_w=0.46,
    row_h=0.17,
    mortar_size=0.018,
    bump=0.58,
    ao_dist=0.65,
    ao_strength=0.72,
    rough_min=0.66,
    rough_max=0.88,
    weathering=0.24,
    world_space=True,
    seed=0.0,
):
    """Procedural PBR brick wall: TexBrick + micro-grain noise + mortar bump + weathering + AO."""
    key = ('brick_w', col1, col2, mortar, scale, brick_w, row_h, mortar_size, bump, ao_dist, ao_strength, rough_min, rough_max, weathering, world_space, seed)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(f'pbr_brick_{col1}')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']

    uv2, pos3 = _wall_uv(nt, world_space=world_space)
    if seed != 0.0:
        mp_s = nt.nodes.new('ShaderNodeMapping')
        mp_s.inputs['Location'].default_value = (seed * 3.17, seed * 1.91, 0.0)
        nt.links.new(uv2, mp_s.inputs['Vector'])
        uv2 = mp_s.outputs['Vector']

    # Subtle irregular wobble so mortar joints feel hand-laid rather than sterile CAD lines
    wob = nt.nodes.new('ShaderNodeTexNoise')
    wob.inputs['Scale'].default_value = 9.0
    wob.inputs['Detail'].default_value = 3.0
    nt.links.new(pos3, wob.inputs['Vector'])
    vm = nt.nodes.new('ShaderNodeMix')
    vm.data_type = 'VECTOR'
    vm.inputs[0].default_value = 0.014
    nt.links.new(uv2, vm.inputs[4])
    nt.links.new(wob.outputs['Color'], vm.inputs[5])
    uv_wob = vm.outputs[1]

    brk = nt.nodes.new('ShaderNodeTexBrick')
    brk.offset = 0.5
    brk.offset_frequency = 2
    brk.squash = 1.0
    brk.inputs['Color1'].default_value = hexc(col1)
    brk.inputs['Color2'].default_value = hexc(col2)
    brk.inputs['Mortar'].default_value = hexc(mortar)
    brk.inputs['Scale'].default_value = scale
    brk.inputs['Mortar Size'].default_value = mortar_size
    brk.inputs['Mortar Smooth'].default_value = 0.22
    brk.inputs['Bias'].default_value = 0.05
    brk.inputs['Brick Width'].default_value = brick_w
    brk.inputs['Row Height'].default_value = row_h
    nt.links.new(uv_wob, brk.inputs['Vector'])

    # Micro clay grain & macro facade weathering
    micro = nt.nodes.new('ShaderNodeTexNoise')
    micro.inputs['Scale'].default_value = 38.0
    micro.inputs['Detail'].default_value = 8.0
    micro.inputs['Roughness'].default_value = 0.68
    nt.links.new(pos3, micro.inputs['Vector'])

    macro = nt.nodes.new('ShaderNodeTexNoise')
    macro.inputs['Scale'].default_value = 0.85
    macro.inputs['Detail'].default_value = 4.0
    macro.inputs['Roughness'].default_value = 0.55
    nt.links.new(pos3, macro.inputs['Vector'])

    # Subtle darkening streaks + micro-speckle on brick color
    c_grain = _mix_rgba(nt, 0.22, brk.outputs['Color'], _mix_rgba(nt, micro.outputs['Fac'], scale_hex(col2, 0.68), scale_hex(col1, 1.18)), blend='MULTIPLY')
    c_weath = _mix_rgba(nt, weathering, c_grain, _mix_rgba(nt, macro.outputs['Fac'], '#5b524b', '#f2ece4'), blend='MULTIPLY')
    # Subtle lower-wall splash darkening (near world Z=0..0.65)
    spz = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(pos3, spz.inputs['Vector'])
    damp = _range(nt, spz.outputs['Z'], 0.05, 0.72, 0.74, 1.0, clamp=True)
    damp_c = nt.nodes.new('ShaderNodeCombineColor')
    nt.links.new(damp, damp_c.inputs[0]); nt.links.new(damp, damp_c.inputs[1]); nt.links.new(damp, damp_c.inputs[2])
    c_final = _mix_rgba(nt, 0.55, c_weath, damp_c.outputs[0], blend='MULTIPLY')

    _inject_ao(nt, c_final, bsdf.inputs['Base Color'], dist=ao_dist, strength=ao_strength)

    # Roughness: 0.65-0.88 (bricks subtly varied, mortar slightly rougher)
    r_brick = _range(nt, micro.outputs['Fac'], 0.2, 0.8, rough_min, min(rough_max, rough_min + 0.14))
    r_out = _mix_val(nt, brk.outputs['Fac'], r_brick, rough_max)
    nt.links.new(r_out, bsdf.inputs['Roughness'])
    bsdf.inputs['Specular IOR Level'].default_value = 0.36

    # Chained bump: deep recessed mortar + clay micro-grain face texture
    brick_height = _math(nt, 'SUBTRACT', 1.0, brk.outputs['Fac'], clamp=True)
    n1 = _bump(nt, brick_height, strength=bump, dist=0.018)
    n2 = _bump(nt, micro.outputs['Fac'], strength=bump * 0.42, dist=0.006, prev_normal=n1)
    nt.links.new(n2, bsdf.inputs['Normal'])

    MATS[key] = m
    return m

def mat_brick_paver(
    col1='#a85b44',
    col2='#7d4232',
    col3='#c27c5c',
    mortar='#544f48',
    scale=4.6,
    pattern='herringbone',
    mortar_size=0.068,
    bump=0.48,
    ao_dist=0.55,
    ao_strength=0.76,
    rough_min=0.65,
    rough_max=0.88,
    rot_deg=45.0,
    world_space=True,
):
    """Procedural PBR brick paver sidewalk (true interlocking herringbone or TexBrick running bond) with AO."""
    key = ('brick_p', col1, col2, col3, mortar, scale, pattern, mortar_size, bump, ao_dist, ao_strength, rough_min, rough_max, rot_deg, world_space)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(f'pbr_paver_{pattern}_{col1}')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']

    uv2, pos3 = _ground_uv(nt, world_space=world_space, rot_deg=rot_deg if pattern == 'herringbone' else 0.0)

    # Fine surface stone grit & macro foot-traffic wear
    micro = nt.nodes.new('ShaderNodeTexNoise')
    micro.inputs['Scale'].default_value = 46.0
    micro.inputs['Detail'].default_value = 8.0
    micro.inputs['Roughness'].default_value = 0.72
    nt.links.new(pos3, micro.inputs['Vector'])

    macro = nt.nodes.new('ShaderNodeTexNoise')
    macro.inputs['Scale'].default_value = 0.65
    macro.inputs['Detail'].default_value = 4.0
    macro.inputs['Roughness'].default_value = 0.58
    nt.links.new(pos3, macro.inputs['Vector'])

    if pattern == 'herringbone':
        mortar_mask, brand, bheight = _herringbone_pattern(nt, uv2, scale=scale, mortar=mortar_size)
        cr = nt.nodes.new('ShaderNodeValToRGB')
        cr.color_ramp.elements[0].position = 0.08
        cr.color_ramp.elements[0].color = hexc(col2)
        cr.color_ramp.elements[1].position = 0.92
        cr.color_ramp.elements[1].color = hexc(col3)
        mid = cr.color_ramp.elements.new(0.52)
        mid.color = hexc(col1)
        nt.links.new(brand, cr.inputs['Fac'])
        base_c = _mix_rgba(nt, mortar_mask, cr.outputs['Color'], mortar)
        # Tiny per-brick height lip so low sun catches individual paver edges
        h_var = _math(nt, 'MULTIPLY', bheight, _range(nt, brand, 0.0, 1.0, 0.78, 1.0))
        r_var = _range(nt, brand, 0.0, 1.0, rough_min, min(rough_max - 0.04, rough_min + 0.14))
    else:
        brk = nt.nodes.new('ShaderNodeTexBrick')
        brk.offset = 0.5
        brk.inputs['Color1'].default_value = hexc(col1)
        brk.inputs['Color2'].default_value = hexc(col2)
        brk.inputs['Mortar'].default_value = hexc(mortar)
        brk.inputs['Scale'].default_value = scale * 0.5
        brk.inputs['Mortar Size'].default_value = mortar_size * 0.4
        brk.inputs['Mortar Smooth'].default_value = 0.25
        brk.inputs['Brick Width'].default_value = 0.42
        brk.inputs['Row Height'].default_value = 0.21
        nt.links.new(uv2, brk.inputs['Vector'])
        mortar_mask = brk.outputs['Fac']
        base_c = brk.outputs['Color']
        h_var = _math(nt, 'SUBTRACT', 1.0, mortar_mask, clamp=True)
        r_var = _range(nt, micro.outputs['Fac'], 0.2, 0.8, rough_min, rough_max - 0.04)

    # Blend micro-grain grit and macro weathered foot-traffic variation
    c_grit = _mix_rgba(nt, 0.24, base_c, _mix_rgba(nt, micro.outputs['Fac'], '#8b8176', '#ffffff'), blend='MULTIPLY')
    c_wear = _mix_rgba(nt, 0.22, c_grit, _mix_rgba(nt, macro.outputs['Fac'], '#786e65', '#f5efe8'), blend='MULTIPLY')
    _inject_ao(nt, c_wear, bsdf.inputs['Base Color'], dist=ao_dist, strength=ao_strength)

    r_micro = _mix_val(nt, 0.35, r_var, _range(nt, micro.outputs['Fac'], 0.2, 0.8, rough_min, rough_max))
    r_final = _mix_val(nt, mortar_mask, r_micro, rough_max)
    nt.links.new(r_final, bsdf.inputs['Roughness'])
    bsdf.inputs['Specular IOR Level'].default_value = 0.40

    n1 = _bump(nt, h_var, strength=bump, dist=0.014)
    n2 = _bump(nt, micro.outputs['Fac'], strength=bump * 0.38, dist=0.004, prev_normal=n1)
    nt.links.new(n2, bsdf.inputs['Normal'])

    MATS[key] = m
    return m

def mat_asphalt(
    col='#2f3238',
    col_worn='#484b52',
    scale=1.0,
    bump=0.45,
    ao_dist=0.78,
    ao_strength=0.80,
    rough_min=0.76,
    rough_max=0.92,
    aggregate_scale=46.0,
    world_space=True,
):
    """Procedural weathered PBR asphalt road with multi-scale tar/aggregate bump and deep tire/curb AO."""
    key = ('asph', col, col_worn, scale, bump, ao_dist, ao_strength, rough_min, rough_max, aggregate_scale, world_space)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(f'pbr_asphalt_{col}')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']

    pos3, _ = _coords_3d(nt, world_space=world_space)
    macro = nt.nodes.new('ShaderNodeTexNoise')
    macro.inputs['Scale'].default_value = 0.45 * scale
    macro.inputs['Detail'].default_value = 5.0
    macro.inputs['Roughness'].default_value = 0.62
    nt.links.new(pos3, macro.inputs['Vector'])

    mid = nt.nodes.new('ShaderNodeTexNoise')
    mid.inputs['Scale'].default_value = 9.5 * scale
    mid.inputs['Detail'].default_value = 7.0
    mid.inputs['Roughness'].default_value = 0.72
    nt.links.new(pos3, mid.inputs['Vector'])

    grit = nt.nodes.new('ShaderNodeTexNoise')
    grit.inputs['Scale'].default_value = 26.0 * scale
    grit.inputs['Detail'].default_value = 10.0
    grit.inputs['Roughness'].default_value = 0.80
    nt.links.new(pos3, grit.inputs['Vector'])

    speck = nt.nodes.new('ShaderNodeTexVoronoi')
    speck.inputs['Scale'].default_value = 38.0 * scale
    nt.links.new(pos3, speck.inputs['Vector'])
    fleck = _range(nt, speck.outputs['Distance'], 0.0, 0.34, 1.0, 0.0, clamp=True)

    c1 = _mix_rgba(nt, _range(nt, macro.outputs['Fac'], 0.28, 0.72, 0.0, 1.0), col, col_worn)
    c2 = _mix_rgba(nt, 0.36, c1, _mix_rgba(nt, mid.outputs['Fac'], '#1e2026', '#656970'))
    c3 = _mix_rgba(nt, _math(nt, 'MULTIPLY', fleck, 0.24), c2, '#9c988e')
    _inject_ao(nt, c3, bsdf.inputs['Base Color'], dist=ao_dist, strength=ao_strength, floor_val=0.08)

    r_mac = _range(nt, macro.outputs['Fac'], 0.25, 0.78, rough_min, rough_max)
    r_out = _mix_val(nt, 0.35, r_mac, _range(nt, grit.outputs['Fac'], 0.2, 0.8, rough_min, rough_max))
    nt.links.new(r_out, bsdf.inputs['Roughness'])
    bsdf.inputs['Specular IOR Level'].default_value = 0.42

    n1 = _bump(nt, mid.outputs['Fac'], strength=bump * 0.55, dist=0.018)
    n2 = _bump(nt, grit.outputs['Fac'], strength=bump * 1.15, dist=0.008, prev_normal=n1)
    nt.links.new(n2, bsdf.inputs['Normal'])

    MATS[key] = m
    return m

def mat_concrete(
    col='#bdb6a8',
    col_dark='#8d8578',
    scale=1.0,
    bump=0.32,
    ao_dist=0.58,
    ao_strength=0.74,
    rough_min=0.75,
    rough_max=0.92,
    stain=0.28,
    world_space=True,
):
    """Procedural weathered concrete/limestone for curbs, sills, lintels, cornices, and steps."""
    key = ('conc', col, col_dark, scale, bump, ao_dist, ao_strength, rough_min, rough_max, stain, world_space)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(f'pbr_conc_{col}')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']

    pos3, _ = _coords_3d(nt, world_space=world_space)
    mac = nt.nodes.new('ShaderNodeTexNoise')
    mac.inputs['Scale'].default_value = 1.6 * scale
    mac.inputs['Detail'].default_value = 6.0
    mac.inputs['Roughness'].default_value = 0.65
    nt.links.new(pos3, mac.inputs['Vector'])

    fine = nt.nodes.new('ShaderNodeTexNoise')
    fine.inputs['Scale'].default_value = 34.0 * scale
    fine.inputs['Detail'].default_value = 8.0
    fine.inputs['Roughness'].default_value = 0.72
    nt.links.new(pos3, fine.inputs['Vector'])

    c1 = _mix_rgba(nt, _range(nt, mac.outputs['Fac'], 0.25, 0.75, 0.0, 1.0), col_dark, col)
    c2 = _mix_rgba(nt, stain, c1, _mix_rgba(nt, fine.outputs['Fac'], '#807970', '#ffffff'), blend='MULTIPLY')
    _inject_ao(nt, c2, bsdf.inputs['Base Color'], dist=ao_dist, strength=ao_strength)

    r_out = _range(nt, mac.outputs['Fac'], 0.2, 0.8, rough_min, rough_max)
    nt.links.new(r_out, bsdf.inputs['Roughness'])
    bsdf.inputs['Specular IOR Level'].default_value = 0.34

    n1 = _bump(nt, mac.outputs['Fac'], strength=bump * 0.45, dist=0.010)
    n2 = _bump(nt, fine.outputs['Fac'], strength=bump, dist=0.004, prev_normal=n1)
    nt.links.new(n2, bsdf.inputs['Normal'])

    MATS[key] = m
    return m

def mat_stucco(col='#dfd3be', col_dark='#b9ab92', scale=3.5, bump=0.30, ao_dist=0.58, ao_strength=0.68, world_space=True):
    """Subtle plaster/stucco material for interior walls and decorative architectural bands."""
    return mat_concrete(col=col, col_dark=col_dark, scale=scale, bump=bump, ao_dist=ao_dist, ao_strength=ao_strength, rough_min=0.78, rough_max=0.92, stain=0.18, world_space=world_space)

def mat_car_paint(
    col='#1b758c',
    rough=0.14,
    metallic=0.38,
    coat=1.0,
    coat_rough=0.03,
    flake_scale=175.0,
    flake_strength=0.03,
    ao_dist=0.38,
    ao_strength=0.20,
):
    """Glossy clearcoat automotive paint with Coat Weight=1.0, roughness 0.12-0.22, metallic flake, and grazing shift."""
    key = ('carp', col, rough, metallic, coat, coat_rough, flake_scale, flake_strength, ao_dist, ao_strength)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(f'pbr_carpaint_{col}')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']

    tc = nt.nodes.new('ShaderNodeTexCoord')
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.30

    flake = nt.nodes.new('ShaderNodeTexVoronoi')
    flake.inputs['Scale'].default_value = flake_scale
    nt.links.new(tc.outputs['Object'], flake.inputs['Vector'])

    # Classic rich automotive flop: deeper darker tone at grazing angles, vivid lit tone facing
    c_deep = scale_hex(col, 0.56)
    c_hi = scale_hex(col, 1.14)
    c_flop = _mix_rgba(nt, lw.outputs['Facing'], c_hi, c_deep)
    c_flake = _mix_rgba(nt, _math(nt, 'MULTIPLY', flake.outputs['Distance'], flake_strength * 2.5, clamp=True), c_flop, scale_hex(col, 1.32))
    _inject_ao(nt, c_flake, bsdf.inputs['Base Color'], dist=ao_dist, strength=ao_strength, floor_val=0.35)

    bsdf.inputs['Metallic'].default_value = metallic
    r_lo = max(0.12, rough - 0.02)
    r_hi = min(0.22, rough + 0.04)
    nt.links.new(_range(nt, flake.outputs['Distance'], 0.0, 0.85, r_lo, r_hi), bsdf.inputs['Roughness'])
    bsdf.inputs['Specular IOR Level'].default_value = 0.68
    bsdf.inputs['Coat Weight'].default_value = coat
    bsdf.inputs['Coat Roughness'].default_value = coat_rough
    bsdf.inputs['Coat IOR'].default_value = 1.56

    if flake_strength > 0.0:
        n_flake = _bump(nt, flake.outputs['Distance'], strength=flake_strength * 0.25, dist=0.0006)
        nt.links.new(n_flake, bsdf.inputs['Normal'])

    MATS[key] = m
    return m

def mat_chrome(col='#ebf0f5', rough=0.08, metallic=1.0, micro_bump=0.0):
    """Mirror-bright metallic chrome trim (Metallic=1.0, Roughness=0.08)."""
    key = ('chr', col, rough, metallic, micro_bump)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(f'pbr_chrome_{col}')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = hexc(col)
    bsdf.inputs['Metallic'].default_value = metallic

    tc = nt.nodes.new('ShaderNodeTexCoord')
    ns = nt.nodes.new('ShaderNodeTexNoise')
    ns.inputs['Scale'].default_value = 48.0
    ns.inputs['Detail'].default_value = 4.0
    nt.links.new(tc.outputs['Object'], ns.inputs['Vector'])
    nt.links.new(_range(nt, ns.outputs['Fac'], 0.2, 0.8, max(0.04, rough - 0.025), rough + 0.03), bsdf.inputs['Roughness'])
    bsdf.inputs['Coat Weight'].default_value = 0.35
    bsdf.inputs['Coat Roughness'].default_value = 0.03
    if micro_bump > 0.0:
        nt.links.new(_bump(nt, ns.outputs['Fac'], strength=micro_bump, dist=0.001), bsdf.inputs['Normal'])
    MATS[key] = m
    return m

def mat_painted_metal(col='#22282e', rough=0.34, metallic=0.72, bump=0.14, ao_dist=0.40, ao_strength=0.62):
    """Cast iron / powder-coated painted metal for streetlamps, hydrants, bench frames, window mullions."""
    key = ('pmet', col, rough, metallic, bump, ao_dist, ao_strength)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(f'pbr_metal_{col}')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']

    tc = nt.nodes.new('ShaderNodeTexCoord')
    ns = nt.nodes.new('ShaderNodeTexNoise')
    ns.inputs['Scale'].default_value = 28.0
    ns.inputs['Detail'].default_value = 6.0
    ns.inputs['Roughness'].default_value = 0.65
    nt.links.new(tc.outputs['Object'], ns.inputs['Vector'])

    c = _mix_rgba(nt, _range(nt, ns.outputs['Fac'], 0.25, 0.75, 0.0, 1.0), scale_hex(col, 0.80), scale_hex(col, 1.14))
    _inject_ao(nt, c, bsdf.inputs['Base Color'], dist=ao_dist, strength=ao_strength)
    bsdf.inputs['Metallic'].default_value = metallic
    nt.links.new(_range(nt, ns.outputs['Fac'], 0.2, 0.8, max(0.14, rough - 0.09), min(0.68, rough + 0.12)), bsdf.inputs['Roughness'])
    bsdf.inputs['Coat Weight'].default_value = 0.28
    bsdf.inputs['Coat Roughness'].default_value = 0.18
    if bump > 0.0:
        nt.links.new(_bump(nt, ns.outputs['Fac'], strength=bump, dist=0.003), bsdf.inputs['Normal'])
    MATS[key] = m
    return m

def mat_rubber_tire(col='#1c1e22', rough=0.85, tread_scale=22.0, bump=0.46, ao_dist=0.40, ao_strength=0.72):
    """Matte vulcanized tire rubber (Roughness=0.85) with procedural tread bump and deep contact AO."""
    key = ('rub', col, rough, tread_scale, bump, ao_dist, ao_strength)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(f'pbr_rubber_{col}')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']

    tc = nt.nodes.new('ShaderNodeTexCoord')
    wv = nt.nodes.new('ShaderNodeTexWave')
    wv.wave_type = 'BANDS'
    wv.bands_direction = 'DIAGONAL'
    wv.wave_profile = 'SAW'
    wv.inputs['Scale'].default_value = tread_scale
    wv.inputs['Distortion'].default_value = 1.6
    wv.inputs['Detail'].default_value = 2.0
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])

    gr = nt.nodes.new('ShaderNodeTexNoise')
    gr.inputs['Scale'].default_value = 65.0
    gr.inputs['Detail'].default_value = 6.0
    gr.inputs['Roughness'].default_value = 0.72
    nt.links.new(tc.outputs['Object'], gr.inputs['Vector'])

    c = _mix_rgba(nt, _range(nt, gr.outputs['Fac'], 0.2, 0.8, 0.0, 1.0), scale_hex(col, 0.75), scale_hex(col, 1.35))
    _inject_ao(nt, c, bsdf.inputs['Base Color'], dist=ao_dist, strength=ao_strength, floor_val=0.14)
    nt.links.new(_range(nt, gr.outputs['Fac'], 0.2, 0.8, rough - 0.06, min(0.95, rough + 0.06)), bsdf.inputs['Roughness'])
    bsdf.inputs['Specular IOR Level'].default_value = 0.26

    n1 = _bump(nt, wv.outputs['Fac'], strength=bump, dist=0.008)
    n2 = _bump(nt, gr.outputs['Fac'], strength=bump * 0.35, dist=0.002, prev_normal=n1)
    nt.links.new(n2, bsdf.inputs['Normal'])
    MATS[key] = m
    return m

def mat_glass_reflective(
    tint='#162633',
    rough=0.025,
    ior=1.52,
    alpha_base=0.34,
    alpha_edge=0.90,
    sky_reflect_col='#9fd2f5',
    reflect_strength=0.34,
):
    """Reflective architectural & automotive glass showing real EEVEE Next raytraced reflections,
    subtle sky sheen streaks at grazing angles, AND recessed dark/lit interiors behind the pane.
    """
    key = ('glass_r', tint, rough, ior, alpha_base, alpha_edge, sky_reflect_col, reflect_strength)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(f'pbr_glass_{tint}')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']

    tc = nt.nodes.new('ShaderNodeTexCoord')
    lw = nt.nodes.new('ShaderNodeLayerWeight')
    lw.inputs['Blend'].default_value = 0.30
    fres = lw.outputs['Fresnel']

    bsdf.inputs['Base Color'].default_value = hexc(tint)
    bsdf.inputs['Metallic'].default_value = 0.16
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['IOR'].default_value = ior
    bsdf.inputs['Specular IOR Level'].default_value = 0.95
    bsdf.inputs['Coat Weight'].default_value = 1.0
    bsdf.inputs['Coat Roughness'].default_value = 0.015
    bsdf.inputs['Coat IOR'].default_value = 1.54

    # Diagonal sky/cloud reflection sheen modulated by Reflection vector + Fresnel so glass
    # always shows organic environmental highlights without looking like a flat blue rectangle.
    rsep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Reflection'], rsep.inputs['Vector'])
    diag = _math(nt, 'ADD', _math(nt, 'MULTIPLY', rsep.outputs['X'], 0.55), rsep.outputs['Z'])
    wv = nt.nodes.new('ShaderNodeTexWave')
    wv.wave_type = 'BANDS'
    wv.bands_direction = 'DIAGONAL'
    wv.inputs['Scale'].default_value = 1.4
    wv.inputs['Distortion'].default_value = 1.8
    wv.inputs['Detail'].default_value = 3.0
    nt.links.new(tc.outputs['Reflection'], wv.inputs['Vector'])

    band_hi = _range(nt, wv.outputs['Fac'], 0.58, 0.92, 0.0, 1.0, clamp=True)
    sky_up = _range(nt, diag, -0.15, 0.85, 0.12, 1.0, clamp=True)
    sheen_fac = _math(nt, 'MULTIPLY', _math(nt, 'MAXIMUM', _math(nt, 'MULTIPLY', fres, 0.72), _math(nt, 'MULTIPLY', band_hi, 0.55)), sky_up, clamp=True)

    sky_col_node = nt.nodes.new('ShaderNodeRGB')
    sky_col_node.outputs[0].default_value = hexc(sky_reflect_col)
    nt.links.new(sky_col_node.outputs[0], bsdf.inputs['Emission Color'])
    boost_node = nt.nodes.new('ShaderNodeMath')
    boost_node.operation = 'MULTIPLY'
    nt.links.new(sheen_fac, boost_node.inputs[0])
    boost_node.inputs[1].default_value = reflect_strength
    nt.links.new(boost_node.outputs[0], bsdf.inputs['Emission Strength'])
    GLASS_REFLECT_NODES.append((sky_col_node, boost_node.inputs[1], reflect_strength))

    # Semi-transparent facing (see blinds/rooms/seats inside), more reflective opaque at angle
    alpha_sig = _mix_val(nt, _math(nt, 'MAXIMUM', fres, _math(nt, 'MULTIPLY', band_hi, 0.25)), alpha_base, alpha_edge)
    nt.links.new(alpha_sig, bsdf.inputs['Alpha'])

    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    MATS[key] = m
    return m

def mat_wood(
    col1='#7d4e2d',
    col2='#4b2b16',
    scale=3.2,
    rough_min=0.46,
    rough_max=0.76,
    bump=0.30,
    ao_dist=0.45,
    ao_strength=0.62,
    axis='X',
    world_space=False,
):
    """Procedural PBR wood grain (planks, doors, benches, tree bark, desks, shelves) with AO."""
    key = ('wood', col1, col2, scale, rough_min, rough_max, bump, ao_dist, ao_strength, axis, world_space)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(f'pbr_wood_{col1}')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']

    pos, _ = _coords_3d(nt, world_space=world_space)
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (1.0, 7.5, 7.5) if axis == 'X' else (7.5, 1.0, 7.5) if axis == 'Y' else (7.5, 7.5, 1.0)
    nt.links.new(pos, mp.inputs['Vector'])

    wv = nt.nodes.new('ShaderNodeTexWave')
    wv.wave_type = 'RINGS'
    wv.rings_direction = axis
    wv.inputs['Scale'].default_value = scale
    wv.inputs['Distortion'].default_value = 6.5
    wv.inputs['Detail'].default_value = 5.0
    wv.inputs['Detail Scale'].default_value = 2.2
    wv.inputs['Detail Roughness'].default_value = 0.62
    nt.links.new(mp.outputs['Vector'], wv.inputs['Vector'])

    fib = nt.nodes.new('ShaderNodeTexNoise')
    fib.inputs['Scale'].default_value = 18.0
    fib.inputs['Detail'].default_value = 6.0
    nt.links.new(mp.outputs['Vector'], fib.inputs['Vector'])

    gfac = _mix_val(nt, 0.25, wv.outputs['Fac'], fib.outputs['Fac'])
    c = _mix_rgba(nt, gfac, col2, col1)
    _inject_ao(nt, c, bsdf.inputs['Base Color'], dist=ao_dist, strength=ao_strength)
    nt.links.new(_range(nt, gfac, 0.1, 0.9, rough_max, rough_min), bsdf.inputs['Roughness'])
    bsdf.inputs['Specular IOR Level'].default_value = 0.42

    nt.links.new(_bump(nt, gfac, strength=bump, dist=0.006), bsdf.inputs['Normal'])
    MATS[key] = m
    return m

def mat_foliage(
    col1='#2e6326',
    col2='#4d8c37',
    col_tip='#7ab34b',
    scale=4.5,
    rough_min=0.52,
    rough_max=0.78,
    bump=0.46,
    sss=0.22,
    ao_dist=0.58,
    ao_strength=0.66,
):
    """Procedural PBR layered tree/shrub foliage with leaf-cluster bump, SSS warmth, and canopy AO."""
    key = ('fol', col1, col2, col_tip, scale, rough_min, rough_max, bump, sss, ao_dist, ao_strength)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(f'pbr_foliage_{col1}')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']

    pos, nrm = _coords_3d(nt, world_space=True)
    lf = nt.nodes.new('ShaderNodeTexVoronoi')
    lf.inputs['Scale'].default_value = scale * 3.8
    nt.links.new(pos, lf.inputs['Vector'])

    ns = nt.nodes.new('ShaderNodeTexNoise')
    ns.inputs['Scale'].default_value = scale
    ns.inputs['Detail'].default_value = 6.0
    ns.inputs['Roughness'].default_value = 0.66
    nt.links.new(pos, ns.inputs['Vector'])

    # Upward-facing leaf faces skew warmer/brighter sunlit tip green
    sn = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(nrm, sn.inputs['Vector'])
    up_fac = _range(nt, sn.outputs['Z'], -0.25, 0.85, 0.0, 1.0, clamp=True)

    c_mid = _mix_rgba(nt, _range(nt, ns.outputs['Fac'], 0.25, 0.78, 0.0, 1.0), col1, col2)
    c_tip = _mix_rgba(nt, _math(nt, 'MULTIPLY', up_fac, 0.58), c_mid, col_tip)
    c_var = _mix_rgba(nt, 0.18, c_tip, _mix_rgba(nt, lf.outputs['Distance'], '#c8d6a8', '#566846'), blend='MULTIPLY')
    _inject_ao(nt, c_var, bsdf.inputs['Base Color'], dist=ao_dist, strength=ao_strength, floor_val=0.20)

    nt.links.new(_range(nt, ns.outputs['Fac'], 0.2, 0.8, rough_min, rough_max), bsdf.inputs['Roughness'])
    bsdf.inputs['Specular IOR Level'].default_value = 0.36
    bsdf.inputs['Subsurface Weight'].default_value = sss
    bsdf.inputs['Subsurface Scale'].default_value = 0.06

    n1 = _bump(nt, lf.outputs['Distance'], strength=bump, dist=0.018)
    n2 = _bump(nt, ns.outputs['Fac'], strength=bump * 0.45, dist=0.012, prev_normal=n1)
    nt.links.new(n2, bsdf.inputs['Normal'])
    MATS[key] = m
    return m

def mat_fabric(
    col1='#9e2824',
    col2='#751b18',
    scale=34.0,
    rough_min=0.78,
    rough_max=0.94,
    bump=0.26,
    sheen=0.48,
    ao_dist=0.42,
    ao_strength=0.60,
):
    """Procedural woven canvas/cloth fabric (awnings, curtains, seat upholstery, rugs) with sheen and AO."""
    key = ('fab', col1, col2, scale, rough_min, rough_max, bump, sheen, ao_dist, ao_strength)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new(f'pbr_fabric_{col1}')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']

    tc = nt.nodes.new('ShaderNodeTexCoord')
    wx = nt.nodes.new('ShaderNodeTexWave')
    wx.bands_direction = 'X'
    wx.inputs['Scale'].default_value = scale
    nt.links.new(tc.outputs['Object'], wx.inputs['Vector'])

    wy = nt.nodes.new('ShaderNodeTexWave')
    wy.bands_direction = 'Z'
    wy.inputs['Scale'].default_value = scale
    nt.links.new(tc.outputs['Object'], wy.inputs['Vector'])

    fold = nt.nodes.new('ShaderNodeTexNoise')
    fold.inputs['Scale'].default_value = 2.8
    fold.inputs['Detail'].default_value = 4.0
    nt.links.new(tc.outputs['Object'], fold.inputs['Vector'])

    weave = _mix_val(nt, 0.5, wx.outputs['Fac'], wy.outputs['Fac'])
    c1 = _mix_rgba(nt, _range(nt, fold.outputs['Fac'], 0.25, 0.75, 0.0, 1.0), col2, col1)
    c2 = _mix_rgba(nt, 0.14, c1, _mix_rgba(nt, weave, '#9c9690', '#ffffff'), blend='MULTIPLY')
    _inject_ao(nt, c2, bsdf.inputs['Base Color'], dist=ao_dist, strength=ao_strength)

    nt.links.new(_range(nt, weave, 0.0, 1.0, rough_min, rough_max), bsdf.inputs['Roughness'])
    bsdf.inputs['Specular IOR Level'].default_value = 0.22
    bsdf.inputs['Sheen Weight'].default_value = sheen
    bsdf.inputs['Sheen Roughness'].default_value = 0.55

    n1 = _bump(nt, weave, strength=bump, dist=0.0025)
    n2 = _bump(nt, fold.outputs['Fac'], strength=bump * 0.40, dist=0.008, prev_normal=n1)
    nt.links.new(n2, bsdf.inputs['Normal'])
    MATS[key] = m
    return m

def mat_cloud(col='#ffffff', shadow_tint='#c2d8f0', emit_s=0.14):
    """Soft volumetric-feeling atmospheric 3D cloud material (no dark ink outline, responds to sky preset)."""
    key = ('cloud',)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new('pbr_cloud')
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']

    g = nt.nodes.new('ShaderNodeNewGeometry')
    sn = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(g.outputs['Normal'], sn.inputs['Vector'])
    up = _range(nt, sn.outputs['Z'], -0.55, 0.65, 0.0, 1.0, clamp=True)

    c_top = nt.nodes.new('ShaderNodeRGB'); c_top.outputs[0].default_value = hexc(col)
    c_bot = nt.nodes.new('ShaderNodeRGB'); c_bot.outputs[0].default_value = hexc(shadow_tint)
    c_mix = _mix_rgba(nt, up, c_bot.outputs[0], c_top.outputs[0])
    nt.links.new(c_mix, bsdf.inputs['Base Color'])
    bsdf.inputs['Roughness'].default_value = 0.96
    bsdf.inputs['Specular IOR Level'].default_value = 0.05
    bsdf.inputs['Subsurface Weight'].default_value = 0.45
    bsdf.inputs['Subsurface Scale'].default_value = 0.4
    nt.links.new(c_mix, bsdf.inputs['Emission Color'])
    bsdf.inputs['Emission Strength'].default_value = emit_s

    # Soft Fresnel-faded wispy edge bump
    ns = nt.nodes.new('ShaderNodeTexNoise')
    ns.inputs['Scale'].default_value = 0.85
    ns.inputs['Detail'].default_value = 5.0
    nt.links.new(g.outputs['Position'], ns.inputs['Vector'])
    nt.links.new(_bump(nt, ns.outputs['Fac'], strength=0.22, dist=0.08), bsdf.inputs['Normal'])

    CLOUD_MAT_NODES.append((c_top, c_bot, bsdf.inputs['Emission Strength']))
    MATS[key] = m
    return m

# ---------------- Legacy-Compatible Material Builders (upgraded with subtle micro-grain + AO) ----------------
def mat_toon(col, rough=0.62, spec=0.25, emit=None, emit_s=0.0, ao=True, ao_dist=0.45, ao_strength=0.48):
    """Backward-compatible stylized PBR material with subtle micro-grain and AO contact grounding."""
    key = ('t', col, rough, spec, emit, emit_s, ao, ao_dist, ao_strength)
    if key in MATS:
        return MATS[key]
    m = bpy.data.materials.new('m_' + str(col))
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']

    if ao and not emit:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        ns = nt.nodes.new('ShaderNodeTexNoise')
        ns.inputs['Scale'].default_value = 18.0
        ns.inputs['Detail'].default_value = 4.0
        nt.links.new(tc.outputs['Object'], ns.inputs['Vector'])
        c_var = _mix_rgba(nt, 0.08, hexc(col), _mix_rgba(nt, ns.outputs['Fac'], scale_hex(col, 0.82), scale_hex(col, 1.12)))
        _inject_ao(nt, c_var, b.inputs['Base Color'], dist=ao_dist, strength=ao_strength)
        nt.links.new(_range(nt, ns.outputs['Fac'], 0.2, 0.8, max(0.06, rough - 0.05), min(0.96, rough + 0.05)), b.inputs['Roughness'])
    else:
        b.inputs['Base Color'].default_value = hexc(col)
        b.inputs['Roughness'].default_value = rough
    try:
        b.inputs['Specular IOR Level'].default_value = spec
    except Exception:
        pass
    if emit:
        b.inputs['Emission Color'].default_value = hexc(emit)
        b.inputs['Emission Strength'].default_value = emit_s
    MATS[key] = m
    return m

def mat_emit(col, s=3.0, practical_kind=None, unique=False):
    """Emissive material (cached by color/strength/practical_kind unless unique=True)."""
    rs = round(float(s), 2)
    key = ('e', col, rs, practical_kind)
    if not unique and key in MATS:
        return MATS[key]
    m = bpy.data.materials.new('e_' + str(col))
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    e = nt.nodes.new('ShaderNodeEmission')
    e.inputs[0].default_value = hexc(col)
    e.inputs[1].default_value = rs
    nt.links.new(e.outputs[0], o.inputs[0])
    if practical_kind is not None:
        register_practical_emit(e.inputs[1], rs, kind=practical_kind)
    if not unique:
        MATS[key] = m
    return m

IMGS = {}
def img(path):
    if path not in IMGS:
        IMGS[path] = bpy.data.images.load(path, check_existing=True)
    return IMGS[path]

def mat_tex(name, rep=(1, 1), alpha=False, unlit=False, rough=0.62):
    key = ('x', name, rep, alpha, unlit, rough)
    if key in MATS:
        return MATS[key]
    p = os.path.join(DATA, 'tex', name + '.png')
    if not os.path.exists(p):
        if name == 'coin':
            return mat_chrome('#e0ac3a', rough=0.18, metallic=0.95)
        if name == 'bill':
            return mat_fabric('#6fa35a', '#4f7d3d', scale=42.0)
        return mat_concrete('#e9e1d2', '#cfc5b2')
    m = bpy.data.materials.new('x_' + name)
    m.use_nodes = True
    nt = m.node_tree
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = img(p)
    if rep != (1, 1):
        tc = nt.nodes.new('ShaderNodeTexCoord')
        mp = nt.nodes.new('ShaderNodeMapping')
        mp.inputs['Scale'].default_value = (rep[0], rep[1], 1)
        nt.links.new(tc.outputs['UV'], mp.inputs[0])
        nt.links.new(mp.outputs[0], t.inputs[0])
    b = nt.nodes['Principled BSDF']
    nt.links.new(t.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    if unlit:
        nt.links.new(t.outputs['Color'], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = 0.22
    if alpha:
        nt.links.new(t.outputs['Alpha'], b.inputs['Alpha'])
        try:
            m.surface_render_method = 'DITHERED'
        except Exception:
            pass
    MATS[key] = m
    return m

def mat_fade(col, emit=False, emit_s=1.6):
    m = bpy.data.materials.new('f_' + str(col))
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = hexc(col)
    b.inputs['Roughness'].default_value = 0.82
    if emit:
        b.inputs['Emission Color'].default_value = hexc(col)
        b.inputs['Emission Strength'].default_value = emit_s
    try:
        m.surface_render_method = 'BLENDED'
    except Exception:
        pass
    return m

def set_alpha(m, a):
    b = m.node_tree.nodes.get('Principled BSDF')
    if b is not None:
        b.inputs['Alpha'].default_value = max(0.0, min(1.0, a))

# Subtle inverted-hull ink outline material (used for optional stylized accents or legacy props)
INK = bpy.data.materials.new('ink')
INK.use_nodes = True
nt = INK.node_tree
nt.nodes.clear()
_o = nt.nodes.new('ShaderNodeOutputMaterial')
_e = nt.nodes.new('ShaderNodeEmission')
_e.inputs[0].default_value = hexc('#1a120e')
_e.inputs[1].default_value = 0.85
_t = nt.nodes.new('ShaderNodeBsdfTransparent')
_g = nt.nodes.new('ShaderNodeNewGeometry')
_mx = nt.nodes.new('ShaderNodeMixShader')
nt.links.new(_g.outputs['Backfacing'], _mx.inputs[0])
nt.links.new(_e.outputs[0], _mx.inputs[1])
nt.links.new(_t.outputs[0], _mx.inputs[2])
nt.links.new(_mx.outputs[0], _o.inputs[0])
try:
    INK.surface_render_method = 'DITHERED'
except Exception:
    pass
INK.use_backface_culling = False
try:
    INK.use_backface_culling_shadow = True
except Exception:
    pass

# ---------------- Geometry Helpers (three.js Y-up under ROOT rotated +90 deg on X) ----------------
ROOT = bpy.data.objects.new('ROOT', None)
S.collection.objects.link(ROOT)
ROOT.rotation_euler = (math.pi / 2, 0, 0)

def grp(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    S.collection.objects.link(e)
    e.parent = parent or ROOT
    e.rotation_mode = 'ZYX'
    e.location = loc
    e.rotation_euler = rot
    return e

def bm_rotx(bm, ang):
    bmesh.ops.rotate(bm, verts=bm.verts, cent=(0, 0, 0), matrix=Matrix.Rotation(ang, 3, 'X'))

def g_box(w, h, d):
    bm = bmesh.new()
    bm.loops.layers.uv.new()
    bmesh.ops.create_cube(bm, size=1.0, calc_uvs=True)
    bmesh.ops.scale(bm, vec=(w, h, d), verts=bm.verts)
    return bm

def g_uvbox(w, h, d):
    return g_box(w, h, d)

def g_bevel_box(w, h, d, r=0.015, seg=2):
    bm = g_box(w, h, d)
    if r > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(r, w * 0.4, h * 0.4, d * 0.4), segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
    return bm

def g_cyl(rt, rb, h, seg=20, caps=True):
    bm = bmesh.new()
    bm.loops.layers.uv.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, cap_tris=False, segments=seg, radius1=rb, radius2=rt, depth=h, calc_uvs=True)
    bm_rotx(bm, -math.pi / 2)
    return bm

def g_sphere(r, u=16, v=10):
    bm = bmesh.new()
    bm.loops.layers.uv.new()
    bmesh.ops.create_uvsphere(bm, u_segments=u, v_segments=v, radius=r, calc_uvs=True)
    return bm

def g_blob(r, u=14, v=10, seed=1, amp=0.22, sx=1.0, sy=0.82, sz=1.0):
    """Organically displaced spherical cluster for lush foliage crowns and soft clouds (never plain spheres)."""
    bm = g_sphere(r, u, v)
    ph1, ph2, ph3 = seed * 1.73, seed * 2.91, seed * 4.17
    for vert in bm.verts:
        p = vert.co.normalized() if vert.co.length > 1e-6 else Vector((0, 1, 0))
        d = (
            math.sin(p.x * 3.1 + ph1) * math.cos(p.y * 2.7 + ph2) * 0.55
            + math.sin(p.z * 4.3 + ph3) * math.cos(p.x * 3.8 - ph1) * 0.30
            + math.sin((p.x + p.y - p.z) * 5.2 + ph2) * 0.15
        )
        k = 1.0 + amp * d
        vert.co = Vector((vert.co.x * k * sx, vert.co.y * k * sy, vert.co.z * k * sz))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def g_lathe(profile, seg=24, axis='Y', cap_ends=True):
    """Build a smooth surface of revolution from [(radius, axial_pos), ...] pairs."""
    bm = bmesh.new()
    rings = []
    for rad, pos in profile:
        ring = []
        for i in range(seg):
            a = i / seg * 2.0 * math.pi
            ca, sa = math.cos(a) * rad, math.sin(a) * rad
            pt = (ca, pos, sa) if axis == 'Y' else (pos, ca, sa) if axis == 'X' else (ca, sa, pos)
            ring.append(bm.verts.new(pt))
        rings.append(ring)
    for k in range(len(rings) - 1):
        A, B = rings[k], rings[k + 1]
        for i in range(seg):
            ni = (i + 1) % seg
            bm.faces.new([A[i], A[ni], B[ni], B[i]])
    if cap_ends and len(rings) >= 2:
        if profile[0][0] > 1e-5:
            bm.faces.new(list(reversed(rings[0])))
        if profile[-1][0] > 1e-5:
            bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

def g_plane(w, h):
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in [(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)]]
    f = bm.faces.new(vs)
    uv = bm.loops.layers.uv.new()
    for l, c in zip(f.loops, [(0, 0), (1, 0), (1, 1), (0, 1)]):
        l[uv].uv = c
    return bm

def g_circle(r, seg=48):
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new()
    c = bm.verts.new((0, 0, 0))
    ring = [bm.verts.new((math.cos(i / seg * 2 * math.pi) * r, math.sin(i / seg * 2 * math.pi) * r, 0)) for i in range(seg)]
    for i in range(seg):
        f = bm.faces.new([c, ring[i], ring[(i + 1) % seg]])
        for l in f.loops:
            x, y, _ = l.vert.co
            l[uv].uv = (0.5 + x / (2 * r), 0.5 + y / (2 * r))
    return bm

def g_ring(ri, ro, seg=32):
    bm = bmesh.new()
    A = [bm.verts.new((math.cos(i / seg * 2 * math.pi) * ri, math.sin(i / seg * 2 * math.pi) * ri, 0)) for i in range(seg)]
    B = [bm.verts.new((math.cos(i / seg * 2 * math.pi) * ro, math.sin(i / seg * 2 * math.pi) * ro, 0)) for i in range(seg)]
    for i in range(seg):
        bm.faces.new([A[i], B[i], B[(i + 1) % seg], A[(i + 1) % seg]])
    return bm

def g_torus(R_, r, tseg=32, rseg=10, arc=2 * math.pi):
    bm = bmesh.new()
    closed = arc >= 2 * math.pi - 1e-6
    n = tseg if closed else tseg + 1
    rows = []
    for i in range(n):
        a = i / tseg * arc
        row = []
        for j in range(rseg):
            b = j / rseg * 2 * math.pi
            row.append(bm.verts.new(((R_ + r * math.cos(b)) * math.cos(a), (R_ + r * math.cos(b)) * math.sin(a), r * math.sin(b))))
        rows.append(row)
    for i in range(tseg if closed else tseg):
        A, B = rows[i], rows[(i + 1) % n]
        for j in range(rseg):
            bm.faces.new([A[j], B[j], B[(j + 1) % rseg], A[(j + 1) % rseg]])
    return bm

def g_cone(r, h, seg=12, open_end=False):
    bm = bmesh.new()
    bm.loops.layers.uv.new()
    bmesh.ops.create_cone(bm, cap_ends=not open_end, cap_tris=True, segments=seg, radius1=r, radius2=0.0, depth=h, calc_uvs=True)
    bm_rotx(bm, -math.pi / 2)
    return bm

def g_octa(r):
    bm = bmesh.new()
    P = [(r, 0, 0), (-r, 0, 0), (0, r, 0), (0, -r, 0), (0, 0, r), (0, 0, -r)]
    v = [bm.verts.new(p) for p in P]
    for a, b, c in [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]:
        bm.faces.new([v[a], v[b], v[c]])
    return bm

def g_tube(pts, r, seg=8, r_end=None, cap_ends=False):
    """Extrude a smooth circular (optionally tapered) tube along 3D waypoints."""
    bm = bmesh.new()
    rings = []
    n_pts = len(pts)
    for i, p in enumerate(pts):
        t = i / max(1, n_pts - 1)
        ri = r if r_end is None else (r + (r_end - r) * t)
        p = Vector(p)
        d = (Vector(pts[min(i + 1, n_pts - 1)]) - Vector(pts[max(i - 1, 0)])).normalized()
        if d.length < 1e-6:
            d = Vector((0, 1, 0))
        up = Vector((0, 0, 1)) if abs(d.z) < 0.9 else Vector((1, 0, 0))
        n1 = d.cross(up).normalized()
        n2 = d.cross(n1)
        rings.append([bm.verts.new(p + (n1 * math.cos(j / seg * 2 * math.pi) + n2 * math.sin(j / seg * 2 * math.pi)) * ri) for j in range(seg)])
    for i in range(len(rings) - 1):
        for j in range(seg):
            bm.faces.new([rings[i][j], rings[i + 1][j], rings[i + 1][(j + 1) % seg], rings[i][(j + 1) % seg]])
    if cap_ends and len(rings) >= 2:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return bm

MESHES = {}
def obj(name, bm, mats, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, ink=0.0, share=None, smooth=False, shadow=True):
    use_ink = bool(ink and INKX > 1e-4)
    if share and share in MESHES:
        me = MESHES[share]
        bm.free()
    else:
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        if smooth:
            for p in me.polygons:
                p.use_smooth = True
        for m in (mats if isinstance(mats, list) else [mats]):
            me.materials.append(m)
        if use_ink:
            me.materials.append(INK)
        if share:
            MESHES[share] = me
    o = bpy.data.objects.new(name, me)
    S.collection.objects.link(o)
    o.parent = parent or ROOT
    o.rotation_mode = 'ZYX'
    o.location = loc
    o.rotation_euler = rot
    if use_ink:
        md = o.modifiers.new('ink', 'SOLIDIFY')
        md.thickness = ink * INKX
        md.offset = 1.0
        md.use_flip_normals = True
        md.use_rim = False
        md.material_offset = len(me.materials) - 1
    if not shadow:
        try:
            o.visible_shadow = False
        except Exception:
            pass
    return o

def mesh_from(bm, name='tmp'):
    return bm

_FONT_CACHE = {}
def load_font(style='display'):
    """Load bundled display/bold font for crisp readable 3D signboards and cutaway props."""
    if style in _FONT_CACHE:
        return _FONT_CACHE[style]
    candidates = []
    if style == 'display':
        candidates += [
            os.path.join(REPO_ROOT, 'tools', 'fonts', 'LilitaOne.ttf'),
            '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
            '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
        ]
    elif style == 'serif':
        candidates += [
            '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',
            '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',
            os.path.join(REPO_ROOT, 'tools', 'fonts', 'LilitaOne.ttf'),
        ]
    else:
        candidates += [
            '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
            os.path.join(REPO_ROOT, 'tools', 'fonts', 'LilitaOne.ttf'),
        ]
    font_obj = None
    for p in candidates:
        if os.path.exists(p):
            try:
                font_obj = bpy.data.fonts.load(p, check_existing=True)
                break
            except Exception:
                pass
    _FONT_CACHE[style] = font_obj
    return font_obj

def make_text_3d(name, text, mat, size=0.25, extrude=0.008, bevel=0.0015, loc=(0, 0, 0), rot=(0, 0, 0), parent=None, style='display', align_x='CENTER', align_y='CENTER', shadow=False, spacing=1.04, space_line=1.08, max_width=None):
    """Create crisp extruded 3D Blender typography (zero external PIL dependency)."""
    cu = bpy.data.curves.new(name=name, type='FONT')
    cu.body = text
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.align_x = align_x
    cu.align_y = align_y
    cu.space_character = spacing
    cu.space_line = space_line
    fnt = load_font(style)
    if fnt is not None:
        cu.font = fnt
    cu.materials.append(mat)
    o = bpy.data.objects.new(name, cu)
    S.collection.objects.link(o)
    o.parent = parent or ROOT
    o.rotation_mode = 'ZYX'
    o.location = loc
    o.rotation_euler = rot
    if not shadow:
        try:
            o.visible_shadow = False
        except Exception:
            pass
    if max_width is not None:
        # Fit wide strings cleanly inside signboard borders based on evaluated bounding box
        lines = text.splitlines() or [text]
        longest = max(len(ln) for ln in lines)
        est_w = longest * size * 0.60 * spacing
        if est_w > max_width and est_w > 1e-4:
            sc = max_width / est_w
            cu.size = size * sc
    return o

R = random.Random(11).random
P2 = math.pi / 2
