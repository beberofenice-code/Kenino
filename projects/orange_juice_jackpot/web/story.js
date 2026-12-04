// Word-by-word continuous-flight storyboard for "The $5 Orange Juice That Paid Out $315 Million"
// True story: Tayeb Souami (Little Ferry / Hackensack, NJ — May 19, 2018 Powerball, $315.3M jackpot).
// Exports full Blender XF contract: TOTAL, SHOTS, XF, shotAt, camAt(f, sid), dofAt(f, sid), actorsAt(f, T, sid), propsAt(f, sid).
// 42 shots across 80.53 s (2,416 frames @ 30 fps) -> avg 1.92 s/shot (<= 2.2 s), 0 hard cuts (8-frame moving dissolves).
// All motion quantised to <= 0.02 (Rule #48b). All interior camera keys strictly clamped inside room walls (Rule #51).

export const FPS = 30;
export const TOTAL = 2416; // 80.533 s (cuts 0.31 s after final word "now." @ 80.22 s)
export const XF = 8;       // moving dissolve length (frames)

export const SX = {
  shoprite: 0,
  kitchen: 100,
  corner_store: 200,
  domino_lab: 300,
  plaza: 400,
};

// 42 shots locked strictly to Whisper word onsets from work/words_clean.json
export const SHOTS = [
  // ---- ACT 1: HOOK (0.00 - 7.90s) ----
  { id: 'h1_slam',   a: 0,    b: 55,   set: 'shoprite' },
  { id: 'h2_save',   a: 56,   b: 104,  set: 'shoprite' },
  { id: 'h3_win',    a: 105,  b: 174,  set: 'shoprite' },
  { id: 'h4_hook_w', a: 175,  b: 237,  set: 'shoprite' },

  // ---- ACT 2: KITCHEN STAKES & $2.50 FLYER (7.93 - 24.13s) ----
  { id: 'k1_intro',  a: 238,  b: 298,  set: 'kitchen' },
  { id: 'k2_mort',   a: 299,  b: 354,  set: 'kitchen' },
  { id: 'k3_coll',   a: 355,  b: 410,  set: 'kitchen' },
  { id: 'k4_tight',  a: 411,  b: 454,  set: 'kitchen' },
  { id: 'k5_hatch',  a: 455,  b: 496,  set: 'kitchen' },
  { id: 'k6_oj_in',  a: 497,  b: 556,  set: 'kitchen' },
  { id: 'k7_flyer',  a: 557,  b: 618,  set: 'kitchen' },
  { id: 'k8_five',   a: 619,  b: 652,  set: 'kitchen' },
  { id: 'k9_two50',  a: 653,  b: 692,  set: 'kitchen' },
  { id: 'k10_back',  a: 693,  b: 724,  set: 'kitchen' },

  // ---- ACT 3: SHOPRITE REFUND LINE & POWERBALL SIGN (24.17 - 42.40s) ----
  { id: 's1_line',   a: 725,  b: 776,  set: 'shoprite' },
  { id: 's2_bro',    a: 777,  b: 830,  set: 'shoprite' },
  { id: 's3_save2',  a: 831,  b: 875,  set: 'shoprite' },
  { id: 's4_refund', a: 876,  b: 932,  set: 'shoprite' },
  { id: 's5_spot',   a: 933,  b: 996,  set: 'shoprite' },
  { id: 's6_odds',   a: 997,  b: 1034, set: 'shoprite' },
  { id: 's7_coins',  a: 1035, b: 1098, set: 'shoprite' },
  { id: 's8_four',   a: 1099, b: 1168, set: 'shoprite' },
  { id: 's9_qp',     a: 1169, b: 1224, set: 'shoprite' },
  { id: 's10_car',   a: 1225, b: 1272, set: 'shoprite' },

  // ---- ACT 4: GOLDEN-HOUR CORNER STORE & JACKPOT TWIST (42.43 - 65.60s) ----
  { id: 'c1_next',   a: 1273, b: 1334, set: 'corner_store' },
  { id: 'c2_t1',     a: 1335, b: 1396, set: 'corner_store' },
  { id: 'c3_t2',     a: 1397, b: 1462, set: 'corner_store' },
  { id: 'c4_wait',   a: 1463, b: 1522, set: 'corner_store' },
  { id: 'c5_scan',   a: 1523, b: 1592, set: 'corner_store' },
  { id: 'c6_omg',    a: 1593, b: 1635, set: 'corner_store' },
  { id: 'c7_50k',    a: 1636, b: 1685, set: 'corner_store' },
  { id: 'c8_flip',   a: 1686, b: 1752, set: 'corner_store' },
  { id: 'c9_315m',   a: 1753, b: 1838, set: 'corner_store' },
  { id: 'c10_forms', a: 1839, b: 1908, set: 'corner_store' },
  { id: 'c11_drive', a: 1909, b: 1968, set: 'corner_store' },

  // ---- ACT 5: MOODY INTERIOR CUTAWAY — ORANGE DOMINO MACHINE (65.63 - 73.50s) ----
  { id: 'd1_yousee', a: 1969, b: 2030, set: 'domino_lab' },
  { id: 'd2_split',  a: 2031, b: 2088, set: 'domino_lab' },
  { id: 'd3_orange', a: 2089, b: 2148, set: 'domino_lab' },
  { id: 'd4_second', a: 2149, b: 2205, set: 'domino_lab' },

  // ---- ACT 6: GOLDEN-HOUR PRESS-CONFERENCE PLAZA FINALE (73.53 - 80.50s) ----
  { id: 'p1_cowork', a: 2206, b: 2298, set: 'plaza' },
  { id: 'p2_toast',  a: 2299, b: 2360, set: 'plaza' },
  { id: 'p3_finale', a: 2361, b: 2415, set: 'plaza' },
];

const BY_ID = Object.fromEntries(SHOTS.map((s) => [s.id, s]));
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

// ---- Math & easing helpers (Rule #48b: quantisation <= 0.02!) ----
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (a, b, t) => [lerp(a[0], b[0], t), lerp(a[1], b[1], t), lerp(a[2], b[2], t)];
// Two-speed Ricks camera curve: fast eased whip-in (first ~32%) then smooth continuous drift!
const fastDrift = (u) => {
  u = clamp(u);
  const w = 1 - Math.pow(1 - Math.min(1, u / 0.34), 3);
  return 0.62 * w + 0.38 * u;
};
const q2 = (x) => Math.round(x * 50) / 50; // 0.02 step (smooth 30 fps limbs, zero choppy 0.1 jumps)
const qTilt = (x) => Math.round(x);
const blendArm = (a, b, t) => {
  const tt = q2(clamp(t));
  if (tt <= 0.02) return a;
  if (tt >= 0.98) return b;
  return { a, b, t: tt };
};
const blink = (f, seed) => ((f + seed * 17) % 53 < 3 ? 1 : 0);
const flap = (f, on) => (on ? (Math.sin(f * 1.15) > 0.15 ? 0.8 : (Math.sin(f * 1.15) > -0.45 ? 0.3 : 0)) : 0);
const lookDart = (f, seed, base = 0, amp = 0.35) => q2(clamp(base + amp * Math.sin(Math.floor((f + seed * 11) / 14) * 2.3 + seed), -0.9, 0.9));

// Handheld 1-2 px camera warmth + real impact shake hits (docs/07 S4)
const SHAKE_AT = [
  [10, 0.055],   // Hook bottle slam
  [112, 0.085],  // Hook $315M cash burst
  [456, 0.065],  // Submarine hatch lock
  [622, 0.045],  // Wife shouts "Five bucks?"
  [694, 0.048],  // "Take it back!"
  [1140, 0.04],  // Slaps $4 on counter
  [1430, 0.05],  // "SEE RETAILER" alert
  [1726, 0.095], // JACKPOT slip flip!
  [1756, 0.065], // $315M explosion
  [2152, 0.055], // Domino slams PRINT button
  [2366, 0.042], // Final orange juice toast!
];

