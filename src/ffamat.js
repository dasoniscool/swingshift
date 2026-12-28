// What the soldiers' things are made of: one material for everything, told apart by numbers in the points (so a gun part is one draw), with grain, worn edges, dirt in the corners, and camouflage painted over it.
import * as T from 'three';
// kind of surface: 0 bare metal, 1 metal that takes paint, 2 worn edge, 3 plastic or wood that takes paint, 4 cloth, 5 leather, 6 shines by itself, 7 plastic left alone
const KIND = { f_steel: 1, f_edge: 2, f_dark: 0, f_bolt: 0, f_wood: 3, f_wedge: 3, f_poly: 3, f_pedge: 2.5, f_rub: 7, f_brass: 0, f_copper: 0, f_ink: 7, f_red: 7, f_tan: 3, f_tedge: 3, f_grime: 7, f_olive: 3, f_yel: 7, glove: 4, glove2: 4, palm: 5, rubber: 7, polymer: 7, polyedge: 7, black: 7, g_guard: 7, g_sleeve: 4.5, g_sleeve2: 4.5, g_cuff: 4, g_tag: 4, t_coat: 4.5, t_pants: 4, t_vest: 4, t_pouch: 4, t_strap: 4, t_glove: 4, t_palm: 5, t_boot: 5, t_sole: 7, t_helm: 4, t_hard: 7, t_lens: 0, t_mask: 4, t_pad: 7, t_tag: 4, t_metal: 0 };
const c = h => new T.Color(h), pal = (...h) => h.map(c);
// our own patterns. p: which drawing, s: how small, k: four colours, r: rough, m: metal
export const CAMOS = {
  none: { name: 'Factory', p: 0 }, timber: { name: 'Timber', p: 1, s: 26, k: pal(0x4a4f33, 0x2b2f22, 0x6b5a3b, 0x15170f), r: .78, m: 0 }, drift: { name: 'Drift', p: 1, s: 24, k: pal(0xd6dbdd, 0x9aa5ab, 0xeef1f1, 0x59646a), r: .72, m: 0 }, dune: { name: 'Dune', p: 1, s: 22, k: pal(0xb49a6c, 0x8a6f47, 0xd0bb8e, 0x5b472c), r: .8, m: 0 },
  pixel: { name: 'Static', p: 2, s: 150, k: pal(0x5d666a, 0x33393c, 0x8d979b, 0x181b1d), r: .7, m: 0 }, fjord: { name: 'Fjord', p: 2, s: 130, k: pal(0x23506b, 0x12293a, 0x6fa3b8, 0x0a141c), r: .6, m: .1 }, shard: { name: 'Shard', p: 3, s: 24, k: pal(0x8a8f8c, 0x2a2d2e, 0xd96a1e, 0x515755), r: .62, m: .1 }, stripe: { name: 'Prowler', p: 4, s: 30, k: pal(0xc8761f, 0x18130f, 0xe3a14a, 0x18130f), r: .66, m: 0 },
  rime: { name: 'Rime', p: 5, s: 34, k: pal(0x7fa9bd, 0xe8f6fb, 0x31586c, 0xffffff), r: .30, m: .3 }, ember: { name: 'Ember', p: 6, s: 26, k: pal(0x17120f, 0xff5a12, 0x2a1d17, 0xffc04a), r: .85, m: 0 }, weave: { name: 'Carbon', p: 7, s: 160, k: pal(0x101214, 0x2c3034, 0x101214, 0x2c3034), r: .34, m: .4 }, gilt: { name: 'Gilt', p: 8, s: 40, k: pal(0xc9973c, 0x8c6320, 0xf0cd7a, 0x5a3d12), r: .24, m: 1 },
};
const HEAD = `varying vec3 vQ,vN0; varying vec4 vK; uniform float uP,uS,uR,uM,uT; uniform vec3 uC[4];
float h13(vec3 p){ p=fract(p*.1031); p+=dot(p,p.zyx+31.32); return fract((p.x+p.y)*p.z); }
float n3(vec3 p){ vec3 i=floor(p), f=fract(p); f=f*f*(3.-2.*f); return mix(mix(mix(h13(i),h13(i+vec3(1,0,0)),f.x),mix(h13(i+vec3(0,1,0)),h13(i+vec3(1,1,0)),f.x),f.y),mix(mix(h13(i+vec3(0,0,1)),h13(i+vec3(1,0,1)),f.x),mix(h13(i+vec3(0,1,1)),h13(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fb(vec3 p){ return n3(p)*.55+n3(p*2.1+7.)*.3+n3(p*4.3+3.)*.15; }
vec2 cell(vec3 p){ vec3 i=floor(p),f=fract(p); float a=9.,b=9.; for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)for(int z=-1;z<=1;z++){ vec3 g=vec3(x,y,z); vec3 r=g+vec3(h13(i+g),h13(i+g+17.),h13(i+g+41.))-f; float d=dot(r,r); if(d<a){b=a;a=d;}else if(d<b)b=d; } return sqrt(vec2(a,b)); }
vec3 camo(vec3 q, out float glow){ glow=0.; vec3 p=q*uS;
  if(uP<1.5){ p.z*=.62; float a=fb(p),b=fb(p*1.15+19.),d=fb(p*1.4+53.); vec3 k=uC[0]; if(a>.55)k=uC[1]; if(b>.57)k=uC[2]; if(d>.62)k=uC[3]; return k; }
  if(uP<2.5){ vec3 g=floor(p); float a=fb(g*.115)+(h13(g)-.5)*.13,b=fb(g*.14+31.)+(h13(g+9.)-.5)*.13; vec3 k=uC[0]; if(a>.56)k=uC[1]; if(b>.59)k=uC[2]; if(a<.33)k=uC[3]; return k; }
  if(uP<3.5){ vec3 r=vec3(p.z*.8+p.y*.9,p.y*1.2-p.z*.5+p.x*.6,p.x*.7+p.z*.4),i=floor(r),f=fract(r); float t=h13(i+step(f.y,f.x)*3.7+step(f.z,f.y)*1.3); return t<.40?uC[0]:t<.68?uC[1]:t<.90?uC[3]:uC[2]; }
  if(uP<4.5){ float w=sin(p.z*1.6+fb(p*.8)*7.+p.y*1.1),e=.18+.5*n3(p*.5+4.); return w>e?uC[1]:mix(uC[0],uC[2],smoothstep(-1.,.2,w)); }
  if(uP<5.5){ vec2 v=cell(p); float e=v.y-v.x; return mix(uC[1],mix(uC[2],uC[0],smoothstep(.1,.7,v.x)),smoothstep(.02,.16,e)); }
  if(uP<6.5){ vec2 v=cell(p+fb(p*1.7)*.5); float e=1.-smoothstep(.0,.13,v.y-v.x); float w=.55+.45*sin(uT*1.6+fb(p*.6)*9.); glow=e*w; return mix(mix(uC[0],uC[2],n3(p*3.)),mix(uC[1],uC[3],e*w),e); }
  if(uP<7.5){ vec2 u=vec2(p.z+p.x,p.y+p.x*.5); vec2 i=floor(u); float o=mod(i.x+i.y,2.); vec2 f=fract(u); return mix(uC[0],uC[1],(o<.5?1.-abs(f.x-.5)*2.:1.-abs(f.y-.5)*2.)*.8); }
  float a=fb(p*vec3(1.,1.,.5)); float l=smoothstep(.03,.0,abs(fract(a*5.)-.5)); return mix(mix(uC[0],uC[2],n3(p*2.)*.4),uC[1],l*.7); }`;
