// Building: the grid, the four pieces, every edit, what holds what up, and which slot you are pointing at. No drawing and no browser here: tools/buildtest.mjs runs it as it is.
import { Vector3, Quaternion, Matrix4 } from 'three';
export const S = 7.2, H = 5.4, TH = .11, W3 = S / 3, H3 = H / 3, CAP = 420; // a cell is S wide and H high; TH is half the thickness of a piece
export const MATS = [{ id: 'wood', name: 'Wood', max: 150, start: 90, time: 3.6 }, { id: 'brick', name: 'Brick', max: 300, start: 100, time: 8 }, { id: 'metal', name: 'Metal', max: 500, start: 110, time: 14 }];
export const TYPES = 'wfrc', TNAME = { w: 'Wall', f: 'Floor', r: 'Stairs', c: 'Pyramid' };
const V = (x = 0, y = 0, z = 0) => new Vector3(x, y, z), Y = V(0, 1, 0), cl = (x, a, b) => Math.min(Math.max(x, a), b), PI = Math.PI;
export const QUIET = { on: false }; // while you build, your own pieces do not make you run or climb along them
export const DIR = [[0, -1], [-1, 0], [0, 1], [1, 0]]; // d: which way a staircase goes up, as cells in x and z
export const quarter = yaw => ((Math.round(yaw / (PI / 2)) % 4) + 4) % 4;

// ── a piece in the world: { t, i, l, j, d, e, m }. Walls: d 0 stands on the x line i, d 1 on the z line j.
export const keyOf = p => p.t + (p.t === 'w' ? p.d : '') + p.i + ',' + p.l + ',' + p.j;
export function frame(p, oy) { // where its own space sits
  if (p.t === 'w') return p.d ? { p: V((p.i + .5) * S, p.l * H + oy, p.j * S), yaw: 0 } : { p: V(p.i * S, p.l * H + oy, (p.j + .5) * S), yaw: PI / 2 };
  return { p: V((p.i + .5) * S, p.l * H + oy, (p.j + .5) * S), yaw: p.t === 'r' ? p.d * PI / 2 : 0 };
}

