// Word-by-word continuous-flight storyboard for "Ang Bayan na Ilang Taon Nang Walang Araw"
// True story: Rjukan, Norway — a valley town with no direct winter sun for ~100 years (late Sep → mid Mar).
// 1928: the Krossobanen cable car was built so townspeople could ride up into the sun.
// 2005-2013: artist Martin Andersen's sun-mirror plan (Solspeilet) — three computer-steered heliostat mirrors
// on the mountain reflect sunlight onto the town square since 30 Oct 2013.
//
// Exports full Blender XF contract:
//   TOTAL, SHOTS, XF, shotAt, camAt(f, sid), dofAt(f, sid), actorsAt(f, T, sid), propsAt(f, sid), moodAt(f, sid).
// 26 shots across 39.90 s (1,197 frames @ 30 FPS CFR) -> avg 1.53 s/shot (all <= 2.2 s), 0 hard cuts (XF=8 dissolves).
// Motion quantised <= 0.02 (Rule #48b). Interior camera keys clamped inside walls (Rule #51).

export const FPS = 30;
export const TOTAL = 1197; // 39.900 s (cuts 0.28 s after final word "bayan." ends @ 39.62 s)
export const XF = 8;

export const SX = {
  valley: 0,
  cablecar: 100,
  kafe: 200,
  classroom: 300,
};

// Shots locked to word onsets in work/words.json
export const SHOTS = [
  // ---- ACT 1: HOOK — RJUKAN TOWN SQUARE IN PERMANENT SHADOW (0.00–6.53 s) ----
  { id: 'h1_swoop',   a: 0,    b: 52,   set: 'valley' },    // "Sa bayang ito sa Norway," (dive down the mountain wall)
  { id: 'h2_noon',    a: 53,   b: 115,  set: 'valley' },    // "kalahating taon walang araw." (noon clock + lantern!)
  { id: 'h3_whip',    a: 116,  b: 160,  set: 'valley' },    // "Kaya nagsabit sila ng salamin" (whip up to mirrors FLASH)
  { id: 'h4_mount',   a: 161,  b: 195,  set: 'valley' },    // "sa bundok!" (beam slams plaza)
  // ---- ACT 2: THE VALLEY (6.53–13.33 s) ----
  { id: 'e1_crane',   a: 196,  b: 238,  set: 'valley' },    // "Kita mo, nakabaon"
  { id: 'e2_bangin',  a: 239,  b: 278,  set: 'valley' },    // "ang Rjukan sa bangin."
  { id: 'e3_100',     a: 279,  b: 315,  set: 'valley' },    // "Isandaang taon," (3D 100 TAON pops from the snow)
  { id: 'e4_sun',     a: 316,  b: 362,  set: 'valley' },    // "tinatakpan ng bundok ang araw" (sun sinks behind ridge)
  { id: 'e5_cold',    a: 363,  b: 399,  set: 'valley' },    // "tuwing taglamig." (shivering in falling snow)
  // ---- ACT 3: KROSSOBANEN CABLE CAR (13.33–17.80 s) ----
  { id: 'c1_cable',   a: 400,  b: 461,  set: 'cablecar' },  // "Nagpagawa pa sila ng cable car..."
  { id: 'c2_rise',    a: 462,  b: 494,  set: 'cablecar' },  // "para lang umakyat"
  { id: 'c3_peek',    a: 495,  b: 533,  set: 'cablecar' },  // "at sumilip sa araw!" (BURST into sunlight)
  // ---- ACT 4: TEKA (17.80–20.53 s) ----
  { id: 't1_teka',    a: 534,  b: 580,  set: 'valley' },    // "Teka... bakit hindi na lang"
  { id: 't2_ibaba',   a: 581,  b: 615,  set: 'valley' },    // "ibaba ang araw?"
  // ---- ACT 5: KAFÉ SOLA — THE PLAN & THE MOCKERY (20.53–26.40 s) ----
  { id: 'm1_plan',    a: 616,  b: 678,  set: 'kafe' },      // "'Yan ang plano ni Martin Andersen."
  { id: 'm2_laugh',   a: 679,  b: 738,  set: 'kafe' },      // "Tinawanan siya: 'Salamin?'"
  { id: 'm3_comb',    a: 739,  b: 791,  set: 'kafe' },      // "Magsusuklay ba ang bundok?" (giant comb on mountain!)
  // ---- ACT 6: CLASSROOM WATCH-GLARE ANALOGY (26.40–30.73 s) ----
  { id: 'x1_watch',   a: 792,  b: 848,  set: 'classroom' }, // "Parang pagtutok ng silaw ng relo"
  { id: 'x2_face',    a: 849,  b: 872,  set: 'classroom' }, // "sa kaklase,"
  { id: 'x3_town',    a: 873,  b: 921,  set: 'classroom' }, // "pero pang-buong bayan."
  // ---- ACT 7: FINALE — THE MIRRORS CATCH THE SUN (30.73–39.90 s, golden) ----
  { id: 'f1_2013',    a: 922,  b: 982,  set: 'valley' },    // "Noong 2013,"
  { id: 'f2_three',   a: 983,  b: 1029, set: 'valley' },    // "tatlong higanteng salamin"
  { id: 'f3_chase',   a: 1030, b: 1076, set: 'valley' },    // "ang humabol sa araw..." (beam follows down)
  { id: 'f4_winter',  a: 1077, b: 1126, set: 'valley' },    // "at sa gitna ng taglamig,"
  { id: 'f5_bask',    a: 1127, b: 1160, set: 'valley' },    // "nagpaaraw"
  { id: 'f6_town',    a: 1161, b: 1196, set: 'valley' },    // "ang buong bayan." (epic crane pullback)
];

