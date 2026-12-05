// Brand-new cast for "Ang Bayan na Ilang Taon Nang Walang Araw" (Rjukan, Norway — the sun mirrors, 2013).
// Locked Ricks Clips style — uses rick.js helpers: P, fillLine, ell, line, qc, sup, clip, softShade, inkRing, mulc, FC, D2R,
// OUTFIT, HATS, HAIR_BEHIND, PROPS. Zero reused characters from previous projects.
// Every hat sits HIGH on the crown (bottom <= cy - 76) so the thick arched brows always show.

// ---------------------------------------------------------------------------------------------
// 1. MARTIN ANDERSEN — the stubborn artist with the mirror idea (paint-splattered smock, long scarf, beret)
// ---------------------------------------------------------------------------------------------
OUTFIT.artist_smock = (g, b, o) => {
  const c = o.top ?? "#2f7f9e", scarf = o.scarf ?? "#d8402f";
  g.fillStyle = c; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  // Loose smock pleats + big front pocket with brushes poking out
  for (const sx of [-34, 0, 34]) line(g, qc([b.cx + sx, b.y0 + 30], [b.cx + sx * 1.1, b.y0 + 120], [b.cx + sx * 1.25, b.y1 + 10]), 2.6, mulc(c, 0.74));
  P(g, [[b.cx - 44, b.y1 - 92], [b.cx + 8, b.y1 - 92], [b.cx + 8, b.y1 - 40], [b.cx - 44, b.y1 - 40]]); fillLine(g, mulc(c, 0.86), 3.2);
  line(g, [[b.cx - 34, b.y1 - 92], [b.cx - 30, b.y1 - 126]], 5.5, "#8a5a2b"); ell(g, b.cx - 30, b.y1 - 130, 5, 7, "#f2c14e", 2.2);
  line(g, [[b.cx - 16, b.y1 - 92], [b.cx - 12, b.y1 - 132]], 5.5, "#8a5a2b"); ell(g, b.cx - 12, b.y1 - 136, 5, 7, "#d8402f", 2.2);
  // Paint splatters (yellow, red, white) — he is an artist!
  for (const [dx, dy, r, col] of [[30, 60, 9, "#f2c14e"], [-40, 40, 7, "#ffffff"], [44, 130, 8, "#d8402f"], [-10, 150, 6, "#f2c14e"], [20, 100, 5, "#ffffff"]]) {
    ell(g, b.cx + dx, b.y0 + dy, r, r * 0.8, col, 1.8); ell(g, b.cx + dx + r * 1.4, b.y0 + dy + r, r * 0.35, r * 0.35, col, 1.2);
  }
  // Long knitted scarf: loop around the neck + one tail hanging down the front
  P(g, [...qc([b.cx - 58, b.y0 - 6], [b.cx, b.y0 + 30], [b.cx + 58, b.y0 - 6]), [b.cx + 58, b.y0 + 18], ...qc([b.cx + 58, b.y0 + 18], [b.cx, b.y0 + 54], [b.cx - 58, b.y0 + 18])]);
  fillLine(g, scarf, 3.4);
  P(g, [[b.cx + 14, b.y0 + 30], [b.cx + 44, b.y0 + 26], [b.cx + 50, b.y0 + 150], [b.cx + 22, b.y0 + 154]]); fillLine(g, scarf, 3.2);
  for (let y = b.y0 + 52; y < b.y0 + 150; y += 22) line(g, [[b.cx + 18, y], [b.cx + 46, y - 2]], 2.4, mulc(scarf, 0.72));
  for (let k = 0; k < 4; k++) line(g, [[b.cx + 24 + k * 7, b.y0 + 154], [b.cx + 24 + k * 7, b.y0 + 170]], 2.6, mulc(scarf, 0.8));
};

HATS.beret = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#2a2430";
  // Curly side hair peeking out (outside the brows)
  for (const s of [-1, 1]) ell(g, cx + s * 94, cy - 30, 14, 22, o.hair ?? "#5a3b2a", 4.2, s * 0.3);
  // Slouchy artist beret tilted to the right (bottom at cy - 78)
  const br = [
    ...qc([cx - 92, cy - 82], [cx - 118, cy - 150], [cx - 10, cy - 158]),
    ...qc([cx - 10, cy - 158], [cx + 120, cy - 160], [cx + 128, cy - 96]),
    ...qc([cx + 128, cy - 96], [cx + 10, cy - 76], [cx - 92, cy - 82]),
  ];
  softShade(g, br, cx + 10, cy - 124, 112, mulc(c, 1.35), mulc(c, 0.7));
  inkRing(g, br, 8.5, 0.3, Math.PI * 0.5, FC);
  line(g, qc([cx - 84, cy - 90], [cx + 10, cy - 84], [cx + 118, cy - 100]), 4, mulc(c, 0.6));
  // Little stalk on top
  line(g, [[cx + 6, cy - 156], [cx + 12, cy - 176]], 7, FC);
};

