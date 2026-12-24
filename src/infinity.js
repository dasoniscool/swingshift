// Infinity, for the admin: nothing that flies at you ever arrives. Shots, rockets, orbs, beams, blades, fire and splinters creep to a halt in front of you, hang there,
// are pushed aside when you walk into them, and fly on the moment they are out of reach. The sums are in still.js.
// Everyone's copy can show it; only the admin file can switch it on. Others see what is stopped, never the thing that stops it.
import * as T from 'three'; import { ADMIN } from './sword.js'; import { V, UP, R, cl } from './spells.js'; import { still, OUT, hold, meets, carry, gap } from './still.js'; import { Quads } from './plasma.js'; import { Hand, Track } from './rig.js'; import { instant } from './gun.js'; import { MORE } from './powers.js'; import { BIG } from './size.js';
const MAX = 170, N = 12, FWD = V(0, 0, -1), v1 = V(), v2 = V(), v3 = V(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), m1 = new T.Matrix4(), tc = new T.Color(), sm = u => u * u * (3 - 2 * u), AIR = [.62, .80, 1.25], $ = s => document.querySelector(s);
// a jacketed bullet, nose along -z, one unit long
const slug = () => { const P = [[0, -.5], [.150, -.5], [.170, -.47], [.170, -.40], [.150, -.385], [.172, -.36], [.175, .02], [.166, .14], [.140, .27], [.098, .38], [.045, .46], [0, .5]].map(([r, y]) => new T.Vector2(r, y)), g = new T.LatheGeometry(P, 18).rotateX(-Math.PI / 2), p = g.attributes.position, c = new Float32Array(p.count * 3); for (let i = 0; i < p.count; i++) { const z = -p.getZ(i), k = z > .27 ? [.95, .52, .26] : z < -.36 ? [.22, .17, .13] : [.80, .37, .15]; c.set(k, i * 3); } g.setAttribute('color', new T.BufferAttribute(c, 3)); return g; };
export class Infinity {
  constructor(G) {
    this.G = G; const S = G.scene, add = m => { m.visible = false; m.frustumCulled = false; S.add(m); return m; }; this.on = false; this.k = 0; this.t = 0; this.ramp = new Map(); this.quiet = 0; this.n = 0; this.push = 0; still.me = 'me';
    this.slugs = add(new T.InstancedMesh(slug(), new T.MeshStandardMaterial({ vertexColors: true, roughness: .24, metalness: .82, envMapIntensity: 2.6 }), MAX)); this.slugs.count = 0; this.slugs.setColorAt(0, tc.set(1, 1, 1)); this.q = new Quads(S, 1000, [.16, .55, 1.6], [1.9, 2.4, 3.0]);
    // what only its owner sees: rings in the air where something was stopped, each half as wide as the one around it
    this.u = { p: { value: Array.from({ length: N }, () => new T.Vector4(0, 1, 0, 9)) }, s: { value: new Array(N).fill(0) }, go: { value: new T.Vector4(0, 0, -1, 9) }, t: { value: 0 } }; this.pi = 0;
    this.shell = add(new T.Mesh(new T.SphereGeometry(1, 64, 40), new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.BackSide, blending: T.AdditiveBlending, uniforms: this.u, vertexShader: 'varying vec3 o; void main(){ o=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
      fragmentShader: `varying vec3 o; uniform vec4 p[${N}],go; uniform float s[${N}],t; void main(){ vec3 n=normalize(o), c=vec3(0.); for(int i=0;i<${N};i++){ float g=p[i].w; if(g>1.4||s[i]<=0.) continue; float a=acos(clamp(dot(n,p[i].xyz),-1.,1.)), f=exp(-g*3.4)*s[i], w=a-g*.95; float wave=exp(-w*w*90.)*.8+exp(-pow(a-g*.55,2.)*160.)*.45; float z=abs(fract(log2(a*2.4+.004)-g*.9)-.5)*2., rings=smoothstep(.80,.98,z)*exp(-a*3.6)*smoothstep(.012,.05,a), dot0=exp(-a*a*900.)*1.6; c+=mix(vec3(.42,.68,1.25),vec3(.72,.55,1.3),clamp(a*1.6,0.,1.))*(wave*.34*exp(-a*1.5)+rings*.55+dot0)*f; }
        float g=go.w; if(g<1.2){ float a=acos(clamp(dot(n,go.xyz),-1.,1.)), w=a-g*3.4, band=exp(-w*w*26.), z=abs(fract(log2(a*1.2+.01)*2.)-.5)*2.; c+=vec3(.40,.66,1.3)*band*(.20+.9*smoothstep(.86,.99,z))*(1.-g/1.2)*.8; } gl_FragColor=vec4(c,1.); }` }))); this.shell.renderOrder = 8;
    this.el = Object.assign(document.createElement('div'), { id: 'inf', innerHTML: '<svg viewBox="0 0 64 32"><path d="M32 16C26 7 20 4 14 4a12 12 0 0 0 0 24c6 0 12-3 18-12s12-12 18-12a12 12 0 0 1 0 24c-6 0-12-3-18-12z"/><path class="f" pathLength="100" d="M32 16C26 7 20 4 14 4a12 12 0 0 0 0 24c6 0 12-3 18-12s12-12 18-12a12 12 0 0 1 0 24c-6 0-12-3-18-12z"/></svg><b></b>' }); $('#hud')?.append(this.el);
    G.bullets.onHold = (b, f) => this.caught(b, f); G.bullets.onGo = b => this.gone(b); for (const X of [G.rockets, G.plasma]) { const f = X.burst; X.burst = (p, size, quiet) => this.blast(p, size, () => f.call(X, p, size, quiet)); }
    this.block = (p, d, L) => this.G.W.ray(p, v3.set(d.x, d.y, d.z).clone(), L);
  }
  warm(show) { this.slugs.setMatrixAt(0, m1.makeScale(0, 0, 0)); this.slugs.count = 1; show(this.slugs); show(this.shell); this.G.vm.sign && show(this.G.vm.sign); }
  // nothing can touch me at this moment
  get live() { const G = this.G; return this.on && (G.mode === 'play' || G.mode === 'mpmenu') && !G.dead() && !(G.mp?.level && G.mp.down) && G.cur.id !== 'menu' && !G.hunted(); }
  toggle() {
    const G = this.G; if (!ADMIN || !this.on && (G.hunted() || G.dead() || G.mp?.level && G.mp.down)) return; this.on = !this.on; G.vm.infinity(this.on); G.body.inT = 0; G.body.inOn = this.on; G.au.play(this.on ? 'infOn' : 'infOff'); this.t = 0; this.wait = this.on ? .60 : 0; if (this.on) { this.waved = false; G.C.punch -= 3; }
  }
  off() { this.on = false; this.k = 0; }
  // before anything flies this frame: where everybody with Infinity stands
  update(dt) {
    const G = this.G, F = still.F, L = G.rules(), O = L === G.mp ? L : null; if (this.on && (G.cur.id === 'menu' || G.hunted())) this.off(); this.t += dt; F.length = 0; still.me = L?.me || 'me';
    const put = (id, pos, h, z, vel, mine) => { let k = this.ramp.get(id) || 0; k = Math.min(1, k + dt / .30); this.ramp.set(id, k); this.seen.add(id); const k0 = z / BIG; F.push({ id, x: pos.x, z: pos.z, y0: pos.y + .30 * k0, y1: Math.max(pos.y + .4 * k0, pos.y + h - .55 * k0), vx: vel.x, vy: vel.y, vz: vel.z, k0, out: OUT * k0 * (.35 + .65 * sm(k)), mine }); }; this.seen = new Set();
    if (this.live && (this.on && this.t > .42 || this.ramp.has(still.me))) put(still.me, G.at, G.P.height, L?.St?.size || BIG, G.P.vel, true); if (O?.level) for (const r of O.R.values()) if (!r.dead && r.flags & MORE.inf) put(r.id, r.av.pos, 1.8 * r.St.size, r.St.size, r.av.vel, false);
    for (const id of this.ramp.keys()) if (!this.seen.has(id)) this.ramp.delete(id); this.quiet -= dt;
    if (this.on && !this.waved && this.t > .62) { this.waved = true; const d = G.cam.getWorldDirection(V()); this.u.go.value.set(d.x, d.y, d.z, 0); G.C.punch += 7; }
  }
  // ── something ran into it
  caught(b, f) {
    const G = this.G, S = b.spec, h = b.held, w = S.rocket ? .55 : S.rail ? .9 : .30 + S.rad * 3; b.t0 = 0; if (!h.again) { G.bullets.air.ring(b.p, b.d, w * 1.5, AIR, .34, .55); G.bullets.air.ring(v1.copy(b.p).addScaledVector(b.d, .12), b.d, w * .75, AIR, .55, .40); this.bell(b.p, S.rocket ? .55 : S.rail ? .7 : 1.05 + R(.16), S.rocket || S.rail ? 1 : .55); if (S.rail) { G.view.flash(b.p, 1.2, new T.Color(.35, .65, 1)); G.fx.glow.add({ x: b.p.x, y: b.p.y, z: b.p.z, size: .8, grow: -2, r: .5, gr: 1.5, b: 4, life: .22 }); } }
    if (f.mine) this.ripple(b.p, S.rocket || S.rail ? 1.5 : .8, h.again); let n = 0, old = null; for (const o of G.bullets.list) if (o.held && o.live && o !== b) { n++; old ||= o; } if (n >= MAX - 4 && old) { old.live = false; old.fade = 0; old.held = null; this.dust(old.p); }
  }
  gone(b) { const G = this.G; if (b.held?.again) return; G.bullets.air.ring(b.p, b.d, .5 + (b.spec.rocket ? .5 : 0), AIR, .22, .5); if (this.quietGo > G.time) return; this.quietGo = G.time + .04; G.au.playAt('infGo', b.spec.rocket ? .6 : 1, b.p, G.cam, 45); }
  bell(p, x, v) { const G = this.G; if (this.quiet > 0) return; this.quiet = .035; G.au.playAt('infStop', x, p, G.cam, 26 + 30 * v); }
  dust(p) { for (let i = 0; i < 5; i++) this.G.fx.glow.add({ x: p.x, y: p.y, z: p.z, vx: R(.5), vy: R(.5), vz: R(.5), size: .012, r: .6, gr: .8, b: 1.4, life: .4 }); }
  ripple(p, s = 1, again) { if (again) return; const G = this.G, i = this.pi = (this.pi + 1) % N, d = v1.copy(p).sub(this.shell.position).normalize(); this.u.p.value[i].set(d.x, d.y, d.z, 0); this.u.s.value[i] = s; }
  // a fist, a blade, a spell, the edge of an explosion: it had no body to hang in the air, but it did not get through either
  touch(m) { const G = this.G, d = v2.set(m.v[0], 0, m.v[2]); if (m.x) d.set(G.at.x - m.x[0], 0, G.at.z - m.x[2]); if (d.lengthSq() < .01) d.set(0, 0, 1); d.normalize(); const p = V(G.at.x - d.x * 1.8, G.at.y + G.P.height * .62, G.at.z - d.z * 1.8); this.ripple(p, cl(.5 + m.d / 50, .5, 1.6)); G.bullets.air.ring(p, d.clone(), .55, AIR, .35, .45); this.bell(p, .8, .8); }
  // everything an explosion throws out in here may be stopped
  blast(p, size, f) {
    const C = this.G.C, s = C.shake, u = C.punch; still.src++; try { f(); } finally { still.src--; } const F = still.F.find(f => f.mine); if (!F) return; const D = gap(F, p.x, p.y, p.z); if (D > size * 1.6 + F.out) return; C.shake = s + (C.shake - s) * .18; C.punch = u + (C.punch - u) * .18; this.ripple(p, 1.8); this.bell(p, .42, 1);
  }
  // ── thrown blades have a flight of their own (kunai.js): true while it hangs in the air
  blade(k, dt) {
    const d = v2.copy(k.v).normalize().clone(); if (k.held) { if (!carry(k.held, k.p, d, dt, this.block)) return true; k.held = null; k.path = [{ p: k.p.clone(), s: k.s }]; k.age = k.s / 456; k.freed = true; this.gone({ p: k.p, d, spec: {} }); return false; }
    const L = k.v.length() * dt; for (const f of still.F) { if (f.id === k.who || k.own && f.mine) continue; const m = meets(f, k.p, d, L); if (!m || this.G.W.ray(k.p, d, m.t)) continue; k.p.addScaledVector(d, m.t); k.s += m.t; k.path.push({ p: k.p.clone(), s: k.s }); k.off.set(0, 0, 0); k.held = hold(f, m.miss, .1); this.G.bullets.air.ring(k.p, d, .6, AIR, .4, .5); this.bell(k.p, 1.4, 1); if (f.mine) this.ripple(k.p, 1.1, k.freed); return true; } return false;
  }
  // ── how the stopped things look, every frame
  draw(dt) {
    const G = this.G, Q = this.q, air = G.bullets.air, cam = G.cam.position; Q.begin(dt); let n = 0, all = 0, push = 0; const time = G.time;
    for (const b of G.bullets.list) {
      const h = b.held; if (!h || !b.live) continue; const S = b.spec, D = b.p.distanceTo(cam), f = still.F.find(f => f.id === h.id), mine = !!f?.mine; if (mine) { all++; push = Math.max(push, h.push); } h.roll += h.sp * dt; h.sp += ((S.rail ? 0 : .35) - h.sp) * (1 - Math.exp(-2.2 * dt)); const hot = Math.exp(-h.t * 1.5), c = S.col;
      if ((h.beat -= dt) < 0) { h.beat = 1.3 + Math.random() * 1.8; if (D < 16 && !b.hush) air.ring(v1.copy(b.p).addScaledVector(b.d, .10), b.d, S.rocket || S.rail ? .42 : .17 + S.rad * 2, AIR, .9, .20); } // the air it is still leaning on
      if (h.push > 1.2 && Math.random() < dt * Math.min(h.push, 9) * 3) G.fx.glow.add({ x: b.p.x + R(.05), y: b.p.y + R(.05), z: b.p.z + R(.05), vx: h.vx * .25, vy: h.vy * .25, vz: h.vz * .25, st: .05, size: .008, r: .5, gr: .8, b: 1.6, life: .35, drag: 2 });
      if (S.rocket || b.hush) { if (S.rocket) Q.put(0, v1.copy(b.p).addScaledVector(b.d, .25).clone(), b.p, .30, [.30, .48, .9], .10 + .15 * hot); continue; }
      if (S.rail) { // a bolt of lightning that has been told to wait: a bright rod, its point splayed against nothing
        const L = 2.6 * Math.min(1, h.t * 9 + .2), a = b.p.clone(), e = a.clone().addScaledVector(b.d, -L), w = .032 * (1 + .5 * (b.form?.pow || 0)) * (S.tiny || 1), br = .82 + .18 * Math.sin(time * 5 + h.roll); Q.put(3, a, e, w * 2.6, c, .55 * br); Q.put(3, a, a.clone().addScaledVector(b.d, -L * .55), w * 1.3, [.5, .8, 1.6], br); Q.put(0, a, a, .34 + .2 * hot, [c[0] * .8, c[1] * .8, c[2] * .9], .75); Q.put(0, a, a, .10, [1.6, 2, 2.6], .9);
        if (Math.random() < dt * 26 && D < 30) { const s = v1.set(R(), R(), R()); s.addScaledVector(b.d, -s.dot(b.d)).normalize(); Q.bolt(a, a.clone().addScaledVector(s, .28 + .45 * Math.random()).addScaledVector(b.d, -.10 - .5 * Math.random()), .013, .13, .22, .3); } if (Math.random() < dt * 9) Q.bolt(e.clone().lerp(a, Math.random()), e.clone().lerp(a, Math.random()), .010, .10, .14); continue; }
      const s = (.165 + Math.min(S.rad, .5) * 1.6) * (S.snipe ? 1.45 : 1) * (S.tiny || 1); if (n < MAX) { q1.setFromUnitVectors(FWD, b.d).multiply(q2.setFromAxisAngle(FWD, h.roll)); const wob = .10 * Math.exp(-h.t * 3) * Math.sin(h.t * 60); q1.multiply(q2.setFromAxisAngle(UP, wob)); this.slugs.setMatrixAt(n, m1.compose(b.p, q1, v1.set(s * 1.12, s * 1.12, s))); this.slugs.setColorAt(n++, tc.setRGB(1 + 5 * hot, 1 + 2.2 * hot, 1 + .7 * hot)); }
      const L = (.16 + .7 * hot) * (1 + S.rad * 3), t = v1.copy(b.p).addScaledVector(b.d, -s * .5).clone(); Q.put(3, t, t.clone().addScaledVector(b.d, -L), .016 + S.rad * .4 + .02 * hot, c, .28 + .4 * hot); Q.put(0, t, t, .08 + S.rad * 1.2 + .07 * hot, c, .22 + .22 * hot); // the last of its line still glows behind it
    }
    this.slugs.count = n; this.slugs.visible = n > 0; if (n) { this.slugs.instanceMatrix.needsUpdate = true; this.slugs.instanceColor.needsUpdate = true; } Q.end();
    for (const k of G.punch?.kun?.air || []) if (k.held && k.live) { if (still.F.find(f => f.id === k.held.id)?.mine) { all++; push = Math.max(push, k.held.push); } if (Math.random() < dt * .8) air.ring(k.p, v1.copy(k.v).normalize().clone(), .3, AIR, .8, .2); }
    const U = this.u, F = still.F.find(f => f.mine); U.t.value = time % 100; let busy = U.go.value.w < 1.2; U.go.value.w += dt; for (const p of U.p.value) { if (p.w < 1.4) busy = true; p.w += dt; } this.shell.visible = busy && !!F && (G.vm.scene.visible || G.third.hide); if (F) { this.shell.position.set(F.x, (F.y0 + F.y1) / 2 + .25, F.z); this.shell.scale.setScalar(2.05 * F.k0); }
    const live = this.live; this.n = all; this.push += (push - this.push) * (1 - Math.exp(-10 * dt)); G.au.still?.(live ? .35 + .65 * Math.min(1, all / 14) : 0, Math.min(1, this.push / 8)); if (this.el.on !== live) { this.el.on = live; this.el.classList.toggle('on', live); } const tx = all ? String(all) : ''; if (this.el.tx !== tx) { this.el.tx = tx; this.el.lastChild.textContent = tx; }
  }
}

