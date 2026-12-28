# Light of an outdoor map: sky, bounced sun and lamps as a light map, plus a grid of light samples. The direct sun is added by the game.  blender -b tools/outside/<map>.blend -P tools/outside/bakeworld.py -- <map> <size> <samples> [room|grid|mesh|all]
import bpy, sys, os, time, json, zlib, functools; import numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); sys.path.insert(0, HERE+'/../kitchen'); import pack, olight; print = functools.partial(print, flush=True); t0 = time.time()
a = sys.argv[sys.argv.index('--')+1:]; NAME = a[0]; SZ = int(a[1]); NS = int(a[2]); WHAT = a[3] if len(a) > 3 else 'all'; TMP = os.environ['BAKE_TMP']; OUT = HERE+'/../../public/'+NAME; os.makedirs(OUT, exist_ok=True); s = bpy.context.scene; sun, SUN = olight.setup(s, NAME); J = json.load(open(HERE+'/%s.json' % NAME)); room = bpy.data.objects['Room']; RANGE = 2. if NAME == 'snow' else 8. # the brightest light that is kept; low for a dim map, or wide snow gets blotches of colour
for n in ('Glass','Leaves'):
    if n in bpy.data.objects: bpy.data.objects[n].hide_render = True
others = [o for o in bpy.data.objects if o.type == 'LIGHT' and o != sun]; world = s.world.node_tree.nodes['Background']; w0 = world.inputs[1].default_value; B = s.render.bake; B.use_pass_color = False; B.margin = 0; B.margin_type = 'ADJACENT_FACES'; s.cycles.use_denoising = False; s.cycles.max_bounces = 4; s.cycles.diffuse_bounces = 4; s.cycles.sample_clamp_indirect = 5; s.cycles.caustics_reflective = False; s.render.use_persistent_data = False; s.cycles.use_auto_tile = True; s.cycles.tile_size = 1024
for n in ('glow','bulb','lampW','lit','tR','glowW','glowG','glowB','glowP'):
    if n in bpy.data.materials: bpy.data.materials[n].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0
def bake(o, img, n):
    for m in {m for m in o.data.materials if m}: t = m.node_tree; x = t.nodes.get('BK') or t.nodes.new('ShaderNodeTexImage'); x.name = 'BK'; x.image = img; t.nodes.active = x
    o.data.uv_layers.active = o.data.uv_layers['A']; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; s.cycles.samples = n; r = 0
    for su in (False, True):
        sun.hide_render = not su; [setattr(q, 'hide_render', su) for q in others]; world.inputs[1].default_value = 0 if su else w0; B.use_pass_direct = not su; B.use_pass_indirect = True; bpy.ops.object.bake(type='DIFFUSE', use_clear=True); p = np.empty(img.size[0]*img.size[1]*4,'f4'); img.pixels.foreach_get(p); r = r+p.reshape(img.size[1], img.size[0], 4)[...,:3]; print('  pass', 'sun' if su else 'rest', round(time.time()-t0))
    return r
if WHAT in ('all','room'):
    img = bpy.data.images.new('lm', SZ, SZ, float_buffer=True); img.colorspace_settings.name = 'Linear Rec.709'; lm = bake(room, img, NS); B.use_pass_direct = B.use_pass_indirect = False; s.cycles.samples = 1; G = []
    for k in ('POSITION','NORMAL'): B.normal_space = 'OBJECT'; bpy.ops.object.bake(type=k, use_clear=True, margin=0); p = np.empty(SZ*SZ*4,'f4'); img.pixels.foreach_get(p); G.append(p.reshape(SZ,SZ,4)[...,:3].copy())
    os.makedirs(TMP+'/'+NAME, exist_ok=True); np.savez(TMP+'/'+NAME+'/lm.npz', lm=lm.astype('f2'), pos=G[0].astype('f4'), nor=(G[1]*2-1).astype('f2')); print('baked', round(time.time()-t0))
