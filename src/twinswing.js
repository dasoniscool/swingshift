// How the double-bladed sword is swung. It is held in the middle, so one end leads and the other follows it round: a slash with the front blade flows straight into one with the back blade.
// After two slashes it comes apart in the middle. The front half is thrown on a chain, the back half stays in the left hand and waits for whoever comes back on that chain.
// Same circle as the other blades (hamswing.js): th how far round, tilt the side it comes from (0 right, PI/2 above, PI left), then pit, roll and where the middle of the grip is. Blade A lies along b, blade B along -b, and both edges lead.
import * as T from 'three'; import { Path, aimAt, sm } from './hamswing.js'; import { near } from './cleave.js'; export { Path, aimAt, sm, near };
const PI = Math.PI, TAU = PI * 2;
export const HALF = .962, ROOT = .262, HAND = .115, SLOT = .012; // metres from the middle to a point, to where a blade starts, to each hand, to the socket of the chain
export const GUARD = [.90, 1.00, 0, .50, .030, -.270, -.500, 0], REST = [-.28, .05, .07, .50, 0], RELEASE = [0, 0, 0, 0, .29, .31], BACK = .34, HOLD = 1.4; // REST: twist, lean, how low, lunge, spin of the body in the guard
export const PULL = .42, SLICE = .50, REEL = .24, HOME = .72, SNAP = .24; // after the thrown half has bitten: seconds until they are here, until the cut, how long the blade takes home after a miss, when it is back in the hand after a cut and after a miss
const D = (th, tilt, x, y, z) => [th - PI, tilt, 0, 0, x, y, z, 0]; // the half in the left hand, by where its own point looks
const READY = D(.72, 2.14, -.235, -.285, -.45);
// me: the middle of the grip, or of the half in the right hand. off: the half in the left hand from `split` on. body: twist, lean, drop, lunge, spin. cut: the way the edge goes on the screen. arc: which blade draws a trail, from when to when
export const MOVES = [
  { name: 'fell', hits: [[.205, 1]], end: .46, cut: .82, arc: { A: [.13, .40] },
    me: [[.075, [1.35, .94, 0, .10, .13, -.17, -.43, -.035]], [.135, [1.58, .88, 0, 0, .16, -.12, -.40, -.055]], [.205, [.30, .82, 0, 0, .05, -.18, -.56, .03]], [.26, [-.85, .82, .04, 0, -.05, -.22, -.55, .075]], [.35, [-1.32, .84, .05, 0, -.10, -.225, -.49, .06]], [.46, [-1.38, 1.10, 0, 0, -.08, -.22, -.47, .02]]],
    body: [[.075, [-.62, .06, .06, .7, 0]], [.135, [-.85, .10, .07, .8, 0]], [.205, [.05, -.30, .13, 1.1, 0]], [.27, [.70, -.42, .17, 1.2, 0]], [.46, [.55, -.20, .12, 1.0, 0]]] },
  { name: 'cross', hits: [[.215, 1]], end: .48, cut: 2.80, arc: { B: [.14, .42] },
    me: [[.09, [-1.36, 2.35, 0, 0, -.06, -.185, -.45, .03]], [.145, [-1.52, 2.78, 0, 0, -.13, -.15, -.41, .06]], [.215, [-2.88, 2.80, 0, 0, -.02, -.17, -.56, -.02]], [.27, [-3.98, 2.80, 0, 0, .07, -.20, -.54, -.075]], [.36, [-4.42, 2.76, 0, 0, .12, -.21, -.47, -.06]], [.48, [-4.46, 2.60, 0, 0, .10, -.19, -.45, -.03]]],
    body: [[.09, [.75, .02, .08, .8, 0]], [.145, [.95, .06, .08, .8, 0]], [.215, [.10, -.28, .13, 1.05, 0]], [.27, [-.60, -.36, .15, 1.15, 0]], [.48, [-.55, -.10, .10, .9, 0]]] },
  { name: 'rise', hits: [[.215, 1]], end: .48, cut: -.80, arc: { A: [.14, .42] },
    me: [[.085, [1.30, -.42, 0, .10, .12, -.25, -.47, -.03]], [.145, [1.56, -.70, 0, 0, .155, -.225, -.42, -.05]], [.215, [.34, -.80, 0, 0, .05, -.23, -.56, .02]], [.27, [-.82, -.84, 0, 0, -.03, -.16, -.55, .065]], [.37, [-1.48, -.82, 0, 0, -.075, -.13, -.47, .06]], [.48, [-1.58, -.74, 0, 0, -.06, -.15, -.46, .03]]],
    body: [[.085, [-.70, -.18, .20, .8, 0]], [.145, [-.92, -.24, .24, .9, 0]], [.215, [-.05, -.12, .16, 1.1, 0]], [.27, [.60, .12, .02, 1.0, 0]], [.48, [.55, .10, .03, .8, 0]]] },
  { name: 'whirl', hits: [[.19, .5], [.335, .5]], end: .60, cut: .10, arc: { A: [.24, .52], B: [.10, .34] },
    me: [[.08, [-2.05, -.28, 0, 0, -.02, -.20, -.42, .05]], [.19, [-3.02, .05, -.04, 0, -.02, -.195, -.54, -.05]], [.265, [-4.62, .12, 0, 0, .06, -.23, -.40, 0]], [.335, [-6.05, .14, -.05, 0, .04, -.195, -.56, .02]], [.40, [-7.20, .14, 0, 0, -.08, -.21, -.51, .08]], [.50, [-7.78, .14, 0, 0, -.12, -.225, -.46, .06]], [.60, [-7.86, .20, 0, 0, -.09, -.23, -.46, .02]]],
    body: [[.08, [.30, -.04, .10, .6, .5]], [.19, [.10, -.10, .13, .5, 2.4]], [.265, [-.10, -.10, .13, .5, 4.0]], [.335, [.05, -.14, .13, .8, 5.5]], [.42, [.55, -.18, .12, 1.0, TAU]], [.60, [.55, -.06, .08, .9, TAU]]] },
  { name: 'over', hits: [], end: .50, cut: PI / 2, arc: { A: [.21, .30] }, split: .10, away: RELEASE[4],
    me: [[.10, [-4.42, 2.20, 0, 0, .07, -.07, -.42, .035]], [.175, [-4.12, 1.76, 0, 0, .18, .055, -.29, -.05]], [.22, [-4.20, 1.62, 0, 0, .19, .065, -.29, -.06]], [.29, [-6.10, 1.52, 0, 0, .11, -.03, -.64, .05]], [.35, [-6.40, 1.52, 0, 0, .075, -.145, -.68, .06]], [.50, [-6.28, 1.52, 0, 0, .080, -.120, -.66, .02]]],
    off: [[.20, D(1.10, 2.30, -.21, -.22, -.42)], [.32, D(.95, 2.30, -.25, -.31, -.40)], [.48, READY]],
    body: [[.10, [-.50, .16, .02, .5, 0]], [.175, [-.98, .32, -.02, .5, 0]], [.22, [-1.05, .34, -.02, .7, 0]], [.29, [.55, -.40, .10, 1.35, 0]], [.36, [.75, -.52, .16, 1.4, 0]], [.50, [.60, -.36, .14, 1.3, 0]]] },
  { name: 'side', hits: [], end: .52, cut: 0, arc: { A: [.22, .32], B: [.06, .18] }, split: .15, away: RELEASE[5],
    me: [[.10, [-9.10, .12, 0, 0, .08, -.165, -.43, .02]], [.185, [-10.68, -.05, 0, 0, .225, -.145, -.31, -.07]], [.235, [-10.62, -.10, 0, 0, .235, -.140, -.30, -.08]], [.31, [.16 - TAU * 2, .12, 0, 0, .125, -.155, -.63, .06]], [.37, [-.12 - TAU * 2, .20, 0, 0, .030, -.175, -.66, .08]], [.52, [-TAU * 2, .5, 0, 0, .070, -.135, -.65, .02]]],
    off: [[.24, D(1.20, 2.50, -.20, -.20, -.40)], [.34, D(.95, 2.40, -.26, -.30, -.40)], [.50, READY]],
    body: [[.10, [-.20, -.04, .08, .6, 0]], [.185, [-1.10, -.06, .14, .7, 0]], [.235, [-1.20, -.06, .15, .9, 0]], [.31, [.60, -.30, .16, 1.35, 0]], [.38, [.98, -.34, .18, 1.4, 0]], [.52, [.70, -.26, .14, 1.3, 0]]] },
  { name: 'pull', hits: [], end: 1.14, cut: 2.75, arc: { B: [.44, .66], A: [.86, 1.05] }, split: 0, join: .83, home: HOME, // two heaves on the chain, the cut, the blade comes back out of them
    me: [[.04, [0, 1.5, 0, 0, .085, -.110, -.68, .01]], [.145, [.25, 1.5, 0, 0, .245, -.045, -.24, -.085]], [.205, [.02, 1.5, 0, 0, .115, -.085, -.62, -.01]], [.345, [.35, 1.4, 0, 0, .315, -.075, -.13, -.13]], [.45, [.30, 1.4, 0, 0, .320, -.110, -.15, -.12]], [.52, [.20, 1.4, 0, 0, .315, -.170, -.22, .07]], [.62, [0, 1.6, 0, 0, .215, -.120, -.46, .10]], [HOME, [0, 2.2, 0, 0, .160, -.130, -.50, .05]], [.765, [.45, 2.5, 0, 0, .185, -.100, -.38, .01]], [.83, [1.54, 2.75, 0, 0, .060, -.185, -.44, -.02]], [.96, [-1.75, 2.10, 0, 0, .040, -.190, -.52, .02]], [1.14, [.90 - TAU, 1.0, 0, .5, .030, -.265, -.50, 0]]],
    off: [[.12, D(1.35, 2.55, -.25, -.16, -.36)], [.30, D(1.85, 2.72, -.265, -.075, -.29)], [.44, D(2.00, 2.75, -.255, -.060, -.28)], [SLICE, D(.18, 2.75, -.03, -.165, -.58)], [.55, D(-1.05, 2.75, .10, -.205, -.55)], [.64, D(-1.62, 2.75, .155, -.215, -.47)], [.72, D(-1.66, 2.75, .140, -.205, -.45)]],
    body: [[.04, [.75, -.50, .15, 1.4, 0]], [.145, [-.55, .26, .12, 1.3, 0]], [.205, [.45, -.30, .14, 1.35, 0]], [.345, [-1.05, .42, .16, 1.4, 0]], [.45, [-1.10, .40, .16, 1.4, 0]], [.50, [-.10, -.22, .14, 1.3, 0]], [.56, [.62, -.40, .18, 1.2, 0]], [.72, [.70, -.26, .15, 1.0, 0]], [.96, [.05, .02, .06, .6, 0]], [1.14, REST]] },
  { name: 'back', hits: [], end: .82, cut: PI / 2, arc: { A: [.34, .66], B: [.34, .66] }, split: 0, join: .37, home: SNAP, // it comes home so fast that it carries the arm behind the shoulder, and that goes into the twirl
    me: [[.05, [0, 1.5, 0, 0, .10, -.085, -.60, 0]], [.15, [.25, 1.5, 0, 0, .225, .040, -.25, -.075]], [SNAP, [.35, 1.35, 0, 0, .165, .020, -.45, .03]], [.30, [1.45, 1.30, 0, 0, .205, .015, -.29, -.06]], [.37, [1.80, 1.28, 0, 0, .130, -.080, -.34, -.05]], [.47, [-.60, 1.15, 0, 0, .060, -.170, -.52, .02]], [.56, [-3.10, 1.05, 0, 0, .040, -.190, -.50, .03]], [.66, [-5.00, 1.00, 0, .2, .035, -.215, -.49, 0]], [.82, [.90 - TAU, 1.0, 0, .5, .030, -.268, -.50, 0]]],
    off: [[.12, D(.90, 2.30, -.25, -.27, -.42)], [SNAP, D(1.4, 2.4, -.20, -.22, -.40)]],
    body: [[.05, [.60, -.30, .13, 1.3, 0]], [.15, [-.65, .22, .08, 1.1, 0]], [SNAP, [-.30, .02, .08, 1.0, 0]], [.30, [-.85, .22, .06, .9, 0]], [.47, [.15, -.06, .07, .7, 0]], [.82, REST]] },
];
// the same heaves with other cuts at the end of them, for the slow ending: from below, and straight down
{ const P = MOVES[6], end = (name, cut, off) => ({ ...P, name, cut, off: [...P.off.slice(0, 1), ...off] }); MOVES.push(end('gut', -2.5, [[.30, D(1.80, -2.35, -.265, -.33, -.34)], [.44, D(1.95, -2.35, -.255, -.36, -.32)], [SLICE, D(.16, -2.35, -.03, -.20, -.58)], [.55, D(-1.05, -2.35, .09, -.06, -.55)], [.64, D(-1.60, -2.35, .13, .0, -.47)], [.72, D(-1.66, -2.35, .13, -.02, -.45)]]), end('split', PI / 2, [[.30, D(1.90, 1.75, -.18, .04, -.27)], [.44, D(2.10, 1.75, -.16, .07, -.25)], [SLICE, D(.20, 1.75, -.05, -.15, -.58)], [.55, D(-.90, 1.75, -.02, -.31, -.55)], [.64, D(-1.30, 1.75, 0, -.36, -.48)], [.72, D(-1.34, 1.75, 0, -.35, -.46)]])); }
export const PULLED = 6, BACKED = 7, THROWS = [4, 5], ORDER = [0, 1, 4, 2, 3, 5]; // the order they come in: two slashes and a throw, then two others and the other throw
const G2 = to => near(GUARD, to), turns = b => [...b.slice(0, 4), 0];
// One move, from wherever the hands are now. from: [right, left] as the last one left them. at(t): [right or both, left, body]
export class Play {
  constructor(i, from, body) {
    const S = MOVES[i], throws = S.away !== undefined, n = S.me.length - 1; this.i = i; this.S = S; this.me = new Path([[0, near(from?.[0] || GUARD, S.me[0][1])], ...S.me, ...(throws ? [] : [[S.end + BACK, G2(S.me[n][1])]])]);
    if (S.off) { const a = S.split ? this.me.at(S.split) : from?.[1] || READY; this.off = new Path([[S.split, near(a, S.off[0][1])], ...S.off, ...(S.join ? [[S.join, near(this.me.at(S.join), S.off.at(-1)[1])]] : [])]); }
    const e = S.body.at(-1)[1][4]; this.body = new Path([[0, turns(body || REST)], ...S.body, ...(throws ? [] : [[S.end + BACK, [...REST.slice(0, 4), e]]])]);
  }
  apart(t) { const S = this.S; return !!S.off && t >= S.split && !(S.join && t >= S.join); }
  gone(t) { const S = this.S; return S.away !== undefined ? t >= S.away : S.home !== undefined && t < S.home; } // the front half is on its way
  at(t) { const a = this.me.at(t); return [a, this.apart(t) ? this.off.at(t) : a, this.body.at(t)]; }
  trail(k, t) { const w = this.S.arc?.[k]; if (!w || k === 'A' && this.gone(t)) return 0; return Math.min(sm((t - w[0]) / .05), sm((w[1] - t) / .12)); }
}
