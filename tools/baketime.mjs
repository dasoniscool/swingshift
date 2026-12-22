import { bake } from '../src/bake.js'; import { makers } from '../src/levels.js';
const id = process.argv[2], t = Date.now(), g = bake(makers[id]()); let r, n = 0; while (!(r = g.next()).done) n++;
const v = r.value; let nan = 0, s = 0, c = 0; for (let i = 0; i < v.map.length; i += 4) { if (!Number.isFinite(v.map[i])) nan++; if (v.map[i] !== 1) { s += v.map[i]; c++; } }
console.log(id, Date.now() - t, 'ms texels', v.texels, 'H', v.H, 'tris', v.IX.length / 3, 'nan', nan, 'mean', (s / c).toFixed(3));
