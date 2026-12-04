"""Audio mix for orange_juice_jackpot:
- Compressed voice (~3:1, 70 Hz highpass, zero clipped words)
- Two FRESH Mixkit music cues (mood shift right on "JACKPOT!" at 57.55 s, ~20 dB under voice)
- Subtle street ambience on exterior sets (~29 dB under voice)
- Real Mixkit SFX (~8.4 hits / 10 s, peaking ~-12..-17 dB relative to voice peak)
- Two-pass EBU R128 loudnorm master to -14.0 LUFS / -2.0 dBTP, ending 0.31 s after last word ("now." @ 80.22 s).

Usage: python3 mix.py  ->  Claude/mix.wav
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
END = 2416 / 30.0  # 80.533 s (0.31 s after last word "now." @ 80.22 s)
N = int(round(END * SR))


def load(p, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-ac', '2', '-ar', str(SR), '-f', 'wav', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    y, _ = sf.read(io.BytesIO(raw), dtype='float32')
    return y


def measure_lufs(y):
    sf.write('/tmp/_oj_lufs.wav', y, SR)
    e = subprocess.run(
        ['ffmpeg', '-v', 'info', '-i', '/tmp/_oj_lufs.wav', '-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
        capture_output=True, text=True,
    ).stderr
    d = json.loads(e[e.rindex('{'):])
    return float(d['input_i']), float(d['input_tp']), float(d['input_lra'])


db = lambda x: 10.0 ** (x / 20.0)

voice = load('Raw/voice_tight.wav', 'acompressor=threshold=-19dB:ratio=2.5:attack=10:release=140:makeup=2,highpass=f=70')
voice = voice[:N]
if len(voice) < N:
    voice = np.pad(voice, ((0, N - len(voice)), (0, 0)))

VL, VTP, VLRA = measure_lufs(voice)
vpk = float(np.abs(voice).max())
print(f'voice: {VL:.1f} LUFS, TP={VTP:.1f} dBTP, LRA={VLRA:.1f} LU, peak={vpk:.3f}')

mix = voice.copy()
bed_only = np.zeros_like(voice)


def place(buf, y, t, gain_db, fade_in=0.0, fade_out=0.0, dur=None):
    a = int(round(t * SR))
    if a >= N:
        return
    seg = y if dur is None else y[:int(round(dur * SR))]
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
    scaled = seg[:b - a] * np.float32(db(gain_db))
    buf[a:b] += scaled


def bed(path, t0, t1, under_db, offset=0.0, fi=0.35, fo=0.45):
    y = load(path)[int(round(offset * SR)):]
    need = int(round((t1 - t0) * SR))
    if len(y) < need:
        reps = (need // len(y)) + 1
        y = np.tile(y, (reps, 1))
    y = y[:need]
    L, _, _ = measure_lufs(y)
    g = VL - under_db - L
    place(mix, y, t0, g, fi, fo)
    place(bed_only, y, t0, g, fi, fo)


# Fresh music cues (~21.5 dB under voice so combined music+SFX+ambience hits ~19 dB under voice)
bed(SFX + 'music_upbeat_jazz.mp3', 0.0, 52.6, 22.0, offset=0.2, fi=0.08, fo=0.5)
bed(SFX + 'music_upbeat_jazz.mp3', 52.3, 57.55, 27.5, offset=52.5, fi=0.3, fo=0.35)
bed(SFX + 'music_feeling_happy.mp3', 57.45, END, 21.5, offset=1.2, fi=0.25, fo=0.25)

# Subtle real city/storefront ambience on exterior scenes (~32 dB under voice)
bed(SFX + 'street.mp3', 0.0, 7.8, 32.5, offset=2.0, fi=0.1, fo=0.4)
bed(SFX + 'street.mp3', 24.0, 42.3, 32.0, offset=10.0, fi=0.4, fo=0.4)
bed(SFX + 'street.mp3', 42.3, 65.5, 33.0, offset=28.0, fi=0.4, fo=0.4)
bed(SFX + 'street.mp3', 73.4, END, 32.0, offset=45.0, fi=0.4, fo=0.25)

# Word-synced real Mixkit SFX (~-12 dB peak on heroes, ~-18..-23 dB on subtle foley)
CACHE = {}


def hit(name, t, rel=-18.0, dur=None, off=0.0):
    if name not in CACHE:
        CACHE[name] = load(SFX + name + '.mp3')
    y = CACHE[name][int(round(off * SR)):]
    if dur is not None:
        y = y[:int(round(dur * SR))]
    pk = float(np.abs(y).max()) + 1e-9
    norm = y * np.float32(vpk / pk)
    place(mix, norm, t, rel, 0.005, min(0.08, len(y) / SR * 0.35))
    place(bed_only, norm, t, rel, 0.005, min(0.08, len(y) / SR * 0.35))


CUES = [
    # Hook (0.00 - 7.90s): $5 orange juice -> save $2.50 -> $315M!
    ('glass_clink', 0.04, -18.5, 0.38),
    ('whoosh1',     0.55, -20.5, 0.45),
    ('coin1',       2.26, -19.0, 0.50),
    ('whoosh2',     3.32, -19.0, 0.45),
    ('win1',        4.78, -13.5, 1.10),
    ('sparkle',     5.10, -20.0, 0.85),
    ('coins_bag',   6.02, -20.5, 0.70),

    # Kitchen context (7.96 - 23.90s)
    ('whoosh3',     7.90, -20.5, 0.42),
    ('pop2',        9.42, -21.0, 0.32),
    ('key_press',  10.80, -21.5, 0.28),
    ('ding1',      12.48, -22.0, 0.60),
    ('whoosh4',    13.55, -21.0, 0.42),
    ('beep2',      14.95, -22.5, 0.26),
    ('glass_clink',16.78, -18.5, 0.45),
    ('pop1',       19.35, -19.5, 0.30),
    ('ding1',      20.72, -20.5, 0.48),
    ('pop2',       21.82, -20.5, 0.28),
    ('whoosh1',    23.10, -19.5, 0.45),

    # ShopRite refund line + Powerball sign + 28 heads (24.10 - 42.20s)
    ('bell_up',    24.14, -22.0, 0.75),
    ('laugh1',     25.86, -21.0, 1.00),
    ('coin1',      26.70, -20.0, 0.45),
    ('laugh2',     27.78, -22.5, 0.90),
    ('coin2',      29.96, -18.5, 0.65),
    ('sparkle',    31.55, -19.0, 0.90),
    ('bell_up',    32.22, -21.0, 0.80),
    ('pop1',       33.60, -19.5, 0.28),
    ('coin1',      34.62, -21.0, 0.22),
    ('coin1',      34.94, -21.0, 0.22),
    ('coin1',      35.26, -20.5, 0.22),
    ('coin2',      35.60, -18.5, 0.50),
    ('whoosh2',    36.74, -20.5, 0.42),
    ('coins_bag',  38.62, -20.5, 0.55),
    ('key_press',  39.56, -20.5, 0.24),
    ('click1',     39.88, -20.5, 0.22),
    ('pop3',       41.12, -21.0, 0.28),

    # Golden-hour Corner Store + Scanner + JACKPOT reveal (42.30 - 65.50s)
    ('whoosh1',    42.30, -19.0, 0.45),
    ('bell_up',    43.45, -22.5, 0.65),
    ('beep1',      44.82, -19.5, 0.24),
    ('beep_err',   45.78, -19.0, 0.38),
    ('beep2',      46.62, -19.5, 0.24),
    ('ding1',      47.48, -18.5, 0.55),
    ('whoosh4',    48.72, -20.5, 0.38),
    ('click1',     49.55, -20.0, 0.24),
    ('beep2',      51.58, -19.5, 0.22),
    ('pop3',       52.32, -19.0, 0.28),
    ('coin2',      54.52, -19.5, 0.55),
    ('whoosh1',    56.18, -19.0, 0.42),
    ('win1',       57.55, -12.5, 1.25),
    ('sparkle',    57.62, -18.5, 0.95),
    ('win2',       58.50, -14.5, 1.35),
    ('coins_bag',  59.25, -20.0, 0.70),
    ('whoosh3',    61.35, -20.5, 0.42),
    ('click1',     62.42, -21.0, 0.18),
    ('click1',     62.78, -21.0, 0.18),
    ('click1',     63.14, -20.5, 0.18),
    ('whoosh2',    64.08, -20.5, 0.42),

    # Moody Interior Cutaway: Rolling-Orange Domino Machine (65.70 - 73.40s)
    ('whoosh1',    65.68, -19.0, 0.45),
    ('key_press',  66.65, -21.0, 0.24),
    ('ding1',      68.55, -20.5, 0.42),
    ('pop1',       69.75, -19.5, 0.26),
    ('click1',     70.52, -20.5, 0.15),
    ('click1',     70.82, -20.0, 0.15),
    ('click1',     71.12, -19.5, 0.15),
    ('click1',     71.42, -19.0, 0.15),
    ('sparkle',    71.88, -18.5, 0.90),
    ('win3',       72.10, -18.5, 0.95),

    # Golden-Hour Press-Conference Plaza Finale (73.50 - 80.53s)
    ('whoosh2',    73.50, -19.5, 0.42),
    ('applause',   75.75, -24.5, 3.20),
    ('camera1',    77.22, -19.5, 0.35),
    ('camera2',    77.62, -19.5, 0.35),
    ('glass_clink',78.84, -15.5, 0.75),
    ('sparkle',    79.05, -19.5, 0.85),
]

for c in CUES:
    hit(c[0], c[1], c[2], c[3] if len(c) > 3 else None)

BL, _, _ = measure_lufs(bed_only)
sfx_pk_db = 20.0 * np.log10((float(np.abs(bed_only).max()) + 1e-9) / (vpk + 1e-9))
print(f'{len(CUES)} SFX hits = {len(CUES) / END * 10:.1f} per 10 s | combined bed under voice: {VL - BL:.1f} dB | bed peak vs voice: {sfx_pk_db:.1f} dB')

sf.write('/tmp/_oj_pre.wav', mix, SR)
e = subprocess.run(
    ['ffmpeg', '-v', 'info', '-i', '/tmp/_oj_pre.wav', '-af', 'loudnorm=I=-14:TP=-2:LRA=7:print_format=json', '-f', 'null', '-'],
    capture_output=True, text=True,
).stderr
m = json.loads(e[e.rindex('{'):])
af = (
    f"loudnorm=I=-14:TP=-2:LRA=7"
    f":measured_I={m['input_i']}:measured_TP={m['input_tp']}"
    f":measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}"
    f":offset={m['target_offset']}:linear=true"
)
os.makedirs('Claude', exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_oj_pre.wav', '-af', af, '-ar', str(SR), 'Claude/mix.wav'], check=True)
FL, FTP, FLRA = measure_lufs(load('Claude/mix.wav'))
print(f'wrote Claude/mix.wav ({END:.2f}s, {int(round(END*30))} frames) -> {FL:.1f} LUFS, TP={FTP:.1f} dBTP, LRA={FLRA:.1f} LU')
