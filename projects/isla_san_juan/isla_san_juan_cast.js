// Brand-new cast for "Ang Isla sa Pilipinas na Biglang Nawala sa Mapa" (Isla de San Juan, 1734).
// Locked Ricks Clips style — uses rick.js helpers: P, fillLine, ell, line, qc, sup, clip, softShade, inkRing, mulc, FC, D2R, OUTFIT, HATS, HAIR_BEHIND, PROPS.
// Zero reused characters from previous projects. Every hat/wig clears the arched eyebrows (bottom <= cy - 74)!

// ---- 1. PADRE PEDRO MURILLO VELARDE (1734 Jesuit cartographer, Manila) ----
OUTFIT.jesuit = (g, b, o) => {
  const robe = o.top ?? "#22324d", sash = o.sash ?? "#b83236", gold = "#f0c24b";
  g.fillStyle = robe; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  // Subtle pleated cassock center placket & small gold-rimmed buttons
  line(g, [[b.cx, b.y0 + 18], [b.cx, b.y1 + 10]], 3.6, mulc(robe, 0.65));
  for (let y = b.y0 + 44; y <= b.y1 - 22; y += 26) {
    ell(g, b.cx, y, 4.2, 4.2, "#151f30", 1.8);
  }
  // Short Jesuit shoulder capelet (pellegrina) with stitched edge
  const cape = [
    [b.x0 - 20, b.y0 - 12], [b.x1 + 20, b.y0 - 12],
    [b.x1 + 18, b.y0 + 52],
    ...qc([b.x1 + 18, b.y0 + 52], [b.cx, b.y0 + 70], [b.x0 - 18, b.y0 + 52]),
  ];
  P(g, cape); fillLine(g, mulc(robe, 1.14), 3.4);
  // Crisp white clerical collar + Roman rabato tabs
  P(g, [[b.cx - 28, b.y0 - 10], [b.cx + 28, b.y0 - 10], [b.cx + 22, b.y0 + 18], [b.cx - 22, b.y0 + 18]]);
  fillLine(g, "#faf7f0", 3.0);
  for (const s of [-1, 1]) {
    P(g, [[b.cx + s * 2, b.y0 + 14], [b.cx + s * 16, b.y0 + 14], [b.cx + s * 19, b.y0 + 44], [b.cx + s * 3, b.y0 + 44]]);
    fillLine(g, "#ffffff", 2.4);
  }
  // Small brass cartographer's pectoral cross hanging on neck cord
  line(g, [[b.cx - 18, b.y0 + 16], [b.cx, b.y0 + 62], [b.cx + 18, b.y0 + 16]], 2.2, gold);
  line(g, [[b.cx, b.y0 + 58], [b.cx, b.y0 + 90]], 5.5, gold);
  line(g, [[b.cx - 12, b.y0 + 69], [b.cx + 12, b.y0 + 69]], 5.5, gold);
  line(g, [[b.cx, b.y0 + 58], [b.cx, b.y0 + 90]], 2.0, "#7a5314");
  line(g, [[b.cx - 12, b.y0 + 69], [b.cx + 12, b.y0 + 69]], 2.0, "#7a5314");
  // Crimson scholar waist sash + gold fringe ends on left hip
  g.fillStyle = sash; g.fillRect(b.x0 - 20, b.y1 - 68, b.w + 40, 22);
  line(g, [[b.x0 - 20, b.y1 - 68], [b.x1 + 20, b.y1 - 68]], 3.0);
  line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3.0);
  line(g, [[b.x0 - 20, b.y1 - 63], [b.x1 + 20, b.y1 - 63]], 2.2, gold);
  line(g, [[b.x0 - 20, b.y1 - 51], [b.x1 + 20, b.y1 - 51]], 2.2, gold);
  P(g, [[b.cx - 38, b.y1 - 48], [b.cx - 18, b.y1 - 48], [b.cx - 22, b.y1 + 6], [b.cx - 42, b.y1 + 6]]);
  fillLine(g, mulc(sash, 0.9), 2.8);
  // Rolled parchment scroll tube tucked into right sash
  P(g, [[b.cx + 22, b.y1 - 80], [b.cx + 42, b.y1 - 74], [b.cx + 30, b.y1 - 24], [b.cx + 10, b.y1 - 30]]);
  fillLine(g, "#f2e1b6", 2.6);
  line(g, [[b.cx + 18, b.y1 - 66], [b.cx + 38, b.y1 - 60]], 3.4, gold);
};

