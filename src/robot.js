// What the robot is made of beyond its twelve big parts: its skin (steel, rubber, lamps), the screen it has for a face, fingers, ankles, the antenna and the two jets on its back.
import * as T from 'three';
import { Targets, rim } from './targets.js'; import { PARS_V, MAIN_V, PARS_F, COLOR_F, NORMAL_F, clockW, picture } from './wounds.js';
const V = (x = 0, y = 0, z = 0) => new T.Vector3(x, y, z), cl = T.MathUtils.clamp, v1 = V(), v2 = V(), v3 = V(), v4 = V(), q1 = new T.Quaternion(), e1 = new T.Euler(), m1 = new T.Matrix4(), m2 = new T.Matrix4(), one = V(1, 1, 1);
// ── the skin: every corner knows how rough, how metallic and how shaded it is, and which part of a body it is (attribute pb); colours above 1 are lamps. own: six vec4 with wounds, for a piece of a body that has them to itself
export const skin = (m, own) => {
  const U = m.userData.W = { uNow: clockW, ...(own ? { uW: own } : { uWt: picture, uRow: { value: 0 } }) }; if (own) m.defines = { ...m.defines, OWN_WOUNDS: 1 }; const old = m.onBeforeCompile, key = m.customProgramCacheKey?.bind(m); m.roughness = 1; m.metalness = 1; m.onBeforeCompile = (s, r) => {
    old.call(m, s, r); Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec3 pb; varying vec4 vPb; ' + PARS_V).replace('#include <color_vertex>', '#include <color_vertex>\n#ifdef USE_INSTANCING_COLOR\nvColor.r*=mod(instanceColor.r,64.)/max(instanceColor.r,1e-5);\n#endif').replace('#include <begin_vertex>', '#include <begin_vertex>\nfloat pid=floor(pb.z*.5+.001); vPb=vec4(pb.z>0.?vec3(pb.xy,pb.z-2.*pid):vec3(.42,0.,1.),step(1.02,max(color.r,max(color.g,color.b))));\n' + MAIN_V);
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec4 vPb; ' + PARS_F).replace('#include <roughnessmap_fragment>', COLOR_F + '\n#include <roughnessmap_fragment>\nroughnessFactor=mix(vPb.x,wR,wK);').replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + NORMAL_F).replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\nmetalnessFactor=mix(vPb.y,wM,wK); if(vPb.w>.5&&wK<.5){ totalEmissiveRadiance+=diffuseColor.rgb; diffuseColor.rgb*=.06; }').replace('#include <aomap_fragment>', '#include <aomap_fragment>\n{ float ao=mix(.52,1.,smoothstep(0.,.8,vPb.z))*(1.-.6*wD); reflectedLight.indirectDiffuse*=ao; reflectedLight.indirectSpecular*=ao*ao; reflectedLight.directDiffuse*=mix(.35,1.,ao); reflectedLight.directSpecular*=ao; }');
  }; m.customProgramCacheKey = () => 'skin' + (key ? key() : ''); return m;
};
// ── the face. A: open, wide, slant (+ cross, - worried), curve (+ laughing). B: look right, look up, blink, kind (0 eyes, 1 crosses, 2 hearts, 3 rings)
export const MOODS = { calm: [1, 1, .04, 0], aim: [.50, 1.12, .16, 0], angry: [.74, 1.10, .60, 0], wide: [1.34, .92, 0, 0], happy: [1.05, 1.12, 0, 1], hurt: [.55, 1.05, -.55, 0], worry: [1.05, .95, -.40, 0], sleepy: [.26, 1.12, -.08, 0], smug: [.62, 1.12, .20, .35], cross: [1, 1, 0, 0, 1], love: [1, 1, 0, 0, 2], dizzy: [1, 1, 0, 0, 3] };
const EYE = `
float bx(vec2 p,vec2 b,float r){ vec2 q=abs(p)-b+r; return length(max(q,0.))+min(max(q.x,q.y),0.)-r; }
float heart(vec2 p){ p.y+=.42; p.x=abs(p.x); p*=1.15; if(p.y+p.x>1.) return (length(p-vec2(.25,.75))-.3536)/1.15; vec2 a=p-vec2(0.,1.), b=p-.5*max(p.x+p.y,0.); return sqrt(min(dot(a,a),dot(b,b)))*sign(p.x-p.y)/1.15; }
float eye(vec2 p,float s,vec4 A,vec4 B,float t){ vec2 e=p-vec2(s*1.18+B.x*.42,B.y*.30); e.x*=s;
  if(B.w>2.5){ float r=length(e), a=atan(e.y,e.x); return abs(fract(r*2.1-a/6.283-t*1.4)-.5)*.46-.115+step(.66,r)*2.; }
  if(B.w>1.5) return heart(e*(.92-.10*max(0.,sin(t*7.))));
  if(B.w>.5){ vec2 q=vec2(e.x+e.y,e.x-e.y)*.7071; return min(bx(q,vec2(.62,.13),.06),bx(q,vec2(.13,.62),.06)); }
  float h=.60*A.x*(1.-.94*B.z), w=.50*A.y*(1.+.16*B.z); float d=bx(e,vec2(w,max(h,.05)),min(.20,max(h,.05)));
  d=max(d,(e.y+A.z*e.x*-1.-h*.98+abs(A.z)*.34)*.86); // the brow
  float c=clamp(A.w,0.,1.), arc=abs(length(e+vec2(0.,.34))-.52)-.115; arc=max(arc,-(e.y+.10)); return mix(d,arc,smoothstep(.25,.75,c)); }`;
