// The little sun and everything it sets alight: the ball itself, the heat that creeps through the axe, and the fire on its edge.
import * as T from 'three';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z);
export const clock = { value: 0 }; // one clock for everything that burns
export const FIRE = new T.Vector3(1.5, .72, .20); // the light it throws on the map
export const N3 = `float h3(vec3 p){ p=fract(p*vec3(.1031,.1030,.0973)); p+=dot(p,p.yxz+33.33); return fract((p.x+p.y)*p.z); } float n3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
vec3 burn(float t){ t=max(t,0.); return vec3(1.9,.24,.02)*smoothstep(.12,.55,t)+vec3(.9,.85,.10)*smoothstep(.42,.85,t)+vec3(.5,1.1,1.5)*smoothstep(.80,1.25,t); }`; // burn: how metal glows, from dull red to white
const SPAN = 3.6;
// A ball of fire that faces you: boiling grains and dark spots, tongues round the rim, long rays. k: how much there is of it, w: how white hot
export function sunMat() {
  return new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { t: clock, k: { value: 1 }, w: { value: 0 }, sd: { value: Math.random() * 20 }, r: { value: 1 } },
    vertexShader: `varying vec2 u; varying vec3 ex,ey,ez; uniform float r; void main(){ ex=vec3(viewMatrix[0][0],viewMatrix[1][0],viewMatrix[2][0]); ey=vec3(viewMatrix[0][1],viewMatrix[1][1],viewMatrix[2][1]); ez=vec3(viewMatrix[0][2],viewMatrix[1][2],viewMatrix[2][2]); u=position.xy*${SPAN.toFixed(1)}; vec4 A=viewMatrix*vec4(modelMatrix[3].xyz,1.); A.xy+=u*r; A.z+=r*.8; gl_Position=projectionMatrix*A; }`,
    fragmentShader: `varying vec2 u; varying vec3 ex,ey,ez; uniform float t,k,w,sd; ${N3}
    void main(){ float r=length(u); if(r>${SPAN.toFixed(1)}||k<=.003) discard; vec2 d=u/max(r,.001); vec3 c=vec3(0.); float body=smoothstep(1.,.955,r);
      if(r<1.){ vec3 n=vec3(u,sqrt(1.-r*r)), o=ex*n.x+ey*n.y+ez*n.z; float a=t*.55+sd; o.xz=mat2(cos(a),-sin(a),sin(a),cos(a))*o.xz; vec3 q=o*2.6+sd; q+=.55*vec3(n3(q*1.3+t*.8),n3(q*1.3+7.-t*.7),n3(q*1.3+19.+t*.6)); float g=n3(q*1.7+t*.35), h=n3(q*4.6-t*.9), f=1.-abs(2.*g-1.), s=1.-abs(2.*h-1.), T=.42+.40*pow(f,3.)+.26*s*s-.34*smoothstep(.36,.12,g)+.32*w; float mu=n.z; T*=.62+.46*mu; c=burn(T*.80)*(.40+.45*w)+vec3(1.5,.42,.06)*pow(1.-mu,2.2)*.65; }
      float e=max(r-1.,0.), l=n3(vec3(d*2.1+sd,e*1.5-t*1.7)), m=n3(vec3(d*5.3+sd,e*3.1-t*2.9)), T2=(l*.72+m*.42)-e*(1.15-.35*w)-.10; float fl=smoothstep(.0,.42,T2)*(1.-body); // tongues
      float ra=n3(vec3(d*3.4+sd*2.,t*.35)), rb=n3(vec3(d*9.+sd,t*.6+4.)), rays=pow(ra*.65+rb*.45,3.2)*exp(-e*1.15)*1.5; float edge=smoothstep(${SPAN.toFixed(1)},1.6,r); vec3 co=burn(.30+T2*1.05)*fl*.60+vec3(1.55,.52,.09)*(exp(-e*2.6)*.42+rays*edge*(.5+.6*w)+exp(-e*.95)*.10)*(1.-body);
      gl_FragColor=vec4((c*body+co*edge)*k,(body*.98+fl*.5*(1.-body)*edge)*min(k,1.)); }` });
}
export const quad = new T.PlaneGeometry(2, 2);
export const sunMesh = () => { const m = new T.Mesh(quad, sunMat()); m.frustumCulled = false; m.renderOrder = 7; m.visible = false; m.set = (p, r, k = 1, w = 0) => { m.visible = k > .003 && r > 1e-4; m.position.copy(p); m.material.uniforms.r.value = r; m.material.uniforms.k.value = k; m.material.uniforms.w.value = w; return m; }; return m; };

