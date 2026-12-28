// Prop hunt with friends. The shooter decides whether a bullet hit, everyone keeps their own health and disguise,
// the host runs the clock and the computer players. If the host leaves, the next host takes both over.
import { Vector3, Quaternion, MathUtils } from 'three'; import { drives } from './drive.js'; import { HiderBot, SeekerBot } from './huntbots.js';
const V = (x = 0, y = 0, z = 0) => new Vector3(x, y, z), cl = MathUtils.clamp, f2 = n => Math.round(n * 100) / 100, f3 = n => Math.round(n * 1000) / 1000, num = (...a) => a.every(Number.isFinite), vec = a => Array.isArray(a) && a.length === 3 && num(...a), xyz = v => [f3(v.x), f3(v.y), f3(v.z)], PI2 = Math.PI * 2;
const turn = (a, b, k) => { let d = (b - a) % PI2; if (d > Math.PI) d -= PI2; if (d < -Math.PI) d += PI2; return a + d * k; };
export class HuntNet {
  constructor(H, O) { this.H = H; this.O = O; this.round = O.S.round; this.links = new Map(); this.sent = this.bt = 0; this.pt = 3; }
  get host() { return this.O.host; } owns(a) { return a.own === this.O.me; }
  // the same list of players on every computer, made from the shared state alone
  cast() { const s = this.O.S, h = this.O.net.hostId, one = i => ({ id: i, own: i, me: i === this.O.me, role: s.P[i].role, name: s.P[i].name, c: s.P[i].color }), L = Object.keys(s.P).filter(i => s.P[i].role).sort().map(one); for (let i = 0; i < s.hb; i++) L.push({ id: 'bh' + i, own: h, ai: true, role: 'hide', c: i + 3 }); for (let i = 0; i < s.sb; i++) L.push({ id: 'bs' + i, own: h, ai: true, role: 'seek', c: i + 2 }); return L; }
  roster() { // someone joined or left in the middle of a round
    const H = this.H, P = this.O.S.P; for (const a of [...H.list]) if (!a.ai && !P[a.id]) { H.note(`<b>${a.name}</b> left`); H.remove(a); } for (const q of this.cast()) if (!H.list.some(a => a.id === q.id)) { H.add(q); if (!q.me) H.note(`<b>${q.name}</b> joined the seekers`); } H.chips(); if (this.host) H.check();
  }
  adopt() { const id = this.O.net.hostId; for (const a of this.H.list) if (a.ai && a.own !== id) { a.own = id; a.buf = []; if (this.host && !a.dead) { a.P.vel.set(0, 0, 0); this.H.brain(a); if (a.it) a.bot.st = 'sit'; } } if (this.host) this.phase(); }

  // ── sending
  all(t, o) { this.O.net.all('e', { k: 'hu', r: this.round, t, ...o }); } to(id, t, o) { this.O.net.to(id, 'e', { k: 'hu', r: this.round, t, ...o }); }
  hello() { this.all('ask'); if (this.host) this.phase(); }
  phase(id) { const H = this.H, o = { p: H.phase === 'done' ? 'over' : H.phase, s: f2(Math.max(H.t, 0)), w: H.won }; id ? this.to(id, 'ph', o) : this.all('ph', o); }
  tell(id) { for (const a of this.H.list) if (this.owns(a)) { a.sk = null; if (a.dead) { this.to(id, 'li', { a: a.id, l: 0, q: 1 }); continue; } if (a.it) this.to(id, 'be', this.be(a, 1)); if (a.life < 1) this.to(id, 'li', { a: a.id, l: a.life, q: 1 }); for (const d of this.H.decoys) if (d.by === a) this.to(id, 'de', this.de(d, 1)); } if (this.host) { this.H.cars.tell(id); this.phase(id); } }
  be(a, q) { return { a: a.id, n: a.it.n, p: xyz(a.pos), y: f3(a.yaw), q }; } de(d, q) { return { a: d.by.id, i: d.id, n: d.it.n, p: xyz(d.it.pos), y: f3(d.yaw), q }; }
  award() { const m = this.O.match; if (!m) return; for (const a of this.H.list) { const p = m.s.P[a.id]; if (p) p.score += a.role === 'hide' ? (a.dead ? 0 : 2) : a.finds || 0; } m.push(); }
  tick(dt) {
    const H = this.H, n = performance.now(); if (this.host && (this.pt -= dt) < 0) { this.pt = 3; this.phase(); }
    for (const k of this.links.values()) { const want = cl(.020 + k.jit * 1.15, .020, .11); k.delay = k.delay > 1 ? want : k.delay + (want - k.delay) * (1 - Math.exp(-(want > k.delay ? 9 : 1.5) * dt)); } for (const a of H.list) if (!this.owns(a) && !a.dead) this.place(a, dt);
    if (n - this.sent < 13) return; const bots = n - this.bt > 45, rows = []; for (const a of H.list) { if (a.dead || !this.owns(a) || a.bot && !bots) continue; const P = a.P, r = [...xyz(P.pos), f2(P.vel.x), f2(P.vel.y), f2(P.vel.z), f3(P.yaw), f3(P.pitch), f3(a.yaw), (P.onGround ? 1 : 0) | (a.frozen ? 2 : 0) | (a.dr?.boost ? 4 : 0)]; if (a.dr) r.push(...a.dr.q.toArray().map(f3)); const k = r.join(); if (k === a.sk && n - a.st < 250) continue; a.sk = k; a.st = n; rows.push([a.id, ...r]); }
    if (bots) this.bt = n; if (rows.length) { this.sent = n; this.O.net.all('s', ['h', this.round, f3(n / 1000), rows]); }
  }

