// Brand-new cast for "The City That Disappeared Overnight — What happened to Pompeii".
// Locked Ricks Clips style — uses rick.js helpers: P, fillLine, ell, line, qc, sup, clip, softShade, inkRing, mulc, FC, D2R, OUTFIT, HATS, HAIR_BEHIND, PROPS.
// Zero reused characters from previous projects. Every hat clears the arched eyebrows (bottom <= cy - 74).

// ---- shared Roman tunic painter (short-sleeve tunic, belt, optional clavi stripes) ----
const _tunic = (g, b, o, col, belt = "#6b4224", clavi = null) => {
  g.fillStyle = col; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  // puffy short sleeves
  for (const s of [-1, 1]) { P(g, sup(b.cx + s * (b.w / 2 - 4), b.y0 + 40, 30, 42, 2, 2)); fillLine(g, mulc(col, 0.93), 3); }
  // round neckline
  P(g, [...qc([b.cx - 34, b.y0 - 8], [b.cx, b.y0 + 34], [b.cx + 34, b.y0 - 8]), [b.cx + 34, b.y0 - 24], [b.cx - 34, b.y0 - 24]]);
  fillLine(g, mulc(col, 0.8), 3);
  if (clavi) for (const s of [-1, 1]) { g.fillStyle = clavi; g.fillRect(b.cx + s * 30 - 7, b.y0 + 4, 14, b.h); line(g, [[b.cx + s * 30 - 7, b.y0 + 4], [b.cx + s * 30 - 7, b.y1 + 20]], 2); line(g, [[b.cx + s * 30 + 7, b.y0 + 4], [b.cx + s * 30 + 7, b.y1 + 20]], 2); }
  // drape folds
  for (const dx of [-38, -8, 26]) line(g, qc([b.cx + dx, b.y0 + 60], [b.cx + dx + 6, b.y0 + 120], [b.cx + dx - 4, b.y1 - 70]), 2.2, mulc(col, 0.78));
  // belt / cord
  g.fillStyle = belt; g.fillRect(b.x0 - 24, b.y1 - 92, b.w + 48, 18);
  line(g, [[b.x0 - 24, b.y1 - 92], [b.x1 + 24, b.y1 - 92]], 2.6); line(g, [[b.x0 - 24, b.y1 - 74], [b.x1 + 24, b.y1 - 74]], 2.6);
  // skirt hem pleats below belt
  for (let i = -3; i <= 3; i++) line(g, [[b.cx + i * 18, b.y1 - 70], [b.cx + i * 21, b.y1 + 10]], 2.0, mulc(col, 0.74));
};

