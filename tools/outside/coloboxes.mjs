// The Colosseum's boxes, fires and anchors for the Blender script: node tools/outside/coloboxes.mjs
import { makers } from '../../src/levels.js'; import { writeFileSync } from 'fs'; const L = makers.colosseum();
writeFileSync(new URL('./colosseum_boxes.json', import.meta.url), JSON.stringify({ boxes: L.boxes.map(b => ({ p: b.pos, s: b.size, r: b.rot || [0, 0, 0], clip: !!b.clip })), fires: L.colo.fires, anchors: L.anchors, spikes: L.colo.spikes.map(s => s.p), axes: L.colo.axes.map(a => a.p), pads: L.pads.map(p => p.pos), seats: L.colo.seats.length }));
console.log('boxes', L.boxes.length, 'seats', L.colo.seats.length);