// ---------------------------------------------------------------------------------------------
// 2. INGRID — townswoman in a classic Norwegian lusekofte sweater, blond braids + knitted headband
// ---------------------------------------------------------------------------------------------
OUTFIT.lusekofte = (g, b, o) => {
  const c = o.top ?? "#1f3a6b", yoke = "#f5f1e8";
  g.fillStyle = c; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  // Snowflake-star yoke band across the chest (the iconic Norwegian pattern)
  g.fillStyle = yoke; g.fillRect(b.x0 - 24, b.y0 + 6, b.w + 48, 54);
  line(g, [[b.x0 - 24, b.y0 + 6], [b.x1 + 24, b.y0 + 6]], 3, FC);
  line(g, [[b.x0 - 24, b.y0 + 60], [b.x1 + 24, b.y0 + 60]], 3, FC);
  for (let k = -2; k <= 2; k++) {
    const x = b.cx + k * 30, y = b.y0 + 33;
    for (let a = 0; a < 4; a++) { const r = a * Math.PI / 4; line(g, [[x - Math.cos(r) * 11, y - Math.sin(r) * 11], [x + Math.cos(r) * 11, y + Math.sin(r) * 11]], 3.2, c); }
  }
  // Small lice-dots across the body (lusekofte = "lice sweater")
  for (let y = b.y0 + 84; y < b.y1 - 30; y += 24) for (let x = b.x0 - 6 + ((y / 24) % 2) * 12; x < b.x1 + 10; x += 24) ell(g, x, y, 2.6, 2.6, yoke, 0);
  // Pewter clasp hooks at the throat
  for (const s of [-1, 1]) ell(g, b.cx + s * 9, b.y0 + 2, 6, 6, "#c9ced6", 2.2);
  // Ribbed hem
  g.fillStyle = yoke; g.fillRect(b.x0 - 24, b.y1 - 40, b.w + 48, 16);
  line(g, [[b.x0 - 24, b.y1 - 40], [b.x1 + 24, b.y1 - 40]], 2.6, FC); line(g, [[b.x0 - 24, b.y1 - 24], [b.x1 + 24, b.y1 - 24]], 2.6, FC);
  g.fillStyle = "#3b3346"; g.fillRect(b.x0 - 24, b.y1 - 24, b.w + 48, 60);
};

HAIR_BEHIND.braids = (g, cx, cy, o) => {
  const c = o.hair ?? "#e8c25a";
  for (const s of [-1, 1]) {
    for (let i = 0; i < 5; i++) ell(g, cx + s * (98 - i * 3), cy + 6 + i * 30, 19 - i, 17, i % 2 ? c : mulc(c, 0.86), 5, s * 0.3);
    ell(g, cx + s * 86, cy + 160, 10, 8, "#d8402f", 3.2);
  }
};
HATS.headband = (g, cx, cy, o) => {
  const hair = o.hair ?? "#e8c25a", band = o.hatCol ?? "#d8402f";
  // Blond hair cap clearing the brows
  const cap = [...qc([cx - 100, cy - 30], [cx - 112, cy - 132], [cx, cy - 128]), ...qc([cx, cy - 128], [cx + 112, cy - 132], [cx + 100, cy - 30]), ...qc([cx + 100, cy - 30], [cx + 84, cy - 80], [cx, cy - 84]), ...qc([cx, cy - 84], [cx - 84, cy - 80], [cx - 100, cy - 30])];
  softShade(g, cap, cx, cy - 96, 100, hair, mulc(hair, 0.78)); inkRing(g, cap, 8, 0.3, Math.PI * 0.5, FC);
  line(g, qc([cx - 40, cy - 120], [cx - 10, cy - 100], [cx - 2, cy - 86]), 3, mulc(hair, 0.7));
  line(g, qc([cx + 40, cy - 120], [cx + 10, cy - 100], [cx + 2, cy - 86]), 3, mulc(hair, 0.7));
  // Knitted red headband with white zig-zag
  const hb = [...qc([cx - 104, cy - 90], [cx, cy - 140], [cx + 104, cy - 90]), ...qc([cx + 104, cy - 66], [cx, cy - 116], [cx - 104, cy - 66])];
  P(g, hb); fillLine(g, band, 4);
  const zz = []; for (let i = 0; i <= 12; i++) { const t = i / 12, x = cx - 96 + t * 192, y = cy - 80 - 44 * Math.sin(t * Math.PI) + (i % 2 ? -6 : 6); zz.push([x, y]); }
  line(g, zz, 3, "#ffffff");
};

