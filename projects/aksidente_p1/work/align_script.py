# Map the approved script's words (own spelling) onto whisper's word timestamps (char-level alignment).
import json, re, difflib, sys
W = json.load(open("work/whisper_raw.json"))
txt = re.sub(r"\[[^]]*\]", "", open("script.txt").read())
S = txt.split()
num = {"12": "labindalawang", "7": "pitong", "50": "50"}
norm = lambda w: re.sub(r"[^a-z0-9]", "", num.get(re.sub(r"[^0-9]", "", w), w).lower()) if re.sub(r"[^0-9]", "", w) else re.sub(r"[^a-z0-9]", "", w.lower())
# whisper chars with times
wc, wt = [], []
for w in W:
    n = re.sub(r"[^a-z0-9]", "", w["w"].lower()) or "x"
    for k, c in enumerate(n):
        wc.append(c); wt.append(w["s"] + (w["e"] - w["s"]) * k / len(n))
wt.append(W[-1]["e"])
sc, owner = [], []
for i, w in enumerate(S):
    n = norm(w) or "x"
    for c in n: sc.append(c); owner.append(i)
m = difflib.SequenceMatcher(None, "".join(sc), "".join(wc), autojunk=False)
ct = [None] * len(sc)
for a, b, size in m.get_matching_blocks():
    for k in range(size): ct[a + k] = wt[b + k]
# interpolate missing
idx = [i for i, t in enumerate(ct) if t is not None]
for i in range(len(ct)):
    if ct[i] is None:
        lo = max([j for j in idx if j < i], default=None); hi = min([j for j in idx if j > i], default=None)
        ct[i] = ct[lo] if hi is None else ct[hi] if lo is None else ct[lo] + (ct[hi] - ct[lo]) * (i - lo) / (hi - lo)
out = []
for i, w in enumerate(S):
    ts = [ct[k] for k in range(len(sc)) if owner[k] == i]
    out.append({"w": w.strip('"'), "s": round(min(ts), 3), "e": round(max(ts) + 0.05, 3)})
for a, b in zip(out, out[1:]): a["e"] = min(max(a["e"], a["s"] + 0.08), b["s"]) if b["s"] > a["s"] else a["e"]
json.dump(out, open("work/words.json", "w"), indent=0)
print(len(out)); print(" ".join(f"{w['w']}@{w['s']}" for w in out))
