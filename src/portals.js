// Portal rules, no rendering: where one fits, what goes through it, and where it comes out.
import { Vector3, Matrix4, Quaternion, Euler } from 'three';
export const HW = 1.32, HH = 1.98; // half width / half height of the opening
const FLIP = new Matrix4().makeRotationY(Math.PI), UP = new Vector3(0, 1, 0), a = new Vector3(), b = new Vector3(), c = new Vector3(), q = new Quaternion(), e = new Euler(0, 0, 0, 'YXZ');
export class Portal {
  constructor(p, n, u, kind = 0, owner = null) {
    this.p = p.clone(); this.n = n.clone().normalize(); this.u = u.clone().addScaledVector(this.n, -u.dot(this.n)).normalize(); this.r = new Vector3().crossVectors(this.u, this.n); this.kind = kind; this.owner = owner;
    this.m = new Matrix4().makeBasis(this.r, this.u, this.n).setPosition(this.p); this.mi = this.m.clone().invert(); this.flat = Math.abs(this.n.y) > .7; this.link = null; this.M = new Matrix4(); this.Q = new Quaternion(); this.age = 0;
  }
  local(p, out = new Vector3()) { return out.copy(p).applyMatrix4(this.mi); }
  inside(x, y, k = 1) { return (x / HW) ** 2 + (y / HH) ** 2 <= k * k; }
  dist(p) { return a.copy(p).sub(this.p).dot(this.n); }
}
export function link(A, B) { for (const [s, t] of [[A, B], [B, A]]) { s.link = t; s.M.copy(t.m).multiply(FLIP).multiply(s.mi); s.Q.setFromRotationMatrix(s.M); } }
export function unlink(A) { if (A.link) { A.link.link = null; A.link = null; } }

// Is this capsule using the hole? Then the surface behind it does not count.
export function zone(P, feet, r, h) {
  if (!P.link) return false; const l = P.local(feet, b);
  if (P.flat) { const s = P.n.y > 0 ? l.z : l.z - h * Math.abs(P.n.y); return s < .14 && s > -(h + .9) && Math.abs(l.x) < HW - .1 && Math.abs(l.y) < HH - .1; }
  return l.z < r + .08 && l.z > -.8 && Math.abs(l.x) < HW && l.y > -HH - .6 && l.y + h < HH + .7;
}
// Gentle pushes that keep a body clear of the rim while it is in the opening
export function funnel(P, feet, r, h, cb) {
  const l = P.local(feet, b), lim = .014, push = (dir, s, ex) => { if (ex > .002) cb({ n: dir.clone().multiplyScalar(s), depth: Math.min(ex, lim), y: feet.y + r }, RIM); }, rr = Math.min(r, HW - .1);
  if (P.flat) { const s = P.n.y > 0 ? l.z : l.z - h * Math.abs(P.n.y); if (s > -.02) return; push(P.r, -Math.sign(l.x), Math.abs(l.x) - (HW - rr)); push(P.u, -Math.sign(l.y), Math.abs(l.y) - (HH - rr)); return; }
  if (l.z > r) return; push(P.r, -Math.sign(l.x), Math.abs(l.x) - (HW - rr)); if (l.y < -HH) push(P.u, 1, -HH - l.y); else push(P.u, -1, l.y + h - HH);
}
// put a body that just came out inside the opening
export function fit(P, feet, r, h) { const l = P.local(feet, b), rr = Math.min(r, HW - .1) + .01, lim = (x, m) => Math.min(Math.max(x, -m), m); feet.addScaledVector(P.r, lim(l.x, HW - rr) - l.x); feet.addScaledVector(P.u, (P.flat ? lim(l.y, HH - rr) : Math.max(Math.min(l.y, HH - h), -HH)) - l.y); }
export const RIM = { noWall: true, noClimb: true, noHook: true, rim: true };

