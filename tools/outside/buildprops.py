# Builds every outdoor prop into props.blend.  blender -b -P tools/outside/buildprops.py -- [names]
import bpy, sys, os, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True)
import oprops; from oprops import *; more_materials(); obs = {}; only = sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
M['crustc'] = M['walnut']
for n, f in oprops.P.items():
    if only and n not in only: continue
    before = set(bpy.data.objects)
    try: o = join(n, [q for q in f() if q])
    except Exception as e: import traceback; print('FAILED', n, e); traceback.print_exc(limit=-3); [bpy.data.objects.remove(q) for q in set(bpy.data.objects)-before]; continue
    for k in [u.name for u in o.data.uv_layers if u.name != 'L']: o.data.uv_layers.remove(o.data.uv_layers[k])
    z = min(v.co.z for v in o.data.vertices); o.data.transform(Matrix.Translation((0,0,-z))); obs[n] = o
for o in list(bpy.data.objects):
    if o.name not in obs: bpy.data.objects.remove(o)
T = {n: sum(len(p.vertices)-2 for p in o.data.polygons) for n, o in obs.items()}; print('BUILT', len(obs), 'in', round(time.time()-t0,1), 's; tris', sum(T.values())); print('TRIS', ' '.join('%s:%d' % q for q in sorted(T.items(), key=lambda q: -q[1])))
for i, o in enumerate(obs.values()): o.location = ((i%10)*18, (i//10)*18, 0)
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/props.blend')
