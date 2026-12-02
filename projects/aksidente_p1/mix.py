"""Audio mix for aksidente_p1: compressed voice + two real music cues (mood shift at the crash) + real Mixkit SFX + ambience.
python3 mix.py  ->  Claude/mix.wav   (music ~20 dB under the voice, SFX peaks ~-12 dB under the voice peak, master -14 LUFS / -2 dBTP)
"""
import subprocess, json, numpy as np, soundfile as sf, io, os
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR = 48000; SFX = 'Raw/sfx/'
def load(p, af=None):
    cmd = ['ffmpeg', '-v', 'error', '-i', p] + (['-af', af] if af else []) + ['-ac', '2', '-ar', str(SR), '-f', 'wav', '-']
    y, _ = sf.read(io.BytesIO(subprocess.run(cmd, capture_output=True, check=True).stdout), dtype='float32'); return y
def lufs(y):
    sf.write('/tmp/_l.wav', y, SR); e = subprocess.run(['ffmpeg', '-v', 'info', '-i', '/tmp/_l.wav', '-af', 'loudnorm=print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(json.loads(e[e.rindex('{'):])['input_i'])
db = lambda x: 10 ** (x / 20)
END = 68.75
N = int(END * SR)
voice = load('Raw/voice_tight.wav', 'acompressor=threshold=-24dB:ratio=3:attack=5:release=120:makeup=4,highpass=f=70')
voice = voice[:N]; voice = np.pad(voice, ((0, N - len(voice)), (0, 0)))
VL = lufs(voice); vpk = np.abs(voice).max()
mix = voice.copy()
def place(y, t, gain_db, fade_in=0.0, fade_out=0.0, dur=None):
    a = int(t * SR); y = y if dur is None else y[:int(dur * SR)]
    y = y.copy(); n = len(y)
    if fade_in: k = min(n, int(fade_in * SR)); y[:k] *= np.linspace(0, 1, k)[:, None]
    if fade_out: k = min(n, int(fade_out * SR)); y[n - k:] *= np.linspace(1, 0, k)[:, None]
    b = min(N, a + n); mix[a:b] += y[:b - a] * db(gain_db)
def bed(path, t0, t1, under_db, offset=0.0, fi=0.6, fo=0.8):
    y = load(path)[int(offset * SR):]; y = y[:int((t1 - t0) * SR)]
    L = lufs(y); place(y, t0, VL - under_db - L, fi, fo)
# music: playful ukulele for the street story, magical "Forest Treasure" for the other world (mood shift at the crash)
bed(SFX + 'music_ukulele_owies.mp3', 0.0, 5.3, 20, 0.0, 0.05, 0.4)
bed(SFX + 'music_forest_treasure.mp3', 5.1, 8.6, 20, 0.0, 0.4, 0.4)
bed(SFX + 'music_ukulele_owies.mp3', 8.4, 37.3, 20, 5.3, 0.3, 0.3)
bed(SFX + 'music_forest_treasure.mp3', 37.6, END, 20, 3.5, 1.2, 0.4)
# ambience
bed(SFX + 'street.mp3', 0.0, 5.3, 27); bed(SFX + 'street.mp3', 8.4, 37.2, 27, 6.0)
bed(SFX + 'crickets.mp3', 5.1, 8.6, 28); bed(SFX + 'crickets.mp3', 38.0, END, 28, 2.0)
# SFX hits: peak at ~-12 dB vs the voice peak (lighter ones lower)
CACHE = {}
def hit(name, t, rel=-12, dur=None, off=0.0):
    if name not in CACHE: CACHE[name] = load(SFX + name + '.mp3')
    y = CACHE[name][int(off * SR):]; y = y if dur is None else y[:int(dur * SR)]
    pk = np.abs(y).max() + 1e-9; place(y * (vpk / pk), t, rel, 0.005, 0.08)
CUES = [
    ('bikebell', 0.0, -15, 1.2), ('woosh1', 0.25, -14), ('truckhorn', 1.05, -12), ('metalhit', 1.68, -10), ('toycrash', 1.7, -12), ('blow', 1.72, -12),
    ('fallwhistle', 1.95, -15), ('woosh2', 3.05, -13), ('pop', 3.94, -14), ('swirl', 5.05, -14), ('sparkle', 5.54, -14), ('magicring', 6.74, -13), ('glitter', 7.4, -18, 1.2),
    ('woosh3', 8.5, -14), ('ding', 9.9, -16), ('spring', 10.8, -15), ('pop', 12.4, -15), ('pop', 12.56, -16), ('pop', 12.72, -15), ('pop', 12.88, -16), ('pop', 13.04, -15), ('popcluster', 13.2, -15),
    ('woosh2', 14.55, -14), ('ticktock', 14.75, -16, 1.6), ('boing', 15.36, -14), ('bikebell', 16.3, -16, 1.0),
    ('blow', 18.78, -17), ('woosh2', 20.25, -14), ('snore', 20.55, -13), ('laugh', 21.5, -17),
    ('laugh', 22.5, -14), ('laugh', 23.6, -17), ('woosh2', 24.95, -14), ('bikebell', 27.84, -15, 1.0), ('woosh2', 30.2, -14), ('woosh3', 31.2, -14), ('woosh1', 32.3, -14),
    ('truckhorn', 33.95, -10), ('suspense', 34.2, -16), ('woosh2', 35.65, -13), ('truckhorn', 36.2, -11),
    ('metalhit', 37.08, -9), ('toycrash', 37.1, -11), ('blow', 37.12, -11), ('fallwhistle', 37.4, -14), ('swirl', 38.0, -15),
    ('woosh3', 39.0, -15), ('glitter', 41.42, -17, 2.5), ('woosh1', 44.8, -15),
    ('suspense', 46.2, -16), ('pop', 47.45, -14), ('boing', 48.88, -13), ('harp', 49.8, -15), ('woosh2', 52.7, -14), ('fairybell', 54.7, -15),
    ('woosh1', 55.6, -14), ('sparkle', 57.44, -15), ('woosh2', 59.6, -14), ('magicring', 59.75, -15), ('woosh3', 61.8, -14), ('ding', 61.9, -17),
    ('woosh1', 63.85, -15), ('icicle', 64.96, -12), ('lighttrans', 67.9, -14), ('choir', 68.0, -14), ('blow', 68.06, -13),
]
for c in CUES: hit(c[0], c[1], c[2], c[3] if len(c) > 3 else None)
print(f'{len(CUES)} SFX hits = {len(CUES) / END * 10:.1f} per 10 s')
sf.write('/tmp/_pre.wav', mix, SR)
# two-pass loudnorm to -14 LUFS, -2 dBTP
e = subprocess.run(['ffmpeg', '-v', 'info', '-i', '/tmp/_pre.wav', '-af', 'loudnorm=I=-14:TP=-2:LRA=7:print_format=json', '-f', 'null', '-'], capture_output=True, text=True).stderr
m = json.loads(e[e.rindex('{'):])
af = f"loudnorm=I=-14:TP=-2:LRA=7:measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}:linear=true"
os.makedirs('Claude', exist_ok=True)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', '/tmp/_pre.wav', '-af', af, '-ar', '48000', 'Claude/mix.wav'], check=True)
print('wrote Claude/mix.wav', 'final LUFS', round(lufs(load('Claude/mix.wav')), 1))
