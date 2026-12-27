// Cars you can drive (prop hunt). Four wheels feel for the ground, the body is a handful of balls. With enough speed a car goes up walls, over the edge and onto the roof.
// No drawing in here: the checks run it without a browser. Its own space: the middle of the car at 0 on the ground, looking along +z.
import { Vector3, Quaternion, MathUtils } from 'three';
const V = (x = 0, y = 0, z = 0) => new Vector3(x, y, z), cl = MathUtils.clamp, UP = V(0, 1, 0), a1 = V(), a2 = V(), a3 = V(), dn = V(), n1 = V(), qd = new Quaternion(), ease = (k, h) => 1 - Math.exp(-k * h);
// top speed, with boost, how hard it pulls, how fast it turns
export const CARS = { sedan: [25, 43, 30, 2.6], hatch: [26, 45, 34, 2.9], pickup: [25, 43, 31, 2.5], van: [23, 40, 28, 2.4], monster: [27, 48, 40, 2.5], bus: [22, 38, 26, 1.7], rv: [21, 36, 25, 1.9], foodtruck: [21, 37, 26, 2.1], truck: [21, 37, 26, 1.9], semi: [23, 42, 30, 2.0], forklift: [17, 30, 34, 3.6], car: [25, 43, 30, 2.6], taxi: [26, 45, 32, 2.6] };
export const drives = n => n.includes('.') && Object.hasOwn(CARS, n.split('.')[0]);
export const BOOST = { burn: 2.6, fill: 3.6, wait: .7 }, HIGH = 40; // seconds of boost, seconds to fill it up again; walls higher than this are the end of the map and cannot be climbed