const BY_ID = Object.fromEntries(SHOTS.map((s) => [s.id, s]));
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

// ---- Math & easing helpers ----
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (A, B, t) => [lerp(A[0], B[0], t), lerp(A[1], B[1], t), lerp(A[2], B[2], t)];
const q2 = (x) => Math.round(x * 50) / 50;
const qTilt = (x) => Math.round(x);

// Two-speed Ricks easing: fast whip-in (first 34%) -> lively drift (never parks)
const ricksEase = (u) => {
  const x = clamp(u, 0, 1);
  if (x < 0.34) { const k = x / 0.34; return 0.64 * (1 - Math.pow(1 - k, 3)); }
  const k = (x - 0.34) / 0.66;
  return 0.64 + 0.36 * (k + 0.08 * Math.sin(k * Math.PI));
};

const blendArm = (a, b, t) => {
  const ct = q2(clamp(t, 0, 1));
  if (ct <= 0.01) return a;
  if (ct >= 0.99) return b;
  return { a, b, t: ct };
};
const blink = (f, seed) => { const p = (f + seed * 37) % 108; return p >= 103 && p <= 106; };
const flap = (f, active) => (active ? ((Math.floor(f / 3) % 2 === 0) ? 0.8 : 0.2) : 0);
const lookDart = (f, seed, base = 0, amp = 0.38) => q2(clamp(base + amp * Math.sin(Math.floor((f + seed * 11) / 14) * 2.3 + seed), -0.9, 0.9));
const shiver = (f, seed, amp = 0.035) => (Math.floor(f / 2 + seed) % 2 === 0 ? amp : -amp);

// Organic handheld micro-drift + impact shakes
const shake = (f, pos, look, impactF = [], amp = 0.018) => {
  const t = f / 30;
  let dx = Math.sin(t * 4.3) * amp + Math.cos(t * 7.1) * amp * 0.35;
  let dy = Math.cos(t * 3.9) * amp * 0.8 + Math.sin(t * 6.5) * amp * 0.3;
  for (const fi of impactF) {
    const dt = f - fi;
    if (dt >= 0 && dt < 12) { const dec = Math.pow(1 - dt / 12, 2); dx += Math.sin(dt * 2.9) * 0.11 * dec; dy += Math.cos(dt * 3.7) * 0.09 * dec; }
  }
  return { pos: [pos[0] + dx, pos[1] + dy, pos[2]], look: [look[0] + dx * 0.35, look[1] + dy * 0.35, look[2]] };
};

// Interior wall clamping (Rule #51)
const BOUNDS = {
  kafe:      { x: [-4.15, 4.15], y: [0.45, 3.05], z: [-3.15, 3.15] },
  classroom: { x: [-3.85, 3.85], y: [0.45, 3.05], z: [-2.85, 2.95] },
  cablecar:  { x: [-6.0, 6.0],   y: [-2.0, 4.5],  z: [1.75, 7.0] },   // camera always OUTSIDE the gondola front
};
const clampCam = (setName, x0, p) => {
  const b = BOUNDS[setName];
  if (!b) return p;
  return [x0 + clamp(p[0] - x0, b.x[0], b.x[1]), clamp(p[1], b.y[0], b.y[1]), clamp(p[2], b.z[0], b.z[1])];
};

// Cast outfits (matching bayan_walang_araw_cast.js)
const O = {
  martin: { outfit: 'artist_smock', hat: 'beret', top: '#2f7f9e', scarf: '#d8402f', hatCol: '#2a2430', hair: '#5a3b2a', glasses: 'round', goatee: '#5a3b2a' },
  ingrid: { outfit: 'lusekofte', hat: 'headband', hairStyle: 'braids', top: '#1f3a6b', hair: '#e8c25a', hatCol: '#d8402f' },
  ola:    { outfit: 'parka', hat: 'trapper', top: '#c63b2f', hatCol: '#5a3d2b', beard: '#c96a2b' },
  sven:   { outfit: 'cable_uniform', hat: 'peaked_cap', top: '#2f5a45', hatCol: '#26473a', hair: '#f2f0ea', moustache: '#f2f0ea' },
  lars:   { kid: true, outfit: 'sweater_vest', hat: 'mop', top: '#e0a52a', hair: '#f0cf63', pants: '#3b4f7a' },
  astrid: { kid: true, outfit: 'pinafore', hat: 'twinbuns', hairStyle: 'twinbuns', top: '#c2364a', hair: '#3a2419' },
  kari:   { outfit: 'mayor_coat', hat: 'pomhat', top: '#a8743f', hatCol: '#f2f0ea', hair: '#9b5a32' },
};
// Finale sunbathing variants (aviator shades)
O.ola_sun = { ...O.ola, glasses: 'aviator' };
O.kari_sun = { ...O.kari, glasses: 'aviator' };

