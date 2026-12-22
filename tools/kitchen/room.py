# The giant kitchen. Written in game coordinates: x right, y up, z towards the south wall; 14 game metres = 1 real metre.
# Every solid also goes into the collision list. Writes room.blend and room.json (solids, pads, surfaces for scattering props, spawns).
import bpy, os, sys, json, math, random; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
bpy.ops.wm.read_factory_settings(use_empty=True)
import mats; from mats import *
import time, functools; T0 = time.time(); print = functools.partial(print, flush=True)
def box(size, loc, m, bevel=.1, rot=(0,0,0), taper=None, seg=2, edge=None): # rounded box made directly (hundreds of them: operators would take minutes)
    h = Vector(size)/2; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); [setattr(v, 'co', Vector([v.co[i]*size[i] for i in range(3)])) for v in bm.verts]
    if bevel > 1e-4: bmesh.ops.bevel(bm, geom=bm.edges[:]+bm.verts[:], offset=bevel, segments=seg, profile=.5, affect='EDGES')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); me = bpy.data.meshes.new('box'); bm.to_mesh(me); bm.free(); me.materials.append(M[m]); o = bpy.data.objects.new('box', me); o.location = loc; C().collection.objects.link(o)
    if bevel > 1e-4:
        me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); N = []
        for v in me.vertices: c = Vector([max(-h[i]+bevel, min(h[i]-bevel, v.co[i])) for i in range(3)]); d = v.co-c; N.append(d.normalized() if d.length > 1e-6 else Vector((0,0,1)))
        me.normals_split_custom_set_from_vertices(N)
    return o
class Shelf(list): # finished pieces leave the scene, so every operator stays quick
    def append(self, o): super().append(o); [c.objects.unlink(o) for c in list(o.users_collection)]
#        colour     kind rough metal      kinds: 0 paint 1 wood 2 floor tile 3 wall tile 4 marble 5 metal 6 cloth 7 sky 8 picture 9 glow 10 rug 11 glass
MAT = dict(wall=('#ecd9b4',0,.9,0), ceil=('#f6f0e2',0,.95,0), trim=('#f4efe2',0,.45,0), floor=('#eadfc8',2,.22,0), sage=('#6f9a80',0,.42,0), sageD=('#5a8169',0,.45,0), cream=('#f1e6cd',0,.4,0), tile=('#dfeae4',3,.12,0), marble=('#ece8e0',4,.14,0), oakX=('#c08a4e',1,.42,0), oakY=('#c08a4e',1,.42,0), oakZ=('#c08a4e',1,.42,0), walX=('#6d4428',1,.45,0), walY=('#6d4428',1,.45,0), walZ=('#6d4428',1,.45,0), teal=('#2f8c88',0,.4,0), chrome=('#cfd4d8',5,.16,1), brass=('#d9bd7c',5,.26,1), copper=('#d08a62',5,.28,1), black=('#1c1c20',0,.35,0), iron=('#2b2c30',0,.55,0), oven=('#0d0e11',0,.06,0), mint=('#a5d6cf',0,.16,0), enamel=('#f3ead6',0,.18,0), red=('#c4312a',0,.4,0), blue=('#3b6ea8',0,.5,0), page=('#efe5cd',0,.9,0), cloth=('#d8433b',6,.95,0), cush=('#e0a63a',0,.95,0), rug=('#b5533c',10,.98,0), sky=('#bfe0ff',7,1,0), pic=('#ffffff',8,.5,0), glow=('#ffe9c0',9,1,0), pane=('#dff2ff',11,.05,0), card=('#b88c58',0,.9,0), rubber=('#26262a',0,.8,0))
names = list(MAT); SOL = []; PADS = []; SURF = []; OB = Shelf()
for n, (c, k, r, m) in MAT.items():
    pm(n, lambda t, c=c: c, r, m)
    if n == 'glow': b = M[n].node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = (1,.72,.38,1); b.inputs['Emission Strength'].default_value = 14
M['grime'] = M['chrome']; g = lambda x, y, z: (x, -z, y)
def solid(x0, x1, y0, y1, z0, z1, **k): SOL.append(dict(b=[round(v,3) for v in (x0,x1,y0,y1,z0,z1)], **k))
def bx(x0, x1, y0, y1, z0, z1, m, b=.12, s=True, seg=2, **k):
    o = box((x1-x0, z1-z0, y1-y0), g((x0+x1)/2, (y0+y1)/2, (z0+z1)/2), m, min(b, (x1-x0)*.45, (y1-y0)*.45, (z1-z0)*.45), seg=seg); OB.append(o)
    if s: solid(x0, x1, y0, y1, z0, z1, **k)
    return o
def add(o, s=None): OB.append(o); s and solid(*s); return o
def rod(a, b, r, m, n=16): return add(tube(g(*a), g(*b), r, r, m, n, .02))
def wire(pts, r, m, n=12, sub=6):
    P = [Vector(g(*p)) for p in pts]; S = []; up = Vector((.013,.02,1)).normalized()
    for i, p in enumerate(P): d = (P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); x = d.cross(up if abs(d.dot(up)) < .95 else Vector((1,.01,0))).normalized(); S.append((p, (r, r), x, x.cross(d).normalized()))
    for i in range(1, len(S)):
        if S[i][2].dot(S[i-1][2]) < 0: c, q, x, y = S[i]; S[i] = (c, q, -x, -y)
    return add(loft(S, m, n, sub))
