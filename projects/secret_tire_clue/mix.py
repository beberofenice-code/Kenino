"""Build the 12.0s mastered audio mix for 'The Secret Tire Clue' (24fps, 288 frames).

Combines:
- Crisp compressed voiceover (projects/secret_tire_clue/work/voice_raw.mp3)
- Subtle sunlit urban street ambience (soft air/breeze + faint distant city warmth + morning bird chirps)
- Light playful pizzicato-style musical bed (~20 dB under voice) with mood shift at golden hour (3.2s)
- Frame-synced procedural foley SFX:
  * Chalk-wiping cloth scrubs (0.28-1.85s)
  * Smug pop/ding (2.22s)
  * Driver hustle footsteps (2.85-3.42s)
  * Golden-hour time-lapse whoosh + parking meter EXPIRED flag clack (3.20-4.05s)
  * Warden crisp footsteps on herringbone brick (3.65-4.55s)
  * Leather notebook flip + paper page rustle (5.40-5.78s)
  * Clock tick & red-hand snap (6.15-6.52s)
  * Camera whip-whoosh into wheel (7.70-8.05s)
  * Warm amber clue reveal swell & shimmer chime (8.80-10.55s)
  * Pull-back whip-whoosh (10.45-10.82s)
  * Five rapid crisp paper ticket-slap flutters + punchline glock sting (10.82-11.55s)

Masters final WAV via ffmpeg loudnorm to -14 LUFS, true peak -2 dBTP, 48 kHz stereo.
"""
import math
import os
import subprocess
import wave
import numpy as np

ROOT = os.path.dirname(os.path.abspath(__file__))
WORK = os.path.join(ROOT, "work")
SR = 48000
DUR = 12.0
N = int(SR * DUR)

rng = np.random.default_rng(42)

def _load_voice_mono(mp3_path):
    raw_wav = os.path.join(WORK, "_voice_48k.wav")
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", mp3_path,
        "-ac", "1", "-ar", str(SR),
        "-af", "highpass=f=85,acompressor=threshold=-18dB:ratio=3.2:attack=8:release=90:makeup=4,alimiter=limit=0.92",
        raw_wav,
    ], check=True)
    with wave.open(raw_wav, "rb") as wf:
        data = np.frombuffer(wf.readframes(wf.getnframes()), dtype=np.int16).astype(np.float64) / 32768.0
    out = np.zeros(N, dtype=np.float64)
    k = min(N, len(data))
    out[:k] = data[:k]
    return out

def _bandpass(x, f_lo, f_hi):
    X = np.fft.rfft(x)
    freqs = np.fft.rfftfreq(len(x), 1.0 / SR)
    mask = ((freqs >= f_lo) & (freqs <= f_hi)).astype(np.float64)
    # Soft cosine roll-off skirts
    lo_w = max(20.0, f_lo * 0.35)
    hi_w = max(40.0, f_hi * 0.35)
    m_lo = np.clip((freqs - (f_lo - lo_w)) / lo_w, 0.0, 1.0)
    m_hi = np.clip(((f_hi + hi_w) - freqs) / hi_w, 0.0, 1.0)
    mask = (0.5 - 0.5 * np.cos(np.pi * m_lo)) * (0.5 - 0.5 * np.cos(np.pi * m_hi))
    return np.fft.irfft(X * mask, n=len(x))

def _add(buf, sig, t0, gain=1.0, pan=0.0):
    i0 = int(t0 * SR)
    if i0 >= N or i0 + len(sig) <= 0:
        return
    s0 = max(0, -i0)
    d0 = max(0, i0)
    ln = min(len(sig) - s0, N - d0)
    gL = gain * math.cos((pan + 1.0) * math.pi * 0.25) * math.sqrt(2.0)
    gR = gain * math.sin((pan + 1.0) * math.pi * 0.25) * math.sqrt(2.0)
    seg = sig[s0:s0 + ln]
    buf[d0:d0 + ln, 0] += seg * gL
    buf[d0:d0 + ln, 1] += seg * gR

def sfx_chalk_scrub(dur=0.22):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.sin(np.pi * t / dur) ** 1.4
    ns = rng.standard_normal(len(t))
    grit = _bandpass(ns, 1400, 5600) * 0.75 + _bandpass(ns, 550, 1300) * 0.35
    # Subtle rubbery squeak resonance
    sq = np.sin(2 * np.pi * (920 + 260 * np.sin(np.pi * t / dur)) * t) * 0.08
    return (grit + sq) * env

def sfx_whoosh(dur=0.38, f0=180, f1=1400, down=False):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    u = t / dur
    env = (np.sin(np.pi * u) ** 1.8)
    ns = rng.standard_normal(len(t))
    lo = _bandpass(ns, f0, (f0 + f1) * 0.45)
    hi = _bandpass(ns, (f0 + f1) * 0.45, f1)
    w = (1.0 - u) if down else u
    return (lo * (1.0 - w * 0.7) + hi * (0.25 + w * 0.9)) * env

