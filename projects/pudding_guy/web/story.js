// Word-by-word continuous-flight storyboard for "The Man Who Bought 12,000 Puddings And Never Ate One"
// True story: David Phillips, UC Davis engineer, 1999 Healthy Choice mail-in promo (12,150 cups -> 1.25M miles).
// Exports the Blender XF contract: TOTAL, SHOTS, XF, shotAt, camAt(f, sid), dofAt(f, sid), actorsAt(f, T, sid), propsAt(f, sid).
// Shot starts are locked to word onsets in work/words.json. Every shot <= 66 f (2.2 s); set changes are 8-frame moving dissolves.
// Motion quantised to 0.02 (Rule 48b). Interior camera keys clamped inside walls/ceiling (Rule 51).

export const FPS = 30;
export const TOTAL = 2057;   // last word "laughed." ends f2048 -> +0.3 s
export const XF = 8;

export const SX = { market: 0, lot: 100, home: 200, hall: 300, office: 400, cabin: 500, lot_dusk: 600 };

const RAW = [
  // ---- HOOK: market (bright fluorescent supermarket) ----
  ['h1', 0, 'market'],     // He buys 12,000            -> mid-action shelf swipe, cups fly into cart, fast push
  ['h2', 49, 'market'],    // cups of chocolate pudding -> macro tumbling cup -> pull back to cart mountain
  ['h3', 101, 'market'],   // and never eats a single one -> cup to mouth... tossed into cart, Teddy gapes
  ['y1', 167, 'market'],   // You see, it's 1999        -> whip up to Y2K banner + 1999 calendar
  ['y2', 218, 'market'],   // Engineer David Phillips   -> dolly along aisle (cups parallax FG)
  ['y2b', 251, 'market'],  // is reading a pudding label in aisle seven -> push to AISLE 7 sign + David reading
  ['y3', 310, 'market'],   // Tiny print. Every 10 barcodes -> macro cutaway on giant label card (spot glow)
  ['y3b', 367, 'market'],  // earn 1,000 airline miles  -> paper planes burst out of label, follow-the-object
  ['y4', 428, 'market'],   // Each cup costs 25 cents   -> tilt down to glowing 25c shelf tag, David taps it
  ['m1', 485, 'market'],   // He does the math on the shopping cart -> calculator on cart handle, orbit
  ['m2', 532, 'market'],   // Then he empties the shelf -> full shelf swipe cascade + shake
  ['c1', 580, 'market'],   // The cashier squints       -> whip to checkout, Dot squints over barcode
  ['c1b', 617, 'market'],  // "Big dessert night, huh?" -> Dot talks, line shoppers snicker, belt full of cups
  ['c2', 655, 'market'],   // He shrugs. Y2K.           -> David shrugs, push to wall TV "Y2K!"
  ['c2b', 709, 'market'],  // The world's ending.       -> TV globe flashes red, shoppers gasp
  ['c3', 744, 'market'],   // I like chocolate.         -> David grin + cup, Dot facepalm
  // ---- lot (morning street of stores) ----
  ['l1', 774, 'lot'],      // Week two, he hits ten more stores -> wagon whips past row of store signs
  ['l2', 827, 'lot'],      // A manager names him       -> Hal points from store door
  ['l2b', 869, 'lot'],     // Pudding Guy.              -> push onto hand-lettered PUDDING GUY window sign
  ['l3', 897, 'lot'],      // Kids point.               -> Teddy & June point + laugh
  ['l4', 923, 'lot'],      // His trunk sags            -> macro on overloaded wagon tail
  ['l4b', 949, 'lot'],     // lower than his reputation -> suspension slams, sparks, pull-back with laughing crowd
  // ---- home (night: garage + living room) ----
  ['g1', 997, 'home'],     // Then the stack hits the garage ceiling -> tower grows, BONK
  ['g2', 1058, 'home'],    // Then the living room.     -> push through doorway into buried living room
  ['g3', 1092, 'home'],    // Then 12,150               -> tally board flips up, crane over cup sea
  ['g3b', 1141, 'home'],   // cups.                     -> pull back wide
  ['w1', 1173, 'home'],    // Wait,                     -> dutch close-up David on cup pile
  ['w1b', 1202, 'home'],   // who peels 12,000 barcodes? -> giant 3D "?" pops, clock ticks
  // ---- hall (golden-hour charity hall) ----
  ['s1', 1258, 'hall'],    // You see, he drives every cup -> doors burst open, David carries tower in
  ['s1b', 1300, 'hall'],   // to the Salvation Army.    -> volunteers cheer under FOOD DRIVE banner
  ['s2', 1342, 'hall'],    // Volunteers peel the labels -> macro peel -> labels flutter into bin
  ['s2b', 1379, 'hall'],   // and they keep all the pudding -> Rico hugs a stack, Marge winks
  ['a1', 1418, 'hall'],    // It's like returning bottles for cash -> bottle-return machine, coins
  ['a1b', 1467, 'hall'],   // except the bottles are still full -> full bottles slosh in
  ['a1c', 1520, 'hall'],   // and the cash is airplanes -> paper planes shoot out of the slot, follow
  // ---- office (moody miles office) ----
  ['o1', 1565, 'office'],  // The airline counts the barcodes -> Norm buried in barcodes, adding machine
  ['o2', 1603, 'office'],  // 1.25                      -> counter board flips
  ['o2b', 1638, 'office'], // million miles.            -> 1,250,000 glows, Norm shock, tape spills
  ['o3', 1694, 'office'],  // That's the moon and back. Twice. -> plane orbits moon model twice
  ['o4', 1755, 'office'],  // Plus an $815 tax          -> tax form flies in
  ['o4b', 1807, 'office'], // write-off for the pudding he gave away -> DEDUCTED stamp slams
  // ---- cabin (first class at sunset) + finale over the store ----
  ['f1', 1861, 'cabin'],   // $3,000 of dessert         -> long receipt unrolls past Gloria's trolley
  ['f2', 1918, 'cabin'],   // And the guy who never ate one -> Gloria offers pudding, David waves it off
  ['f2b', 1959, 'cabin'],  // flies first class         -> David reclines, beams; clouds stream past window
  ['f3', 1991, 'lot_dusk'], // past every store that laughed -> jet roars over the store, everyone gapes
];
export const SHOTS = RAW.map(([id, a, set], i) => ({ id, a, b: (i + 1 < RAW.length ? RAW[i + 1][1] : TOTAL) - 1, set }));
const BY_ID = Object.fromEntries(SHOTS.map((s) => [s.id, s]));
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