X, Z, H = J['size']; stp = J.get('step', [2.,1.5,2.]); X0, Y0, Z0 = -X-1., .55, -Z-1.; GX, GZ, GY = int(2*(X+1)/stp[0])+1, int(2*(Z+1)/stp[2])+1, int((H-Y0)/stp[1])+1; ST = (2*(X+1)/(GX-1), stp[1], 2*(Z+1)/(GZ-1))
if WHAT in ('all','grid'):
    N6 = [(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]; P = np.array([(X0+i*ST[0], Y0+j*ST[1], Z0+k*ST[2]) for k in range(GZ) for j in range(GY) for i in range(GX)]); ok = np.ones(len(P),bool)
    for q in J['solids']:
        if 'b' in q and max(q['b'][1]-q['b'][0],q['b'][5]-q['b'][4]) < 300 and not (q['b'][3] >= 39): b = q['b']; e = .1; ok &= ~((P[:,0] > b[0]-e) & (P[:,0] < b[1]+e) & (P[:,1] > b[2]-e) & (P[:,1] < b[3]+e) & (P[:,2] > b[4]-e) & (P[:,2] < b[5]+e))
    if J.get('ground'): # inside sculptures and under the sand
        F = np.load(HERE+'/%s_fields.npz' % NAME); hg, o, h_ = F['hg'], F['o'], float(F['h']); u, w = np.clip((P[:,0]-o[0])/h_,0,hg.shape[0]-1.001), np.clip((P[:,2]-o[1])/h_,0,hg.shape[1]-1.001); i, k = u.astype(int), w.astype(int); a, b = u-i, w-k; ok &= P[:,1] > (hg[i,k]*(1-a)+hg[i+1,k]*a)*(1-b)+(hg[i,k+1]*(1-a)+hg[i+1,k+1]*a)*b+.12
        for q in J['solids']:
            if 'f' not in q: continue
            d = F['d%d' % q['f']]; f = J['fields'][q['f']]; cs, sn = np.cos(q['r'][1]), np.sin(q['r'][1]); x, y, z = P[:,0]-q['p'][0], P[:,1]-q['p'][1], P[:,2]-q['p'][2]; g = [(v+q['s'][m]/2)/f['h'] for m, v in enumerate((x*cs-z*sn, y, x*sn+z*cs))]; inn = np.all([(v >= 0) & (v <= d.shape[m]-1) for m, v in enumerate(g)],0); g = [np.round(v[inn]).astype(int) for v in g]; ok[np.flatnonzero(inn)[d[g[0],g[1],g[2]] < .15/f['b']*127]] = False
    for r0, r1, y0, y1 in J.get('rings', []): rr = np.hypot(P[:,0], P[:,2]); ok &= ~((rr > r0-.1) & (rr < r1+.1) & (P[:,1] > y0-.1) & (P[:,1] < y1+.1)) # round walls and stands
    cells = np.flatnonzero(ok); print('samples', len(cells), 'of', len(P), (GX,GY,GZ)); h = .004; CELL = 2; TW = 1024 if len(cells) < 40000 else 2048; row = TW//CELL; TH = 2**int(np.ceil(np.log2(((len(cells)*6)//row+1)*CELL))); vs, uv = [], []; q = np.arange(len(cells)*6); 
    for f, n in enumerate(N6):
        n = np.array(n, float); u = np.array([0,1,0.]) if abs(n[1]) < .5 else np.array([1,0,0.]); v = np.cross(n, u); K = np.arange(len(cells))*6+f; x, y = (K%row)*CELL, (K//row)*CELL; c = P[cells]+n*h; w = np.stack([c+(u*i+v*j)*h for i, j in ((-1,-1),(1,-1),(1,1),(-1,1))],1); vs.append(np.stack([w[...,0],-w[...,2],w[...,1]],-1)); uv.append(np.stack([np.stack([(x+(i+1)/2*CELL)/TW,(y+(j+1)/2*CELL)/TH],-1) for i, j in ((-1,-1),(1,-1),(1,1),(-1,1))],1))
    vs, uv = np.concatenate(vs).reshape(-1,3), np.concatenate(uv).reshape(-1,2); me = bpy.data.meshes.new('probes'); me.from_pydata(vs, [], np.arange(len(vs)).reshape(-1,4)); me.update(); nn = np.empty(len(me.polygons)*3,'f4'); me.polygons.foreach_get('normal', nn); want = np.repeat(np.array([(n[0],-n[2],n[1]) for n in N6],float), len(cells), 0); bad = (nn.reshape(-1,3)*want).sum(1) < 0; print('turned', int(bad.sum()), 'of', len(bad))
    me.uv_layers.new(name='A'); L = np.empty(len(me.loops),'i4'); 
    if bad.any(): me.flip_normals(); assert bad.all()
    me.loops.foreach_get('vertex_index', L); me.uv_layers['A'].data.foreach_set('uv', uv.astype('f4')[L].ravel()); g = bpy.data.materials.new('pg'); g.use_nodes = True; me.materials.append(g); po = bpy.data.objects.new('probes', me); s.collection.objects.link(po); po.visible_shadow = po.visible_diffuse = po.visible_glossy = False
    im2 = bpy.data.images.new('pr', TW, TH, float_buffer=True); im2.colorspace_settings.name = 'Linear Rec.709'; r = bake(po, im2, 256); x, y = (q%row)*CELL, (q//row)*CELL; v = sum(r[y+j, x+i] for i in range(CELL) for j in range(CELL))/CELL**2; vol = np.zeros((len(P),6,3)); vol[cells] = v.reshape(-1,6,3); vol = vol.reshape(GZ,GY,GX,6,3); have = ok.reshape(GZ,GY,GX).copy()
    while not have.all(): # places inside walls borrow from their neighbours
        acc = np.zeros_like(vol); cnt = np.zeros(have.shape)
        for ax in range(3):
            for d in (-1,1): m = np.roll(have, d, ax).copy(); idx = [slice(None)]*3; idx[ax] = 0 if d == 1 else -1; m[tuple(idx)] = False; acc += np.roll(vol, d, ax)*m[...,None,None]; cnt += m
        new = ~have & (cnt > 0); vol[new] = acc[new]/cnt[new][:,None,None]; have |= new
    q8 = np.round(np.sqrt(np.clip(vol/RANGE,0,1))*255).astype('u1'); open(OUT+'/light.bin','wb').write(zlib.compress(q8.transpose(3,4,0,1,2).tobytes(), 9)); print('grid', os.path.getsize(OUT+'/light.bin')//1024, 'KB', 'mean', vol.mean((0,1,2,3)).round(3), round(time.time()-t0))
if WHAT in ('all','mesh'):
    ids = {n: i for i, n in enumerate(m[0] for m in J['mats'])}; ids.update({'leaf%d'%i: i for i in range(8)}); ms = [(n, *pack.arrays(bpy.data.objects[n], ['T','A'], lambda n: ids.get(n, 0))) for n in ('Room','Glass','Leaves') if n in bpy.data.objects]; pack.write(OUT+'/room.bin', ms)
    json.dump({**{k: v for k, v in J.items() if k != 'mats'}, **dict(mats=[m[:5] for m in J['mats']], sun=[round(x,4) for x in SUN], grid=dict(n=[GX,GY,GZ], o=[X0,Y0,Z0], s=[round(x,5) for x in ST]), range=RANGE)}, open(OUT+'/map.json','w'), separators=(',',':'))
print('done', WHAT, round(time.time()-t0))
