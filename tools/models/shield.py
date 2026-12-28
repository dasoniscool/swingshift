# The Star Shield: a shallow dome of spun metal in rings of red, silver and blue, a star of five folded pieces in the middle, two leather straps on steel rails behind it.
# The face looks along +Y, the middle of the front is the origin. Worn on the left arm: the hand holds the strap at +X, the forearm goes through the one at -X.
from kit import *
R=.365; SAG=.074; RS=(R*R+SAG*SAG)/(2*SAG); TH=.0052; B1,B2,B3=.425*R,.605*R,.805*R; HX=.098; GY=-.0600; AY=-.1180 # rings; where the straps are and how far behind the origin
def fr(r): return math.sqrt(RS*RS-r*r)-RS # the front of the dome
def bk(r): return fr(r)-TH
def poly_in(P,d): # a polygon (counter-clockwise), every side moved inwards
    n=len(P); L=[]
    for i in range(n): a,b=P[i],P[(i+1)%n]; t=(b-a).normalized(); L.append((a+Vector((-t.y,t.x))*d,t))
    out=[]
    for i in range(n): (p,t),(q,u)=L[i-1],L[i]; k=(q-p).cross(u)/t.cross(u); out.append(p+t*k)
    return out
def piece(i): # one fifth of the star: a kite with a fold from the middle to the point, a cut line running round inside its edge
    a=PI/2+i*2*PI/5; T_,I_=.972*B1,.475*B1; e=lambda r,q:Vector((math.cos(q)*r,math.sin(q)*r)); C_=Vector((0,0)); K=[C_,e(I_,a-PI/5),e(T_,a),e(I_,a+PI/5)]
    ax=e(1,a); H={0:.0125,1:.0052,2:.0034}
    def h(p): # height above the dome: linear over each half of the kite
        s=1 if ax.cross(p)>=0 else -1; v=e(I_,a+s*PI/5); t=e(T_,a); d=t.cross(v); u=p.cross(v)/d; w=t.cross(p)/d; return H[0]*(1-u-w)+H[2]*u+H[1]*w
    base=poly_in(K,.0009); loops=[(base,-.004,None),(base,0,0),(poly_in(K,.0066),0,0),(poly_in(K,.0070),-.0011,1),(poly_in(K,.0080),-.0011,1),(poly_in(K,.0084),0,0)]
    vs=[];fs=[];mi=[]
    for P,o,_ in loops:
        for p in P: r=p.length; vs.append((p.x,fr(r)+(h(p)+o if o>-.003 else -.001),p.y))
    for k in range(1,len(loops)):
        m=loops[k][2]; m=1 if k in(3,4,5) else 0
        for j in range(4): fs.append(((k-1)*4+j,(k-1)*4+(j+1)%4,k*4+(j+1)%4,k*4+j)); mi.append(m)
    q=(len(loops)-1)*4; fs+=[(q,q+1,q+2),(q,q+2,q+3)]; mi+=[0,0]
    o=mesh('kite',vs,fs,['dskstar','dskseam'],mi); 
    for p in o.data.polygons: p.use_smooth=False
    # a little life on the outer edge: it catches the light
    b=o.modifiers.new('b','BEVEL'); b.width=.0007; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=math.radians(50); mods(o); return o
def rail(sx,A): # steel bar along the back, wide angle out to the rim
    P=[(sx*.214,.262),(sx*.176,.214),(sx*.118,.122),(sx*HX,.090),(sx*HX,.045),(sx*HX,0),(sx*HX,-.045),(sx*HX,-.090),(sx*.118,-.122),(sx*.176,-.214),(sx*.214,-.262)]
    def strip(P,w,y0,y1,m,bev,edge=None):
        L=[];n=len(P)
        for i in range(n): d=(Vector(P[min(i+1,n-1)])-Vector(P[max(i-1,0)])).normalized(); s=Vector((-d.y,d.x)); p=Vector(P[i]); L.append((p+s*w,p-s*w))
        vs=[]; 
        for a,b in L:
            for q,y in((a,y0),(b,y0),(b,y1),(a,y1)): vs.append((q.x,bk(q.length)+y,q.y))
        fs=[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for i in range(n-1) for j in range(4)]+[(3,2,1,0),((n-1)*4,(n-1)*4+1,(n-1)*4+2,(n-1)*4+3)]
        return finish(mesh('strip',vs,fs,m),m,bev,2,edge,40)
    A(strip(P,.0180,.002,-.0046,'dskrail',.0012,'dskedge'))
    A(strip(P,.0205,.002,-.0016,'dskrail',.0005,'dskedge'))
    riv=lambda x,z,o=0: A(ball(.0044,(x,bk(math.hypot(x,z))-.0072-o,z),'dskrivet',(1,.62,1),14))
    for sz in(-1,1): # leather on the two arms, a little worn away at the ends
        Q=[(sx*(.126+.052*k/6),sz*(.135+.083*k/6)) for k in range(7)]; A(strip(Q,.0125,-.003,-.0092,'dskhide',.0022,'dskworn')); A(strip([Q[0],Q[1]],.0148,-.003,-.0104,'dskhide',.0018,'dskworn')); A(strip([Q[5],Q[6]],.0148,-.003,-.0104,'dskhide',.0018,'dskworn'))
        riv(sx*.1395,sz*.1565,.0026); riv(sx*.1650,sz*.1970,.0026)