// ---------------------------------------------------------------------------------------------
// 3. OLA — burly skeptic with a huge ginger beard, red quilted parka, fur trapper hat
// ---------------------------------------------------------------------------------------------
OUTFIT.parka = (g, b, o) => {
  const c = o.top ?? "#c63b2f";
  g.fillStyle = c; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  // Puffy quilting rows
  for (let y = b.y0 + 36; y < b.y1 - 10; y += 34) line(g, qc([b.x0 - 24, y], [b.cx, y + 10], [b.x1 + 24, y]), 3, mulc(c, 0.68));
  for (let y = b.y0 + 30; y < b.y1 - 10; y += 34) line(g, qc([b.x0 - 10, y], [b.cx, y + 8], [b.x1 + 10, y]), 2, mulc(c, 1.3));
  // Center zipper + chunky pull
  line(g, [[b.cx, b.y0 - 10], [b.cx, b.y1 + 20]], 5, "#2b2b30");
  line(g, [[b.cx, b.y0 - 10], [b.cx, b.y1 + 20]], 2, "#c9ced6");
  P(g, [[b.cx - 6, b.y0 + 70], [b.cx + 6, b.y0 + 70], [b.cx + 5, b.y0 + 92], [b.cx - 5, b.y0 + 92]]); fillLine(g, "#c9ced6", 2.4);
  // Fur-trimmed collar
  for (let i = -4; i <= 4; i++) ell(g, b.cx + i * 15, b.y0 - 4 + Math.abs(i) * 2, 12, 11, i % 2 ? "#efe6d6" : "#ddd0b8", 2.4);
  // Chest patch "NORSK"
  P(g, [[b.cx + 16, b.y0 + 42], [b.cx + 56, b.y0 + 42], [b.cx + 56, b.y0 + 62], [b.cx + 16, b.y0 + 62]]); fillLine(g, "#1f3a6b", 2.4);
  g.fillStyle = "#ffffff"; g.fillRect(b.cx + 30, b.y0 + 42, 6, 20); g.fillRect(b.cx + 16, b.y0 + 49, 40, 6);
  g.fillStyle = "#d8402f"; g.fillRect(b.cx + 32, b.y0 + 42, 2, 20); g.fillRect(b.cx + 16, b.y0 + 51, 40, 2);
};

HATS.trapper = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#5a3d2b", fur = "#e9dcc4";
  // Fur ear flaps hanging at the sides (outside the face)
  for (const s of [-1, 1]) {
    const fl = [[cx + s * 82, cy - 78], [cx + s * 118, cy - 70], [cx + s * 122, cy + 6], ...qc([cx + s * 122, cy + 6], [cx + s * 108, cy + 30], [cx + s * 92, cy + 4]), [cx + s * 90, cy - 70]];
    softShade(g, fl, cx + s * 104, cy - 30, 60, fur, mulc(fur, 0.8)); inkRing(g, fl, 6.5, 0.25, Math.PI * 0.5, FC);
  }
  // Leather dome (bottom cy - 80)
  const d = [[cx - 96, cy - 82], ...qc([cx - 96, cy - 82], [cx - 104, cy - 168], [cx, cy - 166]), ...qc([cx, cy - 166], [cx + 104, cy - 168], [cx + 96, cy - 82])];
  softShade(g, d, cx, cy - 124, 100, mulc(c, 1.3), mulc(c, 0.7)); inkRing(g, d, 8.5, 0.3, Math.PI * 0.5, FC);
  line(g, [[cx, cy - 164], [cx, cy - 104]], 3, mulc(c, 0.6));
  // Fur brim band
  const brim = sup(cx, cy - 92, 110, 18, 2.2, 2.2);
  softShade(g, brim, cx, cy - 92, 100, fur, mulc(fur, 0.82)); inkRing(g, brim, 6, 0.25, Math.PI * 0.5, FC);
  for (let i = -5; i <= 5; i++) line(g, [[cx + i * 18, cy - 102], [cx + i * 18 + 4, cy - 84]], 2, mulc(fur, 0.7));
};

