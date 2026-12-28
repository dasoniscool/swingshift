# ── ocean world, rainforest hall, reptile house
AF = FLOOR
def tank(x0, x1, z0, z1, y0, y1, sides, base=.0, m='steel'): # glass walls: sides = [(side, from, to)] in metres along it
    for k, u0, u1 in sides:
        s = Side(k,x0,x1,z0,z1); n = max(1,round((u1-u0)/3)); s.quad(u0,u1,y0+.3,y1,0,'pane',glass=True); s.solid(u0,u1,y0,y1,-.12,.12); s.bx(u0,u1,y0,y0+.32,-.2,.2,m,.03,False); s.bx(u0,u1,y1-.04,y1+.14,-.16,.16,m,.03,False); [s.bx(u0+(u1-u0)*i/n-.07,u0+(u1-u0)*i/n+.07,y0+.3,y1,-.1,.1,m,.01,False) for i in range(n+1)]
def tube(x, z, r, y0, y1, n=12, gap=(), base='navy', top='navy'): # a round tank
    p = lambda a, q=r: (x+math.cos(a)*q, z+math.sin(a)*q)
    for i in range(n):
        if i in gap: continue
        a, b = i*PI2/n, (i+1)*PI2/n; A, B = p(a), p(b); quads([(B[0],y0,B[1]),(A[0],y0,A[1]),(A[0],y1,A[1]),(B[0],y1,B[1])],[(0,1,2,3)],'pane',glass=True); m = p((a+b)/2, r*math.cos(PI/n)); tilted((m[0],(y0+y1)/2,m[1]),(.14,y1-y0,2*r*math.sin(PI/n)),(0,-(a+b)/2,0)); rod((A[0],y0,A[1]),(A[0],y1,A[1]),.05,'steel',6)
    turned([(r-.16,0),(r+.18,0),(r+.18,.34),(r-.16,.34),(r-.16,0)] if gap else [(0,0),(r+.22,0),(r+.22,y0-AF),(0,y0-AF)],x,AF,z,base,n*2); turned([(r-.16,0),(r+.16,0),(r+.16,.22),(r-.16,.22),(r-.16,0)],x,y1-.02,z,top,n*2)
