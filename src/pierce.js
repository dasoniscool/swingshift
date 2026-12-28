// What a round goes through. Every solid of a map knows what it is made of, how thick it really is and where its gaps are (tools/outside/shoot.py reads that off the model).
// A gap costs nothing. Everything else costs: thickness along the way of the round, times how hard the stuff is. A gun has so much to spend, and what it spent it does less harm afterwards.
import { raw, inflate } from './kitchen.js'; import { BIG as S } from './size.js';
//             -  snow wood stone metal cloth sand leaves
const HARD = [0, .5, 1, 3, 2.5, .3, 2.5, .15], HOLLOW = [0, 99, .45, 99, .25, .3, 99, .6], AX = ['x', 'y', 'z']; // HOLLOW: a big crate is boards with something inside, never a solid block
export const POWER = { pistol: .36, revolver: .5, rifle: .62, marks: .9, sniper: 1.4 }; // metres of wood, in metres of the game
export const power = g => (g.punch ?? POWER[g.kind] ?? .5) * S / 1.485;

export async function readSolids(id, W) {
  if (W.shot === id) return; W.shot = id; let b; try { b = await inflate(await raw(id + '/shoot.bin')); } catch { return; } const v = new DataView(b.buffer, b.byteOffset, b.byteLength), n = v.getUint16(0, true); let i = 2;
  for (let k = 0; k < n; k++) { const m = b[i], c = b[i + 1], L = []; i += 2; for (let q = 0; q < c; q++) { const nu = v.getUint16(i + 2, true), nv = v.getUint16(i + 4, true), o = { ax: b[i], fill: b[i + 1] / 255, nu, nv, lo: v.getUint16(i + 6, true) / 1000, hi: v.getUint16(i + 8, true) / 1000 }; i += 10; const l = nu * nv + 7 >> 3; if (l) o.bits = b.subarray(i, i + l); i += l; L.push(o); } const s = W.solids[k]; if (s) { s.stuff = m; s.looks = L; s.airy = m === 0 || c === 1 && L[0].fill < .45; } }
}
// from a point on or in the box along d: how far until it is left, and through which side
function leave(b, p, d) { // turned boxes are measured in their own directions
  let x = [p.x - b.c.x, p.y - b.c.y, p.z - b.c.z], D = [d.x, d.y, d.z]; if (b.qi) { const a = p.clone().sub(b.c).applyQuaternion(b.qi), e = d.clone().applyQuaternion(b.qi); x = [a.x, a.y, a.z]; D = [e.x, e.y, e.z]; } let t = 1e9, ax = 0; const h = [b.h.x, b.h.y, b.h.z];
  for (let i = 0; i < 3; i++) if (Math.abs(D[i]) > 1e-9) { const q = ((D[i] > 0 ? h[i] : -h[i]) - x[i]) / D[i]; if (q < t) { t = q; ax = i; } } const n = d.clone().set(0, 0, 0); n[AX[ax]] = Math.sign(D[ax]); if (b.q) n.applyQuaternion(b.q); return { t: Math.max(0, t), n };
}
const full = (o, b, p, d, t) => { if (!o.bits) return o.fill > .5; const [u, v] = o.ax === 0 ? ['y', 'z'] : o.ax === 1 ? ['x', 'z'] : ['x', 'y'], U = Math.floor((p[u] + d[u] * t - b.min[u]) / (b.max[u] - b.min[u]) * o.nu), W = Math.floor((p[v] + d[v] * t - b.min[v]) / (b.max[v] - b.min[v]) * o.nv); if (U < 0 || W < 0 || U >= o.nu || W >= o.nv) return false; const i = W * o.nu + U; return !!(o.bits[i >> 3] & 128 >> (i & 7)); };
// a round arrives at p on the skin of box b. null: it slips through a gap. Else what it costs to go on, where it goes in and where it comes out
export function meets(b, p, d) {
  if (b.stuff === undefined) return { cost: 1e9, a: 0 }; if (b.stuff === 0) return null; const e = leave(b, p, d), hard = HARD[b.stuff]; if (!b.looks.length) return { cost: Math.min(e.t, HOLLOW[b.stuff]) * hard, a: 0, z: e.t, n: e.n };
  if (b.looks.length === 1) {
    const o = b.looks[0], k = AX[o.ax], D = d[k], lo = b.min[k] + o.lo, hi = b.min[k] + o.hi; if (Math.abs(D) < 1e-3) return full(o, b, p, d, e.t / 2) ? { cost: e.t * hard, a: 0, z: e.t, n: e.n } : null;
    const c = t => Math.min(Math.max(t, 0), e.t), a = c(((D > 0 ? lo : hi) - p[k]) / D), z = c(((D > 0 ? hi : lo) - p[k]) / D); if (!full(o, b, p, d, a) && !full(o, b, p, d, (a + z) / 2) && !full(o, b, p, d, z)) return null;
    return { cost: Math.max(.02, Math.min((o.hi - o.lo) / Math.abs(D), e.t + .1)) * hard, a, z, n: e.n };
  }
  let o = b.looks[0]; for (const q of b.looks) if (Math.abs(d[AX[q.ax]]) > Math.abs(d[AX[o.ax]])) o = q; if (!full(o, b, p, d, e.t / 2) && !full(o, b, p, d, e.t * .2) && !full(o, b, p, d, e.t * .8)) return null; return { cost: Math.min(e.t, HOLLOW[b.stuff]) * hard, a: 0, z: e.t, n: e.n };
}
export const inside = (b, p) => { if (p.x < b.min.x || p.x > b.max.x || p.y < b.min.y || p.y > b.max.y || p.z < b.min.z || p.z > b.max.z) return false; if (!b.qi) return true; const q = p.clone().sub(b.c).applyQuaternion(b.qi); return Math.abs(q.x) < b.h.x && Math.abs(q.y) < b.h.y && Math.abs(q.z) < b.h.z; };