// ---------------------------------------------------------------------------------------------
// 4. SVEN — veteran Krossobanen cable-car operator (forest-green uniform, brass buttons, peaked cap)
// ---------------------------------------------------------------------------------------------
OUTFIT.cable_uniform = (g, b, o) => {
  const c = o.top ?? "#2f5a45", gold = "#e5c158";
  g.fillStyle = c; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  // Double-breasted brass buttons
  for (let y = b.y0 + 40; y <= b.y1 - 60; y += 30) for (const s of [-1, 1]) ell(g, b.cx + s * 22, y, 5.5, 5.5, gold, 2.2);
  // Lapels with white shirt + black tie
  P(g, [[b.cx - 26, b.y0 - 10], [b.cx + 26, b.y0 - 10], [b.cx, b.y0 + 56]]); fillLine(g, "#f4f1ea", 3);
  P(g, [[b.cx - 6, b.y0 + 4], [b.cx + 6, b.y0 + 4], [b.cx + 9, b.y0 + 44], [b.cx, b.y0 + 54], [b.cx - 9, b.y0 + 44]]); fillLine(g, "#1c1f26", 2.6);
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 26, b.y0 - 10], [b.cx + s * 56, b.y0 + 4], [b.cx + s * 34, b.y0 + 40], [b.cx + s * 4, b.y0 + 62]]); fillLine(g, mulc(c, 1.18), 3); }
  // Gold shoulder epaulettes + cable-car badge (tiny gondola)
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 40, b.y0 - 4], [b.cx + s * 76, b.y0 + 2], [b.cx + s * 74, b.y0 + 16], [b.cx + s * 40, b.y0 + 12]]); fillLine(g, gold, 2.4); }
  P(g, [[b.cx - 56, b.y0 + 70], [b.cx - 28, b.y0 + 70], [b.cx - 28, b.y0 + 94], [b.cx - 56, b.y0 + 94]]); fillLine(g, "#d8402f", 2.4);
  line(g, [[b.cx - 60, b.y0 + 66], [b.cx - 24, b.y0 + 62]], 2.4, gold); line(g, [[b.cx - 42, b.y0 + 64], [b.cx - 42, b.y0 + 70]], 2.4, gold);
  // Belt
  g.fillStyle = "#2a1f19"; g.fillRect(b.x0 - 24, b.y1 - 56, b.w + 48, 14);
  P(g, [[b.cx - 10, b.y1 - 58], [b.cx + 10, b.y1 - 58], [b.cx + 10, b.y1 - 40], [b.cx - 10, b.y1 - 40]]); fillLine(g, gold, 2.4);
};

HATS.peaked_cap = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#26473a", gold = "#e5c158";
  for (const s of [-1, 1]) ell(g, cx + s * 94, cy - 22, 16, 26, o.hair ?? "#f2f0ea", 4, s * 0.25);
  // Flat-topped crown (bottom cy - 82)
  const cr = [[cx - 90, cy - 82], [cx - 112, cy - 146], ...qc([cx - 112, cy - 146], [cx, cy - 170], [cx + 112, cy - 146]), [cx + 90, cy - 82]];
  softShade(g, cr, cx, cy - 124, 110, mulc(c, 1.3), mulc(c, 0.7)); inkRing(g, cr, 8.5, 0.3, Math.PI * 0.5, FC);
  P(g, [[cx - 92, cy - 108], [cx + 92, cy - 108], [cx + 90, cy - 84], [cx - 90, cy - 84]]); fillLine(g, "#14241d", 3);
  line(g, [[cx - 88, cy - 101], [cx + 88, cy - 101]], 3.5, gold);
  // Gold winged badge
  ell(g, cx, cy - 128, 11, 11, gold, 3);
  for (const s of [-1, 1]) { P(g, [[cx + s * 8, cy - 132], [cx + s * 40, cy - 140], [cx + s * 34, cy - 124], [cx + s * 8, cy - 122]]); fillLine(g, gold, 2.4); }
  // Glossy black visor (above the brows)
  P(g, [...qc([cx - 84, cy - 84], [cx, cy - 92], [cx + 84, cy - 84]), ...qc([cx + 84, cy - 84], [cx, cy - 62], [cx - 84, cy - 84])]); fillLine(g, "#121418", 3.4);
  line(g, qc([cx - 50, cy - 80], [cx, cy - 76], [cx + 50, cy - 80]), 2.4, "#4a505c");
};

