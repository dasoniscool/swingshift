# Building blocks for the Colosseum: collects shapes in a local frame (x sideways, y outwards, z up), copies them round the arena, carves statues.
import world, geo; from world import *
COUNT = {}; rad = math.radians; V3 = Vector
class Mod: # a group of shapes that can be put down several times
    def __init__(s): s.L = []; s.P = {}
    def add(s, o): s.L.append(o); return o
    def q(s, pts, hint, m, uv=None): # one flat face, turned so that it looks towards hint
        a, b, c = np.array(pts[0],'f8'), np.array(pts[1],'f8'), np.array(pts[2],'f8'); n = np.cross(b-a, c-a); uv = uv or [(0,0)]*len(pts)
        if n@np.array(hint,'f8') < 0: pts = pts[::-1]; uv = uv[::-1]
        s.P.setdefault(m, []).append((pts, uv))
    def box(s, x0, x1, y0, y1, z0, z1, m, b=.03, seg=1, rz=0., rx=0., ry=0.): # y outwards, z up
        D_ = sorted((abs(x1-x0), abs(z1-z0), abs(y1-y0))); b = 0 if D_[2] < .55 or D_[0] < .09 or D_[1] < .16 or z0 > 14 and D_[2] < 1.2 else b; o = rbox((abs(x1-x0), abs(z1-z0), abs(y1-y0)), m, b, seg)
        if rx or ry or rz: o.transform(Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(ry,4,'Y')@Matrix.Rotation(rx,4,'X'))
        o.transform(Matrix.Translation(((x0+x1)/2,(y0+y1)/2,(z0+z1)/2))); return s.add(o)
    def rod(s, a, b, r, m, n=8, r2=None): return s.add(geo.rod(a, b, r, m, n, r if r2 is None else r2))
    def ball(s, r, p, m, sc=(1,1,1), n=14): return s.add(geo.ball(r, p, m, sc, n))
    def lathe(s, pr, x, y, z, m, n=24, tip=None):
        o = geo.turned(pr, 0, 0, 0, m, n)
        if tip is not None: o.transform(tip)
        o.transform(Matrix.Translation((x,y,z))); return s.add(o)
    def torus(s, R, r, p, m, tip=None, n=20, k=8):
        a = np.arange(n)*2*PI/n; b = np.arange(k)*2*PI/k; A, B = np.meshgrid(a, b, indexing='ij'); co = np.stack([(R+r*np.cos(B))*np.cos(A),(R+r*np.cos(B))*np.sin(A),r*np.sin(B)],-1).reshape(-1,3); no = np.stack([np.cos(B)*np.cos(A),np.cos(B)*np.sin(A),np.sin(B)],-1).reshape(-1,3); f = [(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)]; o = Geo(co, f, m); o.no = no[o.lv]
        if tip is not None: o.transform(tip)
        o.transform(Matrix.Translation(p)); return s.add(o)
    def grid(s, fn, nu, nv, m, both=False, uv=True): # fn(u, v) -> point; smooth sheet
        P = np.array([[fn(i/nu, j/nv) for j in range(nv+1)] for i in range(nu+1)],'f8'); du = np.gradient(P, axis=0); dv = np.gradient(P, axis=1); n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n,axis=2,keepdims=True),1e-9); k = nv+1; f = [(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1) for i in range(nu) for j in range(nv)]; U = np.array([[(i/nu,j/nv) for j in range(nv+1)] for i in range(nu+1)]).reshape(-1,2)
        o = Geo(P.reshape(-1,3), f, m); o.no = n.reshape(-1,3)[o.lv]; o.uv = U[o.lv].astype('f4'); s.add(o)
        if both: o = Geo(P.reshape(-1,3), [t[::-1] for t in f], m); o.no = -n.reshape(-1,3)[o.lv]; o.uv = U[o.lv].astype('f4'); s.add(o)
    def done(s):
        for m, F in s.P.items(): co, f, uv = [], [], []; [(f.append(tuple(range(len(co),len(co)+len(p)))), co.extend(p), uv.extend(u)) for p, u in F]; s.L.append(Geo(co, f, m, None, None, uv))
        s.P = {}; return s
    def put(s, deg=0., x=0., y=0., z=0., sc=1.): # clockwise from above, like the angles in levels.js
        s.done(); import collections; f_ = sys._getframe(1).f_code.co_name; [COUNT.__setitem__((f_,m_), COUNT.get((f_,m_),0)+int((o.ls-2)[o.mi == i_].sum())) for o in s.L for i_, m_ in enumerate(o.mats)]; mt = Matrix.Rotation(rad(-deg),4,'Z')@Matrix.Translation((x,y,z))@Matrix.Scale(sc,4)
        for o in s.L: c = Geo(o.co.copy(), (o.lv, o.ls), o.mats, o.mi, o.no.copy(), o.uv); c.transform(mt); OB.append(c)
        return s
    def into(s, t, x=0., y=0., z=0., rz=0., sc=1., rx=0.): # the same into another group
        s.done(); mt = Matrix.Translation((x,y,z))@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')@Matrix.Scale(sc,4)
        for o in s.L: c = Geo(o.co.copy(), (o.lv, o.ls), o.mats, o.mi, o.no.copy(), o.uv); c.transform(mt); t.L.append(c)
        return t
