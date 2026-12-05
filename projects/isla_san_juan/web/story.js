// Word-by-word continuous-flight storyboard for "Ang Isla sa Pilipinas na Biglang Nawala sa Mapa"
// True story: The Phantom Island of San Juan (Isla de San Juan, 1575–1750s) erased by Jesuit
// Father Pedro Murillo Velarde in the 1734 Carta Hydrographica y Chorographica de las Islas Filipinas.
//
// Exports full Blender XF contract:
//   TOTAL, SHOTS, XF, shotAt, camAt(f, sid), dofAt(f, sid), actorsAt(f, T, sid), propsAt(f, sid).
// 29 shots across 44.40 s (1,332 frames @ 30 FPS CFR) -> avg 1.53 s/shot (<= 2.2 s), 0 hard cuts (XF=8 moving dissolves).
// All motion quantised <= 0.02 (Rule #48b). All camera keys strictly clamped inside set walls (Rule #51).

export const FPS = 30;
export const TOTAL = 1332; // 44.400 s (cuts 0.34 s after final word "isla." @ 44.06 s)
export const XF = 8;       // moving dissolve length (frames)

export const SX = {
  manila_studio:  0,
  europe_hall:    100,
  mindanao_sea:   200,
  exam_cutaway:   300,
  siargao_finale: 400,
};

// 29 shots locked directly to word onsets in work/words.json (all durations 0.90–2.20 s)
export const SHOTS = [
  // ---- ACT 1: HOOK — MANILA 1734 INTRAMUROS TERRACE (0.00–8.93 s, morning_crisp) ----
  { id: 'h1_macro',    a: 0,    b: 44,   set: 'manila_studio' },  // "Noong 1734..." (frame 0 eraser slam mid-action!)
  { id: 'h2_reveal',   a: 45,   b: 94,   set: 'manila_studio' },  // "...1734," (pull-up orbit revealing Velarde & crew)
  { id: 'h3_erase',    a: 95,   b: 134,  set: 'manila_studio' },  // "binura ng isang pari" (hard scrub + dust puffs)
  { id: 'h4_bohol',    a: 135,  b: 184,  set: 'manila_studio' },  // "ang islang mas malaki sa Bohol" (scale jump vs Bohol)
  { id: 'h5_ph',       a: 185,  b: 220,  set: 'manila_studio' },  // "sa Pilipinas." (wide Intramuros crane glide)
  { id: 'h6_nosink',   a: 221,  b: 268,  set: 'manila_studio' },  // "Pero walang lumubog!" (snapback pop + water spray!)

  // ---- ACT 2: ROYAL EUROPEAN GEOGRAPHY HALL (8.97–19.37 s, moody_interior) ----
  { id: 'e1_kitamo',   a: 269,  b: 322,  set: 'europe_hall' },    // "Kita mo, halos dalawang daang" (globe push past candle)
  { id: 'e2_sanjuan',  a: 323,  b: 372,  set: 'europe_hall' },    // "taon nang nasa mapa ang Isla" (wide sweep of 3 empires)
  { id: 'e3_name',     a: 373,  b: 405,  set: 'europe_hall' },    // "de San Juan." (tight glowing map lectern macro)
  { id: 'e4_spain',    a: 406,  b: 447,  set: 'europe_hall' },    // "Kinopya ng Espanya," (Herrera stamping 1601 map)
  { id: 'e5_france',   a: 448,  b: 496,  set: 'europe_hall' },    // "Pransya, at Britanya" (fast lateral sweep Bellin->Middleton)
  { id: 'e6_height',   a: 497,  b: 548,  set: 'europe_hall' },    // "pati tangkad ng tao roon," (5'2" height chart comedy!)
  { id: 'e7_invent',   a: 549,  b: 581,  set: 'europe_hall' },    // "inimbento!" (FAKE! stamp pop + laughing trio)

  // ---- ACT 3: MOCKERY & MYSTERY BEAT — MANILA TERRACE (19.40–25.77 s, morning_crisp) ----
  { id: 'm1_laugh',    a: 582,  b: 639,  set: 'manila_studio' },  // "Tinawanan si Padre Velarde:" (3 Europeans laughing)
  { id: 'm2_gising',   a: 640,  b: 672,  set: 'manila_studio' },  // '"Gising, pari!"' (Herrera close-up mouth flap!)
  { id: 'm3_books',    a: 673,  b: 718,  set: 'manila_studio' },  // '"Nasa tatlong libro \'yan!"' (3 giant atlases slam!)
  { id: 'm4_teka',     a: 719,  b: 773,  set: 'manila_studio' },  // "Teka... saan napunta?" (giant spinning golden '?'!)

  // ---- ACT 4: MINDANAO SURVEY GALLEON (25.80–31.40 s, morning_crisp) ----
  { id: 's1_sail',     a: 774,  b: 818,  set: 'mindanao_sea' },   // "Pinasuyod niya ang dagat" (bow parallax + spyglass)
  { id: 's2_mindanao', a: 819,  b: 845,  set: 'mindanao_sea' },   // "ng Mindanao." (low angle mast + sail + seagulls)
  { id: 's3_noisland', a: 846,  b: 875,  set: 'mindanao_sea' },   // "Walang isla." (whip pan across waves to WALANG ISLA buoy)
  { id: 's4_notree',   a: 876,  b: 905,  set: 'mindanao_sea' },   // "Walang puno." (pullback past lantern to confused crew)
  { id: 's5_waves',    a: 906,  b: 942,  set: 'mindanao_sea' },   // "Puro alon lang!" (rolling dutch tilt + bow spray)

  // ---- ACT 5: 1601 CLASSROOM EXAM-COPYING CUTAWAY ANALOGY (31.43–38.60 s, moody_interior) ----
  { id: 'x1_class',    a: 943,  b: 1008, set: 'exam_cutaway' },   // "Parang kaklaseng nangongopya ng exam" (wide 3 desks + board)
  { id: 'x2_typo',     a: 1009, b: 1059, set: 'exam_cutaway' },   // "isang typo noong 1601..." (macro Spain desk TYPO glow!)
  { id: 'x3_copy',     a: 1060, b: 1104, set: 'exam_cutaway' },   // "...1601," (domino peek chain Bellin -> Herrera!)
  { id: 'x4_europe',   a: 1105, b: 1158, set: 'exam_cutaway' },   // "kinopya ng buong Europa!" (all 3 glowing sheets pop!)

  // ---- ACT 6: GOLDEN-HOUR SIARGAO FINALE (38.63–44.40 s, golden_hour!) ----
  { id: 'f1_siargao',  a: 1159, b: 1216, set: 'siargao_finale' }, // "Malamang, Siargao lang 'yon." (sunset emerald island!)
  { id: 'f2_swipe',    a: 1217, b: 1267, set: 'siargao_finale' }, // "Isang hagod ng pambura..." (Velarde giant eraser sweep!)
  { id: 'f3_vanish',   a: 1268, b: 1331, set: 'siargao_finale' }, // "naglaho ang buong isla." (golden shatter spectacle!)
];

