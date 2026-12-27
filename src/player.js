// First-person parkour controller + grappling hook. Pure logic; talks to the game through emit(name, data).
import { Vector3 } from 'three';
import { crossing, turn, portalRay, fit } from './portals.js'; import { BIG } from './size.js';

export const T = {
  run: 10.5, groundAcc: 85, groundStop: 60, airAcc: 34, g: 27, jump: 10.6, r: .46, h: 1.8 * BIG, hs: .98, eye: 1.62 * BIG, eyeS: .8, // a slide still fits under everything it used to
 
  slideBoost: 4.5, slideMax: 17, slideFric: 3.2,
  wallJumpUp: 10.4, wallJumpOut: 11.6, wallJumpFwd: 3, wallSpeed: 13, climbT: .42, climbV: 7.8, wallUp: 11.9, range: 48, hookSpeed: 150, max: 46, reel: 1, slideJump: 1,
};
export const JET = { up: 15, push: 75, burn: 1.4, rest: .5, cool: 2.6, over: 3.5 }; // the jetpack: how fast it lifts, how hard it pushes to get there; seconds of thrust until it overheats, seconds before it starts to cool, seconds to cool all the way, the same once it has overheated (it does nothing until then)
const UP = new Vector3(0, 1, 0), clamp = (x, a, b) => Math.min(Math.max(x, a), b);
const v1 = new Vector3(), v2 = new Vector3(), v3 = new Vector3();

export class Player {
  constructor(world, emit = () => {}) {
    this.world = world; this.emit = emit; this.K = { ...T }; this.airJumps = 0; this.airDashes = 0; this.slow = this.gk = this.haste = 1; this.base = null;
    this.pos = new Vector3(); this.vel = new Vector3(); this.wish = new Vector3();
    this.hook = { state: 'idle', pos: new Vector3(), from: new Vector3(), target: new Vector3(), n: new Vector3(0, 1, 0), t: 0, len: 0, anchor: null };
    this.spawn(new Vector3(), 0);
  }
  spawn(p, yaw) {
    this.pos.copy(p); this.vel.set(0, 0, 0); this.yaw = yaw; this.pitch = 0;
    this.height = this.K.h; this.eye = this.K.eye; this.onGround = false; this.groundN = new Vector3(0, 1, 0);
    this.sliding = false; this.slideCd = 0; this.coyote = 0; this.jumpBuf = 0; this.airTime = 0;
    this.wall = null; this.wallT = 0; this.wallLock = 0; this.wallCoyote = 0; this.lastWall = null; this.sameWall = 0; this.climb = null; this.climbed = false; this.upY = null;
    this.mantle = null; this.jumpCut = false; this.hook.state = 'idle'; this.stride = 0; this.reeling = false; this.fireHeld = false; this.fast = 0; this.fastT = 0; this.jumpsLeft = this.airJumps; this.dashesLeft = this.airDashes; this.slideHeld = false; this.float = 0; this.jet = false; this.jetT = 0; this.heat = 0; this.over = false; this.restT = 0; this.tp = this.tp || 0; this.slow = this.gk = this.haste = 1; this.base = null;
  }
  // the jetpack stops lifting a little above the highest thing in the level, or nobody would ever come down
  get lid() { return this.world.lid ??= Math.max(...this.world.solids.map(b => b.c.y + b.h.y)) + 14; }
  // body changes from power cards
  tune(b) { this.hook.cool = 0; this.hook.was = false; this.lim = b.melee ? { max: b.hookMax, cool: b.hookCool } : null; const s = b.size / BIG, t = T; this.K = { ...t, run: t.run * b.speed, wallSpeed: t.wallSpeed * b.speed, slideMax: t.slideMax * b.speed, jump: t.jump * b.jump, wallJumpUp: t.wallJumpUp * b.jump, wallUp: t.wallUp * b.jump, g: t.g * b.grav, r: t.r * s, h: t.h * s, hs: t.hs * s, eye: t.eye * s, eyeS: t.eyeS * s, max: 46 + 10 * (b.speed - 1) }; if (b.rope) { this.K.range *= 1 + .35 * b.rope; this.K.reel = 1 + .6 * b.rope; } if (b.soap) { this.K.slideFric = 0; this.K.slideMax *= 1 + .2 * b.soap; this.K.slideJump = 1 + .2 * b.soap; } this.airJumps = b.airJumps; this.airDashes = b.dash || 0; this.height = this.K.h; this.eye = this.K.eye; }
  forward(o = new Vector3()) { const c = Math.cos(this.pitch); return o.set(-Math.sin(this.yaw) * c, Math.sin(this.pitch), -Math.cos(this.yaw) * c); }
  sight(o = new Vector3()) { const y = this.yaw + (this.offY || 0), p = this.pitch + (this.offP || 0), c = Math.cos(p); return o.set(-Math.sin(y) * c, Math.sin(p), -Math.cos(y) * c); } // where the crosshair is, seen from the eyes (third.js sets the difference)
  eyePos(o = new Vector3()) { return o.copy(this.pos).setY(this.pos.y + this.eye); }
  chest(o = new Vector3()) { return o.copy(this.pos).setY(this.pos.y + this.height * .7); }
  get speed() { return Math.hypot(this.vel.x, this.vel.z); }