// ── the left hand. On: two fingers crossed in front of your face, then the palm goes out and the air gives way. Off: the palm turns up and closes
const ON = new Track([0, [-.22, -.44, -.30, .6, 0, .5]], [.24, [-.112, -.145, -.36, 1.42, -.05, 1.34], 'o'], [.48, [-.105, -.130, -.355, 1.50, -.05, 1.42]], [.58, [-.135, -.165, -.33, 1.36, 0, -.35]], [.70, [-.120, -.135, -.55, 1.20, .06, -1.40], 'o'], [1.12, [-.124, -.142, -.54, 1.17, .06, -1.42]], [1.50, [-.27, -.46, -.36, .7, 0, -.7]]);
const OFF = new Track([0, [-.24, -.44, -.34, .7, 0, .6]], [.20, [-.125, -.205, -.43, .72, -.10, 1.52], 'o'], [.38, [-.125, -.195, -.42, .78, -.10, 1.56]], [.52, [-.128, -.225, -.41, .70, -.10, 1.50]], [.88, [-.27, -.48, -.36, .5, 0, .9]]);
// pinky, ring, middle, index (sideways: they cross), thumb over the two that are folded
const SIGN = [[1.35, 1.62, .95, -.04], [1.32, 1.62, .95, -.02], [.20, .10, .06, -.20], [-.06, .12, .08, .30], [.75, .55, .60, .30]], OPEN = [[.02, .08, .05, .30], [-.03, .04, .03, .11], [-.05, .03, .03, -.07], [-.03, .05, .03, -.26], [-.20, .05, .05, -.55]], CUP = [[.34, .42, .30, -.12], [.28, .38, .28, -.05], [.26, .36, .26, .04], [.26, .34, .26, .14], [.15, .25, .25, -.15]], GRIP = [[1.42, 1.72, 1.05, .05], [1.45, 1.74, 1.05, .02], [1.45, 1.74, 1.05, -.02], [1.40, 1.72, 1.05, -.06], [.40, .30, 1.2, .12]];
export const LAST = { on: 1.50, off: .88 };
export function signMesh() { return new T.Mesh(new T.PlaneGeometry(2, 2), new T.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, blending: T.AdditiveBlending, uniforms: { k: { value: 0 }, m: { value: 0 } }, vertexShader: 'varying vec2 u; void main(){ u=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }',
  fragmentShader: 'varying vec2 u; uniform float k,m; void main(){ float r=length(u), a=atan(u.y,u.x); vec3 c; if(m<.5){ float s=pow(abs(cos(a*2.)),40.)*exp(-r*3.4), g=exp(-r*r*70.); c=(vec3(.45,.72,1.5)*s*1.4+vec3(1.6,1.9,2.4)*g)*k; } else { float e=k*.95, w=r-e, z=abs(fract(log2(r*2.+.01)*1.5-k*2.)-.5)*2.; c=vec3(.42,.68,1.4)*(exp(-w*w*220.)*1.3+smoothstep(.84,.98,z)*exp(-pow(r-e*.6,2.)*26.)*.7)*(1.-k)*(1.-k); } gl_FragColor=vec4(c*smoothstep(1.,.85,r),1.); }' })); }
