// How the two swords on one chain are swung. One in each hand, the whole time: while one cuts the other winds up for the next, and the chain between the pommels swings along.
// The sword in the right hand is the one that is thrown, on the chain. The left one stays and waits for whoever comes back on it.
// Same circle as the other blades (hamswing.js): th how far back the point is (below zero: past the target), tilt the side it comes from (0 right, PI/2 above, PI left), then pit, roll and where the pommel is. The blade lies along b, the edge leads.
import * as T from 'three'; import { Path, aimAt, sm } from './hamswing.js'; import { near } from './cleave.js'; export { Path, aimAt, sm, near };
const PI = Math.PI, TAU = PI * 2, S = (th, tilt, x, y, z, lean = 0) => [th, tilt, 0, 0, x, y, z, lean];
export const HALF = .962, ROOT = .262, HAND = .118; // metres from the pommel to the point, to where the blade starts, to the middle of the hand
export const GR = S(.86, 1.02, .245, -.285, -.46), GL = S(.98, 2.22, -.245, -.300, -.43), GUARD = [GR, GL], REST = [-.16, .06, .08, .55, 0], RELEASE = [0, 0, 0, 0, .29, .31], BACK = .34, HOLD = 1.4; // REST: twist, lean, how low, lunge, spin of the body in the guard
export const PULL = .42, SLICE = .50, REEL = .24, HOME = .72, SNAP = .24, RING = .91; // after the thrown sword has bitten: seconds until they are here, until the cut, how long the sword takes home after a miss, when it is back in the hand after a cut and after a miss; when the two are struck together
// me: the right sword. off: the left one. body: twist, lean, drop, lunge, spin. hits: when, how much of the damage, which way the edge goes on the screen if not `cut`. arc: which blade draws a trail (A right, B left), from when to when
const OVER = [[.88, S(.95, .92, -.150, -.285, -.445)], [RING + .03, S(1.02, 1.02, -.165, -.275, -.435)], [1.01, S(.80, 2.35, -.285, -.255, -.44)], [1.14, GL]]; // the left one goes over for the two to be struck together
export const MOVES = [
  { name: 'fell', hits: [[.205, 1]], end: .46, cut: .82, arc: { A: [.13, .40] }, // the right one from the shoulder down, the left one goes back for its turn
    me: [[.075, S(1.50, .98, .230, -.150, -.41, -.030)], [.135, S(1.88, .90, .275, -.055, -.34, -.055)], [.205, S(.30, .82, .075, -.165, -.56, .03)], [.26, S(-.85, .82, -.060, -.245, -.55, .075)], [.35, S(-1.30, .62, -.120, -.235, -.51, .06)], [.46, S(-1.16, .34, -.070, -.225, -.52, .02)]],
    off: [[.09, S(1.10, 2.34, -.265, -.285, -.41)], [.205, S(1.22, 2.36, -.285, -.270, -.40)], [.33, S(1.10, 2.30, -.265, -.220, -.44)], [.46, S(1.14, 2.28, -.260, -.200, -.44)]],
    body: [[.075, [-.62, .06, .06, .7, 0]], [.135, [-.90, .10, .07, .8, 0]], [.205, [.05, -.30, .13, 1.1, 0]], [.27, [.72, -.42, .17, 1.2, 0]], [.46, [.70, -.20, .12, 1.0, 0]]] },
  { name: 'cross', hits: [[.215, 1]], end: .48, cut: 2.32, arc: { B: [.14, .42] }, // the left one through the same place, the other way
    me: [[.08, S(-1.20, .90, -.060, -.285, -.44, .02)], [.17, S(-.30, .80, .100, -.300, -.43, .055)], [.27, S(.95, .78, .245, -.290, -.39, -.055)], [.36, S(1.12, .86, .270, -.235, -.42, -.06)], [.48, S(1.14, .88, .262, -.205, -.43, -.03)]],
    off: [[.075, S(1.86, 2.44, -.285, -.090, -.36)], [.145, S(1.98, 2.40, -.280, -.050, -.33)], [.215, S(.30, 2.32, -.075, -.165, -.56)], [.27, S(-.85, 2.32, .060, -.245, -.55)], [.36, S(-1.30, PI - .62, .120, -.235, -.51)], [.48, S(-1.16, PI - .34, .070, -.225, -.52)]],
    body: [[.09, [.92, .04, .08, .8, 0]], [.145, [1.00, .06, .08, .8, 0]], [.215, [.05, -.30, .13, 1.1, 0]], [.27, [-.70, -.40, .16, 1.2, 0]], [.48, [-.66, -.14, .11, .95, 0]]] },
  { name: 'rise', hits: [[.215, .5, -.80], [.285, .5, PI + .80]], end: .52, cut: -.80, arc: { A: [.14, .42], B: [.21, .47] }, // both from the ground up, one right after the other, into a cross
    me: [[.085, S(1.30, -.42, .245, -.265, -.45, -.03)], [.145, S(1.58, -.68, .275, -.250, -.40, -.05)], [.215, S(.34, -.80, .085, -.250, -.56, .02)], [.275, S(-.84, -.82, -.035, -.140, -.55, .045)], [.38, S(-1.20, -.78, -.100, -.115, -.47, -.02)], [.52, S(-1.18, -.70, -.105, -.130, -.45, 0)]],
    off: [[.10, S(1.30, PI + .40, -.245, -.265, -.45)], [.205, S(1.60, PI + .66, -.280, -.250, -.39)], [.285, S(.34, PI + .80, -.085, -.250, -.56)], [.345, S(-.84, PI + .82, .035, -.140, -.53)], [.45, S(-1.20, PI + .78, .100, -.115, -.45)], [.52, S(-1.18, PI + .72, .105, -.125, -.44)]],
    body: [[.085, [-.50, -.20, .20, .8, 0]], [.145, [-.70, -.28, .26, .9, 0]], [.215, [-.05, -.12, .18, 1.1, 0]], [.285, [.34, .10, .06, 1.1, 0]], [.36, [.06, .22, 0, 1.0, 0]], [.52, [.04, .14, .03, .8, 0]]] },
  { name: 'whirl', hits: [[.19, .5], [.335, .5]], end: .60, cut: .08, arc: { B: [.14, .35], A: [.27, .52] }, // once round: the left one backhand in front, the right one behind it
    me: [[.10, S(1.45, .20, .230, -.200, -.40, -.02)], [.25, S(2.02, .10, .305, -.190, -.32, -.05)], [.335, S(.30, .08, .085, -.190, -.56, .02)], [.395, S(-.90, .08, -.080, -.205, -.52, .08)], [.49, S(-1.34, .16, -.140, -.215, -.49, .055)], [.60, S(-1.18, .34, -.085, -.220, -.51, .02)]],
    off: [[.075, S(1.55, .22, .060, -.190, -.41)], [.125, S(1.82, .14, .085, -.180, -.38)], [.19, S(.32, .05, -.050, -.190, -.55)], [.245, S(-.92, .04, -.175, -.205, -.50)], [.34, S(-1.58, .02, -.275, -.225, -.41)], [.44, S(-1.30, -.45, -.280, -.225, -.43)], [.60, S(-1.10, -.75, -.260, -.215, -.44)]],
    body: [[.08, [.50, -.04, .10, .6, -.25]], [.19, [.10, -.10, .13, .5, 2.4]], [.265, [-.30, -.10, .13, .5, 4.0]], [.335, [-.05, -.14, .13, .8, 5.5]], [.42, [.60, -.18, .12, 1.0, TAU]], [.60, [.62, -.06, .08, .9, TAU]]] },
  { name: 'over', hits: [], end: .50, cut: PI / 2, arc: { A: [.21, .30] }, away: RELEASE[4], // the left one points at them, the right one goes over the shoulder
    me: [[.09, S(1.75, 1.20, .265, -.080, -.36, .030)], [.175, S(2.24, 1.46, .245, .060, -.29, -.05)], [.22, S(2.20, 1.50, .245, .070, -.29, -.06)], [.29, S(.18, 1.52, .120, -.030, -.64, .05)], [.35, S(-.12, 1.52, .080, -.145, -.68, .06)], [.50, S(0, 1.52, .085, -.120, -.66, .02)]],
    off: [[.12, S(-.55, 2.20, -.050, -.250, -.50)], [.21, S(.06, 2.05, -.150, -.205, -.57)], [.31, S(.95, 2.30, -.275, -.300, -.39)], [.48, GL]],
    body: [[.10, [-.70, .16, .02, .5, 0]], [.175, [-1.02, .32, -.02, .5, 0]], [.22, [-1.08, .34, -.02, .7, 0]], [.29, [.55, -.40, .10, 1.35, 0]], [.36, [.75, -.52, .16, 1.4, 0]], [.50, [.60, -.36, .14, 1.3, 0]]] },
  { name: 'side', hits: [], end: .52, cut: 0, arc: { A: [.22, .32] }, away: RELEASE[5], // low and from the side
    me: [[.07, S(-.75, .25, -.040, -.240, -.47, .02)], [.185, S(1.98, .02, .275, -.165, -.31, -.07)], [.235, S(2.04, -.06, .290, -.155, -.30, -.08)], [.31, S(.16, .12, .130, -.155, -.63, .06)], [.37, S(-.12, .20, .035, -.175, -.66, .08)], [.52, S(0, .5, .075, -.135, -.65, .02)]],
    off: [[.12, S(1.00, 2.60, -.260, -.260, -.43)], [.21, S(.10, 2.40, -.185, -.190, -.56)], [.32, S(1.00, 2.45, -.285, -.290, -.38)], [.50, GL]],
    body: [[.10, [-.20, -.04, .08, .6, 0]], [.185, [-1.10, -.06, .14, .7, 0]], [.235, [-1.20, -.06, .15, .9, 0]], [.31, [.60, -.30, .16, 1.35, 0]], [.38, [.98, -.34, .18, 1.4, 0]], [.52, [.70, -.26, .14, 1.3, 0]]] },
  { name: 'pull', hits: [], end: 1.14, cut: 2.75, arc: { B: [.44, .66], A: [.95, 1.06] }, home: HOME, ring: RING, // two heaves on the chain, the left one goes through them, the right one comes home, and the two are struck together
    me: [[.04, S(0, 1.5, .085, -.110, -.68, .01)], [.145, S(.25, 1.5, .245, -.045, -.24, -.085)], [.205, S(.02, 1.5, .115, -.085, -.62, -.01)], [.345, S(.35, 1.4, .315, -.075, -.13, -.13)], [.45, S(.30, 1.4, .320, -.110, -.15, -.12)], [.52, S(.20, 1.4, .315, -.170, -.22, .07)], [.62, S(0, 1.5, .225, -.120, -.46, .10)], [HOME, S(.05, 1.45, .190, -.120, -.52, .04)], [.785, S(1.15, 1.30, .240, -.120, -.37, -.03)], [.88, S(.95, PI - .92, .150, -.270, -.475, 0)], [RING + .03, S(1.02, PI - 1.02, .165, -.260, -.465, .02)], [1.01, S(.72, PI - 2.35, .290, -.240, -.46, -.01)], [1.14, GR]],
    off: [[.12, S(1.35, 2.55, -.25, -.16, -.36)], [.30, S(1.85, 2.72, -.265, -.075, -.29)], [.44, S(2.00, 2.75, -.255, -.060, -.28)], [SLICE, S(.18, 2.75, -.03, -.165, -.58)], [.55, S(-1.05, 2.75, .10, -.205, -.55)], [.64, S(-1.62, 2.75, .155, -.215, -.47)], [.72, S(-1.66, 2.75, .140, -.205, -.45)]],
    body: [[.04, [.75, -.50, .15, 1.4, 0]], [.145, [-.55, .26, .12, 1.3, 0]], [.205, [.45, -.30, .14, 1.35, 0]], [.345, [-1.05, .42, .16, 1.4, 0]], [.45, [-1.10, .40, .16, 1.4, 0]], [.50, [-.10, -.22, .14, 1.3, 0]], [.56, [-.62, -.40, .18, 1.2, 0]], [.72, [-.60, -.22, .15, 1.0, 0]], [.88, [0, -.12, .12, .8, 0]], [1.01, [0, .10, .05, .7, 0]], [1.14, REST]] },
  { name: 'back', hits: [], end: .82, cut: PI / 2, arc: { A: [.36, .70], B: [.42, .74] }, home: SNAP, // it comes home so fast that it carries the arm behind the shoulder, and that goes into a twirl of both
    me: [[.05, S(0, 1.5, .10, -.085, -.60)], [.15, S(.25, 1.5, .225, .040, -.25, -.075)], [SNAP, S(.35, 1.35, .165, .020, -.45, .03)], [.30, S(1.45, 1.30, .220, .015, -.29, -.06)], [.37, S(1.62, 1.28, .235, -.080, -.34, -.05)], [.47, S(-.60, 1.22, .215, -.185, -.50, .02)], [.56, S(-3.00, 1.15, .215, -.220, -.50, .02)], [.68, S(-5.00, 1.08, .235, -.255, -.48, 0)], [.82, [GR[0] - TAU, ...GR.slice(1)]]],
    off: [[.12, S(.85, 2.30, -.265, -.285, -.42)], [SNAP, S(1.10, 2.34, -.270, -.265, -.40)], [.40, S(1.45, 2.25, -.260, -.205, -.38)], [.52, S(-.80, 2.10, -.230, -.215, -.49)], [.62, S(-3.10, 2.05, -.225, -.240, -.49)], [.74, S(-4.95, 2.12, -.240, -.280, -.45)], [.86, [GL[0] - TAU, ...GL.slice(1)]]],
    body: [[.05, [.60, -.30, .13, 1.3, 0]], [.15, [-.65, .22, .08, 1.1, 0]], [SNAP, [-.30, .02, .08, 1.0, 0]], [.30, [-.85, .22, .06, .9, 0]], [.47, [.15, -.06, .07, .7, 0]], [.82, REST]] },
];
{ // every key by the shortest way from the one before it. The same heaves with other cuts at the end of them are for the slow ending: from below, and straight down
  const flow = (k, more) => { const o = k.slice(); for (const [t, a] of more) o.push([t, near(a, o.at(-1)[1])]); return o; }, P = MOVES[6], own = P.off; P.off = flow(own, OVER); const end = (name, cut, off) => ({ ...P, name, cut, off: flow([own[0], ...off], OVER) });
  MOVES.push(end('gut', -2.5, [[.30, S(1.80, -2.35, -.265, -.33, -.34)], [.44, S(1.95, -2.35, -.255, -.36, -.32)], [SLICE, S(.16, -2.35, -.03, -.20, -.58)], [.55, S(-1.05, -2.35, .09, -.06, -.55)], [.64, S(-1.60, -2.35, .13, .0, -.47)], [.72, S(-1.66, -2.35, .13, -.02, -.45)]]), end('split', PI / 2, [[.30, S(1.90, 1.75, -.18, .04, -.27)], [.44, S(2.10, 1.75, -.16, .07, -.25)], [SLICE, S(.20, 1.75, -.05, -.15, -.58)], [.55, S(-.90, 1.75, -.02, -.31, -.55)], [.64, S(-1.30, 1.75, 0, -.36, -.48)], [.72, S(-1.34, 1.75, 0, -.35, -.46)]]));
}
export const PULLED = 6, BACKED = 7, THROWS = [4, 5], ORDER = [0, 1, 4, 2, 3, 5]; // the order they come in: right, left and a throw, then both together, once round and the other throw
const turns = b => [...b.slice(0, 4), 0];
// One move, from wherever the hands are now. from: [right, left] as the last one left them. at(t): [right, left, body]
export class Play {
  constructor(i, from, body) {
    const M = MOVES[i], throws = M.away !== undefined, way = (k, f, g) => new Path([[0, near(f || g, k[0][1])], ...k, ...(throws ? [] : [[Math.max(M.end, k.at(-1)[0]) + BACK, near(g, k.at(-1)[1])]])]), e = M.body.at(-1)[1][4]; this.i = i; this.S = M; this.me = way(M.me, from?.[0], GR); this.off = way(M.off, from?.[1], GL);
    this.body = new Path([[0, turns(body || REST)], ...M.body, ...(throws ? [] : [[M.end + BACK, [...REST.slice(0, 4), e]]])]);
  }
  gone(t) { const M = this.S; return M.away !== undefined ? t >= M.away : M.home !== undefined && t < M.home; } // the right one is on its way
  at(t) { return [this.me.at(t), this.off.at(t), this.body.at(t)]; }
  trail(k, t) { const w = this.S.arc?.[k]; if (!w || k === 'A' && this.gone(t)) return 0; return Math.min(sm((t - w[0]) / .05), sm((w[1] - t) / .12)); }
}
