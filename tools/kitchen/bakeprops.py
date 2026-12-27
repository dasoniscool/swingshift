# One shared texture for all props (colour x contact shade) and the packed meshes.  blender -b tools/kitchen/props.blend -P tools/kitchen/bakeprops.py -- [size]
import bpy, sys, os, time, json, math; import numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import pack, functools; print = functools.partial(print, flush=True); t0 = time.time(); SZ = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 4096; OUT = os.environ.get('PROPS_OUT', HERE+'/../../public/kitchen'); SC = float(os.environ.get('PROPS_SCALE', 1)); GAP = float(os.environ.get('PROPS_GAP', 9)) # the outdoor props are baked with the same script
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'GPU'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]
O = sorted([o for o in bpy.data.objects if o.type == 'MESH'], key=lambda o: o.name); 
for i, o in enumerate(O): o.location = ((i%11)*GAP, (i//11)*GAP, 0)
LAB = {m.name for m in bpy.data.materials if m.name.startswith('L_')}
def only(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
for o in O: # one at a time: together Blender packs tens of thousands of pieces at once and never finishes
    a = o.data.uv_layers.get('A') or o.data.uv_layers.new(name='A'); o.data.uv_layers.active = a; a.active_render = False; only(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=.004, area_weight=.4, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
print('unwrapped', round(time.time()-t0))
def areas(o):
    me = o.data; n = len(me.loops); uv = np.empty(n*2,'f4'); me.uv_layers['A'].data.foreach_get('uv', uv); return uv.reshape(-1,2), sum(p.area for p in me.polygons)
BIG = {'bin':.55,'bucket':.6,'stool':.8,'crate':.8,'melon':.8,'cookie':1.1,'egg':.8}
sq = [] # every prop keeps its own square of the sheet; its size follows the surface, small things and labels get more
for o in O:
    uv, A = areas(o); uv = uv-uv.min(0); s0 = float(uv.max()); uv /= s0; sq.append([A**.23*(1.3 if any(m and m.name in LAB for m in o.data.materials) else 1)*BIG.get(o.name, 1)*(1.25 if len(o.data.polygons) > 3000 else 1), o, uv, uv.max(0)])
sq.sort(key=lambda q: -q[0]*q[3][1])
def fit(k): # rows of rectangles, fullest first; k = scale
    free = [(0,0,1,1)]; out = []
    for w, o, uv, m in sq:
        W, H = w*k*m[0]+.0016, w*k*m[1]+.0016; best = min(((min(fw-W, fh-H), i) for i, (fx,fy,fw,fh) in enumerate(free) if fw >= W and fh >= H), default=None)
        if not best: return None
        x, y = free[best[1]][:2]; out.append((x, y)); nf = []
        for (fx,fy,fw,fh) in free: # maximal rectangles
            if x >= fx+fw or x+W <= fx or y >= fy+fh or y+H <= fy: nf.append((fx,fy,fw,fh)); continue
            if x > fx: nf.append((fx,fy,x-fx,fh))
            if x+W < fx+fw: nf.append((x+W,fy,fx+fw-x-W,fh))
            if y > fy: nf.append((fx,fy,fw,y-fy))
            if y+H < fy+fh: nf.append((fx,y+H,fw,fy+fh-y-H))
        free = [a for i, a in enumerate(nf) if not any(j != i and b[0] <= a[0] and b[1] <= a[1] and b[0]+b[2] >= a[0]+a[2] and b[1]+b[3] >= a[1]+a[3] and (a != b or j < i) for j, b in enumerate(nf))]
    return out
lo, hi = 0., 1.
for _ in range(9): k = (lo+hi)/2; r = fit(k); (lo, hi) = (k, hi) if r else (lo, k)
pos = fit(lo)
for (w, o, uv, m), (x, y) in zip(sq, pos): o.data.uv_layers['A'].data.foreach_set('uv', (uv*w*lo+np.array([x+.0008, y+.0008])).astype('f4').ravel())
bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active = O[0]; print('packed', round(time.time()-t0), 'texels per metre', round(SZ*lo, 1))
def own(o): n = len(o.data.vertices); c = np.empty(n*3,'f4'); o.data.vertices.foreach_get('co', c); (o.data.attributes.get('own') or o.data.attributes.new('own','FLOAT_VECTOR','POINT')).data.foreach_set('vector', c)
mid0 = {o.name: o for o in O}; D = []
for o in O: own(o); d = o.copy(); d.data = o.data.copy(); s.collection.objects.link(d); D.append(d); o.hide_render = True
bpy.ops.object.select_all(action='DESELECT'); [d.select_set(True) for d in D]; bpy.context.view_layer.objects.active = D[0]; bpy.ops.object.join(); J = bpy.context.object; J.data.uv_layers.active = J.data.uv_layers['A']; print('joined', round(time.time()-t0))
img = bpy.data.images.new('atlas', SZ, SZ, float_buffer=True); img.colorspace_settings.name = 'Linear Rec.709'
for m in bpy.data.materials:
    if not m.use_nodes: continue
    t = m.node_tree; n = t.nodes.new('ShaderNodeTexImage'); n.image = img; t.nodes.active = n; out = [x for x in t.nodes if x.type == 'OUTPUT_MATERIAL'][0]
    for x in [x for x in t.nodes if x.type == 'TEX_COORD']:
        q = t.nodes.new('ShaderNodeAttribute'); q.attribute_name = 'own'; [t.links.new(q.outputs['Vector'], l.to_socket) for l in list(x.outputs['Object'].links)]
    if 'BAKE' in t.nodes: t.links.new(t.nodes['BAKE'].outputs[0], out.inputs[0])
w = s.world or bpy.data.worlds.new('w'); s.world = w; w.light_settings.distance = 1.3; B = s.render.bake; B.margin = 6; B.use_clear = True; s.cycles.use_denoising = False
def bake(kind, n): s.cycles.samples = n; bpy.ops.object.bake(type=kind, use_clear=True); a = np.empty(SZ*SZ*4,'f4'); img.pixels.foreach_get(a); print(kind, round(time.time()-t0)); return a.reshape(SZ,SZ,4)
col = bake('EMIT', 4).copy(); ao = bake('AO', 96)[...,:1]; used = float((col[...,:3].sum(2) > 0).mean()); print('used', round(used,3))
c = np.clip(col[...,:3]*(.22+.78*np.clip(ao,0,1)**1.15), 0, 1); c = np.where(c <= .0031308, c*12.92, 1.055*np.maximum(c,1e-9)**(1/2.4)-.055)
o8 = bpy.data.images.new('atlas8', SZ, SZ); o8.colorspace_settings.name = 'Non-Color'; o8.pixels.foreach_set(np.concatenate([c, np.ones((SZ,SZ,1))], 2).astype('f4').ravel()); s.render.image_settings.file_format = 'WEBP'; s.render.image_settings.quality = 88; s.render.image_settings.color_mode = 'RGB'; s.view_settings.view_transform = 'Raw'; s.render.dither_intensity = 0; o8.save_render(OUT+'/props.webp', scene=s); print('atlas', os.path.getsize(OUT+'/props.webp')//1024, 'KB')
import mats; mats.M.clear(); 
P = {m.name: (m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value, m.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value) for m in bpy.data.materials if m.use_nodes and 'Principled BSDF' in m.node_tree.nodes}
mid = lambda n: int(round(P.get(n,(.5,0))[0]*127))+(128 if P.get(n,(.5,0))[1] > .5 else 0) # 7 bits of roughness, 1 bit of metal
ms = []; dims = {}
for o in O: a = pack.arrays(o, ['A'], mid); a[0][:] *= SC; ms.append((o.name, *a)); lo, hi = a[0].min(0), a[0].max(0); dims[o.name] = [round(float(v),3) for v in (*lo, *hi)]
if os.environ.get('PROPS_LO'): # a light version of each for far away, called name~
    for o in O:
        n = len(o.data.polygons); k = max(float(os.environ['PROPS_LO']), min(1, 900/max(n,1))); d = o.copy(); d.data = o.data.copy(); s.collection.objects.link(d); d.modifiers.clear(); m = d.modifiers.new('d','DECIMATE'); m.ratio = k; e = d.evaluated_get(bpy.context.evaluated_depsgraph_get()); d.data = bpy.data.meshes.new_from_object(e); d.modifiers.clear(); a = pack.arrays(d, ['A'], mid); a[0][:] *= SC; ms.append((o.name+'~', *a))
pack.write(OUT+'/props.bin', ms); json.dump(dims, open(os.environ.get('PROPS_DIMS', HERE+'/dims.json'),'w')); print('done', round(time.time()-t0))
