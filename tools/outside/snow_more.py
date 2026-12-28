# Snowline, the small things that make a place look used: stitched sandbags, a real tool wall, drums, pallets, cans, cables. All our own designs.
import math, random, numpy as np; import world, nature; from world import *; from geo import Geo; from nature import sheet, fbm
def hull(P, m, wrap=True, flat_=0.): # a closed skin that always looks outwards, whichever way its points run
    P = np.asarray(P,float); c = P.reshape(-1,3).mean(0); a, b, d = P[:-1,:-1], P[:-1,1:], P[1:,:-1]; n = np.cross(b-a, d-a); s = (n*(a-c)).sum(); return sheet(P if s > 0 else P[::-1], m, None, wrap, flat_)
def bag(x, y, z, yaw, seed, L=1.0, W=.60, H=.37, m='sack', nu=11, nv=12): # filled sand sack: flat below, pinched and sewn at both ends, creased, sagging between its neighbours
    seed = seed%9973; R = np.random.default_rng(seed); u = np.concatenate([[-1.07,-1.0,-.93],np.linspace(-.80,.80,nu-4),[.93,1.0,1.07]])[:,None]; a = np.linspace(0,2*PI,nv,False)[None]; e = np.clip(1-np.clip(abs(u),0,1)**3.4,0,1)**.5; ear = np.clip((abs(u)-.90)/.1,0,1); w = W/2*(e*(1-ear)+ear*.62); h = H/2*(e*(1-ear)+ear*.10)
    ca, sa = np.cos(a), np.sin(a); X = u*L/2+0*a; Z = np.sign(ca)*abs(ca)**.82*w; Y = np.sign(sa)*abs(sa)**.80*h; Y = np.where(Y < 0, Y*.72, Y); q = fbm(X*3.1+seed,Y*3+seed*.7,Z*3.1,111,3)-.5; fold = np.sin(X*17+q*9+seed)*np.exp(-((abs(u)-.72)/.22)**2); k = 1+q*.30*(1-ear)+fold*.035; Y = Y*k+(R.random()-.5)*.02-.05*H*u*u; Z = Z*(1+q*.16); Y = Y+(.02*np.sin(u*2.6+seed))
    c, s = math.cos(yaw), math.sin(yaw); return hull(np.stack([x+X*c+Z*s, y+Y, z-X*s+Z*c],-1), m)
def bags(x, z, n, ax='x', rows=3, y=0.): # a wall of them, laid like bricks
    R = random.Random(int(x*7+z*13)); t = 0 if ax == 'x' else PI/2
    for r in range(rows):
        for i in range(n-(r%2)): u = (i+.5*(r%2)-(n-1)/2)*.92+R.uniform(-.03,.03); d = R.uniform(-.05,.05); bag(x+(u if ax == 'x' else d), y+.155+r*.305+R.uniform(-.012,.012), z+(d if ax == 'x' else u), t+R.uniform(-.09,.09)+(PI if R.random() < .5 else 0), int(x*31+z*17)+r*50+i, R.uniform(.98,1.08), R.uniform(.58,.68))
    if n > 4: bag(x+(n*.46+.42 if ax == 'x' else .1), y+.15, z+(.12 if ax == 'x' else n*.46+.42), t+.7, int(x)+900) # one has slid off
    w = n*.46; solid(*((x-w,x+w,y,y+rows*.35,z-.3,z+.3) if ax == 'x' else (x-.3,x+.3,y,y+rows*.35,z-w,z+w)))
def plate(pts, at, m, t=.03): # a flat outline with thickness; at(u, v, d) -> point, d towards the eye. pts counter-clockwise for the eye
    n = len(pts); f = [at(u,v,t) for u, v in pts]; b = [at(u,v,0) for u, v in pts]; quads(f, [tuple(range(n))], m); quads(f+b, [(i,n+i,n+(i+1)%n,(i+1)%n) for i in range(n)], m)
