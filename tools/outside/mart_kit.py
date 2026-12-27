# Wowmart's own pieces: packets as light shapes, shelving that fills itself, signs, fridges, clothes rails. Same coordinates as the other maps (1.5 to a real metre).
from world import *; import world; from mpacks import PACK
SIGNS.clear(); SIGNS.update(json.load(open(HERE+'/labels/_msigns.json'))); F0 = .175; S_ = .02025; RS = random.Random(12)
SW = ['#ffffff','#e8eaee','#c0c4cc','#8a909c','#4a505c','#22252c','#0c0d10','#d81c1c','#8a0c10','#ff7a1c','#ffb81c','#ffe03a','#8ad04a','#38a83a','#14601c','#28b8a8','#58c0f0','#1c78e0','#0c3a90','#101c50','#a83ae0','#5a1c90','#ff8ac8','#e83a78','#7a3a1c','#b87a3c','#e0b878','#f8e8c8','#5a2a14','#f0a878','#b8e0ff','#d8ffd0']
_rgb = lambda c: np.array([int(c[i:i+2],16) for i in (1,3,5)],'f8')
def sw(c): # where a plain colour sits on the sheet
    i = min(range(len(SW)), key=lambda k: ((_rgb(SW[k])-_rgb(c))**2).sum()); r = SIGNS['swatch']; return (r[0]+(r[2]-r[0])*(i+.5)/len(SW), (r[1]+r[3])/2)
M_ = dict(shelf=('#e9ebee',5,.45,0), shelfD=('#c9ced6',5,.5,0), kick=('#2f3440',0,.6,0), peg=('#dfe3e8',0,.7,0), pack=('#ffffff',8,.42,0), packF=('#ffffff',8,.42,0), screen=('#ffffff',28,.25,0), floorS=('#d9d6cd',29,.22,0), floorT=('#c4b49a',29,.25,0), floorB=('#8f959c',29,.42,0), wood2=('#b98a58',1,.4,0), deckC=('#d3d7dc',21,.7,0), truss=('#e4e7ea',0,.6,0), duct=('#eef0f2',5,.45,0), stucco=('#d8cbb2',13,.95,0), stuccoD=('#9a8a70',13,.95,0), wall1=('#eef1f5',13,.9,0), wallB=('#0b5fd0',0,.5,0), wallN=('#0a2f78',0,.5,0), wallY=('#ffc21a',0,.5,0), wallG=('#2a8a3a',0,.6,0), wallK=('#a8adb6',2,.9,0), epoxy=('#a9adb2',29,.35,0), cartB=('#0b5fd0',0,.4,0),
    fRed=('#c8201c',0,.28,0), fOrg=('#f58a1c',0,.5,0), fYel=('#f8d02c',0,.4,0), fGrn=('#7ab83a',0,.35,0), fLime=('#4a9a2c',0,.5,0), fPur=('#5a2470',0,.3,0), fBrn=('#a87a4c',0,.8,0), fTan=('#d8a860',0,.7,0), lettuce=('#6ab83a',0,.75,0), breadX=('#c8803a',0,.8,0), frost=('#eef6fb',0,.35,0), fridge=('#20242c',0,.4,0), counterT=('#4a4e58',12,.25,0), marble=('#e8e6e0',12,.2,0),
    t1=('#d8402c',0,.95,0), t2=('#2f6ab8',0,.95,0), t3=('#f0ece2',0,.95,0), t4=('#2a2d36',0,.95,0), t5=('#e8b02c',0,.95,0), t6=('#5a9a6a',0,.95,0), t7=('#c86a98',0,.95,0), t8=('#7a5ab0',0,.95,0), rackY=('#f08a1c',0,.45,0), rackB=('#1c50a8',0,.45,0), wrap=('#d8e4ee',0,.18,0), safety=('#ffc21a',0,.55,0), cone=('#f0561c',0,.55,0), tank=('#e8ecf0',0,.3,0), aqua=('#1f8fc0',28,.1,0), tyre=('#1c1d21',0,.85,0), cam=('#101216',0,.12,0),
    cSilver=('#b8bec6',5,.26,0), cBlack=('#1c1e24',0,.16,0), cOrange=('#e0641c',0,.2,0), cYellow=('#f0b41c',0,.2,0), cPurple=('#5a3a8a',0,.2,0), cTan=('#c8b088',0,.22,0), cTeal=('#1f7f86',0,.2,0), busY=('#f5ab0c',0,.3,0), turtS=('#2f8a44',0,.5,0), turtD=('#1c5a2c',0,.55,0), turtB=('#9ac84a',0,.5,0), turtE=('#14161a',0,.12,0), turtW=('#ffffff',0,.2,0), turtY=('#f0d070',0,.55,0), sulk=('#f4f1e8',0,.5,0), vinyl=('#d8281c',0,.45,0), rope=('#c9a468',0,.95,0), mesh=('#9aa4ae',5,.5,0), fence=('#2f3a34',0,.6,0))
