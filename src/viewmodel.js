// First-person arms, grapple gun and pistol, drawn over the world. Springs for feel, keyframe tracks for the reload.
import * as T from 'three';
import { Hand, Track, solid } from './rig.js'; import { Puffs } from './rockets.js'; import { STAR } from './star.js'; import { PlasmaGun } from './vmplasma.js'; import { dress } from './plasma.js';
const damp = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-k * dt)), cl = T.MathUtils.clamp, V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), Q = (x, y, z, o = 'YXZ') => new T.Quaternion().setFromEuler(new T.Euler(x, y, z, o));
class Spring { constructor(k, c) { this.k = k; this.c = c; this.x = 0; this.v = 0; } step(dt, t = 0) { dt = Math.min(dt, .033); for (let i = 0; i < 3; i++) { this.v += ((t - this.x) * this.k - this.v * this.c) * dt / 3; this.x += this.v * dt / 3; } return this.x; } }
// free-hand poses: wrist position, euler, curl, thumb
const POSE = {
  air: [[-.36, -.22, -.48], [.75, .2, -.35], .26, .1],
  wall: [[-.40, -.09, -.54], [1.02, .12, -1.32], .06, -.2], slide: [[-.40, -.33, -.42], [.15, .5, .25], .2, .1], climb: [[-.21, -.02, -.42], [1.15, -.05, .05], .16, 0], mantle: [[-.19, -.17, -.48], [.2, -.12, .1], .25, .1], swing: [[-.37, -.20, -.44], [.9, .3, -.6], .42, .2], down: [[-.4, -.8, -.3], [0, 0, 0], .8, .5],
};
// closed fist, posed on the rig in Blender: fingers rolled in, thumb locked across the first two
const FIST = [[1.42, 1.72, 1.05, .05], [1.45, 1.74, 1.05, .02], [1.45, 1.74, 1.05, -.02], [1.40, 1.72, 1.05, -.06], [.40, .111, 1.397, .1175]];
// Left arm as two bones swinging from the shoulder. swing: -1 behind .. 1 in front; run: 0 standing .. 1 sprinting
const armPose = (swing, run, lag, breath, side) => {
  const f = swing * .5 + .5, still = 1 - run, off = side < 0 ? still : 0; // at rest the right arm hangs a touch lower and further back, so the two are not mirror images
  const th = .42 + breath * .018 - off * .04 + run * (-.35 + swing * .60), fl = 1.86 - off * .04 + run * (-.22 + swing * .30) + breath * .012, sh = [-.268 - run * .067, -.112 + breath * .004 - off * .008 + run * .032, -.150];
  const E = V(sh[0] - .035, sh[1] - .27 * Math.cos(th), sh[2] - .27 * Math.sin(th)), a = th + fl, inn = -.13 + run * (.19 + f * .13), F = V(inn, -Math.cos(a), -Math.sin(a)).normalize(), p = E.clone().addScaledVector(F, .255);
  F.applyAxisAngle(V(1, 0, 0), lag * run * .16 - .10 - still * .24).normalize(); // the wrist trails the forearm a little, and droops at rest
  const back = V(-.62 + still * .50, .74 + still * .2, .36), z = F.clone().negate(), y = back.addScaledVector(z, -back.dot(z)).normalize(), x = V().crossVectors(y, z); return { p, E, q: new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x, y, z)) };
};
export const RELOAD = { out: .20, in: .86, back: 1.22, rack: 1.34, dur: 1.38, durEmpty: 1.92 };
const G1 = [[0, [0, 0, 0, 0, 0, 0]], [.20, [-.078, .098, -.030, .36, .22, -.56], 'o'], [.32, [-.082, .108, -.030, .41, .24, -.62]], [.80, [-.084, .100, -.030, .37, .24, -.56]], [.865, [-.080, .126, -.036, .47, .22, -.50], 'o']];
const GUNP = new Track(...G1, [1.0, [-.066, .092, -.026, .28, .18, -.36]], [1.38, [0, 0, 0, 0, 0, 0]]);
const GUNE = new Track(...G1, [1.12, [-.092, .072, -.020, .16, .42, .34]], [1.22, [-.092, .070, -.016, .15, .42, .36]], [1.33, [-.086, .062, .010, .22, .42, .38], 'i'], [1.39, [-.090, .074, -.044, .07, .38, .28], 'o'], [1.52, [-.074, .060, -.026, .10, .30, .18]], [1.92, [0, 0, 0, 0, 0, 0]]);
// new magazine relative to its seat: x, distance along the well, z, then rotation
const MAGP = new Track([.36, [-.20, -.34, .16, .5, .4, .55]], [.62, [-.018, -.176, .012, .10, .06, .10], 'o'], [.71, [0, -.128, 0, 0, 0, 0]], [.79, [0, -.070, 0, 0, 0, 0], 'l'], [.86, [0, .0015, 0, 0, 0, 0], 'i'], [.90, [0, 0, 0, 0, 0, 0]]);
const HANDW = new Track([.05, [0]], [.36, [1]], [.92, [1]], [1.30, [0]]), HANDWE = new Track([.05, [0]], [.36, [1]], [1.42, [1]], [1.80, [0]]), RACKW = new Track([.90, [0]], [1.12, [1]]);

// ── rifle: rock the old magazine out, hook the new one in at the front and rock it home; when empty, reach over and pull the handle
export const RELOAD_AK = { out: .38, in: 1.10, back: 1.56, rack: 1.70, dur: 1.62, durEmpty: 2.26 };
const A1 = [[0, [0, 0, 0, 0, 0, 0]], [.20, [-.052, .066, .012, .20, .20, -.40], 'o'], [.31, [-.058, .052, .000, .13, .23, -.47]], [.42, [-.048, .078, .012, .25, .17, -.36], 'o'], [.72, [-.052, .070, .010, .21, .19, -.40]], [.96, [-.054, .064, .006, .18, .21, -.43]], [1.09, [-.050, .062, .004, .16, .21, -.42], 'i'], [1.13, [-.044, .090, .012, .29, .16, -.33], 'o']];
const AKP = new Track(...A1, [1.28, [-.036, .054, .008, .15, .12, -.22]], [1.62, [0, 0, 0, 0, 0, 0]]);
const AKE = new Track(...A1, [1.42, [-.062, .030, -.020, .06, .26, .50]], [1.55, [-.064, .030, -.018, .05, .27, .54]], [1.68, [-.056, .020, .022, .13, .27, .56], 'i'], [1.735, [-.060, .040, -.040, -.03, .22, .42], 'o'], [1.90, [-.040, .026, -.014, .05, .15, .24]], [2.26, [0, 0, 0, 0, 0, 0]]);
// magazine against its seat: x, y, z, rock angle about the front lug, then yaw and roll
const AKM = new Track([.24, [0, 0, 0, 0, 0, 0]], [.36, [0, -.004, -.004, .50, 0, 0], 'i'], [.48, [-.050, -.17, .010, .62, .1, .2], 'o'], [.62, [-.17, -.40, .12, .5, .3, .5]], [.70, [-.17, -.40, .12, .5, .3, .5]], [.90, [-.014, -.062, .000, .60, .05, .06], 'o'], [1.00, [0, -.005, -.003, .52, 0, 0]], [1.10, [0, 0, 0, 0, 0, 0], 'i']);
const AKH = new Track([.02, [0]], [.20, [1]], [1.18, [1]], [1.46, [0]]), AKHE = new Track([.02, [0]], [.20, [1]], [1.16, [1]], [1.45, [2]], [1.78, [2]], [2.10, [0]]); // left hand: 0 on the handguard, 1 on the magazine, 2 on the charging handle

// ── launcher: it rolls over, the lid springs open, the left hand lowers a rocket in from above, presses it home and swings the lid shut
export const RELOAD_RL = { open: .20, up: .42, slide: .82, in: .94, again: 1.04, loop: .24, shut: 1.32, ready: 1.44, dur: 1.80 };
const L0 = [-.090, .044, -.120, .20, .80, .50], L1 = [-.090, .024, -.120, .15, .80, .48], ZERO = [0, 0, 0, 0, 0, 0];
const RLP = new Track([0, ZERO], [.20, L0], [.90, L0], [.955, L1, 'o'], [1.04, L0], [1.20, [-.088, .043, -.116, .21, .77, .46]], [1.325, [-.080, .012, -.104, .12, .66, .34], 'i'], [1.42, [-.066, .020, -.084, .12, .52, .28], 'o'], [1.80, ZERO]);
// the rocket against its seat: x, y, z, then nose up/down, turn, roll
const RKT = new Track([.38, [-.34, -.36, -.02, .60, .30, .5]], [.60, [-.150, .092, .012, .34, .24, .16], 'o'], [.75, [-.012, .118, .050, -.46, .06, .02]], [.85, [0, .040, .012, -.20, 0, 0]], [.94, [0, 0, 0, 0, 0, 0], 'i']);
const LIDP = new Track([1.16, [2.0]], [1.325, [0], 'i']);

