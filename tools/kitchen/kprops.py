# Every prop in the kitchen. Sizes are real centimetres; the kitchen is 14x life size, so 1 cm = .14 game metres. Origin = middle of the base, front = -Y.
from mats import *
import random
U = .14; P = {}
def luv(o, mode='cyl', rep=1, z=None, x=None): # label coordinates: wrapped around, or flat from the front
    me = o.data; uv = me.uv_layers.get('L') or me.uv_layers.new(name='L'); zs = [v.co.z for v in me.vertices]; xs = [v.co.x for v in me.vertices]; z0, z1 = z or (min(zs), max(zs)); x0, x1 = x or (min(xs), max(xs)); ys = [v.co.y for v in me.vertices]
    for p in me.polygons:
        a0 = None
        for i in p.loop_indices:
            c = me.vertices[me.loops[i].vertex_index].co; v = (c.z-z0)/((z1-z0) or 1)
            if mode == 'cyl':
                a = math.atan2(c.x, -c.y)/(2*PI)+.5
                if a0 is None: a0 = math.atan2(p.center.x, -p.center.y)/(2*PI)+.5
                if a-a0 > .5: a -= 1
                if a-a0 < -.5: a += 1
                uv.data[i].uv = ((a+.25)*rep, v)
            elif mode == 'top': uv.data[i].uv = ((c.x-x0)/(x1-x0), (c.y-min(ys))/(max(ys)-min(ys)))
            else: s = 1 if p.normal.y < 0 else -1; uv.data[i].uv = (((c.x-x0)/(x1-x0)) if s > 0 else 1-(c.x-x0)/(x1-x0), v)
    return o
def L(pr, m, n=36, bevel=0, loc=(0,0,0), axis='Z', ids=None, k=U): return lathe([(r*k, h*k) for r, h in pr], tuple(c*k for c in loc), m, axis, n, bevel*k, ids=ids)
def S(pr, m, n=40, sub=4, **k): # rounded outline: the points are joined by a smooth curve
    q = [Vector(p) for p in pr]; out = []
    for i in range(len(q)-1):
        a, b, c, d = q[max(i-1,0)], q[i], q[i+1], q[min(i+2,len(q)-1)]
        for j in range(sub): t = j/sub; v = .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3); out.append((max(v.x,0), v.y))
    return L(out+[tuple(q[-1])], m, n, **k)