// ---------------------------------------------------------------------------------------------
// 5. LARS — classroom kid with the wristwatch glare trick (mustard sweater vest, messy blond mop)
// ---------------------------------------------------------------------------------------------
OUTFIT.sweater_vest = (g, b, o) => {
  const c = o.top ?? "#e0a52a";
  g.fillStyle = "#f6f3ee"; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  // Shirt collar points
  for (const s of [-1, 1]) { P(g, [[b.cx, b.y0 + 2], [b.cx + s * 32, b.y0 - 8], [b.cx + s * 22, b.y0 + 20]]); fillLine(g, "#ffffff", 2.5); }
  // V-neck argyle vest
  P(g, [[b.x0 - 24, b.y0 + 4], [b.cx - 20, b.y0 + 4], [b.cx, b.y0 + 52], [b.cx + 20, b.y0 + 4], [b.x1 + 24, b.y0 + 4], [b.x1 + 24, b.y1 - 30], [b.x0 - 24, b.y1 - 30]]);
  fillLine(g, c, 3.2);
  clip(g, [[b.x0 - 24, b.y0 + 4], [b.cx - 20, b.y0 + 4], [b.cx, b.y0 + 52], [b.cx + 20, b.y0 + 4], [b.x1 + 24, b.y0 + 4], [b.x1 + 24, b.y1 - 30], [b.x0 - 24, b.y1 - 30]], () => {
    for (let y = b.y0 + 60; y < b.y1; y += 44) for (let x = b.x0 - 30 + ((y / 44) % 2) * 22; x < b.x1 + 30; x += 44) { P(g, [[x, y - 18], [x + 14, y], [x, y + 18], [x - 14, y]]); fillLine(g, mulc(c, 0.8), 0); }
    for (let k = -4; k <= 4; k++) line(g, [[b.cx + k * 30, b.y0 + 40], [b.cx + k * 30 + 60, b.y1]], 1.6, "#7a3b1d");
  });
  g.fillStyle = o.pants ?? "#3b4f7a"; g.fillRect(b.x0 - 24, b.y1 - 30, b.w + 48, 70);
  line(g, [[b.x0 - 24, b.y1 - 30], [b.x1 + 24, b.y1 - 30]], 3);
};
HATS.mop = (g, cx, cy, o) => {
  const c = o.hair ?? "#f0cf63";
  const pts = []; for (let i = 0; i <= 14; i++) { const a = (192 + i * 156 / 14) * D2R, r = i % 2 ? 104 : 124; pts.push([cx + Math.cos(a) * r, cy - 40 + Math.sin(a) * r * 0.82]); }
  pts.push(...qc([cx + 100, cy - 52], [cx + 30, cy - 92], [cx - 20, cy - 80]), ...qc([cx - 20, cy - 80], [cx - 70, cy - 96], [cx - 100, cy - 52]));
  softShade(g, pts, cx, cy - 100, 110, c, mulc(c, 0.78)); P(g, pts); fillLine(g, null, 6.5);
  line(g, qc([cx - 30, cy - 120], [cx + 10, cy - 134], [cx + 50, cy - 118]), 3.2, mulc(c, 1.2));
};

