// Brand-new cast for "The $5 Orange Juice That Paid Out $315 Million" (Tayeb Souami, May 2018).
// Locked Ricks Clips style — uses rick.js helpers: P, fillLine, ell, line, qc, sup, clip, softShade, inkRing, mulc, FC, D2R, OUTFIT, HATS, HAIR_BEHIND, PROPS.
// Zero reused characters from previous projects. All hats/hair clear the eyebrows!

// ---- 1. TAYEB SOUAMI (NJ accountant: slate-navy sweater vest, sky-blue shirt, crimson striped tie, pocket protector) ----
OUTFIT.accountant = (g, b, o) => {
  const vest = o.top ?? "#263d5c", shirt = o.shirt ?? "#cfe4f7", tie = o.tie ?? "#c4333b";
  g.fillStyle = vest; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  // Subtle rib-knit vertical texture on vest
  for (let x = b.x0; x <= b.x1; x += 14) line(g, [[x, b.y0], [x, b.y1 - 44]], 1.4, mulc(vest, 0.86));
  // V-neck opening showing sky-blue button-down
  P(g, [[b.cx - 34, b.y0 - 12], [b.cx + 34, b.y0 - 12], [b.cx, b.y0 + 96]]); fillLine(g, shirt, 3.2);
  // White/light-blue collar points
  for (const s of [-1, 1]) {
    P(g, [[b.cx, b.y0 + 10], [b.cx + s * 32, b.y0 - 8], [b.cx + s * 22, b.y0 + 28]]);
    fillLine(g, mulc(shirt, 1.05), 2.6);
  }
  // Crimson tie with gold diagonal stripes
  const tpts = [[b.cx - 8, b.y0 + 10], [b.cx + 8, b.y0 + 10], [b.cx + 12, b.y0 + 74], [b.cx, b.y0 + 92], [b.cx - 12, b.y0 + 74]];
  P(g, tpts); fillLine(g, tie, 2.8);
  clip(g, tpts, () => {
    for (let y = b.y0 + 20; y < b.y0 + 92; y += 16) line(g, [[b.cx - 16, y + 6], [b.cx + 16, y - 6]], 2.6, "#f2c14e");
  });
  P(g, tpts); fillLine(g, null, 2.8);
  // V-neck knit border trim
  line(g, [[b.cx - 34, b.y0 - 6], [b.cx, b.y0 + 96], [b.cx + 34, b.y0 - 6]], 4.2, mulc(vest, 1.25));
  // Pocket protector + two pens on right chest
  P(g, [[b.cx + 18, b.y0 + 104], [b.cx + 48, b.y0 + 104], [b.cx + 46, b.y0 + 134], [b.cx + 20, b.y0 + 134]]);
  fillLine(g, "#eef2f6", 2.4);
  line(g, [[b.cx + 26, b.y0 + 90], [b.cx + 26, b.y0 + 108]], 4, "#e67e22");
  line(g, [[b.cx + 36, b.y0 + 88], [b.cx + 36, b.y0 + 108]], 4, "#27ae60");
  // Gold tie-bar / vest hem + charcoal trousers + leather belt
  g.fillStyle = mulc(vest, 0.78); g.fillRect(b.x0 - 20, b.y1 - 60, b.w + 40, 14);
  g.fillStyle = o.pants ?? "#2a2d36"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80);
  g.fillStyle = "#4d3221"; g.fillRect(b.x0 - 20, b.y1 - 48, b.w + 40, 10);
  P(g, [[b.cx - 10, b.y1 - 50], [b.cx + 10, b.y1 - 50], [b.cx + 10, b.y1 - 36], [b.cx - 10, b.y1 - 36]]);
  fillLine(g, "#e5c158", 2.4);
};

// Neat short parted hair high on the crown (never covers brows!)
HATS.neatpart = (g, cx, cy, o) => {
  const c = o.hair ?? "#29211d";
  const pts = [
    ...qc([cx - 94, cy - 26], [cx - 104, cy - 118], [cx - 8, cy - 122]),
    ...qc([cx - 8, cy - 122], [cx + 104, cy - 120], [cx + 94, cy - 28]),
    ...qc([cx + 94, cy - 28], [cx + 76, cy - 78], [cx + 18, cy - 82]),
    ...qc([cx + 18, cy - 82], [cx - 32, cy - 72], [cx - 46, cy - 88]),
    ...qc([cx - 46, cy - 88], [cx - 76, cy - 66], [cx - 94, cy - 26]),
  ];
  softShade(g, pts, cx, cy - 85, 95, c, mulc(c, 0.65));
  inkRing(g, pts, 7.5, 0.25, Math.PI * 0.5, FC);
  line(g, qc([cx - 24, cy - 104], [cx + 18, cy - 110], [cx + 56, cy - 94]), 3.8, mulc(c, 1.8));
  // Subtle salt-and-pepper temple streaks (warm authentic touch)
  for (const s of [-1, 1]) line(g, [[cx + s * 86, cy - 42], [cx + s * 92, cy - 28]], 4, "#9ca3ab");
};