def turned(pr, x, y, z, m, n=36): return add(lathe(pr, g(x, y, z), m, 'Z', n))
def surf(name, y, x0, x1, z0, z1, w=1., head=99): SURF.append(dict(n=name, y=y, r=[x0,x1,z0,z1], w=w, h=head))
# ── shell
W, D, H = 39, 31, 36
def wall_hole(axis, at, s, u0, u1, holes, m='wall', t=1.): # wall with window holes; holes: (u0,u1,y0,y1)
    cuts = sorted({u0, u1, *[h[0] for h in holes], *[h[1] for h in holes]})
    for a, b in zip(cuts, cuts[1:]):
        hs = [h for h in holes if h[0] <= a and h[1] >= b]; ys = [(0, H)] if not hs else [(0, hs[0][2]), (hs[0][3], H)]
        for y0, y1 in ys: bx(*((a, b, y0, y1, at, at+s*t) if axis == 'z' and s > 0 else (a, b, y0, y1, at-t, at) if axis == 'z' else (at, at+t, y0, y1, a, b) if s > 0 else (at-t, at, y0, y1, a, b)), m, 0, shell=True)
N = (4,22,16.4,31); WW = (3,21,14,30)
bx(-W-1, W+1, -1, 0, -D-1, D+1, 'floor', 0, shell=True); bx(-W-1, W+1, H, H+1, -D-1, D+1, 'ceil', 0, shell=True)
wall_hole('z', -D, -1, -W, W, [N]); wall_hole('x', -W, -1, -D, D, [WW]); bx(-W, W, 0, H, D, D+1, 'wall', 0, shell=True); bx(W, W+1, 0, H, -D, D, 'wall', 0, shell=True)
for y0, y1, d, m in ((0,2.0,.32,'trim'),(2.0,2.3,.45,'trim'),(34.6,36,.55,'trim'),(34.0,34.6,.3,'trim')): # skirting and cornice
    for a in ((-W,W,y0,y1,D-d,D),(-W,W,y0,y1,-D,-D+d),(-W,-W+d,y0,y1,-D,D),(W-d,W,y0,y1,-D,D)): bx(*a, m, .1, False)
for x in (-26,-13,0,13,26): bx(x-.9, x+.9, 34.2, 36, -D, D, 'oakZ', .15, False)
# ── windows: deep sill, frame, glazing bars, view outside
def window(ax, at, s, u0, u1, y0, y1):
    p = lambda a, b, c, d, e, f, m, bv=.1, sol=False: bx(*((a,b,c,d,min(e,f),max(e,f)) if ax == 'z' else (min(e,f),max(e,f),c,d,a,b)), m, bv, sol)
    for a, b, c, d in ((u0-1.3,u1+1.3,y1,y1+1.4),(u0-1.3,u0,y0-.2,y1),(u1,u1+1.3,y0-.2,y1)): p(a, b, c, d, at, at-s*.5, 'trim', .15)
    p(u0-1.8, u1+1.8, y0-.7, y0, at+s*1, at-s*1.5, 'trim', .18, True)
    for a, b, c, d in ((u0,u1,y0,y0+.7),(u0,u1,y1-.7,y1),(u0,u0+.7,y0,y1),(u1-.7,u1,y0,y1),((u0+u1)/2-.35,(u0+u1)/2+.35,y0,y1),(u0,u1,y0+(y1-y0)*.62,y0+(y1-y0)*.62+.45)): p(a, b, c, d, at+s*.25, at+s*.75, 'trim', .1)
    solid(*((u0,u1,y0,y1,min(at+s*.35,at+s*.6),max(at+s*.35,at+s*.6)) if ax == 'z' else (min(at+s*.35,at+s*.6),max(at+s*.35,at+s*.6),y0,y1,u0,u1))); q = p(u0-14, u1+14, y0-14, y1+12, at+s*16, at+s*16.2, 'sky', 0); q.visible_shadow = q.visible_diffuse = False; q.name = 'SKY'
window('z', -D, -1, *N); window('x', -W, -1, *WW)
def curtain(x0, x1, y0, y1, z, ax='z', folds=7, d=.55): # gathered cloth
    vs, fs = [], []; n = folds*8; m = 8
    for j in range(m+1):
        t = j/m; y = y1+(y0-y1)*t; pinch = 1-.10*math.sin(t*PI)
        for i in range(n+1): u = i/n; a = (x0+x1)/2+((x0-x1)/2+(x1-x0)*u)*pinch; w = z+math.sin(u*folds*2*PI)*d*(.55+.45*t); vs.append(g(a, y, w) if ax == 'z' else g(w, y, a))
    for j in range(m):
        for i in range(n): q = j*(n+1)+i; fs.append((q, q+1, q+n+2, q+n+1))
    o = mesh('curtain', vs, fs, 'cloth'); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; s = o.modifiers.new('s','SOLIDIFY'); s.thickness = .08; kit.mods(o); OB.append(o)
