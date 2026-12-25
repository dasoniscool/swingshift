// Level data. x = sideways, y = up, d = distance from the start (d grows forward, i.e. world z = -d). Units: metres.
class Level {
  constructor(id, name, o) {
    Object.assign(this, { id, name, boxes: [], lights: [], anchors: [], pads: [], lasers: [], checks: [], targets: [], signs: [], props: [], goal: null, start: [0, 0, 0], yaw: 0, killY: -9, fog: [0x26323f, .0085], medals: [30, 45, 70] }, o);
  }
  b(x0, x1, y0, y1, d0, d1, c = 'wall', o = {}) { const b = { pos: [(x0 + x1) / 2, (y0 + y1) / 2, -(d0 + d1) / 2], size: [x1 - x0, y1 - y0, d1 - d0], c, ...o }; this.boxes.push(b); return b; }
  cube(x, y, d, s, c = 'blue', ry = 0) { this.boxes.push({ pos: [x, y + s / 2, -d], size: [s, s, s], c, rot: ry ? [0, ry, 0] : null }); }
  ramp(x0, x1, d0, y0, d1, y1, c = 'floor', t = 1.5) {
    const a = Math.atan2(y1 - y0, d1 - d0), L = Math.hypot(d1 - d0, y1 - y0);
    this.boxes.push({ pos: [(x0 + x1) / 2, (y0 + y1) / 2 - Math.cos(a) * t / 2, -(d0 + d1) / 2 - Math.sin(a) * t / 2], size: [x1 - x0, t, L], rot: [a, 0, 0], c });
  }
  // closed shell, walls 1 m thick; skip lists sides to leave open: L R F(start side) B(far side) T D
  room(x0, x1, y0, y1, d0, d1, o = {}) {
    const s = o.skip || '', w = o.c || 'wall', e = { shell: true, noHook: o.noHook };
    if (!s.includes('L')) this.b(x0 - 1, x0, y0, y1, d0 - 1, d1 + 1, w, e); if (!s.includes('R')) this.b(x1, x1 + 1, y0, y1, d0 - 1, d1 + 1, w, e);
    if (!s.includes('F')) this.b(x0, x1, y0, y1, d0 - 1, d0, w, e); if (!s.includes('B')) this.b(x0, x1, y0, y1, d1, d1 + 1, w, e);
    if (!s.includes('T')) this.b(x0 - 1, x1 + 1, y1, y1 + 1, d0 - 1, d1 + 1, o.top || 'dark', e); if (!s.includes('D')) this.b(x0 - 1, x1 + 1, y0 - 1, y0, d0 - 1, d1 + 1, o.floor || 'void', { shell: true, noHook: true });
  }
  // wall across the way with a rectangular hole (optionally glazed)
  gate(d, x0, x1, y0, y1, hx0, hx1, hy0, hy1, o = {}) {
    const t = o.t || 1, c = o.c || 'wall', e = { noHook: o.noHook };
    if (hx0 > x0) this.b(x0, hx0, y0, y1, d, d + t, c, e); if (hx1 < x1) this.b(hx1, x1, y0, y1, d, d + t, c, e);
    if (hy0 > y0) this.b(hx0, hx1, y0, hy0, d, d + t, c, e); if (hy1 < y1) this.b(hx0, hx1, hy1, y1, d, d + t, c, e);
    const f = .09, k = o.frame || 'trimR'; // bright frame
    for (const dd of [d - .05]) { this.b(hx0 - f, hx1 + f, hy1, hy1 + f, dd, d + t + .05, k, { ghost: true }); if (hy0 > -13) this.b(hx0 - f, hx1 + f, hy0 - f, hy0 - .005, dd, d + t + .05, k, { ghost: true }); this.b(hx0 - f, hx0, hy0, hy1, dd, d + t + .05, k, { ghost: true }); this.b(hx1, hx1 + f, hy0, hy1, dd, d + t + .05, k, { ghost: true }); }
    if (o.glass) this.b(hx0, hx1, hy0, hy1, d + t / 2 - .06, d + t / 2 + .06, 'glass', { glass: true });
  }
  light(x, y, d, w = 2.4, l = 1.2, p = 1, col = [1, .97, .9]) { this.lights.push({ pos: [x, y, -d], size: [w, l], p, col }); }
  lights2(x, y, d0, d1, step, w, l, p, col) { for (let d = d0; d <= d1; d += step) for (const xx of [].concat(x)) this.light(xx, y, d, w, l, p, col); }
  anchor(x, y, d, chain = 0) { this.anchors.push([x, y, -d]); if (chain) this.props.push({ m: 'chain', pos: [x, y + .8, -d], len: chain }); }
  target(path, speed = 2.5, o = {}) { this.targets.push({ path: path.map(([x, y, d]) => [x, y, -d]), speed, ...o }); }
  pad(x, y, d, v) { this.pads.push({ pos: [x, y, -d], v: [v[0], v[1], -v[2]] }); }
  laser(a, b, o = {}) { this.lasers.push({ a: [a[0], a[1], -a[2]], b: [b[0], b[1], -b[2]], ...o }); }
  check(x, y, d, w = 14, yaw = 0, l = 3) { this.checks.push({ pos: [x, y, -d], size: [w, 6, l], yaw }); }
  sign(t, x, y, d, h = 1, o = {}) { this.signs.push({ t, pos: [x, y, -d], h, ry: 0, ...o }); }
  prop(m, x, y, d, ry = 0, s = 1) { this.props.push({ m, pos: [x, y, -d], ry, s }); }
  end(x, y, d) { this.goal = [x, y, -d]; }
  pile(x, y, d, c = 'red', s = 1.5) { this.cube(x, y, d, s, c, .1); this.cube(x + s * 1.12, y, d + .2, s, c, -.12); this.cube(x + s * .5, y + s, d + .1, s, c, .25); }
}

function first() {
  const L = new Level('first', 'First Shift', { blurb: 'Learn the ropes. Literally.', medals: [16, 24, 45], start: [0, 0, 0] });
  L.room(-7, 7, -14, 14, -3, 84, { skip: 'B' });
  L.b(-7, 7, -14, 0, -3, 22, 'floor');
  L.b(-7, 7, 0, 1.4, 11, 13, 'blue'); L.sign('SPACE  JUMP', 0, .72, 10.97, .55); L.sign('SWINGSHIFT TEST LAB', -6.97, 4.6, 6, .9, { ry: Math.PI / 2 }); L.sign('W A S D  +  MOUSE', 6.97, 4.6, 6, .9, { ry: -Math.PI / 2 });
  L.pile(4.2, 0, 4, 'red', 1.3); L.prop('Bolt', -4.6, 0, 3.5, 2.6); L.prop('Cone', -5.6, 0, 20.4); L.prop('Cone', 5.6, 0, 20.4);
  L.b(-7, 7, -14, 0, 28, 46, 'floor'); L.check(0, 0, 30);
  L.b(-7, 7, 1.2, 14, 36, 37.5, 'wall'); L.b(-7, 7, 1.12, 1.2, 35.95, 37.55, 'trimR', { ghost: true }); L.sign('HOLD  SHIFT  TO SLIDE', 0, 3.1, 35.97, .95);
  L.b(-7.02, -6.85, -2, 6, 46, 60, 'orange', { decal: true }); L.sign('JUMP ON, HOLD  W', -6.82, 3, 52.5, .8, { ry: Math.PI / 2 }); L.sign('WALL RUN', 0, .03, 43.4, .9, { rx: -Math.PI / 2 });
  L.b(-7, 7, -14, 0, 60, 74, 'floor'); L.check(0, 0, 61.8);
  L.b(-7, -2, 0, 14, 66, 74, 'check'); L.b(2, 7, 0, 14, 66, 74, 'check'); L.b(-7, 7, -14, 5.5, 74, 92, 'floor'); L.sign('WALL JUMP UP', 0, 2.2, 73.97, .5); L.sign('< SPACE >', 0, 1.4, 73.97, .42);
  L.check(0, 5.5, 77);
  L.gate(84, -16, 16, -14, 30, -6, 6, 5.5, 11, { frame: 'trimC' });
  L.room(-16, 16, -14, 30, 85, 152, { skip: 'F' }); L.b(-16, -7, -14, 5.5, 85, 92, 'floor'); L.b(7, 16, -14, 5.5, 85, 92, 'floor');
  L.sign('HOLD LEFT CLICK  =  GRAPPLE', 0, 12.2, 83.94, .62); L.sign('LEFT CLICK  GRAPPLE  /  RIGHT CLICK  REEL IN', 0, 5.53, 89.8, .62, { rx: -Math.PI / 2 });
  L.anchor(0, 20, 104, 9); L.anchor(0, 20, 125, 9);
  L.b(-16, 16, -14, 5.5, 139, 152, 'floor'); L.end(0, 5.5, 147); L.check(0, 5.5, 87, 30);
  L.b(-16, -11, -14, 9, 112, 118, 'blue'); L.b(11, 16, -14, 3, 104, 110, 'red'); L.pile(10, 5.5, 148, 'blue', 1.8); L.pile(-12, 5.5, 149, 'red', 1.5); L.prop('Bolt', 3.2, 5.5, 148, -2.5); L.prop('Barrel', -13.5, 5.5, 87); L.prop('Barrel', -12.4, 5.5, 87.6);
  L.lights2(0, 13.9, 3, 80, 11, 3, 1.3, 1.1); L.light(0, 13.9, 70, 1.4, 5, 1.2); L.lights2([-8, 8], 29.9, 91, 148, 14, 4, 2.4, 3.2);
  L.light(0, 10.9, 84.5, 5, .6, .4); L.target([[-4, 0, 32], [4, 0, 32]], 2.4); L.target([[4.5, 0, 63], [4.5, 0, 65]], .8); L.target([[-13, 5.5, 142], [-7, 5.5, 142]], 2); L.target([[-13.5, 9, 114], [-13.5, 9, 116]], .8); L.target([[13.5, 3, 106], [13.5, 3, 108]], .8);
  return L;
}

function warehouse() {
  const L = new Level('warehouse', 'Fragile Goods', { blurb: 'Slide fast. Break windows.', medals: [17, 26, 48], start: [0, 9, 0], killY: -10.5 });
  L.room(-12, 12, -14, 19, -3, 42, { skip: 'B' });
  L.b(-12, 12, -14, 9, -3, 9, 'floor'); L.ramp(-12, 12, 9, 9, 33, 0); L.b(-12, 12, -14, -1.4, 9, 33, 'wall'); L.b(-12, 12, -14, 0, 33, 42, 'floor');
  L.sign('HOLD SHIFT ON THE WAY DOWN', 0, 9.03, 6.4, .8, { rx: -Math.PI / 2 });
  L.b(-8, -5.5, 0, 9, 18, 20.5, 'red'); L.b(4.5, 7, 0, 8, 22, 24.5, 'blue'); L.b(-1.2, 1.2, 0, 6.5, 26.5, 28.5, 'red'); L.pile(8.5, 9, 3, 'blue', 1.6); L.pile(-10.5, 0, 38, 'red', 1.7); L.prop('Bolt', -8, 9, 5, 2.4); L.prop('Barrel', 9, 0, 40.3); L.prop('Barrel', 10.2, 0, 39.6);
  L.gate(42, -18, 18, -14, 20, -5, 5, 0, 3.4, { glass: true });
  L.room(-18, 18, -14, 20, 43, 102, { skip: 'FB' });
  L.b(-18, 18, -14, -3, 53, 64, 'floor'); L.check(0, -3, 55, 34);
  L.b(-18, -10, -3, .4, 59, 64, 'check'); L.b(10, 18, -3, .4, 59, 64, 'check'); L.b(-18, -14, .4, 3.8, 60, 64, 'check'); L.b(14, 18, .4, 3.8, 60, 64, 'check'); L.pile(-4, -3, 62, 'red', 1.5); L.prop('Cone', 2, -3, 63.2); L.prop('Cone', 6, -3, 63.2);
  L.anchor(0, 16, 76, 3.2); L.b(-1.5, 1.5, -14, 1, 77, 80, 'blue'); L.b(-16, -15, -4, 9, 66, 88, 'orange'); L.b(15, 16, -4, 9, 66, 88, 'orange');
  L.b(-18, 18, -14, 2, 91, 102, 'floor'); L.check(0, 2, 93, 34); L.pile(12, 2, 98, 'blue', 1.8); L.prop('Barrel', -13, 2, 100);
  L.gate(102, -18, 18, -14, 22, -4, 4, 2, 5.6, { glass: true });
  L.room(-11, 11, -14, 24, 103, 166, { skip: 'F' }); L.b(-11, 11, -14, 2, 103, 109, 'floor');
  L.b(-5, -4, -4, 10, 111, 124, 'orange'); L.b(2.6, 3.6, -4, 11, 122, 137, 'orange'); L.sign('KEEP YOUR SPEED', 0, 2.03, 106.5, .8, { rx: -Math.PI / 2 });
  L.b(-11, 11, -14, 2, 139, 152, 'floor'); L.check(0, 2, 140.6, 22); L.pad(0, 2, 146, [0, 25, 8.5]); L.pile(-9.5, 2, 147, 'red', 1.5); L.prop('Bolt', 6, 2, 147, -2.8);
  L.b(-11, 11, -14, 11, 152, 166, 'floor'); L.end(0, 11, 161); L.pile(6.5, 11, 163, 'blue', 1.6);
  L.lights2([-6, 6], 18.9, 2, 38, 12, 2.6, 1.4, 1.7); L.target([[8, 0, 35], [-6, 0, 36]], 2.6); L.target([[-13.4, .4, 61.8], [-11.5, .4, 61.8]], 1.6); L.target([[12, .4, 59.6], [12, .4, 63]], 1.4); L.target([[-12, 2, 95], [-5, 2, 97]], 2.4); L.target([[8, 2, 141], [8, 2, 149]], 2.2); L.target([[-6, 11, 157], [-6, 11, 164]], 1.8); L.lights2([-9, 0, 9], 19.9, 50, 98, 16, 2.8, 1.5, 1.9); L.lights2([-5, 5], 23.9, 110, 160, 12.5, 2.4, 1.4, 2.1);
  return L;
}