// ---- 2. WIFE (vivid teal knit cardigan over cream blouse, pearl necklace, wavy bob + gold clip) ----
OUTFIT.cardigan = (g, b, o) => {
  const c = o.top ?? "#1d8a87", blouse = o.shirt ?? "#fbf3e4";
  g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  // Center cream blouse strip
  P(g, [[b.cx - 24, b.y0 - 14], [b.cx + 24, b.y0 - 14], [b.cx + 22, b.y1 - 42], [b.cx - 22, b.y1 - 42]]);
  fillLine(g, blouse, 3);
  // Pearl necklace arc
  for (let i = -3; i <= 3; i++) {
    const px = b.cx + i * 8, py = b.y0 + 18 + (9 - i * i) * 1.4;
    ell(g, px, py, 4.4, 4.4, "#fffdf8", 1.8);
  }
  // Warm wooden cardigan buttons + hip patch pockets
  for (const ky of [54, 88, 122]) ell(g, b.cx - 32, b.y0 + ky, 5, 5, "#d8a048", 2.2);
  for (const s of [-1, 1]) {
    P(g, [[b.cx + s * 28, b.y0 + 132], [b.cx + s * 56, b.y0 + 132], [b.cx + s * 54, b.y0 + 162], [b.cx + s * 30, b.y0 + 162]]);
    fillLine(g, mulc(c, 0.85), 2.4);
  }
  g.fillStyle = o.pants ?? "#2a3550"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80);
  line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3);
};

HAIR_BEHIND.bob = (g, cx, cy, o) => {
  const c = o.hair ?? "#4c2f21";
  const pts = [
    ...qc([cx - 108, cy - 30], [cx - 128, cy + 56], [cx - 94, cy + 92]),
    ...qc([cx - 94, cy + 92], [cx, cy + 108], [cx + 94, cy + 92]),
    ...qc([cx + 94, cy + 92], [cx + 128, cy + 56], [cx + 108, cy - 30]),
    ...qc([cx + 108, cy - 30], [cx, cy - 122], [cx - 108, cy - 30]),
  ];
  softShade(g, pts, cx, cy + 10, 125, c, mulc(c, 0.68));
  inkRing(g, pts, 9.5, 0.3, Math.PI * 0.5, FC);
};
HATS.bob = (g, cx, cy, o) => {
  const c = o.hair ?? "#4c2f21";
  const pts = [
    ...qc([cx - 102, cy - 18], [cx - 110, cy - 120], [cx - 4, cy - 122]),
    ...qc([cx - 4, cy - 122], [cx + 110, cy - 120], [cx + 102, cy - 18]),
    ...qc([cx + 102, cy - 18], [cx + 76, cy - 78], [cx + 18, cy - 82]),
    ...qc([cx + 18, cy - 82], [cx - 28, cy - 88], [cx - 56, cy - 76]),
    ...qc([cx - 56, cy - 76], [cx - 84, cy - 58], [cx - 102, cy - 18]),
  ];
  softShade(g, pts, cx, cy - 82, 100, c, mulc(c, 0.72));
  inkRing(g, pts, 8, 0.28, Math.PI * 0.5, FC);
  // Gold hair clip on upper right crown
  P(g, [[cx + 42, cy - 92], [cx + 72, cy - 82], [cx + 69, cy - 74], [cx + 39, cy - 84]]);
  fillLine(g, o.clipCol ?? "#f2c14e", 2.5);
};

