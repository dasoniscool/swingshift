// The shield on your own left arm. The hand holds the grip, the forearm goes through the strap, so arm and shield are one piece until it is thrown; then the bare arm swings through, waits, reaches out and is knocked back by the catch.
import { grow } from './carry.js';
import * as T from 'three'; import { Hand, solid } from './rig.js'; import { wake } from './beam.js'; import { spun } from './shieldmat.js'; import { EYES, LAST, HOLD, AWAY, EMPTY, HX, GZ, SX, SZ, R, play, turned, sm } from './shieldswing.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, X = V(1, 0, 0), Y = V(0, 1, 0), Z = V(0, 0, 1), PI = Math.PI, S0 = 30, q1 = new T.Quaternion(), v1 = V();
export class ShieldView {
  constructor(vm, models) {
    this.vm = vm; const K = this.K = new T.Group(); this.model = models.Shield.clone(); this.U = spun(this.model).U; this.model.traverse(o => { if (o.isMesh) o.frustumCulled = false; }); K.add(this.model); vm.scene.add(K); K.visible = false;
    this.arc = wake(S0); this.arc.material.uniforms.c.value.set(.55, .85, 1.7); this.arc.material.uniforms.g.value = .25; vm.scene.add(this.arc); this.tr = [];
    Object.assign(this, { on: false, st: 'off', t: 9, w: 0, back: 0, cur: null, path: null, out: false, jolt: 0, jx: 0, time: 0, nod: 0, tw: 0, kick: 0, hits: 0 });
  }
  // the real hand closed round the real grip, thumb up, palm towards you, the back of the hand against the steel
  rig(arm) {
    const K = this.K, J = this.J = new T.Group(), r = .0122; K.position.set(0, 0, 0); K.quaternion.identity(); J.position.set(HX, 0, GZ); J.quaternion.setFromAxisAngle(Y, -PI / 2); K.add(J); K.updateMatrixWorld(true); const h = this.H = new Hand(arm, 1); J.add(h.o); h.o.position.set(-.0385, 0, .0720); h.o.quaternion.setFromEuler(new T.Euler(-.08, -.20, 0, 'YXZ')).multiply(new T.Quaternion().setFromAxisAngle(Z, PI / 2)); K.updateMatrixWorld(true);
    const p = h.wrap(J, [solid([0, 0, 0], [r, .12, r], r * .9)], Hand.flat(.1), [0, 1, 2, 3]); h.reach(J, 4, V(.0205, .036, .0110), V(.0215, .040, -.0130), p, [[-.9, 1.6], [-.4, 1.4], [-.4, 1.4], [-1.6, 1.9]]); this.grip = p.map(f => f.slice()); this.open = Hand.flat(.26, .15); for (let j = 0; j < 4; j++) this.open[j][3] = (1.5 - j) * -.11; h.apply(p);
  }
  get low() { return this.on ? 1 : sm(this.back); }
  get busy() { return this.on && !['hold', 'empty', 'away'].includes(this.st); }
  warm(show) { this.K.traverse(show); show(this.arc); }
  go(st, quick) { const f = this.cur || AWAY; if (!this.on) { this.on = true; this.cur = AWAY.slice(); this.vm.dip.v -= .5; } this.path = play(EYES, st, (this.cur || f).slice(), quick); this.st = st; this.t = 0; this.back = 0; if (st === 'throw' || st === 'bash1') { this.tr.length = 0; this.arc.material.uniforms.sd.value = Math.random() * 40; } const v = this.vm; if (st === 'bash0') { v.dip.v += .5; } if (st === 'bash1') v.roll.v -= 1.9; if (st === 'throw') { v.roll.v += 2.4; v.dip.v -= .5; } if (st === 'wind') v.roll.v -= 1.0; if (st === 'guard') v.dip.v -= .9; }
  letGo() { this.out = true; }
  caught() { this.out = false; this.go('catch'); this.jolt = 1; this.vm.dip.v -= 2.0; this.vm.roll.v += 1.4; this.kick = .10; this.ring(0, 0); }
  drop(fast) { if (this.on && this.st !== 'away') { this.st = 'away'; this.path = play({ away: [[fast ? .13 : .22, AWAY]] }, 'away', this.cur || AWAY); this.t = 0; } }
  gone() { this.on = false; this.st = 'off'; this.back = 1; this.K.visible = this.arc.visible = false; this.tr.length = 0; this.cur = null; }
  hit(k = 1) { this.jolt = Math.max(this.jolt, k); this.kick = .06 * k; this.vm.dip.v -= .8 * k; this.ring(.02, .05); }
  // something rang against the face: x, y where, in the shield's own frame
  ring(x, y) { this.U.uA.value = 0; this.U.uP.value.set(x, y, -.004); }
  took(k = 1) { this.jolt = Math.max(this.jolt, .55 * k); this.kick = Math.max(this.kick, .035 * k); this.vm.dip.v -= .7 * k; this.vm.roll.v += (Math.random() - .5) * 1.6 * k; this.jx = (Math.random() - .5) * .10 * k; this.ring((Math.random() - .5) * .34, .06 + Math.random() * .22); }
  update(dt, o) {
    const vm = this.vm, K = this.K, keep = vm.keep === 'shd'; this.time += dt; this.U.uA.value += dt; if (keep && !this.on) { this.cur = AWAY.slice(); this.on = true; this.go(this.out ? 'down' : 'down'); } if (keep && this.model.userData.k0 !== vm.long) { this.model.userData.k0 = vm.long; this.model.scale.setScalar(cl(1 + (vm.long - 1) * .5, .85, 1.25)); } else if (!keep && this.model.userData.k0) { this.model.userData.k0 = 0; this.model.scale.setScalar(1); }
    this.kick *= Math.exp(-9 * dt); const nd = this.kick; this.nod += (nd - this.nod) * (1 - Math.exp(-24 * dt)); if (Math.abs(this.nod) < 1e-4) this.nod = 0; this.tw *= Math.exp(-7 * dt);
    if (!this.on) { this.back = Math.max(0, this.back - dt / .17); K.visible = this.arc.visible = false; return; }
    this.t += dt; const t = this.t, st = this.st; let a = this.path ? this.path.at(t) : HOLD; const end = LAST[st] ?? .22; if (st === 'away' && t > .22) return this.gone();
    if (t > end) { if (st === 'throw') { this.st = 'empty'; this.path = null; } else if (st === 'catch' || st === 'down' || st.startsWith('bash')) { this.st = 'hold'; this.path = null; this.h = 0; } }
    if (this.st === 'empty') { a = EMPTY; if (!keep && (o.want || t > .60)) { this.cur = a.slice(); return this.drop(); } } if (this.st === 'hold') { a = this.out ? EMPTY : HOLD; this.h = (this.h || 0) + dt; if (!keep && this.h > (o.want ? .02 : .30)) { this.cur = a.slice(); return this.drop(); } }
    a = this.cur = a.slice(); const s = this.time, live = ['bash0', 'bash1', 'throw', 'catch', 'reach'].includes(st) && t < .2, calm = live ? .3 : st === 'guard' ? .6 : 1, p = V(a[0], a[1], a[2]), q = turned(a, new T.Quaternion()); if (this.st === 'hold' || this.st === 'empty') { p.y += Math.sin(s * 1.7) * .005; q.multiply(q1.setFromAxisAngle(X, Math.sin(s * 1.7 - .6) * .018)); q.multiply(q1.setFromAxisAngle(Y, Math.sin(s * .9) * .02)); }
    if (st === 'wind' && t > .2) { const n = s * 60, k = Math.min((t - .2) * 2, 1) * .0022; p.x += Math.sin(n) * k; p.y += Math.sin(n * 1.31) * k; q.multiply(q1.setFromAxisAngle(X, Math.sin(s * 3) * .02)); } if (st === 'guard') { p.y += Math.sin(s * 2.3) * .004; }
    const j = this.jolt *= Math.exp(-(st === 'guard' ? 12 : 10) * dt); this.jx *= Math.exp(-10 * dt); if (j > .01) { const n = s * 165; p.z += .085 * j; p.y -= .022 * j; p.x += Math.sin(n) * .007 * j; q.multiply(q1.setFromAxisAngle(X, .20 * j + Math.sin(n * .8) * .025 * j)).multiply(q1.setFromAxisAngle(Y, this.jx * 3)).multiply(q1.setFromAxisAngle(Z, Math.sin(n * 1.1) * .03 * j)); }
    p.x += (o.bx * 1.3 + o.sx) * calm; p.y += (o.by * 1.3 + o.sy + o.vy + o.dip * .1) * calm; q.premultiply(q1.setFromAxisAngle(Z, -o.roll * .45 * calm)); K.position.copy(p); K.quaternion.copy(q); K.visible = true; this.model.visible = !this.out; const U = this.U; U.uE.value += ((st === 'guard' ? .75 + .25 * Math.sin(s * 9) : 0) - U.uE.value) * (1 - Math.exp(-(st === 'guard' ? 14 : 7) * dt));
    this.H.apply(Hand.mix(this.grip, this.open, this.out || st === 'throw' || st === 'reach' || st === 'catch' ? cl(a[6], 0, 1) : 0)); K.updateMatrixWorld(true); this.H.elbow(v1.set(SX - .26, -.02, SZ + .075).applyMatrix4(K.matrixWorld)); this.trail(st, t);
  }
  // the air it drags along when it goes sideways: the way the rim went, as it really was
  trail(st, t) {
    const on = st === 'bash1' ? cl((t - .02) / .04, 0, 1) * cl((.25 - t) / .1, 0, 1) : st === 'throw' ? cl((t - .02) / .03, 0, 1) * cl((.19 - t) / .09, 0, 1) : st === 'bash0' ? 0 : 0, A = this.arc; A.visible = on > .01; if (!A.visible) return; const L = this.tr; L.push([v1.set(0, R, 0).applyMatrix4(this.K.matrixWorld).clone(), v1.set(0, -R * .5, 0).applyMatrix4(this.K.matrixWorld).clone()]); while (L.length > 9) L.shift(); const n = L.length - 1; if (n < 1) { A.visible = false; return; }
    const P = A.geometry.attributes.position; for (let i = 0; i < S0; i++) { const u = i / (S0 - 1) * n, k = Math.min(Math.floor(u), n - 1), f = u - k; for (const g of [0, 1]) { v1.lerpVectors(L[k][g], L[k + 1][g], f); P.setXYZ(i * 2 + g, v1.x, v1.y, v1.z); } } P.needsUpdate = true; A.material.uniforms.k.value = on * .8; A.material.uniforms.age.value = 1 - on;
  }
}