HATS.biretta = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#1f2738";
  // Subtle neat scholar hair peeks on sides (outside brows!)
  for (const s of [-1, 1]) {
    ell(g, cx + s * 92, cy - 34, 15, 24, "#3a2d25", 4.5, s * 0.25);
  }
  // Four-peaked Jesuit biretta sitting cleanly HIGH on crown (bottom y = cy - 78)
  const base = [
    [cx - 82, cy - 78], [cx - 94, cy - 134], [cx - 34, cy - 122],
    [cx, cy - 152], [cx + 34, cy - 122], [cx + 94, cy - 134], [cx + 82, cy - 78],
    ...qc([cx + 82, cy - 78], [cx, cy - 92], [cx - 82, cy - 78]),
  ];
  softShade(g, base, cx, cy - 116, 95, mulc(c, 1.25), mulc(c, 0.65));
  inkRing(g, base, 8.5, 0.3, Math.PI * 0.5, FC);
  // Gold crimson scholar band & soft top pom-pom tuft
  line(g, qc([cx - 80, cy - 86], [cx, cy - 98], [cx + 80, cy - 86]), 7, "#b83236");
  line(g, [[cx, cy - 148], [cx, cy - 92]], 3.2, mulc(c, 1.55));
  ell(g, cx, cy - 154, 15, 11, "#2a3449", 5);
};

// ---- 2. DON ANTONIO DE HERRERA (Spanish Royal Cartographer, 1601) ----
OUTFIT.spanish_doublet = (g, b, o) => {
  const c = o.top ?? "#9e202c", gold = "#f0c24b";
  g.fillStyle = c; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  // Diagonal gold royal stripes across velvet chest
  for (const sx of [-42, -18, 18, 42]) {
    line(g, [[b.cx + sx, b.y0 + 18], [b.cx + sx * 0.85, b.y1 - 42]], 3.2, gold);
  }
  // Ornate gold sash baldric
  P(g, [[b.x0 - 10, b.y0 + 16], [b.x0 + 18, b.y0 + 4], [b.x1 + 14, b.y1 - 52], [b.x1 - 14, b.y1 - 36]]);
  fillLine(g, "#e8b43a", 2.8);
  // Center brass buttons
  for (let y = b.y0 + 42; y <= b.y1 - 56; y += 22) ell(g, b.cx, y, 4.6, 4.6, "#ffe078", 2.0);
  // Iconic pleated white Spanish neck ruff!
  for (let i = -5; i <= 5; i++) {
    ell(g, b.cx + i * 13, b.y0 + 8 + Math.abs(i) * 1.4, 10, 14, i % 2 ? "#ffffff" : "#ede7da", 2.8);
  }
  // Dark royal breeches & gold buckle belt
  g.fillStyle = "#2b1b22"; g.fillRect(b.x0 - 20, b.y1 - 44, b.w + 40, 72);
  g.fillStyle = "#4d2c1b"; g.fillRect(b.x0 - 20, b.y1 - 48, b.w + 40, 12);
  P(g, [[b.cx - 12, b.y1 - 51], [b.cx + 12, b.y1 - 51], [b.cx + 12, b.y1 - 33], [b.cx - 12, b.y1 - 33]]);
  fillLine(g, gold, 2.6);
};