def sfx_footstep(bright=1.0):
    dur = 0.085
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    ns = rng.standard_normal(len(t))
    thud = np.sin(2 * np.pi * (145 - 65 * t / dur) * t) * np.exp(-t * 48)
    tap = _bandpass(ns, 900 * bright, 3600 * bright) * np.exp(-t * 68)
    return thud * 0.55 + tap * 0.65

def sfx_paper_flip(dur=0.24):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    ns = rng.standard_normal(len(t))
    env = np.exp(-((t - dur * 0.32) / (dur * 0.24)) ** 2) + 0.55 * np.exp(-((t - dur * 0.70) / (dur * 0.16)) ** 2)
    crisp = _bandpass(ns, 1900, 7800) * 0.8 + _bandpass(ns, 600, 1800) * 0.3
    return crisp * env

def sfx_ticket_slap():
    dur = 0.095
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    ns = rng.standard_normal(len(t))
    snap = _bandpass(ns, 1800, 7200) * np.exp(-t * 58)
    flutter = _bandpass(ns, 800, 2600) * np.exp(-t * 28) * (0.6 + 0.4 * np.sin(2 * np.pi * 65 * t))
    return snap * 0.9 + flutter * 0.4

def sfx_tick(freq=1850):
    dur = 0.045
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    return (np.sin(2 * np.pi * freq * t) + 0.45 * np.sin(2 * np.pi * freq * 2.13 * t)) * np.exp(-t * 95)

def sfx_pop(f0=380, f1=780, dur=0.11):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f = f0 + (f1 - f0) * (t / dur) ** 0.7
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * np.exp(-t * 26)

def sfx_chime(freqs, dur=1.45):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    out = np.zeros_like(t)
    att = np.clip(t / 0.04, 0.0, 1.0)
    for idx, f in enumerate(freqs):
        dec = np.exp(-t * (1.8 + idx * 0.35))
        out += (np.sin(2 * np.pi * f * t) + 0.25 * np.sin(2 * np.pi * f * 2.0 * t)) * dec / (1.0 + idx * 0.35)
    return out * att

def sfx_bird_chirp():
    dur = 0.16
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    f = 3100 + 1150 * np.sin(np.pi * t / dur) + 320 * np.sin(6 * np.pi * t / dur)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph) * (np.sin(np.pi * t / dur) ** 1.5)

def sfx_pizz(freq, dur=0.28):
    t = np.linspace(0, dur, int(SR * dur), endpoint=False)
    env = np.clip(t / 0.005, 0.0, 1.0) * np.exp(-t * 9.5)
    return (np.sin(2 * np.pi * freq * t) + 0.35 * np.sin(2 * np.pi * freq * 2 * t) * np.exp(-t * 8) + 0.12 * np.sin(2 * np.pi * freq * 3 * t) * np.exp(-t * 14)) * env

