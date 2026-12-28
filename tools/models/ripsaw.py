# The Ripsaw: a little engine that throws circular saw blades. Vintage workshop machine: teal enamel, cast alloy, brass, one belt.
# +Y forward, same grip and front handle as the plasma cannon, so the same hands fit. Blades lie flat in a stack on a spindle at SY; the top one is always at SZ.
from kit import *
SY=.165; SZ=.0590; STEP=.0058; R=.072; CY=-.030; CZ=.0400 # spindle, height of the top blade, between blades, blade radius, crankshaft
def arc(ro,ri,a0,a1,z0,z1,m,c=(0,0),n=40,bevel=.0012,edge=None): # a slice of a tube wall standing on Z
    vs=[];k=n+1
    for i in range(k):
        a=a0+(a1-a0)*i/n; s,q=math.sin(a),math.cos(a)
        for r,z in((ro,z0),(ro,z1),(ri,z1),(ri,z0)): vs.append((c[0]+q*r,c[1]+s*r,z))
    fs=[(i*4+j,i*4+(j+1)%4,(i+1)*4+(j+1)%4,(i+1)*4+j) for i in range(n) for j in range(4)]+[(3,2,1,0),(n*4,n*4+1,n*4+2,n*4+3)]
    return finish(mesh('arc',vs,fs,m),m,bevel,2,edge,40)
def blade(name,parent=None):
    N=20; P=[]
    for i in range(N): # swept teeth: a long back, a sharp face, a round gullet
        a=i*2*PI/N; d=2*PI/N
        for r,o in((.0632,.02),(.0668,.30),(.0700,.62),(.0720,.93),(.0716,.985),(.0668,.965),(.0636,.985)): P.append((math.cos(a+o*d)*r,math.sin(a+o*d)*r))
    n=len(P); t=.0011; o=mesh('bl',[(x,y,-t) for x,y in P]+[(x,y,t) for x,y in P],[tuple(range(n))[::-1],tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],'rsblade'); cs=[cc(.0080,.02,(0,0,0),'Z','rsedge',28)]
    for i in range(5):
        a=i*2*PI/5; cs.append(cc(.0062,.02,(math.cos(a)*.0330,math.sin(a)*.0330,0),'Z','rsedge',20))
        for q in range(5): b=a+.42+q*.085; r=.0400+q*.0036; cs.append(cc(.0014,.02,(math.cos(b)*r,math.sin(b)*r,0),'Z','rsedge',10))
    cut(o,*cs,tidy=False); finish(o,'rsblade',.0004,1,'rsedge',50); B=[o]
    for s in(-1,1): B+=[pipe(.0205,.0150,.0003,(0,0,s*.0012),'rshub','Z',0,40),pipe(.0238,.0226,.0003,(0,0,s*.0012),'rscream','Z',0,40),pipe(.0590,.0578,.0002,(0,0,s*.00115),'rsedge','Z',0,48)]
    for i in range(N): # bright carbide tips
        a=(i+.955)*2*PI/N; B.append(box((.0050,.0019,.0027),(math.cos(a)*.0690,math.sin(a)*.0690,0),'rstip',.0005,(0,0,a+.10),seg=1))
    return join(name,B,(0,0,0),parent)
