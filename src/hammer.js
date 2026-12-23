// The gravity hammer: it takes the place of the punch. Hold F and it drags the air into its barrels, let go and it comes down, every time in another way.
// Where it lands gravity turns inside out: whoever stands there is thrown, shots fly back, and the ground breaks open in a wave that runs along the floor, up the walls and over the edges, weaker the further it gets.
import * as T from 'three'; import { BIG } from './size.js'; import { SWINGS, DIVE, GROUND, Deck } from './hamswing.js'; import { Quake, FORM, sweeps, rangeOf } from './quake.js'; import { BLUE } from './gravity.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, R = (a = 1) => (Math.random() * 2 - 1) * a, UP = V(0, 1, 0), DOWN = V(0, -1, 0), v1 = V(), v2 = V(), mix = (a, b, k) => a + (b - a) * k, f2 = n => Math.round(n * 100) / 100, f3 = n => Math.round(n * 1000) / 1000;
export const CHARGE = 1.7, RAISE = .30, REST = .95, REACHH = 5.0; // seconds to a full charge, the shortest wind-up, before the next one; how far it reaches (metres). The bat: 4.3
const ARC = [0, .17, -.17, .36, -.36, .55, -.55].flatMap(a => [[a, 0], [a, -.26], [a, .16], [a, -.52]]);
export const hitOf = c => ({ dmg: mix(26, 68, c), kick: mix(16, 34, c) }), pulseOf = c => ({ r: mix(2.4, 4.6, c), dmg: mix(12, 46, c), kick: mix(12, 28, c) }), waveOf = (c, s, R) => { const u = cl(s / R, 0, 1); return { dmg: mix(44, 9, u) * mix(.35, 1, c), kick: mix(21, 7, u) * mix(.5, 1, c) }; }; // the head itself; the blast around it; the wave, s metres out
export class Hammer {
  constructor(G, punch) {
    this.G = G; this.P = punch; this.quake = new Quake(G); this.deck = new Deck(); this.kind = 0; this.bar = document.createElement('div'); this.bar.id = 'swing'; this.bar.className = 'grav'; this.bar.innerHTML = '<u></u>'; document.getElementById('hud')?.append(this.bar); this.floats = []; this.reset();
  }
  warm(show) { this.quake.warm(show); }
  reset() { this.stop(true); this.t = 9; this.cd = 0; this.hang = false; this.quake.clear(); }
  get St() { return this.P.St; } get net() { return this.P.net; } get round() { return this.G.mp.S.round; } say(...m) { if (this.net) this.net.all('q', ['h', this.round, ...m]); }
  get busy() { return this.up || this.hang || this.t < SWINGS[this.kind].end - .25; } // both hands are on it
  get long() { return CHARGE / (1 + .6 * (this.St.jab || 0)); }
  get charge() { return this.up ? cl((this.ct - .10) / (this.long - .10), 0, 1) : 0; }
  stop(quiet) { if (this.up || this.hang) { this.say(1); if (!quiet) this.G.au.play('hamDown'); } this.up = this.hang = false; this.done = true; this.ct = 0; this.G.au.hum?.(0); const v = this.G.vm; if (v?.ham) v.ham.drop(); const b = this.G.body3?.(); if (b) b.hamDown(); if (this.bar) this.bar.className = 'grav'; }