// ── the punch: a blink of wind-up, the arm shoots out and overshoots, hangs there for the hit, then swings home
// wrist x, y, z, then pitch, yaw, roll, then size
const PUNCH = [
  new Track([0, [-.34, -.27, -.22, .35, .10, .70, 1.10]], [.018, [-.36, -.26, -.15, .30, .05, .90, 1.10]], [.052, [-.075, -.118, -.44, .34, -.30, .20, 1.42], 'i'], [.085, [-.040, -.088, -.52, .30, -.30, .02, 1.46], 'o'], [.17, [-.062, -.112, -.45, .34, -.30, .12, 1.38]], [.30, [-.20, -.25, -.36, .36, -.05, .45, 1.18]], [.52, [-.33, -.36, -.34, .40, .20, .60, 1.02]]),
  new Track([0, [-.36, -.36, -.20, .60, .15, 1.2, 1.10]], [.018, [-.39, -.38, -.13, .65, .15, 1.4, 1.10]], [.052, [-.100, -.105, -.43, .42, -.24, .80, 1.42], 'i'], [.085, [-.020, -.055, -.50, .38, -.24, .62, 1.46], 'o'], [.17, [.000, -.080, -.44, .38, -.26, .58, 1.38]], [.30, [-.16, -.24, -.36, .40, -.15, .70, 1.18]], [.52, [-.33, -.36, -.34, .40, .20, .60, 1.02]])];
const PUNW = new Track([0, [0]], [.022, [1]], [.27, [1]], [.50, [0]]), PUNL = new Track([0, [0]], [.018, [-.35]], [.075, [1], 'o'], [.20, [.75]], [.48, [0]]);