// Card helper: 600x1000 canvas, soles at (300, 975). s = 0.86 -> adult face centre at y + 1.54 m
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
    draw: ({ g }) => { g.save(); g.translate(300, 975); g.scale(1.12, 1.12); T.rick(g, O[who], cleanOpts); g.restore(); },
    x: pos[0], y: pos[1], z: pos[2], s,
  };
};

// ---- CAMERA TABLE (set-local) [posA, posB, lookA, lookB, fovA, fovB, rollA, rollB, fstop] ----
const MIR = [-14.5, 12.0, -16.0];   // mirror rig centre on the left mountain wall
const CAM = {
  // ACT 1 HOOK — plaza (characters z -2..-3, face y ~1.54; town hall + clock tower at z=-9)
  h1_swoop:  [[-2.4, 7.2, 8.2], [-0.5, 2.05, 3.3], [0.0, 6.0, -9.0], [0.0, 1.75, -2.4], 60, 50, -3.0, 1.6, 5.6],
  h2_noon:   [[1.55, 1.85, 2.5], [-0.35, 1.72, 1.15], [-0.9, 1.65, -2.0], [-1.15, 1.7, -2.0], 48, 42, 1.8, -2.0, 3.6],
  h3_whip:   [[-0.45, 1.75, 1.7], [0.6, 2.2, 3.2], [-1.0, 1.85, -2.0], [MIR[0], MIR[1], MIR[2]], 46, 30, -2.2, 2.8, 6.0],
  h4_mount:  [[0.8, 2.4, 3.9], [2.7, 3.3, 7.6], [-12.5, 10.8, -14.5], [-3.5, 4.6, -10.0], 32, 54, 2.4, -1.6, 8.0],
  // ACT 2 — the valley
  e1_crane:  [[3.6, 9.2, 9.4], [2.0, 4.0, 6.4], [0.0, 3.5, -12.0], [0.0, 1.9, -5.0], 58, 54, -2.0, 1.8, 7.0],
  e2_bangin: [[-3.2, 1.45, 4.3], [2.8, 1.65, 4.7], [0.0, 3.3, -8.0], [0.0, 3.6, -8.0], 60, 58, 1.8, -2.0, 6.0],
  e3_100:    [[0.95, 1.5, 1.6], [0.2, 1.62, 0.65], [0.0, 1.7, -4.2], [0.0, 1.8, -4.2], 52, 46, -2.0, 2.4, 3.8],
  e4_sun:    [[-2.8, 4.2, 6.0], [-1.8, 3.8, 4.8], [6.2, 14.5, -24.0], [5.0, 10.8, -24.0], 58, 52, 2.2, -1.8, 9.0],
  e5_cold:   [[-1.8, 1.7, 2.0], [0.8, 1.8, 1.6], [-0.4, 1.5, -2.3], [0.4, 1.55, -2.3], 48, 44, -2.2, 2.4, 3.6],
  // ACT 3 — cable car (gondola floor y=0, riders at z=-0.45, camera always outside z >= 1.75)
  c1_cable:  [[-3.4, 1.9, 4.25], [1.4, 2.2, 4.55], [0.0, 1.5, -0.45], [0.0, 1.6, -0.45], 58, 52, -2.6, 2.2, 4.6],
  c2_rise:   [[2.2, -0.3, 3.6], [1.1, 0.5, 4.0], [0.0, 2.3, -0.45], [-0.4, 3.2, -3.0], 58, 54, 2.8, -2.0, 5.0],
  c3_peek:   [[1.0, 1.85, 2.5], [0.15, 1.75, 1.85], [0.0, 1.6, -0.45], [0.0, 1.62, -0.45], 48, 40, -2.0, 2.2, 3.4],
  // ACT 4 — teka
  t1_teka:   [[1.7, 1.95, 2.7], [-0.8, 1.85, 1.85], [-0.2, 2.0, -2.4], [-0.2, 2.05, -2.4], 50, 44, 2.0, -2.2, 3.8],
  t2_ibaba:  [[-0.6, 1.35, 1.45], [0.6, 1.6, 2.3], [-0.3, 2.8, -2.6], [-0.2, 1.7, -2.4], 48, 50, -2.4, 2.0, 3.8],
  // ACT 5 — Kafé Sola (table at z=-1.2 top y=0.78; Martin z=-2.05; back wall z=-3.5)
  m1_plan:   [[0.95, 1.55, 0.95], [-0.3, 1.7, 0.55], [0.0, 0.92, -1.2], [-0.05, 1.55, -2.0], 46, 44, 1.8, -2.0, 3.0],
  m2_laugh:  [[2.6, 1.9, 2.4], [-2.2, 1.85, 2.3], [0.4, 1.5, -2.0], [-0.3, 1.5, -2.0], 56, 54, -2.0, 2.2, 4.4],
  m3_comb:   [[1.85, 1.72, 1.25], [0.85, 1.65, 0.95], [1.05, 1.16, -1.35], [1.08, 1.22, -1.4], 50, 44, 2.2, -2.4, 3.6],
  // ACT 6 — classroom (desks z=-1.0; kids z=-1.65; window wall x=-4.2; chalkboard z=-3.2)
  x1_watch:  [[-2.3, 1.45, 1.5], [-1.4, 1.3, 0.85], [-1.0, 1.05, -1.6], [-1.0, 1.1, -1.7], 48, 42, -1.8, 2.2, 3.2],
  x2_face:   [[-0.2, 1.3, 0.8], [0.6, 1.25, 0.6], [1.0, 1.15, -1.7], [1.0, 1.18, -1.7], 42, 38, 2.0, -2.2, 3.0],
  x3_town:   [[0.6, 1.4, 0.8], [0.0, 2.2, 2.85], [0.6, 1.3, -1.8], [0.0, 1.6, -2.6], 44, 58, -2.0, 1.8, 4.6],
  // ACT 7 — finale (mirrors on the left wall, beam into the plaza pool at (0,0,-2.3))
  f1_2013:   [[3.8, 1.55, 4.4], [3.2, 1.65, 4.6], [-4.2, 5.2, -5.5], [-4.8, 6.2, -6.5], 58, 50, 2.0, -1.6, 9.0],
  f2_three:  [[-9.5, 11.8, -10.0], [-10.3, 12.4, -10.8], [-13.5, 12.2, -15.4], [-13.3, 12.1, -15.3], 56, 50, -2.2, 2.0, 5.0],
  f3_chase:  [[-10.8, 11.0, -11.0], [1.6, 4.4, 3.6], [MIR[0] + 1.5, MIR[1] - 1.5, MIR[2] + 1.0], [0.0, 1.2, -2.4], 50, 56, 2.4, -2.0, 7.0],
  f4_winter: [[2.8, 2.6, 3.6], [1.0, 2.0, 2.6], [0.0, 1.0, -2.4], [0.0, 1.4, -2.4], 54, 50, -2.0, 2.2, 4.8],
  f5_bask:   [[1.6, 1.7, 0.65], [0.6, 1.65, 0.45], [0.9, 1.55, -2.1], [0.6, 1.6, -2.1], 42, 40, 2.0, -2.0, 3.2],
  f6_town:   [[0.4, 1.9, 1.6], [1.6, 6.8, 9.8], [0.0, 1.5, -2.3], [-1.6, 4.2, -8.0], 46, 58, -2.0, 1.4, 7.0],
};