materials({**BASE, **M_}); world.GRID |= set('pack fRed fOrg fYel fGrn fLime fPur fBrn fTan lettuce breadX cam mesh'.split())
SIDE = dict(s=(1,0,0,1), n=(-1,0,0,-1), e=(0,-1,1,0), w=(0,1,-1,0)) # to the right, outwards
def uvr(n, a=0., b=1., c=0., d=1.): r = SIGNS[n]; return (r[0]+(r[2]-r[0])*a, r[0]+(r[2]-r[0])*b, r[1]+(r[3]-r[1])*c, r[1]+(r[3]-r[1])*d)
def face(n, k, x, y, z, h, w=None, m='sign', crop=(0,1,0,1)): # a picture that looks to side k, its middle at x y z
    w = w or h*SIGNS[n][4]; ux, uz = SIDE[k][:2]; a, b, c, d = uvr(n,*crop); quads([(x-ux*w/2,y-h/2,z-uz*w/2),(x+ux*w/2,y-h/2,z+uz*w/2),(x+ux*w/2,y+h/2,z+uz*w/2),(x-ux*w/2,y+h/2,z-uz*w/2)],[(0,1,2,3)],m,uv=[(a,c),(b,c),(b,d),(a,d)]); return w
def board(n, x, y, z, h, k='s', both=True, t=.10, frame='white', hang_=None, m='sign', w=None): # a board with the picture on one or both sides
    w = w or h*SIGNS[n][4]; ux, uz, ox, oz = SIDE[k]; hx, hz = (w/2+.05, t/2) if ux else (t/2, w/2+.05); bx(x-hx,x+hx,y-h/2-.05,y+h/2+.05,z-hz,z+hz,frame,0,False); e = t/2+.006; face(n,k,x+ox*e,y,z+oz*e,h,w,m)
    if both: face(n,dict(s='n',n='s',e='w',w='e')[k],x-ox*e,y,z-oz*e,h,w,m)
    if hang_: [rod((x+ux*q,y+h/2,z+uz*q),(x+ux*q,hang_,z+uz*q),.014,'steel',4) for q in (-w*.42,w*.42)]
    return w
