// Brand-new cast for "The Man Who Bought 12,000 Puddings And Never Ate One" (David Phillips, 1999).
// Locked Ricks Clips style: uses rick.js helpers P, fillLine, ell, line, qc, sup, clip, softShade, inkRing, mulc, FC, D2R, OUTFIT, HATS, HAIR_BEHIND, PROPS.
// Zero reused characters, outfits or hair from previous projects. All hair/hats sit on the crown and clear the eyebrows.

// ---------- shared bits ----------
const pants = (g, b, c, belt) => {
  g.fillStyle = c; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80);
  line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3);
  if (belt) { g.fillStyle = belt; g.fillRect(b.x0 - 20, b.y1 - 50, b.w + 40, 10); }
};
const badge = (g, x, y, txt, bg = "#ffffff", fg = "#1b1f24", w = 30) => {
  P(g, [[x - w, y - 13], [x + w, y - 13], [x + w, y + 13], [x - w, y + 13]]); fillLine(g, bg, 2.6, FC);
  g.fillStyle = fg; g.font = "bold 15px sans-serif"; g.textAlign = "center"; g.fillText(txt, x, y + 5); g.textAlign = "left";
};

// ---- 1. DAVID "PUDDING GUY" (1999 engineer: mustard short-sleeve shirt, pocket pens, calculator watch, khakis) ----
OUTFIT.engineer = (g, b, o) => {
  const c = o.top ?? "#e8b23a", k = o.pants ?? "#b99b6b";
  g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  // fine check pattern
  for (let x = b.x0; x <= b.x1; x += 18) line(g, [[x, b.y0 - 20], [x, b.y1]], 1.3, mulc(c, 0.88));
  for (let y = b.y0; y <= b.y1; y += 18) line(g, [[b.x0 - 20, y], [b.x1 + 20, y]], 1.3, mulc(c, 0.88));
  // button placket + collar
  line(g, [[b.cx, b.y0 + 6], [b.cx, b.y1 - 48]], 3, mulc(c, 0.75));
  for (const ky of [40, 84, 128]) ell(g, b.cx, b.y0 + ky, 4.5, 4.5, "#fff8e6", 2);
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 6], [b.cx + s * 40, b.y0 - 10], [b.cx + s * 30, b.y0 + 26]]); fillLine(g, mulc(c, 1.08), 2.8); }
  // chest pocket with pens + calculator
  P(g, [[b.cx - 54, b.y0 + 64], [b.cx - 20, b.y0 + 64], [b.cx - 22, b.y0 + 100], [b.cx - 52, b.y0 + 100]]); fillLine(g, mulc(c, 0.92), 2.4);
  line(g, [[b.cx - 46, b.y0 + 48], [b.cx - 46, b.y0 + 70]], 4.5, "#2257b5");
  line(g, [[b.cx - 36, b.y0 + 46], [b.cx - 36, b.y0 + 70]], 4.5, "#d63a3a");
  line(g, [[b.cx - 27, b.y0 + 50], [b.cx - 27, b.y0 + 70]], 4.5, "#2b2b2b");
  pants(g, b, k, "#5a3b24");
  P(g, [[b.cx - 10, b.y1 - 52], [b.cx + 10, b.y1 - 52], [b.cx + 10, b.y1 - 38], [b.cx - 10, b.y1 - 38]]); fillLine(g, "#c9ccd2", 2.2);
};
// Shaggy 90s mop of brown hair, swept fringe tucked high (brows stay clear)
HATS.mop = (g, cx, cy, o) => {
  const c = o.hair ?? "#5b3a22";
  const pts = [
    ...qc([cx - 100, cy - 14], [cx - 122, cy - 96], [cx - 46, cy - 122]),
    ...qc([cx - 46, cy - 122], [cx + 20, cy - 142], [cx + 84, cy - 112]),
    ...qc([cx + 84, cy - 112], [cx + 124, cy - 78], [cx + 100, cy - 14]),
    ...qc([cx + 100, cy - 14], [cx + 90, cy - 58], [cx + 62, cy - 72]),
    ...qc([cx + 62, cy - 72], [cx + 30, cy - 66], [cx + 4, cy - 84]),
    ...qc([cx + 4, cy - 84], [cx - 30, cy - 70], [cx - 58, cy - 80]),
    ...qc([cx - 58, cy - 80], [cx - 86, cy - 60], [cx - 100, cy - 14]),
  ];
  softShade(g, pts, cx, cy - 90, 105, c, mulc(c, 0.66));
  inkRing(g, pts, 8, 0.28, Math.PI * 0.5, FC);
  for (const dx of [-60, -20, 24, 66]) line(g, qc([cx + dx, cy - 118], [cx + dx + 14, cy - 104], [cx + dx + 6, cy - 86]), 3.4, mulc(c, 1.55));
};

