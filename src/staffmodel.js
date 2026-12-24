// The magic staff as a thing: all its shapes in one group, the light that runs up the shaft, the moving parts of every head, and the change from one shape to another:
// a burning edge runs down the staff and what is above it is already the new one. Used in your own hands and in everybody else's.
import * as T from 'three'; import { N3, clock } from './sun.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, TAU = Math.PI * 2, q1 = new T.Quaternion(), q2 = new T.Quaternion(), v1 = V(), m4 = new T.Matrix4(), X = V(1, 0, 0), Y = V(0, 1, 0), Z = V(0, 0, 1), AX = [X, Y, Z], sm = u => { u = cl(u, 0, 1); return u * u * (3 - 2 * u); }, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt));
const pop = u => { u = cl(u, 0, 1); return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2; }; // grows, a little too far, and back
export const HEAD = .60, TOP = .80, FOOT = -.72, CHANGE = .55; // the middle of the head and the two ends, measured from the hand along the shaft; how long a change takes
// what each shape is called in models.glb, the colour of its light, and the two colours in its stone
export const MODES = {
  arcane: { o: 'StaffArcane', c: [.35, 1.35, 2.0], hex: '#7fe6ff' },
  star: { o: 'StaffStar', c: [2.0, 1.35, .45], hex: '#ffd978' },
  circle: { o: 'StaffCircle', c: [.18, 1.9, 1.35], hex: '#3dffce' },
  square: { o: 'StaffSquare', c: [2.2, .72, .14], hex: '#ff8a3a' },
}, ORDER = Object.keys(MODES);
const STONE = { storb: [0, [.02, .16, .50], [.55, 1.9, 2.6]], stteal: [1, [.0, .16, .14], [.30, 2.3, 1.7]], ststarcore: [2, [.62, .32, .05], [2.7, 2.2, 1.25]], stcube: [3, [.42, .05, .0], [2.8, 1.15, .22]] };
const HEADV = 'uniform mat4 uI; varying vec3 vO;', CUT = `uniform float uF,uS,uE,uP,uW,uK; uniform vec3 uC; varying vec3 vO; ${N3} float edge(){ if(uE<.5) return 0.; float s=-vO.z, n=n3(vO*46.)*.6+n3(vO*110.)*.4, d=uS*(s-uF)+(n-.5)*.11; if(d<0.) discard; return smoothstep(.045,.0,d); }`;
function stone(U, [kind, a, b]) {
  return new T.ShaderMaterial({ uniforms: { ...U, uT: clock, a: { value: V(...a) }, b: { value: V(...b) } }, vertexShader: `${HEADV} varying vec3 vN,vE,vL; void main(){ vL=position; vec4 w=modelMatrix*vec4(position,1.); vO=(uI*w).xyz; vec4 m=viewMatrix*w; vN=normalMatrix*normal; vE=-m.xyz; gl_Position=projectionMatrix*m; }`,
    fragmentShader: `${CUT} uniform float uT; uniform vec3 a,b; varying vec3 vN,vE,vL; void main(){ float ed=edge(); vec3 n=normalize(vN), e=normalize(vE); float f=1.-abs(dot(n,e)), k=${kind}.; vec3 p=vL*(k<1.5?26.:k<2.5?30.:22.), r=(-e+n*-.45); float g=0., w=0.; for(int i=0;i<4;i++){ vec3 q=p+r*(float(i)*.34); float s=uT*(k<.5?.55:k<1.5?.35:.8); q+=vec3(sin(s+q.y*.8),cos(s*.9+q.x*.7),sin(s*.7+q.z))*.55; float m=1.-abs(2.*n3(q*1.25+float(i)*3.1)-1.); g+=pow(m,5.)*(1.-float(i)*.18); w+=n3(q*.8+7.); } g*=.62; w*=.25;
      vec3 c=mix(a,b*.55,smoothstep(.30,.75,w))+b*g*.85; if(k>1.5&&k<2.5) c=mix(a*1.5,b,.35+.55*pow(1.-f,1.5))+b*g*.35; if(k>2.5){ float cr=smoothstep(.62,.95,g); c=mix(a*.5,b,cr)+a*w; } c+=b*pow(f,2.6)*.9+vec3(1.)*pow(max(dot(reflect(-e,n),normalize(vec3(.35,.8,.45))),0.),60.)*1.3; c*=.80+uP*1.25+.10*sin(uT*2.3); gl_FragColor=vec4(mix(c,uC*2.2+.6,ed),1.); }` });
}
function weave(root, U) { // every other material of a staff, with the light that runs through it
  const M = new Map(); root.traverse(o => { if (!o.isMesh) return; o.frustumCulled = false; const s = o.material; if (!M.has(s)) { if (STONE[s.name]) M.set(s, stone(U, STONE[s.name])); else { const m = s.clone(), glow = /glow|ember/.test(s.name); m.customProgramCacheKey = () => 'staff' + (glow ? 1 : 0); if (glow) m.emissiveIntensity = 1.5; if (s.name === 'stsilver') { m.color.multiplyScalar(.34); m.roughness = Math.max(m.roughness, .34); m.envMapIntensity = .6; } if (s.name === 'stpearl') { m.color.multiplyScalar(.42); m.envMapIntensity = .6; } /* the overlay light is strong: white metal would burn out */
    m.onBeforeCompile = x => { Object.assign(x.uniforms, U); x.vertexShader = x.vertexShader.replace('#include <common>', `#include <common>\n${HEADV}`).replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=(uI*modelMatrix*vec4(position,1.)).xyz;'); x.fragmentShader = x.fragmentShader.replace('#include <common>', `#include <common>\n${CUT}`).replace('#include <opaque_fragment>', `{ float ed=edge(), s=-vO.z, w=(s-uW)/.075, pu=exp(-w*w)*uK, ri=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.4), near=smoothstep(.34,.0,abs(s-.60)); ${glow ? 'outgoingLight=totalEmissiveRadiance*(.72+.9*uP+1.5*pu);' : 'outgoingLight+=uC*(pu*(.06+.55*ri)+ri*near*(.05+.35*uP)+ri*.05*uP);'} outgoingLight=mix(outgoingLight,uC*2.4+.5,ed); }\n#include <opaque_fragment>`); }; M.set(s, m); } } o.material = M.get(s); });
}
export class StaffModel {
  constructor(models, layer) {
    this.root = new T.Group(); this.m = {}; for (const [k, d] of Object.entries(MODES)) { const o = models[d.o].clone(), U = { uF: { value: 0 }, uS: { value: 1 }, uE: { value: 0 }, uP: { value: 0 }, uW: { value: -2 }, uK: { value: 0 }, uC: { value: V(...d.c) }, uI: { value: m4.clone() } }; weave(o, U); o.position.set(0, 0, 0); o.visible = false; const p = {}; o.traverse(n => { if (n !== o) { p[n.name] = n; n.userData.p0 = n.position.clone(); } if (layer !== undefined) n.layers.set(layer); }); this.root.add(o); this.m[k] = { o, U, p, g: 1 }; }
    // the cube is a real 2x2x2 puzzle: every corner has a place and a turn, and a move turns four of them
    this.cube = Array.from({ length: 8 }, (_, i) => { const n = this.m.square.p['SquareCorner' + i], h = n.userData; return { n, at: V(i & 4 ? 1 : -1, i & 1 ? 1 : -1, i & 2 ? -1 : 1), q: new T.Quaternion(), c0: V(i & 4 ? 1 : -1, i & 1 ? 1 : -1, i & 2 ? -1 : 1), h }; }); this.mv = null; this.mt = .5;
    this.t = Math.random() * 20; this.a = 0; this.mode = this.shown = 'arcane'; this.old = null; this.tt = 9; this.pw = 0; this.open = 0; this.w = 9; this.m.arcane.o.visible = true;
  }
  get c() { return MODES[this.mode].c; } get hex() { return MODES[this.mode].hex; } get changing() { return this.tt < CHANGE; }
  set(mode) { if (!MODES[mode]) return; this.old = null; this.mode = mode; this.tt = 9; for (const k in this.m) { const x = this.m[k]; x.o.visible = k === mode; x.U.uE.value = 0; x.g = 1; } }
  become(mode) { if (!MODES[mode]) return; if (this.old) this.set(this.mode); this.old = this.mode; this.mode = mode; this.tt = 0; if (this.old === mode) { this.old = null; this.m[mode].g = 0; return; } this.m[mode].g = 0; this.m[mode].o.visible = true; }
  pulse() { this.w = 0; } // light runs from the hand up into the head
  // S: { p: how hard it glows 0..1, open: 0..1 the head opens up, show: 0..1 the head shows off, spin: extra speed }
  update(dt, S = {}) {
    this.t += dt; this.tt += dt; this.w += dt; this.pw = damp(this.pw, S.p || 0, (S.p || 0) > this.pw ? 26 : 5, dt); this.open = damp(this.open, S.open || 0, 13, dt); this.a += dt * (1 + 9 * this.pw + (S.spin || 0)); const u = this.tt / CHANGE, F = TOP + .06 + (FOOT - TOP - .12) * sm(u);
    for (const k in this.m) { const x = this.m[k], on = k === this.mode || k === this.old; if (!on) continue; const U = x.U, ch = this.tt < CHANGE && this.old; U.uE.value = ch ? 1 : 0; U.uF.value = F; U.uS.value = k === this.mode ? 1 : -1; U.uP.value = this.pw + (ch ? .5 : 0); U.uW.value = -.05 + this.w * 5.2; U.uK.value = this.w < .28 ? 1 : 0; if (k === this.mode) { x.g = Math.min(1, x.g + dt / .62); this.parts(k, x, cl(x.g, 0, 1), dt, S); } }
    if (this.old && this.tt >= CHANGE) { this.m[this.old].o.visible = false; this.old = null; }
  }
  sync() { this.root.updateWorldMatrix(true, true); m4.copy(this.root.matrixWorld).invert(); for (const k in this.m) if (this.m[k].o.visible) this.m[k].U.uI.value.copy(m4); } // after it has been put in its place
  parts(k, x, g, dt, S) {
    const p = x.p, t = this.t, a = this.a, P = this.pw, O = this.open, sh = S.show || 0, at = (n, up, s = 1) => { n.position.copy(n.userData.p0); n.position.z -= up; n.scale.setScalar(Math.max(s, .001)); return n; }, late = d => pop((g - d) / (1 - d) * 1.25);
    if (k === 'arcane') { at(p.ArcOrb, .004 * Math.sin(t * 1.9) + .012 * sh * Math.sin(t * 3), late(.35) * (1 + .05 * Math.sin(t * 3.1) + .20 * P)).rotation.set(a * .5, a * .3, a * .8); at(p.ArcDrop, .002 * Math.sin(t * 2.7), late(.55) * (1 + .5 * P + .12 * Math.sin(t * 5))); }
    if (k === 'star') { // the rings of the armillary: they tumble, and lie flat in one plane when a star is called
      const f = O, T3 = [[p.StarRing1, .52, .31, .0], [p.StarRing2, -.83, .57, .18], [p.StarRing3, 1.21, -.92, .34]]; for (const [n, wx, wy, d] of T3) { const s = late(d) * (1 + .16 * f + .10 * sh * (d + .3)), rx = Math.sin(a * wx) * 1.35 + d * 3, ry = a * wy; at(n, .02 * f, s); q1.setFromEuler(new T.Euler(rx, ry, 0)); q2.setFromAxisAngle(Z, a * (1.6 + d * 4)); n.quaternion.copy(q1).slerp(q2, sm(f)); }
      const s = late(.45); at(p.StarCore, .004 * Math.sin(t * 2.2) + .05 * f + .03 * sh, s * (1 + .22 * P)); p.StarCore.quaternion.setFromAxisAngle(Z, a * 1.5); p.StarCore.visible = !(S.gone > 0); if (S.gone < 0) p.StarCore.scale.multiplyScalar(1 + S.gone); at(p.StarMoon, .03 * Math.sin(a * 1.3), late(.6)); p.StarMoon.quaternion.setFromEuler(new T.Euler(.5, .3, -a * 2.1)); }
    if (k === 'circle') { // the claw lets go of the eye, the ring turns round it
      const o = Math.max(O, sh * .9), shut = 1 - late(.10); for (let i = 0; i < 5; i++) { const b = i * TAU / 5, n = p['CircleClaw' + i]; at(n, 0, Math.min(1, .3 + g * 1.4)); n.quaternion.setFromAxisAngle(v1.set(Math.sin(b), -Math.cos(b), 0), .035 * Math.sin(t * 1.7 + i * 1.3) + .62 * o - .55 * shut + .10 * P); } at(p.CircleOrb, .003 * Math.sin(t * 2.1) + .035 * o, late(.30) * (1 + .16 * P + .05 * Math.sin(t * 2.6))).rotation.set(0, a * .3, a * .5);
      const n = at(p.CircleRing, .035 * o, late(.45) * (1 + .22 * o + .12 * P)); n.quaternion.setFromEuler(new T.Euler(Math.sin(t * .9) * .38 * (1 - O) + .25, Math.cos(t * .7) * .38 * (1 - O), 0)).multiply(q1.setFromAxisAngle(Z, a * .55)); }
    if (k === 'square') {
      const e = .006 + .003 * Math.sin(t * 2.3) + .040 * O + .030 * sh + .22 * (1 - late(.05)) ** 2 * (g < 1 ? 1 : 0); this.mt -= dt * (1 + 5 * P + 7 * sh); if (!this.mv && this.mt <= 0) this.mv = { ax: Math.floor(Math.random() * 3), s: Math.random() < .5 ? 1 : -1, d: Math.random() < .5 ? 1 : -1, t: 0 };
      if (this.mv) { const M = this.mv; M.t += dt * (3.4 + 7 * P + 6 * sh); const done = M.t >= 1, A = q1.setFromAxisAngle(AX[M.ax], M.d * Math.PI / 2 * sm(M.t)); for (const c of this.cube) { const on = Math.sign(c.at.getComponent(M.ax)) === M.s; c.live = on; if (on && done) { c.at.applyQuaternion(A).round(); c.q.premultiply(A); c.live = false; } } if (done) { this.mv = null; this.mt = .35 + Math.random() * .7; } }
      const A = this.mv && q2.setFromAxisAngle(AX[this.mv.ax], this.mv.d * Math.PI / 2 * sm(this.mv.t)); for (const c of this.cube) { const n = c.n, h = .052 + e; n.quaternion.copy(c.q); v1.copy(c.at).multiplyScalar(h); if (c.live && A) { v1.applyQuaternion(A); n.quaternion.premultiply(A); } v1.sub(MID.copy(c.c0).multiplyScalar(.052).applyQuaternion(n.quaternion)); n.position.copy(c.h.p0).add(v1); n.scale.setScalar(Math.min(1, .2 + g * 1.6)); const gone = S.gone > 0 ? 0 : S.gone < 0 ? 1 + S.gone : 1; if (gone < 1) { n.position.addScaledVector(c.at, .12 * (1 - gone)); n.scale.multiplyScalar(Math.max(gone, .001)); } }
      at(p.SquareCore, 0, late(.4) * (S.gone > 0 ? .001 : S.gone < 0 ? 1 + S.gone : 1) * (1 + .30 * P + .05 * Math.sin(t * 4))).rotation.set(a * .7, a * 1.1, a * .4); at(p.SquareBits, .01 * Math.sin(t * 1.4), late(.6) * (1 - .25 * O + .2 * sh)).rotation.set(.35 * Math.sin(t * .6), .35 * Math.cos(t * .5), a * .9); }
  }
}
const MID = V();