export function faceMat(col, inst) { // drawn as light on top of the dark glass
  return new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, polygonOffset: true, polygonOffsetFactor: -3, polygonOffsetUnits: -3, defines: inst ? { INST: 1 } : {}, uniforms: { uA: { value: new T.Vector4(1, 1, 0, 0) }, uB: { value: new T.Vector4() }, uC: { value: new T.Color(...col) }, uT: { value: 0 }, uK: { value: 1 } },
    vertexShader: `varying vec2 u; varying vec4 A,B; varying vec3 C;
#ifdef INST
attribute vec4 eA,eB;
#else
uniform vec4 uA,uB;
#endif
uniform vec3 uC; void main(){ u=uv*2.-1.; u.y=-u.y; C=uC; vec4 p=vec4(position,1.);
#ifdef INST
A=eA; B=eB; p=instanceMatrix*p;
#else
A=uA; B=uB;
#endif
gl_Position=projectionMatrix*modelViewMatrix*p; }`, // uv runs down: the exporter turns it over
    fragmentShader: `varying vec2 u; varying vec4 A,B; varying vec3 C; uniform float uT,uK; ${EYE} void main(){ vec2 p=vec2(u.x*3.55,u.y); float d=min(eye(p,-1.,A,B,uT),eye(p,1.,A,B,uT)), px=fwidth(p.y)*1.2+.012; float on=smoothstep(px,-px,d), gl=exp(-max(d,0.)*7.)*.07; float ln=mix(1.,.80+.20*sin(p.y*46.),smoothstep(.12,.03,fwidth(p.y))); vec3 c=C*(on*ln+gl)+vec3(1.)*max(C.r,max(C.g,C.b))*.16*smoothstep(-.02,-.22,d)*ln; float e=smoothstep(1.,.90,max(abs(u.x),abs(u.y))); gl_FragColor=vec4(c*uK*e,1.); }` });
}
// ── fingers. The hand is modelled flat; here it is bent into shapes that can flow into one another
const F = [[[-.0325, .078, -.001], -.115, .058], [[-.0115, .0875, .002], -.035, .071], [[.0108, .0915, .003], .02, .077], [[.0332, .088, .0005], .085, .070]], SP = [.46, .30, .24], K = 1.05, OFF = .010, WRIST = .232;
const inL = (x, y, z) => V(-z * K - OFF, -y * K, -x * K); // the model's hand (fingers +Y, palm -Z, thumb +X) as it hangs on the left arm in the game
const dirL = (x, y, z) => V(-z, -y, -x), CH = F.map(([k, fan, L]) => { let d = V(fan, 1, -.02).normalize(); const p = [V(...k)]; for (const s of SP) { p.push(p.at(-1).clone().addScaledVector(d, L * s)); d = d.clone().add(V(-fan * .25, 0, -.03)).normalize(); } return p; }).concat([[V(.020, .016, -.008), V(.0475, .049, -.013), V(.0655, .0785, -.015), V(.0755, .1055, -.015)]]);
export const SHAPES = { // finger: three joints and sideways
  flat: [[.02, .04, .03, .13], [0, .03, .02, .04], [0, .03, .02, -.04], [.02, .04, .03, -.14], [-.25, -.10, -.05, -.30]],
  rest: [[.42, .62, .42, .03], [.36, .56, .38, .01], [.30, .50, .34, -.01], [.24, .42, .30, -.04], [.10, .25, .25, .10]],
  fist: [[1.36, 1.52, 1.02, .03], [1.40, 1.55, 1.02, .01], [1.42, 1.55, 1.02, -.02], [1.38, 1.52, 1.02, -.05], [.62, .62, .85, .42]],
  grip: [[1.16, 1.18, .80, .03], [1.16, 1.18, .80, .01], [1.14, 1.16, .78, -.02], [.62, .78, .50, -.05], [.42, .50, .55, .25]],
  hold: [[.88, .82, .55, .04], [.86, .80, .52, .01], [.84, .78, .50, -.02], [.80, .74, .48, -.06], [.05, .30, .35, .10]],
  point: [[1.36, 1.52, 1.02, .03], [1.40, 1.55, 1.02, .01], [1.40, 1.55, 1.02, -.02], [.02, .04, .03, -.03], [.62, .62, .85, .42]],
  thumb: [[1.36, 1.52, 1.02, .03], [1.40, 1.55, 1.02, .01], [1.42, 1.55, 1.02, -.02], [1.38, 1.52, 1.02, -.05], [-.30, -.15, -.10, -.75]],
  vee: [[1.36, 1.52, 1.02, .03], [1.38, 1.52, 1.02, .01], [.02, .04, .02, .16], [.02, .04, .02, -.20], [.75, .75, .85, .42]] };
