// The two swords on one chain: they take the place of the punch. F: right, left, throw, then both together, once round and another throw. 25 for a slash, 40 for the thrown sword. Whoever it bites is dragged back on the chain into a cut that never misses, 20 more.
// If it bites nobody the chain brings it home in a quarter of a second, from wherever it is. It flies exactly where you look and nowhere else.
import * as T from 'three'; import { BIG, long } from './size.js'; import { REACH } from './punch.js'; import { MOVES, ORDER, PULLED, BACKED, PULL, SLICE, REEL, HOME, aimAt } from './twinswing.js'; import { Chain, HANG } from './chain.js'; import { Scythe } from './scythe.js'; import { sm } from './hamswing.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, R = (a = 1) => (Math.random() * 2 - 1) * a, UP = V(0, 1, 0), v1 = V(), v2 = V(), f2 = n => Math.round(n * 100) / 100, f3 = n => Math.round(n * 1000) / 1000;
export const CUT = 25, THROWN = 40, REELED = 20, FAR = 42, SPEED = 74, CHAIN = 2.2, NEAR = 1.85, WIDTH = .22, reachT = () => REACH * 1.2; // damage of a slash, of the thrown sword, of the cut at the end of the chain; metres it flies, metres a second; seconds until the order starts again; how close they are dragged; half the width of the thrown sword
const WIDE = [0, .16, -.16, .33, -.33, .50, -.50], SIDE = [0, .13, -.13, .26, -.26];
// where somebody on the chain is after t seconds, 0..1 of the way: a moment of resistance, then all at once
export const dragged = t => { const u = cl(t / PULL, 0, 1); return u < .28 ? .16 * sm(u / .28) : .16 + .84 * (1 - (1 - (u - .28) / .72) ** 2.2); };
const CUTS = [0, 1, 2, 3], THROW = 2.4; // the blows of the left button; seconds between two throws with the right one
export class Twin {
  constructor(G, punch) { this.G = G; this.P = punch; this.has = false; this.air = []; this.pool = []; this.later = []; this.mine = null; this.n = 0; this.reset(); }
  slot() { let c = this.pool.find(c => !c.busy); if (!c && this.pool.length < 5) this.pool.push(c = new Chain(this.G.scene, this.G.models)); c ||= this.pool[0]; c.busy = true; return c; }
  warm(show) { if (!this.pool.length && this.G.models?.Twin) this.pool.push(new Chain(this.G.scene, this.G.models)); this.pool[0]?.warm(show); }
  reset() { this.want = this.hcd = 0; this.t = 99; this.i = 0; this.cd = 0; this.n = 0; this.rest = 9; this.later.length = 0; this.mine = null; for (const a of this.air) this.end(a); this.air.length = 0; for (const c of this.pool) { c.hide(); c.busy = false; } this.out = null; this.stop(true); }
  get St() { return this.P.St; } get net() { return this.P.net; } get round() { return this.G.mp.S.round; } say(...m) { if (this.net) this.net.all('q', ['d', this.round, ...m]); }
  get busy() { return !!this.St.twin && (!!this.out || this.t < MOVES[this.i].end - .10); }
  get quick() { return 1 + .30 * (this.St.jab || 0); }
  get more() { const St = this.St, pw = St.pw || {}; return 1 + .6 * (St.fists || 0) + .15 * (St.jab || 0) + .35 * (pw.upper || 0) + .9 * (pw.bayonet || 0); }
  stop(all) { this.done = []; this.t = 99; this.later.length = 0; if (this.out) { const a = this.out; this.out = null; if (all) { this.end(a); this.air = this.air.filter(x => x !== a); } else this.home(a, a.p, false); this.say(3, ...a.p.toArray().map(f2)); } this.G.vm?.twin?.drop(true); this.G.body3?.()?.twinDown?.(); }
  end(a) { a.over = true; a.c.hide(); a.c.busy = false; if (a.r?.av) a.r.av.grabT = 0; }

