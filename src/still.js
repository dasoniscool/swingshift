// The space around somebody with Infinity on: the closer anything gets, the slower it moves, so it never arrives. Only the sums are here; how it looks is in infinity.js.
// Every player's computer works this out for everybody who has it on, so a shot stops in the same place for whoever fired it.
export const OUT = 3.5, IN = 1.55, LEAVE = .55, MISS = 2.35; // where it starts, the closest anything gets, how far beyond the edge it is let go, and how wide a shot may pass and still be caught (metres, for a player of the usual size)
export const still = { F: [], src: 0, me: 'me' }; // F: who has it on right now. src: above zero while an explosion throws out its fire, so that the fire knows it can be stopped
const cl = (x, a, b) => x < a ? a : x > b ? b : x;
// how far a point is from the body (an upright line from the shins to the head), and which way is out
export function gap(f, x, y, z, o) { const cy = cl(y, f.y0, f.y1), a = x - f.x, b = y - cy, c = z - f.z, d = Math.sqrt(a * a + b * b + c * c); if (o) { if (d > 1e-4) { o.x = a / d; o.y = b / d; o.z = c / d; } else { o.x = 0; o.y = 1; o.z = 0; } } return d; }
const n0 = { x: 0, y: 0, z: 0 };
export const fieldOf = id => { for (const f of still.F) if (f.id === id) return f; return null; };
// Does something at p, on its way along d, run into f within L metres? { t: where, miss: how near its path would have come } or null
export function meets(f, p, d, L, wide = MISS) {
  const hx = f.x - p.x, hy = (f.y0 + f.y1) / 2 - p.y, hz = f.z - p.z, a = cl(hx * d.x + hy * d.y + hz * d.z, 0, L), tall = (f.y1 - f.y0) / 2 + f.out; if ((hx - d.x * a) ** 2 + (hy - d.y * a) ** 2 + (hz - d.z * a) ** 2 > tall * tall) return null;
  let t = 0, D = gap(f, p.x, p.y, p.z, n0); if (D <= f.out) { if (n0.x * d.x + n0.y * d.y + n0.z * d.z > .15) return null; } else { for (let i = 0; i < 48; i++) { t += Math.max(D - f.out, .02); if (t > L) return null; D = gap(f, p.x + d.x * t, p.y + d.y * t, p.z + d.z * t); if (D <= f.out + .005) break; } if (D > f.out + .02) return null; }
  let lo = t, hi = t + 2.2 * tall; for (let i = 0; i < 18; i++) { const u = lo + (hi - lo) / 3, v = hi - (hi - lo) / 3; if (gap(f, p.x + d.x * u, p.y + d.y * u, p.z + d.z * u) < gap(f, p.x + d.x * v, p.y + d.y * v, p.z + d.z * v)) hi = v; else lo = u; }
  const miss = gap(f, p.x + d.x * lo, p.y + d.y * lo, p.z + d.z * lo); return miss < wide * f.k0 ? { t, miss } : null;
}
// Caught. fat: how thick it is itself
export const hold = (f, miss, fat = 0) => ({ id: f.id, t: 0, r: Math.max((IN + .75 * Math.random()) * f.k0, miss + .10) + fat, vx: 0, vy: 0, vz: 0, side: Math.random() < .5 ? -1 : 1, late: Math.random() * .16, push: 0, sp: 20 + 25 * Math.random(), roll: Math.random() * 6.28, beat: .4 + Math.random() * 1.6 });
// Hold it for one frame: it creeps on without ever arriving, gives way when the body comes nearer, and is let go (true) once it is out of reach. block(from, way, metres): a wall is in the way
export function carry(h, p, d, dt, block) {
  const f = fieldOf(h.id); h.t += dt; if (!f) return (h.late -= dt) <= 0; const D = gap(f, p.x, p.y, p.z, n0); if (D > f.out + LEAVE * f.k0) return true;
  const { x, y, z } = n0, into = x * d.x + y * d.y + z * d.z, left = D - h.r; let s = 0; // speed along its own path
  if (into < 0) { if (left > 0) s = Math.min(left * (.10 + 15 * Math.exp(-h.t * 9)), 40); } else if (into > .3 && left > .25) s = (left - .2) * 3.2; // its way no longer leads to them: it picks up speed again by itself
  let mx = d.x * s * dt, my = d.y * s * dt, mz = d.z * s * dt;
  if (left < 0) { h.vx -= x * left * 760 * dt; h.vy -= y * left * 760 * dt; h.vz -= z * left * 760 * dt; const sp = Math.hypot(f.vx, f.vz); if (sp > .5) { const ux = f.vx / sp, uz = f.vz / sp, head = x * ux + z * uz; if (head > .2) { let a = (p.x - f.x) * -uz + (p.z - f.z) * ux; if (Math.abs(a) < .12) a = h.side; const g = Math.sign(a) * sp * head * 2.6 * dt; h.vx += -uz * g; h.vz += ux * g; } } } // whatever is straight ahead slides off to one side
  const k = Math.exp(-(left < 0 ? 24 : 9) * dt); h.vx *= k; h.vy *= k; h.vz *= k; h.push = Math.hypot(h.vx, h.vy, h.vz); mx += h.vx * dt; my += h.vy * dt; mz += h.vz * dt; const near = 1.12 * f.k0 - D; if (near > 0) { mx += x * near; my += y * near; mz += z * near; } // never through the body, however fast somebody runs
  const L = Math.hypot(mx, my, mz); if (L > .003 && block) { const w = block(p, { x: mx / L, y: my / L, z: mz / L }, L + .05); if (w) { const o = Math.min(0, mx * w.n.x + my * w.n.y + mz * w.n.z); mx -= w.n.x * o; my -= w.n.y * o; mz -= w.n.z * o; h.vx *= .5; h.vy *= .5; h.vz *= .5; } } p.x += mx; p.y += my; p.z += mz; return false;
}
// Sparks, smoke, flames, splinters: how much time passes for this one, and it is pushed out as well. p: { x, y, z }, fz: how near it may come, fat: how big it is
export function ease(p, dt, fz, fat = 0, who) {
  let q = dt; for (const f of still.F) { if (f.id === who || Math.abs(p.x - f.x) > 6 || Math.abs(p.z - f.z) > 6) continue; const r = fz * f.k0 + fat * .55, D = gap(f, p.x, p.y, p.z, n0), e = r + 1.15; if (D >= e) continue; const k = cl((D - r) / (e - r), 0, 1); q = Math.min(q, dt * (.035 + .965 * k * k)); if (D < r) { const g = (r - D) * (1 - Math.exp(-15 * dt)); p.x += n0.x * g; p.y += n0.y * g; p.z += n0.z * g; } if (f.mine) p.dimK = 1; } return q;
}
export const loose = () => still.src > 0 ? IN + .15 + Math.random() * 1.1 : 0;
// Things that are drawn anew every frame (spells): space itself is stretched, so they bend around. who: whose spell it is
export function bend(p, who) { let q = p; for (const f of still.F) { if (f.id === who) continue; const D = gap(f, q.x, q.y, q.z, n0), O = f.out + 1; if (D >= O) continue; const r = IN * 1.1 * f.k0, g = r + D * (O - r) / O - D; if (q === p) q = p.clone(); q.x += n0.x * g; q.y += n0.y * g; q.z += n0.z * g; } return q; }
