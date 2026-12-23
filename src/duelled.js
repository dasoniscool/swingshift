// The one who loses the duel of the katanas. They fight well. Then they are cut without noticing, turn round, lift the sword once more, and fall into pieces the moment the other sword clicks into its sheath.
// What they do is written down in kata.js; this body keeps the time, iai.js makes the picture. The pieces are cut while nobody is looking, one cut a frame.
import * as T from 'three'; import { ALL, KIN } from './melt.js'; import { Cleft } from './cleft.js'; import { cut, drop, MORE_KINDS } from './gore.js'; import { figure, IT } from './kata.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, UP = V(0, 1, 0), DOWN = V(0, -1, 0), v1 = V(), v2 = V(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), m1 = new T.Matrix4(), sm = u => { u = cl(u, 0, 1); return u * u * (3 - 2 * u); }, f2 = n => Math.round(n * 100) / 100, P0 = V(), P1 = V(), S0 = V(), S1 = V(), Q0 = new T.Quaternion(), Q1 = new T.Quaternion(), rnd = i => { const x = Math.sin(i * 127.1 + 3.7) * 43758.5453; return x - Math.floor(x); };
// every cut goes right through them: at which part, where on it, which way it faces (as they stand: x right, y up, z behind)
export const PLANES = [['DChest', [0, .20, 0], [.60, .79, .06]], ['DPelvis', [0, .06, 0], [-.30, .95, .05]], ['DHead', [0, .015, 0], [-.42, .90, .10]], ['TL', [0, -.20, 0], [.18, .96, -.20]], ['DChest', [-.03, .08, 0], [.95, -.28, .12]], ['FR', [0, -.13, 0], [.55, .80, .20]], ['SR', [0, -.17, 0], [-.22, .95, .22]], ['DHead', [.01, .15, 0], [.62, .77, .10]]];
const AHEAD = 3.4, FAR = -2.95, NEAR = 3.75, FROZEN = 7.965, GRAV = 7.6;
// where: a level lane that is long enough for all of it
export function planIai(A, K, size, W) {
  const base = V(A.x - K.x, 0, A.z - K.z); if (base.lengthSq() < .04) base.set(0, 0, 1); base.normalize(); const spots = [K, A], LEN = (NEAR - FAR) * size; for (const r of [4, 8]) for (let i = 0; i < 6; i++) spots.push(V(K.x + Math.cos(i * 1.047 + r) * r, K.y, K.z + Math.sin(i * 1.047 + r) * r)); let n = 0;
  for (const s of spots) {
    if (n++ > 1) { const d = V(s.x - K.x, 0, s.z - K.z), l = d.length(); if (W.ray(V(K.x, K.y + .8 * size, K.z), d.divideScalar(l), l + .5 * size)) continue; } const g = W.ray(V(s.x, Math.max(s.y, A.y) + .8 * size, s.z), DOWN, 40); if (!g || g.n.y < .92 || g.box.glass) continue; const k = V(s.x, g.p.y, s.z); if (W.ray(V(k.x, k.y + .5 * size, k.z), UP, 1.9 * size)) continue;
    for (const r of [0, .35, -.35, .8, -.8, 1.3, -1.3, 1.9, -1.9, 2.5, -2.5, 3.14]) for (const back of [0, .5]) {
      const d = base.clone().applyAxisAngle(UP, r), x = V().crossVectors(UP, d), o = k.clone().addScaledVector(d, -LEN * back); let ok = true; for (const [h, e] of [[.3, 0], [1.0, 0], [1.6, 0], [.9, .45], [.9, -.45]]) { const p = o.clone().addScaledVector(x, e * size).setY(k.y + h * size); if (W.ray(p, d, LEN + .4 * size) || back && W.ray(p.clone().addScaledVector(d, LEN), d.clone().negate(), LEN)) { ok = false; break; } } if (!ok) continue;
      for (let u = 0; ok && u <= LEN; u += .55 * size) { const q = W.ray(o.clone().addScaledVector(d, u).setY(k.y + .5 * size), DOWN, 1.2 * size); if (!q || Math.abs(q.p.y - k.y) > .12 || q.box.glass) ok = false; } if (!ok) continue;
      const a = o.clone().addScaledVector(d, NEAR * size), w = a.clone().addScaledVector(d, -AHEAD * size); return [...a.toArray(), ...w.toArray(), ...a.clone().addScaledVector(d, 1.35 * size).toArray()].map(f2);
    }
  } return null;
}
// triangles with everything they carry, on either side of a plane
const clip = (g, n, c) => { const A = ['position', 'normal', 'color'].map(k => g.attributes[k].array), I = g.index?.array, N = I ? I.length : A[0].length / 3, out = [[], []], at = i => { const j = (I ? I[i] : i) * 3; return [A[0][j], A[0][j + 1], A[0][j + 2], A[1][j], A[1][j + 1], A[1][j + 2], A[2][j], A[2][j + 1], A[2][j + 2]]; }, D = p => n.x * p[0] + n.y * p[1] + n.z * p[2] - c;
  for (let i = 0; i < N; i += 3) { const P = [at(i), at(i + 1), at(i + 2)], d = P.map(D); for (const s of [0, 1]) { const L = []; for (let j = 0; j < 3; j++) { const a = P[j], b = P[(j + 1) % 3], x = s ? -d[j] : d[j], y = s ? -d[(j + 1) % 3] : d[(j + 1) % 3]; if (x >= 0) L.push(a); if (x >= 0 !== y >= 0) { const u = x / (x - y); L.push(a.map((v, q) => v + (b[q] - v) * u)); } } for (let j = 2; j < L.length; j++) out[s].push(L[0], L[j - 1], L[j]); } } return out; };