for a, b in ((1.4,5.4),(20.6,24.6)): curtain(a, b, 15.2, 32.6, -D+1.4)
for a, b in ((.4,4.4),(19.6,23.6)): curtain(a, b, 12.9, 31.6, -W+1.4, 'x')
rod((.2,33,-D+1.4),(25.4,33,-D+1.4),.22,'brass'); rod((-W+1.4,32,-.6),(-W+1.4,32,24.6),.22,'brass')
# ── cabinets
def knob(x, y, z, ax='z', s=1): c = g(x, y, z); add(ball(.36, c, 'brass', n=16)); a = Vector(c); d = Vector(g(0,0,-s) if ax == 'z' else g(-s,0,0)); add(tube(a, a+d*.5, .15, .2, 'brass', 12, .02))
def front(ax, at, s, u0, u1, y0, y1, m='sage', kn='r', hinge=0): # shaker door or drawer front, standing .3 proud
    e = .22; u0 += e; u1 -= e; y0 += e; y1 -= e; q = lambda a, b, c, d, p, r, mm, bv=.08: bx(*((a,b,c,d,min(p,r),max(p,r)) if ax == 'z' else (min(p,r),max(p,r),c,d,a,b)), mm, bv, False); f = min(1.0, (y1-y0)*.26)
    q(u0, u1, y0, y1, at, at+s*.16, m, .05)
    for a in ((u0,u1,y0,y0+f),(u0,u1,y1-f,y1),(u0,u0+f,y0+f,y1-f),(u1-f,u1,y0+f,y1-f)): q(*a, at, at+s*.36, m)
    k = {'r':(u1-.55,y1-1.6),'l':(u0+.55,y1-1.6),'c':((u0+u1)/2,(y0+y1)/2),'rb':(u1-.55,y0+1.6),'lb':(u0+.55,y0+1.6)}.get(kn)
    if k: knob(*((k[0], k[1], at+s*.78) if ax == 'z' else (at+s*.78, k[1], k[0])), ax, s)
def base(ax, x0, x1, z0, z1, s, cols, top='marble', m='sage', skip=()): # base units with counter; s = side the fronts look at
    if ax == 'z': f = z1 if s > 0 else z0; bx(x0, x1, 1.4, 12, z0, z1-.4*(s>0), m, .05); bx(x0, x1, 0, 1.4, z0, z1-1.3, 'sageD', .02)
    else: f = x1; bx(x0, x1-.4, 1.4, 12, z0, z1, m, .05); bx(x0, x1-1.3, 0, 1.4, z0, z1, 'sageD', .02)
    a0, a1 = (x0, x1) if ax == 'z' else (z0, z1); w = (a1-a0)/cols
    for i in range(cols):
        if i in skip: continue
        front(ax, f-.4*s, s, a0+i*w, a0+(i+1)*w, 9.2, 11.9, m, 'c'); front(ax, f-.4*s, s, a0+i*w, a0+(i+1)*w, 1.5, 9.2, m, 'r' if i%2 == 0 else 'l')
base('z', -39, -9, -31, -22.6, 1, 5); base('x', -39, -30.6, -22.6, -4, 1, 3); base('z', 3, 24, -31, -22.6, 1, 4, skip=(3,))
bx(-39.0, -9, 12, 12.6, -31, -22.2, 'marble', .1); bx(-39, -30.2, 12, 12.6, -22.2, -3.6, 'marble', .1)
for a in ((3,7.6,-31,-22.2),(18.4,24.2,-31,-22.2),(7.6,18.4,-31,-29.8),(7.6,18.4,-24.2,-22.2)): bx(a[0], a[1], 12, 12.6, a[2], a[3], 'marble', .06)
SOL[:] = [q for q in SOL if q['b'] != [3,24,1.4,12,-31,-23.0]]; OB_SINKCAB = OB # the sink sits in the cabinet: split its solid around the bowl
for a in ((3,7.6,1.4,12,-31,-23),(18.4,24,1.4,12,-31,-23),(7.6,18.4,1.4,9.2,-31,-23),(7.6,18.4,9.2,12,-31,-29.8),(7.6,18.4,9.2,12,-24.2,-23)): solid(*a)
for o in list(OB): # and cut the visible cabinet too
    if abs(o.location.x-13.5) < .1 and abs(o.dimensions.x-21) < .1 and abs(o.dimensions.z-10.6) < .1: C().collection.objects.link(o); c = cb((10.8,5.6,4), g(13,11.4,-27)); cut(o, c, tidy=False); C().collection.objects.unlink(o)
for a in ((7.6,18.4,9.2,9.5,-29.8,-24.2),(7.6,8,9.4,12.7,-29.8,-24.2),(18,18.4,9.4,12.7,-29.8,-24.2),(7.6,18.4,9.4,12.7,-29.8,-29.4),(7.6,18.4,9.4,12.7,-24.6,-24.2)): bx(*a, 'chrome', .1)
turned([(0,0),(.7,0),(.75,.06),(.5,.1),(0,.04)], 13, 9.5, -27, 'iron', 24); turned([(0,0),(1,0),(1.05,.3),(.6,.6),(.55,1)], 13, 12.6, -30.4+.1, 'chrome', 28)
wire([(13,13.2,-30.3),(13,16.4,-30.3),(13,18.4,-29.6),(13,18.9,-28.2),(13,18.2,-27.0),(13,17.2,-26.8)], .38, 'chrome', 16, 8); solid(12.6,13.4,12.6,18.8,-30.8,-29.9)
for x in (10.6,15.4): turned([(0,0),(.55,0),(.5,.9),(.3,1.0),(0,1.05)], x, 12.6, -30.3, 'chrome', 20); rod((x-.8,13.7,-30.3),(x+.8,13.7,-30.3),.16,'chrome')
# drawers pulled out like stairs, each one deep enough to hide in
for i, (y, out) in enumerate(((1.5,7.4),(4.7,4.9),(7.9,2.5))):
    x0, x1, z0 = 18.9, 23.8, -23.0; z1 = z0+out
    bx(x0+.2, x1-.2, y+.2, y+.5, z0-.3, z1, 'oakZ', .05); bx(x0+.2, x0+.5, y+.4, y+1.7, z0, z1, 'oakZ', .06); bx(x1-.5, x1-.2, y+.4, y+1.7, z0, z1, 'oakZ', .06); bx(x0, x1, y, y+1.7, z1-.05, z1+.35, 'sage', .08); knob((x0+x1)/2, y+.9, z1+.75); surf('drawer%d'%i, y+.5, x0+.8, x1-.8, z0+.2 if i == 2 else z0+out-2.2, z1-.3, .5, 2.6)
