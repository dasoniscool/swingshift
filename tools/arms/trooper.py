# A soldier of Free For All, our own: winter jacket, plate vest with pouches, helmet with goggles, balaclava, gloves, boots. One skin on 19 bones, both fists already closed round something.
# Stands with the arms half out, looking along +Y, feet at 0, 1.82 m to the top of the helmet.
from base import *
from mathutils import noise
box_ = box
def box(size, *a, **k): # small things get one edge, they are never seen close
    if max(size) < .07 or min(size) < .007: k['seg'] = 1
    return box_(size,*a,**k)
def thin(o, ratio): # fewer triangles, the same outline
    m = o.modifiers.new('d','DECIMATE'); m.ratio = ratio; mods(o); return o
X, Y, Z = Vector((1,0,0)), Vector((0,1,0)), Vector((0,0,1)); PI = math.pi
DIR = Vector((math.sin(.80),0,-math.cos(.80))); SHO = Vector((.186,-.012,1.432)); ELB = SHO+DIR*.285; WRI = ELB+DIR*.262; HIP = Vector((.098,.004,.930)); KNE = Vector((.104,.012,.512)); ANK = Vector((.106,-.022,.098)); TOE = Vector((.112,.110,.026))
def mats():
    for n, c, r, m in (('t_coat',(158,162,156),.95,0),('t_pants',(112,117,108),.95,0),('t_vest',(74,78,70),.92,0),('t_pouch',(84,88,78),.92,0),('t_strap',(48,51,47),.9,0),('t_glove',(50,53,51),.92,0),('t_palm',(64,53,42),.75,0),('t_boot',(58,47,38),.7,0),('t_sole',(22,22,23),.9,0),('t_helm',(134,138,130),.93,0),('t_hard',(34,36,38),.6,0),('t_lens',(150,92,34),.10,.9),('t_mask',(38,40,41),.95,0),('t_pad',(30,31,32),.8,0),('t_tag',(196,104,36),.85,0),('t_metal',(120,122,126),.35,1)): mat(n,c,r,m)
def side(v, s): return Vector((v.x*s,v.y,v.z))
BONES = {'Hips':((0,0,.955),(0,0,1.06),None),'Spine':((0,.002,1.06),(0,0,1.22),'Hips'),'Chest':((0,0,1.22),(0,-.012,1.47),'Spine'),'Neck':((0,-.012,1.485),(0,.004,1.575),'Chest'),'Head':((0,.004,1.575),(0,.01,1.80),'Neck')}
for s, n in ((-1,'L'),(1,'R')):
    H = WRI+DIR*.10
    for k, a, b, p in (('Arm',SHO,ELB,'Chest'),('Fore',ELB,WRI,'Arm'+n),('Hand',WRI,H,'Fore'+n),('Leg',HIP,KNE,'Hips'),('Shin',KNE,ANK,'Leg'+n),('Foot',ANK,TOE,'Shin'+n)): BONES[k+n] = (side(a,s),side(b,s),p)
def sm(a, b, x): t = min(max((x-a)/(b-a),0),1); return t*t*(3-2*t)
def rigid(b): return lambda v: {b:1.}
def torso(v): z = v.z; a = sm(1.00,1.12,z); b = sm(1.16,1.30,z); c = sm(1.47,1.56,z); return {'Hips':1-a,'Spine':a*(1-b),'Chest':a*b*(1-c),'Neck':a*b*c}
def armw(s, n):
    def f(v):
        t = (side(v,s)-SHO).dot(DIR); a = sm(-.055,.050,t); b = sm(.245,.325,t); c = sm(.535,.560,t); return {'Chest':1-a,'Arm'+n:a*(1-b),'Fore'+n:a*b*(1-c),'Hand'+n:a*b*c}
    return f
def legw(s, n):
    def f(v):
        a = 1-sm(.86,.985,v.z+(abs(v.x)-.10)*-.25); b = 1-sm(.455,.570,v.z); c = 1-sm(.085,.150,v.z); return {'Hips':1-a,'Leg'+n:a*(1-b),'Shin'+n:a*b*(1-c),'Foot'+n:a*b*c}
    return f
