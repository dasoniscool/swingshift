// The plasma cannon's two films in the real game, once and short: the shock and its one health, the glass ball and its splinters, stopped by a shot, third person. node tools/orbcheck.mjs <folder> [break]
import { launch } from './chrome.mjs'; const out = process.argv[2], B = await launch('1440,1000');
try {
  const p = await B.page('index.html?mute&dev', 'g'); await p.until(() => window.__game?.mode === 'menu' && window.__strip, 60000);
  const r = await p.ev(async only => {
    document.body.requestPointerLock = () => Promise.resolve(); await __shot('sandbox', { item: 1, pos: [0, 0, -34], t: .5 }); const g = __game, L = g.lab(), P = g.P, o = {}, key = c => { dispatchEvent(new KeyboardEvent('keydown', { code: c })); dispatchEvent(new KeyboardEvent('keyup', { code: c })); }, pics = []; g.hold(true); g.opt.third = false; L.cards = ['plasma']; L.apply(); g.bar().select(1); const v = () => g.vm().plas.orb;
    pics.push(() => { g.step(1.4); o.kind = g.gun().kind; o.hp0 = L.hp; key('KeyI'); g.step(1.28); o.film = v().film?.f.ev[1][1]; }, () => { g.step(.92); o.before = L.hp; }, () => { g.step(.36); o.after = L.hp; }, () => { g.step(.52); });
    pics.push(() => { g.step(3); o.over = !v().film; key('KeyI'); g.step(1.6); o.film2 = v().film?.f.ev[1][1]; }, () => g.step(.75), () => g.step(1.0), () => { g.step(3.72); o.nod = +v().nod.toFixed(2); }, () => { g.step(.46); o.shards = g.fx.shards.length; o.gone = !v().ball.visible; }, () => { g.step(.35); });
    pics.push(() => { g.step(4); key('KeyI'); g.step(1); const m = g.gun().mag; g.step(1 / 60, { fire: true }); g.step(.2); o.shot = [m, g.gun().mag, !v().film]; g.opt.third = true; g.step(3); key('KeyI'); g.step(3.3); }, () => { g.step(4.25); o.shards3 = g.fx.shards.length; });
    if (only) { pics.length = 0; pics.push(() => { g.step(1.4); v().turn = 1; key('KeyI'); g.step(7.505); }, () => g.step(.12), () => g.step(.35), () => { g.opt.third = true; g.step(4); v().turn = 1; key('KeyI'); g.step(1.2); }, () => g.step(2.3), () => g.step(4.02)); }
    await __strip(pics, only ? 3 : 4); return o; }, process.argv[3]);
  console.log(JSON.stringify(r)); await p.shot(out + '/orb.jpg');
} catch (e) { console.log('FAIL', e.stack.slice(0, 900)); } finally { console.log('errors', B.errs.slice(0, 6).join('\n').slice(0, 2000) || 'none'); await B.close(); } process.exit(0);
