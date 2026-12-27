# Builds the desert props into dprops.blend.  blender -b -P tools/outside/dbuildprops.py -- [names]      (with DPREVIEW=<file> also a contact sheet)
import bpy, sys, os, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True)
import dprops; from dprops import *; desert_materials(); obs = {}; only = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; M['crustc'] = M['walnut']
PT = os.environ.get('DPART'); PT = PT and [int(q) for q in PT.split('/')] # DPART=1/3: every third prop, so that several can run side by side
for k_, (n, f) in enumerate(dprops.P.items()):
    if only and n not in only or PT and k_%PT[1] != PT[0]: continue
    t1 = time.time()
    before = set(bpy.data.objects)
    try: o = join(n, [q for q in f() if q])
    except Exception as e: import traceback; print('FAILED', n, e); traceback.print_exc(limit=-3); [bpy.data.objects.remove(q) for q in set(bpy.data.objects)-before]; continue
    for k in [u.name for u in o.data.uv_layers if u.name != 'L']: o.data.uv_layers.remove(o.data.uv_layers[k])
    z = min(v.co.z for v in o.data.vertices); o.data.transform(Matrix.Translation((0,0,-z))); obs[n] = o; time.time()-t1 > 2 and print('SLOW', n, round(time.time()-t1,1), flush=True)
for o in list(bpy.data.objects):
    if o.name not in obs: bpy.data.objects.remove(o)
T = {n: sum(len(p.vertices)-2 for p in o.data.polygons) for n, o in obs.items()}; print('\nBUILT', len(obs), 'in', round(time.time()-t0,1), 's; tris', sum(T.values())); print('TRIS', flush=True, end=' '); print(' '.join('%s:%d' % q for q in sorted(T.items(), key=lambda q: -q[1])))
if os.environ.get('DPREVIEW'):
    n = len(obs); W = math.ceil(math.sqrt(n*1.6)); G = 12.5
    for i, o in enumerate(obs.values()): o.location = ((i%W)*G, -(i//W)*G*.9, 0); o.rotation_euler = (0,0,.45)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'GPU'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d,'use',d.type == 'OPTIX') for d in p.devices]; s.cycles.samples = 7; s.cycles.max_bounces = 3; s.cycles.use_denoising = True
    w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55,.65,.8,1); w.node_tree.nodes['Background'].inputs[1].default_value = .7; l = bpy.data.lights.new('l','SUN'); l.energy = 3.2; l.angle = .03; lo = bpy.data.objects.new('l',l); lo.rotation_euler = (.75,.25,.5); s.collection.objects.link(lo); bpy.ops.mesh.primitive_plane_add(size=900); fl = bpy.data.materials.new('fl'); fl.use_nodes = True; fl.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.55,.38,.2,1); bpy.context.object.data.materials.append(fl)
    rows = math.ceil(n/W); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = W*G; cam.location = ((W-1)*G/2, -(rows-1)*G*.45-120, 90); cam.rotation_euler = (math.radians(55),0,0); cam.data.clip_end = 900; s.render.resolution_x = 1500; s.render.resolution_y = int(1500*(rows*.9*.82+.55)/W); s.render.image_settings.file_format = 'JPEG'; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.filepath = os.environ['DPREVIEW']; bpy.ops.render.render(write_still=True)
else:
    for i, o in enumerate(obs.values()): o.location = ((i%10)*18, (i//10)*18, 0)
    bpy.ops.wm.save_as_mainfile(filepath=HERE+'/dprops.blend')