# ── packets: one shape per product, copied thousands of times
_TP = {}
def _tpl(n, full=False): # full = with a back
    if (n,full) in _TP: return _TP[(n,full)]
    p = PACK[n]; w, h, d = p['w']*S_, p['h']*S_, p['d']*S_; k = p['k']; V, FC, UV, NO = [], [], [], []; lb = lambda u, v: (lambda r: (r[0]+(r[2]-r[0])*u, r[1]+(r[3]-r[1])*v))(SIGNS['p_'+n]); c2 = sw(p['bg'][-1]); r_ = random.Random(n)
    def q(ps, us, ns): i = len(V); V.extend(ps); UV.extend(us); NO.extend(ns if isinstance(ns, list) else [ns]*len(ps)); FC.append(tuple(range(i,i+len(ps))))
    if k == 'b':
        x, z = w/2, d; q([(-x,0,0),(x,0,0),(x,h,0),(-x,h,0)],[lb(0,0),lb(1,0),lb(1,1),lb(0,1)],(0,0,1)); q([(x,0,0),(x,0,-z),(x,h,-z),(x,h,0)],[lb(.95,0),lb(.90,0),lb(.90,1),lb(.95,1)],(1,0,0)); q([(-x,0,-z),(-x,0,0),(-x,h,0),(-x,h,-z)],[lb(.10,0),lb(.05,0),lb(.05,1),lb(.10,1)],(-1,0,0)); q([(-x,h,0),(x,h,0),(x,h,-z),(-x,h,-z)],[lb(.02,.975),lb(.98,.975),lb(.98,.95),lb(.02,.95)],(0,1,0)); full and q([(x,0,-z),(-x,0,-z),(-x,h,-z),(x,h,-z)],[lb(0,0),lb(1,0),lb(1,1),lb(0,1)],(0,0,-1))
    elif k == 'g':
        N = 4; P = [[((i/N-.5)*w*(1-.10*math.sin(j/N*PI)), h*j/N*.96, d*.62*(1-abs(2*i/N-1)**2.6)*(1-abs(2*j/N-1)**4)*.9-d*.5) for i in range(N+1)] for j in range(N+1)]
        def nn(i, j): a = Vector(P[j][min(i+1,N)])-Vector(P[j][max(i-1,0)]); b = Vector(P[min(j+1,N)][i])-Vector(P[max(j-1,0)][i]); return tuple(a.cross(b).normalized())
        for j in range(N):
            for i in range(N): c = [(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; q([P[b][a] for a, b in c],[lb(a/N,b/N) for a, b in c],[nn(a,b) for a, b in c])
        q([(-w/2,h*.96,-d*.5),(w/2,h*.96,-d*.5),(w*.45,h,-d*.56),(-w*.45,h,-d*.56)],[lb(.1,.97),lb(.9,.97),lb(.9,.99),lb(.1,.99)],(0,.5,.8))
    else:
        N = 6; A = [(-.5+i/N)*PI for i in range(N+1)]; rx, rz = w/2, d/2; white = sw('#ffffff'); cap = sw(r_.choice(('#ffffff','#d81c1c','#22252c','#1c78e0')) if k == 't' else r_.choice(('#ffffff','#1c78e0','#d81c1c')) if k == 'j' else '#c0c4cc')
        rings = {'c':[(1,0,0),(1,1,1)], 'u':[(.86,0,0),(.98,.86,1),(1.04,.86,cap),(1.04,1,cap)], 't':[(.92,0,c2),(1,.05,0),(1,.68,1),(.92,.74,c2),(.40,.88,c2),(.40,.88,cap),(.40,1,cap)], 'j':[(.94,0,c2),(1,.04,0),(1,.74,1),(.80,.84,c2),(.36,.90,c2),(.36,.90,cap),(.36,1,cap)]}[k]
        pw = .55 if k == 'j' else 1.; sx = lambda a: math.copysign(abs(math.sin(a))**pw, math.sin(a)); sz = lambda a: abs(math.cos(a))**pw
        for (r0,y0,u0),(r1,y1,u1) in zip(rings, rings[1:]):
            if (r0,y0) == (r1,y1): continue
            lab = not isinstance(u0, tuple) and not isinstance(u1, tuple); ny = (r0-r1)*w*.5/max(1e-6,(y1-y0)*h) if y1 > y0 else 1.
            for i in range(N):
                c = [(i,r0,y0,0),(i+1,r0,y0,0),(i+1,r1,y1,1),(i,r1,y1,1)]; un = u1 if isinstance(u1, tuple) else u0
                if y1-y0 < 1e-6: continue
                q([(sx(A[a])*rx*r,y*h,sz(A[a])*rz*r-rz) for a, r, y, t in c],[lb(a/N,t) if lab else un for a, r, y, t in c],[tuple(Vector((math.sin(A[a]),ny,math.cos(A[a]))).normalized()) for a, r, y, t in c])
        r = rings[-1][0]; tc = cap if k != 'c' else sw('#c0c4cc'); q([(sx(a)*rx*r,h,sz(a)*rz*r-rz) for a in A],[tc]*(N+1),(0,1,0))
        if k == 'c' or k == 'u': q([(sx(a)*rx*r,h,-sz(a)*rz*r-rz) for a in A[::-1]],[tc]*(N+1),(0,1,0))
        if k == 'j': hx = rx*.45; [q([(a,b,z) for a, b in ((hx,h*.72),(hx+rx*.42,h*.72),(hx+rx*.42,h*.97),(hx,h*.97))],[cap if False else c2]*4,(0,0,1)) for z in (-rz*.75,)]
    _TP[(n,full)] = (np.array(V), (np.array([i for f in FC for i in f],'i4'), np.array([len(f) for f in FC],'i4')), np.array(UV,'f4'), np.array(NO,'f8')); return _TP[(n,full)]
def inst(t, k, x, y, z, tw=0., m='pack', sc=1.): # a template stood somewhere, looking to side k
    V, FC, UV, NO = t; a = dict(s=0,e=PI/2,n=PI,w=-PI/2)[k]+tw; c, s = math.cos(a), math.sin(a); T = lambda v: np.stack([v[:,0]*c+v[:,2]*s, v[:,0]*s-v[:,2]*c, v[:,1]],1); co = T(V)*sc+np.array((x,-z,y)); L = FC[0]; o = Geo(co, FC, m, None, T(NO)[L], UV[L]); OB.append(o); return o
def prod(n, k, x, y, z, tw=0., full=False): return inst(_tpl(n, full), k, x, y, z, tw)
BYCAT = {}; [BYCAT.setdefault(p['cat'], []).append(n) for n, p in PACK.items()]
def row(ns, k, x0, z0, L, y, depth, gap=.06, hole=.10, cat='', free=.14, hmax=9, deep=True): # goods along one shelf: x0 z0 = left end of the front edge seen from the front; returns nothing, may leave a free place for props
    ux, uz, ox, oz = SIDE[k]; u = .03; ns = [n for n in ns if PACK[n]['h']*S_ <= hmax] or ns; at = lambda u, e=0.: (x0+ux*u-ox*e, z0+uz*u-oz*e)
    if RS.random() < free and L > 1.3:
        fw = RS.uniform(.85, min(1.35, L*.7)); fu = RS.uniform(.05, L-fw-.05); a, b = at(fu, .05), at(fu+fw, depth-.05); surf('gon_'+cat, y, min(a[0],b[0]), max(a[0],b[0]), min(a[1],b[1]), max(a[1],b[1]), hmax); hole_ = (fu, fu+fw)
    else: hole_ = None
    last = None
    while True:
        n = RS.choice(ns); 
        if n == last and len(ns) > 1: continue
        last = n; p = PACK[n]; w = p['w']*S_; d = p['d']*S_; f = max(1, min(6, round(RS.uniform(.7,1.7)/w))); 
        if u+w > L-.01: break
        for i in range(f):
            if u+w > L-.01: break
            c = u+w/2; u += w+.012
            if hole_ and c+w/2 > hole_[0] and c-w/2 < hole_[1]: continue
            back = RS.random() < hole; e = gap+(d if back else 0)+RS.uniform(0,.02)
            if back and (e+d > depth or not deep): continue
            q = at(c, e); prod(n, k, q[0], y, q[1], RS.uniform(-.04,.04)); 
            if p['h']*S_*2 < hmax and p['k'] in 'bcu' and RS.random() < .75: prod(n, k, q[0], y+p['h']*S_, q[1], RS.uniform(-.03,.03))
def bay(k, x0, z0, L, cats, H=3.0, depth=.74, y0=.24, frame=True, free=.14, top=True, gapx=.10): # one bay of shelves, seen from the front starting at its left end
    ux, uz, ox, oz = SIDE[k]; cat = RS.choice(cats); ns = BYCAT[cat]; y = y0; lv = 0
    P = lambda u, e: (x0+ux*u-ox*e, z0+uz*u-oz*e)
    while True:
        pick = RS.sample(ns, min(len(ns), RS.choice((2,3,3,4)))); h = max(PACK[n]['h']*S_ for n in pick); h2 = max(h+gapx, .46)
        if y+h > H-.02: 
            small = [n for n in ns if PACK[n]['h']*S_ < H-y-.05]
            if not small or H-y < .30: break
            pick = small; h2 = H-y
        a, b = P(0,0), P(L,depth); bx(a[0],b[0],y-.045,y,a[1],b[1],'shelf',0,True); e = -.012; a, b = P(0,e), P(L,e); t0 = RS.random()*.4; r = uvr('tags',t0,min(1,t0+.60)); quads([(a[0],y-.055,a[1]),(b[0],y-.055,b[1]),(b[0],y+.012,b[1]),(a[0],y+.012,a[1])],[(0,1,2,3)],'sign',uv=[(r[0],r[2]),(r[1],r[2]),(r[1],r[3]),(r[0],r[3])])
        q = P(0,0); row(pick, k, q[0], q[1], L, y, depth, .03, .08, cat, free if .2 < y < 2.4 else 0, h2-.03); y += h2+.05; lv += 1
        if lv > 7: break
    return cat
def gondola(x, z0, z1, cw, ce, H=3.05, d=.74, capn='', caps='', sign=None, step=1.9, hang_=9.6): # a double sided run along z; cw, ce = what stands on its west and east side
    n = max(1, round((z1-z0)/step)); L = (z1-z0)/n; bx(x-.04,x+.04,.0+F0,F0+H+.06,z0,z1,'peg',0); [bx(x-s*0-.05,x+.05,F0,F0+H+.10,z0+i*L-.03,z0+i*L+.03,'shelfD',0,False) for i in range(n+1) for s in (1,)]; bx(x-d-.04,x+d+.04,F0,F0+.19,z0,z1,'kick',0)
    for i in range(n): bay('e', x+d+.04, z0+(i+1)*L-.03, L-.06, ce, F0+H-.35, d, F0+.24); bay('w', x-d-.04, z0+i*L+.03, L-.06, cw, F0+H-.35, d, F0+.24)
    y = F0+H-.30; bx(x-d*.86,x+d*.86,y-.05,y,z0,z1,'shelf',0); surf('gtop', y, x-d*.8, x+d*.8, z0+.2, z1-.2, 3)
    z = z0+.5
    while z < z1-.9: # spare stock on top
        if RS.random() < .52: 
            s = RS.uniform(.55,.85); t = RS.choice(('cartonW','cartonK')); hh = s*.74; [carton_(x+q*.40, y, z, s*.9, hh, .7, t) for q in (-1,1) if RS.random() < .75]; z += s+.12
        else: z += .7
    for k, zz in ((('s',z1),('n',z0)) if 's' in caps or 'n' in caps else ()):
        if k in caps: endcap(k, x, zz, RS.choice((cw,ce)), H)
    if sign: [board('aisle'+sign, x+2.6, 5.9, zz, 1.35, 's', True, .08, 'white', hang_) for zz in ((z1-.6,) if z1-z0 < 14 else (z1-.6, z0+.8))]
def endcap(k, x, z, cats, H=3.05, w=1.62): # the shelf at the end of a run, with a big price
    ox, oz = SIDE[k][2:]; d = .62; z2 = z+oz*d; bx(x-w/2,x+w/2,F0,F0+.19,z,z2,'kick',0); bx(x-w/2,x+w/2,F0,F0+H+.1,z,z+oz*.06,'shelfD',0); [bx(x+s*w/2-.03,x+s*w/2+.03,F0,F0+H*.8,z,z2,'shelfD',0,False) for s in (-1,1)]; cat = RS.choice(cats); ns = BYCAT[cat]; n = RS.choice([q for q in ns if PACK[q]['h']*S_ < 1.0] or ns); y = F0+.24; h = PACK[n]['h']*S_+.12; x0 = x-w/2+.05 if k == 's' else x+w/2-.05
    while y+h < F0+H-.5: bx(x-w/2,x+w/2,y-.045,y,z,z2,'shelf',0); row([n], k, x0, z2, w-.1, y, d, .03, .12, cat, .10 if y < 1.9 else 0, h-.02); y += h+.05
    face(RS.choice(('pr1','pr2','pr3','pr4','pr5','pr6')), k, x, F0+H-.10, z+oz*.075, .62, 1.1); bx(x-w/2,x+w/2,y-.045,y,z,z2,'shelf',0)
def carton_(x, y, z, w, h, d, t='cartonW', yaw=0.): # a brown box with print on two sides
    bx(x-d/2,x+d/2,y,y+h,z-w/2,z+w/2,'fTan',0,False); [face(t,k,x+q*(d/2+.004),y+h/2,z,h,w) for k, q in (('e',1),('w',-1))]
def wallbay(k, x, z, L, cats, H=4.2, depth=.8, step=1.9): # shelves along a wall
    ux, uz, ox, oz = SIDE[k]; n = max(1, round(L/step)); l = L/n; a = (x, z); b = (x+ux*L-ox*depth, z+uz*L-oz*depth); bx(a[0],b[0],F0,F0+.19,a[1],b[1],'kick',0)
    for i in range(n+1): p = (x+ux*l*i, z+uz*l*i); bx(p[0]-ox*depth-(.03 if ux else 0),p[0]-(0 if not ux else -.03) if ux else p[0]-ox*depth*.15,F0,F0+H,p[1]-oz*depth-(0 if ux else .03),p[1]-oz*depth*.15 if ux else p[1]+.03,'shelfD',0,False)
    for i in range(n): bay(k, x+ux*(l*i+.03), z+uz*(l*i+.03), l-.06, cats, F0+H-.1, depth, F0+.24)
# ── glass doors, open fridges
def freezer(x, z0, z1, cw, ce, H=3.3, d=1.05, sign=None): # a double run of glass doors along z
    n = round((z1-z0)/1.35); L = (z1-z0)/n; solid(x-d,x+d,0,F0+H+.25,z0,z1); bx(x-.05,x+.05,F0,F0+H,z0,z1,'frost',0,False); bx(x-d-.02,x+d+.02,F0,F0+.42,z0-.05,z1+.05,'fridge',.03,False); bx(x-d-.05,x+d+.05,F0+H-.30,F0+H+.25,z0-.05,z1+.05,'white',.05,False); surf('fztop',F0+H+.25,x-d+.1,x+d-.1,z0+.2,z1-.2,4)
    for zz in (z0,z1): bx(x-d,x+d,F0,F0+H,zz-.05,zz+.05,'white',.02,False); face('frozen','n' if zz == z0 else 's',x,F0+H*.62,zz+(-.06 if zz == z0 else .06),.40,1.9)
    for s, k, cat in ((1,'e',ce),(-1,'w',cw)):
        for i in range(n):
            c = z0+(i+.5)*L; xf = x+s*d; [bx(xf-s*.06,xf+s*.03,F0+.42,F0+H-.30,c+q*(L/2-.03)-.045,c+q*(L/2-.03)+.045,'steel',0,False) for q in (-1,1)]; [bx(xf-s*.06,xf+s*.03,y-.04,y+.04,c-L/2,c+L/2,'steel',0,False) for y in (F0+.46,F0+H-.34)]; quads([(xf-s*.02,F0+.46,c+s*L/2),(xf-s*.02,F0+.46,c-s*L/2),(xf-s*.02,F0+H-.34,c-s*L/2),(xf-s*.02,F0+H-.34,c+s*L/2)],[(0,1,2,3)],'pane',glass=True); bx(xf+s*.05,xf+s*.10,F0+1.2,F0+2.1,c-L/2+.12,c-L/2+.17,'steel',0,False)
            bx(xf-s*.10,xf-s*.07,F0+.5,F0+H-.4,c-L/2+.05,c-L/2+.09,'glowW',0,False); y = F0+.50; ns = BYCAT[cat[i%len(cat)]]
            while True:
                pick = RS.sample(ns, min(3,len(ns))); h = max(PACK[q]['h']*S_ for q in pick)
                if y+h > F0+H-.42: break
                bx(x+s*.06,xf-s*.12,y-.03,y,c-L/2+.02,c+L/2-.02,'steel',0,False); row(pick, k, xf-s*.14, c+(L/2-.08)*(1 if k == 'e' else -1), L-.16, y, .8, .02, .1, 'fz', 0, h+.05); y += h+.10
    if sign: [board('aisle'+sign, x+2.7, 6.1, zz, 1.35, 's', True, .08, 'white', 9.6) for zz in (z1-.4, z0+.6)]
def cooler_(k, x, z, L, cats, name=None, H=3.7, depth=1.35, col='white'): # an open wall fridge; x z = left end of the front seen from the front
    ux, uz, ox, oz = SIDE[k]; P = lambda u, e: (x+ux*u-ox*e, z+uz*u-oz*e); B_ = lambda u0, u1, e0, e1, y0, y1, m, s=False: bx(P(u0,e0)[0],P(u1,e1)[0],F0+y0,F0+y1,P(u0,e0)[1],P(u1,e1)[1],m,0,s)
    B_(0,L,0,depth,0,.62,col,True); B_(0,L,depth-.14,depth,.62,H,'frost',True); B_(0,L,.35,depth,H-.42,H,col,True); B_(0,L,.30,.36,H-.42,H-.30,'glowW'); [B_(u-.04,u+.04,.0 if u in (0,L) else .5,depth,.62,H-.42,col,True) for u in (0,L)]; n = max(1, round(L/2.6)); l = L/n
    for i in range(n):
        y = .64; lv = 0; ns = BYCAT[cats[i%len(cats)]]
        while True:
            pick = RS.sample(ns, min(3,len(ns))); h = max(PACK[q]['h']*S_ for q in pick); dep = depth-.2 if lv == 0 else .78
            if y+h > H-.46: break
            B_(i*l+.05,(i+1)*l-.03,depth-.15-dep,depth-.14,y-.04,y,'steel',True); q = P(i*l+.08, depth-.15-dep); row(pick, k, q[0], q[1], l-.16, F0+y, dep, .02, .1, cats[i%len(cats)], .16, h+.06); y += h+.14; lv += 1
    if name: q = P(L/2,.29); face(name,k,q[0],F0+H-.02+.45,q[1],.80); B_(L/2-.8*SIGNS[name][4]/2-.1,L/2+.8*SIGNS[name][4]/2+.1,.30,.40,H,H+.92,'white')
# ── fruit, clothes, people-size things
def _hemi(n=7): 
    V, FC, NO = [], [], []; k = 3
    for i in range(k+1): a = PI/2*(1-i/k)*1.12-.12; [V.append((math.cos(a)*math.cos(t*2*PI/n), math.sin(a), math.cos(a)*math.sin(t*2*PI/n))) for t in range(n)] if i < k+1 else None
    V = [Vector(v) for v in V]; F = [(i*n+t,i*n+(t+1)%n,(i+1)*n+(t+1)%n,(i+1)*n+t) for i in range(k) for t in range(n)]; return V, F
def _fruit():
    n = 8; k = 4; V = [(0,1,0)]+[(math.sin(i*PI*.62/k)*math.cos(t*2*PI/n), math.cos(i*PI*.62/k), math.sin(i*PI*.62/k)*math.sin(t*2*PI/n)) for i in range(1,k+1) for t in range(n)]; F = [(0,1+(t+1)%n,1+t) for t in range(n)]+[(1+i*n+t,1+i*n+(t+1)%n,1+(i+1)*n+(t+1)%n,1+(i+1)*n+t) for i in range(k-1) for t in range(n)]; V = np.array(V,'f8'); L = np.array([i for f in F for i in f],'i4'); return V, (L, np.array([len(f) for f in F],'i4')), np.zeros((len(V),2),'f4'), V
_FR = None
def fruit(x, y, z, r, m, sq=1.): 
    global _FR; _FR = _FR or _fruit(); V, FC, UV, NO = _FR; V = V*np.array([r,r*sq,r]); return inst((V,FC,UV,NO),'s',x,y,z,RS.random()*6,m)
def heap(x0, x1, z0, z1, y0, y1, r, m, sq=1., along='z', n=None): # fruit lying on a slope that rises from z0 to z1 (or x0 to x1)
    L, W = (z1-z0, x1-x0) if along == 'z' else (x1-x0, z1-z0); a = int(abs(L)/(r*1.75)); b = int(W/(r*1.9)); 
    for i in range(a):
        for j in range(b):
            t = (i+.5)/a; u = (j+.5+(i%2)*.4)/(b+.4); p = (x0+(x1-x0)*u, z0+(z1-z0)*t) if along == 'z' else (x0+(x1-x0)*t, z0+(z1-z0)*u); fruit(p[0]+RS.uniform(-.02,.02), y0+(y1-y0)*t+r*.35+RS.uniform(0,.03), p[1]+RS.uniform(-.02,.02), r*RS.uniform(.9,1.05), RS.choice(m) if isinstance(m, tuple) else m, sq)
_SH = dict(tee=[(-.18,0),(.18,0),(.18,.40),(.30,.30),(.36,.40),(.17,.56),(.07,.60),(0,.57),(-.07,.60),(-.17,.56),(-.36,.40),(-.30,.30),(-.18,.40)], pants=[(-.17,0),(-.03,0),(0,.42),(.03,0),(.17,0),(.17,.72),(-.17,.72)], dress=[(-.28,0),(.28,0),(.12,.55),(.13,.86),(.06,.90),(0,.80),(-.06,.90),(-.13,.86),(-.12,.55)], hood=[(-.21,0),(.21,0),(.21,.42),(.31,.10),(.40,.13),(.25,.60),(.10,.66),(.08,.80),(-.08,.80),(-.10,.66),(-.25,.60),(-.40,.13),(-.31,.10),(-.21,.42)])
def cloth(kind, x, y, z, yaw, m, sc=1.3, t=.05): # one garment, its top at y, seen flat along yaw
    P = [(a*sc,b*sc) for a, b in _SH[kind]]; top = max(b for a, b in P); n = len(P); c, s = math.cos(yaw), math.sin(yaw); V = [(x+a*c+e*s, y-top+b, z-a*s+e*c) for e in (t/2,-t/2) for a, b in P]; quads(V, [tuple(range(n)), tuple(range(2*n-1,n-1,-1))]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)], m)
