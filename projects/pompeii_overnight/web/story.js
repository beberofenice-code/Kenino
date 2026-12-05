// Word-by-word continuous-flight storyboard for "The City That Disappeared Overnight — What happened to Pompeii"
// True story: Pompeii, 79 AD. Vesuvius was a vine-covered mountain nobody recognised as a volcano; daily tremors were
// shrugged off; the noon eruption rained pumice/ash (~15 cm/hour); many sheltered indoors; at dawn a pyroclastic surge
// raced down the slope. Excavation began in 1748; 81 carbonised loaves were found in the oven of the bakery of Modestus.
//
// Exports full Blender XF contract: TOTAL, SHOTS, XF, shotAt, camAt(f, sid), dofAt(f, sid), actorsAt(f, T, sid), propsAt(f, sid).
// 26 shots across 42.33 s (1,270 frames @ 30 FPS CFR) -> avg 1.63 s/shot, 0 hard cuts (XF=8 moving dissolves).
// All motion quantised <= 0.02 (q2). Interior camera keys clamped inside walls (clampCam).

export const FPS = 30;
export const TOTAL = 1270; // 42.33 s (cuts ~0.35 s after the final word "oven." which ends @ 41.98 s)
export const XF = 8;

export const SX = {
  street:      0,     // sunny Via dell'Abbondanza (morning_crisp)
  street_ash:  100,   // same street during the eruption (dark ash sky, falling pumice)
  street_dawn: 200,   // same street at dawn, pyroclastic surge (red dawn)
  bakery:      300,   // Modestus' bakery interior (moody_interior)
  vineyard:    400,   // vineyards on the slopes of Vesuvius (morning_crisp)
  dig:         500,   // 1748 excavation (golden_hour)
};

// Shots locked to word onsets in work/words.json (frames @30fps)
export const SHOTS = [
  // ---- HOOK (0.00-8.50 s) ----
  { id: 'h1_street',  a: 0,    b: 55,   set: 'street' },      // "In 79 AD," (frame 0: whip down from POMPEII sign into bustling street)
  { id: 'h2_crowd',   a: 56,   b: 129,  set: 'street' },      // "a Roman city of 11,000 people" (lateral sweep + POP. 11,000 sign)
  { id: 'h3_vanish',  a: 130,  b: 181,  set: 'street_ash' },  // "vanished overnight," (street swallowed by ash)
  { id: 'h4_bread',   a: 182,  b: 255,  set: 'bakery' },      // "with bread still baking in the oven." (oven macro pull-back)
  // ---- SETUP (8.53-15.47 s) ----
  { id: 'a1_yousee',  a: 256,  b: 300,  set: 'street' },      // "You see, Pompeii sat"
  { id: 'a2_vesuv',   a: 301,  b: 334,  set: 'street' },      // "under Vesuvius," (tilt up to the green mountain)
  { id: 'a3_green',   a: 335,  b: 374,  set: 'vineyard' },    // "a green mountain covered"
  { id: 'a4_vines',   a: 375,  b: 408,  set: 'vineyard' },    // "in vineyards."
  { id: 'a5_nobody',  a: 409,  b: 464,  set: 'vineyard' },    // "Nobody knew it was a volcano,"
  // ---- TREMORS (15.50-19.90 s) ----
  { id: 'b1_shook',   a: 465,  b: 503,  set: 'street' },      // "when the ground shook,"
  { id: 'b2_shrug',   a: 504,  b: 542,  set: 'street' },      // "locals just shrugged."
  { id: 'b3_wine',    a: 543,  b: 597,  set: 'street' },      // "Again? Pass the wine."
  // ---- ERUPTION (19.93-28.63 s) ----
  { id: 'c1_lunch',   a: 598,  b: 654,  set: 'street' },      // "Then at lunchtime, the mountain's top"
  { id: 'c2_boom',    a: 655,  b: 696,  set: 'street_ash' },  // "exploded."
  { id: 'c3_ash',     a: 697,  b: 750,  set: 'street_ash' },  // "Ash fell like grey snow,"
  { id: 'c4_inch',    a: 751,  b: 807,  set: 'street_ash' },  // "six inches an hour."
  { id: 'd1_wait',    a: 808,  b: 859,  set: 'street_ash' },  // "Wait... why didn't everyone run?"
  // ---- SHELTER (28.67-31.63 s) ----
  { id: 'd2_hid',     a: 860,  b: 913,  set: 'bakery' },      // "Many hid indoors,"
  { id: 'd3_waitout', a: 914,  b: 949,  set: 'bakery' },      // "waiting it out."
  // ---- SURGE (31.67-36.70 s) ----
  { id: 'e1_dawn',    a: 950,  b: 1008, set: 'street_dawn' }, // "Then at dawn, a scorching cloud"
  { id: 'e2_race',    a: 1009, b: 1042, set: 'street_dawn' }, // "raced down the slope"
  { id: 'e3_car',     a: 1043, b: 1101, set: 'street_dawn' }, // "faster than a car."
  // ---- 1748 DISCOVERY (36.73-42.33 s, golden_hour) ----
  { id: 'f1_cent',    a: 1102, b: 1147, set: 'dig' },         // "17 centuries later,"
  { id: 'f2_broke',   a: 1148, b: 1191, set: 'dig' },         // "diggers broke in"
  { id: 'f3_found',   a: 1192, b: 1229, set: 'dig' },         // "and found 81 loaves,"
  { id: 'f4_oven',    a: 1230, b: 1269, set: 'dig' },         // "still in the oven."
];

const BY_ID = Object.fromEntries(SHOTS.map((s) => [s.id, s]));
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

// ---- math & easing helpers (quantisation <= 0.02) ----
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (A, B, t) => [lerp(A[0], B[0], t), lerp(A[1], B[1], t), lerp(A[2], B[2], t)];
const q2 = (x) => Math.round(x * 50) / 50;
const qTilt = (x) => Math.round(x);
const easeOut = (x) => 1 - Math.pow(1 - clamp(x), 3);

