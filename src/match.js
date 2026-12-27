// Rules of the Rounds mode. The host runs this; everyone else just receives the resulting state object.
import { deal, rng, BY, BLADES, bladeOf } from './cards.js'; import { MAPS, ROOMS } from './levels.js';
export const T = { count: 3.2, over: 3.2, pick: 25, zone: 45, close: 70 }, SPAWNS = 8, MELEE = ['colosseum', 'arena', 'foundry', 'canal']; // the first one is made for blades, the others are small enough
export const HMAPS = { mart: 'Wowmart', desert: 'Desert', street: 'Town', garden: 'Garden', kitchen: 'Kitchen' }; // prop hunt maps
export const fresh = () => ({ phase: 'lobby', round: 0, goal: 5, map: MAPS[0], hmap: 'street', game: 'rounds', ns: 1, hb: 0, sb: 0, seed: 1, t: 0, P: {}, offers: {}, picks: {}, won: null, champ: null });
// prop hunt: how many players seek, and whether both sides have somebody
export function sides(s) { const n = Object.keys(s.P).length; let k = Math.min(s.ns, n); if (n - k + s.hb < 1) k = Math.max(0, n - 1); if (k + s.sb < 1) k = Math.min(1, n); return { ns: k, ok: n - k + s.hb > 0 && k + s.sb > 0 }; }
export const armed = k => typeof k === 'string' && Object.hasOwn(BY, k) && BY[k].tier === 4;
export class Match {
  constructor(state, send, random = Math.random) { this.s = state || fresh(); this.send = send; this.rand = random; this.wait = 0; }
  get ids() { return Object.keys(this.s.P); } get playing() { return this.ids.filter(i => this.s.P[i].in); }
  push() { this.send(this.s); }
  get melee() { return this.s.game === 'melee'; }
  rename(id, name) { const p = this.s.P[id]; if (!p || p.name === name) return; p.name = name; this.push(); }
  join(id, name, color) { if (this.s.P[id]) return; const used = this.ids.map(i => this.s.P[i].color); let c = Number.isInteger(color) && !used.includes(color) ? color : 0; while (used.includes(c)) c++; this.s.P[id] = { name, color: c % 8, score: 0, cards: [], alive: false, in: this.s.phase === 'lobby' || this.s.phase === 'hunt', kills: 0, role: this.s.phase === 'hunt' ? 'seek' : null, sk: this.s.phase === 'hunt' ? 1 : 0 }; this.push(); }
  leave(id) { if (!this.s.P[id]) return; delete this.s.P[id]; delete this.s.offers[id]; delete this.s.picks[id]; const s = this.s; if (s.phase !== 'lobby' && s.phase !== 'hunt' && this.playing.length < 2) { this.lobby(); return; } if (s.phase === 'fight') this.check(); this.push(); if (s.phase === 'pick') this.picked(); }
  lobby() { const s = this.s; s.phase = 'lobby'; s.round = 0; s.offers = {}; s.picks = {}; s.won = s.champ = null; for (const i of this.ids) Object.assign(s.P[i], { score: 0, cards: [], alive: false, in: true, kills: 0, role: null, sk: 0 }); this.push(); }
  hunt() { const s = this.s, k = sides(s); if (s.game !== 'hunt' || !k.ok) return false; s.phase = 'hunt'; s.round++; s.t = 0; s.seed = Math.floor(this.rand() * 1e9); this.ids.map(i => [(s.P[i].sk || 0) + this.rand() * .5, i]).sort((a, b) => a[0] - b[0]).forEach(([, i], n) => { const p = s.P[i], q = n < k.ns; p.role = q ? 'seek' : 'hide'; if (q) p.sk = (p.sk || 0) + 1; p.in = p.alive = true; }); this.push(); return true; }
  start() { const s = this.s; if (s.game === 'hunt') { for (const i of this.ids) Object.assign(s.P[i], { score: 0, sk: 0 }); s.round = 0; return this.hunt(); } if (this.ids.length < 2) return false; for (const i of this.ids) Object.assign(s.P[i], { score: 0, cards: [], in: true, kills: 0 }); s.champ = null; s.round = 0; if (this.melee) this.arms(); else this.round(); return true; }
  arms() { const s = this.s; s.phase = 'pick'; s.t = T.pick; s.won = null; s.offers = {}; s.picks = {}; for (const i of this.playing) s.offers[i] = [...BLADES]; this.push(); } // only blades: everybody takes one before the first round
  round() { const s = this.s; if (this.melee) for (const i of this.ids) if (!bladeOf(s.P[i].cards)) s.P[i].cards.unshift(BLADES[Math.floor(this.rand() * BLADES.length)]); /* somebody who came later */ s.round++; s.phase = 'count'; s.t = T.count; s.seed = Math.floor(this.rand() * 1e9); s.won = null; s.offers = {}; s.picks = {}; for (const i of this.ids) { s.P[i].in = true; s.P[i].alive = true; } this.push(); }
  died(id, by, slow) { if (slow) this.slow = slow; /* seconds more for an ending */ const s = this.s, p = s.P[id]; if (!p || !p.alive || s.phase !== 'fight' && s.phase !== 'over') return; p.alive = false; if (by && by !== id && s.P[by]) s.P[by].kills++; if (s.phase === 'fight') this.check(); this.push(); }
  check() { if (this.playing.filter(i => this.s.P[i].alive).length <= 1 && !this.wait) this.wait = .4; } // a short grace so two people can take each other out
  end() { const s = this.s, left = this.playing.filter(i => s.P[i].alive); s.won = left.length === 1 ? left[0] : null; if (s.won) s.P[s.won].score++; s.phase = 'over'; s.t = T.over + (this.slow || 0); this.slow = 0; if (s.won && s.P[s.won].score >= s.goal) s.champ = s.won; this.push(); }
  offer() { const s = this.s, r = rng(Math.floor(this.rand() * 1e9)); s.phase = 'pick'; s.t = T.pick; s.offers = {}; s.picks = {}; for (const i of this.playing) if (i !== s.won) s.offers[i] = deal(r, s.P[i].cards, 3, this.melee); this.push(); this.picked(); }
  // k: which of the three cards; or the name of a weapon, as somebody's very first card (the admin file offers that)
  pick(id, k) { const s = this.s, o = s.offers[id]; if (s.phase !== 'pick' || !o || s.picks[id] !== undefined) return; const free = !this.melee && armed(k) && !s.P[id].cards.length; if (!free && !(Number.isInteger(k) && k >= 0 && k < o.length)) return; s.picks[id] = k; s.P[id].cards.push(free ? k : o[k]); this.push(); this.picked(); }
  picked() { const s = this.s; if (Object.keys(s.offers).every(i => s.picks[i] !== undefined)) s.t = Math.min(s.t, 1.7); }
  tick(dt) {
    const s = this.s; if (s.phase === 'lobby' || s.phase === 'end' || s.phase === 'hunt') return; s.t -= dt; if (this.wait > 0 && s.phase === 'fight') { this.wait -= dt; if (this.wait <= 0) { this.wait = 0; this.end(); } return; }
    if (s.t > 0) return; if (s.phase === 'count') { s.phase = 'fight'; s.t = 0; this.wait = 0; this.push(); this.check(); } else if (s.phase === 'over') { if (s.champ) { s.phase = 'end'; this.push(); } else this.offer(); } else if (s.phase === 'pick') { const all = Object.keys(s.offers).filter(i => s.picks[i] === undefined); if (all.length) { for (const i of all) { s.picks[i] = Math.floor(this.rand() * s.offers[i].length); s.P[i].cards.push(s.offers[i][s.picks[i]]); } s.t = 1.7; this.push(); } else this.round(); }
  }
}
// Everyone spreads out around the arena, as far from each other as the head count allows
export function spawnOf(s, id, n = SPAWNS) { const L = Object.keys(s.P).filter(i => s.P[i].in).sort(), k = L.indexOf(id); return (s.seed + Math.floor(k * n / Math.max(L.length, 1))) % n; }
// Nothing from the network is trusted to have the right shape
export function clean(s) {
  if (!s || typeof s !== 'object' || !['lobby', 'hunt', 'count', 'fight', 'over', 'pick', 'end'].includes(s.phase)) return null; const num = (x, d = 0) => Number.isFinite(x) ? x : d, id = x => typeof x === 'string' && /^[a-z0-9]{4,16}$/.test(x) ? x : null, P = {}, offers = {}, picks = {};
  for (const [k, p] of Object.entries(s.P || {}).slice(0, 8)) if (id(k) && p) P[k] = { name: cleanName(p.name), color: Math.abs(num(p.color) | 0) % 8, score: num(p.score) | 0, cards: (Array.isArray(p.cards) ? p.cards : []).filter(c => BY[c]).slice(0, 60), alive: !!p.alive, in: !!p.in, kills: num(p.kills) | 0, role: p.role === 'seek' || p.role === 'hide' ? p.role : null, sk: num(p.sk) | 0 };
  for (const [k, o] of Object.entries(s.offers || {})) if (P[k] && Array.isArray(o) && (o.length === 3 || o.length === BLADES.length) && o.every(c => Object.hasOwn(BY, c))) offers[k] = o; for (const [k, v] of Object.entries(s.picks || {})) if (offers[k] && (Number.isInteger(v) && v >= 0 && v < offers[k].length || armed(v))) picks[k] = v;
  return { phase: s.phase, round: num(s.round) | 0, goal: Math.min(Math.max(num(s.goal, 5) | 0, 1), 15), map: ROOMS.includes(s.map) ? s.map : MAPS[0], hmap: Object.hasOwn(HMAPS, s.hmap) ? s.hmap : 'street', game: ['hunt', 'melee'].includes(s.game) ? s.game : 'rounds', ns: Math.min(Math.max(num(s.ns, 1) | 0, 0), 4), hb: Math.min(Math.max(num(s.hb) | 0, 0), 10), sb: Math.min(Math.max(num(s.sb) | 0, 0), 4), seed: num(s.seed) | 0, t: num(s.t), P, offers, picks, won: P[s.won] ? s.won : null, champ: P[s.champ] ? s.champ : null };
}
export const cleanName = n => String(n ?? '').replace(/[^\p{L}\p{N} _.\-!?]/gu, '').trim().slice(0, 14) || 'Player';
