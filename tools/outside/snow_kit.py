# The big pieces of Snowline, modelled properly. All our own designs. Collisions come from the simple shapes in snow.py (ghost), so a finer look never changes how you walk.
import math, random, numpy as np; import world; from world import *; from geo import Geo
def ghost(f, *a, **k): # run the simple version, keep only its collisions
    n, m = len(OB), len(GL); f(*a, **k); del OB[n:]; del GL[m:]
def skin(f, us, vs, m, two=False, glass=False): # a smooth sheet: f(u, v) -> game point or None for a hole
    P = {}; co, fs = [], []
    for i, u in enumerate(us):
        for j, v in enumerate(vs):
            p = f(u, v)
            if p is not None: P[i,j] = len(co); co.append((p[0], -p[2], p[1]))
    for i in range(len(us)-1):
        for j in range(len(vs)-1):
            q = [P.get(k) for k in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            if None not in q: fs.append(tuple(q))
    if not fs: return
    C = np.array(co, float); F = np.array(fs); n = np.cross(C[F[:,2]]-C[F[:,0]], C[F[:,3]]-C[F[:,1]]); N = np.zeros_like(C); [np.add.at(N, F[:,k], n) for k in range(4)]; N /= np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9)
    for w in ((1,-1) if two else (1,)): Q = F if w > 0 else F[:,::-1]; o = Geo(C+N*(-.03 if w < 0 else 0), [tuple(int(a) for a in r) for r in Q], m, None, (N*w)[Q.ravel()]); (GL if glass else OB).append(o)
def wheel(x, y, z, s, r=.95, w=.5, hub='chrome'): # s = side it looks to. Tread blocks, sidewall, a dished rim, nuts
    def put(o): o.data.transform(Matrix.Rotation(s*PI/2,4,'Y')); o.location = g(x,y,z); OB.append(o)
    put(spin([(0,w*.35),(r*.52,w*.38),(r*.62,w*.5),(r*.86,w*.52),(r*.97,w*.40),(r,w*.2),(r,-w*.35),(r*.9,-w*.5),(0,-w*.5)],0,0,0,'rub',28)); put(spin([(0,w*.44),(r*.16,w*.46),(r*.2,w*.34),(r*.44,w*.30),(r*.53,w*.50),(r*.57,w*.50),(r*.56,w*.3)],0,0,0,hub,24))
    for i in range(6): a = i*PI/3; sphere(.045, x+s*w*.36, y+math.cos(a)*r*.32, z+math.sin(a)*r*.32, 'steel', n=6)
    for i in range(26): a = i*2*PI/26; tb((x-s*.03,y+math.cos(a)*r*1.005,z+math.sin(a)*r*1.005),(w*.8,.05,.11),(a,0,0),'black',0,False)
def lamp(x, y, z, d, r, m): # a round lamp in a metal ring, d = (dx, dz) it shines to
    a = math.atan2(d[0], d[1])
    for pr, mm in (([(r*1.25,-.10),(r*1.25,.05),(r*1.05,.09),(r,.04)],'chrome'), ([(0,.085),(r*.6,.07),(r,.03)],m)): o = spin(pr,0,0,0,mm,20); o.data.transform(Matrix.Rotation(PI/2,4,'X')); o.data.transform(Matrix.Rotation(a,4,'Z')); o.location = g(x,y,z); OB.append(o)
def seat(x, z, w, y, yaw=1, m='plum'): # a bench for two: cushion, back, tube frame, grab bar
    b = w/2; bx(x-b,x+b,y+.52,y+.76,z-.42,z+.42,m,.09,False,2); tb((x,y+1.28,z+yaw*.44),(w,1.1,.17),(yaw*.14,0,0),m,.07,False); [wire([(x+s*(b-.1),y,z-.3),(x+s*(b-.1),y+.5,z-.3),(x+s*(b-.1),y+.5,z+.36*1),(x+s*(b-.1),y,z+.36)],.035,'steel',6,3) for s in (-1,1)]; wire([(x-b+.1,y+1.75,z+yaw*.52),(x-b+.1,y+1.96,z+yaw*.54),(x+b-.1,y+1.96,z+yaw*.54),(x+b-.1,y+1.75,z+yaw*.52)],.03,'chrome',6,3); tb((x,y+1.62,z+yaw*.49),(w*.7,.22,.19),(yaw*.14,0,0),'jacketA',.03,False)
