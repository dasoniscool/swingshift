# The town: Main Street, two cross streets and two back streets; a cafe, a book shop, a laundry, a grocer and a garage you can walk into, a park, a market square and a roof terrace.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world; from world import *
materials(BASE); X, Z = 64, 50; OUT = 92; MAIN = 6.0; WALK = .16
A0, A1, B0, B1 = -27., -17., 21., 31.; NS = (-44.,-36.); SS = (36.,44.) # Pigeon Lane, Button Street, the two back streets
ROADS = [(-OUT,OUT,-MAIN,MAIN),(A0,A1,-44,44),(B0,B1,-44,44),(-OUT,OUT,*NS),(-OUT,OUT,*SS)]
# ── ground: asphalt a kerb lower than the pavements; the blocks lie on top of it
flat(-OUT, OUT, -44, 44, 0, 'asph', cut=[(-OUT,A0,-36,-6),(A1,B0,-36,-6),(B1,OUT,-36,-6),(-OUT,A0,6,36),(A1,B0,6,36),(B1,OUT,6,36)]); SOL.append(dict(b=[-X-30,X+30,-2,0,-Z-12,Z+12]))
def block(x0, x1, z0, z1, m='pave', yards=(), r=0): # pavement with kerb stones; yards = parts with another floor (x0,x1,z0,z1,material)
    flat(x0+.35, x1-.35, z0+.35, z1-.35, WALK, m, cut=[y[:4] for y in yards]); [flat(*y[:4], WALK, y[4]) for y in yards]; solid(x0, x1, -.5, WALK, z0, z1); n = 1.9
    for a, b, k in ((x0,x1,'x'),(z0,z1,'z')):
        q = int((b-a)/n)
        for i in range(q):
            p0, p1 = a+(b-a)*i/q, a+(b-a)*(i+1)/q
            for c0, c1 in (((z0,z0+.35),(z1-.35,z1)) if k == 'x' else ((x0,x0+.35),(x1-.35,x1))): bx(*((p0+.01,p1-.01,-.1,WALK+.015,c0,c1) if k == 'x' else (c0,c1,-.1,WALK+.015,p0+.01,p1-.01)), 'curb', .04, False)
PARK = (-10.4,14.4,11,32.6); MARK = (36.5,57,10.8,33)
block(-OUT,A0,-36,-6); block(B1,OUT,-36,-6); block(A1,B0,-36,-6,'pave',[(-1.6,3.6,-32.6,-10.6,'cobble'),(-13,-1.6,-32.6,-24.4,'cobble')]); block(-OUT,A0,6,36,'paveG',[(-63,-31.4,10.6,33,'gravel')]); block(A1,B0,6,36,'pave',[(*PARK,'grass')]); block(B1,OUT,6,36,'paveG',[(*MARK,'cobble')])
block(-OUT,OUT,-60,-44,'pave'); block(-OUT,OUT,44,60,'pave')
# ── paint on the road
def paint(x0, x1, z0, z1, m='line'): flat(x0, x1, z0, z1, .012, m)
def zebra(x0, x1, z0, z1, along): # stripes across the road
    n = int(((x1-x0) if along == 'x' else (z1-z0))/1.15)
    for i in range(n):
        t = i*1.15+.28; paint(*((x0+t,x0+t+.6,z0,z1) if along == 'x' else (x0,x1,z0+t,z0+t+.6)))
for x in (A0,B0): zebra(x-4.0,x-1.0,-6,6,'z'); zebra(x+11.0,x+14.0,-6,6,'z'); zebra(x,x+10,-10.2,-7.2,'x'); zebra(x,x+10,7.2,10.2,'x'); [zebra(x,x+10,a,b,'x') for a, b in ((-35.2,-32.6),(32.6,35.2))]
def dashes(a, b, c, k): 
    t = a
    while t+1.8 < b: paint(*((t,t+1.8,c-.09,c+.09) if k == 'x' else (c-.09,c+.09,t,t+1.8)), 'line'); t += 3.6
dashes(-OUT,A0-5,0,'x'); dashes(A1+5,B0-5,0,'x'); dashes(B1+5,OUT,0,'x'); [dashes(-31+13,31-13,c,'z') if False else (dashes(-31,-11,c,'z'), dashes(11,31,c,'z')) for c in (-22,26)]; [(dashes(-OUT,A0-1,c,'x'), dashes(A1+1,B0-1,c,'x'), dashes(B1+1,OUT,c,'x')) for c in (-40,40)]
for a, b in ((A0-4.4,-1),(A1+4.2,1),(B0-4.4,-1),(B1+4.2,1)): paint(a-.0, a+.35, *((.2,5.8) if b < 0 else (-5.8,-.2)))
for i in range(5): paint(-9+i*7.4,-8.9+i*7.4,3.4,5.9); 
paint(-9,20.6,3.36,3.46)
def manhole(x, z): turned([(0,.02),(.52,.02),(.56,.015),(.62,.018),(.66,.0)],x,0,z,'iron',24); [bx(x-.4,x+.4,.02,.032,z+i*.16-.03,z+i*.16+.03,'steel',0,False) for i in (-2,-1,0,1,2)]
for q in ((-22,-1.8),(26,2.2),(3,-1.4),(-44,1.6),(46,-1.9),(-22,24),(26,-24),(2,40.6),(-46,-39.2)): manhole(*q)
def drain(x, z): bx(x-.55,x+.55,.0,.025,z-.22,z+.22,'iron',0,False); [bx(x-.45+i*.18,x-.38+i*.18,.025,.035,z-.17,z+.17,'black',0,False) for i in range(6)]
for x in (-50,-34,-12,8,17,38,55): drain(x,-5.7); drain(x+2,5.7)
# ── north side, middle: cafe on the corner, book shop, lane between them, yard behind
CX0, CX1, CZ0, CZ1 = -13, -1.6, -24.4, -10.5
def cafe():
    s = Side('s',CX0,CX1,CZ0,CZ1); w = Side('w',CX0,CX1,CZ0,CZ1); room(CX0,CX1,CZ0,CZ1,5.2,'brickT','cream','tileW',dict(s=[(.8,4.3,1.0,3.9,'plum'),(4.9,6.6,.16,3.7),(7.2,10.6,1.0,3.9,'plum')],w=[(1.2,4.4,1.0,3.9,'plum'),(5.6,8.8,1.0,3.9,'plum'),(10.2,13.0,1.0,3.9,'plum')],n=[(1.0,2.6,.16,3.5)]),dado='plum',art=[('e',3.4,3.1,1.7,'post1'),('e',6.2,3.1,1.5,'open'),('e',9.0,3.1,1.7,'post2')])
    building(CX0,CX1,CZ0,CZ1,10,'brickT','stone',((5.9,2.6,1.6),),'nsew',0,{k:(lambda s: [(0,s.W,0,5.2,None)]) for k in 'nsew'},2.7,None,1.0,.35,4,True,core=False,notch=dict(n=(.3,2.3))); solid(CX0,CX1,5.2,10,CZ0,CZ1)
    for q in (s,w): q.bx(-.1,q.W+.1,5.0,5.25,0,.35,'stone',.04); q.bx(0,q.W,.16,.95,0,.1,'plum',.03); q.bx(0,.55,.16,5.0,0,.14,'plum',.04); q.bx(q.W-.55,q.W,.16,5.0,0,.14,'plum',.04); q.bx(0,q.W,3.95,4.15,0,.16,'plum',.03)
    s.sign('cafe',5.7,4.62,.86,.10); w.sign('cafe',7,4.62,.78,.10); [awning(s,a,b,4.1,1.9,'clothR','clothW') for a, b in ((.6,4.6),(7.0,10.8))]; [awning(w,a,b,4.1,1.8,'clothR','clothW') for a, b in ((1.0,4.6),(5.4,9.0),(10.0,13.2))]
    # inside: counter, shelves, a long bench
    bx(-12,-4.6,0,1.62,-20.4,-19.2,'darkX',.04); bx(-12.2,-4.4,1.62,1.76,-20.6,-19.0,'stone',.04); [bx(-11.8+i*1.2,-10.9+i*1.2,.3,1.4,-19.22,-19.14,'plum',.02,False) for i in range(6)]; shelves(-12,-4,-23.8,-23.1,(1.6,2.7,3.8),'woodX','darkY',4.4); bx(-12,-4,0,1.6,-23.8,-22.9,'darkX',.04)
    bx(-10.8,-9.2,1.76,2.75,-20.3,-19.5,'steel',.08); rod((-10.8,2.2,-19.4),(-9.2,2.2,-19.4),.05,'black'); [rod((x,1.9,-19.4),(x,2.15,-19.4),.07,'black') for x in (-10.4,-9.6)]; bx(-6.4,-5.4,1.76,2.3,-20.1,-19.4,'black',.05); bx(-6.3,-5.5,2.3,2.7,-19.95,-19.9,'white',.02,False)
    bx(-2.9,-2.1,0,.75,-23.6,-13,'plum',.08); bx(-2.45,-2.1,.75,1.75,-23.6,-13,'plum',.1); [hang(x,4.9,3.3,z,.42,'red') for x in (-11,-8.3,-5.6) for z in (-19.8,)]; [hang(x,4.9,3.2,-14.6,.46,'brass') for x in (-10.4,-5.4)]
    surf('cafeFloor',WALK,-12.2,-3.4,-18.6,-11.4,4.6); surf('cafeBar',1.76,-9,-4.8,-20.4,-19.2,2.8); surf('cafeBack',1.6,-11.7,-4.3,-23.7,-23.1,1.0); surf('cafeBench',.75,-2.9,-2.45,-23,-13.4,3); surf('cafeBehind',WALK,-12,-4,-22.7,-20.8,4.6)
