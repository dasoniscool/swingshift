# The robot: every player and every training dummy. Built as separate joints; limbs hang down -Z from their joint, front is +Y, limbs are the LEFT one (outside is -X), the game mirrors them.
# Whole parts (DHead, DFarm, DShin ...) are what can be cut to pieces; the ...B parts leave out the piece that moves on its own (antenna, hand, foot).
from kit import *
import bothand
from mathutils.bvhtree import BVHTree
X,Y,Z=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
def paint():
    if 'tpanel' in M: return
    mat('tpanel',(186,22,20),.46); mat('tedge',(232,74,62),.34); mat('tcord',(44,47,57),.58,.25); mat('tgap',(9,9,12),.8); mat('tsteel',(120,128,142),.30,.9); mat('tgun',(52,56,66),.40,.75); mat('tgunedge',(126,134,150),.30,.85); mat('twedge',(255,255,255),.4); mat('tbedge',(74,74,86),.38,.3); mat('trub',(17,17,21),.88); mat('tglass',(5,6,9),.17,.1); mat('taccent',(255,122,20),.40); mat('tdedge',(120,40,42),.5)
    M['tglow']=mat('glow_bot',(170,240,255),.3,0,(120,225,255),3.)
def cr(a,b,c,d,t): return .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t*t*t)
class Surf: # a body of sections up an axis: (z, half width, half depth, centre y, squareness). a: 0 = front, a quarter turn = the right side
    def __init__(s,secs): s.k=[tuple(q)+(0,1.)[len(q)-3:] if len(q)<5 else tuple(q) for q in sorted(secs)]
    def sec(s,z):
        K=s.k; z=min(max(z,K[0][0]),K[-1][0]); i=0
        while i<len(K)-2 and z>K[i+1][0]: i+=1
        a,b,c,d=K[max(i-1,0)],K[i],K[i+1],K[min(i+2,len(K)-1)]; h=(c[0]-b[0]) or 1; t=(z-b[0])/h; o=[]
        for q in range(1,5): # sections are not evenly spaced: slopes per metre
            m0=(c[q]-a[q])/((c[0]-a[0]) or 1) if a is not b else (c[q]-b[q])/h; m1=(d[q]-b[q])/((d[0]-b[0]) or 1) if d is not c else (c[q]-b[q])/h; o.append((2*t**3-3*t*t+1)*b[q]+(t**3-2*t*t+t)*m0*h+(-2*t**3+3*t*t)*c[q]+(t**3-t*t)*m1*h)
        return o
    def raw(s,a,z): rx,ry,cy,sq=s.sec(z); u,v=math.sin(a),math.cos(a); e=1/sq; return Vector((math.copysign(abs(u)**e,u)*rx,math.copysign(abs(v)**e,v)*ry+cy,z))
    def nor(s,a,z): z0,z1=s.k[0][0],s.k[-1][0]; h=.002; za,zb=max(z-h,z0),min(z+h,z1); p=s.raw(a+.01,z)-s.raw(a-.01,z); q=s.raw(a,zb)-s.raw(a,za); return p.cross(q).normalized()*-1 if p.cross(q).length>1e-12 else Vector((0,0,1))
    def at(s,a,z,off=0): p=s.raw(a,z); return p+s.nor(a,z)*off if off else p
def norm_(o,ang=38):
    for p in o.data.polygons: p.use_smooth=True
    sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(ang)); mods(o); return o
def shell(S,m,z0=None,z1=None,nz=12,na=28,gz=(),ga=(),gw=.0030,gd=.0035,gap='tgap',off=0,fn=None,ids=None): # a skin with grooves: gz heights, ga (angle, from, to)
    z0=S.k[0][0] if z0 is None else z0; z1=S.k[-1][0] if z1 is None else z1; rows=[(z0+(z1-z0)*i/nz,0) for i in range(nz+1)]; rows=[r for r in rows if all(abs(r[0]-g)>gw*1.4 for g in gz)]
    for g in gz: rows+=[(g-gw*.5,0),(g-gw*.34,1),(g+gw*.34,1),(g+gw*.5,0)]
    rows.sort(); cols=[(i*2*PI/na,None) for i in range(na)]; r=sum(S.sec((z0+z1)/2)[:2])/2; aw=gw/r
    for k,(a,b0,b1) in enumerate(ga): a%=2*PI; cols=[c for c in cols if min(abs(c[0]-a),2*PI-abs(c[0]-a))>aw*1.1 or c[1] is not None]; cols+=[((a+d*aw)%(2*PI),(k,i)) for d,i in ((-.5,0),(-.34,1),(.34,1),(.5,0))]
    cols.sort(key=lambda c:c[0]); n=len(cols); vs,fs,mi=[],[],[]
    for z,g in rows:
        for a,q in cols:
            deep=g or (q is not None and q[1] and ga[q[0]][1]<=z<=ga[q[0]][2]); vs.append(S.at(a,z,off+(fn(a,z) if fn else 0)-(gd if deep else 0)))
    for i in range(len(rows)-1):
        for j in range(n):
            k=(j+1)%n; z=(rows[i][0]+rows[i+1][0])/2; a,b=cols[j][1],cols[k][1]; ing=(rows[i][1] and rows[i+1][1]) or (a and b and a[0]==b[0] and a[1] and b[1] and ga[a[0]][1]<=z<=ga[a[0]][2]); fs.append((i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j)); mi.append(1 if ing else (ids(cols[j][0],z) if ids else 0))
    c0,c1=len(vs),len(vs)+1; vs+=[sum((Vector(v) for v in vs[:n]),Vector())/n,sum((Vector(v) for v in vs[-n:]),Vector())/n]; L=(len(rows)-1)*n
    for j in range(n): fs+=[(j,c0,(j+1)%n),(L+j,L+(j+1)%n,c1)]; mi+=[0,0]
    return norm_(mesh('shell',vs,fs,[m,gap]+list(ids.mats if ids else []),mi))
def panel(S,a,z,w,h,t,m,edge=None,n=3.2,b=.0022,gap=.0022,seg=22,taper=0,skew=0,uv=False,dome=0,inner=1,off=0,hole=None): # a plate lying on a skin: half width and height, thickness; its rim is bevelled, a dark line runs round it
    R=lambda z: max(sum(S.sec(z)[:2])/2,.012); K=[]; bz=b/max(min(w,h),1e-4)
    if gap: g=1+gap/min(w,h); K+=[(g,.0006,2)]
    K+=[(1.,-.0015,2) if gap else (1.,-.003,0),(1.,t*.45,1),(1-bz*.45,t*.86,1),(1-bz,t,0)]+[((1-bz)*(1-i/inner),t+dome*(1-((1-i/inner)**2)),0) for i in range(1,inner)]
    vs,fs,mi,uvs=[],[],[],[]
    def P(x,y,o): zz=z+y*h; ww=w*(1+taper*y); aa=a+(x*ww+skew*y*h)/R(z); return S.at(aa,min(max(zz,S.k[0][0]+1e-4),S.k[-1][0]-1e-4),o+off)
    for r,o,k in K:
        for i in range(seg): q=i*2*PI/seg+PI/seg; u,v=math.cos(q),math.sin(q); x,y=math.copysign(abs(u)**(2/n),u)*r,math.copysign(abs(v)**(2/n),v)*r; vs.append(P(x,y,o)); uvs.append((x,y))
    for i in range(len(K)-1):
        for j in range(seg): fs.append((i*seg+j,i*seg+(j+1)%seg,(i+1)*seg+(j+1)%seg,(i+1)*seg+j)); mi.append(K[i+1][2])
    c=len(vs); vs.append(P(0,0,t+dome)); uvs.append((0,0)); L=(len(K)-1)*seg
    for j in range(seg): fs.append((L+j,L+(j+1)%seg,c)); mi.append(0)
    o=mesh('panel',vs,fs,[m,edge or m,'tgap'],mi)
    if uv:
        l=o.data.uv_layers.new(name='UVMap'); 
        for p in o.data.loops: l.data[p.index].uv=(uvs[p.vertex_index][0]*.5+.5,uvs[p.vertex_index][1]*.5+.5)
    return norm_(o)