  // What would the hook hit right now? Anchors get generous aim assist.
  aim() {
    const o = this.eyePos(new Vector3()), d = this.sight(new Vector3());
    const hit = this.world.ray(o, d, this.K.range, { glass: false });
    if (portalRay(this.world.portals, o, d, hit ? hit.t + .05 : this.K.range)) return null; // the hook does not go through
    let best = null, bs = 1e9;
    for (const a of this.world.anchors) {
      const to = v1.copy(a).sub(o), dist = to.length(); if (dist > this.K.range || dist < 2) continue;
      const ang = Math.acos(clamp(to.dot(d) / dist, -1, 1)), lim = .085 + 1.1 / dist;
      if (ang > lim || ang > bs) continue;
      const block = this.world.ray(o, to.divideScalar(dist), dist - .8, { glass: false }); if (block) continue;
      best = a; bs = ang;
    }
    if (best) return { p: best.clone(), n: o.clone().sub(best).normalize(), anchor: best, box: null, dist: best.distanceTo(o) };
    if (hit && !hit.box.noHook) return { p: hit.p, n: hit.n, anchor: null, box: hit.box, dist: hit.t };
    if (!hit) for (let ring = 1; ring < 4; ring++) for (let i = 0; i < 8; i++) { // small cone so near misses still stick
      const a = i * Math.PI / 4, k = ring * .022, rt = v2.set(Math.cos(this.yaw), 0, -Math.sin(this.yaw)), up = v3.crossVectors(rt, d);
      const dd = d.clone().addScaledVector(rt, Math.cos(a) * k).addScaledVector(up, Math.sin(a) * k).normalize(), h = this.world.ray(o, dd, this.K.range, { glass: false });
      if (h && !h.box.noHook) return { p: h.p, n: h.n, anchor: null, dist: h.t };
    }
    return null;
  }