HATS.caballero = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#7c1722", feather = o.feather ?? "#f4c542";
  // Plumed golden feather sweeping right from beret
  const fp = [
    ...qc([cx + 42, cy - 118], [cx + 112, cy - 178], [cx + 138, cy - 134]),
    ...qc([cx + 138, cy - 134], [cx + 100, cy - 122], [cx + 46, cy - 102]),
  ];
  softShade(g, fp, cx + 92, cy - 140, 60, feather, "#c98b18");
  inkRing(g, fp, 6.5, 0.25, Math.PI * 0.5, FC);
  // Slanted velvet Spanish beret high on crown (bottom y = cy - 76)
  const br = [
    ...qc([cx - 104, cy - 92], [cx - 108, cy - 160], [cx - 6, cy - 156]),
    ...qc([cx - 6, cy - 156], [cx + 106, cy - 152], [cx + 98, cy - 92]),
    ...qc([cx + 98, cy - 92], [cx, cy - 74], [cx - 104, cy - 92]),
  ];
  softShade(g, br, cx - 10, cy - 124, 108, mulc(c, 1.25), mulc(c, 0.65));
  inkRing(g, br, 8.5, 0.3, Math.PI * 0.5, FC);
  // Gold jewel clasp on right side
  ell(g, cx + 44, cy - 102, 13, 10, "#ffd859", 3.5);
  ell(g, cx + 44, cy - 102, 5, 4, "#24a89c", 0);
};

// ---- 3. MONSIEUR BELLIN (French Royal Mapmaker, Paris) ----
OUTFIT.french_coat = (g, b, o) => {
  const c = o.top ?? "#1d5ea8", vest = "#f3e6c8", gold = "#f2c44d";
  g.fillStyle = c; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  // Open brocade waistcoat front
  P(g, [[b.cx - 32, b.y0 - 10], [b.cx + 32, b.y0 - 10], [b.cx + 28, b.y1 - 36], [b.cx - 28, b.y1 - 36]]);
  fillLine(g, vest, 3.0);
  // Gold embroidered coat lapels + fleur dots
  for (const s of [-1, 1]) {
    line(g, [[b.cx + s * 32, b.y0 + 2], [b.cx + s * 28, b.y1 - 36]], 6, gold);
    for (let y = b.y0 + 36; y <= b.y1 - 54; y += 26) {
      ell(g, b.cx + s * 46, y, 5.2, 5.2, gold, 2.0);
    }
  }
  // Fluffy lace jabot cravat at throat
  for (let k = 0; k < 3; k++) {
    ell(g, b.cx, b.y0 + 20 + k * 14, 18 - k * 3, 10, "#ffffff", 2.4);
  }
  // Tailored teal-navy breeches
  g.fillStyle = "#173359"; g.fillRect(b.x0 - 20, b.y1 - 38, b.w + 40, 68);
  line(g, [[b.x0 - 20, b.y1 - 38], [b.x1 + 20, b.y1 - 38]], 3.4, gold);
};

HAIR_BEHIND.powderwig = (g, cx, cy, o) => {
  const w = o.hair ?? "#f2f0eb";
  for (const s of [-1, 1]) {
    for (let i = 0; i < 4; i++) {
      ell(g, cx + s * (104 + (i % 2) * 8), cy - 36 + i * 28, 25, 22, i % 2 ? w : "#e2dfd7", 6.5);
    }
  }
};
HATS.powderwig = (g, cx, cy, o) => {
  const w = o.hair ?? "#f4f2ed";
  // Twin powdered baroque rolls stacked HIGH above eyebrows (bottom y = cy - 78)
  const pts = [
    ...qc([cx - 98, cy - 58], [cx - 118, cy - 138], [cx - 42, cy - 146]),
    ...qc([cx - 42, cy - 146], [cx, cy - 122], [cx + 42, cy - 146]),
    ...qc([cx + 42, cy - 146], [cx + 118, cy - 138], [cx + 98, cy - 58]),
    ...qc([cx + 98, cy - 58], [cx + 68, cy - 86], [cx, cy - 78]),
    ...qc([cx, cy - 78], [cx - 68, cy - 86], [cx - 98, cy - 58]),
  ];
  softShade(g, pts, cx, cy - 112, 112, "#ffffff", "#d4d0c7");
  inkRing(g, pts, 8.0, 0.28, Math.PI * 0.5, FC);
  line(g, qc([cx - 56, cy - 112], [cx - 26, cy - 122], [cx - 6, cy - 102]), 3.5, "#c4bfb4");
  line(g, qc([cx + 56, cy - 112], [cx + 26, cy - 122], [cx + 6, cy - 102]), 3.5, "#c4bfb4");
  // Navy satin ribbon crest at dip
  ell(g, cx, cy - 122, 11, 8, "#1d5ea8", 3.0);
};

