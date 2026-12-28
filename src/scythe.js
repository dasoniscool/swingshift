// The scythe: it takes the place of the punch and reaches further than anything else you can hold. Hold F, let go, and it comes round, every time from another side. Slow, heavy, 55 damage however long you wait.
// What the waiting is for: fully charged it throws three spinning sickles. They run out, stop, and hang there, straight through walls; whoever touches one is cut at once and again every second.
import * as T from 'three'; import { BIG, long } from './size.js'; import { REACHB } from './bat.js'; import { REAPS, Bag } from './scyswing.js'; import { Crescents, Sickle, VIOLET } from './reaper.js'; import { Slash } from './carve.js'; import { bite } from './gore.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, R = (a = 1) => (Math.random() * 2 - 1) * a, UP = V(0, 1, 0), DOWN = V(0, -1, 0), v1 = V(), v2 = V(), v3 = V(), mix = (a, b, k) => a + (b - a) * k, f2 = n => Math.round(n * 100) / 100, f3 = n => Math.round(n * 1000) / 1000;
export const CHARGE = 1.6, RAISE = .46, REST = 1.35, REACHS = REACHB * 1.65, DMG = 55; // seconds to a full charge, the shortest wind-up, before the next one; how far it reaches (metres; the bat 4.3, the axe 5.4); what a hit takes
export const SICKLE = { n: 3, fan: .25, far: 26, k: 1.45, life: 3.9, r: 1.15, dmg: 12, each: 1, spin: 15 }; // how many, how far apart (radians), metres they run, how soon they slow down, seconds, size, damage, once every so many seconds, how fast they turn
// where a sickle is, t seconds after it was thrown: fast at first, then hardly at all
export const runs = t => SICKLE.far * (1 - Math.exp(-SICKLE.k * t));
const WIDE = [0, .15, -.15, .31, -.31, .47, -.47, .64, -.64], SIDE = [0, .13, -.13, .27, -.27];
export class Scythe {
  constructor(G, punch) {
    this.G = G; this.P = punch; const S = G.scene; this.arcs = new Crescents(S); this.pool = Array.from({ length: 15 }, () => new Sickle(S)); this.list = []; this.later = []; this.bag = new Bag(); this.kind = 0; this.bar = document.createElement('div'); this.bar.id = 'swing'; this.bar.className = 'soul'; this.bar.innerHTML = '<u></u>'; document.getElementById('hud')?.append(this.bar); this.reset();
  }
  warm(show) { this.arcs.warm(show); show(this.pool[0].g); show(this.pool[0].b); show(this.pool[0].d); }
  reset() { this.stop(true); this.t = 9; this.cd = 0; this.list.length = 0; this.later.length = 0; for (const s of this.pool) { s.s = null; s.hide(); } this.arcs.clear(); }
  get St() { return this.P.St; } get net() { return this.P.net; } get round() { return this.G.mp.S.round; } say(...m) { if (this.net) this.net.all('q', ['s', this.round, ...m]); }
  get busy() { return this.up || this.t < REAPS[this.kind].end - .22; } // both hands are on it
  get long() { return CHARGE / (1 + .6 * (this.St.jab || 0)); }
  get charge() { return this.up ? cl((this.ct - .10) / (this.long - .10), 0, 1) : 0; }
  stop(quiet) { if (this.up) { this.say(1); if (!quiet) this.G.au.play('scyDown'); } this.up = false; this.done = true; this.ct = 0; this.G.au.dirge?.(0); const v = this.G.vm; if (v?.scy) v.scy.drop(); const b = this.G.body3?.(); if (b) b.scyDown(); if (this.bar) this.bar.className = 'soul'; }