// ── the axe: tip along -Z, blade towards -Y. H: heat, R: how much of it is there (it burns itself into being from the pommel up)
export const HUBZ = -.868, TIPZ = -1.110, EDGE = .292; // where the hub and the tip are, and how far the edge is from the hub
export function heat(root, given) {
  const U = given || { uH: { value: 0 }, uR: { value: 1 }, uW: { value: 0 }, uT: clock }, M = new Map(); root.traverse(o => {
    if (!o.isMesh) return; const src = o.material; if (!M.has(src)) { const m = src.clone(), steel = /steel|edge/.test(src.name) ? '1.' : /blue/.test(src.name) ? '-1.' : '0.'; M.set(src, m); m.side = T.DoubleSide; m.customProgramCacheKey = () => 'axe' + steel;
      m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position;');
        s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vO; uniform float uH,uR,uW,uT; ${N3}`).replace('#include <opaque_fragment>', `{ float s=(-vO.z+.17)/1.30, fr=uR*1.16-.08, nn=n3(vO*42.)*.6+n3(vO*95.)*.4, cutd=fr-s-(nn-.5)*.12; if(uR<.999&&cutd<0.) discard; // still missing
          float d=length(vec2(vO.y,vO.z-(${HUBZ})))/${EDGE}, st=${steel}, bl=smoothstep(-.02,-.09,vO.y)*step(vO.z,-.55), up=clamp((-vO.z)/.87,0.,1.), v=n3(vO*vec3(20.,20.,20.)+vec3(0.,uT*1.1,uT*.5)), w2=n3(vO*47.-uT*vec3(0.,1.6,.7)), vein=smoothstep(.12,.0,abs(v-.5));
          float T=st>.5 ? uH*(.30+.85*smoothstep(.35,1.02,d))+(v-.5)*.30*uH : st>-.5 ? uH*(.10+.42*bl+.55*vein*smoothstep(1.15-uH*1.25,1.35-uH*.9,up+.35*bl))+(w2-.5)*.12*uH : 0.; T+=uW*(st>-.5?.7*smoothstep(.5,1.,up):0.);
          float rim=pow(1.-abs(dot(normalize(vViewPosition),normal)),2.); outgoingLight*=1.-.45*smoothstep(.35,.9,T); outgoingLight+=burn(T*.82)*(.34+.30*w2)+vec3(1.4,.50,.08)*rim*uH*.22*(st>-.5?1.:.4);
          if(uR<.999){ float g=smoothstep(.085,.0,cutd); outgoingLight=mix(outgoingLight,burn(.55+.8*g),g); } }\n#include <opaque_fragment>`); }; }
    o.material = M.get(src);
  }); return { U, mats: [...M.values()] };
}
// flames that lick off the crescent: two sheets that lean apart, drawn in the axe's own space. lean: which way the air drags them
export function blaze() {
  const n = 40, m = 6, P = [], K = [], I = [], R1 = .257, D1 = .0347; let b = 0; for (const s of [-1, 1]) { for (let i = 0; i <= n; i++) for (let j = 0; j <= m; j++) { const a = (i / n * 2 - 1) * 1.40, v = j / m, r = R1 * (.86 + v * .66), side = s * (.004 + .035 * v); P.push(side, -(D1 + Math.cos(a) * r), HUBZ + Math.sin(a) * r); K.push(i / n * 2 - 1, v, s); } for (let i = 0; i < n; i++) for (let j = 0; j < m; j++) { const q = b + i * (m + 1) + j; I.push(q, q + 1, q + m + 1, q + m + 1, q + 1, q + m + 2); } b = P.length / 3; }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('k', new T.Float32BufferAttribute(K, 3)); g.setIndex(I);
  const o = new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { t: clock, h: { value: 0 }, lean: { value: V() }, sd: { value: Math.random() * 9 } },
    vertexShader: 'attribute vec3 k; varying vec3 v; uniform vec3 lean; void main(){ v=k; gl_Position=projectionMatrix*modelViewMatrix*vec4(position+lean*k.y*k.y,1.); }',
    fragmentShader: `varying vec3 v; uniform float t,h,sd; ${N3} void main(){ float y=v.y, x=v.x*7.+sd, up=t*(2.6+h*1.8); float a=n3(vec3(x+n3(vec3(x*.7,y*3.-up,v.z))*1.1,y*2.6-up,t*.6+v.z*5.)), b=n3(vec3(x*2.7,y*5.5-up*1.8,t*.9+v.z*9.)); float T=(a*.85+b*.40)*(1.-.18*abs(v.x))-(y*1.12)-(.62-.60*h); float e=smoothstep(0.,.16,T)*smoothstep(0.,.10,y)*smoothstep(1.,.86,abs(v.x)); if(e<.004) discard; gl_FragColor=vec4(burn(.28+T*1.35+.12*h)*e*.34,e*.30); }` })); o.frustumCulled = false; o.renderOrder = 6; o.visible = false; return o;
}
// The wake of fire a swing leaves: a band of S pairs of points. u.x: 0 at its old end, 1 at the blade; u.y: across, 1 = the outer rim
export function band(S) {
  const g = new T.BufferGeometry(), I = [], a = new Float32Array(S * 4); for (let i = 0; i < S; i++) { a.set([i / (S - 1), 0, i / (S - 1), 1], i * 4); if (i < S - 1) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3); } g.setAttribute('position', new T.BufferAttribute(new Float32Array(S * 6), 3).setUsage(T.DynamicDrawUsage)); g.setAttribute('u', new T.BufferAttribute(a, 2)); g.setIndex(I);
  const o = new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { t: clock, k: { value: 0 }, h: { value: 1 }, sd: { value: 0 }, age: { value: 0 } }, vertexShader: 'attribute vec2 u; varying vec2 v; void main(){ v=u; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec2 v; uniform float t,k,h,sd,age; ${N3} void main(){ float x=v.x, y=v.y, n=n3(vec3(x*5.+sd,y*7.,t*3.)), m=n3(vec3(x*13.-t*5.,y*19.+sd,t*4.)), s=n3(vec3(sd,y*34.,x*1.6)); float old=1.-x+age*1.3; float T=1.12-old*1.25+(n-.5)*.75+(m-.5)*.45+(s-.5)*.55*old; float rim=smoothstep(.0,.10,y)*(smoothstep(1.,.93,y)), lead=smoothstep(.80,1.,x), edge=smoothstep(.80,.97,y)*rim; T-=.30*(1.-smoothstep(0.,.5,y)); float a=smoothstep(.18,.62,T)*rim; vec3 c=burn(T*(.45+.62*h)+edge*.25*(1.-old)); c=mix(vec3(.75,.80,.88)*(.25+.75*s)*smoothstep(.3,.9,T),c,smoothstep(.0,.45,h)); c+=vec3(2.,1.75,1.2)*lead*rim*(.35+.65*h)*(1.-age); gl_FragColor=vec4(c*a*k*.8,a*k*(.18+.42*h)); }` })); o.frustumCulled = false; o.visible = false; o.renderOrder = 6; return o;
}
