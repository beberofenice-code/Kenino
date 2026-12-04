// Fast cam+actor dump (no card rendering) for framing.py: node tools/dump_frames.mjs out.json
import fs from 'fs';
const m = await import(new URL('../web/story.js', import.meta.url));
const out = [];
for (let f = 0; f < m.TOTAL; f++) {
  const S = m.shotAt(f);
  out.push({ f, sid: S.id, set: S.set, cam: m.camAt(f, S.id), actors: m.actorsAt(f, null, S.id).map((a) => ({ who: JSON.parse(a.key)[0], pose: JSON.parse(a.key)[1].pose, x: a.x, y: a.y, z: a.z, s: a.s })) });
}
fs.writeFileSync(process.argv[2], JSON.stringify(out));
