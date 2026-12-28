// The baseball bat: it takes the place of the punch. Hold F to wind up, let go to swing. Whoever stands in front is knocked across the map,
// and the swing itself leaves as a hair-thin line of cut air that flies on until it meets a wall.
import * as T from 'three'; import { STAR } from './star.js'; import { bite } from './gore.js'; import { Slash } from './carve.js'; import { BIG, long } from './size.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, R = (a = 1) => (Math.random() * 2 - 1) * a, UP = V(0, 1, 0), v1 = V(), v2 = V(), v3 = V(), f2 = n => Math.round(n * 100) / 100, f3 = n => Math.round(n * 1000) / 1000;
export const CHARGE = .78, RAISE = .16, CONTACT = .09, REST = .52, REACHB = 4.3; // seconds: to a full charge, the shortest wind-up, from letting go until it connects, before the next one; how far the bat itself reaches
const ARC = [0, .16, -.16, .34, -.34, .52, -.52].flatMap(a => [[a, 0], [a, -.26], [a, .14], [a, -.50]]); // where the barrel passes: sideways, and how far above or below the line of sight. Shorter people right in front must not duck under it by just standing there
const mix = (a, b, k) => a + (b - a) * k, TILT = [.34, -.20, .14, -.36, .50], N = 33, ROWS = 6, LEAD = 9, NEAR = 84, FAR = 600; // the tilt of one swing after another; strands in a line; rows of the wake behind it; metres in which it finds the line of sight; how far a tap carries (half of Skyline, the largest battle map) and a full swing (past the end of every map: it only stops at walls)
export const hitOf = c => ({ dmg: mix(24, 55, c), kick: mix(20, 46, c) }), windOf = c => ({ dmg: Math.round(mix(9, 25, c)), kick: mix(13, 36, c), speed: mix(34, 47, c), half: mix(2.4, 4.8, c), range: c >= 1 ? FAR : mix(NEAR, 2 * NEAR, c) });

// where strand u (-1..1) of a line is after s metres: it opens like a fan in the first few metres, the ends hang back a little, and it narrows again far out
export function at(w, u, s, out) { const q = Math.max(s - .58 * u * u * w.half, 0), h = w.half * (.30 + .70 * (1 - Math.exp(-q / 1.9))) * (1 - .28 * cl(q / w.range, 0, 1)); return out.copy(w.o).addScaledVector(w.d, q).addScaledVector(w.side, u * h).addScaledVector(w.up, -.30 * (1 - cl(q / LEAD, 0, 1)) ** 2); }
export function makeWind(o, d, tilt, c) { const right = V().crossVectors(d, UP); if (right.lengthSq() < 1e-6) right.set(1, 0, 0); right.normalize(); const top = V().crossVectors(right, d).normalize(), side = right.clone().multiplyScalar(Math.cos(tilt)).addScaledVector(top, Math.sin(tilt)), w = { o: o.clone(), d: d.clone(), side, up: V().crossVectors(side, d).normalize(), c, t: 0, s: .5, dead: 0, seen: new Set(), dug: new Set(), ...windOf(c) }; if (w.up.y < 0 && Math.abs(d.y) < .9) w.up.negate(); w.st = Array.from({ length: N }, (_, i) => { const u = i / (N - 1) * 2 - 1; return { u, on: true, p: o.clone(), hit: null }; }); return w; }
export const airOf = (St, ...a) => { const w = makeWind(...a); if (St?.melee) w.half *= .65; return w; }; // 35% narrower in melee
// one step of a line of air. walls(from, dir, length): what is in the way; folk(from, dir, length): called for every free stretch it crosses
export function stepWind(w, dt, walls, folk) {
  w.t += dt; w.s += w.speed * dt; let any = false; for (const a of w.st) { if (!a.on) continue; const q = at(w, a.u, w.s, v1), d = v2.copy(q).sub(a.p), L = d.length(); if (L < 1e-5) { any = true; continue; } d.divideScalar(L); const h = walls(a.p, d, L); folk?.(a, d, h ? h.t : L); if (h) { a.on = false; a.hit = { p: h.p.clone(), n: h.n.clone(), t: w.t, box: h.box }; a.p.copy(h.p); } else { a.p.copy(q); any = true; } }
  return any && w.s < w.range;
}