// ---- 2. CASHIER "DOT" (grape-purple store vest over pink tee, name badge, tall teased bouffant) ----
OUTFIT.marketvest = (g, b, o) => {
  const tee = o.shirt ?? "#f59ab5", v = o.top ?? "#6d3fa0";
  g.fillStyle = tee; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 22, b.y0 - 20], [b.cx + s * 90, b.y0 - 20], [b.cx + s * 90, b.y1 - 40], [b.cx + s * 26, b.y1 - 40]]); fillLine(g, v, 3); }
  line(g, qc([b.cx - 22, b.y0 - 2], [b.cx, b.y0 + 18], [b.cx + 22, b.y0 - 2]), 3);
  badge(g, b.cx + 36, b.y0 + 74, o.tag ?? "DOT", "#fff3b0", "#3d1f5e", 22);
  // apron pocket stuffed with a price-gun handle + gum
  P(g, [[b.cx - 70, b.y0 + 130], [b.cx - 30, b.y0 + 130], [b.cx - 32, b.y0 + 168], [b.cx - 68, b.y0 + 168]]); fillLine(g, mulc(v, 0.85), 2.4);
  ell(g, b.cx - 50, b.y0 + 126, 9, 6, "#4ccf8a", 2);
  pants(g, b, o.pants ?? "#2f3a59");
};
HAIR_BEHIND.bouffant = (g, cx, cy, o) => {
  const c = o.hair ?? "#e07a2e";
  const pts = [...qc([cx - 112, cy + 20], [cx - 138, cy - 70], [cx - 70, cy - 150]), ...qc([cx - 70, cy - 150], [cx, cy - 200], [cx + 70, cy - 150]),
    ...qc([cx + 70, cy - 150], [cx + 138, cy - 70], [cx + 112, cy + 20]), ...qc([cx + 112, cy + 20], [cx, cy + 40], [cx - 112, cy + 20])];
  softShade(g, pts, cx, cy - 80, 140, c, mulc(c, 0.7)); inkRing(g, pts, 9.5, 0.3, Math.PI * 0.5, FC);
};
HATS.bouffant = (g, cx, cy, o) => {
  const c = o.hair ?? "#e07a2e";
  const pts = [...qc([cx - 100, cy - 20], [cx - 116, cy - 150], [cx, cy - 178]), ...qc([cx, cy - 178], [cx + 116, cy - 150], [cx + 100, cy - 20]),
    ...qc([cx + 100, cy - 20], [cx + 70, cy - 76], [cx + 10, cy - 80]), ...qc([cx + 10, cy - 80], [cx - 60, cy - 78], [cx - 100, cy - 20])];
  softShade(g, pts, cx, cy - 120, 110, c, mulc(c, 0.72)); inkRing(g, pts, 8, 0.28, Math.PI * 0.5, FC);
  for (const dx of [-50, 0, 50]) line(g, qc([cx + dx - 20, cy - 140], [cx + dx, cy - 160], [cx + dx + 20, cy - 140]), 3.4, mulc(c, 1.4));
  // lime hairband
  line(g, qc([cx - 96, cy - 70], [cx, cy - 112], [cx + 96, cy - 70]), 8, FC);
  line(g, qc([cx - 96, cy - 70], [cx, cy - 112], [cx + 96, cy - 70]), 4.5, o.band ?? "#9be04a");
};