// ---- helpers (quantisation <= 0.02) ----
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
const ease = (t) => { t = clamp(t); return t * t * (3 - 2 * t); };
// Ricks two-speed curve: fast eased move-in (first ~34%) then a continuous slow drift (never parks)
const fastDrift = (u) => { u = clamp(u); const w = 1 - Math.pow(1 - Math.min(1, u / 0.34), 3); return 0.62 * w + 0.38 * u; };
const q2 = (x) => Math.round(x * 50) / 50;
const blendArm = (a, b, t) => { const tt = q2(clamp(t)); if (tt <= 0.02) return a; if (tt >= 0.98) return b; return { a, b, t: tt }; };
const blink = (f, seed) => ((f + seed * 17) % 53 < 3 ? 1 : 0);
const flap = (f, on) => (on ? (Math.sin(f * 1.15) > 0.15 ? 0.8 : (Math.sin(f * 1.15) > -0.45 ? 0.3 : 0)) : 0);
const dart = (f, seed, base = 0, amp = 0.35) => q2(clamp(base + amp * Math.sin(Math.floor((f + seed * 11) / 14) * 2.3 + seed), -0.9, 0.9));
const sway = (f, seed, amp = 0.02) => amp * Math.sin(f * 0.09 + seed * 1.7);
// expression timeline inside a shot: list of [u, expr]
const exAt = (u, list) => { let e = list[0][1]; for (const [k, v] of list) if (u >= k) e = v; return e; };

// ---- camera shake (handheld drift always on + real impact hits) ----
const SHAKE_AT = [
  [6, 0.06],     // hook: cups crash into cart
  [380, 0.04],   // planes burst out of label
  [552, 0.07],   // empties the shelf
  [700, 0.035],  // Y2K TV flash
  [955, 0.08],   // suspension slams, sparks
  [1030, 0.06],  // tower hits ceiling
  [1262, 0.05],  // hall doors burst open
  [1525, 0.045], // planes shoot from machine
  [1640, 0.06],  // 1,250,000 locks in
  [1815, 0.07],  // DEDUCTED stamp
  [2000, 0.09],  // jet roars over
];
function addShake(f, pos, look, roll) {
  const t = f / 30;
  let dx = 0.012 * Math.sin(t * 2.7 + 0.4) + 0.006 * Math.sin(t * 6.3);
  let dy = 0.010 * Math.cos(t * 2.3 + 1.1) + 0.005 * Math.sin(t * 5.7);
  let dr = 0.28 * Math.sin(t * 1.9);
  for (const [sf, amp] of SHAKE_AT) {
    const d = f - sf;
    if (d >= 0 && d < 14) { const e = Math.exp(-d * 0.28) * amp; dx += e * Math.sin(d * 2.9); dy += e * Math.cos(d * 3.7); dr += e * 22 * Math.sin(d * 3.3); }
  }
  return { pos: [pos[0] + dx, pos[1] + dy, pos[2]], look: [look[0] + dx * 0.45, look[1] + dy * 0.45, look[2]], roll: roll + dr };
}

// Interior bounds (set-local) — camera never leaves the room (Rule 51)
const ROOM = {
  market: [-6.7, 6.7, 0.5, 3.9, -2.05, 4.6],
  home:   [-5.7, 5.7, 0.5, 3.15, -3.9, 4.2],
  hall:   [-6.2, 6.2, 0.5, 3.9, -3.7, 4.4],
  office: [-4.6, 4.6, 0.5, 3.3, -3.6, 3.9],
  cabin:  [-6.0, 6.0, 0.55, 2.15, -1.25, 1.55],
};
function clampRoom(set, x0, p) {
  const r = ROOM[set]; if (!r) return p;
  return [clamp(p[0], x0 + r[0], x0 + r[1]), clamp(p[1], r[2], r[3]), clamp(p[2], r[4], r[5])];
}