const LV = 'attribute vec4 k; varying vec4 v; void main(){ v=k; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }';
export class Bat {
  constructor(G, punch) {
    this.G = G; this.P = punch; const S = G.scene, add = m => { m.visible = false; m.frustumCulled = false; S.add(m); return m; }; this.winds = []; this.n = 0; this.flung = [];
    // the line: a bright thread with a dark edge, so it shows against sky and concrete alike. The wake: the sheet of torn air behind it, which you only see from the side
    this.pool = Array.from({ length: 5 }, () => {
      const mk = (rows, m) => { const g = new T.BufferGeometry(), n = N * rows, I = []; g.setAttribute('position', new T.BufferAttribute(new Float32Array(n * 3), 3).setUsage(T.DynamicDrawUsage)); g.setAttribute('k', new T.BufferAttribute(new Float32Array(n * 4), 4).setUsage(T.DynamicDrawUsage)); for (let i = 0; i < N - 1; i++) for (let j = 0; j < rows - 1; j++) { const a = i * rows + j; I.push(a, a + 1, a + rows, a + rows, a + 1, a + rows + 1); } g.setIndex(I); return add(new T.Mesh(g, m)); }, u = { f: { value: 1 }, t: { value: 0 }, sd: { value: 0 } }, A = { transparent: true, depthWrite: false, side: T.DoubleSide, uniforms: u };
      const line = mk(2, new T.ShaderMaterial({ ...A, vertexShader: LV, fragmentShader: 'varying vec4 v; uniform float f,t,sd; void main(){ float y=abs(v.y), e=v.z*f; float flick=.86+.14*sin(v.x*37.+t*90.+sd); float core=smoothstep(.34,.12,y), edge=smoothstep(1.,.30,y); vec3 c=mix(vec3(.015,.03,.05),vec3(2.1,2.35,2.5)*flick,core); gl_FragColor=vec4(c,max(core,edge*.62)*e); }' }));
      const wake = mk(ROWS, new T.ShaderMaterial({ ...A, vertexShader: LV, fragmentShader: 'varying vec4 v; uniform float f,t,sd; float h(float n){ return fract(sin(n*63.7+sd)*4375.5); } void main(){ float x=v.x*46., i=floor(x), g=abs(fract(x)-.5)*2., L=.25+.75*h(i); float s=smoothstep(.9,.1,g)*step(.35,h(i+31.))*smoothstep(L,L*.2,v.y); float a=(s*.42+.13*pow(clamp(1.-v.y,0.,1.),3.))*v.z*f; gl_FragColor=vec4(vec3(1.15,1.3,1.4),a); }' })); line.renderOrder = 6; wake.renderOrder = 5; return { line, wake, u, w: null };
    });
    // the nick it leaves in a wall
    this.nicks = Array.from({ length: 10 }, () => { const g = new T.BufferGeometry(), I = []; g.setAttribute('position', new T.BufferAttribute(new Float32Array(N * 4 * 3), 3)); g.setAttribute('k', new T.BufferAttribute(new Float32Array(N * 4 * 4), 4)); for (let i = 0; i < N; i++) I.push(i * 4, i * 4 + 1, i * 4 + 2, i * 4 + 2, i * 4 + 1, i * 4 + 3); g.setIndex(I); return { t: 99, m: add(new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -8, uniforms: { a: { value: 1 }, hot: { value: 1 }, sd: { value: 0 } }, vertexShader: LV, fragmentShader: 'varying vec4 v; uniform float a,hot,sd; float h(float n){ return fract(sin(n*78.23+sd)*4375.5); } float ns(float x){ float i=floor(x),f=fract(x); return mix(h(i),h(i+1.),f*f*(3.-2.*f)); } void main(){ float w=(.45+.3*ns(v.x*60.))*v.z, d=abs(v.y+(ns(v.x*22.)-.5)*.3), c=smoothstep(w,w*.4,d), chip=smoothstep(w+.55*ns(v.x*90.),w,d)*.5*v.z; vec3 q=mix(vec3(.16,.17,.19),vec3(.006),c)+vec3(1.6,1.8,2.)*hot*hot*c; gl_FragColor=vec4(q,max(c,chip)*a); }' }))) }; }); this.ni = 0;
    // a thin bright lens across whoever it hits, and the burst of the bat itself
    this.cuts = Array.from({ length: 6 }, () => ({ t: 9, d: .2, m: add(new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, side: T.DoubleSide, uniforms: { k: { value: 0 }, c: { value: new T.Color(1, 1, 1) } }, vertexShader: 'varying vec2 u; void main(){ u=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: 'varying vec2 u; uniform float k; uniform vec3 c; void main(){ float x=abs(u.x), y=abs(u.y), r=smoothstep(0.,.16,k), w=pow(max(1.-x/max(r,.01),0.),.55)*(1.-k*k), core=smoothstep(w*.34,w*.10,y), rim=smoothstep(w,w*.25,y); if(w<=.001) discard; gl_FragColor=vec4(mix(c*.5,vec3(2.6),core),max(core,rim*.45)*(1.-pow(k,3.))); }' }))) })); this.cu = 0;
    this.stars = Array.from({ length: 3 }, () => ({ t: 9, d: .1, m: add(new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { k: { value: 1 }, sd: { value: 0 }, cut: { value: 0 }, c: { value: new T.Color() } }, vertexShader: 'varying vec2 u; void main(){ u=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: STAR }))) })); this.si = 0;
    this.bar = document.createElement('div'); this.bar.id = 'swing'; this.bar.innerHTML = '<u></u>'; document.getElementById('hud')?.append(this.bar); this.reset();
  }
  warm(show) { for (const p of this.pool) { show(p.line); show(p.wake); } show(this.nicks[0].m); show(this.cuts[0].m); show(this.stars[0].m); }
  reset() { this.stop(); this.t = 9; this.cd = 0; this.winds.length = 0; this.flung.length = 0; for (const p of this.pool) { p.w = null; p.line.visible = p.wake.visible = false; } for (const n of this.nicks) { n.t = 99; n.m.visible = false; } for (const c of [...this.cuts, ...this.stars]) { c.t = 9; c.m.visible = false; } }
  get St() { return this.P.St; } get net() { return this.P.net; } get round() { return this.G.mp.S.round; }
  get busy() { return this.up || this.t < .34; } // both hands are on the bat
  get charge() { return this.up ? cl((this.ct - RAISE * .5) / (CHARGE / (1 + .6 * (this.St.jab || 0))), 0, 1) : 0; }
  stop() { if (this.up && this.net) this.net.all('q', ['k', this.round, 1]); this.up = false; this.done = true; this.ct = 0; const v = this.G.vm; if (v?.bat) v.bat.drop(); const b = this.G.body3?.(); if (b) b.batC = null; if (this.bar) this.bar.className = ''; }

  // ── one frame before the bullets move
  update(dt, alive, held) {
    const G = this.G, vm = G.vm, k = this.St.pace, own = dt * k; this.cd -= own; this.t += own; if (!alive) { if (this.up || vm.bat.on) this.stop(); this.fly(dt); return; }
    if (!this.St.bat) { if (this.up) this.stop(); this.fly(dt); return; }
    if (!this.up && this.cd <= 0 && (held || this.P.buf > 0)) { this.P.buf = 0; this.up = true; this.ct = 0; this.full = false; vm.bat.raise(); G.au.play('batUp'); if (this.net) this.net.all('q', ['k', this.round, 0]); }
    if (this.up) { this.ct += own; const c = this.charge; vm.bat.c = c; G.body3().batC = c; if (c >= 1 && !this.full) { this.full = true; G.au.play('batFull'); vm.bat.glint(); G.C.punch += 1.2; } if (!held && this.ct >= RAISE) this.swing(c); }
    if (!this.done && this.t >= CONTACT) { this.done = true; this.connect(); }
    this.fly(dt);
  }
  swing(c) {
    const G = this.G, tilt = this.tilt = TILT[this.n++ % TILT.length]; this.up = false; this.c = c; this.t = 0; this.done = false; this.cd = REST / (1 + (this.St.jab || 0)); this.P.cd = this.P.cd0 = this.cd / this.St.pace; this.P.swung(); G.vm.bat.swing(tilt, c); const b = G.body3(); b.batC = null; b.swat(tilt); G.au.play('batSwing', c); G.C.punch += 3 + 5 * c; this.bar.className = '';
    if (this.net) this.net.all('q', ['k', this.round, 2, f2(tilt), f2(c)]);
  }
  // ── the moment the barrel comes through
  connect() {
    const G = this.G, L = G.rules(), St = this.St, c = this.c, e = G.cam.position.clone(), d = this.P.look(), w = airOf(St, e, d, this.tilt, c), wall = G.W.ray(e, d, (REACHB * long(this.St)) + .4), max = Math.min((REACHB * long(this.St)), wall && !wall.box.glass ? wall.t + .3 : (REACHB * long(this.St))), hits = new Map(); if (!L) return;
    for (const [a, b] of ARC) { const q = v1.copy(d).multiplyScalar(Math.cos(a)).addScaledVector(w.side, Math.sin(a)).addScaledVector(w.up, b).normalize().clone(), far = a || b ? G.W.ray(e, q, max) : null; for (const r of L.R.values()) { if (r.dead || hits.has(r.id)) continue; const h = r.av.ray(e, q, far && !far.box.glass ? Math.min(max, far.t + .2) : max, .30); if (h) hits.set(r.id, { t: h.t, p: e.clone().addScaledVector(q, Math.max(h.t, .6)) }); } } // everyone in the arc of the bat, not just one
    const k = St.fists || 0, pw = St.pw || {}, more = 1 + .6 * k + .15 * (St.jab || 0) + .35 * (pw.upper || 0) + .9 * (pw.bayonet || 0), H = hitOf(c), out = d.clone().setY(Math.max(d.y, .20)).normalize(); let first = true;
    for (const [id, h] of hits) { w.seen.add(id); const foe = L.R.get(id), dmg = Math.min(H.dmg * more, .85 * (foe.St?.hp || 100)), kick = Math.min(H.kick * (1 + .3 * k), 60); const hp0 = foe.hp; /* one swing never takes a healthy player down, whatever the cards */ L.strike(id, 'body', dmg, h.p, out, { kick, plain: true, quiet: true, bat: 1, punch: 1, ...(c >= 1 && { smash: 1 }), ...(pw.upper && { fx: [['up', 19 + 3 * pw.upper]] }) }); if (pw.upper) L.pw.cast('upper', h.p); const down = c >= 1 && (hp0 ?? 999) <= dmg; if (!down) G.gore.hit(h.p, d, 'body', .8 + 1.4 * c, 1.4); G.mark(false, true); this.follow(L.R.get(id)); this.crack(h.p, d, c, first, down); if (this.net) this.net.all('q', ['k', this.round, 4, ...h.p.toArray().map(f2), ...d.toArray().map(f3), f2(c)]); first = false; }
    if (hits.size) { G.au.play('batHit', c); G.vm.bat.hit(c); this.P.freeze(.07 + .09 * c); G.C.shake += .35 + .5 * c; if (c >= 1) G.call(hits.size > 1 ? 'GRAND SLAM' : 'HOME RUN'); }
    else if (G.gore.graze(e, d, max, 70, true)) { G.au.play('batHit', c * .6); this.crack(e.clone().addScaledVector(d, 1.2), d, c * .5, true); this.P.freeze(.06); }
    else if (wall && wall.t < 2.7) { this.P.wall(wall, d, .6 + .5 * c); G.vm.bat.hit(.5); }
    if (St.melee && c < 1) return; /* there only a full swing cuts the air */ this.send(w, true); if (this.net) this.net.all('q', ['k', this.round, 3, f2(this.tilt), f2(c), ...e.toArray().map(f2), ...d.toArray().map(f3)]);
  }
  // ── the wind
  send(w, own) { const p = this.pool.find(p => !p.w) || this.pool.reduce((a, b) => a.w.t > b.w.t ? a : b); if (p.w) this.winds = this.winds.filter(x => x !== p.w); p.w = w; w.own = own; w.view = p; w.sd = Math.random() * 9; p.u.sd.value = w.sd; this.winds.push(w); const G = this.G; own ? G.au.play('windCut', w.c) : G.au.playAt('windCut', w.c, w.o, G.cam, 70); const f = w.o.clone().addScaledVector(w.d, 1.6); if (own && w.c > .5) this.P.wave(f, w.d, 1.6 + w.c, 0xa9c4d4, .22); G.fx.puff(f.addScaledVector(UP, -.5), w.d, Math.round(6 + 8 * w.c), 5, .12, .16); }
  fly(dt) {
    const G = this.G; if (this.winds.length && dt > 0) this.winds = this.winds.filter(w => {
      if (w.dead) { w.dead += dt; if (w.dead < .22) return true; w.view.w = null; w.view.line.visible = w.view.wake.visible = false; return false; }
      const L = G.rules(), on = stepWind(w, Math.min(dt, .05), (p, d, l) => { let h = G.W.ray(p, d, l); if (h && h.box.glass) { h.box.off = true; G.shatter(h.box, h.p, d.clone().multiplyScalar(9)); h = null; } return h; }, !w.own || !L || !L.fighting ? null : (a, d, l) => {
        if (l < .02) return; for (const r of L.R.values()) { if (r.dead || w.seen.has(r.id)) continue; const h = r.av.ray(a.p, d, l, .15); if (h) { w.seen.add(r.id); this.sting(w, L, r, v3.copy(a.p).addScaledVector(d, h.t).clone()); } } if (Math.round(a.u * 11) % 3 === 0) G.gore.graze(a.p, d, l, 60, true, w.dug);
      }); this.dust(w, dt); if (!on) { w.dead = 1e-4; w.f0 = w.s >= w.range ? 1 : 0; this.nick(w); } return true;
    });
    for (const f of this.flung) { f.t += dt; const p = f.r.av.pos; if (f.r.dead || f.t > .75) { f.t = 9; continue; } const m = v1.copy(p).sub(f.p), l = m.length(); if (l > 9) { f.p.copy(p); continue; } if (l > 1.5) { m.divideScalar(l); f.p.copy(p); const c = v2.copy(p).setY(p.y + .9 * BIG).clone(); G.fx.ring(c, m.clone(), 1.25 * (1 - f.t * .7), 0xffe2b0, .34, .55); G.fx.puff(c, m.clone().negate(), 5, 2.5, .2, .26); } } if (this.flung.length) this.flung = this.flung.filter(f => f.t < 1); // whoever was launched leaves rings in the air
  }
  sting(w, L, r, p) {
    const G = this.G, out = w.d.clone().setY(Math.max(w.d.y, .16)).normalize(); let fans; if ((r.hp ?? 999) <= w.dmg * 1.4) { const b = G.sword.bodies().find(b => (b.id ?? 't' + b.t?.i) === r.id); try { const S = Slash.from(w.o, [-1, -.5, 0, .5, 1].map(u => at(w, u, Math.max(p.distanceTo(w.o), 1), V()).sub(w.o).normalize())), f = b && bite(S, b.m, b.geo); if (f) fans = [f.pack(b.pos)]; } catch (e) { console.warn('wind cut', e); } } // someone it finishes off comes apart exactly along the line
    L.strike(r.id, 'body', w.dmg, p, out, { kick: w.kick, plain: true, quiet: true, bat: 1, ...(fans && { fans }) }); G.mark(false, true); G.au.play('windHit'); this.lash(p, w); if (!fans) G.gore.hit(p, w.d, 'body', .6 + .6 * w.c, 1.4); this.follow(r); this.P.freeze(.035); G.C.shake += .14; if (this.net) this.net.all('q', ['k', this.round, 5, ...p.toArray().map(f2), ...w.side.toArray().map(f3), ...w.d.toArray().map(f3)]); if (p.distanceTo(w.o) > 26) G.call('LONG BALL');
  }
  follow(r) { if (r) this.flung.push({ r, t: 0, p: r.av.pos.clone() }); }
  dust(w, dt) { // specks dragged along, and the floor it skims
    const G = this.G, n = Math.floor(w.speed * dt * .9 + Math.random()); for (let i = 0; i < n; i++) { const a = w.st[Math.floor(Math.random() * N)]; if (!a.on) continue; G.fx.glow.add({ x: a.p.x + R(.05), y: a.p.y + R(.05), z: a.p.z + R(.05), vx: w.d.x * w.speed * .35 + R(1.2), vy: w.d.y * w.speed * .35 + R(1.2), vz: w.d.z * w.speed * .35 + R(1.2), drag: 5, size: .012, st: .05, r: .9, gr: 1.05, b: 1.15, life: .12 + Math.random() * .2 }); }
    if ((w.gd = (w.gd || 0) - dt) < 0) { w.gd = .035; const a = w.st[1 + Math.floor(Math.random() * (N - 2))]; if (a.on) { const h = G.W.ray(a.p, v2.set(0, -1, 0), 2.6); if (h) for (let i = 0; i < 3; i++) G.fx.dust.add({ x: h.p.x + R(.3), y: h.p.y + .06, z: h.p.z + R(.3), vx: w.d.x * 5 + R(1.5), vy: 1 + Math.random() * 1.6, vz: w.d.z * 5 + R(1.5), drag: 3, size: .10, grow: .6, r: .86, gr: .88, b: .92, a: .30 * (1 - h.t / 2.6), life: .55 }); } }
  }
  nick(w) { // join neighbouring strands that ended on the same face
    let own = 0; const G = this.G, tv = [G.rules()?.box], q = [], mid = w.st.filter(a => a.hit && !tv.includes(a.hit.box)); for (let i = 0; i < N - 1; i++) { const a = w.st[i].hit, b = w.st[i + 1].hit; if (a && b && !tv.includes(a.box) && a.n.dot(b.n) > .98 && Math.abs(v1.copy(b.p).sub(a.p).dot(a.n)) < .04 && v1.length() < 1.2) q.push([a, b, (w.st[i].u + 1) / 2, (w.st[i + 1].u + 1) / 2]); } if (mid.length) { const h = mid[mid.length >> 1].hit; (w.own ? G.au.play('windWall') : G.au.playAt('windWall', 1, h.p, G.cam, 45)); for (const a of mid) { G.fx.puff(a.hit.p, a.hit.n, 2, 2.6, .10, .26); if (own++ % 3 === 0) G.fx.sparks(a.hit.p, a.hit.n, 3, 5, null, false); } }
    if (!q.length) return; const o = this.nicks[this.ni = (this.ni + 1) % this.nicks.length], g = o.m.geometry, P = g.attributes.position, K = g.attributes.k; q.forEach(([a, b, x0, x1], i) => { const s = v1.copy(b.p).sub(a.p).normalize(), n = v2.crossVectors(a.n, s).multiplyScalar(.055), off = v3.copy(a.n).multiplyScalar(.014 + .001 * this.ni), e = u => Math.sin(cl(u, 0, 1) * Math.PI) ** .4; [[a, x0], [b, x1]].forEach(([h, x], j) => { for (const y of [-1, 1]) { const v = i * 4 + j * 2 + (y > 0 ? 1 : 0); P.setXYZ(v, h.p.x + off.x + n.x * y, h.p.y + off.y + n.y * y, h.p.z + off.z + n.z * y); K.setXYZW(v, x, y, e(x), 1); } }); }); P.needsUpdate = K.needsUpdate = true; g.setDrawRange(0, q.length * 6); o.t = 0; o.m.visible = true; o.m.material.uniforms.sd.value = Math.random() * 9;
  }
  // ── hits
  crack(p, d, c, big, down) { // wood on bone. down: they burst, and the light must not hide that
    const G = this.G, P = this.P; if (down) { P.impact(p, d, .5, 0xff5030); this.star(p.clone(), .8, 0xffe0d0, .07); P.wave(p.clone().addScaledVector(d, 1.6), d, 3.6, 0xffd0c0, .34, .05); return; } P.impact(p, d, .8 + .7 * c, 0xffb24a); this.star(p.clone().addScaledVector(d, -.35), 1.25 + 1.0 * c, 0xffffff, .13); if (!big) return; P.wave(p.clone().addScaledVector(d, 1.6), d, 3.4 * c + 1, 0xffd08a, .42, .05); P.wave(p.clone().addScaledVector(d, 3.4), d, 2.4 * c + .6, 0xffe9c4, .46, .10); if (c > .5) P.flash = Math.max(P.flash, .07); G.fx.ring(p, d, 2.4 + c, 0xfff2d8, .34, .9);
    for (let i = 0; i < 18 + 22 * c; i++) { const s = 14 + Math.random() * 34 * (.5 + c * .5); G.fx.glow.add({ x: p.x, y: p.y, z: p.z, vx: (d.x + R(.26)) * s, vy: (d.y + R(.26)) * s + 1, vz: (d.z + R(.26)) * s, drag: 4.5, size: .02, st: .05, r: 3.4, gr: 2.3, b: 1.1, life: .16 + Math.random() * .3 }); }
  }
  lash(p, w, k = {}) { const G = this.G, o = this.cuts[this.cu = (this.cu + 1) % this.cuts.length], g = k.glow || [2, 2.4, 2.7]; o.t = 0; o.d = .24; o.r = k.r || 2.3; o.m.material.uniforms.c.value.set(k.c || 0xffffff); o.side = w.side.clone(); o.m.position.copy(p); o.m.visible = true; this.star(p, k.r ? .6 : .8, k.c || 0xbfe6ff, .10); if (!k.r) G.fx.ring(p, w.d, 1.3, 0xd8f0ff, .3, .8); for (let i = 0; i < (k.n || 26); i++) { const s = R(), z = 4 + Math.random() * 12; G.fx.glow.add({ x: p.x + w.side.x * s * .3, y: p.y + w.side.y * s * .3, z: p.z + w.side.z * s * .3, vx: w.side.x * s * 13 + w.d.x * z + R(1), vy: w.side.y * s * 13 + w.d.y * z + R(1), vz: w.side.z * s * 13 + w.d.z * z + R(1), drag: 4, size: .015, st: .045, r: g[0], gr: g[1], b: g[2], life: .14 + Math.random() * .24 }); } }
  star(p, size, col, dur) { const s = this.stars[this.si = (this.si + 1) % 3], U = s.m.material.uniforms; s.t = 0; s.d = dur; s.r = size; s.m.position.copy(p); s.m.visible = true; U.sd.value = Math.random() * 10; U.c.value.set(col); s.roll = R(3); }

  // ── somebody else's bat
  theirs(r, d) {
    const G = this.G, k = d[2], n = d.slice(3); if (r.dead || !n.every(Number.isFinite)) return; const V3 = i => V(n[i], n[i + 1], n[i + 2]), near = p => p.distanceTo(r.av.pos) < 14, unit = i => { const q = V3(i); return q.lengthSq() > .5 ? q.normalize() : null; };
    if (k === 0) { r.av.batUp(1 + .6 * (r.St.jab || 0)); G.au.playAt('batUp', 1, r.av.head, G.cam, 26); } else if (k === 1) r.av.batDown();
    else if (k === 2 && n.length === 2) { r.av.swat(cl(n[0], -1, 1)); G.au.playAt('batSwing', cl(n[1], 0, 1), r.av.head, G.cam, 45); }
    else if (k === 3 && n.length === 8) { const e = V3(2), q = unit(5); if (q && near(e)) this.send(airOf(r.St, e, q, cl(n[0], -1, 1), cl(n[1], 0, 1)), false); }
    else if (k === 4 && n.length === 7) { const p = V3(0), q = unit(3); if (q && p.distanceTo(r.av.pos) < 16) { const c = cl(n[6], 0, 1); G.au.playAt('batHit', c, p, G.cam, 110); G.gore.hit(p, q, 'body', .8 + 1.4 * c, 1.4); this.star(p, 1.6 + c, 0xffc060, .15); G.fx.ring(p, q, 2.2, 0xffd08a, .34, .8); G.fx.sparks(p, UP, 30, 12); } }
    else if (k === 5 && n.length === 9) { const p = V3(0), s = unit(3), q = unit(6); if (s && q && p.distanceTo(r.av.pos) < 640) { G.au.playAt('windHit', 1, p, G.cam, 60); this.lash(p, { side: s, d: q }); G.gore.hit(p, q, 'body', .9, 1.4); } }
  }

  // ── drawing, in real time
  frame(dt) {
    const G = this.G, cam = G.cam; if (this.P.stop > 0) dt *= .3; for (const p of this.pool) if (p.w) this.draw(p, cam);
    for (const n of this.nicks) if (n.t < 14) { n.t += dt; const U = n.m.material.uniforms; U.a.value = cl((14 - n.t) / 2, 0, 1); U.hot.value = cl(1 - n.t / .4, 0, 1); if (n.t >= 14) n.m.visible = false; }
    for (const o of this.cuts) if (o.t < o.d) { o.t += dt; const k = cl(o.t / o.d, 0, 1); o.m.visible = k < 1; o.m.material.uniforms.k.value = k; const z = v1.copy(cam.position).sub(o.m.position).normalize(), x = v2.copy(o.side); x.addScaledVector(z, -x.dot(z)); if (x.lengthSq() < .02) x.set(1, 0, 0).applyQuaternion(cam.quaternion); x.normalize(); m1.makeBasis(x, v3.crossVectors(z, x), z); o.m.quaternion.setFromRotationMatrix(m1); o.m.scale.set(o.r, .16, 1); }
    for (const s of this.stars) if (s.t < s.d) { s.t += dt; const k = cl(s.t / s.d, 0, 1), U = s.m.material.uniforms; U.k.value = .75 * (1 - k * k * .5); U.cut.value = .08 + k * .88; s.m.scale.setScalar(s.r * (.7 + .5 * (1 - (1 - k) ** 3))); s.m.quaternion.copy(cam.quaternion); s.m.rotateZ(s.roll); s.m.visible = k < 1; }
    const has = !!this.St.bat; if (has !== this.has) { this.has = has; this.P.el.classList.toggle('bat', has); } if (this.up) { const c = this.charge; this.bar.className = c >= 1 ? 'on full' : 'on'; this.bar.firstChild.style.transform = `scaleX(${c})`; }
  }
  draw(p, cam) {
    const w = p.w, f = w.dead ? w.f0 ? 1 - w.dead / .22 : 0 : 1, tail = Math.min(w.s - .4, 1.4 + 3.2 * w.c), lp = p.line.geometry.attributes.position, lk = p.line.geometry.attributes.k, wp = p.wake.geometry.attributes.position, wk = p.wake.geometry.attributes.k; p.u.t.value = w.t; p.u.f.value = Math.min(1, w.t / .03) * (w.dead ? 1 - w.dead / .22 : 1) * cl((w.range - w.s) / 6 + .25, 0, 1);
    for (let i = 0; i < N; i++) {
      const a = w.st[i], q = a.p, ax = w.st[Math.max(i - 1, 0)].p, bx = w.st[Math.min(i + 1, N - 1)].p, t = v1.copy(bx).sub(ax), e = v2.copy(cam.position).sub(q), D = e.length(), n = v3.crossVectors(t, e); if (n.lengthSq() < 1e-9) n.copy(w.up); n.normalize(); const x = (a.u + 1) / 2, end = Math.sin(x * Math.PI) ** .5, th = 1.5 * (.030 + .022 * w.c + D * .0019) * (.35 + .65 * end), al = a.on ? end : a.hit && w.dead ? 0 : 0;
      for (const y of [-1, 1]) { const v = i * 2 + (y > 0 ? 1 : 0); lp.setXYZ(v, q.x + n.x * th * y, q.y + n.y * th * y, q.z + n.z * th * y); lk.setXYZW(v, x, y, f ? al : 0, 0); }
      for (let j = 0; j < ROWS; j++) { const y = j / (ROWS - 1), v = i * ROWS + j; j ? at(w, a.u, Math.max(w.s - tail * y, .4), v1) : v1.copy(q); wp.setXYZ(v, v1.x, v1.y, v1.z); wk.setXYZW(v, x, y, a.on ? end : 0, 0); }
    }
    lp.needsUpdate = lk.needsUpdate = wp.needsUpdate = wk.needsUpdate = true; p.line.visible = p.wake.visible = true;
  }
}
const m1 = new T.Matrix4();