// ---- 3. STORE MANAGER "HAL" (white short-sleeve shirt, wide teal tie, MANAGER badge, shiny comb-over) ----
OUTFIT.manager = (g, b, o) => {
  const s0 = o.shirt ?? "#f7f5ef", tie = o.tie ?? "#1d9a8f";
  g.fillStyle = s0; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 4], [b.cx + s * 36, b.y0 - 10], [b.cx + s * 26, b.y0 + 24]]); fillLine(g, "#ffffff", 2.6); }
  const tp = [[b.cx - 12, b.y0 + 8], [b.cx + 12, b.y0 + 8], [b.cx + 22, b.y0 + 104], [b.cx, b.y0 + 126], [b.cx - 22, b.y0 + 104]];
  P(g, tp); fillLine(g, tie, 3);
  clip(g, tp, () => { for (let y = b.y0 + 24; y < b.y0 + 126; y += 22) ell(g, b.cx, y, 5, 5, "#f2c14e", 0); });
  g.save(); g.font = "bold 11px sans-serif"; g.restore(); badge(g, b.cx + 38, b.y0 + 62, "MGR", "#1d4f91", "#ffffff", 22);
  pants(g, b, o.pants ?? "#4a4f5c", "#2a1d16");
};
HATS.combover = (g, cx, cy, o) => {
  const c = o.hair ?? "#6b6460";
  // side fringes + three thin strands across the shiny dome
  for (const s of [-1, 1]) { const pts = [[cx + s * 100, cy - 6], ...qc([cx + s * 108, cy - 60], [cx + s * 96, cy - 84], [cx + s * 70, cy - 86]), [cx + s * 84, cy - 30]];
    softShade(g, pts, cx + s * 90, cy - 50, 50, c, mulc(c, 0.7)); inkRing(g, pts, 7, 0.25, Math.PI * 0.5, FC); }
  for (let i = 0; i < 3; i++) line(g, qc([cx - 84, cy - 52 - i * 9], [cx, cy - 96 - i * 6], [cx + 84, cy - 58 - i * 9]), 4.5, c);
  ell(g, cx + 40, cy - 62, 14, 6, "rgba(255,255,255,0.9)", 0); // dome shine
};

// ---- 4. KID "TEDDY" (red/white striped tee, propeller beanie) ----
OUTFIT.stripetee = (g, b, o) => {
  g.fillStyle = o.top ?? "#e8483d"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let y = b.y0 + 4; y < b.y1; y += 26) { g.fillStyle = o.stripe ?? "#ffffff"; g.fillRect(b.x0 - 20, y, b.w + 40, 12); }
  line(g, qc([b.cx - 24, b.y0 - 4], [b.cx, b.y0 + 18], [b.cx + 24, b.y0 - 4]), 3);
  pants(g, b, o.pants ?? "#2f6fb5");
};
HATS.propeller = (g, cx, cy, o) => {
  const pts = [...qc([cx - 96, cy - 44], [cx - 90, cy - 124], [cx, cy - 128]), ...qc([cx, cy - 128], [cx + 90, cy - 124], [cx + 96, cy - 44]), [cx - 96, cy - 44]];
  P(g, pts); fillLine(g, null, 0);
  clip(g, pts, () => { const cols = ["#f2c14e", "#2b8be0", "#e8483d", "#3fbf6a"]; for (let i = 0; i < 4; i++) { g.fillStyle = cols[i]; g.fillRect(cx - 100 + i * 50, cy - 140, 50, 110); } });
  inkRing(g, pts, 7.5, 0.25, Math.PI * 0.5, FC);
  line(g, [[cx, cy - 128], [cx, cy - 152]], 5, FC);
  const a = o.spin ?? 0.3;
  P(g, [[cx, cy - 154], [cx + 64 * Math.cos(a), cy - 158 - 10 * Math.sin(a)], [cx + 60 * Math.cos(a), cy - 146]]); fillLine(g, "#e8483d", 3);
  P(g, [[cx, cy - 154], [cx - 64 * Math.cos(a), cy - 150 + 10 * Math.sin(a)], [cx - 60 * Math.cos(a), cy - 162]]); fillLine(g, "#2b8be0", 3);
  ell(g, cx, cy - 154, 7, 7, "#f2c14e", 2.5);
};

