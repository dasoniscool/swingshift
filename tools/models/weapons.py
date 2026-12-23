from kit import *
def pistol():
    g=empty('Pistol'); B=.0300; RK=math.radians(15.5)
    # slide: chamfered block, serrations, ejection port, lightening cuts
    vs=[(-.0132,.0135),(.0132,.0135),(.0132,.0385),(.0098,.0452),(-.0098,.0452),(-.0132,.0385)]; y0,y1=-.030,.158; n=6
    s=mesh('s',[(x,y0,z) for x,z in vs]+[(x,y1,z) for x,z in vs],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],'gunmetal'); finish(s,'gunmetal',.0011,2,'gunedge',25)
    cs=[cb((.05,.0024,.026),(sx*.0367,-.023+i*.0056,.031),(.24,0,0)) for sx in(-1,1) for i in range(6)]+[cb((.05,.0024,.026),(sx*.0367,.124+i*.0056,.031),(.24,0,0)) for sx in(-1,1) for i in range(5)]
    cs+=[cb((.022,.040,.022),(.0075,.052,.0415)), cb((.012,.05,.004),(0,.105,.0462)), cb((.0206,.2,.016),(0,.055,.0205-.0075)), cc(.0088,.06,(0,.15,B),'Y')]
    cs+=[cb((.05,.034,.0024),(sx*.0367,.096,.0385-.0075)) for sx in(-1,1)]
    cut(s,*cs); parts=[s]
    # sights
    fs=cut(prof([(.143,.0445),(.1555,.0445),(.1545,.0525,.001),(.1475,.0525,.001)],.0038,'gunmetal',.0004,edge='gunedge')); parts+=[fs,cyl(.0013,.0008,(0,.1465,.0502),'cyan','Y',0,n=14,rot=(-PI/2+.5,0,0))]
    rs=prof([(-.0265,.0445),(-.0105,.0445),(-.0145,.0535,.001),(-.0250,.0535,.001)],.0196,'gunmetal',.0006,edge='gunedge'); cut(rs,cb((.0046,.03,.0060),(0,-.02,.0526))); parts+=[rs]+[cyl(.0013,.0008,(sx*.0058,-.0253,.0503),'oglow','Y',0,n=14) for sx in(-1,1)]
    parts+=[box((.0008,.026,.0030),(sx*.0133,.096,.0231),'orange',.0003) for sx in(-1,1)] + [box((.0034,.018,.0016),(-.0125,.054,.0405),'steel',.0005)]
    join('PSlide',parts,(0,0,0),g)
    # barrel, hood, threaded tip + compensator (fixed to the frame side)
    bar=[pipe(.0082,.0048,.178,(0,.082,B),'chrome'), box((.0175,.034,.0165),(.0018,.050,.0345),'chrome',.0016), cyl(.0046,.002,(0,.02,B),'grime','Y',0)]
    comp=prof([(.1605,.0155,.002),(.1935,.0175,.004),(.1935,.0405,.002),(.189,.0445,.002),(.1605,.0445,.002)],.0252,'gunmetal',.0010,edge='gunedge'); cut(comp,cc(.0062,.08,(0,.18,B),'Y'),*[cb((.05,.0044,.0105),(0,.1705+i*.0085,.0385)) for i in range(2)],*[cb((.0115,.0044,.02),(0,.1705+i*.0085,.0445)) for i in range(2)]); bar+=[comp]
    bar+=[prof([(.1625,.0195),(.1905,.0212),(.1905,.0236),(.1625,.0236)],.0258,'orange',.0003)]
    join('PBarrel',bar,(0,0,0),g)
    # frame, dust cover, guard
    fr=prof([(-.0335,.0075,.002),(-.0355,.0125,.002),(-.026,.0145),(.134,.0145,.001),(.1365,.010,.002),(.134,-.0015,.004),(.0905,-.0030,.004),(.086,-.030,.012),(.045,-.034,.011),(.0345,-.0205,.004),(.0315,-.016,.003),(.0065,-.1005,.004),(-.0445,-.0985,.006),(-.0435,-.080,.02),(-.0275,-.032,.02),(-.0225,-.011,.010),(-.030,-.0005,.008)],.0262,'polymer',.0030,seg=4,edge=None,angle=50,res=7)
    d=Vector((0,-math.sin(RK),-math.cos(RK)))
    hole=prof([(.0405,-.0055,.003),(.0815,-.0045,.004),(.0790,-.0245,.009),(.0480,-.0272,.009),(.0415,-.0205,.004)],.06,'polyedge',raw=True,res=6)
    well=cb((.0196,.0335,.15),Vector((0,.0085,.012))+d*.07,(-RK,0,0))
    cut(fr,hole,well,*[cb((.04,.0042,.0042),(0,.100+i*.0095,-.0032)) for i in range(4)],cb((.0140,.2,.006),(0,.055,.0150)))
    parts=[fr]
    # grip panels: raised texture + orange inlay
    for sx in(-1,1):
        def gp(y,z): return (y,z)
        pn=prof([(-.0110,-.0185,.004),(.0240,-.0185,.004),(.0045,-.0900,.004),(-.0325,-.0885,.004)],.0030,'rubber',.0008,x=sx*.0133); parts.append(pn)
        for r in range(11):
            for c in range(5):
                z=-.0245-r*.0059; y=-.0045+c*.0062-(-z-.0185)*math.tan(RK)+(.0031 if r%2 else 0)
                if y>.0225-(-z-.0185)*.27 : continue
                b=box((.0016,.0042,.0042),(sx*.0149,y,z),'polyedge',.0006,rot=(PI/4,0,0),seg=1); parts.append(b)
        parts.append(prof([(-.0135,-.0060,.002),(.0290,-.0060,.002),(.0270,-.0140,.002),(-.0125,-.0140,.002)],.0012,'orange',.0004,x=sx*.0131)); parts.append(screw((sx*.0142,-.0055,-.0100),.0026,out=sx)); parts.append(screw((sx*.0142,.0215,-.0100),.0026,out=sx))
        parts.append(cyl(.0024,.0016,(sx*.0134,.099,.0062),'steel','X',.0004,n=14))
    # front strap ridges, controls, mag funnel
    for i in range(9): z=-.040-i*.0060; y=.0300-(-z-.016)*.293; parts.append(box((.0180,.0016,.0018),(0,y+.0003,z),'polyedge',.0005,rot=(-RK,0,0),seg=1))
    parts+=[prof([(.0290,.0110,.0015),(.0600,.0110,.0015),(.0600,.0068,.0015),(.0440,.0050,.0015),(.0290,.0065,.0015)],.0030,'gunmetal',.0007,x=-.0140,edge='gunedge'), cyl(.0044,.0036,(-.0142,.0275,-.0200),'gunmetal','X',.0008,n=20,edge='gunedge'), prof([(-.0220,.0110,.001),(-.0060,.0110,.001),(-.0060,.0060,.001),(-.0190,.0040,.001)],.0032,'gunmetal',.0007,x=-.0140,edge='gunedge')]
    fz=Vector((0,-.0178,-.1000)); fn=box((.0310,.0545,.0100),fz,'orange',.0022,rot=(-.045,0,0),edge='orangedge'); cut(fn,cb((.0200,.0340,.06),fz+Vector((0,-.0005,0)),(-RK,0,0))); parts.append(fn)
    join('PFrame',parts,(0,0,0),g)
    tr=sweep([(0,.0585,.0040),(0,.0580,-.0050),(0,.0600,-.0140),(0,.0650,-.0232)],[.0036,.0036,.0034,.0030],[.0034,.0028,.0024,.0018],'orange'); tb=sweep([(0,.0600,-.0040),(0,.0610,-.0105),(0,.0640,-.0185)],.0011,[.0022,.0026,.0018],'chrome'); join('PTrigger',[tr,tb],(0,.0585,.0040),g)
    hm=prof([(-.0300,.0100,.001),(-.0245,.0085,.001),(-.0290,.0260,.001),(-.0345,.0300,.002),(-.0385,.0270,.002),(-.0345,.0220,.001)],.0060,'gunmetal',.0008,edge='gunedge'); cut(hm,cc(.0022,.02,(0,-.0335,.0255))); join('PHammer',[hm],(0,-.0280,.0105),g)
    # magazine, modelled upright then tilted into the well. origin = seated top
    top=Vector((0,.0085,.0120)); mb=prof([(-.0140,-.002,.002),(.0155,.001,.002),(.0155,-.112),(-.0140,-.112)],.0184,'gunmetal',.0014,edge='gunedge'); cut(mb,cb((.0118,.029,.02),(0,0,.0025)),*[cc(.0017,.05,(0,-.0065,-.030-i*.0125)) for i in range(6)])
    mg=[mb,box((.0236,.0425,.0085),(0,.0005,-.1155),'polymer',.0024,edge='polyedge'),box((.0242,.0200,.0024),(0,.0005,-.1155),'orange',.0006)]
    for i in range(2): mg+=rnd((0,-.001,-.0010-i*.0088))
    for i in range(6): mg.append(cyl(.0016,.0176,(0,-.0065,-.030-i*.0125),'brass','X',0,n=12))
    m=join('PMag',mg,(0,0,0)); m.location=top; m.rotation_euler=(-RK,0,0); attach(m,g)
    empty('PMuzzle',(0,.196,B),g); empty('PPort',(.0125,.052,.037),g)
def rnd(l,sc=1): # cartridge lying along +Y
    x,y,z=l; return [lathe([(.0001,-.0105),(.0043,-.0105),(.0045,-.0100),(.0045,-.0092),(.0039,-.0086),(.0044,-.0078),(.0044,.0062)],l,'brass','Y',16), lathe([(.0043,.0060),(.0042,.0085),(.0032,.0120),(.0016,.0138),(.0001,.0142)],l,'copper','Y',16)]
def casing():
    o=lathe([(.0001,-.0105),(.0043,-.0105),(.0045,-.0100),(.0045,-.0092),(.0039,-.0086),(.0044,-.0078),(.0044,.0085),(.0038,.0085),(.0038,-.006),(.0001,-.006)],(0,0,0),'brass','Y',16); join('Casing',[o])

