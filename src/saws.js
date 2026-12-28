// The Ripsaw's blades: what they look like in the air, on the floor and stuck in a wall, and how they come back. The way out is an ordinary bullet (gun.js, rip) with spec.saw = 1.
// The way back: right click rips the cord, and every blade you have out tears loose and flies to your gun, through walls and through whoever stands in between. Nothing seeks a target.
// Everybody sees everybody's: only the pull is sent. Hits on the way back count on the computer of whoever pulled.
import * as T from 'three';
import { Quads } from './plasma.js'; import { Slash } from './carve.js'; import { bite } from './gore.js'; import { TUG } from './cards.js'; import { SAW } from './gun.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), R = (a = 1) => (Math.random() * 2 - 1) * a, cl = T.MathUtils.clamp, UP = V(0, 1, 0), damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), v1 = V(), v2 = V(), v3 = V(), v4 = V(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), m1 = new T.Matrix4();
const MAX = 84, BIG = 3.5, LIFE = 12, STAY = 6, CUTS = 900, EMBER = new T.Vector3(1.15, .52, .16), PULL = [.30, .95, 1.9]; // blades drawn at once, how much bigger than in the gun, seconds one stays in a wall, how many of one person stay, pieces of cut line, the light of a hot blade, the colour of the magnet
const N2 = 'float h2(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); } float n2(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1,0)),f.x),mix(h2(i+vec2(0,1)),h2(i+vec2(1,1)),f.x),f.y); }';
// what a spinning blade really looks like: a disc of streaks with a sharp, hot rim. a: heat, how fast (0..1), seed, alpha
export const blurMat = () => new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { t: { value: 0 } },
  vertexShader: 'attribute vec4 a; varying vec4 va; varying vec2 u; void main(){ u=position.xz; va=a; vec4 p=vec4(position,1.);\n#ifdef USE_INSTANCING\np=instanceMatrix*p;\n#endif\ngl_Position=projectionMatrix*modelViewMatrix*p; }',
  fragmentShader: `varying vec4 va; varying vec2 u; uniform float t; ${N2}
  void main(){ float r=length(u), g=atan(u.y,u.x); if(r>1.) discard; float k=va.y, s=t*41.+va.z*20.; vec2 c=vec2(cos(g+s*.31),sin(g+s*.31));
    float st=n2(vec2(r*46.+va.z*9.,2.))*.6+n2(vec2(r*17.,c.x*1.6+4.))*.4, gl=pow(.5+.5*cos(2.*g+1.1),7.)*.8+pow(.5+.5*cos(2.*g-1.3),16.)*.6; // rings polished into the steel, and the two shines that stand still while it turns
    float body=smoothstep(.20,.26,r)*smoothstep(.93,.88,r), teeth=smoothstep(.86,.90,r)*smoothstep(1.,.95,r), hub=smoothstep(.26,.22,r);
    vec3 col=vec3(.34,.37,.41)*(.35+.75*st)*body+vec3(.95,.97,1.)*gl*body*(.3+.7*st)+vec3(.85,.88,.92)*teeth*.55+vec3(.85,.34,.05)*hub*.7;
    float h=va.x; vec3 hot=mix(vec3(1.5,.22,.02),vec3(3.2,1.9,.75),smoothstep(.45,1.,h)); col=mix(col,hot,teeth*smoothstep(.02,.5,h)); col+=hot*h*(smoothstep(.55,1.,r)*smoothstep(1.,.96,r))*.55*(.6+.8*n2(vec2(r*30.,s*.7)));
    float al=(body*(.42+.3*st)+teeth*.55+hub*.65)*k*va.w; gl_FragColor=vec4(col*k*va.w*mix(.72,1.,h),al); }` });