# backsplash, upper cabinets, hood
bx(-39, 2.2, 12.6, 20, -31, -30.75, 'tile', .02, False); bx(2.1, 24.5, 12.6, 16.2, -31, -30.752, 'tile', .02, False); bx(-39, -38.75, 12.6, 14, -30.75, -4, 'tile', .02, False)
for x0, x1, c in ((-39,-12,4),): 
    bx(x0, x1, 20, 31, -31, -26, 'cream', .06); bx(x0-.1, x1+.3, 31, 31.7, -31, -25.6, 'cream', .15); w = (x1-x0)/c
    for i in range(c): front('z', -26, 1, x0+i*w, x0+(i+1)*w, 20.1, 30.9, 'cream', 'rb' if i%2 == 0 else 'lb')
# stove
bx(-9, 3, .5, 12.5, -31, -22.4, 'enamel', .3); bx(-8.4, 2.4, 0, .6, -30, -23.4, 'black', .05, False); bx(-9.05, 3.05, 12.4, 12.7, -31, -22.3, 'oven', .1); bx(-9, 3, 12.6, 16.4, -31, -30, 'enamel', .3); bx(-7.8, 1.8, 2.8, 8.6, -22.5, -22.1, 'enamel', .2, False); bx(-6.4, .4, 3.8, 7.4, -22.2, -22.0, 'oven', .1, False); rod((-7.2,9.3,-21.4),(1.2,9.3,-21.4),.24,'chrome')
for x in (-7.0,1.0): rod((x,9.3,-21.4),(x,9.3,-22.4),.18,'chrome')
for i in range(5): t = lathe([(0,0),(.62,0),(.55,.5),(.45,.62),(0,.62)], g(-7.4+i*2.2,10.9,-22.4), 'black', 'Y', 24); t.rotation_euler = (PI if False else 0,0,PI); apply(t); OB.append(t); bx(-7.46+i*2.2, -7.34+i*2.2, 10.9, 11.4, -21.76, -21.7, 'red', .01, False)
for x in (-6,0):
    for z in (-28.6,-24.9):
        turned([(0,0),(1.0,0),(1.0,.12),(.7,.25),(0,.25)], x, 12.7, z, 'iron', 28); add(kit.torus(1.75, .10, g(x,13.0,z), 'iron', 'Z', 36, 8)); solid(x-1.7,x+1.7,12.7,13.05,z-1.7,z+1.7)
        for k in range(4): a = k*PI/2+PI/4; rod((x+math.cos(a)*.5,13.0,z+math.sin(a)*.5),(x+math.cos(a)*2.1,13.0,z+math.sin(a)*2.1),.10,'iron',8)
bx(-6.2,.2,14,15.8,-30.05,-29.9,'black',.05,False); turned([(0,0),(9.4,0),(9.4,1.3),(9.0,1.6),(6.2,4.6),(4.4,8.0),(3.9,12.0),(3.9,14.0)], -3, 23.4, -25.6, 'copper', 4)
o = OB[-1]; q = Vector(g(-3,0,-25.6)); o.data.transform(Matrix.Translation(q-o.location)@Matrix.Rotation(PI/4,4,'Z')@Matrix.Translation(o.location-q))
solid(-9.4,3.4,23.4,25,-31,-19.4)
# ── fridge
bx(25, 38, 1, 25.4, -31, -21.4, 'mint', 1.1, seg=5); bx(25.3, 37.7, 1.6, 15.4, -21.7, -20.5, 'mint', .5, True, 4); bx(25.3, 37.7, 15.9, 24.9, -21.7, -20.5, 'mint', .5, True, 4); bx(25.8, 37.2, 0, 1.2, -30, -21.6, 'iron', .05)
for y0, y1 in ((8.4,14.4),(16.8,21)): rod((26.7,y0,-19.7),(26.7,y1,-19.7),.27,'chrome'); [rod((26.7,y,-19.7),(26.7,y,-20.7),.2,'chrome') for y in (y0+.3,y1-.3)]
bx(33.4,36.6,22.6,23.3,-20.55,-20.4,'chrome',.1,False)
for x, y, c in ((29.2,12.4,'red'),(31.4,10.8,'blue'),(34.8,12.9,'cush'),(33.0,19.8,'red')): add(cyl(.42,.2,g(x,y,-20.42),c,'Y',.05,n=20))
# ── island with an open shelf below
for x in (-7.2,13.2):
    for z in (-12.2,-2.8): bx(x-.8, x+.8, 0, 11.7, z-.8, z+.8, 'cream', .18)
bx(-7.8, 13.8, 10.2, 11.7, -12.8, -2.2, 'cream', .1); bx(-7.6, 13.6, 2.5, 3.1, -12.6, -2.4, 'oakX', .1); bx(-8.6, 14.6, 11.7, 12.6, -13.6, -1.4, 'oakX', .22); 
# step ladder up to the island: three treads
for i, y in enumerate((3.1,6.2,9.3)): z = -4.2-i*2.1; bx(15.3, 20.3, y-.35, y, z-1.3, z+1.3, 'oakX', .12)
for x in (15.1,20.5): 
    a, b = Vector(g(x,0,-1.6)), Vector(g(x,10.4,-8.7)); o = box((.36,1.0,(b-a).length), (a+b)/2, 'red', .1); o.rotation_euler = ((b-a).to_track_quat('Z','Y')).to_euler(); apply(o); OB.append(o); rod((x,9.6,-8.6),(x,0,-13.2),.24,'red'); 
