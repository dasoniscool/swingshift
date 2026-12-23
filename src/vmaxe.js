// The sun axe in your own hands. It burns itself into being, is heaved over the shoulder while the head heats up and a sun gathers on its point, and comes down with all its weight.
import * as T from 'three'; import { Hand, Track, solid } from './rig.js'; import { heat, blaze, band, sunMesh, HUBZ, TIPZ, EDGE, clock } from './sun.js'; import { Quads } from './plasma.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, sm = u => { u = cl(u, 0, 1); return u * u * (3 - 2 * u); }, lerp = (a, b, k) => a + (b - a) * k, Z = V(0, 0, 1), Y = V(0, 1, 0), v1 = V(), q1 = new T.Quaternion(), m4 = new T.Matrix4(), F = V(0, 0, -1), S0 = 30;
export const HIT = .17, END = .90, HUB = -HUBZ, TIP = -TIPZ; // seconds from letting go: the edge arrives; it is gone
// How far back it is in the plane of the swing: 0 straight ahead, positive behind and above you, negative past the target
export const TH = new Track([0, [1.12]], [.062, [1.86], 'o'], [HIT, [.02], 'i'], [.232, [-1.12], 'l'], [.31, [-1.36], 'o'], [.44, [-1.28]], [END, [-1.10]]);
const BACK = [V(-.015, -.300, -.500), V(-.36, .47, -.80).normalize(), V(-.62, -.62, .05)]; // where it is brought up again before it burns away
const side = (tilt, o = V()) => o.set(Math.cos(tilt), Math.sin(tilt), 0); // the direction it comes from
// Hands p, shaft b, edge e at one moment of a swing. Pure: the fire behind the blade is drawn from the same curve
export function swingAt(t, tilt, p, b, e) {
  const th = TH.at(t)[0], S = side(tilt), s = Math.sin(th), c = Math.cos(th); b.copy(F).multiplyScalar(c).addScaledVector(S, s); e.copy(F).multiplyScalar(s).addScaledVector(S, -c); p.set(.035, -.222, -.375).addScaledVector(S, .155 * s).addScaledVector(F, .135 * c); p.y += .05 * Math.max(-s, 0); const u = Math.max(s, 0) ** 2; p.x += .07 * u; p.y += .10 * u; const a = sm((t - .38) / .27); if (a > 0) { p.lerp(BACK[0], a); p.y -= .05 * Math.sin(a * Math.PI); b.lerp(BACK[1], a).normalize(); e.lerp(BACK[2], a); } return th;
}
// waiting and charging: c 0..1. The first part is a heave, the rest a slow, straining coil
export function holdAt(c, p, b, e) {
  const h = sm(c / .30), q = cl((c - .30) / .70, 0, 1), th = lerp(lerp(.34, .92, h), 1.00, q), S = side(lerp(lerp(1.75, 1.05, h), .94, q)), s = Math.sin(th), k = Math.cos(th); b.copy(F).multiplyScalar(k).addScaledVector(S, s); e.copy(F).multiplyScalar(s).addScaledVector(S, -k); const n = V().crossVectors(b, e), roll = lerp(.45, .92, h) - .10 * q; e.multiplyScalar(Math.cos(roll)).addScaledVector(n, Math.sin(roll)); if (e.x > .2) e.x = .2; p.set(lerp(lerp(.115, .195, h), .225, q), lerp(lerp(-.300, -.300, h), -.292, q), lerp(lerp(-.520, -.480, h), -.425, q));
}
export class AxeView {
  constructor(vm, models) {
    this.vm = vm; const K = this.K = new T.Group(), m = this.model = models.Axe.clone(); m.rotation.x = Math.PI / 2; m.traverse(o => { if (o.isMesh) o.frustumCulled = false; }); K.add(m); vm.scene.add(K); K.visible = false; this.U = heat(m).U; this.fire = blaze(); m.add(this.fire); this.arc = band(S0); vm.scene.add(this.arc); this.sun = sunMesh(); vm.scene.add(this.sun); this.q = new Quads(vm.scene, 150, [1.6, .6, .1], [2.6, 1.9, 1.]); this.q.mesh.renderOrder = 8;
    Object.assign(this, { on: false, w: 0, t: 9, c: 0, k: 0, tilt: 1, kc: 0, jolt: 0, time: 0, up: 9, off: 9, lh: .30, glow: 0, pulse: 0, wasP: V(), v: V(), bits: [], gone: 0, out: 1 });
  }
  // the right fist inside the guard, the left one on the shaft, where it can slide
  rig(arm) {
    const K = this.K; K.position.set(0, 0, 0); K.quaternion.identity(); K.updateMatrixWorld(true); const one = (sd, y, r) => { const h = new Hand(arm, sd); K.add(h.o); h.o.position.set(-sd * .0435, y, .0725); h.o.quaternion.setFromEuler(new T.Euler(-.10, -sd * .22, 0, 'YXZ')).multiply(new T.Quaternion().setFromAxisAngle(Z, sd * Math.PI / 2)); K.updateMatrixWorld(true); const p = h.wrap(K, [solid([0, y, 0], [r, .20, r], r)], Hand.flat(.1), [0, 1, 2, 3]); h.base = [h.o.position.clone(), h.o.quaternion.clone()]; h.turn = 0; h.err = h.reach(K, 4, V(sd * .0285, y + .038, .0110), V(sd * .0265, y + .042, -.0165), p, [[-.9, 1.6], [-.4, 1.4], [-.4, 1.4], [-1.6, 1.9]]); h.grip = p.map(f => f.slice()); h.apply(h.grip); return h; };
    this.R = one(-1, .004, .0190); this.L = one(1, .30, .0185);
  }
  get low() { return sm(this.w); } get tip() { return V(0, TIP + .02 + this.rad, 0); } get rad() { return .010 + .060 * sm((this.glow - .22) / .78) * (1 + .22 * this.pulse); }
  raise() { this.on = true; if (this.w <= 0) this.R.fresh = this.L.fresh = true; this.t = 9; this.c = this.k = 0; this.up = 0; this.out = 1; this.gone = 0; this.vm.dip.v -= .7; } drop() { this.on = false; }
  full() { this.pulse = 1; this.vm.dip.v += .55; this.jolt = .35; }
  swing(tilt, c) { this.t = 0; this.tilt = tilt; this.kc = c; this.on = true; this.w = Math.max(this.w, .8); this.up = Math.max(this.up, .4); this.out = 1; this.arc.material.uniforms.sd.value = Math.random() * 40; const p = V(), b = V(), e = V(); holdAt(this.k, p, b, e); this.from = [p, b, e]; }
  let() { this.out = 0; } // the sun has left the point
  hit(c) { this.jolt = .6 + .5 * c; this.vm.roll.v += 2.6 * c + .8; this.vm.dip.v -= 1.8 * c; }
  // each hand turns round the shaft until its forearm comes from its own elbow
  hold(h, y, elb, dt) {
    v1.copy(elb).applyMatrix4(m4.copy(this.K.matrixWorld).invert()); v1.y -= y; const l = Math.hypot(v1.x, v1.z), a = Math.atan2(v1.x, v1.z), d = Math.atan2(Math.sin(a - h.turn), Math.cos(a - h.turn)); h.turn += d * (h.fresh ? 1 : (1 - Math.exp(-34 * dt)) * cl(l / .12, 0, 1)); h.fresh = false; q1.setFromAxisAngle(Y, h.turn); h.o.position.copy(h.base[0]).setY(0).applyQuaternion(q1); h.o.position.y = y; h.o.quaternion.copy(h.base[1]).premultiply(q1); h.elbow(elb);
  }
  update(dt, o) {
    const vm = this.vm, K = this.K; this.time += dt; this.t += dt; this.up += dt; const sw = this.t < 1.2; if (sw && this.t > END - .24) this.on = false; const was = this.w; this.w = cl(this.w + (this.on ? dt / .16 : -dt / .24), 0, 1); K.visible = this.w > 0; this.q.begin(dt);
    if (!K.visible) { if (was > 0) { this.arc.visible = this.sun.visible = this.fire.visible = false; this.bits.length = 0; this.k = this.glow = 0; this.t = Math.max(this.t, 2); this.q.end(); } return; }
    const p = V(), b = V(), e = V(), c = this.k = sw ? this.kc : this.k + (this.c - this.k) * (1 - Math.exp(-20 * dt)); let th = 0;
    if (sw) { th = swingAt(this.t, this.tilt, p, b, e); const a = sm(this.t / .055); if (a < 1) { const [P, B, E] = this.from; p.lerp(P, 1 - a); b.lerp(B, 1 - a).normalize(); e.lerp(E, 1 - a); } }
    else { holdAt(c, p, b, e); const h = Math.exp(-this.up * 5.5) * Math.cos(this.up * 11), br = Math.sin(this.time * 1.7) * .005, x = c > .985 ? 1 : c * c * .55; p.y -= .10 * h - br; p.z += .03 * h; b.y -= .26 * h; b.x += Math.sin(this.time * 67) * .0042 * x + Math.sin(this.time * 2.1) * .022; b.z += Math.cos(this.time * 59) * .0038 * x; p.x += Math.sin(this.time * 73) * .0012 * x; p.y += Math.sin(this.time * 81) * .0010 * x; b.normalize(); }
    this.jolt *= Math.exp(-13 * dt); this.pulse *= Math.exp(-3.2 * dt); if (this.jolt > .01) { const j = this.jolt, a = this.time * 170; p.x += Math.sin(a) * .010 * j; p.z += .05 * j * (sw ? 1 : .2); b.y += Math.sin(a * 1.3) * .045 * j; b.normalize(); }
    const calm = sw && this.t < .3 ? .3 : 1, r = 1 - sm(this.w); p.x += (o.bx * 1.1 + o.sx) * calm; p.y += (o.by * 1.1 + o.sy + o.vy + o.dip * .1) * calm - r * .46; p.z += r * .08; b.applyAxisAngle(Z, -o.roll * .4 * calm); e.applyAxisAngle(Z, -o.roll * .4 * calm);
    e.addScaledVector(b, -e.dot(b)).normalize(); const z = e.clone().negate(), x = V().crossVectors(b, z); K.position.copy(p); K.quaternion.setFromRotationMatrix(new T.Matrix4().makeBasis(x, b, z)); K.updateMatrixWorld(true);
    // the upper hand rides up the shaft to lift, and slides down to the other one as the head falls
    const want = sw ? lerp(lerp(.315, .245, sm((this.t - .04) / .11)), .30, sm((this.t - .34) / .2)) : lerp(.262, .315, sm(c / .35)); this.lh += (want - this.lh) * (1 - Math.exp(-(sw ? 40 : 14) * dt)); const hi = sw && this.t < .3 ? Math.max(Math.sin(th), 0) : 0, lo = sw ? Math.max(-Math.sin(th), 0) * (1 - sm((this.t - .38) / .2)) : 0, eR = V(.36 + p.x * .3, -.50 + .12 * hi, .12 - .16 * lo), eL = V(-.27 + p.x * .35 + .30 * hi - .06 * lo, -.54 + .10 * hi, .05 - .22 * hi - .10 * lo);
    this.hold(this.R, .004, eR, dt); this.hold(this.L, this.lh, eL, dt);
    // heat: gathers with the charge, flares on contact, dies away afterwards
    const g = sw ? lerp(.35, 1, c) * (1 - .75 * sm((this.t - .22) / .5)) + .08 : c > .985 ? 1 : .10 + .82 * c ** 1.25; this.glow += (g - this.glow) * (1 - Math.exp(-(sw ? 30 : 9) * dt)); const H = this.glow, U = this.U; U.uH.value = H * (1 + .10 * Math.sin(this.time * 9) * H) + .5 * this.pulse; U.uW.value = this.pulse * .8 + (sw ? sm((this.t - .1) / .06) * (1 - sm((this.t - .2) / .2)) * c : 0); U.uR.value = this.on ? Math.max(cl(this.up / .30, 0, 1), sw ? 1 : 0) : sm(this.w * 1.15);
    const tip = V(0, TIP, 0).applyMatrix4(K.matrixWorld), hub = V(0, HUB, 0).applyMatrix4(K.matrixWorld), v = hub.clone().sub(this.wasP).divideScalar(Math.max(dt, .001)); if (v.length() > 40 || this.w < .15) v.set(0, 0, 0); this.wasP.copy(hub); this.v.lerp(v, 1 - Math.exp(-28 * dt)); const lean = this.v.clone().multiplyScalar(-.018).clampLength(0, .22); lean.y += .035; lean.applyQuaternion(K.quaternion.clone().invert()); // the flames hang back
    this.fire.visible = H > .16 && U.uR.value > .9; const Q = this.fire.material.uniforms; Q.h.value = cl(H * 1.02 + this.pulse * .25, 0, 1.25); Q.lean.value.set(lean.x, lean.z, -lean.y); // the model is laid on its back in K
    // the sun on the point
    const rad = this.rad, sk = this.out * sm((H - .20) / .18) * sm(this.w * 1.4); this.gone += this.out ? 0 : dt; const sp = tip.clone().addScaledVector(b, rad * .9 + .006); this.sun.set(sp, rad, sk, .04 + .5 * this.pulse + (c > .985 && !sw ? .10 + .06 * Math.sin(this.time * 13) : 0)); this.sunAt = sp;
    // sparks fall into it from all around, sparks drift off the edge
    const n = Math.floor((sw ? 0 : 60 * c * c + (c > .985 ? 46 : 0)) * dt + Math.random()); if (this.on && !sw) for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, y = Math.random() * 2 - 1, q = Math.sqrt(1 - y * y), R = .12 + .16 * Math.random(); this.bits.push({ k: 0, a, y: y * R, r: q * R, s: (Math.random() < .8 ? 1 : -1) * (3 + 4 * Math.random()), t: 0, d: .45 + .4 * Math.random(), z: .0035 + .004 * Math.random() }); }
    const m = Math.floor((H > .3 ? 44 * H : 0) * (sw ? 3 : 1) * dt * (this.on ? 1 : 2.2) + Math.random()); for (let i = 0; i < m && this.bits.length < 130; i++) { const a = (Math.random() * 2 - 1) * 1.3, q = V(0, HUB + Math.sin(a) * EDGE, -Math.cos(a) * EDGE * .98).applyMatrix4(K.matrixWorld); this.bits.push({ k: 1, p: q, v: this.v.clone().multiplyScalar(.18).add(V((Math.random() - .5) * .25, .12 + Math.random() * .3, (Math.random() - .5) * .25)), t: 0, d: .3 + .5 * Math.random(), z: .0025 + .0035 * Math.random() }); }
    this.bits = this.bits.filter(s => (s.t += dt) < s.d); const col = [2.6, 1.15, .25], q = V(); for (const s of this.bits) { const u = s.t / s.d; if (s.k) { s.p.addScaledVector(s.v, dt); s.v.multiplyScalar(Math.exp(-2.5 * dt)); s.v.y += .5 * dt; this.q.put(0, s.p, s.p, s.z * 3.2, col, (1 - u) * 1.3); } else { const w = (1 - u * u), a = s.a + s.s * u * u; q.set(Math.cos(a) * s.r * w, s.y * w, Math.sin(a) * s.r * w).add(sp); this.q.put(0, q, q, s.z * (1.6 + 2.4 * u), col, Math.min(1, u * 4) * 1.5); } }
    if (H > .25) this.q.put(0, hub, hub, .34, [1.0, .33, .05], .08 * H); if (sk > 0) this.q.put(0, sp, sp, rad * 9, [1.3, .50, .08], .12 * sk); this.q.end();
    const L = vm.fistL; if (L) { L.color.setRGB(1.6, .68, .20); L.position.copy(sp).lerp(hub, .4); L.position.z += .10; L.intensity = Math.max(L.intensity, .05 + .50 * H * H + .8 * this.pulse); }
    // the wake
    const A = this.arc, t = this.t, ak = sw ? cl((t - .075) / .03, 0, 1) * cl((.50 - t) / .20, 0, 1) : 0; A.visible = ak > .01; if (A.visible) { const pos = A.geometry.attributes.position, P = V(), B = V(), E = V(); swingAt(t, this.tilt, P, B, E); const off = p.clone().sub(P), end = Math.min(t, .30), back = .115 + .05 * this.kc; for (let i = 0; i < S0; i++) { const u = Math.max(end - back * (1 - i / (S0 - 1)), .062); swingAt(u, this.tilt, P, B, E); P.add(off); if (i === S0 - 1 && t <= .30) { P.copy(p); B.copy(b); } const a = HUB - .235, z = HUB + .262; pos.setXYZ(i * 2, P.x + B.x * a, P.y + B.y * a, P.z + B.z * a); pos.setXYZ(i * 2 + 1, P.x + B.x * z, P.y + B.y * z, P.z + B.z * z); } pos.needsUpdate = true; const M = A.material.uniforms; M.k.value = ak; M.h.value = cl(.12 + this.kc * 1.0, 0, 1); M.age.value = cl((t - .20) / .30, 0, 1); }
  }
}
