// Turns a level + its baked lightmap into three.js objects.
import { grab } from './grab.js'; import * as T from 'three';
import { bake, decode, levelHash } from './bake.js'; import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js';

const WARM = new T.Vector3(1, .58, .24); // the colour of gunfire on the walls; a flash can bring its own
const lightFile = async id => { // {hash, any, data}: written by tools/bakeall.mjs
  try { const j = window.__LIGHTS ? window.__LIGHTS[id] : window.__WEB ? JSON.parse(new TextDecoder().decode(await grab(`lights/${id}.json`))) : await (await fetch(`public/lights/${id}.json`)).json(); if (!j) return null; const raw = Uint8Array.from(atob(j.data), c => c.charCodeAt(0)), b = await new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer(); return { hash: j.hash, any: j.any, map: decode(new Uint8Array(b)) }; } catch { return null; }
};

const MAXL = 20;
const worldMat = (map, fog) => new T.ShaderMaterial({
  uniforms: { lm: { value: map }, fogC: { value: new T.Color(fog[0]) }, fogD: { value: fog[1] }, time: { value: 0 }, fl: { value: new T.Vector4() }, flc: { value: WARM.clone() }, nL: { value: 0 }, dim: { value: 1 }, lp: { value: Array.from({ length: MAXL }, () => new T.Vector4()) }, lc: { value: Array.from({ length: MAXL }, () => new T.Vector4()) } },
  vertexShader: `attribute vec2 tl; attribute vec3 col; attribute vec2 kd; varying vec2 vU, vT; varying vec3 vC, vP, vN; varying vec2 vK;
  void main(){ vU=uv; vT=tl; vC=col; vK=kd; vP=position; vN=normal; gl_Position=projectionMatrix*viewMatrix*vec4(position,1.); }`,
  fragmentShader: `uniform sampler2D lm; uniform vec3 fogC,flc; uniform float fogD, time, dim; uniform int nL; uniform vec4 fl, lp[${MAXL}], lc[${MAXL}];
  varying vec2 vU, vT, vK; varying vec3 vC, vP, vN;
  float h21(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
  float grid(vec2 p, float w){ vec2 f=fwidth(p), g=abs(fract(p-.5)-.5); vec2 l=smoothstep(w+f*.8, vec2(w)-f*.2, g)*min(vec2(1.), w*3./max(f,1e-5)+.25); float a=max(l.x,l.y); return a*(1.-smoothstep(.35,1.4,max(f.x,f.y))); }
  float vn(vec2 p){ vec2 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(h21(i),h21(i+vec2(1.,0.)),f.x),mix(h21(i+vec2(0.,1.)),h21(i+1.),f.x),f.y); }
  // every tile is slightly raised with rounded edges, and no two lie perfectly flat
  vec2 relief(vec2 p, float w, float tilt){ vec2 f=fract(p), a=smoothstep(w,0.,f)-smoothstep(1.-w,1.,f), fw=fwidth(p); return a*(1.-smoothstep(.02,.16,max(fw.x,fw.y)))+(vec2(h21(floor(p)+3.),h21(floor(p)+11.))-.5)*tilt; }
  void main(){
    vec3 c=vC; float k=vK.x, gloss=vK.y; vec2 rel=vec2(0.); vec3 light=texture2D(lm,vU).rgb*dim; vec3 em=vec3(0.);
    if(k>4.5&&k<5.5){ em=c*3.2; c=vec3(0.); }
    else if(k<.5){ vec2 id=floor(vT); c*=.95+.09*h21(id); float g=grid(vT,.011); c*=1.-.72*g; float sm=vn(vT*.23)*.6+vn(vT*.71+9.)*.4; gloss*=(1.-g)*(.62+.3*h21(id+7.)+.55*sm); c*=.93+.12*sm; rel=relief(vT,.045,.030); }
    else if(k<1.5){ vec2 id=floor(vT); float ch=mod(id.x+id.y,2.); c*=mix(.16,1.,ch); c*=1.-.6*grid(vT*4.,.022); c*=1.-.6*grid(vT,.008); rel=relief(vT,.035,.020); }
    else if(k<2.5){ float s=fract((vT.x+abs(fract(vT.y*.5)-.5)*1.6)*.55); float st=smoothstep(.5-fwidth(s),.5,s)*smoothstep(1.,1.-fwidth(s),s); c=mix(c,vec3(.95,.86,.74),st*.0+0.); c*=1.-.42*st; c*=1.-.6*grid(vT,.012); em=vC*.07; rel=relief(vT,.04,.0); }
    else if(k<3.5){ float g=grid(vT*.5,.012); vec2 q=abs(fract(vT*.5)-.5); float bolt=smoothstep(.028,.02,length(q-.44)); c*=.9+.16*h21(floor(vT*.5)); c*=1.-.75*g; c*=1.-.7*bolt; float ha=smoothstep(.46,.5,abs(fract((vT.x+vT.y)*2.)-.5)); c*=1.-.1*ha; rel=relief(vT*.5,.03,.03); }
    else if(k<4.5){ float g=grid(vT*.5,.02); em=vec3(1.,.07,.03)*(g*1.1+.10+.05*sin(time*1.6+vP.x*.2+vP.z*.13)); }
    else if(k>7.5){ vec2 p=vT*vec2(.5,1.); p.x+=.5*mod(floor(p.y),2.); vec2 id=floor(p); float g=grid(p,.014); c*=.84+.26*h21(id); c*=.88+.20*vn(vT*2.3)+.10*vn(vT*9.); c*=1.-.62*g; rel=relief(p,.05,.05); } // courses of cut stone
    else if(k>6.5){ float a=vn(vP.xz*.35)*.6+vn(vP.xz*1.3)*.4, b=vn(vP.xz*5.)*.5+vn(vP.xz*13.)*.5; float far=1.-smoothstep(6.,34.,length(vP-cameraPosition)); c*=.80+.26*a+.20*(b-.5)*far; float r=length(vP.xz), w=sin(r*5.2+a*7.)*.5+.5; c*=1.-.07*w*far; c=mix(c,c*vec3(.93,.80,.66),smoothstep(.55,.9,vn(vP.xz*.12+4.))); c+=.10*step(.985,h21(floor(vP.xz*46.)))*far; rel=vec2(b-.5,vn(vP.xz*5.+40.)-.5)*.5*far; } // raked sand
    else { float g=grid(vT,.016); vec2 e=min(fract(vT),1.-fract(vT)); c*=1.+.0*e.x; c=mix(c,c*1.9+.05,g*.65); rel=relief(vT,.05,.022); }
    vec3 N=normalize(vN); if(rel.x!=0.||rel.y!=0.){ vec3 px=dFdx(vP), py=dFdy(vP); vec2 tx=dFdx(vT), ty=dFdy(vT); float D=tx.x*ty.y-tx.y*ty.x; if(abs(D)>1e-12){ vec3 T=normalize((px*ty.y-py*tx.y)*sign(D)), B=normalize((py*tx.x-px*ty.x)*sign(D)); vec3 M=normalize(N-(T*rel.x+B*rel.y)*.55); light*=clamp(1.+1.15*dot(M-N,vec3(.42,.72,.55)),.45,1.7); N=M; } }
    if(fl.w>.001){ vec3 q=fl.xyz-vP; light+=flc*fl.w*(.25+.75*max(dot(N,normalize(q)),0.))/(1.+dot(q,q)*.3); } vec3 V=normalize(vP-cameraPosition), R=reflect(V,N); float dist=length(vP-cameraPosition);
    vec3 o=c*light; float fr=pow(1.-max(dot(-V,N),0.),4.);
    if(gloss>.02&&R.y>.02){ vec3 s=vec3(0.); // glossy reflections of the ceiling panels
      for(int i=0;i<${MAXL};i++){ if(i>=nL) break; float t=(lp[i].y-vP.y)/R.y; if(t<=0.) continue; vec2 h=vP.xz+R.xz*t-lp[i].xz; vec2 half_=vec2(lp[i].w,lc[i].w); float sf=.10+t*.035; vec2 e=smoothstep(half_+sf,half_-sf*.6,abs(h)); s+=lc[i].rgb*e.x*e.y*dim; }
      o+=s*gloss*(.13+1.1*fr)*clamp(light.g*1.6,0.,1.)*1.5; }
    o+=light*fr*gloss*.42; o+=em;
    float f=1.-exp(-pow(dist*fogD,1.35)); o=mix(o,fogC*(.15+.85*dim),f*(k>4.5&&k<5.5?.35:1.));
    gl_FragColor=vec4(o,1.); }`,
});

