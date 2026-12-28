// Particles, shards, rings, wind streaks and the grapple rope.
import * as T from 'three'; import { still, ease, loose } from './still.js';
const R = (a = 1) => (Math.random() * 2 - 1) * a, v = new T.Vector3(), q = new T.Quaternion(), m4 = new T.Matrix4(), q2 = new T.Vector3(), one = new T.Vector3(1, 1, 1);

class Sprites { // camera-facing quads; stretch turns them into streaks along their velocity
  constructor(scene, n, add) {
    this.n = n; this.i = 0; this.p = Array.from({ length: n }, () => ({ life: 0 }));
    const g = new T.InstancedBufferGeometry(); g.setAttribute('position', new T.Float32BufferAttribute([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0], 3)); g.setIndex([0, 1, 2, 0, 2, 3]);
    const A = (k, s) => { const a = new T.InstancedBufferAttribute(new Float32Array(n * s), s); a.setUsage(T.DynamicDrawUsage); g.setAttribute(k, a); return a; };
    this.o = A('o', 3); this.d = A('d', 3); this.c = A('c', 4); this.s = A('s', 2); g.instanceCount = 0;
    this.mesh = new T.Mesh(g, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: add ? T.AdditiveBlending : T.NormalBlending, side: T.DoubleSide,
      vertexShader: `attribute vec3 o,d; attribute vec4 c; attribute vec2 s; varying vec2 u; varying vec4 vc; varying float st;
      void main(){ u=position.xy; vc=c; vec4 a=viewMatrix*vec4(o,1.); vec3 dv=(viewMatrix*vec4(d,0.)).xyz; float L=length(d); st=step(.0001,L);
        if(L>.0001){ vec3 ax=dv/L; vec3 sd=normalize(cross(ax,normalize(-a.xyz)+vec3(1e-4))); a.xyz+=ax*position.y*(L*.5+s.x)+sd*position.x*s.x; } else a.xy+=position.xy*s.x; gl_Position=projectionMatrix*a; }`,
      fragmentShader: `varying vec2 u; varying vec4 vc; varying float st; void main(){ float r=length(u); float a=st>.5?(1.-abs(u.x))*(1.-u.y*u.y):smoothstep(1.,.1,r); gl_FragColor=vec4(vc.rgb*${add ? 'vc.a*a' : '1.'},vc.a*a); }` }));
    this.mesh.frustumCulled = false; scene.add(this.mesh);
  }
  add(o) { const p = this.p[this.i = (this.i + 1) % this.n]; p.x = o.x ?? 0; p.y = o.y ?? 0; p.z = o.z ?? 0; p.vx = o.vx ?? 0; p.vy = o.vy ?? 0; p.vz = o.vz ?? 0; p.g = o.g ?? 0; p.drag = o.drag ?? 0; p.size = o.size ?? .05; p.grow = o.grow ?? 0; p.st = o.st ?? 0; p.r = o.r ?? 1; p.gr = o.gr ?? 1; p.b = o.b ?? 1; p.a = o.a ?? 1; p.life = p.max = o.life ?? 1; p.floor = o.floor ?? -1e9; p.fade = o.fade ?? 0; p.fz = o.fz ?? loose(); p.dim = p.dimK = 0; }
  update(dt0) {
    let n = 0; const { o, d, c, s } = this, oa = o.array, da = d.array, ca = c.array, sa = s.array;
    for (const p of this.p) {
      if (p.life <= 0) continue; const dt = p.fz && still.F.length ? ease(p, dt0, p.fz) : dt0; if (p.dimK) { p.dimK = 0; p.dim = Math.min(1, p.dim + 5 * dt0); } p.life -= dt; if (p.life <= 0) continue; const k = Math.exp(-p.drag * dt); p.vy -= p.g * dt; p.vx *= k; p.vy *= k; p.vz *= k; p.x += p.vx * dt; p.y += p.vy * dt; p.z += p.vz * dt; if (p.y < p.floor) { p.y = p.floor; p.vy *= -.4; } p.size += p.grow * dt;
      const t = p.life / p.max; const n3 = n * 3, n4 = n * 4; oa[n3] = p.x; oa[n3 + 1] = p.y; oa[n3 + 2] = p.z; da[n3] = p.vx * p.st; da[n3 + 1] = p.vy * p.st; da[n3 + 2] = p.vz * p.st; ca[n4] = p.r; ca[n4 + 1] = p.gr; ca[n4 + 2] = p.b; ca[n4 + 3] = p.a * (p.fade ? Math.min(1, (1 - t) * 5) : 1) * Math.min(1, t * 1.6) * (p.dim && p.size > .1 ? 1 - .88 * p.dim : 1); sa[n * 2] = p.size; n++;
    }
    this.mesh.geometry.instanceCount = n; for (const a of [o, d, c, s]) { a.clearUpdateRanges(); a.addUpdateRange(0, n * a.itemSize); a.needsUpdate = true; }
  }
  clear() { for (const p of this.p) p.life = 0; }
}