TC = ('t1','t2','t3','t4','t5','t6','t7','t8')
def roundrack(x, z, kind='tee', cols=TC, r=.95, n=26): # a round rail full of clothes
    y = F0+2.0; ring = [(x+math.cos(a)*r,y,z+math.sin(a)*r) for a in [i*2*PI/20 for i in range(21)]]; wire(ring,.022,'chrome',5,1); rod((x,F0,z),(x,y+.3,z),.035,'chrome',7); [rod((x,y,z),(x+math.cos(a)*r,y,z+math.sin(a)*r),.018,'chrome',5) for a in (0,2.09,4.19)]; [rod((x,F0+.05,z),(x+math.cos(a)*.7,F0+.03,z+math.sin(a)*.7),.03,'chrome',5) for a in (.5,2.6,4.7)]; m = RS.sample(cols,3); [cloth(kind, x+math.cos(a)*r, y-.05, z+math.sin(a)*r, -a+RS.uniform(-.1,.1), m[int(i/n*3)%3]) for i, a in enumerate([i*2*PI/n for i in range(n)])]; solid(x-r*.85,x+r*.85,F0,y,z-r*.85,z+r*.85); board(RS.choice(('pr1','pr3','pr4','pr6')), x, y+.62, z, .42, 's', True, .03, 'chrome')
