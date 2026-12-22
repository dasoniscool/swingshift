# The garden: a cottage with a patio, a lawn laid out for a picnic, a pond with a bridge, a greenhouse, a shed, a treehouse, a vegetable patch and a white picket fence round it all.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world; from world import *
materials(BASE); X, Z = 38, 31; world.FLOOR = .04; R0 = random.Random(8)
# ── ground: lawn with a hole for the pond
PX, PZ, PA, PB = 20., 14., 7.2, 5.4; HX0, HX1, HZ0, HZ1 = 12., 28., 8., 20.
GH = (13,25,-28,-18); SH = (-35,-26,-29,-21); BEDS = [(-33,-30.4,13,20),(-29,-26.4,13,20),(-25,-22.4,13,20),(-33,-22.4,22.4,25)]
flat(-44, 44, -37, 37, 0, 'grass', cut=[(HX0,HX1,HZ0,HZ1)]); flat(-150, 150, -130, 130, 0, 'grassF', cut=[(-44,44,-37,37)])
n = 72; ring = []
for i in range(n):
    a = i*2*PI/n; c, s = math.cos(a), math.sin(a); k = min((HX1-PX)/abs(c) if abs(c) > 1e-6 else 1e9, (HZ1-PZ)/abs(s) if abs(s) > 1e-6 else 1e9); ring += [(PX+c*PA,0,PZ+s*PB),(PX+c*k,0,PZ+s*k),(PX+c*(PA-1.1),-.5,PZ+s*(PB-1.1)),(PX,-.55,PZ)]
quads(ring,[(4*i,4*((i+1)%n),4*((i+1)%n)+1,4*i+1) for i in range(n)],'grass'); quads(ring,[(4*i+2,4*((i+1)%n)+2,4*((i+1)%n),4*i) for i in range(n)]+[(4*i+3,4*((i+1)%n)+2,4*i+2) for i in range(n)],'dirt')
quads([(PX,-.13,PZ)]+[(PX+math.cos(i*2*PI/n)*(PA-.15),-.13,PZ+math.sin(i*2*PI/n)*(PB-.15)) for i in range(n)],[(0,(i+1)%n+1,i+1) for i in range(n)],'water')
W0, W1 = X+14, Z+14
for q in ((-W0,HX0,-W1,W1),(HX1,W0,-W1,W1),(HX0,HX1,-W1,HZ0),(HX0,HX1,HZ1,W1)): SOL.append(dict(b=[q[0],q[1],-2,0,q[2],q[3]]))
SOL.append(dict(b=[HX0,HX1,-2,-.5,HZ0,HZ1]))
for i in range(12): # the bank follows the round edge
    z0 = HZ0+i; m = abs(z0+.5-PZ)/PB; w = PA*math.sqrt(max(0,1-m*m)); SOL.append(dict(b=[HX0,PX-w,-2,0,z0,z0+1])); SOL.append(dict(b=[PX+w,HX1,-2,0,z0,z0+1]))
for i in range(46): # stones round the pond
    a = i*2*PI/46+R0.uniform(-.03,.03); r = R0.uniform(.26,.46)
    if abs(math.cos(a)) < .22: continue
    o = ball(r,(0,0,0),'stone' if i%3 else 'stoneD',(R0.uniform(1.0,1.5),R0.uniform(.8,1.2),.62),10); o.transform(Matrix.Rotation(R0.random()*3,4,'Z')); o.location = g(PX+math.cos(a)*(PA+.15),.04,PZ+math.sin(a)*(PB+.15)); OB.append(o)
for x, z, r in ((16.2,12.4,.62),(17.1,13.0,.45),(23.6,15.6,.66),(24.4,14.6,.48),(22.4,16.8,.4),(15.6,15.6,.5)): # lily pads
    a = R0.random()*6; quads([(x,-.10,z)]+[(x+math.cos(a+i*.33)*r,-.10,z+math.sin(a+i*.33)*r) for i in range(18)],[(0,i+2,i+1) for i in range(17)],'lily')
    if r > .55: [quads([(x+math.cos(b)*.05,-.05,z+math.sin(b)*.05),(x+math.cos(b-.35)*.2,.06,z+math.sin(b-.35)*.2),(x+math.cos(b)*.34,.14,z+math.sin(b)*.34),(x+math.cos(b+.35)*.2,.06,z+math.sin(b+.35)*.2)],[(0,1,2,3),(3,2,1,0)],'petP') for b in [k*PI/4 for k in range(8)]]; sphere(.09,x,.02,z,'petY',n=8)
for i in range(26): a = 2.2+R0.random()*1.5; r = 1-R0.random()*.10; x, z = PX+math.cos(a)*PA*r, PZ+math.sin(a)*PB*r; h = R0.uniform(1.0,2.0); rod((x,-.3,z),(x+R0.uniform(-.15,.15),h,z+R0.uniform(-.15,.15)),.03,'stem',5,.015); i%3 == 0 and rod((x,h-.05,z),(x,h+.36,z),.07,'darkY',7)
def bridge(x, z0, z1): # arched, across the pond
    k = 14; P = [(z0+(z1-z0)*i/k, .06+1.05*math.sin(PI*i/k)) for i in range(k+1)]
    for (a, y0), (b, y1) in zip(P, P[1:]): t = math.atan2(y1-y0,b-a); L = math.hypot(b-a,y1-y0); tb((x,(y0+y1)/2+.03,(a+b)/2),(2.7,.14,L+.02),(-t,0,0),'woodX',.0); [tb((x+q*1.3,(y0+y1)/2-.10,(a+b)/2),(.16,.34,L+.05),(-t,0,0),'darkZ',0,False) for q in (-1,1)]; [tb((x+q*1.3,(y0+y1)/2+1.45,(a+b)/2),(.13,.12,L+.05),(-t,0,0),'whiteZ',0,False) for q in (-1,1)]; [solid(x+q*1.3-.07,x+q*1.3+.07,min(y0,y1),max(y0,y1)+1.5,a,b) for q in (-1,1)]
    [bx(x+q*1.3-.07,x+q*1.3+.07,y-.1,y+1.45+(.16 if i%7 == 0 else 0),z-.07,z+.07,'whiteY',.02,False) for i, (z, y) in enumerate(P) for q in (-1,1) if i%2 == 0 or i == 7]
bridge(20,7.6,20.4)
# ── paths
def slabs(pts, w=2.1, seed=1): # stepping stones along a line
    R = random.Random(seed); L = []; acc = 0
    for (x0,z0), (x1,z1) in zip(pts, pts[1:]):
        d = math.hypot(x1-x0,z1-z0); k = max(1,round(d/1.25))
        for i in range(k): t = (i+.5)/k; x, z = x0+(x1-x0)*t, z0+(z1-z0)*t; a = math.atan2(z1-z0,x1-x0)+R.uniform(-.12,.12); o = rbox((1.02+R.uniform(-.1,.1),.09,w*R.uniform(.78,.95)),'stone',.04); o.transform(Matrix.Rotation(-a,4,'Z')); o.location = g(x,.02,z); OB.append(o); MOWN.append([round(x,2),round(z,2),1.0])
