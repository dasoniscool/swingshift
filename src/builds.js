// Fortnite-style building. Only the admin file can place and edit; everybody else sees the pieces, stands on them, opens the doors and shoots them down.
// The rules (grid, shapes, edits, what holds what) are in build.js, the pictures in buildart.js. Whoever placed a piece decides about it: hits are reported to them.
import { Vector3 } from 'three'; import { ADMIN } from './sword.js';
import { S, H, CAP, MATS, TYPES, QUIET, FULL, keyOf, frame, solids, edges, rooted, falling, surface, aim, tileAt, walk, okEdit, doorAt, tile } from './build.js';
const V = (x = 0, y = 0, z = 0) => new Vector3(x, y, z), Y = V(0, 1, 0), cl = (x, a, b) => Math.min(Math.max(x, a), b), int = Number.isInteger, f2 = n => Math.round(n * 100) / 100, $ = s => document.querySelector(s);
export const REACH = 9.5, DOOR = 3.9, SPLIT = .062; // how far you can edit; open a door; seconds between two pieces of a collapse
// ── keys. A key, a mouse button or the wheel, all by one name
export const ACTS = [['on', 'Building on and off', 'KeyY'], ['w', 'Wall', 'Mouse3'], ['r', 'Stairs', 'Mouse4'], ['f', 'Floor', 'KeyQ'], ['c', 'Pyramid', 'KeyC'], ['edit', 'Edit', 'KeyF'], ['reset', 'Reset an edit', 'WheelDown'], ['rot', 'Turn the stairs', 'KeyR'], ['mat', 'Change material', 'Mouse2'], ['back', 'Back to your weapon', 'WheelUp']];
const NEVER = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'Space', 'Escape', 'Mouse0']), NAMES = { Mouse0: 'Left click', Mouse1: 'Wheel click', Mouse2: 'Right click', Mouse3: 'Mouse 4', Mouse4: 'Mouse 5', WheelDown: 'Wheel down', WheelUp: 'Wheel up', ShiftLeft: 'Shift', ShiftRight: 'Right Shift', ControlLeft: 'Ctrl', ControlRight: 'Right Ctrl', AltLeft: 'Alt', AltRight: 'Right Alt', CapsLock: 'Caps Lock', Backquote: '`' };
export const nameOf = c => !c ? 'Not set' : NAMES[c] || c.replace(/^Key|^Digit/, '').replace(/^Numpad/, 'Num ').replace(/^Mouse/, 'Mouse ').replace(/([a-z])([A-Z])/g, '$1 $2');
const tiny = c => ({ Mouse0: 'LMB', Mouse1: 'MMB', Mouse2: 'RMB', Mouse3: 'M4', Mouse4: 'M5', WheelDown: 'Wheel ↓', WheelUp: 'Wheel ↑' })[c] || nameOf(c);
export function binds(saved) { const b = {}, used = new Set(); for (const [a, , d] of ACTS) { const c = saved && a in saved ? saved[a] : d; b[a] = typeof c === 'string' && !NEVER.has(c) && !used.has(c) ? c : ''; if (b[a]) used.add(b[a]); } return b; }
const ICON = { w: '<path d="M4 6h24v20H4zM4 12.7h24M4 19.3h24M12 6v20M20 6v20"/>', r: '<path d="M4 27h6v-6h6v-6h6V9h6v18z"/>', f: '<path d="M16 9 30 17 16 25 2 17zM9 13l14 8M23 13 9 21"/>', c: '<path d="M16 6 30 23 16 28 2 23zM16 6v22"/>' };

