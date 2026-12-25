# The Colosseum by evening: a bowl of sand, a wall of red plaster and marble round it, ten rows of seats, two storeys of arches with one side fallen
# in (that is where the sun comes from), statues, cloth sails on ropes, eight gates in a ring, towers, columns, hanging platforms and a giant's sword.
# D: the round wall and the stands were moved this much further out; they are drawn as if they stood where they used to, and put down D further away.
# What you can bump into comes from src/levels.js (coloboxes.mjs writes it down). Here x is sideways, y is outwards, z is up; angles go clockwise.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import arena; from arena import *
BX = json.load(open(HERE+'/colosseum_boxes.json')); world.SMALL = (.75,.10); world.GRID.update({'lett','iron','rope','poleR','redP','blueP','statS','steelB','bronze','gold','gem','ember','leafcore','hole'})
materials(dict(ash=('#dfc59e',23,.92,0), ashP=('#dfc59e',24,.92,0), ashD=('#b8936a',24,.92,0), ashF=('#d9bd94',24,.92,0), ashR=('#dfc59e',24,.92,0), statS=('#ecdfc9',26,.55,1), pav=('#cfb38a',30,.88,0), marb=('#efe0c6',26,.62,0), marbD=('#d2bb98',26,.75,0), stat=('#ecdfc9',26,.55,1), fres=('#a93a26',29,.80,0), sandA=('#dcae72',25,.97,0), mosa=('#e8d8b8',28,.45,0),
    woodX=('#b88250',1,.72,0), woodY=('#b88250',1,.72,0), woodZ=('#b88250',1,.72,0), darkX=('#80583a',1,.75,0), poleR=('#6b482c',0,.75,0), darkY=('#80583a',1,.75,0), darkZ=('#80583a',1,.75,0), iron=('#3a3a40',12,.48,.75), bronze=('#b27a3a',31,.36,1), gold=('#e8b04a',5,.24,1), steelB=('#b8c2cf',5,.24,1), gem=('#d8261c',0,.08,0), rope=('#b0905e',0,.95,0), redP=('#a82a1e',0,.55,0), blueP=('#22507a',0,.55,0), clay=('#c06a3e',0,.8,0),
    sail=('#c23a28',27,.95,0), canv=('#d8c49a',27,.95,0), bann=('#b3261f',32,.92,0), lett=('#ffe6b0',33,.5,0), hole=('#1a120d',0,1,0), ember=('#ff7a28',9,1,0), rock=('#8a7a6a',14,.95,0), dirt=('#b89664',14,1,0), hill=('#8f8a58',14,1,0), hillF=('#a08c78',0,1,0), roofT=('#b04a30',22,.85,0), plC=('#e3c598',13,.95,0), bark=('#7a5a40',20,.95,0), leafcore=('#2f4a1c',0,1,0), cream=('#ead9b4',0,.7,0)))
D = 33.3; SEC = 48; HALF = 180/SEC; TY = [0,1,2,3,4,5,3,5,4,3,2,1]; R = random.Random(12); W = lambda r: (r+D)*math.tan(rad(HALF)); FALL = 150.; away = lambda d: abs((d-FALL+180)%360-180)
def letters(t, h, m, deep=.06): # words of bronze
    cu = bpy.data.curves.new('t','FONT'); cu.body = t; cu.font = letters.f = getattr(letters,'f',None) or bpy.data.fonts.load('C:/Windows/Fonts/timesbd.ttf'); cu.size = h*1.45; cu.extrude = 0; cu.resolution_u = 1; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.space_character = 1.18; o = bpy.data.objects.new('t',cu); C().collection.objects.link(o); C().view_layer.update(); me = o.to_mesh(); nv, nl, np_ = len(me.vertices), len(me.loops), len(me.polygons); co = np.empty(nv*3,'f4'); me.vertices.foreach_get('co',co); lv = np.empty(nl,'i4'); me.loops.foreach_get('vertex_index',lv); ls = np.empty(np_,'i4'); me.polygons.foreach_get('loop_total',ls); g_ = Geo(co, (lv, ls), m); o.to_mesh_clear(); bpy.data.objects.remove(o); g_.transform(Matrix.Rotation(PI/2,4,'X')); return g_
