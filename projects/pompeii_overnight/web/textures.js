// Procedural Canvas2D textures for "pompeii_overnight"
// ("The City That Disappeared Overnight — What happened to Pompeii")
// Exported via blender/export.mjs -> data/tex/<name>.png

function mk(w, h, fn) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  fn(g, w, h);
  return c;
}

function marblePlaque(g, w, h, border = '#c9933b', bg1 = '#f4ebd9', bg2 = '#dfd0b4') {
  const gr = g.createLinearGradient(0, 0, w, h);
  gr.addColorStop(0, bg1);
  gr.addColorStop(0.5, '#efe2ca');
  gr.addColorStop(1, bg2);
  g.fillStyle = gr;
  g.fillRect(0, 0, w, h);
  // Subtle marble veining
  g.strokeStyle = 'rgba(130, 108, 84, 0.14)';
  g.lineWidth = 4;
  for (let i = 0; i < 8; i++) {
    g.beginPath();
    g.moveTo((i * 197) % w, 0);
    g.bezierCurveTo(w * 0.35, h * (0.2 + (i % 3) * 0.25), w * 0.65, h * (0.7 - (i % 2) * 0.3), ((i * 311 + 220) % w), h);
    g.stroke();
  }
  g.strokeStyle = border;
  g.lineWidth = 18;
  g.strokeRect(16, 16, w - 32, h - 32);
  g.strokeStyle = '#5c3c1e';
  g.lineWidth = 5;
  g.strokeRect(32, 32, w - 64, h - 64);
}

function drawLaurel(g, cx, cy, r, col = '#537a32') {
  g.save();
  g.translate(cx, cy);
  g.fillStyle = col;
  for (let side of [-1, 1]) {
    for (let i = 0; i < 7; i++) {
      const a = -0.3 + i * 0.28;
      const lx = side * Math.sin(a) * r;
      const ly = Math.cos(a) * r * 0.85;
      g.save();
      g.translate(lx, ly);
      g.rotate(side * (-a - 0.55));
      g.beginPath();
      g.ellipse(0, 0, r * 0.14, r * 0.27, 0, 0, Math.PI * 2);
      g.fill();
      g.restore();
    }
  }
  g.restore();
}