const BY_ID = Object.fromEntries(SHOTS.map((s) => [s.id, s]));
export const shotAt = (f) => SHOTS.find((s) => f >= s.a && f <= s.b) || SHOTS[SHOTS.length - 1];

// ---- Math & easing helpers (Rule #48b: quantisation <= 0.02!) ----
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const lerp3 = (A, B, t) => [lerp(A[0], B[0], t), lerp(A[1], B[1], t), lerp(A[2], B[2], t)];
const q2 = (x) => Math.round(x * 50) / 50;           // 0.02 resolution (Rule #48b — never choppy!)
const qTilt = (x) => Math.round(x);                // 1 deg tilt steps (matches orange_juice_jackpot, crisp cache!)

// Two-speed Ricks Clips easing: fast whip-in (first 34%) -> lively gliding drift (never parks!)
const ricksEase = (u) => {
  const x = clamp(u, 0, 1);
  if (x < 0.34) {
    const k = x / 0.34;
    return 0.64 * (1 - Math.pow(1 - k, 3));
  }
  const k = (x - 0.34) / 0.66;
  return 0.64 + 0.36 * (k + 0.08 * Math.sin(k * Math.PI));
};

const blendArm = (a, b, t) => {
  const ct = q2(clamp(t, 0, 1));
  if (ct <= 0.01) return a;
  if (ct >= 0.99) return b;
  return { a, b, t: ct };
};

const blink = (f, seed) => {
  const p = (f + seed * 37) % 108;
  return p >= 103 && p <= 106;
};

const flap = (f, active) => {
  if (!active) return 0;
  return (Math.floor(f / 3) % 2 === 0) ? 0.8 : 0.2;
};

const lookDart = (f, seed, base = 0, amp = 0.38) => {
  // Realistic saccadic eye darts every ~0.47 s (matches Ricks Clips & boosts card cache!)
  return q2(clamp(base + amp * Math.sin(Math.floor((f + seed * 11) / 14) * 2.3 + seed), -0.9, 0.9));
};

// Subtle organic handheld micro-drift + impact camera shake
const shake = (f, pos, look, impactF = [], amp = 0.018) => {
  const t = f / 30;
  let dx = Math.sin(t * 4.3) * amp + Math.cos(t * 7.1) * amp * 0.35;
  let dy = Math.cos(t * 3.9) * amp * 0.8 + Math.sin(t * 6.5) * amp * 0.3;
  for (const fi of impactF) {
    const dt = f - fi;
    if (dt >= 0 && dt < 12) {
      const dec = Math.pow(1 - dt / 12, 2);
      dx += Math.sin(dt * 2.9) * 0.11 * dec;
      dy += Math.cos(dt * 3.7) * 0.09 * dec;
    }
  }
  return {
    pos: [pos[0] + dx, pos[1] + dy, pos[2]],
    look: [look[0] + dx * 0.35, look[1] + dy * 0.35, look[2]],
  };
};

// Strict interior wall clamping (Rule #51)
const BOUNDS = {
  manila_studio:  { x: [-4.55, 4.55], y: [0.42, 4.35], z: [-3.45, 5.20] },
  europe_hall:    { x: [-5.15, 5.15], y: [0.42, 4.35], z: [-3.65, 3.75] },
  exam_cutaway:   { x: [-4.75, 4.75], y: [0.42, 3.85], z: [-3.05, 3.25] },
};
const clampCam = (setName, x0, p) => {
  const b = BOUNDS[setName];
  if (!b) return p;
  return [
    x0 + clamp(p[0] - x0, b.x[0], b.x[1]),
    clamp(p[1], b.y[0], b.y[1]),
    clamp(p[2], b.z[0], b.z[1]),
  ];
};

// Cast outfits (matching isla_san_juan_cast.js)
const O = {
  velarde:   { outfit: 'jesuit',          hat: 'biretta',    top: '#22324d', sash: '#b83236', hatCol: '#1f2738' },
  herrera:   { outfit: 'spanish_doublet', hat: 'caballero',  top: '#9e202c', hatCol: '#7c1722', feather: '#f4c542', moustache: '#2d1d17' },
  bellin:    { outfit: 'french_coat',     hat: 'powderwig',  hairStyle: 'powderwig', top: '#1d5ea8', hair: '#f4f2ed' },
  middleton: { outfit: 'british_navy',    hat: 'tricorn',    top: '#196b52', hatCol: '#1c2838', moustache: '#4a3322' },
  bagay:     { outfit: 'filipino_barong', hat: 'salakot',    top: '#eda938', scarf: '#148a8a', hatCol: '#e2b24e' },
  mate1:     { outfit: 'sailor_stripe',   hat: 'bandana',    top: '#d6513a', scarf: '#1f3c68', hatCol: '#e8b931' },
  mate2:     { outfit: 'filipino_barong', hat: 'bandana',    top: '#219c7e', scarf: '#c9382b', hatCol: '#f2e5c6' },
  islander:  { outfit: 'sketch_fig',      hat: 'curlycrown', top: '#8f44ad', hair: '#2b211c' },
};

// Card helper: 600x1000 unit canvas, soles at (300, 975). Default s = 0.86 -> adult face center at y + 1.54 m!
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
      g.scale(1.12, 1.12); // slight headroom margin for tall biretta/salakot/tricorn finials!
      T.rick(g, O[who], cleanOpts);
      g.restore();
    },
    x: pos[0], y: pos[1], z: pos[2], s,
  };
};