// Two-speed Ricks easing: fast whip-in (first 34 %) -> gliding drift (never parks)
const ricksEase = (u) => {
  const x = clamp(u, 0, 1);
  if (x < 0.34) { const k = x / 0.34; return 0.64 * (1 - Math.pow(1 - k, 3)); }
  const k = (x - 0.34) / 0.66;
  return 0.64 + 0.36 * (k + 0.08 * Math.sin(k * Math.PI));
};
const blendArm = (a, b, t) => { const ct = q2(clamp(t, 0, 1)); if (ct <= 0.01) return a; if (ct >= 0.99) return b; return { a, b, t: ct }; };
const blink = (f, seed) => { const p = (f + seed * 37) % 108; return p >= 103 && p <= 106; };
const flap = (f, active) => (active ? ((Math.floor(f / 3) % 2 === 0) ? 0.8 : 0.2) : 0);
const lookDart = (f, seed, base = 0, amp = 0.38) => q2(clamp(base + amp * Math.sin(Math.floor((f + seed * 11) / 14) * 2.3 + seed), -0.9, 0.9));
const walkPh = (f, speed = 0.045, seed = 0) => q2(((f * speed) + seed) % 1);

// Handheld micro-drift + impact shakes (tremor shots get a big rumble)
const shake = (f, pos, look, impactF = [], amp = 0.018) => {
  const t = f / 30;
  let dx = Math.sin(t * 4.3) * amp + Math.cos(t * 7.1) * amp * 0.35;
  let dy = Math.cos(t * 3.9) * amp * 0.8 + Math.sin(t * 6.5) * amp * 0.3;
  for (const fi of impactF) {
    const dt = f - fi;
    if (dt >= 0 && dt < 14) { const dec = Math.pow(1 - dt / 14, 2); dx += Math.sin(dt * 2.9) * 0.12 * dec; dy += Math.cos(dt * 3.7) * 0.10 * dec; }
  }
  return { pos: [pos[0] + dx, pos[1] + dy, pos[2]], look: [look[0] + dx * 0.35, look[1] + dy * 0.35, look[2]] };
};

const BOUNDS = { bakery: { x: [-3.7, 3.7], y: [0.35, 3.25], z: [-3.0, 3.3] } };
const clampCam = (setName, x0, p) => {
  const b = BOUNDS[setName];
  if (!b) return p;
  return [x0 + clamp(p[0] - x0, b.x[0], b.x[1]), clamp(p[1], b.y[0], b.y[1]), clamp(p[2], b.z[0], b.z[1])];
};

// Cast outfits (matching pompeii_overnight_cast.js)
const O = {
  modestus:   { outfit: 'baker_tunic',    hat: 'bakercap', top: '#efe2c4', apron: '#b9773d', hatCol: '#f7f1e2', moustache: '#3a2a20' },
  felix:      { outfit: 'roman_tunic',    hairStyle: 'curly', hair: '#2a1d17', top: '#b8332e', clavi: '#f0c24b' },
  julia:      { outfit: 'stola',          hairStyle: 'bun', hair: '#5a3322', top: '#1f8f8a', palla: '#e9a23b' },
  gaius:      { outfit: 'toga_praetexta', hairStyle: 'bald', hair: '#e7e3da', beard: '#cfcac0', border: '#6e2c8f' },
  rufus:      { outfit: 'farm_tunic',     hat: 'petasus', top: '#8a6a3e', hatCol: '#d8b25c' },
  lucius:     { kid: true, outfit: 'kid_tunic', hairStyle: 'spiky', hair: '#3a2416', top: '#f2b33a' },
  alcubierre: { outfit: 'engineer_coat',  hat: 'bicorne', top: '#2b4e8c', vest: '#c9a24a', hatCol: '#1d2233', moustache: '#2d1d17' },
  tommaso:    { outfit: 'work_shirt',     hat: 'knitcap', top: '#ece4d0', vest: '#6e4a2c', pants: '#4d5a6e', hatCol: '#c63b2f' },
};

// Card helper: 600x1000 canvas, soles at (300, 975). s = 0.86 -> adult face centre ~1.54 m above the feet.
const makeActor = (T, who, opts, pos, s = 0.86) => {
  const o = {
    expr: opts.expr || 'neutral',
    look: opts.look != null ? q2(opts.look) : 0,
    L: opts.L || 'hang', R: opts.R || 'hang',
    propL: opts.propL || null, propR: opts.propR || null,
    headTilt: opts.headTilt ? qTilt(opts.headTilt) : 0,
    blink: opts.blink ? 1 : 0,
    talk: opts.talk ? q2(opts.talk) : 0,
    walk: opts.walk != null ? q2(opts.walk % 1) : null,
    squash: opts.squash ? q2(opts.squash) : 0,
  };
  return {
    key: JSON.stringify([who, o]),
    draw: ({ g }) => { g.save(); g.translate(300, 975); g.scale(1.12, 1.12); T.rick(g, O[who], o); g.restore(); },
    x: pos[0], y: pos[1], z: pos[2], s,
  };
};

