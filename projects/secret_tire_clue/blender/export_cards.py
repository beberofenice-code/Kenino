"""Export locked characters/rick.js + secret_tire_clue_cast.js pose cards AND 288-frame 24fps frames.json
for "The Secret Tire Clue" (12.0s vertical 9:16 sample short).

Run from repo root:
  python3 projects/secret_tire_clue/blender/export_cards.py [outdir]
Default outdir: /tmp/tire_clue_data
"""
import base64
import json
import math
import os
import sys
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
PROJ = os.path.join(REPO, "projects", "secret_tire_clue")
OUTDIR = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else "/tmp/tire_clue_data"
os.makedirs(os.path.join(OUTDIR, "cards"), exist_ok=True)
os.makedirs(os.path.join(OUTDIR, "tex"), exist_ok=True)

FPS = 24
TOTAL = 288   # exact 12.00s at 24fps

def clamp(x, a=0.0, b=1.0):
    return max(a, min(b, float(x)))

def lerp(a, b, t):
    return a + (b - a) * t

def lerp3(a, b, t):
    return [a[i] + (b[i] - a[i]) * t for i in range(3)]

def smooth5(t):
    t = clamp(t)
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)

def ease_out3(t):
    t = clamp(t)
    return 1.0 - (1.0 - t) ** 3

def ease_whip(t, sharp=4.0):
    t = clamp(t)
    s = 1.0 / (1.0 + math.exp(-sharp * (t * 2.0 - 1.0)))
    s0 = 1.0 / (1.0 + math.exp(sharp))
    return (s - s0) / (1.0 - 2.0 * s0)

def seg_u(f, fa, fb):
    return clamp((f - fa) / max(1e-5, fb - fa))