// ── shapes. A panel is a convex outline drawn on a plane: o + u*x + v*y, thickness TH to both sides. Pictures and collision both come from it.
const panel = (o, u, v, pts, k) => ({ o: V(...o), u: V(...u), v: V(...v).normalize(), pts, k });
const rect = (a, b, c, d) => [[a, c], [b, c], [b, d], [a, d]];
const has = (e, n) => !!(e >> n & 1);
export function rects(free, nx, ny) { // the fewest boxes that cover the tiles that are left
  const used = new Set(), R = []; for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) {
    const ok = (a, b) => a < nx && b < ny && free(a, b) && !used.has(a + b * nx); if (!ok(x, y)) continue; let best = null;
    for (let w = 1; ok(x + w - 1, y); w++) { let h = 0; while (Array.from({ length: w }, (_, q) => ok(x + q, y + h)).every(Boolean)) h++; if (!best || w * h > best[0] * best[1]) best = [w, h]; }
    for (let b = 0; b < best[1]; b++) for (let a = 0; a < best[0]; a++) used.add(x + a + (y + b) * nx); R.push([x, y, x + best[0], y + best[1]]); } return R;
}
const near = (n, cx, cy) => Math.abs(n % 3 - cx) + Math.abs(Math.floor(n / 3) - cy);
const slant = e => { for (const cx of [0, 2]) for (const cy of [0, 2]) for (const k of [1, 2]) { let m = 0; for (let n = 0; n < 9; n++) if (near(n, cx, cy) <= k) m |= 1 << n; if (m === e) return { cx, cy, k }; } return null; };
export const doorAt = e => { for (const c of [0, 1, 2]) if (e === (1 << c | 1 << c + 3)) return c; return -1; };
function wall(e) {
  const X = c => (c - 1.5) * W3, D = slant(e), L = [], P = pts => L.push(panel([0, 0, 0], [1, 0, 0], [0, 1, 0], pts, 'w'));
  for (const [a, b, c, d] of rects((x, y) => !has(e, x + y * 3), 3, 3)) P(rect(X(a), X(c), b * H3, d * H3));
  if (D) for (let n = 0; n < 9; n++) if (near(n, D.cx, D.cy) === D.k) { const c = n % 3, r = Math.floor(n / 3), x0 = X(c), x1 = X(c + 1), y0 = r * H3, y1 = y0 + H3, fx = D.cx ? x0 : x1, gx = D.cx ? x1 : x0, fy = D.cy ? y0 : y1, gy = D.cy ? y1 : y0; let q = [[fx, fy], [gx, fy], [fx, gy]]; if (cross(q) < 0) q = [q[0], q[2], q[1]]; P(q); } // a corner cut away leaves a straight slanted edge
  return L;
}
const cross = q => (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0]);
const floor = e => rects((x, y) => !has(e, x + y * 2), 2, 2).map(([a, b, c, d]) => panel([0, 0, 0], [1, 0, 0], [0, 0, -1], rect((a - 1) * S / 2, (c - 1) * S / 2, (1 - d) * S / 2, (1 - b) * S / 2), 'f'));
// Stairs, seen going up along -z. A flight fills x0..x1, starts at z0 and height y0 and climbs over `run` metres in direction a (0 away, 1 left, 2 back, 3 right)
const Q4 = S / 4, HF = H / 2, SL = Math.hypot(S, H) / S;
function flight(cx, cz, w, run, y0, a) { const [dx, dz] = DIR[a], u = [-dz, 0, dx], rise = run * H / S; return Object.assign(panel([cx, y0 + rise / 2, cz], u, [dx * run, rise, dz * run], rect(-w / 2, w / 2, -run * SL / 2, run * SL / 2), 'r'), { a, w, run }); }
const landing = (cx, cz, w, d) => panel([cx, HF, cz], [1, 0, 0], [0, 0, -1], rect(-w / 2, w / 2, -d / 2, d / 2), 'f');
// e: 0 full, 1 narrow left, 2 narrow right, 3 turns left, 4 turns right, 5 goes back on the left, 6 goes back on the right
function stairs(e) {
  if (!e) return [flight(0, 0, S, S, 0, 0)]; if (e < 3) return [flight(e === 1 ? -Q4 : Q4, 0, S / 2, S, 0, 0)]; const s = e % 2 ? 1 : -1; // s 1: it starts on the right and turns left
  if (e < 5) return [flight(s * Q4, Q4, S / 2, S / 2, 0, 0), landing(s * Q4, -Q4, S / 2, S / 2), flight(-s * Q4, -Q4, S / 2, S / 2, HF, s > 0 ? 1 : 3)];
  return [flight(s * Q4, Q4, S / 2, S / 2, 0, 0), landing(0, -Q4, S, S / 2), flight(-s * Q4, Q4, S / 2, S / 2, HF, 2)];
}
// Pyramid: nine heights. Picked corners drop to the ground, the others stay up
export function heights(e) {
  if (!e) return [0, 0, 0, 0, HF, 0, 0, 0, 0]; const c = [0, 1, 2, 3].map(n => has(e, n) ? 0 : HF), n = c.filter(x => !x).length, m = n === 1 ? HF : HF / 2; return [c[0], (c[0] + c[1]) / 2, c[1], (c[0] + c[2]) / 2, m, (c[1] + c[3]) / 2, c[2], (c[2] + c[3]) / 2, c[3]];
}
function tri(a, b, c) { // three corners in space, u level, v up the slope
  a = V(...a); b = V(...b); c = V(...c); const n = b.clone().sub(a).cross(c.clone().sub(a)).normalize(); if (n.y < 0) { [b, c] = [c, b]; n.negate(); } let u = V().crossVectors(Y, n); if (u.lengthSq() < 1e-6) u.set(1, 0, 0); u.normalize(); const v = V().crossVectors(n, u), o = a.clone().add(b).add(c).divideScalar(3), q = [a, b, c].map(p => { const d = p.clone().sub(o); return [d.dot(u), d.dot(v)]; });
  return { o, u, v, pts: q, k: 'c' };
}
function cone(e) {
  const h = heights(e), g = S / 2, P = n => [(n % 3 - 1) * g, h[n], (Math.floor(n / 3) - 1) * g]; if (!e) return [[0, 2], [2, 8], [8, 6], [6, 0]].map(([a, b]) => tri(P(a), P(b), P(4)));
  if (e === 3 || e === 12 || e === 5 || e === 10) { const A = V(...P(0)), B = V(...P(2)), C = V(...P(6)), n = C.clone().sub(A).cross(B.clone().sub(A)).normalize(), u = V().crossVectors(Y, n).normalize(), v = V().crossVectors(n, u), o = V(...P(4)), q = [0, 2, 8, 6].map(k => { const d = V(...P(k)).sub(o); return [d.dot(u), d.dot(v)]; }); if (area(q) < 0) q.reverse(); return [{ o, u, v, pts: q, k: 'c' }]; }
  const L = []; for (const [a, m1, m2] of [[0, 1, 3], [2, 1, 5], [6, 7, 3], [8, 7, 5]]) for (const m of [m1, m2]) L.push(tri(P(a), P(m), P(4))); return L;
}
const area = q => q.reduce((s, p, i) => { const r = q[(i + 1) % q.length]; return s + p[0] * r[1] - r[0] * p[1]; }, 0);
const memo = new Map();
export function panels(t, e) { const k = t + e; let L = memo.get(k); if (!L) memo.set(k, L = { w: wall, f: floor, r: stairs, c: cone }[t](e)); return L; }

