// The skinned hand: finger curls, a solver that closes fingers around whatever is being held, small IK for thumb and trigger finger.
import * as T from 'three';
import { clone } from 'three/addons/utils/SkeletonUtils.js';
const V = (x, y, z) => new T.Vector3(x, y, z), qa = new T.Quaternion(), qb = new T.Quaternion(), va = V(), vb = V(), m4 = new T.Matrix4(), cl = T.MathUtils.clamp;
export const TIP = [.0139, .0170, .0185, .0168, .0287]; export const RAD = [.0092, .0099, .0101, .0100, .0118];
export class Hand { // canonical left hand: wrist at the origin, fingers -Z, palm facing -Y, thumb +X. side -1 mirrors it
  constructor(model, side = 1) {
    this.o = clone(model); this.side = side; this.o.position.set(0, 0, 0); this.o.quaternion.identity(); this.o.scale.set(1, 1, 1); this.o.updateMatrixWorld(true);
    this.b = {}; this.o.traverse(n => { if (n.isBone) this.b[n.name] = n; if (n.isMesh) n.frustumCulled = false; });
    const rest = {}, W = n => n.getWorldQuaternion(new T.Quaternion()), P = n => n.getWorldPosition(V());
    for (const k in this.b) rest[k] = { q: this.b[k].quaternion.clone(), inv: W(this.b[k]).invert(), p: P(this.b[k]) };
    const loc = (k, a) => a.clone().applyQuaternion(rest[k].inv).normalize(); this.rest = rest; this.F = [];
    for (let i = 0; i < 4; i++) this.F.push([0, 1, 2].map(j => ({ n: this.b[`F${i}${j}`], q: rest[`F${i}${j}`].q, ax: loc(`F${i}${j}`, V(-1, 0, 0)), sp: loc(`F${i}${j}`, V(0, 1, 0)) })));
    const d = j => (j < 2 ? rest['T' + (j + 1)].p.clone().sub(rest['T' + j].p) : rest.T2.p.clone().sub(rest.T1.p)).normalize();
    this.F.push([0, 1, 2].map(j => { const dir = d(j); return { n: this.b['T' + j], q: rest['T' + j].q, ax: loc('T' + j, dir.clone().cross(V(-.8, -.6, 0))), sp: loc('T' + j, dir.clone().cross(V(0, -1, 0))) }; }));
    this.fore = { n: this.b.Fore, q: rest.Fore.q, inv: rest.Fore.inv }; this.o.scale.set(side, 1, 1);
    this.cur = Hand.flat(.3); this.apply(this.cur);
  }
  // pose = 5 fingers x [joint0, joint1, joint2, sideways]
  static flat(c, t = .3) { return [0, 1, 2, 3].map(i => { const w = c * (1.12 - i * .06); return [w * .8, w * 1.05, w * .75, (1.5 - i) * -.03]; }).concat([[t * .3, t * .7, t * .8, t * .5]]); }
  static mix(a, b, k) { return a.map((f, i) => f.map((v, j) => v + (b[i][j] - v) * k)); }
  apply(p) { this.cur = p; for (let i = 0; i < 5; i++) this.finger(i, p[i]); }
  finger(i, a) { for (let j = 0; j < 3; j++) { const f = this.F[i][j]; f.n.quaternion.copy(f.q); if (j === 0) f.n.quaternion.multiply(qa.setFromAxisAngle(f.sp, a[3])); f.n.quaternion.multiply(qa.setFromAxisAngle(f.ax, a[j])); } }
  toward(k, dt, sp = 14) { this.apply(Hand.mix(this.cur, k, 1 - Math.exp(-sp * dt))); }
  joints(i, inv) { this.F[i][0].n.updateWorldMatrix(true, true); const p = this.F[i].map(f => V().setFromMatrixPosition(f.n.matrixWorld)); p.push(V(0, TIP[i], 0).applyMatrix4(this.F[i][2].n.matrixWorld)); return p.map(x => x.applyMatrix4(inv)); }
  // Close each finger joint by joint until it touches one of the solids. All in the space of `space`.
  wrap(space, solids, start = null, only = [0, 1, 2, 3], pad = 0) {
    space.updateWorldMatrix(true, false); const inv = space.matrixWorld.clone().invert(), k = space.getWorldScale(V()).y, pose = (start || Hand.flat(.12)).map(f => f.slice()); this.apply(pose);
    const sd = p => { let m = 1e9; for (const s of solids) { va.copy(p).sub(s.c).applyQuaternion(s.qi); va.set(Math.abs(va.x) - s.h.x, Math.abs(va.y) - s.h.y, Math.abs(va.z) - s.h.z); m = Math.min(m, Math.hypot(Math.max(va.x, 0), Math.max(va.y, 0), Math.max(va.z, 0)) + Math.min(Math.max(va.x, va.y, va.z), 0) - s.r); } return m; };
    const hs = this.o.getWorldScale(V()).y / k;
    for (const i of only) { const r = RAD[i] * hs + pad, a = pose[i]; for (let j = 0; j < 3; j++) { const lim = [1.55, 1.8, 1.25][j]; while (a[j] < lim) { a[j] += .03; this.finger(i, a); const q = this.joints(i, inv); let hit = false; for (let s = j; s < (j === 0 ? 1 : 3) && !hit; s++) for (let t = .15; t <= 1.01; t += .17) if (sd(vb.lerpVectors(q[s], q[s + 1], t)) < r * (s === 2 ? .92 : 1)) { hit = true; break; } if (hit) { a[j] -= .03; this.finger(i, a); break; } } } }
    this.cur = pose; return pose;
  }
  // Coordinate search that puts the last two joints of finger i on given points
  reach(space, i, mid, tip, pose, lim = [[-.6, 1.5], [-.1, 1.7], [-.1, 1.3], [-1.2, 1.5]]) {
    space.updateWorldMatrix(true, false); const inv = space.matrixWorld.clone().invert(), a = pose[i].slice(), cost = () => { this.finger(i, a); const q = this.joints(i, inv); return q[3].distanceToSquared(tip) * 1.6 + (mid ? q[2].distanceToSquared(mid) : 0) + 1e-6 * (a[1] * a[1] + a[2] * a[2]); };
    let c = cost(); for (let st = .4; st > .008; st *= .6) for (let r = 0; r < 6; r++) for (let j = 0; j < 4; j++) for (const s of [-st, st]) { const o = a[j]; a[j] = cl(o + s, ...lim[j]); const n = cost(); if (n < c) c = n; else a[j] = o; }
    this.finger(i, a); pose[i] = a; this.cur = pose; return Math.sqrt(c);
  }
  // Swing the sleeve so it runs from the wrist to an elbow position (world space)
  elbow(p) { this.o.updateWorldMatrix(true, false); va.copy(p).applyMatrix4(m4.copy(this.o.matrixWorld).invert()).normalize(); va.z = Math.max(va.z, .12); va.normalize(); qb.setFromUnitVectors(V(0, 0, 1), va); const R = this.fore, w = qa.copy(R.inv).invert(); R.n.quaternion.copy(R.q).multiply(R.inv.clone().multiply(qb).multiply(w)); }
}
export const solid = (c, h, r = 0, rx = 0) => ({ c: V(...c), h: V(...h).subScalar(r), r, qi: new T.Quaternion().setFromAxisAngle(V(1, 0, 0), -rx) });
export class Track { // keyframes [time, [values], ease]; eases: s smooth, i accelerate, o decelerate, l linear
  constructor(...k) { this.k = k; }
  at(t) { const k = this.k; if (t <= k[0][0]) return k[0][1]; for (let i = 1; i < k.length; i++) if (t <= k[i][0]) { let u = (t - k[i - 1][0]) / (k[i][0] - k[i - 1][0]); const e = k[i][2] || 's'; u = e === 's' ? u * u * (3 - 2 * u) : e === 'i' ? u * u * u : e === 'o' ? 1 - (1 - u) ** 3 : u; return k[i - 1][1].map((v, j) => v + (k[i][1][j] - v) * u); } return k[k.length - 1][1]; }
}