// ---- 3. DAUGHTER (burgundy college hoodie with "NJ" crest, ponytail w/ yellow scrunchie) ----
OUTFIT.unihoodie = (g, b, o) => {
  const c = o.top ?? "#8f2943";
  OUTFIT.hoodie(g, b, { ...o, top: c, print: null });
  // Gold varsity badge reading "NJ"
  ell(g, b.cx, b.y0 + 88, 25, 22, "#f2c14e", 3);
  g.fillStyle = "#5c1628"; g.font = "bold 24px sans-serif"; g.textAlign = "center";
  g.fillText("NJ", b.cx, b.y0 + 96); g.textAlign = "left";
};
HAIR_BEHIND.ponytail = (g, cx, cy, o) => {
  const c = o.hair ?? "#2a1e1a";
  const tail = [
    ...qc([cx + 68, cy - 82], [cx + 138, cy - 74], [cx + 144, cy + 4]),
    ...qc([cx + 144, cy + 4], [cx + 148, cy + 52], [cx + 114, cy + 72]),
    ...qc([cx + 114, cy + 72], [cx + 96, cy + 28], [cx + 96, cy - 22]),
    ...qc([cx + 96, cy - 22], [cx + 92, cy - 56], [cx + 64, cy - 68]),
  ];
  softShade(g, tail, cx + 115, cy - 10, 70, c, mulc(c, 0.7));
  inkRing(g, tail, 8.5, 0.3, Math.PI * 0.5, FC);
  ell(g, cx + 82, cy - 76, 15, 13, o.scrunchie ?? "#f5c542", 4, 0.45);
};
HATS.ponytail = (g, cx, cy, o) => HATS.bob(g, cx, cy, { hair: o.hair ?? "#2a1e1a", clipCol: o.scrunchie ?? "#f5c542" });

// ---- 4. REFUND CLERK "SAM" (forest-green grocery apron over white polo, name tag, store visor) ----
OUTFIT.grocer = (g, b, o) => {
  const apron = o.top ?? "#1f7a4c";
  g.fillStyle = "#f7f5ef"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  // Crisp polo collar
  for (const s of [-1, 1]) {
    P(g, [[b.cx, b.y0 + 10], [b.cx + s * 34, b.y0 - 6], [b.cx + s * 22, b.y0 + 26]]);
    fillLine(g, "#e9ece7", 2.6);
  }
  // Green apron straps & body
  for (const s of [-1, 1]) line(g, [[b.cx + s * 38, b.y0 - 6], [b.cx + s * 42, b.y0 + 48]], 10, apron);
  P(g, [[b.cx - 48, b.y0 + 42], [b.cx + 48, b.y0 + 42], [b.cx + 60, b.y1 + 16], [b.cx - 60, b.y1 + 16]]);
  fillLine(g, apron, 3.2);
  // Apron trim stripe + pocket
  g.fillStyle = "#f2c14e"; g.fillRect(b.cx - 50, b.y0 + 42, 100, 7);
  P(g, [[b.cx - 32, b.y0 + 124], [b.cx + 32, b.y0 + 124], [b.cx + 30, b.y0 + 162], [b.cx - 30, b.y0 + 162]]);
  fillLine(g, mulc(apron, 0.84), 2.5);
  // Name tag "SAM"
  P(g, [[b.cx + 6, b.y0 + 66], [b.cx + 46, b.y0 + 66], [b.cx + 46, b.y0 + 90], [b.cx + 6, b.y0 + 90]]);
  fillLine(g, "#fff8e1", 2.2);
  g.fillStyle = "#c0392b"; g.font = "bold 15px sans-serif"; g.textAlign = "center";
  g.fillText(o.tag ?? "SAM", b.cx + 26, b.y0 + 83); g.textAlign = "left";
};
HATS.visor = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#1f7a4c";
  HATS.neatpart(g, cx, cy, { hair: o.hair ?? "#6a472d" });
  g.save(); g.translate(cx, cy - 18); g.rotate(-4 * D2R);
  // High headband sitting well above eyebrows
  const band = [[-86, -68], ...qc([-86, -68], [0, -86], [86, -68]), [84, -98], ...qc([84, -98], [0, -114], [-84, -98])];
  softShade(g, band, 0, -90, 90, c, mulc(c, 0.72));
  inkRing(g, band, 8, 0.3, Math.PI * 0.5, FC);
  ell(g, 0, -90, 12, 8, "#f2c14e", 2.5);
  // Crisp forward visor brim angled up so brows never hide
  const vis = [...qc([-72, -70], [0, -80], [72, -70]), ...qc([72, -70], [6, -50], [-72, -70])];
  softShade(g, vis, 0, -66, 70, mulc(c, 1.08), mulc(c, 0.65));
  inkRing(g, vis, 7.5, 0.3, Math.PI * 0.5, FC);
  g.restore();
};

