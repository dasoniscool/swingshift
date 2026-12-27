# ── the oasis: palms, water, reeds and lotus
pr_ = random.Random(21)
def leafq(a, b, w0, w1, up, h, ph, s0, s1, c=0.): # one narrow leaf from a to b
    d = (b-a).normalized(); s = d.cross(up).normalized(); n = s.cross(d).normalized(); LEAFQ.append(([a-s*w0,a+s*w0,b+s*w1,b-s*w1],[n]*4,h,[(ph,s0),(ph,s0),(ph,s1),(ph,s1)],c))
def frond(p, az, L, up, h, ph, seed): # a palm leaf: a bent rib with two rows of blades
    R = random.Random(seed); d = Vector((math.cos(az),0,math.sin(az))); n = 13; pts = []; q = Vector(p); e = up
    for i in range(n+1): pts.append(q.copy()); q = q+(d*math.cos(e)+Vector((0,math.sin(e),0)))*L/n; e -= (.10+.20*i/n)*(1.15 if up > .6 else .9)
    wire([tuple(v) for v in pts[::2]+[pts[-1]]],[.07,.06,.05,.045,.035,.025,.02,.012][:len(pts[::2])+1],'figG' if h != 4 else 'boot',5,2); s = Vector((-d.z,0,d.x))
    for i in range(1,n+1):
        for k in range(2):
            t = (i-1+k*.5+.25)/n; j = min(n-1,int(t*n)); f = t*n-j; a = pts[j].lerp(pts[j+1],f); tg = (pts[j+1]-pts[j]).normalized(); nn = tg.cross(s).normalized(); nn = nn if nn.y > 0 else -nn
            for sg in (-1,1): l = L*.30*math.sin(PI*min(1,t*.86+.12))**.7*R.uniform(.85,1.1); dr = (s*sg*.95+tg*.62+nn*.28).normalized(); m = a+dr*l*.55; b = m+(dr+Vector((0,-.55,0))).normalized()*l*.55; leafq(a,m,.045,.055,nn,h,ph,.25+t*.5,.4+t*.6); leafq(m,b,.055,.012,nn,h,ph,.4+t*.6,.6+t*.7)
def palm(x, z, h=7.5, lean=.12, az=0., seed=1, y=None, dates=True, n=17):
    R = random.Random(seed); y = gy(x,z) if y is None else y; P = []; k = 9
    for i in range(k+1): t = i/k; P.append((x+math.cos(az)*lean*h*t**1.6,y-.25+(h+.25)*t,z+math.sin(az)*lean*h*t**1.6))
    wire(P,[.40,.27,.235,.22,.21,.205,.20,.20,.215,.26],'trunk',10,2); m = int(h/.40)
    for i in range(m): # stubs of old leaves, in a spiral
        t = (i+.5)/m; j = min(k-1,int(t*k)); c = Vector(P[j]).lerp(Vector(P[j+1]),t*k-j)
        for q in range(5): a = i*2.4+q*2*PI/5; r = .235; o = rbox((.17,.24,.10),'boot',.02,1); o.transform(Matrix.Rotation(-.42,4,'X')); o.transform(Matrix.Rotation(-a-PI/2,4,'Z')); o.location = g(c.x+math.cos(a)*r,c.y,c.z+math.sin(a)*r); OB.append(o)
    T = Vector(P[-1]); [frond(T+Vector((0,.05,0)),i*2.39996+R.random()*.3,h*.42*R.uniform(.85,1.1)+.9,(1.28-1.25*(i/n)) if i < n*.8 else -.35,(1,1,0,0,2)[min(4,int(i/n*5))] if i < n-2 else 4,R.random(),seed*100+i) for i in range(n)]
    if dates: [[sphere(.085,T.x+math.cos(a)*(.42+R.random()*.18),T.y-.35-q*.075+R.uniform(-.04,.04),T.z+math.sin(a)*(.42+R.random()*.18),'dates',(1,1.35,1),7) for q in range(11)] for a in (seed,seed+2.2,seed+4.1)]
    solid(x-.26,x+.26,y-.3,y+h*.55,z-.26,z+.26); tp = P[7]; solid(tp[0]-.26,tp[0]+.26,y+h*.5,y+h,tp[2]-.26,tp[2]+.26)