def shuttle(x, z): # the ski bus: round shoulders, wheel arches, open windows with rubber seals, a rack of skis on top
    w, L = 2.2, 7.6; W = [(-5.6,-1),(4.6,-1),(-5.6,1),(4.6,1)]; doors = {-1: (-1.2,1.2), 1: (-4.0,-1.6)}
    prof = lambda y: w+.05*math.sin(min(max((y-.4)/1.9,0),1)*PI)-(max(y-2.3,0)*.055) # how far out the side is at a height
    ys = [.42,.55,.8,1.1,1.4,1.7,2.0,2.24]
    for s in (-1,1):
        d = doors[s]; zs = sorted({*np.round(np.linspace(-L+.32,L-.32,77),3), d[0], d[1]})
        def side(u, v, s=s, d=d):
            if d[0]+.01 < u < d[1]-.01: return None
            low = .42
            for q, k in W:
                if k == s and abs(u-q) < 1.13: low = max(low, 1.0+math.sqrt(max(1.13**2-(u-q)**2,0))*.98)
            y = max(v, low) if v < 2.1 else v; return (x+s*prof(y), y, z+u)
        for a, b in ((-9,d[0]),(d[1],9)): U = [q for q in zs if a <= q <= b]; skin(side, U if s < 0 else U[::-1], ys, 'busB')
        for a, b in ((-L+.3,d[0]),(d[1],L-.3)):
            bx(x+s*(w-.02)-.05,x+s*(w-.02)+.05,2.2,2.32,z+a,z+b,'chrome',.02,False); skin(lambda u, v, s=s: (x+s*(prof(v)+.012),v,z+u), np.linspace(a,b,2) if s < 0 else np.linspace(b,a,2), [1.72,1.9], 'jacketA'); cu = sorted({a, b, *[c for q, k in W if k == s for c in (q-1.15,q+1.15) if a < c < b]}); [bx(x+s*(w-.12)-.03,x+s*(w-.12)+.03,.95,2.24,z+c,z+e_,'busW',0,False) for c, e_ in zip(cu,cu[1:]) if not any(k == s and abs((c+e_)/2-q) < 1.1 for q, k in W)]
        for q, k in W:
            if k != s: continue
            wire([(x+s*(w+.05),1.0+math.sin(a)*1.13,z+q+math.cos(a)*1.13) for a in np.linspace(0,PI,13)],.055,'rub',6,2); wheel(x+s*(w-.32),.95,z+q,s)
            hx = lambda v, r: (x+s*(w-.03-1.0*v)); arch = np.linspace(-.5,PI+.5,17); A_ = arch if s > 0 else arch[::-1]
            skin(lambda u, v, q=q: (hx(v,0),max(.3,1.0+math.sin(u)*1.12),z+q+math.cos(u)*1.12), A_[::-1], [0,1], 'black'); skin(lambda u, v, q=q: (hx(v,0),1.0+math.sin(u)*1.16,z+q+math.cos(u)*1.16), np.linspace(0,PI,15)[::(1 if s > 0 else -1)], [.06,1.02], 'busW')
            for f_, m_ in ((-1,'black'),(1,'busW')): c_ = [(hx(1.0+(.03 if m_ == 'busW' else 0),0),1.0,z+q)]+[(hx(1.0+(.03 if m_ == 'busW' else 0),0),1.0+math.sin(a)*1.14,z+q+math.cos(a)*1.14) for a in np.linspace(-.45,PI+.45,17)]; quads(c_, [((0,i+1,i+2) if (f_*s > 0) else (0,i+2,i+1)) for i in range(16)]+[((0,i+2,i+1) if (f_*s > 0) else (0,i+1,i+2)) for i in range(16)], m_)
        n = [q for q in np.arange(-L+.35,L,1.82)]; n = [q for q in n if not d[0]+.02 < q < d[1]-.02]+[d[0],d[1]]
        for q in sorted(n): rod((x+s*(w-.06),2.25,z+q),(x+s*(w-.17),3.95,z+q),.075,'busW',8)
        for a, b in zip(sorted(n), sorted(n)[1:]):
            if a >= d[0]-.01 and b <= d[1]+.01 or b-a < .5: continue
            wire([(x+s*(w-.08),2.40,z+a+.14),(x+s*(w-.08),2.40,z+b-.14),(x+s*(w-.15),3.76,z+b-.14),(x+s*(w-.15),3.76,z+a+.14),(x+s*(w-.08),2.40,z+a+.14)],.035,'rub',5,1)
        e = z+sum(d)/2; bx(x+s*(w+.5)-.5,x+s*(w+.5)+.5,.33,.45,e-1.1,e+1.1,'iron',.03,False); [bx(x+s*(w+.5)-.42+i*.17,x+s*(w+.5)-.36+i*.17,.45,.465,e-1.0,e+1.0,'alu',0,False) for i in range(6)]; [rod((x+s*(w+.12),.1,e+k),(x+s*(w+.9),.38,e+k),.05,'iron',6) for k in (-.9,.9)]; [rod((x+s*(w-.25),.95,e+k*1.05),(x+s*(w-.25),3.8,e+k*1.05),.045,'jacketA',8) for k in (-1,1)]
        for k in (-1,1): tb((x+s*(w-.18),2.4,z+(d[0] if k < 0 else d[1])+k*.38),(.07,2.7,.72),(0,0,s*.05),'busW',.03,False)
    # roof: one curved sheet with ribs, snow lying on it
    def roof(u, v): a = PI*(v); e = 1-max(0,(abs(u)-(L-.55))/.55)**2*.5; return (x-math.cos(a)*(w-.12)*(.94+.06*e), 3.9+math.sin(a)**.62*.62*e, z+u)
    U = np.concatenate([np.linspace(-L+.02,-L+.55,5),np.linspace(-L+1.2,L-1.2,12),np.linspace(L-.55,L-.02,5)]); V = np.linspace(0,1,17); skin(roof, U[::-1], V, 'busB'); skin(lambda u, v: (x-math.cos(PI*v)*(w-.2), 3.86+math.sin(PI*v)*.42, z+u), U, np.linspace(0,1,9), 'busW')
    R = random.Random(4); skin(lambda u, v: (x-1.62+v*3.24+math.sin(u*2.1)*.07, 4.38+(math.sin(PI*v)**.5*.40+.12)*(1 if abs(u) < L-.8 else .2)+math.sin(u*1.7+v*5)*.04, z+u), np.linspace(L-.45,-L+.45,30), np.linspace(0,1,10), 'snowT')
    for s in (-1,1): wire([(x+s*1.5,4.42,z-5.6),(x+s*1.5,4.98,z-5.4),(x+s*1.5,4.98,z+5.0),(x+s*1.5,4.42,z+5.2)],.05,'steel',7,3)
    for q in (-4.6,-1.4,1.8,4.6): rod((x-1.5,4.98,z+q),(x+1.5,4.98,z+q),.045,'steel',7)
    for i in range(9): o = -1.25+i*.29; tb((x+o,5.07,z-1.4+R.uniform(-.5,.5)),(.11,.05,3.9),(0,R.uniform(-.02,.02),0),('red','jacketB','jacketA','navy','white')[i%5],.0,False)
    for q in (-3.4,.6): rod((x-1.5,5.13,z+q),(x+1.5,5.13,z+q),.035,'black',6)
    # ends
    for e in (-1,1):
        def end(u, v, e=e): b = .55; k = min(1,(w-abs(u))/b); return (x+u, v, z+e*(L-.32+.32*math.sin(PI/2*k**.7)))
        us = [-w,-w+.04,-w+.12,-w+.28,-w+.55,-1.2,-.6,0,.6,1.2,w-.55,w-.28,w-.12,w-.04,w]; skin(end, us[::(1 if e > 0 else -1)], [.42,.8,1.2,1.6,2.0,2.3], 'busB'); bx(x-w+.14,x+w-.14,.95,2.28,z+e*(L-.2)-.03,z+e*(L-.2)+.03,'busW',0,False)
        for s in (-1,1): rod((x+s*(w-.12),2.28,z+e*(L-.16)),(x+s*(w-.28),3.96,z+e*(L-.34)),.10,'busW',9); lamp(x+s*1.55,1.45,z+e*(L+.0),(0,e),.27 if e > 0 else .17,'lampW' if e > 0 else 'lampR'); lamp(x+s*1.02,1.38,z+e*(L+.0),(0,e),.13,'lampO')
        wire([(x-w-.02,.72,z+e*(L-.35)),(x-w+.25,.72,z+e*(L+.12)),(x+w-.25,.72,z+e*(L+.12)),(x+w+.02,.72,z+e*(L-.35))],.15,'alu',9,5); [bx(x-1.0,x+1.0,1.72+i*.11,1.77+i*.11,z+e*(L+.01)-.02,z+e*(L+.01)+.02,'chrome' if e > 0 else 'black',0,False) for i in range(4)]; bx(x-1.45,x+1.45,3.9,4.36,z+e*(L-.42)-.1,z+e*(L-.42)+.1,'black',.06,False)
    for i, h in enumerate((.0,.14,.28,.42,.56)): bx(x-1.2+i*.52,x-.92+i*.52,4.04,4.2,z+L-.31,z+L-.29,'jacketA',0,False) # the blind: five plain marks
    for s in (-1,1): wire([(x+s*(w-.1),3.5,z+L-.2),(x+s*(w+.35),3.55,z+L+.25),(x+s*(w+.4),3.2,z+L+.3)],.035,'black',6,4); bx(x+s*(w+.4)-.16,x+s*(w+.4)+.16,2.6,3.2,z+L+.26,z+L+.36,'black',.05,False)
    [tb((x+s*.75,2.42,z+L+.02),(1.1,.04,.03),(0,0,s*.12),'black',0,False) for s in (-1,1)]
    # inside
    bx(x-w+.12,x+w-.12,.86,.95,z-L+.2,z+L-.2,'rub',0,False); [bx(x-.45+i*.18,x-.41+i*.18,.95,.965,z-L+.6,z+L-1.8,'steel',0,False) for i in range(6)]; [seat(x+s*1.32,z+q,1.25,.95) for s, Q in ((1,(-.5,1.1,2.6)),(-1,(-3.5,-2.1,2.5))) for q in Q]; [seat(x+k*.95,z-L+.62,1.75,.95,-1) for k in (-1,1)]; [rod((x+s*.55,.95,z+q),(x+s*.55,4.1,z+q),.04,'jacketA',8) for s, q in ((1,-4.3),(-1,-1.5),(1,-1.3),(-1,1.5),(1,3.4),(-1,3.4))]; [rod((x+s*.6,3.85,z-L+.8),(x+s*.6,3.85,z+L-2.2),.035,'chrome',7) for s in (-1,1)]
    for s in (-1,1):
        for q in np.arange(-6,5,1.1): wire([(x+s*.6,3.84,z+q),(x+s*.6,3.55,z+q)],.018,'black',5,1); o = geo.turned([(.10,-.02),(.13,0),(.10,.02),(.10,-.02)],0,0,0,'white',12); o.data.transform(Matrix.Rotation(PI/2,4,'X')); o.location = g(x+s*.6,3.44,z+q); OB.append(o)
    seat(x-1.1,z+5.7,1.0,1.05,-1,'black'); bx(x-1.9,x+1.9,1.7,2.25,z+6.7,z+7.25,'black',.12,False,2); rod((x-1.1,1.3,z+6.9),(x-1.1,2.35,z+6.35),.05,'iron',7); o = spin([(.42,-.04),(.47,0),(.42,.04),(.38,0),(.42,-.04)],0,0,0,'black',22); o.data.transform(Matrix.Rotation(-.9,4,'X')); o.location = g(x-1.1,2.4,z+6.3); OB.append(o); [tb((x-1.1,2.4,z+6.3),(.8,.05,.06),(-.9+PI/2*0,0,a),'black',0,False) for a in (.3,-.3)]
def track(x, z, s, a=-3.5, b=3.0, h=.66, r=.58): # one crawler: a belt round its wheels, bars all the way round
    cy = .25+r; n = 64; x0, x1 = x+a+r, x+b-r; per = 2*(x1-x0)+2*PI*r
    def at(t, q=0.):
        d = (t%1)*per
        if d < x1-x0: return (x0+d, cy+r+q, 0.)
        d -= x1-x0
        if d < PI*r: k = d/r; return (x1+math.sin(k)*(r+q), cy+math.cos(k)*(r+q), k)
        d -= PI*r
        if d < x1-x0: return (x1-d, cy-r-q, PI)
        k = (d-(x1-x0))/r; return (x0-math.sin(k)*(r+q), cy-math.cos(k)*(r+q), PI+k)
    U = np.linspace(0,1,n+1); skin(lambda u, v: (*at(u)[:2], z+v), U, [-h,0,h], 'rub'); skin(lambda u, v: (*at(u,-.07)[:2], z+v), U[::-1], [-h,h], 'rub')
    for e in (-1,1): skin(lambda u, v, e=e: (*at(u,-.07 if (v > 0) == (e > 0) else 0)[:2], z+e*h), U, [-1,1], 'rub')
    for i in range(46): X_, Y_, k = at(i/46,.05); tb((X_,Y_,z),(.10,.13,2*h+.08),(0,0,-k),'alu',.0,False)
    for i in range(5): c = x0+.05+(x1-x0-.1)*i/4; [turned_x(c,cy-.03,z+e*(h-.06),e,r*.80) for e in (-1,1)]
    bx(x0,x1,cy-.12,cy+.12,z-h+.25,z+h-.25,'iron',.04,False)
