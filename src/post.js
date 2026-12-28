import * as T from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { ShaderPass } from 'three/addons/postprocessing/ShaderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';

export function makePost(r, scene, cam, vm, world) {
  const c = new EffectComposer(r, new T.WebGLRenderTarget(4, 4, { type: T.HalfFloatType, samples: 4, stencilBuffer: true, resolveDepthBuffer: false, resolveStencilBuffer: false }));
  const a = world || new RenderPass(scene, cam), b = new RenderPass(vm.scene, vm.cam); b.clear = false; b.clearDepth = true;
  const bloom = new UnrealBloomPass(new T.Vector2(256, 256), .42, .55, 1.05);
  const fin = new ShaderPass({
    uniforms: { tDiffuse: { value: null }, nat: { value: 0 }, time: { value: 0 }, speed: { value: 0 }, focus: { value: new T.Vector2(.5, .5) }, asp: { value: 1 }, ca: { value: 0 }, sat: { value: 1 }, shk: { value: new T.Vector4(.5, .5, 0, 0) }, imp: { value: 0 }, ink: { value: 0 }, cut: { value: 0 }, curse: { value: 0 }, white: { value: 0 }, dim: { value: 0 }, sun: { value: new T.Vector4(.5, .5, 0, .5) } },
    vertexShader: 'varying vec2 uu; void main(){uu=uv; gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: `uniform sampler2D tDiffuse; uniform float nat,time,speed,asp,ca,sat,imp,white,ink,cut,curse,dim; uniform vec4 shk,sun; uniform vec2 focus; varying vec2 uu; vec2 u;
    float h(float n){ return fract(sin(n*127.1)*43758.5453); }
    vec3 aces(vec3 x){ return clamp((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0.,1.); }
    float lines(vec2 p,float n,float sd,float inner){ float a=atan(p.y,p.x)/6.28318+.5, r=length(p); float k=a*n, id=floor(k), f=abs(fract(k)-.5)*2.; float tick=floor(time*18.+h(id+sd)*9.); float on=step(.80-.18*speed,h(id*3.7+tick*1.31+sd)); float st=inner+h(id+tick+sd)*.42; float w=smoothstep(st,st+.55,r); return on*w*smoothstep(w*.62,w*.18,f); }
    void main(){ u=uu; vec2 d=u-.5; float r2=dot(d,d); vec2 o=d*(r2*ca+imp*.012); vec3 c;
      if(shk.w>0.){ vec2 q=(u-shk.xy)*vec2(asp,1.); float r=length(q), w=(r-shk.z)/.085; u-=q/max(r,.001)/vec2(asp,1.)*exp(-w*w)*shk.w*(1.-.6*w); } // air pressed outward by a punch
      c.r=texture2D(tDiffuse,u-o).r; c.g=texture2D(tDiffuse,u).g; c.b=texture2D(tDiffuse,u+o).b;
      if(speed>.02){ vec2 q=(u-focus)*vec2(asp,1.); // a touch of radial blur, then drawn speed lines
        vec3 bl=c; for(int i=1;i<9;i++) bl+=texture2D(tDiffuse,u-(u-focus)*r2*speed*.017*float(i)).rgb; c=mix(c,bl/9.,min(1.,speed*1.2));
        float l=lines(q,90.,0.,.50)+.7*lines(q,170.,31.,.58); c+=vec3(.75,.88,1.)*l*speed*.62; }
      if(imp>.02){ vec3 bl=c; for(int i=1;i<7;i++) bl+=texture2D(tDiffuse,u-d*(.10+r2)*imp*.060*float(i)).rgb; c=mix(c,bl/7.,min(1.,imp*1.4)*smoothstep(.0,.12,r2)); vec2 q=d*vec2(asp,1.); c+=vec3(1.,.97,.9)*lines(q,120.,9.,.42)*min(imp,1.)*.40; }
      if(dim>.001){ vec2 q=(uu-sun.xy)*vec2(asp,1.); float e=sun.z*exp(-dot(q,q)/(sun.w*sun.w)), L=max(c.r,max(c.g,c.b)); c*=mix(vec3(1.),vec3(.085,.075,.10)+vec3(1.05,.86,.66)*max(e,smoothstep(1.1,2.2,L)),dim); } // everything but the sun and what it shines on goes dark
      c*=1.-r2*.75; c=aces(c*.80); c=mix(c,c*c*(3.-2.*c),.26); float g=dot(c,vec3(.3,.59,.11)); c=mix(vec3(g),c,mix(1.12,.94,nat)*sat); c*=mix(mix(vec3(.94,.99,1.08),vec3(.985,1.,1.025),nat),vec3(1.03,1.,.96),smoothstep(.05,.75,g)); /* nat: Snowline is graded like a photograph */ // cool shadows, warm lights
      c=pow(max(c,0.),vec3(1./2.2)); c+=(h(dot(u,vec2(12.98,78.2))+time)-.5)*.012; if(ink+cut>.001){ float q=dot(c,vec3(.3,.59,.11)), red=smoothstep(.14,.42,c.r-max(c.g,c.b)); c=mix(c,mix(vec3(q)*vec3(.80,.86,1.),c,red)*(1.-r2*1.3)*.86,ink); c=mix(c,mix(mix(vec3(.012),vec3(1.),smoothstep(.24,.66,q)),vec3(.78,.015,.03),red),cut); } // drawing drains the colour, all but red; the cut itself is two-tone
      if(curse>.01){ float q=dot(c,vec3(.3,.59,.11)); c=mix(c,mix(vec3(0.,.01,.07),vec3(.16,.44,.98),smoothstep(.30,.80,q)),smoothstep(.74,.96,curse)*.85); c+=vec3(.0,.10,.55)*smoothstep(.05,.45,r2)*curse*.7+vec3(.18,.50,1.)*lines(d*vec2(asp,1.),110.,5.,.42)*curse*.55; } // cursed energy: one blue two-tone frame, then streaks from the edges
      c=mix(c,vec3(1.,1.,.98),white); gl_FragColor=vec4(c,1.); }`,
  });
  c.addPass(a); c.addPass(b); c.addPass(bloom); c.addPass(fin);
  return { c, fin: fin.uniforms, bloom, hand: b };
}