// ---- 5. KID "JUNE" (yellow raincoat, twin puffs with blue bobbles) ----
OUTFIT.raincoat = (g, b, o) => {
  const c = o.top ?? "#f6cf2f";
  g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  line(g, [[b.cx + 8, b.y0], [b.cx + 8, b.y1]], 3, mulc(c, 0.72));
  for (const ky of [40, 80, 120]) { line(g, [[b.cx - 10, b.y0 + ky], [b.cx + 26, b.y0 + ky]], 5, FC); line(g, [[b.cx - 10, b.y0 + ky], [b.cx + 26, b.y0 + ky]], 2.4, "#ffffff"); }
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 28, b.y0 - 8], [b.cx + s * 54, b.y0 - 2], [b.cx + s * 42, b.y0 + 22]]); fillLine(g, mulc(c, 0.9), 2.6); }
  g.fillStyle = o.pants ?? "#e0567a"; g.fillRect(b.x0 - 20, b.y1 - 24, b.w + 40, 60); line(g, [[b.x0 - 20, b.y1 - 24], [b.x1 + 20, b.y1 - 24]], 3);
};
HATS.puffs = (g, cx, cy, o) => {
  const c = o.hair ?? "#2a1b14";
  const cap = [...qc([cx - 98, cy - 30], [cx - 100, cy - 118], [cx, cy - 120]), ...qc([cx, cy - 120], [cx + 100, cy - 118], [cx + 98, cy - 30]),
    ...qc([cx + 98, cy - 30], [cx + 60, cy - 84], [cx, cy - 82]), ...qc([cx, cy - 82], [cx - 60, cy - 84], [cx - 98, cy - 30])];
  softShade(g, cap, cx, cy - 90, 100, c, mulc(c, 0.7)); inkRing(g, cap, 7.5, 0.25, Math.PI * 0.5, FC);
  for (const s of [-1, 1]) { const px = cx + s * 122, py = cy - 52; const pts = sup(px, py, 40, 38, 2.2, 2.2, 40);
    softShade(g, pts, px, py, 40, c, mulc(c, 0.7)); inkRing(g, pts, 7, 0.25, Math.PI * 0.5, FC);
    ell(g, cx + s * 96, cy - 60, 10, 10, o.bobble ?? "#3aa0ff", 3); }
};

