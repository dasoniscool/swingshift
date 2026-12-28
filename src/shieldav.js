// The shield on a body seen from outside, mixed into Avatar: on the left forearm, whatever the right hand is doing. The arm goes along the same moves as in first person, and the shield lies on the forearm where the arm really is.
import * as T from 'three'; import { BODY } from './targets.js'; import { THEY, LAST, REST, HANG, BAREARM, HX, play } from './shieldswing.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, m1 = new T.Matrix4(), v1 = V(), { SH } = BODY, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), IDLE = new Set(['hold', 'off']);
const OUT = .108; // the armour on the forearm is thicker than an arm: the face lies this far in front of the bone
export const Shielded = {
  shield(n, _t, quick) { if (!THEY[n]) return; this.shPath = play(THEY, n, (this.shA || (this.keep === 'shd' ? REST : HANG)).slice(), quick); this.shN = n; this.shT = 0; },
  shieldOff() { this.shPath = null; this.shN = 'off'; this.shT = 0; },
  shieldTook() { this.shJ = 1; },
  // where the arm is in its move, before the body is posed. null: the shield is not out
  shTick(dt) {
    this.shT = (this.shT ?? 9) + dt * (this.shPace || 1); this.shJ = (this.shJ || 0) * Math.exp(-11 * dt); const n = this.shN || 'off', keep = this.keep === 'shd', T0 = this.shT; if (n === 'back' && T0 > .8 || n === 'wind' && T0 > 12 || n === 'guard' && T0 > 6) this.shield('down'); else if (!IDLE.has(n) && T0 > LAST[n] && n !== 'back' && !(this.shOut && T0 < LAST[n] + 1.2)) { this.shPath = null; this.shN = 'off'; }
    const on = !this.script && (keep || !!this.shPath && this.shN !== 'off'); this.shW = damp(this.shW || 0, on ? 1 : 0, on ? 24 : 9, dt); if (this.shW < .02) { this.shA = null; this.shHand = null; return null; } if (this.script) return null;
    const live = this.shPath && this.shN !== 'off' ? 1 : 0; this.shK = damp(this.shK || 0, live && this.shN !== 'down' ? 1 : 0, live ? 26 : 8, dt); let a; if (live) { a = this.shPath.at(this.shT).slice(); if (n === 'down' && !keep) { const k = cl(this.shT / .24, 0, 1); a = a.map((x, i) => x + (HANG[i] - x) * k); } } else { const G = this.shOut ? BAREARM : REST, r = cl(this.run || 0, 0, 1) * (this.ground ? 1 : .5), s = Math.sin(this.ph || 0); a = G.map((x, i) => x + (HANG[i] - x) * r * .72); a[1] += .012 * Math.sin((this.t || 0) * 1.7) + .05 * s * r; a[2] += .10 * s * r; if (this.shA) a = a.map((x, i) => damp(this.shA[i], x, 12, dt)); }
    this.shA = a; return { twist: a[6] * this.shK, lean: a[7] * this.shK, drop: a[8] * this.shK, lunge: a[9] * this.shK };
  },
  // the arm itself, and the shield on it
  shHold(at, aim, size, W2) {
    const a = this.shA, S = W2.shd; if (!a || !S) return; const w = cl(this.shW, 0, 1), C = this.m.DChest, k = this.shK || 0, j = this.shJ || 0, p = V(a[0], a[1] + SH.y + .03, a[2] + .10 * j).applyMatrix4(C).lerp(at(a[0], a[1], a[2] + .10 * j), k), f = V(a[3], a[4] + .35 * j, a[5]).normalize(), F = f.clone().transformDirection(C).lerp(f.applyQuaternion(aim), k).normalize(), h = this.arm(-1, p, w);
    S.visible = !this.shOut && w > .06; this.grips = [this.grips?.[0] || 0, this.shOut && this.shN !== 'reach' ? 'flat' : this.shOut ? 0 : 'fist']; this.shHand = (this.shHand || V()).copy(h); this.shLay(S.matrix, F, size * Math.min(1, w * 1.25)); const c = this.shHand; if (S.visible) c.set(0, 0, 0).applyMatrix4(S.matrix); S.matrixWorldNeedsUpdate = true;
  },
  // from the forearm as it lies there: x runs from the elbow to the hand, the face looks as nearly along F as that allows
  shLay(M, F, s) { const L = this.m.FL, e = V().setFromMatrixPosition(L), x = V(0, 1, 0).transformDirection(L).negate(), h = V(0, -BODY.FA, 0).applyMatrix4(L), z = F.clone().negate(); z.addScaledVector(x, -z.dot(x)); if (z.lengthSq() < 1e-4) z.copy(v1.set(0, 0, 1).transformDirection(L)); z.normalize(); const y = V().crossVectors(z, x); M.makeBasis(x, y, z).scale(v1.setScalar(s)).setPosition(h.addScaledVector(x, -HX * s).addScaledVector(z, -OUT * s)); return e; },
};