// ── edits
// tiles: walls 3 x 3 from below, floors and pyramids 2 x 2, stairs 3 x 3 seen from above in the cell itself (x, then z)
export const TILES = { w: 9, f: 4, r: 9, c: 4 }, FULL = { w: 511, f: 15, c: 15 };
// The corners of tile n in the space of frame(p)
export function tile(p, n) {
  if (p.t === 'w') { const x = (n % 3 - 1.5) * W3, y = Math.floor(n / 3) * H3; return [V(x, y, 0), V(x + W3, y, 0), V(x + W3, y + H3, 0), V(x, y + H3, 0)]; }
  if (p.t === 'r') { const g = W3, x = (n % 3 - 1.5) * g, z = (Math.floor(n / 3) - 1.5) * g, F = q => { const [dx, dz] = DIR[p.d]; q.y = H * (.5 + (q.x * dx + q.z * dz) / S) + TH * 1.6; return q.applyAxisAngle(Y, -p.d * PI / 2); }; return [V(x, 0, z), V(x, 0, z + g), V(x + g, 0, z + g), V(x + g, 0, z)].map(F); }
  const g = S / 2, x = (n % 2 - 1) * g, z = (Math.floor(n / 2) - 1) * g, y = (a, b) => p.t === 'f' ? TH * 1.4 : HF * (1 - Math.max(Math.abs(a), Math.abs(b)) / g) + TH * 1.6; return [[x, z], [x, z + g], [x + g, z + g], [x + g, z]].map(([a, b]) => V(a, y(a, b), b));
}
// Which tile does this ray (in the space of frame(p)) cross? Holes count too: the grid is always whole. Returns { t, n } or null
export function tileAt(p, o, d) {
  let T = null, N = -1; const quad = (n, q) => { for (const [a, b, c] of [[q[0], q[1], q[2]], [q[0], q[2], q[3]]]) { const t = rayTri(o, d, a, b, c); if (t !== null && (T === null || t < T)) { T = t; N = n; } } }; for (let n = 0; n < TILES[p.t]; n++) quad(n, tile(p, n)); return T === null ? null : { t: T, n: N };
}
const e1 = V(), e2 = V(), pv = V(), tv = V(), qv = V();
export function rayTri(o, d, a, b, c) { e1.subVectors(b, a); e2.subVectors(c, a); pv.crossVectors(d, e2); const det = e1.dot(pv); if (Math.abs(det) < 1e-9) return null; const k = 1 / det; tv.subVectors(o, a); const u = tv.dot(pv) * k; if (u < -1e-5 || u > 1.00001) return null; qv.crossVectors(tv, e1); const v = d.dot(qv) * k; if (v < -1e-5 || u + v > 1.00001) return null; const t = e2.dot(qv) * k; return t > 1e-4 ? t : null; }
// The path drawn over a staircase says how it goes: { d, e }, or null when that is no staircase
export function walk(path) {
  const P = path.map(n => [n % 3, Math.floor(n / 3)]); if (P.length < 2) return null; const way = (a, b) => { const x = b[0] - a[0], z = b[1] - a[1]; return Math.abs(x) >= Math.abs(z) ? (x > 0 ? 3 : 1) : z > 0 ? 2 : 0; }, legs = []; for (let i = 1; i < P.length; i++) { const w = way(P[i - 1], P[i]); if (legs.at(-1)?.w === w) legs.at(-1).n++; else legs.push({ w, n: 1 }); }
  const d = legs[0].w; if (legs.length === 1) { if (legs[0].n < 1) return null; const side = d % 2 ? P[0][1] : P[0][0]; if (side === 1) return { d, e: 0 }; const right = d === 0 ? side === 2 : d === 2 ? side === 0 : d === 3 ? side === 2 : side === 0; return { d, e: right ? 2 : 1 }; }
  const left = (legs[1].w - d + 4) % 4 === 1; if (legs.length === 2) return { d, e: left ? 3 : 4 }; if (legs.length === 3 && (legs[2].w - d + 4) % 4 === 2) return { d, e: left ? 5 : 6 }; return { d: way(P[0], P.at(-1)), e: 0 };
}
export const okEdit = (t, d, e) => Number.isInteger(e) && Number.isInteger(d) && e >= 0 && d >= 0 && (t === 'r' ? e < 7 && d < 4 : e < FULL[t] && d < (t === 'w' ? 2 : 1));