  // ── one frame before the bullets move
  update(dt, alive, held) {
    const G = this.G, vm = G.vm, k = this.St.pace, own = dt * k; this.cd -= own; this.t += own; this.arcs.update(dt); if (this.later.length) this.later = this.later.filter(x => (x.t -= own) > 0 || (x.f(), false)); this.fly(dt); if (!alive || !this.St.scy) { if (this.up || vm.scy.on) this.stop(alive); return; }
    if (!this.up && this.cd <= 0 && (held || this.P.buf > 0)) { this.P.buf = 0; this.up = true; this.ct = 0; this.full = false; this.next = this.bag.next(); vm.scy.raise(this.next); G.body3().scyUp(this.long, this.next); G.au.play('scyUp'); G.au.dirge(this.long); this.say(0, this.next); }
    if (this.up) {
      this.ct += dt; const c = this.charge; vm.scy.c = c; G.body3().scyC = c; if (c > .6) G.C.shake = Math.max(G.C.shake, .04 * (c - .6) * 2.5);
      if (c >= 1 && !this.full) { this.full = true; G.au.play('scyFull'); vm.scy.full(); G.C.punch += 2.5; G.C.shake += .14; const d = this.P.look(); this.P.wave(G.cam.position.clone().addScaledVector(d, 2.2), d, 2.4, 0x3c0a96, .34); }
      if (c > .3) G.view.glow?.(G.cam.position.clone().addScaledVector(this.P.look(), .8), .13 * c * c, VIOLET);
      if (!held && this.ct >= RAISE / k) this.swing(c);
    }
    if (!this.done && this.t >= REAPS[this.kind].hit) { this.done = true; this.connect(); }
  }
  swing(c) {
    const G = this.G, i = this.kind = this.next, S = REAPS[i]; this.up = false; this.c = c; this.t = 0; this.done = false; this.cd = (REST + S.hit - .42) / (1 + .5 * (this.St.jab || 0)); this.P.cd = this.P.cd0 = this.cd / this.St.pace; G.au.dirge(0); G.vm.scy.swing(i, c); G.body3().reaps(i, c); G.au.play('scySwing', S.hit / this.St.pace); G.C.punch += 2; this.bar.className = 'soul'; this.say(2, i, f2(c));
    this.later.push({ t: S.hit - .10, f: () => { G.C.punch += 5 + 2 * c; } }); // the view is pulled along when the blade passes, not when you let go
  }
  // the way the blade goes through the picture, for the blow that is under way
  frameOf(d) { const rt = V().crossVectors(d, UP); if (rt.lengthSq() < 1e-6) rt.set(1, 0, 0); rt.normalize(); const up = V().crossVectors(rt, d).normalize(), a = REAPS[this.kind].cut, cut = rt.clone().multiplyScalar(-Math.cos(a)).addScaledVector(up, -Math.sin(a)); return { rt, up, cut, side: V().crossVectors(cut, d).normalize() }; }
  // ── the moment the edge comes through
  connect() {
    const G = this.G, L = G.rules(), St = this.St, c = this.c, e = G.cam.position.clone(), d = this.P.look(); if (!L) return; this.P.swung(); const { up, cut, side } = this.frameOf(d), wall = G.W.ray(e, d, (REACHS * long(this.St)) + .4), max = Math.min((REACHS * long(this.St)), wall && !wall.box.glass ? wall.t + .3 : (REACHS * long(this.St))), hits = new Map(), tall = Math.abs(cut.y) > .75;
    for (const b of SIDE) for (const a of WIDE) { if (Math.abs(b) > .2 && !tall || tall && Math.abs(a) > .5) continue; const q = v1.copy(d).multiplyScalar(Math.cos(a)).addScaledVector(cut, Math.sin(a)).addScaledVector(side, b).normalize().clone(), far = a || b ? G.W.ray(e, q, (REACHS * long(this.St))) : null, m = a || b ? far && !far.box.glass ? far.t + .2 : (REACHS * long(this.St)) : max; for (const r of L.R.values()) { if (r.dead || hits.has(r.id)) continue; const h = r.av.ray(e, q, m, .30); if (h) hits.set(r.id, { t: h.t, p: e.clone().addScaledVector(q, Math.max(h.t, .6)) }); } }
    const k = St.fists || 0, pw = St.pw || {}, more = this.more = 1 + .6 * k + .15 * (St.jab || 0) + .35 * (pw.upper || 0) + .9 * (pw.bayonet || 0), out = d.clone().multiplyScalar(.75).addScaledVector(cut, .55).setY(Math.max(d.y, .14) + Math.max(cut.y, 0) * .3).normalize(); let first = true;
    this.show(e, d, cut, up, c, true); this.say(5, ...e.toArray().map(f2), ...d.toArray().map(f3), ...cut.toArray().map(f3), f2(c));
    for (const [id, h] of hits) {
      const foe = L.R.get(id), dmg = DMG * more, down = (foe.hp ?? 999) <= dmg, fans = this.along(e, h.p, cut, id); L.strike(id, 'body', dmg, h.p, out, { kick: 15 * (1 + .3 * k), plain: true, quiet: true, scy: 1, punch: 1, ...(fans && { fans }), ...(pw.upper && { fx: [['up', 19 + 3 * pw.upper]] }) });
      if (pw.upper) L.pw.cast('upper', h.p); if (!down) G.gore.hit(h.p, d, 'body', 1.5, 1.4, cut); G.mark(false, true); this.bite(h.p, d, cut, first, down); this.say(3, ...h.p.toArray().map(f2), ...d.toArray().map(f3), ...cut.toArray().map(f3)); first = false;
    }
    const S = REAPS[this.kind]; if (hits.size) { G.au.play('scyHit'); G.vm.scy.hit(c); this.P.freeze(.12); G.C.shake += .55; if (hits.size > 1) G.call(hits.size > 2 ? 'HARVEST' : 'TWO AT ONCE'); }
    else if (G.gore.graze(e, d, max, 90, true)) { G.au.play('scyHit', .5); this.bite(e.clone().addScaledVector(d, 1.8), d, cut, false); this.P.freeze(.06); }
    else if (wall && wall.t < (REACHS * long(this.St)) * .55 && !S.dig) { this.P.wall(wall, d, .7); G.vm.scy.hit(.4, true); G.au.play('scyWall'); this.spark(wall.p, wall.n, cut); }
    if (S.dig) this.later.push({ t: S.dig - S.hit, f: () => this.grave(e, d) });
    if (c >= 1) this.loose(e, d, cut);
  }
  // the overhead blow ends in the floor
  grave(e, d) { const G = this.G, f = V(d.x, 0, d.z).normalize(), h = G.W.ray(G.P.pos.clone().setY(G.P.pos.y + 1).addScaledVector(f, 1.7), DOWN, 2.6, { glass: false }); if (!h || h.n.y < .5) return; G.au.play('scyWall', 2); G.vm.scy.hit(.3, true); G.C.shake += .35; G.fx.chip?.(h.p, h.n, h.n, 10, .03, 4); G.fx.puff(h.p, UP, 14, 4, .14, .3); this.spark(h.p, h.n, f); if (!h.box.tv) this.P.crack(h); }
  // the cut as the body needs it: a line seen from the eye, through the place that was hit
  along(e, p, cut, id) { const G = this.G, b = G.sword.bodies().find(b => (b.id ?? 't' + b.t?.i) === id); if (!b) return null; try { const m = p.clone().sub(e).normalize(), x = cut.clone().addScaledVector(m, -cut.dot(m)).normalize(), S = Slash.from(e, [-.62, -.3, 0, .3, .62].map(a => m.clone().multiplyScalar(Math.cos(a)).addScaledVector(x, Math.sin(a)))), f = bite(S, b.m, b.geo); return f && [f.pack(b.pos)]; } catch (x) { console.warn('scythe cut', x); return null; } }