def turned_x(x, y, z, e, r):
    for pr, m in (([(0,.03),(r*.25,.05),(r*.32,-.03),(r*.72,-.05),(r*.8,.03),(r,.03),(r,-.12)],'groom'), ([(0,.09),(.09,.08),(.12,.02)],'steel')): o = spin(pr,0,0,0,m,18); o.data.transform(Matrix.Rotation(PI/2 if e > 0 else -PI/2,4,'X')); o.location = g(x,y,z); OB.append(o)
def piste(x, z): # the groomer: crawlers, a leaning glass cab, engine deck with louvres, a curved blade on arms, a tiller behind
    for s in (-1,1): track(x, z+s*2.0, s); bx(x-3.0,x+2.5,1.52,1.62,z+s*2.0-.7,z+s*2.0+.7,'groom',.04,False); [bx(x-2.7+i*.5,x-2.45+i*.5,1.62,1.65,z+s*2.0-.5,z+s*2.0+.5,'black',0,False) for i in range(10)]
    B = [(-3.4,1.15),(-3.5,1.9),(-3.25,2.55),(-1.0,2.72),(-.75,2.0),(2.35,2.0),(2.75,1.6),(2.7,1.0)]; skin(lambda u, v: (x+B[int(u)][0], B[int(u)][1], z+v), range(len(B)), [-1.4,1.4], 'groom')
    for e in (-1,1): quads([(x+a,b,z+e*1.4) for a, b in B], [tuple(range(len(B)))[::(-1 if e > 0 else 1)]], 'groom'); [bx(x-2.95+i*.26,x-2.80+i*.26,1.75,2.4,z+e*1.42-.02,z+e*1.42+.02,'black',0,False) for i in range(7)]
    [tb((x-2.9+i*.22,2.68+i*.012,z),(.09,.06,2.0),(0,0,.4),'black',0,False) for i in range(8)]; rod((x-1.25,2.6,z-1.0),(x-1.25,3.7,z-1.0),.10,'steel',10); rod((x-1.25,3.7,z-1.0),(x-1.42,3.9,z-1.0),.10,'steel',10)
    # the cab: posts, frames, glass that leans, a seat and levers
    C = [(-.6,2.0),(-.55,3.95),(1.35,3.95),(2.25,2.55),(2.2,2.0)]
    for e in (-1,1):
        z1 = z+e*1.42; [rod((x+p[0],p[1],z1),(x+q[0],q[1],z1-e*(.12 if q[1] > 3 else 0)),.075,'black',8) for p, q in zip(C,C[1:])]; quads([(x+a,b,z1-e*(.12 if b > 3 else 0)) for a, b in C], [tuple(range(5))[::(-1 if e > 0 else 1)]], 'pane', glass=True); rod((x+.55,2.0,z1),(x+.55,3.95,z1-e*.12),.06,'black',8); wire([(x+.75,2.8,z1+e*.08),(x+.75,2.85,z1+e*.16),(x+1.15,2.85,z1+e*.16),(x+1.15,2.8,z1+e*.08)],.025,'chrome',6,2)
        wire([(x+1.9,3.4,z1),(x+2.3,3.6,z1+e*.5)],.03,'black',6,2); bx(x+2.2,x+2.28,3.1,3.8,z1+e*.32,z1+e*.72,'black',.03,False); lamp(x+1.45,4.28,z+e*1.1,(1,0),.17,'lampW'); lamp(x+1.45,4.28,z+e*.6,(1,0),.17,'lampW'); lamp(x+2.74,1.78,z+e*1.05,(1,0),.18,'lampW'); lamp(x-3.5,1.95,z+e*1.1,(-1,0),.13,'lampR')
    for p, q in zip(C[1:],C[2:]): quads([(x+p[0],p[1],z-1.36),(x+p[0],p[1],z+1.36),(x+q[0],q[1],z+1.36),(x+q[0],q[1],z-1.36)], [(0,1,2,3)], 'groom' if p[1] == q[1] else 'pane', glass=p[1] != q[1]) if p[1] != q[1] else skin(lambda u, v: (x-.8+u*2.35, 3.96+math.sin(PI*v)*.10+math.sin(PI*u)*.06, z-1.6+v*3.2), np.linspace(1,0,7), np.linspace(0,1,9), 'groom')
    bx(x-.8,x+1.55,3.86,3.97,z-1.6,z+1.6,'groom',.04,False); skin(lambda u, v: (x-.7+u*2.0, 4.05+math.sin(PI*v)**.5*.27*math.sin(PI*u)**.35, z-1.35+v*2.7), np.linspace(1,0,9), np.linspace(0,1,9), 'snowT'); sphere(.13,x-.3,4.25,z,'lampO',(1,1.1,1),12); rod((x-.4,4.0,z+1.2),(x-.5,5.6,z+1.25),.018,'black',5)
    seat(x+.1,z,.9,1.75,1,'black'); [rod((x+.8,2.0,z+e*.35),(x+.95,2.75,z+e*.35),.03,'black',6) or sphere(.07,x+.95,2.8,z+e*.35,'red',n=8) for e in (-1,1)]; bx(x+1.55,x+1.95,2.0,2.6,z-.7,z+.7,'black',.08,False,2)
    # blade
    skin(lambda u, v: (x+4.25-.42*math.sin(PI*(.12+.76*v))+.12*abs(u)**3, .12+v*1.62, z+u*3.05), np.linspace(1,-1,17), np.linspace(0,1,9), 'groom'); skin(lambda u, v: (x+4.15-.42*math.sin(PI*(.12+.76*v))+.12*abs(u)**3, .12+v*1.62, z+u*3.05), np.linspace(-1,1,17), np.linspace(0,1,9), 'groom'); bx(x+4.02,x+4.24,.04,.18,z-3.05,z+3.05,'steel',.03,False); rod((x+4.15,1.75,z-3.05),(x+4.15,1.75,z+3.05),.06,'groom',8); [tb((x+3.72,.9,z+q),(.12,1.4,.08),(0,0,0),'groom',.02,False) for q in np.arange(-2.7,2.8,.9)]
    for e in (-1,1): wire([(x+2.4,1.1,z+e*1.0),(x+3.1,.72,z+e*1.0),(x+3.75,.72,z+e*1.05)],.13,'groom',8,3); rod((x+2.6,1.65,z+e*.6),(x+3.3,1.35,z+e*.7),.11,'black',10); rod((x+3.3,1.35,z+e*.7),(x+3.78,1.18,z+e*.75),.06,'chrome',10)
    # tiller
    rod((x-3.95,.42,z-2.6),(x-3.95,.42,z+2.6),.26,'iron',14); [tb((x-3.95+math.cos(i*2.4)*.3,.42+math.sin(i*2.4)*.3,z-2.45+i*.17),(.16,.07,.05),(0,0,-i*2.4),'steel',0,False) for i in range(30)]; skin(lambda u, v: (x-3.95+math.cos(PI*(.15+.8*v))*.46, .45+math.sin(PI*(.15+.8*v))*.46, z+u*2.7), [1,-1], np.linspace(0,1,9), 'groom', True); [wire([(x-3.4,1.3,z+e*.8),(x-3.8,1.2,z+e*.8),(x-3.95,.9,z+e*.8)],.08,'iron',8,3) for e in (-1,1)]
