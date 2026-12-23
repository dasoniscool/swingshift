// The optics: which ones there are, how they sit on a gun, and the pane of glass you look through.
// mag: how much they magnify. D: how far your eye stays behind the glass. z: zoom steps of a sniper scope, f: what its picture is framed by
import * as T from 'three';
export const OPTICS = {
  gun: [{ id: 'iron', n: 'Iron sights', d: 'Three dots, nothing in the way' }, { id: 'blink', m: 'OpBlink', n: 'Blink', d: 'Open dot sight on the slide', mag: 1, D: .142 }, { id: 'cube', m: 'OpCube', n: 'Cube', d: 'Closed box, thick frame', mag: 1, D: .140 }, { id: 'halo', m: 'OpHalo', n: 'Halo', d: 'One floating ring', mag: 1, D: .140 }, { id: 'peek', m: 'OpPeek', n: 'Peek', d: 'Little 2x scope on a bridge', mag: 2, D: .070, root: 1 }],
  ak: [{ id: 'iron', n: 'Iron sights', d: 'Notch and post' }, { id: 'button', m: 'OpButton', n: 'Button', d: 'Short tube with a lid', mag: 1, D: .124 }, { id: 'window', m: 'OpWindow', n: 'Window', d: 'Wide square hood', mag: 1, D: .142 }, { id: 'delta', m: 'OpDelta', n: 'Delta', d: 'Triangle, glowing rails', mag: 1, D: .136 }, { id: 'prism', m: 'OpPrism', n: 'Prism', d: 'Stubby 3x with a lit spine', mag: 3, D: .068 }, { id: 'viper', m: 'OpViper', n: 'Viper', d: 'Long 4x with a passenger', mag: 4, D: .066 }],
  snipe: [{ id: 'long', m: 'OpLong', n: 'Long Eye', d: 'The one it came with', z: [3, 6, 10], f: 'tube' }, { id: 'stub', m: 'OpStub', n: 'Stub', d: 'Short and wide, low zoom', z: [2, 4, 8], f: 'wide' }, { id: 'moon', m: 'OpMoon', n: 'Moonshot', d: 'Huge front glass, far zoom', z: [6, 12, 20], f: 'moon' }, { id: 'square', m: 'OpSquare', n: 'Square Eye', d: 'A camera with a screen', z: [4, 8, 16], f: 'screen' }, { id: 'old', m: 'OpOld', n: 'Old Timer', d: 'Thin brass tube', z: [2.5, 5, 7], f: 'brass' }],
};
export const opticOf = (id, k) => OPTICS[id]?.find(q => q.id === k) || OPTICS[id]?.[0] || null;
const SEAT = { gun: [0, .0452, .0020], ak: [0, .0780, .0140], snipe: [0, .0790, -.0860] }, PLAY = { gun: 0, ak: .024, snipe: .020 };