  // ── one frame before the bullets move
  update(dt, alive, held) {
    const G = this.G, vm = G.vm; this.cd -= dt; this.quake.update(dt, (w, was) => w.own && this.sweep(w, was)); if (!alive || !this.St.ham) { if (this.up || this.hang || vm.ham.on) this.stop(alive); return; }
    if (this.hang) this.fall(dt); this.t += dt; if (this.hang && this.t > SWINGS[DIVE].wait) this.t = SWINGS[DIVE].wait;
    if (!this.up && !this.hang && this.cd <= 0 && (held || this.P.buf > 0)) { this.P.buf = 0; this.up = true; this.ct = 0; this.full = false; this.next = !G.P.onGround && !G.P.wall && this.below(7) === null ? DIVE : this.deck.next(); vm.ham.raise(this.next); G.body3().hamUp(this.long, this.next); G.au.play('hamUp'); G.au.hum(this.long); this.say(0, this.next); }
    if (this.up) {
      this.ct += dt; const c = this.charge; vm.ham.c = c; G.body3().hamC = c; if (c > .5) G.C.shake = Math.max(G.C.shake, .05 * (c - .5) * 2);
      if (c >= 1 && !this.full) { this.full = true; G.au.play('hamFull'); vm.ham.full(); G.C.punch += 2.5; G.C.shake += .16; const d = this.P.look(); this.P.wave(G.cam.position.clone().addScaledVector(d, 2.2), d, 2.6, 0x4a78ff, .34); }
      if (c > .25) { G.view.glow?.(G.cam.position.clone().addScaledVector(this.P.look(), .8), .12 * c * c, BLUE); if (Math.random() < dt * 30 * c) this.lift(G.P.pos, c); }
      if (!held && this.ct >= RAISE) this.swing(c);
    }
    if (!this.done && !this.hang && this.t >= SWINGS[this.kind].hit) { this.done = true; this.connect(); }
  }
  // grit that rises off the floor round your feet while it is charged
  lift(p, c) { const a = Math.random() * 6.283, r = .5 + 1.6 * Math.random(); this.G.fx.dust.add({ x: p.x + Math.cos(a) * r, y: p.y + .04, z: p.z + Math.sin(a) * r, vx: -Math.cos(a) * .5, vy: .8 + 1.6 * c * Math.random(), vz: -Math.sin(a) * .5, drag: .5, size: .014 + .012 * Math.random(), r: .42, gr: .45, b: .52, a: .9, life: .5 + .5 * Math.random() }); }
  below(max) { const G = this.G, h = G.W.ray(G.P.pos.clone().setY(G.P.pos.y + .3), DOWN, max + .3, { glass: false }); return h ? h.t - .3 : null; }
  swing(c) {
    const G = this.G, air = !G.P.onGround && !G.P.wall, h = air ? this.below(18) : null, plunge = air && h !== null && h > 1.6 && this.P.look().y < -.42; let kind = this.next; if (plunge) kind = DIVE; else if (kind === DIVE && !air) kind = 0; this.kind = kind; this.hang = plunge; this.fell = 0; this.up = false; this.c = c; this.t = 0; this.done = false; this.cd = this.P.cd0 = (REST + Math.max(SWINGS[kind].hit - .3, 0)) / (1 + .5 * (this.St.jab || 0)); this.P.cd = this.cd; G.au.hum(0); G.vm.ham.swing(kind, c, plunge); G.body3().smash(kind, c, plunge); G.au.play('hamSwing', c + kind); G.C.punch += 3 + 5 * c; this.bar.className = 'grav'; this.say(2, kind, f2(c), plunge ? 1 : 0);
    if (plunge) { if (G.P.hook.state !== 'idle') G.P.release(false); G.P.vel.y = Math.max(G.P.vel.y, 4.5); } // one breath upwards, then down
  }
  // on the way down with the hammer behind your back
  fall(dt) { const G = this.G, P = G.P; this.fell += dt; if (this.fell > .12 && P.vel.y > -40) P.vel.y -= 150 * dt; G.C.punch += 14 * dt; const h = this.below(6); if (P.onGround || h !== null && h < Math.max(2.2, -P.vel.y * .15) || this.fell > 1.4 || P.wall || P.hook.state !== 'idle') { this.hang = false; this.cd = this.P.cd = Math.max(this.cd, REST); G.vm.ham.hang = false; G.body3().hamLand(); this.say(5); } }