  update(dt, alive, held, live = alive) { // live: still standing. alive: and free to do something
    const G = this.G, own = dt * this.St.pace; this.cd -= own; this.t += own; this.rest += dt; if (this.later.length) { const L = this.later; this.later = []; for (const x of L) (x.t -= own) > 0 ? this.later.push(x) : x.f(); } this.fly(dt); this.pulled(dt, live); if (!alive || !this.St.twin) { if (G.vm.twin?.on || this.out) this.stop(true); return; }
    const U = G.vm.twin; if (!U.onSnap) { U.onSnap = () => { G.au.play('twCatch'); G.C.shake += .16; G.C.punch -= 2; }; U.onJoin = () => G.au.play('twJoin'); }
    this.want -= dt; this.hcd -= dt; const q = Math.ceil(cl(this.hcd / (THROW / this.quick), 0, 1) * 30) / 30; if (q !== this.q) { this.q = q; this.P.el.style?.setProperty('--b', q); }
    if (!this.out && this.cd <= 0 && this.want > 0 && this.hcd <= 0) { this.want = 0; this.hcd = THROW / this.quick; this.begin(this.side = this.side === 4 ? 5 : 4); }
    if (!this.out && this.cd <= 0 && (held || this.P.buf > 0)) { this.P.buf = 0; if (this.rest > CHAIN) this.n = 0; const L = this.P.by === 'l' ? CUTS : ORDER, i = L[this.n % L.length]; this.n = (this.n + 1) % L.length; this.begin(i); } const S = MOVES[this.i]; S.hits.forEach(([h, k], j) => { if (!this.done[j] && this.t >= h && this.t < 90) { this.done[j] = 1; this.connect(k, j); } });
    if (S.away !== undefined && !this.done[0] && this.t >= S.away && this.t < 90) { this.done[0] = 1; this.launch(); }
  }
  hurl() { this.want = .45; } // the right button: the sword on its chain, without waiting for its turn
  begin(i) { const G = this.G, S = MOVES[i], P = G.P, q = this.St.pace; this.i = i; this.t = 0; this.rest = 0; this.done = []; this.cd = (S.away !== undefined ? 3 : S.end - .06) / this.quick; this.P.cd = this.P.cd0 = Math.min(this.cd, .6) / this.St.pace; G.vm.twin.swing(i); G.body3().twins(i); S.away !== undefined ? G.au.play('twWind', S.away / q) : G.au.play('twSwing', S.hits[0][0] / q); if (S.hits[1]) G.au.play('twSwing', S.hits[1][0] / q); G.C.punch += 1.2; this.say(0, i);
    this.later.push({ t: (S.away ?? S.hits[0][0]) - .07, f: () => { G.C.punch += 3; if (P.onGround && !P.sliding) { const d = this.P.look().setY(0); if (d.lengthSq() > .01) P.vel.addScaledVector(d.normalize(), 1.8); } } }); }
  frameOf(d, a = MOVES[this.i].cut) { const rt = V().crossVectors(d, UP); if (rt.lengthSq() < 1e-6) rt.set(1, 0, 0); rt.normalize(); const up = V().crossVectors(rt, d).normalize(), cut = rt.clone().multiplyScalar(-Math.cos(a)).addScaledVector(up, -Math.sin(a)); return { cut, side: V().crossVectors(cut, d).normalize() }; }
  // ── a slash arrives. k: how much of the damage (the full turn cuts twice)
  connect(k, j) {
    const G = this.G, L = G.rules(), St = this.St, e = G.cam.position.clone(), d = this.P.look(), RE = reachT() * long(St); if (!L) return; if (!j) { this.P.swung(true); G.builds?.blow(60); } const { cut, side } = this.frameOf(d, MOVES[this.i].hits[j]?.[2]), wall = G.W.ray(e, d, RE + .4), max = Math.min(RE, wall && !wall.box.glass ? wall.t + .3 : RE), hits = new Map();
    for (const b of SIDE) for (const a of WIDE) { const q = v1.copy(d).multiplyScalar(Math.cos(a)).addScaledVector(cut, Math.sin(a)).addScaledVector(side, b).normalize().clone(), far = a || b ? G.W.ray(e, q, RE) : null, m = a || b ? far && !far.box.glass ? far.t + .2 : RE : max; for (const r of L.R.values()) { if (r.dead || hits.has(r.id)) continue; const h = r.av.ray(e, q, m, .28); if (h) hits.set(r.id, e.clone().addScaledVector(q, Math.max(h.t, .6))); } }
    const pw = St.pw || {}, out = d.clone().multiplyScalar(.9).addScaledVector(cut, .45).setY(Math.max(d.y, .10)).normalize(); for (const [id, p] of hits) { const foe = L.R.get(id), dmg = CUT * k * this.more, down = (foe.hp ?? 999) <= dmg; this.cutUp(L, id, dmg, p, out, cut, e, { kick: 4, ...(pw.upper && { fx: [['up', 15 + 2 * pw.upper]] }) }); if (pw.upper) L.pw.cast('upper', p); this.flesh(p, d, cut, down ? 1.5 : 1, true); this.say(4, ...p.toArray().map(f2), ...d.toArray().map(f3), ...cut.toArray().map(f3), 1); }
    if (hits.size) { G.au.play('twHit'); G.vm.twin.hit(1); this.P.freeze(.045); G.C.shake += .26; }
    else if (G.gore.graze(e, d, max, 60, true)) { G.au.play('twHit', .6); this.flesh(e.clone().addScaledVector(d, 1.6), d, cut, .6, true); G.vm.twin.hit(.5, true); }
    else if (wall && wall.t < RE * .75) { G.vm.twin.hit(.7, true); if (wall.box.glass || L.box === wall.box || L.dum?.on && L.dum.box === wall.box) return this.P.wall(wall, d, .5); this.clang(wall.p, wall.n, cut, true); }
  }
  cutUp(L, id, dmg, p, out, cut, e, o) { const fans = Scythe.prototype.along.call(this, e, p, cut, id); return L.strike(id, 'body', dmg, p, out, { plain: true, quiet: true, twin: 1, ...(fans && { fans }), ...o }); }

