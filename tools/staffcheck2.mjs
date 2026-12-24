// The beam, the lightning and the crescent in the real game, once and short. node tools/staffcheck2.mjs <folder>
import { launch } from './chrome.mjs'; const out = process.argv[2], B = await launch('1440,800');
try {
  const p = await B.page('index.html?mute&dev', 'g'); await p.until(() => window.__game?.mode === 'menu' && window.__strip, 60000);
  const r = await p.ev(async () => {
    document.body.requestPointerLock = () => Promise.resolve(); await __shot('sandbox', { item: 1, pos: [0, 0, -34], t: .3 }); const g = __game, L = g.lab(), St = L.G.staff, V = (x, y, z) => new g.T.Vector3(x, y, z), P = g.P, o = {}; g.hold(true); L.cards = ['staff']; L.apply(); g.step(1.2);
    const face = c => { const e = g.cam.position; P.yaw = Math.atan2(-(c.x - e.x), -(c.z - e.z)); P.pitch = Math.atan2(c.y - e.y, Math.hypot(c.x - e.x, c.z - e.z)); }; let best = null; for (const f of L.pw.foes('me')) for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283, s = V(f.c.x + Math.cos(a) * 9, f.c.y + .4, f.c.z + Math.sin(a) * 9), d = f.c.clone().sub(s), l = d.length(), n = L.pw.foes('me').filter(q => q.c.distanceTo(f.c) < 14).length; if (!g.W.ray(s, d.normalize(), l - .5) && g.W.ray(s, V(0, -1, 0), 3) && (!best || n > best[2])) best = [V(s.x, f.c.y - 1.2, s.z), f.id, n]; } o.near = best[2];
    const stand = (off = 0) => { P.spawn(best[0], 0); g.step(.12); face((L.pw.body(best[1])).c); P.yaw += off; g.step(.1); }, hits = []; L.strike = function (id, z, d) { hits.push(id + ':' + d.toFixed(0)); }; const took = () => hits.splice(0).join(' '), set = m => { St.mode = m; St.view.S.set(m); St.cd = 0; g.step(.3); }, go = t => { St.cd = 0; g.step(.017, { fire: true }); g.step(t); };
    const pics = [], add = (...f) => pics.push(...f);
    add(() => { stand(); set('tri'); go(.13); o.lock = St.lock; }, () => g.step(.10), () => g.step(.22), () => { g.step(.24); }, () => { g.step(.8); o.beam = took(); stand(.5); go(.35); });
    add(() => { g.step(1); took(); stand(); set('bolt'); go(.12); }, () => g.step(.055), () => g.step(.06), () => { g.step(1); o.bolt1 = took(); stand(); go(.21); o.n2 = St.storm.n; }, () => { g.step(1); o.bolt2 = took(); stand(); go(.31); });
    add(() => { g.step(1.2); o.bolt3 = took(); stand(); set('moon'); go(.18); }, () => g.step(.09), () => g.step(.11), () => g.step(.20), () => { g.step(.14); });
    add(() => { g.step(1); o.moon = took(); o.away = St.view.away; g.opt.third = true; stand(); set('tri'); go(.35); }, () => { g.step(1); stand(); set('bolt'); go(.19); }, () => { g.step(1); stand(); set('moon'); go(.22); }, () => { g.step(1.3); g.opt.third = false; stand(); set('tri'); g.step(.3); g.vm().staff.inspect(); g.step(2.0); }, () => { g.step(3.5); set('moon'); g.vm().staff.inspect(); g.step(2.0); });
    await __strip(pics, 5); return o; });
  console.log(JSON.stringify(r)); await p.shot(out + '/s2game.jpg');
} catch (e) { console.log('FAIL', e.stack.slice(0, 900)); } finally { console.log('errors', B.errs.slice(0, 6).join('\n').slice(0, 3000) || 'none'); await B.close(); } process.exit(0);
