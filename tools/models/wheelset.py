# The clearing in the woods where the throwing-knife ending plays: a target wheel with straps, its white stand, a striped plank wall, a table, lanterns, old trees.
# Measured in bodies as they are modelled (1.8 m tall); the game scales it. Written in the game's axes (x right, y up, z towards the thrower), turned into Blender's by g().
# UVMap = (how much light reaches a vertex, a random number per board), UV2 = (along the board, across it): the shader in src/stage.js draws grain and paint from these.
import random; from mathutils.bvhtree import BVHTree; from kit import *
HUB=1.40; RW=1.30; TH=.075 # height of the axle, radius and thickness of the wheel
def g(p): return Vector((p[0],-p[2],p[1]))
R=random.Random(4)
def uvs(o, rid, along=None, across=None): # along, across: directions in game axes
    me=o.data
    while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
    me.uv_layers.new(name='UVMap'); me.uv_layers.new(name='UV2'); a=me.uv_layers['UVMap']; b=me.uv_layers['UV2']
    for p in me.polygons:
        n=p.normal
        for li in p.loop_indices:
            c=me.vertices[me.loops[li].vertex_index].co; a.data[li].uv=(1.,rid)
            if along is None: b.data[li].uv=(c.z,math.atan2(c.y,c.x)*.3); continue
            A=g(along); X=g(across); u=c.dot(A); v=c.dot(X); w=A.cross(X)
            b.data[li].uv=(u, v if abs(n.dot(w))>.5 else c.dot(w)+.37)
    return o
def grid(o, cuts, axis): # rings along its length, so light and warp have something to hold on to
    bm=bmesh.new(); bm.from_mesh(o.data); lo=min(v.co[axis] for v in bm.verts); hi=max(v.co[axis] for v in bm.verts); n=Vector((0,0,0)); n[axis]=1
    for i in range(1,cuts): c=Vector((0,0,0)); c[axis]=lo+(hi-lo)*i/cuts; bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=c,plane_no=n)
    bm.to_mesh(o.data); bm.free()
def board(L, W, T, m, a, b, face, seg=None, bevel=.006, warp=.004): # from a to b; face: which way its broad side looks
    a,b=Vector(a),Vector(b); d=(b-a).normalized(); L=(b-a).length; f=Vector(face); f=(f-d*f.dot(d)).normalized(); s=d.cross(f)
    bpy.ops.mesh.primitive_cube_add(size=1); o=C().object; o.scale=(W,T,L); apply(o); grid(o,seg or max(2,int(L/.16)),2); k=R.random()*9
    for v in o.data.vertices: z=v.co.z; v.co.y+=warp*math.sin(z*2.1+k)+warp*.5*math.sin(z*5.3+k*2); v.co.x+=warp*.6*math.sin(z*1.7+k*3)
    finish(o,m,bevel,1); rid=R.random(); X,Y,Z=g(s),g(f),g(d); mid=g((a+b)/2); u=[(v.co.z,v.co.x) for v in o.data.vertices]
    uv=[(u[l.vertex_index]) for l in o.data.loops]; nx=[p.normal.copy() for p in o.data.polygons]
    while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
    o.data.uv_layers.new(name='UVMap'); o.data.uv_layers.new(name='UV2'); a0=o.data.uv_layers['UVMap']; b0=o.data.uv_layers['UV2']
    for p in o.data.polygons:
        side=abs(p.normal.x)>.6
        for li in p.loop_indices: c=o.data.vertices[o.data.loops[li].vertex_index].co; a0.data[li].uv=(1.,rid); b0.data[li].uv=(c.z+rid*7,(c.y+.31) if side else c.x)
    M4=Matrix((( X.x,Y.x,Z.x,mid.x),(X.y,Y.y,Z.y,mid.y),(X.z,Y.z,Z.z,mid.z),(0,0,0,1))); o.data.transform(M4)
    if M4.determinant()<0: o.data.flip_normals()
    return o
def tag(o, rid=None): return uvs(o, R.random() if rid is None else rid)
def iron(o): return tag(o)
def bulge(o, amp, f):
    for v in o.data.vertices: n=noise.noise(v.co*f); v.co+=v.normal*amp*n
    return o