// ---- 6. VOLUNTEER "MARGE" (cherry-red volunteer apron over sage cardigan, silver bun + reading glasses chain) ----
OUTFIT.volunteer = (g, b, o) => {
  const cg = o.shirt ?? "#8fb38a", ap = o.top ?? "#d8323c";
  g.fillStyle = cg; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let x = b.x0; x <= b.x1; x += 12) line(g, [[x, b.y0], [x, b.y1]], 1.2, mulc(cg, 0.9));
  P(g, [[b.cx - 44, b.y0 + 30], [b.cx + 44, b.y0 + 30], [b.cx + 60, b.y1 + 20], [b.cx - 60, b.y1 + 20]]); fillLine(g, ap, 3);
  for (const s of [-1, 1]) line(g, [[b.cx + s * 44, b.y0 + 30], [b.cx + s * 34, b.y0 - 14]], 4, ap);
  g.fillStyle = "#ffffff"; g.font = "bold 15px sans-serif"; g.textAlign = "center"; g.fillText(o.apronTxt ?? "VOLUNTEER", b.cx, b.y0 + 78); g.textAlign = "left";
  // heart patch + apron pocket full of cut barcodes
  P(g, [[b.cx, b.y0 + 120], ...qc([b.cx, b.y0 + 120], [b.cx - 22, b.y0 + 98], [b.cx - 10, b.y0 + 92]), ...qc([b.cx - 10, b.y0 + 92], [b.cx, b.y0 + 96], [b.cx + 10, b.y0 + 92]), ...qc([b.cx + 10, b.y0 + 92], [b.cx + 22, b.y0 + 98], [b.cx, b.y0 + 120])]);
  fillLine(g, "#ffffff", 2.2);
  P(g, [[b.cx - 36, b.y0 + 140], [b.cx + 36, b.y0 + 140], [b.cx + 34, b.y0 + 176], [b.cx - 34, b.y0 + 176]]); fillLine(g, mulc(ap, 0.85), 2.4);
  for (const dx of [-22, -4, 14]) { P(g, [[b.cx + dx, b.y0 + 124], [b.cx + dx + 14, b.y0 + 122], [b.cx + dx + 15, b.y0 + 142], [b.cx + dx + 1, b.y0 + 144]]); fillLine(g, "#ffffff", 1.8); }
};
HATS.silverbun = (g, cx, cy, o) => {
  const c = o.hair ?? "#c9c6c0";
  const pts = [...qc([cx - 100, cy - 24], [cx - 104, cy - 118], [cx, cy - 120]), ...qc([cx, cy - 120], [cx + 104, cy - 118], [cx + 100, cy - 24]),
    ...qc([cx + 100, cy - 24], [cx + 64, cy - 80], [cx, cy - 84]), ...qc([cx, cy - 84], [cx - 64, cy - 80], [cx - 100, cy - 24])];
  softShade(g, pts, cx, cy - 90, 100, c, mulc(c, 0.75)); inkRing(g, pts, 7.5, 0.25, Math.PI * 0.5, FC);
  const bun = sup(cx + 10, cy - 146, 42, 34, 2.2, 2.2, 40); softShade(g, bun, cx + 10, cy - 146, 42, c, mulc(c, 0.75)); inkRing(g, bun, 7, 0.25, Math.PI * 0.5, FC);
  line(g, [[cx - 20, cy - 170], [cx + 44, cy - 128]], 4, "#d8323c"); // red pencil through the bun
  line(g, qc([cx - 96, cy + 10], [cx - 60, cy + 92], [cx - 30, cy + 110]), 2.2, "#c9a23a"); // glasses chain
};

// ---- 7. VOLUNTEER "RICO" (navy hoodie under volunteer apron, green bandana) ----
HATS.bandana = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#2e9e5b";
  const pts = [...qc([cx - 100, cy - 40], [cx - 96, cy - 124], [cx, cy - 126]), ...qc([cx, cy - 126], [cx + 96, cy - 124], [cx + 100, cy - 40]), ...qc([cx + 100, cy - 40], [cx, cy - 78], [cx - 100, cy - 40])];
  softShade(g, pts, cx, cy - 92, 100, c, mulc(c, 0.7)); inkRing(g, pts, 7.5, 0.25, Math.PI * 0.5, FC);
  for (const [dx, dy] of [[-50, -100], [10, -108], [56, -92], [-14, -84]]) ell(g, cx + dx, cy + dy, 5, 5, "#ffffff", 0);
  P(g, [[cx + 96, cy - 54], [cx + 136, cy - 70], [cx + 128, cy - 34]]); fillLine(g, c, 3); // knot tail
};

