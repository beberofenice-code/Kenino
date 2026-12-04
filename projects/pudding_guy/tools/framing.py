"""Per-frame framing check on frames.json: every shot needs a head in frame, no head cut by the edge,
no giant too-close face. Usage: python3 framing.py data/frames.json"""
import json, math, sys
from collections import defaultdict
d = json.load(open(sys.argv[1]))
ASP = 9 / 16
def proj(c, p):
    pos, look = c['pos'], c['look']
    f = [look[i] - pos[i] for i in range(3)]; n = math.sqrt(sum(x * x for x in f)); f = [x / n for x in f]
    r = [-f[2], 0, f[0]]; rn = math.hypot(r[0], r[2]); r = [r[0] / rn, 0, r[2] / rn]
    u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    v = [p[i] - pos[i] for i in range(3)]
    z = sum(v[i] * f[i] for i in range(3)); x = sum(v[i] * r[i] for i in range(3)); y = sum(v[i] * u[i] for i in range(3))
    ro = c.get('roll', 0) * math.pi / 180; x, y = x * math.cos(ro) - y * math.sin(ro), x * math.sin(ro) + y * math.cos(ro)
    if z <= 0.05: return None, z
    t = math.tan(math.radians(c['fov']) / 2)
    return (0.5 + x / (z * t * ASP) / 2, 0.5 - y / (z * t) / 2), z
bad = defaultdict(list)
for fr in d:
    c = fr['cam']; heads = []
    for a in fr['actors']:
        s = a.get('s', 0.86); hy = a['y'] + (1.05 if a.get('pose') == 'sit' else 1.42) * s / 0.86
        p, z = proj(c, (a['x'], hy, a['z']))
        if p is None: continue
        inx, iny = -0.02 < p[0] < 1.02, -0.02 < p[1] < 1.02
        if inx and iny:
            hw = 0.42 * s / 0.86 / (2 * z * math.tan(math.radians(c['fov']) / 2) * ASP)  # head width fraction
            if p[0] - hw / 2 < -0.02 or p[0] + hw / 2 > 1.02: bad[fr['sid']].append((fr['f'], a['who'], 'head cut at edge'))
            elif hw > 0.95: bad[fr['sid']].append((fr['f'], a['who'], f'face too big {hw:.2f}'))
            else: heads.append(a['who'])
    if not heads: bad[fr['sid']].append((fr['f'], '-', 'no clean head in frame'))
tot = 0
for sid, L in bad.items():
    kinds = defaultdict(int)
    for f, w, k in L: kinds[(w, k)] += 1
    print(sid, f'{L[0][0]}-{L[-1][0]}', dict(kinds)); tot += len(L)
print('flagged frames:', tot)
