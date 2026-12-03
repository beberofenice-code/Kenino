// "Ang Aksidente na bigla nag dala sakin sa kakaibang lugar na iyon", Part 1.
// Word-locked timeline (frames @30 from work/words.json). Sets: 'street' (SET_X 0) and 'other' (SET_X 100).
// Exports the Blender contract: TOTAL, SHOTS, XF, shotAt, camAt(f,sid), dofAt(f,sid), actorsAt(f,T,sid), propsAt(f,sid).
import { M, clamp, lerp, lerp3, ramp, camFromKeys, idle, blinkAt, q } from './motion.js';

export const FPS = 30, TOTAL = 2062, XF = 8;
export const SHOTS = [
  { id: 'hook',   a: 0,    b: 154,  set: 'street' },   // jeep hits me + BAWAL MAG-ALALA
  { id: 'wake',   a: 155,  b: 255,  set: 'other' },    // eyes open -> three moons
  { id: 'bakery', a: 256,  b: 488,  set: 'street' },   // ordinary Monday, 12 boxes, 7 min late
  { id: 'bining', a: 489,  b: 671,  set: 'street' },   // Aling Bining + sleeping turtle
  { id: 'tambay', a: 672,  b: 833,  set: 'street' },   // three tambays laugh
  { id: 'pedal',  a: 834,  b: 1143, set: 'street' },   // kanto 1, 2, 3, driverless jeep, BLAG
  { id: 'silent', a: 1144, b: 1385, set: 'other' },    // bike upside down, boxes floating
  { id: 'teka',   a: 1386, b: 1465, set: 'other' },    // why is the pandesal floating?
  { id: 'world',  a: 1466, b: 1668, set: 'other' },    // blue stone road, singing ube trees
  { id: 'gate',   a: 1669, b: 1915, set: 'other' },    // old man + welcome board
  { id: 'face',   a: 1916, b: 2061, set: 'other' },    // his face is my face
];
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];
const byId = (sid) => SHOTS.find((s) => s.id === sid);
const SX = { street: 0, other: 100 };
const X0 = (sid) => SX[byId(sid).set];
const add = (p, x0) => [p[0] + x0, p[1], p[2]];

// ---------------- helpers ----------------
const keyed = (K, f) => { // [[f, value], ...] -> smooth interpolation of numbers or arrays
  if (f <= K[0][0]) return K[0][1]; if (f >= K[K.length - 1][0]) return K[K.length - 1][1];
  const i = K.findIndex((k, j) => f >= k[0] && f <= K[j + 1][0]), a = K[i], b = K[i + 1], t = M.smooth((f - a[0]) / (b[0] - a[0]));
  return Array.isArray(a[1]) ? lerp3(a[1], b[1], t) : lerp(a[1], b[1], t); };
const step = (K, f) => { let v = K[0][1]; for (const [k, x] of K) if (f >= k) v = x; return v; };   // expressions / poses switch on words
const arm = (K, f, dur = 6) => { // blended arm pose that eases between keyed poses
  let i = 0; for (let j = 0; j < K.length; j++) if (f >= K[j][0]) i = j;
  if (i === 0 || f - K[i][0] >= dur) return K[i][1];
  return { a: K[i - 1][1], b: K[i][1], t: q(M.smooth((f - K[i][0]) / dur), 2) }; };
const noise = (f, s) => Math.sin(f * 0.21 + s) * 0.6 + Math.sin(f * 0.137 + s * 2.3) * 0.4;
const hand = (c, f, amp = 1) => ({ ...c, pos: [c.pos[0] + 0.012 * amp * noise(f, 1), c.pos[1] + 0.01 * amp * noise(f, 4), c.pos[2] + 0.01 * amp * noise(f, 7)], roll: (c.roll || 0) + 1.6 * Math.sin(f * 0.045) + 0.4 * amp * noise(f, 9) });
const kick = (c, f, f0, a = 0.06) => { const d = f - f0; if (d < 0 || d > 10) return c; const s = Math.sin(d * 2.6) * a * (1 - d / 10); return { ...c, pos: [c.pos[0] + s, c.pos[1] + s * 0.7, c.pos[2]], roll: (c.roll || 0) + s * 40 }; };
const talk = (f, on) => (on ? q(0.5 + 0.5 * Math.sin(f * 1.35) * Math.sin(f * 0.47 + 1), 2) : 0);

// ---------------- the rider path (street) ----------------
// hook: x 11 -> 17 (impact f52). pedal shot: keyed by the corner words.
const riderX = (f) => {
  if (f < 155) return keyed([[0, 11.2], [52, 17]], f);
  if (f >= 489 && f < 672) return keyed([[489, -16.5], [671, -7.5]], f);
  if (f >= 672 && f < 834) return keyed([[672, -7.5], [833, -4.2]], f);
  return keyed([[834, -4.2], [907, 2], [937, 7], [971, 12], [1019, 15.2], [1080, 16.5], [1113, 17]], f);
};
const jeepZ = (f) => (f < 155 ? keyed([[0, -9], [52, -0.9], [70, -0.4]], f) : keyed([[1019, -17], [1113, -0.9], [1130, -0.4]], f));
const IMPACT = { hook: 52, pedal: 1113 };

