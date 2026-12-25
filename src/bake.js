// Bakes a lightmap for a level: soft shadows from the ceiling panels + one coloured bounce. Plain JS, runs in slices so the page stays alive.
import { Quaternion, Vector3, Euler } from 'three';

const srgb = h => [h >> 16 & 255, h >> 8 & 255, h & 255].map(v => (v /= 255) <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4);
// kind: 0 tiles, 1 checker, 2 wall-run panel, 3 plating (hook-proof), 4 void, 5 glowing trim, 6 small cube
export const STYLES = {
  wall: [0xa3b6c6, 0, .1], floor: [0xdfe6ec, 0, .5], dark: [0x4c5665, 0, .1], white: [0xe8edf2, 0, .25], blue: [0x1478e6, 6, .25], red: [0xe8301c, 6, .25],
  sand: [0xe2bd86, 7, .02], stone: [0xd8c6a6, 8, .10], brick: [0xb98f68, 8, .06],
  check: [0xb9c0c4, 1, .15], orange: [0xff7a1f, 2, .2], plate: [0x5a6678, 3, .15], void: [0x30090a, 4, .1], trimR: [0xff3018, 5, 0], trimC: [0x55dcff, 5, 0],
};
for (const k in STYLES) STYLES[k] = { col: srgb(STYLES[k][0]), kind: STYLES[k][1], gloss: STYLES[k][2] };
const FACES = [[0, 1], [0, -1], [1, 1], [1, -1], [2, 1], [2, -1]];

// Lightmaps are normally baked ahead of time (npm run bake) and only fall back to baking in the page when a level changed.
export const levelHash = l => { const s = JSON.stringify([l.boxes.filter(b => !b.clip).map(b => [b.pos, b.size, b.rot, b.c, b.shell, b.ghost]), l.lights]); let h = 2166136261; for (let i = 0; i < s.length; i++) h = Math.imul(h ^ s.charCodeAt(i), 16777619); return (h >>> 0).toString(36); };
export const encode = m => { const o = new Uint8Array(m.length); for (let i = 0; i < m.length; i += 4) { const e = Math.max(m[i], m[i + 1], m[i + 2], 1e-6), x = Math.ceil(Math.log2(e) * 8), s = 255 / 2 ** (x / 8); for (let q = 0; q < 3; q++) o[i / 4 + q * m.length / 4] = Math.round(m[i + q] * s); o[i / 4 + 3 * m.length / 4] = x + 160; } return o; };
export const decode = o => { const n = o.length / 4, m = new Float32Array(o.length); for (let i = 0; i < n; i++) { const s = 2 ** ((o[i + 3 * n] - 160) / 8) / 255; m[i * 4] = o[i] * s; m[i * 4 + 1] = o[i + n] * s; m[i * 4 + 2] = o[i + 2 * n] * s; m[i * 4 + 3] = 1; } return m; };