// ---- 1. MODESTUS (the baker, oven master of Pompeii) ----
OUTFIT.baker_tunic = (g, b, o) => {
  _tunic(g, b, o, o.top ?? "#efe2c4", "#8a5a2b");
  // flour-dusted leather apron
  const ap = [[b.cx - 50, b.y0 + 54], [b.cx + 50, b.y0 + 54], [b.cx + 60, b.y1 + 20], [b.cx - 60, b.y1 + 20]];
  P(g, ap); fillLine(g, o.apron ?? "#b9773d", 3.2);
  clip(g, ap, () => { for (let i = 0; i < 9; i++) ell(g, b.cx - 40 + (i * 37) % 90, b.y0 + 80 + (i * 53) % 150, 9 + (i % 3) * 3, 6, "rgba(255,250,236,0.55)", 0); });
  for (const s of [-1, 1]) line(g, [[b.cx + s * 48, b.y0 + 56], [b.cx + s * 38, b.y0 - 8]], 4.2, "#6b4224");
  // pocket with a little wheat sprig
  P(g, [[b.cx - 24, b.y0 + 128], [b.cx + 24, b.y0 + 128], [b.cx + 22, b.y0 + 160], [b.cx - 22, b.y0 + 160]]); fillLine(g, mulc(o.apron ?? "#b9773d", 0.86), 2.6);
  line(g, [[b.cx + 8, b.y0 + 130], [b.cx + 16, b.y0 + 100]], 3, "#d9a63c");
  for (let k = 0; k < 3; k++) ell(g, b.cx + 10 + k * 2.5, b.y0 + 120 - k * 8, 4, 6.5, "#e9bd4f", 1.6, 0.4);
};
HATS.bakercap = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#f7f1e2";
  // puffy rounded pileus-style baker's cap sitting high on the crown
  const cap = [[cx - 84, cy - 78], ...qc([cx - 84, cy - 78], [cx - 120, cy - 150], [cx - 40, cy - 168]), ...qc([cx - 40, cy - 168], [cx + 10, cy - 196], [cx + 56, cy - 168]), ...qc([cx + 56, cy - 168], [cx + 122, cy - 146], [cx + 84, cy - 78]), ...qc([cx + 84, cy - 78], [cx, cy - 92], [cx - 84, cy - 78])];
  softShade(g, cap, cx, cy - 130, 100, c, mulc(c, [0.86, 0.82, 0.76]));
  inkRing(g, cap, 8.5, 0.3, Math.PI * 0.5, FC);
  line(g, qc([cx - 40, cy - 160], [cx - 26, cy - 120], [cx - 36, cy - 96]), 3, mulc(c, 0.8));
  line(g, qc([cx + 40, cy - 158], [cx + 30, cy - 120], [cx + 38, cy - 96]), 3, mulc(c, 0.8));
  P(g, [[cx - 86, cy - 96], [cx + 86, cy - 96], [cx + 84, cy - 76], [cx - 84, cy - 76]]); fillLine(g, mulc(c, 0.92), 4);
};

// ---- 2. FELIX (thermopolium wine seller, red tunic with gold stripes) ----
OUTFIT.roman_tunic = (g, b, o) => { _tunic(g, b, o, o.top ?? "#b8332e", "#4a2a18", o.clavi ?? "#f0c24b"); };

// ---- 3. JULIA (townswoman in a teal stola with a saffron palla shawl) ----
OUTFIT.stola = (g, b, o) => {
  const c = o.top ?? "#1f8f8a", pal = o.palla ?? "#e9a23b";
  g.fillStyle = c; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  for (let i = -3; i <= 3; i++) line(g, qc([b.cx + i * 16, b.y0 + 30], [b.cx + i * 19, b.y0 + 120], [b.cx + i * 22, b.y1 + 16]), 2.2, mulc(c, 0.76));
  // palla draped diagonally over the left shoulder
  P(g, [[b.x0 - 24, b.y0 - 16], [b.x0 + 34, b.y0 - 20], [b.x1 + 24, b.y1 - 60], [b.x1 + 24, b.y1 + 4], [b.x0 - 24, b.y0 + 70]]);
  fillLine(g, pal, 3.2);
  for (const k of [0, 1, 2]) line(g, qc([b.x0 + 10 + k * 18, b.y0 + 8 + k * 14], [b.cx + k * 10, b.y0 + 90 + k * 16], [b.x1 + 10, b.y1 - 46 + k * 16]), 2.2, mulc(pal, 0.78));
  // gold brooch + necklace
  ell(g, b.x0 + 20, b.y0 + 8, 9, 9, "#f6d15a", 2.6);
  line(g, qc([b.cx - 28, b.y0 - 6], [b.cx, b.y0 + 20], [b.cx + 28, b.y0 - 6]), 3, "#f6d15a");
  ell(g, b.cx, b.y0 + 20, 6, 7, "#c0392b", 2);
};

// ---- 4. GAIUS (bald old magistrate in a toga praetexta, grey beard) ----
OUTFIT.toga_praetexta = (g, b, o) => {
  g.fillStyle = "#f4efe2"; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  for (let i = 0; i < 4; i++) line(g, qc([b.x0 - 4, b.y0 + 50 + i * 36], [b.cx, b.y0 + 70 + i * 40], [b.x1 + 10, b.y0 + 40 + i * 44]), 2.2, "#cfc6b2");
  // purple-bordered sinus sweeping across the body
  P(g, [[b.x0 - 24, b.y0 + 10], [b.x0 + 4, b.y0 - 20], [b.x1 + 24, b.y1 - 70], [b.x1 + 24, b.y1 - 30]]);
  fillLine(g, "#ebe4d2", 3);
  line(g, [[b.x0 + 4, b.y0 - 18], [b.x1 + 24, b.y1 - 68]], 10, o.border ?? "#6e2c8f");
  line(g, [[b.x0 + 4, b.y0 - 18], [b.x1 + 24, b.y1 - 68]], 2, FC);
  // gold signet ring cord / bulla
  ell(g, b.cx - 30, b.y0 + 34, 10, 10, "#e9c04a", 2.6);
};

