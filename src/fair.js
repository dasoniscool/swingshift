// The Fairground at work: everything on that map that moves or does something to you. Where things are is a function of one clock (this.t),
// so everybody in a room sees the same wheel, the same train and the same wrecking ball. Only what people do is sent around.
import { Vector3 } from 'three'; import { Path, loop, curve } from './tracks.js';
const V = (x = 0, y = 0, z = 0) => new Vector3(x, y, z), UP = V(0, 1, 0), cl = (x, a, b) => Math.min(Math.max(x, a), b), ease = (k, dt) => 1 - Math.exp(-k * dt), TAU = Math.PI * 2, a1 = V(), a2 = V(), a3 = V();
const mix = (a, b, k) => { let d = (b - a) % TAU; if (d > Math.PI) d -= TAU; if (d < -Math.PI) d += TAU; return a + d * k; };
// the cars: what is solid about each, [x, y, z, width, height, length] with the front towards -z
const LOCO = [[0, .98, 0, 3.7, 1.95, 9.1], [0, 3.2, -1.45, 2.8, 2.9, 5.7], [0, 2.75, 3.05, 3.5, 1.6, 2.9], [0, 5.25, 3.05, 4.1, .5, 3.6], [0, 5.2, -3.05, 1.2, 1.9, 1.2]], COACH = [[0, 2.6, 0, 3.7, 5.2, 9.1]], FLAT = [[0, .88, 0, 3.7, 1.76, 9.06], [0, 2.7, 1.9, 1.9, 1.95, 1.9], [0, 2.55, -1.6, 1.6, 1.65, 1.6]];
export const CARS = [['FairLoco', LOCO], ['FairCoach', COACH], ['FairFlat', FLAT], ['FairCoach', COACH], ['FairFlat', FLAT]], GAP = 9.75;
export const PICKS = { power: ['DOUBLE DAMAGE', '#ff5a3c', 8, 40], haste: ['SPEED UP', '#ffc23c', 10, 24], shield: ['SHIELD', '#59d8ff', 0, 28], wings: ['WINGS: 2 MORE JUMPS', '#7dff9c', 14, 24], ammo: ['ENDLESS AMMO', '#ff9a3c', 6, 28] };
export const EVENTS = { moon: ['MOON GRAVITY', 14], dark: ['LIGHTS OUT', 14], bombs: ['FIREWORKS! LOOK UP', 13], turbo: ['TURBO', 12], lava: ['THE FLOOR IS LAVA', 13], bounce: ['EVERYTHING BOUNCES', 14] }, REST = 24, TNT = 7.2, BACK = 26, BORE = 4.7;

class Mover { // some boxes that travel together
  constructor(W, parts) { this.pos = V(); this.yaw = 0; this.p0 = V(); this.y0 = 0; this.vel = V(); this.parts = parts.map(([x, y, z, w, h, l]) => { const b = W.prep({ pos: [x, y, z], size: [w, h, l], rot: [0, .01, 0], noPortal: true, noWall: true, c: 'wall' }); b.mv = this; b.off0 = V(x, y, z); W.solids.push(b); return b; }); this.fresh = true; }
  set(p, yaw, dt) { if (this.fresh) { this.fresh = false; this.p0.copy(p); this.y0 = yaw; } else { this.p0.copy(this.pos); this.y0 = this.yaw; } this.pos.copy(p); this.yaw = yaw; if (dt > 0) this.vel.copy(p).sub(this.p0).divideScalar(dt); const c = Math.cos(yaw), s = Math.sin(yaw), C = Math.abs(c), S = Math.abs(s);
    for (const b of this.parts) { const o = b.off0, h = b.h; b.c.set(p.x + o.x * c + o.z * s, p.y + o.y, p.z - o.x * s + o.z * c); b.q.setFromAxisAngle(UP, yaw); b.qi.copy(b.q).invert(); const ex = C * h.x + S * h.z, ez = S * h.x + C * h.z; b.min.set(b.c.x - ex, b.c.y - h.y, b.c.z - ez); b.max.set(b.c.x + ex, b.c.y + h.y, b.c.z + ez); } }
  carry(q) { const d = this.yaw - this.y0, c = Math.cos(d), s = Math.sin(d), x = q.x - this.p0.x, z = q.z - this.p0.z; q.x = this.pos.x + x * c + z * s; q.z = this.pos.z - x * s + z * c; q.y += this.pos.y - this.p0.y; return q; } // where a point fixed to it has gone
}