# ocean world
wx0, wx1, wz0, wz1, WH = 58, 93, -76, -36, 10.4
room(wx0,wx1,wz0,wz1,WH,'plB','plN','tilesD',{'s':[(5,9.4,0,4.6),(20,25,0,4.6),(11.4,17.4,1.4,4.6,'steel'),(27,33,1.4,4.6,'steel')],'w':[(29,33,0,4.6),(8,16,5.4,8.6,'steel')]},'plD',.6)
[Side('s',wx0,wx1,wz0,wz1).bx(u,u+.5,0,WH,0,.4,'trimW',.05,True) for u in (0,10.2,18.6,26,34.5)]; bx(wx0-.5,wx1+.5,WH-.05,WH+.7,wz0-.5,wz1+.5,'trimW',.1); flat(wx0+.2,wx1-.2,wz0+.2,wz1-.2,WH+.71,'roof'); board('ocean',75.5,-35.3,0,9.4,7.2,False,False,0.); [face(n,x,2.7,-35.36+.0,0,1.7) for n, x in (('po3',68.6+1,),('po4',84.0+1.6))]
for i in range(9): x = wx0+2+i*4; tb((x,WH+1.5,wz1+.1),(3.0,1.8,.24),(0,0,0),('teal','blue')[i%2],.4,True) # a crest of waves
sm = Side('n',66.4,wx1-.6,wz0+.6,0); T0_, T1_ = -54., 66. # the great tank
flat(66,92.4,-75.4,T0_,AF+.02,'sandZ'); face('mSea',79.2,4.4+.6,-75.34,0,26.4,8.6); face('mSea',92.34,4.4+.6,-64.7,-PI/2,21.4,8.6)
tank(66,92.4,-75.4,T0_,AF,5.0,[('s',0,17),('s',19.6,26.4),('w',0,17.2),('w',20,21.4)]); [face(n,x,1.0,-53.6,0,1.9) for n, x in (('pShark',72),('pTurtle',88.6))]
def reef(seed, w=2.6, h=2.4): R = random.Random(seed); f = Field((-w-1,-.5,-w),(w+1,h+1.4,w),.17); [f.put(ell((R.uniform(-.6,.6)*w,R.uniform(0,.55)*h,R.uniform(-.5,.5)*w),(R.uniform(.4,.75)*w,R.uniform(.35,.6)*h,R.uniform(.35,.6)*w)),.5) for _ in range(6)]; f.put(ell((R.uniform(-.3,.3)*w,h*.25,0),(w*.42,h*.36,w*2)),.4,cut=True); f.add(lambda x,y,z: (fbm(x*1.6,y*1.6,z*1.6,seed,3)-.5)*.55); return f.ground(-.3)
RF = [reef(4),reef(11,3.4,3.0),reef(17,1.6,1.3)]
for x, z, k, a in ((72,-70,1,.2),(86.6,-70.6,1,2.4),(80,-62,0,1.),(89.6,-60.6,0,2.),(70,-60,2,.4),(84,-57.4,2,1.4),(75.6,-65,2,2.2),(75.4,-73.6,0,.5)): put(RF[k],'rockG',(x,AF-.1,z),a,.12,.36)
for n, x, y, z, a in (('shark',74,4.6,-65,1.2),('shark',85,6.4,-68,-1.6),('shark',80,2.6,-57.6,1.5),('orca',82,6.6,-61.6,-1.3),('dolphin',71,6.0,-58,.9),('dolphin',73.6,7.0,-60.4,.8),('manta',88,3.6,-65,-.4),('manta',77.6,5.6,-71,.7),('seaTurtle',70.4,2.4,-64.6,.5),('seaTurtle',87.6,5.2,-57.4,-.8),('seaTurtle',79,3.9,-66.6,2.),('clownfish',72.4,3.6,-67,.5),('blueTang',77,1.6,-60.6,1.3),('blueTang',77.9,2.0,-61.2,1.1),('angelfish',83.4,1.9,-59.6,-.6),('angelfish',84.4,2.3,-60.4,-.5),('angelfish',90,2.6,-56.4,.3),('pufferfish',74.4,2.0,-57.4,.4),('blueTang',88.4,1.9,-73,.2),('clownfish',69,1.7,-73,.9),('blueTang',68.4,3.3,-70.6,1.),('octopus',80,2.55,-62,.3)): fix(n,x,y,z,a,.95)
many_ = lambda L, y, p=.93: [fix(n,x,y,z,a,p) for n, x, z, a in L]
many_([('chest',84.6,-65,.3),('diverHelmet',81.6,-65.6,.6),('coralPink',69,-57,.2),('coralOrange',74,-55.8,1.),('coralViolet',82,-55.6,2.),('brainCoral',91,-58,.4),('anemone',86.6,-62.4,0),('tubeSponge',78,-69.4,.4),('coralPink',90.4,-68,2.),('coralOrange',69.4,-67,.6),('kelpTall',67.6,-62,0),('kelpTall',91.4,-64,1.),('kelpTall',83,-74,2.),('kelpTall',79.4,-74.2,.4),('clam',77.4,-56,.3),('starfish',70.6,-55.4,.2),('starfish',87.6,-55.6,1.),('crab',89.4,-55.4,2.),('coralViolet',74,-68.6,.7),('anemone',71.4,-62.4,1.),('tubeSponge',87.4,-66.6,2.),('brainCoral',80.6,-69.6,1.),('seahorse',68,-60.4,.8),('seahorse',91.2,-62.2,-.7)],AF+.03); surfg('reef0',67,91.6,-74,-55)
# the yellow submarine
sb_ = [(0,-3.1),(.7,-2.95),(1.2,-2.3),(1.4,-1.2),(1.42,1.2),(1.2,2.3),(.6,3.2),(0,3.4)]; o = spin([(r,y) for r, y in sb_],0,0,0,'yellow',26); o.transform(Matrix.Rotation(PI/2,4,'Y')); o.location = g(86.4,2.0,-47); OB.append(o); tilted((86.4,2.0,-47),(6.0,2.3,2.3),(0,0,0)); bx(85.4,87.2,3.2,4.3,-47.6,-46.4,'yellow',.3); rod((86,4.2,-47),(86,5.3,-47),.07,'steel',8); rod((86,5.3,-47),(86,5.3,-46.4),.09,'steel',8); [(rod((86.4+u,2.2,-47+s*1.3),(86.4+u,2.2,-47+s*1.5),.42,'steel',16), rod((86.4+u,2.2,-47+s*1.45),(86.4+u,2.2,-47+s*1.53),.31,'cGlass',14)) for u in (-1.5,0,1.5) for s in (-1,1)]; [tb((83.3-.2,2.0,-47),(.12,1.6,.34),(k*PI/3,0,0),'red',.03,False) for k in range(3)]; [bx(u-.2,u+.2,AF,1.0,-48.2,-45.8,'red',.05) for u in (84.8,88.0)]
# round reef in the middle of the hall, jellyfish along the wall, a touch pool
tube(74,-45.6,3.7,AF+.3,5.4,16,(3,4),'teal'); disc(74,-45.6,0,3.6,AF+.03,'sandZ',28); put(RF[0],'rockG',(74,AF-.1,-45.8),.8,.12,.36)
for i, n in enumerate('clownfish blueTang angelfish clownfish blueTang pufferfish angelfish blueTang clownfish'.split()): a = i*2.4; r = 1.5+(i%3)*.6; fix(n,74+math.cos(a)*r,1.1+i*.43,-45.6+math.sin(a)*r,a+1.6,.95)
many_([('coralPink',72.2,-44,0),('anemone',75.8,-44.2,1.),('coralViolet',75.6,-47.6,2.),('seahorse',72,-46.8,.3),('starfish',74,-43.2,0)],AF+.03)
for i, z in enumerate((-51,-47.4,-43.8,-40.2)): tube(91.0,z,1.15,AF+.75,5.6,12,(),('purple','navy')[i%2],('purple','navy')[i%2]); disc(91.0,z,0,1.05,AF+.78,('glowP','glowB')[i%2],16); [fix(('jellyfish','jellyfishBlue')[(i+k)%2],91.0+.1*k,1.5+k*1.35+.2*i,z-.05*k,i+k,.95) for k in range(3)]; LAMPS.append((90.2,1.8,z+1.8,60))
tpx, tpz = 64.2, -43.6; turned([(2.5,0),(2.9,0),(2.95,.85),(2.45,.85),(2.4,.3),(0,.3)],tpx,AF,tpz,'stone',30); disc(tpx,tpz,0,2.45,AF+.52,'waterI',30); cylsolid(tpx,tpz,2.45,0,AF+.42); [tilted((tpx+math.cos(a)*2.68,.55,tpz+math.sin(a)*2.68),(.5,.95,1.1),(0,-a,0)) for a in [i*PI/8 for i in range(16)]]; many_([('starfish',63,-43,0),('crab',65.4,-44.6,1.),('seahorse',64.4,-42.4,.3),('starfish',64.8,-45,1.)],AF+.44); fix('manta',63.4,AF+.46,-44.6,.6,.8); face('pOcto',61.4-2.72,2.0,-43,PI/2,2.); board('feed',61.0,-37.0,PI,1.6,2.0,False,False) if False else None
# stairs to the walk over the water
ramp(59.6,59.6,0,0,0,0) if False else None; cy = 5.2
for i in range(16): bx(59.0,61.0,AF,AF+(i+1)*(cy-AF)/16,-54.4-i*.42-.42,-54.4-i*.42,'steel',.0,False)
tilted((60,AF+(cy-AF)/2-.05,-57.9),(2.0,.2,math.hypot(6.9,cy-AF)+.1),(math.atan2(cy-AF,6.75),0,0)); solid(59,61,0,2.4,-61.1,-59); 
for x in (58.95,61.05): rod((x,AF+1.2,-54.4),(x,cy+1.2,-61.1),.05,'steel',6)
deck(59,65.6,cy,-75,-61.1,[(65.6,-75,65.6,-71),(65.6,-67.6,65.6,-61.1),(61.1,-61.1,65.6,-61.1)],False); deck(65.6,84,cy,-70.9,-68.4,[(65.6,-70.9,84,-70.9),(65.6,-68.4,78,-68.4)],False); [rod((x,cy,-69.6),(x,WH-.3,-69.6),.06,'steel',7) for x in (70,76,82)]; surfg('walkover',60,65,-74,-62); [hang(x,WH-.3,7.9,z,.5,'navy',e) for x, z, e in ((62,-68,260),(62,-50,420),(70,-40.4,420),(80,-40.4,420),(82.6,-50.6,360),(68,-50.6,360),(87,-40,260))]; [LAMPS.append((x,8.8,z,700)) for x, z in ((72,-60),(86,-60),(79,-71))]
[bx(x0,x1,AF,AF+.62,z0,z1,'teal',.08) for x0, x1, z0, z1 in ((67,71,-51.2,-50.2),(80,84,-51.6,-50.6),(68,71.6,-38.6,-37.6))]; an_ = lambda n, x, z, a, p=.94: fix(n,x,AF+.01,z,a,p); an_('mapBoard',78.6,-37.6,PI); an_('fishBucket',63.6,-40,0); an_('plushTurtle',60.4,-39,.5); an_('viewer',69.4,-52.6,PI); an_('viewer',85.8,-52.6,PI); surfg('aqua0',61,90,-53,-37)
STR = [[x,9.7,-56.,.5,36.,1500.] for x in (62.5,70.5,78.5,86.5)]; [bx(q[0]-.25,q[0]+.25,9.8,10.0,-74,-38,'lampW',0,False) for q in STR]
face('mSea',58.66,3.4+.4,-50.4+0.6-.0+4,PI/2,0.01) if False else None
# rainforest hall: glass on steel ribs
hx0, hx1, hz0, hz1 = 53, 92, -29, 9; hw = 4.4; hr = 9.2; mx_ = (hx0+hx1)/2; W2 = (hx1-hx0)/2; NA = 10; arc = lambda i: (mx_-W2*math.cos(PI*i/NA), hw+hr*math.sin(PI*i/NA))
for i in range(NA): # the vault
    (xa, ya), (xb, yb) = arc(i), arc(i+1); L = math.hypot(xb-xa,yb-ya); al = math.atan2(yb-ya,xb-xa); tilted(((xa+xb)/2,(ya+yb)/2,(hz0+hz1)/2),(L,.14,hz1-hz0),(0,0,al))
    for k in range(8): z0, z1 = hz0+(hz1-hz0)*k/8, hz0+(hz1-hz0)*(k+1)/8; quads([(xa,ya,z1),(xb,yb,z1),(xb,yb,z0),(xa,ya,z0)],[(0,1,2,3)],'pane',glass=True)
    rod((xa,ya,hz0),(xa,ya,hz1),.09,'white',6)