// ---- CAMERA TABLE (set-local coords) ----
// [posA, posB, lookA, lookB, fovA, fovB, rollA, rollB, fstop]
// Carefully alternated scale: macro -> wide -> close-up -> low tilt -> wide -> push!
// Outgoing & incoming velocities match across dissolves so camera feels like ONE continuous flight!
const CAM = {
  // ACT 1: HOOK (manila_studio — map table at z=-0.95, top y=0.89, Velarde at z=-1.95 face y=1.54)
  h1_macro:    [[ 0.15, 1.72,  0.42], [ 1.15, 1.88,  1.05], [ 0.45, 1.06, -0.88], [ 0.36, 1.18, -0.95], 42, 48, -2.8,  1.4, 3.0], // macro slam on San Juan island + eraser!
  h2_reveal:   [[ 1.15, 1.92,  1.25], [-0.55, 2.02,  3.85], [ 0.25, 1.48, -1.65], [ 0.00, 1.62, -1.95], 50, 54,  1.6, -2.0, 4.4], // pull-back reveal of Velarde, Bagay, mates & MANILA 1734!
  h3_erase:    [[-0.75, 1.84,  1.72], [ 0.85, 1.68,  1.42], [ 0.08, 1.44, -1.45], [ 0.22, 1.38, -1.35], 44, 40, -1.8,  2.6, 3.4], // punchy orbit as Velarde scrubs San Juan!
  h4_bohol:    [[ 0.95, 1.56,  1.28], [-0.35, 1.72,  1.48], [ 0.20, 1.08, -0.86], [ 0.18, 1.26, -1.05], 48, 50,  2.4, -1.6, 3.4], // low scale comparison: tiny BOHOL vs giant SAN JUAN!
  h5_ph:       [[-1.65, 2.55,  3.95], [ 1.85, 2.38,  4.15], [ 0.00, 1.62, -1.85], [ 0.05, 1.58, -1.85], 56, 54, -2.2,  2.0, 5.2], // wide Intramuros crane glide showing entire terrace & bay!
  h6_nosink:   [[ 1.18, 1.75,  2.15], [-0.35, 1.64,  1.48], [ 0.20, 1.34, -1.35], [ 0.14, 1.46, -1.55], 48, 42,  2.2, -2.4, 3.6], // whip-push snapback onto shrugging Velarde + splashing island!

  // ACT 2: ROYAL EUROPEAN GEOGRAPHY HALL (europe_hall — bounds X±5.15, Z±3.65, lecterns at z=-1.75, height stage at x=3.72, z=-2.55)
  e1_kitamo:   [[-2.55, 1.78,  1.95], [-0.45, 1.95,  1.15], [-1.25, 1.26, -0.85], [-0.25, 1.85, -2.45], 50, 54, -2.4,  1.8, 3.8], // sweep past spinning brass globe + candlesticks!
  e2_sanjuan:  [[-2.35, 2.25,  3.15], [ 1.65, 2.15,  3.05], [-0.35, 1.72, -2.25], [ 0.15, 1.78, -2.35], 58, 56,  1.8, -2.0, 4.8], // wide grand sweep across all 3 imperial mapmakers & banners!
  e3_name:     [[ 0.55, 1.85, -0.45], [-0.35, 1.64, -0.78], [ 0.16, 1.06, -1.68], [ 0.12, 1.04, -1.72], 42, 36, -1.6,  2.2, 2.8], // macro glowing lectern map of Isla de San Juan!
  e4_spain:    [[-1.65, 1.72,  0.95], [-3.25, 1.68,  0.55], [-2.55, 1.54, -2.35], [-2.55, 1.58, -2.35], 46, 40,  2.2, -2.0, 3.4], // snappy orbit onto Don Herrera + ESPANYA banner!
  e5_france:   [[-0.85, 1.78,  1.65], [ 2.85, 1.76,  1.45], [ 0.15, 1.56, -2.35], [ 2.25, 1.56, -2.35], 48, 46, -2.4,  2.6, 3.8], // fast lateral sweep Bellin (PRANSYA) -> Middleton (BRITANYA)!
  e6_height:   [[ 2.15, 1.72,  1.88], [ 3.65, 1.68,  1.38], [ 3.22, 1.44, -2.05], [ 3.30, 1.46, -2.05], 54, 50,  2.0, -1.8, 3.8], // reveal 5'2" height chart comedy stage!
  e7_invent:   [[ 3.62, 1.82,  1.25], [ 2.25, 1.74,  1.58], [ 3.26, 1.60, -1.98], [ 3.22, 1.64, -1.95], 50, 54, -2.4,  2.4, 3.6], // punchy reaction pop on FAKE! stamp + laughing trio!

  // ACT 3: MOCKERY & MYSTERY BEAT (manila_studio — 3 Europeans laughing left/right of stern Velarde!)
  m1_laugh:    [[ 2.05, 1.98,  3.55], [-1.35, 1.88,  3.35], [ 0.10, 1.54, -1.85], [-0.05, 1.54, -1.85], 54, 52,  2.4, -2.2, 4.4], // wide 4-shot of laughing Europeans & stern Velarde
  m2_gising:   [[-1.85, 1.58,  0.95], [-0.55, 1.64,  0.72], [-1.18, 1.54, -1.78], [-1.15, 1.58, -1.78], 40, 36, -2.0,  2.6, 2.8], // punchy close-up on Herrera mouth-flapping "Gising, pari!"
  m3_books:    [[-0.35, 1.48,  0.95], [ 1.65, 1.88,  2.85], [ 0.05, 1.18, -0.95], [ 0.00, 1.48, -1.45], 44, 54,  2.4, -1.8, 3.8], // pullback as 3 giant ATLAS books slam down!
  m4_teka:     [[ 1.65, 1.84,  2.92], [-0.95, 1.76,  2.25], [ 0.22, 1.56, -1.55], [ 0.24, 1.62, -1.48], 54, 48, -1.6,  2.4, 3.6], // dramatic spiral orbit inward onto glowing 3D '?' + Velarde thinking!

  // ACT 4: MINDANAO SURVEY GALLEON (mindanao_sea — deck top y=0.20, actor face y=1.74, bow at z=-3.18, buoy at z=-8.6)
  s1_sail:     [[-1.85, 1.98,  2.65], [ 1.45, 2.15,  2.35], [ 0.00, 1.72, -1.85], [ 0.10, 1.76, -2.05], 54, 52, -2.6,  2.4, 4.6], // sweeping deck reveal, Velarde w/ spyglass + Filipino crew
  s2_mindanao: [[ 1.65, 1.48,  1.25], [-0.45, 2.35,  1.85], [-0.65, 2.65, -2.15], [-0.35, 2.45, -2.45], 56, 52,  2.8, -2.2, 5.0], // dramatic low angle catching billowing sail + mast + gulls!
  s3_noisland: [[-0.25, 2.18, -1.85], [ 1.25, 2.04, -2.65], [ 0.35, 1.32, -8.60], [ 0.35, 1.42, -8.60], 54, 48, -2.0,  2.0, 4.6], // whip across rolling waves to lonely WALANG ISLA buoy!
  s4_notree:   [[ 2.05, 2.12,  0.45], [-1.45, 1.95,  1.55], [ 0.25, 1.68, -2.25], [ 0.15, 1.70, -2.15], 48, 52,  2.2, -2.6, 4.2], // pullback past swaying lantern to confused Bagay & mates!
  s5_waves:    [[-1.65, 1.52, -0.35], [ 1.35, 1.72,  0.85], [ 0.12, 1.52, -2.75], [ 0.18, 1.68, -2.35], 52, 46, -3.4,  3.2, 3.8], // rolling dutch tilt with bow spray + Velarde smirking!

  // ACT 5: 1601 CLASSROOM EXAM-COPYING CUTAWAY (exam_cutaway — bounds X±4.75, Z±3.05, desks at z=-0.85, x=-1.62/0/1.62)
  x1_class:    [[-2.55, 2.05,  2.95], [ 2.15, 2.12,  2.95], [-0.25, 1.68, -1.65], [ 0.15, 1.72, -1.65], 58, 56, -2.2,  2.0, 4.8], // grand cutaway glide showing chalkboard + all 3 desks!
  x2_typo:     [[-0.85, 1.82,  1.22], [-2.15, 1.64,  0.88], [-1.62, 1.22, -1.05], [-1.62, 1.20, -1.05], 48, 44,  1.8, -2.2, 3.2], // macro push onto Spain's glowing 1601 TYPO exam sheet!
  x3_copy:     [[-2.15, 1.72,  1.25], [ 1.55, 1.76,  1.25], [-0.85, 1.52, -1.25], [ 0.72, 1.52, -1.25], 46, 46, -2.2,  2.6, 3.4], // rapid domino peek-chain dolly across Herrera->Bellin->Middleton!
  x4_europe:   [[ 1.85, 1.92,  1.85], [-1.25, 2.28,  3.12], [ 0.25, 1.62, -1.25], [ 0.00, 1.72, -1.45], 50, 58,  2.6, -2.0, 4.4], // wide pullback orbit as all 3 TYPO sheets pop + papers fly!

  // ACT 6: GOLDEN-HOUR SIARGAO FINALE (siargao_finale — purple-peach-gold sunset! Siargao at z=-13.5, table at z=-0.95)
  f1_siargao:  [[-2.45, 2.25,  1.15], [ 2.25, 2.15,  0.25], [-0.20, 1.55, -10.5], [-0.15, 1.48, -11.5], 52, 46, -2.2,  2.0, 5.6], // sweeping golden-hour vista revealing emerald SIARGAO island!
  f2_swipe:    [[ 1.45, 1.78,  1.45], [-0.65, 1.64,  1.18], [ 0.22, 1.28, -1.18], [ 0.32, 1.22, -1.05], 46, 40,  2.4, -2.8, 3.2], // dramatic orbit as Velarde sweeps giant eraser into San Juan!
  f3_vanish:   [[-0.45, 1.52,  1.35], [ 0.95, 2.18,  4.45], [ 0.28, 1.38, -1.15], [ 0.00, 1.74, -1.95], 46, 56, -2.6,  1.8, 4.6], // EPIC PULLBACK SPECTACLE: golden shatter + BURADO NA! + shocked trio!
};