export const SHAPE = Object.keys(SHAPES);
function bones(P) { const out = [m1.clone().identity()]; CH.forEach((p, i) => { const A = new T.Matrix4(); for (let j = 0; j < 3; j++) { const d = (i === 4 && j === 2 ? p[2].clone().sub(p[1]) : p[j + 1].clone().sub(p[j])).normalize(), ax = i < 4 ? V(-1, 0, 0) : d.clone().cross(V(-.8, 0, -.6)).normalize(), up = i < 4 ? V(0, 0, 1) : d.clone().cross(V(0, 0, -1)).normalize(), c = inL(p[j].x, p[j].y, p[j].z), a = dirL(ax.x, ax.y, ax.z), q = new T.Quaternion().setFromAxisAngle(a, P[i][j]); if (!j) { const s = dirL(up.x, up.y, up.z); q.premultiply(new T.Quaternion().setFromAxisAngle(s, P[i][3])); } A.multiply(new T.Matrix4().makeTranslation(c.x, c.y, c.z)).multiply(new T.Matrix4().makeRotationFromQuaternion(q)).multiply(new T.Matrix4().makeTranslation(-c.x, -c.y, -c.z)); out.push(A.clone()); } }); return out; }
function bend(g, P) { const B = bones(P), p = g.attributes.position, n = g.attributes.normal, b = g.attributes._b, a = new Float32Array(p.count * 3), c = new Float32Array(p.count * 3), N = B.map(m => new T.Matrix3().setFromMatrix4(m)); for (let i = 0; i < p.count; i++) { const k = Math.round(b.getX(i)); v1.fromBufferAttribute(p, i).applyMatrix4(B[k]).toArray(a, i * 3); v1.fromBufferAttribute(n, i).applyMatrix3(N[k]).normalize().toArray(c, i * 3); } return [a, c]; }
const hands = new Map();
export function handGeo(obj, right) { const id = obj.uuid + right; if (hands.has(id)) return hands.get(id); const g = Targets.geometry(obj, false).clone(), L = SHAPE.map(k => bend(g, SHAPES[k])); if (right) { for (const [a, c] of L) for (let i = 0; i < a.length; i += 3) { a[i] *= -1; c[i] *= -1; } const I = g.index.array.slice(); for (let i = 0; i < I.length; i += 3) { const t = I[i]; I[i] = I[i + 1]; I[i + 1] = t; } g.setIndex(new T.BufferAttribute(I, 1)); }
  g.setAttribute('position', new T.BufferAttribute(L[0][0], 3)); g.setAttribute('normal', new T.BufferAttribute(L[0][1], 3)); g.morphAttributes.position = L.slice(1).map(x => new T.BufferAttribute(x[0], 3)); g.morphAttributes.normal = L.slice(1).map(x => new T.BufferAttribute(x[1], 3)); g.deleteAttribute('_b'); g.userData = { ...g.userData, keep: true }; hands.set(id, g); return g; }