def rail(x, z, L, k='x', kind='tee', two=False, H=2.1): # a straight rail
    y = F0+H; a, b = ((x-L/2,z),(x+L/2,z)) if k == 'x' else ((x,z-L/2),(x,z+L/2)); rod((a[0],y,a[1]),(b[0],y,b[1]),.025,'chrome',6); [(rod((p[0],F0,p[1]),(p[0],y,p[1]),.03,'chrome',6), rod((p[0]-(.4 if k != 'x' else 0),F0+.03,p[1]-(.4 if k == 'x' else 0)),(p[0]+(.4 if k != 'x' else 0),F0+.03,p[1]+(.4 if k == 'x' else 0)),.03,'chrome',5)) for p in (a,b)]; n = int(L/.11); cs = RS.sample(TC,3)
    [cloth(kind, a[0]+(b[0]-a[0])*(i+.5)/n, y-.05, a[1]+(b[1]-a[1])*(i+.5)/n, (PI/2 if k == 'x' else 0)+RS.uniform(-.08,.08), cs[int(i/n*3)]) for i in range(n) if RS.random() < .93]; hx, hz = (L/2,.42) if k == 'x' else (.42,L/2); solid(x-hx,x+hx,F0+.5,y,z-hz,z+hz)
def table(x, z, w, d, h=1.25, m='wood2', fold=True): # a table of folded clothes
    bx(x-w/2,x+w/2,F0+h-.08,F0+h,z-d/2,z+d/2,m,.02); [bx(x+a*(w/2-.1)-.05,x+a*(w/2-.1)+.05,F0,F0+h-.08,z+b*(d/2-.1)-.05,z+b*(d/2-.1)+.05,m,0,False) for a in (-1,1) for b in (-1,1)]; solid(x-w/2,x+w/2,F0,F0+h,z-d/2,z+d/2); nx, nz = int(w/.62), int(d/.66)
    for i in range(nx):
        for j in range(nz):
            c = RS.choice(TC); hh = RS.randint(2,6)
            if RS.random() < .2: continue
            [bx(x-w/2+(i+.5)*w/nx-.23+RS.uniform(-.01,.01),x-w/2+(i+.5)*w/nx+.23,F0+h+q*.055,F0+h+q*.055+.05,z-d/2+(j+.5)*d/nz-.25,z-d/2+(j+.5)*d/nz+.25,c if RS.random() < .8 else RS.choice(TC),.02,False) for q in range(hh)]
    surf('ctable',F0+h,x-w/2+.1,x+w/2-.1,z-d/2+.1,z+d/2-.1,4)