MOWN = []; slabs([(-3,-14.6),(-3,-8),(0,-4)],2.1,1); slabs([(0,-4),(9,-1),(17,3),(20,6.6)],1.8,2); slabs([(-3,-8),(-12,-5),(-20,-6),(-27,-18.4)],1.8,3); slabs([(9,-1),(16,-9),(19,-17)],1.8,4); slabs([(-12,-5),(-17,6),(-20.6,12)],1.7,5); slabs([(20,21),(12,25),(2,25.6)],1.7,6)
# ── the cottage
HO = (-17,9,-41,-23); hs = Side('s',*HO)
def front(s):
    H = [(13.2,15.2,.42,3.9,None)]; door(s,14.2,1.98,3.42,'teal',-.32,'trimW',.42); [s.bx(13.2-.4,15.2+.4,0,.42-j*.21,j*.5,1.1+j*.5,'stone',.04,True) for j in range(2)]; s.bx(12.6,15.8,4.3,4.5,0,1.7,'woodX',.03); [s.rod((u,3.4,.1),(u,4.3,1.4),.07,'darkY') for u in (12.8,15.6)]
    for u, w in ((3.4,2.6),(9.2,2.2),(19.4,2.2),(23.4,2.0)): H.append((u-w/2,u+w/2,1.35,3.75,'pane')); window(s,u,1.35,w,2.4,'trimW',2); s.bx(u-w/2-.1,u+w/2+.1,.98,1.3,.02,.56,'woodX',.03); p = s.p(u,1.3,.3); flowers(p[0]-w/2+.1,p[0]+w/2-.1,p[2]-.18,p[2]+.18,int(w*7),('petR','petP','petW'),1.3,.34)
    s.bx(0,s.W,0,.5,0,.12,'stoneD',.03); return H
def flowers(x0, x1, z0, z1, n, cols, y=0., h=.6, big=1., seed=None): # flowers with round faces
    R = random.Random(int(x0*31+z0*17+n) if seed is None else seed); V, F, U = [], [], []; pal = list(cols)+['petY','stem']
    for i in range(n):
        x, z = R.uniform(x0,x1), R.uniform(z0,z1); H = h*R.uniform(.7,1.25); lx, lz = R.uniform(-.1,.1), R.uniform(-.1,.1); k = len(V); w = .018; V += [(x-w,y,z),(x+w,y,z),(x+lx,y+H,z+lz)]; F += [(k,k+1,k+2),(k+2,k+1,k)]; U += [len(pal)-1]*2; q = R.uniform(.11,.17)*big; m = R.randrange(len(cols)); a0 = R.random()*6; tx, tz = R.uniform(-.5,.5), R.uniform(.0,.6); c = (x+lx,y+H,z+lz)
        P = lambda a, r, e: (c[0]+math.cos(a)*r, c[1]+e-math.cos(a)*r*tx-math.sin(a)*r*tz, c[2]+math.sin(a)*r)
        for j in range(6): a = a0+j*PI/3; k = len(V); V += [P(a,.02,.0),P(a-.42,q*.8,.02),P(a,q,.035),P(a+.42,q*.8,.02)]; F += [(k,k+3,k+2,k+1),(k,k+1,k+2,k+3)]; U += [m,m]
        k = len(V); V += [P(a0+j*PI/3,q*.34,.045) for j in range(6)]; F.append(tuple(range(k+5,k-1,-1))); U.append(len(pal)-2)
        k = len(V); b = R.random()*6; V += [(x,y,z),(x+math.cos(b)*.14,y+H*.35,z+math.sin(b)*.14),(x+math.cos(b+.35)*.2,y+H*.62,z+math.sin(b+.35)*.2),(x+math.cos(b+.7)*.1,y+H*.32,z+math.sin(b+.7)*.1)]; F += [(k,k+1,k+2,k+3),(k+3,k+2,k+1,k)]; U += [len(pal)-1]*2
    quads(V,F,pal,U)
def gable(x0, x1, z0, z1, y, h, m, wallm, over=.7, ax='x', th=.22): # ridge along x or z
    if ax == 'z': f = lambda a, yy, b: (b,yy,a); x0, x1, z0, z1 = z0, z1, x0, x1
    else: f = lambda a, yy, b: (a,yy,b)
    c = (z0+z1)/2; k = h/(c-z0); X0, X1 = x0-over, x1+over; lo = y-over*k; V = [f(X0,lo,z0-over),f(X1,lo,z0-over),f(X1,y+h,c),f(X0,y+h,c),f(X1,lo,z1+over),f(X0,lo,z1+over)]; V += [(a,b-th,d) for a, b, d in V]; F = [(0,3,2,1),(3,5,4,2),(6,7,8,9),(9,8,10,11),(0,1,7,6),(5,11,10,4),(0,6,9,3),(3,9,11,5),(1,2,8,7),(2,4,10,8)]; F = F if ax == 'x' else [t[::-1] for t in F]; quads(V,F[:2],m); quads(V,F[2:],'whiteX')
    for e, xx in ((-1,x0),(1,x1)): t = [f(xx,y-.3,z0),f(xx,y-.3,z1),f(xx,y+h-.1,c)]; fc = (0,1,2) if e < 0 else (2,1,0); quads(t,[fc if ax == 'x' else fc[::-1]],wallm)
building(*HO,6.6,'plC','trimW',((1.35,2.4,1.7),),'sew',2,{'s':front},3.2,'stoneD',.01,.1,3,False,'roof'); gable(-17,9,-41,-23,6.6,6.0,'roofT','plC'); [bx(a,a+2.0,8,14.0,-34,-32,'brickR',.03) for a in (-13.4,)]; [bx(a-.1,a+2.1,14.0,14.3,-34.1,-31.9,'stone',.03) for a in (-13.4,)]; [turned([(0,0),(.35,0),(.32,.9),(.38,.95),(.26,.95),(.24,.3),(0,.3)],x,14.3,-33,'brickO',14) for x in (-12.9,-11.9)]
for x in (-10.6,2.2): # dormers
    d = Side('s',x-1.5,x+1.5,-28,-24.2); wall(d,6.9,9.4,'plC',[(.55,2.45,7.3,9.0,'pane')]); window(d,1.5,7.3,1.9,1.7,'trimW',3); [quads([(x+e*1.5,6.6,-24.2),(x+e*1.5,6.6,-29),(x+e*1.5,9.4,-29),(x+e*1.5,9.4,-24.2)],[(0,1,2,3)] if e > 0 else [(3,2,1,0)],'plC') for e in (-1,1)]; gable(x-1.5,x+1.5,-30,-24.2,9.4,1.3,'roofT','plC',.35,'z',.16)