# Exact camera waypoints for continuous 12s flight (zero parked frames, zero hard cuts!)
# Key landmarks in d_sets.py:
#   CAR parked at (-1.65, 0.0, 1.05), ry = +P2 (front at +X = +0.77)
#   Hero front wheel outer face: (-0.23, 0.34, 2.020), RED valve stem at 3:00 = (-0.062, 0.34, 2.012)
#   Parking meter w/ EXPIRED flag: (1.28, 0.14, -0.60)
#   Notebook 3D cutaway: (0.38, 1.26, 2.55), facing slightly toward (+0.12, -0.08, +1)
#   5 Fanned parking tickets on windshield: car-local (0.05, 1.13, 0.62) -> WORLD (-1.03, 1.13, 1.00), facing +X/+Y
def cam_and_dof(f):
    # Subtle handheld organic life across the whole flight
    hx = 0.014 * math.sin(f * 0.13)
    hy = 0.011 * math.cos(f * 0.17)
    hroll = 0.35 * math.sin(f * 0.09)

    if f < 76:
        # BEAT 1 (0.0-3.17s): Sunlit morning brick street establishing -> smooth eased glide toward crouched driver & front tire
        u = smooth5(seg_u(f, 0, 75))
        pos = lerp3([2.45, 1.56, 7.65], [1.42, 1.12, 5.45], u)
        look = lerp3([-0.35, 2.55, -1.80], [0.10, 0.92, 1.25], u)
        fov = lerp(56.0, 48.0, u)
        roll = lerp(-0.8, 0.9, u)
        focus_pt = [0.25, 0.72, 1.95]
        fstop = lerp(4.8, 3.6, u)
    elif f < 126:
        # BEAT 2a (3.17-5.25s): "Hours later, the warden checked the wheel" — golden_hour shift + dolly-in to wheel & warden
        u = smooth5(seg_u(f, 76, 125))
        pos = lerp3([1.42, 1.12, 5.45], [0.52, 1.06, 5.65], u)
        look = lerp3([0.10, 0.92, 1.25], [0.22, 0.98, 1.80], u)
        fov = lerp(48.0, 50.0, u)
        roll = lerp(0.9, -0.7, u)
        focus_pt = [0.20, 0.80, 2.05]
        fstop = lerp(3.6, 3.2, u)
    elif f < 140:
        # BEAT 2b-in (5.25-5.83s): Snappy eased whip-push onto close-up 3D clock notebook cutaway!
        u = ease_whip(seg_u(f, 126, 139), sharp=3.8)
        pos = lerp3([0.52, 1.06, 5.65], [0.58, 1.25, 4.33], u)
        look = lerp3([0.22, 0.98, 1.80], [0.38, 1.25, 2.55], u)
        fov = lerp(50.0, 39.0, u)
        roll = lerp(-0.7, -1.0, u) + 2.2 * math.sin(seg_u(f, 126, 139) * math.pi)
        focus_pt = [0.38, 1.26, 2.55]
        fstop = lerp(3.2, 2.2, u)
    elif f < 184:
        # BEAT 2b-hold (5.83-7.67s): Slow dramatic macro push-in across open clock notebook (hand snaps to 3:00!)
        u = smooth5(seg_u(f, 140, 183))
        pos = lerp3([0.58, 1.25, 4.33], [0.62, 1.25, 4.08], u)
        look = lerp3([0.38, 1.25, 2.55], [0.40, 1.25, 2.55], u)
        fov = lerp(39.0, 36.5, u)
        roll = lerp(-1.0, 1.0, u)
        focus_pt = [0.40, 1.25, 2.55]
        fstop = 2.0
    elif f < 202:
        # BEAT 3a-in (7.67-8.42s): Snappy whip-dive from notebook right onto the front tire & red 3:00 valve stem!
        u = ease_whip(seg_u(f, 184, 201), sharp=3.9)
        pos = lerp3([0.62, 1.25, 4.08], [0.02, 0.44, 4.08], u)
        look = lerp3([0.40, 1.25, 2.55], [-0.01, 0.34, 2.02], u)
        fov = lerp(36.5, 38.5, u)
        roll = lerp(1.0, -0.6, u) - 2.6 * math.sin(seg_u(f, 184, 201) * math.pi)
        focus_pt = [-0.062, 0.34, 2.012]
        fstop = lerp(2.0, 2.6, u)
    elif f < 250:
        # BEAT 3a-hold (8.42-10.42s): "The red valve stem still pointed at three." Tight slow macro glide + amber glow!
        u = smooth5(seg_u(f, 202, 249))
        pos = lerp3([0.02, 0.44, 4.08], [0.14, 0.39, 3.74], u)
        look = lerp3([-0.01, 0.34, 2.02], [0.02, 0.34, 2.02], u)
        fov = lerp(38.5, 34.5, u)
        roll = lerp(-0.6, 1.2, u)
        focus_pt = [-0.062, 0.34, 2.012]
        fstop = 2.4
    elif f < 264:
        # BEAT 3b-out (10.42-11.00s): Quick dramatic whip pull-back across the hood up to the 5 fanned parking tickets!
        u = ease_whip(seg_u(f, 250, 263), sharp=4.1)
        pos = lerp3([0.14, 0.39, 3.74], [1.90, 1.74, 3.92], u)
        look = lerp3([0.02, 0.34, 2.02], [-0.78, 1.24, 0.92], u)
        fov = lerp(34.5, 46.5, u)
        roll = lerp(1.2, -0.9, u) + 2.8 * math.sin(seg_u(f, 250, 263) * math.pi)
        focus_pt = [-1.00, 1.18, 1.00]
        fstop = lerp(2.4, 4.4, u)
    else:
        # BEAT 3b-hold (11.00-12.00s): "Five tickets!" Punchline hold with gentle drift & double reaction!
        u = smooth5(seg_u(f, 264, 287))
        pos = lerp3([1.90, 1.74, 3.92], [2.28, 1.80, 4.30], u)
        look = lerp3([-0.78, 1.24, 0.92], [-0.74, 1.26, 0.90], u)
        fov = lerp(46.5, 48.5, u)
        roll = lerp(-0.9, 0.8, u)
        focus_pt = [-0.98, 1.20, 1.00]
        fstop = 4.6

    pos = [round(pos[0] + hx, 4), round(pos[1] + hy, 4), round(pos[2], 4)]
    look = [round(look[0], 4), round(look[1], 4), round(look[2], 4)]
    fdist = round(math.dist(pos, focus_pt), 3)
    return {'pos': pos, 'look': look, 'fov': round(fov, 3), 'roll': round(roll + hroll, 3)}, {'focus': fdist, 'fstop': round(fstop, 2)}