export function handStill(obj, right, shape) { const id = obj.uuid + right + shape; if (hands.has(id)) return hands.get(id); const h = handGeo(obj, right), i = SHAPE.indexOf(shape), g = h.clone(); if (i) { g.setAttribute('position', h.morphAttributes.position[i - 1].clone()); g.setAttribute('normal', h.morphAttributes.normal[i - 1].clone()); } g.morphAttributes = {}; g.userData = { ...h.userData }; hands.set(id, g); return g; }
// the big hands in one piece: eighteen materials become colours of the corners, so a hand is one thing to draw
const TINT = { tred: [1, .73, 0], tpanel: [1, .73, 0], tdark: [.20, 0, 0], tedge: [1, 0, .34], tdedge: [.22, 0, .10] };
export function onePiece(arm) {
  if (arm.userData.paint) return; const L = []; arm.traverse(o => { if (o.isSkinnedMesh) L.push(o); }); if (!L.length) return; const A = {}, I = [], cls = []; let n = 0; for (const o of L) { const g = o.geometry, N = g.attributes.position.count, m = o.material, ao = g.attributes._ao, k = m.name === 'glow_bot' ? [.42, 1.9, 2.5] : m.color.toArray().map(x => /^tw/.test(m.name) ? x * .52 : x) /* the lamps of the hands' own scene are strong */, put = (id, size, f) => { const a = A[id] ||= { size, v: [] }; for (let i = 0; i < N; i++) f(i, a.v); };
    for (const id of ['position', 'normal', 'skinIndex', 'skinWeight']) { const q = g.attributes[id]; put(id, q.itemSize, (i, v) => { for (let j = 0; j < q.itemSize; j++) v.push(q.getComponent(i, j)); }); } put('color', 3, (i, v) => v.push(...k)); put('pb', 3, (i, v) => v.push(m.roughness, m.metalness, ao ? Math.max(ao.getX(i), .02) : 1)); cls.push([n, N, m.name, k]); for (let i = 0; i < g.index.count; i++) I.push(g.index.getX(i) + n); n += N; }
  const g = new T.BufferGeometry(); for (const id in A) g.setAttribute(id, id === 'skinIndex' ? new T.Uint16BufferAttribute(A[id].v, 4) : new T.Float32BufferAttribute(A[id].v, A[id].size)); g.setIndex(new T.Uint32BufferAttribute(I, 1)); g.userData.keep = true;
  const o = L[0]; o.geometry = g; o.material = skin(new T.MeshStandardMaterial({ vertexColors: true, side: T.DoubleSide })); for (const x of L.slice(1)) x.removeFromParent();
  arm.userData.paint = hex => { const c = new T.Color(hex), q = new T.Color(), a = g.attributes.color; for (const [at, N, name, k] of cls) { const t = TINT[name]; if (!t) continue; if (name === 'tred' || name === 'tpanel') q.copy(c).multiplyScalar(k[0] / t[1]); else q.copy(c).multiplyScalar(t[0]).lerp(new T.Color(1, 1, 1), t[2]); for (let i = 0; i < N; i++) a.setXYZ(at + i, q.r, q.g, q.b); } a.needsUpdate = true; };
}
// ── where the loose pieces go, from the parts that carry them
export const FOOTY = .385, SOLE = .078, EAR = V(-.118, .186, .012);
export const handAt = (out, fore, rx = 0, ry = 0, rz = 0) => out.multiplyMatrices(fore, m1.compose(v1.set(0, -WRIST, 0), q1.setFromEuler(e1.set(rx, ry, rz)), one));
export const footAt = (out, shin, a) => out.multiplyMatrices(shin, m1.compose(v1.set(0, -FOOTY, 0), q1.setFromEuler(e1.set(a, 0, 0)), one));
// the bend of an ankle that keeps the shoe on a floor at height y: flat while the leg is over it, up on the toes when it trails, toes up when it reaches out. slack: how much the floor is ignored
export function ankle(shin, yaw, y, size, slack = 0, toe = null) {
  const e = shin.elements, s = Math.hypot(e[4], e[5], e[6]) || 1, up = v2.set(e[4] / s, e[5] / s, e[6] / s), fw = v3.set(-Math.sin(yaw), 0, -Math.cos(yaw)), tilt = Math.atan2(up.dot(fw), up.y), h = (e[13] - up.y * FOOTY * s - y) / s - SOLE; // tilt > 0: the shin leans forward over the shoe
  if (toe !== null && slack < .3) return cl(tilt - toe, -.95, .70); let a = tilt > 0 ? Math.max(0, Math.asin(cl(h / .16, 0, .92))) * cl(tilt * 3, 0, 1) : 0; const down = cl(h * 6, 0, 1); a = a * (1 - down * .4) - .16 * cl(-tilt * 1.4, 0, 1) * (1 - down); // a: how far the toes point down, in the world
  const flat = tilt - a, hang = -.42 + .30 * cl(-tilt, 0, 1); return cl(T.MathUtils.lerp(flat, hang, Math.max(slack, cl((h - .12) * 5, 0, 1))), -.85, .62);
}
// ── fire from the pack
const FLAME = { v: 'varying vec3 p; varying float f0; void main(){ p=position; vec4 q=modelViewMatrix*vec4(position,1.); vec3 n=normalize(normalMatrix*normal); f0=abs(dot(n,normalize(-q.xyz))); gl_Position=projectionMatrix*q; }', f: 'varying vec3 p; varying float f0; uniform float k,t; uniform vec3 c; float h(float x){ return fract(sin(x*78.2)*437.5); } void main(){ float f=clamp(f0,0.,1.), u=clamp((.118-p.y)/.34,0.,1.); float n=.75+.25*sin(p.y*90.+t*70.)*sin(p.y*37.+t*41.+p.x*200.); float a=pow(f,1.5)*(1.-u)*(1.-u)*n*k; vec3 o=c*a*3.2+vec3(1.)*pow(f,5.)*pow(1.-u,5.)*k*3.; float w=step(.5,fract(u*7.-t*9.))*.0; gl_FragColor=vec4(o+w,1.); }' };
let flameG = null; export function jets(col) { if (!flameG) { const P = [], N = [], I = []; for (const x of [-.060, .060]) for (const [r, L] of [[.021, .30], [.011, .20]]) { const o = P.length / 3, n = 14, m = 8; for (let j = 0; j <= m; j++) { const u = j / m, R = r * (1 + .55 * Math.sin(u * 3.1416) * (1 - u)) * (1 - u ** 2.2) + .0005; for (let i = 0; i < n; i++) { const a = i / n * 6.2832; P.push(x + Math.cos(a) * R, .118 - u * L, .148 + Math.sin(a) * R); N.push(Math.cos(a), 0, Math.sin(a)); } } for (let j = 0; j < m; j++) for (let i = 0; i < n; i++) { const a = o + j * n + i, b = o + j * n + (i + 1) % n; I.push(a, a + n, b, b, a + n, b + n); } } flameG = new T.BufferGeometry(); flameG.setAttribute('position', new T.Float32BufferAttribute(P, 3)); flameG.setAttribute('normal', new T.Float32BufferAttribute(N, 3)); flameG.setIndex(I); flameG.userData.keep = true; }
  const m = new T.Mesh(flameG, new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { k: { value: 0 }, t: { value: 0 }, c: { value: new T.Color(col).lerp(new T.Color(.35, .75, 1), .45) } }, vertexShader: FLAME.v, fragmentShader: FLAME.f })); m.matrixAutoUpdate = false; m.frustumCulled = false; m.visible = false; return m; }
// a weight on a spring: s = [where, how fast]
export const spring = (s, to, k, c, dt) => { const n = Math.max(1, Math.ceil(dt / .012)), h = dt / n; for (let i = 0; i < n; i++) { s[1] += ((to - s[0]) * k - s[1] * c) * h; s[0] += s[1] * h; } return s[0]; };
