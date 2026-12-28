// Collision world made of (optionally rotated) boxes. No rendering code: the headless bot uses this too.
import { Vector3, Quaternion, Euler } from 'three';
import { zone, funnel } from './portals.js'; import { capsuleTri } from './build.js';

const _a = new Vector3(), _b = new Vector3(), _c = new Vector3(), _q = new Vector3();

const CELL = 12;
export class World {
  constructor(level) {
    this.level = level; this.portals = [];
    this.solids = level.boxes.filter(b => !b.ghost).map(b => this.prep(b));
    this.anchors = level.anchors.map(a => new Vector3(...a));
  }
  prep(b) {
    b.c = new Vector3(...b.pos); b.h = new Vector3(...b.size).multiplyScalar(.5);
    b.q = b.rot ? new Quaternion().setFromEuler(new Euler(...b.rot)) : null;
    b.qi = b.q ? b.q.clone().invert() : null;
    b.off = false;
    const e = b.h.clone();
    if (b.q) { // world-space extents of the rotated box
      const x = _a.set(b.h.x, 0, 0).applyQuaternion(b.q), y = _b.set(0, b.h.y, 0).applyQuaternion(b.q), z = _c.set(0, 0, b.h.z).applyQuaternion(b.q);
      e.set(Math.abs(x.x) + Math.abs(y.x) + Math.abs(z.x), Math.abs(x.y) + Math.abs(y.y) + Math.abs(z.y), Math.abs(x.z) + Math.abs(y.z) + Math.abs(z.z));
    }
    b.min = b.c.clone().sub(e); b.max = b.c.clone().add(e);
    return b;
  }
  reset() { for (const b of this.solids) b.off = false; }

  // Deepest contact between a vertical capsule and the world, or every contact through cb.
  // feet = bottom of the capsule, r = radius, h = full height
  contacts(feet, r, h, cb, L = this.solids.length > 2500 ? this.near(feet.x - r, feet.x + r, feet.z - r, feet.z + r).slice() : this.solids) {
    const y0 = feet.y + r, y1 = feet.y + h - r; let P = null; for (const p of this.portals) if (zone(p, feet, r, h)) { P = p; break; }
    if (P) funnel(P, feet, r, h, cb);
    for (const b of L) {
      if (this.halt) return; // free() has seen enough
      if (b.off || b.soft || b.own && b.own === this.me || b.within && b.within.has(this.me) || feet.x + r < b.min.x || feet.x - r > b.max.x || feet.z + r < b.min.z || feet.z - r > b.max.z || feet.y + h < b.min.y || feet.y > b.max.y) continue;
      if (b.field) { b.touch(feet, y0, y1, r, c => { if (!(P && (c.n.dot(P.n) > .5 || P.dist(_a.set(feet.x, c.y, feet.z).addScaledVector(c.n, c.depth - r)) < .006))) cb(c, b); }); continue; } // dunes and statues (fields.js)
      const c = b.tri ? capsuleTri(feet, y0, y1, r, b) : this.capsuleBox(feet, y0, y1, r, b);
      if (!c) continue;
      if (P && (c.n.dot(P.n) > .5 || P.dist(_a.set(feet.x, c.y, feet.z).addScaledVector(c.n, c.depth - r)) < .006)) continue; // that part of the world is a hole now
      cb(c, b);
    }
  }
  capsuleBox(feet, y0, y1, r, b) {
    let sy;
    if (!b.q) sy = Math.min(Math.max(Math.min(Math.max(b.c.y, y0), y1), b.min.y), b.max.y), sy = Math.min(Math.max(sy, y0), y1);
    else { // distance along the segment is convex: ternary search
      let lo = y0, hi = y1;
      for (let i = 0; i < 14; i++) {
        const m1 = lo + (hi - lo) / 3, m2 = hi - (hi - lo) / 3;
        if (this.d2(feet.x, m1, feet.z, b) < this.d2(feet.x, m2, feet.z, b)) hi = m2; else lo = m1;
      }
      sy = (lo + hi) / 2;
    }
    const p = _q.set(feet.x, sy, feet.z).sub(b.c); if (b.qi) p.applyQuaternion(b.qi);
    const cx = Math.min(Math.max(p.x, -b.h.x), b.h.x), cy = Math.min(Math.max(p.y, -b.h.y), b.h.y), cz = Math.min(Math.max(p.z, -b.h.z), b.h.z);
    let nx = p.x - cx, ny = p.y - cy, nz = p.z - cz, d = Math.hypot(nx, ny, nz), depth;
    if (d > r) return null;
    if (d > 1e-6) { nx /= d; ny /= d; nz /= d; depth = r - d; }
    else { // the segment itself is inside: leave through the nearest face
      const half = (y1 - y0) / 2, px = b.h.x - Math.abs(p.x), pz = b.h.z - Math.abs(p.z);
      const up = b.h.y - p.y, dn = b.h.y + p.y; nx = ny = nz = 0;
      const m = Math.min(px, pz, up, dn);
      if (m === px) nx = Math.sign(p.x) || 1; else if (m === pz) nz = Math.sign(p.z) || 1; else if (m === up) ny = 1; else ny = -1;
      depth = m + r; if (ny && !b.q) depth = Math.min(ny > 0 ? b.max.y - (y0 - r) : y1 + r - b.min.y, 2);
    }
    const n = new Vector3(nx, ny, nz); if (b.q) n.applyQuaternion(b.q);
    return { n, depth, y: sy };
  }
  d2(x, y, z, b) {
    const p = _q.set(x, y, z).sub(b.c); if (b.qi) p.applyQuaternion(b.qi);
    const dx = Math.max(Math.abs(p.x) - b.h.x, 0), dy = Math.max(Math.abs(p.y) - b.h.y, 0), dz = Math.max(Math.abs(p.z) - b.h.z, 0);
    return dx * dx + dy * dy + dz * dz;
  }
  touches(b, feet, r, h, least = .02) { if (b.field) { let d = 0; b.touch(feet, feet.y + r, feet.y + h - r, r, c => { if (c.n.y < .6 || c.depth > 1.2) d = Math.max(d, c.depth); }); return d > least; } const c = this.capsuleBox(feet, feet.y + r, feet.y + h - r, r, b); return !!c && c.depth > least; } // only this one box
  free(feet, r, h) { let ok = true; this.halt = false; this.contacts(feet, r, h, c => { if (c.depth > .02) { ok = false; this.halt = true; } }); this.halt = false; return ok; }

