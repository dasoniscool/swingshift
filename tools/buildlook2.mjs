// A few muted pictures of the building pieces. node tools/buildlook.mjs <folder> [which,...]
import { launch } from './chrome.mjs'; const dir = process.argv[2], only = process.argv[3]?.split(','); const C = await launch('1120,630'), p = await C.page('index.html?mute&dev', 'look'); const S = async n => { if (!only || only.includes(n)) await p.shot(`${dir}/bl_${n}.jpg`); };
try {
  await p.until(() => window.__game?.mode === 'menu', 60000); await p.ev(async () => { __game.hold(true); await __game.play('sandbox'); }); await p.until(() => window.__game.mode === 'play', 60000);
  const r = await p.ev(() => {
    const g = __game, B = g.builds(), P = g.P; window.at = (x, y, z, yaw, pitch) => { P.spawn(new g.T.Vector3(x, y, z), yaw); P.pitch = pitch; g.step(.02); }; window.frames = n => { for (let i = 0; i < n; i++) g.adv(1 / 60, {}); }; window.pose = (x, y, z, yaw, pitch) => { P.pos.set(x, y, z); P.vel.set(0, 0, 0); P.yaw = yaw; P.pitch = pitch; P.onGround = true; g.adv(1 / 600, {}); };
    window.put = (t, i, l, j, m, e = 0, d = 0) => B.add({ t, i, l, j, d, e, m }, B.me, { full: true, hp: 9999 }); const W = g.W; window.base = P.pos.clone(); return { oy: B.oy, pos: P.pos.toArray(), n: W.solids.length, min: W.min };
  }); console.log(JSON.stringify(r));
  await p.ev(() => { document.querySelector('#tip').style.display = 'none'; const g = __game, B = g.builds(), P = g.P; P.pos.set(0, 0, 34); P.yaw = 1; P.pitch = .05; frames(20); B.press('Mouse3'); frames(20); B.press('Mouse0'); B.release('Mouse0'); frames(6); }); await S('rise');
  await p.ev(() => { const g = __game, B = g.builds(); window.w = [...B.all.values()][0]; frames(60); window.see = n => { const P = g.P, L = B.tilesOf(w, n).sub(g.cam.position).normalize(); P.yaw = Math.atan2(-L.x, -L.z); P.pitch = Math.asin(L.y); frames(1); }; see(1); B.press('KeyF'); B.press('Mouse0'); frames(2); see(4); frames(3); }); await S('edit');
  await p.ev(() => { __game.builds().release('Mouse0'); frames(45); }); await S('door'); await p.ev(() => { const B = __game.builds(); B.press('Digit2'); B.use(); frames(30); }); await S('open');
  await p.ev(() => { const g = __game, B = g.builds(); B.smash(w, new g.T.Vector3(0, .1, -1).normalize()); frames(12); }); await S('burst');
  await p.ev(() => { const g = __game, B = g.builds(); B.press('KeyC'); g.opt.third = true; frames(40); B.press('Mouse0'); B.release('Mouse0'); B.press('Mouse2'); frames(50); }); await S('third');
  await p.ev(() => { const g = __game; g.opt.third = false; frames(5); g.builds().panel(() => {}); }); await S('keys');
  console.log(JSON.stringify(await p.ev(() => ({ calls: __game.info().calls, tris: __game.info().triangles }))));
} catch (e) { console.log(e.message); } console.log(C.errs.slice(0, 8).join('\n')); await C.close();