// ---------------------------------------------------------------------------------------------
// 6. ASTRID — classmate who gets the glare in her face (red pinafore, twin dark buns)
// ---------------------------------------------------------------------------------------------
OUTFIT.pinafore = (g, b, o) => {
  const c = o.top ?? "#c2364a";
  g.fillStyle = "#f6f3ee"; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  // Peter-pan collar
  for (const s of [-1, 1]) ell(g, b.cx + s * 18, b.y0 + 4, 20, 12, "#ffffff", 2.6, s * 0.3);
  // Pinafore bib + straps + skirt
  P(g, [[b.cx - 40, b.y0 + 40], [b.cx + 40, b.y0 + 40], [b.cx + 44, b.y0 + 110], [b.x1 + 24, b.y0 + 120], [b.x1 + 24, b.y1 + 30], [b.x0 - 24, b.y1 + 30], [b.x0 - 24, b.y0 + 120], [b.cx - 44, b.y0 + 110]]);
  fillLine(g, c, 3.2);
  for (const s of [-1, 1]) { line(g, [[b.cx + s * 34, b.y0 + 44], [b.cx + s * 46, b.y0 - 6]], 13, FC); line(g, [[b.cx + s * 34, b.y0 + 44], [b.cx + s * 46, b.y0 - 6]], 8, c); ell(g, b.cx + s * 32, b.y0 + 50, 6, 6, "#f2c14e", 2.2); }
  // Embroidered flower on the bib
  for (let k = 0; k < 5; k++) { const a = k * Math.PI * 0.4; ell(g, b.cx + Math.cos(a) * 9, b.y0 + 74 + Math.sin(a) * 9, 6, 6, "#ffffff", 1.6); }
  ell(g, b.cx, b.y0 + 74, 5, 5, "#f2c14e", 1.6);
  for (let x = b.x0 - 10; x < b.x1 + 20; x += 26) line(g, [[x, b.y1 - 20], [x + 8, b.y1 + 30]], 2, mulc(c, 0.75));
};
HAIR_BEHIND.twinbuns = (g, cx, cy, o) => { const c = o.hair ?? "#3a2419"; for (const s of [-1, 1]) ell(g, cx + s * 86, cy - 100, 40, 36, c, 6); };
HATS.twinbuns = (g, cx, cy, o) => {
  const c = o.hair ?? "#3a2419";
  const cap = [...qc([cx - 100, cy - 26], [cx - 110, cy - 130], [cx, cy - 126]), ...qc([cx, cy - 126], [cx + 110, cy - 130], [cx + 100, cy - 26]), ...qc([cx + 100, cy - 26], [cx + 70, cy - 84], [cx + 6, cy - 82]), ...qc([cx + 6, cy - 82], [cx - 70, cy - 84], [cx - 100, cy - 26])];
  softShade(g, cap, cx, cy - 96, 100, c, mulc(c, 0.7)); inkRing(g, cap, 8, 0.3, Math.PI * 0.5, FC);
  line(g, [[cx + 4, cy - 124], [cx + 6, cy - 84]], 3, mulc(c, 1.6));
  for (const s of [-1, 1]) ell(g, cx + s * 70, cy - 116, 12, 8, "#f2c14e", 3);
};

// ---------------------------------------------------------------------------------------------
// 7. KARI — the town mayor in a long camel coat, gold chain of office, fur pom hat
// ---------------------------------------------------------------------------------------------
OUTFIT.mayor_coat = (g, b, o) => {
  const c = o.top ?? "#a8743f", gold = "#f0c24b";
  g.fillStyle = c; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  for (const s of [-1, 1]) { P(g, [[b.cx + s * 4, b.y0 - 10], [b.cx + s * 50, b.y0 + 4], [b.cx + s * 30, b.y0 + 60], [b.cx + s * 6, b.y1 + 20]]); fillLine(g, mulc(c, 1.15), 3); }
  for (let y = b.y0 + 70; y <= b.y1 - 20; y += 34) ell(g, b.cx + 14, y, 5.5, 5.5, "#3a2419", 2);
  // Gold chain of office with town medallion (a little sun!)
  line(g, qc([b.cx - 52, b.y0 + 2], [b.cx, b.y0 + 72], [b.cx + 52, b.y0 + 2]), 6, gold);
  line(g, qc([b.cx - 52, b.y0 + 2], [b.cx, b.y0 + 72], [b.cx + 52, b.y0 + 2]), 2, "#9a6a14");
  ell(g, b.cx, b.y0 + 84, 16, 16, gold, 3);
  for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; line(g, [[b.cx + Math.cos(a) * 18, b.y0 + 84 + Math.sin(a) * 18], [b.cx + Math.cos(a) * 25, b.y0 + 84 + Math.sin(a) * 25]], 3, gold); }
  // Plaid scarf
  P(g, [...qc([b.cx - 50, b.y0 - 8], [b.cx, b.y0 + 20], [b.cx + 50, b.y0 - 8]), [b.cx + 50, b.y0 + 10], ...qc([b.cx + 50, b.y0 + 10], [b.cx, b.y0 + 40], [b.cx - 50, b.y0 + 10])]);
  fillLine(g, "#2f5a45", 3);
  for (const dx of [-30, 0, 30]) line(g, [[b.cx + dx, b.y0 - 2], [b.cx + dx, b.y0 + 30]], 2.4, "#d8402f");
};
HATS.pomhat = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#f2f0ea", hair = o.hair ?? "#9b5a32";
  for (const s of [-1, 1]) ell(g, cx + s * 92, cy - 20, 16, 30, hair, 4.5, s * 0.25);
  const d = [[cx - 98, cy - 80], ...qc([cx - 98, cy - 80], [cx - 108, cy - 170], [cx, cy - 172]), ...qc([cx, cy - 172], [cx + 108, cy - 170], [cx + 98, cy - 80])];
  softShade(g, d, cx, cy - 124, 100, c, mulc(c, 0.8)); inkRing(g, d, 8.5, 0.3, Math.PI * 0.5, FC);
  clip(g, d, () => { for (let i = -6; i <= 6; i++) line(g, [[cx + i * 16, cy - 84], [cx + i * 13, cy - 172]], 2, mulc(c, 0.86)); });
  const cuff = sup(cx, cy - 90, 106, 16, 2.2, 2.2); P(g, cuff); fillLine(g, "#2f5a45", 5);
  ell(g, cx, cy - 184, 26, 22, "#d8402f", 5);
};