def arc(cx, cy, r, a0, a1, n): return [(cx+math.cos(a0+(a1-a0)*i/n)*r, cy+math.sin(a0+(a1-a0)*i/n)*r) for i in range(n+1)]
def tool(kind, at, k=1.): # hangs with its top at 0,0; at as above
    A = lambda u, v, d: at(u*k, v*k, d*k)
    if kind == 'hammer': wire([A(0,-.06,.05),A(0,-.30,.05),A(.004,-.55,.05),A(0,-.72,.05)],[.020*k,.017*k,.024*k,.026*k],'woodY',8,3); plate([(-.03,-.09),(.03,-.09),(.05,-.07),(.13,-.075),(.13,-.005),(.05,-.01),(-.03,.0),(-.10,-.02),(-.18,-.085),(-.115,-.055)],lambda u,v,d: A(u,v,d+.022),'iron',.055*k/k)
    if kind == 'wrench': plate(arc(0,-.66,.055,-PI*1.38,PI*.38,12)+[(.022,-.55),(.024,-.15)]+[(.075,-.10),(.085,-.03),(.055,.02),(.030,-.055),(-.028,-.062),(-.052,.0),(-.085,-.055),(-.07,-.115),(-.024,-.15),(-.022,-.55)],A,'chrome',.022)
    if kind == 'saw': plate([(-.02,-.95),(.012,-.95),(.19,-.26),(-.02,-.24)],A,'alu',.010); plate([(-.05,-.27),(.22,-.27),(.235,-.10),(.17,-.0),(.02,.0),(-.07,-.10)],A,'woodY',.040); plate([(.03,-.19),(.14,-.19),(.15,-.09),(.05,-.07)],lambda u,v,d: A(u,v,d+.036),'black',.008)
    if kind == 'driver': wire([A(0,-.02,.04),A(0,-.05,.04),A(0,-.13,.04),A(0,-.22,.04),A(0,-.26,.04)],[.022*k,.036*k,.030*k,.036*k,.020*k],'red',8,2); rod(A(0,-.25,.04),A(0,-.60,.04),.011*k,'chrome',7)
    if kind == 'pliers': [wire([A(s*.075,-.52,.03),A(s*.080,-.38,.03),A(s*.050,-.22,.03),A(-s*.012,-.13,.03)],[.020*k,.021*k,.019*k,.016*k],'blue',7,3) for s in (-1,1)]; plate([(-.045,-.14),(-.035,-.19),(.035,-.19),(.045,-.14),(.030,-.06),(.014,.02),(-.014,.02),(-.030,-.06)],lambda u,v,d: A(u,v,d+.012),'iron',.040)
    if kind == 'level': plate([(-.045,-.95),(.045,-.95),(.045,0),(-.045,0)],A,'groom',.035); [plate([(-.028,y),(.028,y),(.028,y+.09),(-.028,y+.09)],lambda u,v,d: A(u,v,d+.034),'glow' if False else 'jacketB',.006) for y in (-.18,-.52,-.86)]
    if kind == 'clamp': rod(A(0,-.80,.04),A(0,0,.04),.013*k,'steel',6); [plate([(-.02,y),(.20,y+.01),(.20,y+.055),(-.02,y+.06)],lambda u,v,d: A(u,v,d+.018),'iron',.044) for y in (-.09,-.52)]; rod(A(.17,-.78,.04),A(.17,-.42,.04),.012*k,'chrome',6); wire([A(.17,-.80,.04),A(.17,-.70,.04)],.026*k,'woodY',8,1)
    if kind == 'cable': [wire([A(math.sin(t)*(.16+.012*j),-.20-math.cos(t)*(.19+.010*j),.02+.018*j) for t in np.linspace(0,2*PI,17)],.014*k,'jacketA' if j%2 else 'black',5,1) for j in range(4)]