def main():
    voice = _load_voice_mono(os.path.join(WORK, "voice_raw.mp3"))
    mix = np.zeros((N, 2), dtype=np.float64)

    # 1) Voice center channel (primary focus)
    mix[:, 0] += voice * 0.92
    mix[:, 1] += voice * 0.92

    # 2) Subtle sunlit urban street ambience (soft air breeze + warm distant city bed)
    ns_l = rng.standard_normal(N)
    ns_r = rng.standard_normal(N)
    amb_l = _bandpass(ns_l, 90, 520) * 0.018 + _bandpass(ns_l, 600, 2600) * 0.0045
    amb_r = _bandpass(ns_r, 90, 520) * 0.018 + _bandpass(ns_r, 600, 2600) * 0.0045
    t_all = np.linspace(0, DUR, N, endpoint=False)
    fade_io = np.clip(t_all / 0.25, 0, 1) * np.clip((DUR - t_all) / 0.30, 0, 1)
    # Dip ambient gently during dramatic dimmed reveal (8.6-10.5s)
    reveal_dip = 1.0 - 0.55 * np.exp(-((t_all - 9.55) / 0.85) ** 2)
    mix[:, 0] += amb_l * fade_io * reveal_dip
    mix[:, 1] += amb_r * fade_io * reveal_dip
    # Two distant cheerful morning birds in Beat 1
    _add(mix, sfx_bird_chirp(), 0.32, gain=0.014, pan=-0.55)
    _add(mix, sfx_bird_chirp(), 0.54, gain=0.010, pan=-0.48)
    _add(mix, sfx_bird_chirp(), 2.48, gain=0.011, pan=0.52)

    # 3) Subtle sneaky-playful pizzicato underscore (~20 dB below voice, mood shifts at golden hour!)
    # C major sneaky morning (0-3.2s) -> A minor curious investigation (3.6-8.4s) -> D minor reveal tension -> C7 punchline
    notes_morning = [
        (0.00, 261.63), (0.375, 329.63), (0.75, 392.00), (1.125, 329.63),
        (1.50, 293.66), (1.875, 349.23), (2.25, 440.00), (2.625, 392.00),
    ]
    notes_golden = [
        (3.75, 220.00), (4.125, 261.63), (4.50, 329.63), (4.875, 261.63),
        (5.25, 246.94), (5.625, 293.66), (6.00, 349.23), (6.375, 329.63),
        (6.75, 220.00), (7.125, 261.63), (7.50, 329.63), (7.875, 392.00),
    ]
    for tt, fq in notes_morning:
        _add(mix, sfx_pizz(fq), tt, gain=0.048, pan=-0.15 if int(tt * 4) % 2 else 0.15)
        if int(round(tt / 0.75)) % 1 == 0:
            _add(mix, sfx_pizz(fq * 0.5, 0.34), tt, gain=0.042, pan=0.0)
    for tt, fq in notes_golden:
        _add(mix, sfx_pizz(fq), tt, gain=0.045, pan=0.18 if int(tt * 4) % 2 else -0.18)
        _add(mix, sfx_pizz(fq * 0.5, 0.36), tt, gain=0.036, pan=0.0)

    # 4) Frame-synced foley SFX
    # Chalk scrubbing wipes (0.24 - 1.82s)
    for k, wt in enumerate((0.24, 0.52, 0.80, 1.08, 1.36, 1.62)):
        _add(mix, sfx_chalk_scrub(0.21), wt, gain=0.145 if k < 4 else 0.095, pan=-0.22 + (k % 2) * 0.12)
    # Smug pop/ding ("thought he beat the meter")
    _add(mix, sfx_pop(420, 860, 0.12), 2.18, gain=0.16, pan=0.10)
    # Driver quick getaway steps
    for k, ft in enumerate((2.82, 3.00, 3.18, 3.36)):
        _add(mix, sfx_footstep(1.15), ft, gain=0.095 * (1.0 - k * 0.18), pan=0.25 + k * 0.15)
    # Golden-hour transition shimmer whoosh + meter flag clack
    _add(mix, sfx_whoosh(0.62, 160, 1500, down=False), 3.18, gain=0.13, pan=0.0)
    _add(mix, sfx_tick(980), 3.82, gain=0.16, pan=0.35)
    # Warden brisk footsteps walking onto brick sidewalk
    for k, ft in enumerate((3.62, 3.86, 4.10, 4.34, 4.56)):
        _add(mix, sfx_footstep(0.95), ft, gain=0.115, pan=0.55 - k * 0.12)
    # Leather notebook flip + crisp page rustle ("opened her tiny clock notebook")
    _add(mix, sfx_paper_flip(0.28), 5.38, gain=0.21, pan=0.08)
    _add(mix, sfx_tick(1520), 6.08, gain=0.16, pan=0.0)
    _add(mix, sfx_tick(2180), 6.28, gain=0.18, pan=0.0)
    _add(mix, sfx_pop(580, 1040, 0.09), 6.46, gain=0.12, pan=0.05)
    # Camera whip into wheel
    _add(mix, sfx_whoosh(0.34, 220, 1850, down=True), 7.66, gain=0.17, pan=-0.10)
    # Dramatic glowing amber reveal chime on "red valve stem still pointed at three"
    _add(mix, sfx_chime([587.33, 880.0, 1174.66, 1760.0], dur=1.95), 8.80, gain=0.115, pan=0.0)
    _add(mix, sfx_chime([440.0, 659.25, 1318.5], dur=1.25), 10.12, gain=0.095, pan=0.0)
    # Quick pull-back whip whoosh -> 5 fanned tickets under wiper!
    _add(mix, sfx_whoosh(0.32, 240, 2200, down=False), 10.42, gain=0.20, pan=0.0)
    for k in range(5):
        _add(mix, sfx_ticket_slap(), 10.74 + k * 0.075, gain=0.19, pan=-0.30 + k * 0.15)
    # Cheeky comedic glock/pizzicato punchline sting
    _add(mix, sfx_chime([523.25, 659.25, 783.99, 1046.5], dur=0.72), 11.18, gain=0.11, pan=0.0)

    # Soft headroom clip before loudnorm mastering
    peak = np.max(np.abs(mix))
    if peak > 0.95:
        mix *= 0.92 / peak

    pre_wav = os.path.join(WORK, "_mix_pre.wav")
    out_wav = os.path.join(WORK, "mix.wav")
    pcm = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(pre_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    # Master to -14 LUFS, true peak -2 dBTP
    subprocess.run([
        "ffmpeg", "-v", "error", "-y", "-i", pre_wav,
        "-af", "loudnorm=I=-14:TP=-2:LRA=7",
        "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_wav,
    ], check=True)
    os.remove(pre_wav)
    print(f"wrote {out_wav} ({DUR:.2f}s, {SR}Hz stereo, -14 LUFS)")

if __name__ == "__main__":
    main()