// ---- 5. LINE JOKER (mustard-gold & brown varsity jacket + backwards coral cap) ----
OUTFIT.varsity = (g, b, o) => {
  const body = o.top ?? "#e6a92e", side = o.side ?? "#593522";
  g.fillStyle = body; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const s of [-1, 1]) {
    P(g, [[b.cx + s * 46, b.y0 - 20], [b.cx + s * 90, b.y0 - 20], [b.cx + s * 90, b.y1 - 40], [b.cx + s * 50, b.y1 - 40]]);
    fillLine(g, side, 3);
  }
  // Striped collar & snap strip
  P(g, sup(b.cx, b.y0 + 4, 42, 16, 2, 2)); fillLine(g, side, 3);
  line(g, [[b.cx, b.y0 + 18], [b.cx, b.y1 - 44]], 3.2, mulc(body, 0.65));
  for (const ky of [42, 74, 106, 138]) ell(g, b.cx, b.y0 + ky, 4.5, 4.5, "#fbf6e8", 2);
  // Varsity letter "J"
  g.fillStyle = "#593522"; g.font = "bold 36px sans-serif"; g.textAlign = "center";
  g.fillText("J", b.cx - 26, b.y0 + 82); g.textAlign = "left";
  // Ribbed hem & denim pants
  g.fillStyle = side; g.fillRect(b.x0 - 20, b.y1 - 58, b.w + 40, 14);
  line(g, [[b.x0 - 20, b.y1 - 51], [b.x1 + 20, b.y1 - 51]], 3, "#fbf6e8");
  g.fillStyle = "#345480"; g.fillRect(b.x0 - 20, b.y1 - 44, b.w + 40, 80);
  line(g, [[b.x0 - 20, b.y1 - 44], [b.x1 + 20, b.y1 - 44]], 3);
};
HATS.backcap = (g, cx, cy, o) => {
  const c = o.hatCol ?? "#e05a47";
  g.save(); g.translate(cx, cy - 16); g.rotate(6 * D2R);
  // Backwards flat bill extending to the right
  const bill = [[42, -74], [128, -68], [124, -52], [42, -56]];
  softShade(g, bill, 88, -62, 55, mulc(c, 0.85), mulc(c, 0.58));
  inkRing(g, bill, 7.5, 0.3, Math.PI * 0.5, FC);
  // Crown dome high above brows
  const dome = [[-82, -62], ...qc([-82, -62], [-88, -134], [0, -134]), ...qc([0, -134], [86, -134], [82, -62]), ...qc([82, -62], [0, -78], [-82, -62])];
  softShade(g, dome, 0, -100, 90, c, mulc(c, 0.7));
  inkRing(g, dome, 9, 0.3, Math.PI * 0.5, FC);
  // Snapback opening notch on front
  P(g, [[-24, -68], ...qc([-24, -68], [0, -90], [24, -68])]); fillLine(g, "#f8f6f2", 2.5);
  line(g, [[-22, -69], [22, -69]], 4, "#f2e5d0");
  ell(g, 0, -134, 8, 5, mulc(c, 0.85), 3.5);
  g.restore();
};

// ---- 6. SHOPPER 1 (lavender turtleneck + caramel crossbody strap) ----
OUTFIT.turtleneck = (g, b, o) => {
  const c = o.top ?? "#8f6fb8";
  g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let x = b.x0; x <= b.x1; x += 13) line(g, [[x, b.y0], [x, b.y1 - 44]], 1.8, mulc(c, 0.84));
  P(g, sup(b.cx, b.y0 + 6, 40, 18, 2, 2)); fillLine(g, mulc(c, 0.92), 3);
  // Diagonal caramel bag strap
  P(g, [[b.cx - 46, b.y0 - 12], [b.cx - 32, b.y0 - 12], [b.cx + 68, b.y1 - 48], [b.cx + 52, b.y1 - 40]]);
  fillLine(g, "#b06d3b", 2.6);
  g.fillStyle = o.pants ?? "#2f3645"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80);
  line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3);
};