function shaft() {
  const L = new Level('shaft', 'The Shaft', { blurb: 'Only orange rings hold a hook in here. Go up.', medals: [22, 36, 70], start: [0, 0, -9], killY: -30, fog: [0x232c3a, .009] });
  L.room(-12, 12, 0, 66, -12, 12, { c: 'plate', noHook: true, floor: 'floor' });
  const n = { noHook: true };
  L.b(0, 8, 0, 9, 4, 12, 'check', n); L.sign('WALL JUMP', 10, 1.5, 11.97, .6); L.sign('^', 10, 3.2, 11.97, 1.6);
  L.b(8.0, 8.06, 0, 8.7, 4, 12, 'orange', { decal: true }); L.b(11.9, 12, 0, 12, 4, 12, 'orange', { decal: true });
  L.check(4, 9, 8, 7.6, Math.PI / 2, 7.6); L.pad(2, 9, 7, [-8, 25, -1.5]);
  L.b(-12, -5.5, 17, 18, -2, 8, 'floor', n); L.check(-9, 18, 3, 6, -Math.PI / 2, 9.6);
  L.anchor(1, 34, -3, 0); L.b(-12, 12, 35.2, 35.7, -3.4, -2.6, 'dark', n);
  L.b(6, 12, 23, 24, -12, -4, 'floor', n); L.check(9, 24, -8, 6, Math.PI / 2, 7.6);
  L.b(-6, 5, 21.5, 30, -12.02, -11.88, 'orange', { decal: true });
  L.b(-12, -7, 24, 25, -12, -5, 'floor', n); L.check(-9.5, 25, -8.5, 5, -Math.PI / 2 - .5, 6.6);
  L.anchor(-3, 41, -4, 0); L.b(-12, 12, 42.2, 42.7, -4.4, -3.6, 'dark', n); L.anchor(2, 57, -3, 0); L.b(-12, 12, 58.2, 58.7, -3.4, -2.6, 'dark', n);
  L.b(-12, 12, 49, 50, 3, 12, 'floor', n); L.end(0, 50, 9);
  L.pile(-10.5, 0, 9, 'red', 1.8); L.cube(-10, 0, 3, 1.5, 'blue', .2); L.prop('Bolt', 4, 0, 1, 2.9); L.prop('Desk', -10.6, 0, -6, Math.PI / 2); L.prop('Monitor', -10.6, .9, -6, Math.PI / 2); L.pile(8.5, 50, 10, 'blue', 1.5);
  L.prop('FanFrame', 0, 13, 11.85, 0, 1); L.prop('Fan', 0, 13, 11.9, 0, 1); L.prop('FanFrame', 11.85, 40, 0, Math.PI / 2, 1.3); L.prop('Fan', 11.9, 40, 0, Math.PI / 2, 1.3);
  for (const [x, y, d] of [[-4, 65.9, -6], [4, 65.9, 6], [4, 65.9, -6], [-4, 65.9, 6]]) L.light(x, y, d, 3, 1.6, 5);
  L.light(-9, 16.9, 3, 3, 3, 1.1, [.6, .85, 1]); L.target([[-6, 0, -6], [6, 0, -5]], 2.4); L.target([[6, 9, 6], [6, 9, 10]], 1.4); L.target([[-10, 50, 8], [-5, 50, 10]], 1.8); L.light(9, 22.9, -8, 3, 3, 1.1, [1, .75, .5]); L.light(-9.5, 23.9, -8.5, 2.6, 2.6, 1, [.6, .85, 1]); L.light(0, 35.1, -3, 7, .5, 2.2); L.light(0, 42.1, -4, 7, .5, 2.2); L.light(0, 48.9, 7.5, 6, 2, 1.8);
  return L;
}

function overtime() {
  const L = new Level('overtime', 'Overtime', { blurb: 'Everything at once. Do not touch the red lines.', medals: [26, 40, 75], start: [0, 10, 0], killY: -10, fog: [0x2a2c3c, .0075] });
  L.room(-10, 10, -14, 22, -3, 76, { skip: 'B' });
  L.b(-10, 10, -14, 10, -3, 12, 'floor'); L.ramp(-10, 10, 12, 10, 44, 0); L.b(-10, 10, -14, -1.4, 12, 44, 'wall'); L.b(-10, 10, -14, 0, 44, 51, 'floor');
  L.laser([-10, 7.35, 25], [10, 7.35, 25]); L.laser([-10, 4.2, 35], [10, 4.2, 35]); L.pile(-8, 10, 6, 'red', 1.5); L.prop('Bolt', 6, 10, 5, -2.4);
  L.sign('STAY LOW', 0, 10.03, 9, 1.1, { rx: -Math.PI / 2 });
  L.b(-6, -5, -4, 8, 53, 66, 'orange'); L.b(5, 6, -4, 8, 53, 66, 'orange'); L.b(-10, 10, -14, 0, 67, 76, 'floor'); L.check(0, 0, 68.6, 20);
  L.gate(76, -16, 16, -14, 30, -4, 4, 0, 4.5, { glass: true });
  L.room(-16, 16, -14, 30, 77, 152, { skip: 'FB' }); L.b(-16, 16, -14, 0, 77, 81, 'floor');
  L.anchor(-3, 16, 93, 13); L.anchor(4, 17, 110, 12); L.anchor(-2, 16, 127, 13);
  L.laser([-16, -4, 101], [16, -4, 101], { move: [0, 2.5, 0], sp: 1.2 }); L.laser([-16, -4, 118], [16, -4, 118], { move: [0, 2.5, 0], sp: 1.5 });
  L.b(-16, -12, -14, 7, 96, 102, 'blue'); L.b(12, 16, -14, 10, 112, 118, 'red'); L.b(-16, 16, -14, 2, 139, 152, 'floor'); L.check(0, 2, 141, 32); L.pile(-12, 2, 148, 'blue', 1.8); L.pile(10, 2, 149, 'red', 1.6);
  L.gate(152, -16, 16, -14, 30, -7, 7, 2, 9, { frame: 'trimC' });
  L.room(-9, 9, -14, 26, 153, 222, { skip: 'FB' }); L.b(-9, 9, -14, 2, 153, 156, 'floor');
  L.b(-5, -4, -4, 10, 158, 170, 'orange'); L.b(2.6, 3.6, -4, 10, 168, 181, 'orange'); L.b(-5, -4, -4, 10, 179, 192, 'orange');
  L.laser([-9, -1.5, 175], [2.6, -1.5, 175]); L.laser([3.6, 0, 160], [9, 0, 160]);
  L.b(-9, 9, -14, 1, 194, 208, 'floor'); L.check(0, 1, 195.6, 18); L.pad(0, 1, 202, [0, 27, 7.5]); L.b(-9, 9, -14, 12, 208, 222, 'floor'); L.check(0, 12, 211, 18); L.prop('Bolt', -5, 12, 214, 2.6); L.prop('Barrel', 7, 1, 204);
  L.gate(222, -18, 18, -14, 40, -7, 7, 12, 19, { frame: 'trimC' });
  L.room(-18, 18, -14, 40, 223, 292, { skip: 'F' }); L.b(-18, 18, -14, 12, 223, 226, 'floor');
  L.anchor(0, 32, 243, 7); L.anchor(0, 30, 259, 9); L.gate(271, -18, 18, -14, 40, -7, 7, 9, 22, { glass: true, frame: 'trimC' });
  L.b(-18, 18, -14, 9, 272, 292, 'floor'); L.end(0, 9, 284); L.pile(8, 9, 288, 'blue', 2); L.pile(-11, 9, 287, 'red', 2);
  L.lights2([-5, 5], 21.9, 3, 72, 13.5, 2.4, 1.4, 1.9); L.target([[-7, 0, 47], [7, 0, 48]], 3); L.target([[7, 0, 69], [7, 0, 74]], 2); L.target([[-14, 7, 97.5], [-14, 7, 100.5]], 1); L.target([[14, 10, 113.5], [14, 10, 116.5]], 1); L.target([[-8, 2, 142], [8, 2, 144]], 3); L.target([[-6, 1, 196], [-6, 1, 205]], 2.4); L.target([[6, 12, 211], [6, 12, 220]], 2.4); L.target([[-12, 9, 276], [12, 9, 278]], 3.6); L.lights2([-8, 8], 29.9, 84, 148, 16, 4, 2, 3.2); L.lights2(0, 25.9, 158, 218, 12, 4, 1.6, 2.6, [1, .9, .8]); L.lights2([-9, 9], 39.9, 230, 288, 14.5, 4.5, 2.4, 5);
  return L;
}