def grapple():
    g=empty('Gun'); Z=.056
    # receiver
    b=prof([(-.066,.036,.008),(-.074,.070,.010),(-.040,.088,.010),(.115,.090,.008),(.168,.078,.006),(.168,.030,.006),(.120,.018,.008),(.044,.016,.004),(.036,.006,.004),(-.026,.006,.006),(-.036,.022,.008)],.050,'gunmetal',.0042,seg=3,edge='gunedge')
    cut(b,cb((.02,.074,.030),(-.028,.066,.052)),cb((.02,.060,.008),(.028,.070,.066)),*[cb((.02,.0060,.024),(.0265,.050+i*.0125,.044),(-.35,0,0)) for i in range(5)],*[cb((.012,.05,.004),(sx*.0245,-.02,.052+i*.009)) for sx in(-1,1) for i in range(2)]); P=[b]
    # painted shell over the top, with a carry rail and gauge
    sh=prof([(-.050,.066,.003),(-.056,.082,.006),(-.038,.0965,.010),(.030,.1000,.012),(.112,.0985,.008),(.150,.086,.006),(.154,.074,.003),(.090,.0700,.004),(.030,.0700,.006),(.012,.066,.003)],.0585,'orange',.0040,seg=3,edge='orangedge')
    cut(sh,*[cb((.1,.0050,.011),(0,.062+i*.0115,.0865),(-.4,0,0)) for i in range(4)],cb((.020,.080,.010),(0,.040,.1005))); P.append(sh)
    P.append(box((.0185,.078,.004),(0,.040,.0962),'polymer',.001)); P+=[box((.0150,.0055,.0050),(0,.008+i*.0105,.0985),'gunmetal',.0010,edge='gunedge') for i in range(7)]
    rs=prof([(-.034,.095),(-.018,.095),(-.021,.1115,.002),(-.032,.1115,.002)],.026,'polymer',.0012,edge='polyedge'); cut(rs,cb((.009,.04,.012),(0,-.026,.1105))); P.append(rs); P+=[cyl(.0017,.001,(sx*.0085,-.0322,.1060),'oglow','Y',0,n=12) for sx in(-1,1)]
    # launcher: collar, ported shroud, inner tube, coil
    P+=[lathe([(.0300,.160),(.0360,.163),(.0370,.180),(.0345,.188),(.0300,.190)],(0,0,Z),'gunmetal','Y',40,.0010,'gunedge')]
    P+=[pipe(.0185,.0140,.215,(0,.278,Z),'chrome',bevel=.0008)]
    for i in range(3): # three struts
        a=PI/2+i*2*PI/3; c,s=math.cos(a),math.sin(a); st=box((.0150,.190,.0065),(0,.280,0),'gunmetal',.0018,edge='gunedge'); st.matrix_world=Matrix.Translation((c*.0315,.276,Z+s*.0315))@Matrix.Rotation(-(a-PI/2),4,'Y'); apply(st,True); P.append(st)
        ins=box((.0060,.120,.0016),(0,.285,.0036),'orange',.0004); ins.matrix_world=Matrix.Translation((c*.0350,.276,Z+s*.0350))@Matrix.Rotation(-(a-PI/2),4,'Y'); apply(ins,True); P.append(ins)
    vs=[];fs=[];T,k,turns=234,8,9 # energised coil round the tube
    for i in range(T+1):
        t=i/T; a=t*turns*2*PI; c=Vector((math.cos(a)*.0225,.205+t*.142,Z+math.sin(a)*.0225)); tn=Vector((-math.sin(a),.142/(turns*2*PI*.0225),math.cos(a))).normalized(); r=Vector((math.cos(a),0,math.sin(a))); u=tn.cross(r)
        for j in range(k): b_=j*2*PI/k; vs.append(c+r*math.cos(b_)*.0028+u*math.sin(b_)*.0028)
    for i in range(T):
        for j in range(k): fs.append((i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j))
    co=mesh('coil',vs,fs,'cyan'); [setattr(p,'use_smooth',True) for p in co.data.polygons]; P.append(co)
    mz=lathe([(.0205,.360),(.0400,.360),(.0420,.364),(.0420,.382),(.0385,.392),(.0300,.396),(.0205,.396)],(0,0,Z),'orange','Y',48,.0009,'orangedge',closed=True); cut(mz,*[cb((.016,.018,.012),(math.cos(a)*.0420,.392,Z+math.sin(a)*.0420),(0,-a,0)) for a in [PI/4+i*PI/2 for i in range(4)]]); P.append(mz)
    P+=[pipe(.0265,.0200,.010,(0,.392,Z),'steel',bevel=.0008)]
    # gas bottle under the shroud with hose
    bt=lathe([(.0001,.128),(.0100,.129),(.0150,.136),(.0160,.146),(.0160,.236),(.0140,.246),(.0075,.252),(.0075,.262),(.0001,.262)],(0,0,.0020),['steel','orange'],'Y',28,0,ids=[0,0,0,1,0,0,0,0]); P.append(bt); P+=[torus(.0163,.0020,(0,y,.0020),'gunmetal','Y',28,8) for y in(.150,.228)]+[box((.012,.016,.020),(0,y,.0205),'gunmetal',.002,edge='gunedge') for y in(.158,.222)]
    P.append(sweep([(.004,.262,.002),(.010,.278,.000),(.020,.276,.012),(.0245,.255,.024),(.0255,.225,.030),(.0250,.180,.034)],.0034,.0034,'rubber',side=(0,0,1),sub=6,sq=1)); P.append(cyl(.0055,.010,(.0250,.180,.034),'brass','Y',.001,n=6))
    # pressure gauge (left rear) and screws
    P+=[cyl(.0165,.010,(-.0270,-.012,.078-.012),'steel','X',.0015),cyl(.0140,.0012,(-.0322,-.012,.066),'white','X',.0002)]+[box((.0008,.0012,.0034),(-.0330,-.012+math.cos(a)*.0112,.066+math.sin(a)*.0112),'black',0,rot=(a-PI/2,0,0)) for a in [(-.25+q*.25)*PI for q in range(7)]]
    P+=[screw((sx*.0262,y,z),.0034,out=sx) for sx in(-1,1) for y,z in((.152,.040),(.152,.066),(-.052,.058),(.016,.026))]
    P+=[box((.0025,.032,.0050),(.0262,.070,.066),'cyan',.0005)]
    # grip + guard
    RK=math.radians(17); gr=prof([(-.030,.012),(.026,.012),(.0220,-.020,.012),(.0150,-.048,.03),(.0020,-.104,.006),(-.0440,-.100,.008),(-.0420,-.082,.02),(-.0270,-.034,.03),(-.0285,-.004,.01)],.0300,'polymer',.0055,seg=4,angle=50,res=7); P.append(gr)
    for sx in(-1,1): P.append(prof([(-.0200,-.020,.004),(.0125,-.020,.004),(-.0050,-.090,.004),(-.0370,-.088,.004)],.0026,'rubber',.0008,x=sx*.0152)); P+=[box((.0016,.0300,.0022),(sx*.0166,-.0065-(i*.0088+.008)*math.tan(RK),-.028-i*.0088),'polyedge',.0006,rot=(.0,0,0),seg=1) for i in range(7)]
    P.append(box((.0330,.0500,.0120),(0,-.0215,-.1035),'orange',.0035,rot=(-.06,0,0),edge='orangedge'))
    gd=prof([(.0220,.014),(.0900,.018,.004),(.0860,-.0190,.014),(.0300,-.0240,.010),(.0180,-.0150,.003)],.0150,'polymer',.0020,edge='polyedge',res=7); cut(gd,prof([(.0290,.0090,.004),(.0800,.0110,.005),(.0785,-.0125,.010),(.0360,-.0165,.009),(.0270,-.0100,.004)],.05,'polyedge',raw=True,res=7)); P.append(gd)
    join('GunBody',P,parent=g)
    nd=join('Needle',[box((.0009,.0016,.0150),(-.0334,-.012,.0715),'orange',.0003),cyl(.0022,.0016,(-.0334,-.012,.066),'black','X',.0004,n=14)],(-.0334,-.012,.066),g)
    # cable drum on the left: spoked flange, wound cable, crank bolt
    D=(-.0400,.066,.050); dr=[]
    fl=lathe([(.0070,-.0030),(.0400,-.0030),(.0420,-.0010),(.0420,.0010),(.0400,.0030),(.0070,.0030)],(D[0]-.0165,D[1],D[2]),'orange','X',48,.0005,'orangedge',closed=True); cut(fl,*[cc(.0072,.04,(D[0]-.0165,D[1]+math.cos(a)*.0255,D[2]+math.sin(a)*.0255)) for a in [i*PI/3 for i in range(6)]]); dr.append(fl)
    dr.append(lathe([(.0070,-.0020),(.0400,-.0020),(.0415,0),(.0400,.0020),(.0070,.0020)],(D[0]+.0115,D[1],D[2]),'steel','X',48,.0004,closed=True)); dr.append(cyl(.0230,.028,(D[0]-.0025,D[1],D[2]),'gunmetal','X',0))
    for lay in range(2):
        for i in range(8 if lay==0 else 7): dr.append(torus(.0305+lay*.0032,.0018,(D[0]-.0125+i*.0032+(.0016 if lay else 0),D[1],D[2]),'cable','X',36,6))
    dr+=[cyl(.0095,.008,(D[0]-.0210,D[1],D[2]),'steel','X',.0014,n=6),cyl(.0040,.006,(D[0]-.0255,D[1],D[2]),'gunmetal','X',.0008,n=18)]; join('Drum',dr,D,g)
    join('Guide',[torus(.0062,.0020,(-.0320,.126,.052),'chrome','Y',22,8),box((.012,.008,.0060),(-.0260,.126,.044),'gunmetal',.001,edge='gunedge')],(0,0,0),g)
    tr=sweep([(0,.0430,.0140),(0,.0425,.0020),(0,.0450,-.0060),(0,.0490,-.0125)],[.0046,.0046,.0044,.0038],[.0044,.0034,.0028,.0020],'orange'); join('Trigger',[tr],(0,.0430,.0130),g)
    # hook: machined shank, hinge block, four forged claws with barbs
    H=.400; hk=empty('Hook',(0,H,Z),g)
    hb=[lathe([(.0001,-.022),(.0110,-.022),(.0125,-.018),(.0125,.008),(.0150,.012),(.0185,.014),(.0195,.020),(.0195,.036),(.0170,.042),(.0110,.046),(.0085,.060),(.0045,.082),(.0001,.094)],(0,H,Z),['steel','gunmetal','orange'],'Y',36,0,ids=[0,0,0,0,1,1,1,1,0,2,2,2])]
    hb+=[torus(.0197,.0014,(0,H+.024,Z),'cyan','Y',36,6)]+[torus(.0128,.0012,(0,H-.012+i*.006,Z),'gunmetal','Y',28,6) for i in range(3)]
    for i in range(4): a=PI/4+i*PI/2; bb=box((.0120,.0150,.0080),(0,0,0),'gunmetal',.0014,edge='gunedge'); bb.matrix_world=Matrix.Translation((math.cos(a)*.0205,H+.028,Z+math.sin(a)*.0205))@Matrix.Rotation(-(a-PI/2),4,'Y'); apply(bb,True); hb.append(bb)
    join('HookBody',hb,(0,H,Z),hk)
    for i in range(4):
        a=PI/4+i*PI/2; r=Vector((math.cos(a),0,math.sin(a))); t=Vector((-math.sin(a),0,math.cos(a)))
        def L(q,y): return Vector((0,H+y,Z))+r*q
        cl=sweep([L(.0225,.028),L(.0370,.0400),L(.0500,.0600),L(.0550,.0840),L(.0500,.1080),L(.0365,.1280),L(.0240,.1390)],[.0052,.0060,.0062,.0058,.0050,.0034,.0006],[.0050,.0056,.0054,.0050,.0044,.0030,.0006],'steel',side=t,sub=4,sq=1.5)
        ins=sweep([L(.0452,.0420),L(.0572,.0610),L(.0618,.0840),L(.0572,.1050)],.0026,.0016,'orange',side=t,sub=4); bar=sweep([L(.0470,.1040),L(.0380,.1000),L(.0290,.0930)],[.0040,.0030,.0006],[.0040,.0026,.0006],'steel',side=t); pin=cyl(.0032,.0170,(0,0,0),'chrome','X',.0006,n=16); pin.matrix_world=Matrix.Translation(L(.0225,.028))@Matrix.Rotation(-(a-PI/2),4,'Y'); apply(pin,True)
        join('Claw%d'%i,[cl,ins,bar,pin],L(.0225,.028),hk)