// ── collision. Rectangles become boxes; anything else gets the exact flat shape on top (tri: corners in the world) while everyone who only knows boxes sees a thin box
const m4 = new Matrix4();
export function solids(p, oy, W, open) {
  const F = frame(p, oy), Q = new Quaternion().setFromAxisAngle(Y, F.yaw), out = []; const add = (c, h, q, tri) => { const b = { pos: c.toArray(), size: [h.x * 2, h.y * 2, h.z * 2], noPortal: true, bp: p }; prepQ(W, b, c, h, q); if (tri) { b.tri = tri; b.hit = triHit(tri, b.nn = V(0, 0, 1).applyQuaternion(q)); } Object.defineProperty(b, 'noWall', { get: () => QUIET.on }); Object.defineProperty(b, 'noClimb', { get: () => QUIET.on }); out.push(b); return b; };
  for (const L of panels(p.t, p.e)) {
    const u = L.u.clone().applyQuaternion(Q), v = L.v.clone().applyQuaternion(Q), n = V().crossVectors(u, v), o = L.o.clone().applyQuaternion(Q).add(F.p), q = new Quaternion().setFromRotationMatrix(m4.makeBasis(u, v, n)), xs = L.pts.map(a => a[0]), ys = L.pts.map(a => a[1]), x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys), c = o.clone().addScaledVector(u, (x0 + x1) / 2).addScaledVector(v, (y0 + y1) / 2), box = L.pts.length === 4 && L.pts.every(a => (a[0] === x0 || a[0] === x1 || Math.min(a[0] - x0, x1 - a[0]) < 1e-4) && Math.min(a[1] - y0, y1 - a[1]) < 1e-4);
    const flat = box && Math.abs(n.y) > .999, up = box && Math.abs(n.y) < .001; if (flat || up) { const w = (x1 - x0) / 2, h = (y1 - y0) / 2, ax = V(Math.abs(u.x) * w + Math.abs(v.x) * h + Math.abs(n.x) * TH, Math.abs(u.y) * w + Math.abs(v.y) * h + Math.abs(n.y) * TH, Math.abs(u.z) * w + Math.abs(v.z) * h + Math.abs(n.z) * TH); add(c, ax, null); } // square to the axes: the cheap kind
    else if (box) add(c, V((x1 - x0) / 2, (y1 - y0) / 2, TH), q); else { const P = L.pts.map(a => o.clone().addScaledVector(u, a[0]).addScaledVector(v, a[1])); add(c, V((x1 - x0) / 2, (y1 - y0) / 2, TH), q, P); }
  }
  if (p.t === 'w' && doorAt(p.e) >= 0) { const g = leaf(p, open ? 1 : 0), q = Q.clone().multiply(new Quaternion().setFromAxisAngle(Y, g.a)), c = g.c.clone().applyAxisAngle(Y, g.a).add(g.o).applyQuaternion(Q).add(F.p); add(c, V(g.w / 2, g.h / 2, .06), q).leaf = true; }
  return out;
}
// the door in the space of its wall: hinge o, centre c from the hinge, how far it has swung
export function leaf(p, k) { const c = doorAt(p.e), w = W3 - .06, h = H3 * 2 - .04; return { o: V((c - 1.5) * W3 + .03, 0, 0), c: V(w / 2, h / 2 + .01, 0), a: k * 1.75, w, h }; }
function prepQ(W, b, c, h, q) { W.prep(b); if (!q) return; b.q = q.clone(); b.qi = q.clone().invert(); const e = V(); for (const [x, y, z] of [[h.x, 0, 0], [0, h.y, 0], [0, 0, h.z]]) { const a = V(x, y, z).applyQuaternion(q); e.x += Math.abs(a.x); e.y += Math.abs(a.y); e.z += Math.abs(a.z); } b.min = c.clone().sub(e); b.max = c.clone().add(e); }
const triHit = (P, n) => (o, d, max) => { let best = null; const s = d.dot(n) > 0 ? -TH : TH, a = P.map(p => p.clone().addScaledVector(n, s)); for (let i = 2; i < a.length; i++) { const t = rayTri(o, d, a[0], a[i - 1], a[i]); if (t !== null && t < max && (best === null || t < best)) best = t; } return best === null ? null : { t: best, n: n.clone().multiplyScalar(Math.sign(s)) }; };
// An upright capsule against a flat shape of thickness TH (called by physics.js)
const qa = V(), qb = V(), qc = V(), ab = V(), ac = V(), ap = V();
function onTri(p, a, b, c, out) { // closest point of a triangle
  ab.subVectors(b, a); ac.subVectors(c, a); ap.subVectors(p, a); const d1 = ab.dot(ap), d2 = ac.dot(ap); if (d1 <= 0 && d2 <= 0) return out.copy(a); ap.subVectors(p, b); const d3 = ab.dot(ap), d4 = ac.dot(ap); if (d3 >= 0 && d4 <= d3) return out.copy(b); const vc = d1 * d4 - d3 * d2; if (vc <= 0 && d1 >= 0 && d3 <= 0) return out.copy(a).addScaledVector(ab, d1 / (d1 - d3));
  ap.subVectors(p, c); const d5 = ab.dot(ap), d6 = ac.dot(ap); if (d6 >= 0 && d5 <= d6) return out.copy(c); const vb = d5 * d2 - d1 * d6; if (vb <= 0 && d2 >= 0 && d6 <= 0) return out.copy(a).addScaledVector(ac, d2 / (d2 - d6)); const va = d3 * d6 - d5 * d4; if (va <= 0 && d4 - d3 >= 0 && d5 - d6 >= 0) return out.copy(b).addScaledVector(qb.subVectors(c, b), (d4 - d3) / (d4 - d3 + d5 - d6)); const k = 1 / (va + vb + vc); return out.copy(a).addScaledVector(ab, vb * k).addScaledVector(ac, vc * k);
}
export function capsuleTri(feet, y0, y1, r, b) {
  const P = b.tri, R = r + TH; let best = 1e9, by = y0; const n = b.nn, at = y => { let m = 1e9; qa.set(feet.x, y, feet.z); for (let i = 2; i < P.length; i++) { onTri(qa, P[0], P[i - 1], P[i], qc); const d = qc.distanceTo(qa); if (d < m) { m = d; ap2.copy(qc); } } return m; };
  if (Math.abs(n.y) > 1e-4) { const y = P[0].y - ((feet.x - P[0].x) * n.x + (feet.z - P[0].z) * n.z) / n.y; if (y > y0 && y < y1 && at(y) < 1e-3) { const up = n.y > 0 ? n : n.clone().negate(), low = (y1 - y) < (y - y0) * .8; return low ? { n: up.clone().negate(), depth: (y1 - y) * up.y + R, y } : { n: up.clone(), depth: (y - y0) * up.y + R, y }; } } // it goes right through you: out by the shorter way, rather up
  let lo = y0, hi = y1; for (let i = 0; i < 14; i++) { const a = lo + (hi - lo) / 3, c = hi - (hi - lo) / 3; if (at(a) < at(c)) hi = c; else lo = a; } by = (lo + hi) / 2; best = at(by); if (best > R) return null; const N = qa.sub(ap2); if (best < 1e-6) N.copy(n); else N.divideScalar(best); return { n: N.clone(), depth: R - best, y: by };
}
const ap2 = V();