  // ── it leaves the hand
  launch() {
    const G = this.G, e = G.cam.position.clone(), d = this.P.look(), a = this.throwOut(e, d, null); a.own = true; a.off.copy(this.hand(a)).sub(e); this.out = a; G.au.play('twThrow'); G.C.punch += 6; G.C.shake += .12; this.P.wave(e.clone().addScaledVector(d, 1.7), d, .5, 0xffb0a8, .16); this.say(1, ...e.toArray().map(f2), ...d.toArray().map(f3));
  }
  throwOut(o, d, r) { const a = { r0: r, who: r?.id, o: o.clone(), p: o.clone(), d: d.clone().normalize(), off: V(), s: 0, t: 0, st: 'out', spin: 0, tick: 0, c: this.slot(), seen: V(), vis: false }; const rt = V().crossVectors(a.d, UP); if (rt.lengthSq() < 1e-4) rt.set(1, 0, 0); a.x = rt.normalize(); a.dir = a.d.clone(); a.edge = V(0, -1, 0); this.air.push(a); return a; }
  // the fist the chain hangs from
  hand(a, o = V()) { const G = this.G; if (a.r0) { const av = a.r0.av; return o.copy(av.dbHand || av.head); } const F = G.vm.fig; if (F) return o.copy(G.body3().dbHand || F.muzzle); return G.vm.twin.mouth(G.cam, o); }
  size(a) { return a.r0 ? a.r0.av.size : this.St.size || BIG; }
  chest(r, o = V()) { if (r === 'me') { const P = this.G.P; return o.copy(P.pos).setY(P.pos.y + 1.12 * (P.K ? P.K.h / 1.8 : BIG)); } return o.copy(r.av.pos).setY(r.av.pos.y + 1.12 * (r.t ? BIG : r.av.size)); }
  fly(real) {
    if (!this.air.length || !(real > 0)) return; const G = this.G, L = G.rules(); this.air = this.air.filter(a => {
      const dt = real * ((a.r0 ? a.r0.St : this.St)?.pace || 1); /* the chain keeps the pace of whoever throws it */ if (a.over) return false; if (a.r0 && (a.r0.dead || !a.r0.av.vis) || a.t > 6) { this.end(a); return false; } a.t += dt; const Z = this.size(a), H = this.hand(a, v2).clone(); let hang;
      if (a.st === 'out') {
        const step = SPEED * dt, W = G.W.ray(a.p, a.d, step + .12); let hit = null; const max = W && !W.box.glass ? W.t : step; if (a.own && L?.R) for (const r of L.R.values()) { if (r.dead || r.t && r.t.state !== 'live') continue; const h = r.av.ray(a.p, a.d, hit ? hit.t : max, WIDTH); if (h && (!hit || h.t < hit.t)) hit = { t: h.t, r }; }
        if (hit) { a.p.addScaledVector(a.d, hit.t); this.bite(a, hit.r); } else if (W?.box.glass) { W.box.off = true; G.shatter(W.box, W.p, a.d.clone().multiplyScalar(11)); a.p.addScaledVector(a.d, step); } else if (W) { a.p.copy(W.p).addScaledVector(a.d, -.10); this.struckWall(a, W); } else a.p.addScaledVector(a.d, step); a.s += step; if (a.st === 'out' && a.s >= FAR) this.turn(a);
        a.spin += dt * 34; const k = Math.exp(-a.s / 5); a.seen.copy(a.p).addScaledVector(a.off, k); a.dir.copy(a.d); a.edge.copy(UP).negate().applyAxisAngle(a.d, a.spin); hang = HANG.out(a.t, a.s); if ((a.tick -= dt) < 0) { a.tick = .035; G.au.playAt('twLink', 1, a.own ? H : a.seen, G.cam, 34); }
      } else if (a.st === 'pull') {
        a.pt += dt; const r = a.r, gone = r === 'me' ? !this.mine : r.dead || r.t && r.t.state !== 'live'; if (gone || a.pt > .62) { if (!gone && a.pt > .62) this.rip(a); this.home(a, a.p, true); } else { if (a.own) this.carry(a, r, dt); const c = this.chest(r, v1).clone(), d = a.dir.copy(c).sub(H); if (d.lengthSq() > .04) d.normalize(); else d.copy(a.d); a.p.copy(c).addScaledVector(d, -.12 * Z); a.edge.copy(UP).negate(); }
        a.seen.copy(a.p); hang = HANG.pull(a.pt, a.seen.distanceTo(H)); if (a.own && !a.y2 && a.pt > .21) { a.y2 = 1; G.vm.twin.yank(1); G.au.play('twYank', 1); G.C.punch -= 3; }
      }
      if (a.st === 'back') { a.bt += dt; const k = cl(a.bt / a.bT, 0, 1), f = k ** 1.7; a.seen.copy(a.from).lerp(H, f); a.seen.y += Math.sin(k * Math.PI) * Math.min(a.L * .10, 1.6) * (a.whip ? 1 : .2); a.p.copy(a.seen); a.spin += dt * 46; a.dir.copy(a.from).sub(H); if (a.dir.lengthSq() < .01) a.dir.copy(a.d); a.dir.normalize().applyAxisAngle(a.x, a.whip ? Math.sin(k * 3.14) * 1.1 : 0); a.edge.copy(UP).negate().applyAxisAngle(a.dir, a.whip ? a.spin : 0); hang = HANG.back(a.bt, a.seen.distanceTo(H), a.bT); if (!a.whip) hang.wide *= .25; if (k >= 1) { this.end(a); if (this.out === a) this.out = null; if (!a.own) G.au.playAt('twCatch', 1, H, G.cam, 50); return false; } }
      const tail = v1.copy(a.seen).addScaledVector(a.dir, -.55 * Z).clone(); a.c.draw(H, tail, a.dir, a.edge, Z, hang || {}); this.glint(a, dt); return true; });
  }
  glint(a, dt) { if (a.st === 'pull') return; const G = this.G, g = G.fx.glow; for (let i = Math.floor(dt * 90 + Math.random()); i > 0; i--) g.add({ x: a.seen.x + R(.12), y: a.seen.y + R(.12), z: a.seen.z + R(.12), vx: R(.8), vy: R(.8), vz: R(.8), drag: 2, st: .02, size: .012, r: 2.6, gr: .5, b: .6, life: .16 + .2 * Math.random() }); }

