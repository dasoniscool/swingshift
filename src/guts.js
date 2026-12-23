// The soft parts: intestines and sinews are ropes that hang between pieces, stretch, tear and drape over whatever they fall on. Also the blood that lands on your screen.
import * as T from 'three';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), rnd = (a = 1) => (Math.random() * 2 - 1) * a, cl = T.MathUtils.clamp, v1 = V(), v2 = V(), v3 = V(), v4 = V(), v5 = V(), STEP = 1 / 60;
const MAX = 28, RINGS = 60, SIDES = 7, VR = RINGS * SIDES, COS = Array.from({ length: SIDES }, (_, i) => [Math.cos(i / SIDES * 6.2832), Math.sin(i / SIDES * 6.2832)]);
export class Ropes {
  constructor(scene, mat, gore) {
    this.gore = gore; this.list = []; this.free = Array.from({ length: MAX }, (_, i) => MAX - 1 - i); const g = this.geo = new T.BufferGeometry(), ix = [];
    for (let r = 0; r < MAX; r++) for (let i = 0; i < RINGS - 1; i++) for (let s = 0; s < SIDES; s++) { const a = r * VR + i * SIDES + s, b = r * VR + i * SIDES + (s + 1) % SIDES; ix.push(a, b, b + SIDES, a, b + SIDES, a + SIDES); }
    for (const [k, n] of [['position', 3], ['normal', 3], ['color', 3]]) { const a = new T.BufferAttribute(new Float32Array(MAX * VR * n), n); a.setUsage(T.DynamicDrawUsage); g.setAttribute(k, a); } g.setIndex(ix); g.setDrawRange(0, 0); this.mesh = new T.Mesh(g, mat); this.mesh.frustumCulled = false; this.mesh.visible = false; scene.add(this.mesh);
  }
  // a, b: what each end holds on to ({ c: corpse, q: piece, p: point in the piece's space }) or null for a loose end
  add(a, b, { at, n = 20, L = 1.1, r = .021, dir = null, gut = true, life = 12, slack = 1.45, sp = 1.6 } = {}) {
    if (!this.free.length) { const old = this.list.shift(); if (!old) return null; this.wipe(old.slot); this.free.push(old.slot); } const slot = this.free.pop(), from = at || this.hold(a, V()), to = b ? this.hold(b, V()) : from, p = [];
    for (let i = 0; i < n; i++) { const u = i / (n - 1), x = from.clone().lerp(to, u).add(v1.set(rnd(.012), rnd(.012), rnd(.012))), v = V(rnd(.5), rnd(.4), rnd(.5)); if (dir) v.addScaledVector(dir, sp * (.3 + u * .9)); p.push({ p: x, o: x.clone().addScaledVector(v, -STEP) }); }
    const R = { slot, a, b, p, seg: L / (n - 1), r, gut, life: this.gore.keep?.() ? 1e9 : life, t: 0, acc: 0, still: 0, slack, seed: Math.random() * 40, fresh: true, grow: gut ? .22 : 1 }; this.list.push(R); this.range(); return R;
  }
  hold(e, out) { return out.copy(e.p).applyMatrix4(e.q.M || e.q.m0); }
  gone(e) { return e.c.gone || e.q.dead; }
  range() { const m = this.list.reduce((a, r) => Math.max(a, r.slot + 1), 0); this.geo.setDrawRange(0, m * (RINGS - 1) * SIDES * 6); this.mesh.visible = m > 0; }
  wipe(slot) { const P = this.geo.attributes.position; P.array.fill(0, slot * VR * 3, (slot + 1) * VR * 3); P.addUpdateRange(slot * VR * 3, VR * 3); P.needsUpdate = true; }
  step(R, W) {
    const P = R.p, n = P.length, A = R.a, B = R.b, g = -17 * STEP * STEP; R.grow = Math.min(1, R.grow + STEP * 1.5); const L = R.seg * R.grow;
    if (!R.near || (R.k = (R.k || 0) + 1) % 12 === 0) { const b = new T.Box3(); for (const x of P) b.expandByPoint(x.p); b.expandByScalar(2.5); R.near = W.solids.filter(s => s.max.x > b.min.x && s.min.x < b.max.x && s.max.y > b.min.y && s.min.y < b.max.y && s.max.z > b.min.z && s.min.z < b.max.z); }
    for (const x of P) { v1.copy(x.p).sub(x.o).multiplyScalar(.982); const l = v1.length(); if (l > .3) v1.multiplyScalar(.3 / l); x.o.copy(x.p); x.p.add(v1); x.p.y += g; }
    for (let k = 0; k < 9; k++) { if (A) this.hold(A, P[0].p); if (B) this.hold(B, P[n - 1].p); const f = k & 1; for (let j = 0; j < n - 1; j++) { const i = f ? n - 2 - j : j, a = P[i].p, b = P[i + 1].p, wa = A && i === 0 ? 0 : 1, wb = B && i === n - 2 ? 0 : 1; if (!(wa + wb)) continue; v1.copy(b).sub(a); const l = v1.length() || 1e-5; v1.multiplyScalar((l - L) / l / (wa + wb)); if (wa) a.add(v1); if (wb) b.sub(v1); }
      if (k % 3 === 1) for (let i = 0; i < n - 2; i++) { const a = P[i].p, b = P[i + 2].p; v1.copy(b).sub(a); const l = v1.length() || 1e-5, m = L * 1.45; if (l < m) { v1.multiplyScalar((m - l) / l * .3); a.sub(v1); b.add(v1); } } }
    for (const x of P) for (const b of R.near) { if (b.off) continue; const p = x.p, r = R.r; if (p.x + r < b.min.x || p.x - r > b.max.x || p.z + r < b.min.z || p.z - r > b.max.z || p.y + r < b.min.y || p.y - r > b.max.y) continue; const c = W.capsuleBox(p, p.y, p.y, r, b); if (!c) continue; p.addScaledVector(c.n, c.depth); v1.copy(p).sub(x.o); const q = v1.dot(c.n); v1.addScaledVector(c.n, -q); if (!x.wet && R.gut) { x.wet = 1; if (Math.random() < .4) this.gore.mark(v2.copy(p).addScaledVector(c.n, -r).clone(), c.n, b, .10 + Math.random() * .14); } x.o.copy(p).addScaledVector(v1, -.55); }
    // pulled too far: it tears
    if (A && B && R.t > .1) { const s = this.hold(A, v2).distanceTo(this.hold(B, v3)); if (s > R.seg * (n - 1) * R.slack) { const e = Math.random() < .5; if (e) R.a = null; else R.b = null; R.torn = true; const x = P[e ? 0 : n - 1]; this.gore.spray(x.p, v1.copy(P[n >> 1].p).sub(x.p).normalize(), R.gut ? 12 : 5, 3, .5); if (R.gut) this.gore.sound('squelch', x.p, .9); } }
    if (++R.sn % 20 === 0 || !R.sn) { R.sn = R.sn || 1; let far = 0; for (const x of P) { if (x.s) far = Math.max(far, x.s.distanceToSquared(x.p)); (x.s = x.s || V()).copy(x.p); } R.still = far < 4e-4 && R.t > 1.2 || R.t > 8 ? R.still + 1 : 0; }
  }
  update(dt, W) {
    let ch = false; for (const R of this.list) { R.t += dt; if (R.a && this.gone(R.a)) R.a = null; if (R.b && this.gone(R.b)) R.b = null; if (R.t > R.life) { this.wipe(R.slot); this.free.push(R.slot); R.dead = ch = true; continue; } const end = R.t > R.life - .5; if (R.still >= 2 && !R.fresh && !end) continue; R.acc = Math.min(R.acc + dt, .05); let did = R.fresh || end; while (R.acc >= STEP) { R.acc -= STEP; this.step(R, W); did = true; } if (did) this.draw(R, end ? Math.max((R.life - R.t) / .5, 0) : 1); R.fresh = false; }
    if (ch) { this.list = this.list.filter(r => !r.dead); this.range(); }
  }
  wake(p, r, f) { for (const R of this.list) { let hit = false; for (const x of R.p) { const l = v1.copy(x.p).sub(p).length(); if (l < r) { hit = true; x.o.addScaledVector(v1.divideScalar(l || 1).setY(Math.abs(v1.y) + .4), -STEP * f * (1 - l / r)); } } if (hit) { R.still = 0; R.sn = 1; R.near = null; } } }
  draw(R, k) { // a tube along the smoothed rope, pinched into bulges like the real thing
    const { position: AP, normal: AN, color: AC } = this.geo.attributes, P = R.p, n = P.length, o = R.slot * VR; let i3 = o * 3; const up = v4.set(.3, .9, .2);
    for (let i = 0; i < RINGS; i++) { const u = i / (RINGS - 1) * (n - 1), j = Math.min(n - 2, u | 0), f = u - j, a = P[Math.max(j - 1, 0)].p, b = P[j].p, c = P[j + 1].p, d = P[Math.min(j + 2, n - 1)].p, f2 = f * f, f3 = f2 * f, w0 = -.5 * f3 + f2 - .5 * f, w1 = 1.5 * f3 - 2.5 * f2 + 1, w2 = -1.5 * f3 + 2 * f2 + .5 * f, w3 = .5 * f3 - .5 * f2, D0 = -1.5 * f2 + 2 * f - .5, D1 = 4.5 * f2 - 5 * f, D2 = -4.5 * f2 + 4 * f + .5, D3 = 1.5 * f2 - f;
      const x = a.x * w0 + b.x * w1 + c.x * w2 + d.x * w3, y = a.y * w0 + b.y * w1 + c.y * w2 + d.y * w3, z = a.z * w0 + b.z * w1 + c.z * w2 + d.z * w3; v1.set(a.x * D0 + b.x * D1 + c.x * D2 + d.x * D3, a.y * D0 + b.y * D1 + c.y * D2 + d.y * D3, a.z * D0 + b.z * D1 + c.z * D2 + d.z * D3); if (v1.lengthSq() < 1e-12) v1.set(0, 1, 0); v1.normalize(); up.addScaledVector(v1, -up.dot(v1)); if (up.lengthSq() < 1e-6) up.set(v1.y, -v1.x, .1); up.normalize(); v2.crossVectors(v1, up);
      const s = i / (RINGS - 1), e = Math.min(1, Math.min(s, 1 - s) * 14 + .12), pinch = R.gut ? Math.abs(Math.sin(i * 1.05 + R.seed)) : 1, r = R.r * k * (R.gut ? (.70 + .42 * pinch ** .6) * (.9 + .16 * Math.sin(i * .37 + R.seed * 3)) : .55 + .8 * Math.abs(s - .5)) * (R.gut ? e : 1), bl = R.gut ? .5 + .5 * Math.sin(i * .61 + R.seed * 2) * Math.sin(i * .23 + R.seed) : .5;
      for (let q = 0; q < SIDES; q++) { const [cc, ss] = COS[q], nx = up.x * cc + v2.x * ss, ny = up.y * cc + v2.y * ss, nz = up.z * cc + v2.z * ss; AP.array[i3] = x + nx * r; AP.array[i3 + 1] = y + ny * r; AP.array[i3 + 2] = z + nz * r; AN.array[i3] = nx; AN.array[i3 + 1] = ny; AN.array[i3 + 2] = nz; const h = pinch * (.72 + .28 * cc); if (R.gut) { AC.array[i3] = .30 + .42 * h; AC.array[i3 + 1] = (.03 + .20 * h) * (.35 + .65 * bl); AC.array[i3 + 2] = (.035 + .16 * h) * (.4 + .6 * bl); } else { AC.array[i3] = .42; AC.array[i3 + 1] = .035; AC.array[i3 + 2] = .035; } i3 += 3; } }
    for (const A of [AP, AN, AC]) { A.addUpdateRange(o * 3, VR * 3); A.needsUpdate = true; }
  }
  clear() { for (const r of this.list) { this.wipe(r.slot); this.free.push(r.slot); } this.list.length = 0; this.range(); }
}
// Blood that hits your eyes: thrown at the edges of the screen, runs down a little and is gone in a second or two. The middle stays clear.
export class Lens {
  constructor() { this.L = Array.from({ length: 3 }, () => { const c = document.createElement('canvas'); c.width = 480; c.height = 270; c.style.cssText = 'position:fixed;inset:-3% 0 0 0;width:100%;height:106%;pointer-events:none;opacity:0;z-index:1;will-change:opacity,transform'; document.body.append(c); return { c, x: c.getContext('2d'), t: 9 }; }); this.i = 0; }
  hit(k = 1) { // k 0..1
    const l = this.L[this.i = (this.i + 1) % 3], x = l.x; x.clearRect(0, 0, 480, 270); const n = 3 + k * 7 | 0; for (let i = 0; i < n; i++) { const a = Math.random() * 6.283, R = .72 + Math.random() * .42, cx = 240 + Math.cos(a) * 240 * R, cy = 135 + Math.sin(a) * 135 * R, r = (7 + Math.random() ** 2 * 26) * (.6 + k * .7), blob = (bx, by, br) => { const g = x.createRadialGradient(bx - br * .25, by - br * .3, br * .1, bx, by, br); g.addColorStop(0, 'rgba(150,8,12,.62)'); g.addColorStop(.72, 'rgba(110,3,7,.72)'); g.addColorStop(.92, 'rgba(60,0,3,.80)'); g.addColorStop(1, 'rgba(60,0,3,0)'); x.fillStyle = g; x.beginPath(); x.arc(bx, by, br, 0, 6.3); x.fill(); };
      blob(cx, cy, r); for (let j = 0; j < 7; j++) { const b = a + rnd(.9), d = r * (1.1 + Math.random() * 1.5); blob(cx + Math.cos(b) * d, cy + Math.sin(b) * d * .9, r * (.08 + Math.random() * .28)); } const w = r * .16, h = r * (1 + Math.random() * 2.2); x.fillStyle = 'rgba(96,2,6,.66)'; if (r > 15) { x.beginPath(); x.roundRect(cx + rnd(r * .4), cy, w * 2, h, w); x.fill(); } }
    l.t = 0; l.T = 1.1 + k * .9; l.k = .55 + .4 * k;
  }
  update(dt) { for (const l of this.L) { if (l.t > 5) continue; l.t += dt; const u = l.t / l.T; if (u >= 1) { l.t = 9; l.c.style.opacity = 0; continue; } l.c.style.opacity = (l.k * Math.min(1, l.t * 30) * (1 - Math.max(0, u - .25) / .75) ** 1.3).toFixed(3); l.c.style.transform = `translateY(${(u * u * 2.6).toFixed(2)}%)`; } }
  clear() { for (const l of this.L) { l.t = 9; l.c.style.opacity = 0; } }
}
