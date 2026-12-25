// The Colosseum at work: four axes that swing through the gates, spikes that come out of the floor, and a crowd that has opinions.
// Like the Fairground, where everything is depends on one clock (this.t), so everybody in a room sees the same axe at the same place, and each
// player works out on their own machine what it does to them.
import { Vector3 } from 'three';
const V = (x = 0, y = 0, z = 0) => new Vector3(x, y, z), a1 = V(), a2 = V(), cl = (x, a, b) => Math.min(Math.max(x, a), b), sm = (a, b, x) => { x = cl((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); };
export const AMP = .60, LONG = 10.2, BLADE = [2.05, 1.85], CYCLE = 5.6, WARN = .75, OUT = 1.15, UP = 1.62, HURT = { axe: 45, spikes: 28 };
export const swing = (x, t) => AMP * Math.sin(x.w * t + x.ph);
export const rise = (s, t) => { const u = ((t + s.ph) % CYCLE + CYCLE) % CYCLE; return u < WARN ? .13 * sm(0, .12, u) * (1 + .25 * Math.sin(u * 60)) : u < WARN + .07 ? .13 + .87 * (u - WARN) / .07 : u < WARN + OUT ? 1 : 1 - sm(WARN + OUT, WARN + OUT + .5, u); };
export const phase = (s, t) => { const u = ((t + s.ph) % CYCLE + CYCLE) % CYCLE; return u < WARN ? 1 : u < WARN + OUT ? 2 : 0; }; // 1 = about to, 2 = out

export class Colo {
  constructor(L, W, G) { this.F = L.colo; this.L = L; this.W = W; this.G = G; this.zero = performance.now() / 1000; this.reset(); }
  reset() { this.t = 0; this.cd = this.cdS = 0; this.sent = 0; this.was = this.F.spikes.map(() => 0); this.side = this.F.axes.map(() => 0); this.joy = this.boo = this.quiet = 0; this.bit = new Map(); this.view?.reset(); }
  begin() { this.reset(); this.zero = performance.now() / 1000; this.cheer(.55); }
  get mp() { const m = this.G.mp; return m?.level ? m : null; }
  get mul() { return 1; } get live() { const m = this.mp; return !m || !m.down && m.fighting; }
  clock() { return performance.now() / 1000 - this.zero; }
  say(m) { const M = this.mp; if (M) M.net.all('e', { k: 'fr', r: M.S.round, ...m }); }
  got(r, d) { if (d.a === 't' && Number.isFinite(d.t) && r.id === this.mp?.net.hostId) this.zero = performance.now() / 1000 - cl(d.t, 0, 7200); }
  ride() { return false; } shot() {} glass() {} blown() {}
  pre(dt) { if (this.mp) { const w = this.clock(); this.t = Math.abs(w - this.t) > .25 ? w : this.t + (w - this.t) * .04; } this.t += dt; }
  // the blade in its own frame: is this point inside it?
  inBlade(x, p, a, pad) { const dx = p.x - x.p[0], dz = p.z - x.p[2], side = -dx * x.dir[1] + dz * x.dir[0]; if (Math.abs(side) > .30 + pad) return false; const u = dx * x.dir[0] + dz * x.dir[1], y = p.y - x.p[1], c = Math.cos(a), s = Math.sin(a), q = u * c + y * s, w = -u * s + y * c + LONG * x.s; return (q / (BLADE[0] * x.s + pad)) ** 2 + (w / (BLADE[1] * x.s + pad)) ** 2 < 1; }
  hurt(n, d, from) { const G = this.G, R = G.rules(); if (R?.lose && R.active !== false) R.lose(n, null, { p: from, d, n: d, zone: 'body', g: 20 }); G.C.shake += .5; }
  post(dt, P) {
    const G = this.G, p = P.pos, t = this.t; this.cd -= dt; this.cdS -= dt; if (!this.live || P.down) return;
    if (this.cd <= 0) for (const x of this.F.axes) {
      if (Math.abs(p.x - x.p[0]) > 9 || Math.abs(p.z - x.p[2]) > 9 || p.y > 9) continue; const a = swing(x, t); let hit = false; for (const k of [.18, .5, .85]) if (this.inBlade(x, a1.set(p.x, p.y + P.height * k, p.z), a, P.K.r * .7)) { hit = true; break; } if (!hit) continue;
      this.cd = 1.1; const way = Math.sign(Math.cos(x.w * t + x.ph)) || 1; a2.set(x.dir[0] * way, 0, x.dir[1] * way); P.release?.(false); P.vel.x = a2.x * 17; P.vel.z = a2.z * 17; P.vel.y = Math.max(P.vel.y, 7.5); P.onGround = false; P.noSnap = .2; P.jumpCut = false;
      G.au.play('axeCut'); const q = p.clone().setY(p.y + 1.1); G.fx.sparks(q, a2, 26, 11); this.hurt(HURT.axe, a2.clone(), q); this.cheer(.8); break; }
    if (this.cdS <= 0) for (const s of this.F.spikes) if (phase(s, t) === 2 && p.y < 1.5 && Math.abs(p.x - s.p[0]) < 2.3 + P.K.r * .5 && Math.abs(p.z - s.p[2]) < 2.3 + P.K.r * .5) {
      this.cdS = 1.3; P.vel.y = 13.5; P.onGround = false; P.sliding = false; P.noSnap = .2; P.jumpCut = false; G.au.play('axeCut'); G.C.dipV -= 3; this.hurt(HURT.spikes, V(0, 1, 0), p.clone().setY(p.y + .5)); this.cheer(.5); break; }
  }
  // the crowd: it gets loud, it calms down again
  cheer(k = 1) { this.joy = Math.min(this.joy + k, 1.25); if (k > .28 && this.quiet <= 0) { this.quiet = k > .7 ? 1.6 : 2.6; this.G.au.play('crowd', cl(k, .3, 1)); } }
  // axes do not care who is a dummy
  dummies(dt) { const G = this.G, t = this.t; for (const [k, v] of this.bit) if (v < t) this.bit.delete(k); for (const q of G.targets.list) { if (q.state !== 'live' || q.pos.y > 8 || this.bit.has(q)) continue; let d = null, n = 0; for (const x of this.F.axes) if (Math.abs(q.pos.x - x.p[0]) < 9 && Math.abs(q.pos.z - x.p[2]) < 9 && this.inBlade(x, a1.copy(q.pos).setY(q.pos.y + 1.1), swing(x, t), .3)) { const way = Math.sign(Math.cos(x.w * t + x.ph)) || 1; d = V(x.dir[0] * way, .25, x.dir[1] * way); n = HURT.axe; } if (!d) for (const s of this.F.spikes) if (phase(s, t) === 2 && q.pos.y < 1.5 && Math.abs(q.pos.x - s.p[0]) < 2.6 && Math.abs(q.pos.z - s.p[2]) < 2.6) { d = V(0, 1, .01); n = HURT.spikes; } if (!d) continue; this.bit.set(q, t + 1.2); const at = q.pos.clone().setY(q.pos.y + 1.1); if (G.targets.damage(q, 'body', at, d.normalize(), n)) G.downed(at, d, false); } }
  frame(dt, back) {
    const G = this.G, M = this.mp; if (M) { if (M.down || !M.fighting) this.t = this.clock(); if (M.host && (this.sent -= dt) < 0) { this.sent = 3; this.say({ a: 't', t: +this.clock().toFixed(3) }); } } else if (G.playing()) this.dummies(dt);
    this.quiet -= dt; this.joy *= Math.exp(-dt * .55); const t = this.t - back, me = G.cam.position;
    this.F.axes.forEach((x, i) => { const s = Math.sign(swing(x, t)); if (s !== this.side[i]) { this.side[i] = s; a1.set(x.p[0], 2, x.p[2]); const L = a1.distanceTo(me); if (L < 26 && G.playing()) G.au.playAt('axeBy', 1, a1, G.cam, 26); } });
    this.F.spikes.forEach((s, i) => { const k = phase(s, t); if (k === this.was[i]) return; this.was[i] = k; a1.set(...s.p); if (k && G.playing() && a1.distanceTo(me) < 30) { G.au.playAt(k === 1 ? 'spikeOn' : 'spikeUp', 1, a1, G.cam, 30); if (k === 2) G.fx.puff(a1.setY(.2), V(0, 1, 0), 8, 3, .16, .3); } });
    this.view?.update(dt, t);
  }
}