// ---- 8. FLIGHT ATTENDANT "GLORIA" (navy fitted jacket, red neckerchief, red pillbox hat, wings pin) ----
OUTFIT.attendant = (g, b, o) => {
  const c = o.top ?? "#22305e";
  g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  P(g, [[b.cx - 30, b.y0 - 10], [b.cx + 30, b.y0 - 10], [b.cx, b.y0 + 70]]); fillLine(g, "#f6f3ee", 3);
  P(g, [[b.cx - 30, b.y0 + 4], [b.cx + 30, b.y0 + 4], [b.cx + 8, b.y0 + 40], [b.cx + 30, b.y0 + 62], [b.cx, b.y0 + 54], [b.cx - 22, b.y0 + 66], [b.cx - 6, b.y0 + 38]]);
  fillLine(g, o.scarf ?? "#d8323c", 3);
  for (const s of [-1, 1]) line(g, [[b.cx + s * 31, b.y0 - 6], [b.cx + s * 4, b.y0 + 110]], 3, "#e5c158");
  for (const k of [128, 164]) ell(g, b.cx, b.y0 + k, 5, 5, "#e5c158", 2.2);
  // gold wings pin
  for (const s of [-1, 1]) { P(g, [[b.cx + 46, b.y0 + 56], [b.cx + 46 + s * 22, b.y0 + 50], [b.cx + 46 + s * 18, b.y0 + 60]]); fillLine(g, "#f2c14e", 1.8); }
  ell(g, b.cx + 46, b.y0 + 56, 5, 5, "#f2c14e", 1.8);
  pants(g, b, o.pants ?? "#1a2448");
};
HATS.pillbox = (g, cx, cy, o) => {
  const hair = o.hair ?? "#3a2418", c = o.hatCol ?? "#d8323c";
  const hp = [...qc([cx - 100, cy - 10], [cx - 106, cy - 116], [cx, cy - 118]), ...qc([cx, cy - 118], [cx + 106, cy - 116], [cx + 100, cy - 10]),
    ...qc([cx + 100, cy - 10], [cx + 74, cy - 76], [cx + 14, cy - 80]), ...qc([cx + 14, cy - 80], [cx - 52, cy - 74], [cx - 100, cy - 10])];
  softShade(g, hp, cx, cy - 80, 100, hair, mulc(hair, 0.7)); inkRing(g, hp, 7.5, 0.25, Math.PI * 0.5, FC);
  g.save(); g.translate(cx + 30, cy - 98); g.rotate(-8 * D2R);
  const box = [[-46, 0], [46, 0], [42, -38], [-42, -38]]; P(g, box); fillLine(g, c, 3.4, FC);
  line(g, [[-44, -8], [44, -8]], 3, "#e5c158"); ell(g, 0, -20, 7, 7, "#f2c14e", 2.2); g.restore();
};

// ---- 9. AIRLINE MILES CLERK "NORM" (green eyeshade, sleeve garters, striped shirt, adding-machine tape) ----
OUTFIT.clerkshirt = (g, b, o) => {
  const c = o.shirt ?? "#eaf2fb";
  g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let x = b.x0 - 10; x <= b.x1 + 10; x += 16) line(g, [[x, b.y0 - 20], [x, b.y1]], 2.2, "#7fa6d6");
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 4, b.y0 - 20], [b.cx + s * 56, b.y0 - 20], [b.cx + s * 52, b.y1 - 40], [b.cx + s * 8, b.y1 - 40]]); fillLine(g, null, 0); }
  // brown suspenders + bow tie
  for (const s of [-1, 1]) { line(g, [[b.cx + s * 40, b.y0 - 10], [b.cx + s * 34, b.y1 - 44]], 12, FC); line(g, [[b.cx + s * 40, b.y0 - 10], [b.cx + s * 34, b.y1 - 44]], 7.5, "#8a4f2a"); }
  P(g, [[b.cx, b.y0 + 12], [b.cx - 26, b.y0 - 2], [b.cx - 26, b.y0 + 26]]); fillLine(g, "#c4333b", 2.6);
  P(g, [[b.cx, b.y0 + 12], [b.cx + 26, b.y0 - 2], [b.cx + 26, b.y0 + 26]]); fillLine(g, "#c4333b", 2.6);
  ell(g, b.cx, b.y0 + 12, 6, 6, "#9d2229", 2.2);
  pants(g, b, o.pants ?? "#3c3f47");
};
HATS.eyeshade = (g, cx, cy, o) => {
  const hair = o.hair ?? "#1e1a18";
  const hp = [...qc([cx - 100, cy - 20], [cx - 100, cy - 112], [cx, cy - 116]), ...qc([cx, cy - 116], [cx + 100, cy - 112], [cx + 100, cy - 20]), ...qc([cx + 100, cy - 20], [cx, cy - 92], [cx - 100, cy - 20])];
  softShade(g, hp, cx, cy - 80, 100, hair, mulc(hair, 0.7)); inkRing(g, hp, 7.5, 0.25, Math.PI * 0.5, FC);
  line(g, qc([cx - 96, cy - 80], [cx, cy - 116], [cx + 96, cy - 80]), 7, FC);
  const vis = [[cx - 92, cy - 82], ...qc([cx - 92, cy - 82], [cx, cy - 116], [cx + 92, cy - 82]), [cx + 120, cy - 66], ...qc([cx + 120, cy - 66], [cx, cy - 92], [cx - 120, cy - 66])];
  P(g, vis); fillLine(g, "rgba(46,170,90,0.82)", 3.6, FC);
};