function addShake(f, pos, look, roll) {
  const t = f / 30;
  // Continuous subtle handheld drift (keeps camera alive on 100% of frames)
  let dx = 0.012 * Math.sin(t * 2.7 + 0.4) + 0.006 * Math.sin(t * 6.3);
  let dy = 0.010 * Math.cos(t * 2.3 + 1.1) + 0.005 * Math.sin(t * 5.7);
  let dr = 0.28 * Math.sin(t * 1.9);
  for (const [sf, amp] of SHAKE_AT) {
    const dt = f - sf;
    if (dt >= 0 && dt < 14) {
      const env = Math.exp(-dt * 0.28) * amp;
      dx += env * Math.sin(dt * 2.9);
      dy += env * Math.cos(dt * 3.7);
      dr += env * 22.0 * Math.sin(dt * 3.3);
    }
  }
  return {
    pos: [pos[0] + dx, pos[1] + dy, pos[2]],
    look: [look[0] + dx * 0.45, look[1] + dy * 0.45, look[2]],
    roll: roll + dr,
  };
}

// Strict interior camera clamp (Rule #51: never fly through room walls or ceiling!)
function clampInterior(set, x0, pos) {
  if (set === 'kitchen' || set === 'domino_lab') {
    return [
      clamp(pos[0], x0 - 4.05, x0 + 4.05),
      clamp(pos[1], 0.82, 3.05),
      clamp(pos[2], -3.25, 3.85),
    ];
  }
  return pos;
}

// ---- Locked Ricks-style Cast Outfits (matches orange_juice_jackpot_cast.js) ----
const O = {
  tayeb:        { outfit: 'accountant', hat: 'neatpart', hair: '#29211d', moustache: '#29211d', top: '#263d5c', shirt: '#cfe4f7', tie: '#c4333b' },
  wife:         { outfit: 'cardigan', hairStyle: 'bob', hat: 'bob', hair: '#4c2f21', top: '#1d8a87', clipCol: '#f2c14e' },
  daughter:     { outfit: 'unihoodie', hairStyle: 'ponytail', hat: 'ponytail', hair: '#2a1e1a', top: '#8f2943', scrunchie: '#f5c542', kid: true },
  refund_clerk: { outfit: 'grocer', hat: 'visor', hatCol: '#1f7a4c', hair: '#6a472d', tag: 'SAM' },
  line_joker:   { outfit: 'varsity', hat: 'backcap', hatCol: '#e05a47', top: '#e6a92e', side: '#593522' },
  shopper1:     { outfit: 'turtleneck', hairStyle: 'curly', hair: '#2d1f1a', top: '#8f6fb8' },
  shopper2:     { outfit: 'flannel', hat: 'beanie', hatCol: '#c94238', top: '#5f7d4a' },
  cashier:      { outfit: 'smock', hairStyle: 'bun', hat: 'pencilbun', hair: '#231a16', top: '#cc362b' },
  coworker1:    { outfit: 'officeshirt', hat: 'neatpart', hair: '#5b3e29', top: '#79a88e', tie: '#d9822b' },
  coworker2:    { outfit: 'blazer', hairStyle: 'bob', hat: 'sidepart', hair: '#33241d', top: '#d96b52' },
  reporter:     { outfit: 'blazer', hairStyle: 'bob', hat: 'sidepart', hair: '#8c5a2b', top: '#1d5fa7', badge: 'NEWS', scarf: '#f2c14e' },
  cameraman:    { outfit: 'crewvest', hat: 'cap', hatCol: '#2d3a4b' },
};

// Card helper: 600x1000 unit canvas, feet at (300, 975). Default s = 0.86 -> adult face center at y + 1.54m!
const makeActor = (T, who, opts, pos, s = 0.86) => {
  const cleanOpts = {
    expr: opts.expr || 'neutral',
    look: opts.look != null ? q2(opts.look) : 0,
    L: opts.L || 'hang',
    R: opts.R || 'hang',
    propL: opts.propL || null,
    propR: opts.propR || null,
    headTilt: opts.headTilt ? qTilt(opts.headTilt) : 0,
    blink: opts.blink ? 1 : 0,
    talk: opts.talk ? q2(opts.talk) : 0,
    walk: opts.walk != null ? q2(opts.walk % 1) : null,
    squash: opts.squash ? q2(opts.squash) : 0,
  };
  return {
    key: JSON.stringify([who, cleanOpts]),
    draw: ({ g }) => {
      g.save();
      g.translate(300, 975);
      g.scale(1.15, 1.15);
      T.rick(g, O[who], cleanOpts);
      g.restore();
    },
    x: pos[0], y: pos[1], z: pos[2], s,
  };
};

