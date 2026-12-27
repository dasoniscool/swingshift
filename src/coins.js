// The revolver's coins. Right click tosses one ahead of you; a bullet that meets it jumps to your next coin, and from the last one straight to the nearest opponent.
// Only your own coins catch your bullets. Everybody sees everybody's: the toss and every jump are sent, the coin's flight is worked out on each computer.
import * as T from 'three';
import { BIG } from './size.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v = V(), d = V(), UP = V(0, 1, 0), cl = T.MathUtils.clamp, f2 = n => Math.round(n * 100) / 100, num = a => a.every(Number.isFinite), R = a => (Math.random() * 2 - 1) * a;
const G0 = 21, SIZE = 8.5, LIFE = 3.6, BACK = 2.4, WAIT = .12, FAR = 70, GOLD = [1, .72, .16]; // gravity, how big a coin is in the world, seconds in the air, seconds until you have a new one, how long the bullet sits in a coin before it goes on, longest jump
export const RICO = 55; // how fast a bullet flies once it has touched a coin, m/s: slow enough to see it coming and step aside
export const BONUS = [1, 1.45, 1.9, 2.35, 2.8, 3.2]; // what a shot is worth after so many coins
export class Coins {
  constructor(G) { this.G = G; this.list = []; this.chain = []; this.air = []; this.pool = []; this.id = 0; this.n = 3; this.fill = 0; this.cd = 0; this.t = 0; this.pips = null; }
  get St() { return this.G.rules()?.St; } get max() { return 3 + (this.St?.coins || 0); }
  reset() { for (const c of this.list) this.free(c); this.list = []; this.chain = []; this.air = []; this.n = this.max; this.fill = 0; this.cd = 0; }
  make() { const m = this.pool.pop() || this.G.models.Coin.clone(); if (!m.userData.lit) { m.userData.lit = 1; m.traverse(o => { if (o.isMesh) { o.material = (Coins[o.material.name] ||= Object.assign(o.material.clone(), { emissive: new T.Color(.55, .30, .04), emissiveIntensity: 1 })); o.castShadow = true; } }); } m.scale.setScalar(SIZE); m.visible = true; this.G.scene.add(m); return m; }
  free(c) { this.G.scene.remove(c.m); this.pool.push(c.m); }
  add(p, vel, who, id) { const m = this.make(), c = { p: p.clone(), v: vel.clone(), who, id, t: 0, m, a: Math.random() * 6, w: 17 + Math.random() * 5, ax: V(R(1), R(.3), R(1)).normalize(), b: 0 }; this.list.push(c); if (this.list.length > 40) this.free(this.list.shift()); return c; }
  // ── mine
  toss() {
    if (this.cd > 0) return false; const G = this.G, P = G.P; if (this.n < 1) { G.au.play('coinNone'); this.cd = .2; this.shake = 1; return false; } this.n--; this.cd = .16; G.vm.rev.flick(); G.body.toss(); G.au.play('coinToss');
    const c = G.cam, dir = c.getWorldDirection(d).clone(), side = V(1, 0, 0).applyQuaternion(c.quaternion), p = c.position.clone().addScaledVector(dir, .75).addScaledVector(side, -.30).add(V(0, -.22, 0)), vel = dir.clone().multiplyScalar(12.5).addScaledVector(side, .75).add(V(0, 6.4, 0)).addScaledVector(P.vel, .85), w = G.W.ray(c.position, v.copy(p).sub(c.position).normalize(), p.distanceTo(c.position) + .1); if (w) p.copy(c.position).addScaledVector(dir, .1);
    const id = this.id = (this.id + 1) % 1e6; this.add(p, vel, null, id); this.tell([0, id, ...p.toArray().map(f2), ...vel.toArray().map(f2)]); return true;
  }
  tell(a) { const O = this.G.rules(); if (O?.linked && O.level) O.net.all('q', ['c', O.S.round, ...a]); }
  // is one of my coins on this line, with nobody and nothing in front of it?
  struck(o, dir) {
    let best = null, bt = 1e9; for (const c of this.list) { if (c.who || c.gone || c.hold) continue; const L = v.copy(c.p).sub(o), t = L.dot(dir); if (t < .2 || t > bt || t > 120) continue; const off = Math.sqrt(Math.max(L.lengthSq() - t * t, 0)); if (off > .34 + .013 * t) continue; const l = L.length(); if (this.G.W.ray(o, L.clone().divideScalar(l), l - .25)) continue; best = c; bt = t; }
    if (!best) return null; const h = this.G.rules()?.ray?.(o, dir, bt - .3, null); return h && !h.dead ? null : best;
  }
  shoot(c, muzzle, dir) { this.hit(c, muzzle, { n: 0, dir: dir.clone(), used: [], first: true }); }
  hit(c, from, ch) { // the bullet reaches coin c
    const at = c.p.clone(); ch.n++; ch.used.push(c.id); this.pop(c, ch.n); this.line(from, at, ch.n); this.tell([1, c.id, ...from.toArray().map(f2), ...at.toArray().map(f2), ch.n]); ch.at = at; ch.w = WAIT; if (ch.first) { ch.first = false; this.chain.push(ch); }
  }
  // on to another coin, which hangs in the air until the bullet gets there. ch: my own bullet; without it, somebody else's
  send(a, c, n, ch) { const b = c.p.clone(), l = Math.max(a.distanceTo(b), .3); c.hold = true; if (ch) { ch.n = n; ch.used.push(c.id); ch.w = 1e9; this.tell([1, c.id, ...a.toArray().map(f2), ...b.toArray().map(f2), n]); } this.line(a, v.copy(b).sub(a).multiplyScalar(.02).add(a).clone(), n); this.air.push({ a: a.clone(), b, l, s: 0, c, n, ch, ln: this.G.bullets.list.at(-1) }); }
  glide(q, dt) { q.s = Math.min(q.s + RICO * dt, q.l); const p = q.a.clone().lerp(q.b, q.s / q.l), L = q.ln, e = L.path?.at(-1); if (e) { e.p.copy(p); L.p.copy(p); e.s = L.s = L.last = Math.max(q.s, .02); L.dead = 0; L.fade = 1; } this.G.fx.glow.add({ x: p.x, y: p.y, z: p.z, size: .20, grow: -1.4, r: 7, gr: 4.8, b: 1.2, life: .10 }); if (q.s < q.l) return true; this.pop(q.c, q.n); if (q.ch) { q.ch.at = q.b; q.ch.w = WAIT; } return false; }
  pop(c, n) { const G = this.G, p = c.p, near = p.distanceTo(G.cam.position); c.gone = true; G.au.playAt('rico', n, p, G.cam, 140, .25); const f = d.copy(G.cam.position).sub(p).normalize().clone(); G.fx.ring(p, f, 1.5 + .25 * n, 0xffd24a, .28, 1); G.fx.ring(p, f, .7, 0xffffff, .16, 1); G.fx.sparks(p, UP, 22, 13, null, false); G.view.flash(p, 1.6);
    G.fx.glow.add({ x: p.x, y: p.y, z: p.z, size: .55, grow: -3, r: 8, gr: 5.4, b: 1.6, life: .12 }); for (let i = 0; i < 14; i++) G.fx.glow.add({ x: p.x, y: p.y, z: p.z, vx: R(9), vy: R(9) + 2, vz: R(9), g: 12, drag: 1.6, st: .04, size: .022, r: 5, gr: 3.4, b: .8, life: .35 + Math.random() * .3 }); if (near < 40) G.C.shake += .06; }
  line(a, b, n) { const G = this.G; G.bullets.line([a, b], { col: GOLD, vis: 4.2 + n * .4, rad: .018 + .008 * n, hit: 1, speed: 190, bounce: 0 }); }
  jump(ch) {
    const G = this.G, O = G.rules(); let next = null, m = FAR; for (const c of this.list) { if (c.who || c.gone || c.hold) continue; const l = c.p.distanceTo(ch.at); if (l < m && !this.wall(ch.at, c.p)) { m = l; next = c; } } if (next) { this.send(ch.at, next, ch.n + 1, ch); return true; }
    let to = null; const seen = []; if (O?.pw) for (const f of O.pw.foes(O.me)) { const l = f.c.distanceTo(ch.at); if (l < FAR && !this.wall(ch.at, f.c)) seen.push([l, f]); } seen.sort((a, b) => a[0] - b[0]); const many = seen.length ? 1 + (this.St?.twofer || 0) : 1; // Loose Change: the next person, or the same one again
    for (let i = 0; i < many; i++) { to = (seen[i] || seen[0])?.[1]; const lead = to?.vel && Number.isFinite(to.vel.x + to.vel.z) ? V(to.vel.x, 0, to.vel.z).clampLength(0, 20).multiplyScalar(to.c.distanceTo(ch.at) / RICO) : V(), aim = to ? to.c.clone().add(lead).sub(ch.at).normalize() : ch.dir; /* where they will be if they just keep running: turn or jump and it misses */ O.boost = { mul: (BONUS[Math.min(ch.n, 5)] + (ch.n * (this.St?.rico || 0))) * (i ? .6 : 1), n: to ? ch.n : 0 }; try { O.shot(ch.at.clone(), aim.clone(), ch.at.clone()); } finally { O.boost = null; } } G.au.playAt('ricoGo', ch.n, ch.at, G.cam, 120, .2); return false;
  }
  wall(a, b) { d.copy(b).sub(a); const l = d.length(); return !!this.G.W.ray(a, d.clone().divideScalar(l || 1), Math.max(l - .4, .01)); }
  // ── theirs
  theirs(r, m) {
    if (!num(m.slice(1))) return; const id = m[3]; if (m[2] === 0 && m.length === 10) { const p = V(m[4], m[5], m[6]); if (p.distanceTo(r.av.pos) > 12) return; r.av.toss?.(); this.add(p, V(m[7], m[8], m[9]).clampLength(0, 90), r.id, id); this.G.au.playAt('coinToss', 1, p, this.G.cam, 45); return; }
    if (m[2] === 2) return r.av.show(m[3]); if (m[2] !== 1 || m.length !== 11) return; const a = V(m[4], m[5], m[6]), b = V(m[7], m[8], m[9]), n = cl(m[10], 1, 9), c = this.list.find(c => c.who === r.id && c.id === id), G = this.G; const first = n === 1, k = c || { p: b }; k.p.copy(b); if (!first) return this.send(a, k, n, null); this.pop(k, n); this.line(r.av.muzzle, b, n);
    { r.av.shoot(); if (!r.St.quiet) G.au.playAt('rev', 1, a, G.cam, 170); G.view.flash(r.av.muzzle, 1.6); G.fx.sparks(r.av.muzzle, d.copy(b).sub(a).normalize(), 5, 11, r.av.vel); }
  }
  // ── every frame
  update(dt, on) {
    const G = this.G, W = G.W; this.t += dt; this.cd -= dt; if (this.n < this.max) { this.fill += dt * (this.St?.mint || 1) * Math.sqrt(this.St?.reload || 1) / BACK; if (this.fill >= 1) { this.fill = 0; this.n++; if (on) G.au.play('coinBack'); } } else { this.fill = 0; this.n = Math.min(this.n, this.max); }
    for (const ch of this.chain) { ch.w -= dt; if (ch.w <= 0) ch.done = !this.jump(ch); } this.chain = this.chain.filter(c => !c.done); this.air = this.air.filter(q => this.glide(q, dt));
    for (const c of this.list) { if (c.gone) continue; if (c.hold) { c.a += c.w * 2 * dt; c.m.quaternion.setFromAxisAngle(c.ax, c.a); c.m.position.copy(c.p); continue; } c.t += dt; c.v.y -= G0 * dt; const l = c.v.length() * dt, h = W?.ray(c.p, v.copy(c.v).normalize(), l + .09); if (h) { if (c.b++ > 1 || c.v.length() < 3) { c.gone = true; if (!c.who) G.au.playAt('coinDrop', .6, c.p, G.cam, 30); G.fx.sparks(c.p, UP, 5, 3, null, false); continue; } c.p.addScaledVector(v, Math.max(h.t - .09, 0)); const k = c.v.dot(h.n); c.v.addScaledVector(h.n, -1.45 * k).multiplyScalar(.62); G.au.playAt('coinDrop', 1, c.p, G.cam, 35); } else c.p.addScaledVector(c.v, dt);
      if (c.t > LIFE) c.gone = true; c.a += c.w * dt; c.m.position.copy(c.p); c.m.quaternion.setFromAxisAngle(c.ax, c.a); if ((c.gl = (c.gl || 0) - dt) < 0) { c.gl = .028; const tw = .7 + .5 * Math.abs(Math.sin(c.a)); G.fx.glow.add({ x: c.p.x, y: c.p.y, z: c.p.z, size: .10 * tw, grow: -.35, r: 3.2 * tw, gr: 2.1 * tw, b: .5, life: .20 }); } }
    this.list = this.list.filter(c => !c.gone || (this.free(c), false));
  }
  hud(on) { // the coins you still have, next to the rounds
    const el = document.querySelector('#coins'); if (!el) return; if (this.hon !== on) { this.hon = on; el.className = on ? 'on' : ''; } if (!on) return; if (this.hm !== this.max) { this.hm = this.max; el.innerHTML = '<u></u>'.repeat(this.max); this.hs = null; } const k = this.n + Math.round(this.fill * 20) / 21; if (k === this.hs) return; this.hs = k; [...el.children].forEach((u, i) => { u.className = i < this.n ? 'f' : ''; u.style.setProperty('--k', i === this.n ? this.fill : 0); });
  }
}