def cabin(x, z): # the cable cabin: rounded corners, leaning glass, sliding doors half open, ski baskets, hanger with its grip
    [bx(x-3.2,x+3.2,0,.4,z+s*1.4-.25,z+s*1.4+.25,'logX',.05,False) for s in (-1,1)]; [bx(x+a-.2,x+a+.2,.0,.2,z-2.2,z+2.2,'logZ',.03,False) for a in (-2.2,2.2)]; hw, hd, r = 3.0, 2.1, .55; bx(x-hw,x+hw,.40,.56,z-hd,z+hd,'iron',.05,False); [bx(x-2.8+i*.4,x-2.52+i*.4,.56,.62,z-1.95,z+1.95,'alu',.0,False) for i in range(15)]
    def ring(t): # once round the plan
        L = [(hw-r,hd-r,0),(-(hw-r),hd-r,PI/2),(-(hw-r),-(hd-r),PI),(hw-r,-(hd-r),PI*1.5)]; k = int(t*4)%4; f = t*4-int(t*4); a = L[k][2]; b = L[(k+1)%4]
        if f < .5: q = a+f*PI; return (L[k][0]+math.cos(q)*r, L[k][1]+math.sin(q)*r)
        q = a+PI/2; p0 = (L[k][0]+math.cos(q)*r, L[k][1]+math.sin(q)*r); p1 = (b[0]+math.cos(q)*r, b[1]+math.sin(q)*r); h = (f-.5)*2; return (p0[0]+(p1[0]-p0[0])*h, p0[1]+(p1[1]-p0[1])*h)
    lean = lambda y: 1-max(0,y-1.9)*.028; T = np.linspace(0,1,129); door = lambda p: abs(p[0]) < 1.0 and abs(abs(p[1])-hd) < .01
    def wall_(u, v, k=1.): p = ring(u%1); return None if door(p) else (x+p[0]*lean(v)*k, v, z+p[1]*lean(v)*k)
    skin(wall_, T[::-1], [.56,.8,1.2,1.6,1.9], 'cabin'); skin(lambda u, v: wall_(u,v,.975), T, [.56,1.2,1.9], 'white'); skin(lambda u, v: wall_(u,v,1.004), T[::-1], [1.22,1.42], 'white'); skin(wall_, T[::-1], [1.9,3.5], 'pane', glass=True); skin(lambda u, v: (lambda p: (x+p[0]*lean(3.5), v, z+p[1]*lean(3.5)))(ring(u%1)), T[::-1], [3.44,3.62], 'cabin')
    for y, q, m in ((1.92,.055,'rub'),(.60,.05,'chrome')):
        P = [wall_(u,y,1.004) for u in T]; i = 0
        while i < len(P):
            if P[i] is None: i += 1; continue
            j = i
            while j < len(P) and P[j] is not None: j += 1
            j-i > 2 and wire(P[i:j:2]+[P[j-1]], q, m, 6, 1); i = j
    for a, b in ((hw-.16,hd-.16),(-hw+.16,hd-.16),(-hw+.16,-hd+.16),(hw-.16,-hd+.16)): rod((x+a,1.9,z+b),(x+a*lean(3.5),3.5,z+b*lean(3.5)),.07,'cabin',8)
    for s in (-1,1):
        for k in (-1,1): rod((x+k*1.0,.6,z+s*(hd-.02)),(x+k*1.0,3.5,z+s*(hd-.02)*lean(3.5)),.07,'cabin',8); bx(x+k*1.52-.5,x+k*1.52+.5,.72,1.88,z+s*(hd+.09)-.04,z+s*(hd+.09)+.04,'cabin',.04,False); wire([(x+k*1.02,.7,z+s*(hd+.09)),(x+k*1.02,3.4,z+s*(hd+.05)),(x+k*2.02,3.4,z+s*(hd+.05)),(x+k*2.02,.7,z+s*(hd+.09))],.045,'cabin',6,1); rod((x+k*1.16,1.5,z+s*(hd+.17)),(x+k*1.16,2.3,z+s*(hd+.17)),.03,'chrome',7)
        rod((x-2.2,3.52,z+s*(hd+.09)),(x+2.2,3.52,z+s*(hd+.09)),.05,'steel',7); bx(x-.95,x+.95,.42,.52,z+s*(hd+.2)-.22,z+s*(hd+.2)+.22,'iron',.02,False)
        for q in (-1,1): # ski baskets on the ends
            pass
    for e in (-1,1):
        X_ = x+e*(hw+.22); wire([(X_,.95,z-1.3),(X_,.95,z+1.3)],.035,'steel',6,1); wire([(X_,1.75,z-1.3),(X_,1.75,z+1.3)],.035,'steel',6,1); [wire([(x+e*hw,1.75,z+q),(X_,1.75,z+q),(X_,.9,z+q),(x+e*hw,.9,z+q)],.028,'steel',5,1) for q in np.linspace(-1.3,1.3,7)]; [tb((X_-e*.09,2.0+i*.05,z-.85+i*.42),(.05,2.5,.10),(.03*(i-2),0,0),('jacketB','red','jacketA','navy','white')[i],0,False) for i in range(5 if e > 0 else 3)]
    skin(lambda u, v: (lambda p: (x+p[0]*(1.03*v), 3.62+.34*math.sqrt(max(0,1-v**3.2)), z+p[1]*(1.03*v)))(ring(u%1)), T[::-1], [1,.97,.9,.78,.55,.25,.02][::-1], 'cabin', True); skin(lambda u, v: (lambda p: (x+p[0]*.9*v, 3.96+.30*(1-v**4)+.02*math.sin(u*40), z+p[1]*.9*v))(ring(u%1)), np.linspace(1,0,49), [.02,.4,.7,.9,1], 'snowT')
    for s in (-1,1): rod((x+s*.9,3.9,z),(x+s*.16,5.6,z+.12),.09,'iron',9); rod((x+s*.9,3.9,z),(x+s*.9,3.9,z+.02),.2,'steel',10)
    rod((x,5.5,z+.12),(x,6.3,z+.2),.13,'iron',10); bx(x-1.3,x+1.3,6.2,6.42,z+.05,z+.35,'iron',.05,False); [turned_x(x+a,6.62,z+.2,e,.26) for a in (-1.0,-.35,.35,1.0) for e in (-1,1)]; [rod((x+s*2.3,3.1,z-1.7),(x+s*2.3,3.1,z+1.7),.035,'chrome',7) for s in (-1,1)]; [bx(x+s*2.55-.28,x+s*2.55+.28,1.0,1.12,z-1.5,z+1.5,'woodZ',.03,False) for s in (-1,1)]

