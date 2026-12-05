// High-resolution painted procedural Canvas2D textures for "isla_san_juan"
// ("Ang Isla sa Pilipinas na Biglang Nawala sa Mapa" — Isla de San Juan, 1734).
// Exported via blender/export.mjs -> data/tex/<name>.png

function mk(w, h, fn) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  fn(g, w, h);
  return c;
}

function parchmentBg(g, w, h, tint = '#ead7ad', edge = '#bfa065') {
  const gr = g.createRadialGradient(w * 0.5, h * 0.48, w * 0.1, w * 0.5, h * 0.5, w * 0.72);
  gr.addColorStop(0, '#f5e8c8');
  gr.addColorStop(0.65, tint);
  gr.addColorStop(1, edge);
  g.fillStyle = gr;
  g.fillRect(0, 0, w, h);
  // Subtle antique grain speckles & lat/lon rhumb lines
  g.strokeStyle = 'rgba(110, 74, 34, 0.22)';
  g.lineWidth = 2;
  for (let x = 0; x <= w; x += w / 8) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
  for (let y = 0; y <= h; y += h / 6) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
  // Double antique border
  g.strokeStyle = '#5a3919';
  g.lineWidth = 10;
  g.strokeRect(20, 20, w - 40, h - 40);
  g.lineWidth = 4;
  g.strokeRect(36, 36, w - 72, h - 72);
  // Subtle stain rings
  for (let i = 0; i < 18; i++) {
    const sx = ((i * 239) % w), sy = ((i * 157) % h), sr = 24 + (i % 5) * 28;
    g.fillStyle = 'rgba(130, 86, 36, 0.05)';
    g.beginPath(); g.arc(sx, sy, sr, 0, Math.PI * 2); g.fill();
  }
}

function drawCompass(g, cx, cy, r) {
  g.save(); g.translate(cx, cy);
  g.strokeStyle = '#6c421d'; g.lineWidth = 3;
  g.beginPath(); g.arc(0, 0, r, 0, Math.PI * 2); g.stroke();
  g.beginPath(); g.arc(0, 0, r * 0.78, 0, Math.PI * 2); g.stroke();
  for (let i = 0; i < 8; i++) {
    const a = (i * Math.PI) / 4;
    const L = i % 2 === 0 ? r * 1.1 : r * 0.72;
    g.fillStyle = i % 2 === 0 ? '#8c2824' : '#c99738';
    g.beginPath();
    g.moveTo(Math.cos(a) * L, Math.sin(a) * L);
    g.lineTo(Math.cos(a + 0.35) * r * 0.22, Math.sin(a + 0.35) * r * 0.22);
    g.lineTo(0, 0);
    g.closePath(); g.fill();
    g.fillStyle = '#3d2511';
    g.beginPath();
    g.moveTo(Math.cos(a) * L, Math.sin(a) * L);
    g.lineTo(Math.cos(a - 0.35) * r * 0.22, Math.sin(a - 0.35) * r * 0.22);
    g.lineTo(0, 0);
    g.closePath(); g.fill();
  }
  g.fillStyle = '#5a2018'; g.font = `bold ${Math.round(r * 0.42)}px serif`; g.textAlign = 'center';
  g.fillText('N', 0, -r * 1.18);
  g.restore();
}

function drawPoly(g, pts, fill, stroke = '#4a2d14', lw = 5) {
  g.beginPath();
  pts.forEach(([x, y], i) => (i ? g.lineTo(x, y) : g.moveTo(x, y)));
  g.closePath();
  g.fillStyle = fill; g.fill();
  g.strokeStyle = stroke; g.lineWidth = lw; g.lineJoin = 'round'; g.stroke();
}