def portalgun():
    g=empty('PortalGun'); Z=.060; L=(0,0,Z)
    # white shell with a window cut along the top for the charge tube
    b=lathe([(.0001,-.112),(.026,-.111),(.046,-.100),(.057,-.076),(.0605,-.045),(.0605,.010),(.0575,.058),(.0505,.100),(.0475,.112),(.0001,.112)],L,'white','Y',56,0); cut(b,cb((.036,.118,.060),(0,-.012,Z+.062)),cb((.05,.09,.026),(.066,-.010,Z)),cb((.05,.09,.026),(-.066,-.010,Z))); P=[b]
    P+=[torus(.0600,.0021,(0,y,Z),'black','Y',56,8) for y in(-.030,.040)]+[lathe([(.040,-.118),(.049,-.112),(.050,-.102),(.040,-.098)],L,'gunmetal','Y',48,.001,'gunedge',closed=True)]
    P+=[box((.034,.116,.006),(0,-.012,Z+.034),'gunmetal',.001,edge='gunedge')]+[box((.030,.010,.030),(0,y,Z+.046),'gunmetal',.003,edge='gunedge') for y in(-.066,.044)]
    for sx in(-1,1): P+=[box((.010,.084,.022),(sx*.0480,-.010,Z),'polymer',.003,edge='polyedge')]+[box((.0030,.010,.013),(sx*.0535,-.036+i*.017,Z),'gunmetal',.0008,rot=(-.35,0,0),edge='gunedge') for i in range(4)]
    # neck and ribbed barrel
    P+=[lathe([(.0001,.108),(.0460,.108),(.0440,.128),(.0340,.140),(.0300,.150),(.0300,.215),(.0340,.222),(.0360,.232),(.0340,.240),(.0215,.240),(.0215,.200),(.0001,.200)],L,['polymer'],'Y',48,0)]+[torus(.0310,.0032,(0,.158+i*.0125,Z),'gunmetal','Y',44,8) for i in range(5)]+[pipe(.0365,.0300,.006,(0,.236,Z),'chrome',bevel=.0008)]
    # shoulder mounts for the three claws, cables into the barrel
    for i in range(3):
        a=PI/2+i*2*PI/3; r=Vector((math.cos(a),0,math.sin(a))); t=Vector((-math.sin(a),0,math.cos(a)))
        def Lp(q,y): return Vector((0,y,Z))+r*q
        m=box((.020,.030,.016),(0,0,0),'gunmetal',.0025,edge='gunedge'); m.matrix_world=Matrix.Translation(Lp(.0500,.118))@Matrix.Rotation(-(a-PI/2),4,'Y'); apply(m,True); P.append(m)
        r2=(r+t*.9).normalized(); q=lambda k,y:Vector((0,y,Z))+r2*k; P.append(sweep([q(.050,.085),q(.056,.115),q(.052,.150),q(.038,.180),q(.031,.196)],.0036,.0036,['rubber'],side=t,sub=5,sq=1,n=10))
    RK=math.radians(17); gr=prof([(-.030,.012),(.026,.012),(.0220,-.020,.012),(.0150,-.048,.03),(.0020,-.104,.006),(-.0440,-.100,.008),(-.0420,-.082,.02),(-.0270,-.034,.03),(-.0285,-.004,.01)],.0300,'polymer',.0055,seg=4,angle=50,res=7); P.append(gr)
    for sx in(-1,1): P.append(prof([(-.0200,-.020,.004),(.0125,-.020,.004),(-.0050,-.090,.004),(-.0370,-.088,.004)],.0026,'rubber',.0008,x=sx*.0152))
    P.append(box((.0330,.0500,.0120),(0,-.0215,-.1035),'white',.0035,rot=(-.06,0,0)))
    gd=prof([(.0220,.014),(.0900,.018,.004),(.0860,-.0190,.014),(.0300,-.0240,.010),(.0180,-.0150,.003)],.0150,'white',.0020,res=7); cut(gd,prof([(.0290,.0090,.004),(.0800,.0110,.005),(.0785,-.0125,.010),(.0360,-.0165,.009),(.0270,-.0100,.004)],.05,'polyedge',raw=True,res=7)); P.append(gd)
    P.append(prof([(-.034,.004,.004),(.060,.004,.004),(.074,.016,.004),(-.044,.016,.004)],.038,'polymer',.003,edge='polyedge')); P+=[screw((sx*.0190,y,.010),.0032,out=sx) for sx in(-1,1) for y in(-.02,.045)]
    join('PGBody',P,parent=g)
    join('PGCore',[cyl(.0105,.096,(0,-.012,Z+.050),'cyan','Y',.003,n=28),cyl(.0205,.004,(0,.203,Z),'cyan','Y',.001,n=40)]+[box((.0014,.060,.0032),(sx*.0600,-.005,Z+.022),'cyan',.0003) for sx in(-1,1)],(0,0,0),g)
    tr=sweep([(0,.0430,.0140),(0,.0425,.0020),(0,.0450,-.0060),(0,.0490,-.0125)],[.0046,.0046,.0044,.0038],[.0044,.0034,.0028,.0020],'steel'); join('PGTrigger',[tr],(0,.0430,.0130),g)
    for i in range(3):
        a=PI/2+i*2*PI/3; r=Vector((math.cos(a),0,math.sin(a))); t=Vector((-math.sin(a),0,math.cos(a)))
        def Lc(q,y): return Vector((0,y,Z))+r*q
        c=sweep([Lc(.0560,.112),Lc(.0680,.150),Lc(.0720,.195),Lc(.0680,.238),Lc(.0540,.272),Lc(.0380,.292)],[.0085,.0095,.0090,.0078,.0060,.0022],[.0058,.0062,.0058,.0050,.0040,.0014],'white',side=t,sub=4,sq=1.8); k=sweep([Lc(.0505,.122),Lc(.0615,.155),Lc(.0655,.195),Lc(.0620,.232),Lc(.0500,.262)],[.0060,.0066,.0062,.0052,.0034],.0036,'black',side=t,sub=4); pin=cyl(.0040,.0230,(0,0,0),'steel','X',.0006,n=16); pin.matrix_world=Matrix.Translation(Lc(.0560,.116))@Matrix.Rotation(-(a-PI/2),4,'Y'); apply(pin,True); join('PGClaw%d'%i,[c,k,pin],Lc(.0560,.116),g)
    empty('PGMuzzle',(0,.250,Z),g)
def ak(): # same grip, trigger position and materials as the pistol, so the same hand fits. Origin at the top of the grip.
    g=empty('AK'); B=.046; RK=math.radians(15.5); P=[]
    # stamped receiver with the dimple over the magazine, rivets, long selector lever
    rc=prof([(-.080,.014,.004),(-.082,.0445,.002),(.152,.0445,.001),(.152,.018,.003),(.146,.0085,.004),(-.060,.0060,.004)],.0300,'gunmetal',.0013,edge='gunedge')
    cut(rc,cb((.0245,.0610,.05),(0,.1150,.0050)),cb((.02,.062,.012),(.0135,.079,.0450)),*[prof([(.099,.0205,.003),(.131,.0205,.003),(.131,.0315,.003),(.099,.0315,.003)],.0030,'gunmetal',raw=True,x=sx*.0158) for sx in(-1,1)]); P.append(rc)
    for sx in(-1,1): P+=[cyl(.0023,.0016,(sx*.0152,y,z),'steel','X',.0005,n=14) for y,z in((-.066,.022),(-.066,.036),(-.030,.0135),(.034,.0135),(.143,.024),(.143,.037),(.088,.0135))]
    P+=[prof([(-.030,.0330,.003),(-.022,.0400,.003),(.040,.0300,.002),(.046,.0215,.002),(.040,.0205,.002),(-.020,.0280,.003)],.0024,'gunedge',.0006,x=.0165), cyl(.0056,.0040,(.0168,-.022,.0340),'gunmetal','X',.0008,n=22,edge='gunedge'), box((.0012,.012,.0026),(.0180,.034,.0256),'orange',.0003)]
    # ribbed top cover
    vs=[(-.0146,.0440),(.0146,.0440),(.0146,.0560),(.0096,.0660),(-.0096,.0660),(-.0146,.0560)]; y0,y1=-.078,.113; n=6
    cv=mesh('c',[(x,y0,z) for x,z in vs]+[(x,y1,z) for x,z in vs],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],'gunmetal'); finish(cv,'gunmetal',.0016,3,'gunedge',25)
    cut(cv,cb((.0200,.062,.0240),(.0135,.079,.0500)),*[cb((.05,.0036,.0026),(0,-.056+i*.0125,.0664)) for i in range(8)],cb((.0246,.16,.012),(0,.030,.0450))); P.append(cv)
    P.append(box((.0100,.0080,.0100),(0,-.0815,.0560),'steel',.002)); P+=[box((.0008,.040,.0030),(-.0150,-.030,.0520),'orange',.0003)]
    # rear sight block, leaf and notch (two dots, like the pistol)
    P.append(prof([(.110,.0430),(.110,.0650,.002),(.118,.0745,.003),(.146,.0745,.004),(.160,.0640,.002),(.160,.0360,.002)],.0270,'gunmetal',.0013,edge='gunedge'))
    P.append(box((.0120,.036,.0030),(0,.133,.0765),'steel',.0008)); rs=box((.0200,.0060,.0150),(0,.1170,.0800),'gunmetal',.0008,edge='gunedge'); cut(rs,cb((.0044,.02,.0070),(0,.117,.0860))); P+=[rs]+[cyl(.0013,.0008,(sx*.0058,.1138,.0835),'oglow','Y',0,n=14) for sx in(-1,1)]
    # barrel, gas tube, gas block, cleaning rod
    P+=[cyl(.0078,.310,(0,.300,B),'gunmetal','Y',.001,edge='gunedge'), cyl(.0086,.182,(0,.247,.0680),'gunmetal','Y',.001,edge='gunedge'), cyl(.0018,.150,(0,.372,.0330),'steel','Y',.0005,n=12)]
    P.append(cut(prof([(.322,.0360,.003),(.322,.0780,.003),(.338,.0780,.004),(.360,.0540,.004),(.360,.0360,.003)],.0205,'gunmetal',.0013,edge='gunedge'),*[cc(.0024,.05,(0,.332+i*.008,.0600-i*.006)) for i in range(2)]))
    # orange furniture: swollen lower guard with a palm shelf, vented upper
    lo=loft([((0,.160,.0395),(.0178,.0150),(1,0,0),(0,0,1)),((0,.172,.0385),(.0198,.0170),(1,0,0),(0,0,1)),((0,.215,.0372),(.0212,.0185),(1,0,0),(0,0,1)),((0,.262,.0378),(.0202,.0175),(1,0,0),(0,0,1)),((0,.294,.0395),(.0180,.0150),(1,0,0),(0,0,1))],'orange',32,4,1.9); lo=finish(lo,'orange',.0014,2,'orangedge',50)
    cut(lo,*[cb((.0040,.090,.0042),(sx*.0205,.226,.0445)) for sx in(-1,1)],*[cb((.06,.0030,.0044),(0,.196+i*.012,.0200)) for i in range(6)],cb((.0190,.3,.02),(0,.226,.0575))); P.append(lo)
    up=loft([((0,.166,.0690),(.0142,.0118),(1,0,0),(0,0,1)),((0,.176,.0694),(.0156,.0130),(1,0,0),(0,0,1)),((0,.270,.0694),(.0152,.0126),(1,0,0),(0,0,1)),((0,.284,.0690),(.0138,.0114),(1,0,0),(0,0,1))],'orange',32,3,1.7); up=finish(up,'orange',.0012,2,'orangedge',50); cut(up,*[prof([(.194+i*.024,.0740,.0024),(.208+i*.024,.0740,.0024),(.208+i*.024,.0790,.0024),(.194+i*.024,.0790,.0024)],.06,'grime',raw=True) for i in range(3)]); P.append(up)
    P+=[box((.0385,.0075,.0370),(0,.2975,.0410),'gunmetal',.0022,edge='gunedge'), box((.0300,.0060,.0250),(0,.2885,.0690),'gunmetal',.0020,edge='gunedge'), box((.0390,.0060,.0330),(0,.1575,.0395),'gunmetal',.0020,edge='gunedge')]
    # front sight: tapered tower, ears, cyan post
    fs=prof([(.396,.0350,.003),(.400,.0560,.003),(.4035,.0740,.001),(.4165,.0740,.001),(.4240,.0560,.003),(.4260,.0350,.003)],.0190,'gunmetal',.0013,edge='gunedge'); cut(fs,cc(.0050,.05,(0,.4105,.0635))); P.append(fs)
    P+=[prof([(.4030,.0730),(.4170,.0730),(.4150,.0900,.004),(.4050,.0900,.004)],.0026,'gunmetal',.0006,x=sx*.0082,edge='gunedge') for sx in(-1,1)]+[cyl(.0014,.0130,(0,.4100,.0785),'steel','Z',.0003,n=14),cyl(.0015,.0030,(0,.4100,.0842),'cyan','Z',.0003,n=14)]
    # slanted muzzle brake
    mz=lathe([(.0060,.448),(.0118,.448),(.0126,.452),(.0126,.492),(.0112,.496),(.0060,.496)],(0,0,B),'gunmetal','Y',36,.0007,'gunedge',closed=True); cut(mz,cb((.05,.04,.05),(0,.5085,B+.013),(.62,0,0)),*[cb((.05,.0050,.0060),(0,.464+i*.0100,B+.0045)) for i in range(2)]); P+=[mz,lathe([(.0070,.4400),(.0112,.4405),(.0112,.4475),(.0070,.4480)],(0,0,B),'orange','Y',32,.0005,'orangedge',closed=True)]
    # skeleton stock with an orange butt pad
    st=prof([(-.076,.0420,.002),(-.076,.0100,.002),(-.104,.0050,.010),(-.168,-.0190,.012),(-.262,-.0560,.006),(-.268,.0250,.007),(-.150,.0385,.03)],.0270,'polymer',.0036,seg=4,edge='polyedge',angle=50,res=6); cut(st,prof([(-.138,.0230,.008),(-.150,-.0010,.008),(-.240,-.0340,.008),(-.243,.0120,.008)],.06,'polyedge',raw=True,res=6)); P.append(st)
    P+=[prof([(-.2600,-.0585,.004),(-.2660,.0275,.004),(-.2770,.0265,.005),(-.2715,-.0600,.005)],.0290,'orange',.0024,edge='orangedge')]+[prof([(-.086,.0330,.002),(-.086,.0280,.002),(-.128,.0250,.002),(-.128,.0300,.002)],.0012,'orange',.0004,x=sx*.0136) for sx in(-1,1)]+[screw((sx*.0137,-.098,.0180),.0030,out=sx) for sx in(-1,1)]
    # pistol grip: the same shape and panels as the sidearm
    gr=prof([(-.030,.0085,.002),(.0290,.0085,.002),(.0315,-.016,.003),(.0065,-.1005,.004),(-.0445,-.0985,.006),(-.0435,-.080,.02),(-.0275,-.032,.02),(-.0225,-.011,.010)],.0262,'polymer',.0030,seg=4,angle=50,res=7); P.append(gr)
    for sx in(-1,1):
        P.append(prof([(-.0110,-.0185,.004),(.0240,-.0185,.004),(.0045,-.0900,.004),(-.0325,-.0885,.004)],.0030,'rubber',.0008,x=sx*.0133))
        for r in range(11):
            for c in range(5):
                z=-.0245-r*.0059; y=-.0045+c*.0062-(-z-.0185)*math.tan(RK)+(.0031 if r%2 else 0)
                if y>.0225-(-z-.0185)*.27 : continue
                P.append(box((.0016,.0042,.0042),(sx*.0149,y,z),'polyedge',.0006,rot=(PI/4,0,0),seg=1))
        P.append(prof([(-.0135,-.0040,.002),(.0290,-.0040,.002),(.0275,-.0120,.002),(-.0125,-.0120,.002)],.0012,'orange',.0004,x=sx*.0131)); P.append(screw((sx*.0142,.0075,-.0080),.0026,out=sx))
    P.append(box((.0290,.0545,.0080),(0,-.0185,-.1000),'orange',.0022,rot=(-.045,0,0),edge='orangedge'))
    # trigger guard and magazine catch
    gd=prof([(.0260,.0100),(.0860,.0100),(.0860,-.0060,.003),(.0820,-.0290,.010),(.0440,-.0330,.010),(.0290,-.0190,.004)],.0135,'gunmetal',.0010,edge='gunedge',res=7); cut(gd,prof([(.0340,.0055,.002),(.0825,.0055,.002),(.0825,-.0060,.003),(.0790,-.0250,.008),(.0465,-.0290,.008),(.0345,-.0190,.004)],.05,'gunmetal',raw=True,res=7)); P.append(gd)
    P.append(prof([(.0830,.0060),(.0880,.0060),(.0890,-.0150,.002),(.0850,-.0235,.002),(.0810,-.0215,.002)],.0110,'gunedge',.0008))
    join('AKBody',P,(0,0,0),g)
    tr=sweep([(0,.0585,.0040),(0,.0580,-.0050),(0,.0600,-.0140),(0,.0650,-.0232)],[.0036,.0036,.0034,.0030],[.0034,.0028,.0024,.0018],'orange'); join('AKTrigger',[tr],(0,.0585,.0040),g)
    # bolt carrier with the charging handle on the right
    bl=box((.0150,.0600,.0150),(.0066,.0790,.0515),'chrome',.0018); cut(bl,cb((.01,.012,.006),(.0140,.066,.0545)),*[cb((.004,.0016,.03),(.0148,.090+i*.0045,.0515)) for i in range(3)])
    join('AKBolt',[bl,cyl(.0040,.0240,(.0245,.0980,.0490),'gunmetal','X',.001,n=20,edge='gunedge'),lathe([(.0001,.0330),(.0052,.0335),(.0064,.0355),(.0064,.0400),(.0050,.0425),(.0001,.0430)],(0,.0980,.0490),'orange','X',24,.0005,'orangedge')],(0,0,0),g)
    # curved magazine, hung from its front lug (origin), ribs following the curve
    R,cy,z0,A=.255,.115+.255,.0130,.66
    def at(r,a): return (cy-r*math.cos(a), z0-r*math.sin(a))
    N=14; mb=prof([at(R-.0285,A*i/N) for i in range(N+1)]+[at(R+.0285,A*(N-i)/N) for i in range(N+1)],.0232,'gunmetal',.0016,edge='gunedge',angle=30); mg=[mb]
    for sx in(-1,1):
        for q in(-.0165,-.0010,.0145): mg.append(sweep([(sx*.0118,*at(R+q,.17+(A-.23)*i/6)) for i in range(7)],[.0004]+[.0014]*5+[.0004],[.0008]+[.0026]*5+[.0008],'gunedge' if q==-.0010 else 'gunmetal',sub=3,n=10))
    e=at(R,A+.013); mg.append(box((.0270,.0640,.0085),(0,*e),'orange',.0022,rot=(A,0,0),edge='orangedge')); mg+=[box((.0246,.0050,.0120),(0,*at(R-.0300,.05)),'gunmetal',.0010,edge='gunedge')]
    for i in range(2): mg+=rnd((0,.1165+i*.0008,.0165-i*.0080))
    join('AKMag',mg,(0,.1440,.0130),g)
    empty('AKMuzzle',(0,.496,B),g); empty('AKPort',(.0180,.078,.0540),g)