def mannequin(x, z, y, yaw, jk, pants='pantsA', pose=0, k=1.42): # a shop dummy, our own: a smooth body on a steel foot, seams where it comes apart, ball joints at neck and wrists, dressed for the snow
    c, s = math.cos(yaw), math.sin(yaw); P = lambda a, b, d: (x+(a*c+d*s)*k, y+b*k, z+(-a*s+d*c)*k); R = random.Random(int(x*13+z*7)); pose = pose%4; other = ('jacketA','jacketB','jacketC','navy')[(int(abs(x)*3)+pose)%4]; other = 'white' if other == jk else other
    def tube(S, m, n=14, p=2., cap=(1,1)): # S = (height, x, z, half width, half depth); p makes it squarer
        q = lambda a, w: math.copysign(abs(math.cos(a))**(2/p), math.cos(a))*w; r = lambda a, w: math.copysign(abs(math.sin(a))**(2/p), math.sin(a))*w; H = np.arange(len(S)); fine = np.linspace(0,len(S)-1,len(S)); at = lambda v: [float(np.interp(v, H, [e[i] for e in S])) for i in range(5)]
        def f(u, v): h, cx, cz, w, d = at(v); return P(cx+q(u,w), h, cz+r(u,d))
        skin(f, np.linspace(2*PI,0,n+1), fine, m)
        for e, on in ((0,cap[0]),(-1,cap[1])):
            if on: h, cx, cz, w, d = S[e]; vs = [P(cx+q(a,w),h,cz+r(a,d)) for a in np.linspace(0,2*PI,n+1)[:-1]]; quads(vs, [tuple(range(n))[::(1 if e == 0 else -1)]], m)
    J = lambda a, b, d, r, m: sphere(r*k, *P(a,b,d), m, n=8)
    turned([(0,.0),(.215,0),(.225,.008),(.22,.02),(.05,.03),(0,.03)],x,y,z,'alu',26) if k > 1.3 else turned([(0,0),(.26,0),(.26,.03),(0,.04)],x,y,z,'alu',22); rod(P(.10,.02,-.05),P(.10,.40,-.07),.012*k,'steel',7)
    # legs: ski boots with a cuff, shell and buckles, trousers that fall over them
    lift = (.0,.02,-.02,.0)[pose]
    for g_ in (-1,1):
        a0, d0 = g_*.105, .02+g_*lift*2; tube([(.02,a0,d0+.045,.052,.150),(.05,a0,d0+.045,.056,.155),(.085,a0,d0+.04,.054,.145),(.12,a0,d0+.015,.054,.10),(.17,a0,d0-.005,.058,.074),(.27,a0,d0+.005,.064,.076),(.30,a0,d0+.007,.060,.070)],'boot',12,2.6); [wire([P(a0+g_*.050,h,d0+dz),P(a0+g_*.062,h+.004,d0+dz+.02),P(a0+g_*.030,h+.008,d0+dz+w)],.008*k,'chrome',4,1) for h, dz, w in ((.09,.07,.05),(.13,.03,.05),(.20,.02,.055),(.25,.02,.055))]
        tube([(.215,a0,d0,.088,.098),(.235,a0,d0,.092,.102),(.30,a0,d0+.004,.080,.088),(.42,g_*.103,.022+g_*lift,.074,.082),(.48,g_*.103,.03+g_*lift,.080,.088),(.54,g_*.103,.024+g_*lift,.078,.086),(.68,g_*.100,.008,.092,.100),(.80,g_*.088,0,.090,.106),(.90,g_*.070,0,.080,.096)],pants,13,2.2,(0,0)); [bx for _ in ()]; wire([P(g_*(.105+.089),.24,d0),P(g_*(.103+.078),.48,.03+g_*lift),P(g_*(.10+.09),.70,.008),P(g_*.185,.86,0)],.010*k,other,4,1)
    # jacket: hem, waist, chest, shoulders; collar, zip, pockets, a yoke in a second colour
    tw = (.0,.02,-.015,.01)[pose]; body = [(.79,0,.0,.196,.138),(.805,0,.0,.206,.148),(.86,0,0,.198,.142),(1.0,tw*.4,.004,.172,.122),(1.10,tw*.7,.008,.176,.126),(1.22,tw,.010,.196,.134),(1.32,tw,.006,.204,.128),(1.385,tw,.0,.182,.108),(1.425,tw,-.004,.120,.084),(1.445,tw,-.004,.080,.074)]
    tube(body, jk, 20, 2.5, (1,1)); tube([(b[0],b[1],b[2],b[3]+.004,b[4]+.004) for b in body[5:9]], other, 20, 2.5, (0,0)); tube([(1.415,tw,-.004,.082,.080),(1.45,tw,-.002,.080,.080),(1.50,tw,.002,.074,.076),(1.505,tw,.002,.066,.068),(1.45,tw,0,.064,.066)], jk, 14, 2.1, (0,0))
    wire([P(tw*.2,.82,.140),P(tw*.5,1.0,.130),P(tw,1.22,.148),P(tw,1.36,.126),P(tw,1.46,.082)],.006*k,'black',4,1); [wire([P(q*.075,h,z_),P(q*.135,h+.055,z_-.018)],.0065*k,'black',5,1) for q in (-1,1) for h, z_ in ((.93,.124),)]; wire([P(-.10,1.20,.142),P(-.045,1.20,.150)],.006*k,'black',5,1); [wire([P(tw*.5-.182,h,.03),P(tw*.5-.13,h-.004,.098),P(tw*.5,h-.006,.134),P(tw*.5+.13,h-.004,.098),P(tw*.5+.182,h,.03)],.006*k,'black',3,1) for h in (.995,1.09)]
    # arms: a sleeve with a cuff, wrist joint, glove with fingers
    A = [((.33,1.10,.06),(.36,.92,.24)), ((.40,1.20,.14),(.33,1.42,.27)), ((.36,1.08,-.05),(.22,.92,.10)), ((.30,1.08,.0),(.32,.84,.06))][pose]; B_ = [((-.31,1.08,-.02),(-.33,.84,.05)), ((-.32,1.09,.08),(-.14,1.07,.25)), ((-.43,1.30,.05),(-.46,1.55,.10)), ((-.33,1.10,.08),(-.26,1.04,.30))][pose]
    for g_, (e, h) in ((1,A),(-1,B_)):
        sh = (g_*.172+tw,1.325,.0); E, H_ = Vector(e), Vector(h); d = (H_-E).normalized(); wr = H_-d*.03; mid = (Vector(sh)+E)/2+Vector((g_*.012,0,0)); wire([P(*sh),P(*mid),P(*(E-(E-Vector(sh)).normalized()*.03)),P(*E),P(*(E+d*.05)),P(*((E+wr)/2)),P(*(wr-d*.012))],[v*k for v in (.082,.068,.058,.060,.055,.054,.047)],jk,10,2); J(*sh,.083,jk); wire([P(*(wr-d*.045)),P(*(wr-d*.005))],.052*k,other,10,1); J(*(wr+d*.012),.034,'seam')
        up = Vector((0,1,0)) if abs(d.y) < .8 else Vector((0,0,1)); sd = d.cross(up).normalized(); nn = sd.cross(d); o = wr+d*.03; wire([P(*o),P(*(o+d*.035)),P(*(o+d*.075))],[.036*k,.043*k,.036*k],'boot',8,2)
        for i in range(4): q = o+d*.078+sd*(.029-.0193*i); ln = (.060,.070,.066,.052)[i]; wire([P(*q),P(*(q+d*ln*.5-nn*.006)),P(*(q+d*ln*.85-nn*.022))],[.0125*k,.012*k,.0095*k],'boot',5,1)
        t = o+d*.03+sd*g_*.036; wire([P(*t),P(*(t+d*.028+sd*g_*.022)),P(*(t+d*.058+sd*g_*.024))],[.015*k,.0135*k,.011*k],'boot',5,1)
    # neck and head: no face, a ridge where the brow and nose would be
    wire([P(tw,1.44,0),P(tw,1.515,.006)],.050*k,'body',10,1); wire([P(tw,1.508,.006),P(tw,1.516,.006)],.0525*k,'seam',10,1); hy = 1.60; tn = (.0,.14,-.12,.08)[pose]
    def head(u, v): # u round, v from chin to crown
        t = v*PI; r = math.sin(t)**.86; h = -math.cos(t); w = .076*r*(1+.05*h-.10*max(0,-h)); dd = .098*r; a = u; px, pz = math.cos(a)*w, math.sin(a)*dd; fr = max(0,math.sin(a))**6; pz += fr*(.012*math.exp(-((h+.08)/.20)**2)-.006*math.exp(-((h-.22)/.12)**2)+.004*math.exp(-((h+.62)/.16)**2)); ca, sa = math.cos(tn), math.sin(tn); return P(tw+px*ca+pz*sa, hy+h*.118, .012-px*sa+pz*ca)
    skin(head, np.linspace(2*PI,0,21), np.linspace(.03,1,13), 'body')
    def cap(u, v, g0=1.): p = head(u, v); q = P(tw, hy, .012); return tuple(q[i]+(p[i]-q[i])*g0 for i in range(3))
    if (pose+int(abs(z)))%3 == 0: # helmet and goggles
        skin(lambda u, v: cap(u,v,1.16), np.linspace(2*PI,0,21), np.linspace(.50,1,7), other); wire([cap(u,.50,1.15) for u in np.linspace(0,2*PI,17)],.007*k,'black',4,1); skin(lambda u, v: cap(u,v,1.17), np.linspace(PI*.84,PI*.16,11), np.linspace(.45,.62,4), 'gold'); wire([cap(u,v,1.175) for u, v in [(PI*.84,.45),(PI*.66,.435),(PI*.5,.445),(PI*.34,.435),(PI*.16,.45),(PI*.14,.54),(PI*.16,.62),(PI*.5,.64),(PI*.84,.62),(PI*.86,.54),(PI*.84,.45)]],.0085*k,'black',5,1); wire([cap(u,.54,1.175) for u in np.linspace(PI*.86,PI*2.14,13)],.010*k,'black',5,1); [wire([cap(u,.50,1.1),P(tw+q*.052,1.505,.03)],.005*k,'black',5,1) for u, q in ((0,1),(PI,-1))]
    else: # knitted hat with a turned-up edge and a bobble
        skin(lambda u, v: cap(u,v,1.09+.06*v), np.linspace(2*PI,0,27), np.linspace(.56,1,6), other); skin(lambda u, v: cap(u,.51+v*.14,1.13+.075*math.sin(PI*v)**.6+.010*abs(math.sin(u*13))), np.linspace(2*PI,0,53), np.linspace(0,1,4), jk); o_ = cap(0,1,1.22); [sphere(q_*k,o_[0]+a_*k,o_[1]+b_*k,o_[2]+c_*k,'white',n=8) for q_, a_, b_, c_ in ((.030,0,.014,0),(.018,.018,.02,.01),(.018,-.018,.018,.008),(.018,0,.034,-.012))]
    if pose in (0,3): # ski poles in the lower hand
        H_ = Vector(A[1] if pose == 3 else B_[1]); o = H_+Vector((0,-.05,.03)); rod(P(o.x,o.y+.10,o.z),P(o.x*1.15,.03,o.z+.10),.008*k,'alu',7); rod(P(o.x,o.y+.02,o.z),P(o.x,o.y+.14,o.z),.014*k,'black',8); wire([P(o.x*1.15+math.cos(a)*.035,.09,o.z+.095+math.sin(a)*.035) for a in np.linspace(0,2*PI,9)],.005*k,'black',5,1)

# ── houses: what makes openings, roofs and rooms look built. Looks only, never a collision
def ice(p, q, n, L, seed=1): # icicles hanging along an edge
    R = random.Random(seed)
    for i in range(n):
        t = (i+R.uniform(.1,.9))/n; l = L*R.uniform(.25,1)*(.5+.5*math.sin(i*1.9)**2); a = [p[k]+(q[k]-p[k])*t for k in range(3)]; rod(a, (a[0],a[1]-l,a[2]), .045*(.6+l/L*.6), 'ice', 5, .004)