function sandbox() {
  // nine connected zones on a 250 m square, every one with its own ceiling
  const L = new Level('sandbox', 'Break Room', { blurb: 'Huge playground. Nine rooms, moving targets, no timer.', sandbox: true, start: [0, 0, -34], killY: -30, fog: [0x26323f, .0042] }); L.tv = { pos: [0, 22, 41.9], tilt: -.16 };
  const A = 125, B = 45, X = [[-A, -B], [-B, B], [B, A]], H = [[16, 12, 9], [90, 58, 42], [50, 34, 24]]; // H[row][col]: row 0 is behind the start
  X.forEach(([d0, d1], r) => X.forEach(([x0, x1], c) => {
    const h = H[r][c]; L.b(x0, x1, h, h + 1, d0, d1, r === 0 && c === 2 ? 'wall' : 'dark', { shell: true });
    const sx = Math.min(24, Math.max(13, h * .75)), nx = Math.max(2, Math.round((x1 - x0) / sx)), nd = Math.max(2, Math.round((d1 - d0) / sx)), col = [[[1, .9, .76], [1, .97, .9], [.72, .88, 1]], [[1, .95, .88], [1, .98, .94], [1, .9, .78]], [[.8, .92, 1], [1, .97, .9], [1, .86, .8]]][r][c];
    for (let i = 0; i < nx; i++) for (let j = 0; j < nd; j++) L.light(x0 + (i + .5) * (x1 - x0) / nx, h - .1, d0 + (j + .5) * (d1 - d0) / nd, Math.min(6, 1.6 + h * .06), Math.min(3.4, .9 + h * .035), .32 + 3.1 * (h / 36) ** 2 * (sx / 21) ** 2 * (h > 45 ? .8 : 1), col);
  }));
  L.b(-A - 1, A + 1, -1, 0, -A - 1, A + 1, 'floor', { shell: true });
  L.b(-A - 1, -A, 0, 91, -A - 1, A + 1, 'wall', { shell: true }); L.b(A, A + 1, 0, 43, -A - 1, A + 1, 'wall', { shell: true }); L.b(-A, A, 0, 17, -A - 1, -A, 'wall', { shell: true }); L.b(-A, A, 0, 51, A, A + 1, 'wall', { shell: true });
  // dividing walls with doorways: [from, to, height] along the wall
  const wallD = (d, spans) => spans.forEach(([x0, x1, top, hx0, hx1, hy1, o]) => L.gate(d - .5, x0, x1, 0, top, hx0, hx1, 0, hy1, { frame: 'trimC', ...o }));
  const wallX = (x, spans) => spans.forEach(([d0, d1, top, a, b, hy, y0 = 0]) => { L.b(x - .5, x + .5, 0, top, d0, a, 'wall'); L.b(x - .5, x + .5, 0, top, b, d1, 'wall'); L.b(x - .5, x + .5, hy, top, a, b, 'wall'); if (y0) L.b(x - .5, x + .5, 0, y0, a, b, 'wall'); const f = .12, e = { ghost: true }; L.b(x - .56, x + .56, hy, hy + f, a - f, b + f, 'trimR', e); L.b(x - .56, x + .56, y0, hy, a - f, a, 'trimR', e); L.b(x - .56, x + .56, y0, hy, b, b + f, 'trimR', e); });
  wallD(-B, [[-A, -B, 91, -98, -72, 9], [-B, B, 59, -16, 16, 9.5], [B, A, 43, 72, 98, 7]]); wallD(B, [[-A, -B, 91, -100, -70, 26], [-B, B, 59, -20, 20, 22], [B, A, 43, 70, 100, 16]]);
  wallX(-B, [[-A, -B, 17, -98, -74, 9], [-B, B, 91, -16, 16, 30], [B, A, 51, 72, 98, 22]]); wallX(B, [[-A, -B, 13, -98, -74, 6.5], [-B, B, 59, -18, 18, 26], [B, A, 35, 72, 98, 15]]);

  // ── atrium (centre, 58 m)
  for (const [x, d, h] of [[-30, -28, 14], [30, -28, 18], [-30, 28, 22], [30, 28, 12]]) L.b(x - 4, x + 4, 0, h, d - 4, d + 4, 'check');
  for (const [x, d, y] of [[0, 0, 30], [-20, 0, 26], [20, 0, 26], [0, 22, 28], [0, -20, 28], [-38, 0, 36], [38, 0, 34], [-16, 36, 32], [16, 36, 32], [0, 0, 48]]) L.anchor(x, y, d, 57.2 - y);
  L.ramp(-4, 4, -20, 0, -6, 6); L.b(-4, 4, 0, 6, -6, 6, 'blue'); L.ramp(-4, 4, 6, 6, 20, 0); L.b(12, 13, 2, 13, -14, 14, 'orange'); L.b(18.5, 19.5, 0, 13, -14, 14, 'orange'); L.b(-14, -13, 0, 11, -14, 10, 'orange');
  L.b(-26, 26, 23, 24, 26, 30, 'white'); L.b(-36, -32, 34, 35, -20, 20, 'white'); L.b(32, 36, 40, 41, -20, 20, 'white');
  L.pad(-14, 0, -28, [0, 28, 0]); L.pad(14, 0, 30, [0, 34, 0]); L.pad(38, 0, -38, [-9, 33, 8]);
  L.pile(-7, 0, -35, 'red', 1.8); L.pile(6, 0, -37, 'blue', 1.6); L.pile(-24, 0, 8, 'blue', 2.2); L.pile(25, 0, -8, 'red', 2.2); L.pile(4, 0, 38, 'red', 1.7);
  // ── canyon (ahead, 34 m): a split level run with wall panels over a glass bridge
  L.b(-45, -20, 0, 9, 56, 125, 'check'); L.b(20, 45, 0, 9, 56, 125, 'check'); L.ramp(-45, -36, 46, 0, 56, 9); L.ramp(36, 45, 46, 0, 56, 9); L.b(-20, 20, 8.4, 9, 84, 89, 'blue'); L.b(-20, 20, 8.4, 9, 112, 125, 'white');
  L.b(-9, -8, 1, 15, 60, 80, 'orange'); L.b(8, 9, 1, 15, 60, 80, 'orange'); L.b(-9, -8, 1, 18, 92, 110, 'orange'); L.b(8, 9, 1, 18, 92, 110, 'orange');
  for (const [x, d] of [[0, 62], [0, 98], [-28, 80], [28, 80], [-28, 108], [28, 108]]) L.anchor(x, 24, d, 9.2);
  L.b(-44, -36, 9, 15, 100, 124, 'red'); L.b(34, 44, 9, 19, 96, 106, 'blue'); L.pile(30, 9, 118, 'red', 2); L.pile(-28, 9, 64, 'blue', 2); L.pad(0, 0, 118 - 12, [0, 24, -4]);
  // ── offices (behind, 12 m): low cover, doorways and windows
  for (const [x, d] of [[-30, -60], [-10, -60], [10, -60], [30, -60], [-30, -108], [-10, -108], [10, -108], [30, -108]]) L.b(x - 1, x + 1, 0, 12, d - 1, d + 1, 'white');
  L.gate(-76, -45, -10, 0, 12, -34, -20, 1, 6, { glass: true, t: .8 }); L.gate(-76, 10, 45, 0, 12, 20, 34, 1, 6, { glass: true, t: .8 }); L.gate(-94, -45, -10, 0, 12, -32, -22, 0, 5, { t: .8 }); L.gate(-94, 10, 45, 0, 12, 22, 32, 0, 5, { t: .8 }); L.b(-10, -9.2, 0, 12, -94, -76, 'wall'); L.b(9.2, 10, 0, 12, -94, -76, 'wall');
  L.b(-9, 9, 0, 1.2, -86, -84.5, 'blue'); L.b(-9, 9, 1.25, 12, -80, -79, 'wall');
  for (const [x, d, r] of [[-28, -84, 0], [-18, -88, 1.57], [26, -84, 3.14], [18, -88, -1.57], [-24, -116, 0], [24, -116, 0]]) { L.prop('Desk', x, 0, d, r); L.prop('Monitor', x, .9, d, r); }
  L.pile(0, 0, -112, 'red', 1.7); L.pile(-40, 0, -56, 'blue', 1.8); L.pile(38, 0, -120, 'red', 2);
  // ── tower (left, 90 m): keep climbing
  L.b(-93, -77, 0, 30, -8, 8, 'check'); L.b(-91, -79, 30, 58, -6, 6, 'white'); L.b(-88, -82, 58, 72, -3, 3, 'red');
  let k = 0; for (const y of [6, 13, 20, 27, 34, 41, 48, 55, 62, 69]) { const a = k++ * Math.PI / 2.6, x = -85 + Math.cos(a) * 26, d = Math.sin(a) * 28; L.b(x - 5, x + 5, y - .8, y, d - 5, d + 5, k % 3 ? 'white' : 'blue'); }
  for (const [x, y, d] of [[-60, 26, 24], [-108, 26, -24], [-62, 48, -26], [-108, 48, 26], [-60, 68, 24], [-108, 70, -20], [-85, 82, 14], [-85, 82, -14]]) L.anchor(x, y, d, 89.2 - y);
  L.b(-124.9, -124, 4, 26, -36, 10, 'orange'); L.b(-124.9, -124, 34, 54, -10, 36, 'orange'); L.pad(-108, 0, 0, [0, 38, 0]); L.pad(-62, 0, -30, [0, 34, 0]);
  // ── slope hall (right, 42 m): long slides
  L.b(97, 125, 0, 24, -45, 45, 'check'); L.ramp(56, 97, 10, 0, 10.001, 0, 'floor', .01); L.boxes.pop();
  const slope = (d0, d1, h, c) => { const a = Math.atan2(h, 37), W = Math.hypot(37, h), t = 1.4; L.boxes.push({ pos: [78.5 - Math.sin(a) * t / 2, h / 2 - Math.cos(a) * t / 2, -(d0 + d1) / 2], size: [W, t, d1 - d0], rot: [0, 0, a], c }); };
  slope(-40, -24, 24, 'floor'); slope(24, 40, 24, 'floor'); slope(-8, 8, 24, 'blue'); L.b(88, 97, 0, 16, 8, 24, 'red'); L.b(88, 97, 0, 10, -24, -8, 'blue');
  for (const [x, d] of [[66, 0], [84, -16], [84, 18], [110, 0], [110, 34], [110, -34]]) L.anchor(x, 36, d, 5.2); L.pad(66, 0, 16, [13, 31, 0]); L.pad(66, 0, -18, [13, 31, 0]); L.pile(116, 24, 20, 'red', 2.2); L.pile(114, 24, -20, 'blue', 2.2);
  // ── pillar forest (ahead left, 50 m)
  [[-112, 58, 12], [-94, 60, 20], [-76, 57, 9], [-58, 62, 26], [-110, 78, 28], [-90, 80, 14], [-70, 80, 22], [-56, 86, 12], [-114, 98, 18], [-96, 100, 34], [-78, 98, 16], [-60, 104, 30], [-108, 116, 24], [-86, 117, 11], [-66, 118, 20]].forEach(([x, d, h], i) => L.b(x - 3, x + 3, 0, h, d - 3, d + 3, ['check', 'blue', 'white', 'red'][i % 4]));
  for (const [x, d] of [[-102, 69], [-83, 69], [-64, 72], [-102, 90], [-84, 90], [-66, 94], [-98, 110], [-74, 110]]) L.anchor(x, 40, d, 9.2);
  // ── arena (ahead right, 24 m): stacked cover for target practice
  L.b(58, 74, 0, 4, 58, 70, 'check'); L.ramp(74, 82, 58, 0, 70, 4); L.b(74, 82, 0, 4, 70, 78, 'check'); L.b(92, 108, 0, 7, 54, 66, 'blue'); L.b(88, 92, 0, 3.5, 56, 64, 'blue'); L.b(60, 72, 0, 7, 96, 110, 'red'); L.b(72, 76, 0, 3.5, 99, 107, 'red'); L.b(94, 118, 0, 3, 88, 92, 'check'); L.b(100, 118, 0, 10, 108, 122, 'white'); L.ramp(94, 100, 108, 0, 122, 10); L.b(82, 86, 0, 24, 84, 88, 'white');
  for (const [x, d] of [[66, 84], [100, 78], [84, 110], [110, 98]]) L.anchor(x, 17, d, 6.2); L.pile(78, 0, 116, 'blue', 2); L.pile(112, 0, 76, 'red', 2); L.prop('Barrel', 90, 0, 98); L.prop('Barrel', 91.1, 0, 98.6); L.prop('Barrel', 80, 0, 92);
  // ── tunnels (behind right, 9 m): long low corridors for wall running at speed
  for (const x of [58, 71, 84, 97, 110]) for (const [d0, d1] of [[-122, -102], [-70, -50]]) L.b(x, x + 1, 0, 9, d0, d1, 'orange'); L.b(58, 111, 0, 1.3, -88, -86.5, 'red'); L.b(58, 80, 1.25, 9, -80, -79, 'wall'); L.b(90, 111, 1.25, 9, -94, -93, 'wall');
  // ── store room (behind left, 16 m): shelving
  for (const x of [-114, -100, -70, -56]) for (const [d0, d1] of [[-118, -96], [-76, -54]]) { for (const y of [4, 8, 12]) L.b(x - 2, x + 2, y - .35, y, d0, d1, 'white'); for (const d of [d0, d1 - .6]) for (const s of [-2, 1.6]) L.b(x + s, x + s + .4, 0, 12, d, d + .6, 'dark'); L.pile(x - .7, 4, (d0 + d1) / 2, 'red', 1.2); L.cube(x, 8, d0 + 5, 1.6, 'blue', .2); L.prop('Barrel', x, 0, d0 + 8); }
  L.pad(-85, 0, -86, [0, 21, 0]); L.anchor(-85, 13, -104, 2.2); L.anchor(-85, 13, -66, 2.2);
  // locals
  for (const [x, y, d, r] of [[3, 0, -29, Math.PI], [-30, 14, -28, 1], [30, 12, 28, -1], [-85, 72, 0, 0], [110, 24, 6, 2], [0, 9, 87, 0], [-40, 0, -100, 1], [64, 7, 103, 2]]) L.prop('Bolt', x, y, d, r);
  // targets: [waypoints], speed
  const T = (p, s = 2.6, o) => L.target(p, s, o);
  T([[-9, 0, -8], [-9, 0, 12]], 3); T([[8, 0, -22], [8, 0, -8]], 2.4); T([[-3, 6, 0], [3, 6, 0]], 1.6); T([[-32, 14, -30], [-28, 14, -26]], 1.2); T([[28, 18, -30], [32, 18, -26]], 1.2); T([[27, 0, 6], [27, 0, 18]], 3.4); T([[-20, 24, 28], [20, 24, 28]], 4); T([[-24, 0, 36], [-8, 0, 40]], 2.6);
  T([[-3, 0, 60], [3, 0, 80]], 3.4); T([[-16, 9, 86.5], [16, 9, 86.5]], 4.2); T([[-30, 9, 72], [-30, 9, 96]], 3); T([[30, 9, 62], [24, 9, 92]], 3.2); T([[-40, 15, 104], [-40, 15, 120]], 2); T([[-14, 9, 118], [14, 9, 118]], 3);
  T([[-6, 0, -66], [6, 0, -66]], 2.6); T([[-38, 0, -84], [-20, 0, -81]], 2); T([[36, 0, -88], [16, 0, -81]], 2.4); T([[-20, 0, -102], [20, 0, -102]], 4); T([[-36, 0, -118], [-8, 0, -118]], 3);
  T([[-90, 30, 7], [-80, 30, 7]], 1.6); T([[-62, 0, 14], [-62, 0, 34]], 3); T([[-105, 0, 14], [-72, 0, 20]], 3.6); T([[-89.5, 58, 4.5], [-80.5, 58, 4.5]], 1.4);
  T([[104, 24, -30], [104, 24, 30]], 4.4); T([[92, 16, 12], [92, 16, 21]], 1.8); T([[56, 0, -34], [56, 0, 34]], 4); T([[118, 24, 8], [100, 24, 12]], 2.6);
  T([[-104, 0, 68], [-66, 0, 70]], 3.6); T([[-84, 0, 90], [-64, 0, 96]], 2.8); T([[-94, 20, 60]], 0); T([[-70, 22, 80]], 0); T([[-90, 14, 80]], 0); T([[-78, 16, 98]], 0);
  T([[60, 4, 60], [72, 4, 68]], 2.4); T([[94, 7, 56], [106, 7, 64]], 2.8); T([[62, 7, 98], [70, 7, 108]], 2.2); T([[96, 3, 90], [116, 3, 90]], 3.4); T([[102, 10, 110], [116, 10, 120]], 2.6); T([[80, 0, 94], [92, 0, 106]], 4); T([[104, 0, 72], [84, 0, 76]], 3); T([[56, 0, 78], [56, 0, 92]], 2.6);
  T([[65, 0, -118], [65, 0, -104]], 3); T([[104, 0, -98], [66, 0, -98]], 4.4); T([[91, 0, -68], [91, 0, -54]], 3); T([[-85, 0, -118], [-85, 0, -98]], 3); T([[-114, 4, -62], [-114, 4, -56]], 1.2); T([[-92, 0, -72], [-78, 0, -56]], 2.8); T([[-56, 12, -116], [-56, 12, -98]], 2.2);
  return L;
}