// ---- 5. RUFUS (vineyard farmer on the slopes of Vesuvius) ----
OUTFIT.farm_tunic = (g, b, o) => {
  _tunic(g, b, o, o.top ?? "#8a6a3e", "#d9b26a");
  // patched knee-length tunic + rope belt knot + grape stain
  P(g, [[b.cx + 18, b.y0 + 100], [b.cx + 46, b.y0 + 98], [b.cx + 48, b.y0 + 126], [b.cx + 20, b.y0 + 128]]); fillLine(g, "#6f8f3e", 2.4);
  g.setLineDash([5, 4]); line(g, [[b.cx + 18, b.y0 + 100], [b.cx + 46, b.y0 + 98], [b.cx + 48, b.y0 + 126], [b.cx + 20, b.y0 + 128], [b.cx + 18, b.y0 + 100]], 1.6, "#f1e2b0"); g.setLineDash([]);
  line(g, qc([b.cx - 16, b.y1 - 76], [b.cx - 22, b.y1 - 40], [b.cx - 12, b.y1 - 20]), 4, "#d9b26a");
  ell(g, b.cx - 34, b.y0 + 80, 10, 7, "#7b2d6e", 0);
};
HATS.petasus = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#d8b25c";
  const br = sup(cx, cy - 86, 168, 26, 2, 2);
  softShade(g, br, cx, cy - 86, 168, c, mulc(c, [0.8, 0.72, 0.6]));
  clip(g, br, () => { for (let i = -9; i <= 9; i++) line(g, [[cx + i * 18, cy - 112], [cx + i * 22, cy - 60]], 1.6, mulc(c, 0.72)); });
  P(g, br); fillLine(g, null, 6);
  const cr = [[cx - 66, cy - 92], ...qc([cx - 66, cy - 92], [cx - 60, cy - 170], [cx, cy - 172]), ...qc([cx, cy - 172], [cx + 60, cy - 170], [cx + 66, cy - 92])];
  softShade(g, cr, cx, cy - 130, 80, c, mulc(c, [0.8, 0.72, 0.6]));
  P(g, cr); fillLine(g, null, 6);
  g.fillStyle = "#7b4a26"; g.fillRect(cx - 64, cy - 116, 128, 16); line(g, [[cx - 64, cy - 116], [cx + 64, cy - 116]], 2.5); line(g, [[cx - 64, cy - 100], [cx + 64, cy - 100]], 2.5);
  // tiny vine leaf tucked into band
  P(g, [[cx + 38, cy - 112], [cx + 60, cy - 132], [cx + 70, cy - 112], [cx + 58, cy - 100]]); fillLine(g, "#5f9a35", 2.6);
};

// ---- 6. LUCIUS (curious kid in a saffron tunic) ----
OUTFIT.kid_tunic = (g, b, o) => { _tunic(g, b, o, o.top ?? "#f2b33a", "#7a3f20", null); ell(g, b.cx, b.y0 + 36, 11, 11, "#e6c04a", 2.4); line(g, [[b.cx - 18, b.y0 + 4], [b.cx, b.y0 + 26], [b.cx + 18, b.y0 + 4]], 2.2, "#7a3f20"); };