  // Which solids stand near a place: a grid seen from above, made again whenever something was built or taken away. What moves is not in it but looked at every time.
  near(X0, X1, Z0, Z1) {
    const S = this.solids; if (S.length < 150) return S; let g = this.grid; if (!g || g.S !== S || g.n !== S.length || g.last !== S[S.length - 1] || ++g.use > 256 && !this.same(g)) g = this.chart(g);
    const a = Math.floor(X0 / CELL), b = Math.floor(X1 / CELL), c = Math.floor(Z0 / CELL), e = Math.floor(Z1 / CELL); if ((b - a + 1) * (e - c + 1) > 9) return S; const L = g.out; L.length = 0; const k = ++g.k;
    for (const q of g.loose) L.push(q); for (let x = a; x <= b; x++) for (let z = c; z <= e; z++) { const C = g.cells.get(x * 65536 + z); if (C) for (const q of C) if (g.seen.get(q) !== k) { g.seen.set(q, k); L.push(q); } } return L;
  }
  same(g) { g.use = 0; const S = this.solids, B = g.at; for (let i = 0; i < S.length; i++) { const b = S[i], j = i * 4; if (g.L[i] !== b) return false; if (!g.movers.has(b) && (b.min.x !== B[j] || b.max.x !== B[j + 1] || b.min.z !== B[j + 2] || b.max.z !== B[j + 3])) { g.movers.add(b); return false; } } return true; }
  chart(old) {
    const S = this.solids, g = this.grid = { S, n: S.length, last: S[S.length - 1], L: S.slice(), use: 0, k: 0, out: [], loose: [], cells: new Map(), seen: new Map(), movers: old?.movers || new WeakSet(), at: new Float64Array(S.length * 4) };
    S.forEach((b, i) => { b.no = i; g.at.set([b.min.x, b.max.x, b.min.z, b.max.z], i * 4); const x0 = Math.floor(b.min.x / CELL), x1 = Math.floor(b.max.x / CELL), z0 = Math.floor(b.min.z / CELL), z1 = Math.floor(b.max.z / CELL); if (g.movers.has(b) || b.mv || !((x1 - x0 + 1) * (z1 - z0 + 1) < 400)) { g.loose.push(b); return; } for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) { const k = x * 65536 + z, C = g.cells.get(k); C ? C.push(b) : g.cells.set(k, [b]); } }); return g;
  }
  ray(o, d, max, { glass = true, skip = null, props = true, airy = true } = {}) {
    let best = null, t = max, no = -1; const ix = 1 / (d.x || 1e-12), iy = 1 / (d.y || 1e-12), iz = 1 / (d.z || 1e-12), ex = o.x + d.x * max, ey = o.y + d.y * max, ez = o.z + d.z * max, X0 = Math.min(o.x, ex) - .002, X1 = Math.max(o.x, ex) + .002, Y0 = Math.min(o.y, ey) - .002, Y1 = Math.max(o.y, ey) + .002, Z0 = Math.min(o.z, ez) - .002, Z1 = Math.max(o.z, ez) + .002, S = this.near(X0, X1, Z0, Z1), part = S !== this.solids;
    for (const b of S) {
      const lo = b.min, hi = b.max; if (hi.x < X0 || lo.x > X1 || hi.z < Z0 || lo.z > Z1 || hi.y < Y0 || lo.y > Y1) continue; // most rays are short: nearly everything is out of reach
      if (b.off || b === skip || (!glass && b.glass) || (!props && b.prop) || (!airy && b.airy)) continue;
      const x1 = (b.min.x - o.x) * ix, x2 = (b.max.x - o.x) * ix, y1 = (b.min.y - o.y) * iy, y2 = (b.max.y - o.y) * iy, z1 = (b.min.z - o.z) * iz, z2 = (b.max.z - o.z) * iz; // cheap reject first
      const far = Math.min(Math.max(x1, x2), Math.max(y1, y2), Math.max(z1, z2)); if (far < -1e-3 || Math.max(Math.min(x1, x2), Math.min(y1, y2), Math.min(z1, z2)) > Math.min(far, t) + 1e-3) continue;
      if (b.field) { const h = b.hit(o, d, t); if (h && h.t < t) { t = h.t; no = b.no; best = { b, n: h.n }; } continue; }
      let ox = o.x - b.c.x, oy = o.y - b.c.y, oz = o.z - b.c.z, dx = d.x, dy = d.y, dz = d.z;
      if (b.qi) { _a.set(ox, oy, oz).applyQuaternion(b.qi); ox = _a.x; oy = _a.y; oz = _a.z; _a.set(dx, dy, dz).applyQuaternion(b.qi); dx = _a.x; dy = _a.y; dz = _a.z; }
      let tn = -Infinity, tf = Infinity, ax = 0, s = 0;
      let miss = false;
      for (let i = 0; i < 3; i++) {
        const O = i === 0 ? ox : i === 1 ? oy : oz, D = i === 0 ? dx : i === 1 ? dy : dz, H = i === 0 ? b.h.x : i === 1 ? b.h.y : b.h.z; if (Math.abs(D) < 1e-9) { if (Math.abs(O) > H) { miss = true; break; } continue; }
        let t1 = (-H - O) / D, t2 = (H - O) / D, sg = -1; if (t1 > t2) { const q = t1; t1 = t2; t2 = q; sg = 1; }
        if (t1 > tn) { tn = t1; ax = i; s = sg; } if (t2 < tf) tf = t2;
        if (tn > tf) { miss = true; break; }
      }
      if (miss || tn < 0 || tn > t || tn === t && !(part && best && b.no < no)) continue; /* two at the same place: the one that was there first, whatever order they are looked at in */
      if (b.hit) { const h = b.hit(o, d, t); if (h && h.t < t) { t = h.t; no = b.no; best = { b, n: h.n }; } continue; } // props are tested to the triangle
      t = tn; no = b.no; best = { b, ax, s };
    }
    if (!best) return null;
    if (best.n) return { t, box: best.b, n: best.n, p: new Vector3().copy(d).multiplyScalar(t).add(o) };
    const n = new Vector3(best.ax === 0 ? best.s : 0, best.ax === 1 ? best.s : 0, best.ax === 2 ? best.s : 0); if (best.b.q) n.applyQuaternion(best.b.q);
    return { t, box: best.b, n, p: new Vector3().copy(d).multiplyScalar(t).add(o) };
  }
}
