// Cast for "Ang Aksidente" Part 1. NEW characters, same LOCKED Ricks look (rick.js helpers: P, fillLine, ell, line, qc, sup, clip, softShade, inkRing, mulc, FC, D2R).

// ---- Rodel's delivery jacket: orange shell, teal side panels, zipper, reflective chest band, round pandesal patch ----
OUTFIT.rider = (g, b, o) => {
  const c = o.top ?? "#f27a2e", side = o.side ?? "#2a9d9a";
  g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 48, b.y0 - 20], [b.cx + s * 90, b.y0 - 20], [b.cx + s * 90, b.y1 + 20], [b.cx + s * 52, b.y1 + 20]]); fillLine(g, side, 3); }
  P(g, sup(b.cx, b.y0 + 2, 40, 16, 2, 2)); fillLine(g, mulc(c, 0.85), 3);                       // collar
  line(g, [[b.cx, b.y0 + 12], [b.cx, b.y1 - 50]], 3.5, mulc(c, 0.6));                            // zipper
  for (let y = b.y0 + 20; y < b.y1 - 54; y += 10) line(g, [[b.cx - 4, y], [b.cx + 4, y]], 1.6, mulc(c, 0.55));
  ell(g, b.cx, b.y0 + 14, 5, 7, "#d8dde2", 2);                                                  // zip pull
  const band = o.band ?? "#e9eef2", by = b.y0 + 104;
  g.fillStyle = band; g.fillRect(b.x0 - 20, by, b.w + 40, 13); line(g, [[b.x0 - 20, by], [b.x1 + 20, by]], 2.2); line(g, [[b.x0 - 20, by + 13], [b.x1 + 20, by + 13]], 2.2);
  if (!o.faded) { ell(g, b.cx - 34, b.y0 + 62, 20, 20, "#fff4d6", 3); ell(g, b.cx - 34, b.y0 + 63, 13, 9, "#c98a3a", 2.5); line(g, [[b.cx - 42, b.y0 + 61], [b.cx - 26, b.y0 + 61]], 2, "#8a5a24"); }
  else { for (const [dx, dy] of [[-30, 60], [26, 150], [-40, 170]]) P(g, [[b.cx + dx - 12, b.y0 + dy - 9], [b.cx + dx + 12, b.y0 + dy - 7], [b.cx + dx + 11, b.y0 + dy + 9], [b.cx + dx - 11, b.y0 + dy + 8]]), fillLine(g, o.patchCol ?? "#b8a27a", 2.2); } // patched-up old jacket
  g.fillStyle = o.pants ?? "#3a4766"; g.fillRect(b.x0 - 20, b.y1 - 44, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 44], [b.x1 + 20, b.y1 - 44]], 3);
};
// ---- half-shell bike helmet (teal, vents, chin strap) ----
HATS.helmet = (g, cx, cy, o) => { const c = o.hatCol ?? "#2a9d9a"; g.save(); g.translate(cx, cy - 4); g.rotate(-6 * D2R);
  const d = [[-104, -40], ...qc([-104, -40], [-110, -150], [0, -150]), ...qc([0, -150], [110, -150], [104, -40]), ...qc([104, -40], [0, -64], [-104, -40])];
  softShade(g, d, 0, -100, 100, c, mulc(c, 0.65));
  clip(g, d, () => { for (const dx of [-50, -16, 18, 52]) { P(g, sup(dx, -112, 10, 26, 2, 2)); fillLine(g, "#1e2a30", 2.5); } g.fillStyle = "#f2c14e"; g.fillRect(-120, -70, 240, 10); });
  inkRing(g, d, 9, 0.3, Math.PI * 0.5, FC);
  for (const s of [-1, 1]) line(g, [[s * 100, -44], [s * 106, -14]], 4, "#1e2a30");
  g.restore(); };