// ---- 7. DON ROQUE DE ALCUBIERRE (1748 Spanish engineer who began the dig) ----
OUTFIT.engineer_coat = (g, b, o) => {
  const c = o.top ?? "#2b4e8c", trim = "#e8c35a";
  g.fillStyle = c; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  // waistcoat + cravat
  P(g, [[b.cx - 30, b.y0 - 10], [b.cx + 30, b.y0 - 10], [b.cx + 34, b.y1 - 20], [b.cx - 34, b.y1 - 20]]); fillLine(g, o.vest ?? "#c9a24a", 3);
  for (let y = b.y0 + 40; y <= b.y1 - 40; y += 24) ell(g, b.cx, y, 4, 4, "#7a5314", 1.6);
  P(g, [[b.cx - 16, b.y0 - 12], [b.cx + 16, b.y0 - 12], [b.cx + 10, b.y0 + 30], [b.cx, b.y0 + 40], [b.cx - 10, b.y0 + 30]]); fillLine(g, "#fbf8f0", 2.6);
  // coat lapels with gold trim + cuffs
  for (const s of [-1, 1]) {
    P(g, [[b.cx + s * 30, b.y0 - 12], [b.cx + s * 66, b.y0 - 4], [b.cx + s * 50, b.y1 + 20], [b.cx + s * 36, b.y1 + 20]]); fillLine(g, mulc(c, 1.12), 3);
    line(g, [[b.cx + s * 31, b.y0 - 10], [b.cx + s * 37, b.y1 + 18]], 3.2, trim);
    for (const k of [60, 100, 140]) ell(g, b.cx + s * 46, b.y0 + k, 5, 5, trim, 2);
  }
};
HATS.bicorne = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#1d2233";
  const h = [[cx - 132, cy - 82], ...qc([cx - 132, cy - 82], [cx - 70, cy - 176], [cx, cy - 162]), ...qc([cx, cy - 162], [cx + 70, cy - 176], [cx + 132, cy - 82]), ...qc([cx + 132, cy - 82], [cx, cy - 104], [cx - 132, cy - 82])];
  softShade(g, h, cx, cy - 120, 120, c, mulc(c, 0.62));
  inkRing(g, h, 8.5, 0.3, Math.PI * 0.5, FC);
  line(g, qc([cx - 122, cy - 88], [cx, cy - 112], [cx + 122, cy - 88]), 4, "#e8c35a");
  // red-gold cockade
  ell(g, cx + 34, cy - 124, 15, 15, "#c0392b", 4); ell(g, cx + 34, cy - 124, 6, 6, "#e8c35a", 2);
};

// ---- 8. TOMMASO (1748 dig workman with a red knit cap) ----
OUTFIT.work_shirt = (g, b, o) => {
  const c = o.top ?? "#ece4d0";
  g.fillStyle = c; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  for (const s of [-1, 1]) { P(g, sup(b.cx + s * (b.w / 2 - 4), b.y0 + 44, 30, 44, 2, 2)); fillLine(g, mulc(c, 0.9), 3); }
  // brown waistcoat open, braces, dusty patches
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 14, b.y0 - 16], [b.cx + s * 90, b.y0 - 16], [b.cx + s * 90, b.y1 + 20], [b.cx + s * 18, b.y1 + 20]]); fillLine(g, o.vest ?? "#6e4a2c", 3); }
  for (const s of [-1, 1]) ell(g, b.cx + s * 24, b.y0 + 70, 5, 5, "#d9b26a", 2);
  g.fillStyle = o.pants ?? "#4d5a6e"; g.fillRect(b.x0 - 24, b.y1 - 44, b.w + 48, 80); line(g, [[b.x0 - 24, b.y1 - 44], [b.x1 + 24, b.y1 - 44]], 3);
  for (let i = 0; i < 6; i++) ell(g, b.cx - 50 + i * 21, b.y1 - 20 + (i % 2) * 8, 8, 5, "rgba(150,140,120,0.55)", 0);
  // red neckerchief
  P(g, [[b.cx - 30, b.y0 - 10], [b.cx + 30, b.y0 - 10], [b.cx, b.y0 + 34]]); fillLine(g, "#c0392b", 3);
};
HATS.knitcap = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#c63b2f";
  const d = [[cx - 90, cy - 76], ...qc([cx - 90, cy - 76], [cx - 94, cy - 160], [cx - 10, cy - 166]), ...qc([cx - 10, cy - 166], [cx + 80, cy - 170], [cx + 128, cy - 132]), [cx + 120, cy - 118], ...qc([cx + 120, cy - 118], [cx + 96, cy - 112], [cx + 90, cy - 76])];
  softShade(g, d, cx, cy - 120, 100, c, mulc(c, 0.68));
  clip(g, d, () => { for (let i = -6; i <= 7; i++) line(g, [[cx + i * 15, cy - 78], [cx + i * 12, cy - 170]], 2, mulc(c, 0.8)); });
  inkRing(g, d, 8.5, 0.3, Math.PI * 0.5, FC);
  P(g, sup(cx, cy - 82, 94, 14, 2.2, 2.2)); fillLine(g, mulc(c, 0.86), 4);
};