  // inp: {x,z (strafe / forward -1..1), jump, jumpP, slide, fire, reel, canHook}
  step(dt, inp) {
    this.t = (this.t || 0) + dt;
    this.coyote -= dt; this.wallCoyote -= dt; this.slideCd -= dt; this.wallLock -= dt; this.jumpBuf -= dt;
    this.held = !!inp.jump; if (inp.jumpP) { this.jumpBuf = .14; this.jetT = .10; } // the jetpack waits a moment: a press just above the ground is still a jump
    this.jetT -= dt; const jetWas = this.jet; this.jet = false;
    if (jetWas) { this.restT = JET.rest; this.heat += dt / JET.burn; if (this.heat >= 1) { this.heat = 1; this.over = true; this.emit('jetOver'); } } else if (this.heat > 0 && (this.over || (this.restT -= dt) <= 0) && (this.heat -= dt / (this.over ? JET.over : JET.cool)) <= 0) { this.heat = 0; if (this.over) { this.over = false; this.emit('jetReady'); } }
    const s = Math.sin(this.yaw), c = Math.cos(this.yaw);
    this.wish.set(inp.x * c - inp.z * s, 0, -inp.x * s - inp.z * c); if (this.wish.lengthSq() > 1) this.wish.normalize();
    // remember the best speed of the last moment, so touching a wall can hand it back
    const hs = this.speed; if (hs >= this.fast) { this.fast = hs; this.fastT = .3; } else if ((this.fastT -= dt) <= 0) this.fast = hs;
    this.stepHook(dt, inp);
    if (this.mantle) { this.stepMantle(dt); return; }

    const hooked = this.hook.state === 'on';
    this.jet = this.pack && !this.over && !!inp.jump && this.jetT <= 0 && !this.onGround && !hooked && !this.wall && !this.climb && !this.plunge; if (this.jet && !jetWas) this.emit('jet');
    if (this.onGround && !hooked) this.groundMove(dt, inp); else this.airMove(dt, inp, hooked);
    const jb = this.jumpBuf; this.tryJump(inp, hooked); if (jb > 0 && this.jumpBuf === 0) this.jetT = .30; /* a jump first, the pack when it is nearly spent */ this.tryDash(inp, hooked); this.float -= dt;

    // ducking: shrink from the top on the ground, tuck the legs in the air
    const want = inp.slide || this.sliding ? this.K.hs : this.K.h;
    if (want < this.height) this.height = want;
    else if (want > this.height) { if (this.world.free(this.pos, this.K.r - .02, this.K.h)) this.height = this.K.h; else if (this.onGround) this.stuckLow = true; }
    const eyeT = this.height === this.K.h ? this.K.eye : this.K.eyeS; this.eye += (eyeT - this.eye) * (1 - Math.exp(-16 * dt));

    const sp = this.vel.length(), most = Math.max(this.K.max, (this.plunge || 0) + 4); if (sp > most) this.vel.multiplyScalar(most / sp); /* plunge: the hammer is pulling you down faster than anything falls */
    this.move(dt, inp);
    if (this.mantle) this.climb = null; else if (!this.plain && !this.jet && !this.climbCheck(dt, inp, hooked)) this.wallCheck(dt, inp, hooked);
    if (this.onGround || hooked) { this.climbed = false; this.upY = null; }
    if (this.onGround || this.wall || hooked) { this.jumpsLeft = this.airJumps; this.dashesLeft = this.airDashes; }
    if (this.onGround) { this.airTime = 0; this.sameWall = 0; this.lastWall = null; } else this.airTime += dt;
  }

  groundMove(dt, inp) {
    const v = this.vel, w = this.wish, sp = this.speed;
    const low = this.height < this.K.h && !inp.slide && !this.world.free(this.pos, this.K.r - .02, this.K.h); // under something: keep crouching
    if (inp.slide && !this.sliding && sp > 5) {
      this.sliding = true;
      if (this.slideCd <= 0) { const b = Math.max(sp, Math.min(sp + this.K.slideBoost, this.K.slideMax)); v.multiplyScalar(b / sp); this.slideCd = .9; }
      this.emit('slide', sp);
    }
    if (this.sliding && (!(inp.slide || low) || sp < 2.5 && this.groundN.y > .97)) { this.sliding = false; this.emit('slideEnd'); }
    if (this.sliding) {
      const n = this.groundN; // gravity pulls along the slope
      v.x += n.x * n.y * this.K.g * 1.25 * dt; v.z += n.z * n.y * this.K.g * 1.25 * dt;
      const k = Math.max(0, 1 - this.K.slideFric * (n.y > .97 ? 1 : .15) * dt / Math.max(sp, 1)); v.x *= k; v.z *= k;
      if (w.lengthSq() > .01 && sp > 1) { // steer without gaining speed
        const cur = this.speed; v.x += w.x * 14 * dt; v.z += w.z * 14 * dt; const m = this.speed; if (m > cur) { v.x *= cur / m; v.z *= cur / m; }
      }
    } else {
      const max = (this.height < this.K.h ? 5 : this.K.run) * this.slow * this.haste, tx = w.x * max, tz = w.z * max;
      const over = sp > max + .3 && w.x * v.x + w.z * v.z > .6 * sp; // carrying speed: bleed it gently
      const rate = (over ? 13 : w.lengthSq() < .01 ? this.K.groundStop : this.K.groundAcc) * dt, dx = tx - v.x, dz = tz - v.z, d = Math.hypot(dx, dz);
      if (d <= rate) { v.x = tx; v.z = tz; } else { v.x += dx / d * rate; v.z += dz / d * rate; }
      this.stride += this.speed * dt; if (this.stride > 2.6 && this.speed > 3) { this.stride = 0; this.emit('step'); }
    }
    const n = this.groundN; v.y = -(v.x * n.x + v.z * n.z) / n.y; // follow the slope
  }