def opening(s, q, others, y0, style, t=.5, seed=1): # one door or window on side s. q = (u0,u1,y0,y1[,1])
    a, b, lo, hi = q[:4]; w = b-a; win = len(q) > 4; frame = 'darkY' if style == 'lodge' else 'trimD'; clear = lambda u0, u1: u0 > .1 and u1 < s.W-.1 and all(u1 < o[0]-.15 or u0 > o[1]+.15 for o in others if o is not q)
    s.bx(a-.24,b+.24,hi+.2,hi+.3,-.02,.24,frame,.02); s.bx(a-.26,b+.26,hi+.3,hi+.40,.0,.24,'snowT',.03)
    if win:
        s.bx(a-.26,b+.26,lo-.2,lo-.1,.0,.36,frame,.02); s.bx(a-.22,b+.22,lo-.1,lo+.0,.06,.34,'snowT',.03); [s.bx(u-.07,u+.07,lo-.42,lo-.2,.0,.2,frame,.02) for u in (a+.1,b-.1)]
        for u in (a,b): s.bx(u-.05 if u == b else u, u if u == b else u+.05, lo, hi, -t*.62, -t*.38, frame, 0)
        s.bx(a,b,hi-.06,hi,-t*.62,-t*.38,frame,0); s.bx(a,b,lo,lo+.06,-t*.62,-t*.38,frame,0); m = lo+(hi-lo)*.68; s.bx(a,b,m-.03,m+.03,-t*.60,-t*.40,frame,0)
        if style == 'lodge':
            sw = min(w*.48, 1.15)
            for u0, u1 in ((a-.2-sw,a-.2),(b+.2,b+.2+sw)): # shutters: a frame, slats, a cut-out drop of paint, hinges
                if not clear(u0,u1): continue
                s.bx(u0,u1,lo-.05,hi+.1,.03,.07,'red',0); [s.bx(*e,.07,.12,'red',.015) for e in ((u0,u0+.12,lo-.05,hi+.1),(u1-.12,u1,lo-.05,hi+.1),(u0,u1,lo-.05,lo+.1),(u0,u1,hi-.05,hi+.1),(u0,u1,(lo+hi)/2-.07,(lo+hi)/2+.07))]; n = int((hi-lo)/.17); [s.bx(u0+.12,u1-.12,lo+.12+i*.17,lo+.21+i*.17,.07,.10,'red',0) for i in range(n) if abs(lo+.16+i*.17-(lo+hi)/2) > .13 and lo+.21+i*.17 < hi-.05]; [s.bx(u0+(.0 if u0 > a else sw-.3),u0+(.3 if u0 > a else sw),h-.03,h+.03,.12,.135,'iron',0) for h in (lo+.3,hi-.3)]
            for u0, d in ((a+.02,1),(b-.02,-1)): # curtains in folds
                L_ = w*.20; pts = np.linspace(0,1,13); f = lambda i, v, u0=u0, d=d, L_=L_: s.p(u0+d*L_*pts[int(i)]*(1.15-.35*math.sin(PI*min(1,(v-lo)/(hi-lo)*1.5))), v, -t-.12-.045*math.sin(pts[int(i)]*19)); skin(lambda u, v: f(u,v), range(13), np.linspace(lo-.1,hi+.05,6), 'clothR', True)
            r0, r1 = s.p(a-.3,hi+.1,-t-.12), s.p(b+.3,hi+.1,-t-.12); rod(r0, r1, .03, 'brass', 7); [sphere(.055,*e,'brass',n=7) for e in (r0,r1)]
        ice(s.p(a-.2,hi+.21,.2), s.p(b+.2,hi+.21,.2), max(3,int(w*2.2)), .34, seed)
    else:
        lw = min(w, 1.75); side = [u for u in ((b+.18,b+.18+lw),(a-.18-lw,a-.18)) if clear(*u)]
        s.bx(a,b,lo-.02,lo+.05,-t-.02,.16,'alu',.01)
        if side: # the door stands open against the wall
            u0, u1 = side[0]; m = 'darkY' if style == 'lodge' else 'busB'; s.bx(u0,u1,lo+.06,hi-.04,.05,.13,m,.02); hinge = u0 if u0 > a else u1; free = u1 if u0 > a else u0; sg = 1 if u0 > a else -1
            if style == 'lodge': n = max(3,round(lw/.3)); [s.bx(u0+lw*i/n+.012,u0+lw*(i+1)/n-.012,lo+.08,hi-.06,.13,.155,'woodY',.01) for i in range(n)]; [s.bx(min(hinge,hinge+sg*lw*.72),max(hinge,hinge+sg*lw*.72),h-.055,h+.055,.155,.175,'iron',.01) for h in (lo+.5,hi-.5)]; p, r = s.p(u0+.12,lo+.62,.17), s.p(u1-.12,hi-.62,.17); rod(p, r, .06, 'darkY', 4)
            else: s.bx(u0+.12,u1-.12,lo+1.9,hi-.35,.13,.145,'pane',0); [s.bx(*e,.13,.165,'trimD',.01) for e in ((u0+.08,u1-.08,lo+1.82,lo+1.9),(u0+.08,u1-.08,hi-.35,hi-.27),(u0+.08,u0+.16,lo+1.82,hi-.27),(u1-.16,u1-.08,lo+1.82,hi-.27))]; s.bx(u0+.1,u1-.1,lo+.12,lo+.55,.13,.145,'alu',0); s.bx(u0+.1,u1-.1,lo+1.42,lo+1.52,.13,.21,'alu',.02)
            h0, h1 = s.p(free-sg*.14,lo+1.35,.24), s.p(free-sg*.14,lo+1.75,.24); rod(h0,h1,.025,'brass' if style == 'lodge' else 'chrome',7); [rod(e, s.p(free-sg*.14,e[1],.13), .02, 'brass' if style == 'lodge' else 'chrome', 6) for e in (h0,h1)]
        c = (a+b)/2; p = s.p(c,hi+.72,.0); e = s.p(c,hi+.86,.34); wire([p, s.p(c,hi+.94,.12), e], .03, 'iron', 7, 3); o = spin([(.05,.10),(.10,.06),(.22,-.10),(.20,-.10),(.08,.03)],0,0,0,'iron',16); o.location = g(e[0],e[1]-.02,e[2]); OB.append(o); sphere(.08,e[0],e[1]-.10,e[2],'glow',n=8)
def dress(b, y0, open_, style, t=.5):
    for k, L in open_.items():
        s = Side(k, *b); L = [(q[0],q[1],y0+q[2],y0+q[3],*q[4:]) for q in L]; [opening(s, q, L, y0, style, t, int(q[0]*7+ord(k))) for q in L]
def quoins(b, y0, y1, m='stone', h=.42): # dressed stones on the corners of the lower walls, long and short by turns
    for x, sx in ((b[0],-1),(b[1],1)):
        for z, sz in ((b[2],-1),(b[3],1)):
            for i in range(int((y1-y0)/h)): L, S = (.86,.5) if i%2 else (.5,.86); y = y0+i*h; bx(*sorted((x-sx*L,x+sx*.06)),y+.015,y+h-.015,*sorted((z-sz*S,z+sz*.06)),m,.03,False)
def timber_roof(b, y, h, over=1.3): # rafters under the overhang, boards along the edges, a gutter, icicles, the snow's thick rim. Ridge along x
    x0, x1, z0, z1 = b[0]-over, b[1]+over, b[2]-over, b[3]+over; mz = (z0+z1)/2; half = (z1-z0)/2; a = math.atan2(h, half)
    for sg in (-1,1):
        at = lambda d, up=0.: (y+h-h*d+up, mz+sg*half*d) # d = 0 ridge .. 1 eaves
        for x in np.arange(b[0]-over+.2,b[1]+over,1.02): (ya, za), (yb, zb) = at(.80,-.26), at(1.0,-.26); tb((x,(ya+yb)/2,(za+zb)/2),(.16,.24,math.hypot(yb-ya,zb-za)+.1),(sg*a,0,0),'darkZ',0,False)
        ye, ze = at(1.0); bx(x0,x1,ye-.34,ye+.12,ze-.04,ze+.06*1,'darkX',.02,False); L = math.hypot(h, half)
        for e in (x0,x1):
            for d0, d1 in ((0,.5),(.5,1.02)): (ya, za), (yb, zb) = at(d0,-.02), at(d1,-.02); tb((e,(ya+yb)/2,(za+zb)/2),(.10,.52,math.hypot(yb-ya,zb-za)+.06),(sg*a,0,0),'red',.02,False)
        skin(lambda u, v, sg=sg, ye=ye, ze=ze: (u, ye-.12-.13*math.sin(PI*v), ze+sg*(.10+.13-.13*math.cos(PI*v)*1)), [x0,x1] if sg > 0 else [x1,x0], np.linspace(0,1,7)[::-1], 'alu', True); [rod((x,ye-.24,ze+sg*.2),(x,ye-.24-.5,ze-sg*(over-.25)),.07,'alu',8) or rod((x,ye-.74,ze-sg*(over-.25)),(x,.25,ze-sg*(over-.25)),.07,'alu',8) for x in (b[0]+.35,b[1]-.35)]
        ice((x0+.2,ye-.2,ze+sg*.2),(x1-.2,ye-.2,ze+sg*.2), int((x1-x0)*2.1), .75, 5+sg); R = random.Random(8+sg)
        skin(lambda u, v, ye=ye, ze=ze, sg=sg: (u, ye+.40+.24*math.sin(v*PI*1.05)+.05*math.sin(u*2.3)-.18*v, ze+sg*(-.5+.72*v+.07*math.sin(u*1.7))), np.linspace(x0+.1,x1-.1,34) if sg > 0 else np.linspace(x1-.1,x0+.1,34), np.linspace(1,0,7), 'snowT')
    bx(x0,x1,y+h-.12,y+h+.10,mz-.12,mz+.12,'darkX',.03,False)
    for e, s_ in ((x0,-1),(x1,1)): # gable: a king post with braces, a carved round
        X_ = e-s_*.35; rod((X_,y+h*.35,mz),(X_,y+h-.2,mz),.12,'darkY',4); [rod((X_,y+h*.42,mz),(X_,y+h*.72-.12,mz+q*half*.28),.09,'darkY',4) for q in (-1,1)]; rod((X_,y+h*.36,mz-half*.62),(X_,y+h*.36,mz+half*.62),.11,'darkZ',4)