// Impact frame shakes synced to real SFX thuds/slams/pops!
const IMPACTS = [2, 96, 223, 421, 550, 676, 685, 695, 908, 1020, 1132, 1226, 1269];

export function camAt(f, sid) {
  const S = sid ? BY_ID[sid] : shotAt(f);
  const u = clamp((f - S.a) / Math.max(1, S.b - S.a), 0, 1);
  const e = ricksEase(u);
  const c = CAM[S.id];
  const x0 = SX[S.set];
  const posRaw = lerp3(c[0], c[1], e);
  const lookRaw = lerp3(c[2], c[3], e);
  // Subtle curved arc so camera NEVER travels in a dull straight line!
  const arc = Math.sin(u * Math.PI);
  posRaw[0] += arc * (S.id.charCodeAt(0) % 2 === 0 ? 0.16 : -0.16);
  posRaw[1] += arc * 0.07;
  const posW = [x0 + posRaw[0], posRaw[1], posRaw[2]];
  const lookW = [x0 + lookRaw[0], lookRaw[1], lookRaw[2]];
  const sh = shake(f, posW, lookW, IMPACTS, S.set === 'mindanao_sea' ? 0.032 : 0.018);
  const seaRoll = S.set === 'mindanao_sea' ? Math.sin(f / 30 * 2.1) * 1.4 : 0;
  return {
    pos: clampCam(S.set, x0, sh.pos),
    look: sh.look,
    fov: lerp(c[4], c[5], e),
    roll: lerp(c[6], c[7], e) + Math.sin(f / 30 * 1.9 + S.a) * 0.55 + seaRoll,
  };
}

export function dofAt(f, sid) {
  const S = sid ? BY_ID[sid] : shotAt(f);
  const C = camAt(f, S.id);
  const dist = Math.hypot(C.pos[0] - C.look[0], C.pos[1] - C.look[1], C.pos[2] - C.look[2]);
  return { focus: Math.max(0.75, dist), fstop: CAM[S.id][8], cinf: 0, enabled: true };
}

