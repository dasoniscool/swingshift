// The double-bladed sword in your own hands. Two frames: the half with blade A in the right hand, the half with blade B in the left. Joined, they are one weapon; apart, each goes its own way (twinswing.js) and a chain runs from one to the other.
import * as T from 'three'; import { Hand, solid } from './rig.js'; import { wake } from './beam.js'; import { MOVES, GUARD, BACK, HOLD, HALF, HAND, ROOT, REEL, SNAP, HOME, PULLED, BACKED, Play, aimAt, sm } from './twinswing.js'; import { HamView } from './vmham.js'; import { Quads } from './plasma.js'; import { curve, half } from './chain.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, Z = V(0, 0, 1), S0 = 40, RED = [1.9, .30, .36], NL = 26, m1 = new T.Matrix4(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), v1 = V(), v2 = V();
export class TwinView {
  constructor(vm, models) {
    this.vm = vm; this.model = new T.Group(); this.K = new T.Group(); this.KB = new T.Group(); this.A = half(models, 'TwinA').clone(); this.B = half(models, 'TwinB').clone(); for (const [K, m] of [[this.K, this.A], [this.KB, this.B]]) { m.rotation.x = Math.PI / 2; m.traverse(o => { if (o.isMesh) o.frustumCulled = false; }); K.add(m); vm.scene.add(K); K.visible = false; }
    this.arcs = { A: wake(S0), B: wake(S0) }; for (const k in this.arcs) { const a = this.arcs[k]; a.material.uniforms.c.value.set(...RED); a.material.uniforms.g.value = .42; vm.scene.add(a); } this.q = new Quads(vm.scene, 90, [1.5, .3, .35], [2.6, 1.8, 1.8]); this.q.mesh.renderOrder = 8;
    let g, mat; models.TwinLink.traverse(o => { if (o.isMesh) { g = o.geometry; mat = o.material; } }); this.links = new T.InstancedMesh(g, mat, NL); this.links.frustumCulled = false; this.links.visible = false; vm.scene.add(this.links); this.P = [];
    Object.assign(this, { on: false, w: 0, t: 99, i: 0, play: null, cur: null, jolt: 0, drag: 0, time: 0, tr: 0, nod: 0, tug: 0, click: 9, fast: false, bits: [], away: false });
  }
  rig(arm) {
    const one = (K, sd, y) => { const r = .0188; K.position.set(0, 0, 0); K.quaternion.identity(); K.updateMatrixWorld(true); const h = new Hand(arm, sd); K.add(h.o); h.o.position.set(-sd * .0430, y, .0720); h.o.quaternion.setFromEuler(new T.Euler(-.10, -sd * .22, 0, 'YXZ')).multiply(new T.Quaternion().setFromAxisAngle(Z, sd * Math.PI / 2)); K.updateMatrixWorld(true); const p = h.wrap(K, [solid([0, y, 0], [r * .94, .12, r * 1.06], r * .9)], Hand.flat(.1), [0, 1, 2, 3]); h.base = [h.o.position.clone(), h.o.quaternion.clone()]; h.turn = 0; h.reach(K, 4, V(sd * .0280, y + .038, .0105), V(sd * .0260, y + .042, -.0160), p, [[-.9, 1.6], [-.4, 1.4], [-.4, 1.4], [-1.6, 1.9]]); h.apply(p); return h; };
    this.R = one(this.K, -1, HAND); this.L = one(this.KB, 1, -HAND);
  }
  get low() { return sm(this.w); }
  get S() { return MOVES[this.i]; }
  get apart() { return !!this.play && this.play.apart(this.t); }
  swing(i) { const f = this.w > .05 && this.cur; if (this.w <= .05) { this.R.fresh = this.L.fresh = true; this.vm.dip.v -= .8; } this.i = i; this.play = new Play(i, f || [GUARD, GUARD], f?.[2]); this.t = 0; this.on = true; this.fast = false; this.w = Math.max(this.w, .4); for (const k in this.arcs) this.arcs[k].material.uniforms.sd.value = Math.random() * 40; this.snap = i === PULLED ? HOME : i === BACKED ? SNAP : 0; }
  drop(fast) { this.on = false; this.fast = !!fast; this.away = false; }
  warm(show) { this.K.traverse(show); this.KB.traverse(show); show(this.arcs.A); show(this.links); show(this.q.mesh); }
  hit(k = 1, soft) { this.jolt = Math.max(this.jolt, (soft ? .45 : .9) * k); this.drag = soft ? .25 : .8; this.vm.dip.v -= 1.1 * k; }
  yank(k = 1) { this.tug = k; }
  // where the chain leaves the right fist
  mouth(cam, out) { this.vm.scene.updateMatrixWorld(); return this.vm.toWorld(cam, this.K, v1.set(0, HAND + .055, 0), out); }
  set(K, a, off, o, calm, r) { const p = V(a[4], a[5], a[6]), b = V(), e = V(); aimAt(a[0], a[1], a[2], a[3], b, e); p.x += (o.bx * 1.3 + o.sx) * calm + r * .05 + off.x; p.y += (o.by * 1.3 + o.sy + o.vy + o.dip * .1) * calm - r * .78 + off.y; p.z += r * .10 + off.z; b.addScaledVector(off.b, 1).normalize(); b.applyAxisAngle(Z, -o.roll * .4 * calm); e.applyAxisAngle(Z, -o.roll * .4 * calm); e.addScaledVector(b, -e.dot(b)).normalize(); const z = e.clone().negate(), x = V().crossVectors(b, z); K.position.copy(p); K.quaternion.setFromRotationMatrix(m1.makeBasis(x, b, z)); K.updateMatrixWorld(true); return { p, b, e }; }
  update(dt, o) {
    const vm = this.vm, S = this.S; this.time += dt; this.drag *= Math.exp(-13 * dt); this.click += dt; const throws = S.away !== undefined, free = !throws && this.t >= S.end; this.t += dt * (this.t < S.end && !S.off ? 1 - .7 * this.drag : 1); const t = this.t, sw = !free && !!this.play; if (this.on && free && t > S.end + HOLD) this.on = false; if (this.on && o.fire && free) this.drop(true);
    const was = this.w; this.w = cl(this.w + (this.on ? dt / .13 : -dt / (this.fast ? .12 : .28)), 0, 1); const vis = this.w > 0; this.K.visible = this.KB.visible = vis; this.q.begin(dt); this.tug *= Math.exp(-10 * dt); const nd = this.tug > .1 ? .05 * this.tug : 0; this.nod += (nd - this.nod) * (1 - Math.exp(-(nd ? 20 : 7) * dt)); if (!nd && Math.abs(this.nod) < 1e-4) this.nod = 0;
    if (!vis) { this.tr *= Math.exp(-12 * dt); if (was > 0) { this.arcs.A.visible = this.arcs.B.visible = this.links.visible = false; this.bits.length = 0; this.cur = null; this.play = null; this.q.end(); } return; }
    const c = this.cur = this.play ? this.play.at(t) : [GUARD, GUARD, null], gone = this.gone = !!this.play && this.play.gone(t), ap = this.apart; if (this.snap && t >= this.snap) { this.snap = 0; this.click = 0; this.jolt = 1; this.vm.dip.v -= 1.6; this.spark(); this.onSnap?.(); } if (this.wasAp && !ap && was > 0 && S.join) { this.click = 0; this.spark(true); this.onJoin?.(); } this.wasAp = ap;
    this.tr += ((sw ? c[0][7] : 0) - this.tr) * (1 - Math.exp(-(sw ? 34 : 7) * dt)); const rest = free ? sm((t - S.end) / BACK) : this.play ? 0 : 1, s = this.time, off = V(), j = this.jolt *= Math.exp(-11 * dt); off.b = V();
    if (rest > 0) { off.y += Math.sin(s * 1.6) * .006 * rest; off.b.x = Math.sin(s * .9) * .014 * rest; off.b.y = Math.sin(s * 1.6 - .7) * .018 * rest; }
    if (j > .01) { const n = s * 150; off.x += Math.sin(n) * .009 * j; off.y += Math.sin(n * 1.21) * .009 * j; off.b.y += Math.sin(n * 1.3) * .022 * j; } if (gone) { const n = s * 70, k = this.i === PULLED ? .0045 : .0025; off.x += Math.sin(n) * k; off.y += Math.sin(n * 1.37) * k; }
    if (this.tug > .02) { off.z += .05 * this.tug; off.y -= .02 * this.tug; }
    const r = 1 - sm(this.w), calm = sw && !throws ? .35 : 1, A = this.set(this.K, c[0], off, o, calm, r), OB = off.clone().multiplyScalar(ap ? .5 : 1); OB.b = off.b.clone().multiplyScalar(ap ? .4 : 1); const B = this.set(this.KB, c[1], OB, o, calm, r); this.A.visible = !gone;
    for (const [K, h, sd, y, f] of [[this.K, this.R, 1, HAND, A], [this.KB, this.L, -1, -HAND, B]]) { const q = f.p.clone().addScaledVector(f.b, y), up = sm((q.y + .18) / .28), over = sm((-sd * q.x + .02) / .25); h.fore.n.scale.y = 1 + .7 * up + .35 * over; this.hold(K, h, y, V(sd * (.34 + .26 * up - .08 * over) + q.x * .35, -.54 + .16 * up, .10 - .30 * up - .16 * over), dt); h.o.visible = q.z < -.09; }
    this.trails(t, sw, A, B, c, off); this.slack(gone || ap, A, B, dt);
    this.bits = this.bits.filter(b => (b.t += dt) < b.d); for (const b of this.bits) { const u = b.t / b.d, w = b.p.clone(); b.v.y -= 2.5 * dt; b.p.addScaledVector(b.v, dt); this.q.put(3, w, b.p, b.z, b.c, (1 - u) * 1.4); } if (this.click < .12) { v1.set(0, 0, 0).applyMatrix4(this.K.matrixWorld); this.q.put(0, v1, v1, .16 * (1 + this.click * 6), [2.4, 1.3, .9], .9 * (1 - this.click / .12)); } this.q.end();
    const l = vm.fistL; if (l && this.click < .16) { l.color.setRGB(2, .8, .5); l.position.copy(A.p); l.position.z += .12; l.intensity = Math.max(l.intensity, 1.1 * (1 - this.click / .16)); }
  }
  hold(K, h, y, elbow, dt) { HamView.prototype.hold.call({ K }, h, y, elbow, dt); }
  spark(small) { const p = v1.set(0, 0, 0).applyMatrix4(this.K.matrixWorld).clone(), R = (a = 1) => (Math.random() * 2 - 1) * a; for (let i = 0; i < (small ? 12 : 26); i++) this.bits.push({ p: p.clone(), v: V(R(1.4), .3 + R(1.1), R(.9)), t: 0, d: .10 + .22 * Math.random(), z: .0018, c: Math.random() < .5 ? [2.8, 2.0, 1.2] : RED }); }
  // a few links between the two halves, when they are apart
  slack(on, A, B, dt) {
    this.links.visible = on; if (!on) return; const a = B.p.clone().addScaledVector(B.b, .004), b = A.p.clone().addScaledVector(A.b, this.gone ? HAND - .05 : .004), L = a.distanceTo(b), P = curve(a, b, { sag: .05 + .10 * Math.exp(-L * 3), wide: this.gone ? .018 : .006, spin: this.time * (this.gone ? 40 : 8), loops: 2 }, this.P), st = .046; let n = 0, at = .01, run = 0;
    for (let i = 1; i < P.length && n < NL; i++) { const l = P[i].distanceTo(P[i - 1]); v2.copy(P[i]).sub(P[i - 1]).divideScalar(l || 1); while (at <= run + l && n < NL) { q1.setFromUnitVectors(Z, v2).multiply(q2.setFromAxisAngle(Z, (n % 2) * 1.5708)); m1.compose(v1.copy(P[i - 1]).addScaledVector(v2, at - run), q1, V(.62, .62, .62)); this.links.setMatrixAt(n++, m1); at += st; } run += l; } this.links.count = n; this.links.instanceMatrix.needsUpdate = true;
  }
  trails(t, sw, A, B, c, off) {
    for (const [k, g, side, slot] of [['A', this.arcs.A, 1, 0], ['B', this.arcs.B, -1, 1]]) {
      const ak = sw ? this.play.trail(k, t) : 0; g.visible = ak > .01; if (!g.visible) continue; const pos = g.geometry.attributes.position, b = V(), e = V(), P = V(), q = V(), F = slot ? B : A, d = F.p.clone().sub(V(c[slot][4], c[slot][5], c[slot][6])), back = .13; for (let i = 0; i < S0; i++) { const u = Math.max(t - back * (1 - i / (S0 - 1)), .01), a = this.play.at(u)[slot]; aimAt(a[0], a[1], a[2], a[3], b, e); if (i === S0 - 1) { b.copy(F.b); e.copy(F.e); } P.set(a[4], a[5], a[6]).add(d); q.copy(P).addScaledVector(b, side * (HALF - .015)).addScaledVector(e, -.03 * side); pos.setXYZ(i * 2, q.x, q.y, q.z); q.copy(P).addScaledVector(b, side * .36).addScaledVector(e, .05 * side); pos.setXYZ(i * 2 + 1, q.x, q.y, q.z); }
      pos.needsUpdate = true; const U = g.material.uniforms; U.k.value = ak; U.age.value = cl((t - (this.S.arc[k][1] - .10)) / .2, 0, 1);
    }
  }
}