// ---- Camera Plan (alternating scale: macro -> wide -> close -> orbit -> pull-back -> cutaway!) ----
// Format: [posA, posB, lookA, lookB, fovA, fovB, rollA, rollB, fstop]  (set-local coordinates!)
const CAM = {
  // ACT 1: HOOK (shoprite, sidewalk y=0.14, faces ~y=1.68)
  h1_slam:   [[0.35, 1.66, 1.55],   [-0.28, 1.72, 2.75],  [-0.22, 1.52, -1.96], [-0.15, 1.56, -1.95], 50, 52, -2.4,  1.4, 3.8], // pull-back showing full Tayeb + $5 OJ + shocked Sam
  h2_save:   [[2.65, 1.78, 2.45],   [1.15, 1.68, 3.75],   [-0.18, 1.62, -1.75], [-0.28, 1.66, -1.70], 50, 48,  2.2, -1.8, 4.4], // wide orbit w/ hydrant FG parallax
  h3_win:    [[-0.85, 1.48, 3.05],  [-0.12, 1.62, 2.05],  [-0.12, 1.54, -1.82], [-0.08, 1.56, -1.82], 52, 48, -2.8,  2.2, 3.4], // low push onto full Tayeb + glowing ticket + cash burst
  h4_hook_w: [[0.45, 1.85, 2.25],   [2.85, 2.55, 5.45],   [-0.20, 1.78, -2.10], [-0.45, 2.25, -2.60], 46, 56,  1.8, -2.0, 5.2], // soaring pull-back reveal across full brick street

  // ACT 2: KITCHEN (interior room x∈[-4.05,4.05], z∈[-3.25,3.85], floor y=0, faces ~y=1.54)
  k1_intro:  [[2.55, 1.85, 3.65],   [-0.65, 1.64, 2.95],  [0.18, 1.48, -1.35],  [0.14, 1.48, -1.30],  54, 52, -2.2,  1.6, 4.0], // wide sunny kitchen arrival (full family margins)
  k2_mort:   [[-0.75, 1.74, 1.72],  [-0.22, 1.64, 1.25],  [-0.36, 1.38, -1.18], [-0.34, 1.40, -1.20], 48, 44,  2.0, -1.4, 3.2], // macro push: full HOME REFINANCE folder + Tayeb's head above!
  k3_coll:   [[-2.55, 1.52, 2.05],  [-0.65, 1.58, 3.15],  [0.25, 1.40, -1.55],  [0.10, 1.44, -1.45],  48, 52, -1.8,  2.1, 3.8], // pull-back to family 3-shot w/ beaming Daughter
  k4_tight:  [[1.85, 1.72, 2.85],   [0.25, 1.56, 2.25],   [0.02, 1.42, -1.12],  [0.02, 1.42, -1.12],  54, 50, -2.6,  1.8, 3.4], // push onto cranking submarine hatch flanked by Tayeb & Wife
  k5_hatch:  [[-1.05, 1.54, 2.55],  [1.05, 1.62, 2.95],   [0.02, 1.44, -1.15],  [0.02, 1.48, -1.20],  52, 54,  2.4, -2.0, 3.6], // orbit around hatch wheel + nervous Tayeb & stern Wife
  k6_oj_in:  [[-2.55, 1.64, 3.35],  [-0.25, 1.58, 2.95],  [-0.20, 1.44, -1.25], [0.08, 1.42, -1.25],  54, 52, -1.6,  1.8, 3.8], // follow Tayeb placing $5 OJ onto island (both full faces!)
  k7_flyer:  [[2.45, 1.66, 3.15],   [0.65, 1.58, 2.45],   [0.22, 1.44, -1.25],  [0.12, 1.44, -1.22],  54, 50,  2.2, -1.8, 3.4], // whip across island as Wife shows $2.50 flyer between them
  k8_five:   [[0.35, 1.62, 1.28],   [0.92, 1.60, 0.96],   [0.68, 1.54, -1.48],  [0.68, 1.54, -1.48],  46, 42, -3.0,  2.2, 2.8], // snappy angry close-up Wife "Five bucks?" (clear face!)
  k9_two50:  [[-1.65, 1.60, 2.95],  [0.25, 1.62, 3.25],   [0.06, 1.44, -1.25],  [0.08, 1.46, -1.25],  52, 54,  2.0, -2.0, 3.8], // full two-shot: sweating Tayeb + OJ + flyer + Wife
  k10_back:  [[0.45, 1.68, 2.15],   [2.85, 2.12, 3.65],   [-0.10, 1.50, -1.25], [-0.32, 1.52, -1.20], 50, 56, -2.0,  2.4, 4.2], // pull-back exit w/ both scurrying Tayeb & pointing Wife

  // ACT 3: SHOPRITE REFUND LINE & POWERBALL SIGN (morning_crisp, sidewalk y=0.14)
  s1_line:   [[-4.45, 2.05, 4.85],  [-0.85, 1.74, 3.95],  [-0.55, 1.62, -1.55], [-0.35, 1.64, -1.50], 54, 52, -2.0,  1.8, 4.6], // wide queue sweep (5 characters!)
  s2_bro:    [[-2.15, 1.66, 1.68],  [-0.95, 1.68, 1.38],  [-1.32, 1.64, -1.35], [-1.32, 1.64, -1.35], 46, 42,  2.6, -2.0, 3.0], // punchy close-up Line Joker laughing "Bro!"
  s3_save2:  [[1.45, 1.64, 1.55],   [-0.25, 1.66, 1.85],  [-0.35, 1.64, -1.42], [-0.45, 1.64, -1.42], 44, 46, -2.2,  1.6, 3.2], // reverse medium reaction Tayeb frowning
  s4_refund: [[-1.25, 1.64, 2.05],  [0.85, 1.72, 2.75],   [-0.14, 1.56, -1.96], [-0.10, 1.58, -1.96], 48, 52,  1.8, -1.8, 3.8], // desk pull-back as Sam hands cash refund (full Tayeb!)
  s5_spot:   [[1.15, 1.65, 2.55],   [3.85, 2.28, 4.45],   [2.15, 2.05, -2.35],  [4.22, 2.72, -3.45],  52, 54, -2.2,  2.0, 4.6], // dramatic tilt-up to FULL glowing POWERBALL $315M marquee!
  s6_odds:   [[2.55, 1.66, 1.88],   [3.65, 1.72, 1.58],   [3.02, 1.68, -1.55],  [3.08, 1.68, -1.55],  48, 44,  2.0, -2.0, 3.2], // unobstructed medium-close Tayeb thinking "Odds?"
  s7_coins:  [[2.75, 2.02, 3.75],   [5.05, 2.22, 3.55],   [4.05, 2.22, -2.15],  [4.12, 2.22, -2.15],  54, 52, -2.4,  2.4, 3.8], // sweeping orbit around flipping gold coins + FULL 28 HEADS + POWERBALL
  s8_four:   [[2.35, 1.75, 3.25],   [0.08, 1.66, 2.65],   [-0.14, 1.60, -1.80], [-0.12, 1.62, -1.85], 52, 48,  2.2, -1.8, 3.8], // whip push back to refund desk "$4" (full Tayeb & Sam!)
  s9_qp:     [[-0.35, 1.62, 1.65],  [0.75, 1.70, 2.45],   [-0.10, 1.54, -1.80], [-0.08, 1.56, -1.80], 48, 52, -2.2,  1.6, 3.2], // winning ticket pull-back (full Tayeb + ticket + Sam!)
  s10_car:   [[-0.85, 1.82, 3.15],  [-4.65, 2.10, 4.95],  [-2.15, 1.50, -0.45], [-3.45, 1.40, 0.45],  48, 54,  1.5, -2.4, 4.8], // wide lateral pan to glossy navy sedan NJ-315

  // ACT 4: GOLDEN-HOUR CORNER STORE & JACKPOT TWIST (golden_hour, sidewalk y=0.14)
  c1_next:   [[-6.25, 2.25, 4.95],  [-1.95, 1.76, 3.25],  [-3.85, 1.68, -0.85], [-1.35, 1.68, -1.65], 56, 50, -2.4,  2.0, 4.8], // GRAND SUNSET REVEAL past soap bubbles & washed car!
  c2_t1:     [[-2.05, 1.64, 0.72],  [-0.78, 1.66, 1.02],  [-1.18, 1.56, -1.78], [-1.14, 1.58, -1.76], 48, 44,  2.2, -1.6, 3.2], // crisp macro on scanner screen: NOT A WINNER $0.00
  c3_t2:     [[-0.65, 1.60, 1.38],  [-1.38, 1.64, 0.58],  [-1.18, 1.54, -1.80], [-1.18, 1.56, -1.80], 48, 42, -2.6,  2.2, 2.8], // whip zoom onto FULL amber SEE RETAILER alert + ticket!
  c4_wait:   [[-2.25, 1.70, 1.12],  [-0.25, 1.64, 1.42],  [-0.72, 1.64, -1.42], [-0.70, 1.64, -1.42], 42, 40,  3.2, -2.8, 3.0], // canted dutch close-up "Wait, did I break the machine?"
  c5_scan:   [[-0.25, 1.76, 3.25],  [1.55, 1.72, 2.85],   [0.55, 1.62, -1.65],  [1.22, 1.64, -1.80],  52, 48, -1.8,  2.0, 3.8], // follow glide from kiosk to Cashier Mia's counter
  c6_omg:    [[1.05, 1.70, 0.48],   [1.75, 1.70, 0.12],   [1.68, 1.68, -2.35],  [1.68, 1.68, -2.35],  38, 34, -1.4,  1.8, 2.6], // tense push onto shocked Cashier Mia "Oh my God."
  c7_50k:    [[2.45, 1.66, 1.38],   [0.85, 1.66, 1.48],   [0.98, 1.66, -1.25],  [0.98, 1.66, -1.25],  46, 42,  2.2, -1.8, 3.0], // reverse close-up eager Tayeb "$50,000?" (full hand!)
  c8_flip:   [[2.25, 1.64, 1.25],   [1.38, 1.60, 0.42],   [1.55, 1.56, -1.52],  [1.55, 1.56, -1.52],  48, 40, -3.0,  2.4, 2.8], // dramatic macro flip: FULL JACKPOT $315.3M + golden halo!
  c9_315m:   [[1.15, 1.55, 1.25],   [3.65, 2.55, 5.25],   [1.35, 1.68, -1.65],  [0.95, 2.15, -2.15],  42, 56,  2.4, -2.2, 4.8], // soaring pull-back explosion w/ raining sunset cash!
  c10_forms: [[-0.25, 1.68, 2.25],  [2.15, 1.70, 2.05],   [1.35, 1.56, -1.45],  [1.38, 1.56, -1.45],  52, 48, -2.8,  2.8, 3.4], // jittery orbit around 4 shaking NJ LOTTERY CLAIM FORMS
  c11_drive: [[-1.65, 1.95, 3.65],  [-5.85, 2.18, 4.85],  [-3.25, 1.48, 0.15],  [-4.45, 1.42, 0.85],  50, 54,  2.0, -2.0, 4.6], // wide sunset orbit to headlight-lit sedan

  // ACT 5: MOODY INTERIOR CUTAWAY — DOMINO LAB (interior room x∈[-4.05,4.05], z∈[-3.25,3.85])
  d1_yousee: [[-2.45, 2.25, 3.78],  [0.35, 2.02, 3.55],   [0.00, 1.56, -0.95],  [0.00, 1.56, -0.95],  58, 54, -2.0,  1.6, 4.0], // moody spotlit workshop overview w/ FULL clock & gears
  d2_split:  [[0.85, 2.18, 2.65],   [0.12, 2.14, 1.98],   [0.00, 2.16, -1.60],  [0.00, 2.18, -1.62],  54, 48,  2.0, -1.6, 3.2], // push onto FULL glowing red 17:42:08.001 millisecond clock
  d3_orange: [[-2.45, 1.72, 2.58],  [0.85, 1.66, 2.42],   [-1.35, 1.24, -0.78], [0.42, 1.24, -0.78],  52, 50, -2.4,  2.2, 3.2], // FOLLOW THE ROLLING ORANGE smashing labelled angled dominoes!
  d4_second: [[0.92, 1.72, 2.25],   [2.38, 1.82, 1.72],   [1.92, 1.54, -0.72],  [1.96, 1.58, -0.70],  48, 44,  2.2, -1.8, 3.0], // whip onto FULL PRINT machine ejecting glowing winning ticket!

  // ACT 6: GRAND PRESS-CONFERENCE PLAZA FINALE (golden_hour, sidewalk y=0.14, stage y=0.28)
  p1_cowork: [[-4.15, 2.05, 4.65],  [-1.35, 1.95, 4.15],  [-2.05, 1.82, -2.05], [-0.95, 1.86, -2.05], 56, 52, -2.0,  1.8, 4.8], // sweeping cheering coworkers & FULL 3 WEEKS sign + cash rain
  p2_toast:  [[-1.65, 1.85, 3.75],  [1.65, 1.90, 3.45],   [0.52, 1.80, -1.95],  [0.82, 1.82, -2.05],  52, 50,  2.2, -2.0, 4.2], // hero orbit: Tayeb toasting OJ beside FULL giant $315.3M check!
  p3_finale: [[0.18, 1.88, 2.35],   [0.00, 2.68, 6.95],   [0.00, 1.92, -1.75],  [0.00, 2.15, -2.25],  48, 60, -1.6,  1.2, 5.4], // ICONIC SOARING FINALE: full banner + $315M check + crowd + toast!
};

