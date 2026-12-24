# The robot: every player and every training dummy. Built as separate joints; limbs hang down -Z from their joint, front is +Y, limbs are the LEFT one (outside is -X), the game mirrors them.
# Whole parts (DHead, DFarm, DShin ...) are what can be cut to pieces; the ...B parts leave out the piece that moves on its own (antenna, hand, foot).
from kit import *
import bothand
from mathutils.bvhtree import BVHTree
X,Y,Z=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
def paint():
    if 'tpanel' in M: return
    mat('tpanel',(186,22,20),.46); mat('tedge',(255,120,104),.34); mat('tgap',(9,9,12),.8); mat('tsteel',(120,128,142),.30,.9); mat('tgun',(52,56,66),.40,.75); mat('tgunedge',(126,134,150),.30,.85); mat('twedge',(255,255,255),.4); mat('tbedge',(74,74,86),.38,.3); mat('trub',(17,17,21),.88); mat('tglass',(5,6,9),.06,.1); mat('taccent',(255,122,20),.40); mat('tdedge',(120,40,42),.5)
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

def head():
    S=Surf([(.046,.060,.066,.004,1.1),(.058,.074,.086,.012,1.12),(.082,.090,.108,.012,1.14),(.115,.104,.121,.006,1.1),(.160,.1135,.1290,-.002,1.05),(.205,.1105,.1265,-.007,1.),(.245,.0940,.1090,-.011,1.),(.274,.0680,.0800,-.013,1.),(.290,.0400,.0480,-.014,1.),(.2965,.0170,.0210,-.014,1.),(.2985,.0030,.0040,-.014,1.)])
    H=[shell(S,'tred',nz=18,na=30,gz=(.212,),ga=((PI,.05,.212),(.62,.046,.112),(-.62,.046,.112)),gw=.0034)]
    # jaw guard, visor frame, visor
    H+=[panel(S,0,.0850,.052,.0215,.0075,'tpanel','tedge',3.4,taper=.16),panel(S,0,.0815,.022,.0075,.0045,'tgap','tgunedge',5,off=.0060,gap=0,b=.0014)]+[box((.0032,.004,.0100),(x,.1325,.0815),'tgunedge',.0008,(-.10,0,0),seg=1) for x in(-.0135,-.0045,.0045,.0135)]
    vis=dict(a=0,z=.1640,n=3.1,seg=36); H+=[panel(S,w=.1290,h=.0440,t=.0070,m='tblack',edge='tbedge',b=.0050,**vis),panel(S,w=.1190,h=.0350,t=.0062,m='tglass',gap=0,b=.0085,off=.0036,dome=.0042,inner=3,**vis)]
    face=panel(S,w=.1130,h=.0300,t=.0085,m='tglass',gap=0,b=.0040,off=.0036,dome=.0036,inner=7,uv=True,**vis)
    # brow, cheeks, crest, the back of the head
    H+=[panel(S,s*.52,.2230,.034,.0125,.0050,'tpanel','tedge',3.2,skew=s*-.35) for s in(-1,1)]+[panel(S,s*1.02,.0950,.020,.0200,.0050,'tdark','tdedge',3,skew=s*.3) for s in(-1,1)]
    def on(q,o): c,k=math.cos(q),math.sin(q); return Vector((0,-.010+c*(.1265+o),.165+k*(.1325+o)))
    for q0,q1 in ((50,82),(85,117),(120,152)): qs=[math.radians(q0+(q1-q0)*i/6) for i in range(7)]; H.append(sweep([on(q,.0030) for q in qs],[.0105]+[.0135]*5+[.0105],[.0050]+[.0088]*5+[.0050],'twhite',sub=2,n=14,sq=2.2))
    H+=[panel(S,PI+s*.42,.150,.026,.030,.0072,'tpanel','tedge',3.2,dome=.0030,inner=3) for s in(-1,1)]+vent((0,-.1075,.0930),.042,.024,3,(-.55,0,PI))+[box((.012,.005,.0042),(0,-.1330,.1790),'tglow',.0012,seg=2)]
    # ears: stepped discs with a light in the middle
    for s in(-1,1): x=s*.1090; H+=[lathe([(0,.010),(.030,.010),(.0345,.006),(.0365,-.006)] if s>0 else [(.0365,.006),(.0345,-.006),(.030,-.010),(0,-.010)],(x,-.006,.158),'tblack','X',24),lathe([(0,.0030),(.0215,.0030),(.0245,0),(.0245,-.012)] if s>0 else [(.0245,.012),(.0245,0),(.0215,-.0030),(0,-.0030)],(x+s*.0125,-.006,.158),'twhite','X',22),lathe([(0,.0030),(.0105,.0030),(.0125,.0005),(.0125,-.01)] if s>0 else [(.0125,.01),(.0125,-.0005),(.0105,-.0030),(0,-.0030)],(x+s*.0158,-.006,.158),'tgun','X',14),cyl(.0062,.003,(x+s*.0192,-.006,.158),'tglow','X',.0008,n=14)]
    H+=[bellows(-.030,.062,(.046,.047),(.050,.051),4,d=.006),lathe([(.044,-.004),(.0545,-.004),(.0565,0),(.0545,.004),(.044,.004)],(0,0,.050),'tgun','Z',26,closed=True)]
    b=join('DHeadB',H); b.data.materials
    # antenna, from the left ear: stands on its own foot so that it can swing
    A=[cyl(.0095,.016,(0,0,.002),'tgun','Z',.002,n=16),cyl(.0062,.012,(0,-.001,.014),'trub','Z',.0015,n=12),tube((0,-.001,.018),(0,-.016,.088),.0030,.0018,'tsteel',10,0),lathe([(.0036,-.004),(.0052,-.003),(.0052,.003),(.0036,.004)],(0,-.0085,.052),'twhite','Z',12),ball(.0066,(0,-.0168,.0925),'tglow',(1,1,1.15),12)]
    ant=join('DAnt',A); q=copyof(ant); q.location=(-.118,-.012,.186); apply(q,True); join('DHead',[copyof(b),q]); f=join('DFace',[face])
    # what the eyes look like when nobody is home (bodies in pieces)
    join('DEyes',[panel(S,s*.34,.1650,.019,.0085,.0030,'redglow',None,2.6,gap=0,b=.0015,off=.0108,skew=s*.35,seg=16) for s in(-1,1)])
