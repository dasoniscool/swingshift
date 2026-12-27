// The magic staff: drawing with the right mouse button, what shape it has, where the next spell goes, how often it may be cast, and the barrier.
// What a spell looks like and does is in staffbook.js (sent like any other spell), the hands in vmstaff.js, what others look like in avstaff.js.
// Packets: channel q, letter m: [m, round, 0, shape] the shape, [.. 1, x, y, on] the pen while drawing, [.. 2] stopped drawing, [.. 3] looks at it.
import * as T from 'three'; import { RUNES, RUNE, read, line, outline, FAR } from './runes.js'; import { MODES, ORDER, CHANGE } from './staffmodel.js'; import { BOARD, REACH } from './vmstaff.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, f2 = n => Math.round(n * 100) / 100, num = (...a) => a.every(Number.isFinite), v = V(), $ = s => document.querySelector(s);
export const WARD = { t: 2.5, hold: 90 }; // the barrier: seconds, how much damage it takes before it bursts early
export const HIT = 24; // what a cast without a sign does in all (three sparks)
const KIND = { arcane: { cd: .56, spell: 'st_spark', n: 'Arcane Sparks' }, star: { cd: .98, spell: 'st_star', n: 'Falling Stars' }, circle: { cd: 4.6, spell: 'st_aegis', n: 'Aegis' }, square: { cd: 1.0, spell: 'st_cube', n: 'Monolith' }, tri: { cd: .98, spell: 'st_beam', n: 'Piercing Beam' }, bolt: { cd: .86, spell: 'st_storm', n: 'Lightning' }, moon: { cd: 1.05, spell: 'st_moon', n: 'Crescent' } }, PAUSE = .8;
const svg = id => { if (id === 'arcane') return '<svg viewBox="-1.3 -1.3 2.6 2.6"><circle r=".42"/><path d="M0-1.1V-.7M0 1.1V.7M-1.1 0H-.7M1.1 0H.7"/></svg>'; return `<svg viewBox="-1.3 -1.3 2.6 2.6"><path d="${outline(id, 60).map(l => 'M' + l.map(p => `${p[0].toFixed(2)} ${(-p[1]).toFixed(2)}`).join('L')).join('')}"/></svg>`; };
export class Staff {
  constructor(G) { this.G = G; this.mode = 'arcane'; this.reset(); this.sign = V(); }
  get St() { return this.G.rules()?.St; } get has() { return !!this.St?.staff; } get view() { return this.G.vm.staff; } get drawing() { return this.view.drawing; } get k() { return KIND[this.mode]; }
  reset() { this.cd = 0; this.last = 1; this.ward = null; this.pen = [0, 0]; this.wait = 0; this.sendT = 0; this.held = false; this.inkT = 0; this.told = 0; this.storm = null; if (this.G.vm) { const w = this.view; if (w.drawing || w.ink) { w.drawing = false; w.ink = null; } w.S.set(this.mode); } }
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
  // ── where it goes: exactly what the crosshair is on, a wall or somebody. Nothing helps you aim
  point(far) { const O = this.G.rules(), cam = this.G.cam, o = cam.position, d = cam.getWorldDirection(V()), w = this.G.W.ray(o, d, far, { glass: false }); let t = w ? w.t : far, n = w?.n, who = null; for (const f of O.pw?.foes(O.me) || []) { const q = f.c.clone().sub(o), h2 = 1 - d.y * d.y; if (h2 < .02) continue; const l = (q.x * d.x + q.z * d.z) / h2; if (l < .2 || l > t) continue; if (Math.hypot(o.x + d.x * l - f.c.x, o.z + d.z * l - f.c.z) < .30 * f.size && Math.abs(o.y + d.y * l - f.c.y) < .8 * f.size) { t = l; n = null; who = f; } } return { p: o.clone().addScaledVector(d, t), n, d, who }; }
  struck() { this.storm = { n: Math.min(3, (this.storm?.t > 0 ? this.storm.n : 1) + 1), t: 2.8 }; this.G.rules()?.ui?.shout?.(`STORM x${this.storm.n}`, MODES.bolt.hex, 600); } // lightning hit somebody: the next one is bigger
  cast() {
    const G = this.G, O = G.rules(), X = O.pw, St = O.St, w = this.view, cam = G.cam, d = cam.getWorldDirection(V()), mz = G.vm.gunMuzzle(cam, V()), K = this.k; if (O.touch?.(cam.position, d, mz)) { this.cd = this.last = .22; w.fire('arcane'); G.au.play('stSpark'); return; }
    if (!O.fighting || O.down) return; if (this.mode === 'circle' && this.ward) return; const many = 1 + .6 * ((St.n || 1) - 1), k = St.dmg * many; this.cd = this.last = K.cd / St.rate; const A = this.point(80); let p = mz, q = A.p.clone().sub(mz); q = q.length() > 1.2 && q.dot(d) > .8 ? q.normalize() : d; // from the staff to exactly what the crosshair is on
    if (this.mode === 'star' || this.mode === 'bolt') { p = A.who ? A.who.pos.clone().setY(A.who.pos.y + .3) : A.p; if (A.n) p.addScaledVector(A.n, .4); } if (this.mode === 'circle') { p = X.self()?.c.clone() || mz; this.ward = { t: WARD.t, got: 0, by: null, k }; }
    if (this.mode === 'bolt') { const n = this.storm?.t > 0 ? this.storm.n : 1; q = V(n, 0, 0); }
    X.cast(K.spell, p, q, k); w.fire(this.mode); G.body.spell(this.mode); const kick = { arcane: .18, star: .30, circle: .5, square: .8, tri: .30, bolt: .45, moon: .40 }[this.mode]; G.C.recV += kick; G.C.shake += kick * .16; G.C.punch += kick * 3;
  }
  // ── the barrier: what is left of a blow
  absorb(n, d, by) { const W = this.ward; if (!W || W.t <= 0) return n; const take = Math.min(n, WARD.hold - W.got), O = this.G.rules(); W.got += take; if (by) W.by = by; O.pw.wards?.get(O.me)?.hit(d.clone().negate()); this.G.au.play('stBlock'); this.G.C.shake += .10; O.ui?.shout?.(`${Math.round(W.got)} CAUGHT`, '#3dffce', 500); if (W.got >= WARD.hold - .01) W.t = 0; return n - take; }
  burst() { const W = this.ward, O = this.G.rules(); this.ward = null; if (!W || O.down) return; O.pw.cast('st_burst', O.pw.self()?.c || this.G.P.pos, this.G.cam.getWorldDirection(V()).multiplyScalar(W.got / 100 + .01), W.k); this.G.C.punch += 4; }
  // ── every frame
  update(dt, inp, up, live) {
    const w = this.view, G = this.G, O = G.rules(); this.others(dt); this.cd -= dt; if (this.storm) this.storm.t -= dt; if (!this.has) { if (this.mode !== 'arcane') this.forget(); this.hud(false); return; } if (this.ward) { this.ward.t -= dt; if (O.down) this.ward = null; else if (this.ward.t <= 0) this.burst(); } const on = up && live && !!O;
    if (!on) { if (w.drawing) { w.drawing = false; w.ink = null; this.tell([2]); } this.held = !!inp.alt; this.fireHeld = !!inp.fire; this.hud(up); return; }
    if (inp.alt && !this.held && !w.ink && !w.S.changing) { w.stop(); this.start(); this.held = true; } if (!inp.alt) { if (this.held && w.drawing && this.down) this.stop(); this.held = false; }
    if (w.drawing) { w.sync(this.pen.slice()); if (this.down) { const p = this.pen, l = this.lastP; if (!l || Math.hypot(p[0] - l[0], p[1] - l[1]) > .0055) { const n = l ? Math.min(6, Math.ceil(Math.hypot(p[0] - l[0], p[1] - l[1]) / .012)) : 1; for (let i = 1; i <= n; i++) l ? w.mark(l[0] + (p[0] - l[0]) * i / n, l[1] + (p[1] - l[1]) * i / n) : w.mark(...p); if (l && (this.ink += Math.hypot(p[0] - l[0], p[1] - l[1])) > .055) { this.ink = 0; G.au.playAt('stInk', 1, G.cam.position, G.cam, 60, 0, 1 + p[1] * 1.6); } this.lastP = p.slice(); } } else if ((this.wait -= dt) <= 0) this.judge(w.lines.filter(l => l.length > 2));
      if ((this.sendT -= dt) <= 0) { this.sendT = .07; this.tell([1, f2(this.pen[0] / REACH[0]), f2(this.pen[1] / REACH[1]), this.down ? 1 : 0]); } }
    if ((this.told -= dt) <= 0) { this.told = 3; this.tell([0, ORDER.indexOf(this.mode)]); } // for whoever missed it
    const press = inp.fire && !this.fireHeld, tv = O.hover >= 0 || O.dum?.on && O.dum.hover >= 0; this.fireHeld = !!inp.fire;
    if (inp.fire && !w.busy && !w.S.changing && this.cd <= 0 && (press || !tv) && !(tv && this.tap === inp.fire && !press)) this.cast(); this.hud(true); w.guard = this.ward ? 1 : 0;
  }
  hud(on) {
    const el = $('#rune'), bk = $('#book'); if (!el) return; if (this.ho !== on) { this.ho = on; el.className = on ? 'on' : ''; } if (!on) { if (this.bo) { this.bo = false; bk.className = ''; } return; } if (this.hm !== this.mode) { this.hm = this.mode; el.style.setProperty('--c', MODES[this.mode].hex); el.innerHTML = `<div>${svg(this.mode)}</div><b>${this.k.n}</b><small>${this.G.km?.name('alt') || 'Right click'}: draw</small>`; }
    const q = this.ward ? this.ward.t / WARD.t : 1 - cl(this.cd / this.last, 0, 1), k = Math.round(q * 60) / 60; if (k !== this.hk) { this.hk = k; el.style.setProperty('--k', k); el.classList.toggle('go', k >= 1); }
    const d = this.view.drawing; if (d !== this.bo) { this.bo = d; if (!bk.innerHTML) bk.innerHTML = RUNES.filter(r => r.ready).map(r => `<div style="--c:${r.col}">${svg(r.id)}<b>${r.sign}</b><small>${r.n}</small></div>`).join(''); bk.className = d ? 'on' : ''; }
  }
  // ── other people's
  theirs(r, m) { const a = r.av; if (!num(...m.slice(2)) || !a) return; if (m[2] === 0 && ORDER[m[3]]) a.shape?.(ORDER[m[3]]); else if (m[2] === 1 && m.length === 6) a.scrawl?.(cl(m[3], -1, 1), cl(m[4], -1, 1), !!m[5]); else if (m[2] === 2) a.scrawl?.(null); else if (m[2] === 3) a.spell?.('look'); }
  others(dt) { // the line of light somebody else is drawing
    const O = this.G.rules(); if (!O?.R || !O.linked) return; for (const r of O.R.values()) { const z = r.av?.wz; if (!z || !r.av.vis || !z.line.length) continue; const L = z.line, C = MODES[z.S.mode].c, S = this.G.spells; for (let i = 1; i < L.length; i++) if (!L[i].up) S.seg(L[i - 1].p, L[i].p, C, .035, z.fade); if (z.pen) S.glow(L.at(-1).p, C.map(x => x * 2), .22, .05); else if ((z.fade -= dt * 2.4) <= 0) z.line.length = 0; }
  }
}
