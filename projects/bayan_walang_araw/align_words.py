"""Tagalog word timing for bayan_walang_araw.

faster-whisper auto-detects English on Tagalog narration and translates, so force language='tl',
then align the ORIGINAL script words onto whisper's word timestamps with difflib (unmatched script
words are interpolated between matched neighbours). Writes work/words.json ([{w, s, e}]) + whisper_raw.json.

Usage: python3 projects/bayan_walang_araw/align_words.py
"""
import difflib, json, os, re
from faster_whisper import WhisperModel

HERE = os.path.dirname(os.path.abspath(__file__))
WAV = os.path.join(HERE, 'Raw/voice_tight.wav')
OUT = os.path.join(HERE, 'work')
os.makedirs(OUT, exist_ok=True)

script = open(os.path.join(HERE, 'script.txt'), encoding='utf-8').read()
script = re.sub(r'\[[^\]]*\]', ' ', script)          # drop [audio tags]
words = [w for w in script.split() if re.search(r'\w', w)]
norm = lambda w: re.sub(r'[^a-z0-9]', '', w.lower())

model = WhisperModel('small', device='cpu', compute_type='int8')
segs, info = model.transcribe(WAV, language='tl', word_timestamps=True, beam_size=5,
                              initial_prompt=' '.join(words))
ww = [{'w': x.word.strip(), 's': round(x.start, 3), 'e': round(x.end, 3)} for s in segs for x in s.words]
json.dump(ww, open(os.path.join(OUT, 'whisper_raw.json'), 'w'), indent=1, ensure_ascii=False)
print('whisper:', ' '.join(x['w'] for x in ww))

A = [norm(w) for w in words]
B = [norm(x['w']) for x in ww]
sm = difflib.SequenceMatcher(a=A, b=B, autojunk=False)
T = [None] * len(words)
for op, a0, a1, b0, b1 in sm.get_opcodes():
    if op == 'equal':
        for k in range(a1 - a0):
            T[a0 + k] = (ww[b0 + k]['s'], ww[b0 + k]['e'])
    elif op == 'replace':
        # spread the script words across the whisper span proportionally to letters
        s, e = ww[b0]['s'], ww[b1 - 1]['e']
        L = [max(1, len(A[i])) for i in range(a0, a1)]
        tot, acc = sum(L), 0
        for i, l in zip(range(a0, a1), L):
            T[i] = (s + (e - s) * acc / tot, s + (e - s) * (acc + l) / tot)
            acc += l
# interpolate gaps
for i in range(len(T)):
    if T[i] is None:
        j = i
        while j < len(T) and T[j] is None:
            j += 1
        s = T[i - 1][1] if i > 0 else 0.0
        e = T[j][0] if j < len(T) else (ww[-1]['e'] if ww else s + 0.4)
        n = j - i
        for k in range(n):
            T[i + k] = (s + (e - s) * k / n, s + (e - s) * (k + 1) / n)
res = [{'w': w, 's': round(t[0], 2), 'e': round(t[1], 2)} for w, t in zip(words, T)]
json.dump(res, open(os.path.join(OUT, 'words.json'), 'w'), indent=1, ensure_ascii=False)
for r in res:
    print(f"{r['s']:6.2f} f{int(r['s']*30):4d}  {r['w']}")
print('matched ratio', round(sm.ratio(), 3), 'last end', res[-1]['e'])