// ---- 7. SHOPPER 2 (olive plaid flannel shirt) ----
OUTFIT.flannel = (g, b, o) => {
  const c = o.top ?? "#5f7d4a", stripe = o.stripe ?? "#e8d9a8";
  g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (let x = b.x0 - 10; x <= b.x1 + 10; x += 26) {
    g.fillStyle = "rgba(40,54,30,0.38)"; g.fillRect(x, b.y0 - 10, 10, b.h);
    line(g, [[x + 14, b.y0], [x + 14, b.y1 - 44]], 2, stripe);
  }
  for (let y = b.y0 + 10; y <= b.y1 - 44; y += 28) {
    g.fillStyle = "rgba(40,54,30,0.32)"; g.fillRect(b.x0 - 20, y, b.w + 40, 9);
    line(g, [[b.x0 - 20, y + 14], [b.x1 + 20, y + 14]], 2, stripe);
  }
  line(g, [[b.cx, b.y0], [b.cx, b.y1 - 44]], 3, FC);
  for (const s of [-1, 1]) {
    P(g, [[b.cx + s * 16, b.y0 + 58], [b.cx + s * 44, b.y0 + 58], [b.cx + s * 44, b.y0 + 88], [b.cx + s * 16, b.y0 + 88]]);
    fillLine(g, mulc(c, 0.85), 2.4);
  }
  g.fillStyle = "#3c322b"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80);
  line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3);
};

// ---- 8. CORNER STORE CASHIER "MIA" (7-Eleven-inspired red/orange/green trim vest smock + pencil bun) ----
OUTFIT.smock = (g, b, o) => {
  const c = o.top ?? "#cc362b";
  g.fillStyle = "#2b2f38"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  // Sleeveless smock vest
  P(g, [[b.cx - 56, b.y0 - 16], [b.cx + 56, b.y0 - 16], [b.cx + 66, b.y1 - 40], [b.cx - 66, b.y1 - 40]]);
  fillLine(g, c, 3);
  // Crisp orange + white + green chest chevron stripes
  g.fillStyle = "#f28c28"; g.fillRect(b.x0 - 20, b.y0 + 50, b.w + 40, 12);
  g.fillStyle = "#ffffff"; g.fillRect(b.x0 - 20, b.y0 + 62, b.w + 40, 6);
  g.fillStyle = "#1c8c58"; g.fillRect(b.x0 - 20, b.y0 + 68, b.w + 40, 10);
  // V-neck collar & zipper
  P(g, [[b.cx - 26, b.y0 - 14], [b.cx + 26, b.y0 - 14], [b.cx, b.y0 + 46]]); fillLine(g, "#2b2f38", 3);
  line(g, [[b.cx, b.y0 + 46], [b.cx, b.y1 - 40]], 3, "#1f1d24");
  // Gold name badge "MIA"
  P(g, [[b.cx + 12, b.y0 + 88], [b.cx + 50, b.y0 + 88], [b.cx + 50, b.y0 + 112], [b.cx + 12, b.y0 + 112]]);
  fillLine(g, "#ffd859", 2.4);
  g.fillStyle = "#2b1f1c"; g.font = "bold 15px sans-serif"; g.textAlign = "center";
  g.fillText("MIA", b.cx + 31, b.y0 + 105); g.textAlign = "left";
};
HATS.pencilbun = (g, cx, cy, o) => {
  // Diagonal yellow pencil poking through the bun behind the head
  line(g, [[cx - 42, cy - 134], [cx + 66, cy - 104]], 10, FC);
  line(g, [[cx - 42, cy - 134], [cx + 66, cy - 104]], 5.5, "#f5c542");
  ell(g, cx - 44, cy - 135, 6, 6, "#e8788a", 2);
  HATS.bob(g, cx, cy, { hair: o.hair ?? "#231a16", clipCol: "#f28c28" });
};

// ---- 9. COWORKER 1 (sage button-down + loosened amber tie + ID lanyard) ----
OUTFIT.officeshirt = (g, b, o) => {
  const c = o.top ?? "#79a88e";
  g.fillStyle = c; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const s of [-1, 1]) {
    P(g, [[b.cx, b.y0 + 12], [b.cx + s * 34, b.y0 - 8], [b.cx + s * 22, b.y0 + 28]]);
    fillLine(g, mulc(c, 1.12), 2.5);
  }
  P(g, [[b.cx - 7, b.y0 + 14], [b.cx + 7, b.y0 + 14], [b.cx + 15, b.y0 + 98], [b.cx + 4, b.y0 + 116], [b.cx - 9, b.y0 + 98]]);
  fillLine(g, o.tie ?? "#d9822b", 2.6);
  // ID lanyard
  line(g, [[b.cx - 22, b.y0 - 8], [b.cx - 28, b.y0 + 112], [b.cx + 18, b.y0 - 8]], 3, "#2b4263");
  P(g, [[b.cx - 42, b.y0 + 108], [b.cx - 14, b.y0 + 108], [b.cx - 14, b.y0 + 140], [b.cx - 42, b.y0 + 140]]);
  fillLine(g, "#ffffff", 2.2);
  g.fillStyle = "#3a6ea5"; g.fillRect(b.cx - 38, b.y0 + 114, 20, 8);
  g.fillStyle = "#39404d"; g.fillRect(b.x0 - 20, b.y1 - 46, b.w + 40, 80);
  line(g, [[b.x0 - 20, b.y1 - 46], [b.x1 + 20, b.y1 - 46]], 3);
};

