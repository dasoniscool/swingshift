# Preview pictures of the bare room.  blender -b tools/kitchen/room.blend -P tools/kitchen/roomshot.py -- <folder> 0 2 ...
import bpy, sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import light; from mathutils import Vector
a = sys.argv[sys.argv.index('--')+1:]; s = bpy.context.scene; light.setup(s)
V = [((22,3,26),(-10,12,-12),24),((-34,20,26),(10,9,-14),22),((-4,16,2),(6,14,-31),20),((2,2.4,27.5),(-16,8,0),20),((14,16,-16),(-18,9,16),20),((-20,14.5,-12),(39,9,0),22),((34,24,-10),(-10,4,14),18),((-10,3,-17),(20,8,-20),18)]
s.render.resolution_x, s.render.resolution_y = 1120, 630; s.cycles.samples = 40; s.cycles.use_denoising = True; s.cycles.max_bounces = 5; s.view_settings.view_transform = 'AgX'; s.view_settings.look = 'AgX - Medium High Contrast'; s.render.image_settings.file_format = 'JPEG'
cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); s.collection.objects.link(cam); s.camera = cam
for k in map(int, a[1:]): p, t, f = V[k]; p, t = [Vector((q[0],-q[2],q[1])) for q in (p, t)]; cam.location = p; cam.rotation_euler = (t-p).to_track_quat('-Z','Y').to_euler(); cam.data.lens = f; s.render.filepath = '%s/room%d.jpg' % (a[0], k); bpy.ops.render.render(write_still=True)
