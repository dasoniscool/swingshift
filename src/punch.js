// The punch (F). One heavy jab about once a second: it breaks glass, throws people, and knocks bullets and rockets back to wherever you look.
import { BIG } from './size.js';
import * as T from 'three'; import { build } from './cards.js'; import { PLAIN, instant } from './gun.js'; import { STAR } from './star.js'; import { Bat } from './bat.js'; import { Kunai } from './kunai.js'; import { Axe } from './axe.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, R = (a = 1) => (Math.random() * 2 - 1) * a, UP = V(0, 1, 0), Z = V(0, 0, 1), v1 = V(), v2 = V();
export const COOL = 1, HIT = .045, WINDOW = .20, REACH = 3.1, DMG = 40, KICK = 17; // seconds: between punches, until the fist lands, in which a shot can be returned
const BB = 'varying vec2 u; void main(){ u=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }';
export class Punch {
  constructor(G) {
    this.G = G; this.cd = 0; this.t = 9; this.buf = 0; this.stop = 0; this.flash = 0; this.shock = 0; this.imp = 0; this.eaten = new Map(); this.count = 0; const S = G.scene, add = m => { m.visible = false; m.frustumCulled = false; S.add(m); return m; }, A = { transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending };
    this.stars = Array.from({ length: 5 }, () => ({ t: 9, d: .1, m: add(new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ ...A, depthTest: false, uniforms: { k: { value: 1 }, sd: { value: 0 }, cut: { value: 0 }, c: { value: new T.Color() } }, vertexShader: BB, fragmentShader: STAR }))) })); this.si = 0;
    // pressure wave: a ragged ring that flies out along the punch
    this.waves = Array.from({ length: 8 }, () => ({ t: 9, m: add(new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ ...A, uniforms: { k: { value: 0 }, sd: { value: 0 }, c: { value: new T.Color() } }, vertexShader: BB, fragmentShader: 'varying vec2 u; uniform float k,sd; uniform vec3 c; float h(float n){ return fract(sin(n*78.2+sd)*4375.5); } void main(){ float r=length(u), a=atan(u.y,u.x)/6.28318+.5, x=a*46., i=floor(x), f=fract(x), n=mix(h(mod(i,46.)),h(mod(i+1.,46.)),f*f*(3.-2.*f)); float w=.10+.26*n*(1.-k), g=smoothstep(.96-w,.94,r)*smoothstep(1.,.95,r); float thin=smoothstep(.05,.0,abs(r-.93)); gl_FragColor=vec4((c*g*.75+mix(c,vec3(1.),.5)*.8*thin)*pow(1.-k,1.6),1.); }' }))) })); this.wi = 0;
    // cracks in the wall
    this.cracks = Array.from({ length: 8 }, () => ({ t: 99, m: add(new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, uniforms: { k: { value: 1 }, sd: { value: 0 }, hot: { value: 0 } }, vertexShader: BB, fragmentShader: 'varying vec2 u; uniform float k,sd,hot; float h(float n){ return fract(sin(n*51.3+sd*9.7)*4375.5); } void main(){ float r=length(u), a=atan(u.y,u.x)/6.28318+.5, c=0.; for(int i=0;i<9;i++){ float q=float(i), A=(q+h(q)*.8)/9., L=.45+.55*h(q+20.), wob=(sin(r*17.+q*3.)+.6*sin(r*41.+q*7.))*.012; float d=abs(fract(a-A-wob+.5)-.5)*6.28*r; c=max(c,smoothstep(.020*(1.-r/L)+.004,.0,d)*step(r,L)); } for(int j=1;j<4;j++){ float R=.16*float(j)+.05*sin(a*37.7+sd*3.+float(j)); float on=step(.42,h(floor(a*9.)+float(j)*13.)); c=max(c,smoothstep(.012,.0,abs(r-R))*on); } float pit=smoothstep(.20,.05,r+.03*sin(a*44.)); float al=max(c*.95,pit*.75)*k; gl_FragColor=vec4(mix(vec3(.012),vec3(3.,1.5,.6),c*hot),al); }' }))) })); this.ci = 0;
    const f = this.el = document.createElement('div'); f.id = 'fist'; f.innerHTML = '<svg viewBox="0 0 24 24"><path d="M4 11V7.5a1.6 1.6 0 0 1 3.2 0V6a1.6 1.6 0 0 1 3.3 0v0a1.6 1.6 0 0 1 3.3 0V7a1.6 1.6 0 0 1 3.2 0v2.2l1.6 1.1c1 .7 1.4 1.7 1.4 2.8 0 4-2.8 6.9-7.4 6.9C7.400 20 4 17 4 13z"/><path d="M7.200 7.500V10M10.500 6V10M13.800 7V10M17 9.200c-1.500 1-3.600 1.200-5.200 1.200"/></svg><em>F</em>'; document.getElementById('bar').append(f);
    f.querySelector('svg').insertAdjacentHTML('afterend', '<svg class="b" viewBox="0 0 24 24"><path d="M3 21l1.500-1.500M4.500 19.500L10 13.500 17.500 4.200a2.300 2.300 0 0 1 3.300 3.300L11.500 14.500 5.500 20.500zM2.600 19.600l1.800 1.800M7 16.700l1.300 1.300M12.500 10.300l2.200 2.200"/></svg>'); this.held = false; this.bat = new Bat(G, this); this.kun = new Kunai(G, this); this.axe = new Axe(G, this);
    f.querySelector('.b').insertAdjacentHTML('afterend', '<svg class="n" viewBox="0 0 24 24"><path d="M21.500 2.500L17.800 12.200l-4.300-1.700-1.700-4.300zM21.500 2.500L13.500 10.500M12.600 11.400L7.600 16.400"/><circle cx="5.500" cy="18.500" r="2.700"/></svg>');
    f.querySelector('.n').insertAdjacentHTML('afterend', '<svg class="x" viewBox="0 0 24 24"><path d="M3 21L15.500 8.500M17.500 6.500L21.500 2.500M11 4.500c-3.500 3-4 8-1 11.500 1-2.500 3-4.500 5.500-6M11 4.500c1.500 1 3 2.500 4 4M18.500 9.500l3 1.500"/><circle cx="16.300" cy="7.700" r="1.700"/></svg>');
  }
  warm(show) { for (const x of [...this.stars, ...this.waves, ...this.cracks]) show(x.m); this.bat.warm(show); this.kun.warm(show); this.axe.warm(show); }
  get both() { return this.bat.busy || this.axe.busy; } // a big weapon keeps both hands
  get ready() { return this.cd <= 0; }
  reset() { this.held = false; this.bat.reset(); this.kun.reset(); this.axe.reset(); this.jetT = -9; this.cd = this.stop = this.flash = this.shock = this.imp = 0; this.t = 9; this.buf = 0; this.eaten.clear(); for (const x of this.stars) { x.t = 9; x.m.visible = false; } for (const x of this.waves) { x.t = 9; x.m.visible = false; } for (const x of this.cracks) { x.t = 99; x.m.visible = false; } }
  press() { this.buf = .16; this.kun.tap(); }
  // ── one frame, before bullets move. dt is game time.
  update(dt, alive) {
    const G = this.G; this.cd -= dt; this.buf -= dt; this.t += dt; for (const [k, t] of this.eaten) if (G.time - t > 1.5) this.eaten.delete(k); this.bat.update(dt, alive, this.held); this.kun.update(dt, alive, this.held); this.axe.update(dt, alive, this.held); if (!alive) return;
    if (!this.St.bat && !this.St.kunai && !this.St.axe && this.buf > 0 && this.cd <= 0) { this.buf = 0; this.cd = this.cd0 = COOL / (1 + (this.St.jab || 0)); this.t = 0; this.landed = false; this.caught = 0; this.count++; G.vm.punch(); G.body3().punch(); G.au.play('punch'); G.C.punch += 3.5; G.C.jab = 1; G.rules()?.event('punch'); this.jet(); if (this.net) this.net.all('q', ['f', G.mp.S.round, 0, 0, 0, 0]); }
    if (this.t < WINDOW + .08 * (this.St.returner || 0) && (!this.caught || this.t < this.caught)) this.catchShots(dt);
    if (!this.landed && this.t >= HIT && this.t < HIT + .08) this.land();
  }
  swung(quick) { this.t = 0; this.landed = true; this.caught = 0; if (quick && this.G.time - this.jetT < COOL) return; /* a blade is quicker than a fist, what a punch sets off is not */ this.jetT = this.G.time; this.count++; this.G.rules()?.event('punch'); this.jet(); } // the bat or the kunai came round: it sends shots back like a fist does
  jet() { const G = this.G; if (this.St.jet) { const d = this.look(), P = G.P; if (P.hook.state === 'on') P.release(false); P.vel.addScaledVector(d, 11 + 4 * this.St.jet); P.vel.y = Math.max(P.vel.y, d.y > -.3 ? 3.5 : P.vel.y); P.onGround = false; P.noSnap = .2; G.C.punch += 5; G.fx.puff(P.pos, UP, 12, 5, .14, .3); this.wave(G.cam.position.clone().addScaledVector(d, 2), d, 2.2, 0x6fd0ff, .32); } }
  get St() { return this.G.rules()?.St || NONE; } get net() { return this.G.rules() === this.G.mp ? this.G.mp.net : null; }
  look() { return this.G.cam.getWorldDirection(V()); }
  // ── flesh, glass and walls
  land() {
    const G = this.G, e = G.cam.position.clone(), d = this.look(), L = G.rules(), reach = REACH + ((this.St.size - BIG) > .01 ? .6 : 0); let best = null; const w = G.W.ray(e, d, reach + .4), max = Math.min(reach, w && !w.box.glass ? w.t + .25 : reach);
    for (const pad of [.12, .30, .52]) { if (L) { for (const r of L.R.values()) { if (r.dead) continue; const h = r.av.ray(e, d, best ? best.t : max, pad); if (h) best = { ...h, id: r.id }; } } else best = G.targets.ray(e, d, max, pad); if (best) break; } // the straightest one first, then people beside the fist
    if (!best && G.gore.graze(e, d, max, 50, true)) { this.landed = true; G.au.play('punchHit'); this.impact(e.clone().addScaledVector(d, 1), d, .7, 0xff8a30); this.freeze(.05); G.vm.punchHit(1); return; }
    if (best) {
      this.landed = true; const p = e.clone().addScaledVector(d, Math.max(best.t, .5)), k = this.St.fists || 0, W = this.St.pw || {}, dmg = DMG * (1 + .6 * k + .15 * (this.St.jab || 0) + .35 * (W.upper || 0) + .9 * (W.bayonet || 0)), out = d.clone().setY(Math.max(d.y, .14)).normalize(), kick = KICK * (1 + .45 * k); this.G.vm.punchHit(1);
      if (L) { L.strike(best.id, 'body', dmg, p, out, { kick, plain: true, quiet: true, punch: 1, ...(W.upper && { kick: kick * .3, fx: [['up', 19 + 3 * W.upper]] }) }); if (W.upper) L.pw.cast('upper', p); G.mark(false, true); } else { const t = best.target, dead = G.targets.damage(t, 'body', p, out.clone().multiplyScalar(1.5), dmg, { kind: 'punch', hard: dmg > 75 }); if (dead) G.downed(p, d.clone().negate(), false); else { G.targets.knock(t, out.clone().multiplyScalar(kick).setY(out.y * kick + 4.6)); G.mark(false, true); } }
      G.au.play('punchHit'); this.impact(p, d, 1, 0xff8a30); this.freeze(.085); if (this.net) this.net.all('q', ['f', G.mp.S.round, 1, ...p.toArray().map(n => Math.round(n * 100) / 100)]); return;
    }
    if (w && w.t < 2.3) { this.landed = true; this.wall(w, d, .5); }
  }
  wall(w, d, k) { const G = this.G, L = G.rules(), p = w.p.clone(); G.vm.punchHit(.7); if (w.box.glass) { w.box.off = true; G.shatter(w.box, p, d.clone().multiplyScalar(11)); this.impact(p, d, k + .05, 0x9fe4ff); this.freeze(.05); return; } if (L?.box === w.box) { const c = L.local(p); if (c >= 0) L.press(c); } else if (L?.dum?.on && L.dum.box === w.box) L.dum.press(L.dum.local(p)); else this.crack(w); G.au.play('punchWall'); this.impact(p, d, k, 0xffc890, w.n); this.freeze(.045); if (!G.P.onGround) G.P.vel.addScaledVector(w.n, 4);
  }
  crack(w) { const b = this.cracks[this.ci = (this.ci + 1) % 8]; b.t = 0; b.m.visible = true; b.m.position.copy(w.p).addScaledVector(w.n, .012 + .001 * this.ci); b.m.quaternion.setFromUnitVectors(Z, w.n); b.m.rotateZ(R(3)); b.m.scale.setScalar(this.G.rockets.room({ box: w.box, p: w.p, n: w.n }, .62)); b.m.material.uniforms.sd.value = Math.random() * 9; }
  // ── returning shots
  catchShots(dt) {
    const G = this.G, L = G.rules(), B = G.bullets; if (!L || !L.fighting) return; const e = G.cam.position, d = this.look(), wide = 1 + .35 * (this.St.returner || 0), got = [];
    for (const b of B.list) {
      const S = b.spec, own = !b.who; if (!b.live || b.pet || own && (!S.rocket || b.gen || b.t < .05) || b.who === G.mp.me && this.net) continue; const step = Math.min(S.speed * dt * 1.3 + .4, 9), rad = ((S.rocket ? 2.35 : 1.75) + S.rad) * wide, c = v1.copy(e).addScaledVector(d, S.rocket ? 1.5 : 1.25).sub(b.p), t = cl(c.dot(b.d), 0, step), near = v2.copy(b.p).addScaledVector(b.d, t); if (near.distanceTo(c.add(b.p)) > rad) continue; // passes through the space in front of the fist during this frame
      const to = V().copy(near).sub(e), D = to.length(); if (D > .6 && to.dot(d) / D < .1 || D > .5 && G.W.ray(e, to.divideScalar(D), D - .4)) continue; got.push(b);
    }
    if (got.length) this.redirect(got);
  }
  // a hit that arrived over the network while the fist was already out counts as caught
  late(by, m) { const d = this.look(), L = this.G.mp, r = L.R.get(by); if (this.t > WINDOW + .08 * (this.St.returner || 0) || !r || d.x * m.v[0] + d.y * m.v[1] + d.z * m.v[2] > -.2) return false; const b = this.G.bullets.list.find(b => b.sd === m.s && b.who === by) || { spec: { ...PLAIN, ...r.St.bullet }, who: by, sd: m.s, p: this.G.cam.position.clone(), d: V(...m.v) }; this.redirect([b]); return true; }
  // the same for an instant bullet of a computer opponent: it hit you while your fist was out. The other pellets of that shot come along
  meets(b) { if (this.t > WINDOW + .08 * (this.St.returner || 0) || this.caught && this.t >= this.caught || this.look().dot(b.d) > -.2) return false; this.redirect(this.G.bullets.list.filter(o => o === b || o.live && o.who === b.who && b.foeVol !== undefined && o.foeVol === b.foeVol)); return true; }
  ate(sd) { return this.eaten.has(sd); }
  redirect(list) {
    const G = this.G, L = G.rules(), e = G.cam.position.clone(), d = this.look(), rocket = list.some(b => b.spec.rocket), gen = Math.max(...list.map(b => b.gen || 0)) + 1; if (!this.caught) this.caught = this.t + .05; this.landed = true; G.vm.punchHit(1.4); const fist = G.vm.fistWorld(G.cam, V()), at = e.clone().addScaledVector(d, 1.25);
    list.slice(0, 8).forEach((b, i) => {
      b.live = false; b.fade = Math.min(b.fade ?? 0, .35); if (b.sd !== undefined) this.eaten.set(b.sd, G.time); if (b.spec.rocket && b.who && !b.St) b.St = { ...(L.R.get(b.who)?.St || NONE), rocket: b.spec.rocket }; const src = b.St || (b.who ? L.R.get(b.who)?.St : L.St) || NONE, S = b.spec, k = Math.min(1.5 ** Math.max(1, (b.gen || 0) + 1), 3.4) * (1 + .25 * (this.St.returner || 0));
      const spec = { ...S, speed: Math.min(Math.max(S.speed, 80) * (S.rocket ? 1.9 : 1.7), 430), curve: 0, homing: this.St.returner ? 1 : 0, split: 0, grow: 0, back: 0, rad: Math.max(S.rad * 1.15, .05), col: [.25, 1, .95], vis: 4, ...(S.rocket === 2 && { fuse: 140 }) }, dir = d.clone(); if (i) dir.add(V(R(.012), R(.012), R(.012))).normalize();
      const St = { ...NONE, ...src, dmg: (src.dmg ?? 1) * k, pellets: 1, n: 1, fan: 0, rear: 0, echo: 0, steal: 0, berserk: 0, spread: 0, bullet: spec, pw: {}, pierce: 0 }, sd = Math.floor(Math.random() * 1e9); G.bullets.fire(e, dir, fist, spec, { own: true, gen: (b.gen || 0) + 1, St, pot: new Map(), sd, vol: -1 });
      if (this.net) this.net.all('q', ['p', G.mp.S.round, b.who || G.mp.me, b.sd ?? -1, sd, e.x, e.y, e.z, dir.x, dir.y, dir.z, spec.speed, S.rocket | 0, spec.rad, Math.min((b.gen || 0) + 1, 9), S.bounce | 0, (S.ghost ? 1 : 0) | (S.hit ? 2 : 0)].map(n => typeof n === 'number' ? +n.toFixed(4) : n));
    });
    G.au.play('parry', gen); this.impact(at, d, 1.15, 0x20e8d0); this.freeze(rocket ? .19 : .15); this.flash = .10; this.beam(fist, d); G.call(gen > 2 ? `RALLY x${gen}` : rocket ? list.some(b => b.spec.rocket === 2) ? 'ORB RETURNED' : 'ROCKET RETURNED' : 'RETURNED'); G.C.shake += .35; this.onReturn?.(list.length);
  }
  beam(p, d) { const fx = this.G.fx; for (let i = 0; i < 26; i++) { const s = 30 + Math.random() * 70, a = R(.10), b = R(.10), c = R(.10); fx.glow.add({ x: p.x + d.x * Math.random(), y: p.y + d.y * Math.random(), z: p.z + d.z * Math.random(), vx: (d.x + a) * s, vy: (d.y + b) * s, vz: (d.z + c) * s, drag: 5, size: .02, st: .045, r: .3, gr: 2, b: 1.9, life: .16 + Math.random() * .26 }); } for (let i = 0; i < 3; i++) this.wave(p.clone().addScaledVector(d, .7 + i * 2.2), d, 1.0 + i * .7, 0x18b8a8, .26 + i * .07, i * .025); }
  // ── the look of it
  freeze(t) { this.stop = Math.max(this.stop, t); }
  star(p, size, col, dur) { const s = this.stars[this.si = (this.si + 1) % 5], U = s.m.material.uniforms; s.t = 0; s.d = dur; s.r = size; s.m.position.copy(p); s.m.visible = true; U.sd.value = Math.random() * 10; U.c.value.set(col); s.roll = R(3); }
  wave(p, n, size, col, dur, wait = 0) { const w = this.waves[this.wi = (this.wi + 1) % 8]; w.t = -wait; w.d = dur; w.r = size; w.m.visible = false; w.m.position.copy(p); w.m.quaternion.setFromUnitVectors(Z, n); w.m.material.uniforms.c.value.set(col); w.m.material.uniforms.sd.value = Math.random() * 9; }
  impact(p, d, k, col, n) {
    const G = this.G, fx = G.fx, back = n || d.clone().negate(), c = new T.Color(col).multiplyScalar(4); this.star(p.clone().addScaledVector(d, -.25), .72 * k + .2, col, .10 + .05 * k); this.wave(p, d, 1.5 * k + .5, col, .30, 0); if (k > .9) this.wave(p.clone().addScaledVector(d, .9), d, 2.5 * k, col, .38, .035);
    G.view.flash(p, Math.min(2.2 * k, 1.5)); G.C.shake += .55 * k; G.C.punch += 7 * k; this.shock = 1; this.sk = k; this.sp = p.clone(); this.imp = Math.max(this.imp, k); if (k > .9) fx.ring(p, d, 1.6 * k, col, .30, .9);
    for (let i = 0; i < 34 * k; i++) { const a = v1.set(R(), R(), R()).normalize(), s = (6 + Math.random() * 15) * k; a.addScaledVector(d, n ? -.9 : .9); fx.glow.add({ x: p.x, y: p.y, z: p.z, vx: a.x * s, vy: a.y * s + 1.5, vz: a.z * s, g: 18, drag: 2.2, size: .018, st: .035, r: c.r + 1, gr: c.g + 1, b: c.b + .6, life: .2 + Math.random() * .35 }); }
    fx.puff(p, back, 14 * k, 6 * k, .13, .34); if (n) for (let i = 0; i < 12; i++) fx.dust.add({ x: p.x, y: p.y, z: p.z, vx: n.x * (2 + Math.random() * 5) + R(2.4), vy: n.y * 3 + R(2.4) + 2, vz: n.z * (2 + Math.random() * 5) + R(2.4), g: 16, drag: .6, size: .022, r: .32, gr: .33, b: .36, a: .9, life: .6 });
  }
  // real time, so flashes keep moving while the world stands still
  frame(dt, fin) {
    this.bat.frame(dt); this.kun.frame(dt); this.axe.frame(dt);
    const G = this.G, cam = G.cam; if (this.stop > 0) dt *= .30; for (const s of this.stars) if (s.t < s.d) { s.t += dt; const k = cl(s.t / s.d, 0, 1), U = s.m.material.uniforms; U.k.value = .8 * (1 - k * k * .5); U.cut.value = .10 + k * .85; s.m.scale.setScalar(s.r * (.75 + .45 * (1 - (1 - k) ** 3))); s.m.quaternion.copy(cam.quaternion); s.m.rotateZ(s.roll); s.m.visible = k < 1; }
    for (const w of this.waves) if (w.t < (w.d || 0)) { w.t += dt; const k = cl(w.t / w.d, 0, 1); w.m.visible = w.t >= 0 && k < 1; w.m.material.uniforms.k.value = k; w.m.scale.setScalar(w.r * (.18 + .82 * (1 - (1 - k) ** 3))); }
    for (const c of this.cracks) if (c.t < 14) { c.t += dt; c.m.material.uniforms.k.value = cl((14 - c.t) / 2, 0, 1); c.m.material.uniforms.hot.value = cl(1 - c.t / .5, 0, 1); if (c.t >= 14) c.m.visible = false; }
    this.flash *= Math.exp(-(this.stop > 0 ? 9 : 15) * dt * (this.stop > 0 ? 3.3 : 1)); this.imp *= Math.exp(-9 * dt); const f = fin; if (this.shock > 0) { this.shock = Math.max(0, this.shock - dt * 2.6); v1.copy(this.sp).project(cam); f.shk.value.set(v1.x * .5 + .5, v1.y * .5 + .5, (1 - this.shock) ** .7 * 1.05, v1.z < 1 ? this.shock ** 1.5 * .055 * this.sk : 0); } else f.shk.value.w = 0; f.white.value = this.flash > .01 ? this.flash : 0; f.imp.value = this.imp > .02 ? this.imp * G.options2.shake : 0;
    const q = Math.ceil(cl(this.cd / (this.cd0 || COOL), 0, 1) * 40) / 40; if (q !== this.q) { if (!q && this.q > 0) { this.el.classList.remove('pop'); void this.el.offsetWidth; this.el.classList.add('pop'); } this.q = q; this.el.style.setProperty('--k', q); this.el.classList.toggle('cool', q > 0); }
    // returned shots leave rings of air behind
    for (const b of G.bullets.list) if (b.gen && !b.live && !b.rs && instant(b.spec)) { b.rs = 1; for (let i = 0; i < 6 && 5 + i * 7 < b.s; i++) { const p = V(), d = V(); G.bullets.along(b, 5 + i * 7, p, d); G.fx.ring(p, d, .8, 0x38ffe8, .32, .75); } } else if (b.gen && b.live) { if ((b.rs ??= 6) < b.s && (b.rn = (b.rn || 0) + 1) < 7) { b.rs = b.s + 7; G.fx.ring(b.p, b.d, .8, 0x38ffe8, .32, .75); } if (Math.random() < dt * 90) G.fx.glow.add({ x: b.p.x, y: b.p.y, z: b.p.z, vx: R(2.5), vy: R(2.5), vz: R(2.5), size: .035, st: .03, r: .5, gr: 3.6, b: 3.4, life: .3 }); }
  }
}
const NONE = build([]);