rod((15.1,3,-11.8),(20.5,3,-11.8),.16,'red')
# ── table, chairs, rug
bx(-29.5, 1.5, 9.8, 10.5, 5.5, 22.5, 'oakX', .25); bx(-28, 0, 8.4, 9.8, 7, 21, 'oakX', .08, False); solid(-28,0,8.4,9.8,7,21)
for x in (-27.4,-.6):
    for z in (7.6,20.4): turned([(0,0),(.55,0),(.7,.6),(.55,1.4),(.8,3.2),(1.0,6.2),(.8,7.6),(1.05,7.9),(1.05,9.8)], x, 0, z, 'oakY', 28); solid(x-.8,x+.8,0,9.8,z-.8,z+.8)
def chair(cx, cz, s): # s = +1: back to the south
    bx(cx-3.3, cx+3.3, 5.7, 6.3, cz-3.2, cz+3.2, 'oakX', .25); add(box((5.8,5.6,.9), g(cx,6.75,cz-.1*s), 'cush', .42, seg=5)); solid(cx-2.9,cx+2.9,6.3,7.2,cz-2.8,cz+2.8)
    for x in (-2.8,2.8):
        rod((cx+x,0,cz-2.7*s),(cx+x*.96,5.9,cz-2.5*s),.38,'teal'); solid(cx+x-.4,cx+x+.4,0,5.7,cz-2.6*s-.4,cz-2.6*s+.4); rod((cx+x,0,cz+3.0*s),(cx+x*.96,6,cz+2.8*s),.38,'teal'); rod((cx+x*.96,6,cz+2.8*s),(cx+x*.9,15.4,cz+3.9*s),.36,'teal'); solid(cx+x-.4,cx+x+.4,0,15,min(cz+2.5*s,cz+3.7*s),max(cz+2.5*s,cz+3.7*s))
    for y, h in ((9.6,1.0),(12.0,1.0),(14.4,1.4)): k = 2.8+(y-6)*.117; bx(cx-2.6, cx+2.6, y-h/2, y+h/2, cz+k*s-.2, cz+k*s+.2, 'teal', .14)
    rod((cx-2.7,2.6,cz-2.6*s),(cx-2.7,2.6,cz+2.9*s),.22,'teal'); rod((cx+2.7,2.6,cz-2.6*s),(cx+2.7,2.6,cz+2.9*s),.22,'teal')
for cx, cz, s in ((-22,3.6,-1),(-7,3.2,-1),(-22,24.6,1),(-6,24.4,1)): chair(cx, cz, s); surf('chair', 7.2, cx-2.2, cx+2.2, cz-2, cz+2, .5)
bx(-33, 5, .0, .10, 1.5, 26.8, 'rug', .04, False)
def stack(x, z, hs, ry=0): # big cookbooks as steps
    y = 0; random.seed(int(x*7+z*3))
    for i, (h, c) in enumerate(hs): w, d = 4.6, 3.6; q = random.uniform(-.1,.1); bx(x-w/2+q, x+w/2+q, y, y+.22, z-d/2, z+d/2, c, .05, False); bx(x-w/2+q, x+w/2+q, y+h-.22, y+h, z-d/2, z+d/2, c, .05, False); bx(x-w/2+q, x-w/2+q+.2, y, y+h, z-d/2, z+d/2, c, .05, False); bx(x-w/2+q+.15, x+w/2+q-.2, y+.2, y+h-.2, z-d/2+.2, z+d/2-.2, 'page', .03, False); solid(x-w/2+q, x+w/2+q, y, y+h, z-d/2, z+d/2); y += h