def wheel():
    P=[]; n=7; w=2*RW/n
    for i in range(n): # boards, cut round
        x0,x1=-RW+i*w+.0035,-RW+(i+1)*w-.0035; pts=[]; k=22; f=lambda x: math.sqrt(max(RW*RW-x*x,0))
        xs=[x0+(x1-x0)*j/k for j in range(k+1)]; pts=[(x,f(x)) for x in xs]+[(x,-f(x)) for x in reversed(xs)]; Q=[]
        for p in pts:
            if not Q or math.hypot(p[0]-Q[-1][0],p[1]-Q[-1][1])>1e-3: Q.append(p)
        dz=R.uniform(-.004,.004); m=len(Q); vs=[g((x,y,dz)) for x,y in Q]+[g((x,y,dz-TH)) for x,y in Q]
        o=mesh('plank',vs,[tuple(range(m)),tuple(range(2*m-1,m-1,-1))]+[(j,(j+1)%m,(j+1)%m+m,j+m) for j in range(m)]); finish(o,'wface',.006,1); P.append(uvs(o,R.random(),(0,1,0),(1,0,0)))
    for y in (-.62,.62): P.append(board(0,.17,.055,'setwood',(-1.06,y,-TH-.03),(1.06,y,-TH-.03),(0,0,1)))
    P.append(board(0,.17,.055,'setwood',(0,-1.12,-TH-.085),(0,1.12,-TH-.085),(0,0,1)))
    # an iron tyre and its bolts
    P.append(iron(lathe([(RW-.002,-.052),(RW+.013,-.052),(RW+.013,.040),(RW-.002,.040)],g((0,0,-TH/2)),'setiron','Y',72,.002,closed=True)))
    for i in range(16): a=(i+.5)*PI/8; P.append(iron(ball(.017,g((math.cos(a)*(RW+.012),math.sin(a)*(RW+.012),-TH/2)),'setiron',(1,1,1),8)))
    P.append(iron(cyl(.12,.05,g((0,0,-TH-.13)),'setiron','Y',.006,n=24)))
    join('Wheel',P,(0,0,0))
    # leather over wrists, ankles and the waist
    S=[]
    def strap(p, d, r, h, wide, buckle=True): # over a limb that runs along d
        d=Vector((d[0],d[1],0)).normalized(); s=Vector((-d.y,d.x,0)); path=[]; c=Vector((p[0],p[1],0)); q=r+.006
        path.append(c+s*(q+.055)+Vector((0,0,.004))); path.append(c+s*(q+.018)+Vector((0,0,.006)))
        for i in range(9): a=PI*i/8; path.append(c+s*(q*math.cos(a))+Vector((0,0,max(.012,h-r+0)+(r+.008)*math.sin(a) if 0<i<8 else .020)))
        path.append(c-s*(q+.018)+Vector((0,0,.006))); path.append(c-s*(q+.055)+Vector((0,0,.004)))
        o=sweep([g(x) for x in path],wide/2,.0055,'setleather',g(d),12,3,1.9); finish(o,'setleather'); S.append(tag(o))
        for e in (1,-1): S.append(iron(ball(.011,g(c+s*e*(q+.040)+Vector((0,0,.010))),'setiron',(1,1,1),10)))
        if buckle:
            z=h+.012; k=c+Vector((0,0,z+.004))
            for a,b in (((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))): S.append(iron(tube(g(k+d*a[0]*(wide/2+.010)+s*a[1]*.022),g(k+d*b[0]*(wide/2+.010)+s*b[1]*.022),.0042,.0042,'setbrass',8,.0008)))
    for e in (1,-1): strap((e*.503,.747),(e*.669,.743),.046,.085+.046,.050); strap((e*.302,-.737),(e*.292,-.956),.056,.090+.056,.056)
    join('WheelStraps',S,(0,0,0))
    b=[] ; c=[((-.215,.004)),(-.170,.008),(-.142,.10),(-.128,.20),(-.095,.262),(0,.276),(.095,.262),(.128,.20),(.142,.10),(.170,.008),(.215,.004)]
    o=sweep([g((x,0,z)) for x,z in c],.036,.0065,'setleather',g((0,1,0)),12,4,1.9); finish(o,'setleather'); b.append(tag(o))
    for a,d in (((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))): b.append(iron(tube(g((a[0]*.034,a[1]*.046,.288)),g((d[0]*.034,d[1]*.046,.288)),.006,.006,'setbrass',8,.001)))
    join('WheelBelt',b,(0,0,0))