ivy(hs,16.2,18.0,.1,6.2,4,150); ivy(hs,.2,1.9,.1,6.4,5,170); ivy(hs,24.6,25.9,.1,6.0,6,130)
hedge(-38.6,-17.4,0,2.6,-32.2,-31.0,1,3) if False else None
# patio with a pergola
flat(-17,9,-23,-14.6,.03,'paveG'); [bx(a,b,0,.10,c,d,'stoneD',.03,False) for a, b, c, d in ((-17,-4.2,-14.75,-14.4),(-1.8,9,-14.75,-14.4),(-17.2,-16.9,-23,-14.4),(8.9,9.2,-23,-14.4))]
for x in (-16,-10.6,-5.2): [(bx(x-.14,x+.14,0,4.3,z-.14,z+.14,'whiteY',.03), bx(x-.28,x+.28,0,.5,z-.28,z+.28,'stone',.04,False)) for z in (-21.6,-15.6)]
[bx(-16.8,-4.4,4.3,4.56,z-.1,z+.1,'whiteX',.02,False) for z in (-21.6,-15.6)]; [bx(-16.5+i*.92,-16.36+i*.92,4.56,4.78,-22.4,-14.8,'whiteZ',.01,False) for i in range(13)]
foliage([(-15.6+i*1.35,4.95+(i%3)*.12,-20.6+((i*7)%5)*1.15,1.0+(i%2)*.18) for i in range(9)],420,.62,1,21,.42,.70); foliage([(-16,3.4,-15.4,.62),(-16,2.2,-15.45,.5),(-16,1.1,-15.5,.46),(-5.2,3.5,-15.4,.6),(-5.2,2.4,-15.5,.44)],130,.42,3,22,1.,.6)
for i in range(9): sphere(.11,-15.6+i*1.28,4.05-.16*math.sin(PI*(i%3)/2),-18.4,'bulb',n=8)
wire([(-16.2,4.35,-18.4)]+[(-15.6+i*1.28,4.16-.16*math.sin(PI*(i%3)/2),-18.4) for i in range(9)]+[(-4.8,4.35,-18.4)],.02,'black',5,1); [LAMPS.append((x,3.9,-18.4,60)) for x in (-13,-8)]
fix('gardenchair',-13.2,.03,-19.6,.5,.95); fix('gardenchair',-7.6,.03,-19.4,-.5,.95); fix('cafeTable',-10.4,.03,-19.2,0,.95); fix('gardenchair',-10.4,.03,-17.2,PI,.8); fix('grill',5.4,.03,-20.6,PI-.3,.95); fix('teapot',4.2,.03,-16,0,0); fix('topiary',-4.8,.03,-22.2,0,.95); fix('topiary',-.2,.03,-22.2,0,.95); fix('bushpot',7.8,.03,-15.4,0,.9); fix('lantern',-16.4,.03,-14.0,0,.8); fix('cat',-15.4,.03,-22.4,.6,.85); fix('deckchair',3.6,.03,-17.4,.3,.9); fix('deckchairBlue',6.0,.03,-17.0,-.2,.9); fix('watermelon',0,0,0,0,0); surf('patio',.03,-16,8,-21.8,-15)
# ── greenhouse: brick foot, white bars, glass
x0, x1, z0, z1 = GH; flat(x0,x1,z0,z1,.03,'gravel'); H = 4.3; RI = 6.4; GD = (18,20.4)
def pane(a, b, c, d): quads([a,b,c,d],[(0,1,2,3)],'pane',glass=True)
for s_, op in ((Side('s',*GH),[(5,7.4)]),(Side('n',*GH),[]),(Side('e',*GH),[]),(Side('w',*GH),[(6.6,9.0)])):
    cuts = [0]+[v for q in op for v in q]+[s_.W]; parts = [(cuts[i],cuts[i+1]) for i in range(0,len(cuts),2)]
    for a, b in parts: s_.bx(a,b,0,1.0,-.3,0,'brickR',.02,True); s_.bx(a-.04,b+.04,1.0,1.12,-.36,.06,'stone',.02); s_.quad(a,b,1.12,H,-.15,'pane',glass=True); s_.solid(a,b,1.1,H,-.22,-.08); n = max(1,round((b-a)/1.25)); [s_.bx(a+(b-a)*i/n-.05,a+(b-a)*i/n+.05,1.1,H,-.21,-.09,'whiteY',0) for i in range(n+1)]; s_.bx(a,b,2.6,2.68,-.2,-.1,'whiteX',0)
    s_.bx(0,s_.W,H-.05,H+.12,-.25,-.02,'whiteX',.02)
    for a, b in op: s_.bx(a,b,3.4,3.55,-.24,-.06,'whiteX',.02); s_.quad(a,b,3.55,H,-.15,'pane',glass=True); s_.solid(a,b,3.4,H,-.22,-.08); [s_.bx(q-.08,q+.08,0,H,-.26,-.04,'whiteY',.02,True) for q in (a,b)]; s_.bx(b-.02,b+.08,.05,3.35,-.1,2.1,'whiteY',.02); s_.solid(b-.04,b+.1,0,3.4,-.1,2.1)
