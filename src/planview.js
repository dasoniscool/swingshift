// The blueprint and the pencil you hold while you build. The sheet shows the piece you are about to place.
import * as T from 'three'; import { Hand } from './rig.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), Q = (x, y, z, o = 'YXZ') => new T.Quaternion().setFromEuler(new T.Euler(x, y, z, o)), cl = T.MathUtils.clamp, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const W = .250, HH = .176, INK = ['#ffe2b0', '#ffb9a0', '#cfe6ff'];
let paper = null; const sheetTex = () => { if (paper) return paper; const c = document.createElement('canvas'); c.width = 512; c.height = 360; const t = new T.CanvasTexture(c); t.colorSpace = T.SRGBColorSpace; t.anisotropy = 4; paper = { c, x: c.getContext('2d'), t, key: '' }; return paper; };
const iso = (x, y, z) => [256 + (x - z) * 74, 206 + (x + z) * 38 - y * 74];
const LINES = {
  w: () => { const L = [], p = (x, y) => iso(x - 1.2, y - .3, .9 - x * .0); for (let i = 0; i <= 3; i++) L.push([p(i * .8, 0), p(i * .8, 1.9)], [p(0, i * .633), p(2.4, i * .633)]); return L; },
  f: () => { const L = [], p = (x, z) => iso(x, .5, z); for (let i = 0; i <= 2; i++) L.push([p(i * 1.2 - 1.2, -1.2), p(i * 1.2 - 1.2, 1.2)], [p(-1.2, i * 1.2 - 1.2), p(1.2, i * 1.2 - 1.2)]); return L; },
  r: () => { const L = [], p = (x, k) => iso(1.1 - k * 2.2, k * 1.5 - .5, x); L.push([p(-1, 0), p(-1, 1)], [p(1, 0), p(1, 1)]); for (let i = 0; i <= 6; i++) L.push([p(-1, i / 6), p(1, i / 6)]); L.push([p(1, 1), iso(-1.1, -.5, 1)], [iso(-1.1, -.5, 1), iso(1.1, -.5, 1)]); return L; },
  c: () => { const b = [[-1.2, -1.2], [1.2, -1.2], [1.2, 1.2], [-1.2, 1.2]].map(([x, z]) => iso(x, 0, z)), t = iso(0, 1.5, 0), L = b.map((p, i) => [p, b[(i + 1) % 4]]); for (const p of b) L.push([p, t]); return L; }
};
export function drawSheet(t, m, name) {
  const P = sheetTex(), k = t + m; if (P.key === k) return; P.key = k; const { x, c } = P; x.fillStyle = '#1b57b0'; x.fillRect(0, 0, 512, 360); x.lineWidth = 1.5; for (let i = 0; i <= 512; i += 32) { x.strokeStyle = i % 128 ? '#5b9cf038' : '#7db4ff66'; x.beginPath(); x.moveTo(i, 0); x.lineTo(i, 360); x.moveTo(0, i); x.lineTo(512, i); x.stroke(); }
  x.strokeStyle = '#e8f3ff'; x.lineWidth = 5; x.strokeRect(14, 14, 484, 332); x.lineCap = x.lineJoin = 'round'; for (const [a, b] of LINES[t]()) { x.lineWidth = 7; x.strokeStyle = '#ffffff'; x.beginPath(); x.moveTo(...a); x.lineTo(...b); x.stroke(); } x.fillStyle = INK[m]; x.fillRect(372, 30, 108, 14); x.fillStyle = '#ffffff'; x.font = '30px Righteous, sans-serif'; x.fillText(name, 32, 56); P.t.needsUpdate = true;
}
const cylinder = (r0, r1, y0, y1, c, n = 6) => { const g = new T.CylinderGeometry(r1, r0, y1 - y0, n, 1).translate(0, (y0 + y1) / 2, 0).toNonIndexed(), k = new Float32Array(g.attributes.position.count * 3); for (let i = 0; i < k.length; i += 3) k.set(c, i); g.setAttribute('color', new T.BufferAttribute(k, 3)); g.computeVertexNormals(); return g; };
function pencil() { // point at the origin, the rest above it
  const L = [cylinder(.0002, .0014, 0, .005, [.05, .05, .06]), cylinder(.0014, .0048, .005, .019, [.80, .58, .36]), cylinder(.0048, .0048, .019, .128, [.92, .50, .04]), cylinder(.0051, .0051, .128, .139, [.62, .64, .68], 12), cylinder(.0048, .0045, .139, .151, [.80, .28, .30], 12)], g = new T.BufferGeometry(); for (const [k, n] of [['position', 3], ['normal', 3], ['color', 3]]) g.setAttribute(k, new T.BufferAttribute(new Float32Array(L.flatMap(q => [...q.attributes[k].array])), n)); return new T.Mesh(g, new T.MeshStandardMaterial({ vertexColors: true, roughness: .45 }));
}
function sheet() { // a stiff sheet, bent a little, with a wooden strip along its left side to hold it by. Its face looks along +y, its top along -z
  const g = new T.PlaneGeometry(W, HH, 14, 6).rotateX(-Math.PI / 2), p = g.attributes.position; for (let i = 0; i < p.count; i++) { const u = p.getX(i) / W + .5; p.setY(i, .016 * u * u - .004 * Math.sin(u * 5)); } g.computeVertexNormals(); const G = new T.Group(), front = new T.Mesh(g, new T.MeshStandardMaterial({ map: sheetTex().t, color: 0x9a9a9a, roughness: .82, envMapIntensity: .5 })), back = new T.Mesh(g, new T.MeshStandardMaterial({ color: 0x123a78, roughness: .9, side: T.BackSide })), bar = new T.Mesh(new T.BoxGeometry(.018, .009, HH + .012), new T.MeshStandardMaterial({ color: 0x7a4a22, roughness: .7 })); bar.position.x = -W / 2; G.add(front, back, bar); return G;
}
// for the figures other people see: both together, small and simple
export function planModel() { const G = new T.Group(), s = sheet(), p = pencil(); s.scale.setScalar(.92); p.position.set(.06, .012, .0); p.rotation.set(.5, 0, -.5); G.add(s, p); return G; }