cafe()
for x, z in ((-11.6,-8.6),(-8.4,-8.4),(-4.2,-8.6)): fix('cafeTable',x,WALK,z,.2,.95); [fix('cafeChair',x+math.cos(a)*1.15,WALK,z+math.sin(a)*1.15,a+PI/2+R,.85) for a, R in ((.2,.2),(PI+.1,-.15))]
fix('parasol',-9.9,WALK,-7.6,.3,.9); fix('menuboard',-6.2,WALK,-8.0,.15,.95); fix('bushpot',-13.7,WALK,-9.7,0,.95); fix('bushpot',-1.0,WALK,-9.7,0,.9); fix('planter',-15.6,WALK,-13.6,PI/2,.9); fix('planterPink',-15.6,WALK,-20,PI/2,.9); [fix('cafeTable',-14.6,WALK,z,0,.8) for z in (-16.8,-23)]; [fix('cafeChair',-14.7,WALK,z,a,.8) for z, a in ((-15.6,PI),(-18,0),(-21.9,PI))]
[fix('cafeTable',x,WALK,z,0,.95) for x, z in ((-10.6,-14.4),(-6.4,-15.6),(-4.4,-21.6+7))]; [fix('cafeChair',x,WALK,z,a,.8) for x, z, a in ((-10.6,-13.2,0),(-10.4,-15.7,PI),(-6.6,-14.4,.2),(-7.6,-15.7,PI/2+PI),(-4.4,-13.4,.1))]; [fix('barstool',x,WALK,-18.5,0,.85) for x in (-11.2,-9.7,-8.2,-6.7,-5.2)]
SX0, SX1, SZ0, SZ1 = 3.6, 17, -32.6, -10.5 # books
def books():
    room(SX0,SX1,-24.6,SZ1,5.2,'brickR','cream','woodZ',dict(s=[(1.0,5.0,1.0,3.9,'navy'),(5.8,7.6,.16,3.7),(8.4,12.4,1.0,3.9,'navy')],w=[(4.0,5.7,.16,3.4)],e=[(2.6,6.4,1.0,3.9,'navy')]),dado='darkY',art=[('w',8.6,3.2,1.7,'post3'),('w',10.8,3.2,1.5,'post2')]); building(SX0,SX1,-24.6,SZ1,15,'brickR','stone',((5.9,2.6,1.6),(10.4,2.6,1.6)),'nsew',1,{k:(lambda s: [(0,s.W,0,5.2,None)]) for k in 'nsew'},2.8,None,1.0,.2,9,True,core=False); solid(SX0,SX1,5.2,15,-24.6,SZ1)
    s = Side('s',SX0,SX1,-24.6,SZ1); e = Side('e',SX0,SX1,-24.6,SZ1)
    for q in (s,e): q.bx(-.1,q.W+.1,5.0,5.25,0,.35,'stone',.04); q.bx(0,q.W,.16,.95,0,.1,'navy',.03); q.bx(0,.55,.16,5.0,0,.14,'navy',.04); q.bx(q.W-.55,q.W,.16,5.0,0,.14,'navy',.04); q.bx(0,q.W,3.95,4.15,0,.16,'navy',.03)
    s.sign('books',6.7,4.62,.86,.10); awning(s,.8,5.2,4.1,1.6,'clothB','clothW'); awning(s,8.2,12.6,4.1,1.6,'clothB','clothW')
    R = random.Random(2)
    def row(x0, x1, z0, z1, ys, ax):
        for y in ys:
            t = (x0 if ax == 'x' else z0)+.1; end = (x1 if ax == 'x' else z1)-.1
            while t < end-.3:
                if R.random() < .16: t += R.uniform(.4,1.3); continue
                w, h = R.uniform(.09,.2), R.uniform(.55,.86); c = R.choice(('red','navy','green','yellow','plum','teal','cream','orange','darkY')); d = .52; bx(*((t,t+w,y,y+h,z0+.08,z0+.08+d) if ax == 'x' else (x0+.08,x0+.08+d,y,y+h,t,t+w)), c, 0, False); t += w+.012
    ys = (.35,1.45,2.55,3.65); shelves(4.2,16.4,-24.1,-23.4,ys,'woodX','woodY',4.6,'n'); row(4.2,16.4,-24.1,-23.4,ys,'x'); shelves(15.8,16.5,-14.2 if False else -17.4,-11.4,ys,'woodZ','woodY',4.6,'e'); row(15.75,16.4,-17.4,-11.4,ys,'z')
    for z in (-20.6,-17.4): shelves(6.4,12.8,z,z+.72,(.35,1.45,2.55),'woodX','woodY',3.3); row(6.4,12.8,z,z+.7,(.35,1.45),'x'); surf('bookTop%d'%z,3.3,6.6,12.6,z+.1,z+.66,1.6); surf('bookGap%d'%z,2.55,6.6,12.6,z+.1,z+.66,.72)
    bx(4.4,6.2,0,1.5,-13.4,-11.4,'darkZ',.05); bx(4.3,6.3,1.5,1.62,-13.5,-11.3,'woodZ',.04); surf('bookDesk',1.62,4.5,6.1,-13.3,-11.5,3); surf('books',WALK,6.6,15.4,-16.2,-11.6,4.6); surf('booksBack',WALK,4.6,16,-23.2,-21.2,4.6); surf('booksMid',WALK,4.6,15.4,-19.6,-17.8+.1,4.6); [hang(x,4.9,3.4,z,.5,'green') for x in (6.6,12.8) for z in (-14,-19)]; bx(7.4,13.4,.17,.20,-15.8,-12.2,'red',0,False); bx(7.7,13.1,.20,.21,-15.5,-12.5,'cream',0,False); bx(8.0,12.8,.21,.22,-15.2,-12.8,'red',0,False)
