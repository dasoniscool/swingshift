# The magic staff. Every rune turns it into a different one, so each is a model of its own: shaft along +Y, the hand holds the origin, the head sits around Y .60.
# What moves (rings, claws, crystals, cubes) is a child of its own; vmstaff.js and avatar.js turn it.
from kit import *
import numpy as np
HY=.60 # the middle of every head
rnd=np.random.RandomState(7)
def cr(P,sub): # a smooth line through the points
    P=np.array(P,float); n=len(P); out=[]
    for i in range(n-1):
        a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,n-1)]
        for k in range(sub): t=k/sub; out.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    out.append(P[-1]); return np.array(out)
def vine(path,r,m,n=8,sub=4,flat=1.,wob=0.,ids=None,seed=0): # a round, tapering thing along a line. flat<1 squeezes it sideways
    L=cr(path,sub); k=len(L); r=np.interp(np.linspace(0,1,k),np.linspace(0,1,len(r)),r) if isinstance(r,(list,tuple)) else np.full(k,float(r)); T=np.gradient(L,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-12; u=np.cross(T[0],[.31,.2,.93]); u/=np.linalg.norm(u); vs=[]; fs=[]; mi=[]
    for i in range(k):
        u=u-T[i]*(u@T[i]); u/=np.linalg.norm(u)+1e-12; w=np.cross(T[i],u)
        for j in range(n): a=j*2*PI/n; q=r[i]*(1+wob*noise.noise(Vector((i*.55+seed,j*1.7,seed*3.1)))); vs.append(tuple(L[i]+u*math.cos(a)*q+w*math.sin(a)*q*flat))
    for i in range(k-1):
        for j in range(n): fs.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)); mi.append(ids(i/(k-1),j) if ids else 0)
    fs+=[tuple(range(n))[::-1],tuple(range((k-1)*n,k*n))]; mi+=[0,0]; o=mesh('vine',vs,fs,m,mi)
    for p in o.data.polygons: p.use_smooth=True
    return o
def helix(y0,y1,r,turns,ph=0,n=14,out=None): # round the shaft; r: number or r(t)
    R=r if callable(r) else (lambda t:r); return [(math.cos(ph+turns*2*PI*t)*R(t),y0+(y1-y0)*t,math.sin(ph+turns*2*PI*t)*R(t)) for t in np.linspace(0,1,n)]
def skin(ys,sec,m,mid=None,angle=30,cap=True): # sec(y,i) -> outline [(x,z)]; mid(i,j) -> material
    vs=[];fs=[];mi=[]; S=[sec(y,i) for i,y in enumerate(ys)]; n=len(S[0])
    for y,s in zip(ys,S): vs+=[(p[0],y,p[1]) for p in s]
    for i in range(len(ys)-1):
        for j in range(n): fs.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)); mi.append(mid(i,j) if mid else 0)
    if cap: fs+=[tuple(range(n))[::-1],tuple(range((len(ys)-1)*n,len(ys)*n))]; mi+=[0,0]
    o=mesh('skin',vs,fs,m,mi)
    for p in o.data.polygons: p.use_smooth=True
    sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(angle)); mods(o); return o
def ring(R,r,m,loc=(0,HY,0),axis='Y',n=48,k=8,rot=None):
    o=torus(R,r,(0,0,0),m,axis,n,k)
    if rot: o.rotation_euler=rot; apply(o)
    o.location=loc; apply(o,True); return o
def star5(R,r,d,m,loc=(0,0,0),ax='Z'): # a solid five-pointed star with a ridge along every arm
    P=[(math.sin(i*PI/5)*(R if i%2==0 else r),math.cos(i*PI/5)*(R if i%2==0 else r)) for i in range(10)]; vs=[(x,y,0) for x,y in P]+[(0,0,d),(0,0,-d)]; fs=[(i,(i+1)%10,10) for i in range(10)]+[((i+1)%10,i,11) for i in range(10)]
    if ax=='Y': vs=[(x,z,y) for x,y,z in vs]
    o=mesh('star',[(x+loc[0],y+loc[1],z+loc[2]) for x,y,z in vs],fs,m); return o
def part(name,objs,at,parent): return join(name,objs,at,parent)