// ---------------- cameras ----------------
const CAM = {
  hook: (f) => {
    const x = riderX(Math.min(f, 52));
    let c = camFromKeys([
      { f: 0, pos: [x - 2.4, 1.35, 3.0], look: [x + 0.6, 1.15, -0.2], fov: 50, roll: -2 },
      { f: 48, pos: [14.6, 1.45, 3.3], look: [16.8, 1.2, -0.6], fov: 48, roll: 1, ease: 'smooth' },
      { f: 66, pos: [13.2, 2.3, 6.2], look: [16.6, 1.9, -1.2], fov: 54, roll: -2, ease: 'easeOut' },
      { f: 92, pos: [13.6, 2.4, 6.0], look: [16.8, 2.1, -1.2], fov: 53, roll: 1 },
      { f: 106, pos: [17.7, 2.35, 4.0], look: [17.0, 2.35, 1.2], fov: 50, roll: -2, ease: 'easeOut' },
      { f: 154, pos: [16.6, 2.5, 3.5], look: [17.0, 2.3, 1.2], fov: 50, roll: 2 },
    ], f);
    if (f < 48) c = { ...c, pos: [x - 2.4 + (f / 48) * 0.6, 1.35, 3.0 + f * 0.006], look: [x + 0.6, 1.15, -0.2] };
    return kick(hand(c, f), f, IMPACT.hook, 0.09);
  },
  wake: (f) => hand(camFromKeys([
    { f: 155, pos: [99.4, 0.85, 2.7], look: [99.45, 0.3, 1.5], fov: 42, roll: -3 },
    { f: 196, pos: [99.2, 0.8, 2.55], look: [99.45, 0.3, 1.5], fov: 40, roll: 1 },
    { f: 214, pos: [99.4, 0.55, 3.9], look: [100.6, 6.5, -20], fov: 62, roll: -3, ease: 'easeOut' },
    { f: 262, pos: [99.7, 0.6, 4.1], look: [100.4, 7.2, -20], fov: 60, roll: 2 },
  ], f), f),
  bakery: (f) => hand(camFromKeys([
    { f: 248, pos: [-21.0, 1.95, -3.3], look: [-21.3, 1.92, -4.5], fov: 40, roll: 2 },
    { f: 262, pos: [-21.0, 1.95, -3.2], look: [-21.3, 1.92, -4.5], fov: 40, roll: 1 },
    { f: 300, pos: [-19.4, 1.6, 1.9], look: [-20.3, 1.3, -2.4], fov: 50, roll: -2, ease: 'easeOut' },
    { f: 322, pos: [-19.6, 1.58, 1.6], look: [-20.3, 1.3, -2.3], fov: 49, roll: 1 },
    { f: 340, pos: [-18.3, 1.5, 0.5], look: [-20.2, 1.35, -1.8], fov: 46, roll: -2, ease: 'easeOut' },
    { f: 368, pos: [-18.5, 1.52, 0.4], look: [-20.2, 1.35, -1.8], fov: 45, roll: 2 },
    { f: 384, pos: [-21.0, 1.7, 0.6], look: [-21.1, 1.05, -1.6], fov: 46, roll: -2, ease: 'easeOut' },
    { f: 426, pos: [-21.4, 1.85, 0.4], look: [-21.0, 1.1, -1.6], fov: 48, roll: 2 },
    { f: 440, pos: [-18.6, 2.4, -1.6], look: [-18.6, 2.55, -4.4], fov: 46, roll: -2, ease: 'easeOut' },
    { f: 458, pos: [-18.5, 2.42, -1.8], look: [-18.6, 2.55, -4.4], fov: 45, roll: 1 },
    { f: 474, pos: [-18.6, 1.75, 1.7], look: [-19.6, 1.45, -1.9], fov: 50, roll: -2, ease: 'easeOut' },
    { f: 496, pos: [-18.9, 1.7, 1.9], look: [-19.6, 1.45, -1.9], fov: 50, roll: 1 },
  ], f), f),
  bining: (f) => {
    const x = riderX(f);
    let c = camFromKeys([
      { f: 481, pos: [-17.2, 1.4, 2.8], look: [-15.0, 1.2, -1.0], fov: 50, roll: -2 },
      { f: 515, pos: [-15.0, 1.45, 2.9], look: [-13.0, 1.25, -1.2], fov: 50, roll: 1 },
      { f: 532, pos: [-11.7, 1.6, 0.9], look: [-11.1, 1.45, -3.2], fov: 48, roll: -2, ease: 'easeOut' },
      { f: 562, pos: [-11.9, 1.62, 0.7], look: [-11.1, 1.45, -3.2], fov: 46, roll: 1 },
      { f: 576, pos: [-12.6, 1.5, -0.6], look: [-11.0, 1.5, -3.2], fov: 44, roll: -2, ease: 'easeOut' },
      { f: 604, pos: [-12.4, 1.5, -0.8], look: [-11.0, 1.5, -3.2], fov: 43, roll: 2 },
      { f: 618, pos: [-10.1, 1.32, -2.75], look: [-10.3, 1.12, -4.0], fov: 44, roll: -2, ease: 'easeOut' },
      { f: 636, pos: [-10.2, 1.32, -2.85], look: [-10.3, 1.12, -4.0], fov: 44, roll: 1 },
      { f: 652, pos: [-10.9, 1.55, -0.3], look: [-10.6, 1.3, -3.6], fov: 50, roll: -2, ease: 'easeOut' },
      { f: 680, pos: [-11.2, 1.55, -0.1], look: [-10.6, 1.3, -3.6], fov: 50, roll: 1 },
    ], f);
    return kick(hand(c, f), f, 564, 0.03);
  },
  tambay: (f) => hand(camFromKeys([
    { f: 664, pos: [-7.3, 1.35, 1.0], look: [-5.0, 1.0, -3.3], fov: 50, roll: -2 },
    { f: 740, pos: [-3.4, 1.25, 0.7], look: [-5.0, 1.0, -3.3], fov: 50, roll: 2, path: [[-5.2, 1.3, 1.6]] },
    { f: 756, pos: [-4.85, 1.22, -1.25], look: [-5.0, 1.12, -3.3], fov: 46, roll: -2, ease: 'easeOut' },
    { f: 796, pos: [-4.7, 1.22, -1.4], look: [-5.0, 1.12, -3.3], fov: 45, roll: 2 },
    { f: 812, pos: [-4.4, 1.55, 1.5], look: [-3.6, 1.15, -1.2], fov: 52, roll: -2, ease: 'easeOut' },
    { f: 842, pos: [-4.8, 1.5, 1.6], look: [-3.3, 1.15, -0.8], fov: 52, roll: 1 },
  ], f), f),
  pedal: (f) => {
    const x = riderX(f);
    // camera = rider + offset (offsets change fast on each corner word), then the jeep look and the impact pull-back
    const off = keyed([[826, [-1.6, 0.25, 3.0]], [900, [-1.4, 0.2, 3.2]], [912, [1.5, 0.3, 3.0]], [932, [1.6, 0.3, 3.1]], [944, [0.2, 1.7, 3.8]], [966, [0.0, 1.8, 3.7]],
      [978, [-1.3, 0.05, 2.6]], [1012, [-1.4, 0.1, 2.7]]], f);
    let c = { pos: [x + off[0], 1.2 + off[1], off[2]], look: [x + 0.4, 1.15, -0.4], fov: 50, roll: 0 };
    if (f >= 1012) {
      const j = camFromKeys([
        { f: 1012, pos: [x - 1.4, 1.3, 2.7], look: [x + 0.4, 1.15, -0.4], fov: 50, roll: 0 },
        { f: 1026, pos: [14.6, 1.6, 1.7], look: [17.0, 1.3, -8.0], fov: 50, roll: -3, ease: 'easeOut' },
        { f: 1060, pos: [14.9, 1.62, 1.6], look: [17.0, 1.3, -7.0], fov: 48, roll: 2 },
        { f: 1072, pos: [17.9, 1.55, 2.0], look: [16.6, 1.45, -0.2], fov: 46, roll: -2, ease: 'easeOut' },
        { f: 1111, pos: [17.5, 1.52, 1.45], look: [16.7, 1.45, -0.3], fov: 42, roll: 3 },
        { f: 1124, pos: [14.8, 2.5, 5.6], look: [17.0, 1.6, -0.5], fov: 54, roll: -3, ease: 'easeOut' },
        { f: 1150, pos: [14.6, 2.6, 5.9], look: [17.0, 1.7, -0.5], fov: 54, roll: 2 },
      ], f);
      c = j;
    } else c = { ...c, roll: 2.5 * Math.sin(f * 0.06) };
    return kick(hand(c, f, 1.3), f, IMPACT.pedal, 0.12);
  },
  silent: (f) => hand(camFromKeys([
    { f: 1136, pos: [99.7, 0.85, 3.0], look: [99.45, 0.3, 1.5], fov: 44, roll: -2 },
    { f: 1166, pos: [99.55, 0.8, 2.75], look: [99.45, 0.3, 1.5], fov: 42, roll: 1 },
    { f: 1180, pos: [101.95, 0.95, 2.5], look: [101.45, 0.75, 1.15], fov: 44, roll: -3, ease: 'easeOut' },
    { f: 1212, pos: [102.1, 1.25, 3.6], look: [100.9, 0.7, 1.2], fov: 50, roll: 2 },
    { f: 1236, pos: [101.9, 1.3, 3.8], look: [100.7, 0.8, 1.1], fov: 50, roll: -1 },
    { f: 1252, pos: [100.9, 1.75, 3.3], look: [100.4, 2.0, 0.4], fov: 50, roll: -3, ease: 'easeOut' },
    { f: 1305, pos: [99.6, 2.6, 2.9], look: [100.4, 2.1, 0.4], fov: 50, roll: 2, path: [[100.2, 2.2, 3.3]] },
    { f: 1322, pos: [99.7, 2.65, 2.8], look: [100.4, 2.1, 0.4], fov: 50, roll: 1 },
    { f: 1342, pos: [100.3, 3.4, 2.7], look: [99.9, 0.45, 1.3], fov: 52, roll: -2, ease: 'easeOut' },
    { f: 1393, pos: [100.5, 3.5, 2.9], look: [99.9, 0.45, 1.3], fov: 52, roll: 2 },
  ], f), f),
  teka: (f) => hand(camFromKeys([
    { f: 1378, pos: [99.1, 1.05, 3.1], look: [99.7, 0.95, 1.3], fov: 46, roll: -2 },
    { f: 1408, pos: [99.4, 1.1, 2.9], look: [99.7, 0.95, 1.3], fov: 46, roll: 1 },
    { f: 1420, pos: [100.9, 1.25, 2.9], look: [99.8, 0.95, 1.3], fov: 46, roll: -2, ease: 'easeOut' },
    { f: 1470, pos: [101.0, 1.3, 2.7], look: [99.8, 0.95, 1.3], fov: 46, roll: 2 },
  ], f), f),
  world: (f) => hand(camFromKeys([
    { f: 1458, pos: [100.4, 1.2, 3.4], look: [99.9, 1.2, 1.0], fov: 46, roll: -2 },
    { f: 1490, pos: [100.5, 1.3, 3.5], look: [100.0, 1.3, 0.8], fov: 46, roll: 1 },
    { f: 1540, pos: [101.6, 4.6, 7.4], look: [100.0, 0.9, -6.0], fov: 56, roll: -2, ease: 'easeOut', path: [[101.2, 2.4, 5.6]] },
    { f: 1578, pos: [101.3, 4.4, 7.0], look: [100.0, 0.9, -7.0], fov: 55, roll: 2 },
    { f: 1594, pos: [99.7, 1.75, 1.1], look: [101.9, 2.1, -3.9], fov: 52, roll: -2, ease: 'easeOut' },
    { f: 1636, pos: [99.9, 1.8, 0.8], look: [101.9, 2.2, -3.9], fov: 50, roll: 2 },
    { f: 1650, pos: [100.5, 1.9, 0.4], look: [102.4, 2.5, -4.2], fov: 50, roll: -2, ease: 'easeOut' },
    { f: 1676, pos: [100.4, 1.9, 0.2], look: [102.3, 2.5, -4.2], fov: 50, roll: 2 },
  ], f), f),
  gate: (f) => hand(camFromKeys([
    { f: 1661, pos: [100.4, 1.9, 0.0], look: [100.2, 1.6, -6.0], fov: 52, roll: -2 },
    { f: 1720, pos: [100.3, 1.75, -12.4], look: [100.1, 1.5, -18.6], fov: 50, roll: 2, ease: 'smooth' },
    { f: 1734, pos: [100.9, 1.6, -15.4], look: [100.2, 1.45, -18.8], fov: 50, roll: -2, ease: 'easeOut' },
    { f: 1780, pos: [101.2, 1.65, -15.2], look: [100.1, 1.45, -18.8], fov: 50, roll: 2 },
    { f: 1798, pos: [99.25, 1.75, -16.15], look: [99.2, 1.7, -18.75], fov: 48, roll: -2, ease: 'easeOut' },
    { f: 1850, pos: [99.4, 1.72, -16.0], look: [99.2, 1.7, -18.75], fov: 48, roll: 2 },
    { f: 1866, pos: [101.3, 1.85, -14.3], look: [100.0, 1.5, -18.6], fov: 52, roll: -2, ease: 'easeOut' },
    { f: 1923, pos: [101.0, 1.8, -14.0], look: [100.0, 1.5, -18.6], fov: 52, roll: 1 },
  ], f), f),
  face: (f) => {
    let c = camFromKeys([
      { f: 1908, pos: [99.2, 1.65, -13.6], look: [100.2, 1.45, -18.6], fov: 50, roll: -2 },
      { f: 1946, pos: [99.4, 1.62, -14.4], look: [100.2, 1.45, -18.6], fov: 48, roll: 2 },
      { f: 1958, pos: [99.55, 1.55, -15.3], look: [99.7, 1.42, -17.3], fov: 44, roll: -3, ease: 'easeOut' },
      { f: 1998, pos: [99.5, 1.55, -15.5], look: [99.7, 1.42, -17.3], fov: 43, roll: 2 },
      { f: 2014, pos: [100.55, 1.55, -16.6], look: [100.4, 1.45, -18.6], fov: 40, roll: -2, ease: 'easeOut' },
      { f: 2040, pos: [100.5, 1.55, -16.85], look: [100.4, 1.45, -18.6], fov: 38, roll: 1 },
      { f: 2052, pos: [100.1, 1.35, -14.6], look: [100.1, 2.0, -18.6], fov: 52, roll: -3, ease: 'easeOut' },
      { f: 2070, pos: [100.1, 1.3, -14.3], look: [100.1, 2.1, -18.6], fov: 53, roll: 2 },
    ], f);
    return kick(hand(c, f), f, 2042, 0.05);
  },
};
// dolly factor per shot: pull the camera back along its look line (keeps heads ~15-30% of frame width; macros stay close)
const KF = {
  hook: [[0, 1.5], [48, 1.5], [62, 1.0], [96, 1.0], [106, 1.25], [154, 1.25]],
  wake: [[155, 1.15], [205, 1.15], [214, 1.0]],
  bakery: [[248, 1.0], [270, 1.0], [300, 1.2], [330, 1.2], [340, 1.6], [372, 1.6], [384, 1.4], [428, 1.4], [440, 1.0], [462, 1.0], [474, 1.2]],
  bining: [[481, 1.3], [520, 1.3], [532, 1.5], [570, 1.5], [576, 1.4], [608, 1.4], [618, 1.2], [640, 1.2], [652, 1.5]],
  tambay: [[664, 1.3], [700, 1.4], [748, 1.4], [756, 1.6], [812, 1.6]],
  pedal: [[826, 1.6], [1012, 1.6], [1026, 1.0], [1064, 1.0], [1072, 1.5], [1112, 1.5], [1124, 1.0]],
  silent: [[1136, 1.2]],
  teka: [[1378, 1.6]],
  world: [[1458, 1.5], [1490, 1.5], [1540, 1.0]],
  gate: [[1661, 1.0], [1720, 1.0], [1734, 1.5], [1790, 1.5], [1798, 1.0], [1858, 1.0], [1866, 1.2]],
  face: [[1908, 1.1], [1950, 1.1], [1958, 1.4], [2006, 1.4], [2014, 1.6], [2046, 1.6], [2052, 1.2]],
};
const dolly = (c, k) => ({ ...c, pos: [c.look[0] + (c.pos[0] - c.look[0]) * k, Math.max(0.35, c.look[1] + (c.pos[1] - c.look[1]) * k), c.look[2] + (c.pos[2] - c.look[2]) * k] });
export const camAt = (f, sid = shotAt(f).id) => { const c = CAM[sid](f); const K = KF[sid]; return K ? dolly(c, keyed(K, f)) : c; };
export const dofAt = (f, sid = shotAt(f).id) => {
  const C = camAt(f, sid); const d = Math.hypot(C.look[0] - C.pos[0], C.look[1] - C.pos[1], C.look[2] - C.pos[2]);
  return { focus: d, cinf: 8 };
};

