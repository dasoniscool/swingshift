// Sounds of Free For All. For now all made here; recorded CC0 shots and reloads are still to be put in (see tools/_ffa-plan.md).
const OWN = { tick: 'ui', go: 'check', won: 'check', lost: 'miss', killed: 'ready', streak: 'ready', crate: 'ready', dry: 'rip_none', no: 'miss', raise: 'slot', pin: 'rv_latch', cloth: 'rip_cloth', magOut: 'rv_open', magTouch: 'rv_latch', magIn: 'rip_shut', boltBack: 'rv_cock', boltShut: 'rip_shut', slideBack: 'rv_cock', slideShut: 'rip_shut', grab: 'rip_grab' };
const FAR = { boom: ['rocketBoom', 160, 14], flare: ['rocketFire', 90, 10], crateLand: ['thud', 60, 8], deploy: ['rip_shut', 30, 5], whistle: ['whoosh', 90, 14], plane: ['whoosh', 90, 14], gust: ['whoosh', 90, 14], radio: ['rv_latch', 20, 4], swish: ['whoosh', 18, 3], stab: ['rip_flesh', 24, 4], clang: ['rip_touch', 30, 5], reload: ['rv_open', 18, 3], sawHit: ['rip_bite', 45, 6], glass: ['glass', 50, 7], clink: ['rip_bounce', 26, 4], fall: ['thud', 26, 4], step: ['step', 20, 3], jump: ['jump', 16, 3], land: ['land', 24, 4], slide: ['jump', 20, 3] };
export class Noise {
  constructor(G) { this.G = G; }
  quiet() {}
  old(e) { this.G.au.play(e); }
  mine(n, x) { const A = this.G.au; if (n === 'hit' || n === 'hithead') { A.noise(.03, n === 'hit' ? 2600 : 4200, 2, .35, 'bandpass', 1500); return; } if (n === 'ouch') { A.noise(.10, 420, .8, .5, 'lowpass', 120); return; } if (n === 'sweep') { A.tone(.25, 900, 1300, .06); return; } if (OWN[n]) A.play(OWN[n], x); }
  at(n, p, x) { const q = FAR[n], A = this.G.au; if (!q) return; if (!p) return A.soft(q[0], x, .7); A.playAt(q[0], x, p, this.G.cam, q[1], 0, 1, { near: q[2] }); }
  shot(g, m, mine) { const A = this.G.au, k = g.kind, n = { saw: 'rip_fire', rocket: 'rocketFire', revolver: 'rev', pistol: 'shot' }[k] || 'ak'; if (g.quiet) { const f = () => { A.noise(.06, 1500, .8, .5, 'lowpass', 260); A.noise(.03, 3600, 1.6, .12, 'bandpass', 2200); }; mine ? f() : A.spot(f, { x: m.pos.x, y: m.pos.y + 2, z: m.pos.z }, this.G.cam, 40, { near: 4 }); return; } mine ? A.soft(n, 1, .8) : A.playAt(n, 1, { x: m.pos.x, y: m.pos.y + 2, z: m.pos.z }, this.G.cam, 150, 0, 1, { near: 12 }); }
  hitWall(p) { const A = this.G.au; A.spot(() => A.noise(.05, 1900, 1.2, .3, 'bandpass', 700), p, this.G.cam, 26, { near: 4 }); }
  whiz(p) { const A = this.G.au; A.spot(() => A.play('whip', .5), p, this.G.cam, 8, { near: 3 }); }
}
