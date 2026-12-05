// Design sheet: PLAYWRIGHT_BROWSERS_PATH=/opt/ms-playwright node Claude/sheet/sheet.mjs Claude/sheet/cast_sheet.png
import { chromium } from 'playwright';
import fs from 'fs';

const toon = fs.readFileSync('web/toon.js', 'utf8');
const castSrc = fs.readFileSync('bayan_walang_araw_cast.js', 'utf8');
const CAST = castSrc.slice(castSrc.indexOf('export const CAST'));

const rows = [
  ['martin', 'MARTIN ANDERSEN', {}],
  ['martin', 'Martin: mocked', { expr: 'stern', L: 'cross', R: 'cross' }],
  ['martin', 'Martin: idea!', { expr: 'beam', L: 'up', R: 'holdUp', propR: 'handmirror' }],
  ['ingrid', 'INGRID', {}],
  ['ingrid', 'Ingrid: shiver', { expr: 'nervous', L: 'cross', R: 'cross' }],
  ['ola', 'OLA (skeptic)', {}],
  ['ola', 'Ola: comb joke', { expr: 'smirk', L: 'holdUp', propL: 'handmirror', R: 'holdUp', propR: 'comb' }],
  ['sven', 'SVEN (cable car)', {}],
  ['kari', 'MAYOR KARI', {}],
  ['kari', 'Kari: sunbathing', { expr: 'laugh', L: 'up', R: 'up' }],
  ['lars', 'LARS (kid)', {}],
  ['astrid', 'ASTRID (kid)', {}],
  ['astrid', 'Astrid: glare!', { expr: 'sleepy', L: 'up', R: 'mouth' }],
  ['ola', 'Ola: sunbathing', { expr: 'beam', L: 'up', R: 'wave' }],
  ['sven', 'Sven: shovel', { expr: 'bored', L: 'hold', R: 'hold', propR: 'shovel' }],
];

const html = `<html><body style="margin:0"><canvas id=c width=2500 height=2320></canvas><script type=module>
const M = await import(URL.createObjectURL(new Blob([${JSON.stringify(toon)} + "\\n" + ${JSON.stringify(CAST)}], {type:'text/javascript'})));
const g = document.getElementById('c').getContext('2d');
const bg = g.createLinearGradient(0, 0, 0, 2320);
bg.addColorStop(0, '#a8dbf0'); bg.addColorStop(1, '#e8f4f8');
g.fillStyle = bg; g.fillRect(0, 0, 2500, 2320);

// Title banner
g.fillStyle = '#241b18'; g.font = 'bold 54px sans-serif';
g.fillText('NEW CAST — "Ang Bayan na Ilang Taon Nang Walang Araw" (Rjukan, Norway)', 80, 92);
g.fillStyle = '#4a3d38'; g.font = '28px sans-serif';
g.fillText('Locked characters/rick.js style · Pure white heads · High visible brows · Zero reused characters', 80, 136);

const rows = ${JSON.stringify(rows)};
rows.forEach(([k, label, extra], i) => {
  const c = M.CAST[k];
  const col = i % 5, row = Math.floor(i / 5);
  const x = 250 + col * 500, y = 780 + row * 710;
  // Subtle pedestal shadow disc
  g.save(); g.beginPath(); g.ellipse(x, y + 8, 92, 18, 0, 0, Math.PI * 2);
  g.fillStyle = 'rgba(36,27,24,0.14)'; g.fill(); g.restore();
  g.save(); g.translate(x, y); g.scale(0.86, 0.86);
  M.rick(g, c.o, { ...c.opts, ...extra });
  g.restore();
  g.fillStyle = '#241b18'; g.font = 'bold 28px sans-serif'; g.textAlign = 'center';
  g.fillText(label, x, y + 60); g.textAlign = 'left';
});
window.done = true;
</script></body></html>`;

const execPath = fs.existsSync('/opt/ms-playwright/chromium-1255/chrome-linux/chrome')
  ? '/opt/ms-playwright/chromium-1255/chrome-linux/chrome'
  : fs.existsSync('/opt/ms-playwright/chromium-1255/chrome-linux64/chrome')
    ? '/opt/ms-playwright/chromium-1255/chrome-linux64/chrome'
    : undefined;
const br = await chromium.launch(execPath ? { executablePath: execPath } : {});
const pg = await br.newPage({ viewport: { width: 2500, height: 2320 } });
pg.on('pageerror', e => console.log('ERR', e.message));
pg.on('console', m => console.log(m.text()));
await pg.setContent(html);
await pg.waitForFunction(() => window.done, null, { timeout: 30000 });
await (await pg.$('#c')).screenshot({ path: process.argv[2] });
await br.close();
console.log('wrote', process.argv[2]);