const SWT = new Track([0, [-1.5]], [.030, [-1.95]], [.125, [1.35], 'l'], [.21, [1.95], 'o'], [.30, [1.75]], [.50, [.2]]);
export class ViewModel {
  constructor(models, env) {
    this.scene = new T.Scene(); this.scene.environment = env; this.scene.environmentIntensity = .62; this.cam = new T.PerspectiveCamera(58, 1, .01, 10); this.scene.add(this.cam);
    const s = new T.DirectionalLight(0xfff2e0, 1.5); s.position.set(-.5, 2, .9); const rim = new T.DirectionalLight(0x9fd0ff, .8); rim.position.set(1.5, .6, -1.2); this.scene.add(s, rim, new T.HemisphereLight(0xbcd6ff, 0x3a3036, .7));
    // grapple
    this.gun = models.Gun.clone(); this.scene.add(this.gun); this.gun.scale.setScalar(.86); const g = n => this.gun.getObjectByName(n); this.drum = g('Drum'); this.trig = g('Trigger'); this.needle = g('Needle'); this.hook = g('Hook'); this.hookZ = this.hook.position.z; this.claws = [0, 1, 2, 3].map(i => g('Claw' + i)); this.muzzle = this.hook.position.clone();
    // pistol
    this.pis = models.Pistol.clone(); this.scene.add(this.pis); this.pis.scale.setScalar(1.06); const p = n => this.pis.getObjectByName(n); this.slide = p('PSlide'); this.ptrig = p('PTrigger'); this.hammer = p('PHammer'); this.mag = p('PMag'); this.magSeat = this.mag.position.clone(); this.magQ = this.mag.quaternion.clone(); this.magUp = V(0, 1, 0).applyQuaternion(this.magQ); this.pmuz = p('PMuzzle').position.clone(); this.pport = p('PPort').position.clone();
    // rifle
    this.ak = models.AK.clone(); this.scene.add(this.ak); this.ak.scale.setScalar(1.0); const ap = n => this.ak.getObjectByName(n); this.akBolt = ap('AKBolt'); this.akTrig = ap('AKTrigger'); this.akMag = ap('AKMag'); this.akSeat = this.akMag.position.clone(); this.akMuz = ap('AKMuzzle').position.clone(); this.akPort = ap('AKPort').position.clone(); this.boltT = 1; this.carry = 0; this.sinceShot = 9;
    // portal gun
    this.pg = models.PortalGun.clone(); this.scene.add(this.pg); this.pg.scale.setScalar(.80); this.pg.traverse(o => { if (o.isMesh && o.material.name === 'white') { o.material = o.material.clone(); o.material.color.multiplyScalar(.52); o.material.roughness = .32; } }); const pp = n => this.pg.getObjectByName(n); this.pgTrig = pp('PGTrigger'); this.pgClaws = [0, 1, 2].map(i => pp('PGClaw' + i)); this.pgMuz = pp('PGMuzzle').position.clone(); this.pgGlow = new T.MeshBasicMaterial({ color: new T.Color(.5, 1.6, 4) }); pp('PGCore').traverse(o => { if (o.isMesh) o.material = this.pgGlow; }); this.pgCol = new T.Color(0x2d8cff); this.pgHeat = 0; this.pgOpen = 0;
    // sword: in this holder the blade points up and the edge faces away, like a fist around a pole
    this.sw = new T.Group(); const blade = models.Sword.clone(); blade.rotation.x = Math.PI / 2; this.sw.add(blade); this.scene.add(this.sw); this.swT = 9; this.swA = 0; this.poise = 0; this.poK = 0;
    this.drop = this.mag.clone(); this.drop.visible = false; this.drop.scale.setScalar(1.06); this.scene.add(this.drop); this.dropV = V(); this.dropW = V(); this.pisDrop = this.drop; this.akDrop = this.akMag.clone(); this.akDrop.visible = false; this.scene.add(this.akDrop);
    // launcher, the rocket sitting in it and the one in the hand
    const K = this.rl = models.Launcher.clone(); this.scene.add(K); const lp = n => K.getObjectByName(n); this.rlLid = lp('LLid'); this.rlTrig = lp('LTrigger'); this.rlSeat = lp('LSeat').position.clone(); this.rlMuz = lp('LMuzzle').position.clone(); this.rlRear = lp('LRear').position.clone(); this.rlGlow = new T.MeshBasicMaterial({ color: new T.Color(.4, 1.6, 2.4) }); lp('LLight').traverse(o => { if (o.isMesh) o.material = this.rlGlow; }); this.rkIn = models.Rocket.clone(); this.rkHand = models.Rocket.clone(); K.add(this.rkIn, this.rkHand); this.rkHand.visible = false; this.lidA = 0; this.rlPulse = 0; this.puffs = new Puffs(this.scene, 70, .05); this.wisp = 0;
    dress(models.Plasma); this.plas = new PlasmaGun(this, models); this.pl = this.plas.K; this.rigHands(models.ArmL); this.makeFlash(); this.makePunch(); this.pT = 9; this.pV = 0; this.pHit = 0; this.pHT = 9;
    this.sx = new Spring(150, 17); this.sy = new Spring(150, 17); this.dip = new Spring(190, 17); this.kick = new Spring(260, 17); this.roll = new Spring(90, 13); this.hk = new Spring(420, 20); this.rec = new Spring(340, 24); this.recR = new Spring(300, 20); this.pop = new Spring(170, 15);
    this.draw = 1; this.shown = undefined; this.phase = 0; this.open = 0; this.spin = 0; this.slideX = 0; this.slideT = 1; this.ads = 0; this.time = 0; this.flashT = 0;
  }
  rigHands(arm) {
    this.scene.updateMatrixWorld(true); const zq = new T.Quaternion().setFromAxisAngle(V(0, 0, 1), -Math.PI / 2);
    const grip = (root, pos, yaw, pitch, box, trigTip, trigMid, thumbMid, thumbTip) => {
      const h = new Hand(arm, -1); root.add(h.o); h.o.position.set(...pos); h.o.quaternion.copy(Q(pitch, yaw, 0)).multiply(zq); root.updateMatrixWorld(true);
      const st = Hand.flat(.1); const pose = h.wrap(root, [box], st, [0, 1, 2]); h.reach(root, 3, V(...trigMid), V(...trigTip), pose); h.err = h.reach(root, 4, V(...thumbMid), V(...thumbTip), pose, [[-.9, 1.6], [-.4, 1.4], [-.4, 1.4], [-1.6, 1.9]]); h.grip = pose.map(f => f.slice());
      const pull = pose.map(f => f.slice()); pull[3][1] += .16; pull[3][2] += .16; h.pull = pull; h.apply(h.grip); return h;
    };
    this.Rg = grip(this.gun, [.0400, -.0465, .0840], .22, -.16, solid([0, -.056, .012], [.0165, .055, .0235], .006, -.297), [-.003, -.006, -.0560], [.0215, -.010, -.0420], [-.0250, -.0060, .0180], [-.0265, -.0080, -.0090]);
    this.Rp = grip(this.pis, [.0390, -.0555, .0845], .22, -.14, solid([0, -.058, .0095], [.0150, .052, .0275], .006, -.27), [-.003, -.0150, -.0710], [.0215, -.0185, -.0555], [-.0225, -.0110, .0190], [-.0245, -.0070, -.0080]);
    this.Rq = grip(this.pg, [.0400, -.0465, .0840], .22, -.16, solid([0, -.056, .012], [.0165, .055, .0235], .006, -.297), [-.003, -.006, -.0560], [.0215, -.010, -.0420], [-.0250, -.0060, .0180], [-.0265, -.0080, -.0090]);
    this.Ra = grip(this.ak, [.0390, -.0575, .0845], .22, -.14, solid([0, -.058, .0095], [.0150, .052, .0275], .006, -.27), [-.003, -.0150, -.0710], [.0215, -.0185, -.0555], [-.0225, -.0130, .0190], [-.0245, -.0085, -.0080]);
    this.Rl = grip(this.rl, [.0390, -.0575, .0845], .22, -.14, solid([0, -.058, .0095], [.0150, .052, .0275], .006, -.27), [-.003, -.0150, -.0710], [.0215, -.0185, -.0555], [-.0225, -.0130, .0190], [-.0245, -.0085, -.0080]);
    { const h = this.Rs = new Hand(arm, -1), w = this.sw; w.add(h.o); h.o.position.set(.0380, .0020, .0740); h.o.quaternion.copy(Q(-.14, .22, 0)).multiply(zq); w.updateMatrixWorld(true); const p = h.wrap(w, [solid([0, 0, 0], [.0135, .12, .0205], .006)], Hand.flat(.1), [0, 1, 2, 3]); h.reach(w, 4, V(-.0225, .040, .0095), V(-.0225, .044, -.0175), p, [[-.9, 1.6], [-.4, 1.4], [-.4, 1.4], [-1.6, 1.9]]); h.grip = p.map(f => f.slice()); h.apply(h.grip); }
    this.L = new Hand(arm, 1); this.scene.add(this.L.o); this.Rh = new Hand(arm, -1); this.scene.add(this.Rh.o); for (const h of [this.L, this.Rh]) { h.p = V(-.4, -.8, -.3); }
    // left hand on the magazine (palm under the base plate) and over the slide, solved against the real shapes
    const S = this.Lsolve = {}, tmp = new T.Group(), h = this.L; this.scene.add(tmp); this.scene.remove(h.o); tmp.add(h.o); const PI = Math.PI;
    h.o.position.set(-.0585, -.1445, .030); h.o.quaternion.copy(Q(0, -1.12, 0)).multiply(new T.Quaternion().setFromAxisAngle(V(0, 0, 1), PI)); tmp.updateMatrixWorld(true); S.mag = { p: h.o.position.clone(), q: h.o.quaternion.clone(), pose: h.wrap(tmp, [solid([0, -.058, 0], [.0125, .062, .021], .002)], Hand.flat(.15), [0, 1, 2, 3], .001) }; h.reach(tmp, 4, V(-.0200, -.105, -.018), V(-.0175, -.083, -.014), S.mag.pose, [[-1, 1.6], [-.4, 1.4], [-.4, 1.4], [-1.6, 1.9]]); S.mag.pose = h.cur.map(f => f.slice()); S.push = Hand.flat(.16, .1);
    h.o.position.set(-.0700, .0640, .0230); h.o.quaternion.copy(Q(0, -PI / 2 + .12, 0)).multiply(new T.Quaternion().setFromAxisAngle(V(0, 0, 1), -.10)); tmp.updateMatrixWorld(true); S.rack = { p: h.o.position.clone(), q: h.o.quaternion.clone(), pose: h.wrap(tmp, [solid([0, .0295, 0], [.0136, .0165, .09], .002)], Hand.flat(.1), [0, 1, 2, 3]) }; h.reach(tmp, 4, V(-.0310, .034, .0450), V(-.0235, .026, .0260), S.rack.pose, [[-1, 1.6], [-.4, 1.4], [-.4, 1.4], [-1.6, 1.9]]); S.rack.pose = h.cur.map(f => f.slice());
    // rifle: cradle the handguard, wrap the magazine from the left, hook the charging handle from above
    h.o.position.set(-.0560, -.0050, -.1830); h.o.quaternion.copy(Q(.10, -1.02, 0)).multiply(new T.Quaternion().setFromAxisAngle(V(0, 0, 1), PI - .10)); tmp.updateMatrixWorld(true); S.guard = { p: h.o.position.clone(), q: h.o.quaternion.clone(), pose: h.wrap(tmp, [solid([0, .0385, -.225], [.0205, .0185, .07], .008)], Hand.flat(.12), [0, 1, 2, 3], .0005) }; h.reach(tmp, 4, V(-.0330, .0230, -.2280), V(-.0290, .0440, -.2420), S.guard.pose, [[-1, 1.6], [-.4, 1.4], [-.4, 1.4], [-1.6, 1.9]]); S.guard.pose = h.cur.map(f => f.slice());
    h.o.position.set(-.0400, -.1020, .0890); h.o.quaternion.copy(Q(.30, -.20, 0)).multiply(new T.Quaternion().setFromAxisAngle(V(0, 0, 1), PI / 2)); tmp.updateMatrixWorld(true); S.akmag = { p: h.o.position.clone(), q: h.o.quaternion.clone(), pose: h.wrap(tmp, [solid([0, -.0874, .0135], [.0116, .07, .0285], .003, .35)], Hand.flat(.12), [0, 1, 2, 3]) }; h.reach(tmp, 4, V(-.0120, -.0420, .0560), V(.0130, -.0420, .0490), S.akmag.pose, [[-1, 1.6], [-.4, 1.4], [-.4, 1.4], [-1.6, 1.9]]); S.akmag.pose = h.cur.map(f => f.slice());
    h.o.position.set(-.0560, .0900, -.0800); h.o.quaternion.copy(Q(0, -PI / 2 + .10, 0)).multiply(new T.Quaternion().setFromAxisAngle(V(0, 0, 1), -.12)); tmp.updateMatrixWorld(true); S.pull = { p: h.o.position.clone(), q: h.o.quaternion.clone(), pose: h.wrap(tmp, [solid([0, .055, -.08], [.0160, .0115, .10], .002), solid([.028, .049, -.098], [.013, .0062, .0062], .002)], Hand.flat(.1), [0, 1, 2, 3]) }; h.reach(tmp, 4, V(-.0260, .070, -.050), V(-.0100, .072, -.046), S.pull.pose, [[-1, 1.6], [-.4, 1.4], [-.4, 1.4], [-1.6, 1.9]]); S.pull.pose = h.cur.map(f => f.slice());
    // launcher: foregrip, over the top of a rocket (in the rocket's own space), flat over the closed lid
    const place = (p, q, z) => { h.o.position.set(...p); h.o.quaternion.copy(q).multiply(new T.Quaternion().setFromAxisAngle(V(0, 0, 1), z)); tmp.updateMatrixWorld(true); }, TH = [[-1, 1.6], [-.4, 1.4], [-.4, 1.4], [-1.6, 1.9]], solve = (k, s, st, mid, tip) => { S[k] = { p: h.o.position.clone(), q: h.o.quaternion.clone(), pose: h.wrap(tmp, s, Hand.flat(st), [0, 1, 2, 3]) }; h.reach(tmp, 4, V(...mid), V(...tip), S[k].pose, TH); S[k].pose = h.cur.map(f => f.slice()); };
    place([-.0400, -.0420, -.0660], Q(-.08, -.20, 0), PI / 2); solve('fore', [solid([0, -.030, -.1470], [.0165, .055, .0195], .012)], .12, [-.0130, -.0020, -.1160], [.0130, -.0040, -.1190]);
    place([-.0760, .0400, .0360], Q(0, -PI / 2 + .10, 0), -.16); solve('rocket', [solid([0, 0, 0], [.0252, .0252, .09], .0250)], .1, [-.0330, .0060, .0640], [-.0300, .0020, .0400]);
    place([-.0700, .1430, -.0620], Q(0, -PI / 2 + .08, 0), -.10); solve('lid', [solid([0, .078, -.078], [.0496, .0496, .2], .0490)], .06, [-.0480, .1240, -.0260], [-.0420, .1290, -.0460]);
    this.Rk = grip(this.pl, [.0390, -.0575, .0845], .22, -.14, solid([0, -.058, .0095], [.0150, .052, .0275], .006, -.27), [-.003, -.0150, -.0710], [.0215, -.0185, -.0555], [-.0225, -.0130, .0190], [-.0245, -.0085, -.0080]); this.plas.rig(place, solve);
    tmp.remove(h.o); this.scene.remove(tmp); this.scene.add(h.o);
  }
  makeFlash() {
    const G = this.flash = new T.Group(); G.position.copy(this.pmuz); this.pis.add(G); G.visible = false;
    const m = this.flashM = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, uniforms: { k: { value: 1 }, sd: { value: 0 }, c0: { value: new T.Color(1, .35, .065) }, c1: { value: new T.Color(1, .93, .71) } }, vertexShader: 'varying vec2 u; void main(){u=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: `varying vec2 u; uniform float k,sd; uniform vec3 c0,c1; void main(){ float r=length(u), a=atan(u.y,u.x); float s=.34+.30*pow(abs(cos(a*2.5+sd)),5.)+.16*pow(abs(cos(a*4.+sd*2.3)),8.); float f=smoothstep(s,s*.12,r); vec3 c=mix(c0,c1,smoothstep(.0,.8,f)); gl_FragColor=vec4(c*f*k*6.,1.);} ` });
    const side = this.flashS = new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, side: T.DoubleSide, uniforms: m.uniforms, vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u; uniform float k,sd; uniform vec3 c0,c1; void main(){ float x=u.x, y=abs(u.y*2.-1.); float w=(1.-x)*(.35+.25*sin(x*19.+sd*7.))*smoothstep(0.,.10,x)+.02; float f=smoothstep(w,w*.1,y)*(1.-x); gl_FragColor=vec4(mix(c0,c1,f)*f*k*5.,1.);}' });
    const star = new T.Mesh(new T.PlaneGeometry(.17, .17), m); this.star = star; G.add(star); const pg = new T.PlaneGeometry(.21, .085).translate(.105, 0, 0).rotateY(Math.PI / 2); for (let i = 0; i < 3; i++) { const p = new T.Mesh(pg, side); p.rotation.z = i * Math.PI / 3; G.add(p); }
    this.fl = new T.PointLight(0xffa040, 0, 2, 1.4); this.scene.add(this.fl);
  }
  makePunch() { // air torn along the arm, and the burst on the knuckles
    const A = { transparent: true, depthWrite: false, depthTest: false, blending: T.AdditiveBlending, side: T.DoubleSide }, g = new T.CylinderGeometry(.075, .15, .62, 40, 1, true).rotateX(-Math.PI / 2).translate(0, 0, .20);
    this.air = new T.Mesh(g, new T.ShaderMaterial({ ...A, uniforms: { k: { value: 0 }, sd: { value: 0 } }, vertexShader: 'varying vec2 u; varying float f; void main(){ u=uv; vec4 m=modelViewMatrix*vec4(position,1.); f=abs(dot(normalize(normalMatrix*normal),normalize(-m.xyz))); gl_Position=projectionMatrix*m; }', fragmentShader: 'varying vec2 u; varying float f; uniform float k,sd; float h(float n){ return fract(sin(n*63.7+sd)*4375.5); } void main(){ float x=u.x*34., i=floor(x), w=abs(fract(x)-.5)*2., on=step(.66,h(i)); float a=h(i+50.)*.5, b=a+.35+.5*h(i+90.); float s=on*smoothstep(.75,.15,w)*smoothstep(a,a+.12,1.-u.y)*smoothstep(b,b-.25,1.-u.y); gl_FragColor=vec4(vec3(1.,.97,.92)*s*k*.42*smoothstep(.0,.35,f),1.); }' })); this.air.visible = false; this.air.frustumCulled = false; this.air.renderOrder = 8; this.scene.add(this.air);
    this.pow = new T.Mesh(new T.PlaneGeometry(1, 1), new T.ShaderMaterial({ ...A, uniforms: { k: { value: 0 }, sd: { value: 0 }, cut: { value: 0 }, c: { value: new T.Color() } }, vertexShader: 'varying vec2 u; void main(){ u=uv*2.-1.; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }', fragmentShader: STAR })); this.pow.visible = false; this.pow.frustumCulled = false; this.pow.renderOrder = 9; this.scene.add(this.pow); this.fistL = new T.PointLight(0xffa050, 0, 1.6, 1.3); this.scene.add(this.fistL);
  }
  // ── events
  punch() { this.pT = 0; this.pV ^= 1; this.pHit = 0; this.pHT = 9; this.air.material.uniforms.sd.value = Math.random() * 9; }
  punchHit(k) { this.pHit = k; this.pHT = 0; this.pT = Math.max(this.pT, .062); this.roll.v -= 1.6 * k; this.dip.v += .5 * k; this.pow.material.uniforms.sd.value = Math.random() * 10; this.pow.rotation.z = Math.random() * 6; this.pow.material.uniforms.c.value.set(k > 1 ? 0x14a898 : 0xff9238); this.fistL.color.set(k > 1 ? 0x50fff0 : 0xffa050); }
  fire() { this.kick.v += 5.5; } attach() { this.kick.v -= 2.2; this.open = 1; } land(i) { this.dip.v -= cl(i * .11, 0, 2.4); } jump() { this.dip.v += .75; } retract() { this.hk.v += 1.8; this.kick.v += 1.2; }
  shoot(last, big = 0) { const a = (1 - this.ads * .45) * (1 + .22 * big), K = this.shown === 'ak' ? this.ak : this.shown === 'rpg' ? this.rl : this.shown === 'plasma' ? this.pl : this.pis; if (this.flash.parent !== K) { K.add(this.flash); this.flash.position.copy(K === this.pl ? this.plas.muz : K === this.ak ? this.akMuz : K === this.rl ? this.rlMuz : this.pmuz); const U = this.flashM.uniforms, v = K === this.pl; U.c0.value.setRGB(...(v ? [.42, .10, 1] : [1, .35, .065])); U.c1.value.setRGB(...(v ? [.95, .80, 1] : [1, .93, .71])); this.fl.color.set(v ? 0x9a50ff : 0xffa040); }
    if (K === this.pl) { this.flashM.uniforms.sd.value = Math.random() * 6; this.star.rotation.z = Math.random() * 6; return this.plas.shoot(last, big); }
    if (K === this.rl) { this.rec.v += 8.6 * a; this.recR.v += (Math.random() - .5) * 4; this.kick.v += 2.2; this.sinceShot = 0; this.wisp = 1.1; this.flashT = .07; this.flashM.uniforms.sd.value = Math.random() * 6; this.star.rotation.z = Math.random() * 6; this.flash.scale.setScalar(2.5); return; }
    if (K === this.ak) { this.rec.v += 4.4 * a; this.recR.v += (Math.random() - .5) * 5.5 * a; this.boltT = 0; this.sinceShot = 0; this.flashT = .045; this.flashM.uniforms.sd.value = Math.random() * 6; this.star.rotation.z = Math.random() * 6; this.flash.scale.setScalar((1.0 + Math.random() * .75) * (1 + .55 * big)); return; }
    this.rec.v += 7.2 * a; this.recR.v += (Math.random() - .5) * 5 * a; this.slideT = 0; this.locked = last; this.flashT = .05; this.flashM.uniforms.sd.value = Math.random() * 6; this.star.rotation.z = Math.random() * 6; this.flash.scale.setScalar((.8 + Math.random() * .5) * (1 + .7 * big)); }
  portal(col) { this.kick.v += 6.5; this.rec.v += 2.4; this.pgHeat = 1; this.pgCol.set(col); this.pgPull = .12; }
  tube(n) { // sounds of the launcher have a push in the hands to go with them
    if (n === 'lidOpen') { this.roll.v += 1.1; this.dip.v += .35; for (let i = 0; i < 9; i++) this.puff(this.rlSeat, .5, i / 9); } if (n === 'rocketIn') { this.dip.v -= 1.15; this.roll.v -= .5; for (let i = 0; i < 4; i++) this.puff(this.rlSeat, .3, i / 4); } if (n === 'lidShut') { this.dip.v -= .9; this.roll.v -= 1.7; this.rlPulse = 1; }
  }
  puff(at, k, u = Math.random()) { const p = V(at.x + (Math.random() - .5) * .03, at.y + .01, at.z + (u - .5) * .16).applyMatrix4(this.rl.matrixWorld), d = V((Math.random() - .5) * .3, .34 + Math.random() * .3, (Math.random() - .5) * .2).applyQuaternion(this.rl.quaternion); this.puffs.add({ x: p.x, y: p.y, z: p.z, vx: d.x * k, vy: d.y * k + .05, vz: d.z * k, drag: 3.2, rise: .22, s0: .018, s1: .06 + Math.random() * .045, life: .45 + Math.random() * .45, alpha: .30, tone: .72 }); }
  dropMag() { const ak = this.shown === 'ak'; this.drop = ak ? this.akDrop : this.pisDrop; if (ak) { this.akDrop.visible = true; this.akMag.updateWorldMatrix(true, false); this.akMag.matrixWorld.decompose(this.drop.position, this.drop.quaternion, this.drop.scale); this.dropV.set(-.55, -.55, .10); this.dropW.set(3.5, 1, -5); return; } this.drop.visible = true; this.mag.updateWorldMatrix(true, false); this.mag.matrixWorld.decompose(this.drop.position, this.drop.quaternion, this.drop.scale); this.dropV.set(-.12, -.9, .05); this.dropW.set(2.5, .6, -2); }
  // Free hand. A change of pose keeps the leftover difference and fades it out, so moving poses are followed without lag.
  freePose(h, name, dt, k, ox, oy, arm) {
    let p, q, E, F; if (name === 'arm') { const a = armPose(...arm, h.side); p = a.p; q = a.q; E = a.E; const c = .96 + arm[1] * (.01 + .03 * arm[0]) + (1 - arm[1]) * .02 * Math.sin(this.time * 1.3 + h.side); F = FIST.map((f, i) => f.map((v, j) => j === 3 || i === 4 ? v : v * (c - (i - 1.5) * .012 * (1 - arm[1])))); }
    else { const [a, e, c, t] = POSE[name]; p = V(...a); q = Q(...e, 'XYZ'); E = V(-.36, -.52, .12); if (name === 'climb') { const w = Math.sin(this.cph || 0) * h.side; p.y += w * .15; p.z -= Math.max(0, w) * .06; E.y += w * .10; } F = Hand.flat(c, t); for (let i = 0; i < 4; i++) { F[i][0] += Math.sin(this.time * 1.9 + i * .8) * .03; F[i][3] += (1.5 - i) * -.05 * (1 - Math.min(c, 1)); } }
    if (h.mode !== name) { h.mode = name; if (h.q) { h.op = h.p.clone().sub(p); h.oq = h.q.clone().multiply(q.clone().invert()); h.oe = h.el.clone().sub(E); } else { h.op = V(); h.oq = new T.Quaternion(); h.oe = V(); } }
    const f = 1 - Math.exp(-k * dt); h.op.multiplyScalar(1 - f); h.oe.multiplyScalar(1 - f); h.oq.slerp(new T.Quaternion(), f); h.p.copy(p).add(h.op); h.q = h.oq.clone().multiply(q); h.el = E.add(h.oe); h.fp = h.fp ? Hand.mix(h.fp, F, 1 - Math.exp(-(k + 6) * dt)) : F;
    const s = h.side; h.o.position.set(h.p.x * s + ox, h.p.y + oy, h.p.z); h.o.quaternion.set(h.q.x, h.q.y * s, h.q.z * s, h.q.w); h.o.scale.set(s * 1.02, 1.02, 1.02); h.elb = V(h.el.x * s + ox, h.el.y + oy, h.el.z); return h.fp;
  }
  update(dt, P, S) { // S: {dx,dy, item, gun, ads, hookOut, hookState, wallSide, ropeDir, target}
    this.time += dt; const sp = P.speed, g = P.onGround && !P.sliding, run = g ? cl(sp / 10, 0, 1) : 0; this.phase += dt * (5 + sp * .62) * (run > .1 ? 1 : 0); this.runK = damp(this.runK || 0, run, 9, dt);
    const want = S.item || null; if (this.shown === undefined) this.shown = want;
    if (this.shown !== want) { this.draw = Math.min(1, this.draw + dt / .11); if (this.draw >= 1) { this.shown = want; this.pop.v = -1.4; } } else this.draw = Math.max(0, this.draw - dt / .22); const low = Math.max(this.draw * this.draw * (3 - 2 * this.draw), S.gun?.reload ? PUNW.at(this.pT)[0] * .62 : 0), pop = this.pop.step(dt);
    const rl = S.gun?.reload, akOn = this.shown === 'ak', aim = (this.shown === 'gun' || akOn || this.shown === 'rpg' || this.shown === 'plasma') && !rl && S.ads ? 1 : 0; this.ads = damp(this.ads, aim, 17, dt); const A = this.ads, calm = 1 - A * .82;
    this.pT += dt; this.pHT += dt; const pw = PUNW.at(this.pT)[0], pl = PUNL.at(this.pT)[0]; // hand and body share of the punch
    const ph = this.phase, r = this.runK, sx = pl * .030 + this.sx.step(dt, cl(-S.dx * .9, -.07, .07)) * calm, sy = -pl * .038 + this.sy.step(dt, cl(S.dy * .9, -.06, .06)) * calm, dip = this.dip.step(dt), kick = this.kick.step(dt), rec = this.rec.step(dt), recR = this.recR.step(dt), vy = cl(-P.vel.y * .0035, -.05, .06);
    this.vy = damp(this.vy || 0, P.onGround ? 0 : vy, 8, dt); const roll = this.roll.step(dt, S.wallSide * .32 + (P.sliding ? .3 : 0) - S.dx * 1.2) * calm, bx = Math.sin(ph) * .014 * r * calm, by = (-Math.abs(Math.cos(ph)) * .02 * r + Math.sin(this.time * 1.8) * .003) * calm, hooked = P.hook.state === 'on'; this.hkd = damp(this.hkd || 0, hooked ? 1 : 0, 12, dt); const eR = V(.33, -.50, .16), eL = V(-.36, -.52, .12);

    // ── grapple
    const G = this.gun; G.visible = this.shown === 'grapple' && this.draw < 1; if (G.visible) {
      G.position.set(.200 + bx + sx - this.hkd * .035, -.175 + by + sy + dip * .1 + this.vy - low * .42 + pop * .05 + S.wallSide * .01, -.43 + kick * .055 + this.hkd * -.05 + (P.reeling ? Math.sin(this.time * 60) * .0025 : 0));
      let ry = .06 + sx * 1.6, rx = .02 + sy * 1.5 + kick * .16 + dip * .25 - low * 1.1 + pop * .3 + Math.sin(ph * 2) * .012 * r; if (S.ropeDir && this.hkd > .01) { const d = S.ropeDir; ry += cl(Math.atan2(-d.x, -d.z), -.75, .75) * .55 * this.hkd; rx += cl(Math.atan2(d.y, Math.hypot(d.x, d.z)), -.6, 1) * .5 * this.hkd; }
      G.rotation.set(rx, ry, -roll * .8 + bx * 2.5 + (P.sliding ? .12 : 0) - low * .5, 'YXZ');
      this.hook.visible = !S.hookOut; this.hook.position.z = this.hookZ + this.hk.step(dt) * .08; this.open = damp(this.open, S.hookOut ? 1 : S.target ? .5 : 0, 14, dt); this.claws.forEach((c, i) => clawSet(c, i, this.open));
      this.spin = damp(this.spin, S.hookState === 'fly' ? -55 : S.hookState === 'back' ? 45 : P.reeling ? 30 : hooked ? 5 : 0, 16, dt); this.drum.rotation.x += this.spin * dt; this.trig.rotation.x = damp(this.trig.rotation.x, S.hookOut ? .3 : 0, 25, dt); this.needle.rotation.x = damp(this.needle.rotation.x, 2 - cl(P.vel.length() / 40, 0, 1) * 4 + Math.sin(this.time * 40) * .03, 9, dt);
      this.Rg.apply(Hand.mix(this.Rg.cur, S.hookOut ? this.Rg.pull : this.Rg.grip, 1 - Math.exp(-28 * dt))); G.updateMatrixWorld(true); this.Rg.elbow(eR);
    }
    // ── portal gun
    const Z = this.pg; Z.visible = this.shown === 'portal' && this.draw < 1; this.pgHeat = damp(this.pgHeat, 0, 5, dt); this.pgPull = (this.pgPull || 0) - dt; if (Z.visible) {
      Z.position.set(.205 + bx + sx, -.200 + by + sy + dip * .1 + this.vy - low * .42 + pop * .05 + S.wallSide * .01, -.47 + kick * .06); Z.rotation.set(.03 + sy * 1.5 + kick * .20 + dip * .25 - low * 1.1 + pop * .3 + Math.sin(ph * 2) * .012 * r, .07 + sx * 1.6, -roll * .8 + bx * 2.5 + (P.sliding ? .12 : 0) - low * .5, 'YXZ');
      const op = this.pgOpen = damp(this.pgOpen, this.pgHeat > .35 ? 1 : 0, this.pgHeat > .35 ? 40 : 9, dt); this.pgClaws.forEach((c, i) => { const a = Math.PI / 2 + i * 2 * Math.PI / 3; c.quaternion.setFromAxisAngle(axis.set(Math.sin(a), -Math.cos(a), 0), op * .34 + Math.sin(this.time * 2.2 + i * 2) * .018); });
      const gl = 1.5 + this.pgHeat * 5 + Math.sin(this.time * 3) * .25; this.pgGlow.color.copy(this.pgCol).multiplyScalar(gl).addScalar(.12 + this.pgHeat * .8); this.pgTrig.rotation.x = damp(this.pgTrig.rotation.x, this.pgPull > 0 ? .3 : 0, 30, dt); this.Rq.apply(Hand.mix(this.Rq.cur, this.pgPull > 0 ? this.Rq.pull : this.Rq.grip, 1 - Math.exp(-28 * dt))); Z.updateMatrixWorld(true); this.Rq.elbow(eR);
    }
    // ── sword
    const B = this.sw; B.visible = this.shown === 'sword' && this.draw < 1; this.swT += dt; this.poK = damp(this.poK, this.poise, this.poise ? 13 : 30, dt); if (B.visible) {
      const t = this.swT, w = t < .33 ? cl(t / .025, 0, 1) : cl(1 - (t - .33) / .25, 0, 1), W = w * w * (3 - 2 * w), th = SWT.at(t)[0], k = this.poK, shiver = k * Math.sin(this.time * 47) * .0012;
      const p = V(.262 + bx * 1.3 + sx + k * .055 + shiver, -.262 + by * 1.2 + sy + dip * .1 + this.vy + pop * .05 + k * .115, -.45 + k * .05), q = Q(-.50 + sy * 1.4 + dip * .22 + pop * .3 + Math.sin(ph * 2) * .014 * r + k * .60, .06 + sx * 1.5 - k * .35, .13 - roll * .7 + bx * 2.2 + (P.sliding ? .12 : 0) - k * .80, 'YXZ');
      if (W > 0) { const R = new T.Quaternion().setFromAxisAngle(V(0, 0, 1), this.swA), b = V(-Math.sin(th), .16, -Math.cos(th)).normalize(), e = V(-Math.cos(th), 0, Math.sin(th)); e.addScaledVector(b, -e.dot(b)).normalize(); const z = e.negate(), x = V().crossVectors(b, z), sq = new T.Quaternion().setFromRotationMatrix(new T.Matrix4().makeBasis(x, b, z)).premultiply(R), c = V(-Math.sin(th) * .24, 0, -Math.cos(th) * .12).applyQuaternion(R).add(V(.05, -.13, -.42)); p.lerp(c, W); q.slerp(sq, W); }
      B.position.copy(p); B.position.y -= low * .55; B.quaternion.copy(q); if (low > 0) B.quaternion.premultiply(Q(-low * .9, 0, 0)); B.updateMatrixWorld(true); this.Rs.elbow(eR);
    }
    // ── pistol
    const K = this.pis; K.visible = this.shown === 'gun' && this.draw < 1; let hw = 0, lp = null; if (K.visible) {
      const t = rl ? rl.t : 0, k = rl ? (rl.empty ? GUNE : GUNP).at(t) : [0, 0, 0, 0, 0, 0]; const m = (a, b) => a + (b - a) * A;
      K.position.set(m(.158, 0) + bx + sx + k[0], m(-.128, -.0537) + by + sy + dip * .1 * calm + this.vy * calm - low * .36 + pop * .05 + S.wallSide * .01 + k[1] + rec * .012, m(-.40, -.335) + k[2] + rec * .16 * m(1, .8));
      K.rotation.set(m(.025, 0) + sy * 1.5 + dip * .25 * calm - low * 1.0 + pop * .35 + Math.sin(ph * 2) * .012 * r * calm + k[3] + rec * m(1.05, .5), m(.045, 0) + sx * 1.6 + k[4] + recR * .10, -roll * .8 + bx * 2.5 + (P.sliding ? .16 * calm : 0) + k[5] + recR * .22 + low * .5, 'YXZ');
      // slide: out in 28 ms, back in 60 ms, or held open on an empty magazine
      this.slideT += dt; const st = this.slideT; let sl = st < .028 ? st / .028 : this.locked ? 1 : Math.max(0, 1 - (st - .028) / .06); if (S.gun && !rl && S.gun.mag > 0 && !S.gun.fresh) this.locked = false; let hold = sl * .034;
      if (rl && rl.empty) { hold = t < 1.22 ? .034 : t < RELOAD.rack ? .034 + .006 * (t - 1.22) / .12 : Math.max(0, .040 - (t - RELOAD.rack) * 1.3); if (t > RELOAD.rack) { this.locked = false; } } this.slideX = hold; this.slide.position.z = hold; this.hammer.rotation.x = -cl(hold / .02, S.gun?.mag || rl ? .55 : 0, 1) * .75; this.ptrig.rotation.x = damp(this.ptrig.rotation.x, S.trigger ? .26 : 0, 40, dt);
      this.Rp.apply(Hand.mix(this.Rp.cur, S.trigger && !rl ? this.Rp.pull : this.Rp.grip, 1 - Math.exp(-32 * dt)));
      // magazine
      const Mg = this.mag; Mg.visible = true; Mg.position.copy(this.magSeat); Mg.quaternion.copy(this.magQ);
      if (rl) { if (t < RELOAD.out - .08) ; else if (t < RELOAD.out + .06) { const u = (t - RELOAD.out + .08) / .14; Mg.position.addScaledVector(this.magUp, -.125 * u * u); } else if (t < .36) Mg.visible = false; else { const q = MAGP.at(t); Mg.position.addScaledVector(this.magUp, q[1]); Mg.position.x += q[0]; Mg.position.z += q[2]; Mg.quaternion.copy(this.magQ).multiply(Q(q[3], q[4], q[5])); } }
      K.updateMatrixWorld(true); this.Rp.elbow(eR);
      if (rl) { // left hand rides on the magazine, then reaches over the slide
        hw = (rl.empty ? HANDWE : HANDW).at(t)[0]; const M = this.Lsolve, rk = rl.empty ? RACKW.at(t)[0] : 0, mt = Math.max(t, .36), q = MAGP.at(mt), mp = this.magSeat.clone().addScaledVector(this.magUp, q[1]); mp.x += q[0]; mp.z += q[2]; const mq = this.magQ.clone().multiply(Q(q[3], q[4], q[5])); let p = M.mag.p.clone().applyQuaternion(mq).add(mp), qq = mq.clone().multiply(M.mag.q);
        const after = cl((t - .90) / .22, 0, 1); if (!rl.empty || rk < 1) p.y -= after * after * .10 * (rl.empty ? 1 - rk : 1); let pose = Hand.mix(M.mag.pose, M.push, cl((t - .70) / .1, 0, 1));
        if (rk > 0) { const rp = M.rack.p.clone(); rp.z += this.slideX - .034 + .0; if (t > RELOAD.rack) { const u = (t - RELOAD.rack); rp.z = M.rack.p.z + .034 + Math.min(u, .12) * .55; rp.y += u * .18; } else rp.z += .034; p = quad(p, V(-.13, .02, .10), rp, rk); qq = qq.slerp(M.rack.q, rk); pose = Hand.mix(Hand.mix(pose, Hand.flat(.2, .1), cl(rk * 2, 0, 1)), M.rack.pose, cl((rk - .7) / .3, 0, 1)); if (t > RELOAD.rack) pose = Hand.mix(M.rack.pose, Hand.flat(.25, .2), cl((t - RELOAD.rack) / .08, 0, 1)); }
        lp = { p: p.applyMatrix4(K.matrixWorld), q: K.quaternion.clone().multiply(qq), pose };
      }
    }
    if (akOn && this.draw < 1) { const r = this.rifle(dt, P, S, { rl, A, bx, by, sx, sy, dip, calm, low, pop, rec, recR, roll, ph, r: this.runK, eR }); hw = r.hw; lp = r.lp; } else this.ak.visible = false;
    if (this.shown === 'rpg' && this.draw < 1) { const r = this.launcher(dt, P, S, { rl, A, bx, by, sx, sy, dip, calm, low, pop, rec, recR, roll, kick, ph, r: this.runK, eR }); hw = r.hw; lp = r.lp; } else { this.rl.visible = false; this.lidA = 0; } if (this.shown === 'plasma' && this.draw < 1) { const r = this.plas.update(dt, P, S, { rl, A, bx, by, sx, sy, dip, calm, low, pop, rec, recR, roll, kick, ph, r: this.runK, eR }); hw = r.hw; lp = r.lp; } else this.plas.hide(); this.puffs.update(dt, ORIGIN);
    if (K.visible || this.ak.visible || this.rl.visible || this.pl.visible) { const M = this.pl.visible ? this.pl : this.ak.visible ? this.ak : this.rl.visible ? this.rl : K;
      this.flashT -= dt; const f = this.flash.visible = this.flashT > 0; this.flashM.uniforms.k.value = cl(this.flashT / .05, 0, 1); this.fl.intensity = f ? 2.2 * this.flashT / .05 : 0; this.fl.position.copy(M === this.pl ? this.plas.muz : M === K ? this.pmuz : M === this.rl ? this.rlMuz : this.akMuz).applyMatrix4(M.matrixWorld);
    } else { this.flash.visible = false; this.fl.intensity = 0; }
    if (this.drop.visible) { this.dropV.y -= 9 * dt; this.drop.position.addScaledVector(this.dropV, dt); this.drop.rotateX(this.dropW.x * dt); this.drop.rotateZ(this.dropW.z * dt); if (this.drop.position.y < -1) this.drop.visible = false; }

    // ── free hands
    this.airT = P.onGround ? 0 : (this.airT || 0) + dt;
    const ws = S.wallSide, base = P.mantle ? 'mantle' : P.climb ? 'climb' : P.sliding ? 'slide' : hooked ? 'swing' : !P.onGround && this.airT > .09 ? 'air' : 'arm', ln = ws < 0 ? 'wall' : base, sw = Math.sin(ph), lag = Math.cos(ph), br = Math.sin(this.time * 1.8), jog = r * (.55 + .45 * cl(sp / 10, 0, 1)), drag = ws ? Math.sin(this.time * 31) * .003 : 0;
    let pose = this.freePose(this.L, ln, dt, ln === 'mantle' || ln === 'wall' ? 17 : 11, sx, sy + dip * .1 + this.vy + drag - A * .12, [sw, jog, lag, br]); if (P.climb) { this.cph = (this.cph || 0) + dt * 15; }
    if (hw > 0) { const o = this.L.o; o.position.lerp(lp.p, hw); o.quaternion.slerp(lp.q, hw); o.scale.setScalar(1.02 + .04 * hw); pose = Hand.mix(pose, lp.pose, hw); }
    if (hw > 0) this.L.elb.lerp(eL, hw); if (pw > 0) pose = this.strike(pose, pw); else { this.air.visible = this.pow.visible = false; this.fistL.intensity = 0; } this.L.apply(pose); this.L.elbow(this.L.elb);
    const free = !this.shown; this.Rh.o.visible = free || this.Rh.p.y > -.7; const rn = !free ? 'down' : ws > 0 ? 'wall' : base; this.Rh.apply(this.freePose(this.Rh, rn, dt, free ? 11 : 30, sx, sy + dip * .1 + this.vy + drag, [-sw, jog, -lag, br])); if (this.Rh.o.visible) this.Rh.elbow(this.Rh.elb);
  }
  strike(pose, w) {
    const o = this.L.o, t = this.pT, k = PUNCH[this.pV].at(t), h = this.pHit, j = h ? Math.exp(-this.pHT * 26) * h : 0, sh = j * .010, a = this.pHT * 210; const p = V(k[0] + Math.sin(a) * sh, k[1] + Math.cos(a * 1.3) * sh, k[2] + j * .035), q = Q(k[3], k[4], k[5] + Math.sin(a * .7) * j * .05);
    o.position.lerp(p, w); o.quaternion.slerp(q, w); o.scale.setScalar(o.scale.y + (k[6] - o.scale.y) * w); this.L.elb.lerp(V(-.30, -.40, .06), w); const v = cl((t - .026) / .02, 0, 1) * cl((.15 - t) / .06, 0, 1), U = this.air.material.uniforms; this.air.visible = v > .01; U.k.value = v; this.air.position.copy(o.position); this.air.quaternion.copy(o.quaternion); this.air.scale.set(1, 1, 1.05);
    const s = this.pHT / (.07 + .035 * h), P = this.pow; P.visible = h > 0 && s < 1; if (P.visible) { const M = P.material.uniforms; M.k.value = (h > 1 ? .45 : .62) * (1 - s * s * .6); M.cut.value = .06 + s * .85; P.position.set(0, .012, -.105).applyQuaternion(o.quaternion).multiplyScalar(o.scale.y).add(o.position); P.position.z -= .02; P.scale.setScalar((.46 + .26 * h) * (.7 + .5 * (1 - (1 - s) ** 3))); } this.fistL.position.copy(o.position).add(V(0, .05, -.10)); this.fistL.intensity = h && s < 1.6 ? 3 * h * (1 - s / 1.6) : 0; return Hand.mix(pose, FIST, Math.min(1, w * 1.6));
  }
  slash(a) { this.swT = 0; this.swA = Math.atan2(a[1], a[0]) - Math.PI; } // a: which way the blade travels on the screen
  fistWorld(cam, out) { this.scene.updateMatrixWorld(); return this.toWorld(cam, this.L.o, KNUCK, out); }
  // The rifle: both hands on it, so the left hand is always solved here. Returns how much the left hand belongs to the gun, and where it is.
  rifle(dt, P, S, o) {
    const K = this.ak, { rl, A } = o, t = rl ? rl.t : 0, k0 = rl ? (rl.empty ? AKE : AKP).at(t) : [0, 0, 0, 0, 0, 0]; if (rl) { this.relK = k0; this.relW = 1; } else this.relW = damp(this.relW || 0, 0, 17, dt); const rel = rl ? 0 : this.relW, k = rel > .002 ? this.relK.map(v => v * rel) : k0, m = /* firing cuts the tail of a reload short; the gun glides back instead of jumping */ (a, b) => a + (b - a) * A, R = RELOAD_AK; K.visible = true; this.sinceShot += dt;
    const c = this.carry = damp(this.carry, !rl && !S.ads && !S.trigger && this.sinceShot > .5 && P.onGround && !P.sliding && P.speed > 7 ? 1 : 0, S.trigger ? 30 : 9, dt); // muzzle swings aside while sprinting
    const rec = cl(o.rec, -.05, .32); K.position.set(m(.150, 0) + o.bx * (1 + c) + o.sx + k[0] - c * .030, m(-.150, -.0838) + o.by * (1 + c * .6) + o.sy + o.dip * .1 * o.calm + this.vy * o.calm - o.low * .40 + o.pop * .05 + S.wallSide * .01 + k[1] - c * .028 + rec * .010, m(-.345, -.265) + k[2] + rec * m(.27, .17) + c * .02);
    K.rotation.set(m(.030, 0) + o.sy * 1.3 + o.dip * .25 * o.calm - o.low * .95 + o.pop * .35 + Math.sin(o.ph * 2) * .012 * o.r * o.calm + k[3] + rec * m(.30, .10) - c * .10, m(.050, 0) + o.sx * 1.4 + k[4] + o.recR * m(.07, .03) + c * .50, -o.roll * .8 + o.bx * 2.5 + (P.sliding ? .16 * o.calm : 0) + k[5] + o.recR * m(.20, .10) + o.low * .5 + c * .16, 'YXZ');
    // bolt: 20 ms back, 45 ms forward on every shot; pulled by hand on an empty reload
    this.boltT += dt; const b = this.boltT; let bz = b < .020 ? b / .020 : Math.max(0, 1 - (b - .020) / .045); if (rl && rl.empty && t > R.back) bz = t < R.rack ? cl((t - R.back) / (R.rack - R.back - .02), 0, 1) ** 1.5 : Math.max(0, 1 - (t - R.rack) / .035); this.akBolt.position.z = bz * .050; this.akTrig.rotation.x = damp(this.akTrig.rotation.x, S.trigger && !rl ? .26 : 0, 40, dt); this.Ra.apply(Hand.mix(this.Ra.cur, S.trigger && !rl ? this.Ra.pull : this.Ra.grip, 1 - Math.exp(-32 * dt)));
    const M = this.Lsolve, G = this.akMag, q = AKM.at(rl ? t : 0); G.position.set(this.akSeat.x + q[0], this.akSeat.y + q[1], this.akSeat.z + q[2]); G.quaternion.copy(Q(q[3], q[4], q[5], 'YXZ')); G.visible = !(rl && t > .44 && t < .70); // the old one is let go, the new one comes from below
    K.updateMatrixWorld(true); this.Ra.elbow(o.eR);
    // left hand
    let p = M.guard.p.clone(), qq = M.guard.q.clone(), pose = M.guard.pose; const w = rl ? (rl.empty ? AKHE : AKH).at(t)[0] : 0;
    if (w > 0) {
      const mp = M.akmag.p.clone().applyQuaternion(G.quaternion).add(G.position), mq = G.quaternion.clone().multiply(M.akmag.q), open = Hand.flat(.22, .1), a = Math.min(w, 1); p = quad(p, V(-.105, -.075, -.10), mp, a); qq.slerp(mq, a); pose = Hand.mix(Hand.mix(pose, open, cl(a * 2.2, 0, 1)), M.akmag.pose, cl((a - .72) / .28, 0, 1)); if (t > .44 && t < .74) pose = Hand.mix(M.akmag.pose, open, cl((t - .44) / .06, 0, 1) * cl((.74 - t) / .06, 0, 1));
      if (w > 1 || rl.empty && t > 1.5) { const u = cl(w - 1, 0, 1), hp = M.pull.p.clone(); hp.z += bz * .050; let to = hp; if (t > R.rack) { const v = Math.min(t - R.rack, .16); to = M.pull.p.clone().add(V(-v * .25, v * .30, .050 + v * .35)); } if (t < R.rack + .02 || w >= 1) { p = quad(mp, V(-.125, .055, -.03), to, u); qq = mq.clone().slerp(M.pull.q, u); pose = Hand.mix(Hand.mix(M.akmag.pose, open, cl(u * 2.5, 0, 1)), M.pull.pose, cl((u - .74) / .26, 0, 1)); if (t > R.rack) pose = Hand.mix(M.pull.pose, open, cl((t - R.rack) / .07, 0, 1)); } this.lastPull = { p: p.clone(), q: qq.clone() }; }
      if (rl.empty && t > 1.78) { const u = 1 - cl(w / 2, 0, 1), L = this.lastPull; p = quad(L.p, V(-.12, .03, -.13), M.guard.p, u); qq = L.q.clone().slerp(M.guard.q, u); pose = Hand.mix(open, M.guard.pose, cl((u - .6) / .4, 0, 1)); }
    }
    if (rl) this.relH = { p: p.clone(), q: qq.clone(), pose }; else if (rel > .002 && this.relH) { p.lerp(this.relH.p, rel); qq.slerp(this.relH.q, rel); pose = Hand.mix(pose, this.relH.pose, rel); }
    const away = P.mantle || P.climb || S.wallSide < 0 && !rl; this.offG = damp(this.offG || 0, away ? 1 : 0, 14, dt); return { hw: cl(1 - this.offG, 0, 1), lp: { p: p.applyMatrix4(K.matrixWorld), q: K.quaternion.clone().multiply(qq), pose } };
  }
  launcher(dt, P, S, o) {
    const K = this.rl, R = RELOAD_RL, { rl, A } = o, t = rl ? rl.t : 0, n = rl ? rl.n : 0, M = this.Lsolve, m = (a, b) => a + (b - a) * A; K.visible = true; this.sinceShot += dt;
    // the gun: on a reload it comes in front of you and rolls so you look down into the open top
    const k0 = rl ? RLP.at(t) : ZERO; if (rl) { this.relK = k0; this.relW = 1; } else this.relW = damp(this.relW || 0, 0, 13, dt); const rel = rl ? 0 : this.relW, k = rel > .002 ? this.relK.map(v => v * rel) : k0;
    const c = this.carry = damp(this.carry, !rl && !S.ads && !S.trigger && this.sinceShot > .45 && P.onGround && !P.sliding && P.speed > 7 ? 1 : 0, S.trigger ? 30 : 8, dt), rec = cl(o.rec, -.08, .5), idle = Math.sin(this.time * 1.1) * .004 * o.calm;
    K.position.set(m(.185, .066) + o.bx * (1.2 + c * .8) + o.sx * 1.15 + k[0] - c * .030, m(-.205, -.134) + o.by * (1.15 + c * .7) + o.sy * 1.1 + o.dip * .12 * o.calm + this.vy * 1.2 * o.calm - o.low * .46 + o.pop * .05 + S.wallSide * .01 + k[1] - c * .015 + rec * .035, m(-.330, -.225) + k[2] + rec * m(.36, .24) + c * .03);
    K.rotation.set(m(.035, 0) + idle + o.sy * 1.2 + o.dip * .22 * o.calm - o.low * .85 + o.pop * .3 + Math.sin(o.ph * 2) * .014 * o.r * o.calm + k[3] + rec * m(.55, .26) + c * .10, m(.075, 0) + o.sx * 1.2 + k[4] + o.recR * m(.05, .02) + c * .24, -o.roll * .7 + o.bx * 2.2 + (P.sliding ? .14 * o.calm : 0) + k[5] + o.recR * .14 + o.low * .4 + c * .12, 'YXZ');
    // lid: springs past its stop and settles, later follows the hand
    let L = 0; if (rl) { const u = t - R.open; L = n ? 2.0 : u > 0 ? 2.0 * (1 - Math.exp(-13 * u) * Math.cos(21 * u)) : 0; if (t > 1.16) L = LIDP.at(t)[0]; this.lidA = L; } else L = this.lidA = damp(this.lidA, 0, 22, dt); this.rlLid.rotation.z = -L;
    this.rlTrig.rotation.x = damp(this.rlTrig.rotation.x, S.trigger && !rl ? .26 : 0, 40, dt); this.Rl.apply(Hand.mix(this.Rl.cur, S.trigger && !rl ? this.Rl.pull : this.Rl.grip, 1 - Math.exp(-32 * dt)));
    // rockets: a seated one makes room by sliding up the tube when another follows
    const mag = S.gun?.mag || 0, seated = !!rl && t >= R.in, I = this.rkIn, H = this.rkHand; I.position.copy(this.rlSeat); I.visible = rl ? seated || mag > 0 : mag > 0; if (rl && !seated && mag > 0) { const u = cl((t - R.open - .06) / .17, 0, 1); I.position.z -= .24 * u * u; if (u >= 1) I.visible = false; }
    const q = RKT.at(t), rp = V(q[0], q[1], q[2]).add(this.rlSeat), rq = Q(q[3], q[4], q[5]); H.visible = !!rl && t > .38 && t < R.in; H.position.copy(rp); H.quaternion.copy(rq);
    this.rlPulse = damp(this.rlPulse, 0, 4, dt); const ready = !rl && mag > 0 || rl && t > R.shut, bl = .5 + .5 * Math.sin(this.time * 13); ready ? this.rlGlow.color.setRGB(.35 + this.rlPulse * 2, 1.5 + this.rlPulse * 3, 2.3 + this.rlPulse * 3) : this.rlGlow.color.setRGB(1.2 + 1.6 * bl, .16 + .22 * bl, .03);
    K.updateMatrixWorld(true); this.Rl.elbow(o.eR);
    if (this.wisp > 0) { this.wisp -= dt; if (Math.random() < dt * 34 * this.wisp) this.puff(V(0, this.rlMuz.y + .025, this.rlMuz.z + .03), .22, .5); } if (rl && !n && mag < 1 && t > R.open && t < .62 && Math.random() < dt * 22) this.puff(this.rlSeat, .28);
    // left hand
    let p = M.fore.p.clone(), qq = M.fore.q.clone(), pose = M.fore.pose; const open = Hand.flat(.16, .1), mix = Hand.mix;
    if (rl) {
      const on = (a, b) => { const x = cl((t - a) / (b - a), 0, 1); return x * x * (3 - 2 * x); }, held = (P0, Q0) => ({ p: M.rocket.p.clone().applyQuaternion(Q0).add(P0), q: Q0.clone().multiply(M.rocket.q) }), at0 = held(this.rlSeat, new T.Quaternion()), H0 = RKT.at(.38), away = held(V(H0[0], H0[1], H0[2]).add(this.rlSeat), Q(H0[3], H0[4], H0[5]));
      // the palm presses on after the fingers let go
      const press = V(0, .012 * on(.80, .88) - .010 * on(.90, .95), 0), lidAt = a => { const cs = Math.cos(a), sn = Math.sin(a), ex = .0415 - .0825 * cs + .0018 * sn, ey = .0945 + .0825 * sn + .0018 * cs, s = cl(a / 1.15, 0, 1), w = s * s * (3 - 2 * s); return V(ex - .086, ey + .024, M.lid.p.z).multiplyScalar(w).addScaledVector(M.lid.p, 1 - w); };
      if (t < .38) { const u = n ? on(R.loop, .38) : on(.03, .36), from = n ? at0 : { p, q: qq }; p = quad(from.p, n ? V(-.17, .10, .02) : V(-.16, -.15, -.07), away.p, u); qq = from.q.clone().slerp(away.q, u); pose = mix(n ? open : pose, M.rocket.pose, on(n ? .30 : .05, .34)); if (!n) pose = mix(M.fore.pose, mix(open, M.rocket.pose, on(.20, .36)), on(.02, .12)); }
      else if (t < R.again) { const h = held(rp, rq); p = h.p.add(press); qq = h.q; pose = mix(M.rocket.pose, open, on(.81, .88)); }
      else if (t < 1.17) { const u = on(R.again, 1.17); p = quad(at0.p.clone().add(V(0, .002, 0)), V(-.10, .23, -.05), lidAt(2.0), u); qq = at0.q.clone().slerp(M.lid.q, u); pose = mix(open, mix(open, FIST_SOFT, .45), u); }
      else { p = lidAt(L); qq = M.lid.q.clone(); const e = on(1.18, R.shut); qq.multiply(Q(0, 0, -.25 * (1 - e))); pose = mix(mix(open, FIST_SOFT, .45), M.lid.pose, e); if (t > R.shut + .05) { const u = on(R.shut + .05, R.dur - .10); p = quad(M.lid.p, V(-.17, .05, -.09), M.fore.p, u); qq = M.lid.q.clone().slerp(M.fore.q, u); pose = mix(mix(M.lid.pose, open, on(R.shut + .05, R.shut + .16)), M.fore.pose, on(R.dur - .26, R.dur - .10)); } }
      this.relH = { p: p.clone(), q: qq.clone(), pose };
    } else if (rel > .002 && this.relH) { p.lerp(this.relH.p, rel); qq.slerp(this.relH.q, rel); pose = mix(pose, this.relH.pose, rel); }
    const off = P.mantle || P.climb || S.wallSide < 0 && !rl; this.offG = damp(this.offG || 0, off ? 1 : 0, 14, dt); return { hw: cl(1 - this.offG, 0, 1), lp: { p: p.applyMatrix4(K.matrixWorld), q: K.quaternion.clone().multiply(qq), pose } };
  }
  // a point on a weapon, mapped to the world so it lines up with where the overlay camera draws it
  toWorld(cam, obj, pt, out) { obj.updateMatrixWorld(); out.copy(pt).applyMatrix4(obj.matrixWorld); const k = Math.tan(cam.fov * Math.PI / 360) / Math.tan(this.cam.fov * Math.PI / 360); out.x *= k; out.y *= k; return out.applyMatrix4(cam.matrixWorld); }
  muzzleWorld(cam, out) { return this.toWorld(cam, this.gun, this.muzzle, out); }
  pgMuzzle(cam, out) { return this.toWorld(cam, this.pg, this.pgMuz, out); }
  gunMuzzle(cam, out) { return this.shown === 'plasma' ? this.toWorld(cam, this.pl, this.plas.muz, out) : this.shown === 'rpg' ? this.toWorld(cam, this.rl, this.rlMuz, out) : this.shown === 'ak' ? this.toWorld(cam, this.ak, this.akMuz, out) : this.toWorld(cam, this.pis, this.pmuz, out); }
  port(cam, out) { return this.shown === 'ak' ? this.toWorld(cam, this.ak, this.akPort, out) : this.toWorld(cam, this.pis, this.pport, out); }
}
const quad = (a, m, b, t) => a.clone().multiplyScalar((1 - t) ** 2).addScaledVector(m, 2 * t * (1 - t)).addScaledVector(b, t * t), axis = V(), ORIGIN = V(), KNUCK = V(0, .01, -.10), FIST_SOFT = FIST.map((f, i) => i === 4 ? f : f.map((v, j) => j === 3 ? v : v * .62));
export function clawSet(c, i, open) { const a = Math.PI / 4 + i * Math.PI / 2; c.quaternion.setFromAxisAngle(axis.set(Math.sin(a), -Math.cos(a), 0), (open - .62) * .8); }
