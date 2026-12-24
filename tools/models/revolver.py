# The revolver: stainless steel, six-inch barrel with a vented rib and a full lug under it, traced from a photograph of a large double-action revolver (no maker's marks).
# +Y forward, origin where the hand expects it (see weapons.py): trigger at Y .068. P(px, py) turns a pixel of the photograph into (Y, Z).
from kit import *
K=.000435; AX=.0265; BO=.0420; RC=.0155; Y1,Y0=.1041,.0460; PV=(-.009,.0015) # axis of the cylinder, bore, circle of the chambers, front and back of the cylinder, hinge of the crane (x, z)
def P(x,y,*r): return (.068+(435-x)*K,-.018-(y-365)*K,*r)
def build():
    mat('rvsteel',(182,186,193),.21,1.); mat('rvedge',(226,230,236),.13,1.); mat('rvdark',(70,73,80),.34,.95); mat('rvgrip',(25,26,29),.74); mat('rvgripedge',(48,50,56),.66); mat('rvblack',(18,18,21),.5,.4); mat('rvsight',(255,96,24),.4)
    mat('rvbrass',(226,172,76),.20,1.); mat('rvcopper',(196,104,62),.26,1.); mat('rvlead',(112,116,126),.42,.8); mat('coin',(255,190,62),.17,1.); mat('coinedge',(255,226,140),.12,1.)
    g=empty('Revolver'); G=[]; add=G.append
    # ── frame: one plate with a window for the cylinder
    F=[P(306,184),P(498,184,.004),P(503,196,.003),P(520,226,.010),P(541,246,.008),P(566,262,.006),P(560,330,.010),P(540,372,.01),P(506,372,.004),P(486,334,.004),P(388,334,.004),P(376,331,.002),P(350,318,.002),P(350,268,.001),P(306,268)]
    f=prof(F,.0200,'rvsteel',raw=True)
    W=[P(352,207,.003),P(487,207,.003),P(487,320,.002),P(340,320,.002),P(340,262),P(352,262)]
    w=prof(W,.06,'rvsteel',raw=True); slot=cb((.0072,.030,.05),(0,.0245,.050),m='rvdark'); f=cut(f,w,slot,tidy=False); add(finish(f,'rvsteel',.0014,3,'rvedge',32))
    # recoil shield: the round cheeks behind the cylinder
    r=lathe([(.001,Y0-.0155),(.0125,Y0-.0145),(.0205,Y0-.0085),(.0225,Y0-.0045),(.0225,Y0-.0012),(.001,Y0-.0012)],(0,0,AX),'rvsteel','Y',44,.0004,'rvedge'); add(cut(r,cb((.0074,.04,.04),(0,.0245,AX+.024),m='rvdark'),cb((.07,.04,.03),(0,Y0-.008,AX-.0355),m='rvsteel'),tidy=False))
    # trigger guard
    T=[P(486,330),P(494,352),P(494,378),P(480,400),P(455,411),P(425,409),P(402,394),P(389,370),P(384,345),P(380,328)]; add(sweep([(0,a,b) for a,b in T],.0062,.0021,'rvsteel',(1,0,0),14,5,1.6))
    # thumb latch, screws, a scored line round the side plate
    add(prof([(p[0],p[1],.0016) for p in (P(500,236),P(530,247),P(524,266),P(497,260))],.0042,'rvsteel',.0009,-.0120,2,'rvedge')); 
    for i in range(4): a=P(504+i*5,242+i*1.6); b=P(501+i*5,258+i*1.8); add(tube((-.0142,a[0],a[1]),(-.0142,b[0],b[1]),.0005,.0005,'rvdark',6,0))
    for s in(-1,1):
        for px,py in((392,326),(512,318),(540,284)): y,z=P(px,py); add(screw((s*.0100,y,z),.0022,'X','rvedge',s))
    # ── barrel, lug, rib
    bz=lambda r,z,y0,y1,m='rvsteel',e='rvedge': pipe(r,.0055,y1-y0,(0,(y0+y1)/2,z),m,'Y',.0007,40,e)
    ye=P(14,0)[0]; yf=P(310,0)[0]; b=lathe([(.0058,yf),(.0102,yf),(.0102,ye-.0012),(.0092,ye),(.0070,ye),(.0058,ye-.0014)],(0,0,BO),'rvsteel','Y',44,.0004,'rvedge',closed=True); add(b); add(cyl(.0056,.004,(0,ye-.030,BO),'rvblack','Y',0))
    lug=cyl(.0087,ye-.0030-yf,(0,(ye-.003+yf)/2,.0302),'rvsteel','Y',.0018,edge='rvedge',n=40); web=box((.0174,ye-.0030-yf,.0110),(0,(ye-.003+yf)/2,.0365),'rvsteel',.0006); 
    for o in(lug,web): add(cut(o,cb((.05,.0545,.0098),(0,Y1+.0205,AX+.0006),m='rvdark')))
    rib=box((.0082,ye-.004-yf,.0118),(0,(ye-.004+yf)/2,.0553),'rvsteel',.0008,edge='rvedge'); add(cut(rib,*[cb((.03,.0172,.0034),(0,P(x,0)[0],.0540),m='rvdark') for x in(66,161,258)],tidy=False))
    for i in range(34): add(box((.0060,.0006,.0006),(0,.133+i*.0031,.0613),'rvdark',0)) # matted top
    # sights: an orange ramp in front, a black leaf behind
    A=[P(20,184),P(22,168),P(36,168),P(66,184)]; add(prof(A,.0032,'rvblack',.0004)); add(prof([P(29,176),P(31,168.2),P(37,168.2),P(50,176)],.0036,'rvsight',.0002))
    o=box((.0150,.0085,.0060),(0,P(488,0)[0],.0645),'rvblack',.0006); add(cut(o,cb((.0034,.02,.0034),(0,P(488,0)[0],.0668),m='rvblack'),tidy=False)); add(box((.0088,.026,.0024),(0,P(472,0)[0],.0618),'rvblack',.0005))
    for s in(-1,1): add(ball(.0009,(s*.0044,P(497,0)[0]-.0004,.0655),'twhite',n=8))
    # ── grip: rubber with finger grooves
    g1=[P(505,352,.004),P(524,300,.006),P(560,262,.010),P(584,268,.012),P(603,300,.02),P(632,364,.04),P(668,440,.05),P(692,500,.008),P(688,522,.008),P(664,531,.010),P(606,528,.010),P(580,512,.012),P(577,492,.006),P(562,474,.008),P(566,455,.006),P(549,436,.008),P(552,416,.006),P(531,396,.008),P(512,372,.006)]
    gr=prof(g1,.0300,'rvgrip',.0112,0,7,None,50); 
    for v in gr.data.vertices: # slimmer at the neck, a swell for the palm
        t=max(0,min(1,(-.000-v.co.z)/.085)); v.co.x*=.80+.30*math.sin(min(t*1.5,1)*PI*.62)
    add(gr)
    for s in(-1,1): # pebbled panels
        for i in range(17):
            for j in range(9):
                py=342+i*9.2; mid=(596+(py-342)*.215); w=17+min(py-342,90)*.18; px=mid+(j-4)*9+(i%2)*4.5
                if abs(px-mid)>w: continue
                y,z=P(px,py); t=max(0,min(1,-z/.085)); add(ball(.00095,(s*(.01480*(.80+.30*math.sin(min(t*1.5,1)*PI*.62))),y,z),'rvgripedge',(.6,1,1),6))
        y,z=P(648,505); add(screw((s*.0159,y,z),.0028,'X','rvedge',s))
    join('RvBody',G,(0,0,0),g)
    # ── crane, cylinder, ejector
    cr=empty('RvCrane',(PV[0],Y1,PV[1]),g); H=[cyl(.0044,.0190,(PV[0],Y1+.0100,PV[1]),'rvsteel','Y',.0006,edge='rvedge')]
    y=prof([P(308,270,.002),P(315,283,.006),P(318,300,.004),P(318,329,.003),P(350,331),P(350,270)],.0186,'rvsteel',raw=True); H.append(cut(y,cb((.05,.05,.0014),(0,P(320,0)[0]+.022,P(0,322)[1]),m='rvsteel'),tidy=False)); finish(H[-1],'rvsteel',.0012,3,'rvedge')
    H.append(sweep([(PV[0],Y1+.0098,PV[1]),(PV[0]*.75,Y1+.0098,.012),(-.002,Y1+.0098,.0195),(0,Y1+.0098,AX)],[.0050,.0062,.0072,.0072],.0080,'rvsteel',(1,0,0),16,5,2.2)); H.append(cyl(.0078,.0160,(0,Y1+.0098,AX),'rvsteel','Y',.0008,edge='rvedge')); H.append(cyl(.0040,.050,(0,Y1-.022,AX),'rvdark','Y',0)); join('RvYoke',H,(PV[0],Y1,PV[1]),cr)
    cy=empty('RvCyl',(0,Y0,AX),cr); L=Y1-Y0-.0010; c=lathe([(.0043,0),(.0215,0),(.0238,.0018),(.0245,.0040),(.0245,L-.0040),(.0228,L-.0008),(.0215,L),(.0043,L)],(0,Y0,AX),'rvsteel','Y',72,0,None,closed=True); cs=[]
    for i in range(6):
        a=PI/2+i*PI/3; cs.append(cc(.00585,.2,(math.cos(a)*RC,Y0,AX+math.sin(a)*RC),'Y','rvdark',28)); cs.append(cc(.00665,.0028,(math.cos(a)*RC,Y0,AX+math.sin(a)*RC),'Y','rvdark',28))
        b=a+PI/6; q=cyl(.0072,.060,(math.cos(b)*.0275,Y0+.0510,AX+math.sin(b)*.0275),'rvsteel','Y',.0034,n=30); cs.append(q); d=a+.30; cs.append(cb((.0030,.0062,.0020),(math.cos(d)*.0245,Y0+.0088,AX+math.sin(d)*.0245),(0,PI/2-d,0),'rvdark'))
    c=cut(c,*cs,tidy=False); c.data.materials.append(M['rvedge']); k=[m.name for m in c.data.materials].index('rvedge'); b=c.modifiers.new('b','BEVEL'); b.width=.0005; b.segments=2; b.limit_method='ANGLE'; b.angle_limit=math.radians(38); b.material=k; mods(c)
    for p in c.data.polygons: p.use_smooth=True
    sel(c); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(38)); wn=c.modifiers.new('w','WEIGHTED_NORMAL'); wn.keep_sharp=True; mods(c); join('RvDrum',[c],(0,Y0,AX),cy)
    rd=empty('RvRod',(0,Y0,AX),cy); st=[]; S=[]
    for i in range(12): a=PI/2+i*PI/6; r=.0088 if i%2 else .0108; S.append((math.cos(a)*r,math.sin(a)*r))
    n=12; vs=[(x,Y0+.0016,AX+z) for x,z in S]+[(x,Y0-.0007,AX+z) for x,z in S]; o=mesh('star',vs,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],'rvsteel'); st.append(finish(o,'rvsteel',.0003,1,'rvedge')); 
    for i in range(6): a=PI/2+PI/6+i*PI/3; st.append(box((.0034,.0012,.0016),(math.cos(a)*.0048,Y0-.0009,AX+math.sin(a)*.0048),'rvedge',.0002,(0,-a,0)))
    st.append(cyl(.0024,.0010,(0,Y0-.0012,AX),'rvdark','Y',0)); st.append(cyl(.0023,.098,(0,Y0+.050,AX),'rvsteel','Y',0)); st.append(lathe([(.0023,.0985),(.0040,.0995),(.0040,.1012),(.0033,.1016),(.0033,.1024),(.0040,.1028),(.0040,.1055),(.0030,.1065),(.0001,.1066)],(0,Y0,AX),'rvsteel','Y',24)); join('RvStar',st,(0,Y0,AX),rd)
    # ── hammer and trigger
    hp=P(522,302); h=[prof([P(508,310,.002),P(505,250,.002),P(503,222,.002),P(508,214,.002),P(524,222,.003),P(541,221,.004),P(555,212,.002),P(564,210,.002),P(562,218,.002),P(547,231,.006),P(531,240,.006),P(531,268,.003),P(533,308,.003)],.0062,'rvsteel',.0009,0,2,'rvedge')]; q=P(553,215)
    h.append(box((.0096,.0064,.0022),(0,q[0],q[1]),'rvsteel',.0008,(.35,0,0),edge='rvedge')); [h.append(box((.0084,.0005,.0007),(0,q[0]-.0020+i*.0011,q[1]+.0011+(i-2)*-.0004),'rvdark',0,(.35,0,0))) for i in range(5)]; join('RvHammer',h,(0,hp[0],hp[1]),g)
    tp=P(446,326); t=[sweep([(0,*P(446,322)),(0,*P(443,342)),(0,*P(436,362)),(0,*P(427,380)),(0,*P(414,394))],[.0036,.0040,.0042,.0042,.0034],[.0056,.0046,.0034,.0026,.0017],'rvsteel',(1,0,0),16,5,1.7)]; join('RvTrigger',t,(0,tp[0],tp[1]),g)
    empty('RvMuzzle',(0,ye+.002,BO),g); empty('RvPort',(0,Y0,BO),g)
    # ── cartridges (from the rim forward), and the coin (flat, facing up)
    g2=empty('RvLive'); q=[lathe([(.0001,0),(.0024,0),(.0024,.0002),(.0060,.0002),(.0066,.0006),(.0066,.0014),(.0056,.0019),(.0056,.0027),(.0057,.0033),(.0057,.0318),(.0054,.0324)],(0,0,0),'rvbrass','Y',28,ids=None),cyl(.0022,.0006,(0,.0000,0),'rvcopper','Y',.0001,n=20),lathe([(.0054,.0318),(.0054,.0358),(.0050,.0395),(.0043,.0424),(.0035,.0442)],(0,0,0),'rvcopper','Y',26),lathe([(.0036,.0436),(.0033,.0448),(.0024,.0453),(.0001,.0454)],(0,0,0),'rvlead','Y',22)]; join('RvLiveM',q,(0,0,0),g2)
    g3=empty('RvCase'); q=[lathe([(.0001,0),(.0060,.0002),(.0066,.0006),(.0066,.0014),(.0056,.0019),(.0056,.0027),(.0057,.0033),(.0057,.0324),(.0052,.0324),(.0050,.0050),(.0001,.0045)],(0,0,0),'rvbrass','Y',26),cyl(.0022,.0006,(0,.0000,0),'rvcopper','Y',.0001,n=18),ball(.0009,(0,-.0003,0),'rvblack',(1,.4,1),8)]; join('RvCaseM',q,(0,0,0),g3)
    g4=empty('Coin'); R=.0125; q=[lathe([(.0001,-.00075),(R*.80,-.00075),(R*.84,-.0012),(R*.97,-.0012),(R,-.0008),(R,.0008),(R*.97,.0012),(R*.84,.0012),(R*.80,.00075),(.0001,.00075)],(0,0,0),['coin','coinedge'],'Z',44,ids=[0,1,1,1,0,1,1,1,0])]
    for s in(-1,1):
        S=[(math.cos(PI/2+i*PI/5)*R*(.30 if i%2 else .62),math.sin(PI/2+i*PI/5)*R*(.30 if i%2 else .62)) for i in range(10)]; vs=[(x,y,s*.00070) for x,y in S]+[(0,0,s*.00175)]; q.append(mesh('st',vs,[(i,(i+1)%10,10) for i in range(10)],'coinedge'))
        for i in range(24): a=i*PI/12; q.append(ball(.00042,(math.cos(a)*R*.74,math.sin(a)*R*.74,s*.0008),'coinedge',n=6))
    for i in range(44): a=i*2*PI/44; q.append(box((.0003,.0005,.0014),(math.cos(a)*R,math.sin(a)*R,0),'coinedge',0,(0,0,a)))
    join('CoinM',q,(0,0,0),g4)
    for n in('RvBody','RvYoke','RvDrum','RvStar','RvHammer','RvTrigger','RvLiveM','RvCaseM','CoinM'): me=bpy.data.objects[n].data; me.calc_loop_triangles(); print('REV',n,len(me.loop_triangles),[round(x,4) for x in bpy.data.objects[n].dimensions])