def body(name,objs,parent,k=1.34): # the shaft of every staff is made a third thicker, the head keeps its size
    o=join(name,objs,(0,0,0),parent)
    for v in o.data.vertices: y=v.co.y; t=min(max((.455-y)/.10,0),1); f=1+(k-1)*t*t*(3-2*t); v.co.x*=f; v.co.z*=f
    return o
def arcane(): # the staff before you draw anything: pale silver that grew like a plant and closed round a light
    g=empty('StaffArcane'); G=[]
    G.append(lathe([(.0012,-.700),(.0050,-.665),(.0085,-.610),(.0105,-.560),(.0100,-.420),(.0108,-.250),(.0122,-.120),(.0128,-.02),(.0126,.08),(.0112,.20),(.0120,.32),(.0155,.40),(.0175,.440),(.0120,.468),(.0020,.480)],(0,0,0),'stsilver','Y',20))
    for i in range(2): # the wraps
        G.append(vine(helix(-.585,-.135,lambda t:.0125+.0010*math.sin(t*PI),3.2,i*PI,30),[.0008,.0040,.0052,.0052,.0040,.0008],'stpearl',7,3,.8)); G.append(vine(helix(.085,.420,lambda t:.0135+.0030*t,2.4,i*PI+.6,24),[.0008,.0040,.0050,.0052,.0044,.0022],'stpearl',7,3,.8))
    for i in range(3): # little curls that let go of the shaft
        a=i*2.1+.4; y=-.10-i*.155; c,s=math.cos(a),math.sin(a); G.append(vine([(c*.010,y-.055,s*.010),(c*.017,y-.02,s*.017),(c*.030,y+.012,s*.030),(c*.042,y+.014,s*.042),(c*.043,y-.002,s*.043),(c*.034,y-.004,s*.034)],[.0050,.0044,.0034,.0024,.0016,.0005],'stpearl',7,4))
    for i in range(4): # four arms wind round the light and meet above it
        a=i*PI/2; P=[]
        for t in np.linspace(0,1,13): y=.405+.315*t; b=math.sin(min(t*1.12,1)*PI)**.85; r=.012+.066*b*(1-.12*t); q=a+t*2.35; P.append((math.cos(q)*r,y,math.sin(q)*r))
        G.append(vine(P,[.0118,.0128,.0118,.0104,.0086,.0066,.0042],'stsilver',10,4,.70,.10,None,i))
        q=a+.35; P=[(math.cos(q+t*1.5)*(.014+.105*t**.8*(1-.35*t*t)),.430+.125*t-.03*t**3,math.sin(q+t*1.5)*(.014+.105*t**.8*(1-.35*t*t))) for t in np.linspace(0,1,8)]; e=P[-1]; c=math.cos(q+1.9); s=math.sin(q+1.9); P+=[(e[0]*.96+c*.010,e[1]-.013,e[2]*.96+s*.010),(e[0]*.86,e[1]-.016,e[2]*.86),(e[0]*.84,e[1]-.004,e[2]*.84)]
        G.append(vine(P,[.0092,.0084,.0070,.0054,.0038,.0026,.0010],'stpearl',8,4))
    for i in range(3): # the tip: three tongues round a drop of light
        a=i*2*PI/3; P=[(math.cos(a+t*1.7)*(.004+.021*math.sin(t*PI)**.8),.700+.098*t,math.sin(a+t*1.7)*(.004+.021*math.sin(t*PI)**.8)) for t in np.linspace(0,1,8)]; G.append(vine(P,[.0062,.0062,.0050,.0034,.0006],'stsilver',7,4))
    body('ArcBody',G,g); part('ArcOrb',[ball(.0430,(0,HY-.022,0),'storb',(1,1.06,1),28)],(0,HY-.022,0),g); part('ArcDrop',[ball(.0115,(0,.748,0),'storb',(1,1.25,1),16)],(0,.748,0),g)

