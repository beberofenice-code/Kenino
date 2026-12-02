// Canvas textures for "Ang Aksidente" Part 1 (signs, labels, clock face). Blender loads them from data/tex/<name>.png.
const C = (w, h, draw) => { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); return c; };
const INK = '#2e211d';
// auto-fit text lines onto a board (never overflow)
const board = (w, h, bg, fg, lines, { border = '#f0c75a', font = 'Arial Black, Impact, sans-serif', rim = 18 } = {}) => C(w, h, (g) => {
  g.fillStyle = bg; g.fillRect(0, 0, w, h);
  g.strokeStyle = border; g.lineWidth = rim; g.strokeRect(rim, rim, w - 2 * rim, h - 2 * rim);
  g.strokeStyle = INK; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8);
  const n = lines.length, lh = (h - 4 * rim) / n;
  lines.forEach((t, i) => { let s = lh * 0.78; g.font = `900 ${s}px ${font}`; while (g.measureText(t).width > w - 6 * rim && s > 8) { s -= 2; g.font = `900 ${s}px ${font}`; }
    g.textAlign = 'center'; g.textBaseline = 'middle'; const y = 2 * rim + lh * (i + 0.5);
    g.lineWidth = s * 0.12; g.strokeStyle = INK; g.strokeText(t, w / 2, y); g.fillStyle = Array.isArray(fg) ? fg[i % fg.length] : fg; g.fillText(t, w / 2, y); });
  // painted grain
  for (let i = 0; i < 400; i++) { g.fillStyle = `rgba(0,0,0,${Math.random() * 0.05})`; g.fillRect(Math.random() * w, Math.random() * h, 2 + Math.random() * 20, 2); }
});
export const TEXTURES = {
  jeepsign: () => board(1024, 256, '#fff2c2', ['#d62f2f'], ['BAWAL MAG-ALALA'], { border: '#2f6fd6' }),
  jeepside: () => C(1024, 256, (g, w, h) => { g.fillStyle = '#e9eef2'; g.fillRect(0, 0, w, h); const cols = ['#d62f2f', '#f2b733', '#2f6fd6', '#3aa65a'];
    cols.forEach((c, i) => { g.fillStyle = c; g.fillRect(0, 150 + i * 22, w, 14); });
    g.font = '900 86px Arial Black, sans-serif'; g.textAlign = 'center'; g.lineWidth = 10; g.strokeStyle = INK; g.strokeText('QUIAPO - ??? ', w / 2, 100); g.fillStyle = '#d62f2f'; g.fillText('QUIAPO - ??? ', w / 2, 100); }),
  bakery: () => board(1024, 300, '#f6d27a', ['#7a3b12', '#b8282b'], ['PANADERYA', 'NI MANG OBET'], { border: '#b8282b' }),
  sari: () => board(1024, 300, '#2f6fd6', ['#ffffff', '#ffd84a'], ['SARI-SARI STORE', 'BAWAL UTANG (BUKAS PWEDE)'], { border: '#ffd84a' }),
  kanto1: () => board(512, 200, '#2f8a4a', '#ffffff', ['KANTO 1'], { border: '#ffffff', rim: 12 }),
  kanto2: () => board(512, 200, '#2f8a4a', '#ffffff', ['KANTO 2'], { border: '#ffffff', rim: 12 }),
  kanto3: () => board(512, 200, '#2f8a4a', '#ffffff', ['KANTO 3'], { border: '#ffffff', rim: 12 }),
  calendar: () => C(512, 640, (g, w, h) => { g.fillStyle = '#fbf6e8'; g.fillRect(0, 0, w, h); g.fillStyle = '#d62f2f'; g.fillRect(0, 0, w, 170);
    g.textAlign = 'center'; g.font = '900 110px Arial Black, sans-serif'; g.fillStyle = '#fff'; g.fillText('LUNES', w / 2, 125);
    g.fillStyle = INK; g.font = '900 300px Arial Black, sans-serif'; g.fillText('13', w / 2, 480); g.lineWidth = 10; g.strokeStyle = INK; g.strokeRect(5, 5, w - 10, h - 10); }),
  boxlabel: () => C(256, 128, (g, w, h) => { g.fillStyle = '#d9b27a'; g.fillRect(0, 0, w, h); g.fillStyle = '#b8282b'; g.font = '900 40px Arial Black, sans-serif'; g.textAlign = 'center'; g.fillText('PANDESAL', w / 2, 62);
    g.fillStyle = '#7a3b12'; g.font = 'bold 26px sans-serif'; g.fillText('MAINIT PA!', w / 2, 100); g.strokeStyle = INK; g.lineWidth = 8; g.strokeRect(4, 4, w - 8, h - 8); }),
  clock: () => C(512, 512, (g, w, h) => { g.fillStyle = '#fffaf0'; g.beginPath(); g.arc(256, 256, 250, 0, 7); g.fill(); g.lineWidth = 16; g.strokeStyle = INK; g.stroke();
    g.fillStyle = INK; g.font = '900 56px Arial Black, sans-serif'; g.textAlign = 'center'; g.textBaseline = 'middle';
    for (let i = 1; i <= 12; i++) { const a = i / 12 * Math.PI * 2; g.fillText(String(i), 256 + Math.sin(a) * 195, 256 - Math.cos(a) * 195); }
    g.fillStyle = '#d62f2f'; g.font = 'bold 30px sans-serif'; g.fillText('LATE KA NA', 256, 340); }),
  welcome: () => board(768, 840, '#fdf3d0', ['#7b4fb8', '#7b4fb8', '#d62f2f', '#2f6fd6', '#2f6fd6'], ['MALIGAYANG', 'PAGDATING,', 'RODEL!', '50 TAON KA', 'NAMING HININTAY'], { border: '#7af0ff' }),
};
