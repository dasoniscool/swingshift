// The signs the magic staff knows, and how a scribble in the air is read. Points are [right, up], roughly -1..1.
// A drawing is turned into 64 even steps and laid over every sign, whichever end and direction it was started from. Position, direction of the line and corners all count,
// so a wobbly square is still a square and not a circle. The nearest sign wins unless it is far off.
const TAU = Math.PI * 2, arc = (n, f) => Array.from({ length: n + 1 }, (_, i) => f(i / n)), poly = (...p) => p, on = (a, r = 1) => [Math.sin(a * TAU) * r, Math.cos(a * TAU) * r];
const star = Array.from({ length: 6 }, (_, i) => on(i * 2 / 5)), star10 = Array.from({ length: 11 }, (_, i) => on(i / 10, i % 2 ? .42 : 1));
// shut: the line ends where it began. alt: other ways people draw it. ready: the staff can do it already
export const RUNES = [
  { id: 'star', n: 'Falling Stars', sign: 'Star', col: '#ffd978', shut: 1, pts: star, alt: [star10], ready: 1 },
  { id: 'circle', n: 'Aegis', sign: 'Circle', col: '#3dffce', shut: 1, pts: arc(40, t => on(t)), alt: [arc(36, t => on(t, 1).map((v, i) => i ? v * .75 : v)), arc(36, t => on(t, 1).map((v, i) => i ? v : v * .75))], ready: 1 },
  { id: 'square', n: 'Monolith', sign: 'Square', col: '#ff8a3a', shut: 1, pts: poly([-1, 1], [1, 1], [1, -1], [-1, -1], [-1, 1]), alt: [poly([-1, .68], [1, .68], [1, -.68], [-1, -.68], [-1, .68]), poly([-.68, 1], [.68, 1], [.68, -1], [-.68, -1], [-.68, 1])], ready: 1 },
  { id: 'tri', n: 'Piercing Beam', sign: 'Triangle', col: '#ff5a7a', shut: 1, pts: poly([0, .9], [1, -.8], [-1, -.8], [0, .9]), alt: [poly([0, 1], [.7, -.9], [-.7, -.9], [0, 1])], ready: 1 },
  { id: 'bolt', n: 'Lightning', sign: 'Zigzag', col: '#8fb8ff', pts: poly([.45, 1], [-.5, .1], [.45, -.05], [-.45, -1]), alt: [poly([-.8, .7], [.8, .7], [-.8, -.7], [.8, -.7]), poly([-1, .5], [-.35, -.5], [.35, .5], [1, -.5])], ready: 1 },
  { id: 'moon', n: 'Crescent', sign: 'Moon', col: '#b48aff', shut: 1, pts: [...arc(20, t => [Math.cos((.17 + .66 * t) * TAU) + .2, Math.sin((.17 + .66 * t) * TAU)]), ...arc(16, t => [Math.cos((.80 - .60 * t) * TAU) * .82 + .46, Math.sin((.80 - .60 * t) * TAU) * .87])], ready: 1 },
  { id: 'cross', n: 'Crossing Slashes', sign: 'X', col: '#ff4a4a', pts: poly([-1, 1], [1, -1], null, [1, 1], [-1, -1]), alt: [poly([-1, 1], [1, -1], [1, 1], [-1, -1]), poly([1, 1], [-1, -1], [-1, 1], [1, -1]), poly([-1, 1], [1, -1], [-1, -1], [1, 1])] },
  { id: 'spiral', n: 'Vortex', sign: 'Spiral', col: '#5a8cff', pts: arc(60, t => on(t * 2.3, .12 + .88 * t)), alt: [arc(60, t => on(-t * 2.3, .12 + .88 * t)), arc(60, t => on(t * 3 + .5, .1 + .9 * t)), arc(60, t => on(-t * 3 + .5, .1 + .9 * t)), arc(50, t => on(t * 1.8 + .25, .15 + .85 * t)), arc(50, t => on(-t * 1.8 + .25, .15 + .85 * t))] },
  { id: 'gem', n: 'Crystals', sign: 'Diamond', col: '#ff7af0', shut: 1, pts: poly([0, 1], [.8, 0], [0, -1], [-.8, 0], [0, 1]), alt: [poly([0, 1], [.6, 0], [0, -1], [-.6, 0], [0, 1]), poly([0, .8], [1, 0], [0, -.8], [-1, 0], [0, .8])] },
];
export const RUNE = Object.fromEntries(RUNES.map((r, i) => [r.id, { ...r, i }]));
const N = 64;
// an even walk along the strokes. Lifting the pen counts as a jump: no steps in between
export function walk(strokes, n = N) {
  const L = strokes.filter(s => s.length > 1), seg = []; let len = 0; for (const s of L) for (let i = 1; i < s.length; i++) { const l = Math.hypot(s[i][0] - s[i - 1][0], s[i][1] - s[i - 1][1]); if (l > 1e-6) { seg.push([s[i - 1], s[i], len, l]); len += l; } } if (!seg.length) return null;
  const out = []; let k = 0; for (let i = 0; i < n; i++) { const d = len * (i + .5) / n; while (k < seg.length - 1 && seg[k][2] + seg[k][3] < d) k++; const [a, b, s, l] = seg[k], t = (d - s) / l; out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, (b[0] - a[0]) / l, (b[1] - a[1]) / l]); } out.len = len; return out;
}
const span = P => { let x0 = 1e9, x1 = -1e9, y0 = 1e9, y1 = -1e9; for (const p of P) { x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); } return { cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, w: x1 - x0, h: y1 - y0 }; };
// middle at 0, the longer side -1..1; the direction is smoothed over a few steps, so shaking hands do not matter
function fit(P) { const b = span(P), m = Math.max(b.w, b.h, 1e-6), sx = 2 / Math.max(b.w, m * .5), sy = 2 / Math.max(b.h, m * .5), /* tall and wide ones are pulled into a square */ Q = P.map(p => { const x = p[2] * sx, y = p[3] * sy, l = Math.hypot(x, y) || 1; return [(p[0] - b.cx) * sx, (p[1] - b.cy) * sy, x / l, y / l]; }), n = Q.length; const D = Q.map((_, i) => { let x = 0, y = 0; for (let j = -2; j <= 2; j++) { const q = Q[Math.min(Math.max(i + j, 0), n - 1)]; x += q[2]; y += q[3]; } const l = Math.hypot(x, y) || 1; return [x / l, y / l]; }); return Q.map((q, i) => [q[0], q[1], D[i][0], D[i][1]]); }
const split = L => { const out = [[]]; for (const p of L) p ? out.at(-1).push(p) : out.push([]); return out; }, SHAPES = RUNES.flatMap(r => [r.pts, ...(r.alt || [])].map(L => ({ r, shut: r.shut, P: fit(walk(split(L))) })));
function off(A, B, shift, dir) { let c = 0; for (let i = 0; i < N; i++) { const b = B[((dir > 0 ? i : N - 1 - i) + shift) % N], a = A[i], d = Math.hypot(a[0] - b[0], a[1] - b[1]), t = 1 - dir * (a[2] * b[2] + a[3] * b[3]); c += Math.min(d, .9) + .30 * t; } return c / N; }
// how sharp the four sharpest corners are, in radians: about .6 for a circle, 1.4 for a square
export function corners(P) { const n = P.length, W = 7, T = P.map((_, i) => { const m = (o, s) => { let x = 0, y = 0; for (let j = 0; j < 5; j++) { const q = P[(i + o + s * j + n * 2) % n]; x += q[2]; y += q[3]; } return Math.atan2(y, x); }, d = m(1, 1) - m(-1, -1); return Math.abs(Math.atan2(Math.sin(d), Math.cos(d))); }); let s = 0; for (let k = 0; k < 4; k++) { let b = 0; for (let i = 0; i < n; i++) if (T[i] > T[b]) b = i; s += T[b]; for (let j = -W; j <= W; j++) T[(b + j + n) % n] = 0; } return s / 4; }
const spin = (A, a) => { const c = Math.cos(a), s = Math.sin(a); return A.map(p => [p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2] * c - p[3] * s, p[2] * s + p[3] * c]); };
// strokes: [[ [x, y], ... ], ...]. Returns every sign with how far off it is, nearest first; 0 is perfect, above ~.55 it is something else
export function read(strokes) {
  const W = walk(strokes); if (!W) return []; const T = [0, -.12, .12, -.24, .24].map(a => fit(a ? spin(W, a) : W)), best = new Map(), many = strokes.filter(s => s.length > 1).length, ends = strokes[0]?.length ? Math.hypot(strokes[0][0][0] - strokes.at(-1).at(-1)[0], strokes[0][0][1] - strokes.at(-1).at(-1)[1]) / (W.len || 1) : 1, b = span(W), slim = Math.min(b.w, b.h) / Math.max(b.w, b.h, 1e-6);
  for (const S of SHAPES) for (const [i, A] of T.entries()) for (const dir of [1, -1]) for (let k = 0; k < (S.shut ? N : 1); k += S.shut ? 2 : 1) { let c = off(A, S.P, k, dir) + [0, .01, .01, .03, .03][i]; if (S.shut && ends > .16 && S.r.id !== 'moon') c += (ends - .16) * 1.2; if (!best.has(S.r) || c < best.get(S.r)) best.set(S.r, c); }
  const q = corners(W), add = (id, x) => { const R = RUNES.find(r => r.id === id); best.set(R, best.get(R) + x); }; add('circle', .45 * Math.max(0, q - 1.28)); add('square', .45 * Math.max(0, 1.28 - q) - .02); add('gem', .45 * Math.max(0, 1.28 - q));
  if (many === 2) best.set(RUNE_X, best.get(RUNE_X) - .06); if (slim < .16) for (const [r, c] of best) best.set(r, c + 1); return [...best].map(([r, c]) => ({ r, id: r.id, off: c })).sort((a, b) => a.off - b.off);
}
const RUNE_X = RUNES.find(r => r.id === 'cross');
export const FAR = .50, line = strokes => { const W = walk(strokes); if (!W) return false; const b = span(W); return Math.hypot(b.w, b.h) > W.len * .90; }; // a single straight line: probably the first half of an X
// the sign as an even, closed line: what a good drawing snaps to
export const outline = (id, n = 72) => split(RUNE[id].pts).map((s, _, A) => { const L = [s]; const w = walk(L, Math.round(n / A.length)); return [s[0], ...w.map(p => [p[0], p[1]]), s.at(-1)]; });
