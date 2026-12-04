// High-res procedural canvas textures for 3D PBR hero props & in-world signs
// Project: pudding_guy ("The Man Who Bought 12,000 Puddings And Never Ate One")
// Exported by blender/export.mjs -> data/tex/<name>.png and loaded via mat_tex(name).

const C = (w, h, draw) => {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  draw(c.getContext('2d'), w, h);
  return c;
};
const INK = '#241a16';

const grain = (g, w, h, amt = 0.045, count = 480) => {
  let s = 1337;
  const rnd = () => ((s = (s * 16807) % 2147483647) / 2147483647);
  for (let i = 0; i < count; i++) {
    g.fillStyle = `rgba(0,0,0,${(rnd() * amt).toFixed(3)})`;
    g.fillRect(rnd() * w, rnd() * h, 2 + rnd() * 24, 2 + rnd() * 3);
  }
};

const fitText = (g, txt, maxW, startPx, font = 'Arial Black, Impact, sans-serif') => {
  let s = startPx;
  g.font = `900 ${s}px ${font}`;
  while (g.measureText(txt).width > maxW && s > 10) {
    s -= 2;
    g.font = `900 ${s}px ${font}`;
  }
  return s;
};

const board = (w, h, bg, fg, lines, { border = '#e8b944', sub = null, rim = 20 } = {}) => C(w, h, (g) => {
  const gr = g.createLinearGradient(0, 0, 0, h);
  gr.addColorStop(0, bg);
  gr.addColorStop(1, bg);
  g.fillStyle = gr; g.fillRect(0, 0, w, h);
  // Subtle aged vignette
  const vg = g.createRadialGradient(w / 2, h / 2, h * 0.25, w / 2, h / 2, w * 0.68);
  vg.addColorStop(0, 'rgba(255,255,255,0.06)');
  vg.addColorStop(1, 'rgba(0,0,0,0.22)');
  g.fillStyle = vg; g.fillRect(0, 0, w, h);

  g.strokeStyle = border; g.lineWidth = rim;
  g.strokeRect(rim, rim, w - 2 * rim, h - 2 * rim);
  g.strokeStyle = INK; g.lineWidth = 8;
  g.strokeRect(4, 4, w - 8, h - 8);

  const usableH = h - 4 * rim - (sub ? 56 : 0);
  const lh = usableH / lines.length;
  lines.forEach((t, i) => {
    const s = fitText(g, t, w - 6 * rim, lh * 0.80);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    const y = 2 * rim + lh * (i + 0.5);
    g.lineWidth = Math.max(4, s * 0.11); g.strokeStyle = INK; g.strokeText(t, w / 2, y);
    g.fillStyle = Array.isArray(fg) ? fg[i % fg.length] : fg; g.fillText(t, w / 2, y);
  });
  if (sub) {
    fitText(g, sub, w - 6 * rim, 38);
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillStyle = border; g.fillText(sub, w / 2, h - 2 * rim - 24);
  }
  grain(g, w, h, 0.05, 500);
});

