// The body on the wheel, and the clock of the throwing-knife ending: when the wheel turns how fast, when which kunai leaves which hand and where it goes in.
// Lengths are in bodies (1.8 m tall = the size they are modelled in) from the foot of the wheel's axle; at() puts them where the clearing really is: far above every map.
import * as T from 'three'; import { Crush } from './crush.js'; import { ALL, KIN } from './melt.js'; import { BIG } from './size.js'; import { BODY } from './targets.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, UP = V(0, 1, 0), v1 = V(), v2 = V(), q1 = new T.Quaternion(), e1 = new T.Euler(), m1 = new T.Matrix4(), one = V(1, 1, 1), sm = u => { u = cl(u, 0, 1); return u * u * (3 - 2 * u); }, mix = (a, b, k) => a + (b - a) * k, PI = Math.PI, { SH, HJ, UA, FA, TH, SN } = BODY;
export const O = V(0, 600, 0), S = BIG, HUB = 1.40, TILT = .10, KS = 1.15, TIP = .2395 * KS, at = (x, y, z, o = V()) => o.set(x, y, z).multiplyScalar(S).add(O);
export const WT = { in: .36, sever: 6.66, air: 7.78, pin: 7.90, dark: 8.62, end: 11.22, floor: 99 }, PIN = V(2.55, 1.66, -1.317);
// rel: it leaves the hand, hit: it arrives. hand: 1 right, -1 left. how: the throw. p: where its tip ends up in the wheel, d: the way it points by then
export const WHEEL = [0, O.y, 0, 0, O.y, 4 * S, 0, O.y, 4 * S]; // the scene is the same for everybody, nobody has to send it
export const THROWS = [
  { rel: 2.50, hit: 2.76, hand: 1, how: 'over', at: 'foot', p: [-.312, -.800, -.018], d: [.05, -.16, -1] },
  { rel: 2.96, hit: 3.18, hand: -1, how: 'side', at: 'foot', p: [.312, -.800, -.018], d: [-.10, -.10, -1] },
  { rel: 3.66, hit: 3.90, hand: 1, how: 'side', at: 'hand', p: [.560, .812, -.018], d: [.14, .06, -1] },
  { rel: 4.12, hit: 4.36, hand: -1, how: 'back', at: 'hand', p: [-.560, .812, -.018], d: [-.10, .12, -1] },
  { rel: 5.36, hit: 5.60, hand: 1, how: 'over', at: 'neck', p: [-.046, .470, .004], d: [.34, -.05, -1] },
  { rel: 5.64, hit: 5.88, hand: -1, how: 'side', at: 'neck', p: [.044, .474, .004], d: [-.36, -.02, -1] },
  { rel: 5.92, hit: 6.14, hand: 1, how: 'back', at: 'neck', p: [-.022, .458, .004], d: [.16, .24, -1] },
  { rel: 6.14, hit: 6.36, hand: -1, how: 'over', at: 'neck', p: [.024, .458, .004], d: [-.17, .22, -1] },
  { rel: 6.46, hit: 6.66, hand: 1, how: 'over', at: 'neck', p: [0, .478, .004], d: [0, -.26, -1] },
  { rel: 7.50, hit: 7.78, hand: 1, how: 'side', at: 'head', p: [0, 0, 0], d: [0, 0, -1] }]; for (const k of THROWS) { k.p = V(...k.p); k.d = V(...k.d).normalize(); }
