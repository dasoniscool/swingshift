// Boogie Woogie, the admin's fifth slot. Clap at someone, however far away, and the two of you have traded places the moment the hands meet.
// Clap at one person and flick onto another, and those two trade places while you stay where you are.
// Everyone's copy can show it and be moved by it; only the admin file can do it.
import * as T from 'three'; import { ADMIN } from './sword.js'; import { V, UP, TAU, cl, R } from './spells.js'; import { BODY } from './targets.js';
export const MEET = .050, AGAIN = .30, FLICK = .42, LATE = .45; // when the palms touch; when you can clap again; how long a flick may take; how long after a swap it still counts
const BLUE = '#2f8bff', PARTS = BODY.PARTS.filter(k => k !== 'DEyes'), GHOSTS = 6, FLAMES = 10, v1 = V(), v2 = V(), v3 = V(), m0 = new T.Matrix4(), q0 = new T.Quaternion(), num = (...a) => a.every(Number.isFinite), f2 = n => +n.toFixed(2);
const NOISE = 'float h2(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); } float ns(vec2 p){ vec2 i=floor(p),f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h2(i),h2(i+vec2(1.,0.)),f.x),mix(h2(i+vec2(0.,1.)),h2(i+vec2(1.,1.)),f.x),f.y); } float fb(vec2 p){ return ns(p)*.55+ns(p*2.1+7.3)*.29+ns(p*4.3+1.7)*.16; }';
// Cursed energy: tongues of blue flame with a white heart and a near-black edge. One picture for bodies and for hands
export const flameMat = () => new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { t: { value: 0 }, a: { value: 0 }, sd: { value: 0 }, body: { value: 1 } }, vertexShader: 'varying vec2 u; void main(){ u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: `varying vec2 u; uniform float t,a,sd,body; ${NOISE} void main(){ vec2 p=vec2(u.x*2.-1.,u.y); float y=p.y, n=fb(vec2(p.x*2.6+sd,y*3.2-t*3.6)), m=fb(vec2(p.x*5.5-sd,y*6.-t*6.2)); p.x+=(n-.5)*.75*smoothstep(.05,.8,y); float w=mix(.66,.10,pow(y,1.25))*smoothstep(-.02,.13,y), d=abs(p.x)/max(w,.001); float f=(1.-d*.72)*(1.25-y*.95)+(n-.5)*1.05+(m-.5)*.55; f-=(1.-min(a,1.))*.9;
    float hole=body*smoothstep(.62,.05,length(vec2(p.x*1.7,(y-.36)*1.5))); f-=hole*.42; float edge=smoothstep(.10,.24,f), mid=smoothstep(.20,.46,f), hot=smoothstep(.66,1.15,f); vec3 c=vec3(.004,.012,.07)*edge; c=mix(c,vec3(.006,.10,.80),mid); c=mix(c,vec3(.16,.62,1.7),hot); c+=vec3(.03,.24,.9)*pow(max(m,0.),3.)*mid*1.6; float fade=smoothstep(1.,.82,abs(u.x*2.-1.))*smoothstep(1.,.86,u.y); float al=edge*fade*min(a*1.4,1.); gl_FragColor=vec4(c*al,al*mix(.85,.72,mid)); }` });
const decode = b => new OfflineAudioContext(1, 48000, 48000).decodeAudioData(b.buffer);
const quad = () => new T.PlaneGeometry(1, 1).translate(0, .5, 0);

export class Boogie {
  constructor(G) {
    this.G = G; this.tapes = new Map(); const S = G.scene; this.flames = Array.from({ length: FLAMES }, (_, i) => { const m = new T.Mesh(quad(), flameMat()); m.material.uniforms.sd.value = i * 3.7; m.visible = false; m.frustumCulled = false; S.add(m); return { m, t: 9, life: 1, at: null }; }); this.fi = 0; this.aura = this.flames.pop(); this.auraA = 0;
    // the shape of whoever just left, burning away
    this.gm = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { t: { value: 0 } }, vertexShader: `attribute float age; varying float g; varying vec3 n,e,w; ${NOISE} void main(){ g=age; vec4 q=instanceMatrix*vec4(position,1.); vec3 N=normalize(mat3(instanceMatrix)*normal); float k=fb(q.xz*2.+q.y*1.3); q.xyz+=N*(.012+age*.10)*(.4+k)+vec3(0.,age*age*(.5+k*1.5),0.); q=modelMatrix*q; w=q.xyz; n=N; e=cameraPosition-w; gl_Position=projectionMatrix*viewMatrix*q; }`, fragmentShader: `varying float g; varying vec3 n,e,w; uniform float t; ${NOISE} void main(){ float f=1.-abs(dot(normalize(n),normalize(e))), k=fb(vec2(w.x+w.z,w.y)*4.5-vec2(0.,t*1.6)), d=k-g*1.05+.12; if(d<0.) discard; float rim=smoothstep(.10,.0,d); vec3 c=vec3(.02,.20,1.2)*(.20+pow(f,1.8)*1.6)+vec3(.35,1.0,2.6)*(rim*.8+pow(f,5.)*.6)+vec3(.5,.9,1.6)*exp(-g*18.); gl_FragColor=vec4(c*(1.-g*.6),1.); }` });
    this.ghosts = Array.from({ length: GHOSTS }, () => ({ t: 9, m: null })); this.gi = 0; this.gmesh = null; this.reset(); if (ADMIN) this.load();
  }
  reset() { this.c = null; this.cd = 0; this.n = 0; this.pf = false; this.w = 0; this.last = null; this.curse = 0; this.mark = null; this.auraA = 0; this.later = []; for (const f of [...this.flames, this.aura]) { f.t = 9; f.m.visible = false; } for (const g of this.ghosts) g.t = 9; this.drawGhosts(); }
  warm(show) { this.build(); for (const m of this.gmesh) { m.count = 1; show(m); } show(this.flames[0].m); }
  build() { if (this.gmesh) return; const T2 = this.G.targets; this.gmesh = PARTS.map(k => { const s = T2.mesh[k][1].geometry, g = new T.BufferGeometry(); for (const n of ['position', 'normal']) g.setAttribute(n, s.attributes[n]); if (s.index) g.setIndex(s.index); const age = new T.InstancedBufferAttribute(new Float32Array(GHOSTS), 1); g.setAttribute('age', age); const m = new T.InstancedMesh(g, this.gm, GHOSTS); m.count = 0; m.visible = false; m.frustumCulled = false; m.userData.k = k; this.G.scene.add(m); return m; }); }

  // ── whom are you looking at
  who(b) { return b.id ?? b.t; }
  pick(o, d, skip, wide = .075) {
    let best = null, s0 = wide; for (const b of this.G.sword.bodies()) { if (skip && this.who(b) === this.who(skip)) continue; const s = b.t ? 1 : b.av.size, c = v1.copy(b.pos); c.y += 1.05 * s; const D = v2.copy(c).sub(o), L = D.length(); if (L < .4) continue; D.divideScalar(L); const a = Math.max(0, D.angleTo(d) - Math.atan(.55 * s / L)) + L * 1e-6; if (a >= s0) continue; if (!this.sees(o, c, L) && !this.sees(o, v3.copy(b.pos).setY(b.pos.y + 1.72 * s), L)) continue; s0 = a; best = b; } return best;
  }
  sees(o, p, L) { const d = v3.copy(p).sub(o); L = d.length(); return !this.G.W.ray(o, d.divideScalar(L), L - .3, { glass: false }); }
  me() { const G = this.G, b = G.body3(); return { me: true, id: 'me', pos: G.P.pos, m: b.m, av: b }; }

  // ── the clap itself
  update(dt, inp, ready, alive) {
    if (!ADMIN) return; const G = this.G, L = G.rules(), d = G.cam.getWorldDirection(V()), o = G.cam.position; this.cd -= dt; const w = this.last ? this.last.angleTo(d) / Math.max(dt, .001) : 0; this.last = d.clone(); this.w += (w - this.w) * (1 - Math.exp(-40 * dt));
    const ok = ready && alive && !(L && L === G.mp && !L.fighting); if (!ok) { this.c = null; this.mark = null; this.pf = !!inp.fire; return; }
    if (inp.fire && !this.pf && this.cd <= 0) this.start(o, d); this.pf = !!inp.fire; this.mark = this.c && !this.c.done ? this.c.A : this.pick(o, d); const c = this.c; if (!c) return; c.t += dt;
    const turned = c.d.angleTo(d), still = this.w < 3.2;
    if (!c.done) { if (c.t < MEET) return; if (!c.met) { c.met = true; this.sound(); this.send([]); } if (!c.A) { this.c = null; return; }
      const flick = this.w > 2.2 || turned > .09; if (flick) { const B = this.pick(o, d, c.A); if (B && still) { this.swap([[c.A, B.pos], [B, c.A.pos]]); this.c = null; return; } if (c.t < FLICK) return; }
      c.home = G.P.pos.clone(); c.there = c.A.pos.clone(); c.eye = o.clone(); this.swap([[this.me(), c.there], [c.A, c.home]]); c.done = true; c.t = 0; return; }
    // already traded, and the view moves on to somebody else: then it was meant for those two
    if (c.t > LATE) { this.c = null; return; } if (turned > .11 && still) { const B = this.pick(o, d, c.A) || c.t < .30 && this.pick(c.eye, d, c.A); if (B) { this.swap([[this.me(), c.home], [c.A, B.pos], [B, c.there]]); this.c = null; } }
  }
  start(o, d) { const A = this.pick(o, d); this.cd = AGAIN; this.c = { t: 0, A, d: d.clone(), done: false }; this.G.vm.clap(this.n++, !!A); this.G.body3().clap?.(); }
  // moves: [who, where to]. Everything is read before anything moves
  swap(moves) {
    const G = this.G, L = G.rules(), M = moves.map(([b, to]) => ({ b, from: b.pos.clone(), to: to.clone() })); const mine = M.find(m => m.b.me)?.to; for (const { b, from } of M) this.leave(b.m, from, mine && from.distanceTo(mine) < 2); this.link(M); for (const { b, to } of M) { if (b.me) this.put(to); else if (b.t) { b.t.pos.copy(to); b.t.kv = V(0, .4, 0); } else this.hop(L.R.get(b.id), to); }
    for (const { b, to } of M) this.arrive(b.me ? () => G.P.pos : b.t ? () => b.t.pos : () => b.av.pos, b.me); this.send(M.map(({ b, to }) => [b.me ? G.mp.me : b.id, f2(to.x), f2(to.y), f2(to.z)])); this.boom(M.some(m => m.b.me)); this.G.vm.clapped?.();
  }
  send(l) { const G = this.G, L = G.rules(); if (L && L === G.mp && L.net) L.net.all('e', { k: 'bw', r: L.S.round, l }); }
  // you are somewhere else now, with the speed and the view you had
  put(q) { const P = this.G.P; if (P.hook.state === 'on') P.release(false); P.pos.copy(q); P.vel.y = Math.max(P.vel.y, .5); P.onGround = P.sliding = false; P.noSnap = .08; P.mantle = null; P.tp++; this.G.jumped(); }
  // another player: shown there at once, until their own news says so
  hop(r, q) { if (!r) return; r.hop = { p: q.clone(), tp: r.buf.at(-1)?.tp, till: performance.now() + 700 }; r.av.pos.copy(q); }
  // ── somebody else clapped
  theirs(r, d) {
    const G = this.G, O = G.mp; if (!Array.isArray(d.l) || d.l.length > 3) return; r.av.clap(); const M = []; for (const e of d.l) { if (!Array.isArray(e) || !num(e[1], e[2], e[3])) return; const to = V(e[1], e[2], e[3]); if (to.length() > 700) return; const me = e[0] === O.me, x = me ? null : O.R.get(e[0]); if (!me && !x || me && O.down) continue; M.push({ me, x, to, m: me ? G.body3().m : x.av.m, from: (me ? G.P.pos : x.av.pos).clone() }); }
    if (!d.l.length) { const c = this.tapes.get(r.id)?.b; c ? G.au.clipAt(c, r.av.pos, G.cam) : G.au.playAt('clap', 1, r.av.pos, G.cam, 170, .30); } const mine = M.find(m => m.me)?.to; for (const m of M) this.leave(m.m, m.from, mine && m.from.distanceTo(mine) < 2); this.link(M); for (const m of M) { if (m.me) { if (O.fighting) this.put(m.to); } else this.hop(m.x, m.to); this.arrive(m.me ? () => G.P.pos : () => m.x.av.pos, m.me); } if (M.length) this.boom(M.some(m => m.me));
  }

  // ── what it looks like
  leave(m, from, inside) { if (inside) return; /* your own eyes are there now */ const g = this.ghosts[this.gi = (this.gi + 1) % GHOSTS]; g.t = 0; g.m = Object.fromEntries(PARTS.map(k => [k, m[k].clone()])); const G = this.G, S = G.spells, p = from.clone().setY(from.y + 1); this.flame(() => from, .55, 1.0); for (let i = 0; i < 26; i++) { const a = Math.random() * TAU, r = .15 + Math.random() * .4; G.fx.glow.add({ x: p.x + Math.cos(a) * r, y: from.y + Math.random() * 1.9, z: p.z + Math.sin(a) * r, vx: Math.cos(a) * 1.6 + R(1), vy: 2 + Math.random() * 5, vz: Math.sin(a) * 1.6 + R(1), g: -2, drag: 2.4, st: .02, size: .03 + Math.random() * .03, r: .3, gr: 1.5, b: 5, life: .4 + Math.random() * .5 }); } S.disc(8, S.ground(from.clone().setY(from.y + .4), 3), UP, 2.3, BLUE, .4); }
  arrive(at, me) { const G = this.G, S = G.spells, p = at().clone(), c = p.clone().setY(p.y + 1.05); if (!me) this.flame(at, .95, 1.25); S.disc(6, S.ground(p.clone().setY(p.y + .4), 3), UP, 1.7, BLUE, .8); if (!me) S.glow(c, [.12, .5, 2], 1.5, .14); if (!me) S.dome(0, c, 1.7, BLUE, .32); for (let i = 0; i < 5; i++) { const a = i / 5 * TAU + Math.random(), r = 1.0 + Math.random() * 1.2; S.bolt(p.clone().add(V(Math.cos(a) * .25, .3 + Math.random() * 1.5, Math.sin(a) * .25)), p.clone().add(V(Math.cos(a) * r, .05 + Math.random() * .9, Math.sin(a) * r)), { col: [.25, 1.1, 4.5], w: .030, life: .18 + Math.random() * .16 }); } }
  // a hair of light between the two places, there and gone
  link(M) { const S = this.G.spells; for (const { from, to } of M) { const a = from.clone().setY(from.y + 1.1), b = to.clone().setY(to.y + 1.1); if (a.distanceTo(b) < 1) continue; S.add(.20, (dt, k) => S.seg(a, b, [.3, 1.3, 5], .035 * (1 - k), 1 - k)); } }
  flame(at, life, big) { const f = this.flames[this.fi = (this.fi + 1) % this.flames.length]; f.at = at; f.life = life; f.big = big; f.t = 0; f.m.visible = true; }
  boom(me) { const G = this.G; this.curse = me ? 1 : .45; if (!me) return; G.C.punch += 9; G.C.shake += .22; }
  async load() { try { let b; if (window.__BOOGIE) b = Uint8Array.from(atob(window.__BOOGIE), c => c.charCodeAt(0)); else { const r = await fetch('admin/boogie.mp3'); if (!r.ok) return; b = new Uint8Array(await r.arrayBuffer()); } let s = ''; for (const x of b) s += String.fromCharCode(x); this.tape = btoa(s); this.G.au.clip = await decode(b); if (this.G.mp?.on) for (const id of this.G.mp.net.links?.keys?.() || []) this.share(id); } catch { /* no recording: the made one is used */ } }
  // the recording is only in the admin's own file: it goes straight from there to whoever joins the room, and is forgotten when they leave the page
  share(id) { if (ADMIN && this.tape && this.tape.length < 50000) this.G.mp.net.to(id, 'e', { k: 'bc', d: this.tape }); }
  async heard(id, d) { if (typeof d !== 'string' || !d.length || d.length > 50000 || (this.tapes.get(id)?.n || 0) > 2) return; const o = this.tapes.get(id) || { n: 0, b: null }; o.n++; this.tapes.set(id, o); try { const b = await decode(Uint8Array.from(atob(d), c => c.charCodeAt(0))); if (b.duration < 4) o.b = b; } catch { /* then they get the made one */ } }
  sound() { this.G.au.boogie(); }
  drawGhosts() { if (!this.gmesh) return; const L = this.ghosts.filter(g => g.t < 1); for (const m of this.gmesh) { L.forEach((g, i) => { m.setMatrixAt(i, g.m[m.userData.k]); m.geometry.attributes.age.setX(i, g.t); }); m.count = L.length; m.visible = L.length > 0; if (L.length) { m.instanceMatrix.needsUpdate = true; m.geometry.attributes.age.needsUpdate = true; } } }
  face(m, p, w, h) { const c = this.G.cam.position; m.position.copy(p); m.rotation.set(0, Math.atan2(c.x - p.x, c.z - p.z), 0); m.scale.set(w, h, 1); }
  tick(dt, fin) {
    this.gm.uniforms.t.value += dt; for (const g of this.ghosts) if (g.t < 1) g.t += dt / .75; if (this.gmesh && (this.gmesh[0].visible || this.ghosts.some(g => g.t < 1))) this.drawGhosts();
    for (const f of this.flames) if (f.m.visible) { f.t += dt / f.life; if (f.t >= 1) { f.m.visible = false; continue; } const U = f.m.material.uniforms; U.t.value += dt; U.a.value = Math.min(1, f.t * 14) * (1 - f.t) ** .7 * 1.15; this.face(f.m, f.at(), 2.0 * f.big, (2.7 + f.t * .8) * f.big); }
    // whoever you would trade with smoulders a little
    const A = this.aura, M = this.mark, on = !!M; this.auraA += ((on ? .62 : 0) - this.auraA) * (1 - Math.exp(-14 * dt)); if (on) { this.auraAt = M.pos; } A.m.visible = this.auraA > .03 && !!this.auraAt; if (A.m.visible) { const U = A.m.material.uniforms; U.t.value += dt * .7; U.a.value = this.auraA; const far = Math.max(1, this.G.cam.position.distanceTo(this.auraAt) / 38); this.face(A.m, this.auraAt, 1.75 * far, 2.5 * far); }
    this.curse *= Math.exp(-(this.curse > .72 ? 5 : 9) * dt); if (this.curse < .01) this.curse = 0; fin.curse.value = this.curse;
  }
}
// two hands meeting, for the hotbar
export function clapIcon() {
  const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = c.height = 256; const flame = (s, col) => { x.fillStyle = col; x.beginPath(); for (let i = 0; i <= 60; i++) { const a = i / 60 * TAU, up = Math.max(0, -Math.sin(a)), r = s * (74 + 13 * Math.sin(a * 9 + s * 4) * (.35 + up) + 36 * up * up); x.lineTo(128 + Math.cos(a) * r, 142 + Math.sin(a) * r); } x.fill(); };
  flame(1.10, '#06133a'); flame(1.0, '#1560ff'); flame(.80, '#59b4ff'); flame(.58, '#e6f6ff'); const hand = s => { x.save(); x.translate(128, 134); x.scale(s, 1); x.rotate(.20); x.lineCap = x.lineJoin = 'round'; for (const [w, col] of [[31, '#0a0f18'], [23, '#39424f']]) { x.strokeStyle = x.fillStyle = col; x.lineWidth = w; for (const [a, b, X, Y] of [[10, 8, 0, -66], [20, 6, 17, -74], [31, 8, 36, -68], [41, 16, 53, -52]]) { x.beginPath(); x.moveTo(a, b); x.lineTo(X + 5, Y); x.stroke(); } x.lineWidth = w + 17; x.beginPath(); x.moveTo(24, 16); x.lineTo(28, 42); x.stroke(); } x.strokeStyle = '#ff7a24'; x.lineWidth = 14; for (const [X, Y] of [[5, -66], [22, -74], [41, -68], [58, -52]]) { x.beginPath(); x.moveTo(X, Y); x.lineTo(X, Y - 1); x.stroke(); } x.strokeStyle = '#2f7dff'; x.lineWidth = 15; x.beginPath(); x.moveTo(8, 72); x.lineTo(50, 72); x.stroke(); x.restore(); }; hand(-1); hand(1); return c.toDataURL();
}