def toolwall(x0, x1, y0, y1, z): # a painted board with a grid of holes, two shelves of tins, and tools on hooks; seen from +z
    bx(x0,x1,y0,y1,z-.05,z,'dado',.0,False); [bx(*q,'steel',.0,False) for q in ((x0-.04,x1+.04,y1,y1+.05,z-.06,z+.03),(x0-.04,x1+.04,y0-.05,y0,z-.06,z+.03),(x0-.05,x0,y0,y1,z-.06,z+.03),(x1,x1+.05,y0,y1,z-.06,z+.03))]
    xs = np.arange(x0+.12,x1-.06,.16); ys = np.arange(y0+.10,y1-.04,.16); r = .012; quads([(x+a,y+b,z+.003) for x in xs for y in ys for a, b in ((-r,-r),(r,-r),(r,r),(-r,r))], [(i*4,i*4+1,i*4+2,i*4+3) for i in range(len(xs)*len(ys))], 'black')
    L = ('hammer','saw','wrench','wrench','driver','driver','pliers','level','clamp','cable','wrench','hammer','driver','pliers','saw'); R = random.Random(12); x = x0+.32
    for i, t in enumerate(L):
        w = dict(saw=.42,cable=.46,clamp=.40,hammer=.40,level=.28).get(t,.27)
        if x+w*.5 > x1-.1: break
        k = {2:1.25,3:1.0,10:.8}.get(i,1.15); top = y1-.22-R.uniform(0,.05); lean = R.uniform(-.03,.03); X_ = x+w*.4; tool(t, lambda u, v, d, X_=X_, top=top, lean=lean: (X_+u-v*lean,top+v,z+.02+d), k); rod((X_,top-.02,z),(X_,top-.02,z+.09),.008,'chrome',5); x += w+.08
def cabinet(x0, x1, y1, z0, z1): # steel workbench: drawers with grips, a thick worn top
    bx(x0+.05,x1-.05,.12,y1-.12,z0,z1-.06,'dado',.02,False); bx(x0+.1,x1-.1,0,.12,z0+.05,z1-.14,'black',0,False); bx(x0-.04,x1+.04,y1-.12,y1,z0-.02,z1+.03,'woodX',.02,False); n = max(2,round((x1-x0)/1.1)); R = random.Random(int(x0*9))
    for i in range(n):
        a = x0+.09+(x1-x0-.18)*i/n; b = x0+.09+(x1-x0-.18)*(i+1)/n; k = (.30,.30,.62) if i%2 else (.24,.24,.24,.50); s = (y1-.12-.16)/sum(k); y = y1-.14
        for h in k: h *= s; out = .05 if R.random() < .15 else 0; bx(a+.012,b-.012,y-h+.02,y,z1-.07,z1-.03+out,'busB' if i%2 else 'dado',.008,False); rod((a+.16,y-.09,z1+.005+out),(b-.16,y-.09,z1+.005+out),.014,'chrome',6); bx(a+.05,a+.13,y-.13,y-.06,z1-.03+out,z1-.022+out,'cream',0,False); y -= h
def vise(x, y, z, m='busB'): # a bench vice, jaws open towards +z
    turned([(0,0),(.17,0),(.17,.05),(.10,.09),(.09,.16),(0,.16)],x,y,z,m,16); tb((x,y+.23,z),(.17,.17,.36),(0,0,0),m,.03,False); tb((x,y+.33,z+.14),(.34,.12,.07),(0,0,0),m,.015,False); tb((x,y+.31,z+.30),(.34,.16,.07),(0,0,0),m,.02,False); [bx(x-.15,x+.15,y+.31,y+.40,z+q-.012,z+q+.012,'chrome',.0,False) for q in (.185,.255)]; rod((x,y+.20,z+.1),(x,y+.20,z+.48),.026,'chrome',8); rod((x-.16,y+.20,z+.46),(x+.16,y+.20,z+.46),.012,'chrome',6); [sphere(.02,x+s*.16,y+.20,z+.46,'chrome',n=6) for s in (-1,1)]