// ---- camera plan: [posA, posB, lookA, lookB, fovA, fovB, rollA, rollB, fstop] (set-local) ----
// Faces: standing adult ~1.55 m, kid ~1.12 m, seated ~1.0 m. Exterior sidewalk y = 0.14.
const CAM = {
  // market: shelf front z=-2.3, David ~(-1.2,0,-1.45), cart ~(-0.35,0,-1.25); checkout Dot (5.6,0,-2.35)
  h1:  [[0.9, 1.35, 1.2],  [0.2, 1.62, 2.55],  [-0.75, 1.12, -1.6], [-0.7, 1.32, -1.75], 50, 54, -3.0, 1.2, 3.2],
  h2:  [[-0.15, 1.18, -0.35], [1.35, 1.75, 2.35], [-0.35, 1.05, -1.25], [-0.6, 1.25, -1.55], 42, 52, 2.4, -1.6, 2.6],
  h3:  [[-2.75, 1.5, 1.6], [-1.6, 1.58, 1.15], [-1.05, 1.42, -1.55], [-1.0, 1.46, -1.55], 50, 46, -2.0, 2.0, 3.0],
  y1:  [[-1.4, 1.55, 1.6], [-2.3, 2.15, 2.4],  [-1.5, 2.45, -2.5], [-2.5, 2.9, -2.6], 50, 56, 2.2, -1.6, 4.4],
  y2:  [[-4.6, 1.6, 0.9],  [-3.0, 1.62, 1.35], [-3.0, 1.38, -1.9], [-1.6, 1.42, -1.7], 50, 50, -1.8, 1.6, 3.6],
  y2b: [[-0.4, 1.7, 1.45], [-1.15, 1.66, 0.95], [-1.25, 1.62, -1.6], [-1.3, 1.6, -1.7], 52, 46, 2.0, -1.8, 3.0],
  y3:  [[-1.0, 1.5, 1.75], [-1.05, 1.48, 1.4], [-1.08, 1.45, -1.5], [-1.06, 1.45, -1.5], 46, 44, -1.2, 1.6, 2.2],
  y3b: [[-0.7, 1.55, 0.2], [1.6, 2.1, 1.9],     [-0.8, 1.6, -1.3], [0.6, 2.3, -1.6], 48, 56, 2.6, -2.2, 3.8],
  y4:  [[-2.3, 1.75, 0.9], [-2.05, 1.32, 0.5], [-2.05, 1.6, -2.0], [-2.0, 1.12, -2.1], 50, 46, -2.0, 1.8, 2.8],
  m1:  [[0.85, 1.6, 0.6],  [-1.05, 1.66, 1.35], [-0.6, 1.3, -1.3], [-0.65, 1.34, -1.35], 50, 50, 2.4, -2.0, 3.0],
  m2:  [[-3.4, 1.85, 2.4], [-0.2, 1.75, 2.9],  [-1.6, 1.3, -1.9], [-0.9, 1.3, -1.8], 56, 54, -2.6, 2.2, 4.2],
  c1:  [[2.8, 1.72, 1.4],  [4.5, 1.7, 1.0], [5.3, 1.55, -2.2], [5.55, 1.6, -2.35], 50, 44, 2.4, -1.6, 2.8],
  c1b: [[3.2, 1.75, 2.3],  [4.4, 1.7, 2.0],    [4.4, 1.38, -1.4], [4.9, 1.42, -1.6], 54, 52, -2.0, 2.0, 3.6],
  c2:  [[3.9, 1.62, 1.35], [5.05, 2.05, 0.55], [4.75, 1.5, -1.0], [6.2, 2.45, -3.1], 50, 46, 1.8, -2.2, 3.2],
  c2b: [[5.3, 2.1, 0.2],   [4.2, 1.82, 2.05], [6.3, 2.5, -3.1], [5.2, 1.6, -1.6], 44, 54, -2.4, 2.2, 3.6],
  c3:  [[4.35, 1.6, 0.75], [5.35, 1.62, 0.95], [4.95, 1.52, -1.05], [5.25, 1.55, -1.5], 48, 46, 2.0, -1.8, 3.0],
  // lot: storefront faces z~-4.0, sidewalk z -4..-0.2 (y .14), road z>0; wagon along x at z=1.2
  l1:  [[-7.5, 2.6, 6.2],  [-1.0, 2.45, 5.4],  [-6.0, 1.2, -1.0], [0.2, 1.15, -1.2], 54, 52, -2.8, 2.2, 5.0],
  l2:  [[1.2, 1.75, 2.4],  [-0.6, 1.72, 1.6],  [-1.9, 1.62, -2.6], [-2.0, 1.66, -2.7], 50, 48, 2.0, -1.8, 3.4],
  l2b: [[-0.9, 1.75, -0.4], [-1.3, 1.82, -1.6], [-1.5, 1.8, -3.9], [-1.45, 1.8, -3.95], 50, 42, -1.6, 1.8, 2.6],
  l3:  [[3.2, 1.3, 1.1],   [2.2, 1.28, 0.6],  [1.9, 1.18, -1.7], [2.0, 1.2, -1.75], 50, 46, 2.2, -2.0, 2.8],
  l4:  [[-1.2, 1.0, 3.6],  [-0.7, 1.1, 3.0], [0.8, 0.85, 0.6], [0.85, 0.8, 0.5], 46, 42, -2.0, 2.0, 2.4],
  l4b: [[-0.8, 1.1, 3.4],  [-1.6, 2.05, 6.0], [0.8, 0.8, 0.7], [0.6, 1.2, -0.6], 46, 56, 2.4, -2.0, 4.6],
  // home: garage x<0.4 (towers), living x>0.4, back wall z=-4.4, ceiling 3.3; David garage (-2.0,0,-1.5)
  g1:  [[-1.2, 0.9, 2.3],  [-2.0, 1.75, 3.2],  [-2.5, 1.6, -2.6], [-2.6, 2.1, -2.8], 50, 56, -2.2, 2.0, 4.0],
  g2:  [[-0.5, 1.62, 2.2], [2.4, 1.66, 1.6],  [0.5, 1.4, -2.0], [2.0, 1.35, -2.4], 52, 54, 2.0, -2.0, 3.8],
  g3:  [[3.0, 2.05, 1.2],  [1.6, 2.6, 2.4],   [2.2, 1.7, -3.4], [1.0, 1.5, -3.0], 50, 56, -2.0, 1.8, 4.4],
  g3b: [[0.6, 2.4, 2.2],   [-0.4, 2.95, 4.0], [1.2, 1.35, -2.3], [1.1, 1.25, -2.4], 56, 60, 2.0, -1.4, 5.0],
  w1:  [[-1.3, 1.25, 0.2], [-1.0, 1.22, -0.05], [-1.7, 1.2, -1.55], [-1.7, 1.22, -1.55], 46, 42, 6.0, 7.5, 2.6],
  w1b: [[-0.3, 1.45, 1.35], [-2.8, 1.6, 1.25], [-1.75, 1.55, -1.7], [-1.9, 1.7, -1.8], 50, 52, -3.0, 2.0, 3.4],
  // hall: doors at back-left x=-4.2 (z=-4.3), tables z=-1.9, volunteers behind z=-2.6, machine (4.3,0,-3.1)
  s1:  [[-1.8, 1.6, 2.6],  [-3.0, 1.66, 1.4], [-4.2, 1.55, -3.6], [-3.6, 1.45, -2.6], 50, 52, 2.4, -1.8, 4.2],
  s1b: [[-3.4, 1.75, 1.9], [-0.4, 1.8, 2.5],  [-2.2, 1.6, -2.4], [-0.6, 1.62, -2.5], 54, 54, -2.0, 2.0, 4.0],
  s2:  [[-0.45, 1.25, -0.9], [0.3, 1.55, 0.6], [-0.35, 0.95, -1.75], [-0.2, 1.3, -2.2], 40, 50, 2.0, -2.0, 2.4],
  s2b: [[1.9, 1.62, 1.4],  [0.6, 1.62, 1.1],  [0.55, 1.5, -2.4], [0.45, 1.52, -2.5], 50, 48, -2.0, 2.0, 3.2],
  a1:  [[1.6, 1.7, 1.2],   [3.0, 1.62, 0.65], [3.8, 1.35, -2.8], [4.15, 1.35, -2.95], 52, 48, 2.2, -1.8, 3.2],
  a1b: [[3.7, 1.3, 0.4], [3.8, 1.32, 0.0], [3.8, 1.2, -2.6], [3.82, 1.22, -2.65], 46, 40, -2.4, 2.0, 2.4],
  a1c: [[3.4, 1.45, -0.6], [0.9, 2.2, 2.3],   [4.0, 1.5, -2.7], [2.0, 2.4, -1.4], 46, 56, 2.6, -2.4, 3.6],
  // office: desk (0,0,-2.0), Norm (0.1,0,-2.7), counter board back wall (0,2.45,-3.95), moon (-2.7,2.55,-2.4)
  o1:  [[1.8, 1.7, 1.6],   [0.6, 1.62, 1.2],  [0.25, 1.35, -2.4], [0.15, 1.42, -2.5], 52, 48, 2.0, -1.8, 3.2],
  o2:  [[0.9, 1.85, 0.9],  [0.3, 1.95, 0.6], [0.0, 2.05, -3.6], [0.0, 2.15, -3.6], 54, 52, -1.6, 1.8, 3.2],
  o2b: [[0.2, 2.3, 0.2],   [1.5, 1.75, 1.9],  [0.0, 2.35, -3.9], [0.15, 1.7, -2.8], 46, 54, 2.0, -2.0, 4.0],
  o3:  [[-0.9, 1.75, 0.9], [-1.7, 2.05, 0.3], [-2.4, 2.1, -2.3], [-2.5, 2.2, -2.3], 50, 46, -2.2, 2.4, 3.0],
  o4:  [[2.3, 1.6, 1.3],   [1.25, 1.62, 1.2], [1.25, 1.5, -1.6], [0.6, 1.5, -2.2], 50, 48, 2.0, -2.0, 3.0],
  o4b: [[0.9, 1.35, -0.2], [1.9, 1.85, 1.6],  [0.8, 1.2, -1.6], [0.3, 1.45, -2.4], 44, 54, -2.4, 2.0, 3.4],
  // cabin: window wall z=-1.55 (windows y~1.25), seats z=-0.9 (David seated x=0), aisle z~0.3; Gloria (1.1,0,0.15)
  f1:  [[3.8, 1.6, 1.2],   [2.2, 1.55, 1.25], [1.4, 1.25, -0.3], [0.9, 1.2, -0.6], 54, 52, 2.2, -1.8, 3.4],
  f2:  [[1.9, 1.5, 1.35],  [1.2, 1.45, 1.4],  [0.45, 1.15, -0.6], [0.35, 1.12, -0.7], 52, 50, -2.0, 2.0, 3.0],
  f2b: [[-0.9, 1.35, 1.3], [0.4, 1.25, 1.1],  [0.0, 1.1, -0.85], [-0.1, 1.2, -1.3], 50, 48, 2.0, -2.2, 3.0],
  // lot_dusk finale: low hero angle up past the cast to the jet crossing over the store
  f3:  [[0.8, 0.75, 4.6],  [0.2, 1.1, 6.6],   [-0.6, 2.4, -2.0], [-0.4, 3.6, -3.0], 56, 64, -2.4, 2.0, 6.0],
};

