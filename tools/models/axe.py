# The sun axe: a long gold shaft, a crescent blade carried by a winged woman, two spear points, a guard with thorns over the grip.
# Shaft along +Y (tip forward), the blade hangs down (-Z). The middle of the blue grip is the origin. Measured from photos in units of U, along the shaft from the pommel.
from kit import *
U=1.25/1910; O=213
LATHE=lathe
def P(a,d,x=0): return Vector((x,(a-O)*U,-d*U)) # along the shaft, towards the blade, sideways (metres)
HUB=1540
def build():
    lathe=lambda p,l,m,a='Y',n=40,**k: LATHE(p,l,m,a,min(n,30) if a=='Y' else n,**k)
    mat('axgold',(214,158,62),.27,1.); mat('axgold2',(255,206,112),.20,1.); mat('axdeep',(122,74,22),.42,.95); mat('axsteel',(120,126,138),.24,1.); mat('axedge',(226,232,240),.12,1.); mat('axblue',(20,34,176),.34,.25); mat('axblue2',(60,86,236),.30,.25)
    g=empty('Axe'); G=[]; L=[]
    # shaft: a tube with a faint swell, its rings, the flared collar, the pommel
    y=lambda a:(a-O)*U; lt=lambda pr,m='axgold',n=36,ids=None: G.append(lathe([(r*U,y(a)) for r,a in pr],(0,0,0),m,'Y',n,ids=ids))
    lt([(23,515),(24,560),(24.5,900),(24,1300),(24,1440),(27,1446),(27,1470),(23,1476)]); lt([(22,506),(34,509),(37,516),(37,524),(34,531),(24,535)],'axgold2')
    lt([(24,508),(31,500),(36,480),(40,452),(41,430),(39,410),(35,380),(31,352),(30,345)]); lt([(28,350),(33,347),(35,342),(35,336),(32,331),(26,329)],'axgold2')
    lt([(24,92),(31,89),(33,84),(33,78),(30,74)],'axgold2'); lt([(29,80),(27,60),(24,34),(23,22)]); lt([(20,26),(29,22),(31,14),(29,6),(20,1),(.4,0)],'axgold2')
    # the grip: silk wound on tight, every third turn a little lighter
    n=19; a0,a1=88,336; st=(a1-a0)/n; T=[]
    for i in range(n): b=a0+i*st; T+=[(25.2,b),(27.5,b+st*.25),(27.5,b+st*.75)]
    c=lathe([(r*U,y(a)) for r,a in T],(0,0,0),'axblue','Y',26); c.data.materials.append(M['axblue2'])
    for v in c.data.vertices: v.co.y+=st*U*.5*math.sin(math.atan2(v.co.z,v.co.x))
    for q in c.data.polygons:
        if int((q.center.y/U+O-a0)/st)%3==0: q.material_index=1
    G.append(c)
    # the guard: a flat band from a slanted ring on the collar round to the pommel, four thorns
    def ring(a,tilt,r,rr): t=torus(r*U,rr*U,(0,0,0),'axgold2','Y',36,8); t.rotation_euler=(tilt,0,0); t.location=(0,y(a),0); apply(t,True); return t
    G+= [ring(430,-.42,43,4.2),ring(80,.26,35,4.0)]
    path=[(410,38),(398,72),(362,110),(322,134),(278,147),(225,146),(173,133),(130,113),(100,88),(84,58),(76,32)]
    G.append(sweep([P(a,d) for a,d in path],[9*U,12*U,13*U,13*U,13*U,13*U,13*U,13*U,12*U,11*U,8*U],[3.4*U]*11,'axgold',n=12,sub=3,sq=2.2))
    for (a,d),(b,e) in (((378,103),(442,162)),((306,141),(322,226)),((192,139),(172,226)),((112,101),(50,166))):
        A,B=P(a,d),P(b,e); D=(B-A); G.append(tube(A-D*.03,A+D*.13,18.5*U,16.5*U,'axgold2',18,.0008)); G.append(tube(A+D*.10,B,15.2*U,.6*U,'axgold',18,0))
    # the hub: a thick coin with a rim; on both faces the engraved sun
    def lx(pr,m,x): o=lathe([(r*U,h) for r,h in pr],(0,0,0),m,'X',56); o.location=(x,y(HUB),0); apply(o,True); return o
    h=.0205; G.append(lx([(.5,-h+.0022),(74,-h+.0022),(77,-h+.0012),(80,-h),(87,-h),(91,-h+.0022),(92,-h+.006),(92,h-.006),(91,h-.0022),(87,h),(80,h),(77,h-.0012),(74,h-.0022),(.5,h-.0022)],'axgold',0))
    for q in(-1,1):
        G.append(lx([(90,-.0012),(93.5,-.0012),(94.5,0),(93.5,.0012),(90,.0012)],'axgold2',q*.0085)); X=q*(h-.0020)
        N=12
        for i in range(N): # rays: each is a bright ridge round a dark flame
            a=2*PI*(i+.5)/N; r0,r1=33,(64 if i%2 else 54); w=PI/N*.94; f=lambda r,t:(X,y(HUB)+math.cos(t)*r*U,math.sin(t)*r*U)
            A,B,Cc=f(r0,a-w),f(r1,a),f(r0,a+w); m3=tuple((A[k]+B[k]+Cc[k])/3 for k in range(3))
            for s,e in((A,B),(B,Cc)): G.append(sweep([s,e],1.5*U,1.5*U,'axgold2',n=4,sub=1,sq=1))
            k=.80; G.append(mesh('f',[(X+q*.0002,*(m3[j]+(p[j]-m3[j])*k for j in(1,2))) for p in(A,B,Cc)],[(0,1,2)] if q>0 else [(2,1,0)],'axdeep'))
        t=torus(32*U,1.7*U,(0,0,0),'axgold2','X',40,6); t.location=(X,y(HUB),0); apply(t,True); G.append(t)
    # sockets and the two spear points: a gold core with a flat ground blade through it
    def spike(place):
        parts=[]; co=[(27,82),(27,100),(24,104),(23,112),(26,116),(26.5,150),(25.5,190),(22.5,225),(17,258),(9,286),(3.2,300),(.4,304)]
        parts.append(('g',lathe([(r*U,a*U) for r,a in co],(0,0,0),'axgold','Y',32))); parts.append(('g',lathe([(24*U,92*U),(30*U,95*U),(31*U,100*U),(30*U,105*U),(24*U,108*U)],(0,0,0),'axgold2','Y',32)))
        out=[(134,34),(128,47),(136,55),(150,53)]+[(150+224*(i/14),max(.3,56*(1-(i/14)**2.3)**.92-3*(1-i/14)**4)) for i in range(1,15)]; vs=[]; fs=[]; mi=[]; k=6
        for a,w in out: i=max(0,1-(a-150)/235); t=(4.2+3.0*min(1,i))*U*min(1,w/14+.05); inn=max(0,w-15) ; vs+=[(t,a*U,0),(t*.82,a*U,inn*U),(.00012,a*U,w*U),(-t*.82,a*U,inn*U),(-t,a*U,0),(-.00012,a*U,w*U)]
        n=len(out)
        for i in range(n-1):
            b=i*k; c=b+k; fs+=[(b,b+1,c+1,c),(b+1,b+2,c+2,c+1),(b+2,b+3,c+3,c+2),(b+3,b+4,c+4,c+3)]; mi+=[0,1,1,0]
        fs.append((0,1,2,3,4)); mi.append(0); m0=len(vs); vs+=[(x,yy,-z) for x,yy,z in vs]; fs+=[tuple(m0+q for q in f[::-1]) for f in fs]; mi+=mi
        o=mesh('spear',vs,fs,['axsteel','axedge'],mi); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); parts.append(('l',finish(o,'axsteel',angle=20)))
        for t,o in parts:
            o.data.transform(place); (G if t=='g' else L).append(o)
    H=Matrix.Translation(P(HUB,0)); spike(H); spike(H@Matrix.Rotation(PI/2,4,'X')) # forward, and away from the blade
    # ── the crescent. t runs from horn to horn, s from the back to the edge
    R1,D1,R2,D2=393,53,505,-221; A1=math.atan2(390,100-D1); A2=math.atan2(390,100-D2); N=96
    outer=lambda t:(math.sin(t*A1)*R1,D1+math.cos(t*A1)*R1); inner=lambda t:(math.sin(t*A2)*R2,D2+math.cos(t*A2)*R2)
    def at(t,s): (a,b),(c,d)=inner(t),outer(t); return a+(c-a)*s,b+(d-b)*s
    rows=[(0,.0052),(.10,.0058),(.52,.0050),(.70,.0040),(.86,.0021),(1,.00010)]; vs=[]; fs=[]; mi=[]; k=len(rows)*2; TT=[math.sin((i/N*2-1)*PI/2*.92)/math.sin(PI/2*.92) for i in range(N+1)]
    for t in TT:
        thin=min(1,(1-abs(t))*4.5+.06); w=math.sin(t*13+.6)*.012
        for s,x in rows: q=s+(w if .4<s<.8 else 0); vs.append(P(HUB+at(t,q)[0],at(t,q)[1],x*thin))
        for s,x in rows[::-1]: q=s+(w if .4<s<.8 else 0); vs.append(P(HUB+at(t,q)[0],at(t,q)[1],-x*thin))
    for i in range(N):
        for j in range(k): e=(j+1)%k; fs.append((i*k+j,i*k+e,(i+1)*k+e,(i+1)*k+j)); mi.append(1 if j in(3,4,5,6,7) else 0)
    fs+=[tuple(range(k)),tuple(range(N*k,(N+1)*k))]; mi+=[0,0]; o=mesh('blade',vs,fs,['axsteel','axedge'],mi)
    for p in o.data.polygons: p.use_smooth=True
    sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(9)); mods(o); L.append(o)
    # the gold laid into its back, with a running, broken wave for an edge
    KEY=[(0,.50),(.07,.44),(.13,.31),(.19,.36),(.235,.47),(.29,.40),(.345,.25),(.41,.30),(.455,.43),(.52,.36),(.575,.24),(.64,.27),(.69,.40),(.75,.36),(.81,.24),(.87,.28),(.93,.17),(1,.0)]
    def wave(t):
        t=min(abs(t)/.90,1)
        for (a,b),(c,d) in zip(KEY,KEY[1:]):
            if t<=c: u=(t-a)/(c-a); u=u*u*(3-2*u); return b+(d-b)*u
        return 0
    n=132
    for q in(-1,1):
        vs=[];fs=[]; T=[(i/n*2-1)*.90 for i in range(n+1)]
        for t in T:
            w=max(wave(t),.012); thin=min(1,(1-abs(t))*4.5+.06)
            for s,x in((-.03,.0),(-.035,.0074),(w*.5,.0078),(w-.022,.0074),(w,.0066),(w+.006,.0040)): a,d=at(t,s); vs.append(P(HUB+a,d,q*x*max(thin,.5)))
        for i in range(n):
            for j in range(5): f=(i*6+j,i*6+j+1,i*6+j+7,i*6+j+6); fs.append(f)
        o=mesh('inlay',vs,fs,'axgold')
        for p in o.data.polygons: p.use_smooth=True
        sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38)); mods(o); fix(o,(q,0,0)); G.append(o)
        # a fine bright line along the wave
        G.append(sweep([P(HUB+at(t,max(wave(t),.012)-.012)[0],at(t,max(wave(t),.012)-.012)[1],q*.0076*max(min(1,(1-abs(t))*4.5+.06),.5)) for t in T[::2]],1.7*U,1.7*U,'axgold2',n=4,sub=1,sq=1))
    # ── the woman: once for each face, her head on the sun, her skirt pouring into the blade
    for q in(-1,1):
        X=lambda v:q*v; E=(0,1,0); F=(q,0,0)
        def S(d,a,x,ry,rx): return (P(HUB+a,d,X(x)),(ry*U,rx*U),E,F)
        body=[S(30,0,.0225,11,9),S(42,0,.0215,9,8.5),S(52,0,.0200,10,9),S(60,0,.0185,24,12),S(70,0,.0170,31,16),S(82,0,.0168,28,20),S(98,0,.0150,23.5,17),S(116,0,.0125,19,14),S(134,0,.0115,21,15),S(152,0,.0110,27,18),S(172,0,.0100,29,19),S(196,0,.0085,28,18),S(222,0,.0068,31,17),S(248,0,.0055,41,16),S(270,0,.0045,56,15),S(290,0,.0035,74,14),S(304,0,.0030,88,11)]
        o=loft(body,'axgold',56,2,1.)
        for v in o.data.vertices: # folds that deepen as the skirt opens
            d=-v.co.z/U; k=max(0,min(1,(d-165)/115))
            if k>0 and v.co.x*q>.001: a=(v.co.y/U+O-HUB)/max(28,28+(d-222)*.72); v.co.x+=q*(math.sin(a*16+math.sin(d*.03)*.8)*.0034+math.sin(a*29+2)*.0010)*k
        G.append(o); fix(o,None)
        G.append(sweep([P(HUB-27,150,X(.0215)),P(HUB-9,161,X(.0238)),P(HUB+10,160,X(.0236)),P(HUB+27,148,X(.0212))],[3.6*U]*4,[2.4*U]*4,'axgold2',n=6,sub=3,sq=1)) # a girdle
        # head, turned to the side; face, hair falling over the shoulder
        G.append(ball(15.5*U,P(HUB,15,X(.0262)),'axgold',(.98,.84,1.16),22)); G.append(ball(3.4*U,P(HUB+11.6,17,X(.0268)),'axgold',(.8,1.,1.5),8)); G.append(ball(5.4*U,P(HUB+7.5,25.5,X(.0266)),'axgold',(1,1.05,.8),10))
        for i in range(7):
            u=i/6; G.append(sweep([P(HUB+4-10*u,-2+2*u,X(.0285+.006*math.sin(u*PI))),P(HUB-7-7*u,8+3*u,X(.0300+.005*math.sin(u*PI))),P(HUB-13-4*u,26+4*u,X(.0275)),P(HUB-12-7*u,46+4*u,X(.0245)),P(HUB-17-6*u,62+7*u,X(.0215))],[2.6*U,4.2*U,4.2*U,3.4*U,.7*U],[2.4*U,3.6*U,3.4*U,2.6*U,.6*U],'axgold2' if i%3==1 else 'axgold',n=6,sub=2,sq=1))
        # wings
        for b in(-1,1):
            W=[(22,62,17),(52,72,30),(92,91,37),(135,117,37),(177,149,31),(214,182,21),(244,214,9),(258,232,2)] # along, towards the blade, half width
            wp=lambda i:P(HUB+b*W[i][0],W[i][1]); mid=[]
            for i,(a,d,w) in enumerate(W):
                p0,p1=wp(max(i-1,0)),wp(min(i+1,len(W)-1)); t=(p1-p0).normalized(); nn=Vector((0,-t.z*b,t.y*b)); mid.append((P(HUB+b*a,d),t,nn if nn.z>0 else -nn,w*U)) # nn: the upper, outer edge
            def on(u,v,x): # along the wing 0..1, across -1 (inner edge) .. 1 (outer edge)
                f=min(max(u,0),1)*(len(mid)-1); i=min(int(f),len(mid)-2); k=f-i; A,B=mid[i],mid[i+1]; pr=mid[max(i-1,0)][0]; nx=mid[min(i+2,len(mid)-1)][0]; a,b2=A[0],B[0]; c=.5*(2*a+(b2-pr)*k+(2*pr-5*a+4*b2-nx)*k*k+(3*a-pr-3*b2+nx)*k**3); return c+A[2].lerp(B[2],k)*((A[3]+(B[3]-A[3])*k)*v)+Vector((X(x),0,0))
            hx=lambda u,v:.0085+.0055*(1-abs(v)**2.2)*(1-u*.6) # how proud the wing stands
            m,kk=20,6; vs=[]; fs=[]
            for i in range(m+1):
                for j in range(kk+1): u,v=i/m,j/kk*2-1; vs.append(on(u,v,hx(u,v)-.0012 if 0<j<kk else .002))
            for i in range(m):
                for j in range(kk): a=i*(kk+1)+j; fs.append((a,a+1,a+kk+2,a+kk+1))
            o=mesh('wing',vs,fs,'axdeep'); [setattr(p,'use_smooth',True) for p in o.data.polygons]; fix(o,(q,0,0)); G.append(o)
            # the leading edge, then long flight feathers, then short ones laid over them like scales
            us=[i/16 for i in range(17)]; G.append(sweep([on(u,.93,.0095+.003*(1-u)) for u in us],[(5.4-3.6*u)*U for u in us],[(6.2-4.*u)*U for u in us],'axgold2',n=7,sub=1,sq=1))
            for f in range(7):
                v0=.66-f*.24; u0=.16+.035*f; u1=.995-.062*f; v1=.40-.235*f*(1-.12*f); Q=[i/10 for i in range(11)]; pts=[on(u0+(u1-u0)*k,max(-.98,v0+(v1-v0)*k),hx(u0+(u1-u0)*k,v0)+.0002+.0004*f) for k in Q]
                G.append(sweep(pts,[(4.8*(1-.55*k)*(.35 if k==0 else 1)*(.12 if k==1 else 1))*U for k in Q],[(3.5*(1-.5*k)*(.3 if k in(0,1) else 1))*U for k in Q],'axgold2' if f%3==2 else 'axgold',n=6,sub=1,sq=1))
            for r,(cnt,uu,ln,ww) in enumerate(((5,.20,.135,8.6),(4,.36,.125,8.0),(3,.51,.11,6.6))): # scallops
                for i in range(cnt):
                    v=.62-i*1.36/max(cnt-1,1); u=uu+.012*(i%2); pts=[on(u+ln*k,v-.12*k,hx(u,v)+.0016+.0017*math.sin(k*PI*.8)) for k in(0,.25,.5,.75,.93,1)]
                    G.append(sweep(pts,[2.2*U,ww*.86*U,ww*U,ww*.86*U,ww*.5*U,.6*U],[1.4*U,3.4*U,3.8*U,3.2*U,2.2*U,.5*U],'axgold' if (i+r)%2 else 'axgold2',n=6,sub=1,sq=1))
            c0=on(.045,-.05,0); pts=[]; # the curl at the shoulder
            for i in range(19): a=i/18*PI*3.7; r=(16.5*(1-i/18)**.8+1.4)*U; pts.append(Vector((X(.0195+.0040*i/18),c0.y+b*math.cos(a+2.3)*r,c0.z+math.sin(a+2.3)*r)))
            G.append(sweep(pts,[(1.4+3.*min(1,i/4))*U for i in range(19)],[(1.4+3.*min(1,i/4))*U for i in range(19)],'axgold2',n=6,sub=1,sq=1)); G.append(ball(15.5*U,c0+Vector((X(.0125),0,0)),'axgold',(.55,1,1),16))
            # arm swept back along the wing
            G.append(sweep([P(HUB+b*25,66,X(.0205)),P(HUB+b*40,82,X(.0215)),P(HUB+b*42,104,X(.0205)),P(HUB+b*30,126,X(.0195)),P(HUB+b*22,140,X(.0180))],[7.5*U,6.2*U,5.2*U,4.2*U,2.2*U],[7.5*U,6.2*U,5.2*U,4.2*U,2.2*U],'axgold',n=8,sub=2,sq=1))
    for o in G+L: # no loose ends: every part carries its own normals
        for p in o.data.polygons: p.use_smooth=True if o.name.startswith(('loft','inlay')) else p.use_smooth
    join('AxeBody',G,(0,0,0),g); join('AxeSteel',L,(0,0,0),g); empty('AxeTip',P(HUB+374,0),g); empty('AxeEdge',P(HUB,446),g); empty('AxeHub',P(HUB,0),g)
def fix(o,out): # faces the right way: along a direction for open sheets, outwards for closed ones
    bm=bmesh.new(); bm.from_mesh(o.data)
    if out is None: bmesh.ops.recalc_face_normals(bm,faces=bm.faces)
    else:
        bm.normal_update(); n=sum((f.normal*f.calc_area() for f in bm.faces),Vector())
        if n.dot(Vector(out))<0: bmesh.ops.reverse_faces(bm,faces=bm.faces)
    bm.to_mesh(o.data); bm.free()
