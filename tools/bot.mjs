// Headless playthrough: drives the real physics through every level to prove each one can be finished.
import { World } from '../src/physics.js'; import { Player } from '../src/player.js'; import { makers } from '../src/levels.js'; import { Vector3 } from 'three';
const verbose = process.argv.includes('-v'), only = process.argv[2] && !process.argv[2].startsWith('-') ? process.argv[2] : null;
const J = d => p => p.d > d;            // press jump once past distance d
// phase: look [x,y,d], keys, until(p)
const R = (x, d, o = {}) => ({ look: [x, null, d], until: p => p.d > d - .8, ...o });
const S = (a, until, o = {}) => ({ look: a, fire: true, until, ...o });
const wj = p => p.wall;                 // jump whenever on a wall
const plans = {
  first: [R(0, 13, { jump: J(9) }), R(0, 30, { jump: J(20.8) }), R(0, 40, { slide: p => p.d > 32 }), R(-6.6, 47, { jump: J(44.6) }), { look: [-7.6, null, 66], until: p => p.d > 62 || p.d > 57.5 && !p.wall, jump: p => p.wall && p.d > 57 }, R(0, 70, { until: p => p.d > 68 && p.g }),
    { look: [-3, null, 71], until: p => p.y > 4.9, jump: p => p.g || p.wall && p.t > .06, zig: true }, { look: [0, null, 80], until: p => p.d > 78 && p.g }, R(0, 92, { jump: J(91) }),
    S([0, 20, 104], p => p.d > 109 && p.vy > 3), S([0, 20, 125], p => p.d > 131 && p.vy > 2), R(0, 147, { until: p => p.goal })],
  warehouse: [R(-3, 33, { slide: p => p.d > 9 }), R(0, 41), R(0, 55, { jump: J(41), until: p => p.d > 54 && p.g }), R(4, 64, { jump: J(63) }), S([0, 16, 76], p => p.d > 83 && p.vy > 5), R(0, 101, { until: p => p.d > 99 }), R(-3, 108.6), R(-4.6, 112, { jump: J(108) }), { look: [-6, null, 122], until: p => p.d > 120.5 }, { look: [2.5, null, 129], jump: wj, until: p => p.wall && p.x > 0 || p.d > 130 }, { look: [5, null, 140], until: p => p.d > 135 }, { look: [0, null, 146], jump: wj, until: p => p.y > 5 && p.vy > 15 }, R(0, 161, { until: p => p.goal })],
  shaft: [{ look: [10, null, -2], until: p => p.x > 9 && p.d > -3 }, { look: [10, null, 9], until: p => p.d > 7 }, { climb: [8, 12], until: p => p.y > 8.9 && p.x < 7.9 }, { look: [5, null, 8], until: p => p.g && p.y > 8.9 && p.x > 3.6 }, { look: [2, null, 7], until: p => p.y > 12 && p.vy > 10 }, { look: [-9, null, 4], until: p => p.g && p.y > 17.5 }, { look: [-6, null, 1], until: p => p.x > -6.8 }, S([1, 34, -3], p => p.y > 25 && p.x > 1, { reel: p => p.y < 27 }), { look: [9, null, -8], until: p => p.g && p.y > 23 }, { look: [9.4, null, -11.2], until: p => p.d < -10.9 || p.t > .8 }, { look: [5, null, -12.6], until: p => p.x < 5.6, jump: p => p.x < 6.6 }, { look: [-7, null, -12.8], until: p => p.x < -6.4 || p.g }, { look: [-9.5, null, -8.5], until: p => p.g && p.y > 24.9, jump: wj },
    S([-3, 41, -4], p => p.y > 36, { reel: true }), S([2, 57, -3], p => p.y > 51.5, { reel: true }), { look: [0, null, 9], until: p => p.goal, jump: p => p.t < .05 }],
  overtime: [R(0, 13), R(0, 44, { slide: true }), R(-4.4, 48), R(-4.6, 52, { jump: J(50.2) }), { look: [-7, null, 66], until: p => p.d > 64 }, { look: [0, null, 74], jump: wj, until: p => p.g }, R(0, 81, { jump: J(80.2) }), S([-3, 16, 93], p => p.d > 97 && p.vy > 3), S([4, 17, 110], p => p.d > 114 && p.vy > 3), S([-2, 16, 127], p => p.d > 132 && p.vy > 2), R(0, 160, { z: -1, until: p => p.g }), R(-3, 155.5), R(-4.6, 158, { jump: J(155) }), { look: [-6, null, 168], until: p => p.d > 166.5 }, { look: [2.4, null, 174], jump: wj, until: p => p.wall && p.x > 0 || p.d > 177 }, { look: [5, null, 180], until: p => p.d > 177.5 }, { look: [-4, null, 185], jump: wj, until: p => p.wall && p.x < 0 || p.d > 188 }, { look: [-6, null, 192], until: p => p.d > 190 }, { look: [0, null, 202], jump: wj, until: p => p.y > 4 && p.vy > 15 }, { look: [0, null, 215], until: p => p.g && p.d > 209 }, R(0, 226, { jump: J(225) }), S([0, 32, 243], p => p.d > 249 && p.vy > 3), S([0, 30, 259], p => p.d > 263 && p.vy > 0), R(0, 284, { until: p => p.goal })],
};
const out = [];
for (const [id, plan] of Object.entries(plans)) {
  if (only && only !== id) continue;
  const L = makers[id](), w = new World(L), P = new Player(w), s = L.start; P.spawn(new Vector3(s[0], s[1], -s[2]), L.yaw);
  const dt = 1 / 120; let t = 0, i = 0, pt = 0, dead = null, was = {}, top = 0, side = 1, prevJ = false;
  while (i < plan.length && !dead) {
    const f = plan[i], g = L.goal, st = { x: P.pos.x, y: P.pos.y, d: -P.pos.z, vy: P.vel.y, g: P.onGround, wall: !!P.wall, t: pt, goal: P.pos.distanceTo(new Vector3(g[0], g[1], g[2])) < 2 };
    if (f.until(st)) { if (verbose) console.log(id, 'phase', i, 'done t=' + t.toFixed(2), 'pos', st.x.toFixed(1), st.y.toFixed(1), st.d.toFixed(1), 'spd', P.speed.toFixed(1)); i++; pt = 0; continue; }
    let look = f.look; const zig = f.zig ? [-2, 2] : f.climb;
    if (zig) { if (P.wall) side = P.wall.n.x; const cx = side > 0 ? zig[1] : zig[0]; look = [cx + side * 3, null, f.zig ? 72 + (72 + P.pos.z) * .5 : f.climb ? 8 + (8 + P.pos.z) * .5 : 0]; if (f.climb && P.pos.y > 7.3 && side < 0) look = [4, null, 8]; if (P.wall && pt > .05) look = [P.pos.x + P.wall.n.x * 4, null, -P.pos.z ]; }
    const dx = look[0] - P.pos.x, dz = -look[2] - P.pos.z; P.yaw = Math.atan2(-dx, -dz); P.pitch = look[1] == null ? 0 : Math.atan2(look[1] - P.pos.y - P.eye, Math.hypot(dx, dz));
    const val = v => typeof v === 'function' ? !!v(st) : !!v; let j = zig ? P.onGround || !!P.wall : val(f.jump);
    if (P.onGround && zig && !P.wall && P.vel.y !== 0) j = true;
    P.step(dt, { x: 0, z: f.z ?? 1, jump: j, jumpP: j && !prevJ, slide: val(f.slide), fire: !!f.fire && pt > .02 && !(P.hook.state === 'idle' && P.fireHeld), reel: val(f.reel), canHook: true }); prevJ = j;
    for (const pad of L.pads) if (Math.hypot(P.pos.x - pad.pos[0], P.pos.z - pad.pos[2]) < 1.15 && Math.abs(P.pos.y - pad.pos[1]) < .5) { P.vel.set(...pad.v); P.onGround = false; P.noSnap = .2; }
    for (const l of L.lasers) if (!l.move && Math.abs(P.pos.z - l.a[2]) < .45 && P.pos.x > l.a[0] && P.pos.x < l.b[0] && l.a[1] > P.pos.y && l.a[1] < P.pos.y + P.height) dead = 'laser';
    t += dt; pt += dt; if (P.pos.y < L.killY) dead = 'fell'; if (pt > 9) dead = 'stuck';
  }
  out.push([id, !dead]); console.log((dead ? 'FAIL ' : 'PASS ') + id, dead ? `${dead} in phase ${i} at ${[P.pos.x, P.pos.y, -P.pos.z].map(n => n.toFixed(1))} vel ${P.vel.toArray().map(n => n.toFixed(1))}` : `finished in ${t.toFixed(2)}s`);
}
process.exit(out.every(o => o[1]) ? 0 : 1);