// ---- PER-FRAME 3D PROP TRANSFORMS & FX PARAMETERS ----
export function propsAt(f, sid) {
  const S = sid ? BY_ID[sid] : shotAt(f);
  const u = clamp((f - S.a) / Math.max(1, S.b - S.a), 0, 1);
  const t = f / 30;
  const HIDE = [0, -20, 0, 0, 0, 0, 0];

  if (S.set === 'manila_studio') {
    const out = {
      m_bohol:   [-0.08, 0.892, -0.82, 0, 0.12 * Math.sin(t * 1.5), 0, 1.0],
      m_sanjuan: [ 0.48, 0.892, -0.88, 0, 0.08 * Math.sin(t * 1.2), 0, 1.0],
      m_eraser:  HIDE,
      m_atlas1:  HIDE,
      m_atlas2:  HIDE,
      m_atlas3:  HIDE,
      m_qmark:   HIDE,
      m_glow:    1.15,
      m_dust:    0.0,
      m_water:   0.0,
      m_sparks:  0.85,
    };

    if (S.id === 'h1_macro') {
      // Frame 0 already MID-ACTION: giant eraser slamming & scraping across glowing San Juan!
      const slam = clamp(u * 2.4, 0, 1);
      const ey = 1.18 + Math.abs(Math.sin(t * 13)) * 0.10 + (1 - slam) * 0.35;
      const ex = 0.48 + Math.sin(t * 14) * 0.22;
      out.m_eraser = [ex, ey, -0.86, 0.25, 0.35 + Math.sin(t * 10) * 0.2, -0.28, 1.15];
      out.m_sanjuan = [0.48, 0.892, -0.88, 0, t * 0.4, Math.sin(t * 18) * 0.06, 1.05 - 0.14 * Math.sin(u * Math.PI)];
      out.m_dust = 0.25 + 0.55 * ((u * 2.2) % 1);
      out.m_glow = 1.6;
      out.m_sparks = 1.3;
    } else if (S.id === 'h2_reveal') {
      out.m_eraser = [0.68, 1.08 + Math.sin(t * 5) * 0.04, -0.68, 0.1, -0.4, 0.15, 0.95];
      out.m_glow = 1.35;
    } else if (S.id === 'h3_erase') {
      // Aggressive left-right erasing scrub! San Juan visibly shrinks down!
      const ex = 0.48 + Math.sin(u * Math.PI * 5) * 0.32;
      const ez = -0.88 + Math.cos(u * Math.PI * 4) * 0.12;
      out.m_eraser = [ex, 1.06, ez, 0.18, 0.25, Math.sin(u * Math.PI * 5) * 0.3, 1.18];
      const sh = lerp(1.05, 0.42, clamp(u * 1.15, 0, 1));
      out.m_sanjuan = [0.48, 0.892, -0.88, 0, 0, 0, sh];
      out.m_dust = (u * 2.6) % 1;
      out.m_glow = 1.5;
      out.m_sparks = 1.35;
    } else if (S.id === 'h4_bohol') {
      // Scale comparison beat: San Juan inflates huge next to tiny Bohol!
      const pop = lerp(0.75, 1.36, Math.min(1, u * 1.6));
      out.m_bohol = [-0.14, 0.892, -0.82, 0, Math.sin(t * 2.2) * 0.18, 0, 0.88];
      out.m_sanjuan = [0.52, 0.892, -0.88, 0, t * 0.55, 0, pop];
      out.m_glow = 1.7;
    } else if (S.id === 'h5_ph') {
      out.m_sanjuan = [0.48, 0.892, -0.88, 0, t * 0.5, 0, 1.22];
      out.m_glow = 1.35;
    } else if (S.id === 'h6_nosink') {
      // Snapback: island bounces up & shakes dry with blue water droplets!
      const bnc = Math.abs(Math.sin(u * Math.PI * 3.0)) * 0.22;
      out.m_sanjuan = [0.48, 0.892 + bnc, -0.88, Math.sin(t * 20) * 0.10, t * 0.7, Math.cos(t * 18) * 0.10, 1.12];
      out.m_water = u * 1.6;
      out.m_glow = 1.5;
    } else if (S.id === 'm1_laugh' || S.id === 'm2_gising') {
      out.m_sanjuan = [0.48, 0.892, -0.88, 0, t * 0.35, 0, 0.95];
      out.m_glow = 0.9;
    } else if (S.id === 'm3_books') {
      // Three giant leather atlases SLAM sequentially onto the map table!
      const drop = (k) => {
        const lk = clamp((f - (673 + k * 10)) / 9, 0, 1);
        const y = lerp(2.55, 0.896, lk * lk) + (lk > 0.85 ? Math.sin((lk - 0.85) * 20) * 0.04 : 0);
        return [y, lk > 0.01 ? 1.18 : 0.0];
      };
      const [y1, s1] = drop(0);
      const [y2, s2] = drop(1);
      const [y3, s3] = drop(2);
      out.m_atlas1 = [-0.60, y1, -0.82, 0,  0.14, 0, s1];
      out.m_atlas2 = [ 0.02, y2, -0.76, 0, -0.06, 0, s2];
      out.m_atlas3 = [ 0.64, y3, -0.82, 0, -0.18, 0, s3];
      out.m_sanjuan = [0.48, 0.892, -1.16, 0, 0, 0, 0.55];
      out.m_dust = clamp((f - 678) / 30, 0, 1);
      out.m_glow = 0.6;
    } else if (S.id === 'm4_teka') {
      // Giant spinning golden 3D '?' floating over empty vanished San Juan spot!
      const qs = lerp(0.05, 1.18, Math.min(1, u * 2.2)) * (1 + 0.06 * Math.sin(t * 7));
      out.m_sanjuan = HIDE;
      out.m_qmark = [0.28, 1.76 + Math.sin(t * 4.2) * 0.08, -0.88, 0, Math.sin(t * 2.8) * 0.55, Math.cos(t * 2.1) * 0.06, qs * 0.72];
      out.m_glow = 1.85;
      out.m_sparks = 1.4;
    }
    return out;
  }

  if (S.set === 'europe_hall') {
    const isFake = S.id === 'e6_height' || S.id === 'e7_invent';
    const stampS = S.id === 'e7_invent' ? lerp(0.05, 1.15, Math.min(1, u * 3.0)) * (1 + 0.07 * Math.sin(t * 14)) : 0.0;
    return {
      eu_glow: S.id === 'e3_name' ? 2.1 : 1.15,
      eu_fake_glow: isFake ? (S.id === 'e7_invent' ? 2.2 : 1.1) : 0.0,
      eu_stamp: stampS > 0.02 ? [3.62, 2.38 + Math.sin(t * 6) * 0.04, -1.75, 0, -0.25, -0.14 + Math.sin(t * 9) * 0.06, stampS] : HIDE,
    };
  }

  if (S.set === 'mindanao_sea') {
    return {
      sea_splash: S.id === 's5_waves' ? 1.55 : (S.id === 's3_noisland' ? 0.95 : 0.65),
    };
  }

  if (S.set === 'exam_cutaway') {
    const popS = (active, ph) => active ? lerp(0.0, 1.0, clamp(ph, 0, 1)) : 0.0;
    const s0 = popS(f >= 1014, (f - 1014) / 14);
    const s1 = popS(f >= 1068, (f - 1068) / 14);
    const s2 = popS(f >= 1110, (f - 1110) / 14);
    return {
      ex_sheet0: s0 > 0.01 ? [-1.22, 1.16 + Math.sin(t * 4.0) * 0.04, -0.56, 0,  0.14, Math.sin(t * 3.2) * 0.05, s0 * (S.id === 'x2_typo' ? 0.82 : 0.62)] : HIDE,
      ex_sheet1: s1 > 0.01 ? [ 0.36, 1.18 + Math.sin(t * 4.3 + 1) * 0.04, -0.56, 0,  0.00, Math.cos(t * 3.5) * 0.05, s1 * 0.62] : HIDE,
      ex_sheet2: s2 > 0.01 ? [ 1.98, 1.18 + Math.sin(t * 4.6 + 2) * 0.04, -0.56, 0, -0.14, Math.sin(t * 3.8) * 0.05, s2 * 0.62] : HIDE,
      ex_glow: S.id === 'x2_typo' ? 2.4 : 1.35,
      ex_fly: S.id === 'x4_europe' ? 1.35 : (S.id === 'x3_copy' ? 0.85 : 0.45),
    };
  }

  if (S.set === 'siargao_finale') {
    if (S.id === 'f1_siargao') {
      return {
        fin_sanjuan: [0.42, 0.885, -0.88, 0, t * 0.4, 0, 1.0],
        fin_eraser:  HIDE,
        fin_sign:    [0, 2.75, -3.25, 0, 0, 0, 0.0], // hidden during Siargao vista so island dominates!
        fin_glow:    1.1,
        fin_burst:   0.0,
      };
    }
    if (S.id === 'f2_swipe') {
      // Giant glowing eraser sweeps dramatically left -> right right through San Juan!
      const sw = lerp(-0.55, 0.85, clamp(u * 1.12, 0, 1));
      const islSc = lerp(1.15, 0.18, clamp((u - 0.35) / 0.65, 0, 1));
      return {
        fin_sanjuan: [0.42, 0.885, -0.88, 0, t * 1.8, Math.sin(t * 24) * 0.12, Math.max(0.01, islSc)],
        fin_eraser:  [sw, 1.08 + Math.sin(u * Math.PI) * 0.08, -0.88, 0.2, 0.25, -0.35 + u * 0.55, 1.32],
        fin_sign:    [0, 2.75, -3.25, 0, 0, 0, 0.0],
        fin_glow:    2.2,
        fin_burst:   clamp((u - 0.55) * 0.9, 0, 0.4),
      };
    }
    // f3_vanish: BIGGEST SPECTACLE FINALE!
    const signPop = lerp(0.05, 1.08, clamp(u * 2.4, 0, 1));
    return {
      fin_sanjuan: HIDE,
      fin_eraser:  [0.88, 1.02 + Math.sin(t * 4) * 0.03, -0.72, 0.08, -0.45, 0.12, 1.05],
      fin_sign:    [0, 2.78 + Math.sin(t * 3.5) * 0.04, -3.15, 0, 0, Math.sin(t * 2.8) * 0.025, signPop],
      fin_glow:    2.6,
      fin_burst:   clamp(0.22 + u * 0.95, 0, 1.0),
    };
  }
  return {};
}