books(); [fix(n,x,WALK,z,a,.95) for n, x, z, a in (('armchair',9,-14.6,PI-.5),('armchair',12,-14.2,PI+.6),('floorlamp',10.5,-15.2,0),('bookpile',13.6,-12.6,.4),('bookpile',6.9,-12.4,1.),('plant',14.8,-19,0),('stepladder',13.9,-21.8,PI),('bookpile',5.2,-21.6,0))]; fix('bookpile',5.4,1.62,-12.2,.3,.9); fix('crateWood',15.2,WALK,-9.4,.1,.8); fix('bench',10.6,WALK,-7.6,PI,.95); fix('newsbox',4.4,WALK,-7.2,0,.95)
# back buildings of the block, the lane and the yard
building(4.6,17,-32.8,-24.6,10,'brickB','trimW',((1.4,2.2,1.5),(5.8,2.4,1.5)),'nw',0,{'w':alley(1,3)},2.7,'stoneD',.8,.3,5,False); building(5,17,-32.8,-24.6,10,'brickB','trimW',((1.4,2.2,1.5),(5.8,2.4,1.5)),'e',0,{},2.7,'stoneD',.8,.3,6,False,core=False)
bx(-13,-9.4,WALK,2.6,-32.8,-32.4,'brickB',.02); bx(-13.1,-9.3,2.6,2.8,-32.9,-32.3,'stone',.03); bx(-13,-12.6,WALK,2.6,-32.8,-29.6,'brickB',.02); bx(-13.1,-12.5,2.6,2.8,-32.9,-29.5,'stone',.03); bx(-13,-12.6,WALK,2.6,-27.2,-24.4,'brickB',.02); bx(-13.1,-12.5,2.6,2.8,-27.3,-24.4,'stone',.03); bx(-6.6,-1,WALK,2.6,-32.8,-32.4,'brickB',.02); bx(-6.7,-1,2.6,2.8,-32.9,-32.3,'stone',.03); bx(-1.4,-1,WALK,2.6,-32.8,-30.4,'brickB',.02)
def dumpster(x, z, yaw=0): 
    P0 = len(OB); w, d = 3.0, 1.7; a, b = (w,d) if not yaw else (d,w); bx(x-a/2,x+a/2,.3,1.75,z-b/2,z+b/2,'green',.06,False); bx(x-a/2-.06,x+a/2+.06,1.6,1.76,z-b/2-.06,z+b/2+.06,'green',.03,False); bx(x-a/2,x+a/2,1.76,1.88,z-b/2,z+b/2,'black',.05,False); solid(x-a/2,x+a/2,0,1.88,z-b/2,z+b/2); [bx(x-a/2+(a if not yaw else 0)*(i+.5)/5-.05,x-a/2+(a if not yaw else a*0)*(i+.5)/5+.05,.35,1.6,z+b/2,z+b/2+.07,'green',.02,False) for i in range(5) if not yaw]; [sphere(.17,x+q*(a/2-.3),.17,z+t*(b/2-.25),'rub',n=8) for q in (-1,1) for t in (-1,1)]; return
dumpster(-3.2,-31.2); dumpster(2.7,-20.2,1); [fix(n,x,WALK,z,a,p) for n, x, z, a, p in (('trashbag',-5.4,-31.4,0,.9),('trashbag',2.6,-17.7,1,.9),('trashcan',2.9,-22.6,0,.9),('trashcan',-.8,-25.2,2,.85),('pallet',-8,-25.8,.1,.8),('parcelBig',.8,-29.6,.3,.85),('parcel',1.0,-28.2,.9,.8),('wheelie',-11.6,-25.4,PI,.85),('wheelie',-10,-25.3,PI,.7),('milkcrate',-1.0,-13.4,.2,.8),('crateWood',3.0,-13.2,.1,.8),('kickscooter',-.9,-16.4,.1,.7),('gascan',3.0,-24.6,2,.5))]
# iron stairs up to the cafe roof, and the terrace on top
ramp(-3.2,-10.2,WALK,5.2,-26.0,-24.6); deck(-12.4,-10.2,5.2,-28.0,-24.6,[(-12.4,-28,-10.2,-28),(-12.4,-28,-12.4,-24.6)]); ramp(-10.2,-4.0,5.2,10.0,-28.0,-26.6); deck(-4.0,-1.8,10.0,-28.0,-24.3,[(-4,-28,-1.8,-28),(-1.8,-28,-1.8,-24.4),(-4.0,-26.5,-4.0,-24.4)]) 
flat(CX0+.4,CX1-.4,CZ0+.4,CZ1-.4,10.05,'woodX'); surf('roof',10.05,-12,-3,-23.4,-11.4); ac(-11.2,10.05,-22.6); solid(-12,-10.4,10,11.1,-23.1,-22.1); [fix(n,x,10.05,z,a,.9) for n, x, z, a in (('parasolBlue',-7.4,-16,0),('deckchairBlue',-9.4,-14.4,.3),('deckchair',-6.0,-13.8,-.3),('topiary',-12.2,-11.3,0),('bushpot',-2.6,-11.3,0),('cat',-4.6,-20.6,2.2),('cooler',-7.9,-13.2,.2),('plant',-12.2,-19.6,0),('grill',-3.2,-17.2,1.4))]
for i in range(9): # bulbs over the terrace
    t = i/8; y = 13.2-1.1*math.sin(PI*t); sphere(.12,-12.4+10*t,y,-17.4,'bulb',n=8)
wire([(-12.4+10*i/8,13.3-1.1*math.sin(PI*i/8),-17.4) for i in range(9)],.02,'black',5,2); [rod((x,10,-17.4),(x,13.3,-17.4),.06,'iron') for x in (-12.4,-2.4)]
for i in range(7): sphere(.11,-1.6+.74*i+.3,7.2-.5*math.sin(PI*i/6),-14.5,'bulb',n=8); sphere(.11,-1.6+.74*i+.3,7.2-.5*math.sin(PI*i/6),-20,'bulb',n=8)
[wire([(-1.6+5.2*i/6,7.3-.5*math.sin(PI*i/6),z) for i in range(7)],.02,'black',5,2) for z in (-14.5,-20)]
# ── north west: hotel, bakery, laundry
building(-64,-49.4,-33,-10.5,19.6,'brickO','stone',((1.5,2.4,1.6),(6.1,2.6,1.6),(10.6,2.6,1.6),(15.1,2.6,1.6)),'nse',0,{'s':stoop(('darkY',),[7.3],2.2)},2.9,'stoneD',1.1,.3,11); hs = Side('s',-64,-49.4,-33,-10.5); r_ = SIGNS['hotel']
for e in (1,-1): zz = -10.5; xx = -50.3; v = [(xx+.12*e,7.4,zz+(1.5 if e < 0 else .2)) if False else (xx+.13*e,y,z) for y, z in ((7.4,-10.3),(7.4,-8.9),(13.6,-8.9),(13.6,-10.3))]; v = v if e < 0 else v[::-1]; quads(v,[(0,1,2,3)],'sign',uv=[(r_[0],r_[1]),(r_[2],r_[1]),(r_[2],r_[3]),(r_[0],r_[3])] if e < 0 else [(r_[0],r_[3]),(r_[2],r_[3]),(r_[2],r_[1]),(r_[0],r_[1])])
bx(-50.42,-50.18,7.3,13.7,-10.35,-8.85,'black',.03,False); hs.bx(5.4,9.2,4.6,4.95,0,2.6,'red',.05); hs.solid(5.4,9.2,4.6,4.95,0,2.6); [rod((-64+u,0,-8.1),(-64+u,4.6,-8.1),.07,'brass') for u in (5.6,9.0)]
building(-49.4,-41,-26,-10.5,10,'plC','stone',((5.8,2.5,1.6),),'nse',2,{'s':shopfront('bakery','orange',2.2,aw=('clothY','clothW')),'n':alley(1,8)},2.6,'stoneD',.5,.25,12)
WX0, WX1 = -41, -31.4
def laundry():
    room(WX0,WX1,-24,-10.5,5.2,'brickG','tileW','tileB',dict(s=[(.7,5.6,.9,3.9,'teal'),(6.4,8.1,.16,3.7)],e=[(3,7,.9,3.9,'teal')],n=[(.8,2.5,.16,3.4)]),'white',art=[('w',4,3.5,1.5,'post2'),('w',9.5,3.5,1.5,'post3')]); building(WX0,WX1,-24,-10.5,14.6,'brickG','stone',((5.9,2.6,1.6),(10.3,2.6,1.6)),'nse',0,{k:(lambda s: [(0,s.W,0,5.2,None)]) for k in 'nse'},2.8,None,.9,.25,14,core=False); solid(WX0,WX1,5.2,14.6,-24,-10.5); s = Side('s',WX0,WX1,-24,-10.5); e = Side('e',WX0,WX1,-24,-10.5)
    for q in (s,e): q.bx(-.1,q.W+.1,5.0,5.25,0,.35,'stone',.04); q.bx(0,q.W,.16,.85,0,.1,'teal',.03); q.bx(0,.5,.16,5.0,0,.14,'teal',.04); q.bx(q.W-.5,q.W,.16,5.0,0,.14,'teal',.04); q.bx(0,q.W,3.95,4.15,0,.16,'teal',.03)
    s.sign('wash',4.8,4.6,.84,.10); [hang(x,4.9,3.7,z,.4,'white') for x in (-38.4,-34) for z in (-14,-20)]; bx(-37.6,-35.2,0,.72,-18.6,-15.4,'cream',.06); bx(-37.7,-35.1,.72,.84,-18.7,-15.3,'teal',.04); surf('washBench',.84,-37.5,-35.3,-18.5,-15.5,3); surf('wash',WALK,-39.6,-32.4,-23,-11.6,4.6); shelves(-32.6,-32,-22.8,-18.6,(2.6,3.7),'white','steel',3.8); surf('washShelf',2.6,-32.6,-32,-22.6,-18.8,1.0)
