// What the Star Shield is made of: metal turned on a lathe. Every ring has hundreds of fine grooves, so the light stands on it like the hands of a clock and wanders when it moves; and it has seen some fights.
import * as T from 'three'; import { N3 } from './sun.js';
const KIND = [[/dskred|dskblue/, 1], [/dsksilver|dskrim/, 2], [/dskstar/, 3], [/dskback|dskrail|dskedge/, 4], [/dskhide|dskworn|dskgrip/, 5]];
export const RIM = .365; // metres from the middle to the edge
// uE: how awake it is while it is held up as a guard 0..1, uH: a hit, spreading from uP (in its own frame) over uA seconds
export function spun(root, given) {
  const U = given || { uE: { value: 0 }, uA: { value: 9 }, uP: { value: new T.Vector3() }, uC: { value: new T.Color(.55, .85, 1.6) } }, M = new Map(); root.traverse(o => {
    if (!o.isMesh || !/^dsk/.test(o.material.name || '')) return; const src = o.material; if (!M.has(src)) {
      const m = src.clone(), k = KIND.find(([r]) => r.test(src.name))?.[1] || 0; M.set(src, m); if (k === 1) m.envMapIntensity = 1.25; if (/dskrail/.test(src.name)) { m.color.multiplyScalar(.30); m.roughness = .46; } /* or nobody can tell the bars from the plate behind them */ m.customProgramCacheKey = () => 'dsk' + k; m.onBeforeCompile = s => {
        Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vO,vRa;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvO=position; vRa=normalMatrix*vec3(position.xy/max(length(position.xy),1e-4),0.);');
        s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vO,vRa; uniform float uE,uA; uniform vec3 uP,uC; ${N3}
          float h1(float n){ return fract(sin(n*91.7)*4375.5); } float gr(float x){ float i=floor(x),f=fract(x); return mix(h1(i),h1(i+1.),f*f*(3.-2.*f)); }
          float scr(vec2 p,float an,float a,float b,float sd,float th){ float c=cos(an),s=sin(an); vec2 q=vec2(c*p.x+s*p.y,-s*p.x+c*p.y); float w=fwidth(q.y*a); return smoothstep(th,th+.10,n3(vec3(q.x*b,q.y*a,sd)))*smoothstep(1.6,.5,w); }
          float worn(){ float a=scr(vO.xy,.62,150.,5.,1.,.80)+scr(vO.xy,-.95,120.,4.,7.,.82)+scr(vO.xy,1.9,190.,7.,3.,.83)*.7; float r=length(vO.xy),e=smoothstep(.352,.3625,r)*smoothstep(.34,.62,n3(vec3(vO.xy*46.,2.))); float chip=smoothstep(.735,.77,n3(vec3(vO.xy*31.,9.)))*smoothstep(.5,.75,n3(vec3(vO.xy*8.,4.))); return clamp(max(a*.85,max(e,chip*.9)),0.,1.); }`)
          .replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
            float rr=length(vO.xy); ${k === 5 ? 'float lh=n3(vO*vec3(260.,260.,260.)); diffuseColor.rgb*=.72+.55*n3(vO*vec3(38.,70.,38.)); roughnessFactor=clamp(roughnessFactor+(lh-.5)*.25,.3,1.);' : `float wr=${k === 4 ? 'worn()*.45' : 'worn()'}; ${k === 1 ? 'diffuseColor.rgb=mix(diffuseColor.rgb,vec3(.52,.54,.57),wr*.82);' : 'diffuseColor.rgb*=1.-.30*wr;'} diffuseColor.rgb*=.90+.16*gr(rr*430.); roughnessFactor=clamp(roughnessFactor+wr*.12+(n3(vec3(vO.xy*9.,1.))-.5)*.10,.18,1.);`}`)
          .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
            ${k === 5 ? 'normal=normalize(normal+(vec3(n3(vO*240.),n3(vO*240.+7.),n3(vO*240.+13.))-.5)*.35);' : `{ float f1=rr*820.,f2=rr*260.,a1=smoothstep(1.2,.35,fwidth(f1)),a2=smoothstep(1.2,.35,fwidth(f2)); vec3 rv=normalize(vRa); normal=normalize(normal+rv*((gr(f1)-.5)*${k === 4 ? '.20' : '.34'}*a1+(gr(f2+40.)-.5)*${k === 4 ? '.12' : '.20'}*a2)+(wr-.3)*.05*rv); }`}`)
          .replace('#include <emissivemap_fragment>', `#include <emissivemap_fragment>
            { float q=distance(vO,uP),w=uA*1.9,ringw=smoothstep(.10,.0,abs(q-w))*exp(-uA*5.5)*step(uA,1.2),hot=smoothstep(.075,.0,q)*exp(-uA*17.); float seam=smoothstep(.010,.0,abs(rr-.155))+smoothstep(.010,.0,abs(rr-.221))+smoothstep(.010,.0,abs(rr-.294))+smoothstep(.345,.365,rr); totalEmissiveRadiance+=uC*(seam*uE*.55+ringw*1.6)+vec3(1.7,1.35,.85)*hot; }`);
      }; } o.material = M.get(src); }); return { U };
}
