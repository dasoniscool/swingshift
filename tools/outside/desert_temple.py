# ── the temple: pylons, court, hall of columns, sanctuary; obelisks, seated kings and the avenue of rams in front
FLAG = []; TY = .2; tr = random.Random(5); COLS = ('lapis','limeW','clothR','limeW','turq','limeW')
def mass(b, holes, m, cap=None): [bx(*q[:4],q[4],q[5],m,0) for q in minus(b, holes)]
def frustum(x0, x1, z0, z1, y0, y1, ix, iz, m, nx=1): # leaning walls
    P = [(x0,y0,z1),(x1,y0,z1),(x1,y0,z0),(x0,y0,z0),(x0+ix,y1,z1-iz),(x1-ix,y1,z1-iz),(x1-ix,y1,z0+iz),(x0+ix,y1,z0+iz)]; quads(P,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)],m); n = 6; [solid(x0+ix*(i+.4)/n,x1-ix*(i+.4)/n,y0+(y1-y0)*i/n,y0+(y1-y0)*(i+1)/n,z0+iz*(i+.4)/n,z1-iz*(i+.4)/n) for i in range(n)]; [rod(P[i],P[i+4],.17,'limeW',8) for i in range(4)]
def cavetto(x0, x1, z0, z1, y, h=1.1, out=.6, w=.42): # hollow cornice painted like a row of palm leaves
    pr = [(0,0),(.04,.35),(.16,.62),(.42,.84),(1,1)]; [rod(a,b,.15,'limeW',8) for a, b in (((x0,y,z1),(x1,y,z1)),((x1,y,z1),(x1,y,z0)),((x1,y,z0),(x0,y,z0)),((x0,y,z0),(x0,y,z1)))]
    for k in 'nsew':
        s = Side(k,x0,x1,z0,z1); n = max(3,round(s.W/w)); vs, fs, mi = [], [], []
        for i in range(n+1):
            for a, b in pr: e = a*out; u = s.W*i/n; u = -e if i == 0 else s.W+e if i == n else u; vs.append(s.p(u,y+.12+b*h,e))
        K = len(pr)
        for i in range(n):
            for j in range(K-1): q = i*K+j; fs.append((q,q+K,q+K+1,q+1)); mi.append(i%6 if j < K-2 or 1 else 1)
        quads(vs,fs,COLS,mi)
    bx(x0-out,x1+out,y+.12+h,y+.12+h+.28,z0-out,z1+out,'limeW',0,True); solid(x0-out*.4,x1+out*.4,y,y+h,z0-out*.4,z1+out*.4)
def wrapc(x, z, r, y0, y1, name, a0=0., a1=2*PI, n=16, rep=2): # a picture round a column
    S = SIGNS[name]
    for q in range(rep):
        vs, fs, uv = [], [], []; b0, b1 = a0+(a1-a0)*q/rep, a0+(a1-a0)*(q+1)/rep; m = n//rep
        for i in range(m+1): a = b0+(b1-b0)*i/m; vs += [(x+math.cos(a)*r,y0,z-math.sin(a)*r),(x+math.cos(a)*r,y1,z-math.sin(a)*r)]
        for i in range(m): fs.append((2*i,2*i+2,2*i+3,2*i+1)); u, v = S[0]+(S[2]-S[0])*i/m, S[0]+(S[2]-S[0])*(i+1)/m; uv += [(u,S[1]),(v,S[1]),(v,S[3]),(u,S[3])]
        quads(vs,fs,'carved',uv=uv)