for k in range(9): z = hz0+(hz1-hz0)*k/8; wire([(*arc(i),z) for i in range(NA+1)],.14,'white',7,2); [rod((x,0,z),(x,hw,z),.16,'white',8) for x in (hx0,hx1)]
for sx, k in ((hx0,'w'),(hx1,'e')): s = Side(k,hx0,hx1,hz0,hz1); gl_ = [(0,16),(21,38)] if k == 'w' else [(0,38)]; [(s.quad(a,b,.8,hw,0,'pane',glass=True), s.bx(a,b,0,.8,-.2,.2,'brickT',.03,True), s.solid(a,b,.8,hw,-.1,.1), s.bx(a,b,hw*.6,hw*.6+.08,-.05,.05,'white',0)) for a, b in gl_]; s.bx(0,s.W,hw-.1,hw+.1,-.14,.14,'white',.03,True); k == 'w' and s.solid(16,21,3.9,hw,-.1,.1)
for sz, k in ((hz0,'n'),(hz1,'s')): # the ends, with wide doors
    s = Side(k,hx0,hx1,hz0,hz1); d0, d1 = (18.4,24.4) if k == 's' else (15,21); [(s.bx(a,b,0,.8,-.2,.2,'brickT',.03,True), s.solid(a,b,.8,hw,-.1,.1), s.quad(a,b,.8,hw,0,'pane',glass=True)) for a, b in ((0,d0),(d1,39))]; s.solid(d0,d1,4.1,hw,-.1,.1)
    for i in range(1,NA): u = i*3.9; h = hw+hr*math.sin(math.acos(1-2*u/39.)); s.rod((u,.8 if not d0 < u < d1 else hw,0),(u,h,0),.07,'white',6)
    for i in range(NA): (xa, ya), (xb, yb) = arc(i), arc(i+1); xs_ = sorted((xa,xb)); zz = sz; quads([(xa,hw,zz),(xb,hw,zz),(xb,yb,zz),(xa,ya,zz)],[(0,1,2,3)],'pane',glass=True); solid(xs_[0],xs_[1],hw,(ya+yb)/2,zz-.08,zz+.08)
    s.rod((0,hw,0),(39,hw,0),.1,'white',7); s.rod((3,7.4,0),(36,7.4,0),.06,'white',6); [s.bx(u-.14,u+.14,0,hw,-.2,.2,'white',.04,True) for u in (d0,d1)]
