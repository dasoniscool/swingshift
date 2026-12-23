// Does a standing slash that flew from a to b touch somebody whose feet are at q (z: their size)? s: {d ahead, up, x across}. r: half its width, h: half its height. Gives how far along the way, 0..1, or null
export function near(s, a, b, q, z, r, h) {
  const dot = (u, x, y, w) => u.x * x + u.y * y + u.z * w, X = q.x - a.x, Y = q.y + .9 * z - a.y, Z = q.z - a.z, L = Math.hypot(b.x - a.x, b.y - a.y, b.z - a.z), R = .32 * z, f = dot(s.d, X, Y, Z), hy = Math.abs(s.up.y), wide = R + (.85 * z - R) * Math.abs(s.x.y), tall = .85 * z * hy + R * (1 - hy), deep = .85 * z * Math.abs(s.d.y) + R * (1 - Math.abs(s.d.y));
  if (f < -deep - .25 || f > L + deep + .1) return null; if (Math.abs(dot(s.x, X, Y, Z)) > wide + r) return null; if (Math.abs(dot(s.up, X, Y, Z)) > tall + h * .94) return null; return Math.min(Math.max((f - deep) / (L || 1), 0), 1);
}
