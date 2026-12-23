// The end of a duel by the sun axe. The other one drops to their knees; the winner walks up dragging the axe over the floor, lifts it, a sun is born on its point,
// and it is lowered over them until nothing is left. Everything is timed by the clock of the dying body (melt.js), so picture and flesh never drift apart.
// Every screen plays it by itself: the message about the kill carries where the two of them stand.
import * as T from 'three'; import { FIRE, N3, clock } from './sun.js'; import { lamp } from './targets.js'; import { Quads } from './plasma.js'; import { Track } from './rig.js'; import { leg } from './avatar.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, R = (a = 1) => (Math.random() * 2 - 1) * a, UP = V(0, 1, 0), DOWN = V(0, -1, 0), v1 = V(), v2 = V(), q1 = new T.Quaternion(), m1 = new T.Matrix4(), sm = u => { u = cl(u, 0, 1); return u * u * (3 - 2 * u); }, f2 = n => Math.round(n * 100) / 100;
export const NEAR = 1.72, LAST = 5.55, BACK = .40; // how far apart they end up (in body sizes), when the picture lets go, and how long it takes to get back behind your eyes
const CUT = [0, 1.32, 2.62, 4.22]; // the four shots
// the winner: hand, shaft, edge (in arm's reach of the shoulders), upper hand, twist, lean, drop, lunge, nod, turn, both hands, heat, sun
const KEYS = [
  [0, [.27, -.50, .10], [.16, -.64, .75], [0, -.76, -.65], .30, -.22, .10, .03, .30, .10, .10, 0, .45, 0],
  [1.22, [.27, -.50, .10], [.16, -.64, .75], [0, -.76, -.65], .30, -.22, .06, .03, .30, .22, .10, 0, .55, 0],
  [1.48, [.24, -.44, -.14], [.30, .10, -.95], [-.2, -.95, -.1], .30, .20, .12, .10, .55, .20, .05, .6, .65, 0],
  [1.80, [.13, .02, -.27], [.03, .99, -.10], [-.75, .06, -.66], .30, -.05, -.16, .02, .70, -.35, 0, 1, .85, .012],
  [2.42, [.11, .10, -.24], [.02, 1.0, -.03], [-.75, .02, -.66], .30, 0, -.22, 0, .72, -.50, 0, 1, 1, .33],
  [2.70, [.12, .08, -.22], [.04, .99, .12], [-.75, .02, -.66], .30, .05, -.24, .02, .72, -.40, 0, 1, 1, .36],
  [3.02, [.07, -.30, -.27], [-.03, .50, -.865], [-.55, -.72, -.42], .30, .12, .20, .10, .95, .28, 0, 1, 1, .40],
  [4.10, [.06, -.27, -.33], [-.04, .47, -.88], [-.55, -.72, -.42], .30, .16, .27, .14, 1.05, .36, 0, 1, 1.05, .47],
  [4.42, [.07, -.28, -.30], [-.03, .52, -.85], [-.55, -.72, -.42], .30, .10, .18, .10, .95, .30, 0, 1, 1.05, .30],
  [4.60, [.08, -.26, -.27], [0, .66, -.75], [-.6, -.6, -.5], .30, .05, .08, .06, .75, .20, 0, 1, .7, 0],
  [5.10, [.24, -.30, -.20], [.02, .995, -.05], [-.9, .02, -.43], .30, -.08, 0, 0, .25, .34, .10, .25, .30, 0],
  [6.60, [.25, -.31, -.19], [.03, .995, -.03], [-.9, .02, -.43], .30, -.08, 0, 0, .22, .38, .12, .1, .12, 0]];