def strap(x,top,z0,w,t,A,m='dskhide',grip=False): # a loop of leather standing off the back
    b=lambda z: bk(math.hypot(x,z))
    p=[(x,b(z0+.016)-.0080,z0+.016),(x,b(z0)-.0110,z0+.004),(x,b(z0)*.45+top*.55,z0-.008),(x,top+.004,z0*.72),(x,top,z0*.36),(x,top,0),(x,top,-z0*.36),(x,top+.004,-z0*.72),(x,b(z0)*.45+top*.55,-z0+.008),(x,b(z0)-.0110,-z0-.004),(x,b(z0+.016)-.0080,-z0-.016)]
    A(sweep(p,w,t,m,(1,0,0),16,4,1.9 if not grip else 1.25))
    for s in(-1,1): A(box((w*2+.006,.0070,.030),(x,b(z0+.010)-.0075,s*(z0+.010)),'dskhide',.0024,edge='dskworn')); [A(ball(.0044,(x+q*w*.55,b(z0+.010)-.0112,s*(z0+.012)),'dskrivet',(1,.62,1),14)) for q in((-1,1) if w>.012 else (0,))]
def build():
    mat('dskred',(176,16,26),.34,.88); mat('dsksilver',(196,200,204),.30,.96); mat('dskblue',(16,62,168),.34,.86); mat('dskstar',(214,217,220),.30,.96); mat('dskseam',(26,27,31),.6,.5); mat('dskrim',(224,228,232),.26,1.); mat('dskback',(128,136,142),.44,.9)
    mat('dskrail',(150,156,162),.36,.95); mat('dskedge',(214,218,222),.28,1.); mat('dskhide',(70,43,26),.72); mat('dskworn',(134,90,56),.66); mat('dskgrip',(46,29,19),.8); mat('dskrivet',(206,196,176),.28,1.)
    g=empty('Shield'); G=[]; A=G.append; S=.0011; D=.0013
    # ── the dome: from the middle of the face over the rim to the middle of the back, seams between the rings
    names=['dskblue','dskseam','dskred','dsksilver','dskrim','dskback']; pr=[];ids=[]
    def run(r0,r1,k,m,f=fr,o=0):
        for i in range(k+1):
            r=r0+(r1-r0)*i/k; pr.append((max(r,1e-5),f(r)+o)); ids.append(m)
    def ring(r0,r1,k,m): # its edges fall away a little
        pr.append((r0,fr(r0)-D)); ids.append(m); pr.append((r0+.0004,fr(r0)-D*.30)); ids.append(m); run(r0+.0016,r1-.0016,k,m); pr.append((r1-.0004,fr(r1)-D*.30)); ids.append(m); pr.append((r1,fr(r1)-D)); ids.append(1)
    run(0,B1-.0016-S,7,0,fr,-.0010); pr.append((B1-S,fr(B1)-.0010-D)); ids.append(1)
    ring(B1,B2-S,5,2); ring(B2,B3-S,5,3); ring(B3,R-.0040,5,2)
    pr+= [(R-.0032,fr(R)-.0004),(R-.0010,fr(R)-.0008),(R,fr(R)-.0026),(R-.0004,fr(R)-.0046),(R-.0024,bk(R)-.0010)]; ids+=[4,4,4,4,5]
    for r1,r0 in((B3,R-.006),(B2,B3),(B1,B2)): run(r0-.001,r1+.001,3,5,bk); ids[-1]=1; pr.append((r1+.0006,bk(r1)+.0010)); ids.append(1); pr.append((r1-.0002,bk(r1)+.0010)); ids.append(1)
    run(B1-.001,.0,4,5,bk)
    A(lathe(pr,(0,0,0),names,'Y',112,0,None,False,ids))
    for i in range(5): A(piece(i))
    # ── behind it
    for s in(-1,1): rail(s,A)
    strap(HX,GY,.074,.0128,.0112,A,'dskgrip',True); strap(-HX,AY,.078,.0190,.0036,A)
    for k in range(9): z=-.036+k*.009; A(torus(.0126,.0013,(HX,GY,z),'dskworn','Z',18,6,(1,.88,1)) if 0 else pipe(.0136,.0110,.0016,(HX,GY,z),'dskworn','Z',.0005,18)) # cord round the grip
    A(box((.012,.0052,.030),(-HX-.0002,AY-.0018,.022),'dskrail',.0014,edge='dskedge')); A(box((.0260,.0044,.0050),(-HX,AY-.0040,.022),'dskrail',.0012,edge='dskedge')) # buckle
    join('ShieldBody',G,(0,0,0),g)
    me=bpy.data.objects['ShieldBody'].data; me.calc_loop_triangles(); print('SHIELD tris',len(me.loop_triangles),'mats',[m.name for m in me.materials],'dims',[round(x,3) for x in bpy.data.objects['ShieldBody'].dimensions])
