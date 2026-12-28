// The guns of Free For All: what they do, not how they look. Our own guns and our own numbers. Lengths here are real metres (the world is BIG times larger), times are seconds, angles are degrees.
// A bullet does the same damage wherever it lands on the body, a head shot a little more, and less from far away. Nobody at full health dies of one bullet, except of a sniper rifle (deadly).
import { BIG } from './size.js';
export const HEALTH = 100, MEND = { wait: 5, rate: 45 }; // comes back by itself after a while without a hit
// near..far: damage up to these distances. rpm: rounds a minute. hip: spread half-angle [standing still, at most]; crouching and lying make it smaller. kick: [up, side] a shot in degrees. It adds up while you keep firing and stays until you pull it down or let go. pull: which way the gun likes to wander, [how fast it changes its mind, where it starts, lean to one side]; back: how fast the sight comes back afterwards
const RIFLE = { slot: 'main', auto: true, mag: 30, head: 1.2, dmg: [[22, 34], [45, 27], [999, 22]], rpm: 580, hip: [2.6, 6.2], grow: .55, settle: 3.6, ads: .25, out: .25, raise: .55, zoom: 1.35, speed: 700, kick: [.52, .26], pull: [.62, .4, .25], back: 9, tac: 2.05, dry: 2.75, walk: .95, aimwalk: .42, sway: .20 };
const PISTOL = { slot: 'side', mag: 14, head: 1.35, dmg: [[14, 36], [28, 27], [999, 20]], rpm: 420, hip: [2.2, 4.8], grow: .5, settle: 4.6, ads: .15, out: .18, raise: .34, zoom: 1.18, speed: 420, kick: [1.05, .34], pull: [1.3, 0, .1], back: 11, tac: 1.45, dry: 1.85, walk: 1, aimwalk: .8, sway: .26 };
// long: the big scope takes the whole screen, dark round it. cycle: the bolt has to be worked after every shot. legs: what is left of the damage down there
const LONG = { slot: 'main', kind: 'sniper', auto: false, deadly: true, long: true, head: 1.6, legs: .55, hip: [6.5, 11], grow: .8, settle: 2.4, ads: .40, out: .36, raise: .80, zoom: 5, speed: 880, sway: .30, walk: .91, aimwalk: .36 };
export const ARMS = {
  tarn: { ...RIFLE, name: 'Tarn 39', kind: 'rifle', say: 'The steady one. Little kick, good at every distance.' },
  kesh: { ...RIFLE, name: 'Kesh Longarm', kind: 'rifle', say: 'Slow and heavy. Three rounds do it, even across the square.', dmg: [[40, 40], [60, 34], [999, 28]], rpm: 455, mag: 25, hip: [3.2, 7], ads: .30, out: .30, kick: [.92, .34], pull: [.48, 2.6, -.35], back: 7.5, tac: 2.3, dry: 3.0, walk: .92, speed: 760, head: 1.15 },
  varg: { ...RIFLE, name: 'Varg Stub', kind: 'rifle', say: 'Short barrel, fast. For rooms and corners.', dmg: [[12, 30], [22, 23], [999, 14]], rpm: 910, mag: 34, hip: [1.9, 4.6], ads: .20, out: .20, kick: [.42, .32], pull: [.85, 1.2, .1], back: 9.5, tac: 1.8, dry: 2.4, walk: 1, aimwalk: .7, speed: 560, head: 1.1 },
  skarn: { ...LONG, name: 'Skarn 90', say: 'One round, one man, if it lands above the belt. Work the bolt, find the next.', dmg: [[62, 150], [999, 98]], rpm: 300, mag: 5, cycle: 1.02, kick: [2.6, .5], pull: [1, 0, .2], back: 5, tac: 2.75, dry: 3.75 },
  cairn: { ...LONG, name: 'Cairn', say: 'As fast as you can hold it down again. Two in the body or one in the head.', dmg: [[48, 72], [999, 60]], head: 1.45, legs: .8, rpm: 215, mag: 10, hip: [5.6, 9.5], ads: .36, out: .32, raise: .72, zoom: 4.5, speed: 800, kick: [2.05, .62], pull: [.9, 1.1, .2], back: 6, tac: 2.35, dry: 3.05, walk: .93, aimwalk: .42 },
  moth: { ...PISTOL, name: 'Moth', kind: 'pistol', say: 'One round a pull, as fast as you can pull.' },
  trill: { ...PISTOL, name: 'Trill', kind: 'pistol', say: 'Three rounds a pull, then a short breath.', burst: 3, gap: .062, rest: .27, mag: 18, dmg: [[9, 35], [22, 25], [999, 18]], head: 1.1, kick: [.78, .30], pull: [1.1, .5, .3] },
  hornet: { ...PISTOL, name: 'Hornet', kind: 'pistol', say: 'Hold it down. Empty before you know it.', auto: true, rpm: 760, mag: 20, dmg: [[9, 28], [18, 21], [999, 15]], head: 1.1, kick: [.62, .42], pull: [.7, 3.4, .35], hip: [2.4, 5.6] },
  judge: { ...PISTOL, name: 'Old Verdict', kind: 'revolver', say: 'Six rounds. Two are enough up close.', mag: 6, rpm: 190, dmg: [[11, 55], [26, 42], [999, 30]], head: 1.4, hip: [3, 5.4], ads: .20, raise: .42, kick: [3.1, .6], back: 6.5, tac: 2.5, dry: 2.5, speed: 460, zoom: 1.25 },
  ripsaw: { ...RIFLE, name: 'Ripsaw', kind: 'saw', say: 'Blades that fly and stick. Two hits.', auto: false, mag: 6, rpm: 120, dmg: [[999, 65]], head: 1.2, hip: [1.6, 3.4], ads: .32, out: .35, raise: .75, speed: 62, drop: 5, kick: [1.5, .4], back: 6, tac: 2.6, dry: 2.6, walk: .88, aimwalk: .4, zoom: 1.2 },
  cinder: { ...RIFLE, name: 'Cinder', kind: 'rocket', say: 'A straight hit is the end of anybody without a blast vest.', slot: 'side', auto: false, mag: 1, rpm: 60, dmg: [[999, 150]], head: 1, blast: { r: 5.2, max: 95, min: 20 }, hip: [2.4, 5], ads: .42, out: .40, raise: .85, speed: 48, kick: [3.2, .6], back: 5, tac: 2.9, dry: 2.9, walk: .86, aimwalk: .4, zoom: 1.3 },
  bat: { slot: 'hand', kind: 'melee', name: 'Slugger', say: 'One good swing, if you get that close.', dmg: 100, reach: 2.0, swing: .62, hit: .17, raise: .40, walk: 1.02 },
  kunai: { slot: 'hand', kind: 'melee', name: 'Kunai', say: 'Two quick cuts. From behind one will do.', dmg: 60, behind: 100, reach: 1.7, swing: .34, hit: .10, raise: .28, walk: 1.04 },
};
export const FRAG = { fuse: 3.5, r: 6, max: 160, min: 45, throw: 17, count: 1 };
export const VEST = .4; // what gets through a blast vest
// Every attachment gives something and takes something. m = multiply, a = add
export const PARTS = {
  dot: { spot: 'sight', name: 'Dot sight', good: 'A clear red dot', m: { ads: 1.04 }, zoom: 1.4 }, holo: { spot: 'sight', name: 'Frame sight', good: 'A wide ring to look through', m: { ads: 1.06 }, zoom: 1.45 }, scope: { spot: 'sight', name: 'Three-power scope', good: 'Sees far', bad: 'Slow to aim', only: ['rifle', 'saw', 'marks'], m: { ads: 1.22, sway: 1.3 }, zoom: 3 },
  hush: { spot: 'muzzle', name: 'Silencer', good: 'Shots stay off the minimap', bad: 'Shorter range', not: ['revolver', 'saw', 'rocket'], quiet: true, m: { range: .80 } }, brake: { spot: 'muzzle', name: 'Brake', good: 'Kicks up less', bad: 'Kicks sideways more', not: ['saw', 'rocket'], m: { kickUp: .78, kickSide: 1.12 } }, long: { spot: 'muzzle', name: 'Long barrel', good: 'Reaches further', bad: 'Slower to aim', not: ['saw', 'rocket'], m: { range: 1.18, ads: 1.10 } },
  grip: { spot: 'under', name: 'Fore grip', good: 'Steadier when aiming', bad: 'Slower out of a sprint', only: ['rifle', 'marks'], m: { kickUp: .84, kickSide: .80, out: 1.12 } }, laser: { spot: 'under', name: 'Laser', good: 'Tighter from the hip', bad: 'Others see the beam', beam: true, m: { hip: .66 } },
  quick: { spot: 'mag', name: 'Quick magazine', good: 'Much faster reload', bad: 'Slower to swap guns', not: ['revolver', 'rocket', 'saw'], m: { reload: .66, raise: 1.12 } }, big: { spot: 'mag', name: 'Big magazine', good: 'A third more rounds', bad: 'Slower reload', not: ['revolver', 'rocket'], m: { mag: 1.34, reload: 1.14 } },
  stock: { spot: 'stock', name: 'Light stock', good: 'Move faster while aiming', bad: 'Sways more', only: ['rifle', 'sniper', 'marks'], m: { aimwalk: 1.45, sway: 1.35 } }, pad: { spot: 'stock', name: 'Heavy stock', good: 'The sight comes back sooner', bad: 'You walk a little slower', only: ['rifle', 'sniper', 'marks'], m: { back: 1.3, walk: .97 } },
};
export const MOST = 3; // attachments on one gun
export const fits = (id, part) => { const g = ARMS[id], p = PARTS[part]; return !!g && !!p && g.kind !== 'melee' && (!p.only || p.only.includes(g.kind)) && !(p.not || []).includes(g.kind); };
export const clean = (id, parts = []) => { const used = new Set(), out = []; for (const p of parts) if (fits(id, p) && !used.has(PARTS[p].spot) && out.length < MOST) { used.add(PARTS[p].spot); out.push(p); } return out; };
export function made(id, parts = []) { // a gun with its attachments worked in
  const g = structuredClone(ARMS[id]); g.id = id; g.parts = clean(id, parts); if (g.kind === 'melee') return g; g.kick = [...g.kick]; const m = {}; for (const p of g.parts) { const P = PARTS[p]; for (const k in P.m) m[k] = (m[k] || 1) * P.m[k]; if (P.zoom) { g.zoom = P.zoom; if (g.long) { g.long = false; m.ads = (m.ads || 1) * .84; m.sway = (m.sway || 1) * .5; } } /* a small sight instead of the big scope: quicker, but nothing gets closer */ if (P.quiet) g.quiet = true; if (P.beam) g.beam = true; }
  for (const k of ['ads', 'out', 'raise', 'walk', 'aimwalk', 'sway', 'back']) g[k] *= m[k] || 1; g.aimwalk = Math.min(g.aimwalk, .92); g.kick[0] *= m.kickUp || 1; g.kick[1] *= m.kickSide || 1; g.hip = g.hip.map(v => v * (m.hip || 1)); g.mag = Math.round(g.mag * (m.mag || 1)); g.tac *= m.reload || 1; g.dry *= m.reload || 1; g.dmg = g.dmg.map(([r, d]) => [r > 900 ? r : r * (m.range || 1), d]); g.wait = 60 / g.rpm; return g;
}
export function hurt(g, metres, zone = 'body', near = 1) { // damage of one round; metres are real ones
  const d = g.dmg.find(q => metres <= q[0])[1], v = Math.round(d * (zone === 'head' ? g.head : zone === 'legs' ? g.legs || 1 : 1)); return g.kind === 'rocket' || g.deadly ? v : Math.min(v, HEALTH - 1); }