def mould(s, x0, x1, y, pr, z, m, d=-1, ends=True): # a profile [(out, height)] run along x; d = which way it sticks out
    for (a, h), (b, k) in zip(pr, pr[1:]): s.q([(x0,y+d*a,z+h),(x1,y+d*a,z+h),(x1,y+d*b,z+k),(x0,y+d*b,z+k)], (0,d*(k-h) if abs(k-h) > 1e-6 else 0,(a-b)), m)
    if ends:
        for x, e in ((x0,-1),(x1,1)): s.q([(x,y+d*a,z+h) for a, h in pr]+[(x,y,z+pr[-1][1]),(x,y,z+pr[0][1])], (e,0,0), m)
def archwall(s, x0, x1, z0, z1, a0, a1, sp, y0, y1, m, inner=None, back=False, n=12, cut=1.): # wall with one round arch; y0 is the face you look at
    c, R = (a0+a1)/2, (a1-a0)/2; A = [(c-R*math.cos(PI*i/n), sp+R*math.sin(PI*i/n)) for i in range(n+1)]; inner = inner or m
    for y, d in ((y0,-1),)+(((y1,1),) if back else ()):
        for a, b, t, w in ((x0,a0,z0,sp),(a1,x1,z0,sp),(x0,a0,sp,z1),(a1,x1,sp,z1)):
            if b-a > 1e-4: s.q([(a,y,t),(b,y,t),(b,y,w),(a,y,w)], (0,d,0), m)
        for (xa,za), (xb,zb) in zip(A, A[1:]): s.q([(xa,y,za),(xb,y,zb),(xb,y,z1),(xa,y,z1)], (0,d,0), m)
    for x, e in ((a0,1),(a1,-1)): s.q([(x,y0,z0),(x,y1,z0),(x,y1,sp),(x,y0,sp)], (e,0,0), inner)
    for (xa,za), (xb,zb) in zip(A, A[1:]): s.q([(xa,y0,za),(xb,y0,zb),(xb,y1,zb),(xa,y1,za)], (c-(xa+xb)/2,0,sp-(za+zb)/2), inner)
def archring(s, c, sp, R, w, y, d, m, out=-1, n=11, key='marb', kd=.10): # wedge stones round an arch, each a little apart
    for i in range(n):
        a, b = PI*i/n+.012, PI*(i+1)/n-.012; k = i == n//2; r1 = R+w+(.16 if k else 0); r0 = R-(.05 if k else .02); e = d+(kd if k else (i%2)*.02); p = lambda t, r, q: (c-r*math.cos(t), y+out*q, sp+r*math.sin(t)); mm = key if k else m
        s.q([p(a,r0,e),p(b,r0,e),p(b,r1,e),p(a,r1,e)], (0,out,0), mm); s.q([p(a,r1,0),p(b,r1,0),p(b,r1,e),p(a,r1,e)], (-math.cos((a+b)/2),0,math.sin((a+b)/2)), mm); s.q([p(a,r0,0),p(b,r0,0),p(b,r0,e),p(a,r0,e)], (math.cos((a+b)/2),0,-math.sin((a+b)/2)), mm)
        for t, g_ in ((a,-1),(b,1)): s.q([p(t,r0,0),p(t,r1,0),p(t,r1,e),p(t,r0,e)], (g_*math.sin(t),0,g_*math.cos(t)), mm)