def tuft(x, z, n=16, l=1.0, hue=1, seed=1, y=None, sp=.35):
    R = random.Random(seed); y = gy(x,z) if y is None else y
    for i in range(n): a = R.random()*2*PI; d = Vector((math.cos(a),0,math.sin(a))); p = Vector((x,y-.04,z))+d*R.random()*sp; L = l*R.uniform(.6,1.15); m = p+Vector((0,L*.62,0))+d*L*.16; e = m+Vector((0,L*.32,0))+d*L*.42; nn = Vector((-d.z,.0,d.x)); leafq(p,m,.030,.026,d,hue,R.random(),0,.35); leafq(m,e,.026,.004,d,hue,R.random(),.35,1.)
def reeds(x, z, n=12, seed=1):
    R = random.Random(seed); y = gy(x,z)
    for i in range(n): a, r = R.random()*6.283, R.random()*.7; h = R.uniform(1.6,2.9); X_, Z_ = x+math.cos(a)*r, z+math.sin(a)*r; lx, lz = R.uniform(-.25,.25), R.uniform(-.25,.25); rod((X_,y-.1,Z_),(X_+lx,y+h,Z_+lz),.028,'figG',5,.016); R.random() < .6 and turned([(0,0),(.055,.03),(.06,.36),(0,.42)],X_+lx,y+h-.1,Z_+lz,'boot',7)
    tuft(x,z,n*2,1.9,1,seed+5,None,.8)
quads([(48,-.16,27),(80,-.16,27),(80,-.16,-1),(48,-.16,-1)],[(0,1,2,3)],'water') if False else None
wx, wz = np.meshgrid(np.arange(46,81,1.0),np.arange(-1,28,1.0),indexing='ij'); wet = pond(wx+.5,wz+.5) < 1.42; quads([p for a, b, w in zip(wx.ravel(),wz.ravel(),wet.ravel()) if w for p in ((a,-.15,b+1),(a+1,-.15,b+1),(a+1,-.15,b),(a,-.15,b))],[tuple(range(i*4,i*4+4)) for i in range(int(wet.sum()))],'water')
PALMS = []; tries = 0
while len(PALMS) < 24 and tries < 4000:
    tries += 1; x, z = pr_.uniform(42,90), pr_.uniform(-7,33); r = float(pond(np.array([x]),np.array([z]))[0])
    if 1.32 < r < 2.3 and all(math.hypot(x-a,z-b) > 3.6 for a, b in PALMS): PALMS.append((x,z))
for i, (x, z) in enumerate(PALMS): palm(x,z,pr_.uniform(6.0,10.4),pr_.uniform(.05,.26),math.atan2(12-z,63-x)+pr_.uniform(-.9,.9),i+1)
for i, (x, z, h) in enumerate(((2.8,33.8,7.6),(-11.4,33.2,6.8),(24.0,20.0,7.2),(-24.4,30.0,6.4),(10.8,44.4,7.4),(-1.8,19.4,7.0),(24.6,31.6,6.8),(35.4,24,7.8),(38,36,8.4),(-38.6,24.6,7.2),(-39.6,36.4,6.6),(39,-3,7.4),(-24.0,-8.4,7.0),(72.4,69.4,7.4),(47.4,45.0,7.8),(-4.8,-30.4,6.6))): palm(x,z,h,pr_.uniform(.04,.16),pr_.random()*6.28,40+i,n=15)
for i in range(230):
    a, k = pr_.random()*2*PI, pr_.choice(POND); r = pr_.uniform(1.12,1.75); x, z = k[0]+math.cos(a)*k[2]*r, k[1]+math.sin(a)*k[3]*r; q = float(pond(np.array([x]),np.array([z]))[0])
    if 1.12 < q < 1.75: tuft(x,z,16,pr_.uniform(.4,.95),pr_.choice((0,1,1,2)),i) if q > 1.22 else reeds(x,z,9,i) if i%3 == 0 else tuft(x,z,18,1.1,0,i)