const tile = (w, h, draw) => C(w, h, draw);
const txt = (g, s, x, y, px, col, font = 'Arial Black, Impact, sans-serif', stroke = null) => {
  g.font = `900 ${px}px ${font}`; g.textAlign = 'center'; g.textBaseline = 'middle';
  if (stroke) { g.lineWidth = px * 0.12; g.strokeStyle = stroke; g.strokeText(s, x, y); }
  g.fillStyle = col; g.fillText(s, x, y);
};
const barcode = (g, x, y, w, h) => {
  g.fillStyle = '#fff'; g.fillRect(x, y, w, h); let s = 7;
  for (let px = x + w * 0.06; px < x + w * 0.94;) { s = (s * 16807) % 2147483647; const bw = 2 + (s % 4) * 2; if ((s >> 3) % 3) { g.fillStyle = '#111'; g.fillRect(px, y + h * 0.08, bw, h * 0.72); } px += bw + 2; }
  g.fillStyle = '#111'; g.font = `bold ${Math.round(h * 0.16)}px monospace`; g.textAlign = 'center'; g.fillText('0 72830 01999 3', x + w / 2, y + h * 0.92);
};
const digits = (val, bg = '#141a24', fg = '#ffd23f') => C(1280, 420, (g, w, h) => {
  g.fillStyle = '#2a1f18'; g.fillRect(0, 0, w, h); g.fillStyle = bg; g.fillRect(24, 24, w - 48, h - 48);
  txt(g, 'FREQUENT FLYER MILES', w / 2, 76, 52, '#e6edf5');
  const s = val; const cw = (w - 120) / s.length;
  for (let i = 0; i < s.length; i++) {
    const x = 60 + i * cw; if (s[i] !== ',') { g.fillStyle = '#0b0f16'; g.fillRect(x + 6, 130, cw - 12, 250); g.fillStyle = 'rgba(255,255,255,0.06)'; g.fillRect(x + 6, 130, cw - 12, 125); }
    txt(g, s[i], x + cw / 2, 258, 200, fg, 'Courier New, monospace');
    if (s[i] !== ',') { g.fillStyle = '#000'; g.fillRect(x + 6, 253, cw - 12, 5); }
  }
});
const tally = (val, note) => C(900, 560, (g, w, h) => {
  g.fillStyle = '#6b4a2b'; g.fillRect(0, 0, w, h); g.fillStyle = '#23382c'; g.fillRect(28, 28, w - 56, h - 56);
  g.strokeStyle = 'rgba(255,255,255,0.12)'; g.lineWidth = 30; g.beginPath(); g.moveTo(80, 420); g.lineTo(760, 120); g.stroke();
  txt(g, 'PUDDING COUNT', w / 2, 110, 64, '#f4efe2', 'Comic Sans MS, Chalkboard, sans-serif');
  txt(g, val, w / 2, 280, 190, '#ffffff', 'Comic Sans MS, Chalkboard, sans-serif');
  txt(g, note, w / 2, 440, 54, '#ffd166', 'Comic Sans MS, Chalkboard, sans-serif');
});