export const camAt = (f, sid = shotAt(f).id) => {
  const S = BY_ID[sid] || shotAt(f);
  const x0 = SX[S.set];
  const rawU = (f - S.a) / Math.max(1, S.b - S.a);
  const u = fastDrift(rawU);
  const c = CAM[S.id];
  const pLoc = lerp3(c[0], c[1], u);
  const lLoc = lerp3(c[2], c[3], u);
  const posW = clampInterior(S.set, x0, [x0 + pLoc[0], pLoc[1], pLoc[2]]);
  const lookW = [x0 + lLoc[0], lLoc[1], lLoc[2]];
  const sh = addShake(f, posW, lookW, lerp(c[6], c[7], rawU));
  return {
    pos: clampInterior(S.set, x0, sh.pos),
    look: sh.look,
    fov: lerp(c[4], c[5], u),
    roll: sh.roll,
  };
};

export const dofAt = (f, sid = shotAt(f).id) => {
  const S = BY_ID[sid] || shotAt(f);
  const C = camAt(f, sid);
  const dist = Math.hypot(C.pos[0] - C.look[0], C.pos[1] - C.look[1], C.pos[2] - C.look[2]);
  return { focus: Math.max(0.8, dist), fstop: CAM[S.id][8], cinf: 0, enabled: true };
};

// ---- Per-Frame 3D Prop Transforms & FX Triggers (set-local coords!) ----
const HIDE = [0, -20, 0, 0, 0, 0, 0.0001];