board('rain',74.4,9.45,0,6.4,5.4,False,False,0.); board('rain',74-0,-29.45,PI,5.6,5.4,False,False,0.); board('gorillas',71.6,-7.4+.6,-PI/2,4.2,2.7); [panel_(n,x,z,a) for n, x, z, a in (('pGorilla',72.2,-3.4,-PI/2),('pParrot',66,-17.4,0),('pSloth',58.6,-7.8,PI),('pLemur',62.6,-22.2,PI))]
def fallrock(): # rock with a waterfall and a hollow behind it
    f = Field((-8.6,-1,-4.6),(8.6,9.4,6.6),.26); [f.put(sbox(c,h,.6,r),.7) for c, h, r in (((-4.6,2.6,-1),(3.0,3.4,2.4),(0,.2,.05)),((4.4,3.0,-1.2),(3.0,3.9,2.4),(0,-.15,-.05)),((0,4.6,-1.8),(3.8,3.4,2.0),None),((-6.6,1.0,2.4),(1.6,1.8,1.8),(0,.4,0)),((6.6,1.1,2.2),(1.6,2.0,1.8),(0,-.3,0)))]; f.put(ell((0,1.9,.8),(3.0,2.6,2.6)),.5,cut=True); f.put(scap((0,1.4,1),(-8.6,1.3,.6),1.25),.4,cut=True); f.put(ell((0,8.0,0),(1.5,.9,3.4)),.3,cut=True); return rockify(f,.42,12,1.2).ground(-.8)
