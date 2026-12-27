# Around Wowmart: car park, vehicles, petrol station, garden center, tyre shop, yard, roof. Runs inside mart.py.
SIGNS['snail'] = SIGNS['logoTall']; VEH = []; sun_ = None
def wheel(x, y, z, r, w=.42, s=1, m='chrome'): # rubber with a rim, looking to side s
    for pr, mm, n in (([(0,w*.35),(r*.52,w*.35),(r*.60,w*.48),(r*.80,w*.52),(r*.97,w*.42),(r,w*.2),(r,-w*.2),(r*.97,-w*.42),(r*.7,-w*.5),(0,-w*.5)],'tyre',22),([(0,w*.52),(r*.14,w*.52),(r*.2,w*.40),(r*.48,w*.36),(r*.56,w*.50),(r*.56,w*.2)],m,16)): o = turned(pr,0,0,0,mm,n); o.data.transform(Matrix.Rotation(s*PI/2,4,'Y')); o.location = g(x,y,z)
def pic(n, s, x, y, z, h, w=None, crop=(0,1,0,1)): face(n,'e' if s > 0 else 'w',x,y,z,h,w,'sign',crop)
def lights(W, y, zf, zr, yr=None): 
    for s in (-1,1): sphere(.22,s*W*.36,y,zf,'lampW',(1.2,.8,.5),12); bx(s*W*.40-.22,s*W*.40+.22,(yr or y)-.14,(yr or y)+.14,zr-.03,zr+.05,'lampR',.03,False)
def bus():
    W = 3.3; bx(-W/2,W/2,.75,4.5,-4.6,7.6,'busY',.28,False,2); bx(-W/2+.15,W/2-.15,.75,2.35,-7.3,-4.5,'busY',.3,False,2); bx(-W/2-.02,W/2+.02,2.72,3.74,-3.6,7.2,'cGlass',.05,False); [bx(s*(W/2+.03)-.02,s*(W/2+.03)+.02,2.66,3.80,z-.07,z+.07,'busY',0,False) for s in (-1,1) for z in np.arange(-3.6,7.3,1.2)]
    bx(-W/2+.25,W/2-.25,2.6,3.9,-4.66,-4.56,'cGlass',.04,False); bx(-W/2+.35,W/2-.35,2.8,3.8,7.55,7.64,'cGlass',.04,False); [bx(-W/2-.03,W/2+.03,y,y+.10,-4.5,7.5,'black',0,False) for y in (1.25,1.75,2.4)]; [pic('bus',s,s*(W/2+.05),2.08,1.4,.52) for s in (-1,1)]; bx(-W/2+.1,W/2-.1,.55,1.0,-7.45,-7.25,'black',.05,False); bx(-W/2+.1,W/2-.1,.55,1.0,7.55,7.75,'black',.05,False); bx(-.95,.95,1.1,2.0,-7.36,-7.28,'black',.03,False); lights(W,1.55,-7.32,7.66,2.2)
    [(sphere(.17,s*.95,4.25,z,'lampR',(1,1,.6),10), sphere(.17,s*1.35,4.25,z,'lampO',(1,1,.6),10)) for s in (-1,1) for z in (-4.62,7.62)]; [wheel(s*1.45,.72,z,.72,.5,s,'cSilver') for s in (-1,1) for z in (-5.7,4.3)]; tb((-W/2-.25,2.2,-3.2),(.5,.62,.05),(0,0,0),'lampR',.05,False); [bx(s*1.75-.08,s*1.75+.08,2.8,3.5,-5.1,-4.95,'black',.03,False) for s in (-1,1)]
    solid(-W/2,W/2,.5,4.5,-4.6,7.6); solid(-W/2+.15,W/2-.15,.5,2.35,-7.4,-4.6); return (W,4.5,15.1)
def rv():
    W = 3.3; bx(-W/2,W/2,.8,4.7,-4.0,5.4,'white',.3,False,2); bx(-W/2,W/2,3.1,4.6,-5.4,-3.8,'white',.35,False,2); bx(-W/2+.1,W/2-.1,.75,2.1,-6.0,-3.9,'white',.3,False,2); bx(-W/2+.2,W/2-.2,2.05,3.1,-4.8,-3.95,'cGlass',.12,False); [pic('rv',s,s*(W/2+.012),2.0,.9,1.1,8.2) for s in (-1,1)]
    for s in (-1,1): [bx(s*(W/2+.01)-.02,s*(W/2+.01)+.02,2.75,3.65,z-.65,z+.65,'cGlass',.02,False) for z in (-2.2,.3,2.9)]; [bx(s*(W/2+.03)-.02,s*(W/2+.03)+.02,y,y+.06,z-.72,z+.72,'chrome',0,False) for z in (-2.2,.3,2.9) for y in (2.68,3.66)]
    bx(W/2-.02,W/2+.04,.95,3.4,3.9,4.9,'cream',.02,False); rod((-W/2-.06,4.45,-3),(-W/2-.06,4.45,3.6),.13,'teal',8); bx(-1.0,.2,4.7,5.15,-1.4,0,'white',.1,False); bx(-W/2+.1,W/2-.1,.5,.95,-6.15,-5.9,'chrome',.06,False); bx(-W/2+.1,W/2-.1,.5,.95,5.35,5.5,'chrome',.05,False); lights(W,1.4,-6.02,5.42,1.5); [wheel(s*1.42,.66,z,.66,.5,s) for s in (-1,1) for z in (-4.7,3.0)]; wheel(0,2.6,5.55,.62,.3,1,'white') if False else None; [rod((.6+q*.5,1.2,5.5),(.6+q*.5,4.9,5.5),.04,'chrome',5) for q in (0,1)]; [rod((.6,1.5+i*.45,5.5),(1.1,1.5+i*.45,5.5),.035,'chrome',5) for i in range(8)]
    solid(-W/2,W/2,.5,4.7,-4.0,5.5); solid(-W/2,W/2,3.1,4.6,-5.4,-4); solid(-W/2+.1,W/2-.1,.5,2.1,-6.1,-4); return (W,5.1,11.6)
def foodtruck():
    W = 3.2; bx(-W/2,W/2,.8,4.6,-2.8,4.6,'orange',.2,False,2); bx(-W/2+.05,W/2-.05,.8,3.0,-4.6,-2.7,'orange',.4,False,2); bx(-W/2+.2,W/2-.2,2.0,2.95,-4.65,-3.2,'cGlass',.2,False); [pic('food',s,s*(W/2+.012),3.0 if s < 0 else 1.55,1.0 if s < 0 else 1.0,2.2 if s < 0 else 1.3) for s in (-1,1)]
    bx(W/2-.01,W/2+.03,2.35,3.7,-.8,3.0,'lit',0,False); tb((W/2+.75,3.95,1.1),(1.6,.08,4.0),(0,0,-.28),'yellow',.02,False); bx(W/2,W/2+.5,2.2,2.3,-.9,3.1,'steel',0,False); [turned([(0,0),(.10,0),(.12,.26),(0,.26)],W/2+.25,2.3,z,('fRed','fYel','fLime')[i],10) for i, z in enumerate((-.4,-.1,.2))]; sphere(.55,0,5.0,1.4,'fYel',(1.5,.9,.7),16); [sphere(.16,q*.24,5.35,1.4+.2*(q%2),('fRed','fLime','lettuce')[q%3],(1,1,1),8) for q in range(-2,3)]
    bx(-W/2+.1,W/2-.1,.5,.95,-4.75,-4.5,'chrome',.06,False); bx(-W/2+.1,W/2-.1,.5,.95,4.55,4.7,'chrome',.05,False); lights(W,1.4,-4.62,4.62,1.5); [wheel(s*1.38,.64,z,.64,.48,s) for s in (-1,1) for z in (-3.3,2.9)]; solid(-W/2,W/2,.5,4.6,-2.8,4.7); solid(-W/2,W/2,.5,3.0,-4.7,-2.8); return (W,5.5,9.4)