def starfall(): # midnight enamel and gold: an armillary with a star caught in it
    g=empty('StaffStar'); G=[]; gd,ge,nt='stgold','stgoldedge','stnight'
    G.append(lathe([(.0100,-.560),(.0108,-.40),(.0118,-.17),(.0126,-.05),(.0126,.07),(.0112,.20),(.0106,.34),(.0110,.40)],(0,0,0),nt,'Y',24))
    for y,r,w in((-.555,.0145,.020),(-.390,.0135,.012),(-.150,.0150,.016),(.105,.0150,.016),(.300,.0132,.012),(.402,.0170,.022)): G.append(lathe([(r*.80,y-w/2),(r*.96,y-w/2),(r,y-w*.34),(r*.90,y-w*.18),(r*.90,y+w*.18),(r,y+w*.34),(r*.96,y+w/2),(r*.80,y+w/2)],(0,0,0),gd,'Y',28,.0006,ge))
    for i in range(2): G.append(vine(helix(-.385,-.155,.0118,1.6,i*PI,18),.0016,ge,6,3)); G.append(vine(helix(.110,.398,.0112,2.2,i*PI,22),.0016,ge,6,3)); G.append(vine(helix(-.550,-.395,.0108,1.0,i*PI,12),.0014,ge,6,3))
    for i in range(16): # stars set into the enamel
        a=i*2.4; y=[-.52,-.49,-.46,-.43,-.36,-.32,-.28,-.24,-.20,.13,.165,.20,.235,.27,.325,.36][i]; o=star5(.0048,.0020,.0016,'glow_ststar'); o.rotation_euler=(0,-a+PI/2,0); o.location=(math.cos(a)*.0118,y,math.sin(a)*.0118); apply(o,True); G.append(o)
    G.append(lathe([(.0005,-.690),(.0030,-.665),(.0095,-.600),(.0125,-.580),(.0110,-.560),(.0005,-.558)],(0,0,0),gd,'Y',5,.0007,ge)) # a five-sided spike
    G.append(lathe([(.0120,.405),(.0200,.425),(.0225,.440),(.0150,.448),(.0060,.462),(.0045,.480),(.0060,.492),(.0008,.500)],(0,0,0),gd,'Y',30,.0005,ge))
    for s in(-1,1): # two horns carry the outer ring
        G.append(vine([(s*.012,.428,0),(s*.042,.436,0),(s*.078,.470,0),(s*.099,.525,0),(s*.1035,.585,0),(s*.100,.600,0)],[.0090,.0100,.0088,.0072,.0056,.0044],gd,9,4,.7)); G.append(vine([(s*.060,.450,0),(s*.092,.446,0),(s*.112,.462,0),(s*.108,.484,0),(s*.096,.480,0)],[.0072,.0064,.0048,.0032,.0008],ge,7,4,.8)); G.append(ball(.0070,(s*.1010,HY,0),ge,(1,1,1),14))
        for q in(-1,1): G.append(vine([(s*.010,.436,q*.006),(s*.030,.462,q*.020),(s*.036,.486,q*.016),(s*.028,.496,q*.010)],[.0052,.0046,.0032,.0008],ge,7,4))
    body('StarBody',G,g)
    def band(R,w,t,m,e,n=64): return lathe([(R-t,-w/2),(R+t,-w/2),(R+t,w/2),(R-t,w/2)],(0,HY,0),m,'Y',n,.0005,e,closed=True)
    # three rings, one in the other, each on its own axis
    r1=[band(.0945,.0112,.0022,gd,ge)]; 
    for i in range(24): a=i*PI/12; r1.append(box((.0012,.0060 if i%2 else .0092,.0028),(math.cos(a)*.0968,HY,math.sin(a)*.0968),ge,0,(0,-a,0)))
    for i in range(4): a=i*PI/2+PI/4; o=star5(.0085,.0036,.0030,'glow_ststar'); o.rotation_euler=(0,-a+PI/2,0); o.location=(math.cos(a)*.0975,HY,math.sin(a)*.0975); apply(o,True); r1.append(o)
    part('StarRing1',r1,(0,HY,0),g)
    r2=[band(.0800,.0078,.0019,nt,ge)]+[ball(.0046,(math.cos(a)*.080,HY,math.sin(a)*.080),ge,(1,1,1),12) for a in(0,PI)]; 
    for i in range(12): a=i*PI/6+.26; r2.append(ball(.0019,(math.cos(a)*.0818,HY,math.sin(a)*.0818),'glow_ststar',(1,1,1),8))
    part('StarRing2',r2,(0,HY,0),g)
    part('StarRing3',[band(.0665,.0062,.0017,gd,ge,56)]+[ball(.0040,(math.cos(a)*.0665,HY,math.sin(a)*.0665),ge,(1,1,1),12) for a in(0,PI)],(0,HY,0),g)
    s=star5(.0520,.0215,.0170,'ststarcore',(0,HY,0)); part('StarCore',[s],(0,HY,0),g)
    m=[star5(.0105,.0044,.0038,'glow_ststar',(.122,HY,0))]; part('StarMoon',m,(0,HY,0),g)

