// The end of a duel by the wave of the hammer. One blow, and the floor runs to them and throws them up; one sweep, and two walls of stone stand beside them;
// one more blow, and the walls clap shut. The winner has already turned round when it bursts.
import * as T from 'three'; import { BLUE } from './gravity.js'; import { gait, plan } from './finish.js'; import { Path, aimAt, sm } from './hamswing.js'; import { QT } from './caught.js'; import { Reel, mix, near, puls } from './reel.js'; import { pillar } from './hamair.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, R = (a = 1) => (Math.random() * 2 - 1) * a, UP = V(0, 1, 0), v1 = V(), v2 = V(), PI = Math.PI, W1 = PI * 2, f2 = n => Math.round(n * 100) / 100;
const FARJ = 4.3, HEADJ = 1.30, TURN = 5.02, CUT = [0, 1.16, 1.42, 1.90, 2.90, 3.62, 4.06, 4.66, 5.20];
// where: level floor, a straight line between the two, and room for the walls beside the loser
export function planJaws(A, K, size, W) {
  const fits = c => { const f = V(c[3] - c[0], 0, c[5] - c[2]).normalize(), x = V(f.z, 0, -f.x), a = V(c[0], c[1], c[2]); if (W.ray(a.clone().setY(a.y + .5 * size), UP, 3.3 * size)) return false; for (const s of [1, -1]) for (const h of [.5, 2.4]) if (W.ray(a.clone().setY(a.y + h * size), x.clone().multiplyScalar(s), 2.2 * size)) return false; for (const u of [.25, .5, .75]) { const p = a.clone().addScaledVector(f, u * f.dot(v1.set(c[3], c[4], c[5]).sub(a))), h = W.ray(p.setY(a.y + .6), V(0, -1, 0), 1.2); if (!h || Math.abs(h.p.y - a.y) > .12) return false; } return true; };
  for (const D of [FARJ, 3.5]) for (const r of [0, 4, 8]) for (let i = 0; i < (r ? 8 : 1); i++) { const a = i * .785 + r, o = V(A.x + Math.cos(a) * r, A.y, A.z + Math.sin(a) * r); if (r && W.ray(V(A.x, A.y + .8 * size, A.z), V(Math.cos(a), 0, Math.sin(a)), r + .5 * size)) continue; const c = plan(o, K, size, W, D); if (c && fits(c)) return c.map(f2); } return null;
}
const K = (t, a, x = [], h) => [t, [...a, ...[0, 0, 0].map((d, i) => x[i] ?? d)], h].filter(q => q !== undefined);
// hammer on its circle, hand, upper hand, twist, lean, drop, lunge, spin; fist up the shaft, nod, turn
const ACT = new Path([
  K(0, [1.25, 1.30, 0, 0, .13, -.30, -.30, .29, -.12, .02, .05, .35, 0], [0, .05]),
  K(.45, [1.85, 1.48, 0, 0, .09, -.06, -.28, .31, -.12, .10, .03, .45, 0], [0, -.05]),
  K(.95, [3.05, 1.57, 0, 0, .03, .35, -.04, .33, 0, .50, -.03, .50, 0], [0, -.40]),
  K(1.12, [3.38, 1.57, 0, 0, .02, .38, 0, .33, 0, .62, -.04, .50, 0], [0, -.50]),
  K(1.21, [2.05, 1.57, 0, 0, .01, .34, -.22, .29, 0, .12, .05, .90, 0], [0, -.20]),
  K(QT.one, [-.66, 1.57, 0, 0, 0, -.34, -.36, .23, 0, -.86, .32, 1.35, 0], [], 'h'),
  K(1.40, [-.58, 1.57, 0, 0, 0, -.33, -.36, .23, 0, -.81, .30, 1.35, 0]),
  K(1.92, [-.66, 1.57, 0, 0, .01, -.34, -.34, .25, 0, -.80, .32, 1.30, 0], [0, -.15]),
  K(2.30, [-1.62, 1.42, 0, 0, .24, -.34, -.16, .29, -.42, -.24, .16, .85, 0], [0, .05]),
  K(2.66, [-2.78, 1.32, 0, 0, .29, -.16, .05, .32, -.98, -.06, .16, .85, 0], [0, .10]),
  K(2.76, [-2.84, 1.30, 0, 0, .29, -.15, .06, .32, -1.02, -.06, .17, .85, 0], [0, .10]),
  K(QT.two, [-1.30, 1.44, 0, 0, .16, -.40, -.30, .27, -.04, -.34, .24, 1.05, 0], [0, .05]),
  K(3.05, [-.05, 1.48, 0, 0, .05, .02, -.46, .26, .24, .02, .06, .95, 0]),
  K(3.20, [1.30, 1.50, 0, 0, .0, .27, -.35, .28, .30, .32, -.03, .75, 0], [0, -.25]),
  K(3.55, [1.62, 1.50, 0, 0, .0, .32, -.26, .30, .24, .36, -.04, .65, 0], [0, -.25]),
  K(3.84, [2.05, .55, 0, 0, .25, .02, -.14, .32, -.98, .08, .10, .90, 0], [0, .05]),
  K(3.90, [2.10, .45, 0, 0, .26, .0, -.12, .32, -1.05, .04, .12, .92, .10], [0, .05]),
  K(4.03, [.45, .32, 0, 0, .08, .06, -.40, .28, -.05, .22, .0, .60, 2.90]),
  K(4.12, [1.55, 1.10, 0, 0, .04, .32, -.24, .31, 0, .34, -.03, .70, 5.20]),
  K(4.17, [1.35, 1.52, 0, 0, .02, .26, -.32, .28, 0, -.05, .08, 1.05, 6.05]),
  K(QT.three, [-.66, 1.57, 0, 0, 0, -.34, -.36, .23, 0, -.88, .33, 1.35, W1], [], 'h'),
  K(4.32, [-.58, 1.57, 0, 0, 0, -.33, -.36, .23, 0, -.83, .31, 1.35, W1]),
  K(4.70, [-.64, 1.57, 0, 0, .01, -.34, -.34, .25, 0, -.76, .30, 1.20, W1], [0, -.25]),
  K(4.98, [1.60, 1.52, 0, 0, .20, -.12, -.30, .27, -.10, .02, .04, .40, W1], [.18, .0]),
  K(5.16, [2.42, 1.50, 0, 0, .24, -.17, -.22, .27, -.14, .04, .03, .30, W1], [.22, .10]),
  K(9.40, [2.40, 1.50, 0, 0, .24, -.18, -.22, .27, -.14, .03, .02, .25, W1], [.22, .06])]);