laundry(); [fix('washer',-39.6,WALK,z,PI/2,.95) for z in (-22.4,-20.9,-19.4,-17.9,-16.4,-14.9)]; fix('stool',-33.4,WALK,-14,0,.8); fix('stool',-34.4,WALK,-20.9,0,.8); fix('plant',-32.4,WALK,-11.6,0,.9); fix('machine',-32.5,WALK,-16.4,PI/2,.95)
hedge(-49,-41.4,WALK,2.0,-32.8,-31.9,1,4); bx(-41.2,-31.2,WALK,2.4,-32.8,-32.4,'brickG',.02); bx(-41.3,-31.1,2.4,2.6,-32.9,-32.3,'stone',.03) if True else None; bx(-31.6,-31.2,WALK,2.4,-32.8,-29.4,'brickG',.02); surf('nwYard',WALK,-48.6,-32,-31.4,-26.4); tree(-45,-29,8,2.8,5); [fix(n,x,WALK,z,a,.8) for n, x, z, a in (('trolley',-39,-25.6,1.2),('drum',-33,-31.2,0),('drum',-34.6,-31.4,0),('tyre',-36.6,-30.8,0),('bicycle',-41.7,-28.6,.1),('parcelBig',-38,-31.2,.2))]
# ── north east: grocer, lane, houses
GX0, GX1 = 35.6, 47.4
def grocer():
    room(GX0,GX1,-25,-10.5,5.2,'plG','cream','tileW',dict(s=[(.7,8.4,.16,3.9),(9.2,10.9,.16,3.6)],w=[(3,6.6,1.0,3.9,'green')],n=[(8.8,10.5,.16,3.4)]),dado='green',art=[('e',4.0,3.2,1.6,'post1'),('e',8.4,3.2,1.6,'post3')]); building(GX0,GX1,-25,-10.5,10,'plG','stone',((5.9,2.5,1.6),),'nsw',2,{k:(lambda s: [(0,s.W,0,5.2,None)]) for k in 'nsw'},2.7,None,.9,.2,21,core=False); solid(GX0,GX1,5.2,10,-25,-10.5); s = Side('s',GX0,GX1,-25,-10.5); w = Side('w',GX0,GX1,-25,-10.5)
    for q in (s,w): q.bx(-.1,q.W+.1,5.0,5.25,0,.35,'stone',.04); q.bx(0,.5,.16,5.0,0,.14,'green',.04); q.bx(q.W-.5,q.W,.16,5.0,0,.14,'green',.04); q.bx(0,q.W,3.95,4.15,0,.16,'green',.03)
    s.sign('grocer',5.9,4.62,.9,.10); awning(s,.5,11.2,4.1,2.1,'clothG','clothW')
    ys = (.35,1.55,2.75); shelves(36.2,46.8,-24.4,-23.5,ys,'woodX','woodY',4.0,'n'); [surf('groc%d'%i,y,36.4,46.6,-24.3,-23.6,1.0) for i, y in enumerate(ys)]
    for z in (-20.6,-17): shelves(38.4,44.6,z,z+1.2,(.35,1.55),'woodX','woodY',1.62); surf('grocT%d'%z,1.62,38.6,44.4,z+.1,z+1.1,2.6); surf('grocM%d'%z,.35,38.6,44.4,z+.1,z+1.1,1.0)
    bx(45.0,46.4,0,1.6,-15.4,-12.6,'darkZ',.05); bx(44.9,46.5,1.6,1.72,-15.5,-12.5,'stone',.03); surf('grocTill',1.72,45.1,46.3,-15.3,-12.7,3); surf('groc',WALK,36.4,44.4,-15.6,-11.4,4.6); surf('grocAisle',WALK,36.6,46.4,-23,-21.2,4.6); [hang(x,4.9,3.7,z,.44,'green') for x in (39,44) for z in (-13.6,-19)]
    for i, x in enumerate((36.8,39.4,42.0)): tb((x+1.0,1.0,-9.4),(2.3,.10,1.5),(.30,0,0),'woodX',.02); [rod((x+u,0,z),(x+u,h,z),.06,'darkY') for u in (.1,1.9) for z, h in ((-10,1.2),(-8.8,.8))]; solid(x-.1,x+2.1,0,.95,-10.1,-8.7)
grocer(); [fix(n,x,1.32,-9.7,0,.95) for n, x in (('crateApples',37.8),('crateOranges',40.4),('crateLettuce',43.0))]; [fix(n,x,WALK,-7.7,a,.85) for n, x, a in (('melon',37,.4),('pumpkin',38.4,0),('pumpkin',39.5,1),('crateApples',41.4,.1),('crateLettuce',43.6,-.1),('milkcrate',45.6,.2),('trolley',47.3,1.5))]
building(51,64,-22,-10.5,14.6,'brickR','stone',((1.5,2.4,1.6),(6.1,2.6,1.6),(10.6,2.6,1.6)),'nsw',0,{'s':stoop(('red','teal','yellow'))},2.8,'stoneD',1.0,.28,25); building(51,64,-33,-24.6,10,'plP','stone',((1.5,2.4,1.6),(6,2.4,1.6)),'nsw',2,{'n':stoop(('navy','green'))},2.7,'stoneD',.7,.28,27); building(35.6,45.4,-33,-28,10,'plB','stone',((1.5,2.4,1.6),(6,2.4,1.6)),'nsew',1,{'n':stoop(('orange',))},2.7,'stoneD',.7,.3,28)
hedge(51.2,63.6,WALK,1.5,-24.4,-23.6,1,8,sol=True) if False else None; surf('neLane',WALK,47.8,50.6,-32,-11.4); surf('neYard',WALK,36,50.4,-27.6,-25.4); [fix(n,x,WALK,z,a,.85) for n, x, z, a in (('trashcan',50.3,-14,0),('trashbag',50.2,-15.5,0),('wheelie',50.2,-20.4,PI/2),('wheelie',50.2,-21.7,PI/2),('bicycle',48.1,-18.4,0),('washer',48.3,-26.6,1.2),('stepladder',49.6,-27.2,.4),('basketball',49.2,-30.4,0))]
# fire escapes on the lane
def escape(s, u0, u1, ys): 
    for i, y in enumerate(ys):
        s.bx(u0,u1,y-.08,y,0,1.3,'iron',.01); [s.rod((u0,y+q,1.3),(u1,y+q,1.3),.03,'iron',5) for q in (.6,1.2)]; [s.rod((u,y,1.3),(u,y+1.2,1.3),.03,'iron',5) for u in (u0,(u0+u1)/2,u1)]; [s.rod((u,y+1.2,0),(u,y+1.2,1.3),.03,'iron',5) for u in (u0,u1)]
        if i+1 < len(ys): [s.rod((u0+.5,y,.5+q),(u1-.5,ys[i+1],.5+q),.045,'iron',5) for q in (0,.55)]; n = 9; [s.bx(u0+.5+(u1-u0-1)*(k+.5)/n-.12,u0+.5+(u1-u0-1)*(k+.5)/n+.12,y+(ys[i+1]-y)*(k+.5)/n,y+(ys[i+1]-y)*(k+.5)/n+.04,.5,1.05,'iron',0) for k in range(n)]