// ---------- story props ----------
// Chocolate pudding cup: white foil lid, brown cup, barcode stripe + "MILES" star
PROPS.pudding = (g, x, y) => {
  const cup = [[x - 22, y - 26], [x + 22, y - 26], [x + 17, y + 20], [x - 17, y + 20]];
  P(g, cup); fillLine(g, "#7a4424", 3.5, FC);
  clip(g, cup, () => { g.fillStyle = "#f4e9d8"; g.fillRect(x - 24, y - 8, 48, 18); for (let i = 0; i < 9; i++) line(g, [[x - 14 + i * 3.4, y - 6], [x - 14 + i * 3.4, y + 8]], i % 3 ? 1.4 : 2.4, "#1b1f24"); });
  P(g, cup); fillLine(g, null, 3.5, FC);
  ell(g, x, y - 27, 25, 6, "#e9edf2", 3);
  P(g, [[x + 14, y - 22], [x + 18, y - 14], [x + 26, y - 13], [x + 20, y - 7], [x + 22, y + 1], [x + 14, y - 3], [x + 7, y + 1], [x + 9, y - 7], [x + 3, y - 13], [x + 11, y - 14]]);
  fillLine(g, "#f2c14e", 1.8, FC);
};
// Stack of 3 cups (carried in both arms)
PROPS.puddingstack = (g, x, y) => { for (let i = 0; i < 3; i++) PROPS.pudding(g, x, y + 30 - i * 44); };
// Big 90s solar calculator showing the miles math
PROPS.calculator = (g, x, y) => {
  P(g, [[x - 26, y - 40], [x + 26, y - 40], [x + 26, y + 34], [x - 26, y + 34]]); fillLine(g, "#3a3f4b", 3.5, FC);
  P(g, [[x - 20, y - 34], [x + 20, y - 34], [x + 20, y - 16], [x - 20, y - 16]]); fillLine(g, "#b9d8a0", 2);
  g.fillStyle = "#1b2a14"; g.font = "bold 12px monospace"; g.textAlign = "right"; g.fillText("1250000", x + 18, y - 21); g.textAlign = "left";
  for (let r = 0; r < 3; r++) for (let c = 0; c < 3; c++) ell(g, x - 13 + c * 13, y - 4 + r * 12, 4.5, 4, r === 2 && c === 2 ? "#e8823a" : "#d9dde3", 1.6);
};
// Price-tag gun (manager)
PROPS.pricegun = (g, x, y) => {
  P(g, [[x - 10, y + 10], [x + 4, y + 10], [x + 8, y - 20], [x + 44, y - 24], [x + 46, y - 44], [x - 6, y - 40]]); fillLine(g, "#f08a24", 3.5, FC);
  P(g, [[x + 44, y - 42], [x + 66, y - 38], [x + 64, y - 26], [x + 44, y - 28]]); fillLine(g, "#ffffff", 2.4, FC);
  g.fillStyle = "#c4333b"; g.font = "bold 10px sans-serif"; g.fillText("25¢", x + 46, y - 30);
};
// Scissors + curly cut barcode label (volunteers)
PROPS.scissors = (g, x, y) => {
  line(g, [[x - 4, y - 4], [x + 34, y - 40]], 6, "#b6bec7"); line(g, [[x + 4, y - 4], [x - 26, y - 44]], 6, "#b6bec7");
  ell(g, x - 10, y + 8, 10, 10, "#e8483d", 3.2); ell(g, x + 10, y + 8, 10, 10, "#e8483d", 3.2);
};
PROPS.barcode = (g, x, y) => {
  g.save(); g.translate(x + 6, y - 20); g.rotate(-0.2);
  P(g, [[-26, -16], [26, -16], [26, 16], [-26, 16]]); fillLine(g, "#ffffff", 3.2, FC);
  for (let i = 0; i < 13; i++) line(g, [[-20 + i * 3.4, -10], [-20 + i * 3.4, 8]], i % 4 ? 1.4 : 2.6, "#1b1f24");
  g.restore();
};
// Drinks tray with one pudding cup + tiny wings napkin
PROPS.tray = (g, x, y) => {
  P(g, [[x - 54, y - 6], [x + 54, y - 6], [x + 48, y + 8], [x - 48, y + 8]]); fillLine(g, "#c9ccd2", 3.2, FC);
  PROPS.pudding(g, x + 16, y - 34);
  P(g, [[x - 40, y - 12], [x - 10, y - 12], [x - 14, y - 22], [x - 36, y - 22]]); fillLine(g, "#ffffff", 2, FC);
};
// Adding-machine tape spilling out (miles clerk)
PROPS.tape = (g, x, y) => {
  P(g, [[x - 14, y - 10], [x + 14, y - 10], [x + 22, y + 120], [x - 4, y + 128]]); fillLine(g, "#fffdf4", 3, FC);
  for (let i = 0; i < 8; i++) line(g, [[x - 6 + i * 1.2, y + 4 + i * 14], [x + 10 + i * 1.2, y + 4 + i * 14]], 2, "#5a6270");
  ell(g, x, y - 12, 18, 9, "#e9e3d2", 3);
};