  // ── the moment it lands
  aim(e, d) { // what is under the head: the wall or floor you look at, or else the floor in front of you
    const G = this.G, W = G.W, w = W.ray(e, d, REACHH, { glass: false }), flat = V(d.x, 0, d.z); if (flat.lengthSq() < 1e-4) flat.set(-Math.sin(G.P.yaw), 0, -Math.cos(G.P.yaw)); flat.normalize(); let h = w; if (!h) { const q = e.clone().addScaledVector(flat, this.kind === DIVE ? 1.7 : cl(2.6 * Math.max(.35, Math.cos(Math.asin(cl(d.y, -1, 1)))), 1, 2.6)); h = W.ray(q, DOWN, 1.62 * BIG + (this.kind === DIVE ? 4.5 : 1.1), { glass: false }); }
    if (!h || h.box.tv) return null; const n = h.n.clone(), f = n.y > .5 ? flat.clone() : d.clone().addScaledVector(UP, .9); f.addScaledVector(n, -f.dot(n)); if (f.lengthSq() < 1e-3) f.crossVectors(n, V(1, .1, 0)); return { p: h.p.clone(), n, d: f.normalize(), box: h.box, wall: n.y < .5 };
  }
  connect() {
    const G = this.G, L = G.rules(), St = this.St, c = this.c, S = SWINGS[this.kind], e = G.cam.position.clone(), d = this.P.look(), rt = V().crossVectors(d, UP); if (!L) return; if (rt.lengthSq() < 1e-6) rt.set(1, 0, 0); rt.normalize(); const up = V().crossVectors(rt, d).normalize(), wall = G.W.ray(e, d, REACHH + .4), max = Math.min(REACHH, wall && !wall.box.glass ? wall.t + .3 : REACHH), hits = new Map(), done = this.hit = new Set(); this.P.swung();
    for (const [a, b] of ARC) { const q = v1.copy(d).multiplyScalar(Math.cos(a)).addScaledVector(rt, Math.sin(a)).addScaledVector(up, b).normalize().clone(), far = a || b ? G.W.ray(e, q, max) : null; for (const r of L.R.values()) { if (r.dead || hits.has(r.id)) continue; const h = r.av.ray(e, q, far && !far.box.glass ? Math.min(max, far.t + .2) : max, .30); if (h) hits.set(r.id, { t: h.t, p: e.clone().addScaledVector(q, Math.max(h.t, .6)) }); } }
    const k = St.fists || 0, pw = St.pw || {}, more = this.more = 1 + .6 * k + .15 * (St.jab || 0) + .35 * (pw.upper || 0) + .9 * (pw.bayonet || 0), H = hitOf(c), at = this.aim(e, d), out = d.clone().setY(S.low ? .85 : Math.max(d.y, .22)).normalize(); let first = true;
    for (const [id, h] of hits) { this.blow(L, id, H.dmg * more, h.p, out, H.kick * (1 + .3 * k), 1); if (pw.upper) L.pw.cast('upper', h.p); this.bite(h.p, d, c, first); this.say(3, ...h.p.toArray().map(f2), ...d.toArray().map(f3), f2(c)); first = false; }
    // the blast around the head: it finds people behind each other, but not behind walls
    const B = pulseOf(c), m = at ? at.p.clone().addScaledVector(at.n, .5) : e.clone().addScaledVector(d, 2.4); for (const r of L.R.values()) { if (r.dead || done.has(r.id)) continue; const s = r.t ? BIG : r.St.size, q = r.av.pos.clone().setY(r.av.pos.y + .95 * s), x = q.clone().sub(m), D = x.length(), far = Math.max(D - .5 * s, 0); if (far > B.r) continue; x.divideScalar(D || 1); if (G.W.ray(m, x, D - .3)) continue; const u = 1 - .6 * far / B.r, F = at ? waveOf(c, D, rangeOf(this.kind, c)) : null; /* never less than the wave would do there */ x.y = Math.max(x.y, .1) + .35; this.blow(L, r.id, Math.max(B.dmg * u, F ? F.dmg : 0) * more, q, x.normalize(), Math.max(B.kick * u, F ? F.kick : 0), 0); }
    if (this.hit.size) { G.au.play('hamBody', c); G.vm.ham.hit(c); this.P.freeze(.07 + .10 * c); G.C.shake += .35 + .5 * c; if (this.hit.size > 1) G.call(this.hit.size > 2 ? 'CRUSHED' : 'DOUBLE SLAM'); }
    if (!at) { this.pulse(m, d, c, true); this.say(6, ...m.toArray().map(f2), ...d.toArray().map(f3), f2(c)); return; }
    const o = { p: at.p, n: at.n, d: at.d, c, kind: this.kind, seed: Math.floor(Math.random() * 1e9) }; this.say(4, ...at.p.toArray().map(f2), ...at.n.toArray().map(f3), ...at.d.toArray().map(f3), f2(c), this.kind, o.seed); G.vm.ham.hit(c); if (at.n.y > .5) G.vm.ham.look(c * cl(1 + d.y / .75, 0, 1)); this.P.freeze(.05 + .05 * c); this.slam(o, at.box, true);
    if (L.box === at.box) { const i = L.local(at.p); if (i >= 0) L.press(i); }
    // the hammer jump: down goes the hammer, up goes whoever is right above it
    const P = G.P, feet = v1.copy(P.pos).sub(at.p), near = Math.hypot(feet.x, feet.z), j = 1 - cl((near - .9) / 1.7, 0, 1); if (at.n.y > .5 && j > 0 && c > .12) { if (P.hook.state === 'on') P.release(false); P.vel.y = Math.max(P.vel.y, 0) * .3 + mix(8, 19, c) * mix(.5, 1, j); P.vel.x += feet.x * 2.2 * c; P.vel.z += feet.z * 2.2 * c; P.onGround = P.sliding = P.jumpCut = false; P.noSnap = .25; G.C.punch += 6; } else if (at.wall && !P.onGround) P.vel.addScaledVector(at.n, 5 + 7 * c);
  }
  blow(L, id, dmg, p, d, kick, direct) { const foe = L.R.get(id), G = this.G, down = (foe.hp ?? 999) <= dmg, c = this.c; this.hit.add(id); L.strike(id, 'body', dmg, p, d, { kick: Math.min(kick, 60), plain: true, quiet: true, ham: direct ? 1 : 2, punch: 1, ...(this.St.pw?.upper && direct && { fx: [['up', 19 + 3 * this.St.pw.upper]] }) }); if (!down) G.gore.hit(p, d, 'body', .6 + 1.2 * c * (direct ? 1 : .5), 1.3); G.mark(false, true); }
  // the wave runs into somebody
  sweep(w, was) { const G = this.G, L = G.rules(); if (!L || !L.fighting) return; for (const r of L.R.values()) { if (r.dead || w.hit.has(r.id)) continue; const s = r.t ? BIG : r.St.size, at = r.av.pos; if (at.distanceTo(w.p) > w.R + 4) continue; const h = sweeps(w, at, 1.8 * s, was); if (!h) continue; const F = waveOf(w.c, h.s, w.R), keep = this.hit, d = h.d.clone().multiplyScalar(.8).addScaledVector(h.n, .75).normalize(), p = at.clone().setY(at.y + .7 * s); this.hit = w.hit; this.blow(L, r.id, F.dmg * (w.more || 1), p, d, F.kick, 0); this.hit = keep; G.au.playAt('hamBody', .3, p, G.cam, 60); G.fx.ring(p, UP, 1.5, 0x6f9cff, .3, .8); for (let i = 0; i < 4; i++) this.quake.slab(at.clone().add(V(R(.5), 0, R(.5))), UP, h.d, .5 + .4 * Math.random(), this.quake.clk.value, .5, w.col); } }

