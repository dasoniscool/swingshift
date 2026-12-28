// Pistol and rifle logic, and the bullets it fires. Bullets of the pistol, AK, sniper rifle and railgun are instant: they fly their whole path, bounces, swerves and portals included, in the frame they are fired. Rockets, orbs, seekers and the pet drone's darts really travel: each frame sweeps a short ray through the world.
import * as T from 'three';
import { RELOAD, RELOAD_AK, RELOAD_RL } from './viewmodel.js'; import { RELOAD_PL } from './vmplasma.js'; import { RELOAD_RG } from './vmrail.js'; import { RELOAD_SR, CYCLE } from './vmsniper.js'; import { RELOAD_RV } from './vmrev.js'; import { RELOAD_RIP } from './vmrip.js'; import { HOLD } from './rail.js'; import { portalRay } from './portals.js'; import { Streaks, Marks, bigness } from './tracers.js'; import { still, meets, hold, carry } from './still.js';
const V = () => new T.Vector3(), ZERO = V(), v = V(), ax = V(), UP = new T.Vector3(0, 1, 0);
export const PLAIN = { speed: 190, rad: 0, curve: 0, bounce: 0, ghost: 0, homing: 0, split: 0, col: [1, .46, .10], vis: 2.4, hit: 1 }; // hit: arrives at once
export const instant = S => !!(S.rail || S.hit && !S.rocket);
export const SAW = { hover: .15, slant: .5, step: .6, ride: 34, far: 40, grav: 22, end: 190 }; // the Ripsaw's blades: how high the middle runs over a surface, below which slant they skate instead of bouncing (sine of the angle), how often they look whether the surface is still there, how far they skate, from where on they sink, how hard, and where they are gone
const FAR = 290, SHOW = 1500; // how far an instant bullet goes; its line fades from the gun outwards as if it had flown this fast
export class Gun {
  constructor(emit) { this.emit = emit; this.cap = 12; this.rate = 1; this.quick = 1; this.kind = 'gun'; this.self = 0; this.charge = 1.36; this.wait = .85; this.more = 0; this.work = 1; this.reset(); }
  get auto() { return this.kind === 'ak'; }
  get R() { return this.kind === 'rip' ? RELOAD_RIP : this.kind === 'rev' ? RELOAD_RV : this.kind === 'snipe' ? RELOAD_SR : this.kind === 'rail' ? RELOAD_RG : this.kind === 'plasma' ? RELOAD_PL : this.kind === 'rpg' ? RELOAD_RL : this.auto ? RELOAD_AK : RELOAD; }
  reset() { this.mag = this.cap; this.cd = 0; this.reload = null; this.buf = 0; this.held = false; this.heat = 0; this.rest = 9; this.was = this.mag; this.idle = 0; this.fill = 0; this.bq = 0; this.ch = 0; this.full = this.half = false; this.over = 0; this.last = 1; this.cyc = 9; this.open = false; }
  // the railgun: how far it is charged, 0..1
  get need() { return this.snap ? .01 : /* pointing at a screen: no waiting */ this.charge * (this.half ? .5 : 1); } get power() { return this.ch > 0 ? Math.min(1, this.ch / this.need) : 0; } get ready() { return this.cd > 0 ? 1 - this.cd / this.last : 1; }
  drop() { if (!this.ch) return; this.ch = 0; this.over = 0; this.full = false; this.emit('uncharge'); } // let the charge go without firing
  get busy() { return !!this.reload; }
  startReload() { if (this.single || this.reload || this.mag >= this.cap) return; this.drop(); this.reload = { t: 0, empty: this.mag === 0, s: 0, n: 0 }; this.emit('reload'); }
  cancel() { this.reload = null; this.drop(); this.cyc = 9; }
  update(dt, on, fire) {
    if (this.self) { this.idle = this.mag < this.was || this.reload ? 0 : this.idle + dt; this.was = this.mag; if (this.idle > .5 && this.mag < this.cap && (this.fill += dt * this.self) >= (this.kind === 'rpg' ? 1.9 : (this.kind === 'rail' ? 3.5 : this.kind === 'snipe' || this.kind === 'rev' ? 5 : this.kind === 'plasma' || this.kind === 'rip' ? 4 : 2.5) / this.cap)) { this.fill = 0; this.mag++; this.was = this.mag; } }
    const RELOAD = this.R; this.cd -= dt; this.buf -= dt; this.rest += dt; if (this.rest > .13) this.heat = Math.max(0, this.heat - dt * 2.4); if (!on) { this.cancel(); this.held = fire; return; } const press = fire && !this.held; this.held = fire; if (press) this.buf = this.kind === 'snipe' || this.kind === 'rev' ? .30 : .12;
    if (this.kind === 'snipe' && this.cyc < CYCLE.end && !this.reload) { // the bolt has to be worked after every shot; after the last one it stays open
      const was = this.cyc; this.cyc += dt * this.rate * this.work; for (const k of ['up', 'back', 'fwd', 'lock']) if (was < CYCLE[k] && this.cyc >= CYCLE[k]) { if (this.open && k === 'fwd') break; this.emit('sr_' + k); } if (this.cyc < (this.open ? CYCLE.back + .10 : CYCLE.end)) return; this.cyc = 9;
    }
    const r = this.reload; if (r && this.kind === 'rpg') { // rockets go in one at a time through the top; firing cuts the loop short
      const was = r.t; r.t += dt * this.quick; const pass = t => was < t && r.t >= t; if (press && this.mag > 0) r.stop = true; if (pass(RELOAD.open)) this.emit('lidOpen'); if (pass(RELOAD.up)) this.emit('rocketUp'); if (pass(RELOAD.slide)) this.emit('rocketSlide'); if (pass(RELOAD.in)) { this.mag++; this.emit('rocketIn'); } if (r.t >= RELOAD.again && r.t < RELOAD.shut - .1 && this.mag < this.cap && !r.stop) { r.t = RELOAD.loop; r.n++; return; } if (pass(RELOAD.shut)) this.emit('lidShut');
      if (r.t >= RELOAD.dur || r.t > RELOAD.ready && (this.buf > 0 || fire)) this.reload = null; else return;
    } else if (r && this.kind === 'rev') { // tip out whatever is left, then six rounds by hand, one after the other; pulling the trigger shuts it with what is in it
      if (press && this.mag > 0 && r.t < RELOAD.open) { this.reload = null; this.buf = .12; this.emit('rv_shut'); return; } const was = r.t; r.t += dt * this.quick; const pass = t => was < t && r.t >= t; if (press && r.t > RELOAD.eject) r.stop = true; for (const k of ['latch', 'open', 'eject', 'grab', 'in', 'again', 'spin', 'shut']) if (pass(RELOAD[k])) { if (k === 'eject') this.mag = 0; if (k === 'in') this.mag++; this.emit(k === 'again' ? 'rv_turn' : 'rv_' + k); }
      if (r.t >= RELOAD.again && r.t < RELOAD.spin && this.mag < this.cap && !r.stop) { r.t = RELOAD.loop; r.n++; return; } if (r.t >= RELOAD.dur || r.t > RELOAD.ready && (this.buf > 0 || fire)) this.reload = null; else return;
    } else if (r && this.kind === 'plasma') { // the core is one piece: pull the clamp, let the dead one fall, seat a fresh one, lock it, spin it up
      const was = r.t; r.t += dt * this.quick; const pass = t => was < t && r.t >= t; for (const k of ['grab', 'open', 'drop', 'fresh', 'seat', 'lock', 'spin']) if (pass(RELOAD[k])) { if (k === 'lock') this.mag = this.cap; this.emit('core_' + k); }
      if (r.t >= RELOAD.dur || r.t > RELOAD.ready && (this.buf > 0 || fire)) this.reload = null; else return;
    } else if (r && this.kind === 'rip') { // flip the arm up, tip the old blades off, push a stack of new ones on, slam the arm down, rip the cord
      const was = r.t; r.t += dt * this.quick; const pass = t => was < t && r.t >= t; for (const k of ['grab', 'open', 'drop', 'fresh', 'seat', 'shut', 'hold', 'pull']) if (pass(RELOAD[k])) { if (k === 'drop') this.mag = 0; if (k === 'seat') this.mag = this.cap; this.emit('rip_' + k); }
      if (r.t >= RELOAD.dur || r.t > RELOAD.ready && (this.buf > 0 || fire)) this.reload = null; else return;
    } else if (r && this.kind === 'rail') { // press the release, the rails spring open, swap the magazine, slam them shut, pull the bolt: the coils wake up one by one
      const was = r.t; r.t += dt * this.quick; const pass = t => was < t && r.t >= t; for (const k of ['button', 'out', 'drop', 'fresh', 'in', 'shut', 'pull', 'bolt', 'spin']) if (pass(RELOAD[k])) { if (k === 'in') this.mag = this.cap; this.emit('rg_' + k); }
      if (r.t >= RELOAD.dur || r.t > RELOAD.ready && (this.buf > 0 || fire)) this.reload = null; else return;
    } else if (r && this.kind === 'snipe') { // magazine out, a fresh one in; shot dry, the open bolt is slammed home as well
      const was = r.t; r.t += dt * this.quick; const pass = t => was < t && r.t >= t; for (const k of ['out', 'drop', 'in', 'tap', ...(r.empty ? ['push', 'lock'] : [])]) if (pass(RELOAD[k])) { if (k === 'in') { this.mag = this.cap; this.open = false; } this.emit('sr_' + k); }
      if (r.t >= (r.empty ? RELOAD.durE : RELOAD.dur) || r.t > (r.empty ? RELOAD.readyE : RELOAD.ready) && this.buf > 0) this.reload = null; else return;
    } else if (r) {
      const was = r.t; r.t += dt * this.quick; const pass = t => was < t && r.t >= t; if (pass(RELOAD.out - .08)) this.emit('magOut'); if (pass(RELOAD.out + .06)) this.emit('magDrop'); if (pass(RELOAD.in)) { this.mag = this.cap; this.emit('magIn'); } if (r.empty && pass(RELOAD.back)) this.emit('rackBack'); if (r.empty && pass(RELOAD.rack)) this.emit('rack');
      if (r.t >= (r.empty ? RELOAD.durEmpty : RELOAD.dur) || (r.t > (r.empty ? RELOAD.rack + .16 : RELOAD.in + .2) && (this.buf > 0 || this.auto && fire))) this.reload = null; else return; // may shoot as soon as the round is chambered
    }
    if (this.single) { if (this.cd <= 0 && (fire || this.buf > 0)) { this.buf = 0; this.cd = 1; this.mag = this.cap; this.emit('shot', false); } return; } // prop hunt: one bullet a second
    if (this.cd > 0) return; if (this.mag <= 0) { if (press) this.emit('dry'); if (this.kind === 'rip' && this.cd > -.35 && !press) return; /* a moment to think: load, or call the blades back */ if (this.buf > 0 || !fire || this.kind === 'rpg') this.startReload(); return; }
    if (this.kind === 'rpg') { if (fire || this.buf > 0) { this.buf = 0; this.cd = this.mag > 1 ? .5 / this.rate : .30; this.mag--; this.emit('shot', this.mag === 0); } return; }
    if (this.kind === 'rev') { if (this.buf > 0 || fire && this.cd < -.05) { this.buf = 0; this.cd = this.last = .44 / this.rate; this.mag--; this.emit('shot', this.mag === 0); } return; }
    if (this.kind === 'snipe') { if (this.buf > 0) { this.buf = 0; this.cyc = 0; this.mag--; this.open = this.mag === 0; this.emit('shot', this.open); } return; }
    if (this.kind === 'plasma') { if (fire || this.buf > 0) { this.buf = 0; this.cd = .354 / this.rate; this.mag--; this.emit('shot', this.mag === 0); } return; }
    if (this.kind === 'rip') { if (fire || this.buf > 0) { this.buf = 0; this.cd = .42 / this.rate; this.mag--; this.emit('shot', this.mag === 0); } return; }
    if (this.kind === 'rail') { // tap: it charges and goes off by itself. Hold: it waits for you to let go, but not for ever
      if (!this.ch) { if (!fire && this.buf <= 0) return; this.buf = 0; this.emit('charge', this.need); } this.ch += dt; const past = this.ch - this.need; if (past < 0) return; if (!this.full) { this.full = true; this.emit('charged'); } const more = this.more ? Math.min(past / 1.1, 1) : 0; if (more === 1 && this.over < 1) this.emit('over'); this.over = more; if (fire && past < HOLD && !this.snap) return;
      this.last = this.cd = this.wait; this.ch = 0; this.full = this.half = false; this.mag--; this.emit('shot', this.mag === 0); this.over = 0; return;
    }
    if (this.auto) { if (fire || this.buf > 0) { this.buf = 0; this.cd = Math.max(this.cd, -dt) + .092 / this.rate; this.mag--; this.emit('shot', this.mag === 0); this.heat = Math.min(1, this.heat + .085); this.rest = 0; } return; } // keeps its rhythm at any frame rate
    if (this.bq > 0) { this.bq = Math.min(this.bq, this.mag) - 1; this.cd = this.bq ? .055 : .13 / this.rate; this.mag--; this.emit('shot', this.mag === 0); return; } // the rest of a burst
    if (this.buf > 0 || fire && this.cd < -.055 / this.rate) { this.buf = 0; this.bq = Math.min(this.burst || 0, this.mag - 1); this.cd = this.bq ? .055 : .105 / this.rate; this.mag--; this.emit('shot', this.mag === 0); }
  }
}
const WAKE = 44; // sparks shed per frame at most, however many bullets are in the air
export class Bullets {
  constructor(scene, fx) { this.list = []; this.fx = fx; this.air = new Streaks(scene); this.marks = new Marks(scene); this.n = this.air.n; this.mesh = this.air.mesh; this.holes = this.marks.mesh; }
  clear() { this.list.length = 0; this.air.clear(); this.marks.clear(); }
  fire(eye, dir, muzzle, spec = PLAIN, extra) { const tr = instant(spec) ? this.tint?.(extra) : null; /* the shooter's own colours */ if (tr) spec = { ...spec, col: tr.c || spec.col, tr }; const b = { o: eye.clone(), p: eye.clone(), d: dir.clone(), s: 0, off: muzzle.clone().sub(eye), live: true, t: 0, dead: 0, life: .7, fade: 1, sq: Math.random(), spec, up: UP.clone(), turn: 0, won: 0, bounces: spec.bounce, holes: 0, last: 0, side: spec.curve, ...extra }; b.path = [{ p: this.at(b, V()), s: b.s }]; b.eS = b.rS = b.s ? b.s + 2 : undefined; this.list.push(b); if (this.list.length > (still.F.length ? 340 : 220)) this.list.splice(0, 1); return b; }
  // only a line in the air from point to point: it touches nothing
  line(pts, spec) { let s = 0; const path = pts.map((p, i) => ({ p: p.clone(), s: s += i ? p.distanceTo(pts[i - 1]) : 0 })), e = path.at(-1); this.list.push({ o: pts[0].clone(), p: e.p.clone(), d: e.p.clone().sub(path.at(-2).p).normalize(), s, last: s, off: V(), live: false, t: 0, dead: 0, life: .7, fade: 1, sq: Math.random(), spec: { ...PLAIN, ...spec }, up: UP.clone(), path, own: true, eS: 1.5, rS: 1e9 }); }
  at(b, out) { return out.copy(b.p).addScaledVector(b.off, Math.max(0, 1 - b.s / 14) ** 2).addScaledVector(b.ride || ZERO, b.ride ? -out.dot(b.ride) + b.p.dot(b.ride) : 0); } // starts at the barrel, settles onto the crosshair line; what skates stays on its surface
  hole(p, n, b, box) { const S = b?.spec; this.marks.add(p, n, S ? bigness(this.width(b)) : 0, S?.col, box); }
  width(b) { return b.spec.rad + (b.spec.grow || 0) * Math.min(b.s, 60); }
  mark(b, brk) { b.path.push({ p: this.at(b, V()), brk, s: b.s }); b.last = b.s; if (b.path.length > (instant(b.spec) ? 200 : 60) && !b.dry) b.path.shift(); }
  // The railgun's beam is generous: someone it just misses is hit too, unless there is a wall between them and the beam.
  nearly(b, max, world, rays) {
    for (const k of [1, 2]) { b.wide = b.spec.wide * k; const t = rays(b.p, b.d, max, b); b.wide = 0; if (!t || k > 1 && b.s + t.t < 35) continue; const q = b.p.clone().addScaledVector(b.d, t.t), w = t.target?.pos; if (w) { const c = V().set(w.x, Math.min(Math.max(q.y, w.y + .3), w.y + 1.6), w.z).sub(q), L = c.length(); if (L > .1 && world.ray(q, c.divideScalar(L), L - .1)) continue; } return { ...t, zone: 'body' }; } return null;
  }
  // Move one bullet forward by `left` metres: swerve, seek, portals, bounces, hits.
  // a bullet that goes through people remembers whom it has already been through
  fly(b, left, world, rays, hit) {
    const S = b.spec; let guard = 0; while (left > 1e-4 && b.live && guard++ < (b.dry || instant(S) ? 400 : 60)) {
        if (S.saw) { left = this.rip(b, left, world, rays, hit); continue; }
        // Turning happens only at every 1.8 m of flight, never per frame: the same shot flies the same path on every computer.
        const bends = b.side && b.turn < 2.3, seeks = S.homing && b.won < .11 * S.homing, live = bends && b.s > 9 || seeks && b.s > 4; let L = Math.min(left, b.s < 14 ? 3 : 80); const out = S.back && !b.back; if (out) { if (b.s >= 45 - 1e-6) { this.home(b); hit('home', { p: b.p.clone(), b }); continue; } L = Math.min(L, 45 - b.s); } else if (b.back) { if (b.s >= b.end - 1e-6) { b.live = false; continue; } L = Math.min(L, b.end - b.s); } if (S.fuse) { if (b.s >= S.fuse - 1e-6) { b.live = false; hit('fuse', { p: b.p.clone(), d: b.d.clone(), b }); continue; } L = Math.min(L, S.fuse - b.s); }
        if (bends || seeks) { b.next ??= b.s; if (b.s >= b.next - 1e-6) { b.next += 1.8;
          if (bends && b.s > 10.7) { const a = Math.sign(b.side) * -.0648 * Math.min(Math.abs(b.side), 2); b.turn += Math.abs(a); b.d.applyAxisAngle(b.up, a); }
          if (seeks && b.s > 5.3) { const g = this.seek?.(b); if (g) { v.copy(g).sub(b.p); const D = v.length(); v.divideScalar(D); const c = Math.acos(Math.min(1, Math.max(-1, v.dot(b.d)))), a = Math.min(c, .0252, .11 * S.homing - b.won); if (c > .001) { b.won += a; b.d.applyAxisAngle(ax.crossVectors(b.d, v).normalize(), a).normalize(); } } } }
          L = Math.min(L, b.next - b.s); }
        if (S.split && !b.child && b.s <= 18) L = Math.min(L, 18.02 - b.s); if (S.grow) L = Math.min(L, 6); // long steps must not skip what happens along the way
        if (S.drop) { b.nd ??= b.s; if (b.s >= b.nd - 1e-6) { b.nd += 3.6; b.d.y -= S.drop * 3.6 / (S.speed * S.speed); b.d.normalize(); } L = Math.min(L, b.nd - b.s); } // gravity, also in fixed steps
        if (still.F.length && !b.dry && this.stop(b, L, world, rays)) return;
        const w = world.ray(b.p, b.d, L), max = w ? w.t : L, t = rays(b.p, b.d, max, b) || (S.wide ? this.nearly(b, max, world, rays) : null), pr = portalRay(world.portals, b.p, b.d, w ? w.t + .05 : L);
        if (pr && (!t || pr.t < t.t)) { b.p.addScaledVector(b.d, pr.t); b.s += pr.t; left -= pr.t; this.mark(b); hit('portalOut', { p: b.p.clone(), P: pr.P, b }); const P = pr.P; b.p.applyMatrix4(P.M).addScaledVector(P.link.n, .02); b.d.applyQuaternion(P.Q); b.off.applyQuaternion(P.Q); b.up.applyQuaternion(P.Q); b.holes++; if (b.holes > 12) b.live = false; this.mark(b, true); hit('portal', { p: b.p.clone(), P: P.link, b }); continue; }
        if (t && S.pierce && !b.dry && (b.thru ||= new Set()).size < S.pierce) { b.thru.add(t.id); b.s += t.t; b.p.addScaledVector(b.d, t.t); left -= t.t; this.mark(b); hit('target', { ...t, p: b.p.clone(), d: b.d.clone(), b }); continue; }
        if (t) { b.live = false; b.s += t.t; b.p.addScaledVector(b.d, t.t); hit('target', { ...t, p: b.p.clone(), d: b.d.clone(), b }); continue; }
        if (w) {
          b.s += w.t; b.p.addScaledVector(b.d, w.t); left -= w.t; const info = { p: b.p.clone(), n: w.n, d: b.d.clone(), box: w.box, b };
          if (w.box.glass) { if (b.dry) { b.p.addScaledVector(b.d, w.box.h.length() * .2 + .05); continue; } w.box.off = true; hit('glass', info); } else if ((S.ghost || S.skew > (b.walls || 0)) && !w.box.shell) { if (!S.ghost) b.walls = (b.walls || 0) + 1; hit('ghost', info); b.p.addScaledVector(b.d, .03); b.ghosted = true; } else if (b.bounces > 0) { b.bounces--; b.p.addScaledVector(w.n, .01); b.d.addScaledVector(w.n, -2 * b.d.dot(w.n)).normalize(); this.mark(b); b.off.set(0, 0, 0); hit('bounce', info); } else if (out) { b.p.addScaledVector(w.n, .02); this.home(b); hit('home', info); } else { b.live = false; hit('wall', info); }
        } else { b.s += L; b.p.addScaledVector(b.d, L); left -= L; if (b.s - b.last > (live ? 1.7 : b.s < 15 ? 2.6 : S.drop ? 9 : 60)) this.mark(b); if (S.split && !b.child && b.s > 18) { b.child = true; hit('split', { p: b.p.clone(), b }); } }
    }
  }
  // A saw blade of the Ripsaw, one step of its way. It goes through people, skates along whatever it meets at a slant, climbs where two surfaces meet, bounces off what it hits head on, and when it has no bounce or no way left it bites in and stays.
  // Every decision falls at a fixed distance, never per frame: the same shot takes the same way on every computer. Gives back how many metres are left to go in this frame, or -1.
  rip(b, left, world, rays, hit) {
    const S = b.spec, bite = (w, n) => { b.live = false; hit('wall', { p: b.p.clone(), n: n.clone(), d: b.d.clone(), box: w.box, b }); return -1; }, on = n => { b.p.addScaledVector(n, SAW.hover); b.ride = n.clone(); b.nr = b.s + SAW.step; b.rode ??= 0; b.free = true; b.nd = null; this.mark(b); }; let L = Math.min(left, b.s < 14 ? 3 : 12);
    if (b.s >= SAW.end) { b.live = false; hit('gone', { p: b.p.clone(), b }); return -1; }
    if (b.ride) { if (b.s >= b.nr - 1e-6) { b.nr += SAW.step; const g = world.ray(b.p, V().copy(b.ride).negate(), SAW.hover + .36); if (!g) { b.ride = null; b.nd = b.s; this.mark(b); hit('leave', { p: b.p.clone(), b }); } // over the edge
        else { b.p.addScaledVector(b.ride, SAW.hover - g.t); if (g.n.dot(b.ride) < .9995) { b.ride = g.n.clone(); b.d.addScaledVector(b.ride, -b.d.dot(b.ride)).normalize(); this.mark(b); } b.rode += SAW.step * (b.ride.y < .5 ? 1.4 : 1); if (b.rode >= SAW.ride * (S.skate || 1)) { b.p.addScaledVector(b.ride, -SAW.hover); return bite(g, b.ride); } } } if (b.ride) L = Math.min(L, b.nr - b.s); }
    if (!b.ride) { b.nd ??= b.s; if (b.s >= b.nd - 1e-6) { b.nd += 3.6; if (b.free || b.s > SAW.far) { b.d.y -= SAW.grav * 3.6 / (S.speed * S.speed); b.d.normalize(); } else if (b.side && b.turn < 2.3 && b.s > 9) { const a = Math.sign(b.side) * -.1296 * Math.min(Math.abs(b.side), 2); b.turn += Math.abs(a); b.d.applyAxisAngle(b.up, a); this.mark(b); } } L = Math.min(L, b.nd - b.s); }
    if (S.split && !b.child && b.s <= 18) L = Math.min(L, 18.02 - b.s); if (still.F.length && !b.dry && this.stop(b, L, world, rays)) return -1;
    const w = world.ray(b.p, b.d, L), t = rays(b.p, b.d, w ? w.t : L, b), pr = portalRay(world.portals, b.p, b.d, w ? w.t + .05 : L), go = l => { b.p.addScaledVector(b.d, l); b.s += l; left -= l; };
    if (pr && (!t || pr.t < t.t)) { go(pr.t); b.ride = null; b.nd = b.s; this.mark(b); hit('portalOut', { p: b.p.clone(), P: pr.P, b }); const P = pr.P; b.p.applyMatrix4(P.M).addScaledVector(P.link.n, .02); b.d.applyQuaternion(P.Q); b.off.applyQuaternion(P.Q); b.up.applyQuaternion(P.Q); b.holes++; if (b.holes > 12) b.live = false; this.mark(b, true); hit('portal', { p: b.p.clone(), P: P.link, b }); return left; }
    if (t) { go(t.t); if (b.dry) b.live = false; else (b.thru ||= new Set()).add(t.id); hit('target', { ...t, p: b.p.clone(), d: b.d.clone(), b }); return left; }
    if (!w) { go(L); if (b.s - b.last > (b.ride ? 4 : b.free || b.s > SAW.far ? 3.4 : b.s < 15 ? 2.6 : 30)) this.mark(b); if (S.split && !b.child && b.s > 18) { b.child = true; hit('split', { p: b.p.clone(), b }); } return left; }
    go(w.t); const n = w.n, c = -b.d.dot(n), info = { p: b.p.clone(), n, d: b.d.clone(), box: w.box, b };
    if (w.box.glass) { if (b.dry) b.p.addScaledVector(b.d, w.box.h.length() * .2 + .05); else { w.box.off = true; hit('glass', info); } return left; }
    if (S.skew > (b.walls || 0) && !w.box.shell && c > SAW.slant && Math.abs(n.y) < .6) { b.walls = (b.walls || 0) + 1; hit('ghost', info); b.p.addScaledVector(b.d, .03); b.ghosted = true; return left; }
    if (b.ride) { const o = b.ride, k = Math.abs(b.d.dot(n)); b.turns = (b.turns || 0) + 1; if (o.dot(n) < -.35 || b.turns > 8) return bite(w, n); b.d.addScaledVector(n, c).addScaledVector(o, k); b.d.addScaledVector(n, -b.d.dot(n)).normalize(); on(n); hit('climb', info); return left; }
    if (c < SAW.slant) { b.d.addScaledVector(n, c).normalize(); on(n); hit('touch', info); return left; }
    if (b.bounces > 0) { b.bounces--; b.p.addScaledVector(n, .02); b.d.addScaledVector(n, 2 * c).normalize(); b.free = true; b.nd = b.s; this.mark(b); b.off.set(0, 0, 0); hit('bounce', info); return left; }
    return bite(w, n);
  }
  // Somebody with Infinity on is in the way (and nothing else before them): from here on it only creeps
  stop(b, L, world, rays) {
    let best = null, F = null; for (const f of still.F) { if (f.mine ? b.own || !b.who : b.who === f.id) continue; const m = meets(f, b.p, b.d, best ? best.t : L); if (m) { best = m; F = f; } } if (!F) return false; if (best.t > .02 && (world.ray(b.p, b.d, best.t) || rays(b.p, b.d, best.t, b))) return false;
    b.s += best.t; b.p.addScaledVector(b.d, best.t); this.mark(b); if (b.s < 14) { this.at(b, b.p); b.off.set(0, 0, 0); } b.held = hold(F, best.miss, this.width(b) + (b.spec.rocket === 2 ? .35 : b.spec.rocket ? .15 : 0)); b.held.again = b.freed && b.t - b.freed < 1.2; this.onHold?.(b, F); return true;
  }
  letGo(b) { b.held = null; b.freed = b.t; b.path = [{ p: b.p.clone(), s: b.s }]; b.last = b.s; b.off.set(0, 0, 0); b.sm = null; b.drawn = b.woke = false; b.eS = b.s + 1.2; b.rS = b.s + 3; if (instant(b.spec)) b.s = Math.min(b.s, FAR - 160), b.path[0].s = b.last = b.s; this.onGo?.(b); }
  home(b) { this.mark(b); b.off.set(0, 0, 0); b.back = true; b.side = 0; v.copy(b.o).sub(b.p); const D = v.length(); b.end = b.s + D + 4; if (D > .5) b.d.copy(v).divideScalar(D); } // boomerang: back to where it was fired from, and a little past it
  // Where would this bullet go? Same flight, nothing happens for real.
  trace(eye, dir, muzzle, spec, world, rays, extra) {
    const b = { o: eye.clone(), p: eye.clone(), d: dir.clone(), s: 0, off: muzzle.clone().sub(eye), live: true, t: 0, spec, up: UP.clone(), turn: 0, won: 0, bounces: spec.bounce, holes: 0, last: 0, side: spec.curve, dry: true, child: true, end: null, ...extra }; b.path = [{ p: this.at(b, V()) }];
    this.fly(b, 170, world, rays, (k, h) => { if (k === 'target' || k === 'wall') b.end = h; }); b.path.push({ p: this.at(b, V()) }); return b;
  }
  // rays: (o, d, max, bullet) => nearest body hit or null. hit(kind, info) tells the game what happened.
  update(dt, world, rays, hit) {
    this.world = world; const A = this.air; A.begin(dt); this.marks.update(dt); let shed = WAKE; for (const b of this.list) {
      const S = b.spec; b.t += dt; if (b.held && b.live && carry(b.held, b.p, b.d, dt, this.wallAt ||= (p, d, L) => this.world.ray(p, v.set(d.x, d.y, d.z).clone(), L))) this.letGo(b); if (b.live && b.held) ; else if (b.live) {
        this.fly(b, instant(S) ? Math.max(0, FAR - b.s) : (S.rocket === 1 && !b.gen ? Math.min(S.speed, 24 + b.t * 260) : S.saw && b.ride ? S.speed * (1 - .38 * Math.min(1, b.rode / (SAW.ride * (S.skate || 1)))) : S.speed) * dt, world, rays, hit); /* a rocket is thrown out first, then its motor catches */ if (b.s > 280) b.live = false;
      } else { b.dead += dt; b.fade -= dt / b.life; }
      const held = b.held; if (S.rocket || S.rail || b.hush) continue; // rockets are drawn by rockets.js, silent bullets not at all
      const rad = this.width(b), big = bigness(rad), [cr, cg, cb] = S.col, head = this.at(b, V()), vis = 1 + ((S.vis || 1) - 1) * .42, now = instant(S), tr = S.tr, life = b.life = (S.vis ? .72 : .52) * (now ? .75 : 1) * (S.trail || 1) * (tr?.l ?? 1) * (1 + .4 * Math.min(big, 2)), al = Math.min(1, b.fade * 2.5) * Math.min(1, .62 + .19 * (S.vis || 1)), base = (.050 * vis + rad * 1.35) * (S.tiny || 1) * (tr?.w ?? 1), P = b.path, age = s => ((now ? Math.min((b.s - s) / SHOW, .1) : (b.s - s) / S.speed) + (held ? held.t : b.dead)) / life, wide = s => base * Math.min(1, .16 + s / (7 + big * 5)); // the line it leaves behind follows the path it really took
      for (let i = 0; i < P.length; i++) { const p = P[i], q = P[i + 1]; if (q ? q.brk : !b.live && b.s <= b.last) continue; const s0 = p.s ?? 0, s1 = q ? q.s ?? 0 : b.s, a1 = age(s1); if (a1 >= 1) continue; A.put(p.p, q ? q.p : head, cr * 1.1, cg * .92, cb * 1.2, al, wide(s0), wide(s1), 0, b.sq, age(s0), a1, s0, s1, tr); }
      if (S.saw) continue; // the blade itself is in saws.js
      if (b.live ? !held : b.dead < .05) { const k = b.live ? 1 : 1 - b.dead / .05, L = Math.min(b.s, big > .3 ? 1.6 + rad * 9 : Math.min(8 + b.s * .05, Math.max(2, b.s - b.last + 1.5))); A.put(v.copy(b.d).multiplyScalar(-L).add(head), head, cr, cg, cb, 3.2 * k, (.034 * vis + rad * 1.05) * .5 * (S.tiny || 1), (.034 * vis + rad * 1.05) * (S.tiny || 1), 1, b.sq);
        const R = (big > .15 ? rad * 1.22 + .02 : .020 * vis) * (S.tiny || 1), style = S.grow ? 2 : big > .9 ? 1 : 0; A.put(v.copy(head).sub(b.d), head, cr, cg, cb, (style ? 1 : 1.5) * k, R, R, 2, b.sq, -b.s * .55, 1, style); }
      if (this.fx && (b.live && !held || now && !b.woke)) { b.woke = true; shed = this.wake(b, big, rad, shed); }
    }
    this.list = this.list.filter(b => b.live || b.fade > 0); A.end();
  }
  // the point `s` metres along the way it has already come, and in d the direction there
  along(b, s, out, d) { const P = b.path; let i = P.length - 1; while (i > 0 && (P[i].s ?? 0) > s) i--; const q = P[i + 1], a = P[i], e = q && !q.brk ? q.p : q ? a.p : this.at(b, V()), z = q ? q.s ?? 0 : b.s, L = z - (a.s ?? 0); d.copy(e).sub(a.p); if (d.lengthSq() < 1e-8) d.copy(b.d); else d.normalize(); return out.copy(a.p).lerp(e, L > 1e-4 ? Math.min(Math.max((s - (a.s ?? 0)) / L, 0), 1) : 0); }
  // Embers shaken loose along the way; a heavy ball also drags smoke and pushes rings of air
  wake(b, big, rad, shed) {
    const S = b.spec, F = this.fx, c = S.col, step = big > .3 ? 2.3 - Math.min(big, 2) * .5 : 5.5, R = a => (Math.random() * 2 - 1) * a; b.eS ??= 1.5; b.rS ??= b.own || !b.who ? 11 : 3.5; const now = instant(S), P = now ? { s: 0 } : b.path.at(-1), D = now ? V() : b.d, spot = back => now ? this.along(b, b.s - back, v, D) : this.at(b, v).addScaledVector(b.d, -back), far = big > .3 ? 90 : 60;
    while (b.eS < b.s && b.eS < far && shed > 0) { const back = b.s - b.eS; if (back < b.s - (P.s ?? 0) + .01) { spot(back); const w = rad * .9 + .015, hot = 2.6 + Math.random() * 2; F.glow.add({ x: v.x + R(w), y: v.y + R(w), z: v.z + R(w), vx: D.x * 7 + R(1.1 + big), vy: D.y * 7 + R(1.1 + big) + .3, vz: D.z * 7 + R(1.1 + big), g: 3.5, drag: 3.2, st: .03, size: .011 + .007 * Math.min(big, 2), r: c[0] * hot + .5, gr: c[1] * hot + .35, b: c[2] * hot + .25, life: .25 + Math.random() * (.35 + .15 * big) }); shed--; if (big > .8 && Math.random() < .5) F.dust.add({ x: v.x + R(w), y: v.y + R(w), z: v.z + R(w), vx: R(.5), vy: .25 + R(.3), vz: R(.5), drag: 1.5, size: rad * .55, grow: rad * 2.2, r: .72, gr: .74, b: .78, a: .13, life: .45 + Math.random() * .4 }); } b.eS += step * (.6 + Math.random() * .8); }
    if (big > .3) while (b.rS < b.s && b.rS < 75) { const back = b.s - b.rS; if (back < b.s - (P.s ?? 0) + .01) { spot(back); this.air.ring(v, D, .22 + rad * 3.4, c, .26 + .09 * Math.min(big, 2), .30 + .22 * Math.min(big, 2)); } b.rS += 7.5; }
    return shed;
  }
}
