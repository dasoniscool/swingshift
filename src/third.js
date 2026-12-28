// Third person: the camera hangs over your shoulder, and the crosshair stays in the middle of the screen.
// Everything that shoots, punches, grabs or looks at something still does so from your eyes; this file only turns those eyes towards the very spot the crosshair is on,
// so what you point at is what you hit. The picture itself is taken from behind right before it is drawn (show).
import * as T from 'three'; import { sideFix } from './portalview.js'; import { BIG } from './size.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, UP = V(0, 1, 0), sm = u => u * u * (3 - 2 * u), v1 = V(), v2 = V(), v3 = V(), e1 = new T.Euler(0, 0, 0, 'YXZ'), $ = s => document.querySelector(s), wrap = a => Math.atan2(Math.sin(a), Math.cos(a));
// metres for a body 1.8 m tall. back: how far behind, side: how far to the right, up: above the eyes, r: how much room the camera needs round itself
export const REST = { back: 2.78, side: .66, up: .10 }, AIM = { back: 1.42, side: .54, up: .02 }, ROOM = .17;
const RING = [[0, 0], [1, .7], [-1, .7], [1, -.7], [-1, -.7]];
export class Third {
  constructor(G) { this.G = G; this.cam = new T.PerspectiveCamera(75, 1, .06, 420); this.cam.rotation.order = 'YXZ'; this.k = 0; this.a = 0; this.sd = 1; this.want = 1; this.len = 0; this.out = 0; this.lag = V(); this.y = null; this.tp = -1; this.fade = 1; this.used = false; this.q = new T.Quaternion(); this.at = V(); this.scanT = 0; this.wasOn = false;
    this.x = Object.assign(document.createElement('div'), { id: 'cover', innerHTML: '<i></i><i></i>' }); $('#hud')?.append(this.x); }
  get on() { return !!this.G.options2.third && !this.G.hunted(); }
  get s() { return sm(this.k); }
  get hide() { return this.k > .30; } // your hands are put away, your body is there
  get eyes() { return this.k > 0 ? this.cam : this.G.cam; } // the camera the picture is really taken with, for anything drawn on top of it
  toggle() { const o = this.G.options2; o.third = !o.third; return o.third; }
  shoulder() { this.want = -this.want; }
  reset() { this.y = null; this.lag.set(0, 0, 0); this.len = this.out = 0; }
  // after the eyes have been placed, before anything looks through them. at: where the feet are, film: something else has the camera
  update(dt, at, film, scoped) {
    const G = this.G, P = G.P, cam = G.cam, C = G.C, W = G.W; P.offY = P.offP = 0; this.used = false; if (film) { this.k = 0; this.reset(); this.mark(false); this.solid(); return; }
    const go = this.on && !scoped; if (go && this.k === 0) this.reset(); this.k = cl(this.k + (go ? dt / .30 : -dt / (scoped ? .11 : .22)), 0, 1); if (this.k <= 0) { this.mark(false); this.solid(); if (this.wasOn) { this.wasOn = false; cam.layers.disable(1); } return; } this.used = true;
    const z = P.K.h / 1.8, ek = r => 1 - Math.exp(-r * dt), ads = G.vm.ads > .02 && this.armed ? G.vm.ads : 0; this.a += (ads - this.a) * ek(16); this.sd += (this.want - this.sd) * ek(11); const a = sm(cl(this.a, 0, 1)), mix = k => (REST[k] + (AIM[k] - REST[k]) * a) * z, eye = cam.position.clone();
    // who it hangs on: steps and landings are smoothed, speed leaves it a little behind
    if (this.tp !== P.tp) { this.tp = P.tp; this.reset(); } const ty = at.y + C.eye + C.dip * .45 * (G.options2.shake ?? 1); if (this.y === null || Math.abs(ty - this.y) > 6) this.y = ty; this.y += (ty - this.y) * ek(P.onGround ? 15 : 26); this.y = cl(this.y, ty - .45 * z, ty + .45 * z); v1.copy(P.vel).multiplyScalar(.024).clampLength(0, .62 * z).multiplyScalar(1 - .6 * a); this.lag.lerp(v1, ek(7));
    const f = e1.set(cam.rotation.x, cam.rotation.y, C.roll * .22 + C.tr, 'YXZ'); this.cam.quaternion.setFromEuler(f); const d = V(0, 0, -1).applyQuaternion(this.cam.quaternion), r = V(Math.cos(f.y), 0, -Math.sin(f.y)), glass = { glass: false }, room = ROOM * z;
    const mid = V(at.x, Math.min(at.y + P.height * .62, this.y), at.z), top = this.y + mix('up') - mid.y, c = W.ray(mid, UP, top + room, glass), B = mid.clone(); B.y += c ? Math.max(c.t - room, 0) : top;
    // out to the shoulder, then back, never into a wall; it comes in at once and goes out again gently
    const way = r.clone().multiplyScalar(this.sd >= 0 ? 1 : -1), S = mix('side') * Math.abs(this.sd), w = W.ray(B, way, S + room, glass), so = w ? Math.max(w.t - room, 0) : S; this.out = so < this.out ? so : this.out + (so - this.out) * ek(9); const O = B.addScaledVector(way, this.out);
    const fast = cl((P.vel.length() - 9) / 28, 0, 1), up = Math.max(0, d.y), D = mix('back') * (1 + .20 * fast * (1 - a)) * (1 - .30 * up), u = v2.crossVectors(r, d).normalize().clone(), back = d.clone().negate(); let L = D; for (const [i, j] of RING) { const o = v3.copy(O).addScaledVector(r, i * room * .8).addScaledVector(u, j * room * .8).clone(), h = W.ray(o, back, D + room, glass); if (h) L = Math.min(L, Math.max(h.t - room * .7, .05)); } this.len = L < this.len ? L : this.len + (L - this.len) * ek(5.5);
    const p = O.clone().addScaledVector(back, this.len); v1.copy(this.lag).negate(); const lh = v1.length(); if (lh > .01) { const h = W.ray(p, v2.copy(v1).divideScalar(lh).clone(), lh + room, glass); p.addScaledVector(v1, h ? Math.max(0, h.t - room) / lh : 1); } const s = this.s; this.cam.position.copy(eye).lerp(p, s);
    this.cam.fov = cam.fov * (1 - .10 * s); this.cam.aspect = cam.aspect; this.cam.updateProjectionMatrix(); this.cam.updateMatrixWorld(); this.fade = cl((this.cam.position.distanceTo(v1.set(at.x, this.y - .25 * z, at.z)) - .62 * z) / (.42 * z), 0, 1);
    // what is under the crosshair, starting beside your own body, never behind it
    const t0 = Math.max(0, v1.copy(eye).sub(this.cam.position).dot(d)) + .30 * z * s, o = this.cam.position.clone().addScaledVector(d, t0), h = W.ray(o, d, 260), b = G.bodies(o, d, h ? h.t : 260), t = b ? b.t : h ? h.t : 260; this.at.copy(o).addScaledVector(d, Math.max(t, .8)); const to = v1.copy(this.at).sub(eye).normalize(); if (to.dot(d) < .35) to.copy(d);
    const yaw = Math.atan2(-to.x, -to.z), pit = Math.asin(cl(to.y, -1, 1)); P.offY = wrap(yaw - cam.rotation.y); P.offP = pit - cam.rotation.x; cam.rotation.set(pit, yaw, cam.rotation.z); cam.updateMatrixWorld();
    // something stands between you and what you aim at: say where the shot would really end
    if ((this.scanT -= dt) <= 0) { this.scanT = .05; const l = this.at.distanceTo(eye), q = this.armed && l > 1.2 && W.ray(eye, to.clone(), l - .35); let show = null; if (q) { v2.copy(q.p).project(this.cam); if (v2.z < 1 && Math.hypot(v2.x * this.cam.aspect, v2.y) > .05) show = v2; } this.mark(!!show, show); }
  }
  solid() { if (this.fade === 1) return; this.fade = 1; const b = this.G.body; if (b && !b.smoky) b.mat.opacity = 1; } // it had faded because the camera came close: without this you would be missing from the next film
  get armed() { const G = this.G; return G.holding() === 'gun' && !!G.vm.shown && G.vm.shown !== 'grapple' && G.vm.shown !== 'portal'; }
  mark(on, p) { if (this.xo !== on) { this.xo = on; this.x.className = on ? 'on' : ''; } if (on) this.x.style.transform = `translate(${((p.x * .5 + .5) * innerWidth).toFixed(1)}px,${((-p.y * .5 + .5) * innerHeight).toFixed(1)}px)`; }
  // your own figure turns to where the shot goes, not to where the camera looks
  body(b, dt) {
    const P = this.G.P, k = this.s, e = 1 - Math.exp(-22 * dt); this.by = (this.by || 0) + (cl(P.offY || 0, -.6, .6) * k - (this.by || 0)) * e; this.bp = (this.bp || 0) + (cl(P.offP || 0, -.5, .5) * k - (this.bp || 0)) * e; b.yaw = P.yaw + this.by; b.pitch = cl(P.pitch + this.bp, -1.5, 1.5); b.mat.opacity = this.fade; b.wide = .105 * k;
  }
  // from here on the real camera stands where the picture is taken. air: 0..1, the camera of the comet slam has it
  show(air = 0) {
    if (!this.used || this.k <= 0) return; const c = this.G.cam, V1 = this.cam; if (air > 0) { c.position.lerpVectors(V1.position, c.position.clone(), air); this.q.copy(V1.quaternion).slerp(c.quaternion, air); c.quaternion.copy(this.q); } else { c.position.copy(V1.position); c.quaternion.copy(V1.quaternion); } c.fov = V1.fov; c.updateProjectionMatrix(); if (this.G.W.portals.length) sideFix(this.G.W.portals, c); c.updateMatrixWorld();
    this.wasOn = true; if (this.hide || air > .2) c.layers.enable(1); else c.layers.disable(1); const b = this.G.body, f = air > .2 ? 1 : this.fade; b.eye.visible = f > .5; for (const k in b.g.userData.w) if (f < .5) b.g.userData.w[k].visible = false; if (b.wz && f < .5) b.wz.K.visible = false;
  }
  // a shot, seen from outside: the arm jumps and fire comes out of the barrel
  shot(kind, big = 0) {
    const G = this.G, b = G.body; b.raise(); b.shoot(); if (!this.hide) return; const m = b.muzzle, d = G.cam.getWorldDirection(v1), heavy = kind === 'snipe' || kind === 'rpg' || kind === 'rev' ? 1.5 : 1, col = kind === 'plasma' ? [2.2, 1, 5] : kind === 'rail' ? [1, 2.6, 6] : [6, 3.3, 1.1];
    for (const [t, s] of [[.05, .30], [.20, .20], [.34, .12]]) G.fx.glow.add({ x: m.x + d.x * t, y: m.y + d.y * t, z: m.z + d.z * t, vx: G.P.vel.x, vy: G.P.vel.y, vz: G.P.vel.z, size: s * heavy * (1 + .3 * Math.min(big, 2)) * (.8 + Math.random() * .4), grow: -2, r: col[0], gr: col[1], b: col[2], life: .055 });
  }
}