export const camAt = (f, sid = shotAt(f).id) => {
  const S = BY_ID[sid] || shotAt(f), x0 = SX[S.set], c = CAM[S.id];
  return camOf(S, f, x0, c, true);
};
const rawCam = (S, f) => camOf(S, f, SX[S.set], CAM[S.id], false);
function camOf(S, f, x0, c, guard) {
  const rawU = (f - S.a) / Math.max(1, S.b - S.a), u = fastDrift(rawU);
  const p = lerp3(c[0], c[1], u), l = lerp3(c[2], c[3], u);
  const posW = clampRoom(S.set, x0, [x0 + p[0], p[1], p[2]]);
  const sh = addShake(f, posW, [x0 + l[0], l[1], l[2]], lerp(c[6], c[7], rawU));
  const fov = lerp(c[4], c[5], u);
  const P0 = clampRoom(S.set, x0, sh.pos);
  if (!guard) return { pos: P0, look: sh.look, fov, roll: sh.roll };
  const g = frameGuard(S, f, P0, sh.look, fov);
  return { pos: clampRoom(S.set, x0, g.pos), look: g.look, fov, roll: sh.roll };
}

// ---- framing guard: keep a fixed (per shot) group of heads fully inside the 9:16 safe zone, never a giant face ----
const ASP = 9 / 16, GROUP = {};
const headsOf = (f, sid) => actorsAt(f, null, sid).map((a) => ({ who: JSON.parse(a.key)[0], s: a.s, p: [a.x, a.y + (JSON.parse(a.key)[1].pose === 'sit' ? 1.05 : 1.42) * a.s / 0.86, a.z] }));
const viewAngles = (pos, look, p) => {
  const yawC = Math.atan2(look[0] - pos[0], -(look[2] - pos[2])), pitC = Math.atan2(look[1] - pos[1], Math.hypot(look[0] - pos[0], look[2] - pos[2]));
  const yaw = Math.atan2(p[0] - pos[0], -(p[2] - pos[2])), dist = Math.hypot(p[0] - pos[0], p[2] - pos[2]);
  let dy = yaw - yawC; while (dy > Math.PI) dy -= 2 * Math.PI; while (dy < -Math.PI) dy += 2 * Math.PI;
  return { dy, dp: Math.atan2(p[1] - pos[1], dist) - pitC, d: Math.hypot(dist, p[1] - pos[1]) };
};
function frameGuard(S, f, pos, look, fov) {
  const tv = Math.tan((fov * Math.PI) / 360), H = Math.atan(tv * ASP), V = Math.atan(tv);
  if (!(S.id in GROUP)) {  // choose the group once, at mid-shot, from the un-guarded camera
    const mf = Math.round((S.a + S.b) / 2), C0 = rawCam(S, mf), hs = headsOf(mf, S.id).map((h) => ({ ...h, ...viewAngles(C0.pos, C0.look, h.p) })).filter((h) => Math.abs(h.dy) < 1.4).sort((a, b) => a.dy - b.dy);
    const H0 = Math.atan(Math.tan((C0.fov * Math.PI) / 360) * ASP) * 0.8;
    let best = [];
    for (let i = 0; i < hs.length; i++) for (let j = i; j < hs.length; j++) {
      const w = hs[j].dy - hs[i].dy + 0.23 * 2 / Math.max(1, hs[i].d); if (w > 2 * H0) break;
      const sub = hs.slice(i, j + 1), cost = Math.abs((hs[i].dy + hs[j].dy) / 2);
      if (sub.length > best.length || (sub.length === best.length && cost < best.cost)) { best = sub; best.cost = cost; }
    }
    GROUP[S.id] = best.map((h) => h.who);
  }
  const want = GROUP[S.id];
  if (!want.length) return { pos, look };
  const hs = headsOf(f, S.id).filter((h) => want.includes(h.who));
  let P = pos.slice();
  // dolly back if the nearest face would be too big (head width > 55% of frame width)
  const near = Math.min(...hs.map((h) => viewAngles(P, look, h.p).d)), sMax = Math.max(...hs.map((h) => h.s));
  const needD = (0.36 * sMax / 0.86) / (2 * Math.tan(H) * 0.55);
  if (near < needD) { const fw = [look[0] - P[0], look[1] - P[1], look[2] - P[2]], n = Math.hypot(...fw); P = [0, 1, 2].map((i) => P[i] - (fw[i] / n) * (needD - near)); }
  const A_ = hs.map((h) => viewAngles(P, look, h.p));
  const mH = (a) => H * 0.9 - 0.23 / Math.max(0.5, a.d), mVt = V * 0.80 - 0.2 / Math.max(0.5, A_[0].d), mVb = V * 0.86;
  const lo = Math.max(...A_.map((a) => a.dy - mH(a))), hi = Math.min(...A_.map((a) => a.dy + mH(a)));
  let dYaw = lo <= hi ? Math.min(Math.max(0, lo), hi) : (lo + hi) / 2;
  if (lo <= hi) {  // keep bystanders either fully in or fully out (no half faces at the edge)
    const others = headsOf(f, S.id).filter((h) => !want.includes(h.who)).map((h) => viewAngles(P, look, h.p));
    const straddle = (d) => others.some((a) => { const e = Math.abs(a.dy - d), w = 0.23 / Math.max(0.5, a.d); return e > H - w - 0.01 && e < H + w + 0.01; });
    if (straddle(dYaw)) {
      let bestD = dYaw, bestC = 1e9;
      for (let k = 0; k <= 40; k++) { const d = lo + (hi - lo) * k / 40; if (!straddle(d) && Math.abs(d - dYaw) < bestC) { bestC = Math.abs(d - dYaw); bestD = d; } }
      dYaw = bestD;
    }
  }
  const plo = Math.max(...A_.map((a) => a.dp - mVt)), phi = Math.min(...A_.map((a) => a.dp + mVb));
  const dPit = plo <= phi ? Math.min(Math.max(0, plo), phi) : (plo + phi) / 2;
  if (Math.abs(dYaw) < 1e-6 && Math.abs(dPit) < 1e-6) return { pos: P, look };
  const v = [look[0] - P[0], look[1] - P[1], look[2] - P[2]], hz = Math.hypot(v[0], v[2]), L = Math.hypot(hz, v[1]);
  const yaw = Math.atan2(v[0], -v[2]) + dYaw, pit = Math.atan2(v[1], hz) + dPit;
  return { pos: P, look: [P[0] + L * Math.cos(pit) * Math.sin(yaw), P[1] + L * Math.sin(pit), P[2] - L * Math.cos(pit) * Math.cos(yaw)] };
}
export const dofAt = (f, sid = shotAt(f).id) => {
  const S = BY_ID[sid] || shotAt(f), C = camAt(f, sid);
  const d = Math.hypot(C.pos[0] - C.look[0], C.pos[1] - C.look[1], C.pos[2] - C.look[2]);
  return { focus: Math.max(0.6, d), fstop: CAM[S.id][8], cinf: 0, enabled: true };
};