def stack(x, z, y0, y1): # a chimney of field stones with a cap and snow
    R = random.Random(3); bx(x-.62,x+.62,y0,y1,z-.62,z+.62,'stoneD',.05,False); n = int((y1-y0)/.36)
    for i in range(n):
        for sx, sz in ((1,0),(-1,0),(0,1),(0,-1)):
            for k in range(2): u = -.32+k*.62+R.uniform(-.08,.08)+(i%2)*.06; bx(x+sx*.64-(.05 if sx else .26)+(u if sz else 0),x+sx*.64+(.05 if sx else .26)+(u if sz else 0),y0+i*.36+.03,y0+i*.36+.33,z+sz*.64-(.05 if sz else .26)+(u if sx else 0),z+sz*.64+(.05 if sz else .26)+(u if sx else 0),R.choice(('stone','stoneD','rock')),.04,False)
    bx(x-.8,x+.8,y1,y1+.16,z-.8,z+.8,'stone',.04,False); [bx(x+a-.07,x+a+.07,y1+.16,y1+.62,z+c-.07,z+c+.07,'stoneD',.02,False) for a in (-.6,.6) for c in (-.6,.6)]; bx(x-.86,x+.86,y1+.62,y1+.74,z-.86,z+.86,'stone',.04,False); bx(x-.8,x+.8,y1+.74,y1+1.0,z-.8,z+.8,'snowT',.10,False)
def picture(s, u, y, w, h, d, seed=0): # a framed print on the inside of a wall: peaks, a moon, our own
    s.bx(u-w/2,u+w/2,y,y+h,-d-.05,-d,'darkX',.015); s.bx(u-w/2+.07,u+w/2-.07,y+.07,y+h-.07,-d-.06,-d-.05,('cream','navy','teal')[seed%3],0); P = lambda a, b, e=.066: s.p(u-w/2+.09+(w-.18)*a, y+.09+(h-.18)*b, -d-e)
    for i, (l, m, r, t, c) in enumerate(((.0,.3,.62,.62,'busB'),(.35,.7,1.,.78,'groom' if seed%2 else 'jacketB'),(.0,.5,1.,.30,'white'))): quads([P(l,0,.066+i*.004),P(r,0,.066+i*.004),P(m,t,.066+i*.004)], [(0,1,2),(2,1,0)], c)
def rug(x0, x1, z0, z1, y, m='red', m2='cream'): bx(x0,x1,y,y+.03,z0,z1,m,0,False); [bx(x0+e,x1-e,y+.03,y+.035,z0+e,z1-e,c,0,False) for e, c in ((.16,m2),(.26,m))]; [bx(x0+(x1-x0)*(i+.5)/5-.28,x0+(x1-x0)*(i+.5)/5+.28,y+.035,y+.04,(z0+z1)/2-.28,(z0+z1)/2+.28,m2,0,False) for i in range(5)]; [bx(x0+.05+i*.12,x0+.08+i*.12,y,y+.015,z+q*.09-.09,z+q*.09+.09,m2,0,False) for i in range(int((x1-x0)/.12)) for z, q in ((z0,-1),(z1,1))]
def mug(x, y, z, m='white'): turned([(0,0),(.055,0),(.06,.13),(.05,.13),(.047,.02),(0,.02)],x,y,z,m,12); wire([(x+.055,y+.10,z),(x+.095,y+.09,z),(x+.09,y+.045,z),(x+.055,y+.03,z)],.010,m,5,2)
def lodge_in(F1, F2): # own coordinates of the lodge, as in snow.py
    b = (-29,-13,-11,7); I = {k: Side(k, *b) for k in 'nsew'}
    rug(-22.6,-15.2,-1.6,1.0,.045); rug(-23.6,-20.2,-3.0,.6,F1+.105,'busB'); [picture(I['s'],u,2.1,1.3,1.0,.5,i) for i, u in enumerate((6.6,8.4))]; picture(I['n'],8.6,2.0,1.7,1.2,.5,1); picture(I['s'],10.6,F1+1.6,1.6,1.1,.5,2); picture(I['n'],10.8,F1+1.6,1.3,1.0,.5,0)
    # the bar: rail, taps, till, glasses hanging, stools stay out of the way
    rod((-27.5,.32,-2.82),(-22.5,.32,-2.82),.04,'brass',8); [rod((x,.32,-2.98),(x,.32,-2.82),.025,'brass',6) for x in (-27.2,-25,-22.8)]; [bx(-27.5+i*.84,-26.78+i*.84,.42,1.5,-3.0,-2.96,'woodY',.02,False) for i in range(6)]; bx(-25.7,-24.7,1.8,1.86,-3.9,-3.3,'alu',.02,False)
    for i in range(3): X_ = -25.5+i*.3; rod((X_,1.86,-3.6),(X_,2.32,-3.6),.035,'chrome',9); rod((X_,2.24,-3.6),(X_,2.18,-3.44),.022,'chrome',7); rod((X_,2.32,-3.6),(X_,2.6,-3.56),.03,('red','busB','jacketA')[i],7,.045)
    bx(-23.6,-22.9,1.8,2.12,-3.9,-3.3,'black',.05,False); tb((-23.25,2.24,-3.72),(.6,.34,.06),(-.4,0,0),'black',.02,False); [mug(-27.2+i*.34,1.8,-3.3+.1*(i%2),('white','red','busB')[i%3]) for i in range(4)]; rod((-27.4,3.6,-3.6),(-22.6,3.6,-3.6),.03,'brass',7); [rod((x,3.6,-3.6),(x,F1-.3,-3.6),.02,'brass',5) for x in (-27.2,-25,-22.8)]
    for i in range(11): turned([(.055,0),(.05,.01),(.01,.02),(.01,.12),(.05,.16),(.058,.26),(.052,.26),(.044,.17),(0,.13)][::-1],-27.1+i*.42,3.30,-3.6,'pane',9)
    # the fire: surround, grate, tools, logs, skis crossed above
    [bx(-27.22,-27.12,.1+i*.36,.42+i*.36,z_-.16,z_+.16,'stone',.03,False) for i in range(6) for z_ in (-1.25,.45)]; [rod((-26.95,.22+(i%2)*.16,-.95+i*.2),(-26.75,.24+(i%2)*.14,-.6+i*.12),.08,'bark',8) for i in range(5)]; [rod((-26.88,.18,z_),(-26.88,.75,z_),.022,'iron',6) for z_ in np.arange(-.95,.2,.16)]; [mug(-26.95,2.35,z_,'plum') for z_ in (-1.4,-1.1)]; sphere(.13,-26.95,2.48,.6,'brass',(1,1,.5),10)
    for a in (.62,-.62): tb((-27.08,3.35,-.4),(.05,2.5,.14),(a,0,0),'red' if a > 0 else 'teal',.0,False)
    bx(-28.4,-27.3,.04,.12,1.0,2.4,'darkX',.02,False)
    # on the tables
    for x, z, k in ((-20.4,-4.6,0),(-16.4,-3.4,1)): [mug(x+math.cos(q)*.75,1.5,z+math.sin(q)*.75,m) for q, m in ((.4,'white'),(2.7,'red'))]; turned([(0,0),(.10,0),(.12,.04),(.03,.06),(.03,.16),(0,.16)],x,1.5,z,'brass',12); rod((x,1.64,z),(x,1.86,z),.028,'cream',8); sphere(.03,x,1.90,z,'burn',(1,1.7,1),6); tb((x+.35,1.505,z-.5),(.5,.012,.36),(0,.5+k,0),'cream',0,False)
    # upstairs: blankets, ladders, the soldiers' map table with a radio
    for z in (-6.4,.8,4.6):
        [bx(-26.4,-24.8,F1+y+.40,F1+y+.47,z+.04,z+1.56,m,.03,False) for y, m in ((.5,'red'),(2.3,'busB'))]; [rod((-24.5,F1+.12,z+q),(-24.5,F1+3.3,z+q),.035,'woodY',6) for q in (.15,.6)]; [rod((-24.5,F1+.5+i*.42,z+.15),(-24.5,F1+.5+i*.42,z+.6),.028,'woodZ',6) for i in range(6)]; wire([(-28.3,F1+3.4,z),(-28.3,F1+3.4,z+1.6)],.05,'darkZ',6,1)
    tb((-18.2,F1+1.515,2.2),(2.1,.012,1.25),(0,.08,0),'cream',0,False); [tb((-18.2+a,F1+1.525,2.2+c),(l,.012,.04),(0,r,0),m,0,False) for a, c, l, r, m in ((-.3,.1,1.2,.5,'red'),(.3,-.2,.9,-.7,'navy'),(.1,.3,.7,.1,'groom'))]; bx(-19.4,-18.9,F1+1.5,F1+1.95,2.5,2.9,'olive',.04,False); rod((-19.3,F1+1.95,2.7),(-19.36,F1+3.1,2.7),.014,'black',5); [rod((-19.3+i*.13,F1+1.95,2.52),(-19.3+i*.13,F1+2.0,2.52),.03,'black',8) for i in range(3)]; mug(-17.2,F1+1.5,1.7,'olive')
    [bx(b[0]+.5,b[1]-.5,y,y+.22,*z_,'darkX',.02,False) for y, z_ in ((.04,(b[2]+.5,b[2]+.56)),(.04,(b[3]-.56,b[3]-.5))) if False]
