// What the Colosseum costs, CPU and GPU apart, at 1080p, and which part of it costs what. node tools/coloperf.mjs [parts]   GAME_ROOT=<folder> measures another version.
import { launch } from './chrome.mjs'; const parts = process.argv[2] === 'parts', B = await launch('1920,1080');
const VIEWS = { colosseum: [['middle', [0, 0, 0], 0, .02], ['stands', [0, 0, 40], 0, .12], ['wall', [0, 0, 60], 3.14, .1], ['sand', [20, 0, 20], .8, -.5]], sandbox: [['room', [0, 0, 34], 0, 0]], foundry: [['mid', [0, 0, 0], 0, 0]], fair: [['mid', [0, 0, 0], 0, 0]] };
try {
  const p = await B.page('index.html?mute', 'perf'); await p.until(() => window.__game?.mode === 'menu', 60000);
  console.log(await p.ev(() => { const g = __game.R.getContext(), e = g.getExtension('WEBGL_debug_renderer_info'); return g.getParameter(e.UNMASKED_RENDERER_WEBGL) + ' ' + innerWidth + 'x' + innerHeight; }));
  const run = (lv, pos, yaw, pitch, off) => p.ev(async (lv, pos, yaw, pitch, off) => {
    const g = __game; g.hold(true); document.body.requestPointerLock = () => Promise.resolve(); if (g.cur.id !== lv || g.mode !== 'play') await g.play(lv); g.P.pos.set(...pos); g.P.yaw = yaw; g.P.pitch = pitch; g.P.vel.set(0, 0, 0); g.step(.6);
    const gl = g.R.getContext(), px = new Uint8Array(4), sync = () => gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, px), C = [], A = [], root = g.view().root, undo = [];
    const hide = o => { const w = o.visible; o.visible = false; undo.push(() => o.visible = w); };
    if (off === 'crowd') root.traverse(o => { if (o.geometry?.attributes?.wear) hide(o); });
    if (off === 'room') root.children.forEach(o => { if (o.userData.sun === 1) hide(o); });
    if (off === 'leaves') root.children.forEach(o => { if (o.userData.sun === 2) hide(o); });
    if (off === 'sky') root.children.forEach(o => { if (o.renderOrder === 2 && o.geometry.type === 'SphereGeometry') hide(o); });
    if (off === 'shadow') { const s = g.view().sun; s.shadow.autoUpdate = false; undo.push(() => s.shadow.autoUpdate = true); }
    if (off === 'rings') root.children.forEach(o => { if (o.isInstancedMesh) hide(o); });
    if (off === 'hands') g.vm().scene.children.forEach(o => { if (!o.isLight) hide(o); });
    if (off === 'all') root.children.forEach(o => { if (!o.isLight) hide(o); });
    g.R.info.autoReset = false; g.step(.016); for (let i = 0; i < 50; i++) { sync(); g.R.info.reset(); const t = performance.now(); g.step(.016); const m = performance.now(); sync(); if (i > 9) { C.push(m - t); A.push(performance.now() - t); } await 0; }
    undo.reverse().forEach(f => f()); const md = a => a.sort((x, y) => x - y)[20]; return { cpu: md(C), all: md(A), calls: g.R.info.render.calls, tris: g.R.info.render.triangles };
  }, lv, pos, yaw, pitch, off);
  const out = (n, r) => console.log(n.padEnd(26), 'cpu', r.cpu.toFixed(1).padStart(5), ' total', r.all.toFixed(1).padStart(5), 'ms  calls', String(r.calls).padStart(4), ' tris', r.tris);
  for (const lv in VIEWS) for (const [n, ...v] of VIEWS[lv]) { try { out(lv + ' ' + n, await run(lv, ...v, null)); } catch (e) { console.log(lv, e.message.slice(0, 200)); break; } if (parts && lv === 'colosseum') for (const o of ['crowd', 'room', 'leaves', 'sky', 'shadow', 'rings', 'hands', 'all']) out('   without ' + o, await run(lv, ...v, o)); }
} catch (e) { console.log('FAIL', e.message.slice(0, 400)); } console.log(B.errs.slice(0, 3).join('\n')); await B.close();