function drawPHArchipelago(g, w, h, opts = {}) {
  const showFake = opts.showFake ?? true;
  const erased = opts.erased ?? false;
  const highlightSiargao = opts.highlightSiargao ?? false;
  // Soft turquoise-washed antique sea tint inside frame
  const sg = g.createLinearGradient(0, 0, w, h);
  sg.addColorStop(0, '#c2dfd9'); sg.addColorStop(0.5, '#d5e6dc'); sg.addColorStop(1, '#b8d7d6');
  g.fillStyle = sg; g.fillRect(42, 42, w - 84, h - 84);
  // Fine rhumb lines radiating from compass
  g.strokeStyle = 'rgba(72, 96, 102, 0.22)'; g.lineWidth = 2;
  for (let i = 0; i < 16; i++) {
    const a = (i * Math.PI) / 8;
    g.beginPath(); g.moveTo(w * 0.19, h * 0.78);
    g.lineTo(w * 0.19 + Math.cos(a) * w * 1.2, h * 0.78 + Math.sin(a) * w * 1.2); g.stroke();
  }
  // Delicate wave dashes
  g.strokeStyle = 'rgba(62, 108, 122, 0.28)'; g.lineWidth = 2.5;
  for (let r = 0; r < 14; r++) {
    for (let c = 0; c < 10; c++) {
      const wx = 90 + ((c * 145 + r * 57) % (w - 180));
      const wy = 90 + ((r * 86 + c * 29) % (h - 180));
      g.beginPath(); g.moveTo(wx, wy); g.quadraticCurveTo(wx + 12, wy - 6, wx + 24, wy); g.stroke();
    }
  }
  const land = '#c9b374', land2 = '#99b468';
  // Luzon (upper left)
  drawPoly(g, [
    [w*0.24,h*0.13],[w*0.33,h*0.12],[w*0.36,h*0.22],[w*0.34,h*0.31],
    [w*0.40,h*0.37],[w*0.37,h*0.41],[w*0.30,h*0.35],[w*0.27,h*0.37],
    [w*0.22,h*0.29],[w*0.23,h*0.19]
  ], land2, '#4a3118', 5);
  // Mindoro & Palawan
  drawPoly(g, [[w*0.24,h*0.40],[w*0.29,h*0.42],[w*0.28,h*0.48],[w*0.23,h*0.46]], land, '#4a3118', 4);
  drawPoly(g, [[w*0.12,h*0.64],[w*0.21,h*0.50],[w*0.24,h*0.53],[w*0.15,h*0.68]], land, '#4a3118', 4);
  // Visayas: Panay, Negros, Cebu, Leyte, Samar, BOHOL
  drawPoly(g, [[w*0.31,h*0.46],[w*0.37,h*0.45],[w*0.36,h*0.53],[w*0.30,h*0.52]], land, '#4a3118', 4);
  drawPoly(g, [[w*0.36,h*0.54],[w*0.41,h*0.52],[w*0.40,h*0.62],[w*0.35,h*0.61]], land, '#4a3118', 4);
  drawPoly(g, [[w*0.42,h*0.51],[w*0.45,h*0.52],[w*0.43,h*0.62],[w*0.40,h*0.60]], land, '#4a3118', 4);
  drawPoly(g, [[w*0.46,h*0.42],[w*0.54,h*0.43],[w*0.55,h*0.53],[w*0.48,h*0.51]], land2, '#4a3118', 4);
  drawPoly(g, [[w*0.46,h*0.52],[w*0.51,h*0.53],[w*0.51,h*0.61],[w*0.46,h*0.59]], land, '#4a3118', 4);
  // BOHOL (labeled clearly!)
  drawPoly(g, [[w*0.44,h*0.60],[w*0.50,h*0.59],[w*0.51,h*0.65],[w*0.45,h*0.66]], '#d9b54a', '#5a2d10', 5);
  // Mindanao (bottom center)
  drawPoly(g, [
    [w*0.45,h*0.69],[w*0.55,h*0.67],[w*0.60,h*0.74],[w*0.58,h*0.87],
    [w*0.49,h*0.89],[w*0.41,h*0.82],[w*0.34,h*0.84],[w*0.31,h*0.80],[w*0.40,h*0.73]
  ], land2, '#4a3118', 6);
  // Siargao (tiny real island off NE Mindanao)
  drawPoly(g, [
    [w*0.56,h*0.64],[w*0.595,h*0.635],[w*0.60,h*0.675],[w*0.565,h*0.68]
  ], highlightSiargao ? '#22c55e' : '#85b25b', highlightSiargao ? '#fef08a' : '#3e2914', highlightSiargao ? 6 : 3.5);

  if (showFake) {
    // Giant Phantom ISLA DE SAN JUAN off eastern Mindanao (bigger than Bohol!)
    const sj = [
      [w*0.67,h*0.44],[w*0.79,h*0.42],[w*0.85,h*0.51],[w*0.84,h*0.65],
      [w*0.75,h*0.71],[w*0.66,h*0.64],[w*0.64,h*0.53]
    ];
    if (erased) {
      g.save();
      g.setLineDash([14, 12]);
      drawPoly(g, sj, 'rgba(246, 232, 200, 0.45)', '#b83236', 6);
      g.restore();
      // Giant red diagonal X & BURADO stamp
      g.strokeStyle = 'rgba(184, 42, 42, 0.85)'; g.lineWidth = 14;
      g.beginPath(); g.moveTo(w*0.65,h*0.45); g.lineTo(w*0.84,h*0.68);
      g.moveTo(w*0.84,h*0.45); g.lineTo(w*0.65,h*0.68); g.stroke();
      g.save(); g.translate(w*0.745, h*0.57); g.rotate(-0.18);
      g.fillStyle = 'rgba(176, 30, 30, 0.92)'; g.fillRect(-130, -34, 260, 68);
      g.strokeStyle = '#fff3cf'; g.lineWidth = 4; g.strokeRect(-124, -28, 248, 56);
      g.fillStyle = '#fff8e0'; g.font = 'bold 40px sans-serif'; g.textAlign = 'center';
      g.fillText('BURADO!', 0, 14);
      g.restore();
    } else {
      // Glowing red-rimmed circle highlighting the phantom island
      g.strokeStyle = '#c4322b'; g.lineWidth = 9;
      g.beginPath(); g.ellipse(w*0.745, h*0.565, w*0.14, h*0.18, 0, 0, Math.PI*2); g.stroke();
      drawPoly(g, sj, '#e58e49', '#6e1d16', 6);
      // Tiny mountain hachures inside phantom island
      g.strokeStyle = '#6e2816'; g.lineWidth = 3.5;
      for (const [mx, my] of [[0.72,0.52],[0.77,0.50],[0.74,0.59],[0.79,0.60]]) {
        g.beginPath(); g.moveTo(w*mx-18,h*my+10); g.lineTo(w*mx,h*my-12); g.lineTo(w*mx+18,h*my+10); g.stroke();
      }
      g.fillStyle = '#5e1310'; g.font = 'bold 34px serif'; g.textAlign = 'center';
      g.fillText('ISLA DE', w*0.745, h*0.54);
      g.fillText('SAN JUAN', w*0.745, h*0.595);
    }
  }
  if (highlightSiargao) {
    g.strokeStyle = '#facc15'; g.lineWidth = 8;
    g.beginPath(); g.arc(w*0.58, h*0.658, 46, 0, Math.PI*2); g.stroke();
    g.fillStyle = '#14532d'; g.font = 'bold 34px sans-serif'; g.textAlign = 'left';
    g.fillText('← SIARGAO!', w*0.625, h*0.668);
  }
  // Crisp labels
  g.fillStyle = '#3c2511'; g.font = 'bold 32px serif'; g.textAlign = 'center';
  g.fillText('LUZON', w*0.29, h*0.25);
  g.font = 'bold 26px serif';
  g.fillText('BOHOL', w*0.47, h*0.635);
  g.font = 'bold 34px serif';
  g.fillText('MINDANAO', w*0.49, h*0.79);
  drawCompass(g, w * 0.18, h * 0.80, 68);
  // Title cartouche top-right
  g.fillStyle = '#f8ecd0'; g.fillRect(w*0.56, 56, w*0.39, 108);
  g.strokeStyle = '#5a3919'; g.lineWidth = 5; g.strokeRect(w*0.56, 56, w*0.39, 108);
  g.fillStyle = '#3b220e'; g.font = 'bold 30px serif'; g.textAlign = 'center';
  g.fillText(opts.title ?? 'ISLAS FILIPINAS', w*0.755, 102);
  g.fillStyle = '#8c2824'; g.font = 'bold 24px serif';
  g.fillText(opts.sub ?? 'CARTA · 1734', w*0.755, 140);
}

