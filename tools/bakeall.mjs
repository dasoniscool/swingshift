// Bakes every level's lightmap to public/lights (one process per level). Levels whose geometry and lights did not change are skipped.
import { bake, encode, levelHash } from '../src/bake.js'; import { makers } from '../src/levels.js'; import { deflateSync } from 'zlib'; import { writeFileSync, readFileSync, mkdirSync } from 'fs'; import { spawn } from 'child_process'; import { fileURLToPath } from 'url';
const me = fileURLToPath(import.meta.url), dir = fileURLToPath(new URL('../public/lights/', import.meta.url)), id = process.argv[2]; mkdirSync(dir, { recursive: true });
if (!id) await Promise.all(Object.keys(makers).map(k => new Promise(r => spawn(process.execPath, [me, k], { stdio: 'inherit' }).on('exit', r))));
else {
  const L = makers[id](); if (L.own) process.exit(); const hash = levelHash(L), file = dir + id + '.json'; let old; try { old = JSON.parse(readFileSync(file)).hash; } catch {}
  if (old === hash && process.argv[3] !== '-f') console.log(id, 'up to date'); else { const t = Date.now(), g = bake(L, { rays: 24 }); let r; while (!(r = g.next()).done); const v = r.value, d = deflateSync(encode(v.map), { level: 9 }); writeFileSync(file, JSON.stringify({ hash, any: v.any, data: d.toString('base64') })); console.log(id, ((Date.now() - t) / 1000).toFixed(1) + 's', (d.length / 1024 | 0) + ' KB', v.W + 'x' + v.H); }
}