def truck():
    W = 3.3; bx(-W/2,W/2,1.15,5.2,-2.4,6.4,'white',.08,False); [pic('trailer',s,s*(W/2+.012),3.2,2.0,2.35) for s in (-1,1)]; [bx(-W/2-.02,W/2+.02,y,y+.12,-2.42,6.42,'cSilver',0,False) for y in (1.12,5.1)]; [bx(q-.02,q+.02,1.3,5.0,6.4,6.45,'black',0,False) for q in (0,)]; [rod((q,1.4,6.48),(q,4.9,6.48),.04,'chrome',5) for q in (-.5,.5)]
    bx(-W/2+.15,W/2-.15,.8,3.7,-4.6,-2.6,'cBlue',.35,False,2); bx(-W/2+.3,W/2-.3,2.2,3.3,-4.72,-4.4,'cGlass',.12,False); [bx(s*(W/2-.13)-.02,s*(W/2-.13)+.02,2.2,3.2,-4.1,-3.0,'cGlass',.02,False) for s in (-1,1)]; bx(-W/2+.2,W/2-.2,3.7,4.7,-4.0,-2.5,'cBlue',.3,False,2); bx(-1.1,1.1,1.1,1.9,-4.68,-4.6,'black',.03,False); [bx(-1.1,1.1,1.2+i*.2,1.25+i*.2,-4.72,-4.66,'chrome',0,False) for i in range(4)]; bx(-W/2+.1,W/2-.1,.5,.95,-4.85,-4.55,'chrome',.06,False); bx(-W/2+.4,W/2-.4,.7,1.15,-2.6,6.3,'black',0,False); lights(W,1.5,-4.62,6.42,1.0); [wheel(s*1.4,.72,z,.72,.5,s) for s in (-1,1) for z in (-3.6,4.6)]
    solid(-W/2,W/2,.6,5.2,-2.4,6.45); solid(-W/2+.15,W/2-.15,.5,3.7,-4.75,-2.4); return (W,5.2,11.3)
def semi():
    W = 3.3; bx(-1.1,1.1,1.0,3.0,-5.0,-1.9,'cRed',.3,False,2); bx(-W/2+.1,W/2-.1,1.0,4.6,-2.0,1.4,'cRed',.3,False,2); bx(-W/2+.3,W/2-.3,3.0,4.1,-2.08,-1.7,'cGlass',.1,False); [bx(s*(W/2-.09)-.02,s*(W/2-.09)+.02,2.8,3.9,-1.5,-.3,'cGlass',.02,False) for s in (-1,1)]; bx(-.95,.95,1.1,2.8,-5.08,-4.96,'chrome',.04,False); [bx(-.9,.9,1.2+i*.2,1.26+i*.2,-5.12,-5.05,'black',0,False) for i in range(8)]
    for s in (-1,1): o = rbox((.9,.5,2.0),'cRed',.2,2); o.location = g(s*1.35,1.55,-3.9); OB.append(o); rod((s*1.5,1.0,1.55),(s*1.5,5.6,1.55),.13,'chrome',12); rod((s*1.5,.9,-1.6),(s*1.5,.9,1.0),.36,'chrome',14); wheel(s*1.35,.74,-3.9,.74,.46,s); [wheel(s*1.35,.74,z,.74,.62,s) for z in (2.6,4.2)]; bx(s*1.8-.07,s*1.8+.07,3.0,3.9,-1.75,-1.6,'chrome',.03,False)
    bx(-.7,.7,.7,1.15,-2,5.0,'black',.03,False); turned([(0,0),(.9,0),(.9,.14),(0,.14)],0,1.15,3.4,'steel',18); bx(-1.55,1.55,.5,1.0,-5.35,-5.0,'chrome',.08,False); lights(2.9,1.5,-4.95,5.02,.9); [sphere(.09,q*.5,4.72,-1.7,'lampO',(1,1,1),8) for q in (-2,-1,0,1,2)]; solid(-1.6,1.6,.5,3.0,-5.2,-1.9); solid(-W/2+.1,W/2-.1,.5,4.6,-2,1.6); solid(-1.6,1.6,.3,1.4,1.6,5.0); return (W,5.5,10.4)
def monster():
    car('pickup','cPurple',0,0,0,1.75,'pl5'); [wheel(s*1.75,1.45,z,1.45,1.15,s,'fLime') for s in (-1,1) for z in (-2.6,2.5)]; [rod((s*.6,1.9,z),(s*1.3,1.45,z),.10,'fLime',7) for s in (-1,1) for z in (-2.6,2.5)]; [rod((s*.7,2.4,z+q),(s*1.2,1.5,z),.07,'chrome',6) for s in (-1,1) for z in (-2.6,2.5) for q in (-.6,.6)]; [rod((s*1.0,3.4,1.1),(s*1.0,4.9,1.1),.08,'chrome',7) for s in (-1,1)]; rod((-1.0,4.9,1.1),(1.0,4.9,1.1),.08,'chrome',7); [sphere(.2,q*.55,5.05,1.05,'lampW',(1,1,.6),10) for q in (-1.5,-.5,.5,1.5)]
    [bx(s*1.46-.012,s*1.46+.012,2.9,3.1,-3.4+i*.7,-3.0+i*.7,'fLime',0,False) for s in (-1,1) for i in range(9)]; [solid(s*1.75-.55,s*1.75+.55,.1,2.8,z-1.3,z+1.3) for s in (-1,1) for z in (-2.6,2.5)]; return (4.6,5.2,8.2)
