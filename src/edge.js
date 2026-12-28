// What the cards for blades do, by the same rules as tricks.js, with a few moments of their own:
//   cut(X, k, c): a blade is about to land; gives how much harder, and may add to c.fx or change c.kick      landed(X, k, c): it did, c.dmg is what it took
//   swing(X, k, s): something is swung      swift(X, k): extra swing speed right now
// c = { id, r, T, p, d, o, raw, fx, kick }: who, their body, where, which way, what the weapon said about the blow, its damage before any of this
import { V, UP, cl } from './spells.js'; import { BIG } from './size.js';
const p7 = k => k ** .7, more = (m, k) => 1 + (m - 1) * k, own = X => ({ own: true, who: X.O.me, p: X.self()?.c || X.P.pos }), box = (s, id) => s[id] ||= {};
const pulse = (X, id) => (X.st[id]?.t || 0) > X.t, left = (X, id, of) => cl((X.st[id].t - X.t) / of, 0, 1), start = (X, id, s) => { const b = box(X.st, id); b.t = X.t + s; return b; };
const fwd = yaw => V(-Math.sin(yaw), 0, -Math.cos(yaw)), behind = c => !!c.T && fwd(c.T.yaw).dot(V(c.d.x, 0, c.d.z).normalize()) > .35, share = c => c.r ? c.r.hp / (c.r.St?.hp || 100) : 1, airborne = X => !X.P.onGround && !X.P.wall;
const front = (X, by) => { const b = by && X.body(by); if (!b) return false; const d = b.pos.clone().sub(X.P.pos).setY(0); return d.lengthSq() < .01 || d.normalize().dot(fwd(X.P.yaw)) > .2; };
const fx = (...e) => ({ cut(X, k, c) { c.fx.push(...e.map(([n, x, m]) => [n, m ? Math.min(x * p7(k), m) : x * p7(k)])); return 1; } }), times = (m, when) => ({ cut: (X, k, c) => when(X, c) ? more(m, k) : 1 });
const every = (id, n, name, z = 1) => ({ swing(X, k, s) { if (X.every(id, n)) X.cast(name, s.p, s.d.clone().multiplyScalar(z), p7(k)); } });
const near = (X, c, r, skip) => X.foes(X.O.me).filter(f => f.id !== skip && f.c.distanceTo(c) < r + .45 * f.size && !X.wall(c, f.c));