export const discGeo = () => new T.RingGeometry(.0, 1, 48, 1).rotateX(-Math.PI / 2);
// the line a blade cuts into what it runs over: white, orange, red, then black, then gone
const cutMat = () => new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { t: { value: 0 } },
  vertexShader: 'attribute vec4 k; varying vec4 vk; void main(){ vk=k; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }',
  fragmentShader: `varying vec4 vk; uniform float t; ${N2}
  void main(){ float age=t-vk.z, y=abs(vk.x); if(age>9.) discard; float w=.30+.12*n2(vec2(vk.y*9.,1.)), g=smoothstep(w,w*.55,y), burr=smoothstep(.95,.35,y+(n2(vec2(vk.y*23.,vk.x*3.))-.5)*.7)*.55, h=exp(-age*1.25), f=1.-smoothstep(6.,9.,age);
    vec3 c=mix(vec3(.55,.05,.0),mix(vec3(2.1,.55,.06),vec3(3.4,2.3,1.1),smoothstep(.55,1.,h)),smoothstep(.05,.5,h))*h; float al=max(g*.92,burr)*f; gl_FragColor=vec4(vec3(.018)*al+c*(g+burr*.45*h)*f,al); }` });
export class Saws {
  constructor(G) {
    const S = G.scene; this.G = G; this.stuck = []; this.home = []; this.cd = 0; this.t = 0; this.spit = 0; this.took = new Map();
    this.parts = []; G.models.SawBlade.updateMatrixWorld(true); G.models.SawBlade.traverse(o => { if (!o.isMesh) return; const g = o.geometry.clone().applyMatrix4(o.matrixWorld), m = new T.InstancedMesh(g, o.material, MAX); m.count = 0; m.frustumCulled = false; m.castShadow = true; m.userData.shared = true; S.add(m); this.parts.push(m); });
    const g = discGeo(); this.a = new T.InstancedBufferAttribute(new Float32Array(MAX * 4), 4); this.a.setUsage(T.DynamicDrawUsage); g.setAttribute('a', this.a); this.disc = new T.InstancedMesh(g, blurMat(), MAX); this.disc.count = 0; this.disc.frustumCulled = false; this.disc.renderOrder = 5; S.add(this.disc);
    const c = new T.BufferGeometry(), ix = new Uint32Array(CUTS * 6); this.cp = new T.BufferAttribute(new Float32Array(CUTS * 12), 3); this.ck = new T.BufferAttribute(new Float32Array(CUTS * 16).fill(-99), 4); for (let i = 0; i < CUTS; i++) ix.set([0, 1, 2, 2, 1, 3].map(k => k + i * 4), i * 6); c.setAttribute('position', this.cp); c.setAttribute('k', this.ck); c.setIndex(new T.BufferAttribute(ix, 1)); this.ci = 0; this.cut = new T.Mesh(c, cutMat()); this.cut.frustumCulled = false; this.cut.renderOrder = 2; S.add(this.cut); c.setDrawRange(0, 0);
    this.q = new Quads(S, 700, PULL, [2.2, 2.9, 3.6]);
  }
  warm(show) { for (const m of [...this.parts, this.disc]) { m.count = 1; m.setMatrixAt(0, m1.makeTranslation(0, -50, 0)); m.instanceMatrix.needsUpdate = true; show(m); } this.cut.geometry.setDrawRange(0, 6); show(this.cut); this.q.begin(.01); this.q.put(0, V(), V(), .1, PULL, 1); this.q.put(3, V(), V(1, 0, 0), .1, PULL, 1); this.q.end(); }
  clear() { this.stuck.length = this.home.length = 0; this.cd = 0; this.ck.array.fill(-99); this.ck.needsUpdate = true; this.ci = this.cn = 0; this.cut.geometry.setDrawRange(0, 0); this.q.clear(); for (const m of [...this.parts, this.disc]) m.count = 0; }
  get St() { return this.G.rules()?.St; }
  // my own blades that can be called: in a wall, or still on their way
  mine() { return this.stuck.filter(s => !s.who && !s.gone).length + this.G.bullets.list.filter(b => b.live && b.own && b.main && !b.held).length; }
  // ── on the way out
  look(b) { return b.lk ||= { ax: V().copy(b.up || UP).applyAxisAngle(b.d, R(.22)).normalize(), a: Math.random() * 6, hot: 0, sp: 0, cut: null, gs: b.s }; }
  met(kind, h, b) { // what a flying blade tells about its way
    const G = this.G, F = G.fx, L = this.look(b), n = h.n, small = b.spec.tiny || 1; if (kind === 'touch' || kind === 'climb') { L.hot = Math.max(L.hot, .55); this.spray(h.p, n, b.d, kind === 'climb' ? 16 : 11, 9); G.view.flash(h.p, .5); G.au.playAt('rip_touch', small, h.p, G.cam, 45); if (kind === 'climb') F.ring(h.p, n, .5, 0xffb060, .16, .6); }
    if (kind === 'bounce') { L.hot = 1; this.spray(h.p, n, b.d, 26, 13); F.ring(h.p, n, .85, 0xffc27a, .22, .9); F.ring(h.p, n, .4, 0xffffff, .12, 1); G.view.flash(h.p, 1.1); G.bullets.hole(h.p, n, b, h.box); G.au.playAt('rip_bounce', small, h.p, G.cam, 70); L.ax.addScaledVector(V(R(), R(), R()), .5).normalize(); if (h.p.distanceTo(G.cam.position) < 12) G.C.shake += .05; }
    if (kind === 'wall') this.bite(h, b, L, small); if (kind === 'target') { L.hot = Math.max(L.hot, .3); G.au.playAt('rip_flesh', small, h.p, G.cam, 60); } if (kind === 'gone') this.puff(h.p, 6); if (kind === 'portal') L.cut = null;
  }
  bite(h, b, L, small) {
    const G = this.G, F = G.fx, n = h.n; this.spray(h.p, n, b.d, 20, 10); F.puff(h.p, n, 6, 2.2, .10, .22); G.view.flash(h.p, .8); G.au.playAt('rip_bite', small, h.p, G.cam, 70); if (!b.main || h.box?.off) { this.puff(h.p, 8); return; } // splinters and little ones break
    const ax = V().crossVectors(n, b.d); if (ax.lengthSq() < .01) ax.copy(L.ax).addScaledVector(n, -L.ax.dot(n)); if (ax.lengthSq() < .01) ax.crossVectors(n, UP).lengthSq() < .01 && ax.set(1, 0, 0); ax.normalize(); const who = b.own ? null : b.who;
    const all = this.stuck.filter(s => s.who === who && !s.gone), most = Math.max(STAY, who ? 0 : G.gun.cap); if (all.length >= most) all[0].t = Math.max(all[0].t, LIFE); this.stuck.push({ p: h.p.clone().addScaledVector(n, .055), n: n.clone(), d: b.d.clone(), ax, a: L.a, sp: 1, hot: Math.max(L.hot, .8), t: 0, who, r: this.size(b), bp: h.box?.bp }); this.slit(h.p, n, V().crossVectors(ax, n).normalize(), .17);
  }
  slit(p, n, d, l) { this.line(v3.copy(p).addScaledVector(d, -l).clone(), v4.copy(p).addScaledVector(d, l).clone(), n, .055, 0); }
  line(a, b, n, w, s) { const i = this.ci, X = v1.copy(b).sub(a).normalize().cross(n).normalize().multiplyScalar(w), P = this.cp, K = this.ck, t = this.t, l = s + a.distanceTo(b); this.ci = (i + 1) % CUTS; let j = i * 4; for (const [p, y] of [[a, s], [b, l]]) for (const e of [-1, 1]) { P.setXYZ(j, p.x + X.x * e + n.x * .008, p.y + X.y * e + n.y * .008, p.z + X.z * e + n.z * .008); K.setXYZW(j, e, y, t, 0); j++; } for (const [A, k] of [[P, 12], [K, 16]]) { A.addUpdateRange(i * k, k); A.needsUpdate = true; } this.cn = Math.min(CUTS, Math.max(this.cn || 0, i + 1)); this.cut.geometry.setDrawRange(0, this.cn * 6); return l; }
  puff(p, k) { for (let i = 0; i < k; i++) this.G.fx.glow.add({ x: p.x, y: p.y, z: p.z, vx: R(4), vy: R(4) + 1, vz: R(4), g: 9, drag: 2, st: .03, size: .016, r: 3, gr: 2.2, b: 1.5, life: .2 + .3 * Math.random() }); }
  // sparks thrown back from where steel meets wall
  spray(p, n, d, count, sp) { if (this.spit > 110) return; this.spit += count; const F = this.G.fx.glow; for (let i = 0; i < count; i++) { const s = sp * (.25 + Math.random()), h = Math.random(); F.add({ x: p.x, y: p.y, z: p.z, vx: (-d.x * .75 + n.x * (.25 + .7 * h) + R(.30)) * s, vy: (-d.y * .75 + n.y * (.25 + .7 * h) + R(.30)) * s, vz: (-d.z * .75 + n.z * (.25 + .7 * h) + R(.30)) * s, g: 17, drag: .8, size: .008 + .010 * Math.random(), st: .042, r: 4.2 + 2 * h, gr: 1.5 + 2.4 * h, b: .25 + 1.3 * h * h, life: .18 + Math.random() * .55 }); } }
  size(b) { return BIG * (b.spec.tiny || 1) * (.8 + this.G.bullets.width(b) * 1.33); }
  // leaving the gun: a fan of sparks, a ring, blue lightning along the rails
  launch(p, d, vel, far) { const G = this.G, F = G.fx; G.view.flash(p, 1.15); F.ring(v1.copy(p).addScaledVector(d, .30).clone(), d, .42, 0xffb878, .16, .7); F.sparks(p, d, 9, 14, vel); if (far) F.glow.add({ x: p.x, y: p.y, z: p.z, size: .24, grow: -1.6, r: 5, gr: 2.6, b: .9, life: .07 }); for (let i = 0; i < 4; i++) F.dust.add({ x: p.x, y: p.y, z: p.z, vx: d.x * (2 + i) + vel.x + R(.5), vy: d.y * (2 + i) + vel.y + .5, vz: d.z * (2 + i) + vel.z + R(.5), drag: 5, size: .025, grow: .30, r: .70, gr: .72, b: .75, a: .16, life: .35 + Math.random() * .3 }); }
  // someone it finishes comes apart along the blade
  halves(h, b, dmg) { const G = this.G, L = G.rules(), r = L.R.get(h.id); if ((r?.hp ?? 999) > dmg * 1.05) return undefined; return this.halve(h.id, h.p, h.d, this.look(b).ax); }
  halve(id, p, d, ax) { const G = this.G, b = G.sword.bodies().find(b => (b.id ?? 't' + b.t?.i) === id); if (!b) return undefined; try { const m = V().copy(d).normalize(), x = V().crossVectors(ax, m); if (x.lengthSq() < .02) return undefined; x.normalize(); const S = Slash.from(V().copy(p).addScaledVector(m, -1.5), [-.55, -.28, 0, .28, .55].map(a => m.clone().multiplyScalar(Math.cos(a)).addScaledVector(x, Math.sin(a)))), f = bite(S, b.m, b.geo); return f ? [f.pack(b.pos)] : undefined; } catch (e) { console.warn('saw cut', e); return undefined; } }
  // ── the way back
  pull() { // right click
    const G = this.G, O = G.rules(); if (this.cd > 0 || !O) return false; const n = this.mine(); if (!n) { this.cd = .3; G.au.play('rip_none'); G.vm.rip.tug(false); return false; } this.cd = .75; if (G.gun.reload) G.gun.reload = null; G.gun.cd = Math.max(G.gun.cd, .34); G.gun.buf = 0; G.vm.rip.tug(true); G.body.toss?.(); G.au.play('rip_cord'); this.took = new Map(); this.call(null); if (O.linked && O.level) O.net.all('q', ['r', O.S.round]); return true;
  }
  theirs(r, m) { if (r.dead || m.length !== 2 || G0(r) > this.t) return; r.sawT = this.t + .5; r.av.toss?.(); this.G.au.playAt('rip_cord', .8, r.av.pos, this.G.cam, 45); this.call(r.id, r); }
  call(who, r) {
    const G = this.G; let i = 0; const go = (p, v, ax, a, size, stuck) => { this.home.push({ p: p.clone(), v, ax: ax.clone(), a, r: size, who, av: r?.av, t: 0, wait: .05 + .035 * i++, hot: stuck ? .3 : .8, thru: new Set(), tr: [], fromWall: stuck, n: stuck || null }); };
    for (const s of this.stuck) if (s.who === who && !s.gone) { s.gone = true; go(s.p, V().copy(s.n).multiplyScalar(5), s.ax, s.a, s.r, s.n); } this.stuck = this.stuck.filter(s => !s.gone);
    for (const b of G.bullets.list) if (b.live && b.main && b.spec.saw && !b.held && (who ? b.who === who : b.own)) { b.live = false; b.fade = Math.min(b.fade, .4); const L = this.look(b); go(b.p, V().copy(b.d).multiplyScalar(b.spec.speed * .35), L.ax, L.a, this.size(b), null); }
  }
  hand(h, out) { const G = this.G; return h.who ? out.copy(h.av.muzzle) : G.vm.shown === 'rip' ? G.vm.gunMuzzle(G.cam, out) : out.copy(G.P.pos).setY(G.P.pos.y + G.P.height * .7); }
  fly(h, dt) { // one blade on its way home
    const G = this.G, St = h.who ? h.av && G.rules()?.R.get(h.who)?.St : this.St, fast = St?.rush2 || 1; if (h.who && !h.av?.vis || !St?.rip) return this.puff(h.p, 6), false; if ((h.wait -= dt) > 0) { h.a += dt * 14; h.p.addScaledVector(v1.set(R(), R(), R()), .012); if (Math.random() < .5) this.spray(h.p, h.n || UP, v2.set(0, 0, 0), 1, 5); return true; } if (h.fromWall) { this.spray(h.p, h.fromWall, v2.copy(h.fromWall).negate(), 12, 8); G.fx.puff(h.p, h.fromWall, 4, 2, .08, .2); G.au.playAt('rip_loose', 1, h.p, G.cam, 40); h.fromWall = null; }
    h.t += dt; const to = this.hand(h, v1).clone(), D = v2.copy(to).sub(h.p), L = D.length(), k = Math.min(8 + 46 * h.t, 60), sp = Math.min(18 + 165 * h.t, 78) * fast; D.divideScalar(L || 1); h.v.normalize().lerp(D, 1 - Math.exp(-k * dt)).normalize().multiplyScalar(sp); const step = Math.min(sp * dt, L), last = L <= step + .35 || h.t > 2.4, dir = last ? D.clone() : V().copy(h.v).normalize(), a = h.p.clone();
    if (!h.who) this.hits(h, a, dir, last ? L : step); h.p.copy(last ? to : a.addScaledVector(dir, step)); h.tr.unshift(h.p.clone()); if (h.tr.length > 9) h.tr.pop(); if (!last) return true;
    const F = G.fx; if (h.who) { F.sparks(to, UP, 8, 5); G.au.playAt('rip_catch', .7, to, G.cam, 35); h.av.kick?.(); return false; } const g = G.gun, room = g.kind === 'rip' && g.mag < g.cap; if (room) g.mag++; if (g.kind === 'rip') { G.vm.rip.catch(room); G.au.play('rip_catch', 1); G.C.shake += .05; G.C.recV += .16; } return false;
  }
  hits(h, p, d, len) { // whoever is in between
    const O = this.G.rules(), G = this.G; if (!O?.ray || O.down) return; const b = { spec: { rad: .26 }, s: 0, own: true, thru: h.thru, vol: -2 }; for (let i = 0; i < 6; i++) { const t = O.ray(p, d, len, b); if (!t) return; h.thru.add(t.id); const n = this.took.get(t.id) || 0, St = this.St, r = O.R.get(t.id), at = V().copy(p).addScaledVector(d, t.t), dmg = TUG * St.dmg * St.tug * .5 ** n; this.took.set(t.id, n + 1); G.gore.hit(at, d, t.zone, .8); G.au.playAt('rip_flesh', 1, at, G.cam, 60); h.hot = Math.max(h.hot, .4); O.strike(t.id, 'body', dmg, at, d, { saw: 1, fans: (r?.hp ?? 999) <= dmg * 1.05 ? this.halve(t.id, at, d, h.ax) : undefined, col: '#7fd4ff', kick: 3, plain: true, ...(St.cinder && !n && { fx: [['burn', 15 * St.cinder ** .7]] }) }); }
  }
  // seen from behind a flat disc is a thin line, so they fly leaning over and wobble a little
  lean(ax, d, ride, t) { const o = V().copy(ax).addScaledVector(d, ride ? -.62 : -.85); if (ride) o.addScaledVector(ride, .28 + .10 * Math.sin(t * 31)); else o.addScaledVector(v3.crossVectors(ax, d), .14 * Math.sin(t * 19)); return o.normalize(); }
  // ── every frame
  put(p, ax, a, r, hot, spin, al = 1) { // spin 0..1: from a blade you can count the teeth of to a blur
    const i = this.i; if (i >= MAX) return; q1.setFromUnitVectors(UP, ax); q2.setFromAxisAngle(UP, a); q1.multiply(q2); m1.compose(p, q1, v3.setScalar(r)); for (const m of this.parts) m.setMatrixAt(i, m1); m1.compose(p, q1, v3.setScalar(r * .0735)); this.disc.setMatrixAt(i, m1); this.a.setXYZW(i, hot, spin, (i * .37) % 1, al); this.i++;
  }
  update(dt, bullets, cam) {
    const G = this.G; this.t += dt; this.cd -= dt; this.spit = Math.max(0, this.spit - dt * 900); this.i = 0; this.disc.material.uniforms.t.value = this.t; this.cut.material.uniforms.t.value = this.t; let near = null, nd = 1e9, ns = 0, all = 0; const see = (p, k) => { const D = p.distanceTo(cam.position) / k; if (D < nd) { nd = D; near = p.clone(); ns = k; } }; this.q.begin(dt);
    for (const b of bullets.list) { if (!b.spec.saw || b.hush || !b.live) continue; all++; const L = this.look(b), p = bullets.at(b, V()), r = this.size(b); L.sp = Math.min(1, L.sp + dt * 9);
      const want = b.ride ? v1.crossVectors(b.ride, b.d).normalize() : v1.copy(L.ax).addScaledVector(b.d, -L.ax.dot(b.d)).normalize(); if (want.lengthSq() > .5) { if (want.dot(L.ax) < 0) want.negate(); L.ax.lerp(want, 1 - Math.exp(-26 * dt)).normalize(); } L.a += dt * 34; L.hot = damp(L.hot, b.ride ? .95 : .22, b.ride ? 7 : 1.6, dt);
      if (b.ride && !b.held) { const g = V().copy(p).addScaledVector(b.ride, -SAW.hover), w = .040 * r / BIG; if (L.cut && L.cn.dot(b.ride) > .98) { const D = L.cut.distanceTo(g); if (D > .22) { L.cs = this.line(L.cut, g, b.ride, w, L.cs || 0); L.cut = g; } } else { L.cut = g; L.cn = b.ride.clone(); } L.k = (L.k || 0) + (b.s - (L.ls ?? b.s)); while (L.k > .14) { L.k -= .14; this.spray(v4.copy(g).addScaledVector(b.d, -L.k), b.ride, b.d, 3, 10); } } else L.cut = null; L.ls = b.s;
      this.put(p, this.lean(L.ax, b.d, b.ride, b.t), L.a, r, L.hot, L.sp * .92); see(p, b.ride ? 1.6 : 1); this.q.put(0, p, p, .24 + .14 * L.hot, [1.1, .42, .08], (.10 + .55 * L.hot) * (b.spec.tiny || 1)); }
    for (const s of this.stuck) { s.t += dt; s.sp = damp(s.sp, 0, 5.5, dt); s.a += dt * 34 * s.sp; s.hot = damp(s.hot, 0, 1.1, dt); const wob = Math.sin(s.t * 74) * .20 * Math.exp(-s.t * 7.5), out = cl((s.t - LIFE) / .35, 0, 1); if (out >= 1 || s.bp?.gone) { s.gone = true; this.puff(s.p, 5); continue; } v2.copy(s.ax).applyAxisAngle(s.n, wob); if (s.sp > .12 && Math.random() < dt * 60 * s.sp) this.spray(v4.copy(s.p).addScaledVector(s.n, -.05), s.n, v1.crossVectors(s.ax, s.n), 2, 8); if (s.t < 1.6 && Math.random() < dt * 9) G.fx.dust.add({ x: s.p.x, y: s.p.y, z: s.p.z, vx: R(.1), vy: .5, vz: R(.1), drag: 1, size: .03, grow: .22, r: .6, gr: .6, b: .62, a: .16, life: .9 }); this.put(s.p, v2.clone(), s.a, s.r * (1 - out), s.hot, cl(s.sp * 1.3, 0, .9)); }
    this.stuck = this.stuck.filter(s => !s.gone);
    this.home = this.home.filter(h => { const on = this.fly(h, dt); if (!on) return false; const T0 = h.wait > 0; h.a -= dt * 38; h.hot = damp(h.hot, .25, 2, dt); if (!T0) { v1.copy(h.v).normalize(); const w = v2.copy(h.ax).addScaledVector(v1, -h.ax.dot(v1)); if (w.lengthSq() > .01) h.ax.lerp(w.normalize(), 1 - Math.exp(-14 * dt)).normalize(); } this.put(h.p, T0 ? h.ax : this.lean(h.ax, V().copy(h.v).normalize(), null, h.t), h.a, h.r, h.hot, T0 ? .25 : .95); see(h.p, .9);
      this.q.put(0, h.p, h.p, .42, PULL, .55); const P = h.tr; for (let i = 0; i + 1 < P.length; i++) { const far = cl((P[i].distanceTo(cam.position) - 1.2) / 5, 0, 1); if (far) this.q.put(3, P[i], P[i + 1], .034 * (1 - i / P.length), PULL, .5 * far * (1 - i / P.length)); } if (!T0 && Math.random() < dt * 24) { const to = this.hand(h, V()); if (to.distanceTo(h.p) < 26) this.q.bolt(to, h.p, .020, .07, .07); } return true; });
    this.q.end(); const n = this.i; for (const m of [...this.parts, this.disc]) { m.count = n; if (n) m.instanceMatrix.needsUpdate = true; } if (n) this.a.needsUpdate = true;
    if (near && (all || this.home.length)) G.view.glow(near, ns > 1 ? .85 : .5, EMBER); G.au.saw?.(all || this.home.length ? near : null, cam, ns > 1);
  }
  hud(on) { // how many blades are out there
    const el = document.querySelector('#saws'); if (!el) return; if (this.hon !== on) { this.hon = on; el.className = on ? 'on' : ''; } if (!on) return; const n = this.mine(); if (n === this.hn) return; el.innerHTML = '<u></u>'.repeat(Math.min(n, 15)) + (n ? '<b>CALL BACK</b>' : ''); this.hn = n;
  }
}
const G0 = r => r.sawT || 0;
