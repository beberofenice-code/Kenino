// Painted procedural Canvas2D textures for "bayan_walang_araw"
// ("Ang Bayan na Ilang Taon Nang Walang Araw" — Rjukan, Norway). Exported via blender/export.mjs -> data/tex/<name>.png

function mk(w, h, fn) {
  const c = document.createElement('canvas');
  c.width = w; c.height = h;
  const g = c.getContext('2d');
  fn(g, w, h);
  return c;
}

function board(g, w, h, bg, rim, title, tcol, sub, scol, tsize = 96, ssize = 46) {
  g.fillStyle = bg; g.fillRect(0, 0, w, h);
  // Wood grain streaks
  for (let i = 0; i < 26; i++) {
    g.strokeStyle = `rgba(0,0,0,${0.05 + (i % 3) * 0.03})`; g.lineWidth = 2 + (i % 4);
    const y = (i * 37) % h; g.beginPath(); g.moveTo(0, y); g.bezierCurveTo(w * 0.3, y + 8, w * 0.7, y - 8, w, y + 4); g.stroke();
  }
  g.strokeStyle = rim; g.lineWidth = 16; g.strokeRect(16, 16, w - 32, h - 32);
  g.textAlign = 'center';
  g.fillStyle = tcol; g.font = `bold ${tsize}px sans-serif`;
  g.fillText(title, w / 2, sub ? h * 0.5 : h * 0.62);
  if (sub) { g.fillStyle = scol; g.font = `bold ${ssize}px sans-serif`; g.fillText(sub, w / 2, h * 0.8); }
}

function sunIcon(g, x, y, r, col = '#ffd23f') {
  g.fillStyle = col; g.beginPath(); g.arc(x, y, r, 0, Math.PI * 2); g.fill();
  g.strokeStyle = col; g.lineWidth = r * 0.22; g.lineCap = 'round';
  for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6; g.beginPath(); g.moveTo(x + Math.cos(a) * r * 1.35, y + Math.sin(a) * r * 1.35); g.lineTo(x + Math.cos(a) * r * 1.85, y + Math.sin(a) * r * 1.85); g.stroke(); }
}