function makeEmpireBanner(bg, accent, name, year) {
  return mk(512, 768, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, 0);
    gr.addColorStop(0, bg); gr.addColorStop(0.5, accent); gr.addColorStop(1, bg);
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#f2c44d'; g.lineWidth = 22; g.strokeRect(24, 24, w - 48, h - 48);
    g.lineWidth = 6; g.strokeRect(52, 52, w - 104, h - 104);
    // Gold emblem shield
    g.fillStyle = '#f2c44d';
    g.beginPath(); g.arc(w / 2, 230, 88, 0, Math.PI * 2); g.fill();
    g.strokeStyle = '#59360c'; g.lineWidth = 8; g.stroke();
    g.fillStyle = bg;
    g.beginPath(); g.arc(w / 2, 230, 62, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#ffd966'; g.font = 'bold 58px serif'; g.textAlign = 'center';
    g.fillText('✦', w / 2, 250);
    g.fillStyle = '#fff6d6'; g.font = 'bold 64px sans-serif';
    g.fillText(name, w / 2, 430);
    g.fillStyle = '#f2c44d'; g.font = 'bold 46px serif';
    g.fillText(year, w / 2, 505);
    g.fillStyle = 'rgba(255,244,214,0.85)'; g.font = 'bold 30px sans-serif';
    g.fillText('ATLAS REAL', w / 2, 575);
  });
}

