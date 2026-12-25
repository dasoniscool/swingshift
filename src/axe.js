// The sun axe: it takes the place of the punch. Hold F and it burns itself into your hands and heats up, let go and it comes down. Fully charged it kills in one hit;
// if that swing finds nobody, the sun on its point tears loose instead and drifts off, slowly, burning whoever stays near it.
import * as T from 'three'; import { sunMesh, N3, FIRE, clock } from './sun.js'; import { Quads } from './plasma.js'; import { BIG, long } from './size.js'; import { still, ease } from './still.js'; import { REACHB } from './bat.js'; import { lamp, SUNLIT } from './targets.js'; import { HIT, END } from './vmaxe.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, R = (a = 1) => (Math.random() * 2 - 1) * a, UP = V(0, 1, 0), DOWN = V(0, -1, 0), v1 = V(), v2 = V(), v3 = V(), mix = (a, b, k) => a + (b - a) * k, f2 = n => Math.round(n * 100) / 100, f3 = n => Math.round(n * 1000) / 1000;
export const CHARGE = 2.2, RAISE = .34, REST = 1.05, REACHX = REACHB * 1.25, FULL = 150; // seconds to a full charge, the shortest wind-up, before the next one; how far it reaches (metres); what a fully charged hit takes
export const SUN = { speed: 5.5, life: 5, r: .52, area: 3.2, tick: .25, near: 8, far: 3.5 }; // the little sun: metres per second, seconds, its size, how far it burns, how often, and how much each time (right next to it, at the edge)
const ARC = [0, .16, -.16, .34, -.34, .52, -.52].flatMap(a => [[a, 0], [a, -.26], [a, .14], [a, -.50]]), TILT = [.46, .66, .34];
export const hitOf = c => c >= 1 ? { dmg: FULL, kick: 30 } : { dmg: mix(24, 78, c ** 1.3), kick: mix(13, 25, c) };
// how a sun moves: straight on until something solid is in the way, and there it stays and burns out. ray(from, dir, length) -> hit
export function drift(s, dt, ray) {
  s.t += dt; if (!s.stay) { const L = SUN.speed * dt, h = ray(s.p, s.d, L + SUN.r * .8); if (h) { s.stay = true; s.p.addScaledVector(s.d, Math.max(0, h.t - SUN.r * .8)); s.end = Math.min(s.end, s.t + 2.2); s.wall = h; } else s.p.addScaledVector(s.d, L); } return s.t < s.end;
}
export class Axe {
  constructor(G, punch) {
    this.G = G; this.P = punch; const S = G.scene; this.suns = []; this.n = 0; this.q = new Quads(S, 900, [1.6, .6, .1], [2.6, 1.9, 1.]);
    // a sun on the map, and the scorching ring it draws on the floor: this far and no closer
    this.pool = Array.from({ length: 6 }, () => { const m = sunMesh(); S.add(m); const f = new T.Mesh(new T.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, uniforms: { t: clock, k: { value: 0 }, sd: { value: 0 } }, vertexShader: 'varying vec2 u; void main(){ u=position.xz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: `varying vec2 u; uniform float t,k,sd; ${N3} void main(){ float r=length(u); if(r>1.) discard; vec2 d=u/max(r,.001); float n=n3(vec3(d*3.2+sd,t*.9+r*2.)), m=n3(vec3(u*7.+sd,t*1.7)), e=.93+(n-.5)*.09, ring=smoothstep(.055,.0,abs(r-e))+.45*smoothstep(.16,.0,e-r)*step(r,e); float lick=pow(1.-abs(2.*n3(vec3(d*6.+sd,r*4.-t*1.5))-1.),5.)*smoothstep(.45,.95,r)*step(r,e), core=exp(-r*r*7.); vec3 c=vec3(1.5,.42,.06)*(ring*(.45+.7*m)+lick*.35)+vec3(1.3,.55,.14)*core*(.45+.4*m); gl_FragColor=vec4(c*k,1.); }` })); f.visible = false; f.frustumCulled = false; f.renderOrder = 2; S.add(f); return { m, f, s: null }; });
    this.bar = document.createElement('div'); this.bar.id = 'swing'; this.bar.className = 'sun'; this.bar.innerHTML = '<u></u>'; document.getElementById('hud')?.append(this.bar); this.reset();
  }
  warm(show) { for (const p of this.pool.slice(0, 1)) { show(p.m); show(p.f); } this.q.begin(.01); this.q.put(0, V(), V(), .01, [1, 1, 1]); this.q.end(); show(this.q.mesh); }
  reset() { this.stop(true); this.t = 9; this.cd = 0; this.suns.length = 0; for (const p of this.pool) { p.s = null; p.m.visible = p.f.visible = false; } this.q.clear(); this.G.au.sun?.(null); }
  get St() { return this.P.St; } get net() { return this.P.net; } get round() { return this.G.mp.S.round; }
  get busy() { return this.up || this.t < END - .22; } // both hands are on it
  get long() { return CHARGE / (1 + .6 * (this.St.jab || 0)); }
  get charge() { return this.up ? cl((this.ct - .10) / (this.long - .10), 0, 1) : 0; }
  stop(quiet) { if (this.up) { if (this.net) this.net.all('q', ['a', this.round, 1]); if (!quiet) this.G.au.play('axeDown'); } this.up = false; this.done = true; this.ct = 0; this.G.au.blaze?.(0); const v = this.G.vm; if (v?.axe) v.axe.drop(); const b = this.G.body3?.(); if (b) b.axeDown(); if (this.bar) this.bar.className = 'sun'; }

  // ── one frame before the bullets move
  update(dt, alive, held) {
    const G = this.G, vm = G.vm; this.cd -= dt; this.t += dt; if (!alive || !this.St.axe) { if (this.up || vm.axe.on) this.stop(alive); this.fly(dt); return; }
    if (!this.up && this.cd <= 0 && (held || this.P.buf > 0)) { this.P.buf = 0; this.up = true; this.ct = 0; this.full = false; vm.axe.raise(); G.body3().axeUp(this.long); G.au.play('axeUp'); G.au.blaze(this.long); if (this.net) this.net.all('q', ['a', this.round, 0]); }
    if (this.up) {
      this.ct += dt; const c = this.charge; vm.axe.c = c; G.body3().axeC = c; if (c > .5) G.C.shake = Math.max(G.C.shake, .05 * (c - .5) * 2);
      if (c >= 1 && !this.full) { this.full = true; G.au.play('axeFull'); vm.axe.full(); G.C.punch += 3; G.C.shake += .18; this.P.wave(G.cam.position.clone().addScaledVector(this.P.look(), 2.2), this.P.look(), 2.6, 0xff9a30, .34); }
      if (c >= 1 || c > .35 && Math.random() < c) G.view.glow?.(G.cam.position.clone().addScaledVector(this.P.look(), .8), .17 * c * c, FIRE); // it lights up the room you stand in
      if (!held && this.ct >= RAISE) this.swing(c);
    }
    if (!this.done && this.t >= HIT) { this.done = true; this.connect(); }
    this.fly(dt);
  }
  swing(c) {
    const G = this.G, tilt = this.tilt = c >= 1 ? 1.08 : TILT[this.n++ % TILT.length]; this.up = false; this.c = c; this.t = 0; this.done = false; this.cd = this.P.cd0 = REST / (1 + .5 * (this.St.jab || 0)); this.P.cd = this.cd; this.P.swung(); G.au.blaze(0); G.vm.axe.swing(tilt, c); G.body3().cleave(tilt, c); G.au.play('axeSwing', c); G.C.punch += 4 + 7 * c; this.bar.className = 'sun';
    if (this.net) this.net.all('q', ['a', this.round, 2, f2(tilt), f2(c)]);
  }
  // ── the moment the edge comes through
  connect() {
    const G = this.G, L = G.rules(), St = this.St, c = this.c, e = G.cam.position.clone(), d = this.P.look(), rt = V().crossVectors(d, UP); if (!L) return; if (rt.lengthSq() < 1e-6) rt.set(1, 0, 0); rt.normalize(); const up = V().crossVectors(rt, d).normalize(), wall = G.W.ray(e, d, (REACHX * long(this.St)) + .4), max = Math.min((REACHX * long(this.St)), wall && !wall.box.glass ? wall.t + .3 : (REACHX * long(this.St))), hits = new Map(), cut = rt.clone().multiplyScalar(-Math.cos(this.tilt)).addScaledVector(up, -Math.sin(this.tilt));
    for (const [a, b] of ARC) { const q = v1.copy(d).multiplyScalar(Math.cos(a)).addScaledVector(rt, Math.sin(a)).addScaledVector(up, b).normalize().clone(), far = a || b ? G.W.ray(e, q, max) : null; for (const r of L.R.values()) { if (r.dead || hits.has(r.id)) continue; const h = r.av.ray(e, q, far && !far.box.glass ? Math.min(max, far.t + .2) : max, .30); if (h) hits.set(r.id, { t: h.t, p: e.clone().addScaledVector(q, Math.max(h.t, .6)) }); } }
    const k = St.fists || 0, pw = St.pw || {}, more = 1 + .6 * k + .15 * (St.jab || 0) + .35 * (pw.upper || 0) + .9 * (pw.bayonet || 0), H = hitOf(c), out = d.clone().setY(Math.max(d.y, .16)).normalize(); this.more = more; let first = true;
    for (const [id, h] of hits) {
      const foe = L.R.get(id), cap = c >= 1 ? 1e4 : .85 * (foe.St?.hp || 100), dmg = Math.min(H.dmg * more, cap), down = (foe.hp ?? 999) <= dmg; L.strike(id, 'body', dmg, h.p, down ? cut.clone().multiplyScalar(.5).add(d).normalize() : out, { kick: Math.min(H.kick * (1 + .3 * k), 60), plain: true, quiet: true, axe: 1, punch: 1, ...(pw.upper && { fx: [['up', 19 + 3 * pw.upper]] }) });
      if (pw.upper) L.pw.cast('upper', h.p); if (!down) G.gore.hit(h.p, d, 'body', 1 + 1.6 * c, 1.4, cut); G.mark(false, true); this.bite(h.p, d, cut, c, first); if (this.net) this.net.all('q', ['a', this.round, 3, ...h.p.toArray().map(f2), ...d.toArray().map(f3), ...cut.toArray().map(f3), f2(c)]); first = false;
    }
    if (hits.size) { G.au.play('axeHit', c); G.vm.axe.hit(c); this.P.freeze(.08 + .11 * c); G.C.shake += .4 + .7 * c; if (hits.size > 1) G.call('CLEAN SWEEP'); return; }
    const near = wall && wall.t < (REACHX * long(this.St)) * .62; if (G.gore.graze(e, d, max, 90, true)) { G.au.play('axeHit', c * .5); this.bite(e.clone().addScaledVector(d, 1.4), d, cut, c * .5, false); this.P.freeze(.06); }
    else if (near) { this.P.wall(wall, d, .7 + .7 * c); G.vm.axe.hit(.5 + .3 * c); G.au.play('axeWall', c); if (c > .3) this.scorch(wall.p, wall.n, c); }
    if (c >= 1) this.loose(e, d, wall, true);
  }
  // ── the sun tears loose
  loose(e, d, wall, own) {
    const G = this.G, p = e.clone().addScaledVector(d, Math.min(1.35, wall ? Math.max(.2, wall.t - SUN.r) : 9)), s = { p, d: d.clone(), t: 0, end: SUN.life, tick: .12, own, sd: Math.random() * 20, dot: 0 }; this.add(s); if (own) { G.vm.axe.let(); G.au.play('sunThrow'); G.C.punch += 4; G.C.shake += .25; if (this.net) this.net.all('q', ['a', this.round, 4, ...p.toArray().map(f2), ...d.toArray().map(f3)]); } else G.au.playAt('sunThrow', 1, p, G.cam, 70);
    G.view.flash(p, 1.3, FIRE); this.P.wave(p.clone().addScaledVector(d, .6), d, 2.8, 0xff9a30, .4); G.fx.ring(p, d, 1.9, 0xffb040, .36, .9); for (let i = 0; i < 34; i++) this.ember(p, v1.copy(d).multiplyScalar(3 + 9 * Math.random()).add(v2.set(R(3), R(3), R(3))), .5 + Math.random() * .5, .016); return s;
  }
  add(s) { const v = this.pool.find(p => !p.s) || this.pool.reduce((a, b) => a.s.t > b.s.t ? a : b); if (v.s) this.suns = this.suns.filter(x => x !== v.s); v.s = s; s.v = v; v.m.material.uniforms.sd.value = v.f.material.uniforms.sd.value = s.sd; this.suns.push(s); }
  ember(p, v, life, size) { this.G.fx.glow.add({ x: p.x, y: p.y, z: p.z, vx: v.x, vy: v.y, vz: v.z, g: -.8, drag: 1.7, st: .03, size: size * (.6 + .8 * Math.random()), r: 4.4, gr: 1.6 + Math.random(), b: .3, life }); }
  fly(dt) {
    const G = this.G, Q = this.q; Q.begin(dt); if (!this.suns.length || !(dt > 0)) { if (!this.suns.length) this.hush(); Q.end(); if (this.suns.length) for (const s of this.suns) this.draw(s, 0); return; }
    this.suns = this.suns.filter(s => { const on = drift(s, still.F.length && !s.stay ? ease(s.p, Math.min(dt, .05), 2.5, 0, s.own ? still.me : s.who) : Math.min(dt, .05), (p, d, l) => { let h = G.W.ray(p, d, l); if (h && h.box.glass) { h.box.off = true; G.shatter(h.box, h.p, d.clone().multiplyScalar(7)); h = null; } return h; }); if (s.wall && !s.told) { s.told = true; G.au.playAt('sunWall', 1, s.p, G.cam, 60); this.scorch(s.wall.p, s.wall.n, .8); } if (s.own) this.burn(s, dt); this.draw(s, dt); if (!on) this.out(s); return on; });
    let best = null, bd = 1e9; for (const s of this.suns) { const D = s.p.distanceTo(G.cam.position); if (D < bd) { bd = D; best = s; } } if (best) { lamp(best.p, 1.5 * cl(best.t * 5, 0, 1) * cl((best.end - best.t) * 4, 0, 1)); G.view.glow(best.p, .70 + .10 * Math.sin(best.t * 9), FIRE); G.au.sun(best.p, G.cam); } this.loud = !!best; Q.end();
  }
  hush() { if (this.loud) { this.loud = false; this.G.au.sun(null, this.G.cam); } }
  burn(s, dt) { // whoever is near it, and can be seen from it
    const G = this.G, L = G.rules(); s.tick -= dt; if (s.tick > 0 || !L || !L.fighting) return; s.tick += SUN.tick; s.on = []; for (const r of L.R.values()) { if (r.dead) continue; const S = r.t ? BIG : r.St.size, c = r.av.pos.clone().setY(r.av.pos.y + .95 * S), d = c.clone().sub(s.p), D = d.length(), far = Math.max(0, D - .45 * S); if (far > SUN.area) continue; d.divideScalar(D || 1); if (G.W.ray(s.p, d, D - .3)) continue; L.strike(r.id, 'body', mix(SUN.near, SUN.far, far / SUN.area) * (this.more || 1) ** .5, c, d, { plain: true, quiet: true, sun: 1, col: '#ffb347' }); s.on.push(r); }
    if (s.on.length) { G.mark(false, false); G.au.playAt('sizzle', .7, s.p, G.cam, 45); }
  }
  draw(s, dt) {
    const G = this.G, { m, f } = s.v, born = 1 - (1 - cl(s.t / .22, 0, 1)) ** 3, left = s.end - s.t, die = cl(left / .30, 0, 1), swell = 1 + (left < .55 ? .22 * Math.sin((.55 - left) * 26) : 0), r = SUN.r * (.18 + .82 * born) * (.25 + .75 * die) * swell, Q = this.q, D = s.p.distanceTo(G.cam.position); m.set(s.p, r, 1, .02 + .5 * (1 - born) + (left < .5 ? .5 * (1 - left / .5) : 0)); Q.put(0, s.p, s.p, r * 7.5, [1.25, .44, .07], .17 * cl(D / 4, .25, 1));
    if (dt) { const w = (s.gd = (s.gd || 0) - dt) < 0; if (w) { s.gd = .06; const h = G.W.ray(s.p, DOWN, SUN.area); s.fl = h && !h.box.glass && h.n.y > .5 ? h : null; } if (s.fl) { f.position.copy(s.fl.p).addScaledVector(s.fl.n, .02); f.quaternion.setFromUnitVectors(UP, s.fl.n); const H = s.p.y - s.fl.p.y; f.scale.setScalar(Math.sqrt(Math.max(.2, SUN.area ** 2 - H * H)) * born); } f.visible = !!s.fl; }
    f.material.uniforms.k.value = born * die * .85; if (!dt) return; const near = D < 45 ? 1 : .4;
    // loops of fire that rise from its face and fall back
    s.arcs ||= []; if (s.arcs.length < 5 && Math.random() < dt * 9 * near) { const a = V(R(), R(), R()).normalize(), b = a.clone().add(V(R(), R(), R()).multiplyScalar(.9)).normalize(); s.arcs.push({ a, b, t: 0, d: .5 + Math.random() * .6, h: .5 + Math.random() * .8 }); } s.arcs = s.arcs.filter(o => { o.t += dt; const u = o.t / o.d; if (u >= 1) return false; const H = Math.sin(u * Math.PI) * o.h, al = Math.sin(u * Math.PI) ** .6; let q = null; for (let i = 0; i <= 9; i++) { const k = i / 9, p = V().copy(o.a).lerp(o.b, k).normalize().multiplyScalar(r * (.96 + H * Math.sin(k * Math.PI) ** .8)).add(s.p); if (q) Q.put(3, q, p, r * .085 * (1.2 - .5 * Math.sin(k * Math.PI)), [1.5, .5, .08], al); q = p; } return true; });
    // embers and shreds of flame it leaves behind
    for (let i = Math.floor(dt * 70 * near + Math.random()); i > 0; i--) { const a = v3.set(R(), R(), R()).normalize(); this.ember(v1.copy(s.p).addScaledVector(a, r * .95), v2.copy(a).multiplyScalar(.5 + 1.6 * Math.random()).addScaledVector(s.d, s.stay ? 0 : -.6).add(v3.set(0, .5, 0)), .5 + Math.random() * .8, .013); }
    if (Math.random() < dt * 26 * near) { const a = v3.set(R(), R(), R()).normalize(), p = v1.copy(s.p).addScaledVector(a, r * .8); G.rockets.puffs.add({ x: p.x, y: p.y, z: p.z, vx: a.x * .5 + s.d.x * 2, vy: a.y * .5 + .5, vz: a.z * .5 + s.d.z * 2, drag: 1.2, rise: 1.2, s0: r * .5, s1: r * 1.1, life: .45 + Math.random() * .3, heat: .95, cool: 1.9, alpha: .22, tone: .3 }); }
    // tongues that lick over to whoever it is burning
    for (const x of s.on || []) if (!x.dead && Math.random() < dt * 34) { const c = v1.copy(x.av.pos).setY(x.av.pos.y + BIG * (.4 + 1.1 * Math.random())), d = v2.copy(c).sub(s.p), l = d.length(); d.divideScalar(l || 1); const a = v3.copy(s.p).addScaledVector(d, r * .9), v = Math.max(l - r, .5) * 3.2; G.rockets.puffs.add({ x: a.x, y: a.y, z: a.z, vx: d.x * v, vy: d.y * v, vz: d.z * v, drag: 1.4, rise: .8, s0: .10, s1: .40, life: .42, heat: 1.15, cool: 1.7, alpha: .42, tone: .3 }); this.ember(c, v3.set(R(1), 1.5 + Math.random(), R(1)), .5, .012); }
  }
  out(s) { const G = this.G, p = s.p; s.v.m.visible = s.v.f.visible = false; s.v.s = null; G.au.playAt('sunOut', 1, p, G.cam, 60); G.view.flash(p, 1.5, FIRE); G.fx.ring(p, v1.copy(G.cam.position).sub(p).normalize().clone(), 2.4, 0xffa040, .34, .8); G.fx.glow.add({ x: p.x, y: p.y, z: p.z, size: .8, grow: -5, r: 5, gr: 3.4, b: 1.8, life: .15 }); for (let i = 0; i < 46; i++) { const a = v3.set(R(), R(), R()).normalize(); this.ember(p, v2.copy(a).multiplyScalar(3 + 8 * Math.random()), .4 + Math.random() * .8, .016); } for (let i = 0; i < 7; i++) G.rockets.puffs.add({ x: p.x, y: p.y, z: p.z, vx: R(2.4), vy: R(2.4), vz: R(2.4), drag: 3, rise: .8, s0: .2, s1: .9, life: .7 + Math.random() * .5, heat: .8, cool: 2.4, alpha: .3, tone: .3 }); }
  // ── hits
  bite(p, d, cut, c, big) { // steel and fire going through somebody
    const G = this.G, P = this.P; P.impact(p, d, .8 + .9 * c, 0xff8a24); G.punch.bat.star(p.clone().addScaledVector(d, -.35), 1.0 + .9 * c, 0xffc878, .11 + .03 * c); G.punch.bat.lash(p, { side: cut, d }, { c: 0xffc061, r: 2.6 + 1.6 * c, n: 30, glow: [4.4, 1.7, .3] }); if (c > .5) G.view.flash(p, 1.6, FIRE);
    if (big && c >= 1) { P.flash = Math.max(P.flash, .12); P.wave(p.clone().addScaledVector(d, 1.6), d, 4.2, 0xffa038, .46, .04); P.wave(p.clone().addScaledVector(d, 3.4), d, 3.0, 0xffd090, .5, .10); G.fx.ring(p, d, 3.6, 0xffb040, .4, .9); }
    for (let i = 0; i < 16 + 50 * c; i++) { const s = 5 + Math.random() * 17 * (.5 + c * .5); this.ember(p, v1.copy(cut).multiplyScalar(s * (.2 + Math.random())).addScaledVector(d, s * .5 * Math.random()).add(v2.set(R(2.4), R(2.4) + 1, R(2.4))), .25 + Math.random() * .6, .015); }
  }
  scorch(p, n, c) { const G = this.G; for (let i = 0; i < 10 + 34 * c; i++) this.ember(p, v1.copy(n).multiplyScalar(2 + 6 * Math.random()).add(v2.set(R(4), R(4) + 1.5, R(4))), .3 + Math.random() * .6, .014); G.fx.ring(p.clone().addScaledVector(n, .03), n, 1.2 + 1.4 * c, 0xff9030, .4, .8); G.view.flash(p, .9 * c, FIRE); for (let i = 0; i < 5; i++) G.rockets.puffs.add({ x: p.x, y: p.y, z: p.z, vx: n.x * 1.5 + R(1.4), vy: n.y * 1.5 + R(1.4) + .4, vz: n.z * 1.5 + R(1.4), drag: 3, rise: 1, s0: .12, s1: .7, life: .6 + Math.random() * .4, heat: 1, cool: 2.2, alpha: .34, tone: .28 }); }

  // ── somebody else's axe
  theirs(r, d) {
    const G = this.G, k = d[2], n = d.slice(3); if (r.dead || !n.every(Number.isFinite)) return; const V3 = i => V(n[i], n[i + 1], n[i + 2]), unit = i => { const q = V3(i); return q.lengthSq() > .5 ? q.normalize() : null; };
    if (k === 0) { r.av.axeUp(CHARGE / (1 + .6 * (r.St.jab || 0))); G.au.playAt('axeUp', 1, r.av.head, G.cam, 40); } else if (k === 1) r.av.axeDown();
    else if (k === 2 && n.length === 2) { r.av.cleave(cl(n[0], 0, 1.6), cl(n[1], 0, 1)); G.au.playAt('axeSwing', cl(n[1], 0, 1), r.av.head, G.cam, 55); }
    else if (k === 3 && n.length === 10) { const p = V3(0), q = unit(3), c = unit(6); if (q && c && p.distanceTo(r.av.pos) < 16) { const h = cl(n[9], 0, 1); G.au.playAt('axeHit', h, p, G.cam, 120); G.gore.hit(p, q, 'body', 1 + 1.6 * h, 1.4, c); G.punch.bat.star(p, 1.4 + h, 0xffc060, .15); G.fx.ring(p, q, 2.6, 0xffb040, .36, .8); G.view.flash(p, 1.2 * h, FIRE); for (let i = 0; i < 40; i++) { const s = 4 + Math.random() * 14; this.ember(p, v1.copy(c).multiplyScalar(s).add(v2.set(R(3), R(3) + 1, R(3))), .3 + Math.random() * .6, .015); } } }
    else if (k === 4 && n.length === 6) { const p = V3(0), q = unit(3); if (q && p.distanceTo(r.av.pos) < 16) { r.av.axeSun = 0; const s = this.loose(p.clone().addScaledVector(q, -1.35), q, null, false); s.p.copy(p); s.who = r.id; } }
  }
  // ── in real time
  frame(dt) { clock.value = (clock.value + dt) % 900; SUNLIT.value.w *= Math.exp(-22 * dt); const has = !!this.St.axe; if (has !== this.has) { this.has = has; this.P.el.classList.toggle('axe', has); } if (this.up) { const c = this.charge; this.bar.className = c >= 1 ? 'sun on full' : 'sun on'; this.bar.firstChild.style.transform = `scaleX(${c})`; } }
}