def props_at(f):
    # Smooth morning_crisp -> golden_hour transition during "Hours later" (f74..f104)
    golden_t = smooth5(seg_u(f, 74, 104))
    # Subtle dimming during red valve-stem clue reveal (f196..f250), rising back on pull-back (f250..f262)
    if f < 250:
        dim_t = smooth5(seg_u(f, 196, 214))
    else:
        dim_t = 1.0 - smooth5(seg_u(f, 250, 261))

    # White chalk mark disappears as driver wipes across f06..f46
    chalk = 1.0 - smooth5(seg_u(f, 6, 46))
    dust = 1.0 if 6 <= f <= 44 else (max(0.0, 1.0 - (f - 44) / 6.0) if 44 < f <= 50 else 0.0)

    # Parking meter EXPIRED red flag snaps up right at f88..f94
    meter_exp = ease_out3(seg_u(f, 88, 94))

    # Notebook cutaway visible f126..f188
    if 126 <= f <= 188:
        if f < 136:
            nb_vis = ease_out3(seg_u(f, 126, 136))
        elif f > 180:
            nb_vis = 1.0 - smooth5(seg_u(f, 180, 188))
        else:
            nb_vis = 1.0
        nb_open = ease_out3(seg_u(f, 130, 143))
        hu = seg_u(f, 146, 158)
        nb_hand = ease_out3(hu) + (0.09 * math.sin(hu * math.pi * 2.0) * (1.0 - hu) if hu > 0 else 0.0)
    else:
        nb_vis, nb_open, nb_hand = 0.0, 0.0, 0.0

    # Warm amber FOG_GLOW valve-stem highlight (ramps cleanly on "The red valve stem still pointed at three!")
    if f < 200:
        valve_glow = 0.0
    elif f < 216:
        valve_glow = smooth5(seg_u(f, 200, 216))
    elif f < 250:
        valve_glow = 1.0 + 0.25 * smooth5(seg_u(f, 236, 248))
    elif f < 260:
        valve_glow = 1.25 * (1.0 - smooth5(seg_u(f, 250, 260)))
    else:
        valve_glow = 0.0

    # Five fanned yellow parking tickets pop/flutter under windshield wiper (f252..f287)
    tickets = clamp((f - 252) / 18.0) if f >= 252 else 0.0

    return {
        'golden_t': round(golden_t, 4),
        'dim_t': round(dim_t, 4),
        'chalk': round(chalk, 4),
        'dust': round(dust, 4),
        'meter_expired': round(meter_exp, 4),
        'nb_vis': round(nb_vis, 4),
        'nb_open': round(nb_open, 4),
        'nb_hand': round(nb_hand, 4),
        'valve_glow': round(valve_glow, 4),
        'tickets': round(tickets, 4),
    }