stack(-16.2, 2.6, ((1.3,'red'),(1.1,'blue'))); stack(-11.9+.4, 2.0, ((1.4,'teal'),(1.2,'cush'),(1.2,'red'),(1.0,'blue'))) # up to the north chairs
stack(-14.6, 25.4, ((1.3,'blue'),(1.1,'cush'))); stack(-10.9, 26.2, ((1.4,'red'),(1.2,'teal'),(1.2,'blue'),(1.0,'cush')))
# ── pantry: a stepped shelf on the east wall, ramp up to the first board
for y, x0 in ((7.5,30.6),(14.5,33.2),(21,35)): bx(x0, 39, y, y+.6, -14, 11, 'walZ', .12); bx(x0+.1, x0+.4, y-.5, y, -13.6, 10.6, 'walZ', .06, False)
for z in (-14.4,11): bx(30.4, 39, 0, 8.1, z, z+.5, 'walY', .12); bx(33, 39, 8.1, 15.1, z, z+.5, 'walY', .12); bx(34.8, 39, 15.1, 21.6, z, z+.5, 'walY', .12)
bx(30.6, 39, .4, .9, -14, 11, 'walZ', .1); bx(38.8, 39, .9, 21, -14, 11, 'walY', .02, False)
a, b = Vector(g(28.3,0,14.5)), Vector(g(28.3,8.1,-.5)); L0 = (b-a).length; ang = math.atan2(8.1, 15.0); o = box((3.8,L0,.4), (a+b)/2-Vector((0,0,.2)), 'oakZ', .1); o.rotation_euler = (ang,0,0); apply(o); OB.append(o); SOL.append(dict(p=[28.3, round(4.05-.2,3), 7.0], s=[3.8,.4,round(L0,3)], r=round(ang,5)))
bx(26.4, 30.6, 7.5, 8.1, -5.2, -.4, 'walX', .1)
for x in (26.8,30.2): bx(x-.3, x+.3, 0, 7.5, -5.0, -4.4, 'walY', .08)
# ── sideboard with one door open, microwave on top
bx(4, 26, 9.2, 9.9, 24, 31, 'oakX', .15); bx(4.3, 25.7, 0, .8, 24.8, 31, 'sageD', .05); bx(4.3, 4.8, .8, 9.2, 24.4, 31, 'teal', .05); bx(11.4, 11.9, .8, 9.2, 24.4, 31, 'teal', .05); bx(4.8, 11.4, .8, 1.2, 24.4, 31, 'oakX', .04); bx(4.8, 11.4, 1.2, 9.2, 30.4, 31, 'oakX', .02); bx(11.9, 25.7, .8, 9.2, 24.4, 31, 'teal', .05)
front('z', 24.4, -1, 11.9, 18.8, .9, 9.1, 'teal', 'l'); front('z', 24.4, -1, 18.8, 25.7, .9, 9.1, 'teal', 'l')
k = len(OB); front('x', 4.5, -1, 17.6, 24.2, .9, 9.1, 'teal', 'l'); solid(4.1,4.6,1,9,17.8,24.2) # the open door
bx(16.8, 25, 9.9, 15, 25.2, 30.8, 'iron', .3); bx(17.2, 22.6, 10.4, 14.5, 24.95, 25.3, 'oven', .15, False); bx(23, 24.7, 10.4, 14.5, 24.95, 25.3, 'black', .1, False); bx(23.3, 24.4, 13.4, 14.1, 24.88, 25, 'glow', .03, False)
# ── door, mat, wall things
bx(28.2, 37.6, 0, 28, 30.5, 31, 'walY', .1); [bx(a, b, c, d, 30.2, 30.6, 'walY', .12, False) for a, b, c, d in ((29.4,32.4,2,12.5),(33.4,36.4,2,12.5),(29.4,32.4,14.5,26),(33.4,36.4,14.5,26))]; [bx(*a, 30.2, 31, 'trim', .15, False) for a in ((26.8,28.2,0,29.4),(37.6,39,0,29.4),(26.8,39,28,29.4))]; add(ball(.75, g(29.3,13.4,29.6), 'brass', n=20)); bx(28.5, 37.3, 0, .12, 24.4, 29.8, 'sageD', .04, False)
def picture(ax, at, s, u, y, w, h, k, fr='walX'): # framed picture; k = index in the picture sheet
    e = .4
    if ax == 'z': bx(u-w/2-e, u+w/2+e, y-h/2-e, y+h/2+e, min(at,at-s*.4), max(at,at-s*.4), fr, .12, False)
    else: bx(min(at,at-s*.4), max(at,at-s*.4), y-h/2-e, y+h/2+e, u-w/2-e, u+w/2+e, fr, .12, False)
    d = at-s*.42; c = [(-1,-1),(1,-1),(1,1),(-1,1)]; f = -1 if (ax == 'z')==(s > 0) else 1; vs = [g(u+a*w/2, y+b*h/2, d) if ax == 'z' else g(d, y+b*h/2, u+a*w/2) for a, b in c]; o = mesh('pic', vs, [(0,1,2,3)], 'pic'); n = o.data.polygons[0].normal; want = Vector(g(*((0,0,-s) if ax == 'z' else (-s,0,0))))
    if n.dot(want) < 0: o.data.flip_normals()
    uv = o.data.uv_layers.new(name='T')
    for i in o.data.loops: a, b = c[i.vertex_index]; uv.data[i.index].uv = ((k+(a*f+1)/2)/3, (b+1)/2)
    OB.append(o)
