# Snowflakes, modelled and lit: 16 of them in one picture (public/snow/flakes.webp). Single stars, stars stuck together, fluffy clumps.  blender -b --factory-startup -P tools/outside/flakes.py -- <scratch folder>
import bpy, bmesh, math, random, sys, os; from mathutils import Matrix, Vector
OUT = sys.argv[sys.argv.index('--')+1]; HERE = os.path.dirname(os.path.abspath(__file__)); R = random.Random(8); s = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
def bar(bm, M, a, b, w, h): # a needle of ice: thicker in the middle, pointed at the end
    d = b-a; L = d.length; X = d.normalized(); Y = Vector((-X.y, X.x, 0)); Z = Vector((0,0,1)); ring = []
    for t, k in ((0,.75),(.35,1),(.8,.8),(1,.12)): p = a+d*t; ring.append([bm.verts.new(M@(p+Y*w*k*u+Z*h*k*v)) for u, v in ((1,0),(.45,1),(-.45,1),(-1,0),(-.45,-1),(.45,-1))])
    for r, q in zip(ring, ring[1:]):
        for i in range(6): bm.faces.new((r[i], r[(i+1)%6], q[(i+1)%6], q[i]))
    bm.faces.new(ring[0][::-1]); bm.faces.new(ring[-1])
def plate(bm, M, r, h): v = [[bm.verts.new(M@Vector((math.cos(i*math.pi/3)*r, math.sin(i*math.pi/3)*r, z))) for i in range(6)] for z in (-h, h)]; bm.faces.new(v[0][::-1]); bm.faces.new(v[1]); [bm.faces.new((v[0][i], v[0][(i+1)%6], v[1][(i+1)%6], v[1][i])) for i in range(6)]
def star(bm, M, r, seed, thick=1.):
    q = random.Random(seed); n = q.randint(3,6); br = [(.22+.68*(i+.5*q.random())/n, (.16+.34*q.random())*(1.15-i/n)) for i in range(n)]; w = r*.034*thick; sub = q.random() < .6; plate(bm, M, r*(.10+.14*q.random()), w*.5); tip = q.random()*.16*r
    for k in range(6):
        A = M@Matrix.Rotation(k*math.pi/3, 4, 'Z'); e = Vector((r*(.94+.1*q.random()),0,0)); bar(bm, A, Vector((0,0,0)), e, w, w*.6)
        if tip > .05*r: plate(bm, A@Matrix.Translation(e*.93), tip*.5, w*.4)
        for t, l in br:
            for sg in (1,-1):
                if q.random() < .06: continue
                p = e*t; d = Vector((math.cos(math.pi/3), sg*math.sin(math.pi/3), 0)); L = l*r; bar(bm, A, p, p+d*L, w*.8, w*.5)
                if sub and L > .16*r:
                    for t2 in (.45,.72): bar(bm, A, p+d*L*t2, p+d*L*t2+Vector((1,0,0))*L*.35, w*.6, w*.4); bar(bm, A, p+d*L*t2, p+d*L*t2+Vector((math.cos(2*math.pi/3), sg*math.sin(2*math.pi/3),0))*L*.3, w*.6, w*.4)
def turn(k=1.): return Matrix.Rotation(R.uniform(-k,k),4,'X')@Matrix.Rotation(R.uniform(-k,k),4,'Y')@Matrix.Rotation(R.uniform(0,6.3),4,'Z')
m = bpy.data.materials.new('ice'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.93,.96,1,1); b.inputs['Roughness'].default_value = .28; b.inputs['Transmission Weight'].default_value = .25; b.inputs['Emission Color'].default_value = (.8,.88,1,1); b.inputs['Emission Strength'].default_value = .05
for i in range(16):
    bm = bmesh.new(); c = Matrix.Translation(((i%4)*2.2, -(i//4)*2.2, 0))
    if i < 6: star(bm, c@turn(.45), .92, 100+i, 1.35)
    elif i < 11: [star(bm, c@Matrix.Translation((R.gauss(0,.20),R.gauss(0,.18),R.gauss(0,.2)))@turn(1.2), R.uniform(.34,.56), 200+i*20+j, 2.0) for j in range(5+i-6)]
    else: [star(bm, c@Matrix.Translation((R.gauss(0,.19),R.gauss(0,.17),R.gauss(0,.2)))@turn(1.6), R.uniform(.16,.34), 600+i*60+j, 3.2) for j in range(34)]
    me = bpy.data.meshes.new('f'); bm.to_mesh(me); bm.free(); me.materials.append(m); s.collection.objects.link(bpy.data.objects.new('f%d'%i, me))
cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = 8.8; o = bpy.data.objects.new('c', cam); o.location = (3.3,-3.3,8); s.collection.objects.link(o); s.camera = o
for e, r, z in ((1.25,(.8,.7,0),0),(.25,(-.9,-.6,0),0)): l = bpy.data.lights.new('l','SUN'); l.energy = e; q = bpy.data.objects.new('l', l); q.rotation_euler = r; s.collection.objects.link(q)
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.7,.8,1,1); w.node_tree.nodes['Background'].inputs[1].default_value = .32; s.world = w
s.render.engine = 'CYCLES'; s.cycles.samples = 24; s.cycles.max_bounces = 5; s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = 1024; s.view_settings.view_transform = 'Standard'; s.render.image_settings.color_mode = 'RGBA'; s.render.filepath = OUT+'/flakes.png'; bpy.ops.render.render(write_still=True)