// Impact shakes synced to SFX hits
const IMPACTS = [3, 150, 168, 290, 512, 700, 760, 852, 1040, 1080, 1130];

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
  const sh = shake(f, posW, lookW, IMPACTS, S.set === 'cablecar' ? 0.03 : 0.018);
  const sway = S.set === 'cablecar' ? Math.sin(f / 30 * 1.7) * 1.2 : 0;
  return {
    pos: clampCam(S.set, x0, sh.pos),
    look: sh.look,
    fov: lerp(c[4], c[5], e),
    roll: lerp(c[6], c[7], e) + Math.sin(f / 30 * 1.9 + S.a) * 0.55 + sway,
  };
}

export function dofAt(f, sid) {
  const S = sid ? BY_ID[sid] : shotAt(f);
  const C = camAt(f, S.id);
  let dist = Math.hypot(C.pos[0] - C.look[0], C.pos[1] - C.look[1], C.pos[2] - C.look[2]);
  // Shots that look far up at mountains keep the foreground characters in focus instead
  if (['h3_whip', 'h4_mount', 'e4_sun', 'f1_2013'].includes(S.id)) dist = Math.min(dist, 14);
  return { focus: Math.max(0.75, dist), fstop: CAM[S.id][8], cinf: 0, enabled: true };
}

// ---- LIGHTING MOODS (per shot; f_drive applies st.mood) ----
const VALLEY_SHADOW = {
  preset: 'morning_crisp',
  sky_stops: [[0.0, '#e9eef5'], [0.30, '#b9d3ec'], [0.62, '#7aa6d6'], [1.0, '#3d6aa8']],
  sun_elev: 9.0, sun_azim: 180.0, sun_energy: 4.2, sun_color: [1.0, 0.93, 0.80],
  fill_energy: 120.0, fill_color: [0.62, 0.74, 1.0],
  rim_energy: 24.0, exposure: 0.42, practical_scale: 0.9, window_glow_scale: 1.1,
  gi_strength: 0.55, cam_strength: 1.15,
  lift: [0.97, 0.99, 1.04], gain: [0.98, 1.0, 1.04],
  card_lit_mix: 0.14, card_emit_gain: 1.12, card_tint: [1.0, 1.0, 1.0],
};
const VALLEY_GOLD = {
  preset: 'golden_hour',
  sun_elev: 16.5, sun_azim: 132.0, sun_energy: 6.0,
  fill_energy: 60.0, exposure: 0.30, practical_scale: 1.5,
  card_lit_mix: 0.16, card_emit_gain: 1.12, card_tint: [1.0, 0.97, 0.92],
};
const CABLE_SHADOW = { ...VALLEY_SHADOW, sun_elev: 6.0, sun_azim: 200.0, sun_energy: 1.2, exposure: 0.45 };
const CABLE_SUN = {
  preset: 'morning_crisp', sun_elev: 14.0, sun_azim: -150.0, sun_energy: 6.4, sun_color: [1.0, 0.92, 0.74],
  exposure: 0.12, glare_threshold: 1.1, glare_mix: -0.12, card_lit_mix: 0.18, card_emit_gain: 1.1, card_tint: [1.0, 0.98, 0.94],
};
const KAFE = { preset: 'moody_interior', exposure: 0.32, practical_scale: 1.8, card_lit_mix: 0.2, card_emit_gain: 1.12, card_tint: [1.0, 0.98, 0.95] };
const CLASS = {
  preset: 'morning_crisp', sun_elev: 24.0, sun_azim: -78.0, sun_energy: 5.2, sun_color: [1.0, 0.93, 0.80],
  fill_energy: 55.0, exposure: 0.22, card_lit_mix: 0.16, card_emit_gain: 1.12, card_tint: [1.0, 1.0, 1.0],
};
export function moodAt(f, sid) {
  const S = sid ? BY_ID[sid] : shotAt(f);
  if (S.set === 'kafe') return KAFE;
  if (S.set === 'classroom') return CLASS;
  if (S.set === 'cablecar') return S.id === 'c3_peek' ? CABLE_SUN : CABLE_SHADOW;
  return S.id.startsWith('f') ? VALLEY_GOLD : VALLEY_SHADOW;
}

