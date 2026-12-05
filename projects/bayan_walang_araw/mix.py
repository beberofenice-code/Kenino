"""Audio mix for bayan_walang_araw ("Ang Bayan na Ilang Taon Nang Walang Araw"):
- Compressed 1-take ElevenLabs eleven_v4 voice (Peter, Tagalog, speed 1.0x, zero clipped words)
- Two BRAND-NEW Mixkit Stock Music Free License cues (zero reuse from aksidente_p1 / orange_juice_jackpot / isla_san_juan):
    * Cue 1: Mixkit #595 "Secret Garden" (wintry pizzicato/mysterious strings, 0.00-30.75 s, hush under "Teka...")
    * Cue 2: Mixkit #691 "Holidays 2" (magical winter chimes & warm uplifting score for 2013 Solspeilet finale, 30.55-39.90 s)
- Real Mixkit mountain wind & cozy fireplace ambience
- 35 real Mixkit SFX hits across 39.90 s (~8.8 hits / 10 s, locked to word/action onsets)
- Two-pass EBU R128 loudnorm master to -14.0 LUFS / -2.0 dBTP, ending 0.28 s after "bayan." (39.62 s).

Usage: python3 projects/bayan_walang_araw/mix.py  ->  projects/bayan_walang_araw/Claude/mix.wav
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
TOTAL_FRAMES = 1197
END = TOTAL_FRAMES / 30.0  # 39.900 s (0.28 s after "bayan." @ 39.62 s)
N = int(round(END * SR))


def load(p, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-ac', '2', '-ar', str(SR), '-f', 'wav', '-']
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    y, _ = sf.read(io.BytesIO(raw), dtype='float32')
    return y


def measure_lufs(y, tmp='/tmp/_bwa_lufs.wav'):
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


# 1. Fresh music beds (~21.5 dB under voice; combined bed+SFX targets ~18-20 dB under voice)
bed(SFX + 'music_595_secret_garden.mp3', 0.00, 17.65, 21.5, offset=0.5, fi=0.08, fo=0.30)
bed(SFX + 'music_595_secret_garden.mp3', 17.55, 20.50, 26.5, offset=18.0, fi=0.20, fo=0.25)   # hush under "Teka..."
bed(SFX + 'music_595_secret_garden.mp3', 20.40, 30.75, 21.5, offset=20.9, fi=0.25, fo=0.40)
bed(SFX + 'music_691_holidays2.mp3',     30.55, END,   20.8, offset=1.0,  fi=0.35, fo=0.30)   # warm golden sun-mirror finale!

# 2. Subtle winter gorge wind & Kafé Sola cozy fireplace ambience
bed(SFX + 'amb_mountain_wind.mp3', 0.00, 17.60, 31.5, offset=1.0, fi=0.25, fo=0.35)
bed(SFX + 'amb_fireplace.mp3',     20.45, 26.40, 29.5, offset=0.5, fi=0.25, fo=0.30)
bed(SFX + 'amb_mountain_wind.mp3', 30.70, 35.80, 33.0, offset=8.0, fi=0.30, fo=0.35)

# 3. Word- & action-synced real Mixkit SFX cues (35 hits across 39.90 s = 8.77 hits / 10 s)
# Format: (filename, t_sec, peak_under_voice_db, max_dur_s, offset_s)
CUES = [
    # Act 1 Hook: snowy gorge swoop -> noon lamps -> whip to mirrors -> beam slam
    ('sfx_whoosh_wind.mp3',    0.04, 15.0, 0.70, 0.0),
    ('sfx_clock_bell.mp3',     1.80, 16.0, 1.05, 0.2),   # noon clock on "kalahating taon"
    ('sfx_switch_click.mp3',   2.33, 13.5, 0.35, 0.0),   # streetlamps click on @ f=70
    ('sfx_whoosh_fast.mp3',    3.90, 14.5, 0.50, 0.0),   # whip up to mirrors
    ('sfx_magic_ring.mp3',     5.08, 14.0, 0.65, 0.0),   # mirror flash on "salamin"
    ('sfx_impact_hit.mp3',     5.66, 13.0, 0.60, 0.0),   # beam slams plaza on "bundok!"
    ('sfx_sparkle_whoosh.mp3', 5.72, 14.5, 0.65, 0.0),

    # Act 2 Valley: Rjukan crane, 100 TAON pop, sinking sun
    ('sfx_whoosh_air.mp3',     6.56, 15.0, 0.50, 0.0),   # crane reveal
    ('sfx_pop_dry.mp3',        8.00, 14.5, 0.30, 0.0),   # "Rjukan"
    ('sfx_bass_hit.mp3',       9.32, 13.0, 0.45, 0.0),   # "100 TAON" pop
    ('sfx_pop_hard.mp3',       9.36, 14.0, 0.35, 0.0),
    ('sfx_whoosh_wind.mp3',   11.26, 15.5, 0.65, 0.0),   # sun sinks behind ridge
    ('sfx_pop_msg.mp3',       12.46, 15.5, 0.35, 0.0),   # shivering beat

    # Act 3 Cable car ride up into sunlight
    ('sfx_whoosh_arrow.mp3',  13.36, 14.5, 0.45, 0.0),   # cut to gondola
    ('sfx_mech_move.mp3',     14.10, 15.5, 1.15, 0.0),   # "cable car..." cable machinery
    ('sfx_mech_brush.mp3',    15.42, 16.0, 0.80, 0.0),   # "umakyat" rising slope
    ('sfx_harp_sweep.mp3',    16.85, 14.0, 0.90, 0.2),   # "sumilip sa araw!" sunburst
    ('sfx_bell_uplift.mp3',   17.08, 14.0, 0.85, 0.0),

    # Act 4 Teka mystery beat
    ('sfx_bell_chime.mp3',    17.82, 14.5, 0.70, 0.0),   # "Teka..." golden ?
    ('sfx_pop_hard.mp3',      19.38, 14.5, 0.35, 0.0),   # Martin raises mirror on "ibaba"

    # Act 5 Kafe Sola: plan + mockery + giant pink comb
    ('sfx_whoosh_air.mp3',    20.54, 15.0, 0.50, 0.0),   # cut to Kafe Sola
    ('sfx_pop_dry.mp3',       21.02, 14.5, 0.30, 0.0),   # blueprint unrolls
    ('sfx_laugh_crowd.mp3',   22.64, 15.0, 1.10, 0.0),   # "Tinawanan siya"
    ('sfx_laugh_cartoon.mp3', 23.48, 16.0, 0.65, 0.0),   # "'Salamin?'" chuckle
    ('sfx_boing.mp3',         24.66, 13.5, 0.55, 0.0),   # giant comb comic sweep 1
    ('sfx_mech_brush.mp3',    25.45, 15.0, 0.45, 0.0),   # comb sweep 2

    # Act 6 Classroom watch-glare analogy
    ('sfx_whoosh_fast.mp3',   26.40, 14.5, 0.50, 0.0),   # cut to classroom
    ('sfx_clock_tick.mp3',    26.85, 16.5, 0.80, 0.0),   # Lars's watch ticking
    ('sfx_fairy_glitter.mp3', 27.60, 14.5, 0.70, 0.0),   # glare bouncing off watch
    ('sfx_pop_hard.mp3',      28.30, 13.5, 0.35, 0.0),   # glare zap hits Astrid
    ('sfx_magic_sweep.mp3',   29.36, 14.0, 0.90, 0.0),   # glare grows across chalkboard

    # Act 7 Golden 2013 Solspeilet finale
    ('sfx_bell_chime.mp3',    30.76, 14.0, 0.85, 0.0),   # "Noong 2013," golden shift
    ('sfx_mech_move.mp3',     32.78, 15.0, 0.90, 0.3),   # 3 giant heliostats steer
    ('sfx_sparkle_whoosh.mp3',34.34, 13.5, 0.85, 0.0),   # sunbeam chases down gorge
    ('sfx_bass_hit.mp3',      35.25, 13.0, 0.55, 0.0),   # beam lands in square
    ('sfx_fairy_glitter.mp3', 36.30, 14.5, 0.95, 0.0),   # winter warmth sparkle
    ('sfx_harp_sweep.mp3',    37.58, 13.5, 1.35, 0.1),   # basking payoff swell
    ('sfx_bell_uplift.mp3',   38.55, 14.5, 1.25, 0.0),   # warm tail to end
]

for fn, t, udb, dur, off in CUES:
    # +7.0 dB relative offset matches Ricks subtle punch without ever drowning voice
    hit(fn, t, peak_under_voice_db=udb + 7.0, dur=dur, offset=off)

print(f'placed {len(CUES)} SFX hits ({len(CUES) / (END / 10.0):.2f} hits / 10 s)')

BL, _, _ = measure_lufs(bed_only, '/tmp/_bwa_bed.wav')
print(f'bed+SFX combined: {BL:.2f} LUFS ({VL - BL:.2f} dB under voice — target 18-20 dB)')

raw_out = '/tmp/_bwa_premaster.wav'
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
