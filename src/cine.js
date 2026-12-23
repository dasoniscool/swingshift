// Cinematic mode: after a sword kill the camera leaves your eyes, the line is traced over a body that does not know it is dead yet, and only then does it come apart.
// Alone, the world nearly stops for it. Online nothing is slowed down for anyone: only the dead get this camera, or the winner of a round.
import * as T from 'three';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, UP = V(0, 1, 0), io = k => { k = cl(k, 0, 1); return k * k * (3 - 2 * k); }, v1 = V(), v2 = V(), q1 = new T.Quaternion(), m1 = new T.Matrix4();
const WAIT = .17, FLY = .42, BACK = .42;

export class Cine {
  constructor(G) { this.G = G; this.on = false; this.queue = []; this.b = 0; this.ink = 0; this.k = this.gk = 1; this.bars = ['top', 'bottom'].map(s => { const d = document.createElement('div'); d.style.cssText = `position:fixed;left:0;right:0;${s}:0;height:0;background:#000;pointer-events:none;z-index:3`; document.body.append(d); return d; }); }
  get want() { return this.G.options2.cine !== false; }
  // me: it is my own body. net: the world keeps going
  start(list, { me = false, net = false, done } = {}) { this.cutAt = undefined; this.flash = 0;
    list = list.filter(c => c.S); if (!list.length || this.on) return false; const G = this.G, c = G.cam; let best = null, bd = -2; for (const x of list) { const a = v1.copy(x.S.at).sub(c.position).normalize().dot(c.getWorldDirection(v2)); if (a > bd) { bd = a; best = x; } }
    this.c = best; this.list = list; this.on = true; this.me = me; this.net = net; this.done = done; this.t = 0; this.b = 0; this.e = { p: c.position.clone(), q: c.quaternion.clone(), f: c.fov }; this.shot(); this.clicked = false; document.body.classList.add('cine'); G.au.play('still'); return true;
  }
  // a film that brings its own camera (finish.js): the winner's and the loser's screens show it
  roll(f, net) { if (this.on) this.stop(); const c = this.G.cam; this.film = f; this.on = true; this.me = false; this.net = net; this.k = this.gk = 1; this.t = 0; this.c = null; this.e = { p: c.position.clone(), q: c.quaternion.clone(), f: c.fov }; document.body.classList.add('cine'); }
  // a clear view of the cut: try both sides, then further round
  shot() {
    const S = this.c.S, G = this.G, f = this.f = S.at.clone().lerp(this.c.center, this.me ? .7 : .3), from = v1.copy(this.me ? G.cam.getWorldDirection(v2).negate() : this.e.p.clone().sub(f)).setY(0).normalize().clone(), D = this.me ? 4.1 : cl(1.45 + S.size * 3.2, 1.9, 3.3), s = Math.random() < .5 ? 1 : -1; let best = null, bs = -1; const sl = S.hole ? null : S.G.flatMap(g => g.M)[0]?.dir; /* a hole is best seen from the front */
    for (const a of [.62 * s, -.62 * s, 1.05 * s, -1.05 * s, .25 * s, 1.6 * s, -1.6 * s, 2.5]) { const y = this.me ? .34 : f.y - S.foot > 1.2 ? -.16 : .16, d = from.clone().applyAxisAngle(UP, a).setY(y).normalize(), h = G.W.ray(f, d, D + .4), l = Math.min(D, (h ? h.t : 99) - .35) / D; const s1 = l * (1 - (sl && !this.me ? .45 * Math.abs(d.dot(sl)) : 0)) - Math.abs(a) * .03; if (s1 > bs) { bs = s1; best = { a, y, l: Math.max(l * D, .7) }; } } this.from = from; this.o = best; this.dir = s;
  }
  stop() { this.queue = []; if (!this.on) return; this.on = false; const F = this.film; this.film = null; F?.stop(); this.b = 0; this.k = this.gk = 1; document.body.classList.remove('cine'); this.G.cam.layers.disable(1); const d = this.done; this.done = null; d?.(); }
  skip() { if (this.film) { if (!this.net && this.film.t > .8) this.stop(); return; } if (this.on && this.t > .6 && !this.net) { const S = this.c.S; if (this.me) this.stop(); else if (S.end === undefined || this.t < S.end) this.cutAt = this.t; } }
  update(dt) {
    if (this.queue.length) { if (!this.on) this.start(this.queue); this.queue = []; }
    for (const x of this.bars) x.style.height = (this.b * 10.5).toFixed(2) + 'vh'; const S = this.c?.S; if (this.film) { this.b = this.film.bars; if (this.film.over) this.stop(); return; } if (!this.on) { this.ink = Math.max(0, this.ink - dt * 4); return; }
    this.t += dt; const t = this.t, u = S.t, gone = u >= S.go, since = u - S.go, end = this.cutAt ?? WAIT + S.go + (S.mode === 'burst' ? 1.35 : 1.05); S.end = end;
    if (this.me) { this.b = io((t - .04) / .55); if (t > end + .55) return this.stop(); } else { this.b = io((t - WAIT) / FLY) * (1 - io((t - end) / BACK)); if (t > end + BACK) { this.cutAt = undefined; return this.stop(); } }
    // time: still, then a slow fall, then back to normal
    const back = this.me ? 0 : cl((t - end) / BACK, 0, 1); this.k = gone ? (.32 + .68 * back) : .03; this.gk = gone ? (since < .12 && S.mode === 'burst' ? .9 : .42) + .58 * back : u > S.split ? .5 : .10;
    if (!this.clicked && u >= S.split) { this.clicked = true; if (S.ash) this.G.C.shake += .2; else { this.flash = .075; this.G.au.play('seal'); if (S.mode === 'slow') this.G.au.play('slide'); this.G.C.shake += S.mode === 'burst' ? .5 : .12; } } if (S.ash) { this.ink = 0; return; } const ink = u < S.split ? .85 * io(t / .3) : Math.max(0, .85 - (u - S.split) * 1.1); this.ink = Math.max(ink, 0) * (1 - back);
  }
  // the last word on where the camera is this frame
  view(dt) {
    if (this.film) { const c = this.G.cam; this.film.view(dt, c, { p: c.position.clone(), q: c.quaternion.clone(), f: c.fov }); return; } if (!this.on) return; const G = this.G, c = G.cam, S = this.c.S, o = this.o, u = S.t; if (!this.me) this.e = { p: c.position.clone(), q: c.quaternion.clone(), f: c.fov }; const want = u > S.go ? v1.copy(S.at).add(S.off).lerp(this.c.center, this.me ? .85 : .55) : v1.copy(S.at).lerp(this.c.main.c, this.me ? .7 : .3).add(S.off); this.f.lerp(want, 1 - Math.exp(-(this.me ? 14 : 5) * dt));
    const turn = o.a + this.dir * -.13 * this.t, push = 1 - .10 * cl(u / S.go, 0, 1) + (u > S.go ? (this.me ? .45 : .12) * io((u - S.go) / .8) : 0), d = this.from.clone().applyAxisAngle(UP, turn).setY(o.y).normalize(), w = G.W.ray(this.f, d, o.l * push + .35), p = v2.copy(this.f).addScaledVector(d, Math.max(.6, Math.min(o.l * push, (w ? w.t : 99) - .3))), sh = G.C.shake * .03 * (G.options2.shake ?? 1);
    q1.setFromRotationMatrix(m1.lookAt(p, this.f, UP)); const tilt = .07 * this.dir * this.b; const b = this.b, L = this.e; c.position.copy(L.p).lerp(p, b); c.quaternion.copy(L.q).slerp(q1, b); c.rotateZ(tilt); c.rotateX((Math.random() - .5) * sh); c.rotateY((Math.random() - .5) * sh); c.fov = L.f + ((this.me ? 56 : 44) - L.f) * b; c.updateProjectionMatrix(); c.updateMatrixWorld(); if (b > .3 && (this.me || p.distanceTo(L.p) > 1.4 && c.position.distanceTo(L.p) > 1.4)) c.layers.enable(1); /* not while flying through your own shoulders */ else c.layers.disable(1);
  }
  look(fin, dt) { this.film ? this.film.look(fin) : fin.dim.value = 0; fin.ink.value = Math.max(fin.ink.value, this.ink); if (this.flash > 0) { this.flash -= dt; fin.cut.value = 1; } }
}