escape(Side('w',51,64,-22,-10.5),3,7.4,(5.9,10.4)); escape(Side('w',SX0,SX1,-24.6,SZ1),7.4,11.6,(5.9,10.4)); escape(Side('e',WX0,WX1,-24,-10.5),8,12.4,(5.9,10.3))
# ── south, middle: the park
def fence(x0, x1, z0, z1, gates=(), step=3.6): # iron railings between brick posts, along x or z
    ax = x1-x0 > z1-z0; L = (x1-x0) if ax else (z1-z0); n = max(1,round(L/step)); P = lambda t: (x0+t,z0) if ax else (x0,z0+t)
    for i in range(n+1):
        t = L*i/n; x, z = P(t)
        if any(a+.3 < t < b-.3 for a, b in gates): continue
        bx(x-.38,x+.38,WALK,2.3,z-.38,z+.38,'brickO',.03); bx(x-.48,x+.48,2.3,2.52,z-.48,z+.48,'stone',.04); sphere(.24,x,2.74,z,'stone',n=12)
    for i in range(n):
        a, b = L*i/n+.38, L*(i+1)/n-.38
        if any(a > p-.5 and b < q+.5 for p, q in gates): continue
        for y in (.5,1.75): p, q = P(a), P(b); rod((p[0],y,p[1]),(q[0],y,q[1]),.045,'iron',6)
        k = int((b-a)/.27); 
        for j in range(k): x, z = P(a+(b-a)*(j+.5)/k); rod((x,.2,z),(x,1.95,z),.028,'iron',4); rod((x,1.95,z),(x,2.12,z),.05,'iron',4,.004)
        p, q = P(a), P(b); solid(min(p[0],q[0])-.06,max(p[0],q[0])+.06,WALK,2.05,min(p[1],q[1])-.06,max(p[1],q[1])+.06)
PX0, PX1, PZ0, PZ1 = PARK; fence(PX0,PX1,PZ0,PZ0,[(10.4,14.4)]); fence(PX0,PX1,PZ1,PZ1,[(10.4,14.4)]); fence(PX0,PX0,PZ0,PZ1,[(7.2,14.4)]); fence(PX1,PX1,PZ0,PZ1,[(7.2,14.4)])
fx_, fz_ = 2, 21.8; disc(fx_,fz_,0,5.6,WALK+.02,'gravel'); [flat(*q,WALK+.015,'gravel') for q in ((.3,3.7,PZ0,17),(.3,3.7,26.6,PZ1),(PX0,-3,20.1,23.5),(7,PX1,20.1,23.5))]
def fountain(x, z): 
    turned([(2.55,0),(2.6,.12),(2.45,.2),(2.45,.75),(2.65,.8),(2.65,1.0),(2.1,1.0),(2.05,.35),(0,.35)],x,WALK,z,'stone',44); disc(x,z,0,2.08,WALK+.78,'water',36); turned([(0,.3),(.55,.3),(.5,.8),(.28,1.0),(.25,1.9),(.4,2.1),(1.25,2.5),(1.35,2.7),(1.2,2.7),(.3,2.45),(.2,3.0),(.55,3.25),(.6,3.35),(.1,3.3),(0,3.8)],x,WALK,z,'stone',30); disc(x,z,0,1.2,WALK+2.62,'water',28); a = 2.6*.72
    for r in ((-2.6,2.6,-1.05,1.05),(-1.05,1.05,-2.6,2.6),(-1.95,1.95,-1.95,1.95)): solid(x+r[0],x+r[1],0,WALK+.98,z+r[2],z+r[3])
    solid(x-.45,x+.45,0,WALK+3.2,z-.45,z+.45)
fountain(fx_,fz_)
for i, (x, z, h, r) in enumerate(((-7.6,13.6,8.6,3.1),(11.6,13.8,8.0,2.9),(-7.4,29.6,8.2,3.0),(11.4,29.8,9.0,3.2),(-3.2,29.0,7.0,2.3))): tree(x,z,h,r,30+i,WALK,i%3)
for i, (x, z, r) in enumerate(((-9.2,17,1.0),(-9.1,26,1.1),(13.2,17,1.1),(13.1,26.6,1.0),(5.4,31.4,1.0),(-1.6,12.2,.9),(5.6,12.2,1.0))): bush(x,z,r,WALK,1,50+i)
swing(9.6,17.6)
slide(-7.2,19.0); disc(-5.4,19.0,0,0.01,.2,'gravel',6)
[fix('bench',x,WALK+.02,z,a,.95) for x, z, a in ((-1.2,18.2,PI*.25+PI),(5.4,18.4,-PI*.25+PI),(-1.3,25.4,-PI*.25),(5.2,25.4,PI*.25))]; surf('parkN',WALK,-9.4,-.4,12.4,16.8); surf('parkE',WALK,4.6,13.4,12.4,16); surf('parkSW',WALK,-9.4,-.4,24.6,31.6); surf('parkSE',WALK,4.4,13.4,24.8,31.6); [fix(n,x,WALK,z,a,.9) for n, x, z, a in (('bin',4.4,13.4,0),('bin',-2,30.8,0),('football',7.6,22.4,0),('pigeon',3.6,16.0,.6),('pigeon',4.6,17.0,2.6),('pigeon',2.4,26.8,4),('kickscooter',-4.8,16.4,1.1),('frog',8.6,28.0,.4),('picnicbasket',7.4,26.6,.3),('birdhouse',-9.6,14.4,0))]
# ── south west: the garage and its yard
WG = (-63,-46,11,26)
def garage():
    x0, x1, z0, z1 = WG; n = Side('n',x0,x1,z0,z1); room(x0,x1,z0,z1,6.2,'brickB','cream','paveG',dict(n=[(1.6,7.0,.16,4.7),(8.6,14.0,.16,4.7),(14.9,16.5,.16,3.6)],e=[(4.0,8.6,.16,4.4)],s=[(2,6,2.4,4.6,'trimW')]),'corr',art=[('w',10,4,1.7,'post1')]); building(x0,x1,z0,z1,7.4,'brickB','trimW',(),'nsew',0,{k:(lambda s: [(0,s.W,0,6.2,None)]) for k in 'nsew'},3,None,.6,0,33,False,core=False); solid(x0,x1,6.2,7.4,z0,z1)
    n.sign('garage',8.5,5.75,1.05,.10); [n.bx(a,b,4.1,4.7,-.5,-.1,'corr',.02) for a, b in ((1.6,7.0),(8.6,14.0))]; e = Side('e',x0,x1,z0,z1); e.bx(4,8.6,3.8,4.4,-.5,-.1,'corr',.02); [n.bx(a-.2,a,.16,4.9,0,.12,'yellow',.02) for a in (1.6,8.6)]; [n.bx(a,a+.2,.16,4.9,0,.12,'yellow',.02) for a in (7.0,14.0)]
    # car on a lift, tool wall, benches
    car('hatch','cMint',-51.4,18.4,0,2.0,'pl3'); [bx(-51.4+s*1.9-.16,-51.4+s*1.9+.16,0,4.4,18.0,18.6,'blue',.04) for s in (-1,1)]; [bx(-51.4+s*1.3-.45,-51.4+s*1.3+.45,2.0,2.2,z,z+.4,'yellow',.02,False) for s in (-1,1) for z in (17,19.4)]
    for a in ((-62.4,-55,24.0,25.4),): bx(a[0],a[1],1.35,1.5,a[2],a[3],'woodX',.03); [bx(x,x+.16,0,1.35,z,z+.16,'darkY',.02,False) for x in (a[0]+.1,a[1]-.3) for z in (a[2]+.1,a[3]-.3)]; bx(a[0]+.1,a[1]-.1,.4,.5,a[2]+.1,a[3]-.1,'woodX',.02); surf('garBench',1.5,a[0]+.2,a[1]-.2,a[2]+.1,a[3]-.1,3); surf('garUnder',.5,a[0]+.4,a[1]-.4,a[2]+.2,a[3]-.2,.82)
    bx(-62.4,-56,2.6,4.6,25.36,25.44,'woodX',.01,False); R = random.Random(4); [bx(x,x+.10,3.2,3.2+h,25.28,25.36,c,.02,False) for x, h, c in [(-62+i*.42,R.uniform(.5,1.2),R.choice(('steel','red','yellow','steel'))) for i in range(13)]]; shelves(-62.5,-61.7,12,20,(.4,1.6,2.8),'steel','steel',3.9); [surf('garSh%d'%i,y,-62.4,-61.8,12.2,19.8,1.1) for i, y in enumerate((.4,1.6,2.8))]; surf('garage',WALK,-60.6,-54.6,12,23,5.8); surf('garage2',WALK,-49,-46.8,20.4,25,5.8); [hang(x,6.0,4.6,z,.5,'steel') for x in (-58.6,-50) for z in (14.6,21.6)]