export class Fair {
  constructor(L, W, G) {
    const F = this.F = L.fair; this.L = L; this.W = W; this.G = G; this.t = 0; this.bars = []; for (const b of W.solids) if (b.bar !== undefined) this.bars[b.bar] = b;
    this.cars = CARS.map(([, parts]) => new Mover(W, parts)); this.line = new Path(loop(F.train.h, F.train.r, () => 0), true);
    this.cabs = Array.from({ length: 10 }, () => new Mover(W, [[0, -.15, 0, 5.6, .3, 4.4], [0, .5, 2.14, 5.6, .95, .2], [0, .5, -2.14, 5.6, .95, .2]])); this.ropes = this.cabs.map(() => { const v = V(); v.mv = true; W.anchors.push(v); return v; });
    this.balls = F.balls.map(() => { const v = V(); v.mv = true; W.anchors.push(v); const m = new Mover(W, [[0, 0, 0, 3, 3, 3]]); m.parts[0].noHook = true; m.v = V(); m.hang = v; return m; });
    this.rails = F.rails.map(r => r.ring ? new Path(loop(r.ring[0], r.ring[1], a => r.ring[2] + r.ring[3] * Math.sin(a * 4)), true) : new Path(curve(r.p)));
    this.boxes = new Set(L.boxes); this.reset();
  }
  reset() {
    this.t = 0; this.cans = this.F.cannons.map(c => ({ yaw: c.yaw, pitch: .5, who: null, kick: 0, yaw0: c.yaw })); this.gone = this.F.barrels.map(() => -99); this.took = this.F.picks.map(() => -99); this.ev = null; this.evT = -99; this.on = null; this.can = null; this.buff = {}; this.cdRail = this.cdCan = this.cdHit = this.cdBump = this.cdBall = 0; this.bumpT = this.F.bumpers.map(() => 0); this.trampT = this.F.tramps.map(() => 0); this.bombs = []; this.carried = null; this.burn = 0; this.fell = 0; this.dim = 1; this.pushT = 0; this.sent = 0; this.said = null; this.whistle = 0;
    for (const b of this.bars) b.off = false; for (const m of [...this.cars, ...this.cabs, ...this.balls]) m.fresh = true; this.place(0); this.view?.reset();
  }
  // ── where everything is at time t
  carAt(i, t, o) { const { v } = this.F.train, s = t * v - i * GAP; this.line.at(s + 3.1, a1); this.line.at(s - 3.1, a2); o.copy(a1).add(a2).multiplyScalar(.5); return Math.atan2(-(a1.x - a2.x), -(a1.z - a2.z)); }
  cabAt(i, t, o) { const w = this.F.wheel, a = (i / 10 + t / w.turn) * TAU; return o.set(0, w.y + w.r * Math.sin(a) - 4, w.r * Math.cos(a)); }
  ballAt(i, t, o) { const b = this.F.balls[i], a = b.amp * Math.sin(b.w * t + b.ph), s = Math.sin(a) * b.L; return o.set(b.p[0] + b.dir[0] * s, b.p[1] - Math.cos(a) * b.L, b.p[2] + b.dir[1] * s); }
  place(dt) {
    const t = this.t, p = a3; this.cars.forEach((m, i) => { const y = this.carAt(i, t, p); m.set(p, y, dt); }); this.cabs.forEach((m, i) => { m.set(this.cabAt(i, t, p), 0, dt); this.ropes[i].set(p.x, p.y + 4, p.z); });
    this.balls.forEach((m, i) => { m.set(this.ballAt(i, t, p), 0, dt); m.hang.copy(p).y += 2.9; });
  }
  get mp() { const m = this.G.mp; return m?.level ? m : null; }
  get live() { const m = this.mp; return !m || !m.down && m.fighting; } // may things be used right now
  say(m) { const M = this.mp; if (M) M.net.all('e', { k: 'fr', r: M.S.round, ...m }); }
  hurt(n, soft) { const M = this.mp; this.G.C.shake += .3; if (M?.fighting && !M.down) M.lose(n, null, null, soft); }
  // ── before you move: what you stand on and what you hang from has moved
  pre(dt, P) {
    const M = this.mp; if (M) { const w = this.clock(); this.t = Math.abs(w - this.t) > .25 ? w : this.t + (w - this.t) * .04; } this.t += dt; this.place(dt);
    const h = P.hook; if (h.state === 'fly' || h.state === 'on') { const q = h.state === 'on' ? h.pos : h.target; if (h.anchor?.mv) q.copy(h.anchor); else if (h.box?.mv) h.box.mv.carry(q); }
    const m = P.onGround && !this.on && !this.can ? P.base?.mv : null;
    if (m) { const yaw = m.yaw - m.y0; m.carry(P.pos); P.yaw += Math.atan2(Math.sin(yaw), Math.cos(yaw)); if (this.carried !== m) { P.vel.x -= m.vel.x; P.vel.z -= m.vel.z; if (P.speed > 11) { const k = 11 / P.speed * .5; P.vel.x *= k; P.vel.z *= k; } /* you find your feet */ if (this.carried) P.vel.add(this.carried.vel).setY(0); } this.carried = m; }
    else if (this.carried) { P.vel.add(this.carried.vel); this.carried = null; } // your speed on the train is the train's and yours
    const near = this.moon(P.pos), E = this.now; P.gk = (near ? .26 : 1) * (E === 'moon' ? .3 : 1); P.haste = (this.has('haste') ? 1.5 : 1) * (E === 'turbo' ? 1.6 : 1); this.vy = P.vel.y;
    for (const k of ['cdRail', 'cdCan', 'cdHit', 'cdBump', 'cdBall']) this[k] -= dt; for (const c of this.cans) c.kick = Math.max(0, c.kick - dt * 2.2);
  }
  clock() { return performance.now() / 1000 - this.zero; }
  has(k) { return (this.buff[k] || 0) > this.t; }
  moon(p) { return this.F.moons.some(m => (p.x - m.p[0]) ** 2 + (p.y + 1 - m.p[1]) ** 2 + (p.z - m.p[2]) ** 2 < m.r * m.r); }
  get now() { const e = this.ev; return e && this.t >= e.t0 && this.t < e.t0 + EVENTS[e.e][1] ? e.e : null; }
  // ── riding: true while something else than your own legs decides where you go
  ride(dt, inp, P) {
    if (this.can) return this.inCannon(dt, inp, P); if (this.on) return this.grind(dt, inp, P); return false;
  }
  inCannon(dt, inp, P) {
    const G = this.G, K = this.can, c = this.cans[K.i], d = P.forward(V()); K.t += dt; if (P.pos.distanceTo(K.at) > 1.2) { this.leave(); return false; } // somebody swapped places with you
    d.y = cl(d.y, -.12, .97); d.normalize(); c.yaw = P.yaw; c.pitch = Math.asin(d.y); const piv = a1.set(...this.F.cannons[K.i].p); piv.y += 2.3; P.eye += (P.K.eye - P.eye) * ease(16, dt); P.pos.copy(piv).addScaledVector(d, BORE); P.pos.y -= P.eye - .15; K.at.copy(P.pos); P.vel.set(0, 0, 0); P.onGround = false; P.airTime = 0; P.base = null;
    if (inp.jumpP || K.t > 7) { P.vel.copy(d).multiplyScalar(45.5); P.noSnap = .3; P.jumpCut = false; P.jumpBuf = 0; P.coyote = 0; this.leave(); this.shoot(K.i, d); this.say({ a: 'f', i: K.i, y: +P.yaw.toFixed(3), p: +c.pitch.toFixed(3) }); G.C.punch += 26; G.C.shake += .9; G.C.dipV -= 4; }
    P.fireHeld = true; return true;
  }
  shoot(i, d) { const c = this.cans[i], G = this.G, p = a2.set(...this.F.cannons[i].p); c.kick = 1; c.who = null; p.y += 2.3; p.addScaledVector(d, BORE + .6); G.au.playAt('bigShot', 1, p, G.cam, 170, .15); G.view.flash(p, 5); G.fx.ring(p, d, 3.4, 0xffc070, .4, .9); G.fx.sparks(p, d, 46, 20); for (let k = 0; k < 22; k++) G.fx.dust.add({ x: p.x, y: p.y, z: p.z, vx: d.x * 12 * Math.random() + (Math.random() - .5) * 6, vy: d.y * 12 * Math.random() + (Math.random() - .5) * 6, vz: d.z * 12 * Math.random() + (Math.random() - .5) * 6, drag: 3, size: .3, grow: 1.6, r: .9, gr: .88, b: .84, a: .4, life: .7 + Math.random() * .6 }); this.confetti(p, d, 40, 14); }
  confetti(p, d, n, sp) { const C = [[4, .5, .4], [4, 2.6, .5], [.5, 2.6, 4], [.6, 3.6, 1], [3.6, 3.2, 2.8]]; for (let i = 0; i < n; i++) { const c = C[i % 5], k = sp * (.3 + Math.random()); this.G.fx.glow.add({ x: p.x, y: p.y, z: p.z, vx: d.x * k + (Math.random() - .5) * 7, vy: d.y * k + Math.random() * 5, vz: d.z * k + (Math.random() - .5) * 7, g: 7, drag: 1.4, size: .05, r: c[0] * .7, gr: c[1] * .7, b: c[2] * .7, life: 1 + Math.random() }); } }
  leave() { if (this.can) { const i = this.can.i; this.cans[i].who = null; this.can = null; this.cdCan = 1.2; this.say({ a: 'c', i, on: 0 }); } }
  grind(dt, inp, P) {
    const R = this.on, L = this.rails[R.i], G = this.G; if (P.pos.distanceTo(R.at) > 1.2) { this.on = null; P.sliding = false; return false; }
    L.dir(R.s, a1).multiplyScalar(R.d); R.v += (25 * P.haste - R.v) * ease(1.1, dt) - a1.y * 16 * P.gk * dt; R.v = cl(R.v, 11, 38); R.s += R.d * R.v * dt; const end = !L.closed && (R.s <= 0 || R.s >= L.len); L.at(R.s, a2); P.pos.copy(a2); P.pos.y += .14; P.vel.copy(a1).multiplyScalar(R.v); R.at.copy(P.pos);
    P.t = (P.t || 0) + dt; P.eye += (P.K.eye * .86 - P.eye) * ease(14, dt); P.height = P.K.h; P.sliding = true; P.onGround = true; P.base = null; P.airTime = 0; P.jumpsLeft = P.airJumps; P.dashesLeft = P.airDashes; P.wall = P.climb = null; P.climbed = false; P.upY = null; R.t += dt; R.sp = (R.sp || 0) - dt;
    if (R.sp < 0) { R.sp = .02; G.fx.sparks(a2, a3.copy(a1).multiplyScalar(-.5).setY(.35), 2, 8); }
    const hook = inp.fire && !P.fireHeld && inp.canHook, off = inp.jumpP || inp.slide && !R.slide || hook || end; R.slide = inp.slide; if (!hook) P.fireHeld = inp.fire; if (!off) return true;
    this.on = null; this.cdRail = inp.jumpP ? .45 : .7; P.sliding = false; P.onGround = false; P.noSnap = .15; P.jumpBuf = 0; P.jumpCut = false; if (inp.jumpP || end) { P.vel.y = Math.max(P.vel.y, 0) + (end ? 6 : P.K.jump * 1.05); P.emit('jump'); } if (inp.slide) P.vel.y = Math.min(P.vel.y, -2); G.au.play('railOff'); return !hook;
  }
  // ── after you moved: what did you touch?
  post(dt, P, inp) {
    const G = this.G, p = P.pos, h = P.height, F = this.F, r = P.K.r, live = this.live, me = this.mp; this.use(dt, P);
    if (this.can || this.on) return;
    // rails: come down on one and you are on it
    if (this.cdRail <= 0 && !P.onGround && P.vel.y < 3.5 && P.hook.state !== 'on' && !P.mantle && !inp.slide) for (let i = 0; i < this.rails.length; i++) { const L = this.rails[i], n = L.near(p.x, p.y, p.z); if (n.d2 > 1.7) continue; L.at(n.s, a1); if (Math.hypot(p.x - a1.x, p.z - a1.z) > .85 || p.y - a1.y > .55 || p.y - a1.y < -.95) continue; L.dir(n.s, a2); const v = P.vel.dot(a2), f = P.forward(a3).dot(a2); this.on = { i, s: n.s, d: (Math.abs(v) > 3 ? v : f) < 0 ? -1 : 1, v: cl(Math.hypot(P.vel.x, P.vel.z), 14, 32), t: 0, at: a1.clone().setY(a1.y + .14), slide: inp.slide }; p.copy(this.on.at); if (P.wall) { P.wall = null; P.emit('wallEnd'); } G.au.play('railOn'); G.C.punch += 5; G.C.dipV -= 1.2; G.fx.sparks(a1, UP, 24, 8); return; }
    // cannons: step up to one and you are in it
    if (this.cdCan <= 0 && live && P.hook.state !== 'on') for (let i = 0; i < this.cans.length; i++) { const c = F.cannons[i].p; if (this.cans[i].who || this.cans[i].kick > .3 || p.y - c[1] > 2.6 || p.y - c[1] < -.6 || Math.hypot(p.x - c[0], p.z - c[2]) > 1.9) continue; this.can = { i, t: 0, at: p.clone() }; this.cans[i].who = 'me'; const y = this.cans[i].yaw0; P.yaw = y + cl(mix(0, P.yaw - y, 1), -1.1, 1.1); P.pitch = Math.max(P.pitch, .42); P.release(false); if (P.sliding) { P.sliding = false; P.emit('slideEnd'); } if (P.wall) { P.wall = null; P.emit('wallEnd'); } P.mantle = null; P.onGround = false; const d = P.forward(V()); P.pos.set(c[0], c[1] + 2.3, c[2]).addScaledVector(d, BORE); P.pos.y -= P.eye - .15; this.can.at.copy(P.pos); P.tp++; G.jumped(); G.au.play('load'); G.toast('SPACE  =  FIRE', 1800); this.say({ a: 'c', i, on: 1 }); return; }
    // the fans in the corners
    for (const f of F.fans) if (Math.hypot(p.x - f.p[0], p.z - f.p[2]) < f.r && p.y < f.top + 2 && P.hook.state !== 'on') { if (P.onGround && p.y < 3) { P.onGround = false; P.sliding = false; P.noSnap = .15; P.vel.y = Math.max(P.vel.y, 7); } if (!P.onGround) { const want = f.top - p.y > 3 ? 19 : (f.top - p.y) * 3; P.vel.y += (want - P.vel.y) * ease(3.2, dt); P.vel.y += 27 * P.gk * dt * .9; P.jumpCut = false; P.wallLock = Math.max(P.wallLock, .05); } }
    // the fast lane
    if (P.onGround) for (const s of F.strips) { const x = p.x - s.p[0], z = p.z - s.p[2]; if (Math.abs(p.y - s.p[1]) > .5 || Math.abs(x * s.dir[0] + z * s.dir[1]) > s.l / 2 || Math.abs(-x * s.dir[1] + z * s.dir[0]) > s.w / 2) continue; const v = P.vel.x * s.dir[0] + P.vel.z * s.dir[1]; if (v < 27) { if (v < 20) { G.au.play('boost'); G.C.punch += 12; } P.vel.x = s.dir[0] * 29; P.vel.z = s.dir[1] * 29; } }
    // trampolines, and the button's trampoline shoes
    const bounce = (lo, k) => { P.vel.y = cl(-this.vy * k + 5, lo, 34) * (inp.jump ? 1.12 : 1); P.onGround = false; P.sliding = false; P.noSnap = .2; P.jumpCut = false; P.jumpBuf = 0; P.coyote = 0; G.au.play('tBoing', P.vel.y / 24); G.C.punch += 5; };
    if (P.vel.y <= 2) F.tramps.forEach((c, i) => { if (Math.abs(p.x - c[0]) < 2.7 && Math.abs(p.z - c[2]) < 2.7 && p.y - c[1] < .62 && p.y - c[1] > -.3) { p.y = c[1] + .62; bounce(20, .92); this.trampT[i] = 1; G.fx.ring(a1.set(c[0], c[1] + .5, c[2]), UP, 3, 0x59d8ff, .4, .7); } });
    if (this.now === 'bounce' && P.onGround && this.vy < -3 && !P.base?.mv) bounce(13, .9);
    // pinball
    if (this.cdBump <= 0) F.bumpers.forEach((c, i) => { const x = p.x - c[0], z = p.z - c[2], L = Math.hypot(x, z) || 1; if (L > 1.95 + r || p.y - c[1] > 2.75) return; this.cdBump = .12; this.bumpT[i] = 1; const on = p.y - c[1] > 1.9; P.vel.set(x / L * 24, on ? 19 : 9.5, z / L * 24); P.onGround = P.sliding = false; P.noSnap = .2; P.jumpCut = false; if (P.hook.state === 'on') P.release(false); G.au.play('bumper'); G.C.shake += .35; G.C.punch += 8; G.fx.ring(a1.set(c[0], c[1] + 1.4, c[2]), UP, 3.6, 0x59d8ff, .35, .9); G.fx.sparks(a1, UP, 24, 10, null, false); });
    // the train does not stop
    if (this.cdHit <= 0) this.cars.forEach((m, i) => { if (this.cdHit > 0 || P.base?.mv === m) return; const c = Math.cos(m.yaw), s = Math.sin(m.yaw), dx = p.x - m.pos.x, dz = p.z - m.pos.z, x = dx * c - dz * s, z = dx * s + dz * c; if (Math.abs(x) > 1.9 + r || p.y > (i ? 2.4 : 2.9) || p.y + h < .2) return; if (i ? z > -4.3 || z < -4.9 - r || Math.abs(x) > 1.6 : z > -3.8 || z < -5.6 - r) return; this.cdHit = 1.2; a1.set(-s, 0, -c); P.release(false); P.mantle = null; P.onGround = P.sliding = false; P.noSnap = .3; P.jumpCut = false; P.vel.copy(a1).multiplyScalar(30).add(a2.set(c, 0, -s).multiplyScalar((x < 0 ? -1 : 1) * 13)); P.vel.y = 13; p.addScaledVector(a1, .5); G.au.play('trainHit'); G.C.shake += 1; G.fx.sparks(a2.copy(p).setY(p.y + 1), UP, 40, 14); this.hurt(45); });
    // wrecking balls
    if (this.cdBall <= 0) for (const m of this.balls) { const y = cl(m.pos.y, p.y + r, p.y + h - r); a1.set(p.x - m.pos.x, y - m.pos.y, p.z - m.pos.z); const L = a1.length(); if (L > 2.55 + r || P.hook.state === 'on' && P.hook.anchor === m.hang) continue; this.cdBall = .7; a1.divideScalar(L || 1); const sp = m.vel.length(); P.release(false); P.mantle = null; P.onGround = P.sliding = false; P.noSnap = .25; P.jumpCut = false; P.vel.copy(m.vel).multiplyScalar(1.15).addScaledVector(a1, 9); P.vel.y = Math.max(P.vel.y, 0) + 8; G.au.play('ballHit'); G.C.shake += .9; G.fx.sparks(a2.copy(m.pos).addScaledVector(a1, 2.3), a1, 36, 13); this.hurt(8 + Math.min(sp, 22) * 1.3); break; }
    if (!live) return;
    // the button
    const B = F.button; if (this.t - this.evT > REST && Math.hypot(p.x - B[0], p.z - B[2]) < 2.6 && p.y - B[1] < 1.4 && p.y > B[1] - .2) { const all = Object.keys(EVENTS).filter(e => e !== this.last), e = all[Math.floor(Math.random() * all.length)], m = { e, t0: +(this.t + .9).toFixed(2), s: Math.floor(Math.random() * 1e6) }; this.start(m); this.say({ a: 'e', ...m }); P.vel.y = 9; P.onGround = false; P.noSnap = .2; }
    // things to pick up
    F.picks.forEach((k, i) => { if (this.t - this.took[i] < PICKS[k.kind][3] || Math.hypot(p.x - k.p[0], p.z - k.p[2]) > 1.7 || p.y - k.p[1] > 2.6 || k.p[1] - p.y > 1.2) return; this.take(i); this.say({ a: 'p', i }); const [name, col, secs] = PICKS[k.kind]; this.buff[k.kind] = this.t + secs; G.call(name); G.au.play('prize'); G.C.punch += 4; if (k.kind === 'shield' && me) { me.shields++; G.au.play('shield'); } if (k.kind === 'wings') { this.fly = true; P.airJumps += 2; P.jumpsLeft += 2; } if (k.kind === 'shield' && !me) this.buff.shield = this.t + 3; });
    // hot floor
    if (this.now === 'lava' && P.onGround && p.y < .3 && !P.base?.mv) { P.vel.y = 12.5; P.onGround = P.sliding = false; P.noSnap = .2; P.jumpCut = false; this.hurt(9); G.au.play('hotFoot'); G.fx.sparks(p, UP, 20, 8); G.C.dipV += 2; }
  }
  use(dt, P) { // what you picked up runs out
    if (this.fly && !this.has('wings')) { this.fly = false; P.airJumps = Math.max(0, P.airJumps - 2); P.jumpsLeft = Math.min(P.jumpsLeft, P.airJumps); } if (this.has('ammo') && this.G.gun.mag < this.G.gun.cap && !this.G.gun.reload) this.G.gun.mag = this.G.gun.cap;
  }
  get mul() { return this.has('power') ? 2 : 1; }
  take(i) { this.took[i] = this.t; const k = this.F.picks[i], c = PICKS[k.kind][1], p = a1.set(...k.p); p.y += 2; this.G.fx.ring(p, UP, 2.4, c, .5, .9); this.G.fx.sparks(p, UP, 30, 8, null, false); this.G.au.playAt('prize', 1, p, this.G.cam, 40); }
  start(m) {
    this.ev = m; this.evT = m.t0; this.last = m.e; this.pushT = 1; const G = this.G, p = a1.set(...this.F.button); p.y += 1; G.au.playAt('bigButton', 1, p, G.cam, 260, .5); G.fx.ring(p, UP, 9, 0xff5040, .7, .9); this.confetti(p, UP, 60, 16); if (m.e === 'dark') G.au.playAt('powerDown', 1, p, G.cam, 400, .7);
    if (m.e === 'bombs') { let s = m.s % 2147483646 + 1; const R = () => (s = s * 16807 % 2147483647) / 2147483647; for (let i = 0; i < 26; i++) { const a = R() * TAU, r = Math.sqrt(R()) * 62, x = Math.cos(a) * r, z = Math.sin(a) * r; this.bombs.push({ t: m.t0 + .8 + i * .42, x, z, y: null, c: i % 5, up: 0 }); } } this.said = null;
  }
  shot(b) { // one of my bullets hit something that goes off
    if (b.bar !== undefined && this.live) this.bang(b.bar, true);
  }
  blown(p, R) { if (!this.live) return; this.F.barrels.forEach((q, i) => { if (!this.bars[i].off && Math.hypot(q[0] - p.x, q[1] + 1 - p.y, q[2] - p.z) < R + .6) this.fuses(i, .12 + Math.random() * .16); }); }
  fuses(i, t) { (this.lit ||= new Map()).set(i, this.t + t); }
  bang(i, mine) {
    const b = this.bars[i]; if (!b || b.off) return; b.off = true; this.gone[i] = this.t; const G = this.G, p = V(...this.F.barrels[i]); p.y += 1; this.view?.barrel(i, false); this.confetti(p, UP, 12, 9); if (mine) this.say({ a: 'b', i }); const M = this.mp;
    if (!mine) { return; } if (M) { M.blast(p, TNT, 62, null, { big: true }); return; }
    G.fx.ring(p, UP, TNT, 0xffb060, .45, .8); G.rockets.burst(p, TNT); G.builds?.blown(p, TNT, 160); G.au.playAt('boom', 1.5, p, G.cam, 120); for (const t of G.targets.list) if (t.state === 'live') { a2.copy(t.pos).setY(t.pos.y + 1.2).sub(p); const L = a2.length(); if (L < TNT + .5) G.targets.damage(t, 'body', t.pos.clone().setY(t.pos.y + 1.2), a2.divideScalar(L || 1).setY(.5).clone(), 90) && G.downed(t.pos, UP, false); } const P = G.P; a2.copy(P.pos).setY(P.pos.y + 1).sub(p); const L = a2.length(); if (L < TNT) { P.vel.addScaledVector(a2.divideScalar(L || 1), 20 * (1 - .5 * L / TNT)); P.vel.y = Math.max(P.vel.y, 0) + 5; P.onGround = false; P.noSnap = .2; } this.blown(p, TNT);
  }
  glass(box) { const i = this.L.boxes.indexOf(box); if (i >= 0 && this.mp) this.say({ a: 'g', i }); }
  // ── what the others did
  got(r, d) {
    const ok = (i, L) => Number.isInteger(i) && i >= 0 && i < L.length; if (d.a === 't' && Number.isFinite(d.t)) { if (r.id === this.mp?.net.hostId) this.zero = performance.now() / 1000 - cl(d.t, 0, 7200); }
    if (d.a === 'b' && ok(d.i, this.bars)) this.bang(d.i, false); if (d.a === 'p' && ok(d.i, this.took)) this.take(d.i);
    if (d.a === 'c' && ok(d.i, this.cans) && this.can?.i !== d.i) this.cans[d.i].who = d.on ? r : null;
    if (d.a === 'f' && ok(d.i, this.cans) && Number.isFinite(d.y) && Number.isFinite(d.p)) { const c = this.cans[d.i]; c.yaw = d.y; c.pitch = d.p; const k = Math.cos(d.p); this.shoot(d.i, V(-Math.sin(d.y) * k, Math.sin(d.p), -Math.cos(d.y) * k)); }
    if (d.a === 'e' && Object.hasOwn(EVENTS, d.e) && Number.isFinite(d.t0) && Math.abs(d.t0 - this.t) < 4 && (this.t - this.evT > REST - 3 || d.t0 < this.evT)) { this.bombs = []; this.start({ e: d.e, t0: d.t0, s: Math.abs(d.s | 0) }); }
    if (d.a === 'g' && ok(d.i, this.L.boxes)) { const b = this.L.boxes[d.i]; if (b.glass && !b.off) { b.off = true; this.G.shatter(b, V(...b.pos), V(0, -2, 0)); } }
  }
  begin() { this.reset(); this.zero = performance.now() / 1000; }
  // ── every picture
  frame(dt, back, paused) { // back: how far the picture lags behind the last step of the game
    const G = this.G, M = this.mp, P = G.P; if (M) { if (M.down || !M.level) { this.t = this.clock(); this.place(dt); } if (M.host && (this.sent -= dt) < 0) { this.sent = 3; this.say({ a: 't', t: +this.clock().toFixed(3) }); } if (this.can && (M.down || !M.fighting && M.S.phase !== 'over')) this.leave(); if (M.down) { this.on = null; this.can = null; } }
    const e = this.now; if (e && this.said !== this.ev) { this.said = this.ev; G.call(EVENTS[e][0]); G.au.play('fanfare'); } for (const c of this.cans) if (c.who?.av) { if (c.who.dead) c.who = null; else { c.yaw = mix(c.yaw, c.who.av.yaw, ease(14, dt)); c.pitch += (cl(c.who.av.pitch, -.12, 1.32) - c.pitch) * ease(14, dt); } }
    if (this.lit) for (const [i, t] of this.lit) if (this.t > t) { this.lit.delete(i); this.bang(i, true); }
    this.gone.forEach((t, i) => { if (this.bars[i].off && this.t - t > BACK) { const q = this.F.barrels[i]; if (Math.hypot(P.pos.x - q[0], P.pos.z - q[2]) < 1.8) return; this.bars[i].off = false; this.view?.barrel(i, true); } });
    this.bombs = this.bombs.filter(b => { if (b.y === null) { const h = this.W.ray(V(b.x, 50, b.z), V(0, -1, 0), 60, { glass: false }); b.y = h ? h.p.y : 0; } const left = b.t - this.t; if (left > 0) return true; const p = a1.set(b.x, b.y + .4, b.z); this.burst(p.clone(), b.c); return false; });
    this.dim += ((e === 'dark' ? .045 : 1) - this.dim) * ease(e === 'dark' ? 9 : 3, dt); this.pushT = Math.max(0, this.pushT - dt * 1.6); this.view?.update(dt, this.t - back, paused);
    // the whistle before the train comes by
    { const L = this.line, n = L.near(G.cam.position.x, 1, G.cam.position.z), lead = L.wrap(n.s - this.t * this.F.train.v), d = Math.sqrt(n.d2); if (d < 26 && lead < 34 && lead > 20 && this.t > this.whistle) { this.whistle = this.t + 9; G.au.playAt('trainWhistle', 1, this.cars[0].pos, G.cam, 110, .12); } }
  }
  burst(p, c) { // a firework comes down
    const G = this.G, R = 6, C = [[5, .6, .4], [5, 3, .5], [.6, 3, 5], [.8, 4.5, 1.2], [4, 1, 5]][c]; G.view.flash(p, 4); G.fx.ring(p, UP, R, 0xffd090, .5, .8); G.au.playAt('boom', 1.1, p, G.cam, 130); for (let i = 0; i < 70; i++) { const a = Math.random() * TAU, u = Math.random() * 1.1 - .1, s = 8 + Math.random() * 12, k = Math.sqrt(1 - Math.min(u * u, 1)); G.fx.glow.add({ x: p.x, y: p.y, z: p.z, vx: Math.cos(a) * k * s, vy: u * s + 4, vz: Math.sin(a) * k * s, g: 9, drag: 1.6, st: .05, size: .05, r: C[0], gr: C[1], b: C[2], life: .7 + Math.random() * .7 }); }
    const P = G.P; if (this.mp?.down) return; const d = a2.copy(P.pos).setY(P.pos.y + 1.2).sub(p), L = d.length(); if (L > R + .5) return; const k = 1 - .6 * L / R; P.vel.addScaledVector(d.divideScalar(L || 1), 16 * k); P.vel.y = Math.max(P.vel.y, 0) + 5; P.onGround = false; P.noSnap = .2; if (this.on) this.on = null; this.hurt(34 * k);
  }
}