for i in range(16): # lily pads and lotus
    k = pr_.choice(POND); a, r = pr_.random()*6.28, pr_.uniform(.2,.75); x, z = k[0]+math.cos(a)*k[2]*r, k[1]+math.sin(a)*k[3]*r
    for j in range(5):
        X_, Z_, q = x+pr_.uniform(-1.3,1.3), z+pr_.uniform(-1.3,1.3), pr_.uniform(.25,.5); n = 14; quads([(X_,-.125,Z_)]+[(X_+math.cos(t*(2*PI-.5)/n+j)*q,-.125+.03*(t%2),Z_+math.sin(t*(2*PI-.5)/n+j)*q) for t in range(n+1)],[(0,t+2,t+1) for t in range(n)],'lily')
    if i%2 == 0:
        for ring, (nn_, rr, up) in enumerate(((8,.34,.18),(7,.25,.30),(5,.14,.36))): [quads([(x+math.cos(b)*.05,-.08,z+math.sin(b)*.05),(x+math.cos(b-.32)*rr*.7,-.08+up*.6,z+math.sin(b-.32)*rr*.7),(x+math.cos(b)*rr,-.08+up,z+math.sin(b)*rr),(x+math.cos(b+.32)*rr*.7,-.08+up*.6,z+math.sin(b+.32)*rr*.7)],[(0,1,2,3),(3,2,1,0)],'petP' if i%4 else 'petW') for b in [t*2*PI/nn_+ring*.4 for t in range(nn_)]]; sphere(.07,x,.08,z,'dates',n=8)
for i, (x, z, r) in enumerate(((49.4,5.2,1.0),(76.6,18.6,1.1),(58,26.4,.9),(80.2,5,1.0),(46.6,22,.9),(71.4,24.0,1.0),(64.6,-1.8,.9),(55.2,2.8,.8))): bush(x,z,r,gy(x,z)-.1,(0,1,2)[i%3],70+i,True,90)
# landing stage and the water lifter
for i in range(9): bx(52.0+i*.62,52.0+i*.62+.54,.28,.36,17.4,19.2,'woodZ',.02,False)
[rod((x,-.6,z),(x,.62,z),.09,'woodY',7) for x in (52.3,54.7,57.2) for z in (17.4,19.2)]; solid(51.9,57.6,-.3,.36,17.3,19.3)
sx, sz = 74.6, 15.6; [rod((sx+a*.9,gy(sx,sz)-.2,sz),(sx+a*.55,2.6,sz),.13,'trunk',8,.10) for a in (-1,1)]; rod((sx-.8,2.5,sz),(sx+.8,2.5,sz),.09,'woodX',7); wire([(sx,1.5,sz+2.6),(sx,2.6,sz),(sx,4.2,sz-3.9)],[.11,.09,.05],'woodZ',7,3); sphere(.42,sx,1.45,sz+2.7,'mudD',(1,.9,1),12); rod((sx,4.2,sz-3.9),(sx,.7,sz-3.9),.02,'rope',5); turned([(0,0),(.20,.02),(.28,.35),(.25,.35),(.17,.05)],sx,.35,sz-3.9,'clay',12); solid(sx-.9,sx+.9,-.2,2.6,sz-.15,sz+.15)
for i in range(22): # stones on the shore
    k = pr_.choice(POND); a = pr_.random()*6.28; r = pr_.uniform(1.02,1.3); x, z = k[0]+math.cos(a)*k[2]*r, k[1]+math.sin(a)*k[3]*r; q = pr_.uniform(.18,.5); hewn((x,gy(x,z)+q*.18,z),(q*1.7,q,q*1.3),'rock',i+70,.16*q/.3 if q < .4 else .16,2,.05,pr_.random()*3)
for i, q in enumerate(((43,50,-3,5),(80,89,-3,14),(78,89,18,31),(43,52,24,32),(60,76,26.5,32),(54,64,-6,0))): surfg('oasis%d'%i,*q)
surf('landing',.36,54,57.3,17.6,19.0)
