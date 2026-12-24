// Do the staff's spells always land? Many casts at many distances, no pictures. node tools/staffhits.mjs [mode,mode,...]
import { launch } from './chrome.mjs'; const MO = (process.argv[2] || 'arcane,star,square').split(','); const B = await launch('480,300');
try {
  const p = await B.page('index.html?mute&dev', 'g'); await p.until(() => window.__game?.mode === 'menu' && window.__shot, 60000);
  console.log(JSON.stringify(await p.ev(async MO => {
    document.body.requestPointerLock = () => Promise.resolve(); await __shot('sandbox', { item: 1, pos: [0, 0, -34], t: .3 }); const g = __game, L = g.lab(), St = L.G.staff, V = (x, y, z) => new g.T.Vector3(x, y, z), P = g.P; g.hold(true); L.cards = ['staff']; L.apply(); g.step(1.2);
    const hits = []; L.strike = function (id, z, d) { hits.push([id, d]); }; const o = {}, miss = [], face = q => { const e = g.cam.position; P.yaw = Math.atan2(-(q.x - e.x), -(q.z - e.z)); P.pitch = Math.atan2(q.y - e.y, Math.hypot(q.x - e.x, q.z - e.z)); };
    for (const m of MO) for (const D of [1.6, 3, 6, 12, 22]) { St.mode = m; St.view.S.set(m); let n = 0, all = 0; const F = L.pw.foes('me'); for (let i = 0; i < F.length && all < 6; i++) { const f = L.pw.foes('me').find(x => x.id === F[i].id); if (!f) continue; const a = i * 2.4, q = V(f.c.x + Math.cos(a) * D, f.c.y - 1.2, f.c.z + Math.sin(a) * D), s = V(q.x, f.c.y + .6, q.z), dir = f.c.clone().sub(s), len = dir.length(); if (g.W.ray(s, dir.normalize(), len - .5) || !g.W.ray(s, V(0, -1, 0), 3)) continue;
        P.spawn(q, 0); g.step(.12); const now = L.pw.foes('me').find(x => x.id === f.id); face((now || f).c); P.yaw += (i % 3 - 1) * .05; g.step(.08); if (St.lock === null) continue; const id = St.lock; St.cd = 0; hits.length = 0; g.step(.017, { fire: true }); g.step(1.5); all++; if (hits.some(h => h[0] === id)) n++; else miss.push([m, D, id, hits.length]); } o[m + ' ' + D + 'm'] = n + '/' + all; }
    return { o, miss: miss.slice(0, 12) }; }, MO)));
} catch (e) { console.log('FAIL', e.stack.slice(0, 700)); } finally { console.log('errors', B.errs.slice(0, 3).join('\n') || 'none'); await B.close(); } process.exit(0);
