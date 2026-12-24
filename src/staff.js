// The magic staff: drawing with the right mouse button, what shape it has, whom the next spell is meant for, how often it may be cast, and the barrier.
// What a spell looks like and does is in staffbook.js (sent like any other spell), the hands in vmstaff.js, what others look like in avstaff.js.
// Packets: channel q, letter m: [m, round, 0, shape] the shape, [.. 1, x, y, on] the pen while drawing, [.. 2] stopped drawing, [.. 3] looks at it.
import * as T from 'three'; import { RUNES, RUNE, read, line, outline, FAR } from './runes.js'; import { MODES, ORDER, CHANGE } from './staffmodel.js'; import { BOARD, REACH } from './vmstaff.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, f2 = n => Math.round(n * 100) / 100, num = (...a) => a.every(Number.isFinite), v = V(), $ = s => document.querySelector(s);
export const WARD = { t: 2.5, hold: 90 }; // the barrier: seconds, how much damage it takes before it bursts early
export const HIT = 24; // what a cast without a sign does in all (three sparks)
const KIND = { arcane: { cd: .56, spell: 'st_spark', n: 'Arcane Sparks' }, star: { cd: .98, spell: 'st_star', n: 'Falling Stars' }, circle: { cd: 4.6, spell: 'st_aegis', n: 'Aegis' }, square: { cd: 1.0, spell: 'st_cube', n: 'Monolith' }, tri: { cd: .98, spell: 'st_beam', n: 'Piercing Beam' }, bolt: { cd: .86, spell: 'st_storm', n: 'Lightning' }, moon: { cd: 1.05, spell: 'st_moon', n: 'Crescent' } }, CONE = .30, FARTHEST = 75, PAUSE = .8;
const svg = id => { if (id === 'arcane') return '<svg viewBox="-1.3 -1.3 2.6 2.6"><circle r=".42"/><path d="M0-1.1V-.7M0 1.1V.7M-1.1 0H-.7M1.1 0H.7"/></svg>'; return `<svg viewBox="-1.3 -1.3 2.6 2.6"><path d="${outline(id, 60).map(l => 'M' + l.map(p => `${p[0].toFixed(2)} ${(-p[1]).toFixed(2)}`).join('L')).join('')}"/></svg>`; };
export class Staff {
  constructor(G) { this.G = G; this.mode = 'arcane'; this.reset(); this.sign = V(); }
  get St() { return this.G.rules()?.St; } get has() { return !!this.St?.staff; } get view() { return this.G.vm.staff; } get drawing() { return this.view.drawing; } get k() { return KIND[this.mode]; }
  reset() { this.cd = 0; this.last = 1; this.ward = null; this.lock = null; this.pen = [0, 0]; this.wait = 0; this.sendT = 0; this.held = false; this.inkT = 0; this.told = 0; this.lockK = 0; this.storm = null; if (this.G.vm) { const w = this.view; if (w.drawing || w.ink) { w.drawing = false; w.ink = null; } w.S.set(this.mode); } }
  forget() { this.mode = 'arcane'; this.reset(); } // the card was given back
  tell(a) { if (this.G.body) this.mine(a); const O = this.G.rules(); if (O?.linked && O.level) O.net.all('q', ['m', O.S.round, ...a]); }
  mine(a) { const b = this.G.body; if (a[0] === 0) b.shape(ORDER[a[1]]); else if (a[0] === 1) b.scrawl(cl(a[1], -1, 1), cl(a[2], -1, 1), !!a[3]); else if (a[0] === 2) b.scrawl(null); else b.spell('look'); } // your own figure does it too
  // ── the pen
  move(dx, dy) { const s = .00125 * this.G.options2.sens ** .5; this.pen[0] = cl(this.pen[0] + dx * s, -REACH[0], REACH[0]); this.pen[1] = cl(this.pen[1] - dy * s, -REACH[1], REACH[1]); }
  start() { const w = this.view; if (w.drawing) { w.stroke(); this.lastP = null; } else { this.pen = [0, 0]; w.begin(); w.sync(this.pen); this.lastP = null; this.G.au.play('stDraw'); } this.wait = 0; this.down = true; this.ink = 0; }
  stop() { // the button was let go
    this.down = false; const w = this.view, L = w.lines.filter(l => l.length > 2), len = L.reduce((n, l) => n + l.reduce((s, p, i) => s + (i ? Math.hypot(p[0] - l[i - 1][0], p[1] - l[i - 1][1]) : 0), 0), 0); if (len < .12) { w.drawing = false; w.ink = null; this.tell([2]); return; }
    if (L.length < 2 && line(L)) { this.wait = PAUSE; w.lift(); this.lastP = null; return; } this.judge(L);
  }
  judge(L) {
    const w = this.view, G = this.G, best = read(L)[0]; this.wait = 0; this.tell([2]); if (!best || best.off > FAR) { w.fizzle(); G.au.play('stFizz'); G.toast('THE STAFF DOES NOT KNOW THAT SIGN', 900); return; }
    const r = RUNE[best.id]; if (!r.ready || !MODES[best.id]) { w.fizzle(); G.au.play('stFizz'); G.toast(`${r.sign.toUpperCase()}: THIS POWER IS NOT MADE YET`, 1200); return; } this.take(best.id); w.seal(best.id, best.id);
  }
  take(id) { this.mode = id; this.cd = this.last = .82; const O = this.G.rules(); if (this.ward && id !== 'circle') this.burst(); this.tell([0, ORDER.indexOf(id)]); O?.ui?.shout?.(KIND[id].n.toUpperCase(), MODES[id].hex, 900); }
  plain() { if (this.mode === 'arcane' || this.view.busy) return; this.take('arcane'); this.view.S.become('arcane'); this.G.au.play('stTurn'); } // R: wash the sign off
  // ── who it is meant for: whoever is nearest to where you look and not behind something. It holds on a little
  find() {
    const O = this.G.rules(), X = O?.pw, cam = this.G.cam; if (!X) return null; const o = cam.position, d = cam.getWorldDirection(v).clone(); let best = null, m = 1e9; for (const f of X.foes(O.me)) { const to = f.c.clone().sub(o), L = to.length(); if (L > FARTHEST || L < .2) continue; const a = Math.acos(cl(to.dot(d) / L, -1, 1)), w = Math.max(CONE, Math.atan(1.5 / L)) * (this.lock === f.id ? 1.35 : 1); if (a > w) continue; const s = a * (this.lock === f.id ? .6 : 1) + L * .0012; if (s < m && (!X.wall(o, f.c) || !X.wall(o, f.c.clone().setY(f.c.y + .7 * f.size)))) { m = s; best = f; } } return best;
  }
  cast() {
    const G = this.G, O = G.rules(), X = O.pw, St = O.St, w = this.view, cam = G.cam, d = cam.getWorldDirection(V()), mz = G.vm.gunMuzzle(cam, V()), K = this.k; if (O.touch?.(cam.position, d, mz)) { this.cd = this.last = .22; w.fire('arcane'); G.au.play('stSpark'); return; }
    if (!O.fighting || O.down) return; if (this.mode === 'circle' && this.ward) return; const f = this.find(); this.lock = f?.id ?? null; const many = 1 + .6 * ((St.n || 1) - 1), k = St.dmg * many; this.cd = this.last = K.cd / St.rate; let p = mz, q = d; if (this.mode === 'arcane' && !f) { const h = G.W.ray(cam.position, d, 80, { glass: false }); q = (h ? h.p.clone() : cam.position.clone().addScaledVector(d, 80)).sub(mz).normalize(); }
    if (this.mode === 'star' || this.mode === 'bolt') { if (f) p = f.pos.clone().setY(f.pos.y + .3); else { const h = G.W.ray(cam.position, d, 60, { glass: false }); p = h ? h.p.clone().addScaledVector(h.n, .4) : cam.position.clone().addScaledVector(d, 32); } } if (this.mode === 'circle') { p = X.self()?.c.clone() || mz; this.ward = { t: WARD.t, got: 0, by: null, k }; }
    if (this.mode === 'bolt') { const z = this.storm; const n = z && z.t > 0 && f && z.id === f.id ? Math.min(3, z.n + 1) : 1; this.storm = { n, id: f?.id ?? null, t: 2.8 }; q = V(n, 0, 0); if (n > 1) O.ui?.shout?.(`STORM x${n}`, MODES.bolt.hex, 600); } // the same one again: the storm grows
    X.cast(K.spell, p, q, k, f?.id ?? null); w.fire(this.mode); G.body.spell(this.mode); const kick = { arcane: .18, star: .30, circle: .5, square: .8, tri: .30, bolt: .45, moon: .40 }[this.mode]; G.C.recV += kick; G.C.shake += kick * .16; G.C.punch += kick * 3;
  }
  // ── the barrier: what is left of a blow
  absorb(n, d, by) { const W = this.ward; if (!W || W.t <= 0) return n; const take = Math.min(n, WARD.hold - W.got), O = this.G.rules(); W.got += take; if (by) W.by = by; O.pw.wards?.get(O.me)?.hit(d.clone().negate()); this.G.au.play('stBlock'); this.G.C.shake += .10; O.ui?.shout?.(`${Math.round(W.got)} CAUGHT`, '#3dffce', 500); if (W.got >= WARD.hold - .01) W.t = 0; return n - take; }
  burst() { const W = this.ward, O = this.G.rules(); this.ward = null; if (!W || O.down) return; O.pw.cast('st_burst', O.pw.self()?.c || this.G.P.pos, V(W.got / 100, 0, 0), W.k, W.by); this.G.C.punch += 4; }
  // ── every frame
  update(dt, inp, up, live) {
    const w = this.view, G = this.G, O = G.rules(); this.others(dt); this.cd -= dt; if (this.storm) this.storm.t -= dt; if (!this.has) { if (this.mode !== 'arcane') this.forget(); this.hud(false); return; } if (this.ward) { this.ward.t -= dt; if (O.down) this.ward = null; else if (this.ward.t <= 0) this.burst(); } const on = up && live && !!O;
    if (!on) { if (w.drawing) { w.drawing = false; w.ink = null; this.tell([2]); } this.held = !!inp.alt; this.fireHeld = !!inp.fire; this.lock = null; this.hud(up); this.mark(null); return; }
    if (inp.alt && !this.held && !w.ink && !w.S.changing) { w.stop(); this.start(); this.held = true; } if (!inp.alt) { if (this.held && w.drawing && this.down) this.stop(); this.held = false; }
    if (w.drawing) { w.sync(this.pen.slice()); if (this.down) { const p = this.pen, l = this.lastP; if (!l || Math.hypot(p[0] - l[0], p[1] - l[1]) > .0055) { const n = l ? Math.min(6, Math.ceil(Math.hypot(p[0] - l[0], p[1] - l[1]) / .012)) : 1; for (let i = 1; i <= n; i++) l ? w.mark(l[0] + (p[0] - l[0]) * i / n, l[1] + (p[1] - l[1]) * i / n) : w.mark(...p); if (l && (this.ink += Math.hypot(p[0] - l[0], p[1] - l[1])) > .055) { this.ink = 0; G.au.playAt('stInk', 1, G.cam.position, G.cam, 60, 0, 1 + p[1] * 1.6); } this.lastP = p.slice(); } } else if ((this.wait -= dt) <= 0) this.judge(w.lines.filter(l => l.length > 2));
      if ((this.sendT -= dt) <= 0) { this.sendT = .07; this.tell([1, f2(this.pen[0] / REACH[0]), f2(this.pen[1] / REACH[1]), this.down ? 1 : 0]); } }
    if ((this.told -= dt) <= 0) { this.told = 3; this.tell([0, ORDER.indexOf(this.mode)]); } // for whoever missed it
    if ((this.lt = (this.lt || 0) - dt) <= 0) { this.lt = .06; this.lock = this.mode === 'circle' || w.drawing ? null : this.find()?.id ?? null; } const press = inp.fire && !this.fireHeld, tv = O.hover >= 0 || O.dum?.on && O.dum.hover >= 0; this.fireHeld = !!inp.fire;
    if (inp.fire && !w.busy && !w.S.changing && this.cd <= 0 && (press || !tv) && !(tv && this.tap === inp.fire && !press)) this.cast(); this.hud(true); this.mark(this.lock); w.guard = this.ward ? 1 : 0;
  }
  mark(id) { // a turning ring round whoever is meant
    const el = $('#aimed'); if (!el) return; const f = id && this.G.rules()?.pw?.body(id); let on = false; if (f) { v.copy(f.c).project(this.G.eyes); on = v.z < 1; if (on) { const D = f.c.distanceTo(this.G.cam.position), s = cl(26 * f.size / D * (95 / this.G.cam.fov), .45, 2.6); el.style.transform = `translate(${((v.x * .5 + .5) * innerWidth).toFixed(1)}px,${((-v.y * .5 + .5) * innerHeight).toFixed(1)}px) scale(${s.toFixed(2)})`; } } if (this.mo !== on) { this.mo = on; el.className = on ? 'on' : ''; } if (on && this.mc !== this.mode) { this.mc = this.mode; el.style.setProperty('--c', MODES[this.mode].hex); }
  }
  hud(on) {
    const el = $('#rune'), bk = $('#book'); if (!el) return; if (this.ho !== on) { this.ho = on; el.className = on ? 'on' : ''; } if (!on) { if (this.bo) { this.bo = false; bk.className = ''; } return; } if (this.hm !== this.mode) { this.hm = this.mode; el.style.setProperty('--c', MODES[this.mode].hex); el.innerHTML = `<div>${svg(this.mode)}</div><b>${this.k.n}</b><small>Right click: draw</small>`; }
    const q = this.ward ? this.ward.t / WARD.t : 1 - cl(this.cd / this.last, 0, 1), k = Math.round(q * 60) / 60; if (k !== this.hk) { this.hk = k; el.style.setProperty('--k', k); el.classList.toggle('go', k >= 1); }
    const d = this.view.drawing; if (d !== this.bo) { this.bo = d; if (!bk.innerHTML) bk.innerHTML = RUNES.filter(r => r.ready).map(r => `<div style="--c:${r.col}">${svg(r.id)}<b>${r.sign}</b><small>${r.n}</small></div>`).join(''); bk.className = d ? 'on' : ''; }
  }
  // ── other people's
  theirs(r, m) { const a = r.av; if (!num(...m.slice(2)) || !a) return; if (m[2] === 0 && ORDER[m[3]]) a.shape?.(ORDER[m[3]]); else if (m[2] === 1 && m.length === 6) a.scrawl?.(cl(m[3], -1, 1), cl(m[4], -1, 1), !!m[5]); else if (m[2] === 2) a.scrawl?.(null); else if (m[2] === 3) a.spell?.('look'); }
  others(dt) { // the line of light somebody else is drawing
    const O = this.G.rules(); if (!O?.R || !O.linked) return; for (const r of O.R.values()) { const z = r.av?.wz; if (!z || !r.av.vis || !z.line.length) continue; const L = z.line, C = MODES[z.S.mode].c, S = this.G.spells; for (let i = 1; i < L.length; i++) if (!L[i].up) S.seg(L[i - 1].p, L[i].p, C, .035, z.fade); if (z.pen) S.glow(L.at(-1).p, C.map(x => x * 2), .22, .05); else if ((z.fade -= dt * 2.4) <= 0) z.line.length = 0; }
  }
}
