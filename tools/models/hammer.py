# The gravity hammer: a wrapped shaft, a heavy head of two armoured slabs with three barrels between them, an engine behind it and an old blade tied to its back.
# Shaft along +Y (head forward), the striking face looks down (-Z), the blade up (+Z). The right hand holds the origin. Measured in units of U: a from the pommel's end, d towards the face, x sideways.
from kit import *
U=.000871; O=285
def P(a,d,x=0): return Vector((x*U,(a-O)*U,-d*U))
def build():
    mat('hamdark',(44,46,50),.34,.88); mat('hamedge',(150,154,160),.24,.96); mat('hamsteel',(112,116,122),.30,.95); mat('hamlight',(196,200,206),.18,1.); mat('hamred',(142,20,20),.38,.35); mat('hamrededge',(206,70,58),.34,.4); mat('hamblade',(132,136,142),.32,.95); mat('hambladeedge',(222,226,232),.14,1.); mat('hamhide',(96,72,46),.86); mat('hamhide2',(124,96,64),.84); mat('hamrubber',(20,20,23),.8); mat('hamwire',(214,120,26),.5); mat('hamwire2',(176,28,24),.5)
    M['hamglow']=mat('glow_ham',(255,196,110),.3,0,(255,150,50),3.2)
    g=empty('Hammer'); G=[]; y=lambda a:(a-O)*U
    lt=lambda pr,m='hamsteel',n=30,e=None,b=0: G.append(lathe([(r*U,y(a)) for r,a in pr],(0,0,0),m,'Y',n,b,e))
    def slab(pts,w,m,e=None,bev=.0016,x=0,seg=2,ang=35,res=4): # outline in (a,d[,radius])
        o=prof([((p[0]-O)*U,-p[1]*U)+((p[2]*U,) if len(p)>2 else ()) for p in pts],w*U,m,bev,x*U,seg,e,ang,res=res); G.append(o); return o
    def bx(a,d,x,sa,sd,sx,m,bev=2,e=None,rot=0): o=box((sx*U,sa*U,sd*U),P(a,d,x),m,bev*U,(rot,0,0),None,2 if min(sa,sd,sx)>8 else 1,e); G.append(o); return o
    def cx(a,d,x,r,l,m,bev=1.5,n=26,e=None,r2=None): o=cyl(r*U,l*U,P(a,d,x),m,'X',bev*U,None if r2 is None else r2*U,n,None,e); G.append(o); return o
    def cz(a,d,x,r,l,m,bev=1.5,n=26,e=None,r2=None): o=cyl(r*U,l*U,P(a,d,x),m,'Z',bev*U,None if r2 is None else r2*U,n,None,e); G.append(o); return o
    def rod(pts,r,m,n=12,sub=4): o=sweep([P(*p) for p in pts],[q*U for q in r] if isinstance(r,(list,tuple)) else r*U,[q*U for q in r] if isinstance(r,(list,tuple)) else r*U,m,n=n,sub=sub,sq=1); G.append(o); return o
    def wound(a0,a1,r,n,slope=1.,bulge=2.4): # leather wound round the shaft, one turn over the other
        st=(a1-a0)/n; T=[]
        for i in range(n): b=a0+i*st; T+=[(r-.6,b),(r+bulge,b+st*.18),(r+bulge*.9,b+st*.80),(r+.2,b+st*.97)]
        c=lathe([(q*U,y(a)) for q,a in T],(0,0,0),'hamhide','Y',28); c.data.materials.append(M['hamhide2'])
        for v in c.data.vertices:
            an=math.atan2(v.co.z,v.co.x); v.co.y+=st*U*.5*slope*math.sin(an); k=1+.022*math.sin(an*3+v.co.y*170)+.014*math.sin(an*7-v.co.y*90); v.co.x*=k; v.co.z*=k
        for q in c.data.polygons:
            if int(((q.center.y)/U+O-a0)/st)%3==1: q.material_index=1
        G.append(c)
    # ── pommel: a heavy knob with four lugs, ribs, a bell
    lt([(.5,2),(33,3),(39,8),(41,16),(41,20)],'hamrubber'); lt([(.4,-1),(17,-1),(19,.5),(27,.5),(29,3)],'hamsteel',30,'hamlight',.0006); lt([(.4,-3),(8,-3),(9.5,-1)],'hamglow',20); lt([(38,17),(44,22),(45,30),(44,62),(41,72),(34,80),(30,84)],'hamsteel',30,'hamedge',.0008)
    for i in range(4):
        a=PI/4+i*PI/2; c,s=math.cos(a),math.sin(a); o=box((21*U,40*U,9*U),(0,0,0),'hamdark',2*U,edge='hamedge'); o.matrix_world=Matrix.Translation(Vector((c*42.5*U,y(46),s*42.5*U)))@Matrix.Rotation(PI/2-a,4,'Y'); apply(o,True); G.append(o)
        a=i*PI/2; c,s=math.cos(a),math.sin(a); G.append(tube((c*38*U,y(50),s*38*U),(c*53*U,y(50),s*53*U),8.5*U,7.5*U,'hamlight',14,1.4*U)); G.append(tube((c*50*U,y(50),s*50*U),(c*55*U,y(50),s*55*U),4*U,3.6*U,'hamdark',6,.5*U))
    for i in range(5): lt([(26,82+i*9),(33-i*.8,84+i*9),(33-i*.8,89+i*9),(26,91+i*9)],'hamsteel' if i%2 else 'hamdark',26)
    lt([(25,126),(29,130),(36,140),(37,152),(35,166),(27,180),(22,186)],'hamsteel'); lt([(35.5,144),(38.6,145),(38.6,150),(35.5,151)],'hamlight')
    for i in range(6): a=i*PI/3; G.append(ball(3.4*U,(math.cos(a)*36*U,y(159),math.sin(a)*36*U),'hamlight',n=8))
    lt([(20,184),(25,188),(25,196),(20,200),(21,204),(26,208),(26,214),(20,219)],'hamsteel'); bx(203,24,0,16,8,12,'hamdark',1.5,'hamedge'); bx(203,28.6,0,9,2.5,6,'hamglow',.6)
    # ── lower grip: hide over the core, a steel spine along the face side
    lt([(16,214),(16.5,470)],'hamdark',20); wound(222,452,18.0,15)
    s=slab([(206,20,4),(206,31,4),(226,34,3),(440,30,3),(466,33,4),(474,26,3),(474,14),(206,14)],13,'hamsteel','hamlight',.0011)
    for a in (246,300,354,408): bx(a,32.6,0,30,3.4,5.5,'hamdark',1.6)
    for a in (273,327,381): cz(a,33,0,3.4,5,'hamlight',.6,10)
    # ── the joint, the thicker wrapping above it, its wires
    lt([(20,452),(29,458),(33,466),(33,478),(27,484),(27,492),(35,498),(37,508),(37,534),(34,542),(30,546),(35,551),(36,560),(30,566),(24,569)],'hamsteel',32)
    for i in range(8): a=i*PI/4; o=box((11*U,26*U,5*U),(0,0,0),'hamdark',1.4*U,edge='hamedge'); o.matrix_world=Matrix.Translation(Vector((math.cos(a)*37*U,y(521),math.sin(a)*37*U)))@Matrix.Rotation(PI/2-a,4,'Y'); apply(o,True); G.append(o)
    bx(480,29,0,9,8,9,'hamdark',1); bx(480,33.4,0,5,2,5,'hamglow',.4); lt([(20,560),(20,712)],'hamdark',20); wound(570,700,21.5,8,1.2,3.0)
    for i,m in enumerate(('hamwire','hamwire2','hamwire','hamrubber')): x=(i-1.5)*4.6; rod([(566,24.5,x),(582,27.4,x*1.1),(604,28.4,x+2*math.sin(i*2)),(632,28.6,x*1.2),(664,28.2,x+1.5*math.cos(i)),(690,27,x),(706,23,x*.9)],1.9,m,7,3)
    bx(626,28.5,0,11,6,24,'hamsteel',1.2,'hamlight'); bx(676,28,0,8,5.5,24,'hamsteel',1.2,'hamlight')
    lt([(22,698),(30,703),(33,710),(33,722),(29,728),(29,736),(36,742),(38,752),(34,760)],'hamsteel',32); [G.append(ball(2.6*U,(math.cos(i*PI/6)*33.4*U,y(716),math.sin(i*PI/6)*33.4*U),'hamdark',n=6)) for i in range(12)]
    # ── the guard plate: a skewed shield under the head
    s=slab([(752,-52,6),(752,48,6),(764,74,5),(782,78,5),(790,54,6),(806,34,6),(806,-30,6),(792,-50,6),(772,-62,6)],64,'hamsteel','hamlight',.0022)
    for q in(-1,1): slab([(760,-40,4),(760,40,4),(774,58,4),(784,44,4),(790,24,4),(790,-24,4),(776,-46,4)],6,'hamdark','hamedge',.0012,q*33); cx(772,-52,q*34,5.4,7,'hamlight',.8,14); cx(772,60,q*33,5.4,7,'hamlight',.8,14)
    # ── the neck: shaft, two struts, bolts; bands of hide that tie the blade to it
    lt([(24,800),(27,806),(27,830),(24,836),(24,980)],'hamsteel',26); [lt([(24,840+i*13),(28,842+i*13),(28,848+i*13),(24,850+i*13)],'hamdark',24) for i in range(6)]
    for q in(-1,1): slab([(806,26,3),(806,44,4),(850,48,4),(930,62,4),(930,34,4),(860,26,4)],10,'hamsteel','hamlight',.0012,q*17); rod([(806,-18,q*16),(850,-20,q*20),(900,-22,q*18),(960,-20,q*14)],5.5,'hamlight',10,3)
    for a in range(5): cz(828+a*20,46.5+a*3.4,0,3.4,16,'hamdark',.6,8)
    def band(a0,d0,a1,d1,w=9.5,x=30): # a flat strap: down one side, round the blade, back up the other
        A,B=Vector((a0,d0)),Vector((a1,d1)); pts=[]
        for q in(1,-1):
            for k in((0,.10,.5,.90,1) if q>0 else (1,.90,.5,.10,0)):
                c=A.lerp(B,k); xx=(x if .05<k<.95 else x*.45)*(1-.55*k); pts.append((c.x,c.y,q*xx))
        pts.append(pts[0]); s=[P(*p) for p in pts]; D=Vector((0,(a1-a0),-(d1-d0))).normalized(); side=Vector((0,D.z,-D.y)); vs=[];fs=[]; n=len(s)
        import itertools
        C2=[]; 
        for i in range(n-1):
            p0,p1,p2,p3=s[(i-1)%(n-1)],s[i],s[i+1],s[(i+2)%(n-1)]
            for t in(0,.25,.5,.75): C2.append(.5*((2*p1)+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3))
        N=len(C2); c=sum(C2,Vector())/N
        for i,p in enumerate(C2): o=(p-c); o-=side*o.dot(side); t=(C2[(i+1)%N]-C2[i-1]).normalized(); o=t.cross(side); o=o if o.dot(p-c)>0 else -o; vs+=[p-side*w*U+o*.0002,p-side*w*.8*U+o*.0024,p+side*w*.8*U+o*.0024,p+side*w*U+o*.0002]
        for i in range(N):
            for j in range(3): b=((i+1)%N); fs.append((i*4+j,i*4+j+1,b*4+j+1,b*4+j))
        o=mesh('strap',vs,fs,'hamhide' if (a0//7)%2 else 'hamhide2')
        for p in o.data.polygons: p.use_smooth=True
        G.append(o)
    for b in((826,30,836,-20),(842,32,868,-112),(868,32,846,-116),(884,30,908,-114),(906,30,890,-112),(918,32,930,-108)): band(*b)
    # ── the blade: a slab ground to an edge all round, an old notch bitten out of it
    e=1532; q=lambda px,py:(e-py-67+0,985-px)
    out=[q(1072,143),q(1236,140),q(1250,150),q(1254,196),q(1247,232),q(1202,298),q(1168,240)+(8,),q(1146,226)+(12,),q(1126,240)+(12,),q(1130,264)+(10,),q(1192,318)+(5,),q(1186,362),q(1170,414),q(1138,470),q(1114,526),q(1103,576),q(1108,620),q(1126,660),q(1147,694),q(1118,684),q(1088,660),q(1066,636)+(6,),q(1054,606),q(1060,560),q(1078,500)+(20,),q(1080,300)]
    slab(out,15,'hamblade','hambladeedge',.0058,0,1,28,3)
    for s in(-1,1): # a raised panel, a bolt, scratches
        slab([q(1080,166)+(3,),q(1168,162)+(4,),q(1190,184)+(4,),q(1176,206)+(4,),q(1096,212)+(4,),q(1080,196)+(3,)],3,'hamsteel','hamlight',.0008,s*7.4); cx(*q(1092,188),s*9.5,9,4,'hamdark',.8,18,'hamedge'); o=bx(*q(1092,188),s*11.6,15,2.4,1.2,'hamlight',.3,None,.6)
        for i,(x0,y0,x1,y1) in enumerate(((1208,170,1232,214),(1140,330,1176,350),(1120,430,1150,420),(1100,500,1118,470),(1196,200,1222,190),(1132,380,1168,396))):
            A,B=P(*q(x0,y0),s*7.62),P(*q(x1,y1),s*7.62); G.append(tube(A,B,.55*U,.25*U,'hambladeedge',4,0))
    # ── the core behind the slabs: a dark block, the red housing, the engine on either side with its pipes
    slab([(938,-34,10),(938,34,8),(965,52,8),(1400,40,8),(1404,-20,10),(1378,-46,12),(1230,-60,12),(1040,-50,14)],66,'hamdark','hamedge',.0022)
    slab([(970,-14,8),(970,-42,10),(1000,-60,10),(1090,-92,16),(1140,-128,18),(1200,-132,18),(1218,-112,14),(1226,-50,16),(1206,-10,10),(1100,0,10)],92,'hamred','hamrededge',.0040,0,3)
    for s in(-1,1):
        slab([(1000,-30,8),(1012,-54,8),(1096,-84,12),(1142,-112,12),(1180,-114,12),(1192,-96,10),(1160,-60,10),(1050,-26,8)],8,'hamred','hamrededge',.0022,s*48)
        A,D=1135,-50; cx(A,D,s*54,63,20,'hamdark',3,40,'hamedge'); [cx(A,D,s*(60+i*6.4),58-i*.8,3.4,'hamsteel' if i%2 else 'hamdark',.7,36) for i in range(5)]
        cx(A,D,s*88,56,9,'hamsteel',2.4,40,'hamlight'); cx(A,D,s*94,41,6,'hamdark',1.6,32,'hamedge'); cx(A,D,s*98,25,6,'hamsteel',1.8,26,'hamlight'); cx(A,D,s*101.6,11,5,'hamdark',1.2,16,'hamedge'); cx(A,D,s*103,5,5,'hamglow',.8,12)
        for i in range(6): a=i*PI/3+.3; cx(A+math.cos(a)*47,D+math.sin(a)*47,s*94,5.4,6,'hamlight',1,8)
        for a in(.0,PI): cx(A+math.cos(a+1.57)*62,D+math.sin(a+1.57)*62,s*82,11,20,'hamsteel',1.6,18,'hamlight'); cx(A+math.cos(a+1.57)*62,D+math.sin(a+1.57)*62,s*93,5,5,'hamdark',.8,6)
        for i in range(20): a=i*PI/10; o=box((5*U,5*U,7*U),(0,0,0),'hamdark',.8*U); o.matrix_world=Matrix.Translation(P(A+math.cos(a)*61,D+math.sin(a)*61,s*68))@Matrix.Rotation(a,4,'X'); apply(o,True); G.append(o)
        # pipes: two at the top, two at the bottom, with collars
        for (pts,r) in (([(1180,-10,s*56),(1212,-8,s*66),(1236,-24,s*66),(1240,-50,s*58),(1236,-72,s*46)],14),([(1186,-44,s*66),(1212,-56,s*72),(1226,-78,s*66),(1222,-104,s*50)],12.5),([(1070,-52,s*60),(1050,-36,s*70),(1046,-12,s*70),(1052,10,s*58)],14.5),([(1028,-62,s*48),(1016,-44,s*62),(1016,-16,s*64),(1026,8,s*52)],13)):
            rod(pts,r,'hamlight' if r>13 else 'hamsteel',16,5); p=[P(*z) for z in pts]
            for i in(1,len(p)-2): t=(p[i+1]-p[i-1]).normalized(); G.append(tube(p[i]-t*3.6*U,p[i]+t*3.6*U,(r+2.6)*U,(r+2.6)*U,'hamdark',18,.8*U))
        for i in range(4): a,d=1019+i*.6,-36+i*8; rod([(a-13,d,s*62),(a,d,s*77),(a+13,d,s*62)],4.2,'hamhide',8,3) # a bandaged pipe
        rod([(1092,-10,s*70),(1080,6,s*78),(1062,2,s*82),(1068,-18,s*80),(1056,-34,s*78)],2.2,'hamrubber',7,4); [cx(970+i*9.5,-30,s*30,16,7,'hamsteel' if i%2 else 'hamlight',.8,18) for i in range(0)]
        for i in range(6): lt([]) if False else G.append(torus(13*U,2.2*U,P(952+i*7,-24,s*20),'hamsteel','Y',18,6))
        bx(1160,-128,s*8,54,16,13,'hamsteel',2,'hamlight'); [cx(1140+i*40,-134,s*13,6,9,'hamlight',.9,12) for i in(0,1)]
        # the lever on top
        cx(1330,-46,s*32,25,16,'hamsteel',2.6,28,'hamlight'); cx(1330,-46,s*41,13,8,'hamdark',1.6,20,'hamedge'); cx(1330,-46,s*45,5,5,'hamlight',.8,6)
        slab([(1322,-40,6),(1338,-36,6),(1392,-96,9),(1384,-112,9),(1366,-108,8)],8,'hamsteel','hamlight',.0014,s*30); cx(1378,-102,s*32,12,14,'hamlight',1.8,20,'hamedge')
    cx(1378,-102,0,8.5,58,'hamdark',1,18); [cx(1378,-102,-20+i*10,10.5,8,'hamhide' if i%2 else 'hamhide2',2.4,16) for i in range(5)]
    # ── the two slabs
    SL=[(972,70,10),(966,96,8),(972,140,8),(1000,160,12),(1008,172,6),(1385,222,8),(1424,226,10),(1440,210,8),(1446,120,8),(1438,58,10),(1398,28,14),(1330,20,20),(1180,16,20),(1080,34,16),(1010,58,14)]
    for s in(-1,1):
        o=slab(SL,64,'hamdark','hamedge',.0042,s*70,3)
        slab([(1012,72,10),(1006,104,8),(1022,140,8),(1384,192,8),(1412,190,8),(1420,120,8),(1406,64,10),(1330,44,14),(1190,40,14),(1100,54,12)],8,'hamdark','hamedge',.0020,s*103) # its outer plate
        slab([(1040,86,6),(1036,112,6),(1056,126,6),(1190,146,6),(1214,122,8),(1256,120,8),(1282,154,8),(1392,168,6),(1398,140,6),(1330,128,8),(1296,92,8),(1212,86,8),(1190,104,8),(1110,96,8),(1090,80,6)],5,'hamsteel','hamlight',.0013,s*108.4) # the bright stepped line across it
        slab([(1300,60,6),(1290,88,6),(1330,112,8),(1398,122,6),(1396,76,8),(1372,60,6)],5,'hamsteel','hamlight',.0012,s*108); [bx(1312+i*13,82+i*4,s*111,4,30-i*1.6,2.4,'hamrubber',.6,None,.12) for i in range(6)]
        for (a,d,l,r) in ((1060,150,26,.14),(1236,108,24,0),(1408,150,22,.1)): bx(a,d,s*108.6,l,6.5,3,'hamrubber',.8,None,-r); bx(a,d,s*110,l-6,3,1.6,'hamglow',.4,None,-r)
        bx(1120,72,s*108,22,16,5,'hamsteel',1.4,'hamlight'); bx(1120,72,s*110.6,13,8,2,'hamrubber',.5)
        for a,d in((1030,92),(1192,58),(1408,96),(1400,178),(1034,132)): cx(a,d,s*108,4.6,5,'hamlight',.8,6)
        slab([(1384,34,8),(1392,70,8),(1452,120,8),(1456,214,10),(1430,232,8),(1424,226),(1440,206,8),(1440,110,8),(1420,48,8),(1402,30,6)],58,'hamsteel','hamlight',.0018,s*70) # the crown over the top
        # the knuckles: three on each slab, with grilles and lamps
        for i in range(3):
            a=1064+i*134; d=168+(a-1000)*.130; t=-.130
            b=bx(a,d+4,s*70,96,34,70,'hamsteel',9,'hamlight',t); bx(a,d+22,s*70,74,30,54,'hamdark',8,'hamedge',t); bx(a,d+36,s*70,54,14,38,'hamsteel',6,'hamlight',t); bx(a,d+42.5,s*70,36,6,24,'hamrubber',3,None,t)
            for j in range(4): bx(a-12+j*8,d+44.5-(j-1.5)*1.04,s*70,2.6,4,21,'hamlight',.6,None,t)
            bx(a,d+30,s*98,40,9,4,'hamglow',1.2,None,t); bx(a+44,d+14,s*70,7,9,40,'hamglow',1.2,None,t)
            bx(a+66,d+2,s*70,20,18,60,'hamsteel',3,'hamlight',t); [cz(a+66,d+13,s*(50+j*40),4.6,5,'hamlight',.8,6) for j in(0,1)]
            bx(a,d-6,s*106,58,20,8,'hamdark',2.4,'hamedge',t); [bx(a-18+j*12,d-6,s*110.4,4,12,1.6,'hamrubber',.5,None,t) for j in range(4)]
    # ── the barrels in the middle: rings inside rings, and the light at the bottom of them
    slab([(1010,60,6),(1010,140,6),(1410,192,6),(1410,50,6)],80,'hamrubber',None,.001)
    for i in range(3):
        a=1064+i*134; d=150+(a-1000)*.130; H=Matrix.Translation(P(a,d))@Matrix.Rotation(-.130,4,'X')
        def rg(pr,m,n=36,e=None): o=lathe([(r*U,-h*U) for r,h in pr],(0,0,0),m,'Z',n,0,e,closed=pr[0][0]>1); o.data.transform(H); G.append(o)
        rg([(44,-30),(44,4),(40,10),(40,16),(43,18),(43,26),(37,32),(31,33),(31,24)],'hamsteel'); rg([(38.5,34),(35,41),(28,42),(27,36),(27,20)],'hamlight'); rg([(27.4,38),(23,40),(20,36),(20,10)],'hamdark'); rg([(19.8,30),(15,30),(13,22),(13,8)],'hamsteel'); rg([(.3,18),(12,18),(13.4,12)],'hamglow',24); rg([(20.6,24),(20.6,26.5),(17.6,26.5),(17.6,24)],'hamglow',30)
        for j in range(6): t=j*PI/3; o=box((9*U,9*U,12*U),(0,0,0),'hamdark',1.4*U,edge='hamedge'); o.data.transform(H@Matrix.Rotation(t,4,'Z')@Matrix.Translation((39*U,0,-22*U))); G.append(o)
        if i<2: b=1131+i*134; e2=146+(b-1000)*.130; bx(b,e2,0,38,30,62,'hamdark',5,'hamedge',-.13); bx(b,e2+15,0,20,6,36,'hamsteel',2,'hamlight',-.13); [rod([(b-26,e2+2,q),(b,e2+20,q*1.25),(b+26,e2+8,q)],3.4,'hamlight',8,4) for q in(-24,24)]
    join('HammerBody',G,(0,0,0),g); empty('HammerFace',P(1198,222),g)
    print('HAMMER tris',sum(len(p.vertices)-2 for p in bpy.data.objects['HammerBody'].data.polygons),'face',[round(v,3) for v in P(1198,222)],'top',round(y(1456),3),'end',round(y(2),3),'blade',round(P(0,-268).z,3))
