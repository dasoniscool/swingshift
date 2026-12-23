// Red training players: patrol, react, ragdoll when shot, respawn. All of them are drawn with one instanced mesh per body part.
import { BIG } from './size.js';
import * as T from 'three';
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), M = () => new T.Matrix4(), UP = V(0, 1, 0), RX = V(1, 0, 0), one = V(1, 1, 1), cl = T.MathUtils.clamp, q1 = new T.Quaternion(), e1 = new T.Euler(), v1 = V(), v2 = V(), v3 = V(), v4 = V(), m1 = M(), m2 = M();
const PARTS = ['DPelvis', 'DChest', 'DHead', 'DEyes', 'UL', 'UR', 'FL', 'FR', 'TL', 'TR', 'SL', 'SR'], GEO = { UL: 'DUarm', UR: 'DUarm', FL: 'DFarm', FR: 'DFarm', TL: 'DThigh', TR: 'DThigh', SL: 'DShin', SR: 'DShin' };
const HIP = .925, SH = V(.178, .315, 0), HJ = V(.095, -.03, 0), UA = .28, FA = .30, TH = .42, SN = .42;
// ragdoll: points and sticks
const PT = ['hl', 'hr', 'sl', 'sr', 'nk', 'hd', 'el', 'er', 'wl', 'wr', 'kl', 'kr', 'fl', 'fr'], I = Object.fromEntries(PT.map((k, i) => [k, i])), RAD = PT.map(k => k === 'hd' ? .13 : k[0] === 'h' || k[0] === 's' ? .1 : .07);
const STICK = 'hl hr,sl sr,hl sl,hr sr,hl sr,hr sl,nk sl,nk sr,nk hl,nk hr,hd nk,hd sl,hd sr,sl el,sr er,el wl,er wr,hl kl,hr kr,kl fl,kr fr'.split(',').map(s => s.split(' ').map(k => I[k]));
const fr = new T.Frustum(), ball = new T.Sphere(V(), 1.5 * BIG);
const ICE = [.35, 9, 26], VENOM = [.45, 17, 1.5], FIRE = [22, 5.5, .5];
// how a weapon is held: right upper arm (up, in), right elbow, then the left arm
const HOLD = { gun: [1.42, .10, -.05, 1.18, -.55, .22], ak: [.62, .12, .95, 1.10, -.42, .42], plasma: [.62, .12, .95, 1.10, -.42, .42], rail: [.62, .12, .95, 1.10, -.42, .42], rpg: [.35, .05, 1.95, .75, -.35, 1.25], blade: [.95, -.25, .75, .80, -.55, .95] };
// a thin edge of light around bodies, so they stand out from the walls
// a little sun somewhere near lights everybody from its side: xyz where, w how strong. lamp() keeps the strongest one of this frame
export const SUNLIT = { value: new T.Vector4(0, 0, 0, 0) }, lamp = (p, k) => { if (k >= SUNLIT.value.w) SUNLIT.value.set(p.x, p.y, p.z, k); };
export const rim = m => { m.onBeforeCompile = s => { s.uniforms.uSun = SUNLIT; s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nuniform vec4 uSun;').replace('#include <opaque_fragment>', 'if(uSun.w>.004){ vec3 sl=(viewMatrix*vec4(uSun.xyz,1.)).xyz+vViewPosition; float sd=dot(sl,sl); outgoingLight+=(diffuseColor.rgb+vec3(.02))*vec3(2.6,1.15,.30)*uSun.w*max(dot(normal,sl/sqrt(sd+1e-4))*.8+.2,0.)/(1.+sd*.10); } float rm=pow(1.-saturate(dot(normal,normalize(vViewPosition))),2.6); outgoingLight+=(diffuseColor.rgb*.75+vec3(.05,.08,.11))*rm*(.5+.5*normal.y);\n#include <opaque_fragment>'); }; m.customProgramCacheKey = () => 'rim'; return m; };
export const BODY = { PARTS, GEO, HIP, SH, HJ, UA, FA, TH, SN };
const LONG = { doom: -6.4, comet: -6.4, quake: -5.2, wheel: -10.7, blades: -7, harvest: -9.4, storm: -9.5, iai: -11.2 }; // the endings of the hammer: how much longer a dummy stays away
export class Targets {
  constructor(models, level) {
    this.g = new T.Group(); const N = this.N = Math.max(level.targets.length, 1); this.count = level.targets.length; this.mesh = {}; this.col = new T.Color();
    const geo = {}; for (const k of PARTS) { const n = GEO[k] || k; if (!geo[n]) geo[n] = [0, .02, .045].map(s => s ? Targets.coarse(models[n], s) : Targets.geometry(models[n])); const mat = k === 'DEyes' ? new T.MeshBasicMaterial({ color: new T.Color(5, .9, .5) }) : rim(new T.MeshStandardMaterial({ vertexColors: true, roughness: .42 })); this.mesh[k] = geo[n].map(g => { const m = new T.InstancedMesh(g, mat, N); m.frustumCulled = false; m.count = 0; for (let i = 0; i < N; i++) m.setColorAt(i, this.col.setRGB(1, 1, 1)); this.g.add(m); return m; }); } // three levels of detail
    this.sh = new T.InstancedMesh(new T.PlaneGeometry(1.15, 1.15).rotateX(-Math.PI / 2), new T.ShaderMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, vertexShader: 'varying vec2 u; void main(){u=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u; void main(){ gl_FragColor=vec4(0.,0.,.02,.66*pow(smoothstep(1.,.05,length(u)),1.3)); }' }), N); this.sh.frustumCulled = false; this.sh.count = this.count; this.g.add(this.sh);
    this.list = level.targets.map((t, i) => ({ i, slot: !!t.slot, path: t.path.map(p => V(...p)), speed: t.speed, m: Object.fromEntries(PARTS.map(k => [k, M()])) })); this.reset();
  }
  static cache = new Map();
  // the same part with far fewer triangles: vertices in the same small cell, facing the same way and of the same colour become one
  static coarse(obj, s) {
    const id = obj.uuid + s; if (Targets.cache.has(id)) return Targets.cache.get(id); const g = Targets.geometry(obj), P = g.attributes.position, N = g.attributes.normal, C = g.attributes.color, map = new Map(), at = [], p = [], n = [], c = [], w = [], ix = [];
    for (let i = 0; i < P.count; i++) { const a = [N.getX(i), N.getY(i), N.getZ(i)], b = a.map(Math.abs), x = b[0] > b[1] && b[0] > b[2] ? 0 : b[1] > b[2] ? 1 : 2, k = [P.getX(i), P.getY(i), P.getZ(i)].map(v => Math.round(v / s)).join() + '|' + x + (a[x] > 0) + '|' + Math.round(C.getX(i) * 40) + ',' + Math.round(C.getY(i) * 40) + ',' + Math.round(C.getZ(i) * 40); let j = map.get(k); if (j === undefined) { map.set(k, j = w.length); w.push(0); p.push(0, 0, 0); n.push(0, 0, 0); c.push(C.getX(i), C.getY(i), C.getZ(i)); } at.push(j); w[j]++; p[j * 3] += P.getX(i); p[j * 3 + 1] += P.getY(i); p[j * 3 + 2] += P.getZ(i); n[j * 3] += a[0]; n[j * 3 + 1] += a[1]; n[j * 3 + 2] += a[2]; }
    w.forEach((k, j) => { for (let q = 0; q < 3; q++) p[j * 3 + q] /= k; const L = Math.hypot(n[j * 3], n[j * 3 + 1], n[j * 3 + 2]) || 1; for (let q = 0; q < 3; q++) n[j * 3 + q] /= L; }); const I = g.index, cnt = I ? I.count : P.count, same = j => p.slice(j * 3, j * 3 + 3).map(v => Math.round(v / s * 2)).join(); const cell = w.map((_, j) => same(j));
    for (let i = 0; i < cnt; i += 3) { const [a, b, d] = [0, 1, 2].map(q => at[I ? I.getX(i + q) : i + q]); if (cell[a] !== cell[b] && cell[b] !== cell[d] && cell[a] !== cell[d]) ix.push(a, b, d); }
    const r = new T.BufferGeometry(); r.setAttribute('position', new T.Float32BufferAttribute(p, 3)); r.setAttribute('normal', new T.Float32BufferAttribute(n, 3)); r.setAttribute('color', new T.Float32BufferAttribute(c, 3)); r.setIndex(ix); r.userData.keep = true; Targets.cache.set(id, r); return r;
  }
  dispose() { for (const k in this.mesh) for (const m of this.mesh[k]) m.dispose(); }
  // hand only what the camera can see to the graphics card, the far ones in the simple version
  draw(cam, all) {
    cam.updateMatrixWorld(); fr.setFromProjectionMatrix(m1.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse)); const n = [0, 0, 0]; for (const t of this.list) {
      if (t.state === 'off' || t.state !== 'live' && (t.dead >= 2.8 || t.body)) continue; ball.center.copy(t.rag && t.state !== 'live' ? t.rag[0].p : t.pos); if (t.state === 'live') ball.center.y += .95; if (!all && !fr.intersectsSphere(ball)) continue; const d = ball.center.distanceTo(cam.position), l = d < 13 ? 0 : d < 38 || all ? 1 : 2, i = n[l]++; for (const k of PARTS) { const m = this.mesh[k][l]; m.setMatrixAt(i, t.m[k]); m.instanceColor.setXYZ(i, t.cr ?? 1, t.cg ?? 1, t.cb ?? 1); }
    } for (const k of PARTS) for (let l = 0; l < 3; l++) { const m = this.mesh[k][l]; m.count = n[l]; m.visible = n[l] > 0; if (n[l]) { m.instanceMatrix.needsUpdate = m.instanceColor.needsUpdate = true; } } this.seen = n;
  }
  static geometry(obj) { // bake material colours into vertex colours so a body part is a single draw
    if (Targets.cache.has(obj)) return Targets.cache.get(obj); obj.updateMatrixWorld(true); const gs = []; obj.traverse(o => { if (!o.isMesh) return; const g = o.geometry.clone(), n = g.attributes.position.count, c = new Float32Array(n * 3), k = o.material.color; for (let i = 0; i < n; i++) c.set([k.r, k.g, k.b], i * 3); for (const a of Object.keys(g.attributes)) if (a !== 'position' && a !== 'normal') g.deleteAttribute(a); g.setAttribute('color', new T.BufferAttribute(c, 3)); gs.push(g); }); const r = gs.length > 1 ? mergeGeometries(gs) : gs[0]; r.userData.keep = true; Targets.cache.set(obj, r); return r;
  }
  reset() { for (const t of this.list) this.spawn(t, true); }
  spawn(t, quiet) { Object.assign(t, { grabT: 0, gr: 0, hp: 100, state: t.slot && !t.kind ? 'off' : 'live', off: 0, jab: 9, leg: t.path.length > 1 ? 1 : 0, wait: quiet ? Math.random() : .4, ph: Math.random() * 6, run: 0, flash: 0, panic: 0, stag: 0, born: quiet ? 1 : 0, rag: null, body: null, dead: 0, headless: false, shrink: 1, kv: null, vel: null, lost: 0, frost: 0, ice: 0, ball: 0, dizzy: 0, dots: [], foe: false, aim: 0 }); t.pos = t.path[0].clone(); if (quiet && t.path[1]) t.pos.lerp(t.path[1], Math.random()); t.yaw = Math.random() * 6; }
  get alive() { return this.list.filter(t => t.state === 'live').length; }
  // nearest body part along a ray; zones: head / body / limb
  ray(o, d, max, pad = 0, only) {
    let best = null; for (const t of only || this.list) {
      if (t.state !== 'live' || t.born < .5) continue; v1.copy(t.pos).setY(t.pos.y + .9 * BIG).sub(o); const a = v1.dot(d); if (a < -1.2 * BIG || a > max + 1.2 * BIG || v1.lengthSq() - a * a > 1.5 * BIG * BIG) continue;
      const m = t.m, P = (k, x, y, z) => V(x, y, z).applyMatrix4(m[k]), test = (a, b, r, zone) => { const h = segRay(o, d, a, b, r * BIG + pad); if (h !== null && h < max && (!best || h < best.t)) best = { t: h, target: t, zone }; };
      test(P('DHead', 0, .10, 0), P('DHead', 0, .20, 0), .152, 'head'); test(P('DPelvis', 0, -.02, 0), P('DChest', 0, .27, 0), .185, 'body'); test(P('DChest', -.17, .3, 0), P('DChest', .17, .3, 0), .09, 'body');
      for (const s of 'LR') { test(P('U' + s, 0, 0, 0), P('U' + s, 0, -UA, 0), .075, 'limb'); test(P('F' + s, 0, 0, 0), P('F' + s, 0, -.3, 0), .07, 'limb'); test(P('T' + s, 0, 0, 0), P('T' + s, 0, -TH, 0), .10, 'limb'); test(P('S' + s, 0, 0, 0), P('S' + s, 0, -.43, .0), .085, 'limb'); }
    } return best;
  }
  damage(t, zone, p, d, n, how) { // returns true when it dies
    t.flash = 1; t.panic = 2.2; t.stag = 1; t.stagD = d.clone(); t.hp -= n ?? (zone === 'head' ? 1000 : zone === 'body' ? 34 : 22); if (t.hp > 0) return false; this.kill(t, zone, p, d, how); return true;
  }
  kill(t, zone, p, d, how) {
    if (Targets.gore) { const vel = t.vel ? t.vel.clone().multiplyScalar(.8) : V(0, 0, -t.run * t.speed).applyAxisAngle(UP, t.yaw); t.state = 'dead'; t.dead = how?.scene && how.kind in LONG ? LONG[how.kind] : how?.kind === 'slug' ? -5.4 : how?.scene ? -2.7 : 0; t.body = Targets.gore.kill({ m: t.m, geo: k => this.mesh[k][0].geometry, vel, size: BIG, zone, p, d, ...how }); for (const k of PARTS) t.m[k].makeScale(0, 0, 0); return; }
    t.state = 'dead'; t.dead = 0; const m = t.m, G = (k, x, y, z) => V(x, y, z).applyMatrix4(m[k]); const P = [G('TL', 0, 0, 0), G('TR', 0, 0, 0), G('UL', 0, 0, 0), G('UR', 0, 0, 0), G('DHead', 0, 0, 0), G('DHead', 0, .17, 0), G('FL', 0, 0, 0), G('FR', 0, 0, 0), G('FL', 0, -FA, 0), G('FR', 0, -FA, 0), G('SL', 0, 0, 0), G('SR', 0, 0, 0), G('SL', 0, -SN, 0), G('SR', 0, -SN, 0)];
    const vel = t.vel ? t.vel.clone().multiplyScalar(.8) : V(0, 0, -t.run * t.speed).applyAxisAngle(UP, t.yaw); t.headless = zone === 'head';
    t.rag = P.map((x, i) => { const k = Math.exp(-(x.distanceTo(p) ** 2) * 5), w = vel.clone().addScaledVector(d, 2.6 + k * (i === I.hd && t.headless ? 13 : 9)).add(V((Math.random() - .5) * 1.4, 1.4 + (i === I.hd && t.headless ? 4.5 : k * 1.5), (Math.random() - .5) * 1.4)); return { p: x, o: x.clone().addScaledVector(w, -1 / 60) }; }); t.len = STICK.map(([a, b]) => P[a].distanceTo(P[b])); t.acc = 0;
  }
  ragStep(t, world) {
    const R = t.rag, g = -19 / 3600; for (const r of R) { v1.copy(r.p).sub(r.o).multiplyScalar(.992); r.o.copy(r.p); r.p.add(v1); r.p.y += g; }
    for (let k = 0; k < 6; k++) { STICK.forEach(([a, b], i) => { if (t.headless && i >= 10 && i <= 12) return; const A = R[a].p, B = R[b].p; v1.copy(B).sub(A); const L = v1.length() || 1e-4, df = (L - t.len[i]) / L * .5; A.addScaledVector(v1, df); B.addScaledVector(v1, -df); }); for (const [a, b, mn] of [[I.kl, I.kr, .16], [I.fl, I.fr, .2], [I.wl, I.hl, .22], [I.wr, I.hr, .22], [I.sl, I.fl, .55], [I.sr, I.fr, .55]]) { v1.copy(R[b].p).sub(R[a].p); const L = v1.length() || 1e-4; if (L < mn) { v1.multiplyScalar((mn - L) / L * .5); R[a].p.sub(v1); R[b].p.add(v1); } }
      if (k % 2) for (let i = 0; i < R.length; i++) for (const b of t.near) { if (b.off) continue; const p = R[i].p, r = RAD[i]; if (p.x + r < b.min.x || p.x - r > b.max.x || p.z + r < b.min.z || p.z - r > b.max.z || p.y + r < b.min.y || p.y - r > b.max.y) continue; const c = world.capsuleBox(p, p.y, p.y, r, b); if (!c) continue; p.addScaledVector(c.n, c.depth); v1.copy(p).sub(R[i].o); const n = v1.dot(c.n); v1.addScaledVector(c.n, -n).multiplyScalar(.75); if (n < 0) v1.addScaledVector(c.n, -n * .25); R[i].o.copy(p).sub(v1); } }
  }
  pose(t, dt, look) { // walk cycle into t.m
    const s = Math.sin(t.ph), c = Math.cos(t.ph), r = t.run, k = cl(this.pace(t) / 4.2, .45, 1), m = t.m, A = (out, par, x, y, z, rx, ry = 0, rz = 0) => out.multiplyMatrices(par, m1.compose(v1.set(x, y, z), q1.setFromEuler(e1.set(rx, ry, rz)), one)), st = t.stag * t.stag * (1 - (t.gr || 0)), idle = Math.sin(t.age * 1.7 + t.i) * (1 - r);
    m2.compose(v2.copy(t.pos).add(v3.set(0, Math.abs(c) * .05 * r * k - .02 * r, 0)), q1.setFromEuler(e1.set((t.gr || 0) * (.55 + .2 * Math.sin(t.age * 9)), t.yaw, (t.gr || 0) * .35 * Math.sin(t.age * 7 + t.i), 'YXZ')), v4.setScalar(BIG * easeOut(cl(t.born, 0, 1)))); e1.order = 'XYZ'; t.gr = (t.gr || 0) + ((t.grabT > 0 ? 1 : 0) - (t.gr || 0)) * (1 - Math.exp(-14 * (dt || 0))); const gr = t.gr, bk = t.stagD ? st * .35 : 0;
    A(m.DPelvis, m2, 0, HIP + idle * .004, 0, -.10 * r * k, s * .16 * r, 0); A(m.DChest, m.DPelvis, 0, .10, 0, -.10 * r * k + bk + idle * .015, -s * .34 * r * k, 0); A(m.DHead, m.DChest, 0, .375, 0, .16 * r * k - bk * 1.6 + look.p * (1 - r * .5), look.y + s * .16 * r * k, 0); m.DEyes.copy(m.DHead);
    for (const [L, g] of [['L', -1], ['R', 1]]) { const w = g * s, sw = w * .85 * k * r; // left/right half a cycle apart
      A(m['T' + L], m.DPelvis, g * HJ.x, HJ.y, 0, sw + .1 * r + gr * (.55 + .5 * Math.sin(t.age * 15 + g * 1.4)), 0, g * (.03 * (1 - r) + .22 * gr)); const lift = Math.max(0, g * c); A(m['S' + L], m['T' + L], 0, -TH, 0, -(.12 + lift * 1.25 * k) * r - .03 - gr * (.8 + .5 * Math.sin(t.age * 17 + g)), 0, 0);
      A(m['U' + L], m.DChest, g * SH.x, SH.y, 0, -sw * .95 + idle * .04 - st * .7 + gr * (1.5 + .6 * Math.sin(t.age * 19 + g * 2)), 0, g * (.10 + .08 * r + st * .5 + .75 * gr)); A(m['F' + L], m['U' + L], 0, -UA, 0, .18 + (.55 + .5 * k) * r + Math.max(0, -w) * .35 * r, 0, 0);
      if (t.aim > .01) { const a = t.aim, R = g > 0, H = HOLD[t.hold] || HOLD.gun; A(m['U' + L], m.DChest, g * SH.x, SH.y, 0, a * (H[R ? 0 : 3] + look.p + t.kick * .25), a * H[R ? 1 : 4], g * .10 * (1 - a)); A(m['F' + L], m['U' + L], 0, -UA, 0, .18 + a * H[R ? 2 : 5] + t.kick * .3, 0, 0); if (R && t.swing) { A(m.UR, m.DChest, SH.x, SH.y, 0, 1.25 + t.swing[1] * .75, -t.swing[0] * .85, 0); A(m.FR, m.UR, 0, -UA, 0, .25 + .5 * t.swing[2], 0, 0); } }
      if (t.jab < .6) { const j = t.jab, w = cl(Math.min(j / .06, (.6 - j) / .2), 0, 1), e = j < .15 ? 0 : cl((j - .15) / .07, 0, 1); if (g < 0) { A(m.UL, m.DChest, -SH.x, SH.y, 0, w * (-.75 + 2.3 * e), w * .1, 0); A(m.FL, m.UL, 0, -UA, 0, w * (1.9 - 1.85 * e) + .2, 0, 0); } } }
  }
  ragPose(t) {
    const R = t.rag, p = k => R[I[k]].p, m = t.m, S = t.shrink, basis = (out, o, right, up) => { const y = v3.copy(up).normalize(), x = v4.copy(right).addScaledVector(y, -right.dot(y)).normalize(); out.makeBasis(x, y, v1.crossVectors(x, y)); out.scale(v2.setScalar(S)); out.setPosition(o); };
    const hr = p('hr').clone().sub(p('hl')), sr = p('sr').clone().sub(p('sl')), hm = p('hl').clone().add(p('hr')).multiplyScalar(.5), up = p('nk').clone().sub(hm); basis(m.DPelvis, hm.clone().addScaledVector(up, .06), hr, up); basis(m.DChest, hm.clone().addScaledVector(up, .27), sr, up);
    const hu = p('hd').clone().sub(p('nk')); if (t.headless) { const a = t.dead * 9; basis(m.DHead, p('hd').clone().add(V(0, -.16, 0).applyAxisAngle(V(.6, .2, .77).normalize(), a * Math.exp(-t.dead * .8))), V(1, 0, 0).applyAxisAngle(V(.6, .2, .77).normalize(), a * Math.exp(-t.dead * .8)), V(0, 1, 0).applyAxisAngle(V(.6, .2, .77).normalize(), a * Math.exp(-t.dead * .8))); } else basis(m.DHead, p('nk'), sr, hu); m.DEyes.makeScale(0, 0, 0);
    for (const [k, a, b, r] of [['UL', 'sl', 'el', sr], ['UR', 'sr', 'er', sr], ['FL', 'el', 'wl', sr], ['FR', 'er', 'wr', sr], ['TL', 'hl', 'kl', hr], ['TR', 'hr', 'kr', hr], ['SL', 'kl', 'fl', hr], ['SR', 'kr', 'fr', hr]]) basis(m[k], p(a), r, p(a).clone().sub(p(b)));
  }
  pace(t) { return t.speed * (t.panic > 0 ? 1.5 : 1) * (t.frost > 0 ? .4 : 1); }
  knock(t, v) { (t.kv = t.kv || V()).add(v); t.kv.clampLength(0, 60); t.stag = 1; }
  fly(t, dt, world, emit) { // shoved off its path: fall, slide, then walk home or start over
    const k = t.kv; k.y -= 24 * dt; const s = v1.copy(k).setY(0).multiplyScalar(dt), L = s.length(); if (L > 1e-5) { const w = world.ray(v2.copy(t.pos).setY(t.pos.y + .8), v3.copy(s).divideScalar(L), L + .35); if (w && Math.abs(w.n.y) < .5) { const n = k.x * w.n.x + k.z * w.n.z; if (n < 0) { k.x -= 1.3 * n * w.n.x; k.z -= 1.3 * n * w.n.z; } } else { t.pos.x += s.x; t.pos.z += s.z; } }
    const dy = k.y * dt, up = k.y > 0 && world.ray(v2.copy(t.pos).setY(t.pos.y + 1), v3.set(0, 1, 0), .9 + dy); if (up) k.y = 0; else { const f = k.y <= 0 && world.ray(v2.copy(t.pos).setY(t.pos.y + .6), v3.set(0, -1, 0), .62 - dy); if (f) { t.pos.y = f.p.y; k.y = 0; const e = Math.exp(-6 * dt); k.x *= e; k.z *= e; if (Math.hypot(k.x, k.z) < .8) { t.kv = null; if (t.brain) return; let far = 99; t.path.forEach((a, i) => { const b = t.path[(i + 1) % t.path.length]; v1.copy(b).sub(a); const q = cl(v2.copy(t.pos).sub(a).dot(v1) / (v1.lengthSq() || 1), 0, 1); far = Math.min(far, v2.copy(a).addScaledVector(v1, q).distanceTo(t.pos)); }); if (far > 2.5 || t.path.length < 2 && far > .1 || Math.abs(t.pos.y - t.path[0].y) > .5 && Math.abs(t.pos.y - t.path.at(-1).y) > .5) t.lost = 1.6; } } else t.pos.y += dy; }
    if (t.pos.y < -20) { emit('gone', t.pos); this.spawn(t); emit('spawn', t.pos); }
  }
  update(dt, world, cam, emit) {
    for (const t of this.list) {
      if (t.state === 'off') { if (!t.off) { t.off = 1; for (const k of PARTS) t.m[k].makeScale(0, 0, 0); this.sh.setMatrixAt(t.i, m1.makeScale(0, 0, 0)); } continue; }
      t.age = (t.age || t.i) + dt; t.flash *= Math.exp(-11 * dt); t.stag = Math.max(0, t.stag - dt * 4);
      if (t.state === 'live') {
        t.born = Math.min(1, t.born + dt * 2.6); t.panic -= dt; t.frost -= dt; if (t.ball > 0) t.ball -= dt; if (t.dizzy > 0) { t.dizzy -= dt; t.yaw += Math.sin(t.dizzy * 9) * dt * 9; } t.kick = (t.kick || 0) * Math.exp(-13 * dt); t.aim += ((t.foe && !t.kv ? 1 : 0) - t.aim) * (1 - Math.exp(-9 * dt)); let mv = 0; const goal = t.path[t.leg]; if (t.grabT > 0) { t.grabT -= dt; t.stag = 1; t.panic = 2; } else if (t.ice > 0) { t.ice -= dt; t.frost = Math.max(t.frost, .05); } else if (t.kv) this.fly(t, dt, world, emit); else if (t.lost > 0) { if ((t.lost -= dt) <= 0) { emit('gone', v1.copy(t.pos).setY(t.pos.y + 1).clone()); this.spawn(t); emit('spawn', t.pos); } } else if (t.brain) mv = t.brain(t, dt); else if (t.foe) t.wait = Math.max(t.wait, .3); else if (t.wait > 0) t.wait -= dt; else if (t.speed > 0 && t.path.length > 1) { v1.copy(goal).sub(t.pos); const L = v1.length(), sp = this.pace(t) * (1 - t.stag * .8), st = sp * dt; if (L <= st) { t.pos.copy(goal); t.leg = (t.leg + 1) % t.path.length; t.wait = .25 + Math.random() * .7; } else { t.pos.addScaledVector(v1, st / L); mv = 1; const y = Math.atan2(-v1.x, -v1.z); t.yaw += Math.atan2(Math.sin(y - t.yaw), Math.cos(y - t.yaw)) * (1 - Math.exp(-10 * dt)); } }
        t.run += (mv - t.run) * (1 - Math.exp(-9 * dt)); t.ph += dt * t.run * (3.2 + this.pace(t) * 1.75); const d = t.pos.distanceTo(cam), far = d > 170; if (far && (t.i + (this.fr = (this.fr || 0) + 1)) % 4) { t.skip = true; }
        let ly = 0, lp = 0; if (d < 30 || t.foe || t.brain) { const w = Math.atan2(cam.x - t.pos.x, cam.z - t.pos.z) + Math.PI; let dy = Math.atan2(Math.sin(w - t.yaw), Math.cos(w - t.yaw)); if ((!mv || t.brain) && (t.speed === 0 || t.foe || t.brain)) { const e = 1 - Math.exp(-(t.foe ? 9 : 3) * dt); t.yaw += dy * e; dy *= 1 - e; } ly = cl(dy, -1.1, 1.1); lp = cl(Math.atan2(cam.y - t.pos.y - 1.6 * BIG, d), -.5, .5); } t.ly = (t.ly || 0) + (ly - (t.ly || 0)) * (1 - Math.exp(-6 * dt)); this.pose(t, dt, { y: t.ly, p: lp });
      } else {
        t.dead += dt; if (t.body) { if (t.dead > 4.2) { t.body = null; this.spawn(t); emit('spawn', t.pos); this.pose(t, dt, { y: 0, p: 0 }); } } else if (t.dead < 2.8) { if (!t.near || t.dead <= dt * 1.5) t.near = world.solids.filter(b => b.max.x > t.pos.x - 9 && b.min.x < t.pos.x + 9 && b.max.z > t.pos.z - 9 && b.min.z < t.pos.z + 9 && b.max.y > t.pos.y - 14 && b.min.y < t.pos.y + 5); t.acc = Math.min(t.acc + dt, .05); while (t.acc >= 1 / 60) { t.acc -= 1 / 60; this.ragStep(t, world); } if (t.dead > 2.3 && t.shrink === 1) emit('gone', t.rag[I.hl].p); t.shrink = cl(1 - (t.dead - 2.3) / .4, 0, 1) || 1e-4; if (t.dead <= 2.3) t.shrink = 1; this.ragPose(t); }
        else if (t.dead > 4.2) { this.spawn(t); emit('spawn', t.pos); this.pose(t, dt, { y: 0, p: 0 }); } else for (const k of PARTS) t.m[k].makeScale(0, 0, 0);
      }
      const f = 1 + t.flash * 5, tn = t.state !== 'live' ? null : t.frost > 0 ? ICE : t.dots.length ? t.dots.every(d => d.fire) ? FIRE : VENOM : null; if (tn && t.flash < .2) [t.cr, t.cg, t.cb] = tn; else { t.cr = f; t.cg = t.cb = f + t.flash * 3; }
      if (t.state === 'live') this.sh.setMatrixAt(t.i, m1.makeScale(t.born * BIG, t.born * BIG, t.born * BIG).setPosition(t.pos.x, t.pos.y + .02, t.pos.z)); else { const h = t.dead < 2.8 && t.rag?.[I.hl].p, S = h ? 1.5 * t.shrink : 0; if (h && (t.gy === undefined || t.dead < .1 || Math.random() < .2)) { const w = world.ray(h, v1.set(0, -1, 0), 3); t.gy = w ? w.p.y : -99; } this.sh.setMatrixAt(t.i, h ? m1.makeScale(S, S, S).setPosition(h.x, t.gy + .02, h.z) : m1.makeScale(0, 0, 0)); }
    }
    this.sh.instanceMatrix.needsUpdate = true;
  }
}
const easeOut = t => 1 - (1 - t) ** 3;
export function segRay(o, d, a, b, r) { // ray against a capsule: closest approach of two lines, good enough at these sizes
  const ab = v2.copy(b).sub(a), ao = v3.copy(o).sub(a), A = ab.dot(ab), B = ab.dot(d), C = ab.dot(ao), D = d.dot(ao), den = A - B * B; let s = den > 1e-8 ? cl((C - B * D) / den, 0, 1) : 0; const p = v4.copy(a).addScaledVector(ab, s).sub(o), t = p.dot(d), q = p.lengthSq() - t * t; return q > r * r ? null : Math.max(0, t - Math.sqrt(r * r - q));
}