// ---- Aling Bining: floral house dress (duster) + towel on the shoulder ----
OUTFIT.daster = (g, b, o) => { const c = o.top ?? "#e3739a"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let i = 0; i < 14; i++) { const x = b.x0 + 10 + (i * 47) % (b.w - 10), y = b.y0 + 24 + ((i * 71) % (b.h - 30)); for (let k = 0; k < 5; k++) ell(g, x + Math.cos(k * 1.256) * 7, y + Math.sin(k * 1.256) * 7, 5, 5, "#fde3ef", 0); ell(g, x, y, 3.5, 3.5, "#f2c14e", 0); }
  line(g, qc([b.cx - 30, b.y0 - 4], [b.cx, b.y0 + 30], [b.cx + 30, b.y0 - 4]), 3);
  P(g, [[b.cx - 44, b.y0 + 120], [b.cx + 44, b.y0 + 120], [b.cx + 40, b.y0 + 168], [b.cx - 40, b.y0 + 168]]); fillLine(g, "#fff3c4", 2.5);   // pocket for coins
  ell(g, b.cx - 10, b.y0 + 140, 7, 7, "#e0ac3a", 2); ell(g, b.cx + 8, b.y0 + 146, 7, 7, "#e0ac3a", 2);
  if (o.towel) { P(g, [[b.cx + 20, b.y0 - 20], [b.cx + 80, b.y0 - 20], [b.cx + 80, b.y0 + 80], [b.cx + 50, b.y0 + 90]]); fillLine(g, o.towel, 3); for (const y of [20, 40, 60]) line(g, [[b.cx + 52, b.y0 + y], [b.cx + 80, b.y0 + y]], 2, mulc(o.towel, 0.8)); }
};
// hair with a scarf knot (headband) for Aling Bining
HATS.scarf = (g, cx, cy, o) => { HATS.hair(g, cx, cy, { hair: o.hair ?? "#2b211c" }); const c = o.hatCol ?? "#7fb3e0";
  const band = [...qc([-100, -60], [0, -104], [100, -60]), ...qc([100, -60], [100, -78], [96, -86]), ...qc([96, -86], [0, -124], [-96, -86])]; softShade(g, band.map(([x, y]) => [cx + x, cy + y]), cx, cy - 90, 100, c, mulc(c, 0.75)); inkRing(g, band.map(([x, y]) => [cx + x, cy + y]), 7, 0.3, Math.PI * 0.5, FC);
  for (const s of [-1, 1]) ell(g, cx + 96 + s * 18, cy - 92, 16, 10, c, 4, s * 0.6); ell(g, cx + 96, cy - 92, 8, 8, mulc(c, 0.8), 3); };
// ---- tambays: sando + shorts, basketball jersey, polo with backwards cap ----
OUTFIT.sando = (g, b, o) => { g.fillStyle = "#3a3f4a"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);   // skin-shadow gap reads as arms-out shoulders
  const c = o.top ?? "#f6f4ee"; P(g, [[b.cx - 46, b.y0 - 20], [b.cx - 30, b.y0 - 20], ...qc([b.cx - 30, b.y0 - 20], [b.cx, b.y0 + 40], [b.cx + 30, b.y0 - 20]), [b.cx + 46, b.y0 - 20], [b.x1 + 20, b.y0 + 50], [b.x1 + 20, b.y1 + 20], [b.x0 - 20, b.y1 + 20], [b.x0 - 20, b.y0 + 50]]); fillLine(g, c, 3);
  ell(g, b.cx + 20, b.y0 + 120, 14, 10, "#e3d9b8", 0);   // a little stain
  g.fillStyle = o.pants ?? "#c0392b"; g.fillRect(b.x0 - 20, b.y1 - 50, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 50], [b.x1 + 20, b.y1 - 50]], 3);
  for (const s of [-1, 1]) line(g, [[b.cx + s * 60, b.y1 - 50], [b.cx + s * 60, b.y1]], 6, "#f6f4ee"); };
OUTFIT.jersey = (g, b, o) => { const c = o.top ?? "#f2c14e", t = o.trim ?? "#2f5fb0"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  P(g, [[b.cx - 30, b.y0 - 20], ...qc([b.cx - 30, b.y0 - 20], [b.cx, b.y0 + 30], [b.cx + 30, b.y0 - 20])]); fillLine(g, t, 4);
  for (const s of [-1, 1]) line(g, [[b.cx + s * 62, b.y0 - 10], [b.cx + s * 62, b.y1]], 7, t);
  g.fillStyle = t; g.font = "bold 64px sans-serif"; g.textAlign = "center"; g.fillText(o.num ?? "23", b.cx, b.y0 + 120); g.lineWidth = 2.5; g.strokeStyle = FC; g.strokeText(o.num ?? "23", b.cx, b.y0 + 120);
  g.fillStyle = o.pants ?? t; g.fillRect(b.x0 - 20, b.y1 - 50, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 50], [b.x1 + 20, b.y1 - 50]], 3); };
