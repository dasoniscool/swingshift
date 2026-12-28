# ── savanna, lion rock, polar coast
def shed_wall(x0, x1, z0, z1, h, m, o, inner='plW', floor='dirt', t=.45, ceil='woodX'): room(x0,x1,z0,z1,h,m,inner,floor,o,ceil,t)
# savanna
fence([(-92,-22),(-30,-22),(-30,-76),(-92,-76)][::1],'log',[(0,37,4.2),(1,26,4.0)],True,1.2)
board('savanna',-55,-21.2,0,6.4,3.6); board('elephants',-73.5,-20.9,0,5.0); board('hippos',-46,-20.9,0,4.4)
for n, x in (('pElephant',-80),('pRhino' ,-68),('pHippo',-61),('pZebra',-49),('pGiraffe',-38)): panel_(n,x,-20.8,0)
for n, z in (('pGiraffe',-60),('pZebra',-36)): panel_(n,-29.0,z,PI/2)
face('hippobite',-57.6,1.5,-21.9,0,1.5)
for x, z, h, r in ((-86,-28,7.2,4.4),(-72,-31,6.4,4.0),(-47,-27,7.4,4.6),(-36,-36,6.6,4.0),(-52,-60,8.0,5.0),(-66,-69,7.0,4.4),(-36,-49,6.0,3.6),(-88,-44,6.4,4.0),(-58,-72,6.4,3.8)): acacia(x,z,h,r,int(abs(x*3+z)))
def baobab(): # the fat old tree
    f = Field((-3.6,-.8,-3.6),(3.6,9.2,3.6),.17); f.put(scap((0,-1,0),(0,4.6,0),2.25,1.75),0); R = random.Random(3)
    for i in range(7): a = i*PI2/7+.3; f.put(scap((math.cos(a)*1.9,-.6,math.sin(a)*1.9),(math.cos(a)*1.2,3.2,math.sin(a)*1.2),.62,.45),.7)
    for i in range(6): a = i*PI2/6+.1; f.put(scap((math.cos(a)*.9,4.4,math.sin(a)*.9),(math.cos(a)*2.4,7.0+R.uniform(-.4,.6),math.sin(a)*2.4),.72,.34),.6); f.put(scap((math.cos(a)*2.4,7.,math.sin(a)*2.4),(math.cos(a+.3)*3.2,8.3,math.sin(a+.3)*3.2),.32,.18),.3)
    f.put(ell((1.9,1.3,0),(1.1,1.3,.85)),.35,cut=True); f.put(ell((.4,1.4,0),(1.25,1.5,1.2)),.4,cut=True); f.add(lambda x,y,z: (fbm(x*1.5,y*.5,z*1.5,4,3)-.5)*.30+np.sin(np.arctan2(z,x)*17+y*.4)*.045); return f
BA = baobab(); bx_, bz_ = -44.,-41.; put(BA,'barkG',(bx_,gy(bx_,bz_)-.1,bz_),.7,.1,.34); by = gy(bx_,bz_); foliage([(bx_+math.cos(a)*3.0,by+8.7+.4*(i%2),bz_+math.sin(a)*3.0,1.5+.3*(i%3)) for i, a in enumerate([k*PI2/7 for k in range(7)])]+[(bx_,by+9.0,bz_,1.6)],240,.9,0,4,.7,.8)
for i, (x, z, h) in enumerate(((-79,-26,2.5),(-40.6,-30,2.0),(-70,-39,1.7),(-34,-66,2.2),(-87.6,-51,2.8))): # termite hills
    f = Field((-1.5,-.5,-1.5),(1.5,h+.6,1.5),.13); chain(f,[(0,-.5,0),(.1,h*.5,.05),(.05,h,0)],[.95,.55,.22],.4); [f.put(scap((math.cos(a)*.6,-.4,math.sin(a)*.6),(math.cos(a)*.35,h*(.4+.1*(k%3)),math.sin(a)*.35),.42,.16),.3) for k, a in enumerate([j*1.257+i for j in range(5)])]; f.add(lambda x,y,z: (fbm(x*2.6,y*2.6,z*2.6,i,3)-.5)*.22); put(f,'mudW',(x,gy(x,z)-.05,z),i,.1,.4)
