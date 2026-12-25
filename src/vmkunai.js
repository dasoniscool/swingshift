// The kunai in your left hand. Three cuts that flow into each other: down across you, back up the same way, then a thrust from the shoulder. Two throws, each starting
// where the last cut left the hand: a flick outwards from the right side, or overhand past the ear. Then the hand goes to the belt and spins a new one up by its ring.
import { settle, grow } from './carry.js';
import * as T from 'three'; import { Hand, Track, solid } from './rig.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, sm = u => { u = cl(u, 0, 1); return u * u * (3 - 2 * u); }, Z = V(0, 0, 1), X = V(1, 0, 0), S = 20, PI = Math.PI, CY = -.10;
export const HITS = [.052, .052, .058], RELEASE = .062, DRAW = .30, CAUGHT = .62; // seconds: until each cut is in the middle of its way, until the hand lets go, until it reaches for a new one, until that one sits in the fist
// a smooth curve through keys [time, [numbers]]: a hand never changes direction with a corner
class Curve {
  constructor(...k) { this.k = k; const n = k[0][1].length, sl = (i, j, q) => (k[j][1][q] - k[i][1][q]) / (k[j][0] - k[i][0]); this.m = k.map((_, i) => Array.from({ length: n }, (_, q) => { if (!i || i === k.length - 1) return 0; const a = sl(i - 1, i, q), b = sl(i, i + 1, q); return a * b <= 0 ? 0 : 2 * a * b / (a + b); })); }
  at(t) { const k = this.k; if (t <= k[0][0]) return k[0][1]; for (let i = 1; i < k.length; i++) if (t <= k[i][0]) { const h = k[i][0] - k[i - 1][0], u = (t - k[i - 1][0]) / h, a = k[i - 1][1], b = k[i][1], u2 = u * u, u3 = u2 * u; return a.map((v, q) => v * (2 * u3 - 3 * u2 + 1) + this.m[i - 1][q] * h * (u3 - 2 * u2 + u) + b[q] * (3 * u2 - 2 * u3) + this.m[i][q] * h * (u3 - u2)); } return k.at(-1)[1]; }
}
// Cuts happen in a tilted plane. a: where the blade points in it (0 ahead, minus left, plus right); then the fist: x, z in the plane, and how far it leaves the plane.
const CUT = {
  0: { side: 1, tilt: -.36, k: new Curve([0, [-1.70, -.27, -.31, .01]], [.022, [-1.95, -.30, -.28, .02]], [.052, [-.80, -.13, -.44, .01]], [.088, [.22, .045, -.415, 0]], [.15, [.42, .045, -.385, -.015]], [.42, [.22, -.03, -.385, -.035]]), e: new Curve([0, [-.44, -.30, .06]], [.09, [-.24, -.42, .10]], [.42, [-.22, -.44, .10]]) },
  1: { side: -1, tilt: -.26, k: new Curve([0, [1.55, .08, -.33, 0]], [.022, [1.85, .11, -.30, 0]], [.052, [.95, -.035, -.43, .01]], [.088, [.22, -.20, -.425, .015]], [.15, [-.02, -.265, -.395, .01]], [.42, [.20, -.235, -.39, -.02]]), e: new Curve([0, [-.16, -.36, .06]], [.09, [-.24, -.36, .14]], [.42, [-.34, -.42, .12]]) },
  // flick: like the second cut, but level, and the wrist snaps out at the end
  4: { side: -1, tilt: -.12, w: .22, lift: .06, k: new Curve([0, [1.8, .12, -.30, .02]], [.026, [2.2, .165, -.25, .03]], [.062, [.50, -.07, -.48, .02]], [.098, [.12, -.215, -.475, .02]], [.17, [-.02, -.275, -.43, .0]], [.30, [.20, -.27, -.40, -.05]]), e: new Curve([0, [-.18, -.36, .06]], [.10, [-.26, -.38, .12]], [.30, [-.32, -.46, .10]]) },
};
// Thrust and overhand throw: fist, blade, and which way the wrist is from the fist
const FREE = {
  2: new Curve([0, [-.27, -.09, -.28, .16, .12, -1, -.8, -.5, 0]], [.026, [-.245, -.135, -.185, .22, .06, -1, -1, -.35, 0]], [.058, [-.118, -.140, -.440, .22, .30, -.90, -.75, -.7, 0]], [.082, [-.100, -.128, -.475, .20, .27, -.92, -.55, -.85, 0]], [.15, [-.115, -.140, -.440, .21, .32, -.90, -.6, -.8, 0]], [.42, [-.20, -.135, -.42, .22, .30, -1, -.75, -.6, 0]]),
  3: new Curve([0, [-.27, .02, -.28, -.05, .55, .85, 0, -1, .2]], [.028, [-.265, .075, -.205, -.02, .10, 1, 0, -1, .1]], [.062, [-.12, .02, -.52, .02, .86, -.50, 0, .5, .87]], [.100, [-.03, -.085, -.55, .06, .30, -.95, 0, .95, .30]], [.18, [.055, -.185, -.46, .10, .10, -1, -.2, 1, .10]], [.30, [.03, -.25, -.40, .10, .2, -1, -.2, 1, .2]]),
};
const ELB = { 2: new Curve([0, [-.34, -.40, .12]], [.06, [-.28, -.42, .10]], [.42, [-.32, -.44, .10]]), 3: new Curve([0, [-.40, -.22, .02]], [.06, [-.30, -.32, .06]], [.18, [-.20, -.46, .10]], [.30, [-.24, -.50, .10]]) };
const READY = [V(-.215, -.150, -.415), V(.30, .52, -.80).normalize(), V(-.55, -.60, .45)], AWAY = [V(-.33, -.66, -.27), V(.1, .6, -.5).normalize(), V(-.2, -.8, .6)], REACHUP = [V(-.215, -.095, -.41), V(.10, .75, -.60).normalize(), V(-.45, -.62, .60)], EREST = V(-.34, -.46, .10);
// hand and blade at moment t of move `kind`: p the middle of the grip, b along the blade, h from the fist to the wrist. Pure, so the streak and other players' arms use the same curves
export function moveAt(kind, t, p, b, h) {
  const C = CUT[kind]; if (C) { const [a, x, z, y] = C.k.at(t), s = Math.sin(a), c = Math.cos(a), g = C.side; b.set(s, C.lift ?? .24, -c).normalize(); h.set(-c * g, 0, -s * g); p.set(x, y, z).applyAxisAngle(Z, C.tilt); p.y += CY; b.applyAxisAngle(Z, C.tilt); h.applyAxisAngle(Z, C.tilt); bend(C.e, t, p, b, h, C.w ?? .62); return; }
  const v = FREE[kind].at(t); p.set(v[0], v[1], v[2]); b.set(v[3], v[4], v[5]).normalize(); h.set(v[6], v[7], v[8]); bend(ELB[kind], t, p, b, h, .35);
}
// the edge leads, but no further than a wrist can turn: w of the way back to where the arm really comes from
function bend(e, t, p, b, h, w) { const E = e.at(t); wa.set(E[0], E[1], E[2]).sub(p).normalize(); wa.addScaledVector(b, .42 - wa.dot(b)).normalize(); h.addScaledVector(b, -h.dot(b)).normalize(); h.multiplyScalar(1 - w).addScaledVector(wa, w); }
const wa = V();
const mt = new T.Matrix4(), xa = V(), za = V(), ya = V(); // blade along local +Y, wrist towards local +Z, palm against the -X face
export function facing(b, h, q) { za.copy(h).addScaledVector(b, -h.dot(b)); if (za.lengthSq() < 1e-6) za.set(0, -1, .1).addScaledVector(b, b.y - .1 * b.z); za.normalize(); xa.crossVectors(b, za); return q.setFromRotationMatrix(mt.makeBasis(xa, ya.copy(b), za)); }
const LONG = [.44, .44, .46, .32, .32], BIG = 1.2, RING = -.0852 * BIG, IDLE = .85; // how long each move lasts; where the ring is along the kunai; how long the knife stays up after the last cut

