// What a match of Free For All may be like. Every line is a choice in the menu; the first entry with the value of `d` is how the mode is meant to be played.
export const RULE = {
  kills: { g: 'The match', name: 'Kills to win', d: 0, o: [[0, 'Standard'], [10, '10'], [20, '20'], [30, '30'], [50, '50'], [75, '75'], [100, '100'], [-1, 'No limit']], say: 'Standard is 30 alone, and 25 to 75 for teams, depending on their size' },
  time: { g: 'The match', name: 'Time', d: 10, o: [[3, '3 min'], [5, '5 min'], [10, '10 min'], [15, '15 min'], [20, '20 min'], [0, 'No clock']], say: 'When it runs out, the most kills win' },
  back: { g: 'The match', name: 'Coming back', d: 2, o: [[0, 'At once'], [2, '2 s'], [5, '5 s'], [8, '8 s']], say: 'How long you wait after going down' },
  cam: { g: 'The match', name: 'Replays', d: 1, o: [[1, 'On'], [0, 'Off']], say: 'See how you were taken down' },
  radar: { g: 'Radar', name: 'Enemies on the map', d: 'shots', o: [['off', 'Never'], ['shots', 'When they shoot'], ['pulse', 'Constant radar'], ['live', 'Always']], say: 'Constant radar is a Flare Scan that never ends, for everybody. Always shows every step' },
  hud: { g: 'Radar', name: 'Screen', d: 'full', o: [['full', 'Everything'], ['bare', 'Bare']], say: 'Bare takes away the map, the crosshair and the rounds' },
  health: { g: 'Soldiers', name: 'Health', d: 100, o: [[30, '30'], [70, '70'], [100, '100'], [150, '150'], [200, '200'], [300, '300']], say: 'With 30 nearly every hit counts' },
  mend: { g: 'Soldiers', name: 'Healing', d: 5, o: [[2, 'Fast'], [5, 'Standard'], [9, 'Slow'], [0, 'None']], say: 'How soon it comes back after the last hit' },
  speed: { g: 'Soldiers', name: 'Speed', d: 1, o: [[.85, '85%'], [1, '100%'], [1.15, '115%'], [1.3, '130%']], say: 'For everybody' },
  grav: { g: 'Soldiers', name: 'Gravity', d: 1, o: [[1, 'Standard'], [.6, 'Light'], [.35, 'Moon']], say: 'Less of it means higher jumps' },
  guns: { g: 'Weapons', name: 'Guns', d: 'own', o: [['own', 'Loadouts'], ['random', 'Lottery'], ['snipe', 'Snipers'], ['pistol', 'Pistols'], ['rocket', 'Rockets'], ['blade', 'Blades']], say: 'Lottery deals new guns every time you come back' },
  heads: { g: 'Weapons', name: 'Headshots only', d: 0, o: [[0, 'Off'], [1, 'On']], say: 'Nothing else does any harm' },
  recoil: { g: 'Weapons', name: 'Recoil', d: 1, o: [[0, 'None'], [.5, 'Half'], [1, 'Standard'], [1.6, 'Strong']], say: 'How hard the guns climb' },
  ammo: { g: 'Weapons', name: 'Magazines', d: 0, o: [[0, 'Standard'], [1, 'Bottomless']], say: 'Bottomless never needs a reload' },
  frags: { g: 'Weapons', name: 'Grenades', d: 'on', o: [['off', 'None'], ['on', 'Standard'], ['many', 'Endless']], say: 'What hangs on your belt' },
  streaks: { g: 'Weapons', name: 'Streaks', d: 'on', o: [['off', 'Off'], ['on', 'Standard'], ['half', 'Half price']], say: 'Flare Scan, Watchpost and the others' },
};
export const DEALT = Object.fromEntries(Object.entries(RULE).map(([k, r]) => [k, r.d]));
export const SETS = [
  ['Standard', {}, 'The way it is meant'], ['Hardcore', { health: 30, mend: 0, radar: 'off', hud: 'bare', streaks: 'on' }, 'One or two hits, no map'], ['Constant radar', { radar: 'pulse' }, 'Nobody can hide'], ['Sharpshooters', { guns: 'snipe', radar: 'pulse', frags: 'off' }, 'Snipers and nothing else'],
  ['Gun lottery', { guns: 'random', streaks: 'off' }, 'New guns every life'], ['Rocket party', { guns: 'rocket', health: 150, back: 0, grav: .6, ammo: 1 }, 'Launchers, light feet'], ['Blades out', { guns: 'blade', speed: 1.15, frags: 'off', streaks: 'off', radar: 'pulse' }, 'Close by only'], ['Clean head', { heads: 1, streaks: 'off', frags: 'off' }, 'Headshots only'],
];
// only what the menu knows, whatever was stored
export function rules(r) { const s = { ...DEALT }; for (const k in RULE) if (r && RULE[k].o.some(([v]) => v === r[k])) s[k] = r[k]; return s; }
export const changed = r => Object.keys(RULE).filter(k => rules(r)[k] !== RULE[k].d);
export const word = (k, v) => RULE[k].o.find(o => o[0] === v)?.[1] ?? '';
const pick = L => L[Math.random() * L.length | 0];
// the guns the rules hand out instead of the loadout
export function dealt(R, kit, any) {
  const bare = { mainParts: [], sideParts: [], mainCamo: kit.mainCamo, sideCamo: kit.sideCamo }; if (R.guns === 'random') return { ...any(), streaks: kit.streaks }; if (R.guns === 'snipe') return { ...kit, ...bare, main: ['skarn', 'cairn'].includes(kit.main) ? kit.main : pick(['skarn', 'cairn']), side: ['skarn', 'cairn'].includes(kit.main) ? kit.side : pick(['moth', 'anvil']) };
  if (R.guns === 'pistol') { const L = ['moth', 'trill', 'hornet', 'magpie', 'anvil', 'judge'], a = L.includes(kit.side) ? kit.side : pick(L); return { ...kit, ...bare, main: a, mainParts: L.includes(kit.side) ? kit.sideParts : [], mainCamo: kit.sideCamo, side: pick(L.filter(x => x !== a)) }; }
  if (R.guns === 'rocket') return { ...kit, ...bare, main: 'cinder', side: 'moth', vest: true }; if (R.guns === 'blade') return { ...kit, ...bare, main: kit.hand, side: kit.hand === 'bat' ? 'kunai' : 'bat' }; return kit;
}
