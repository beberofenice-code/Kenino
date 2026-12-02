// Minimal Blender-export test story (2 shots, one per example set in blender/parts/d_sets_example.py).
// Exports the full contract export_page.js needs: TOTAL, SHOTS, XF, shotAt, camAt, dofAt, actorsAt.
// Used by blender/test/run_test.sh to verify export.mjs -> build.py -> headless Blender end to end.
export const FPS = 30, TOTAL = 120, XF = 8;
export const SHOTS = [
  { id: 'street', a: 0, b: 59, set: 'street' },
  { id: 'study', a: 60, b: 119, set: 'study' },
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const smooth = (t) => { t = clamp(t); return t * t * t * (t * (t * 6 - 15) + 10); };
const lerp = (a, b, t) => a + (b - a) * t;
const SX = { street: 0, study: 60 };
const shotById = (sid) => SHOTS.find((s) => s.id === sid);
export const camAt = (f, sid = shotAt(f).id) => {
  const S = shotById(sid), x0 = SX[S.set], t = smooth((f - S.a) / (S.b - S.a));
  const ang = lerp(-0.3, 0.3, t), r = lerp(8.6, 7.8, t);
  return { pos: [x0 + r * Math.sin(ang), 1.7, r * Math.cos(ang)], look: [x0, 1.5, -0.5], fov: 46, roll: lerp(-1.5, 1.5, t) };
};
export const dofAt = (f, sid = shotAt(f).id) => {
  const C = camAt(f, sid), x0 = SX[shotById(sid).set];
  return { focus: Math.hypot(C.pos[0] - x0, C.pos[1] - 1.3, C.pos[2]), cinf: 8 };
};
const blink = (f, s) => ((f + s * 13) % 41 < 3 ? 1 : 0);
// Cards use the LOCKED Ricks-style renderer (characters/rick.js). Card canvas = 600x1000 units, feet at (300, 975).
const R = (T, who, o, opts, pos) => ({ key: JSON.stringify([who, o, opts]), draw: ({ g }) => { g.save(); g.translate(300, 975); g.scale(1.15, 1.15); T.rick(g, o, opts); g.restore(); }, x: pos[0], y: pos[1], z: pos[2] });
export const actorsAt = (f, T, sid = shotAt(f).id) => {
  const x0 = SX[shotById(sid).set];
  return [
    R(T, 'mayor', { outfit: 'suit', top: '#3f5a8a', hat: 'tophat' }, { expr: 'smile', L: 'point', blink: blink(f, 3) }, [x0, 0, 0]),
    R(T, 'cook', { outfit: 'apron', hairStyle: 'curly', hair: '#6b3e1f' }, { expr: 'shock', look: 0.4, blink: blink(f, 11) }, [x0 - 1.15, 0, 0.4]),
    R(T, 'pilot', { outfit: 'pilot', hat: 'pilot' }, { expr: 'grin', look: -0.4, L: 'thumb', blink: blink(f, 21) }, [x0 + 1.15, 0, 0.3]),
  ];
};