  // ── the sickles
  loose(e, d, cut) { const seed = Math.floor(Math.random() * 1e6), o = e.clone().addScaledVector(d, 1.0).addScaledVector(UP, -.25); this.throw(o, d, seed, true); this.say(4, ...o.toArray().map(f2), ...d.toArray().map(f3), seed); this.G.C.punch += 5; this.G.C.shake += .3; this.G.vm.scy.pulse = 1.2; }
  throw(o, d, seed, own, St = this.St) { // in melee a sickle is 1.6 times as fast
    const G = this.G, hurt = new Map(), rt = V().crossVectors(d, UP); if (rt.lengthSq() < 1e-6) rt.set(1, 0, 0); rt.normalize(); const up = V().crossVectors(rt, d); for (let i = 0; i < SICKLE.n; i++) { const fast = St?.melee ? 1.6 : 1, s = i - (SICKLE.n - 1) / 2, q = d.clone().applyAxisAngle(up, -s * SICKLE.fan).normalize(), x = rt.clone().applyAxisAngle(up, -s * SICKLE.fan), n = q.clone().multiplyScalar(.80).addScaledVector(up, .50).addScaledVector(x, s * .45).normalize(); this.add({ q: fast, o: o.clone(), d: q, n, p: o.clone(), t: -.03 * Math.abs(s), own, hurt, more: Math.sqrt(this.more || 1), sd: seed % 97 + i * 13.7, a: i * 2.1, dir: s < 0 ? 1 : s > 0 ? -1 : seed % 2 ? 1 : -1, w: 1, in: 0 }); }
    own ? G.au.play('sickGo') : G.au.playAt('sickGo', 1, o, G.cam, 80); G.view.flash(o, .5, VIOLET); this.P.wave(o.clone().addScaledVector(d, .8), d, 2.4, 0x3c0a96, .38); G.fx.ring(o, d, 1.7, 0x6a1fd0, .30, .5); for (let i = 0; i < 30; i++) this.mote(o, v1.copy(d).multiplyScalar(4 + 12 * Math.random()).add(v2.set(R(3), R(3), R(3))), .4 + Math.random() * .4, .016);
  }
  add(s) { const v = this.pool.find(p => !p.s) || this.pool.reduce((a, b) => a.s.t > b.s.t ? a : b); if (v.s) this.list = this.list.filter(x => x !== v.s); v.s = s; s.v = v; this.list.push(s); }
  mote(p, v, life, size) { this.G.fx.glow.add({ x: p.x, y: p.y, z: p.z, vx: v.x, vy: v.y, vz: v.z, g: -.6, drag: 1.9, st: .03, size: size * (.6 + .8 * Math.random()), r: 1.9 + Math.random(), gr: .5, b: 3.8, life }); }
  fly(dt) {
    if (!this.list.length || !(dt > 0)) return; const G = this.G; let best = null, bd = 1e9;
    this.list = this.list.filter(s => {
      s.t += dt; if (s.t < 0) return true; const was = v3.copy(s.p).clone(), u = s.t; s.p.copy(s.o).addScaledVector(s.d, runs(u * s.q)); s.p.y += Math.sin(u * 2.1 + s.sd) * .10 * cl(u - .6, 0, 1); this.through(s, was); const left = SICKLE.life - u, k = cl(left / .55, 0, 1), born = 1 - (1 - cl(u / .28, 0, 1)) ** 3; s.a += dt * SICKLE.spin * (.8 + .2 * Math.exp(-u)); s.w *= Math.exp(-7 * dt); s.r = SICKLE.r * (.25 + .75 * born) * (.9 + .1 * k);
      const n = s.n.clone().applyAxisAngle(UP, Math.sin(u * 1.3 + s.sd) * .16 * cl(u, 0, 1)).normalize(); if (s.dir < 0) n.negate(); s.v.set(s.p, n, s.a, s.r, k, s.w * .6, s.sd); if (s.own && left > .3) this.cut(s, was); const D = s.p.distanceTo(G.cam.position); if (D < bd) { bd = D; best = s; }
      const near = D < 45 ? 1 : .35; for (let i = Math.floor(dt * (18 + 40 * Math.exp(-u * 1.5)) * near + Math.random()); i > 0; i--) { const q = Math.random() * 6.283, x = v2.set(-n.y, n.x, 0); if (x.lengthSq() < .01) x.set(1, 0, 0); x.normalize(); const y = v3.crossVectors(n, x), c = Math.cos(q), z = Math.sin(q); this.mote({ x: s.p.x + (x.x * c + y.x * z) * s.r, y: s.p.y + (x.y * c + y.y * z) * s.r, z: s.p.z + (x.z * c + y.z * z) * s.r }, { x: (y.x * c - x.x * z) * 3, y: (y.y * c - x.y * z) * 3, z: (y.z * c - x.z * z) * 3 }, .25 + Math.random() * .35, .012); }
      if ((s.hum = (s.hum ?? 0) - dt) < 0) { s.hum = .21; if (D < 26) G.au.playAt('sickSpin', cl(left, 0, 1), s.p, G.cam, 26); }
      if (left > 0) return true; s.v.hide(); s.v.s = null; G.fx.ring(s.p, s.n, 1.5, 0x9a4cff, .34, .6); for (let i = 0; i < 16; i++) this.mote(s.p, v1.set(R(4), R(4), R(4)), .3 + Math.random() * .4, .014); return false;
    }); if (best) G.view.glow?.(best.p, .42 * cl((SICKLE.life - best.t) * 2, 0, 1), VIOLET);
  }
  // no wall stops it, but you see where it goes in and where it comes out
  through(s, was) { const G = this.G, d = v2.copy(s.p).sub(was), l = d.length(); if (l < .01) return; d.divideScalar(l); const a = G.W.ray(was, d.clone(), l), b = a?.box.glass ? null : G.W.ray(s.p, d.clone().negate(), l); if (a?.box.glass) { a.box.off = true; G.shatter(a.box, a.p, d.clone().multiplyScalar(9)); return; } for (const h of [a, b]) if (h && s.in++ < 8) { G.fx.ring(h.p, h.n, 1.9, 0xb060ff, .5, .9); G.view.flash(h.p, .5, VIOLET); for (let i = 0; i < 12; i++) this.mote(h.p, v1.copy(h.n).multiplyScalar(2 + 4 * Math.random()).add(v3.set(R(3), R(3), R(3))).clone(), .3 + Math.random() * .3, .013); G.au.playAt('sickWall', 1, h.p, G.cam, 40); } }
  // whoever is in it: at once, and then once a second, however many of the three they stand in
  cut(s, was) {
    const G = this.G, L = G.rules(); if (!L || !L.fighting) return; const now = G.time; for (const r of L.R.values()) { if (r.dead || (s.hurt.get(r.id) ?? -9) > now) continue; const z = r.t ? BIG : r.St.size, q = r.av.pos, y0 = q.y + .25 * z, y1 = q.y + 1.65 * z; let hit = false; for (let i = 0; i <= 4 && !hit; i++) { const p = v1.copy(was).lerp(s.p, i / 4), dy = p.y - cl(p.y, y0, y1); hit = Math.hypot(p.x - q.x, dy, p.z - q.z) < s.r + .30 * z; } if (!hit) continue;
      s.hurt.set(r.id, now + SICKLE.each); const c = V(q.x, cl(s.p.y, y0, y1), q.z), dmg = (this.St.melee ? 25 : SICKLE.dmg) * s.more, x = V().crossVectors(s.n, s.d).normalize(), fans = (r.hp ?? 999) <= dmg * 1.4 ? this.along(c.clone().addScaledVector(s.d, -3), c, x.lengthSq() > .1 ? x : V(1, 0, 0), r.id) : null; s.w = 1; L.strike(r.id, 'body', dmg, c, s.d.clone(), { plain: true, quiet: true, sick: 1, col: '#c98bff', ...(fans && { fans }) }); G.mark(false, false); this.nick(c, s.d, x); this.say(6, ...c.toArray().map(f2), ...x.toArray().map(f3)); }
  }
  nick(p, d, x) { const G = this.G; G.au.playAt('sickHit', 1, p, G.cam, 60); G.gore.hit(p, d, 'body', .7, 1.2, x); G.punch.bat.lash(p, { side: x.lengthSq() > .1 ? x.clone().normalize() : V(1, 0, 0), d }, { c: 0xb45cff, r: 1.7, n: 16, glow: [2.4, .5, 4.2] }); }