def fluted(s, x, y, z0, z1, r0, r1, m, n=18): # a column shaft with grooves
    k = n*3; Z = [z0,z0+(z1-z0)*.4,z1]; Rr = [r0,r0*.985,r1]; co, no = [], []
    for zz, r in zip(Z, Rr):
        for i in range(k): a = i*2*PI/k; q = r*(.90 if i%3 == 1 else 1); co.append((x+math.cos(a)*q,y+math.sin(a)*q,zz))
    F = [(j*k+i,j*k+(i+1)%k,(j+1)*k+(i+1)%k,(j+1)*k+i) for j in range(2) for i in range(k)]; s.add(Geo(co, F, m))
def capital(s, x, y, z, r, h, m, leaves=8, ab=None): # bell, two rings of curled leaves, scrolls, slab; z = where the shaft ends
    s.lathe([(r,0),(r*1.10,.03*h),(r*1.10,.09*h),(r*.98,.11*h),(r*.98,.45*h),(r*1.18,.72*h),(r*1.36,.86*h),(0,.86*h)], x, y, z, m, 12)
    for lv, (zz, hh, off, w) in enumerate(((.10,.38,0,.34),(.36,.40,.5,.36))):
        for i in range(leaves):
            a = (i+off)*2*PI/leaves; e = Matrix.Rotation(a,3,'Z'); S = [(1.00,0,1.),(1.10,.45,1.05),(1.22,.82,.92),(1.42,1.0,.62),(1.46,.84,.30)]; o, up = [], []
            for q, t, ww in S: p = [e@V3((r*q,sg*r*w*ww,(zz+hh*t)*h)) for sg in (-1,1)]; mid = e@V3((r*(q+.07),0,(zz+hh*t)*h)); o.append((p[0],mid,p[1]))
            for (a0,b0,c0), (a1,b1,c1) in zip(o, o[1:]):
                hint = e@V3((1,0,.2)); T = V3((x,y,z)); s.q([tuple(v+T) for v in (a0,b0,b1,a1)], hint, m); s.q([tuple(v+T) for v in (b0,c0,c1,b1)], hint, m)
    ab = ab or r*1.42
    for i in range(4): a = PI/4+i*PI/2; p = (x+math.cos(a)*ab*1.17, y+math.sin(a)*ab*1.17, z+.76*h); s.ball(r*.21, p, m, (1,1,1.15), 6)
    s.box(x-ab,x+ab,y-ab,y+ab,z+.86*h,z+h,m,.03)
def ragged(s, x0, x1, y0, y1, z0, z1, R, m='ashP', w=1.15, h=.62, soft=.7): # the broken top of a wall: loose courses of blocks
    n = max(1, round((x1-x0)/w)); q = (x1-x0)/n; hh = R.uniform(.3,1)
    for i in range(n):
        hh = min(1, max(0, hh+R.uniform(-soft,soft))); t = z0; top = z0+(z1-z0)*hh; k = 0
        while t < top: a = x0+i*q; s.box(a+.01,a+q-.01,y0+R.uniform(0,.06),y1,t,t+h-.015,m,.05,1,R.uniform(-.02,.02) if t+h >= top else 0); t += h; k += 1
def rubble(s, x, y, r, n, R, m=('ashP','marbD','ashP'), big=.5, z=0.): # a heap of broken stone
    for i in range(n):
        a = R.uniform(0,2*PI); d = r*math.sqrt(R.random()); k = big*R.uniform(.25,1)*(1.15-.6*d/r); o = rbox((k*R.uniform(.9,1.6),k*R.uniform(.6,1),k*R.uniform(.8,1.3)), R.choice(m), .07); o.transform(Matrix.Rotation(R.uniform(0,6),4,'Z')@Matrix.Rotation(R.uniform(-.5,.5),4,'X')@Matrix.Rotation(R.uniform(-.5,.5),4,'Y')); o.transform(Matrix.Translation((x+math.cos(a)*d,y+math.sin(a)*d,z+k*.22+max(0,1-d/r)*big*.25))); s.add(o)
def chain(s, a, b, m='iron', r=.16, sag=0., t=.035): # links from a to b
    a, b = V3(a), V3(b); n = max(2, round((b-a).length/(r*1.55))); P = [a.lerp(b,i/n)-V3((0,0,sag*math.sin(PI*i/n))) for i in range(n+1)]
    for i in range(n): d = (P[i+1]-P[i]); mt = d.to_track_quat('X','Z').to_matrix().to_4x4()@Matrix.Rotation(PI/2*(i%2),4,'X')@Matrix.Scale(1.45,4,(1,0,0)); s.torus(r*.62, t, tuple((P[i]+P[i+1])/2), m, mt, 6, 3)
