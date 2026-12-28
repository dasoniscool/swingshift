# Shared modelling helpers. Blender axes: +Y forward, +X right, +Z up  ->  three.js -Z forward, +X right, +Y up
import bpy, bmesh, math, os, sys
from mathutils import Vector, Matrix, noise
PI = math.pi
def C(): return bpy.context
def lin(col): return [((v/255)/12.92 if v/255 <= .04045 else ((v/255+.055)/1.055)**2.4) for v in col]
M = {}
def mat(name, col, rough=.5, metal=0., emit=None, es=0., alpha=1., coat=0.):
    m = bpy.data.materials.new(name)
    try: m.use_nodes = True
    except Exception: pass
    b = m.node_tree.nodes['Principled BSDF']; c = lin(col)
    b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*[(v/255)**2.2 for v in emit], 1); b.inputs['Emission Strength'].default_value = es
    if alpha < 1: b.inputs['Alpha'].default_value = alpha; m.surface_render_method = 'BLENDED'
    m.diffuse_color = (*c, 1); M[name] = m; return m
def materials():
    mat('dark',(38,42,52),.45,.6); mat('steel',(150,160,172),.28,.95); mat('black',(17,18,23),.6,.2); mat('orange',(255,104,24),.38,.05); mat('white',(232,236,240),.4); mat('blue',(24,122,226),.4); mat('red',(224,44,34),.45)
    M['cyan']=mat('glow_cyan',(90,230,255),.3,0,(60,215,255),4.); M['lamp']=mat('glow_lamp',(255,255,255),.5,0,(255,252,240),6.); M['green']=mat('glow_green',(120,255,150),.3,0,(60,255,110),4.); M['redglow']=mat('glow_red',(255,70,50),.3,0,(255,40,24),4.); M['oglow']=mat('glow_orange',(255,150,60),.3,0,(255,105,20),4.)
    mat('glass',(190,240,255),.05,0,None,0,.22); mat('screen',(8,14,18),.2)
    # weapons
    mat('gunmetal',(46,49,57),.36,.85); mat('gunedge',(128,134,146),.3,.95); mat('polymer',(27,28,33),.62,.0); mat('polyedge',(58,60,68),.55,.0); mat('chrome',(196,202,210),.16,1.); mat('brass',(226,170,74),.22,1.); mat('copper',(206,112,66),.25,1.); mat('orangedge',(255,164,96),.35,.05); mat('rubber',(20,21,25),.85); mat('cable',(70,74,84),.4,.8); mat('grime',(12,12,15),.9)
    # plasma cannon: pale plates over darker frames, violet light
    mat('plate',(196,199,220),.40,.12); mat('plateedge',(238,239,252),.32,.12); mat('plate2',(104,107,130),.38,.55); mat('plate2edge',(170,173,198),.32,.6); mat('butt',(24,24,31),.8); M['pglow']=mat('glow_plasma',(214,150,255),.3,0,(172,78,255),5.); M['pline']=mat('glow_line',(255,214,255),.3,0,(224,150,255),6.); M['pball']=mat('plasma_ball',(150,70,255),.2,0,(150,60,255),3.)
    # railgun: olive plates, black rubber, yellow markings, blue coils
    mat('olive',(88,96,90),.46,.45); mat('oliveedge',(158,168,156),.34,.6); mat('railm',(62,66,70),.34,.85); mat('railedge',(150,158,166),.26,.95); mat('hazard',(255,186,34),.42,.05); mat('hazedge',(255,222,120),.34,.05); mat('ink',(20,21,24),.6)
    M['rcoil']=mat('glow_rail',(120,190,255),.3,0,(40,130,255),5.); M['rvent']=mat('glow_vent',(60,24,14),.5,0,(255,90,20),.6); M['rscreen']=mat('rail_screen',(10,20,34),.2,0,(30,110,255),1.2)
    # sniper rifle: desert stock, black steel, blue-violet lens coating
    mat('tan',(138,118,90),.62,.02); mat('tanedge',(186,164,130),.55,.02); mat('scope',(24,25,29),.48,.35); mat('scopedge',(84,87,96),.38,.6); mat('lens',(34,24,70),.05,.3,(70,40,190),.35)
    # glove + sleeve
    mat('glove',(47,51,63),.82); mat('glove2',(30,32,41),.9); mat('palm',(58,57,64),.92); mat('sleeve',(196,204,214),.92); mat('sleeve2',(150,160,173),.92); mat('cuff',(24,104,204),.7)
    # sword
    mat('katana',(92,98,112),.16,1.); mat('kedge',(255,236,236),.10,.6,(255,60,48),2.2); mat('kwrap',(150,18,24),.6)
    # targets
    mat('tred',(222,30,26),.5); mat('tdark',(70,14,18),.6); mat('tblack',(24,22,28),.45,.2); mat('twhite',(240,236,232),.5)