zc = (z0+z1)/2; pane((x0,H,z1),(x1,H,z1),(x1,RI,zc),(x0,RI,zc)); pane((x1,H,z0),(x0,H,z0),(x0,RI,zc),(x1,RI,zc)); [quads([(x,H,z0),(x,H,z1),(x,RI,zc)],[(0,1,2)] if x == x0 else [(2,1,0)],'pane',glass=True) for x in (x0,x1)]
for i in range(9): x = x0+(x1-x0)*i/8; [rod((x,H,z),(x,RI,zc),.05,'white',6) for z in (z0,z1)]
rod((x0,RI,zc),(x1,RI,zc),.08,'white',8); [solid(x0,x1,H+(RI-H)*i/3,H+(RI-H)*(i+1)/3,z0+(zc-z0)*i/3,z1-(zc-z0)*i/3) for i in range(3)]
def bench(x0, x1, z0, z1, y=1.35, m='woodX', nm=None): bx(x0,x1,y-.1,y,z0,z1,m,.02); solid(x0,x1,y-.1,y,z0,z1); [bx(a,a+.12,0,y-.1,b,b+.12,'darkY',0,False) for a in (x0+.05,x1-.17) for b in (z0+.05,z1-.17)]; bx(x0+.1,x1-.1,.42,.5,z0+.1,z1-.1,m,0); surf(nm,y,x0+.1,x1-.1,z0+.1,z1-.1,2.6); surf(nm+'U',.5,x0+.2,x1-.2,z0+.15,z1-.15,.8)
bench(13.8,24.2,-27.4,-26.0,1.35,'woodX','potN'); bench(22.9,24.3,-25.2,-19.6,1.35,'woodZ','potE'); bench(16,20.8,-23.8,-22.4,1.35,'woodX','potM'); surf('shedG',.03,14,22.4,-21.4,-18.8,3); foliage([(14.4,3.6,-26.9,.5),(15.6,3.9,-27,.55),(17,3.6,-27.1,.5),(18.4,3.9,-27,.5)],90,.4,1,31,.7,.5)
# ── shed
world.FLOOR = .05; room(*SH,4.4,'mintY','woodY','greyX',dict(s=[(3.2,5.6,.05,3.4)],e=[(2.6,5.0,1.4,3.1,'trimW')]),'woodX',.24); [solid(SH[0],SH[1],4.4+i*.75,5.15+i*.75,SH[2]+i*1.25,SH[3]-i*1.25) for i in range(3)]; gable(*SH,4.4,2.5,'roofS','mintY',.55); se, ss = Side('e',*SH), Side('s',*SH); [ss.bx(a,b,.05,3.55,-.02,.09,'whiteY',.02) for a, b in ((3.05,3.2),(5.6,5.75))]; ss.bx(3.0,5.8,3.4,3.6,-.02,.1,'whiteX',.02); ss.bx(5.7,5.82,.08,3.36,0,2.3,'mintY',.02); ss.solid(5.68,5.84,0,3.4,0,2.3); se.bx(2.4,5.2,1.22,1.4,0,.24,'trimW',.02)
shelves(-34.6,-33.8,-28.4,-21.6,(.5,1.7,2.9),'woodZ','darkY',3.9); [surf('potS%d'%i,y,-34.6,-33.9,-28.2,-21.8,1.05) for i, y in enumerate((.5,1.7,2.9))]; bench(-33.2,-27,-28.6,-27.3,1.4,'woodX','potShed'); surf('shed',.05,-33.2,-26.8,-26.8,-22,3); LAMPS.append((-30,3.8,-25,220)); sphere(.14,-30,3.7,-25,'bulb',n=8); rod((-30,3.8,-25),(-30,4.3,-25),.02,'black',5)
# ── big tree with a treehouse
TX, TZ, TY = -24., 2., 5.0; wire([(TX,-.2,TZ),(TX,2.4,TZ),(TX+.2,5,TZ-.1),(TX+.1,8,TZ)],[1.0,.70,.60,.48],'bark',14,5); solid(TX-.62,TX+.62,0,9,TZ-.62,TZ+.62); [rod((TX+math.cos(a)*.5,.6,TZ+math.sin(a)*.5),(TX+math.cos(a)*1.7,-.1,TZ+math.sin(a)*1.7),.34,'bark',8,.08) for a in [k*2*PI/7 for k in range(7)]]
[rod((TX,6.5,TZ),(TX+math.cos(a)*3.4,9.6+(k%2),TZ+math.sin(a)*3.4),.26,'bark',8,.10) for k, a in enumerate([.4,1.7,2.9,4.1,5.4])]; foliage([(TX,11.2,TZ,3.9)]+[(TX+math.cos(a)*3.6,10.1+(k%3)*.5,TZ+math.sin(a)*3.4,2.5) for k, a in enumerate([k*2*PI/7 for k in range(7)])]+[(TX+.4,13.6,TZ,2.5)],620,1.25,0,41)
bx(TX-3.2,TX+3.2,TY-.16,TY,TZ-3.0,TZ-.66,'woodX',.02); bx(TX-3.2,TX+3.2,TY-.16,TY,TZ+.66,TZ+3.0,'woodX',.02); bx(TX-3.2,TX-.66,TY-.16,TY,TZ-.66,TZ+.66,'woodX',.02); bx(TX+.66,TX+3.2,TY-.16,TY,TZ-.66,TZ+.66,'woodX',.02); [rod((TX+a*3,0,TZ+b*2.8),(TX+a*3,TY-.1,TZ+b*2.8),.13,'darkY',8) for a in (-1,1) for b in (-1,1)]; [solid(TX+a*3-.13,TX+a*3+.13,0,TY,TZ+b*2.8-.13,TZ+b*2.8+.13) for a in (-1,1) for b in (-1,1)]
def rail(x0, z0, x1, z1, y, h=1.3): n = max(1,round(math.hypot(x1-x0,z1-z0)/.42)); [bx(x0+(x1-x0)*i/n-.05,x0+(x1-x0)*i/n+.05,y,y+h,z0+(z1-z0)*i/n-.05,z0+(z1-z0)*i/n+.05,'woodY',0,False) for i in range(n+1)]; bx(min(x0,x1)-.09,max(x0,x1)+.09,y+h,y+h+.12,min(z0,z1)-.09,max(z0,z1)+.09,'darkX' if x0 != x1 else 'darkZ',.02,False); solid(min(x0,x1)-.06,max(x0,x1)+.06,y,y+h+.1,min(z0,z1)-.06,max(z0,z1)+.06)
rail(TX-3.1,TZ-2.9,TX+3.1,TZ-2.9,TY); rail(TX-3.1,TZ-2.9,TX-3.1,TZ+2.9,TY); rail(TX-3.1,TZ+2.9,TX+3.1,TZ+2.9,TY); rail(TX+3.1,TZ-2.9,TX+3.1,TZ-.2,TY)
bx(TX-3.1,TX-.9,TY,TY+3.0,TZ-2.95,TZ-2.8,'mintY',.02); bx(TX-3.15,TX-3.0,TY,TY+3.0,TZ-2.95,TZ-.9,'mintY',.02); tb((TX-2.0,TY+3.1,TZ-1.9),(2.8,.14,2.7),(0,0,.12),'roofS',.02); surf('potTree',TY,TX-2.6,TX+2.6,TZ+1.0,TZ+2.6,3); surf('potTree2',TY,TX+1.0,TX+2.8,TZ-2.6,TZ-.9,3)
def stairs(x0, x1, y0, y1, z0, z1): L = math.hypot(x1-x0,y1-y0); a = math.atan2(y1-y0,x1-x0); c = ((x0+x1)/2,(y0+y1)/2); n = 13; tilted((c[0]+math.sin(a)*.09,c[1]-math.cos(a)*.09+.06,(z0+z1)/2),(L+.1,.18,z1-z0),(0,0,a)); [bx(x0+(x1-x0)*(i+.5)/n-.26,x0+(x1-x0)*(i+.5)/n+.26,y0+(y1-y0)*(i+1)/n-.08,y0+(y1-y0)*(i+1)/n,z0,z1,'woodZ',.01,False) for i in range(n)]; [tb((c[0],c[1]-.12,z),(L,.28,.09),(0,0,a),'darkX',0,False) for z in (z0+.06,z1-.06)]; [rod((x0,y0+1.2,z),(x1,y1+1.2,z),.05,'darkY',6) for z in (z0,z1)]; [rod((x0+(x1-x0)*i/4,y0+(y1-y0)*i/4,z),(x0+(x1-x0)*i/4,y0+(y1-y0)*i/4+1.2,z),.05,'darkY',6) for i in range(5) for z in (z0,z1)]
stairs(TX+10.4,TX+3.2,0,TY,TZ+.5,TZ+2.2)
[rod((TX+2.6,8.9,TZ-1.2+q),(TX+4.6,1.2,TZ-3.6+q),.02,'darkY',4) for q in ()]
# ── picnic: blankets, a long table, bunting overhead
def blanket(x, z, w, d, a, m, n): 
    k = 10; V = []; R = random.Random(int(x*3+z)); 
    for i in range(k+1):
        for j in range(k+1): u, v = (i/k-.5)*w, (j/k-.5)*d; e = .035+.045*R.random()*(0 if 0 < i < k and 0 < j < k and R.random() < .6 else 1); V.append((x+u*math.cos(a)-v*math.sin(a), e, z+u*math.sin(a)+v*math.cos(a)))
    quads(V,[(i*(k+1)+j,i*(k+1)+j+1,(i+1)*(k+1)+j+1,(i+1)*(k+1)+j) for i in range(k) for j in range(k)],m); MOWN.append([x,z,min(w,d)*.55]); [MOWN.append([x+q*w*.25,z,d*.5]) for q in (-1,1)]; surf('picnic'+n,.07,x-w*.38,x+w*.38,z-d*.38,z+d*.38,4)