const geoOf = L => { const g = new T.BufferGeometry(), n = L.length, a = [0, 3, 6].map(() => new Float32Array(n * 3)); L.forEach((p, i) => { for (let k = 0; k < 9; k++) a[k / 3 | 0][i * 3 + k % 3] = p[k]; }); ['position', 'normal', 'color'].forEach((k, i) => g.setAttribute(k, new T.BufferAttribute(a[i], 3))); return g; };
export class Duelled extends Cleft {
  dress2() { this.bits = []; }
  init() { const s = this.size; this.ok = 1; this.half = []; this.yaw = Math.atan2(this.f.x, this.f.z); this.base = new T.Matrix4().compose(this.a, new T.Quaternion().setFromAxisAngle(UP, this.yaw), v1.setScalar(s)); this.job = this.shatter(); this.pieces2 = []; }
  // ── the pieces
  *shatter() {
    const M = Object.fromEntries([...ALL, 'DEyes'].map(k => [k, new T.Matrix4()])), F = figure(M, 'l', FROZEN, this.base), s = this.size; this.cold = F; const PL = this.planes = PLANES.map(([k, p, n]) => { const N = V(...n).normalize().transformDirection(F.root), P = V(...p).applyMatrix4(M[k]), g = V(0, -1, 0); g.addScaledVector(N, -g.dot(N)).normalize(); if (N.y < 0) N.negate(); return { n: N, c: N.dot(P), p: P, g, k }; }), side = x => PL.map(q => q.n.dot(x) >= q.c ? 1 : 0).join(''), all = [];
    for (const k of ALL) {
      const x = this.skin.find(q => q.userData.k === k); if (!x) continue; let L = [{ k, geos: [x.geometry], caps: [], sig: '' }]; const t = V().setFromMatrixPosition(M[k]), T1 = m1.copy(M[k]).transpose().clone();
      for (const q of PL) { const n = q.n.clone().transformDirection(T1), c = (q.c - q.n.dot(t)) / s, next = []; for (const f of L) { let r = null; try { r = cut(f.geos, n, c); } catch {} if (!r) { const g = f.geos[0], i = (g.index ? g.index.array[0] : 0) * 3, a = g.attributes.position.array; next.push({ ...f, sig: f.sig + (n.x * a[i] + n.y * a[i + 1] + n.z * a[i + 2] >= c ? 1 : 0) }); continue; } const A = [], B = []; for (const C of f.caps) { const [u, v] = clip(C, n, c); if (u.length) A.push(geoOf(u)); if (v.length) B.push(geoOf(v)); } next.push({ k, geos: r.a, caps: [...A, r.capA], sig: f.sig + 1, own: 1 }, { k, geos: r.b, caps: [...B, r.capB], sig: f.sig + 0, own: 1 }); yield 1; } L = next; }
      all.push(...L); yield 0;
    }
    // what still hangs together: neighbours that share the joint between them
    const up = all.map((_, i) => i), find = i => up[i] === i ? i : up[i] = find(up[i]); for (const [k, p] of KIN) { const g = side(V().setFromMatrixPosition(M[k])), a = all.findIndex(f => f.k === k && f.sig === g), b = all.findIndex(f => f.k === p && f.sig === g); if (a >= 0 && b >= 0) up[find(a)] = find(b); } const groups = new Map(); all.forEach((f, i) => { const r = find(i); if (!groups.has(r)) groups.set(r, []); groups.get(r).push(f); }); const eye = side(V(0, .13, -.14).applyMatrix4(M.DHead)), mid = V().setFromMatrixPosition(M.DChest); let id = 0;
    for (const G of groups.values()) { // one mesh for the skin and one for the meat
      const S = [], C = [], box = new T.Box3(), add = (L, g, m) => { const P = g.attributes.position, N = g.attributes.normal, K = g.attributes.color, I = g.index, n = I ? I.count : P.count; for (let i = 0; i < n; i++) { const j = I ? I.getX(i) : i; v1.fromBufferAttribute(P, j).applyMatrix4(m); v2.fromBufferAttribute(N, j).transformDirection(m); L.push([v1.x, v1.y, v1.z, v2.x, v2.y, v2.z, K.getX(j), K.getY(j), K.getZ(j)]); if (i % 3 === 0) box.expandByPoint(v1); } };
      for (const f of G) { for (const g of f.geos) add(S, g, M[f.k]); for (const g of f.caps) add(C, g, M[f.k]); if (f.own) { for (const g of f.geos) drop(g); for (const g of f.caps) drop(g); } } if (S.length < 60) continue;
      const c = box.getCenter(V()), big = box.getSize(V()).length() / s; for (const L of [S, C]) for (const p of L) { p[0] -= c.x; p[1] -= c.y; p[2] -= c.z; } const ex = []; for (let i = 0; i < 26; i++) { const y = 1 - (i + .5) / 13, r = Math.sqrt(1 - y * y), a = i * 2.39996, d = [Math.cos(a) * r, y, Math.sin(a) * r]; let b = null, m = -1e9; for (let j = 0; j < S.length; j += 2) { const p = S[j], x = p[0] * d[0] + p[1] * d[1] + p[2] * d[2]; if (x > m) { m = x; b = p; } } ex.push(V(b[0], b[1], b[2])); }
      const head = G.some(f => f.k === 'DHead'), o = { c, big, ex, sig: G[0].sig, k: G.map(f => f.k), g: new T.Group(), id: id++ }; o.g.matrixAutoUpdate = false; o.g.visible = false; const skin = new T.Mesh(geoOf(S), this.meat()), caps = C.length ? new T.Mesh(geoOf(C), this.flesh(head ? 'head' : G.some(f => /^D/.test(f.k)) ? 'body' : 'limb') || skin.material) : null; for (const m of [skin, caps]) if (m) { m.frustumCulled = false; o.g.add(m); } if (head && o.sig === eye) { const e = this.skin.find(q => q.userData.k === 'DEyes'); if (e) { const m = new T.Mesh(e.geometry, e.material); m.frustumCulled = false; m.matrixAutoUpdate = false; m.matrix.copy(M.DHead).premultiply(m1.makeTranslation(-c.x, -c.y, -c.z)); o.g.add(m); } }
      // how it leaves: outwards, up, and it lies down on its flattest side
      const w = v1.copy(c).sub(mid).setY(0).divideScalar(s), a = rnd(id) * 6.283; o.v = V(w.x * 4.2 + Math.cos(a) * 1.0, 2.0 + 2.5 * rnd(id + 40) + cl((c.y - mid.y) / s, -.8, .8) * 1.6, w.z * 4.2 + Math.sin(a) * 1.0).addScaledVector(this.f, .8).multiplyScalar(s); o.ax = V(rnd(id + 9) - .5, rnd(id + 19) - .5, rnd(id + 29) - .5).normalize(); o.w = (5 + 8 * rnd(id + 5)) / (.7 + big);
      let flat = null, fm = 1e9; for (let i = 0; i < 26; i++) { const d = v2.copy(o.ex[i]).normalize(); let lo = 1e9, hi = -1e9; for (const e of ex) { const x = e.dot(d); lo = Math.min(lo, x); hi = Math.max(hi, x); } if (hi - lo < fm) { fm = hi - lo; flat = d.clone(); } } for (const q of PL) { let lo = 1e9, hi = -1e9; for (const e of ex) { const x = e.dot(q.n); lo = Math.min(lo, x); hi = Math.max(hi, x); } if (hi - lo < fm) { fm = hi - lo; flat = q.n.clone(); } }
      const h = c.y - this.a.y - fm / 2, vy = o.v.y, g = GRAV * s; o.d = (vy + Math.sqrt(Math.max(vy * vy + 2 * g * h, 0))) / g; q1.setFromAxisAngle(o.ax, o.w * o.d); const n1 = flat.applyQuaternion(q1); o.lie = new T.Quaternion().setFromUnitVectors(n1, V(0, Math.sign(n1.y) || 1, 0)); this.g.add(o.g); this.pieces2.push(o); yield 1;
    }
    this.cutUp = true;
  }
  meat() { if (this.mt) return this.mt; const m = this.skin.find(q => q.userData.k === 'DChest').material; return this.mt = m; }
  ready() { if (!this.job) return; const t0 = performance.now(); for (;;) { const r = this.job.next(); if (r.done) { this.job = null; return; } if (r.value || performance.now() - t0 > 2) return; } }
  slip(o, t, out = V()) { // along the cuts, before anything flies
    out.set(0, 0, 0); this.planes.forEach((q, i) => { const x = sm((t - IT.slide - .018 * i) / .20), y = .0035 * sm((t - IT.line - .035 * i) / .03); const up = o.sig[i] === '1'; out.addScaledVector(q.g, (up ? .046 : -.006) * x * this.size); out.addScaledVector(q.n, (up ? y : -y) * this.size); }); return out;
  }
  fall(t) {
    const s = this.size, x = Math.max(0, t - IT.burst), low = (o, q) => { let m = 1e9; for (const e of o.ex) m = Math.min(m, v2.copy(e).applyQuaternion(q).y); return -m; };
    for (const o of this.pieces2) { const p = this.slip(o, Math.min(t, IT.burst), P0).add(o.c), u = Math.min(x, o.d), z = Math.max(0, x - o.d); if (x > 0) { p.addScaledVector(o.v, u); p.y -= GRAV * s * u * u / 2; p.x += o.v.x * .10 * (1 - Math.exp(-z * 7)); p.z += o.v.z * .10 * (1 - Math.exp(-z * 7)); q1.setFromAxisAngle(o.ax, o.w * (u + .03 * (1 - Math.exp(-z * 8)))); q2.identity().slerp(o.lie, sm(z / .24)).multiply(q1); const f = this.a.y + low(o, q2) + .004; if (p.y < f || z > 0) p.y = f + .05 * s * Math.sin(cl(z / .2, 0, 1) * Math.PI) * cl(o.v.y / (3 * s), 0, 1); } else q2.identity(); o.at = p.clone(); o.g.matrix.compose(p, q2, v1.setScalar(1)); o.g.matrixWorldNeedsUpdate = true; }
  }
  dispose() { for (const o of this.pieces2 || []) { this.g.remove(o.g); o.g.children.slice(0, 2).forEach(m => { if (m.matrixAutoUpdate) m.geometry.dispose(); }); } this.pieces2 = []; this.job = null; super.dispose(); }
  // ── all of it
  iai(t) {
    if (!this.ok) this.init(); if (t > .25) this.ready(); const M = this.M, open = t >= IT.line; if (open && this.job) { while (!this.job.next().done); this.job = null; }
    this.F = figure(M, 'l', Math.min(t, FROZEN), this.base, { sh: t > IT.click - .03 && !open ? .006 : 0 }); if (t < .10) { const u = sm(t / .10); for (const n of ALL) { this.m0[n].decompose(P0, Q0, S0); M[n].decompose(P1, Q1, S1); M[n].compose(P0.lerp(P1, u), Q0.slerp(Q1, u), S1); } }
    const cutUp = open && this.pieces2.length > 3; for (const x of this.skin) x.visible = !cutUp; for (const o of this.pieces2) o.g.visible = cutUp; if (cutUp) this.fall(t); if (this.each) { const U = this.each; U.DChest.uB.value = t < IT.line ? .12 : .12 + .40 * sm((t - IT.slide) / .4); }
    M.DEyes.copy(M.DHead); this.head.setFromMatrixPosition(M.DHead); this.C.setFromMatrixPosition(M.DPelvis); this.home.copy(this.C); this.main.c.copy(this.C);
  }
}
MORE_KINDS.iai = Duelled;
