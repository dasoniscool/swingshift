// Everything a player has set up for themselves: colours, optics, trails and crosshairs. Loads it, saves it, and puts it on the guns, on the body others see and on the screen.
import * as T from 'three';
import { rimOf, cleanLook, trailOf, kindOf, paint, WEAPONS, HASTRAIL } from './look.js'; import { PANE } from './optics.js'; import { cleanCross, drawCross, BASE } from './crosshair.js';
const N = 640;
export class Gear {
  constructor(G) {
    this.G = G; this.L = cleanLook(G.store.get('look', {})); const X = G.store.get('cross', {}) || {}; this.X = { hip: cleanCross(X.hip, 'hip'), optic: cleanCross(X.optic, 'optic'), scope: cleanCross(X.scope, 'scope') };
    const c = this.cv = document.createElement('canvas'); c.width = c.height = N; this.tex = new T.CanvasTexture(c); this.tex.premultiplyAlpha = true; this.tex.generateMipmaps = false; this.tex.minFilter = T.LinearFilter; PANE.map.value = this.tex; PANE.size.value = N; this.s = 1; this.k = ''; this.hud = document.querySelector('#cross canvas'); this.hk = '';
  }
  skin(id) { return this.L[id] ||= {}; }
  // id: only this weapon
  wear(id) { const { vm, models } = this.G; for (const k in id ? { [id]: 1 } : WEAPONS) vm.wear(k, this.L[k], models); this.body(this.G.body3(), id); if (!id || id === 'grapple') paint(this.G.claw(), 'grapple', this.L.grapple); if (!id || id === 'snipe') this.scope(); if (!id || id === 'portal') this.rims(); }
  rims() { const { pv, vm } = this.G, r = rimOf(this.L); vm.pgCol?.set(r.a); this.G.mine?.().forEach((X, i) => { if (!X) return; const c = i ? r.b : r.a; X.hue?.set(c); pv?.tint(X, { c, m: r.m }); }); } // the portals that are already open
  body(b, id) { if (b && (b.look || Object.keys(this.L).length)) b.wear(this.L, id); }
  scope() { this.G.aim.use(this.G.vm.optic.snipe, this.X.scope); }
  save() { this.G.store.set('look', this.L = cleanLook(this.L)); } saveCross() { this.G.store.set('cross', this.X); this.k = this.hk = ''; this.scope(); }
  // whose bullet is it, and what colours does that player want? x: what the shot was fired with
  tint(x) { if (x?.gen || x?.pet) return null; const { mp, hunt, gun } = this.G; if (!x || x.own) return this.of(this.L, gun.kind); if (hunt.on) return x.who?.me ? this.of(this.L, 'gun') : this.of(x.who?.av?.look, 'gun'); const r = mp?.on && mp.R.get(x.who); return r ? this.of(r.av.look, kindOf(r.St)) : null; }
  of(L, id) { return HASTRAIL.includes(id) && L?.[id]?.t ? trailOf(L[id].t) : null; }
  size(w, h, pr) { this.s = Math.max(.5, pr * h / 1080); PANE.res.value.set(Math.floor(w * pr), Math.floor(h * pr)); this.k = this.hk = ''; }
  // the picture in the optics. ads: how far the gun is up, move and shoot: how far it is thrown open
  pane(ads, move, shoot, hot) { PANE.on.value = ads > .35 ? 1 : 0; if (ads <= .35) return; const C = this.X.optic, q = Math.round, mv = C.im || C.um || C.rm ? q(move * 2) / 2 : 0, sh = C.if || C.uf || C.rm ? q(shoot * 2) / 2 : 0, k = [mv, sh, hot && C.hc].join(); if (k === this.k) return; this.k = k; const x = this.cv.getContext('2d'); x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, N, N); x.translate(N / 2, N / 2); drawCross(x, C, { s: this.s, move: mv, shoot: sh, hot }); this.tex.needsUpdate = true; }
  // the crosshair on the screen. gun: false for the grapple and other things you do not shoot with: then it is only the dot
  cross(gun, move, shoot, hot) {
    const C = this.X.hip, r = devicePixelRatio || 1, s = Math.max(.6, innerHeight / 1080) * r, k = [gun, Math.round(move * 2), Math.round(shoot * 2), hot, s].join(); if (k === this.hk) return; this.hk = k; const c = this.hud, n = Math.ceil(300 * s) * 2, x = c.getContext('2d'); if (c.width !== n) { c.width = c.height = n; c.style.width = c.style.height = n / r + 'px'; c.style.margin = -n / 2 / r + 'px'; } x.setTransform(1, 0, 0, 1, 0, 0); x.clearRect(0, 0, n, n); x.translate(n / 2, n / 2);
    drawCross(x, gun || C.al ? C : { ...C, i: 0, u: 0, r: 0, v: 0, k: 0, d: 1, ...(!C.d && { dz: BASE.hip.dz, do: 1, dq: 0 }) }, { s, move, shoot, hot });
  }
}