def cloth(o, amp=.004, k=(9,9,26), at=(), seed=0): # hanging folds everywhere, deep ones round the joints: at = (point, axis, reach, depth)
    me = o.data; me.update(); out = []
    for v in me.vertices:
        p = v.co; d = noise.noise(Vector((p.x*k[0]+seed,p.y*k[1],p.z*k[2])))*amp+noise.noise(Vector((p.x*k[0]*2.3,p.y*k[1]*2.3+seed,p.z*k[2]*1.9)))*amp*.45
        for c, ax, r, dp in at:
            q = p-Vector(c); t = q.dot(ax); f = math.exp(-(t/r)**2); w = math.sin(t*2*PI/(r*.62)+noise.noise(p*14+Vector((seed,0,0)))*3.2); d += f*dp*(w*.5+.12)
        out.append(p+v.normal*d)
    for v, p in zip(me.vertices, out): v.co = p
    me.update(); return o
def shell(secs, m, n=40, sub=4, sq=1.15, cap=False): return loft([((0,cy,z),(rx,ry),X,Y) for z, rx, ry, cy in secs], m, n, sub, sq, cap=cap)
def arc(rx, ry, cy, a0, a1, z0, z1, th, m, n=26, tilt=0, bow=0): # a band bent round the face or the head
    vs, fs = [], []
    for i in range(n+1):
        a = a0+(a1-a0)*i/n; s, c = math.sin(a), math.cos(a); u = 1-abs(2*i/n-1)**4*bow
        for R, z in ((0,z0),(0,z1),(th,z1),(th,z0)): zz = (z0+z1)/2+(z-(z0+z1)/2)*u; vs.append((s*(rx+R),cy+c*(ry+R)-tilt*(zz-z0),zz))
    for i in range(n):
        for k in range(4): fs.append((i*4+k,(i+1)*4+k,(i+1)*4+(k+1)%4,i*4+(k+1)%4))
    fs += [(3,2,1,0),tuple(n*4+k for k in range(4))]; o = mesh('arc',vs,fs,m); finish(o,m,.0012,2,None,40); return o
def pouch(w, d, h, p, a=0, flap=True, m='t_pouch'): # on the vest, turned by a round the body
    o = [box((w,d,h),(0,d/2,0),m,.008,seg=2,taper=(2,.95,1))]
    if flap: o += [box((w*1.05,d*1.10,h*.34),(0,d/2,h*.36),m,.007,seg=2), box((w*.30,.004,h*.44),(0,d*1.06,h*.16),'t_strap',.0012,seg=1)]
    for q in (-.25,.12): o.append(box((w*1.01,.003,.012),(0,d+.001,h*q),'t_strap',.001,seg=1))
    j = join('pouch',o); j.rotation_euler = (0,0,a); j.location = p; apply(j,True); return j