def group(f, x, z, yaw, y=0.): # build something round 0,0 and turn it into place, collisions too
    a, b = len(OB), len(SOL); f(); R = Matrix.Rotation(yaw,4,'Z')
    for o in OB[a:]:
        L = Matrix.Translation(o.location); o.data.transform(L); o.location = Vector((0,0,0)); o.data.transform(R); o.location = g(x,y,z)
    new = SOL[b:]; del SOL[b:]; c, s = math.cos(yaw), math.sin(yaw); T = lambda p: (x+p[0]*c+p[2]*s, y+p[1], z-p[0]*s+p[2]*c)
    for q in new:
        if 'b' in q: v = q['b']; p = ((v[0]+v[1])/2,(v[2]+v[3])/2,(v[4]+v[5])/2); z_ = (v[1]-v[0],v[3]-v[2],v[5]-v[4]); r = (0,0,0)
        else: p, z_, r = q['p'], q['s'], q['r']
        P = T(p); q4 = (yaw/(PI/2))%1
        if r == (0,0,0) and min(q4,1-q4) < 1e-3: w, d = (z_[0],z_[2]) if round(yaw/(PI/2))%2 == 0 else (z_[2],z_[0]); solid(P[0]-w/2,P[0]+w/2,P[1]-z_[1]/2,P[1]+z_[1]/2,P[2]-d/2,P[2]+d/2)
        elif r[0] == 0 and r[2] == 0: tilted(P, z_, (0,r[1]+yaw,0))
        else: e = (Matrix.Rotation(yaw,3,'Y')@Matrix.Rotation(r[0],3,'X')@Matrix.Rotation(r[1],3,'Y')@Matrix.Rotation(r[2],3,'Z')); X_ = e.to_euler('ZYX'); ry = math.asin(max(-1,min(1,e[0][2]))); rx = math.atan2(-e[1][2],e[2][2]); rz = math.atan2(-e[0][1],e[0][0]); tilted(P, z_, (rx,ry,rz))