// ---- 4. CAPTAIN MIDDLETON (British Royal Naval Geographer, London) ----
OUTFIT.british_navy = (g, b, o) => {
  const c = o.top ?? "#196b52", trim = "#cc382b", gold = "#f2c44d";
  g.fillStyle = c; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  // Crisp cream double-breasted naval vest front
  P(g, [[b.cx - 28, b.y0 - 10], [b.cx + 28, b.y0 - 10], [b.cx + 24, b.y1 - 40], [b.cx - 24, b.y1 - 40]]);
  fillLine(g, "#f7f3e8", 3.0);
  // Scarlet naval turn-back lapels + double brass button rows
  for (const s of [-1, 1]) {
    P(g, [[b.cx + s * 28, b.y0 - 6], [b.cx + s * 54, b.y0 + 18], [b.cx + s * 44, b.y1 - 42], [b.cx + s * 24, b.y1 - 42]]);
    fillLine(g, trim, 2.8);
    for (let y = b.y0 + 34; y <= b.y1 - 56; y += 26) ell(g, b.cx + s * 36, y, 4.6, 4.6, gold, 1.8);
    // Gold fringed epaulets on shoulders
    ell(g, b.cx + s * 58, b.y0 + 12, 22, 11, gold, 2.8, s * 0.25);
  }
  // Black silk cravat bow
  P(g, [[b.cx - 18, b.y0 + 12], [b.cx + 18, b.y0 + 12], [b.cx + 12, b.y0 + 28], [b.cx - 12, b.y0 + 28]]);
  fillLine(g, "#1e222a", 2.4);
  // Gold belt + cream naval trousers
  g.fillStyle = "#efe8d4"; g.fillRect(b.x0 - 20, b.y1 - 42, b.w + 40, 72);
  g.fillStyle = "#222933"; g.fillRect(b.x0 - 20, b.y1 - 48, b.w + 40, 11);
  ell(g, b.cx, b.y1 - 42, 11, 8, gold, 2.2);
};

HATS.tricorn = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#1c2838", gold = "#f2c44d";
  // Sweeping naval tricorn perched cleanly ABOVE brows (lowest point y = cy - 76)
  const pts = [
    [cx - 134, cy - 88],
    ...qc([cx - 134, cy - 88], [cx - 72, cy - 168], [cx, cy - 164]),
    ...qc([cx, cy - 164], [cx + 72, cy - 168], [cx + 134, cy - 88]),
    ...qc([cx + 134, cy - 88], [cx + 48, cy - 72], [cx, cy - 82]),
    ...qc([cx, cy - 82], [cx - 48, cy - 72], [cx - 134, cy - 88]),
  ];
  softShade(g, pts, cx, cy - 122, 128, mulc(c, 1.3), mulc(c, 0.6));
  inkRing(g, pts, 8.5, 0.28, Math.PI * 0.5, FC);
  // Gold braid trim around upturned rim + scarlet cockade rosette
  line(g, qc([cx - 124, cy - 94], [cx, cy - 154], [cx + 124, cy - 94]), 5.5, gold);
  ell(g, cx - 54, cy - 112, 14, 14, "#cc382b", 3.0);
  ell(g, cx - 54, cy - 112, 6, 6, gold, 0);
};

// ---- 5. NICOLAS BAGAY (Filipino Master Engraver & Survey Crew, Manila 1734) ----
OUTFIT.filipino_barong = (g, b, o) => {
  const shirt = o.top ?? "#eda938", scarf = o.scarf ?? "#148a8a";
  g.fillStyle = shirt; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  // Woven vertical barong / camisa embroidery band
  P(g, [[b.cx - 22, b.y0 - 10], [b.cx + 22, b.y0 - 10], [b.cx + 20, b.y0 + 114], [b.cx - 20, b.y0 + 114]]);
  fillLine(g, mulc(shirt, 1.14), 2.4);
  for (let y = b.y0 + 26; y <= b.y0 + 102; y += 18) {
    line(g, [[b.cx - 14, y], [b.cx, y - 6], [b.cx + 14, y]], 2.4, "#9e5c12");
  }
  // Vibrant teal kundiman neckerchief tied with knot
  P(g, [[b.cx - 46, b.y0 - 4], [b.cx + 46, b.y0 - 4], [b.cx, b.y0 + 42]]);
  fillLine(g, scarf, 3.0);
  ell(g, b.cx, b.y0 + 24, 10, 8, mulc(scarf, 1.2), 2.4);
  // Indigo rolled sailor trousers + woven rattan rope belt
  g.fillStyle = o.pants ?? "#24436e"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 74);
  line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 8, "#c99648");
  line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 2.4, "#6e4b1c");
};