garage(); [fix(n,x,WALK,z,a,.9) for n, x, z, a in (('tyres',-60.4,22.8,0),('tyres',-47.4,12.4,0),('drum',-53.8,24.8,0),('drum',-52.4,25,0),('gascan',-54.8,13,1),('toolbox',-53.6,17.4,1.2),('extinguisher',-46.9,20.0,-PI/2),('stool',-58,22.6,0),('paintcan',-49.4,24.9,0),('machine',-47.0,24.3,-PI/2+PI))]
fence(-63,-46.4,33,33,[(6.6,13.4)],4.15); surf('yard',WALK,-62,-33,27.4,32.4); surf('yard2',WALK,-44.6,-32.6,12,26); car('pickup','cRed',-40.4,15.4,.35,WALK,'pl2'); car('van','cWhite',-37.0,28.4,PI/2+.05,WALK,'pl1')
bx(-31.8,-31.4,WALK,2.2,10.6,17,'corrB',.02); bx(-31.8,-31.4,WALK,2.2,24,33,'corrB',.02); [bx(-31.95,-31.25,WALK,2.4,z-.15,z+.15,'steel',.02) for z in (10.6,17,24,28.5,33)]; bx(-45.6,-41.6,WALK,2.2,32.8,33.2,'corrB',.02); bx(-36,-31.4,WALK,2.2,32.8,33.2,'corrB',.02)
[fix(n,x,WALK,z,a,.9) for n, x, z, a in (('tyres',-44.8,31.4,0),('tyres',-43.2,31.6,0),('tyre',-43.8,29.8,0),('drum',-33,25,0),('drum',-33,26.4,0),('drum',-34.4,25.2,0),('pallet',-44.6,24.6,.1),('pallet',-44.4,22.4,.05),('crateWood',-33.2,12.2,.1),('crateWood',-33.4,14.2,.3),('washer',-33.2,31.6,-PI/2),('barrier',-44,12.2,.1),('cone',-42.4,20.6,0),('cone',-38,20.8,0),('trolley',-45,18.6,1.4),('kennel',-60.8,29.6,PI/2),('toolbox',-39,18.6,.3),('parcelBig',-34,17.6,.4))]
tree(-59,31,7.6,2.7,71,WALK,2)
# ── south east: market square
building(57.4,64,10.8,33,14.6,'plO','stone',((5.8,2.6,1.6),(10.3,2.6,1.6)),'nsw',1,{'w':lambda s: shopfront('pizza','red',5,aw=None)(s)},2.8,'stoneD',1.0,.35,41)
def stall(x, z, a, b, k='x'): # table with a striped roof
    w, d = (4.4,2.0) if k == 'x' else (2.0,4.4); bx(x-w/2,x+w/2,1.3,1.42,z-d/2,z+d/2,'woodX' if k == 'x' else 'woodZ',.03); solid(x-w/2,x+w/2,.0,1.42,z-d/2,z+d/2) if False else None; [rod((x+p*(w/2-.08),0,z+q*(d/2-.08)),(x+p*(w/2-.08),3.4+(.5 if (q < 0 if k == 'x' else p < 0) else 0),z+q*(d/2-.08)),.06,'darkY') for p in (-1,1) for q in (-1,1)]; [solid(x+p*(w/2-.08)-.07,x+p*(w/2-.08)+.07,0,3.4,z+q*(d/2-.08)-.07,z+q*(d/2-.08)+.07) for p in (-1,1) for q in (-1,1)]
    n = 7; L = 4.8/n
    for i in range(n):
        c = a if i%2 == 0 else b; p, q = -2.4+i*L, -2.4+(i+1)*L; f = (lambda u, v, y: (x+u,y,z+v)) if k == 'x' else (lambda u, v, y: (x+v,y,z+u)); vs = [f(p,-1.25,4.0),f(q,-1.25,4.0),f(q,1.35,3.35),f(p,1.35,3.35),f(q,1.36,3.0),f((p+q)/2,1.36,2.9),f(p,1.36,3.0)]; vs += [(u,v-.03,w_) for u,v,w_ in vs]; F = [(0,3,2,1),(3,6,5,4,2),(7,8,9,10),(10,9,11,12,13)]; quads(vs, F if k == 'x' else [t[::-1] for t in F], c)
    solid(x-(2.4 if k == 'x' else 1.3),x+(2.4 if k == 'x' else 1.3),3.3,3.9,z-(1.3 if k == 'x' else 2.4),z+(1.3 if k == 'x' else 2.4)); bx(x-w/2+.1,x+w/2-.1,.35,.42,z-d/2+.1,z+d/2-.1,'woodX' if k == 'x' else 'woodZ',.02); [quads([(u,1.3,v),(u2,1.3,v2),(u2,.5,v2),(u,.5,v)],[(3,2,1,0)] if e > 0 else [(0,1,2,3)],a) for e in (1,) for (u,v,u2,v2) in (((x-w/2,z+d/2+.01,x+w/2,z+d/2+.01) if k == 'x' else (x+w/2+.01,z+d/2,x+w/2+.01,z-d/2)),)]
    surf('stall%d'%round(x*10+z),1.42,x-w/2+.1,x+w/2-.1,z-d/2+.1,z+d/2-.1,1.6); surf('stallU%d'%round(x*10+z),.42,x-w/2+.3,x+w/2-.3,z-d/2+.2,z+d/2-.2,.8)
for q in ((40,14.2,'clothR','clothW'),(46.4,14.2,'clothB','clothW'),(52.4,14.2,'clothY','clothW'),(40,21.4,'clothG','clothW'),(46.4,21.4,'clothR','clothY'),(40,28.6,'clothB','clothW'),(46.4,28.6,'clothG','clothY')): stall(*q)
surf('market1',WALK,38,55.6,16.2,19); surf('market2',WALK,38,52,23.4,26.2); surf('market3',WALK,50,56,20,32); surf('market4',WALK,37,56,30.6,32.4); tree(53.4,27.4,8.6,3.0,77,WALK,1); bx(51.9,54.9,WALK,.75,25.9,28.9,'stone',.05); flat(52.2,54.6,26.2,28.6,.76,'dirt'); fix('bench',53.4,WALK,30.2,PI,.9)
for x in (37,55.6):
    for z in (11.4,32.4): rod((x,0,z),(x,6.4,z),.09,'iron'); solid(x-.1,x+.1,0,6.4,z-.1,z+.1)
for a, b in (((37,11.4),(55.6,32.4)),((55.6,11.4),(37,32.4)),((37,11.4),(55.6,11.4)),((37,32.4),(55.6,32.4))): pts = [(a[0]+(b[0]-a[0])*i/14,6.3-1.2*math.sin(PI*i/14),a[1]+(b[1]-a[1])*i/14) for i in range(15)]; wire(pts,.02,'black',5,1); [sphere(.12,p[0],p[1]-.12,p[2],'bulb',n=8) for p in pts[1:-1]]
[fix(n,x,WALK,z,a,.9) for n, x, z, a in (('arcade',57.0,13.0,-PI/2),('menuboard',56.3,17.6,-PI/2),('parasolBlue',51.2,24.2,0),('cafeTable',51.2,22.2,0),('cafeChair',52.4,22.2,-PI/2),('cafeChair',50,22.2,PI/2),('boombox',44,25,.4),('sunflowers',37.4,24.8,0),('potDaisy',38.0,25.6,0),('potPink',37.4,26.4,0),('gnome',50.4,31.6,.3),('parcelBig',49.6,12.4,.1),('pallet',43.2,11.8,.1))]
# ── the far sides of the back streets, and what you see past the ends of the map
def rowof(z0, z1, side, seed): # houses in a row
    R = random.Random(seed); x = -OUT; i = 0; kinds = [('brickR','stone',0),('plC','stone',2),('brickO','stone',1),('brickT','stone',0),('plB','stone',2),('brickB','trimW',1),('plG','stone',2),('brickG','stone',0)]; shops = ['flowers','barber','records','toys','bakery','wash']; cols = ['pink','navy','plum','red','orange','teal']
    while x < OUT-6:
        w = min(R.choice((9.6,11.4,12.6,14.2)), OUT-x); w = OUT-x if OUT-x-w < 7 else w; m, t, st = kinds[(i*3+seed)%8]; far = x+w < -X-2 or x > X+2; h, fl = R.choice(((10,((1.5,2.4,1.6),(6,2.4,1.6))),(14.6,((1.5,2.4,1.6),(6.1,2.6,1.6),(10.6,2.6,1.6))),(14.6,((1.5,2.4,1.6),(6.1,2.6,1.6),(10.6,2.6,1.6))))); pl = {}
        if not far: pl[side] = shopfront(shops[i%6],cols[i%6],None,aw=(R.choice(('clothR','clothB','clothG','clothY')),'clothW')) if i%2 else stoop((R.choice(('red','green','navy','teal','yellow')),) if w < 12 else ('green','red'))
        building(x,x+w,z0,z1,h,m,t,fl,side,st,pl,2.8,'stoneD',R.choice((.5,1.0)),.28,i+seed*9,not far); 
        if R.random() < .5: ac(x+w*.4,h+.02,(z0+z1)/2)
        if R.random() < .4: tx = x+w*.7; tz = (z0+z1)/2; [rod((tx+p,h,tz+q),(tx+p*.8,h+2,tz+q*.8),.08,'darkY') for p in (-.9,.9) for q in (-.9,.9)]; turned([(0,2),(1.3,2),(1.3,4.4),(1.4,4.4),(0,5.6)],tx,h,tz,'darkY',14)
        x += w; i += 1