// ---- CAMERA TABLE (set-local) [posA, posB, lookA, lookB, fovA, fovB, rollA, rollB, fstop] ----
// Street layout: raised sidewalk top y=0.30 (z -4.2..-2.4), road y=0 (z -2.4..2.0), facades at z=-4.2,
// thermopolium counter x=-2.6, bakery doorway x=+2.8, POMPEII inscription x=-0.4 y=3.5, Vesuvius at (6, 0, -70).
const CAM = {
  h1_street:  [[-1.05, 2.65, -0.55], [ 0.45, 2.05,  1.55], [-0.45, 2.35, -3.70], [-0.25, 1.80, -3.00], 52, 50, -3.0,  1.6, 4.2],
  h2_crowd:   [[-3.30, 2.00,  1.30], [ 2.60, 2.15,  1.85], [-2.40, 1.80, -3.00], [ 1.80, 1.85, -3.00], 52, 54,  1.8, -1.8, 5.0],
  h3_vanish:  [[ 0.85, 1.90,  2.40], [-0.45, 2.45,  4.20], [ 0.00, 1.75, -2.90], [ 0.00, 2.20, -3.50], 50, 58, -2.2,  2.4, 4.6],
  h4_bread:   [[ 0.20, 1.22, -0.95], [ 1.25, 1.78,  1.45], [ 0.00, 1.08, -2.35], [-0.12, 1.38, -1.85], 40, 52,  2.0, -1.6, 2.8],
  a1_yousee:  [[-1.45, 1.92,  0.55], [ 0.15, 1.82,  0.90], [ 0.40, 1.85, -3.00], [ 0.70, 1.95, -3.00], 46, 44, -1.8,  2.0, 3.6],
  a2_vesuv:   [[ 0.55, 1.62,  0.85], [ 1.20, 1.25,  2.30], [ 0.80, 1.95, -3.00], [ 2.80, 11.5, -56.0], 48, 56,  2.0, -1.4, 6.0],
  a3_green:   [[-3.00, 2.60,  2.50], [ 1.50, 2.25,  2.00], [-1.00, 1.70, -4.00], [ 0.50, 2.60, -9.00], 56, 54, -2.2,  1.8, 6.0],
  a4_vines:   [[ 1.55, 1.65,  0.45], [ 0.85, 1.58, -0.05], [ 0.25, 1.48, -2.20], [ 0.25, 1.50, -2.20], 46, 42,  2.0, -2.2, 3.2],
  a5_nobody:  [[-1.15, 1.68,  1.15], [ 0.75, 1.85,  1.65], [ 0.10, 1.50, -2.40], [ 0.35, 1.65, -2.80], 50, 52, -2.0,  2.2, 4.0],
  b1_shook:   [[-1.10, 1.78, -0.55], [-1.95, 1.88, -0.95], [-2.50, 1.62, -3.45], [-2.45, 1.66, -3.40], 46, 42,  2.4, -2.6, 3.4],
  b2_shrug:   [[-0.35, 1.86,  1.10], [-1.95, 1.84,  1.25], [-1.55, 1.72, -3.10], [-1.85, 1.72, -3.20], 50, 52, -2.0,  2.0, 4.0],
  b3_wine:    [[-1.15, 1.78, -0.70], [-1.55, 1.72, -1.05], [-1.95, 1.62, -3.20], [-2.05, 1.58, -3.30], 48, 46,  1.8, -2.4, 3.2],
  c1_lunch:   [[-1.00, 1.72,  0.60], [ 0.40, 1.40,  2.60], [-1.80, 1.72, -3.00], [ 2.80, 10.5, -56.0], 48, 52, -1.8,  1.6, 6.0],
  c2_boom:    [[ 0.05, 1.50,  2.40], [-0.60, 1.30,  3.45], [ 1.60, 4.20, -25.0], [ 2.80, 6.80, -40.0], 58, 60,  2.6, -2.8, 6.0],
  c3_ash:     [[ 1.25, 1.55,  0.65], [ 0.20, 1.70,  0.95], [ 0.30, 1.38, -1.75], [ 0.15, 1.48, -1.90], 48, 46, -2.4,  2.2, 3.2],
  c4_inch:    [[ 2.35, 1.28,  0.80], [ 1.55, 1.70,  1.15], [ 1.15, 0.85, -1.45], [ 0.95, 1.30, -1.80], 48, 48,  2.2, -2.0, 3.4],
  d1_wait:    [[ 1.60, 1.82,  1.20], [-1.00, 1.70,  0.80], [ 0.00, 1.65, -1.95], [ 0.00, 1.75, -1.95], 50, 46, -2.2,  2.6, 3.6],
  d2_hid:     [[ 2.40, 1.90,  1.60], [-0.80, 1.80,  1.80], [ 0.00, 1.40, -1.60], [-0.10, 1.40, -1.60], 54, 52,  2.2, -2.0, 4.0],
  d3_waitout: [[ 2.15, 1.64,  0.30], [ 1.65, 1.60,  0.00], [ 0.85, 1.48, -1.75], [ 0.85, 1.50, -1.75], 48, 44, -1.8,  2.2, 3.0],
  e1_dawn:    [[-1.00, 1.60,  1.80], [ 0.60, 1.30,  3.20], [ 2.40, 1.90, -3.40], [ 2.80, 8.50, -56.0], 50, 56,  1.8, -2.0, 6.0],
  e2_race:    [[ 0.00, 1.60,  1.00], [ 0.10, 1.40,  4.50], [ 1.00, 4.00, -20.0], [ 0.50, 2.60, -8.00], 56, 60, -3.0,  3.0, 5.0],
  e3_car:     [[-4.90, 1.65,  5.60], [ 4.80, 1.70,  5.60], [-4.80, 1.35,  0.10], [ 4.90, 1.40,  0.10], 56, 56,  2.2, -2.2, 5.4],
  f1_cent:    [[-0.40, 3.20,  1.60], [ 0.60, 1.90,  2.20], [-1.20, 3.00, -4.00], [-0.40, 1.60, -2.40], 48, 52, -2.0,  1.8, 4.4],
  f2_broke:   [[ 0.25, 1.68,  2.05], [-0.65, 1.62,  1.65], [-1.10, 1.45, -2.20], [-1.20, 1.42, -2.25], 54, 50,  2.4, -2.4, 3.6],
  f3_found:   [[ 1.60, 1.62,  1.15], [-0.15, 1.66,  1.25], [ 0.72, 1.46, -2.35], [ 0.65, 1.48, -2.40], 56, 52, -2.2,  2.2, 3.8],
  f4_oven:    [[ 0.55, 1.58,  0.85], [ 0.20, 2.15,  2.85], [ 0.65, 1.45, -2.50], [ 0.10, 1.60, -2.40], 52, 56,  2.2, -2.0, 4.6],
};