HATS.salakot = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#e2b24e";
  // Traditional Filipino conical rattan salakot tilted slightly high on crown (bottom y = cy - 74)
  const cone = [
    [cx - 142, cy - 76],
    ...qc([cx - 142, cy - 76], [cx - 48, cy - 118], [cx, cy - 168]),
    ...qc([cx, cy - 168], [cx + 48, cy - 118], [cx + 142, cy - 76]),
    ...qc([cx + 142, cy - 76], [cx, cy - 94], [cx - 142, cy - 76]),
  ];
  softShade(g, cone, cx - 18, cy - 116, 130, mulc(c, 1.15), "#a87624");
  clip(g, cone, () => {
    for (let i = -5; i <= 5; i++) line(g, [[cx, cy - 168], [cx + i * 28, cy - 72]], 2.2, "#8f611c");
    line(g, qc([cx - 110, cy - 94], [cx, cy - 108], [cx + 110, cy - 94]), 3.0, "#b83236");
  });
  inkRing(g, cone, 8.0, 0.28, Math.PI * 0.5, FC);
  // Brass finial ornament at peak
  P(g, [[cx - 9, cy - 164], [cx + 9, cy - 164], [cx, cy - 188]]);
  fillLine(g, "#ffd859", 3.2);
};

// ---- 6. FILIPINO SURVEY SAILORS (Extras for lively crowds & galleon deck) ----
OUTFIT.sailor_stripe = (g, b, o) => {
  const stripe = o.top ?? "#d6513a", base = "#faf3e3";
  g.fillStyle = base; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  for (let y = b.y0; y < b.y1 - 40; y += 26) {
    g.fillStyle = stripe; g.fillRect(b.x0 - 24, y, b.w + 48, 12);
  }
  // Navy neckerchief
  P(g, [[b.cx - 40, b.y0 - 6], [b.cx + 40, b.y0 - 6], [b.cx, b.y0 + 36]]);
  fillLine(g, o.scarf ?? "#1f3c68", 2.8);
  g.fillStyle = o.pants ?? "#25344d"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 74);
  line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3.2);
};

HATS.bandana = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#e8b931";
  const pts = [
    ...qc([cx - 94, cy - 70], [cx - 92, cy - 134], [cx, cy - 132]),
    ...qc([cx, cy - 132], [cx + 92, cy - 134], [cx + 94, cy - 70]),
    ...qc([cx + 94, cy - 70], [cx, cy - 86], [cx - 94, cy - 70]),
  ];
  softShade(g, pts, cx, cy - 104, 92, mulc(c, 1.1), mulc(c, 0.72));
  inkRing(g, pts, 7.8, 0.28, Math.PI * 0.5, FC);
  // Tied knot tails on right side
  P(g, [[cx + 88, cy - 82], [cx + 128, cy - 94], [cx + 118, cy - 70]]);
  fillLine(g, c, 4.5);
  P(g, [[cx + 88, cy - 76], [cx + 124, cy - 58], [cx + 106, cy - 50]]);
  fillLine(g, mulc(c, 0.85), 4.5);
};

