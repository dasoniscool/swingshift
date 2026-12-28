// How a soldier moves in Free For All: heavy feet, no speed out of nothing. Collisions and climbing over things come from Player, everything else is its own.
// Real metres and seconds, made bigger by BIG because every body in this game is.
import { Vector3 } from 'three'; import { Player, T } from './player.js'; import { BIG } from './size.js';
export const REAL = { walk: 4.83, sprint: 7.24, crouch: 2.1, aim: .42, side: .8, back: .7, g: 20.32, rise: .99, /* seconds */ wind: 4, rest: 3, slide: .78, slideRest: .55, push: 1.22, run: 6.3, runT: 1.6, off: 4.2 };
const cl = (x, a, b) => Math.min(Math.max(x, a), b), v1 = new Vector3(), v2 = new Vector3(), v3 = new Vector3(), S = BIG;
export class Soldier extends Player {
  constructor(world, emit) { super(world, emit); this.fit(); }
  fit() { const R = REAL; this.K = { ...T, run: R.walk * S, g: R.g * S, jump: Math.sqrt(2 * R.g * R.rise) * S, h: 1.8 * S, hs: 1.18 * S, eye: 1.62 * S, eyeS: 1.02 * S, step: .5, max: 40 }; this.airJumps = this.airDashes = 0; this.height = this.K.h; this.eye = this.K.eye; }
  spawn(p, yaw) { super.spawn(p, yaw); this.sprinting = false; this.wind = REAL.wind; this.windT = 0; this.spent = false; this.low = false; this.slT = 0; this.slCd = 0; this.ran = null; this.runLeft = REAL.runT; this.landT = 9; this.cap = 0; }
  tune() { this.fit(); }
  // what you may do with your hands: main.js and the guns ask
  get steady() { return !this.sprinting && !this.mantle; }
  // inp: x, z, jump, jumpP, slide (crouch held), crouchP (just pressed), sprint, ads
  step(dt, inp) {
    this.t = (this.t || 0) + dt; this.jumpBuf -= dt; this.coyote -= dt; this.slCd -= dt; this.landT += dt; if (inp.jumpP) this.jumpBuf = .10;
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw), w = this.wish.set(inp.x * c - inp.z * s, 0, -inp.x * s - inp.z * c); if (w.lengthSq() > 1) w.normalize();
    if (this.mantle) { this.stepMantle(dt); if (!this.mantle) this.hold(REAL.walk * S); return; }
    // sprinting: forwards only, a few seconds, then a breather. It comes back while you do anything else
    const fwd = inp.z > .5, can = fwd && inp.sprint && !inp.ads && !inp.slide && !this.sliding && !this.spent;
    if (this.onGround) { if (can && !this.sprinting) this.emit('sprint'); this.sprinting = can; } else if (!fwd || inp.ads) this.sprinting = false;
    if (this.sprinting && this.onGround) { this.wind = Math.max(0, this.wind - dt); this.windT = 0; if (!this.wind) { this.spent = true; this.emit('winded'); } } else if ((this.windT += dt) > .5) { this.wind = Math.min(REAL.wind, this.wind + dt * REAL.wind / REAL.rest); if (this.wind > REAL.wind * .5) this.spent = false; }
    this.onGround ? this.ground(dt, inp) : this.wall ? this.along(dt, inp) : this.air(dt, inp);
    this.leap(inp);
    // the body: low while crouching or sliding, up again as soon as there is room
    const want = inp.slide || this.sliding ? this.K.hs : this.K.h; if (want < this.height) this.height = want; else if (want > this.height && this.world.free(this.pos, this.K.r - .02, this.K.h)) this.height = this.K.h;
    this.low = this.height < this.K.h; this.eye += ((this.low ? this.K.eyeS : this.K.eye) - this.eye) * (1 - Math.exp(-(this.sliding ? 18 : 12) * dt));
    const was = this.onGround, vy = this.vel.y; this.move(dt, { ...inp, slide: false }); if (this.onGround) { this.runLeft = REAL.runT; this.ran = null; this.airTime = 0; if (!was) { this.landT = 0; this.hold(REAL.sprint * S); const f = -vy / S; if (f > 7) this.hold(REAL.sprint * S * cl(1.25 - f * .055, .35, 1)); /* a hard landing costs speed */ } } else this.airTime += dt;
    this.seek(dt, inp);
  }
  hold(top) { const v = this.speed; if (v > top) { this.vel.x *= top / v; this.vel.z *= top / v; } }
  top(inp) { // metres a second, for the way you are going
    const R = REAL; if (this.sprinting) return R.sprint * S * (inp.x ? .97 : 1); const n = Math.hypot(inp.x, inp.z) || 1, z = inp.z / n, k = z >= 0 ? R.side + (1 - R.side) * z : R.side + (R.back - R.side) * -z; return (this.low ? R.crouch : R.walk) * S * k * (inp.ads ? this.low ? .8 : R.aim : 1);
  }
  ground(dt, inp) {
    const v = this.vel, w = this.wish, n = this.groundN;
    if (inp.crouchP && !this.sliding && this.slCd <= 0 && this.speed > REAL.sprint * S * .8) { this.sliding = true; this.slT = 0; this.slD = v3.clone().set(v.x, 0, v.z).normalize(); this.sprinting = false; this.emit('slide', this.speed); }
    if (this.sliding) {
      this.slT += dt; const u = this.slT / REAL.slide, sp = REAL.sprint * S * (u < .12 ? 1 + (REAL.push - 1) * u / .12 : REAL.push - (REAL.push - .38) * ((u - .12) / .88) ** 1.5); // a push, then it runs out
      if (w.lengthSq() > .01) this.slD.addScaledVector(w, 1.1 * dt).normalize(); v.x = this.slD.x * sp; v.z = this.slD.z * sp; if (u >= 1 || this.hitWall?.into > 3) { this.sliding = false; this.slCd = REAL.slideRest; this.emit('slideEnd'); }
    } else {
      const m = this.top(inp), tx = w.x * m - v.x, tz = w.z * m - v.z, d = Math.hypot(tx, tz), rate = (w.lengthSq() < .01 ? 52 : this.speed > m ? 40 : 46) * S * dt * (this.landT < .15 ? .6 : 1); if (d <= rate) { v.x += tx; v.z += tz; } else { v.x += tx / d * rate; v.z += tz / d * rate; }
      this.stride += this.speed * dt; if (this.stride > (this.sprinting ? 2.05 : this.low ? 1.35 : 1.55) * S && this.speed > 1) { this.stride = 0; this.emit('step', this.sprinting ? 2 : this.low ? 0 : 1); }
    }
    v.y = -(v.x * n.x + v.z * n.z) / n.y;
  }
  air(dt, inp) { // you can bend a jump a little. You never land faster than you left
    if (this.sliding) { this.sliding = false; this.slCd = REAL.slideRest; this.emit('slideEnd'); } const v = this.vel, w = this.wish; v.y = Math.max(v.y - this.K.g * dt, -60);
    if (w.lengthSq() > .01) { const top = Math.max(this.cap, REAL.walk * S * .6); v.x += w.x * 9 * S * dt; v.z += w.z * 9 * S * dt; this.hold(top); }
  }
  leap(inp) {
    if (this.jumpBuf <= 0) return; const v = this.vel, half = this.K.g / 240; /* this step moves at full speed for its whole length: half a step of gravity off makes the curve exact, or a jump would go too high */
    if (this.wall) { const n = this.wall.n; v.addScaledVector(n, REAL.off * S - v.dot(n)); v.y = this.K.jump * .82 - half; this.wall = null; this.wallLock = .3; this.jumpBuf = 0; this.cap = Math.max(this.speed, REAL.walk * S); this.hold(this.cap = Math.min(this.cap, REAL.sprint * S)); this.emit('wallJump', n); return; }
    if (!this.onGround && this.coyote <= 0 || this.low && !this.sliding && !this.world.free(this.pos, this.K.r - .02, this.K.h)) return;
    if (this.sliding) { this.sliding = false; this.slCd = REAL.slideRest; this.emit('slideEnd'); } this.hold(REAL.sprint * S); this.cap = this.speed; v.y = this.K.jump - half; this.onGround = false; this.coyote = 0; this.jumpBuf = 0; this.noSnap = .12; this.emit('jump');
  }
  // along a wall: calm, a second and a half in all until you land, sinking at the end, never faster than you came
  seek(dt, inp) {
    this.wallLock -= dt; let best = null, box = null; if (!this.onGround && !this.mantle && this.wallLock <= 0 && this.runLeft > 0 && inp.z > .5 && !inp.slide && this.airTime > .08) { const p = v1.copy(this.pos); p.y += .3; this.world.contacts(p, this.K.r + .16, this.K.h - .5, (c, b) => { if (!b.glass && !b.noWall && Math.abs(c.n.y) < .2 && b.h.y > 1 && (!best || c.depth > best.depth)) { best = c; box = b; } }); }
    if (best) {
      const n = best.n.setY(0).normalize(), v = this.vel, tx = -n.z, tz = n.x, al = v.x * tx + v.z * tz, sg = Math.sign(al) || 1, face = (-Math.sin(this.yaw) * tx - Math.cos(this.yaw) * tz) * sg, foot = this.world.ray(v2.copy(this.pos).setY(this.pos.y + .1), v3.set(0, -1, 0), .7);
      if (!foot && face > .45 && (this.wall || Math.abs(al) > REAL.walk * S * .75 && !(this.ran && this.ran.box === box))) { if (!this.wall) { this.wallT = 0; v.y = cl(v.y, -1, 2.6 * S); this.emit('wall', n.clone()); } this.wall = { n: n.clone(), d: n.dot(this.pos), box, sg }; return; }
    }
    if (this.wall) { this.ran = this.wall; this.wall = null; this.cap = Math.min(this.speed, REAL.sprint * S); this.emit('wallEnd'); }
  }
  along(dt) {
    const W = this.wall, n = W.n, v = this.vel, tx = -n.z * W.sg, tz = n.x * W.sg; this.wallT += dt; this.runLeft -= dt; const cur = v.x * tx + v.z * tz, want = REAL.run * S, sp = cur + cl(want - cur, -14 * dt, 8 * dt), u = 1 - this.runLeft / REAL.runT;
    v.x = tx * sp - n.x * 1.2; v.z = tz * sp - n.z * 1.2; const sink = u < .45 ? 0 : -(((u - .45) / .55) ** 1.6) * 3.2 * S; v.y += (sink - v.y) * (1 - Math.exp(-7 * dt));
  }
}