FR = soft(fallrock(),1); put(FR,'rockM',(84,-.2,-26.4),0,.06,.42); pond_water(84,-24,4.4,2.7,'water',-.12)
for k in range(9): x = 82.75+k*.29; quads([(x,7.2,-26.6),(x+.24,7.2,-26.6),(x+.24,6.9-.1*(k%2),-25.2),(x,6.9-.1*(k%2),-25.2),(x,-.12,-24.5+.12*(k%3)),(x+.24,-.12,-24.5+.12*(k%3))],[(3,2,1,0),(4,5,2,3),(3,2,5,4)],'waterI')
def jungle(x, z, h, seed): # a giant tree with buttress roots, crown under the glass
    f = Field((-2.8,-.6,-2.8),(2.8,h*.72,2.8),.17); f.put(scap((0,-1,0),(.2,h*.8,0),.95,.5),0); [f.put(sbox((math.cos(a)*.95,.7,math.sin(a)*.95),(1.0,1.5,.16),.12,(0,-a,-.62 if False else 0),.25),.4) for a in [i*PI2/6+seed for i in range(6)]]; f.add(lambda x,y,z: (fbm(x*1.6,y*.6,z*1.6,seed,3)-.5)*.28); y = gy(x,z); put(f,'barkG',(x,y-.1,z),0,.1,.34); R = random.Random(seed); B = [(x+math.cos(a)*2.4,y+h*.82+R.uniform(-.4,.4),z+math.sin(a)*2.4,1.7) for a in [i*PI2/5+seed for i in range(5)]]+[(x,y+h*.92,z,2.0)]; foliage(B,260,1.0,1,seed,.62,.8); [wire([(b[0],b[1]-.6,b[2]),(b[0]+.2,b[1]-2.4,b[2]+.1),(b[0]+.05,b[1]-3.6-R.random()*1.4,b[2])],.035,'vine',5,3) for b in B]; [rod((x,y+h*.55,z),(b[0],b[1]-.4,b[2]),.18,'barkG',7,.08) for b in B[:5]]; solid(x-1.6,x+1.6,y+h*.74,y+h*.92,z-1.6,z+1.6)