// ---- cast (matches pudding_guy_cast.js) ----
const O = {
  david:   { outfit: 'engineer', hat: 'mop', hair: '#5b3a22', glasses: 'round', top: '#e8b23a', pants: '#b99b6b' },
  dot:     { outfit: 'marketvest', hairStyle: 'bouffant', hat: 'bouffant', hair: '#e07a2e', band: '#9be04a', top: '#6d3fa0', shirt: '#f59ab5', tag: 'DOT' },
  hal:     { outfit: 'manager', hat: 'combover', hair: '#6b6460', moustache: '#5a524c', tie: '#1d9a8f' },
  teddy:   { outfit: 'stripetee', hat: 'propeller', kid: true, top: '#e8483d', pants: '#2f6fb5' },
  june:    { outfit: 'raincoat', hat: 'puffs', hair: '#2a1b14', kid: true, top: '#f6cf2f', bobble: '#3aa0ff' },
  marge:   { outfit: 'volunteer', hat: 'silverbun', hair: '#c9c6c0', glasses: 'round', shirt: '#8fb38a' },
  rico:    { outfit: 'volunteer', hat: 'bandana', hatCol: '#2e9e5b', shirt: '#2b3f73', goatee: '#2a1d16' },
  gloria:  { outfit: 'attendant', hat: 'pillbox', hair: '#3a2418', hatCol: '#d8323c', scarf: '#d8323c' },
  norm:    { outfit: 'clerkshirt', hat: 'eyeshade', hair: '#1e1a18', glasses: 'round' },
  // background extras (base outfits, recoloured, never used before)
  shopA:   { outfit: 'tee', top: '#2bb3a3', pants: '#3b3f52', hat: 'flatcap', hatCol: '#a0522d' },
  shopB:   { outfit: 'dress', top: '#f08a5d', hairStyle: 'long', hair: '#7a3e1d' },
};

const makeActor = (T, who, opts, pos, s = 0.86) => {
  const o = {
    pose: opts.pose || 'stand', expr: opts.expr || 'neutral', look: opts.look != null ? q2(opts.look) : 0,
    L: opts.L || 'hang', R: opts.R || 'hang', propL: opts.propL || null, propR: opts.propR || null,
    headTilt: opts.headTilt ? Math.round(opts.headTilt) : 0, blink: opts.blink ? 1 : 0,
    talk: opts.talk ? q2(opts.talk) : 0, walk: opts.walk != null ? q2(((opts.walk % 1) + 1) % 1) : null, squash: opts.squash ? q2(opts.squash) : 0,
  };
  const ow = O[who];
  return { key: JSON.stringify([who, o]), draw: ({ g }) => { g.save(); g.translate(300, 975); g.scale(1.15, 1.15); T.rick(g, ow, o); g.restore(); }, x: pos[0], y: pos[1], z: pos[2], s };
};