def forklift():
    bx(-.95,.95,.45,1.75,-.9,1.7,'safety',.14,False,2); bx(-.9,.9,1.6,2.1,.9,1.8,'black',.12,False); [rod((s*.8,1.6,z),(s*.75,3.4,z*.8),.06,'black',6) for s in (-1,1) for z in (-.7,1.2)]; bx(-.95,.95,3.35,3.5,-.8,1.2,'black',.03,False); bx(-.45,.45,1.75,1.95,.2,.8,'black',.05,False); bx(-.45,.45,1.9,2.6,.75,.9,'black',.05,False); rod((0,1.7,-.55),(0,2.15,-.3),.04,'black',6); turned([(.24,0),(.27,.03),(.24,.06),(.21,.03),(.24,0)],0,2.14,-.28,'black',16); [bx(s*.55-.08,s*.55+.08,.2,3.9,-1.2,-1.0,'fridge',0,False) for s in (-1,1)]; [bx(-.65,.65,y,y+.12,-1.24,-1.14,'fridge',0,False) for y in (.5,1.3,3.7)]; [bx(s*.45-.12,s*.45+.12,.18,.28,-3.0,-1.15,'steel',.02,False) for s in (-1,1)]
    [wheel(s*.9,.46,-.55,.46,.4,s,'safety') for s in (-1,1)]; [wheel(s*.85,.38,1.25,.38,.34,s,'safety') for s in (-1,1)]; sphere(.13,0,3.6,.8,'lampO',(1,1.2,1),8); solid(-.95,.95,.3,3.5,-1.2,1.8); solid(-.65,.65,.15,.35,-3,-1.2); return (2.0,3.9,4.8)
def vehicle(f, k, x, z, yaw=0., y=0.): d = []; a = len(SOL); group(lambda: d.append(f()), x, z, yaw, y); VEH.append(dict(k=k,p=[round(v,3) for v in (x,y,z)],a=round(yaw,4),d=[round(v,2) for v in d[0]]))
CD = dict(sedan=(2.95,2.33,7.1),hatch=(2.8,2.41,5.8),van=(3.1,3.25,7.6),pickup=(3.0,2.68,7.8))
def auto(k, col, x, z, yaw=0., y=0., pl='pl1'): car(k,col,x,z,yaw,y,pl); VEH.append(dict(k=k,p=[round(v,3) for v in (x,y,z)],a=round(yaw,4),d=CD[k],c=col))
# ── ground
solid(-X-40,X+40,-1,0,-Z-40,Z+40); GO = 150
flat(-GO,GO,-GO,GO,-.03,'grassF',[(-X,X,-Z,Z)]); PARK = (-86,56,16,75); LOT = [(-97,X,16,77),(-97,-84.6,-64,16),(-X,X,-88,-64),(80,X,-64,16),(52,80,-42,-36)]
AS = [(-97,X,16,77),(-97,-84,-88,16),(-84,X,-88,-64),(80,X,-64,8),(52,80,-42,-36),(86,X,8,16)]; [flat(*r,0,'asph') for r in AS]
flat(-X,-97,-Z,77,.0,'grass'); flat(-97,X,-Z,-88,.0,'grass'); solid(-X,X,-.2,.02,-Z,Z)
bx(-97,86,-.05,.16,8,15.2,'paveG',0); bx(-97,86,-.05,.17,15.2,15.6,'curb',0); flat(-97,86,15.6,16.01,.0,'asph'); [bx(x0,x1,.16,.175,8,15.6,'line',0,False) if False else [bx(x0+.1+i*.42,x0+.3+i*.42,.17,.2,14.4,15.4,'safety',0,False) for i in range(int((x1-x0)/.42))] for x0, x1 in ((-52,-42),(10,20))]
flat(-X,X,77,78,.0,'grass'); bx(-X,X,-.05,.12,77.6,78.2,'curb',0); flat(-X,X,78.2,Z,.0,'asph'); [bx(x,x+3,.0,.012,83.9,84.1,'liney',0,False) for x in range(-100,102,6)]; bx(22,32,-.04,.0,74,79,'asph',0,False); flat(18,34,76.9,78.4,.13,'asph'); flat(-46,-30,76.9,78.4,.13,'asph'); [tb((xx,.06,zz),(16,.10,1.0),(sg_*.14,0,0),'asph',0) for xx in (26,-38) for zz, sg_ in ((76.7,-1),(78.6,1))]
# paint
def zebra(x0, x1, z0, z1, n=9): [bx(x0+(x1-x0)*(i+.2)/n,x0+(x1-x0)*(i+.75)/n,.0,.012,z0,z1,'line',0,False) for i in range(n)]
zebra(-52,-42,16.6,25.4); zebra(10,20,16.6,25.4); [bx(-90,-54+0*q,.0,.012,z-.1,z+.1,'liney',0,False) for q, z in ((0,16.5),)]; [bx(a,b,.0,.012,16.4,16.6,'cRed',0,False) for a, b in ((-40,8),(22,50))]
ROWS = (-72,-45,-18,9,36); Z0, NS, SW_ = 29, 10, 4.2
for x in ROWS:
    bx(x-.07,x+.07,.0,.012,Z0,Z0+NS*SW_,'line',0,False); [bx(x-8.4,x+8.4,.0,.012,Z0+i*SW_-.07,Z0+i*SW_+.07,'line',0,False) for i in range(NS+1)]
    for zz, w in ((Z0-1.7,2.6),(Z0+NS*SW_+1.7,2.6)): bx(x-8,x+8,-.05,.18,zz-w/2,zz+w/2,'curb',.06); flat(x-7.7,x+7.7,zz-w/2+.3,zz+w/2-.3,.19,'grass'); [tree(x+q*4.6,zz,7.2+(q+1)*.5,2.5,int(300+x+q*7+zz),.18,0 if q else 1,n=150) for q in (-1,1)]; surf('island',.19,x-7,x+7,zz-.9,zz+.9)
for x in (-58.5,-31.5,-4.5,22.5): [quads([(x+a*s+q*2.4,.012,z+b*s) for a, b in ((-.25,1.4),(.25,1.4),(.25,-.2),(.7,-.2),(0,-1.4),(-.7,-.2),(-.25,-.2))],[tuple(range(7))],'line') for q, s in ((-1,1),(1,-1)) for z in (38,58)]
for x, z in ((-72,37.4),(-72,62.6),(-45,50),(-18,37.4),(9,50),(36,37.4),(36,62.6),(-18,66)): # tall lamps
    turned([(0,0),(.55,0),(.55,1.3),(0,1.3)],x,0,z,'safety',14); rod((x,1.3,z),(x,12.5,z),.14,'cSilver',8,.09); solid(x-.4,x+.4,0,1.3,z-.4,z+.4); solid(x-.14,x+.14,1.3,12.5,z-.14,z+.14); [(rod((x,12.3,z),(x+q*1.5,12.6,z),.06,'cSilver',5), bx(x+q*1.9-.6,x+q*1.9+.6,12.5,12.7,z-.3,z+.3,'cSilver',0,False), bx(x+q*1.9-.5,x+q*1.9+.5,12.46,12.5,z-.24,z+.24,'lampW',0,False)) for q in (-1,1)]
