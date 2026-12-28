# Builds one part of the military set and writes it to public/ffa/:  blender -b --factory-startup -P tools/arms/build.py -- rifles|pistols|parts|hands
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import time; t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); fmats(); what = sys.argv[sys.argv.index('--')+1]; what, _, one = what.partition(':'); mod = __import__(what)
if one: mod.KIND = {one: mod.KIND[one]}; 
names = mod.build(); print('MODELLED', round(time.time()-t0,1)); what = one.lower() or what; ALT = ('MagBig','MagQuick','StockLight','StockHeavy','Far'); bpy.context.view_layer.update()
for n in names:
    all_ = gather(bpy.data.objects[n]); main = [o for o in all_ if not o.name.endswith(ALT)]; shade(main, 13 if what in ('skarn','cairn','heron','stoat','magpie','anvil') else 20, .16 if what == 'trooper' else .060)
    for o in all_:
        if o not in main: shade([o], 12)
print('SHADED', round(time.time()-t0,1))
if mod.__name__ in ('rifles','pistols','long','side'): # one light piece for the hands of the others
    for n in names:
        L = [o for o in gather(bpy.data.objects[n]) if not o.name.endswith(ALT)]; D = []
        for o in L: q = o.copy(); q.data = o.data.copy(); C().collection.objects.link(q); mw = o.matrix_world.copy(); q.parent = None; q.matrix_world = mw; D.append(q)
        bpy.context.view_layer.update(); f = join(n+'Far',D); apply(f,True); d = f.modifiers.new('d','DECIMATE'); d.ratio = min(1,2600/tris([f])); mods(f); attach(f,bpy.data.objects[n]); print('FAR',n,tris([f]))
print('LIGHT', round(time.time()-t0,1)); export(names, ROOT+'/public/ffa/%s.glb' % what); print('MADE', what, tris([o for o in bpy.data.objects if o.type == 'MESH']), 'triangles', os.path.getsize(ROOT+'/public/ffa/%s.glb' % what)//1024, 'KB', round(time.time()-t0), 's')