rowof(-58,-47,'s',1); rowof(47,58,'n',2)
for sg in (-1,1): # streets go on a little past the edge, then trees
    xa, xb = (X,OUT) if sg > 0 else (-OUT,-X)
    for (z0,z1), sd, m in (((-33,-10.5),('n','s'),'brickO' if sg > 0 else 'plB'),((10.6,33),('n','s'),'brickT' if sg > 0 else 'brickR')): building(xa,xb,z0,z1,14.6,m,'stone',((1.5,2.4,1.6),(6.1,2.6,1.6),(10.6,2.6,1.6)),sd+(('w',) if sg > 0 else ('e',)),0,{},2.9,'stoneD',1.0,.25,60+sg,False)
    for z in (0,-40,40): [bx(sg*(X+2.0)-.1,sg*(X+2.0)+.1,.9,1.35,z-w,z+w,'white',.02,False) for w in (5,)]; [bx(sg*(X+2.0)-.12,sg*(X+2.0)+.12,.9,1.35,z-5+i*1.25,z-4.4+i*1.25,'red',.02,False) for i in range(8)]; [bx(sg*(X+2)-.4,sg*(X+2)+.4,0,.9,z+q-.1,z+q+.1,'darkY',.02,False) for q in (-4.4,0,4.4)]; [tree(sg*(OUT+3+(i%2)*3),z-7+i*5,10+i%3,4.2,90+i+int(z),0,i%3,n=120,col=False) for i in range(4)]
    car('sedan','cBlue' if sg > 0 else 'cGreen',sg*76,3.2*sg,-sg*PI/2,0); solid(sg*(X+.2),sg*(X+1.2),0,40,-Z-12,Z+12)
solid(-X-2,X+2,0,40,-48.2,-47) if False else None; [solid(-X-2,X+2,0,40,s*47.05,s*48.2) for s in (-1,1)]
quads([(-190,-.4,-150),(190,-.4,-150),(190,-.4,150),(-190,-.4,150)],[(3,2,1,0)],'grass')
# ── street furniture
for x, z, dx, dz in ((-33.4,-7.0,0,1),(-46,-7,0,1),(-60,-7,0,1),(-39.6,7,0,-1),(-54,7,0,-1),(-3,7,0,-1),(13,7,0,-1),(2,-7,0,1),(17,-7.2,0,1) if False else (15.6,-7,0,1),(37,-7,0,1) if False else (49.4,-7,0,1),(62,-7,0,1),(41,7,0,-1),(55,7,0,-1),(-16.2,-28,-1,0),(-28,-20,1,0),(-28,20,1,0),(-16.2,28,-1,0),(20.2,-24,1,0),(32,-16,-1,0),(20.2,16,1,0),(32,24,-1,0),(-46,-35.2,0,-1),(6,-35.2,0,-1),(48,-35.2,0,-1),(-46,35.2,0,1),(4,35.2,0,1),(44,35.2,0,1)): lamppost(x,z,dx,dz)
for x, z, d in ((-28,-7.2,(-1,0)),(-16,7.2,(1,0)),(20,-7.2,(-1,0)),(32,7.2,(1,0))): trafficlight(x,z,*d,on=0)
for x, z, d in ((-16,-7.2,(0,-1)),(-28,7.2,(0,1)),(32,-7.2,(0,-1)),(20,7.2,(0,1))): trafficlight(x,z,*d,on=2)
def nameplate(x, z, a, b): 
    rod((x,0,z),(x,4.4,z),.07,'iron'); solid(x-.09,x+.09,0,4.4,z-.09,z+.09); r = SIGNS[a]
    for e in (1,-1): quads([(x-.8*e,3.9,z+.03*e),(x+.8*e,3.9,z+.03*e),(x+.8*e,4.3,z+.03*e),(x-.8*e,4.3,z+.03*e)],[(0,1,2,3)],'sign',uv=[(r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3])]); q = SIGNS[b]; quads([(x+.03*e,3.45,z+.8*e),(x+.03*e,3.45,z-.8*e),(x+.03*e,3.85,z-.8*e),(x+.03*e,3.85,z+.8*e)],[(0,1,2,3)],'sign',uv=[(q[0],q[1]),(q[2],q[1]),(q[2],q[3]),(q[0],q[3])])
nameplate(-14.4,-7.0,'st1','st2'); nameplate(34,7.4,'st1','st3')
def busstop(x, z): # glass shelter
    [rod((x+p,0,z+q),(x+p,3.4,z+q),.07,'iron') for p in (-2.4,2.4) for q in (-.8,.8)]; bx(x-2.7,x+2.7,3.4,3.55,z-1.1,z+1.1,'teal',.04); quads([(x-2.4,.4,z+.82),(x+2.4,.4,z+.82),(x+2.4,3.2,z+.82),(x-2.4,3.2,z+.82)],[(0,1,2,3)],'pane',glass=True); solid(x-2.4,x+2.4,0,3.4,z+.78,z+.86); bx(x-2.0,x+2.0,.85,.97,z+.2,z+.7,'woodX',.03); r = SIGNS['post2']; bx(x-2.46,x-2.34,.4,3.2,z-.8,z+.8,'iron',.02); [quads([(x-2.4+.065*e,.6,z+.7*e),(x-2.4+.065*e,.6,z-.7*e),(x-2.4+.065*e,3.0,z-.7*e),(x-2.4+.065*e,3.0,z+.7*e)],[(0,1,2,3)],'sign',uv=[(r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3])]) for e in (1,-1)]
