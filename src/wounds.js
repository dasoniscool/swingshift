// Wounds that stay on a body: where a bullet or a blade went in, the paint is chipped down to steel, the armour is torn open, and there is flesh behind it that bleeds.
// Every body has a row in one small picture; every part of it has room for three wounds. The skin (robot.js, blood.js) reads them from there, so a wounded body costs no more to draw than a whole one.
import * as T from 'three';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), v1 = V(), v2 = V(), v3 = V(), v4 = V(), e1 = V(), e2 = V(), m1 = new T.Matrix4(), cl = T.MathUtils.clamp, rnd = (a = 1) => (Math.random() * 2 - 1) * a;
export const SLOTS = 3, IDS = { DChest: 1, DPelvis: 2, DHead: 3, UL: 4, UR: 5, FL: 6, FR: 7, TL: 8, TR: 9, SL: 10, SR: 11 }, WIDE = 16 * SLOTS * 2, ROWS = 40;
const NAMES = { DChest: 1, DPelvis: 2, DHead: 3, DHeadB: 3, DUarm: 4, DFarm: 6, DFarmB: 6, DThigh: 8, DShin: 10, DShinB: 10 }; export const idOf = (name, R) => { const n = NAMES[name] || 0; return n > 3 && R ? n + 1 : n; };
const data = new Float32Array(WIDE * ROWS * 4), free = Array.from({ length: ROWS - 1 }, (_, i) => ROWS - 1 - i), tex = new T.DataTexture(data, WIDE, ROWS, T.RGBAFormat, T.FloatType); tex.needsUpdate = true; // row 0: nobody is hurt
export const clockW = { value: 0 }, picture = { value: tex };
export const NOISE = `
#ifndef BNOISE
#define BNOISE
float bh(vec3 p){ p=fract(p*.3183099+vec3(.1,.17,.13)); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); } float bn(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(bh(i),bh(i+vec3(1,0,0)),f.x),mix(bh(i+vec3(0,1,0)),bh(i+vec3(1,1,0)),f.x),f.y),mix(mix(bh(i+vec3(0,0,1)),bh(i+vec3(1,0,1)),f.x),mix(bh(i+vec3(0,1,1)),bh(i+vec3(1,1,1)),f.x),f.y),f.z); }
#endif`;
// A: where (in the space of the part) and how big, B: for a cut half its length as an arrow, and when it was made
const EACH = f => [0, 1, 2].map(f).join(''), VARY = EACH(i => `flat varying vec4 wA${i},wB${i};`) + ' varying vec3 vWp,vWv;';
export const PARS_V = `${VARY}
#ifdef OWN_WOUNDS
uniform vec4 uW[${SLOTS * 2}];
#else
uniform highp sampler2D uWt; uniform float uRow;
#endif`;
export const MAIN_V = `{ vWp=position; mat4 wm=modelMatrix; float row=0.;
#ifdef USE_INSTANCING
wm=wm*instanceMatrix;
#endif
vWv=transpose(mat3(wm))*(cameraPosition-(wm*vec4(position,1.)).xyz);
#ifdef OWN_WOUNDS
${EACH(i => `wA${i}=uW[${i * 2}]; wB${i}=uW[${i * 2 + 1}];`)}
#else
row=uRow;
#ifdef USE_INSTANCING_COLOR
row=floor(instanceColor.r/64.);
#endif
${EACH(i => `wA${i}=wB${i}=vec4(0.);`)} if(row>.5&&pid>.5){ int x=int(pid)*${SLOTS * 2}, y=int(row); ${EACH(i => `wA${i}=texelFetch(uWt,ivec2(x+${i * 2},y),0); wB${i}=texelFetch(uWt,ivec2(x+${i * 2 + 1},y),0);`)} }
#endif
}`;
export const PARS_F = `${VARY} uniform float uNow; float wK=0.,wM=0.,wR=.2,wH=0.,wD=0.; ${NOISE}
void wound(vec4 A,vec4 B,inout vec3 col){ if(A.w<=0.) return; float L=length(B.xyz), age=max(uNow-B.w,0.), r=A.w*(.6+.4*min(age*9.,1.)); vec3 D=L>1e-4?B.xyz/L:vec3(0.), e=vWp-A.xyz; float al=dot(e,D); vec3 on=D*clamp(al,-L,L), c=e-on; if(L>0.) r*=1.-.80*smoothstep(.25,1.,abs(al)/L);
  float run=min(age*.06,.07+A.w*3.2), lat=length(c.xz), down=-c.y; if(length(c)>r*3.2+.012&&(down<0.||down>run*1.4+.01||lat>r*1.7+.012)) return;
  vec3 s=vWp+A.w*31.; float n1=bn(s*64.), n2=bn(s*175.), d=length(c)/r, j=d+(n1-.5)*.85+(n2-.5)*.30;
  float cv=bn(vec3(s.x*105.,s.y*7.,s.z*105.)), ln=run*(.20+1.15*bn(vec3(s.x*50.,3.,s.z*50.))), rn=step(0.,down)*smoothstep(.47,.57,cv)*smoothstep(ln+.004,ln-.008,down)*smoothstep(r*1.6+.010,r*1.1+.004,lat);
  float st=max((1.-smoothstep(1.55,1.75,d+(n1-.5)*1.5+(n2-.5)*.6))*min(age*4.,1.),smoothstep(.80,.86,n2+n1*.25-d*.09)*step(d,3.)), b=max(rn,st);
  col=mix(col,mix(vec3(.27,.006,.008),vec3(.085,.002,.003),n2*.5+.3*st),b*.96); wR=mix(wR,.24,b); wK=max(wK,b); wM*=1.-b;
  float me=smoothstep(1.27,1.21,j)*(1.-b*.35); col=mix(col,vec3(.52,.53,.56)*(.35+.75*n2),me); wM=mix(wM,.85,me); wR=mix(wR,.42,me); wK=max(wK,me); wH+=A.w*.09*smoothstep(1.38,1.10,j);
  float h=smoothstep(1.10,1.05,j); if(h<=0.) return; float t=clamp((1.10-j)/1.10,0.,1.); vec3 q=s-normalize(vWv)*r*.85*smoothstep(0.,.5,t); float fb=bn(vec3(q.x*250.,q.y*46.,q.z*250.)), f2=bn(q*120.);
  vec3 fl=mix(vec3(.16,.003,.005),vec3(.74,.030,.026),smoothstep(.15,.85,fb*.75+f2*.35)); fl=mix(fl,vec3(.70,.34,.18),smoothstep(.17,.07,t)*step(.45,f2+.2)*.75); fl*=1.-.70*smoothstep(.40,1.,t);
  if(A.w>.030){ float bo=smoothstep(.10,.45,sin(q.y*118.+A.y*60.+q.x*14.))*smoothstep(.34,.46,t+(f2-.5)*.2); fl=mix(fl,mix(vec3(.82,.66,.45),vec3(.30,.02,.02),smoothstep(.45,.75,f2)),bo); }
  col=mix(col,fl,h); wK=max(wK,h); wM*=1.-h; wR=mix(wR,.36,h); wD=max(wD,h*(.45+.55*smoothstep(0.,.45,t))); wH=mix(wH,-A.w*.75*smoothstep(.0,.65,t)+fb*A.w*.10,h); }`;
