// How the Buster Sword is swung. It weighs more than it should, so nothing here starts or stops quickly: the hands heave, the blade follows late, comes through all at once and drags the whole body after it.
// Five blows that flow into one another, always in the same order, and the uppercut that throws the Blade Beam. Between them it is held the way its owner does: low at the right hip, both fists, the point ahead.
// The same circle as the hammer's and the scythe's: th how far back the blade is on it, tilt the side it comes from (0 right, PI/2 above, PI left), pit how far the circle dips, roll: turned in the hands. The cutting edge always leads.
import * as T from 'three'; import { Path, aimAt, sm } from './hamswing.js'; import { REAPS } from './scyswing.js'; export { Path, aimAt, sm };
const PI = Math.PI, TAU = PI * 2, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
export const UPPER = .185, ROOT = .325, POINT = [1.745, -.1525], CORNER = [1.438, .1525]; // metres up the handle from the lower hand to the upper one and to where the blade starts; the point (up, out towards the edge) and the corner where the edge turns off to it
const TOP = PI / 2;
// me: [th, tilt, pit, roll, x, y, z, lean of the camera]. they: [th, tilt, pit, roll, x, y, z, twist, lean, drop, lunge, spin]
export const GUARD = { me: [.82, 1.02, 0, .82, .150, -.295, -.510, 0], they: [.40, 1.62, 0, -.30, .10, -.30, -.24, -.42, .06, .09, .55, 0] };
const quick = (L, k) => L.map(([t, a, h]) => h ? [t * k, a, h] : [t * k, a]);
export const CUTS = [
  { // 0 — off the right shoulder, down to the left foot
    name: 'fell', hit: .40, end: .98, cut: .80,
    me: [[.12, [1.15, .98, 0, .30, .11, -.22, -.48, -.02]], [.24, [1.72, .96, 0, .15, .13, -.15, -.42, -.055]], [.31, [1.48, .92, 0, .05, .11, -.13, -.43, -.04]], [.40, [.42, .84, 0, 0, .05, -.19, -.52, .03]], [.47, [-.42, .82, .04, 0, -.02, -.23, -.54, .085]], [.58, [-.86, .84, .06, 0, -.07, -.235, -.53, .10]], [.76, [-1.00, .86, .06, -.05, -.09, -.24, -.52, .07]], [.98, [-.78, .84, 0, -.25, -.03, -.30, -.52, .02]]] },
  { // 1 — and straight back again, flat, from left to right
    name: 'sweep', hit: .41, end: 1.00, cut: PI,
    me: [[.13, [1.15, PI - .16, 0, .30, -.07, -.21, -.50, .03]], [.25, [1.50, PI - .10, 0, .15, -.13, -.165, -.46, .065]], [.32, [1.32, PI - .04, 0, .05, -.11, -.165, -.46, .045]], [.41, [.42, PI, -.05, 0, -.02, -.185, -.53, -.03]], [.48, [-.48, PI, -.08, 0, .07, -.19, -.54, -.08]], [.60, [-1.02, PI + .06, -.06, 0, .14, -.195, -.50, -.10]], [.80, [-1.18, PI + .10, 0, -.05, .16, -.205, -.48, -.07]], [1.00, [-.95, PI + .05, 0, -.25, .15, -.28, -.50, -.02]]] },
  { // 2 — out of the grass on the right, up over the left shoulder
    name: 'rise', hit: .40, end: .98, cut: -.80,
    me: [[.13, [1.02, -.50, 0, .25, .14, -.24, -.50, -.02]], [.24, [1.38, -.66, 0, .15, .16, -.205, -.47, -.04]], [.31, [1.18, -.74, 0, .05, .14, -.21, -.48, -.03]], [.40, [.40, -.80, 0, 0, .05, -.23, -.53, .03]], [.47, [-.50, -.84, 0, 0, -.02, -.18, -.53, .07]], [.58, [-1.12, -.84, 0, 0, -.06, -.14, -.49, .08]], [.76, [-1.30, -.80, 0, -.05, -.07, -.14, -.47, .05]], [.98, [-1.0, -.84, 0, -.2, .0, -.26, -.49, .01]]] },
  { // 3 — once all the way round, the body with it, and through
    name: 'wheel', hit: .64, end: 1.22, cut: .14, warn: .3,
    me: quick([[.14, [1.55, .10, 0, .2, .13, -.27, -.42, -.05]], [.25, [1.95, .06, 0, .1, .17, -.26, -.36, -.09]], [.33, [1.2, .04, 0, 0, .11, -.23, -.44, -.06]], [.41, [-.3, .04, -.05, 0, -.02, -.21, -.49, .03]], [.49, [-1.75, .06, 0, 0, -.13, -.25, -.38, .08]], [.56, [-3.1, .1, 0, 0, 0, -.38, -.28, .03]], [.63, [1.75 - TAU, .12, 0, 0, .17, -.28, -.37, -.08]], [.72, [.40 - TAU, .14, -.10, 0, .04, -.21, -.50, .02]], [.79, [-.75 - TAU, .14, -.08, 0, -.06, -.21, -.49, .09]], [.92, [-1.6 - TAU, .14, 0, 0, -.15, -.22, -.43, .12]], [1.10, [-1.82 - TAU, .12, 0, -.05, -.17, -.23, -.41, .08]], [1.37, [-1.3 - TAU, .1, 0, -.2, -.08, -.32, -.46, .02]]], .89) },
  { // 4 — straight down with everything there is; it stays in the floor until it is torn out
    name: 'crush', hit: .46, end: 1.24, cut: TOP - .06, dig: .515, pull: .93,
    me: [[.16, [1.35, 1.44, 0, 0, .10, -.12, -.44, -.01]], [.30, [1.80, 1.50, 0, 0, .06, -.02, -.40, -.015]], [.37, [1.50, 1.50, 0, 0, .06, -.02, -.42, 0]], [.46, [.42, 1.49, 0, 0, .06, -.15, -.50, .01]], [.515, [-.30, 1.49, 0, 0, .07, -.265, -.54, .02], 'h'], [.58, [-.24, 1.49, 0, .02, .07, -.255, -.53, .015]], [.71, [-.29, 1.49, 0, 0, .07, -.27, -.53, .01]], [.93, [-.27, 1.49, 0, 0, .07, -.27, -.52, 0]], [1.03, [-.40, 1.47, 0, .06, .07, -.29, -.48, -.02]], [1.24, [.35, 1.30, 0, -.3, .11, -.33, -.48, 0]]] },
  { // 5 — the Blade Beam: from behind, close over the ground, up until the sword stands over your head
    name: 'beam', hit: .33, end: .98, cut: -TOP + .10, beam: 1,
    me: [[.10, [.95, -.95, 0, .2, .14, -.25, -.50, -.01]], [.19, [1.30, -1.15, 0, .1, .15, -.215, -.46, -.03]], [.25, [1.12, -1.30, 0, 0, .14, -.22, -.47, -.02]], [.33, [.42, -1.42, 0, 0, .09, -.24, -.53, .01]], [.39, [-.52, -1.46, 0, 0, .06, -.19, -.54, .025]], [.49, [-1.18, -1.46, 0, 0, .06, -.12, -.50, .025]], [.74, [-1.34, -1.44, 0, 0, .07, -.11, -.48, .01]], [.98, [-1.0, -1.40, 0, -.2, .10, -.23, -.49, 0]]] },
];
// From outside the body does what the scythe's body does (it was drawn for the same weight): the hands come together on the short handle, and every moment is moved to where these blows need it.
{ const from = [[2, 0], [1, 0], [4, 0], [5, 0], [6, 0], [4, -.66]]; CUTS.forEach((S, i) => { const [k, dt] = from[i], R = REAPS[k], b = V(), e = V(), go = R.they.go; S.they = go.map(([t, a, h]) => { aimAt(a[0], a[1], a[2], 0, b, e); const q = a[0], T1 = R.dig && S.dig ? [[0, 0], [R.hit, S.hit], [R.dig, S.dig], [R.pull, S.pull], [R.end, S.end]] : [[0, 0], [R.hit, S.hit], [R.end, S.end]]; let j = 0; while (j < T1.length - 2 && t > T1[j + 1][0]) j++; const u = T1[j][1] + (t - T1[j][0]) / (T1[j + 1][0] - T1[j][0]) * (T1[j + 1][1] - T1[j][1]), o = [q, a[1] + dt * sm((t + .1) / R.hit), a[2], a[3] * .4, a[4] + b.x * .145, a[5] + b.y * .145, a[6] + b.z * .145, a[8], a[9], a[10], a[11], a[12]]; return h ? [u, o, h] : [u, o]; }); }); }
// the same place on the circle can be written in several ways: take the one the hands reach with the least turning
const TURN = (a, b) => a + Math.round((b - a) / TAU) * TAU;
export function near(f, to) { let best = null, c = 1e9; for (const o of [f, [-f[0], f[1] + PI, f[2], f[3] + PI, ...f.slice(4)], [-f[0], f[1] + PI, f[2], f[3] - PI, ...f.slice(4)]]) { const q = o.slice(); q[0] = TURN(q[0], to[0]); q[1] = TURN(q[1], to[1]); q[3] = TURN(q[3], to[3]); const d = Math.abs(q[0] - to[0]) + .8 * Math.abs(q[1] - to[1]) + .35 * Math.abs(q[3] - to[3]); if (d < c - 1e-6) { c = d; best = q; } } return best; }
// one blow from wherever the sword is now, and back into the guard afterwards
export const BACK = .42;
export function cleave(i, who, from) { const S = CUTS[i], go = S[who], G = GUARD[who], n = go.length - 1, last = near(G, go[n][1]); if (who === 'they') last[11] = Math.round(go[n][1][11] / TAU) * TAU; return new Path([[0, near(from, go[0][1])], ...go, [S.end + BACK, last]]); }