def Rg(pr, m, n=52): return lathe([(r*U, h*U) for r, h in pr], (0,0,0), m, 'Z', n, 0, closed=True) # ring without lids
def arc(l, r, z0, z1, half, sq=1., n=20): # curved label on the front of a bottle
    vs = [(math.sin(a)*r*U, -math.cos(a)*r*sq*U, z*U) for z in (z0,z1) for a in [half*(2*i/n-1) for i in range(n+1)]]; o = mesh('arc', vs, [(i,i+1,i+n+2,i+n+1) for i in range(n)], l); me = o.data; uv = me.uv_layers.new(name='L')
    bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); [bmesh.ops.reverse_faces(bm, faces=[f]) for f in bm.faces if f.normal.y > 0]; bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
        for i in p.loop_indices: k = me.loops[i].vertex_index; uv.data[i].uv = ((k%(n+1))/n, k//(n+1))
    return o
def B(s, loc, m, b=.3, rot=(0,0,0), seg=3, taper=None): return box(tuple(c*U for c in s), tuple(c*U for c in loc), m, b*U, rot, taper, seg)
def Cy(r, d, loc, m, axis='Z', b=.15, r2=None, n=28): return cyl(r*U, d*U, tuple(c*U for c in loc), m, axis, b*U, None if r2 is None else r2*U, n)
def To(R, r, loc, m, axis='Z', n=36, k=10, sc=(1,1,1)): return torus(R*U, r*U, tuple(c*U for c in loc), m, axis, n, k, sc)
def Ba(r, loc, m, sc=(1,1,1), n=24): return ball(r*U, tuple(c*U for c in loc), m, sc, n)
def Tu(a, b, ra, rb, m, n=14): return tube([c*U for c in a], [c*U for c in b], ra*U, rb*U, m, n, .05*U)
def Sw(path, w, t, m, side=(1,0,0), n=12, sub=5, sq=1.): f = lambda q: [x*U for x in q] if isinstance(q, (list, tuple)) else q*U; return sweep([[c*U for c in p] for p in path], f(w), f(t), m, side, n, sub, sq)
def Wire(path, r, m, n=8, sub=6): # round bar along any path
    P0 = [Vector(p)*U for p in path]; secs = []; up = Vector((.013,.02,1)).normalized()
    for i, p in enumerate(P0):
        d = (P0[min(i+1,len(P0)-1)]-P0[max(i-1,0)]).normalized(); x = d.cross(up if abs(d.dot(up)) < .95 else Vector((1,.01,0))).normalized(); secs.append((p, (r*U, r*U), x, x.cross(d).normalized()))
    for i in range(1, len(secs)): # keep the frame from flipping
        if secs[i][2].dot(secs[i-1][2]) < 0: c, r0, x, y = secs[i]; secs[i] = (c, r0, -x, -y)
    return loft(secs, m, n, sub)
def warp(o, f):
    for v in o.data.vertices: v.co = Vector(f(*v.co))
    o.data.update(); return o
def turn(o, rot, loc=(0,0,0)): o.rotation_euler = rot; o.location = [c*U for c in loc]; apply(o, True); return o
def ground(objs): # rest the lot on z = 0
    C().view_layer.update(); z = min((o.matrix_world@v.co).z for o in objs for v in o.data.vertices)
    for o in objs: o.location.z -= z; apply(o, True)
    return objs
def dimple(o, amp, sc): # tiny bumps, so big fruit does not look like plastic
    for v in o.data.vertices: v.co += v.normal*(noise.noise(v.co*sc)*amp*U)
    return o
def leaf(l, w, loc, rot, m='leaf', bend=.3):
    vs, fs = [], []; n = 7
    for i in range(n+1):
        t = i/n; ww = w*math.sin(PI*min(1, t*.96+.04))**.8*(1-.25*t); z = -bend*l*t*t
        for s, dz in ((-1,.18*w),(0,0),(1,.18*w)): vs.append((s*ww/2*U, t*l*U, (z+dz*math.sin(PI*t))*U))
    for i in range(n):
        for q in (0,1): a = i*3+q; fs.append((a, a+1, a+4, a+3))
    vs += [(x, y, z-.05*U) for x, y, z in vs]; k = (n+1)*3; fs += [tuple(q+k for q in reversed(f)) for f in fs[:]]
    o = mesh('leaf', vs, fs, m); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return turn(o, rot, loc)
def prop(name):
    def d(f): P[name] = f; return f
    return d
# ───────── fruit and vegetables
def apple(m):
    o = S([(0,.9),(1.0,.35),(2.2,0),(3.1,.6),(3.9,2.4),(4.1,4.2),(3.7,6.0),(2.7,7.1),(1.5,7.3),(.7,6.7),(0,6.2)], m, 40)
    warp(o, lambda x,y,z: (x*(1+.045*math.cos(5*math.atan2(y,x))*(1-z/(7*U))), y*(1+.045*math.cos(5*math.atan2(y,x))*(1-z/(7*U))), z*(1+.03*math.sin(3*math.atan2(y,x))))); return [o, Wire([(0,0,6.1),(.1,0,7.2),(.5,.1,8.6)], .17, 'stem'), leaf(3.2, 1.6, (.2,0,7.6), (.35,0,-1.1))]
P['apple'] = lambda: apple('apple'); P['appleGreen'] = lambda: apple('appleg')
P['orange'] = lambda: [dimple(Ba(4.3, (0,0,4.2), 'orange', (1,1,.97), 40), .10, 3.2), Cy(.35,.2,(0,0,8.4),'stem'), *[leaf(.9,.5,(0,0,8.42),(.1,0,k*1.257),'leafd') for k in range(5)]]
@prop('lemon')
def _(): o = S([(0,-5),(.55,-4.9),(.9,-4.4),(1.9,-3.7),(2.8,-2.2),(3.15,0),(2.8,2.2),(1.9,3.6),(1.0,4.2),(.6,4.6),(0,4.7)], 'lemon', 32, axis='X'); return ground([dimple(o, .10, 3.)])
@prop('pear')
def _(): return [S([(0,.5),(1.2,.05),(2.6,.5),(3.7,2.2),(3.9,3.9),(3.3,5.9),(2.2,7.7),(1.65,9.2),(1.3,10.3),(.6,10.7),(0,10.4)], 'pear', 36), Wire([(0,0,10.3),(.2,0,11.4),(.8,.1,12.5)], .18, 'stem'), leaf(3, 1.5, (.3,0,11.5), (.2,0,-2.2))]
@prop('bananas')
def _():
    R = []
    for i, a in enumerate((-.42,0,.42)):
        pts = [(0,-7.5,6.5),(0,-6.2,3.4),(0,-3,1.0),(0,1.4,.4),(0,5.2,1.8),(0,7.6,4.6),(0,8.4,6.4)]; o = loft([(Vector(p)*U, (r*U, r*U*.92), (1,0,0), y) for p, r, y in zip(pts, (.5,1.35,1.85,1.95,1.7,.95,.55), ((0,.9,.4),(0,.8,.6),(0,.4,.9),(0,-.1,1),(0,-.5,.85),(0,-.8,.6),(0,-.9,.4)))], 'banana', 6, 5, 1.0); finish(o, 'banana', .22*U, 2)
        t = Tu((0,8.35,6.3),(0,8.7,7.2),.5,.35,'bantip',8); s = Tu((0,-7.4,6.3),(0,-8.2,8.4),.52,.62,'banana',8); j = join('b', [o, t, s]); R.append(turn(j, (.10,0,a), (a*7.5,0,0)))
    return ground(R+[Ba(1.1,(0,-8.6,8.8),'bantip',(1.7,.8,.9),12)])
@prop('tomato')
def _(): o = S([(0,.6),(1.4,.05),(3.2,.7),(4.1,2.6),(4.0,4.4),(2.8,5.9),(1.2,6.1),(0,5.4)], 'tomato', 40); warp(o, lambda x,y,z: (x*(1+.05*math.cos(6*math.atan2(y,x))*z/(6*U)), y*(1+.05*math.cos(6*math.atan2(y,x))*z/(6*U)), z)); return [o, Cy(.3,1.3,(0,0,6.2),'leafd',r2=.22), *[leaf(2.3,.7,(0,0,5.95),(.05,0,k*1.257),'leaf',.25) for k in range(5)]]
@prop('carrot')
def _(): o = L([(0,-9.5),(.25,-9),(.8,-6.5),(1.35,-3),(1.8,1),(2.15,4.8),(1.9,6.4),(1.1,6.9),(0,6.8)], 'carrot', 24, axis='Y'); dimple(o, .16, 5.); return ground([o, *[leaf(6+i%3, 1.3, (0,6.6,0), (.55*math.sin(i*2.1),0,.38*math.cos(i*1.7)), 'leaf' if i%2 else 'leafd', .15) for i in range(8)]])
@prop('onion')
def _(): return [S([(0,.35),(.6,0),(1.2,.3),(2.8,1.2),(3.9,3.2),(3.7,5.0),(2.3,6.7),(1.0,7.8),(.6,9.2),(.85,10.4),(.3,10.5),(0,9.8)], 'onion', 32), *[Wire([(math.cos(k)*.5,math.sin(k)*.5,.3),(math.cos(k)*1.3,math.sin(k)*1.3,.05)], .06, 'crumb', 5, 2) for k in range(6)]]
@prop('eggplant')
def _(): o = S([(0,0),(1.6,.2),(3.3,1.4),(4.0,4),(3.7,7.5),(2.8,11),(2.2,14),(1.6,15.6),(0,15.9)], 'eggplant', 32); warp(o, lambda x,y,z: (x+.09*U*(z/U/4)**2.2, y, z)); return ground([turn(join('e', [o, turn(Cy(.55,2.6,(0,0,0),'leafd',r2=.4), (0,.35,0), (2.1,0,16.6)), *[turn(leaf(3,1.7,(0,0,0),(-.75,0,k*1.257),'leafd',.35), (0,.25,0), (1.75,0,15.8)) for k in range(5)]]), (0,1.36,.35))])
@prop('broccoli')
def _(): random.seed(4); return [L([(0,0),(1.5,0),(1.7,.4),(1.6,3.5),(2.4,6.2),(0,6.6)], 'stalk', 14), *[Tu((0,0,4),(math.cos(k)*3,math.sin(k)*3,8),.9,1.0,'stalk',10) for k in range(0,6)], *[dimple(Ba(random.uniform(1.7,2.5), (math.cos(i*2.4)*r, math.sin(i*2.4)*r, 11.6-r*.62), 'broc', (1,1,.85), 14), .5, 9.) for i in range(17) for r in (4.4*math.sqrt(i/17),)]]
@prop('mushroom')
def _(): return [L([(0,0),(1.4,0),(1.65,.5),(1.35,2.4),(1.45,4.2),(0,4.4)], 'mush', 24), S([(1.3,3.9),(3.7,3.7),(4.1,4.1),(4.0,5.0),(3.1,6.6),(1.6,7.5),(0,7.75)], 'mush', 36), Cy(3.6,.3,(0,0,3.8),'gill',b=.05)]
@prop('avocado')
def _(): o = S([(0,0),(1.6,.3),(3.0,1.8),(3.5,3.8),(3.0,6.2),(2.0,8.4),(1.3,9.8),(0,10.4)], 'avosk', 36); bm = bmesh.new(); bm.from_mesh(o.data); r = bmesh.ops.bisect_plane(bm, geom=bm.verts[:]+bm.edges[:]+bm.faces[:], plane_co=(0,0,0), plane_no=(0,-1,0), clear_outer=True); e = [x for x in r['geom_cut'] if isinstance(x, bmesh.types.BMEdge)]; f = bmesh.ops.contextual_create(bm, geom=e)['faces']; bm.to_mesh(o.data); bm.free(); o.data.materials.append(M['avoin']); [setattr(p, 'material_index', 1) for p in o.data.polygons if p.normal.y < -.99]; finish(o, 'avosk', .12*U, 2); return ground([turn(join('a', [o, Ba(1.55,(0,-.2,3.6),'pit')]), (-1.35,0,0))])
@prop('melon')
def _(): r = 11; o = L([(0,-r)]+[(r*math.cos(a), r*math.sin(a)) for a in [(-PI/2)+i*PI/2/10 for i in range(1,10)]]+[(r,0)], 'melonr', 48); return ground([turn(join('m', [o, L([(0,.05),(r-.9,.05),(r-.7,.1),(r-.7,0)], 'melonf', 48), Rg([(r-.95,.0),(r-.95,.12),(r-.02,.08),(r,-.3)], 'melonw')]), (.5,.12,0))])
@prop('melonSlice')
def _(): r = 11; pts = [(-r*math.cos(a), r-r*math.sin(a)*1.) for a in [i*PI/14 for i in range(15)]]; f = lambda k, w, m, e: warp(prof([(x*U*k, (r-(r-z)*k)*U) for x, z in pts], w*U, m, .12*U, res=1), lambda x,y,z: (y, x, z)); return ground([f(1,2.6,'melonr',0), f(.965,2.66,'melonw',0), f(.90,2.72,'melonf',0)])
@prop('pineapple')
def _():
    o = L([(0,0),(3.4,.2),(4.8,2.4),(5.4,6.5),(5.0,11),(3.4,14.6),(0,15.2)], 'pine', 30); R = [o]
    for j in range(9):
        z = 1.7+j*1.55; r = 5.45*math.sqrt(max(.05, 1-((z-6.8)/9.2)**2)); n = 12
        for i in range(n): a = (i+.5*(j%2))*2*PI/n; s = turn(cyl(1.35*U, .9*U, (0,0,0), 'pine', 'Z', 0, .25*U, 4), (0, PI/2-(z-6.8)*.07, a), (math.cos(a)*r, math.sin(a)*r, z)); R.append(s)
    for j in range(4):
        for i in range(8-j): R.append(leaf(6.5+j*1.6, 1.5, (0,0,14.6+j*.5), (.35+j*.33,0,i*2*PI/(8-j)+j*.4), 'leafd' if i%2 else 'leaf', .35-.07*j))
    return R
@prop('strawberry')
def _(): return ground([turn(join('s', [dimple(S([(0,0),(.7,.25),(1.7,1.6),(2.3,3.3),(1.9,4.4),(0,4.7)], 'strawb', 26), .10, 7.), *[leaf(1.8,.8,(0,0,4.6),(.0,0,k*1.05),'leaf',.3) for k in range(6)], Wire([(0,0,4.6),(.1,0,5.6)], .12, 'leafd', 6, 2)]), (.95,.2,0))])
@prop('chili')
def _(): return ground([Wire([(-6,0,.2),(-4,.6,.3),(-1,.9,.4),(2,.5,.4),(4,0,.5)], .1, 'chili'), loft([(Vector(p)*U,(r*U,r*U),(0,1,0),(0,0,1)) for p, r in (((-7,-.6,0),.05),((-5,.4,0),.5),((-2,1,0),.85),((1.6,.8,0),1.1),((4,0,0),1.15),((4.9,-.2,0),.7))], 'chili', 16, 5), Tu((4.6,-.15,0),(5.2,-.3,.05),.95,.6,'leafd'), Wire([(5.1,-.3,.05),(6.3,-.6,.5),(7.1,-.7,1.3)], .22, 'leafd')])
@prop('pumpkin')
def _(): o = L([(0,1.2),(3,.2),(7,.6),(10.6,4),(11.4,8),(10,12.4),(6.4,14.9),(3,14.9),(0,13.2)], 'pumpkin', 80); warp(o, lambda x,y,z: (x*(1-.09*abs(math.cos(5*math.atan2(y,x)))**6), y*(1-.09*abs(math.cos(5*math.atan2(y,x)))**6), z)); return [o, Wire([(0,0,13),(.2,0,15.5),(1.3,.3,17.6),(2.6,.4,18.4)], .95, 'stem', 7)]
# ───────── bakery and dairy
@prop('loaf')
def _():
    o = loft([(Vector((x,0,4.2))*U,(w*U,h*U),(0,1,0),(0,0,1)) for x, w, h in ((-13,.3,.3),(-12.4,2.8,2.4),(-10,5.0,4.0),(-5,6.1,4.9),(0,6.4,5.1),(5,6.1,4.9),(10,5.0,4.0),(12.4,2.8,2.4),(13,.3,.3))], 'crust', 28, 4, 1.15); dimple(o, .35, 1.6)
    for k in (-7.5,-2.5,2.5,7.5): warp(o, lambda x,y,z,k=k: (x,y,z-(.75*U*math.exp(-((x-y*.35)/U-k)**2/.5) if z > 6*U else 0)))
    return ground([o])
@prop('baguette')
def _():
    o = loft([(Vector((x,0,3))*U,(w*U,h*U),(0,1,0),(0,0,1)) for x, w, h in [(-27,.2,.2)]+[(-26+i*2.6, 3.0*min(1,(1.2+min(i,20-i))/3.4), 2.5*min(1,(1.2+min(i,20-i))/3.4)) for i in range(21)]+[(27,.2,.2)]], 'crust', 20, 2, 1.1); dimple(o, .25, 1.8)
    for k in range(-20,21,8): warp(o, lambda x,y,z,k=k: (x,y,z-(.6*U*math.exp(-((x-y*1.6)/U-k)**2/.7) if z > 3.6*U else 0)))
    return ground([o])
def slice_pts(s=1): return [(-5*s,0,.8),(5*s,0,.8),(5*s,6.5*s,.9),(6*s,8.6*s,1.8),(3.6*s,10.8*s,2.2),(-3.6*s,10.8*s,2.2),(-6*s,8.6*s,1.8),(-5*s,6.5*s,.9)]
@prop('toastSlice')
def _(): f = lambda s, w, m, dz: warp(prof([(x*U, (z+dz)*U, r*U) for x, z, r in slice_pts(s)], w*U, m, .14*U), lambda x,y,z: (y, x, z)); return ground([turn(join('t', [f(1,1.5,'crust2',0), f(.93,1.58,'toast',.38)]), (-.12,0,0))])
@prop('croissant')
def _():
    n = 13; R = []
    for i in range(n): a = (i-(n-1)/2)*.235; t = 1-abs(i-(n-1)/2)/((n-1)/2); r = .9+2.7*t**.8; c = Vector((math.sin(a)*8.2, -math.cos(a)*8.2+8.2, r*.86)); R.append(turn(lathe([(0,-1.0*U),(r*.72*U,-.95*U),(r*U,-.1*U),(r*.92*U,.6*U),(r*.55*U,1.3*U),(0,1.35*U)], (0,0,0), 'crust2', 'X', 18), (0,0,a+(0 if a > 0 else PI)), tuple(c)))
    return ground(R)
def donut(ice):
    d = To(3.6,1.75,(0,0,1.7),'crust2',n=40,k=18); t = To(3.6,1.80,(0,0,0),ice,n=60,k=18); warp(t, lambda x,y,z: (x,y,z+1.86*U)); bm = bmesh.new(); bm.from_mesh(t.data); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < (1.95+.38*math.sin(5*math.atan2(v.co.y,v.co.x))+.22*math.sin(11*math.atan2(v.co.y,v.co.x)))*U], context='VERTS'); bm.to_mesh(t.data); bm.free(); random.seed(2); R = [d, t]
    for i in range(34): a = random.uniform(0,6.28); q = random.uniform(-.85,.85); R.append(turn(cyl(.13*U,.75*U,(0,0,0),'spr%d'%(i%5),'X',.04*U,n=7), (0,q*.4,random.uniform(0,3)), (math.cos(a)*(3.6+1.78*math.sin(q)), math.sin(a)*(3.6+1.78*math.sin(q)), 1.9+1.80*math.cos(q))))
    return R
