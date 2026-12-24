// How a shot looks: the streak it burns into the air, the ball of a big round, the ring of air it pushes aside, and the mark it leaves on a wall.
import * as T from 'three';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, v = V(), v2 = V(), v3 = V(), Z = V(0, 0, 1), m4 = new T.Matrix4(), q1 = new T.Quaternion(), q2 = new T.Quaternion();
// 0 = an ordinary bullet, 1 = as wide as a fist, 2+ = a cannonball
export const bigness = rad => cl((rad - .03) / .085, 0, 3.2);
const NOISE = `float h1(float n){ return fract(sin(n*127.1)*43758.5453); } float n1(float x){ float i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(h1(i),h1(i+1.),f); }
float h3(vec3 p){ return fract(sin(dot(p,vec3(127.1,311.7,74.7)))*43758.5453); } float n3(vec3 p){ vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }`;

export class Streaks { // everything in the air, in one draw call
  constructor(scene, n = 3000) {
    this.n = n; const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    const A = (k, s) => { const a = new T.InstancedBufferAttribute(new Float32Array(n * s), s); a.setUsage(T.DynamicDrawUsage); g.setAttribute(k, a); return a; }; this.a = A('a', 3); this.b = A('b', 3); this.c = A('c', 4); this.w = A('w', 4); this.e = A('e', 4); this.f = A('f', 4); this.f0 = true; this.all = [this.a, this.b, this.c, this.w, this.e]; g.instanceCount = 0; this.i = 0;
    // w: width at a, width at b, kind (0 line, 1 head, 2 ball, 3 ring), seed.  f: second colour (or first hue) of a line of your own choosing, and what it does (0 nothing, 2 turns into it, 3 rainbow).  e: line = age at a and b (0..1), metres at a and b; ball = roll, heat, style; ring = age
    this.mesh = new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, side: T.DoubleSide,
      vertexShader: `attribute vec3 a,b; attribute vec4 c,w,e,f; varying vec2 u; varying vec4 vc,ve,vf; varying float k,sd;
      void main(){ vc=c; vf=f; k=w.z; sd=w.w; ve=e;
        if(w.z<1.5){ u=position.xy; vec3 A=(viewMatrix*vec4(a,1.)).xyz, B=(viewMatrix*vec4(b,1.)).xyz; float ta=0.,tb=1.; if(A.z>-.08&&B.z<-.08){ ta=(A.z+.08)/(A.z-B.z); } if(B.z>-.08&&A.z<-.08){ tb=1.-(B.z+.08)/(B.z-A.z); } vec3 A2=mix(A,B,ta), B2=mix(A,B,tb); float t=mix(ta,tb,u.x);
          vec3 P=mix(A2,B2,u.x), d=normalize(B2-A2+vec3(1e-5)), s=normalize(cross(d,normalize(P))+vec3(1e-5)); float W=mix(w.x,w.y,t); float px=max(W,-P.z*(w.z>.5?.0032:.0040)); P+=s*u.y*px; gl_Position=projectionMatrix*vec4(P,1.); if(w.z<.5) ve=vec4(mix(e.x,e.y,t),e.y,mix(e.z,e.w,t),px/max(W,.001)); u.x=w.z>.5?t:u.x; }
        else if(w.z<2.5){ u=vec2(position.x*2.-1.,position.y)*1.9; vec4 P=viewMatrix*vec4(b,1.); P.xy+=u*max(w.x,-P.z*.0021); gl_Position=projectionMatrix*P; }
        else { u=vec2(position.x*2.-1.,position.y); vec3 d=normalize(b-a), s=normalize(cross(d,abs(d.y)<.9?vec3(0.,1.,0.):vec3(1.,0.,0.))), t=cross(s,d); gl_Position=projectionMatrix*viewMatrix*vec4(a+(s*u.x+t*u.y)*w.x,1.); } }`,
      fragmentShader: `varying vec2 u; varying vec4 vc,ve,vf; varying float k,sd; ${NOISE}
      void main(){ vec3 W=vec3(1.,.96,.88);
        if(k<.5){ // the line: white hot, then it cools to its colour, wavers and falls apart
          float g=clamp(ve.x,0.,1.), s=ve.z; vec3 K=vc.rgb; if(vf.w>2.5) K=clamp(abs(mod(vf.x*6.+s*.16+vec3(0.,4.,2.),6.)-3.)-1.,0.,1.)*1.15+.02; else if(vf.w>1.5) K=mix(K,vf.rgb,clamp(smoothstep(1.,30.,s)+g*.6,0.,1.)); float fw=max(fwidth(s),1e-4), fine=smoothstep(1.4,.25,fw); float y=u.y+((n1(s*.55+sd*7.)-.5)*1.1+(n1(s*1.9+sd*13.)-.5)*.55)*g*.8*fine;
          float edge=smoothstep(1.,.6,abs(u.y)), core=exp(-y*y*mix(80.,22.,g)), glow=exp(-y*y*7.), hot=exp(-g*8.); float o=.26+.34*g, p=s*1.9+sd*6.283, h1a=(y-sin(p)*o)*12., h2a=(y+sin(p)*o)*12.; float hel=(exp(-h1a*h1a)*(.6+.4*cos(p))+exp(-h2a*h2a)*(.6-.4*cos(p)))*fine*smoothstep(0.,.08,g);
          float br=n1(s*2.7+sd*31.)*.65+n1(s*7.3+sd*3.)*.35, die=mix(1.,smoothstep(g*1.3-.32,g*1.3+.12,br),smoothstep(.05,.3,g)*fine); float I=(core*(.85+1.9*hot)+glow*.36+hel*.5)*edge*(1.-g)*(1.-g)*die*vc.a;
          gl_FragColor=vec4(mix(K,W,clamp(core*(.25+hot),0.,1.)*.8)*I*1.55,min(1.,I*1.15)); }
        else if(k<1.5){ float x=clamp(u.x,0.,1.), q=u.y/mix(.12,1.,x*x), core=exp(-q*q*11.), glow=exp(-q*q*2.6)*smoothstep(1.,.6,abs(u.y)); float I=(core*x*x*1.5+glow*x*.42)*smoothstep(1.,.985,x); gl_FragColor=vec4(mix(vc.rgb,W,clamp(core*x,0.,1.))*I*vc.a,min(1.,I*min(vc.a,1.4))); }
        else if(k<2.5){ float r=length(u); if(r>1.9) discard; float body=smoothstep(1.,.93,r), halo=exp(-max(r-1.,0.)*4.2)*smoothstep(1.9,1.1,r); vec3 n=vec3(u,sqrt(max(1.-r*r,0.))); float cs=cos(ve.x), sn=sin(ve.x); vec3 q=vec3(n.x,n.y*cs-n.z*sn,n.y*sn+n.z*cs);
          if(ve.z<.5){ float I=body*(1.-r*.35)*2.6+halo*.9; gl_FragColor=vec4(mix(vc.rgb,W,smoothstep(1.,.25,r)*.92)*I*vc.a,min(1.,(body+halo*.5)*vc.a)); return; }
          float lit=max(dot(n,vec3(-.38,.80,.46)),0.), rim=1.-n.z; vec3 col;
          if(ve.z<1.5){ float a=n3(q*3.1+sd*9.), c=1.-smoothstep(.0,.075,abs(a-.5)), c2=1.-smoothstep(.0,.045,abs(n3(q*6.7+sd*5.)-.5)); vec3 sp=vec3(pow(max(dot(n,normalize(vec3(-.25,.62,.74))),0.),22.)); col=vec3(.045,.048,.058)*(1.+2.6*lit)*(.75+.5*n3(q*14.))+sp*.42+vc.rgb*((c*3.4+c2*1.1)*ve.y+rim*rim*rim*3.2); }
          else { float a=n3(q*5.+sd*9.)*.6+n3(q*13.)*.4; col=mix(vec3(.30,.44,.72),vec3(1.15,1.2,1.3),clamp(lit*.95+.22,0.,1.))*(.72+.5*a)+vec3(.35,.6,1.)*rim*rim*.7; }
          gl_FragColor=vec4((col*body+vc.rgb*halo*(1.-body)*1.15*ve.y)*vc.a,min(1.,(body+halo*.35*(1.-body))*vc.a)); }
        else { float r=length(u), g=clamp(ve.x,0.,1.), a=atan(u.y,u.x), t=.72+.13*g; float f=smoothstep(t-.22*(1.-g)-.03,t+.12,r)*smoothstep(1.,.93,r)*(.5+.7*n3(vec3(u/max(r,.001)*2.6+9.,sd*20.)))*(1.-g)*(1.-g); gl_FragColor=vec4(mix(vc.rgb,vec3(1.),.45)*f*vc.a,min(1.,f*vc.a*.5)); } }` })); this.mesh.frustumCulled = false; scene.add(this.mesh);
    this.rings = [];
  }
  put(a, b, r, g, bl, al, wa, wb, k, sd, x = 0, y = 0, z = 0, w = 0, tr = null) { const i = this.i; if (i >= this.n) return; if (tr?.k) { this.f.setXYZW(i, ...tr.d, tr.k); this.f0 = false; } else if (!this.f0) this.f.setW(i, 0); this.a.setXYZ(i, a.x, a.y, a.z); this.b.setXYZ(i, b.x, b.y, b.z); this.c.setXYZW(i, r, g, bl, al); this.w.setXYZW(i, wa, wb, k, sd); this.e.setXYZW(i, x, y, z, w); this.i++; }
  ring(p, d, r, col, life = .32, a = .8) { if (this.rings.length > 60) this.rings.shift(); this.rings.push({ p: p.clone(), q: p.clone().add(d), r, col, life, t: 0, a, s: Math.random() }); }
  clear() { this.rings.length = 0; this.i = 0; this.mesh.geometry.instanceCount = 0; }
  begin(dt) { this.i = 0; for (const o of this.rings) o.t += dt; this.rings = this.rings.filter(o => o.t < o.life); for (const o of this.rings) { const k = o.t / o.life, r = o.r * (.35 + .65 * (1 - (1 - k) ** 2.4)); this.put(o.p, o.q, ...o.col, o.a, r, r, 3, o.s, k); } }
  end() { this.mesh.geometry.instanceCount = this.i; if (!this.f0 || this.fw) { this.fw = !this.f0; this.f.needsUpdate = true; if (!this.f.array.some((x, i) => i % 4 === 3 && x)) this.f0 = true; } for (const a of this.all) { a.clearUpdateRanges(); if (this.i) a.addUpdateRange(0, this.i * a.itemSize); a.needsUpdate = true; } }
}