def toolbox(x, y, z, yaw=0., m='red'): # a folded steel box with a tube handle and two latches
    c, s = math.cos(yaw), math.sin(yaw); P = lambda a, b, d: (x+a*c+d*s,y+b,z-a*s+d*c); B = lambda p, q, mm, e=.01: tb(P(*p),q,(0,yaw,0),mm,e,False); B((0,.13,0),(.62,.26,.30),m,.02); tb(P(0,.30,0),(.64,.09,.32),(0,yaw,0),m,.035,False); B((0,.262,0),(.645,.012,.325),'black',0); wire([P(-.17,.34,0),P(-.16,.42,0),P(.16,.42,0),P(.17,.34,0)],.016,'black',6,2); [B((q,.24,.158),(.05,.10,.02),'chrome',.004) for q in (-.2,.2)]
def drum(x, z, m='busB', y=0., lay=None, sol=True): # an oil drum: two rolled ribs, a lid with a rim and bungs
    R_, H = .43, 1.30; pr = [(0,.03),(.36,.03),(.37,0),(R_+.012,0),(R_+.012,.03),(R_,.05),(R_,.40),(R_+.022,.425),(R_+.022,.445),(R_,.47),(R_,.83),(R_+.022,.855),(R_+.022,.875),(R_,.90),(R_,H-.05),(R_+.012,H-.03),(R_+.012,H),(.395,H),(.385,H-.035),(0,H-.035)]; n = len(OB)
    if lay is None: turned(pr,x,y,z,m,26); [turned([(0,.03),(.045,.03),(.05,0)],x+a,y+H-.035,z+b,'chrome',10) for a, b in ((.24,.06),(-.22,-.10))]; sol and solid(x-.42,x+.42,y,y+H,z-.42,z+.42)
    else: o = spin(pr,0,0,0,m,26); o.data.transform(Matrix.Rotation(PI/2,4,'X')); o.data.transform(Matrix.Rotation(lay,4,'Z')); o.location = g(x,y+R_,z); OB.append(o); c, s = math.cos(lay), math.sin(lay); sol and solid(x-.6,x+.6,y,y+.86,z-.6,z+.6)
def pallet(x, z, yaw=0., y=0., n=1): # rough boards on three beams, stacked
    R = random.Random(int(x*3+z)); T = lambda p, s, r=0.: tb((x+p[0]*math.cos(yaw)+p[2]*math.sin(yaw), y+p[1], z-p[0]*math.sin(yaw)+p[2]*math.cos(yaw)), s, (0,yaw+r,0), 'greyX', .006, False)
    for k in range(n): h = k*.215; j = R.uniform(-.04,.04); [T((j,h+.105,q),(1.75,.14,.13)) for q in (-.52,0,.52)]; [T((-.80+i*.266+j,h+.193,0),(.17+R.uniform(-.02,.02),.03,1.18),R.uniform(-.015,.015)) for i in range(7)]; [T((q+j,h+.018,0),(.15,.03,1.18)) for q in (-.78,0,.78)]
    e = .95 if abs(math.sin(yaw*2)) < .3 else 1.0; w, d = (.88,.60) if abs(math.cos(yaw)) > .7 else (.60,.88); solid(x-w,x+w,y,y+.215*n,z-d,z+d)
def can(x, z, y=0., yaw=0., m='olive'): # a fuel can: pressed cross, three handles, a spout
    c, s = math.cos(yaw), math.sin(yaw); P = lambda a, b, d: (x+a*c+d*s,y+b,z-a*s+d*c); B = lambda p, q, r=(0,0,0), e=.03: tb(P(*p),q,(r[0],yaw,r[2]),m,e,False); B((0,.30,0),(.50,.60,.23),(0,0,0),.05); [wire([P(-.17,.10,q*.118),P(0,.30,q*.122),P(.17,.50,q*.118)],.012,m,5,1) or wire([P(.17,.10,q*.118),P(0,.30,q*.122),P(-.17,.50,q*.118)],.012,m,5,1) for q in (-1,1)]; [wire([P(-.16,.59,q),P(-.13,.67,q),P(.05,.67,q),P(.08,.59,q)],.016,m,6,2) for q in (-.07,0,.07)]; rod(P(.18,.57,0),P(.22,.66,0),.045,'steel',9)