busstop(-37,8.2) if False else busstop(-52,8.6)
[Side('w',WX0,WX1,-24,-10.5).N and None]; [Side(k,*q).sign(n,u,2.2,1.9,.02,None,.02,'trimW') for k, q, n, u in (('e',(-64,-49.4,-33,-10.5),'post1',3),('n',(4.6,17,-32.8,-24.6),'post3',1.0),('w',(4.6,17,-32.8,-24.6),'post2',4.6),('e',(WX0,WX1,-24,-10.5),'post3',1.2))]
rb = SIGNS['board']; bx(6,11.2,16.4,23.4,-14.1,-13.9,'black',.03,False); quads([(6.1,16.5,-13.89),(11.1,16.5,-13.89),(11.1,23.3,-13.89),(6.1,23.3,-13.89)],[(0,1,2,3)],'sign',uv=[(rb[0],rb[1]),(rb[2],rb[1]),(rb[2],rb[3]),(rb[0],rb[3])]); [rod((x,15,-15.4),(x,20,-14.1),.08,'iron') for x in (6.6,10.6)]; [rod((x,15,-14),(x,16.4,-14),.1,'iron') for x in (6.6,8.6,10.6)]
# cars at the kerb
car('sedan','cTaxi',-8.6,4.6,-PI/2,0,'pl1',True); car('hatch','cBlue',6.4,4.7,-PI/2,0,'pl2'); car('sedan','cRed',14,4.6,-PI/2,0,'pl3'); car('hatch','cMint',-42,-4.6,PI/2,0,'pl1'); car('sedan','cWhite',42,-4.6,PI/2,0,'pl2'); car('sedan','cTaxi',29.4,17.4,0,0,'pl3',True); car('hatch','cRed',-18.8,-20.4,PI,0,'pl1'); car('van','cWhite',-25.4,17,0,0,'pl2'); car('pickup','cGreen',22.8,-20.4,PI,0,'pl2'); car('sedan','cBlue',50,4.6,-PI/2,0,'pl1'); car('hatch','cTaxi',-4,-42.4,PI/2,0,'pl3'); car('sedan','cMint',42,42.4,-PI/2,0,'pl2'); car('van','cBlue',-50,-37.6,-PI/2,0,'pl1'); car('hatch','cWhite',8.6,37.6,PI/2,0,'pl1'); car('pickup','cBlue',-10.6,42.3,-PI/2,0,'pl3')
# road works on Button Street
flat(22.4,25.0,24.6,28.4,.014,'dirt'); [fix(n,x,.0,z,a,.95) for n, x, z, a in (('barrier',23.7,23.4,0),('barrier',23.7,29.6,PI),('cone',21.8,24.4,0),('cone',25.6,24.2,0),('cone',25.7,26.6,0),('cone',21.8,28.8,0),('wheelbarrow',24.4,31.2,.5))]
# props that belong at a certain spot
[fix(n,x,WALK,z,a,p) for n, x, z, a, p in (('hydrant',-15.2,-6.9,0,.95),('hydrant',34.0,-6.9,0,.95),('hydrant',-32.4,7.0,PI,.95),('hydrant',18.4,33.4,PI,.8),('mailbox',18.4,-6.9,0,.95),('mailbox',-30.2,-7.0,0,.9),('phonebox',-15.4,8.4,PI,.95),('phonebox',33.6,-9.4,0,.95),('newsbox',5.6,-7.2,0,.9),('newsbox',-31.6,-7.1,0,.8),('stopsign',-16.2,-34.9,PI,.9),('stopsign',32.2,-34.9,PI,.9),('stopsign',-28.0,34.9,0,.9),('stopsign',20.0,34.9,0,.9),('walksign',-14.0,7.0,PI,.9),('walksign',18.0,7.0,PI,.9),('walksign',-30.6,-6.7,0,.85),('walksign',34.9,-6.7,0,.85),('bin',-3.4,-7.0,0,.95),('bin',11.9,7.0,PI,.95),('bin',-44,-7.0,0,.9),('bin',47.6,7.0,PI,.9),('bin',-56,7.0,PI,.9),('bench',-7.0,8.6,0,.95),('bench',8,8.8,0,.95),('bench',-57.4,-7.9,PI,.9),('bench',60,8.6,0,.85),('bicycle',14.4,-9.2,PI/2,.85),('bicycle',-46.6,-9.4,PI/2,.8),('machine',-40.2,-9.8,0,.9),('suitcase',-55.4,-8.4,.2,.85),('suitcase',-54.2,-8.0,-.3,.7),('skateboard',35.6,9.4,1.2,.8),('cat',-17.0+2.4,-11.6,1.6,.7),('pigeon',-9,7.4,.3,.8),('pigeon',12.6,-8.2,2,.8),('pigeon',43,8.9,1,.8),('planter',9.6,-9.7+.2,0,.0),('boombox',-29.6,9.2,.5,.6),('trashcan',34.2,31.4,0,.85),('trashbag',35.3,32.2,0,.85),('trashbag',-14.8,34.4,0,.8))]
[fix('meter',x,WALK,6.7,PI,.95) for x in (-5,3.2,10.4,17.2)]; [fix('meter',x,WALK,-6.7,0,.9) for x in (-45,-38.6,39,45.4)]; [fix('bollard',x,WALK,z,0,.96) for x, z in ((-14.0,-6.6),(-12.4,-6.6),(-10.8,-6.6),(-17.4+.9,-8.6),(-16.5,-10.2),(36.4,-6.6),(38,-6.6),(39.6+.8,-6.6),(35.9,7.0),(37.5,7.0),(44,7.0),(18.6,8.6),(18.6,10.2),(-31.2+.8,8.6))]
for i, (x, z) in enumerate(((-36,-8.0),(-52.6,-8.0),(12.8,-8.0),(47.6+7,-8.0),(-34.6,8.0),(-45,8.0),(-12.4,34.2),(10,34.4),(38,34.2),(52,34.4),(-40,-34.2),(-58,-34.2),(12,-34.2),(40,-34.4),(58,-34.2))): bx(x-.95,x+.95,WALK-.05,WALK+.02,z-.95,z+.95,'dirt',.01,False); tree(x,z,7.4+(i*7%4)*.4,2.5+(i%3)*.2,100+i,WALK,i%3,n=190)
for i, (x, z) in enumerate(((-58,-46),(-38,-46),(-8,-46),(14,-46),(40,-46),(58,-46),(-56,46),(-30,46),(0,46),(24+13,46),(56,46))): bush(x,z,.9,WALK,1,200+i); fix(('planter','bushpot','planterPink','bench')[i%4],x+4,WALK,z*1.0,0 if z > 0 else PI,.85)
for i, (n, x0, x1, z0, z1) in enumerate((('walkN1',-62,-32,-9.8,-7.4),('walkN2',-12,16,-9.9,-7.2),('walkN3',36,62,-8.6,-7.2),('walkS1',-62,-32,7.4,10),('walkS2',-13,17,7.4,10.4),('walkS3',36,62,7.4,10.2),('walkA1',-30.6,-28,-31,-11),('walkA2',-16.2,-13.6,-31,-25) ,('walkA3',-30.6,-28.4,11,33),('walkA4',-16,-11.4,11,33),('walkB1',17.6,20.2,-32,-11),('walkB2',32,35,-32,-11),('walkB3',15.4,20.2,11,33),('walkB4',32,36,11,33),('walkN4',-62,62,-46.6,-44.8),('walkS4',-62,62,44.8,46.6),('walkN5',-62,-32,-35.4,-33.4),('walkN6',-12,16,-35.4,-33.4),('walkN7',36,62,-35.4,-33.4),('walkS5',-62,-32,33.6,35.4),('walkS6',-12,16,33.6,35.4),('walkS7',36,62,33.6,35.4))): surf(n,WALK,x0,x1,z0,z1)
[surf(n,WALK,*q) for n, q in (('lane',(-1.2,3.2,-24,-11.4)),('court',(-12.2,-1.6,-31.6,-28.4)))]; [ivy(Side(k,*q),a,b,y0,y1,s,n) for k, q, a, b, y0, y1, s, n in (('e',(CX0,CX1,CZ0,CZ1),1,9,1.0,9.2,1,230),('w',(51,64,-22,-10.5),8.4,11.4,.6,11,2,170),('s',(57.4,64,10.8,33),.5,5,.6,9,3,120),('n',(-49.4,-41,-26,-10.5),2,7.6,.4,7,4,170))]
SPAWN = dict(seek=[[-22,0,-1.6],[-22,0,1.6],[-24.6,0,0],[-19.4,0,0]], hide=[[2,WALK,14],[9,WALK,8.6],[-6,WALK,9.4],[-38,WALK,-9],[41,WALK,-8],[45,WALK,18],[24,0,8],[-48,WALK,29.8],[12,WALK,-35],[-1,0,2.4],[50,WALK,24],[-34,0,2]])
finish('street',[X,48,16],SPAWN,low=dict(grass=.55,roof=.35,asph=.8,brickR=.62,brickB=.62,brickO=.62,brickT=.62,brickG=.62,plC=.62,plG=.62,plB=.62,plP=.62,plO=.62,sign=.4,leafcore=.6,hedge=.6,iron=.7,cGlass=.5,black=.5),extra=dict(lobby=dict(at=[-12,13,26],sway=16,look=[-4,3,-8]),eye=[2,6,-1],lawnY=WALK,mown=[[.3,3.7,11,17],[.3,3.7,26.6,32.6],[-10.4,-3,20.1,23.5],[7,14.4,20.1,23.5]],mownR=[[2,21.8,5.6]]))