def fist(s): # built for the right side in its own frame: D along the arm, N out of the palm, T to the thumb
    D, N, T = Vector((0,1,0)), Vector((0,0,-1)), Vector((-1,0,0)); P = []; pt = lambda d, n, t: D*d+N*n+T*t
    P.append(box((.080,.082,.030),pt(.050,.002,-.004),'t_glove',.011)); P.append(box((.052,.050,.034),pt(.012,.002,-.002),'t_glove',.012))
    for i in range(4):
        L = (.044,.047,.045,.036)[i]; r = (.0108,.0112,.0108,.0098)[i]; c = pt(.088-(.002,0,.002,.006)[i],.000,.030-.0205*i); a = .85
        for k, (l, b) in enumerate(((L,1.05),(L*.66,1.05),(L*.56,.6))): e = c+(D*math.cos(a)+N*math.sin(a))*l; P.append(tube(c,e,r*(1-.05*k),r*(.95-.05*k),'t_glove',12,.0002)); P.append(ball(r*(1-.05*k),c,'t_glove',(1,1,1),10)); c = e; a += b
        P.append(ball(r*.86,c,'t_glove',(1,1,1),10))
    c = pt(.022,.012,.034)
    for l, v in ((.046,(.62,.30,.72)),(.032,(.70,.66,.05)),(.026,(.55,.72,-.42))): v = (D*v[0]+N*v[1]+T*v[2]).normalized(); e = c+v*l; P.append(tube(c,e,.0128,.0115,'t_glove',12,.0002)); P.append(ball(.0126,c,'t_glove',(1,1,1),10)); c = e
    P.append(ball(.0112,c,'t_glove',(1,1,1),10)); h = blob(P,['t_glove','t_palm'],.0030,5,.30)
    for p in h.data.polygons:
        if p.normal.dot(N) > .35: p.material_index = 1
    out = [h, box((.072,.020,.010),pt(.082,-.0165,-.001),'t_pad',.004,seg=2)]
    for i in range(4): out.append(ball(.0088,pt(.088,-.0150,.030-.0205*i),'t_pad',(1.0,1.25,.8),12))
    out.append(loft([(pt(-.022+.012*i,0,0),(.0375-.001*i,.0290),T,N) for i in range(4)],'t_strap',24,2,1.1)); j = join('fist',out)
    if s < 0: j.scale = (-1,1,1); apply(j); bpy.context.view_layer.update(); j.data.flip_normals()
    d = side(DIR,s); n = Vector((-DIR.z*-1*s,0,-DIR.x)); n = (n-d*n.dot(d)).normalized(); t = Y # palms look at the body, thumbs forward
    B = Matrix((( -t.x, d.x, -n.x),( -t.y, d.y, -n.y),( -t.z, d.z, -n.z))) if s > 0 else Matrix(((t.x, d.x, -n.x),(t.y, d.y, -n.y),(t.z, d.z, -n.z)))
    j.data.transform(B.to_4x4()); j.data.transform(Matrix.Translation(side(WRI,s))); return j