def arcshell(ro,ri,a0,a1,y0,y1,m,cx=0,cz=0,n=22,bevel=.0012,edge=None): # a slice of a tube wall, angles from +X toward +Z
    A=[a0+(a1-a0)*i/n for i in range(n+1)]; sec=[(cx+math.cos(a)*ro,cz+math.sin(a)*ro) for a in A]+[(cx+math.cos(a)*ri,cz+math.sin(a)*ri) for a in reversed(A)]; k=len(sec)
    vs=[(x,y0,z) for x,z in sec]+[(x,y1,z) for x,z in sec]; fs=[(i,(i+1)%k,(i+1)%k+k,i+k) for i in range(k)]
    for off in(0,k): fs+=[(off+i,off+i+1,off+k-2-i,off+k-1-i) for i in range(n)]
    return finish(mesh('arc',vs,fs,m),m,bevel,2,edge,40)
def rocket(): # flies along +Y, origin in the middle
    P=[lathe([(.0001,.1080),(.0030,.1078),(.0044,.1050),(.0044,.0985),(.0062,.0960),(.0130,.0850),(.0195,.0690),(.0238,.0500),(.0252,.0330)],(0,0,0),['steel','orange'],'Y',36,0,ids=[0,0,0,0,1,1,1,1])]
    P+=[lathe([(.0252,.0330),(.0262,.0322),(.0262,.0270),(.0252,.0262)],(0,0,0),'gunmetal','Y',36,.0004,'gunedge'), lathe([(.0250,.0264),(.0250,.0060)],(0,0,0),'white','Y',36,0), lathe([(.0251,.0060),(.0251,.0020)],(0,0,0),'orange','Y',36,0), lathe([(.0250,.0020),(.0250,-.0360),(.0236,-.0440),(.0150,-.0620),(.0136,-.0660),(.0136,-.0840)],(0,0,0),'gunmetal','Y',36,0)]
    P+=[lathe([(.0110,-.0840),(.0152,-.0820),(.0170,-.0960),(.0150,-.0985),(.0110,-.0880)],(0,0,0),'steel','Y',32,.0004,closed=True), cyl(.0108,.004,(0,-.0855,0),'oglow','Y',0,n=24)]
    for i in range(4):
        a=PI/4+i*PI/2; f=prof([(-.0480,.0120),(-.0600,.0330,.002),(-.0900,.0355,.003),(-.0930,.0120)],.0026,'orange',.0007,edge='orangedge'); f.matrix_world=Matrix.Rotation(a,4,'Y'); apply(f,True); P.append(f)
        w=box((.0046,.0260,.0014),(0,0,.0252),'gunedge',.0004); w.matrix_world=Matrix.Rotation(a+PI/4,4,'Y')@Matrix.Translation((0,-.0170,.0252)); apply(w,True); P.append(w)
    P+=[box((.0100,.0110,.0010),(0,.0165,.0250),'black',.0002)]
    join('Rocket',P)