def chest():
    S=Surf([(.060,.108,.082,0,1.2),(.085,.121,.090,.001,1.25),(.130,.146,.103,.004,1.3),(.185,.163,.1125,.006,1.3),(.235,.169,.1140,.006,1.3),(.285,.162,.1070,.003,1.28),(.325,.138,.0920,-.001,1.2),(.352,.100,.0740,-.004,1.1),(.368,.070,.0600,-.004,1.),(.374,.058,.0500,-.004,1.)])
    P=[shell(S,'tred',nz=12,na=30,gz=(.108,),ga=((PI/2,.108,.30),(-PI/2,.108,.30)),gw=.0034),bellows(-.040,.075,(.100,.076),(.106,.080),4,d=.0075,n=26,sq=1.2),lathe([(.050,-.006),(.066,-.006),(.070,-.001),(.066,.006),(.052,.007)],(0,-.004,.372),'tgun','Z',28,closed=True)]
    # belly plates over the rubber
    P+=[box((.062,.012,.026),(0,.0845,.052),'tgun',.004,(-.10,0,0),seg=2,edge='tgunedge'),box((.050,.012,.024),(0,.0800,.018),'tgun',.004,(-.05,0,0),seg=2,edge='tgunedge')]
    # breast plates, collar bones, ribs
    P+=[panel(S,s*.80,.2550,.054,.050,.0085,'tpanel','tedge',3.4,taper=.16,skew=s*-.12,b=.0032) for s in(-1,1)]+[panel(S,s*.52,.3270,.040,.0125,.0060,'tdark','tdedge',3,skew=s*-.6) for s in(-1,1)]+[panel(S,s*1.02,.1480,.040,.0130,.0050,'tdark','tdedge',3.2,skew=s*.5) for s in(-1,1)]+[panel(S,s*1.0,.1180,.033,.0065,.0036,'twhite','twedge',3.2,skew=s*.5,gap=.0015) for s in(-1,1)]
    # the target: a dish set into the breast
    y=.1165; P+=[lathe([(.0835,-.016),(.0835,.001),(.0805,.0045),(.0760,.0055),(.0735,.0030)],(0,y,.215),'tblack','Y',34,closed=True),lathe([(.0745,.0010),(.0730,.0062),(.0700,.0075),(.0560,.0085),(.0535,.0070),(.0530,.0010)],(0,y,.215),'twhite','Y',34,closed=True),lathe([(.0530,-.002),(.0530,.0030),(.0310,.0045),(.0310,-.002)],(0,y,.215),['tred','tgap'],'Y',34,closed=True,ids=[1,0,1,1]),lathe([(.0310,-.002),(.0310,.0070),(.0285,.0095),(.0240,.0098),(.0215,.0075),(.0215,-.002)],(0,y,.215),'twhite','Y',28,closed=True),lathe([(0,.0100),(.0120,.0094),(.0195,.0066),(.0215,.0040),(.0215,-.002)][::-1],(0,y,.215),'tglow','Y',24)]
    for i in range(8): a=i*PI/4+PI/8; P.append(cyl(.0024,.002,(math.cos(a)*.0788,y+.0058,.215+math.sin(a)*.0788),'tsteel','Y',0,n=6))
    # shoulder sockets
    P+=[ball(.0500,(s*.176,0,.315),'tgun',(1,1,1),16) for s in(-1,1)]+[torus(.050,.0085,(s*.146,0,.311),'trub','X',20,6,(1,1,1)) for s in(-1,1)]
    # the pack: a spine, two tanks with nozzles that burn
    P+=[box((.196,.050,.190),(0,-.1230,.2130),'tblack',.017,edge='tbedge',seg=2),box((.052,.020,.165),(0,-.1480,.2150),'tpanel',.007,edge='tedge',seg=2),box((.010,.004,.085),(0,-.1592,.2280),'tglow',.0015,seg=2),box((.026,.0042,.012),(0,-.1590,.1610),'tgap',.0012,seg=1)]
    for s in(-1,1):
        x,yy=s*.0600,-.1480; P+=[lathe([(0,-.082),(.0270,-.082),(.0318,-.074),(.0330,-.060),(.0330,.060),(.0300,.074),(.0200,.083),(0,.086)],(x,yy,.2180),['tred','tdark'],'Z',18,ids=[1,1,0,0,0,0,0])]+[lathe([(.0320,-.006),(.0348,-.005),(.0348,.005),(.0320,.006)],(x,yy,z),m,'Z',18,closed=True) for z,m in((.2620,'twhite'),(.1720,'tgun'))]
        P+=[lathe([(.0140,.012),(.0185,.010),(.0190,.002),(.0255,-.022),(.0235,-.024),(.0160,-.004),(.0120,.004)],(x,yy,.1300),['tsteel','tgap'],'Z',16,closed=True,ids=[0,0,0,0,1,1,0]),cyl(.0135,.004,(x,yy,.1275),'tglow','Z',0,n=12),cyl(.0085,.012,(x,yy,.3060),'tsteel','Z',0,n=10),panel(Surf([(.18,.0330,.0330,yy),(.26,.0330,.0330,yy)]),PI,.2180,.013,.020,.0030,'tpanel','tedge',3,gap=.0015) ]
        P[-1].data.transform(Tr(x,0,0)); P+=[tube((s*.030,-.150,.305),(s*.052,-.150,.314),.0052,.0052,'trub',10,0)]
    P+=vent((0,-.1500,.1130),.060,.020,2,(PI,0,0)); return join('DChest',P)
