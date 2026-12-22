# Contact sheets of the props.  blender -b tools/kitchen/props.blend -P tools/kitchen/propsheet.py -- <folder> [part/of] [names]
import bpy, sys, math; from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]; out = a[0]; k, of = map(int, (a[1] if len(a) > 1 else '1/1').split('/')); names = a[2:]
s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'GPU'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]
O = [o for o in bpy.data.objects if o.type == 'MESH' and (not names or o.name in names)]; n = math.ceil(len(O)/of); show = O[(k-1)*n:k*n]; cols = 8
for o in bpy.data.objects: o.hide_render = o not in show
for i, o in enumerate(show):
    z = max(o.dimensions); o.scale = (2/z,)*3; o.rotation_euler = (0, 0, math.radians(-24)); bpy.context.view_layer.update(); bb = [o.matrix_world@Vector(c) for c in o.bound_box]; c = sum(bb, Vector())/8; o.location += Vector(((i%cols)*2.5, -(i//cols)*3.1, 0))-Vector((c.x, c.y, 0))
rows = math.ceil(len(show)/cols)
bpy.ops.mesh.primitive_plane_add(size=80); g = bpy.context.object; m = bpy.data.materials.new('g'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.32,.34,.36,1); g.data.materials.append(m)
l = bpy.data.lights.new('s', 'SUN'); l.energy = 3; l.angle = .15; lo = bpy.data.objects.new('s', l); lo.rotation_euler = (.75, .3, .5); s.collection.objects.link(lo); w = s.world = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.62,.75,1,1); w.node_tree.nodes['Background'].inputs[1].default_value = .75
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = cols*2.5+.4; cx = (cols-1)*1.25; cy = -(rows-1)*1.55; cam.rotation_euler = (math.radians(52), 0, 0); d = Vector((0, -math.sin(math.radians(52)), math.cos(math.radians(52)))); cam.location = Vector((cx, cy, .7))+d*40
s.render.resolution_x = 1600; s.render.resolution_y = int(1600*(rows*3.1*math.cos(math.radians(52))+2.4)/(cols*2.5+.4)); s.cycles.samples = 48; s.cycles.use_denoising = True; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.image_settings.file_format = 'JPEG'; s.render.filepath = '%s/sheet%d.jpg' % (out, k); bpy.ops.render.render(write_still=True); print('SHEET', k, [o.name for o in show])