const CLEAR = new T.Color(1, 1, 1), SMOKED = [new T.Color(.42, .16, 1.1), new T.Color(.20, .16, .42), new T.Color(1.1, .42, .12), new T.Color(.9, .95, 1.2)];
export class FX {
  constructor(scene) {
    this.scene = scene; this.glow = new Sprites(scene, 1500, true); this.dust = new Sprites(scene, 360, false);
    const sg = new T.BufferGeometry(); sg.setAttribute('position', new T.Float32BufferAttribute([-.5, -.4, .02, .55, -.3, .02, .05, .6, .02, -.5, -.4, -.02, .55, -.3, -.02, .05, .6, -.02], 3)); sg.setIndex([0, 1, 2, 5, 4, 3, 0, 3, 1, 3, 4, 1, 1, 4, 2, 4, 5, 2, 2, 5, 0, 5, 3, 0]); sg.computeVertexNormals();
    this.sh = new T.InstancedMesh(sg.toNonIndexed(), new T.MeshStandardMaterial({ color: 0xbfeeff, roughness: .05, metalness: .2, transparent: true, opacity: .55, envMapIntensity: 2, side: T.DoubleSide, forceSinglePass: true /* or three works the shader out twice again in every frame */, depthWrite: false }), 420); this.sh.geometry.computeVertexNormals(); this.sh.setColorAt(0, CLEAR); this.sh.count = 0; this.sh.frustumCulled = false; scene.add(this.sh); this.shards = [];
    this.ch = new T.InstancedMesh(new T.DodecahedronGeometry(1, 0).scale(1, .62, .8), new T.MeshStandardMaterial({ color: 0xffffff, roughness: .9, flatShading: true }), 260); this.stone = new T.Color(0x8d949c); this.ch.setColorAt(0, this.stone); this.ch.count = 0; this.ch.frustumCulled = false; scene.add(this.ch); this.chips = [];
    this.rings = Array.from({ length: 24 }, () => { const m = new T.Mesh(new T.RingGeometry(.82, 1, 48), new T.MeshBasicMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, forceSinglePass: true })); m.visible = false; scene.add(m); return { m, t: 0 }; }); this.ri = 0;
    // rope: a tube rebuilt every frame
    this.NS = 56; this.NR = 6; const rg = new T.BufferGeometry(), n = (this.NS + 1) * this.NR, ix = []; rg.setAttribute('position', new T.BufferAttribute(new Float32Array(n * 3), 3)); rg.setAttribute('normal', new T.BufferAttribute(new Float32Array(n * 3), 3));
    for (let i = 0; i < this.NS; i++) for (let j = 0; j < this.NR; j++) { const a = i * this.NR + j, b = i * this.NR + (j + 1) % this.NR; ix.push(a, b, a + this.NR, b, b + this.NR, a + this.NR); } rg.setIndex(ix);
    this.rope = new T.Mesh(rg, new T.MeshStandardMaterial({ color: 0x20242e, roughness: .5, metalness: .4, emissive: 0xff6a18, emissiveIntensity: .35 })); this.rope.frustumCulled = false; this.rope.visible = false; scene.add(this.rope);
  }
  ring(p, n, r, col = 0xffffff, dur = .4, a = .5) { const o = this.rings[this.ri = (this.ri + 1) % this.rings.length]; o.t = o.dur = dur; o.r = r; o.a = a; o.m.visible = true; o.m.position.copy(p).addScaledVector(n, .04); o.m.quaternion.setFromUnitVectors(v.set(0, 0, 1), n); o.m.material.color.set(col); }
  // what a jetpack leaves behind: sparks of flame that die at once and a little smoke. a: a body (pos, yaw, vel, size)
  exhaust(a, dt) {
    a.fume = (a.fume || 0) + dt * 60; const z = a.size, s = Math.sin(a.yaw), c = Math.cos(a.yaw);
    for (; a.fume >= 1; a.fume--) { const g = Math.random() < .5 ? -1 : 1, x = a.pos.x + (s * .17 + c * .06 * g) * z, y = a.pos.y + 1.02 * z, q = a.pos.z + (c * .17 - s * .06 * g) * z, w = -5 - Math.random() * 4;
      this.glow.add({ x, y, z: q, vx: a.vel.x * .7 + R() * 1.2, vy: a.vel.y * .5 + w, vz: a.vel.z * .7 + R() * 1.2, drag: 2, size: .075 * z, grow: -.25, r: .10, gr: .50, b: 1.5, life: .12 + Math.random() * .16 });
      if (Math.random() < .4) this.dust.add({ x, y: y - .4 * z, z: q, vx: a.vel.x * .3 + R() * 2, vy: w * .6, vz: a.vel.z * .3 + R() * 2, drag: 3, size: .12 * z, grow: .5, r: .8, gr: .84, b: .9, a: .22, life: .4 + Math.random() * .4 }); }
  }
  puff(p, n, count, sp, size = .16, a = .28) { for (let i = 0; i < count; i++) { const t = v.set(R(), R(), R()); t.addScaledVector(n, -t.dot(n)).normalize().multiplyScalar(sp * (.4 + Math.random())).addScaledVector(n, sp * .25 * Math.random()); this.dust.add({ x: p.x + t.x * .05, y: p.y + t.y * .05, z: p.z + t.z * .05, vx: t.x, vy: t.y, vz: t.z, drag: 4, size, grow: size * 2.2, r: .85, gr: .9, b: .96, a: a * (.5 + Math.random() * .5), life: .35 + Math.random() * .4 }); } }
  sparks(p, n, count, sp, dir = null, hot = true) { for (let i = 0; i < count; i++) { const s = sp * (.3 + Math.random()); this.glow.add({ x: p.x, y: p.y, z: p.z, vx: (n.x + R(.8)) * s + (dir ? dir.x : 0), vy: (n.y + R(.8)) * s + (dir ? dir.y : 0), vz: (n.z + R(.8)) * s + (dir ? dir.z : 0), g: 16, drag: 1, size: .013, st: .035, r: hot.isColor ? hot.r * 4 : hot ? 4 : 1, gr: hot.isColor ? hot.g * 4 : hot ? 1.7 : 3, b: hot.isColor ? hot.b * 4 : hot ? .4 : 4, life: .15 + Math.random() * .4 }); } }
  glass(b, at, vel) {
    const n = Math.min(210, 90 + b.size[0] * b.size[1] * 2.2); for (let i = 0; i < n; i++) { const x = b.pos[0] + R(b.size[0] / 2), y = b.pos[1] + R(b.size[1] / 2), z = b.pos[2] + R(b.size[2] / 2), d = Math.hypot(x - at.x, y - at.y, z - at.z), k = 1 / (1 + d * .22); this.shards.push({ p: new T.Vector3(x, y, z), v: new T.Vector3(vel.x * k * (.8 + Math.random() * .9) + R(2.5) + (x - at.x) * k * 2.5, vel.y * k * .5 + R(2.5) + (y - at.y) * k * 2.5 + 1, vel.z * k * (.8 + Math.random() * .9) + R(2)), q: new T.Quaternion().random(), w: new T.Vector3(R(), R(), R()).normalize(), ws: 3 + Math.random() * 12, s: .08 + Math.random() ** 2 * .34, t: 1.4 + Math.random() * 1.6, f: b.pos[1] - b.size[1] / 2 }); }
    if (this.shards.length > 420) this.shards.splice(0, this.shards.length - 420); this.sparks(at, v.set(0, .3, 0).clone(), 24, 7, vel.clone().multiplyScalar(.4), false);
  }
  // a dead plasma orb hits the floor: thin splinters, a ring of dust, and the last ember lets go
  orb(p) {
    for (let i = 0; i < 96; i++) { const a = Math.random() * 6.283, s = .3 + Math.random() ** 2 * 3.4, u = .8 + Math.random() * 3.6; this.shards.push({ p: new T.Vector3(p.x + Math.cos(a) * .03, p.y + .05, p.z + Math.sin(a) * .03), v: new T.Vector3(Math.cos(a) * s, u, Math.sin(a) * s), q: new T.Quaternion().random(), w: new T.Vector3(R(), R(), R()).normalize(), ws: 6 + Math.random() * 16, s: .030 + Math.random() ** 2 * .100, t: 2.4 + Math.random() * 2.2, f: p.y - .045, c: SMOKED[Math.random() < .45 ? 0 : Math.random() < .5 ? 1 : Math.random() < .3 ? 2 : 3] }); } if (this.shards.length > 420) this.shards.splice(0, this.shards.length - 420);
    const n = new T.Vector3(0, 1, 0), c = p.clone().setY(p.y + .03), V1 = new T.Color(.62, .25, 1.25); this.ring(c, n, .95, 0xa468ff, .38, .8); this.sparks(c, n, 42, 3.4, null, V1); this.puff(c, n, 9, 1.0, .09, .24); this.glow.add({ x: c.x, y: c.y + .02, z: c.z, vx: 0, vy: 0, vz: 0, size: .55, grow: .8, r: 1.6, gr: .8, b: 3.4, life: .16 });
    for (let i = 0; i < 14; i++) this.glow.add({ x: c.x + R(.05), y: c.y, z: c.z + R(.05), vx: R(.25), vy: .25 + Math.random() * .55, vz: R(.25), drag: 1.6, size: .050 + Math.random() * .045, grow: .05, r: .5, gr: .16, b: 1.2, a: .6, life: .5 + Math.random() * .7 }); // the smoke that was in it
  }
  streaks(dt, cam, vel, amount) { // thin lines of air rushing past
    this.sa = (this.sa || 0) + amount * dt * 95; const sp = vel.length(); if (sp < 1) { this.sa = 0; return; } const d = vel.clone().divideScalar(sp);
    while (this.sa > 1) { this.sa--; const a = Math.random() * 6.283, r = 1.6 + Math.random() * 4.5, s = v.set(R(), R(), R()); s.addScaledVector(d, -s.dot(d)).normalize().multiplyScalar(r); this.glow.add({ x: cam.x + s.x + d.x * (9 + Math.random() * 12), y: cam.y + s.y + d.y * (9 + Math.random() * 12), z: cam.z + s.z + d.z * (9 + Math.random() * 12), vx: -d.x * 9, vy: -d.y * 9, vz: -d.z * 9, st: .16 + amount * .22, size: .009, r: .8, gr: .92, b: 1, a: .3 + amount * .35, life: .42, fade: true }); }
  }
  setRope(from, to, amp, phase) {
    this.rope.visible = true; const P = this.rope.geometry.attributes.position, N = this.rope.geometry.attributes.normal, ax = to.clone().sub(from), L = ax.length(); if (L < .01) return; ax.divideScalar(L); const s = new T.Vector3(ax.z, 0, -ax.x); if (s.lengthSq() < .01) s.set(1, 0, 0); s.normalize(); const u = new T.Vector3().crossVectors(s, ax);
    for (let i = 0, k = 0; i <= this.NS; i++) { const t = i / this.NS, e = Math.sin(t * Math.PI) ** .7, w = amp * e, a = t * L * .9 + phase, x = Math.cos(a) * w, y = Math.sin(a * 1.13) * w, rad = .011 + .02 * Math.min(1, t * L * .15), cx = from.x + ax.x * L * t + s.x * x + u.x * y, cy = from.y + ax.y * L * t + s.y * x + u.y * y, cz = from.z + ax.z * L * t + s.z * x + u.z * y;
      for (let j = 0; j < this.NR; j++, k++) { const b = j / this.NR * 6.283, c = Math.cos(b), z = Math.sin(b), nx = s.x * c + u.x * z, ny = s.y * c + u.y * z, nz = s.z * c + u.z * z; P.setXYZ(k, cx + nx * rad, cy + ny * rad, cz + nz * rad); N.setXYZ(k, nx, ny, nz); } }
    P.needsUpdate = N.needsUpdate = true;
  }
  // spent cases: tumble, bounce off whatever is below, ring once
  initCases(geo) { this.cg = new T.InstancedMesh(geo, new T.MeshStandardMaterial({ vertexColors: true, roughness: .28, metalness: .85, envMapIntensity: 2.4 }), 40); this.cg.count = 0; this.cg.frustumCulled = false; this.scene.add(this.cg); this.cases = []; }
  initBig(geo) { this.cb = new T.InstancedMesh(geo, this.cg.material, 12); this.cb.count = 0; this.cb.frustumCulled = false; this.scene.add(this.cb); } // rifle cases
  ejectCase(p, vel, q0, big) { this.cases.push({ big,  p: p.clone(), v: vel, q: q0.clone(), w: new T.Vector3(R(.4), R(.6), 1).normalize(), ws: 14 + Math.random() * 16, t: 3.2, n: 0 }); if (this.cases.length > 40) this.cases.shift(); }
  updateCases(dt, world, ping) {
    this.cases = this.cases.filter(c => (c.t -= dt) > 0); this.cases.forEach((c, i) => {
      if (!c.rest) { c.v.y -= 15 * dt; const L = c.v.length() * dt, d = v.copy(c.v).normalize().clone(), h = world.ray(c.p, d, L + .02); if (h && c.v.dot(h.n) < 0) { c.p.addScaledVector(d, Math.max(h.t - .02, 0)); const k = c.v.dot(h.n); c.v.addScaledVector(h.n, -1.42 * k).multiplyScalar(.62); c.ws *= .55; if (c.n++ === 0) ping(c.big); if (c.n > 5 || c.v.lengthSq() < .12 && h.n.y > .7) c.rest = true; } else c.p.addScaledVector(c.v, dt); c.q.premultiply(q.setFromAxisAngle(c.w, c.ws * dt)); }
      }); let a = 0, b = 0; for (const c of this.cases) { m4.compose(c.p, c.q, v.setScalar((c.big ? 1.35 : 1.15) * Math.min(1, c.t * 3))); if (!c.big) this.cg.setMatrixAt(a++, m4); else if (b < 12) this.cb.setMatrixAt(b++, m4); } this.cg.count = a; this.cb.count = b; if (a) this.cg.instanceMatrix.needsUpdate = true; if (b) this.cb.instanceMatrix.needsUpdate = true;
  }
  // Bullet strike: a flash, spikes of light thrown off the surface, sparks along the bounce, chips of wall and a plume of dust. big: 0 for a normal bullet, 2 and up for a cannonball
  impact(p, n, d, { big = 0, col = null, dim = 1, soft = null } = {}) {
    const b = v.copy(d).addScaledVector(n, -2 * d.dot(n)).lerp(n, .45).normalize().clone(), B = Math.min(big, 2.6), own = col && (col[2] > .3 || col[1] > .62), c = own ? col : [1, .52, .16], G = this.glow, D = this.dust, x = p.x + n.x * .03, y = p.y + n.y * .03, z = p.z + n.z * .03;
    // One bullet hole gets everything. Under a hail of them each gets less: there is only room for so many sparks, and they would push each other out
    const now = performance.now(); this.busy = (this.busy || 0) * Math.exp((this.busyT - now || 0) / 170) + 1; this.busyT = now; const few = Math.min(1, Math.max(.22, 9 / this.busy)), hot = soft ? 0 : few, full = few > .6;
    const cone = (w, s) => { const a = [n.x * (1 - w * .5) + b.x * .35 + R(w), n.y * (1 - w * .5) + b.y * .35 + R(w), n.z * (1 - w * .5) + b.z * .35 + R(w)], k = a[0] * n.x + a[1] * n.y + a[2] * n.z; if (k < .08) for (let i = 0; i < 3; i++) a[i] += [n.x, n.y, n.z][i] * (.12 - k); return a.map(q => q * s); };
    /* soft: the colour of what gives splinters or powder instead of sparks */ if (!soft) { G.add({ x: x + n.x * .05, y: y + n.y * .05, z: z + n.z * .05, size: (.34 + .5 * B) * dim, grow: (-2.2 - 2.5 * B) * dim, r: 6 * dim, gr: 4.4 * dim, b: 3 * dim, a: .9, life: .08 + .02 * B }); G.add({ x, y, z, size: (.55 + .85 * B) * dim, grow: .8 + B, r: c[0] * 1.5 * dim, gr: c[1] * 1.5 * dim, b: c[2] * 1.5 * dim, a: .5, life: .17 + .07 * B }); }
    for (let i = 0; i < (6 + 5 * B) * hot; i++) { const [q, w, e] = cone(.85, 11 + Math.random() * 15 + 7 * B); G.add({ x, y, z, vx: q, vy: w, vz: e, drag: 9, st: .045 + .012 * B, size: .020 + .014 * B, r: c[0] * 5 + .8, gr: c[1] * 5 + .5, b: c[2] * 5 + .3, a: .85, life: .09 + Math.random() * .07 + .03 * B }); }
    for (let i = 0; i < (13 + 15 * B) * hot; i++) { const [q, w, e] = cone(1.0, (3 + Math.random() * 9) * (1 + .35 * B)), h = 2.5 + Math.random() * 2.5; G.add({ x, y, z, vx: q, vy: w, vz: e, g: 15, drag: .9, st: .032, size: .010 + .006 * Math.random() + .004 * B, r: h * (own ? c[0] + .2 : 1), gr: h * (own ? c[1] + .2 : .44), b: h * (own ? c[2] + .2 : .1), life: .22 + Math.random() * (.45 + .2 * B) }); }
    for (let i = 0; i < (6 + 6 * B) * few; i++) { const [q, w, e] = cone(.5, (1.2 + Math.random() * 4) * (1 + .3 * B)); D.add({ x, y, z, vx: q, vy: w, vz: e, drag: 4.5, g: .7, size: .045 + .06 * B, grow: .5 + .55 * B, r: soft ? soft[0] : .80, gr: soft ? soft[1] : .81, b: soft ? soft[2] : .84, a: soft ? .20 : .30, life: .4 + Math.random() * .5 + .25 * B }); }
    if (B > .3) this.puff(p, n, (6 + 5 * B) * few, 3 + 2.4 * B, .10 + .06 * B, .26);
    const q = v.set(x, y, z).clone(), A = this.air; if (A) { A.ring(q, n, .60 + 1.0 * B, c, .20 + .08 * B, .75 + .1 * B); if (B > .8 && full) { A.ring(q, n, 1.9 + B * 1.1, [1, .85, .65], .42, .55); A.ring(q.addScaledVector(n, .25), n, .9 + .5 * B, [1, .95, .85], .22, .5); } }
    if (this.world) this.chip(p, n, b, Math.ceil((soft ? 7 : 3 + 7 * B) * few), .018 + .016 * B, 3.2 + 1.6 * B, soft);
  }
  chip(p, n, b, count, size, sp, soft) { const col = soft ? new T.Color(...soft).multiplyScalar(.62) : this.stone, long = soft && soft[0] > soft[2] * 1.8 ? 3.4 : 1; /* wood breaks into splinters */ // bits of wall
    const h = this.world.ray(v.copy(p).addScaledVector(n, .15).clone(), new T.Vector3(0, -1, 0), 30), f = h ? h.p.y : -1e9; for (let i = 0; i < count; i++) { const k = sp * (.4 + Math.random()); this.chips.push({ p: new T.Vector3(p.x + n.x * .04, p.y + n.y * .04, p.z + n.z * .04), v: new T.Vector3((n.x + b.x * .5 + R(.7)) * k, (n.y + b.y * .5 + R(.7)) * k + 1.6, (n.z + b.z * .5 + R(.7)) * k), q: new T.Quaternion().random(), w: new T.Vector3(R(), R(), R()).normalize(), ws: 8 + Math.random() * 20, s: size * (.5 + Math.random() * 1.1), t: .9 + Math.random() * .9, f, col, long }); } if (this.chips.length > 260) this.chips.splice(0, this.chips.length - 260);
  }
  hitBurst(p, n, d, big) { for (let i = 0; i < (big ? 34 : 14); i++) { const s = (big ? 7 : 4.5) * (.3 + Math.random()); this.glow.add({ x: p.x, y: p.y, z: p.z, vx: (n.x * .7 - d.x * .2 + R(.8)) * s, vy: (n.y * .7 + .3 + R(.8)) * s, vz: (n.z * .7 - d.z * .2 + R(.8)) * s, g: 13, drag: 1.4, size: big ? .022 : .016, st: .03, r: 5, gr: big ? 1.6 : .55, b: .3, life: .2 + Math.random() * .4 }); } this.glow.add({ x: p.x, y: p.y, z: p.z, size: big ? .6 : .28, grow: -2.4, r: 4, gr: .9, b: .5, a: .8, life: .11 }); }
  clear() { this.glow.clear(); if (this.cases) this.cases.length = 0; this.dust.clear(); this.shards.length = this.chips.length = 0; for (const r of this.rings) { r.t = 0; r.m.visible = false; } }
  update(dt) {
    this.glow.update(dt); this.dust.update(dt);
    for (const r of this.rings) if (r.t > 0) { r.t -= dt; const k = 1 - Math.max(r.t, 0) / r.dur; r.m.scale.setScalar(r.r * (.15 + .85 * (1 - (1 - k) ** 3))); r.m.material.opacity = r.a * (1 - k); if (r.t <= 0) r.m.visible = false; }
    this.shards = this.shards.filter(s => (s.t -= dt) > 0); this.shards.forEach((s, i) => { const all = dt; if (still.F.length) { dt = ease(s.p, all, s.fz ||= 1.7 + Math.random()); s.t += all - dt; } s.v.y -= 20 * dt; s.p.addScaledVector(s.v, dt); if (s.p.y < s.f + .03 && s.p.y > s.f - .5) { s.p.y = s.f + .03; s.v.y *= -.3; s.v.x *= .8; s.v.z *= .8; s.ws *= .8; } s.q.multiply(q.setFromAxisAngle(s.w, s.ws * dt)); this.sh.setMatrixAt(i, m4.compose(s.p, s.q, v.setScalar(s.s * Math.min(1, s.t * 2)))); this.sh.setColorAt(i, s.c || CLEAR); dt = all; }); if (this.shards.length) this.sh.instanceColor.needsUpdate = true; this.sh.count = this.shards.length; this.sh.instanceMatrix.needsUpdate = true;
    if (this.chips.length || this.ch.count) { this.chips = this.chips.filter(s => (s.t -= dt) > 0); this.chips.forEach((s, i) => { const all = dt; if (still.F.length) { dt = ease(s.p, all, s.fz ||= 1.7 + Math.random()); s.t += all - dt; } s.v.y -= 19 * dt; s.p.addScaledVector(s.v, dt); if (s.p.y < s.f + s.s * .6) { s.p.y = s.f + s.s * .6; s.v.y *= -.36; s.v.x *= .6; s.v.z *= .6; s.ws *= .45; } s.q.multiply(q.setFromAxisAngle(s.w, s.ws * dt)); this.ch.setMatrixAt(i, m4.compose(s.p, s.q, v.setScalar(s.s * Math.min(1, s.t * 4)).multiply(q2.set(s.long, 1 / Math.sqrt(s.long), 1 / Math.sqrt(s.long))))); this.ch.setColorAt(i, s.col); dt = all; }); this.ch.count = this.chips.length; this.ch.instanceMatrix.needsUpdate = this.ch.instanceColor.needsUpdate = true; }
  }
}