def Tr(x,y,z): return Matrix.Translation((x,y,z))
def pelvis():
    S=Surf([(-.108,.050,.052,0,1.1),(-.090,.076,.070,0,1.15),(-.050,.108,.092,0,1.2),(-.010,.120,.096,0,1.22),(.030,.121,.093,0,1.22),(.062,.113,.086,0,1.2),(.078,.104,.080,0,1.2)])
    p=[shell(S,'tgun',nz=7,na=28),bellows(.070,.125,(.100,.077),(.097,.074),2,d=.006,n=28,sq=1.2)]
    B=Surf([(.022,.124,.0965,0,1.22),(.028,.128,.1000,0,1.22),(.052,.127,.0990,0,1.22),(.058,.122,.0950,0,1.22)]); p.append(shell(B,'tblack',nz=3,na=28,gz=(.040,),gw=.0030,gd=.002))
    p+=[box((.056,.012,.036),(0,.1010,.040),'twhite',.004,edge='twedge',seg=2),box((.036,.006,.018),(0,.1070,.040),'tgun',.002,seg=1),box((.022,.003,.0055),(0,.1106,.040),'tglow',.001,seg=1)]
    p+=[panel(S,0,-.040,.044,.040,.0080,'tred','tedge',3.,taper=.42,b=.003),panel(S,PI,-.036,.052,.038,.0070,'tpanel','tedge',3.,taper=.35,b=.003)]+[panel(S,s*.95,-.008,.030,.0200,.0055,'tdark','tdedge',3.) for s in(-1,1)]+[box((.030,.026,.042),(s*.1230,-.028,.036),'tdark',.006,edge='tdedge',seg=2) for s in(-1,1)]
    p+=[ball(.0600,(s*.093,0,-.032),'trub',(1,1,1),18) for s in(-1,1)]; return join('DPelvis',p)
