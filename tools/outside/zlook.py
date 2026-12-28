# Contact sheet of zoo animals and props.  blender -b --factory-startup -P zlook.py -- out.jpg columns names...   (ZTURN=angle, ZQUICK=2 coarse, ZCM=height of a cell in cm)
import bpy, sys, os, time; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); bpy.ops.wm.read_factory_settings(use_empty=True); 
import zkit, zprops; from zkit import *; a = sys.argv[sys.argv.index('--')+1:]; zprops.materials_(); T = []; col = int(a[1]); names = a[2:]; turn_ = float(os.environ.get('ZTURN', .75))
if names[0].startswith('@'): i, n = map(int, names[0][1:].split('/')); names = list(zprops.P)[i::n]
for n in names:
    t = time.time(); before = set(bpy.data.objects)
    try: o = join(n, [q for q in zprops.P[n]() if q])
    except Exception as e: import traceback; print('FAILED', n, e); traceback.print_exc(limit=-3); [bpy.data.objects.remove(q) for q in set(bpy.data.objects)-before]; continue
    for q in set(bpy.data.objects)-before-{o}: bpy.data.objects.remove(q)
    c = np.empty(len(o.data.vertices)*3,'f4'); o.data.vertices.foreach_get('co', c); c = c.reshape(-1,3); lo, hi = c.min(0), c.max(0); tr = sum(len(p.vertices)-2 for p in o.data.polygons); print('ANIMAL %s tris %d size %s cm %.1fs' % (n, tr, np.round((hi-lo)/U).astype(int), time.time()-t), flush=True); at = o.data.attributes.new('own','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector', c.ravel()); s_ = 10/max((hi-lo).max(),1e-3); mid = (lo+hi)/2; o.data.transform(Matrix.Translation((-mid[0],-mid[1],-lo[2]))); o.scale = (s_,)*3; T.append(o)
for m in bpy.data.materials: # patterns stick to the animal, not to its scaled copy
    if m.use_nodes:
        for x in [x for x in m.node_tree.nodes if x.type == 'TEX_COORD']:
            q = m.node_tree.nodes.new('ShaderNodeAttribute'); q.attribute_name = 'own'; [m.node_tree.links.new(q.outputs['Vector'], l.to_socket) for l in list(x.outputs['Object'].links)]
G = 12.; rows = math.ceil(len(T)/col)
for i, o in enumerate(T): o.location = ((i%col)*G, -(i//col)*G*1.25, 0); o.rotation_euler = (0,0,turn_)
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'GPU'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d,'use',d.type == 'OPTIX') for d in p.devices]; s.cycles.samples = 10; s.cycles.max_bounces = 3; s.cycles.use_denoising = True
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.6,.72,.9,1); w.node_tree.nodes['Background'].inputs[1].default_value = .8; l = bpy.data.lights.new('l','SUN'); l.energy = 3.4; l.angle = .05; lo = bpy.data.objects.new('l',l); lo.rotation_euler = (.7,.35,.3); s.collection.objects.link(lo); bpy.ops.mesh.primitive_plane_add(size=900); fl = bpy.data.materials.new('fl'); fl.use_nodes = True; fl.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.32,.42,.22,1); bpy.context.object.data.materials.append(fl)
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = col*G; cam.data.clip_end = 900; el = math.radians(22); s.render.resolution_x = int(os.environ.get('ZW',1600)); hh = (rows-1)*1.25*G*math.sin(el)+11.5*math.cos(el)+5; asp = hh/(col*G)
for i, o in enumerate(T): o.location.y = -(i//col)*G*1.25/math.sin(el)*.75
hh = (rows-1)*1.25*G*.75+11.*math.cos(el)+4; s.render.resolution_y = int(s.render.resolution_x*hh/(col*G)); cz = Vector(((col-1)*G/2, 0, 0)); f = Vector((0, math.cos(el), -math.sin(el))); up = Vector((0, math.sin(el), math.cos(el))); mid = (11.*math.cos(el)-(rows-1)*1.25*G*.75)/2-.6; cam.location = cz+up*mid-f*300; cam.rotation_euler = (math.pi/2-el,0,0)
if cam.data.ortho_scale and s.render.resolution_y > s.render.resolution_x: cam.data.ortho_scale = hh
s.render.image_settings.file_format = 'JPEG'; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.filepath = a[0]; bpy.ops.render.render(write_still=True)