export const TEXTURES = {
  coin: () => mk(256, 256, (g, w, h) => {
    g.fillStyle = '#e0ac3a';
    g.beginPath(); g.arc(w / 2, h / 2, w / 2, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#8b5a14';
    g.font = 'bold 120px serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText('SPQR', w / 2, h / 2 + 6);
  }),

  // Hero opening arch plaque (h1_street f=0)
  sign_pompeii: () => mk(1280, 384, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, '#8d241c'); gr.addColorStop(0.5, '#a63126'); gr.addColorStop(1, '#751c16');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#f2c85b'; g.lineWidth = 20; g.strokeRect(18, 18, w - 36, h - 36);
    g.strokeStyle = '#4a120d'; g.lineWidth = 6; g.strokeRect(36, 36, w - 72, h - 72);
    drawLaurel(g, 140, h * 0.44, 72, '#9ec457');
    drawLaurel(g, w - 140, h * 0.44, 72, '#9ec457');
    g.fillStyle = '#fff5d6';
    g.font = 'bold 122px Georgia, serif'; g.textAlign = 'center';
    g.fillText('POMPEII · 79 AD', w / 2, 204);
    g.fillStyle = '#ffd966';
    g.font = 'bold 46px sans-serif';
    g.fillText("VIA DELL'ABBONDANZA", w / 2, 300);
  }),

  // Pop-in population badge (h2_crowd)
  sign_pop: () => mk(1024, 340, (g, w, h) => {
    marblePlaque(g, w, h, '#d49a2a', '#fff6dc', '#e8d4a2');
    g.fillStyle = '#8b241d';
    g.fillRect(42, 42, w - 84, 86);
    g.fillStyle = '#fff5d1';
    g.font = 'bold 50px sans-serif'; g.textAlign = 'center';
    g.fillText('ROMAN CITY CENSUS', w / 2, 102);
    g.fillStyle = '#241812';
    g.font = 'bold 128px sans-serif';
    g.fillText('POP. 11,000', w / 2, 268);
  }),

  // Thermopolium wine shop sign
  sign_thermopolium: () => mk(1024, 340, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, h);
    gr.addColorStop(0, '#4f1e18'); gr.addColorStop(1, '#7a2b20');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#eab347'; g.lineWidth = 18; g.strokeRect(16, 16, w - 32, h - 32);
    // Painted terracotta amphora icon on left
    g.fillStyle = '#d96f38';
    g.beginPath(); g.ellipse(145, 190, 46, 72, 0, 0, Math.PI * 2); g.fill();
    g.fillRect(128, 86, 34, 48);
    g.strokeStyle = '#ffd87a'; g.lineWidth = 7;
    g.beginPath(); g.arc(105, 130, 26, Math.PI * 0.5, Math.PI * 1.5); g.stroke();
    g.beginPath(); g.arc(185, 130, 26, -Math.PI * 0.5, Math.PI * 0.5); g.stroke();
    g.fillStyle = '#fff3d6';
    g.font = 'bold 82px Georgia, serif'; g.textAlign = 'center';
    g.fillText('VINUM FELIX', w * 0.57, 168);
    g.fillStyle = '#ffd15c';
    g.font = 'bold 42px sans-serif';
    g.fillText('THERMOPOLIUM & WINE', w * 0.57, 250);
  }),

  // Pompeian fresco wall mural
  fresco_vinum: () => mk(1024, 512, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, '#9c2c20'); gr.addColorStop(0.68, '#b53828'); gr.addColorStop(1, '#3b1e16');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    // Cream fresco border bands
    g.strokeStyle = '#f2deb3'; g.lineWidth = 14; g.strokeRect(24, 24, w - 48, h - 48);
    g.strokeStyle = '#e5aa3d'; g.lineWidth = 6; g.strokeRect(46, 46, w - 92, h - 92);
    // Painted laurel swag across top
    g.strokeStyle = '#6c9c43'; g.lineWidth = 14;
    g.beginPath(); g.moveTo(90, 95); g.quadraticCurveTo(w / 2, 185, w - 90, 95); g.stroke();
    // Sunburst golden medallion + goblet
    g.fillStyle = '#e6b249';
    g.beginPath(); g.arc(w / 2, 275, 105, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#731d17';
    g.beginPath(); g.arc(w / 2, 275, 86, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#ffd46b';
    g.fillRect(w / 2 - 38, 225, 76, 46);
    g.fillRect(w / 2 - 9, 271, 18, 42);
    g.fillRect(w / 2 - 36, 313, 72, 14);
    g.fillStyle = '#fff4d2'; g.font = 'bold 46px Georgia, serif'; g.textAlign = 'center';
    g.fillText('BIBERE EST VIVERE', w / 2, 434);
  }),

  // Modestus Bakery street & interior plaque
  sign_bakery: () => mk(1024, 340, (g, w, h) => {
    marblePlaque(g, w, h, '#995c25', '#f7e6c4', '#dec08e');
    // Scored Roman loaf icon on left
    g.fillStyle = '#c27b2b';
    g.beginPath(); g.arc(145, 175, 72, 0, Math.PI * 2); g.fill();
    g.strokeStyle = '#5c310f'; g.lineWidth = 7; g.stroke();
    for (let k = 0; k < 4; k++) {
      const a = (k * Math.PI) / 4;
      g.beginPath();
      g.moveTo(145 - Math.cos(a) * 65, 175 - Math.sin(a) * 65);
      g.lineTo(145 + Math.cos(a) * 65, 175 + Math.sin(a) * 65);
      g.stroke();
    }
    g.fillStyle = '#522212';
    g.font = 'bold 74px Georgia, serif'; g.textAlign = 'center';
    g.fillText('PISTRINUM', w * 0.58, 154);
    g.fillStyle = '#99321b';
    g.font = 'bold 54px sans-serif';
    g.fillText('MODESTUS BAKERY', w * 0.58, 242);
  }),

  // Vineyard hillside wooden sign
  sign_vineyard: () => mk(1024, 420, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, 0, h);
    gr.addColorStop(0, '#5a391e'); gr.addColorStop(1, '#3d2511');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#91b84d'; g.lineWidth = 18; g.strokeRect(18, 18, w - 36, h - 36);
    // Grape cluster illustration on left
    const pts = [[120, 145], [160, 145], [200, 145], [140, 185], [180, 185], [160, 225], [160, 265]];
    g.fillStyle = '#7e308f';
    for (const [gx, gy] of pts) {
      g.beginPath(); g.arc(gx, gy, 24, 0, Math.PI * 2); g.fill();
      g.strokeStyle = '#3b1047'; g.lineWidth = 4; g.stroke();
    }
    g.fillStyle = '#6eb846';
    g.beginPath(); g.ellipse(165, 102, 42, 20, -0.3, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#fff5d8';
    g.font = 'bold 72px Georgia, serif'; g.textAlign = 'center';
    g.fillText('VINUM', w * 0.60, 152);
    g.fillText('VESUVINUM', w * 0.60, 232);
    g.fillStyle = '#c5e86c';
    g.font = 'bold 42px sans-serif';
    g.fillText('TOP-RATED GRAPES', w * 0.60, 322);
  }),

  // Ash accumulation measuring post sign (c4_inch / d1_wait)
  sign_ash_measure: () => mk(768, 512, (g, w, h) => {
    g.fillStyle = '#f8e6b8'; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#2d2522'; g.lineWidth = 18; g.strokeRect(14, 14, w - 28, h - 28);
    g.fillStyle = '#b52824'; g.fillRect(24, 24, w - 48, 118);
    g.fillStyle = '#fff7e0'; g.font = 'bold 62px sans-serif'; g.textAlign = 'center';
    g.fillText('ASH FALL RATE', w / 2, 104);
    g.fillStyle = '#1d1917'; g.font = 'bold 124px sans-serif';
    g.fillText('6 INCHES', w / 2, 290);
    g.fillStyle = '#99221d'; g.font = 'bold 88px sans-serif';
    g.fillText('PER HOUR', w / 2, 405);
    // Ruler ticks down both sides
    g.fillStyle = '#2b2421';
    for (let y = 165; y <= h - 45; y += 34) {
      g.fillRect(26, y, 42, 8);
      g.fillRect(w - 68, y, 42, 8);
    }
  }),

  // 1748 Bourbon excavation sign
  sign_scavi: () => mk(1024, 360, (g, w, h) => {
    marblePlaque(g, w, h, '#8c5a2b', '#e7dac2', '#c8b698');
    g.fillStyle = '#2b2019';
    g.font = 'bold 104px Georgia, serif'; g.textAlign = 'center';
    g.fillText('SCAVI · 1748', w / 2, 178);
    g.fillStyle = '#8b261d';
    g.font = 'bold 46px sans-serif';
    g.fillText('BOURBON EXCAVATION SITE', w / 2, 274);
  }),

  // Golden 81 LOAVES museum plaque at the excavated oven
  sign_81_loaves: () => mk(1024, 340, (g, w, h) => {
    const gr = g.createLinearGradient(0, 0, w, h);
    gr.addColorStop(0, '#5e1714'); gr.addColorStop(0.5, '#8a231d'); gr.addColorStop(1, '#5e1714');
    g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.strokeStyle = '#ffd24c'; g.lineWidth = 20; g.strokeRect(18, 18, w - 36, h - 36);
    g.fillStyle = '#ffdf6b';
    g.font = 'bold 126px sans-serif'; g.textAlign = 'center';
    g.fillText('81 LOAVES', w / 2, 184);
    g.fillStyle = '#fff5d8';
    g.font = 'bold 46px sans-serif';
    g.fillText('STILL IN THE OVEN · 79 AD', w / 2, 276);
  }),
};
