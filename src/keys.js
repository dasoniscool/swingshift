// Every key of the game, and the menu to change them. An action holds up to two keys, mouse buttons or turns of the wheel, all by one name (KeyF, Mouse2, WheelUp).
// main.js never asks for a key, it asks for an action: keys.is('swing', code), keys.held('fwd', down). Two actions may share a key when they are never in use at the same time (guns, melee, prop hunt).
import { nameOf } from './builds.js';
const G = ['gun'], M = ['melee'], H = ['hunt'], GM = ['gun', 'melee'], GMH = ['gun', 'melee', 'hunt'], ALL = ['gun', 'melee', 'hunt', 'ffa'], F = ['ffa'];
export const ACTS = [
  ['Moving', [['fwd', 'Forward', ALL, 'KeyW', 'ArrowUp'], ['back', 'Back', ALL, 'KeyS', 'ArrowDown'], ['left', 'Left', ALL, 'KeyA', 'ArrowLeft'], ['right', 'Right', ALL, 'KeyD', 'ArrowRight'], ['jump', 'Jump', ALL, 'Space'], ['slide', 'Slide', GM, 'ShiftLeft', 'KeyC']]],
  ['Fighting', [['fire', 'Shoot, grapple, swing', ALL, 'Mouse0'], ['alt', 'Aim. Melee: second attack', ALL, 'Mouse2'], ['swing', 'Punch, swing the blade', GMH, 'KeyF'], ['use', 'Power cards, reel in, doors', ALL, 'KeyE'], ['hook', 'Melee: grapple, blade in hand', M, 'KeyG'], ['reload', 'Reload', ['gun', 'ffa'], 'KeyR'], ['s1', 'Slot 1: grapple', GM, 'Digit1'], ['s2', 'Slot 2: weapon', GM, 'Digit2'], ['s3', 'Slot 3: portal gun', G, 'Digit3'], ['s4', 'Slot 4', G, 'Digit4'], ['s5', 'Slot 5', G, 'Digit5'], ['next', 'Next slot', GM, 'WheelDown'], ['prev', 'Previous slot', GM, 'WheelUp']]],
  ['Looking', [['view', 'First or third person', GM, 'KeyN'], ['side', 'Other shoulder', GM, 'KeyZ'], ['inspect', 'Inspect your weapon', G, 'KeyI'], ['path', 'Path of swerving bullets', G, 'KeyG'], ['board', "Everybody's powers", GMH, 'Tab']]],
  ['Alone', [['check', 'Back to checkpoint', GM, 'KeyQ'], ['again', 'Restart level', GM, 'KeyT'], ['dummy', 'Place a dummy', GM, 'KeyB'], ['nodummy', 'Remove a dummy', GM, 'KeyM']]],
  ['Prop hunt', [['sprint', 'Sprint', H, 'ShiftLeft', 'ShiftRight'], ['whistle', 'Whistle', H, 'KeyQ'], ['decoy', 'Leave a decoy', H, 'KeyC'], ['turn', 'Rotate', H, 'KeyR']]],
  ['Free For All', [['run', 'Sprint', F, 'ShiftLeft'], ['duck', 'Crouch (hold). While sprinting: power slide', F, 'ControlLeft', 'KeyC'], ['prone', 'Lie down, get up', F, 'KeyZ'], ['g1', 'Main gun', F, 'Digit1'], ['g2', 'Second gun', F, 'Digit2'], ['gswap', 'Swap guns', F, 'KeyQ', 'WheelDown'], ['g3', 'Bat or kunai in hand', F, 'KeyX'], ['knife', 'Quick stab', F, 'KeyV', 'KeyF'], ['frag', 'Grenade (hold to cook it)', F, 'KeyG'], ['look', 'Look at your gun', F, 'KeyI'], ['st1', 'First streak', F, 'Digit3'], ['st2', 'Second streak', F, 'Digit4'], ['st3', 'Third streak', F, 'Digit5'], ['fboard', 'Score board', F, 'Tab']]]
];
const LIST = ACTS.flatMap(([, L]) => L), BY = Object.fromEntries(LIST.map(a => [a[0], a])), INF = ['inf', 'Infinity', GM, 'KeyV'];
const NEVER = { Escape: 'IS FOR THE MENU', ControlLeft: 'CLOSES THE TAB TOGETHER WITH W', ControlRight: 'CLOSES THE TAB TOGETHER WITH W', MetaLeft: 'BELONGS TO WINDOWS', MetaRight: 'BELONGS TO WINDOWS', F5: 'RELOADS THE PAGE', F11: 'IS FOR FULL SCREEN', F12: 'BELONGS TO THE BROWSER' }, MUST = new Set(['fwd', 'back', 'left', 'right', 'jump', 'fire']);
export const TINY = c => ({ Mouse0: 'LMB', Mouse1: 'MMB', Mouse2: 'RMB', Mouse3: 'M4', Mouse4: 'M5', WheelDown: '↓', WheelUp: '↑', ShiftLeft: 'Shift', ArrowUp: '↑', ArrowDown: '↓', ArrowLeft: '←', ArrowRight: '→', '': '–' })[c || ''] || nameOf(c);
const long = c => ({ ArrowUp: 'Up', ArrowDown: 'Down', ArrowLeft: 'Left', ArrowRight: 'Right' })[c] || nameOf(c), meet = (a, b) => a.some(x => b.includes(x));
export class Keys {
  constructor(store, admin, changed) { this.store = store; this.changed = changed; this.by = { ...BY, ...(admin && { inf: INF }) }; this.list = admin ? [...LIST, INF] : LIST; this.groups = admin ? ACTS.map(([n, L]) => [n, n === 'Alone' ? [...L, INF] : L]) : ACTS; this.load(store.get('keys', null)); }
  // what was saved, piece by piece: nonsense and doubles fall back to nothing, an action that is new since then gets its own key if that is still free
  load(saved) { const s = saved && typeof saved === 'object' ? saved : {}, k = this.k = {}; for (const [a, , , ...d] of this.list) k[a] = ['', '']; const put = (a, i, c) => { if (typeof c === 'string' && c && !this.never(a, c) && !this.owner(c, a) && !k[a].includes(c)) k[a][i] = c; }; for (const [a] of this.list) if (Array.isArray(s[a])) [0, 1].forEach(i => put(a, i, s[a][i])); for (const [a, , , ...d] of this.list) if (!Array.isArray(s[a])) d.forEach((c, i) => put(a, i, c)); }
  owner(c, a) { const at = this.by[a][2]; return this.list.find(([b, , w]) => b !== a && meet(w, at) && this.k[b].includes(c))?.[0]; }
  is(a, c) { return !!c && this.k[a]?.includes(c); }
  held(a, down) { const k = this.k[a]; return !!k && (k[0] !== '' && down.has(k[0]) || k[1] !== '' && down.has(k[1])); }
  uses(c) { return this.list.some(([a]) => this.k[a].includes(c)); }
  // the action a key stands for right now. ctx: 'gun', 'melee', 'hunt' or 'ffa'
  of(c, ctx) { return this.list.find(([a, , w]) => w.includes(ctx) && this.k[a].includes(c))?.[0]; }
  main(a) { const k = this.k[a]; return k ? k[0] || k[1] : ''; }
  name(a) { return this.main(a) ? long(this.main(a)) : 'no key'; } tiny(a) { return TINY(this.main(a)); } both(a) { return this.k[a].filter(Boolean).map(long).join(' or ') || 'no key'; }
  // returns what lost the key, null when nothing did, false when it cannot be used
  // Ctrl is only safe where the game fills the screen and holds on to the keyboard: Free For All
  never(a, c) { return NEVER[c] && !(/^Control/.test(c) && this.by[a][2].every(x => x === 'ffa')); }
  bind(a, i, c) { if (this.never(a, c)) return false; const lost = []; for (const [b, n, w] of this.list) if (b === a || meet(w, this.by[a][2])) for (const j of [0, 1]) if (this.k[b][j] === c && !(b === a && j === i)) { this.k[b][j] = ''; if (b !== a) lost.push(n); } this.k[a][i] = c; this.save(); return lost.length ? lost.join(' and ') : null; }
  clear(a, i) { this.k[a][i] = ''; this.save(); }
  reset() { this.load(null); this.store.set('keys', null); this.changed?.(); }
  save() { this.store.set('keys', this.k); this.changed?.(); }
  // ── the menu
  panel(show, toast, back) {
    this.off?.(); const A = this.ask, on = {}, cell = (a, i) => { const id = a + '_' + i, asks = A && A[0] === a && A[1] === i, c = this.k[a][i]; on['k_' + id] = () => { this.ask = [a, i]; this.note = ''; this.panel(show, toast, back); }; return `<button data-a="k_${id}" class="${asks ? 'ask' : c ? '' : 'none'}${MUST.has(a) && !this.main(a) ? ' bad' : ''}">${asks ? 'Press a key' : c ? long(c) : MUST.has(a) && !this.main(a) && !i ? 'Not set' : '–'}</button>`; };
    const top = document.querySelector('.panel')?.querySelector('.km')?.scrollTop || 0;
    show(`<h2>Keys</h2><p>Click one, then press a key, a mouse button or turn the wheel. Esc cancels, Delete leaves it empty.</p><div class="km">${this.groups.map(([n, L]) => `<h3>${n}</h3><div>${L.map(([a, t]) => `<label><span>${t}</span>${cell(a, 0)}${cell(a, 1)}</label>`).join('')}</div>`).join('')}</div><p class="note">${this.note || ''}</p><div class="row"><button data-a="def">Default keys</button><button data-a="back">Done</button></div>`, 'slim', { ...on, def: () => { this.ask = null; this.note = 'All keys are back to how they were at first.'; this.reset(); this.panel(show, toast, back); }, back: () => { this.ask = null; this.note = ''; this.off?.(); back(); } });
    const el = document.querySelector('.panel .km'); if (el) el.scrollTop = top; if (A) this.listen(c => { this.ask = null; if (c === 'Escape') return this.panel(show, toast, back); if (c === 'Delete') { this.clear(...A); this.note = ''; return this.panel(show, toast, back); } const r = this.bind(A[0], A[1], c); if (r === false) toast(long(c).toUpperCase() + ' ' + NEVER[c], 1800); this.note = r ? `${long(c)} was “${r}” before. That has lost it.` : ''; this.panel(show, toast, back); });
  }
  listen(got) { const eat = (e, c) => { e.preventDefault(); e.stopImmediatePropagation(); this.off(); got(c); }, on = () => document.querySelector('.panel .km') || (this.off(), this.ask = null, false), L = { keydown: e => on() && eat(e, e.code), mousedown: e => on() && (e.button || e.target?.classList?.contains('ask') ? eat(e, 'Mouse' + e.button) : eat(e, 'Escape')), wheel: e => on() && Math.abs(e.deltaY) > 3 && eat(e, e.deltaY > 0 ? 'WheelDown' : 'WheelUp') }; for (const n in L) addEventListener(n, L[n], { capture: true, passive: false }); this.off = () => { for (const n in L) removeEventListener(n, L[n], { capture: true }); this.off = null; }; }
}