// First portal a ray enters from the front
export function portalRay(list, o, d, max) {
  let best = null; for (const P of list) { if (!P.link) continue; const dn = d.dot(P.n); if (dn > -1e-6) continue; const t = -P.dist(o) / dn; if (t < 0 || t > max || best && t > best.t) continue; const l = P.local(c.copy(o).addScaledVector(d, t), b); if (P.inside(l.x, l.y)) best = { t, P }; } return best;
}
// An eye moving e0 -> e1: which portal did it cross?
export function crossing(list, e0, e1) {
  for (const P of list) { if (!P.link) continue; const z0 = P.dist(e0), z1 = P.dist(e1); if (z1 >= 0 || z0 < 0 && z1 < -.35) continue; const l = P.local(c.copy(e0).lerp(e1, z0 < 0 ? 1 : z0 / (z0 - z1)), b); /* also catches an eye that was nudged past the surface */ if (Math.abs(l.x) < HW + .1 && Math.abs(l.y) < HH + .45) return P; } return null;
}
export function turn(P, yaw, pitch, roll = 0) { q.setFromEuler(e.set(pitch, yaw, roll, 'YXZ')).premultiply(P.Q); e.setFromQuaternion(q, 'YXZ'); return { yaw: e.y, pitch: Math.min(Math.max(e.x, -1.55), 1.55), roll: e.z }; }

// Nearest spot to the aim point where a whole portal fits on the surface
const GRID = []; for (let x = -17; x <= 17; x++) for (let y = -19; y <= 19; y++) GRID.push([x * .1, y * .1]); GRID.sort((p, q) => p[0] ** 2 + p[1] ** 2 - q[0] ** 2 - q[1] ** 2);
const RIMS = [[0, 0]]; for (let i = 0; i < 12; i++) RIMS.push([Math.cos(i * Math.PI / 6) * HW * 1.02, Math.sin(i * Math.PI / 6) * HH * 1.02]);
export function place(world, o, d, replace) {
  const hit = world.ray(o, d, 300, { glass: false }), through = portalRay(world.portals.filter(p => p !== replace), o, d, hit ? hit.t + .05 : 300); if (through) return { p: c.copy(o).addScaledVector(d, through.t).clone(), n: through.P.n.clone(), ok: false }; if (!hit) return { p: o.clone().addScaledVector(d, 60), n: d.clone().negate(), ok: false };
  const n = hit.n.clone().normalize(), out = { p: hit.p.clone(), n, ok: false }; if (hit.box.noHook || hit.box.noPortal) return out;
  const u = (Math.abs(n.y) > .7 ? d : UP).clone(); u.addScaledVector(n, -u.dot(n)); if (u.lengthSq() < 1e-4) u.set(0, 0, -1).addScaledVector(n, n.z); u.normalize(); const r = new Vector3().crossVectors(u, n);
  const near = world.solids.filter(s => !s.off && !s.glass && s.min.x < hit.p.x + 4 && s.max.x > hit.p.x - 4 && s.min.y < hit.p.y + 4 && s.max.y > hit.p.y - 4 && s.min.z < hit.p.z + 4 && s.max.z > hit.p.z - 4), t = new Vector3();
  const solid = x => { for (const s of near) { t.copy(x).sub(s.c); if (s.qi) t.applyQuaternion(s.qi); if (Math.abs(t.x) < s.h.x && Math.abs(t.y) < s.h.y && Math.abs(t.z) < s.h.z) return !s.noHook || 2; } return false; };
  const others = world.portals.filter(p => p !== replace && p.n.dot(n) > .9 && Math.abs(p.dist(hit.p)) < .3), s = new Vector3(), cc = new Vector3();
  const fits = p => { for (const o of others) { const l = o.local(p, b); if (Math.abs(l.x) < HW * 2.02 && Math.abs(l.y) < HH * 2.02 && (l.x / HW) ** 2 + (l.y / HH) ** 2 < 4.1) return false; } for (const [x, y] of RIMS) { s.copy(p).addScaledVector(r, x).addScaledVector(u, y); if (solid(cc.copy(s).addScaledVector(n, -.05)) !== true || solid(cc.copy(s).addScaledVector(n, .05))) return false; } return true; };
  const p = new Vector3(); for (const [x, y] of GRID) { p.copy(hit.p).addScaledVector(r, x).addScaledVector(u, y); if (!fits(p)) continue;
    if (Math.abs(n.y) < .3) { const f = world.ray(cc.copy(p).addScaledVector(n, .25), s.copy(u).negate().clone(), HH + .7); if (f && f.t > HH) { const g = p.clone().addScaledVector(u, -(f.t - HH) + .045); if (fits(g)) p.copy(g); } } // sit on the floor when it is close, so there is no lip to trip on
    return { p, n, u, ok: true }; }
  return out;
}