export const propsAt = (f, sid = shotAt(f).id) => {
  const S = BY_ID[sid] || shotAt(f);
  const u = clamp((f - S.a) / Math.max(1, S.b - S.a));
  const t = f / 30;

  if (S.set === 'shoprite') {
    const out = {
      sr_oj: [-0.18, 1.13, -1.96, 0, 0.15 * Math.sin(t * 1.4), 0, 1.08],
      sr_ticket: HIDE,
      coin_hero: HIDE,
      sign_28: HIDE,
      sr_coins: 0.0,
      sr_bills: 0.0,
      sr_clue: 0.0,
    };
    if (S.id === 'h1_slam') {
      // Mid-action Frame 0: OJ bottle slams sharply down onto counter with subtle bounce!
      const drop = f < 10 ? (1 - f / 10) * 0.42 : Math.abs(Math.sin((f - 10) * 0.45)) * Math.exp(-(f - 10) * 0.14) * 0.11;
      out.sr_oj = [-0.18, 1.13 + drop, -1.96, 0, 0.25 * Math.sin(t * 2.5), drop * 0.45, 1.18];
      out.sr_clue = f >= 10 ? 0.55 + 0.18 * Math.sin(t * 8) : 0.0;
    } else if (S.id === 'h2_save') {
      out.sr_oj = [-0.18, 1.13, -1.96, 0, 0.2, 0, 1.12];
    } else if (S.id === 'h3_win' || S.id === 'h4_hook_w') {
      const rise = S.id === 'h3_win' ? Math.min(1, u * 2.2) : 1.0;
      out.sr_ticket = [0.22, 1.25 + rise * 0.36 + 0.05 * Math.sin(t * 5.0), -1.78, 0.06, Math.sin(t * 2.4) * 0.42, 0.08 * Math.cos(t * 4.2), 1.15 * rise];
      out.sr_bills = 1.0;
      out.sr_clue = 1.35 + 0.25 * Math.sin(t * 10.0);
    } else if (S.id === 's4_refund') {
      // Bottle slides across counter to Clerk Sam
      out.sr_oj = [lerp(-0.35, 0.38, u), 1.13, lerp(-1.82, -2.18, u), 0, u * 0.8, 0, 1.05];
    } else if (S.id === 's5_spot') {
      out.sr_oj = HIDE;
      out.sr_clue = 0.0;
    } else if (S.id === 's6_odds') {
      out.sr_oj = HIDE;
      out.sign_28 = [4.35, 1.85, -2.45, 0, -0.16, 0, 1.0];
      out.coin_hero = [3.85, 2.02 + 0.08 * Math.sin(t * 4.5), -1.45, t * 2.2, 0.3, 0, 0.92];
    } else if (S.id === 's7_coins') {
      out.sr_oj = HIDE;
      out.sign_28 = [4.35, 1.85, -2.45, 0, -0.16, 0, 1.0];
      const flipY = 2.02 + Math.abs(Math.sin(t * 7.5)) * 0.42;
      out.coin_hero = [3.85, flipY, -1.45, t * 14.0, 0.25 * Math.sin(t * 3.0), 0.18 * Math.cos(t * 5.0), 1.25];
      out.sr_coins = 1.0;
    } else if (S.id === 's8_four') {
      out.sr_oj = HIDE;
    } else if (S.id === 's9_qp') {
      out.sr_oj = HIDE;
      out.sr_ticket = [0.25, 1.32 + u * 0.26 + 0.04 * Math.sin(t * 5.0), -1.80, 0.04, Math.sin(t * 2.2) * 0.35, 0.06 * Math.sin(t * 4.0), 1.22];
      out.sr_clue = 0.85 + 0.18 * Math.sin(t * 8.0);
    } else if (S.id === 's10_car') {
      out.sr_oj = HIDE;
      out.sr_ticket = [lerp(-1.2, -3.25, u), 1.35 + Math.sin(u * Math.PI) * 0.45, lerp(-1.1, 0.72, u), u * 4.0, u * 3.0, 0.3, 0.72 * (1 - 0.5 * u)];
    }
    return out;
  }

  if (S.set === 'kitchen') {
    const out = {
      k_oj: HIDE,
      k_mortgage: [-0.35, 0.955, -0.72, -Math.PI / 2, 0.18, 0, 1.0],
      k_flyer: HIDE,
      k_hatch: HIDE,
      hatch_spin: 0.0,
    };
    if (S.id === 'k2_mort') {
      // Refinance folder lifts cleanly above kitchen island below Tayeb's face!
      out.k_mortgage = [-0.36, 1.16 + 0.03 * Math.sin(t * 4.0), -0.78, -0.32, 0.10 * Math.sin(t * 2.0), 0.03, 0.84];
    } else if (S.id === 'k4_tight' || S.id === 'k5_hatch') {
      const pop = S.id === 'k4_tight' ? Math.min(1, u * 3.0) : 1.0;
      const slamZ = S.id === 'k5_hatch' ? 0.035 * Math.sin(f * 2.2) * Math.exp(-u * 5) : 0;
      out.k_hatch = [0.0, 1.24 + slamZ, -0.78, 0, 0.14 * Math.sin(t * 2.4), 0, 0.62 * pop];
      out.hatch_spin = S.id === 'k4_tight' ? u * 11.0 : 11.0 + Math.min(1, u * 2.2) * 3.2;
    } else if (S.id === 'k6_oj_in') {
      const setU = clamp((u - 0.20) / 0.48);
      out.k_oj = [lerp(-0.98, -0.22, setU), 0.92 + Math.sin(setU * Math.PI) * 0.11, -0.68, 0, 0.2 * Math.sin(t * 3), 0, 0.98];
    } else if (['k7_flyer', 'k8_five', 'k9_two50', 'k10_back'].includes(S.id)) {
      out.k_oj = [-0.28, 0.92, -0.68, 0, 0.12, 0, S.id === 'k10_back' ? (1 - u * 0.8) * 1.0 : 1.02];
      const wave = 0.20 * Math.sin(t * 9.0);
      if (S.id === 'k8_five') {
        // Keep angry Wife's face 100% unobstructed on "Five bucks?" close-up
        out.k_flyer = [0.02, 1.12 + 0.03 * Math.sin(t * 7.0), -0.68, 0.05, -0.18, -0.08 + wave * 0.6, 0.52];
      } else {
        out.k_flyer = [0.14 + 0.04 * Math.cos(t * 8.0), 1.25 + 0.04 * Math.sin(t * 7.0), -0.66, 0.05, -0.16 + wave * 0.35, -0.08 + wave, S.id === 'k7_flyer' ? 0.72 : 0.68];
      }
    }
    return out;
  }

  if (S.set === 'corner_store') {
    const out = {
      cs_ticket: HIDE,
      cs_slip: HIDE,
      show_zero: 1.0,
      show_see: 0.0,
      cs_forms: 0.0,
      cs_bills: 0.0,
      cs_clue: 0.0,
    };
    if (S.id === 'c2_t1') {
      out.show_zero = 1.0; out.show_see = 0.0;
      const dip = Math.sin(Math.min(1, u * 1.5) * Math.PI);
      out.cs_ticket = [-1.18, 1.18 + dip * 0.10, -1.46 - dip * 0.12, -0.35, 0.22, 0.08 * Math.sin(t * 5), 0.88];
    } else if (S.id === 'c3_t2' || S.id === 'c4_wait') {
      const switched = S.id === 'c4_wait' || u > 0.28;
      out.show_zero = switched ? 0.0 : 1.0;
      out.show_see = switched ? 1.0 : 0.0;
      out.cs_ticket = [-1.14, 1.24 + 0.03 * Math.sin(t * 6), -1.42, -0.25, 0.22, 0.05 * Math.cos(t * 8), 0.85];
    } else if (S.id === 'c5_scan' || S.id === 'c6_omg' || S.id === 'c7_50k') {
      out.show_zero = 0.0; out.show_see = 1.0;
      if (S.id === 'c5_scan') {
        out.cs_ticket = [lerp(0.85, 1.42, u), 1.28 + Math.sin(u * Math.PI) * 0.14, lerp(-1.45, -1.88, u), -0.3, -0.15, 0, 0.78];
      }
    } else if (S.id === 'c8_flip') {
      out.show_zero = 0.0; out.show_see = 1.0;
      // Dramatic 180-deg spin flipping JACKPOT slip toward the lens!
      const flipU = clamp(u / 0.55);
      const easeFlip = 1 - Math.pow(1 - flipU, 3);
      out.cs_slip = [1.55, 1.42 + easeFlip * 0.18 + 0.03 * Math.sin(t * 6), -1.50, 0.05, Math.PI * (1 - easeFlip) + 0.12 * Math.sin(t * 3), 0.05 * Math.cos(t * 5), 0.65 + 0.60 * easeFlip];
      out.cs_clue = 0.4 + 1.35 * easeFlip + 0.22 * Math.sin(t * 11);
    } else if (S.id === 'c9_315m') {
      out.show_zero = 0.0; out.show_see = 1.0;
      out.cs_slip = [1.55, 1.62 + 0.08 * Math.sin(t * 5), -1.48, 0.04, 0.25 * Math.sin(t * 2.5), 0.08 * Math.cos(t * 4), 1.22];
      out.cs_bills = 1.0;
      out.cs_clue = 1.45 + 0.25 * Math.sin(t * 10);
    } else if (S.id === 'c10_forms') {
      out.show_zero = 0.0; out.show_see = 1.0;
      out.cs_forms = clamp(0.2 + u * 0.95);
      out.cs_clue = 0.55;
    } else if (S.id === 'c11_drive') {
      out.show_zero = 0.0; out.show_see = 1.0;
      out.cs_clue = 0.35;
    }
    return out;
  }

  if (S.set === 'domino_lab') {
    if (S.id === 'd1_yousee' || S.id === 'd2_split') {
      return {
        orange_ball: [-2.40, 1.38 + 0.015 * Math.sin(t * 4), -0.78, 0, t * 0.8, 0, 1.05],
        lab_ticket: HIDE,
        dom_prog: 0.0,
        dl_clue: 0.15,
      };
    }
    if (S.id === 'd3_orange') {
      // First 36% rolls down brass ramp (-2.40 -> -1.54), then tips all 7 dominoes sequentially!
      const rollU = clamp(u / 0.36);
      const ox = lerp(-2.40, -1.54, rollU);
      const oy = lerp(1.38, 1.045, rollU);
      const domP = clamp((u - 0.20) / 0.76) * 0.88;
      return {
        orange_ball: [ox, oy, -0.78, 0, 0, -rollU * 9.5, 1.15],
        lab_ticket: HIDE,
        dom_prog: domP,
        dl_clue: 0.25 + 0.4 * domP,
      };
    }
    // d4_second: final domino hits green PRINT button -> winning ticket shoots upward glowing!
    const ej = clamp(u / 0.50);
    const easeEj = 1 - Math.pow(1 - ej, 3);
    return {
      orange_ball: [-1.54, 1.045, -0.78, 0, 0, -9.5, 1.15],
      lab_ticket: [1.98, 1.48 + easeEj * 0.38 + 0.03 * Math.sin(t * 6), -0.70, 0.04, -0.22 + 0.22 * Math.sin(t * 3), 0.05 * Math.cos(t * 4), 0.55 + 0.72 * easeEj],
      dom_prog: lerp(0.88, 1.0, clamp(u / 0.28)),
      dl_clue: 0.75 + 1.15 * easeEj + 0.2 * Math.sin(t * 10),
    };
  }

  // plaza finale
  return {
    pl_3wks: [-2.35, 2.18, -2.55, 0, 0.22, 0, 1.0],
    giant_check: [1.92, 1.84 + 0.025 * Math.sin(t * 3.0), -2.55, 0, -0.22 + 0.04 * Math.sin(t * 2.0), 0, 1.0],
    cam_flash: (Math.abs(f - 2318) < 2 || Math.abs(f - 2338) < 2) ? 1.0 : 0.0,
    pl_clue: 1.05 + 0.22 * Math.sin(t * 8.0),
  };
};