// ---- 10. COWORKER 2 & 11. TV REPORTER (tailored blazer + lapel pin / scarf) ----
OUTFIT.blazer = (g, b, o) => {
  const c = o.top ?? "#d96b52";
  OUTFIT.suit(g, b, { ...o, top: c, shirt: "#faf7f0", tie: null });
  if (o.badge) {
    P(g, [[b.cx + 22, b.y0 + 52], [b.cx + 50, b.y0 + 52], [b.cx + 50, b.y0 + 70], [b.cx + 22, b.y0 + 70]]);
    fillLine(g, "#ffd859", 2.2);
    g.fillStyle = "#1b2845"; g.font = "bold 11px sans-serif"; g.textAlign = "center";
    g.fillText(o.badge, b.cx + 36, b.y0 + 65); g.textAlign = "left";
  } else {
    ell(g, b.cx + 32, b.y0 + 54, 7, 7, "#ffd859", 2.2);
  }
  if (o.scarf) {
    P(g, [[b.cx - 18, b.y0 + 10], [b.cx + 18, b.y0 + 10], [b.cx + 8, b.y0 + 44], [b.cx - 12, b.y0 + 44]]);
    fillLine(g, o.scarf, 2.4);
  }
};
HATS.sidepart = (g, cx, cy, o) => {
  const c = o.hair ?? "#8c5a2b";
  const pts = [
    ...qc([cx - 98, cy - 22], [cx - 110, cy - 124], [cx + 8, cy - 126]),
    ...qc([cx + 8, cy - 126], [cx + 112, cy - 118], [cx + 98, cy - 22]),
    ...qc([cx + 98, cy - 22], [cx + 76, cy - 82], [cx + 28, cy - 86]),
    ...qc([cx + 28, cy - 86], [cx - 42, cy - 68], [cx - 98, cy - 22]),
  ];
  softShade(g, pts, cx, cy - 86, 98, c, mulc(c, 0.72));
  inkRing(g, pts, 8, 0.28, Math.PI * 0.5, FC);
  line(g, qc([cx - 44, cy - 96], [cx + 6, cy - 110], [cx + 58, cy - 96]), 4, mulc(c, 1.38));
};

// ---- 12. TV CAMERAMAN (multi-pocket utility vest + amber tee + neck headphones) ----
OUTFIT.crewvest = (g, b, o) => {
  g.fillStyle = "#e09f3e"; g.fillRect(b.x0 - 20, b.y0 - 20, b.w + 40, b.h + 40);
  for (const s of [-1, 1]) {
    P(g, [[b.cx + s * 10, b.y0 - 16], [b.cx + s * 86, b.y0 - 16], [b.cx + s * 86, b.y1 - 42], [b.cx + s * 10, b.y1 - 42]]);
    fillLine(g, "#3a404a", 3);
    for (const py of [68, 122]) {
      P(g, [[b.cx + s * 18, b.y0 + py], [b.cx + s * 52, b.y0 + py], [b.cx + s * 52, b.y0 + py + 32], [b.cx + s * 18, b.y0 + py + 32]]);
      fillLine(g, "#4c5461", 2.2);
    }
  }
  // Studio headphones resting around neck
  line(g, qc([b.cx - 32, b.y0 + 18], [b.cx, b.y0 + 50], [b.cx + 32, b.y0 + 18]), 7, "#1b1e24");
  for (const s of [-1, 1]) ell(g, b.cx + s * 32, b.y0 + 20, 12, 16, "#2c313b", 3);
  g.fillStyle = "#262930"; g.fillRect(b.x0 - 20, b.y1 - 44, b.w + 40, 80);
  line(g, [[b.x0 - 20, b.y1 - 44], [b.x1 + 20, b.y1 - 44]], 3);
};