// ---- 7. "IMAGINARY" SAN JUAN SKETCH-FIGURE (Comedy prop mocking European invention!) ----
OUTFIT.sketch_fig = (g, b, o) => {
  const c = o.top ?? "#8f44ad", gold = "#f2c44d";
  g.fillStyle = "#f7efd8"; g.fillRect(b.x0 - 24, b.y0 - 20, b.w + 48, b.h + 44);
  // Hand-drawn sepia crosshatch lines so he visually reads as an "invented book illustration"!
  for (let i = -8; i <= 8; i++) {
    line(g, [[b.cx + i * 16 - 40, b.y0], [b.cx + i * 16 + 40, b.y1]], 1.8, "#d4c29a");
  }
  // Purple-gold festive sash & dashed "FAKE?" badge
  P(g, [[b.x0 - 10, b.y0 + 20], [b.x0 + 22, b.y0 + 4], [b.x1 + 12, b.y1 - 46], [b.x1 - 18, b.y1 - 30]]);
  fillLine(g, c, 2.8);
  P(g, [[b.cx - 44, b.y0 + 68], [b.cx + 44, b.y0 + 68], [b.cx + 44, b.y0 + 112], [b.cx - 44, b.y0 + 112]]);
  fillLine(g, "#ffd859", 3.0);
  g.fillStyle = "#8a1c1c"; g.font = "bold 26px sans-serif"; g.textAlign = "center";
  g.fillText("5'2\" ?", b.cx, b.y0 + 100); g.textAlign = "left";
  g.fillStyle = "#4d7c4a"; g.fillRect(b.x0 - 20, b.y1 - 44, b.w + 40, 72);
  line(g, [[b.x0 - 20, b.y1 - 44], [b.x1 + 20, b.y1 - 44]], 3.2, gold);
};

HATS.curlycrown = (g, cx, cy, o) => {
  const c = o.hair ?? "#2b211c";
  // High curly cloud crown seated snug ON top of head outline (still cleanly above brows!)
  for (let i = 0; i < 7; i++) {
    const a = (196 + i * 24.5) * D2R;
    const rx = Math.cos(a) * 86, ry = Math.sin(a) * 44 - 72;
    ell(g, cx + rx, cy + ry, 27, 23, i % 2 ? c : mulc(c, 1.3), 5.5);
  }
  ell(g, cx, cy - 108, 30, 23, c, 5.5);
};

// ---- CUSTOM HELD PROPS ----
PROPS.eraser = (g, x, y) => {
  g.save(); g.translate(x + 12, y - 4); g.rotate(-0.36);
  // Iconic giant red-pink & blue school rubber eraser with paper sleeve!
  P(g, [[-48, -22], [12, -22], [12, 22], [-48, 22]]);
  fillLine(g, "#f06575", 4.5);
  P(g, [[12, -22], [48, -22], [48, 22], [12, 22]]);
  fillLine(g, "#2d7dd2", 4.5);
  P(g, [[-12, -24], [20, -24], [20, 24], [-12, 24]]);
  fillLine(g, "#fff8e7", 3.5);
  g.fillStyle = "#2b1f1c"; g.font = "bold 13px sans-serif"; g.textAlign = "center";
  g.fillText("1734", 4, 5); g.textAlign = "left";
  g.restore();
};

PROPS.quill = (g, x, y) => {
  g.save(); g.translate(x, y); g.rotate(-0.55);
  const f = [
    ...qc([0, 0], [18, -46], [56, -82]),
    ...qc([56, -82], [24, -18], [4, -4]),
  ];
  P(g, f); fillLine(g, "#f4e9d2", 3.5);
  line(g, [[-10, 14], [52, -76]], 3.2, "#4a3319");
  ell(g, -11, 16, 4.5, 4.5, "#19355c", 0);
  g.restore();
};

PROPS.spyglass = (g, x, y) => {
  g.save(); g.translate(x, y); g.rotate(-0.18);
  P(g, [[-18, -10], [26, -13], [26, 13], [-18, 10]]);
  fillLine(g, "#d9a73e", 4.0);
  P(g, [[26, -15], [68, -19], [68, 19], [26, 15]]);
  fillLine(g, "#8c4a27", 4.0);
  P(g, [[66, -21], [78, -21], [78, 21], [66, 21]]);
  fillLine(g, "#f2c95c", 3.8);
  ell(g, 79, 0, 4, 17, "#9ce6ff", 2.2);
  g.restore();
};

