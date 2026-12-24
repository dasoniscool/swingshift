// The admin sword. Left click: a quick cut in reach. Right click held in the air: you hang there, draw a line with the mouse, and letting go
// sends a cut of exactly that shape, as far as you can see. It has no thickness, so a body splits just where the line crossed it.
import * as T from 'three'; import { bite } from './gore.js'; import { Slash, tidy } from './carve.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, R = (a = 1) => (Math.random() * 2 - 1) * a, UP = V(0, 1, 0), O = V(), v1 = V(), v2 = V(), m1 = new T.Matrix4(), q1 = new T.Quaternion();
export const ADMIN = typeof __ADMIN__ === 'undefined' ? true : __ADMIN__; // set by tools/build.mjs: only the admin file can hold it
export const REACH = 4.4, QUICK = 65, COOL = .42, BIG = 1.1, HOLD = .24; // seconds between cuts; how long a cut body stays whole
const STROKES = [[-.90, -.44], [1, .10], [-.16, -1], [.86, -.52], [-1, .16]], ARCS = 6, SCARS = 14, BITS = 170, STEPS = 170, QUADS = 190;

export class Sword {
  constructor(G) {
    this.G = G; const S = G.scene, add = m => { m.visible = false; m.frustumCulled = false; S.add(m); return m; };
    // what others see of a big cut: a thin sheet of light racing out from the blade until it meets the walls
    this.arcs = Array.from({ length: ARCS }, () => { const g = new T.BufferGeometry(), n = STEPS + 1, a = new Float32Array(n * 2 * 3), b = new Float32Array(n * 2 * 3), I = []; for (let i = 0; i < STEPS; i++) I.push(i * 2, i * 2 + 1, i * 2 + 2, i * 2 + 2, i * 2 + 1, i * 2 + 3); g.setAttribute('position', new T.BufferAttribute(a, 3)); g.setAttribute('k', new T.BufferAttribute(b, 3)); g.setIndex(I);
      return { t: 9, m: add(new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { e: { value: V() }, r: { value: 0 }, w: { value: 1 }, f: { value: 1 } }, vertexShader: 'attribute vec3 k; uniform vec3 e; uniform float r,w; varying vec2 u; varying float n; void main(){ u=k.xy; float s=1.-.35*pow(abs(k.x*2.-1.),2.); float q=min(max(r*s-w*(1.-k.y),.6),k.z); vec4 v=viewMatrix*vec4(e+position*q,1.); n=length(v.xyz); gl_Position=projectionMatrix*v; }', fragmentShader: 'varying vec2 u; varying float n; uniform float f; void main(){ float t=sin(u.x*3.1416), y=clamp(u.y,0.,1.), a=pow(y,5.)*pow(max(t,0.),.35)*f*smoothstep(.3,2.2,n); gl_FragColor=vec4(mix(vec3(.9,.05,.09),vec3(2.6),pow(y,16.))*a,1.); }' }))) }; }); this.ai = 0;
    // the groove it leaves in walls
    this.scars = Array.from({ length: SCARS }, () => { const g = new T.BufferGeometry(), I = []; for (const [k, n] of [['position', 3], ['a', 4], ['ends', 2]]) g.setAttribute(k, new T.BufferAttribute(new Float32Array(QUADS * 4 * n), n)); for (let i = 0; i < QUADS; i++) I.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 2, i * 4 + 1, i * 4 + 3); g.setIndex(I); g.setDrawRange(0, 6);
      return { t: 99, L: [], m: add(new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8, uniforms: { k: { value: 1 }, hot: { value: 1 } }, vertexShader: 'attribute vec4 a; attribute vec2 ends; varying vec4 v; varying vec2 e; void main(){ v=a; e=ends; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec4 v; varying vec2 e; uniform float k,hot; float h(float n){ return fract(sin(n*78.23+v.w*9.1)*4375.5); } float ns(float x){ float i=floor(x),f=fract(x); return mix(h(i),h(i+1.),f*f*(3.-2.*f)); } void main(){ float x=v.x, l=v.z, a=e.x>.5?smoothstep(0.,.5,x):1., b=e.y>.5?smoothstep(0.,.5,l-x):1., w=(.20+.10*ns(x*9.))*a*b, y=v.y+(ns(x*3.)-.5)*.05, d=abs(y); float core=smoothstep(w,w*.55,d), chip=smoothstep(.0,.05,w)*smoothstep(w+.5*ns(x*21.+(y>0.?50.:0.))*a*b,w,d)*.55; float al=max(core,chip*.8); vec3 c=mix(vec3(.10,.10,.11),vec3(.004),core); c+=vec3(5.,1.15,.20)*hot*hot*core+vec3(2.5,.35,.05)*hot*chip*.35; if(al<.01) discard; gl_FragColor=vec4(c,al*k); }' }))) }; }); this.si = 0;
    // lumps of concrete
    const g = new T.IcosahedronGeometry(1, 0); { const p = g.attributes.position; for (let i = 0; i < p.count; i++) { const h = Math.sin(p.getX(i) * 9.1 + p.getY(i) * 5.7 + p.getZ(i) * 3.3) * .22; p.setXYZ(i, p.getX(i) * (1 + h), p.getY(i) * (.62 + h * .5), p.getZ(i) * (.85 - h)); } g.computeVertexNormals(); }
    this.bm = add(new T.InstancedMesh(g, new T.MeshStandardMaterial({ color: 0x8b929c, roughness: .9, flatShading: true }), BITS)); this.bm.count = 0; this.bm.instanceMatrix.setUsage(T.DynamicDrawUsage); this.bits = [];
    this.cv = document.createElement('canvas'); this.cv.id = 'ink'; this.cv.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;pointer-events:none;display:none'; document.getElementById('c').after(this.cv); this.cx = this.cv.getContext('2d');
    this.reset();
  }
  warm(show) { for (const a of [this.arcs[0], this.scars[0]]) show(a.m); show(this.bm); this.bm.count = 1; }
  reset() { this.cancel(); this.cd = this.cd0 = 0; this.t = 9; this.n = 0; this.later = []; this.ink = 0; this.cut = 0; this.line = null; this.bits.length = 0; this.bm.count = 0; this.bm.visible = false; for (const a of this.arcs) { a.t = 9; a.m.visible = false; } for (const s of this.scars) { s.t = 99; s.m.visible = false; } this.held = this.pf = false; }
  cancel() { if (this.on) { this.on = false; this.G.vm.poise = 0; } this.pts = []; this.on = false; }
  get drawing() { return this.on; }
  // while a line is being drawn the mouse moves the point of the blade, not your head
  move(dx, dy) { const p = this.pts[this.pts.length - 1], q = [cl(p[0] + dx * 1.15, 4, innerWidth - 4), cl(p[1] + dy * 1.15, 4, innerHeight - 4)]; if (Math.hypot(q[0] - p[0], q[1] - p[1]) < 2) { if (this.pts.length > 1) this.pts[this.pts.length - 1] = q; else this.pts.push(q); return; } this.pts.push(q); if (this.pts.length > 700) this.pts.splice(1, 1); }
  // hanging in the air: called for every physics step
  hang(P) { P.vel.copy(this.v0).multiplyScalar(.012); P.vel.y = -.04; P.jumpCut = false; }
  update(dt, inp, ready, alive) {
    const G = this.G, P = G.P; this.cd -= dt; this.t += dt; if (!alive || !ready) { this.cancel(); this.pf = !!inp.fire; this.held = !!inp.alt; return; }
    if (this.on) {
      if (P.onGround) { this.cancel(); return; } if (!inp.alt) this.release(); this.held = !!inp.alt; this.pf = !!inp.fire; return;
    }
    if (inp.alt && this.cd <= 0 && !P.onGround) { if (P.hook.state === 'on') P.release(false); this.on = true; this.v0 = P.vel.clone(); this.pts = [[innerWidth / 2, innerHeight / 2]]; G.vm.poise = 1; G.au.play('poise'); G.C.punch -= 5; }
    else if (inp.alt && !this.held && P.onGround) G.call('JUMP FIRST');
    if (inp.fire && this.cd <= 0 && !this.on && (!this.pf || this.cd < -.05)) this.quick(); this.held = !!inp.alt; this.pf = !!inp.fire;
  }
  ray(x, y) { const c = this.G.cam; return V(x / innerWidth * 2 - 1, 1 - y / innerHeight * 2, .5).unproject(c).sub(c.position).normalize(); }
  release() {
    const G = this.G, P = G.P, S = tidy(this.pts, innerHeight / 620), len = S.reduce((n, p, i) => i ? n + Math.hypot(p[0] - S[i - 1][0], p[1] - S[i - 1][1]) : 0, 0); this.on = false; G.vm.poise = 0; P.vel.copy(this.v0).multiplyScalar(.55); P.vel.y = Math.max(this.v0.y * .4, 1.8); if (len < innerHeight * .05) { this.cd = .2; return; }
    G.cam.updateMatrixWorld(); const p = S[0], q = S[S.length - 1], d = [q[0] - p[0], p[1] - q[1]], l = Math.hypot(...d); this.go(Slash.from(G.cam.position, S.map(p => this.ray(...p))), l > 30 ? [d[0] / l, d[1] / l] : [-.9, -.44], true); this.line = { t: 0, big: true, p: this.even(S, len) }; this.pts = [];
  }
  even(S, len) { const st = Math.max(len / 110, 3), L = [S[0]]; for (let i = 1; i < S.length; i++) { const [a, b] = [S[i - 1], S[i]], n = Math.max(1, Math.round(Math.hypot(b[0] - a[0], b[1] - a[1]) / st)); for (let k = 1; k <= n; k++) L.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]); } return L; }
  quick() { // a straight cut in reach
    const a = STROKES[this.n++ % STROKES.length], c = this.G.cam; c.updateMatrixWorld(); const l = Math.hypot(...a), x = V(1, 0, 0).applyQuaternion(c.quaternion), y = V(0, 1, 0).applyQuaternion(c.quaternion), f = c.getWorldDirection(V()), s = x.multiplyScalar(a[0] / l).addScaledVector(y, a[1] / l), at = w => f.clone().multiplyScalar(Math.cos(w)).addScaledVector(s, Math.sin(w)).normalize();
    this.go(Slash.from(c.position, [at(-.66), at(.66)], REACH), [a[0] / l, a[1] / l], false); const h = innerHeight, w = innerWidth; this.line = { t: 0, a: [a[0] / l, -a[1] / l], r: Math.min(w * .42, h * .62), c: [w / 2, h / 2] };
  }
  // ── the cut
  go(S, a, big) {
    const G = this.G, L = G.rules(), net = L && L === G.mp ? L.net : null; this.cd = this.cd0 = big ? BIG : COOL; this.t = 0; G.vm.slash(a, big); G.body3().slash(a, big); G.C.shake += big ? .55 : .10; G.C.punch += big ? 11 : 3; this.cut = big ? 1 : 0; let hits = 0;
    if (L && !L.fighting && L === G.mp) return; if (net) net.all('q', ['w', G.mp.S.round, big ? 1 : 0, ...a.map(n => +n.toFixed(3)), ...S.pack(O)]);
    for (const b of this.bodies()) {
      const f = bite(S, b.m, b.geo, p => this.open(S.e, p)); if (!f) continue; hits++; const p = f.touch, d = f.mid.clone(), dmg = big ? 999 : QUICK;
      if (L) { if (b.av) b.av.still = .5; L.strike(b.id, 'body', dmg, p, d, { plain: true, quiet: true, fans: [f.pack(b.pos)] }); G.mark(false, true); } else { const how = { kind: 'slice', fans: [f] }; if (G.targets.damage(b.t, 'body', p, d, dmg, how)) G.downed(p, d.clone().negate(), false); else { G.gore.hit(p, d, 'body', 1.6, 1, f.n && d.clone().cross(f.n)); G.mark(false, true); } }
    }
    G.au.play(big ? 'slash' : 'swing'); if (hits) { G.au.play('cut'); G.C.shake += .15; } if (big && hits) G.call(hits > 1 ? `${hits} SLICED` : 'SLICED'); if (big) G.punch.freeze(hits ? .16 : .07); else if (hits) G.punch.freeze(.05); this.show(S, big);
  }
  open(e, p) { v1.copy(p).sub(e); const l = v1.length(); return !this.G.W.ray(e, v1.divideScalar(l || 1), l - .05, { glass: false }); }
  bodies() { const G = this.G, L = G.rules(), T3 = t => ({ t, m: t.m, geo: k => G.targets.full[k][2], pos: t.pos }); if (!L) return G.targets.list.filter(t => t.state === 'live').map(T3); return [...L.R.values()].filter(r => !r.dead && (r.t || r.av.vis)).map(r => r.t ? { ...T3(r.t), id: r.id } : { id: r.id, av: r.av, m: r.av.m, geo: k => r.av.solid(k), pos: r.av.pos }); }
  // Light, scars and rubble, the same on every screen. It also breaks the glass it passes through.
  show(S, big, far) {
    const G = this.G, max = S.reach, D = S.sample(big ? 104 : 14).slice(0, STEPS + 1), n = D.length - 1; if (n < 1) return;
    const hit = d => { const h = G.W.ray(S.e, d, max, { glass: false }); let g = 0, x; while (g++ < 4 && (x = G.W.ray(S.e, d, h ? h.t : max)) && x.box.glass) { x.box.off = true; G.shatter(x.box, x.p.clone(), d.clone().multiplyScalar(big ? 16 : 9)); } return h; }, H = D.map(([d, cut]) => [d, hit(d), cut]);
    // where it runs over the walls: one strip for every face it crosses
    const same = (a, b) => a && b && a.box === b.box && a.n.dot(b.n) > .999, edge = (a, b) => { let [ua, ha] = a, [ub, hb] = b; for (let i = 0; i < 7; i++) { const u = v2.copy(ua).add(ub).normalize().clone(), h = G.W.ray(S.e, u, max, { glass: false }); if (same(h, ha)) { ua = u; ha = h; } else { ub = u; hb = h; } } return [ha, hb]; };
    const L = [], closed = D[0][0].distanceTo(D[n][0]) < .003; let run = null; const open = (h, end) => { run = h ? { P: [h], n: h.n, e0: end, e1: false } : null; if (run) L.push(run); }; open(H[0][1], !closed); for (let i = 1; i <= n; i++) { const a = H[i - 1], b = H[i]; if (b[2]) { if (run) run.e1 = true; open(b[1], true); continue; } if (same(a[1], b[1])) { run.P.push(b[1]); continue; } const [x, y] = edge(a, b); if (run && x) run.P.push(x); open(y || b[1], false); if (same(run?.P[0], b[1])) run.P.push(b[1]); else if (b[1] && run?.P[0] !== b[1]) open(b[1], false); } if (run) run.e1 = !closed;
    if (far) { const A = this.arcs[this.ai = (this.ai + 1) % ARCS], P = A.m.geometry.attributes.position, K = A.m.geometry.attributes.k; H.forEach(([d, h], i) => { for (let j = 0; j < 2; j++) { P.setXYZ(i * 2 + j, d.x, d.y, d.z); K.setXYZ(i * 2 + j, i / n, j, big && h ? h.t : Math.min(max, 120)); } }); A.m.geometry.setDrawRange(0, n * 6); P.needsUpdate = K.needsUpdate = true; A.t = 0; A.big = big; A.m.material.uniforms.e.value.copy(S.e); A.m.visible = true; }
    const s = this.scar(L, big), all = s.L.reduce((n, r) => n + r.l, 0); if (!all) return; const at = u => { let x = u * all; for (const r of s.L) { if (x > r.l) { x -= r.l; continue; } for (let i = 1; i < r.P.length; i++) { const a = r.P[i - 1].p, b = r.P[i].p, l = a.distanceTo(b); if (x <= l && l > 1e-6) return [a.clone().lerp(b, x / l), b.clone().sub(a).divideScalar(l), r.n]; x -= l; } } const r = s.L[0]; return [r.P[0].p.clone(), V(0, 1, 0), r.n]; };
    if (big) this.later.push({ t: far ? .05 : .15, f: () => { G.au.playAt('rubble', 1, at(.5)[0], G.cam, 90); const n = Math.min(Math.ceil(all * 6) + 3, 120); for (let i = 0; i < n; i++) this.burst(...at((i + Math.random()) / n)); G.C.shake += .35; } }); else G.fx.sparks(...at(.5).filter((_, i) => i !== 1), 12, 9, null, true);
  }
  scar(L, big) {
    const s = this.scars[this.si = (this.si + 1) % SCARS], g = s.m.geometry, A = g.attributes.position, B = g.attributes.a, E = g.attributes.ends, off = .010 + this.si * .0006; let q = 0; s.t = 0; s.L = [];
    for (const r of L) { r.P = r.P.filter((h, i) => !i || h.p.distanceTo(r.P[i - 1].p) > .004); r.l = r.P.reduce((n, h, i) => i ? n + h.p.distanceTo(r.P[i - 1].p) : 0, 0); if (r.l < .05) continue; s.L.push(r); const sd = Math.random() * 9, m = r.P.length, dir = i => V().subVectors(r.P[i + 1].p, r.P[i].p).normalize(), W = h => ((big ? .17 : .10) + Math.min(h.t, 60) * .011) / 2; let x = 0;
      for (let i = 0; i + 1 < m && q < QUADS; i++, q++) { const d = dir(i), a = r.P[i], b = r.P[i + 1], l = a.p.distanceTo(b.p), side = (j, h) => { const o = V().crossVectors(r.n, d), e = j >= 0 && j + 1 < m ? dir(j) : null; if (!e || j === i) return o.multiplyScalar(W(h)); const c = d.dot(e); if (c < -.2) return o.multiplyScalar(W(h)); /* a sharp corner: just overlap */ return o.add(V().crossVectors(r.n, e)).normalize().multiplyScalar(W(h) / Math.sqrt((1 + c) / 2)); }, S0 = side(i - 1, a), S1 = side(i + 1, b);
        [[a, S0, x, -1], [a, S0, x, 1], [b, S1, x + l, -1], [b, S1, x + l, 1]].forEach(([h, o, X, k], j) => { const i4 = q * 4 + j; A.setXYZ(i4, h.p.x + o.x * k + r.n.x * off, h.p.y + o.y * k + r.n.y * off, h.p.z + o.z * k + r.n.z * off); B.setXYZW(i4, X, k, r.l, sd); E.setXY(i4, r.e0 ? 1 : 0, r.e1 ? 1 : 0); }); x += l; } }
    for (const a of [A, B, E]) a.needsUpdate = true; g.setDrawRange(0, q * 6); s.m.visible = q > 0; return s;
  }
  burst(p, x, n) {
    const fx = this.G.fx, z = .025 + Math.random() ** 3 * .15, k = 2 + Math.random() * 6.5; p.addScaledVector(n, .05); if (this.bits.length >= BITS) this.bits.shift();
    this.bits.push({ p: p.clone(), v: V(n.x * k + R(2.4), n.y * k + R(2.4) + 1.6, n.z * k + R(2.4)), q: new T.Quaternion().random(), w: V(R(), R(), R()).normalize(), ws: 4 + Math.random() * 14, s: z, t: 4 + Math.random() * 3, n: 0 }); if (Math.random() < .55) fx.puff(p, n, 2, 2.6, .20, .30); fx.sparks(p, n, 2, 9, null, true);
  }
  // ── every frame, in game time
  tick(dt, W, real = dt) { // the light of a cut never hangs in the air, even when time does
    if (this.later.length) this.later = this.later.filter(x => (x.t -= dt) > 0 || (x.f(), false)); for (const a of this.arcs) if (a.t < 1) { a.t += real; const U = a.m.material.uniforms, k = a.t / (a.big ? .42 : .2); U.r.value = a.big ? 2 + a.t * 260 : 1.6 + k * 2.6; U.w.value = a.big ? 3 + a.t * 60 : 1.8; U.f.value = Math.max(0, 1 - k); if (k >= 1) { a.t = 9; a.m.visible = false; } }
    for (const s of this.scars) if (s.t < 26) { s.t += dt; const U = s.m.material.uniforms; U.hot.value = Math.exp(-s.t * 1.7); U.k.value = cl((26 - s.t) / 3, 0, 1); if (s.t >= 26) s.m.visible = false; }
    if (this.bits.length) { this.bits = this.bits.filter(b => (b.t -= dt) > 0); this.bits.forEach((b, i) => { if (!b.rest) { b.v.y -= 20 * dt; const l = b.v.length() * dt; if (l > 1e-5) { v1.copy(b.v).normalize(); const h = W.ray(b.p, v1, l + b.s * .6); if (h && b.v.dot(h.n) < 0) { const k = b.v.dot(h.n); b.p.addScaledVector(v1, Math.max(h.t - b.s * .6, 0)); b.v.addScaledVector(h.n, -1.35 * k).multiplyScalar(.62); b.ws *= .55; if (++b.n > 5 || b.v.lengthSq() < .5 && h.n.y > .6) b.rest = true; } else b.p.addScaledVector(b.v, dt); } b.q.premultiply(q1.setFromAxisAngle(b.w, b.ws * dt)); } this.bm.setMatrixAt(i, m1.compose(b.p, b.q, v2.setScalar(b.s * Math.min(1, b.t * 2)))); }); this.bm.count = this.bits.length; this.bm.visible = this.bits.length > 0; this.bm.instanceMatrix.needsUpdate = true; } else if (this.bm.count) { this.bm.count = 0; this.bm.visible = false; }
  }
  // the look of it, in real time
  frame(dt, fin) {
    this.ink += ((this.on ? 1 : 0) - this.ink) * (1 - Math.exp(-(this.on ? 12 : 7) * dt)); if (!this.on && this.ink < .004) this.ink = 0; if (this.cut > 0) { this.ct = (this.ct || 0) + dt; if (this.ct > .075) this.cut *= Math.exp(-15 * dt); if (this.cut < .01) { this.cut = 0; this.ct = 0; } } fin.ink.value = this.ink; fin.cut.value = this.cut;
    if (ADMIN) this.G.bar.cool(3, cl(this.cd / (this.cd0 || 1), 0, 1)); const busy = this.on || this.line; if (!busy) { if (this.shown) { this.cv.style.display = 'none'; this.shown = false; } return; }
    const c = this.cv, x = this.cx, w = innerWidth, h = innerHeight; if (c.width !== w || c.height !== h) { c.width = w; c.height = h; } if (!this.shown) { c.style.display = 'block'; this.shown = true; } x.clearRect(0, 0, w, h); x.lineCap = x.lineJoin = 'round';
    if (this.on && this.pts.length) { const L = this.pts, path = () => { x.beginPath(); x.moveTo(...L[0]); for (const p of L) x.lineTo(...p); x.stroke(); }; for (const [s, l] of [['rgba(255,20,40,.16)', 13], ['rgba(255,40,60,.55)', 5], ['#fff', 1.8]]) { x.strokeStyle = s; x.lineWidth = l; path(); } const p = L[L.length - 1], r = 5 + Math.sin(performance.now() / 45) * 1.2; x.fillStyle = '#fff'; x.beginPath(); x.arc(...p, r * .6, 0, 7); x.fill(); x.strokeStyle = 'rgba(255,40,60,.8)'; x.lineWidth = 1.5; x.beginPath(); x.arc(...p, r * 1.8, 0, 7); x.stroke(); }
    const l = this.line; if (l) { l.t += dt; if (l.big) this.streak(x, l, w, h); else this.crescent(x, l); if (l.t > (l.big ? .42 : .17)) this.line = null; }
  }
  // light runs along the drawn line, then thins out
  streak(x, l, w, h) {
    const P = l.p, n = P.length - 1, go = Math.ceil(cl(l.t / .06, 0, 1) * n), fade = cl(1 - (l.t - .08) / .32, 0, 1) ** 1.6; for (const [c, k] of [['rgba(0,0,0,.5)', 17], ['rgba(230,14,36,.95)', 10], ['#fff', 5]]) { x.strokeStyle = c; for (let i = 0; i < go; i++) { const u = (i + .5) / n, t = k * fade * Math.min(1, .12 + Math.sin(Math.PI * u) ** .6); if (t < .15) continue; x.lineWidth = t; x.beginPath(); x.moveTo(...P[i]); x.lineTo(...P[i + 1]); x.stroke(); } }
  }
  crescent(x, l) { const k = l.t / .17, go = cl(k / .4, 0, 1), f = 1 - k, [ax, ay] = l.a, nx = -ay, ny = ax, s = ny < 0 ? 1 : -1, r = l.r, [cx, cy] = l.c, P = (u, o) => { const b = (1 - u * u) * r * .20 + o; return [cx + ax * u * r - nx * s * b, cy + ay * u * r - ny * s * b]; }; x.globalAlpha = f; for (const [c, t] of [['rgba(110,185,255,.55)', 52], ['#fff', 25]]) { x.fillStyle = c; x.beginPath(); const n = 22, e = -1 + 2 * go, s0 = -1 + 1.5 * Math.max(0, k - .25); for (let i = 0; i <= n; i++) x.lineTo(...P(s0 + (e - s0) * i / n, 0)); for (let i = n; i >= 0; i--) { const u = i / n; x.lineTo(...P(s0 + (e - s0) * u, -t * Math.sin(Math.PI * u ** 1.6) * f)); } x.fill(); } x.globalAlpha = 1; }
}