  // ── receiving
  state(id, m) {
    const H = this.H; if (!Array.isArray(m) || m[1] !== this.round || !num(m[2]) || !Array.isArray(m[3])) return; const off = performance.now() / 1000 - m[2]; let k = this.links.get(id); if (!k || Math.abs(off - k.off) > 5) this.links.set(id, k = { off, jit: 0, delay: 40 }); k.off = off < k.off ? off : k.off + (off - k.off) * .004; k.jit = Math.max(k.jit * .985, Math.min(off - k.off, .12));
    for (const r of m[3].slice(0, 24)) { if (!Array.isArray(r) || r.length !== 11 && r.length !== 15 || !num(...r.slice(1))) continue; const a = H.list.find(q => q.id === r[0]); if (!a || a.own !== id || a.dead) continue; const L = a.buf, s = { t: m[2], p: V(r[1], r[2], r[3]), v: V(r[4], r[5], r[6]), yaw: r[7], pitch: r[8], ay: r[9], fl: r[10], q: r.length > 11 ? new Quaternion(r[11], r[12], r[13], r[14]).normalize() : null }; let i = L.length; while (i > 0 && L[i - 1].t > s.t) i--; if (i && L[i - 1].t === s.t) continue; L.splice(i, 0, s); if (L.length > 40) L.shift(); }
  }
  place(a, dt) { // the same trick as in the rounds: as recent as the connection allows
    const L = a.buf, k = this.links.get(a.own), P = a.P; if (!L.length || !k) return; const t = performance.now() / 1000 - k.off - k.delay - (a.ai ? .045 : 0); let i = L.length - 1; while (i > 0 && L[i].t > t) i--; const A = L[i], B = L[i + 1], was = P.onGround, vy = P.vel.y; let s = A, Q = null;
    if (B && t >= A.t) { const t0 = Math.max(A.t, B.t - .06), q = A.p.distanceTo(B.p) > 6 ? 1 : cl((t - t0) / (B.t - t0 || 1), 0, 1); P.pos.lerpVectors(A.p, B.p, q); P.vel.lerpVectors(A.v, B.v, q); P.yaw = turn(A.yaw, B.yaw, q); P.pitch = A.pitch + (B.pitch - A.pitch) * q; a.yaw = turn(A.ay, B.ay, q); Q = A.q && B.q ? A.q.clone().slerp(B.q, q) : null; s = q > .5 ? B : A; } else { const e = cl(t - A.t, 0, .12); P.pos.copy(A.p).addScaledVector(A.v, e); if (A.fl & 1) P.pos.y = A.p.y; P.vel.copy(A.v); P.yaw = A.yaw; P.pitch = A.pitch; a.yaw = A.ay; }
    if (!Q) Q = s.q; a.nq = Q && (a.ride || a.it && drives(a.it.n)) ? Q : a.ride ? a.nq : null; a.boost = !!(s.fl & 4);
    if (i > 2) L.splice(0, i - 2); P.onGround = !!(s.fl & 1); a.frozen = !!(s.fl & 2); if (a.frozen) P.vel.set(0, 0, 0); if (a.nq) return; if (was && !P.onGround && P.vel.y > 4) a.emit('jump'); if (!was && P.onGround) a.emit('land', -vy); if (P.onGround && P.speed > 2) { a.stride = (a.stride || 0) + P.speed * dt; if (a.stride > 2.8) { a.stride = 0; a.emit('step'); } }
  }
  got(id, d) {
    const H = this.H; if (d.r !== this.round || !H.on) return; const find = i => H.list.find(q => q.id === i), a = find(d.a), mine = a && a.own === id, by = find(d.by), p = vec(d.p) ? V(...d.p) : null, dir = vec(d.d) ? V(...d.d).normalize() : V(0, 0, 1);
    if (d.t === 'ask') this.tell(id); else if (d.t === 'ph') { if (id === this.O.net.hostId && num(d.s)) H.sync(d.p, d.s, d.w); }
    else if (d.t === 'be') { if (mine && a.role === 'hide' && p && num(d.y) && Object.hasOwn(H.G.cur.J.props, d.n)) H.become(a, d.n, { p, y: d.y, q: !!d.q }); }
    else if (d.t === 'ca' || d.t === 'kn') H.cars.got(id, d);
    else if (d.t === 'wh') { if (mine && a.role === 'hide' && !a.dead) H.heard(a, Math.abs(d.n | 0) % 5); }
    else if (d.t === 'de') { if (mine && p && num(d.y) && typeof d.i === 'string' && Object.hasOwn(H.G.cur.J.props, d.n) && !H.decoys.some(q => q.id === d.i)) { const x = H.decoys.find(q => q.id === d.x && q.by === a) || H.full(a, d.n); if (x) H.unput(x); H.put(a, d.n, p, d.y, d.i, !!d.q); } }
    else if (d.t === 'dg') { const q = H.decoys.find(q => q.id === d.i); if (q && p && by?.own === id) H.smash(q, p, dir, by); }
    else if (d.t === 'sh') { if (mine && a.role === 'seek' && !a.dead && p && p.distanceTo(a.pos) < 14) H.tracer(a, p, dir); }
    else if (d.t === 'hi') { if (a && this.owns(a) && by?.own === id && by.role === 'seek' && p) H.hurt(a, cl(d.n | 0, 1, 2), { p, d: dir }, by); }
    else if (d.t === 'li') { if (mine && num(d.l)) d.q ? H.fallen(a, d.l) : H.hurt(a, 0, { p: p || a.mid, d: dir }, by, cl(d.l, 0, 1)); }
  }
}
