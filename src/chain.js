// The chain between the two swords, and the one that is thrown on it: then it is as long as it has to be. Loose loops behind it on the way out, straight as a rod while somebody is dragged along, a whip on the way home. Used by the weapon (twin.js) and by its slow ending (torn.js).
import * as T from 'three'; import { many } from './doze.js'; import { sm } from './hamswing.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, UP = V(0, 1, 0), Z = V(0, 0, 1), m1 = new T.Matrix4(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), v1 = V(), v2 = V(), v3 = V(), ex = V(), ey = V(), ez = V();
export const half = (models, n) => { const o = (models[n] || models.Twin.getObjectByName(n)).clone(); o.position.set(0, 0, 0); o.quaternion.identity(); o.scale.setScalar(1); return o; }; // one of the two swords, on its own
export const EYE = -.026, TIE = 16; // where the ring under the pommel hangs, how many links are between the two swords
// the pair as it is shown on cards and in the menus: crossed, the chain hanging from one to the other
export function crossed(models) {
  const W = models.Twin, a = W.getObjectByName('TwinA'), b = W.getObjectByName('TwinB'), q = .56; if (W.getObjectByName('TwinTie')) return; b.rotation.set(0, Math.PI, 0); b.quaternion.premultiply(new T.Quaternion().setFromAxisAngle(V(1, 0, 0), q)); a.quaternion.setFromAxisAngle(V(1, 0, 0), -q); for (const [o, s, x] of [[a, 1, .016], [b, -1, -.016]]) o.position.set(x, -.56 * Math.cos(q), s * .56 * Math.sin(q));
  let g, m; models.TwinLink.traverse(o => { if (o.isMesh) { g = o.geometry; m = many(o.material); } }); const N0 = 15, M = new T.InstancedMesh(g, m, N0), P = o => V(0, EYE, 0).applyQuaternion(o.quaternion).add(o.position), A = P(a), B = P(b), at = f => A.clone().lerp(B, f).add(V(0, -.24 * Math.sin(f * 3.1416) ** .8, 0)); M.name = 'TwinTie'; for (let i = 0; i < N0; i++) { const f = (i + .5) / N0, d = at(f + .02).sub(at(f - .02)).normalize(); M.setMatrixAt(i, m1.compose(at(f), q1.setFromUnitVectors(Z, d).multiply(q2.setFromAxisAngle(Z, (i % 2) * 1.5708)), v1.setScalar(.95))); } M.computeBoundingBox(); M.computeBoundingSphere(); W.add(M);
}
// The chain from one pommel to the other: a real one, it swings and whips with the hands. Works in whatever space its ends are given in
export class Slack {
  constructor(scene, models, scale = .72) { let g, mat; models.TwinLink.traverse(o => { if (o.isMesh) { g = o.geometry; mat = many(o.material); } }); this.k = scale; this.m = new T.InstancedMesh(g, mat, 64); this.m.instanceMatrix.setUsage(T.DynamicDrawUsage); this.m.frustumCulled = false; this.m.visible = false; this.m.count = 0; scene.add(this.m); this.p = Array.from({ length: TIE + 1 }, () => V()); this.o = this.p.map(() => V()); this.lag = 0; this.new = true; }
  hide() { this.m.visible = false; this.new = true; }
  // a, b: the two ends; size: of whoever holds them; floor: no lower than this, zmax: no closer to the eye than this
  draw(dt, a, b, size = 1, floor = -1e9, zmax = 1e9) {
    const { p, o } = this, n = TIE, D = a.distanceTo(b), seg = Math.max(PITCH * this.k * size, D * 1.02 / n), len = seg * n; if (this.new || p[0].distanceTo(a) > 2.5 * size) { this.new = false; this.lag = 0; const s = Math.sqrt(Math.max(0, 3 * D * (len - D) / 8)) + Math.max(0, len / 2 - D) * .6; for (let i = 0; i <= n; i++) { const f = i / n; p[i].copy(a).lerp(b, f); p[i].y -= s * 4 * f * (1 - f); o[i].copy(p[i]); } }
    const a0 = v1.copy(p[0]).clone(), b0 = p[n].clone(), H = 1 / 180; this.lag = Math.min(this.lag + dt, .06); const S = Math.floor(this.lag / H); this.lag -= S * H;
    for (let s = 1; s <= S; s++) { const f = s / S; for (let i = 1; i < n; i++) { v2.copy(p[i]).sub(o[i]).multiplyScalar(.965); const l = v2.length(), mx = .07 * size; if (l > mx) v2.multiplyScalar(mx / l); o[i].copy(p[i]); p[i].add(v2); p[i].y -= 19 * size * H * H; } p[0].copy(a0).lerp(a, f); p[n].copy(b0).lerp(b, f); for (let k = 0; k < 14; k++) for (let j = 0; j < n; j++) { const i = k % 2 ? n - 1 - j : j, A = p[i], B = p[i + 1]; v2.copy(B).sub(A); const l = v2.length() || 1e-6, wa = i ? 1 : 0, wb = i + 1 < n ? 1 : 0, w = wa + wb; if (l <= seg && k < 12 && l > seg * .7 || !w) continue; v2.multiplyScalar((l - seg) / l / w); if (wa) A.add(v2); if (wb) B.sub(v2); } for (let i = 1; i < n; i++) { const top = Math.max(p[0].y, p[n].y) + .05 * size; if (p[i].y > top) p[i].y = top; if (p[i].y < floor) p[i].y = floor; if (p[i].z > zmax) p[i].z = zmax; } }
    p[0].copy(a); p[n].copy(b); const st = PITCH * this.k * size, M = this.m; let c = 0, at = st * .4, run = 0; for (let i = 1; i <= n; i++) { const l = p[i].distanceTo(p[i - 1]); if (l < 1e-6) continue; v2.copy(p[i]).sub(p[i - 1]).divideScalar(l); while (at <= run + l && c < 64) { v3.copy(p[i - 1]).addScaledVector(v2, at - run); q1.setFromUnitVectors(Z, v2).multiply(q2.setFromAxisAngle(Z, (c % 2) * 1.5708)); if (v3.z < zmax + .12) M.setMatrixAt(c++, m1.compose(v3, q1, ey.setScalar(this.k * size))); at += st; } run += l; } M.count = c; M.visible = c > 0; M.instanceMatrix.needsUpdate = true;
  }
}
export const PITCH = .0758, LINKS = 460, N = 72; // metres from one link to the next at size 1
// f: from the hand (0) to the blade (1). The shape is a line plus loops that die out towards both ends
export function curve(a, b, o, P) {
  const L = a.distanceTo(b), d = v1.copy(b).sub(a).divideScalar(L || 1).clone(), x = V().crossVectors(d, UP); if (x.lengthSq() < 1e-5) x.set(1, 0, 0); x.normalize(); const y = V().crossVectors(x, d), k = o.loops ?? L / 3.2, w = o.wide || 0, t = o.spin || 0;
  for (let i = 0; i < N; i++) { const f = i / (N - 1), e = Math.min(1, f * 7) * Math.min(1, (1 - f) * (o.tail ?? 9)), g = w * e * (.55 + .45 * Math.sin(f * 9 + t * .7)), h = f * k * 6.283 - t, sag = (o.sag || 0) * 4 * f * (1 - f), j = (o.shake || 0) * Math.sin(f * 3.1416) * Math.sin(f * L * 5 + t * 3); (P[i] ||= V()).copy(a).lerp(b, f).addScaledVector(x, Math.cos(h) * g).addScaledVector(y, Math.sin(h) * g * .8 + j); P[i].y -= sag; }
  return P;
}
export class Chain {
  constructor(scene, models) {
    this.scene = scene; this.P = []; const add = m => { m.visible = false; m.frustumCulled = false; scene.add(m); return m; }; let g, mat; models.TwinLink.traverse(o => { if (o.isMesh) { g = o.geometry; mat = many(o.material); } });
    this.links = add(new T.InstancedMesh(g, mat, LINKS)); this.links.instanceMatrix.setUsage(T.DynamicDrawUsage); this.links.count = 0; this.blade = add(half(models, 'TwinA')); this.blade.matrixAutoUpdate = false; this.blade.traverse(o => { o.frustumCulled = false; });
  }
  hide() { this.links.visible = this.blade.visible = false; }
  layer(n) { this.links.layers.set(n); this.blade.traverse(o => o.layers.set(n)); }
  warm(show) { show(this.links); this.blade.traverse(show); }
  // from a hand to b, which is where the handle of the sword ends. dir: where its point looks, edge: where its edge looks. o: how the chain hangs. size: of whoever threw it
  draw(a, b, dir, edge, size, o = {}) {
    const P = curve(a, b, o, this.P), step = PITCH * size * 1.12; let need = 0; for (let i = 1; i < N; i++) need += P[i].distanceTo(P[i - 1]); const st = Math.max(step, need / (LINKS - 2)), M = this.links; let n = 0, at = st * .5, run = 0;
    for (let i = 1; i < N && n < LINKS; i++) { const l = P[i].distanceTo(P[i - 1]); if (l < 1e-6) continue; v2.copy(P[i]).sub(P[i - 1]).divideScalar(l); while (at <= run + l && n < LINKS) { v3.copy(P[i - 1]).addScaledVector(v2, at - run); q1.setFromUnitVectors(Z, v2); q2.setFromAxisAngle(Z, (n % 2) * 1.5708 + n * .07 + (o.spin || 0) * .15); m1.compose(v3, q1.multiply(q2), ey.setScalar(size * 1.12)); M.setMatrixAt(n++, m1); at += st; } run += l; }
    M.count = n; M.visible = n > 0; M.instanceMatrix.needsUpdate = true; this.long = need;
    if (dir) { ez.copy(dir).negate().normalize(); ey.copy(edge).negate(); ey.addScaledVector(ez, -ey.dot(ez)); if (ey.lengthSq() < 1e-6) ey.copy(UP).addScaledVector(ez, -ez.y); ey.normalize(); ex.crossVectors(ey, ez); this.blade.matrix.makeBasis(ex, ey, ez).scale(v3.setScalar(size)).setPosition(b); this.blade.matrixWorldNeedsUpdate = true; this.blade.visible = true; } else this.blade.visible = false;
  }
  dispose() { this.scene.remove(this.links); this.scene.remove(this.blade); this.links.dispose(); }
}
// how the chain hangs at each stage. t: seconds into it, L: how long it is
export const HANG = {
  out: (t, L) => ({ wide: .34 * Math.exp(-t * 1.5) * Math.min(1, L / 5), loops: Math.max(1.2, L / 4.5), spin: t * 26, sag: .012 * L, tail: 5 }),
  pull: (t, L) => ({ wide: .20 * Math.exp(-t * 26) * Math.min(1, L / 5), loops: L / 3, spin: t * 40, shake: .028 * Math.exp(-((t % .20) * 13)) + .006, sag: 0 }),
  back: (t, L, T0) => ({ wide: Math.min(1.05, .10 + 1.6 * sm(t / T0)) * Math.min(1, L / 4) ** .8, loops: Math.max(.8, L / 5), spin: -t * 34, sag: -.05 * L * sm(t / T0), tail: 3 }),
};