// ---------------- cast (approved sheet: projects/aksidente_p1/aksidente_p1_cast.js) ----------------
const O = {
  rodel: { outfit: 'rider', top: '#f27a2e', side: '#2a9d9a', hat: 'helmet', pants: '#3a4766' },
  bining: { outfit: 'daster', top: '#e3739a', hat: 'scarf', hatCol: '#7fb3e0', hair: '#2b211c', towel: '#f2c14e' },
  tambay1: { outfit: 'sando', pants: '#c0392b', hair: '#1e1714' },
  tambay2: { outfit: 'jersey', top: '#f2c14e', trim: '#2f5fb0', num: '23', hairStyle: 'curly', hair: '#1e1714' },
  tambay3: { outfit: 'polo', top: '#6bb36a', hat: 'capback', hatCol: '#2b2f3d' },
  taho: { outfit: 'taho', hat: 'straw' },
  elder: { outfit: 'rider', top: '#c98a5a', side: '#5f8a88', band: '#cfc9bd', faded: true, pants: '#4a4f5e', hat: 'helmet', hatCol: '#7aa8a5', moustache: true },
  folk1: { outfit: 'cloak', top: '#7b4fb8', hat: 'hood', hatCol: '#5b3a96', bead: '#7af0ff' },
  folk2: { outfit: 'cloak', top: '#3f9a8a', hat: 'hood', hatCol: '#2f7a6c', bead: '#ffd84a', kid: true },
  baker: { outfit: 'apron', top: '#f2f2f2', pants: '#3b3f52', hat: 'beanie', hatCol: '#f4f1ea' },
};
const SEED = { rodel: 1, bining: 2, tambay1: 3, tambay2: 4, tambay3: 5, taho: 6, elder: 7, folk1: 8, folk2: 9, baker: 10 };
// one card. rot = canvas rotation (deg) for lying / flying; sc = draw scale; extra = 'elder' marks
const card = (who, opts, pos, f, { rot = 0, sc = 1.0, lift = 0, sway = true } = {}) => {
  const id = idle(f, SEED[who]); const o = O[who];
  const op = { blink: blinkAt(f, SEED[who]), headTilt: q((opts.headTilt || 0) + (sway ? id.headTilt : 0), 1), ...opts };
  if (op.squash) op.squash = q(op.squash, 2); if (op.walk != null) op.walk = q(op.walk, 2); if (op.look != null) op.look = q(op.look, 2);
  const r = q(rot + (sway ? id.tilt * 0.6 : 0), 1);
  const up = op.pose === 'sit' ? 190 : 0;
  return { key: JSON.stringify([who, op, r, sc]), x: pos[0], y: pos[1] + (sway ? q(id.bob, 3) : 0) + lift - up * 0.002925, z: pos[2],
    draw: ({ g }) => { g.save(); g.translate(300, 975 - up); if (r) { g.translate(0, -330); g.rotate(r * Math.PI / 180); g.translate(0, 330); } g.scale(sc, sc);
      T_.rick(g, o, op); if (who === 'elder') T_.elderMarks(g); g.restore(); } };
};
let T_ = null;
const lying = (who, opts, pos, f, ang = -90) => ({ ...card(who, opts, pos, f, { rot: 0, sway: false }),
  key: JSON.stringify([who, 'lie', opts, ang]), y: pos[1],
  draw: ({ g }) => { g.save(); g.translate(560, 880); g.rotate(ang * Math.PI / 180); g.scale(0.72, 0.72); T_.rick(g, O[who], { ...opts }); g.restore(); } });