blanket(1,6.6,7.2,5.4,.0,'checkR','A'); blanket(9.4,12.6,5.2,4.2,.28,'checkB','B'); blanket(-8.6,1.2,4.6,4.0,-.2,'clothY','C'); fix('picnicbasket',2.4,.07,5.6,.4,.95); fix('cake',.2,.07,6.6,0,.95); fix('lemonade',-1.0,.07,7.6,0,.95); fix('melon',1.0,.07,8.0,1,.9); fix('teapot',-.9,.07,5.4,.4,.9); fix('cheese',2.2,.07,7.4,0,.9); fix('parasol',-3.4,0,4.4,0,.95); fix('parasolBlue',6.4,0,14.4,0,.9); fix('cooler',4.9,0,8.4,.2,.95); fix('boombox',9.0,.07,12.0,.3,.9); fix('radio',-9.2,.07,1.0,.4,.85); fix('football',4.6,0,1.4,0,.95); fix('beachball',11.8,0,8.6,0,.9); fix('kennel',-8,0,-11.4,PI,.95)
def ptable(x, z, L=6.4): bx(x-L/2,x+L/2,1.24,1.36,z-.85,z+.85,'woodX',.02); [bx(x-L/2,x+L/2,.74,.84,z+q*1.7-.28,z+q*1.7+.28,'woodX',.02) for q in (-1,1)]; [(tb((x+p*(L/2-.9),.62,z+q*.75),(.14,1.45,.14),(q*.5,0,0),'darkY',.01,False), bx(x+p*(L/2-.9)-.07,x+p*(L/2-.9)+.07,.62,.74,z-1.9,z+1.9,'darkZ',.01,False)) for p in (-1,1) for q in (-1,1)]; solid(x-L/2+.8,x-L/2+1.0,0,1.24,z-.5,z+.5); solid(x+L/2-1.0,x+L/2-.8,0,1.24,z-.5,z+.5); surf('picnicT%d'%x,1.36,x-L/2+.3,x+L/2-.3,z-.6,z+.6,3)
ptable(-9.4,10.4); ptable(-2.6,16.8,5.6)
def bunting(a, b, sag, cols=('petR','petY','petB','petW','petP')): 
    n = max(6,int(math.hypot(b[0]-a[0],b[2]-a[2])/.62)); P = [(a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n-sag*math.sin(PI*i/n),a[2]+(b[2]-a[2])*i/n) for i in range(n+1)]; wire(P,.018,'white',4,1)
    for i in range(n): p, q = P[i], P[i+1]; m = [(p[k]+q[k])/2 for k in range(3)]; quads([(p[0]+(q[0]-p[0])*.1,p[1]-.01,p[2]+(q[2]-p[2])*.1),(q[0]-(q[0]-p[0])*.1,q[1]-.01,q[2]-(q[2]-p[2])*.1),(m[0],m[1]-.62,m[2]+.05)],[(0,1,2),(2,1,0)],cols[i%len(cols)])
def pole(x, z, h=5.4): rod((x,0,z),(x,h,z),.08,'white',8); sphere(.14,x,h+.08,z,'petR',n=10); solid(x-.1,x+.1,0,h,z-.1,z+.1)
for q in ((-5.4,12.6),(7.0,2.2),(13,17.2),(-6.2,-1.8)): pole(*q)
bunting((-5.4,5.3,12.6),(7.0,5.3,2.2),1.1); bunting((7.0,5.3,2.2),(13,5.3,17.2),1.1); bunting((-6.2,5.3,-1.8),(7.0,5.3,2.2),1.0); bunting((-6.2,5.3,-1.8),(-5.4,5.3,12.6),1.0)
# ── gazebo
GX, GZ, GR = 28.5, -6., 4.4
def octa(r, y0, y1, m, sides=8): return turned([(0,y1),(r,y1),(r,y0),(0,y0)],GX,0,GZ,m,sides)
o = octa(GR+.25,0,.42,'stone'); octa(GR,.42,.48,'whiteX'); [solid(GX-a,GX+a,0,.48,GZ-b,GZ+b) for a, b in ((GR*.98,GR*.42),(GR*.42,GR*.98),(GR*.74,GR*.74))]
A8 = [k*PI/4 for k in range(8)]; [(rod((GX+math.cos(a)*GR*.93,.48,GZ+math.sin(a)*GR*.93),(GX+math.cos(a)*GR*.93,4.3,GZ+math.sin(a)*GR*.93),.12,'white',10), solid(GX+math.cos(a)*GR*.93-.12,GX+math.cos(a)*GR*.93+.12,0,4.3,GZ+math.sin(a)*GR*.93-.12,GZ+math.sin(a)*GR*.93+.12)) for a in A8]
for k in range(8):
    a, b = A8[k], A8[(k+1)%8]; p, q = [(GX+math.cos(t)*GR*.93, GZ+math.sin(t)*GR*.93) for t in (a,b)]; rod((p[0],4.2,p[1]),(q[0],4.2,q[1]),.11,'white',8)
    if k in (3,): continue # way in, from the lawn
    [rod((p[0],y,p[1]),(q[0],y,q[1]),.05,'white',6) for y in (.75,1.75)]; [rod((p[0]+(q[0]-p[0])*i/9,.75,p[1]+(q[1]-p[1])*i/9),(p[0]+(q[0]-p[0])*i/9,1.75,p[1]+(q[1]-p[1])*i/9),.03,'white',5) for i in range(1,9)]; c = ((p[0]+q[0])/2,1.1,(p[1]+q[1])/2); tilted(c,(math.hypot(q[0]-p[0],q[1]-p[1]),1.4,.12),(0,-math.atan2(q[1]-p[1],q[0]-p[0]),0))
