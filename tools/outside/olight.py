# Sun and sky of the outdoor maps, shared by the preview and the bake. Game coordinates.
import bpy, math, sys, os, json; from mathutils import Vector; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))+'/../kitchen'); from light import gpu
SUNS = dict(street=(-.42,-.80,-.47), garden=(.50,-.72,-.42), desert=(.56,-.58,-.60), colosseum=(-.42,-.56,-.72)); COL = (1.,.90,.74); WARM = dict(desert=((1.,.86,.64),5.2,(.80,.78,.78),(.42,.62,.95),(.16,.38,.92),1.0), colosseum=((1.,.77,.50),5.4,(1.,.70,.42),(.62,.62,.78),(.26,.42,.80),1.0)) # sun colour, sun strength, sky at the edge, a little higher, overhead, strength
def setup(s, name, E=5.):
    gpu(s); q_ = WARM.get(name); E = q_[1] if q_ else E; v = Vector(SUNS[name]).normalized(); l = bpy.data.lights.new('sun','SUN'); l.energy = E; l.color = q_[0] if q_ else COL; l.angle = .02; o = bpy.data.objects.new('sun', l); o.rotation_euler = Vector((v.x,-v.z,v.y)).to_track_quat('-Z','Y').to_euler(); s.collection.objects.link(o)
    w = s.world = bpy.data.worlds.new('w'); w.use_nodes = True; t = w.node_tree; N = t.nodes; L = t.links; c = N.new('ShaderNodeTexCoord'); x = N.new('ShaderNodeSeparateXYZ'); r = N.new('ShaderNodeValToRGB'); L.new(c.outputs['Generated'], x.inputs[0]); L.new(x.outputs[2], r.inputs[0]); e = r.color_ramp.elements; e[0].position = 0; e[0].color = (.62,.80,1,1); e[1].position = .6; e[1].color = (.20,.46,.98,1); L.new(r.outputs[0], N['Background'].inputs[0]); N['Background'].inputs[1].default_value = 1.05
    if q_: e[0].color = (*q_[2],1); e[1].color = (*q_[4],1); k = e.new(.16); k.color = (*q_[3],1); N['Background'].inputs[1].default_value = q_[5]
    J = json.load(open(os.path.dirname(os.path.abspath(__file__))+'/%s.json' % name))
    for x, y, z, e in J['lamps']: a = bpy.data.lights.new('lamp','POINT'); a.energy = e; a.color = (1,.76,.48); a.shadow_soft_size = .25; q = bpy.data.objects.new('lamp', a); q.location = (x,-z,y-.45); s.collection.objects.link(q)
    return o, v