def shop_in(F1, F2): # own coordinates of the shop
    b = (13,29,-4,16); I = {k: Side(k, *b) for k in 'nsew'}
    # the workshop: a board of tools over the bench, a vice with a ski, wax, tins, ducts under the ceiling
    n = I['n']; a, e = 8.8, 13.6
    bx(15.0,20.4,2.0,3.9,-3.5,-3.44,'woodX',.01,False); R = random.Random(6)
    for i in range(9): x = 15.4+i*.58; k = i%4; rod((x,2.5,-3.38),(x,3.2,-3.38),.030,'darkY' if k < 2 else 'red',6); (tb((x,3.3,-3.38),(.34,.12,.08),(0,0,0),'iron',.02,False) if k == 0 else tb((x,3.36,-3.38),(.10,.36,.03),(0,0,.1),'alu',.01,False) if k == 1 else rod((x,3.2,-3.38),(x,3.62,-3.38),.014,'chrome',6) if k == 2 else wire([(x-.08,3.55,-3.38),(x-.07,3.25,-3.38),(x+.07,3.25,-3.38),(x+.08,3.55,-3.38)],.022,'chrome',6,2))
    [bx(x-.16,x+.16,1.5,1.86,-1.7,-1.36,'busB',.03,False) or rod((x,1.7,-1.36),(x,1.7,-1.05),.03,'chrome',8) or rod((x-.16,1.7,-1.08),(x+.16,1.7,-1.08),.016,'chrome',6) for x in (16.0,19.4)]; tb((17.7,1.96,-1.55),(4.4,.05,.15),(0,0,0),'jacketB',0,False); [turned([(0,0),(.09,0),(.09,.2),(0,.2)],17.0+i*.24,1.5,-2.35,('red','jacketA','teal','white')[i],12) for i in range(4)]; bx(19.7,20.3,1.5,1.62,-2.3,-1.9,'alu',.02,False)
    [rod((x0,4.35,z),(x1,4.35,z),.26,'alu',14) for x0, x1, z in ((13.6,28.4,1.2),)]; [bx(x-.03,x+.03,4.05,4.65,.9,1.5,'alu',.0,False) for x in np.arange(15,28.4,2.2)]; rod((20.5,4.35,1.2),(20.5,4.35,14.8),.20,'alu',12); [bx(20.3,20.7,4.08,4.18,z-.3,z+.3,'black',0,False) for z in (4,8,12)]
    for i in range(3): # boots on the shelves
        for q in (-1,1): X_ = 24.5+i*1.25; tb((X_+q*.15,3.32+.0,-2.7),(.20,.18,.50),(0,0,0),('white','black','red')[i],.05,False); tb((X_+q*.15,3.56,-2.82),(.19,.46,.26),(-.12,0,0),('white','black','red')[i],.05,False)
    # the showroom: rails of jackets, folded jumpers, a till, a mirror, prints
    rug(17.0,22.2,5.6,8.6,F1+.105,'busB'); picture(I['s'],2.4,F1+1.5,1.5,1.2,.5,1); picture(I['e'],12.0,F1+1.6,1.7,1.2,.5,2); picture(I['e'],3.6,F1+1.6,1.6,1.2,.5,0)
    for z in (3.0,9.4):
        for i in range(4):
            for j in range(3): bx(23.7+i*.98,24.45+i*.98,F1+1.4+j*.11,F1+1.5+j*.11,z+.25,z+.95,('red','busB','jacketA','cream','jacketB','plum')[(i*2+j)%6],.03,False)
        [bx(23.5+i*1.02,24.4+i*1.02,F1+.25,F1+1.25,z-.02,z+.02,'darkY',.02,False) for i in range(4)]
    bx(27.0,27.8,F1+1.7,F1+2.05,13.0,13.7,'black',.05,False); tb((27.15,F1+2.25,13.35),(.06,.40,.62),(0,0,.35),'black',.02,False); [bx(26.74,26.8,F1+.25,F1+1.55,12.3+i*.58,12.78+i*.58,'woodY',.02,False) for i in range(5)]; bx(28.38,28.44,F1+.5,F1+3.4,2.2,3.6,'alu',0,False); [bx(28.32,28.5,*y_,*z_,'darkY',.02,False) for y_, z_ in (((F1+.4,F1+3.5),(2.1,2.2)),((F1+.4,F1+3.5),(3.6,3.7)),((F1+.4,F1+.5),(2.1,3.7)),((F1+3.4,F1+3.5),(2.1,3.7)))]
def shop_out(F1, F2): # the front to the street: a striped awning, a lit sign with a ski and a peak, pipes, a roller-shutter box, roof bits
    w = Side('w',13,29,-4,16); n = 10; a, b = 6.6, 12.2; P = lambda u, v: w.p(a+(b-a)*u, 4.75-.62*v-.05*math.sin(PI*v), .12+1.5*v)
    for i in range(n): skin(lambda u, v, i=i: P((i+u)/n, v), [0,1], np.linspace(0,1,6), 'red' if i%2 else 'white', True); skin(lambda u, v, i=i: (lambda p: (p[0],p[1]-.26*v*(1 if v < .9 else 1-.18*math.sin(PI*u)),p[2]))(P((i+u)/n, 1)), [0,.25,.5,.75,1], [0,.5,1], 'red' if i%2 else 'white', True)
    [rod(w.p(u,4.1,.1),w.p(u,4.14,1.6),.03,'iron',6) for u in (a+.05,b-.05)]; skin(lambda u, v: (lambda p: (p[0],p[1]+.05+.10*math.sin(PI*u)**.4,p[2]))(P(u,.05+v*.75)), np.linspace(.02,.98,14), np.linspace(0,1,5), 'snowT', True)
    w.bx(5.4,12.8,F1-.02,F1+.62,.0,.22,'trimD',.04) if False else None; w.bx(1.2,4.8,3.95,4.5,.0,.42,'alu',.05); [w.bx(1.2,4.8,4.0+i*.12,4.04+i*.12,.42,.435,'trimD',0) for i in range(4)]
    for k in 'wsen':
        s = Side(k,13,29,-4,16); s.bx(0,s.W,0,.5,-.02,.07,'stoneD',.02) if k != 'w' else None; s.bx(-.06,s.W+.06,F1-.12,F1+.16,-.02,.12,'trimD',.03); [s.bx(u-.09,u+.09,F1+.16,F2,-.02,.09,'trimD',.02) for u in (.09,s.W-.09)]; rod(s.p(.45,F2+.3,.18),s.p(.45,.2,.18),.075,'alu',9); [s.bx(.33,.57,y-.03,y+.03,.05,.27,'iron',0) for y in (1.4,3.6,6.2,8.6)]; ice(s.p(.3,F2-.1,.66),s.p(s.W-.3,F2-.1,.66),int(s.W*1.5),.6,ord(k))
    [rod((x,F2+.5,z),(x,F2+1.7,z),.16,'alu',12) or turned([(0,.34),(.30,.12),(.30,.06),(0,.06)],x,F2+1.7,z,'alu',14) for x, z in ((15.4,-1.6),(26.6,13.6),(21.4,6.6))]; rod((27.6,F2+.5,-2.4),(27.6,F2+3.8,-2.4),.05,'iron',7); [rod((27.6-.9+.12*i,F2+2.4+i*.42,-2.4),(27.6+.9-.12*i,F2+2.4+i*.42,-2.4),.022,'alu',5) for i in range(4)]
