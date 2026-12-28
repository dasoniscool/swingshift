// The Buster Sword: it takes the place of the punch. F swings it, five heavy blows that follow one another, 70 damage each. B throws the Blade Beam from the ground or out of the air: a green crescent, 20 damage, that flies until something stops it.
import * as T from 'three'; import { BIG, long } from './size.js'; import { REACH } from './punch.js'; import { CUTS } from './cleave.js'; import { Slashes, SLASH, GREEN } from './beam.js'; import { Scythe } from './scythe.js'; import { near } from './bmath.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, R = (a = 1) => (Math.random() * 2 - 1) * a, UP = V(0, 1, 0), DOWN = V(0, -1, 0), v1 = V(), v2 = V(), v3 = V(), f2 = n => Math.round(n * 100) / 100, f3 = n => Math.round(n * 1000) / 1000;
export const REACHV = () => REACH * 1.3, DMG = 70, BEAM = { dmg: 20, speed: 34, far: 110, rest: 1.12, r: .34 }, BEAMCUT = 5, CHAIN = 2.6; // metres (30% further than a fist); damage of a blow; the slash: damage, metres a second, how far, seconds until the next, half its width; seconds after which the order of blows starts again
const WIDE = [0, .15, -.15, .31, -.31, .47, -.47, .64, -.64], SIDE = [0, .13, -.13, .27, -.27];
export class Buster {
  constructor(G, punch) { this.G = G; this.P = punch; this.pics = new Slashes(G.scene); this.list = []; this.later = []; this.kind = 0; this.next = 0; this.rest = 0; this.bcd = 0; this.want = 0; this.reset(); }
  warm(show) { this.pics.warm(show); }
  reset() { this.t = 99; this.cd = this.bcd = this.want = 0; this.next = 0; this.done = true; this.list.length = 0; this.later.length = 0; this.pics.clear(); this.stop(); }
  get St() { return this.P.St; } get net() { return this.P.net; } get round() { return this.G.mp.S.round; } say(...m) { if (this.net) this.net.all('q', ['u', this.round, ...m]); }
  get busy() { return this.t < CUTS[this.kind].end - .20; } // both hands are on it
  get quick() { return 1 + .35 * (this.St.jab || 0); }
  stop() { this.done = true; this.t = 99; this.later.length = 0; this.G.vm?.bus?.drop(true); const b = this.G.body3?.(); if (b) { b.un = 99; } }
  key() { this.want = .30; } // B

