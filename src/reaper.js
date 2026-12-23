// What the scythe looks like when it wakes: the veins that light up along the blade, the souls it draws in, the crescent it leaves in the air, and the sickles it throws.
import * as T from 'three'; import { N3, clock } from './sun.js'; import { HUB, TIP, BACK } from './scyswing.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, v1 = V(), v2 = V(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), m4 = new T.Matrix4();
export const VIOLET = V(.95, .34, 1.6); // the light it throws
export const S3 = `${N3} vec3 soul(float t){ t=max(t,0.); return vec3(.16,.015,.42)*smoothstep(.02,.35,t)+vec3(.55,.10,1.15)*smoothstep(.25,.72,t)+vec3(1.0,.95,.85)*smoothstep(.66,1.2,t); }`; // from the dark over violet to nearly white
const PRE = { transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor };
// uH: how awake it is 0..1, uW: a surge, uR: how much of the scythe is there. The light runs from the clasp along the blade to its point
export function haunted(root, given) {
  const U = given || { uH: { value: 0 }, uR: { value: 1 }, uW: { value: 0 }, uT: clock }, M = new Map(); root.traverse(o => {
    if (!o.isMesh) return; const src = o.material; if (!M.has(src)) { const m = src.clone(), k = /glow/.test(src.name) ? '1.' : /edge/.test(src.name) ? '2.' : /hide|bone|black/.test(src.name) ? '-1.' : '0.'; M.set(src, m); m.customProgramCacheKey = () => 'scy' + k; if (k === '1.') m.emissive?.set(0);
      m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;');
        s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vO; uniform float uH,uR,uW,uT; ${S3}`).replace('#include <opaque_fragment>', `{ float s=(-vO.z+.48)/2.18, nn=n3(vO*30.)*.6+n3(vO*78.)*.4, cutd=uR*1.18-.08-s-(nn-.5)*.16; if(uR<.999&&cutd<0.) discard;
          float kind=${k}, far=clamp(-vO.y/.80,0.,1.), blade=smoothstep(-.03,-.10,vO.y), run=smoothstep(far-.18,far+.02,uH*1.2), beat=.86+.14*sin(uT*4.2-far*7.);
          if(kind>.5&&kind<1.5){ outgoingLight=soul(.52+.30*run*beat+.25*uW+.08*sin(uT*2.1+vO.z*9.))*(.75+1.15*run+1.6*uW); }
          else { float v=n3(vO*15.+vec3(0.,uT*.7,uT*.5)), w2=n3(vO*37.-vec3(uT*.9,0.,uT*.6)), vein=smoothstep(.05,.0,abs(v-.5)); float e=kind>1.5?1.:0.; float t2=run*blade*(e*(.62+.30*w2)+(1.-e)*(.34*vein+.16*w2))+uW*(blade*.5+.25*vein); float rim=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.6);
            outgoingLight+=soul(t2)*(kind<-.5?.10:e>.5?.85:.55)+vec3(.42,.12,.85)*rim*(.10+uH*.45+uW*.5)*(kind<-.5?.35:1.); }
          if(uR<.999){ float g=smoothstep(.10,.0,cutd); outgoingLight=mix(outgoingLight,soul(.55+.65*g),g); } }\n#include <opaque_fragment>`); }; }
    o.material = M.get(src);
  }); return { U, mats: [...M.values()] };
}
// The wake of the blade. u.x 0 at its old end, 1 at the blade; u.y 0 at the point, 1 at the back
export function trail(S) {
  const g = new T.BufferGeometry(), I = [], a = new Float32Array(S * 4); for (let i = 0; i < S; i++) { a.set([i / (S - 1), 0, i / (S - 1), 1], i * 4); if (i < S - 1) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3); } g.setAttribute('position', new T.BufferAttribute(new Float32Array(S * 6), 3).setUsage(T.DynamicDrawUsage)); g.setAttribute('u', new T.BufferAttribute(a, 2)); g.setIndex(I);
  const o = new T.Mesh(g, new T.ShaderMaterial({ ...PRE, uniforms: { t: clock, k: { value: 0 }, h: { value: 1 }, sd: { value: 0 }, age: { value: 0 } }, vertexShader: 'attribute vec2 u; varying vec2 v; void main(){ v=u; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec2 v; uniform float t,k,h,sd,age; ${S3} void main(){ float x=v.x,y=v.y, old=1.-x+age*1.15, s=n3(vec3(sd,y*22.,x*1.1)), l=n3(vec3(sd+7.,y*64.,x*1.6+t)), n=n3(vec3(x*5.+sd,y*5.,t*2.)); float edge=smoothstep(.09,.0,y)*.9+smoothstep(.0,.35,y)*0., rim=smoothstep(0.,.02,y)*smoothstep(1.,.86,y); float T=1.08-old*1.25+(s-.5)*.9*old+(n-.5)*.35; float a=smoothstep(.12,.8,T)*rim, line=smoothstep(.60,.88,l)*smoothstep(1.,.15,old), lead=smoothstep(.86,1.,x)*(1.-age); float near=exp(-y*3.2);
      vec3 c=soul(T*(.34+.30*h)*(.55+.75*near)+line*.40)*(.55+.55*h)+soul(1.05)*edge*smoothstep(1.,.2,old)*(.7+.5*h)+soul(.95)*lead*(.35+.5*h); float al=max(a,edge*smoothstep(1.,.2,old)); gl_FragColor=vec4(c*al*k,a*k*(.22+.20*h)); }` })); o.frustumCulled = false; o.visible = false; o.renderOrder = 6; return o;
}
// where the point and the back of the blade are for a shaft b and a face e, from the lower grip p
export const pointAt = (p, b, e, z, out) => out.copy(p).addScaledVector(b, TIP[0] * z).addScaledVector(e, TIP[1] * z), backAt = (p, b, e, z, out) => out.copy(p).addScaledVector(b, BACK[0] * z).addScaledVector(e, BACK[1] * z);

// The crescent out in the world: it opens with the blade and runs out as far as the scythe reaches. A flat sickle of light and, across it, a thin wall of it, so that it can be seen from its own plane too
const N = 56;
export class Crescents {
  constructor(scene, n = 5) {
    this.i = 0; const g = new T.BufferGeometry(), P = [], U = [], I = []; for (const wall of [0, 1]) for (let i = 0; i < N; i++) { const o = P.length / 3; P.push(0, 0, 0, 0, 0, 0); U.push(i / (N - 1), 0, wall, i / (N - 1), 1, wall); if (i < N - 1) I.push(o, o + 1, o + 2, o + 2, o + 1, o + 3); } g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('u', new T.Float32BufferAttribute(U, 3)); g.setIndex(I);
    this.p = Array.from({ length: n }, () => { const m = new T.Mesh(g, new T.ShaderMaterial({ ...PRE, uniforms: { t: clock, r: { value: 0 }, wide: { value: 1 }, w: { value: 1 }, k: { value: 0 }, go: { value: 0 }, sd: { value: 0 }, h: { value: 1 } }, // x: along the cut, -y: ahead
      vertexShader: `attribute vec3 u; varying vec3 v; uniform float r,wide,w; void main(){ v=u; float s=u.x*2.-1., a=s*wide, f=pow(max(0.,1.-s*s),.8), R=u.z<.5?r-w*f*(1.-u.y):r-.02, H=u.z<.5?0.:(u.y-.5)*w*.34*f; vec3 p=vec3(sin(a)*R,cos(a)*R,H); gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }`,
      fragmentShader: `varying vec3 v; uniform float t,k,go,sd,h; ${S3} void main(){ float x=v.x, on=smoothstep(go+.02,go-.10,x)*smoothstep(-.02,.12,x-(go-1.05)); float y=v.z<.5?v.y:1.-abs(v.y*2.-1.); float s=n3(vec3(sd,y*16.,x*2.)), l=n3(vec3(sd+3.,y*46.,x*3.)); float T=pow(y,1.7)*(1.05)+(s-.5)*.5*(1.-y); float tip=smoothstep(.0,.1,x)*smoothstep(1.,.9,x), a=smoothstep(.10,.75,T)*on*tip; vec3 c=soul(T*(.50+.35*h)+.35*smoothstep(.62,.9,l)*y)*(v.z<.5?1.:.9)+soul(1.1)*smoothstep(.90,1.,y)*.8; gl_FragColor=vec4(c*a*k,a*k*.30); }` })); m.frustumCulled = false; m.visible = false; m.renderOrder = 5; scene.add(m); return { m, t: 9, d: .3 }; });
  }
  warm(show) { show(this.p[0].m); }
  // o: where from; d: ahead; cut: the way the blade goes; reach: how far
  go(o, d, cut, reach, c, wide = 1.15) { const p = this.p[this.i = (this.i + 1) % this.p.length], x = cut.clone().addScaledVector(d, -cut.dot(d)).normalize(), z = v1.crossVectors(x, d).normalize().clone(); p.m.position.copy(o); p.m.quaternion.setFromRotationMatrix(m4.makeBasis(x, d, z)); p.t = 0; p.R = reach; p.c = c; p.d = .34 + .10 * c; const U = p.m.material.uniforms; U.sd.value = Math.random() * 40; U.wide.value = wide; U.h.value = .55 + .45 * c; p.m.visible = true; return p; }
  update(dt) { for (const p of this.p) if (p.t < 9) { p.t += dt; const u = p.t / p.d, U = p.m.material.uniforms; if (u >= 1) { p.t = 9; p.m.visible = false; continue; } U.r.value = p.R * (.30 + .70 * (1 - (1 - u) ** 2.4)); U.w.value = p.R * .34 * (1 - u * .72); U.go.value = Math.min(u * 2.6, 1) * 1.12; U.k.value = cl(u / .05, 0, 1) * (1 - u ** 1.8); } }
  clear() { for (const p of this.p) { p.t = 9; p.m.visible = false; } }
}

// One death sickle: a hooked blade with a ridge, thin as paper at the edge, that lights itself. Lies in its own xy plane, points anticlockwise
let geo = null;
export function sickleGeo() {
  if (geo) return geo; const P = [], K = [], I = [], n = 40; for (let i = 0; i <= n; i++) { const u = i / n, a = -2.15 + 3.9 * u, w = .46 * Math.sin(Math.PI * Math.min(1, .10 + u * .90)) ** .75 * (1 - .25 * u) + .004, Ro = 1 - .10 * u, Ri = Ro - w, ridge = Ri + w * .42, th = .075 * Math.min(1, w / .3); for (const [r, z, k] of [[Ro, 0, 0], [ridge, th, .5], [Ri, 0, 1], [ridge, -th, .5]]) { P.push(Math.cos(a) * r, Math.sin(a) * r, z); K.push(k, u); } if (i < n) for (let j = 0; j < 4; j++) { const A = i * 4 + j, B = i * 4 + (j + 1) % 4; I.push(A, B, A + 4, A + 4, B, B + 4); } }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('k', new T.Float32BufferAttribute(K, 2)); g.setIndex(I); const f = g.toNonIndexed(); f.computeVertexNormals(); return geo = f;
}
const sickMat = () => new T.ShaderMaterial({ side: T.DoubleSide, transparent: true, uniforms: { t: clock, k: { value: 1 }, sd: { value: 0 }, w: { value: 0 } }, vertexShader: 'attribute vec2 k; varying vec2 v; varying vec3 n,e; void main(){ v=k; vec4 p=modelViewMatrix*vec4(position,1.); n=normalize(normalMatrix*normal); e=-normalize(p.xyz); gl_Position=projectionMatrix*p; }',
  fragmentShader: `varying vec2 v; varying vec3 n,e; uniform float t,k,sd,w; ${S3} void main(){ if(k<.999&&n3(vec3(v*vec2(9.,34.),sd))*.8+.1>k) discard; float f=abs(dot(normalize(n),e)), rim=pow(1.-f,2.), in_=smoothstep(.45,1.,v.x), out_=smoothstep(.12,.0,v.x), vein=smoothstep(.06,.0,abs(n3(vec3(v.x*3.,v.y*11.-t*2.2,sd))-.5)); vec3 c=mix(vec3(.035,.008,.085),vec3(.16,.04,.36),f)+soul(.35+.5*vein)*vein*.55+soul(.40+.62*in_*in_)*in_*in_*1.05+soul(.55)*out_*.7+vec3(.40,.10,.95)*rim*.55+vec3(1.4,.9,1.8)*w; gl_FragColor=vec4(c,1.); }` });
// what its spinning leaves behind it in the plane: three combed streaks and a ring where the point runs
const discMat = () => new T.ShaderMaterial({ ...PRE, uniforms: { t: clock, k: { value: 1 }, a: { value: 0 }, sd: { value: 0 } }, vertexShader: 'varying vec2 u; void main(){ u=position.xy; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: `varying vec2 u; uniform float t,k,a,sd; ${S3} void main(){ float r=length(u); if(r>1.5) discard; float th=atan(u.y,u.x)-a, q=fract(-th/6.28318), s=n3(vec3(sd,r*26.,q*2.5)), m=smoothstep(.40,.62,r)*smoothstep(1.06,.94,r), tail=pow(1.-q,2.4); float I=m*tail*(.35+.9*s), ring=smoothstep(.05,.0,abs(r-.985))*pow(1.-q,1.2), halo=exp(-max(abs(r-.8)-.1,0.)*4.2)*smoothstep(1.5,1.1,r)*.26, eye=exp(-r*r*9.)*.35; vec3 c=soul(.26+I*.52)*I*.95+soul(.62)*ring*.6+soul(.36)*(halo+eye)*.8; float A=clamp(I*.42+ring*.15,0.,1.); gl_FragColor=vec4(c*k,A*k); }` });
export class Sickle { // the picture of one
  constructor(scene) { const g = this.g = new T.Group(), b = this.b = new T.Mesh(sickleGeo(), sickMat()), d = this.d = new T.Mesh(new T.PlaneGeometry(3, 3), discMat()); for (const o of [b, d]) { o.frustumCulled = false; g.add(o); } b.renderOrder = 3; d.renderOrder = 4; g.visible = false; scene.add(g); this.s = null; }
  // p: where, n: the axis it spins about, a: how far round, r: size, k: how much of it is there, w: a flash
  set(p, n, a, r, k, w, sd) { const g = this.g; g.visible = k > .01 && r > .01; if (!g.visible) return; g.position.copy(p); q1.setFromUnitVectors(v2.set(0, 0, 1), n); g.quaternion.copy(q1); g.scale.setScalar(r); this.b.rotation.z = a; const U = this.b.material.uniforms, D = this.d.material.uniforms; U.k.value = k; U.w.value = w; U.sd.value = D.sd.value = sd; D.a.value = a + 1.75; D.k.value = k * (1 + w); }
  hide() { this.g.visible = false; }
}
