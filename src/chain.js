// The thrown half of the double-bladed sword and the chain it hangs on: as long as it has to be. Loose loops behind it on the way out, straight as a rod while somebody is dragged along, a whip on the way home. Used by the weapon (twin.js) and by its slow ending (torn.js).
import * as T from 'three'; import { sm } from './hamswing.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, UP = V(0, 1, 0), Z = V(0, 0, 1), m1 = new T.Matrix4(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), v1 = V(), v2 = V(), v3 = V(), ex = V(), ey = V(), ez = V();
export const half = (models, n) => models[n] || models.Twin?.getObjectByName(n); // the two halves lie inside the whole sword
export const PITCH = .0758, LINKS = 460, N = 72; // metres from one link to the next at size 1
// f: from the hand (0) to the blade (1). The shape is a line plus loops that die out towards both ends
export function curve(a, b, o, P) {
  const L = a.distanceTo(b), d = v1.copy(b).sub(a).divideScalar(L || 1).clone(), x = V().crossVectors(d, UP); if (x.lengthSq() < 1e-5) x.set(1, 0, 0); x.normalize(); const y = V().crossVectors(x, d), k = o.loops ?? L / 3.2, w = o.wide || 0, t = o.spin || 0;
  for (let i = 0; i < N; i++) { const f = i / (N - 1), e = Math.min(1, f * 7) * Math.min(1, (1 - f) * (o.tail ?? 9)), g = w * e * (.55 + .45 * Math.sin(f * 9 + t * .7)), h = f * k * 6.283 - t, sag = (o.sag || 0) * 4 * f * (1 - f), j = (o.shake || 0) * Math.sin(f * 3.1416) * Math.sin(f * L * 5 + t * 3); (P[i] ||= V()).copy(a).lerp(b, f).addScaledVector(x, Math.cos(h) * g).addScaledVector(y, Math.sin(h) * g * .8 + j); P[i].y -= sag; }
  return P;
}
export class Chain {
  constructor(scene, models) {
    this.scene = scene; this.P = []; const add = m => { m.visible = false; m.frustumCulled = false; scene.add(m); return m; }; let g, mat; models.TwinLink.traverse(o => { if (o.isMesh) { g = o.geometry; mat = o.material; } });
    this.links = add(new T.InstancedMesh(g, mat, LINKS)); this.links.instanceMatrix.setUsage(T.DynamicDrawUsage); this.links.count = 0; this.blade = add(half(models, 'TwinA').clone()); this.blade.matrixAutoUpdate = false; this.blade.traverse(o => { o.frustumCulled = false; });
  }
  hide() { this.links.visible = this.blade.visible = false; }
  layer(n) { this.links.layers.set(n); this.blade.traverse(o => o.layers.set(n)); }
  warm(show) { show(this.links); this.blade.traverse(show); }
  // from a hand to b, which is where the handle of the half ends. dir: where its point looks, edge: where its edge looks. o: how the chain hangs. size: of whoever threw it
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