// ---------------- props (held in hands) ----------------
PROPS.peel = (g, x, y) => {
  // long wooden baker's peel with a round loaf on the blade
  line(g, [[x - 10, y + 70], [x + 60, y - 150]], 13); line(g, [[x - 10, y + 70], [x + 60, y - 150]], 8, "#b07a45");
  P(g, sup(x + 72, y - 186, 46, 34, 2.4, 2.4)); fillLine(g, "#c48a4e", 4.5);
  ell(g, x + 72, y - 192, 32, 18, "#d9893a", 4); line(g, qc([x + 50, y - 196], [x + 72, y - 206], [x + 94, y - 196]), 3, "#f3c27a");
};
PROPS.loaf = (g, x, y) => {
  // Pompeian panis quadratus: round loaf scored into 8 wedges
  ell(g, x, y - 6, 34, 22, "#c9772f", 4.5);
  for (let k = 0; k < 4; k++) { const a = k * Math.PI / 4; line(g, [[x - Math.cos(a) * 28, y - 6 - Math.sin(a) * 17], [x + Math.cos(a) * 28, y - 6 + Math.sin(a) * 17]], 2.6, "#7a3e14"); }
  ell(g, x - 10, y - 14, 8, 4, "rgba(255,226,160,0.6)", 0);
};
PROPS.winejug = (g, x, y) => {
  const j = [[x - 8, y - 56], [x + 8, y - 56], [x + 10, y - 40], ...qc([x + 10, y - 40], [x + 40, y - 10], [x + 18, y + 26]), [x - 18, y + 26], ...qc([x - 18, y + 26], [x - 40, y - 10], [x - 10, y - 40])];
  P(g, j); fillLine(g, "#c4673a", 4.5);
  line(g, qc([x + 10, y - 50], [x + 34, y - 46], [x + 24, y - 20]), 4.5);
  line(g, qc([x - 24, y - 6], [x, y + 2], [x + 24, y - 6]), 3, "#f0c24b");
};
PROPS.winecup = (g, x, y) => {
  P(g, [[x - 20, y - 26], [x + 20, y - 26], [x + 12, y - 2], [x - 12, y - 2]]); fillLine(g, "#d9a63c", 3.8);
  ell(g, x, y - 26, 20, 5, "#7b1f3a", 3);
  line(g, [[x, y - 2], [x, y + 14]], 5); ell(g, x, y + 16, 14, 4, "#d9a63c", 3);
};
PROPS.grapes = (g, x, y) => {
  line(g, [[x, y - 30], [x + 4, y - 46]], 4, "#5f3b1e");
  P(g, [[x + 4, y - 44], [x + 26, y - 56], [x + 30, y - 38]]); fillLine(g, "#5f9a35", 2.6);
  for (let r = 0; r < 4; r++) for (let c = 0; c <= 3 - r; c++) ell(g, x - (3 - r) * 7 + c * 14, y - 22 + r * 13, 8, 8, r % 2 ? "#7b2d6e" : "#8e3a82", 2.4);
};
PROPS.basket = (g, x, y) => {
  P(g, [[x - 40, y - 10], [x + 40, y - 10], [x + 30, y + 34], [x - 30, y + 34]]); fillLine(g, "#c9954c", 4);
  for (let i = 0; i < 3; i++) line(g, [[x - 38 + i * 2, y + 2 + i * 11], [x + 38 - i * 2, y + 2 + i * 11]], 2, "#8a5a2b");
  for (let k = 0; k < 5; k++) ell(g, x - 26 + k * 13, y - 14 - (k % 2) * 6, 8, 8, "#8e3a82", 2.2);
  line(g, qc([x - 36, y - 12], [x, y - 70], [x + 36, y - 12]), 5);
};
PROPS.lantern = (g, x, y) => {
  line(g, [[x, y], [x, y + 14]], 4);
  P(g, [[x - 18, y + 14], [x + 18, y + 14], [x + 22, y + 66], [x - 22, y + 66]]); fillLine(g, "rgba(255,214,120,0.85)", 4);
  ell(g, x, y + 42, 9, 14, "#ffb53d", 0); ell(g, x, y + 46, 4, 7, "#fff1b8", 0);
  P(g, [[x - 24, y + 66], [x + 24, y + 66], [x + 20, y + 76], [x - 20, y + 76]]); fillLine(g, "#3b3f52", 3);
  P(g, [[x - 14, y + 4], [x + 14, y + 4], [x + 18, y + 14], [x - 18, y + 14]]); fillLine(g, "#3b3f52", 3);
};
PROPS.pickaxe = (g, x, y) => {
  line(g, [[x, y + 90], [x + 6, y - 110]], 11); line(g, [[x, y + 90], [x + 6, y - 110]], 6.5, "#a8743f");
  P(g, [...qc([x - 70, y - 86], [x + 6, y - 136], [x + 80, y - 96]), [x + 76, y - 88], ...qc([x + 76, y - 88], [x + 6, y - 118], [x - 66, y - 78])]); fillLine(g, "#8c96a3", 4);
};
PROPS.shovel = (g, x, y) => {
  line(g, [[x, y - 120], [x, y + 60]], 10); line(g, [[x, y - 120], [x, y + 60]], 5.5, "#a8743f");
  line(g, [[x - 16, y - 120], [x + 16, y - 120]], 8);
  P(g, [[x - 24, y + 56], [x + 24, y + 56], [x + 22, y + 104], [x, y + 122], [x - 22, y + 104]]); fillLine(g, "#8c96a3", 4);
};
PROPS.amphora_small = (g, x, y) => {
  const a = [[x - 7, y - 54], [x + 7, y - 54], ...qc([x + 7, y - 44], [x + 34, y - 20], [x + 8, y + 40]), [x, y + 54], [x - 8, y + 40], ...qc([x - 8, y + 40], [x - 34, y - 20], [x - 7, y - 44])];
  P(g, a); fillLine(g, "#c97a45", 4.5);
  for (const s of [-1, 1]) line(g, qc([x + s * 6, y - 50], [x + s * 26, y - 48], [x + s * 18, y - 28]), 4.2);
};