// ---------------------------------------------------------------------------------------------
// PROPS
// ---------------------------------------------------------------------------------------------
PROPS.handmirror = (g, x, y) => {
  g.save(); g.translate(x, y); g.rotate(-0.2);
  line(g, [[0, 6], [0, 46]], 11, FC); line(g, [[0, 6], [0, 46]], 6.5, "#c99738");
  ell(g, 0, -30, 30, 36, "#c99738", 5);
  ell(g, 0, -30, 22, 28, "#bfe8ff", 3);
  line(g, [[-10, -44], [6, -50]], 4, "#ffffff"); line(g, [[-12, -32], [-4, -36]], 3, "#ffffff");
  g.restore();
};
PROPS.comb = (g, x, y) => {
  g.save(); g.translate(x, y); g.rotate(-0.5);
  P(g, [[-50, -12], [50, -12], [50, 2], [-50, 2]]); fillLine(g, "#e56aa0", 3.5);
  for (let k = -46; k <= 46; k += 9) line(g, [[k, 2], [k, 22]], 4, FC);
  for (let k = -46; k <= 46; k += 9) line(g, [[k, 3], [k, 20]], 2, "#e56aa0");
  g.restore();
};
PROPS.watch = (g, x, y) => {
  // Wristwatch strapped on the wrist, face flashing a glint star
  ell(g, x, y + 4, 15, 9, "#3a2419", 3);
  ell(g, x, y - 2, 13, 13, "#e5c158", 3.5);
  ell(g, x, y - 2, 8.5, 8.5, "#eaf7ff", 2);
  for (let a = 0; a < 4; a++) { const r = a * Math.PI / 2 + 0.4; line(g, [[x + 6 + Math.cos(r) * 8, y - 24 + Math.sin(r) * 8], [x + 6 + Math.cos(r) * 22, y - 24 + Math.sin(r) * 22]], 4, "#fff6b0"); }
  ell(g, x + 6, y - 24, 6, 6, "#ffffff", 0);
};
PROPS.lantern = (g, x, y) => {
  line(g, qc([x - 14, y], [x, y - 22], [x + 14, y]), 3.6);
  P(g, [[x - 20, y + 6], [x + 20, y + 6], [x + 16, y + 14], [x - 16, y + 14]]); fillLine(g, "#2b2b30", 3);
  P(g, [[x - 16, y + 14], [x + 16, y + 14], [x + 18, y + 58], [x - 18, y + 58]]); fillLine(g, "#ffd46b", 3.4);
  ell(g, x, y + 38, 6, 10, "#ff9b2e", 0);
  for (const s of [-1, 0, 1]) line(g, [[x + s * 10, y + 14], [x + s * 11, y + 58]], 2.4, "#2b2b30");
  P(g, [[x - 22, y + 58], [x + 22, y + 58], [x + 22, y + 66], [x - 22, y + 66]]); fillLine(g, "#2b2b30", 3);
};
PROPS.blueprint = (g, x, y) => {
  g.save(); g.translate(x, y); g.rotate(-0.12);
  P(g, [[-56, -46], [56, -46], [56, 34], [-56, 34]]); fillLine(g, "#2f6fb5", 3.5);
  for (let k = -40; k <= 40; k += 16) line(g, [[k, -42], [k, 30]], 1, "rgba(255,255,255,0.35)");
  // Mountain + mirror + beam sketch
  line(g, [[-50, 26], [-20, -20], [6, 26]], 2.6, "#ffffff");
  P(g, [[-26, -26], [-12, -30], [-10, -18], [-24, -14]]); fillLine(g, "#cfefff", 2);
  g.setLineDash([5, 4]); line(g, [[-14, -20], [36, 22]], 2.4, "#ffe36b"); g.setLineDash([]);
  ell(g, 40, -30, 9, 9, "#ffe36b", 2);
  for (const s of [-1, 1]) ell(g, s * 56, -6, 7, 42, "#e9f2fb", 3);
  g.restore();
};
PROPS.mug = (g, x, y) => {
  P(g, [[x - 16, y - 22], [x + 16, y - 22], [x + 14, y + 20], [x - 14, y + 20]]); fillLine(g, "#d8402f", 3.4);
  ell(g, x + 20, y - 2, 9, 11, null, 4.5);
  g.fillStyle = "#ffffff"; g.fillRect(x - 15, y - 6, 30, 7);
  for (const dx of [-6, 6]) line(g, qc([x + dx, y - 30], [x + dx + 6, y - 42], [x + dx, y - 54]), 2.6, "rgba(255,255,255,0.85)");
};
PROPS.shovel = (g, x, y) => {
  line(g, [[x, y - 70], [x, y + 120]], 10); line(g, [[x, y - 70], [x, y + 120]], 5.5, "#a8743f");
  P(g, [[x - 14, y - 78], [x + 14, y - 78], [x + 14, y - 66], [x - 14, y - 66]]); fillLine(g, "#2b2b30", 3);
  P(g, [[x - 34, y + 116], [x + 34, y + 116], [x + 30, y + 170], [x - 30, y + 170]]); fillLine(g, "#d8402f", 3.6);
  for (let k = 0; k < 3; k++) ell(g, x - 16 + k * 16, y + 118, 12, 7, "#ffffff", 2);
};
PROPS.ticket = (g, x, y) => {
  g.save(); g.translate(x, y); g.rotate(0.15);
  P(g, [[-26, -16], [26, -16], [26, 16], [-26, 16]]); fillLine(g, "#f2c14e", 3);
  line(g, [[-12, -16], [-12, 16]], 2, FC); ell(g, 8, 0, 6, 6, "#d8402f", 1.6);
  g.restore();
};