// ── what holds what up: pieces that share an edge of the grid hold on to each other
export function edges(p) {
  const { i, l, j, d, e } = p, x = (a, b, c) => 'x' + a + ',' + b + ',' + c, z = (a, b, c) => 'z' + a + ',' + b + ',' + c, y = (a, b, c) => 'y' + a + ',' + b + ',' + c, base = [x(i, l, j), x(i, l, j + 1), z(i, l, j), z(i + 1, l, j)];
  if (p.t === 'w') return d ? [x(i, l, j), x(i, l + 1, j), y(i, l, j), y(i + 1, l, j)] : [z(i, l, j), z(i, l + 1, j), y(i, l, j), y(i, l, j + 1)]; if (p.t !== 'r') return base;
  const top = e < 3 ? d : e === 3 ? (d + 1) % 4 : e === 4 ? (d + 3) % 4 : (d + 2) % 4, L = l + 1; return [...base, [x(i, L, j), z(i, L, j), x(i, L, j + 1), z(i + 1, L, j)][top]];
}
const probes = p => { const q = [], a = [-.5, -.25, 0, .25, .5]; if (p.t === 'w') for (const x of a) for (const y of [0, .33, .66, 1]) q.push(V(x * S * .98, y * H, 0)); else if (p.t === 'r') for (const x of [-.5, 0, .5]) for (const z of a) q.push(V(x * S * .98, H * (.5 - z), z * S * .98)); else for (const x of a) for (const z of a) q.push(V(x * S * .98, 0, z * S * .98)); return q; };
export function rooted(p, oy, W) { // does it touch the map itself?
  const F = frame(p, oy), L = probes(p).map(q => q.applyAxisAngle(Y, F.yaw).add(F.p)), r = .32, a = V(1e9, 1e9, 1e9), b = V(-1e9, -1e9, -1e9); for (const q of L) { a.min(q); b.max(q); }
  for (const s of W.solids) { if (s.off || s.bp || s.own || s.glass || s.tv || s.max.x < a.x - r || s.min.x > b.x + r || s.max.y < a.y - r || s.min.y > b.y + r || s.max.z < a.z - r || s.min.z > b.z + r) continue; for (const q of L) if (W.d2(q.x, q.y, q.z, s) < r * r) return true; } return false;
}
// all: Map of key -> piece (with .root). Returns the ones nothing holds any more, nearest to the break first
export function falling(all, from) {
  const by = new Map(), ok = new Set(), q = []; for (const p of all.values()) for (const e of p.ed) (by.get(e) || by.set(e, []).get(e)).push(p); for (const p of all.values()) if (p.root) { ok.add(p); q.push(p); } while (q.length) for (const e of q.pop().ed) for (const p of by.get(e)) if (!ok.has(p)) { ok.add(p); q.push(p); }
  const L = [...all.values()].filter(p => !ok.has(p)), c = from ? frame(from, 0).p : null; return c ? L.sort((a, b) => frame(a, 0).p.distanceTo(c) - frame(b, 0).p.distanceTo(c)) : L;
}
export const held = (all, p) => p.ed.some(e => { for (const q of all.values()) if (q.ed.includes(e)) return true; return false; });