// ---- Per-Frame Character Acting (Layers A Story Action + B Face + C Body + D Reactors!) ----
// 3+ characters on screen in >80% of shots!
export const actorsAt = (f, T, sid = shotAt(f).id) => {
  const S = BY_ID[sid] || shotAt(f);
  const x0 = SX[S.set];
  const u = clamp((f - S.a) / Math.max(1, S.b - S.a));
  const t = f / 30;
  const sw = (seed, amp = 0.035) => amp * Math.sin(t * 2.8 + seed); // subtle natural weight shift
  const sy = 0.14; // outdoor sidewalk height

  if (S.set === 'shoprite') {
    if (S.id === 'h1_slam' || S.id === 'h2_save') {
      const slamT = S.id === 'h1_slam' ? clamp(f / 14) : 1;
      return [
        makeActor(T, 'refund_clerk', { expr: f < 16 ? 'neutral' : 'shock', look: -0.25, L: 'hang', R: blendArm('hang', 'holdUp', S.id === 'h2_save' ? u : 0), propR: S.id === 'h2_save' ? 'cash' : null, blink: blink(f, 2), headTilt: 3 * Math.sin(t * 2.5) }, [x0 + 0.15, sy, -2.62]),
        makeActor(T, 'tayeb', { expr: S.id === 'h1_slam' ? (f < 20 ? 'stern' : 'think') : 'smirk', look: 0.2, L: 'hip', R: blendArm('up', 'point', slamT), headTilt: -3 + 3 * slamT, blink: blink(f, 1) }, [x0 - 0.58 + sw(1, 0.02), sy, -1.26]),
        makeActor(T, 'line_joker', { expr: 'smirk', look: 0.45, L: 'cross', R: 'cross', blink: blink(f, 4), headTilt: 4 * Math.sin(t * 2.2) }, [x0 - 1.62, sy, -1.42]),
        makeActor(T, 'shopper1', { expr: 'smile', look: 0.3, L: 'hold', propL: 'totebag', R: 'chin', blink: blink(f, 7) }, [x0 + 1.48, sy, -1.55]),
      ];
    }
    if (S.id === 'h3_win' || S.id === 'h4_hook_w') {
      const ex = f < 138 ? 'shock' : 'laugh';
      return [
        makeActor(T, 'refund_clerk', { expr: 'shock', look: -0.1, L: 'mouth', R: 'up', blink: blink(f, 2), headTilt: 6 * Math.sin(t * 4) }, [x0 + 0.15, sy, -2.62]),
        makeActor(T, 'tayeb', { expr: ex, look: lookDart(f, 1, 0, 0.4), L: 'up', R: 'wave', propR: 'lotto', headTilt: 6 * Math.sin(t * 5), blink: blink(f, 1), squash: f > 108 && f < 120 ? 0.08 * Math.sin((f - 108) * 0.5) : 0 }, [x0 - 0.48, sy, -1.26]),
        makeActor(T, 'line_joker', { expr: 'shock', look: 0.5, L: 'up', R: 'mouth', blink: blink(f, 4) }, [x0 - 1.58, sy, -1.38]),
        makeActor(T, 'shopper1', { expr: 'shock', look: -0.45, L: 'hold', propL: 'totebag', R: 'up', blink: blink(f, 7) }, [x0 + 1.45, sy, -1.48]),
        makeActor(T, 'shopper2', { expr: 'shock', look: -0.5, L: 'holdUp', propL: 'coffee', R: 'wave', blink: blink(f, 9) }, [x0 + 2.35, sy, -1.65]),
      ];
    }
    if (S.id === 's1_line' || S.id === 's2_bro' || S.id === 's3_save2') {
      const joking = S.id === 's2_bro' || (S.id === 's3_save2' && u < 0.7);
      return [
        makeActor(T, 'refund_clerk', { expr: 'bored', look: -0.35, L: 'chin', R: 'hang', blink: blink(f, 2) }, [x0 + 0.15, sy, -2.62]),
        makeActor(T, 'tayeb', { expr: S.id === 's3_save2' ? 'nervous' : 'stern', look: S.id === 's3_save2' ? -0.5 : 0.2, L: 'hip', R: 'holdUp', propR: 'ojbottle', headTilt: S.id === 's3_save2' ? -5 : 2, blink: blink(f, 1) }, [x0 - 0.35 + sw(1, 0.02), sy, -1.42]),
        makeActor(T, 'line_joker', { expr: joking ? 'laugh' : 'smirk', look: 0.6, L: 'hip', R: blendArm('hip', 'point', joking ? 0.95 : 0.4), talk: flap(f, joking), headTilt: joking ? -8 + 5 * Math.sin(t * 7) : 2, blink: blink(f, 4) }, [x0 - 1.35 + sw(4, 0.03), sy, -1.35]),
        makeActor(T, 'shopper1', { expr: joking ? 'grin' : 'smirk', look: 0.45, L: 'hold', propL: 'totebag', R: 'mouth', blink: blink(f, 7), headTilt: 4 * Math.sin(t * 4) }, [x0 - 2.32, sy, -1.52]),
        makeActor(T, 'shopper2', { expr: 'smugsmile', look: -0.45, L: 'holdUp', propL: 'coffee', R: 'hip', blink: blink(f, 9) }, [x0 + 1.38, sy, -1.50]),
      ];
    }
    if (S.id === 's4_refund') {
      return [
        makeActor(T, 'refund_clerk', { expr: 'smile', look: -0.2, L: 'hang', R: blendArm('hold', 'point', u), propR: 'cash', blink: blink(f, 2) }, [x0 + 0.15, sy, -2.62]),
        makeActor(T, 'tayeb', { expr: u > 0.5 ? 'smile' : 'neutral', look: 0.3, L: blendArm('hang', 'holdUp', u), propL: u > 0.55 ? 'cash' : null, R: 'hip', blink: blink(f, 1), headTilt: 3 * u }, [x0 - 0.42, sy, -1.32]),
        makeActor(T, 'line_joker', { expr: 'smirk', look: 0.45, L: 'cross', R: 'cross', blink: blink(f, 4) }, [x0 - 1.55, sy, -1.45]),
        makeActor(T, 'shopper2', { expr: 'neutral', look: -0.4, L: 'holdUp', propL: 'coffee', R: 'hang', blink: blink(f, 9) }, [x0 + 1.48, sy, -1.55]),
      ];
    }
    if (S.id === 's5_spot' || S.id === 's6_odds' || S.id === 's7_coins') {
      const tx = S.id === 's5_spot' ? lerp(0.55, 2.75, u) : 2.95;
      return [
        makeActor(T, 'tayeb', { expr: S.id === 's5_spot' ? (u > 0.45 ? 'shock' : 'think') : (S.id === 's6_odds' ? 'think' : 'smugsmile'), look: 0.65, L: S.id === 's6_odds' ? 'chin' : 'holdUp', propL: 'cash', R: S.id === 's7_coins' ? 'wave' : 'point', walk: S.id === 's5_spot' && u < 0.8 ? (f * 0.08) : null, headTilt: -6 + 4 * Math.sin(t * 3), blink: blink(f, 1) }, [x0 + tx, sy, -1.55]),
        makeActor(T, 'shopper2', { expr: 'think', look: 0.4, L: 'holdUp', propL: 'coffee', R: 'chin', blink: blink(f, 9) }, [x0 + 1.82, sy, -1.68]),
        makeActor(T, 'shopper1', { expr: 'smile', look: -0.35, L: 'hold', propL: 'totebag', R: 'point', blink: blink(f, 7) }, [x0 + 4.95, sy, -1.78]),
      ];
    }
    if (S.id === 's8_four' || S.id === 's9_qp') {
      return [
        makeActor(T, 'refund_clerk', { expr: S.id === 's8_four' ? 'sly' : 'grin', look: -0.25, L: 'hip', R: blendArm('hold', 'holdUp', u), propR: S.id === 's9_qp' ? 'lotto' : null, blink: blink(f, 2) }, [x0 + 0.15, sy, -2.62]),
        makeActor(T, 'tayeb', { expr: S.id === 's8_four' ? 'wink' : 'grin', look: 0.3, L: 'hip', R: blendArm('hold', 'up', S.id === 's8_four' ? u : 0.6), propR: S.id === 's8_four' ? 'cash' : 'lotto', headTilt: 5 * Math.sin(t * 3.5), blink: blink(f, 1) }, [x0 - 0.42, sy, -1.32]),
        makeActor(T, 'line_joker', { expr: 'shock', look: 0.5, L: 'mouth', R: 'point', blink: blink(f, 4) }, [x0 - 1.52, sy, -1.42]),
        makeActor(T, 'shopper2', { expr: 'smirk', look: -0.45, L: 'holdUp', propL: 'coffee', R: 'hip', blink: blink(f, 9) }, [x0 + 1.45, sy, -1.48]),
      ];
    }
    // s10_car: Tayeb strolls toward his glossy navy sedan NJ-315
    return [
      makeActor(T, 'tayeb', { expr: 'smile', look: -0.5, L: 'hang', R: 'wave', propR: 'lotto', walk: f * 0.08, blink: blink(f, 1) }, [x0 + lerp(-1.15, -2.55, u), sy, lerp(-1.15, -0.45, u)]),
      makeActor(T, 'line_joker', { expr: 'laugh', look: -0.4, L: 'point', R: 'hip', blink: blink(f, 4) }, [x0 - 0.15, sy, -1.48]),
      makeActor(T, 'shopper1', { expr: 'smirk', look: -0.5, L: 'hold', propL: 'totebag', R: 'hang', blink: blink(f, 7) }, [x0 + 0.92, sy, -1.55]),
    ];
  }

  if (S.set === 'kitchen') {
    if (S.id === 'k1_intro' || S.id === 'k2_mort' || S.id === 'k3_coll') {
      return [
        makeActor(T, 'tayeb', { expr: S.id === 'k2_mort' ? 'nervous' : (S.id === 'k3_coll' ? 'smile' : 'think'), look: lookDart(f, 1, 0.1, 0.35), L: 'chin', R: blendArm('hang', 'hold', u), blink: blink(f, 1), headTilt: 3 * Math.sin(t * 2.4) }, [x0 - 0.42 + sw(1, 0.02), 0, -1.78]),
        makeActor(T, 'wife', { expr: S.id === 'k3_coll' ? 'beam' : 'smile', look: -0.3, L: 'hip', R: 'wave', blink: blink(f, 3), headTilt: -3 * Math.sin(t * 2.1) }, [x0 + 0.92, 0, -1.86]),
        makeActor(T, 'daughter', { expr: 'grin', look: -0.15, L: blendArm('hold', 'wave', 0.5 + 0.5 * Math.sin(t * 4)), R: 'hold', propR: 'textbook', blink: blink(f, 5), headTilt: 4 * Math.sin(t * 3.5) }, [x0 + 0.25, 0, -1.68]),
      ];
    }
    if (S.id === 'k4_tight' || S.id === 'k5_hatch') {
      return [
        makeActor(T, 'tayeb', { expr: 'nervous', look: lookDart(f, 1, 0, 0.4), L: 'mouth', R: 'up', headTilt: 6 * Math.sin(t * 6), blink: blink(f, 1) }, [x0 - 0.72, 0, -1.82]),
        makeActor(T, 'wife', { expr: 'stern', look: -0.35, L: 'cross', R: 'cross', blink: blink(f, 3) }, [x0 + 0.82, 0, -1.88]),
        makeActor(T, 'daughter', { expr: 'nervous', look: 0.2, L: 'hold', propL: 'textbook', R: 'chin', blink: blink(f, 5) }, [x0 + 1.58, 0, -2.05]),
      ];
    }
    if (S.id === 'k6_oj_in') {
      const wx = lerp(-2.35, -0.52, clamp(u / 0.65));
      return [
        makeActor(T, 'tayeb', { expr: 'beam', look: 0.4, L: 'hip', R: 'holdUp', propR: u < 0.35 ? 'ojbottle' : null, walk: u < 0.65 ? f * 0.09 : null, blink: blink(f, 1) }, [x0 + wx, 0, -1.72]),
        makeActor(T, 'wife', { expr: u > 0.5 ? 'stern' : 'neutral', look: -0.55, L: 'hip', R: blendArm('hang', 'holdUp', u), propR: 'flyer', blink: blink(f, 3) }, [x0 + 0.75, 0, -1.75]),
        makeActor(T, 'daughter', { expr: 'smile', look: -0.35, L: 'hold', propL: 'textbook', R: 'hang', blink: blink(f, 5) }, [x0 + 1.55, 0, -1.98]),
      ];
    }
    // k7_flyer, k8_five, k9_two50, k10_back
    const wifeTalking = ['k8_five', 'k9_two50', 'k10_back'].includes(S.id);
    const tayebX = S.id === 'k10_back' ? lerp(-0.55, -2.65, u) : -0.55;
    return [
      makeActor(T, 'tayeb', { expr: S.id === 'k10_back' ? 'nervous' : (S.id === 'k9_two50' ? 'nervous' : 'shock'), look: S.id === 'k10_back' ? -0.6 : 0.45, L: S.id === 'k10_back' ? 'holdUp' : 'mouth', propL: S.id === 'k10_back' ? 'ojbottle' : null, R: 'hang', walk: S.id === 'k10_back' ? f * 0.11 : null, headTilt: -5, blink: blink(f, 1) }, [x0 + tayebX, 0, -1.72]),
      makeActor(T, 'wife', { expr: S.id === 'k8_five' || S.id === 'k10_back' ? 'angry' : 'stern', look: -0.5, L: 'hip', R: S.id === 'k10_back' ? 'point' : (S.id === 'k8_five' ? 'point' : 'wave'), propR: null, talk: flap(f, wifeTalking), headTilt: wifeTalking ? -6 + 4 * Math.sin(t * 9) : -3, blink: blink(f, 3) }, [x0 + 0.68, 0, -1.48]),
      makeActor(T, 'daughter', { expr: 'laugh', look: -0.4, L: 'mouth', R: 'hold', propR: 'textbook', blink: blink(f, 5) }, [x0 + 1.62, 0, -1.98]),
    ];
  }

  if (S.set === 'corner_store') {
    if (S.id === 'c1_next') {
      return [
        makeActor(T, 'tayeb', { expr: 'smile', look: 0.4, L: 'hang', R: 'holdUp', propR: 'lotto', walk: f * 0.08, blink: blink(f, 1) }, [x0 + lerp(-3.15, -0.95, u), sy, -1.15]),
        makeActor(T, 'cashier', { expr: 'smile', look: -0.4, L: 'wave', R: 'hang', blink: blink(f, 6) }, [x0 + 1.68, sy, -2.52]),
        makeActor(T, 'shopper1', { expr: 'neutral', look: -0.2, L: 'hold', propL: 'totebag', R: 'holdUp', propR: 'phone', blink: blink(f, 7) }, [x0 - 2.35, sy, -2.15]),
      ];
    }
    if (['c2_t1', 'c3_t2', 'c4_wait'].includes(S.id)) {
      const exprT = S.id === 'c2_t1' ? (u > 0.55 ? 'bored' : 'neutral') : (S.id === 'c3_t2' ? (u > 0.35 ? 'shock' : 'think') : 'nervous');
      return [
        makeActor(T, 'tayeb', { expr: exprT, look: -0.45, L: blendArm('holdUp', 'chin', S.id === 'c4_wait' ? 0.85 : 0.2), R: S.id === 'c4_wait' ? 'mouth' : 'holdUp', propR: S.id === 'c4_wait' ? null : 'lotto', talk: flap(f, S.id === 'c4_wait' && u > 0.25), headTilt: S.id === 'c4_wait' ? -7 + 3 * Math.sin(t * 5) : 2, blink: blink(f, 1) }, [x0 - 0.52 + sw(1, 0.02), sy, -1.35]),
        makeActor(T, 'shopper1', { expr: S.id === 'c4_wait' ? 'think' : 'neutral', look: 0.4, L: 'hold', propL: 'totebag', R: 'chin', blink: blink(f, 7) }, [x0 - 2.25, sy, -1.62]),
        makeActor(T, 'cashier', { expr: 'neutral', look: -0.5, L: 'hang', R: 'hip', blink: blink(f, 6) }, [x0 + 1.68, sy, -2.52]),
      ];
    }
    if (S.id === 'c5_scan' || S.id === 'c6_omg' || S.id === 'c7_50k') {
      const miaShock = S.id !== 'c5_scan' || u > 0.52;
      return [
        makeActor(T, 'tayeb', { expr: S.id === 'c7_50k' ? 'grin' : 'nervous', look: 0.45, L: 'hip', R: S.id === 'c7_50k' ? 'wave' : blendArm('hold', 'point', u), talk: flap(f, S.id === 'c7_50k'), headTilt: S.id === 'c7_50k' ? 5 : -2, blink: blink(f, 1) }, [x0 + (S.id === 'c5_scan' ? lerp(-0.15, 0.92, clamp(u * 1.4)) : 0.92), sy, -1.25]),
        makeActor(T, 'cashier', { expr: miaShock ? 'shock' : 'neutral', look: -0.15, L: miaShock ? 'mouth' : 'hang', R: miaShock ? 'holdUp' : 'hold', propR: 'lotto', talk: flap(f, S.id === 'c6_omg'), headTilt: miaShock ? -4 : 0, blink: miaShock ? 0 : blink(f, 6) }, [x0 + 1.68, sy, -2.52]),
        makeActor(T, 'shopper2', { expr: miaShock ? 'think' : 'bored', look: -0.4, L: 'holdUp', propL: 'coffee', R: 'hang', blink: blink(f, 9) }, [x0 + 2.85, sy, -1.65]),
      ];
    }
    if (S.id === 'c8_flip' || S.id === 'c9_315m') {
      return [
        makeActor(T, 'tayeb', { expr: S.id === 'c9_315m' && u > 0.45 ? 'laugh' : 'shock', look: lookDart(f, 1, 0.2, 0.35), L: 'up', R: 'up', headTilt: 7 * Math.sin(t * 6), blink: blink(f, 1) }, [x0 + 0.85, sy, -1.25]),
        makeActor(T, 'cashier', { expr: 'shock', look: -0.2, L: 'up', R: 'point', propR: S.id === 'c9_315m' ? 'slip' : null, headTilt: -5 * Math.sin(t * 4), blink: blink(f, 6) }, [x0 + 1.72, sy, -2.52]),
        makeActor(T, 'shopper1', { expr: 'shock', look: 0.5, L: 'hold', propL: 'totebag', R: 'mouth', blink: blink(f, 7) }, [x0 - 0.55, sy, -1.55]),
        makeActor(T, 'shopper2', { expr: 'shock', look: -0.5, L: 'holdUp', propL: 'coffee', R: 'up', blink: blink(f, 9) }, [x0 + 2.82, sy, -1.60]),
      ];
    }
    if (S.id === 'c10_forms') {
      const jit = 0.04 * Math.sin(f * 2.4);
      return [
        makeActor(T, 'tayeb', { expr: 'nervous', look: lookDart(f, 1, 0, 0.45), L: 'hold', propL: 'claimform', R: 'mouth', headTilt: 8 * Math.sin(f * 1.4), blink: blink(f, 1) }, [x0 + 1.05 + jit, sy, -1.22]),
        makeActor(T, 'cashier', { expr: 'beam', look: -0.35, L: 'thumb', R: 'wave', blink: blink(f, 6) }, [x0 + 1.85, sy, -2.52]),
        makeActor(T, 'shopper2', { expr: 'grin', look: -0.45, L: 'holdUp', propL: 'coffee', R: 'thumb', blink: blink(f, 9) }, [x0 + 2.75, sy, -1.58]),
      ];
    }
    // c11_drive
    return [
      makeActor(T, 'tayeb', { expr: 'nervous', look: -0.35, L: 'holdUp', propL: 'slip', R: 'mouth', walk: f * 0.07, headTilt: 5 * Math.sin(f * 1.1), blink: blink(f, 1) }, [x0 + lerp(-2.25, -3.55, u), sy, -0.35]),
      makeActor(T, 'cashier', { expr: 'beam', look: -0.5, L: 'wave', R: 'hip', blink: blink(f, 6) }, [x0 - 1.15, sy, -1.45]),
      makeActor(T, 'shopper1', { expr: 'grin', look: -0.5, L: 'hold', propL: 'totebag', R: 'wave', blink: blink(f, 7) }, [x0 - 0.15, sy, -1.52]),
    ];
  }

  if (S.set === 'domino_lab') {
    const tExpr = S.id === 'd4_second' ? 'beam' : (S.id === 'd3_orange' ? 'shock' : 'smugsmile');
    return [
      makeActor(T, 'tayeb', { expr: tExpr, look: S.id === 'd3_orange' ? lerp(-0.55, 0.55, u) : 0.25, L: 'hip', R: S.id === 'd4_second' ? 'up' : 'point', headTilt: 4 * Math.sin(t * 3), blink: blink(f, 1) }, [x0 + (S.id === 'd3_orange' ? lerp(-1.55, 0.65, u) : -0.15), 0, -2.25]),
      makeActor(T, 'wife', { expr: S.id === 'd4_second' ? 'grin' : 'think', look: 0.45, L: 'holdUp', propL: 'flyer', R: 'chin', blink: blink(f, 3) }, [x0 - 2.15, 0, -2.35]),
      makeActor(T, 'cashier', { expr: S.id === 'd4_second' ? 'shock' : 'smile', look: -0.45, L: 'mouth', R: 'wave', blink: blink(f, 6) }, [x0 + 2.15, 0, -2.35]),
    ];
  }

  // ACT 6: GRAND PRESS-CONFERENCE PLAZA FINALE — 11 CHEERING CHARACTERS!
  const toastUp = S.id === 'p3_finale' || (S.id === 'p2_toast' && u > 0.35);
  const talkingQuote = S.id === 'p3_finale' && f < 2407;
  return [
    // Center hero behind podium (stage y = 0.28)
    makeActor(T, 'tayeb', { expr: toastUp ? 'beam' : 'grin', look: 0, L: toastUp ? 'thumb' : 'hip', R: blendArm('holdUp', 'wave', toastUp ? 1.0 : 0.25), propR: 'ojglass', talk: flap(f, talkingQuote), headTilt: 4 * Math.sin(t * 3.5), blink: blink(f, 1) }, [x0 + 0.0, 0.28, -1.62], 0.90),
    // Family beside him on stage
    makeActor(T, 'wife', { expr: 'laugh', look: 0.3, L: 'wave', R: 'up', headTilt: 5 * Math.sin(t * 4.2), blink: blink(f, 3) }, [x0 - 0.92, 0.28, -1.78]),
    makeActor(T, 'daughter', { expr: 'beam', look: 0.2, L: 'up', R: 'wave', headTilt: -5 * Math.sin(t * 4.8), blink: blink(f, 5) }, [x0 - 1.65, 0.28, -1.68]),
    // Coworkers celebrating his 3 extra weeks!
    makeActor(T, 'coworker1', { expr: 'beam', look: 0.35, L: 'up', R: 'thumb', headTilt: 4 * Math.cos(t * 4), blink: blink(f, 10) }, [x0 - 2.45, 0.28, -1.82]),
    makeActor(T, 'coworker2', { expr: 'grin', look: 0.4, L: 'wave', R: 'hold', propR: 'clipboard', blink: blink(f, 11) }, [x0 - 3.15, 0.14, -1.25]),
    // ShopRite clerk Sam & Corner Store cashier Mia cheering!
    makeActor(T, 'refund_clerk', { expr: 'grin', look: -0.3, L: 'wave', R: 'thumb', blink: blink(f, 2) }, [x0 + 0.80, 0.28, -2.02], 0.80),
    makeActor(T, 'cashier', { expr: 'laugh', look: -0.35, L: 'up', R: 'wave', propR: 'slip', blink: blink(f, 6) }, [x0 + 2.95, 0.28, -1.72], 0.82),
    // Press crew + flanking audience (kept clear of giant check & coworkers sign!)
    makeActor(T, 'reporter', { expr: 'smile', look: -0.40, L: 'hip', R: 'holdUp', propR: 'pressmic', headTilt: -3 * Math.sin(t * 3), blink: blink(f, 12) }, [x0 + 2.38, 0.14, 0.72], 0.80),
    makeActor(T, 'cameraman', { expr: 'smugsmile', look: 0.45, L: 'thumb', R: 'hip', blink: blink(f, 13) }, [x0 - 3.35, 0.14, 1.55], 0.80),
    makeActor(T, 'shopper1', { expr: 'beam', look: 0.3, L: 'up', R: 'wave', blink: blink(f, 7) }, [x0 - 2.65, 0.14, 0.25], 0.82),
    makeActor(T, 'line_joker', { expr: 'shock', look: -0.35, L: 'mouth', R: 'up', blink: blink(f, 4) }, [x0 + 3.25, 0.14, -0.08], 0.82),
  ];
};