def launcher(): # shoulder tube loaded from the top. Same grip as the other guns.
    g=empty('Launcher'); Z=.078; L=(0,0,Z); P=[]
    t=lathe([(.0385,-.2500),(.0460,-.2500),(.0460,.4000),(.0385,.4000)],L,'gunmetal','Y',64,.0010,'gunedge',closed=True)
    cut(t,cb((.0720,.2140,.0600),(0,.0780,Z+.0390)),*[cb((.0400,.1120,.0120),(sx*.0450,.0780,Z-.0060)) for sx in(-1,1)]); P.append(t)
    P.append(cyl(.0384,.003,(0,-.0330,Z),'grime','Y',0)) # breech wall
    # breech rim, collars, muzzle and exhaust bell
    P+=[box((.0052,.2200,.0080),(sx*.0372,.0780,Z+.0110),'gunmetal',.0014,edge='gunedge') for sx in(-1,1)]
    P+=[lathe([(.0455,y-w),(.0505,y-w*.8),(.0505,y+w*.8),(.0455,y+w)],L,m,'Y',64,.0008,e,closed=False) if False else pipe(.0506,.0452,w*2,(0,y,Z),m,bevel=.0014,n=64,edge=e) for y,w,m,e in((-.0420,.0085,'gunmetal','gunedge'),(.1980,.0085,'gunmetal','gunedge'),(-.1750,.0060,'gunmetal','gunedge'),(.2950,.0040,'orange','orangedge'),(.3090,.0040,'orange','orangedge'))]
    P+=[lathe([(.0385,.3860),(.0500,.3860),(.0560,.3960),(.0560,.4240),(.0520,.4320),(.0400,.4320)],L,'orange','Y',64,.0012,'orangedge',closed=True), pipe(.0415,.0385,.036,(0,.4150,Z),'grime',n=64), cyl(.0384,.002,(0,.2100,Z),'grime','Y',0)]
    P+=[lathe([(.0385,-.2440),(.0500,-.2440),(.0500,-.2560),(.0440,-.2640),(.0480,-.2840),(.0620,-.3260),(.0585,-.3290),(.0440,-.2860),(.0385,-.2640)],L,'gunmetal','Y',64,.0009,'gunedge',closed=True), pipe(.0523,.0470,.007,(0,-.2500,Z),'orange',n=64,edge='orangedge'), cyl(.0384,.002,(0,-.2400,Z),'grime','Y',0)]
    for i in range(8): a=i*PI/4+PI/8; f=box((.0040,.0400,.0040),(0,0,0),'gunedge',.0008); f.matrix_world=Matrix.Translation((math.cos(a)*.0530,-.2960,Z+math.sin(a)*.0530))@Matrix.Rotation(-(a-PI/2),4,'Y')@Matrix.Rotation(-.32,4,'X'); apply(f,True); P.append(f)
    # painted panels and small print
    for sx in(-1,1):
        c=PI/2-sx*PI/2; P+=[arcshell(.0472,.0450,c-.42,c+.42,-.160,-.056,'orange',cz=Z,edge='orangedge'), arcshell(.0470,.0450,c-.30,c+.30,.214,.283,'polymer',cz=Z,edge='polyedge')]
        P+=[box((.0012,.0050,.0180),(sx*.0474,.228+i*.0120,Z),'orange',.0003,rot=(.5,0,0)) for i in range(4)]+[screw((sx*.0478,y,Z),.0026,out=sx) for y in(-.150,-.066)]
    P+=[box((.0220,.140,.0040),(0,-.1080,Z+.0465),'polymer',.0010,edge='polyedge')]+[box((.0180,.0060,.0050),(0,-.166+i*.0130,Z+.0495),'gunmetal',.0010,edge='gunedge') for i in range(10)]
    # spine under the tube, joining grip, trigger and foregrip
    sp=prof([(-.0700,.0290,.004),(-.0560,.0085,.006),(.0880,.0085,.004),(.1000,.0130,.006),(.1850,.0130,.006),(.2050,.0300,.004)],.0300,'polymer',.0030,seg=3,edge='polyedge',res=6); cut(sp,*[cb((.05,.0050,.0050),(0,.112+i*.0115,.0135)) for i in range(2)]); P.append(sp)
    P+=[prof([(-.0520,.0240,.003),(-.0460,.0150,.003),(.0800,.0150,.003),(.0740,.0240,.003)],.0318,'orange',.0008,edge='orangedge')]+[screw((sx*.0164,y,.0195),.0028,out=sx) for sx in(-1,1) for y in(-.036,.062)]
    # grip, panels, guard: same as the pistol and the rifle
    P.append(prof([(-.030,.0110,.002),(.0290,.0110,.002),(.0315,-.016,.003),(.0065,-.1005,.004),(-.0445,-.0985,.006),(-.0435,-.080,.02),(-.0275,-.032,.02),(-.0225,-.011,.010)],.0262,'polymer',.0030,seg=4,angle=50,res=7)); RK=math.radians(15.5)
    for sx in(-1,1):
        P.append(prof([(-.0110,-.0185,.004),(.0240,-.0185,.004),(.0045,-.0900,.004),(-.0325,-.0885,.004)],.0030,'rubber',.0008,x=sx*.0133))
        for r in range(11):
            for c in range(5):
                z=-.0245-r*.0059; y=-.0045+c*.0062-(-z-.0185)*math.tan(RK)+(.0031 if r%2 else 0)
                if y>.0225-(-z-.0185)*.27: continue
                P.append(box((.0016,.0042,.0042),(sx*.0149,y,z),'polyedge',.0006,rot=(PI/4,0,0),seg=1))
        P.append(prof([(-.0135,-.0040,.002),(.0290,-.0040,.002),(.0275,-.0120,.002),(-.0125,-.0120,.002)],.0012,'orange',.0004,x=sx*.0131))
    P.append(box((.0290,.0545,.0080),(0,-.0185,-.1000),'orange',.0022,rot=(-.045,0,0),edge='orangedge'))
    gd=prof([(.0260,.0120),(.0900,.0120),(.0880,-.0060,.003),(.0820,-.0290,.010),(.0440,-.0330,.010),(.0290,-.0190,.004)],.0135,'gunmetal',.0010,edge='gunedge',res=7); cut(gd,prof([(.0340,.0055,.002),(.0825,.0055,.002),(.0825,-.0060,.003),(.0790,-.0250,.008),(.0465,-.0290,.008),(.0345,-.0190,.004)],.05,'gunmetal',raw=True,res=7)); P.append(gd)
    # foregrip with finger swells
    P.append(loft([((0,.150,.0180),(.0165,.0200),(1,0,0),(0,1,0)),((0,.150,.0020),(.0145,.0165),(1,0,0),(0,1,0)),((0,.149,-.0180),(.0155,.0180),(1,0,0),(0,1,0)),((0,.147,-.0400),(.0145,.0165),(1,0,0),(0,1,0)),((0,.145,-.0620),(.0158,.0185),(1,0,0),(0,1,0)),((0,.143,-.0780),(.0168,.0200),(1,0,0),(0,1,0))],'rubber',28,4,1.5)); P.append(box((.0360,.0420,.0080),(0,.1425,-.0800),'orange',.0022,edge='orangedge')); P+=[box((.0170,.0026,.0034),(0,.1665-i*.0010,-.006-i*.0125),'polyedge',.0008,seg=1) for i in range(6)]
    # shoulder pad
    P.append(prof([(-.2280,.0330,.004),(-.2200,.0100,.010),(-.1500,.0140,.010),(-.1180,.0330,.004)],.0520,'rubber',.0060,seg=4,edge=None,angle=50)); P+=[box((.0540,.0030,.0030),(0,-.206+i*.0150,.0120+i*.0006),'polyedge',.0008,seg=1) for i in range(5)]
    # side sight: bracket, hood, glass, dot
    X=-.0660; S=Z+.0560
    P+=[box((.0320,.0260,.0080),(-.0530,.1350,Z+.0230),'gunmetal',.0016,edge='gunedge'),box((.0090,.0220,.0260),(X,.1350,Z+.0300),'gunmetal',.0016,edge='gunedge')]
    P+=[lathe([(.0185,.1180),(.0222,.1180),(.0230,.1210),(.0230,.1500),(.0218,.1530),(.0185,.1530)],(X,0,S),'gunmetal','Y',44,.0008,'gunedge',closed=True), pipe(.0236,.0224,.0060,(X,.1360,S),'orange',n=44,edge='orangedge'), cyl(.0184,.0008,(X,.1400,S),'glass','Y',0,n=36), box((.0060,.0140,.0070),(X,.1330,S+.0250),'gunmetal',.0014,edge='gunedge')]
    P.append(sweep([(X+.004,.124,Z+.022),(X+.010,.100,Z+.004),(-.0500,.060,Z-.020),(-.0420,.020,Z-.034),(-.0200,-.010,Z-.052)],.0028,.0028,'rubber',side=(0,0,1),sub=5,sq=1,n=10))
    join('LBody',P,(0,0,0),g)
    join('LDot',[torus(.0050,.0005,(X,.1392,S),'cyan','Y',28,6),cyl(.0011,.0006,(X,.1392,S),'cyan','Y',0,n=12)],(0,0,0),g)
    join('LLight',[box((.0010,.0300,.0036),(sx*.0402,.0780,Z+.0110),'cyan',.0003) for sx in(-1,1)]+[pipe(.0510,.0500,.0030,(0,.1980,Z),'cyan',bevel=.0003,n=64)],(0,0,0),g)
    # spring lid, hinged on the right
    H=(.0375,.0780,Z+.0165); q=math.radians(24); lid=[arcshell(.0476,.0420,q,PI-q,-.0275,.1835,'gunmetal',cz=Z,n=26,edge='gunedge'), arcshell(.0494,.0470,math.radians(52),math.radians(128),.0020,.1540,'orange',cz=Z,edge='orangedge')]
    cut(lid[1],*[cb((.05,.0060,.02),(0,.030+i*.0320,Z+.0500),(0,0,.5)) for i in range(4)])
    lid+=[box((.0100,.0420,.0050),(-.0440,.0780,Z+.0220),'steel',.0014,rot=(0,-.45,0))]+[cyl(.0044,.0360,(H[0]+.0040,y,H[2]),'steel','Y',.0008,n=18) for y in(-.0060,.0780,.1620)]+[box((.0200,.0060,.0060),(0,y,Z+.0500),'gunmetal',.0014,edge='gunedge') for y in(-.0140,.1700)]
    join('LLid',lid,(H[0]+.0040,.0780,H[2]),g)
    tr=sweep([(0,.0585,.0060),(0,.0580,-.0050),(0,.0600,-.0140),(0,.0650,-.0232)],[.0036,.0036,.0034,.0030],[.0034,.0028,.0024,.0018],'orange'); join('LTrigger',[tr],(0,.0585,.0040),g)
    empty('LSeat',(0,.0780,Z-.0060),g); empty('LMuzzle',(0,.440,Z),g); empty('LRear',(0,-.335,Z),g)
