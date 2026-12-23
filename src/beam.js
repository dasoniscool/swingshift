// What the Buster Sword and its Blade Beam look like: the scratched steel and the two materia, the light that runs up the blade, the pale wake of a swing, and the green (or, at the end of a duel, blue) crescent itself.
import * as T from 'three'; import { N3, clock } from './sun.js'; import { ROOT } from './cleave.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, m4 = new T.Matrix4(), v1 = V(), v2 = V(), UP = V(0, 1, 0);
const PRE = { transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor };
// inner fade, body, halo, light in the world
export const GREEN = { a: [1.0, 1.0, .50], b: [.42, .98, .03], c: [.004, .30, .010], h: [.05, .95, .03], l: V(.35, 1.5, .25), hex: 0x4dff3a, blade: [.45, 1.5, 1.35] };
export const BLUE = { a: [.62, .95, 1.0], b: [.06, .60, 1.0], c: [.004, .055, .50], h: [.03, .36, 1.3], l: V(.25, .70, 1.7), hex: 0x3f9dff, blade: [.40, .95, 1.9] };

// uG: how much light there is in the blade 0..1, uC its colour, uW a flash, uM: the materia wake up
export function honed(root, given) {
  const U = given || { uG: { value: 0 }, uW: { value: 0 }, uM: { value: 0 }, uC: { value: V(...GREEN.blade) }, uT: clock }, M = new Map(); root.traverse(o => {
    if (!o.isMesh) return; const src = o.material; if (!M.has(src)) { const m = src.clone(), n = src.name || '', k = /glow/.test(n) ? 3 : /wrap/.test(n) ? 2 : /busblade|busedge/.test(n) ? 1 : 0; M.set(src, m); if (k === 3) { m.emissive?.set(0); m.metalness = 0; m.roughness = .06; } m.customProgramCacheKey = () => 'bus' + k;
      m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO,vN0;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position; vN0=normal;');
        s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vO,vN0; uniform float uG,uW,uM,uT; uniform vec3 uC; ${N3}
          // long thin scratches: a, how many side by side; b, how long
          float scr(vec2 p,float an,float a,float b,float sd,float th){ float c=cos(an),s=sin(an); vec2 q=vec2(c*p.x+s*p.y,-s*p.x+c*p.y); float w=fwidth(q.y*a); return smoothstep(th,th+.10,n3(vec3(q.x*b,q.y*a,sd)))*smoothstep(1.6,.5,w); }`)
          .replace('#include <color_fragment>', `#include <color_fragment>\nfloat bR=0.; { vec2 p=vec2(-vO.z,vO.y); float up=abs(vN0.x);
          ${k === 3 ? 'vec3 q=vO*vec3(.5,1.,1.)*95.; vec3 ew=normalize(vViewPosition); float f=clamp(dot(normalize(vNormal),ew),0.,1.); float sw=n3(q*1.2+vec3(uT*.25,-uT*.2,uT*.15)+n3(q*.8+uT*.1)*2.2), cr=smoothstep(.10,.0,abs(sw-.5)); vec3 C=diffuseColor.rgb; diffuseColor.rgb=C*(.10+.34*sw)+C*C*.5*pow(f,3.); bR=0.;'
            : k === 2 ? 'float n=n3(vec3(vO*210.)), g=n3(vec3(vO.xy*60.,vO.z*18.)); diffuseColor.rgb*=.62+.5*n+.30*(g-.5); bR=.12*(n-.5)-.10*smoothstep(.6,.9,g);'
            : `float big=n3(vec3(p*9.,3.))*.6+n3(vec3(p*27.,8.))*.4, fine=n3(vec3(p*260.,1.)); float br=${k === 1 ? 'n3(vec3(p.x*620.,p.y*9.,2.))' : 'n3(vec3(p.x*7.,p.y*520.,2.))'}, bw=smoothstep(1.4,.4,fwidth(${k === 1 ? 'p.x*620.' : 'p.y*520.'})); float s=(scr(p,.35,190.,5.,1.,.78)+scr(p,-.62,150.,7.,4.,.80)*.8+scr(p,1.25,170.,9.,7.,.80)*.6+scr(p,.05,90.,3.,9.,.82))*up; float pit=smoothstep(.76,.84,n3(vec3(p*88.,5.)))*smoothstep(.45,.7,big);
              vec3 c=diffuseColor.rgb; c*=.80+.34*big+(br-.5)*${k === 1 ? '.16' : '.22'}*bw+(fine-.5)*.08; c=mix(c,c*vec3(1.05,.98,.88),smoothstep(.5,.75,big)*.7); c*=1.-.42*pit; c+=vec3(${k === 1 ? '.16' : '.17,.17,.165'})*s*.75; diffuseColor.rgb=c; bR=(big-.5)*.26+(br-.5)*.16*bw+pit*.25-s*.16;`} }`)
          .replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\nroughnessFactor=clamp(roughnessFactor+bR,.05,1.);')
          .replace('#include <opaque_fragment>', `{ float L=(-vO.z-${ROOT.toFixed(3)})/1.42; float blade=smoothstep(-.01,.05,L); vec3 ew=normalize(vViewPosition); float f=clamp(dot(normalize(normal),ew),0.,1.);
          ${k === 3 ? 'vec3 C=diffuse; vec3 q=vO*vec3(.5,1.,1.)*95.; float sw=n3(q*1.2+vec3(uT*.25,-uT*.2,uT*.15)+n3(q*.8+uT*.1)*2.2), cr=smoothstep(.09,.0,abs(sw-.5)); float deep=pow(f,2.); outgoingLight+=C*C*(.10+.75*deep*sw+.55*cr*deep)*(1.+1.6*uM+2.*uG)+C*pow(1.-f,3.)*.55+mix(C,vec3(1.),.5)*pow(deep,26.)*.35*(1.+2.*uM);'
            : k === 2 ? '' : `float run=smoothstep(L-.10,L+.04,uG*1.25), fl=.90+.10*sin(uT*31.+L*8.), str=n3(vec3(vO.y*46.,L*2.2-uT*3.,4.)); float g=blade*run*uG; vec3 lit=uC*(.42+.50*L+.45*str)*fl+vec3(1.)*smoothstep(.35,1.,L)*.75; outgoingLight=mix(outgoingLight,lit+outgoingLight*.5,g*${k === 1 ? '.97' : '.90'}); outgoingLight+=uC*pow(1.-f,2.2)*g*.8+uC*uW*blade*(.35+.6*str);`} }\n#include <opaque_fragment>`); }; }
    o.material = M.get(src);
  }); return { U, mats: [...M.values()] };
}
// The wake of the blade: broad, pale, combed along the way it went. u.x 0 at its old end, 1 at the blade; u.y 0 at the point, 1 near the guard
export function wake(S) {
  const g = new T.BufferGeometry(), I = [], a = new Float32Array(S * 4); for (let i = 0; i < S; i++) { a.set([i / (S - 1), 0, i / (S - 1), 1], i * 4); if (i < S - 1) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3); } g.setAttribute('position', new T.BufferAttribute(new Float32Array(S * 6), 3).setUsage(T.DynamicDrawUsage)); g.setAttribute('u', new T.BufferAttribute(a, 2)); g.setIndex(I);
  const o = new T.Mesh(g, new T.ShaderMaterial({ ...PRE, uniforms: { t: clock, k: { value: 0 }, sd: { value: 0 }, age: { value: 0 }, g: { value: 0 }, c: { value: V(...GREEN.blade) } }, vertexShader: 'attribute vec2 u; varying vec2 v; void main(){ v=u; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: `varying vec2 v; uniform float t,k,sd,age,g; uniform vec3 c; ${N3} void main(){ float x=v.x,y=v.y,old=1.-x+age*1.1, s=n3(vec3(sd,y*15.,x*.8)), l=n3(vec3(sd+5.,y*52.,x*1.3)), f=n3(vec3(sd+9.,y*130.,x*2.)); float rim=smoothstep(0.,.025,y)*smoothstep(1.,.70,y), body=smoothstep(.05,.95,1.12-old*1.3+(s-.5)*1.1*old), edge=smoothstep(.10,.015,y)*smoothstep(1.,.15,old), line=smoothstep(.58,.90,l)*smoothstep(1.05,.2,old), lead=smoothstep(.80,1.,x)*(1.-age);
      vec3 pale=mix(vec3(.78,.90,1.),c,g*.85); float A=rim*body*(.34+.34*(1.-y)); vec3 C=pale*(A*.95+line*rim*.32*(.6+.8*f)+edge*1.6+lead*rim*.5)+vec3(1.)*edge*.7; C*=1.+1.2*g; gl_FragColor=vec4(C*k,clamp(A+edge*.7+line*rim*.12,0.,.85)*k); }` })); o.frustumCulled = false; o.visible = false; o.renderOrder = 6; return o;
}

// ── the Blade Beam
// A blade of light that stands upright and flies edge first. Seen from the side it is the crescent; because its two flanks part behind the edge like water behind a bow, whoever throws it sees it too.
// In its own frame: y up, x to the side, -z ahead. d: metres behind the leading edge.
export const SLASH = { r: 1.95, a: 1.18, long: 3.1, h: 1.80 }; // radius and half angle of the edge, how far its tail reaches back, half its height
const NU = 60, ND = 46; let geo = null;
function sheet() { if (geo) return geo; const P = [], K = [], I = []; for (const s of [-1, 1]) for (let i = 0; i <= NU; i++) for (let j = 0; j <= ND; j++) { const o = P.length / 3, u = i / NU, q = j / ND, a = (u * 2 - 1) * SLASH.a * 1.10, d = -.30 + (SLASH.long + .30) * q ** 1.5; P.push(0, Math.sin(cl(a, -1.5, 1.5)) * SLASH.r, (1 - Math.cos(a)) * SLASH.r); K.push(a / SLASH.a, d, s); if (i < NU && j < ND) I.push(o, o + 1, o + ND + 1, o + ND + 1, o + 1, o + ND + 2); }
  const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(P, 3)); g.setAttribute('k', new T.Float32BufferAttribute(K, 3)); g.setIndex(I); return geo = g; }
export function slashMat() {
  const G = GREEN; return new T.ShaderMaterial({ ...PRE, uniforms: { t: clock, k: { value: 1 }, go: { value: 1 }, sd: { value: 0 }, cut: { value: 0 }, A: { value: V(...G.a) }, B: { value: V(...G.b) }, C: { value: V(...G.c) }, H: { value: V(...G.h) } },
    vertexShader: `attribute vec3 k; varying vec3 q; varying float y; uniform float go; void main(){ q=k; float d=k.y; vec3 p=position; y=p.y; float dd=d>0.?d*(.25+.75*go):d; p.z+=dd; float e=max(d,0.), cap=max(0.,1.-k.x*k.x); p.x=k.z*.33*(1.-exp(-e*1.15))*(.35+.65*sqrt(cap))*(.6+.4*go); gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); }`,
    fragmentShader: `varying vec3 q; varying float y; uniform float t,k,go,sd,cut; uniform vec3 A,B,C,H; ${N3}
      float n2(float a,float b){ return n3(vec3(a,b,sd)); }
      // the torn line that chases the edge: long slopes and short teeth, never the same twice
      float jag(float v,float s){ float T=floor(t*13.+s*3.)*.37; return (n2(v*1.5+s,T*.35)-.5)*.80+(n2(v*4.2+s*3.,T*.7)-.5)*.34+(abs(fract(v*1.7+n2(v*1.2,s)*1.6+T*.21)-.5)-.25)*.30+(n2(v*15.,T*2.+s)-.5)*.07; }
      void main(){ float a=q.x, d=q.y, m=max(0.,1.-a*a), s=sqrt(m), on=step(abs(a),1.); float fl=.94+.06*sin(t*47.+sd);
        // the bright crescent
        float w=.66*pow(m,.80), thick=max(w,.004), u=d/thick; float st=n2(y*7.,d*.35-t*1.1), st2=n2(y*24.,d*.55-t*2.2), st3=n2(y*70.,d*.8-t*3.);
        float rag=w+(.18+1.02*m)*(.70+.62*st*st+.42*(st2-.40)+.16*(st3-.5))*s; // where the dark body ends in rags
        float front=smoothstep(-.012,.012,d)*on; float white=front*smoothstep(1.02,.62,u+(st2-.5)*.10*u); float cream=front*smoothstep(1.35,.72,u), lime=front*smoothstep(1.60+.45*st,.95,u);
        float body=front*smoothstep(rag,rag-.26-.34*st,d)*smoothstep(0.,.12,s); float comb=.50+.62*st2+.34*(st3-.5);
        vec3 c=vec3(0.); float al=0.;
        c=C*comb*(1.05+.5*st); al=body*.97; c*=body; 
        c=mix(c,B,lime*lime*(.45+.55*st2)*body); c=mix(c,A*1.02,cream*.95*s); c=mix(c,vec3(1.0,1.04,1.18),white); c+=vec3(.55)*front*smoothstep(.05,.0,d)*s; al=max(al,max(white,cream*.95*s));
        // light in the air ahead of it and round it
        float hal=exp(-max(-d,0.)*17.)*step(d,.0)*sqrt(max(0.,1.-a*a*.86)); c+=(H*.55+B*.35)*hal; al=max(al,hal*.35); c+=H*.42*smoothstep(.45,.0,abs(d-rag))*body*st2;
        // two torn lines behind it, each with light bleeding away backwards from its teeth
        for(int i=0;i<2;i++){ float fi=float(i), off=(fi<.5?1.72:2.42)*(.34+.66*m)+.05, R=fi<.5?.93:.72; float v=y/1.8, far=smoothstep(3.05,1.7,d); if(abs(v)>R) continue; float s0=sd+fi*7.3, j=jag(y,s0)*(.55+.45*m), g=(jag(y+.02,s0)-jag(y-.02,s0))/.04*.6; float e=(d-off-j), D=abs(e)/sqrt(1.+g*g), px=fwidth(d)*.6, tp=smoothstep(R,R*.62,abs(v)), str=(fi<.5?1.:.62)*tp; float core=smoothstep(.012+.020*str*str+px,.003,D)*smoothstep(.02,.35,str), near=exp(-D*30.)*str, glow=exp(-D*9.)*str, bleed=step(0.,e)*exp(-e*(1.5+2.6*st))*(.30+.70*smoothstep(.30,.80,n2(y*17.,d*.35-t*2.6+fi*4.)))*str*far, fill=step(0.,e)*exp(-e*1.7)*str*far;
          float gl2=max(glow*.80,bleed*.55); c=mix(c,H*vec3(1.,.95,2.),gl2); c=mix(c,C*vec3(1.,.6,3.),fill*.55*(1.-body)*(1.-gl2)); al=max(al,max(core,max(gl2,fill*.62*(1.-body)))); c=mix(c,mix(H,B,.55)*1.05,near*.9); al=max(al,near*.9); c=mix(c,mix(A,vec3(1.),.6)*1.05,core); }
        // it dies from the back to the front and from the tips inwards
        float hold=cut<=0.?1.:smoothstep(0.,.18,(1.-cut)*1.25-.35*abs(a)-.30*d*.5+(st2-.5)*.45); float f=k*fl*hold; gl_FragColor=vec4(c*f,clamp(al,0.,1.)*f); }` });
}
export function tintSlash(m, P) { const U = m.uniforms; U.A.value.set(...P.a); U.B.value.set(...P.b); U.C.value.set(...P.c); U.H.value.set(...P.h); }
export class Slashes { // the pictures of them; who flies where is the business of buster.js
  constructor(scene, n = 6) { this.p = Array.from({ length: n }, () => { const m = new T.Mesh(sheet(), slashMat()); m.frustumCulled = false; m.visible = false; m.renderOrder = 5; scene.add(m); return { m, s: null }; }); }
  warm(show) { show(this.p[0].m); }
  take(s, pal = GREEN) { const v = this.p.find(p => !p.s) || this.p.reduce((a, b) => a.s.t > b.s.t ? a : b); if (v.s) v.s.v = null; v.s = s; tintSlash(v.m.material, pal); v.m.material.uniforms.sd.value = (s.sd || 0) % 50; return v; }
  // p: the middle of its edge, d: where it flies, up: which way it stands, z: size, go: how much of its tail has grown, k: brightness, cut: how far gone
  set(v, p, d, up, z, go, k, cut) { const m = v.m; m.visible = k > .004 && z > .01; if (!m.visible) return; const b = v1.copy(d).negate(), x = v2.crossVectors(up, b).normalize(), y = V().crossVectors(b, x); m.position.copy(p); m.quaternion.setFromRotationMatrix(m4.makeBasis(x, y, b)); m.scale.setScalar(z); const U = m.material.uniforms; U.go.value = go; U.k.value = k; U.cut.value = cut; }
  free(v) { if (!v) return; v.s = null; v.m.visible = false; }
  clear() { for (const p of this.p) this.free(p); }
}
export { UP };