PARK = False; _cur = [None] # PARK: keep finished pieces out of the scene until they are joined. Every operator looks at the whole scene, so a few hundred pieces make each step slow
def _link(o):
    if not o.users_collection: C().scene.collection.objects.link(o)
def sel(o):
    if PARK:
        try:
            q = _cur[0]
            if q is not None and q != o and q.users_collection and not q.children and not q.parent: [c.objects.unlink(q) for c in q.users_collection]
        except ReferenceError: pass # it was a cutter and is gone
        _cur[0] = o; _link(o)
        for q in C().selected_objects:
            if q != o: q.select_set(False)
        o.select_set(True); C().view_layer.objects.active = o; return
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C().view_layer.objects.active = o
def apply(o, loc=False): sel(o); bpy.ops.object.transform_apply(location=loc, rotation=True, scale=True)
def mods(o):
    sel(o)
    for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
def finish(o, m, bevel=0, seg=3, edge=None, angle=35, wn=True):
    if not o.data.materials: o.data.materials.append(M[m])
    if bevel:
        if edge: o.data.materials.append(M[edge])
        b = o.modifiers.new('b','BEVEL'); b.width = bevel; b.segments = seg; b.limit_method='ANGLE'; b.angle_limit=math.radians(angle)
        if edge: b.material = 1
        mods(o)
    for p in o.data.polygons: p.use_smooth = True
    sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(40))
    if wn and bevel: w = o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp = True
    mods(o); return o
def mesh(name, verts, faces, m=None, mids=None):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update(); o = bpy.data.objects.new(name, me); C().collection.objects.link(o)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    if m:
        for k in ([m] if isinstance(m, str) else m): me.materials.append(M[k])
        if mids:
            for p, i in zip(me.polygons, mids): p.material_index = i
    return o
def attach(o, parent):
    C().view_layer.update(); mw = o.matrix_world.copy(); o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4); C().view_layer.update(); o.matrix_basis = parent.matrix_world.inverted() @ mw; C().view_layer.update()

def box(size, loc, m, bevel=.01, rot=(0,0,0), taper=None, seg=3, edge=None):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = C().object; o.scale = size
    if taper:
        ax, fx, fz = taper; k=[0,1,2]; k.remove(ax)
        for v in o.data.vertices:
            if v.co[ax] > .49: v.co[k[0]]*=fx; v.co[k[1]]*=fz
    apply(o); return finish(o, m, bevel, seg, edge)
def cyl(r, d, loc, m, axis='Y', bevel=.004, r2=None, n=28, rot=None, edge=None):
    R = rot or {'X':(0,PI/2,0),'Y':(-PI/2,0,0),'Z':(0,0,0)}[axis]
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=r, radius2=r if r2 is None else r2, depth=d, location=loc, rotation=R); o = C().object; apply(o); return finish(o, m, bevel, 2, edge)
def pipe(r, ri, d, loc, m, axis='Y', bevel=.001, n=32, edge=None): # hollow cylinder
    return lathe([(ri,-d/2),(r,-d/2),(r,d/2),(ri,d/2)], loc, m, axis, n, bevel, edge, closed=True)