def hinge(r,w,loc,m='tgun',cap='tsteel',axis='X',bolt='tgap',n=18): # a joint seen from the side: a drum with a stepped cap and a bolt on either end
    x,y,z=loc; o=[lathe([(0,-w),(r*.50,-w),(r*.56,-w+.003),(r*.60,-w+.0035),(r*.64,-w+.0015),(r*.90,-w+.002),(r,-w+.006),(r,w-.006),(r*.90,w-.002),(r*.64,w-.0015),(r*.60,w-.0035),(r*.56,w-.003),(r*.50,w),(0,w)],loc,[m,cap],axis,n,ids=[1,1,0,0,0,0,0,0,0,0,0,1,1])]; 
    return o+[cyl(r*.24,.003,(x+s*(w+.0008),y,z),bolt,axis,0,n=6) for s in(-1,1)]
def bellows(z0,z1,r0,r1,k,m='trub',d=.006,n=26,cy=0,sq=1.): # a ribbed rubber sleeve
    S=[]; 
    for i in range(k*4+1): t=i/(k*4); S.append(((0,cy,z0+(z1-z0)*t),tuple(a+(b-a)*t-(d if i%4==0 else d*.35 if i%2 else 0) for a,b in zip(r0,r1)),X,Y))
    return loft(S,m,n,1,sq)
def vent(p,w,h,k,rot=(0,0,0),m='tgap',m2='tgun'): # slats in a dark frame; p on the surface, facing +Y before turning
    R=Matrix.LocRotScale(Vector(p),__import__('mathutils').Euler(rot),None); L=[box((w,.006,h),(0,0,0),m,.0012,seg=1)]+[box((w*.86,.0036,h/k*.42),(0,.0030,(i-(k-1)/2)*h/k),m2,.0006,(.5,0,0),seg=1) for i in range(k)]
    for o in L: o.data.transform(R)
    return L
def copyof(o):
    q=o.copy(); q.data=o.data.copy(); C().collection.objects.link(q); return q