export const EDGE = {
  bloodthirst: { landed: (X, k, c) => X.O.heal(Math.min(c.dmg, 110) * .3 * k) }, serrated: fx(['bleed', 9]), flametongue: fx(['burn', 12]), frostedge: fx(['slow', 1.3, 2.6]),
  staticedge: { landed(X, k, c) { if (!c.T || !X.every('staticedge', 3)) return; for (const f of near(X, c.T.c, 12, c.id).sort((a, b) => a.c.distanceTo(c.T.c) - b.c.distanceTo(c.T.c)).slice(0, 2)) { X.cast('zap', c.T.c, f.c, 0); X.hurt(own(X), f.id, 18 * p7(k), f.c, f.c.clone().sub(c.T.c), { col: '#a9c4ff', quiet: true }); } } },
  concussion: { cut(X, k, c) { if (X.every('concussion', 3, .4)) { c.fx.push(['stun', Math.min(.5 * p7(k), 1)]); c.bell = 1; } return 1; }, landed(X, k, c) { if (c.bell) X.cast('ding', c.p, c.d, 1, c.id); } },
  uplift: { cut(X, k, c) { if (!X.P.sliding) return 1; c.fx.push(['up', 13 + 2 * k]); return more(1.3, k); } },
  backstab: { cut(X, k, c) { if (!behind(c)) return 1; c.back = 1; return more(1.6, k); }, landed(X, k, c) { if (c.back) X.O.ui.number(c.p, 'BACKSTAB', '#c45aff'); } },
  deathabove: times(1.45, X => airborne(X) && X.P.vel.y < -2.5), momentum: { cut: (X, k) => 1 + .6 * k * cl((X.P.vel.length() - 4) / 16, 0, 1) },
  riposte: { hurt(X, k, n, by) { if (by) start(X, 'riposte', 5); }, cut: (X, k) => pulse(X, 'riposte') ? more(1.7, k) : 1, landed(X) { if (pulse(X, 'riposte')) { X.st.riposte.t = 0; X.G.au.play('last'); } }, tag: X => pulse(X, 'riposte') && ['YOUR TURN', '#ff9ab0', left(X, 'riposte', 5)] },
  combo: { cut: (X, k) => pulse(X, 'combo') ? 1 + .12 * k * Math.min(X.st.combo.n, 6) : 1, landed(X, k, c) { const n = pulse(X, 'combo') ? X.st.combo.n + 1 : 1; start(X, 'combo', 4).n = n; if (n > 1) X.cast('combo', c.p, c.d, Math.min(n, 7)); }, tag: X => pulse(X, 'combo') && X.st.combo.n > 0 && ['COMBO x' + X.st.combo.n, '#ff5ad0', left(X, 'combo', 4)] },
  firstcut: times(1.45, (X, c) => share(c) > .985), executioner: times(1.75, (X, c) => share(c) < .4),
  sweep: { landed(X, k, c) { if (!c.T || !X.wait('sweep', .06)) return; X.cast('sweep', c.T.c, c.d, 1); for (const f of near(X, c.T.c, 4.5, c.id)) X.hurt(own(X), f.id, Math.min(c.dmg, 110) * .45 * p7(k), f.c, f.c.clone().sub(c.T.c).setY(.4), { kick: 8, col: '#ffc46a' }); } },
  parry: { guard(X, k, dmg, by) { if (X.t - (X.swingT ?? -9) > .35 || !front(X, by)) return dmg; X.cast('clang', X.eye(X.O.me)?.p || X.P.pos, fwd(X.P.yaw)); return dmg * .4 ** p7(k); } },
  lunge: { swing(X, k, s) { const P = X.P, d = s.d.clone(); if (P.onGround) d.setY(0); if (d.lengthSq() < .01 || !X.wait('lunge', .25)) return; P.vel.addScaledVector(d.normalize(), 6 + 2.5 * k); } },
  meathook: { cut(X, k, c) { const b = c.T, P = X.P.pos; if (!b) return 1; const d = P.clone().sub(b.pos), L = d.length(); if (L > 2.2) { d.divideScalar(L).multiplyScalar(6 + 2.5 * Math.min(k, 3)); c.fx.push(['tug', d.x, 3, d.z]); c.kick *= .2; } return 1; } },
  knockout: { cut(X, k, c) { c.kick = Math.min((c.kick || 5) * more(1.8, k), 70); return 1; } },
  duelist: times(1.3, (X, c) => c.T && !X.foes(X.O.me).some(f => f.id !== c.id && f.c.distanceTo(X.P.pos) < 14)), crowd: { cut: (X, k) => 1 + .18 * k * Math.min(X.foes(X.O.me).filter(f => f.c.distanceTo(X.P.pos) < 9).length, 5) },
  onaroll: { kill(X) { start(X, 'onaroll', 7); X.G.au.play('ready'); }, cut: (X, k) => pulse(X, 'onaroll') ? more(1.4, k) : 1, speed: (X, k) => pulse(X, 'onaroll') ? 1 + .25 * p7(k) : 1, tag: X => pulse(X, 'onaroll') && ['ON A ROLL', '#8aff9a', left(X, 'onaroll', 7)] },
  ghostblow: { landed(X, k, c) { if (!X.every('ghostblow', 4)) return; const n = Math.min(c.dmg, 110) * .6 * p7(k), d = c.d.clone(); X.O.after(.32, () => { const b = X.body(c.id); if (!b) return; X.cast('again', b.c, d, 1, c.id); X.hurt(own(X), c.id, n, b.c, d.clone(), { col: '#c8b4ff', kick: 5 }); }); } },
  bloodhound: { tick(X) { const s = box(X.st, 'bloodhound'); if (!X.wait('bloodhound', .25)) return; const f = X.foes(X.O.me).find(f => f.r && f.r.hp < (f.r.St?.hp || 100) / 2 && f.c.distanceTo(X.P.pos) < 30); if (f) s.t = X.t + .4; }, speed: (X, k) => pulse(X, 'bloodhound') ? 1 + .25 * p7(k) : 1, tag: X => pulse(X, 'bloodhound') && ['ON THE SCENT', '#ff6a5a', 1] },
  afterglow: { landed: X => { start(X, 'afterglow', 1.6); }, speed: (X, k) => pulse(X, 'afterglow') ? 1 + .3 * p7(k) : 1 },
  // ── moving about
  wallkick: { event(X, k, n) { if (n !== 'wallJump') return; const v = X.P.vel, m = 1 + .35 * p7(k); v.x *= m; v.z *= m; start(X, 'wallkick', 2); X.cast('gustring', X.P.pos.clone(), v.clone().normalize(), 1); }, speed: (X, k) => pulse(X, 'wallkick') ? 1 + .3 * p7(k) : 1 },
  longjump: { event(X, k, n) { const v = X.P.vel, s = Math.hypot(v.x, v.z); if (n !== 'jump' || s < 6.5 || s > 26) return; const m = 1 + .22 * p7(k); v.x *= m; v.z *= m; } },
  tackle: { tick(X, k) { const P = X.P; if (!P.sliding || P.speed < 5) return; const s = box(X.st, 'tackle'); for (const f of X.foes(X.O.me)) if (Math.hypot(f.pos.x - P.pos.x, f.pos.z - P.pos.z) < 1.5 + .4 * f.size && Math.abs(f.pos.y - P.pos.y) < 1.4 && !(s[f.id] > X.t)) { s[f.id] = X.t + 1.3; const d = P.vel.clone().setY(0).normalize(); X.cast('trip', f.pos, d, 1, f.id); X.hurt(own(X), f.id, 24 * p7(k), f.c, d.setY(.3), { kick: 7, col: '#aaff6a', fx: [['stun', .45], ['up', 6]] }); } } },
  hunter: { tick(X) { if (!X.wait('hunter', .15)) return; const P = X.P, v = V(P.vel.x, 0, P.vel.z), L = v.length(), s = box(X.st, 'hunter'); if (L < 3) return; v.divideScalar(L); if (X.foes(X.O.me).some(f => { const d = f.c.clone().sub(P.pos).setY(0), l = d.length(); return l < 45 && l > .5 && d.dot(v) / l > .9; })) s.t = X.t + .35; }, speed: (X, k) => pulse(X, 'hunter') ? 1 + .25 * p7(k) : 1 },
  // ── the short grapple
  cleanrel: { event(X, k, n) { if (n === 'attach') box(X.st, 'cleanrel').at = X.t; if (n === 'release' && X.t - (X.st.cleanrel?.at ?? -9) < 1.2) { X.P.hook.part = .5 ** Math.min(k, 3); X.G.au.play('ready'); } } },
  freshrope: { kill(X) { if (X.P.hook.cool > 0) X.P.hook.cool = .001; } }, grappler: { landed(X, k) { const h = X.P.hook; if (h.cool > 0) h.cool = Math.max(h.cool - 2 * k, .001); } },
  dropin: { event(X, k, n) { if (n === 'release') start(X, 'dropin', 1.5); }, cut: (X, k) => pulse(X, 'dropin') ? more(1.55, k) : 1, tag: X => pulse(X, 'dropin') && ['DROP IN', '#ff7ac0', left(X, 'dropin', 1.5)] },
  // ── the bat
  batball: every('batball', 3, 'batball'), batcork: { cut(X, k, c) { if (!c.o.bat) return 1; c.kick = Math.min(c.kick * more(1.3, k), 75); return more(1.35, k); } },
  batslam: { landed(X, k, c) { if (c.o.smash && c.T && X.wait('batslam', .3)) X.cast('slam', c.T.c, c.d, p7(k), c.id); } }, batbunt: { cut(X, k, c) { if (!c.o.bat || !c.o.punch || c.raw > 33) return 1; c.fx.push(['stun', Math.min(.6 * p7(k), 1)]); c.bunt = 1; return more(1.3, k); }, landed(X, k, c) { if (c.bunt) X.cast('ding', c.p, c.d, 1, c.id); } },
  batwind: times(1.7, (X, c) => c.o.bat && !c.o.punch), batsteal: { landed: X => { start(X, 'batsteal', 2); }, speed: (X, k) => pulse(X, 'batsteal') ? 1 + .45 * p7(k) : 1, tag: X => pulse(X, 'batsteal') && ['RUN', '#ffb0a0', left(X, 'batsteal', 2)] },
  // ── the kunai
  kunfan: every('kunfan', 5, 'kunfan'), kunviper: { cut(X, k, c) { if (c.o.cut) c.fx.push(['venom', 9 * p7(k)]); return 1; } }, kunback: { cut(X, k, c) { if (!behind(c)) return 1; c.back = 1; return 1 + k; }, landed(X, k, c) { if (c.back) X.cast('shade', c.p, c.d, 1, c.id); } }, kunweight: times(1.7, (X, c) => c.o.thrown),
  kunstep: { landed(X, k, c) { if (!c.o.thrown || !c.T || (X.last.kunstep ?? -99) + 5 * .8 ** (k - 1) > X.t) return; X.O.after(.09, () => { const b = X.body(c.id); if (!b || X.O.down) return; const f = fwd(b.yaw), from = X.P.pos.clone(); for (const a of [0, .9, -.9, 1.8, -1.8, Math.PI]) { const s = f.clone().applyAxisAngle(UP, Math.PI + a).multiplyScalar(1.5 + .5 * b.size), q = b.pos.clone().add(s); q.y += .1; if (!X.free(q) || X.wall(b.c, q.clone().setY(q.y + 1))) continue; X.last.kunstep = X.t; X.put(q, V(0, 1, 0)); const d = b.pos.clone().sub(q); X.P.yaw = Math.atan2(-d.x, -d.z); X.P.pitch = -.05; X.cast('step', from, q, 1); X.G.C.punch += 7; return; } }); } },
  kunveil: { landed(X, k, c) { if (c.o.cut && X.wait('kunveil', 4 * .85 ** (k - 1))) { X.goneT = Math.max(X.goneT, 1 + .3 * (k - 1)); X.cast('veil', X.P.pos, UP); } }, tag: X => X.goneT > 0 && ['HIDDEN', '#b8c0d0', cl(X.goneT, 0, 1)] },
  // ── the axe
  axecomet: every('axecomet', 2, 'axecomet'), axehot: { cut(X, k, c) { if (c.o.axe) c.fx.push(['burn', 15 * p7(k)]); return 1; } }, axeflare: { landed(X, k, c) { if (c.o.axe && c.T && X.wait('axeflare', .3)) X.cast('flare', c.T.c, UP, p7(k), c.id); } }, axenoon: times(1.45, (X, c) => c.o.axe && airborne(X)), axewarm: { landed(X, k, c) { if (c.o.axe) X.O.heal(14 * k); } },
  // ── the hammer
  hamrock: every('hamrock', 2, 'hamrock'), hamcore: { cut(X, k, c) { c.kick = Math.min(c.kick * more(1.4, k), 75); return 1; } }, hampin: { cut(X, k, c) { if (c.o.ham === 1 || c.o.ham === 3) c.fx.push(['root', Math.min(.9 * p7(k), 1.8)]); return 1; } }, hamfloat: { cut(X, k, c) { if (c.o.ham && c.o.ham !== 4 && !X.has('hampin')) { c.fx.push(['float', Math.min(1.1 * p7(k), 1.8)]); c.kick *= .5; } return 1; } },
  hamquake: { landed(X, k, c) { if (!c.o.ham || !c.T || !X.wait('hamquake', .5)) return; const p = c.T.pos.clone(); X.O.after(.45, () => X.cast('tremor', p, UP, p7(k))); } }, hamwall: { guard: (X, k, dmg) => X.G.punch.ham.busy || X.G.punch.ham.air.on ? dmg * .65 ** p7(k) : dmg },
  // ── the scythe
  scyskull: every('scyskull', 2, 'scyskull'), scysoul: { kill(X, k, id, p) { const s = box(X.st, 'scysoul'); s.n = (s.n || 0) + 1; X.cast('soul', p.clone().setY(p.y + 1.1)); }, cut: (X, k) => 1 + .18 * k * (X.st.scysoul?.n || 0), tag: X => X.st.scysoul?.n && ['SOULS x' + X.st.scysoul.n, '#c06aff', 1] },
  scydrain: { landed(X, k, c) { if (c.o.scy || c.o.sick) { X.O.heal(Math.min(c.dmg, 110) * .5 * k); X.cast('drain', c.p, UP, 1, c.id); } } }, scydread: { cut(X, k, c) { if (c.o.scy) c.fx.push(['slow', Math.min(1.5 * p7(k), 3)], ['spin', 1]); return 1; }, landed(X, k, c) { if (c.o.scy && X.wait('scydread', .5)) X.cast('dread', c.p, c.d, 1, c.id); } }, scydue: times(1.8, (X, c) => (c.o.scy || c.o.sick) && share(c) < .45), scymoon: times(1.8, (X, c) => c.o.sick),
  // ── the Buster Sword
  busfire: every('busfire', 3, 'busfire'), buslimit: { cut(X, k, c) { if (c.o.bust !== 1 || X.G.punch.bus.kind !== 4) return 1; c.lim = 1; return more(1.9, k); }, landed(X, k, c) { if (c.lim) X.cast('limit', c.p, c.d, 1, c.id); } }, busbeam: times(2, (X, c) => c.o.bust === 2),
  busguard: { guard: (X, k, dmg, by) => !X.G.punch.bus.busy && front(X, by) ? (X.wait('busguard', .3) && X.cast('clang', X.P.pos.clone().setY(X.P.pos.y + 1.6), fwd(X.P.yaw)), dmg * .6 ** p7(k)) : dmg },
  buscleave: { landed(X, k, c) { if (c.o.bust !== 1 || !c.T || !X.wait('buscleave', .06)) return; X.cast('cleave', c.T.c, c.d, 1); for (const f of near(X, c.T.c, 5, c.id)) if (f.c.clone().sub(c.T.c).setY(0).normalize().dot(c.d) > .1) X.hurt(own(X), f.id, Math.min(c.dmg, 130) * .5 * p7(k), f.c, c.d.clone(), { kick: 10, col: '#ffd07a' }); } }, buswill: times(1.55, X => X.O.hp < X.O.St.hp / 2),
  // ── the Tether Twinblades
  twinwind: every('twinwind', 3, 'twinwind'), twinchain: times(1.6, (X, c) => c.fx.some(e => e[0] === 'reel')), twinshock: { landed(X, k, c) { if (!c.fx.some(e => e[0] === 'reel') || !c.T) return; const h = X.self()?.c; if (h) X.cast('zap', h, c.T.c, 0); X.O.after(.1, () => { const b = X.body(c.id); if (b) X.hurt(own(X), c.id, 14 * p7(k), b.c, UP.clone(), { col: '#9fc4ff', fx: [['stun', .5]] }); }); } },
  twindance: { landed(X) { const n = pulse(X, 'twindance') ? Math.min(X.st.twindance.n + 1, 6) : 1; start(X, 'twindance', 4).n = n; }, swift: (X, k) => pulse(X, 'twindance') ? .16 * X.st.twindance.n * p7(k) : 0, tag: X => pulse(X, 'twindance') && ['DANCE x' + X.st.twindance.n, '#ff6a9a', left(X, 'twindance', 4)] },
  twintwice: { landed(X, k, c) { if (!c.o.twin || Math.random() > Math.min(.34 * k, .8)) return; const d = c.d.clone(); X.O.after(.13, () => { const b = X.body(c.id); if (!b) return; X.cast('again', b.c, d, 1, c.id); X.hurt(own(X), c.id, Math.min(c.dmg, 90), b.c, d, { col: '#ffc0e0' }); }); } }, twinopen: { cut(X, k, c) { if (c.o.twin) c.fx.push(['bleed', 10 * p7(k)]); return 1; } },
};
export const isBlade = o => !!(o.punch || o.bat || o.cut || o.thrown || o.axe || o.sun || o.ham || o.scy || o.sick || o.bust || o.twin || o.shd || o.mj);
let blow = 0;
// everything the cards add to one blow. Called by strike(), for a match and for the Power TV
export function sharpen(O, id, dmg, p, d, o) {
  const St = O.St, X = O.pw, r = O.R.get(id), c = { id, r, T: r && X.other(r), p: p.clone(), d: d.clone(), o, raw: dmg, fx: [...(o.fx || [])], kick: o.kick || 0 }; let m = St.edge || 1;
  if (St.melee) { // the older damage cards, which otherwise only ask about bullets
    const P = X.P, sp = P.vel.length(), key = c.key = 'blow' + ++blow, b = c.b = { sd: key, spec: {}, form: {}, s: 0 }; m *= St.dmg; if (St.berserk && O.hp < St.hp / 2) m *= 1 + .5 * St.berserk; if (St.rush) m *= 1 + .7 * St.rush * Math.min(sp, 22) / 22; if (St.sky && airborne(X)) m *= 1 + .4 * St.sky; if (St.exec && share(c) < .5) m *= 1 + .5 * St.exec; if (St.stunt && (P.wall || P.hook.state === 'on' || P.sliding)) m *= 1 + .45 * St.stunt;
    if (St.crit && Math.random() > .8 ** St.crit) { m *= 2.5; O.ui.number(p, 'LUCKY', '#ffd34d'); } if (O.grudge) { dmg += O.grudge; O.grudge = 0; } m *= X.mult(b, St, id); c.fx.push(...X.fx(id, 'body', b)); if (St.frost) c.fx.push(['slow', 1.2]);
  }
  for (const [T, k] of X.tk) if (T.cut) m *= T.cut(X, k, c) ?? 1; c.dmg = dmg * Math.min(m, 12); return c;
}
export function sharpened(O, c) { const X = O.pw; if (O.down) return; X.each('landed', c); if (O.St.melee) { X.hit(c.id, 'body', c.dmg, c.p, c.d, c.b, null); } }
// a weapon comes round: called for every swing of everything
export function swung(O, e, d) { const X = O?.pw; if (!X || O.down || !O.fighting) return; X.swingT = X.t; if (X.any()) X.each('swing', { p: e.clone().addScaledVector(d, X.wall(e, e.clone().addScaledVector(d, 1.3)) ? .3 : 1.1).add(V(0, -.2 * BIG, 0)), d: d.clone() }); }
export function swift(O) { const St = O.St; if (St.jab0 === undefined) St.jab0 = St.jab || 0; let q = 0; for (const [T, k] of O.pw.tk) if (T.swift) q += T.swift(O.pw, k); St.jab = St.jab0 + q; }