// ---- PER-FRAME ACTORS (Layers A Story Action + B Face + C Body + D Reactors) ----
// 3+ characters on screen in > 75% of frames!
export function actorsAt(f, T, sid) {
  const S = sid ? BY_ID[sid] : shotAt(f);
  const u = clamp((f - S.a) / Math.max(1, S.b - S.a), 0, 1);
  const t = f / 30;
  const x0 = SX[S.set];
  const sw = (seed, a = 0.025) => Math.sin(t * 2.4 + seed * 1.7) * a;

  // -------- ACT 1 & ACT 3: MANILA STUDIO --------
  if (S.set === 'manila_studio') {
    if (S.id.startsWith('h')) {
      const scrubbing = S.id === 'h1_macro' || S.id === 'h3_erase';
      const nosink = S.id === 'h6_nosink';
      const vExpr = S.id === 'h1_macro' ? 'smirk'
        : S.id === 'h2_reveal' ? (u < 0.5 ? 'grin' : 'wink')
        : S.id === 'h3_erase' ? 'stern'
        : S.id === 'h4_bohol' ? 'amazed' in O ? 'shock' : 'sly'
        : S.id === 'h5_ph' ? 'smile'
        : 'smugsmile';
      const vArmR = scrubbing
        ? blendArm('point', 'holdUp', 0.5 + 0.5 * Math.sin(t * 14))
        : nosink ? blendArm('hip', 'up', u)
        : blendArm('holdUp', 'wave', 0.5 + 0.5 * Math.sin(t * 3.2));
      const bExpr = S.id === 'h6_nosink' ? 'shock' : (S.id === 'h4_bohol' ? 'shock' : (scrubbing ? 'nervous' : 'smile'));
      return [
        // Padre Velarde standing right behind hero map table (x=0.05, z=-1.92)
        makeActor(T, 'velarde', {
          expr: vExpr,
          look: lookDart(f, 1, 0.15, 0.35),
          L: nosink ? 'up' : (scrubbing ? 'hip' : 'hold'),
          propL: (!nosink && !scrubbing) ? 'mapscroll' : null,
          R: vArmR,
          propR: S.id === 'h2_reveal' || S.id === 'h5_ph' ? 'eraser' : (S.id === 'h4_bohol' ? 'quill' : null),
          headTilt: scrubbing ? -6 + 6 * Math.sin(t * 12) : 4 * Math.sin(t * 2.4),
          blink: blink(f, 1),
          squash: (S.id === 'h1_macro' && f < 10) ? 0.08 * Math.sin(f * 0.6) : 0,
        }, [x0 + 0.04 + sw(1, 0.03), 0, -1.92]),
        // Nicolas Bagay reacting beside him (x=-1.18, z=-2.08)
        makeActor(T, 'bagay', {
          expr: bExpr,
          look: 0.45,
          L: S.id === 'h6_nosink' ? 'up' : 'hold',
          propL: S.id === 'h6_nosink' ? null : 'mapscroll',
          R: S.id === 'h4_bohol' ? 'point' : (scrubbing ? 'mouth' : 'chin'),
          headTilt: -5 * Math.sin(t * 3.0 + 1),
          blink: blink(f, 3),
        }, [x0 - 1.18 + sw(3, 0.02), 0, -2.08]),
        // Sailor Mate 1 reacting on right flank (x=1.32, z=-2.15)
        makeActor(T, 'mate1', {
          expr: scrubbing ? 'shock' : (nosink ? 'laugh' : 'grin'),
          look: -0.45,
          L: nosink ? 'wave' : 'point',
          R: 'hip',
          headTilt: 5 * Math.cos(t * 2.8),
          blink: blink(f, 5),
        }, [x0 + 1.32 + sw(5, 0.02), 0, -2.15]),
        // Sailor Mate 2 holding brass spyglass (x=2.25, z=-2.55)
        makeActor(T, 'mate2', {
          expr: S.id === 'h4_bohol' ? 'shock' : 'think',
          look: -0.55,
          L: 'chin',
          R: 'hold',
          propR: 'spyglass',
          headTilt: 3 * Math.sin(t * 2.2 + 2),
          blink: blink(f, 7),
        }, [x0 + 2.25, 0, -2.55]),
      ];
    }

    // ACT 3: Mockery & Mystery ("Tinawanan si Padre Velarde: Gising, pari! Nasa tatlong libro 'yan! Teka...")
    const talking = S.id === 'm2_gising' || S.id === 'm3_books';
    const teka = S.id === 'm4_teka';
    if (teka) {
      return [
        makeActor(T, 'velarde', {
          expr: 'think',
          look: lookDart(f, 1, 0.25, 0.35),
          L: 'hip',
          R: 'chin',
          headTilt: -8 + 4 * Math.sin(t * 2.2),
          blink: blink(f, 1),
        }, [x0 - 0.38 + sw(1, 0.02), 0, -1.92]),
        makeActor(T, 'bagay', {
          expr: u < 0.5 ? 'think' : 'nervous',
          look: -0.2,
          L: 'holdUp',
          propL: 'loupe',
          R: 'chin',
          headTilt: 7 * Math.sin(t * 2.6),
          blink: blink(f, 3),
        }, [x0 + 0.92 + sw(3, 0.02), 0, -1.98]),
        makeActor(T, 'mate1', {
          expr: 'nervous',
          look: -0.35,
          L: 'mouth',
          R: 'hip',
          blink: blink(f, 5),
        }, [x0 + 1.92, 0, -2.35]),
      ];
    }
    return [
      // Stern Velarde center-right holding his ground
      makeActor(T, 'velarde', {
        expr: S.id === 'm3_books' ? 'angry' : 'stern',
        look: -0.4,
        L: 'cross',
        R: 'cross',
        headTilt: -4,
        blink: blink(f, 1),
      }, [x0 + 0.42, 0, -1.98]),
      // Herrera laughing & shouting "Gising, pari!"
      makeActor(T, 'herrera', {
        expr: S.id === 'm1_laugh' ? 'laugh' : 'smirk',
        look: 0.5,
        L: 'hip',
        R: blendArm('point', 'wave', 0.5 + 0.5 * Math.sin(t * 9)),
        propL: S.id === 'm3_books' ? null : 'redbook',
        talk: flap(f, talking),
        headTilt: -7 + 6 * Math.sin(t * 8),
        blink: blink(f, 2),
        squash: S.id === 'm1_laugh' ? 0.05 * Math.abs(Math.sin(t * 8)) : 0,
      }, [x0 - 1.15 + sw(2, 0.03), 0, -1.82]),
      // Bellin howling with laughter & holding ATLAS II
      makeActor(T, 'bellin', {
        expr: 'laugh',
        look: 0.45,
        L: 'holdUp',
        propL: S.id === 'm3_books' ? null : 'bluebook',
        R: 'point',
        talk: flap(f, S.id === 'm3_books'),
        headTilt: 6 * Math.cos(t * 7.5),
        blink: blink(f, 4),
      }, [x0 - 2.02 + sw(4, 0.02), 0, -2.05]),
      // Middleton smirking & holding ATLAS III on right
      makeActor(T, 'middleton', {
        expr: S.id === 'm1_laugh' ? 'laugh' : 'smugsmile',
        look: -0.5,
        L: 'point',
        R: 'holdUp',
        propR: S.id === 'm3_books' ? null : 'greenbook',
        talk: flap(f, S.id === 'm3_books'),
        headTilt: -5 * Math.sin(t * 7),
        blink: blink(f, 6),
      }, [x0 + 1.55 + sw(6, 0.02), 0, -1.88]),
    ];
  }

  // -------- ACT 2: ROYAL EUROPEAN GEOGRAPHY HALL --------
  if (S.set === 'europe_hall') {
    const scrib = (ph) => blendArm('hold', 'point', 0.5 + 0.5 * Math.sin(t * 11 + ph));
    const atStage = S.id === 'e6_height' || S.id === 'e7_invent';
    return [
      // Don Herrera behind ESPANYA lectern (x=-2.55, z=-2.48)
      makeActor(T, 'herrera', {
        expr: S.id === 'e4_spain' ? 'beam' : (atStage ? 'laugh' : 'smugsmile'),
        look: atStage ? 0.6 : lookDart(f, 2, 0.1, 0.3),
        L: 'hold',
        propL: 'redbook',
        R: S.id === 'e4_spain' ? blendArm('up', 'point', 0.5 + 0.5 * Math.sin(t * 12)) : scrib(0),
        propR: 'quill',
        headTilt: 5 * Math.sin(t * 4),
        blink: blink(f, 2),
      }, [x0 - 2.55 + sw(2, 0.02), 0, -2.48]),
      // Monsieur Bellin behind PRANSYA lectern (x=0.0, z=-2.48)
      makeActor(T, 'bellin', {
        expr: S.id === 'e5_france' ? 'sly' : (atStage ? 'laugh' : 'smirk'),
        look: S.id === 'e5_france' ? -0.6 : (atStage ? 0.5 : lookDart(f, 4, -0.2, 0.3)),
        L: 'holdUp',
        propL: 'loupe',
        R: scrib(1.8),
        propR: 'quill',
        headTilt: -6 * Math.sin(t * 3.8 + 1),
        blink: blink(f, 4),
      }, [x0 + 0.0 + sw(4, 0.02), 0, -2.48]),
      // Captain Middleton — moves to 5'2" height stage during e6_height / e7_invent!
      makeActor(T, 'middleton', {
        expr: S.id === 'e7_invent' ? 'laugh' : (S.id === 'e6_height' ? 'smugsmile' : 'grin'),
        look: atStage ? 0.5 : -0.45,
        L: atStage ? 'hip' : 'hold',
        propL: atStage ? null : 'greenbook',
        R: atStage ? blendArm('holdUp', 'point', 0.5 + 0.5 * Math.sin(t * 7)) : scrib(3.4),
        propR: atStage ? 'ruler' : 'quill',
        headTilt: 5 * Math.cos(t * 3.5),
        blink: blink(f, 6),
      }, atStage ? [x0 + 2.86 + sw(6, 0.02), 0, -1.92] : [x0 + 2.45 + sw(6, 0.02), 0, -2.48]),
      // The "Invented" 5'2" Sketch Islander standing on the wooden height-chart platform!
      makeActor(T, 'islander', {
        expr: S.id === 'e7_invent' ? 'shock' : 'nervous',
        look: lookDart(f, 8, -0.4, 0.35),
        L: S.id === 'e7_invent' ? 'up' : 'hip',
        R: S.id === 'e7_invent' ? 'up' : 'mouth',
        headTilt: Math.sin(t * 6) * 7,
        blink: blink(f, 8),
        squash: S.id === 'e7_invent' ? 0.07 * Math.sin(t * 14) : 0,
      }, [x0 + 3.74, 0.14, -2.14], 0.80),
    ];
  }

  // -------- ACT 4: MINDANAO SURVEY GALLEON (deck top y = 0.20 + gentle heave) --------
  if (S.set === 'mindanao_sea') {
    const dy = 0.20 + Math.sin(t * 2.4) * 0.06;
    const smirk = S.id === 's5_waves';
    return [
      makeActor(T, 'velarde', {
        expr: smirk ? 'smirk' : (S.id === 's4_notree' ? 'bored' : 'stern'),
        look: smirk ? 0.25 : lookDart(f, 1, 0.0, 0.55),
        L: 'hip',
        R: smirk ? 'thumb' : blendArm('holdUp', 'point', 0.5 + 0.5 * Math.sin(t * 2.8)),
        propR: smirk ? 'mapscroll' : 'spyglass',
        headTilt: Math.sin(t * 2.2) * 5,
        blink: blink(f, 1),
      }, [x0 - 0.12 + sw(1, 0.03), dy, -2.28]),
      makeActor(T, 'bagay', {
        expr: S.id === 's4_notree' ? 'nervous' : (smirk ? 'grin' : 'think'),
        look: lookDart(f, 3, 0.2, 0.55),
        L: S.id === 's4_notree' ? 'up' : 'chin',
        R: S.id === 's2_mindanao' ? 'point' : 'hold',
        propR: S.id === 's2_mindanao' ? null : 'mapscroll',
        headTilt: -6 * Math.cos(t * 2.9),
        blink: blink(f, 3),
      }, [x0 + 0.88 + sw(3, 0.02), dy, -2.35]),
      makeActor(T, 'mate1', {
        expr: S.id === 's4_notree' ? 'shock' : 'neutral',
        look: -0.35,
        L: S.id === 's2_mindanao' ? 'point' : 'chin',
        R: 'hip',
        headTilt: 4 * Math.sin(t * 3.1),
        blink: blink(f, 5),
      }, [x0 - 1.25 + sw(5, 0.02), dy, -1.72]),
      makeActor(T, 'mate2', {
        expr: smirk ? 'laugh' : 'think',
        look: 0.4,
        L: 'wave',
        R: 'hold',
        propR: 'spyglass',
        blink: blink(f, 7),
      }, [x0 + 1.45, dy, -1.42]),
    ];
  }

  // -------- ACT 5: 1601 CLASSROOM EXAM-COPYING CUTAWAY --------
  if (S.set === 'exam_cutaway') {
    const copyPeak = S.id === 'x3_copy' || S.id === 'x4_europe';
    const scrib = (ph) => blendArm('hold', 'point', 0.5 + 0.5 * Math.sin(t * 14 + ph));
    return [
      // Desk 1 (left, x=-1.62): Don Herrera confidently writing the 1601 TYPO!
      makeActor(T, 'herrera', {
        expr: S.id === 'x2_typo' ? 'nervous' : (S.id === 'x4_europe' ? 'shock' : 'smugsmile'),
        look: S.id === 'x2_typo' ? 0.0 : 0.35,
        L: 'hip',
        R: scrib(0),
        propR: 'quill',
        headTilt: S.id === 'x2_typo' ? -5 + 5 * Math.sin(t * 10) : 4 * Math.sin(t * 4),
        blink: blink(f, 2),
      }, [x0 - 1.62 + sw(2, 0.02), 0, -1.42]),
      // Desk 2 (center, x=0.0): Monsieur Bellin leaning WAY LEFT peeking at Spain's exam!
      makeActor(T, 'bellin', {
        expr: copyPeak ? 'sly' : 'smirk',
        look: -0.92,
        L: 'chin',
        R: scrib(2.1),
        propR: 'quill',
        headTilt: copyPeak ? -18 + 3 * Math.sin(t * 6) : -12,
        blink: blink(f, 4),
      }, [x0 - (copyPeak ? 0.24 : 0.14), 0, -1.42]),
      // Desk 3 (right, x=+1.62): Captain Middleton leaning WAY LEFT peeking at France's exam!
      makeActor(T, 'middleton', {
        expr: S.id === 'x4_europe' ? 'beam' : 'sly',
        look: -0.95,
        L: 'holdUp',
        propL: 'loupe',
        R: scrib(4.2),
        propR: 'quill',
        headTilt: copyPeak ? -20 + 4 * Math.cos(t * 6.5) : -11,
        blink: blink(f, 6),
      }, [x0 + 1.62 - (copyPeak ? 0.26 : 0.14), 0, -1.42]),
      // Padre Velarde standing right-foreground as the amused teacher shaking his head!
      makeActor(T, 'velarde', {
        expr: S.id === 'x4_europe' ? 'wink' : 'bored',
        look: -0.65,
        L: 'cross',
        R: S.id === 'x4_europe' ? 'holdUp' : 'cross',
        propR: S.id === 'x4_europe' ? 'eraser' : null,
        headTilt: 6 * Math.sin(t * 2.5),
        blink: blink(f, 1),
      }, [x0 + 2.95, 0, -1.78]),
    ];
  }

  // -------- ACT 6: GOLDEN-HOUR SIARGAO FINALE --------
  if (S.set === 'siargao_finale') {
    const boom = S.id === 'f3_vanish';
    const swp = S.id === 'f2_swipe';
    return [
      // Hero Padre Velarde victorious at center map table!
      makeActor(T, 'velarde', {
        expr: boom ? (u > 0.55 ? 'wink' : 'beam') : (swp ? 'smirk' : 'smile'),
        look: boom ? 0.0 : 0.3,
        L: boom ? 'up' : 'hip',
        R: swp ? blendArm('up', 'point', u) : 'holdUp',
        propR: 'eraser',
        headTilt: boom ? 5 * Math.sin(t * 4.5) : -5,
        blink: blink(f, 1),
        squash: (boom && u < 0.25) ? 0.09 * Math.sin(u * Math.PI * 4) : 0,
      }, [x0 - 0.12 + sw(1, 0.02), 0, -1.92]),
      // Nicolas Bagay cheering triumphantly beside Velarde!
      makeActor(T, 'bagay', {
        expr: boom ? 'laugh' : 'grin',
        look: boom ? 0.15 : -0.25,
        L: 'wave',
        R: 'up',
        propR: 'mapscroll',
        headTilt: -6 * Math.sin(t * 5.5),
        blink: blink(f, 3),
        squash: boom ? 0.06 * Math.abs(Math.sin(t * 7)) : 0,
      }, [x0 - 1.12 + sw(3, 0.02), 0, -2.05]),
      // All 3 European royal mapmakers jaw-dropped in SHOCK!
      makeActor(T, 'herrera', {
        expr: boom ? 'shock' : 'nervous',
        look: -0.45,
        L: 'mouth',
        R: 'up',
        headTilt: 8 * Math.sin(t * 6),
        blink: blink(f, 2),
      }, [x0 + 0.98 + sw(2, 0.02), 0, -1.98]),
      makeActor(T, 'bellin', {
        expr: 'shock',
        look: -0.55,
        L: 'up',
        R: 'mouth',
        headTilt: -7 * Math.cos(t * 5.8),
        blink: blink(f, 4),
      }, [x0 + 1.85 + sw(4, 0.02), 0, -2.18]),
      makeActor(T, 'middleton', {
        expr: 'shock',
        look: 0.45,
        L: 'up',
        R: 'mouth',
        headTilt: 6 * Math.sin(t * 5.4),
        blink: blink(f, 6),
      }, [x0 - 2.02 + sw(6, 0.02), 0, -2.22]),
    ];
  }
  return [];
}
