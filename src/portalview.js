// Draws the world with real holes in it. Every portal is stencilled, the view behind it is rendered into that hole at full
// resolution in the same frame (recursively), its depth is sealed, and then the normal scene goes on top.
import * as T from 'three';
import { HW, HH, portalRay } from './portals.js';
export const COL = [0x2d8cff, 0xff8a1f];
const V = () => new T.Vector3(), v = V(), w = V(), n4 = new T.Vector4(), q4 = new T.Vector4(), fr = new T.Frustum(), pm = new T.Matrix4(), sph = new T.Sphere();
const oval = () => { const g = new T.CircleGeometry(1, 64); g.scale(HW, HH, 1); return g; };
const cup = () => { const d = .5, p = [], ix = [], N = 48; for (let i = 0; i < N; i++) { const a = i / N * Math.PI * 2; p.push(Math.cos(a) * HW, Math.sin(a) * HH, 0, Math.cos(a) * HW, Math.sin(a) * HH, -d); } p.push(0, 0, -d); for (let i = 0; i < N; i++) { const j = (i + 1) % N; ix.push(i * 2, j * 2, i * 2 + 1, j * 2, j * 2 + 1, i * 2 + 1, i * 2 + 1, j * 2 + 1, N * 2); } const g = new T.BufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute(p, 3)); g.setIndex(ix); return g; };
const NOISE = `float h2(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); } float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }`;
const STYLE = ['std', 'fire', 'volt', 'star', 'rain'], RIMC = `uniform float st; vec3 rim(vec3 c,float th,float t){ return st>3.5?pow(.5+.5*cos(6.2832*(th/6.2832+t*.12+vec3(0.,.333,.667))),vec3(1.6))*1.15:c; }`;
export const rimUniforms = (c, m = 'std', accent = null) => ({ c: { value: new T.Color(c) }, a: { value: new T.Color(accent ?? c) }, t: { value: 0 }, k: { value: 0 }, sd: { value: Math.random() * 9 }, st: { value: Math.max(0, STYLE.indexOf(m)) } });
let rimQuad, rimOval;
// the burning rim, and what fills the hole while it leads nowhere
export function rimMeshes(u) {
  rimQuad ||= new T.PlaneGeometry(HW * 3.2, HH * 3.2); rimOval ||= oval(); const vs = k => `uniform float k; varying vec2 p; void main(){ p=position.xy/vec2(${HW.toFixed(3)},${HH.toFixed(3)}); gl_Position=projectionMatrix*modelViewMatrix*vec4(${k ? 'position.xy*k,0.' : 'position'},1.); }`;
  const ring = new T.Mesh(rimQuad, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -24, side: T.DoubleSide, uniforms: u, vertexShader: vs(0),
    fragmentShader: `varying vec2 p; uniform vec3 c,a; uniform float t,k,sd; ${NOISE} ${RIMC} void main(){ float r=length(p)/max(k,.02), th=atan(p.y,p.x); vec2 q=vec2(cos(th),sin(th)); float n=ns(q*2.6+vec2(t*.9+sd,-t*.7))+.5*ns(q*6.-vec2(t*1.7,t*1.1-sd)); float e=r-1.; float wob=.035+.05*n; vec3 C=rim(c,th,t);
      float core=smoothstep(wob+.03,0.,abs(e-.015)), glow=exp(-max(e,0.)*(10.+4.*n))*step(0.,e)*.55+exp(-max(-e,0.)*26.)*step(e,0.)*.55; float fl=pow(ns(vec2(th*3.+t*2.,r*5.-t*3.)),3.)*exp(-abs(e)*9.);
      vec3 ex=vec3(0.); float xa=0.;
      if(st>.5&&st<1.5){ float o=max(e,0.); vec2 s=q*r; float f=ns(vec2(s.x*5.+sd,s.y*4.-t*3.4))*.6+ns(vec2(s.x*11.,s.y*8.-t*6.2))*.4; float hot=smoothstep(.10+o*1.35,.55+o*1.1,f+.18*q.y)*step(-.03,e); ex=mix(C*.8,mix(C,vec3(1.,.95,.75),.55)*1.7,smoothstep(.3,0.,o*2.4)*hot)*hot*1.7; xa=hot*.55; }
      else if(st>1.5&&st<2.5){ float T=floor(t*14.); for(int i=0;i<3;i++){ float fi=float(i), z=(ns(vec2(th*4.+fi*7.+T*3.1,T+sd))-.5)*.34+(ns(vec2(th*13.+fi*3.,T*1.7))-.5)*.15, on=step(.42,ns(vec2(th*1.6+fi*5.,T*.9+sd))); float d=abs(e-.04-z); ex+=(mix(C,vec3(1.),.65)*smoothstep(.022,.0,d)*2.4+C*exp(-d*30.)*.7)*on*smoothstep(-.02,.03,e); } xa=.0; }
      else if(st>2.5&&st<3.5){ for(int i=0;i<2;i++){ float fi=float(i), R=(.5-fi*.18); vec2 g=vec2((th/6.2832+.5)*(26.+fi*14.)+t*(.6-fi*1.5),e*(9.+fi*5.)-t*(.5+fi*.3)); vec2 id=floor(g), l=fract(g)-.5; id.x=mod(id.x,26.+fi*14.); float h=h2(id+fi*17.+sd), tw=pow(.5+.5*sin(t*(3.+h*5.)+h*40.),3.); float d=length((l-(vec2(h2(id+3.),h2(id+9.))-.5)*.5)*vec2(1.,1.)); float s=smoothstep(.20*h+.05,0.,d); ex+=mix(C,vec3(1.),.5)*s*tw*3.2*smoothstep(R,.0,abs(e-.06))*step(-.05,e); } }
      vec3 col=C*(core*2.3+glow*.62+fl*1.8)+vec3(1.)*pow(core,6.)*.28+ex; float ac=smoothstep(.035,.0,abs(e-.30))*(.6+.4*sin(th*12.-t*3.)); col+=a*ac*step(.001,distance(a,c))*1.3; float al=clamp(core*.9+glow*.25+xa,0.,1.); gl_FragColor=vec4(col*smoothstep(1.62,1.2,max(abs(p.x),abs(p.y))),al); }` }));
  ring.renderOrder = 3; const cover = new T.Mesh(rimOval, new T.ShaderMaterial({ polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -12, side: T.DoubleSide, uniforms: u, vertexShader: vs(1),
    fragmentShader: `varying vec2 p; uniform vec3 c; uniform float t,sd; ${NOISE} ${RIMC} void main(){ float r=length(p), th=atan(p.y,p.x)+(1.-r)*3.5-t*.8; vec2 q=vec2(cos(th),sin(th))*r; float n=ns(q*4.+sd)*.6+ns(q*9.-t*.4)*.4; float s=pow(n,2.2); gl_FragColor=vec4(rim(c,atan(p.y,p.x),t)*(.10+s*1.1+pow(r,5.)*1.4)+vec3(.5,.6,.7)*pow(n,7.)*2.,1.); }` })); return { ring, cover };
}
export class PortalView {
  constructor(R, scene, cam) {
    this.R = R; this.scene = scene; this.cam = cam; this.list = new Map(); this.dying = []; this.depth = 4; this.cams = []; this.stats = 0; this.before = null; this.time = 0;
    const flat = 'void main(){ gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);', mk = (vs, o) => new T.ShaderMaterial({ side: T.DoubleSide, uniforms: { c: { value: new T.Color() } }, vertexShader: vs + ' }', fragmentShader: 'uniform vec3 c; void main(){ gl_FragColor=vec4(c,1.); }', ...o });
    const off = { polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -12 };
    this.mMark = mk(flat, { colorWrite: false, depthWrite: false, depthFunc: T.LessEqualDepth, ...off }); this.mMarkIn = mk(flat, { colorWrite: false, depthWrite: false, depthFunc: T.AlwaysDepth });
    this.mClear = mk(flat + ' gl_Position.z=gl_Position.w*.99999;', { depthFunc: T.AlwaysDepth }); this.mSeal = mk(flat, { colorWrite: false, depthFunc: T.AlwaysDepth, ...off }); this.mSealIn = mk(flat + ' gl_Position.z=-gl_Position.w*.9999;', { colorWrite: false, depthFunc: T.AlwaysDepth });
    this.ms = new T.Scene(); this.ms.matrixWorldAutoUpdate = false; this.oval = oval(); this.cup = cup(); this.mark = new T.Mesh(this.oval, this.mMark); this.mark.matrixAutoUpdate = false; this.mark.matrixWorldAutoUpdate = false; this.mark.frustumCulled = false; this.ms.add(this.mark);
    this.pass = { enabled: true, needsSwap: false, clear: false, renderToScreen: false, setSize() {}, dispose() {}, render: (r, wb, rb) => this.render(rb) };
  }
  add(P, accent = null, look = {}) {
    const g = new T.Group(); g.matrixAutoUpdate = false; g.matrix.copy(P.m); const u = rimUniforms(look.c ?? COL[P.kind], look.m, accent), { ring, cover } = rimMeshes(u);
    g.add(ring, cover); this.scene.add(g); g.updateMatrixWorld(true); this.list.set(P, { g, ring, cover, u, open: 0, vel: 0, hit: 0, accent }); return P;
  }
  tint(P, look) { const e = this.list.get(P); if (!e) return; e.u.c.value.set(look.c); e.u.a.value.set(e.accent ?? look.c); e.u.st.value = STYLE.indexOf(look.m); }
  remove(P) { const e = this.list.get(P); if (!e) return; this.list.delete(P); e.cover.visible = true; this.dying.push(e); }
  clear() { for (const P of [...this.list.keys()]) this.remove(P); for (const e of this.dying) this.kill(e); this.dying.length = 0; }
  kill(e) { this.scene.remove(e.g); e.ring.material.dispose(); e.cover.material.dispose(); }
  update(dt) {
    this.time += dt; for (const e of this.list.values()) { e.vel += ((1 - e.open) * 420 - e.vel * 27) * Math.min(dt, .03); e.open = Math.max(.02, e.open + e.vel * Math.min(dt, .03)); e.u.k.value = e.open * (1 + .012 * Math.sin(this.time * 2.3 + e.u.sd.value)); e.u.t.value = this.time; }
    this.dying = this.dying.filter(e => { e.open -= dt * 7; e.u.k.value = Math.max(e.open, .001); e.u.t.value += dt * 4; if (e.open <= 0) { this.kill(e); return false; } return true; });
  }
  virtual(level) { let c = this.cams[level]; if (!c) { c = this.cams[level] = new T.PerspectiveCamera(); c.matrixAutoUpdate = false; c.matrixWorldAutoUpdate = false; c.layers.enable(1); } return c; }
  // near plane := the exit portal's plane, so nothing between the virtual camera and the hole gets in the way
  clip(cam, X) { const P = cam.projectionMatrix.copy(this.cam.projectionMatrix), e = P.elements; v.copy(X.n).transformDirection(cam.matrixWorldInverse); w.copy(X.p).applyMatrix4(cam.matrixWorldInverse); const d = -w.dot(v); n4.set(v.x, v.y, v.z, Math.min(d, -.015)); q4.set((Math.sign(n4.x) + e[8]) / e[0], (Math.sign(n4.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); n4.multiplyScalar(2 / n4.dot(q4)); e[2] = n4.x; e[6] = n4.y; e[10] = n4.z + 1; e[14] = n4.w; cam.projectionMatrixInverse.copy(P).invert(); }
  // screen rectangle of a portal in pixels, or null when it is off screen
  rect(P, k, cam, W, H, par) { let x0 = 1, x1 = -1, y0 = 1, y1 = -1; for (let i = 0; i < 20; i++) { const a = i * Math.PI / 10; n4.set(Math.cos(a) * HW * k * 1.02, Math.sin(a) * HH * k * 1.02, 0, 1).applyMatrix4(P.m).applyMatrix4(pm); if (n4.w < .05) return par; const x = n4.x / n4.w, y = n4.y / n4.w; x0 = Math.min(x0, x); x1 = Math.max(x1, x); y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
    const r = [Math.max(par[0], Math.floor((x0 * .5 + .5) * W) - 1), Math.max(par[1], Math.floor((y0 * .5 + .5) * H) - 1), Math.min(par[2], Math.ceil((x1 * .5 + .5) * W) + 1), Math.min(par[3], Math.ceil((y1 * .5 + .5) * H) + 1)]; return r[2] > r[0] && r[3] > r[1] ? r : null; }
  seen(P, e, pos, X) { // is any part of the opening not hidden behind walls?
    if (!this.world) return true; const N = 13; for (let i = 0; i < N; i++) { const j = (e.hit + i) % N, a = j * Math.PI / 6, k = j === 12 ? 0 : j % 2 ? .93 : .6; v.set(Math.cos(a) * HW * k, Math.sin(a) * HH * k, .03).applyMatrix4(P.m); const d = w.copy(v).sub(pos), L = d.length(); d.divideScalar(L); let s = 0; if (X) { const dn = d.dot(X.n); if (dn < 1e-4) continue; s = Math.max(0, -X.dist(pos) / dn) + .01; if (s > L) continue; }
      const o = pos.clone().addScaledVector(d, s), dir = d.clone(); if (!this.world.ray(o, dir, L - s - .02, { glass: false })) { e.hit = j; return true; } } return false;
  }
  render(target) {
    const R = this.R, gl = R.getContext(), S = this.scene, st = R.state.buffers.stencil, W = target.width, H = target.height; this.stats = 0; S.updateMatrixWorld(); const auto = S.matrixWorldAutoUpdate, bg = S.background, ac = R.autoClear; R.autoClear = false; R.setRenderTarget(target); if (bg?.isColor) R.setClearColor(bg, 1); st.setMask(255); R.clear(true, true, true); this.mClear.uniforms.c.value.copy(bg?.isColor ? bg : new T.Color(0));
    S.matrixWorldAutoUpdate = false; S.background = null; /* a colour background would clear everything on each pass */ const smp = target.samples; target.samples = 0; // three resolves multisampling after every render() call; only the last one needs it
    const live = this.off ? [] : [...this.list].filter(([P]) => P.link && this.list.has(P.link)); this.live = live;
    if (!live.length) { for (const e of this.list.values()) e.cover.visible = true; this.before?.(this.cam); target.samples = smp; R.render(S, this.cam); this.stats = 1; }
    else {
      gl.enable(gl.STENCIL_TEST); st.setLocked(true); gl.stencilMask(255); gl.enable(gl.SCISSOR_TEST); this.gl = gl; this.level(this.cam, 0, null, [0, 0, W, H], W, H, () => { target.samples = smp; });
      st.setLocked(false); gl.disable(gl.STENCIL_TEST); gl.stencilFunc(gl.ALWAYS, 0, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP); st.reset(); gl.disable(gl.SCISSOR_TEST); gl.scissor(0, 0, W, H);
    }
    S.matrixWorldAutoUpdate = auto; S.background = bg; R.autoClear = ac;
  }
  level(cam, L, X, rect, W, H, last) {
    const R = this.R, gl = this.gl, pos = V().setFromMatrixPosition(cam.matrixWorld), open = []; pm.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); fr.setFromProjectionMatrix(pm);
    for (const [P, e] of this.live) { if (P === X) continue; const d = P.dist(pos); if (d < 0 || !fr.intersectsSphere(sph.set(P.p, HH * 1.05))) continue; const k = Math.min(e.open, 1.08), r = this.rect(P, k, cam, W, H, rect); if (!r) continue; open.push({ P, e, d, r, k, far: P.p.distanceTo(pos) }); }
    open.sort((a, b) => b.far - a.far); const done = new Set(); if (L < this.depth) for (const o of open) if ((o.d < 1 || this.seen(o.P, o.e, pos, X)) && (L === 0 || (o.r[2] - o.r[0]) * (o.r[3] - o.r[1]) > 30)) {
      const { P, k } = o, close = o.d < .32, m = this.mark, scis = r => gl.scissor(r[0], r[1], r[2] - r[0], r[3] - r[1]), draw = (mat, geo) => { m.material = mat; m.geometry = geo; R.render(this.ms, cam); }; m.matrixWorld.copy(P.m); m.matrixWorld.scale(v.set(k, k, 1)); const geo = close ? this.cup : this.oval; done.add(P); const r = close ? rect : o.r;
      scis(r); gl.stencilFunc(gl.EQUAL, L, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.INCR); draw(close ? this.mMarkIn : this.mMark, geo); gl.stencilFunc(gl.EQUAL, L + 1, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP); draw(this.mClear, geo);
      const c = this.virtual(L); c.matrixWorld.multiplyMatrices(P.M, cam.matrixWorld); c.matrixWorldInverse.copy(c.matrixWorld).invert(); this.clip(c, P.link); this.level(c, L + 1, P.link, r, W, H);
      m.matrixWorld.copy(P.m); m.matrixWorld.scale(v.set(k, k, 1)); scis(r); gl.stencilFunc(gl.EQUAL, L + 1, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.DECR); draw(close ? this.mSealIn : this.mSeal, geo);
    }
    for (const [P, e] of this.list) { e.cover.visible = !done.has(P); e.ring.visible = P !== X; if (P === X) e.cover.visible = false; } // the rim of the exit is behind the lens
    gl.scissor(rect[0], rect[1], rect[2] - rect[0], rect[3] - rect[1]); gl.stencilFunc(gl.EQUAL, L, 255); gl.stencilOp(gl.KEEP, gl.KEEP, gl.KEEP); this.before?.(cam, pos, L); last?.(); R.render(this.scene, cam); this.stats++;
    if (!L) for (const e of this.list.values()) e.ring.visible = true;
  }
}
// The picture camera may sit a hair past an opening the body has not crossed yet (or the reverse): look from the matching side.
export function sideFix(list, cam) { for (const P of list) { if (!P.link) continue; const l = P.local(cam.position, v); if (l.z >= 0 || l.z < -.7 || Math.abs(l.x) > HW + .1 || Math.abs(l.y) > HH + .5) continue; cam.updateMatrix(); cam.matrix.premultiply(P.M).decompose(cam.position, cam.quaternion, cam.scale); return P; } return null; }
export { portalRay };