export const TEXTURES = {
  // ---- pudding cup wrap: brown stripe, cocoa swirl, MILES star, barcode ----
  cup_label: () => C(1024, 256, (g, w, h) => {
    g.fillStyle = '#5a2f17'; g.fillRect(0, 0, w, h);
    g.fillStyle = '#f4e6cf'; g.fillRect(0, 60, w, 136);
    for (let k = 0; k < 2; k++) { const ox = k * 512;
      txt(g, 'CHOCO', ox + 150, 104, 54, '#5a2f17'); txt(g, 'PUDDING', ox + 150, 158, 46, '#c0392b');
      g.fillStyle = '#f2c14e'; g.beginPath(); for (let i = 0; i < 10; i++) { const a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 22 : 52; g.lineTo(ox + 340 + r * Math.cos(a), 128 + r * Math.sin(a)); } g.closePath(); g.fill();
      txt(g, 'MILES', ox + 340, 128, 18, '#7a1f12');
      barcode(g, ox + 410, 76, 90, 104); }
    txt(g, 'NET WT 4 OZ', w / 2, 30, 26, '#f2c14e'); txt(g, '+ FREE AIRLINE MILES!', w / 2, 226, 30, '#f2c14e');
  }),
  case_print: () => C(512, 384, (g, w, h) => { g.translate(w, h); g.rotate(Math.PI); g.fillStyle = '#c99a5e'; g.fillRect(0, 0, w, h); grain(g, w, h, 0.08, 900);
    g.fillStyle = '#5a2f17'; g.fillRect(0, 120, w, 150); txt(g, 'CHOCO PUDDING', w / 2, 170, 52, '#f4e6cf'); txt(g, '48 CUPS', w / 2, 232, 40, '#f2c14e');
    txt(g, 'THIS SIDE UP', w / 2, 50, 30, '#5a2f17'); g.strokeStyle = '#5a2f17'; g.lineWidth = 6; g.strokeRect(10, 10, w - 20, h - 20); barcode(g, 330, 290, 150, 80); }),
  cup_lid: () => C(256, 256, (g, w, h) => { const r = g.createRadialGradient(100, 90, 10, 128, 128, 128); r.addColorStop(0, '#ffffff'); r.addColorStop(1, '#b9c2cc'); g.fillStyle = r; g.fillRect(0, 0, w, h); txt(g, 'PEEL', 128, 128, 50, '#c0392b'); }),
  // ---- macro cutaway: the tiny print ----
  label_macro: () => C(900, 1100, (g, w, h) => {
    g.fillStyle = '#f7eedd'; g.fillRect(0, 0, w, h); g.fillStyle = '#5a2f17'; g.fillRect(0, 0, w, 170);
    txt(g, 'CHOCO PUDDING', w / 2, 88, 92, '#f7eedd');
    txt(g, 'FREQUENT FLYER BONUS', w / 2, 250, 58, '#c0392b');
    txt(g, '10 BARCODES', w / 2, 420, 120, '#1b1f24'); txt(g, '=', w / 2, 540, 120, '#1b1f24'); txt(g, '1,000 MILES', w / 2, 670, 120, '#1a6fd1');
    txt(g, 'EARLY BIRD: DOUBLE MILES!', w / 2, 800, 48, '#c0392b');
    barcode(g, 250, 860, 400, 200);
    g.fillStyle = '#8a7f70'; g.font = '16px sans-serif'; g.textAlign = 'center'; g.fillText('*offer ends Dec 31 1999. limit: none. seriously, none.', w / 2, 1085);
  }),
  price_tag: () => C(512, 256, (g, w, h) => { g.fillStyle = '#ffe14d'; g.fillRect(0, 0, w, h); g.strokeStyle = '#1b1f24'; g.lineWidth = 10; g.strokeRect(5, 5, w - 10, h - 10);
    txt(g, '25¢', 170, 128, 150, '#c0392b'); txt(g, 'CHOCO', 390, 90, 44, '#1b1f24'); txt(g, 'PUDDING', 390, 150, 40, '#1b1f24'); txt(g, 'EACH', 390, 205, 34, '#5a2f17'); }),
  aisle7: () => board(1024, 520, '#1d4f91', ['#ffffff', '#ffe066', '#ffffff'], ['AISLE 7', 'PUDDING', '& GELATIN'], { border: '#ffe066', sub: 'NOW 100% EMPTIER' }),
  y2k_banner: () => board(1400, 300, '#c0392b', ['#ffffff', '#fff275'], ['Y2K READY? STOCK UP!', 'EVERYTHING MUST GO'], { border: '#fff275' }),
  cal_1999: () => C(512, 640, (g, w, h) => { g.fillStyle = '#fbf6ea'; g.fillRect(0, 0, w, h); g.fillStyle = '#c0392b'; g.fillRect(0, 0, w, 170);
    txt(g, 'DEC', w / 2, 88, 110, '#ffffff'); txt(g, '1999', w / 2, 330, 190, '#1b1f24'); txt(g, 'COUNTDOWN TO Y2K', w / 2, 500, 40, '#c0392b');
    for (let i = 0; i < 7; i++) { g.strokeStyle = '#c0392b'; g.lineWidth = 8; g.beginPath(); g.moveTo(60 + i * 60, 560); g.lineTo(100 + i * 60, 610); g.moveTo(100 + i * 60, 560); g.lineTo(60 + i * 60, 610); g.stroke(); } }),
  tv_y2k: () => C(800, 520, (g, w, h) => { g.fillStyle = '#0b1e4d'; g.fillRect(0, 0, w, h); g.fillStyle = '#c0392b'; g.fillRect(0, 380, w, 140);
    txt(g, 'Y2K!', w / 2, 200, 240, '#ffe14d', undefined, '#000'); txt(g, 'BREAKING: COMPUTERS MAY FORGET 1900', w / 2, 450, 34, '#ffffff'); txt(g, 'LIVE', 80, 50, 40, '#ff4d4d'); }),
  tv_globe: () => C(800, 520, (g, w, h) => { g.fillStyle = '#2a0707'; g.fillRect(0, 0, w, h);
    const r = g.createRadialGradient(400, 220, 20, 400, 220, 170); r.addColorStop(0, '#5bd0ff'); r.addColorStop(1, '#0d4b8c'); g.fillStyle = r; g.beginPath(); g.arc(400, 220, 170, 0, 7); g.fill();
    g.fillStyle = '#3ba55c'; g.beginPath(); g.ellipse(350, 180, 70, 45, 0.4, 0, 7); g.fill(); g.beginPath(); g.ellipse(460, 270, 50, 70, -0.3, 0, 7); g.fill();
    txt(g, '00:00:00', w / 2, 455, 90, '#ff3b3b', 'Courier New, monospace'); }),
  floor_tiles: () => C(512, 512, (g, w, h) => { for (let y = 0; y < 4; y++) for (let x = 0; x < 4; x++) { g.fillStyle = (x + y) % 2 ? '#e9e4da' : '#c9d7d0'; g.fillRect(x * 128, y * 128, 128, 128); } grain(g, w, h, 0.05, 900); }),
  checkout_sign: () => board(900, 300, '#2c7a3f', ['#ffffff', '#ffe066'], ['CHECKOUT 3', '10 ITEMS OR LESS'], { border: '#ffe066', sub: '(12,000 PUDDINGS = 1 ITEM?)' }),
  // ---- lot street signs ----
  st_mart: () => board(1024, 300, '#1b7a46', ['#ffffff', '#ffe066'], ['VALLEY', 'FOODS'], { border: '#ffe066' }),
  st_grocer: () => board(1024, 300, '#b82e24', ['#ffffff', '#ffe066'], ['SAV-MORE', 'GROCERY'], { border: '#ffe066' }),
  st_market: () => board(1024, 300, '#1d4f91', ['#ffffff', '#9be04a'], ['DAVIS', 'MARKET'], { border: '#9be04a' }),
  st_pantry: () => board(1024, 300, '#6d3fa0', ['#fff3b0', '#ffffff'], ['PANTRY', 'PLUS'], { border: '#fff3b0' }),
  st_corner: () => board(1024, 300, '#a6602a', ['#ffffff', '#ffe066'], ['CORNER', 'STORE'], { border: '#ffe066' }),
  st_save: () => board(1024, 300, '#127a7a', ['#ffffff', '#ffe066'], ['SUPER', 'SAVER'], { border: '#ffe066' }),
  pudding_guy: () => C(800, 600, (g, w, h) => { g.fillStyle = '#fffdf2'; g.fillRect(0, 0, w, h); g.save(); g.translate(w / 2, h / 2); g.rotate(-0.05);
    txt(g, 'NO MORE PUDDING', 0, -170, 70, '#c0392b', 'Comic Sans MS, Chalkboard, sans-serif'); txt(g, 'FOR', 0, -80, 60, '#1b1f24', 'Comic Sans MS, sans-serif');
    txt(g, '"PUDDING GUY"', 0, 30, 104, '#1d4f91', 'Comic Sans MS, Chalkboard, sans-serif'); txt(g, '- MGMT', 120, 160, 56, '#1b1f24', 'Comic Sans MS, sans-serif'); g.restore();
    g.fillStyle = 'rgba(240,230,160,0.8)'; for (const [x, y] of [[40, 20], [w - 110, 20], [40, h - 50], [w - 110, h - 50]]) g.fillRect(x, y, 70, 30); }),
  week2: () => board(900, 280, '#1b1f24', ['#ffe066', '#ffffff'], ['WEEK 2', '10 STORES - 0 PUDDING LEFT'], { border: '#ffe066' }),
  // ---- home ----
  tally0: () => tally('1,000', 'GARAGE: FULL'), tally1: () => tally('5,000', 'HALLWAY: FULL'), tally2: () => tally('9,000', 'SOFA: GONE'), tally3: () => tally('12,150', 'WIFE: NOT AMUSED'),
  // ---- hall ----
  food_drive: () => board(1600, 380, '#c0392b', ['#ffffff', '#ffe066'], ['COMMUNITY FOOD DRIVE', 'THANK YOU, PUDDING GUY!'], { border: '#ffe066' }),
  peel_station: () => board(900, 300, '#2b3f73', ['#ffffff', '#9be04a'], ['BARCODE PEELING', 'STATION'], { border: '#9be04a', sub: 'KEEP THE PUDDING!' }),
  bottle_return: () => board(700, 420, '#1b7a46', ['#ffffff', '#ffe066', '#ffffff'], ['BOTTLE', 'RETURN', '5¢ EACH'], { border: '#ffe066' }),
  // ---- office ----
  cnt0: () => digits('0,000,000'), cnt1: () => digits('0,312,500'), cnt2: () => digits('0,625,000'), cnt3: () => digits('0,937,500'), cnt4: () => digits('1,250,000', '#141a24', '#5dff8a'),
  moon_poster: () => board(640, 820, '#0f1b3d', ['#ffffff', '#ffe066', '#ffffff', '#9be04a'], ['MOON', '238,900 MI', 'ONE WAY', 'FLY ANYWAY!'], { border: '#ffe066' }),
  tax_form: () => C(700, 900, (g, w, h) => { g.fillStyle = '#f4f7f1'; g.fillRect(0, 0, w, h); g.fillStyle = '#2d5a3d'; g.fillRect(0, 0, w, 110);
    txt(g, 'FORM 1999-PUD', w / 2, 58, 60, '#ffffff'); g.fillStyle = '#1b1f24'; g.font = '28px monospace'; g.textAlign = 'left';
    ['Charitable donation:', '  12,150 cups pudding', '  to: local food bank', '', 'Fair value ...... $815.00', '', 'Signed: D. Phillips'].forEach((s, i) => g.fillText(s, 50, 190 + i * 60));
    txt(g, '$815', w / 2, 690, 150, '#2d5a3d'); g.strokeStyle = '#9aa7a0'; g.lineWidth = 3; for (let y = 160; y < 600; y += 60) { g.beginPath(); g.moveTo(40, y + 14); g.lineTo(w - 40, y + 14); g.stroke(); } }),
  stamp: () => C(600, 260, (g, w, h) => { g.clearRect(0, 0, w, h); g.strokeStyle = '#d42a2a'; g.lineWidth = 18; g.strokeRect(14, 14, w - 28, h - 28); txt(g, 'DEDUCTED!', w / 2, h / 2, 110, '#d42a2a'); }),
  miles_dept: () => board(1100, 300, '#1a2a4a', ['#ffffff', '#7dd3fc'], ['FREQUENT FLYER DEPT.', 'BARCODES IN - MILES OUT'], { border: '#7dd3fc' }),
  // ---- cabin ----
  receipt: () => C(300, 1400, (g, w, h) => { g.fillStyle = '#fffdf5'; g.fillRect(0, 0, w, h); g.fillStyle = '#1b1f24'; g.font = 'bold 24px monospace'; g.textAlign = 'left';
    for (let i = 0; i < 34; i++) g.fillText('PUDDING ...... .25', 18, 50 + i * 36); g.font = 'bold 40px monospace'; g.fillText('$3,140.00', 22, 1340); }),
  first_class: () => board(900, 240, '#22305e', ['#f2c14e'], ['FIRST CLASS'], { border: '#f2c14e' }),
  sunset_window: () => C(512, 768, (g, w, h) => { const gr = g.createLinearGradient(0, 0, 0, h); gr.addColorStop(0, '#5b3a8c'); gr.addColorStop(0.45, '#f08a5d'); gr.addColorStop(0.7, '#ffd27a'); gr.addColorStop(1, '#f6e9d4'); g.fillStyle = gr; g.fillRect(0, 0, w, h);
    g.fillStyle = 'rgba(255,255,255,0.85)'; for (let i = 0; i < 6; i++) { g.beginPath(); g.ellipse(60 + i * 90, 600 + (i % 2) * 40, 90, 34, 0, 0, 7); g.fill(); } }),
  jet_livery: () => board(1400, 260, '#ffffff', ['#c0392b'], ['PUDDING AIRWAYS'], { border: '#1d4f91' }),
};