  // ── what everybody sees of it
  slam(o, box, own) {
    const G = this.G, { p, n, c } = o, Q = this.quake, w = Q.start({ ...o, box, own, hit: this.hit && own ? this.hit : new Set(), more: this.more }), far = p.distanceTo(G.cam.position); Q.dome(p, 1.6 + 3.6 * c, .30 + .10 * c); if (own) { G.au.play('hamHit', c); G.C.shake += .5 + .9 * c; G.C.punch += 5 + 7 * c; G.C.dipV -= 1.5 + 2.5 * c; this.P.shock = 1; this.P.sk = .8 + 1.0 * c; this.P.sp = p.clone(); this.P.imp = Math.max(this.P.imp, .35 + .6 * c); if (c > .9) this.P.flash = Math.max(this.P.flash, .05); } else { G.au.playAt('hamHit', c, p, G.cam, 130); G.C.shake += cl(1 - far / 28, 0, 1) * (.4 + .7 * c); }
    this.P.wave(p.clone().addScaledVector(n, .10), n, 2.4 + 4.2 * c, 0x3c66ff, .42, 0); this.P.wave(p.clone().addScaledVector(n, .5), n, 1.6 + 2.6 * c, 0x9db8ff, .34, .05); G.fx.ring(p, n, 3 + 3.4 * c, 0x5f8cff, .45, .9); G.view.flash(p.clone().addScaledVector(n, .4), 1.2 + 2.2 * c, BLUE); this.burst(p, n, c, w.col);
    const r = pulseOf(c).r; for (const b of G.W.solids) if (b.glass && !b.off && Math.hypot(Math.max(b.min.x - p.x, 0, p.x - b.max.x), Math.max(b.min.y - p.y, 0, p.y - b.max.y), Math.max(b.min.z - p.z, 0, p.z - b.max.z)) < r) { b.off = true; G.shatter(b, b.c.clone().clamp(b.min, b.max), b.c.clone().sub(p).normalize().multiplyScalar(11)); } return w;
  }
  burst(p, n, c, col) { // dust, chips and a crown of light
    const G = this.G, fx = G.fx, a = v1.set(1, 0, 0), t = V().crossVectors(n, Math.abs(n.y) > .9 ? a : UP).normalize(), b = V().crossVectors(n, t); G.fx.chip(p, n, n, Math.round(8 + 22 * c), .035 + .04 * c, 5 + 5 * c); fx.puff(p.clone().addScaledVector(n, .1), n, Math.round(12 + 16 * c), 5 + 7 * c, .20, .34);
    for (let i = 0; i < 26 + 60 * c; i++) { const q = Math.random() * 6.283, u = Math.random(), s = (5 + 13 * Math.random()) * (.4 + .6 * c), x = Math.cos(q) * (1 - u * .8), y = Math.sin(q) * (1 - u * .8); fx.glow.add({ x: p.x, y: p.y, z: p.z, vx: (t.x * x + b.x * y + n.x * u) * s, vy: (t.y * x + b.y * y + n.y * u) * s, vz: (t.z * x + b.z * y + n.z * u) * s, g: 7, drag: 2.4, st: .05, size: .016, r: .7 + Math.random(), gr: 1.3 + Math.random(), b: 4, life: .2 + Math.random() * .45 }); }
    for (let i = 0; i < 5 + 7 * c; i++) { const q = i / (5 + 7 * c) * 6.283, s = (3.5 + 3 * c) * (.7 + .5 * Math.random()); G.rockets.puffs.add({ x: p.x, y: p.y, z: p.z, vx: (t.x * Math.cos(q) + b.x * Math.sin(q)) * s + n.x * 1.2, vy: (t.y * Math.cos(q) + b.y * Math.sin(q)) * s + n.y * 1.2, vz: (t.z * Math.cos(q) + b.z * Math.sin(q)) * s + n.z * 1.2, drag: 2.6, rise: .5, s0: .25, s1: 1.0 + .6 * c, life: .8 + Math.random() * .6, heat: 0, cool: 3, alpha: .30, tone: .42 }); }
  }
  pulse(p, d, c, own) { const G = this.G; this.quake.dome(p, 1.4 + 2.8 * c, .34); this.P.wave(p, d, 2 + 2.8 * c, 0x3c66ff, .38); this.P.wave(p.clone().addScaledVector(d, 1.4), d, 1.5 + 1.8 * c, 0x9db8ff, .40, .06); G.fx.ring(p, d, 2.4 + 2 * c, 0x5f8cff, .4, .8); G.view.flash(p, .8 + 1.2 * c, BLUE); if (own) { G.au.play('hamAir', c); G.C.shake += .2 + .3 * c; G.C.punch += 3 + 4 * c; G.vm.ham.hit(.3 * c); } else G.au.playAt('hamAir', c, p, G.cam, 80); for (let i = 0; i < 20 + 30 * c; i++) { const q = v1.set(R(), R(), R()).normalize().multiplyScalar(4 + 10 * Math.random() * c).addScaledVector(d, 4); G.fx.glow.add({ x: p.x, y: p.y, z: p.z, vx: q.x, vy: q.y, vz: q.z, drag: 2.5, st: .05, size: .014, r: .7, gr: 1.4, b: 4, life: .2 + Math.random() * .3 }); } }
  bite(p, d, c, big) { const G = this.G, P = this.P; P.impact(p, d, .7 + .8 * c, 0x4f7dff); G.punch.bat.star(p.clone().addScaledVector(d, -.35), .9 + .8 * c, 0xbfd0ff, .11 + .03 * c); if (big && c > .6) { P.flash = Math.max(P.flash, .08); P.wave(p.clone().addScaledVector(d, 1.6), d, 3.8, 0x5a86ff, .44, .04); } }