for r0, y0, r1, y1 in ((GR+.75,4.15,.0,7.2),): V = [(GX+math.cos(a)*r0,y0,GZ+math.sin(a)*r0) for a in A8]+[(GX,y1,GZ)]; quads(V,[(8,(k+1)%8,k) for k in range(8)],'roofS'); quads(V,[(k,(k+1)%8,8) for k in range(8)],'whiteX'); solid(GX-GR,GX+GR,4.3,5.4,GZ-GR,GZ+GR); solid(GX-2.4,GX+2.4,5.4,6.6,GZ-2.4,GZ+2.4)
sphere(.22,GX,7.35,GZ,'brass',n=12); hang(GX,6.6,3.6,GZ,.5,'teal',260); surf('patioG',.48,GX-2.6,GX+2.6,GZ-2.6,GZ+2.6,3); a = 3.5*PI/4; [tb((GX+math.cos(a)*(GR+.35+i*.5),.24-.12*i,GZ+math.sin(a)*(GR+.35+i*.5)),(.6,.24,2.6),(0,-a,0),'stone',.03) for i in range(2)]; fix('gardenchair',GX+1.6,.48,GZ-1.4,-2.4,.9); fix('floorlamp',GX+2.4,.48,GZ+1.6,0,.0)
# ── vegetable patch
flat(-34.4,-21.4,11.8,26.4,.015,'dirt')
for i, (a, b, c, d) in enumerate(BEDS): [bx(*q,.0 if False else 0,.62,*r,'woodX' if k < 2 else 'woodZ',.02) for k, (q, r) in enumerate((((a,b),(c,c+.12)),((a,b),(d-.12,d)),((a,a+.12),(c,d)),((b-.12,b),(c,d))))]; flat(a+.1,b-.1,c+.1,d-.1,.5,'dirt'); solid(a,b,0,.5,c,d)
R1 = random.Random(3)
for i in range(3): # rows of green in the first beds
    a, b, c, d = BEDS[i]
    for z in [c+.7+k*1.1 for k in range(6)]:
        for x in (a+.75,b-.75):
            if i == 0: foliage([(x,.72,z,.34)],16,.42,1,int(z*9+x),.8,.7)
            elif i == 1: [quads([(x,.5,z),(x+math.cos(t)*.12,.85,z+math.sin(t)*.12),(x+math.cos(t+.2)*.26,1.1,z+math.sin(t+.2)*.26),(x+math.cos(t+.5)*.10,.82,z+math.sin(t+.5)*.10)],[(0,1,2,3),(3,2,1,0)],'stem') for t in [k*1.05+R1.random() for k in range(6)]]; turned([(0,.02),(.09,.02),(.12,-.05),(.0,-.1)],x,.52,z,'orange',9)
            else: rod((x,.5,z),(x,2.2,z),.03,'woodY',5); foliage([(x,1.2,z,.36),(x,1.8,z,.3)],26,.36,1,int(z*7+x),1.1,.5); [sphere(.10,x+math.cos(t)*.32,1.0+t*.18,z+math.sin(t)*.32,'red',n=8) for t in (.3,1.9,3.6,5.0)]
surf('veg1',.5,*[BEDS[3][0]+.3,BEDS[3][1]-.3],BEDS[3][2]+.3,BEDS[3][3]-.3,3); surf('vegP',.015,-34,-21.8,20.4,22,3); surf('vegQ',.015,-30.2,-29.2,13,20,3); surf('vegR',.015,-26.2,-25.2,13,20,3); MOWN.append([-28,19,0]); fix('wheelbarrow',-23.4,.015,21.2,1.9,.9); fix('wateringCan',-29.7,.015,16,1,.9); fix('sunflowers',-34.0,.015,25.8,0,.9)
sx, sz = -20.2, 23.6; rod((sx,0,sz),(sx,2.9,sz),.07,'woodY'); rod((sx-1.0,2.2,sz),(sx+1.0,2.2,sz),.06,'woodX'); bx(sx-.42,sx+.42,1.35,2.35,sz-.2,sz+.2,'checkR',.1,False); [bx(sx+q*.75-.36,sx+q*.75+.36,2.05,2.36,sz-.14,sz+.14,'checkR',.08,False) for q in (-1,1)]; bx(sx-.38,sx+.38,.7,1.4,sz-.17,sz+.17,'navy',.06,False); sphere(.34,sx,2.75,sz,'clothY',(1,1.1,1),14); turned([(0,.5),(.25,.46),(.32,.1),(.75,.02),(.76,-.03),(0,-.03)],sx,2.98,sz,'woodX',18); [sphere(.05,sx+q*.12,2.8,sz+.31,'black',n=8) for q in (-1,1)]; solid(sx-.45,sx+.45,0,3.2,sz-.25,sz+.25)
# ── play corner and fire pit
swing(5.4,24.6); flat(-9.4,-4.2,20.6,25.6,.08,'sand'); [bx(*q,'woodX' if q[1]-q[0] > 1 else 'woodZ',.04) for q in ((-9.6,-4.0,0,.34,20.4,20.7),(-9.6,-4.0,0,.34,25.5,25.8),(-9.6,-9.3,0,.34,20.4,25.8),(-4.3,-4.0,0,.34,20.4,25.8))]; MOWN.append([-6.8,23,2.6]); surf('playS',.08,-9,-4.6,21,25.2,4); fix('shovelbucket',-5.6,.08,24.4,.5,.95); world.WALK = 0.; slide(-13.6,20.4); surf('play1',0,-15,-10.4,22.2,27,4); surf('play2',0,8.4,13,22,28,4)
fx, fz = 27.5, 25.; disc(fx,fz,0,3.0,.02,'gravel'); MOWN.append([fx,fz,3.0]); [(lambda o: (o.transform(Matrix.Rotation(PI/2,4,'X')), o.transform(Matrix.Rotation(-a,4,'Z')), setattr(o,'location',g(fx+math.cos(a)*2.5,.34,fz+math.sin(a)*2.5)), OB.append(o), solid(fx+math.cos(a)*2.5-.75,fx+math.cos(a)*2.5+.75,0,.66,fz+math.sin(a)*2.5-.75,fz+math.sin(a)*2.5+.75)))(geo.turned([(0,1.15),(.30,1.15),(.34,1.05),(.34,-1.05),(.30,-1.15),(0,-1.15)],0,0,0,'bark',12)) for a in (.9,2.5,4.2)]; fix('firepit',fx,.02,fz,0,.95)
# ── washing line
for x in (-20.5,-11.5): bx(x-.09,x+.09,0,4.0,-13.6,-13.4,'whiteY',.02); bx(x-.08,x+.08,3.8,3.95,-14.3,-12.7,'whiteZ',.02,False)
for z, items in ((-14.1,(('clothW',2.3,2.1),('checkB',1.8,1.8),('clothY',1.2,1.1))),(-12.9,(('clothR',1.3,1.2),('clothW',2.4,2.2),('petP',1.5,1.5)))):
    wire([(-20.5,3.92,z),(-16,3.74,z),(-11.5,3.92,z)],.018,'white',4,5); x = -19.9
    for m, w, h in items:
        k = 8; V = [(x+w*i/k, 3.76-(h if j else 0), z+(.10*math.sin(i*1.7+x)*(1 if j else .1))) for i in range(k+1) for j in (0,1)]; quads(V,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(k)]+[(2*i+2,2*i+3,2*i+1,2*i) for i in range(k)],m); solid(x,x+w,3.76-h,3.76,z-.08,z+.08); [bx(x+q*w-.03,x+q*w+.03,3.68,3.86,z-.04,z+.04,'woodY',0,False) for q in (.08,.92)]; x += w+.55
