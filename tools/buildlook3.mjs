// A few muted pictures of the building pieces. node tools/buildlook.mjs <folder> [which,...]
import { launch } from './chrome.mjs'; const dir = process.argv[2], only = process.argv[3]?.split(','); const C = await launch('1120,630'), p = await C.page('index.html?mute&dev', 'look'); const S = async n => { if (!only || only.includes(n)) await p.shot(`${dir}/bl_${n}.jpg`); };
try {
  await p.until(() => window.__game?.mode === 'menu', 60000); await p.ev(async () => { __game.hold(true); await __game.play('sandbox'); }); await p.until(() => window.__game.mode === 'play', 60000);
  const r = await p.ev(() => {
    const g = __game, B = g.builds(), P = g.P; window.at = (x, y, z, yaw, pitch) => { P.spawn(new g.T.Vector3(x, y, z), yaw); P.pitch = pitch; g.step(.02); }; window.frames = n => { for (let i = 0; i < n; i++) g.adv(1 / 60, {}); }; window.pose = (x, y, z, yaw, pitch) => { P.pos.set(x, y, z); P.vel.set(0, 0, 0); P.yaw = yaw; P.pitch = pitch; P.onGround = true; g.adv(1 / 600, {}); };
    window.put = (t, i, l, j, m, e = 0, d = 0) => B.add({ t, i, l, j, d, e, m }, B.me, { full: true, hp: 9999 }); const W = g.W; window.base = P.pos.clone(); return { oy: B.oy, pos: P.pos.toArray(), n: W.solids.length, min: W.min };
  }); console.log(JSON.stringify(r));
  await p.ev(() => { document.querySelector('#tip').style.display = 'none'; const g = __game, B = g.builds(), P = g.P; P.pos.set(3.6, 0, 34); P.yaw = 1; P.pitch = .05; frames(20); B.press('KeyY'); B.press('Mouse3'); frames(30); }); await S('ghost1');
  await p.ev(() => { const B = __game.builds(); B.press('Mouse2'); B.press('Mouse4'); __game.P.yaw = 2; frames(30); }); await S('ghost2');
  await p.ev(() => { const g = __game, B = g.builds(); B.press('Mouse2'); g.P.yaw = 1; g.P.pitch = .2; B.press('Mouse3'); B.press('KeyF'); frames(8); }); await S('pre');
  await p.ev(() => { const g = __game, B = g.builds(), P = g.P; const q = B.ed.p, see = n => { const L = B.tilesOf(q, n).sub(g.cam.position).normalize(); P.yaw = Math.atan2(-L.x, -L.z); P.pitch = Math.asin(L.y); frames(1); }; see(4); B.press('Mouse0'); frames(2); B.release('Mouse0'); P.yaw = 1; P.pitch = .1; frames(12); }); await S('preghost');
  await p.ev(() => { const g = __game, B = g.builds(); B.press('WheelDown'); frames(60); B.press('Mouse2'); B.press('Mouse0'); B.release('Mouse0'); frames(50); B.press('Digit2'); g.P.pos.addScaledVector(g.cam.getWorldDirection(new g.T.Vector3()).setY(0), 1); frames(20); B.blow(30, 9); frames(8); }); await S('weak');
  console.log(JSON.stringify(await p.ev(() => ({ calls: __game.info().calls, tris: __game.info().triangles }))));
} catch (e) { console.log(e.message); } console.log(C.errs.slice(0, 8).join('\n')); await C.close();