for x in (9-6.3,9+6.3): [bx(x-1,x+1,.0,.014,Z0+1.1+i*SW_,Z0+3.1+i*SW_,'cBlue',0,False) for i in (0,1)]; [quads([(x-1,.018,Z0+3.1+i*SW_),(x+1,.018,Z0+3.1+i*SW_),(x+1,.018,Z0+1.1+i*SW_),(x-1,.018,Z0+1.1+i*SW_)],[(0,1,2,3)],'sign',uv=[(uvr('handi')[a],uvr('handi')[b]) for a, b in ((0,2),(1,2),(1,3),(0,3))]) for i in (0,1)]
def corral(x, z): # where carts sleep: two stalls deep
    [ (rod((x-3.6,1.2,z+q*1.9),(x+3.6,1.2,z+q*1.9),.06,'cSilver',6), rod((x-3.6,.6,z+q*1.9),(x+3.6,.6,z+q*1.9),.05,'cSilver',6), [rod((x+a,0,z+q*1.9),(x+a,1.2,z+q*1.9),.05,'cSilver',6) for a in (-3.6,0,3.6)], solid(x-3.6,x+3.6,0,1.2,z+q*1.9-.06,z+q*1.9+.06)) for q in (-1,1)]; rod((x-3.6,0,z),(x-3.6,4.0,z),.06,'cSilver',6); board('cartret',x-3.6,4.1,z,1.0,'e',True,.08,'white'); surf('corral',0,x-3.3,x+3.3,z-1.7,z+1.7)