// ---- HAND-HELD CHARACTER PROPS (world/floating props are real 3D PBR meshes in Blender!) ----
PROPS.ojbottle = (g, x, y) => {
  const oy = y - 24;
  const pts = [[x - 24, oy - 24], [x - 14, oy - 56], [x + 14, oy - 56], [x + 24, oy - 24], [x + 26, oy + 36], [x - 26, oy + 36]];
  P(g, pts); fillLine(g, "#ff9914", 4, FC);
  // Green cap
  P(g, [[x - 15, oy - 68], [x + 15, oy - 68], [x + 15, oy - 54], [x - 15, oy - 54]]); fillLine(g, "#1f8a4c", 3.2, FC);
  // Crisp white label with "$5" clear of the hand dot
  P(g, [[x - 23, oy - 18], [x + 23, oy - 18], [x + 24, oy + 14], [x - 24, oy + 14]]); fillLine(g, "#fffaf0", 2.5, FC);
  g.fillStyle = "#c0392b"; g.font = "bold 24px sans-serif"; g.textAlign = "center";
  g.fillText("$5", x, oy + 7); g.textAlign = "left";
};

PROPS.ojglass = (g, x, y) => {
  const oy = y - 16;
  // Tall sparkling glass of orange juice + orange wheel garnish
  ell(g, x + 16, oy - 34, 15, 15, "#ff8c00", 3);
  ell(g, x + 16, oy - 34, 10, 10, "#ffd166", 1.5);
  const gl = [[x - 20, oy - 34], [x + 20, oy - 34], [x + 15, oy + 26], [x - 15, oy + 26]];
  P(g, gl); fillLine(g, "#e8f6ff", 0);
  clip(g, gl, () => { g.fillStyle = "#ff9d1c"; g.fillRect(x - 24, oy - 22, 48, 52); g.fillStyle = "#ffcb47"; g.fillRect(x - 14, oy - 22, 8, 48); });
  P(g, gl); fillLine(g, null, 4, FC);
  line(g, [[x - 6, oy - 34], [x - 16, oy - 60]], 4.5, "#e2453c"); // straw
};

PROPS.flyer = (g, x, y) => {
  g.save(); g.translate(x + 6, y - 30); g.rotate(-0.14);
  P(g, [[-36, -44], [36, -44], [34, 34], [-38, 34]]); fillLine(g, "#fff07c", 3.8, FC);
  g.fillStyle = "#d62828"; g.fillRect(-33, -41, 66, 22);
  g.fillStyle = "#ffffff"; g.font = "bold 15px sans-serif"; g.textAlign = "center";
  g.fillText("SALE!", 0, -25);
  g.fillStyle = "#b5171e"; g.font = "bold 22px sans-serif";
  g.fillText("$2.50", 0, 10);
  g.textAlign = "left"; g.restore();
};

PROPS.lotto = (g, x, y) => {
  g.save(); g.translate(x + 8, y - 24); g.rotate(0.18);
  P(g, [[-20, -40], [20, -40], [20, 32], [-20, 32]]); fillLine(g, "#fdfcf7", 3.5, FC);
  g.fillStyle = "#d62828"; g.fillRect(-18, -38, 36, 14);
  for (let i = 0; i < 4; i++) line(g, [[-12, -12 + i * 10], [12, -12 + i * 10]], 2.6, "#2c3e50");
  ell(g, 10, 22, 5, 5, "#d62828", 1.5);
  g.restore();
};

PROPS.slip = (g, x, y) => {
  g.save(); g.translate(x + 10, y - 34); g.rotate(-0.10);
  P(g, [[-34, -44], [34, -44], [34, 36], [-34, 36]]); fillLine(g, "#fff3b0", 4, FC);
  g.fillStyle = "#d49b00"; g.fillRect(-31, -41, 62, 20);
  g.fillStyle = "#1b1f24"; g.font = "bold 13px sans-serif"; g.textAlign = "center";
  g.fillText("JACKPOT", 0, -27);
  g.fillStyle = "#187a3b"; g.font = "bold 19px sans-serif";
  g.fillText("$315M", 0, 11);
  g.textAlign = "left"; g.restore();
};

PROPS.pressmic = (g, x, y) => {
  line(g, [[x, y + 18], [x - 8, y - 36]], 10, FC);
  line(g, [[x, y + 18], [x - 8, y - 36]], 5.5, "#2b2f38");
  P(g, [[x - 24, y - 42], [x + 8, y - 42], [x + 6, y - 16], [x - 22, y - 16]]); fillLine(g, "#1d5fa7", 3, FC);
  g.fillStyle = "#ffffff"; g.font = "bold 16px sans-serif"; g.textAlign = "center";
  g.fillText("NJ", x - 8, y - 24); g.textAlign = "left";
  ell(g, x - 9, y - 50, 14, 15, "#3a3f4a", 3.5);
};

