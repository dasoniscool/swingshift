# Builds every prop, gives them one shared texture and writes public/kitchen/props.glb + props.webp + a list of sizes.  blender -b -P tools/kitchen/buildprops.py -- [--quick]
import bpy, sys, os, json, time, math; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); t0 = time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
import mats; from mats import *; import kprops as props
quick = '--quick' in sys.argv; OUT = HERE+'/../../public/kitchen'; os.makedirs(OUT, exist_ok=True); all_materials(); obs = {}
only = [a for a in sys.argv[sys.argv.index('--')+1:] if not a.startswith('--')] if '--' in sys.argv else []
for n, f in props.P.items():
    if only and n not in only: continue
    try: o = join(n, f())
    except Exception as e: import traceback; print('FAILED', n, e); traceback.print_exc(limit=3); continue
    for k in [u.name for u in o.data.uv_layers if u.name != 'L']: o.data.uv_layers.remove(o.data.uv_layers[k])
    obs[n] = o
print('built', len(obs), 'in', round(time.time()-t0, 1), 's; tris', sum(len(p.vertices)-2 for o in obs.values() for p in o.data.polygons)); print(' '.join('%s:%d' % (n, sum(len(p.vertices)-2 for p in o.data.polygons)) for n, o in obs.items()))
i = 0
for n, o in obs.items(): o.location = ((i%10)*6, (i//10)*7, 0); i += 1
bpy.ops.wm.save_as_mainfile(filepath=HERE+'/props.blend')