function range() {
  // the Test Lab: a flat hall with a lid on it. Power TV and Dummy TV on the wall you face first, room for dummies behind you
  const L = new Level('range', 'Test Lab', { blurb: 'Flat hall to try things. Power TV and shooter dummies on demand.', sandbox: true, start: [0, 0, 5], yaw: Math.PI, pitch: .16, killY: -30, fog: [0x26323f, .0045] }), H = 30;
  L.room(-46, 46, 0, H, -46, 66, { floor: 'floor' }); L.boxes[L.boxes.length - 1].noHook = false;
  for (let i = 0; i < 5; i++) for (let j = 0; j < 6; j++) L.light(-36.8 + i * 18.4, H - .1, -36.7 + j * 18.7, 3.6, 2.1, 2.3, (i + j) % 2 ? [1, .97, .9] : [.88, .95, 1]);
  L.tv = { pos: [16, 14.6, 45.2], tilt: -.05 }; L.dummies = { pos: [-26, 10.6, 45.2], tilt: -.05 };
  for (let i = 0; i < 12; i++) L.targets.push({ path: [[0, 0, -20]], speed: 0, slot: true });
  // along the sides: glass to break, cover, a wall to run on
  for (const [i, d] of [6, 14, 22].entries()) { L.b(-40, -36, 0, 3.4, d, d + .12, 'glass', { glass: true }); L.b(-40.3, -40, 0, 3.6, d - .15, d + .27, i % 2 ? 'blue' : 'red'); L.b(-36, -35.7, 0, 3.6, d - .15, d + .27, i % 2 ? 'blue' : 'red'); }
  L.b(36, 41, 0, 1.3, 4, 5, 'blue'); L.b(36, 37, 0, 2.6, 16, 21, 'red'); L.b(43.5, 44.5, 1.5, 12, 28, 58, 'orange'); L.pile(-39, 0, 52, 'blue', 1.7); L.prop('Barrel', 33, 0, 9); L.prop('Cone', -32, 0, 30);
  for (const x of [-24, 0, 24]) for (const d of [10, 40]) L.anchor(x, 22, d, H - .8 - 22);
  return L;
}

function arena() {
  // multiplayer map 1: a 110 m hall, the same from all four sides so nobody gets the good corner
  const L = new Level('arena', 'Arena', { hidden: true, sandbox: true, start: [0, 0, -46], killY: -30, fog: [0x26323f, .0048] }), A = 55, H = 42;
  L.room(-A, A, 0, H, -A, A, { floor: 'floor' }); L.boxes[L.boxes.length - 1].noHook = false;
  for (let i = -2; i < 3; i++) for (let j = -2; j < 3; j++) L.light(i * 21.5, H - .1, j * 21.5, 4.2, 2.4, 4.6, (i + j) % 2 ? [1, .97, .9] : [.88, .95, 1]);
  const rampX = (d0, d1, x0, y0, x1, y1, c = 'floor', t = 1.2) => { const a = Math.atan2(y1 - y0, x1 - x0), W = Math.hypot(x1 - x0, y1 - y0); L.boxes.push({ pos: [(x0 + x1) / 2 + Math.sin(a) * t / 2, (y0 + y1) / 2 - Math.cos(a) * t / 2, -(d0 + d1) / 2], size: [W, t, d1 - d0], rot: [0, 0, a], c }); };
  // tower in the middle with a ring to stand on, a roof and four ways up
  L.b(-5, 5, 0, 17, -5, 5, 'check'); L.b(-2, 2, 17, 26, -2, 2, 'white'); L.b(-6.5, 6.5, 26, 27, -6.5, 6.5, 'red');
  L.b(-12, 12, 7.2, 8, 5, 12, 'white'); L.b(-12, 12, 7.2, 8, -12, -5, 'white'); L.b(5, 12, 7.2, 8, -5, 5, 'white'); L.b(-12, -5, 7.2, 8, -5, 5, 'white');
  L.ramp(-3.5, 3.5, -30, 0, -12, 8); L.ramp(-3.5, 3.5, 12, 8, 30, 0);
  for (const s of [-1, 1]) for (const [x, d] of [[11, 11], [-11, 11]]) L.b(x * s - .6, x * s + .6, 0, 7.2, d * s - .6, d * s + .6, 'dark');
  for (const s of [-1, 1]) { L.b(s > 0 ? 8.5 : -9.5, s > 0 ? 9.5 : -8.5, 8, 9.3, -3, 3, 'blue'); L.b(-3, 3, 8, 9.3, s > 0 ? 8.5 : -9.5, s > 0 ? 9.5 : -8.5, 'blue'); }
  for (const sx of [-1, 1]) for (const sd of [-1, 1]) {
    const X = (a, b) => sx > 0 ? [a, b] : [-b, -a], D = (a, b) => sd > 0 ? [a, b] : [-b, -a], B = (x0, x1, y0, y1, d0, d1, c, o) => L.b(...X(x0, x1), y0, y1, ...D(d0, d1), c, o), odd = sx * sd > 0;
    // corner fort: big step, ramp, a wall to hide behind and a lookout
    B(36, 55, 0, 7, 36, 55, odd ? 'blue' : 'red'); B(29, 36, 0, 3.4, 44, 55, odd ? 'blue' : 'red'); B(48, 55, 7, 16, 48, 55, 'check'); B(38, 44, 7, 8.4, 38, 39, 'white'); if (sd > 0) L.ramp(...X(44, 52), 18, 0, 36, 7); else L.ramp(...X(44, 52), -36, 7, -18, 0);
    // giant pillar to the ceiling, slim columns, a wall-run board beside the pillar
    B(20, 26, 0, H, 20, 26, 'check'); B(33, 35, 0, H, 9, 11, 'white'); B(9, 11, 0, H, 33, 35, 'white'); if (odd) B(15, 16, 1.5, 15, 24, 40, 'orange'); else B(24, 40, 1.5, 15, 15, 16, 'orange');
    // floating islands
    B(12, 20, 15.2, 16, 34, 42, 'white'); B(34, 42, 21.2, 22, 12, 20, 'white'); B(10, 16, 28.2, 29, 10, 16, odd ? 'red' : 'blue');
    L.anchor(sx * 14, 34, sd * 26, H - .8 - 34); L.anchor(sx * 38, 33, sd * 32, H - .8 - 33); L.anchor(sx * 30, 27, sd * 4, H - .8 - 27);
    L.pile(sx * 29 - (sx < 0 ? 1.7 : 0), 0, sd * 29 - .1, odd ? 'red' : 'blue', 1.7); L.prop('Barrel', sx * 16, 0, sd * 11.5); L.prop('Cone', sx * 6, 0, sd * 47);
  }
  for (const s of [-1, 1]) {
    // balconies high on two walls, a lift to each; low cover and a trampoline on the other two
    L.b(...(s > 0 ? [47, 55] : [-55, -47]), 17.2, 18, -28, 28, 'white'); L.b(...(s > 0 ? [47, 47.5] : [-47.5, -47]), 18, 19.1, -10, 10, 'blue'); L.pad(s * 41.5, 0, 0, [s * 5.5, 33, 0]); L.pad(0, 0, s * 50, [0, 33, -s * 18.8]);
    L.b(-9, 9, 0, 1.5, s * 40 - .7, s * 40 + .7, 'blue'); L.b(-14, -13, 0, 2.6, s * 20 - 3, s * 20 + 3, 'red'); L.b(13, 14, 0, 2.6, s * 20 - 3, s * 20 + 3, 'red'); L.b(s * 26 - .7, s * 26 + .7, 0, 1.5, -4, 4, 'red');
    L.b(-16, 16, 23.2, 24, ...(s > 0 ? [47, 55] : [-55, -47]), 'white'); L.anchor(0, 33, s * 38, H - .8 - 33); L.sign('SWINGSHIFT', 0, 31, s > 0 ? 54.97 : -54.97, 3.4, s > 0 ? {} : { ry: Math.PI });
  }
  L.anchor(0, 36, 0, 0); L.prop('Bolt', 0, 27, 0, .6, 1.6);
  // spawns: four forts, four sides. Always looking at the middle.
  L.spawns = [[44, 7, 44], [0, 0, 45.5], [-44, 7, 44], [-51, 0, 4], [-44, 7, -44], [0, 0, -45.5], [44, 7, -44], [51, 0, -4]].map(([x, y, d]) => ({ p: [x, y, -d], yaw: Math.atan2(x, -d) }));
  return L;
}