  update(dt, alive, held) {
    const G = this.G; this.cd -= dt; this.bcd -= dt; this.want -= dt; this.t += dt * (this.kind === BEAMCUT && this.t < CUTS[BEAMCUT].hit ? this.St.wind : 1); this.rest += dt; if (this.later.length) this.later = this.later.filter(x => (x.t -= dt) > 0 || (x.f(), false)); this.fly(dt); const has = !!this.St.bust, b = G.body3?.(); if (b) b.armed = has && alive; if (!alive || !has) { if (G.vm.bus.on) this.stop(); return; }
    if (this.want > 0 && this.bcd <= 0 && !this.busy) { this.want = 0; this.begin(BEAMCUT); } else if (this.cd <= 0 && !this.busy && (held || this.P.buf > 0)) { this.P.buf = 0; if (this.rest > CHAIN) this.next = 0; this.begin(this.next); this.next = (this.next + 1) % BEAMCUT; }
    if (!this.done && this.t >= CUTS[this.kind].hit) { this.done = true; this.kind === BEAMCUT ? this.beam() : this.connect(); }
  }
  begin(i) {
    const G = this.G, S = CUTS[i], P = G.P; const hit = S.hit / (i === BEAMCUT ? this.St.wind : 1); this.kind = i; this.t = 0; this.rest = 0; this.done = false; this.cd = Math.max(S.end - .08, 1.02) / this.quick; if (i === BEAMCUT) { this.cd = S.end - .15 + hit - S.hit; this.bcd = BEAM.rest / this.quick + hit - S.hit; } this.P.cd = this.P.cd0 = this.cd; G.vm.bus.swing(i); G.body3().cleaves(i); G.au.play(i === BEAMCUT ? 'busBeam' : 'busSwing', hit); G.C.punch += 1.6; this.say(0, i);
    this.later.push({ t: hit - .09, f: () => { G.C.punch += i === 4 ? 8 : 5.5; G.C.shake += .10; if (P.onGround && !P.sliding) { const d = this.P.look().setY(0); if (d.lengthSq() > .01) P.vel.addScaledVector(d.normalize(), i === BEAMCUT ? 1.5 : 3.4); G.fx.puff(P.pos.clone().setY(P.pos.y + .05), UP, 10, 3.4, .13, .26); } } }); // the weight pulls you a step along
  }
  frameOf(d) { const rt = V().crossVectors(d, UP); if (rt.lengthSq() < 1e-6) rt.set(1, 0, 0); rt.normalize(); const up = V().crossVectors(rt, d).normalize(), a = CUTS[this.kind].cut, cut = rt.clone().multiplyScalar(-Math.cos(a)).addScaledVector(up, -Math.sin(a)); return { rt, up, cut, side: V().crossVectors(cut, d).normalize() }; }
  // ── the edge arrives
  connect() {
    const G = this.G, L = G.rules(), St = this.St, e = G.cam.position.clone(), d = this.P.look(), S = CUTS[this.kind], REACHB = REACHV() * long(St); if (!L) return; this.P.swung(); const { cut, side } = this.frameOf(d), wall = G.W.ray(e, d, REACHB + .4), max = Math.min(REACHB, wall && !wall.box.glass ? wall.t + .3 : REACHB), hits = new Map(), tall = Math.abs(cut.y) > .75;
    for (const b of SIDE) for (const a of WIDE) { if (Math.abs(b) > .2 && !tall || tall && Math.abs(a) > .5) continue; const q = v1.copy(d).multiplyScalar(Math.cos(a)).addScaledVector(cut, Math.sin(a)).addScaledVector(side, b).normalize().clone(), far = a || b ? G.W.ray(e, q, REACHB) : null, m = a || b ? far && !far.box.glass ? far.t + .2 : REACHB : max; for (const r of L.R.values()) { if (r.dead || hits.has(r.id)) continue; const h = r.av.ray(e, q, m, .30); if (h) hits.set(r.id, { t: h.t, p: e.clone().addScaledVector(q, Math.max(h.t, .6)) }); } }
    const k = St.fists || 0, pw = St.pw || {}, more = 1 + .6 * k + .15 * (St.jab || 0) + .35 * (pw.upper || 0) + .9 * (pw.bayonet || 0), out = d.clone().multiplyScalar(.8).addScaledVector(cut, this.kind === 4 ? .15 : .6).setY(Math.max(d.y, .16) + Math.max(cut.y, 0) * .55).normalize(); let first = true;
    for (const [id, h] of hits) {
      const foe = L.R.get(id), dmg = (St.melee ? 65 : DMG) * more, down = (foe.hp ?? 999) <= dmg, fans = Scythe.prototype.along.call(this, e, h.p, cut, id); L.strike(id, 'body', dmg, h.p, out, { kick: 20 * (1 + .3 * k), plain: true, quiet: true, bust: 1, punch: 1, ...(fans && { fans }), ...(pw.upper && { fx: [['up', 19 + 3 * pw.upper]] }) });
      if (pw.upper) L.pw.cast('upper', h.p); if (!down) G.gore.hit(h.p, d, 'body', 1.8, 1.4, cut); G.mark(false, true); this.bite(h.p, d, cut, first, down, true); this.say(1, ...h.p.toArray().map(f2), ...d.toArray().map(f3), ...cut.toArray().map(f3)); first = false;
    }
    if (hits.size) { G.au.play('busHit'); G.vm.bus.hit(1); this.P.freeze(this.kind === 4 ? .17 : .135); G.C.shake += .8; if (hits.size > 1) G.call(hits.size > 2 ? 'CLEAVED' : 'TWO AT ONCE'); }
    else if (G.gore.graze(e, d, max, 110, true)) { G.au.play('busHit', .5); this.bite(e.clone().addScaledVector(d, 1.8), d, cut, false, false, true); this.P.freeze(.06); G.vm.bus.hit(.5, true); }
    else if (wall && wall.t < REACHB * .62 && !(S.dig && wall.n.y > .5)) { this.P.wall(wall, d, 1); G.vm.bus.hit(.8, true); G.au.play('busWall'); G.C.shake += .35; this.spark(wall.p, wall.n, cut); }
    if (S.dig) this.later.push({ t: S.dig - S.hit, f: () => this.split(e, d) });
  }
  // the last blow stays in the floor
  split(e, d) { const G = this.G, f = V(d.x, 0, d.z).normalize(), h = G.W.ray(G.P.pos.clone().setY(G.P.pos.y + 1).addScaledVector(f, 2.0), DOWN, 2.6, { glass: false }); if (!h || h.n.y < .5) return; G.vm.bus.hit(.7, true); G.C.shake += .75; G.C.punch += 3; this.P.freeze(.05); this.quake(h.p, h.n, f, h.box, true); this.say(4, ...h.p.toArray().map(f2), ...f.toArray().map(f3)); }
  quake(p, n, f, box, own) { const G = this.G; own ? G.au.play('busDig') : G.au.playAt('busDig', 1, p, G.cam, 80); G.fx.chip?.(p, n, n, 18, .04, 5.5); G.fx.puff(p, UP, 26, 6, .18, .34); G.fx.ring(p, UP, 3.0, 0xf2e6c8, .42, .6); this.P.wave(p.clone().addScaledVector(UP, .06), UP, 2.6, 0xffe9b8, .34); this.spark(p, n, f); if (box && !box.tv) this.P.crack({ box, p, n }); G.view.flash(p, 1.1); }

