// Does a wall keep your speed, and how far does the kick throw you?
import { World } from '../src/physics.js'; import { Player } from '../src/player.js'; import { Vector3 } from 'three';
const L = { boxes: [{ pos: [-1, 20, -200], size: [1, 80, 600] }, { pos: [0, -1, -200], size: [200, 2, 600] }], anchors: [] }; let bad = 0;
for (const [sp, deg] of [[13, 15], [20, 15], [28, 20], [35, 35], [25, 50]]) {
  const P = new Player(new World(L)); P.spawn(new Vector3(1.2, 12, 0), 0); const a = deg * Math.PI / 180; P.vel.set(-Math.sin(a) * sp, 2, -Math.cos(a) * sp); const inp = { x: 0, z: 1, jump: false, slide: false };
  let t = 0; while (!P.wall && t < 1) { P.step(1 / 120, inp); t += 1 / 120; } for (let i = 0; i < 48; i++) P.step(1 / 120, inp); const on = P.speed; P.step(1 / 120, { ...inp, jump: true, jumpP: true }); const x0 = P.pos.x; for (let i = 0; i < 72; i++) P.step(1 / 120, { ...inp, jump: true });
  const kick = P.pos.x - x0; if (on < sp * .93 && deg < 45) bad++; console.log(`${sp} m/s at ${deg} deg -> ${on.toFixed(1)} on the wall, kicked ${kick.toFixed(1)} m out in 0.6 s`);
}
console.log(bad ? 'FAIL' : 'PASS wall speed'); process.exit(bad);