def build():
    mat('rsteal',(22,112,112),.30,.12); mat('rstealedge',(150,206,196),.34,.35); mat('rscream',(236,222,186),.42); mat('rsalloy',(136,140,144),.42,.85); mat('rsalloyedge',(206,210,214),.26,.95); mat('rsiron',(44,46,51),.42,.8); mat('rsironedge',(120,124,132),.3,.95)
    mat('rsblade',(168,176,186),.20,1.); mat('rsedge',(232,238,244),.12,1.); mat('rshub',(255,96,28),.4,.05); mat('rstip',(255,226,150),.18,1.); mat('rsbrass',(224,170,76),.20,1.); mat('rscopper',(212,112,62),.24,1.); mat('rsheat',(134,98,92),.22,1.); mat('rsblue',(84,92,148),.2,1.); mat('rsrubber',(22,22,25),.82); mat('rsrubedge',(56,57,62),.72); mat('rscord',(205,60,38),.8); mat('rsdial',(240,232,206),.35); mat('rsred',(226,48,30),.4); mat('rsbelt',(26,25,27),.75)
    M['rsglow']=mat('glow_saw',(255,176,90),.3,0,(255,110,24),3.); M['rsmag']=mat('glow_mag',(120,220,255),.3,0,(40,170,255),3.)
    g=empty('Ripsaw'); G=[]; A=G.append
    # ── grip, trigger guard and front handle, exactly where the hands of the plasma cannon expect them
    A(prof([(-.030,.0130,.002),(.0290,.0130,.002),(.0315,-.016,.003),(.0065,-.1005,.004),(-.0445,-.0985,.006),(-.0435,-.080,.02),(-.0275,-.032,.02),(-.0225,-.011,.010)],.0262,'rsrubber',.0034,seg=4,angle=50,res=7)); RK=math.radians(15.5)
    for sx in(-1,1):
        for i in range(10): z=-.0230-i*.0066; y=.0045-(-z-.0185)*math.tan(RK); A(box((.0020,.0290,.0030),(sx*.0134,y,z),'rsrubedge',.0009,(-.10,0,0),seg=1))
        A(screw((sx*.0136,-.0150,-.0040),.0032,m='rsbrass',out=sx)); A(screw((sx*.0136,-.0310,-.0900),.0032,m='rsbrass',out=sx))
    A(prof([(-.0480,-.0960,.003),(-.0100,-.0960),(.0940,-.0960,.004),(.1440,.0130),(.1740,.0130),(.1110,-.1130,.006),(-.0460,-.1090,.004)],.0190,'rsteal',.0030,seg=3,edge='rstealedge',angle=30))
    d=Vector((0,.0560,.1160)).normalized(); mid=Vector((0,.1310,-.0480)); lean=math.atan2(.0560,.1160); A(box((.0250,.0306,.0900),mid,'rsrubber',.0070,(-lean,0,0),seg=3))
    for i in range(8): A(box((.0288,.0338,.0070),mid+d*(-.0385+i*.011),'rsrubber',.0026,(-lean,0,0),seg=1))
    for s in(-.046,.046): A(box((.0300,.0352,.0040),mid+d*s,'rsbrass',.0012,(-lean,0,0),seg=2))
    # ── receiver: one enamelled casting, cream line, screws
    f=prof([(-.0580,.0120,.004),(.0900,.0120,.003),(.1220,.0050,.004),(.1900,.0050,.004),(.2100,.0140,.004),(.2100,.0280,.002),(.0620,.0280,.006),(.0520,.0400,.006),(-.0580,.0400,.004)],.0400,'rsteal',raw=True); cut(f,*[cb((.0050,.0220,.0050),(s*.0200,.0990+i*.0290,.0165)) for s in(-1,1) for i in range(3)],tidy=False); A(finish(f,'rsteal',.0026,3,'rstealedge',32))
    for s in(-1,1):
        A(box((.0012,.0960,.0024),(s*.0202,.0080,.0215),'rscream',.0004,seg=1)); A(box((.0012,.0960,.0010),(s*.0202,.0080,.0185),'rscream',.0002,seg=1))
        for y,z in((-.0480,.0330),(.0420,.0330),(.0800,.0205),(.2020,.0205)): A(screw((s*.0204,y,z),.0026,m='rsbrass',out=s))
    # ── engine: crankcase, a finned cylinder pointing back, plug, lead, carburettor, two pipes
    A(cyl(.0290,.0420,(0,CY,CZ),'rsalloy','X',.0030,n=48,edge='rsalloyedge')); A(cyl(.0180,.0560,(.004,CY,CZ),'rsiron','X',.0016,n=36,edge='rsironedge'))
    for i in range(8): a=i*PI/4+.2; A(cyl(.0020,.0030,(.0222,CY+math.cos(a)*.0245,CZ+math.sin(a)*.0245),'rsbrass','X',.0004,n=8))
    A(cyl(.0165,.0760,(0,-.0880,.0420),'rsiron','Y',.001,n=32))
    for i in range(9): z=.0230-.0010*abs(i-4); A(box((z*2+.002,.0021,z*2),(0,-.0600-i*.0068,.0420),'rsalloy',.0007,seg=1,edge='rsalloyedge'))
    A(box((.0400,.0100,.0380),(0,-.1230,.0420),'rsalloy',.0036,seg=3,edge='rsalloyedge')); [A(cyl(.0026,.0050,(x,-.1290,.0420+z),'rsbrass','Y',.0006,n=6)) for x in(-.0145,.0145) for z in(-.0135,.0135)]
    A(cyl(.0046,.0080,(0,-.1310,.0420),'rsbrass','Y',.0008,n=6)); A(cyl(.0058,.0170,(0,-.1420,.0430),'rshub','Y',.0024,n=24)); A(sweep([(0,-.1490,.0440),(.0030,-.1530,.0560),(.0120,-.1300,.0680),(.0190,-.0900,.0700),(.0190,-.0560,.0620)],.0021,.0021,'rsrubber',(1,0,0),10,6,1.))
    for k in(0,1): # exhaust: out of the right side, round and back, blued at the ends
        o=k*.0125; p=[(.0200,-.0700-o,.0330),(.0330,-.0690-o,.0300),(.0400,-.0560-o*.3,.0230-o*.2),(.0410,-.0200,.0200-o),(.0420,.0160,.0190-o),(.0440,.0420+o,.0190-o)]; A(sweep(p,.0052,.0052,'rsheat',(0,0,1),14,4,1.)); A(pipe(.0066,.0048,.0100,(.0444,.0460+o,.0190-o),'rsblue','Y',.0008,24))
    A(box((.0100,.0170,.0170),(.0270,.0080,.0420),'rsalloy',.0022,seg=2,edge='rsalloyedge')); A(lathe([(.0001,0),(.0090,0),(.0112,.0030),(.0112,.0080),(.0088,.0100),(.0001,.0100)],(.0315,.0080,.0420),'rsbrass','X',32,.0004)); [A(box((.0004,.0014,.0130),(.0418,.0080+j*.0036,.0420),'rsiron',0)) for j in(-1,0,1)]
    # ── pull starter on the left: a drum with a vented lid, a funnel for the cord
    A(lathe([(.0001,-.0215),(.0310,-.0215),(.0330,-.0235),(.0330,-.0340),(.0290,-.0385),(.0110,-.0400),(.0001,-.0400)],(0,CY,CZ),'rsteal','X',56,.0004)); A(pipe(.0338,.0318,.0030,(-.0265,CY,CZ),'rsbrass','X',.0006,56)); A(cyl(.0075,.0030,(-.0408,CY,CZ),'rsbrass','X',.0008,n=28)); A(cyl(.0030,.0030,(-.0424,CY,CZ),'rsiron','X',.0004,n=6))
    for i in range(10): a=i*PI/5; A(box((.0014,.0105,.0032),(-.0386,CY+math.cos(a)*.0205,CZ+math.sin(a)*.0205),'rsiron',.0006,(a,0,0),seg=1))
    u=Vector((-.10,-.46,.88)).normalized(); s0=Vector((-.0300,CY-.0125,CZ+.0290)); q=u.to_track_quat('Z','Y').to_euler(); f=lathe([(.0028,.0),(.0062,.0),(.0070,.0060),(.0092,.0085),(.0092,.0100),(.0050,.0100)],(0,0,0),'rsbrass','Z',28,.0003,closed=True); f.rotation_euler=q; f.location=s0; apply(f,True); A(f)
    # ── gauge on top, looking at you
    gn=Vector((0,-.62,.78)).normalized(); c0=Vector((-.0060,-.0620,.0735)); qg=gn.to_track_quat('Z','Y').to_euler(); D=[lathe([(.0001,-.0110),(.0120,-.0110),(.0150,-.0070),(.0150,.0008),(.0140,.0016),(.0128,.0016),(.0128,.0002),(.0001,.0002)],(0,0,0),['rsbrass','rsdial'],'Z',40,ids=[0,0,0,0,0,0,1])]
    for i in range(11): a=PI*1.25-i*PI*1.5/10; D.append(box((.0026 if i%5 else .0038,.0007,.0002),(math.cos(a)*.0104,math.sin(a)*.0104,.0004),'rsred' if i>7 else 'rsiron',0,(0,0,a)))
    for o in D: o.rotation_euler=qg; o.location=c0; apply(o,True); A(o)
    # ── deck, two launch rails with the magnet coils, a guard round the back of the stack
    A(prof([(.0600,.0270,.002),(.2500,.0270,.004),(.2440,.0200,.003),(.0640,.0200,.003)],.0620,'rsiron',.0014,seg=2,edge='rsironedge'))
    for s in(-1,1):
        A(prof([(.1050,.0270),(.3140,.0270,.006),(.3300,.0330,.003),(.3300,.0410,.004),(.3060,.0410,.010),(.2920,.0350,.006),(.1050,.0350)],.0076,'rsalloy',.0010,x=s*.0330,seg=2,edge='rsalloyedge')); A(box((.0030,.1900,.0012),(s*.0330,.1960,.0356),'rsbrass',.0004,seg=1))
        A(cyl(.0052,.0120,(s*.0330,.3130,.0435),'rsbrass','X',.0010,n=24)); A(cyl(.0024,.0160,(s*.0330,.3130,.0435),'rsiron','X',.0004,n=12))
        for y in(.2570,.2860): A(box((.0250,.0030,.0230),(s*.0330,y,.0285),'rsiron',.0012,seg=2))
        for i in range(8): A(box((.0212,.0032,.0190),(s*.0330,.2604+i*.0032,.0285),'rscopper',.0012,seg=1))
        A(sweep([(s*.0330,.2560,.0200),(s*.0300,.2400,.0130),(s*.0240,.2150,.0120)],.0016,.0016,'rscopper',(1,0,0),8,5,1.))
    A(box((.0440,.0080,.0070),(0,.2930,.0240),'rsteal',.0016,seg=2,edge='rstealedge')) 
    w=arc(.0830,.0785,PI*1.12,PI*1.88,.0200,.0440,'rsteal',(0,SY),48,.0014,'rstealedge'); A(w); A(arc(.0834,.0828,PI*1.14,PI*1.86,.0330,.0352,'rscream',(0,SY),48,0)); 
    for a in(1.17,1.34,1.66,1.83): A(cyl(.0024,.0030,(math.cos(a*PI)*.0838,SY+math.sin(a*PI)*.0838,.0270),'rsbrass','Z',.0004,n=8))
    A(cyl(.0230,.0044,(0,SY,.0290),'rsalloy','Z',.0010,n=40,edge='rsalloyedge')); A(cyl(.0056,.0300,(0,SY,.0420),'rsedge','Z',.0008,n=24))
    A(box((.0300,.0300,.0170),(0,.0180,.0480),'rsteal',.0030,seg=3,edge='rstealedge')) # block the arm hinges on
    join('RsBody',G,(0,0,0),g)
    # ── light: magnet coils (cold) and the ring under the blades (hot)
    join('RsMag',[box((.0222,.0014,.0200),(s*.0330,.2620+i*.0064,.0285),'rsmag',.0006,seg=1) for s in(-1,1) for i in range(4)]+[box((.0040,.0060,.0012),(s*.0330,.3235,.0414),'rsmag',.0004,seg=1) for s in(-1,1)],(0,0,0),g)
    join('RsHot',[pipe(.0262,.0240,.0016,(0,SY,.0282),'rsglow','Z',.0003,48)],(0,0,0),g)
    # ── the arm over the stack: hinged at the engine, carries both pulleys and the belt
    ar=empty('RsArm',(0,.0180,.0600),g); H=[prof([(.0060,.0575,.003),(.0300,.0575,.003),(.0400,.0640,.003),(SY+.0110,.0640,.004),(SY+.0110,.0700,.003),(.0060,.0700,.004)],.0190,'rsteal',.0018,seg=2,edge='rstealedge')]
    for y in(.0500,.0800,.1100): H.append(cyl(.0046,.0008,(0,y,.0702),'rsiron','Z',0,n=24))
    H+=[cyl(.0040,.0330,(0,.0180,.0600),'rsbrass','X',.0008,n=20),cyl(.0125,.0040,(0,SY,.0645),'rsalloy','Z',.0010,n=36,edge='rsalloyedge'),box((.0090,.0110,.0050),(.0110,SY+.0060,.0670),'rsbrass',.0014,seg=2)]
    H+=[box((.0230,.0060,.0062),(0,SY+.0160,.0668),'rshub',.0018,seg=2)] # thumb catch at the front
    join('RsArmM',H,(0,.0180,.0600),ar)
    for nme,y,r in(('RsPulA',.0180,.0165),('RsPulB',SY,.0130)):
        P=[lathe([(.0001,.0705),(r+.0018,.0705),(r+.0018,.0716),(r-.0008,.0726),(r-.0008,.0784),(r+.0018,.0794),(r+.0018,.0805),(r-.0030,.0808),(r-.0040,.0796),(.0060,.0796),(.0048,.0812),(.0001,.0812)],(0,y,0),'rsalloy','Z',44)]+[cyl(.0026,.0022,(math.cos(i*PI/2)*r*.58,y+math.sin(i*PI/2)*r*.58,.0796),'rsiron','Z',.0003,n=12) for i in range(4)]+[cyl(.0030,.0030,(0,y,.0820),'rsbrass','Z',.0005,n=6)]; join(nme,P,(0,y,.0750),ar)
    bl=[]; r1,r2=.0165,.0130; al=math.asin((r1-r2)/(SY-.0180)); n=22 # the belt: a loop round both
    for i in range(n+1): a=al+ -PI+ (PI-2*al)*0 + (i/n)*(PI-2*al); bl.append((math.cos(a)*r1,.0180+math.sin(a)*r1))
    for i in range(n+1): a=-al+(i/n)*(PI+2*al); bl.append((math.cos(a)*r2,SY+math.sin(a)*r2))
    k=len(bl); vs=[]; 
    for i,(x,y) in enumerate(bl):
        px,py=bl[i-1]; qx,qy=bl[(i+1)%k]; tx,ty=qx-px,qy-py; L=math.hypot(tx,ty); nx,ny=ty/L,-tx/L
        for w,z in((.0016,.0730),(.0016,.0780),(-.0006,.0780),(-.0006,.0730)): vs.append((x+nx*w,y+ny*w,z))
    join('RsBelt',[mesh('belt',vs,[(i*4+j,i*4+(j+1)%4,((i+1)%k)*4+(j+1)%4,((i+1)%k)*4+j) for i in range(k) for j in range(4)],'rsbelt')],(0,.0180,.0600),ar)
    # ── handle of the cord (its own +Z points the way it is pulled), needle, trigger, follower and spring under the stack
    h=[lathe([(.0001,-.0030),(.0052,-.0030),(.0060,.0010),(.0052,.0060),(.0001,.0075)],(0,0,0),'rsbrass','Z',24),loft([((-.0250,0,.0105),(.0052,.0060),(0,1,0),(0,0,1)),((-.0150,0,.0125),(.0066,.0074),(0,1,0),(0,0,1)),((0,0,.0112),(.0058,.0068),(0,1,0),(0,0,1)),((.0150,0,.0125),(.0066,.0074),(0,1,0),(0,0,1)),((.0250,0,.0105),(.0052,.0060),(0,1,0),(0,0,1))],'rsred',20,5)]+[torus(.0068,.0009,(x,0,.0120),'rscream','X',24,6) for x in(-.0120,.0120)]; o=join('RsPullM',h,(0,0,0)); e=empty('RsPull',s0+u*.0130,g,q); o.rotation_euler=q; o.location=s0+u*.0130; C().view_layer.update(); attach(o,e)
    o=join('RsNeedleM',[prof([(-.0030,-.0008),(.0098,-.0002),(.0098,.0002),(-.0030,.0008)],.0006,'rsred',0,raw=True),cyl(.0018,.0012,(0,0,0),'rsbrass','X',.0002,n=14)],(0,0,0)); o.rotation_euler=(0,-PI/2,0); apply(o); e=empty('RsNeedle',c0+gn*.0012,g,qg); o.rotation_euler=qg; o.location=c0+gn*.0012; C().view_layer.update(); attach(o,e)
    join('RsTrigger',[sweep([(0,.0585,.0120),(0,.0580,-.0050),(0,.0600,-.0140),(0,.0650,-.0232)],[.0038,.0038,.0036,.0030],[.0034,.0028,.0024,.0018],'rshub')],(0,.0585,.0080),g)
    vs=[]; N=90; 
    for i in range(N+1):
        a=i/N*2*PI*5; z=i/N
        for j in range(6): b=j*PI/3; r=.0086+.0010*math.cos(b); vs.append((math.cos(a)*r,math.sin(a)*r,z*.0200+.0010*math.sin(b)))
    o=mesh('spr',vs,[(i*6+j,i*6+(j+1)%6,(i+1)*6+(j+1)%6,(i+1)*6+j) for i in range(N) for j in range(6)],'rsedge'); [setattr(p,'use_smooth',True) for p in o.data.polygons]; o.location=(0,SY,.0310); apply(o,True); join('RsSpring',[o],(0,SY,.0310),g)
    empty('RsMuzzle',(0,.3400,SZ),g); empty('RsStack',(0,SY,SZ),g); empty('RsPort',(.0444,.0600,.0130),g)
    b=empty('SawBlade'); blade('SawBladeM',b)
    T=0
    for o in bpy.data.objects:
        if o.type=='MESH' and (o.name.startswith('Rs') or o.name=='SawBladeM'): o.data.calc_loop_triangles(); T+=len(o.data.loop_triangles); print('RIP',o.name,len(o.data.loop_triangles),[round(x,4) for x in o.dimensions])
    print('RIP total',T)