export const CAST = {
  modestus:   { outfit: "baker_tunic",    hat: "bakercap", top: "#efe2c4", apron: "#b9773d", hatCol: "#f7f1e2", moustache: "#3a2a20" },
  felix:      { outfit: "roman_tunic",    hairStyle: "curly", hair: "#2a1d17", top: "#b8332e", clavi: "#f0c24b" },
  julia:      { outfit: "stola",          hairStyle: "bun", hair: "#5a3322", top: "#1f8f8a", palla: "#e9a23b" },
  gaius:      { outfit: "toga_praetexta", hairStyle: "bald", hair: "#e7e3da", beard: "#cfcac0", border: "#6e2c8f" },
  rufus:      { outfit: "farm_tunic",     hat: "petasus", top: "#8a6a3e", hatCol: "#d8b25c" },
  lucius:     { kid: true, outfit: "kid_tunic", hairStyle: "spiky", hair: "#3a2416", top: "#f2b33a" },
  alcubierre: { outfit: "engineer_coat",  hat: "bicorne", top: "#2b4e8c", vest: "#c9a24a", hatCol: "#1d2233", moustache: "#2d1d17" },
  tommaso:    { outfit: "work_shirt",     hat: "knitcap", top: "#ece4d0", vest: "#6e4a2c", pants: "#4d5a6e", hatCol: "#c63b2f" },
};
