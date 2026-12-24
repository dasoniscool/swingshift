// The launcher's trick and shoulder idle in the real game, once and short: seen by you, in third person, stopped by a shot. node tools/tubecheck.mjs <folder>
import { launch } from './chrome.mjs'; const out = process.argv[2], B = await launch('1440,1000');
try {
  const p = await B.page('index.html?mute&dev', 'g'); await p.until(() => window.__game?.mode === 'menu' && window.__strip, 60000);
  const r = await p.ev(async () => {
    document.body.requestPointerLock = () => Promise.resolve(); await __shot('sandbox', { item: 1, pos: [0, 0, -34], t: .5 }); const g = __game, L = g.lab(), P = g.P, o = {}, key = c => { dispatchEvent(new KeyboardEvent('keydown', { code: c })); dispatchEvent(new KeyboardEvent('keyup', { code: c })); }, pics = []; g.hold(true); g.opt.third = false; L.cards = ['rpg']; L.apply(); g.bar().select(1); const v = () => g.vm().lau;
    pics.push(() => { g.step(1.4); key('KeyI'); g.step(1.3); o.film = !!v().film; o.sent = !!g.body3().shw; }, () => g.step(1.0), () => { g.step(4.96 - 2.3); o.nod = +v().nod.toFixed(2); }, () => { g.step(.36); }, () => { g.step(.45); }, () => { g.step(1.6); o.over = !v().film && !v().rk.visible; g.step(4); o.up = +v().up.toFixed(2); });
    pics.push(() => { const m = g.gun().mag; key('KeyI'); g.step(2.9); g.step(1 / 60, { fire: true }); o.shot = [m, g.gun().mag, !v().film, !v().rk.visible]; g.step(.25); o.nod2 = +v().nod.toFixed(3); });
    pics.push(() => { g.opt.third = true; g.step(3); key('KeyI'); g.step(2.8); }, () => { g.step(4.99 - 2.8); o.pitch3 = [+g.cam.rotation.x.toFixed(3), +P.pitch.toFixed(3)]; });
    pics.push(() => { g.step(4); key('KeyI'); g.step(2.4); const a = !!v().film && !!g.body3().shw; key('KeyI'); g.step(.5); o.away = [a, !v().film, !g.body3().shw, !v().rk.visible]; });
    await __strip(pics, 3); return o; });
  console.log(JSON.stringify(r)); await p.shot(out + '/tube.jpg');
} catch (e) { console.log('FAIL', e.stack.slice(0, 900)); } finally { console.log('errors', B.errs.slice(0, 6).join('\n').slice(0, 2000) || 'none'); await B.close(); } process.exit(0);