# ── edges: picket fence, hedges, flower beds, a gate with a rose arch
def picket(x0, x1, z0, z1): 
    ax = x1-x0 > z1-z0; L = (x1-x0) if ax else (z1-z0); n = int(L/.36); P = lambda t, e=0: (x0+t,z0+e) if ax else (x0+e,z0+t)
    for i in range(n+1):
        t = L*i/n; x, z = P(t); post = i%8 == 0
        if post: bx(x-.12,x+.12,0,1.95,z-.12,z+.12,'whiteY',0,False); sphere(.15,x,2.05,z,'white',n=8)
        else: h = 1.55+.12*math.sin(i%8*PI/8); w = .11; a, b = (P(t-w),P(t+w)); d = (0,.03) if ax else (.03,0); V = [(a[0]-d[0],.1,a[1]-d[1]),(b[0]-d[0],.1,b[1]-d[1]),(b[0]-d[0],h,b[1]-d[1]),(x-d[0],h+.14,z-d[1]),(a[0]-d[0],h,a[1]-d[1])]; V += [(p+2*d[0],y,q+2*d[1]) for p, y, q in V]; F = [(4,3,2,1,0),(5,6,7,8,9)]+[(k,(k+1)%5,(k+1)%5+5,k+5) for k in range(5)]; quads(V,F if ax else [f[::-1] for f in F],'whiteY')
    a, b = P(0), P(L); [rod((a[0],y,a[1]),(b[0],y,b[1]),.05,'white',4) for y in (.5,1.25)]
