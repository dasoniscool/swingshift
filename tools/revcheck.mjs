// The revolver in the real game, once and short: shoot, toss, ricochet, reload, inspect, Power TV. node tools/revcheck.mjs <folder>
import { launch } from './chrome.mjs'; const out = process.argv[2], B = await launch('1500,860');
try {
  const p = await B.page('index.html?mute&dev', 'g'); await p.until(() => window.__game?.mode === 'menu' && window.__strip, 60000);
  const r = await p.ev(async () => {
    document.body.requestPointerLock = () => Promise.resolve(); await __shot('sandbox', { item: 1, pos: [0, 0, -34], t: .5 }); const g = __game, L = g.lab(), C = L.G.coins, G = g.gun(), V = (x, y, z) => new g.T.Vector3(x, y, z), o = {}; g.hold(true); L.cards = ['rev']; L.apply(); g.step(1.3); o.kind = G.kind; o.mag = G.mag + '/' + G.cap; o.slot = g.bar().items[1].name;
    // someone to shoot at: stand 14 m in front of a target
    const ts = g.targets().list.filter(t => !t.dead), P = g.P; const face = p => { const e = g.cam.position; P.yaw = Math.atan2(-(p.x - e.x), -(p.z - e.z)); P.pitch = Math.atan2(p.y - e.y, Math.hypot(p.x - e.x, p.z - e.z)); };
    const f = L.pw.foes('me').map(f => f.c.clone()); o.foes = f.length; let best = null; for (const c of f) for (const [x, z] of [[0, 13], [13, 0], [0, -13], [-13, 0]]) { const q = V(c.x + x, c.y - 1.2, c.z + z), h = g.W.ray(V(q.x, c.y + 1, q.z), c.clone().sub(V(q.x, c.y + 1, q.z)).normalize(), 12); if (!h && !best) best = [q, c]; } const stand = () => { P.spawn(best[0], 0); g.step(.2); face(best[1]); g.step(.05); }; stand();
    const hits = []; const st = L.strike; L.strike = function (id, z, d) { hits.push([z, Math.round(d)]); return st.apply(this, arguments); }; const pics = []; let coinP;
    pics.push(() => { g.step(.6); });
    pics.push(() => { g.step(.017, { fire: true }); g.step(.02); o.plain = JSON.stringify(hits.splice(0)); o.mag2 = G.mag; });
    pics.push(() => { g.step(.6); P.pitch += .12; g.step(.017, { alt: true }); g.step(.2); g.step(.017, { alt: true }); g.step(.2); g.step(.017, { alt: true }); g.step(.16); o.coins = C.list.length; o.left = C.n; });
    pics.push(() => { const c = C.list[1].p.clone(); face(c); g.step(.0166); const c2 = C.list[1].p.clone(); face(c2); g.cam.updateMatrixWorld(); const b = C.list.length; g.step(.017, { fire: true }); g.step(.1); o.chain = b + ' > ' + C.list.length; });
    pics.push(() => { g.step(.12); o.rico = JSON.stringify(hits.splice(0)); });
    pics.push(() => { stand(); G.startReload(); g.step(.5); }); pics.push(() => { g.step(.75); }); pics.push(() => { g.step(6); o.mag3 = G.mag; o.reloaded = !G.reload; });
    const key = c => dispatchEvent(new KeyboardEvent('keydown', { code: c }));
    pics.push(() => { g.step(.8); key('KeyI'); o.film = !!g.vm().rev.film; g.step(1.0); }); pics.push(() => { g.step(2.7); }); pics.push(() => { g.step(6.5); key('KeyI'); g.step(1.2); o.film2 = !!g.vm().rev.film; });
    pics.push(() => { g.step(.017, { fire: true }); g.step(.05); o.stopped = !g.vm().rev.film; o.mag4 = G.mag; L.turn(5); g.step(.2); }); await __strip(pics, 4);
    const tv = document.createElement('canvas'), s = L.sheet(5).image; tv.width = 1200; tv.height = 675; tv.getContext('2d').drawImage(s, 0, 0, 1200, 675); o.tv = tv.toDataURL('image/jpeg', .8); return o; });
  (await import('fs')).writeFileSync(out + '/tv.jpg', Buffer.from(r.tv.split(',')[1], 'base64')); delete r.tv; console.log(JSON.stringify(r)); await p.shot(out + '/game.jpg');
} catch (e) { console.log('FAIL', e.stack.slice(0, 700)); } finally { console.log('errors', B.errs.slice(0, 5).join('\n') || 'none'); await B.close(); } process.exit(0);