  // ── it has somebody
  bite(a, r) {
    const G = this.G, L = G.rules(), p = a.p.clone(), dmg = THROWN * this.more, down = (r.hp ?? 999) <= dmg; const cut = this.frameOf(a.d).cut, shut = this.cutUp(L, r.id, dmg, p, a.d.clone().setY(Math.max(a.d.y, .05)).normalize(), cut, a.o, { kick: 0, fx: [['reel', f3(PULL / this.St.pace)]] }); this.flesh(p, a.d, cut, down ? 2 : 1.5, true, true); G.au.play('twHit', 1.2); G.au.playAt('twStick', 1, p, G.cam, 120); G.mark(false, true); this.say(2, r.id, ...p.toArray().map(f2), ...a.d.toArray().map(f3)); this.P.freeze(.05); G.C.shake += .3;
    if (down || shut === 'shut' || r.dead || r.t && r.t.state !== 'live') return this.turn(a, true); this.hook(a, r); a.at = r.av.pos.clone(); a.D = Math.max(a.at.distanceTo(G.P.pos), .1); this.i = PULLED; this.t = 0; this.done = []; this.cd = MOVES[PULLED].end - .16; this.rest = 0; G.vm.twin.swing(PULLED); G.vm.twin.yank(.8); G.body3().twins(PULLED); G.au.play('twYank', 0); this.later.push({ t: SLICE, f: () => this.slice(a, r) });
  }
  hook(a, r) { a.st = 'pull'; a.pt = 0; a.r = r; }
  // on my screen they are where my chain has them, whatever their own news says
  held(id) { const a = this.out; return a?.st === 'pull' && a.r?.id === id && a.pos ? a : null; }
  has1(id) { const a = this.out; return a?.st === 'pull' && a.r?.id === id; } // on my chain right now
  lose(id) { const a = this.out; if (a?.st === 'pull' && a.r?.id === id && a.pt < SLICE) { this.later.length = 0; this.turn(a, true); } }
  carry(a, r, dt) {
    const G = this.G, P = G.P, look = this.P.look().setY(0); if (look.lengthSq() < .01) look.set(0, 0, -1); look.normalize(); const f = dragged(a.pt), to = a.at.clone().sub(P.pos).setY(0); if (to.lengthSq() < .04) to.copy(look); to.normalize().lerp(look, .75 * f).normalize().multiplyScalar(NEAR); to.add(P.pos); const q = a.at.clone().lerp(to, f); q.y += Math.sin(f * Math.PI) * Math.min(.05 * a.D, .9); const c = P.pos.clone().setY(P.pos.y + 1), d = q.clone().setY(q.y + 1).sub(c), l = d.length(), w = l > .6 && G.W.ray(c, d.divideScalar(l).clone(), l + .3, { glass: false }); if (w && w.t < l) q.copy(c).addScaledVector(d, Math.max(w.t - .45, .5)).setY(q.y);
    const g = G.W.ray(q.clone().setY(q.y + .9), v1.set(0, -1, 0), 1.0, { glass: false }); if (g) q.y = Math.max(q.y, g.p.y); a.pos = q; r.av.pos.copy(q); r.av.grabT = .10; const t = r.t; if (t) { t.pos.copy(q); t.kv = null; t.lost = 0; t.grabT = .12; } if ((a.dust = (a.dust || 0) - dt) < 0 && g && a.pt < PULL) { a.dust = .03; G.fx.puff(q, UP, 2, 2, .12, .28); }
  }
  // the cut they were brought here for
  slice(a, r) {
    const G = this.G, L = G.rules(); if (this.out !== a || a.st !== 'pull' || r.dead || r.t && r.t.state !== 'live') return; this.i = PULLED; const d = this.P.look(), e = G.cam.position.clone(), p = this.chest(r).addScaledVector(d, -.25), { cut } = this.frameOf(d), dmg = REELED * this.more, down = (r.hp ?? 999) <= dmg; this.cutUp(L, r.id, dmg, p, d.clone().addScaledVector(cut, .5).setY(.25).normalize(), cut, e, { kick: 11 }); this.flesh(p, d, cut, 2.2, true, true); this.P.flash = Math.max(this.P.flash, down ? .12 : .06); this.P.freeze(down ? .12 : .085); G.C.shake += .55; G.C.punch += 7; G.au.play('twSlice'); G.vm.twin.hit(1); G.mark(false, true); this.say(4, ...p.toArray().map(f2), ...d.toArray().map(f3), ...cut.toArray().map(f3), 2);
  }
  rip(a) { const G = this.G; G.gore.hit(a.p, a.dir.clone().negate(), 'body', 1.2, 1.3); G.au.playAt('twRip', 1, a.p, G.cam, 60); }
  // ── and home again
  struckWall(a, w) { const G = this.G; this.clang(w.p, w.n, a.edge, a.own); if (a.own && w.box.bp) G.builds?.hit(w.box.bp, 60, w.p, w.n, a.d); else if (w.box && !w.box.tv && !w.box.bp) this.P.crack?.({ box: w.box, p: w.p, n: w.n }); this.turn(a); }
  // nobody on it: as fast as it can
  turn(a, fast) { if (a.st === 'back') return; const G = this.G; this.home(a, a.p, false); if (!a.own) return; this.say(3, ...a.p.toArray().map(f2)); this.i = BACKED; this.t = 0; this.done = []; this.cd = MOVES[BACKED].end - .26; this.rest = 0; G.vm.twin.swing(BACKED); G.body3().twins(BACKED); G.au.play('twBack'); G.C.punch -= 2; }
  home(a, p, hit) { if (a.r?.av) a.r.av.grabT = 0; a.st = 'back'; a.whip = !hit; a.bt = 0; a.from = a.seen.lengthSq() ? a.seen.clone() : p.clone(); a.L = a.from.distanceTo(this.hand(a, v2)); a.bT = hit ? Math.max(HOME - a.pt, .08) : REEL; if (!a.own) this.G.au.playAt('twBack', 1, a.p, this.G.cam, 70); }