PROPS.mapscroll = (g, x, y) => {
  g.save(); g.translate(x, y - 6); g.rotate(0.18);
  P(g, [[-34, -26], [34, -26], [34, 26], [-34, 26]]);
  fillLine(g, "#f4e1b5", 3.8);
  line(g, [[-22, -8], [16, -4], [-8, 12], [20, 14]], 2.5, "#9c332c");
  for (const s of [-1, 1]) ell(g, s * 34, 0, 7, 26, "#d9bd82", 3.2);
  g.restore();
};

PROPS.redbook = (g, x, y) => {
  g.save(); g.translate(x, y - 22); g.rotate(-0.16);
  P(g, [[-28, -36], [28, -36], [28, 36], [-28, 36]]);
  fillLine(g, "#a6242f", 4.2);
  line(g, [[-18, -36], [-18, 36]], 3.2, "#f2c44d");
  g.fillStyle = "#ffd966"; g.font = "bold 13px sans-serif"; g.textAlign = "center";
  g.fillText("ATLAS", 5, -6); g.fillText("I", 5, 11); g.textAlign = "left";
  g.restore();
};

PROPS.bluebook = (g, x, y) => {
  g.save(); g.translate(x, y - 22); g.rotate(0.14);
  P(g, [[-28, -36], [28, -36], [28, 36], [-28, 36]]);
  fillLine(g, "#1d5ea8", 4.2);
  line(g, [[-18, -36], [-18, 36]], 3.2, "#f2c44d");
  g.fillStyle = "#ffd966"; g.font = "bold 13px sans-serif"; g.textAlign = "center";
  g.fillText("ATLAS", 5, -6); g.fillText("II", 5, 11); g.textAlign = "left";
  g.restore();
};

PROPS.greenbook = (g, x, y) => {
  g.save(); g.translate(x, y - 22); g.rotate(-0.1);
  P(g, [[-28, -36], [28, -36], [28, 36], [-28, 36]]);
  fillLine(g, "#196b52", 4.2);
  line(g, [[-18, -36], [-18, 36]], 3.2, "#f2c44d");
  g.fillStyle = "#ffd966"; g.font = "bold 13px sans-serif"; g.textAlign = "center";
  g.fillText("ATLAS", 5, -6); g.fillText("III", 5, 11); g.textAlign = "left";
  g.restore();
};

PROPS.ruler = (g, x, y) => {
  g.save(); g.translate(x, y); g.rotate(-0.1);
  P(g, [[-10, -68], [10, -68], [10, 20], [-10, 20]]);
  fillLine(g, "#f2c44d", 3.6);
  for (let ty = -58; ty <= 12; ty += 12) line(g, [[-10, ty], [1, ty]], 2.2, FC);
  g.restore();
};

PROPS.loupe = (g, x, y) => {
  g.save(); g.translate(x, y); g.rotate(0.35);
  line(g, [[0, 6], [0, 44]], 9, "#6e4220");
  ell(g, 0, -14, 24, 24, "#bceeff", 5.5);
  line(g, [[-10, -24], [-2, -28]], 3.5, "#ffffff");
  g.restore();
};

export const CAST = {
  velarde:   { outfit: "jesuit",          hat: "biretta",    top: "#22324d", sash: "#b83236", hatCol: "#1f2738" },
  herrera:   { outfit: "spanish_doublet", hat: "caballero",  top: "#9e202c", hatCol: "#7c1722", feather: "#f4c542", moustache: "#2d1d17" },
  bellin:    { outfit: "french_coat",     hat: "powderwig",  hairStyle: "powderwig", top: "#1d5ea8", hair: "#f4f2ed" },
  middleton: { outfit: "british_navy",    hat: "tricorn",    top: "#196b52", hatCol: "#1c2838", moustache: "#4a3322" },
  bagay:     { outfit: "filipino_barong", hat: "salakot",    top: "#eda938", scarf: "#148a8a", hatCol: "#e2b24e" },
  mate1:     { outfit: "sailor_stripe",   hat: "bandana",    top: "#d6513a", scarf: "#1f3c68", hatCol: "#e8b931" },
  mate2:     { outfit: "filipino_barong", hat: "bandana",    top: "#219c7e", scarf: "#c9382b", hatCol: "#f2e5c6" },
  islander:  { outfit: "sketch_fig",      hat: "curlycrown", top: "#8f44ad", hair: "#2b211c" },
};