rocks([(-46,-33,2.9,0),(-42.4,-34.6,2.3,1.),(-44.4,-30.8,1.7,2.),(-48.4,-35.6,1.7,.5),(-84,-38,2.9,.7),(-80.6,-36.4,2.3,2.4),(-82.4,-33.6,1.7,1.),(-74.4,-46,1.7,2.),(-51,-52,1.7,1.4),(-73,-52.6,1.2,.2),(-62,-37.6,2.3,.3),(-66,-61,1.7,2.2)])
pond_water(-62,-47,10.5,7,'waterG'); [reeds(-62+math.cos(a)*9.4,-47+math.sin(a)*6.0,10,i) for i, a in enumerate((2.4,2.8,3.3,5.4,5.8,1.2,1.5))]
[wire([(-54,.4,-44),(-57,.5,-45.4),(-60.4,-.1,-46.6)],[.42,.38,.24],'bark',9,3), tilted((-57,.3,-45.3),(6.6,.6,.7),(0,.38,-.1))]
# the elephant house
ex0, ex1, ez0, ez1 = -91,-77,-75,-62; s_o = {'s':[(1.4,6.2,0,6.0),(7.8,12.6,0,6.0)],'e':[(4,9,0,6.0)]}; room(ex0,ex1,ez0,ez1,7.6,'mudW','plW','dirt',s_o,'woodX',.6); gable(ex0,ex1,ez0,ez1,7.5,2.8,'thatch','x',1.5,'mudW',.45)
for x in (-89.6,-84.8,-83.2,-78.4): rod((x,0,-61.6),(x,7.2,-61.6),.24,'bark',9)
rod((-91.6,6.6,-61.6),(-76.4,6.6,-61.6),.2,'bark',9); face('elephants',-84,6.75,-61.32,0,5.); [bx(-90.2,-86.4,FLOOR,FLOOR+.9,z-.12,z+.12,'darkX') for z in (-70,)]; bx(-90.3,-87,FLOOR,FLOOR+1.0,-74.2,-72.6,'straw',.2); hang(-84,7.2,5.6,-68.5,.5,'iron',500); face('mSav',-84,3.9,-74.36,0,10.6)
an('elephantBaby',-82,-67.4,.6); an('haybale',-79,-73,.3); an('haybale',-81.2,-73.2,1.2); fix('trough',-89,FLOOR,-66,0)
# the giraffe house
room(-46,-33,-75.4,-64,10.4,'darkY','plY','dirt',{'s':[(1.2,5.8,0,8.8),(7.2,11.8,0,8.8)],'w':[(3,7,3,8,'darkY')]},'woodX',.5); gable(-46,-33,-75.4,-64,10.3,3.4,'thatch','x',1.2,'darkY',.4); [rod((x,0,-63.6),(x,9.8,-63.6),.2,'bark',9) for x in (-45.4,-39.5,-33.6)]; hang(-39.5,10,7.4,-69.5,.5,'iron',500); an('giraffeBaby',-42,-69.6,.3); an('haybale',-35,-73.6,.5)
for x, z in ((-47.6,-62),(-31.8,-62.6)): rod((x,-.2,z),(x,6.4,z),.12,'bark',8); turned([(.1,0),(.55,.1),(.6,.7),(.52,.7),(.45,.2),(0,.2)],x,5.4,z,'iron',14); sphere(.52,x,6.1,z,'straw',(1,.6,1),10); solid(x-.15,x+.15,0,6.4,z-.15,z+.15) # hay high up
# lookout tower at the corner
tx, tz = -35.5, -26.6; b0 = gy(tx,tz); deck(tx-2.2,tx+2.2,b0+3.6,tz-2.2,tz+2.2,[(tx-2.2,tz-2.2,tx+2.2,tz-2.2),(tx+2.2,tz-2.2,tx+2.2,tz+2.2),(tx-2.2,tz+2.2,tx+2.2,tz+2.2),(tx-2.2,tz-2.2,tx-2.2,tz-.9),(tx-2.2,tz+.9,tx-2.2,tz+2.2)]); ramp(tx-7.4,tx-2.2,b0,b0+3.6,tz-.8,tz+.8,'darkX'); [rod((tx+a*2,b0+3.6,tz+b*2),(tx+a*2,b0+6.6,tz+b*2),.09,'darkY',7) for a in (-1,1) for b in (-1,1)]; conical(tx,tz,b0+6.5,3.4,1.9,('thatch','straw'),12,0,.3); cylsolid(tx,tz,2.6,b0+6.5,b0+7.2); fix('viewer',tx+1.4,b0+3.62,tz-1.4,2.4); fix('viewer',tx-1.4,b0+3.62,tz-1.5,3.4)
many('elephant',[(-79,-55,1.9),(-70,-57,.4),(-86,-57,2.6)]); many('elephantUp elephantBaby elephantBaby',[(-74.6,-50.4,1.1),(-82.4,-51.6,1.2),(-73,-60.6,.4)])
many('giraffe giraffeEat giraffe giraffeBaby giraffeEat giraffe',[(-41,-58,.4),(-49.6,-58.2,-1.2),(-46.4,-52.6,2.),(-38.6,-55.4,.2),(-36.4,-52.4,.5),(-52.6,-65.6,-2.2)])
many('zebra zebraGraze zebra zebra zebraGraze zebraGraze zebra',[(-52,-26,1.3),(-56,-28.6,.6),(-60,-26,1.9),(-58,-31.6,2.6),(-50,-30.6,-1.),(-64.4,-29.4,.2),(-68,-25.6,1.4)]); many('rhino rhino rhino',[(-78,-41,.9),(-88.6,-33.6,.3),(-72,-35.4,-1.2)])
many('hippo hippoYawn hippo hippo hippoBaby hippoBaby',[(-65,-48,.5),(-60,-49.6,1.),(-57.4,-50.4,-1.),(-68.6,-52.6,.8),(-63,-51,.9),(-66.8,-44.4,.2)])
many('gazelle',[(-40,-44.6,1.),(-37.6,-42,.2),(-34.6,-43.6,-2),(-41.4,-37.6,2.2),(-37,-31.6,.4),(-33.6,-39.2,2.8),(-52,-45.6,1.6)]); many('buffalo',[(-86.6,-39.8,1.4),(-89,-47.6,.8),(-83,-46,2.2),(-78.6,-31,.2)]); many('ostrich',[(-46,-25,.3),(-43.4,-23.8,.8),(-74.6,-24.6,.4),(-60.6,-64,-.6)]); many('warthog hyena hyena hyena warthog warthog',[(-75,-28.4,.8),(-61.6,-69.6,.2),(-64.4,-73,1.2),(-56.6,-74.2,.4),(-48.6,-47.4,2.),(-50.6,-48.8,.9)]); an('vulture',-51.4,-55.4,.4); fix('crocodile',-58.4,-.42,-43.6,2.4); an('saltLick',-71,-42.6,0); an('nestEggs',-45,-22.9+-1,0); an('tyreSwing',-88,-52.2+-1.2,0)
SAV = [(-90,-60,-40,-24),(-90,-76,-60,-40),(-50,-32,-60,-24),(-74,-48,-74,-56)]; [surfg('sav%d'%i,*q) for i, q in enumerate(SAV)]
# lion rock
def lionrock():
    f = Field((-12.5,-1.2,-8.6),(12.5,10.2,8.6),.27); f.put(sbox((0,1.6,-1.0),(10.4,2.4,6.2),1.8),0); [f.put(ell(c,r),1.5) for c, r in (((-6,4.0,-3),(5,3.6,4)),((3,5.6,-3.4),(5.4,3.8,4.0)),((8,3.0,-1),(3.8,3.4,4.6)),((-9.6,1.6,1),(2.6,2.4,4)))]
    f.put(sbox((1.5,6.5,1.4),(4.4,.75,4.2),.5,(.10,0,.04)),.6); f.put(ell((-1,1.7,4.2),(3.3,2.6,5.6)),.7,cut=True); f.put(ell((-1,1.9,-.6),(5.2,2.5,3.8)),.8,cut=True); f.put(scap((-1,1.6,-1),(9,1.6,3.4),1.6),.5,cut=True); f.put(sbox((-7.4,3.6,4.2),(2.8,.45,1.9),.35),.5); f.put(sbox((7.6,3.0,4.8),(2.6,.5,1.9),.35),.5); f.put(sbox((-10,1.4,5.0),(1.8,.5,1.6),.3),.4); return rockify(f,.42,6,1.3).ground(-.9)
