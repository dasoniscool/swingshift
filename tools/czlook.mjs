// The customizer in the real game: short and muted. node tools/czlook.mjs <folder> [steps]
import { launch } from './chrome.mjs'; const out = process.argv[2], only = process.argv[3]?.split(','), B = await launch('1280,720'), p = await B.page('index.html?mute', 'A'), t0 = Date.now();
const S = {
  menu: () => {}, stand: () => { const c = __game.custom(); c.open(); c.id = 'ak'; c.draw(); },
  prism: () => { const c = __game.custom(); c.click({ w: 'ak' }); c.click({ set: '2' }); c.click({ side: 'optic' }); c.click({ opt: 'prism' }); if (!c.look) c.click({ act: 'look' }); },
  gold: () => { const c = __game.custom(); c.click({ set: '10' }); c.click({ opt: 'viper' }); c.click({ slot: 'trim' }); c.click({ pat: 'camo' }); },
  ham: () => { const c = __game.custom(); c.click({ w: 'ham' }); c.click({ set: '4' }); },
  axe: () => { const c = __game.custom(); c.click({ w: 'scy' }); c.click({ set: '3' }); },
  rail: () => { const c = __game.custom(); c.click({ w: 'rail' }); c.click({ set: '7' }); c.click({ slot: 'glow' }); c.click({ dot: '#35c06a', k: 'c' }); },
  viper: () => { const c = __game.custom(); c.click({ w: 'ak' }); c.click({ side: 'optic' }); c.click({ act: 'look' }); },
  blink: () => { const c = __game.custom(); c.click({ w: 'gun' }); c.click({ set: '1' }); c.click({ side: 'optic' }); c.click({ opt: 'blink' }); c.click({ act: 'look' }); },
  trail: () => { const c = __game.custom(); c.click({ side: 'trail' }); c.click({ tm: 'rainbow' }); },
  beam: () => { const c = __game.custom(); c.click({ w: 'rail' }); c.click({ side: 'trail' }); c.click({ tm: 'two' }); },
  hip: () => { const c = __game.custom(); c.click({ tab: 'cross' }); c.click({ w: 'ak' }); c.click({ act: 'walk' }); },
  optic: () => { const c = __game.custom(); c.click({ kind: 'optic' }); c.click({ pre: '3' }); }, scope: () => { const c = __game.custom(); c.click({ kind: 'scope' }); }, screen: () => { const c = __game.custom(); c.click({ tab: 'guns' }); c.click({ w: 'snipe' }); c.click({ side: 'optic' }); c.click({ opt: 'square' }); if (!c.look) c.click({ act: 'look' }); },
  name: () => { const c = __game.custom(); c.click({ tab: 'name' }); c.rename('Grapple Gary'); c.draw(); }, options: () => { __game.custom().close(); document.querySelector('[data-a=opt]').click(); },
  play: async () => { document.body.requestPointerLock = () => Promise.resolve(); const g = __game; g.hold(true); await g.play('range'); g.bar().select(1); const L = g.lab(); L.cards = ['ak']; L.apply(); g.step(1.2); g.step(.45, { ads: true }); g.step(.12, { ads: true, fire: true }); },
};
try { await p.until(() => window.__game?.mode === 'menu', 40000); let n = 0; for (const k of only || Object.keys(S)) { const r = await p.ev(async f => { try { await (0, eval)('(' + f + ')')(); } catch (e) { return e.stack.slice(0, 400); } }, S[k].toString()); await p.ev(ms => new Promise(r => setTimeout(r, ms)), k === "play" ? 100 : 500); await p.shot(`${out}/${String(n++).padStart(2, '0')}-${k}.jpg`); if (r) console.log(k, r); } } catch (e) { console.log('FAIL', e.stack.slice(0, 700)); }
console.log('errors', [...new Set(B.errs)].slice(0, 6), (Date.now() - t0) / 1000 + ' s'); await B.close(); process.exit(0);