const CRIT = '#ffd34d', MATI = ['<path d="M3 10l18-5 8 5v8l-18 5-8-5zM11 15v8M3 10l8 5 18-5"/>', '<path d="M3 8h26v16H3zM3 16h26M12 8v8M21 8v8M8 16v8M17 16v8M25 16v8"/>', '<path d="M5 6h22v5h-8v10h8v5H5v-5h8V11H5z"/>']; // wood, brick, steel
export class Builds {
  constructor(G, art) {
    this.G = G; this.art = art; this.all = new Map(); this.oy = 0; this.mode = null; this.t = 'w'; this.m = cl(G.store.get('bmat', 0) | 0, 0, 2); this.rot = 0; this.ed = null; this.lmb = this.trig = false; this.last = null; this.quiet = 0; this.later = []; this.out = []; this.ver = 0; this.look = null; this.lookT = 0; this.live = false; this.pre = { w: 0, f: 0, r: 0, c: 0 }; this.weak = null; this.keys = binds(G.store.get('bkeys', null)); this.map(); if (typeof document !== 'undefined') this.dress();
  }
  get on() { return this.mode !== null; }
  get me() { return this.net?.id ?? 'me'; }
  get net() { const M = this.G.mp; return M?.level ? M.net : null; }
  map() { this.by = {}; for (const a in this.keys) if (this.keys[a]) this.by[this.keys[a]] = a; }
  key(a) { return tiny(this.keys[a]); }
  // ── a new map, a new round
  level(L) { this.clear(); this.oy = L.spawns?.length ? Math.min(...L.spawns.map(s => s.p[1])) : L.start?.[1] || 0; if (this.art) this.art.oy = this.oy; }
  clear() { const W = this.G.W; for (const p of this.all.values()) for (const b of p.sol) { b.off = true; const i = W ? W.solids.indexOf(b) : -1; if (i >= 0) W.solids.splice(i, 1); } this.all.clear(); this.later.length = this.out.length = 0; this.ver++; this.art?.clear(); this.leave(true); this.look = this.weak = null; }
  // ── the pieces
  get(s) { return this.all.get(keyOf(s)); }
  shell(p) { const W = this.G.W; for (const b of p.sol || []) { b.off = true; const i = W.solids.indexOf(b); if (i >= 0) W.solids.splice(i, 1); } p.sol = solids(p, this.oy, W, p.open); W.solids.push(...p.sol); p.ed = edges(p); this.ver++; }
  add(s, who, o = {}) {
    const k = keyOf(s); if (this.all.has(k)) return null; const M = MATS[s.m], p = { t: s.t, i: s.i, l: s.l, j: s.j, d: s.d, e: s.e || 0, m: s.m, k, who, max: M.max, grown: o.full ? M.max : M.start, open: !!o.open }; p.hp = Math.min(o.hp ?? p.grown, p.max); if (p.hp > p.grown) p.grown = p.hp; this.all.set(k, p); this.shell(p); if (who === this.me) p.root = rooted(p, this.oy, this.G.W); this.art?.add(p, o.quiet); this.lift(p); if (!o.quiet) this.sound('bPut' + p.m, p); return p;
  }
  // whoever stands where a floor or a staircase appears comes up with it
  lift(p) { const G = this.G, P = G.P; if (!P || G.dead?.() || p.t === 'w') return; const y = surface(p, this.oy, P.pos.x, P.pos.z); if (y === null || P.pos.y >= y || P.pos.y < y - 3.5) return; const dy = y + .012 - P.pos.y, at = P.pos.clone().setY(y + .02); if (dy > .5) { for (const b of p.sol) b.off = true; const room = G.W.free(at, P.K.r * .8, P.height); for (const b of p.sol) b.off = false; if (!room) return; } P.pos.y += dy; P.vel.y = Math.max(P.vel.y, 0); G.C?.tp && (G.C.tp.y -= dy); G.jumped?.(); }
  take(p) { if (this.all.get(p.k) !== p) return; this.all.delete(p.k); const W = this.G.W, h = this.G.P?.hook; for (const b of p.sol) { b.off = true; const i = W.solids.indexOf(b); if (i >= 0) W.solids.splice(i, 1); if (h && h.box === b) { if (h.state === 'on') this.G.P.release(false); else if (h.state === 'fly') { h.state = 'back'; h.t = 0; } h.box = null; } } p.gone = true; if (this.weak?.p === p) this.spot(null); this.wipe(p); this.ver++; if (this.ed?.p === p) this.stop(); this.art?.remove(p); if (this.look?.p === p) this.lookT = Math.min(this.lookT, .35); }
  wipe(p) { this.G.gore?.unmark(p); this.G.bullets?.marks.off(p); }
  shape(p, d, e, how) { this.wipe(p); p.d = d; p.e = e; p.open = false; this.shell(p); this.art?.edit(p); if (p.t === 'r' || p.t === 'c') this.lift(p); this.sound(how || 'bEdit', p); }
  sound(n, p, x = 1) { const G = this.G; if (!G.au) return; const c = frame(p, this.oy).p; c.y += H * .4; G.au.playAt(n, x, c, G.cam, 75); }
  // ── what others hear about it
  say(...op) { if (!this.net) return; this.out.push(op); if (this.out.length === 1) queueMicrotask(() => this.flush()); }
  flush() { const N = this.net, L = this.out; this.out = []; if (!N || !L.length) return; for (let i = 0; i < L.length; i += 110) N.all('e', { k: 'bd', r: this.G.mp.S.round, o: L.slice(i, i + 110) }); }
  share(id) { const N = this.net, L = []; if (!N) return; for (const p of this.all.values()) if (p.who === this.me) L.push(['a', p.t, p.i, p.l, p.j, p.d, p.e, p.m, Math.ceil(p.hp), 1, p.open ? 1 : 0]); for (let i = 0; i < L.length; i += 110) N.to(id, 'e', { k: 'bd', r: this.G.mp.S.round, o: L.slice(i, i + 110) }); }
  got(id, d) {
    if (!Array.isArray(d.o) || d.o.length > 120) return; for (const o of d.o) { if (!Array.isArray(o)) continue; const [n, a] = o;
      if (n === 'a') { const [, t, i, l, j, dd, e, m, hp, quiet, open] = o; if (typeof t !== 'string' || t.length !== 1 || !TYPES.includes(t) || ![i, l, j].every(x => int(x) && Math.abs(x) < 80) || !okEdit(t, dd, e) || !MATS[m] || this.count(id) >= CAP) continue; this.add({ t, i, l, j, d: dd, e, m }, id, { hp: Number.isFinite(hp) ? cl(hp, 1, MATS[m].max) : undefined, quiet: !!quiet, open: !!open }); continue; }
      const p = typeof a === 'string' ? this.all.get(a) : null; if (!p) continue;
      if (n === 'd') { if (p.who === this.me && Number.isFinite(o[2])) this.hurt(p, cl(o[2], 0, 2000), [o[3], o[4], o[5]].every(Number.isFinite) ? V(o[3], o[4], o[5]).clampLength(0, 1) : null, true); continue; } if (n === 'o') { this.door(p, !!o[2]); continue; } if (p.who !== id) continue;
      if (n === 'e' && okEdit(p.t, o[2], o[3])) this.shape(p, o[2], o[3], o[4] ? 'bReset' : 'bEdit'); if (n === 'h' && Number.isFinite(o[2])) { p.hp = cl(o[2], 0, p.max); if (p.hp > p.grown) p.grown = p.hp; this.art?.hit(p); } if (n === 'x') this.fall(p, [o[2], o[3], o[4]].every(Number.isFinite) ? V(o[2], o[3], o[4]).clampLength(0, 1) : null); }
  }
  count(id) { let n = 0; for (const p of this.all.values()) if (p.who === id) n++; return n; }
  gone(id) { for (const p of [...this.all.values()]) if (p.who === id) this.take(p); }
  // ── damage
  // something of mine hit it at p (a point), going in direction d
  hit(p, n, at, nrm, d, col = '#dbe9f7') { if (!p || p.gone || !(n > 0)) return; if (col) this.G.rules?.()?.ui?.number?.(at, Math.round(n), col, col === CRIT, 'b' + p.k); this.art?.chips(p, at, nrm, cl(n / 60, .3, 2)); this.watch(p); this.sound('bHit' + p.m, p, cl(n / 60, .5, 1.4)); if (p.who === this.me) this.hurt(p, n, d); else { this.art?.hit(p); this.say2(p.who, ['d', p.k, f2(n), f2(d?.x || 0), f2(d?.y || 0), f2(d?.z || 0)]); } }
  say2(id, op) { const N = this.net; if (N) N.to(id, 'e', { k: 'bd', r: this.G.mp.S.round, o: [op] }); }
  hurt(p, n, d) { if (p.gone || p.fallT) return; p.hp -= n; this.art?.hit(p); if (p.hp > .5) { this.say('h', p.k, Math.ceil(p.hp)); return; } this.smash(p, d); }
  smash(p, d) { // it breaks, and everything that only it was holding up comes down after it
    this.fall(p, d); this.say('x', p.k, ...(d ? [f2(d.x), f2(d.y), f2(d.z)] : [])); const mine = new Map([...this.all].filter(([, q]) => !q.fallT)), L = falling(mine, p).filter(q => q.who === this.me); L.forEach((q, i) => { q.fallT = 1; this.later.push({ t: .10 + SPLIT * i ** .85, p: q }); }); if (typeof document !== 'undefined' && document.hidden) this.drop(99);
  }
  drop(dt) { if (!this.later.length) return; const L = this.later; this.later = []; for (const x of L) { if ((x.t -= dt) > 0) { this.later.push(x); continue; } if (!x.p.gone) { this.fall(x.p, null); this.say('x', x.p.k); } } }
  fall(p, d) { this.art?.burst(p, d); this.sound('bBreak' + p.m, p); const G = this.G; if (G.C && p.sol.length) { const D = frame(p, this.oy).p.distanceTo(G.cam.position); G.C.shake += .28 * Math.max(0, 1 - D / 16); } this.take(p); }
  // an explosion of mine
  blown(c, R, n) { if (this.all.size) { c = c.clone(); queueMicrotask(() => this.blast(c, R, n)); } } // after everybody it hurt has been worked out: a wall protects from the blast that breaks it
  blast(c, R, n) { const W = this.G.W, L = []; for (const p of this.all.values()) { let m = 1e9; for (const b of p.sol) m = Math.min(m, W.d2(c.x, c.y, c.z, b)); m = Math.sqrt(m); if (m < R) L.push([p, n * (1 - .6 * m / R)]); } for (const [p, k] of L) { const f = frame(p, this.oy).p; f.y += p.t === 'w' ? H / 2 : 0; const d = f.clone().sub(c).normalize(); this.hit(p, k, c.clone().lerp(f, .3), d.clone().negate(), d, null); } }
  // a fist or a blade: whatever is right in front of you. Every blow shows a weak spot; hit that one next and it counts double
  blow(n, reach = 4.1) { const G = this.G; if (!this.all.size || G.time - (this.blowT ?? -9) < .13) return; const o = G.cam.position, d = G.cam.getWorldDirection(V()), h = G.W.ray(o, d, reach); if (!h?.box.bp) return; this.blowT = G.time; const p = h.box.bp, w = this.weak, crit = !!w && w.p === p && w.at.distanceTo(h.p) < .60; if (crit) this.sound('bCrit', p, 1 + Math.min(w.n, 5) * .07); this.hit(p, crit ? n * 2 : n, h.p, h.n, d, crit ? CRIT : undefined); if (p.gone) return;
    const s = V(-h.n.z, 0, h.n.x); if (s.lengthSq() < .01) s.set(1, 0, 0); s.normalize(); const u = V().crossVectors(h.n, s); for (let i = 0; i < 9; i++) { const a = Math.random() * 6.283, r = .55 + .5 * Math.random(), q = h.p.clone().addScaledVector(s, Math.cos(a) * r).addScaledVector(u, Math.sin(a) * r), e = q.clone().sub(o), l = e.length(), z = G.W.ray(o, e.divideScalar(l), l + .4); if (z?.box.bp === p && z.n.dot(h.n) > .99 && z.t < reach) { this.spot({ p, at: z.p.clone(), t: 3.5, n: crit ? w.n + 1 : 0 }, z.n); return; } } this.spot(null); }
  spot(w, n) { this.weak = w; this.art?.weak(w?.at, n); }
  // ── doors: anybody can use them
  atDoor() { if (!this.all.size) return null; const c = this.G.cam.position, d = this.G.cam.getWorldDirection(V()); let best = null, m = DOOR; for (const p of this.all.values()) { if (p.t !== 'w' || doorAt(p.e) < 0) continue; const h = this.tile(p, c, d); if (h && h.t < m && h.n % 3 === doorAt(p.e) && h.n < 6) { m = h.t; best = p; } } return best; }
  use() { const p = this.atDoor(); if (!p) return false; this.door(p, !p.open); this.say('o', p.k, p.open ? 1 : 0); return true; }
  door(p, open) { if (doorAt(p.e) < 0 || p.open === open) return; p.open = open; this.shell(p); this.art?.swing(p); this.sound('bDoor', p); }