// Impact frames (camera kicks synced to SFX)
const IMPACTS = [130, 465, 478, 492, 655, 668, 1009, 1156, 1166, 1192];
const TREMOR = (f) => (f >= 465 && f <= 520) ? 0.055 : 0;

export function camAt(f, sid) {
  const S = sid ? BY_ID[sid] : shotAt(f);
  const u = clamp((f - S.a) / Math.max(1, S.b - S.a), 0, 1);
  const e = ricksEase(u);
  const c = CAM[S.id];
  const x0 = SX[S.set];
  const posRaw = lerp3(c[0], c[1], e);
  const lookRaw = lerp3(c[2], c[3], e);
  const arc = Math.sin(u * Math.PI);
  posRaw[0] += arc * (S.id.charCodeAt(1) % 2 === 0 ? 0.16 : -0.16);
  posRaw[1] += arc * 0.07;
  const posW = [x0 + posRaw[0], posRaw[1], posRaw[2]];
  const lookW = [x0 + lookRaw[0], lookRaw[1], lookRaw[2]];
  const amp = 0.018 + TREMOR(f) + (S.set === 'street_dawn' ? 0.012 : 0);
  const sh = shake(f, posW, lookW, IMPACTS, amp);
  return {
    pos: clampCam(S.set, x0, sh.pos),
    look: sh.look,
    fov: lerp(c[4], c[5], e),
    roll: lerp(c[6], c[7], e) + Math.sin(f / 30 * 1.9 + S.a) * 0.55,
  };
}

export function dofAt(f, sid) {
  const S = sid ? BY_ID[sid] : shotAt(f);
  const C = camAt(f, S.id);
  let dist = Math.hypot(C.pos[0] - C.look[0], C.pos[1] - C.look[1], C.pos[2] - C.look[2]);
  // Long looks at the volcano keep the foreground street readable: focus no further than 9 m
  if (S.id === 'a2_vesuv' || S.id === 'c1_lunch' || S.id === 'c2_boom' || S.id === 'e1_dawn' || S.id === 'e2_race') dist = Math.min(dist, 9.0);
  return { focus: Math.max(0.75, dist), fstop: CAM[S.id][8], cinf: 0, enabled: true };
}