picture('z', 31, 1, 11, 21, 7.4, 10, 1); picture('x', 39, 1, 20.5, 19, 7, 9.4, 0, 'red'); 
add(lathe([(0,0),(4.2,0),(4.6,.2),(4.7,.8),(4.2,1.0),(4.1,.5),(0,.5)], g(20.5,24.6,31), 'red', 'Y', 56)).rotation_euler = (0,0,0); picture_k = None
o = mesh('pic', [g(20.5+math.cos(a)*4.15, 24.6+math.sin(a)*4.15, 30.44) for a in [i*2*PI/48 for i in range(48)]], [tuple(range(48))], 'pic'); uv = o.data.uv_layers.new(name='T'); [setattr(uv.data[i.index], 'uv', ((2+.5-math.cos(i.vertex_index*2*PI/48)*.48)/3, .5+math.sin(i.vertex_index*2*PI/48)*.48)) for i in o.data.loops]; OB.append(o)
if o.data.polygons[0].normal.y < 0: o.data.flip_normals()
for w0, l, a in ((.32,2.4,.9),(.2,3.4,-.6)): t = box((w0,.08,l), (0,0,l/2), 'black', .03); t.rotation_euler = (0,a,0); t.location = g(20.5,24.6,30.36) if False else (0,0,0); t.data.transform(Matrix.Translation((0,0,l/2))); t.location = (0,0,0); t.data.transform(Matrix.Rotation(a,4,'Y')); t.data.transform(Matrix.Translation(Vector(g(20.5,24.6,30.34)))); t.rotation_euler = (0,0,0); OB.append(t)
# ── wall shelves on the west side
for y in (18.4,24.6): bx(-39, -34.2, y, y+.55, -21.5, -5, 'oakZ', .12); [wire([(-38.8,y-2.4,z),(-37.6,y-1.4,z),(-35.4,y-.1,z)], .16, 'brass', 8, 5) for z in (-19.5,-13.2,-7)]
# ── cardboard box to hide in
for a in ((-37.5,-29.5,0,.25,17.8,26.2),(-37.5,-37.2,0,6.2,17.8,26.2),(-29.8,-29.5,0,6.2,17.8,26.2),(-37.5,-29.5,0,6.2,25.9,26.2),(-37.5,-35.2,0,6.2,17.8,18.1),(-31.8,-29.5,0,6.2,17.8,18.1),(-35.3,-31.7,4.2,6.2,17.8,18.1)): pass
for a in ((-37.8,-30.2,0,.25,23.2,30.6),(-37.8,-37.5,0,6.0,23.2,30.6),(-30.5,-30.2,0,6.0,23.2,30.6),(-37.8,-30.2,0,6.0,30.3,30.6),(-37.8,-35.9,0,6.0,23.2,23.5),(-32.1,-30.2,0,6.0,23.2,23.5),(-36,-32,4.4,6.0,23.2,23.5)): bx(*a, 'card', .04)
# ── lamps
def lamp(x, z, y, r): rod((x,36,z),(x,y+r*.9,z),.09,'black',8); turned([(0,r*.95),(r*.22,r*.92),(r*.3,r*.7),(r*.95,.1),(r,0),(r*.96,.0),(r*.9,.12),(r*.26,r*.62),(0,r*.66)], x, y, z, 'copper', 44); add(ball(r*.30, g(x,y+r*.22,z), 'glow', n=20)); LAMPS.append((x,y+r*.1,z,r))
LAMPS = []; [lamp(x,-7.5,24,2.6) for x in (-4,3,10)]; lamp(-14,14,25,4.2)
# ── jelly to bounce on: position, speed to leave with
v = lambda h: round(math.sqrt(2*27*h),2)
PADS += [dict(p=[-27.2,0,-17.5], v=[-3.4,v(16.4),0]), dict(p=[-32.4,12.6,-12], v=[-3.0,v(9.6),0]), dict(p=[8.4+13.4,0,20.4], v=[0,v(13.4),5.4]), dict(p=[31.7,8.1,-10.6], v=[2.6,v(9.6),0]), dict(p=[36.4,15.1,-11.2+19.8], v=[0,v(4),0]) if False else dict(p=[-33.4,0,12], v=[4.6,v(14.2),0]), dict(p=[-9.8+13,12.6,-3.0], v=[0,v(4.0),0]) if False else dict(p=[22.8,12.6,-26], v=[2.7,v(16.6),0])]
# ── where props may stand: height, area, how busy, free height above
surf('floorN', 0, -28, 24, -20.5, -15, .9); surf('floorM', 0, -28, 24.5, 28.0-.5, 30.0, .7); surf('floorW', 0, -37.5, -31, 1, 16, .8); surf('floorE', 0, 22, 26, -13, 22, .8); surf('floorS', 0, -29, 3, 27.8, 30, .8); surf('underTable', 0, -26, -2, 9, 19, .7, 8.2); surf('underIsland', 0, -5, 11, -11, -4, .3, 2.4); surf('islandShelf', 3.1, -5.6, 11.6, -11.8, -3.2, 1.5, 6.9)
surf('counterN', 12.6, -29.5, -9.8, -30, -23, 1.6, 7.2); surf('counterNW', 12.6, -38, -31, -30, -23, 1.5, 7.2); surf('counterW', 12.6, -38, -31, -21.5, -8.6, 1.4, 5.6); surf('counterL', 12.6, 3.6, 7.2, -30, -23, 1.5); surf('counterR', 12.6, 18.8, 23.6, -27, -23, 1.3); surf('stove', 13.05, -8, 2, -30, -23.2, .8, 10); surf('sink', 9.5, 8.6, 17.4, -28.8, -25.2, .7); surf('island', 12.6, -7.8, 13.8, -12.8, -2.2, 1.5); surf('table', 10.5, -28.6, .6, 6.4, 21.6, 1.5); surf('fridge', 25.4, 26.4, 36.8, -30, -22.6, .9)
surf('pantry0', .9, 31.4, 38.4, -13.2, 10.2, 1.3, 6.4); surf('pantry1', 8.1, 31.4, 38.4, -13.2, 10.2, 1.5, 6.2); surf('pantry2', 15.1, 33.8, 38.5, -13.2, 10.2, 1.6, 5.7); surf('pantry3', 21.6, 35.4, 38.5, -13.2, 10.2, 1.6); surf('shelfW1', 18.95, -38.6, -34.7, -21, -5.5, 1.6, 5.4); surf('shelfW2', 25.15, -38.6, -34.7, -21, -5.5, 1.5); surf('sideboard', 9.9, 4.8, 16.2, 25, 30.4, 1.5); surf('sideTop', 15, 17.6, 24.4, 25.8, 30.2, 1.0); surf('sideIn', 1.2, 5.3, 10.9, 25.2, 29.8, 1.1, 7.6); surf('cardbox', .25, -37, -31, 24.2, 29.8, .9); surf('uppers', 31.7, -38, -13, -30, -26.6, .0)
SPAWN = dict(seek=[[33,0,20.5],[30.5,0,19],[35.5,0,19],[33,0,16.5]], hide=[[20,0,8],[23,0,3],[18,0,14],[12,0,10],[8,0,4],[10,0,16],[19,0,1],[14,0,19]])
def unwrap(): # second texture coordinates for the baked light, every piece in its own rectangle, packed in rows
    import numpy as np; R = []; LOW = dict(ceil=.35, wall=.7, sky=.05, pic=.5, sageD=.8, iron=.8, brass=.8, glow=.2)
    for o in OB:
        if o.name == 'SKY': continue
        bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world; out = [f for f in bm.faces if any(all(k((mw@v.co)) for v in f.verts) for k in (lambda p: p.x > W+.9, lambda p: p.x < -W-.9, lambda p: p.y > D+.9, lambda p: p.y < -D-.9, lambda p: p.z < -.9, lambda p: p.z > H+.9))]
        if out: bmesh.ops.delete(bm, geom=out, context='FACES'); bm.to_mesh(o.data)
        bm.free()
        if not len(o.data.polygons): continue
        a = o.data.uv_layers.new(name='A'); o.data.uv_layers.active = a; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); C().view_layer.objects.active = o; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0, area_weight=.4, correct_aspect=True, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
        me = o.data; me.calc_loop_triangles(); n = len(me.loops); uv = np.empty(n*2,'f4'); a = me.uv_layers['A']; a.data.foreach_get('uv', uv); uv = uv.reshape(-1,2); co = np.array([mw@v.co for v in me.vertices]); lt = np.array([t.loops[:] for t in me.loop_triangles]); vt = np.array([t.vertices[:] for t in me.loop_triangles])
        A3 = np.linalg.norm(np.cross(co[vt[:,1]]-co[vt[:,0]], co[vt[:,2]]-co[vt[:,0]]), axis=1).sum()/2; q = uv[lt]; e1 = q[:,1]-q[:,0]; e2 = q[:,2]-q[:,0]; A2 = np.abs(e1[:,0]*e2[:,1]-e1[:,1]*e2[:,0]).sum()/2; k = (A3/max(A2,1e-12))**.5*LOW.get(me.materials[0].name, 1); uv = (uv-uv.min(0))*k
        if np.ptp(uv[:,1]) > np.ptp(uv[:,0]): uv = np.stack([uv[:,1], uv[:,0].max()-uv[:,0]], 1)
        R.append([o, uv, uv.max(0)])
    R.sort(key=lambda r: -r[2][1]); lo, hi = 0., .1; pad = 5/4096
    def rows(k):
        x = y = h = 0; out = []
        for o, uv, m in R:
            w, t = m[0]*k+pad, m[1]*k+pad
            if w > 1: return None
            if x+w > 1: x = 0; y += h; h = 0
            h = max(h, t); out.append((x, y)); x += w
        return out if y+h <= 1 else None
    for _ in range(24): k = (lo+hi)/2; lo, hi = (k, hi) if rows(k) else (lo, k)
    for (o, uv, m), (x, y) in zip(R, rows(lo)): o.data.uv_layers['A'].data.foreach_set('uv', (uv*lo+np.array([x+pad/2, y+pad/2])).astype('f4').ravel())
    print('light texels per metre at 4096:', round(lo*4096, 2))