export const blast = (B, metres, vest) => metres > B.r ? 0 : Math.round((B.max + (B.min - B.max) * Math.max(0, metres - .6) / (B.r - .6)) * (vest ? VEST : 1));
export const shots = (g, metres, zone) => Math.ceil(HEALTH / hurt(g, metres, zone));
export function ttk(g, metres, zone) { const n = shots(g, metres, zone); if (!g.burst) return (n - 1) * (g.cycle ? g.cycle + .1 : g.wait); let t = 0; for (let i = 1; i < n; i++) t += i % g.burst ? g.gap : g.rest; return t; }
// One gun in the hands. update() is told what the body does and calls emit(what, info) for every sound, shot and movement of the hands.
export class Arm {
  constructor(id, parts, emit, rnd = Math.random) { this.open = false; this.g = made(id, parts); this.emit = emit; this.rnd = rnd; this.mag = this.g.mag || 0; this.reset(); }
  reset() { this.up = 0; this.aim = 0; this.bloom = 0; this.cd = 0; this.left = 0; this.re = null; this.cy = null; this.sw = null; this.lag = 0; this.was = false; this.want = 0; this.kx = this.ky = 0; this.vx = this.vy = 0; this.row = 0; this.run = 0; this.since = 9; this.moving = 0; this.low = 0; }
  get ready() { return this.up >= 1 && !this.re && !this.cy && !this.open && this.lag <= 0; }
  get gun() { return this.g.kind !== 'melee'; }
  get spread() { // half-angle in degrees. Aimed shots go where the sight points
    if (!this.gun) return 0; const g = this.g, [a, b] = g.hip, s = this.low === 2 ? .62 : this.low === 1 ? .82 : 1, h = (a + (b - a) * Math.min(1, this.bloom + this.moving * .45 + (this.air ? .8 : 0))) * s, k = this.aim; return h * (1 - k) ** 1.6 + (this.air ? .8 * k : 0); }
  get hold() { const g = this.g; return g.auto ? g.wait + .06 : Math.min(.15, (g.wait || .1) * .7); } // so long after a shot the climb stays where it is
  // the mouse moved, in degrees (right, up): what goes against the climb eats it first. The rest is for the view
  steer(x, y) { const eat = (k, v) => { const c = this[k]; if (c * v >= 0) return v; const e = Math.min(Math.abs(c), Math.abs(v)) * Math.sign(v); this[k] += e; return v - e; }; return [eat('kx', x), eat('ky', y)]; }
  reload() { const g = this.g; if (this.cy) { this.wantR = this.cy; return false; } if (!this.gun || this.re || this.mag >= g.mag || this.up < 1) return false; const dry = this.mag === 0; this.re = { t: 0, dry, d: dry ? g.dry : g.tac, in: (dry ? g.dry : g.tac) * (dry ? .58 : .74), did: false, n: 0 }; this.left = 0; if (g.kind === 'revolver') Object.assign(this.re, { n0: g.mag - this.mag, first: .80, one: .25, end: .65, d: .80 + .25 * (g.mag - this.mag - 1) + .65, in: .80 }); this.emit('reload', this.re); return true; }
  stop() { if (this.re) { this.re = null; this.emit('reloadStop'); } }
  update(dt, o) { // o: fire, ads, sprint, move 0..1, air, low 0 standing 1 crouching 2 lying
    const g = this.g, press = o.fire && !this.was; this.was = o.fire; this.air = o.air; this.low = o.low | 0; this.moving += ((o.move || 0) - this.moving) * Math.min(1, dt * 10); if (this.up < 1) { this.up = Math.min(1, this.up + dt / g.raise); if (this.up < 1) { this.settle(dt); return; } }
    this.want -= dt; if (press) this.want = Math.max(.16, Math.min(this.lag, .45) + .06); /* a click at the end of a sprint counts */ this.since += dt; if (this.cd > 0) this.cd -= dt;
    if (o.sprint && !this.re?.keep) { this.lag = g.out || .15; this.run = 1; } else { this.lag -= dt; this.run = Math.max(0, Math.min(this.run, this.lag / (g.out || .15))); }
    if (!this.gun) { this.swing(dt, press); return; }
    if (this.open && !this.cy && !this.re && this.since > .20) { this.cy = { t: 0, d: g.cycle }; this.emit('cycle', this.cy); } if (this.cy && (this.cy.t += dt) >= this.cy.d) { const r = this.wantR === this.cy; this.cy = this.wantR = null; this.open = false; if (r) this.reload(); } // the bolt, also after changing guns in between
    const aiming = o.ads && !o.sprint && !this.re && this.lag < .06 && (!this.cy || this.cy.t > this.cy.d * .84); this.aim = Math.max(0, Math.min(1, this.aim + (aiming ? dt : -dt * (this.cy ? 2.4 : 1.25)) / g.ads));
    this.bloom = Math.max(0, this.bloom - dt * (this.since > this.g.wait * 1.3 ? g.settle : 0));
    if (this.re) { const r = this.re, b = r.t; r.t += dt; if (g.kind === 'revolver') { if (r.t >= r.in && this.mag < g.mag) { this.mag++; r.in += r.one; this.emit('round', this.mag); if (press || this.want > 0) { r.d = r.t + .35; r.in = 1e9; } } } else if (!r.did && r.t >= r.in) { r.did = true; this.mag = g.mag; this.emit('loaded'); } if (r.t >= r.d) { this.re = null; this.emit('reloadEnd'); } else if (press && this.mag > 0 && !r.did && g.kind !== 'revolver' && b > .1) this.stop(); }
    this.settle(dt); if (this.re || this.open || this.lag > 0) return;
    if (this.left > 0 && this.cd <= 0) { this.shoot(); this.left--; this.cd += this.left ? g.gap : g.rest; return; }
    const go = g.auto ? o.fire || this.want > 0 : this.want > 0; if (!go) { if (this.cd < 0) this.cd = 0; return; } if (this.cd > 0) return;
    if (this.mag <= 0) { this.emit('dry'); this.want = 0; this.reload(); return; }
    this.want = 0; let guard = 0; do { this.shoot(); this.cd += g.burst ? g.gap : g.wait; if (g.burst) this.left = Math.min(g.burst - 1, this.mag); } while (g.auto && this.cd <= 0 && this.mag > 0 && guard++ < 4); // keeps its rhythm at any frame rate
  }
  shoot() { if (this.mag <= 0) { this.left = 0; return; } const g = this.g, a = this.spread * Math.PI / 180, r = Math.sqrt(this.rnd()) * a, w = this.rnd() * Math.PI * 2; this.mag--; this.since = 0; if (g.cycle && this.mag > 0) this.open = true; const k = this.aim > .5 ? 1 : .72; // from the hip the gun jumps, the view less
    const n = this.row++, [pf, p0, pl] = g.pull || [1, 0, 0], up = n < 1 ? .85 : n < 8 ? 1.12 : Math.max(.66, 1.12 - (n - 8) * .05), side = pl * Math.min(1, n / 4) + Math.sin(p0 + n * pf) * .75 + (this.rnd() * 2 - 1) * .40; // the first rounds climb hardest, then you have it
    this.vy += g.kick[0] * up * (.92 + .16 * this.rnd()) * k * 26; this.vx += g.kick[1] * side * k * 26; this.bloom = Math.min(1, this.bloom + g.grow * (g.auto ? .42 : .8)); this.emit('shot', { dx: Math.cos(w) * r, dy: Math.sin(w) * r, last: this.mag === 0, aim: this.aim }); }
  settle(dt) { for (let i = 0; i < 2; i++) { const h = dt / 2, c = this.g.back || 9; this.kx += this.vx * h; this.ky += this.vy * h; const d = Math.exp(-26 * h); this.vx *= d; this.vy *= d; if (this.since > this.hold) { const e = Math.exp(-c * h * .6); this.kx *= e; this.ky *= e; } } if (this.since > this.hold + .12) this.row = 0; } // degrees the view is pushed away from where the mouse points
  swing(dt, press) { const g = this.g; if (this.sw) { const s = this.sw; s.t += dt; if (!s.hit && s.t >= g.hit) { s.hit = true; this.emit('strike', s); } if (s.t >= g.swing) this.sw = null; return; } if (this.want > 0 && this.lag <= 0) { this.want = 0; this.side = !this.side; this.sw = { t: 0, side: this.side }; this.emit('swing', this.sw); } }
}
export const world = m => m * BIG; // real metres into metres of the game