jungle(63,-13,10.6,2); jungle(86,-13.4,9.4,5); jungle(60.4,3.6,8.8,9); jungle(80.4,4.4,9.6,13)
for i, (x, z, h) in enumerate(((56,-26,6.4),(66,-25.6,7.6),(76.6,-22.6,7.),(90,-17,5.6),(56,-1,6.),(68.4,6,7.4),(89.6,6.4,5.2),(76.4,-14.4,7.6),(56.2,7,5.4))): palm(x,z,h,.12,i*1.3,60+i,dates=i%2 == 0,n=14)
jr = random.Random(9)
def free_(x, z, m=.6): return float(d_green(np.array([x]),np.array([z]))[0]) > m and float(shore(np.array([x]),np.array([z]))[0]) > .4 and not (71.6 < x < 91.4 and -11.4 < z < 8) and not (75.6 < x < 92 and z < -21.6)
nq = 0
while nq < 62:
    x, z = jr.uniform(54.2,91), jr.uniform(-28,8)
    if not free_(x,z): continue
    k = nq%4; broad(x,z,(10,13,8,15)[k],(2.4,1.1,3.0,.8)[k]*jr.uniform(.85,1.15),nq,(1,0,1,1)[k],None,(.42,.16,.30,.12)[k],(1.0,.12,1.5,.1)[k]); nq += 1