def rope(s, a, b, r, m='rope', sag=0., n=8, k=5):
    a, b = V3(a), V3(b); P = [a.lerp(b,i/n)-V3((0,0,sag*4*(i/n)*(1-i/n))) for i in range(n+1)]; [s.rod(tuple(p), tuple(q), r, m, k) for p, q in zip(P, P[1:])]
# ── carving: rough shapes melted into one, smoothed, thinned out
def carve(s, tris, voxel, m, smooth=4):
    s.done(); L = s.L; o = geo.join('carve', L, M); [setattr(o.data.polygons, 'x', 0) if False else None]; bpy.context.view_layer.objects.active = o; o.select_set(True)
    a = o.modifiers.new('r','REMESH'); a.mode = 'VOXEL'; a.voxel_size = voxel; b = o.modifiers.new('s','SMOOTH'); b.factor = .5; b.iterations = smooth; dg = bpy.context.evaluated_depsgraph_get(); n = sum(len(p.vertices)-2 for p in o.evaluated_get(dg).data.polygons); c = o.modifiers.new('d','DECIMATE'); c.ratio = min(1, tris/max(n,1)); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.update()
    nv, nl, np_ = len(me.vertices), len(me.loops), len(me.polygons); co = np.empty(nv*3,'f4'); me.vertices.foreach_get('co',co); lv = np.empty(nl,'i4'); me.loops.foreach_get('vertex_index',lv); ls = np.empty(np_,'i4'); me.polygons.foreach_get('loop_total',ls); no = np.empty(nl*3,'f4'); me.corner_normals.foreach_get('vector',no); bpy.data.objects.remove(o); g_ = Mod(); g_.add(Geo(co, (lv, ls), m, None, no.reshape(-1,3))); print('carved', n, '->', int((ls-2).sum()), round(time.time()-T0)); return g_
def crest(s, x, y, z, r0, r1, w, m, a0=-35, a1=205, n=14): # the brush on a helmet, in the y-z plane
    for i in range(n): a = rad(a0+(a1-a0)*(i+.5)/n); R_ = (r0+r1)/2; s.box(-w/2,w/2,-(r1-r0)/2,(r1-r0)/2,-R_*rad(a1-a0)/n*.56,R_*rad(a1-a0)/n*.56,m,.02,1,0,a).transform(Matrix.Translation((x,y-math.cos(a)*R_,z+math.sin(a)*R_)))
def head(s, x, y, z, k, m, turn=0.): # helmet with a visor, looking towards -y
    t = Mod(); t.ball(.92,(0,0,0),m,(.92,1.05,1.06),18); t.lathe([(.86,-.10),(1.34,-.22),(1.36,-.14),(.90,.10)],0,-.02,.16,m,22); t.box(-.58,.58,-1.02,-.62,-.86,.02,m,.16,2); t.box(-.86,-.52,-.72,.25,-.98,.1,m,.12,2); t.box(.52,.86,-.72,.25,-.98,.1,m,.12,2); t.box(-.055,.055,-1.16,-.9,-.80,.62,m,.03)
    for sg in (-1,1): t.box(sg*.10,sg*.50,-1.10,-.90,-.30,-.18,m,.04); [t.box(sg*(.14+i*.13),sg*(.20+i*.13),-1.08,-.9,-.76,-.42,m,.02) for i in range(3)]
    t.box(-.10,.10,-.95,.95,.86,1.10,m,.04); crest(t,0,.05,.10,.98,1.62,.26,m); t.into(s,x,y,z,turn,k)