def actors_spec_at(f):
    """Return quantized pose specs (so repeated/close poses reuse crisp cached PNG cards!)."""
    out = []
    blink_d = 1 if (f in (22, 23, 62, 63)) else 0
    blink_w = 1 if (f in (112, 113)) else 0

    # --- DRIVER (mustard hoodie + navy knit beanie) ---
    if f < 46:
        # Crouched right beside front tire (-0.23, 0.34, 2.02), clear of bumper wrap (z=2.24)!
        wipe_q = round(((f * 0.145) % 1.0) * 8) / 8.0   # 8 crisp scrub phases for smooth 24fps loop
        # Glance nervously left -> right -> left -> right!
        if f < 13:
            look_q, tilt_q = -0.8, -8
        elif f < 25:
            look_q, tilt_q = 0.8, 5
        elif f < 36:
            look_q, tilt_q = -0.7, -6
        else:
            look_q, tilt_q = 0.7, 4
        spec = ('crouch_driver', 'nervous', look_q, wipe_q, 1, 1.0, blink_d, tilt_q, 1)
        out.append({'who': 'driver', 'spec': spec, 'x': 0.56, 'y': 0.0, 'z': 2.24, 's': 0.84})
    elif f < 62:
        # Stops wiping, flashes cocky smugsmile + thumbs up while rising out of crouch!
        cu = smooth5(seg_u(f, 46, 58))
        crouch_q = round((1.0 - cu) * 4) / 4.0
        spec = ('crouch_driver', 'smugsmile', 0.2, 0.0, 0, crouch_q, blink_d, 4, 0)
        out.append({'who': 'driver', 'spec': spec, 'x': round(0.56 + cu * 0.22, 3), 'y': 0.0, 'z': 2.24, 's': 0.84})
    elif f < 86:
        # Hustles smugly off to the right past the bumper!
        u = seg_u(f, 62, 85)
        wq = round(((u * 3.0) % 1.0) * 6) / 6.0
        spec = ('rick_driver', 'smugsmile', 0.6, 'thumb', 'hip', wq, blink_d, 5)
        out.append({'who': 'driver', 'spec': spec, 'x': round(0.78 + u * 3.25, 3), 'y': 0.0, 'z': round(2.24 - u * 0.9, 3), 's': 0.84})
    elif f >= 254:
        # Punchline callback: horrified driver peeks back on the left side of the windshield staring at the 5 tickets!
        u = ease_out3(seg_u(f, 254, 266))
        spec = ('rick_driver', 'shock', 0.75, 'up', 'up', None, blink_d, -7)
        out.append({'who': 'driver', 'spec': spec, 'x': round(-2.85 + u * 0.42, 3), 'y': 0.14, 'z': -0.18, 's': 0.86})

    # --- PARKING WARDEN (slate-navy uniform, gold-band peaked cap, clipboard/notebook) ---
    if 84 <= f < 134:
        # Walks briskly from right toward the front wheel, clear of chrome bumper (z=2.24), halts & checks tire!
        if f < 108:
            u = smooth5(seg_u(f, 84, 108))
            wx = lerp(3.45, 0.68, u)
            wq = round((((f - 84) * 0.12) % 1.0) * 6) / 6.0
            spec = ('rick_warden', 'stern', -0.75, 'hang', 'hold', 'clipboard', wq, blink_w, -2)
        elif f < 122:
            wx = 0.68
            spec = ('rick_warden', 'think', -0.85, 'chin', 'hold', 'clipboard', None, blink_w, -9)
        else:
            wx = 0.68
            spec = ('rick_warden', 'sly', -0.75, 'point', 'holdUp', 'clipboard', None, blink_w, -4)
        out.append({'who': 'warden', 'spec': spec, 'x': round(wx, 3), 'y': 0.0, 'z': 2.24, 's': 0.86})
    elif f >= 252:
        # Punchline: warden standing on sidewalk right of the windshield, smirking with clipboard at the 5 tickets!
        u = ease_out3(seg_u(f, 252, 264))
        spec = ('rick_warden', 'smugsmile', -0.65, 'point', 'holdUp', 'clipboard', None, blink_w, 4)
        out.append({'who': 'warden', 'spec': spec, 'x': round(-0.78 - u * 0.34, 3), 'y': 0.14, 'z': -0.40, 's': 0.88})

    return out