def tyres(x, z, n=3, y=0.):
    R = random.Random(int(x+z*3)); [turned([(.30,.05),(.33,.0),(.50,.0),(.565,.04),(.575,.10),(.565,.20),(.50,.245),(.33,.245),(.30,.19),(.36,.12),(.30,.05)],x+R.uniform(-.05,.05),y+i*.245,z+R.uniform(-.05,.05),'rub',24) for i in range(n)]; solid(x-.5,x+.5,y,y+.245*n,z-.5,z+.5)
def spool(x, z, yaw=0.): # a cable reel of boards, standing on its side
    c, s = math.cos(yaw), math.sin(yaw); [rod((x+c*(q-.05),.72,z-s*(q-.05)),(x+c*(q+.05),.72,z-s*(q+.05)),.72,'greyY',26) for q in (-.42,.42)]; rod((x-c*.4,.72,z+s*.4),(x+c*.4,.72,z-s*.4),.46,'black',22); [rod((x+c*q,.72,z-s*q),(x+c*(q+.05),.72,z-s*(q+.05)),.485,'black',22) for q in np.arange(-.36,.34,.075)]; [rod((x+c*q,.72,z-s*q),(x+c*q*1.06,.72,z-s*q*1.06),.10,'iron',12) for q in (-.47,.47)]; w, d = (.5,.66) if abs(c) > .7 else (.66,.5); solid(x-w,x+w,0,1.42,z-d,z+d)
def shovel(p, q, m='jacketB'): # a snow shovel leaning: p = blade on the ground, q = grip
    P, Q = Vector(p), Vector(q); d = (Q-P).normalized(); rod(tuple(P+d*.45),q,.020,'woodY',7); s = d.cross(Vector((0,1,0))).normalized(); n = s.cross(d); nature.sheet(np.array([[tuple(P+d*v+s*(u*.27)+n*(.05*u*u+.04*math.cos(v*5))) for u in np.linspace(-1,1,7)] for v in (0,.12,.25,.38,.5)]), m); nature.sheet(np.array([[tuple(P+d*v+s*(u*.27)+n*(.05*u*u+.04*math.cos(v*5)-.012)) for u in np.linspace(1,-1,7)] for v in (0,.12,.25,.38,.5)]), m); wire([tuple(Q-s*.09),tuple(Q+s*.09)],.022,m,7,1)
def cone(x, z, y=0.): turned([(0,.03),(.27,.03),(.27,0),(0,0)],x,y,z,'black',4); turned([(.20,.03),(.045,.88),(.03,.90),(0,.90)],x,y,z,'groom',18); [turned([(.206-(h)*.176,h),(.206-(h+.13)*.176,h+.13)],x,y,z,'white',18) for h in (.32,.58)]
def pipes(s, us, y0, y1, r=.03, m='alu', d=.04): # a bundle of conduits up a wall with clips and a box; d = out of the wall
    for i, u in enumerate(us): rod(s.p(u,y0,d+r),s.p(u,y1,d+r),r,m,8); [s.bx(u-r-.03,u+r+.03,y-.02,y+.02,d-.02,d+r*2+.01,'steel',0) for y in np.arange(y0+.5,y1,1.15)]
def switchbox(s, u, y, d=0., w=.5, h=.7): # a grey fuse box: door, lock, warning plate, lamps
    s.bx(u-w/2,u+w/2,y,y+h,d,d+.16,'alu',.015); s.bx(u-w/2+.03,u+w/2-.03,y+.03,y+h-.03,d+.16,d+.175,'alu',.006); s.bx(u+w/2-.09,u+w/2-.05,y+h*.45,y+h*.6,d+.175,d+.20,'black',0); s.bx(u-.09,u+.09,y+h*.66,y+h*.84,d+.175,d+.18,'liney',0)
