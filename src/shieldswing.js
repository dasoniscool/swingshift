// How the shield on the left arm moves. One list of places for your own eyes and one for a body seen from outside, so both always show the same thing at the same moment.
import * as T from 'three'; import { Path, sm } from './hamswing.js'; export { Path, sm };
// where the handle and the arm strap sit behind the face, in the shield's own frame (x towards the hand, y up, -z the face)
export const HX = .098, GZ = .060, SX = -.098, SZ = .072, R = .365;
export const BASH = [.105, .062], WINDUP = .17, FULL = .34, LET = .072, REACH = .17, UP = 2.2, SETTLE = .46; // seconds: until a bash lands (from rest, from a drawn back arm), how long a press may last and still be a bash, until the arm is all the way back, from letting go until it flies, from raising the arm until it is caught, how long the guard stays up, how long a bash lasts
// first person: x y z of the middle of the disc, then turn (+ the face looks left), tip (+ the face looks up), roll, and how open the hand is
export const HOLD = [-.31, -.345, -.47, .60, .16, .30, 0], AWAY = [-.38, -.98, -.34, .70, .20, .45, 0], BACK = [-.36, -.215, -.31, .82, .06, .46, 0], GUARD = [-.075, -.335, -.50, .05, .20, .32, 0], EMPTY = [-.27, -.33, -.45, .45, .22, .42, .55];
export const EYES = {
  back: [[.09, BACK], [.17, [-.375, -.205, -.295, .90, .06, .50, 0]]],
  wind: [[.09, [-.12, -.27, -.36, -.35, .34, .06, 0]], [.19, [.115, -.245, -.335, -1.08, .52, -.24, 0]], [.30, [.135, -.235, -.325, -1.20, .56, -.30, 0]]],
  bash0: [[.030, BACK], [.105, [-.030, -.115, -.640, -.05, .03, .12, 0]], [.150, [-.010, -.095, -.700, -.10, -.02, .05, 0]], [.235, [-.085, -.150, -.590, .06, .05, .14, 0]], [.46, HOLD]],
  bash1: [[.032, [-.42, -.12, -.33, 1.35, .10, .72, 0]], [.105, [-.050, -.110, -.620, .10, .05, .30, 0]], [.150, [.085, -.125, -.610, -.62, .06, .22, 0]], [.25, [.040, -.190, -.530, -.45, .10, .24, 0]], [.46, HOLD]],
  throw: [[.040, [.040, -.180, -.480, -.72, .86, -.22, 0]], [.072, [-.115, -.115, -.640, .10, 1.10, -.04, .3]], [.125, [-.345, -.090, -.590, 1.00, .78, .28, 1]], [.22, [-.430, -.170, -.470, 1.40, .42, .42, 1]], [.42, EMPTY]],
  reach: [[.10, [-.150, -.140, -.555, .12, .30, .34, .9]], [.17, [-.095, -.105, -.615, .02, .24, .26, .8]]],
  catch: [[.045, [-.120, -.145, -.470, .12, .38, .36, .1]], [.115, [-.230, -.215, -.350, .42, .34, .56, 0]], [.27, [-.205, -.235, -.480, .28, .12, .30, 0]], [.50, HOLD]],
  guard: [[.075, [-.120, -.255, -.420, .02, .34, .48, 0]], [.150, [-.060, -.345, -.515, .04, .17, .29, 0]], [.24, GUARD]],
  down: [[.22, HOLD]],
};
// from outside: the fist in the frame of the chest (right, up, back), where the face looks, then the body: twist, lean, how low, lunge
export const REST = [-.10, -.205, -.300, -.42, .10, -1, 0, 0, 0, 0], HANG = [-.30, -.44, -.10, -1, .05, -.35, 0, 0, 0, 0], BAREARM = [-.24, -.16, -.34, -.6, .3, -1, 0, 0, 0, 0];
export const THEY = {
  back: [[.10, [-.27, -.02, -.12, -.75, .05, -1, .42, .06, .05, .25]], [.17, [-.28, -.01, -.10, -.80, .05, -1, .50, .07, .06, .3]]],
  wind: [[.10, [.02, -.10, -.27, .25, .45, -1, -.35, .02, .06, .3]], [.20, [.17, -.08, -.22, .95, .55, -.75, -.85, .03, .10, .55]], [.30, [.18, -.07, -.21, 1.0, .55, -.70, -.95, .03, .11, .6]]],
  bash0: [[.030, [-.27, -.02, -.12, -.75, .05, -1, .42, .06, .05, .3]], [.105, [.03, .02, -.62, .05, .0, -1, -.62, -.24, .10, 1.0]], [.150, [.04, .03, -.64, .05, .0, -1, -.70, -.28, .12, 1.1]], [.27, [-.02, -.06, -.50, -.1, .05, -1, -.40, -.14, .09, .8]], [.46, REST]],
  bash1: [[.032, [-.46, .06, -.06, -1, .1, -.35, .75, .04, .06, .3]], [.105, [-.02, .03, -.60, -.10, .05, -1, -.30, -.18, .10, 1.0]], [.155, [.16, .02, -.52, .65, .05, -.9, -.95, -.22, .12, 1.1]], [.28, [.10, -.05, -.45, .4, .05, -1, -.60, -.10, .09, .8]], [.46, REST]],
  throw: [[.040, [.08, .0, -.42, .5, .8, -.7, -.50, -.10, .10, .9]], [.072, [-.12, .05, -.62, -.1, 1, -.35, .15, -.20, .10, 1.1]], [.125, [-.50, .08, -.40, -.8, .8, -.2, .72, -.18, .09, 1.0]], [.24, [-.60, .04, -.16, -1, .5, 0, .85, -.10, .07, .8]], [.46, BAREARM]],
  reach: [[.10, [-.16, .06, -.46, -.1, .25, -1, .05, .05, .02, .3]], [.17, [-.09, .11, -.58, 0, .2, -1, -.08, .02, .03, .4]]],
  catch: [[.05, [-.12, .06, -.42, -.1, .35, -1, .22, .14, .08, .4]], [.13, [-.24, .0, -.24, -.5, .25, -1, .55, .16, .10, .5]], [.28, [-.16, -.10, -.34, -.3, .1, -1, .15, .04, .04, .3]], [.50, REST]],
  guard: [[.08, [-.02, .02, -.33, 0, .15, -1, .10, .02, .14, .5]], [.16, [.02, .0, -.40, .05, .05, -1, -.06, -.10, .20, .75]], [.24, [.015, -.01, -.385, .04, .08, -1, -.05, -.08, .19, .7]]],
  down: [[.24, REST]],
};
export const LAST = { back: .17, wind: 9, bash0: .46, bash1: .46, throw: .46, reach: .30, catch: .50, guard: 9, down: .24 };
// a move that starts from wherever the arm is. quick: the arm was drawn back already, so a bash skips that part
export const play = (set, name, from, quick) => { let K = set[name]; if (quick && name.startsWith('bash')) { const s = BASH[0] - BASH[1]; K = K.slice(1).map(([t, a]) => [t - s, a]); } return new Path([[0, from], ...K]); };
const e1 = new T.Euler(0, 0, 0, 'YXZ'); export const turned = (a, q) => q.setFromEuler(e1.set(a[4], a[3], a[5], 'YXZ'));