export const CAST = {
  martin: { o: { outfit: "artist_smock", hat: "beret", top: "#2f7f9e", scarf: "#d8402f", hatCol: "#2a2430", hair: "#5a3b2a", glasses: "round", goatee: "#5a3b2a" }, opts: { expr: "grin", L: "hold", propL: "blueprint", R: "point" } },
  ingrid: { o: { outfit: "lusekofte", hat: "headband", hairStyle: "braids", top: "#1f3a6b", hair: "#e8c25a", hatCol: "#d8402f" }, opts: { expr: "smile", L: "hold", propL: "lantern", R: "wave" } },
  ola:    { o: { outfit: "parka", hat: "trapper", top: "#c63b2f", hatCol: "#5a3d2b", beard: "#c96a2b" }, opts: { expr: "laugh", L: "hip", R: "holdUp", propR: "comb" } },
  sven:   { o: { outfit: "cable_uniform", hat: "peaked_cap", top: "#2f5a45", hatCol: "#26473a", hair: "#f2f0ea", moustache: "#f2f0ea" }, opts: { expr: "smugsmile", L: "hip", R: "thumb", propR: "ticket" } },
  lars:   { o: { kid: true, outfit: "sweater_vest", hat: "mop", top: "#e0a52a", hair: "#f0cf63", pants: "#3b4f7a" }, opts: { expr: "smirk", L: "hang", R: "holdUp", propR: "watch" } },
  astrid: { o: { kid: true, outfit: "pinafore", hat: "twinbuns", hairStyle: "twinbuns", top: "#c2364a", hair: "#3a2419" }, opts: { expr: "nervous", L: "mouth", R: "hang" } },
  kari:   { o: { outfit: "mayor_coat", hat: "pomhat", top: "#a8743f", hatCol: "#f2f0ea", hair: "#9b5a32" }, opts: { expr: "beam", L: "hold", propL: "mug", R: "wave" } },
};