  // ── what everybody sees of a blow
  show(e, d, cut, up, c, own, St = this.St) { const G = this.G, side = v1.crossVectors(cut, d).normalize(), o = e.clone().addScaledVector(UP, -.42).addScaledVector(side, side.y > 0 ? -.10 : .10); this.arcs.go(o, d, cut, (REACHS * long(St)), c, 1.05); if (!own) return; for (let i = 0; i < 26; i++) { const a = R(1.0), r = (REACHS * long(this.St)) * (.45 + .5 * Math.random()), q = v2.copy(d).multiplyScalar(Math.cos(a)).addScaledVector(cut, Math.sin(a)); this.mote(v3.copy(o).addScaledVector(q, r), v1.copy(cut).multiplyScalar(6 + 8 * Math.random()).addScaledVector(q, 3), .22 + Math.random() * .25, .013); } }
  bite(p, d, cut, big, down) {
    const G = this.G, P = this.P; P.impact(p, d, .85, 0x6a20e0); G.punch.bat.star(p.clone().addScaledVector(d, -.35), 1.2, 0xa050ff, .10); G.punch.bat.lash(p, { side: cut, d }, { c: 0xb45cff, r: 3.6, n: 34, glow: [2.6, .6, 4.4] }); G.view.flash(p, .9, VIOLET); if (big) { P.flash = Math.max(P.flash, down ? .10 : .06); P.wave(p.clone().addScaledVector(d, 1.4), d, 3.4, 0x4a10b0, .40, .04); }
    for (let i = 0; i < 40; i++) { const s = 5 + Math.random() * 15; this.mote(p, v1.copy(cut).multiplyScalar(s * (.2 + Math.random())).addScaledVector(d, s * .4 * Math.random()).add(v2.set(R(2.4), R(2.4) + 1, R(2.4))), .25 + Math.random() * .5, .015); }
  }
  spark(p, n, cut) { const G = this.G; G.fx.sparks(p, n, 26, 9, cut.clone().multiplyScalar(6)); for (let i = 0; i < 18; i++) this.mote(p, v1.copy(cut).multiplyScalar(4 + 8 * Math.random()).addScaledVector(n, 2 + 3 * Math.random()).add(v2.set(R(2), R(2), R(2))), .25 + Math.random() * .35, .014); G.view.flash(p, .7, VIOLET); }