export function coat() { // each gun gets its own, so each can wear its own paint
  const m = new T.MeshStandardMaterial({ name: 'coat', vertexColors: true, roughness: 1, metalness: 1 }), U = { uP: { value: 0 }, uS: { value: 1 }, uR: { value: .6 }, uM: { value: 0 }, uT: { value: 0 }, uC: { value: [c(0), c(0), c(0), c(0)] } }; m.userData.U = U; m.userData.own = true; m.customProgramCacheKey = () => 'ffacoat2';
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U); s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nattribute vec4 kind; varying vec3 vQ,vN0; varying vec4 vK;').replace('#include <begin_vertex>', '#include <begin_vertex>\nvQ=position; vN0=normal; vK=kind;');
    s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\n' + HEAD).replace('#include <color_fragment>', `
      float K=floor(vK.w*2.+.5)*.5, ao=vK.z, rgh=vK.x, met=vK.y, glw=0.; vec3 base=vColor.rgb; float g1=n3(vQ*900.), g2=fb(vQ*75.), g3=n3(vQ*vec3(2600.,2600.,160.));
      bool paint=uP>.5&&(K==1.||K==3.||K==2.||K==2.5); if(paint){ float gg; vec3 cm=camo(vQ,gg); float worn=(K==2.||K==2.5)?smoothstep(.40,.62,g2+g1*.18):smoothstep(.80,.86,g2+g1*.10); vec3 under=(K==2.)?base:base*1.1; base=mix(cm,under,worn*.9); rgh=mix(uR,rgh,worn); met=mix(uM,met,worn); glw=gg*(1.-worn); }
      else if(K==2.){ float w=smoothstep(.34,.62,g2+g1*.15); base=mix(base*.34,base*1.12,w); rgh=mix(rgh+.16,rgh-.05,w); }
      if(K==0.||K==1.||K==2.){ if(!paint){ base*=.86+.28*g2; rgh+=(g2-.5)*.22+(g3-.5)*.10; } } else if(K==3.||K==2.5||K==7.){ base*=.90+.20*g1*.5+.10*g2; rgh+=(g1-.5)*.14; }
      if(K==4.||K==4.5){ vec3 w=vQ*(K==4.?1150.:820.); float th=.5+.5*sin(w.x+w.y)*sin(w.z-w.x*.3); base*=.66+.52*th*(.7+.5*g1); base*=.82+.36*g2; } if(K==5.){ vec2 v=cell(vQ*420.); base*=.70+.42*smoothstep(.0,.35,v.y-v.x); base*=.8+.4*g2; }
      base=mix(base*mix(vec3(1.),vec3(.62,.54,.46),(1.-ao)*.8),base,smoothstep(.35,.95,ao)); diffuseColor.rgb=base*mix(.34,1.,ao); float glowK=step(5.9,K)*step(K,6.1);`)
      .replace('#include <roughnessmap_fragment>', 'float roughnessFactor=clamp(rgh+(1.-ao)*.18,.07,1.);').replace('#include <metalnessmap_fragment>', 'float metalnessFactor=met;').replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance+=vColor.rgb*glowK*3.2+uC[1]*glw*2.6;').replace('#include <aomap_fragment>', '#include <aomap_fragment>\nreflectedLight.indirectDiffuse*=ao; reflectedLight.indirectSpecular*=ao*ao;'); };
  return m;
}
export function dye(m, id) { const C = CAMOS[id] || CAMOS.none, U = m.userData.U; U.uP.value = C.p; if (C.p) { U.uS.value = C.s; U.uR.value = C.r; U.uM.value = C.m; C.k.forEach((k, i) => U.uC.value[i].copy(k)); } }
const look = m => { const n = m.name.replace(/\.\d+$/, ''), glow = n.startsWith('glow_'); return { k: glow ? 6 : KIND[n] ?? 7, c: glow ? (m.emissive || m.color) : m.color, r: m.roughness, m: m.metalness }; };
// All primitives of one part become one mesh with one material. Glass stays as it is
export function weld(root, mat) {
  const groups = new Map(); root.updateMatrixWorld(true); root.traverse(o => { if (o.isMesh && !/f_glass/.test(o.material.name)) { const k = o.parent.name && o.parent.children.every(q => q.isMesh) && o.parent !== root ? o.parent : o; if (!groups.has(k)) groups.set(k, []); groups.get(k).push(o); } });
  for (const [host, L] of groups) { let n = 0, ni = 0; for (const o of L) { n += o.geometry.attributes.position.count; ni += o.geometry.index.count; } const G = new T.BufferGeometry(), P = new Float32Array(n * 3), N = new Float32Array(n * 3), C = new Float32Array(n * 3), K = new Float32Array(n * 4), I = new Uint32Array(ni), skin = L[0].isSkinnedMesh, SI = skin && new Uint16Array(n * 4), SW = skin && new Float32Array(n * 4); let a = 0, b = 0;
    for (const o of L) { const g = o.geometry, A = g.attributes, q = look(o.material), z = A.position.count; for (let i = 0; i < z; i++) { const v = a + i, w = A.color ? A.color.getX(i) : 1; P.set([A.position.getX(i), A.position.getY(i), A.position.getZ(i)], v * 3); N.set([A.normal.getX(i), A.normal.getY(i), A.normal.getZ(i)], v * 3); C.set([q.c.r, q.c.g, q.c.b], v * 3); K.set([q.r, q.m, w, q.k], v * 4); if (skin) { SI.set([0, 1, 2, 3].map(j => A.skinIndex.getComponent(i, j)), v * 4); SW.set([0, 1, 2, 3].map(j => A.skinWeight.getComponent(i, j)), v * 4); } } for (let i = 0; i < g.index.count; i++) I[b + i] = g.index.getX(i) + a; a += z; b += g.index.count; }
    G.setAttribute('position', new T.BufferAttribute(P, 3)); G.setAttribute('normal', new T.BufferAttribute(N, 3)); G.setAttribute('color', new T.BufferAttribute(C, 3)); G.setAttribute('kind', new T.BufferAttribute(K, 4)); G.setIndex(new T.BufferAttribute(I, 1)); const f = L[0]; let m;
    if (skin) { G.setAttribute('skinIndex', new T.BufferAttribute(SI, 4)); G.setAttribute('skinWeight', new T.BufferAttribute(SW, 4)); m = new T.SkinnedMesh(G, mat); m.bind(f.skeleton, f.bindMatrix); } else m = new T.Mesh(G, mat); m.frustumCulled = false;
    if (host === f) { m.name = f.name; m.position.copy(f.position); m.quaternion.copy(f.quaternion); m.scale.copy(f.scale); f.parent.add(m); for (const c of [...f.children]) m.add(c); f.removeFromParent(); } else { for (const o of L) o.removeFromParent(); host.add(m); } }
  return root;
}