export const TEXTURES = {
  // Core c_fx.py textures
  coin: () => mk(256, 256, (g, w, h) => {
    g.fillStyle = '#f2c14e'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#8c5e14'; g.lineWidth = 18;
    g.beginPath(); g.arc(128, 128, 108, 0, Math.PI * 2); g.stroke();
    g.fillStyle = '#6b4208'; g.font = 'bold 120px serif'; g.textAlign = 'center';
    g.fillText('✦', 128, 170);
  }),
  bill: () => mk(512, 256, (g, w, h) => {
    parchmentBg(g, w, h);
    g.fillStyle = '#8c2824'; g.font = 'bold 44px sans-serif'; g.textAlign = 'center';
    g.fillText('SAN JUAN', 256, 118);
    g.fillStyle = '#3a2410'; g.font = 'bold 30px serif';
    g.fillText('COPIED · 1601', 256, 168);
  }),
  tag: () => mk(512, 220, (g, w, h) => {
    g.fillStyle = '#ffe066'; g.fillRect(10, 10, w - 20, h - 20);
    g.strokeStyle = '#6e1d16'; g.lineWidth = 12; g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = '#8c1a14'; g.font = 'bold 74px sans-serif'; g.textAlign = 'center';
    g.fillText('FAKE!', 256, 138);
  }),

  // Hero maps
  map_philippines: () => mk(1400, 960, (g, w, h) => {
    parchmentBg(g, w, h);
    drawPHArchipelago(g, w, h, { showFake: true, erased: false, title: 'ISLAS FILIPINAS', sub: 'VELARDE · 1734' });
  }),
  map_erased: () => mk(1400, 960, (g, w, h) => {
    parchmentBg(g, w, h);
    drawPHArchipelago(g, w, h, { showFake: true, erased: true, highlightSiargao: true, title: 'CARTA HYDROGRAPHICA', sub: 'MANILA · 1734' });
  }),
  map_spain: () => mk(960, 720, (g, w, h) => {
    parchmentBg(g, w, h, '#efd4aa');
    drawPHArchipelago(g, w, h, { showFake: true, title: 'MADRID · 1601', sub: 'HERRERA MAP' });
  }),
  map_france: () => mk(960, 720, (g, w, h) => {
    parchmentBg(g, w, h, '#e8ddc2');
    drawPHArchipelago(g, w, h, { showFake: true, title: 'PARIS · 1750', sub: 'BELLIN ATLAS' });
  }),
  map_britain: () => mk(960, 720, (g, w, h) => {
    parchmentBg(g, w, h, '#e4dec6');
    drawPHArchipelago(g, w, h, { showFake: true, title: 'LONDON · 1770s', sub: 'MIDDLETON GEO.' });
  }),

  // Royal hall banners & woven rug
  banner_spain:   () => makeEmpireBanner('#7a1620', '#b52836', 'ESPANYA', '1601'),
  banner_france:  () => makeEmpireBanner('#163e78', '#2568c4', 'PRANSYA', '1750'),
  banner_britain: () => makeEmpireBanner('#114d3a', '#1d8262', 'BRITANYA', '1770s'),
  rug_royal: () => mk(1024, 1024, (g, w, h) => {
    g.fillStyle = '#751c24'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#e0b44c'; g.lineWidth = 28; g.strokeRect(48, 48, w - 96, h - 96);
    g.strokeStyle = '#1b4965'; g.lineWidth = 42; g.strokeRect(108, 108, w - 216, h - 216);
    g.strokeStyle = '#f2d07a'; g.lineWidth = 10; g.strokeRect(148, 148, w - 296, h - 296);
    // Ornamental center medallion
    g.fillStyle = '#1c4f6b';
    g.beginPath();
    g.moveTo(512, 230); g.lineTo(760, 512); g.lineTo(512, 794); g.lineTo(264, 512);
    g.closePath(); g.fill();
    g.strokeStyle = '#f2c44d'; g.lineWidth = 14; g.stroke();
    g.fillStyle = '#d99f32';
    g.beginPath(); g.arc(512, 512, 96, 0, Math.PI * 2); g.fill();
  }),

  // Comedy 5'2" height-chart wall for "pati tangkad ng tao roon, inimbento!"
  height_chart: () => mk(720, 1080, (g, w, h) => {
    g.fillStyle = '#f6eed8'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#3d2817'; g.lineWidth = 16; g.strokeRect(12, 12, w - 24, h - 24);
    g.fillStyle = '#8c2222'; g.fillRect(20, 20, w - 40, 125);
    g.fillStyle = '#fff7db'; g.font = 'bold 52px sans-serif'; g.textAlign = 'center';
    g.fillText('SAN JUAN SPEC', w / 2, 82);
    g.fillStyle = '#ffd859'; g.font = 'bold 32px sans-serif';
    g.fillText('(INIMBENTO LANG!)', w / 2, 126);
    for (let ft = 1; ft <= 6; ft++) {
      const y = h - 90 - ft * 135;
      g.strokeStyle = '#2c241d'; g.lineWidth = 6;
      g.beginPath(); g.moveTo(40, y); g.lineTo(w - 40, y); g.stroke();
      g.fillStyle = '#2c241d'; g.font = 'bold 42px sans-serif'; g.textAlign = 'left';
      g.fillText(`${ft}' 0"`, 50, y - 10);
      // Mid half-foot line
      g.strokeStyle = 'rgba(44,36,29,0.35)'; g.lineWidth = 3;
      g.beginPath(); g.moveTo(120, y + 67); g.lineTo(w - 40, y + 67); g.stroke();
    }
    // Red highlight bar at 5'2"
    const y52 = h - 90 - 5.18 * 135;
    g.strokeStyle = '#d62828'; g.lineWidth = 10;
    g.beginPath(); g.moveTo(30, y52); g.lineTo(w - 30, y52); g.stroke();
    g.fillStyle = '#d62828'; g.fillRect(w - 230, y52 - 36, 196, 48);
    g.fillStyle = '#ffffff'; g.font = 'bold 34px sans-serif'; g.textAlign = 'center';
    g.fillText('5\'2" KULOT!', w - 132, y52 - 2);
  }),

  // 1601 Classroom analogy chalkboard
  chalkboard_1601: () => mk(1440, 720, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, h);
    gr.addColorStop(0, '#1e4231'); gr.addColorStop(0.5, '#244d39'); gr.addColorStop(1, '#193628');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    // Subtle dusty chalk wipe smudges
    for (let i = 0; i < 24; i++) {
      g.fillStyle = 'rgba(255,255,255,0.03)';
      g.fillRect((i * 173) % w, (i * 97) % h, 240, 48);
    }
    g.fillStyle = '#f8f5e6'; g.font = 'bold 74px sans-serif'; g.textAlign = 'center';
    g.fillText('GEOGRAPHY EXAM · 1601', w / 2, 118);
    g.strokeStyle = '#f2d06b'; g.lineWidth = 7;
    g.beginPath(); g.moveTo(170, 146); g.lineTo(w - 170, 146); g.stroke();
    // 3 copy-chain boxes
    const cols = [['1601 SPAIN', 'SAN JUAN?', '#ff8080'], ['1750 FRANCE', 'SAN JUAN!', '#ffd166'], ['1770s BRITAIN', 'SAN JUAN!!', '#7ce8ff']];
    cols.forEach(([top, bot, col], i) => {
      const bx = 110 + i * 440, by = 235;
      g.strokeStyle = col; g.lineWidth = 9;
      g.strokeRect(bx, by, 330, 220);
      g.fillStyle = '#ffffff'; g.font = 'bold 38px sans-serif';
      g.fillText(top, bx + 165, by + 68);
      g.fillStyle = col; g.font = 'bold 48px sans-serif';
      g.fillText(bot, bx + 165, by + 148);
      g.fillStyle = '#e2f2e8'; g.font = 'bold 28px sans-serif';
      g.fillText(i === 0 ? '(TYPO!)' : '(KINOPYA!)', bx + 165, by + 196);
      if (i < 2) {
        g.fillStyle = '#ffd166'; g.font = 'bold 76px sans-serif';
        g.fillText('➜', bx + 385, by + 135);
      }
    });
    g.fillStyle = '#ff6b6b'; g.font = 'bold 58px sans-serif';
    g.fillText('✖  BAWAL MANGOPYA!  —  0 / 100  ✖', w / 2, 608);
  }),

  // Individual glowing exam sheet on desks
  exam_sheet: () => mk(640, 820, (g, w, h) => {
    g.fillStyle = '#faf2db'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#8b6f47'; g.lineWidth = 10; g.strokeRect(18, 18, w - 36, h - 36);
    g.fillStyle = '#243447'; g.font = 'bold 46px sans-serif'; g.textAlign = 'center';
    g.fillText('MAP EXAM · 1601', w / 2, 92);
    g.strokeStyle = '#3b82f6'; g.lineWidth = 3;
    for (let y = 140; y < 740; y += 54) { g.beginPath(); g.moveTo(46, y); g.lineTo(w - 46, y); g.stroke(); }
    // Crooked doodle island
    drawPoly(g, [[200,260],[440,240],[490,390],[410,500],[220,470],[170,350]], '#f29e4c', '#7c1722', 8);
    g.fillStyle = '#5e1310'; g.font = 'bold 52px sans-serif';
    g.fillText('SAN JUAN', 325, 392);
    // Giant red stamp
    g.save(); g.translate(320, 610); g.rotate(-0.14);
    g.strokeStyle = '#dc2626'; g.lineWidth = 14; g.strokeRect(-210, -56, 420, 112);
    g.fillStyle = '#dc2626'; g.font = 'bold 72px sans-serif';
    g.fillText('TYPO! F-', 0, 26);
    g.restore();
  }),

  // Aged wooden world signs (Rule G37: 3-6 crisp signs!)
  sign_manila: () => mk(1024, 280, (g, w, h) => {
    g.fillStyle = '#2a1c14'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#e5b94c'; g.lineWidth = 16; g.strokeRect(16, 16, w - 32, h - 32);
    g.fillStyle = '#ffd966'; g.font = 'bold 88px serif'; g.textAlign = 'center';
    g.fillText('MANILA · 1734', w / 2, 134);
    g.fillStyle = '#f5ead2'; g.font = 'bold 44px sans-serif';
    g.fillText('CARTA HYDROGRAPHICA', w / 2, 212);
  }),
  sign_200yrs: () => mk(1024, 280, (g, w, h) => {
    g.fillStyle = '#241520'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#e5b94c'; g.lineWidth = 16; g.strokeRect(16, 16, w - 32, h - 32);
    g.fillStyle = '#ffd966'; g.font = 'bold 76px serif'; g.textAlign = 'center';
    g.fillText('ROYAL MAP HALL', w / 2, 128);
    g.fillStyle = '#ff9f68'; g.font = 'bold 46px sans-serif';
    g.fillText('200 TAON · ISLA DE SAN JUAN', w / 2, 208);
  }),
  sign_walang_isla: () => mk(800, 320, (g, w, h) => {
    g.fillStyle = '#5c381c'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#f4c542'; g.lineWidth = 16; g.strokeRect(16, 16, w - 32, h - 32);
    g.fillStyle = '#fff5d6'; g.font = 'bold 86px sans-serif'; g.textAlign = 'center';
    g.fillText('WALANG ISLA!', w / 2, 152);
    g.fillStyle = '#ffd166'; g.font = 'bold 44px sans-serif';
    g.fillText('0° LAND · PURO ALON', w / 2, 236);
  }),
  sign_burado: () => mk(1024, 320, (g, w, h) => {
    g.fillStyle = '#1f2937'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#f59e0b'; g.lineWidth = 18; g.strokeRect(16, 16, w - 32, h - 32);
    g.fillStyle = '#ff6b6b'; g.font = 'bold 92px sans-serif'; g.textAlign = 'center';
    g.fillText('BURADO NA!', w / 2, 148);
    g.fillStyle = '#fef08a'; g.font = 'bold 48px sans-serif';
    g.fillText('ERROR 1601 · SIARGAO PALA!', w / 2, 236);
  }),
  sign_crate: () => mk(512, 256, (g, w, h) => {
    g.fillStyle = '#9c6b3b'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#4a2e14'; g.lineWidth = 14; g.strokeRect(12, 12, w - 24, h - 24);
    g.fillStyle = '#2b180a'; g.font = 'bold 54px sans-serif'; g.textAlign = 'center';
    g.fillText('MINDANAO', w / 2, 112);
    g.fillText('SURVEY 1734', w / 2, 184);
  }),
  eraser_wrap: () => mk(512, 256, (g, w, h) => {
    g.fillStyle = '#fff7e6'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#2b1f1c'; g.lineWidth = 14; g.strokeRect(10, 10, w - 20, h - 20);
    g.fillStyle = '#b83236'; g.font = 'bold 72px sans-serif'; g.textAlign = 'center';
    g.fillText('PAMBURA', w / 2, 122);
    g.fillStyle = '#1d4e89'; g.font = 'bold 54px serif';
    g.fillText('1734', w / 2, 198);
  }),
  siargao_sign: () => mk(640, 220, (g, w, h) => {
    g.fillStyle = '#14532d'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#facc15'; g.lineWidth = 14; g.strokeRect(12, 12, w - 24, h - 24);
    g.fillStyle = '#fef9c3'; g.font = 'bold 84px sans-serif'; g.textAlign = 'center';
    g.fillText('SIARGAO ✓', w / 2, 140);
  }),
};