export const COLOR_F = `if(wA0.w+wA1.w+wA2.w>0.){ ${EACH(i => `wound(wA${i},wB${i},diffuseColor.rgb);`)} }`;
export const NORMAL_F = `if(wA0.w+wA1.w+wA2.w>0.){ float h=wH*1.45, hx=dFdx(h), hy=dFdy(h); if(wK>0.){ vec3 sx=dFdx(-vViewPosition), sy=dFdy(-vViewPosition), a=cross(sy,normal), b=cross(normal,sx); float dt=dot(sx,a)*faceDirection; normal=normalize(abs(dt)*normal-clamp(sign(dt)*(hx*a+hy*b),-abs(dt)*1.6,abs(dt)*1.6)); } }`;
// ── a body that can be hurt. o: { m: part -> matrix, geo(part): a simple version of it in its own colours, live(), size }
export const bodies = new Set();
const near = (g, p) => { const A = g.attributes.position.array; let b = 1e9, at = 0; for (let i = 0; i < A.length; i += 3) { const x = A[i] - p.x, y = A[i + 1] - p.y, z = A[i + 2] - p.z, d = x * x + y * y + z * z; if (d < b) { b = d; at = i; } } return [Math.sqrt(b), at / 3]; };
export function ray(g, o, d) { // the first triangle on the way, seen from outside
  const A = g.attributes.position.array, I = g.index.array; let best = 1e9, at = -1; for (let i = 0; i < I.length; i += 3) { const a = I[i] * 3, b = I[i + 1] * 3, c = I[i + 2] * 3, ux = A[b] - A[a], uy = A[b + 1] - A[a + 1], uz = A[b + 2] - A[a + 2], wx = A[c] - A[a], wy = A[c + 1] - A[a + 1], wz = A[c + 2] - A[a + 2], px = d.y * wz - d.z * wy, py = d.z * wx - d.x * wz, pz = d.x * wy - d.y * wx, det = ux * px + uy * py + uz * pz; if (det < 1e-10) continue; const tx = o.x - A[a], ty = o.y - A[a + 1], tz = o.z - A[a + 2], u = (tx * px + ty * py + tz * pz) / det; if (u < 0 || u > 1) continue; const qx = ty * uz - tz * uy, qy = tz * ux - tx * uz, qz = tx * uy - ty * ux, v = (d.x * qx + d.y * qy + d.z * qz) / det; if (v < 0 || u + v > 1) continue; const t = (wx * qx + wy * qy + wz * qz) / det; if (t > 0 && t < best) { best = t; at = I[i]; } } return at < 0 ? null : [best, at];
}
export class Hurt {
  constructor(o) { Object.assign(this, o); this.row = 0; this.n = 0; this.last = -9; this.drip = 0; this.fresh = []; bodies.add(this); }
  // one wound. p and way in the space of the part
  put(k, p, r, way) {
    if (!this.row) { if (!free.length) return; this.row = free.pop(); this.onRow?.(this.row); } const at = (this.row * WIDE + IDS[k] * SLOTS * 2) * 4; let s = -1, small = 1e9; for (let i = 0; i < SLOTS; i++) { const o = at + i * 8, w = data[o + 3]; if (w > 0 && !way && !data[o + 4] && !data[o + 5] && !data[o + 6] && Math.hypot(data[o] - p.x, data[o + 1] - p.y, data[o + 2] - p.z) < (w + r) * .75) { s = i; p = v4.set(data[o], data[o + 1], data[o + 2]).lerp(p, r * r / (w * w + r * r)); r = Math.min(Math.hypot(w, r), .075); break; } if (w < small) { small = w; s = i; } } // close to an old one: that one gets bigger
    data.set([p.x, p.y, p.z, r, way?.x || 0, way?.y || 0, way?.z || 0, clockW.value], at + s * 8); this.n++; this.last = clockW.value; tex.needsUpdate = true;
  }
  clear() { this.n = 0; this.fresh.length = 0; if (!this.row) return; data.fill(0, this.row * WIDE * 4, (this.row + 1) * WIDE * 4); tex.needsUpdate = true; free.push(this.row); this.row = 0; this.onRow?.(0); }
  // whoever is healthy again closes up
  mend(dt) { if (!this.n || clockW.value - this.last < 2.5) return; let left = false; const a = this.row * WIDE * 4; for (let i = a + 3; i < a + WIDE * 4; i += 8) if (data[i] > 0) { data[i] = Math.max(0, data[i] - dt * .022); left ||= data[i] > 0; } tex.needsUpdate = true; if (!left) this.clear(); }
  take() { if (!this.n) return null; const o = {}; for (const k in IDS) { const at = (this.row * WIDE + IDS[k] * SLOTS * 2) * 4; o[k] = data.slice(at, at + SLOTS * 8); } return o; } // for the body that is left behind
  dispose() { this.clear(); bodies.delete(this); }
  // a shot or a blow from the outside. Returns where it really went in: { k, p, n, c: colour there }
  strike(p, d, r, way) {
    const S = this.size || 1, D = v3.copy(d); if (D.lengthSq() < 1e-6) D.set(0, 0, -1); D.normalize(); let best = null; const from = V().copy(p).addScaledVector(D, -.62 * S);
    for (const k in IDS) { const m = this.m[k], g = this.geo(k); if (!m || !g) continue; if (!g.boundingSphere) g.computeBoundingSphere(); const s = v1.setFromMatrixScale(m).x; if (s < .01) continue; const c = v2.copy(g.boundingSphere.center).applyMatrix4(m).sub(from), al = c.dot(D); if (c.lengthSq() - al * al > (g.boundingSphere.radius * s) ** 2) continue; m1.copy(m).invert(); const o = e1.copy(from).applyMatrix4(m1).clone(), q = e2.copy(D).transformDirection(m1).clone(), h = ray(g, o, q); if (h && h[0] * s < 1.5 * S && (!best || h[0] * s < best.t)) best = { k, t: h[0] * s, l: o.addScaledVector(q, h[0]), i: h[1], g }; }
    if (!best) for (const k in IDS) { const m = this.m[k], g = this.geo(k); if (!m || !g) continue; const s = v1.setFromMatrixScale(m).x, [L, i] = near(g, e1.copy(p).applyMatrix4(m1.copy(m).invert())); if (L * s < .30 * S && (!best || L * s < best.t)) best = { k, t: L * s, l: V().fromBufferAttribute(g.attributes.position, i), i, g }; } if (!best) return null;
    const m = this.m[best.k], w = V().copy(best.l).applyMatrix4(m), N = V().fromBufferAttribute(best.g.attributes.normal, best.i).transformDirection(m), C = best.g.attributes.color, s = v1.setFromMatrixScale(m).x; this.put(best.k, best.l, r, way && e2.copy(way).transformDirection(m1.copy(m).invert()).multiplyScalar(way.length()));
    if (way || r > .024) for (const k in IDS) { if (k === best.k) continue; const g = this.geo(k), M = this.m[k]; if (!g || !M) continue; const l = e1.copy(w).applyMatrix4(m1.copy(M).invert()).clone(), b = g.boundingSphere || (g.computeBoundingSphere(), g.boundingSphere), R = r + (way ? way.length() * .8 : 0); if (l.distanceTo(b.center) > b.radius + R || near(g, l)[0] > R * .8) continue; this.put(k, l, r, way && e2.copy(way).transformDirection(m1).multiplyScalar(way.length()).clone()); } // it reaches over to the next part
    this.fresh.push({ k: best.k, p: best.l.clone(), t: 0, r }); if (this.fresh.length > 5) this.fresh.shift(); return { k: best.k, p: w, n: N, c: [C.getX(best.i), C.getY(best.i), C.getZ(best.i)], s };
  }
}
// who was that? k: how hard it was, way: along which line a blade went
export function strikeAny(p, d, k, way) {
  let who = null, bd = 1e9; for (const b of bodies) { if (!b.live() || !b.m.DChest) continue; const L = v1.setFromMatrixPosition(b.m.DChest).distanceTo(p); if (L < 1.55 * (b.size || 1) && L < bd) { bd = L; who = b; } } if (!who) return null;
  const r = cl(.0145 + .0125 * k, .012, .055), w = way && V().copy(way).normalize().multiplyScalar(cl(.07 + .06 * k, .08, .19)), h = who.strike(p, d, way ? r * .72 : r, w); if (k >= 2.4 && !way) for (let i = 0; i < 5; i++) who.strike(V().copy(p).add(v4.set(rnd(.30), rnd(.62), rnd(.30))), V().copy(d).normalize().add(v2.set(rnd(.4), rnd(.3), rnd(.4))), .013 + Math.random() * .022); return h && { ...h, who };
}
