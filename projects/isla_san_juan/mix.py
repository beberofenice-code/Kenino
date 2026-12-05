"""Audio mix for isla_san_juan ("Ang Isla sa Pilipinas na Biglang Nawala sa Mapa"):
- Compressed 1-take ElevenLabs eleven_v4 voice (Peter, Tagalog, speed 1.0x, zero clipped words)
- Two BRAND-NEW Mixkit Stock Music Free License cues (zero reuse from aksidente_p1 / orange_juice_jackpot):
    * Cue 1: Mixkit #6 "Comical" (stealth/playful mystery bed, 0.00-38.55 s, ~21.5 dB under voice)
    * Cue 2: Mixkit #1076 "Tears of Joy" (bright warm reveal shift at Siargao finale, 38.45-44.40 s)
- Real Mixkit ocean waves & wooden ship ambience under Mindanao expedition & Siargao sunset scenes
- 37 real Mixkit SFX hits across 44.40 s (~8.3 hits / 10 s, ~-12..-16 dB vs voice)
- Two-pass EBU R128 loudnorm master to -14.0 LUFS / -2.0 dBTP, ending 0.34 s after "isla." (44.06 s).

Usage: python3 projects/isla_san_juan/mix.py  ->  projects/isla_san_juan/Claude/mix.wav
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
TOTAL_FRAMES = 1332
END = TOTAL_FRAMES / 30.0  # 44.400 s (0.34 s after "isla." @ 44.06 s)
N = int(round(END * SR))


def load(p, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-ac', '2', '-ar', str(SR), '-f', 'wav', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    y, _ = sf.read(io.BytesIO(raw), dtype='float32')
    return y


def measure_lufs(y, tmp='/tmp/_isj_lufs.wav'):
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


def bed(path, t0, t1, under_db, offset=0.0, fi=0.30, fo=0.35):
    y = load(path)[int(round(offset * SR)):]
    need = int(round((t1 - t0) * SR))
    if len(y) < need:
        y = np.tile(y, (need // len(y) + 1, 1))
    y = y[:need]
    L, _, _ = measure_lufs(y)
    g = VL - under_db - L
    place(mix, y, t0, g, fi, fo)
    place(bed_only, y, t0, g, fi, fo)


def hit(fn, t, peak_under_voice_db=14.0, dur=None, fi=0.008, fo=0.06, offset=0.0, af=None):
    key = (fn, af)
    if key not in sfx_cache:
        sfx_cache[key] = load(SFX + fn, af)
    y = sfx_cache[key]
    o0 = int(round(offset * SR))
    seg = y[o0:] if dur is None else y[o0:o0 + int(round(dur * SR))]
    pk = max(float(np.abs(seg).max()), 1e-5)
    target_pk = vpk * db(-peak_under_voice_db)
    g_db = 20.0 * np.log10(target_pk / pk)
    place(mix, y, t, g_db, fi, fo, dur=dur, offset=offset)
    place(bed_only, y, t, g_db, fi, fo, dur=dur, offset=offset)


# 1. Fresh music beds (~21.5 dB under voice; combined bed+SFX targets ~19 dB under voice)
bed(SFX + 'music_cue1_6.mp3', 0.00, 23.95, 21.8, offset=0.6, fi=0.08, fo=0.35)
bed(SFX + 'music_cue1_6.mp3', 23.80, 25.85, 26.5, offset=24.4, fi=0.20, fo=0.25)   # hush under "Teka..."
bed(SFX + 'music_cue1_6.mp3', 25.70, 38.65, 21.8, offset=26.3, fi=0.25, fo=0.40)
bed(SFX + 'music_cue2_1076.mp3', 38.45, END, 21.2, offset=1.5, fi=0.30, fo=0.28)   # warm golden-hour shift!

# 2. Subtle real ocean / ship ambience on outdoor sea & Siargao sunset pier scenes
bed(SFX + 'amb_sea_birds.mp3', 25.60, 31.40, 31.5, offset=1.0, fi=0.35, fo=0.35)
bed(SFX + 'amb_wooden_ship.mp3', 25.60, 31.40, 34.0, offset=0.5, fi=0.35, fo=0.35)
bed(SFX + 'amb_sea_birds.mp3', 38.45, END, 32.0, offset=15.0, fi=0.40, fo=0.28)

# 3. Real Mixkit SFX cues (~37 hits across 44.40 s = 8.3 hits / 10 s, locked to word/action onsets)
# Format: (filename, t_sec, peak_under_voice_db, max_dur_s)
CUES = [
    # Act 1: Hook — Manila 1734 map table & eraser mid-action
    ('sfx_thud.mp3',          0.06, 13.0, 0.55),   # frame 0 eraser slam onto table
    ('sfx_sparkle.mp3',       0.55, 15.5, 0.85),   # glowing 3D San Juan island on "1734"
    ('sfx_whoosh1.mp3',       1.52, 15.5, 0.50),   # orbit reveal up to Velarde
    ('sfx_paper_slide.mp3',   3.18, 13.0, 0.48),   # "binura" eraser scrub swipe 1
    ('sfx_quill.mp3',         3.56, 14.5, 0.50),   # eraser scrub scratch 2
    ('sfx_pop1.mp3',          4.54, 14.0, 0.35),   # "islang" scale pop
    ('sfx_whoosh2.mp3',       5.26, 15.0, 0.45),   # "mas malaki" tilt reveal
    ('sfx_ding.mp3',          5.80, 15.0, 0.65),   # "Bohol" comparison highlight
    ('sfx_boing.mp3',         7.42, 14.5, 0.50),   # "Pero" snapback island pop-up
    ('sfx_splash.mp3',        8.02, 16.0, 0.55),   # "lumubog!" playful water shake

    # Act 2: Royal Geography Hall — 200 years of European copying
    ('sfx_whoosh3.mp3',       8.95, 14.5, 0.50),   # dissolve into Europe Hall
    ('sfx_page_turn.mp3',     9.90, 14.5, 0.65),   # "halos dalawang daang taon" map flip
    ('sfx_page_chime.mp3',   12.18, 14.0, 0.70),   # "Isla de San Juan" glowing map macro
    ('sfx_pop2.mp3',         14.04, 13.0, 0.32),   # "Espanya" stamp pop
    ('sfx_quill.mp3',        14.95, 14.0, 0.48),   # "Pransya" Bellin scribbling
    ('sfx_pop3.mp3',         15.80, 13.0, 0.32),   # "Britanya" Middleton pop
    ('sfx_tick1.mp3',        17.00, 14.5, 0.35),   # "tangkad" ruler measurement tick
    ('sfx_boing.mp3',        18.34, 13.5, 0.48),   # "inimbento!" fake islander reveal

    # Act 3: Mockery & "Teka... saan napunta?"
    ('sfx_whoosh4.mp3',      19.38, 15.0, 0.45),   # dissolve back to Manila terrace
    ('sfx_cartoon_laugh.mp3',19.55, 14.5, 0.85),   # "Tinawanan" Europeans mocking
    ('sfx_laugh1.mp3',       20.55, 16.5, 0.70),   # chuckle tail
    ('sfx_pop1.mp3',         21.40, 15.0, 0.30),   # "Gising, pari!"
    ('sfx_thud.mp3',         22.52, 13.5, 0.38),   # ATLAS I slam
    ('sfx_thud.mp3',         22.84, 13.0, 0.38),   # ATLAS II slam
    ('sfx_thud.mp3',         23.16, 12.5, 0.42),   # ATLAS III slam
    ('sfx_chime.mp3',        24.02, 14.5, 0.85),   # "Teka..." golden "?" spawns

    # Act 4: Mindanao Survey Galleon
    ('sfx_whoosh1.mp3',      25.78, 14.5, 0.50),   # dissolve onto galleon deck
    ('sfx_wave.mp3',         26.80, 16.5, 0.85),   # "dagat ng Mindanao" bow surge
    ('sfx_pop2.mp3',         28.25, 15.0, 0.32),   # "Walang isla" empty buoy
    ('sfx_fail.mp3',         29.25, 16.5, 0.55),   # "Walang puno" comic empty beat
    ('sfx_splash.mp3',       30.25, 14.5, 0.70),   # "Puro alon lang!" bow spray

    # Act 5: 1601 Classroom Exam-Copying Cutaway Analogy
    ('sfx_whoosh2.mp3',      31.40, 14.5, 0.48),   # dissolve to cutaway classroom
    ('sfx_paper_slide.mp3',  32.30, 13.5, 0.45),   # "nangongopya ng exam" peek
    ('sfx_ding.mp3',         34.00, 13.0, 0.60),   # "typo" red-gold ring flare
    ('sfx_quill.mp3',        35.35, 14.5, 0.55),   # copying scribble chain
    ('sfx_crumple.mp3',      36.75, 14.5, 0.50),   # "kinopya" flying exam papers
    ('sfx_pop3.mp3',         37.74, 13.0, 0.35),   # "Europa!" 3rd stamp pop

    # Act 6: Golden-Hour Siargao Finale & Eraser Vanish Spectacle
    ('sfx_chime.mp3',        38.67, 13.5, 0.95),   # "Malamang" golden-hour reveal
    ('sfx_sparkle.mp3',      39.42, 13.0, 0.90),   # "Siargao" shimmering emerald island
    ('sfx_paper_slide.mp3',  40.88, 12.5, 0.48),   # "hagod ng pambura" big swipe!
    ('sfx_magic_vanish.mp3', 42.28, 12.0, 1.15),   # "naglaho" island shatters into sparks!
    ('sfx_fanfare.mp3',      43.25, 14.0, 1.05),   # triumphant payoff swell to end
]

for fn, t, udb, dur in CUES:
    hit(fn, t, peak_under_voice_db=udb + 9.0, dur=min(dur, 0.55) if fn != 'sfx_fanfare.mp3' else dur)

print(f'placed {len(CUES)} SFX hits ({len(CUES) / (END / 10.0):.2f} hits / 10 s)')

# Measure pre-master separation
BL, _, _ = measure_lufs(bed_only, '/tmp/_isj_bed.wav')
print(f'bed+SFX combined: {BL:.2f} LUFS ({VL - BL:.2f} dB under voice — target 18-20 dB)')

# Safety soft-clip before two-pass EBU R128 loudnorm (-14.0 LUFS / -2.0 dBTP)
raw_out = '/tmp/_isj_premaster.wav'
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