def lathe(prof, loc, m, axis='Y', n=40, bevel=0, edge=None, closed=False, ids=None):
    vs, fs, mi = [], [], []; k = len(prof)
    for i in range(n):
        a = i*2*PI/n
        for r, h in prof: vs.append((math.cos(a)*r, math.sin(a)*r, h))
    segs = k if closed else k-1
    for i in range(n):
        j = (i+1)%n
        for q in range(segs):
            w = (q+1)%k; fs.append((i*k+q, j*k+q, j*k+w, i*k+w)); mi.append(ids[q] if ids else 0)
    if not closed:
        fs += [tuple(i*k for i in range(n))[::-1], tuple(i*k+k-1 for i in range(n))]; mi += [mi[0], mi[segs-1]]
    o = mesh('lathe', vs, fs, m, mi); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    o.rotation_euler = {'X':(0,PI/2,0),'Y':(-PI/2,0,0),'Z':(0,0,0)}[axis]; o.location = loc; apply(o); return finish(o, m if isinstance(m,str) else m[0], bevel, 2, edge)
def tube(a, b, ra, rb, m, n=20, bevel=.006):
    a, b = Vector(a), Vector(b); d = b-a
    bpy.ops.mesh.primitive_cone_add(vertices=n, radius1=ra, radius2=rb, depth=d.length, location=(a+b)/2, rotation=d.to_track_quat('Z','Y').to_euler()); o = C().object; apply(o); return finish(o, m, bevel, 2)
def torus(R, r, loc, m, axis='Y', n=36, k=10, sc=(1,1,1)):
    rot = {'X':(0,PI/2,0),'Y':(PI/2,0,0),'Z':(0,0,0)}[axis]
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=n, minor_segments=k, location=loc, rotation=rot); o = C().object; apply(o); o.scale = sc; apply(o); return finish(o, m)
def ball(r, loc, m, scale=(1,1,1), n=20):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=n, ring_count=n//2, location=loc); o=C().object; o.scale=scale; apply(o); return finish(o, m)
def fillet(pts, res=5): # pts: (a, b[, radius])
    out = []; n = len(pts)
    for i, p in enumerate(pts):
        r = p[2] if len(p) > 2 else 0; v = Vector(p[:2])
        if not r: out.append(v); continue
        a = (Vector(pts[i-1][:2])-v); b = (Vector(pts[(i+1)%n][:2])-v); la, lb = a.length, b.length; a.normalize(); b.normalize()
        ang = a.angle(b)
        if ang > PI-.03: out.append(v); continue
        t = min(r/math.tan(ang/2), la*.49, lb*.49); r2 = t*math.tan(ang/2); c = v+(a+b).normalized()*(r2/math.sin(ang/2)); s, e = v+a*t-c, v+b*t-c
        tot = s.angle_signed(e)
        for q in range(res+1): out.append(c+Matrix.Rotation(-tot*q/res, 2)@s)
    return out
def prof(pts, width, m, bevel=.001, x=0, seg=2, edge=None, angle=35, raw=False, res=5): # side outline in (y, z), extruded across x
    P = fillet(pts, res); n = len(P); vs = [(x-width/2, p.x, p.y) for p in P]+[(x+width/2, p.x, p.y) for p in P]
    o = mesh('prof', vs, [tuple(range(n)), tuple(range(2*n-1, n-1, -1))]+[(i, (i+1)%n, (i+1)%n+n, i+n) for i in range(n)], m)
    return o if raw else finish(o, m, bevel, seg, edge, angle)
def cut(o, *cs, tidy=True):
    if PARK: [_link(c) for c in cs]
    for c in cs:
        b = o.modifiers.new('c','BOOLEAN'); b.operation='DIFFERENCE'; b.object = c; b.solver='EXACT'; sel(o); bpy.ops.object.modifier_apply(modifier=b.name); bpy.data.objects.remove(c)
    if tidy:
        for p in o.data.polygons: p.use_smooth = True
        sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(32)); w = o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp = True; mods(o)
    return o