def plasma(): # plasma cannon. The outline is a friend's Blender model (its units are times .06), rebuilt so it can be held, fired and reloaded
    g=empty('Plasma'); P=[]; Z=.0575; K=.06
    def f(x,z,*r): return ((x-2.43)*K,(z-2.26)*K+.0105,*r)
    # rear cage: one solid ring instead of six loose bars, open on both sides so the core can go in and out
    ring=prof([f(-1.88,1.51,.004),f(.24,1.51,.003),f(1.70,2.36),f(1.70,3.74),f(.24,4.52,.003),f(-1.88,4.52,.004)],.0310,'plate',raw=True,res=4)
    cut(ring,prof([f(-1.40,1.98,.003),f(.10,1.98,.004),f(1.22,2.64,.003),f(1.22,3.46,.003),f(.10,4.05,.004),f(-1.40,4.05,.003)],.06,'plate',raw=True,res=4),tidy=False)
    cs=[]
    for sx in(-1,1): # mitre grooves at the corners, and a sunk panel down the back post for the light strips
        cs+=[cb((.0024,.0016,.0400),(sx*.0155,*f(.17,4.30)),(.30,0,0)),cb((.0024,.0016,.0400),(sx*.0155,*f(.17,1.73)),(-.30,0,0)),cb((.0036,.0186,.1180),(sx*.0155,*f(-1.64,3.015)))]
    cut(ring,*cs,tidy=False); finish(ring,'plate',.0020,3,'plateedge',30); P.append(ring)
    for sx in(-1,1):
        P+=[box((.0020,.0170,.1160),(sx*.0134,*f(-1.64,3.015)),'plate2',.0006,edge='plate2edge')]+[screw((sx*.0158,*f(x,z)),.0026,out=sx) for x,z in((-.95,4.29),(-.95,1.74))]
        P+=[box((.0016,.0300,.0034),(sx*.0156,*f(-.42,4.29)),'orange',.0005,edge='orangedge'),box((.0016,.0300,.0034),(sx*.0156,*f(-.42,1.74)),'orange',.0005,edge='orangedge')]
    # shoulder pad on the back
    P.append(prof([(-.2700,-.0290,.004),(-.2580,-.0330,.002),(-.2580,.1440,.002),(-.2700,.1400,.004),(-.2660,.0560,.02)],.0340,'butt',.0030,seg=3,angle=50)); P+=[box((.0350,.0020,.0030),(0,-.2674,-.0140+i*.0120),'polyedge',.0006,seg=1) for i in range(13) if i not in(5,6,7)]
    # seats for the core: a motor cup below, the clamp's guide above
    yc=-.1460; P+=[lathe([(.0001,f(0,1.98)[1]-.001),(.0150,f(0,1.98)[1]-.001),(.0150,.0010),(.0110,.0036),(.0060,.0036),(.0060,.0020),(.0001,.0020)],(0,yc,0),'plate2','Z',36,.0006,'plate2edge'), lathe([(.0072,.1160),(.0140,.1160),(.0140,.1130),(.0110,.1095),(.0072,.1095)],(0,yc,0),'plate2','Z',36,.0005,'plate2edge',closed=True), lathe([(.0072,.1440),(.0135,.1440),(.0135,.1485),(.0115,.1510),(.0072,.1510)],(0,yc,0),'plate2','Z',36,.0005,'plate2edge',closed=True)]
    # neck: dark block with cooling slots, the shot counter on both sides
    n=box((.0560,.0580,.0860),(0,*f(1.70,3.05)),'plate2',.0040,seg=3,edge='plate2edge'); cut(n,*[cb((.0060,.0340,.0034),(sx*.0290,*f(1.62,z))) for sx in(-1,1) for z in(2.56,2.70,3.40,3.54)],*[cb((.0040,.0420,.0230),(sx*.0290,*f(1.66,3.05))) for sx in(-1,1)]); P.append(n)
    P+=[box((.0300,.0090,.0030),(0,-.0560+i*.0140,.1015),'gunmetal',.0010,edge='gunedge') for i in range(2)]
    # barrel: a square tube, hollow at the front
    y0,y1=f(1.93,0)[0],f(10.98,0)[0]; b=prof([(y0,.0110),(y1,.0110),(y1,.1040),(y0,.1040)],.0560,'plate2',.0030,seg=3,edge='plate2edge')
    cut(b,cb((.0330,.1500,.0640),(0,y1,Z)),*[cb((.0080,.4720,.0076),(sx*.0290,(y0+y1)/2-.012,Z)) for sx in(-1,1)],*[cb((.0100,.0050,.0260),(sx*.0280,y1-.030-i*.0110,z)) for sx in(-1,1) for i in range(3) for z in(.0330,.0820)]); P.append(b)
    # lower plates, with the step near the front
    for sx in(-1,1):
        P.append(prof([f(1.92,2.30,.002),f(10.86,2.30,.002),f(10.86,2.50,.002),f(8.35,2.50,.002),f(8.02,2.74,.002),f(1.92,2.74,.002)],.0050,'plate',.0012,x=sx*.0298,edge='plateedge'))
        P+=[prof([f(8.55,2.585),f(10.40,2.585),f(10.40,2.655),f(8.62,2.655)],.0014,'orange',.0003,x=sx*.0283,edge='orangedge')]+[screw((sx*.0324,*f(x,2.52)),.0024,out=sx) for x in(2.4,5.0,7.6)]
    # muzzle collar
    c=box((.0640,.0170,.1010),(0,y1-.0050,Z),'plate2',.0030,seg=3,edge='plate2edge'); cut(c,cb((.0400,.06,.0730),(0,y1,Z))); P.append(c); c=box((.0410,.0120,.0740),(0,y1-.0050,Z),'gunmetal',.0006,edge='gunedge'); cut(c,cb((.0350,.06,.0670),(0,y1,Z))); P.append(c)
    o=box((.0630,.0046,.1000),(0,y1-.0176,Z),'orange',.0010,edge='orangedge'); cut(o,cb((.0520,.02,.0890),(0,y1-.0190,Z))); P.append(o)
    # focusing blades inside the muzzle
    for i in range(3): r=box((.0350,.0040,.0660),(0,y1-.0220-i*.0170,Z),'gunmetal',.0006,edge='gunedge'); cut(r,cb((.0250-i*.0025,.02,.0500-i*.0050),(0,y1-.0220-i*.0170,Z))); P.append(r)
    P.append(box((.0340,.0020,.0650),(0,y1-.0730,Z),'grime',0))
    # the same grip as the other guns, so the same hand fits
    P.append(prof([(-.030,.0130,.002),(.0290,.0130,.002),(.0315,-.016,.003),(.0065,-.1005,.004),(-.0445,-.0985,.006),(-.0435,-.080,.02),(-.0275,-.032,.02),(-.0225,-.011,.010)],.0262,'polymer',.0030,seg=4,angle=50,res=7)); RK=math.radians(15.5)
    for sx in(-1,1):
        P.append(prof([(-.0110,-.0185,.004),(.0240,-.0185,.004),(.0045,-.0900,.004),(-.0325,-.0885,.004)],.0030,'rubber',.0008,x=sx*.0133))
        for r in range(11):
            for q in range(5):
                z=-.0245-r*.0059; y=-.0045+q*.0062-(-z-.0185)*math.tan(RK)+(.0031 if r%2 else 0)
                if y>.0225-(-z-.0185)*.27: continue
                P.append(box((.0016,.0042,.0042),(sx*.0149,y,z),'polyedge',.0006,rot=(PI/4,0,0),seg=1))
        P.append(prof([(-.0135,-.0040,.002),(.0290,-.0040,.002),(.0275,-.0120,.002),(-.0125,-.0120,.002)],.0012,'orange',.0004,x=sx*.0131))
    # the loop: bottom bar and slanted front strut. It doubles as the trigger guard, and the strut is the front handle
    lp=prof([(-.0500,-.0930,.003),(-.0100,-.0930),(.0940,-.0930,.004),(.1440,.0130),(.1760,.0130),(.1140,-.1170,.004),(-.0480,-.1080,.004)],.0240,'plate',.0026,seg=3,edge='plateedge',angle=30); P.append(lp)
    P.append(prof([(.1460,.0125),(.1740,.0125),(.1700,.0050),(.1424,.0050)],.0290,'gunmetal',.0012,edge='gunedge'))
    d=Vector((0,.0560,.1160)).normalized(); up=Vector((0,.0560,.1160)); mid=Vector((0,.1310,-.0480)); lean=math.atan2(.0560,.1160)
    P.append(box((.0270,.0318,.0880),mid,'polymer',.0060,rot=(-lean,0,0),seg=3))
    for i in range(7): q=mid+d*(-.036+i*.012); P.append(box((.0302,.0350,.0108),q,'rubber',.0040,rot=(-lean,0,0),seg=3))
    P+=[box((.0256,.0300,.0036),(0,.0420,-.1010),'orange',.0012,edge='orangedge')]
    join('PlBody',P,(0,0,0),g)
    # light: strips on the post, slots in the neck, the strut and the far end of the muzzle
    G=[box((.0022,.0036,.1040),(sx*.0146,*f(-1.64,3.015)),'pglow',.0006) for sx in(-1,1)]+[box((.0110,.0020,.1000),(0,*f(-1.395,3.015)),'pglow',.0006)]
    G+=[box((.0020,.0330,.0024),(sx*.0268,*f(1.62,z)),'pglow',.0003) for sx in(-1,1) for z in(2.56,2.70,3.40,3.54)]+[box((.0250,.0040,.0030),(0,*q),'pglow',.0004,rot=(-lean,0,0)) for q in((.1062,-.1000),)]
    G+=[torus(.0100,.0012,(0,yc,.0036),'pglow','Z',32,8),torus(.0104,.0012,(0,yc,.1094),'pglow','Z',32,8),box((.0300,.0016,.0560),(0,y1-.0715,Z),'pglow',.0004)]
    gl=box((.0366,.0026,.0696),(0,y1-.0135,Z),'pglow',.0004); G.append(cut(gl,cb((.0316,.02,.0646),(0,y1-.0135,Z)),tidy=False))
    join('PlGlow',G,(0,0,0),g)
    join('PlLine',[box((.0024,.4700,.0050),(sx*.0262,(y0+y1)/2-.012,Z),'pline',.0008) for sx in(-1,1)],(0,0,0),g)
    # four lights that count the shots
    for i in range(4): join('PlPip%d'%i,[box((.0016,.0066,.0150),(sx*.0268,f(1.66,0)[0]+(i-1.5)*.0098,Z),'pline',.0008) for sx in(-1,1)],(0,0,0),g)
    # top cover: slides back with every shot
    t=prof([f(1.86,3.30,.002),f(10.62,3.30,.002),f(10.62,3.86,.003),f(1.86,3.86,.003)],.0650,'plate',.0026,seg=3,edge='plateedge'); cut(t,cb((.0572,.7,.0620),(0,.2,.1052-.0310)),cb((.0160,.4800,.0060),(0,(y0+y1)/2-.010,.1068)),*[cb((.0100,.0300,.0050),(sx*.0330,.330+i*.0420,.0860)) for sx in(-1,1) for i in range(3)])
    T=[t]+[box((.0190,.0120,.0052),(0,y,.1084),'gunmetal',.0014,edge='gunedge') for y in(.0100,.2420,.4740)]+[screw((sx*.0327,y,.0900),.0024,out=sx) for sx in(-1,1) for y in(-.010,.120,.250)]
    join('PlSlide',T,(0,0,0),g); join('PlTop',[box((.0110,.4740,.0052),(0,(y0+y1)/2-.010,.1074),'pline',.0014)],(0,0,0),bpy.data.objects['PlSlide'])
    # clamp on top of the cage: pull it up and the core is free
    join('PlPin',[cyl(.0070,.0480,(0,yc,.1345),'chrome','Z',.0010,n=28), lathe([(.0001,.1040),(.0086,.1040),(.0104,.1062),(.0104,.1100),(.0070,.1112)],(0,yc,0),'steel','Z',32,.0004,'gunedge'), lathe([(.0060,.1560),(.0150,.1560),(.0168,.1582),(.0168,.1640),(.0145,.1668),(.0001,.1672)],(0,yc,0),'orange','Z',36,.0008,'orangedge')]+[box((.0024,.0024,.0070),(math.cos(a)*.0166,yc+math.sin(a)*.0166,.1610),'orange',.0006,rot=(0,0,a)) for a in [i*PI/6 for i in range(12)]],(0,yc,.1345),g)
    tr=sweep([(0,.0585,.0120),(0,.0580,-.0050),(0,.0600,-.0140),(0,.0650,-.0232)],[.0036,.0036,.0034,.0030],[.0034,.0028,.0024,.0018],'orange'); join('PlTrigger',[tr],(0,.0585,.0080),g)
    # the core: a ball of plasma between two caps. Spins on its pins
    core=empty('PlCore',(0,yc,.0544),g); O=(0,yc,.0544); R=.0480
    caps=[]
    for s in(-1,1): caps+=[lathe([(.0165,s*.0432),(.0172,s*.0448),(.0150,s*.0478),(.0090,s*.0500),(.0001,s*.0502)],O,'gunmetal','Z',36,.0004,'gunedge'), torus(.0163,.0011,(O[0],O[1],O[2]+s*.0446),'orange','Z',36,8)]
    caps+=[sweep([(math.cos(a)*math.cos(e)*.0486,yc+math.sin(a)*math.cos(e)*.0486,.0544+math.sin(e)*.0486) for e in [(-1.16+i*2.32/10) for i in range(11)]],.0022,.0012,'plate2edge',side=(-math.sin(a),math.cos(a),0),sub=2,sq=1.4,n=8) for a in(0,PI*2/3,PI*4/3)]
    join('PlCaps',caps,O,core); bpy.ops.mesh.primitive_uv_sphere_add(radius=R,segments=48,ring_count=28,location=O); q=C().object; apply(q); finish(q,'pball'); join('PlBall',[q],O,core)
    empty('PlMuzzle',(0,y1+.012,Z),g)