for i, (x, z) in enumerate(((55,-14),(58.4,-23.4),(65.4,-1.2),(70.4,-24.6),(90,-20.4),(63.4,-7.6),(66.8,-15.4))): flowers(x-1,x+1,z-1,z+1,9,i,None,('petP','petR','petV'))
# gorillas and orangutans, behind logs, with things to climb
fence([(73,-10.4),(91.2,-10.4),(91.2,7.6),(73,7.6)],'log',[(3,9,3.4)],True,1.2); rocks([(88,-6,2.9,.4),(85.6,-8.6,1.7,1.),(89.4,-2,2.3,2.2),(76.4,-8.4,1.7,.3)],'rockM')
for a, b in (((78,3,-6),(84,3.6,-7)),((84,3.6,-7),(87,4.2,0)),((78,3,-6),(77.6,3.4,1)),((77.6,3.4,1),(83,4.4,5.4)),((87,4.2,0),(83,4.4,5.4))): rod(a,b,.17,'bark',8); L = math.dist(a,b); tilted(tuple((p+q)/2 for p, q in zip(a,b)),(L,.3,.3),(0,yaw_(b[0]-a[0],b[2]-a[2]),math.asin((b[1]-a[1])/L)))
for x, y, z in ((78,3,-6),(84,3.6,-7),(87,4.2,0),(77.6,3.4,1),(83,4.4,5.4)): rod((x,-.2,z),(x,y+.9,z),.22,'bark',9,.17); solid(x-.2,x+.2,0,y+.9,z-.2,z+.2)
[wire([(81,3.2,-6.4),(81.2,1.8,-6.2),(81,.9,-6.3)],.05,'rope',5,3), turned([(.62,-.2),(.9,-.2),(.9,.2),(.62,.2),(.62,-.2)],81,.75,-6.3,'rub',20)]
many('gorilla gorilla gorilla orangutan orangutan chimp chimp monkey',[(80,-3,-1.),(85.4,-3.4,-.4),(88,3.6,-1.2),(77,4.6,-1.4),(82,1.4,-.6),(75.6,-2.6,-1.2),(84.6,6.2,-.6),(75.4,6.4,-1.)]); fix('orangutan',87.6,3.0,-6.2,-.8); fix('monkey',84,4.5,-7,-.5); many('bananaBunch bananaBunch tyre',[(79,-.6,0),(83.6,-1.6,1.),(86.6,1.6,0)])
many('lemur lemur lemur parrotRed parrotBlue parrotRed toucan sloth monkey capybara capybara frog frog iguana snakeGreen python chameleon frog lemur',[(64.6,-23,.2),(62,-24.4,.5),(60,-23.4,-.2),(66,-15,.4),(70,-15.6,-.3),(68,-9.4,1.),(72.4,-15.4,-.6),(58,-6.6+-.0,.3),(56.2,-8.6,.6),(80,-20,.6),(78,-19,1.4),(79.4,-23.6,.4),(88.6,-22,-.6),(70.4,-2.2,-.8),(60.4,-9.4,.5),(56.4,-22,1.),(65.6,3,.2),(90,-24,-1.),(61.4,-26.6,.4)])
[fix(('butterfly','butterflyOrange')[i%2],x,y,z,i*1.7,.9) for i, (x, y, z) in enumerate(((60,2.2,-16.6),(66,2.8,-21.6),(71.6,3.4,-17),(65,2.1,-10),(57.6,2.6,-3),(69,3.0,1),(77.6,2.4,-16.4),(63,3.6,-3)))]; [hang(x,y1,y1-1.6,z,.4,'green',e) for x, y1, z, e in ((62,12.0,-19,300),(74,13.2,-19,300),(70,13.4,0,300),(82,12.0,-4,300))]
# the walk among the crowns
for a, b, c, d in ((55.4,69,-9.6,-8.0),(69,70.8,-17,-8.0)): deck(a,b,4.6,c,d,[(a,c,b,c),(a,d,b,d)] if b-a > 5 else [(a,c+.0,a,-9.6),(b,-15.4,b,d),(a,c,b,c)])
ramp(75.6,70.8,0,4.6,-17,-15.4,'darkX') if False else ramp(77.4,70.8,0,4.6,-17,-15.4,'darkX'); surfg('canopy',56,68,-9.4,-8.2) if False else SURF.append(dict(n='canopy',y=4.62,r=[56,68.6,-9.4,-8.2],h=3.)); surfg('rain0',54,71,-28,-21); surfg('rain1',54,71,-6,8); surfg('rain2',74.6,90,-9,6.6); surfg('rain3',72.6,91,-20.6,-11.4)
# reptile house
rx0, rx1, rz0, rz1 = -44,-20,20,38; room(rx0,rx1,rz0,rz1,6.2,'plG','plW','tiles',{'n':[(9.6,14.4,0,4.2)],'s':[(9.6,14.4,0,4.2)],'w':[(3,7.4,1.6,4.4,'trimD'),(10.6,15,1.6,4.4,'trimD')]},'white',.5,'green'); gable(rx0,rx1,rz0,rz1,6.1,2.6,'roofG','x',.9,'plG'); board('reptiles',-32,38.35,0,5.6,5.0,False,False,0.); board('reptiles',-32,19.65,PI,5.6,5.0,False,False,0.); [turned([(.5,0),(.5,.3),(.36,.5),(.32,4.2),(.5,4.5),(.5,4.7)],x,0,z,'stone',16) and solid(x-.4,x+.4,0,4.7,z-.4,z+.4) for x in (-35.4,-28.6) for z in (19.2,38.8)]; [bx(-36,-28,4.7,5.0,min(z,w),max(z,w),'stone',.05) for z, w in ((18.6,20),(38,39.4))]
def vivarium(x0, x1, z0, z1, k, sand='sandZ', y=1.0): # a lit box with a glass front
    bx(x0,x1,AF,y,z0,z1,'darkX',.04); bx(x0,x1,y+2.3,y+2.6,z0,z1,'darkX',.04); fx = k in 'ew'; s = Side(k,x0,x1,z0,z1); [s.bx(a,b,y,y+2.3,-(x1-x0 if fx else z1-z0),0,'darkY',.02,True) for a, b in ((0,.12),(s.W-.12,s.W))]; q = Side(dict(n='s',s='n',e='w',w='e')[k],x0,x1,z0,z1); q.bx(0,q.W,y,y+2.3,-.08,0,'darkY',0,True); q.quad(q.W-.1,.1,y+.02,y+2.3,-.10,'pic',uv=[(lambda r: (r[a],r[b]))(SIGNS['mJun']) for a, b in ((0,1),(2,1),(2,3),(0,3))]); flat(x0+.1,x1-.1,z0+.1,z1-.1,y+.06,sand); s.quad(.12,s.W*.62,y+.06,y+2.3,-.05,'pane',glass=True); s.solid(.12,s.W*.62,y+.06,y+2.3,-.1,0); bx((x0+x1)/2-.7,(x0+x1)/2+.7,y+2.22,y+2.3,(z0+z1)/2-.2,(z0+z1)/2+.2,'bulb',0,False); LAMPS.append(((x0+x1)/2,y+2.4,(z0+z1)/2,70)); SURF.append(dict(n='viv',y=round(y+.07,3),r=[round(v,2) for v in (x0+.3,x1-.3,z0+.3,z1-.3)],h=2.0))