  airMove(dt, inp, hooked) {
    const v = this.vel, w = this.wish;
    if (this.sliding) { this.sliding = false; this.emit('slideEnd'); }
    if (hooked) {
      v.y -= 21 * this.gk * dt; v.addScaledVector(w, 20 * dt);
      const h = this.hook, to = v1.copy(h.pos).sub(this.chest(v2)), d = to.length(); to.divideScalar(d || 1);
      this.reeling = !!inp.reel;
      h.len = Math.max(2.2, h.len - (inp.reel ? 24 * this.K.reel : 3.5) * dt); if (d < h.len) h.len = Math.max(2.2, d);
      v.addScaledVector(to, (inp.reel ? 38 * this.K.reel : 9) * dt);
      if (d > h.len) {
        v.addScaledVector(to, Math.min(26 * (d - h.len), 95) * dt);
        const out = -v.dot(to); if (out > 0) v.addScaledVector(to, out * (1 - Math.exp(-9 * dt)));
      }
      if (inp.reel) { const toward = v.dot(to); const top = 30 * Math.sqrt(this.K.reel); if (toward > top) v.addScaledVector(to, top - toward); if (d < 2.6) v.multiplyScalar(Math.exp(-3 * dt)); }
      return;
    }
    this.reeling = false;
    if (this.wall) {
      const W = this.wall, n = W.n; this.wallT += dt;
      const into = v.dot(n); v.addScaledVector(n, -into); v.addScaledVector(n, -1.2); // stay glued
      const tan = v2.set(v.x, 0, v.z).addScaledVector(n, -(v.x * n.x + v.z * n.z)), sp = tan.length();
      const along = v3.copy(w).addScaledVector(n, -w.dot(n)), al = along.length();
      if (al > .25) { along.divideScalar(al); const cur = v.x * along.x + v.z * along.z; if (cur < this.K.wallSpeed) { const a = Math.min(26 * dt, this.K.wallSpeed - cur); v.x += along.x * a; v.z += along.z * a; } }
      else if (sp > .1) { const k = Math.exp(-2.5 * dt); v.x *= k; v.z *= k; }
      const fast = clamp((sp - 4) / 6, 0, 1); // running along it sags late, hanging on it slides down
      if (v.y > 0) v.y -= (24 - 8 * fast) * dt;
      else {
        const target = -(inp.slide ? 11 : fast * clamp((this.wallT - .55) * 4.5, .2, 7) + (1 - fast) * 3.4);
        v.y += (target - v.y) * (1 - Math.exp(-(v.y < target ? 9 : 5) * dt));
      }
      return;
    }
    if (this.climb) { // running straight up: quick at first, spent after a few steps
      const C = this.climb, n = C.n; v.addScaledVector(n, -v.dot(n) - 1.5); const k = Math.exp(-7 * dt), tx = -n.z, tz = n.x, al = v.x * tx + v.z * tz; v.x -= tx * al * (1 - k); v.z -= tz * al * (1 - k); v.y = this.K.climbV * (1 - .62 * (C.t / this.K.climbT) ** 2); return;
    }
    let g = this.K.g * this.gk; if (v.y < 0) g *= 1.12; else if (this.jumpCut && !inp.jump) g *= 1.7;
    const top = this.jet ? JET.up * clamp((this.lid - this.pos.y) / 4, 0, 1) : 0;
    if (this.jet && v.y <= top) v.y = Math.min(top, v.y + JET.push * dt); else { if (this.float > 0) g *= .12; v.y -= g * dt; if (this.jet && v.y < top) v.y = top; } { const m = -Math.max(42, this.plunge || 0); if (v.y < m) v.y = m; }
    const cur = v.x * w.x + v.z * w.z, wl = w.length();
    if (this.crisp && Math.hypot(v.x, v.z) < this.K.run * 1.75) { const m = this.K.run * this.slow * this.haste, tx = w.x * m - v.x, tz = w.z * m - v.z, L = Math.hypot(tx, tz), k = L ? Math.min(1, (wl > .01 ? 78 : 30) * dt / L) : 0; v.x += tx * k; v.z += tz * k; } // with a building piece in your hands you steer in the air as you would on the ground
    else if (wl > .01) { const add = clamp(this.K.run * this.slow * this.haste * wl - cur, 0, this.K.airAcc * dt); v.x += w.x / wl * add; v.z += w.z / wl * add; }
  }

