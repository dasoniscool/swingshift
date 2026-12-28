// Which slow ending belongs to which blow of the gravity hammer, and what it falls back on when there is no room for it.
import { planDoom } from './doom.js'; import { planComet } from './comet.js'; import { planJaws } from './jaws.js';
const DOOM = { plan: planDoom, kind: 'doom', g: 13 }, COMET = { plan: planComet, kind: 'comet', g: 17 }, QUAKE = { plan: planJaws, kind: 'quake', g: 18 }, FOR = { press: [DOOM], crunch: [DOOM], meteor: [COMET, DOOM], spike: [QUAKE, DOOM] };
export const hammered = kind => kind in FOR, KILLS = { 12: 'press', 14: 'crunch', 15: 'meteor', 16: 'spike' }, FILMS = [['doom', 10], ['comet', 10], ['quake', 9]], PLAIN = { 13: 12, 17: 15, 18: 16, 20: 22, 21: 19, 25: 23, 28: 26, 29: 3, 31: 30, 34: 33 }; // PLAIN: the same death without its film
export function hamEnd(kind, A, K, size, W) { for (const e of FOR[kind] || []) { const c = e.plan(A, K, size, W); if (c) return { kind: e.kind, g: e.g, c }; } return null; }
