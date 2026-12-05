// Render a cast design sheet: node cast_sheet.mjs <project_dir> <out.png>
// Draws every CAST entry (locked rick.js renderer) in 3 expressions/poses on a light card grid.
import { chromium } from 'playwright';
import fs from 'fs';
import path from 'path';
import http from 'http';

const proj = path.resolve(process.argv[2]);
const out = path.resolve(process.argv[3]);
const slug = path.basename(proj);
const castSrc = fs.readFileSync(path.join(proj, `${slug}_cast.js`), 'utf8');
const castObj = castSrc.slice(castSrc.indexOf('export const CAST'));
fs.writeFileSync(path.join(proj, 'web', '_cast_sheet_data.js'), castObj);
const html = `<!doctype html><html><body style="margin:0;background:#fff"><canvas id=c></canvas><script type=module>
import * as T from './toon.js';
import { CAST } from './_cast_sheet_data.js';
const names = Object.keys(CAST), poses = [
  { expr: 'grin', L: 'hang', R: 'wave' },
  { expr: 'shock', L: 'up', R: 'up' },
  { expr: 'smirk', L: 'hip', R: 'holdUp', propR: 'PROP' },
];
const PROPFOR = { modestus: 'peel', felix: 'winejug', julia: 'basket', gaius: 'winecup', rufus: 'grapes', lucius: 'loaf', alcubierre: 'lantern', tommaso: 'pickaxe' };
const cw = 300, ch = 470, cv = document.getElementById('c');
cv.width = cw * 3 * 3; cv.height = ch * Math.ceil(names.length / 3) + 10;
const g = cv.getContext('2d'); g.fillStyle = '#f3efe6'; g.fillRect(0, 0, cv.width, cv.height);
names.forEach((n, i) => {
  const col = i % 3, row = Math.floor(i / 3);
  poses.forEach((p, k) => {
    const x0 = (col * 3 + k) * cw, y0 = row * ch;
    g.fillStyle = (col + row) % 2 ? '#e9e2d3' : '#efe9dc'; g.fillRect(x0 + 4, y0 + 4, cw - 8, ch - 8);
    g.save(); g.translate(x0 + cw / 2, y0 + ch - 40); const s = CAST[n].kid ? 0.42 : 0.38; g.scale(s, s);
    T.rick(g, CAST[n], { ...p, propR: p.propR ? PROPFOR[n] : null });
    g.restore();
    if (k === 0) { g.fillStyle = '#2e211d'; g.font = 'bold 26px sans-serif'; g.fillText(n.toUpperCase(), x0 + 14, y0 + 34); }
  });
});
window.done = true;
</script></body></html>`;
fs.writeFileSync(path.join(proj, 'web', '_cast_sheet.html'), html);
const srv = http.createServer((q, r) => { const f = path.join(proj, 'web', decodeURIComponent(q.url.split('?')[0])); if (!fs.existsSync(f)) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': f.endsWith('.js') ? 'text/javascript' : 'text/html' }); r.end(fs.readFileSync(f)); }).listen(8765);
const b = await chromium.launch();
const pg = await b.newPage();
pg.on('console', (m) => console.log('[page]', m.text())); pg.on('pageerror', (e) => console.log('[err]', e.message));
await pg.goto('http://localhost:8765/_cast_sheet.html');
await pg.waitForFunction(() => window.done, null, { timeout: 30000 });
const el = await pg.$('#c'); await el.screenshot({ path: out });
await b.close(); srv.close();
fs.unlinkSync(path.join(proj, 'web', '_cast_sheet.html')); fs.unlinkSync(path.join(proj, 'web', '_cast_sheet_data.js'));
console.log('wrote', out);