def main():
    print('pieces', len(OB), round(time.time()-T0)); [C().collection.objects.link(o) for o in OB]; C().view_layer.update()
    for o in OB:
        if o.name == 'SKY': continue
        for n in [u.name for u in o.data.uv_layers if u.name != 'T']: o.data.uv_layers.remove(o.data.uv_layers[n])
        t = o.data.uv_layers.get('T'); keep = o.data.materials and o.data.materials[0] and o.data.materials[0].name == 'pic'
        if not t: t = o.data.uv_layers.new(name='T')
        if keep: continue
        mw = o.matrix_world; ax = [(m.name[-1] if m and m.name[:3] in ('oak','wal') and m.name != 'wall' else '') for m in o.data.materials]; off = (hash((round(o.location.x,2), round(o.location.y,2), round(o.location.z,2)))%997)/10. if any(ax) else 0.
        for p in o.data.polygons:
            n = mw.to_3x3()@p.normal; a = max(range(3), key=lambda i: abs(n[i])); gr = ax[p.material_index] if ax else ''
            for i in p.loop_indices:
                q = mw@o.data.vertices[o.data.loops[i].vertex_index].co; X, Y, Z = q.x, q.z, -q.y; u, v2 = ((Z, Y), (X, Y), (X, Z))[{0:0,1:1,2:2}[a]]
                if gr: along = {'X':X,'Y':Y,'Z':Z}[gr]; rest = [c for c, k in ((X,'X'),(Y,'Y'),(Z,'Z')) if k != gr]; cross = rest[0] if (a == 0 and gr != 'X') is False and abs(n[{'X':0,'Y':2,'Z':1}['X' if gr != 'X' else 'Y']]) < .7 else rest[1]; u, v2 = along+off, cross+off*.37
                t.data[i].uv = (u, v2)
    print('mapped', round(time.time()-T0)); unwrap(); print('unwrapped', round(time.time()-T0)); o = join('Room', [x for x in OB if x.name != 'SKY']); sk = [x for x in bpy.data.objects if x.name.startswith('SKY')]; sky = join('Sky', sk); print(round(time.time()-T0), 'tris', sum(len(p.vertices)-2 for p in o.data.polygons), 'solids', len(SOL))
    json.dump(dict(mats=[[n, MAT[n][0], MAT[n][1], MAT[n][2], MAT[n][3]] for n in names], solids=SOL, pads=PADS, surf=SURF, spawn=SPAWN, lamps=LAMPS, size=[W,D,H]), open(HERE+'/room.json','w'))
    bpy.ops.wm.save_as_mainfile(filepath=HERE+'/room.blend')
main()