// Big arenas: like the first one, the same from all four sides. Everything below is written once, for one side, and turned three times:
// a = left to right along that side, o = outwards from the middle.
const huge = (id, name, A, H, n, o) => {
  const L = new Level(id, name, { hidden: true, sandbox: true, start: [0, 0, -A + 9], killY: -30, fog: [0x26323f, .0048 * 55 / A], ring: Math.round(A * 1.42), fly: [A * .8, 24, A * .8], ...o }); L.room(-A, A, 0, H, -A, A, { floor: 'floor' }); L.boxes[L.boxes.length - 1].noHook = false;
  const s = 2 * A / n, pw = 4.6 * (s / 21.5) ** 2 * (H / 42) ** .5; for (let i = 0; i < n; i++) for (let j = 0; j < n; j++) L.light((i - (n - 1) / 2) * s, H - .1, (j - (n - 1) / 2) * s, 4.6, 2.6, pw, (i + j) % 2 ? [1, .97, .9] : [.88, .95, 1]);
  const rampX = (d0, d1, x0, y0, x1, y1, c = 'floor', t = 1.2) => { const a = Math.atan2(y1 - y0, x1 - x0), W = Math.hypot(x1 - x0, y1 - y0); L.boxes.push({ pos: [(x0 + x1) / 2 + Math.sin(a) * t / 2, (y0 + y1) / 2 - Math.cos(a) * t / 2, -(d0 + d1) / 2], size: [W, t, d1 - d0], rot: [0, 0, a], c }); };
  const at = (k, a, o) => [[a, o], [o, -a], [-a, -o], [-o, a]][k];
  const four = f => { for (let k = 0; k < 4; k++) f({ k, odd: k % 2, two: k % 2 ? 'blue' : 'red', eno: k % 2 ? 'red' : 'blue',
    B: (a0, a1, y0, y1, o0, o1, c, e) => { const p = at(k, a0, o0), q = at(k, a1, o1); return L.b(Math.min(p[0], q[0]), Math.max(p[0], q[0]), y0, y1, Math.min(p[1], q[1]), Math.max(p[1], q[1]), c, e); },
    out: (a0, a1, o0, y0, o1, y1, c, t) => [() => L.ramp(a0, a1, o0, y0, o1, y1, c, t), () => rampX(-a1, -a0, o0, y0, o1, y1, c, t), () => L.ramp(-a1, -a0, -o1, y1, -o0, y0, c, t), () => rampX(a0, a1, -o1, y1, -o0, y0, c, t)][k](), // a ramp that climbs or falls outwards
    along: (o0, o1, a0, y0, a1, y1, c, t) => [() => rampX(o0, o1, a0, y0, a1, y1, c, t), () => L.ramp(o0, o1, -a1, y1, -a0, y0, c, t), () => rampX(-o1, -o0, -a1, y1, -a0, y0, c, t), () => L.ramp(-o1, -o0, a0, y0, a1, y1, c, t)][k](), // and one that runs along the side
    hook: (a, y, o) => { const p = at(k, a, o); L.anchor(p[0], y, p[1], H - .8 - y); }, prop: (m, a, y, o, r, z) => { const p = at(k, a, o); L.prop(m, p[0], y, p[1], r, z); }, pile: (a, y, o, c, z) => { const p = at(k, a, o); L.pile(p[0], y, p[1], c, z); },
    lift: (a, y, o, ta, ty, to, over = 5) => { const p = at(k, a, o), q = at(k, ta, to), g = 27, up = ty - y + over, vy = Math.sqrt(2 * g * up), t = vy / g + Math.sqrt(2 * over / (g * 1.12)); L.pad(p[0], y, p[1], [(q[0] - p[0]) / t, vy, (q[1] - p[1]) / t]); } }); }; // thrown so that you come down on (ta, ty, to)
  return { L, four, spawns: S => { L.spawns = [0, 1, 2, 3].flatMap(k => S.map(([a, y, o]) => { const p = at(k, a, o); return { p: [p[0], y, -p[1]], yaw: Math.atan2(p[0], -p[1]) }; })); } };
};
function crossroads() { // 138 m: four towers around an open court, joined by bridges
  const A = 69, H = 46, { L, four, spawns } = huge('crossroads', 'Crossroads', A, H, 6, {});
  L.b(-5, 5, 0, 1.6, -5, 5, 'white'); L.b(-2.2, 2.2, 1.6, 27, -2.2, 2.2, 'check'); L.b(-6.5, 6.5, 27, 28, -6.5, 6.5, 'red'); L.anchor(0, 38, 0, 0); L.prop('Bolt', 0, 28, 0, .6, 1.6);
  four(({ k, two, eno, odd, B, out, hook, lift, prop, pile }) => {
    B(10, 18, 0, 22, 10, 18, 'check'); B(9, 19, 22, 23, 9, 19, two); // tower and its roof
    B(-10, 10, 11.2, 12, 11, 17, 'white'); B(-9.5, -4, 12, 13.3, 16.4, 17, 'blue'); B(4, 9.5, 12, 13.3, 16.4, 17, 'blue'); out(-3.5, 3.5, 17, 12, 45, 0); // bridge, rails, ramp
    B(48, A, 0, 8, 48, A, two); B(40, 48, 0, 4, 57, A, two); out(60, 67, 25, 0, 48, 8); B(61, A, 8, 18, 61, A, 'check'); B(50, 57, 8, 9.4, 50, 51, 'white'); // corner fort: step, ramp, lookout, a wall to hide behind
    B(30, 37, 0, H, 30, 37, 'check'); B(24, 26, 0, H, 47, 49, 'white'); B(47, 49, 0, H, 13, 15, 'white'); B(21, 22, 1.5, 16, 27, 44, 'orange'); B(40, 57, 1.5, 16, 21, 22, 'orange'); // pillars and boards to run along
    B(44, 53, 18.2, 19, 27, 36, 'white'); B(20, 28, 25.2, 26, 50, 58, 'white'); B(17, 24, 32.2, 33, 22, 29, eno); // floating islands
    B(-26, 26, 19.2, 20, 60, A, 'white'); B(-11, 11, 20, 21.2, 60, 60.5, 'blue'); lift(0, 0, 53, 0, 20, 64.5); lift(43, 0, 43, 48.5, 19, 31.5); // balcony, a lift to it, a lift to the island
    B(-20, -8, 0, 1.5, 47, 48.4, 'blue'); B(8, 18, 0, 1.5, 38, 39.4, 'red'); B(-15, -14, 0, 2.6, 26, 33, 'red'); B(7, 8, 0, 2.6, 22, 28, 'blue'); B(-34, -26, 0, 2.2, 52, 53.4, eno); // low cover
    hook(18, 37, 40); hook(42, 34, 42); hook(0, 34, 46); hook(0, 30, 24); hook(56, 30, 28);
    pile(38, 0, 26, eno, 1.7); prop('Barrel', 20.5, 0, 14); prop('Barrel', 21.5, 0, 16.2); prop('Cone', 12, 0, 57); prop('Cone', -7, 0, 41);
  });
  for (const s of [1, -1]) L.sign('SWINGSHIFT', 0, 34, s * (A - .03), 4.2, s > 0 ? {} : { ry: Math.PI });
  spawns([[-6, 0, 64], [56, 8, 56]]); return L;
}
function skyline() { // 165 m: a small city. Streets below, roofs and bridges above, a stepped tower in the middle
  const A = 82.5, H = 52, { L, four, spawns } = huge('skyline', 'Skyline', A, H, 7, {});
  L.b(-16, 16, 0, 5, -16, 16, 'white'); L.b(-10, 10, 5, 10, -10, 10, 'check'); L.b(-3.5, 3.5, 10, 30, -3.5, 3.5, 'check'); L.b(-8, 8, 30, 31, -8, 8, 'red'); L.anchor(0, 42, 0, 0); L.prop('Bolt', 0, 31, 0, .6, 1.6);
  four(({ k, two, eno, odd, B, out, along, hook, lift, prop, pile }) => {
    out(-4, 4, 16, 5, 28, 0); B(5.5, 9.5, 5, 7.5, 10, 13, 'blue'); B(-15.5, -12, 5, 6.4, 11, 15.5, two); // up the steps
    B(24, 34, 0, 20, 24, 34, 'check'); B(23, 35, 20, 21, 23, 35, two); B(44, 54, 0, 14, 14, 24, eno); B(14, 24, 0, 14, 44, 54, two); B(46, 54, 0, H, 46, 54, 'check'); // blocks and a pillar to the ceiling
    B(-14, 14, 13.2, 14, 46, 52, 'white'); B(-6, 6, 14, 15.2, 51.5, 52, 'blue'); lift(0, 0, 61, 0, 14, 49); // bridge from roof to roof
    B(-38, 38, 9.2, 10, 72, A, 'white'); along(73.5, 80.5, 38, 10, 61, 0); B(-9, 9, 10, 11.3, 72, 72.6, 'blue'); for (const a of [-30, 0, 30]) B(a - .6, a + .6, 0, 9.2, 73, 74.2, 'dark'); // the high road
    B(65, A, 0, 6, 65, A, two); B(65, A, 0, 3, 57, 65, two); B(75.5, A, 6, 17, 75.5, A, 'check'); B(66.5, 73, 6, 7.4, 66.5, 67.5, 'white'); // corner base
    B(-22, 22, 28.2, 29, 74, A, 'white'); B(-9, 9, 29, 30.2, 74, 74.5, 'blue'); lift(24, 0, 64, 15, 29, 78); lift(40, 0, 27, 30, 21, 29); // balcony, roof
    B(60, 68, 21.2, 22, 26, 34, 'white'); B(36, 44, 29.2, 30, 36, 44, 'white'); B(8, 16, 37.2, 38, 28, 36, eno); B(26, 34, 33.2, 34, 58, 66, 'white'); lift(64, 0, 42, 64, 22, 31); // islands
    B(38, 39, 1.5, 17, 54, 70, 'orange'); B(26, 43, 1.5, 16, 40, 41, 'orange'); B(60, 61, 1.5, 15, 2, 20, 'orange'); B(-1, 1, 0, H, 66, 68, 'white'); // boards to run along
    B(-9, 9, 0, 1.5, 36, 37.4, 'blue'); B(-21, -20, 0, 2.6, 26, 36, 'red'); B(20, 21, 0, 2.6, 18, 24, 'blue'); B(-44, -34, 0, 1.8, 62, 63.4, eno); B(10, 20, 0, 1.8, 68, 69.4, 'red'); // low cover
    hook(18, 38, 40); hook(40, 36, 20); hook(0, 34, 58); hook(0, 36, 30); hook(58, 34, 58); hook(46, 38, 68);
    pile(58, 0, 38, eno, 1.7); pile(-30, 0, 56, two, 1.7); prop('Barrel', 25, 0, 36.2); prop('Barrel', 27.2, 0, 36.6); prop('Barrel', 56, 0, 23); prop('Cone', 6.500, 0, 31); prop('Cone', 60, 0, 62);
  });
  for (const s of [1, -1]) L.sign('SWINGSHIFT', 0, 40, s * (A - .03), 5, s > 0 ? {} : { ry: Math.PI });
  spawns([[-14, 0, 78], [71, 6, 71]]); return L;
}

