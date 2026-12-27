// Things nobody sees cost nothing: a hidden group keeps its own place up to date, but its parts are only worked out again once it is shown.
import * as T from 'three';
const walk = T.Object3D.prototype.updateMatrixWorld;
function lazy(force) {
  if (this.visible) { if (this.dozed) { this.dozed = false; force = true; } walk.call(this, force); return; }
  if (this.matrixAutoUpdate) this.updateMatrix(); if (this.matrixWorldNeedsUpdate || force) { if (this.matrixWorldAutoUpdate) { if (this.parent) this.matrixWorld.multiplyMatrices(this.parent.matrixWorld, this.matrix); else this.matrixWorld.copy(this.matrix); } this.matrixWorldNeedsUpdate = false; }
  this.dozed = true;
}
export const doze = o => { if (o.children.length) o.updateMatrixWorld = lazy; return o; };
// The hands are lit by lamps of their own. A material used there and in the world as well is set up anew for each of them in every frame, so the hands get copies.
const twins = new Map();
export function apart(root) {
  root.traverse(o => { const m = o.material; if (!o.isMesh || Array.isArray(m) || !m.isMeshStandardMaterial || !o.geometry || !m.name || m.userData.coat || m.userData.twin || Object.hasOwn(m, 'onBeforeCompile') || Object.keys(m.userData).length) return; let c = twins.get(m); if (!c) { c = m.clone(); c.userData.twin = true; twins.set(m, c); } o.material = c; });
}
// The same goes for a material on things drawn one by one and on things drawn by the hundred: those get a copy of their own.
const many1 = new WeakMap();
export function many(m) { if (Array.isArray(m)) return m.map(many); let c = many1.get(m); if (!c) { c = m.clone(); for (const k of ['onBeforeCompile', 'customProgramCacheKey']) if (Object.hasOwn(m, k)) c[k] = m[k]; many1.set(m, c); } return c; }