def railgun(): # two long rails with a rack of coils between them. Same grip as the other guns. The top rail is hinged at the receiver: it opens for the reload
    g=empty('Railgun'); P=[]; Z=.0570; YH=.1480; Y1=.5400; ZB=.0205; ZT=.0935
    # receiver: a boxy shell with a pocket on each side
    r=prof([(-.1000,.0120,.004),(.0700,.0120,.004),(.0860,-.0020,.004),(.1500,-.0020,.003),(.1500,.1060,.003),(.1360,.1140,.004),(-.0700,.1140,.006),(-.1000,.0980,.004)],.0620,'olive',raw=True)
    cut(r,*[prof([(-.0560,.0400,.003),(.1400,.0400,.003),(.1400,.0740,.003),(-.0420,.0740,.003)],.0340,'olive',raw=True,x=sx*.0310,res=3) for sx in(-1,1)],*[cb((.0060,.0640,.0070),(sx*.0310,y,.0930)) for sx in(-1,1) for y in(.0940,.0110)],*[cb((.0060,.0700,.0060),(sx*.0310,-.0100,.0260)) for sx in(-1,1)],cb((.0190,.1040,.0140),(0,-.0220,.1140)),tidy=False)
    finish(r,'olive',.0022,3,'oliveedge',30); P.append(r)
    for sx in(-1,1): # in the pocket: a ribbed coolant tube behind a zig-zag truss
        x=sx*.0165; P+=[cyl(.0105,.1900,(x,.0460,.0570),'black','Y',.0010,n=22)]+[torus(.0105,.0019,(x,-.0450+i*.0083,.0570),'rubber','Y',16,5) for i in range(23) if i not in(7,15)]
        P+=[cyl(.0128,.0100,(x,y,.0570),'railm','Y',.0012,n=22,edge='railedge') for y in(.0130,.0800)]
        q=[(-.0520,.0400),(-.0180,.0760),(.0160,.0390),(.0560,.0770),(.0960,.0380),(.1440,.0780)]
        for a,b in zip(q,q[1:]): L=math.hypot(b[0]-a[0],b[1]-a[1]); P.append(box((.0046,L+.004,.0070),(sx*.0306,(a[0]+b[0])/2,(a[1]+b[1])/2),'olive',.0009,rot=(math.atan2(b[1]-a[1],b[0]-a[0]),0,0),seg=2,edge='oliveedge'))
        P+=[box((.0020,.0030,.0080),(sx*.0332,a[0],a[1]),'ink',.0004,seg=1) for a in q[1:5]]+[screw((sx*.0314,y,z),.0030,out=sx) for y in(-.0880,) for z in(.0230,.0900)]
        P+=[box((.0014,.0240,.0170),(sx*.0310,-.0800,.0560),'orange',.0004,edge='orangedge')]+[box((.0008,.0150-(i%2)*.0050,.0014),(sx*.0319,-.0780-(i%2)*.0025,.0505+i*.0036),'ink',0) for i in range(4)]
    # rounded cover at the back with four vents
    b=prof([(-.1900,.0420,.008),(-.1500,.0360,.008),(-.1380,.0130,.006),(-.1000,.0120),(-.1000,.1140),(-.1360,.1060,.030),(-.1900,.0860,.020)],.0580,'railm',.0040,seg=3,edge='railedge'); cut(b,*[cb((.0080,.0260,.0050),(sx*.0290,-.1200,.0500+i*.0095)) for sx in(-1,1) for i in range(4)]); P.append(b)
    # skeleton stock: a tube on top, the diagonal strut up from the grip, a ridged rubber plate
    P+=[prof([(-.2560,.0140,.006),(-.1980,.0180,.008),(-.1620,.0400,.006),(-.1620,.0780,.004),(-.2560,.0800,.004)],.0400,'black',.0040,edge='polyedge'), prof([(-.2500,.0470),(-.2060,.0470),(-.2020,.0540),(-.2500,.0540)],.0412,'ink',.0008), box((.0440,.0060,.0400),(0,-.1700,.0590),'hazard',.0016,edge='hazedge'), prof([(-.0480,-.1010,.004),(-.0270,-.1000,.004),(-.1960,.0260,.004),(-.2300,.0200,.004)],.0200,'railm',.0022,seg=3,edge='railedge')]
    P.append(prof([(-.2860,-.0220,.008),(-.2560,-.0200,.006),(-.2500,.0100,.01),(-.2500,.0900,.006),(-.2820,.0940,.008),(-.2780,.0300,.03)],.0420,'butt',.0036,seg=3,angle=50)); P+=[box((.0434,.0120,.0030),(0,-.2760,z),'rubber',.0008,seg=1) for z in[-.0100+i*.0110 for i in range(9)]]
    # the same grip as the other guns
    P.append(prof([(-.030,.0130,.002),(.0290,.0130,.002),(.0315,-.016,.003),(.0065,-.1005,.004),(-.0445,-.0985,.006),(-.0435,-.080,.02),(-.0275,-.032,.02),(-.0225,-.011,.010)],.0262,'polymer',.0030,seg=4,angle=50,res=7)); RK=math.radians(15.5)
    for sx in(-1,1):
        P.append(prof([(-.0110,-.0185,.004),(.0240,-.0185,.004),(.0045,-.0900,.004),(-.0325,-.0885,.004)],.0030,'rubber',.0008,x=sx*.0133))
        for r_ in range(11):
            for q in range(5):
                z=-.0245-r_*.0059; y=-.0045+q*.0062-(-z-.0185)*math.tan(RK)+(.0031 if r_%2 else 0)
                if y>.0225-(-z-.0185)*.27: continue
                P.append(box((.0016,.0042,.0042),(sx*.0149,y,z),'polyedge',.0006,rot=(PI/4,0,0),seg=1))
    P.append(sweep([(0,.0200,-.0330),(0,.0480,-.0375),(0,.0800,-.0345),(0,.0900,-.0220),(0,.0940,-.0100)],[.0062]*5,[.0022]*5,'gunmetal',sq=1.5))
    # magazine well
    w=prof([(.0800,.0000),(.1500,.0000),(.1420,-.0300,.004),(.0930,-.0300,.004)],.0500,'olive',raw=True); cut(w,cb((.0345,.0390,.0900),(0,.1180,-.0180)),tidy=False); finish(w,'olive',.0022,3,'oliveedge',30); P.append(w)
    # lower rail, the hand guard under it and the frame that carries the hinge
    P.append(box((.0400,.3900,.0360),(0,.3400,ZB),'railm',.0022,edge='railedge')); P.append(box((.0540,.0260,.1130),(0,.1560,.0555),'black',.0030,edge='polyedge')); cut(P[-1],cb((.0420,.06,.0360),(0,.1560,Z)))
    P.append(box((.0420,.1300,.0200),(0,.2450,-.0030),'polymer',.0060,edge='polyedge')); P+=[box((.0445,.0070,.0190),(0,.1900+i*.0122,-.0040),'rubber',.0040,seg=3) for i in range(10)]
    def rail(z,s,O): # what both rails carry; s: which side the coils are on
        O+=[box((.0470,.0360,.0420),(0,Y1-.0060,z),'butt',.0044,seg=3), box((.0430,.0060,.0380),(0,Y1-.0280,z),'railm',.0010,edge='railedge')]
        for y in(.4800,.4460):
            q=box((.0424,.0140,.0384),(0,y,z),'hazard',.0016,edge='hazedge'); O.append(q)
            for sx in(-1,1): O+=[cyl(.0040,.0020,(sx*.0212,y,z),'ink','X',.0003,n=18), screw((sx*.0217,y,z),.0027,out=sx)]
        for sx in(-1,1):
            O.append(prof([(.1860,z+s*.0172),(.3900,z+s*.0172),(.3740,z+s*.0085),(.1960,z+s*.0085)],.0014,'hazard',.0004,x=sx*.0202,edge='hazedge'))
            for i in range(5):
                y=.1980+i*.0500+(.030 if i>3 else 0); O+=[screw((sx*.0205,y+k,z-s*.0040),.0034,m='ink',out=sx) for k in((.0150,.0330) if i<4 else())]; bpy.ops.object.text_add(location=(0,0,0)); t=C().object; t.data.body=str(i+1); t.data.size=.0115; t.data.extrude=.0003; t.data.align_x='CENTER'; t.data.align_y='CENTER'; t.data.resolution_u=1
                t.rotation_euler=(PI/2,0,sx*PI/2); t.location=(sx*.0202,y,z-s*.0040); sel(t); bpy.ops.object.convert(target='MESH'); t=C().object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); t.data.materials.clear(); t.data.materials.append(M['white']); O.append(t)
    rail(ZB,1,P)
    # the rack that holds the coils: a black ladder with a ring at every step
    for sx in(-1,1): P+=[box((.0036,.3300,.0050),(sx*.0165,.3300,z),'black',.0008,seg=1) for z in(.0415,)]
    P+=[box((.0300,.0060,.0050),(0,.1950+i*.0305,.0415),'black',.0008,seg=1) for i in range(10)]+[torus(.0140,.0030,(0,.1950+i*.0305,Z),'black','Y',22,6) for i in range(10)]
    # flip-up sight: a square frame on two feet
    s=box((.0300,.0050,.0300),(0,.1300,.1360),'black',.0018,edge='polyedge'); cut(s,cb((.0230,.02,.0225),(0,.1300,.1370))); P+=[s]+[box((.0060,.0140,.0080),(sx*.0120,.1300,.1180),'railm',.0012,edge='railedge') for sx in(-1,1)]
    # little hood for the display
    P.append(prof([(.0400,.1120),(.0980,.1120),(.0940,.1290,.002),(.0520,.1170,.002)],.0440,'black',.0014,edge='polyedge'))
    join('RgBody',P,(0,0,0),g)
    # what glows: three dashes on every coil, a thread along the inner edge of the rail, the triangle in the sight
    G=[]
    for i in range(10):
        y=.1950+i*.0305; G+=[torus(.0168,.0009,(0,y+k,Z),'rcoil','Y',20,4) for k in(-.0016,.0016)]
        if i<9: G+=[box((.0014,.0030,.0030),(sx*.0186,y+.0060+k*.0046,.0415),'rcoil',0) for sx in(-1,1) for k in range(5)]
    join('RgCoil',G,(0,0,0),g)
    join('RgSight',[mesh('t',[(-.0034,.1290,0.1325),(.0034,.1290,0.1325),(0,.1290,0.1385),(-.0034,.1306,0.1325),(.0034,.1306,0.1325),(0,.1306,0.1385)],[(0,1,2),(5,4,3),(0,3,4,1),(1,4,5,2),(2,5,3,0)],'cyan')],(0,0,0),g)
    join('RgVent',[box((.0016,.0250,.0040),(sx*.0252,-.1200,.0500+i*.0095),'rvent',.0003) for sx in(-1,1) for i in range(4)],(0,0,0),g)
    # display: lies on the receiver, tilted towards you
    rot=(math.radians(16),0,0); c=(0,.0720,.1235); join('RgScreen',[box((.0380,.0380,.0016),c,'rscreen',.0004,rot=rot)],c,g)
    # the bolt on top, driven back after every shot
    join('RgBolt',[box((.0170,.0480,.0100),(0,-.0080,.1140),'chrome',.0020,edge='gunedge')]+[box((.0176,.0030,.0112),(0,-.0240+i*.0066,.1140),'gunmetal',.0006) for i in range(5)]+[cyl(.0046,.0200,(-.0170,-.0080,.1140),'steel','X',.0010,n=18,edge='gunedge'),cyl(.0070,.0100,(-.0300,-.0080,.1140),'orange','X',.0014,n=20,edge='orangedge')],(0,-.0080,.1140),g)
    # top rail on its hinge
    top=[]; rail(ZT,-1,top); top+=[box((.0400,.3650,.0360),(0,.3525,ZT),'railm',.0022,edge='railedge'), cyl(.0100,.0500,(0,.1660,ZT+.0040),'steel','X',.0014,n=26,edge='gunedge'), box((.0320,.0300,.0240),(0,.1790,ZT),'railm',.0020,edge='railedge')]+[cyl(.0052,.0530,(0,.1660,ZT+.0040),'orange','X',.0010,n=20,edge='orangedge')]+[box((.0220,.2300,.0030),(0,.3100,ZT+.0186),'polymer',.0010,edge='polyedge')]+[box((.0232,.0050,.0044),(0,.2050+i*.0150,ZT+.0190),'rubber',.0010,seg=1) for i in range(15)]
    join('RgTop',top,(0,.1660,ZT+.0040),g); join('RgTopGlow',[box((.0014,.0030,.0030),(sx*.0186,.2010+i*.0305+k*.0046,.0745),'rcoil',0) for sx in(-1,1) for i in range(9) for k in range(5)],(0,.1660,ZT+.0040),bpy.data.objects['RgTop'])
    tr=sweep([(0,.0585,.0120),(0,.0580,-.0050),(0,.0600,-.0140),(0,.0650,-.0232)],[.0036,.0036,.0034,.0030],[.0034,.0028,.0024,.0018],'orange'); join('RgTrigger',[tr],(0,.0585,.0080),g)
    # magazine: a chunky box with a round button and three windows. Origin where it seats
    O=(0,.1180,-.0300); m=[box((.0330,.0370,.0400),(0,.1180,-.0140),'gunmetal',.0020,edge='gunedge'), prof([(.0800,-.0320,.003),(.1560,-.0320,.003),(.1560,-.0860,.008),(.1460,-.0990,.004),(.0840,-.0900,.006)],.0480,'black',raw=True)]
    cut(m[1],*[cb((.0060,.0230,.0110),(sx*.0245,.1030,-.0465-i*.0155)) for sx in(-1,1) for i in range(3)],*[cb((.0050,.0040,.0100),(sx*.0245,.0960+i*.0110,-.0930),rot=(-.16,0,0)) for sx in(-1,1) for i in range(5)],tidy=False); finish(m[1],'black',.0022,3,'polyedge',30)
    for sx in(-1,1): m+=[cyl(.0110,.0060,(sx*.0240,.1370,-.0540),'polymer','X',.0014,n=26,edge='polyedge'), cyl(.0068,.0030,(sx*.0268,.1370,-.0540),'hazard','X',.0008,n=22,edge='hazedge'), box((.0030,.0100,.0080),(sx*.0245,.1370,-.0720),'polymer',.0010,edge='polyedge')]
    join('RgMag',m,O,g)
    for i in range(3): join('RgSlug%d'%i,[cyl(.0036,.0200,(sx*.0212,.1030,-.0465-i*.0155),'rcoil','Y',.0010,n=12) for sx in(-1,1)],(0,.1030,-.0465-i*.0155),bpy.data.objects['RgMag'])
    empty('RgMuzzle',(0,Y1+.012,Z),g); empty('RgPort',(-.030,-.0100,.1140),g)
