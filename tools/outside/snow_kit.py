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
    w, L = 2.2, 7.6; W = [(-4.9,-1),(4.6,-1),(-4.9,1),(4.6,1)]; doors = {-1: (-1.2,1.2), 1: (-5.4,-3.0)}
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
            bx(x+s*(w-.02)-.05,x+s*(w-.02)+.05,2.2,2.32,z+a,z+b,'chrome',.02,False); skin(lambda u, v, s=s: (x+s*(prof(v)+.012),v,z+u), np.linspace(a,b,2) if s < 0 else np.linspace(b,a,2), [1.72,1.9], 'jacketA'); bx(x+s*(w-.12)-.03,x+s*(w-.12)+.03,.95,2.24,z+a,z+b,'busW',0,False)
        for q, k in W:
            if k != s: continue
            wire([(x+s*(w+.05),1.0+math.sin(a)*1.13,z+q+math.cos(a)*1.13) for a in np.linspace(0,PI,13)],.055,'rub',6,2); wheel(x+s*(w-.32),.95,z+q,s)
        n = [q for q in np.arange(-L+.35,L,1.82)]; n = [q for q in n if not d[0]+.02 < q < d[1]-.02]+[d[0],d[1]]
        for q in sorted(n): rod((x+s*(w-.06),2.25,z+q),(x+s*(w-.17),3.95,z+q),.075,'busW',8)
        for a, b in zip(sorted(n), sorted(n)[1:]):
            if a >= d[0]-.01 and b <= d[1]+.01 or b-a < .5: continue
            wire([(x+s*(w-.08),2.40,z+a+.14),(x+s*(w-.08),2.40,z+b-.14),(x+s*(w-.15),3.76,z+b-.14),(x+s*(w-.15),3.76,z+a+.14),(x+s*(w-.08),2.40,z+a+.14)],.035,'rub',5,1)
        e = z+sum(d)/2; bx(x+s*(w+.5)-.5,x+s*(w+.5)+.5,.33,.45,e-1.1,e+1.1,'steel',.03,False); [rod((x+s*(w+.12),.1,e+k),(x+s*(w+.9),.38,e+k),.05,'iron',6) for k in (-.9,.9)]; [rod((x+s*(w-.25),.95,e+k*1.05),(x+s*(w-.25),3.8,e+k*1.05),.045,'jacketA',8) for k in (-1,1)]
        for k in (-1,1): tb((x+s*(w-.18),2.4,z+(d[0] if k < 0 else d[1])+k*.38),(.07,2.7,.72),(0,0,s*.05),'busW',.03,False)
    # roof: one curved sheet with ribs, snow lying on it
    def roof(u, v): a = PI*(v); e = 1-max(0,(abs(u)-(L-.55))/.55)**2*.5; return (x-math.cos(a)*(w-.12)*(.94+.06*e), 3.9+math.sin(a)**.62*.62*e, z+u)
    U = np.concatenate([np.linspace(-L+.02,-L+.55,5),np.linspace(-L+1.2,L-1.2,12),np.linspace(L-.55,L-.02,5)]); V = np.linspace(0,1,17); skin(roof, U[::-1], V, 'busW'); skin(lambda u, v: (x-math.cos(PI*v)*(w-.2), 3.86+math.sin(PI*v)*.42, z+u), U, np.linspace(0,1,9), 'busW')
    R = random.Random(4); skin(lambda u, v: (x-1.62+v*3.24+math.sin(u*2.1)*.07, 4.38+(math.sin(PI*v)**.5*.33+.12)*(1 if abs(u) < L-.8 else .2)+math.sin(u*1.7+v*5)*.03, z+u), np.linspace(L-.45,-L+.45,30), np.linspace(0,1,10), 'snowT')
    for s in (-1,1): wire([(x+s*1.5,4.42,z-5.6),(x+s*1.5,4.98,z-5.4),(x+s*1.5,4.98,z+5.0),(x+s*1.5,4.42,z+5.2)],.05,'steel',7,3)
    for q in (-4.6,-1.4,1.8,4.6): rod((x-1.5,4.98,z+q),(x+1.5,4.98,z+q),.045,'steel',7)
    for i in range(9): o = -1.25+i*.29; tb((x+o,5.07,z-1.4+R.uniform(-.5,.5)),(.11,.05,3.9),(0,R.uniform(-.02,.02),0),('red','jacketB','jacketA','navy','white')[i%5],.0,False)
    for q in (-3.4,.6): rod((x-1.5,5.13,z+q),(x+1.5,5.13,z+q),.035,'black',6)
    # ends
    for e in (-1,1):
        def end(u, v, e=e): b = .55; k = min(1,(w-abs(u))/b); return (x+u, v, z+e*(L-.32+.32*math.sin(PI/2*k**.7)))
        us = [-w,-w+.04,-w+.12,-w+.28,-w+.55,-1.2,-.6,0,.6,1.2,w-.55,w-.28,w-.12,w-.04,w]; skin(end, us[::(1 if e > 0 else -1)], [.42,.8,1.2,1.6,2.0,2.3], 'busB'); bx(x-w+.14,x+w-.14,.95,2.28,z+e*(L-.2)-.03,z+e*(L-.2)+.03,'busW',0,False)
        for s in (-1,1): rod((x+s*(w-.12),2.28,z+e*(L-.16)),(x+s*(w-.28),3.96,z+e*(L-.34)),.10,'busW',9); lamp(x+s*1.55,1.45,z+e*(L+.0),(0,e),.27 if e > 0 else .17,'lampW' if e > 0 else 'lampR'); lamp(x+s*1.02,1.38,z+e*(L+.0),(0,e),.13,'lampO')
        wire([(x-w-.02,.72,z+e*(L-.35)),(x-w+.25,.72,z+e*(L+.12)),(x+w-.25,.72,z+e*(L+.12)),(x+w+.02,.72,z+e*(L-.35))],.15,'chrome',9,5); [bx(x-1.0,x+1.0,1.72+i*.11,1.77+i*.11,z+e*(L+.01)-.02,z+e*(L+.01)+.02,'chrome' if e > 0 else 'black',0,False) for i in range(4)]; bx(x-1.45,x+1.45,3.9,4.36,z+e*(L-.42)-.1,z+e*(L-.42)+.1,'black',.06,False)
    for i, h in enumerate((.0,.14,.28,.42,.56)): bx(x-1.2+i*.52,x-.92+i*.52,4.04,4.2,z+L-.31,z+L-.29,'jacketA',0,False) # the blind: five plain marks
    for s in (-1,1): wire([(x+s*(w-.1),3.5,z+L-.2),(x+s*(w+.35),3.55,z+L+.25),(x+s*(w+.4),3.2,z+L+.3)],.035,'black',6,4); bx(x+s*(w+.4)-.16,x+s*(w+.4)+.16,2.6,3.2,z+L+.26,z+L+.36,'black',.05,False)
    [tb((x+s*.75,2.42,z+L+.02),(1.1,.04,.03),(0,0,s*.12),'black',0,False) for s in (-1,1)]
    # inside
    bx(x-w+.12,x+w-.12,.86,.95,z-L+.2,z+L-.2,'rub',0,False); [bx(x-.45+i*.18,x-.41+i*.18,.95,.965,z-L+.6,z+L-1.8,'steel',0,False) for i in range(6)]; [seat(x+s*1.32,z+q,1.25,.95) for s, Q in ((1,(-6.2,-1.6,.2,2.0,3.8)),(-1,(-5.6,-3.6,2.6,4.4))) for q in Q]; [rod((x+s*.55,.95,z+q),(x+s*.55,4.1,z+q),.04,'jacketA',8) for s, q in ((1,-2.4),(-1,-1.7),(1,2.9),(-1,3.5))]; [rod((x+s*.6,3.85,z-L+.8),(x+s*.6,3.85,z+L-2.2),.035,'chrome',7) for s in (-1,1)]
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
    for i in range(46): X_, Y_, k = at(i/46,.05); tb((X_,Y_,z),(.10,.13,2*h+.08),(0,0,-k),'steel',.0,False)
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
    bx(x-.8,x+1.55,3.86,3.97,z-1.6,z+1.6,'groom',.04,False); skin(lambda u, v: (x-.7+u*2.0, 4.04+math.sin(PI*v)**.6*.18*math.sin(PI*u)**.4, z-1.35+v*2.7), np.linspace(1,0,9), np.linspace(0,1,9), 'snowT'); sphere(.13,x-.3,4.25,z,'lampO',(1,1.1,1),12); rod((x-.4,4.0,z+1.2),(x-.5,5.6,z+1.25),.018,'black',5)
    seat(x+.1,z,.9,1.75,1,'black'); [rod((x+.8,2.0,z+e*.35),(x+.95,2.75,z+e*.35),.03,'black',6) or sphere(.07,x+.95,2.8,z+e*.35,'red',n=8) for e in (-1,1)]; bx(x+1.55,x+1.95,2.0,2.6,z-.7,z+.7,'black',.08,False,2)
    # blade
    skin(lambda u, v: (x+4.25-.42*math.sin(PI*(.12+.76*v))+.12*abs(u)**3, .12+v*1.62, z+u*3.05), np.linspace(1,-1,17), np.linspace(0,1,9), 'groom'); skin(lambda u, v: (x+4.15-.42*math.sin(PI*(.12+.76*v))+.12*abs(u)**3, .12+v*1.62, z+u*3.05), np.linspace(-1,1,17), np.linspace(0,1,9), 'groom'); bx(x+4.02,x+4.24,.04,.18,z-3.05,z+3.05,'steel',.03,False); rod((x+4.15,1.75,z-3.05),(x+4.15,1.75,z+3.05),.06,'groom',8); [tb((x+3.72,.9,z+q),(.12,1.4,.08),(0,0,0),'groom',.02,False) for q in np.arange(-2.7,2.8,.9)]
    for e in (-1,1): wire([(x+2.4,1.1,z+e*1.0),(x+3.1,.72,z+e*1.0),(x+3.75,.72,z+e*1.05)],.13,'groom',8,3); rod((x+2.6,1.65,z+e*.6),(x+3.3,1.35,z+e*.7),.11,'black',10); rod((x+3.3,1.35,z+e*.7),(x+3.78,1.18,z+e*.75),.06,'chrome',10)
    # tiller
    rod((x-3.95,.42,z-2.6),(x-3.95,.42,z+2.6),.26,'iron',14); [tb((x-3.95+math.cos(i*2.4)*.3,.42+math.sin(i*2.4)*.3,z-2.45+i*.17),(.16,.07,.05),(0,0,-i*2.4),'steel',0,False) for i in range(30)]; skin(lambda u, v: (x-3.95+math.cos(PI*(.15+.8*v))*.46, .45+math.sin(PI*(.15+.8*v))*.46, z+u*2.7), [1,-1], np.linspace(0,1,9), 'groom', True); [wire([(x-3.4,1.3,z+e*.8),(x-3.8,1.2,z+e*.8),(x-3.95,.9,z+e*.8)],.08,'iron',8,3) for e in (-1,1)]