// keep the card a little toward the camera so 3D props (bike) never slice it
const toward = (p, C, d) => { const v = [C.pos[0] - p[0], 0, C.pos[2] - p[2]], l = Math.hypot(v[0], v[2]) || 1; return [p[0] + v[0] / l * d, p[1], p[2] + v[2] / l * d]; };

// Rodel riding: pedal phase from distance travelled
const riding = (f, sid, opts = {}, extra = {}) => {
  const x = riderX(f), C = camAt(f, sid), ph = (x * 0.9) % 1;
  return card('rodel', { L: 'hold', R: 'hold', walk: ph < 0 ? ph + 1 : ph, ...opts }, toward([x, 0.24, 0.05], C, 0.32), f, extra);
};

const ACT = {
  hook: (f, sid) => {
    const out = [];
    if (f < IMPACT.hook) out.push(riding(f, sid, { expr: step([[0, 'nervous'], [30, 'shock']], f), look: 0.6 }));
    else { // thrown into the air, spinning up and out of frame
      const t = (f - IMPACT.hook) / 30; const x = 17 + t * 1.2, y = 0.3 + 6.2 * t - 4.0 * t * t * 0.2;
      if (y < 9) out.push(card('rodel', { expr: 'shock', L: 'up', R: 'wave', walk: 0.25 }, [x, y, 0.6], f, { rot: q((f - IMPACT.hook) * 14, 0), sway: false }));
    }
    out.push(card('taho', { expr: f > 56 ? 'shock' : 'smile', R: f > 56 ? 'up' : 'holdUp', propR: 'ladle', walk: q(((f * 0.035) % 1), 2) }, [12.6 + f * 0.012, 0.12, -3.0], f));
    out.push(card('bining', { expr: f > 58 ? 'shock' : 'neutral', L: f > 58 ? 'mouth' : 'hip', R: f > 58 ? 'mouth' : 'hang', look: 0.6 }, [19.8, 0.12, -3.3], f));
    return out;
  },
  wake: (f) => {
    const e = step([[155, 'sleepy'], [166, 'nervous'], [178, 'shock'], [205, 'shock']], f);
    return [lying('rodel', { expr: e, blink: f < 166 ? 1 : blinkAt(f, 1), look: f > 205 ? 0.4 : 0 }, [100.0, 0, 1.5], f),
      card('folk2', { expr: 'beam', R: { a: 'hang', b: 'wave', t: q(clamp((f - 214) / 8), 2) }, look: -0.5 }, [102.4, 0, -2.5], f)];
  },
  bakery: (f, sid) => {
    const C = camAt(f, sid);
    const e = step([[256, 'smile'], [324, 'grin'], [371, 'think'], [428, 'neutral'], [440, 'shock'], [470, 'nervous']], f);
    const L = arm([[256, 'hang'], [324, 'thumb'], [360, 'hold'], [428, 'hang'], [446, 'up']], f);
    const R = arm([[256, 'hip'], [324, 'hip'], [360, 'hold'], [428, 'hang'], [446, 'mouth']], f);
    const holding = f >= 371 && f < 420 && ((f - 371) % 8) < 5;
    const run = f > 455 ? (f - 455) : 0;
    const x = -20.0 + (f >= 371 && f < 420 ? -0.5 : 0) + run * 0.03;
    const rodel = card('rodel', { expr: e, L, R, propL: holding ? 'pandesal' : null, look: f > 440 && f < 470 ? 0.7 : 0, walk: run ? q((run * 0.07) % 1, 2) : null, squash: f >= 446 && f < 452 ? 0.06 : 0 }, toward([x, 0.12, -1.55], C, 0.2), f);
    const baker = card('baker', { expr: step([[256, 'smile'], [371, 'beam'], [440, 'smugsmile']], f), L: 'hold', R: arm([[256, 'hold'], [371, 'wave'], [400, 'hold']], f), propL: 'pandesal' }, [-21.6, 0.12, -3.3], f);
    const taho = card('taho', { expr: 'smile', R: 'holdUp', propR: 'ladle', walk: q(((f * 0.035) % 1), 2) }, [-24 + (f - 256) * 0.03, 0.12, -2.9], f);
    return [rodel, baker, taho];
  },
  bining: (f, sid) => {
    const yell = f >= 563 && f < 666;
    const bining = card('bining', { expr: step([[489, 'smugsmile'], [524, 'stern'], [563, 'angry'], [600, 'smirk'], [640, 'laugh']], f), talk: talk(f, yell && f < 655),
      L: arm([[489, 'hip'], [563, 'hip'], [640, 'mouth']], f), R: arm([[489, 'hang'], [524, 'point'], [600, 'point'], [618, 'hang'], [640, 'mouth']], f), look: -0.4 }, [-11.0, 0.12, -3.25], f);
    const rodel = riding(f, sid, { expr: step([[489, 'nervous'], [563, 'shock'], [600, 'angry']], f), look: 0.5 });
    return [bining, rodel];
  },
  tambay: (f, sid) => {
    const lol = f >= 672;
    const t1 = card('tambay1', { pose: 'sit', expr: step([[672, 'laugh'], [756, 'grin'], [800, 'laugh']], f), R: arm([[672, 'holdUp'], [700, 'mouth'], [740, 'holdUp']], f), propR: 'softdrink', L: 'hang', squash: q(0.03 * Math.abs(Math.sin(f * 0.5)), 2) }, [-5.65, 0.46, -3.3], f);
    const t2 = card('tambay2', { pose: 'sit', expr: step([[672, 'laugh'], [750, 'grin'], [790, 'smirk'], [812, 'laugh']], f), talk: talk(f, f >= 750 && f < 830),
      L: arm([[672, 'hang'], [750, 'wave'], [790, 'point']], f), R: 'hang', look: f > 790 ? 0.8 : 0 }, [-5.0, 0.46, -3.3], f);
    const t3 = card('tambay3', { expr: step([[672, 'smirk'], [700, 'laugh'], [760, 'smirk'], [810, 'laugh']], f), L: arm([[672, 'cross'], [700, 'mouth'], [760, 'cross']], f), R: arm([[672, 'cross'], [700, 'hip'], [760, 'cross']], f) }, [-4.25, 0.12, -3.55], f);
    const rodel = riding(f, sid, { expr: step([[672, 'nervous'], [760, 'angry']], f), look: -0.6 });
    const taho = card('taho', { expr: 'laugh', R: 'holdUp', propR: 'ladle', walk: q(((f * 0.035) % 1), 2) }, [-8.6 + (f - 672) * 0.02, 0.12, -2.9], f);
    return [t1, t2, t3, rodel, taho];
  },
  pedal: (f, sid) => {
    const out = [];
    if (f < IMPACT.pedal) out.push(riding(f, sid, { expr: step([[834, 'angry'], [1019, 'nervous'], [1060, 'shock']], f), look: f > 1019 && f < 1060 ? -0.7 : 0.3,
      L: f > 1066 ? 'up' : 'hold', R: f > 1066 ? 'up' : 'hold' }));
    else { const t = (f - IMPACT.pedal) / 30, x = 17 + t * 1.5, y = 0.3 + t * 7;
      if (y < 9) out.push(card('rodel', { expr: 'shock', L: 'up', R: 'wave' }, [x, y, 0.7], f, { rot: q((f - IMPACT.pedal) * 16, 0), sway: false })); }
    if (f < 1000) out.push(card('taho', { expr: 'smile', R: 'holdUp', propR: 'ladle', walk: q(((f * 0.035) % 1), 2) }, [3.5 - (f - 834) * 0.01, 0.12, -3.0], f));
    if (f > 1100) out.push(card('baker', { expr: 'shock', L: 'mouth', R: 'mouth' }, [19.6, 0.12, -3.2], f));
    return out;
  },
  silent: (f) => {
    const e = step([[1144, 'sleepy'], [1180, 'neutral'], [1243, 'think'], [1300, 'shock'], [1345, 'nervous']], f);
    return [lying('rodel', { expr: e, blink: f < 1170 ? 1 : blinkAt(f, 1), look: f > 1243 ? 0.5 : 0 }, [100.0, 0, 1.5], f)];
  },
  teka: (f, sid) => {
    const up = M.back(clamp((f - 1386) / 10));
    const e = step([[1386, 'think'], [1410, 'shock'], [1440, 'think']], f);
    return [card('rodel', { pose: 'sit', expr: e, L: arm([[1386, 'chin'], [1410, 'up']], f), R: arm([[1386, 'hang'], [1420, 'point']], f), look: 0.5, headTilt: 6 }, [99.6, 0.3 * up, 1.5], f)];
  },
  world: (f) => {
    const st = M.back(clamp((f - 1466) / 9));
    const walkZ = keyed([[1540, 1.4], [1668, -2.4]], f), walking = f > 1540;
    const e = step([[1466, 'nervous'], [1496, 'shock'], [1583, 'think'], [1642, 'beam']], f);
    const rodel = f < 1478 ? card('rodel', { pose: 'sit', expr: 'think', L: 'up', R: 'hang' }, [99.6, 0.3, 1.5], f)
      : card('rodel', { expr: e, L: arm([[1466, 'up'], [1500, 'hang'], [1583, 'point'], [1642, 'wave']], f), R: arm([[1466, 'up'], [1500, 'hang'], [1642, 'hip']], f),
        walk: walking ? q((f * 0.045) % 1, 2) : null, squash: q(0.08 * (1 - st), 2), look: f > 1583 ? 0.7 : 0 }, [99.6 + (walking ? (f - 1540) * 0.006 : 0), 0, walking ? walkZ : 1.5], f);
    const k = card('folk2', { expr: 'beam', R: { a: 'wave', b: 'up', t: q(0.5 + 0.5 * Math.sin(f * 0.2), 2) }, look: -0.4 }, [103.6, 0, -6.0], f);
    return [rodel, k];
  },
  gate: (f) => {
    const rz = keyed([[1669, -5.0], [1915, -13.2]], f);
    const rodel = card('rodel', { expr: step([[1669, 'nervous'], [1723, 'shock'], [1791, 'think'], [1855, 'shock']], f), walk: q((f * 0.04) % 1, 2), look: 0.2, L: 'hang', R: 'hang' }, [99.7, 0, rz], f);
    const elder = card('elder', { expr: step([[1669, 'smile'], [1791, 'beam'], [1855, 'smile']], f), R: { a: 'wave', b: 'up', t: q(0.5 + 0.5 * Math.sin(f * 0.16), 2) }, L: 'hang', look: -0.2 }, [100.4, 0, -18.6], f);
    const f1 = card('folk1', { expr: step([[1669, 'think'], [1723, 'smile']], f), L: 'hold', propL: 'lantern', R: 'wave' }, [101.6, 0, -19.3], f);
    const f2 = card('folk2', { expr: 'beam', R: { a: 'wave', b: 'up', t: q(0.5 + 0.5 * Math.sin(f * 0.22 + 1), 2) }, L: 'hang' }, [101.05, 0, -18.0], f);
    return [rodel, elder, f1, f2];
  },
  face: (f) => {
    const rz = keyed([[1916, -13.2], [1948, -16.9]], f);
    const shiver = f >= 1949 ? 0.012 * Math.sin(f * 2.1) : 0;
    const rodel = card('rodel', { expr: step([[1916, 'nervous'], [1949, 'shock'], [2003, 'nervous'], [2042, 'shock']], f), walk: f < 1948 ? q((f * 0.045) % 1, 2) : null,
      L: arm([[1916, 'hang'], [1949, 'cross']], f), R: arm([[1916, 'hang'], [1949, 'cross'], [2042, 'mouth']], f), look: 0.6 }, [99.75 + shiver, 0, rz], f);
    const elder = card('elder', { expr: step([[1916, 'smile'], [2003, 'smugsmile'], [2042, 'beam']], f), R: arm([[1916, 'wave'], [1990, 'hang'], [2042, 'point']], f), L: 'hang', look: -0.6 }, [100.4, 0, -18.6], f);
    const f1 = card('folk1', { expr: 'smile', L: 'hold', propL: 'lantern', R: 'hang' }, [101.6, 0, -19.3], f);
    const f2 = card('folk2', { expr: f > 2042 ? 'shock' : 'beam', R: 'wave', L: 'hang' }, [101.05, 0, -18.0], f);
    return [rodel, elder, f1, f2];
  },
};
export const actorsAt = (f, T, sid = shotAt(f).id) => { T_ = T; return ACT[sid](f, sid); };