def scenery():
    P=[]; W='setpaint'
    # the stand, like the one in the picture: a low white triangle on the ground with a short post; behind it two legs carry the axle
    P+=[board(0,.15,.042,W,(-1.42,.077,-.60),(.24,.077,.36),(0,0,1)),board(0,.15,.042,W,(.24,.077,.36),(1.16,.077,-.62),(0,0,1)),board(0,.15,.042,W,(-1.40,.077,-.66),(1.16,.077,-.66),(0,0,1)),board(0,.11,.11,W,(.22,0,.30),(.22,.30,.30),(0,0,1),3)]
    for s in (-1,1): P+=[board(0,.13,.07,W,(s*.66,.0,-.72),(s*.05,HUB+.10,-.36),(0,0,1)),board(0,.09,.05,W,(s*.62,.03,-.70),(s*.10,.92,-.42),(1,0,0))]
    P+=[board(0,.12,.05,W,(-.50,.52,-.60),(.50,.52,-.60),(0,0,1)),board(0,.20,.16,W,(0,HUB-.16,-.36),(0,HUB+.15,-.36),(0,0,1),3)]; P.append(iron(cyl(.036,.40,g((0,HUB,-.26)),'setiron','Y',.004,n=20))); P.append(iron(cyl(.085,.03,g((0,HUB,-.272)),'setiron','Y',.004,n=6)))
    # the wall
    n=13; x0,x1=1.72,4.62; w=(x1-x0)/n
    for i in range(n):
        h=2.72+R.uniform(-.10,.10)+(.05 if i%2 else 0); x=x0+(i+.5)*w; P.append(board(0,w-.010,.045,'setred' if i%2 else 'setcream',(x+R.uniform(-.004,.004),.02,-1.34+R.uniform(-.006,.006)),(x+R.uniform(-.010,.010),h,-1.34+R.uniform(-.006,.006)),(0,0,1)))
        for y in (.48,1.50,2.42): P.append(iron(ball(.0095,g((x+R.uniform(-.05,.05),y+R.uniform(-.01,.01),-1.315)),'setiron',(1,.6,1),8)))
    for y in (.48,1.50,2.42): P.append(board(0,.12,.06,'setwood',(x0-.05,y,-1.40),(x1+.05,y,-1.40),(0,0,1)))
    for x in (x0+.12,(x0+x1)/2,x1-.12): P.append(board(0,.13,.13,'setwood',(x,0,-1.49),(x,3.05,-1.49),(0,0,1)))
    for x in (x0+.12,x1-.12): P.append(board(0,.08,.06,'setwood',(x,.05,-2.30),(x,1.9,-1.55),(0,0,1)))
    # a table with a red cloth, crates, bales of straw, posts for the lights
    tx,tz=-1.52,3.30;
    for i in range(4): P.append(board(0,.135,.035,'setwood',(tx-.48,.80,tz-.21+i*.14),(tx+.48,.80,tz-.21+i*.14),(0,1,0)))
    for a in (-1,1):
        for b in (-1,1): P.append(board(0,.055,.055,'setwood',(tx+a*.42,0,tz+b*.21),(tx+a*.42,.79,tz+b*.21),(0,0,1),4))
    N,K=40,9; vs=[]; per=[(-.30,-.31),(.30,-.31),(.30,.31),(-.30,.31)]; # the cloth: a runner that hangs down in folds
    def edge(t): t=t%4; i=int(t); f=t-i; a,b=per[i],per[(i+1)%4]; return a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f
    for j in range(K):
        for i in range(N):
            x,z=edge(i*4/N); d=j/(K-1); l=max(0,d-.12)/.88; f=1+.20*l*(.5+.5*math.sin(i*4/N*PI*3.5+1)); vs.append(g((tx+x*(f if j else .98),.823-.30*l**1.1*(1+.25*math.sin(i*.9))-(.004 if j else 0),tz+z*(f if j else .98))))
    o=mesh('cloth',vs+[g((tx,.824,tz))],[(j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i) for j in range(K-1) for i in range(N)]+[(i,(i+1)%N,N*K) for i in range(N)],'setcloth'); finish(o,'setcloth'); P.append(tag(o))
    def crate(x,z,y,s,a):
        c,q=math.cos(a),math.sin(a); L=lambda u,v,h: (x+u*c+v*q,y+h,z-u*q+v*c); F=lambda u,v: (u*c+v*q,0,-u*q+v*c); h=s/2
        for k in range(4):
            y0=.03+s*(k+.5)/4*.94
            for e in (-1,1): P.append(board(0,s/4*.86,.022,'setwood',L(-h,e*h,y0),L(h,e*h,y0),F(0,e),3)); P.append(board(0,s/4*.86,.022,'setwood',L(e*h,-h,y0),L(e*h,h,y0),F(e,0),3))
        for e in (-1,1):
            for f in (-1,1): P.append(board(0,.055,.055,'setwood',L(e*(h-.02),f*(h-.02),.0),L(e*(h-.02),f*(h-.02),s),F(0,1),3))
        for k in range(4): P.append(board(0,s/4*.9,.022,'setwood',L(-h,-h+s*(k+.5)/4,s+.012),L(h,-h+s*(k+.5)/4,s+.012),(0,1,0),3))
    crate(-2.35,-.55,0,.62,.35); crate(-2.95,-.20,0,.52,-.25); crate(-2.42,-.52,.64,.44,.9); crate(4.05,-.72,0,.56,.2)
    def bale(x,z,y,a):
        o=box((.92,.44,.36),(0,0,.19),'sethay',.04,seg=2); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=5,use_grid_fill=True); bm.to_mesh(o.data); bm.free(); bulge(o,.030,9.); finish(o,'sethay'); tag(o); q=[o]
        for s in (-.24,.24): q.append(iron(sweep([(s,-.235,.19),(s,-.225,.37),(s,0,.392),(s,.225,.37),(s,.235,.19)],.007,.007,'setrope',(1,0,0),8,3)))
        for o in q: o.data.transform(Matrix.Translation(g((x,y,z)))@Matrix.Rotation(a,4,'Z')); P.append(o)
    bale(2.72,.35,0,.5); bale(3.35,.85,0,-.35); bale(3.02,.55,.37,.15); bale(-2.75,1.65,0,1.35)
    for x,z,h in ((-2.70,-1.35,3.35),(-2.95,3.55,3.3),(3.55,3.45,3.3)): P.append(board(0,.10,.10,'setwood',(x,-.05,z),(x+R.uniform(-.05,.05),h,z+R.uniform(-.05,.05)),(0,0,1))); P.append(iron(ball(.05,g((x,h,z)),'setiron',(1,1,.6),12)))
    def lantern(x,y,z):
        c=lambda pr,m,n=20: P.append(tag(lathe(pr,g((x,y,z)),m,'Z',n))); c([(0,0),(.066,0),(.070,.010),(.070,.030),(.052,.040),(0,.040)],'setiron'); c([(0,.042),(.040,.042),(.050,.075),(.050,.115),(.036,.150),(0,.150)],'setlamp'); c([(0,.150),(.040,.150),(.060,.162),(.058,.172),(.030,.196),(.030,.212),(.018,.222),(0,.222)],'setiron')
        for i in range(4): a=i*PI/2+.4; P.append(iron(tube(g((x+math.cos(a)*.062,y+.02,z+math.sin(a)*.062)),g((x+math.cos(a)*.056,y+.168,z+math.sin(a)*.056)),.0035,.0035,'setiron',6,.0006)))
        o=torus(.062,.0035,g((x,y+.205,z)),'setiron','Y',24,6,(1,1,1.25)); P.append(iron(o))
    lantern(-1.86,.826,3.40); lantern(-2.36,1.10,-.50); lantern(3.98,.59,-.66); lantern(3.02,.76,.52); lantern(-.92,0,-.42); lantern(1.34,0,-.28)
    # old trees: roots, a trunk that is never straight, a few dead branches
    def tree(x,z,r,h,seed):
        Q=random.Random(seed); n,k=22,26; vs=[]; lean=(Q.uniform(-.05,.05),Q.uniform(-.05,.05)); ph=[Q.random()*6.28 for _ in range(6)]; rt=Q.choice((4,5,6))
        for j in range(k):
            t=(j/(k-1))**1.5; y=t*h-.12; cx=x+lean[0]*y+.10*math.sin(y*.8+ph[0]); cz=z+lean[1]*y+.10*math.sin(y*.7+ph[1]); q=r*(1-.45*t)
            for i in range(n):
                a=i*2*PI/n; f=math.exp(-max(y,0)*3.4/(r*4)); root=.5+.5*math.cos(a*rt+ph[2]+.5*math.sin(a+ph[3])); rr=q*(1+f*(.35+1.35*root**2))+q*.10*noise.noise(Vector((math.cos(a)*2,math.sin(a)*2,y*1.3+seed)))+q*.05*noise.noise(Vector((math.cos(a)*7,math.sin(a)*7,y*3+seed))); vs.append(g((cx+math.cos(a)*rr,y,cz+math.sin(a)*rr)))
        o=mesh('trunk',vs,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)],'setbark'); finish(o,'setbark'); P.append(tag(o))
        for b in range(Q.choice((2,3,4))):
            y=Q.uniform(.34,.85)*h; a=Q.random()*6.28; L=Q.uniform(.5,1.5); p=Vector((x+lean[0]*y+.10*math.sin(y*.8+ph[0]),y,z+lean[1]*y+.10*math.sin(y*.7+ph[1]))); d=Vector((math.cos(a),.35,math.sin(a))); pt=[p,p+d*L*.35+Vector((0,.05,0)),p+d*L*.7+Vector((Q.uniform(-.1,.1),.16,Q.uniform(-.1,.1))),p+d*L+Vector((Q.uniform(-.2,.2),.32,Q.uniform(-.2,.2)))]; q=r*.20
            o=loft([(g(c),(q*(1-.28*i),q*(1-.28*i)),Vector((1,0,0)),g(d.cross(Vector((0,1,0)))).cross(g(d)).normalized()) for i,c in enumerate(pt)],'setbark',8,3); finish(o,'setbark'); P.append(tag(o))
    for i,(x,z,r) in enumerate(((-3.6,-2.6,.30),(-1.55,-4.2,.24),(.75,-3.5,.20),(2.6,-4.6,.34),(5.3,-2.6,.33),(5.6,.9,.28),(-4.7,.4,.38),(-4.3,4.2,.30),(-1.7,7.1,.32),(5.0,4.7,.34),(1.9,7.6,.26),(-6.4,-1.9,.25),(7.2,-1.0,.30),(4.1,-6.0,.26),(-3.1,-6.2,.30),(-.4,-6.4,.28))): tree(x,z,r,6.8,i*7+3)
    ao(P); join('WheelSet',P,(0,0,0))