  // ── you, building
  get ready() { const G = this.G, M = G.mp; return ADMIN && G.mode === 'play' && !G.hunted() && !G.dead() && !(M?.level && (M.down || M.S.phase === 'count')) && !G.cine?.on && !G.cine?.film && !G.sword?.drawing && !G.staff?.drawing && G.cur?.id !== 'menu'; }
  enter(t) { const was = this.mode; if (was === 'edit') this.stop(); if (this.mode !== 'build' || this.t !== t) { this.fresh = true; this.G.au?.play('bPick'); this.G.vm?.plan?.flip(); } this.t = t; this.mode = 'build'; this.trig = this.lmb; }
  toggle() { this.live = !this.live; if (this.live) { this.enter(this.t); this.trig = false; } else this.leave(); this.G.toast?.(this.live ? 'BUILDING ON' : 'BUILDING OFF', 700); }
  leave(silent) { if (this.ed) this.stop(); if (this.mode && !silent) this.G.au?.play('bAway'); this.mode = null; this.trig = false; this.art?.show(null); }
  // every key, button and turn of the wheel comes here first. true: it was for building
  press(c) {
    if (!ADMIN) return false; if (c === 'Mouse0') this.lmb = true; const a = this.by[c]; if (!this.ready) return false; if (a === 'on') { this.toggle(); return true; } if (!this.live) return false; // switched off: every key does what it always did
    if (c === 'Mouse0') { if (this.mode === 'edit') { this.drag(true); return true; } if (this.mode) { this.trig = this.fresh = true; this.place(); return true; } return false; }
    if (/^Digit[1-5]$/.test(c) && this.mode && !a) { this.leave(); return 'slot'; } if (!a) return false;
    if (TYPES.includes(a)) { this.enter(a); if (this.trig) this.place(); return true; }
    if (a === 'edit') { if (this.mode === 'edit') { if (this.ed.on !== null) this.drag(false); else this.stop(true); return true; } const p = this.pick(); if (p) { this.start(p); return true; } if (this.mode) { const s = this.slot(); this.start({ ...s, k: 'pre' + keyOf(s) + s.d, who: this.me, pre: true, q: (s.d - this.rot + 4) % 4, sol: [] }); return true; } return false; } // nothing there yet: change the blueprint itself, and every new piece comes out like that
    if (a === 'reset') { if (this.mode === 'edit') { this.reset(this.ed.p); this.quiet = .40; return true; } if (this.quiet > 0) { this.quiet = Math.max(this.quiet, .22); return true; } const p = this.pick(); if (p && p.e) { this.reset(p); this.quiet = .40; return true; } if (this.mode === 'build' && this.pre[this.t]) { this.pre[this.t] = 0; this.quiet = .40; this.fresh = true; this.G.au?.play('bReset'); } return this.mode === 'build'; }
    if (!this.mode) return false; if (a === 'back') { this.leave(); return true; } if (this.mode === 'edit') { if (a === 'mat') { this.reset(this.ed.p); return true; } return a === 'rot'; }
    if (a === 'mat') { this.m = (this.m + 1) % 3; this.fresh = true; this.G.store.set('bmat', this.m); this.G.au?.play('bMat', this.m); } if (a === 'rot') { this.rot = (this.rot + 1) % 4; this.fresh = true; this.G.au?.play('bPick'); } return true;
  }
  release(c) { if (c !== 'Mouse0') return; this.lmb = this.trig = false; if (this.ed && this.ed.on !== null) this.drag(false); }
  eyes() { const P = this.G.P, d = P.sight(V()); return { pos: P.pos, yaw: Math.atan2(-d.x, -d.z), pitch: Math.asin(cl(d.y, -1, 1)), eye: P.eye, onGround: P.onGround }; }
  slot() { const s = aim(this.t, this.eyes(), this.oy, this.all, this.t === 'r' ? this.rot : 0); s.e = this.pre[this.t]; s.m = this.m; return s; }
  can(s) { // cached: the same question is asked every frame
    const k = keyOf(s) + s.d + '/' + s.e + '|' + this.ver; if (this.ck === k) return this.cv; this.ck = k; return this.cv = this.ask(s); }
  ask(s) { const G = this.G; if (this.all.has(keyOf(s)) || this.count(this.me) >= CAP || s.l > 38 || s.l < -8 || s.l * H + this.oy < (G.cur?.killY ?? -99)) return false; const p = { ...s, ed: edges(s) }; if (this.buried(p)) return false; if (rooted(p, this.oy, G.W)) return true; for (const q of this.all.values()) if (!q.fallT && q.ed.some(e => p.ed.includes(e))) return true; return false; }
  buried(p) { const F = frame(p, this.oy); let n = 0, m = 0; for (const a of [-.4, -.13, .13, .4]) for (const b of [.12, .37, .62, .87]) { const q = (p.t === 'w' ? V(a * S, b * H, 0) : p.t === 'r' ? V(a * S, b * H, (.5 - b) * S) : V(a * S, p.t === 'c' ? H * .5 * (1 - 2 * Math.max(Math.abs(a), Math.abs(b - .5))) : .14, (b - .5) * S)).applyAxisAngle(Y, F.yaw).add(F.p); n++; for (const s of this.G.W.solids) if (!s.off && !s.bp && !s.own && q.x > s.min.x && q.x < s.max.x && q.y > s.min.y && q.y < s.max.y && q.z > s.min.z && q.z < s.max.z && this.G.W.d2(q.x, q.y, q.z, s) === 0) { m++; break; } } return m > n * .8; }
  // Holding the button goes on building: a new piece as soon as you have moved or turned far enough to mean another place
  place() {
    const s = this.slot(), P = this.G.P, L = this.last, key = this.t + this.rot + this.m; if (!this.fresh && L && L.key === key && P.pos.distanceTo(L.p) < .14 && Math.abs(Math.atan2(Math.sin(P.yaw - L.yaw), Math.cos(P.yaw - L.yaw))) < .035 && Math.abs(P.pitch - L.pitch) < .035) return null; if (!this.fresh && s.t === 'r' && P.pos.y - this.oy < (s.l - .62) * H) return null; // holding stairs: the next flight comes when you are on your way up this one
    if (!this.can(s)) { if (this.fresh && !this.get(s)) { this.G.au?.play('bBad'); } this.fresh = false; return null; } this.fresh = false; const p = this.add(s, this.me); if (!p) return null; this.last = { key, p: P.pos.clone(), yaw: P.yaw, pitch: P.pitch }; this.say('a', p.t, p.i, p.l, p.j, p.d, p.e, p.m); this.G.vm?.plan?.tap(); if (this.G.C) this.G.C.shake += .010; return p;
  }
  // ── editing: look at a piece, press the key, drag over the tiles, let go
  tile(p, o, d) { const F = frame(p, this.oy); return tileAt(p, o.clone().sub(F.p).applyAxisAngle(Y, -F.yaw), d.clone().applyAxisAngle(Y, -F.yaw)); }
  tilesOf(p, n) { const F = frame(p, this.oy), q = tile(p, n); return q[0].clone().add(q[2]).multiplyScalar(.5).applyAxisAngle(Y, F.yaw).add(F.p); }
  pick() { const G = this.G, o = G.cam.position, d = G.P.sight(V()), w = G.W.ray(o, d, REACH + 2); let best = null, m = REACH; for (const p of this.all.values()) { if (p.who !== this.me || p.fallT || frame(p, this.oy).p.distanceTo(o) > REACH + S) continue; const h = this.tile(p, o, d); if (h && h.t < m && !(w && w.box.bp !== p && w.t < h.t - .30)) { m = h.t; best = p; } } return best; }
  start(p) { const sel = new Set(); if (p.t !== 'r') for (let n = 0; n < 9; n++) if (p.e >> n & 1) sel.add(n); this.ed = { p, sel, was: new Set(sel), path: [], on: null, touched: false, at: -1, back: this.mode, dir: null }; this.mode = 'edit'; this.trig = false; this.art?.show(null); this.art?.hide(p, true); this.G.au?.play('bOpen'); this.G.vm?.plan?.flip(); if (this.lmb) this.drag(true); }
  stop(sound) { const E = this.ed; if (!E) return; this.ed = null; this.mode = E.back; if (!E.p.gone) this.art?.hide(E.p, false); this.art?.tiles(null); if (sound) this.G.au?.play('bAway'); this.fresh = false; this.last = null; }
  touch(n) { const E = this.ed, au = this.G.au; if (n < 0) return; if (E.p.t === 'r') { if (E.path.includes(n)) return; E.path.push(n); E.sel.add(n); E.touched = true; au?.play('bTile', E.path.length); return; } if (E.on === null) E.on = !E.sel.has(n); if (E.sel.has(n) === E.on) return; E.on ? E.sel.add(n) : E.sel.delete(n); E.touched = true; au?.play('bTile', E.sel.size); }
  drag(on) { const E = this.ed; if (!E) return; if (on) { E.on = E.p.t === 'r' ? true : null; E.held = true; E.touched = false; E.path = []; if (E.p.t === 'r') E.sel = new Set(); const n = this.under(); if (n < 0) return; this.touch(n); return; } E.held = false; if (E.touched) this.commit(); else E.on = null; }
  under(d = this.G.P.sight(V())) { const h = this.tile(this.ed.p, this.G.cam.position, d); return h && h.t < REACH + 3 ? h.n : -1; }
  commit() { // letting go is enough, nothing to confirm
    const E = this.ed, p = E.p; let d = p.d, e = 0; if (p.t === 'r') { const w = walk(E.path); if (!w) return this.again(); d = w.d; e = w.e; } else { for (const n of E.sel) e |= 1 << n; if (e === FULL[p.t]) return this.again(); } if (p.pre) { this.stop(); this.pre[p.t] = e; if (p.t === 'r') this.rot = (d - p.q + 4) % 4; this.fresh = true; this.G.au?.play('bEdit'); this.G.vm?.plan?.flip(); } else if (e !== p.e || d !== p.d) { this.stop(); this.shape(p, d, e); this.say('e', p.k, d, e); } else this.stop(true);
  }
  again() { const E = this.ed; E.sel = new Set(E.was); E.path = []; E.on = null; E.touched = E.held = false; this.G.au?.play('bBad'); }
  reset(p) { if (this.ed) this.stop(); if (p.pre) { this.pre[p.t] = 0; if (p.t === 'r') this.rot = 0; this.G.au?.play('bReset'); return; } if (!p.e) { this.G.au?.play('bAway'); return; } this.shape(p, p.d, 0, 'bReset'); this.say('e', p.k, p.d, 0, 1); }