// ---- PER-FRAME 3D PROP TRANSFORMS & FX PARAMETERS ----
// Transform props: [x, y, z, rx, ry, rz, scale]; numeric props drive animate_sets() in d_sets.py.
const HIDE = [0, -30, 0, 0, 0, 0, 0];
export function propsAt(f, sid) {
  const S = sid ? BY_ID[sid] : shotAt(f);
  const u = clamp((f - S.a) / Math.max(1, S.b - S.a), 0, 1);
  const t = f / 30;

  if (S.set === 'street') {
    const quake = (S.id === 'b1_shook') ? 1 : (S.id === 'b2_shrug' ? 0.35 * (1 - u) : 0);
    const jar = (k) => [quake * 0.10 * Math.sin(t * 31 + k * 1.7), 0, quake * 0.10 * Math.cos(t * 27 + k)];
    const popS = S.id === 'h2_crowd' ? lerp(0.02, 1.0, easeOut((f - 86) / 10)) * (f >= 86 ? 1 : 0) : 0;
    const pour = S.id === 'b3_wine' && f >= 563 ? clamp((f - 563) / 6, 0, 1) : 0;
    return {
      pop_sign: popS > 0.02 ? [0.15, 3.05 + Math.sin(t * 3) * 0.03, -4.05, 0, 0, Math.sin(t * 2.2) * 0.02, popS] : HIDE,
      jar_a: [-3.10, 1.10, -3.35, ...jar(0), 1],
      jar_b: [-2.62, 1.10, -3.30, ...jar(1), 1],
      jar_c: [-2.16, 1.10, -3.35, ...jar(2), 1],
      wine_stream: pour > 0.02 ? [-2.22, 1.34, -3.05, 0, 0, 0.12, pour] : HIDE,
      quake,
      birds: 1,
      steam: 0.25,
    };
  }

  if (S.set === 'street_ash') {
    let plume = 1.0;
    if (S.id === 'c2_boom') plume = lerp(0.08, 1.0, easeOut((f - 655) / 22));
    const ashLayer = S.id === 'c4_inch' ? lerp(0.02, 0.17, clamp((f - 751) / 50, 0, 1)) : (S.id === 'd1_wait' ? 0.17 : (S.id === 'h3_vanish' ? lerp(0.05, 0.28, u) : 0.06));
    const qs = S.id === 'd1_wait' ? lerp(0.05, 1.0, easeOut((f - 812) / 14)) * (1 + 0.05 * Math.sin(t * 7)) : 0;
    return {
      plume: [2.8, 16.5, -56.0, 0, t * 0.05, 0, plume * 1.0],
      ash_layer: [0, ashLayer, -0.8, 0, 0, 0, 1],
      ash_post: S.id === 'c4_inch' || S.id === 'd1_wait' ? [1.65, 0, -1.40, 0, -0.35, 0, 1] : HIDE,
      qmark: qs > 0.02 ? [0.0, 2.38 + Math.sin(t * 4.2) * 0.06, -2.15, 0, Math.sin(t * 2.8) * 0.55, Math.cos(t * 2.1) * 0.05, qs * 0.56] : HIDE,
      ash_fx: S.id === 'h3_vanish' ? 1.6 : (S.id === 'c2_boom' ? clamp((f - 662) / 25, 0, 1) * 0.8 : 1.15),
      flash: S.id === 'c2_boom' ? clamp(1 - Math.abs(f - 658) / 9, 0, 1) : 0,
      lightning: (f % 47 < 3) ? 1 : 0,
    };
  }

  if (S.set === 'street_dawn') {
    const e = ricksEase(u);
    let pc = [0, 6, -45, 0, 0, 0, 1];
    if (S.id === 'e1_dawn') pc = [2.2, lerp(13, 8.5, u), lerp(-50, -36, u), 0, t * 0.08, 0, 1.35];
    if (S.id === 'e2_race') pc = [1.0, lerp(7.5, 3.2, u), lerp(-30, -9, easeOut(u)), 0, t * 0.12, 0, lerp(1.15, 1.0, u)];
    // Car & overtaking pyroclastic cloud move with ricksEase(u); cloud surges just behind car tail!
    const carX = S.id === 'e3_car' ? lerp(-4.5, 5.2, e) : -30;
    if (S.id === 'e3_car') pc = [carX - lerp(5.2, 3.4, u), 2.15, -0.75, 0, t * 0.15, 0, 0.48];
    return {
      pcloud: pc,
      car: S.id === 'e3_car' ? [carX, 0, 0.25, 0, Math.PI / 2, 0, 1] : HIDE,
      wspin: S.id === 'e3_car' ? -t * 26 : 0,
      ash_layer: [0, 0.22, -0.8, 0, 0, 0, 1],
      plume: [2.8, 15.5, -56.0, 0, t * 0.04, 0, 0.85],
      ash_fx: 0.8,
      surge_glow: S.id === 'e3_car' ? 1.6 : (S.id === 'e2_race' ? 1.3 + 0.4 * u : 1.0),
    };
  }

  if (S.set === 'bakery') {
    let peel = HIDE;
    if (S.id === 'h4_bread') peel = [0.05 + Math.sin(t * 2) * 0.02, 1.02, lerp(-2.55, -1.45, easeOut(u * 1.2)), 0, 0, 0, 1];
    return {
      peel,
      fire: 1.0 + 0.25 * Math.sin(t * 9.3) + 0.15 * Math.sin(t * 17.1),
      door_ash: (S.id === 'd2_hid' || S.id === 'd3_waitout') ? 1.0 : 0.0,
      dim: (S.id === 'd2_hid' || S.id === 'd3_waitout') ? 1 : 0,
    };
  }

  if (S.set === 'vineyard') {
    return {
      steam: S.id === 'a5_nobody' ? 1.0 : 0.4,
      grape_bob: 1,
    };
  }

  if (S.set === 'dig') {
    const brk = S.id === 'f2_broke' ? clamp((f - 1158) / 26, 0, 1) : (S.id === 'f1_cent' ? 0 : 1);
    const n81 = S.id === 'f3_found' ? lerp(0.05, 1.0, easeOut((f - 1196) / 12)) * (1 + 0.04 * Math.sin(t * 6)) : (S.id === 'f4_oven' ? 1.0 : 0);
    return {
      wall_break: brk,
      num81: n81 > 0.02 ? [0.80, 2.22 + Math.sin(t * 3.4) * 0.04, -2.18, 0, Math.sin(t * 1.6) * 0.18, 0, n81 * 0.92] : HIDE,
      loaf_glow: S.id === 'f3_found' || S.id === 'f4_oven' ? 1.6 + 0.3 * Math.sin(t * 5) : 0.0,
      dust: S.id === 'f2_broke' ? clamp((f - 1158) / 30, 0, 1) : (S.id === 'f3_found' || S.id === 'f4_oven' ? 0.65 : 0.15),
    };
  }
  return {};
}