def ao(P): # how open the sky is at each vertex, ground included
    vs,fs=[],[]
    for o in P:
        b=len(vs); vs+=[v.co.copy() for v in o.data.vertices]; fs+=[tuple(b+i for i in p.vertices) for p in o.data.polygons]
    b=len(vs); vs+=[Vector(v) for v in ((-30,-30,0),(30,-30,0),(30,30,0),(-30,30,0))]; fs.append((b,b+1,b+2,b+3)); T=BVHTree.FromPolygons(vs,fs); n=26; D=[]
    for i in range(n): z=1-(i+.5)/n; q=math.sqrt(1-z*z); a=i*2.39996; D.append((q*math.cos(a),q*math.sin(a),z))
    for o in P:
        me=o.data; A=[]
        for v in me.vertices:
            N=v.normal; t=N.orthogonal().normalized(); s=N.cross(t); c=v.co+N*.006; k=0; w=0
            for x,y,z in D:
                h=T.ray_cast(c,t*x+s*y+N*z,1.1); w+=z; k+=z*(1 if h[0] is None else min(1,h[3]/1.1)**.6)
            A.append(k/w)
        U=me.uv_layers['UVMap'].data
        for l in me.loops: U[l.index].uv=(A[l.vertex_index],U[l.index].uv[1])
def build():
    for n,c,r,m in (('wface',(235,232,224),.6,0),('setpaint',(222,220,210),.7,0),('setred',(158,22,20),.7,0),('setcream',(214,200,168),.7,0),('setwood',(112,84,58),.85,0),('setiron',(58,56,56),.45,.9),('setbrass',(196,150,74),.35,1.),('setbark',(66,54,44),.95,0),('setleather',(62,34,20),.6,0),('setcloth',(150,14,22),.9,0),('sethay',(196,156,84),.95,0),('setrope',(120,96,64),.9,0),('setlamp',(255,170,80),.5,0)): mat(n,c,r,m)
    wheel(); scenery()