  // ── the Blade Beam
  beam() { const G = this.G; this.P.swung(true); const d = this.P.look(), e = G.cam.position.clone(), w = G.W.ray(e, d, 1.6), o = e.clone().addScaledVector(d, w && !w.box.glass ? Math.max(w.t - .3, .1) : 1.25).addScaledVector(UP, -.32 * BIG), seed = Math.floor(Math.random() * 1e6); this.more = 1 + .3 * (this.St.fists || 0) + .1 * (this.St.jab || 0); this.go(o, d, seed, true); this.say(2, ...o.toArray().map(f2), ...d.toArray().map(f3), seed); G.C.punch += 4; G.C.shake += .22; G.vm.bus.pulse = 1; }
  go(o, d, sd, own, who) {
    const G = this.G, s = { o: o.clone(), p: o.clone(), d: d.clone().normalize(), t: 0, s: 0, sd, own, who, hurt: new Set(), end: 0, dust: 0, grit: 0 }; const rt = V().crossVectors(s.d, UP); if (rt.lengthSq() < 1e-4) rt.set(1, 0, 0); s.x = rt.normalize(); s.up = V().crossVectors(s.x, s.d).normalize(); s.v = this.pics.take(s); if (this.list.length > 11) this.pics.free(this.list.shift().v); this.list.push(s); this.place(s);
    own ? G.au.play('beamGo') : G.au.playAt('beamGo', 1, o, G.cam, 90); G.view.flash(o, .5, GREEN.l);
    for (let i = 0; i < 34; i++) { const h = R(1.5); this.mote(v1.copy(o).addScaledVector(s.up, h), v2.copy(s.d).multiplyScalar(-2 - 9 * Math.random()).addScaledVector(s.x, R(3)).addScaledVector(s.up, R(2)), .25 + Math.random() * .4, .014); }
    const f = G.W.ray(o, DOWN, 2.6, { glass: false }); if (f && f.n.y > .5) { G.fx.puff(f.p, UP, 18, 5, .17, .36); this.gold(f.p, s.d, 26); } // from the ground it tears up dust and gold sparks behind it
  }
  mote(p, v, life, size) { this.G.fx.glow.add({ x: p.x, y: p.y, z: p.z, vx: v.x, vy: v.y, vz: v.z, g: -.4, drag: 2.2, st: .03, size: size * (.6 + .8 * Math.random()), r: .7 + .9 * Math.random(), gr: 3.4, b: .5, life }); }
  gold(p, d, n) { const G = this.G; for (let i = 0; i < n; i++) { const s = 3 + 13 * Math.random(); G.fx.glow.add({ x: p.x + R(.2), y: p.y + .05, z: p.z + R(.2), vx: -d.x * s + R(3), vy: 1 + 5 * Math.random() ** 2, vz: -d.z * s + R(3), g: 9, drag: 1.6, st: .05, size: .012, r: 4, gr: 2.7, b: .7, life: .18 + Math.random() * .4 }); } }
  place(s) { const u = s.t, k = Math.min(u / .05, 1), c = s.end ? cl((s.t - s.end) / .26, 0, 1) : 0; this.pics.set(s.v, s.p, s.d, s.up, (.62 + .38 * (1 - (1 - cl(u / .13, 0, 1)) ** 3)) * (1 + .10 * c), 1 - (1 - cl(u / .22, 0, 1)) ** 2, k, c); }
  fly(dt) {
    if (!this.list.length || !(dt > 0)) return; const G = this.G; let best = null, bd = 1e9; this.list = this.list.filter(s => {
      s.t += dt; if (!s.v) return false; if (s.end) { s.p.addScaledVector(s.d, dt * 5 * Math.exp(-(s.t - s.end) * 9)); if (s.t - s.end > .26) { this.pics.free(s.v); return false; } this.place(s); return true; }
      const was = s.p.clone(), step = BEAM.speed * dt, w = G.W.ray(was, s.d, step + .25); if (w?.box.glass) { w.box.off = true; G.shatter(w.box, w.p, s.d.clone().multiplyScalar(11)); } else if (w) { s.p.copy(w.p).addScaledVector(s.d, -.12); if (s.own) this.reap(s, was, s.p); if (!s.end) this.burst(s, s.p, w); this.place(s); return true; }
      s.p.addScaledVector(s.d, step); s.s += step; if (s.own) this.reap(s, was, s.p); if (s.end) { this.place(s); return true; } if (s.s > BEAM.far) { s.end = s.t; return true; }
      this.place(s); const D = s.p.distanceTo(G.cam.position); if (D < bd) { bd = D; best = s; } const near = D < 50 ? 1 : .3;
      for (let i = Math.floor(dt * 60 * near + Math.random()); i > 0; i--) { const a = R(1.1), h = Math.sin(a) * SLASH.r, b = (1 - Math.cos(a)) * SLASH.r + .5 + 2 * Math.random(); this.mote(v1.copy(s.p).addScaledVector(s.up, h).addScaledVector(s.d, -b).addScaledVector(s.x, R(.3)), v2.copy(s.d).multiplyScalar(5 + 9 * Math.random()).addScaledVector(s.x, R(2)).addScaledVector(s.up, R(2)), .2 + Math.random() * .4, .013); }
      if ((s.dust -= dt) < 0) { s.dust = .035; const f = G.W.ray(s.p, DOWN, 1.95, { glass: false }); if (f && f.n.y > .5 && near === 1) { G.fx.puff(f.p, UP, 3, 3, .12, .30); this.gold(f.p, s.d, 4); if ((s.grit += 1) % 3 === 0) G.fx.chip?.(f.p, f.n, f.n, 2, .025, 3.5); } if (D < 30) G.au.playAt('beamFly', 1, s.p, G.cam, 30); }
      return true; }); if (best) G.view.glow?.(best.p, .45, GREEN.l);
  }
  // who stands in its way. It is as tall as it looks and hardly wider than a door is thick
  reap(s, a, b) {
    const G = this.G, L = G.rules(); if (!L || !L.fighting) return; let hit = null; for (const r of L.R.values()) { if (r.dead || s.hurt.has(r.id)) continue; const t = near(s, a, b, r.av.pos, r.t ? BIG : r.St.size, BEAM.r, SLASH.h); if (t !== null && (!hit || t < hit.t)) hit = { t, r }; } if (!hit) return; const r = hit.r, z = r.t ? BIG : r.St.size, q = r.av.pos, m = v1.copy(a).lerp(b, hit.t), c = V(q.x, cl(m.y, q.y + .3 * z, q.y + 1.5 * z), q.z).addScaledVector(s.d, -.25 * z); s.hurt.add(r.id);
    const dmg = BEAM.dmg * (this.more || 1), down = (r.hp ?? 999) <= dmg, fans = down || (r.hp ?? 999) <= dmg * 1.5 ? Scythe.prototype.along.call(this, c.clone().addScaledVector(s.d, -3), c, s.up, r.id) : null; L.strike(r.id, 'body', dmg, c, s.d.clone().setY(Math.max(s.d.y, .22)).normalize(), { kick: 11, plain: true, quiet: true, bust: 2, col: '#8dff5a', ...(fans && { fans }) }); G.mark(false, down); if (!down) G.gore.hit(c, s.d, 'body', .9, 1.3); s.p.copy(c).addScaledVector(s.d, -.15); this.burst(s, c, null, true); this.say(3, s.sd, ...c.toArray().map(f2)); this.P.freeze(.03);
  }
  burst(s, p, w, flesh) {
    const G = this.G; if (s.end) return; s.end = s.t; G.au.playAt('beamHit', flesh ? 1 : 0, p, G.cam, 90); G.view.flash(p, .5, GREEN.l); G.punch.bat.star(p.clone().addScaledVector(s.d, -.4), 1.0, 0xb6ff7a, .12); G.punch.bat.lash(p, { side: s.up, d: s.d }, { c: 0x5dff4a, r: 3.4, n: 34, glow: [.9, 4.0, .6] }); G.fx.ring(p, w ? w.n : s.d, 1.9, 0x7dff5a, .26, .45);
    for (let i = 0; i < 44; i++) this.mote(p, v2.copy(w ? w.n : s.d).multiplyScalar(2 + 7 * Math.random()).addScaledVector(s.up, R(11)).add(v3.set(R(5), R(5), R(5))).clone(), .25 + Math.random() * .5, .016); if (w) { G.fx.chip?.(w.p, w.n, w.n, 8, .03, 4); G.fx.puff(w.p, w.n, 10, 4, .15, .3); } const D = p.distanceTo(G.cam.position); G.C.shake += .35 * cl(1 - D / 16, 0, 1);
  }