export class KunaiView {
  constructor(vm, models) {
    this.vm = vm; const K = this.K = new T.Group(), m = models.Kunai.clone(); this.knife = new T.Group(); m.rotation.x = PI / 2; m.scale.multiplyScalar(BIG); m.traverse(o => { if (o.isMesh) { o.material = o.material.clone(); o.frustumCulled = false; } }); this.knife.add(m); K.add(this.knife); vm.scene.add(K); K.visible = false;
    Object.assign(this, { on: false, t: 9, kind: 0, st: 'off', w: 0, back: 0, jolt: 0, jd: 1, hold: 0, spin: 0, time: 0, P: V(), Qn: new T.Quaternion(), P0: V(), Q0: new T.Quaternion(), from: 0 });
    const A = { transparent: true, depthWrite: false, side: T.DoubleSide }, add = (g, o, par = vm.scene) => { const r = new T.Mesh(g, new T.ShaderMaterial({ ...A, ...o })); r.visible = false; r.frustumCulled = false; r.renderOrder = 7; par.add(r); return r; };
    { const g = new T.BufferGeometry(), I = []; g.setAttribute('position', new T.BufferAttribute(new Float32Array(S * 6), 3)); g.setAttribute('u', new T.BufferAttribute(new Float32Array(S * 4), 2)); for (let i = 0; i < S; i++) { g.attributes.u.setXY(i * 2, i / (S - 1), 0); g.attributes.u.setXY(i * 2 + 1, i / (S - 1), 1); if (i < S - 1) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3); } g.setIndex(I); // what the edge leaves in the air: steel white, green where the poison is
      this.arc = add(g, { uniforms: { k: { value: 0 }, sd: { value: 0 } }, vertexShader: 'attribute vec2 u; varying vec2 v; void main(){ v=u; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 v; uniform float k,sd; float h(float n){ return fract(sin(n*63.7+sd)*4375.5); } void main(){ float q=clamp(v.x,0.,1.), l=v.y*9., i=floor(l), s=mix(.3,1.,h(i))*smoothstep(.0,.25,fract(l))*smoothstep(1.,.75,fract(l)), edge=smoothstep(.80,.97,v.y)*smoothstep(1.,.985,v.y), a=pow(q,1.5); vec3 c=mix(vec3(.55,1.,.42),vec3(.95,1.,.97),q*q); gl_FragColor=vec4(c*(1.+edge*1.8),(a*(.10+.42*s)*smoothstep(0.,.3,v.y)+edge*pow(q,.7)*.95)*k); }' }); }
    // the blur of a kunai turning round your finger
    this.disc = add(new T.PlaneGeometry(.72, .72), { uniforms: { k: { value: 0 }, a: { value: 0 } }, vertexShader: 'varying vec2 u; void main(){ u=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 u; uniform float k,a; void main(){ float r=length(u), g=atan(u.y,u.x), d=fract((a-g)/6.28318), f=pow(1.-d,2.2)*smoothstep(1.,.93,r)*smoothstep(.12,.3,r); float e=smoothstep(.88,.94,r)*smoothstep(1.,.96,r); gl_FragColor=vec4(mix(vec3(.55,.62,.68),vec3(.95,1.,.9),e),(f*.34+e*pow(1.-d,3.)*.75)*k); }' }, K);
  }
  // The real hand closed round the real grip. The handle lies across the palm at an angle, as you would hold a knife
  rig(arm) {
    const K = this.K, L = .42; K.position.set(0, 0, 0); K.quaternion.identity(); K.updateMatrixWorld(true); const h = this.H = new Hand(arm, 1); K.add(h.o); const q = new T.Quaternion().setFromAxisAngle(X, L).multiply(new T.Quaternion().setFromEuler(new T.Euler(-.08, -.20, 0, 'YXZ'))).multiply(new T.Quaternion().setFromAxisAngle(Z, PI / 2)); h.o.quaternion.copy(q); h.o.position.set(-.0315, -.012 - Math.sin(L) * .074, Math.cos(L) * .074); K.updateMatrixWorld(true);
    const p = h.wrap(K, [solid([0, -.004, 0], [.0085 * BIG, .056 * BIG, .0160 * BIG], .008 * BIG)], Hand.flat(.1), [0, 1, 2, 3]); h.err = h.reach(K, 4, V(.004, .044, .016).multiplyScalar(BIG), V(.0125, .048, -.012).multiplyScalar(BIG), p, [[-.9, 1.6], [-.4, 1.4], [-.4, 1.4], [-1.6, 1.9]]); this.grip = p.map(f => f.slice()); this.inv = new T.Matrix4().compose(h.o.position, h.o.quaternion, h.o.scale.clone().set(1, 1, 1)).invert();
    this.open = Hand.flat(.22, .15); for (let j = 0; j < 4; j++) this.open[j][3] = (1.5 - j) * -.10; // let go: fingers straight, a little spread
    const s = this.twirl = this.grip.map(f => f.slice()); s[0] = [.42, .50, .35, .02]; for (const j of [1, 2, 3]) s[j] = [1.35, 1.65, 1.0, 0]; s[4] = [.25, .35, .45, .35]; h.apply(s); K.updateMatrixWorld(true); const J = h.joints(0, new T.Matrix4()); this.hook = J[1].clone().lerp(J[2], .55); this.ax = J[2].clone().sub(J[1]).normalize(); this.qs = new T.Quaternion().setFromUnitVectors(X, this.ax); this.disc.position.copy(this.hook); this.disc.quaternion.setFromUnitVectors(Z, this.ax); h.apply(this.grip);
  }
  get low() { return this.on ? 1 : sm(this.back); } // the ordinary left hand is away while this one is there, and comes back up from below
  get busy() { return this.on && (this.st === 'move' || this.st === 'draw'); } get armed() { return this.st !== 'throw' && this.st !== 'draw'; }
  // what the hand is doing right now becomes the start of the next move
  begin() { const o = this.vm.L.o; if (!this.on) { if (this.back > .4) { this.P0.copy(AWAY[0]); facing(AWAY[1], AWAY[2], this.Q0); } else { const m = new T.Matrix4().compose(o.position, o.quaternion, V(1, 1, 1)).multiply(this.inv); m.decompose(this.P0, this.Q0, V()); } } else { this.P0.copy(this.P); this.Q0.copy(this.Qn); } this.on = true; this.back = 0; this.from = 1; this.t = 0; this.jolt = this.hold = 0; this.arc.material.uniforms.sd.value = Math.random() * 9; }
  cut(kind) { this.begin(); this.kind = kind; this.st = 'move'; this.knife.visible = true; this.vm.roll.v += [-1.7, 1.5, .2][kind]; this.vm.dip.v += [-.5, .4, -.3][kind]; }
  throw() { const right = this.on && this.P.x > .02; this.begin(); this.kind = right ? 4 : 3; this.st = 'throw'; this.knife.visible = true; this.vm.roll.v += right ? 1.8 : -.9; this.vm.dip.v -= .7; }
  letGo() { this.knife.visible = false; } // it is in the air now
  drop() { if (this.on && this.st !== 'away') { this.st = 'away'; this.begin(); } }
  hit(k, wall) { this.jolt = k; this.jd = wall ? -1 : 1; this.hold = wall ? .02 : .034; this.vm.roll.v += this.kind === 1 ? -1.3 * k : 1.3 * k; }
  // where hand and blade are, u seconds into what it is doing
  solve(u, p, b, h) { if (this.st === 'move' || this.st === 'throw') { moveAt(this.kind, u, p, b, h); return .030; } const R = this.st === 'away' ? AWAY : this.st === 'draw' ? u < .11 ? AWAY : REACHUP : READY; p.copy(R[0]); b.copy(R[1]); h.copy(R[2]); return this.st === 'away' ? .16 : .15; }
  update(dt, o) {
    const vm = this.vm, K = this.K, keep = vm.keep === 'kunai'; this.time += dt; if (keep || this.knife.userData.z0) { const b = this.knife.children[0]; grow(b, keep ? vm.long : 1); this.knife.userData.z0 = keep; } if (keep && !this.on) { this.begin(); this.st = 'ready'; this.knife.visible = true; } if (!this.on) { this.back = Math.max(0, this.back - dt / .17); K.visible = false; this.arc.visible = this.disc.visible = false; return; }
    const slow = this.hold > 0 ? .18 : 1; this.hold -= dt; this.t += dt * slow; // the blade drags for a moment in whatever it cuts
    if (this.st === 'move' && this.t > LONG[this.kind]) { this.begin(); this.st = 'ready'; } if (this.st === 'throw' && this.t > DRAW) { this.begin(); this.st = 'draw'; this.sp0 = 0; } if (this.st === 'draw' && this.t > CAUGHT - DRAW + .02) { this.st = 'ready'; this.begin(); } if (!keep && this.st === 'ready' && this.t > (o.want ? .06 : IDLE)) { this.begin(); this.st = 'away'; } if (this.st === 'away' && this.t > .16) { this.on = false; this.st = 'off'; this.back = 1; K.visible = false; this.arc.visible = this.disc.visible = false; return; }
    const p = V(), b = V(), h = V(), q = new T.Quaternion(), t = this.t, D = this.st === 'draw'; let L = this.solve(t, p, b, h), k; facing(b, h, q);
    if (D) { if (t < .11) k = sm(t / .11); else { const u = sm((t - .10) / .11), a = V().copy(AWAY[0]), qa = facing(AWAY[1], AWAY[2], new T.Quaternion()); p.lerpVectors(a, REACHUP[0], u); p.y += Math.sin(u * PI) * .02; q.slerpQuaternions(qa, q, u); k = 1; } } else k = sm(t / L); if (this.from && k < 1) { p.lerpVectors(this.P0, p, k); q.slerpQuaternions(this.Q0, q, k); }
    this.P.copy(p); this.Qn.copy(q); const move = this.st === 'move' || this.st === 'throw', calm = move && t < .15 ? .3 : 1; // sway comes on top, so it never becomes part of the next move
    if (!move) { p.y += Math.sin(this.time * 2) * .003; } this.jolt *= Math.exp(-17 * dt); if (this.jolt > .01) { const j = this.jolt, a = this.time * 210; p.x += Math.sin(a) * .006 * j; p.y += Math.cos(a * 1.2) * .005 * j; p.z += (this.jd < 0 ? .070 : .026) * j; q.multiply(qj.setFromAxisAngle(X, this.jd * .22 * j + Math.sin(a * .8) * .04 * j)); }
    p.x += (o.bx * 1.3 + o.sx) * calm; p.y += (o.by * 1.3 + o.sy + o.vy + o.dip * .1) * calm; q.premultiply(qj.setFromAxisAngle(Z, -o.roll * .5 * calm)); K.position.copy(p); K.quaternion.copy(q); K.visible = true;
    // fingers and knife
    const N = this.knife; let pose = this.grip; N.position.set(0, 0, 0); N.quaternion.identity(); this.disc.visible = false;
    if (this.st === 'throw') { const u = sm((t - RELEASE + .012) / .03); pose = Hand.mix(this.grip, this.open, u); if (t > .19) pose = Hand.mix(this.open, this.twirl, sm((t - .19) / .1)); }
    else if (D) { const end = CAUGHT - DRAW, u = sm((t - end + .075) / .065), turn = (t - .10) / (end - .10), a = -2 * PI * 2.5 * (1 - (1 - cl(turn, 0, 1)) ** 1.6) + PI; N.visible = t > .10; const qs = this.qs.clone().multiply(qj.setFromAxisAngle(X, a)), ps = this.hook.clone().sub(V(0, RING, 0).applyQuaternion(qs)); N.quaternion.copy(qs).slerp(IDQ, u); N.position.copy(ps).multiplyScalar(1 - u); pose = Hand.mix(this.twirl, this.grip, u); if (this.sp0 < 1 && t > .12) { this.sp0 = 1; this.onSpin?.(); } if (this.sp0 < 2 && u > .8) { this.sp0 = 2; this.onCatch?.(); vm.dip.v -= .5; } const U = this.disc.material.uniforms; U.k.value = sm((t - .12) / .05) * (1 - u); U.a.value = Math.atan2(...this.around(qs)); this.disc.visible = U.k.value > .02; }
    else if (this.from && !move && this.st !== 'away') pose = this.grip; if (this.from && k < 1 && this.st === 'ready') pose = this.grip; this.H.apply(pose); K.updateMatrixWorld(true);
    const e = move ? (CUT[this.kind]?.e || ELB[this.kind]).at(t) : [EREST.x, EREST.y, EREST.z]; ev.set(e[0], e[1], e[2]); if (this.st === 'away') ev.y -= .4 * k; this.elb = this.elb || ev.clone(); this.elb.lerp(ev, 1 - Math.exp(-40 * dt)); this.H.elbow(this.elb); this.streak(t, p, q);
  }
  around(q) { const y = V(0, 1, 0).applyQuaternion(q).applyQuaternion(this.disc.quaternion.clone().invert()); return [y.y, y.x]; }
  streak(t, p, q) {
    const A = this.arc, thrust = this.kind === 2, a = this.st === 'move' ? cl((t - .024) / .014, 0, 1) * cl((.155 - t) / .06, 0, 1) : this.st === 'throw' ? cl((t - .034) / .012, 0, 1) * cl((.10 - t) / .035, 0, 1) * .8 : 0; A.visible = a > .01; if (!A.visible) return;
    const P = A.geometry.attributes.position, v = V(), b = V(), h = V(), off = V(), y = V(0, 1, 0).applyQuaternion(q), z = V(0, 0, 1).applyQuaternion(q), len = .040; moveAt(this.kind, t, v, b, h); off.copy(p).sub(v);
    for (let i = 0; i < S; i++) { const u = Math.max(t - len * (1 - i / (S - 1)) * (t > .09 ? 1.5 : 1), thrust ? .036 : .020); moveAt(this.kind, u, v, b, h); if (i === S - 1) { v.copy(p); b.copy(y); h.copy(z); } else { v.add(off); h.addScaledVector(b, -h.dot(b)).normalize(); } if (thrust) { P.setXYZ(i * 2, v.x + b.x * .18 + h.x * .041, v.y + b.y * .18 + h.y * .041, v.z + b.z * .18 + h.z * .041); P.setXYZ(i * 2 + 1, v.x + b.x * .18 - h.x * .041, v.y + b.y * .18 - h.y * .041, v.z + b.z * .18 - h.z * .041); } else { P.setXYZ(i * 2, v.x + b.x * .08, v.y + b.y * .08, v.z + b.z * .08); P.setXYZ(i * 2 + 1, v.x + b.x * .286, v.y + b.y * .286, v.z + b.z * .286); } }
    P.needsUpdate = true; A.material.uniforms.k.value = a;
  }
}
const qj = new T.Quaternion(), IDQ = new T.Quaternion(), ev = V();