export class PlanView {
  constructor(vm) { this.vm = vm; this.w = [0, 0]; this.t = this.tapT = 9; this.sheet = sheet(); this.pen = pencil(); for (const o of [this.sheet, this.pen]) { o.visible = false; o.traverse(m => m.frustumCulled = false); vm.scene.add(o); } this.off = [0, 0]; drawSheet('w', 0, 'Wall'); }
  warm(show) { this.sheet.traverse(show); show(this.pen); }
  draw(t, m, name) { drawSheet(t, m, name); }
  flip() { this.t = 0; } tap() { this.tapT = 0; }
  // how the right hand holds the pencil: worked out once, on the real hand
  grip() {
    const h = this.vm.Rh, o = h.o, keep = h.cur, A = V(.030, .016, -.052), C = V(.006, -.046, -.104), d = C.clone().sub(A).normalize(), n = v => v.addScaledVector(d, -v.dot(d)).normalize(), pose = Hand.flat(.95, .5); pose[1] = [.75, 1.15, .7, -.02]; h.apply(pose);
    h.reach(o, 2, null, C.clone().addScaledVector(d, .010).addScaledVector(n(V(-.7, -.7, .1)), .013), pose); h.reach(o, 3, null, C.clone().addScaledVector(n(V(-.35, .2, -1)), .0135), pose); h.reach(o, 4, null, C.clone().addScaledVector(d, -.006).addScaledVector(n(V(1, -.2, .35)), .0145), pose, [[-.9, 1.6], [-.4, 1.4], [-.4, 1.4], [-1.6, 1.9]]); h.apply(keep); this.tip = C.clone().addScaledVector(d, .040); this.dir = d; return this.hold = pose;
  }
  // the left hand: open under the sheet, the thumb over its wooden strip
  under(h) { const keep = h.cur, F = Hand.flat(.10, .2); h.apply(F); h.reach(h.o, 4, V(.040, -.034, -.066), V(.010, -.046, -.092), F, [[-1.4, 1.8], [-.4, 1.4], [-.4, 1.4], [-1.9, 2.1]]); h.apply(keep); return F; }
  // names: what each hand would be doing otherwise; a hand on a wall or a ledge lets go of its half
  pre(dt, names, ox, oy) { const on = this.vm.shown === 'plan'; for (const i of [0, 1]) { const w = on && !['wall', 'climb', 'mantle'].includes(names[i]) ? 1 : 0; this.w[i] = damp(this.w[i], w, w ? 15 : 20, dt); if (this.w[i] < .004) this.w[i] = 0; } this.off = [ox, oy]; this.t += dt; this.tapT += dt; if (on && !this.hold) this.grip(); }
  pose(h, pose, i) {
    const w = this.w[i], T0 = this.vm.time, br = Math.sin(T0 * 1.7), f = this.t < .34 ? Math.sin(this.t / .34 * Math.PI) : 0, [ox, oy] = this.off;
    if (!i) { const p = V(-.222 + ox - .012 * f, -.232 + oy + br * .003 + .020 * f, -.330), q = Q(.66 + .34 * f + br * .01, -.10 - .10 * f, Math.PI - .10 + .16 * f); h.o.position.lerp(p, w); h.o.quaternion.slerp(q, w); h.elb.lerp(V(-.36, -.50, .02), w); this.lq = q; this.lp = p; return Hand.mix(pose, this.palm ||= this.under(h), w); }
    // the right hand writes on the sheet the other one holds
    const u = this.tapT, tap = u < .30 ? u : -1, S = this.at(), x = tap >= 0 ? .030 + .055 * Math.min(tap / .16, 1) : .088 + .005 * Math.sin(T0 * 1.3), z = tap >= 0 ? .012 + .020 * Math.sin(tap * 42) : .026, up = tap >= 0 && tap < .20 ? .002 : .020 + .004 * br, q = Q(.18, .88, -.50); const at = V(x, up + .010, z).applyQuaternion(S.q).add(S.p); if (!this.tip) return pose; const t = this.tip.clone(); t.x *= -1; const p = at.sub(t.applyQuaternion(q)); h.o.position.lerp(p, w); h.o.quaternion.slerp(q, w); h.elb.lerp(V(.42, -.40, .02), w); return Hand.mix(pose, this.hold, w);
  }
  at() { const q = this.lq.clone().multiply(Q(0, 0, Math.PI)), f = this.t < .34 ? Math.sin(this.t / .34 * Math.PI) : 0; return { q: q.multiply(Q(.10 * f, 0, .10 * f)), p: V(-.098, -.024, -.098).applyQuaternion(this.lq).add(this.lp) }; } // the sheet lies in the open hand, its strip under the thumb
  after() { const [a, b] = this.w, s = this.sheet, p = this.pen, L = this.vm.L.o, R = this.vm.Rh.o; s.visible = a > .25 && !!this.lp && L.visible; if (s.visible) { const S = this.at(); s.quaternion.copy(L.quaternion).multiply(this.lq.clone().invert()).multiply(S.q); s.position.copy(S.p.sub(this.lp)).applyQuaternion(this.lq.clone().invert()).applyQuaternion(L.quaternion).add(L.position); s.scale.setScalar(cl((a - .25) * 2, .01, 1)); } p.visible = b > .3 && !!this.tip && R.visible; if (p.visible) { R.updateMatrixWorld(true); p.position.copy(this.tip).applyMatrix4(R.matrix); const d = this.dir.clone().negate(); d.x *= -1; p.quaternion.copy(R.quaternion).multiply(new T.Quaternion().setFromUnitVectors(V(0, 1, 0), d)); } }
}
