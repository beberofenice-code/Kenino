"""Audio mix for pompeii_overnight ("The City That Disappeared Overnight — What happened to Pompeii."):
- Compressed 1-take ElevenLabs eleven_v4 voice (Peter, 705 credits, speed 1.0x, zero clipped words)
- Three BRAND-NEW Mixkit Stock Music Free License cues (zero reuse from prior videos):
    * Cue 1 (0.00-21.85 s): Mixkit #613 "Sicilian Coffee" (playful Italian acoustic bed for sunny Pompeii)
    * Cue 2 (21.75-36.50 s): Mixkit #871 "Fright Night" (dramatic shift at "exploded." through surge chase)
    * Cue 3 (36.35-42.33 s): Mixkit #688 "Classical vibes 5" (warm cinematic strings for 1748 81-loaves reveal)
- Real Mixkit crowd, hearth fire & storm wind ambiences
- 37 real Mixkit SFX hits across 42.33 s (8.74 hits / 10 s) locked to words & impacts
- Two-pass EBU R128 loudnorm master to -14.0 LUFS / -2.0 dBTP, ending 0.35 s after "oven." (41.98 s).

Usage: python3 projects/pompeii_overnight/mix.py  ->  projects/pompeii_overnight/Claude/mix.wav
"""
import io
import json
import os
import subprocess
import numpy as np
import soundfile as sf

os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
SFX = 'Raw/sfx/'
TOTAL_FRAMES = 1270
END = TOTAL_FRAMES / 30.0  # 42.333 s (0.35 s after "oven." ends @ 41.98 s)
N = int(round(END * SR))