  tryJump(inp, hooked) {
    if (this.jumpBuf <= 0) return;
    const v = this.vel;
    if (hooked) { this.release(true); this.jumpBuf = 0; return; }
    if (this.onGround || this.coyote > 0) {
      v.y = Math.max(v.y, 0) * .5 + this.K.jump * (this.sliding ? this.K.slideJump : 1); this.onGround = false; this.coyote = 0; this.jumpBuf = 0; this.jumpCut = true; this.noSnap = .12;
      this.emit('jump'); return;
    }
    if (this.climb || this.wall || this.wallCoyote > 0) {
      const W = this.climb || this.wall || this.prevWall, n = W.n, spent = this.upY !== null && this.pos.y > this.upY + .35, up = this.pitch > .55; this.climb = null;
      const same = this.lastWall && this.lastWall.n.dot(n) > .9 && Math.abs(this.lastWall.d - W.d) < .3;
      this.sameWall = same ? this.sameWall + 1 : 0; const k = Math.pow(.62, this.sameWall); // no climbing one wall forever
      this.lastWall = W;
      if (up && !spent) { // looking up: straight up the wall. Until you land or hook something, no wall jump lifts you from any higher
        this.upY = this.pos.y; this.climbed = true; v.addScaledVector(n, -v.dot(n) + 2.4); v.y = this.K.wallUp * k; this.wall = null; this.wallLock = .22; this.wallCoyote = 0; this.jumpBuf = 0; this.jumpCut = false; this.emit('wallUp', n); return;
      }
      v.addScaledVector(n, -v.dot(n)); v.addScaledVector(n, this.K.wallJumpOut);
      const f = v1.set(-Math.sin(this.yaw), 0, -Math.cos(this.yaw)), fn = f.dot(n); if (fn < 0) f.addScaledVector(n, -fn); v.addScaledVector(f, this.K.wallJumpFwd);
      v.y = spent ? clamp(v.y, 0, 2.5) : this.K.wallJumpUp * k; this.wall = null; this.wallLock = .2; this.wallCoyote = 0; this.jumpBuf = 0; this.jumpCut = false;
      this.emit('wallJump', n); return;
    }
    if (this.jumpsLeft > 0 && inp.jumpP) { this.jumpsLeft--; this.jumpBuf = 0; this.jumpCut = false; v.y = Math.max(v.y, 0) * .3 + this.K.jump * .98; const w = this.wish; if (w.lengthSq() > .1) { v.x += w.x * 3; v.z += w.z * 3; } this.emit('airJump'); }
  }

  // power card: a burst through the air, where you steer or else where you look
  tryDash(inp, hooked) {
    const press = inp.slide && !this.slideHeld; this.slideHeld = !!inp.slide; if (!press || this.dashesLeft <= 0 || this.onGround || hooked || this.wall || this.climb || this.airTime < .06) return;
    const v = this.vel, d = this.wish.lengthSq() > .1 ? v1.copy(this.wish).normalize() : v1.set(-Math.sin(this.yaw), 0, -Math.cos(this.yaw)), s = Math.max(this.speed + 4, clamp(this.speed + 12, 19, 24)); this.dashesLeft--; v.x = d.x * s; v.z = d.z * s; v.y = Math.max(v.y, 3.2); this.jumpCut = false; this.emit('dash', d.clone());
  }