def cabin(x, z): # the cable cabin: rounded corners, leaning glass, sliding doors half open, ski baskets, hanger with its grip
    [bx(x-3.2,x+3.2,0,.4,z+s*1.4-.25,z+s*1.4+.25,'logX',.05,False) for s in (-1,1)]; [bx(x+a-.2,x+a+.2,.0,.2,z-2.2,z+2.2,'logZ',.03,False) for a in (-2.2,2.2)]; hw, hd, r = 3.0, 2.1, .55; bx(x-hw,x+hw,.40,.56,z-hd,z+hd,'iron',.05,False); [bx(x-2.8+i*.4,x-2.52+i*.4,.56,.62,z-1.95,z+1.95,'steel',.0,False) for i in range(15)]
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
        rod((x-2.2,3.52,z+s*(hd+.09)),(x+2.2,3.52,z+s*(hd+.09)),.05,'steel',7); bx(x-.95,x+.95,.42,.52,z+s*(hd+.2)-.22,z+s*(hd+.2)+.22,'steel',.02,False)
        for q in (-1,1): # ski baskets on the ends
            pass
    for e in (-1,1):
        X_ = x+e*(hw+.22); wire([(X_,.95,z-1.3),(X_,.95,z+1.3)],.035,'steel',6,1); wire([(X_,1.75,z-1.3),(X_,1.75,z+1.3)],.035,'steel',6,1); [wire([(x+e*hw,1.75,z+q),(X_,1.75,z+q),(X_,.9,z+q),(x+e*hw,.9,z+q)],.028,'steel',5,1) for q in np.linspace(-1.3,1.3,7)]; [tb((X_-e*.09,2.0+i*.05,z-.85+i*.42),(.05,2.5,.10),(.03*(i-2),0,0),('jacketB','red','jacketA','navy','white')[i],0,False) for i in range(5 if e > 0 else 3)]
    skin(lambda u, v: (lambda p: (x+p[0]*(1.03*v), 3.62+.34*math.sqrt(max(0,1-v**3.2)), z+p[1]*(1.03*v)))(ring(u%1)), T[::-1], [1,.97,.9,.78,.55,.25,.02][::-1], 'cabin', True); skin(lambda u, v: (lambda p: (x+p[0]*.9*v, 3.94+.2*(1-v**3)+.02*math.sin(u*40), z+p[1]*.9*v))(ring(u%1)), np.linspace(1,0,49), [.02,.4,.7,.9,1], 'snowT')
    for s in (-1,1): rod((x+s*.9,3.9,z),(x+s*.16,5.6,z+.12),.09,'iron',9); rod((x+s*.9,3.9,z),(x+s*.9,3.9,z+.02),.2,'steel',10)
    rod((x,5.5,z+.12),(x,6.3,z+.2),.13,'iron',10); bx(x-1.3,x+1.3,6.2,6.42,z+.05,z+.35,'iron',.05,False); [turned_x(x+a,6.62,z+.2,e,.26) for a in (-1.0,-.35,.35,1.0) for e in (-1,1)]; [rod((x+s*2.3,3.1,z-1.7),(x+s*2.3,3.1,z+1.7),.035,'chrome',7) for s in (-1,1)]; [bx(x+s*2.55-.28,x+s*2.55+.28,1.0,1.12,z-1.5,z+1.5,'woodZ',.03,False) for s in (-1,1)]