export const actorsAt = (f, T, sid = shotAt(f).id) => {
  const S = BY_ID[sid] || shotAt(f), x0 = SX[S.set], u = clamp((f - S.a) / Math.max(1, S.b - S.a)), t = f / 30;
  const A = (who, opts, p, s) => makeActor(T, who, { blink: blink(f, who.length * 3 + 1), ...opts }, [x0 + p[0], p[1], p[2]], s);
  const id = S.id;

  if (S.set === 'market') {
    // checkout lane
    if (['c1', 'c1b', 'c2', 'c2b', 'c3'].includes(id)) {
      const quote = id === 'c1b';
      const davidE = id === 'c2' ? exAt(u, [[0, 'neutral'], [0.25, 'smirk'], [0.6, 'sly']]) : id === 'c2b' ? exAt(u, [[0, 'nervous'], [0.5, 'shock']]) : id === 'c3' ? 'beam' : exAt(u, [[0, 'neutral'], [0.55, 'nervous']]);
      const shrug = id === 'c2' ? Math.sin(clamp(u * 1.6) * Math.PI) : 0;
      return [
        A('dot', { expr: id === 'c1' ? exAt(u, [[0, 'neutral'], [0.3, 'stern'], [0.7, 'sly']]) : quote ? 'smirk' : id === 'c3' ? 'bored' : 'think', look: id === 'c1' ? dart(f, 2, -0.3, 0.25) : -0.45,
          L: id === 'c3' ? 'mouth' : 'hip', R: quote ? blendArm('holdUp', 'point', u * 2) : 'holdUp', propR: quote ? null : 'barcode', talk: flap(f, quote), headTilt: quote ? -6 + 4 * Math.sin(t * 5) : 0 }, [5.6, 0, -2.35]),
        A('david', { expr: davidE, look: 0.45, L: shrug > 0.05 ? blendArm('hang', 'up', shrug) : (id === 'c3' ? 'hold' : 'hang'), R: shrug > 0.05 ? blendArm('hang', 'up', shrug) : (id === 'c3' ? 'holdUp' : 'hip'),
          propR: id === 'c3' ? 'pudding' : null, propL: id === 'c3' ? 'puddingstack' : null, talk: flap(f, id === 'c2' && u > 0.45 || id === 'c2b' || id === 'c3'), headTilt: id === 'c3' ? 6 * Math.sin(t * 4) : 0 }, [4.65 + sway(f, 1), 0, -1.0]),
        A('shopA', { expr: quote || id === 'c3' ? 'laugh' : id === 'c2b' ? 'shock' : 'bored', look: 0.6, L: quote ? 'mouth' : 'hold', propL: quote ? null : 'coffee', R: 'hang', headTilt: quote ? 5 * Math.sin(t * 7) : 0 }, [3.3, 0, -0.55]),
        A('shopB', { expr: quote ? 'grin' : id === 'c2b' ? 'shock' : 'neutral', look: 0.5, L: 'hip', R: id === 'c2b' ? 'mouth' : 'hang' }, [2.45, 0, -0.2]),
      ];
    }
    // pudding aisle
    const davidPos = [lerp(-1.45, -1.15, ease(u)) + sway(f, 1), 0, -1.45];
    const teddy = (opts) => A('teddy', { look: 0.5, ...opts }, [-3.0, 0, -1.15]);
    if (id === 'h1') {
      return [A('david', { expr: exAt(u, [[0, 'grin'], [0.5, 'beam']]), look: 0.3, L: blendArm('point', 'hold', 1 - Math.abs(Math.sin(t * 6))), R: 'up', propL: 'puddingstack', headTilt: 5 * Math.sin(t * 6) }, [-1.15 + sway(f, 1, 0.05), 0, -1.45]),
        teddy({ expr: u > 0.3 ? 'shock' : 'neutral', L: 'mouth', R: 'hang' })];
    }
    if (id === 'h2') return [A('david', { expr: 'grin', look: 0.4, L: 'hold', propL: 'puddingstack', R: blendArm('holdUp', 'point', u), propR: 'pudding' }, davidPos), teddy({ expr: 'think', L: 'chin', R: 'hang' })];
    if (id === 'h3') {
      const toss = u > 0.55;
      return [A('david', { expr: exAt(u, [[0, 'smile'], [0.3, 'sly'], [0.55, 'smirk']]), look: toss ? 0.5 : 0.1, L: 'hip', R: toss ? blendArm('holdUp', 'point', (u - 0.55) * 3) : 'mouth', propR: toss ? null : 'pudding', headTilt: toss ? -5 : 4 }, davidPos),
        teddy({ expr: toss ? 'shock' : 'grin', L: toss ? 'mouth' : 'point', R: toss ? 'up' : 'hang' })];
    }
    if (id === 'y1') return [A('david', { expr: 'smile', look: -0.2, L: 'hold', R: 'hold', walk: f * 0.06 }, [lerp(-3.8, -1.9, u), 0, -1.35]), A('shopB', { expr: 'neutral', look: 0.4, L: 'hold', propL: 'coffee' }, [-4.9, 0, -1.6])];
    if (id === 'y2' || id === 'y2b') {
      return [A('david', { expr: exAt(u, [[0, 'think'], [0.5, 'neutral'], [0.8, 'think']]), look: dart(f, 1, -0.4, 0.2), L: 'chin', R: 'holdUp', propR: 'pudding', headTilt: -4 }, [id === 'y2' ? lerp(-2.4, -1.4, ease(u)) : -1.3, 0, -1.45]),
        A('shopA', { expr: 'bored', look: 0.5, L: 'hold', propL: 'coffee', walk: f * 0.05 }, [id === 'y2' ? lerp(-5.6, -4.3, u) : -4.3, 0, -0.9])];
    }
    if (id === 'y3') return [A('david', { expr: 'think', look: -0.3, L: 'chin', R: 'holdUp', propR: 'pudding', headTilt: -6 }, [-1.55, 0, -1.65])];
    if (id === 'y3b') return [A('david', { expr: exAt(u, [[0, 'shock'], [0.4, 'beam']]), look: 0.3, L: 'up', R: 'up', headTilt: 6 * Math.sin(t * 5) }, [-1.3, 0, -1.45]), teddy({ expr: 'shock', L: 'up', R: 'point' })];
    if (id === 'y4') return [A('david', { expr: exAt(u, [[0, 'think'], [0.5, 'smugsmile']]), look: -0.5, L: 'hip', R: blendArm('hang', 'point', u * 2), headTilt: -5 }, [-1.55, 0, -1.4])];
    if (id === 'm1') return [A('david', { expr: exAt(u, [[0, 'think'], [0.35, 'nervous'], [0.7, 'grin']]), look: dart(f, 1, 0.2, 0.3), L: 'hold', propL: 'calculator', R: blendArm('hold', 'point', Math.abs(Math.sin(t * 9))), headTilt: -4 }, [-1.05, 0, -1.45]),
      teddy({ expr: 'think', L: 'chin', R: 'hang' })];
    // m2: empties the shelf
    return [A('david', { expr: exAt(u, [[0, 'angry'], [0.35, 'beam']]), look: -0.6, L: blendArm('point', 'hold', Math.abs(Math.sin(t * 7))), R: blendArm('hold', 'point', Math.abs(Math.cos(t * 7))), walk: f * 0.07, headTilt: 4 * Math.sin(t * 7) }, [lerp(-2.6, -0.8, ease(u)), 0, -1.45]),
      teddy({ expr: 'shock', L: 'up', R: 'up' }), A('shopB', { expr: 'shock', look: 0.5, L: 'mouth', R: 'hang' }, [-4.4, 0, -0.9])];
  }

  if (S.set === 'lot' || S.set === 'lot_dusk') {
    const sy = 0.14;
    if (id === 'f3') {
      const look = 0.35;
      return [
        A('dot', { expr: u > 0.25 ? 'shock' : 'smirk', look: -0.2, L: u > 0.25 ? 'mouth' : 'hip', R: 'up' }, [-1.9, sy, -1.7]),
        A('hal', { expr: u > 0.2 ? 'shock' : 'laugh', look, L: 'up', R: u > 0.55 ? 'holdUp' : 'point', propR: u > 0.55 ? 'pudding' : null, headTilt: -6 }, [-0.6, sy, -1.2]),
        A('teddy', { expr: 'shock', look: -0.3, L: 'up', R: 'up', headTilt: -8 }, [0.55, sy, -1.0]),
        A('june', { expr: u > 0.5 ? 'grin' : 'shock', look: -0.3, L: 'wave', R: 'up', headTilt: 8 }, [1.4, sy, -1.4]),
        A('shopA', { expr: 'shock', look: 0.2, L: 'mouth', R: 'up' }, [-3.0, sy, -2.3]),
      ];
    }
    if (id === 'l1') return [A('david', { expr: 'beam', look: 0.4, L: 'wave', R: 'hold', walk: f * 0.12 }, [lerp(-6.5, -0.5, ease(u)), sy, -1.0]), A('shopB', { expr: 'shock', look: -0.5, L: 'mouth', R: 'hang' }, [-3.0, sy, -2.4])];
    const hal = (opts) => A('hal', { look: 0.4, ...opts }, [-2.05, sy, -2.65]);
    const kids = (laugh) => [A('teddy', { expr: laugh ? 'laugh' : 'grin', look: -0.4, L: 'point', R: laugh ? 'mouth' : 'hang', headTilt: laugh ? 6 * Math.sin(t * 8) : 0, squash: laugh ? 0.03 * Math.abs(Math.sin(t * 8)) : 0 }, [1.55, sy, -1.6]),
      A('june', { expr: laugh ? 'laugh' : 'grin', look: -0.5, L: 'hip', R: 'point', headTilt: laugh ? -6 * Math.sin(t * 7) : 0 }, [2.3, sy, -1.95])];
    const dave = (opts) => A('david', { look: 0.3, ...opts }, [0.2 + sway(f, 1), sy, -0.6]);
    if (id === 'l2') return [hal({ expr: exAt(u, [[0, 'smirk'], [0.45, 'laugh']]), L: 'hip', R: 'point', talk: flap(f, u > 0.45) }), dave({ expr: 'nervous', L: 'hold', propL: 'puddingstack', R: 'hang' }), ...kids(false)];
    if (id === 'l2b') return [hal({ expr: 'laugh', L: 'hip', R: 'point', talk: flap(f, true), headTilt: 5 * Math.sin(t * 6) })];
    if (id === 'l3') return [...kids(true), dave({ expr: 'nervous', L: 'hold', propL: 'puddingstack', R: 'hang', look: 0.6 })];
    // l4 / l4b trunk
    const slam = id === 'l4b' && u > 0.08;
    return [dave({ expr: slam ? 'shock' : 'grin', L: 'hold', propL: 'puddingstack', R: slam ? 'mouth' : 'thumb', look: 0.7 }), hal({ expr: slam ? 'laugh' : 'smirk', L: 'hip', R: 'point', talk: flap(f, slam) }), ...kids(slam)];
  }

  if (S.set === 'home') {
    if (id === 'g1') return [A('david', { expr: exAt(u, [[0, 'grin'], [0.55, 'shock']]), look: 0.3, L: 'up', R: 'up', propR: 'pudding', headTilt: u > 0.55 ? -8 : 3, squash: u > 0.55 && u < 0.7 ? 0.06 : 0 }, [-1.55, 0.62, -1.75])];
    if (id === 'g2') return [A('david', { expr: 'nervous', look: 0.5, L: 'hold', propL: 'puddingstack', R: 'hang', walk: f * 0.06 }, [lerp(0.2, 1.8, ease(u)), 0, -1.6])];
    if (id === 'g3' || id === 'g3b') return [A('david', { expr: id === 'g3' ? 'smugsmile' : 'beam', look: 0.4, L: 'hip', R: id === 'g3' ? blendArm('hang', 'point', u * 2) : 'up', headTilt: 4 * Math.sin(t * 4) }, [1.6, 0, -2.2])];
    // w1/w1b: sitting on a cup pile scratching his head
    return [A('david', { pose: 'sit', expr: id === 'w1' ? exAt(u, [[0, 'neutral'], [0.4, 'think']]) : exAt(u, [[0, 'think'], [0.45, 'nervous'], [0.8, 'shock']]), look: dart(f, 1, 0, 0.45), L: 'chin', R: 'holdUp', propR: 'barcode', headTilt: -8 + 3 * Math.sin(t * 3) }, [-1.7, 0.62, -1.55])];
  }

  if (S.set === 'hall') {
    const marge = (opts) => A('marge', { look: 0.3, ...opts }, [-0.6, 0, -2.6]);
    const rico = (opts) => A('rico', { look: -0.3, ...opts }, [0.6, 0, -2.6]);
    if (id === 's1') return [A('david', { expr: 'beam', look: 0.3, L: 'hold', propL: 'puddingstack', R: 'hold', walk: f * 0.07 }, [lerp(-4.2, -3.1, ease(u)), 0, lerp(-3.4, -2.3, ease(u))]),
      marge({ expr: 'shock', L: 'mouth', R: 'hang', look: -0.6 })];
    if (id === 's1b') return [A('david', { expr: 'beam', look: 0.4, L: 'hold', propL: 'puddingstack', R: 'thumb' }, [-2.4, 0, -1.6]),
      marge({ expr: 'beam', L: 'wave', R: 'up' }), rico({ expr: 'laugh', L: 'up', R: 'wave', headTilt: 5 * Math.sin(t * 6) })];
    if (id === 's2') return [marge({ expr: exAt(u, [[0, 'smile'], [0.5, 'grin']]), L: 'hold', propL: 'barcode', R: blendArm('holdUp', 'hold', Math.abs(Math.sin(t * 8))), propR: 'scissors' }),
      rico({ expr: 'grin', L: blendArm('holdUp', 'hold', Math.abs(Math.cos(t * 8))), propL: 'barcode', R: 'hang' })];
    if (id === 's2b') return [rico({ expr: exAt(u, [[0, 'beam'], [0.5, 'laugh']]), L: 'hold', propL: 'puddingstack', R: 'thumb', headTilt: 5 * Math.sin(t * 5) }),
      marge({ expr: exAt(u, [[0, 'smile'], [0.4, 'wink']]), L: 'holdUp', propL: 'pudding', R: 'thumb' }), A('david', { expr: 'smugsmile', look: 0.6, L: 'hip', R: 'thumb' }, [-2.0, 0, -1.4])];
    // analogy at the bottle-return machine (4.3, 0, -3.1)
    const feed = id === 'a1' ? 'holdUp' : id === 'a1b' ? blendArm('holdUp', 'point', Math.abs(Math.sin(t * 5))) : 'up';
    return [A('david', { expr: id === 'a1c' ? 'beam' : exAt(u, [[0, 'smile'], [0.5, 'think']]), look: 0.6, L: id === 'a1c' ? 'up' : 'hip', R: feed, propR: id === 'a1c' ? null : 'pudding', headTilt: id === 'a1c' ? 6 * Math.sin(t * 6) : 0 }, [3.35 + sway(f, 1), 0, -2.3]),
      rico({ expr: id === 'a1c' ? 'shock' : 'think', look: 0.7, L: id === 'a1c' ? 'up' : 'chin', R: 'hang' })];
  }

  if (S.set === 'office') {
    const shock = id === 'o2b' || id === 'o3';
    const norm = A('norm', { expr: id === 'o1' ? exAt(u, [[0, 'bored'], [0.5, 'think']]) : shock ? 'shock' : id === 'o2' ? 'think' : 'smile', look: id === 'o3' ? -0.6 : dart(f, 3, 0.1, 0.3),
      L: shock ? 'up' : 'holdUp', propL: shock ? null : 'tape', R: id === 'o1' || id === 'o2' ? blendArm('hold', 'point', Math.abs(Math.sin(t * 10))) : 'up', headTilt: shock ? 7 * Math.sin(t * 5) : 0 }, [0.1, 0, -2.7]);
    if (id === 'o4' || id === 'o4b') return [norm, A('david', { expr: id === 'o4b' && u > 0.15 ? 'beam' : 'smugsmile', look: -0.5, L: 'hip', R: id === 'o4b' ? 'thumb' : 'point' }, [1.6, 0, -1.7])];
    if (id === 'o3') return [norm, A('david', { expr: exAt(u, [[0, 'beam'], [0.6, 'laugh']]), look: -0.4, L: 'hip', R: 'up', headTilt: 5 * Math.sin(t * 5) }, [-1.95, 0, -1.7])];
    return [norm];
  }

  if (S.set === 'cabin') {
    const gloria = A('gloria', { expr: id === 'f2' ? exAt(u, [[0, 'smile'], [0.6, 'shock']]) : 'smile', look: -0.6, L: 'hold', propL: 'tray', R: id === 'f1' ? 'wave' : 'hang', walk: id === 'f1' ? f * 0.05 : null }, [id === 'f1' ? lerp(2.6, 1.25, ease(u)) : 1.15, 0, 0.1]);
    const david = A('david', { pose: 'sit', expr: id === 'f2' ? exAt(u, [[0, 'smile'], [0.4, 'smirk']]) : id === 'f2b' ? 'beam' : 'smugsmile', look: 0.5,
      L: id === 'f2b' ? 'chin' : 'hip', R: id === 'f2' ? blendArm('hang', 'wave', u * 1.8) : (id === 'f2b' ? 'thumb' : 'hang'), headTilt: id === 'f2b' ? 5 * Math.sin(t * 3) : 0 }, [0.0, 0.46, -0.9]);
    return [david, gloria];
  }
  return [];
};