def soldier(kind): # ten units tall, looks towards -y
    s = Mod(); m = 'stat'; W = 1 if kind == 'sword' else 1.25
    for sg in (-1,1):
        x, xk, xh = sg*1.02*W, sg*.98*W, sg*.78; yy = -.35 if (kind != 'sword' and sg < 0) else 0; s.box(x-.46,x+.46,yy-1.25,yy+.55,0,.55,m,.18,2); s.rod((x,yy,.3),(xk,yy-.1,2.35),.46,m,14,.62); s.ball(.62,(x,yy+.12,1.55),m,(1,1.1,1.3)); s.ball(.60,(xk,yy-.22,2.45),m,(1,1,1.1)); s.rod((xk,yy-.1,2.4),(xh,0,4.4),.62,m,14,.86); s.box(x-.10,x+.10,yy-.72,yy-.40,.55,2.2,m,.05); s.torus(.52,.07,(x,yy,.72),m,None,14,6); s.torus(.60,.07,(x*.99,yy,2.05),m,None,14,6)
    s.lathe([(1.18,1.7),(1.42,1.2),(1.72,.2),(1.80,-.15),(0,-.1)],0,0,3.55,m,28)
    for i in range(14): a = (i+.5)*2*PI/14; s.box(-.30,.30,-.10,.10,-.95,.75,m,.05,1).transform(Matrix.Translation((math.sin(a)*1.62,-math.cos(a)*1.52,3.95))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(-.20,4,'X')); s.ball(.16,(math.sin(a)*1.88,-math.cos(a)*1.78,3.05),m,n=8)
    s.lathe([(1.22,0),(1.34,.05),(1.34,.42),(1.22,.47)],0,0,4.95,m,26); s.ball(.34,(0,-1.25,5.18),m,(1,.6,1)); s.ball(1.2,(0,0,5.9),m,(1.0,.80,1.0)); s.ball(1.42,(0,.02,7.0),m,(1.10,.80,.98)); [s.ball(.74,(sg*.64,-.62,7.15),m,(1,.62,.82)) for sg in (-1,1)]; [s.ball(.34,(sg*.36,-.86,z),m,(1,.6,.8)) for sg in (-1,1) for z in (6.25,5.72)]; s.rod((0,0,7.6),(0,-.05,8.5),.52,m,12); s.lathe([(.55,.5),(1.0,.25),(1.45,-.1)],0,0,7.75,m,20)
    def arm(sg, el, ha, sw=1.): p = (sg*1.72,.0,7.55); s.ball(.80,p,m,(1,1,.95)); [s.lathe([(0,.62),(.55,.52),(.92,.05),(.96,-.12),(.80,-.05)],p[0]+sg*.08*i,0,p[2]-.02-.30*i,m,18,Matrix.Rotation(sg*(.35+.22*i),4,'Y')) for i in range(3)]; s.rod(p,el,.52,m,12,.42); s.ball(.44,el,m); s.rod(el,ha,.44,m,12,.33); s.ball(.42,ha,m,(1,1,1.1)); d = (V3(ha)-V3(el)); s.torus(.44,.09,tuple(V3(el)+d*.35),m,d.to_track_quat('Z','X').to_matrix().to_4x4(),12,6); s.torus(.40,.08,tuple(V3(el)+d*.75),m,d.to_track_quat('Z','X').to_matrix().to_4x4(),12,6)
    if kind == 'sword': # both hands on a sword that stands on its point
        arm(-1,(-2.1,-.75,6.05),(-.30,-1.72,5.35)); arm(1,(2.1,-.75,6.05),(.28,-1.78,5.05)); s.box(-.34,.34,-1.90,-1.68,.25,4.3,m,.05); s.box(-1.15,1.15,-1.98,-1.60,4.25,4.58,m,.08); s.rod((0,-1.79,4.5),(0,-1.79,5.75),.17,m,10); s.ball(.32,(0,-1.79,5.9),m); head(s,0,-.12,8.95,.86,m)
    else: # a spear and a round shield
        arm(1,(2.55,-.35,6.35),(2.75,-1.05,7.35)); s.rod((2.75,-1.05,0),(2.75,-1.05,10.6),.13,m,10); s.lathe([(0,1.35),(.32,.35),(.12,0),(0,0)],2.75,-1.05,10.4,m,8); arm(-1,(-2.35,-.55,6.0),(-1.75,-1.35,5.3)); T = Matrix.Rotation(PI/2,4,'X')@Matrix.Rotation(-.25,4,'Y'); s.lathe([(0,.42),(.42,.36),(.46,.22),(1.2,.18),(1.55,.05),(1.62,.10),(1.74,.02),(1.74,-.10),(0,-.10)],-2.0,-1.72,4.9,m,30,T); head(s,0,-.12,8.95,.86,m,.28)
    # a cloak in heavy folds
    n, k = 26, 14
    def pt(u, v, o): x = (u-.5)*2; w = 1.55+1.15*v**1.2; f = math.sin(x*9+v*1.5)*(.05+.20*v); return (x*w, .80+.55*v+f+o-.35*(x*x)*(1-.4*v), 8.0-7.7*v+.35*(1-x*x)*(1-v))
    co = [pt(i/n,j/k,o) for o in (0,.30) for i in range(n+1) for j in range(k+1)]; q = (n+1)*(k+1); I = lambda i, j, o: o*q+i*(k+1)+j; F = [(I(i,j,0),I(i,j+1,0),I(i+1,j+1,0),I(i+1,j,0)) for i in range(n) for j in range(k)]+[(I(i,j,1),I(i+1,j,1),I(i+1,j+1,1),I(i,j+1,1)) for i in range(n) for j in range(k)]
    for i in range(n): F += [(I(i,0,0),I(i+1,0,0),I(i+1,0,1),I(i,0,1)),(I(i,k,0),I(i,k,1),I(i+1,k,1),I(i+1,k,0))]
    for j in range(k): F += [(I(0,j,0),I(0,j,1),I(0,j+1,1),I(0,j+1,0)),(I(n,j,0),I(n,j+1,0),I(n,j+1,1),I(n,j,1))]
    s.add(Geo(co, F, m)); [s.ball(.36,(sg*1.15,-.35,7.95),m,(1,.6,1)) for sg in (-1,1)]; s.box(-1.75,1.75,-2.25,1.55,-.35,.12,m,.05); return s