def aegis(): # red-brown wood, a black claw, a teal eye, and the ring that becomes the barrier
    g=empty('StaffCircle'); G=[]
    def sec(y,i): return [((.0118+.0016*math.sin(y*9)+.0020*noise.noise(Vector((math.cos(j*PI/9)*1.1,y*16,math.sin(j*PI/9)*1.1)))+.0011*math.sin(j*PI/9*5+y*34))*math.cos(j*PI/9),(.0118+.0016*math.sin(y*9)+.0020*noise.noise(Vector((math.cos(j*PI/9)*1.1,y*16,math.sin(j*PI/9)*1.1)))+.0011*math.sin(j*PI/9*5+y*34))*math.sin(j*PI/9)) for j in range(18)]
    G.append(skin(list(np.linspace(-.60,.42,110)),sec,['stwood','stwood2'],lambda i,j:1 if j%4==(1 if noise.noise(Vector((j*.9,i*.05,3)))>0 else 2) else 0,60))
    for k in range(2): G.append(vine(helix(-.10,.075,.0132,7.5,k*PI,66),.0026,'sthide' if k==0 else 'sthide2',6,2,.75)) # leather where the hand goes
    for y,r,w in((-.112,.0168,.014),(.088,.0168,.014),(-.42,.0160,.018),(.250,.0155,.012)): G.append(lathe([(r*.7,y-w/2),(r*.95,y-w/2),(r*1.06,y),(r*.95,y+w/2),(r*.7,y+w/2)],(0,0,0),'stiron','Y',26,.0006,'stironedge')); [G.append(ball(.0024,(math.cos(a)*r*1.03,y,math.sin(a)*r*1.03),'stironedge',(1,1,1),8)) for a in np.arange(6)*PI/3]
    G.append(lathe([(.0004,-.700),(.0060,-.672),(.0105,-.645),(.0150,-.618),(.0165,-.600),(.0165,-.585),(.0120,-.578)],(0,0,0),'stiron','Y',8,.0008,'stironedge'))
    for i in range(3): a=i*2*PI/3; c,s=math.cos(a),math.sin(a); G.append(vine([(c*.012,-.560,s*.012),(c*.024,-.585,s*.024),(c*.030,-.615,s*.030),(c*.024,-.650,s*.024)],[.0050,.0054,.0040,.0005],'stiron',7,4,.7))
    # the wrist the claw grows from: knotted roots
    G.append(lathe([(.0120,.385),(.0165,.405),(.0225,.440),(.0245,.468),(.0205,.492),(.0100,.505),(.0005,.508)],(0,0,0),'stiron','Y',18,0))
    for i in range(6): a=i*PI/3+.3; G.append(vine([(math.cos(a+t*1.3)*(.0125+.0115*t),.330+.150*t,math.sin(a+t*1.3)*(.0125+.0115*t)) for t in np.linspace(0,1,6)],[.0008,.0048,.0062,.0058,.0046],'stiron',7,3,.9,.12,None,i))
    body('CircleBody',G,g)
    for i in range(5): # talons: knuckle, bone, nail. Each opens from its root
        a=i*2*PI/5; c,s=math.cos(a),math.sin(a); f=lambda r,y:(c*r,y,s*r); T=[]
        T.append(vine([f(.017,.462),f(.040,.476),f(.062,.506),f(.0735,.548),f(.0745,.590)],[.0112,.0122,.0112,.0100,.0082],'stiron',9,4,.85,.10,None,i)); T.append(ball(.0134,f(.0610,.505),'stiron',(1,1,1),12)); T.append(ball(.0114,f(.0745,.590),'stiron',(1,1,1),12))
        T.append(vine([f(.0745,.586),f(.0700,.622),f(.0560,.655),f(.0370,.674),f(.0230,.676)],[.0092,.0086,.0068,.0042,.0003],'stironedge',8,4,.7)); T.append(vine([f(.0640,.500),f(.0800,.498),f(.0920,.516)],[.0074,.0056,.0004],'stironedge',7,4,.7))
        part('CircleClaw%d'%i,T,f(.022,.462),g)
    part('CircleOrb',[ball(.0465,(0,.575,0),'stteal',(1,1,1),30)],(0,.575,0),g)
    # the ring: a hoop with signs cut through it, standing upright round the eye
    R=[lathe([(.1010,-.0034),(.1130,-.0034),(.1130,.0034),(.1010,.0034)],(0,.575,0),'stiron','Y',72,.0007,'stironedge',closed=True),lathe([(.1160,-.0016),(.1184,-.0016),(.1184,.0016),(.1160,.0016)],(0,.575,0),'glow_stteal','Y',72,0,None,closed=True)]
    for i in range(12): 
        a=i*PI/6; c,s=math.cos(a),math.sin(a); q=[(.1035,-.0042),(.1105,0),(.1035,.0042)] if i%3==0 else [(.1035,-.0028),(.1105,-.0028)] if i%3==1 else [(.1105,-.0036),(.1035,.0036)]
        P=[(c*r-s*t,.575,s*r+c*t) for r,t in q]; 
        for y in(-.0036,.0036): R+= [tube((p[0],p[1]+y,p[2]),(w[0],w[1]+y,w[2]),.0010,.0010,'glow_stteal',6,0) for p,w in zip(P,P[1:])]
    for i in range(4): a=i*PI/2; c,s=math.cos(a),math.sin(a); R.append(vine([(c*.112-s*.012*0,.575,s*.112),(c*.126,.575,s*.126),(c*.140,.575,s*.140)],[.0060,.0042,.0004],'stironedge',4,2))
    part('CircleRing',R,(0,.575,0),g)

