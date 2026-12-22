// Pistol and rifle logic, and the bullets it fires. Bullets really travel: each step sweeps a short ray through the world.
import * as T from 'three';
import { RELOAD, RELOAD_AK, RELOAD_RL } from './viewmodel.js'; import { portalRay } from './portals.js';
const V = () => new T.Vector3(), v = V(), ax = V(), UP = new T.Vector3(0, 1, 0);
export const PLAIN = { speed: 190, rad: 0, curve: 0, bounce: 0, ghost: 0, homing: 0, split: 0, col: [1, .46, .10] };
export class Gun {
  constructor(emit) { this.emit = emit; this.cap = 12; this.rate = 1; this.quick = 1; this.kind = 'gun'; this.self = 0; this.reset(); }
  get auto() { return this.kind === 'ak'; }
  get R() { return this.kind === 'rpg' ? RELOAD_RL : this.auto ? RELOAD_AK : RELOAD; }
  reset() { this.mag = this.cap; this.cd = 0; this.reload = null; this.buf = 0; this.held = false; this.heat = 0; this.rest = 9; this.was = this.mag; this.idle = 0; this.fill = 0; this.bq = 0; }
  get busy() { return !!this.reload; }
  startReload() { if (this.single || this.reload || this.mag >= this.cap) return; this.reload = { t: 0, empty: this.mag === 0, s: 0, n: 0 }; this.emit('reload'); }
  cancel() { this.reload = null; }
  update(dt, on, fire) {
    if (this.self) { this.idle = this.mag < this.was || this.reload ? 0 : this.idle + dt; this.was = this.mag; if (this.idle > .5 && this.mag < this.cap && (this.fill += dt * this.self) >= (this.kind === 'rpg' ? 1.9 : 2.5 / this.cap)) { this.fill = 0; this.mag++; this.was = this.mag; } }
    const RELOAD = this.R; this.cd -= dt; this.buf -= dt; this.rest += dt; if (this.rest > .13) this.heat = Math.max(0, this.heat - dt * 2.4); if (!on) { this.cancel(); this.held = fire; return; } const press = fire && !this.held; this.held = fire; if (press) this.buf = .12;
    const r = this.reload; if (r && this.kind === 'rpg') { // rockets go in one at a time through the top; firing cuts the loop short
      const was = r.t; r.t += dt * this.quick; const pass = t => was < t && r.t >= t; if (press && this.mag > 0) r.stop = true; if (pass(RELOAD.open)) this.emit('lidOpen'); if (pass(RELOAD.up)) this.emit('rocketUp'); if (pass(RELOAD.slide)) this.emit('rocketSlide'); if (pass(RELOAD.in)) { this.mag++; this.emit('rocketIn'); } if (r.t >= RELOAD.again && r.t < RELOAD.shut - .1 && this.mag < this.cap && !r.stop) { r.t = RELOAD.loop; r.n++; return; } if (pass(RELOAD.shut)) this.emit('lidShut');
      if (r.t >= RELOAD.dur || r.t > RELOAD.ready && (this.buf > 0 || fire)) this.reload = null; else return;
    } else if (r) {
      const was = r.t; r.t += dt * this.quick; const pass = t => was < t && r.t >= t; if (pass(RELOAD.out - .08)) this.emit('magOut'); if (pass(RELOAD.out + .06)) this.emit('magDrop'); if (pass(RELOAD.in)) { this.mag = this.cap; this.emit('magIn'); } if (r.empty && pass(RELOAD.back)) this.emit('rackBack'); if (r.empty && pass(RELOAD.rack)) this.emit('rack');
      if (r.t >= (r.empty ? RELOAD.durEmpty : RELOAD.dur) || (r.t > (r.empty ? RELOAD.rack + .16 : RELOAD.in + .2) && (this.buf > 0 || this.auto && fire))) this.reload = null; else return; // may shoot as soon as the round is chambered
    }
    if (this.single) { if (this.cd <= 0 && (fire || this.buf > 0)) { this.buf = 0; this.cd = 1; this.mag = this.cap; this.emit('shot', false); } return; } // prop hunt: one bullet a second
    if (this.cd > 0) return; if (this.mag <= 0) { if (press) this.emit('dry'); if (this.buf > 0 || !fire || this.kind === 'rpg') this.startReload(); return; }
    if (this.kind === 'rpg') { if (fire || this.buf > 0) { this.buf = 0; this.cd = this.mag > 1 ? .5 / this.rate : .30; this.mag--; this.emit('shot', this.mag === 0); } return; }
    if (this.auto) { if (fire || this.buf > 0) { this.buf = 0; this.cd = Math.max(this.cd, -dt) + .092 / this.rate; this.mag--; this.emit('shot', this.mag === 0); this.heat = Math.min(1, this.heat + .085); this.rest = 0; } return; } // keeps its rhythm at any frame rate
    if (this.bq > 0) { this.bq = Math.min(this.bq, this.mag) - 1; this.cd = this.bq ? .055 : .13 / this.rate; this.mag--; this.emit('shot', this.mag === 0); return; } // the rest of a burst
    if (this.buf > 0 || fire && this.cd < -.055 / this.rate) { this.buf = 0; this.bq = Math.min(this.burst || 0, this.mag - 1); this.cd = this.bq ? .055 : .105 / this.rate; this.mag--; this.emit('shot', this.mag === 0); }
  }
}
export class Bullets {
  constructor(scene) {
    this.list = []; this.n = 2600; const n = this.n, g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([0, -1, 0, 1, -1, 0, 1, 1, 0, 0, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const A = (k, s) => { const a = new T.InstancedBufferAttribute(new Float32Array(n * s), s); a.setUsage(T.DynamicDrawUsage); g.setAttribute(k, a); return a; }; this.a = A('a', 3); this.b = A('b', 3); this.c = A('c', 4); this.w = A('w', 2); g.instanceCount = 0;
    this.mesh = new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, side: T.DoubleSide,
      vertexShader: `attribute vec3 a,b; attribute vec4 c; attribute vec2 w; varying vec2 u; varying vec4 vc; varying float m;
      void main(){ u=position.xy; vc=c; m=w.y; vec3 A=(viewMatrix*vec4(a,1.)).xyz, B=(viewMatrix*vec4(b,1.)).xyz; if(A.z>-.08) A=mix(B,A,clamp((-.08-B.z)/(A.z-B.z),0.,1.)); if(B.z>-.08) B=mix(A,B,clamp((-.08-A.z)/(B.z-A.z),0.,1.)); vec3 P=mix(A,B,u.x), d=normalize(B-A+vec3(1e-5)), s=normalize(cross(d,normalize(P))+vec3(1e-5)); float px=max(w.x,-P.z*min(.0011*(1.+m)*max(1.,w.x*(m>.5?18.:29.)),.004)); P+=s*u.y*px; gl_Position=projectionMatrix*vec4(P,1.); }`,
      fragmentShader: `varying vec2 u; varying vec4 vc; varying float m; void main(){ float y=1.-abs(u.y); float x=u.x; float f=m>.5? y*y*smoothstep(0.,1.,x)*smoothstep(1.,.985,x)*(.35+1.4*pow(x,6.)) : y*y*(.25+.75*x); vec3 c=m>.5? mix(vc.rgb,vec3(1.,.95,.82),pow(y,3.)*x) : vc.rgb; gl_FragColor=vec4(c*f*vc.a,min(1.,f*vc.a*(m>.5?1.:1.1))); }` })); this.mesh.frustumCulled = false; scene.add(this.mesh);
    // bullet holes
    this.holes = new T.InstancedMesh(new T.PlaneGeometry(.26, .26), new T.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -3, vertexShader: 'varying vec2 u; void main(){u=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u; void main(){ float r=length(u), a=atan(u.y,u.x); float cr=.5+.18*sin(a*3.)+.14*sin(a*7.+1.); float h=smoothstep(.24,.17,r), c=smoothstep(cr,cr*.3,r)*.5, rim=smoothstep(.09,.0,abs(r-.27))*.35; gl_FragColor=vec4(vec3(rim*.8),max(max(h*.96,c),rim)); }' }), 96); this.holes.count = 0; this.holes.frustumCulled = false; this.hi = 0; scene.add(this.holes);
  }
  clear() { this.list.length = 0; this.holes.count = 0; this.hi = 0; this.mesh.geometry.instanceCount = 0; }
  fire(eye, dir, muzzle, spec = PLAIN, extra) { const b = { o: eye.clone(), p: eye.clone(), d: dir.clone(), s: 0, off: muzzle.clone().sub(eye), live: true, t: 0, fade: 1, spec, up: UP.clone(), turn: 0, won: 0, bounces: spec.bounce, holes: 0, last: 0, side: spec.curve, ...extra }; b.path = [{ p: this.at(b, V()) }]; this.list.push(b); if (this.list.length > 220) this.list.splice(0, 1); return b; }
  at(b, out) { return out.copy(b.p).addScaledVector(b.off, Math.max(0, 1 - b.s / 14) ** 2); } // starts at the barrel, settles onto the crosshair line
  hole(p, n) { const q = new T.Quaternion().setFromUnitVectors(v.set(0, 0, 1), n).multiply(new T.Quaternion().setFromAxisAngle(new T.Vector3(0, 0, 1), Math.random() * 6)), i = this.hi++ % 96; this.holes.setMatrixAt(i, new T.Matrix4().compose(p.clone().addScaledVector(n, .012), q, new T.Vector3(1, 1, 1).multiplyScalar(.75 + Math.random() * .5))); this.holes.count = Math.max(this.holes.count, i + 1); this.holes.instanceMatrix.needsUpdate = true; }
  mark(b, brk) { b.path.push({ p: this.at(b, V()), brk }); b.last = b.s; if (b.path.length > 60 && !b.dry) b.path.shift(); }
  // Move one bullet forward by `left` metres: swerve, seek, portals, bounces, hits.
  // a bullet that goes through people remembers whom it has already been through
  fly(b, left, world, rays, hit) {
    const S = b.spec; let guard = 0; while (left > 1e-4 && b.live && guard++ < (b.dry ? 400 : 60)) {
        // Turning happens only at every 1.8 m of flight, never per frame: the same shot flies the same path on every computer.
        const bends = b.side && b.turn < 2.3, seeks = S.homing && b.won < .11 * S.homing, live = bends && b.s > 9 || seeks && b.s > 4; let L = Math.min(left, b.s < 14 ? 3 : 80); const out = S.back && !b.back; if (out) { if (b.s >= 45 - 1e-6) { this.home(b); hit('home', { p: b.p.clone(), b }); continue; } L = Math.min(L, 45 - b.s); } else if (b.back) { if (b.s >= b.end - 1e-6) { b.live = false; continue; } L = Math.min(L, b.end - b.s); }
        if (bends || seeks) { b.next ??= b.s; if (b.s >= b.next - 1e-6) { b.next += 1.8;
          if (bends && b.s > 10.7) { const a = Math.sign(b.side) * -.0648 * Math.min(Math.abs(b.side), 2); b.turn += Math.abs(a); b.d.applyAxisAngle(b.up, a); }
          if (seeks && b.s > 5.3) { const g = this.seek?.(b); if (g) { v.copy(g).sub(b.p); const D = v.length(); v.divideScalar(D); const c = Math.acos(Math.min(1, Math.max(-1, v.dot(b.d)))), a = Math.min(c, .0252, .11 * S.homing - b.won); if (c > .001) { b.won += a; b.d.applyAxisAngle(ax.crossVectors(b.d, v).normalize(), a).normalize(); } } } }
          L = Math.min(L, b.next - b.s); }
        const w = world.ray(b.p, b.d, L), max = w ? w.t : L, t = rays(b.p, b.d, max, b), pr = portalRay(world.portals, b.p, b.d, w ? w.t + .05 : L);
        if (pr && (!t || pr.t < t.t)) { b.p.addScaledVector(b.d, pr.t); b.s += pr.t; left -= pr.t; this.mark(b); hit('portalOut', { p: b.p.clone(), P: pr.P, b }); const P = pr.P; b.p.applyMatrix4(P.M).addScaledVector(P.link.n, .02); b.d.applyQuaternion(P.Q); b.off.applyQuaternion(P.Q); b.up.applyQuaternion(P.Q); b.holes++; if (b.holes > 12) b.live = false; this.mark(b, true); hit('portal', { p: b.p.clone(), P: P.link, b }); continue; }
        if (t && S.pierce && !b.dry && (b.thru ||= new Set()).size < S.pierce) { b.thru.add(t.id); b.s += t.t; b.p.addScaledVector(b.d, t.t); left -= t.t; this.mark(b); hit('target', { ...t, p: b.p.clone(), d: b.d.clone(), b }); continue; }
        if (t) { b.live = false; b.s += t.t; b.p.addScaledVector(b.d, t.t); hit('target', { ...t, p: b.p.clone(), d: b.d.clone(), b }); continue; }
        if (w) {
          b.s += w.t; b.p.addScaledVector(b.d, w.t); left -= w.t; const info = { p: b.p.clone(), n: w.n, d: b.d.clone(), box: w.box, b };
          if (w.box.glass) { if (b.dry) { b.p.addScaledVector(b.d, w.box.h.length() * .2 + .05); continue; } w.box.off = true; hit('glass', info); } else if (S.ghost && !w.box.shell) { hit('ghost', info); b.p.addScaledVector(b.d, .03); b.ghosted = true; } else if (b.bounces > 0) { b.bounces--; b.p.addScaledVector(w.n, .01); b.d.addScaledVector(w.n, -2 * b.d.dot(w.n)).normalize(); this.mark(b); b.off.set(0, 0, 0); hit('bounce', info); } else if (out) { b.p.addScaledVector(w.n, .02); this.home(b); hit('home', info); } else { b.live = false; hit('wall', info); }
        } else { b.s += L; b.p.addScaledVector(b.d, L); left -= L; if (b.s - b.last > (live ? 1.7 : b.s < 15 ? 2.6 : 60)) this.mark(b); if (S.split && !b.child && b.s > 18) { b.child = true; hit('split', { p: b.p.clone(), b }); } }
    }
  }
  home(b) { this.mark(b); b.off.set(0, 0, 0); b.back = true; b.side = 0; v.copy(b.o).sub(b.p); const D = v.length(); b.end = b.s + D + 4; if (D > .5) b.d.copy(v).divideScalar(D); } // boomerang: back to where it was fired from, and a little past it
  // Where would this bullet go? Same flight, nothing happens for real.
  trace(eye, dir, muzzle, spec, world, rays, extra) {
    const b = { o: eye.clone(), p: eye.clone(), d: dir.clone(), s: 0, off: muzzle.clone().sub(eye), live: true, t: 0, spec, up: UP.clone(), turn: 0, won: 0, bounces: spec.bounce, holes: 0, last: 0, side: spec.curve, dry: true, child: true, end: null, ...extra }; b.path = [{ p: this.at(b, V()) }];
    this.fly(b, 170, world, rays, (k, h) => { if (k === 'target' || k === 'wall') b.end = h; }); b.path.push({ p: this.at(b, V()) }); return b;
  }
  // rays: (o, d, max, bullet) => nearest body hit or null. hit(kind, info) tells the game what happened.
  update(dt, world, rays, hit) {
    let n = 0; const seg = (a, b, r, g, bl, al, w, m) => { if (n >= this.n) return; this.a.setXYZ(n, a.x, a.y, a.z); this.b.setXYZ(n, b.x, b.y, b.z); this.c.setXYZW(n, r, g, bl, al); this.w.setXY(n, w, m); n++; };
    for (const b of this.list) {
      const S = b.spec; b.t += dt; if (b.live) {
        this.fly(b, (S.rocket && !b.gen ? Math.min(S.speed, 24 + b.t * 260) : S.speed) * dt, world, rays, hit); /* a rocket is thrown out first, then its motor catches */ if (b.s > 280) b.live = false;
      } else b.fade -= dt / (S.vis ? .75 : .5);
      if (S.rocket || b.hush) continue; const rad = S.rad + (S.grow || 0) * Math.min(b.s, 60); // rockets are drawn by rockets.js, silent bullets not at all
      const [cr, cg, cb] = S.col, head = this.at(b, V()), vis = S.vis || 1, al = Math.min(1, .8 * vis) * Math.max(b.fade, 0) ** (vis > 1 ? .9 : 1.5) * Math.min(1, b.s / 6), wide = (1 + rad * 5) * vis, P = b.path; // the line it leaves behind follows the path it really took
      for (let i = 0; i < P.length; i++) { const q = P[i + 1]; if (q ? !q.brk : b.live || b.s > b.last) seg(P[i].p, q ? q.p : head, cr * 1.25, cg * 1.08, cb * 1.6, al * Math.min(1, .25 + (i + 1) / P.length), .017 * wide, 0); }
      if (b.live || b.fade > .82) { const T0 = V().copy(b.d).multiplyScalar(-Math.min(b.s, rad > .05 ? 2.2 + rad * 8 : Math.min(9 + b.s * .06, Math.max(2, b.s - b.last + 1.5)))).add(head), k = 3.6 * (b.live ? 1 : (b.fade - .82) / .18); seg(T0, head, cr, cg, cb, k, .028 * wide, 1); if (rad > .05) seg(V().copy(b.d).multiplyScalar(-rad * 1.6).add(head), V().copy(b.d).multiplyScalar(rad * .8).add(head), cr, cg, cb, k * 1.2, rad * 2.1, 1); }
    }
    this.list = this.list.filter(b => b.live || b.fade > 0); this.mesh.geometry.instanceCount = n; for (const a of [this.a, this.b, this.c, this.w]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; }
  }
}