const signTex = new Map();
function sign(s) {
  let t = signTex.get(s.t);
  if (!t) {
    const c = document.createElement('canvas'), x = c.getContext('2d'); x.font = '120px Righteous'; const w = Math.ceil(x.measureText(s.t).width) + 40; c.width = w; c.height = 160; x.font = '120px Righteous'; x.fillStyle = '#fff'; x.textBaseline = 'middle'; x.fillText(s.t, 20, 84);
    t = new T.CanvasTexture(c); t.anisotropy = 8; t.colorSpace = T.SRGBColorSpace; t.userData = w / 160; signTex.set(s.t, t);
  }
  const m = new T.Mesh(new T.PlaneGeometry(s.h * t.userData, s.h), new T.MeshBasicMaterial({ map: t, transparent: true, depthWrite: false, opacity: .92, polygonOffset: true, polygonOffsetFactor: -2, toneMapped: false }));
  m.position.set(...s.pos); m.rotation.set(s.rx || 0, s.ry || 0, s.rz || 0); return m;
}

export function face(kind) {
  const c = document.createElement('canvas'); c.width = 192; c.height = 128; const x = c.getContext('2d'); x.fillStyle = '#06100f'; x.fillRect(0, 0, 192, 128); x.strokeStyle = x.fillStyle = '#5dffb0'; x.lineWidth = 11; x.lineCap = 'round';
  const arc = (a, b, r, s, e) => { x.beginPath(); x.arc(a, b, r, s, e); x.stroke(); };
  if (kind === 'smile') { x.beginPath(); x.ellipse(58, 48, 9, 14, 0, 0, 7); x.ellipse(134, 48, 9, 14, 0, 0, 7); x.fill(); arc(96, 66, 30, .35, Math.PI - .35); }
  if (kind === 'blink') { x.fillRect(46, 46, 24, 7); x.fillRect(122, 46, 24, 7); arc(96, 66, 30, .35, Math.PI - .35); }
  if (kind === 'wow') { arc(56, 48, 15, 0, 7); arc(136, 48, 15, 0, 7); x.beginPath(); x.ellipse(96, 96, 11, 14, 0, 0, 7); x.fill(); }
  if (kind === 'happy') { arc(56, 56, 15, Math.PI, 0); arc(136, 56, 15, Math.PI, 0); x.beginPath(); x.arc(96, 74, 24, 0, Math.PI); x.fill(); }
  const t = new T.CanvasTexture(c); t.flipY = false; t.colorSpace = T.SRGBColorSpace; return t;
}
let faces;