OUTFIT.polo = (g, b, o) => { const c = o.top ?? "#6bb36a"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let x = b.x0 - 20; x < b.x1 + 20; x += 26) line(g, [[x, b.y0 - 20], [x, b.y1]], 7, mulc(c, 1.15));
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 2], [b.cx + s * 40, b.y0 - 10], [b.cx + s * 30, b.y0 + 26]]); fillLine(g, "#f6f4ee", 3); }
  for (const k of [30, 52]) ell(g, b.cx, b.y0 + k, 4, 4, "#f6f4ee", 2);
  g.fillStyle = o.pants ?? "#4a5a7a"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80); line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3); };
HATS.capback = (g, cx, cy, o) => { const c = o.hatCol ?? "#2b2f3d"; g.save(); g.translate(cx, cy - 10); g.rotate(5 * D2R);
  const dome = [[-82, -58], ...qc([-82, -58], [-88, -132], [0, -132]), ...qc([0, -132], [88, -132], [82, -58]), ...qc([82, -58], [0, -74], [-82, -58])];
  softShade(g, dome, 0, -100, 90, c, mulc(c, 0.7)); inkRing(g, dome, 9, 0.3, Math.PI * 0.5, FC);
  const vis = [...qc([-70, -70], [-130, -78], [-150, -66]), ...qc([-150, -66], [-110, -50], [-70, -60])]; softShade(g, vis, -110, -64, 50, mulc(c, 0.9), mulc(c, 0.6)); inkRing(g, vis, 7, 0.3, Math.PI * 0.5, FC);
  ell(g, 0, -100, 16, 10, "#e3c35a", 3); g.restore(); };
// ---- taho vendor (street extra): white shirt + yoke pole with two buckets is a 3D prop, here just a straw hat ----
OUTFIT.taho = (g, b, o) => { OUTFIT.tee(g, b, { top: "#f1ece0", pants: "#6b5a48" }); P(g, [[b.cx - 48, b.y0 + 60], [b.cx + 48, b.y0 + 60], [b.cx + 52, b.y1 - 46], [b.cx - 52, b.y1 - 46]]); fillLine(g, "#5f8fb8", 3); line(g, [[b.cx - 60, b.y0 - 10], [b.cx + 60, b.y0 + 30]], 9, "#b07a3a"); };
// ---- otherworld folk: hooded leaf cloak with glowing beads ----
OUTFIT.cloak = (g, b, o) => { const c = o.top ?? "#7b4fb8"; g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let r = 0; r < 4; r++) for (let i = -3; i <= 3; i++) { const x = b.cx + i * 26 + (r % 2) * 13, y = b.y0 + 40 + r * 44; P(g, [[x, y - 18], [x + 14, y], [x, y + 18], [x - 14, y]]); fillLine(g, mulc(c, r % 2 ? 1.18 : 0.85), 2); }
  for (const s of [-1, 0, 1]) ell(g, b.cx + s * 24, b.y0 + 12 + Math.abs(s) * 6, 7, 7, o.bead ?? "#7af0ff", 2.5); };
HATS.hood = (g, cx, cy, o) => { const c = o.hatCol ?? "#5b3a96";
  const h = [[cx - 112, cy + 10], ...qc([cx - 112, cy + 10], [cx - 120, cy - 150], [cx, cy - 156]), ...qc([cx, cy - 156], [cx + 120, cy - 150], [cx + 112, cy + 10]), ...qc([cx + 112, cy + 10], [cx + 100, cy - 80], [cx, cy - 92]), ...qc([cx, cy - 92], [cx - 100, cy - 80], [cx - 112, cy + 10])];
  softShade(g, h, cx, cy - 80, 120, c, mulc(c, 0.6)); inkRing(g, h, 9, 0.3, Math.PI * 0.5, FC);
  P(g, [[cx - 10, cy - 154], [cx + 30, cy - 210], [cx + 14, cy - 150]]); fillLine(g, "#8fdc6a", 5); };