// ---- PER-FRAME 3D PROPS / FX (set-local) ----
export function propsAt(f, sid) {
  const S = sid ? BY_ID[sid] : shotAt(f);
  const u = clamp((f - S.a) / Math.max(1, S.b - S.a), 0, 1);
  const t = f / 30;
  const HIDE = [0, -40, 0, 0, 0, 0, 0];

  if (S.set === 'valley') {
    const out = {
      v_hundred: HIDE, v_sun: HIDE, v_qmark: HIDE,
      v_beam: 0.0, v_pool: 0.0, v_flash: 0.35, v_mirror: 0.0, v_snow: 0.55, v_lamps: 1.0,
    };
    if (S.id === 'h2_noon') { out.v_lamps = f < 70 ? 0.0 : 1.0; out.v_snow = 0.7; }  // streetlamps CLICK ON at noon
    if (S.id === 'h1_swoop') out.v_lamps = 0.0;
    if (S.id === 'h3_whip') { out.v_flash = 0.4 + 2.6 * clamp((u - 0.55) / 0.3, 0, 1); out.v_mirror = 0.3 * Math.sin(t * 2); }
    if (S.id === 'h4_mount') { out.v_flash = 2.4; out.v_beam = clamp(u * 2.2, 0, 1); out.v_pool = clamp((u - 0.3) * 2.0, 0, 1) * 0.8; }
    if (S.id === 'e3_100') {
      const pop = clamp(u * 2.4, 0, 1);
      const sc = pop < 1 ? pop * 1.15 : 1.0 + 0.04 * Math.sin(t * 9);
      out.v_hundred = [0, 0.05 + 1.25 * Math.sin(Math.min(1, pop) * Math.PI * 0.5), -4.2, 0, Math.sin(t * 2.4) * 0.18, 0, Math.max(0.02, sc)];
    }
    if (S.id === 'e4_sun' || S.id === 'e5_cold') {
      // Huge low sun sinks behind the right snowy mountain ridge cleanly past the town hall
      const k = S.id === 'e4_sun' ? u : 1;
      out.v_sun = [23.0 - 2.0 * k, 41.0 - 16.0 * k, -62.0, 0, 0, 0, 1.45];
      out.v_snow = S.id === 'e5_cold' ? 1.4 : 0.8;
    }
    if (S.id === 't1_teka' || S.id === 't2_ibaba') {
      const qs = S.id === 't1_teka' ? clamp(u * 2.4, 0.05, 1) : 1;
      out.v_qmark = [-0.2, 2.95 + Math.sin(t * 4.2) * 0.08, -2.35, 0, Math.sin(t * 2.6) * 0.5, Math.cos(t * 2.1) * 0.06, qs * 0.62];
      if (S.id === 't2_ibaba') out.v_qmark[6] = 0.62 * (1 - clamp((u - 0.55) * 2.5, 0, 0.95));
    }
    if (S.id.startsWith('f')) {
      out.v_snow = 0.35;
      out.v_lamps = 1.0;
      const track = { f1_2013: 0.15 * u, f2_three: 0.15 + 0.6 * u, f3_chase: 0.75 + 0.25 * u }[S.id];
      out.v_mirror = track != null ? track : 1.0;
      out.v_flash = S.id === 'f1_2013' ? 0.5 + 1.0 * u : 2.6;
      out.v_beam = S.id === 'f1_2013' || S.id === 'f2_three' ? 0.0 : (S.id === 'f3_chase' ? clamp((u - 0.15) * 2.2, 0, 1) : 1.0);
      out.v_pool = S.id === 'f3_chase' ? clamp((u - 0.55) * 2.2, 0, 1) * 0.6
        : S.id === 'f4_winter' ? 0.6 + 0.4 * clamp(u * 1.6, 0, 1) : (S.id === 'f1_2013' || S.id === 'f2_three' ? 0 : 1.0);
    }
    return out;
  }

  if (S.set === 'cablecar') {
    return { c_rise: t, c_sun: S.id === 'c3_peek' ? clamp(u * 2.0, 0, 1) : 0.0 };
  }

  if (S.set === 'kafe') {
    const out = { k_comb: HIDE, k_bp: [0, 0.795, -1.36, 0, 0, 0, 1.0], k_fire: 1.0 };
    if (S.id === 'm1_plan') out.k_bp = [0, 0.795, -1.36, 0, 0.0, 0, lerp(0.35, 1.0, clamp(u * 2.2, 0, 1))];
    if (S.id === 'm3_comb') {
      // Giant pink comb sweeps across the little snowy mountain model on the table
      const sw = Math.sin(u * Math.PI * 3.0);
      out.k_comb = [0.85 + sw * 0.32, 1.12 + Math.abs(Math.cos(u * Math.PI * 3)) * 0.05, -1.05, 0, 0.0, 0.12 * sw, 1.0];
    }
    return out;
  }

  if (S.set === 'classroom') {
    // Glare spot: travels from Lars's watch to Astrid's cheek, then onto the chalkboard sun icon
    let gl;
    if (S.id === 'x1_watch') gl = [lerp(-0.62, 0.25, u) + Math.sin(t * 9) * 0.06, 1.05 + Math.sin(t * 7) * 0.08, -1.45, 0, 0, 0, 0.8 + 0.1 * Math.sin(t * 12)];
    else if (S.id === 'x2_face') gl = [0.86 + Math.sin(t * 10) * 0.025, 1.13 + Math.cos(t * 9) * 0.025, -1.52, 0, 0, 0, 0.9 + 0.08 * Math.sin(t * 14)];
    else gl = [lerp(0.86, -0.78, u), lerp(1.13, 1.72, u), lerp(-1.52, -3.05, u), 0, 0, 0, lerp(0.9, 1.85, u)];
    return { x_glint: gl, x_shaft: 1.0 };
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

  if (S.set === 'valley') {
    const fin = S.id.startsWith('f');
    // ---- FINALE ----
    if (fin) {
      if (S.id === 'f2_three' || S.id === 'f3_chase') {
        // Martin on the mirror ledge beside his three heliostats
        const cheer = S.id === 'f3_chase' && u > 0.35;
        return [
          makeActor(T, 'martin', {
            expr: cheer ? 'beam' : 'grin', look: lookDart(f, 1, 0.3, 0.3),
            L: cheer ? 'up' : 'hip', R: cheer ? 'wave' : blendArm('holdUp', 'point', 0.5 + 0.5 * Math.sin(t * 3)),
            propR: cheer ? null : 'blueprint', headTilt: 5 * Math.sin(t * 3), blink: blink(f, 1),
            squash: cheer ? 0.05 * Math.abs(Math.sin(t * 8)) : 0,
          }, [x0 - 12.55 + sw(1, 0.02), 11.2, -14.35]),
        ];
      }
      if (S.id === 'f1_2013') {
        return [
          makeActor(T, 'kari', { expr: 'think', look: -0.7, L: 'hold', propL: 'mug', R: 'chin', headTilt: -6, blink: blink(f, 2) }, [x0 + 1.85, 0, 0.75]),
          makeActor(T, 'ola', { expr: 'neutral', look: -0.7, L: 'cross', R: 'cross', headTilt: -4 + shiver(f, 1, 2), blink: blink(f, 3) }, [x0 + 0.65, 0, 0.2]),
          makeActor(T, 'ingrid', { expr: 'nervous', look: -0.7, L: 'hold', propL: 'lantern', R: 'cross', headTilt: 5, blink: blink(f, 4) }, [x0 - 0.4, 0, -0.9]),
        ];
      }
      // f4-f6: everyone steps into the golden pool and basks
      const bask = S.id !== 'f4_winter' || u > 0.4;
      return [
        makeActor(T, bask ? 'ola_sun' : 'ola', {
          expr: bask ? 'beam' : 'shock', look: 0.1, L: bask ? 'up' : 'mouth', R: bask ? 'wave' : 'up',
          headTilt: bask ? -8 + 4 * Math.sin(t * 2) : 4, blink: blink(f, 3), squash: S.id === 'f5_bask' ? 0.04 * Math.abs(Math.sin(t * 5)) : 0,
        }, [x0 + 0.75 + sw(3, 0.02), 0, -2.15]),
        makeActor(T, bask ? 'kari_sun' : 'kari', {
          expr: bask ? 'laugh' : 'shock', look: -0.3, L: 'hold', propL: 'mug', R: bask ? 'wave' : 'mouth',
          headTilt: 6 * Math.sin(t * 4), blink: blink(f, 2),
        }, [x0 - 0.65 + sw(2, 0.02), 0, -2.35]),
        makeActor(T, 'ingrid', {
          expr: bask ? 'smugsmile' : 'shock', look: 0.3, L: bask ? 'up' : 'hold', propL: bask ? null : 'lantern', R: 'up',
          headTilt: -5 * Math.sin(t * 3.2), blink: blink(f, 4),
        }, [x0 - 1.85 + sw(4, 0.02), 0, -2.75]),
        makeActor(T, 'sven', {
          expr: bask ? 'beam' : 'neutral', look: -0.4, L: 'hip', R: bask ? 'thumb' : 'hold', propR: bask ? null : 'shovel',
          headTilt: 4 * Math.cos(t * 3), blink: blink(f, 5),
        }, [x0 + 1.95 + sw(5, 0.02), 0, -2.9]),
        makeActor(T, 'lars', { expr: 'grin', look: 0.4, L: 'up', R: 'up', squash: 0.05 * Math.abs(Math.sin(t * 7)), blink: blink(f, 6) }, [x0 - 0.05, 0, -3.25]),
        makeActor(T, 'astrid', { expr: 'beam', look: -0.4, L: 'wave', R: 'up', blink: blink(f, 7) }, [x0 + 1.15, 0, -3.45]),
      ];
    }

    // ---- TEKA (Martin's idea) ----
    if (S.id === 't1_teka' || S.id === 't2_ibaba') {
      const ib = S.id === 't2_ibaba';
      return [
        makeActor(T, 'martin', {
          expr: ib ? (u > 0.5 ? 'beam' : 'grin') : 'think', look: ib ? 0 : lookDart(f, 1, 0.2, 0.35),
          L: ib ? 'hip' : 'chin', R: ib ? blendArm('up', 'hold', clamp(u * 1.6, 0, 1)) : 'hip',
          propR: ib && u > 0.6 ? 'handmirror' : null,
          headTilt: ib ? 4 * Math.sin(t * 5) : -8 + 4 * Math.sin(t * 2.2), blink: blink(f, 1),
          squash: ib && u > 0.55 && u < 0.7 ? 0.06 : 0,
        }, [x0 - 0.2 + sw(1, 0.02), 0, -2.4]),
        makeActor(T, 'ingrid', {
          expr: ib ? 'shock' : 'think', look: 0.5, L: 'hold', propL: 'lantern', R: ib ? 'mouth' : 'chin',
          headTilt: 6 * Math.sin(t * 2.6), blink: blink(f, 4),
        }, [x0 - 1.55 + sw(4, 0.02), 0, -2.25]),
        makeActor(T, 'ola', {
          expr: ib ? 'bored' : 'nervous', look: -0.5, L: 'cross', R: 'cross', headTilt: shiver(f, 2, 3), blink: blink(f, 3),
        }, [x0 + 1.4 + sw(3, 0.02), 0, -2.3]),
      ];
    }

    // ---- HOOK + VALLEY ACT ----
    const lookUp = S.id === 'h3_whip' || S.id === 'h4_mount' || S.id === 'e4_sun';
    const cold = S.id === 'e5_cold' || S.id === 'h2_noon' || S.id === 'h1_swoop';
    const hook4 = S.id === 'h4_mount';
    const sh = (seed) => (cold ? shiver(f, seed, 0.02) : 0);
    return [
      makeActor(T, 'ingrid', {
        expr: hook4 ? 'beam' : (lookUp ? 'shock' : (cold ? 'nervous' : 'neutral')),
        look: lookUp ? -0.7 : lookDart(f, 4, 0.2, 0.3),
        L: 'hold', propL: 'lantern', R: hook4 ? 'point' : (cold ? 'cross' : 'hip'),
        headTilt: lookUp ? -8 : (cold ? shiver(f, 1, 3) : 4 * Math.sin(t * 2.5)), blink: blink(f, 4),
      }, [x0 - 1.25 + sw(4, 0.02) + sh(1), 0, -2.0]),
      makeActor(T, 'ola', {
        expr: hook4 ? 'shock' : (S.id === 'e3_100' ? 'bored' : (cold ? 'nervous' : (lookUp ? 'shock' : 'stern'))),
        look: lookUp ? -0.8 : -0.4, L: hook4 ? 'up' : 'cross', R: hook4 ? 'mouth' : 'cross',
        headTilt: cold ? shiver(f, 2, 3) : -5 * Math.sin(t * 2), blink: blink(f, 3),
      }, [x0 + 1.15 + sw(3, 0.02) + sh(2), 0, -2.2]),
      makeActor(T, 'sven', {
        expr: S.id === 'e3_100' ? 'sleepy' : (lookUp ? 'shock' : 'bored'), look: lookUp ? -0.6 : 0.3,
        L: 'hold', R: blendArm('hold', 'holdUp', 0.5 + 0.5 * Math.sin(t * 6)), propR: 'shovel',
        headTilt: 3 * Math.sin(t * 6), blink: blink(f, 5),
      }, [x0 + 0.05 + sw(5, 0.02), 0, -2.95]),
      makeActor(T, 'kari', {
        expr: lookUp ? 'shock' : (cold ? 'nervous' : 'think'), look: lookUp ? -0.7 : -0.3,
        L: 'hold', propL: 'mug', R: lookUp ? 'point' : 'chin', headTilt: cold ? shiver(f, 3, 3) : 5 * Math.sin(t * 2.2), blink: blink(f, 2),
      }, [x0 + 2.35 + sw(2, 0.02) + sh(3), 0, -2.75]),
    ];
  }

  if (S.set === 'cablecar') {
    const sun = S.id === 'c3_peek';
    const rise = S.id === 'c2_rise';
    return [
      makeActor(T, 'sven', {
        expr: sun ? 'beam' : 'smugsmile', look: 0.4, L: 'hip', R: sun ? 'thumb' : blendArm('hold', 'point', 0.5 + 0.5 * Math.sin(t * 3)),
        propR: sun ? null : 'ticket', headTilt: 4 * Math.sin(t * 2.4), blink: blink(f, 5),
      }, [x0 - 1.0 + sw(5, 0.015), 0, -0.55]),
      makeActor(T, 'ingrid', {
        expr: sun ? 'smugsmile' : (rise ? 'nervous' : 'grin'), look: sun ? 0.2 : lookDart(f, 4, 0.0, 0.4),
        L: sun ? 'up' : 'hold', propL: sun ? null : 'lantern', R: sun ? 'wave' : 'chin', headTilt: sun ? -10 : 5 * Math.sin(t * 3), blink: blink(f, 4),
      }, [x0 - 0.05 + sw(4, 0.015), 0, -0.45]),
      makeActor(T, 'ola', {
        expr: sun ? 'beam' : (rise ? 'shock' : 'neutral'), look: -0.3, L: sun ? 'up' : 'cross', R: sun ? 'up' : 'cross',
        headTilt: sun ? -8 + 3 * Math.sin(t * 4) : shiver(f, 2, 3), blink: blink(f, 3), squash: sun ? 0.05 * Math.abs(Math.sin(t * 7)) : 0,
      }, [x0 + 0.95 + sw(3, 0.015), 0, -0.5]),
      makeActor(T, 'kari', {
        expr: sun ? 'laugh' : 'think', look: -0.5, L: 'hold', propL: 'mug', R: sun ? 'wave' : 'chin', headTilt: 5 * Math.sin(t * 3.4), blink: blink(f, 2),
      }, [x0 + 0.45, 0, -0.95], 0.84),
    ];
  }

  if (S.set === 'kafe') {
    const laughing = S.id === 'm2_laugh' || S.id === 'm3_comb';
    const plan = S.id === 'm1_plan';
    return [
      makeActor(T, 'martin', {
        expr: plan ? (u < 0.5 ? 'grin' : 'beam') : 'stern', look: plan ? 0.0 : 0.4,
        L: plan ? 'point' : 'cross', R: plan ? blendArm('holdUp', 'point', 0.5 + 0.5 * Math.sin(t * 4)) : 'cross', propR: plan ? 'handmirror' : null,
        talk: flap(f, plan), headTilt: plan ? 4 * Math.sin(t * 4) : -4, blink: blink(f, 1),
      }, [x0 - 0.05 + sw(1, 0.02), 0, -2.05]),
      makeActor(T, 'ola', {
        expr: laughing ? (S.id === 'm3_comb' ? 'smirk' : 'laugh') : 'bored', look: -0.5,
        L: S.id === 'm3_comb' ? 'holdUp' : 'hip', propL: S.id === 'm3_comb' ? 'handmirror' : null,
        R: S.id === 'm3_comb' ? blendArm('holdUp', 'chin', 0.5 + 0.5 * Math.sin(t * 9)) : (laughing ? 'point' : 'hold'),
        propR: S.id === 'm3_comb' ? 'comb' : (laughing ? null : 'mug'), talk: flap(f, S.id === 'm3_comb'),
        headTilt: laughing ? -7 + 6 * Math.sin(t * 8) : 0, blink: blink(f, 3), squash: S.id === 'm2_laugh' ? 0.05 * Math.abs(Math.sin(t * 8)) : 0,
      }, [x0 + 1.35 + sw(3, 0.02), 0, -1.85]),
      makeActor(T, 'kari', {
        expr: laughing ? 'laugh' : 'think', look: 0.5, L: 'hold', propL: 'mug', R: laughing ? 'mouth' : 'chin',
        headTilt: laughing ? 6 * Math.cos(t * 7.5) : 3, blink: blink(f, 2),
      }, [x0 - 1.45 + sw(2, 0.02), 0, -2.2]),
      makeActor(T, 'sven', {
        expr: laughing ? 'laugh' : 'smugsmile', look: -0.6, L: 'hip', R: laughing ? 'point' : 'hold', propR: laughing ? null : 'mug',
        headTilt: -5 * Math.sin(t * 7), blink: blink(f, 5), squash: laughing ? 0.04 * Math.abs(Math.sin(t * 9)) : 0,
      }, [x0 + 2.55, 0, -2.55]),
      makeActor(T, 'ingrid', {
        expr: laughing ? 'laugh' : 'smile', look: 0.6, L: 'hold', propL: 'mug', R: laughing ? 'point' : 'hip',
        headTilt: 5 * Math.sin(t * 6), blink: blink(f, 4),
      }, [x0 - 2.55, 0, -2.45]),
    ];
  }

  if (S.set === 'classroom') {
    const face = S.id === 'x2_face' || S.id === 'x3_town';
    return [
      makeActor(T, 'lars', {
        expr: face ? 'laugh' : 'smirk', look: 0.6, L: 'hang', R: blendArm('holdUp', 'point', 0.5 + 0.5 * Math.sin(t * 6)), propR: 'watch',
        headTilt: 5 * Math.sin(t * 3), blink: blink(f, 6), squash: face ? 0.04 * Math.abs(Math.sin(t * 8)) : 0,
      }, [x0 - 1.0 + sw(6, 0.015), 0, -1.65]),
      makeActor(T, 'astrid', {
        expr: face ? (S.id === 'x3_town' ? 'shock' : 'sleepy') : 'neutral', look: face ? 0 : -0.3,
        L: face ? 'up' : 'hang', R: face ? 'mouth' : 'chin', headTilt: face ? -10 + 4 * Math.sin(t * 9) : 3, blink: blink(f, 7),
      }, [x0 + 1.0 + sw(7, 0.015), 0, -1.65]),
      makeActor(T, 'kari', {
        // the mayor visiting as guest teacher at the chalkboard
        expr: S.id === 'x3_town' ? 'shock' : 'stern', look: -0.4, L: 'hold', propL: 'mug', R: S.id === 'x3_town' ? 'up' : 'point',
        headTilt: 4 * Math.sin(t * 2.5), blink: blink(f, 2),
      }, [x0 + 2.6, 0, -2.65]),
    ];
  }
  return [];
}
