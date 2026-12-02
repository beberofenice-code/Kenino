// Design sheet: node Claude/sheet/sheet.mjs out.png  (run from the project dir)
import { chromium } from 'playwright'; import fs from 'fs';
const toon = fs.readFileSync('web/toon.js', 'utf8'); const castSrc = fs.readFileSync('aksidente_p1_cast.js', 'utf8');
const CAST = castSrc.slice(castSrc.indexOf('export const CAST'));
const rows = [
  ['rodel', 'RODEL', {}], ['rodel', 'Rodel: shock', { expr: 'shock', L: 'up', R: 'up', propL: null }], ['rodel', 'Rodel: pedalling', { expr: 'angry', L: 'hold', R: 'hold', propL: null, walk: 0.25 }],
  ['bining', 'ALING BINING', {}], ['tambay1', 'TAMBAY 1', {}], ['tambay2', 'TAMBAY 2', {}], ['tambay3', 'TAMBAY 3', {}],
  ['taho', 'TAHO VENDOR', {}], ['elder', 'THE OLD MAN', {}], ['folk1', 'OTHERWORLD FOLK', {}], ['folk2', 'OTHERWORLD KID', {}],
];
const html = `<html><body style="margin:0"><canvas id=c width=2400 height=1640></canvas><script type=module>
const M = await import(URL.createObjectURL(new Blob([${JSON.stringify(toon)} + "\\n" + ${JSON.stringify(CAST)}], {type:'text/javascript'})));
const g = document.getElementById('c').getContext('2d'); g.fillStyle = '#9fd3e8'; g.fillRect(0,0,2400,1640);
g.fillStyle='#2e211d'; g.font='bold 44px sans-serif'; g.fillText('NEW CAST', 1880, 1000); g.font='28px sans-serif'; g.fillText('Ang Aksidente, Part 1', 1880, 1046);
const rows = ${JSON.stringify(rows)};
rows.forEach(([k, label, extra], i) => { const c = M.CAST[k]; const col = i % 6, row = Math.floor(i / 6); const x = 200 + col * 400, y = 740 + row * 800;
  g.save(); g.translate(x, y); g.scale(0.95, 0.95); M.rick(g, c.o, { ...c.opts, ...extra }); if (k === 'elder') M.elderMarks(g); g.restore();
  g.fillStyle='#2e211d'; g.font='bold 30px sans-serif'; g.textAlign='center'; g.fillText(label, x, y + 46); g.textAlign='left'; });
window.done = true;</script></body></html>`;
const br = await chromium.launch(); const pg = await br.newPage({ viewport: { width: 2400, height: 1640 } });
pg.on('pageerror', e => console.log('ERR', e.message)); pg.on('console', m => console.log(m.text()));
await pg.setContent(html); await pg.waitForFunction(() => window.done, null, { timeout: 30000 });
await (await pg.$('#c')).screenshot({ path: process.argv[2] }); await br.close();
