// How a body carries what it holds: where the weight is, how it stands and runs with each weapon, what a shot, a stop, a turn or a wall does to all of it. Lengths are for a body 1.8 m tall.
import * as T from 'three'; import { spring } from './robot.js'; import { foot } from './gait.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, TAU = Math.PI * 2, damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), sm = u => { u = cl(u, 0, 1); return u * u * (3 - 2 * u); }, mix = (a, b, k) => a + (b - a) * k, SHX = .178, SHY = .315, FA = .30, REACH = .30;
const v1 = V(), v2 = V(), v3 = V(), q1 = new T.Quaternion(), q2 = new T.Quaternion(), e1 = new T.Euler(0, 0, 0, 'YXZ'), m1 = new T.Matrix4();
// up: standing ready to shoot. drop: bent knees, turn: how far the right shoulder goes back, lean: forward (-), head: [down, tilt to the sight], l and r: where the feet are [side, back, toes out]
// two: carried in both hands, in front of the chest [right, up, back, muzzle up, muzzle left, roll] standing and running. bend: how much the elbow keeps a thing in one hand up; tip: how far it is tipped up from the forearm
// m: weight, hot: seconds it stays up after a shot, kick: what a shot does to the body, left: the other hand, seen from the right one
const up = (drop, turn, lean, head, l, r) => ({ drop, turn, lean, head, l, r }), PISTOL = up(.060, -.20, -.10, [.03, -.05], [-.135, -.135, .12], [.150, .100, .45]), RIFLE = up(.080, -.46, -.15, [.06, -.17], [-.125, -.205, .08], [.150, .170, .75]);
export const ARMS = {
  gun: { m: .05, hot: 2.4, kick: .55, up: PISTOL, bend: .30, tip: [.30, .22], left: [-.060, -.070, .030] }, rev: { m: .10, hot: 2.4, kick: 1.15, up: PISTOL, bend: .35, tip: [.25, .26], left: [-.060, -.070, .030] },
  ak: { m: .30, hot: 2.0, kick: .34, up: RIFLE, two: [[.125, .110, -.225, -.62, .55, .10], [.150, .135, -.200, .60, .78, .30]], left: [-.010, -.005, -.215] },
  snipe: { m: .42, hot: 2.6, kick: 1.7, up: up(.095, -.54, -.12, [.08, -.21], [-.125, -.235, .08], [.160, .200, .85]), two: [[.145, .060, -.205, -.70, .50, .12], [.165, .110, -.185, .88, .62, .25]], left: [-.010, -.005, -.215] },
  plasma: { m: .48, hot: 2.2, kick: .85, up: up(.100, -.34, -.07, [.05, -.12], [-.150, -.190, .15], [.175, .150, .70]), two: [[.165, .020, -.190, -.24, .42, .05], [.170, .040, -.180, .26, .74, .18]], left: [-.010, -.005, -.215] },
  rip: { m: .44, hot: 2.2, kick: .75, up: up(.095, -.34, -.08, [.05, -.12], [-.150, -.185, .15], [.170, .150, .70]), two: [[.160, .020, -.200, -.24, .42, .05], [.168, .045, -.185, .26, .74, .18]], left: [-.010, -.005, -.200] },
  rail: { m: .60, hot: 2.4, kick: 1.9, up: up(.115, -.40, -.06, [.05, -.14], [-.155, -.225, .15], [.180, .185, .75]), two: [[.165, .000, -.185, -.20, .36, .03], [.170, .020, -.175, .16, .70, .14]], left: [-.010, -.005, -.215] },
  rpg: { m: .65, hot: 2.4, kick: 1.5, up: up(.110, -.30, .02, [.04, -.14], [-.165, -.200, .15], [.185, .190, .70]), two: [[.205, .285, -.120, .40, .10, .0], [.205, .285, -.110, .26, .16, .0]], left: [-.015, -.050, -.150] },
  grapple: { m: .16, hot: 1.4, kick: .4, up: up(.055, -.22, -.08, [.02, -.04], [-.135, -.130, .12], [.150, .095, .45]), bend: .85, tip: [.15, -.10], left: [-.110, .010, -.220] }, portal: { m: .22, hot: 1.6, kick: .6, up: up(.060, -.22, -.06, [.02, -.05], [-.140, -.135, .12], [.155, .110, .45]), bend: .95, tip: [.12, -.20], left: [-.110, .010, -.220] },
  sword: { m: .14, hot: 1.8, kick: .3, up: up(.105, .34, -.13, [.05, .04], [-.170, .130, .60], [.150, -.190, .10]), bend: .20, tip: [0, 0] }, staff: { m: .16, hot: 1.6, kick: .3, up: up(.070, -.12, -.05, [.02, -.03], [-.150, -.150, .15], [.150, .110, .45]), bend: .20, tip: [0, 0] }, boogie: { m: 0, hot: 1.6, kick: .2, up: up(.060, 0, -.08, [.02, 0], [-.150, -.030, .25], [.150, .030, .25]), bend: .1, tip: [0, 0] }, plan: { m: 0, hot: 1.6, kick: .2, up: up(.060, 0, -.08, [.02, 0], [-.150, -.030, .25], [.150, .030, .25]), bend: .1, tip: [0, 0] }
};
const NO = { m: 0, hot: 0, kick: 0, up: up(0, 0, 0, [0, 0], [-.12, -.03, .25], [.12, .03, .25]), bend: 0, tip: [0, 0] }, REST = { on: [.088, .015, .14], off: [.185, -.140, .50], mid: [.120, 0, .26] };
export const Bearing = {
  settle() { Object.assign(this, { hot: 1.2, rd: 1, drawT: 9, wasItem: undefined, wt: { s: Math.random() < .5 ? -1 : 1, n: 1 + Math.random() * 3, x: [0, 0] }, kb: [0, 0], kbs: 1, big: 9, breath: Math.random() * 6, puff: 0, tl: [0, 0], tp: [0, 0], wy: [0, 0], hangP: [0, 0], hangR: [0, 0], wp: null, ww: 0, wn: this.wn || null, ft: null, cling: 0 }); },
  // bring it up at once: a shot leaves the barrel in this very moment
  raise() { this.hot = 0; if (this.state !== 'live' || this.rd > .9 || this.still > 0) return; const was = this.rd; this.rd = 1; this.pose(0); this.rd = Math.max(was, .45); },
  jolt() { const A = ARMS[this.item] || NO; this.hot = 0; this.kb[1] += A.kick * 9; this.kbs = Math.random() < .5 ? -1 : 1; if (A.kick > 1.4) this.big = 0; },
  bearing(dt, q) {
    const { sp, s, back, r, rl2, air, sl, du, Y, Sd, uL, calm } = q, o = this.item, A = ARMS[o] || NO, U = A.up, t = this.t || 0, wn = this.wall ? this.wn : null, cy = Math.cos(this.yaw), sy = Math.sin(this.yaw), S = this.swayO || [0, 0, 0, 0, 0], load = A.m + (this.armed ? .45 : 0);
    // ── up, or carried
    this.hot += dt; this.drawT += dt; this.big += dt; if (o !== this.wasItem) { if (this.wasItem !== undefined) { this.drawT = 0; this.hot = Math.max(A.hot - 1.1, 0); } this.wasItem = o; } if (this.trig) this.hot = 0;
    const wantUp = A.hot && (this.hot < A.hot || this.focus || this.reloading || this.hook || this.slide || wn || this.climb || this.duck || this.wz?.pen); this.rd = damp(this.rd, wantUp ? 1 : 0, wantUp ? 24 : 5, dt); const rd = sm(this.rd), K = this.K = { load, rd };
    // ── against a wall: n points away from it, seen from the body
    this.ww = damp(this.ww, wn ? 1 : 0, wn ? 15 : 11, dt); if (wn) this.wp = (this.wp || V()).copy(wn).setY(0).normalize(); const ww = this.wp ? this.ww : 0, n = this.wp || V(0, 0, 1), nx = n.x * cy - n.z * sy, nz = n.x * sy + n.z * cy; let dx = s, dz = -q.f; { const k = dx * nx + dz * nz; dx -= k * nx; dz -= k * nz; } const vh = Math.hypot(dx, dz); if (vh > .01) { dx /= vh; dz /= vh; } this.cling = damp(this.cling, 1 - sm((vh - 3) / 3.5), 10, dt); const cg = this.cling, tilt = ww * (.40 - .17 * cg); let tx = -nz, tz = nx; if (Math.abs(tx) > .35 ? tx < 0 : tz > 0) { tx = -tx; tz = -tz; }
    K.wall = { w: ww, nx, nz, tx, tz, dx, dz, cg, n };
    // ── whose leg carries the weight
    const st = (1 - rl2) * (1 - air) * (1 - sl) * calm * (1 - ww) * (1 - .6 * du), W = this.wt; if ((W.n -= dt) < 0) { W.s = W.s && Math.random() < .2 ? 0 : W.s ? -W.s : Math.random() < .5 ? -1 : 1; W.n = 2.6 + Math.random() * 4.6; } const X = spring(W.x, W.s * (1 - .66 * rd), 15, 6.6, dt), aX = Math.abs(X);
    const sore = cl((this.hurt?.n || 0) / 6, 0, 1); /* wounded: out of breath */ this.puff = damp(this.puff, Math.max(r > .75 ? 1 : 0, sore), r > .75 || sore > this.puff ? .35 + sore : .16, dt); this.breath += dt * (1.7 + 2.6 * this.puff); const br = Math.sin(this.breath) * (1 + 1.6 * this.puff) * (1 - .7 * r);
    // ── what a shot does
    const kb = dt > 0 ? spring(this.kb, 0, 230, 17, dt) : this.kb[0], step = A.kick > 1.4 ? sm(this.big / .10) * (1 - sm((this.big - .55) / .4)) : 0, dr = 1 - sm(this.drawT / .34);
    // ── every step
    const m = uL - Sd.down / 2, c2 = Math.cos(2 * TAU * m), c1 = Math.cos(TAU * m), run = rl2 * (1 - ww) * (1 - sl), q8 = Sd.q;
    K.px = X * .070 * st; K.pr = X * .115 * st; K.pz = kb * .10 + step * .05 * st - U.lean * .10 * rd * st;
    K.drop = st * (.014 + .020 * aX + (U.drop + .02 * load) * rd + .008 * br * .5 + .007 * Math.sin(t * 5.1) * rd) + run * (load * (.030 + .020 * c2) + U.drop * .35 * rd + (back < 0 ? .035 : 0)) + S[3] * (1 - sl) * (1 - air) + kb * .10 + step * .05 + dr * .035 + ww * (.05 + .17 * cg);
    K.pp = kb * .16 + (back < 0 ? .05 * run : 0) - load * .035 * run; const turn = U.turn * rd * (1 - .40 * rl2) * (1 - .4 * air) * (1 - sl * .5) * (1 - ww * .6) * calm; K.hy = turn * .45 * (1 - run);
    K.cp = .024 * br + (U.lean * (1 - .5 * run) * rd - .02 * aX * (1 - rd)) * calm * (1 - sl) * (1 - ww * .5) - run * (.050 * q8 * c2 + .070 * load + .05 * q8) + kb * .62 + ww * .10 * cg - this.w.reload * .13 - dr * .10;
    K.cy = turn - K.hy - kb * .34 - kb * .16 * this.kbs + dr * -.24 + this.w.reload * .12; K.cr = -X * .205 * st + run * .035 * c1 * load + kb * .10 * this.kbs; K.shrug = .010 * br + kb * .04;
    K.hp = -K.cp * .72 - K.pp * .6 + (-U.head[0]) * rd - this.w.reload * .26 * (1 - .4 * r) - .04 * (1 - rd) * st * aX - ww * cg * .10; K.hh = -turn * .96 + kb * .22; K.hr = X * .080 * st + U.head[1] * rd * calm + run * .02 * c1; K.arm = X * .07 * st;
    K.mp = tilt * nz; K.mr = -tilt * nx - cl(s, -9, 9) * .015 * r * (1 - ww) + (sl > .01 ? sl * cl(-S[1] * 1.6, -.2, .2) + sl * .012 * Math.sin(t * 23) : 0) + ww * cg * .010 * Math.sin(t * 41);
    // ── a barrel is slower than the eyes: it comes after, and swings past a little
    if (dt > 0) { const slow = .6 + load * 1.3, calmer = 1 - .72 * rd; spring(this.tl, cl(-(S[4] || 0) * .050 * slow, -.42, .42) * calmer, 170 - 70 * load, 15, dt); const pr = cl((this.pitch - (this.pitch0 ?? this.pitch)) / dt, -8, 8); this.pitch0 = this.pitch; spring(this.tp, cl(-pr * .045 * slow, -.3, .3) * calmer, 170 - 70 * load, 15, dt); spring(this.wy, cl(-(S[5] || 0) * .0010, -.10, .10) - run * (.012 + .016 * load) * c2, 190, 15, dt); spring(this.hangP, cl(-this.vel.y * .014, -.2, .2) + run * .07 * c2 + cl(S[0], -.25, .25) * .8, 120, 8, dt); spring(this.hangR, run * .075 * c1 + cl(S[1] * 1.3, -.25, .25) - X * .05 * st - ww * nx * .12 + ww * cg * .03 * Math.sin(t * 19), 95, 7, dt); }
    this.stand(dt, A, rd, du, st, step); return K;
  },
  // two feet that stay where they are until there is a reason to move, then step
  stand(dt, A, rd, du, st, step) {
    const W = this.wt, goal = i => { const g = i ? -1 : 1, U = A.up[i ? 'l' : 'r']; if (rd > .5) return [U[0], U[1] + (i ? 0 : step > .5 ? .13 : 0), U[2]]; const R = W.s === 0 ? REST.mid : W.s === g ? REST.on : REST.off; return [g * R[0], R[1] + (W.s ? 0 : -g * -.03), R[2]]; };
    this.ft ||= [0, 1].map(i => ({ p: goal(i), a: goal(i), b: goal(i), k: 1 })); const busy = this.ft.some(f => f.k < 1); let moved = busy; this.ft.forEach((f, i) => { const G = goal(i); if (st < .35) { const g = i ? -1 : 1, N = [g * .112, g * -.02, .16]; f.p = f.p.map((x, j) => damp(x, N[j], 11, dt)); f.a = f.b = f.p; f.k = 1; f.up = damp(f.up || 0, 0, 16, dt); return; } if (f.k >= 1 && !moved && Math.hypot(G[0] - f.p[0], G[1] - f.p[1]) > .03) { f.a = f.p; f.b = G; f.k = 0; moved = true; } if (f.k < 1) { f.k = Math.min(1, f.k + dt / (rd > .5 ? .17 : .30)); const u = sm(f.k); f.p = f.a.map((x, j) => mix(x, f.b[j], u)); f.up = Math.sin(f.k * Math.PI) * (rd > .5 ? .035 : .050); } else f.up = 0; });
  },
  // where a foot stands on a wall, and which way its knee goes: seen from the body
  wallFoot(g, uL, Sd) {
    const { nx, nz, tx, tz, dx, dz, cg } = this.K.wall, d = REACH - .055, F = foot(uL + (g < 0 ? 0 : .5), Sd), a = g, jig = .010 * Math.sin((this.t || 0) * 37 + g * 2) * cg, run = [-nx * d + dx * F[0] + nx * F[1] * .7, .04 + F[1] * .75, -nz * d + dz * F[0] + nz * F[1] * .7], hold = [-nx * d + tx * a * (.12 + .10 * Math.abs(nx)), (a > 0 ? .40 : .05) + jig, -nz * d + tz * a * (.12 + .10 * Math.abs(nx))], front = Math.abs(nz);
    return { f: run.map((x, i) => mix(x, hold[i], cg)), pole: V(g * (.16 + .95 * front) + nx * .35, .15 + .55 * cg, -1 * (1 - front) + nz * .35), toe: mix(F[2] * (1 - front), -1.15 * Math.max(0, nz) + .5 * Math.max(0, -nz), Math.max(cg, front)) };
  },
  // a hand flat on the wall, dragged along
  wallHand(g, size) { const { n, cg, dx, dz, tx, tz } = this.K.wall, S = v1.set(g * SHX, SHY, 0).applyMatrix4(this.m.DChest).clone(), d = v2.copy(S).sub(this.pos).dot(n) + (REACH - .035) * size; S.addScaledVector(n, -d); S.y += (.02 + .24 * cg) * size; v3.set(tx * g * .10 * Math.abs(this.K.wall.nz) - dx * .10 * (1 - cg), 0, tz * .06 - dz * .10 * (1 - cg)).multiplyScalar(size).applyQuaternion(this.body); return S.add(v3); },
  // the staff when it is only carried: planted beside you, a walking stick on the way, held low and level at a run. Gives where it is held, which way it points and how much of the arm that takes
  crook(size, r, uL, Sd) {
    const k = sm((r - .34) / .22), F = foot(uL, Sd), rl2 = Math.min(1, (this.rl2 || 0) * 1.0) * (1 - k), flat = q2.setFromAxisAngle(v1.set(0, 1, 0), this.yaw).clone(), X = this.wt.x[0], tip = V(.34, F[1] * .8 * rl2, -.20 - F[0] * 1.15 * rl2), top = V(.285 + X * .02, .955 + F[1] * .15 * rl2, -.235 - F[0] * .30 * rl2), y = top.clone().sub(tip).normalize(), slide = .955 - .72, W = p => p.multiplyScalar(size).applyQuaternion(this.body).add(this.pos);
    const stand = flat.clone().multiply(q1.setFromUnitVectors(v1.set(0, 1, 0), y)), M = this.m.FR, run = flat.clone().multiply(q1.setFromEuler(e1.set(-1.30 + .10 * Math.sin(this.ph) + this.wy[0], .10, 0))), wrist = V(0, -FA, 0).applyMatrix4(M); return { p: W(top).lerp(wrist, k), q: stand.slerp(run, k), slide: mix(slide, .10, k), arm: 1 - k };
  },
  // the weapon hand. aimed: where it would be while aiming, this.aq: which way the barrel looks then; both are changed to what it really is
  heft(o, aimed, size, r) {
    const A = ARMS[o] || NO, K = this.K, rd = K.rd, dr = 1 - sm(this.drawT / .30), q = this.aq; q.multiply(q1.setFromEuler(e1.set(this.tp[0] - dr * .9 * rd, this.tl[0], this.tl[0] * -.35))); aimed.add(v1.set(0, this.wy[0] * .55 - dr * .30, this.kb[0] * .12).multiplyScalar(size).applyQuaternion(this.body));
    if (rd > .998) return this.arm(1, aimed, 1);
    if (A.two) { const [a, b] = A.two, k = sm((r - .25) / .5), c = a.map((x, i) => mix(x, b[i], k)), u = (this.ph || 0), sw = Math.sin(u) * k, p = v1.set(c[0] + .014 * sw, c[1] + this.wy[0] - dr * .22 + K.shrug, c[2] + this.kb[0] * .1).applyMatrix4(this.m.DChest).clone(); q2.setFromRotationMatrix(m1.extractRotation(this.m.DChest)).multiply(q1.setFromEuler(e1.set(c[3] + this.tp[0] + this.wy[0] * 1.6 - dr * .5, c[4] + this.tl[0] + .07 * sw, c[5] + .06 * sw))); this.aq = q2.clone().slerp(q, rd); return this.arm(1, p.lerp(aimed, rd), 1); }
    this.arm(1, aimed, rd); const M = this.m.FR; q2.setFromRotationMatrix(m1.extractRotation(M)).multiply(q1.setFromAxisAngle(v1.set(1, 0, 0), -Math.PI / 2 + mix(A.tip[0], A.tip[1], r) + this.wy[0] * 1.5)); this.aq = q2.clone().slerp(q, rd); return V(0, -FA, 0).applyMatrix4(M);
  }
};
