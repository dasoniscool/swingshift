# SWINGSHIFT
**Play in the browser: https://dasoniscool.github.io/swingshift/** (computer with mouse and keyboard, Chrome or Edge)

Every push to `main` rebuilds that page (.github/workflows/play.yml). From a copy of the code: `npm install`, `node tools/build.mjs`, then open `dist/Swingshift.html` (everything is inside that one file). Friends in one room need the same version.

- `npm run build` bakes changed lightmaps and rebuilds both files: `dist/Swingshift.html` for everyone and `dist/Swingshift-ADMIN.html`, the same game with the sword. Anyone who gets the admin file has the sword. `npm run models` rebuilds the Blender models (tools/models/*.py).
- `npm test` runs all offline tests at once. `npm run test:online` drives real headless Chrome windows over the internet: joining, relay, lag, and a whole two-player match (`node tools/duo.mjs <folder>` also saves screenshots; `DIST=1` tests the built file).
- Dev copy: any static server in this folder (preview config "swingshift", port 3800). `?mute` silences it, `?dev` adds `__shot`, `__strip`, `__bodies`, `__gate`, `__reload` and `__tour` (src/shots.js).
- Movement: top of `src/player.js`. Levels and the arena: `src/levels.js`. Pistol, AK, launcher logic and bullets: `src/gun.js`. How a rocket and its blast look: `src/rockets.js`. Weapon poses: `src/viewmodel.js`. Portals: `src/portals.js` (rules), `src/portalview.js` (picture).

## Multiplayer
- `src/cards.js` power cards: one line each, everything is computed from the list a player owns. Its cartoon is in `src/carddemo.js`.
- `src/cards2.js` the second hundred cards. A card with `arm` (`gun`, `ak`, `rpg`, `plasma`, `rail`, `snipe`) is only offered while you hold that weapon and sleeps without it; taking a weapon card gives up the old weapon for good. What they do: `src/powers.js` (when something happens, who it hits, the E key, status effects). What they look like: `src/spellbook.js` (one entry per effect), drawn by `src/spells.js` (lightning, domes, floor rings, beams, icons, small models). Cartoons: `src/carddemo2.js`.
- Checks for them: `node tools/powertest.mjs <folder>` sets off all hundred in the sandbox and measures each, `powerduo.mjs` between two players, `spellperf.mjs` looks for stutter, `spelllook.mjs <folder>` takes pictures.
- `src/match.js` round rules (host runs them). `src/online.js` packets, bodies, damage, effects. `src/mpui.js` screens. `src/net.js` connections.
- No game server: browsers connect directly (WebRTC). Two free public MQTT brokers only introduce them, encrypted with a key made from the room code. If two guests cannot reach each other, the host passes their packets on.
- The shooter decides hits, the victim keeps their own health, the host keeps the score. That is fast but trusts friends: it does not stop cheaters.
- When the packet format changes, bump the number in `ROOT` in net.js so old and new versions cannot meet.
- Hotbar slot 4 is the sword, only in the admin build.
- Hotbar slot 5 is Boogie Woogie, only in the admin build (`src/boogie.js`, hands in `viewmodel.js`): clap to trade places with whoever you look at; clap at one and flick to another and those two trade. Its sound is a local file in `admin/`, which is not in git. Tests: `boogietest`, `boogieduo`.
- Weapon cards are tier 4 and sit at the end of `CARDS`. You hold one at a time and it replaces the pistol in slot 2 (`gun.kind`: gun, ak, rpg). A new one needs a model, a pose in viewmodel.js and avatar.js, an entry in `arms` (main.js), a model name in lab.js and a cartoon.
- Plasma cannon: the orb, blast and scorch are in `src/plasma.js` (`PLASMA` blast size, `FUSE` range, `NEAR` how close it must pass someone to go off), the gun in your hands and its reload in `src/vmplasma.js`, the near-player trigger is `nearby` in powers.js. Tests: `node tools/plasmaduo.mjs`, looks: `node tools/pllook.mjs <folder>`.
- Railgun: beam, charge glow and wall impact in `src/rail.js`, the gun in your hands and its reload in `src/vmrail.js`, the disintegration in `src/ash.js`. The slug is an ordinary bullet that finishes its flight in one frame, so every bullet card works on it. Charge/fire logic is in `gun.js` (`kind === 'rail'`). One shot takes at most 85% of someone's full health (`capped` in online.js). Tests: `node tools/railtest.mjs`, `node tools/railduo.mjs`, looks: `node tools/rglook.mjs <folder>`.
- Sniper rifle: the gun in your hands, its bolt and reload in `src/vmsniper.js`, looking through the scope (zoom, drop marks, range, how wild a noscope is) in `src/scope.js`, the shot and the flying case in `main.js` (`snipe`, `brass`). Bullets fall in fixed steps of 3.6 m, so every computer sees the same path (`DROP` in cards.js). Damage 75 body, 120 head. Tests: `node tools/snipertest.mjs [folder]`, `node tools/sniperduo.mjs [folder]`, looks: `node tools/srlook.mjs <folder>`.
- Baseball bat (`bat`, F held and let go): charge, swing, direct hits and the line of cut air in `src/bat.js`, both hands on it in `src/vmbat.js`, the model in `tools/models/bat.py` (after a friend's). It is a weapon card but replaces the punch, not the gun, so it is not in `ARMS`. `node tools/batcheck.mjs` checks reach, damage, messages and picks without a browser; `tools/batfilm.mjs` + `.py` draw the poses in Blender.
- Blood: how it looks (soaked bodies, drops, the sheet of stains) is in `src/blood.js`, where it goes in `src/gore.js` (`land` picks a stain by the angle it hits at, `strand` throws a rope of blood, `slide` lets lumps creep down walls). In a match (`gore.keep`) bodies, lumps and stains stay until the next match or map: 14 bodies, 5200 stains, the oldest go first; settled bodies are merged (`freeze`) to stay cheap.
- The play link is `dist/web/` (`tools/web.mjs`): a small page plus separate files, 2.8 MB before the menu instead of 21. Models are squeezed, maps come when first opened (or quietly while someone is in the menu), and a dropped download carries on where it stopped (`src/grab.js`). Test on fake bad wifi: `node tools/webtest.mjs [folder]`.
- Healing and the closing ring: `ZONE`, `CALM`, `canHeal` and `heal` in online.js. Healing needs 2 seconds without damage or standing still, and never works outside the ring.
- Rockets: `rocketBlast` in online.js. One shot never takes more than 85% of someone's full health, whatever cards are stacked.
- Pictures for checking weapons: `node tools/aklook.mjs <folder>`, `node tools/rllook.mjs <folder>` (first person) and `node tools/armlook.mjs <folder> rpg` (world, other players, pick screen). `node tools/homing.mjs` measures how much Heat Seekers helps.

## Prop Hunt
Main menu > Prop Hunt for solo rounds against computer players, or pick Game: Prop Hunt in a multiplayer lobby. One minute to hide, five to seek, one bullet a second. Three maps: Town, Garden (both life size) and Kitchen (giant). Every hider whistles by themselves every 30 seconds.
- `src/prophunt.js` rules, camera, HUD; `src/huntnet.js` online part; `src/huntbots.js` + `src/nav.js` computer players; `src/kitchen.js` drawing and prop layout.
- The kitchen and its 111 props are made by `tools/kitchen/*.py` (headless Blender). Props: `buildprops.py`, `bakeprops.py`. Room: `rebake.sh <temp folder>`. Results land in `public/kitchen`.
- Town and Garden: `src/outside.js` draws them and decides which props stand where (`RULES`). They are built by `tools/outside/street.py` and `garden.py` on top of `world.py`; `sh tools/outside/map.sh street|garden <temp folder>` rebuilds one, light included (about 90 s). Their 106 props: `oprops.py` and `props.sh`. A new map needs an entry in `HUNTS` (main.js), `HMAPS` (match.js), `MAPS` (prophunt.js) and a menu picture `public/outside/map-<id>.webp`.
- Pictures and frame cost: `node tools/outlook.mjs street|garden <folder>`, `node tools/outperf.mjs street garden kitchen`. `hunttest - 7 street` and `huntsim 1 garden` take a map name.
- Checks: `node tools/hunttest.mjs`, `huntsim.mjs` (whole rounds, bots only), `huntduo.mjs` (three online players), `huntperf.mjs`, `huntlook.mjs <folder> a|b` (pictures).

## Power TV (sandbox)
- `src/lab.js`: the giant screen, its buttons and the targets that shoot back. It borrows the effect code from `src/online.js`, so a new card in `src/cards.js` shows up and works here by itself (three pages: classic, new, weapon; the layout numbers are at the top).
- `node tools/labtest.mjs` shoots every card on and off and checks what each one does. `node tools/perf.mjs` prints the cost of a frame (`GAME_ROOT=<folder>` measures another copy).

## Size, gore, sword, cinematic
- `src/size.js`: how much bigger than 1.8 m everyone is. Portals (`HW`, `HH` in portals.js) should grow with it. Then run `npm test`: the bot shows whether every level can still be finished.
- `src/gore.js` bodies that come apart, blood and marks. Joints have limits and muscles that let go (`limits`, `hang`), bodies can be shot apart while they lie there (`graze`, `sever`), plasma leaves a skeleton (`strip`). `src/guts.js` is intestines, sinews and the blood on your screen; the insides are modelled in `tools/models/guts.py`. Look at deaths frame by frame with `tools/gorelook.mjs`, test with `gutstest`. `src/carve.js` cuts a body along any drawn line. `src/sword.js` draws the line and sends it. `src/cine.js` is the cinematic mode (switch in the options).
- `src/dummies.js`: test range dummies, including the Slasher (`form`: arc, zigzag, wave, loop).
- Tests: `goretest`, `swordtest`, `cinetest`, `rangetest` offline; `punchduo`, `swordduo`, `mapduo` online.