export function* bake(level, { map: ready = null, any = null, rays = 14 } = {}) {
  const src = level.boxes.filter(b => !b.glass && !b.clip), boxes = [];
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (const b of src) {
    const q = b.rot ? new Quaternion().setFromEuler(new Euler(...b.rot)) : null, st = STYLES[b.c];
    const B = { c: b.pos, h: b.size.map(v => v / 2), q, qi: q && q.clone().invert(), st, shell: b.shell, ghost: b.ghost, trim: st.kind === 5, f: [] };
    if (!b.ghost) for (let i = 0; i < 3; i++) { const e = q ? Math.hypot(...B.h) : B.h[i]; lo[i] = Math.min(lo[i], b.pos[i] - e); hi[i] = Math.max(hi[i], b.pos[i] + e); }
    boxes.push(B);
  }
  // occluders, flattened
  const occ = boxes.filter(b => !b.ghost), A = occ.filter(b => !b.q), Rb = occ.filter(b => b.q), mm = new Float64Array(A.length * 6);
  A.forEach((b, i) => { for (let k = 0; k < 3; k++) { mm[i * 6 + k] = b.c[k] - b.h[k]; mm[i * 6 + 3 + k] = b.c[k] + b.h[k]; } });
  const nA = A.length, o = [0, 0, 0], d = [0, 0, 0], v = new Vector3(); let hb = null, ha = 0, hs = 0;
  function trace(ox, oy, oz, dx, dy, dz, max, list, cnt) { // nearest hit among the listed boxes
    let t = max; hb = null; const ix = 1 / dx, iy = 1 / dy, iz = 1 / dz;
    for (let q = 0; q < cnt; q++) {
      const k = list[q]; let a = (mm[k] - ox) * ix, b = (mm[k + 3] - ox) * ix, n = a < b ? a : b, f = a < b ? b : a; if (f < 0 || n > t) continue;
      a = (mm[k + 1] - oy) * iy; b = (mm[k + 4] - oy) * iy; const n1 = a < b ? a : b, f1 = a < b ? b : a; if (n > f1 || n1 > f) continue;
      a = (mm[k + 2] - oz) * iz; b = (mm[k + 5] - oz) * iz; const n2 = a < b ? a : b, f2 = a < b ? b : a; const N = Math.max(n, n1, n2), F = Math.min(f, f1, f2);
      if (N > F || F < 1e-4 || N >= t || N < 1e-4) continue;
      t = N; hb = A[k / 6]; if (N === n) { ha = 0; hs = dx < 0 ? 1 : -1; } else if (N === n1) { ha = 1; hs = dy < 0 ? 1 : -1; } else { ha = 2; hs = dz < 0 ? 1 : -1; }
    }
    for (const b of Rb) {
      v.set(ox - b.c[0], oy - b.c[1], oz - b.c[2]).applyQuaternion(b.qi); o[0] = v.x; o[1] = v.y; o[2] = v.z; v.set(dx, dy, dz).applyQuaternion(b.qi); d[0] = v.x; d[1] = v.y; d[2] = v.z;
      let N = -1e9, F = 1e9, ax = 0; for (let i = 0; i < 3; i++) { const id = 1 / d[i], p = (-b.h[i] - o[i]) * id, r = (b.h[i] - o[i]) * id, n = Math.min(p, r), f = Math.max(p, r); if (n > N) { N = n; ax = i; } if (f < F) F = f; }
      if (N > F || N < 1e-4 || N >= t) continue; t = N; hb = b; ha = ax; hs = d[ax] < 0 ? 1 : -1;
    }
    return t;
  }
  // shadow test against a short candidate list
  function blocked(list, n, ox, oy, oz, dx, dy, dz, max) {
    const ix = 1 / dx, iy = 1 / dy, iz = 1 / dz;
    for (let q = 0; q < n; q++) {
      const k = list[q]; let a = (mm[k] - ox) * ix, b = (mm[k + 3] - ox) * ix, N = a < b ? a : b, F = a < b ? b : a;
      a = (mm[k + 1] - oy) * iy; b = (mm[k + 4] - oy) * iy; N = Math.max(N, a < b ? a : b); F = Math.min(F, a < b ? b : a); if (N > F) continue;
      a = (mm[k + 2] - oz) * iz; b = (mm[k + 5] - oz) * iz; N = Math.max(N, a < b ? a : b); F = Math.min(F, a < b ? b : a); if (N <= F && F >= 1e-4 && N < max && N >= 1e-4) return true;
    }
    return Rb.length ? rotHit(ox, oy, oz, dx, dy, dz, max) : false;
  }
  function rotHit(ox, oy, oz, dx, dy, dz, max) {
    for (const b of Rb) {
      const cx = b.c[0] - ox, cy = b.c[1] - oy, cz = b.c[2] - oz, t = cx * dx + cy * dy + cz * dz, r = b.r; if (t < -r || t > max + r || cx * cx + cy * cy + cz * cz - t * t > r * r) continue;
      v.set(-cx, -cy, -cz).applyQuaternion(b.qi); const o0 = v.x, o1 = v.y, o2 = v.z; v.set(dx, dy, dz).applyQuaternion(b.qi); let N = -1e9, F = 1e9;
      for (let i = 0; i < 3; i++) { const id = 1 / (i ? i === 1 ? v.y : v.z : v.x), O = i ? i === 1 ? o1 : o2 : o0, p = (-b.h[i] - O) * id, q = (b.h[i] - O) * id; N = Math.max(N, Math.min(p, q)); F = Math.min(F, Math.max(p, q)); }
      if (N <= F && N >= 1e-4 && N < max) return true;
    }
    return false;
  }
  for (const b of Rb) b.r = Math.hypot(...b.h);
  let near = null, nNear = 0; const pick = (x0, y0, z0, x1, y1, z1, out) => { let n = 0; for (let k = 0; k < nA * 6; k += 6) if (mm[k] < x1 && mm[k + 3] > x0 && mm[k + 1] < y1 && mm[k + 4] > y0 && mm[k + 2] < z1 && mm[k + 5] > z0) out[n++] = k; return n; };
  const inside = (x, y, z, self) => {
    for (const b of occ) { if (b === self) continue; let px = x - b.c[0], py = y - b.c[1], pz = z - b.c[2]; if (b.qi) { v.set(px, py, pz).applyQuaternion(b.qi); px = v.x; py = v.y; pz = v.z; } if (Math.abs(px) < b.h[0] && Math.abs(py) < b.h[1] && Math.abs(pz) < b.h[2]) return true; }
    return false;
  };
  // allocate texels
  const vol = (hi[0] - lo[0]) * (hi[2] - lo[2]), big = vol > 30000 ? 1.9 : vol > 8000 ? 1.45 : vol > 3500 ? 1.15 : vol > 1500 ? .9 : .6, W = 1024, faces = []; let sx = 0, sy = 0, row = 0;
  for (const b of boxes) for (const [ax, s] of FACES) {
    const u = ax === 0 ? 2 : 0, w = ax === 1 ? 2 : 1, n = [0, 0, 0]; n[ax] = s; let N = n;
    if (b.q) { v.set(...n).applyQuaternion(b.q); N = [v.x, v.y, v.z]; }
    const cx = [0, 1, 2].map(i => b.c[i] + N[i] * (b.h[ax] + .3)); if (b.shell && cx.some((c, i) => c < lo[i] || c > hi[i])) continue;
    const tx = b.shell ? big : Math.min(big, vol > 30000 ? Math.max(b.h[u], b.h[w]) > 8 ? 1.3 : .85 : .65); let nu = b.trim ? 1 : Math.min(260, Math.ceil(b.h[u] * 2 / tx) + 1), nw = b.trim ? 1 : Math.min(200, Math.ceil(b.h[w] * 2 / tx) + 1);
    if (sx + nu > W) { sx = 0; sy += row; row = 0; } const f = { b, ax, s, u, w, n: N, nu, nw, x: sx, y: sy }; sx += nu; row = Math.max(row, nw); faces.push(f); b.f[ax * 2 + (s > 0 ? 0 : 1)] = f;
  }
  const H = Math.max(4, Math.ceil((sy + row) / 4) * 4), dir = new Float32Array(W * H * 3), ind = new Float32Array(W * H * 3), ok = new Uint8Array(W * H), pos = new Float32Array(W * H * 3);
  const L = level.lights.filter(l => l.p > 0), S = [[-.3, -.35], [.35, -.2], [-.15, .3], [.28, .36], [0, 0]];
  let tick = Date.now(), done = 0; const total = faces.reduce((a, f) => a + f.nu * f.nw, 0) * 2;
  const at = (f, i, j) => { // world position of a texel, pulled slightly in from the edges
    const p = [0, 0, 0], b = f.b; p[f.ax] = f.s * (b.h[f.ax] + .015);
    const e = .03; p[f.u] = (f.nu > 1 ? i / (f.nu - 1) * 2 - 1 : 0) * (b.h[f.u] - e); p[f.w] = (f.nw > 1 ? j / (f.nw - 1) * 2 - 1 : 0) * (b.h[f.w] - e);
    if (b.q) { v.set(...p).applyQuaternion(b.q); return [v.x + b.c[0], v.y + b.c[1], v.z + b.c[2]]; } return [p[0] + b.c[0], p[1] + b.c[1], p[2] + b.c[2]];
  };
  if (!ready) for (const f of faces) {
    if (f.b.trim) { done += 1; continue; }
    const n = f.n, BK = 8; for (let bj = 0; bj < f.nw; bj += BK) for (let bi = 0; bi < f.nu; bi += BK) {
      // everything that could shadow this 8x8 block, per light
      const ie = Math.min(bi + BK, f.nu), je = Math.min(bj + BK, f.nw), c4 = [at(f, bi, bj), at(f, ie - 1, bj), at(f, bi, je - 1), at(f, ie - 1, je - 1)], mn = [0, 1, 2].map(q => Math.min(...c4.map(p => p[q]))), mx = [0, 1, 2].map(q => Math.max(...c4.map(p => p[q])));
      const lit = []; for (const l of L) {
        const ly = l.pos[1] - .16, dx = Math.max(mn[0] - l.pos[0], 0, l.pos[0] - mx[0]), dz = Math.max(mn[2] - l.pos[2], 0, l.pos[2] - mx[2]), top = ly - mn[1]; if (top < .02) continue; const D2 = dx * dx + dz * dz; let e = 0; for (const y of [top, Math.max(ly - mx[1], .02), Math.min(top, Math.max(ly - mx[1], Math.sqrt(D2 / 2)))]) { const d2 = D2 + y * y; e = Math.max(e, l.p * 62 * y / (d2 * Math.sqrt(d2))); } if (e < .0035) continue;
        if (n[0] * ((n[0] > 0 ? l.pos[0] - mn[0] : l.pos[0] - mx[0])) + n[1] * (n[1] > 0 ? ly - mn[1] : ly - mx[1]) + n[2] * (n[2] > 0 ? l.pos[2] - mn[2] : l.pos[2] - mx[2]) < -4) continue;
        const list = []; const c = pick(Math.min(mn[0], l.pos[0] - l.size[0] / 2) - .05, mn[1] - .05, Math.min(mn[2], l.pos[2] - l.size[1] / 2) - .05, Math.max(mx[0], l.pos[0] + l.size[0] / 2) + .05, ly + .02, Math.max(mx[2], l.pos[2] + l.size[1] / 2) + .05, list); lit.push([l, list, c]);
      }
      for (let j = bj; j < je; j++) for (let i = bi; i < ie; i++) {
      done++; const k = (f.y + j) * W + f.x + i, p = at(f, i, j); pos.set(p, k * 3); if (inside(p[0], p[1], p[2], f.b)) continue; ok[k] = 1;
      let r = 0, g = 0, b = 0;
      for (const [l, list, cn] of lit) {
        const ly = l.pos[1] - .16, dx0 = l.pos[0] - p[0], dy = ly - p[1], dz0 = l.pos[2] - p[2]; if (dy < .02) continue;
        const D2 = dx0 * dx0 + dy * dy + dz0 * dz0, est = l.p * 62 * dy / (D2 * Math.sqrt(D2)); if (est < .0035) continue;
        let sum = 0; const ns = est > .02 ? 5 : 2;
        for (let s = 0; s < ns; s++) {
          const q = S[ns === 2 ? s + 1 : s], dx = dx0 + q[0] * l.size[0], dz = dz0 + q[1] * l.size[1], d2 = dx * dx + dy * dy + dz * dz, dl = Math.sqrt(d2), c = (dx * n[0] + dy * n[1] + dz * n[2]) / dl;
          if (c <= 0 || blocked(list, cn, p[0], p[1], p[2], dx / dl, dy / dl, dz / dl, dl)) continue; sum += c * (dy / dl) / (d2 + 1.5);
        }
        sum *= l.p * 62 / ns; r += sum * l.col[0]; g += sum * l.col[1]; b += sum * l.col[2];
      }
      dir[k * 3] = r; dir[k * 3 + 1] = g; dir[k * 3 + 2] = b;
      if (Date.now() - tick > 24) { yield done / total; tick = Date.now(); }
    } }
  }
  // one bounce
  const RAYS = rays, seq = []; for (let i = 0; i < RAYS * 8; i++) { const a = (i * .61803398875) % 1 * Math.PI * 2, z = (i % RAYS + .5) / RAYS; seq.push([Math.cos(a) * Math.sqrt(z), Math.sin(a) * Math.sqrt(z), Math.sqrt(1 - z)]); }
  if (!ready) for (const f of faces) {
    if (f.b.trim) { done += 1; continue; }
    const n = f.n, t = Math.abs(n[1]) > .9 ? [1, 0, 0] : [0, 1, 0]; let tx = t[1] * n[2] - t[2] * n[1], ty = t[2] * n[0] - t[0] * n[2], tz = t[0] * n[1] - t[1] * n[0]; const tl = Math.hypot(tx, ty, tz); tx /= tl; ty /= tl; tz /= tl;
    const bx = n[1] * tz - n[2] * ty, by = n[2] * tx - n[0] * tz, bz = n[0] * ty - n[1] * tx;
    for (let bj = 0; bj < f.nw; bj += 8) for (let bi = 0; bi < f.nu; bi += 8) {
    const ie = Math.min(bi + 8, f.nu), je = Math.min(bj + 8, f.nw), c4 = [at(f, bi, bj), at(f, ie - 1, bj), at(f, bi, je - 1), at(f, ie - 1, je - 1)], G = 60, list = [], cnt = pick(...[0, 1, 2].map(q => Math.min(...c4.map(p => p[q])) - (n[q] > .99 ? .1 : G)), ...[0, 1, 2].map(q => Math.max(...c4.map(p => p[q])) + (n[q] < -.99 ? .1 : G)), list);
    for (let j = bj; j < je; j++) for (let i = bi; i < ie; i++) {
      done++; const k = (f.y + j) * W + f.x + i; if (!ok[k]) continue; const px = pos[k * 3], py = pos[k * 3 + 1], pz = pos[k * 3 + 2]; let r = 0, g = 0, b = 0; const off = ((i * 3 + j * 5) & 7) * RAYS;
      for (let s = 0; s < RAYS; s++) {
        const q = seq[off + s], dx = tx * q[0] + bx * q[1] + n[0] * q[2], dy = ty * q[0] + by * q[1] + n[1] * q[2], dz = tz * q[0] + bz * q[1] + n[2] * q[2], T = trace(px, py, pz, dx, dy, dz, 60, list, cnt);
        if (!hb) { r += .05; g += .06; b += .075; continue; }
        const F = hb.f[ha * 2 + (hs > 0 ? 0 : 1)]; if (!F) continue; let hx = px + dx * T - hb.c[0], hy = py + dy * T - hb.c[1], hz = pz + dz * T - hb.c[2]; if (hb.qi) { v.set(hx, hy, hz).applyQuaternion(hb.qi); hx = v.x; hy = v.y; hz = v.z; }
        const P = [hx, hy, hz], a = Math.round((P[F.u] / hb.h[F.u] * .5 + .5) * (F.nu - 1)), c = Math.round((P[F.w] / hb.h[F.w] * .5 + .5) * (F.nw - 1)), m = ((F.y + Math.min(Math.max(c, 0), F.nw - 1)) * W + F.x + Math.min(Math.max(a, 0), F.nu - 1)) * 3, al = hb.st.col, open = Math.min(T / 5, 1) * .07;
        if (hb.st.kind === 4) { r += .16; g += .02; b += .015; }
        r += dir[m] * al[0] * 1.25 + open * .85; g += dir[m + 1] * al[1] * 1.25 + open; b += dir[m + 2] * al[2] * 1.25 + open * 1.25;
      }
      ind[k * 3] = r / RAYS; ind[k * 3 + 1] = g / RAYS; ind[k * 3 + 2] = b / RAYS;
      if (Date.now() - tick > 24) { yield done / total; tick = Date.now(); }
    } }
  }
  // fill buried texels from their neighbours, soften the noisy bounce, combine
  const out = ready || new Float32Array(W * H * 4).fill(1); if (ready) faces.forEach((f, i) => f.any = any[i] === '1');
  if (!ready) for (const f of faces) {
    if (f.b.trim) continue; f.any = false;
    for (let pass = 0; pass < 3; pass++) { const add = []; for (let j = 0; j < f.nw; j++) for (let i = 0; i < f.nu; i++) { const k = (f.y + j) * W + f.x + i; if (ok[k]) { f.any = true; continue; } let c = 0, s = [0, 0, 0, 0, 0, 0]; for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const x = i + a, y = j + b; if (x < 0 || y < 0 || x >= f.nu || y >= f.nw) continue; const m = (f.y + y) * W + f.x + x; if (!ok[m]) continue; c++; for (let q = 0; q < 3; q++) { s[q] += dir[m * 3 + q]; s[q + 3] += ind[m * 3 + q]; } } if (c) add.push([k, s.map(z => z / c)]); } for (const [k, s] of add) { ok[k] = 1; for (let q = 0; q < 3; q++) { dir[k * 3 + q] = s[q]; ind[k * 3 + q] = s[q + 3]; } } }
    for (let j = 0; j < f.nw; j++) for (let i = 0; i < f.nu; i++) {
      const k = (f.y + j) * W + f.x + i; let c = 0, r = 0, g = 0, b = 0;
      for (let y = Math.max(0, j - 2); y <= Math.min(f.nw - 1, j + 2); y++) for (let x = Math.max(0, i - 2); x <= Math.min(f.nu - 1, i + 2); x++) { const m = (f.y + y) * W + f.x + x; if (!ok[m]) continue; c++; r += ind[m * 3]; g += ind[m * 3 + 1]; b += ind[m * 3 + 2]; }
      c = c || 1; out[k * 4] = dir[k * 3] + r / c; out[k * 4 + 1] = dir[k * 3 + 1] + g / c; out[k * 4 + 2] = dir[k * 3 + 2] + b / c;
      const lum = out[k * 4] * .3 + out[k * 4 + 1] * .59 + out[k * 4 + 2] * .11, kn = 1 / Math.pow(1 + Math.pow(lum / 1.05, 2), .5); for (let q = 0; q < 3; q++) out[k * 4 + q] *= kn; // soft ceiling so low rooms don't blow out
    }
  }
  // geometry
  const P = [], N = [], UV = [], TL = [], CO = [], KD = [], IX = [];
  for (const f of faces) {
    if (!f.b.trim && !f.any) continue; const b = f.b, base = P.length / 3, ks = b.st.kind, size = [b.h[0] * 2, b.h[1] * 2, b.h[2] * 2];
    const small = ks === 6, tile = ks === 1 ? 2 : 1.25;
    for (const [a, c] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
      const p = [0, 0, 0]; p[f.ax] = f.s * b.h[f.ax]; p[f.u] = a * b.h[f.u]; p[f.w] = c * b.h[f.w]; const l = p.slice(); if (b.q) { v.set(...p).applyQuaternion(b.q); p[0] = v.x; p[1] = v.y; p[2] = v.z; }
      const w = p.map((x, i) => x + b.c[i]); P.push(...w); N.push(...f.n);
      UV.push((f.x + .5 + (a + 1) / 2 * (f.nu - 1)) / W, (f.y + .5 + (c + 1) / 2 * (f.nw - 1)) / H);
      if (small || ks === 1) { const cu = Math.max(1, Math.round(size[f.u] / tile)), cw = Math.max(1, Math.round(size[f.w] / tile)); TL.push((a + 1) / 2 * (small ? Math.max(2, cu) : cu), (c + 1) / 2 * (small ? Math.max(2, cw) : cw)); }
      else if (b.q) TL.push(l[f.u] / tile, l[f.w] / tile); else TL.push(w[f.u] / tile, w[f.w] / tile);
      CO.push(...b.st.col); KD.push(ks, b.st.gloss);
    }
    // winding: u x w must point along the normal
    const e = [[1, 0, 0], [0, 1, 0], [0, 0, 1]], U = e[f.u], Wv = e[f.w], cr = [U[1] * Wv[2] - U[2] * Wv[1], U[2] * Wv[0] - U[0] * Wv[2], U[0] * Wv[1] - U[1] * Wv[0]];
    if (cr[f.ax] * f.s > 0) IX.push(base, base + 1, base + 2, base, base + 2, base + 3); else IX.push(base, base + 2, base + 1, base, base + 3, base + 2);
  }
  return { any: faces.map(f => f.any || f.b.trim ? 1 : 0).join(''), W, H, map: out, P, N, UV, TL, CO, KD, IX, texels: total / 2 };
}