// 165 m of fairground: a train to ride (or to be hit by), a big wheel that turns, cannons for people, rails to grind on, towers of wind, two places
// where you weigh nearly nothing, pinball bumpers, and a red button in the middle. src/fair.js makes all of it move; here is only where it stands.
function fairground() {
  const A = 82.5, H = 52, { L, four, spawns } = huge('fairground', 'Fairground', A, H, 7, { blurb: 'Free roam. Ride the train, press the button.', hidden: false, fog: [0x2b2a3c, .0034], start: [-24, 0, -78] }), at = (k, a, o) => [[a, o], [o, -a], [-a, -o], [-o, a]][k];
  const F = L.fair = { wheel: { y: 27, r: 18, turn: 54 }, train: { h: 41, r: 16, v: 17 }, cannons: [], bumpers: [], tramps: [], fans: [], moons: [], balls: [], strips: [], rails: [], barrels: [], picks: [], button: [0, 1.2, 0], bulbs: [], signals: [] };
  const clip = (x0, x1, y0, y1, d0, d1, o) => L.b(x0, x1, y0, y1, d0, d1, 'wall', { clip: true, noPortal: true, ...o });
  const pick = (kind, x, y, d) => { F.picks.push({ kind, p: [x, y, -d] }); L.prop('FairPod', x, y, d); };
  // the middle: a low stage with the wheel over it, the button under it, and a perch on the axle
  L.b(-13, 13, 0, 1.2, -13, 13, 'white'); L.b(-13.05, 13.05, 1.1, 1.22, 12.9, 13.05, 'trimR', { ghost: true }); L.b(-13.05, 13.05, 1.1, 1.22, -13.05, -12.9, 'trimR', { ghost: true }); L.b(-13.05, -12.9, 1.1, 1.22, -13, 13, 'trimR', { ghost: true }); L.b(12.9, 13.05, 1.1, 1.22, -13, 13, 'trimR', { ghost: true });
  L.prop('FairButton', 0, 1.2, 0); clip(-1.95, 1.95, 1.2, 1.9, -1.95, 1.95); L.prop('FairStand', 0, 1.2, 0, 0, [1, 25.8 / 25, 1]); L.b(-2.8, 2.8, 28.2, 28.9, -2.8, 2.8, 'check'); pick('power', 0, 28.9, 0); L.sign('PRESS ME', 0, 1.23, 4.3, .9, { rx: -Math.PI / 2, rz: Math.PI }); L.sign('PRESS ME', 0, 1.23, -4.3, .9, { rx: -Math.PI / 2 });
  for (const x of [-6.2, 6.2]) for (const d of [-10.5, 10.5]) clip(x - .55, x + .55, 1.2, 4.4, d - .55, d + .55);
  four(({ k, two, eno, odd, B, out, along, hook, lift, prop, pile }) => {
    const P = (a, y, o) => { const p = at(k, a, o); return [p[0], y, -p[1]]; }, ry = -k * Math.PI / 2, D = (a, o) => { const p = at(k, a, o); return [p[0], -p[1]]; };
    if (odd) { B(-3, 3, 1.2, 5, 4.4, 9, 'white'); out(-3, 3, 9, 5, 21, 0); } else out(-3, 3, 13, 1.2, 19, 0); // where you board the wheel, and the short way up
    // the pinball garden inside the rails of the train
    for (const [a, o] of [[20, 20], [27, 12], [12, 27]]) { F.bumpers.push(P(a, 0, o)); const p = at(k, a, o); L.prop('FairBumper', p[0], 0, p[1]); clip(p[0] - 1, p[0] + 1, 0, 2.3, p[1] - 1, p[1] + 1, { noHook: true }); }
    B(32, 33, 1.5, 13, 8, 21, 'orange'); B(8, 21, 1.5, 13, 32, 33, 'orange'); B(9, 15, 0, 1.6, 18, 19.2, two); B(19, 20.2, 0, 1.6, 8, 14, eno);
    // over the tracks
    out(-3.5, 3.5, 36, 7.2, 23, 0); B(-3.5, 3.5, 6.6, 7.2, 36, odd ? 49 : 62, 'white'); { const p = at(k, 3.53, 41), q = at(k, -3.53, 41), r = Math.PI / 2; L.sign('DUCK!', p[0], 6.9, p[1], .5, { ry: ry + r }); L.sign('DUCK!', q[0], 6.9, q[1], .5, { ry: ry - r }); } for (const s of [-1, 1]) B(s < 0 ? -3.5 : 3.1, s < 0 ? -3.1 : 3.5, 7.2, 8.1, 36, 49, 'blue');
    if (!odd) { // the gun deck: two cannons over the bridge, a wrecking ball across it
      B(-17, 17, 0, 7.2, 62, A, two); along(64, 73, 17, 7.2, 31, 0); along(64, 73, -31, 0, -17, 7.2); B(-16, -5, 7.2, 8.7, 62, 62.7, 'white'); B(5, 16, 7.2, 8.7, 62, 62.7, 'white'); B(-3, 3, 7.2, 9.6, 71.6, 72.6, 'check');
      for (const a of [-10.5, 10.5]) { F.cannons.push({ p: P(a, 7.2, 67.5), yaw: ry + Math.PI }); const p = at(k, a, 67.5); L.prop('FairCannonBase', p[0], 7.2, p[1], ry); } { const p = at(k, 0, 77); pick('shield', p[0], 7.2, p[1]); }
      F.balls.push({ p: P(0, 45, 54.5), L: 35.2, dir: D(1, 0), amp: .68, w: .88, ph: k * .8 }); B(-1.2, 1.2, 45, 52, 53.3, 55.7, 'dark'); B(-22, 22, 24.2, 25, 75, A, 'white'); lift(-24, 0, 60, -14, 25, 79); prop('FairBalloons', 15, 7.2, 80.5, 0);
    } else { // the moon room: hardly any weight, stones to float between, two trampolines
      out(-3.5, 3.5, 49, 7.2, 61, 0); F.moons.push({ p: P(0, 13, 67), r: 14.6 }); B(-9, -4, 7.2, 7.8, 62, 67, 'white'); B(4, 9, 12.4, 13, 66, 71, eno); B(-7.5, -3, 16.6, 17.2, 69, 73.5, 'white'); B(-2.5, 2.5, 21.6, 22.2, 64, 69, two); { const p = at(k, 0, 66.5); pick('wings', p[0], 22.2, p[1]); }
      for (const a of [-12, 12]) { F.tramps.push(P(a, 0, 74)); const p = at(k, a, 74); L.prop('FairTramp', p[0], 0, p[1]); } B(-34, -22, 14.2, 15, 74, A, 'white'); lift(-28, 0, 60, -28, 15, 78);
    }
    // the corner: a tower with a fan in its foot
    { const p = at(k, 70, 70); F.fans.push({ p: P(70, 0, 70), r: 4.4, top: 33 }); L.prop('FairFan', p[0], 0, p[1]); L.prop('FairTent', p[0], 38, p[1]); }
    for (const [y, a, b] of [[14, 58, A], [28, 61, 79]]) { B(a, 65, y - .8, y, a, b, y > 20 ? two : 'white'); B(75, b, y - .8, y, a, b, y > 20 ? two : 'white'); B(65, 75, y - .8, y, a, 65, y > 20 ? two : 'white'); B(65, 75, y - .8, y, 75, b, y > 20 ? two : 'white'); }
    for (const a of [64, 75]) for (const o of [64, 75]) B(a, a + 1, 0, 40, o, o + 1, 'check'); B(58, 59, 0, 13.2, 58, 59, 'dark'); B(59, 64, 14, 15.4, 58, 58.6, 'blue'); B(58, 58.6, 14, 15.4, 59, 64, 'blue');
    { const p = at(k, 77.3, 77.3); pick(odd ? 'ammo' : 'haste', p[0], 28, p[1]); }
    // a floor of glass from the tower towards the side, stones and boards in the air
    for (let i = 0; i < 4; i++) { B(33 + i * 6.4, 38.8 + i * 6.4, 13.82, 14, 75, 81, 'glass', { glass: true, plain: true }); B(32.4 + i * 6.4, 33 + i * 6.4, 13.4, 14, 75, 81, 'white'); } B(27.5, 32.4, 13.2, 14, 75, 81, 'white');
    B(44, 53, 22.2, 23, 27, 36, 'white'); B(26, 33, 31.2, 32, 44, 51, eno); B(-43, -35, 9.2, 10, 60, 68, 'white'); lift(50, 0, 46, 48.5, 23, 31.5); hook(20, 38, 42); hook(44, 36, 16); hook(-20, 34, 60); hook(56, 38, 44);
    // fast lane outside the rails; crossings; everything that goes bang
    for (const a of [-20, 20]) { F.strips.push({ p: P(a, 0, 51.5), dir: D(1, 0), w: 4.4, l: 9 }); } F.strips.push({ p: P(-8.5, 0, 24), dir: D(0, 1), w: 3.6, l: 8 });
    for (const [a, o, s] of [[7, 37.2, 0], [-7, 44.8, 1]]) { const p = at(k, a, o); L.prop('FairSignal', p[0], 0, p[1], ry + s * Math.PI); F.signals.push({ p: P(a, 0, o), yaw: ry + s * Math.PI }); }
    for (const [a, o] of [[27, 27], [-9, 31], [34, 57], [-48, 57], [52, 62]]) { const p = at(k, a, o), i = F.barrels.length; F.barrels.push(P(a, 0, o)); clip(p[0] - .78, p[0] + .78, 0, 2.02, p[1] - .78, p[1] + .78, { bar: i, noHook: true }); }
    { const p = at(k, 41, 70), w = odd ? [1.8, 3.1] : [3.1, 1.8]; L.prop('FairStall', p[0], 0, p[1], ry); clip(p[0] - w[0], p[0] + w[0], 0, 1.3, p[1] - w[1], p[1] + w[1]); clip(p[0] - w[0], p[0] + w[0], 4, 5.3, p[1] - w[1], p[1] + w[1]); }
    prop('FairBalloons', -46, 0, 73, .5); prop('FairBalloons', 37, 0, 62, 1.5); B(-52, -51, 0, 2, 60, 70, 'red'); B(22, 32, 0, 1.6, 56, 57.2, 'blue'); L.pile(...((p) => [p[0], 0, p[1]])(at(k, -44, 47)), eno, 1.7);
    // the long way down: from the top of the tower to the stage
    F.rails.push({ p: [[60.4, 28.4, 60.4], [55, 27, 53], [46, 23, 40], [33, 17.5, 30], [22, 10.5, 24], [13, 5, 17], [9.4, 2.4, 11.4]].map(([a, y, o]) => P(a, y, o)) });
    for (const [a, y, o, b, z, q] of [[70, 47, 70, 4, 45.5, 6], [59, 36.9, 63, -22, 24, 76], [63, 36.9, 59, 22, 30, 60]]) F.bulbs.push([P(a, y, o), P(b, z, q)]);
  });
  F.rails.push({ ring: [57, 9, 17, 2.2] }); for (const s of [1, -1]) L.sign('FAIRGROUND', 0, 40, s * (A - .03), 5, s > 0 ? {} : { ry: Math.PI });
  L.target([[-8, 7.2, 70], [8, 7.2, 70]], 3); L.target([[40, 0, 50], [-40, 0, 50]], 6); L.target([[-22, 15, 78], [-34, 15, 78]], 2); L.target([[48, 23, 29], [48, 23, 34]], 1.6); L.target([[-10, 0, -28], [10, 0, -28]], 3); L.target([[79, 14, 60], [79, 14, 80]], 3); L.target([[0, 1.2, 9], [0, 1.2, -9]], 4);
  spawns([[-39, 0, 76], [46, 0, 60]]); return L;
}

