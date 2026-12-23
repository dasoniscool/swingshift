# The Buster Sword. The outline, the grooves near the guard and both materia are measured from the pictures: a = along the blade (0 guard, 1 point), d = across it (0 cutting edge, 1 back).
# Handle along +Y, blade forward, the cutting edge hangs down (-Z). The lower hand holds the origin, the upper one is at UP.
from kit import *
L=1.42; W=.305; Y0=.325; H=.0150; UP=.185  # length and width of the blade, where it starts, half its thickness
def Q(a,d): return ((Y0+a*L),(-W/2+d*W))
def inset(P,w):
    P=[Vector(p) for p in P]; n=len(P); s=sum(P[i].x*P[(i+1)%n].y-P[(i+1)%n].x*P[i].y for i in range(n)); out=[]
    for i in range(n):
        u=(P[i]-P[i-1]).normalized(); v=(P[(i+1)%n]-P[i]).normalized(); nu=Vector((-u.y,u.x))*(1 if s>0 else -1); nv=Vector((-v.y,v.x))*(1 if s>0 else -1); m=nu+nv; k=max(m.length_squared/2,.18); out.append(P[i]+m*(w/k))
    return out
def build():
    mat('busdark',(66,67,64),.50,.82); mat('busplate',(76,77,73),.46,.82); mat('busedge',(150,152,150),.34,.95); mat('busblade',(196,198,200),.24,1.); mat('busguard',(60,61,60),.46,.85); mat('busrivet',(104,107,122),.26,1.); mat('buswrap',(106,60,42),.74); mat('buswrap2',(62,32,24),.82); mat('busblack',(20,20,22),.8,.3)
    mat('glow_mgreen',(40,230,50),.08,0,(20,255,40),1.6); mat('glow_mblue',(40,130,255),.08,0,(20,110,255),1.6)
    g=empty('Buster'); G=[]; add=G.append
    # ── the slab: dark body, a wide ground edge that also runs along the slanted end
    B=.265; a1,a2=.715,.784
    ed=[(0,0),(a2,0),(1,1)]; inn=[(0,B),(a1,B),(.978,.985)]; back=[(0,1),(.978,1)]
    vs=[];ix={}
    def v(k,a,d,h):
        y,z=Q(a,d); vs.append((h,y,z)); ix[k]=len(vs)-1
    for i,(a,d) in enumerate(ed): v(('e',i),a,d,0)
    for s in(-1,1):
        for i,(a,d) in enumerate(inn): v(('i',i,s),a,d,s*H)
        for i,(a,d) in enumerate(back): v(('b',i,s),a,d,s*H)
    F=[];mi=[]
    def f(m,*k): F.append(tuple(ix[q] for q in k)); mi.append(m)
    for s in(-1,1):
        f(1,('e',0),('e',1),('i',1,s),('i',0,s)); f(1,('e',1),('e',2),('i',2,s),('i',1,s)); f(0,('i',0,s),('i',1,s),('i',2,s),('b',1,s),('b',0,s)); f(1,('i',2,s),('e',2),('b',1,s))
    f(0,('b',0,-1),('b',1,-1),('b',1,1),('b',0,1)); f(0,('b',1,-1),('e',2),('b',1,1)); f(0,('e',0),('i',0,-1),('b',0,-1),('b',0,1),('i',0,1))
    o=mesh('slab',vs,F,['busdark','busblade'],mi); bm=bmesh.new(); bm.from_mesh(o.data); es=[e for e in bm.edges if all(v2.co.z>W/2-.001 for v2 in e.verts) and abs(e.verts[0].co.y-e.verts[1].co.y)>.05]
    o.data.materials.append(M['busedge']); bmesh.ops.bevel(bm,geom=es,offset=.0022,segments=2,profile=.5,affect='EDGES',material=2); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth=False
    add(o)
    # a hair of polished steel along the very edge, where it is sharpened again and again
    for s in(-1,1):
        vv=[]
        for a,d,h in((0,0,0),(a2,0,0),(1,1,0),(.9975,.995,.0004),(a2-.0012,.017,H*.017/B),(0,.017,H*.017/B)):
            y,z=Q(a,d); vv.append((s*(h+.0003),y,z))
        q=mesh('hone',vv,[(0,1,4,5),(1,2,3,4)],'busedge'); add(q)
    # ── plates near the guard, with real gaps between them
    F0=[(.274,B),(.275,.371),(.229,.715),(.215,.711),(.180,1.)]
    G1=[(.275,.371),(.219,.357),(.184,.605),(.176,.607),(.148,.792),(.134,.901),(.134,1.)]
    C1=[(.171,B),(.119,.662),(.122,.708),(.102,.726),(.068,1.)]
    C2=[(.152,B),(.106,.602),(.080,.763),(.050,1.)]
    D=[(.100,B),(.078,.647),(.053,.794),(.052,.853),(.034,1.)]
    E=[(.060,B),(.055,.634),(.016,1.)]
    K=[(.012,B),(.012,1.)]
    plates=[ # between one groove and the next
        [(.274,B)]+[(.275,.371),(.219,.357),(.184,.605),(.176,.607),(.148,.792),(.134,.901),(.134,1.)]+C1[::-1],
        G1[1:]+[F0[4],F0[3],F0[2],(.268,.392)],
        C1+C2[::-1], C2+D[::-1], D+E[::-1], E+K[::-1]]
    gap=.0015; T=.0042
    for s in(-1,1):
        for P in plates:
            q=inset([Q(*p) for p in P],gap); add(prof([(p.x,p.y) for p in q],T,'busplate',.0011,s*(H+T/2-.0006),2,'busedge',30))
        # floor of the grooves
        q=inset([Q(*p) for p in [(.274,B),(.275,.371),(.229,.715),(.215,.711),(.180,1.),(0,1.),(0,B)]],.001); add(prof([(p.x,p.y) for p in q],.0010,'busblack',0,s*(H+.0002)))
        # the little grille
        v4=[(.129,.745),(.110,.868),(.127,.889),(.147,.761)]; q=inset([Q(*p) for p in v4],.0004); x=s*(H+T-.0006); add(prof([(p.x,p.y) for p in q],.0006,'busblack',0,x))
        A,Bq,Cq,Dq=[Vector(Q(*p)) for p in v4]
        for i in range(1,7):
            u=i/7; p,r=A.lerp(Dq,u),Bq.lerp(Cq,u); add(tube((x+s*.0004,p.x,p.y),(x+s*.0004,r.x,r.y),.0009,.0009,'busedge',6,0))
        # the plate that carries the materia: eight-sided, a slot through the middle, a socket at each end
        T2=.0074; P=[(.0,.275),(.098,.275),(.111,.315),(.111,.600),(.098,.642),(.0,.655)]; q=[Vector(Q(*p)) for p in P]; o=prof([(p.x,p.y) for p in inset(q,.0008)],T2,'busplate',.0014,s*(H+T2/2-.0004),2,'busedge',30)
        xo=s*(H+T2-.0004); cs=[]; ORB=((.078,'glow_mgreen'),(.034,'glow_mblue')); c0=Q(0,.465)[1]
        for a,_ in ORB: cs.append(cc(.0238,.012,(xo,Q(a,.465)[0],c0),'X','busblack',40))
        o=cut(o,*cs,cb((.0030,.150,.0062),(xo,Q(.052,.465)[0],c0),m='busblack'),tidy=False)
        sel(o); bpy.ops.mesh.customdata_custom_splitnormals_clear(); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(25)); w=o.modifiers.new('w','WEIGHTED_NORMAL'); w.keep_sharp=True; mods(o); add(o)
        q2=inset(q,.0052); 
        for i in range(len(q2)-1): # a scored line just inside its rim
            a,b=q2[i],q2[i+1]; add(tube((xo,a.x,a.y),(xo,b.x,b.y),.0006,.0006,'busblack',5,0))
        for a,m in ORB:
            y=Q(a,.465)[0]; add(torus(.0238,.0017,(xo-s*.0002,y,c0),'busedge','X',40,8)); add(ball(.0212,(s*(H+.0008),y,c0),m,(.40,1,1),28)); add(pipe(.0236,.0206,.0060,(xo-s*.0045,y,c0),'busblack','X',0,36))
        # a step in the ground edge next to the guard
        P=[(0,.232),(.034,.232),(.041,.262),(.041,B+.03),(0,B+.03)]; add(prof([(p.x,p.y) for p in inset([Vector(Q(*p)) for p in P],.0004)],T,'busplate',.0010,s*(H+T/2-.0014),2,'busedge',30))
    # bands round the back edge where the grooves run over it
    for a in(.180,.134,.068,.050,.034,.016): y,z=Q(a,1); add(box((2*H+.0074,.0032,.006),(0,y,z-.0016),'busblack',.0004))
    # ── the guard: an iron beam with a flange on either side and five rivets
    gy=Y0-.0275; add(box((.066,.040,.352),(0,gy,0),'busguard',.0022,edge='busedge'))
    for q in(-1,1): add(box((.086,.0078,.374),(0,gy+q*.0238,0),'busguard',.0018,edge='busedge'))
    for q in(-1,1): add(box((.074,.0030,.360),(0,gy+q*.0186,0),'busblack',.0004))
    for s in(-1,1):
        for i in range(5): z=(i-2)*.0745; add(ball(.0104,(s*.0325,gy,z),'busrivet',(.72,1,1),18)); add(pipe(.0126,.0098,.0016,(s*.0334,gy,z),'busblack','X',.0003,24))
    # blade socket: two cheeks that hold the slab behind the guard
    for s in(-1,1): add(box((.010,.016,W*.985),(s*(H+.0044),Y0+.0055,0),'busguard',.0020,edge='busedge'))
    # ── collar, handle, pommel
    lt=lambda pr,m,n=36,e=None: add(lathe(pr,(0,0,0),m,'Y',n,.0006 if e else 0,e))
    hy=gy-.0277; lt([(.012,hy-.050),(.0200,hy-.049),(.0222,hy-.046),(.0222,hy-.040),(.0196,hy-.038),(.0196,hy-.030),(.0226,hy-.028),(.0226,hy-.020),(.0205,hy-.018),(.0238,hy-.006),(.0262,hy+.002),(.012,hy+.004)],'busguard',36,'busedge')
    b0,b1=-.078,hy-.048; k=15; st=(b1-b0)/k; T=[]
    for i in range(k): b=b0+i*st; T+=[(.0162,b),(.0186,b+st*.16),(.0190,b+st*.45),(.0184,b+st*.82),(.0168,b+st*.97)]
    c=lathe(T,(0,0,0),'buswrap','Y',30); c.data.materials.append(M['buswrap2'])
    for w in c.data.vertices: t=math.atan2(w.co.x,w.co.z); w.co.y+=st*.62*math.sin(t); r=1+.030*noise.noise(Vector((w.co.x*90,w.co.y*42,w.co.z*90))); w.co.x*=r*.94; w.co.z*=r*1.06
    for i,p in enumerate(c.data.polygons):
        if i%(len(T)-1)%5 in(3,4): p.material_index=1
    add(c)
    lt([(.010,-.112),(.0208,-.111),(.0240,-.107),(.0248,-.101),(.0248,-.086),(.0232,-.082),(.0232,-.079),(.0212,-.076),(.012,-.074)],'busguard',36,'busedge'); lt([(.0001,-.1135),(.0088,-.1135),(.0100,-.1115),(.0100,-.108)],'busrivet',24)
    join('BusterBody',G,(0,0,0),g); empty('BusterTip',(0,Q(1,1)[0],Q(1,1)[1]),g)
    me=bpy.data.objects['BusterBody'].data; me.calc_loop_triangles(); print('BUSTER tris',len(me.loop_triangles),'mats',[m.name for m in me.materials],'dims',[round(x,3) for x in bpy.data.objects['BusterBody'].dimensions])