  // small bodies (props in prop hunt) are too thin to roll over a kerb, so they get lifted by just as much as it takes
  stepUp(N) { const p = v3.copy(this.pos), l = Math.hypot(N.x, N.z) || 1; p.x -= N.x / l * .03; p.z -= N.z / l * .03; for (let y = .04; y <= this.K.step; y += .04) { p.y = this.pos.y + y; if (this.world.free(p, this.K.r, this.height)) { this.pos.copy(p); return true; } } return false; }
  move(dt, inp) {
    const v = this.vel, was = this.onGround, vy0 = v.y, n = Math.max(1, Math.ceil(v.length() * dt / .25)), sdt = dt / n;
    this.noSnap = (this.noSnap || 0) - dt;
    let ground = null, base = null; this.hitWall = null;
    for (let i = 0; i < n; i++) {
      const e0 = this.world.portals.length ? this.eyePos(new Vector3()) : null; this.pos.addScaledVector(v, sdt);
      if (e0) { const P = crossing(this.world.portals, e0, this.eyePos(new Vector3())); if (P) this.teleport(P); }
      for (let k = 0; k < 5; k++) {
        let deep = null, box = null;
        this.world.contacts(this.pos, this.K.r, this.height, (c, b) => { if (!deep || c.depth > deep.depth) { deep = c; box = b; } });
        if (!deep || deep.depth < 1e-5) break;
        const N = deep.n, into = -v.dot(N);
        if (box.glass && (into > 6.5 || this.sliding && into > 4)) { box.off = true; this.emit('glass', { box, at: this.chest(new Vector3()), vel: v.clone() }); v.multiplyScalar(.96); continue; }
        if (this.K.step && was && N.y > -.2 && N.y <= .65 && into > .05 && this.stepUp(N)) { ground = UP; continue; }
        this.pos.addScaledVector(N, deep.depth + 1e-4);
        if (N.y > .65 && !(box.rim && v.y > 0)) { if (!ground || N.y > ground.y) { ground = N; base = box; } if (into > 0) { if (N.y > .99) v.y = Math.max(v.y, 0); else v.addScaledVector(N, into); } }
        else { if (into > 0) v.addScaledVector(N, into); if (Math.abs(N.y) < .25) this.hitWall = { n: N, box, into }; }
      }
    }
    if (!ground && was && this.noSnap <= 0 && this.hook.state !== 'on') { // hug the floor over ramps
      const probe = v1.copy(this.pos).setY(this.pos.y - Math.min(this.sliding && this.speed > 13 ? .12 : .34, this.K.r * .74)); let g = null;
      this.world.contacts(probe, this.K.r, this.height, (c, b) => { if (c.n.y > .65 && (!g || c.depth > g.depth)) { g = c; base = b; } });
      if (g) { this.pos.y = probe.y + g.depth / g.n.y; ground = g.n; }
    }
    if (ground && this.noSnap <= 0) {
      this.groundN.copy(ground);
      if (!was) {
        this.onGround = true; const imp = -vy0;
        if (inp.slide && ground.y < .97) { const p = v1.copy(v).setY(0); v.addScaledVector(p.normalize(), 0); }
        this.emit('land', Math.min(imp, 46));
        if (inp.slide && imp > 9 && this.speed > 4) { const sp = this.speed, b = Math.min(sp + (imp - 9) * .35, Math.max(sp, 20)); v.x *= b / sp; v.z *= b / sp; } // dive into a slide
      }
    } else { if (was && this.noSnap <= 0) this.coyote = .12; this.onGround = false; }
    this.base = this.onGround ? base : null;
    // vault / mantle
    const W = this.hitWall;
    if (W && !W.box.noClimb && !W.box.glass && this.wish.dot(W.n) < -.45 && (!this.onGround || inp.jump) && v.y < 7) this.tryMantle(W);
  }

  // Step out of the other portal: the eye lands exactly where the view through the opening was, speed turns with it.
  teleport(P) {
    const X = P.link, e = this.eyePos(new Vector3()).applyMatrix4(P.M), v = this.vel, z = X.dist(e); if (z < .003) e.addScaledVector(X.n, .003 - z);
    v.applyQuaternion(P.Q); const out = v.dot(X.n), least = X.n.y > .7 ? 13.5 : 1.5; if (out < least) v.addScaledVector(X.n, least - out);
    const t = turn(P, this.yaw, this.pitch); this.yaw = t.yaw; this.pitch = t.pitch; const from = this.pos.clone(); this.pos.copy(e); this.pos.y -= this.eye; const want = this.pos.clone(); fit(X, this.pos, this.K.r, this.height);
    for (let k = 0; k < 40; k++) { let deep = null; this.world.contacts(this.pos, this.K.r, this.height, c => { if (!deep || c.depth > deep.depth) deep = c; }); if (!deep || deep.depth < 1e-4) break; this.pos.addScaledVector(deep.n, Math.min(deep.depth, .3) + 1e-4); }
    if (this.hook.state !== 'idle') { this.hook.state = 'back'; this.hook.t = 0; this.reeling = false; } this.wall = null; this.climb = null; this.climbed = false; this.upY = null; this.prevWall = null; this.wallCoyote = 0; this.wallLock = .15; this.lastWall = null; this.sameWall = 0; this.coyote = 0; this.onGround = X.flat ? false : this.onGround; this.noSnap = X.n.y > .7 ? .25 : .02; this.jumpCut = false; this.fast = this.speed; this.fastT = .3; this.tp++;
    this.emit('portal', { P, X, roll: t.roll, from, shift: want.sub(this.pos) });
  }

