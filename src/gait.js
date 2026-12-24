// How a two-legged thing covers ground: the foot that is down stays where it is, the other one swings past it. Everything in body lengths (a body of size 1), so big and small ones walk alike.
const TAU = Math.PI * 2, cl = (x, a, b) => Math.min(b, Math.max(a, x)), sm = u => { u = cl(u, 0, 1); return u * u * (3 - 2 * u); };
// sp: speed. down: part of a stride a foot is on the floor, reach: how far ahead it lands, rate: strides in radians a second, q: 0 walk .. 1 sprint
export function stride(sp) { const k = cl((sp - .6) / 6.5, 0, 1), down = .60 - .33 * k ** .8, reach = .15 + .30 * cl(sp / 7, 0, 1) ** .7; return { down, reach, rate: Math.min(TAU * sp * down / (2 * reach), 18.5), q: cl(sp / 8.5, 0, 1) }; }
// one foot at time u of its stride: [ahead, up, toes down]
export function foot(u, S) {
  u -= Math.floor(u); const { down: D, reach: R, q } = S; if (u < D) { const s = u / D, push = sm((s - .52) / .48); return [R * (1 - 2 * s), .095 * push * (.55 + .45 * q), 1.02 * push - (.34 - .10 * q) * (1 - sm(s / .24))]; }
  const w = (u - D) / (1 - D), m = -2 * R / D * (1 - D) * .38, a = w * w, b = a * w, x = (2 * b - 3 * a + 1) * -R + (b - 2 * a + w) * m + (-2 * b + 3 * a) * R + (b - a) * m, kick = (.10 + .42 * q) * Math.sin(Math.PI * w ** .78) ** 1.15; return [x, .095 * (.55 + .45 * q) * (1 - w) ** 2 + kick, 1.02 + (-.34 + .10 * q - 1.02) * sm(w / .86)];
}
// what the rest of the body does, u: the left foot. bob: up and down, sway: to the right, twist: hips turn, roll: hips drop, arm: how far forward the left arm is
export function carry(u, S) { const m = u - S.down / 2, A = .019 + .042 * S.q; return { bob: -A * Math.cos(2 * TAU * m), sway: -(.044 - .022 * S.q) * Math.cos(TAU * m), twist: -(.15 + .11 * S.q) * Math.cos(TAU * (u - .02)), roll: -(.062 + .02 * S.q) * Math.cos(TAU * m), arm: -Math.cos(TAU * (u - .03)) }; }