export class Drive {
  // d: [x0, 0, z0, x1, height, z1]; soft(box): something light that a car simply knocks away; hit(box, v): that happened
  constructor(W, kind, d, pos, q, { box = null, soft = () => false, hit = () => {}, emit = () => {} } = {}) {
    Object.assign(this, { W, kind, box, soft, hit, emit }); this.S = CARS[kind] || CARS.car; this.w = d[3] - d[0]; this.h = d[4]; this.l = d[5] - d[2]; this.pos = pos.clone(); this.q = q.clone(); this.vel = V(); this.ground = false; this.off = 0; this.fuel = 1; this.rest = 0; this.boost = false; this.steer = 0; this.sp = 0; this.F = V(); this.U = V(); this.R = V(); this.N = V(0, 1, 0); this.climb = 0; this.crashT = 0; this.slide = 0; this.air = 0; this.stuck = 0; this.belly = 0; this.axes();
    const lift = this.lift = Math.min(.42, this.h * .16), r = this.r = Math.min(this.w * .5, (this.h - lift) * .5, 1.5), nx = this.w > r * 2.15 ? 2 : 1, ny = Math.max(1, Math.round((this.h - lift) / (r * 2))), nz = Math.max(2, Math.ceil(this.l / (r * 1.5))); this.balls = [];
    const at = (n, i, a, b) => n < 2 ? (a + b) / 2 : a + (b - a) * i / (n - 1); for (let x = 0; x < nx; x++) for (let y = 0; y < ny; y++) for (let z = 0; z < nz; z++) this.balls.push([at(nx, x, -this.w / 2 + r, this.w / 2 - r), at(ny, y, lift + r, this.h - r), at(nz, z, -this.l / 2 + r, this.l / 2 - r)]);
    this.lim = null; this.wx = this.w * .4; this.wz = this.l * .33; this.h0 = Math.min(1.25, this.h * .5); this.wheels = [[-1, 1], [1, 1], [-1, -1], [1, -1]].map(([x, z]) => ({ x: x * this.wx, z: z * this.wz, on: false, p: V(), n: V() }));
  }
  axes() { this.F.set(0, 0, 1).applyQuaternion(this.q); this.U.set(0, 1, 0).applyQuaternion(this.q); this.R.crossVectors(this.U, this.F); }
  get yaw() { return Math.hypot(this.F.x, this.F.z) > .25 ? this.head = Math.atan2(this.F.x, this.F.z) : this.head ?? 0; }
  at(x, y, z, o = V()) { return o.copy(this.pos).addScaledVector(this.R, x).addScaledVector(this.U, y).addScaledVector(this.F, z); }
  turn(axis, a) { qd.setFromAxisAngle(axis, a); this.q.premultiply(qd).normalize(); this.axes(); }
  ray(o, d, max) { const h = this.W.ray(o, d, max, { skip: this.box }); return h && h.box.prop && this.soft(h.box) ? this.W.ray(o, d, max, { props: false }) : h; }
  step(dt, inp) { const n = cl(Math.ceil(this.vel.length() * dt / (this.r * .5)), 1, 6); this.crashT -= dt; for (let i = 0; i < n; i++) this.sub(dt / n, inp, i === 0 && inp.jumpP); this.sp = this.vel.dot(this.F); const p = this.pos, v = this.vel, L = this.lim; if (L) { for (const [k, m] of [['x', L[0]], ['z', L[1]]]) if (Math.abs(p[k]) > m - 1) { p[k] = Math.sign(p[k]) * (m - 1); if (v[k] * p[k] > 0) v[k] *= -.3; } if (p.y > 36 && v.y > 0) v.y *= .9; } }
  sub(h, inp, hop) {
    const v = this.vel, [top, fast, pull, bend] = this.S, gas = cl(inp.z || 0, -1, 1), { F, U, R } = this, up0 = U.y; this.off -= h;
    // boost: a tank that fills itself
    const was = this.boost; this.boost = !!inp.sprint && this.fuel > 0 && gas >= 0 && (was || this.fuel > .12); if (this.boost) { this.fuel = Math.max(0, this.fuel - h / BOOST.burn); this.rest = BOOST.wait; if (!was) this.emit('boost'); } else if ((this.rest -= h) < 0) this.fuel = Math.min(1, this.fuel + h / BOOST.fill);
    this.steer += (cl(inp.x || 0, -1, 1) - this.steer) * ease(9, h);
    // ── what is under the wheels
    dn.copy(U).negate(); const reach = this.h0 + (this.ground ? .75 : .10); let on = 0, gap = 0, front = 0, back = 0; n1.set(0, 0, 0);
    if (this.off <= 0) for (const w of this.wheels) { const g = this.ray(this.at(w.x, this.h0, w.z, a1), dn, reach); w.on = !!g && g.n.dot(U) > .25 && g.n.y > -.35 && !(g.box.max.y > HIGH && !g.box.prop); if (!w.on) continue; w.p.copy(g.p); w.n.copy(g.n); on++; gap += g.t - this.h0; n1.add(g.n); w.z > 0 ? front++ : back++; } else for (const w of this.wheels) w.on = false;
    const landed = !this.ground, vu = v.dot(U); this.ground = on >= 2 || on === 1 && this.ground || this.climb > 0;
    if (this.ground && !on) this.N.copy(U); else if (this.ground) {
      gap /= on; const W4 = this.wheels; if (on === 4) { a1.subVectors(W4[1].p, W4[2].p); a2.subVectors(W4[0].p, W4[3].p); a3.crossVectors(a1, a2).normalize(); if (a3.dot(U) < 0) a3.negate(); n1.copy(a3); } n1.normalize(); this.N.copy(n1);
      if (landed) { if (vu < -7) { this.emit('land', -vu); } this.air = 0; }
      const steep = U.y < .6, edge = steep && !front && back && this.climb < -.06; // the front wheels are over the top of a wall
      if (edge) this.turn(R, Math.max(Math.abs(v.dot(F)), 9) / (this.l * .42) * h); else if (this.climb <= 0) { a1.copy(U).lerp(n1, ease(15, h)).normalize(); qd.setFromUnitVectors(U, a1); this.q.premultiply(qd).normalize(); this.axes(); }
      this.pos.addScaledVector(U, gap < 0 ? -gap * ease(30, h) : -Math.min(gap, 9 * h)); // sit on the wheels
      if (edge) { this.edge = .5; this.wn = (this.wn || V()).copy(n1); }
    } else { this.air += h; }
    this.edge = (this.edge || 0) - h;
    // ── speed, split along the car and across it
    const yawV = this.ground ? this.steer * cl(v.dot(F) / 7, -1, 1) * bend * (1 - .32 * cl((Math.abs(v.dot(F)) - top * .6) / fast, 0, 1)) : this.steer * 1.7; if (yawV) this.turn(this.ground ? U : UP, -yawV * h);
    let s = v.dot(F), l = v.dot(R), u = v.dot(U);
    if (this.ground) {
      if (!landed && this.climb > -.35 && Math.abs(s) > 5) s = Math.sign(s) * Math.hypot(s, u); // the bend from the floor to the wall costs no speed
      const most = this.boost ? fast : top, k = this.boost ? 1.8 : 1; if (this.boost) s += (s < most ? pull * k : 0) * h; else if (gas > 0) s = s < 0 ? Math.min(0, s + 62 * h) || s + 62 * h : s < top ? Math.min(top, s + pull * gas * h) : s; else if (gas < 0) s = s > 0 ? Math.max(-1, s - 58 * h) : Math.max(-top * .5, s - pull * .8 * h); else s *= Math.exp(-(Math.abs(s) < 3 ? 5 : .9) * h); if (s > most) s += (most - s) * ease(1.6, h);
      const drift = this.boost || gas < 0 && s > 6; l *= Math.exp(-(drift ? 3.2 : 8) * h); this.slide = Math.abs(l); if (u < 0 || !hop && this.off <= 0) u = 0; v.set(0, 0, 0).addScaledVector(F, s).addScaledVector(R, l).addScaledVector(U, u);
      // gravity along the slope: little of it while the engine pulls you up at speed, all of it when you hang there without
      const push = gas > 0 || this.boost, hold = this.N.y > .8 ? .5 : push && Math.abs(s) > 3 ? .22 : 1; a1.set(0, -27, 0); a1.addScaledVector(this.N, -a1.dot(this.N)); v.addScaledVector(a1, h * hold); if (this.N.y > .97 && !gas && !this.boost && Math.abs(s) < .25 && l * l < .04) v.set(0, 0, 0);
      if (this.N.y < .45 && v.length() < 5 && !(this.climb > 0)) { v.addScaledVector(this.N, 3.5); this.ground = false; this.off = .45; } // too slow for a wall: it lets go
      if (hop) { v.addScaledVector(this.N, Math.max(10.5, Math.sqrt(54 * (this.h * 1.1 + .5)))); /* always enough to land on another one like it */ if (this.N.y < .5) v.y += 5; this.ground = false; this.off = .16; this.emit('hop'); }
    } else {
      this.slide = 0; v.y -= 27 * h; if (this.belly > 0 && gas && Math.abs(v.dot(F)) < 11) v.addScaledVector(F, gas * pull * .9 * h); /* sitting on something with the wheels in the air: it scrapes along */ this.belly -= h; if (this.boost) v.addScaledVector(F, 16 * h); const m = this.edge > 0; if (m && this.wn) { const o = -v.dot(this.wn); if (o < 8) v.addScaledVector(this.wn, -Math.min(8 - o, 70 * h)); if (v.y > 11) v.y -= (v.y - 11) * ease(12, h); } /* over the edge and onto the roof, not up into the sky */
      a1.copy(U).lerp(UP, ease(m ? 6 : 2.4, h)); if (a1.lengthSq() < .02) a1.copy(R); a1.normalize(); qd.setFromUnitVectors(U, a1); this.q.premultiply(qd).normalize(); this.axes(); const w = v.length(); if (w > 60) v.multiplyScalar(60 / w);
    }
    // ── a wall in front: with enough speed the nose goes up
    this.climb -= h; s = v.dot(F); const pitch = D => { const a = -Math.max(s, 9) / (D * .62) * h; qd.setFromAxisAngle(R, a); v.applyQuaternion(qd); this.turn(R, a); };
    if (this.climb > 0 && this.off <= 0) { // on the way up: go on until the wheels are on it, as long as it is there
      a2.copy(this.wall).negate(); const g = U.dot(this.wall) < .93 && s > 4 && this.ray(this.at(0, this.lift + this.r * .8, 0, a1), a2, this.l * .5 + 2); if (g && g.n.dot(this.wall) > .8) { this.climb = .14; pitch(this.l * .5 + .7); } else this.climb = 0;
    } else if (s > 7 && (gas > 0 || this.boost) && this.off <= 0) {
      const D = this.l * .5 + .7 + s * .02; for (const x of [-.5, .5]) { const g = this.ray(this.at(this.w * .6 * x, this.lift + this.r * .8, 0, a1), F, D); if (!g || g.n.dot(F) > -.5 || g.n.y < -.25 || g.box.max.y > HIGH && !g.box.prop || g.box.noClimb || !this.tall(g)) continue; this.wall = (this.wall || V()).copy(g.n); this.climb = .14; pitch(D); break; }
    }
    // ── move, then out of whatever the balls are in
    this.pos.addScaledVector(v, h); let bump = 0; const me = this.W.me, r = this.r, p0 = this.pos, m = this.l * .5 + 1.6, L = this.W.near(p0.x - m, p0.x + m, p0.z - m, p0.z + m).filter(b => b.max.x > p0.x - m && b.min.x < p0.x + m && b.max.z > p0.z - m && b.min.z < p0.z + m && b.max.y > p0.y - m && b.min.y < p0.y + m + this.h); for (const b of this.balls) { this.at(b[0], b[1], b[2], a1); a1.y -= r; this.W.contacts(a1, r, 2 * r, (c, box) => { if (c.depth <= 0) return; if (box === this.box) return; if (box.prop && this.soft(box)) { this.hit(box, v); return; } const n = c.n; if (n.dot(this.U) > .7) this.belly = .12; this.pos.addScaledVector(n, Math.min(c.depth, .6)); a1.addScaledVector(n, Math.min(c.depth, .6)); const into = v.dot(n); if (into >= 0) return;
      if (this.climb > -.3 && this.wall && n.dot(this.wall) > .7) { const w = v.length(); v.addScaledVector(n, -into); const w2 = v.length(); if (w2 > .5) v.multiplyScalar(w * .995 / w2); return; } // it is turning up along this wall
      bump = Math.max(bump, -into); v.addScaledVector(n, -into * (Math.abs(n.y) < .5 && -into > 12 ? 1.28 : 1)); if (Math.abs(n.dot(this.R)) > .3 && Math.abs(n.y) < .4 && b[2] > 0) this.turn(this.U, cl(a2.crossVectors(this.F, n).dot(this.U), -1, 1) * cl(-into * .10, 0, 1.2) * h * 6); /* the nose slides along instead of getting stuck */
    }, L); }
    this.W.me = me; if (bump > 9 && this.crashT <= 0) { this.crashT = .35; this.emit('crash', bump, U.y); }
    // lying on its side or wedged in somewhere: put it back on its wheels
    if (!this.ground && v.length() < 1.6) { this.stuck += h; if (this.stuck > .7 || hop) { a1.copy(U).lerp(UP, ease(8, h)).normalize(); qd.setFromUnitVectors(U, a1); this.q.premultiply(qd).normalize(); this.axes(); if (hop) { v.y = 8; this.off = .2; } } } else this.stuck = 0;
  }
  // is it a real wall, or only a kerb that the wheels roll over anyway?
  tall(g) { a2.copy(g.p).addScaledVector(g.n, -.12); a2.y += .0; const b = g.box; return b.field || !b.max ? true : b.max.y - this.pos.y > .9 || this.U.y < .7; }
}