def cb(size, loc, rot=(0,0,0), m='grime'): # cutter box
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = C().object; o.scale = size; apply(o); o.data.materials.append(M[m]); return o
def cc(r, d, loc, axis='X', m='grime', n=28):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=n, location=loc, rotation={'X':(0,PI/2,0),'Y':(PI/2,0,0),'Z':(0,0,0)}[axis]); o = C().object; apply(o); o.data.materials.append(M[m]); return o
def loft(secs, m, n=24, sub=3, sq=1., ids=None, cap=True): # secs: (centre, (rx, ry), axisX, axisY); smooth Catmull-Rom between them; sq>1 = squarer section
    def cr(a,b,c,d,t): return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
    S = [(Vector(c), Vector((r[0], r[1])), Vector(x), Vector(y)) for c, r, x, y in secs]; R = []; mi = []
    for i in range(len(S)-1):
        q = [S[max(i-1,0)], S[i], S[i+1], S[min(i+2,len(S)-1)]]
        for k in range(sub): t=k/sub; R.append([cr(*[z[j] for z in q], t) for j in range(4)]); mi.append(ids[i] if ids else 0)
    R.append(list(S[-1])); vs, fs, mids = [], [], []
    for c, r, x, y in R:
        for k in range(n):
            a = k*2*PI/n; u, v = math.cos(a), math.sin(a); e = 2/ (2*sq); u = math.copysign(abs(u)**e, u); v = math.copysign(abs(v)**e, v); vs.append(c+x*(u*max(r.x,1e-4))+y*(v*max(r.y,1e-4)))
    for i in range(len(R)-1):
        for k in range(n): fs.append((i*n+k, i*n+(k+1)%n, (i+1)*n+(k+1)%n, (i+1)*n+k)); mids.append(mi[i])
    if cap: fs += [tuple(range(n))[::-1], tuple(range((len(R)-1)*n, len(R)*n))]; mids += [mids[0], mids[-1]]
    o = mesh('loft', vs, fs, m, mids)
    for p in o.data.polygons: p.use_smooth = True
    return o
def sweep(path, w, t, m, side=(1,0,0), n=16, sub=4, sq=1.7): # flat tapered bar along a path; w = across `side`, t = thickness
    P = [Vector(p) for p in path]; s = Vector(side); secs = []
    for i, p in enumerate(P):
        d = (P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); up = d.cross(s).normalized(); secs.append((p, (w[i] if isinstance(w,(list,tuple)) else w, t[i] if isinstance(t,(list,tuple)) else t), s, up))
    return loft(secs, m, n, sub, sq)
def blob(objs, m, voxel, smooth=6, ratio=.5): # fuse shapes into one skin
    o = join('blob', objs); r = o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=voxel; s=o.modifiers.new('s','SMOOTH'); s.factor=.5; s.iterations=smooth; d=o.modifiers.new('d','DECIMATE'); d.ratio=ratio; mods(o)
    o.data.materials.clear(); [o.data.materials.append(M[k]) for k in ([m] if isinstance(m,str) else m)]
    for p in o.data.polygons: p.use_smooth = True; p.material_index = 0
    return o
def empty(name, loc=(0,0,0), parent=None, rot=(0,0,0)):
    o = bpy.data.objects.new(name, None); C().collection.objects.link(o); o.location = loc; o.rotation_euler = rot; C().view_layer.update()
    if parent: attach(o, parent)
    return o
def join(name, objs, origin=None, parent=None):
    if PARK: [_link(o) for o in objs]; _cur[0] = None
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    C().view_layer.objects.active = objs[0]
    if len(objs) > 1: bpy.ops.object.join()
    o = C().object; o.name = name; o.data.name = name
    C().scene.cursor.location = origin or (0,0,0); bpy.ops.object.origin_set(type='ORIGIN_CURSOR')
    if parent: attach(o, parent)
    return o
def screw(loc, r=.0032, axis='X', m='steel', out=1):
    o = cyl(r, .002, loc, m, axis, .0005, n=16); d = {'X':(.002,r*1.5,r*.34),'Y':(r*1.5,.002,r*.34)}[axis]; k={'X':0,'Y':1}[axis]; l=list(loc); l[k]+=out*.0009
    return cut(o, cb(d, l), tidy=False)