def exting(x, y, z, dx=0, dz=1): turned([(0,0),(.10,0),(.105,.03),(.105,.46),(.07,.55),(.03,.58),(0,.58)],x,y,z,'red',16); tb((x,y+.62,z),(.06,.09,.06),(0,0,0),'black',.01,False); tb((x+dx*.06,y+.66,z+dz*.06),(.035,.03,.18) if dz else (.18,.03,.035),(0,0,0),'black',.005,False); wire([(x+.03,y+.60,z),(x+.12,y+.56,z),(x+.125,y+.30,z)],.012,'black',6,3); bx(x-.08,x+.08,y+.18,y+.34,z+dz*.104-.004,z+dz*.104+.004,'cream',0,False) if dz else None
def workshop(F1): # own coordinates of the shop: the room below
    b = (13,29,-4,16); I = {k: Side(k, *b) for k in 'nsew'}; t = .5
    toolwall(15.0,20.4,1.98,3.95,-3.46); cabinet(15,20.6,1.5,-3.05,-1.3); [vise(x,1.5,-1.66,'busB' if x < 17 else 'iron') for x in (16.0,19.4)]; [tb((17.7+q,2.0+.0,-1.42),(4.3,.035,.10),(0,0,0),m,.01,False) for q, m in ((0,'jacketB'),)]
    toolbox(18.2,1.5,-2.45,.2); toolbox(16.8,1.5,-2.62,-.1,'dado'); [turned([(0,0),(.085,0),(.09,.01),(.09,.20),(.085,.21),(0,.205)],17.3+i*.21,1.5,-2.75+(i%2)*.06,m,14) for i, m in enumerate(('jacketA','teal','white'))]; [turned([(0,0),(.05,0),(.05,.18),(.02,.23),(.02,.27),(0,.27)],19.9+i*.13,1.5,-2.7,m,10) for i, m in enumerate(('white','groom','busB','white'))]; wire([(16.4,1.52,-1.9),(16.9,1.52,-1.75),(17.4,1.52,-1.95),(17.9,1.52,-1.8)],.014,'black',5,4)
    bx(14.4,18.6,.045,.075,-1.15,.25,'rub',.0,False); [rod((14.45+i*.26,.078,-1.1),(14.45+i*.26,.078,.2),.012,'rub',4) for i in range(16)]
    w = I['e']; pipes(w,(7.0,7.14,7.28),.2,F1-.6,.03,'alu',-t-.10+.0); switchbox(w,7.14,1.7,-t-.18,.62,.8); exting(28.30,1.1,13.2,0,1)
    drum(27.8,15.0,'busB'); drum(26.9,15.05,'groom'); can(26.0,15.1,0,.3); can(25.5,15.2,0,-.2,'red'); tyres(27.85,3.9,3); shovel((14.0,.05,14.9),(13.72,1.9,15.4)); shovel((14.7,.05,15.0),(14.55,1.9,15.4),'groom')
def outside(F1, PY): # round the houses
    drum(33.4,-9.2,'busB'); drum(34.3,-8.9,'groom'); pallet(-34.6,14.4,.08,0,5); pallet(38.6,-15.6,PI/2-.06,0,4); spool(-35.4,17.0,.3); [can(*q) for q in ((-20.6,20.0,0,.4),(-20.1,19.7,0,-.2),(20.3,27.9,0,.2),(56.4,16.4,0,1.2))]; tyres(57.0,2.2,4); tyres(46.2,13.9,2); drum(46.2,2.2,'busB')
    [cone(*q) for q in ((3.0,16.6),(10.2,17.0),(2.6,25.4),(-11.6,2.4))]; shovel((-10.4,.2,33.0),(-10.9,1.95,32.6)); shovel((-20.9,.05,-9.2),(-20.6,1.9,-9.0),'groom')