  // ── what everybody sees of a blow
  bite(p, d, cut, big, down, own) {
    const G = this.G, P = this.P; if (own) { P.impact(p, d, .7, 0xffc060); if (big) { P.flash = Math.max(P.flash, down ? .13 : .08); P.wave(p.clone().addScaledVector(d, 1.5), d, 3.8, 0xffe2a8, .40, .04); } } G.punch.bat.star(p.clone().addScaledVector(d, -.35), own ? .95 : 1.5, 0xffffff, .10); G.punch.bat.lash(p, { side: cut, d }, { c: 0xe8f6ff, r: 3.6, n: 40, glow: [2.2, 2.4, 2.8] }); G.view.flash(p, .8); G.fx.sparks(p, d.clone().negate(), 22, 10, cut.clone().multiplyScalar(9)); 
  }
  spark(p, n, cut) { const G = this.G; G.fx.sparks(p, n, 46, 11, cut.clone().multiplyScalar(8)); G.view.flash(p, .9); G.fx.puff(p, n, 10, 4, .13, .28); }

  // ── somebody else's sword
  theirs(r, d) {
    const G = this.G, k = d[2], n = d.slice(3); if (r.dead || !n.every(Number.isFinite)) return; const V3 = i => V(n[i], n[i + 1], n[i + 2]), unit = i => { const q = V3(i); return q.lengthSq() > .5 ? q.normalize() : null; };
    if (k === 0 && n.length === 1) { const i = Number.isInteger(n[0]) && n[0] >= 0 && n[0] < CUTS.length ? n[0] : 0; r.av.armed = true; r.av.cleaves(i); G.au.playAt(i === BEAMCUT ? 'busBeam' : 'busSwing', CUTS[i].hit / (i === BEAMCUT ? r.St.wind : 1), r.av.head, G.cam, 60); }
    else if (k === 1 && n.length === 9) { const p = V3(0), q = unit(3), c = unit(6); if (q && c && p.distanceTo(r.av.pos) < 14) { G.au.playAt('busHit', 1, p, G.cam, 130); G.gore.hit(p, q, 'body', 1.8, 1.4, c); this.bite(p, q, c, false, false, false); } }
    else if (k === 2 && n.length === 7) { const p = V3(0), q = unit(3); if (q && p.distanceTo(r.av.pos) < 16) this.go(p, q, Math.abs(n[6] | 0), false, r.id); }
    else if (k === 3 && n.length === 4) { const s = this.list.find(s => s.who === r.id && s.sd === n[0] && !s.end), p = V3(1); if (s && p.distanceTo(s.o) < BEAM.far + 10) { s.p.copy(p).addScaledVector(s.d, -.4); this.burst(s, p, null, true); G.gore.hit(p, s.d, 'body', .9, 1.3); } }
    else if (k === 4 && n.length === 6) { const p = V3(0), f = unit(3); if (f && p.distanceTo(r.av.pos) < 14) { const h = G.W.ray(p.clone().setY(p.y + .4), DOWN, 1, { glass: false }); this.quake(p, UP, f, h?.box, false); } }
  }
  frame() { const has = !!this.St.bust; if (has !== this.has) { this.has = has; this.P.el.classList.toggle('bust', has); } const q = has ? Math.ceil(cl(this.bcd / BEAM.rest, 0, 1) * 30) / 30 : 0; if (q !== this.q) { this.q = q; this.P.el.style.setProperty('--b', q); } }
}