STAT = carve(soldier('sword'), 4200, .075, 'stat', 2); SPEAR = carve(soldier('spear'), 1300, .085, 'statS', 2); LION = carve(lion(), 1100, .02, 'bronze', 1); LIONS = carve(lion(), 420, .03, 'bronze', 1); LIONM = carve(lion(), 420, .03, 'marbD', 1)
# ── ground: sand, blown up against everything
s = Mod(); [s.grid(lambda u, v, a=a, r0=r0, r1=r1, n=n: (math.sin((a+u)*2*PI/n)*(r0+(r1-r0)*v), math.cos((a+u)*2*PI/n)*(r0+(r1-r0)*v), 0), 144//n, 4, 'sandA') for r0, r1, n in ((10.,18.,8),(18.,28.,12),(28.,40.,16),(40.,53.,24),(53.,66.6,24)) for a in range(n)]; s.put()
def drift(s, pts, w, h, seed): # sand against a wall; pts along its foot, w outwards
    q = random.Random(seed); P = []
    for (x, y, nx, ny) in pts: k = .45+.75*q.random(); P.append([(x-nx*.05,y-ny*.05,h*k),(x+nx*w*.25*k,y+ny*w*.25*k,h*k*.62),(x+nx*w*.6*k,y+ny*w*.6*k,h*k*.2),(x+nx*w*k,y+ny*w*k,-.012)])
    k = 3
    for a in range(0,len(P)-1,7): p_ = np.array(P[a:a+8]); n = len(p_)-1; s.grid(lambda u, v, p_=p_, n=n: tuple(p_[min(round(u*n),n),min(round(v*k),k)]), n, k, 'sandA') # short pieces: they pack better
def foot(x0, x1, y0, y1, w, h, seed): # all round a block
    s = Mod(); P = []; n = lambda L: max(2,int(L/1.1)); c = .7071
    for i in range(n(x1-x0)+1): P.append((x0+(x1-x0)*i/n(x1-x0),y0,0,-1))
    P.append((x1,y0,c,-c)); P += [(x1,y0+(y1-y0)*i/n(y1-y0),1,0) for i in range(n(y1-y0)+1)]; P.append((x1,y1,c,c)); P += [(x1-(x1-x0)*i/n(x1-x0),y1,0,1) for i in range(n(x1-x0)+1)]; P.append((x0,y1,-c,c)); P += [(x0,y1-(y1-y0)*i/n(y1-y0),-1,0) for i in range(n(y1-y0)+1)]; P += [(x0,y0,-c,-c),(x0,y0,0,-1)]; drift(s, P[::-1], w, h, seed); return s
s = Mod(); drift(s, [(math.sin(i*2*PI/288)*66.4,math.cos(i*2*PI/288)*66.4,-math.sin(i*2*PI/288),-math.cos(i*2*PI/288)) for i in range(289)][::-1], 2.2, .55, 3); s.put()
# ── one part in 24 of the round wall, the walkway, the seats
def column(s, x, y, z0, z1, r, m='marb', half=True, n=12): # plain round column with a turned foot and head, half sunk into the wall
    s.lathe([(r*1.36,0),(r*1.40,.10),(r*1.30,.20),(r*1.12,.27),(r*1.22,.36),(r*1.10,.46),(r,.52)],x,y,z0+.22,m,n); s.box(x-r*1.5,x+r*1.5,y-r*1.5,y+r*1.5,z0,z0+.22,m,.03); s.lathe([(r,0),(r*.98,(z1-z0)*.35),(r*.87,z1-z0-1.42)],x,y,z0+.74,m,n); s.lathe([(r*.87,0),(r*1.0,.04),(r*1.0,.10),(r*.88,.13),(r*.88,.26),(r*1.02,.32),(r*1.30,.46),(0,.46)],x,y,z1-.70,m,n); s.box(x-r*1.45,x+r*1.45,y-r*1.45,y+r*1.45,z1-.24,z1,m,.03)
CORN = [(0,0),(.10,0),(.10,.10),(.18,.16),(.18,.22),(.42,.30),(.42,.46),(.50,.52),(.50,.60),(0,.60)]
def dentils(s, x0, x1, y, z, m, w=.20, h=.17, d=.14, out=-1): n = max(1,round((x1-x0)/(w*1.8))); [s.box(x0+(i+.5)*(x1-x0)/n-w/2,x0+(i+.5)*(x1-x0)/n+w/2,min(y,y+out*d),max(y,y+out*d),z,z+h,m,0) for i in range(n)]
def shield(s, x, y, z, r, m='redP', tilt=0., kind=0): # round shield flat against a wall that you look at from -y
    T = Matrix.Rotation(PI/2-tilt,4,'X'); s.lathe([(0,.20),(r*.55,.17),(r*.90,.07),(r*.90,-.02),(0,-.02)],x,y,z,m,20,T); s.torus(r*.94,.065,(x,y-.03,z),'bronze',T,20,4); s.lathe([(0,.42),(.12,.40),(r*.24,.24),(r*.30,.17),(r*.30,.10),(0,.1)],x,y,z,'bronze',12,T)
    for i in range(8): a = i*PI/4+.39; s.ball(.05,(x+math.cos(a)*r*.80,y-.12-tilt*math.sin(a),z+math.sin(a)*r*.80),'gold',n=4)
    if kind == 0:
        for i in range(8): a = i*PI/4; p = lambda q, w: (x+math.cos(a+w)*q,y-.19+.09*(q/r)**2*1.3,z+math.sin(a+w)*q); s.q([p(r*.32,.16),p(r*.32,-.16),p(r*.72,-.03),p(r*.72,.03)],(0,-1,0),'gold')
def blade(s, x, y, z, L=1.5, ang=0., m='steelB'): # a sword on the wall or in the sand; point down
    t = Mod(); t.q([(-.075,-.012,L),(.075,-.012,L),(.06,-.012,.18),(0,-.012,0),(-.06,-.012,.18)],(0,-1,0),m); t.q([(-.075,.012,L),(.075,.012,L),(.06,.012,.18),(0,.012,0),(-.06,.012,.18)],(0,1,0),m); t.box(-.24,.24,-.05,.05,L,L+.09,'bronze',.02); t.rod((0,0,L+.08),(0,0,L+.42),.04,'darkZ',7); t.ball(.07,(0,0,L+.46),'bronze',n=8); return t.into(s,x,y,z,0,1,0) if not ang else ([o.transform(Matrix.Rotation(ang,4,'Y')) for o in t.done().L], t.into(s,x,y,z))[1]
def podium(i_): # height 0 to 6 at y = 33
    s = Mod(); deg = i_*2*HALF; k = TY[i_%12]*15; w = W(33); y = 33; r_ = random.Random(i_*15)
    gate, ramp = k in (15,75), k == 0; lo, hi = 1.05, 4.75
    mould(s,-w,w,y,[(.34,0),(.34,.42),(.26,.50),(.26,.78),(.14,.92),(.06,1.05),(0,1.05)],0,'marbD',ends=False); mould(s,-w,w,y,[(0,0),(.07,0),(.07,.16),(.12,.18),(.12,.36),(.10,.36),(.10,.62),(0,.62)],hi,'marb',ends=False); dentils(s,-w,w,y-.10,hi+.42,'marb',.17,.16,.13); mould(s,-w,w,y,[(.10,0),(.27,0),(.27,.14),(.36,.20),(.44,.42),(.44,.50),(0,.50)],hi+.62,'marb',ends=False); s.q([(-w,y-.44,5.87),(w,y-.44,5.87),(w,y+.2,6.0),(-w,y+.2,6.0)],(0,0,1),'marb')
    if ramp: [s.q([(sg*3.1,y,lo),(sg*w,y,lo),(sg*w,y,hi),(sg*3.1,y,hi)],(0,-1,0),'ash') for sg in (-1,1)]
    else:
        if gate:
            a = 1.62; sp = 2.35; archwall(s,-w,w,0,hi,-a,a,sp,y,y+1.7,'ash','ashD',n=14); archring(s,0,sp,a,.52,y,.16,'marb',n=13); s.q([(-a,y+1.7,0),(a,y+1.7,0),(a,y+1.7,4.2),(-a,y+1.7,4.2)],(0,-1,0),'hole'); LIONS.into(s,0,y-.30,sp+a+.52,0,.92)
            for sg in (-1,1): column(s,sg*2.62,y-.02,.05,hi,.30); s.box(sg*2.62-.52,sg*2.62+.52,y-.62,y+.1,0,.62,'marbD',.04)
            for i in range(7): x = -1.35+i*.45; s.rod((x,y+.62,.25 if i%2 else .02),(x,y+.62,sp+math.sqrt(max(0,a*a-x*x))),.065,'iron',6); s.lathe([(0,-.26),(.10,0),(0,.05)],x,y+.62,.27 if i%2 else .02,'iron',6)
            for z in (.75,1.55,2.35,3.1): e = a if z < sp else math.sqrt(a*a-(z-sp)**2); s.box(-e,e,y+.55,y+.69,z-.06,z+.06,'iron',.01); [s.ball(.075,(-1.35+i*.45,y+.53,z),'iron',n=4) for i in range(7) if abs(-1.35+i*.45) < e]
        else:
            s.q([(-w,y,lo),(w,y,lo),(w,y,hi),(-w,y,hi)],(0,-1,0),'ash'); p = w-.95; F = [(-p,y-.03,lo+.28),(p,y-.03,lo+.28),(p,y-.03,hi-.22),(-p,y-.03,hi-.22)]; s.q(F,(0,-1,0),'fres',[(0,0),(1,0),(1,.5),(0,.5)])
            for a0, a1, z0, z1 in ((-p-.12,p+.12,lo+.14,lo+.30),(-p-.12,p+.12,hi-.24,hi-.08),(-p-.12,-p+.04,lo+.14,hi-.08),(p-.04,p+.12,lo+.14,hi-.08)): s.box(a0,a1,y-.10,y+.02,z0,z1,'marb',.03)
            if k in (30,60): 
                shield(s,0,y-.12,3.0,1.06,'redP' if k == 30 else 'blueP',.10); [blade(s,sg*1.05,y-.10,1.55,2.05,sg*.62) for sg in (-1,1)]
                for sg in (-1,1): s.box(sg*2.55-.38,sg*2.55+.38,y-.42,y,1.35,1.52,'marb',.03); s.lathe([(0,0),(.20,0),(.16,.06),(.30,.34),(.30,.50),(.13,.72),(.10,.86),(.16,.92),(0,.92)],sg*2.55,y-.22,1.52,'clay' if sg > 0 else 'bronze',14)
        for sg in (-1,1): s.box(sg*(w-.42)-.36,sg*(w-.42)+.36,y-.22,y+.1,.95,hi,'marb',.04); s.box(sg*(w-.42)-.46,sg*(w-.42)+.46,y-.32,y+.1,hi-.42,hi+.02,'marb',.04); s.box(sg*(w-.42)-.46,sg*(w-.42)+.46,y-.34,y+.1,.0,1.12,'marbD',.04); s.box(sg*(w-.42)-.12,sg*(w-.42)+.12,y-.27,y,1.7,3.9,'fres',.02)
        if k == 45:
            s.rod((-1.35,y-.62,5.05),(1.35,y-.62,5.05),.07,'bronze',8); [(s.ball(.12,(sg*1.4,y-.62,5.05),'gold',n=10), s.rod((sg*1.15,y-.62,5.05),(sg*1.15,y,5.25),.05,'iron',6)) for sg in (-1,1)]; f = lambda u, v: ((u-.5)*2.3, y-.60+.07*math.sin(u*13)*(.4+v)+.05*math.sin(v*5), 5.02-3.7*v-(.35*(1-abs(u-.5)*2) if v > .99 else 0)); s.grid(f,18,12,'bann')
            for sg in (-1,1): SPEAR.into(s,sg*2.55,y-.55,.62,0,.34)
    if k in (30,60,45): rubble(s,r_.uniform(-3,3),y-1.0,1.0,7,r_,big=.55)
    # walkway and the low wall behind it
    r0, r1 = W(33.1), W(39.65); s.q([(-r0,33.1,6),(r0,33.1,6),(r1,39.65,6),(-r1,39.65,6)],(0,0,1),'pav'); w = W(39.6); y = 39.6; s.q([(-w,y,6),(w,y,6),(w,y,7.4),(-w,y,7.4)],(0,-1,0),'ash'); mould(s,-w,w,y,[(.16,0),(.16,.16),(.05,.26),(0,.26)],6,'marb',ends=False); mould(s,-w,w,y,[(0,0),(.08,.04),(.14,.12),(.14,.24),(0,.24)],7.26,'marb',ends=False); s.q([(-w,y-.14,7.5),(w,y-.14,7.5),(W(40.3),40.3,7.5),(-W(40.3),40.3,7.5)],(0,0,1),'marb')
    n = 5
    for i in range(n): x = (i-(n-1)/2)*2.0; s.box(x-.82,x+.82,y-.06,y+.02,6.40,7.12,'marbD',.03); s.torus(.22,.045,(x,y-.08,6.76),'marb',Matrix.Rotation(PI/2,4,'X'),10,3); s.ball(.10,(x,y-.09,6.76),'marb',(1,.6,1),6)
    for sg in (-1,1): s.box(sg*w-.24,sg*w+.24,y-.20,y+.5,6,7.75,'marb',.05); s.ball(.26,(sg*w,y+.12,7.98),'marb',n=12)
    for i in range(12): x = -w+(i+.5)*2*w/12; s.lathe([(0,.75),(.05,0)],x,40.0,7.5,'iron',4) # spikes, so that nobody gets ideas
    s.put(deg,0,D)
def seats(i_):
    s = Mod(); deg = i_*2*HALF; k = TY[i_%12]*15; vom, col = k in (15,75), k == 45
    for j in range(10):
        y0, y1, z = 40.2+j*1.1, 41.3+j*1.1, 7.1+j*.8; zb = z-.8 if j else 6.2; cuts = [(-1,1)]; h = 2.95 if col and j < 6 else 1.75 if vom and 1 < j < 7 else 0
        for sg in ((-1,1) if h else (0,)):
            a0, a1, b0, b1 = (-W(y0),W(y0),-W(y1),W(y1)) if not h else sorted((sg*h,sg*W(y0)))+sorted((sg*h,sg*W(y1))); t = [a0+(b0-a0)*.046-(0 if h else .004), a1+(b1-a1)*.046+(0 if h else .004)]
            e_ = .03 if not h else 0; s.q([(a0-e_,y0+.09,zb),(a1+e_,y0+.09,zb),(a1+e_,y0+.09,z-.15),(a0-e_,y0+.09,z-.15)],(0,-1,0),'ash'); s.q([(a0,y0+.09,z-.15),(a1,y0+.09,z-.15),(a1,y0,z-.12),(a0,y0,z-.12)],(0,-.3,-1),'ash'); s.q([(a0,y0,z-.12),(a1,y0,z-.12),(a1,y0,z-.03),(a0,y0,z-.03)],(0,-1,0),'marbD'); s.q([(a0,y0,z-.03),(a1,y0,z-.03),(t[1],y0+.05,z),(t[0],y0+.05,z)],(0,-1,1),'marbD'); s.q([(t[0],y0+.05,z),(t[1],y0+.05,z),(b1,y1+.1,z),(b0,y1+.1,z)],(0,0,1),'pav')
        sg = -1 if i_%2 else 1; x = lambda y, d: sg*(W(y)-d) # stairs along every other joint
        if j < 9: s.box(min(x(y1,1.0),x(y1,0)),max(x(y1,1.0),x(y1,0)),y1-.55,y1+.1,z,z+.4,'marbD',.03)
    sg = -1 if i_%2 else 1; f = lambda y, d, h: (sg*(W(y)-d), y, 7.1+(y-40.2)*.8/1.1+h) # a sloping kerb beside the stairs
    for a_, b_, h_ in ((40.25,51.1,.42),): A_ = [f(a_,1.0,h_),f(a_,1.2,h_),f(b_,1.2,h_),f(b_,1.0,h_)]; s.q(A_,(0,-1,1),'marb'); [s.q([f(a_,d,-1.4),f(b_,d,-1.4),f(b_,d,h_),f(a_,d,h_)],(sg*e,0,0),'marbD') for d, e in ((1.0,1),(1.2,-1))]; s.q([f(a_,1.0,-1.),f(a_,1.2,-1.),f(a_,1.2,h_),f(a_,1.0,h_)],(0,-1,0),'marb')
    if vom: # a door the crowd came in through
        z0, z1, ya, yb = 8.7, 11.85, 42.4, 47.6; archwall(s,-1.75,1.75,7.9,z1,-1.0,1.0,z0+1.35,ya-.25,ya+.5,'ashP','ashD',n=10); archring(s,0,z0+1.35,1.0,.30,ya-.25,.07,'marb',n=9); s.q([(-1.75,ya-.25,z1),(1.75,ya-.25,z1),(1.75,yb,z1),(-1.75,yb,z1)],(0,0,1),'pav'); [s.q([(sg*1.75,ya-.25,7.8),(sg*1.75,yb,7.8),(sg*1.75,yb,z1),(sg*1.75,ya-.25,z1)],(sg,0,0),'ashP') for sg in (-1,1)]; mould(s,-1.8,1.8,ya-.25,[(0,0),(.10,.05),(.16,.16),(.16,.26),(0,.26)],z1-.1,'marb'); [s.q([(sg,ya+.5,z0-.8),(sg,yb-1,z0-.8),(sg,yb-1,z1),(sg,ya+.5,z1)],(-sg,0,0),'hole') for sg in (-1,1)]; s.q([(-1,yb-1.5,z0-.8),(1,yb-1.5,z0-.8),(1,yb-1.5,z1),(-1,yb-1.5,z1)],(0,-1,0),'hole'); s.q([(-1,ya-.2,z0),(1,ya-.2,z0),(1,yb-1.5,z0),(-1,yb-1.5,z0)],(0,0,1),'pav'); s.q([(-1,ya,z1-.1),(1,ya,z1-.1),(1,yb,z1-.1),(-1,yb,z1-.1)],(0,0,-1),'hole')
    if col: # a statue as tall as a house
        s.box(-2.75,2.75,40.5,46.6,6.2,9.9,'ashP',.08); mould(s,-2.75,2.75,40.5,[(.30,0),(.30,.35),(.12,.55),(0,.55)],7.45,'marb'); mould(s,-2.75,2.75,40.5,[(0,0),(.12,.05),(.12,.18),(.32,.34),(.32,.5),(0,.5)],9.5,'marb'); s.box(-3.05,3.05,40.2,46.7,10.0,10.25,'marb',.05); s.box(-1.9,1.9,40.42,40.6,8.15,9.35,'marb',.03); o = letters(('VIRTVS','GLORIA','FORTVNA','AVDACIA')[i_//3%4],.62,'bronze'); o.transform(Matrix.Translation((0,40.40,8.72))); s.add(o); STAT.into(s,0,43.4,10.25,0,.98)
        for sg in (-1,1): s.box(sg*2.4-.32,sg*2.4+.32,40.55,41.2,10.25,10.8,'marbD',.05); s.lathe([(0,0),(.22,0),(.12,.12),(.16,.35),(.46,.55),(.52,.72),(.42,.72),(0,.6)],sg*2.4,40.88,10.8,'bronze',16)
    s.put(deg,0,D)
for i in range(SEC): podium(i); seats(i)
# ── the wall with the arches, 48 of them, behind the last row
def arcade(j):
    deg = -2.25+j*4.5; af = away(deg); s = Mod(); y0, y1, z0 = 51.2, 54.4, 15.0; w = (51.2+D)*math.tan(rad(2.25)); w1 = (54.4+D)*math.tan(rad(2.25)); r_ = random.Random(j*7+1); s.q([(-w-.05,50.9,z0),(w+.05,50.9,z0),(w1,y1+2,z0),(-w1,y1+2,z0)],(0,0,1),'pav'); a, sp, top = 2.05, 19.6, 24.0
    s.q([(-w,51.12,14.2),(w,51.12,14.2),(w,51.12,16.0),(-w,51.12,16.0)],(0,-1,0),'ash'); mould(s,-w,w,51.12,[(0,0),(.10,.04),(.16,.14),(.16,.26),(0,.26)],15.76,'marb',ends=False); s.q([(-w,51.0,16.02),(w,51.0,16.02),(w,51.6,16.02),(-w,51.6,16.02)],(0,0,1),'marb'); z0 = 16.0
    if af < 24: ragged(s,-w,w,y0+.1,y1-.6,z0,z0+1.7+r_.random(),r_,'ashR'); rubble(s,r_.uniform(-2,2),y0-1.4,1.6,8,r_,big=.8,z=14.2); s.put(deg,0,D); return
    if af < 44: # only the pillars still stand
        t = z0+2.2+(af-24)/20*4.6+r_.uniform(-.6,.6); [ragged(s,min(sg*w,sg*(a+.02)),max(sg*w,sg*(a+.02)),y0,y1,z0,t+1.2,r_,'ashR',.66,.62,.25) for sg in (-1,1)]; ragged(s,-a,a,y0+.4,y1-.4,z0,z0+1.0,r_,'ashR'); s.put(deg,0,D); return
    archwall(s,-w,w,z0,top,-a,a,sp,y0,y1,'ash','ashP',n=14); archring(s,0,sp,a,.50,y0,.14,'marbD',n=13); [s.box(sg*(a+.02)-(.55 if sg > 0 else .12),sg*(a+.02)+(.12 if sg > 0 else .55),y0-.16,y1,sp-.22,sp+.06,'marb',.04) for sg in (-1,1)]
    column(s,-w,y0-.10,z0,top,.46); mould(s,-w,w,y0,[(0,0),(.12,0),(.12,.30),(.17,.32),(.17,.62),(.14,.62),(.14,1.0),(0,1.0)],top,'marb',ends=False); dentils(s,-w,w,y0-.14,top+.80,'marb',.26,.2,.18); mould(s,-w,w,y0,[(.14,0),(.36,.02),(.36,.18),(.56,.34),(.56,.5),(0,.5)],top+1.0,'marb',ends=False); top += 1.5
    if j%2 == 0 and af > 50: s.box(-.95,.95,52.0,53.8,z0,z0+.55,'marb',0); SPEAR.into(s,0,52.9,z0+.55,0,.43)
    if af < 62: ragged(s,-w,w,y0+.2,y1-.4,top,top+1.6+(af-44)*.10,r_,'ashR'); s.put(deg,0,D); return
    full = af > 84; h = 33.0; hh = h if full else top+3+(af-62)/22*3.6; o = 1.0; zz0, zz1 = 28.3, 30.7
    for a0, a1, b0, b1 in ((-w,-o,top,hh),(o,w,top,hh),(-o,o,top,zz0),(-o,o,zz1,hh)):
        if b1 > b0: s.q([(a0,y0+.12,b0),(a1,y0+.12,b0),(a1,y0+.12,b1),(a0,y0+.12,b1)],(0,-1,0),'ash')
    for sg in (-1,1): s.q([(sg*o,y0+.12,zz0),(sg*o,y0+1.6,zz0),(sg*o,y0+1.6,min(zz1,hh)),(sg*o,y0+.12,min(zz1,hh))],(-sg,0,0),'ashP')
    s.q([(-o,y0+.12,zz0),(o,y0+.12,zz0),(o,y0+1.6,zz0),(-o,y0+1.6,zz0)],(0,0,1),'marbD'); s.box(-o-.25,o+.25,y0-.06,y0+.3,zz0-.26,zz0,'marb',.03)
    if hh > zz1+.2: s.q([(-o,y0+.12,zz1),(o,y0+.12,zz1),(o,y0+1.6,zz1),(-o,y0+1.6,zz1)],(0,0,-1),'ashP'); s.box(-o-.3,o+.3,y0-.10,y0+.3,zz1,zz1+.34,'marb',.03)
    s.q([(-o,y0+1.6,zz0),(o,y0+1.6,zz0),(o,y0+1.6,zz1),(-o,y0+1.6,zz1)],(0,-1,0),'hole') if False else None; e = min(hh,h); s.box(-w-.42,-w+.42,y0-.14,y0+.2,top,e-.6,'marb',.04); s.box(-w-.52,-w+.52,y0-.24,y0+.2,e-1.05,e-.6,'marb',.04)
    if full: mould(s,-w,w,y0+.12,[(0,0),(.14,.04),(.14,.3),(.34,.36),(.60,.62),(.60,.84),(0,.84)],h-.6,'marb',ends=False); dentils(s,-w,w,y0,h-.55,'marb',.3,.24,.22); s.q([(-w,y0-.48,h+.24),(w,y0-.48,h+.24),(w1,y1,h+.24),(-w1,y1,h+.24)],(0,0,1),'marbD')
    else: ragged(s,-w,w,y0+.14,y0+1.6,hh-.05,hh+1.7,r_,'ashR')
    s.q([(-w,y0+1.6,top),(w,y0+1.6,top),(w,y0+1.6,hh),(-w,y0+1.6,hh)],(0,1,0),'ashP') if not full else None; s.put(deg,0,D)
for j in range(80): arcade(j)
# ── masts, ropes, a ring over the middle, sails on the shady side
s = Mod(); RING = 30.; RZ = 34.; MR = 50.9+D; P0 = lambda q, r, z: (math.sin(rad(q))*r, math.cos(rad(q))*r, z)
s.torus(RING,.30,(0,0,RZ),'poleR',None,96,7); [(s.torus(.33,.075,(math.sin(rad(q))*RING,math.cos(rad(q))*RING,RZ),'bronze',Matrix.Rotation(-rad(q),4,'Z')@Matrix.Rotation(PI/2,4,'Y'),12,6)) for q in np.arange(7.5,360,15)]; s.put()
MA = [7.5+15*i for i in range(24)]; up = lambda q: away(q) > 80; TOP = lambda q: 41.6 if up(q) else 29. if away(q) > 48 else None; SAG = lambda q: 1.6 if TOP(q) else 1.2; FAR = lambda q: (MR,TOP(q)-.3) if TOP(q) else (60+D,14.)
def ropeZ(q, r): # how high the rope is there
    if r <= RING: t = r/RING; return 33.2+(RZ-33.2)*t-.5*4*t*(1-t)
    (r1, z1), t = FAR(q), 0; t = (r-RING)/(r1-RING); return RZ+(z1-RZ)*t-SAG(q)*4*t*(1-t)
for q in MA:
    s = Mod(); tz = TOP(q); r1, z1 = FAR(q); rope(s, P0(q,r1,z1), P0(q,RING,RZ), .075, sag=SAG(q), n=14)
    if tz: s.rod(P0(q,MR,tz-12.5),P0(q,MR,tz),.26,'darkZ',9,.17); s.ball(.28,P0(q,MR,tz),'bronze',n=10); [s.torus(.30,.06,P0(q,MR,tz-h_),'rope',None,10,5) for h_ in (.3,.45,1.4,4.2)]
    s.put()
line = lambda q, t: V3(P0(q,MR+(RING-MR)*t,ropeZ(q,MR+(RING-MR)*t)-.09)) # t = 0 at the mast
for i, q in enumerate(MA):
    if not (up(q) and up(q+15)): continue
    e = .72+.10*math.sin(i*2.3)-(.34 if i%6 == 4 else 0); s = Mod()
    def f(u, v, e=e, q=q): t = .03+v*e*(1+.07*math.cos(u*2*PI*1.0)*v); p = line(q,t).lerp(line(q+15,t),.015+.97*u); p.z -= 2.5*math.sin(PI*u)*(1-.55*v)+.14*math.sin(v*34)*math.sin(PI*u); return tuple(p)
    s.grid(f,14,30,'sail',True); s.put(); s = Mod()
    for t in np.linspace(.06,e,13): [s.torus(.12,.03,tuple(line(z_,t)),'bronze',Matrix.Rotation(PI/2,4,'X'),5,3) for z_ in (q+.15,q+14.85)]
    s.put()
s = Mod(); [rope(s, P0(q,RING,RZ), (0,0,33.2), .06, sag=.5) for q in np.arange(22.5,360,45)]; s.lathe([(0,.7),(.5,.55),(.7,.15),(.7,-.15),(.5,-.55),(0,-.7)],0,0,33.2,'bronze',18)
def hang(s, p, z1): # a few links, then rope up to whatever it hangs from
    x, y, z = p; e = min(z1, z+1.6); chain(s,(x,y,z),(x,y,e),'iron',.19,t=.05)
    if z1 > e+.2: s.torus(.13,.035,(x,y,e+.05),'bronze',Matrix.Rotation(PI/2,4,'X'),8,4); s.rod((x,y,e),(x,y,z1),.042,'rope',5); s.torus(.12,.05,(x,y,z1),'rope',Matrix.Rotation(PI/2,4,'X'),8,4)
for x, z, d in BX['anchors']: # x, height, -y
    y = -d; r = math.hypot(x,y); q = math.degrees(math.atan2(x,y))%360; rope_ = abs((q-7.5+7.5)%15-7.5) < .1 or r < 1; hang(s,(x,y,z+.95),(32.4 if r < 1 else ropeZ(q,r)) if rope_ and abs(r-30) > .5 and not (55 < r < 61) else 11.0 if abs(r-30) < .5 else 13.4)
s.put()
# ── the middle
s = Mod(); poly = lambda Rr, n=16, o=.5: [(math.sin((i+o)*2*PI/n)*Rr/math.cos(PI/n),math.cos((i+o)*2*PI/n)*Rr/math.cos(PI/n)) for i in range(n)]
for Rr, z0, z1, m in ((10.5,0,.55,'mosa'),(6.9,.55,1.15,'mosa')):
    pr = [(.02,0),(.02,z1-z0-.24),(.10,z1-z0-.20),(.10,z1-z0-.05),(.05,z1-z0)]
    for i in range(16):
        t = Mod(); mould(t,-Rr*math.tan(PI/16)-.03,Rr*math.tan(PI/16)+.03,-Rr+.08,pr,z0,'marb',ends=False); t.q([(-(Rr-.03)*math.tan(PI/16),-Rr+.03,z1),((Rr-.03)*math.tan(PI/16),-Rr+.03,z1),((Rr-.62)*math.tan(PI/16),-Rr+.62,z1),(-(Rr-.62)*math.tan(PI/16),-Rr+.62,z1)],(0,0,1),'marb'); q = Rr*math.tan(PI/16)
        [t.box(x_-.32*q,x_+.32*q,-Rr+.03,-Rr+.2,z0+.07,z1-.29,'marbD',.03) for x_ in (-q*.5,q*.5)]; t.done(); [o.transform(Matrix.Rotation(i*PI/8,4,'Z')) for o in t.L]; t.into(s)
    P = poly(Rr-.62); s.q([(x,y,z1-.004) for x, y in P],(0,0,1),m)
s.put(); s = Mod(); drift(s,[(math.sin(i*2*PI/48)*10.43,math.cos(i*2*PI/48)*10.43,math.sin(i*2*PI/48),math.cos(i*2*PI/48)) for i in range(49)],1.5,.26,9); s.put()
def sword(): # the giant's sword: 9.7 m of blade, runes in the groove, a guard with lions, a wrapped grip, a red stone
    s = Mod(); r_ = random.Random(4); Z = [-.35]+[i*.42 for i in range(1,23)]+[9.45]; w = lambda z: .80+.13*min(1,max(0,z/7)); prof = lambda z: [(-w(z),0),(-w(z)*.74,-.125),(-.27,-.185),(-.13,-.10),(.13,-.10),(.27,-.185),(w(z)*.74,-.125),(w(z),0)]
    nick = {i: (r_.choice((0,7)), r_.uniform(.05,.13)) for i in r_.sample(range(2,22),7)}
    sec = []
    for i, z in enumerate(Z):
        p = [list(v) for v in prof(z)]; 
        if i in nick: k, d = nick[i]; p[k][0] -= d*(1 if k == 7 else -1)
        sec.append(p)
    for (za, a_), (zb, b_) in zip(zip(Z,sec), zip(Z[1:],sec[1:])):
        for k in range(7):
            for sg in (1,-1): s.q([(a_[k][0],a_[k][1]*sg,za),(a_[k+1][0],a_[k+1][1]*sg,za),(b_[k+1][0],b_[k+1][1]*sg,zb),(b_[k][0],b_[k][1]*sg,zb)],(0,-sg,0),'steelB')
    RU = [[(-1,0,1,2),(1,2,-1,3)],[(0,0,0,3),(0,3,1,2),(0,2,1,1)],[(-1,0,0,1.5),(0,1.5,-1,3),(0,1.5,1,1.5)],[(-1,0,-1,3),(-1,3,1,1.5),(1,1.5,1,0)],[(0,0,0,3),(-1,2,0,3),(0,3,1,2)],[(-1,0,1,3),(-1,3,1,0)],[(-1,0,-1,3),(1,0,1,3),(-1,1,1,2)]]
    for i, ru in enumerate(RU):
        for sg in (1,-1):
            for x0, z0, x1, z1 in ru: a0, b0 = V3((x0*.075,-.112*sg,2.2+i*.98+z0*.17)), V3((x1*.075,-.112*sg,2.2+i*.98+z1*.17)); s.rod(tuple(a0),tuple(b0),.024,'ember',4)
    s.box(-.62,.62,-.30,.30,8.95,9.62,'bronze',.10,2); s.lathe([(0,.62),(.30,.58),(.42,.35),(.42,0),(0,0)],0,0,8.35,'bronze',16) if False else None
    for sg in (-1,1): # the guard: two arms that curl at the end
        P = [(.30,9.86,.36),(1.0,9.88,.31),(1.7,9.84,.27),(2.25,9.78,.27),(2.55,9.86,.24)]; s.L.append(of_loft([(sg*x,0,z) for x, z, r in P],[r for *_, r in P],'bronze')); s.torus(.30,.12,(sg*2.45,0,10.02),'gold',Matrix.Rotation(PI/2,4,'X'),18,8); s.ball(.17,(sg*2.45,0,10.02),'gem',n=12); [s.torus(r+.02,.04,(sg*x,0,z),'gold',Matrix.Rotation(PI/2,4,'Y'),18,6) for x, z, r in ((.80,9.87,.33),(.92,9.87,.32),(2.0,9.80,.27))]
    [(s.lathe([(0,.16),(.40,.13),(.52,.02),(.52,-.1),(0,-.1)],0,-sg*.32,9.86,'gold',24,Matrix.Rotation(sg*PI/2,4,'X')), s.lathe([(0,.30),(.18,.24),(.30,.08),(.30,0),(0,0)],0,-sg*.38,9.86,'gem',10,Matrix.Rotation(sg*PI/2,4,'X'))) for sg in (1,-1)]
    s.lathe([(.44,0),(.50,.06),(.44,.14),(.34,.18)],0,0,10.15,'gold',20); s.rod((0,0,10.2),(0,0,12.5),.27,'darkZ',14,.25); n = 44
    for k in range(2): s.L.append(of_loft([(math.cos(i*.62+k*PI)*.285,math.sin(i*.62+k*PI)*.285,10.36+i*2.02/n) for i in range(n+1)],[.055]*(n+1),'redP',5)); 
    s.torus(.30,.07,(0,0,11.4),'gold',None,18,6); s.lathe([(.28,0),(.44,.06),(.40,.18),(.56,.36),(.60,.62),(.52,.86),(.30,.98),(0,1.0)],0,0,12.35,'bronze',22); s.torus(.585,.06,(0,0,12.93),'gold',None,24,6); [s.lathe([(0,.16),(.16,.12),(.24,0),(0,0)],math.cos(a)*.56,math.sin(a)*.56,12.93,'gem',10,Matrix.Rotation(a,4,'Z')@Matrix.Rotation(PI/2,4,'Y')) for a in (0,PI/2,PI,1.5*PI)]
    return s
def of_loft(P, Rr, m, n=12):
    P = [V3(p) for p in P]; S = []; up_ = V3((.01,.02,1)) if abs((P[-1]-P[0]).normalized().z) < .9 else V3((1,.02,0)); x = None
    for i, p in enumerate(P):
        d = (P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); x = (d.cross(up_) if x is None else x-d*x.dot(d)).normalized(); y = d.cross(x); S.append([tuple(p+(x*math.cos(a)+y*math.sin(a))*Rr[i]) for a in [k*2*PI/n for k in range(n)]])
    co = [c for r in S for c in r]; F = [(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(len(P)-1) for k in range(n)]+[tuple(range(n))[::-1],tuple(range((len(P)-1)*n,len(P)*n))]; o = Geo(co, F, m); C_ = np.array([tuple(p) for p in P]); nn = o.co-np.repeat(C_,n,0); nn /= np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9); no = nn[o.lv]; no[-2*n:] = o.no[-2*n:]; o.no = no; return o
s = sword(); s.put(0,0,0,1.15,1.5); s = Mod(); r_ = random.Random(6)
for i in range(26): # the ground broke where it went in
    a = i*2.4+r_.uniform(-.2,.2); d = .75+1.15*(i/26)**.8; k = r_.uniform(.45,.95)*(1.25-.5*i/26); o = geo.ball(k,(0,0,0),'rock',(1.15,.62,.95),7); o.co = o.co*(1+.18*np.sin(o.co[:,[1]]*7+i)); o.no = o.flat(); o.transform(Matrix.Translation((math.cos(a)*d*1.25,math.sin(a)*d*.95,1.12+.10*k))@Matrix.Rotation(a,4,'Z')@Matrix.Rotation(-.55+r_.uniform(-.3,.3),4,'Y')); s.add(o)
rubble(s,0,0,3.3,24,r_,('rock','marbD','mosa'),.26,1.13)
P = [(math.cos(t)*(1.02 if abs(math.cos(t)) > .5 else .9),math.sin(t)*.36,2.35+t*.12) for t in np.arange(0,2*PI*3.2,PI/6)]
for i, (a_, b_) in enumerate(zip(P,P[1:])): d = V3(b_)-V3(a_); s.torus(.115,.042,tuple((V3(a_)+V3(b_))/2),'iron',d.to_track_quat('X','Z').to_matrix().to_4x4()@Matrix.Rotation(PI/2*(i%2),4,'X')@Matrix.Scale(1.9,4,(1,0,0)),8,4)
for sg in (-1,1): chain(s,(sg*1.0,-sg*.3,2.4),(sg*3.0,-sg*2.6,1.24),'iron',.18,.5,.045); chain(s,(sg*3.0,-sg*2.6,1.22),(sg*4.1,-sg*1.4,1.22),'iron',.18,0,.045)
s.put(0,0,0,1.15*(1-1.5),1.5)
# ── four times: gate, ramp, wall of planks, tower, scaffolds
def pier(s, x):
    y = 15; s.box(x-1.02,x+1.02,y-1.02,y+1.02,0,.35,'marbD',.05); s.box(x-.92,x+.92,y-.92,y+.92,.35,1.75,'ashP',.03); [mould_all(s,x,y,.92,z_,p,m_) for z_, p, m_ in ((.35,[(.10,0),(.10,.10),(0,.22)],'marb'),(1.62,[(0,0),(.06,.03),(.12,.12),(.12,.24),(0,.24)],'marb'))]; s.box(x-.55,x+.55,y-.96,y+.96,.68,1.5,'fres',.03); s.box(x-.96,x+.96,y-.55,y+.55,.68,1.5,'fres',.03); s.box(x-.66,x+.66,y-.66,y+.66,1.8,9.7,'ashP',.03)
    for sx in (-1,1):
        for sy in (-1,1): cx, cy = x+sx*.60, y+sy*.60; s.lathe([(.37,0),(.405,.03),(.415,.07),(.40,.12),(.36,.15),(.31,.17),(.305,.21),(.335,.24),(.34,.27),(.325,.31),(.295,.34)],cx,cy,1.86,'marb',28); fluted(s,cx,cy,2.2,9.05,.285,.25,'marb',14); capital(s,cx,cy,9.05,.25,.72,'marb',6,.34)
    s.box(x-1.08,x+1.08,y-1.08,y+1.08,9.74,9.96,'marb',.04); s.torus(.0001,.0001,(x,y,5),'marb',None,3,3) if False else None; mould_all(s,x,y,1.02,9.96,[(0,0),(.05,.0),(.05,.22),(.14,.30),(.14,.42),(.36,.58),(.36,.72),(0,.72)],'marb'); s.box(x-1.38,x+1.38,y-1.38,y+1.38,10.66,11.0,'marb',.05); s.box(x-1.0,x+1.0,y-1.0,y+1.0,9.9,10.7,'marbD',0)
    for z_ in (4.4,7.0): mould_all(s,x,y,.66,z_,[(0,0),(.06,.02),(.06,.16),(0,.18)],'bronze')
def mould_all(s, x, y, h, z, pr, m): # a moulding round all four sides of a square block
    for k in range(4):
        t = Matrix.Translation((x,y,z))@Matrix.Rotation(k*PI/2,4,'Z')
        for (a, b), (c, d) in zip(pr, pr[1:]): e = np.array((t.to_3x3()@V3((0,-(d-b),a-c)))[:]); s.q([tuple(t@V3(v)) for v in ((-h-a,-h-a,b),(h+a,-h-a,b),(h+c,-h-c,d),(-h-c,-h-c,d))], e if e@e > 1e-12 else (0,0,1), m)
def gate(k):
    s = Mod(); [pier(s,sg*8.3) for sg in (-1,1)]
    s.box(-10,10,13.78,16.22,11,12.3,'marbD',.03)
    for sg in (-1,1): # both faces
        y = 13.78 if sg < 0 else 16.22; f = lambda x0, x1, pr, z, m: mould(s,x0,x1,y,pr,z,m,sg); f(-10,10,[(0,0),(.04,0),(.04,.13),(.08,.13),(.08,.27),(.12,.27),(.12,.36),(0,.36)],11.0,'marb'); f(-10,10,[(0,0),(.09,.02),(.13,.09),(0,.09)],12.12,'marb'); dentils(s,-10,10,y+sg*.02,12.10,'marb',.16,.15,.14,sg); f(-10.1,10.1,[(0,0),(.10,.02),(.22,.12),(.22,.30),(0,.30)],12.30,'marb')
        s.q([(-10,y+sg*.01,11.36),(10,y+sg*.01,11.36),(10,y+sg*.01,12.12),(-10,y+sg*.01,12.12)],(0,sg,0),'fres',[(0,0),(1,0),(1,.04),(0,.04)]); 
        for x, t_ in zip((-4.6,4.6) if sg < 0 else (4.6,-4.6), (('SVRGE · PVGNA','VINCE · REGNA'),('SOL · INVICTVS','SEMPER · ALTE'))[k%2] if sg < 0 else (('AVE · CAESAR','GLADIVS · REX'),('VOLA · FORTIS','ARENA · AETERNA'))[k%2]): o = letters(t_,.52,'lett',.09); o.transform(Matrix.Translation((x,y+sg*.04,11.73))@Matrix.Rotation(0 if sg < 0 else PI,4,'Z')); s.add(o)
        for x in (-8.3,8.3): (LIONM.into(s,x,y+sg*.10,11.72,0 if sg < 0 else PI,.62))
        LION.into(s,0,y+sg*.28,11.70,0 if sg < 0 else PI,1.35)
        for x in (-1.15,1.15): s.box(x-.07,x+.07,y-.02 if sg > 0 else y-.14,y+.14 if sg > 0 else y+.02,10.9,12.2,'iron',.02); [s.ball(.06,(x,y+sg*.15,z_),'iron',n=6) for z_ in (11.05,11.55,12.05)]
    s.q([(-10.15,13.55,12.62),(10.15,13.55,12.62),(10.15,16.45,12.62),(-10.15,16.45,12.62)],(0,0,1),'pav'); [s.q([(sg*10.15,13.55,12.3),(sg*10.15,16.45,12.3),(sg*10.15,16.45,12.62),(sg*10.15,13.55,12.62)],(sg,0,0),'marb') for sg in (-1,1)]; s.q([(-10.15,13.55,12.3),(10.15,13.55,12.3),(10.15,16.45,12.3),(-10.15,16.45,12.3)],(0,0,-1),'marb')
    s.rod((0,13.7,11),(0,16.3,11),.20,'iron',14); [s.lathe([(0,.16),(.24,.14),(.42,.04),(.42,-.08),(0,-.08)],0,15+sg*.95,11.0,'bronze',18,Matrix.Rotation(-sg*PI/2,4,'X')) for sg in (-1,1)]; [s.box(-.5,.5,15+sg*.85-.12,15+sg*.85+.12,10.62,11.02,'iron',.04) for sg in (-1,1)]
    for sg in (-1,1): # torn cloth and a chain on every pier
        x = sg*8.3; f = lambda u, v: (x+(u-.5)*1.5+.05*math.sin(v*7),13.02+.06*math.sin(u*11+v*2)*(.3+v)-.02*v,9.7-5.0*v-.35*math.sin(u*17+k)*v**8); s.grid(f,14,12,'bann'); s.rod((x-.85,13.05,9.72),(x+.85,13.05,9.72),.05,'bronze',7)
    [foot(sg*8.3-1.02,sg*8.3+1.02,13.98,16.02,1.0,.26,k*2+sg+90).put(k*45,0,15) for sg in (-1,1)]; s.put(k*45,0,15)
def split(o, gap): # room for the lion in the middle of the words
    o.co = o.co.copy(); return o
def ramp(k):
    s = Mod(); y0, y1 = 18.6, 30.0; sl = 6/(y1-y0); z = lambda y: (y-y0)*sl; n = 19
    s.q([(-2.86,y0,0),(2.86,y0,0),(2.86,y1,6),(-2.86,y1,6)],(0,-1,2),'pav'); s.q([(-3.2,y1,6),(3.2,y1,6),(3.2,33.5,6),(-3.2,33.5,6)],(0,0,1),'pav')
    for i in range(n): y = y0+.55+i*(y1-y0-.6)/n; s.box(-2.8,2.8,-.07,.07,-.03,.045,'marbD',.02).transform(Matrix.Translation((0,y,z(y)))@Matrix.Rotation(math.atan(sl),4,'X'))
    for sg in (-1,1):
        x = sg*3.2; xi = sg*2.86; s.q([(x,y0,0),(x,y1,6),(x,33.2,6),(x,33.2,0)],(sg,0,0),'ashP'); c = [(xi,y0-.12,.0),(x+sg*.05,y0-.12,.0),(x+sg*.05,y1,6.08),(xi,y1,6.08)]; s.q(c,(0,-1,2),'marb'); s.q([(xi,y0-.12,-.1),(xi,y1,5.9),(xi,y1,6.08),(xi,y0-.12,.0)],(-sg,0,0),'marb'); s.q([(x+sg*.05,y0-.12,-.35),(x+sg*.05,y1,5.7),(x+sg*.05,y1,6.08),(x+sg*.05,y0-.12,.0)],(sg,0,0),'marb'); s.box(min(xi,x),max(xi,x),y1,32.8,6,6.12,'marb',.02)
        for yc, w_ in ((24.4,1.15),(27.6,1.75)): # blind arches in its side
            h_ = z(yc-w_)-.55-w_; pts = [(yc-w_,0),(yc+w_,0)]+[(yc+w_*math.cos(PI*i/10),h_+w_*math.sin(PI*i/10)) for i in range(11)]; s.q([(x+sg*.012,a_,b_) for a_, b_ in pts],(sg,0,0),'hole' if False else 'ashD'); t = Mod(); archring(t,0,h_,w_,.26,0,.10,'marb',n=9); t.done(); [o.transform(Matrix.Translation((x,yc,0))@Matrix.Rotation(sg*PI/2,4,'Z')) for o in t.L]; s.L += t.L
        s.box(sg*3.0-.20,sg*3.0+.20,30,32.8,6.12,6.8,'ashP',.03); s.box(sg*3.0-.28,sg*3.0+.28,29.92,32.88,6.8,7.0,'marb',.04); s.box(sg*3.0-.30,sg*3.0+.30,29.86,30.46,6,7.02,'marb',.04); LIONM.into(s,sg*3.0,29.80,6.52,0,.5); s.box(sg*3.05-.42,sg*3.05+.42,18.05,18.75,0,.62,'marbD',.06); s.ball(.34,(sg*3.05,18.4,.92),'marb',n=14)
    s.q([(-2.86,y0-.12,0),(2.86,y0-.12,0),(2.86,y0,0.02),(-2.86,y0,.02)],(0,0,1),'marb'); s.put(k*90,0,D)
def planks(k): # siege wall on three legs, painted, with iron on it
    s = Mod(); x0, x1, y0, y1, z0, z1 = -7.6,-6.6,20.,30.,1.3,8.4; r_ = random.Random(k+40); n = 20
    for i in range(n): a = y0+i*(y1-y0)/n; b = a+(y1-y0)/n-.015; d = r_.uniform(0,.05); s.box(x0+d,x1-r_.uniform(0,.05),a,b,z0+r_.uniform(-.12,.1),z1-r_.uniform(0,.04),'woodZ' if i%5 else 'darkZ',.03)
    m = 'redP' if k%2 == 0 else 'blueP'
    for z_ in (1.95,4.85,7.75): 
        for sg, x in ((-1,x0),(1,x1)): s.box(min(x,x+sg*.05),max(x,x+sg*.05),y0-.02,y1+.02,z_-.17,z_+.17,'iron',.01); [s.ball(.07,(x+sg*.05,y0+.25+i*.5,z_),'iron',n=4) for i in range(n)]
    for y in (20.4,25.,29.6): s.box(-7.35,-6.85,y-.2,y+.2,0,1.6,'darkZ',.04); s.box(-7.9,-6.3,y-.24,y+.24,0,.26,'darkX',.04)
    for sg, x in ((-1,x0-.01),(1,x1+.01)): t = Mod(); [shield(t,(q-1)*2.9,0,6.3 if q == 1 else 3.4,.95 if q == 1 else .82,m,0,q%2 ^ 1) for q in range(3)]; t.done(); [o.transform(Matrix.Translation((x,25,0))@Matrix.Rotation(sg*PI/2,4,'Z')) for o in t.L]; s.L += t.L
    s.box(x0-.05,x1+.05,y0-.05,y1+.05,z1-.02,z1+.0,'darkY',0); s.put(k*90,0,18) if k < 4 else s.put(k*90,21,24)
def tower(k):
    s = Mod(); a, b = 15.5, 23.0; r_ = random.Random(k+9); c = 19.25; s.box(a+.05,b-.05,a+.05,b-.05,0,4.2,'ashP',.05); T = lambda x, y, h, z, pr, m: mould_all(s,x,y,h,z,pr,m); T(c,c,3.75,0,[(.22,0),(.22,.45),(.12,.62),(0,.72)],'marbD'); T(c,c,3.75,3.72,[(0,0),(.08,.03),(.08,.2),(.20,.34),(.20,.48),(0,.48)],'marb'); s.box(15.3,23.2,15.3,23.2,4.2,4.5,'marb',.05); s.q([(15.45,15.45,4.503),(23.1,15.45,4.503),(23.1,23.1,4.503),(15.45,23.1,4.503)],(0,0,1),'pav')
    for i in range(4): # corner stones
        x, y = (a if i in (0,3) else b), (a if i < 2 else b)
        for j in range(5): e = .95 if j%2 else .62; f = .62 if j%2 else .95; s.box(x-(.05 if x == a else e),x+(e if x == a else .05),y-(.05 if y == a else f),y+(f if y == a else .05),.72+j*.6,.72+j*.6+.57,'marbD',.05)
    for t_ in range(4): # a niche with a relief on every side
        g_ = Mod(); archring(g_,0,2.2,.95,.24,-3.75,.10,'marb',n=9); g_.q([(-.95,-3.765,.72),(.95,-3.765,.72)]+[(.95*math.cos(PI*i/10),-3.765,2.2+.95*math.sin(PI*i/10)) for i in range(11)],(0,-1,0),'fres'); [g_.box(sg*1.07-.12,sg*1.07+.12,-3.85,-3.7,.72,2.2,'marb',.02) for sg in (-1,1)]; shield(g_,0,-3.80,2.05,.62,'bronze',0,1); g_.done(); [o.transform(Matrix.Translation((c,c,0))@Matrix.Rotation(t_*PI/2,4,'Z')) for o in g_.L]; s.L += g_.L
    u0, u1 = 18.6, 23.2; uc = 20.9; s.box(u0+.12,u1-.12,u0+.12,u1-.12,4.5,7.7,'ashP',.04); T(uc,uc,2.18,4.5,[(.14,0),(.14,.3),(0,.45)],'marb'); T(uc,uc,2.18,7.45,[(0,0),(.08,.02),(.08,.2),(.22,.34),(.22,.5),(0,.5)],'marb'); s.box(u0,u1,u0,u1,7.9,8.2,'marb',.05)
    for i in range(4): x, y = (u0+.28 if i in (0,3) else u1-.28), (u0+.28 if i < 2 else u1-.28); column(s,x,y,4.75,7.95,.20,n=12)
    for t_ in range(4): g_ = Mod(); g_.box(-1.25,1.25,-2.24,-2.1,5.25,7.15,'marb',.03); g_.q([(-1.1,-2.25,5.4),(1.1,-2.25,5.4),(1.1,-2.25,7.0),(-1.1,-2.25,7.0)],(0,-1,0),'fres',[(0,0),(1,0),(1,.72),(0,.72)]); LIONS.into(g_,0,-2.32,6.2,0,.9); g_.done(); [o.transform(Matrix.Translation((uc,uc,0))@Matrix.Rotation(t_*PI/2,4,'Z')) for o in g_.L]; s.L += g_.L
    x0, x1, y0, y1 = 12.6, 15.4, 18, 22.4 # the step beside it: an altar
    s.box(x0+.12,x1-.02,y0+.12,y1-.12,0,2.0,'ashP',.04); s.box(x0,x1+.05,y0,y1,1.86,2.2,'marb',.05); s.box(x0,x1,y0,y1,0,.34,'marbD',.05); [s.box(x0+.05,x0+.16,yy-.62,yy+.62,.55,1.68,'fres',.02) for yy in (19.3,21.1)]; [s.box(xx,xx+1.0,y-.0,y+.10,.55,1.68,'fres',.02) for xx in (13.5,) for y in (y0+.05,y1-.15)]; [blade(s,x0+.02,yy,.62,.86) for yy in ()]; 
    for i, (x, y, q) in enumerate(((13.4,18.9,.9),(14.6,21.7,.7))): s.lathe([(0,0),(.20,0),(.14,.06),(.32,.34),(.34,.52),(.15,.74),(.11,.88),(.18,.94),(0,.94)],x,y,2.2,'clay' if i else 'bronze',14).transform(Matrix.Identity(4))
    bz(s,uc,uc,8.2,1.25); rubble(s,15.2,23.9,1.0,9,r_,big=.7); rubble(s,24.0,15.6,.9,8,r_,big=.6); s.put(k*90,17.5,17.5)
    q = foot(15.3,23.2,15.3,23.2,1.4,.42,k+70); q.put(k*90,17.5,17.5)
def bz(s, x, y, z, k): # fire bowl on three lion legs
    t = Mod(); t.lathe([(0,0),(.46,0),(.46,.10),(.30,.16),(0,.16)],0,0,0,'bronze',12); t.lathe([(0,.02),(.34,.04),(.64,.20),(.84,.50),(.92,.62),(.92,.70),(.80,.70),(.66,.46),(0,.34)],0,0,.86,'bronze',20); t.torus(.90,.06,(0,0,1.54),'gold',None,20,4); t.lathe([(.0,.42),(.12,.4),(.10,.1),(.2,0),(0,0)],0,0,.16,'bronze',8); t.lathe([(0,.03),(.70,0),(0,0)],0,0,1.36,'ember',12)
    for i in range(3): a = i*2*PI/3+.5; c, s_ = math.cos(a), math.sin(a); t.L.append(of_loft([(c*.70,s_*.70,0),(c*.56,s_*.56,.18),(c*.40,s_*.40,.55),(c*.56,s_*.56,.95),(c*.74,s_*.74,1.14)],[.10,.065,.055,.06,.08],'bronze',6)); t.ball(.13,(c*.74,s_*.74,.08),'bronze',(1,1,.7),8)
    for i in range(9): a = i*2.4; t.rod((math.cos(a)*.55,math.sin(a)*.55,1.36),(math.cos(a+2.6)*.30,math.sin(a+2.6)*.30,1.60+.1*(i%3)),.055,'hole',5,.04)
    t.into(s,x,y,z,0,k)
def scaffold(s, x0, x1, y0, y1, h, r_, cloth): # posts, crossed poles, a floor of planks, a ladder, ropes round the joints
    P = [(x+.2,y+.2) for x in (x0+.15,x1-.55) for y in (y0+.15,y1-.55)]; [s.rod((x,y,-.1),(x,y,h+(.75 if i%3 else .45)),.17,'darkZ',8,.14) for i, (x, y) in enumerate(P)]; A = [(0,1),(2,3),(0,2),(1,3)]
    lv = [0.35]+[h*q for q in ((.36,.70) if h < 11 else (.27,.52,.77))]+[h-.42]
    for z in lv[1:]: [s.rod((P[a][0]+(P[a][0]-P[b][0])*.08,P[a][1]+(P[a][1]-P[b][1])*.08,z),(P[b][0]+(P[b][0]-P[a][0])*.08,P[b][1]+(P[b][1]-P[a][1])*.08,z+r_.uniform(-.06,.06)),.10,'woodX' if a+b in (2,4) else 'woodY',7,.085) for a, b in A]; [s.torus(.19,.04,(x,y,z+q),'rope',Matrix.Rotation(.3*sg,4,'X'),7,3) for x, y in P for q, sg in ((-.07,1),(.05,-1))]
    for i, (z0, z1) in enumerate(zip(lv, lv[1:])): a, b = A[(i*3)%4]; s.rod((*P[a],z0+.1),(*P[b],z1-.1),.075,'darkZ',6); a, b = A[(i*3+1)%4]; s.rod((*P[b],z0+.1),(*P[a],z1-.1),.075,'darkZ',6)
    n = round((x1-x0)/.42); [s.box(x0+i*(x1-x0)/n+.01,x0+(i+1)*(x1-x0)/n-.01,y0+r_.uniform(0,.12),y1-r_.uniform(0,.12),h-.13,h-r_.uniform(0,.02),'woodY',.015) for i in range(n)]; [s.box(x0,x1,y-.09,y+.09,h-.42,h-.13,'darkX',.02) for y in (y0+.35,(y0+y1)/2,y1-.35)]
    q = (y0+y1)/2; [s.rod((x0-.12,q+o,.0),(x0+.02,q+o,h+.9),.055,'woodZ',6) for o in (-.32,.32)]; [s.rod((x0-.12+.14*i*.42/(h+.9),q-.36,.4+i*.42),(x0-.12+.14*i*.42/(h+.9),q+.36,.4+i*.42),.035,'woodY',5) for i in range(int((h+.2)/.42))]
    if cloth: f = lambda u, v: (x1-.35+.05*math.sin(v*9)+.12*v,y0+.35+(y1-y0-.7)*u,h-.45-(h*.42+.35*math.sin(u*9))*v+.12*math.sin(PI*u)*0); s.grid(f,12,8,'canv',True)
def fallen(k, x0, y0): # a column that fell over long ago
    s = Mod(); r_ = random.Random(k+177+int(x0)); x = -14.2
    for i, (a, b) in enumerate(((9.45,10.9),(10.95,12.5),(12.62,14.15))): t = Mod(); fluted(t,0,0,a,b,.72,.70,'marb',14); [t.lathe([(0,0),(.70,0)],0,0,z_,'marbD',20,Matrix.Identity(4) if z_ == b else Matrix.Rotation(PI,4,'X')) for z_ in (a,b)]; t.done(); [o.transform(Matrix.Translation((x+r_.uniform(-.05,.05),0,.70))@Matrix.Rotation(i*.7,4,'Y')@Matrix.Rotation(-PI/2,4,'X')) for o in t.L]; s.L += t.L
    rubble(s,-14.4,14.9,.9,8,r_,big=.55); rubble(s,-15.2,10.4,.7,6,r_,big=.4); s.put(k*90,x0,y0); foot(-15.0,-13.4,9.2,14.3,.9,.34,k+55).put(k*90,x0,y0)
def crates(k, x0, y0):
    s = Mod()
    for x_, y_, w_, h_, q in ((4.25,26.8,1.2,.78,.06),(5.75,26.75,1.5,1.32,-.05),(4.3,26.8,1.0,.55,-.2)): # crates and a barrel
        z_ = .78 if q == -.2 else 0; t = Mod(); w2, d2 = w_/2, .52; t.box(-w2,w2,-d2,d2,0,h_,'woodX',.03); [t.box(-w2-.03,w2+.03,-d2-.03,d2+.03,z,z+.11,'darkX',.02) for z in (0,h_-.11)]; [t.box(sg*w2-.07 if sg > 0 else -w2-.03,w2+.03 if sg > 0 else -w2+.07,-d2-.035,d2+.035,0,h_,'darkZ',.02) for sg in (-1,1)]; t.into(s,x_,y_,z_,q)
    s.put(k*90,x0,y0)
def victory(k, x, y): # a tall column with a soldier on top; an arm to each side with something to swing from
    s = Mod(); t = lambda h, z, pr, m: mould_all(s,x,y,h,z,pr,m); r_ = random.Random(k*3+int(x)); s.box(x-1.5,x+1.5,y-1.5,y+1.5,0,2.3,'ashP',.05); t(1.5,0,[(.24,0),(.24,.34),(.12,.52),(0,.60)],'marbD'); t(1.5,2.05,[(0,0),(.07,.03),(.07,.18),(.16,.30),(.16,.46),(0,.55)],'marb'); s.box(x-1.6,x+1.6,y-1.6,y+1.6,2.4,2.6,'marb',.04)
    for a in range(4): g_ = Mod(); g_.q([(-1.05,-1.512,.78),(1.05,-1.512,.78),(1.05,-1.512,1.90),(-1.05,-1.512,1.90)],(0,-1,0),'fres',[(0,0),(1,0),(1,.5),(0,.5)]); [g_.box(a0,a1,-1.56,-1.48,b0,b1,'marb',.02) for a0, a1, b0, b1 in ((-1.16,1.16,.68,.80),(-1.16,1.16,1.88,2.0),(-1.16,-1.03,.68,2.0),(1.03,1.16,.68,2.0))]; LIONS.into(g_,0,-1.60,1.34,0,.62); g_.done(); [o.transform(Matrix.Translation((x,y,0))@Matrix.Rotation(a*PI/2,4,'Z')) for o in g_.L]; s.L += g_.L
    s.lathe([(1.22,0),(1.28,.10),(1.22,.24),(1.04,.30),(1.12,.42),(1.02,.54),(.95,.60)],x,y,2.6,'marb',24); fluted(s,x,y,3.2,13.7,.93,.80,'marb',20); capital(s,x,y,13.6,.80,1.45,'marb',8,1.36); s.box(x-1.45,x+1.45,y-1.45,y+1.45,14.95,15.8,'marb',.06); SPEAR.into(s,x,y,15.8,0,.44)
    for z_ in (6.2,10.2): s.torus(.96,.10,(x,y,z_),'bronze',None,24,6); [s.ball(.10,(x+math.cos(a*PI/4)*1.02,y+math.sin(a*PI/4)*1.02,z_),'gold',n=6) for a in range(8)]
    for a, m_ in ((.5,'redP'),(3.6,'blueP')): shield(s,x+.0,y-1.05 if a < 1 else y-1.02,8.2,.78,m_,.0) if a < 1 else None
    s.rod((x-3.8,y,13.5),(x+3.8,y,13.5),.17,'bronze',10); s.torus(.94,.13,(x,y,13.5),'bronze',None,24,6)
    for sg in (-1,1): s.ball(.27,(x+sg*3.9,y,13.5),'gold',n=12); s.rod((x+sg*.9,y,11.6),(x+sg*2.9,y,13.4),.085,'bronze',8); s.torus(.24,.07,(x+sg*3.4,y,13.42),'iron',Matrix.Rotation(PI/2,4,'X'),12,5)
    rubble(s,x+1.9,y+1.6,.8,5,r_,big=.45); s.put(k*90); foot(x-1.72,x+1.72,y-1.72,y+1.72,1.1,.30,k+33).put(k*90)
def platform(q): # planks on four chains, hung from one of the long ropes
    s = Mod(); y0 = 46.; r_ = random.Random(int(q)); n = 15; w = 6.4/n
    for i in range(n): a = -3.2+i*w; s.box(a+.012,a+w-.012,y0-3.2+r_.uniform(0,.12),y0+3.2-r_.uniform(0,.12),13.36,13.5-r_.uniform(0,.015),'woodY' if i%6 else 'darkY',.015)
    for y in (-2.75,0,2.75): s.box(-3.2,3.2,y0+y-.14,y0+y+.14,13.1,13.36,'darkX',.02)
    for sg in (-1,1): s.box(sg*3.12-.07,sg*3.12+.07,y0-3.2,y0+3.2,13.08,13.52,'iron',.01); [s.ball(.06,(sg*3.2,y0+e*.8,13.3),'iron',n=4) for e in range(-3,4)]; s.torus(.42,.055,(sg*1.5,y0,12.66),'bronze',Matrix.Rotation(PI/2,4,'X'),18,6)
    c = (0,y0,18.6); [chain(s,(sx*2.95,y0+sy*2.95,13.5),c,'iron',.20,0,.055) for sx in (-1,1) for sy in (-1,1)]; [s.torus(.20,.05,(sx*2.95,y0+sy*2.95,13.55),'iron',Matrix.Rotation(PI/2,4,'X'),10,4) for sx in (-1,1) for sy in (-1,1)]; s.torus(.32,.08,(0,y0,18.7),'bronze',Matrix.Rotation(PI/2,4,'X'),16,6); z1 = ropeZ(q,y0); s.rod((0,y0,19),(0,y0,z1),.07,'rope',6); s.torus(.16,.07,(0,y0,z1),'rope',Matrix.Rotation(PI/2,4,'X'),8,5)
    s.grid(lambda u, v: (-3.24-.03*math.sin(u*9),y0+(u-.5)*2.2,13.05-2.7*v-.25*math.sin(u*PI)*(v > .99)+.05*math.sin(u*14+v*3)),10,8,'bann',True); s.put(q)
def yard(k):
    s = Mod(); r_ = random.Random(k+77); scaffold(s,-32,-27,44,49,9.9,r_,True); scaffold(s,46,50,15,20,12.9,r_,False)
    xx, yy = 18.2, 62.0; q = Mod(); [q.rod((x_,.0,0),(x_,-.0,1.7),.06,'darkZ',7) for x_ in (-1.1,1.1)]; [q.rod((-1.2,-.05,z_),(1.2,-.05,z_),.05,'darkX',7) for z_ in (.75,1.55)]; [blade(q,-.85+i*.42,-.16,.16,1.35 if i%2 else 1.1) if i%3 else (q.rod((-.85+i*.42,-.22,0),(-.85+i*.42,-.02,2.5),.028,'woodZ',6), q.lathe([(0,.34),(.07,.10),(.03,0),(0,0)],-.85+i*.42,-.02,2.5,'steelB',6)) for i in range(5)]; q.into(s,xx,yy,0,-.29) # a rack of weapons by the wall, things left lying in the sand
    for i in range(16):
        a = r_.uniform(-.78,.78); d = r_.uniform(13,26) if i < 6 else r_.uniform(33,63); x_, y_ = math.sin(a)*d, math.cos(a)*d; b = [abs(x_-u) < e and abs(y_-v) < f for u, v, e, f in ((-14.2,13.8,2.5,4),(15,17.8,3,2),(11.6,11.6,2,2),(0,58,4.5,16),(0,44,2.5,2.5),(-7,43,2,6.5),(14,49,2,6.5),(36.5,36.5,6,6),(-36.5,36.5,6,6),(-29.5,46.5,4,4),(48,17.5,4,4),(-17.5,48,4,4),(24,55,2.5,4.5),(30,50,3,3),(-17,56,3,3),(5,60,3,2),(18,62,3,2),(-50,30,3,3))]
        if any(b): continue
        t = Mod(); blade(t,0,0,-.30,1.45); t.done(); [o.transform(Matrix.Translation((x_,y_,0))@Matrix.Rotation(r_.uniform(0,6),4,'Z')@Matrix.Rotation(r_.uniform(-.35,.35),4,'X')) for o in t.L] if i%3 else [o.transform(Matrix.Translation((x_,y_,.05))@Matrix.Rotation(r_.uniform(0,6),4,'Z')@Matrix.Rotation(PI/2-.02,4,'X')) for o in t.L]; s.L += t.L
        if i%3 == 0: shield(s,x_+.9,y_+.4,.10,.62,('redP','blueP')[i%2],-PI/2+.06)
    for x_, y_ in ((11.6,11.6),(0,44)): s.lathe([(0,.10),(1.05,.10),(1.12,.06),(1.55,.05),(1.62,0)],x_,y_,0,'marbD',32)
    T4 = lambda x_, h_, y_: ([x_,h_,-y_],[y_,h_,x_],[-x_,h_,y_],[-y_,h_,-x_])[k]
    for g_ in (-37.5,-7.5,7.5,37.5): p = P0(g_,34.6+D,6); bz(s,p[0],p[1],6,1.); s.box(-.95,.95,-.95,.95,0,.10,'marb',.03).transform(Matrix.Translation((p[0],p[1],5.98))@Matrix.Rotation(-rad(g_),4,'Z')); LAMPS.append((*T4(p[0],8.4,p[1]),240))
    LAMPS.append((*T4(38.4,11.2,38.4),420)); s.put(k*90)
for k in range(8): gate(k); planks(k); platform(22.5+k*45)
for k in range(4): ramp(k); tower(k); yard(k); fallen(k,0,2); fallen(k,38.2,43.2); crates(k,0,33); crates(k,10,-9); victory(k,30,50); victory(k,-17,56)
# ── green things that grow on ruins (world.py wants game axes: x, up, -y)
def leaves(q, r, z, k, n, seed, big=.55): p = P0(q,r+D,z); foliage([(p[0],z,-p[1],k)]+[(p[0]+R.uniform(-1,1)*k,z-R.uniform(.1,.9)*k,-p[1]+R.uniform(-1,1)*k*.6,k*.6) for _ in range(2)],n,big,R.randrange(3),seed,.8,.74)
for i, (q, r, z, k) in enumerate(((116,51.0,24.6,.9),(120,51.3,19.5,.8),(127,51.2,18.2,.9),(134,50.8,17.0,1.0),(158,50.6,16.4,.9),(171,50.8,17.2,.9),(182,51.1,19.6,.8),(189,51.0,24.4,1.0),(201,51.2,26.6,.9),(97,51.0,27.8,.9),(146,50.7,16.0,.7),(88,50.9,24.2,.6),(212,50.9,25.0,.8))): leaves(q,r,z,k,70,i+3)
# ── what is outside: hills, an aqueduct, pines and red roofs in the haze
s = Mod(); s.grid(lambda u, v: (math.sin(u*2*PI)*(87+v*v*300),math.cos(u*2*PI)*(87+v*v*300),-1+(v>.3)*((v-.3)*34*(.5+.5*math.sin(u*2*PI*5+v*4)*math.sin(u*2*PI*3+1)))),96,14,'hill'); s.put()
s = Mod()
for i in range(15): x = -56+i*8; [archwall(s,x,x+8,0,13,x+1.2,x+6.8,8.6,0,2.6,'ashF','ashF',True,8), archwall(s,x,x+8,13,23,x+1.7,x+6.3,18.6,0.2,2.4,'ashF','ashF',True,8)]
s.box(-56,64,-.3,2.9,23,24.2,'ashF',0); s.put(158,0,160,-1); q = Mod(); r_ = random.Random(3)
for i in range(74):
    a = 100+r_.random()*110; d = r_.uniform(106,215); 
    if 148 < d*math.cos(rad(a-158)) < 172: continue
    w, l, h = r_.uniform(5,9), r_.uniform(6,12), r_.uniform(4,9); t = Mod(); t.box(-w/2,w/2,-l/2,l/2,-3,h,'plC',0); t.q([(-w/2-.5,-l/2-.5,h),(w/2+.5,-l/2-.5,h),(w/2+.5,0,h+l*.2),(-w/2-.5,0,h+l*.2)],(0,-1,2),'roofT'); t.q([(-w/2-.5,l/2+.5,h),(w/2+.5,l/2+.5,h),(w/2+.5,0,h+l*.2),(-w/2-.5,0,h+l*.2)],(0,1,2),'roofT'); [t.q([(sg*w/2,-l/2,h),(sg*w/2,l/2,h),(sg*w/2,0,h+l*.2)],(sg,0,0),'plC') for sg in (-1,1)]; [t.q([(x_-.4,-l/2-.02,z_),(x_+.4,-l/2-.02,z_),(x_+.4,-l/2-.02,z_+1.2),(x_-.4,-l/2-.02,z_+1.2)],(0,-1,0),'hole') for x_ in (-w*.25,w*.25) for z_ in (1.5,4.5) if z_+1.5 < h]; t.into(q,*P0(a,d,0),-rad(a)+r_.uniform(-.6,.6))
q.put()
for i, (a, d, h) in enumerate(((112,64,20),(123,70,17),(136,62,21),(148,74,17),(166,66,20),(178,72,18),(191,63,21),(203,68,19))): # stone pines
    p = P0(a,d+D,0); x, z = p[0], -p[1]; wire([(x,-2,z),(x+.4,h*.4,z+.2),(x-.2,h*.85,z)],[.55,.42,.34],'bark',9,4); [rod((x-.1,h*.72,z),(x+math.cos(b)*3.2,h*.95,z+math.sin(b)*3.2),.2,'bark',6,.1) for b in (0,1.3,2.6,3.9,5.2)]; foliage([(x,h+.6,z,3.4)]+[(x+math.cos(b)*3.3,h+.2,z+math.sin(b)*3.3,2.4) for b in (0,1.05,2.1,3.15,4.2,5.25)],190,1.25,2,i+40,.46,.86)
SOL[:] = [dict(b=[round(v,3) for v in (b['p'][0]-b['s'][0]/2,b['p'][0]+b['s'][0]/2,b['p'][1]-b['s'][1]/2,b['p'][1]+b['s'][1]/2,b['p'][2]-b['s'][2]/2,b['p'][2]+b['s'][2]/2)]) for b in BX['boxes'] if not any(b['r']) and not b['clip'] and b['s'][0] < 150]
print('COUNT', sum(arena.COUNT.values()), sorted(((v,*k) for k, v in arena.COUNT.items() if v > 3500), reverse=True))
finish('colosseum',[75,75,36],dict(seek=[[0,6,69]],hide=[]),low=dict(marb=.8,marbD=.8,ash=.8,pav=.8,hill=.02,plC=.06,roofT=.06,sail=.35,sandA=1.1,mosa=1.,ashD=.6,ashF=.05,ashR=.4,hole=.1),extra=dict(step=[2.5,2.,2.5],rings=[[33+D,39.7+D,0,6],[39.6+D,40.3+D,0,7.6]]+[[40.2+D+j*1.1,53+D,0,7.1+j*.8] for j in range(10)]+[[51.2+D,56+D,0,16]],sunbox=[90,90],tall=44,eye=[5,7,16],haze=.0042,hues=[[.17,.24,.06],[.22,.28,.07],[.10,.18,.07],[.5,.3,.2],[.5,.4,.2]]))