  // ── somebody has me on theirs: dragged to them, whatever I was doing
  reeled(by, s) { const G = this.G, P = G.P; if (this.out) this.stop(true); this.mine = { by, t: 0, T: cl(s, .1, .8) }; if (P.hook.state !== 'idle') P.release(false); G.C.shake += .6; G.C.punch += 8; G.au.play('twStick'); G.mp?.ui?.shout?.('REELED IN', '#ff7a6a', 700); }
  pulled(dt, alive) {
    const M = this.mine, G = this.G, P = G.P; if (!M) return; const r = G.rules()?.R.get(M.by), av = r?.av; M.t += dt; if (!alive || !r || r.dead || M.t > M.T * 1.48) { this.mine = null; return; } if (P.hook.state !== 'idle') P.release(false); const x = v1.copy(P.pos).sub(av.pos).setY(0); if (x.lengthSq() < .01) x.set(0, 0, 1); const to = x.normalize().multiplyScalar(NEAR).add(av.pos), left = Math.max(M.T - M.t, .035), u = cl(M.t / M.T, 0, 1); to.sub(P.pos); const D = to.length(); 
    if (M.t < M.T) { P.vel.copy(to).divideScalar(left).multiplyScalar(u < .28 ? .35 : 1.25).clampLength(0, 120); P.vel.y += 1.4 * (1 - u); } else P.vel.copy(to).multiplyScalar(Math.min(12, D > 3 ? 4 : 12)).clampLength(0, 20);
    P.onGround = P.sliding = false; P.noSnap = .1; P.float = .1; P.plunge = 0; P.wallLock = .1; P.wall = P.climb = P.mantle = null; G.C.shake = Math.max(G.C.shake, .22); G.C.roll += Math.sin(M.t * 17) * dt * 1.2;
  }