PROPS.claimform = (g, x, y) => {
  P(g, [[x - 28, y - 36], [x + 28, y - 30], [x + 24, y + 34], [x - 32, y + 28]]); fillLine(g, "#ffffff", 3.5, FC);
  for (let i = 0; i < 4; i++) line(g, [[x - 20, y - 18 + i * 11], [x + 16, y - 15 + i * 11]], 2.2, "#7f8c8d");
  line(g, [[x - 16, y + 14], [x + 10, y + 4]], 3.2, "#c0392b"); // shaky squiggle
};

PROPS.textbook = (g, x, y) => {
  P(g, [[x - 28, y - 34], [x + 28, y - 34], [x + 28, y + 30], [x - 28, y + 30]]); fillLine(g, "#1d7074", 3.6, FC);
  line(g, [[x - 20, y - 34], [x - 20, y + 30]], 3, "#12494d");
  P(g, [[x - 10, y - 16], [x + 18, y - 16], [x + 18, y + 2], [x - 10, y + 2]]); fillLine(g, "#fdf6e3", 2, FC);
};

PROPS.totebag = (g, x, y) => {
  line(g, qc([x - 16, y - 2], [x, y - 26], [x + 16, y - 2]), 5, "#8a6d4b");
  P(g, [[x - 28, y - 2], [x + 28, y - 2], [x + 24, y + 52], [x - 24, y + 52]]); fillLine(g, "#e8d5b5", 3.6, FC);
  ell(g, x + 10, y - 8, 9, 14, "#4fa84f", 2.5, 0.3);
};

export const CAST = {
  tayeb:        { o: { outfit: "accountant", hat: "neatpart", hair: "#29211d", moustache: "#29211d", top: "#263d5c", shirt: "#cfe4f7", tie: "#c4333b" }, opts: { expr: "smile", L: "hip", R: "holdUp", propR: "ojbottle" } },
  wife:         { o: { outfit: "cardigan", hairStyle: "bob", hat: "bob", hair: "#4c2f21", top: "#1d8a87", clipCol: "#f2c14e" }, opts: { expr: "stern", L: "hip", R: "point", propR: "flyer" } },
  daughter:     { o: { outfit: "unihoodie", hairStyle: "ponytail", hat: "ponytail", hair: "#2a1e1a", top: "#8f2943", scrunchie: "#f5c542", kid: true }, opts: { expr: "grin", L: "wave", R: "hold", propR: "textbook" } },
  refund_clerk: { o: { outfit: "grocer", hat: "visor", hatCol: "#1f7a4c", hair: "#6a472d", tag: "SAM" }, opts: { expr: "neutral", L: "hang", R: "holdUp", propR: "cash" } },
  line_joker:   { o: { outfit: "varsity", hat: "backcap", hatCol: "#e05a47", top: "#e6a92e", side: "#593522" }, opts: { expr: "laugh", L: "point", R: "hip" } },
  shopper1:     { o: { outfit: "turtleneck", hairStyle: "curly", hair: "#2d1f1a", top: "#8f6fb8" }, opts: { expr: "smirk", L: "hold", propL: "totebag", R: "chin" } },
  shopper2:     { o: { outfit: "flannel", hat: "beanie", hatCol: "#c94238", top: "#5f7d4a" }, opts: { expr: "bored", L: "holdUp", propL: "coffee", R: "hang" } },
  cashier:      { o: { outfit: "smock", hairStyle: "bun", hat: "pencilbun", hair: "#231a16", top: "#cc362b" }, opts: { expr: "shock", L: "mouth", R: "holdUp", propR: "slip" } },
  coworker1:    { o: { outfit: "officeshirt", hat: "neatpart", hair: "#5b3e29", top: "#79a88e", tie: "#d9822b" }, opts: { expr: "beam", L: "wave", R: "thumb" } },
  coworker2:    { o: { outfit: "blazer", hairStyle: "bob", hat: "sidepart", hair: "#33241d", top: "#d96b52" }, opts: { expr: "grin", L: "up", R: "hold", propR: "clipboard" } },
  reporter:     { o: { outfit: "blazer", hat: "sidepart", hair: "#8c5a2b", top: "#1d5fa7", badge: "NEWS", scarf: "#f2c14e" }, opts: { expr: "smile", L: "hip", R: "holdUp", propR: "pressmic" } },
  cameraman:    { o: { outfit: "crewvest", hat: "cap", hatCol: "#2d3a4b" }, opts: { expr: "smugsmile", L: "thumb", R: "hip" } },
};