// Duel maps: about 65 m across, the same for both sides when you turn it half way round. T(…) places a box and its twin.
const duel = (id, name, blurb, X, Z, H, o) => {
  const L = new Level(id, name, { blurb, sandbox: true, start: [0, 0, -Z + 3], killY: -30, fog: [0x26323f, .0062], ...o }); L.room(-X, X, 0, H, -Z, Z, { floor: 'floor' }); L.boxes[L.boxes.length - 1].noHook = false;
  const T = (x0, x1, y0, y1, d0, d1, c, e = {}) => { L.b(x0, x1, y0, y1, d0, d1, c, { ...e }); L.b(-x1, -x0, y0, y1, -d1, -d0, c, { ...e }); }, ramp = (x0, x1, d0, y0, d1, y1, c, t) => { L.ramp(x0, x1, d0, y0, d1, y1, c, t); L.ramp(-x1, -x0, -d1, y1, -d0, y0, c, t); };
  const hang = (x, y, d) => { for (const s of [1, -1]) L.anchor(x * s, y, d * s, H - .8 - y); }, lift = (x, y, d, v) => { for (const s of [1, -1]) L.pad(x * s, y, d * s, [v[0] * s, v[1], v[2] * s]); }, prop = (m, x, y, d, r = 0, z) => { L.prop(m, x, y, d, r, z); L.prop(m, -x, y, -d, r + Math.PI, z); }, cube = (x, y, d, s, c, r) => { L.cube(x, y, d, s, c, r); L.cube(-x, y, -d, s, c, r); };
  return { L, T, ramp, hang, lift, prop, cube, spawns: S => { L.spawns = [...S, ...S.map(([x, y, d]) => [-x, y, -d])].map(([x, y, d]) => ({ p: [x, y, -d], yaw: Math.atan2(x, -d) })); } };
};
function foundry() {
  const { L, T, ramp, hang, lift, prop, cube, spawns } = duel('foundry', 'Foundry', 'Duel map. A raised deck, two sheds, two strongholds.', 32, 32, 26, { ring: 47, fly: [25, 15, 25] });
  for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) L.light(i * 21, 25.9, j * 21, 4, 2.3, 3.9, (i + j) % 2 ? [1, .95, .86] : [.88, .95, 1]);
  // the deck: walk under it, stand on it, or take the cap on top of the furnace
  L.b(-8, 8, 4.2, 5, -8, 8, 'white'); L.b(-2.5, 2.5, 0, 4.2, -2.5, 2.5, 'check'); L.b(-2.5, 2.5, 5, 10.4, -2.5, 2.5, 'check'); L.b(-3.6, 3.6, 10.4, 11, -3.6, 3.6, 'red'); for (const x of [-7.4, 7.4]) for (const d of [-7.4, 7.4]) L.b(x - .4, x + .4, 0, 4.2, d - .4, d + .4, 'dark');
  ramp(-6, -2, -21, 0, -8, 5, 'floor', 1); T(7.4, 8, 5, 6.2, -4, 5, 'blue'); T(1, 5, 5, 6.2, 7.4, 8, 'blue');
  // stronghold: a solid block with a step up, a wall to shoot over and a tall corner
  T(17, 32, 0, 4, 18, 32, 'blue'); T(13, 17, 0, 2, 25, 32, 'red'); T(19, 25, 4, 5.5, 18, 18.8, 'white'); T(27, 32, 4, 9.2, 27, 32, 'check');
  // shed: two doors and a window, and the roof is a way round
  T(-32, -17, 5, 5.8, 17, 32, 'white'); T(-18, -17, 0, 5, 18, 22, 'wall'); T(-18, -17, 3.4, 5, 22, 26, 'wall'); T(-18, -17, 0, 5, 26, 32, 'wall'); T(-32, -28, 0, 5, 17, 18, 'wall'); T(-28, -22, 0, 1.1, 17, 18, 'wall'); T(-28, -22, 3.6, 5, 17, 18, 'wall'); T(-22, -17, 0, 5, 17, 18, 'wall'); T(-28, -22, 1.1, 3.6, 17.44, 17.56, 'glass', { glass: true }); T(-26.5, -23, 0, 1.3, 23.5, 24.5, 'red');
  // walkways high on two walls, a lift to each, and boards to run along
  T(27, 32, 9.2, 10, -14, 21, 'white'); T(27, 27.5, 10, 11.1, -4, 5, 'blue'); lift(23.2, 0, -9, [4.4, 25.6, 0]); T(-14, -13, 1.4, 11, 8, 21, 'orange'); T(-32, -31.4, 6.4, 13, -13, 12, 'orange', { decal: true });
  T(-14, -8, 12.2, 13, -19, -13, 'red'); T(11, 13, 0, 26, -22, -20, 'white'); T(15, 21, 0, 1.4, -4, -3.2, 'red'); T(-5, 5, 0, 1.4, 25, 25.8, 'blue'); T(-1.2, 1.2, 0, 2.7, 15, 16, 'check');
  hang(8, 20, 17); hang(20, 19, -10); L.anchor(0, 21, 0, 4.2); cube(21.5, 0, 9, 1.7, 'red', .2); cube(23.4, 0, 9.5, 1.7, 'red', -.15); cube(22.4, 1.7, 9.2, 1.6, 'blue', .4); prop('Barrel', -20, 0, 29.5); prop('Barrel', -21, 0, 30.4); prop('Cone', 9, 0, 28); prop('Barrel', 5.4, 0, 5.6);
  for (const s of [1, -1]) { L.light(-24.5 * s, 4.98, 25 * s, 2.6, 1.4, 1.5, [1, .9, .74]); L.light(0, 4.18, 5.2 * s, 3, .8, .8, [.8, .92, 1]); }
  L.sign('FOUNDRY', 0, 17, 31.97, 2.6); L.sign('FOUNDRY', 0, 17, -31.97, 2.6, { ry: Math.PI });
  spawns([[22, 4, 25], [-25, 0, 28], [-29.5, 0, 2], [-9, 0, 27.5]]); L.target([[-6, 5, 4], [-6, 5, -4]], 2.4); L.target([[24, 4, 22], [24, 4, 28]], 2); L.target([[29.5, 10, -10], [29.5, 10, 14]], 2.8); L.target([[-24, 5.8, 20], [-24, 5.8, 29]], 2.4); L.target([[-12, 0, -26], [4, 0, -28]], 3); return L;
}
function canal() {
  const { L, T, ramp, hang, lift, prop, cube, spawns } = duel('canal', 'Canal', 'Duel map. Two banks, a bridge, and a low road under both.', 24, 40, 27, { start: [0, 4, -37], ring: 50, fly: [17, 16, 32] });
  for (let i = -1; i < 2; i += 2) for (let j = -2; j < 3; j++) L.light(i * 12, 26.9, j * 16, 3.8, 2.2, 3.7, j % 2 ? [.84, .93, 1] : [1, .96, .88]);
  // banks 4 m above the canal floor, each with a passage that comes up in the middle of the bank
  T(-24, -2.5, 0, 4, 14, 40, 'floor'); T(2.5, 24, 0, 4, 14, 40, 'floor'); T(-2.5, 2.5, 3.1, 4, 14, 22, 'floor'); ramp(-2.5, 2.5, 22, 0, 33, 4, 'floor', 1); T(-2.5, 2.5, 0, 4, 33, 40, 'floor'); T(-2.9, 2.9, 4, 4.9, 21.6, 22, 'blue');
  ramp(17, 21, 3, 0, 14, 4, 'floor', 1); T(-24, 24, 3.86, 4.02, 13.9, 14.02, 'trimC', { ghost: true });
  // the bridge, with a tower in its middle to fight around
  L.b(-2.5, 2.5, 3.2, 4, -14, 14, 'white'); L.b(-6, 6, 3.2, 4, -5, 5, 'white'); L.b(-3.4, 3.4, 0, 3.2, -3.4, 3.4, 'check'); L.b(-2, 2, 4, 9.4, -2, 2, 'check'); L.b(-3.2, 3.2, 9.4, 10, -3.2, 3.2, 'red'); T(5.4, 6, 4, 5.2, -2.5, 3.5, 'blue');
  // house on one side of each bank, crates on the other
  T(-23, -11, 8.6, 9.4, 20, 32, 'white'); T(-23, -22, 4, 8.6, 20, 32, 'wall'); T(-12, -11, 4, 8.6, 20, 24, 'wall'); T(-12, -11, 7.2, 8.6, 24, 28, 'wall'); T(-12, -11, 4, 8.6, 28, 32, 'wall'); T(-22, -20, 4, 8.6, 20, 21, 'wall'); T(-20, -14, 4, 5.1, 20, 21, 'wall'); T(-20, -14, 7.4, 8.6, 20, 21, 'wall'); T(-14, -12, 4, 8.6, 20, 21, 'wall'); T(-20, -14, 5.1, 7.4, 20.44, 20.56, 'glass', { glass: true }); T(-22, -18, 4, 8.6, 31, 32, 'wall'); T(-18, -15, 7.2, 8.6, 31, 32, 'wall'); T(-15, -12, 4, 8.6, 31, 32, 'wall');
  T(8, 13, 4, 6.4, 19, 24, 'red'); T(13, 18, 4, 8.4, 20.5, 25, 'blue'); T(7, 16, 4, 5.3, 30.5, 31.3, 'blue'); T(-9, -5, 4, 5.4, 17, 17.8, 'red'); T(-8.4, -7.6, 4, 27, 29, 29.8, 'white');
  // over the canal: long walkways, boards to run on, islands
  T(19.5, 24, 10.2, 11, -12, 27, 'white'); T(19.5, 20, 11, 12.1, -4, 6, 'blue'); lift(15.6, 0, -6, [4.4, 27.2, 0]); T(10.6, 11.6, 1.2, 10.5, -11, 6, 'orange'); T(-15, -10, 14.2, 15, -13, -7, 'red'); T(-17.5, -14, 0, 1.4, 2, 2.8, 'red'); T(-9.4, -8.2, 0, 2.6, -9, -5, 'blue');
  hang(0, 20, 20); hang(13, 19, 3); hang(-13, 20, 33); cube(14, 0, 10.6, 1.7, 'blue', .2); cube(12.2, 0, 11.2, 1.5, 'red', -.2); cube(-20.6, 4, 36, 1.8, 'red', .15); prop('Barrel', -13.4, 4, 29.6); prop('Barrel', -13.6, 4, 26.6 + 3.9); prop('Cone', 9.4, 4, 27); prop('Cone', -4.6, 0, 11.5);
  for (const s of [1, -1]) { L.light(-17 * s, 8.58, 26 * s, 2.4, 1.4, 1.4, [1, .9, .74]); L.light(0, 3.08, 18 * s, 1, 2.6, .7, [.8, .92, 1]); }
  L.sign('CANAL', 0, 17, 39.97, 2.8); L.sign('CANAL', 0, 17, -39.97, 2.8, { ry: Math.PI });
  spawns([[5, 4, 37], [-17, 4, 26], [21, 4, 16.5], [-20.5, 0, 6.5]]); L.target([[-10, 0, -10], [-10, 0, 9]], 2.6); L.target([[5, 4, 26], [5, 4, 20]], 2); L.target([[0, 10, -1.4], [0, 10, 1.4]], .8); L.target([[21.7, 11, -8], [21.7, 11, 22]], 3); L.target([[-17, 4, 23], [-17, 4, 29]], 2); L.target([[-14, 4, -36], [8, 4, -37]], 3); return L;
}

