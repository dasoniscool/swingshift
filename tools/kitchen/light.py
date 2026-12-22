# Sun, sky and lamps of the kitchen, shared by the preview and the bake. Game coordinates.
import bpy, math, json, os; from mathutils import Vector
SUN = Vector((-.45,-.38,.80)).normalized() # direction the light travels in game coordinates: in through the north window, west, down, south
def gpu(s):
    s.render.engine = 'CYCLES'; s.cycles.device = 'GPU'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d, 'use', d.type == 'OPTIX') for d in p.devices]
def setup(s, sun=True):
    gpu(s); l = bpy.data.lights.new('sun','SUN'); l.energy = 9; l.color = (1,.86,.66); l.angle = .01; o = bpy.data.objects.new('sun', l); d = Vector((SUN.x,-SUN.z,SUN.y)); o.rotation_euler = d.to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o)
    w = s.world = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55,.74,1,1); w.node_tree.nodes['Background'].inputs[1].default_value = 2.2
    for loc, size, rot in (((13,23.7,-31.4),(18,14.6),(math.pi/2,0,0)),((-39.4,22,12),(18,16),(math.pi/2,0,-math.pi/2))): # daylight through the two windows
        a = bpy.data.lights.new('win','AREA'); a.shape = 'RECTANGLE'; a.size, a.size_y = size; a.energy = 9000; a.color = (.72,.85,1); q = bpy.data.objects.new('win', a); q.location = (loc[0],-loc[2],loc[1]); n = Vector((0,-1,-.15)) if abs(loc[0]) < 30 else Vector((1,0,-.15)); q.rotation_euler = n.to_track_quat('-Z','Z').to_euler(); s.collection.objects.link(q); q.visible_camera = False
    R = json.load(open(os.path.dirname(os.path.abspath(__file__))+'/room.json'))
    for x, y, z, r in R['lamps']: a = bpy.data.lights.new('lamp','POINT'); a.energy = 2600*(r/2.6)**1.6; a.color = (1,.70,.40); a.shadow_soft_size = r*.3; q = bpy.data.objects.new('lamp', a); q.location = (x,-z,y-.4); s.collection.objects.link(q)
    a = bpy.data.lights.new('fill','AREA'); a.shape = 'RECTANGLE'; a.size, a.size_y = 60, 46; a.energy = 9000; a.color = (1,.93,.82); q = bpy.data.objects.new('fill', a); q.location = (0,0,33.6); s.collection.objects.link(q); q.visible_camera = False
    return o