LR = soft(lionrock(),1); put(LR,'rock',(-9,-.25,-66),0,.06,.42)
fence([(-23.6,-46.4),(6,-46.4),(6,-76),(-23.6,-76)],'glass',[(0,24.4,3.4)],True,1.25); board('lions',-9,-45.7,0,6.0,3.4); [panel_(n,x,-45.4,0) for n, x in (('pLion',-15.6),('pLion',-3.2))]; face('climb',-20,1.6,-46.18,0,1.3)
acacia(-19,-55,6.4,3.8,5); acacia(3,-54,6.0,3.4,8); rocks([(-20,-51,1.7,.4),(3.4,-60,2.3,1.2),(-22,-61,2.3,2.),(1.8,-49.6,1.2,.7),(-6,-50.8,1.2,2.)],'rock'); wire([(-15.4,.3,-51.6),(-13,.55,-52.6),(-10,.35,-53)],[.34,.32,.2],'bark',9,3); tilted((-12.8,.3,-52.4),(5.6,.6,.6),(0,.22,0)); rod((-13,.5,-52.6),(-12.4,2.2,-53.4),.12,'bark',7,.05)
many('lion lionRest lioness lionessRest lioness lionessRest lionCub lionCub lionCub lionCub',[(-7,-54.4,.4),(-16.6,-57,.6),(-3.4,-53,-.6),(1.4,-56.6,.9),(-12,-49.4,1.4),(-19.6,-47.9-1,.3),(-10,-56.2,.2),(-5,-49.2,.8),(-14,-55,-.4),(-2,-50,1.8)]); y_ = 6.9
fix('lionRest',-7.6,7.05,-63.6,.1); fix('lioness',-15.8,3.85,-61.9,.5); fix('leopard',-1.4,3.35,-61.3,-.3); fix('lionCub',-10.6,.0,-65.6,.2); fix('lionessRest',-8.4,.0,-67.4,.3); an('leopard',4,-65.4,-.6); an('cheetah',-21.2,-67.6,.6); an('cheetah',-20.6,-71.4,1.); an('meatBowl',-3,-47.9,0); an('steak',-8.4,-51,.4); an('tyreSwing',3.6,-72.4,.6); surfg('lion0',-22,5,-54.8,-47.6); surfg('lion1',-22.6,-19,-74,-56); surfg('lion2',1.6,5,-74,-60)
# polar coast
def cliff(L, seed, h=.30): # blue ice: blocks and shelves
    R = random.Random(seed); f = Field((-L/2-1,-1.2,-4.2),(L/2+1,9.4,4.6),h); x = -L/2+1.4
    while x < L/2-.8: w = R.uniform(1.2,2.2); hh = R.uniform(3.2,7.8); f.put(sbox((x,hh/2-.6,-1.4+R.uniform(-.5,.4)),(w,hh/2+.6,R.uniform(1.7,2.5)),.24,(R.uniform(-.07,.07),R.uniform(-.25,.25),R.uniform(-.09,.09))),.12); f.put(sbox((x+R.uniform(-.6,.6),R.uniform(.4,1.5),1.6),(R.uniform(.8,1.6),R.uniform(.6,1.4),R.uniform(.8,1.6)),.18,(R.uniform(-.1,.1),R.uniform(-.5,.5),0)),.1); x += w*1.45
    f.add(lambda x,y,z: (fbm(x*.8,y*.6,z*.8,seed,3)-.5)*.34+np.sin(y*4+fbm(x*.4,y*.3,z*.4,seed+3,2)*7)*.035); return f.ground(-.9)
