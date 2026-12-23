// Killed by the railgun: the body freezes where it stands, a glowing front eats its way out from the wound,
// and everything it passes leaves as flakes that drift off along the beam, burn out and are gone.
import * as T from 'three';
import { rim } from './targets.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, v1 = V(), v2 = V(), v3 = V(), v4 = V(), m3 = new T.Matrix3();
export const PARTS = ['DPelvis', 'DChest', 'DHead', 'DEyes', 'UL', 'UR', 'FL', 'FR', 'TL', 'TR', 'SL', 'SR'];
const N = 1500, WAIT = .20, SPAN = 1.15; // flakes, the breath before it starts, and how long the front takes to cross the body
const NOISE = `float a3(vec3 p){ return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453); } float an(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(a3(i),a3(i+vec3(1,0,0)),f.x),mix(a3(i+vec3(0,1,0)),a3(i+vec3(1,1,0)),f.x),f.y),mix(mix(a3(i+vec3(0,0,1)),a3(i+vec3(1,0,1)),f.x),mix(a3(i+vec3(0,1,1)),a3(i+vec3(1,1,1)),f.x),f.y),f.z); }
uniform vec3 uP,uC; uniform float uT,uV,uS; float reach(vec3 p){ vec3 q=(p-uP)/uS; return length(q)+(an(q*5.5+3.)-.5)*.42+(an(q*15.)-.5)*.13; }`;
const uni = () => ({ uP: { value: V() }, uC: { value: V(.16, .52, 1.5) }, uT: { value: 0 }, uV: { value: 1 }, uS: { value: 1 } });
export function ashMat(U = uni()) {
  const m = rim(new T.MeshStandardMaterial({ vertexColors: true, roughness: .5, side: T.DoubleSide })), old = m.onBeforeCompile; m.userData.U = U;
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vAP;').replace('#include <project_vertex>', '#include <project_vertex>\nvAP=(modelMatrix*vec4(transformed,1.)).xyz;'); old(s);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vAP; ${NOISE}`).replace('#include <opaque_fragment>', `{ float d=reach(vAP)-uV*uT; if(d<0.) discard; vec3 q=(vAP-uP)/uS; float near=smoothstep(.55,.0,d), vein=smoothstep(.055,.0,abs(an(q*11.+7.)-.5))*smoothstep(.62,.05,d), edge=smoothstep(.075,.0,d), fine=smoothstep(.022,.0,d); outgoingLight*=1.-.86*near; outgoingLight+=uC*(vein*1.1+edge*1.5)+vec3(1.9,2.4,3.3)*fine+.7*uC*exp(-uT*9.-max(d,0.)*1.2)*step(-.5,uT)*.9; if(!gl_FrontFacing) outgoingLight=outgoingLight*.35+uC*near*.35; }\n#include <opaque_fragment>`); };
  m.customProgramCacheKey = () => 'ash'; return m;
}
const quad = new T.PlaneGeometry(1, 1);
export function flakes(n, U) {
  const g = new T.InstancedBufferGeometry(); g.index = quad.index; g.setAttribute('position', quad.attributes.position); const A = {}; for (const [k, s] of [['p', 3], ['n', 3], ['c', 3], ['r', 4]]) { A[k] = new T.InstancedBufferAttribute(new Float32Array(n * s), s); g.setAttribute(k, A[k]); } g.instanceCount = n;
  const m = new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { ...U, uD: { value: V() }, uL: { value: V() } },
    vertexShader: `attribute vec3 p,n,c; attribute vec4 r; uniform vec3 uD,uL; varying vec3 vc; varying float va; varying vec2 u; ${NOISE}
    void main(){ float born=reach(p)/uV+(r.w-.5)*.05, a=uT-born, life=1.1+1.9*r.x*r.x, k=a/life; if(a<0.||k>1.){ gl_Position=vec4(2.,2.,2.,1.); return; } u=position.xy*2.; float go=(1.-exp(-a*(1.2+1.3*r.y)));
      vec3 w=p+n*(.05+.22*r.z)*go*uS+uD*go*(.35+1.5*r.y*r.y)*uS+vec3(0.,.10+.55*r.x,0.)*a*a*.55*uS+uL*a*.4; vec3 q=w*1.35+vec3(0.,-a*.35,r.w*.6); vec3 sw=vec3(an(q+11.)-an(q+31.),an(q+51.)-an(q+71.),an(q+91.)-an(q+111.)); w+=sw*(.30+.9*a)*min(a*1.4,1.)*uS*.62;
      float t1=r.w*40.+a*(4.+9.*r.y), t2=r.z*30.+a*(3.+7.*r.x); vec3 X=vec3(cos(t1),sin(t1)*sin(t2),sin(t1)*cos(t2)), Y=normalize(cross(X,vec3(sin(t2),cos(t2),.3))); float s=(.007+.019*r.z*r.z)*uS*smoothstep(0.,.04,a)*(1.-smoothstep(.55,1.,k)*.8); w+=(X*position.x*1.7+Y*position.y)*s*2.; gl_Position=projectionMatrix*viewMatrix*vec4(w,1.);
      float hot=exp(-a*(3.2+3.*r.y)), em=.5+.5*sin(a*(14.+20.*r.x)+r.w*50.); vc=vec3(1.1,1.8,3.0)*exp(-a*11.)+uC*(hot*1.9+.55*em*(1.-k)*step(.62,r.w))+c*.16*(1.-k)+.012; va=1.-smoothstep(.70,1.,k); }`,
    fragmentShader: 'varying vec3 vc; varying float va; varying vec2 u; void main(){ float e=abs(u.x)*.8+abs(u.y)*.7+.25*sin(u.x*4.+u.y*7.); if(e>.95) discard; gl_FragColor=vec4(vc*va,va*.92); }' })); m.frustumCulled = false; m.renderOrder = 5; return { m, A };
}
// where on a mesh the flakes come from: triangles picked by size, worked out once per mesh
const maps = new WeakMap(); function spread(g) {
  let M = maps.get(g); if (M) return M; const P = g.attributes.position, I = g.index, n = (I ? I.count : P.count) / 3, cum = new Float32Array(n); let s = 0; const at = i => I ? I.getX(i) : i; for (let i = 0; i < n; i++) { v1.fromBufferAttribute(P, at(i * 3)); v2.fromBufferAttribute(P, at(i * 3 + 1)).sub(v1); v3.fromBufferAttribute(P, at(i * 3 + 2)).sub(v1); s += v2.cross(v3).length() / 2; cum[i] = s; } M = { cum, area: s, at }; maps.set(g, M); return M;
}
const pick = (c, x) => { let a = 0, b = c.length - 1; while (a < b) { const m = a + b >> 1; if (c[m] < x) a = m + 1; else b = m; } return a; };
export class Ash {
  constructor(H, o, real) {
    this.H = H; this.t = 0; this.life = WAIT + SPAN + 3.1; this.real = real; this.pts = []; this.pieces = []; this.hold = 0; this.kind = 'ash'; this.cutAny = true; this.g = new T.Group(); H.scene.add(this.g); const { m, size = 1, p } = o, d = o.d.clone().normalize(), U = this.U = uni(); this.mat = ashMat(U); const G = [], mid = V().setFromMatrixPosition(m.DChest).addScaledVector(v1.setFromMatrixPosition(m.DPelvis).sub(v2.setFromMatrixPosition(m.DChest)), .2);
    for (const k of PARTS) { const geo = m[k] && o.geo(k); if (!geo) continue; const x = new T.Mesh(geo, this.mat); x.matrixAutoUpdate = false; x.matrix.copy(m[k]); x.frustumCulled = false; this.g.add(x); G.push([geo, m[k], spread(geo)]); }
    const hit = p.clone(), far = Math.max(...['DHead', 'SL', 'SR'].map(k => v1.setFromMatrixPosition(m[k]).distanceTo(hit) + (k === 'DHead' ? .25 : .5) * size)) / size; U.uP.value.copy(hit); U.uS.value = size; U.uV.value = (far + .30) / SPAN; U.uT.value = -WAIT; if (o.col) U.uC.value.set(...o.col).multiplyScalar(1.5);
    const F = this.F = flakes(N, U), A = F.A, all = G.reduce((s, x) => s + x[2].area, 0); let i = 0; for (const [geo, M, S] of G) { const n = Math.min(N - i, Math.round(N * S.area / all)), P = geo.attributes.position, Q = geo.attributes.normal, C = geo.attributes.color; m3.setFromMatrix4(M); for (let j = 0; j < n; j++, i++) { const f = pick(S.cum, Math.random() * S.area) * 3, a = S.at(f), b = S.at(f + 1), c = S.at(f + 2); let u = Math.random(), w = Math.random(); if (u + w > 1) { u = 1 - u; w = 1 - w; } v1.fromBufferAttribute(P, a).multiplyScalar(1 - u - w).addScaledVector(v2.fromBufferAttribute(P, b), u).addScaledVector(v3.fromBufferAttribute(P, c), w).applyMatrix4(M); v4.fromBufferAttribute(Q, a).applyMatrix3(m3).normalize(); A.p.setXYZ(i, v1.x, v1.y, v1.z); A.n.setXYZ(i, v4.x, v4.y, v4.z); C ? A.c.setXYZ(i, C.getX(a), C.getY(a), C.getZ(a)) : A.c.setXYZ(i, .3, .3, .3); A.r.setXYZW(i, Math.random(), Math.random(), Math.random(), Math.random()); } }
    F.m.geometry.instanceCount = i; F.m.material.uniforms.uD.value.copy(d).setY(d.y * .5 + .12); F.m.material.uniforms.uL.value.copy(o.vel || V()).multiplyScalar(.12); this.g.add(F.m); this.main = { c: mid.clone() }; this.mid = mid; this.size = size; this.dir = d; this.at = hit;
    this.S = { t: 0, at: hit.clone().lerp(mid, .5), off: V(), size: .52 * size, split: WAIT, go: WAIT + SPAN * .72, mode: 'slow', foot: Math.min(v1.setFromMatrixPosition(m.SL).y, v2.setFromMatrixPosition(m.SR).y) - .42 * size, hole: true, ash: true, G: [], end: undefined }; this.spit = 0;
  }
  get center() { return this.mid; }
  update(dt, W, real) {
    const s = this.real ? real * .8 : dt; this.t += s; this.S.t += this.real ? real : dt; const t = this.U.uT.value = this.t - WAIT, H = this.H; if (this.t > this.life) { this.dispose(); return false; }
    if (t > SPAN + .25) for (const x of this.g.children) if (x !== this.F.m) x.visible = false;
    if (t > 0 && t < SPAN && H.fx) { this.spit += s * 130; while (this.spit > 1) { this.spit--; const a = Math.random() * 6.283, z = Math.random() * 2 - 1, r = this.U.uV.value * t * this.size, h = Math.sqrt(1 - z * z), x = this.at.x + Math.cos(a) * h * r * .35, y = this.at.y + z * r, q = this.at.z + Math.sin(a) * h * r * .35; if (Math.abs(y - this.mid.y) > .95 * this.size) continue; H.fx.glow.add({ x, y, z: q, vx: this.dir.x * 1.8 + (Math.random() - .5) * 1.6, vy: .6 + Math.random() * 1.6, vz: this.dir.z * 1.8 + (Math.random() - .5) * 1.6, g: -.6, drag: 1.5, st: .03, size: .008 + .009 * Math.random(), r: .7, gr: 1.9, b: 4.2, life: .4 + Math.random() * .8 }); } }
    return true;
  }
  dispose() { this.H.scene.remove(this.g); this.mat.dispose(); this.F.m.geometry.dispose(); this.F.m.material.dispose(); }
}