def main():
    web_dir = "/tmp/tire_clue_web"
    os.makedirs(web_dir, exist_ok=True)
    open(os.path.join(web_dir, "rick.js"), "w", encoding="utf-8").write(
        open(os.path.join(REPO, "characters", "rick.js"), encoding="utf-8").read()
    )
    open(os.path.join(web_dir, "cast.js"), "w", encoding="utf-8").write(
        open(os.path.join(PROJ, "secret_tire_clue_cast.js"), encoding="utf-8").read()
    )

    html = """<!doctype html><html><body>
<canvas id="c" width="960" height="1600"></canvas>
<script type="module">
import { rick } from './rick.js';
import { drawCrouchedDriver } from './cast.js';

window.renderSpec = (spec) => {
  const cv = document.getElementById('c');
  const g = cv.getContext('2d');
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.clearRect(0, 0, 960, 1600);
  g.setTransform(960 / 600, 0, 0, 1600 / 1000, 0, 0);
  g.translate(300, 975);
  g.scale(1.16, 1.16);

  const kind = spec[0];
  if (kind === 'crouch_driver') {
    const [, expr, look, wipePhase, wiping, crouch, blink, headTilt, sweat] = spec;
    drawCrouchedDriver(g, { expr, look, wipePhase, wiping: !!wiping, crouch, blink, headTilt, sweat: !!sweat, weight: 1.18 });
  } else if (kind === 'rick_driver') {
    const [, expr, look, L, R, walk, blink, headTilt] = spec;
    rick(g, { outfit: 'hoodie', top: '#e0a124', hat: 'beanie', hatCol: '#263452' },
         { expr, look, L, R, walk, blink, headTilt, weight: 1.18 });
  } else if (kind === 'rick_warden') {
    const [, expr, look, L, R, propR, walk, blink, headTilt] = spec;
    rick(g, { outfit: 'pilot', hat: 'pilot' },
         { expr, look, L, R, propR, walk, blink, headTilt, weight: 1.18 });
  }
  return cv.toDataURL('image/png');
};
window.ready = true;
</script></body></html>"""
    open(os.path.join(web_dir, "index.html"), "w", encoding="utf-8").write(html)

    # Collect unique pose specs across all 288 frames
    unique = {}
    frames = []
    for f in range(TOTAL):
        cam, dof = cam_and_dof(f)
        pr = props_at(f)
        acts = []
        for a in actors_spec_at(f):
            key = json.dumps(a['spec'])
            if key not in unique:
                unique[key] = len(unique)
            acts.append({
                'id': unique[key],
                'who': a['who'],
                'x': a['x'], 'y': a['y'], 'z': a['z'], 's': a['s'],
            })
        frames.append({
            'f': f,
            'sid': 'street',
            'set': 'street',
            'mood': 'morning_crisp',
            'cam': cam,
            'dof': dof,
            'props': pr,
            'actors': acts,
        })

    json.dump(frames, open(os.path.join(OUTDIR, "frames.json"), "w"))

    class H(SimpleHTTPRequestHandler):
        def __init__(self, *a, **kw):
            super().__init__(*a, directory=web_dir, **kw)
        def log_message(self, *a):
            pass

    srv = ThreadingHTTPServer(('127.0.0.1', 0), H)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()

    with sync_playwright() as p:
        br = p.chromium.launch()
        pg = br.new_page()
        pg.on("pageerror", lambda e: print("PAGEERR:", e))
        pg.goto(f"http://127.0.0.1:{port}/index.html")
        pg.wait_for_function("window.ready === true")
        for key, cid in unique.items():
            spec = json.loads(key)
            url = pg.evaluate("(s) => window.renderSpec(s)", spec)
            raw = base64.b64decode(url.split(",", 1)[1])
            open(os.path.join(OUTDIR, "cards", f"c{cid}.png"), "wb").write(raw)
        br.close()
    srv.shutdown()
    print(f"Exported {len(frames)} frames (24fps, {len(frames)/FPS:.2f}s) and {len(unique)} unique cards -> {OUTDIR}")

if __name__ == "__main__":
    main()