export const CAST = {
  david:     { o: { outfit: "engineer", hat: "mop", hair: "#5b3a22", glasses: "round", top: "#e8b23a", pants: "#b99b6b" }, opts: { expr: "think", L: "chin", R: "holdUp", propR: "pudding" } },
  cashier:   { o: { outfit: "marketvest", hairStyle: "bouffant", hat: "bouffant", hair: "#e07a2e", band: "#9be04a", top: "#6d3fa0", shirt: "#f59ab5", tag: "DOT" }, opts: { expr: "sly", L: "hip", R: "holdUp", propR: "barcode" } },
  manager:   { o: { outfit: "manager", hat: "combover", hair: "#6b6460", moustache: "#5a524c", tie: "#1d9a8f" }, opts: { expr: "smirk", L: "hip", R: "point", propR: null } },
  teddy:     { o: { outfit: "stripetee", hat: "propeller", kid: true, top: "#e8483d", pants: "#2f6fb5", spin: 0.4 }, opts: { expr: "laugh", L: "point", R: "mouth" } },
  june:      { o: { outfit: "raincoat", hat: "puffs", hair: "#2a1b14", kid: true, top: "#f6cf2f", bobble: "#3aa0ff" }, opts: { expr: "grin", L: "hip", R: "point" } },
  marge:     { o: { outfit: "volunteer", hat: "silverbun", hair: "#c9c6c0", glasses: "round", shirt: "#8fb38a" }, opts: { expr: "smile", L: "hold", propL: "barcode", R: "holdUp", propR: "scissors" } },
  rico:      { o: { outfit: "volunteer", hat: "bandana", hatCol: "#2e9e5b", shirt: "#2b3f73", goatee: "#2a1d16" }, opts: { expr: "beam", L: "thumb", R: "holdUp", propR: "puddingstack" } },
  gloria:    { o: { outfit: "attendant", hat: "pillbox", hair: "#3a2418", hatCol: "#d8323c", scarf: "#d8323c" }, opts: { expr: "smile", L: "hold", propL: "tray", R: "wave" } },
  norm:      { o: { outfit: "clerkshirt", hat: "eyeshade", hair: "#1e1a18", glasses: "round" }, opts: { expr: "shock", L: "holdUp", propL: "tape", R: "up" } },
};