P['donutPink'] = lambda: donut('icepink'); P['donutChoc'] = lambda: donut('icechoc')
@prop('cupcake')
def _(): w = L([(0,0),(2.6,0),(3.7,4.2),(3.5,4.3),(0,4.2)], 'wrapper', 72); warp(w, lambda x,y,z: (x*(1+.05*math.cos(24*math.atan2(y,x))), y*(1+.05*math.cos(24*math.atan2(y,x))), z)); f = [To(3.0-i*.62, 1.05-.13*i, (0,0,4.6+i*1.25), 'icewhite' , n=36, k=12) for i in range(4)]; return [w, L([(0,3.9),(3.5,4.1),(3.6,4.8),(0,5.4)], 'cakey', 30), *f, L([(0,4),(1.8,5),(.6,9.2),(0,9.6)], 'icewhite', 20), Ba(1.05,(0,0,10.0),'tomato'), Wire([(0,0,10.8),(.3,0,12.2),(1,.2,13)], .07, 'leafd', 6)]
@prop('cookie')
def _(): random.seed(7); return [dimple(S([(0,0),(4.0,0),(4.5,.45),(4.2,1.05),(2.5,1.45),(0,1.55)], 'cookie', 44), .25, 3.), *[turn(B((.95,.95,.7),(0,0,0),'choc',.2), (random.random(),random.random(),random.random()*3), (math.cos(i*2.4)*r, math.sin(i*2.4)*r, 1.5-.05*r)) for i in range(13) for r in (3.6*math.sqrt((i+.4)/13),)]]
@prop('cheese')
def _():
    o = prof([(-6*U,0,.1*U),(7*U,0,.1*U),(7*U,6.2*U,.2*U),(-6*U,6.2*U,.2*U)], 9*U, 'cheese', .22*U); warp(o, lambda x,y,z: (x*(.10+.9*(y/U+6)/13), y, z)); random.seed(3); cs = []
    for x, y, z, r in ((3.2,3,4.6,1.5),(-2.6,4.2,1.8,1.2),(1.9,-.5,6.4,1.3),(-1.5,3.4,6.3,1.0),(0,7.1,3.6,1.6),(2.8,6.9,1.3,.8),(-3.2,6.8,5,1.0),(2.4,0,2.0,1.0),(-2.2,.4,3.8,1.1),(.2,-2.6,6.3,.7)): cs.append(Ba(r,(x,y,z),'cheesein',n=16))
    return ground([cut(o, *cs)])
@prop('cheeseWheel')
def _(): o = L([(0,0),(8.6,0),(9.2,.6),(9.2,6.4),(8.6,7),(0,7)], 'rindred', 56); k = mesh('w', [(0,0,-U),(-7*U,-13*U,-U),(7*U,-13*U,-U),(0,0,9*U),(-7*U,-13*U,9*U),(7*U,-13*U,9*U)], [(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)], 'cheese'); o = cut(o, k); return [o, turn(join('p', [mesh('w2', [(0,0,0),(-4.4*U,-8.2*U,0),(4.4*U,-8.2*U,0),(0,0,6.9*U),(-4.4*U,-8.2*U,6.9*U),(4.4*U,-8.2*U,6.9*U)], [(0,1,2),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)], 'cheese')]), (0,0,.3), (1.6,-6.5,0))]
@prop('egg')
def _(): return ground([turn(S([(0,0),(1.2,.25),(2.1,1.4),(2.3,2.6),(1.95,4.1),(1.1,5.3),(0,5.8)], 'egg', 32), (0,1.2,.4))])
@prop('eggCarton')
def _():
    t = B((25,10.5,3.2),(0,0,1.8),'pulp',.7); cs = [Ba(2.5,(-10+i*4,-2.4+j*4.8,4.0),'pulp',n=16) for i in range(6) for j in range(2)]; R = [cut(t, *cs)]
    for i in range(6):
        for j in range(2):
            if (i, j) in ((4,1),): continue
            R.append(turn(S([(0,0),(1.2,.25),(2.1,1.4),(2.3,2.6),(1.95,4.1),(1.1,5.3),(0,5.8)], 'egg' if (i*3+j)%4 else 'eggw', 18, 2), (0,0,i), (-10+i*4,-2.4+j*4.8,1.7)))
    return ground(R+[turn(B((25,10.5,2.2),(0,0,0),'pulp',.8), (-1.25,0,0), (0,8.2,6.2))])