for i in range(3): vivarium(-43.4+i*3.0,-40.5+i*3.0,20.5,22.3,'s',('sandZ','soil','sandZ')[i]) if i < 2 else None
for i in range(2): vivarium(-28.6+i*4.0+.6,-25.2+i*4.0+.6,20.5,22.4,'s',('soil','sandZ')[i]); vivarium(-28.6+i*4.0+.6,-25.2+i*4.0+.6,35.6,37.5,'n',('sandZ','soil')[i]); vivarium(-43.4+i*4.0,-40.0+i*4.0,35.6,37.5,'n',('soil','sandZ')[i])
vivarium(-22.4,-20.5,25,29,'w','soil'); vivarium(-22.4,-20.5,30,34,'w','sandZ'); turned([(3.0,0),(3.4,0),(3.4,1.0),(3.0,1.0),(3.0,.05),(0,.05)],-34.6,AF,29,'stone',30); disc(-34.6,29,0,3.0,AF+.06,'sandZ',30); [tilted((-34.6+math.cos(a)*3.2,.6,29+math.sin(a)*3.2),(.4,1.1,1.3),(0,-a,0)) for a in [i*PI/8 for i in range(16)] if not 6 < a+.01 or True]
fix('komodo',-34.6,AF+.08,28.7,.9); fix('crocBaby',-33.2,AF+.08,27.6,2.6); fix('iguana',-36.4,AF+.08,30.2,.4); fix('tortoiseGiant',-27,AF+.01,29,.8); [hang(x,5.9,4.6,29,.42,'green',420) for x in (-38,-32,-26)]; an_('viewer',-30.2,26,.6); an_('infoSign',-38.6,33,2.4); surfg('rept',-42,-24,23.4,34.8); [face(n,x,3.0,37.44 if a else 20.56,a,1.7) for n, x, a in (('pSnake',-33.9,PI),('pCroc',-30.1,PI))]
