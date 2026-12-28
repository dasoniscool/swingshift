// What flies in Free For All: bullets that take time and sink a little, saw blades, rockets, grenades. No pictures here; ffaview.js draws `list` and `frags`.
// People are given as { id, pos (feet), h (how tall right now), yaw, lie (0 or 1), alive }. World is physics.js World. Everything here is in metres of the game.
import * as T from 'three';
import { BIG } from './size.js'; import { FRAG, blast, hurt } from './arms.js'; import { meets, power, inside } from './pierce.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), a = V(), b = V(), c = V(), S = BIG, G = 9.81 * S;
// First point where a ray meets a ball or a round bar. Returns the distance or null
export function ball(o, d, p, r, max) { a.copy(p).sub(o); const t = a.dot(d), q = a.lengthSq() - t * t; if (q > r * r) return null; const e = t - Math.sqrt(r * r - q); return e >= 0 && e <= max ? e : a.lengthSq() < r * r ? 0 : null; }
export function bar(o, d, p, q, r, max) {
  const u = b.copy(q).sub(p), L = u.length(); if (L < 1e-5) return ball(o, d, p, r, max); u.divideScalar(L); const w = c.copy(o).sub(p), k = d.dot(u), m = w.dot(u), A = 1 - k * k, B = w.dot(d) - m * k, C = w.lengthSq() - m * m - r * r; let best = null;
  if (A > 1e-7) { const D = B * B - A * C; if (D >= 0) { const t = (-B - Math.sqrt(D)) / A, s = m + t * k; if (t >= 0 && t <= max && s >= 0 && s <= L) best = t; else if (C < 0 && m >= 0 && m <= L) best = 0; } } for (const e of [p, q]) { const t = ball(o, d, e, r, max); if (t !== null && (best === null || t < best)) best = t; } return best;
}
// Where the parts of somebody are: a head, a chest and legs, standing, crouched or flat on the ground
export function parts(m) {
  const x = m.pos.x, y = m.pos.y, z = m.pos.z, fx = -Math.sin(m.yaw || 0), fz = -Math.cos(m.yaw || 0);
  if (m.lie) return [['head', V(x + fx * .62 * S, y + .30 * S, z + fz * .62 * S), null, .15 * S], ['body', V(x + fx * .30 * S, y + .22 * S, z + fz * .30 * S), V(x - fx * .25 * S, y + .18 * S, z - fz * .25 * S), .21 * S], ['legs', V(x - fx * .3 * S, y + .14 * S, z - fz * .3 * S), V(x - fx * 1.0 * S, y + .12 * S, z - fz * 1.0 * S), .15 * S]];
  const h = m.h, lean = Math.max(0, 1 - h / (1.8 * S)) * .5 * S; return [['head', V(x + fx * lean, y + h - .14 * S, z + fz * lean), null, .145 * S], ['body', V(x + fx * lean * .7, y + h - .42 * S, z + fz * lean * .7), V(x, y + h * .52, z), .235 * S], ['legs', V(x, y + h * .46, z), V(x, y + .16 * S, z), .185 * S]];
}
export function meet(o, d, max, m) { let best = null; if (ball(o, d, V(m.pos.x, m.pos.y + (m.lie ? .3 * S : m.h / 2), m.pos.z), 1.35 * S, max + 3 * S) === null) return null; for (const [zone, p, q, r] of parts(m)) { const t = q ? bar(o, d, p, q, r, max) : ball(o, d, p, r, max); if (t !== null && (!best || t < best.t)) best = { t, zone, m }; } return best; }
export class Rounds {
  constructor(world, people, emit) { this.w = world; this.people = people; this.emit = emit; this.list = []; this.frags = []; this.n = 0; }
  clear() { this.list.length = this.frags.length = 0; }
  fire(gun, eye, dir, who, muzzle, more) { const k = { id: ++this.n, g: gun, kind: gun.kind, p: eye.clone(), o: eye.clone(), v: dir.clone().multiplyScalar(gun.speed * S), off: (muzzle || eye).clone().sub(eye), s: 0, t: 0, who, live: true, thru: 0, trail: [], ...more }; this.list.push(k); return k; }
  throw(eye, dir, who, cooked = 0, vel) { const f = { id: ++this.n, p: eye.clone().addScaledVector(dir, .5 * S), v: dir.clone().multiplyScalar(FRAG.throw * S), t: cooked, who, rest: false, spin: V(9, 3, 5) }; f.v.y += 2.2 * S; if (vel) f.v.addScaledVector(vel, .6); this.frags.push(f); return f; }
  // a round at the skin of a box: does it go on? Boxes that overlap are paid for one after the other
  through(k, box, n, d) {
    const seen = k.in ||= new Set(), small = k.kind === 'saw' || k.kind === 'rocket'; let first = true; const next = () => { const p = k.p; for (const b of this.w.near(p.x - .01, p.x + .01, p.z - .01, p.z + .01)) if (!b.off && !b.glass && !b.field && !b.prop && !seen.has(b) && inside(b, p)) return b; return null; };
    for (let b = box; b; b = next()) { const at = k.p.clone(), q = small && !b.airy ? { cost: 1e9, a: 0 } : meets(b, k.p, d); seen.add(b); if (first) k.p.addScaledVector(d, .003); first = false; if (!q) continue; const go = !small && q.cost < k.left; this.emit('wall', { k, p: at.clone().addScaledVector(d, q.a), n, d, box: b, on: go }); if (!go) { k.p.copy(at).addScaledVector(d, q.a); return false; } k.left -= q.cost; k.keep = 1 - .75 * (1 - k.left / k.full); this.emit('wall', { k, p: at.addScaledVector(d, q.z), n: q.n, d: d.clone().negate(), box: b, out: true }); } return true;
  }
  // one round of a gun for dt seconds: straight pieces, each checked against walls and people
  fly(k, dt) {
    k.t += dt; if (k.stuck) { if (k.t > k.stuck) k.live = false; return; } let left = dt, guard = 0; if (!k.full) { k.full = k.left = power(k.g); k.keep = 1; k.in = new Set(this.w.near(k.p.x, k.p.x, k.p.z, k.p.z).filter(b => b.c && !b.field && inside(b, k.p))); } const g = k.kind === 'saw' ? 5 * S : k.kind === 'rocket' ? 0 : G;
    while (left > 1e-6 && k.live && guard++ < 48) {
      const sp = k.v.length(), h = Math.min(left, 6 * S / sp), L = sp * h, d = k.v.clone().divideScalar(sp), w = this.w.ray(k.p, d, L); let best = null; for (const m of this.people(k.who)) { if (!m.alive || m.id === k.who || k.hitWho?.has(m.id)) continue; const q = meet(k.p, d, best ? best.t : w ? w.t : L, m); if (q) best = q; }
      if (best) { k.p.addScaledVector(d, best.t); k.s += best.t; const metres = k.s / S; if (k.kind === 'rocket') { this.emit('person', { k, m: best.m, zone: 'body', dmg: hurt(k.g, 1), p: k.p.clone(), d, metres, straight: true }); this.boom(k.p, k.g.blast, k.who, 'rocket', best.m.id); k.live = false; return; } this.emit('person', { k, m: best.m, zone: best.zone, dmg: Math.max(1, Math.round(hurt(k.g, metres, best.zone) * k.keep)), p: k.p.clone(), d, metres }); if (k.kind === 'saw') { (k.hitWho ||= new Set()).add(best.m.id); if (k.hitWho.size > 2) k.live = false; else { left -= best.t / sp; continue; } } k.live = false; return; }
      if (w) { k.p.addScaledVector(d, w.t); k.s += w.t; left -= w.t / sp; if (w.box.glass) { w.box.off = true; this.emit('glass', { p: k.p.clone(), d, box: w.box, k }); k.p.addScaledVector(d, .02); continue; } if (w.box.stuff !== undefined) { if (this.through(k, w.box, w.n, d)) continue; if (k.kind !== 'rocket' && k.kind !== 'saw') { k.live = false; return; } } if (k.kind === 'rocket') { k.p.addScaledVector(w.n, .08); this.emit('wall', { k, p: k.p.clone(), n: w.n, d, box: w.box }); this.boom(k.p, k.g.blast, k.who, 'rocket'); k.live = false; return; } if (k.kind !== 'saw' || w.box.stuff === undefined) this.emit('wall', { k, p: k.p.clone(), n: w.n, d, box: w.box }); if (k.kind === 'saw') { k.stuck = k.t + 6; k.n = w.n.clone(); k.d = d.clone(); } else k.live = false; return; }
      k.p.addScaledVector(d, L); k.s += L; k.v.y -= g * h; left -= h; if (k.s > 260 * S || k.p.y < -60) { k.live = false; return; }
    }
  }
  boom(p, B, who, kind, spare) { // everybody near who is not behind a wall
    const o = p.clone(), out = []; for (const m of this.people(who)) { if (!m.alive || m.id === spare) continue; let near = 1e9, seen = false; for (const [, u, q, r] of parts(m)) { const e = q ? u.clone().add(q).multiplyScalar(.5) : u, D = Math.max(0, e.distanceTo(o) - r); if (D < near) near = D; if (!seen) { const d = e.clone().sub(o), L = d.length(); if (L < .3 || !this.w.ray(o, d.divideScalar(L), L - .05, { airy: false })) seen = true; } } const dmg = seen ? blast(B, near / S, m.vest) : 0; if (dmg > 0) out.push({ m, dmg, metres: near / S }); }
    this.emit('boom', { p: o, B, who, kind, hit: out }); for (const q of out) this.emit('person', { m: q.m, zone: 'blast', dmg: q.dmg, p: V(q.m.pos.x, q.m.pos.y + q.m.h * .5, q.m.pos.z), d: V(q.m.pos.x - o.x, .4, q.m.pos.z - o.z).normalize(), metres: q.metres, who, kind, blast: true }); }
  lob(f, dt) { // a grenade: bounces, rolls, lies still, goes off
    f.t += dt; if (f.t >= FRAG.fuse) { f.dead = true; this.boom(f.p, FRAG, f.who, 'frag'); return; } if (f.rest) { const u = this.w.ray(f.p, V(0, -1, 0), .16 * S); if (!u) f.rest = false; else return; }
    let left = dt, guard = 0; const r = .045 * S; while (left > 1e-5 && guard++ < 6) { const sp = f.v.length(); if (sp < 1e-4) break; const d = f.v.clone().divideScalar(sp), L = sp * left, w = this.w.ray(f.p, d, L + r); if (!w || w.t > L + r) { f.p.addScaledVector(d, L); break; } if (w.box.glass) { w.box.off = true; this.emit('glass', { p: f.p.clone(), d, box: w.box }); f.v.multiplyScalar(.7); continue; }
      const go = Math.max(0, w.t - r / Math.max(.2, -d.dot(w.n))); f.p.addScaledVector(d, go); left -= go / sp; const vn = f.v.dot(w.n); if (vn < 0) { f.v.addScaledVector(w.n, -vn * 1.36); const tn = f.v.clone().addScaledVector(w.n, -f.v.dot(w.n)); f.v.addScaledVector(tn, -.28); f.spin.multiplyScalar(.7); if (-vn > .6 * S) this.emit('clink', { p: f.p.clone(), v: -vn }); } f.p.addScaledVector(w.n, .004); if (w.n.y > .7 && f.v.length() < .5 * S) { f.v.set(0, 0, 0); f.rest = true; return; } }
    f.v.y -= G * dt; }
  update(dt) { for (const k of this.list) this.fly(k, dt); this.list = this.list.filter(k => k.live); const n = Math.max(1, Math.ceil(dt * 90)); for (const f of this.frags) for (let i = 0; i < n && !f.dead; i++) this.lob(f, dt / n); this.frags = this.frags.filter(f => !f.dead); }
}
