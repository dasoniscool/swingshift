# Light of the kitchen: a light map for the room and a grid of light samples for everything that moves.  blender -b tools/kitchen/room.blend -P tools/kitchen/bakeroom.py -- [size] [samples] [room|filter|grid]   (room = light map, clean it with filterlight.py afterwards; grid = light samples; mesh = only the files)
import bpy, sys, os, time, json, math, zlib, functools; import numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import pack, light; print = functools.partial(print, flush=True); t0 = time.time()
a = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; SZ = int(a[0]) if a else 4096; NS = int(a[1]) if len(a) > 1 else 192; WHAT = a[2] if len(a) > 2 else 'all'; TMP = os.environ.get('KITCHEN_TMP', HERE); OUT = HERE+'/../../public/kitchen'; s = bpy.context.scene; sun = light.setup(s); J = json.load(open(HERE+'/room.json')); room = bpy.data.objects['Room']; sky = bpy.data.objects['Sky']; sky.visible_diffuse = sky.visible_shadow = sky.visible_glossy = False
others = [o for o in bpy.data.objects if o.type == 'LIGHT' and o != sun]; world = s.world.node_tree.nodes['Background']; w0 = world.inputs[1].default_value; B = s.render.bake; B.use_pass_color = False; B.margin = 3; B.margin_type = 'ADJACENT_FACES'; s.cycles.use_denoising = False; s.cycles.max_bounces = 5; s.cycles.diffuse_bounces = 5; s.cycles.sample_clamp_indirect = 6; s.cycles.caustics_reflective = False
glow = bpy.data.materials['glow'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']; glow.default_value = 0
def bake(o, img, n):
    for m in {m for m in o.data.materials if m}: t = m.node_tree; x = t.nodes.get('BK') or t.nodes.new('ShaderNodeTexImage'); x.name = 'BK'; x.image = img; t.nodes.active = x
    o.data.uv_layers.active = o.data.uv_layers['A']; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; s.cycles.samples = n; r = 0
    for su in (False, True):
        sun.hide_render = not su; [setattr(q, 'hide_render', su) for q in others]; world.inputs[1].default_value = 0 if su else w0; B.use_pass_direct = not su; B.use_pass_indirect = True; bpy.ops.object.bake(type='DIFFUSE', use_clear=True); p = np.empty(img.size[0]*img.size[1]*4,'f4'); img.pixels.foreach_get(p); r = r+p.reshape(img.size[1], img.size[0], 4)[...,:3]; print('  pass', 'sun' if su else 'rest', round(time.time()-t0))
    return r
RANGE = 8.; GX, GY, GZ = 40, 19, 32; X0, Y0, Z0 = -38, .5, -30; ST = (76/(GX-1), 34.5/(GY-1), 60/(GZ-1))
def geometry(img): # where each texel of the light map is and which way it faces
    B.use_pass_direct = B.use_pass_indirect = False; s.cycles.samples = 1; G = []
    for k in ('POSITION','NORMAL'): B.normal_space = 'OBJECT'; bpy.ops.object.bake(type=k, use_clear=True, margin=0); p = np.empty(SZ*SZ*4,'f4'); img.pixels.foreach_get(p); G.append(p.reshape(SZ,SZ,4)[...,:3].copy())
    return G[0], G[1]*2-1
if WHAT in ('all','room'):
    img = bpy.data.images.new('lm', SZ, SZ, float_buffer=True); img.colorspace_settings.name = 'Linear Rec.709'; B.margin = 0; lm = bake(room, img, NS); pos, nor = geometry(img); np.savez(TMP+'/lm.npz', lm=lm.astype('f2'), pos=pos.astype('f4'), nor=nor.astype('f2')); print('baked', round(time.time()-t0))
# next: python filterlight.py <that folder>
# ── light samples on a grid
if WHAT in ('all','grid'):
    N6 = [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]
    def inside(p, e=.12):
        for q in J['solids']:
            if 'b' in q: b = q['b']; 
            else: continue
            if b[0]-e < p[0] < b[1]+e and b[2]-e < p[1] < b[3]+e and b[4]-e < p[2] < b[5]+e: return True
        return False
    P = np.array([(X0+i*ST[0], Y0+j*ST[1], Z0+k*ST[2]) for k in range(GZ) for j in range(GY) for i in range(GX)]); ok = np.array([not inside(p) for p in P]); cells = np.argwhere(ok)[:,0]; print('samples', len(cells), 'of', len(P)); h = .004; vs = []; uv = []; TW = 1024; CELL = 2; row = TW//CELL; TH = 1024
    for c, pi in enumerate(cells):
        p = P[pi]
        for f, n in enumerate(N6):
            n = np.array(n, float); u = np.array([0,1,0.]) if abs(n[1]) < .5 else np.array([1,0,0.]); v = np.cross(n, u); q = c*6+f; x, y = (q%row)*CELL, (q//row)*CELL
            for a_, b_ in ((-1,-1),(1,-1),(1,1),(-1,1)): w = p+n*h+(u*a_+v*b_)*h; vs.append((w[0], -w[2], w[1])); uv.append(((x+(a_+1)/2*CELL)/TW, (y+(b_+1)/2*CELL)/TH))
    assert (len(cells)*6)//row*CELL < TH, 'sample sheet too small'
    me = bpy.data.meshes.new('probes'); me.from_pydata(vs, [], [(i*4,i*4+1,i*4+2,i*4+3) for i in range(len(vs)//4)]); me.update(); nn = np.empty(len(me.polygons)*3,'f4'); me.polygons.foreach_get('normal', nn); want = np.array([[(n[0],-n[2],n[1]) for n in N6]]*len(cells)).reshape(-1,3); bad = (nn.reshape(-1,3)*want).sum(1) < 0
    if bad.any(): me.flip_normals() if bad.all() else print('mixed normals!')
    me.uv_layers.new(name='A'); L = np.empty(len(me.loops),'i4'); me.loops.foreach_get('vertex_index', L); me.uv_layers['A'].data.foreach_set('uv', np.array(uv,'f4')[L].ravel()); g = bpy.data.materials.new('pg'); g.use_nodes = True; me.materials.append(g); po = bpy.data.objects.new('probes', me); s.collection.objects.link(po); po.visible_shadow = po.visible_diffuse = po.visible_glossy = False
    im2 = bpy.data.images.new('pr', TW, TH, float_buffer=True); im2.colorspace_settings.name = 'Linear Rec.709'; B.margin = 0; r = bake(po, im2, 320); q = np.arange(len(cells)*6); x, y = (q%row)*CELL, (q//row)*CELL; v = sum(r[y+j, x+i] for i in range(CELL) for j in range(CELL))/CELL**2; print('zero samples', int((v.sum(1) == 0).sum())); vol = np.zeros((len(P),6,3)); vol[cells] = v.reshape(-1,6,3); vol = vol.reshape(GZ,GY,GX,6,3); have = ok.reshape(GZ,GY,GX).copy()
    while not have.all(): # places inside furniture borrow from their neighbours
        acc = np.zeros_like(vol); cnt = np.zeros(have.shape)
        for ax in range(3):
            for d in (-1,1):
                m = np.roll(have, d, ax).copy(); idx = [slice(None)]*3; idx[ax] = 0 if d == 1 else -1; m[tuple(idx)] = False; acc += np.roll(vol, d, ax)*m[...,None,None]; cnt += m
        new = ~have & (cnt > 0); vol[new] = acc[new]/cnt[new][:,None,None]; have |= new
    q8 = np.round(np.sqrt(np.clip(vol/RANGE,0,1))*255).astype('u1'); open(OUT+'/light.bin','wb').write(zlib.compress(q8.transpose(3,4,0,1,2).tobytes(), 9)); print('grid', os.path.getsize(OUT+'/light.bin')//1024, 'KB', 'mean', vol.mean((0,1,2,3)).round(3))
for n in ('T','A'): sky.data.uv_layers.get(n) or sky.data.uv_layers.new(name=n)
ids = {n: i for i, n in enumerate(m[0] for m in J['mats'])}; ms = [(o.name, *pack.arrays(o, ['T','A'], lambda n: ids.get(n, 0))) for o in (room, sky)]; pack.write(OUT+'/room.bin', ms)
json.dump(dict(mats=[m[:5] for m in J['mats']], solids=J['solids'], pads=J['pads'], surf=J['surf'], spawn=J['spawn'], lamps=J['lamps'], size=J['size'], sun=[round(x,4) for x in light.SUN], grid=dict(n=[GX,GY,GZ], o=[X0,Y0,Z0], s=[round(x,5) for x in ST]), range=RANGE, props=json.load(open(HERE+'/dims.json'))), open(OUT+'/kitchen.json','w'), separators=(',',':')); print('done', round(time.time()-t0))