// vm: the hands you see. h: the left one, pose: what its fingers would be doing otherwise, ox, oy: how the view sways
export function gesture(vm, h, pose, dt, ox, oy) {
  const t = vm.infT += dt, on = vm.infOn, end = on ? LAST.on : LAST.off, M = vm.sign; if (t >= end) { M.visible = false; return pose; } const a = (on ? ON : OFF).at(t), w = sm(cl(t / .13, 0, 1)) * sm(cl((end - t) / .30, 0, 1)), q = q1.setFromEuler(new T.Euler(a[3], a[4], Math.PI / 2 + a[5], 'YXZ')), shake = on && t > .30 && t < .52 ? Math.sin(t * 160) * .0009 * (t - .30) / .22 : on && t > .70 ? Math.exp(-(t - .70) * 9) * Math.sin(t * 90) * .004 : 0;
  v1.set(a[0] + ox + shake, a[1] + oy, a[2] + shake); h.o.position.lerp(v1, w); h.o.quaternion.slerp(q, w); h.elb.lerp(v2.set(-.33, -.50, .08), w); const f = on ? Hand.mix(SIGN, OPEN, sm(cl((t - .54) / .13, 0, 1))) : Hand.mix(CUP, GRIP, sm(cl((t - .36) / .14, 0, 1)));
  M.visible = on && (t > .26 && t < .54 || t > .66 && t < 1.15); if (M.visible) { const U = M.material.uniforms, s = t < .54; U.m.value = s ? 0 : 1; U.k.value = s ? sm(cl((t - .26) / .18, 0, 1)) * cl((.54 - t) / .06, 0, 1) : (t - .66) / .49; M.position.set(0, .0, s ? -.185 : -.06).applyQuaternion(h.o.quaternion).add(h.o.position); if (!s) M.position.z -= .08; M.scale.setScalar(s ? .09 : .12 + .42 * U.k.value); } return Hand.mix(pose, f, w);
}