class Cloth: # arc lengths round a body of sections, so that plates can be drawn in metres: l runs from the angle c, z is the height
    def __init__(s,S,z,c=0,n=360):
        s.S=S; s.c=c; s.n=n; P=[S.raw(c+(i-n/2)*2*PI/n,z) for i in range(n+1)]; L=[0]
        for a,b in zip(P,P[1:]): L.append(L[-1]+(b-a).length)
        m=L[n//2]; s.L=[x-m for x in L]
    def a(s,l):
        from bisect import bisect_right
        l=min(max(l,s.L[0]),s.L[-1]); i=min(max(bisect_right(s.L,l)-1,0),s.n-1); d=s.L[i+1]-s.L[i] or 1; return s.c+(i+(l-s.L[i])/d-s.n/2)*2*PI/s.n
def rounded(P,r,step=.016,q=3): # a polygon with its corners taken off and its long sides divided
    n=len(P); P=[Vector((*q,0)) for q in P]; o=[]
    for i in range(n):
        a,b,c=P[i-1],P[i],P[(i+1)%n]; u,v=a-b,c-b; k=min(r,u.length*.45,v.length*.45); p,q=b+u.normalized()*k,b+v.normalized()*k
        for t in((0,.5,1) if q>2 else (0,1)): o.append(p*(1-t)**2+b*2*t*(1-t)+q*t*t)
    O=[]; 
    for i,a in enumerate(o):
        b=o[(i+1)%len(o)]; O.append(a); L=(b-a).length; m=int(L/step)
        for t in range(1,m+1): O.append(a.lerp(b,t/(m+1)))
    return O
def plate(S,P,t,m,edge=None,c=0,r=.008,b=.0026,wall=.007,off=0,dome=0,ridge=0,inner=None,step=.030,flip=False,rim='tgun',holes=()): # an armour plate: thick, bevelled, standing off the skin S. P: corners (metres round from the angle c, height)
    if flip: P=[(-x,z) for x,z in P]
    A=sum(P[i-1][0]*P[i][1]-P[i][0]*P[i-1][1] for i in range(len(P))); P=P if A>0 else P[::-1]; zs=[z for _,z in P]; C=Cloth(S,(min(zs)+max(zs))/2,c); tiny=t<.0045; O=rounded(P,r,.05 if tiny else step,2 if tiny else 3); inner=(2 if dome>.0035 or ridge else 1) if inner is None else min(inner,2 if dome or ridge else 1); n=len(O); mid=sum(O,Vector())/n; W=max(abs(q.x-mid.x) for q in O) or 1
    N=[]
    for i in range(n): d=(O[(i+1)%n]-O[i-1]).normalized(); N.append(Vector((-d.y,d.x,0)))
    z0,z1=S.k[0][0]+1e-4,S.k[-1][0]-1e-4; lift=lambda q: dome*(1-min(1,((q-mid).length/(W*1.3))**2))+ridge*max(0,1-abs(q.x-mid.x)/W)
    def V3(q,o): return S.at(C.a(q.x),min(max(q.y,z0),z1),o+off)
    R=[([q-N[i]*.0004 for i,q in enumerate(O)],-wall,0,1),(O,t-b,1,1),*([] if tiny else [([q+N[i]*b*.45 for i,q in enumerate(O)],t-b*.3,1,1)]),([q+N[i]*b for i,q in enumerate(O)],t,1,1)]
    I=R[-1][0]; R+=[([q.lerp(mid,h/(inner+1)) for q in I],t,0,1) for h in range(1,inner+1)]; vs,fs,mi=[],[],[]
    for Q,o,_,l in R: vs+=[V3(q,o+lift(q)*(1 if o>0 else 0)) for q in Q]
    for k in range(len(R)-1):
        for i in range(n): fs.append((k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i)); mi.append(2 if k==0 else 1 if k<(2 if tiny else 3) else 0)
    vs.append(V3(mid,t+lift(mid))); L=(len(R)-1)*n
    for i in range(n): fs.append((L+i,L+(i+1)%n,len(vs)-1)); mi.append(0)
    return norm_(mesh('plate',vs,fs,[m,edge or m,rim],mi),32)
def two(*a,**k): return [plate(*a,**k),plate(*a,**{**k,'c':-k.get('c',0),'flip':True})] # left and right
def cords(S,n,amp=.0045,tw=9.,nz=7,m='tcord',z0=None,z1=None,na=None,gz=()): # synthetic muscle: strands side by side, slightly twisted
    z0=S.k[0][0] if z0 is None else z0; z1=S.k[-1][0] if z1 is None else z1; K=(-amp,-amp*.22,0,-amp*.22); N=n*4; vs=[S.at((q+.0)*2*PI/N-2*tw*z/n,z,K[q%4]) for i in range(nz+1) for z in(z0+(z1-z0)*i/nz,) for q in range(N)]
    fs=[(i*N+q,i*N+(q+1)%N,(i+1)*N+(q+1)%N,(i+1)*N+q) for i in range(nz) for q in range(N)]+[tuple(range(N))[::-1],tuple(nz*N+q for q in range(N))]; return norm_(mesh('cords',vs,fs,[m],[0]*len(fs)),50)
def ring(S,z0,z1,o,m,na=22,b=.0025): # a band round a body
    vs=[S.at(j*2*PI/na,z,q) for z,q in((z0,-.004),(z0,o-b),(z0+b,o),(z1-b,o),(z1,o-b),(z1,-.004)) for j in range(na)]; return norm_(mesh('ring',vs,[(k*na+j,k*na+(j+1)%na,(k+1)*na+(j+1)%na,(k+1)*na+j) for k in range(5) for j in range(na)],[m],[0]*5*na),32)
def bolts(S,P,r=.0030,m='tsteel',c=0,off=.012,z=None): # little screws standing on a plate
    o=[]
    for l,h in P:
        C=Cloth(S,h,c); a=C.a(l); p=S.at(a,h,off); n=S.nor(a,h); q=cyl(r,.0024,(0,0,0),m,'Z',.0005,n=6); q.data.transform(Matrix.Translation(p)@n.to_track_quat('Z','Y').to_matrix().to_4x4()); o.append(q)
    return o

def head():
    S=Surf([(.040,.052,.058,.012,1.1),(.052,.066,.080,.018,1.12),(.078,.083,.107,.018,1.14),(.112,.099,.122,.010,1.12),(.160,.1115,.1295,-.001,1.06),(.205,.1105,.1285,-.008,1.),(.245,.0950,.1130,-.013,1.),(.274,.0690,.0840,-.016,1.),(.290,.0400,.0500,-.017,1.),(.2965,.0170,.0210,-.017,1.),(.2985,.0030,.0040,-.017,1.)])
    H=[shell(S,'tred',nz=13,na=28,gz=(.2135,),ga=((PI,.05,.212),),gw=.0036)]
    # visor: an angular frame, dark glass, the screen behind it
    H+=[plate(S,[(-.158,.182),(-.120,.2075),(0,.2120),(.120,.2075),(.158,.182),(.146,.138),(.088,.1205),(0,.1150),(-.088,.1205),(-.146,.138)],.0095,'tblack','tbedge',b=.0042,r=.014,wall=.004,inner=1),
        plate(S,[(-.147,.180),(-.113,.2015),(0,.2055),(.113,.2015),(.147,.180),(.137,.143),(.083,.1270),(0,.1220),(-.083,.1270),(-.137,.143)],.0062,'tglass','tglass',b=.0060,r=.014,wall=.002,off=.0042,dome=.003,inner=3,rim='tglass')]
    vis=dict(a=0,z=.1640,n=3.1,seg=36); face=panel(S,w=.1160,h=.0320,t=.0092,m='tglass',gap=0,b=.0040,off=.0036,dome=.0036,inner=7,uv=True,**vis)
    # chin guard with a grille, cheek guards that reach round to the ears
    H+=[plate(S,[(-.058,.1090),(.058,.1090),(.070,.0840),(.046,.0560),(-.046,.0560),(-.070,.0840)],.0100,'tpanel','tedge',b=.0036,dome=.002),plate(S,[(-.032,.0985),(.032,.0985),(.027,.0740),(-.027,.0740)],.0030,'tgap','tgunedge',off=.0110,r=.005,b=.0012,wall=.002)]
    H+=[box((.0040,.0045,.0200),(x,.1415,.0862),'tgunedge',.0010,(-.06,0,0),seg=1) for x in(-.0190,-.0095,0,.0095,.0190)]
    H+=two(S,[(.074,.1130),(.106,.1160),(.156,.1310),(.192,.1190),(.180,.0860),(.120,.0640),(.078,.0640),(.084,.0850)],.0085,'tred','tedge',b=.0034,dome=.002)+two(S,[(.112,.1010),(.160,.1110),(.156,.0940),(.116,.0800)],.0022,'tdark','tdedge',off=.0088,r=.005,b=.0010,wall=.002)
    # crown: two shells either side of a raised crest; brow lights
    H+=two(S,[(.026,.2200),(.108,.2180),(.150,.2280),(.128,.2520),(.070,.2660),(.026,.2690)],.0070,'tpanel','tedge',b=.0030,dome=.002)+two(S,[(.066,.2145),(.112,.2125),(.110,.2170),(.066,.2190)],.0030,'tglow',r=.0015,b=.0010,wall=.002,inner=1,rim='tgun')
    def on(q,o): c,k=math.cos(q),math.sin(q); return Vector((0,-.010+c*(.1285+o),.165+k*(.1325+o)))
    for q0,q1,w in ((40,80,.0125),(83,116,.0145),(119,156,.0125)): qs=[math.radians(q0+(q1-q0)*i/6) for i in range(7)]; H.append(sweep([on(q,.0040) for q in qs],[w*.72]+[w]*5+[w*.72],[.0055]+[.0125]*5+[.0055],'twhite',sub=2,n=14,sq=2.6))
    # the back: two plates, a flared guard over the neck, vents, a lamp
    H+=two(S,[(.014,.2050),(.078,.2050),(.098,.1700),(.086,.1300),(.050,.1120),(.014,.1120)],.0080,'tpanel','tedge',c=PI,b=.0032,dome=.0025)+[plate(S,[(-.082,.1040),(.082,.1040),(.092,.0700),(.050,.0500),(-.050,.0500),(-.092,.0700)],.0110,'tdark','tdedge',c=PI,b=.0036)]+[plate(S,[(-.034,.0930+i*-.012),(.034,.0930+i*-.012),(.031,.0868+i*-.012),(-.031,.0868+i*-.012)],.0020,'tgap',c=PI,off=.0112,r=.002,b=.0008,wall=.001,inner=1) for i in range(3)]+[box((.012,.005,.0045),(0,-.1450,.1790),'tglow',.0012,seg=2)]
    # ears: a six-sided housing, stepped discs, a light in the middle
    for s in(-1,1): x=s*.1080; H+=[cyl(.0420,.0170,(x,-.006,.158),'tblack','X',.0035,n=8,edge='tbedge') if 0 else lathe([(0,.0095),(.0330,.0095),(.0385,.0050),(.0405,-.0070)] if s>0 else [(.0405,.0070),(.0385,-.0050),(.0330,-.0095),(0,-.0095)],(x,-.006,.158),'tblack','X',8),lathe([(0,.0030),(.0235,.0030),(.0265,0),(.0265,-.012)] if s>0 else [(.0265,.012),(.0265,0),(.0235,-.0030),(0,-.0030)],(x+s*.0125,-.006,.158),'twhite','X',24),lathe([(0,.0030),(.0125,.0030),(.0150,.0005),(.0150,-.01)] if s>0 else [(.0150,.01),(.0150,-.0005),(.0125,-.0030),(0,-.0030)],(x+s*.0158,-.006,.158),'tgun','X',16),cyl(.0078,.003,(x+s*.0192,-.006,.158),'tglow','X',.0008,n=14)]
    H+=[bellows(-.030,.058,(.044,.045),(.047,.049),5,d=.0055),lathe([(.042,-.004),(.0530,-.004),(.0550,0),(.0530,.004),(.042,.004)],(0,.004,.047),'tgun','Z',26,closed=True)]
    H+=[tube((s*.030,.036,-.026),(s*.036,.046,.052),.0052,.0052,'tgun',8,0) for s in(-1,1)]
    b=join('DHeadB',H); b.data.materials
    # antenna, from the left ear: stands on its own foot so that it can swing
    A=[cyl(.0095,.016,(0,0,.002),'tgun','Z',.002,n=16),cyl(.0062,.012,(0,-.001,.014),'trub','Z',.0015,n=12),tube((0,-.001,.018),(0,-.016,.088),.0030,.0018,'tsteel',10,0),lathe([(.0036,-.004),(.0052,-.003),(.0052,.003),(.0036,.004)],(0,-.0085,.052),'twhite','Z',12),ball(.0066,(0,-.0168,.0925),'tglow',(1,1,1.15),12)]
    ant=join('DAnt',A); q=copyof(ant); q.location=(-.118,-.012,.186); apply(q,True); join('DHead',[copyof(b),q]); f=join('DFace',[face])
    # what the eyes look like when nobody is home (bodies in pieces)
    join('DEyes',[panel(S,s*.34,.1650,.019,.0085,.0030,'redglow',None,2.6,gap=0,b=.0015,off=.0118,skew=s*.35,seg=16) for s in(-1,1)])
def chest():
    F=Surf([(-.045,.084,.062,0,1.15),(.004,.091,.069,0,1.18),(.030,.100,.076,0,1.18),(.070,.108,.080,.001,1.2),(.130,.128,.092,.003,1.25),(.200,.146,.102,.005,1.28),(.270,.148,.100,.004,1.28),(.325,.122,.086,0,1.2),(.352,.092,.072,-.003,1.1),(.374,.058,.050,-.004,1.)])
    A=Surf([(.066,.114,.084,.001,1.2),(.110,.136,.099,.004,1.25),(.165,.158,.1135,.007,1.3),(.225,.1705,.1220,.009,1.32),(.285,.1650,.1150,.006,1.3),(.325,.1400,.0980,.001,1.22),(.352,.104,.0790,-.003,1.12),(.368,.074,.0620,-.004,1.)])
    P=[cords(F,26,.0052,22.,8),lathe([(.050,-.006),(.066,-.006),(.070,-.001),(.066,.006),(.052,.007)],(0,-.004,.372),'tgun','Z',26,closed=True)]
    # the target: a dish set into the breast, plates cut to fit round it
    y,z0,k=.1230,.2270,.80; ang=lambda r,ds: [(r*math.cos(math.radians(d)),z0+r*math.sin(math.radians(d))) for d in ds]
    P+=[lathe([(q*k,h) for q,h in L],(0,y,z0),m,'Y',n,closed=c,ids=i) for L,m,n,c,i in(([(.0860,-.030),(.0860,.002),(.0825,.0065),(.0765,.0070),(.0735,.0030)],'tblack',34,True,None),([(.0745,.0010),(.0730,.0062),(.0700,.0075),(.0560,.0085),(.0535,.0070),(.0530,.0010)],'twhite',34,True,None),([(.0530,-.002),(.0530,.0030),(.0310,.0045),(.0310,-.002)],['tred','tgap'],34,True,[1,0,1,1]),([(.0310,-.002),(.0310,.0070),(.0285,.0095),(.0240,.0098),(.0215,.0075),(.0215,-.002)],'twhite',28,True,None),([(0,.0100),(.0120,.0094),(.0195,.0066),(.0215,.0040),(.0215,-.002)][::-1],'tglow',22,False,None))]
    for i in range(8): a=i*PI/4+PI/8; P.append(cyl(.0024,.002,(math.cos(a)*.0797*k,y+.0074,z0+math.sin(a)*.0797*k),'tsteel','Y',0,n=6))
    # breast plates, the plate over the breastbone, ribs, flanks
    P+=two(A,ang(.0755,(64,44,24,4,-16,-36,-54))+[(.058,.1560),(.108,.1500),(.112,.1500),(.150,.1640),(.130,.2100),(.136,.2540),(.100,.3140),(.040,.3170)],.0130,'tpanel','tedge',b=.0042,r=.007,wall=.016,dome=.0010,inner=3)+two(A,[(.1560,.1680),(.180,.1840),(.198,.2240),(.186,.2820),(.140,.3090),(.1080,.3130),(.1440,.2540),(.1380,.2110)],.0105,'tred','tedge',b=.0040,r=.007,wall=.014)
    P+=[plate(A,[(-.0290,.3350),(.0290,.3350),(.0290,.3080),(.0140,.3010),(-.0140,.3010),(-.0290,.3080)],.0100,'twhite','twedge',b=.0026,r=.005,wall=.012)]
    P+=two(A,[(.152,.2860),(.178,.2720),(.176,.2600),(.150,.2740)],.0026,'twhite',None,off=.0098,r=.003,b=.0010,wall=.003,inner=1)
    P+=two(A,[(.060,.1450),(.106,.1400),(.160,.1590),(.166,.1300),(.120,.1020),(.066,.1060)],.0085,'tdark','tdedge',b=.0032,r=.008,wall=.012)+two(A,[(.070,.0970),(.118,.0930),(.140,.1050),(.134,.0800),(.074,.0720)],.0070,'tred','tedge',b=.0028,r=.007,wall=.012)
    P+=[plate(A,[(-.0500,.1460),(.0500,.1460),(.0560,.1120),(.0340,.0860),(-.0340,.0860),(-.0560,.1120)],.0110,'tred','tedge',b=.0036,r=.008,wall=.014,ridge=.0040)]+[plate(A,[(-.0190,.1250),(.0190,.1250),(.0120,.1130),(-.0120,.1130)],.0024,'taccent',None,off=.0140,r=.003,b=.0010,wall=.004,inner=1)]
    for h,m,e,w in((.0600,'tgun','tgunedge',.060),(.0270,'tgun','tgunedge',.055),(-.0040,'tgun','tgunedge',.046)): P+=two(F,[(.0035,h+.0115),(w,h+.0160),(w-.004,h-.0080),(.0035,h-.0160)],.0100,m,e,b=.0030,r=.006,wall=.007,dome=.002)
    P+=two(A,[(-.046,.2560),(.040,.2560),(.050,.2000),(.034,.1360),(-.020,.1240),(-.046,.1700)],.0070,'tdark','tdedge',c=PI/2,b=.0030,r=.010,wall=.014)
    P+=[plate(A,[(s*-.026,.2300-i*.022),(s*.026,.2300-i*.022),(s*.026,.2215-i*.022),(s*-.026,.2215-i*.022)],.0014,'tgap',c=s*PI/2,off=.0072,r=.003,b=.0006,wall=.001,inner=1) for s in(-1,1) for i in range(3)]
    # neck guard, the slopes of the shoulders
    G=lathe([(.0560,-.004),(.0860,-.022),(.0930,-.016),(.0800,.0150),(.0740,.0200),(.0680,.0170),(.0580,.004)],(0,-.004,.3660),['tred','tedge','tgap'],'Z',30,closed=True,ids=[0,1,0,1,1,2,2]); G.data.transform(Matrix.Diagonal((1,.93,1,1)))
    for v in G.data.vertices: v.co.z-=max(0,v.co.y)/.085*.011-max(0,-v.co.y)/.085*.004
    P.append(norm_(G,40))
    P+=two(A,[(-.052,.3280),(.056,.3280),(.044,.3500),(-.040,.3500)],.0120,'tpanel','tedge',c=PI/2,b=.0036,r=.007,wall=.014)
    P+=[ball(.0500,(s*.176,0,.315),'tgun',(1,1,1),16) for s in(-1,1)]+[torus(.050,.0085,(s*.148,0,.311),'trub','X',20,6,(1,1,1)) for s in(-1,1)]
    # the back: shoulder blades, small of the back, a spine
    P+=two(A,[(.018,.3260),(.118,.3180),(.176,.2820),(.182,.2160),(.134,.1500),(.060,.1240),(.018,.1240)],.0090,'tred','tedge',c=PI,b=.0036,r=.012,wall=.014)+two(A,[(.022,.1130),(.090,.1180),(.120,.0980),(.086,.0740),(.022,.0720)],.0070,'tdark','tdedge',c=PI,b=.0030,r=.008,wall=.012)+[box((.036,.016,.022),(0,-.0800-.004*i,-.018+i*.031),'tgun',.004,seg=2,edge='tgunedge') for i in range(4)]
    # the pack: a housing with a lit spine, two tanks under shrouds, nozzles that burn, a fin on either side
    P+=[box((.180,.046,.176),(0,-.1290,.2150),'tblack',.016,edge='tbedge',seg=2),prof([(-.176,.118),(-.166,.330),(-.150,.338),(-.120,.330),(-.120,.118),(-.140,.108)],.050,'tpanel',.006,edge='tedge',seg=2),box((.012,.005,.110),(0,-.1772,.2300),'tglow',.0016,seg=2),box((.030,.005,.014),(0,-.1772,.1500),'tgap',.0014,seg=1)]
    for s in(-1,1):
        x,yy=s*.0600,-.1480; T=Surf([(.128,.0300,.0300,yy),(.140,.0345,.0345,yy),(.290,.0345,.0345,yy),(.306,.0300,.0300,yy)])
        P+=[lathe([(0,-.082),(.0270,-.082),(.0318,-.074),(.0330,-.060),(.0330,.060),(.0300,.074),(.0200,.083),(0,.086)],(x,yy,.2180),['tgun','tgunedge'],'Z',18,ids=[1,1,0,0,0,1,1])]
        for o in(plate(T,[(-.040,.2960),(.046,.2960),(.052,.2460),(-.046,.2460)],.0050,'tred','tedge',c=PI-s*.45,b=.0022,r=.006,wall=.004),plate(T,[(-.046,.2360),(.052,.2360),(.044,.1700),(.0,.1560),(-.040,.1700)],.0050,'tred','tedge',c=PI-s*.45,b=.0022,r=.006,wall=.004),plate(T,[(-.012,.2820),(.012,.2820),(.012,.2600),(-.012,.2600)],.0016,'twhite',None,c=PI-s*.45,off=.0048,r=.002,b=.0006,wall=.002,inner=1)): o.data.transform(Tr(x,0,0)); P.append(o)
        P+=[lathe([(.0140,.012),(.0195,.010),(.0200,.002),(.0275,-.024),(.0250,-.026),(.0165,-.004),(.0120,.004)],(x,yy,.1300),['tsteel','tgap'],'Z',16,closed=True,ids=[0,0,0,0,1,1,0]),cyl(.0140,.004,(x,yy,.1275),'tglow','Z',0,n=12),cyl(.0085,.012,(x,yy,.3060),'tsteel','Z',0,n=10),tube((s*.030,-.150,.305),(s*.052,-.150,.314),.0052,.0052,'trub',8,0)]
        w=prof([(-.236,.236),(-.222,.300),(-.176,.312),(-.130,.270),(-.130,.196),(-.176,.182)],.010,'tdark',.0028,edge='tdedge',seg=2); w.data.transform(Matrix.Translation((s*.098,.030,.0))@Matrix.Rotation(s*.42,4,'Z')@Matrix.Translation((0,.030,0))); P.append(w)
    return join('DChest',P)
def Tr(x,y,z): return Matrix.Translation((x,y,z))
def pelvis():
    S=Surf([(-.104,.044,.046,0,1.1),(-.086,.068,.062,0,1.12),(-.050,.099,.084,0,1.18),(-.010,.112,.089,0,1.2),(.030,.113,.087,0,1.2),(.062,.107,.081,0,1.2),(.078,.100,.076,0,1.2)])
    A=Surf([(-.100,.052,.052,0,1.1),(-.080,.078,.070,0,1.12),(-.050,.108,.092,0,1.18),(-.010,.121,.097,0,1.22),(.026,.122,.095,0,1.22)])
    p=[shell(S,'tgun',nz=7,na=26),bellows(.070,.125,(.097,.074),(.095,.072),2,d=.006,n=28,sq=1.2)]
    B=Surf([(.022,.121,.0945,0,1.22),(.028,.125,.0985,0,1.22),(.054,.123,.0965,0,1.22),(.060,.118,.0920,0,1.22)]); p.append(shell(B,'tblack',nz=3,na=30,gz=(.041,),gw=.0030,gd=.002))
    p+=[box((.050,.014,.038),(0,.1000,.041),'twhite',.005,edge='twedge',seg=2),box((.032,.006,.020),(0,.1075,.041),'tgun',.002,seg=1),box((.020,.003,.0060),(0,.1112,.041),'tglow',.001,seg=1)]
    p+=[plate(A,[(-.034,.0140),(.034,.0140),(.048,-.0160),(.020,-.0900),(-.020,-.0900),(-.048,-.0160)],.0110,'tred','tedge',b=.0036,r=.008,wall=.010,ridge=.004)]+two(A,[(.052,.0140),(.112,.0160),(.140,-.0060),(.104,-.0340),(.062,-.0240)],.0090,'tpanel','tedge',b=.0032,r=.008,wall=.010)
    p+=two(A,[(.012,.0140),(.096,.0160),(.112,-.0260),(.074,-.0660),(.014,-.0560)],.0100,'tpanel','tedge',c=PI,b=.0034,r=.012,wall=.010,dome=.004)+[plate(A,[(-.009,.0140),(.009,.0140),(.007,-.0520),(-.007,-.0520)],.0070,'tgun','tgunedge',c=PI,r=.003,b=.0016,wall=.008,inner=1)]
    p+=[box((.030,.044,.046),(s*.1300,-.026,.034),'tblack',.007,edge='tbedge',seg=2) for s in(-1,1)]+[box((.008,.026,.010),(s*.1440,-.026,.044),'taccent',.002,seg=1) for s in(-1,1)]+[cyl(.0100,.052,(-.1200+i*.0,.052-i*.024,.034),'tgun','Z',.003,n=10) for i in range(2)]
    p+=[ball(.0560,(s*.093,0,-.032),'trub',(1,1,1),16) for s in(-1,1)]; return join('DPelvis',p)
def guard(R0,R1,lim,m,rim,k=6,n=22,t0=0.): # part of a ball over the shoulder, seen along the axis that points out and up. lim(a): how far down it reaches on that side
    vs,fs,mi=[],[],[]; ax=Matrix.Rotation(.34,3,'Y')@Vector((-1,0,0)); u=Vector((0,1,0)); w=ax.cross(u)
    for R,o in((R0,1),(R1,0)):
        for i in range(k+1):
            for j in range(n): a=j*2*PI/n; t=t0+(lim(a)-t0)*(i/k)**.9; q=R*(1-(.004/R if o and i in(k,0 if t0 else -1) else 0)); d=ax*math.cos(t)+(w*math.cos(a)+u*math.sin(a))*math.sin(t); vs.append(d*q)
    q=(k+1)*n; lay=lambda i,j: i*n+j%n
    for i in range(k):
        for j in range(n): fs+=[(lay(i,j),lay(i,j+1),lay(i+1,j+1),lay(i+1,j)),(q+lay(i,j),q+lay(i+1,j),q+lay(i+1,j+1),q+lay(i,j+1))]; mi+=[2 if i==k-1 else 0,1]
    for e in (k,)+((0,) if t0 else ()):
        for j in range(n): f=(lay(e,j),lay(e,j+1),q+lay(e,j+1),q+lay(e,j)); fs.append(f if e else f[::-1]); mi.append(2)
    g=mesh('guard',vs,fs,[m,'tgap',rim],mi); bm=bmesh.new(); bm.from_mesh(g.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(g.data); bm.free(); return norm_(g,44)
def uarm():
    F=Surf([(-.270,.0290,.0310,0,1.),(-.245,.0350,.0370,0,1.05),(-.190,.0395,.0430,.002,1.1),(-.130,.0405,.0440,.002,1.1),(-.070,.0370,.0400,0,1.),(-.020,.0340,.0360,0,1.)])
    A=Surf([(-.258,.0400,.0420,0,1.1),(-.235,.0455,.0480,0,1.12),(-.180,.0500,.0535,.002,1.15),(-.125,.0500,.0535,.002,1.15),(-.080,.0460,.0490,0,1.1)])
    P=[cords(F,12,.0048,16.,5),ring(F,-.1230,-.1020,.0080,'twhite')]
    P+=[plate(A,[(-.046,-.1320),(.046,-.1320),(.056,-.1660),(.044,-.2300),(.018,-.2500),(-.018,-.2500),(-.044,-.2300),(-.056,-.1660)],.0080,'tred','tedge',c=-PI/2,b=.0032,r=.010,wall=.012,dome=.002),plate(A,[(-.020,-.1500),(.020,-.1500),(.016,-.2000),(0,-.2120),(-.016,-.2000)],.0024,'tdark','tdedge',c=-PI/2,off=.0092,r=.005,b=.0010,wall=.003)]
    P+=bolts(A,[(-.034,-.1660),(.034,-.1660)],.0028,c=-PI/2,off=.0096)+[plate(A,[(-.034,-.1340),(.034,-.1340),(.036,-.1800),(.020,-.2260),(-.020,-.2260),(-.036,-.1800)],.0060,'tdark','tdedge',c=PI/2,b=.0026,r=.009,wall=.010)]
    # shoulder: a lower skirt, a cap over it with a white hem, a round badge
    P+=[guard(.0745,.0690,lambda a:1.80-.46*max(0,-math.cos(a))-.10*max(0,math.cos(a)),'tdark','tdedge',4,20,.80),guard(.0835,.0745,lambda a:1.28-.22*max(0,-math.cos(a))+.06*max(0,math.cos(a)),'tred','tedge',6,22)]
    rot=Matrix.Rotation(.34,4,'Y'); D=[lathe([(.0320,.012),(.0320,-.0035),(.0296,-.0060),(.0235,-.0065),(.0220,-.0045)],(-.0815,0,0),'twhite','X',26),lathe([(.0220,.006),(.0220,-.0030),(.0110,-.0042),(0,-.0044)],(-.0815,0,0),['tpanel','tgun'],'X',22,ids=[0,0,1]),cyl(.0044,.003,(-.0863,0,0),'tgap','X',.0006,n=6)]
    for o in D: apply(o,True); o.data.transform(rot)
    P+=D+hinge(.0345,.0365,(0,0,-.28)); return join('DUarm',P)
def farm():
    F=Surf([(-.240,.0270,.0280,0,1.),(-.200,.0320,.0335,0,1.05),(-.120,.0400,.0425,.001,1.1),(-.060,.0410,.0440,.002,1.1),(-.026,.0330,.0360,.002,1.)])
    A=Surf([(-.2260,.0360,.0370,0,1.08),(-.1950,.0420,.0435,0,1.12),(-.1400,.0510,.0545,.001,1.16),(-.0900,.0555,.0600,.002,1.18),(-.0550,.0520,.0570,.003,1.12),(-.0200,.0440,.0500,.002,1.05),(.0260,.0400,.0460,0,1.)])
    P=[cords(F,11,.0045,-16.,5),tube((0,0,-.040),(0,0,.006),.0290,.0250,'trub',16,0),ring(A,-.2180,-.2030,.0010,'twhite')]
    P+=[plate(A,[(-.052,-.0500),(.052,-.0500),(.068,-.0850),(.062,-.1400),(.046,-.1950),(-.046,-.1950),(-.062,-.1400),(-.068,-.0850)],.0080,'tred','tedge',c=-PI/2,b=.0034,r=.009,wall=.013),plate(A,[(-.040,-.0560),(.040,-.0560),(.050,-.0900),(.040,-.1500),(.024,-.1900),(-.024,-.1900),(-.040,-.1500),(-.050,-.0900)],.0070,'tdark','tdedge',c=PI/2,b=.0030,r=.009,wall=.013)]
    P+=[plate(A,[(-.030,.0220),(.030,.0220),(.036,-.0100),(.030,-.0440),(.012,-.0720),(-.012,-.0720),(-.030,-.0440),(-.036,-.0100)],.0110,'tpanel','tedge',c=PI,b=.0036,r=.008,wall=.006,ridge=.005)] # the elbow
    P+=[plate(A,[(-.0240,-.0820),(.0240,-.0820),(.0240,-.1560),(-.0240,-.1560)],.0060,'tblack','tbedge',c=-PI/2,off=.0070,r=.008,b=.0028,wall=.004),plate(A,[(-.0175,-.0900),(.0175,-.0900),(.0175,-.1300),(-.0175,-.1300)],.0014,'tglass',None,c=-PI/2,off=.0128,r=.004,b=.0008,wall=.001,inner=1)]
    P+=[plate(A,[(x-w,z+.0018),(x+w,z+.0018),(x+w,z-.0018),(x-w,z-.0018)],.0008,'tglow',None,c=-PI/2,off=.0144,r=.0008,b=.0004,wall=.001,inner=1,step=1) for x,z,w in((0,-.0980,.0110),(-.004,-.1060,.0070),(0,-.1140,.0110),(-.006,-.1220,.0050))]+[plate(A,[(-.0120,-.1390),(.0120,-.1390),(.0120,-.1480),(-.0120,-.1480)],.0024,'taccent',None,c=-PI/2,off=.0128,r=.002,b=.0008,wall=.002,inner=1)]
    P+=[tube((.018*s+.004,.030,-.214),(.016*s+.004,.024,-.256),.0034,.0034,'tsteel',8,0) for s in(-1,1)]+[bellows(-.262,-.222,(.0235,.0245),(.0290,.0300),3,d=.0035,n=18)]; return join('DFarmB',P)
def thigh():
    F=Surf([(-.4100,.0400,.0430,0,1.),(-.3700,.0460,.0500,0,1.05),(-.2800,.0530,.0590,.001,1.1),(-.1600,.0620,.0700,.002,1.12),(-.0700,.0640,.0720,.001,1.1),(-.0200,.0560,.0620,0,1.),(.0150,.0480,.0530,0,1.)])
    A=Surf([(-.4000,.0500,.0550,0,1.08),(-.3600,.0560,.0630,.001,1.12),(-.2800,.0640,.0730,.002,1.15),(-.1700,.0745,.0860,.004,1.18),(-.0900,.0770,.0885,.003,1.15),(-.0350,.0720,.0820,0,1.1)])
    P=[cords(F,16,.0060,14.,7)]
    P+=[plate(A,[(-.064,-.0660),(.052,-.0900),(.072,-.1400),(.067,-.2050),(.012,-.2360),(-.066,-.1960),(-.076,-.1300)],.0105,'tpanel','tedge',c=-.12,b=.0042,r=.009,wall=.017,ridge=.0050,inner=3),plate(A,[(-.063,-.2090),(.012,-.2490),(.064,-.2190),(.040,-.3300),(-.034,-.3300)],.0085,'tred','tedge',c=-.12,b=.0038,r=.009,wall=.015,ridge=.0055),plate(A,[(.024,-.1060),(.052,-.1220),(.052,-.1330),(.024,-.1170)],.0022,'twhite',None,c=-.12,off=.0130,r=.003,b=.0008,wall=.004,inner=1),plate(A,[(-.036,-.3420),(.040,-.3420),(.034,-.3820),(-.030,-.3820)],.0070,'tdark','tdedge',c=-.06,b=.0028,r=.007,wall=.012)]
    P+=[plate(A,[(-.036,-.0500),(.038,-.0500),(.048,-.1100),(.036,-.2300),(.018,-.3160),(-.018,-.3160),(-.036,-.2300),(-.044,-.1100)],.0085,'tdark','tdedge',c=-PI/2-.10,b=.0034,r=.010,wall=.015)]+[plate(A,[(-.0085,z+.017),(.0085,z+.017),(.0085,z-.017),(-.0085,z-.017)],.0020,'twhite',None,c=-PI/2-.10,off=.0085,r=.003,b=.0008,wall=.003,inner=1) for z in(-.150,-.196)]+[plate(A,[(-.0085,-.2330),(.0085,-.2330),(.0085,-.2430),(-.0085,-.2430)],.0020,'taccent',None,c=-PI/2-.10,off=.0085,r=.002,b=.0008,wall=.003,inner=1)]
    P+=[plate(A,[(-.052,-.0900),(.052,-.0900),(.066,-.1400),(.060,-.2000),(0,-.2220),(-.060,-.2000),(-.066,-.1400)],.0090,'tred','tedge',c=PI,b=.0038,r=.010,wall=.015,dome=.003),plate(A,[(-.057,-.2130),(0,-.2340),(.057,-.2130),(.046,-.2700),(.020,-.3260),(-.020,-.3260),(-.046,-.2700)],.0070,'tdark','tdedge',c=PI,b=.0030,r=.009,wall=.013)]
    P+=[lathe([(.0370,.014),(.0370,-.004),(.0335,-.0075),(.0250,-.0080),(.0230,-.0055),(.0110,-.0060),(0,-.0062)],(-.0730,0,-.0260),['tgun','tsteel'],'X',22,ids=[0,0,0,0,1,1]),cyl(.0050,.003,(-.0798,0,-.0260),'tgap','X',.0006,n=6)]
    P+=[tube((0,0,-.40),(0,0,-.42),.036,.034,'trub',18,0)]+hinge(.0450,.0470,(0,0,-.42)); return join('DThigh',P)
def shin():
    F=Surf([(-.3800,.0310,.0330,-.002,1.),(-.3200,.0360,.0390,-.004,1.05),(-.2300,.0420,.0490,-.008,1.1),(-.1400,.0470,.0560,-.012,1.1),(-.0700,.0440,.0510,-.006,1.05),(-.0300,.0360,.0390,-.002,1.)])
    A=Surf([(-.3620,.0400,.0430,-.001,1.08),(-.3200,.0440,.0480,-.002,1.1),(-.2500,.0510,.0580,-.007,1.14),(-.1700,.0590,.0710,-.014,1.16),(-.1200,.0605,.0730,-.014,1.16),(-.0700,.0540,.0620,-.006,1.1),(-.0480,.0480,.0530,-.002,1.05)])
    P=[cords(F,13,.0050,-14.,6),tube((0,0,-.046),(0,0,.004),.0340,.0300,'trub',18,0),ring(A,-.2920,-.2700,.0010,'twhite')]
    # shin guard with an edge down the middle, a second one below, the calf in two plates
    P+=[plate(A,[(-.046,-.0760),(.046,-.0760),(.061,-.1200),(.059,-.1580),(0,-.1880),(-.059,-.1580),(-.061,-.1200)],.0095,'tpanel','tedge',b=.0040,r=.008,wall=.015,ridge=.0090,inner=3),plate(A,[(-.057,-.1710),(0,-.2010),(.057,-.1710),(.052,-.2100),(.030,-.2620),(-.030,-.2620),(-.052,-.2100)],.0075,'tred','tedge',b=.0034,r=.008,wall=.013,ridge=.0080),plate(A,[(-.034,-.2990),(.034,-.2990),(.030,-.3420),(.014,-.3560),(-.014,-.3560),(-.030,-.3420)],.0080,'tdark','tdedge',b=.0030,r=.007,wall=.012,ridge=.004)]
    P+=[plate(A,[(-.046,-.0760),(.046,-.0760),(.062,-.1260),(.050,-.1900),(.018,-.2380),(-.018,-.2380),(-.050,-.1900),(-.062,-.1260)],.0085,'tpanel','tedge',c=PI,b=.0038,r=.012,wall=.014,dome=.005,inner=3),plate(A,[(-.012,-.1060),(.012,-.1060),(.009,-.1860),(-.009,-.1860)],.0022,'tdark','tdedge',c=PI,off=.0128,r=.004,b=.0010,wall=.004,inner=1)]
    K=Surf([(-.0980,.0340,.0310,.032,1.2),(-.0600,.0440,.0420,.028,1.25),(-.0100,.0480,.0480,.024,1.25),(.0300,.0430,.0440,.024,1.2),(.0560,.0300,.0330,.023,1.1)]); P+=[plate(K,[(-.034,.0460),(.034,.0460),(.052,.0100),(.044,-.0480),(.018,-.0880),(-.018,-.0880),(-.044,-.0480),(-.052,.0100)],.0090,'tblack','tbedge',b=.0038,r=.010,wall=.012,inner=1),plate(K,[(-.024,.0340),(.024,.0340),(.036,.0080),(.028,-.0360),(.010,-.0600),(-.010,-.0600),(-.028,-.0360),(-.036,.0080)],.0075,'tred','tedge',off=.0080,b=.0030,r=.007,wall=.004,ridge=.006),plate(K,[(-.012,-.0680),(.012,-.0680),(.006,-.0780),(-.006,-.0780)],.0030,'taccent',None,off=.0085,r=.002,b=.0010,wall=.003,inner=1)]
    P+=[bellows(-.408,-.366,(.0320,.0340),(.0350,.0375),3,d=.0045,n=20),tube((0,-.036,-.330),(0,-.050,-.402),.0052,.0052,'tsteel',10,0),tube((0,-.040,-.255),(0,-.042,-.352),.0095,.0095,'tgun',12,.001)]+two(A,[(-.026,-.2990),(.024,-.2990),(.026,-.3300),(.012,-.3560),(-.012,-.3560),(-.028,-.3300)],.0075,'tblack','tbedge',c=PI/2,b=.0030,r=.007,wall=.012)+bolts(A,[(0,-.3180)],.0040,c=-PI/2,off=.0078); return join('DShinB',P)
def foot(): # turns about the ankle, which is its origin; the ground is .078 below
    G=-.0780; P=[]
    side=[(-.062,G+.012,.006),(-.060,G+.034,.006),(.020,G+.030,.02),(.110,G+.030,.02),(.166,G+.036,.012),(.172,G+.022,.012),(.150,G+.006,.02),(.095,G,.03),(-.045,G,.012)]
    o=prof(side,.098,'twhite',.004,edge='twedge',raw=False,seg=2,res=3)
    for v in o.data.vertices: k=min(max((v.co.y-.10)/.075,0),1); b=min(max((-.02-v.co.y)/.045,0),1); v.co.x*=(1.04-.34*k*k-.12*b)*(1+.06*(v.co.y>.03 and v.co.y<.12))
    P.append(norm_(o)); P+=[box((.088,.010,.005),(0,y,G+.0005),'trub',.001,seg=1) for y in(-.040,-.018,.028,.050,.072,.094)]
    # upper: a boot in one skin along the foot
    L=[((0,-.060,G+.052),(.030,.022)),((0,-.050,G+.060),(.0400,.033)),((0,-.020,G+.068),(.0440,.040)),((0,.020,G+.064),(.0450,.036)),((0,.060,G+.055),(.0465,.027)),((0,.100,G+.050),(.0465,.0235)),((0,.135,G+.047),(.0390,.0205)),((0,.158,G+.044),(.0240,.0150)),((0,.164,G+.043),(.0080,.0060))]
    P.append(norm_(loft([(c,r,X,Z) for c,r in L],'tblack',26,3,1.25),50))
    P.append(norm_(loft([((0,.098,G+.0490),(.0485,.0250),X,Z),((0,.102,G+.0490),(.0500,.0262),X,Z),((0,.135,G+.0465),(.0430,.0235),X,Z),((0,.160,G+.0435),(.0270,.0175),X,Z),((0,.1685,G+.0420),(.0080,.0070),X,Z)],'tred',26,3,1.25),50))
    P+=[loft([((0,-.004,z),r,X,Y) for z,r in((-.030,(.0425,.046)),(-.012,(.0420,.0445)),(-.002,(.0400,.0425)),(.004,(.0365,.039)))],'tblack',24,2,1.1),lathe([(.0385,-.005),(.0440,-.004),(.0455,.001),(.0430,.006),(.0375,.006)],(0,-.004,-.002),'tgun','Z',26,closed=True),ball(.0300,(0,0,0),'trub',(1,1,1),16)]
    P+=[loft([((0,.030+i*.024,G+.0905-i*.0135),(.0475-.0002*i,.0),X,Z) for i in range(1)],'tgap',4,1)] if 0 else []
    for y,z,r in((.034,G+.088,-.42),(.060,G+.0775,-.36)): P.append(box((.070,.017,.009),(0,y,z),'tgun',.003,(r,0,0),seg=2,edge='tgunedge'))
    P+=[box((.014,.019,.0110),(-.026,.034,G+.0890),'taccent',.002,(-.42,0,0),seg=1),box((.044,.016,.034),(0,-.0650,G+.052),'tdark',.005,edge='tdedge',seg=2),box((.022,.005,.0070),(0,-.0740,G+.058),'tglow',.0015,seg=1)]+[lathe([(.0150,.008),(.0150,-.0035),(.0120,-.0055),(0,-.0060)],(-.0420,-.006,G+.066),['tgun','tsteel'],'X',18,ids=[0,0,1])]
    # a cuff over the ankle, plates along the sides; the whole boot a little sturdier than the foot in it
    B=Surf([(-.040,.0480,.0530,-.004,1.1),(-.012,.0470,.0510,-.004,1.1),(.014,.0430,.0460,-.004,1.05)]); P+=[plate(B,[(-.040,.0100),(.040,.0100),(.046,-.0200),(.020,-.0360),(-.020,-.0360),(-.046,-.0200)],.0070,'tred','tedge',b=.0028,r=.008,wall=.008,inner=1),plate(B,[(-.034,.0120),(.034,.0120),(.038,-.0300),(-.038,-.0300)],.0070,'tdark','tdedge',c=PI,b=.0028,r=.008,wall=.008,inner=1)]
    o=join('DFoot',P)
    for v in o.data.vertices: v.co.x*=1.10; v.co.y=v.co.y*1.05
    return o
def shade(o,rays=32,reach=.16):
    if os.environ.get('QUICK'): return # how much sky each corner sees: baked into the model as _AO
    me=o.data; T=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices for p in me.polygons]); D=[]; ga=PI*(3-5**.5)
    for i in range(rays): z=1-(i+.5)/rays; r=(1-z*z)**.5; D.append((math.cos(i*ga)*r,math.sin(i*ga)*r,z))
    a=me.attributes.new('_AO','FLOAT','POINT')
    for v in me.vertices:
        n=v.normal; t=n.orthogonal().normalized(); b=n.cross(t); s=0; w=0; p=v.co+n*.0012
        for x,y,z in D:
            k=z*.7+.3; w+=k; h=T.ray_cast(p,t*x+b*y+n*z,reach); s+=k*(1 if h[0] is None else min(1,(h[3]/reach))**.7)
        a.data[v.index].value=.25+.75*s/w
def build():
    paint(); before=set(bpy.data.objects); head(); chest(); pelvis(); uarm(); farm(); thigh(); shin(); foot(); bothand.small()
    D=bpy.data.objects; F=copyof(D['DFoot']); F.location=(0,0,-.385); apply(F,True); join('DShin',[copyof(D['DShinB']),F]); H=bothand.posed(copyof(D['DHand']),bothand.FIST); H.location=(0,0,-.250); apply(H,True); join('DFarm',[copyof(D['DFarmB']),H])
    for o in [o for o in bpy.data.objects if o not in before and o.type=='MESH']: apply(o); shade(o)
