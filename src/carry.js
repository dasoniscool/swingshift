// Melee: the weapon never leaves your hands. In first person the views settle back into their resting hold after a swing; from outside it rests over the shoulder.
import * as T from 'three'; import { GUARD, aimAt } from './twinswing.js'; import { LAIN } from './mjolswing.js';
const SHY = .24, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, v1 = V(), TAU = Math.PI * 2;
// ── first person: how the end of one move becomes the hold
export const settle = {
  // vectors, for the bat and the axe: remember where they were and let go of it
  from(o, ...L) { o.mxF = L.map(v => v.clone()); o.mx = 1; },
  vecs(o, dt, ...L) { if (!(o.mx > .004)) return; o.mx *= Math.exp(-11 * dt); const k = o.mx * o.mx * (3 - 2 * o.mx); L.forEach((v, i) => { v.lerp(o.mxF[i], k); if (i) v.normalize(); }); },
  // lists of angles and places, for the hammer and the scythe
  list(o, dt, a) { if (!(o.mx > .004)) return a; o.mx *= Math.exp(-9 * dt); const k = o.mx * o.mx * (3 - 2 * o.mx); return a.map((x, i) => { let f = o.mxF[i]; if (i < 4) f -= TAU * Math.round((f - x) / TAU); return x + (f - x) * k; }); },
};
// a weapon made longer by a card also looks longer
export const grow = (m, k) => { const b = m.userData.z0 ??= m.scale.z; k = cl(k, .8, 1.55); if (m.scale.z !== b * k) m.scale.z = b * k; };
// ── from outside, in the frame of the chest: fist, along the weapon, where the edge or the face looks
const REST = { bat: [[.27, .075, -.235], [.13, .80, .60], [0, -.6, .8]], axe: [[.27, .06, -.25], [.10, .74, .66], [0, .66, -.74]], ham: [[.27, .05, -.26], [.12, .70, .70], [0, .70, -.70]], scy: [[.29, .03, -.27], [.20, .70, .68], [.35, .65, -.68]], mjol: LAIN };
export const Carried = {
  // k: how much of the weapon is still where the hands of a swing have it
  carry(dt, at, aim, size, W2, busy) {
    const id = this.keep; if (!id || id === 'shd' || this.script) return; /* the shield: shieldav.js */ const S = this.g.userData.w[id], long = id === 'mjol' ? 1 : cl(this.reach || 1, .8, 1.55); if (this.hook && !busy && id !== 'twin') this.arm(-1, V().copy(this.hook).sub(this.head).normalize().multiplyScalar(.55 * size).add(V(-.16, SHY, 0).applyMatrix4(this.m.DChest)), 1); this.muzzle.set(0, -.33, -.02).applyMatrix4(this.m.FL); // the hook sits on the left wrist
    if (id === 'bust') { if (!busy) this.grips = [0, 0]; if (long !== 1 && S.visible) S.matrix.scale(v1.set(1, 1, long)); return; }
    if (id === 'twin') { if (busy) return; const one = a => { const b = V(), e = V(); aimAt(a[0], a[1], a[2], a[3], b, e); return { p: V(a[4] * 1.05, a[5] * 1.05 + .015, a[6] * .92 + .115), b, e }; }; this.dual({ dual: 1, A: one(GUARD[0]), B: one(GUARD[1]), gone: false, tA: 0, tB: 0 }, at, aim, size, 1, W2); this.grips = ['fist', 'fist']; return; }
    if (id === 'kunai') { if (busy) return; S.visible = true; const F = this.m.FL, p = V(0, -.315, -.01).applyMatrix4(F), b = V(.10, -.45, -.89).transformDirection(F), e = V(1, 0, 0).transformDirection(F); this.put(S.matrix, p, b, e, size, 1); this.grips = [0, 'fist']; return; }
    const R = REST[id], C = this.m.DChest, w = this.cy2 = (this.cy2 ?? 1) + ((busy ? 0 : 1) - (this.cy2 ?? 1)) * (1 - Math.exp(-14 * dt)); if (w < .02) { if (long !== 1) S.matrix.scale(v1.set(1, 1, long)); return; }
    const bob = .012 * Math.sin((this.t || 0) * 1.7), p = V(R[0][0], R[0][1] + bob, R[0][2]).applyMatrix4(C), b = V(...R[1]).normalize().transformDirection(C), e = V(...R[2]).normalize().transformDirection(C);
    const U = { axe: this.axeU, ham: this.hamU, scy: this.scyU }[id]; if (U) { U.uR.value = 1; if (!busy) { U.uH.value = .10 + .04 * Math.sin((this.t || 0) * 3); U.uW.value = 0; } }
    if (busy) { const L = this.cyM ||= new T.Matrix4(), a = [V(), new T.Quaternion(), V()], c = [V(), new T.Quaternion(), V()]; this.put(L, p, b, e, size, 1); S.matrix.decompose(...a); L.decompose(...c); S.matrix.compose(a[0].lerp(c[0], w), a[1].slerp(c[1], w), v1.setScalar(size)); if (long !== 1) S.matrix.scale(v1.set(1, 1, long)); return; }
    const h = this.arm(1, p, w); for (const k in W2) W2[k].visible = k === id; this.put(S.matrix, w > .98 ? h : p, b, e, size, long); if (id === 'mjol') this.mjLive(dt, W2, size, b, p, null); this.grips = ['fist', this.grips?.[1] || 0];
  },
  put(M, p, b, e, size, long) { e.addScaledVector(b, -e.dot(b)).normalize(); const z = b.clone().negate(), y = e.clone().negate(), x = V().crossVectors(y, z); M.makeBasis(x, y, z).scale(v1.set(size, size, size * long)).setPosition(p); },
};