@prop('milk')
def _(): f = B((9.5,9.5,16),(0,0,8),'cream',.2); f.data.materials[0] = M['L_milk']; luv(f,'box'); r = prof([(-4.75*U,0),(4.75*U,0),(.35*U,4.6*U),(-.35*U,4.6*U)], 9.5*U, 'blue', .12*U); r.location.z = 16*U; apply(r,True); return [f, r, B((9.5,.7,2),(0,0,21.4),'blue',.12), Cy(1.5,1.2,(0,-3.0,18.6),'red','Z',.2)]
@prop('juice')
def _(): f = B((7,4.6,11.5),(0,0,5.75),'cream',.2); f.data.materials[0] = M['L_juice']; luv(f,'box'); return [f, Tu((1.6,.6,11.3),(1.6,.6,15),.3,.3,'white'), Tu((1.6,.6,14.8),(-.6,.6,16.6),.3,.3,'red')]
@prop('butter')
def _(): return [B((15,9,.9),(0,0,.5),'cream',.35), B((11,5.2,4),(0,0,3),'butter',.35), turn(B((.8,5.4,4.1),(0,0,0),'butter',.2), (0,-.32,0), (6.3,0,2.95))]
# ───────── packets, tins, jars
def cereal(l): f = B((20,7,29),(0,0,14.5),'cream',.25); f.data.materials[0] = M[l]; f.data.materials.append(M['L_side']); luv(f,'box'); return f
def boxed(l, w, d, h, sides='card', b=.2): # printed front and back, plain sides and top
    f = B((w,d,h),(0,0,h/2),'cream',b); f.data.materials.clear(); [f.data.materials.append(M[k]) for k in (l, sides)]
    for p in f.data.polygons: p.material_index = 0 if abs(p.normal.y) > .7 else 1
    return luv(f,'box')
P['cereal1'] = lambda: [boxed('L_cereal1',20,7,29,'orangep')]; P['cereal2'] = lambda: [boxed('L_cereal2',20,7,29,'blue')]; P['pasta'] = lambda: [boxed('L_pasta',11,5,24,'navy')]; P['tea'] = lambda: [boxed('L_tea',14,8,10.5,'green')]; P['matches'] = lambda: [boxed('L_match',11,2.6,6.2,'red'), B((10.4,2.0,.5),(0,0,6.2),'card',.1)]
def tin(l, r=3.7, h=10.6): t = luv(L([(r,.7),(r,h-.7)], l, 44),'cyl'); bm = bmesh.new(); bm.from_mesh(t.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4], context='FACES'); bm.to_mesh(t.data); bm.free(); return [t, L([(0,.25),(r-.45,.25),(r-.4,0),(r+.05,0),(r+.12,.35),(r,.75)], 'tin', 44), L([(r,h-.75),(r+.12,h-.35),(r+.05,h),(r-.4,h),(r-.45,h-.3),(r-1.2,h-.3),(r-1.35,h-.18),(0,h-.18)], 'tin', 44)]
P['soup1'] = lambda: tin('L_soup1'); P['soup2'] = lambda: tin('L_soup2'); P['beans'] = lambda: tin('L_beans', 4.6, 8.6); P['soda'] = lambda: [luv(L([(3.25,1.1),(3.3,1.3),(3.3,10.2),(3.1,10.7)], 'L_soda', 40),'cyl',z=(1*U,10.8*U)), L([(0,.6),(2.2,.6),(2.5,0),(2.8,.1),(3.27,1.15)], 'tin', 40), L([(3.12,10.65),(2.7,11.5),(2.75,11.8),(2.5,11.8),(2.4,11.4),(0,11.4)], 'tin', 40), B((1.0,2.0,.12),(0,-.4,11.6),'steelr',.05)]
@prop('sardines')
def _(): f = B((11,7,2.6),(0,0,1.3),'tin',1.0); t = B((10,6,.12),(0,0,2.62),'tin',.0); t.data.materials[0] = M['L_sardine']; luv(t,'top'); return [f, t, To(.75,.13,(3.9,0,2.85),'steel',n=20,k=6)]
def jar(l, fill, lid, r=3.8, h=9.5, lab=(2.2,7.0)): b = L([(0,0),(r-.5,0),(r,.5),(r,h-1.8),(r-.55,h-.7),(r-.6,h)], fill, 40); t = luv(L([(r+.04,lab[0]),(r+.06,lab[0]+.05),(r+.06,lab[1]-.05),(r+.04,lab[1])], l, 40),'cyl'); c = L([(0,h+1.4),(r-.5,h+1.4),(r-.15,h+1.15),(r-.15,h-.3),(r-.4,h-.35)], lid, 48); return [b, t, c]
P['jam1'] = lambda: jar('L_jam1','jamr','gingham'); P['jam2'] = lambda: jar('L_jam2','jamb','gingham'); P['peanut'] = lambda: jar('L_peanut','nut','red',4.2,10.5,(2,8)); P['pickles'] = lambda: jar('L_pickle_l','pickle','green',4.4,13,(3.5,9)); P['spice1'] = lambda: jar('L_spice1','sprr','black',2.2,7.6,(1.5,5.2)); P['spice2'] = lambda: jar('L_spice2','sprg','black',2.2,7.6,(1.5,5.2))
@prop('honey')
def _(): return [L([(0,0),(3.4,0),(4.3,1),(4.5,4),(4.2,7),(3.2,8.4),(3.1,9)], 'honey', 40), luv(L([(4.42,2.2),(4.58,3.8),(4.45,6.1)], 'L_honey_l', 40),'cyl'), L([(3.4,8.6),(3.5,8.7),(3.5,10),(3.2,10.3),(0,10.3)], 'brass', 40)]
@prop('ketchup')
def _(): return [L([(0,0),(2.9,0),(3.3,.6),(3.4,6),(3.0,11),(2.0,14.4),(1.5,15.6)], 'tomato', 40), luv(L([(3.4,3.4),(3.46,3.5),(3.42,6.5),(3.22,9.4),(3.18,9.5)], 'L_ketchup', 40),'cyl'), L([(2.0,15.0),(2.1,15.2),(2.0,17.4),(1.7,17.7),(0,17.7)], 'white', 32)]
@prop('mustard')
def _(): return [L([(0,0),(3.0,0),(3.3,.5),(3.3,9.6),(2.6,11.2),(2.2,11.6)], 'yellow', 40), luv(L([(3.3,2.2),(3.36,2.3),(3.36,8.6),(3.3,8.7)], 'L_mustard', 40),'cyl'), L([(2.5,11.3),(2.5,12.4),(1.4,13),(.5,16.4),(.35,17),(0,17)], 'red', 32)]
def bag(l, w, d, h, m):
    o = loft([(Vector((0,0,z*h))*U,(x*w/2*U,y*d/2*U),(1,0,0),(0,1,0)) for z, x, y in ((0,.96,.94),(.03,1.0,1.0),(.3,1.03,1.05),(.62,1.0,1.02),(.80,.99,.86),(.90,.98,.34),(.965,.98,.22))], l, 40, 3, 2.6); dimple(o, .30, 1.5); luv(o,'box',z=(0,h*U*.97)); return [o, B((w*.99,1.5,3.0),(0,-.2,h*.965),m,.35), B((w*1.0,.5,1.6),(0,-1.1,h*.955),m,.2)]