// how fast the wheel goes round, added up once; it stands upright in the moment the head comes off
const SPEED = [[0, 1.7], [2.3, 2.1], [4.6, 2.4], [5.3, 4.4], [6.4, 5.4], [6.66, 5.2], [7.1, 2.3], [8.0, .95], [9.6, .42], [12, .16]], STEP = .01, SUM = [0]; const speed = t => { let i = 0; while (i < SPEED.length - 2 && t > SPEED[i + 1][0]) i++; const [a, x] = SPEED[i], [b, y] = SPEED[i + 1]; return mix(x, y, sm((t - a) / (b - a))); }; for (let t = 0; t < 13; t += STEP) SUM.push(SUM.at(-1) + speed(t) * STEP);
const sum = t => { const u = cl(t / STEP, 0, SUM.length - 1.001), i = Math.floor(u); return mix(SUM[i], SUM[i + 1], u - i); }, ZERO = sum(WT.sever);
export const turn = t => sum(t) - ZERO, rate = speed, jolt = (t, k = 9, only) => { let s = 0; for (const h of THROWS) if (t > h.hit && h.at !== 'head' && (!only || h.at === only)) s += Math.exp(-(t - h.hit) * k); return s; };
// where the wheel is: turned, tilted back, and shaken by every hit
export const wheelAt = (t, o = new T.Matrix4()) => { let w = 0; for (const h of THROWS) if (t > h.hit && h.at !== 'head') w += Math.exp(-(t - h.hit) * 11) * Math.sin((t - h.hit) * 74); o.compose(at(0, HUB, 0, v1), q1.setFromEuler(e1.set(-TILT - .020 * w, .008 * w + .010 * Math.sin(turn(t) + 1), 0, 'XYZ')), v2.setScalar(S)); return o.multiply(m1.makeRotationZ(turn(t) + .012 * w)); };
// the head after it is off: up, over, down again, until the last kunai takes it along to the wall
const NECK = V(0, .452, .165), G = 4.3, H0 = V(), H1 = V(); { const M = wheelAt(WT.sever); H0.copy(NECK).applyMatrix4(M).sub(O).divideScalar(S); H1.set(1.62, 1.98, .42); }
const q = (x, y, z, o = 'XYZ') => new T.Quaternion().setFromEuler(new T.Euler(x, y, z, o)), QPIN = q(-.10, PI - .16, .30, 'YXZ'), FORE = V(.018, .222, -.120), LAST = V(.24, .10, -1).normalize();
export const pinned = V().copy(PIN).add(V(0, 0, .137)).sub(V(0, .155, 0).applyQuaternion(QPIN));
const h1 = new T.Quaternion(), h2 = V(), h3 = new T.Euler(); // its own: whoever asks may pass in the others
export function headAt(t, p, r) { // the neck joint, in bodies from the foot of the axle
  const D = WT.air - WT.sever, x = t - WT.sever, u = cl(x / D, 0, 1), vy = (H1.y - H0.y) / D + G * D / 2; if (t < WT.air) { p.set(mix(H0.x, H1.x, u ** .92), H0.y + vy * x - G * x * x / 2, mix(H0.z, H1.z, u)); r.copy(QPIN).premultiply(h1.setFromAxisAngle(h2.set(.25, .30, -1).normalize(), (1 - u) * 4.6)); const k = sm(x / .16); if (k < 1) r.slerp(q(.0, PI, 0), 1 - k); return; }
  const w = cl((t - WT.air) / (WT.pin - WT.air), 0, 1), z = Math.max(0, t - WT.pin), s = Math.exp(-z * 8) * Math.sin(z * 58); p.copy(H1).lerp(pinned, w); r.copy(QPIN).multiply(h1.setFromEuler(h3.set(.05 * s, 0, .11 * s - .16 * sm((z - .1) / .5) * (1 - .25 * Math.exp(-z * 3) * Math.cos(z * 9)), 'XYZ')));
}
// what the head does, looking up / to their left / tilted, as long as it is on
const LOOK = [[0, .05, .1, 0], [.5, -.05, -.45, .05], [.95, .02, .50, -.05], [1.35, -.10, -.10, .10], [1.8, .06, .10, -.05], [2.4, .02, -.15, 0], [2.74, -.38, .05, 0], [2.86, .52, .25, .15], [3.10, .20, -.30, -.10], [3.20, .56, -.35, -.18], [3.55, -.30, .20, .10], [3.86, -.05, .60, 0], [3.96, .60, .25, .25], [4.30, .40, -.30, -.2], [4.42, .66, -.20, -.28], [4.72, .50, .05, .1], [5.0, -.62, .1, .15], [5.25, -.42, -.10, -.1], [5.45, .10, .05, 0], [5.58, .18, 0, 0], [5.66, .40, .28, .16], [5.87, .24, -.05, 0], [5.94, .44, -.32, -.20], [6.13, .22, .10, 0], [6.20, .30, .30, .22], [6.36, .10, -.12, .05], [6.44, -.12, -.26, -.24], [6.66, -.18, .06, .12]];
const look = t => { let i = 0; while (i < LOOK.length - 2 && t > LOOK[i + 1][0]) i++; const a = LOOK[i], b = LOOK[i + 1], u = sm((t - a[0]) / (b[0] - a[0])); return [1, 2, 3].map(j => mix(a[j], b[j], u)); };
export class Strapped extends Crush {
  get center() { return this.home; } // for everybody else they stay where they died: there is nothing left of them there
  wheel(t) {
    const M = this.M; if (!this.gone0) { this.gone0 = V().setFromMatrixPosition(this.m0.DPelvis); this.home.copy(this.gone0); this.main.c.copy(this.gone0); this.a = V().copy(O); this.k = at(-.15, 0, 4); this.f = V(0, 0, 1); this.wheelM = new T.Matrix4(); this.loc = Object.fromEntries(ALL.map(k => [k, new T.Matrix4()])); } if (t < WT.in) { for (const k of ALL) M[k].copy(this.m0[k]); return; } this.fit(t); wheelAt(t, this.wheelM); for (const k of ALL) M[k].multiplyMatrices(this.wheelM, this.loc[k]);
    if (t >= WT.sever) { headAt(t, v1, q1); const r = q1.clone(); M.DHead.compose(at(v1.x, v1.y, v1.z, v2).clone(), r, V(S, S, S)); } this.C.setFromMatrixPosition(M.DPelvis);
  }
  bone(k, a, b) { const y = V().copy(a).sub(b).normalize(), x = V(-1, 0, 0); x.addScaledVector(y, -x.dot(y)).normalize(); this.loc[k].makeBasis(x, y, V().crossVectors(x, y)).setPosition(a); }
  joint(A, B, a, b, pole) { const d = V().copy(B).sub(A), L = Math.min(d.length(), (a + b) * .9995); d.normalize(); const c = cl((a * a + L * L - b * b) / (2 * a * L), -1, 1), p = V().copy(pole); p.addScaledVector(d, -p.dot(d)).normalize(); return V().copy(A).addScaledVector(d, a * c).addScaledVector(p, a * Math.sqrt(1 - c * c)); }
  // wrists, ankles and waist are held; everything between them fights it, until it does not any more
  fit(t) {
    const L = this.loc, dead = sm((t - 6.38) / .5), live = 1 - dead, n = (a, b) => Math.sin(t * a + b), fear = live * (.55 + .45 * sm((t - 4.7) / .4)), hit = jolt(t, 7), foot = jolt(t, 6, 'foot'), hand = jolt(t, 6, 'hand'), neck = jolt(t, 9, 'neck'), late = t > 6.66 ? Math.exp(-(t - 6.66) * 1.6) * (Math.sin(t * 38) + .6 * Math.sin(t * 61)) : 0, pant = live * Math.sin(t * 7.4) * .012;
    const arch = .040 * foot + .055 * hand + .030 * neck * live, tw = fear * (.10 * n(5.3, 0) + .06 * n(9.1, 1)) + .10 * hit * n(31, 0) + .05 * late, sag = -.022 * dead, px = fear * .016 * n(6.1, 2) + .010 * hit * n(43, 1);
    L.DPelvis.compose(V(px, -.029 + sag * .6 + .010 * fear * n(4.7, 1), .165 + arch * .7 + .008 * late), q(.10 * arch * 8 - .06 * dead, PI + tw * .4, px * 1.5), one); L.DChest.copy(L.DPelvis).multiply(m1.compose(V(0, .112, 0), q(.05 + pant + 1.6 * arch - .10 * dead + .03 * late, tw, .06 * fear * n(3.9, .5) + .05 * dead + .02 * late), one));
    for (const [K, g] of [['L', -1], ['R', 1]]) {
      const X = -g, hurt = jolt(t, 7, 'hand') * 1, sh = V(g * SH.x, SH.y + .020 * fear * n(6.7, g) - .010 * dead, 0).applyMatrix4(L.DChest), w = V(X * .503, .747 + .006 * fear * n(11, g), .086), far = sh.distanceTo(w); if (far > .482) sh.lerp(w, 1 - .482 / far); /* the shoulder gives, the strap does not */ const e = this.joint(sh, w, UA, .206, V(X * (.25 + .4 * n(5.9, g * 2) * fear), -1 + 1.1 * hurt, .75 + .5 * dead)); this.bone('U' + K, sh, e); this.bone('F' + K, e, V().copy(w).add(V(X * .010 * n(23, g) * fear, .012 * late, 0)));
      const h = V(g * HJ.x, HJ.y, 0).applyMatrix4(L.DPelvis), a = V(X * .302, -.737, .090), kn = this.joint(h, a, TH, .289, V(X * (.35 + .5 * dead), 0, 1)); this.bone('T' + K, h, kn); this.bone('S' + K, kn, a);
    }
    const [x, y, z] = look(t); L.DHead.copy(L.DChest).multiply(m1.compose(V(0, .375, 0), q(x + .10 * hit * n(47, 0), -y + fear * .05 * n(13, 1), z + .05 * fear * n(17, 0), 'YXZ'), one));
  }
}
export const lastHit = V().copy(FORE), lastWay = LAST;