// ── the reticle in the glass: drawn on the pane itself, but always exactly where the shot goes. So the housing may shake while the dot stays true, and the frame cuts it off
export const PANE = { map: { value: null }, res: { value: new T.Vector2(1920, 1080) }, size: { value: 256 }, on: { value: 1 } };
const pane = far => new T.ShaderMaterial({ name: 'pane', transparent: true, depthWrite: false, side: T.DoubleSide, blending: T.CustomBlending, blendSrc: T.OneFactor, blendDst: T.OneMinusSrcAlphaFactor, uniforms: { ...PANE, c: { value: new T.Vector2() }, h: { value: new T.Vector2(1, 1) }, far: { value: far ? 1 : 0 } }, vertexShader: 'varying vec2 u; varying vec2 vc; uniform vec2 c,h; void main(){ u=(position.xy-c)/h; vec4 p=modelViewMatrix*vec4(position,1.); vc=(modelViewMatrix*vec4(c,position.z,1.)).xy; gl_Position=projectionMatrix*p; }',
  fragmentShader: `varying vec2 u,vc; uniform sampler2D map; uniform vec2 res; uniform float size,far,on; void main(){ vec2 q=u; float r=far>.5?length(q):max(abs(q.x),abs(q.y)); vec3 col=vec3(0.); float al=0.;
    if(far>.5){ vec2 s=q+clamp(vc*24.,-.6,.6); float v=smoothstep(.80,1.04,length(s)), e=smoothstep(.86,1.,r); al=max(v,e)*.985; col=vec3(.10,.05,.16)*smoothstep(.72,.90,r)*smoothstep(1.,.9,r)*.5; }
    else { float e=smoothstep(.55,1.,r), sl=smoothstep(.16,.0,abs(q.x*.8+q.y-.95)); col=mix(vec3(.010,.018,.022),vec3(.05,.10,.13),e)+vec3(.05,.07,.08)*sl; al=.05+.05*e; }
    vec2 d=(gl_FragCoord.xy-res*.5)/size+.5; if(on>.5&&d.x>0.&&d.y>0.&&d.x<1.&&d.y<1.){ vec4 t=texture2D(map,d); if(t.a>.002){ vec3 k=pow(t.rgb/t.a,vec3(2.2)); float M=max(k.r,max(k.g,k.b)); k*=1.+.75*M; col=col*(1.-t.a)+k*t.a; al=al*(1.-t.a)+t.a; } } gl_FragColor=vec4(col,al); }` });
const hole = () => new T.MeshBasicMaterial({ name: 'hole', colorWrite: false, side: T.DoubleSide }), seen = new T.MeshPhysicalMaterial({ name: 'optglass', color: 0x1a2c3a, roughness: .04, metalness: .3, transparent: true, opacity: .42, side: T.DoubleSide });
const strip = root => { const L = []; root.traverse(o => { if (o.userData.fit) L.push(o); }); for (const o of L) o.parent?.remove(o); };
// Put an optic on a gun (or take it off). mine: the gun in your own hands, with working glass. Gives back where the eye belongs, in the gun's own space
export function fit(root, id, key, models, { at = 0, mine = false } = {}) {
  const q = opticOf(id, key); if (!q) return { q: null, eye: null }; strip(root); const iron = root.getObjectByName(id === 'gun' ? 'PIron' : 'AKIron'); if (iron) iron.visible = !q.m; if (!q.m || !models[q.m]) return { q, eye: null };
  const o = models[q.m].clone(), S = SEAT[id], host = q.root || id !== 'gun' ? root : root.getObjectByName('PSlide'); o.userData.fit = 1; o.position.set(S[0], S[1], S[2] + (q.root ? 0 : -at * PLAY[id])); host.add(o); if (id === 'ak') { const r = models.OpRail.clone(); r.userData.fit = 1; r.position.set(0, 0, 0); root.add(r); }
  const n = q.m, G = o.getObjectByName(n + 'G'), E = o.getObjectByName(n + 'Eye'), eye = E.position.clone().add(o.position); if (host !== root) eye.add(host.position.clone().setZ(0)); o.userData.own = !!mine;
  G.traverse(m => { if (!m.isMesh) return; if (!mine) { m.material = seen; return; } if (id === 'snipe') { m.material = seen; return; } m.geometry.boundingBox || m.geometry.computeBoundingBox(); const b = m.geometry.boundingBox, far = q.mag > 1, M = m.material = pane(far); b.getCenter(tmp); M.uniforms.c.value.set(tmp.x, tmp.y); b.getSize(tmp); M.uniforms.h.value.set(tmp.x / 2, tmp.y / 2); m.renderOrder = 4; m.frustumCulled = false;
    if (far) { const h = new T.Mesh(m.geometry, hole()); h.userData.fit = 1; h.renderOrder = -20; h.frustumCulled = false; h.position.copy(m.position); h.position.z -= .0004; o.add(h); } }); // a magnifying optic shows the world, not the inside of its own tube: this hides the tube
  return { q, eye };
}
const tmp = new T.Vector3();
