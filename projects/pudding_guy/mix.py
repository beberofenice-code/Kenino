"""Audio mix for pudding_guy: compressed voice, two fresh Mixkit cues (shift at twist 41.94 s),\nword-synced Mixkit SFX, two-pass loudnorm to -14 LUFS / -2 dBTP. Usage: python3 mix.py -> Claude/mix.wav\n"""
import io
import json
import os
import subprocess
import numpy as np
import soundfile as sf

os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
SFX = 'Raw/sfx/'
END = 2057 / 30.0  # 68.567 s (0.3 s after last word "laughed." ends @ 68.27 s)
N = int(round(END * SR))


def load(p, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-ac', '2', '-ar', str(SR), '-f', 'wav', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    y, _ = sf.read(io.BytesIO(raw), dtype='float32')
    return y


def measure_lufs(y):
    sf.write('/tmp/_pg_lufs.wav', y, SR)
    e = subprocess.run(
        ['ffmpeg', '-v', 'info', '-i', '/tmp/_pg_lufs.wav', '-af', 'loudnorm=print_format=json', '-f', 'null', '-'],
        capture_output=True, text=True,
    ).stderr
    d = json.loads(e[e.rindex('{'):])
    return float(d['input_i']), float(d['input_tp']), float(d['input_lra'])


db = lambda x: 10.0 ** (x / 20.0)

voice = load('Raw/voice_tight2.wav', 'acompressor=threshold=-19dB:ratio=2.5:attack=10:release=140:makeup=2,highpass=f=70')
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


# Two FRESH Mixkit cues; mood shift on the twist "You see, he drives..." (41.94 s)
bed(SFX + 'music_kidding_around.mp3', 0.0, 42.05, 21.5, offset=0.3, fi=0.06, fo=0.35)
bed(SFX + 'music_music_and_life.mp3', 41.85, END, 21.0, offset=0.8, fi=0.25, fo=0.30)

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
    # hook: 12,000 cups -> never eats one -> 1999
    ('whoosh1',      0.02, -19.0, 0.45),
    ('coins',        0.40, -21.0, 0.60),
    ('pop1',         1.62, -19.5, 0.30),
    ('pop2',         2.30, -20.5, 0.28),
    ('boing',        3.40, -19.0, 0.55),
    ('hard_pop',     4.84, -20.0, 0.25),
    ('whoosh2',      5.56, -20.0, 0.42),
    ('ding1',        6.10, -21.0, 0.55),
    # aisle 7 + tiny print
    ('fly_buzz',     7.30, -27.0, 2.40),
    ('page_turn',    8.96, -21.0, 0.40),
    ('whoosh3',     10.33, -20.5, 0.40),
    ('magic_coin',  11.70, -19.5, 0.80),
    ('jet_over',    13.12, -24.0, 1.10),
    ('coin_game',   14.68, -20.0, 0.45),
    ('key_press',   16.48, -21.0, 0.22),
    ('key_press',   16.86, -21.0, 0.22),
    ('whoosh4',     17.74, -20.0, 0.40),
    ('papers',      18.30, -22.0, 0.90),
    # checkout
    ('beep1',       19.36, -20.5, 0.22),
    ('beep1',       19.70, -20.5, 0.22),
    ('click1',      20.58, -21.0, 0.20),
    ('hard_pop',    21.90, -20.5, 0.22),
    ('dazzle_birds',22.86, -20.0, 0.90),
    ('laugh_cartoon',24.96, -22.5, 0.80),
    # lot: week two
    ('car_start',   25.80, -21.0, 1.40),
    ('whoosh1',     26.54, -20.0, 0.45),
    ('paper_quick', 28.96, -21.0, 0.35),
    ('kid_laugh',   30.00, -21.5, 1.20),
    ('metal_drop',  31.10, -18.5, 0.60),
    ('crowd_laugh', 32.28, -23.0, 1.00),
    # home: towers
    ('wood_hit',    34.40, -17.5, 0.40),
    ('boing',       34.45, -21.0, 0.50),
    ('whoosh2',     35.28, -20.5, 0.40),
    ('pop3',        35.76, -20.5, 0.28),
    ('tick_tock',   36.40, -24.0, 1.60),
    ('ding1',       38.06, -20.0, 0.55),
    ('hard_pop',    39.10, -19.5, 0.22),
    ('scissors',    40.06, -22.0, 0.70),
    # twist: hall
    ('whoosh3',     41.94, -19.0, 0.45),
    ('clapping',    42.40, -27.0, 1.40),
    ('whoosh4',     43.54, -21.0, 0.38),
    ('scissors',    44.72, -21.0, 0.80),
    ('papers',      45.40, -22.5, 0.70),
    ('pop2',        46.68, -20.5, 0.26),
    ('coins',       48.32, -20.0, 0.55),
    ('pop1',        49.86, -20.5, 0.26),
    ('jet_rumble',  50.78, -24.0, 1.30),
    # office: count
    ('click2',      52.42, -21.0, 0.20),
    ('click2',      52.80, -21.0, 0.20),
    ('click2',      53.04, -20.5, 0.20),
    ('magic_coin',  53.42, -18.0, 0.90),
    ('coin_prize',  55.52, -16.5, 1.10),
    ('whoosh1',     56.48, -20.0, 0.45),
    ('melodic_gold',57.74, -18.5, 1.00),
    ('wood_hit',    59.42, -18.0, 0.40),
    ('money_bag',   60.22, -19.5, 0.60),
    ('coins',       62.04, -19.0, 0.70),
    # cabin + finale flyover
    ('seatbelt',    63.96, -21.0, 0.80),
    ('page_turn',   65.30, -21.5, 0.35),
    ('jet_over',    66.30, -18.0, 2.20),
    ('crowd_laugh', 67.86, -25.0, 0.60),
]

for c in CUES:
    hit(c[0], c[1], c[2], c[3] if len(c) > 3 else None)

BL, _, _ = measure_lufs(bed_only)
sfx_pk_db = 20.0 * np.log10((float(np.abs(bed_only).max()) + 1e-9) / (vpk + 1e-9))
print(f'{len(CUES)} SFX hits = {len(CUES) / END * 10:.1f} per 10 s | combined bed under voice: {VL - BL:.1f} dB | bed peak vs voice: {sfx_pk_db:.1f} dB')

sf.write('/tmp/_pg_pre.wav', mix, SR)
e = subprocess.run(
    ['ffmpeg', '-v', 'info', '-i', '/tmp/_pg_pre.wav', '-af', 'loudnorm=I=-14:TP=-2:LRA=7:print_format=json', '-f', 'null', '-'],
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
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_pg_pre.wav', '-af', af, '-ar', str(SR), 'Claude/mix.wav'], check=True)
FL, FTP, FLRA = measure_lufs(load('Claude/mix.wav'))
print(f'wrote Claude/mix.wav ({END:.2f}s, {int(round(END*30))} frames) -> {FL:.1f} LUFS, TP={FTP:.1f} dBTP, LRA={FLRA:.1f} LU')