corral(-67.8,Z0+4.5*SW_); corral(-40.8,Z0+6.5*SW_); corral(13.2,Z0+7.5*SW_); corral(31.8,Z0+3.5*SW_)
# parked cars; free places stay free
CARS = [(-72,-1,(0,2,5,6,9)),(-72,1,(1,3,7,8)),(-45,-1,(0,1,4,8)),(-45,1,(2,3,9)),(-18,-1,(0,2,8)),(-18,1,(1,9)),(9,-1,(1,3,6,9)),(9,1,(1,2,5,8)),(36,-1,(1,5,6)),(36,1,(0,2,4))]; CK = ('sedan','hatch','pickup','sedan','van','hatch','sedan','pickup'); CC = ('cRed','cSilver','cBlue','cWhite','cBlack','cGreen','cTaxi','cTan','cMint','cTeal','cOrange','cYellow'); ci = 0
for x, s, L in CARS:
    for i in L:
        z = Z0+(i+.5)*SW_; back = ci%4 == 3; auto(CK[ci%8],CC[(ci*5+ci//12)%12],x+s*4.4+RS.uniform(-.25,.25),z,(PI/2 if s < 0 else -PI/2)*(-1 if not back else 1)*-1,0,'pl%d'%(1+ci%6)); ci += 1
vehicle(bus,'bus',-59+2.5,66.5-2,PI/2*0) if False else vehicle(bus,'bus',-90.6,42,0); vehicle(rv,'rv',44.6-4.2,61.4,0); vehicle(foodtruck,'foodtruck',31,20.4,PI/2); vehicle(monster,'monster',-30,20.6,-PI/2); vehicle(truck,'truck',-24,-70.4,PI/2); vehicle(semi,'semi',26,-74,-PI/2); vehicle(forklift,'forklift',-44,-57.6,PI*.5,F0); vehicle(forklift,'forklift',73,-14,PI,.02)
# the giant shopping cart: you can climb and drive into it
def bigcart():
    L, W, y0, y1 = 11, 7, 2.6, 7.6; T_ = lambda x, y: (x*(1+.10*(y-y0)/(y1-y0)))
    for i in range(6): y = y0+(y1-y0)*i/5; k = 1+.12*i/5; pts = [(-W/2*k,y,-L/2*k),(W/2*k,y,-L/2*k),(W/2*k,y,L/2),(-W/2*k,y,L/2)]; [rod(a,b,.11 if i in (0,5) else .055,'chrome',7) for a, b in zip(pts,pts[1:]+pts[:1])]
    for i in range(14): t = i/13; z0, z1 = -L/2+L*t, -L/2*1.12+(L/2*1.12+L/2)*t; [rod((s*W/2,y0,z0),(s*W/2*1.12,y1,z1),.05,'chrome',5) for s in (-1,1)]; rod((-W/2,y0,z0),(W/2,y0,z0),.05,'chrome',5)
    for i in range(1,10): x = -W/2+W*i/10; rod((x,y0,-L/2),(x*1.12,y1,-L/2*1.12),.05,'chrome',5); rod((x,y0,-L/2),(x,y0,L/2),.05,'chrome',5); y = y0+3; rod((x,y0,L/2),(x*1.05,y0+2.2,L/2),.05,'chrome',5) if False else None
    [wire([(s*W/2*1.12,y1,L/2),(s*W/2*1.1,y1+.6,L/2+1.2),(s*W/2*.9,y1+.7,L/2+1.6)],.13,'chrome',8,4) for s in (-1,1)]; rod((-W/2*1.0,y1+.7,L/2+1.6),(W/2*1.0,y1+.7,L/2+1.6),.30,'cartB',12); bx(-1.7,1.7,y1+.35,y1+1.15,L/2+1.86,L/2+1.94,'cartB',.03,False); face('logo','s',0,y1+.75,L/2+1.95,.62)
    [ (wire([(s*2.6,.95,-L/2+1),(s*3.0,1.6,-L/2+1.6),(s*3.2,y0,-L/2+2.6)],.13,'chrome',7,4), rod((s*3.0,1.35,-L/2+1),(s*3.0,1.35,L/2-.4),.13,'chrome',8), wire([(s*3.0,1.35,L/2-.4),(s*3.3,y0+1,L/2+.2),(s*3.9,y1,L/2)],.13,'chrome',7,4)) for s in (-1,1)]; [(wheel(s*3.0,.7,z,.7,.42,s,'cSilver'), wheel(s*3.0,.7,z,.7,.41,-s,'cSilver'), rod((s*3.0,.7,z),(s*3.0,1.35,z),.10,'chrome',6), solid(s*3-.3,s*3+.3,0,1.4,z-.7,z+.7)) for s in (-1,1) for z in (-L/2+.9,L/2-.6)]
    solid(-W/2,W/2,y0-.1,y0+.05,-L/2,L/2); [solid(s*W/2*1.06-.12,s*W/2*1.06+.12,y0,y1,-L/2*1.06,L/2) for s in (-1,1)]; solid(-W/2*1.06,W/2*1.06,y0,y1,-L/2*1.06-.12,-L/2*1.06+.12); surf('bigcart',y0+.05,-W/2+.4,W/2-.4,-L/2+.6,L/2-.6) if False else None
    tb((0,y0/2-.0,L/2+4.2),(5.4,.16,math.hypot(8.6,y0)),(math.atan2(y0,8.6),0,0),'woodZ',0); [tb((s*2.6,y0/2-.05+.1,L/2+4.2),(.14,.3,math.hypot(8.6,y0)),(math.atan2(y0,8.6),0,0),'safety',0,False) for s in (-1,1)]; [rod((s*2.4,0,L/2+.4),(s*2.4,y0,L/2+.4),.12,'woodY',6) for s in (-1,1)]
    return (W*1.12,8.8,14)
group(bigcart,-18,Z0+5.5*SW_-1.2,0); surf('bigcart',2.66,-21,-15,46,55.4)
# kicker ramps: cars love them
def kicker(x, z, yaw, L=9, W=5.4, h=2.6): 
    def f():
        a = math.atan2(h,L); tb((0,h/2-.08,0),(W,.16,math.hypot(L,h)),(a,0,0),'woodZ',0); [tb((s*(W/2-.2),h/2+.005,0),(.36,.17,math.hypot(L,h)),(a,0,0),'safety',0,False) for s in (-1,1)]; [(rod((s*(W/2-.3),0,-L/2+.2+i*2.6),(s*(W/2-.3),h*(1-(.2+i*2.6)/L)-.1,-L/2+.2+i*2.6),.12,'woodY',6)) for s in (-1,1) for i in range(3)]; quads([(W/2,0,-L/2),(-W/2,0,-L/2),(-W/2,h-.1,-L/2),(W/2,h-.1,-L/2)],[(0,1,2,3)],'woodX'); solid(-W/2,W/2,0,h*.8,-L/2,-L/2+.3)
    group(f,x,z,yaw)
kicker(-58.5,48,0); kicker(-4.5,56,PI); kicker(22.5,44,0,11,5.6,3.4); kicker(-31.5,64,PI/2*0+PI,8,5,2.2); kicker(68,71.4,PI/2,9,5.4,2.8); kicker(94,-30,0,11,6,3.4)
# the long way up: a steel ramp to the roof
RL = 40; ra = math.atan2(RY+.25,RL); tb((-88.6,RY/2+.02,-12),(6.4,.24,math.hypot(RL,RY)+.3),(ra,0,0),'steel',0); [tb((-88.6+s*3.2,RY/2+.45,-12),(.14,.7,math.hypot(RL,RY)),(ra,0,0),'safety',0,True) for s in (-1,1)]; [(rod((-88.6+s*3.0,0,8-RL*t),(-88.6+s*3.0,RY*t,8-RL*t),.16,'iron',7), solid(-88.6+s*3.0-.16,-88.6+s*3.0+.16,0,RY*t,8-RL*t-.16,8-RL*t+.16)) for s in (-1,1) for t in (.2,.4,.6,.8,1.)]; [tb((-88.6,RY*t+.16,8-RL*t),(6.2,.05,.16),(ra,0,0),'iron',0,False) for t in np.arange(.04,1,.05)]
bx(-91.8,-83.4,RY-.05,RY+.14,-38.6,-31.6,'steel',0); [bx(a,b,RY+.1,RY+1.1,c,d,'safety',0) for a, b, c, d in ((-91.9,-91.7,-38.6,-31.6),(-91.8,-84,-38.7,-38.5))]
# ── parapets, roof things
for a, b, c, d, m in ((SX0,SX0+.3,SZ0,-38.6,'stuccoD'),(SX0,SX0+.3,-31.6,SZ1,'stuccoD'),(SX1-.3,SX1,SZ0,SZ1,'stuccoD'),(SX0,SX1,SZ0,SZ0+.3,'stuccoD')): bx(a,b,H,RY+1.0,c,d,m,0); bx(a-.08,b+.08,RY+1.0,RY+1.12,c-.08,d+.08,'white',0,False)
s = Side('s',SX0,SX1,SZ0,SZ1); s.bx(0,s.W,H+1.6,H+1.75,-.5,.12,'white',0); [ (s.bx(a,b,7.0,h_,0,.5,m,0,True), s.bx(a,b,h_,h_+.2,-.1,.62,'white',0,False), s.bx(a,b,H,h_,-.8,0,m,0,True)) for a, b, h_, m in ((46,90,16.6,'wallB'),(29,45,14.0,'wallN'),(91,107,14.0,'wallN'))]; s.sign('logo',68,12.4,5.4,.52,None,.12,'wallB'); s.sign('slogan',68,8.4,1.4,.52,None,.08,'wallN'); [s.sign(n,u,12.2,1.7,.52,None,.1,'white') for n, u in (('market',37),('home',99))]; [s.sign(n,u,8.4,1.1,.12,None,.08,'white') for n, u in (('pharmacy',118),('snackbar',21),('garden',128))]
for u0, u1, n in ((30.6,43.4,'entrance'),(92.6,105.4,'entrance')): # porches over the doors
    s.bx(u0,u1,6.0,6.9,0,5.6,'wallB',.05,True); s.bx(u0-.1,u1+.1,6.86,7.0,0,5.7,'wallY',0,False); [s.bx(u-.35,u+.35,.16,6.0,4.6,5.3,'stoneD',.04,True) for u in (u0+.6,u1-.6)]; s.sign(n,(u0+u1)/2,6.45,.72,5.6,None,.04,'wallB'); s.bx(u0+2,u1-2,5.95,6.0,1.5,4,'lampW',0,False)
s.bx(0,s.W,.16,1.0,0,.12,'stoneD',0) if False else [s.bx(a,b,.16,1.0,0,.14,'stoneD',0) for a, b in ((0,32),(42,94),(104,136))]; [s.bx(u-.3,u+.3,.16,H+1.6,0,.22,'stuccoD',0) for u in (14.6,30.2,44,57,70.5,82,92,106,135.6)]
for i, (x, z) in enumerate(((-72,-50),(-44,-52),(-14,-54),(14,-20),(40,-8),(-40,-12),(-70,-18),(44,-52),(-10,-16))): # air conditioners
    w = 5+i%3; bx(x-w/2,x+w/2,RY+.3,RY+2.6,z-1.7,z+1.7,'white',.05); bx(x-w/2-.1,x+w/2+.1,RY,RY+.3,z-1.8,z+1.8,'steel',0); [turned([(0,0),(.75,0),(.78,.16),(.70,.16),(.66,.03),(0,.03)],x+q*w*.25,RY+2.6,z,'iron',18) for q in (-1,1)]; [bx(x-w/2+.3+j*.5,x-w/2+.6+j*.5,RY+.7,RY+2.2,z+1.7,z+1.73,'cSilver',0,False) for j in range(int((w-.5)/.5))]; rod((x+w/2,RY+1,z),(x+w/2+3,RY+1,z),.32,'duct',10); rod((x+w/2+3,RY,z),(x+w/2+3,RY+1.3,z),.33,'duct',10)
surf('mroof',RY,-80,-20,-28,4); surf('mroof2',RY,-18,48,-14,4); surf('mroof3',RY,-80,20,-62,-44); surf('mroof4',RY,10,50,-44,-28)
# ── the inflatable turtle on the roof
def bigturtle():
    sphere(6.2,0,5.6,.4,'turtS',(1,.80,1.12),40); sphere(6.4,0,4.2,.4,'turtY',(1.04,.36,1.16),36); sphere(5.6,0,3.0,.2,'turtB',(1,.40,1.1),30)
    for i in range(6): a = i*PI/3; sphere(1.75,math.sin(a)*3.5,8.55,.4+math.cos(a)*3.9,'turtD',(1,.42,1),18)
    sphere(1.95,0,10.15,.4,'turtD',(1,.30,1),20); [sphere(1.4,math.sin(a)*5.35,6.4,.4+math.cos(a)*6.0,'turtD',(.8,.8,.8),16) for a in np.arange(.26,6.2,.5236*1.0)]
    for sx, z in ((-1,-4),(1,-4),(-1,4.6),(1,4.6)): sphere(1.9,sx*4.7,1.6,z,'turtB',(1,.95,1.25),20); [sphere(.36,sx*4.7+q*.75,.55,z-2.2,'cream',(1,.8,1),8) for q in (-1,0,1)]
    sphere(1.7,0,5.0,-6.6,'turtB',(1,1,1.4),20); sphere(2.7,0,7.0,-8.8,'turtB',(1,.95,1.02),30); [ (sphere(.85,s*1.35,7.9,-10.6,'turtW',(1,1.15,.7),18), sphere(.48,s*1.38,7.9,-11.12,'turtE',(1,1.2,.5),14), sphere(.16,s*1.38+.16,8.15,-11.38,'turtW',(1,1,.5),8), sphere(.55,s*2.0,6.5,-10.7,'pink',(1,.7,.5),12)) for s in (-1,1)]; wire([(-1.1,6.25,-11.15),(-.5,5.85,-11.42),(0,5.75,-11.5),(.5,5.85,-11.42),(1.1,6.25,-11.15)],.12,'turtD',7,5); sphere(1.0,0,3.6,7.4,'turtB',(.8,.6,1.6),14)
    solid(-4.6,4.6,0,8.8,-4.8,5.6); solid(-2.8,2.8,0,10.3,-2.6,3.4); solid(-6.0,6.0,2.4,6.2,-5.6,6.4); solid(-2.2,2.2,4.6,9.2,-11.0,-6.6); [solid(sx*4.7-1.5,sx*4.7+1.5,0,3,z-2,z+2) for sx in (-1,1) for z in (-4,4.6)]; solid(-1.6,1.6,3.4,6.6,-8,-4.6); return (13.2,11.2,20)
vehicle(bigturtle,'bigturtle',-62,-6.4,PI,RY); [rod((-62+a*5.6,RY+4,-6.4+b*5),(-62+a*9,RY,-6.4+b*8),.05,'rope',5) for a in (-1,1) for b in (-1,1)]
print('lot', len(OB), len(SOL), round(time.time()-T0))
# ── petrol station
P0, P1, Q0, Q1 = 62, 92, 41, 57; bx(P0,P1,6.6,7.9,Q0,Q1,'white',0); bx(P0-.06,P1+.06,6.9,7.6,Q0-.06,Q1+.06,'cartB',0,False); bx(P0-.08,P1+.08,7.6,7.72,Q0-.08,Q1+.08,'wallY',0,False); [face('carwash',k,*p,.62) for k, p in (('s',(77,7.25,Q1+.09)),('n',(77,7.25,Q0-.09)),('w',(P0-.09,7.25,49)))]
for x in (68,77,86):
    for z in (45,53): bx(x-.35,x+.35,0,6.6,z-.35,z+.35,'cSilver',0); bx(x-.5,x+.5,.0,.22,z-3,z+3,'curb',.04); [ (bx(x-.45,x+.45,.22,2.7,z+q*1.5-.55,z+q*1.5+.55,'white',.05), [face('pump',k,x+e*.46,1.6,z+q*1.5,1.5,.98) for k, e in (('e',1),('w',-1))], [wire([(x+e*.3,2.4,z+q*1.5+.6),(x+e*.55,1.5,z+q*1.5+.95),(x+e*.4,.9,z+q*1.5+.7)],.04,'black',6,4) for e in (-1,1)]) for q in (-1,1)]
    bx(x-1.2,x+1.2,6.56,6.6,48,50,'lampW',0,False)
bx(P0-1,P1+1,-.04,.012,Q0-1,Q1+1,'paveG',0,False); room(84,98,29.4,37.4,4.8,'white','wall1','tileW',dict(s=[(1,5,.9,3.6,'wallB'),(6,8.4,.02,3.9),(9.4,13,.9,3.6,'wallB')]),t=.3); face('carwash','s',91,4.3,37.42,.72); bx(86,90,F0,F0+1.2,31.6,32.5,'cartB',.03); surf('gasc',F0+1.2,86.2,89.8,31.7,32.4,1.5); wallbay('w',97.6,30,6,['snacks','soda','auto'],3.4,.6); STR.append([91,4.3,33.4,6,3,170]); surf('gasf',F0,85,96,33,36.8)
rod((99.4,0,74),(99.4,7.6,74),.2,'cSilver',8); rod((102.4,0,74),(102.4,7.6,74),.2,'cSilver',8); solid(99.2,102.6,0,11.6,73.8,74.2); board('gas',100.9,9.4,74,5.4,'s',True,.4,'wallN'); bx(-60,-59.6,0,6,74.4,74.8,'cSilver',0); bx(-52.4,-52,0,6,74.4,74.8,'cSilver',0); board('billboard',-56,8.6,74.6,5.6,'s',True,.4,'wallN'); solid(-62,-50,5.8,11.4,74.3,74.9); surf('gaslot',0,63,92,42,56.4); surf('gasb',0,58,82,28,38.6)
# ── garden center
GX0, GX1, GZ0, GZ1 = 52, 86, -36, 8; bx(GX0,GX1,.0,.02,GZ0,GZ1,'epoxy',0,False)
def fence(a, b, c, d, h=4.6): 
    L = math.hypot(b-a,d-c); n = max(1,int(L/.55)); [rod((a+(b-a)*i/n,.05,c+(d-c)*i/n),(a+(b-a)*i/n,h,c+(d-c)*i/n),.03,'fence',4) for i in range(n+1)]; m = max(1,round(L/5)); [bx(a+(b-a)*i/m-.16,a+(b-a)*i/m+.16,0,h+.2,c+(d-c)*i/m-.16,c+(d-c)*i/m+.16,'fence',0) for i in range(m+1)]; [rod((a,y,c),(b,y,d),.05,'fence',5) for y in (.3,h*.5,h-.1)]; solid(min(a,b)-.06,max(a,b)+.06,0,h,min(c,d)-.06,max(c,d)+.06)
fence(GX0+.4,64,GZ1,GZ1); fence(76,GX1,GZ1,GZ1); fence(GX1,GX1,GZ0,-22); fence(GX1,GX1,-13,GZ1); fence(GX0+.4,GX1,GZ0,GZ0); bx(64,76,5.0,6.4,GZ1-.3,GZ1+.3,'wallG',0); [bx(x-.3,x+.3,0,6.4,GZ1-.3,GZ1+.3,'wallG',0) for x in (64,76)]; face('garden','s',70,5.7,GZ1+.32,1.1,9)
for r in ((52.2,66,-35,-14),): 
    [ (rod((x,0,z),(x,5.6,z),.12,'white',7), solid(x-.12,x+.12,0,5.6,z-.12,z+.12)) for x in (65.6,) for z in (-34.6,-28,-21,-14.4)]; tb((59.1,6.0,-24.5),(14.2,.12,21.6),(0,0,-.05),'corr',0); [strip(x,-34,-15,5.3,.5,5.8) for x in (59,)]
def potted(x, y, z, r=.3): 
    turned([(0,0),(r*.55,0),(r*.72,r*.7),(r*.84,r*.72),(r*.84,r*.95),(r*.7,r*.95),(0,r*.85)],x,y,z,('copper','t1','fTan','white')[RS.randrange(4)],9); c = RS.choice(('fRed','t7','fYel','white','t8','fOrg')); fruit(x,y+r*1.35,z,r*.85,'lettuce'); [fruit(x+math.cos(a)*r*.62,y+r*1.55+RS.uniform(0,r*.5),z+math.sin(a)*r*.62,r*.27,c) for a in (0,1.1,2.3,3.4,4.5,5.5)]; fruit(x,y+r*2.2,z,r*.3,c)
for x in (71,77,83):
    for z0 in (-33,-24,-15) if x != 83 else (-33,-8): 
        bx(x-1.3,x+1.3,.95,1.05,z0,z0+7,'greyZ',0); [bx(x+a*1.2-.06,x+a*1.2+.06,0,.95,z,z+.12,'greyY',0,False) for a in (-1,1) for z in (z0+.2,z0+3.4,z0+6.6)]; bx(x-.6,x+.6,1.7,1.78,z0,z0+7,'greyZ',0); [bx(x+a*.5-.05,x+a*.5+.05,1.05,1.7,z,z+.1,'greyY',0,False) for a in (-1,1) for z in (z0+.2,z0+6.7)]
        for k in range(9):
            for q in (-.95,.95): RS.random() < .82 and potted(x+q,1.05,z0+.45+k*.76)
            if RS.random() < .75: potted(x,1.78,z0+.45+k*.76,.36)
        surf('gtable',1.78,x-.5,x+.5,z0+.2,z0+6.8,2)
gondola(56,-34,-21,['garden'],['garden'],2.6,.74,caps='s'); gondola(61.4,-34,-21,['garden','hard'],['garden'],2.6,.74,caps='s')
for i, (x, z) in enumerate(((56,-8),(56,-2),(61,-5),(61,2),(66,-3),(83,3.6),(80,-3))): turned([(0,0),(.6,0),(.76,.7),(.88,.72),(.88,.95),(.72,.95),(.72,.8),(0,.8)],x,0,z,'copper',14); solid(x-.7,x+.7,0,.9,z-.7,z+.7); (tree(x,z,4.2,1.35,400+i,.8,i%3,n=90,col=False) if i%2 == 0 else hedge(x-.55,x+.55,.8,2.6,z-.55,z+.55,1,410+i,7,True,.4))
for x, z in ((69,-1),(74,1.4),(69.6,4.4)): pallet(x,z); [bx(x-.8+q*.82,x-.02+q*.82,F0+.02+j*.26,F0+.26+j*.26,z-.68,z+.68,('fertil','x')[1] == 'x' and ('t6','fTan','t2')[(j+q)%3],.08,j == 0) for q in (0,1) for j in range(4)]; solid(x-.8,x+.8,0,1.2,z-.7,z+.7); prod('fertil','s',x,F0+1.1,z+.3)
surf('gard1',.02,54,66,-13,-9.4); surf('gard2',.02,64,78,-8,-2); surf('gard3',.02,54,84,4,7.4); surf('gard4',.02,63.4,69,-34,-15); surf('gard5',.02,73,75,-33,-9); surf('gard6',.02,79,81.4,-33,-9)
# ── tyre shop
TX0, TX1, TZ0, TZ1 = 52, 80, -64, -42; shell('e',(TX0,TX1,TZ0,TZ1),7.4,'stucco','wall1',[(1,7.2,0,5.0,None),(8,14.2,0,5.0,None),(15,21.2,0,5.0,None)],ih=7.0); shell('s',(TX0,TX1,TZ0,TZ1),7.4,'stucco','wall1',[(3,9,1.2,4.2,'wallB'),(12,15,0,4.2,None)],ih=7.0); shell('n',(TX0,TX1,TZ0,TZ1),7.4,'stuccoD','wall1',[],ih=7.0); solid(TX0,TX1,7.0,7.4,TZ0,TZ1); ceiling(TX0,TX1-.5,TZ0+.5,TZ1-.5,7.0,'deckC'); flat(TX0,TX1,TZ0,TZ1,7.42,'roof'); bx(TX0+.02,TX1,.0,.03,TZ0+.5,TZ1-.5,'epoxy',0,False); quads([(TX0+.03,0,TZ1),(TX0+.03,0,TZ0),(TX0+.03,7,TZ0),(TX0+.03,7,TZ1)],[(0,1,2,3)],'wall1')
face('tire','e',TX1+.05,6.2,-53,1.5); face('tire','s',66,5.8,TZ1+.05,1.2); face('menu4','s',57,3.6,TZ0+.52,2.0); [strip(x,-62,-44,6.4,.8,7) for x in (56,63,71)]
for i in range(6): bx(52.5,53.6,.03,5.6,-62.6+i*3.0,-62.4+i*3.0,'rackB',0); 
for i in range(5):
    for j in range(3): z = -61.0+i*3.0; y = 1.0+j*1.75; bx(52.5,53.6,y-.95,y-.86,z-1.4,z+1.4,'rackY',0); [wheel(53.1,y-.12,z+q*.9,.72,.8,1,'cSilver' if (i+j)%2 else 'tyre') for q in (-.8,.8)]
for z, up in ((-46.1,0),(-53.1,1),(-60.1,0)): # lifts
    [ (bx(66.5+q*1.9*0+(-3 if False else 0),67.1,.03,4.4,z+q*1.95-.2,z+q*1.95+.2,'cBlue',0), bx(64.6,69.0,(2.2 if up else .10),(2.36 if up else .2),z+q*1.0-.16,z+q*1.0+.16,'safety',0)) for q in (-1,1)]
auto('sedan','cYellow',67,-53.1,PI/2,2.2,'pl4'); [ (bx(x-.8,x+.8,.03,1.7,-63.4,-62.6,'cRed',.04), [bx(x-.7,x+.7,.3+k*.26,.33+k*.26,-62.6,-62.57,'chrome',0,False) for k in range(5)], surf('tool',1.7,x-.7,x+.7,-63.3,-62.7,1.6)) for x in (60.4,62.6,72)]; surf('tyref',.03,55,64,-61.6,-44); surf('tyref2',.03,70,78,-62,-44)
# ── the yard behind
def trailer(x, z0): # backed against a door, open to the stock room
    a, b, c, d = x-2.4, x+2.4, z0-16, z0; [bx(q,q+.14,.1,5.3,c,d,'white',0) for q in (a,b-.14)]; bx(a,b,5.2,5.34,c,d,'white',0); bx(a,b,.0,F0,c,d,'woodZ',0); bx(a,b,.1,5.3,c,c+.14,'white',0); [pic('trailer',s_,(b if s_ > 0 else a)+s_*.012,3.0,z0-8,3.6,13) for s_ in (-1,1)]; [wheel(x+s_*2.1,.72,z0-z,.72,.5,s_) for s_ in (-1,1) for z in (2.4,4.2)] if False else None; [bx(x+s_*2.7-.12,x+s_*2.7+.12,.1,1.2,z0-14.5,z0-14.2,'iron',0) for s_ in (-1,1)]; [bx(x+s_*2.75-.3,x+s_*2.75+.3,.0,5.5,d-.2,d,'black',0) for s_ in (-1,1)]; bx(x-3.0,x+3.0,5.3,5.8,d-.3,d,'black',0); surf('trail',F0,a+.4,b-.4,c+.6,d-1,5); STR.append([x,5.1,z0-8,.4,10,80]); bx(x-.1,x+.1,5.14,5.2,c+2,d-2,'glowW',0,False)
trailer(-66.5,-64.1); trailer(-54.5,-64.1); [cartons(-68.2,-65,-79.6,-76,F0,2.8),cartons(-56,-53,-79.6,-77,F0,2.0)]
for i, x in enumerate((-34,-30,10)): bx(x-1.7,x+1.7,.2,2.4,-66.8,-64.6,('wallG','cBlue')[i%2],.05); tb((x,2.5,-65.7),(3.5,.08,2.3),(.05,0,0),'black',0); [bx(x+q*1.72-.06,x+q*1.72+.06,1.3,1.6,-66.6,-64.8,'black',0,False) for q in (-1,1)]
for i, (x, z, y) in enumerate(((16,-66,0),(18.8,-66,0),(17.4,-66,1.7),(21.6,-66.1,0))): bx(x-1.25,x+1.25,y,y+1.7,z-.8,z+.8,'fTan',.05); [face('bale',k,x+a,y+.85,z+b,1.6,w) for k, a, b, w in (('s',0,.81,2.4),('n',0,-.81,2.4),('e',1.26,0,1.5),('w',-1.26,0,1.5))]
[ (rod((a,-0,-88.4),(a,4,-88.4),.08,'steel',5)) for a in range(-100,104,6)]; quads([(-X,.1,-88.4),(X,.1,-88.4),(X,4,-88.4),(-X,4,-88.4)],[(0,1,2,3)],'corr'); quads([(-X,4,-88.5),(X,4,-88.5),(X,.1,-88.5),(-X,.1,-88.5)],[(0,1,2,3)],'corr') if False else None; solid(-X,X,0,4,-88.6,-88.2)
surf('yard1',0,-48,8,-84,-74); surf('yard2',0,24,50,-86,-78); surf('yard3',0,-96,-72,-86,-66); surf('yard4',0,54,98,-86,-68); surf('side',0,-96,-93,-60,14); surf('side2',0,84,100,-60,-40); surf('side3',0,90,100,-20,6)
# pavement life
surf('walkA',.16,-82,-54,9,14); surf('walkB',.16,-40,8,9,14); surf('walkC',.16,22,50,9,14); surf('walkD',.16,53,63,9,14); surf('walkE',.16,77,85,9,14); surf('lotA',0,-84,-80.6,28,72); surf('lotB',0,46,54,30,72); surf('lotC',0,-84,54,72.8,75.6); [surf('stall',0,x-8,x+8,Z0+1,Z0+NS*SW_-1) for x in ROWS]; surf('grassW',0,-103,-98,-60,70)
[ (turned([(0,0),(.5,0),(.5,.3),(.42,.95),(0,1.0)],x,.16,14.2,'cRed',14), solid(x-.45,x+.45,.16,1.15,13.75,14.65)) for x in (-53.4,-40.6,8.6,21.4)]
for x, z, k in ((-41,16.4,'s'),(21,16.4,'s'),(25.6,75,'s'),(-38.6,75,'s')): rod((x+4,0,z),(x+4,4,z),.07,'steel',6); solid(x+3.93,x+4.07,0,4,z-.07,z+.07); board('stop' if z > 40 else 'speed',x+4,3.4,z+.09,1.2,'n' if z < 40 else 'n',False,.04,'steel')
# edge: trees, far houses
for i, (x, z) in enumerate([(-101,z) for z in (-80,-62,-44,-26,-8,10,28,46,64)]+[(101,-70),(101,-50)]+[(x,-89.4+.1) for x in ()]): tree(x,z,7.6+i%3,2.7,500+i,0,i%3,n=140)
for i in range(26): a = i*2*PI/26; x, z = math.cos(a)*(X+22+i%3*7), math.sin(a)*(Z+22+i%4*6); w, d, h = 9+i%4*3, 8+i%3*3, 7+(i*7)%5*3; m = ('brickO','plC','stucco','brickT','plB')[i%5]; bx(x-w,x+w,0,h,z-d,z+d,m,0,False); bx(x-w-.4,x+w+.4,h,h+.6,z-d-.4,z+d+.4,('roofT','roofS','roof')[i%3],0,False); [bx(x-w-.02,x+w+.02,y,y+1.6,z-d+1+j*3.2,z-d+2.8+j*3.2,'pane',0,False) for y in range(2,int(h)-1,4) for j in range(int((2*d-1)/3.2))]; [bx(x-w+1+j*3.2,x-w+2.8+j*3.2,y,y+1.6,z-d-.02,z+d+.02,'pane',0,False) for y in range(2,int(h)-1,4) for j in range(int((2*w-1)/3.2))]
for a, b, c, d in ((-X-1,-X,-Z,Z),(X,X+1,-Z,Z),(-X,X,-Z-1,-Z),(-X,X,Z,Z+1)): solid(a,b,-1,44,c,d)
print('outside', len(OB), len(SOL), round(time.time()-T0))
SPAWN = dict(seek=[[-47,.16,12],[-45,.16,12],[-49,.16,12],[-47,.16,10]], hide=[[-20.2,F0,-20],[-46,F0,-22],[-66.5,F0,-11.8],[27,F0,-24],[42.6,F0,-20],[8.6,F0,-16.6],[-30,F0,-50.5],[30,F0,-52],[70,.02,-5],[-31.5,0,36],[22.5,0,62],[76,0,50]])
finish('mart',[X,Z,20],SPAWN,low=dict(asph=.30,grass=.10,grassF=.02,roof=.10,stucco=.35,stuccoD=.18,deckC=.22,shelf=.5,shelfD=.4,peg=.3,truss=.15,duct=.3,corr=.2,sign=.3,screen=.1,kick=.3,brickO=.03,plC=.03,brickT=.03,plB=.03,roofT=.03,roofS=.03,paveG=.4,curb=.3,fTan=.4,wallK=.3,line=.3,rackB=.3,iron=.4,leafcore=.4,hedge=.4,cGlass=.3,black=.3,white=.6,fence=.3,epoxy=.6,wall1=.6,wrap=.4,turtS=.4,turtD=.3,turtB=.4,turtY=.3),extra=dict(step=[2.6,1.9,2.6],strips=STR,veh=VEH,lobby=dict(at=[-20,16,46],sway=20,look=[-16,7,0]),eye=[-16,6,30],eyeIn=[-31,6,-11],yaw=0.,tall=44,haze=.0022,lawnY=0,mown=[],mownR=[],ways=[[ -47,8],[15,8]]))