const heatOf = t => Math.max(.14 + .5 * near(t, .5, 1.36, .3), .5 * near(t, 1.3, 2.2, .1), .9 * near(t, 2.6, 3.5, .15), .85 * near(t, 3.7, 4.5, .12), .18);
const STONES = [[0, 3.25, .98, .40, 0], [.92, 2.55, .60, .55, .05], [-.88, 2.75, .62, .5, .03], [1.55, 1.70, .42, .8, .09], [-1.50, 1.45, .46, .8, .10]]; // along the line, height, width, flatness, how much later
export class JawsFilm extends Reel {
  constructor(G) { super(G); this.A = { ...QT, floor: QT.burst }; this.LOOKS = [[2.4, 2.4, .5, 1.5], [1.6, -3.4, .8, 2], [2.2, .4, .5, 1.5]]; this.pil = this.add(pillar()); }
  begin() { const run = Math.min(this.s.distanceTo(this.k) / this.z, 1.25); this.W = run; this.turn = PI; this.last = this.k.clone().addScaledVector(this.f, run * this.z); this.head = this.k.clone().addScaledVector(this.f, -HEADJ * this.z).setY(this.a.y); this.jaw = []; }
  wrap() { for (const j of this.jaw || []) if (!j.s.gone) this.G.punch.ham.rocks.smash(j.s, 6); this.jaw = []; }
  walk(t) { return this.W > .05 ? gait(cl(t - 5.24, 0, 1.31), this.W) : null; }
  act(b) {
    const t = this.t, a = ACT.at(t), B = V(), E = V(), w = t > 5.2 ? this.walk(t) : null; b.pos.copy(this.k); if (w) b.pos.addScaledVector(this.f, w.x * this.z); this.still(b, true); if (t >= TURN) b.yaw = this.yaw + PI * sm((t - TURN) / .16); b.vel.set(0, 0, 0); aimAt(a[0], a[1], a[2], a[3], B, E); const tense = near(t, .85, 1.14, .1) + near(t, 3.25, 3.7, .1), up = sm((t - 4.92) / .2), st = w ? Math.sin(cl((t - 5.30) / 1.24, 0, 1) * PI * 2) : 0; let drop = a[10]; if (w) for (const f of w.F) { f[1] += .055; drop = Math.max(drop, .895 - f[1] - Math.sqrt(Math.max(.04, .832 ** 2 - f[0] ** 2))); }
    b.script = { ham: 1, p: V(a[4] + Math.sin(t * 91) * .004 * tense, a[5] + Math.sin(t * 2.6) * .008 * up, a[6]), b: B, e: E, lh: a[7], twist: a[8] + st * .08, lean: a[9], drop, lunge: w ? 0 : a[11], spin: a[12] % W1 > 6.28 ? 0 : a[12] % W1, round: 1, slip: a[13], nod: a[14], turn: a[15] + .30 * sm((t - 6.5) / .5) * (1 - sm((t - 7.2) / .2)), butt: 0, high: 0, floor: Math.max(near(t, 1.28, 1.95, .03), near(t, QT.two - .04, QT.two + .03, .02), near(t, QT.three - .02, 4.72, .03)), heat: heatOf(t), surge: Math.max(puls(t, QT.one), puls(t, QT.two, 4), puls(t, QT.three, 4)), part: 1, pull: near(t, .6, 1.2, .15) + near(t, 3.1, 3.7, .15), stones: t > .5 && t < 1.2 || t > 2.5 && t < 2.94, trail: .7 * near(t, 1.14, 1.34, .04) + .8 * near(t, 2.80, 3.30, .06) + .8 * near(t, 3.92, 4.26, .05), ...(w && { feet: w.F }), ...(up > 0 && { left: V(-.30, -.46, -.04 - .16 * st), free: up }) };
  }
  cam(t) {
    let i = CUT.length - 1; while (t < CUT[i]) i--; const k = t - CUT[i], u = this.u, C = this.body.C, D = this.D, h = (C.y - this.a.y) / u; let p, l, f, roll = 0, sh = 0;
    if (i === 0) { const e = sm(k / 1.2); p = this.at(-1.75 + .35 * e, .80 - .14 * e, .52); l = this.at(D * .72, -.06, .92 + .10 * e); f = 44 - 9 * e; roll = -.04; }
    else if (i === 1) { p = this.at(D - 2.75, .95, .24); l = this.at(D - .55, 0, .62 - .15 * sm(k / .12)); f = 62; roll = .08; }
    else if (i === 2) { const e = k / .48, x = mix(D - 2.0, 1.25, e); p = this.at(x, 1.35 + .1 * e, .42); l = this.at(-.35, -.05, .82); f = 66 + 12 * e; roll = -.06 - .05 * e; sh = .010; }
    else if (i === 3) { const e = sm(k / .9), y = sm(k / .25); p = this.at(-1.95 - .25 * e, 1.30 - .30 * e, .20 + .05 * e); l = v1.copy(this.at(.30, 0, .95)).lerp(v2.copy(C), .82 * y).clone(); f = 60 - 5 * e; roll = .10 - .08 * e; }
    else if (i === 4) { const e = sm(k / .5), q = sm(k / .7); p = this.at(-4.9 + .35 * q, .30, .55 + .25 * q); l = this.at(.3, 0, 1.25 + .42 * e); f = 58 - 3 * q; roll = -.03; sh = .010 * near(t, 2.98, 3.45, .06); }
    else if (i === 5) { const e = k / .44; p = this.at(D + 1.35 - .10 * e, -.90, 1.55 - .1 * e); l = this.at(D * .35, .05, 1.42); f = 52 - 4 * e; roll = .05; }
    else if (i === 6) { const e = sm(k / .6), z = 1 - Math.exp(-Math.max(t - QT.shut, 0) * 6); p = this.at(-4.0 - .7 * z, .22, .62 + .2 * z); l = this.at(.1, 0, 1.62); f = 50 + 9 * z - 4 * e; roll = .03 - .05 * z; }
    else if (i === 7) { const e = sm(k / .6); p = this.at(-3.7 + .7 * e, 1.75 - .55 * e, .55 + .25 * e); l = this.at(0, 0, 1.50 + .12 * e); f = 52 - 8 * e; roll = -.06; sh = .004 + .010 * e; }
    else { const W = this.W, e = sm(k / 1.9), z = Math.exp(-Math.max(t - QT.burst, 0) * 5) * (t > QT.burst ? 1 : 0); p = this.at(D + W + 1.95 + .25 * e, .78 - .20 * e, .42 + .10 * e); l = this.at(D + .1, -.10, 1.10 - .05 * e); f = 50 - 5 * e + 6 * z; roll = .03 - .03 * e; }
    return { i, p, l, f, roll, sh };
  }
  look(fin) {
    const t = this.t, c = v2.copy(this.body.C).clone(), w = Math.max(.34 * near(t, 3.35, 4.24, .25), .52 * near(t, 4.70, QT.burst - .03, .25)); if (w > .01) this.spot(fin, t > 4.6 ? this.at(0, 0, 1.6) : c, w, .9, .5); this.cuts(fin, [[QT.shut, .07]]); for (const [a, k] of [[QT.one, .30], [QT.two, .34]]) { const x = t - a; if (x >= 0 && x < .25) fin.imp.value = Math.max(fin.imp.value, k * (1 - x / .25)); } const x = t - QT.burst; if (x >= 0 && x < .22) { fin.white.value = Math.max(fin.white.value, .26 * (1 - x / .22) ** 1.5); fin.imp.value = Math.max(fin.imp.value, .42 * (1 - x / .22)); }
    const fast = .8 * near(t, 1.44, 1.90, .06); fin.speed.value = fast * (this.G.options2.lines ?? 1); if (fast > 0) fin.focus.value.set(.5, .5);
  }
  // the walls: straight out of the floor leaning away, up, shaking, shut
  walls(t) {
    const X = this.G.punch?.ham?.rocks, u = this.u; if (!X) return; if (t >= QT.two + .02 && !this.jaw.length && t < QT.shut) for (const s of [1, -1]) STONES.forEach(([o, len, wide, flat, late], i) => this.jaw.push({ sd: s, o: o * (s > 0 ? 1 : -1) + (i ? s * .16 : 0), late: late + (s < 0 ? .03 : 0), i, s: X.add({ p: this.a, dir: UP, len: len * u, wide: wide * u, flat, face: this.x.clone(), man: true, k: 0, g: .8, col: this.col }) }));
    const shut = cl((t - QT.three - .015) / (QT.shut - QT.three - .015), 0, 1) ** 2, glow = t > QT.shut ? .45 + .75 * sm((t - 4.45) / .8) : .42 + .35 * near(t, QT.two, 3.5, .1), trem = .010 * near(t, 3.4, 4.2, .2) + .022 * sm((t - 4.7) / .6) + .05 * Math.exp(-Math.max(0, t - QT.shut) * 14) * (t > QT.shut ? 1 : 0);
    for (const j of this.jaw) { const r = cl((t - QT.two - .02 - j.late) / .30, 0, 1), k = r >= 1 ? 1 : 1.05 * (1 - (1 - r) ** 3), low = j.i > 2 ? .5 : 1, L = mix(mix(.62, .27, sm((t - QT.two - .1) / .4)), -.44 * (j.i ? .92 : 1), shut) * (j.i > 2 ? .85 : 1) + trem * Math.sin(t * 77 + j.i * 2 + j.sd); j.s.k = k; j.s.g = glow * low; j.s.p.copy(this.a).addScaledVector(this.x, j.sd * mix(1.32, 1.20, shut) * u).addScaledVector(this.f, j.o * u); j.s.dir.copy(UP).multiplyScalar(Math.cos(L)).addScaledVector(this.x, j.sd * Math.sin(L)).addScaledVector(this.f, j.o * .05).normalize(); }
  }
  play(dt, t) {
    const G = this.G, F = G.fx, Q = this.q, u = this.u, av = this.av, B = this.body, P = G.punch, ham = P.ham, X = ham?.rocks, q = ham?.quake, head = av.hamAt ? av.hamAt.clone() : this.k.clone(), C = B.C.clone(), say = (...a) => this.say(...a), hp = this.head.clone().setY(this.a.y + .05), fl = this.a.clone().setY(this.a.y + .05), tower = this.at(0, 0, 1.7);
    this.once('lift', .06, () => say('hamUp', head, .7)); this.once('gasp', .30, () => say('agony', B.head, .5)); { const k = near(t, .55, 1.16, .2); if (k > .01) { this.suck(head, 220 * k, 2 * u, .28, dt); G.view.glow(head, .6 * k, BLUE); } } this.once('sw1', 1.13, () => say('hamSwing', head, 1));
    // the first blow: the floor runs
    this.once('one', QT.one, () => { say('hamHit', hp, 1); G.C.shake += 1; this.shake = 1.6; G.view.flash(hp, 1.2, BLUE); q?.pit(this.head, UP, 1.3 * u, this.box, 12); q?.dome(hp, 2.0 * u, .3); F.ring(hp, UP, 5 * u, 0x8fb0ff, .5, .8); P.wave?.(hp, UP, 5 * u, 0x3c66ff, .5); F.chip(hp, UP, UP, 34, .08, 9); F.puff(hp, UP, 36, 8, .26, .36);
      const L = this.head.distanceTo(this.a) / u, n = Math.ceil(L / .30), T1 = QT.reach - QT.one - .03; for (let i = 1; i <= n; i++) { const e = i / n, at = T1 * e ** .9, w = .30 + .35 * e; for (const s of [-1, 0, 1]) X?.add({ p: this.head.clone().addScaledVector(this.f, -(e * L - (s ? .12 : 0) - .15) * u).addScaledVector(this.x, (s * w + R(.07)) * u), dir: UP.clone().addScaledVector(this.f, -.62 - R(.15)).addScaledVector(this.x, s * .45), len: (s ? .42 : .70) * (.55 + .75 * e) * (.85 + .3 * Math.random()) * u, wide: (s ? .15 : .21) * (.8 + .4 * Math.random()) * u, at, up: .09, hold: .34 + .3 * Math.random(), sink: .35, g: .75, col: this.col }); } });
    if (t > QT.one && t < QT.reach) { const e = ((t - QT.one) / (QT.reach - QT.one - .03)) ** (1 / .9), p = v2.copy(this.head).lerp(this.a, Math.min(e, 1)).setY(this.a.y + .1).clone(); G.view.glow(p, 1.0, BLUE); this.n = (this.n || 0) + dt; if (this.n > .05) { this.n = 0; say('quake', p, .9); F.puff(p, UP, 7, 5, .22, .34); F.chip(p, UP, UP, 7, .06, 7); } for (let i = Math.floor(dt * 220 + Math.random()); i > 0; i--) F.glow.add({ x: p.x + R(.5) * u, y: p.y, z: p.z + R(.5) * u, vx: -this.f.x * 6 + R(3), vy: 3 + 7 * Math.random(), vz: -this.f.z * 6 + R(3), g: 12, st: .05, size: .014, r: .9, gr: 1.5, b: 4.2, life: .35 + .3 * Math.random() }); }
    // it arrives
    this.once('reach', QT.reach, () => { say('stoneUp', fl, 1); say('hamBody', C, 1); say('gravUp', fl, .8); G.C.shake += .9; this.shake = 1.6; G.view.flash(fl, 1.8, BLUE); F.ring(fl, UP, 4 * u, 0xcfdcff, .4, .8); P.wave?.(C, UP, 3.4 * u, 0x4a66ff, .4); F.puff(fl, UP, 40, 9, .28, .4); F.chip(fl, UP, UP, 40, .10, 11); this.burst(fl, 80, 15, 2); q?.pit(this.a, UP, 1.0 * u, this.box, 11); for (let i = 0; i < 9; i++) { const a = i * .698 + R(.15), d = V(Math.cos(a), 0, Math.sin(a)); X?.add({ p: this.a.clone().addScaledVector(d, .42 * u), dir: d.clone().multiplyScalar(.5).add(UP), len: (.8 + .7 * Math.random()) * u, wide: .17 * u, at: Math.random() * .04, up: .09, hold: .70 + .2 * Math.random(), sink: .3, g: .7, col: this.col }); } const H = G.gore; H.more = 1; for (let i = 0; i < 6; i++) { const e = V(R(.6), 1, R(.6)).normalize(); H.spray?.(C, e, 22, 11, .3, 1.7); H.strand?.(C, e, 10, 14, .02); } });
    const hold = near(t, 2.3, QT.three, .25); if (hold > .01) { for (let j = 0; j < 3; j++) { let p = fl.clone(); for (let i = 1; i <= 6; i++) { const s = i / 6, a = t * 5 + j * 2.1 + s * 4, r = .38 * u * Math.sin(s * PI), g = fl.clone().lerp(C, s).add(v1.set(Math.cos(a) * r, 0, Math.sin(a) * r)).add(v1.set(R(.04), 0, R(.04))); Q.put(3, p, g, .014 * u, [.5, .7, 2.2], .7 * hold); p = g; } } Q.put(0, C, C, 1.15 * u, [.18, .26, 1.0], .35 * hold); }
    // the sweep: the walls
    this.once('sw2', 2.78, () => say('hamSwing', head, 3.7)); this.once('two', QT.two, () => { const p = head.clone().setY(this.a.y + .05); say('hamHit', p, .6); say('stoneUp', fl, 1.3); G.C.shake += 1; this.shake = 2.0; G.view.flash(p, 1.4, BLUE); F.chip(p, UP, this.f.clone().negate().add(UP).normalize(), 30, .08, 12); F.ring(p, UP, 3 * u, 0x8fb0ff, .4, .8); F.puff(p, UP, 18, 6, .2, .3); }); for (let s = -1; s < 2; s += 2) this.once('wall' + s, QT.two + .06, () => { for (let i = -1; i < 2; i++) { const p = this.a.clone().addScaledVector(this.x, s * 1.35 * u).addScaledVector(this.f, i * .8 * u).setY(this.a.y + .05); F.puff(p, UP, 16, 6, .30, .4); F.chip(p, UP, UP, 16, .10, 10); if (!i) { q?.pit(p.clone().setY(this.a.y), UP, .9 * u, this.box, 11); F.ring(p, UP, 2.4 * u, 0x9fb8ff, .4, .7); } } });
    this.walls(t); if (t > 3.2 && t < QT.three && Math.random() < dt * 40) { const s = Math.random() < .5 ? 1 : -1; F.dust.add({ x: this.a.x + this.x.x * s * 1.7 * u + R(.6), y: this.a.y + (1 + 2 * Math.random()) * u, z: this.a.z + this.x.z * s * 1.7 * u + R(.6), vx: 0, vy: -.5, vz: 0, g: 5, size: .03 + .05 * Math.random(), r: .5, gr: .52, b: .56, a: .8, life: 1 }); }
    this.once('hush', 3.42, () => { if (this.me) G.au.play('hamFull', .6); }); this.once('sw3', 3.92, () => say('hamSwing', head, 4.9));
    // the last blow, and they shut
    this.once('three', QT.three, () => { say('hamHit', hp, 1); G.C.shake += 1; this.shake = 1.6; G.view.flash(hp, 1.6, BLUE); q?.dome(hp, 2.4 * u, .35); F.ring(hp, UP, 6 * u, 0x8fb0ff, .4, .8); F.chip(hp, UP, UP, 24, .08, 9); F.puff(hp, UP, 24, 8, .24, .34); });
    this.once('shut', QT.shut, () => { const p = this.at(0, 0, 1.9); say('stoneShut', p, 1.4); if (this.me) G.au.play('stoneShut', 1); G.C.shake += 1.3; this.shake = 2.6; F.ring(p, this.x, 4.2 * u, 0xffffff, .3, .8); F.ring(p, this.f, 3.6 * u, 0xcfdcff, .34, .6); P.wave?.(p, this.x, 5 * u, 0x4a66ff, .4); for (const d of [this.f, this.f.clone().negate()]) { F.puff(p, d, 26, 9, .30, .42); F.chip(p, d, d, 30, .10, 12); } F.puff(p, UP, 14, 6, .26, .36); });
    // it glows from inside, and goes
    { const k = sm((t - 4.55) / .75) * (t < QT.burst ? 1 : 0); if (k > .01) { G.view.glow(tower, .45 * k, BLUE); for (let i = 0; i < 4; i++) { const a = this.f.clone().multiplyScalar(i % 2 ? 1 : -1).addScaledVector(this.x, R(.35)).addScaledVector(UP, R(.8)).normalize(), p = this.at(0, 0, .8 + 1.9 * Math.random()); Q.put(3, p, p.clone().addScaledVector(a, (.7 + 1.5 * Math.random() * k) * u), .022 * u * k, [.6, .8, 2.5], .8 * k); } Q.put(0, tower, tower, (.7 + .5 * k) * u, [.20, .30, 1.3], .22 * k); this.suck(tower, 220 * k, 3 * u, .3, dt); } } this.once('charge', 4.62, () => { say('gravUp', tower, 1); this.hum = 1; if (this.me) G.au.hum?.(1); }); for (let i = 0; i < 4; i++) this.once('crack' + i, 4.70 + i * .16, () => say(i % 2 ? 'bones' : 'quake', tower, .7 + .2 * i));
    this.once('burst', QT.burst, () => {
      this.hum = 0; G.au.hum?.(0); say('stoneBurst', tower, 1.2); say('hamPop', tower, 1.2); if (this.me) G.au.play('stoneBurst', 1); G.C.shake += 1.3; this.shake = 2.4; for (const j of this.jaw) X.smash(j.s, 13, this.at(0, 0, .6)); this.jaw = []; G.view.flash(tower, 1.9, BLUE); F.ring(fl, UP, 10 * u, 0x9fb8ff, .8, .8); F.ring(tower, UP, 6 * u, 0xffffff, .34, .8); for (let i = 0; i < 3; i++) P.wave?.(tower, UP, (5 + 3 * i) * u, 0x3c66ff, .5 + .12 * i, i * .04); q?.dome(fl, 5 * u, .4); q?.pit(this.a, UP, 1.8 * u, this.box, 14); F.puff(tower, UP, 60, 13, .46, .46); this.burst(tower, 190, 28); this.dust(fl, 40, 12, .55); for (let i = 0; i < 46; i++) { const d = v1.set(R(), .2 + .9 * Math.random(), R()).normalize(); X?.chunk(tower.clone().addScaledVector(d, .4 * u), d.clone().multiplyScalar(5 + 12 * Math.random()), (.05 + .13 * Math.random()) * u, this.a.y, new T.Color(this.col.x, this.col.y, this.col.z), .9); }
    });
    const o = (t - QT.burst) / 1.0; this.pil.visible = o > 0 && o < 1; if (this.pil.visible) { const e = 1 - (1 - o) ** 3; this.pil.position.copy(fl); this.pil.scale.set((.7 + 1.5 * e) * u, (8 + 7 * e) * u, (.7 + 1.5 * e) * u); this.pil.material.uniforms.k.value = .6 * (1 - o) ** 1.4; } if (t > QT.burst) G.view.glow(tower, .9 * Math.exp(-(t - QT.burst) * 1.6), BLUE);
    if (this.W > .05) for (let i = 1; i < 3; i++) this.once('s' + i, 5.24 + .62 * i, () => { say('finStep', av.pos, .8); G.C.shake += .08; F.puff(av.pos.clone().setY(this.a.y + .05), UP, 6, 2, .10, .24); });
  }
}