def monolith(): # a square bar of black stone twisted like a rope, fire in its seams; the head is a cube that will not stay shut
    g=empty('StaffSquare'); G=[]
    def sq(y,w,tw,c=.18,s=.13,d=.12): # outline of one slice: chamfered corners, a groove down the middle of every side
        o=[]; ca,sa=math.cos(tw),math.sin(tw)
        for k in range(4):
            q=k*PI/2; cq,sq_=math.cos(q),math.sin(q)
            for x,z in((w,-w*(1-c)),(w,-w*s),(w*(1-d),-w*s*.55),(w*(1-d),w*s*.55),(w,w*s),(w,w*(1-c))): X,Z_=x*cq-z*sq_,x*sq_+z*cq; o.append((X*ca-Z_*sa,X*sa+Z_*ca))
        return o
    mm=['ststone','stember','ststoneedge']; md=lambda i,j:[0,0,1,0,0,2][j%6]
    tw=lambda y:(0 if y<-.12 else (y+.12)*0) if -.12<=y<=.09 else (y-.09)*9.6 if y>.09 else (y+.12)*7.4
    G.append(skin(list(np.linspace(-.56,-.118,60)),lambda y,i:sq(y,.0100+.0012*(y+.56)/.44,tw(y)),mm,md,24)); G.append(skin(list(np.linspace(-.118,.088,6)),lambda y,i:sq(y,.0116,0,.30),mm,md,24)); G.append(skin(list(np.linspace(.088,.405,50)),lambda y,i:sq(y,.0112,tw(y)),mm,md,24))
    for y,w,h in((-.122,.0165,.014),(.092,.0165,.014),(-.560,.0160,.020),(.405,.0180,.018)): G.append(box((w*2,h,w*2),(0,y,0),'ststone2',.0024,(0,0,0),None,2,'ststoneedge')); G.append(box((w*2.06,h*.22,w*2.06),(0,y,0),'stember',0))
    G.append(skin([-.700,-.690,-.640,-.600,-.570],lambda y,i:sq(y,[.0005,.0035,.0100,.0135,.0120][i],PI/4*(1-i/4)),['ststone2','stember','ststoneedge'],md,20))
    for k in range(4): # four square fingers under the cube
        a=k*PI/2+PI/4; c,s=math.cos(a),math.sin(a); P=[(c*r,y,s*r) for r,y in((.014,.408),(.040,.424),(.064,.456),(.070,.500))]; 
        for p,q,w in zip(P,P[1:],(.0098,.0084,.0066)): p,q=Vector(p),Vector(q); d=q-p; o=box((w*2,w*2,d.length+w*.9),(0,0,0),'ststone2',.0013,(0,0,0),None,2,'ststoneedge'); o.matrix_world=Matrix.Translation((p+q)/2)@d.to_track_quat('Z','Y').to_matrix().to_4x4(); apply(o,True); G.append(o)
    for k in range(4): a=k*PI/2; G.append(box((.0052,.0052,.0052),(math.cos(a)*.030,.436,math.sin(a)*.030),'stember',.0008,(.6,.4,.3)))
    body('SquareBody',G,g)
    h=.0520; n=0
    for sx in(-1,1): # eight corners that breathe
        for sy in(-1,1):
            for sz in(-1,1):
                c=Vector((sx*h,HY+sy*h,sz*h)); T=[box((.036,.036,.036),c-Vector((sx,sy,sz))*.0030,'ststone2',.0030,(0,0,0),None,2,'ststoneedge')]
                for ax in range(3): d=Vector((0,0,0)); d[ax]=-(sx,sy,sz)[ax]; L=[.0190]*3; L[ax]=.022; T.append(box(L,c+d*.0260-Vector((sx if ax!=0 else 0,sy if ax!=1 else 0,sz if ax!=2 else 0))*.0005,'ststone',.0020,(0,0,0),None,2,'ststoneedge')); L=[.0040]*3; L[ax]=.026; e=c+d*.026+Vector((0 if ax==0 else sx*.0088,0 if ax==1 else sy*.0088,0 if ax==2 else sz*.0088)); T.append(box(L,e,'stember',0))
                e=[c+Vector((sx,0,0))*.0152,c+Vector((0,sy,0))*.0152,c+Vector((0,0,sz))*.0152]
                for ax,p in enumerate(e): L=[.0130]*3; L[ax]=.0022; T.append(box(L,p,'stember',.0004,((PI/4,0,0),(0,PI/4,0),(0,0,PI/4))[ax]))
                part('SquareCorner%d'%n,T,(0,HY,0),g); n+=1
    core=[box((.050,.050,.050),(0,HY,0),'stcube',.0034,(0,0,0),None,2)]; part('SquareCore',core,(0,HY,0),g)
    b=[]
    for i in range(6): a=i*PI/3; b.append(box((.0095,.0095,.0095),(math.cos(a)*.118,HY+.026*(1 if i%2 else -1),math.sin(a)*.118),'ststone2',.0012,(i*.7,i*1.1,i*.4),None,2,'stember'))
    part('SquareBits',b,(0,HY,0),g)