def bell(x, y, z, pr, cols, n=24, k=1): # flower on top of a column, petals in turn
    vs, fs, mi = [], [], []; K = len(pr)
    for i in range(n): a = i*2*PI/n; vs += [(x+math.cos(a)*r,y+h,z-math.sin(a)*r) for r, h in pr]
    for i in range(n):
        for j in range(K-1): p, q = i*K+j, ((i+1)%n)*K+j; fs.append((p,q,q+1,p+1)); mi.append((i//k)%len(cols))
    o = quads(vs,fs,cols,mi); return o
def papyrus(x, z, h, r=.95, y=TY, broken=None, pic_=True):
    e = broken or h; turned([(0,0),(r*1.45,0),(r*1.45,.22),(r*1.3,.38),(0,.38)],x,y,z,'limeW',24); pr = [(r*.86,.38),(r*.99,.75),(r*1.02,1.5),(r*.96,h*.45),(r*.84,h*.72)]; pr = [p for p in pr if p[1] < e]
    if broken: pr += [(r*.9,e)]; turned(pr+[(0,e+.1)],x,y,z,'lime',22); [hewn((x+tr.uniform(-.4,.4),y+e+.1,z+tr.uniform(-.4,.4)),(.7,.35,.6),'lime',tr.randrange(999),.08,1,.08,tr.random()*3) for _ in range(4)]
    else:
        turned(pr,x,y,z,'limeW',24); yy = y+h*.72; [turned([(r*.855,i*.14),(r*.90,i*.14+.03),(r*.90,i*.14+.10),(r*.855,i*.14+.13)],x,yy,z,m,24) for i, m in enumerate(('turq','gold','clothR','gold','lapis'))]; b0 = yy+.70; hh = y+h-.62-b0; q = r/.95; bell(x,b0,z,[(.80*q,0),(.86*q,hh*.35),(1.02*q,hh*.65),(1.42*q,hh*.94),(1.52*q,hh)],('turq','limeW','lapis','limeW','clothR','limeW'),30); turned([(1.52*q,0),(0,.02)],x,b0+hh,z,'limeW',30); bx(x-r*.85,x+r*.85,y+h-.62,y+h,z-r*.85,z+r*.85,'limeW',0,False)
        pic_ and wrapc(x,z,r*1.035,y+1.55,y+h*.45,tr.choice(('hierA','hierB','beasts','sceneC','sceneA')),tr.random()*6,tr.random()*0+6.283+0,24,2) if False else None
        if pic_: a = tr.random()*6; [turned([(r*1.0,q_),(r*1.045,q_+.02),(r*1.045,q_+.12),(r*1.0,q_+.14)],x,y,z,'gold',24) for q_ in (1.30,h*.45+.02)]; wrapc(x,z,r*1.035,y+1.44,y+h*.45,tr.choice(('hierA','hierB','beasts','sceneC','sceneA')),a,a+2*PI,24,2)
    solid(x-r*.86,x+r*.86,y,y+e,z-r*.86,z+r*.86)
# platform and floor
bx(48,90,-1,TY,-66,-18,'limeD',0); bx(41.4,48,-1,TY,-45.2,-38.8,'limeD',0); tilted((40.9,.06,-42),(1.2,.2,6),(0,0,.17)); quads([(40.3,-.02,-39),(41.4,TY,-39),(41.4,TY,-45),(40.3,-.02,-45)],[(0,1,2,3)],'limeD')
# pylons
for z0, z1 in ((-67.5,-45),(-39,-16.5)):
    frustum(41.6,49.2,z0,z1,-.4,14.6,1.05,.95,'lime'); cavetto(42.65,48.15,z0+.95,z1-.95,14.6,1.2,.65)
    lean = lambda y, d=.05: 41.6+1.05*(y+.4)/15-d
    for (n_, w_, h_), zc in zip((('godA',4.6,9.2),('sceneB',6.6,7.6),('godB',4.6,9.2)) if z0 < -50 else (('godB',4.6,9.2),('sceneB',6.6,7.6),('godC',4.6,9.2)), (z0+4.6,(z0+z1)/2,z1-4.6)): y0, y1 = 2.6, 2.6+h_; pic([(lean(y0),y0,zc-w_/2),(lean(y0),y0,zc+w_/2),(lean(y1),y1,zc+w_/2),(lean(y1),y1,zc-w_/2)],n_,'carved')
    for i in range(5): zc = z0+3+(z1-z0-6)*i/4; pic([(lean(12.2),12.2,zc-2.05),(lean(12.2),12.2,zc+2.05),(lean(13.5),13.5,zc+2.05),(lean(13.5),13.5,zc-2.05)],'frieze','carved')
    for zc in (z0+7.4,z1-7.4): bx(40.6,41.8,-.3,1.3,zc-.6,zc+.6,'granite',.05); rod((41.1,1.3,zc),(41.3,19.5,zc),.19,'darkY',10,.12); sphere(.24,41.3,19.6,zc,'gold',n=10); [bx(41.2,42.6,y,y+.28,zc-.24,zc+.24,'brass',.02,False) for y in (6,11)]; FLAG.append((zc,int(zc)%2))
bx(42.4,48.2,9.2,11.0,-45.6,-38.4,'lime',0); cavetto(42.4,48.2,-45.4,-38.6,11.0,1.0,.55); panel(Side('w',42.4,48.2,-45,-39),'wings',3,10.1,1.6,.04,5.8); [bx(42.2,48.6,TY,9.2,z,z+.55,'limeW',0) for z in (-45.4,-39.15)]; [panel(Side(k,*q),'hierC',3.1,4.6,6.4,.02,3.0) for k, q in (('s',(42.2,48.6,-60,-44.85)),('n',(42.2,48.6,-39.15,-20)))]
# court: walls, columns on both sides under a roof you can walk on
WX0, WX1, WZ0, WZ1 = 49, 89.4, -65.4, -18.6; HX = 66.
mass([49,HX+.6,TY,8.6,WZ0,WZ0+1.1],[(58.5,61.5,TY,4.2,WZ0-1,WZ0+2)],'lime'); mass([49,HX+.6,TY,8.6,WZ1-1.1,WZ1],[(56.4,59.4,TY,4.2,WZ1-2,WZ1+1)],'lime')
for zc, s in ((-60.6,1),(-23.4,-1)):
    for i, x in enumerate((52.2,56.0,59.8,63.6)): papyrus(x,zc,7.4,.82,broken=(2.6 if (i == 3 and s > 0) else None))
    zz = sorted((zc+s*1.1, WZ0+1.1 if s > 0 else WZ1-1.1)); x1 = 62.0 if s > 0 else HX
    if s > 0: bx(49.4,x1,TY+7.4,8.6,zz[0],zz[1],'limeD',0)
    else: [bx(a,b,TY+7.4,8.6,c,d,'limeD',0) for a, b, c, d in ((49.4,HX,zz[0],-21.6),(49.4,50.4,-21.6,zz[1]),(59.2,HX,-21.6,zz[1]))]
    s2 = Side('s' if s > 0 else 'n',49.4,x1,zc+s*1.1 if s < 0 else -90,zc+s*1.1); [panel(s2,'frieze',(i+.5)*s2.W/4,8.0,1.05,.02,s2.W/4) for i in range(4)]; bx(49.4,x1,8.6,8.9,zc+s*1.1-(.25 if s > 0 else .35),zc+s*1.1+(.35 if s > 0 else .25),'limeW',.03)
    wl = Side('s' if s > 0 else 'n',49.4,HX,-90 if s > 0 else WZ1-1.1,WZ0+1.1 if s > 0 else 0); [panel(wl,n_,u if s > 0 else wl.W-u,3.9,5.0,.02) for n_, u in ((('hierA',2.2),('hierB',6.0),('godB',14.6)) if s > 0 else (('godA',12.2),('hierA',15.2)))]
ramp(50.6,58.8,TY,8.6,-21.4,-19.9,'limeD')
# fallen stones in the court
for i in range(16): x, z = tr.uniform(51,65), tr.choice((tr.uniform(-58,-47),tr.uniform(-37,-27))); q = tr.uniform(.4,1.1); hewn((x,TY+q*.42,z),(q*1.5,q,q*1.1),'lime',i+50,.08,2,.08,tr.random()*3,(tr.uniform(-.1,.1),tr.uniform(-.15,.15))); q > .7 and solid(x-q*.6,x+q*.6,TY,TY+q*.85,z-q*.6,z+q*.6)
o_ = turned([(0,0),(.80,0),(.84,.1),(.80,2.6),(0,2.7)],0,0,0,'limeW',22); o_.transform(Matrix.Rotation(PI/2,4,'X')@Matrix.Rotation(0,4,'Y')); o_.transform(Matrix.Rotation(.5,4,'Z')); o_.location = g(62.6,TY+.74,-53.6); tilted((63.2,TY+.7,-54.7),(1.3,1.4,2.7),(0,.5,0))
turned([(0,0),(1.3,0),(1.3,.3),(.9,.45),(.9,1.0),(1.1,1.1),(0,1.1)],57.4,TY,-42,'granite',28); solid(56.4,58.4,TY,TY+1.1,-43,-41); bowl(57.4,TY+1.1,-42,.9,.7,120)
# hall of columns
HY = 9.6; HZ = (-57.4,-26.6); D0 = (HX-1,HX+2,TY,6.4,-45.2,-38.8)
mass([HX,HX+1.1,TY,HY,WZ0,WZ1],[D0,(HX-1,HX+2,TY,4.4,-62.4,-59.8)],'lime'); mass([HX+1.1,81.4,TY,HY,HZ[0],HZ[0]+1],[(73.2,76.4,TY,3.9,HZ[0]-1,HZ[0]+2)],'lime'); mass([HX+1.1,81.4,TY,HY,HZ[1]-1,HZ[1]],[(73.6,76.6,TY,4.4,HZ[1]-2,HZ[1]+1)],'lime'); mass([81.4,82.4,TY,HY+.6,WZ0,WZ1],[(80,83,TY,5.2,-44.1,-39.9),(80,83,TY,3.6,-54.4,-52.0),(80,83,TY,3.6,-32.0,-29.6)],'lime')
sW = Side('w',HX,81,HZ[0],HZ[1]); cavetto(HX+.05,HX+1.05,-46.4,-37.6,6.7,.8,.4); panel(sW,'wings',sW.W/2,8.6,1.7,.03,6.4); [panel(sW,n_,u,4.2,5.6,.03) for n_, u in (('godC',3.4),('hierA',8.0),('hierB',22.6),('godA',27.2))]
for x in (69.8,73.9,78.0):
    for z in (-53.0,-47.7,-36.3,-31.0): papyrus(x,z,9.4,1.05 if z in (-47.7,-36.3) else .95)
rf = [(67.1,71.6,-57.4,-46.6),(71.8,76.0,-57.4,-46.6),(76.2,81.4,-57.4,-52),(67.1,71.6,-37.4,-26.6),(76.2,81.4,-37.4,-26.6),(71.8,76.0,-31.4,-26.6)]; [bx(a,b,HY,HY+.8,c,d,'limeD',0) for a, b, c, d in rf] # some slabs have fallen in
for a, b, c, d in rf: pic([(a,HY-.02,c),(b,HY-.02,c),(b,HY-.02,d),(a,HY-.02,d)],'stars','pic')
[bx(a,b,HY+2.4,HY+3.1,-47.0,-37.0,'limeD',0) for a, b in ((67.1,71.6),(71.8,76.0),(76.2,81.4))]; [pic([(a,HY+2.38,-47),(b,HY+2.38,-47),(b,HY+2.38,-37),(a,HY+2.38,-37)],'stars','pic') for a, b in ((67.1,71.6),(71.8,76.0),(76.2,81.4))]
for z in (-46.9,-37.5): [bx(66.4+i*.98,66.4+i*.98+.5,HY+.0,HY+2.4,z,z+.4,'limeW',0) for i in range(16)]; bx(66.4,81.6,HY,HY+.5,z,z+.4,'limeW',0)
for x, z, w, a, b in ((74.0,-33.6,3.4,.35,.5),(78.0,-49.4,3.0,-.3,.25)): tb((x,TY+.9,z),(w,.75,2.6),(a,b,.12),'limeD',.05); [hewn((x+tr.uniform(-2,2),TY+.25,z+tr.uniform(-2,2)),(tr.uniform(.5,1),.55,tr.uniform(.4,.9)),'limeD',i+900,.07,1,.08,tr.random()*3) for i in range(5)]
[panel(Side(k,*q),n_,u,4.3,5.6,.02) for k, q, n_, u in (('s',(67.1,81.4,-90,HZ[0]+1),'hierA',2.9),('s',(67.1,81.4,-90,HZ[0]+1),'godB',11.8),('n',(67.1,81.4,HZ[1]-1,0),'hierB',2.6),('n',(67.1,81.4,HZ[1]-1,0),'godC',11.6),('w',(81.4,99,HZ[0]+1,HZ[1]-1),'sceneA',9.6),('w',(81.4,99,HZ[0]+1,HZ[1]-1),'hierC',5.0),('w',(81.4,99,HZ[0]+1,HZ[1]-1),'sceneC',21.6))]; [bowl(80.2,TY,z,.6,1.2,90) for z in (-46.2,-37.8)]
# sanctuary, store rooms
mass([82.4,88.6,TY,HY+.6,-50.6,-49.8],[],'lime'); mass([82.4,88.6,TY,HY+.6,-34.2,-33.4],[],'lime'); bx(88.6,89.6,TY,HY+.6,WZ0,WZ1,'lime',0); bx(82.4,88.6,HY,HY+.8,-50,-46.4,'limeD',0); bx(82.4,88.6,HY,HY+.8,-37.6,-34,'limeD',0); bx(81.4,89.6,HY,HY+.8,WZ0,-50.6,'limeD',0); bx(81.4,89.6,HY,HY+.8,-33.4,WZ1,'limeD',0)
[mass([82.4,88.6,TY,HY,a,b],[(84,86.4,TY,3.6,a-1,b+1)],'lime') for a, b in ((WZ0,WZ0+1),(WZ1-1,WZ1))]; KG = dstone.king(); put(KG,'granite',(86.0,TY,-42),PI,.14,.4); [bowl(x,TY,z,.62,1.2,110) for x, z in ((83.6,-46.6),(83.6,-37.4))]; [panel(Side(k,*q),n_,u,4.6,5.6,.02) for k, q, n_, u in (('s',(82.4,88.6,-90,-49.8),'hierA',3.1),('n',(82.4,88.6,-34.2,0),'hierB',3.1),('w',(88.6,99,-49.8,-34.2),'godB',2.4),('w',(88.6,99,-49.8,-34.2),'godA',13.2))]
[panel(Side('w',88.6,99,a,b),n_,(b-a)/2,3.6,4.6,.02,6.4) for a, b, n_ in ((-64.4,-50.6,'sceneA'),(-33.4,-19.6,'beasts'))]; [torch(x,3,z,nx,nz,34) for x, z, nx, nz in ((82.45,-56.4,1,0),(82.45,-27.6,1,0),(88.55,-60.8,-1,0),(88.55,-23.2,-1,0))]; goldpile(87.2,TY,-52.2,.9,.55,9)
# yards beside the hall: open to the sky, half full of sand
for z0, z1 in ((WZ0,WZ0+1),(WZ1-1,WZ1)): mass([67.1,81.4,TY,4.4,z0,z1],[],'lime'); [hewn((67.6+i*1.4,4.4+tr.uniform(.1,.4),(z0+z1)/2),(1.3,tr.choice((.2,.7,1.1)),1.0),'lime',i+int(z0*9),.07,1,.06) for i in range(10) if tr.random() < .8]
# in front: seated kings, obelisks, rams
for z, k in ((-52.4,0),(-31.6,1)): put(KG,'sculp',(38.4,-.1,z),PI,.12,.4)
def obelisk(x, z, h=17., w=1.15):
    bx(x-1.7,x+1.7,-.3,.6,z-1.7,z+1.7,'limeW',.06); bx(x-1.35,x+1.35,.6,1.5,z-1.35,z+1.35,'granite',.06); t = w*.70; P = [(x+a*w,1.5,z+b*w) for a, b in ((-1,1),(1,1),(1,-1),(-1,-1))]+[(x+a*t,h,z+b*t) for a, b in ((-1,1),(1,1),(1,-1),(-1,-1))]; quads(P,[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'granite'); quads([P[4],P[5],P[6],P[7],(x,h+1.9,z)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'gold'); solid(x-w*.86,x+w*.86,1.5,h,z-w*.86,z+w*.86)
    for a, b, c, d in ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        A, B_1, C_, D_ = [Vector(P[i]) for i in (a,b,c,d)]; nn = (B_1-A).cross(D_-A).normalized()*.02
        for i in range(3): f0, f1 = .06+i*.30, .06+i*.30+.285; L_ = lambda s, f: tuple((A+(B_1-A)*s)*(1-f)+(D_+(C_-D_)*s)*f+nn); pic([L_(.2,f0),L_(.8,f0),L_(.8,f1),L_(.2,f1)],'hierD','carved',(0,.5 if i%2 else 1,0,1))
[obelisk(35.6,z) for z in (-46.8,-37.2)]
RM = dstone.ram(); [put(RM,'sculp',(x,gy(x,AX+s*5.2)-.12,AX+s*5.2),PI/2*s,.4,.25) for x in (9,14,19,24,29) for s in (-1,1)]
for i in range(26): # paving of the avenue, half drowned in sand
    for j in range(3): x, z = -14+i*1.95, AX-2+j*2.0; tr.random() < .82 and hewn((x,gy(x,z)-.02,z),(1.86,.16,1.9),'limeD',i*3+j+400,.04,1,.02,0,(tr.uniform(-.015,.015),tr.uniform(-.015,.015)))
# the great sphinx, looking at the rising sun
SPH = dstone.sphinx(); put(SPH,'sculp',(10,-.1,-11),0,.13,.42); [bx(*q,'lime',.06) for q in ((-12,32,-.4,1.1,-20.6,-19.7),(-12,24,-.4,.8,-2.4,-1.5),(-12.8,-11.9,-.4,1.0,-20.6,-1.5))]; bx(24.6,25.6,-.2,3.0,-12.2,-9.8,'granite',.05); panel(Side('e',24.6,25.6,-12.2,-9.8),'hierD',1.2,1.55,2.5,.02,1.9); [bowl(27.2,0,z,.6,1.2,70) for z in (-14.4,-7.6)]
[surf(n,y_,*q,h=h_) for n, y_, q, h_ in (('templeCourt',TY,(50.4,65.4,-58.8,-25.2),9),('templePortN',TY,(50,65,-63.9,-61.6),6),('templePortS',TY,(59.6,65,-21.9,-20),6),('templeHall',TY,(67.6,80.8,-56,-28),8),('templeStoreN',TY,(83,88,-63.6,-51.4),5),('templeStoreS',TY,(83,88,-32.6,-20.4),5),('templeYardN',TY,(68,80.8,-63.6,-58.4),9),('templeYardS',TY,(68,80.8,-25.8,-20.4),9),('templeRoof',8.6,(51,61,-63.6,-60.4),9),('templeRoof2',8.6,(60,65.4,-23.6,-19.6),9),('templeHoly',TY,(82.8,84.6,-48.8,-35.2),6))]; surfg('avenue',-14,34,-46.4,-37.6); surfg('avenueN',4,33,-56,-49); surfg('sphinxS',-10,22,-19.2,-17.6); surfg('sphinxN',-10,18,-5,-2.8); surfg('sphinxE',21,32,-17,-5)