// ── how high is the piece where somebody stands? null: not above it
export function surface(p, oy, x, z) {
  const F = frame(p, oy), q = V(x, 0, z).sub(F.p).applyAxisAngle(Y, -F.yaw), lx = q.x, lz = q.z; if (p.t === 'w' || Math.abs(lx) > S / 2 + .01 || Math.abs(lz) > S / 2 + .01) return null; let y = null;
  for (const L of panels(p.t, p.e)) { const n = V().crossVectors(L.u, L.v); if (Math.abs(n.y) < .1) continue; const h = L.o.y - ((lx - L.o.x) * n.x + (lz - L.o.z) * n.z) / n.y, d = V(lx, h, lz).sub(L.o), a = d.dot(L.u), b = d.dot(L.v); let s = 0, ok = true; L.pts.forEach((A, k) => { const B = L.pts[(k + 1) % L.pts.length], c = (B[0] - A[0]) * (b - A[1]) - (B[1] - A[1]) * (a - A[0]); if (Math.abs(c) < 1e-3) return; if (!s) s = Math.sign(c); else if (Math.sign(c) !== s) ok = false; }); if (ok && (y === null || h > y)) y = h; }
  return y === null ? null : F.p.y + y + TH / .8 * (p.t === 'f' ? .8 : 1);
}