// ---------------- 3D props (set-local coords) ----------------
// value: [x, y, z, rx, ry, rz, scale, alpha]; scale 0 hides.
const BOXSLOT = (i) => { const col = i % 2, row = Math.floor(i / 2) % 2, lay = Math.floor(i / 4); return [-0.52 + col * 0.0, 1.02 + lay * 0.16, -0.13 + row * 0.26, col]; };
const rackBoxes = (bx, bz, ry = 0, n = 12, pop = null) => {
  const P = {};
  for (let i = 0; i < 12; i++) {
    const [lx, ly, lz] = BOXSLOT(i); const c = Math.cos(ry), s = Math.sin(ry);
    let sc = i < n ? 1 : 0; if (pop) sc = pop(i);
    P['sbox' + i] = [bx + lx * c + lz * s, ly, bz - lx * s + lz * c, 0, ry, 0, sc];
  }
  return P;
};
const burst = (f, f0, origin, n = 12, key = 'sbox') => { // boxes fly out of the crash
  const P = {}, t = (f - f0) / 30;
  for (let i = 0; i < n; i++) { const a = i * 2.39, sp = 1.4 + (i % 4) * 0.5;
    P[key + i] = [origin[0] + Math.cos(a) * sp * t, Math.max(0.08, origin[1] + (2.5 + (i % 3)) * t - 4.9 * t * t), origin[2] + Math.sin(a) * sp * t, t * (3 + i), t * 2, t * (4 - i * 0.3), 1]; }
  return P;
};
const puffs = (f, f0, origin, key = 'puff', n = 10) => {
  const P = {}, t = (f - f0) / 30;
  for (let i = 0; i < n; i++) { if (t < 0 || t > 1.3) { P[key + i] = [0, -10, 0, 0, 0, 0, 0]; continue; }
    const a = i * 0.628, r = 0.3 + t * 1.4; P[key + i] = [origin[0] + Math.cos(a) * r, origin[1] + 0.2 + t * 0.6 + (i % 3) * 0.15, origin[2] + Math.sin(a) * r * 0.6, 0, 0, 0, 0.18 + t * 0.35, q(clamp(1 - t / 1.3), 2)]; }
  return P;
};
const PROPS = {
  hook: (f) => {
    const x = riderX(Math.min(f, IMPACT.hook)), P = {};
    if (f < IMPACT.hook) { P.bike = [x, 0, 0, 0, 0, 0, 1]; Object.assign(P, rackBoxes(x, 0)); P.wspin = f * 0.3; }
    else { const t = (f - IMPACT.hook) / 30; P.bike = [17 + t * 0.6, Math.max(0, 1.6 * t - 2.5 * t * t) , 0.6 + t * 0.6, 0, 0.3 + t, Math.min(t * 3, 2.9), 1]; P.wspin = f * 0.3; Object.assign(P, burst(f, IMPACT.hook, [17, 1.1, 0])); }
    P.jeep = [17, 0, jeepZ(f), 0, 0, 0, 1]; P.jspin = jeepZ(f) * 3; Object.assign(P, puffs(f, IMPACT.hook, [17, 0.5, 0.4]));
    P.taholoads = [12.6 + f * 0.012, 0, -3.0, 0, 0, 0, 1];
    return P;
  },
  wake: (f) => ({ bike2: [1.2, 1.08, 1.15, 0, 0.4, Math.PI, 1], wspin2: f * 0.08, ...floatBoxes(f) }),
  bakery: (f) => {
    const P = { bike: [-20.9, 0, -1.4, 0, 0, 0, 1], wspin: 0, jeep: [0, -20, 0, 0, 0, 0, 0] };
    const n = f < 371 ? 0 : Math.min(12, Math.floor((f - 371) / 4) + 1);
    Object.assign(P, rackBoxes(-20.9, -1.4, 0, 12, (i) => (i < n ? q(M.back(clamp((f - 371 - i * 4) / 5)), 2) : 0)));
    P.clockmin = f < 440 ? -0.9 : -0.9 - M.back(clamp((f - 440) / 8)) * 0.73; P.taholoads = [-24 + (f - 256) * 0.03, 0, -2.9, 0, 0, 0, 1];
    return P;
  },
  bining: (f) => {
    const x = riderX(f), P = { bike: [x, 0, 0, 0, 0, 0, 1], wspin: x * 3, jeep: [0, -20, 0, 0, 0, 0, 0], ...rackBoxes(x, 0) };
    for (let i = 0; i < 3; i++) { const t = ((f * 0.02 + i / 3) % 1); P['zz' + i] = [-10.25 + t * 0.25, 1.32 + t * 0.5, -4.0, 0, 0, t * 0.6, q(0.4 + t * 0.6, 2)]; }
    P.turtle = [-10.3, 1.0 + 0.008 * Math.sin(f * 0.15), -4.0, 0, -0.6, 0, 1];
    return P;
  },
  tambay: (f) => { const x = riderX(f); return { bike: [x, 0, 0, 0, 0, 0, 1], wspin: x * 3, jeep: [0, -20, 0, 0, 0, 0, 0], ...rackBoxes(x, 0), taholoads: [-8.6 + (f - 672) * 0.02, 0, -2.9, 0, 0, 0, 1] }; },
  pedal: (f) => {
    const P = {}, x = riderX(Math.min(f, IMPACT.pedal));
    if (f < IMPACT.pedal) { P.bike = [x, 0, 0, 0, 0, 0, 1]; Object.assign(P, rackBoxes(x, 0)); P.wspin = x * 3; }
    else { const t = (f - IMPACT.pedal) / 30; P.bike = [17 + t * 0.6, Math.max(0, 1.6 * t - 2.5 * t * t), 0.6 + t * 0.6, 0, 0.3 + t, Math.min(t * 3, 2.9), 1]; P.wspin = f * 0.3; Object.assign(P, burst(f, IMPACT.pedal, [17, 1.1, 0])); }
    P.jeep = f < 1015 ? [17, 0, -30, 0, 0, 0, 0] : [17, 0, jeepZ(f), 0, 0, 0, 1]; P.jspin = jeepZ(f) * 3; Object.assign(P, puffs(f, IMPACT.pedal, [17, 0.5, 0.4]));
    P.taholoads = [3.5 - (f - 834) * 0.01, 0, -3.0, 0, 0, 0, f < 1000 ? 1 : 0];
    return P;
  },
  silent: (f) => ({ bike2: [1.2, 1.08, 1.15, 0, 0.4, Math.PI, 1], wspin2: f * 0.08, ...floatBoxes(f) }),
  teka: (f) => { const P = { bike2: [1.2, 1.08, 1.15, 0, 0.4, Math.PI, 1], wspin2: f * 0.08, ...floatBoxes(f) };
    const poke = clamp((f - 1426) / 6) * (1 - clamp((f - 1440) / 20)); P.obox3 = [P.obox3[0] + 0.15 * poke, P.obox3[1] + 0.25 * poke, P.obox3[2], P.obox3[3] + poke, P.obox3[4], P.obox3[5], 1]; return P; },
  world: (f) => ({ bike2: [1.2, 1.08, 1.15, 0, 0.4, Math.PI, 1], wspin2: f * 0.06, ...floatBoxes(f), sing: f >= 1642 ? 1 : 0 }),
  gate: (f) => ({ ...floatBoxes(f), sing: 1, bike2: [1.2, 1.08, 1.15, 0, 0.4, Math.PI, 1] }),
  face: (f) => ({ sing: f < 1949 ? 1 : 0, frost: f >= 1949 ? q(M.back(clamp((f - 1949) / 10)), 2) : 0, align: f >= 2030 ? q(M.easeOut(clamp((f - 2030) / 22)), 2) : 0, rings: f >= 2042 ? (f - 2042) / 30 : -1, bike2: [1.2, 1.08, 1.15, 0, 0.4, Math.PI, 1] }),
};
// 12 pandesal boxes floating in a loose ring over Rodel (other world)
const floatBoxes = (f) => { const P = {}; for (let i = 0; i < 12; i++) { const a = i / 12 * Math.PI * 2 + f * 0.004;
  P['obox' + i] = [0.4 + Math.cos(a) * (0.9 + (i % 3) * 0.25), 1.6 + (i % 4) * 0.35 + 0.08 * Math.sin(f * 0.05 + i), 0.6 + Math.sin(a) * 0.7, f * 0.004 * (i % 3 + 1), f * 0.006 + i, 0.3 * Math.sin(f * 0.03 + i), 1]; } return P; };
export const propsAt = (f, sid = shotAt(f).id) => { const P = PROPS[sid](f); const o = {}; for (const [k, v] of Object.entries(P)) o[k] = Array.isArray(v) ? v.map((x) => +(+x).toFixed(4)) : +(+v).toFixed(4); return o; };
