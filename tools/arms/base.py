# The military set for Free For All. Our own guns. Same axes and the same grip as the other weapons: +Y forward, +X right, +Z up, origin at the top of the grip, real metres.
import bpy, sys, os, math, random
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT+'/tools/models'); sys.path.insert(0, ROOT+'/tools/arms'); sys.dont_write_bytecode = True
import kit; kit.PARK = True; from kit import *
from mathutils.bvhtree import BVHTree
def fmats():
    mat('f_steel',(44,46,50),.52,.85); mat('f_edge',(112,114,118),.34,.95); mat('f_dark',(26,27,30),.60,.70); mat('f_bolt',(150,152,156),.26,1.); mat('f_wood',(112,62,32),.46,.0); mat('f_wedge',(150,92,54),.42,.0); mat('f_poly',(33,34,36),.70,.0); mat('f_pedge',(62,64,67),.58,.0); mat('f_rub',(19,19,21),.92); mat('f_brass',(196,150,72),.28,1.); mat('f_copper',(176,96,58),.32,1.); mat('f_ink',(222,222,214),.6); mat('f_red',(176,34,26),.5); mat('f_tan',(140,120,92),.68); mat('f_tedge',(176,156,124),.6); mat('f_grime',(12,12,13),.95); mat('f_glass',(20,34,44),.05,.2)
    M['f_dot'] = mat('glow_fdot',(255,60,40),.3,0,(255,40,24),6.); M['f_lume'] = mat('glow_flume',(190,255,170),.4,0,(120,255,110),1.4)
    M['grime'] = M['f_grime']; M['steel'] = M['f_edge']
E, S_ = 'f_edge', 'f_steel'
def mir(f): return [o for s in (-1,1) for o in (lambda r: r if isinstance(r,list) else [r])(f(s))]
def bar_(y0, y1, z, r, m=S_, x=0, e=E, n=32, b=.0006): return cyl(r, y1-y0, (x,(y0+y1)/2,z), m, 'Y', b, edge=e, n=n)
def ring(prof_, z, m=S_, e=E, n=36, x=0, b=.0004): return lathe(prof_, (x,0,z), m, 'Y', n, b, e, closed=True)
def rail(y0, y1, z, w=.0212, m='f_dark', e=E, x=0): # accessory rail: a dovetail with cross slots
    vs = [(-w*.36,0),(w*.36,0),(w*.36,.0028),(w*.5,.0044),(w*.5,.0062),(w*.38,.0082),(-w*.38,.0082),(-w*.5,.0062),(-w*.5,.0044),(-w*.36,.0028)]; n = len(vs); o = mesh('rail',[(x+a,y0,z+b) for a,b in vs]+[(x+a,y1,z+b) for a,b in vs],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m); finish(o,m,.0004,1,e,20)
    c = max(1,int((y1-y0-.006)/.0100)); s = (y1-y0-c*.0100)/2; return cut(o,*[cb((w*1.4,.0052,.0060),(x,y0+s+.005+i*.0100,z+.0087)) for i in range(c)])
def rivets(L, x, r=.0022): return [ball(r,(s*x,y,z),'f_dark',(.55,1,1),12) for y,z in L for s in (-1,1)]
def grip(m='f_poly', e='f_pedge', panel=None): # the shape every hand in the game already fits
    P = [prof([(-.030,.0085,.002),(.0290,.0085,.002),(.0315,-.016,.003),(.0065,-.1005,.004),(-.0445,-.0985,.006),(-.0435,-.080,.02),(-.0275,-.032,.02),(-.0225,-.011,.010)],.0262,m,.0040,seg=4,angle=50,res=8)]
    for s in (-1,1):
        P.append(prof([(-.0110,-.0185,.004),(.0240,-.0185,.004),(.0045,-.0900,.004),(-.0325,-.0885,.004)],.0026,panel or m,.0008,x=s*.0131))
        for r in range(15):
            z = -.0225-r*.0045; k = -z-.0185; y0 = -.0085-k*.300; y1 = .0215-k*.270; P.append(box((.0012,y1-y0,.0021),(s*.0147,(y0+y1)/2,z),panel or m,.0005,seg=1))
        P.append(cyl(.0034,.0016,(s*.0143,-.0010,-.0075),'f_dark','X',.0004,n=16,edge=E))
    P.append(box((.0250,.0500,.0050),(0,-.0185,-.1000),'f_dark',.0016,rot=(-.045,0,0))); return P
def cartridge(loc, tip='f_copper', L=1.): r = lathe([(.0001,-.0195*L),(.0054,-.0195*L),(.0054,-.0182*L),(.0047,-.0178*L),(.0056,-.0168*L),(.0052,.0080*L),(.0037,.0115*L),(.0037,.0160*L)],loc,'f_brass','Y',18); b = lathe([(.0037,.0155*L),(.0036,.0205*L),(.0024,.0275*L),(.0001,.0310*L)],loc,tip,'Y',18); return [r,b]
def trigger(name, g, m='f_bolt'): join(name+'Trigger',[sweep([(0,.0585,.0040),(0,.0580,-.0050),(0,.0600,-.0140),(0,.0650,-.0232)],[.0036,.0036,.0034,.0030],[.0034,.0028,.0024,.0018],m)],(0,.0585,.0040),g)
def shade(objs, rays=28, far=.060, seed=2): # how deep every corner lies, kept in the points: dark where dirt collects and light does not reach
    dg = bpy.context.evaluated_depsgraph_get(); V_, F_ = [], []
    for o in objs:
        n = len(V_); mw = o.matrix_world; V_ += [mw@v.co for v in o.data.vertices]; F_ += [tuple(i+n for i in p.vertices) for p in o.data.polygons]
    T = BVHTree.FromPolygons(V_, F_); R = random.Random(seed); D = []
    while len(D) < rays*2: v = Vector((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-1,1))); (.1 < v.length < 1) and D.append(v.normalized())
    for o in objs:
        me = o.data; mw = o.matrix_world; q = mw.to_3x3(); a = me.color_attributes.new('Color','BYTE_COLOR','POINT') if 'Color' not in me.color_attributes else me.color_attributes['Color']; memo = {}
        for v in me.vertices:
            n = (q@v.normal).normalized(); p = mw@v.co+n*.0006; key = tuple(round(c*4000) for c in (*p,)); t = memo.get(key)
            if t is None:
                s = w = 0.
                for d in D:
                    k = d.dot(n)
                    if k < .08: continue
                    w += k; h = T.ray_cast(p, d, far)[3]; s += k*(1 if h is None else min(1,(h/far)**.6))
                t = memo[key] = s/max(w,1e-6)
            a.data[v.index].color = (t,t,t,1)
        me.color_attributes.active_color = a
def gather(g): return [o for o in g.children_recursive if o.type == 'MESH']
def export(names, file): 
    bpy.ops.object.select_all(action='DESELECT')
    for n in names:
        o = bpy.data.objects[n]; o.select_set(True); [c.select_set(True) for c in o.children_recursive]
    os.makedirs(os.path.dirname(file), exist_ok=True); bpy.ops.export_scene.gltf(filepath=file, export_format='GLB', use_selection=True, export_apply=True, export_yup=True, export_animations=False, export_skins=True, export_texcoords=False, export_vertex_color='ACTIVE', export_all_vertex_colors=False)
def tris(objs): return sum(len(p.vertices)-2 for o in objs for p in o.data.polygons)