def uarm():
    S=Surf([(-.262,.0345,.0370,0,1.1),(-.245,.0410,.0430,0,1.12),(-.200,.0455,.0475,0,1.15),(-.130,.0480,.0505,0,1.15),(-.075,.0450,.0480,0,1.1),(-.052,.0380,.0400,0,1.),(-.045,.0310,.0330,0,1.)])
    P=[shell(S,'tred',nz=8,na=22,gz=(-.108,-.142),gw=.0028),bellows(-.052,-.010,(.034,.035),(.036,.037),2,d=.005,n=18)]
    W=Surf([(-.1385,.0492,.0517,0,1.15),(-.1360,.0510,.0535,0,1.15),(-.1140,.0505,.0530,0,1.13),(-.1115,.0485,.0510,0,1.13)]); P.append(shell(W,'twhite',nz=1,na=22))
    P+=[panel(S,-PI/2,-.1980,.024,.034,.0055,'tpanel','tedge',3.,taper=.1),panel(S,.25,-.1980,.016,.026,.0040,'tdark','tdedge',3.)]
    # shoulder guard: a dome round the outside, open below
    n,k=22,7; vs,fs,mi=[],[],[]; R0,R1=.0735,.0665; ax=Matrix.Rotation(.34,3,'Y')@Vector((-1,0,0)); u=Vector((0,1,0)); w=ax.cross(u)
    lim=lambda a: 1.62-.42*max(0,-math.cos(a))+.10*max(0,math.cos(a)) # further over the top than below
    for R,o in((R0,1),(R1,0)):
        for i in range(k+1):
            for j in range(n): a=j*2*PI/n; t=lim(a)*(i/k)**.9; rr=R*(1-(.004/R if o and i==k else 0)); d=ax*math.cos(t)+(w*math.cos(a)+u*math.sin(a))*math.sin(t); vs.append(d*rr*(1.0+(.10*math.sin(t)**8 if 0 else 0)))
    q=(k+1)*n; lay=lambda i,j: i*n+j%n
    for i in range(k):
        for j in range(n): fs+=[(lay(i,j),lay(i,j+1),lay(i+1,j+1),lay(i+1,j)),(q+lay(i,j),q+lay(i+1,j),q+lay(i+1,j+1),q+lay(i,j+1))]; mi+=[2 if i==k-1 else 0,1]
    for j in range(n): fs.append((lay(k,j),lay(k,j+1),q+lay(k,j+1),q+lay(k,j))); mi.append(2)
    g=mesh('guard',vs,fs,['tred','tgap','tedge'],mi); bm=bmesh.new(); bm.from_mesh(g.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bm.to_mesh(g.data); bm.free(); P.append(norm_(g,44))
    rot=Matrix.Rotation(.34,4,'Y').inverted() if (Matrix.Rotation(.34,3,'Y')@Vector((-1,0,0))).z<0 and False else Matrix.Rotation(.34,4,'Y'); D=[lathe([(.0290,.012),(.0290,-.0035),(.0268,-.0060),(.0215,-.0065),(.0200,-.0045)],(-.0742,0,0),'twhite','X',26),lathe([(.0200,.006),(.0200,-.0030),(.0100,-.0042),(0,-.0044)],(-.0742,0,0),['tpanel','tgun'],'X',22,ids=[0,0,1]),cyl(.0040,.003,(-.0790,0,0),'tgap','X',.0006,n=6)]
    for o in D: apply(o,True); o.data.transform(rot)
    P+=D; P+=[tube((0,0,-.262),(0,0,-.28),.028,.028,'trub',16,0)]+hinge(.0345,.0365,(0,0,-.28)); return join('DUarm',P)
def farm():
    S=Surf([(-.2360,.0300,.0310,0,1.05),(-.2280,.0345,.0355,0,1.1),(-.1900,.0400,.0415,0,1.15),(-.1200,.0465,.0490,0,1.18),(-.0700,.0480,.0510,0,1.15),(-.0420,.0430,.0465,.002,1.1),(-.0340,.0360,.0390,.002,1.)])
    P=[shell(S,'tred',nz=9,na=22,gz=(-.066,-.186),ga=((PI/2,-.186,-.066),(-PI/2-.95,-.186,-.066)),gw=.0028),tube((0,0,-.040),(0,0,.006),.0290,.0250,'trub',18,0)]
    W=Surf([(-.2160,.0385,.0400,0,1.1),(-.2135,.0408,.0423,0,1.1),(-.1930,.0428,.0445,0,1.13),(-.1905,.0405,.0420,0,1.13)]); P.append(shell(W,'twhite',nz=1,na=22))
    # wrist computer on the outside, a guard behind the elbow, two pistons
    P+=[panel(S,-PI/2,-.1270,.0230,.0400,.0080,'tblack','tbedge',3.6,b=.003),panel(S,-PI/2,-.1200,.0155,.0220,.0020,'tglass',None,3.6,off=.0078,gap=0,b=.0015)]+[panel(S,-PI/2+d,-.1200+e,.0085*f,.0016,.0008,'tglow',None,4,off=.0097,gap=0,b=.0005,seg=12) for d,e,f in((0,.010,1),(-.06,.003,.7),(0,-.004,1),(-.09,-.011,.5))]+[panel(S,-PI/2,-.1580,.0110,.0040,.0025,'taccent',None,3,off=.0076,gap=0,b=.0012,seg=16)]
    P+=[panel(S,PI,-.0860,.0230,.0380,.0065,'tpanel','tedge',3.,taper=.15),panel(S,.15,-.1300,.0170,.0400,.0045,'tdark','tdedge',3.)]+[tube((.018*s+.004,.030,-.224),(.016*s+.004,.024,-.256),.0032,.0032,'tsteel',10,0) for s in(-1,1)]
    P+=[bellows(-.262,-.226,(.0235,.0245),(.0290,.0300),3,d=.0035,n=18)]; return join('DFarmB',P)
def thigh():
    S=Surf([(-.4050,.0440,.0480,0,1.1),(-.3900,.0510,.0555,0,1.12),(-.3300,.0565,.0620,0,1.15),(-.2300,.0665,.0735,0,1.18),(-.1300,.0740,.0820,0,1.18),(-.0650,.0760,.0850,0,1.15),(-.0300,.0690,.0780,0,1.1),(-.0060,.0560,.0640,0,1.)])
    P=[shell(S,'tred',nz=10,na=24,gz=(-.082,-.352),ga=((PI/2,-.352,-.082),(PI,-.352,-.082)),gw=.0032),bellows(-.030,.022,(.052,.056),(.050,.054),2,d=.006,n=22)]
    P+=[panel(S,.10,-.2050,.0330,.0880,.0065,'tpanel','tedge',3.4,taper=.16,b=.003),panel(S,-PI/2,-.2100,.0190,.0980,.0055,'tdark','tdedge',3.4,taper=.12),panel(S,-PI/2,-.1500,.0080,.0190,.0024,'twhite',None,3.4,off=.0052,gap=0,b=.001),panel(S,-PI/2,-.2000,.0080,.0190,.0024,'twhite',None,3.4,off=.0052,gap=0,b=.001)]
    P+=[lathe([(.0330,.010),(.0330,-.004),(.0300,-.0070),(.0225,-.0075),(.0205,-.0055),(.0100,-.0060),(0,-.0062)],(-.0730,0,-.0320),['tgun','tsteel'],'X',24,ids=[0,0,0,0,1,1]),cyl(.0045,.003,(-.0796,0,-.0320),'tgap','X',.0006,n=6)]
    P+=[tube((0,0,-.40),(0,0,-.42),.038,.036,'trub',18,0)]+hinge(.0460,.0470,(0,0,-.42)); return join('DThigh',P)
def shin():
    S=Surf([(-.3700,.0360,.0385,-.002,1.05),(-.3600,.0415,.0440,-.002,1.1),(-.3100,.0440,.0475,-.003,1.12),(-.2300,.0500,.0560,-.007,1.15),(-.1400,.0555,.0640,-.010,1.15),(-.0800,.0545,.0630,-.007,1.12),(-.0520,.0475,.0540,-.003,1.1),(-.0420,.0390,.0440,-.002,1.)])
    P=[shell(S,'tred',nz=10,na=24,gz=(-.078,-.318),ga=((PI/2,-.318,-.078),),gw=.0030),tube((0,0,-.046),(0,0,.004),.0340,.0300,'trub',18,0)]
    W=Surf([(-.2560,.0505,.0555,-.006,1.13),(-.2535,.0528,.0578,-.006,1.13),(-.2280,.0545,.0605,-.007,1.15),(-.2255,.0520,.0580,-.007,1.15)]); P.append(shell(W,'twhite',nz=1,na=24))
    # knee cap: covers the joint, stands off the shin
    K=Surf([(-.0900,.0360,.0330,.030,1.2),(-.0600,.0440,.0420,.026,1.25),(-.0100,.0480,.0470,.022,1.25),(.0300,.0420,.0430,.022,1.2),(.0460,.0300,.0330,.022,1.1)]); P+=[panel(K,0,-.0180,.0400,.0540,.0080,'tblack','tbedge',3.,b=.004,gap=0,seg=30),panel(K,0,-.0100,.0290,.0330,.0060,'tred','tedge',3.,off=.0074,gap=0,b=.0028),panel(K,0,-.0600,.0140,.0045,.0030,'taccent',None,3.,off=.0074,gap=0,b=.0012,seg=16)]
    P+=[panel(S,.0,-.1620,.0260,.0480,.0060,'tpanel','tedge',3.2,taper=.2),panel(S,PI,-.1400,.0290,.0480,.0070,'tdark','tdedge',2.8,b=.003),panel(S,-PI/2,-.1500,.0150,.0400,.0045,'tpanel','tedge',3.2),panel(S,0,-.2900,.0190,.0200,.0045,'tdark','tdedge',3.)]
    P+=[bellows(-.408,-.356,(.0320,.0340),(.0360,.0385),3,d=.0045,n=20)]+[tube((s*.0,-.038,-.330),(s*.0,-.050,-.402),.0050,.0050,'tsteel',12,0) for s in(1,)]+[tube((0,-.036,-.318),(0,-.043,-.362),.0085,.0085,'tgun',12,.001)]; return join('DShinB',P)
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
    return join('DFoot',P)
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
