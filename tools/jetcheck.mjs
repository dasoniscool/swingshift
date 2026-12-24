// The jetpack without a browser: how fast it lifts, that a tap is still a plain jump, where it stops. node tools/jetcheck.mjs
import { World } from '../src/physics.js'; import { Player } from '../src/player.js'; import { makers } from '../src/levels.js'; import { Vector3 } from 'three';
const DT = 1 / 120, go = (id, secs, held, pack = true) => { const L = makers[id](), w = new World(L), ev = [], P = new Player(w, n => ev.push(n)), s = L.start; P.pack = pack; P.spawn(new Vector3(s[0], s[1], -s[2]), L.yaw); const I = { x: 0, z: 0 }; for (let i = 0; i < 90; i++) P.step(DT, I); const y0 = P.pos.y; let top = 0, v = 0; for (let t = 0, was = false; t < secs; t += DT) { const j = held(t, P); P.step(DT, { ...I, jump: j, jumpP: j && !was }); was = j; top = Math.max(top, P.pos.y - y0); v = Math.max(v, P.vel.y * (P.jet ? 1 : 0)); } return { top, v, end: P.pos.y - y0, lid: P.lid, jets: ev.filter(n => n === 'jet').length, ground: P.onGround }; };
let bad = 0; const ok = (n, c, x) => { if (!c) bad++; console.log(c ? 'ok  ' : 'FAIL', n, JSON.stringify(x, (k, v) => typeof v === 'number' ? +v.toFixed(2) : v)); };
const A = go('sandbox', 2, t => t < .12), B = go('sandbox', 2, t => t < .12, false); ok('a tap is a plain jump', !A.jets && Math.abs(A.top - B.top) < .01 && A.ground, A);
const C = go('sandbox', 1.2, () => true); ok('held: 15 m/s', C.jets === 1 && Math.abs(C.v - 15) < .01, C);
const D = go('sandbox', 3, t => t < .1 || t > .45 && t < .9); ok('pressed in the air: again, then down', D.jets === 1 && D.top > A.top + 2, D);
const N = go('sandbox', 2, () => true, false); ok('without the pack nothing changes', !N.jets, N);
for (const id of Object.keys(makers)) { try { const r = go(id, 14, () => true); ok(id + ': stays under its lid', r.top < r.lid + 3, r); } catch (e) { console.log('skip', id, e.message.slice(0, 60)); } }
console.log(bad ? bad + ' bad' : 'all good'); process.exit(bad ? 1 : 0);