const SCRIPT = new Track(...KEYS.map(k => [k[0], [...k[1], ...k[2], ...k[3], ...k.slice(4)], k[0] === 1.80 || k[0] === 3.02 ? 's' : 's']));
// heavy steps: where the body is (in body sizes from the start) and where each foot stands, left and right, ahead of the hips and off the floor
const GO = .06, WALK = 1.24; export const steps = D => D < .1 ? 0 : Math.max(1, Math.round(D / .62));
export function gait(t, D) {
  const n = steps(D), S = WALK / (n || 1), u = cl((t - GO) / S, 0, n), i = Math.min(Math.floor(u), Math.max(n - 1, 0)), k = u - i, x = n ? D / n * (i + .45 * k + .55 * sm((k - .10) / .85)) : 0, at = j => j <= 0 ? (j === 0 ? .20 : -.24) : j * D / n + (j === n ? .27 : .20), foot = right => { const mine = (i % 2 === 0) === right, j = n ? (mine ? i + 1 : i) : right ? 0 : -1; if (!n || !mine) return [at(j) - x, 0]; const w = sm((k - .08) / .84); return [at(i - 1) + (at(i + 1) - at(i - 1)) * w - x, Math.sin(w * Math.PI) * .13]; }; const F = [foot(false), foot(true)];
  return { x, F };
}
export function actAt(t, D = 1.9) { const a = SCRIPT.at(t), g = gait(t, D), H = .895; let drop = a[12]; for (const f of g.F) { f[1] += .055; const need = H - f[1] - Math.sqrt(Math.max(.04, .832 ** 2 - f[0] ** 2)); drop = Math.max(drop, need); } for (const f of g.F) { const [p, q] = leg(f[0], H - drop - f[1]), back = Math.max(0, -Math.sin(p + q)); f[1] += back * .115; } const st = Math.sin((t - GO) / WALK * steps(D) * Math.PI) * (t < GO + WALK ? 1 : 0), sh = t > 3 && t < 4.4 ? 1 : 0; return { p: V(a[0] + Math.sin(t * 71) * .004 * sh, a[1] + Math.sin(t * 63) * .004 * sh, a[2]), b: V(a[3], a[4], a[5]).normalize(), e: V(a[6], a[7], a[8]), lh: a[9], twist: a[10], lean: a[11], drop, lunge: a[13], nod: a[14], turn: a[15], free: 1 - a[16], left: V(-.25, -.50, -.04 - .17 * st), feet: g.F, heat: a[17], sun: a[18], white: t > 4.2 ? .5 : .15 + .15 * sm((t - 1.75) / .8), part: 1 }; }
// where it can be played: right here, or the nearest place that has level floor, headroom and space for two; or null. The first picture is a cut, so nobody sees them being moved there
export function plan(A, K, size, W, near = NEAR) {
  const c = V(A.x, A.y + .8 * size, A.z); for (const r of [0, 1.2, 2.4, 4, 6, 8.5]) for (let i = 0; i < (r ? 8 : 1); i++) { const a = i * .785 + r, d = V(Math.cos(a), 0, Math.sin(a)); if (r && W.ray(c, d, r + .4 * size)) continue; const p = room(v1.copy(A).addScaledVector(d, r).clone(), K, size, W, near); if (p) return p; } return null;
}
function room(A, K, size, W, near) {
  const g = W.ray(v1.copy(A).setY(A.y + .8 * size), DOWN, 60); if (!g || g.n.y < .92 || g.box.glass) return null; const a = V(A.x, g.p.y, A.z), base = V(K.x - A.x, 0, K.z - A.z); if (base.lengthSq() < .04) base.set(0, 0, 1); base.normalize(); const clear = (p, d, L) => [.35, .95, 1.6].every(h => !W.ray(v2.copy(p).setY(p.y + h * size).clone(), d, L));
  if (W.ray(v2.copy(a).setY(a.y + .5 * size).clone(), UP, 1.9 * size)) return null;
  for (const r of [0, .4, -.4, .8, -.8, 1.3, -1.3, 1.9, -1.9, 2.5, -2.5, 3.14]) { const d = base.clone().applyAxisAngle(UP, r), D = near * size; if (!clear(a, d, D + .45 * size)) continue; const k = a.clone().addScaledVector(d, D), f = W.ray(v2.copy(k).setY(k.y + .6).clone(), DOWN, 1.2); if (!f || Math.abs(f.p.y - a.y) > .12 || f.box.glass || W.ray(v2.copy(k).setY(k.y + .5 * size).clone(), UP, 2.35 * size)) continue; let run = 0; for (const L of [1.9, 1.4, .9, .5]) if (clear(k, d, (L + .3) * size)) { const s = k.clone().addScaledVector(d, L * size), h = W.ray(v2.copy(s).setY(s.y + .6).clone(), DOWN, 1.2); if (h && Math.abs(h.p.y - a.y) < .12) { run = L; break; } } const s = k.clone().addScaledVector(d, run * size); return [...a.toArray(), ...k.toArray(), ...s.toArray()].map(f2); } return null;
}
export class Finish {
  constructor(G) { this.G = G; this.q = new Quads(G.scene, 420, [1.6, .6, .1], [2.6, 1.9, 1.]); this.on = false; this.bits = []; }
  // body: what is left of the loser (a Melt with a scene), av: the winner's figure, me: 'win' | 'lose' | null (just watching: no camera)
  start(body, av, me, net, done) {
    if (!body?.film || !av || this.on) return false; const G = this.G, c = body.o.scene; this.body = body; this.av = av; this.me = me; this.net = net; this.done = done; this.a = V(c[0], c[1], c[2]); this.k = V(c[3], c[4], c[5]); this.s = V(c[6], c[7], c[8]); this.f = this.k.clone().sub(this.a).setY(0).normalize(); this.u = body.size; this.z = av.size || this.u; this.on = true; this.bits.length = 0; this.said = {}; this.shotN = -1; this.yaw = Math.atan2(this.f.x, this.f.z);
    av.visible = true; this.keep = av.act; av.act = (b, dt) => this.act(b, dt); this.D = this.s.distanceTo(this.k) / this.z; this.side(); if (me === 'lose') G.cine.roll(this, net); G.au.duck?.(4.6); return true;
  }
  get t() { return this.body.t; } warm(show) { this.q.begin(.01); this.q.put(0, V(), V(), .01, [1, 1, 1]); this.q.end(); show(this.q.mesh); }
  // where the winner is and what the legs do: two heavy steps
  act(b, dt) {
    const t = this.t, D = this.D; b.pos.copy(this.s).addScaledVector(this.f, -gait(t, D).x * this.z).setY(this.k.y); b.vel.set(0, 0, 0); b.yaw = this.yaw; b.pitch = 0; b.ground = true; b.slide = b.duck = false; b.wall = 0; b.hook = null; b.reloading = false; b.stag = 0; b.batC = null; b.axeC = null; b.an = 9; b.script = actAt(t, D); b.axeW = Math.max(b.axeW, t > .02 ? 1 : 0);
  }
  // ── the camera
  side() { // which side has more room
    let best = 1, bs = -1; const W = this.G.W, x = V().crossVectors(UP, this.f); for (const s of [1, -1]) { let n = 0; for (const [a, b, h, L] of [[1.9, -1.1, .6, 1], [.8, 0, .4, 1.2], [1.3, .75, 1, 2], [3, -.6, 1.1, 1]]) { const d = x.clone().multiplyScalar(s * a).addScaledVector(this.f, b), l = d.length() * this.u, w = W.ray(v1.copy(this.a).setY(this.a.y + h * this.u).clone(), d.normalize(), l); n += L * (w ? w.t / l : 1); } if (n > bs) { bs = n; best = s; } } this.x = x.multiplyScalar(best);
  }
  at(f, s, y) { return this.a.clone().addScaledVector(this.f, f * this.u).addScaledVector(this.x, s * this.u).setY(this.a.y + y * this.u); }
  cam(t) { // where from, where to, how wide
    let i = CUT.length - 1; while (t < CUT[i]) i--; const k = t - CUT[i]; let p, l, f, roll = 0;
    if (i === 0) { p = this.at(-2.05 - .12 * k, 1.35 - .14 * k, .66 - .05 * k); l = this.at(.62 - .12 * k, .06, .92); f = 50 - 3 * k; roll = -.05; }
    else if (i === 1) { const e = sm(k / 1.3); p = this.at(.62 - .10 * k, .92 + .10 * k, .30 + .10 * e); l = this.at(1.42, .08, 1.38 + .78 * e); f = 56 + 6 * e; roll = .07 - .05 * e; }
    else if (i === 2) { const e = k / 1.6; p = this.at(.42 - .22 * e, 2.30 - .55 * e, .86 + .04 * e); l = this.at(.50 - .24 * e, 0, 1.15 - .04 * e); f = 46 - 5 * sm(e); roll = -.04 + .05 * e; }
    else { const e = sm(k / 1.3); p = this.at(-.55 - .15 * e, 2.75 + .45 * e, .82 + .25 * e); l = this.at(.72, 0, 1.06); f = 42; roll = .02; }
    return { i, p, l, f, roll };
  }
  view(dt, c, L, b) {
    const t = this.t, G = this.G, s = this.cam(t), W = G.W; if (s.i !== this.shotN) { this.shotN = s.i; this.lim = 1; } v1.copy(s.p).sub(s.l); const D = v1.length(), h = W.ray(s.l, v1.divideScalar(D).clone(), D + .3), want = h ? Math.max(.35, (h.t - .3) / D) : 1; this.lim = want < this.lim ? want : this.lim + (want - this.lim) * (1 - Math.exp(-4 * dt)); const p = s.l.clone().addScaledVector(v1, D * this.lim), T0 = performance.now() / 1000, sh = (G.options2.shake ?? 1) * (.0035 + G.C.shake * .022 + .010 * sm((t - 3) / .4) * (1 - sm((t - 4.3) / .2)));
    p.x += Math.sin(T0 * 1.3) * .012; p.y += Math.sin(T0 * 1.7 + 1) * .010; q1.setFromRotationMatrix(m1.lookAt(p, s.l, UP)); const out = 1 - sm((t - LAST) / BACK), k = this.me === 'lose' ? 1 : out; if (k >= 1) { c.position.copy(p); c.quaternion.copy(q1); } else { c.position.copy(L.p).lerp(p, k); c.quaternion.copy(L.q).slerp(q1, k); } c.rotateZ(s.roll * k); c.rotateX(R(sh) * k); c.rotateY(R(sh) * k); c.fov = L.f + (s.f - L.f) * k; c.updateProjectionMatrix(); c.updateMatrixWorld(); if (k > .3) c.layers.enable(1); else c.layers.disable(1);
  }
  get bars() { return sm(this.t / .16) * (1 - sm((this.t - LAST) / BACK)); }
  get over() { return !this.on || this.t > LAST + BACK; }
  look(fin) { // the world goes dark around the sun
    const t = this.t, k = this.on ? sm((t - 1.45) / .75) * (1 - sm((t - 4.52) / .35)) : 0; fin.dim.value = k * .94; if (k > .001) { v1.copy(this.sp || this.a).project(this.G.cam); fin.sun.value.set(v1.x * .5 + .5, v1.y * .5 + .5, v1.z < 1 ? 1 : 0, .30 + 1.1 * (this.r || 0)); } if (t > 4.5 && t < 4.62 && this.me) fin.white.value = Math.max(fin.white.value, .55 * (1 - (t - 4.5) / .12));
  }
  stop() { if (!this.on) return; this.on = false; if (this.av) { this.av.act = this.keep || null; this.av.script = null; this.av.an = 9; this.av.axeW = 0; if (this.av.fx) this.av.fx.sun.visible = this.av.fx.arc.visible = false; } this.q.begin(0); this.q.end(); const d = this.done; this.done = null; d?.(); }
  once(k, at, f) { if (!this.said[k] && this.t >= at) { this.said[k] = 1; f(); } }
  // ── fire, dust and noise around the two of them
  update(dt) {
    if (!this.on) return; const G = this.G, t = this.t, Q = this.q, F = G.fx, u = this.u, av = this.av, say = (n, p, x = 1) => G.au.playAt(n, x, p, G.cam, 130, this.me ? .75 : 0); if (this.body.t > LAST + BACK || !this.body.g.parent) return this.stop();
    const hub = av.axeM ? v1.set(0, 0, -.868).applyMatrix4(av.axeM).clone() : this.k.clone(), sp = this.sp = (av.sunP || hub).clone(), r = this.r = t > 1.7 && t < 4.6 ? av.sunR || 0 : 0; Q.begin(dt);
    if (this.me === 'win') this.once('roll', .03, () => { G.stand(this.k, this.yaw); G.cine.roll(this, this.net); }); // the blow itself is still seen through your own eyes
    this.once('a', 0, () => { say('finStart', this.a); }); for (let i = 1, n = steps(this.D); i <= n; i++) this.once('s' + i, GO + WALK / n * (i - .10), () => { say('finStep', av.pos); G.C.shake += .16; F.puff(av.pos.clone().setY(this.a.y + .05), UP, 9, 2.4, .10, .28); });
    if (t > .1 && t < 1.42) { const p = hub.clone().setY(this.a.y + .03), sc = v2.copy(this.f).multiplyScalar(1); if (Math.random() < dt * 60) for (let i = 0; i < 3; i++) F.glow.add({ x: p.x + R(.05), y: p.y, z: p.z + R(.05), vx: sc.x * (2 + 4 * Math.random()) + R(1.2), vy: .8 + 2.4 * Math.random(), vz: sc.z * (2 + 4 * Math.random()) + R(1.2), g: 9, drag: 1, st: .04, size: .010, r: 4.6, gr: 2, b: .5, life: .2 + Math.random() * .35 }); if (Math.random() < dt * 14) F.puff(p, UP, 1, 1, .10, .3); } // the edge scrapes over the floor
    this.once('drag', .1, () => say('finDrag', hub)); this.once('rise', 1.36, () => say('finRise', sp)); this.once('born', 1.80, () => { say('sunBorn', sp); G.C.shake += .35; G.view.flash(sp, 1.8, FIRE); F.ring(sp, v1.copy(G.cam.position).sub(sp).normalize().clone(), 1.6 * u, 0xffb040, .5, .8); });
    if (t > 1.45 && t < 2.55) for (let i = Math.floor(dt * 150 + Math.random()); i > 0; i--) { const y = Math.random() * 2 - 1, h = Math.sqrt(1 - y * y), D = (.8 + 1.1 * Math.random()) * u; this.bits.push({ a: Math.random() * 6.283, y: y * D, r: h * D, s: (Math.random() < .85 ? 1 : -1) * (2.4 + 3 * Math.random()), t: 0, d: .5 + .45 * Math.random(), z: .010 + .012 * Math.random() }); } // sparks spiral in from everywhere
    this.bits = this.bits.filter(b => (b.t += dt) < b.d); for (const b of this.bits) { const k = b.t / b.d, w = 1 - k * k, a = b.a + b.s * k * k, p = v1.set(sp.x + Math.cos(a) * b.r * w, sp.y + b.y * w, sp.z + Math.sin(a) * b.r * w); Q.put(0, p, p, b.z * (1.5 + 2.5 * k), [2.8, 1.2, .25], Math.min(1, k * 4) * 1.4); }
    if (r > .02) {
      const pulse = 1 + .10 * Math.sin(t * 9); lamp(sp, 2.4 * sm(r / (.35 * u)) * pulse); G.view.flash(sp, (.5 + 3.2 * r) * pulse, FIRE); this.body.sun(sp); Q.put(0, sp, sp, r * 8, [1.3, .46, .07], .20);
      this.arcs ||= []; if (this.arcs.length < 6 && Math.random() < dt * 11) { const a = V(R(), R(), R()).normalize(); this.arcs.push({ a, b: a.clone().add(V(R(), R(), R()).multiplyScalar(.9)).normalize(), t: 0, d: .5 + Math.random() * .6, h: .4 + Math.random() * .7 }); } this.arcs = this.arcs.filter(o => { o.t += dt; const k = o.t / o.d; if (k >= 1) return false; const H = Math.sin(k * Math.PI) * o.h, al = Math.sin(k * Math.PI) ** .6; let q = null; for (let i = 0; i <= 10; i++) { const j = i / 10, p = o.a.clone().lerp(o.b, j).normalize().multiplyScalar(r * (.96 + H * Math.sin(j * Math.PI) ** .8)).add(sp); if (q) Q.put(3, q, p, r * .075, [1.5, .5, .08], al); q = p; } return true; });
      for (let i = Math.floor(dt * 70 + Math.random()); i > 0; i--) { const a = v1.set(R(), R(), R()).normalize(); F.glow.add({ x: sp.x + a.x * r, y: sp.y + a.y * r, z: sp.z + a.z * r, vx: a.x * 1.4, vy: a.y * 1.4 + .5, vz: a.z * 1.4, g: -.6, drag: 1.4, st: .03, size: .010 + .008 * Math.random(), r: 4.4, gr: 1.7, b: .3, life: .5 + Math.random() * .7 }); }
      if (t > 3.0 && t < 4.4) { // fire pours down over them
        const h = this.body.mid; for (let i = Math.floor(dt * 34 + Math.random()); i > 0; i--) { const a = v1.set(R(.5), -.8, R(.5)).normalize().multiplyScalar(r * .9).add(sp), d = v2.copy(h).add(v2.clone().set(R(.25), R(.4), R(.25))).sub(a); G.rockets.puffs.add({ x: a.x, y: a.y, z: a.z, vx: d.x * 3.2, vy: d.y * 3.2, vz: d.z * 3.2, drag: 1.5, rise: .6, s0: .07, s1: .34 * u, life: .36 + Math.random() * .16, heat: 1.15, cool: 1.7, alpha: .26, tone: .3 }); }
        for (let i = Math.floor(dt * 40 + Math.random()); i > 0; i--) { const a = Math.random() * 6.283, q = (.4 + 1.5 * Math.random()) * u; F.glow.add({ x: this.a.x + Math.cos(a) * q, y: this.a.y + .04, z: this.a.z + Math.sin(a) * q, vx: -Math.cos(a) * 1.2, vy: 1.4 + 2.4 * Math.random(), vz: -Math.sin(a) * 1.2, g: -1, drag: .8, st: .03, size: .008 + .008 * Math.random(), r: 4.2, gr: 1.5, b: .25, life: .6 + Math.random() * .8 }); } }
    }
    if (t > 1.75 && t < 4.62) G.au.sun(sp, G.cam, 1.5); else if (this.loud) G.au.sun(null, G.cam); this.loud = t > 1.75 && t < 4.62;
    this.once('low', 2.72, () => say('axeSwing', sp, .7)); this.once('melt', 2.85, () => { say('melt', this.a, 1.6); say('agony', this.a); G.C.shake += .3; });
    this.once('out', 4.50, () => { say('sunOut', sp, 1.6); G.view.flash(sp, 3, FIRE); G.C.shake += .7; F.ring(sp, UP, 3.4 * u, 0xffa040, .55, .9); F.ring(sp, v1.copy(G.cam.position).sub(sp).normalize().clone(), 2.6 * u, 0xffe0a0, .4, .9); F.glow.add({ x: sp.x, y: sp.y, z: sp.z, size: 1.6, grow: -9, r: 6, gr: 4.4, b: 2.6, life: .17 }); for (let i = 0; i < 110; i++) { const a = v1.set(R(), R(), R()).normalize(), s = 4 + 11 * Math.random(); F.glow.add({ x: sp.x, y: sp.y, z: sp.z, vx: a.x * s, vy: a.y * s + 1, vz: a.z * s, g: 3, drag: 1.8, st: .035, size: .012 + .010 * Math.random(), r: 4.6, gr: 1.8, b: .35, life: .5 + Math.random() * 1.1 }); } });
    this.once('rest', 5.02, () => { say('finStep', av.pos, .8); G.C.shake += .10; }); Q.end();
  }
}