CL = [cliff(16,3),cliff(14,9)]; put(CL[0],'ice',(20.4,-.2,-72.6),0,.05,.42); put(CL[1],'ice',(37.4,-.2,-72.8),0,.05,.42); put(CL[1],'ice',(44.0,-.4,-65.4),-PI/2,.05,.42) if False else None
def igloo(): f = Field((-3.6,-.6,-3.4),(3.6,3.7,5.2),.13); f.put(ell((0,0,0),(3.1,3.1,3.1)),0); f.put(scap((0,.5,2),(0,.5,4.4),1.55),.12); f.put(ell((0,-.05,0),(2.65,2.7,2.65)),.05,cut=True); f.put(scap((0,.45,0),(0,.45,6),1.08),.1,cut=True); f.add(lambda x,y,z: -.05*np.maximum(np.exp(-((np.sin(y*3.6))/.10)**2),np.exp(-((np.sin(np.arctan2(z,x)*8+np.floor(y*3.6/PI)*1.6))/.12)**2)*(z < 2.7)),.3); return f.ground(-.4)
IG = igloo(); put(IG,'snow',(17.4,gy(17.4,-64.4)-.05,-64.4),.35,.03,.3); fix('penguin',17.0,gy(17,-64.8)+.0,-64.8,.4)
def berg(seed): R = random.Random(seed); f = Field((-2.6,-1.2,-2.4),(2.6,3.2,2.4),.2); [f.put(sbox((R.uniform(-.8,.8),R.uniform(.1,.7),R.uniform(-.7,.7)),(R.uniform(.7,1.5),R.uniform(.7,1.5),R.uniform(.7,1.3)),.14,(R.uniform(-.25,.25),R.uniform(0,3),R.uniform(-.25,.25))),.1) for _ in range(5)]; f.add(lambda x,y,z: (fbm(x*1.1,y*.9,z*1.1,seed,3)-.5)*.3); return f.ground(-1.)
BG = [berg(2),berg(7),berg(12)]
for x, z, k, a, y in ((24.4,-52.6,0,.4,-.5),(35.6,-54.4,1,1.2,-.5),(42.2,-51.6,2,2.,-.6),(13.8,-57.6,1,.3,None),(30.2,-66,2,.9,None),(29.8,-59.4,0,2.2,None),(30.4,-51.6,1,.1,None),(44.6,-60.4,0,1.7,None),(33,-63,1,2.6,None),(26.6,-66.6,2,1.4,None)): put(BG[k],'ice',(x,(gy(x,z)-.35) if y is None else y,z),a,.1,.36)
pond_water(20.6,-52.4,6.6,3.8,'waterI'); pond_water(38.6,-53,6,4.2,'waterI'); [bx(x-w,x+w,-.18,.02+.03*(i%2),z-d,z+d,'snow',.05) for i, (x, z, w, d) in enumerate(((18.4,-53.6,1.3,1.0),(21.6,-51.2,.9,.8),(36.8,-51.6,1.1,1.0),(40,-54,1.5,1.2)))]
fence([(12,-46.4),(46,-46.4),(46,-76),(12,-76)],'glass',[(0,3.2,3.2),(0,31,3.2)],True,1.25); board('polar',29,-45.6,0,6.4,3.6); [panel_(n,x,-45.3,0) for n, x in (('pPenguin',19),('pPolar',39))]; face('po4',12.8,1.9,-46.2,0,1.2)
R_ = random.Random(5); PEN = []
while len(PEN) < 17:
    x, z = R_.uniform(13.6,28.6), R_.uniform(-66,-48); 
    if all(math.hypot(x-a,z-b) > 1.7 for a, b in PEN) and float(shore(np.array([x]),np.array([z]))[0]) > .5 and not (13.6 < x < 21.6 and -68 < z < -58): PEN.append((x,z))
many('penguin penguin penguin penguinChick',PEN,.95,4); fix('penguin',18.4,.04,-53.6,.4); fix('penguinChick',21.6,.06,-51.2,1.)
many('polarBear polarBear polarCub polarCub polarBear',[(36.6,-61.4,.5),(43,-57.4,-.6),(38.8,-59.4,.3),(41,-62.6,.7),(33.6,-49,1.1)]); fix('polarBear',40,.06,-54,.6); many('seal walrus seal sealPup sealPup walrus sealBall arcticFox arcticFox seal',[(32,-56.8,.6),(29.4,-54.6,.3),(27.4,-48.6,.8),(33,-58.4,1.2),(27.8,-57.6,.2),(27.6,-62.6,.4),(24.2,-58.6,.1),(43.4,-49,-.4),(41.6,-66,.4),(44,-54,-1.)]); many('snowman iceBlock iceBlock iceBlock fishBucket fishBucket',[(26,-69-.4+3,.2),(14,-49.4,.5),(35.4,-65.6,.9),(44,-68.6,.2),(16.2,-48.2,0),(37.4,-48.2,0)]); surfg('pol0',13.4,28,-62,-47.6); surfg('pol1',31.6,45,-67,-47.6)