P['flour'] = lambda: bag('L_flour',13,8.5,22,'cream'); P['sugar'] = lambda: bag('L_sugar',11,8,18,'pink'); P['rice'] = lambda: bag('L_rice',17,10,28,'beech')
@prop('oliveOil')
def _(): return [L([(0,0),(3.2,0),(3.6,.5),(3.6,15),(3.0,17.6),(1.5,20.4),(1.35,24.4),(1.6,24.6),(1.6,25.4)], 'glassa', 36), luv(L([(3.6,4),(3.66,4.1),(3.66,12.4),(3.6,12.5)], 'L_oil', 36),'cyl'), L([(1.65,24.2),(1.7,27),(1.4,27.3),(0,27.3)], 'black', 28)]
@prop('wine')
def _(): return [L([(0,.6),(2.6,.2),(3.4,0),(3.7,.5),(3.7,18),(3.2,20.6),(1.7,23.4),(1.4,29),(1.6,29.2)], 'glassw', 36), luv(L([(3.7,5),(3.76,5.1),(3.76,14.4),(3.7,14.5)], 'L_wine', 36),'cyl'), L([(1.55,24.6),(1.55,29.2),(1.75,29.3),(1.75,30.4),(0,30.5)], 'jamr', 28)]
@prop('soy')
def _(): return [L([(0,0),(2.6,0),(3.0,.5),(3.0,5),(2.2,8.6),(1.2,11),(1.1,13)], 'dark2', 32), luv(L([(3.0,1.2),(3.05,1.3),(3.05,4.9),(3.0,5.0)], 'L_soy', 32),'cyl'), L([(1.6,12.4),(1.7,12.6),(1.6,14.4),(.8,15),(0,15)], 'red', 24)]
def book(l, w, h, d, m, a=0): c = [B((w,.35,h),(0,-d/2,h/2),m,.08), B((w,.35,h),(0,d/2,h/2),m,.08), B((.35,d+.3,h),(-w/2,0,h/2),m,.1), B((w-.9,d-.3,h-.8),(.1,0,h/2),'pages',.05)]; t = B((w-.1,.06,h-.1),(0,-d/2-.18,h/2),m,0); t.data.materials[0] = M[l]; luv(t,'box'); return [turn(join('bk', c+[t]), (-PI/2+a,0,0), (0,-h/2,d/2+.2))]
P['bookRed'] = lambda: ground(book('L_book1',17,23,3.4,'red')); P['bookBlue'] = lambda: ground(book('L_book2',17,23,2.8,'teal')); P['bookGreen'] = lambda: ground(book('L_book3',16,21,3.0,'cream'))
# ───────── crockery, pots and tools
def mug(m, inn='cream'): return [L([(0,.35),(2.8,.35),(3.0,0),(3.5,.1),(3.9,.7),(4.0,2),(4.0,9.2),(3.85,9.5),(3.65,9.2),(3.6,1.4),(3.2,1.0),(0,1.0)], m, 44), L([(0,7.6),(3.62,7.6)], 'choc', 40), Wire([(3.8,0,7.8),(5.4,0,8.0),(6.6,0,6.6),(6.5,0,4.2),(5.2,0,2.6),(3.8,0,2.5)], .55, m, 12, 7)]
P['mugRed'] = lambda: mug('red'); P['mugBlue'] = lambda: mug('enamelb'); P['mugCream'] = lambda: mug('stonew'); P['mugYellow'] = lambda: mug('yellow')
@prop('teacup')
def _(): return [L([(0,.5),(3,.4),(3.4,.1),(5.5,.9),(7.4,1.9),(7.5,2.1),(5.4,1.4),(3,.9),(0,.9)], 'white', 48), L([(0,1.2),(2,1.2),(2.3,.9),(2.6,1.3),(4.0,3.2),(4.7,6.0),(4.85,6.7),(4.65,6.7),(4.3,5.4),(3.4,2.9),(0,2)], 'white', 48), To(4.76,.10,(0,0,6.7),'brass',n=48,k=6), To(7.45,.10,(0,0,2.02),'brass',n=56,k=6), L([(0,5.4),(4.2,5.4)], 'honey', 40), Wire([(4.4,0,5.7),(5.9,0,6.0),(6.6,0,4.8),(5.8,0,3.4),(3.9,0,3.2)], .32, 'white', 10, 6)]
def bowl(m, r=8, h=7): return [L([(0,.5),(r*.40,.4),(r*.42,0),(r*.5,.0),(r*.52,.6),(r*.78,h*.3),(r*.95,h*.68),(r,h-.2),(r-.15,h),(r-.35,h-.2),(r*.90,h*.68),(r*.70,h*.34),(r*.4,1.4),(0,1.2)], m, 56)]
P['bowlMint'] = lambda: bowl('mint')+[To(7.7,.16,(0,0,6.2),'white',n=56,k=6)]; P['bowlBig'] = lambda: bowl('stonew',13,11)
P['fruitBowl'] = lambda: bowl('enamelb',13,8)+[turn(join('f',apple(['apple','appleg'][i%2])),(.3*math.sin(i*3),.4*math.cos(i*2),i),(math.cos(i*1.257)*6.6,math.sin(i*1.257)*6.6,4.0)) for i in range(5)]+[dimple(Ba(4.3,(0,0,8.6),'orange',n=28),.1,3.2), dimple(Ba(4.0,(5.2,4.0,10.4),'orange',n=28),.1,3.2)]
@prop('plates')
def _(): f = lambda z, m: L([(0,z+.3),(6,z+.3),(6.4,z),(7.4,z+.2),(11.2,z+1.7),(11.4,z+1.95),(11.1,z+2.0),(7.4,z+.8),(0,z+.7)], m, 56); return [f(i*.95, ('white','mint','white','yellow','white','mint')[i]) for i in range(6)]
@prop('plate')
def _(): return [L([(0,.3),(7,.3),(7.4,0),(8.4,.2),(12.2,1.9),(12.4,2.15),(12.1,2.2),(8.4,.85),(0,.75)], 'white', 64), To(11.7,.16,(0,0,2.06),'blue',n=64,k=6), To(8.6,.10,(0,0,.98),'blue',n=56,k=6)]
@prop('kettle')
def _(): return [L([(0,.2),(8.6,.2),(9.2,.8),(9.4,2),(8.9,7),(7.2,11.6),(4.6,14),(4.4,14.2)], 'red', 48), To(9.25,.25,(0,0,1.2),'steel',n=48,k=8), L([(4.7,14),(4.8,14.4),(3.6,15.4),(1.2,16),(0,16.1)], 'red', 40), Ba(1.2,(0,0,17.2),'black'), Wire([(0,-8.4,6),(0,-11.6,8),(0,-13.0,11.2),(0,-14.8,12.6)], 1.25, 'red', 16, 6), Wire([(0,7.6,11.0),(0,8.6,17),(0,5.4,21.6),(0,0,23),(0,-5.4,21.6),(0,-7.4,17.5),(0,-6.6,12.0)], .5, 'steel', 10, 6), Wire([(0,5.2,21.8),(0,0,23.05),(0,-5.2,21.8)], 1.05, 'black', 14, 8)]
@prop('teapot')
def _(): return [L([(0,.3),(4.2,.3),(4.5,0),(5,.3),(7.4,2.8),(8.2,6),(7.2,9.8),(4.6,11.8),(4.2,12)], 'teal', 48), L([(4.4,11.8),(4.5,12.2),(3.4,13.2),(1.2,13.8),(0,13.9)], 'teal', 40), Ba(1.15,(0,0,14.7),'brass'), Wire([(7.2,0,4.4),(9.8,0,5.6),(11.2,0,8.4),(13.2,0,10.4)], 1.1, 'teal', 16, 6), Wire([(-6.8,0,9.8),(-10.4,0,10.4),(-12.0,0,7.6),(-10.6,0,4.6),(-7.6,0,3.8)], .6, 'teal', 12, 7), To(8.12,.12,(0,0,6.4),'brass',n=56,k=6)]
def pot(m, r=11, h=13, lid=True): R = [L([(0,0),(r-.6,0),(r,.6),(r,h-.4),(r+.4,h),(r-.1,h+.1),(r-.4,h-.4),(r-.4,1.2),(0,.9)], m, 56)]; [R.append(Wire([(s*(r-.1),-2.6,h*.72),(s*(r+2.4),-2.4,h*.74),(s*(r+2.8),0,h*.74),(s*(r+2.4),2.4,h*.74),(s*(r-.1),2.6,h*.72)], .5, 'brass' if m != 'steel' else 'steelr', 10, 5)) for s in (-1,1)]; return R+([L([(r+.3,h+.1),(r+.35,h+.5),(r*.8,h+1.5),(r*.3,h+2.4),(0,h+2.5)], m, 56), Cy(.7,1.4,(0,0,h+3.0),'steelr'), Ba(1.5,(0,0,h+4.2),'black',(1,1,.7))] if lid else [])
P['pot'] = lambda: pot('steel'); P['casserole'] = lambda: pot('orangep',12,9); P['pan'] = lambda: [L([(0,0),(10.6,0),(11.2,.4),(13,3.9),(13.2,4.2),(12.9,4.25),(12.6,4.0),(10.8,.8),(0,.7)], 'iron', 56), Sw([(0,-12.4,3.2),(0,-15,4.8),(0,-20,5.9),(0,-28,6.4),(0,-32,6.0)], [1.4,1.0,1.1,1.4,1.2],[.45,.5,.6,.7,.5], 'iron'), *[Cy(.35,.4,(s*.7,-12.0,2.9),'steelr') for s in (-1,1)]]; P['saucepan'] = lambda: [L([(0,0),(7.6,0),(8.1,.5),(8.1,8.6),(8.5,9),(8.1,9.1),(7.7,8.7),(7.7,1.1),(0,.8)], 'copper', 52), Sw([(0,-7.9,7.2),(0,-11,8.0),(0,-17,8.6),(0,-25,8.8)], [1.2,.9,1.2,1.4],[.35,.4,.6,.6], 'walnut')]
@prop('salt')
def _(): return [L([(0,0),(2.5,0),(2.7,.4),(2.0,5.6),(1.9,6.2)], 'white', 32), L([(2.05,6.0),(2.1,6.4),(2.0,7.4),(1.2,8.5),(0,8.8)], 'steel', 32), *[Cy(.17,.1,(math.cos(k)*.75,math.sin(k)*.75,8.62),'black',n=8,b=0) for k in range(0,6)]]
@prop('pepperMill')
def _(): return [L([(0,0),(3.0,0),(3.2,.5),(2.7,2.4),(1.9,5.4),(1.75,8.4),(2.5,10.8),(2.8,12.2),(2.5,13)], 'walnutz', 36), L([(2.45,12.9),(2.5,13.5),(2.4,13.6)], 'steel', 36), L([(2.4,13.6),(2.8,14.2),(2.9,16),(2.0,18),(.9,18.7),(0,18.8)], 'walnutz', 36), Ba(.7,(0,0,19.3),'steel')]
P['rollingPin'] = lambda: ground([L([(0,-20),(2.6,-20),(3.0,-19.6),(3.0,19.6),(2.6,20),(0,20)], 'beech', 36, axis='X'), *[turn(L([(0,-.6),(1.0,-.6),(1.1,0),(1.0,1.2),(1.5,3.5),(1.5,6),(.9,8.6),(0,9)], 'walnut', 24), (0,s*PI/2,0), (s*20.4,0,0)) for s in (-1,1)]])
P['woodSpoon'] = lambda: ground([Sw([(0,-15,.6),(0,-5,.6),(0,6,.7),(0,9,.9)], [.75,.65,.75,1.2],[.6,.55,.55,.6], 'beechz'), warp(Ba(3.0,(0,12.6,1.1),'beechz',(1,1.35,.42)), lambda x,y,z: (x,y,z-(.75*U*max(0,1-(x/(2.4*U))**2-((y/U-12.6)/3.3)**2) if z > 1.1*U else 0)))])
P['whisk'] = lambda: ground([turn(join('w', [Cy(1.25,11,(0,0,5.5),'black',b=.5), Cy(1.35,.7,(0,0,11.2),'steel'), *[turn(Wire([(0,0,11.2),(1.6,0,15),(3.3,0,20),(3.0,0,24.4),(0,0,26.4),(-3.0,0,24.4),(-3.3,0,20),(-1.6,0,15),(0,0,11.2)], .13, 'steel', 6, 5), (0,0,k*PI/5)) for k in range(5)]]), (PI/2,0,.2))])
P['ladle'] = lambda: ground([turn(join('l', [L([(0,.0),(2.4,.7),(4.0,2.6),(4.5,4.8),(4.3,4.8),(3.7,2.9),(2.2,1.1),(0,.45)], 'steel', 40), Sw([(4.3,0,4.6),(5.2,0,9),(5.6,0,18),(5.4,0,27),(4.0,0,29.4),(3.0,0,28.6)], [.8,.75,.75,.95,.8,.6],.16, 'steel', (0,1,0))]), (0,.95,0))])
P['spatula'] = lambda: ground([B((8,9.5,.32),(0,11,.4),'steel',.12), *[B((.9,6,.4),(x,11.4,.42),'coat',.05) for x in (-2.4,0,2.4)], Sw([(0,7,.4),(0,4.4,1.5),(0,-3,2.1),(0,-6,2.1)], [1.3,.8,.7,.8],.25, 'steel'), Sw([(0,-5,2.1),(0,-9,2.2),(0,-14,2.0),(0,-18,1.7)], [1.0,1.3,1.2,1.0],[.8,.95,.9,.7], 'red')])
P['crock'] = lambda: [L([(0,0),(5.4,0),(5.9,.6),(6.0,14.6),(6.3,15),(5.9,15.2),(5.5,14.6),(5.4,1.2),(0,1)], 'stonew', 48), To(6.02,.18,(0,0,3.0),'blue',n=48,k=6), To(6.02,.18,(0,0,12.6),'blue',n=48,k=6), *[turn(o, r, p) for o, r, p in ((join('a',P['woodSpoon']()),(PI/2-.22,0,.4),(1.5,-1,17)), (join('b',P['spatula']()),(PI/2-.12,.1,2.2),(-2.4,1,21)), (join('c',P['whisk']()),(-PI/2+.2,0,1.0),(2.2,3,13)), (join('d',P['ladle']()),(.1,-1.2,3.6),(-1,-2,15)))]]
@prop('knifeBlock')
def _(): b = prof([(-6*U,0),(7*U,0),(7*U,10*U),(-1*U,21*U),(-6*U,18*U)], 10*U, 'walnutz', .4*U); R = [b]; [R.append(turn(join('k', [B((1.5,2.4,9),(0,0,4.5),'black',.5), *[Cy(.35,1.6,(0,0,z),'steel','X',b=.03,n=10) for z in (2.5,6.2)]]), (-.63,0,0), (-3+i*3, 1.2+j*3.4, 18.0-j*4.7))) for i in range(3) for j in range(2)]; return R
P['cuttingBoard'] = lambda: [cut(B((32,21,2),(0,0,1),'oak',.5), cc(1.3*U,4*U,(13*U,0,U),'Z','oak')), To(1.3,.18,(13,0,2.0),'walnut',n=24,k=6)]
@prop('colander')
def _(): o = L([(0,1.4),(5,1.4),(8.6,3.6),(10.8,8),(11.4,11.6),(11.9,11.8),(11.8,12.1),(11.1,11.9),(10.4,8.1),(8.3,4.0),(4.9,1.9),(0,1.9)], 'enamelw', 56); pf = [(5,1.4),(8.6,3.6),(10.8,8),(11.4,11.6)]; d = [turn(Cy(.42,.16,(0,0,0),'coat',n=10,b=0), (0, PI/2+math.atan2(b[0]-a0[0], b[1]-a0[1]), a), (math.cos(a)*r, math.sin(a)*r, z)) for a0, b, ts in ((pf[0],pf[1],(.35,.75)),(pf[1],pf[2],(.2,.55,.88)),(pf[2],pf[3],(.3,))) for t in ts for r, z in ((a0[0]+(b[0]-a0[0])*t+.02, a0[1]+(b[1]-a0[1])*t),) for a in [k*2*PI/int(r*2.2)+t for k in range(int(r*2.2))]]; return [o, To(5.2,.4,(0,0,.5),'enamelw',n=40,k=8), *[Wire([(s*11.4,-3,11.4),(s*14,-2.6,11.6),(s*14.4,0,11.6),(s*14,2.6,11.6),(s*11.4,3,11.4)], .4, 'blue', 8, 5) for s in (-1,1)], *d]
@prop('scale')
def _(): f = [prof([(-7*U,0),(7.5*U,0),(6*U,12*U),(-2*U,12*U)], 17*U, 'mint', .9*U)]; d = turn(luv(L([(0,0),(5.0,0)], 'L_dial', 48),'top'), (PI/2-.40,0,0), (0,-5.15,6.4)); return f+[turn(Rg([(5.0,-.2),(5.5,-.1),(5.5,.5),(5.0,.5)], 'steel'), (PI/2-.40,0,0), (0,-5.1,6.3)), d, Cy(1.2,2,(0,2,13),'steelr'), L([(0,14),(5,14),(9.6,15.8),(10,16.1),(9.6,16.2),(5,14.5),(0,14.5)], 'steel', 56, loc=(0,2,0))]
@prop('toaster')
def _(): b = B((28,16,18),(0,0,10),'red',3.6,seg=6); return [cut(b, *[cb((21*U,2.6*U,8*U),(0,y*U,18*U),m='coat') for y in (-3.2,3.2)]), B((29,15,2.4),(0,0,1.8),'black',.8), *[B((21.4,.25,.25),(0,y+s*1.45,18.95),'steel',.08) for y in (-3.2,3.2) for s in (-1,1)], B((.7,1.4,8),(14.1,-2.6,11),'coat',.2), B((2.4,3.6,1.3),(15,-2.6,13.6),'black',.4), turn(L([(0,1.4),(1.5,1.4),(1.8,1.0),(1.8,0)], 'steel', 28), (0,PI/2,0), (13.9,3.4,8)), *[turn(join('t', [warp(prof([(x*U,z*U,r*U) for x, z, r in slice_pts(1)], 1.5*U, 'crust2', .14*U), lambda x,y,z: (y,x,z)), warp(prof([(x*U,(z+.38)*U,r*U) for x, z, r in slice_pts(.93)], 1.58*U, 'toast', .14*U), lambda x,y,z: (y,x,z))]), (0,.04,0), (4*s-1,3.2*s,12.6+s*.6)) for s in (-1,1)], *[Cy(1.0,1.2,(x,y,.6),'rub') for x in (-11,11) for y in (-5,5)]]
@prop('blender')
def _(): return [L([(0,0),(7.6,0),(8,.6),(7.6,5),(6.0,10),(5.4,11.4),(5.2,12)], 'teal', 44), turn(L([(0,1.2),(1.7,1.2),(2.0,.8),(2.0,0)], 'steel', 28), (PI/2,0,0), (0,-6.9,5.2)), L([(5.2,12),(5.4,13.2),(4.6,13.6)], 'black', 40), L([(4.4,13.5),(4.7,14),(6.6,27.6),(6.8,30)], 'jamr', 40), L([(6.6,27.4),(6.75,27.4),(7.2,32.4),(6.9,32.6)], 'white', 40), L([(7.0,32),(7.2,33.4),(6.4,34.2),(2.8,34.4),(2.6,36.2),(0,36.4)], 'black', 40), Wire([(6.4,0,30),(10.4,0,30.6),(10.8,0,26),(8.4,0,18),(5.2,0,16)], .75, 'white', 12, 6)]
@prop('mokaPot')
def _(): n = 8; return [L([(0,0),(5.0,0),(5.2,.3),(3.9,7.6),(3.8,8)], 'steelr', n), L([(3.9,7.8),(4.2,8),(4.2,9.4),(3.8,9.6)], 'steel', 32), L([(3.6,9.4),(3.7,9.8),(4.9,17.4),(4.7,17.6)], 'steelr', n), L([(5.0,17.4),(5.0,17.9),(1,19.8),(0,19.9)], 'steelr', n), Cy(.9,1.9,(0,0,20.6),'black',b=.4), Wire([(4.4,0,16.6),(7.6,0,17.2),(8.2,0,14.6),(7.6,0,10.4)], .75, 'black', 10, 5), turn(B((2.2,2.6,2.6),(0,0,0),'steelr',.6), (0,.5,0), (-4.9,0,16.4))]
P['sponge'] = lambda: [dimple(B((11,7,2.8),(0,0,1.4),'spongey',.4,seg=4), .15, 6.), B((11,7,.9),(0,0,3.2),'scour',.25)]
@prop('dishSoap')
def _(): o = L([(0,0),(3.8,0),(4.2,.6),(4.3,9),(3.4,14.6),(1.7,18),(1.5,18.6)], 'mint', 40); warp(o, lambda x,y,z: (x,y*.68,z)); return [o, arc('L_soap',4.36,2.2,9,.85,.68), L([(1.7,18.4),(1.8,20.6),(.9,21.6),(.8,23.4),(0,23.6)], 'white', 28)]
@prop('spray')
def _(): o = L([(0,0),(4.4,0),(4.8,.6),(4.8,12),(4.0,15.6),(1.8,18.6),(1.7,19.6)], 'orangep', 40); warp(o, lambda x,y,z: (x,y*.72,z)); return [o, arc('L_spray',4.88,2.4,11.2,.92,.72), Cy(2.0,1.8,(0,0,20.2),'white'), B((3.0,7.6,3.2),(0,-1.6,23.0),'white',.8), Cy(.9,1.4,(0,-6,23.4),'blue','Y',.2), turn(B((1.6,1.2,5.6),(0,0,0),'blue',.4), (.42,0,0), (0,-3.6,19.6))]
P['paperTowel'] = lambda: [L([(0,0),(8,0),(8.4,.4),(8.2,1.2),(0,1.4)], 'oak', 44), L([(1.9,1.4),(6.2,1.4),(6.4,1.7),(6.4,24.7),(6.2,25),(1.9,25),(1.9,1.4)], 'paper', 48), Cy(1.0,29,(0,0,15),'oakz'), Ba(1.7,(0,0,30),'oakz'), B((.12,6,23),(6.35,-3,13.2),'paper',.02)]
@prop('herb')
def _(): random.seed(5); R = [L([(0,0),(4.6,0),(5,.4),(6.2,9.4),(6.8,9.5),(6.9,11.4),(6.4,11.6),(6.1,10.2),(0,10.2)], 'clay', 44), L([(0,10.6),(6.1,10.3)], 'soil', 30)]; [R.append(leaf(random.uniform(4,6.2), random.uniform(2.6,3.8), (math.cos(a)*r, math.sin(a)*r, z), (random.uniform(-.1,.75),random.uniform(-.3,.3),a-PI/2+random.uniform(-.5,.5)), 'leaf' if i%3 else 'leafd', .5)) for i in range(62) for a, r, z in ((i*2.4, random.uniform(.4,3.8), 11+random.uniform(1,11)),)]; return R+[Wire([(math.cos(k)*2,math.sin(k)*2,10.4),(math.cos(k)*2.6,math.sin(k)*2.6,21)], .22, 'stalk', 6, 2) for k in range(0,6)]
@prop('cactus')
def _(): o = L([(0,8),(3.4,8.6),(4.3,11.5),(4.2,17),(3.0,20.6),(0,21.8)], 'cactus', 60); warp(o, lambda x,y,z: (x*(1+.08*math.cos(12*math.atan2(y,x))), y*(1+.08*math.cos(12*math.atan2(y,x))), z)); return [L([(0,0),(4,0),(4.4,.4),(5.4,8),(5.9,8.2),(5.9,9.8),(5.4,9.9),(5.1,8.8),(0,8.8)], 'yellow', 40), o, *[leaf(2.4,1.2,(0,0,21.4),(.7,0,k*.9),'rose',.1) for k in range(7)], *[turn(cyl(.05*U,1.1*U,(0,0,0),'cream','X',0,.0,5), (0,-.2,a), (math.cos(a)*(r+.4),math.sin(a)*(r+.4),z)) for a in [k*PI/6 for k in range(12)] for z, r in ((10.6,4.3),(13.4,4.65),(16.2,4.6),(18.8,4.0))]]
@prop('duck')
def _(): b = S([(0,0),(3.0,.1),(4.6,1.6),(4.9,3.4),(4.0,5.2),(0,5.8)], 'yellow', 40); warp(b, lambda x,y,z: (x*.92, y*1.18+(.10*U*max(0,y/U-1.5)**1.6 if y > 0 else 0), z+(.22*U*max(0,y/U-1)**1.5))); return [b, Ba(3.0,(0,-2.6,7.4),'yellow',n=30), warp(Ba(1.5,(0,-5.6,7.0),'orangep',(1.15,1,.42)), lambda x,y,z: (x,y,z)), *[Ba(.46,(s*1.25,-5.0,8.4),'black',n=12) for s in (-1,1)], *[turn(Ba(2.4,(0,0,0),'yellow',(.32,1.2,.75)), (.25,0,-s*.2), (s*4.4,.9,3.9)) for s in (-1,1)]]
@prop('timer')
def _(): return [L([(0,0),(3.0,0),(3.9,1.2),(4.15,3.0)], 'red', 40), luv(L([(4.15,3.0),(4.2,3.1),(4.1,4.4),(4.05,4.5)], 'L_timer', 48),'cyl'), L([(4.05,4.5),(3.3,6.0),(1.4,7.0),(0,6.6)], 'red', 40), Cy(.3,1.4,(0,0,7.1),'leafd'), *[leaf(2.4,.8,(0,0,6.95),(.0,0,k*1.257),'leaf',.25) for k in range(5)]]
P['clock'] = lambda: [turn(join('c', [luv(L([(0,0),(8.4,0)], 'L_clock', 48),'top'), Rg([(8.3,-3),(9.2,-3),(9.6,-2.4),(9.6,.4),(9.2,.9),(8.5,.9),(8.3,.05)], 'mint'), L([(0,-3),(8.4,-3)], 'mint', 48), *[turn(B((w,l,.15),(0,l/2,0),'black',.05), (0,0,a), (0,0,z)) for w, l, a, z in ((.7,4.6,-1.1,.2),(.45,6.8,.9,.35))], Cy(.5,.5,(0,0,.3),'brass')]), (PI/2,0,0), (0,-1.4,11)), *[turn(L([(3.2,0),(3.0,1.2),(1.8,2.4),(0,2.9)], 'brass', 32), (0,s*.55,0), (s*5.6,0,20.0)) for s in (-1,1)], Wire([(-5,0,22),(-2.5,0,24.4),(2.5,0,24.4),(5,0,22)], .4, 'brass'), *[Tu((s*5,0,3.4),(s*7,0,0),.6,.45,'brass') for s in (-1,1)]]
@prop('radio')
def _(): return [B((26,9,16),(0,0,8.6),'walnut',2.2,seg=5), B((23,.4,12.6),(0,-4.5,8.6),'cream',.15), Cy(4.7,.5,(-5.6,-4.8,8.6),'brass','Y',.1,n=40), Cy(4.2,.6,(-5.6,-4.9,8.6),'coat','Y',.1,n=40), *[B((8.0*math.sqrt(max(.05,1-(z/4.2)**2)),.3,.35),(-5.6,-5.2,8.6+z),'brass',.08) for z in (-3,-1.5,0,1.5,3)], B((8.6,.4,3.4),(6,-4.8,11.8),'black',.1), B((.25,.5,3.0),(7.6,-4.95,11.8),'red',.02), *[Cy(1.5,1.4,(x,-5.2,6.2),'brass','Y',.25) for x in (3.4,8.6)], Wire([(9,2,16.4),(12,2,26),(14,2,33)], .16, 'steel', 6, 2), Wire([(-8,0,16.2),(-7,0,19.2),(0,0,20),(7,0,19.2),(8,0,16.2)], .5, 'walnut', 10, 6)]
@prop('piggy')
def _(): return [Ba(6.4,(0,0,7.4),'pink',(.88,1.12,.92),40), Cy(2.2,1.8,(0,-7.6,7.8),'pink','Y',.5,n=28), *[Cy(.42,.3,(s*.85,-8.55,7.8),'rose','Y',.05,n=12) for s in (-1,1)], *[Ba(.5,(s*2.6,-5.7,10),'black',n=12) for s in (-1,1)], *[turn(L([(0,0),(1.5,.2),(.2,2.6),(0,2.7)], 'pink', 14), (.5,s*.5,0), (s*3.0,-3.6,12.2)) for s in (-1,1)], *[Cy(1.5,4,(x,y,1.9),'pink',b=.4) for x in (-3,3) for y in (-3.8,3.8)], Wire([(0,7,8),(0,8.2,8.6),(.8,8.6,9.6),(.2,8.9,10.4),(-.6,9.2,9.6)], .3, 'pink', 8), B((.5,3.4,.4),(0,.4,13.25),'black',.05)]
P['candle'] = lambda: [L([(0,.3),(4.4,.3),(4.8,0),(6.6,.8),(7,2.0),(6.7,2.0),(6,1.2),(0,.9)], 'brass', 44), L([(0,.9),(2.3,.9),(2.3,10.6),(2.0,11.2),(.8,10.7),(0,10.6)], 'wax', 32), Wire([(0,0,10.6),(.1,0,11.8)], .1, 'coat', 6, 2), L([(0,11.5),(.55,12.2),(.6,12.8),(.25,14.2),(0,14.8)], 'flame', 14), To(1.5,.35,(7.6,0,1.9),'brass','Y',n=22,k=8)]
@prop('basket')
def _(): R = [L([(0,0),(9,0),(9.4,.4),(10.8,9),(11,9.6),(10.6,9.6),(9.6,1),(0,.9)], 'wicker', 48), *[To(9.6+i*.42,.42,(0,0,1.2+i*2.6),'wicker',n=48,k=8) for i in range(4)], Wire([(-10.8,0,9.4),(-10.2,0,17),(-5.6,0,23),(0,0,24.6),(5.6,0,23),(10.2,0,17),(10.8,0,9.4)], .6, 'wicker', 10, 6)]; return R+[turn(join('b', P['loaf']()), (.0,-.1,.5), (0,0,4.6)), turn(join('g', apple('apple')), (.2,.2,1), (5.2,-4.4,5)), turn(join('g', apple('appleg')), (.2,.2,2), (-5.6,4.4,5))]
@prop('crate')
def _(): R = [B((1.2,24,1.6),(s*17.4,0,z),'crate',.2) for s in (-1,1) for z in (2.4,8.6,14.8)]; R += [B((36,1.2,4.6),(0,s*12,z),'crate',.2) for s in (-1,1) for z in (3,9,15)]; R += [B((1.4,1.4,17),(s*16.2,q*10.8,8.6),'crate',.2) for s in (-1,1) for q in (-1,1)]; R += [B((34,3.6,1),(0,y,.6),'crate',.15) for y in (-9.4,-4.7,0,4.7,9.4)]; random.seed(8); return R+[turn(dimple(Ba(random.uniform(3.6,4.6),(0,0,0),['onion','orange','tomato'][i%3],(1.1,1,.9),18),.2,2.), (i,i*2,0), (-12+(i%5)*6+random.uniform(-1,1), -7+(i//5)*7, 11.6+(i%2)*1.6)) for i in range(15)]
@prop('bucket')
def _(): return [L([(0,.8),(9,.8),(9.2,0),(9.8,.2),(12.8,22),(13.4,22.2),(13.3,23),(12.4,22.8),(9.4,1.6),(0,1.4)], 'blue', 48), Wire([(-12.8,0,20.8),(-14,0,24),(-9,-9,17),(0,-13.6,14.6),(9,-9,17),(14,0,24),(12.8,0,20.8)], .35, 'steel', 8, 5), Cy(1.0,6,(0,-13.6,14.7),'white','X',.3)]
@prop('wateringCan')
def _(): return [L([(0,0),(7.6,0),(8,.4),(8,12),(6.4,14),(4.8,14.2),(4.6,13.6)], 'green', 44), Tu((0,-7,3.6),(0,-18,15.4),1.5,.95,'green',18), turn(L([(.9,0),(2.8,2.2),(2.9,2.7),(0,3.1)], 'brass', 28), (.95,0,0), (0,-17.6,15.0)), Wire([(0,4.4,13.8),(0,6.4,19),(0,11.4,18),(0,12.4,11),(0,7.8,5.4)], .75, 'green', 12, 6), To(8.05,.25,(0,0,1.2),'brass',n=44,k=6), To(8.05,.25,(0,0,11.6),'brass',n=44,k=6)]
@prop('bin')
def _(): return [L([(0,0),(13,0),(13.6,.8),(13.6,36),(13.2,36.6)], 'steelr', 56), L([(13.5,36),(14,36.4),(14,37.6),(12,41.4),(5,43.8),(0,44.2)], 'steel', 56), L([(13.5,0),(14.2,.3),(14.2,2.6),(13.5,3)], 'black', 56), B((7,5,1.2),(0,-15.4,1.8),'black',.4), Wire([(-2.4,0,44),(-2,0,46),(2,0,46),(2.4,0,44)], .45, 'black', 8, 5)]
P['stool'] = lambda: [L([(0,30),(14.6,30),(15.4,30.8),(15.4,32.6),(14.6,33.4),(0,33.2)], 'oak', 52), *[Tu((math.cos(a)*9.6,math.sin(a)*9.6,30.4),(math.cos(a)*14.4,math.sin(a)*14.4,0),1.5,1.1,'oakz',18) for a in (.785,2.356,3.927,5.498)], *[Tu((math.cos(a)*12.6,math.sin(a)*12.6,z),(math.cos(a+PI/2)*12.6,math.sin(a+PI/2)*12.6,z),.7,.7,'oakz',12) for i, a in enumerate((.785,2.356,3.927,5.498)) for z in (11+i%2*3,)]]