  // ── somebody else's hammer
  theirs(r, d) {
    const G = this.G, k = d[2], n = d.slice(3); if (r.dead || !n.every(Number.isFinite)) return; const V3 = i => V(n[i], n[i + 1], n[i + 2]), unit = i => { const q = V3(i); return q.lengthSq() > .5 ? q.normalize() : null; }, kind = x => Number.isInteger(x) && x >= 0 && x < SWINGS.length ? x : 0;
    if (k === 0 && n.length === 1) { r.av.hamUp(CHARGE / (1 + .6 * (r.St.jab || 0)), kind(n[0])); G.au.playAt('hamUp', 1, r.av.head, G.cam, 40); } else if (k === 1) r.av.hamDown();
    else if (k === 2 && n.length === 3) { r.av.smash(kind(n[0]), cl(n[1], 0, 1), !!n[2] && kind(n[0]) === DIVE); G.au.playAt('hamSwing', cl(n[1], 0, 1) + kind(n[0]), r.av.head, G.cam, 55); } else if (k === 5) r.av.hamLand();
    else if (k === 3 && n.length === 7) { const p = V3(0), q = unit(3), c = cl(n[6], 0, 1); if (q && p.distanceTo(r.av.pos) < 16) { G.au.playAt('hamBody', c, p, G.cam, 110); G.gore.hit(p, q, 'body', .8 + 1.2 * c, 1.3); G.punch.bat.star(p, 1.2 + c, 0x9db8ff, .15); G.fx.ring(p, q, 2.4, 0x5f8cff, .36, .8); G.view.flash(p, 1.1 * c, BLUE); } }
    else if (k === 4 && n.length === 12) { const p = V3(0), q = unit(3), f = unit(6); if (q && f && Math.abs(q.dot(f)) < .1 && p.distanceTo(r.av.pos) < 18) { r.av.hamLand(); const h = G.W.ray(p.clone().addScaledVector(q, .3), q.clone().negate(), .6, { glass: false }); this.slam({ p, n: q, d: f, c: cl(n[9], 0, 1), kind: kind(n[10]), seed: n[11] | 0 }, h?.box, false); } }
    else if (k === 6 && n.length === 7) { const p = V3(0), q = unit(3); if (q && p.distanceTo(r.av.pos) < 18) this.pulse(p, q, cl(n[6], 0, 1), false); }
  }
  // ── in real time
  frame(dt) { const has = !!this.St.ham; if (has !== this.has) { this.has = has; this.P.el.classList.toggle('ham', has); } if (this.up) { const c = this.charge; this.bar.className = c >= 1 ? 'grav on full' : 'grav on'; this.bar.firstChild.style.transform = `scaleX(${c})`; } }
}