  // ── somebody else's scythe
  theirs(r, d) {
    const G = this.G, k = d[2], n = d.slice(3); if (r.dead || !n.every(Number.isFinite)) return; const V3 = i => V(n[i], n[i + 1], n[i + 2]), unit = i => { const q = V3(i); return q.lengthSq() > .5 ? q.normalize() : null; }, kind = x => Number.isInteger(x) && x >= 0 && x < REAPS.length ? x : 0;
    if (k === 0 && n.length === 1) { r.av.scyUp(CHARGE / (1 + .6 * (r.St.jab || 0)), kind(n[0])); G.au.playAt('scyUp', 1, r.av.head, G.cam, 40); } else if (k === 1) r.av.scyDown();
    else if (k === 2 && n.length === 2) { const i = kind(n[0]); r.av.reaps(i, cl(n[1], 0, 1)); G.au.playAt('scySwing', REAPS[i].hit / r.St.pace, r.av.head, G.cam, 60); }
    else if (k === 3 && n.length === 9) { const p = V3(0), q = unit(3), c = unit(6); if (q && c && p.distanceTo(r.av.pos) < 16) { G.au.playAt('scyHit', 1, p, G.cam, 120); G.gore.hit(p, q, 'body', 1.5, 1.4, c); G.punch.bat.star(p, 1.6, 0xdcb0ff, .15); G.punch.bat.lash(p, { side: c, d: q }, { c: 0xb45cff, r: 3.6, n: 30, glow: [2.6, .6, 4.4] }); G.view.flash(p, 1.2, VIOLET); } }
    else if (k === 4 && n.length === 7) { const p = V3(0), q = unit(3); if (q && p.distanceTo(r.av.pos) < 16) this.throw(p, q, Math.abs(n[6] | 0), false, r.St); }
    else if (k === 5 && n.length === 10) { const p = V3(0), q = unit(3), c = unit(6); if (q && c && p.distanceTo(r.av.pos) < 16) this.show(p, q, c, UP, cl(n[9], 0, 1), false, r.St); }
    else if (k === 6 && n.length === 6) { const p = V3(0), x = V3(3); if (p.distanceTo(r.av.pos) < 80) this.nick(p, x.lengthSq() > .1 ? V().crossVectors(x, UP).normalize() : V(0, 0, 1), x); }
  }
  // ── in real time
  frame(dt) { const has = !!this.St.scy; if (has !== this.has) { this.has = has; this.P.el.classList.toggle('scy', has); } if (this.up) { const c = this.charge; this.bar.className = c >= 1 ? 'soul on full' : 'soul on'; this.bar.firstChild.style.transform = `scaleX(${c})`; } }
}
