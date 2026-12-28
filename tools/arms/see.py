# Pictures of the military models: blender -b --factory-startup -P tools/arms/see.py -- <folder> <what> [names]
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
bpy.ops.wm.read_factory_settings(use_empty=True); fmats(); a = sys.argv[sys.argv.index('--')+1:]; out, what = a[0], a[1]; only = a[2:]
import time; t0 = time.time(); m = __import__(what)
if only and hasattr(m,'KIND'): m.KIND = {k: v for k, v in m.KIND.items() if k in only}
names = m.build(); print('BUILT', round(time.time()-t0), 's', names, tris([o for o in bpy.data.objects if o.type == 'MESH']))
hide = ('MagBig','MagQuick','StockLight','StockHeavy','Far')
for o in bpy.data.objects:
    if o.name.endswith(hide): o.hide_render = True
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.samples = 6; s.render.use_persistent_data = True; s.cycles.use_denoising = True; s.render.resolution_x, s.render.resolution_y = getattr(m,'RES',(900,394)); w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.50,.56,.64,1); w.node_tree.nodes['Background'].inputs[1].default_value = .8; s.view_settings.view_transform = 'AgX'
for loc, e, sz in (((1.2,.4,1.4),60,.8),((-1.0,-.6,.9),30,.7),((.3,1.4,.2),26,.4)): l = bpy.data.lights.new('l','AREA'); l.energy = e; l.size = sz; o = bpy.data.objects.new('l',l); o.location = loc; o.rotation_euler = (Vector((0,.15,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler(); C().collection.objects.link(o)
cam = bpy.data.objects.new('c',bpy.data.cameras.new('c')); C().collection.objects.link(cam); s.camera = cam; cam.data.lens = getattr(m,'LENS',70)
import importlib; views = getattr(m,'VIEWS',[((1.30,-.06,.42),(0,.13,.0)),((-.62,-.52,.42),(0,.06,.02))])
for n in only or names:
    for q in names: 
        for o in [bpy.data.objects[q], *bpy.data.objects[q].children_recursive]: o.hide_render = q != n or o.name.endswith(hide)
    for i, (p, t) in enumerate(getattr(m,'VIEW',{}).get(n,views)): cam.location = p; cam.rotation_euler = (Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); s.render.filepath = f'{out}/{n}{i}.png'; bpy.ops.render.render(write_still=True)
print("PICTURES", round(time.time()-t0), "s")