  tryMantle(W) {
    const dir = v2.copy(W.n).setY(0).normalize().negate(), o = v3.copy(this.pos).addScaledVector(dir, this.K.r + .3); o.y += 2.05;
    const hit = this.world.ray(o, v1.set(0, -1, 0), 2.0); if (!hit || hit.n.y < .9) return;
    const up = hit.p.y - this.pos.y; if (up < .3 || up > 1.75) return;
    const to = new Vector3(this.pos.x, hit.p.y + .02, this.pos.z).addScaledVector(dir, this.K.r + .35);
    const h = this.world.free(to, this.K.r - .03, this.K.h) ? this.K.h : this.K.hs; if (h === this.K.hs && !this.world.free(to, this.K.r - .03, h)) return;
    if (this.hook.state === 'on') this.release(false);
    const tan = this.vel.clone().setY(0); tan.addScaledVector(dir, -tan.dot(dir));
    const keep = Math.max(W.into * .85, 7);
    this.mantle = { from: this.pos.clone(), to, t: 0, dur: .13 + up * .1, exit: dir.clone().multiplyScalar(keep).add(tan) };
    this.wall = null; this.onGround = false; this.emit('mantle', up);
  }
  stepMantle(dt) {
    const m = this.mantle; m.t += dt / m.dur; const t = Math.min(m.t, 1), y = 1 - (1 - t) * (1 - t), f = t * t;
    this.pos.set(m.from.x + (m.to.x - m.from.x) * f, m.from.y + (m.to.y - m.from.y) * y, m.from.z + (m.to.z - m.from.z) * f);
    if (t >= 1) { this.vel.copy(m.exit); this.mantle = null; this.onGround = true; this.groundN.copy(UP); this.coyote = .12; this.noSnap = 0; }
  }

  // Run at a wall, jump and keep holding forward: a few steps straight up it, once until you land.
  climbCheck(dt, inp, hooked) {
    const W = this.hitWall, C = this.climb, can = !this.onGround && !hooked && !inp.slide && this.wallLock <= 0 && W && !W.box.glass && !W.box.noWall && !W.box.noClimb && this.wish.dot(W.n) < -.75 && -Math.sin(this.yaw) * W.n.x - Math.cos(this.yaw) * W.n.z < -.6;
    if (C) { C.t += dt; if (can) { C.n = W.n.clone().setY(0).normalize(); C.d = C.n.dot(this.pos); C.miss = 0; } else C.miss += dt; if (C.t < this.K.climbT && C.miss < .05 && !this.onGround && !hooked && !inp.slide) { this.prevWall = C; this.wallCoyote = .16; if ((C.s += dt) > .1) { C.s = 0; this.emit('climbStep', C.n); } return true; } this.climb = null; return false; }
    if (!can || this.climbed || this.vel.y > 6.5 || this.vel.y < -7) return false;
    const n = W.n.clone().setY(0).normalize(); if (Math.abs(this.vel.x * -n.z + this.vel.z * n.x) > 4.5) return false; // moving along it: that is a wall run
    this.climb = { n, d: n.dot(this.pos), box: W.box, t: 0, s: .1, miss: 0 }; this.climbed = true; if (this.wall) { this.wall = null; this.emit('wallEnd'); } this.emit('climb', n); return true;
  }

  wallCheck(dt, inp, hooked) {
    let best = null, box = null;
    if (!this.onGround && !hooked && this.wallLock <= 0 && this.height > 1) {
      const p = v1.copy(this.pos); p.y += .25;
      this.world.contacts(p, this.K.r + .14, this.height - .3, (c, b) => { if (!b.glass && !b.noWall && Math.abs(c.n.y) < .2 && (!best || c.depth > best.depth)) { best = c; box = b; } });
    }
    if (best) {
      const n = best.n.setY(0).normalize(), w = this.wish, vn = this.vel.dot(n);
      const along = Math.abs(this.vel.x * -n.z + this.vel.z * n.x);
      const keep = this.wall ? w.dot(n) < .5 : w.dot(n) < .3 && (w.lengthSq() > .1 && along > 3 || w.dot(n) < -.25) && vn < 3;
      const foot = this.world.ray(v2.copy(this.pos).setY(this.pos.y + .1), v3.set(0, -1, 0), .75);
      if (keep && !foot) {
        const W = { n: n.clone(), d: n.dot(this.pos), box };
        if (!this.wall) { this.wallT = 0; if (this.vel.y < -4) this.vel.y *= .6; this.keepSpeed(n); this.emit('wall', n); }
        this.wall = W; this.prevWall = W; this.wallCoyote = .16; return;
      }
    }
    if (this.wall) { this.wall = null; this.emit('wallEnd'); }
  }