export class Marks { // holes and craters: they glow at first, then cool to black
  constructor(scene, n = 110) {
    this.n = n; this.i = 0; this.time = 0; const g = new T.PlaneGeometry(1, 1); this.h = new T.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.k = new T.InstancedBufferAttribute(new Float32Array(n * 3), 3); g.setAttribute('h', this.h); g.setAttribute('k', this.k); // h: born, heat, bigness, seed
    this.u = { time: { value: 0 } }; this.mesh = new T.InstancedMesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: this.u,
      vertexShader: 'attribute vec4 h; attribute vec3 k; varying vec4 vh; varying vec3 vk; varying vec2 u; void main(){ u=uv*2.-1.; vh=h; vk=k; gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.); }',
      fragmentShader: `uniform float time; varying vec4 vh; varying vec3 vk; varying vec2 u; ${NOISE}
      void main(){ float r=length(u), a=atan(u.y,u.x), age=max(time-vh.x,0.), big=clamp(vh.z,0.,3.), B=clamp(big,0.,1.); vec3 rd=vec3(u/max(r,.001),vh.w*40.); float w=n3(rd*1.3+9.)*.5+n3(rd*3.1+30.)*.3+n3(rd*7.+60.)*.2; float w2=sin(a*3.+vh.w*9.)*.12+sin(a*7.+vh.w*4.)*.08;
        float R=mix(.23,.30,B)*(.82+.36*(.5+w2)); float hole=smoothstep(R,R*.72,r), scorch=smoothstep(.98,.18,r+(w-.5)*.55*step(.01,r))*.62, lip=smoothstep(.10,.0,abs(r-R*1.16))*(.45+.55*sin(a+2.2));
        float cr=0.; if(B>.15){ float N=7.+floor(vh.w*3.99), x=a/6.28318*N+vh.w*5., i=floor(x), j=h1(mod(i+N,N)+vh.w*91.), f=fract(x)-.5+(j-.5)*.6+(n1(r*9.+j*40.)-.5)*.42; float len=.45+.5*j; float wd=mix(.17,.03,clamp(r/len,0.,1.))*.45/max(r,.2), fw=min(fwidth(r)*N*.22/max(r,.15),.25); cr=smoothstep(wd+fw,max(wd-fw,0.),abs(f))*min(1.,wd/max(fw,.001)*1.2)*step(r,len)*smoothstep(R*.7,R*.9,r)*B; }
        float dark=max(max(hole*.97,scorch*smoothstep(1.,.8,r)),cr*.85); float hot=vh.y*exp(-age*mix(3.4,1.5,B)); vec3 glow=mix(vk,vec3(1.,.9,.7),.35*hot)*hot*(smoothstep(.13,.0,abs(r-R*.92))*2.6+cr*1.9+hole*.55*n3(vec3(u*11.+20.,vh.w*30.))); float al=max(dark,max(lip,0.)*.35); gl_FragColor=vec4(vec3(max(lip,0.)*.30)*(1.-hole)+glow,min(1.,al)); }` }), n); this.mesh.count = 0; this.mesh.frustumCulled = false; scene.add(this.mesh);
  }
  clear() { this.mesh.count = 0; this.i = 0; this.on = []; }
  off(p) { this.on?.forEach((q, i) => { if (q !== p) return; this.on[i] = null; this.mesh.setMatrixAt(i, m4.makeScale(0, 0, 0)); this.mesh.instanceMatrix.needsUpdate = true; }); } // the piece it was in is gone
  // box: what was hit, so that a wide crater never hangs over the edge of a thin beam
  add(p, n, big = 0, col = [1, .46, .10], box) {
    let s = (.34 + .10 * Math.random()) * (1 + big * 1.8); if (box?.h) { v.copy(p).sub(box.c); v2.copy(n); if (box.qi) { v.applyQuaternion(box.qi); v2.applyQuaternion(box.qi); } let e = 9; for (const k of ['x', 'y', 'z']) if (Math.abs(v2[k]) < .5) e = Math.min(e, box.h[k] - Math.abs(v[k])); s = Math.min(s, Math.max(.26, e * 2.1 + .06)); }
    q1.setFromUnitVectors(Z, n).multiply(q2.setFromAxisAngle(Z, Math.random() * 6.283)); const i = this.i++ % this.n; (this.on ||= [])[i] = box?.bp; this.mesh.setMatrixAt(i, m4.compose(v3.copy(p).addScaledVector(n, .012), q1, v.setScalar(s))); this.h.setXYZW(i, this.time, .55 + .45 * Math.min(big, 1), big, Math.random()); this.k.setXYZ(i, ...col); this.mesh.count = Math.max(this.mesh.count, i + 1); this.mesh.instanceMatrix.needsUpdate = this.h.needsUpdate = this.k.needsUpdate = true;
  }
  update(dt) { this.time += dt; this.u.time.value = this.time; }
}