def sniper(): # long bolt-action rifle after the photo: thumbhole stock, free floating fluted barrel, big scope. Same grip as the other guns
    g=empty('Sniper'); P=[]; ZB=.0560; ZS=.1190
    # one-piece stock: fore-end, action bed, thumbhole, butt
    b=prof([(-.0480,-.1010,.008),(.0060,-.1010,.006),(.0330,-.0130,.006),(.0420,.0020,.010),(.2000,.0020,.004),(.3620,.0180,.010),(.3700,.0300,.006),(.3700,.0500,.005),(-.0350,.0500,.010),(-.0620,.0420,.012),(-.2900,.0420,.004),(-.2900,-.0560,.008),(-.2100,-.0560,.014),(-.1880,-.0400,.016),(-.1300,-.0560,.030),(-.0900,-.0980,.022)],.0360,'tan',raw=True,res=6)
    cut(b,prof([(-.0370,-.0640,.012),(-.0290,-.0350,.020),(-.0290,.0080,.014),(-.0800,.0160,.022),(-.1080,-.0100,.024),(-.0930,-.0500,.022),(-.0640,-.0720,.014)],.0900,'tan',raw=True,res=7),
        cb((.0250,.4600,.0400),(0,.1600,.0560)),cb((.0246,.0800,.0800),(0,.1300,.0200)),cb((.0300,.0130,.0400),(.0180,-.0170,.0520)),
        *[prof([(.2150,.0250,.006),(.3300,.0330,.005),(.3300,.0400,.004),(.2150,.0400,.004)],.0050,'tan',raw=True,x=sx*.0190) for sx in(-1,1)],
        *[cb((.0040,.0030,.0260),(sx*.0185,-.2550+i*.0100,-.0200)) for sx in(-1,1) for i in range(5)],
        *[cb((.0030,.2060,.0022),(sx*.0180,.0920,.0220)) for sx in(-1,1)],tidy=False)
    finish(b,'tan',.0042,4,'tanedge',40); P.append(b)
    for sx in(-1,1):
        P+=[cyl(.0064,.0022,(sx*.0186,y,z),'scope','X',.0005,n=22,edge='scopedge') for y,z in((-.1300,.0290),(-.1880,.0100),(.0600,.0310),(.1850,.0310),(-.0230,-.0840))]
        P+=[screw((sx*.0198,y,z),.0040,out=sx) for y,z in((-.1300,.0290),(-.1880,.0100),(.0600,.0310),(.1850,.0310),(-.0230,-.0840))]
        P+=[box((.0014,.0300,.0052),(sx*.0183,.2350,.0115),'orange',.0005,edge='orangedge')]
        # rough panels where the palm sits
        P.append(prof([(-.0080,-.0200,.004),(.0230,-.0200,.004),(.0060,-.0860,.004),(-.0290,-.0850,.004)],.0030,'rubber',.0008,x=sx*.0170))
        for r_ in range(9):
            for q in range(5):
                z=-.0265-r_*.0064; y=-.0030+q*.0062+(z+.0185)*.277+(.0031 if r_%2 else 0)
                if y>.0215+(z+.0185)*.27: continue
                P.append(box((.0014,.0040,.0040),(sx*.0187,y,z),'polyedge',.0005,rot=(PI/4,0,0),seg=1))
    # cheek piece on two posts, spacers and ribbed rubber pad
    P+=[prof([(-.2700,.0480,.006),(-.1500,.0480,.006),(-.1420,.0560,.010),(-.1650,.0670,.012),(-.2600,.0670,.010)],.0320,'scope',.0050,seg=4,edge='scopedge')]+[cyl(.0048,.0180,(0,y,.0440),'steel','Z',.0006,n=18) for y in(-.1750,-.2400)]
    P+=[box((.0370,.0060,.0960),(0,-.2930-i*.0070,-.0070),'black' if i%2 else 'tan',.0020,edge='polyedge' if i%2 else 'tanedge') for i in range(2)]+[prof([(-.3330,-.0580,.010),(-.3030,-.0570,.004),(-.3030,.0430,.004),(-.3300,.0450,.012),(-.3260,.0000,.05)],.0400,'butt',.0044,seg=4,angle=50)]+[box((.0412,.0140,.0028),(0,-.3200,z),'rubber',.0008,seg=1) for z in[-.0450+i*.0105 for i in range(9)]]
    P+=[prof([(-.2500,-.0560),(-.2300,-.0560),(-.2330,-.0680,.004),(-.2470,-.0680,.004)],.0120,'steel',.0014,edge='gunedge')]
    # action: round receiver with an open port on the right, rail on top
    r=cyl(.0165,.2350,(0,.0830,ZB),'gunmetal','Y',.0016,n=44,edge='gunedge'); cut(r,cc(.0098,.4000,(0,.0300,ZB),'Y',n=36),cb((.0300,.0820,.0200),(.0130,.0980,.0600)),cb((.0260,.0160,.0160),(.0150,-.0170,.0520)),tidy=True); P.append(r)
    P+=[cyl(.0180,.0140,(0,.2060,ZB),'gunmetal','Y',.0016,n=44,edge='gunedge')]
    rl=prof([(-.0300,.0705,.001),(.2300,.0705,.001),(.2300,.0790,.002),(-.0300,.0790,.002)],.0200,'scope',raw=True); cut(rl,*[cb((.0400,.0052,.0034),(0,-.0200+i*.0104,.0785)) for i in range(24)],tidy=False); finish(rl,'scope',.0008,2,'scopedge',30); P.append(rl)
    # barrel: heavy at the root, six flutes, ringed brake with ports
    P+=[lathe([(.0002,.2000),(.0136,.2000),(.0132,.2500),(.0112,.3000),(.0112,.3080)],(0,0,ZB),'gunmetal','Y',40,.0006,'gunedge')]
    q=cyl(.0104,.3860,(0,.4960,ZB),'gunmetal','Y',.0008,n=48,edge='gunedge'); cut(q,*[cc(.0030,.3300,(math.cos(a)*.0118,.4860,ZB+math.sin(a)*.0118),'Y',n=16) for a in[PI/6+i*PI/3 for i in range(6)]]); P.append(q)
    P+=[cyl(.0138,.0100,(0,.6910,ZB),'steel','Y',.0014,n=40,edge='gunedge'),torus(.0112,.0016,(0,.6830,ZB),'orange','Y',32,8)]
    m=lathe([(.0056,.6960),(.0150,.6960),(.0162,.7000),(.0162,.7400),(.0148,.7460),(.0056,.7460)],(0,0,ZB),'gunmetal','Y',44,.0010,'gunedge',closed=True); cut(m,*[cb((.0600,.0090,.0150),(0,.7110+i*.0165,ZB)) for i in range(2)]); P.append(m)
    # guard and floor plate, bipod lug
    P.append(sweep([(0,.0230,-.0330),(0,.0480,-.0380),(0,.0800,-.0360),(0,.0900,-.0220),(0,.0920,-.0010)],[.0066]*5,[.0022]*5,'gunmetal',sq=1.5)); P.append(box((.0270,.0100,.0110),(0,.0880,-.0010),'gunmetal',.0018,edge='gunedge')); P.append(box((.0290,.0880,.0050),(0,.1300,.0005),'gunmetal',.0014,edge='gunedge')); cut(P[-1],cb((.0220,.0720,.0300),(0,.1300,0)))
    P+=[cyl(.0050,.0120,(0,.3450,.0140),'steel','Z',.0008,n=20,edge='gunedge'),torus(.0080,.0016,(0,.3450,.0050),'steel','X',22,8)]
    # scope: bell, tube, rings, turrets, eyepiece
    P.append(lathe([(.0190,.0040),(.0212,.0050),(.0216,.0100),(.0212,.0460),(.0196,.0520),(.0150,.0720),(.0140,.0760),(.0140,.1840),(.0150,.1900),(.0236,.2300),(.0246,.2360),(.0246,.2940),(.0256,.2950),(.0256,.3050),(.0224,.3050),(.0220,.2960)],(0,-.0500,ZS),'scope','Y',52,.0006,'scopedge'))
    P+=[torus(.0214,.0010,(0,-.0500+y,ZS),'rubber','Y',44,6) for y in[.0140+i*.0042 for i in range(8)]]+[torus(.0152,.0022,(0,.0290+i*.0044,ZS),'scopedge','Y',36,6) for i in range(2)]+[torus(.0247,.0011,(0,.2380,ZS),'orange','Y',48,8)]
    for y in(.0420,.1300): # rings that hold it
        P+=[lathe([(.0139,-.0100),(.0186,-.0100),(.0186,.0100),(.0139,.0100)],(0,y,ZS),'gunmetal','Y',40,.0010,'gunedge',closed=True), prof([(y-.0100,.0770),(y+.0100,.0770),(y+.0090,.1060),(y-.0090,.1060)],.0230,'gunmetal',.0018,edge='gunedge')]+[box((.0070,.0180,.0080),(sx*.0195,y,ZS),'gunmetal',.0014,edge='gunedge') for sx in(-1,1)]+[screw((sx*.0128,y+k,.0880),.0026,out=sx) for sx in(-1,1) for k in(-.0050,.0050)]
    P.append(box((.0330,.0310,.0320),(0,.0860,ZS),'scope',.0080,seg=4,edge='scopedge'))
    def knob(l,ax,s): # ribbed turret
        o=[cyl(.0118,.0060,tuple(l[i]+ax[i]*.0190 for i in range(3)),'scope','XYZ'[[abs(v)>.5 for v in ax].index(True)],.0008,n=36,edge='scopedge'),cyl(.0104,.0150,tuple(l[i]+ax[i]*.0285 for i in range(3)),'scope','XYZ'[[abs(v)>.5 for v in ax].index(True)],.0016,n=18,edge='scopedge'),cyl(.0052,.0014,tuple(l[i]+ax[i]*.0362 for i in range(3)),'orange','XYZ'[[abs(v)>.5 for v in ax].index(True)],.0003,n=24)]; return o
    P+=knob((0,.0860,ZS),(0,0,1),1)+knob((0,.0860,ZS),(1,0,0),1)+[cyl(.0092,.0110,(-.0215,.0860,ZS),'scope','X',.0012,n=28,edge='scopedge')]
    join('SrBody',P,(0,0,0),g)
    join('SrLens',[ball(.0222,(0,.2440,ZS),'lens',(1,.16,1),32),ball(.0188,(0,-.0440,ZS),'lens',(1,.14,1),32)],(0,0,0),g)
    # the bolt: origin on its axis so it can turn; handle to the right with a big ball
    B=[cyl(.0092,.1480,(0,.0580,ZB),'chrome','Y',.0010,n=32,edge='gunedge'),cyl(.0104,.0260,(0,-.0350,ZB),'gunmetal','Y',.0016,n=32,edge='gunedge'),cyl(.0060,.0060,(0,-.0500,ZB),'orange','Y',.0010,n=22),tube((0,-.0170,ZB),(.0360,-.0230,ZB-.0190),.0056,.0046,'steel'),tube((.0350,-.0228,ZB-.0185),(.0440,-.0250,ZB-.0245),.0046,.0060,'steel'),ball(.0112,(.0500,-.0262,ZB-.0280),'black',(1,1,1),26)]
    join('SrBolt',B,(0,-.0170,ZB),g)
    tr=sweep([(0,.0585,.0050),(0,.0580,-.0080),(0,.0600,-.0160),(0,.0650,-.0245)],[.0036,.0036,.0034,.0030],[.0034,.0028,.0024,.0018],'orange'); join('SrTrigger',[tr],(0,.0585,.0050),g)
    # box magazine, a round lying in its lips
    k=prof([(.0960,.0300,.001),(.1640,.0300,.001),(.1640,-.0420,.005),(.0960,-.0360,.005)],.0212,'scope',raw=True); cut(k,cb((.0160,.0640,.0140),(0,.1300,.0290)),*[prof([(.1060+i*.0170,.0120,.002),(.1140+i*.0170,.0120,.002),(.1140+i*.0170,-.0280,.002),(.1060+i*.0170,-.0280,.002)],.0026,'scope',raw=True,x=sx*.0108,res=3) for sx in(-1,1) for i in range(3)],tidy=False); finish(k,'scope',.0014,3,'scopedge',30)
    join('SrMag',[k,box((.0250,.0740,.0080),(0,.1300,-.0410),'polymer',.0024,rot=(-.088,0,0),edge='polyedge'),box((.0258,.0120,.0036),(0,.1300,-.0410),'orange',.0010,rot=(-.088,0,0))],(0,.1300,.0200),g)
    def rnd(y,z,k): return [lathe([(.0002,0),(.0052,.0004),(.0052,.0022),(.0044,.0030),(.0052,.0040),(.0050,.0330),(.0036,.0390),(.0036,.0440)],(0,y,z),'brass','Y',24)]+([lathe([(.0034,.0440),(.0034,.0480),(.0022,.0570),(.0002,.0620)],(0,y,z),'copper','Y',20)] if k else [])
    join('SrRound',rnd(.0980,.0300,1),(0,.1300,.0300),g)
    empty('SrMuzzle',(0,.7480,ZB),g); empty('SrPort',(.0180,.0900,ZB+.0060),g); empty('SrEye',(0,-.0500,ZS),g)
    c=empty('BigCase'); join('BcBody',[lathe([(.0002,0),(.0052,.0004),(.0052,.0022),(.0044,.0030),(.0052,.0040),(.0050,.0330),(.0036,.0390),(.0036,.0440),(.0030,.0440),(.0030,.0400)],(0,-.0220,0),'brass','Y',22)],(0,0,0),c)
def build(): pistol(); casing(); grapple(); portalgun(); ak(); rocket(); launcher(); plasma(); railgun(); sniper()