// ── which slot do you mean? P: { pos (feet), yaw, pitch, eye, onGround }, all: the pieces, rot: quarter turns by hand
const LIFT = 1.45; // a new piece may raise you by this much; anything more goes into the next cell
export function aim(t, P, oy, all, rot = 0) {
  const { pos, yaw, pitch } = P, q = quarter(yaw), [dx, dz] = DIR[q], fx = -Math.sin(yaw), fz = -Math.cos(yaw), y = pos.y - oy, i0 = Math.floor(pos.x / S), j0 = Math.floor(pos.z / S), tp = Math.tan(cl(pitch, -1.5, 1.5)), get = (t, d, i, l, j) => all.get(t + (t === 'w' ? d : '') + i + ',' + l + ',' + j);
  let L = Math.floor((y + .30 * H) / H); const on = get('r', 0, i0, Math.floor((y + .02) / H), j0) || get('r', 0, i0, Math.floor((y - .3) / H), j0), climbs = on && on.d === q && on.e < 3 && y < (on.l + 1) * H + .7; // on a staircase that goes where you look
  const rel = cl(y - L * H + P.eye, .8, H * .74);
  if (t === 'w') { // the first grid line your view crosses
    const tx = Math.abs(fx) < 1e-6 ? 1e9 : ((fx > 0 ? i0 + 1 : i0) * S - pos.x) / fx, tz = Math.abs(fz) < 1e-6 ? 1e9 : ((fz > 0 ? j0 + 1 : j0) * S - pos.z) / fz, D = Math.min(tx, tz), l = climbs && pitch < .5 ? on.l : L + cl(Math.floor((rel + tp * D) / H), -1, 1), w = (n, l) => q % 2 ? { t, d: 0, i: i0 + dx * n + (dx > 0 ? 1 : 0), l, j: j0 } : { t, d: 1, i: i0, l, j: j0 + dz * n + (dz > 0 ? 1 : 0) }, st = (n, l) => { const r = get('r', 0, i0 + dx * n, l, j0 + dz * n); return r && r.d === q && r.e < 3; };
    if (pitch < .5 && !on && st(1, l)) return w(1, l); /* stairs right in front: the wall goes behind them */ if (climbs && pitch < .5) { const a = w(0, on.l); return get('w', a.d, a.i, a.l, a.j) && st(1, on.l + 1) ? w(1, on.l + 1) : a; } const at = (x, z, L1) => tx < tz ? { t, d: 0, i: (fx > 0 ? i0 + 1 : i0) + x, l: L1, j: j0 } : { t, d: 1, i: i0, l: L1, j: (fz > 0 ? j0 + 1 : j0) + z }, a = at(0, 0, l);
    if (D < .42 && !get('w', a.d, a.i, a.l, a.j)) return at(Math.sign(fx), Math.sign(fz), climbs && pitch < .5 ? l : L + cl(Math.floor((rel + tp * (D + S)) / H), -1, 1)); /* you are standing on that line: it would come up inside you, so the next one */ return a;
  }
  if (t === 'r') {
    const d = (q + rot) % 4, far = pos.clone(), up = rel + tp * .7 * S > H ? 1 : 0; if (climbs && !up) return get('r', 0, i0 + dx, on.l + 1, j0 + dz) ? { t, d, i: i0 + dx * 2, l: on.l + 2, j: j0 + dz * 2 } : { t, d, i: i0 + dx, l: on.l + 1, j: j0 + dz };
    const l = L + up, here = { t, d, i: i0, l, j: j0 }, s = surface({ ...here, e: 0 }, oy, pos.x, pos.z); if (!get('r', 0, i0, l, j0) && (up || pitch < -1.0 && !P.onGround || s - pos.y < LIFT)) return here; const a = q % 2 ? [0, i0 + (dx > 0 ? 1 : 0), l, j0] : [1, i0, l, j0 + (dz > 0 ? 1 : 0)]; if (!get('r', 0, i0, l, j0) && get('w', ...a) && s - pos.y < 3.4) return here; /* a wall in front: the stairs go on this side of it */ return { t, d, i: i0 + dx, l, j: j0 + dz };
  }
  // floors and pyramids: where your view meets that level, never further than the next cell
  let l = L, D = .72 * S; if (climbs) l = on.l + 1; const e = pos.y + P.eye - oy; if (pitch > 0 && e + tp * D > (L + 1) * H) { l = L + 1; D = Math.max(((L + 1) * H - e) / tp, 0); } else if (pitch < 0) D = Math.min(D, Math.max(e - l * H, 0) / -tp); if (climbs && pitch < .5) return { t, d: 0, i: i0 + dx, l, j: j0 + dz };
  let i = Math.floor((pos.x + fx * D) / S), j = Math.floor((pos.z + fz * D) / S); if (!P.onGround && l === L && !get(t, 0, i0, l, j0) && pitch < .35) { i = i0; j = j0; } // in the air: catch yourself first
  else if (get(t, 0, i, l, j) && i === i0 && j === j0 && pitch > -1.0 && l === L) { i += dx; j += dz; } return { t, d: 0, i, l, j };
}