// ---- PER-FRAME ACTORS (A story action + B face + C body + D reactors) ----
export function actorsAt(f, T, sid) {
  const S = sid ? BY_ID[sid] : shotAt(f);
  const u = clamp((f - S.a) / Math.max(1, S.b - S.a), 0, 1);
  const t = f / 30;
  const x0 = SX[S.set];
  const sw = (seed, a = 0.025) => Math.sin(t * 2.4 + seed * 1.7) * a;
  const SW = 0.30; // sidewalk height

  // ================= SUNNY STREET =================
  if (S.set === 'street') {
    if (S.id === 'h1_street' || S.id === 'h2_crowd') {
      const run = lerp(-2.6, 1.8, ((f % 110) / 110));
      return [
        makeActor(T, 'felix', { expr: S.id === 'h1_street' ? 'grin' : 'beam', look: 0.4, L: 'hold', propL: 'winecup', R: blendArm('holdUp', 'wave', 0.5 + 0.5 * Math.sin(t * 3.4)), propR: 'winejug', headTilt: 4 * Math.sin(t * 2.6), blink: blink(f, 1) }, [x0 - 2.62, SW, -3.80]),
        makeActor(T, 'julia', { expr: 'smile', look: lookDart(f, 2, 0.1, 0.4), L: 'hold', propL: 'basket', R: 'wave', walk: walkPh(f, 0.04, 0.3), headTilt: -3 * Math.sin(t * 3) }, [x0 - 1.2 + q2(u * 0.6), SW, -3.05]),
        makeActor(T, 'gaius', { expr: S.id === 'h2_crowd' ? 'smugsmile' : 'smile', look: -0.3, L: 'cross', R: blendArm('hip', 'point', 0.5 + 0.5 * Math.sin(t * 2.1)), headTilt: 3 * Math.sin(t * 2.2), blink: blink(f, 3) }, [x0 + 0.75 + sw(3), SW, -3.15]),
        makeActor(T, 'modestus', { expr: 'grin', look: -0.5, L: 'hold', propL: 'loaf', R: 'wave', headTilt: -4 * Math.sin(t * 2.8), blink: blink(f, 4) }, [x0 + 2.75 + sw(4), SW, -3.55]),
        makeActor(T, 'lucius', { expr: 'laugh', look: 0.6, L: 'up', R: 'wave', walk: walkPh(f, 0.09), headTilt: 6 * Math.sin(t * 6) }, [x0 + q2(run), 0, -1.35], 0.86),
        makeActor(T, 'rufus', { expr: 'neutral', look: -0.6, L: 'hold', propL: 'grapes', R: 'hang', walk: walkPh(f, 0.035, 0.6) }, [x0 + 4.2 - q2(u * 0.5), 0, -1.9]),
      ];
    }
    if (S.id === 'a1_yousee' || S.id === 'a2_vesuv') {
      return [
        makeActor(T, 'gaius', { expr: S.id === 'a1_yousee' ? 'smugsmile' : 'grin', look: 0.5, L: 'hip', R: blendArm('point', 'up', S.id === 'a2_vesuv' ? 1 : 0.3 + 0.3 * Math.sin(t * 2)), talk: flap(f, S.id === 'a1_yousee' && u < 0.6), headTilt: -6, blink: blink(f, 3) }, [x0 + 0.62, SW, -3.05]),
        makeActor(T, 'lucius', { expr: 'shock', look: 0.6, L: 'up', R: 'mouth', headTilt: -8 + 3 * Math.sin(t * 4) }, [x0 + 1.35, SW, -2.85], 0.86),
        makeActor(T, 'julia', { expr: 'smile', look: 0.4, L: 'hold', propL: 'basket', R: 'chin', blink: blink(f, 2) }, [x0 - 0.35 + sw(2), SW, -3.25]),
      ];
    }
    // Tremor scenes at the thermopolium counter
    const shaking = S.id === 'b1_shook';
    const sh = shaking ? 0.04 * Math.sin(t * 40) : 0;
    const shrug = S.id === 'b2_shrug';
    const wine = S.id === 'b3_wine';
    const lunch = S.id === 'c1_lunch';
    return [
      makeActor(T, 'felix', {
        expr: shaking ? (u < 0.4 ? 'shock' : 'bored') : (shrug ? 'bored' : (wine ? 'grin' : 'smile')),
        look: wine ? 0.6 : lookDart(f, 1, 0.3, 0.3),
        L: shrug ? blendArm('hang', 'up', 0.45 + 0.1 * Math.sin(t * 6)) : 'hold', propL: shrug ? null : 'winecup',
        R: wine ? 'holdUp' : (shrug ? blendArm('hang', 'up', 0.45 + 0.1 * Math.sin(t * 6)) : 'hold'), propR: shrug ? null : 'winejug',
        headTilt: shrug ? 8 * Math.sin(t * 3) : 3 * Math.sin(t * 2.4), blink: blink(f, 1),
      }, [x0 - 2.48 + sh, SW, -3.72]),
      makeActor(T, 'gaius', {
        expr: shaking ? 'nervous' : (shrug ? 'bored' : (wine ? (f < 563 ? 'bored' : 'smugsmile') : 'smile')),
        look: -0.55,
        L: shrug ? blendArm('hang', 'up', 0.5) : 'cross', R: wine ? 'holdUp' : (shrug ? blendArm('hang', 'up', 0.5) : (lunch ? 'hold' : 'cross')),
        propR: wine ? 'winecup' : (lunch ? 'loaf' : null),
        talk: flap(f, wine && f >= 543 && f < 590), headTilt: shrug ? -7 * Math.sin(t * 3 + 1) : -4, blink: blink(f, 3),
        squash: shaking ? 0.03 * Math.abs(Math.sin(t * 30)) : 0,
      }, [x0 - 1.68 + sh * 0.7, SW, -2.95]),
      makeActor(T, 'julia', {
        expr: shaking ? 'nervous' : (shrug ? 'sleepy' : (lunch ? 'grin' : 'smirk')),
        look: -0.45, L: shrug ? blendArm('hang', 'up', 0.42) : 'hold', propL: lunch ? 'loaf' : 'basket',
        R: shrug ? blendArm('hang', 'up', 0.42) : 'chin', headTilt: shrug ? 6 * Math.sin(t * 2.5) : 3, blink: blink(f, 2),
      }, [x0 - 0.72 - sh * 0.6, SW, -3.05]),
      makeActor(T, 'lucius', {
        expr: shaking ? 'shock' : (lunch ? 'laugh' : 'grin'), look: -0.5,
        L: shaking ? 'up' : 'hold', propL: lunch ? 'loaf' : null, R: shaking ? 'up' : 'wave', headTilt: 5 * Math.sin(t * 5),
        squash: shaking ? 0.05 * Math.abs(Math.sin(t * 22)) : 0,
      }, [x0 + 0.15, SW, -2.80], 0.86),
    ];
  }

  // ================= ERUPTION STREET =================
  if (S.set === 'street_ash') {
    if (S.id === 'h3_vanish' || S.id === 'c2_boom') {
      const boom = S.id === 'c2_boom';
      return [
        makeActor(T, 'felix', { expr: 'shock', look: 0.5, L: 'up', R: 'mouth', headTilt: 6 * Math.sin(t * 9), squash: boom && u < 0.3 ? 0.06 : 0 }, [x0 - 2.0, SW, -3.10]),
        makeActor(T, 'julia', { expr: 'shock', look: 0.3, L: 'mouth', R: 'up', propR: null, headTilt: -5 * Math.sin(t * 8) }, [x0 - 0.9, SW, -3.00]),
        makeActor(T, 'gaius', { expr: boom ? 'shock' : 'nervous', look: 0.6, L: 'up', R: 'up', headTilt: 4 * Math.sin(t * 7) }, [x0 + 0.25, SW, -3.10]),
        makeActor(T, 'lucius', { expr: 'shock', look: 0.7, L: 'up', R: 'up', squash: 0.04 * Math.abs(Math.sin(t * 12)) }, [x0 + 1.15, SW, -2.85], 0.86),
        makeActor(T, 'modestus', { expr: 'nervous', look: -0.4, L: 'hold', propL: 'loaf', R: 'mouth', headTilt: -6 }, [x0 + 2.45, SW, -3.45]),
      ];
    }
    if (S.id === 'c3_ash') {
      return [
        makeActor(T, 'lucius', { expr: u < 0.5 ? 'grin' : 'laugh', look: 0.2, L: 'up', R: blendArm('up', 'wave', 0.5 + 0.5 * Math.sin(t * 5)), headTilt: -10 + 5 * Math.sin(t * 3) }, [x0 + 0.32, 0, -1.70], 0.86),
        makeActor(T, 'julia', { expr: 'nervous', look: 0.5, L: 'holdUp', propL: 'basket', R: 'up', headTilt: 4 * Math.sin(t * 3) }, [x0 - 0.42, 0, -1.90]),
        makeActor(T, 'gaius', { expr: 'think', look: -0.5, L: 'chin', R: 'holdUp', headTilt: -5, blink: blink(f, 3) }, [x0 + 1.05, SW, -2.85]),
      ];
    }
    if (S.id === 'c4_inch') {
      return [
        makeActor(T, 'felix', { expr: 'stern', look: 0.4, L: 'hold', R: blendArm('hold', 'holdUp', 0.5 + 0.5 * Math.sin(t * 7)), propR: 'shovel', headTilt: 5 * Math.sin(t * 7), squash: 0.03 * Math.abs(Math.sin(t * 7)) }, [x0 + 0.35, 0, -1.85]),
        makeActor(T, 'gaius', { expr: 'nervous', look: 0.6, L: 'mouth', R: 'point', headTilt: -6 }, [x0 + 2.25, 0, -2.25]),
        makeActor(T, 'lucius', { expr: 'shock', look: 0.3, L: 'up', R: 'hang' }, [x0 - 0.35, 0, -2.05], 0.86),
      ];
    }
    // d1_wait — "Wait... why didn't everyone run?"
    return [
      makeActor(T, 'julia', { expr: u < 0.45 ? 'think' : 'shock', look: lookDart(f, 2, 0, 0.5), L: 'chin', R: u < 0.45 ? 'hip' : 'up', headTilt: -8 + 4 * Math.sin(t * 2.6), talk: flap(f, u > 0.2 && u < 0.85), blink: blink(f, 2) }, [x0 + 0.0, 0, -1.90]),
      makeActor(T, 'gaius', { expr: 'nervous', look: 0.6, L: 'mouth', R: 'point', headTilt: 5 * Math.sin(t * 3) }, [x0 - 1.15, 0, -2.25]),
      makeActor(T, 'felix', { expr: 'bored', look: -0.5, L: 'hold', R: 'holdUp', propR: 'shovel', headTilt: 6 }, [x0 + 1.2, 0, -2.30]),
    ];
  }

  // ================= DAWN SURGE STREET =================
  if (S.set === 'street_dawn') {
    if (S.id === 'e1_dawn') {
      return [
        makeActor(T, 'felix', { expr: u < 0.5 ? 'sleepy' : 'shock', look: 0.6, L: 'hang', R: u < 0.5 ? 'mouth' : 'up', headTilt: u < 0.5 ? -10 : 6 * Math.sin(t * 9) }, [x0 + 2.55, SW, -3.55]),
        makeActor(T, 'julia', { expr: u < 0.5 ? 'bored' : 'shock', look: 0.6, L: 'mouth', R: 'hang', headTilt: 5 }, [x0 + 1.55, SW, -3.25]),
      ];
    }
    if (S.id === 'e2_race') {
      const wz = lerp(-2.0, -0.4, u);
      return [
        makeActor(T, 'felix', { expr: 'shock', look: 0.0, L: 'up', R: 'up', walk: walkPh(f, 0.14), headTilt: 8 * Math.sin(t * 10) }, [x0 - 0.55, 0, wz]),
        makeActor(T, 'gaius', { expr: 'nervous', look: 0.0, L: 'up', R: 'mouth', walk: walkPh(f, 0.12, 0.5), headTilt: -6 * Math.sin(t * 9) }, [x0 + 0.65, 0, wz - 0.45]),
      ];
    }
    // e3_car — Felix floors it inside open-top roadster locked to ricksEase(u)!
    const carX = lerp(-4.5, 5.2, ricksEase(u));
    return [
      makeActor(T, 'felix', { expr: u < 0.55 ? 'stern' : 'shock', look: -0.9, L: 'hold', R: u < 0.55 ? 'hold' : 'up', headTilt: 4 * Math.sin(t * 12) }, [x0 + carX + 0.05, 0.34, 0.18]),
    ];
  }

  // ================= BAKERY INTERIOR =================
  if (S.set === 'bakery') {
    if (S.id === 'h4_bread') {
      return [
        makeActor(T, 'modestus', { expr: u < 0.5 ? 'smile' : 'beam', look: -0.4, L: 'holdUp', R: blendArm('hold', 'holdUp', 0.5 + 0.4 * Math.sin(t * 2)), headTilt: 4 * Math.sin(t * 2.6), blink: blink(f, 4) }, [x0 - 0.52, 0, -1.55]),
        makeActor(T, 'lucius', { expr: 'grin', look: -0.6, L: 'hold', propL: 'loaf', R: 'wave', headTilt: -6 * Math.sin(t * 4) }, [x0 + 1.25, 0, -1.20], 0.86),
      ];
    }
    if (S.id === 'd2_hid') {
      return [
        makeActor(T, 'gaius', { expr: 'nervous', look: 0.7, L: 'mouth', R: 'hang', headTilt: 6 * Math.sin(t * 3), blink: blink(f, 3) }, [x0 - 1.25, 0, -1.45]),
        makeActor(T, 'julia', { expr: 'nervous', look: 0.8, L: 'hold', propL: 'basket', R: 'chin', headTilt: -5 }, [x0 - 0.40, 0, -1.75]),
        makeActor(T, 'lucius', { expr: 'shock', look: 0.9, L: 'up', R: 'mouth', headTilt: 4 * Math.sin(t * 6) }, [x0 + 0.30, 0, -1.30], 0.86),
        makeActor(T, 'modestus', { expr: 'stern', look: 0.8, L: 'cross', R: 'cross', headTilt: -3 }, [x0 + 1.05, 0, -1.85]),
      ];
    }
    return [
      makeActor(T, 'modestus', { expr: (Math.floor(f / 9) % 2) ? 'nervous' : 'bored', look: lookDart(f, 4, 0.4, 0.5), L: 'cross', R: blendArm('hold', 'mouth', 0.5 + 0.5 * Math.sin(t * 7)), propR: 'loaf', talk: flap(f, true) * 0.6, headTilt: 3 * Math.sin(t * 4) }, [x0 + 1.0, 0, -1.80]),
      makeActor(T, 'lucius', { expr: 'sleepy', look: -0.6, L: 'hang', R: 'chin', headTilt: 10 }, [x0 + 0.25, 0, -1.40], 0.86),
    ];
  }

  // ================= VINEYARD =================
  if (S.set === 'vineyard') {
    if (S.id === 'a3_green') {
      return [
        makeActor(T, 'rufus', { expr: 'beam', look: 0.3, L: 'hold', propL: 'basket', R: blendArm('point', 'wave', 0.5 + 0.5 * Math.sin(t * 3)), headTilt: 4 * Math.sin(t * 2.4), blink: blink(f, 5) }, [x0 + 0.30, 0, -2.20]),
        makeActor(T, 'lucius', { expr: 'laugh', look: -0.4, L: 'hold', propL: 'grapes', R: 'up', walk: walkPh(f, 0.08), headTilt: 6 * Math.sin(t * 5) }, [x0 - 1.2 + q2(u * 0.8), 0, -1.70], 0.86),
      ];
    }
    if (S.id === 'a4_vines') {
      return [
        makeActor(T, 'rufus', { expr: (Math.floor(f / 12) % 2) ? 'grin' : 'smugsmile', look: 0.5, L: 'hold', propL: 'basket', R: blendArm('holdUp', 'up', 0.5 + 0.5 * Math.sin(t * 6)), propR: 'grapes', headTilt: -5 + 3 * Math.sin(t * 3), blink: blink(f, 5) }, [x0 + 0.30, 0, -2.20]),
      ];
    }
    return [
      makeActor(T, 'rufus', { expr: u < 0.55 ? 'sleepy' : 'smile', look: u < 0.55 ? 0 : -0.6, L: 'cross', R: u < 0.55 ? 'cross' : blendArm('hang', 'up', 0.45), headTilt: u < 0.55 ? 10 : -4, blink: blink(f, 5) }, [x0 + 0.20, 0, -2.40]),
      makeActor(T, 'lucius', { expr: u < 0.5 ? 'think' : 'nervous', look: 0.8, L: 'point', R: 'hang', headTilt: 6 }, [x0 + 1.15, 0, -2.10], 0.86),
    ];
  }

  // ================= 1748 DIG =================
  if (S.set === 'dig') {
    const swing = S.id === 'f2_broke';
    const found = S.id === 'f3_found' || S.id === 'f4_oven';
    const out = [
      makeActor(T, 'alcubierre', {
        expr: found ? (S.id === 'f4_oven' ? 'shock' : 'beam') : (swing ? 'grin' : 'smirk'),
        look: found ? 0.65 : (swing ? -0.6 : 0.3),
        L: found ? blendArm('up', 'wave', 0.5 + 0.5 * Math.sin(t * 5.2)) : 'hip',
        R: 'holdUp', propR: 'lantern',
        walk: S.id === 'f3_found' ? walkPh(f, 0.06) : null,
        headTilt: 5 * Math.sin(t * 2.8), blink: blink(f, 6),
      }, found ? [x0 - 0.18 + q2(u * 0.12), 0, -2.05] : (swing ? [x0 - 0.25, 0, -1.95] : [x0 - 0.45, 0, -2.35])),
      makeActor(T, 'tommaso', {
        expr: swing ? 'stern' : (found ? 'shock' : 'bored'),
        look: swing ? 0.7 : -0.5,
        L: swing ? blendArm('up', 'hold', clamp((f - 1150) / 8, 0, 1) - clamp((f - 1166) / 8, 0, 1) * 0.5) : (found ? 'mouth' : 'hold'),
        R: swing ? blendArm('up', 'point', 0.5 + 0.5 * Math.sin(t * 9)) : (found ? blendArm('up', 'point', 0.5 + 0.5 * Math.sin(t * 6)) : 'holdUp'),
        propR: found ? null : 'pickaxe',
        headTilt: swing ? -8 + 8 * Math.sin(t * 9) : (found ? 6 * Math.sin(t * 4) : 3),
        squash: swing ? 0.04 * Math.abs(Math.sin(t * 9)) : (found ? 0.03 * Math.abs(Math.sin(t * 5)) : 0),
      }, swing ? [x0 - 1.92, 0, -1.85] : (found ? [x0 + 1.56 - q2(u * 0.12), 0, -1.95] : [x0 + 1.55, 0, -2.25])),
    ];
    if (S.id === 'f1_cent') out.splice(1, 1, makeActor(T, 'tommaso', { expr: 'bored', look: 0.5, L: 'hold', R: 'holdUp', propR: 'shovel', walk: walkPh(f, 0.05), headTilt: 3 }, [x0 + 1.2 - q2(u * 0.4), 0, -2.30]));
    return out;
  }
  return [];
}