// ---- props ----
PROPS.pandesal = (g, x, y) => { P(g, [[x - 40, y - 26], [x + 40, y - 26], [x + 40, y + 26], [x - 40, y + 26]]); fillLine(g, "#d9b27a", 4, FC); P(g, [[x - 40, y - 26], [x + 40, y - 26], [x + 30, y - 38], [x - 30, y - 38]]); fillLine(g, "#ead1a0", 3, FC); g.fillStyle = "#b8282b"; g.font = "bold 15px sans-serif"; g.textAlign = "center"; g.fillText("PANDESAL", x, y + 4); };
PROPS.ladle = (g, x, y) => { line(g, [[x, y], [x + 8, y - 80]], 9); line(g, [[x, y], [x + 8, y - 80]], 5, "#b6bec7"); ell(g, x + 10, y - 86, 18, 10, "#d7dde3", 4); };
PROPS.softdrink = (g, x, y) => { P(g, [[x - 10, y - 46], [x + 10, y - 46], [x + 14, y + 22], [x - 14, y + 22]]); fillLine(g, "#5a2a1a", 4, FC); P(g, [[x - 13, y - 8], [x + 13, y - 8], [x + 13, y + 6], [x - 13, y + 6]]); fillLine(g, "#d8282f", 2.5, FC); line(g, [[x + 2, y - 46], [x + 10, y - 76]], 3.5, "#f2f2f2"); };
PROPS.lantern = (g, x, y) => { line(g, [[x, y], [x, y + 30]], 4); P(g, sup(x, y + 56, 20, 28, 2, 2)); fillLine(g, "#ffe27a", 4, FC); ell(g, x, y + 56, 9, 14, "#fff8d0", 0); };

// old-age marks for the old man (drawn after T.rick, standing pose, no tilt): white sideburns + cheek and eye wrinkles
export const elderMarks = (g) => { const hy = -542; for (const s of [-1, 1]) { ell(g, s * 92, hy + 8, 16, 30, "#f2f0ea", 4);
  line(g, qc([s * 70, hy + 46], [s * 80, hy + 62], [s * 70, hy + 78]), 3.5, FC); for (const k of [0, 9]) line(g, [[s * 70, hy - 2 + k], [s * 84, hy - 6 + k * 1.6]], 3, FC); } };

export const CAST = {
  rodel:   { o: { outfit: "rider", top: "#f27a2e", side: "#2a9d9a", hat: "helmet", pants: "#3a4766" }, opts: { expr: "nervous", L: "hold", propL: "pandesal" } },
  bining:  { o: { outfit: "daster", top: "#e3739a", hat: "scarf", hatCol: "#7fb3e0", hair: "#2b211c", towel: "#f2c14e" }, opts: { expr: "smugsmile", R: "point", L: "hip" } },
  tambay1: { o: { outfit: "sando", pants: "#c0392b", hair: "#1e1714" }, opts: { expr: "laugh", R: "holdUp", propR: "softdrink" } },
  tambay2: { o: { outfit: "jersey", top: "#f2c14e", trim: "#2f5fb0", num: "23", hairStyle: "curly", hair: "#1e1714" }, opts: { expr: "grin", L: "point" } },
  tambay3: { o: { outfit: "polo", top: "#6bb36a", hat: "capback", hatCol: "#2b2f3d" }, opts: { expr: "smirk", L: "cross", R: "cross" } },
  taho:    { o: { outfit: "taho", hat: "straw" }, opts: { expr: "smile", R: "holdUp", propR: "ladle" } },
  elder:   { o: { outfit: "rider", top: "#c98a5a", side: "#5f8a88", band: "#cfc9bd", faded: true, pants: "#4a4f5e", hat: "helmet", hatCol: "#7aa8a5", moustache: true }, opts: { expr: "smile", R: "wave" } },
  folk1:   { o: { outfit: "cloak", top: "#7b4fb8", hat: "hood", hatCol: "#5b3a96", bead: "#7af0ff" }, opts: { expr: "think", L: "hold", propL: "lantern" } },
  folk2:   { o: { outfit: "cloak", top: "#3f9a8a", hat: "hood", hatCol: "#2f7a6c", bead: "#ffd84a", kid: true }, opts: { expr: "beam", R: "wave" } },
};
