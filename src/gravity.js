// What gravity looks like when a hammer bends it: the lamps and barrels of the head, the pull in front of its face, the wake of a swing, stones that forget to fall.
import * as T from 'three'; import { N3, clock } from './sun.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, m4 = new T.Matrix4(), q1 = new T.Quaternion(), v1 = V(), v2 = V(), v3 = V();
export const HEADZ = -.795, BLUE = V(.42, .62, 1.6); // the middle of the head in the model (shaft along -Z, striking face towards -Y, blade towards +Y); the light it throws
export const G3 = `${N3} vec3 grav(float t){ t=max(t,0.); return vec3(.10,.07,.62)*smoothstep(.02,.35,t)+vec3(.16,.50,1.25)*smoothstep(.25,.70,t)+vec3(1.05,1.15,1.0)*smoothstep(.62,1.15,t); }`; // from deep violet over blue to white
// The head: amber lamps that come on row by row as it charges, barrels that fill with blue, sparks of it creeping over the steel. uH: charge 0..1, uW: a surge, uR: how much of the hammer is there
export function charged(root, given) {
  const U = given || { uH: { value: 0 }, uR: { value: 1 }, uW: { value: 0 }, uT: clock }, M = new Map(); root.traverse(o => {
    if (!o.isMesh) return; const src = o.material; if (!M.has(src)) { const m = src.clone(), k = /glow/.test(src.name) ? '1.' : /hide|rubber|wire/.test(src.name) ? '-1.' : '0.'; M.set(src, m); m.customProgramCacheKey = () => 'ham' + k; if (k === '1.') { m.emissive?.set(0); }
      m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;');
        s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vO; uniform float uH,uR,uW,uT; ${G3}`).replace('#include <opaque_fragment>', `{ float s=(-vO.z+.25)/1.30, nn=n3(vO*42.)*.6+n3(vO*95.)*.4, cutd=uR*1.16-.08-s-(nn-.5)*.12; if(uR<.999&&cutd<0.) discard;
          float kind=${k}; if(kind>.5){ float barrel=step(abs(vO.x),.03)*step(vO.y,-.09), row=clamp(floor((-vO.z-.61)/.117),0.,2.), on=smoothstep(row*.30+.12,row*.30+.24,uH), head=step(.55,-vO.z), fl=.88+.12*sin(uT*31.+row*2.); vec3 amber=vec3(1.7,.72,.14)*(.55+head*on*1.9*fl)+vec3(.6,.5,.3)*uW, blue=grav(.42+.75*uH+.25*sin(uT*17.+row*1.7)*uH)*(.5+2.*uH)+vec3(1.2,1.5,2.)*uW; outgoingLight=mix(amber,blue,barrel*smoothstep(.02,.25,uH+uW)); }
          else { float near=smoothstep(.0,-.19,vO.y)*smoothstep(-.5,-.62,vO.z), v=n3(vO*19.+vec3(0.,uT*1.3,uT*.6)), w2=n3(vO*41.-vec3(uT*1.2,0.,uT*.7)), vein=smoothstep(.055,.0,abs(v-.5)), t2=uH*(near*.55+.45*vein*smoothstep(1.1-uH*1.1,1.4-uH*.9,.45+near*.7+w2*.4))+uW*(.35*near+.5*vein); float rim=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.5); outgoingLight+=grav(t2)*(kind<-.5?.12:.42)*(.5+.6*w2)+vec3(.20,.34,1.1)*rim*(uH*.35+uW*.5)*(kind<-.5?.3:1.); }
          if(uR<.999){ float g=smoothstep(.085,.0,cutd); outgoingLight=mix(outgoingLight,grav(.6+.6*g),g); } }\n#include <opaque_fragment>`); }; }
    o.material = M.get(src);
  }); return { U, mats: [...M.values()] };
}
const PRE = { transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor };
// The pull in front of the striking face: rings falling into a dark eye, dust drawn out to threads. Sits in the hammer's model space
export function pull() {
  const o = new T.Mesh(new T.PlaneGeometry(2, 2, 1, 1).rotateX(Math.PI / 2), new T.ShaderMaterial({ ...PRE, uniforms: { t: clock, k: { value: 0 }, w: { value: 0 } }, vertexShader: 'varying vec2 u; void main(){ u=position.xz; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec2 u; uniform float t,k,w; ${G3} void main(){ vec2 q=u*vec2(1.18,1.); float r=length(q); if(r>1.||k<.004) discard; float a=atan(q.y,q.x), sw=a+1.6/(r+.22)-t*3.2, f=fract(r*2.3+t*(1.4+1.6*k)), ring=smoothstep(.0,.10,f)*smoothstep(.34,.10,f), th=pow(1.-abs(2.*n3(vec3(sin(sw)*2.4,cos(sw)*2.4,r*1.5+t))-1.),6.), edge=smoothstep(1.,.55,r), eye=smoothstep(.30,.12,r); float I=(ring*.55+th*.75)*edge*(1.-eye)*(.35+.65*k); vec3 c=grav(.30+I*.75+w)*I+grav(.9)*smoothstep(.06,.0,abs(r-.29))*.55*k+vec3(.8,1.,1.5)*w*exp(-r*3.); gl_FragColor=vec4(c*k,(I*.35+eye*.42+w*.3*edge)*k); }` })); o.frustumCulled = false; o.renderOrder = 6; o.visible = false; o.position.set(0, -.212, HEADZ); o.scale.set(.30, 1, .34); return o;
}
// The wake: bent air behind the head. S pairs of points; u.x 0 at its old end, 1 at the hammer; u.y across, 1 at the far end of the head
export function wake(S) {
  const g = new T.BufferGeometry(), I = [], a = new Float32Array(S * 4); for (let i = 0; i < S; i++) { a.set([i / (S - 1), 0, i / (S - 1), 1], i * 4); if (i < S - 1) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3); } g.setAttribute('position', new T.BufferAttribute(new Float32Array(S * 6), 3).setUsage(T.DynamicDrawUsage)); g.setAttribute('u', new T.BufferAttribute(a, 2)); g.setIndex(I);
  const o = new T.Mesh(g, new T.ShaderMaterial({ ...PRE, uniforms: { t: clock, k: { value: 0 }, h: { value: 1 }, sd: { value: 0 }, age: { value: 0 } }, vertexShader: 'attribute vec2 u; varying vec2 v; void main(){ v=u; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec2 v; uniform float t,k,h,sd,age; ${G3} void main(){ float x=v.x,y=v.y, old=1.-x+age*1.2, s=n3(vec3(sd,y*30.,x*1.3)), l=n3(vec3(sd+7.,y*74.,x*2.+t)), n=n3(vec3(x*6.+sd,y*6.,t*3.)); float rim=smoothstep(0.,.08,y)*smoothstep(1.,.92,y), lead=smoothstep(.82,1.,x), e1=smoothstep(.10,.0,abs(y-.96)), e2=smoothstep(.08,.0,abs(y-.05)); float T=1.05-old*1.35+(s-.5)*.8*old+(n-.5)*.4; float a=smoothstep(.15,.75,T)*rim, line=smoothstep(.62,.9,l)*smoothstep(1.,.2,old); vec3 c=grav(T*(.30+.45*h)+line*.45)*(.35+.65*h)+vec3(.55,.62,.72)*(.10+.5*line)*(1.-.6*h); c+=grav(1.)*lead*(.35+.85*h)*(1.-age); c+=grav(.85)*(e1+.6*e2)*smoothstep(1.,.3,old)*(.3+.7*h); gl_FragColor=vec4(c*max(a,(e1+e2)*.7*smoothstep(1.,.3,old))*k*.85,a*k*(.16+.24*h)); }` })); o.frustumCulled = false; o.visible = false; o.renderOrder = 6; return o;
}
// Stones and grit that lift off and circle the head for as long as it is charged
export class Stones {
  constructor(scene, n = 16, size = 1) {
    this.n = n; this.z = size; const g = new T.IcosahedronGeometry(1, 0), P = g.attributes.position; for (let i = 0; i < P.count; i++) { const h = Math.sin(P.getX(i) * 12.9 + P.getY(i) * 78.2 + P.getZ(i) * 37.7) * .22; P.setXYZ(i, P.getX(i) * (1 + h), P.getY(i) * (.78 + h), P.getZ(i) * (1 - h * .6)); } g.computeVertexNormals();
    this.m = new T.InstancedMesh(g, new T.MeshStandardMaterial({ color: 0x747c86, roughness: .92, flatShading: true, emissive: 0x2a4cff, emissiveIntensity: 0 }), n); this.m.frustumCulled = false; this.m.visible = false; scene.add(this.m); this.k = 0;
    this.s = Array.from({ length: n }, (_, i) => ({ a: i * 2.4 + Math.random(), w: (i % 5 === 4 ? -1 : 1) * (1.1 + Math.random() * 1.5), r: .25 + Math.random() * .17, y: (Math.random() - .5) * .40, z: .006 + .013 * Math.random() ** 2, ax: V(Math.random() - .5, Math.random() - .5, Math.random() - .5).normalize(), on: (i + 1) / (n + 1), p: V(), v: V(), q: 0, free: 9, tilt: (Math.random() - .5) * .9 }));
  }
  // c: charge; at: the middle of the head; up: the shaft; loose: the blow has started, everything flies off along dir
  update(dt, c, at, up, live, dir) {
    let any = false; const x = v2.set(0, 0, 1).addScaledVector(up, -up.z).normalize(), y = v3.crossVectors(up, x); this.t = (this.t || 0) + dt; this.m.material.emissiveIntensity = .25 * c;
    this.s.forEach((s, i) => {
      let z = 0; if (live) { s.k = (s.k || 0) + ((c > s.on * .92 ? 1 : 0) - (s.k || 0)) * (1 - Math.exp(-6 * dt)); s.a += s.w * dt * (1 + 1.8 * c); const r = s.r * this.z * (1.75 - .75 * s.k), a = s.a, l = s.y * this.z + Math.sin(a + s.tilt * 5) * s.tilt * .16 * this.z; v1.copy(at).addScaledVector(x, Math.cos(a) * r).addScaledVector(y, Math.sin(a) * r).addScaledVector(up, l); v1.y -= (1 - s.k) ** 2 * .7 * this.z; s.v.copy(v1).sub(s.p).divideScalar(Math.max(dt, .002)).clampLength(0, 3 * this.z); s.p.copy(v1); s.free = 0; z = s.z * s.k; }
      else if (s.free < .5 && s.k > .05) { if (!s.free) s.v.multiplyScalar(.4).addScaledVector(dir || up, (1.5 + 2.5 * Math.random()) * this.z); s.free += dt; s.v.y -= 7 * this.z * dt; s.p.addScaledVector(s.v, dt); z = s.z * s.k * (1 - (s.free / .5) ** 3); } else s.k = 0;
      if (z > 2e-4) any = true; s.q += dt * (1.5 + 3 * c); this.m.setMatrixAt(i, m4.compose(s.p, q1.setFromAxisAngle(s.ax, s.q + i), v1.setScalar(Math.max(z * this.z, 1e-6))));
    }); this.m.visible = any; if (any) this.m.instanceMatrix.needsUpdate = true;
  }
  hide() { this.m.visible = false; for (const s of this.s) { s.k = 0; s.free = 9; } }
}