  // Landing on a wall turns your speed along it instead of losing the part that pointed into it.
  keepSpeed(n) {
    const v = this.vel, into = v.x * n.x + v.z * n.z, tx = v.x - n.x * into, tz = v.z - n.z * into, tl = Math.hypot(tx, tz); if (tl < 1.5 || this.fast < 4) return;
    const k = Math.max(1, this.fast * Math.min(1, tl / this.fast * 1.6) / tl); v.x = tx * k; v.z = tz * k;
  }

  stepHook(dt, inp) {
    const h = this.hook, pressed = inp.fire && !this.fireHeld; this.fireHeld = inp.fire; h.t += dt;
    if (this.lim) { const on = h.state === 'on'; if (on && h.t >= this.lim.max) { this.emit('hookOut'); this.release(false); } if (h.was && h.state !== 'on') { h.cool = this.lim.cool * (h.part || 1); h.part = 0; } h.was = h.state === 'on'; if (h.cool > 0 && h.state !== 'on' && (h.cool -= dt) <= 0) { h.cool = 0; this.emit('hookUp'); } } // only blades: a short ride, then a long wait
    if (pressed && inp.canHook && this.lim && h.cool > 0 && h.state !== 'on') { this.emit('hookDry'); return; }
    if (pressed && inp.canHook && (h.state === 'idle' || h.state === 'back')) {
      const a = this.aim(); h.t = 0; h.from.copy(this.chest(v1)); h.pos.copy(h.from);
      if (a) { h.state = 'fly'; h.target.copy(a.p); h.n.copy(a.n); h.anchor = a.anchor; h.box = a.box; h.dur = a.dist / this.K.hookSpeed; }
      else { h.state = 'miss'; h.anchor = h.box = null; h.target.copy(this.eyePos(v1)).addScaledVector(this.sight(v2), 30); h.dur = 30 / this.K.hookSpeed; }
      const o = this.eyePos(new Vector3()), d = h.target.clone().sub(o), L = d.length(); d.divideScalar(L);
      for (let g; (g = this.world.ray(o, d, L)) && g.box.glass;) { g.box.off = true; this.emit('glass', { box: g.box, at: g.p, vel: d.clone().multiplyScalar(14) }); } // hook punches through windows
      this.emit('fire', !!a);
    }
    if (h.state === 'fly' || h.state === 'miss') {
      const t = Math.min(h.t / h.dur, 1); h.pos.lerpVectors(h.from.copy(this.chest(v1)), h.target, t);
      if (t >= 1) {
        if (h.state === 'miss') { h.state = 'back'; h.t = 0; }
        else if (inp.fire) { h.state = 'on'; h.t = 0; h.len = h.pos.distanceTo(this.chest(v1)) * .9; this.jumpCut = false; if (this.onGround) { this.vel.y = Math.max(this.vel.y, 4.5); this.onGround = false; this.noSnap = .15; } this.wall = null; this.sameWall = 0; this.lastWall = null; this.emit('attach', { p: h.pos.clone(), n: h.n.clone(), anchor: h.anchor }); }
        else { h.state = 'back'; h.t = 0; }
      }
    } else if (h.state === 'on') { if (!inp.fire || !inp.canHook) this.release(false); }
    else if (h.state === 'back') { h.pos.lerp(this.chest(v1), 1 - Math.exp(-18 * dt)); if (h.t > .22) h.state = 'idle'; }
  }
  release(jump) {
    const h = this.hook, v = this.vel; if (h.state !== 'on') { return; }
    h.state = 'back'; h.t = 0; this.reeling = false; const sp = v.length();
    if (sp > 8 && !this.onGround) v.multiplyScalar(1.05);
    if (jump) { v.y = Math.max(v.y + 5.5, 7.5); this.fireHeld = true; }
    else if (v.y > -4) v.y += 1.6;
    this.emit('release', jump);
  }
}