export const TEXTURES = {
  // Town-square sign
  sign_rjukan: () => mk(1024, 300, (g, w, h) => {
    board(g, w, h, '#24324a', '#f2c14e', 'RJUKAN TORG', '#fff4d6', 'NORGE · 1916', '#ffcf5a', 104, 48);
  }),
  // Café sign + menu
  sign_kafe: () => mk(1024, 300, (g, w, h) => {
    board(g, w, h, '#5a2a1c', '#f0c24b', 'KAFÉ SOLA', '#ffe9b0', 'KAFFE · VAFLER · 1924', '#f6d8a8', 108, 44);
    sunIcon(g, 110, 130, 34, '#ffcf40'); sunIcon(g, w - 110, 130, 34, '#ffcf40');
  }),
  // Cable car station sign
  sign_cable: () => mk(1024, 300, (g, w, h) => {
    board(g, w, h, '#7a1f1f', '#f2e6c8', 'KROSSOBANEN', '#fff6dc', 'SIDEN 1928 · OPP TIL SOLA!', '#ffd166', 104, 44);
  }),
  // Mirror rig plaque on the mountain
  sign_mirror: () => mk(1024, 300, (g, w, h) => {
    board(g, w, h, '#1d2f2a', '#ffd23f', 'SOLSPEILET', '#fff4c2', '3 SALAMIN · 2013', '#ffd23f', 112, 50);
  }),
  // Big blueprint pinned on the café wall / table
  blueprint: () => mk(1024, 720, (g, w, h) => {
    g.fillStyle = '#1f5fa8'; g.fillRect(0, 0, w, h);
    g.strokeStyle = 'rgba(255,255,255,0.18)'; g.lineWidth = 2;
    for (let x = 0; x < w; x += 48) { g.beginPath(); g.moveTo(x, 0); g.lineTo(x, h); g.stroke(); }
    for (let y = 0; y < h; y += 48) { g.beginPath(); g.moveTo(0, y); g.lineTo(w, y); g.stroke(); }
    g.strokeStyle = '#ffffff'; g.lineWidth = 8; g.strokeRect(20, 20, w - 40, h - 40);
    // Valley cross-section
    g.lineWidth = 7; g.beginPath(); g.moveTo(60, 640); g.lineTo(300, 180); g.lineTo(430, 640); g.lineTo(600, 640); g.lineTo(760, 150); g.lineTo(960, 640); g.stroke();
    // Town houses at the bottom
    for (let k = 0; k < 4; k++) { const x = 455 + k * 34; g.strokeRect(x, 600, 26, 40); g.beginPath(); g.moveTo(x - 3, 600); g.lineTo(x + 13, 584); g.lineTo(x + 29, 600); g.stroke(); }
    // Mirrors on the left peak
    g.fillStyle = '#cfefff';
    for (let k = 0; k < 3; k++) { g.save(); g.translate(260 + k * 34, 250 + k * 10); g.rotate(-0.5); g.fillRect(-16, -26, 32, 52); g.strokeRect(-16, -26, 32, 52); g.restore(); }
    // Sun + incoming and reflected rays
    sunIcon(g, 140, 110, 44, '#ffe36b');
    g.setLineDash([22, 14]); g.strokeStyle = '#ffe36b'; g.lineWidth = 8;
    g.beginPath(); g.moveTo(180, 140); g.lineTo(280, 250); g.stroke();
    g.beginPath(); g.moveTo(300, 270); g.lineTo(520, 590); g.stroke();
    g.setLineDash([]);
    g.fillStyle = 'rgba(255,227,107,0.35)'; g.beginPath(); g.ellipse(520, 620, 90, 20, 0, 0, Math.PI * 2); g.fill();
    g.fillStyle = '#ffffff'; g.font = 'bold 62px sans-serif'; g.textAlign = 'left';
    g.fillText('SOLSPEILET', 620, 110);
    g.font = 'bold 36px sans-serif'; g.fillText('M. ANDERSEN · PLANO', 620, 160);
    g.fillStyle = '#ffe36b'; g.font = 'bold 40px sans-serif'; g.textAlign = 'center';
    g.fillText('SINAG → PLAZA', 520, 560);
  }),
  // Classroom chalkboard (wristwatch glare analogy)
  chalkboard: () => mk(1024, 560, (g, w, h) => {
    g.fillStyle = '#23412f'; g.fillRect(0, 0, w, h);
    for (let i = 0; i < 40; i++) { g.fillStyle = `rgba(255,255,255,${0.02 + (i % 3) * 0.01})`; g.fillRect((i * 97) % w, (i * 53) % h, 140, 30); }
    g.strokeStyle = '#8a5a2b'; g.lineWidth = 22; g.strokeRect(11, 11, w - 22, h - 22);
    g.strokeStyle = '#f5f2e8'; g.fillStyle = '#f5f2e8'; g.lineWidth = 6; g.lineCap = 'round';
    g.font = 'bold 64px sans-serif'; g.textAlign = 'left';
    g.fillText('SILAW = LIWANAG', 60, 110);
    // Sun -> watch -> face doodle
    g.beginPath(); g.arc(150, 300, 50, 0, Math.PI * 2); g.stroke();
    for (let k = 0; k < 8; k++) { const a = k * Math.PI / 4; g.beginPath(); g.moveTo(150 + Math.cos(a) * 64, 300 + Math.sin(a) * 64); g.lineTo(150 + Math.cos(a) * 88, 300 + Math.sin(a) * 88); g.stroke(); }
    g.beginPath(); g.moveTo(215, 300); g.lineTo(450, 400); g.stroke();
    g.beginPath(); g.arc(480, 410, 34, 0, Math.PI * 2); g.stroke();
    g.beginPath(); g.moveTo(510, 395); g.lineTo(760, 260); g.stroke();
    g.beginPath(); g.arc(820, 250, 60, 0, Math.PI * 2); g.stroke();
    g.beginPath(); g.moveTo(795, 240); g.lineTo(812, 240); g.moveTo(830, 240); g.lineTo(847, 240); g.stroke();
    g.beginPath(); g.arc(820, 275, 14, 0, Math.PI); g.stroke();
    g.font = 'bold 44px sans-serif'; g.fillText('ARAW → RELO → MUKHA!', 280, 510);
  }),
  // Giant noon clock face for the shadowed town hall tower
  clock_noon: () => mk(512, 512, (g, w, h) => {
    g.fillStyle = '#f5ecd2'; g.beginPath(); g.arc(256, 256, 240, 0, Math.PI * 2); g.fill();
    g.strokeStyle = '#2b1f1c'; g.lineWidth = 18; g.stroke();
    g.fillStyle = '#2b1f1c'; g.font = 'bold 64px serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    const R = ['XII', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI'];
    for (let k = 0; k < 12; k++) { const a = k * Math.PI / 6 - Math.PI / 2; g.font = `bold ${k % 3 ? 40 : 56}px serif`; g.fillText(R[k], 256 + Math.cos(a) * 182, 256 + Math.sin(a) * 182); }
    g.lineCap = 'round'; g.lineWidth = 16; g.beginPath(); g.moveTo(256, 256); g.lineTo(256, 112); g.stroke();
    g.lineWidth = 22; g.beginPath(); g.moveTo(256, 256); g.lineTo(262, 150); g.stroke();
    g.fillStyle = '#c0392b'; g.beginPath(); g.arc(256, 256, 18, 0, Math.PI * 2); g.fill();
  }),
};