// ---- per-frame 3D prop transforms & FX scalars (set-local): [x, y, z, rx, ry, rz, scale] ----
const HIDE = [0, -30, 0, 0, 0, 0, 0.0001];
export const propsAt = (f, sid = shotAt(f).id) => {
  const S = BY_ID[sid] || shotAt(f), u = clamp((f - S.a) / Math.max(1, S.b - S.a)), t = f / 30, id = S.id;
  if (S.set === 'market') {
    const order = ['h1', 'h2', 'h3', 'y1', 'y2', 'y2b', 'y3', 'y3b', 'y4', 'm1', 'm2'];
    const k = order.indexOf(id);
    // shelf stock: full until m2 empties it; cart fill grows through the hook, refills on m2
    const fill = id === 'h1' ? 0.35 + 0.35 * ease(u) : id === 'h2' || id === 'h3' ? 0.75 : id === 'm2' ? 0.25 + 0.75 * ease(u) : k >= 0 ? 0.25 : 1.0;
    return {
      cart: id.startsWith('c') ? [3.55, 0, -0.3, 0, 0.4, 0, 1] : [lerp(-0.5, -0.3, u) + (id === 'm2' ? lerp(-1.2, 0.2, ease(u)) : 0), 0, -1.2, 0, -0.25, 0, 1],
      cart_fill: fill,
      fly_cups: id === 'h1' ? 1 : id === 'm2' ? 1 : id === 'h2' ? 0.4 : 0,
      shelf_stock: id === 'm2' ? 1 - ease(u * 1.15) : k > 10 || k < 0 ? 0.08 : 1,
      label_card: id === 'y3' ? [-0.62, 1.45 + 0.02 * Math.sin(t * 3), -1.42, 0.05, 0.1 * Math.sin(t * 1.5), 0, 0.75 + 0.2 * ease(u)] : id === 'y3b' ? [-0.8, 1.55, -1.45, 0, 0.1, 0, 0.75 * (1 - ease(u))] : HIDE,
      planes: id === 'y3b' ? ease(u * 1.3) : 0,
      price_glow: id === 'y4' ? 0.6 + 0.6 * ease(u) + 0.15 * Math.sin(t * 9) : 0,
      label_glow: id === 'y3' ? 0.9 + 0.2 * Math.sin(t * 8) : 0,
      tv_mode: id === 'c2' && u > 0.4 ? 1 : id === 'c2b' ? 2 : 0,
      hero_cup: id === 'h2' ? [lerp(-0.2, -0.35, u), 1.45 - 0.55 * ease(u), lerp(-1.0, -1.2, u), t * 3, t * 2, 0, 1.6] : id === 'h3' && u > 0.55 ? [lerp(-0.95, -0.4, (u - 0.55) / 0.45), 1.35 + 0.35 * Math.sin(((u - 0.55) / 0.45) * Math.PI), lerp(-1.4, -1.2, (u - 0.55) / 0.45), t * 6, t * 4, 0, 1.4] : HIDE,
    };
  }
  if (S.set === 'lot' || S.set === 'lot_dusk') {
    return {
      car_x: id === 'l1' ? lerp(-9, 3.0, ease(u)) : 3.0,
      car_sag: id === 'l4' ? 0.25 * ease(u) : id === 'l4b' ? (u < 0.1 ? 0.25 + 7.5 * u : 1.0) : 0.15,
      sparks: id === 'l4b' && u > 0.08 ? 1 : 0,
      jet_u: id === 'f3' ? u : -1,
      cup_drop: id === 'f3' ? clamp((u - 0.35) / 0.25) : 0,
      sign_glow: id === 'l2b' ? 0.8 + 0.3 * Math.sin(t * 8) : 0,
    };
  }
  if (S.set === 'home') {
    const grow = id === 'g1' ? ease(u * 1.6) : 1;
    return {
      towers: grow,
      bonk: id === 'g1' && u > 0.6 ? 1 - (u - 0.6) / 0.4 : 0,
      tally: id === 'g3' ? Math.min(3, Math.floor(u * 4)) : id === 'g3b' || id.startsWith('w') ? 3 : -1,
      qmark: id === 'w1b' ? [-1.2, 2.35 + 0.05 * Math.sin(t * 4), -1.6, 0, 0.4 * Math.sin(t * 2.5), 0.1 * Math.sin(t * 3), 0.2 + 0.8 * ease(u * 3)] : HIDE,
      home_glow: id === 'g3' || id === 'g3b' ? 0.8 + 0.2 * Math.sin(t * 6) : 0,
    };
  }
  if (S.set === 'hall') {
    return {
      doors: id === 's1' ? ease(u * 2.5) : 1,
      labels_fly: id === 's2' || id === 's2b' ? 1 : 0,
      bottle: id === 'a1' ? [lerp(3.3, 4.05, ease(u)), 1.25, -2.85, 0, 0, -1.4 * ease(u), 1] : id === 'a1b' ? [4.05 + 0.03 * Math.sin(t * 9), 1.25, -2.9, 0.15 * Math.sin(t * 8), 0, -1.4, 1.2] : HIDE,
      coins: id === 'a1' ? ease(u) : 0,
      planes2: id === 'a1c' ? ease(u * 1.2) : 0,
      machine_glow: id.startsWith('a') ? 0.8 + 0.3 * Math.sin(t * 7) : 0.2,
    };
  }
  if (S.set === 'office') {
    const stage = id === 'o2' ? Math.min(3, Math.floor(u * 4)) : id === 'o1' ? 0 : 4;
    return {
      count_stage: stage,
      count_glow: id === 'o2b' ? 1.2 + 0.3 * Math.sin(t * 8) : 0.3,
      orbit: id === 'o3' ? ease(u) * 2 : 0,
      taxform: id === 'o4' ? [lerp(2.8, 0.85, ease(u * 1.4)), lerp(2.6, 1.45, ease(u * 1.4)), -1.7, 0.08, lerp(1.4, 0.15, ease(u * 1.4)), 0.05 * Math.sin(t * 4), 1] : id === 'o4b' ? [0.85, 1.45, -1.7, 0.08, 0.15, 0.03, 1] : HIDE,
      stamp: id === 'o4b' ? clamp(u / 0.18) : 0,
      tape_len: id === 'o1' || id === 'o2' || id === 'o2b' ? clamp((f - 1565) / 130) : 0.4,
    };
  }
  if (S.set === 'cabin') {
    return {
      receipt: id === 'f1' ? ease(u * 1.2) : id === 'f2' ? 1 - ease(u * 2) : 0,
      tray_cup: id === 'f2' && u > 0.5 ? 1 : 0,
    };
  }
  return {};
};
