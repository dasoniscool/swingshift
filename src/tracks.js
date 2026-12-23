// Lines that things run along: the train's loop and the rails you can grind on. Pure numbers, no rendering.
// A path is a list of points [x, y, z] walked at an even pace; closed ones start over at the end.
export class Path {
  constructor(pts, closed = false, gap = .8) {
    const P = closed ? [...pts, pts[0]] : pts, L = [0]; for (let i = 1; i < P.length; i++) L.push(L[i - 1] + Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1], P[i][2] - P[i - 1][2]));
    this.closed = closed; this.len = L.at(-1); const n = this.n = Math.max(2, Math.round(this.len / gap)); this.gap = this.len / n; this.p = []; let k = 0;
    for (let i = 0; i <= n; i++) { const s = i * this.gap; while (k < L.length - 2 && L[k + 1] < s) k++; const u = (s - L[k]) / (L[k + 1] - L[k] || 1); this.p.push([0, 1, 2].map(a => P[k][a] + (P[k + 1][a] - P[k][a]) * u)); }
  }
  wrap(s) { return this.closed ? ((s % this.len) + this.len) % this.len : Math.min(Math.max(s, 0), this.len); }
  at(s, o) { s = this.wrap(s); const i = Math.min(Math.floor(s / this.gap), this.n - 1), u = s / this.gap - i, a = this.p[i], b = this.p[i + 1]; return o.set(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, a[2] + (b[2] - a[2]) * u); }
  dir(s, o) { const N = this.n, i = Math.floor(this.wrap(s) / this.gap + .5), w = k => this.closed ? ((k % N) + N) % N : Math.min(Math.max(k, 0), N), a = this.p[w(i - 1)], b = this.p[w(i + 1)]; o.set(b[0] - a[0], b[1] - a[1], b[2] - a[2]); return o.normalize(); }
  near(x, y, z) { // the closest place on it: {s, d2}
    let best = 1e9, k = 0; const p = this.p; for (let i = 0; i <= this.n; i++) { const a = p[i], d = (a[0] - x) ** 2 + (a[1] - y) ** 2 + (a[2] - z) ** 2; if (d < best) { best = d; k = i; } }
    let s = k * this.gap; for (const j of [k - 1, k]) { if (j < 0 || j >= this.n) continue; const a = p[j], b = p[j + 1], e = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], u = Math.min(Math.max(((x - a[0]) * e[0] + (y - a[1]) * e[1] + (z - a[2]) * e[2]) / (this.gap * this.gap), 0), 1), d = (a[0] + e[0] * u - x) ** 2 + (a[1] + e[1] * u - y) ** 2 + (a[2] + e[2] * u - z) ** 2; if (d <= best) { best = d; s = (j + u) * this.gap; } } return { s, d2: best };
  }
}
// a square loop with round corners: half side h, corner radius r, height from the angle
export function loop(h, r, y = () => 0) { const P = [], c = h - r; for (let k = 0; k < 4; k++) for (let i = 0; i <= 14; i++) { const a = (k + i / 14) * Math.PI / 2, sx = [1, -1, -1, 1][k], sz = [1, 1, -1, -1][k], x = sx * c + Math.cos(a) * r, z = sz * c + Math.sin(a) * r; P.push([x, y(Math.atan2(z, x)), z]); if (i === 14) { const n = [[-1, 0], [0, -1], [1, 0], [0, 1]][k]; for (let j = 1; j < 10; j++) { const q = [x + n[0] * 2 * c * j / 10, z + n[1] * 2 * c * j / 10]; P.push([q[0], y(Math.atan2(q[1], q[0])), q[1]]); } } } return P; }
// a smooth line through a few points
export function curve(P, n = 12) { const o = []; for (let i = 0; i < P.length - 1; i++) { const a = P[Math.max(i - 1, 0)], b = P[i], c = P[i + 1], d = P[Math.min(i + 2, P.length - 1)]; for (let k = 0; k < n; k++) { const t = k / n; o.push([0, 1, 2].map(j => .5 * (2 * b[j] + (c[j] - a[j]) * t + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t * t * t))); } } o.push(P.at(-1)); return o; }