export async function buildView(level, models, progress) {
  let baked = level.baked;
  if (!baked) { const pre = await lightFile(level.id), g = bake(level, pre && pre.hash === levelHash(level) ? pre : {}); let r; while (!(r = g.next()).done) { progress(r.value); await new Promise(f => { const c = new MessageChannel(); c.port1.onmessage = f; c.port2.postMessage(0); }); } baked = level.baked = r.value; }
  const root = new T.Group(), v = { root, movers: [], bolts: [], fans: [], cores: [], lasers: [], pads: [], glass: new Map(), anchors: [] };
  const half = new Uint16Array(baked.map.length); for (let i = 0; i < half.length; i++) half[i] = T.DataUtils.toHalfFloat(Math.min(baked.map[i], 60));
  const tex = new T.DataTexture(half, baked.W, baked.H, T.RGBAFormat, T.HalfFloatType); tex.minFilter = tex.magFilter = T.LinearFilter; tex.needsUpdate = true;
  const g = new T.BufferGeometry(); for (const [n, a, s] of [['position', 'P', 3], ['normal', 'N', 3], ['uv', 'UV', 2], ['tl', 'TL', 2], ['col', 'CO', 3], ['kd', 'KD', 2]]) g.setAttribute(n, new T.Float32BufferAttribute(baked[a], s)); g.setIndex(baked.IX);
  const mat = worldMat(tex, level.fog), mesh = new T.Mesh(g, mat); mesh.frustumCulled = false; root.add(mesh); v.mat = mat;
  const inst = (n, p, ry = 0, s = 1) => { const m = models[n].clone(); m.position.set(...p); m.rotation.y = ry; Array.isArray(s) ? m.scale.set(...s) : m.scale.setScalar(s); root.add(m); return m; }, still = []; // things that never move are merged at the end: one draw per material instead of one per object

  for (const l of level.lights) { if (l.p <= 0 || l.fire) continue; const m = inst('Lamp', [l.pos[0], l.pos[1] + .1, l.pos[2]]); m.scale.set(l.size[0], 1, l.size[1]); still.push(m); }
  const lights = level.lights.filter(l => l.p > 0 && !l.fire).map(l => ({ p: new T.Vector3(...l.pos), l, d: 0 }));
  v.sortLights = cam => { for (const l of lights) l.d = l.p.distanceToSquared(cam); lights.sort((a, b) => a.d - b.d); const n = mat.uniforms.nL.value = Math.min(MAXL, lights.length); for (let i = 0; i < n; i++) { const { l } = lights[i], k = Math.min(1.6, .8 + l.p * .15); mat.uniforms.lp.value[i].set(l.pos[0], l.pos[1], l.pos[2], l.size[0] * .44); mat.uniforms.lc.value[i].set(l.col[0] * k, l.col[1] * k, l.col[2] * k, l.size[1] * .44); } };

  // air: soft shafts under the lamps (one mesh) and dust that drifts around the camera (one draw)
  const sP = [], sA = [], sN = [], sC = []; for (const { l } of lights) { const y1 = l.pos[1], hit = level.boxes.reduce((m, b) => !b.rot && !b.ghost && Math.abs(b.pos[0] - l.pos[0]) < b.size[0] / 2 && Math.abs(b.pos[2] - l.pos[2]) < b.size[2] / 2 && b.pos[1] + b.size[1] / 2 < y1 - 1 ? Math.max(m, b.pos[1] + b.size[1] / 2) : m, y1 - 60), H = Math.min(y1 - hit, 15), a = l.size[0] * .42, b = l.size[1] * .42, w = H * .20, Q = 20, pt = (i, k) => { const t = i / Q * Math.PI * 2, c = Math.cos(t), s = Math.sin(t), r = 1 / Math.max(Math.abs(c), Math.abs(s)) ** .7; return [[l.pos[0] + c * r * (a + w * k), y1 - H * k, l.pos[2] + s * r * (b + w * k)], [c, .1, s]]; }; for (let i = 0; i < Q; i++) for (const [j, k] of [[i, 0], [i + 1, 0], [i, 1], [i + 1, 0], [i + 1, 1], [i, 1]]) { const [p, n] = pt(j, k); sP.push(...p); sN.push(...n); sA.push(k); sC.push(...l.col); } }
  if (sP.length) { const G = new T.BufferGeometry(); for (const [n, a, s] of [['position', sP, 3], ['normal', sN, 3], ['k', sA, 1], ['c', sC, 3]]) G.setAttribute(n, new T.Float32BufferAttribute(a, s)); const m = new T.Mesh(G, new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, vertexShader: 'attribute float k; attribute vec3 c; varying float vk,f,d; varying vec3 vc; void main(){ vk=k; vc=c; vec4 m=modelViewMatrix*vec4(position,1.); d=-m.z; f=abs(dot(normalize(normalMatrix*normal),normalize(-m.xyz))); gl_Position=projectionMatrix*m; }', fragmentShader: 'varying float vk,f,d; varying vec3 vc; void main(){ gl_FragColor=vec4(vc*.085*pow(clamp(1.-vk,0.,1.),1.7)*f*f*smoothstep(1.,7.,d),1.); }' })); m.frustumCulled = false; root.add(m); }
  { const n = 420, a = new Float32Array(n * 3), G = new T.BufferGeometry(); for (let i = 0; i < n * 3; i++) a[i] = Math.random(); G.setAttribute('position', new T.BufferAttribute(a, 3)); const m = v.dust = new T.Points(G, new T.ShaderMaterial({ transparent: true, depthWrite: false, blending: T.AdditiveBlending, uniforms: { t: mat.uniforms.time, h: { value: 900 } }, vertexShader: 'uniform float t,h; varying float a; void main(){ vec3 s=vec3(18.,11.,18.), q=position*s+vec3(sin(t*.21+position.y*40.)*.7+t*.10,t*.05+sin(t*.3+position.x*30.)*.3,cos(t*.17+position.z*50.)*.7); q=mod(q-cameraPosition,s)-s*.5; float d=length(q); vec4 m=viewMatrix*vec4(q+cameraPosition,1.); a=smoothstep(9.,5.,d)*smoothstep(.5,1.6,d)*(.35+.65*fract(position.x*71.)); gl_PointSize=clamp(h*(.006+.007*fract(position.z*37.))/-m.z,1.5,16.); gl_Position=projectionMatrix*m; }', fragmentShader: 'varying float a; void main(){ float r=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(vec3(1.,.96,.88)*a*.30*smoothstep(1.,.0,r),1.); }' })); m.frustumCulled = false; root.add(m); }
  const gm = new T.MeshStandardMaterial({ color: 0x9fe4ff, transparent: true, opacity: .2, roughness: .04, metalness: .1, envMapIntensity: 1.6, side: T.DoubleSide, forceSinglePass: true, depthWrite: false });
  for (const b of level.boxes) if (b.glass) { const m = new T.Mesh(new T.BoxGeometry(...b.size), gm); m.position.set(...b.pos); root.add(m); v.glass.set(b, m); if (b.plain) { m.userData.t = {}; continue; } const t = sign({ t: 'BREAK ME', pos: [b.pos[0], b.pos[1], b.pos[2] + .1], h: .7 }); t.material.opacity = .35; m.userData.t = t; root.add(t); }
  for (const s of level.signs) root.add(sign(s));
  for (const a of level.anchors) { const m = inst('Anchor', a); m.userData.base = m.position.clone(); v.anchors.push(m); }
  const chainM = new T.MeshStandardMaterial({ color: 0x2a2e38, roughness: .5, metalness: .7 });
  faces ??= { smile: face('smile'), blink: face('blink'), wow: face('wow'), happy: face('happy') };
  for (const p of level.props) {
    if (p.m === 'chain') { const m = new T.Mesh(new T.CylinderGeometry(.045, .045, p.len, 8), chainM); m.position.set(p.pos[0], p.pos[1] + p.len / 2, p.pos[2]); root.add(m); still.push(m); continue; }
    const m = inst(p.m === 'Fan' ? 'FanBlades' : p.m, p.pos, p.ry, p.s);
    if (p.m === 'Fan') v.fans.push(m); else if (p.m !== 'Bolt') still.push(m);
    if (p.m === 'Monitor') { const s = models.MonitorScreen.clone(); s.position.copy(m.position); s.rotation.copy(m.rotation); s.scale.copy(m.scale); s.material = screenMat(); root.add(s); }
    if (p.m === 'Bolt') { const head = m.getObjectByName('BoltHead'), f = m.getObjectByName('BoltFace'); f.material = new T.MeshBasicMaterial({ map: faces.smile, color: new T.Color(1.5, 1.5, 1.5) }); v.bolts.push({ m, head, f, faces, blink: Math.random() * 4, y0: m.position.y, ry: p.ry, near: 0, ph: Math.random() * 6 }); }
  }
  const beamM = (c, o) => new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, uniforms: { c: { value: new T.Color(c) }, o: { value: o }, t: mat.uniforms.time }, vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u; uniform vec3 c; uniform float o,t; void main(){ float s=.65+.35*sin(u.y*26.-t*7.); gl_FragColor=vec4(c*pow(max(0.,1.-u.y),1.8)*o*s,1.); }' });
  for (const p of level.pads) { const m = inst('JumpPad', p.pos, 0); const b = new T.Mesh(new T.CylinderGeometry(1.05, .85, 3.4, 32, 1, true), beamM(0x35d6ff, .55)); b.position.set(p.pos[0], p.pos[1] + 1.8, p.pos[2]); root.add(b); v.pads.push({ m, t: 0 }); }
  if (level.goal) { const [x, y, z] = level.goal; inst('CoreBase', [x, y, z]); const c = inst('Core', [x, y + 1.35, z]); v.core = c; const b = new T.Mesh(new T.CylinderGeometry(1.1, 1.1, 9, 32, 1, true), beamM(0x3dff80, .5)); b.position.set(x, y + 4.6, z); root.add(b); }
  const lm = new T.MeshBasicMaterial({ color: new T.Color(6, .5, .28) }), lg = new T.ShaderMaterial({ transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.AdditiveBlending, vertexShader: 'varying vec2 u; void main(){u=uv; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}', fragmentShader: 'varying vec2 u; void main(){ float d=1.-abs(u.y-.5)*2.; gl_FragColor=vec4(vec3(1.,.10,.05)*d*d*.5,1.); }' });
  for (const l of level.lasers) {
    const a = new T.Vector3(...l.a), b = new T.Vector3(...l.b), len = a.distanceTo(b), G = new T.Group(); G.position.copy(a).add(b).multiplyScalar(.5); const q = new T.Quaternion().setFromUnitVectors(new T.Vector3(1, 0, 0), b.clone().sub(a).normalize());
    const c = new T.Mesh(new T.CylinderGeometry(.035, .035, len, 8).rotateZ(Math.PI / 2), lm); c.quaternion.copy(q); G.add(c); for (const r of [0, Math.PI / 2]) { const p = new T.Mesh(new T.PlaneGeometry(len, .9).rotateX(r), lg); p.quaternion.copy(q); G.add(p); }
    for (const s of [-1, 1]) { const e = models.Emitter.clone(); e.position.copy(s < 0 ? a : b).sub(G.position); e.rotation.z = s < 0 ? -Math.PI / 2 : Math.PI / 2; G.add(e); }
    root.add(G); v.lasers.push({ G, l, base: G.position.clone(), a, b });
  }
  const groups = new Map(); for (const o of still) { o.updateMatrixWorld(true); o.traverse(q => { if (!q.isMesh) return; const k = q.material.uuid; if (!groups.has(k)) groups.set(k, { mat: q.material, L: [] }); let G = q.geometry.clone().applyMatrix4(q.matrixWorld); for (const a of Object.keys(G.attributes)) if (a !== 'position' && a !== 'normal' && !(a === 'uv' && q.material.map) && !(a === 'color' && q.material.vertexColors)) G.deleteAttribute(a); if (G.index) G = G.toNonIndexed(); groups.get(k).L.push(G); }); root.remove(o); }
  for (const { mat, L } of groups.values()) { const G = mergeGeometries(L); for (const q of L) q.dispose(); const m = new T.Mesh(G, mat); root.add(m); }
  v.reset = () => { for (const m of v.glass.values()) { m.visible = m.userData.t.visible = true; } };
  v.dispose = () => { root.traverse(o => { if (o.isMesh && !o.userData.shared) o.geometry.dispose(); }); tex.dispose(); mat.dispose(); };
  v.glow = (p, k, c) => { if (mat.uniforms.fl.value.w < k) v.flash(p, k, c); }; // a steady light that gives way to brighter flashes
  v.flash = (p, k, c = WARM) => { mat.uniforms.fl.value.set(p.x, p.y, p.z, k); mat.uniforms.flc.value.copy(c); };
  v.update = (dt, time, cam, speed) => {
    const F = mat.uniforms.fl.value; F.w = F.w < .01 ? 0 : F.w * Math.exp(-32 * dt); mat.uniforms.time.value = time; v.sortLights(cam);
    for (const f of v.fans) f.rotateZ(dt * 5);
    if (v.core) { v.core.rotation.y += dt * 1.6; v.core.position.y = level.goal[1] + 1.35 + Math.sin(time * 2) * .12; }
    for (const p of v.pads) { p.t = Math.max(0, p.t - dt * 3); p.m.scale.set(1, 1 + p.t * 2.5, 1); }
    for (const a of v.anchors) { const k = a.userData.k = (a.userData.k || 0) * Math.exp(-4 * dt); a.rotation.y = Math.atan2(cam.x - a.position.x, cam.z - a.position.z); a.rotation.z = Math.sin(time * 14) * k * .3; a.scale.setScalar(1 + k * .25); }
    for (const l of v.lasers) if (l.l.move) { const s = Math.sin(time * l.l.sp); l.G.position.set(l.base.x + l.l.move[0] * s, l.base.y + l.l.move[1] * s, l.base.z + l.l.move[2] * s); }
    for (const b of v.bolts) { // look at the player, blink, get excited
      const d = b.m.position.distanceTo(cam), want = Math.atan2(cam.x - b.m.position.x, cam.z - b.m.position.z) + Math.PI, k = 1 - Math.exp(-4 * dt); let dy = want - b.m.rotation.y; dy = Math.atan2(Math.sin(dy), Math.cos(dy)); if (d < 26) b.m.rotation.y += dy * k; b.blink -= dt; if (b.blink < -.13) b.blink = 1.5 + Math.random() * 4;
      const near = d < 5; b.near += ((near ? 1 : 0) - b.near) * k; b.m.position.y = b.y0 + Math.abs(Math.sin(time * 7 + b.ph)) * .16 * b.near; b.head.rotation.x = Math.sin(time * 1.7 + b.ph) * .05 + T.MathUtils.clamp((cam.y - b.m.position.y - .7) / Math.max(d, 1), -.5, .6) * .8; b.head.rotation.z = Math.sin(time * 1.1 + b.ph) * .07;
      b.f.material.map = b.blink < 0 ? b.faces.blink : speed > 19 && d < 26 ? b.faces.wow : near ? b.faces.happy : b.faces.smile;
    }
  };
  return v;
}
let sm; function screenMat() {
  if (sm) return sm; const c = document.createElement('canvas'); c.width = 512; c.height = 288; const x = c.getContext('2d'); x.fillStyle = '#c9f2da'; x.fillRect(0, 0, 512, 288); x.fillStyle = '#123b34'; x.font = '44px Righteous'; x.fillText('SHIFT STARTS NOW', 36, 74); x.font = '26px Righteous'; ['> swing, do not walk', '> windows are doors', '> coffee: empty'].forEach((t, i) => x.fillText(t, 38, 132 + i * 42)); const t = new T.CanvasTexture(c); t.flipY = false; t.colorSpace = T.SRGBColorSpace; return sm = new T.MeshBasicMaterial({ map: t, color: new T.Color(.95, .95, .95) });
}