def materials_():
    mat('stsilver',(206,214,226),.20,.92); mat('stpearl',(238,242,250),.24,.55); mat('storb',(90,220,255),.1,0,(70,210,255),3.)
    mat('stnight',(16,24,66),.22,.35); mat('stgold',(226,164,62),.24,1.); mat('stgoldedge',(255,222,140),.16,1.); mat('glow_ststar',(255,236,180),.3,0,(255,214,120),4.5); mat('ststarcore',(255,244,214),.1,0,(255,220,140),4.)
    mat('stwood',(98,42,28),.62,.0); mat('stwood2',(64,26,20),.70,.0); mat('sthide',(34,20,20),.78); mat('sthide2',(60,34,30),.74); mat('stiron',(34,36,46),.40,.85); mat('stironedge',(96,104,124),.26,.95); mat('stteal',(40,240,200),.1,0,(30,240,190),3.); mat('glow_stteal',(120,255,224),.3,0,(40,255,200),4.5)
    mat('ststone',(40,36,42),.66,.10); mat('ststone2',(58,52,58),.58,.12); mat('ststoneedge',(150,138,140),.44,.25); mat('stember',(255,140,50),.3,0,(255,92,20),5.); mat('stcube',(255,170,80),.15,0,(255,110,30),3.)
    for n in('glow_ststar','glow_stteal'): M[n]=bpy.data.materials[n]
SET={'arcane':arcane,'star':starfall,'circle':aegis,'square':monolith}
def build(which=None):
    materials_()
    for k,f in SET.items():
        if not which or k in which: f()