def lion_old(m='bronze'): # a lion's head with a ring in its mouth, one unit wide, looks towards -y
    s = Mod(); s.ball(.42,(0,.05,0),m,(1,.75,1.05)); s.ball(.27,(0,-.33,-.10),m,(1.05,1.0,.80)); s.ball(.14,(0,-.56,-.02),m,(1.2,.7,.7)); s.ball(.17,(0,-.34,-.30),m,(1,1,.6)); [(s.ball(.10,(sg*.20,-.32,.14),m,(1.2,.8,.6)), s.ball(.13,(sg*.30,-.05,.36),m,(1,.6,1)), s.ball(.15,(sg*.12,-.45,-.13),m)) for sg in (-1,1)]; s.box(-.05,.05,-.50,-.2,.0,.30,m,.03)
    for ring, (r, n, z, sc) in enumerate(((.46,13,-.02,.17),(.60,15,.10,.18))):
        for i in range(n): a = (i+ring*.5)*2*PI/n; s.ball(sc,(math.sin(a)*r,z+.08,math.cos(a)*r*1.05),m,(.75,.8,.75) if False else (1,.9,1),8); s.rod((math.sin(a)*r,z+.05,math.cos(a)*r),(math.sin(a+.25)*(r+.24),z+.16,math.cos(a+.25)*(r+.24)),.12,m,6,.03)
    return s

def lion(m='bronze'): # a lion's head with a ring in its mouth, one unit wide, looks towards -y
    s = Mod(); s.ball(.34,(0,-.02,.02),m,(1.0,.80,1.08)); s.ball(.23,(0,-.34,-.13),m,(1.0,.95,.72)); [s.ball(.135,(sg*.10,-.46,-.15),m,(1.1,1,.85)) for sg in (-1,1)]; s.ball(.10,(0,-.56,-.04),m,(1.35,.7,.75)); s.ball(.13,(0,-.38,-.36),m,(1.05,1.0,.62)); s.box(-.075,.075,-.50,-.2,-.05,.20,m,.03).transform(Matrix.Identity(4))
    for sg in (-1,1): s.box(sg*.05,sg*.26,-.36,-.20,.13,.205,m,.02,1,0,0,sg*.30); s.ball(.055,(sg*.145,-.30,.075),m,(1.1,.8,.8)); s.ball(.12,(sg*.30,-.06,.34),m,(1,.55,1.1)); s.ball(.13,(sg*.22,-.18,-.06),m,(.9,.8,.9))
    for ring, (r, n, y, L_, w) in enumerate(((.34,12,-.08,.17,.115),(.44,13,.07,.20,.13))): # locks of hair, swept to one side
        for i in range(n): a = (i+ring*.5)*2*PI/n; b = a+.30*(1 if math.sin(a) > 0 else -1); s.rod((math.sin(a)*(r-.10),y,math.cos(a)*(r-.10)),(math.sin(b)*(r+L_),y+.10,math.cos(b)*(r+L_)-.03),w,m,8,.055)
    s.torus(.20,.034,(0,-.44,-.50),m,Matrix.Rotation(PI/2-.25,4,'X'),16,6); return s