picket(-X,-1.4,Z,Z); picket(1.4,X,Z,Z); picket(-X,-X,-Z,Z); picket(X,X,-Z,Z); picket(-X,-17.2,-Z,-Z); picket(9.2,X,-Z,-Z)
bx(-1.4,1.4,.2,1.5,Z-.04,Z+.04,'teal',.03,False); [bx(-1.3+i*.37,-1.05+i*.37,.12,1.75,Z-.1,Z-.04,'whiteY',.02,False) for i in range(8)]
[rod((x+math.cos(PI-t*PI/10)*0,0,0),(x,0,0),.0001,'white',3) for x in () for t in ()]
for z in (Z-.9,Z-.1): wire([(-1.7,0,z),(-1.7,2.6,z),(-1.2,3.7,z),(0,4.2,z),(1.2,3.7,z),(1.7,2.6,z),(1.7,0,z)],.06,'white',6,4)
foliage([(-1.75,1.0,Z-.5,.5),(-1.75,2.0,Z-.5,.5),(-1.6,3.0,Z-.5,.52),(-.9,3.85,Z-.5,.52),(0,4.2,Z-.5,.52),(.9,3.85,Z-.5,.52),(1.6,3.0,Z-.5,.52),(1.75,2.0,Z-.5,.5),(1.75,1.0,Z-.5,.5)],300,.42,3,51,1.,.45); [solid(s*1.72-.2,s*1.72+.2,0,3.2,Z-1,Z) for s in (-1,1)]
[solid(*q) for q in ((-X-1.5,X+1.5,0,30,Z,Z+1.5),(-X-1.5,X+1.5,0,30,-Z-1.5,-Z),(-X-1.5,-X,0,30,-Z,Z),(X,X+1.5,0,30,-Z,Z))]
def bed(x0, x1, z0, z1, cols, k=4.2, h=.7, name=None): flat(x0,x1,z0,z1,.03,'dirt'); flowers(x0+.2,x1-.2,z0+.2,z1-.2,int((x1-x0)*(z1-z0)*k),cols,.03,h); [bx(*q,'stone',.04,False) for q in ((x0-.12,x1+.12,0,.14,z0-.12,z0+.06),(x0-.12,x1+.12,0,.14,z1-.06,z1+.12),(x0-.12,x0+.06,0,.14,z0,z1),(x1-.06,x1+.12,0,.14,z0,z1))]; name and surf('bed'+name,.03,x0+.3,x1-.3,z0+.25,z1-.25,4)
bed(-34,-14,28.2,30.2,('petR','petW','petY'),4,.7,'1'); bed(-12,-3.2,28.4,30.2,('petP','petV','petW'),4.4,.7,'2'); bed(3.2,18,28.4,30.2,('petB','petW','petV'),4.2,.8,'3'); bed(35,37.2,-24,-11,('petY','petR','petP'),4.4,.8,'4'); bed(35,37.2,2,20,('petV','petP','petW'),4.2,.8,'5'); bed(-37.2,-35.2,-18,-2,('petY','petW','petB'),4.2,.8,'6'); bed(-16.6,-5.4,-14.2,-13.2,('petR','petY','petP'),5,.55); bed(.0,8.6,-14.2,-13.0,('petV','petW','petB'),5,.55)
hedge(27.4,34,0,2.3,-29.8,-28.4,1,61); hedge(9.6,12,0,2.0,-29.6,-28.2,1,62); hedge(-24.6,-18,0,2.2,-29.8,-28.4,1,63); hedge(-37.4,-36.2,0,2.3,2,11,1,64); hedge(14.6,19.4,0,1.7,-13.2,-12.0,1,65); hedge(10.4,11.6,0,1.7,-13.6,-8.0,1,66); hedge(-19.6,-18.4,0,1.8,15.4,21,1,67)
for i, (x, z, r, h) in enumerate(((33,-1.0,1.1,3),(34.4,23.6,1.3,1),(30.2,28.8,1.1,3),(-36,13,1.0,1),(-22.6,-19,1.1,3),(-18.6,-27,1.2,1),(11,-17.4,1.0,3),(33.2,-14.6,1.2,3),(-14.8,16.2,1.0,3),(24,29.2,1.0,1),(9.8,20.0,.9,3),(-34,8.6,1.2,3),(30.6,6.6,1.1,1),(-1.2,-10.4,.8,3),(-5.2,-10.0,.8,1),(26.6,-17.0,1.1,1))): bush(x,z,r,0,h,300+i)
tree(12.2,5.0,8.4,3.1,81,0,0); tree(32.4,14.4,8.2,2.9,82,0,3,n=260); tree(-31.4,-13.4,8.8,3.2,83,0,2); tree(-15.4,25.0,8.0,2.8,84,0,3,n=260); tree(30,-22.6,8.6,3.0,85,0,1); tree(16.4,24.6,7.4,2.6,86,0,1); tree(-33.6,29.0-3.2,7.0,2.3,87,0,0) if False else None; tree(6.6,-9.4,7.6,2.7,88,0,3,n=250)
for i, (x, z) in enumerate(((-16.6,-1.6),(15,-3.6),(24.6,2.6),(-19,9.4),(1.6,-8.8))): sphere(.34,x,.12,z,'stoneD',(1.4,.7,1),10)
bx(-13.6,-13.4,0,2.5,-8.6,-8.4,'whiteY',.02); bx(-14.1,-12.9,2.5,2.6,-9.1,-7.9,'woodX',.02,False); [quads([(-13.5+a*.55,3.3,-8.5-.5),(-13.5+a*.55,3.3,-8.5+.5),(-13.5,3.8,-8.5+.5),(-13.5,3.8,-8.5-.5)],[(0,1,2,3),(3,2,1,0)],'roofT') for a in (-1,1)]; [rod((-13.5+a*.45,2.6,-8.5+b*.42),(-13.5+a*.45,3.35,-8.5+b*.42),.04,'white',5) for a in (-1,1) for b in (-1,1)] # bird table
# ── beyond the fence: meadows, hills, trees, neighbours, a windmill
for i, (x, z, r, h) in enumerate(((-90,-120,60,16),(30,-140,80,22),(120,-90,54,15),(140,30,56,14),(80,120,62,16),(-40,130,72,18),(-130,60,58,16),(-140,-30,52,13))): o = ball(1,(0,0,0),'grassF',(r,r,h),40); o.location = g(x,-2.5,z); OB.append(o)
R2 = random.Random(12)
for i in range(46): a = i/46*2*PI+R2.uniform(-.05,.05); d = R2.uniform(1.18,1.65); x, z = math.cos(a)*X*d*1.25, math.sin(a)*Z*d*1.32; (abs(x) < X+5 and abs(z) < Z+5) or (-22 < x < 14 and z < -22) or tree(x,z,R2.uniform(8,12),R2.uniform(3.2,4.6),400+i,0,R2.choice((0,0,1,2)),n=100,col=False)
def cottage(x, z, w, d, h, m, rm): building(x-w/2,x+w/2,z-d/2,z+d/2,h,m,'trimW',((1.4,2.2,1.6),),'nsew',2,{},3.2,'stoneD',.01,.2,int(x),False,'roof',False); gable(x-w/2,x+w/2,z-d/2,z+d/2,h,3.8,rm,m); bx(x+w*.2,x+w*.2+1.4,h+1,h+5.6,z-.7,z+.7,'brickR',.02,False)
cottage(62,-34,14,10,5.4,'plP','roofS'); cottage(-66,18,13,10,5.4,'plB','roofT'); cottage(48,58,14,10,5.4,'plG','roofT')
wx, wz = -58., -66.; turned([(3.4,0),(2.3,13),(2.5,13.1),(2.4,13.6),(0,16.4)],wx,4,wz,'plC',20); [tb((wx+math.cos(a)*4.6*0+math.cos(a)*4.4,15.6+math.sin(a)*4.4,wz+3.0),(8.0,1.3,.12),(0,0,a),'whiteX',0,False) for a in (.4,.4+PI/2,.4+PI,.4+1.5*PI)]; rod((wx,15.6,wz),(wx,15.6,wz+3.3),.25,'darkY',8); turned([(0,1.4),(2.55,-.1),(2.4,-.2)],wx,17.0,wz,'roofT',20)
[bx(-X-20+i*3.0,-X-19.8+i*3.0,0,1.5,Z+16,Z+16.2,'greyY',0,False) for i in range(42)]; [rod((-X-20,y,Z+16.1),(X+48,y,Z+16.1),.06,'greyX',5) for y in (.6,1.2)]
# where things may stand
for n_, *q in (('lawn1',-10,8,-4.4,3.4),('lawn2',4.6,12,1.6,8),('lawn3',-16,-6.6,3.6,8.2),('lawn4',2,12,14.6,21),('lawn5',10,26,-8.2,1.4),('lawn6',-33,-24,-19.4,-9),('lawn7',29,34.6,2,22),('lawn8',-19,-12.6,-11.6,-6.6),('lawn9',14,33,-15.6,-13.6),('lawnA',-35,-28.4,-1.4,9.6),('lawnB',-13.6,-2.4,11.6,19.6),('lawnC',10.6,34,21.4,28),('lawnD',26,35,-27.6,-18),('orch1',-34.6,-19.6,-7.6,-2.4),('orch2',-18,-13.6,9.4,26.6),('bedP',12.4,16,6.4,8.6)): surf(n_,0,*q)
[fix(n,x,y,z,a,p) for n, x, y, z, a, p in (('gnome',-3.4,.03,-13.9,PI,.0),('gnome',9.8,0,-11.4,.4,.9),('gnome',-20.4,0,12.4,.8,.85),('flamingo',14.0,0,20.4,.5,.9),('flamingo',26.4,0,20.8,-.6,.85),('duck',18.0,0,7.2,.4,.7),('frog',26.6,0,8.4,-.9,.85),('beehive',-33.6,0,-7.0,1.2,.95),('beehive',-31.8,0,-5.4,.9,.9),('birdbath',-8.6,0,-6.6,0,.95),('birdbath',13.2,0,-6.4,0,.8),('mower',3.4,0,-5.6,.7,.9),('hammock',0,0,0,0,0),('tent',-31,0,2.4,1.2,.95),('tricycle',9.6,0,25.0,2,.9),('haybale',-28.4,0,28-1.2,.2,.0),('haybale',-30.8,0,-19.8,.3,.9),('stump',-20.4,0,-1.6,0,.9),('log',-27.6,0,8.4,.8,.9),('boulder',31.4,0,10.2,.4,.9),('boulder',13.4,0,13.8,2,.9),('lantern',-1.2,0,-12.2,0,.9),('lantern',-4.8,0,-12.2,0,.9),('sunflowers',-37,0,12.4,0,.0),('bench',2,0,27.2,PI,.95),('bench',30.8,0,17.6,-PI/2+PI,.9),('wateringCan',7.4,0,-12.2,.6,.9),('spinner',-7.2,0,-12.4,0,.85),('spinner',34.0,0,1.0,0,.85),('barrier',0,0,0,0,0))]
SPAWN = dict(seek=[[-3,.05,-15.6],[-1,.05,-16.4],[-5,.05,-16.2],[1,.05,-15.6]], hide=[[4,0,3.2],[-6,0,6.4],[14,0,-1],[-14,0,12.6],[10,0,19],[-28,0,-8],[30,0,2],[-20,0,-9],[24,0,-14.6],[-12,0,-3.6],[7,0,-3],[-17.4,0,1.4]])
finish('garden',[X,Z,13],SPAWN,low=dict(grass=.7,grassF=.05,roof=.3,roofT=.6,roofS=.6,plC=.7,sign=.4),extra=dict(step=[1.5,1.4,1.5],lobby=dict(at=[4,9,26],sway=15,look=[-1,1.5,-6]),eye=[2,4.5,2],lawnY=0,mownR=MOWN,yaw=PI,tall=20,mown=[[-17,9,-23,-14.4],[-34.4,-21.4,11.8,26.4],[GH[0],GH[1],GH[2],GH[3]],[SH[0],SH[1],SH[2],SH[3]],[HX0+1.5,HX1-1.5,HZ0+1.2,HZ1-1.2],[-34,-14,28.2,30.2],[-12,-3.2,28.4,30.2],[3.2,18,28.4,30.2],[35,37.2,-24,-11],[35,37.2,2,20],[-37.2,-35.2,-18,-2]]))