def load(p, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-ac', '2', '-ar', str(SR), '-f', 'wav', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    y, _ = sf.read(io.BytesIO(raw), dtype='float32')
    return y


def measure_lufs(y, tmp='/tmp/_pom_lufs.wav'):
    sf.write(tmp, y, SR)
    e = subprocess.run(
        ['ffmpeg', '-v', 'info', '-i', tmp, '-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
        capture_output=True, text=True,
    ).stderr
    d = json.loads(e[e.rindex('{'):])
    return float(d['input_i']), float(d['input_tp']), float(d['input_lra'])


db = lambda x: 10.0 ** (x / 20.0)

voice = load('Raw/voice_tight.wav', 'acompressor=threshold=-19dB:ratio=2.8:attack=10:release=140:makeup=2,highpass=f=70')
voice = voice[:N]
if len(voice) < N:
    voice = np.pad(voice, ((0, N - len(voice)), (0, 0)))

VL, VTP, VLRA = measure_lufs(voice)
vpk = float(np.abs(voice).max())
print(f'voice: {VL:.2f} LUFS, TP={VTP:.2f} dBTP, LRA={VLRA:.2f} LU, peak={vpk:.3f}')

mix = voice.copy()
bed_only = np.zeros_like(voice)
sfx_cache = {}


def place(buf, y, t, gain_db, fade_in=0.0, fade_out=0.0, dur=None, offset=0.0):
    a = int(round(t * SR))
    if a >= N:
        return
    o0 = int(round(offset * SR))
    seg = y[o0:] if dur is None else y[o0:o0 + int(round(dur * SR))]
    seg = seg.copy()
    n = len(seg)
    if n == 0:
        return
    if fade_in > 0:
        k = min(n, int(round(fade_in * SR)))
        if k > 1:
            seg[:k] *= np.linspace(0.0, 1.0, k, dtype=np.float32)[:, None]
    if fade_out > 0:
        k = min(n, int(round(fade_out * SR)))
        if k > 1:
            seg[n - k:] *= np.linspace(1.0, 0.0, k, dtype=np.float32)[:, None]
    b = min(N, a + n)
    buf[a:b] += seg[:b - a] * np.float32(db(gain_db))


def bed(path, t0, t1, under_db, offset=0.0, fi=0.25, fo=0.30):
    y = load(path)[int(round(offset * SR)):]
    need = int(round((t1 - t0) * SR))
    if len(y) < need:
        y = np.tile(y, (need // len(y) + 1, 1))
    y = y[:need]
    L, _, _ = measure_lufs(y)
    g = VL - under_db - L
    place(mix, y, t0, g, fi, fo)
    place(bed_only, y, t0, g, fi, fo)


def hit(fn, t, peak_under_voice_db=13.5, dur=0.55, fi=0.008, fo=0.06, offset=0.0, af=None):
    key = (fn, af)
    if key not in sfx_cache:
        sfx_cache[key] = load(SFX + fn, af)
    y = sfx_cache[key]
    o0 = int(round(offset * SR))
    seg = y[o0:] if dur is None else y[o0:o0 + int(round(dur * SR))]
    if len(seg) == 0:
        seg = y[:int(0.3 * SR)]
        offset = 0.0
    pk = max(float(np.abs(seg).max()), 1e-5)
    target_pk = vpk * db(-peak_under_voice_db)
    g_db = 20.0 * np.log10(target_pk / pk)
    place(mix, y, t, g_db, fi, fo, dur=dur, offset=offset)
    place(bed_only, y, t, g_db, fi, fo, dur=dur, offset=offset)


# 1. Three BRAND-NEW Mixkit music cues (~22.5 dB under voice; combined bed+SFX targets ~18.5-19.5 dB under)
bed(SFX + 'music_613_sicilian_coffee.mp3', 0.00, 21.85, 22.8, offset=1.05, fi=0.08, fo=0.28)
bed(SFX + 'music_871_fright_night.mp3',   21.75, 36.50, 22.2, offset=0.20, fi=0.18, fo=0.32)
bed(SFX + 'music_688_classical5.mp3',     36.35, END,   22.0, offset=7.10, fi=0.25, fo=0.25)

# 2. Subtle atmospheric ambiences
bed(SFX + 'sfx_amb_crowd.mp3', 0.00, 6.00, 32.5, offset=1.0, fi=0.15, fo=0.25)
bed(SFX + 'sfx_amb_crowd.mp3', 8.50, 15.50, 33.0, offset=7.0, fi=0.25, fo=0.20)
bed(SFX + 'sfx_crackles.mp3',  6.00, 8.50, 31.5, offset=2.5, fi=0.20, fo=0.25)
bed(SFX + 'sfx_wind_amb.mp3',  21.85, 28.66, 31.5, offset=3.0, fi=0.25, fo=0.25)
bed(SFX + 'sfx_crackles.mp3',  28.66, 31.48, 32.0, offset=5.0, fi=0.25, fo=0.25)
bed(SFX + 'sfx_wind_amb.mp3',  31.48, 36.35, 30.8, offset=8.0, fi=0.20, fo=0.30)

# 3. 37 Real Mixkit SFX hits (fn, t_sec, peak_under_voice_db, max_dur_s, offset_s)
CUES = [
    # Hook
    ('sfx_whoosh3.mp3',     0.00, 12.5, 0.50, 0.10),  # f0 whip from POMPEII 79 AD sign
    ('sfx_bell.mp3',        0.22, 13.5, 0.70, 0.05),  # "79 AD,"
    ('sfx_whoosh1.mp3',     1.88, 13.5, 0.50, 0.45),  # lateral sweep across Via dell'Abbondanza
    ('sfx_pop1.mp3',        2.88, 12.0, 0.40, 0.00),  # POP. 11,000 sign pops in (f86)
    ('sfx_vanish.mp3',      4.33, 12.0, 0.85, 0.25),  # "vanished overnight," street swallowed in ash
    ('sfx_whoosh2.mp3',     6.06, 13.0, 0.50, 0.45),  # whip into Modestus' bakery oven
    ('sfx_crackles.mp3',    6.50, 14.5, 0.65, 3.00),  # oven hearth crackle
    ('sfx_ding.mp3',        7.76, 13.0, 0.65, 0.00),  # "oven." hot bread ready ding

    # Vineyard setup
    ('sfx_whoosh3.mp3',     8.54, 13.5, 0.45, 0.10),  # "You see," back to street
    ('sfx_pop3.mp3',       10.10, 14.0, 0.35, 0.05),  # Vesuvius reveal
    ('sfx_whoosh1.mp3',    11.16, 13.5, 0.48, 0.45),  # fly to sunny hillside vineyard
    ('sfx_sparkle.mp3',    12.68, 13.5, 0.75, 0.05),  # "vineyards."
    ('sfx_pop2.mp3',       14.18, 13.5, 0.40, 0.00),  # steam vent hiss

    # Tremors & Wine joke
    ('sfx_rumble.mp3',     15.50, 12.0, 0.85, 0.90),  # "when the ground shook," tremor rumble
    ('sfx_ug_boom.mp3',    15.80, 11.5, 0.70, 0.05),  # heavy earth jolt
    ('sfx_pop4.mp3',       16.95, 13.0, 0.40, 0.00),  # "just shrugged."
    ('sfx_laugh.mp3',      18.10, 14.5, 0.75, 0.85),  # "Again?" chuckle
    ('sfx_wine_pour.mp3',  18.78, 12.5, 0.75, 1.10),  # "Pass the wine." pour

    # Eruption & Ash rain
    ('sfx_whoosh2.mp3',    19.94, 13.5, 0.45, 0.45),  # "Then at lunchtime,"
    ('sfx_erupt.mp3',      21.82, 10.5, 1.05, 0.10),  # "exploded." volcano blast!
    ('sfx_fire_boom.mp3',  22.00, 12.0, 0.85, 1.90),  # pyroclastic crater blast tail
    ('sfx_rocks.mp3',      23.24, 13.0, 0.90, 1.80),  # "Ash fell like grey snow," pumice clatter
    ('sfx_wind_swoosh.mp3',24.20, 14.0, 0.55, 0.15),  # grey snow gust
    ('sfx_pop3.mp3',       25.08, 13.0, 0.35, 0.05),  # "six inches an hour." measuring post pop
    ('sfx_chime.mp3',      26.92, 12.5, 0.85, 0.05),  # "Wait..." golden "?" pops

    # Shelter & Dawn Pyroclastic Surge
    ('sfx_whoosh4.mp3',    28.66, 13.0, 0.48, 0.80),  # "Many hid indoors," rush into bakery
    ('sfx_wood_hit.mp3',   29.60, 12.5, 0.40, 0.00),  # slamming wooden door shut
    ('sfx_boom_far.mp3',   31.48, 12.0, 0.80, 0.00),  # "Then at dawn," deep omen
    ('sfx_fire_whoosh.mp3',32.70, 11.5, 0.85, 0.35),  # "a scorching cloud" roar
    ('sfx_avalanche.mp3',  33.62, 12.0, 0.80, 0.70),  # "raced down the slope"
    ('sfx_car_by.mp3',     34.78, 11.5, 1.00, 0.55),  # "faster than a car." convertible race pass

    # 1748 Excavation & 81 Loaves
    ('sfx_whoosh3.mp3',    36.40, 13.0, 0.45, 0.10),  # "17 centuries later," golden dissolve
    ('sfx_stone_slide.mp3',37.30, 14.0, 0.65, 0.70),  # ancient dust & stones
    ('sfx_pick_hit.mp3',   38.30, 12.5, 0.45, 0.05),  # Tommaso's pickaxe strike
    ('sfx_collapse.mp3',   38.62, 11.5, 0.85, 1.10),  # "broke in" wall crumbles!
    ('sfx_sparkle.mp3',    39.72, 12.0, 0.90, 0.05),  # "found 81 loaves" golden glow!
    ('sfx_fanfare.mp3',    40.30, 12.5, 1.15, 0.00),  # "still in the oven." payoff triumph!
]

for fn, t, udb, dur, off in CUES:
    hit(fn, t, peak_under_voice_db=udb + 11.5, dur=dur, offset=off)

print(f'placed {len(CUES)} SFX hits ({len(CUES) / (END / 10.0):.2f} hits / 10 s)')

BL, _, _ = measure_lufs(bed_only, '/tmp/_pom_bed.wav')
print(f'bed+SFX combined: {BL:.2f} LUFS ({VL - BL:.2f} dB under voice — target 18-20 dB)')

raw_out = '/tmp/_pom_premaster.wav'
pk = float(np.abs(mix).max())
if pk > 0.96:
    mix *= np.float32(0.96 / pk)
sf.write(raw_out, mix, SR)

pass1 = subprocess.run(
    ['ffmpeg', '-v', 'info', '-i', raw_out, '-af', 'loudnorm=I=-14:TP=-2:LRA=11:print_format=json', '-f', 'null', '-'],
    capture_output=True, text=True, check=True,
).stderr
m1 = json.loads(pass1[pass1.rindex('{'):])

os.makedirs('Claude', exist_ok=True)
final_wav = 'Claude/mix.wav'
ln2 = (
    f"loudnorm=I=-14:TP=-2:LRA=11:measured_I={m1['input_i']}:measured_TP={m1['input_tp']}:"
    f"measured_LRA={m1['input_lra']}:measured_thresh={m1['input_thresh']}:offset={m1['target_offset']}:"
    f"linear=true:print_format=summary"
)
res = subprocess.run(
    ['ffmpeg', '-v', 'info', '-y', '-i', raw_out, '-af', ln2, '-ar', str(SR), '-ac', '2', '-c:a', 'pcm_s16le', final_wav],
    capture_output=True, text=True, check=True,
).stderr
for ln in res.splitlines():
    if any(k in ln for k in ('Output Integrated', 'Output True Peak', 'Output LRA')):
        print(ln.strip())
print(f'WROTE {final_wav} ({END:.3f} s = {TOTAL_FRAMES} frames @ 30 fps)')