// The Colosseum: for blades only. A huge bowl of sand under the evening sun with the giant's sword in the middle and eight gates in a ring round it
// that you can run along, ramps up to a walkway all the way round, and the stands behind it. Bronze rings hang everywhere to swing from; nothing
// here hurts. Only what you can bump into is written down: the look of it is modelled and lit in Blender (tools/outside/colosseum.py reads these
// boxes and has the same numbers), the crowd is in colo.js. D is how far the round wall was moved outwards, everything on it keeps its size.
function colosseum() {
  const H = 46, N = 48, D = 33.3, TY = [0, 1, 2, 3, 4, 5, 3, 5, 4, 3, 2, 1], L = new Level('colosseum', 'Colosseum', { blurb: 'Blades only. Pick a melee weapon on the TV, swing from ring to ring, please the crowd.', melee: true, own: true, baked: true, sandbox: true, start: [0, 12.62, -30], yaw: Math.PI, pitch: .10, killY: -30, fog: [0xe6b58c, 0], ring: 76, fly: [50, 24, 50], lobby: { at: [0, 21, 46], sway: 24, look: [0, 9, 0] } }), C = L.colo = { axes: [], spikes: [], fires: [], seats: [] };
  L.b(-100, 100, -2, 0, -100, 100, 'sand', { noHook: true, sand: true }); L.b(-100, 100, H, H + 2, -100, 100, 'wall', { clip: true, noHook: true, noPortal: true });
  const seg = (r0, r1, y0, y1, o = {}, n = N) => { for (let i = 0; i < n; i++) { const a = i / n * Math.PI * 2, r = (r0 + r1) / 2; L.boxes.push({ pos: [Math.sin(a) * r, (y0 + y1) / 2, -Math.cos(a) * r], size: [2 * r1 * Math.tan(Math.PI / n) + .02, y1 - y0, r1 - r0], rot: [0, -a, 0], c: 'stone', ...o }); } };
  const pol = (deg, r) => [Math.sin(deg * Math.PI / 180) * r, Math.cos(deg * Math.PI / 180) * r];
  // the wall round the sand with the walkway on top, the wall behind that; nobody climbs into the crowd. High up hangs a ring on ropes
  seg(33 + D, 39.6 + D, 0, 6); seg(39.6 + D, 40.2 + D, 0, 7.5); seg(39.72 + D, 40.6 + D, 7.5, H, { clip: true, noHook: true, noWall: true, noClimb: true, noPortal: true }); seg(29.7, 30.3, 33.7, 34.3, { noPortal: true }, 24);
  // ten rows of people, with stairs, doors and twelve statues in between: [x, y, z, facing, luck]
  for (let k = 0; k < 10; k++) for (let i = 0; i < N; i++) { const r = 40.98 + D + k * 1.1, w = 2 * r * Math.tan(Math.PI / N), a = i / N * Math.PI * 2, n = Math.round(w / 1.22), m = TY[i % 12]; for (let j = 0; j < n; j++) { const s = Math.sin(i * 91.7 + k * 47.3 + j * 12.9) * 4375.5, q = s - Math.floor(s), u = ((j + .5) / n - .5) * w + (q - .6) * .3; if (q < .34 || Math.abs(u - (i % 2 ? -w : w) / 2) < 1.45 || (m === 1 || m === 5) && k > 1 && k < 7 && Math.abs(u) < 2.2 || m === 3 && k < 6 && Math.abs(u) < 3.5) continue; C.seats.push([Math.sin(a) * r + Math.cos(a) * u, 7.1 + k * .8, -Math.cos(a) * r + Math.sin(a) * u, Math.atan2(Math.sin(a), -Math.cos(a)), q]); } }
  // the middle: two round steps, a giant's sword half as big again as a house. You can stand on its guard and on its pommel
  const clip = (x0, x1, y0, y1, d0, d1, o) => { const f = y => 1.15 + (y - 1.15) * 1.5; L.b(x0 * 1.5, x1 * 1.5, f(y0), f(y1), d0 * 1.5, d1 * 1.5, 'stone', { noPortal: true, ...o }); }, round = (R, y0, y1) => { for (let i = 0; i < 8; i++) L.boxes.push({ pos: [0, (y0 + y1) / 2, 0], size: [2 * R * Math.tan(Math.PI / 16), y1 - y0, 2 * R], rot: [0, -i * Math.PI / 8, 0], c: 'stone' }); }; round(10.5, 0, .55); round(6.9, .55, 1.15);
  clip(-.92, .92, 1.15, 10.8, -.24, .24); clip(-2.75, 2.75, 10.72, 11.3, -.42, .42); clip(-.45, .45, 11.3, 14.5, -.45, .45); clip(-1.5, 1.5, 1.15, 1.75, -1.4, 1.4);
  const rampX = (d0, d1, x0, y0, x1, y1, t = 1) => { const a = Math.atan2(y1 - y0, x1 - x0), W = Math.hypot(x1 - x0, y1 - y0); L.boxes.push({ pos: [(x0 + x1) / 2 + Math.sin(a) * t / 2, (y0 + y1) / 2 - Math.cos(a) * t / 2, -(d0 + d1) / 2], size: [W, t, d1 - d0], rot: [0, 0, a], c: 'stone' }); };
  const at = (k, a, o) => [[a, o], [o, -a], [-a, -o], [-o, a]][k], fire = (x, y, d, s = 1) => C.fires.push([x, y + 1.38 * s, -d, s]), no = { noPortal: true };
  // a box anywhere round the middle: deg clockwise, a sideways, o outwards
  const box = (deg, a0, a1, y0, y1, o0, o1, e) => { if (deg % 90 === 0) { const p = at(deg / 90, a0, o0), q = at(deg / 90, a1, o1); return L.b(Math.min(p[0], q[0]), Math.max(p[0], q[0]), y0, y1, Math.min(p[1], q[1]), Math.max(p[1], q[1]), 'stone', e); } const t = deg * Math.PI / 180, a = (a0 + a1) / 2, o = (o0 + o1) / 2; L.boxes.push({ pos: [a * Math.cos(t) + o * Math.sin(t), (y0 + y1) / 2, a * Math.sin(t) - o * Math.cos(t)], size: [a1 - a0, y1 - y0, o1 - o0], rot: [0, -t, 0], c: 'stone', ...e }); };
  for (let j = 0; j < 8; j++) { // the ring of gates, a bronze ring hanging in each
    const g = j * 45; for (const s of [-1, 1]) { box(g, s * 8.3 - 1.02, s * 8.3 + 1.02, 0, 10.7, 28.98, 31.02, no); box(g, s * 8.3 - 1.4, s * 8.3 + 1.4, 10.65, 11, 28.6, 31.4, no); }
    box(g, -10, 10, 11, 12.3, 28.7, 31.3); box(g, -10.15, 10.15, 12.3, 12.62, 28.55, 31.45); { const [x, d] = pol(g, 30); L.anchor(x, 7.9, d); }
    { const [x, d] = pol(g + 22.5, 46); box(g + 22.5, -3.2, 3.2, 13.1, 13.5, 42.8, 49.2); } // a wooden platform on four chains
  }
  for (let k = 0; k < 4; k++) {
    const B = (a0, a1, y0, y1, o0, o1, e) => box(k * 90, a0, a1, y0, y1, o0, o1, e), P = (a, o) => at(k, a, o), r0 = 18.6 + D, r1 = 30 + D;
    // the ramp up to the walkway, filled in underneath
    [() => L.ramp(-3.2, 3.2, r0, 0, r1, 6, 'stone', 1), () => rampX(-3.2, 3.2, r0, 0, r1, 6), () => L.ramp(-3.2, 3.2, -r1, 6, -r0, 0, 'stone', 1), () => rampX(-3.2, 3.2, -r1, 6, -r0, 0)][k](); B(-3.2, 3.2, 0, 5.99, r1, r1 + 3.4); for (let i = 1; i < 6; i++) B(-3.2, 3.2, 0, i - .03, r0 + i * 1.9, r0 + (i + 1) * 1.9); B(-3.2, -2.8, 6, 7, r1, r1 + 2.8); B(2.8, 3.2, 6, 7, r1, r1 + 2.8);
    // two walls of planks to run along
    for (const [x, y] of [[0, 18], [21, 24]]) { B(-7.6 + x, -6.6 + x, 1.3, 8.4, 20 + y, 30 + y); for (const o of [20.2, 24.8, 29.4]) B(-7.4 + x, -6.8 + x, 0, 1.3, o + y, o + .4 + y, no); }
    { // a tower in every corner: a step, a block, a taller block with a fire
      const q = 17.5; B(15.5 + q, 23 + q, 0, 4.2, 15.5 + q, 23 + q); B(15.3 + q, 23.2 + q, 4.2, 4.5, 15.3 + q, 23.2 + q); B(18.6 + q, 23.2 + q, 4.5, 8.2, 18.6 + q, 23.2 + q); B(12.6 + q, 15.4 + q, 0, 2.2, 18 + q, 22.4 + q); const p = P(20.9 + q, 20.9 + q); fire(p[0], 8.2, p[1], 1.25); B(20.1 + q, 21.7 + q, 8.2, 9.9, 20.1 + q, 21.7 + q, { noPortal: true, noHook: true }); }
    { const t = 1.41; for (const [a, b] of [[P(11.6, 11.6), P(21.2, 21.2)], [P(0, 44), P(0, 30)]]) L.pad(a[0], 0, a[1], [(b[0] - a[0]) / t, 28, (b[1] - a[1]) / t]); } // up onto the gates
    // two wooden scaffolds, two fallen columns, crates
    for (const [a0, a1, o0, o1, y] of [[-32, -27, 44, 49, 9.9], [46, 50, 15, 20, 12.9]]) { B(a0, a1, y - .5, y, o0, o1); for (const a of [a0 + .15, a1 - .55]) for (const o of [o0 + .15, o1 - .55]) B(a, a + .4, 0, y - .5, o, o + .4, no); }
    for (const [x, y] of [[0, 2], [38.2, 43.2]]) B(-14.9 + x, -13.5 + x, 0, 1.45, 9.4 + y, 14.2 + y); for (const [x, y] of [[0, 33], [10, -9]]) B(3.6 + x, 6.6 + x, 0, 1.35, 26.2 + y, 27.4 + y);
    for (const [x, o] of [[30, 50], [-17, 56]]) { // a tall column with a soldier on top and an arm to each side, a ring on both
      B(x - 1.6, x + 1.6, 0, 2.6, o - 1.6, o + 1.6); B(x - .95, x + .95, 2.6, 15, o - .95, o + .95); B(x - 1.45, x + 1.45, 15, 15.8, o - 1.45, o + 1.45); B(x - .7, x + .7, 15.8, 20.2, o - .7, o + .7, no); B(x - 3.8, x + 3.8, 13.3, 13.7, o - .2, o + .2, no); for (const s of [-1, 1]) { const [px, d] = P(x + s * 3.4, o); L.anchor(px, 11.6, d); } }
    for (const s of [-37.5, -7.5, 7.5, 37.5]) { const [x2, d2] = P(...pol(s, 34.6 + D)); fire(x2, 6, d2); L.b(x2 - .6, x2 + .6, 6, 7.5, d2 - .6, d2 + .6, 'stone', { noPortal: true, noHook: true }); } // fires over the doors
  }
  // rings on long ropes, always right under one of the ropes that hold up the big ring; none in front of the TV
  L.anchor(0, 27, 0); for (let j = 0; j < 8; j++) { const [x, d] = pol(22.5 + j * 45, 17); L.anchor(x, 19, d); }
  for (let j = 0; j < 12; j++) for (const [g, r, y] of [[7.5, 40, j % 2 ? 17 : 21], [22.5, 53, j % 2 ? 20 : 16], [7.5, 63, j % 2 ? 19 : 15]]) { const q = g + j * 30; if (Math.abs(q - 180) < 10) continue; const [x, d] = pol(q, r); L.anchor(x, y, d); }
  // on the sand, just outside the ring of gates. Everybody looks at the sword
  L.spawns = [0, 1, 2, 3].flatMap(k => [at(k, -13, 43), at(k, 29, 29)]).map(([x, d]) => ({ p: [x, 0, -d], yaw: Math.atan2(x, -d) }));
  L.tv = { pos: [0, 19.2, 71.6], tilt: -.10, scale: .8 }; L.dummies = { pos: [0, 18.6, -71.6], tilt: .10, yaw: Math.PI, scale: .8 }; /* in front of the invisible wall, or no click reaches them */ for (let i = 0; i < 12; i++) L.targets.push({ path: [[0, 0, -20]], speed: 0, slot: true }); L.spots = [[0, 15], [-15, 1], [15, -1], [0, -15], [-19, 18], [19, -18], [22, 3], [-22, -4], [5, 40], [-5, -40], [40, 6], [-36, -16], [17, -40], [-17, 40]];
  return L;
}

function menu() {
  const L = new Level('menu', 'menu', { start: [0, 0, 0], hidden: true, fog: [0x26323f, .012] });
  L.room(-11, 11, 0, 9.5, -3, 14, { skip: 'B', floor: 'floor', top: 'white' });
  L.gate(14, -11, 11, 0, 9.5, -3.2, 3.2, 3.2, 6.3, { frame: 'trimC' });
  L.room(-7, 7, 0, 9.5, 15, 26, { skip: 'F', floor: 'floor' });
  L.cube(-6.4, 0, 9.6, 1.9, 'blue', .12); L.cube(-4.2, 0, 9.1, 1.9, 'blue', -.2); L.cube(-5.5, 1.9, 9.4, 1.9, 'blue', .3);
  L.cube(3, 0, 20, 2, 'red', .3); L.anchor(0, 5.7, 20.5, 3);
  L.prop('Bolt', .9, 0, 7, Math.PI, 1.5); L.prop('Desk', 5.4, 0, 6.6, -.22, 1.25); L.prop('Monitor', 5.2, 1.13, 6.7, -.22, 1.25); L.prop('Keyboard', 5.1, 1.13, 5.95, -.22, 1.2);
  L.prop('Cone', -8.7, 0, 11.5); L.prop('Barrel', 9.4, 0, 12.4); 
  L.lights2([-4.5, 4.5], 9.4, 2, 12, 7, 2.6, 1.3, .3); L.lights2([-2.2, 2.2], 9.4, 19, 24, 5, 1.6, 1, .3);
  return L;
}
// Coordinates are rounded because Math.sin and friends differ in the last digit between Node and browsers, which would invalidate the pre-baked lightmaps.
const r5 = a => a.map(n => typeof n === 'number' ? Math.round(n * 1e5) / 1e5 + 0 : n), tidy = f => () => { const L = f(); for (const b of L.boxes) { b.pos = r5(b.pos); b.size = r5(b.size); if (b.rot) b.rot = r5(b.rot); } for (const l of L.lights) { l.pos = r5(l.pos); l.size = r5(l.size); l.p = r5([l.p])[0]; } return L; };
export const makers = Object.fromEntries(Object.entries({ first, warehouse, shaft, overtime, sandbox, range, arena, crossroads, skyline, fairground, foundry, canal, colosseum, menu }).map(([k, f]) => [k, tidy(f)]));
export const order = ['first', 'warehouse', 'shaft', 'overtime', 'sandbox', 'range', 'colosseum', 'fairground', 'foundry', 'canal'], MAPS = ['arena', 'crossroads', 'skyline', 'fairground', 'foundry', 'canal'], ROOMS = [...MAPS, 'colosseum']; // MAPS: what a multiplayer room can choose from