  // ── what everybody sees and hears
  flesh(p, d, cut, k, own, deep) { const G = this.G; if (own) this.P.impact(p, d, .35 + .25 * k, 0xff6a50); G.gore.hit(p, d, 'body', .9 * k, deep ? 1.5 : 1.1, cut); this.P.bat.lash(p, { side: cut, d }, { c: 0xffd8d0, r: 1.7 + .8 * k, n: 16 + 10 * k | 0, glow: [2.9, 1.2, 1.1] }); if (deep) { this.P.bat.star(p.clone().addScaledVector(d, -.3), .8, 0xffffff, .09); G.view.flash(p, .6); } }
  clang(p, n, cut, own) { const G = this.G; G.fx.sparks(p, n, 26, 9, cut.clone().multiplyScalar(6)); G.fx.puff(p, n, 6, 3, .10, .26); G.view.flash(p, .5); own ? G.au.playAt('twWall', 1, p, G.cam, 90, .5) : G.au.playAt('twWall', 1, p, G.cam, 80); }
  theirs(r, d) {
    const G = this.G, k = d[2], n = d.slice(3); if (r.dead) return; if (k === 2 && n.length === 7) { const id = n.shift(); if (!n.every(Number.isFinite)) return; const p = V(n[0], n[1], n[2]), q = V(n[3], n[4], n[5]).normalize(), a = this.air.find(a => a.r0 === r && a.st === 'out'), me = id === G.mp.me, o = me ? 'me' : G.mp.R.get(id); G.au.playAt('twStick', 1, p, G.cam, 120); G.gore.hit(p, q, 'body', 1.3, 1.5); r.av.twins(PULLED); if (a && o) { a.p.copy(p); a.seen.copy(p); this.hook(a, o); if (me) this.mine ||= { by: r.id, t: 0, T: PULL / (r.St.pace || 1) }; } return; }
    if (!n.every(Number.isFinite)) return; const V3 = i => V(n[i], n[i + 1], n[i + 2]), unit = i => { const q = V3(i); return q.lengthSq() > .5 ? q.normalize() : null; };
    if (k === 0 && n.length === 1) { const i = Number.isInteger(n[0]) && n[0] >= 0 && n[0] < PULLED ? n[0] : 0; r.av.twins(i); G.au.playAt(MOVES[i].away !== undefined ? 'twWind' : 'twSwing', .2, r.av.head, G.cam, 50); }
    else if (k === 1 && n.length === 6) { const o = V3(0), q = unit(3); if (q && o.distanceTo(r.av.pos) < 14) { for (const a of this.air) if (a.r0 === r) this.end(a); const a = this.throwOut(o, q, r); a.off.copy(this.hand(a)).sub(o).clampLength(0, 2.5); G.au.playAt('twThrow', 1, o, G.cam, 80); } }
    else if (k === 3 && n.length === 3) { const a = this.air.find(a => a.r0 === r); r.av.twins(BACKED); if (a && a.st !== 'back') { const p = V3(0); if (p.distanceTo(a.o) < FAR + 12) { a.p.copy(p); a.seen.copy(p); } this.home(a, a.p, false); } }
    else if (k === 4 && n.length === 10) { const p = V3(0), q = unit(3), c = unit(6); if (q && c && p.distanceTo(r.av.pos) < 12) { G.au.playAt(n[9] === 2 ? 'twSlice' : 'twHit', 1, p, G.cam, 100); this.flesh(p, q, c, n[9] === 2 ? 2 : 1, false, n[9] === 2); } }
  }
  frame() { const has = !!this.St.twin; if (has !== this.has) { this.has = has; this.P.el.classList.toggle('twin', has); } }
}