  // ── every frame. steer: only while you play, right after your eyes have moved
  steer(dt) {
    this.quiet -= dt; const P = this.G.P; if (this.mode && !this.ready) this.leave(true); QUIET.on = this.mode !== null; P.crisp = this.mode !== null; if (!this.mode) { this.art?.show(null); return; }
    if (this.mode === 'edit') { const E = this.ed, d = P.sight(V()), n = this.under(d); if (frame(E.p, this.oy).p.distanceTo(P.pos) > REACH + S) return this.stop(true); E.at = n; if (E.held) { const a = E.dir || d; for (let i = 1; i <= 8; i++) this.touch(this.under(a.clone().lerp(d, i / 8).normalize())); } E.dir = d; this.art?.tiles(E.p, E.sel, n); return; }
    if (this.trig) this.place(); const s = this.slot(), full = this.get(s); this.art?.show(full ? null : s, !full && this.can(s));
  }
  tick(dt) {
    for (const p of this.all.values()) { const M = MATS[p.m]; if (p.grown < p.max) { const k = Math.min((M.max - M.start) / M.time * dt, p.max - p.grown); p.grown += k; p.hp += k; } this.art?.state(p, cl(1 - p.hp / p.grown, 0, 1), (p.grown - M.start) / (M.max - M.start)); } if (this.weak && (this.weak.t -= dt) <= 0) this.spot(null); this.drop(dt); this.art?.frame(dt); if (this.el) this.hud(dt);
  }
  watch(p) { this.look = { p }; this.lookT = 2.2; }
  // ── on the screen
  dress() {
    const bar = '<i><u></u></i><b></b>'; this.el = Object.assign(document.createElement('div'), { id: 'bld', innerHTML: ['w', 'f', 'r', 'c'].map(t => `<div data-t="${t}"><svg viewBox="0 0 32 32">${ICON[t]}</svg><kbd></kbd></div>`).join('') + `<p>${MATI.map((s, i) => `<i class="m${i}"><svg viewBox="0 0 32 32">${s}</svg><b>∞</b></i>`).join('')}<kbd></kbd></p><p class="sw"><kbd></kbd><span></span></p>` }); this.hp = Object.assign(document.createElement('div'), { id: 'bhp', innerHTML: bar }); this.tip = Object.assign(document.createElement('div'), { id: 'btip' }); $('#hud')?.append(this.el, this.hp, this.tip); this.hudT = 0; if (!ADMIN) return;
    for (const n of ['mousedown', 'mouseup', 'auxclick']) addEventListener(n, e => { if (e.button > 2) e.preventDefault(); }, true); try { history.pushState(null, ''); addEventListener('popstate', () => history.pushState(null, '')); } catch {} // the side buttons are for building, not for leaving the page
  }
  hud(dt) {
    this.lookT -= dt; if ((this.hudT -= dt) > 0) return; this.hudT = .05; const G = this.G, play = G.mode === 'play' && G.cur?.id !== 'menu', set = (e, k, v) => { if (e[k] !== v) e[k] = v; }; let p = null; if (play && this.all.size) { p = this.ed?.p; if (p?.pre) p = null; if (!p && G.P) { const h = G.W.ray(G.cam.position, G.P.sight(V()), 13); p = h?.box.bp || null; } if (p) { this.look = { p }; this.lookT = Math.max(this.lookT, .12); } }
    const on = play && this.on, idle = play && this.live && !on && this.ready, k = on + idle + this.t + this.m + this.mode + this.rot + JSON.stringify(this.keys); if (k !== this.hk) { this.hk = k; if (on) this.G.vm.plan.draw(this.t, this.m, { w: 'Wall', f: 'Floor', r: 'Stairs', c: 'Pyramid' }[this.t]); this.el.className = on ? 'on' : idle ? 'on idle' : ''; if (on || idle) { for (const e of this.el.querySelectorAll('[data-t]')) { e.className = this.mode === 'build' && e.dataset.t === this.t ? 'sel' : ''; e.lastChild.textContent = this.key(e.dataset.t); } this.el.querySelectorAll('p i').forEach((e, i) => e.classList.toggle('sel', i === this.m)); this.el.querySelector('p kbd').textContent = this.key('mat'); this.el.querySelector('.sw kbd').textContent = this.key('on'); this.el.querySelector('.sw span').textContent = 'Building on'; } }
    const L = this.lookT > 0 && play ? this.look?.p : null; set(this.hp, 'className', L ? 'on' : ''); if (L) { const n = L.gone ? 0 : Math.ceil(L.hp); this.hp.querySelector('u').style.transform = `scaleX(${cl(n / L.max, 0, 1)})`; set(this.hp.lastChild, 'textContent', `${n} / ${L.max}`); }
    const door = play && !on ? this.atDoor() : null, t = !play ? '' : this.mode === 'edit' ? (this.ed.p.t === 'r' ? 'Hold and draw which way the stairs go' : 'Hold and drag over the tiles, let go to edit') : door ? `${this.G.km?.name('use') || 'E'}   ${door.open ? 'close' : 'open'}` : ''; set(this.tip, 'textContent', t); set(this.tip, 'className', t ? 'on' : '');
  }
  // ── choose your own keys
  panel(back) {
    const G = this.G, rows = ACTS.map(([a, n]) => `<label>${n}<button data-a="k_${a}" class="${this.asking === a ? 'ask' : ''}">${this.asking === a ? 'Press anything' : nameOf(this.keys[a])}</button></label>`).join(''); if (this.off && !this.asking) this.off();
    G.panel(`<h2>Building keys</h2><p>Click one, then press a key, a mouse button or turn the wheel. Esc cancels.</p><div class="bk">${rows}</div><p>Left click places a piece, hold it to keep building. A building key wins over whatever the game normally does with it.</p><div class="row"><button data-a="def">Default keys</button><button data-a="back">Done</button></div>`, 'slim', { ...Object.fromEntries(ACTS.map(([a]) => ['k_' + a, () => { this.asking = a; this.listen(back); this.panel(back); }])), def: () => { this.asking = null; this.keys = binds(null); this.save(); this.panel(back); }, back: () => { this.asking = null; this.off?.(); back(); } });
  }
  listen(back) {
    this.off?.(); const eat = e => { e.preventDefault(); e.stopImmediatePropagation(); }, got = (e, c) => { eat(e); this.bind(this.asking, c); this.panel(back); }, L = { keydown: e => got(e, e.code), mousedown: e => got(e, 'Mouse' + e.button), wheel: e => Math.abs(e.deltaY) > 3 && got(e, e.deltaY > 0 ? 'WheelDown' : 'WheelUp') }; for (const n in L) addEventListener(n, L[n], { capture: true, passive: false }); this.off = () => { for (const n in L) removeEventListener(n, L[n], { capture: true }); this.off = null; };
  }
  bind(a, c) { this.asking = null; this.off?.(); if (!a || c === 'Escape' || c === 'Mouse0') return false; if (NEVER.has(c)) { this.G.toast?.(nameOf(c).toUpperCase() + ' IS FOR MOVING', 1200); return false; } for (const k in this.keys) if (this.keys[k] === c) this.keys[k] = ''; this.keys[a] = c; this.save(); return true; }
  save() { this.map(); this.G.store.set('bkeys', this.keys); }
}