def build():
    mats(); parts = []; add = lambda o, w: parts.append((o, w)); ch, hp, hd = rigid('Chest'), rigid('Hips'), rigid('Head')
    # jacket: skirt, body, collar
    add(cloth(shell([(.865,.198,.142,0),(.930,.192,.138,0),(1.00,.168,.122,.002),(1.08,.156,.112,.003),(1.18,.163,.116,.002),(1.30,.180,.123,0),(1.395,.186,.118,-.008),(1.450,.150,.100,-.012),(1.482,.092,.082,-.012),(1.505,.076,.077,-.008),(1.525,.073,.076,-.004)],'t_coat',52,6,1.12),.0045,(8,8,20),[((0,0,1.06),Z,.055,.010),((0,0,.93),Z,.04,.006)],3),torso)
    add(shell([(.862,.186,.130,0),(.866,.200,.144,0),(.880,.200,.144,0),(.885,.190,.134,0)],'t_coat',52,2,1.12),torso); add(shell([(1.482,.083,.082,-.008),(1.505,.086,.087,-.006),(1.535,.081,.085,0),(1.529,.068,.072,0)],'t_coat',36,3,1.05),torso)
    for s, n in ((-1,'L'),(1,'R')):
        d = side(DIR,s); Q = side(SHO,s); U = Y; W_ = d.cross(U).normalized(); s_ = 1 if W_.z > 0 else -1; at = lambda t, o=0, y=0: Q+d*t+W_*o+U*y
        sl = loft([(at(-.120,-.026*s_,.004),(.030,.030),W_,U),(at(-.100,-.024*s_,.004),(.052,.050),W_,U),(at(-.055,-.012*s_,.003),(.069,.065),W_,U),(at(.010),(.071,.069),W_,U),(at(.120),(.062,.062),W_,U),(at(.220),(.056,.057),W_,U),(at(.285,0,-.003),(.055,.057),W_,U),(at(.350),(.054,.054),W_,U),(at(.450),(.047,.046),W_,U),(at(.528),(.041,.039),W_,U),(at(.545),(.035,.034),W_,U)],'t_coat',32,8,1.0)
        add(cloth(sl,.0040,(16,12,16),[(at(.285),d,.075,.011),(at(.02),d,.06,.006),(at(.48),d,.06,.007)],s*7),armw(s,n)); add(loft([(at(.522),(.0375,.0365),W_,U),(at(.527),(.0405,.0390),W_,U),(at(.545),(.0400,.0385),W_,U),(at(.549),(.034,.033),W_,U)],'t_strap',28,2,1.05,cap=False),rigid('Fore'+n))
        add(loft([(at(.105),(.0655,.0650),W_,U),(at(.110),(.0675,.0675),W_,U),(at(.150),(.0655,.0650),W_,U),(at(.155),(.063,.063),W_,U)],'t_tag',28,2,1.0,cap=False),rigid('Arm'+n)); add(box((.050,.012,.050),(0,0,0),'t_strap',.003,seg=2),rigid('Arm'+n)); b = parts[-1][0]; b.data.transform(Matrix.Rotation(PI/2,4,'X')); b.data.transform(Matrix((tuple(W_*s_),tuple(U),tuple(d))).transposed().to_4x4()@Matrix.Rotation(PI/2,4,'Z')); b.data.transform(Matrix.Translation(at(.070,.0655*s_)))
        # elbow pad
        pad = ball(.050,(0,0,0),'t_pad',(.92,.42,1.18),20); pad.data.transform(Matrix((tuple(W_),tuple(U),tuple(d))).transposed().to_4x4()); pad.data.transform(Matrix.Translation(at(.285,0,-.044))); add(pad,rigid('Fore'+n)); add(loft([(at(.252+.012*i),(.0595,.0605),W_,U) for i in (0,1)],'t_strap',26,1,1.0,cap=False),rigid('Arm'+n)); add(loft([(at(.318+.012*i),(.0580,.0590),W_,U) for i in (0,1)],'t_strap',26,1,1.0,cap=False),rigid('Fore'+n))
        add(fist(s),rigid('Hand'+n))
        # trousers, knee pad, boot
        cx = lambda z: s*(HIP.x+(KNE.x-HIP.x)*(HIP.z-z)/(HIP.z-KNE.z)) if z > KNE.z else s*(KNE.x+(ANK.x-KNE.x)*(KNE.z-z)/(KNE.z-ANK.z)); cy = lambda z: .004+(.008)*(HIP.z-z)/.418 if z > KNE.z else .012-.034*(KNE.z-z)/.414
        L = [(.985,.074,.104),(.930,.088,.106),(.860,.094,.106),(.760,.088,.098),(.650,.076,.084),(.560,.068,.075),(.512,.067,.075),(.460,.064,.070),(.380,.067,.077),(.300,.063,.071),(.235,.063,.068),(.205,.055,.060),(.190,.044,.050)]
        add(cloth(loft([((cx(z)*(1 if z<.95 else .82),cy(z),z),(a,b),X,Y) for z,a,b in L],'t_pants',36,6,1.05),.0045,(11,11,15),[((0,0,.512),Z,.070,.011),((0,0,.235),Z,.045,.010),((0,0,.90),Z,.05,.007)],s*3+20),legw(s,n))
        kp = blob([ball(.062,(cx(.505),.062,.505),'t_pad',(.98,.44,1.20),20),box((.095,.030,.125),(cx(.505),.066,.505),'t_pad',.014)],'t_pad',.006,4,.5); add(kp,rigid('Shin'+n)); add(box((.060,.008,.070),(cx(.505),.090,.508),'t_strap',.004,seg=2),rigid('Shin'+n))
        for z, w in ((.560,'Leg'),(.448,'Shin')): add(loft([((cx(z),cy(z),z-.010),(.0745,.080),X,Y),((cx(z),cy(z),z+.010),(.0745,.080),X,Y)],'t_strap',30,1,1.05,cap=False),rigid(w+n))
        a = side(ANK,s); add(loft([((a.x,a.y-.002,.245),(.050,.056),X,Y),((a.x,a.y-.002,.232),(.054,.060),X,Y),((a.x,a.y-.003,.180),(.049,.056),X,Y),((a.x,a.y-.001,.120),(.046,.060),X,Y),((a.x,a.y+.008,.080),(.045,.070),X,Y),((a.x,a.y+.012,.045),(.044,.078),X,Y)],'t_boot',30,4,1.15),lambda v, n=n: {'Shin'+n:sm(.095,.150,v.z),'Foot'+n:1-sm(.095,.150,v.z)})
        up = blob([ball(.05,(a.x,a.y+.030,.062),'t_boot',(.90,1.35,.92),20),ball(.05,(a.x*1.03,a.y+.105,.050),'t_boot',(.98,1.25,.72),20),box((.082,.150,.046),(a.x*1.02,a.y+.060,.040),'t_boot',.018)],'t_boot',.005,5,.5); add(up,rigid('Foot'+n))
        out_ = [(-.040,-.066,.02),(.040,-.066,.02),(.047,.040,.03),(.050,.110,.03),(.030,.162,.03),(-.022,.162,.03),(-.044,.110,.03),(-.040,.040,.03)]; pts = fillet(out_,4); m_ = len(pts); so = mesh('sole',[(a.x+p*s*1.0,a.y+q,z) for z in (.002,.024) for p,q in pts],[tuple(range(m_))[::-1],tuple(range(m_,2*m_))]+[(i,(i+1)%m_,(i+1)%m_+m_,i+m_) for i in range(m_)],'t_sole'); so.data.update(); bpy.context.view_layer.update(); sel(so); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); finish(so,'t_sole',.003,2); add(so,rigid('Foot'+n))
        for i in range(6): z = .088+i*.024; add(box((.052-.002*i,.006,.005),(a.x,a.y+.075-.0050*i-(.030 if i==0 else .012)*(0),z),'t_strap',.002,seg=1) if i < 0 else box((.046,.010,.005),(a.x,a.y+(.066,.060,.056,.054,.054,.055)[i],z),'t_strap',.002,seg=1,rot=(.3 if i<2 else 0,0,0)),rigid('Foot'+n if i < 1 else 'Shin'+n))
    add(cloth(shell([(.850,.120,.095,0),(.880,.150,.112,0),(.930,.168,.120,0),(1.00,.158,.114,0)],'t_pants',40,4,1.1,True),.003),hp)
    for s, n in ((-1,'L'),(1,'R')): add(pouch(.105,.026,.150,(s*.180,-.012,.735),-s*PI/2+s*.25,True,'t_pants'),rigid('Leg'+n)) if s < 0 else None
    # belt with pouches, holster on the right leg
    add(shell([(.962,.176,.128,.002),(.966,.183,.135,.002),(1.004,.181,.133,.002),(1.008,.172,.126,.002)],'t_strap',48,2,1.14),hp); add(box((.052,.012,.040),(0,.138,.985),'t_hard',.004,seg=2),hp)
    for a, w, d, h in ((.95,.075,.040,.095),(-.95,.080,.045,.100),(2.35,.095,.050,.105),(-2.35,.095,.050,.105)): add(pouch(w,d,h,(-math.sin(a)*.170,math.cos(a)*.122,.965),a),hp)
    hl = join('holster',[box((.034,.062,.175),(0,0,0),'t_hard',.009,seg=2,taper=(2,1,1.15)),box((.010,.075,.090),(-.020,0,.03),'t_strap',.003,seg=1),box((.024,.040,.055),(.004,-.004,.105),'t_pad',.007,seg=2,rot=(.25,0,0))]); hl.location = (.212,.012,.800); hl.rotation_euler = (0,.05,0); apply(hl,True); add(hl,rigid('LegR')); 
    for z in (.835,.760): add(loft([((.101,.004,z-.011),(.0985,.110),X,Y),((.101,.004,z+.011),(.0990,.110),X,Y)],'t_strap',32,1,1.05,cap=False),rigid('LegR'))
    # plate vest
    add(cloth(shell([(1.070,.176,.130,.002),(1.078,.186,.140,.002),(1.14,.190,.143,.002),(1.26,.196,.146,0),(1.34,.176,.142,-.002),(1.400,.140,.136,-.006),(1.408,.128,.126,-.006)],'t_vest',52,5,1.35),.0015),ch)
    fr = prof([(-.135,-.165,.03),(.135,-.165,.03),(.135,.060,.03),(.085,.150,.03),(-.085,.150,.03),(-.135,.060,.03)],.040,'t_vest',.010,seg=3); q = Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)))
    for s in (1,-1):
        o = fr if s > 0 else fr.copy()
        if s < 0: o.data = fr.data.copy(); C().collection.objects.link(o)
        parts.append((o,('plate',s)))
    for o, w in [p for p in parts if isinstance(p[1],tuple)]:
        apply(o,True); o.data.transform(q); o.data.flip_normals(); o.data.transform(Matrix.Translation((0,.140 if w[1]>0 else -.140,1.265)))
    parts[:] = [(o, ch if isinstance(w,tuple) else w) for o, w in parts]
    for s in (-1,1):
        add(sweep([(s*.082,.138,1.385),(s*.094,.112,1.450),(s*.102,.040,1.497),(s*.104,-.040,1.499),(s*.096,-.110,1.450),(s*.084,-.146,1.385)],[.030,.031,.033,.033,.031,.030],[.007,.009,.011,.011,.009,.007],'t_vest',(1,0,0),16,5,1.6),ch)
    for r in range(5): add(box((.238,.0030,.0125),(0,.1635,1.150+r*.030),'t_strap',.001,seg=1),ch); add(box((.225,.0030,.0125),(0,-.1625,1.150+r*.045),'t_strap',.001,seg=1),ch)
    for i in (-1,0,1): add(pouch(.074,.036,.130,(i*.082,.160,1.140),0),ch)
    add(pouch(.130,.024,.066,(-.030,.160,1.325),0,False),ch); add(box((.075,.004,.026),(-.030,.186,1.330),'t_tag',.001,seg=1),ch); add(box((.034,.030,.100),(-.108,.170,1.335),'t_hard',.006,seg=2),ch); add(tube(Vector((-.108,.168,1.385)),Vector((-.122,.150,1.520)),.0035,.0022,'t_hard',8,.0005),ch); add(sweep([(-.100,.185,1.37),(-.060,.176,1.41),(-.076,.120,1.46),(-.070,.060,1.53)],.0032,.0032,'t_hard',(1,0,0),8,5,1),ch)
    gr = lathe([(.0001,-.034),(.016,-.033),(.026,-.018),(.027,.010),(.018,.028),(.009,.031),(.009,.040),(.0001,.041)],(.112,.182,1.322),'f_olive' if 'f_olive' in M else 't_pouch','Z',20); add(gr,ch); add(box((.010,.020,.034),(.112,.196,1.350),'t_metal',.002,seg=1),ch)
    for s in (-1,1): add(box((.014,.118,.120),(s*.194,.002,1.175),'t_vest',.005,seg=2),ch); add(pouch(.090,.038,.110,(s*.194,-.020,1.172),-s*PI/2),ch)
    # small pack
    pk = blob([box((.235,.105,.300),(0,-.222,1.270),'t_pouch',.035),box((.185,.060,.150),(0,-.275,1.215),'t_pouch',.022),box((.200,.080,.070),(0,-.220,1.420),'t_pouch',.026)],'t_pouch',.0065,4,.6); add(cloth(pk,.004,(10,10,14)),ch)
    for s in (-1,1): add(box((.018,.108,.006),(s*.070,-.225,1.424),'t_strap',.0015,seg=1),ch); add(box((.018,.006,.240),(s*.070,-.303,1.235),'t_strap',.0015,seg=1),ch); add(box((.030,.012,.022),(s*.070,-.309,1.290),'t_hard',.003,seg=1),ch)
    rl = cyl(.045,.270,(0,-.225,1.092),'t_coat','X',.012,n=24); add(cloth(rl,.003,(30,12,12)),ch); [add(torus(.0465,.0045,(s*.085,-.225,1.092),'t_strap','X',24,8),ch) for s in (-1,1)]
    # head: balaclava, goggles, helmet, headset
    add(shell([(1.480,.064,.064,-.010),(1.560,.060,.066,-.004),(1.640,.064,.076,.004)],'t_mask',30,3,1.0),lambda v: {'Neck':1-sm(1.55,1.60,v.z),'Head':sm(1.55,1.60,v.z)})
    HEAD = len(parts)-1; fc = blob([ball(.080,(0,-.004,1.700),'t_mask',(.96,1.20,1.10),24),ball(.060,(0,.034,1.632),'t_mask',(.94,.98,.92),20),ball(.042,(0,.050,1.606),'t_mask',(1.0,1.0,.72),18),ball(.0165,(0,.104,1.655),'t_mask',(.85,1.0,1.25),12)],'t_mask',.004,8,.45); add(cloth(fc,.0012,(40,40,60)),hd)
    add(arc(.0835,.0985,.012,-1.02,1.02,1.664,1.708,.010,'t_hard',30,.10,.55),hd); add(arc(.0885,.1035,.012,-.90,.90,1.6695,1.7025,.0085,'t_lens',30,.10,.55),hd); add(arc(.0905,.1060,-.002,1.0,2*PI-1.0,1.676,1.698,.0035,'t_strap',44),hd)
    he = ball(.120,(0,-.010,1.716),'t_helm',(.955,1.165,1.02),48); cut(he,cb((.4,.5,.2),(0,0,1.572)),cb((.4,.2,.2),(0,.152,1.622)),cb((.4,.090,.2),(0,.012,1.592))); he.data.materials.clear(); he.data.materials.append(M['t_helm']); finish(he,'t_helm',.004,3,None,50); add(cloth(he,.0014,(26,26,26)),hd)
    add(arc(.1155,.1400,-.010,0,2*PI-.001,1.740,1.752,.0025,'t_strap',56),hd)
    for s in (-1,1):
        add(box((.010,.085,.020),(s*.1165,-.012,1.716),'t_hard',.003,seg=2),hd); add(cyl(.036,.026,(s*.098,-.004,1.663),'t_hard','X',.007,n=28),hd); add(cyl(.028,.012,(s*.114,-.004,1.663),'t_pad','X',.004,n=24),hd); add(sweep([(s*.090,.030,1.68),(s*.078,.062,1.63),(s*.040,.082,1.583),(0,.086,1.574)],.0075,.0022,'t_strap',(0,1,0),8,5,1.4),hd)
    add(box((.034,.012,.036),(0,.129,1.778),'t_hard',.004,seg=2,rot=(-.42,0,0)),hd); add(box((.046,.004,.028),(0,-.150,1.735),'t_tag',.001,seg=1,rot=(.10,0,0)),hd); add(sweep([(-.100,.012,1.650),(-.090,.075,1.622),(-.045,.108,1.618)],.0028,.0028,'t_hard',(0,0,1),8,5,1),hd); add(ball(.0085,(-.040,.110,1.618),'t_pad',(1.3,.9,.9),12),hd)
    for o, w in parts[HEAD+1:]: # a little lower and a little bigger than drawn
        apply(o,True); o.data.transform(Matrix.Translation((0,.004,1.540))@Matrix.Scale(1.06,4)@Matrix.Translation((0,0,-1.575)))
    for o, w in parts:
        k = tris([o])
        if k > 260: thin(o,max(.16,min(.60,900/k)) if k > 1500 else .5)
    # skeleton
    ad = bpy.data.armatures.new('Trooper'); arm = bpy.data.objects.new('Trooper',ad); C().collection.objects.link(arm); sel(arm); bpy.ops.object.mode_set(mode='EDIT')
    for n_, (h,t,p) in BONES.items(): e = ad.edit_bones.new(n_); e.head = h; e.tail = t
    for n_, (h,t,p) in BONES.items():
        if p: ad.edit_bones[n_].parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for o, w in parts:
        apply(o,True); gs = {}
        for v in o.data.vertices:
            for b, k in w(v.co).items():
                if k > .002:
                    if b not in gs: gs[b] = o.vertex_groups.new(name=b)
                    gs[b].add([v.index],k,'REPLACE')
    o = join('TrooperMesh',[p[0] for p in parts]); far = o.copy(); far.data = o.data.copy(); far.name = far.data.name = 'TrooperFar'; C().collection.objects.link(far); thin(far,.24)
    for q in (o,far): q.parent = arm; m = q.modifiers.new('a','ARMATURE'); m.object = arm; print('TRIS',q.name,tris([q]))
    return ['Trooper']
VIEWS = [((1.7,3.3,1.55),(0,0,.93)),((-1.5,-3.4,1.75),(0,0,.93)),((.45,1.05,1.75),(0,.03,1.52)),((3.7,.3,1.2),(0,0,.93))]
RES = (520,900); LENS = 62
