# ── the pyramid: steps of single blocks, smooth casing left at the top, passages and rooms inside
NC = 26; U = 8.75 # steps you can climb; height of the burial chamber's floor
R_ = [(-51.7,-48.3,.06,3.9,-32,-12),(-58.2,-41.8,.06,7.2,-51,-33.4),(-41.8,-20,.06,3.7,-43.7,-40.3),(-37.5,-28.5,.06,4.6,-54,-45.4),(-34.6,-31.6,.06,3.2,-45.4,-43.7), # way in, hall of pillars, east tunnel, treasury and its door
    (-63.4,-58.2,.06,3.9,-38.6,-35.4),(-66.6,-63.4,.06,3.9,-38.6,-35.4)] # west door, foot of the stairs
ST = 13; [R_.append((-66.6,-63.4,.06+U*0+i*(U/ST),4.6+(i+1)*(U/ST),-38.6-(i+1)*1.15,-38.6-i*1.15)) for i in range(ST)]; ZT = -38.6-ST*1.15 # the great stair
R_ += [(-66.6,-48.4,U,U+4.2,ZT-3.4,ZT),(-51.6,-48.4,U,U+3.4,ZT,-49.4),(-58,-42,U,U+7,-49.4,-36),(-42,-27.6,U,U+3.4,-44,-40.6)]; R_ = [tuple(round(v,3) for v in r) for r in R_]
def step(k): return PH-k*CD, k*CH, (k+1)*CH
for k in range(NC): # what you bump into
    h, y0, y1 = step(k); solid_ = [PX-h,PX+h,y0-(1.5 if k == 0 else 0),y1,PZ-h,PZ+h]; [solid(*q) for q in minus(solid_, [r for r in R_ if r[2] < y1 and r[3] > y0])]
floor0 = [(PX-PH-.0,PX+PH,-1.5,.06,PZ-PH,PZ+PH)]; solid(PX-PH+1,PX+PH-1,-1.5,.06,PZ-PH+1,PZ+PH-1)
halls(R_, 'limeD', 'lime', 'limeD', [(2,-12.),(0,-20.),(0,-27.6)])
rp = random.Random(3); sd = 100; GROW = [(r[0]-.06,r[1]+.06,r[2]-.06,r[3]+.06,r[4]-.06,r[5]+.06) for r in R_]
for k in range(NC): # dark stone behind the joints
    h, y0, y1 = step(k)
    for q in minus([PX-h+.42,PX+h-.42,y0-.6,y1-.17,PZ-h+.42,PZ+h-.42], GROW): bx(*q[:4],q[4],q[5],'blockD',0,False)
for k in range(NC):
    h, y0, y1 = step(k)
    for side in 'nsew':
        for a, b in rows(-h, h, 2.3 if k < 8 else 2.0, rp):
            sd += 1; c = (a+b)/2; w = b-a; d = 1.45; o = h-d/2-(.16*rp.random() if rp.random() < .5 else 0)-(rp.random() < .05)*.35; 
            if side in 'ew' and (b > h-1.4 and rp.random() < 2 or a < -h+1.4): 
                if abs(a) > h-.01 or abs(b) > h-.01: a, b = max(a,-h+1.42), min(b,h-1.42); c = (a+b)/2; w = b-a
                if w < .3: continue
            hh = CH*(1 if rp.random() > .06 else .86); x, z = dict(n=(PX+c,PZ-o), s=(PX+c,PZ+o), e=(PX+o,PZ+c), w=(PX-o,PZ+c))[side]; sx, sz = (w-.03, d) if side in 'ns' else (d, w-.03)
            if any(x+sx/2 > r[0]+.02 and x-sx/2 < r[1]-.02 and y1 > r[2]+.1 and y0 < r[3] and z+sz/2 > r[4]+.02 and z-sz/2 < r[5]-.02 for r in R_): 
                for q in minus([x-sx/2,x+sx/2,y0,y0+hh,z-sz/2,z+sz/2], R_): hewn(((q[0]+q[1])/2,(q[2]+q[3])/2,(q[4]+q[5])/2),(q[1]-q[0],q[3]-q[2],q[5]-q[4]),'block',sd,.05,1,.02)
                continue
            hewn((x,y0+hh/2,z),(sx,hh,sz),'blockD' if rp.random() < .22 else 'block',sd,.10,2 if k < 4 else 1,.05 if k < 14 else .035,0,(0,0),'b'+dict(n='s',s='n',e='w',w='e')[side])
    # rubble lying on the ledges
    for i in range(3): s = rp.choice('nsew'); u = rp.uniform(-h+2,h-2); e = h-.45; x, z = dict(n=(PX+u,PZ-e),s=(PX+u,PZ+e),e=(PX+e,PZ+u),w=(PX-e,PZ+u))[s]; q = rp.uniform(.16,.4); k and hewn((x,y0+q*.45,z),(q*1.3,q,q),'blockD',sd+i*7,.06,1,.06,rp.random()*3)
h, y0, _ = step(NC); SL = CH/CD
cap_ = Field((-6,0,-6),(6,8.2,6),.12); hh_ = (h+.95)*SL; cap_.put((lambda x,y,z: np.maximum(np.maximum(np.abs(x),np.abs(z))+y/SL-(h+.95),-y)*.78, [-6,0,-6],[6,8.2,6])); put(cap_, 'casing', (PX,y0-.1,PZ), 0, .0, .35) if False else None
CAPF = Field((-6.5,-.6,-6.5),(6.5,7.4,6.5),.25); CAPF.put((lambda x,y,z: np.maximum(np.maximum(np.abs(x),np.abs(z))+y/SL-(h+.6),-.5-y)*.78, [-6.5,-.6,-6.5],[6.5,7.4,6.5])); q_ = CAPF.coarse(.5); FIELDS.append(q_); lo_ = np.array(q_['o']); hi_ = lo_+(np.array(q_['n'])-1)*q_['h']; w_ = (lo_+hi_)/2+np.array((PX,y0,PZ)); s_ = hi_-lo_; SOL.append(dict(p=[round(float(v),3) for v in w_], s=[round(float(v),3) for v in s_], r=[0,0,0], f=len(FIELDS)-1, a=[round(float(v),3) for v in (w_[0]-s_[0]/2,w_[0]+s_[0]/2,w_[1]-s_[1]/2,w_[1]+s_[1]/2,w_[2]-s_[2]/2,w_[2]+s_[2]/2)]))
def casing(y, side, a, b, hc, m='casing', out=.6, sd=1): # one facing stone with a sloping front
    r = random.Random(sd); f0 = h+out-(y-y0)/SL; f1 = f0-hc/SL; j = r.uniform(-.02,.03); f0 += j; f1 += j; back = 1.0; g_ = .018; P = [(a+g_,0,f0),(b-g_,0,f0),(b-g_,hc-g_,f1),(a+g_,hc-g_,f1),(a+g_,0,f0-back),(b-g_,0,f0-back),(b-g_,hc-g_,f1-back),(a+g_,hc-g_,f1-back)]; tr = dict(s=lambda u,v,w: (PX+u,y+v,PZ+w), n=lambda u,v,w: (PX-u,y+v,PZ-w), e=lambda u,v,w: (PX+w,y+v,PZ-u), w=lambda u,v,w: (PX-w,y+v,PZ+u))[side]; quads([tr(*p) for p in P],[(0,1,2,3),(3,2,6,7),(1,5,6,2),(4,0,3,7),(1,0,4,5)],m)
for i in range(6): # what is left of the smooth skin
    y = y0-2.5+i*.98; hc = .98; f = h+.6-(y-y0)/SL; 
    for side in 'nsew':
        for a, b in rows(-f+.0, f-.0, 1.5, rp):
            if i < 3 and rp.random() < (.75,.45,.12)[i]: continue
            sd += 1; f1 = f-hc/SL; casing(y, side, max(a,-f1) if a > -f+.01 else a, min(b,f1) if b < f-.01 else b, hc, 'casing', .6, sd)
yt = y0-2.5+6*.98; ft = h+.6-(yt-y0)/SL; quads([(PX-ft,yt,PZ+ft),(PX+ft,yt,PZ+ft),(PX+ft,yt,PZ-ft),(PX-ft,yt,PZ-ft),(PX,yt+ft*SL,PZ)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'gold') # golden tip
solid(PX-h,PX+h,y0-1,y0+.05,PZ-h,PZ+h)
# the great entrance: heavy stones leaning against each other over the door
for s, yy, dd in ((-1,4.6,0),(1,4.6,0),(-1,6.3,.5),(1,6.3,.5)): tb((PX+s*1.55,yy+.35,PZ+PH-1.0-dd),(4.3,1.25,2.2),(0,0,-s*.62),'blockD',.1,False)
bx(PX-2.9,PX+2.9,3.9,4.65,PZ+PH-2.2,PZ+PH+.35,'block',.08); [bx(PX+s*2.2-.55,PX+s*2.2+.55,0,3.9,PZ+PH-1.6,PZ+PH+.30,'block',.08) for s in (-1,1)]; so = Side('s',PX-3,PX+3,PZ,PZ+PH+.36); panel(so,'wings',3,4.28,.68,.0)
[bx(PX+PH-2.0,PX+PH+.3,0,3.7,AX+s*2.3-.6,AX+s*2.3+.6,'block',.08) for s in (-1,1)]; bx(PX+PH-2.4,PX+PH+.4,3.7,4.7,AX-3.2,AX+3.2,'block',.08)
bx(-31.4,-26.7,U+3.4,U+4.4,-45.4,-39.2,'block',.08); [bx(-29.6,-26.6,U,U+3.4,-42.3+s*2.35-.62,-42.3+s*2.35+.62,'block',.08) for s in (-1,1)]
torch(PX-2.8,2.9,PZ+PH+.3,0,1,50); torch(PX+2.8,2.9,PZ+PH+.3,0,1,50)
# way in: writing on both walls, torches
W_ = Side('e',-60,-51.7,-32,-12.4); E_ = Side('w',-48.3,-40,-32,-12.4) # walls seen from inside
for i in range(4): u = 2.9+i*4.3; panel(W_,('hierA','sceneC','hierB','beasts')[i],u,2.05,2.6,.02,min(4.0,2.6*SIGNS[('hierA','sceneC','hierB','beasts')[i]][4])); panel(E_,('beasts','hierB','sceneA','hierA')[i],u,2.05,2.6,.02,min(4.0,2.6*SIGNS[('beasts','hierB','sceneA','hierA')[i]][4]))
for z in (-16.6,-25.2): torch(-51.68,2.5,z,1,0,34); torch(-48.32,2.5,z-4.3,-1,0,34)
# hall of pillars
HX0, HX1, HZ0, HZ1 = -58.2,-41.8,-51,-33.4
for x in (-54,-46):
    for z in (-46.6,-38): 
        bx(x-.85,x+.85,.06,.5,z-.85,z+.85,'granite',.06); solid(x-.7,x+.7,.06,7.2,z-.7,z+.7); q = [Side(k,x-.7,x+.7,z-.7,z+.7) for k in 'nsew']; [wall(s,.5,6.5,'limeW') for s in q]; [panel(s,('godA','godB','godC','cartouche')[(i+int(x+z))%4],.7,3.1,2.5,.015,1.27) for i, s in enumerate(q)]; [panel(s,'hierD',.7,5.3,1.7,.015,.9) for s in q]; bx(x-.95,x+.95,6.5,7.2,z-.95,z+.95,'limeW',.05,False)
pic([(HX0,7.17,HZ0),(HX1,7.17,HZ0),(HX1,7.17,HZ1),(HX0,7.17,HZ1)][::1],'stars','pic') if False else None
for i in range(4):
    for j in range(2): a, b, c, d = HX0+i*4.1, HX0+(i+1)*4.1, HZ0+j*8.8, HZ0+(j+1)*8.8; pic([(a,7.16,c),(b,7.16,c),(b,7.16,d),(a,7.16,d)],'stars','pic')
nw, sw, ww, ew = Side('s',HX0,HX1,-60,HZ0), Side('n',HX0,HX1,HZ1,-20), Side('e',-70,HX0,HZ0,HZ1), Side('w',HX1,-30,HZ0,HZ1)
def frieze(s, y, h=.9, d=.02): n = max(1,round(s.W/(h*4.5))); [panel(s,'frieze',(i+.5)*s.W/n,y,h,d,s.W/n) for i in range(n)]
[frieze(s,6.55) for s in (nw,sw,ww,ew)]; panel(nw,'sceneA',4.6,3.6,4.2,.02); panel(nw,'hierC',9.3,3.6,4.2,.02); panel(nw,'sceneB',13.4,3.6,4.2,.02,3.9); panel(sw,'hierA',3.4,3.6,4.4,.02); panel(sw,'hierB',13.0,3.6,4.4,.02)
panel(ww,'hierC',2.6,3.6,4.2,.02) ; panel(ww,'godB',6.4,3.6,4.2,.02); panel(ww,'sceneB',9.9,3.6,4.0,.02,3.0) if False else None; panel(ew,'godA',2.5,3.6,4.2,.02); panel(ew,'godC',15.0,3.6,4.2,.02)
JK = dstone.jackal(); [put(JK,'basalt',(x,.06,-49.4),-PI/2,.1,.3) for x in (-56.0,-44.0)]; [bowl(x,.06,z,.62,1.2,85) for x, z in ((-50,-49.2),(-56.6,-34.8),(-43.4,-34.8))]
# east tunnel and treasury: gold wherever you look
[torch(x,2.5,-43.68,0,1,34) for x in (-39.4,-25)]; torch(-30,2.5,-40.32,0,-1,34)
TX, TZ = -33, -49.7; [panel(Side('s',-37.5,-28.5,-70,-54),'sceneA',4.5,2.4,3.2,.02,5.4), panel(Side('e',-60,-37.5,-54,-45.4),'hierA',4.3,2.4,3.4,.02,2.2), panel(Side('w',-28.5,-20,-54,-45.4),'hierB',4.3,2.4,3.4,.02,2.2)]
def goldpile(x, y, z, r, h, seed=1):
    R = random.Random(seed); f = Field((-r*1.3,-.1,-r*1.3),(r*1.3,h*1.4,r*1.3),.06); f.put(ell((0,0,0),(r,h,r))); f.put(ell((r*.35,0,r*.2),(r*.7,h*.75,r*.7)),.1); f.add(lambda a,b,c: (noise3(a*7,b*7,c*7,seed)-.5)*.16+(noise3(a*16,b*16,c*16,seed)-.5)*.07,.4); put(f,'gold',(x,y,z),0,.06,.2)
    for i in range(46): a = R.random()*2*PI; d = r*math.sqrt(R.random())*1.18; yy = y+max(.02,h*math.sqrt(max(0,1-(d/r)**2))+.02); o = geo.turned([(0,0),(.11,0),(.115,.012),(.11,.028),(.09,.030),(0,.026)],0,0,0,'gold',12); o.transform(Matrix.Rotation(R.uniform(-.7,.7),4,'X')@Matrix.Rotation(R.uniform(-.7,.7),4,'Y')); o.location = g(x+math.cos(a)*d,yy,z+math.sin(a)*d); OB.append(o)
    for i in range(7): a = R.random()*2*PI; d = r*.6*R.random(); sphere(.09,x+math.cos(a)*d,y+h*math.sqrt(max(0,1-(d/r)**2))+.05,z+math.sin(a)*d,R.choice(('turq','lapis','clothR')),(1,.8,1),8)
goldpile(-35.4,.06,-51.8,1.7,.95,1); goldpile(-30.2,.06,-52.2,1.3,.75,2); goldpile(-36.2,.06,-47.0,.9,.5,3); bowl(-29.6,.06,-46.6,.5,1.1,70)
# the great stair: steps, side walls that close in towards the top
for i in range(ST):
    y = .06+(i+1)*U/ST if False else i*U/ST+.06; z = -38.6-i*1.15
    for j in range(2): bx(-66.6,-63.4,y+j*U/ST/2-.1,y+(j+1)*U/ST/2,z-1.15,z-j*.575,'limeW',.03,True)
    for s, x in ((1,-66.6),(-1,-63.4)): bx(x,x+s*.34,y+3.2,y+4.0,z-1.15,z,'lime',.0,False); bx(x,x+s*.7,y+4.0,y+4.9,z-1.15,z,'lime',.0,False)
[torch(-66.58,3.4+i*U/ST,-38.6-i*1.15-.5,1,0,34) for i in (2,8)]; frieze(Side('s',-66.6,-48.4,-70,ZT-3.4),U+3.4,.8); panel(Side('s',-66.6,-48.4,-70,ZT-3.4),'sceneC',5.6,U+1.7,2.5,.02); panel(Side('s',-66.6,-48.4,-70,ZT-3.4),'sceneA',12.2,U+1.7,2.5,.02); torch(-62.9+.5,U+2.6,ZT-3.38,0,1,34); torch(-54.0+.0,U+2.6,ZT-3.38,0,1,34)
# burial chamber
bz0, bz1 = -49.4, -36.; nw, sw, ww, ew = Side('s',-58,-42,-70,bz0), Side('n',-58,-42,bz1,-20), Side('e',-70,-58,bz0,bz1), Side('w',-42,-30,bz0,bz1); [frieze(s,U+6.3,1.0) for s in (nw,sw,ww,ew)]
for i in range(4):
    for j in range(2): a, b, c, d = -58+i*4, -54+i*4, bz0+j*6.7, bz0+(j+1)*6.7; pic([(a,U+6.97,c),(b,U+6.97,c),(b,U+6.97,d),(a,U+6.97,d)],'stars','pic')
panel(sw,'sceneA',5.0,U+3.3,4.2,.02); panel(sw,'sceneC',12.0,U+3.3,4.2,.02,6.6); panel(ww,'hierA',2.4,U+3.3,4.2,.02); panel(ww,'godA',6.7,U+3.3,4.2,.02); panel(ww,'hierB',11.0,U+3.3,4.2,.02); panel(nw,'godC',2.4,U+3.3,4.2,.02); panel(nw,'godB',13.6,U+3.3,4.2,.02); panel(ew,'hierC',2.0,U+3.3,4.2,.02); panel(ew,'godA',11.6,U+3.3,4.2,.02)
SX, SZ = -51.5, -42.7; [bx(SX-3.4+i*.35,SX+3.4-i*.35,U+i*.28,U+(i+1)*.28,SZ-2.4+i*.35,SZ+2.4-i*.35,'granite',.05) for i in range(2)]; y = U+.56
bx(SX-2.2,SX+2.2,y,y+1.0,SZ-1.15,SZ+1.15,'basalt',.06); [bx(SX-2.3,SX+2.3,y+a,y+a+.1,SZ-1.25,SZ+1.25,'gold',.03,False) for a in (0,.92)]
MU = Field((-2.3,-.2,-1.2),(2.3,1.25,1.2),.035); MU.put(ell((.25,.18,0),(1.75,.62,.86))); MU.put(sbox((-1.55,.2,0),(.45,.45,.5),.2),.35); MU.put(ell((-1.35,.45,0),(.60,.42,.56)),.2); MU.put(ell((-1.35,.72,0),(.36,.22,.33)),.06); [MU.put(ell((-1.42,.92,e*.12),(.05,.035,.075)),.02) for e in (-1,1)]; MU.put(scap((-1.42,.92,0),(-1.25,.99,0),.035,.06),.03); MU.put(scap((-1.12,.86,0),(-.55,.86,0),.07,.09),.03); [MU.put(scap((-.2,.72,e*.62),(.05,.85,-e*.12),.12,.1),.05) for e in (-1,1)]; [MU.put(scap((.05,.85,-e*.12),(-.55,.95,-e*.36),.05,.05),.03) for e in (-1,1)]; MU.put(sbox((1.95,.28,0),(.16,.5,.5),.1),.1); MU.add(lambda a,b,c: np.where((a>.1)&(a<1.8),np.sin(a*17)*np.where(np.abs(c)<.7,1,.3)*.016,0)+np.where(a<-.85,np.sin(np.arctan2(c,b-.3)*20)*.012*(np.abs(c)>.36),0),.2); MU.ground(0); put(MU,'gold',(SX,y+1.0,SZ),0,.08,.25)
[bowl(x,U,z,.62,1.2,95) for x, z in ((-57,-48.4),(-57,-37),(-43.2,-48.2),(-43.2,-37))]; goldpile(-46.4,U,-47.4,1.4,.8,5); goldpile(-55.8,U,-39.0,1.1,.6,6); [torch(x,U+2.5,-43.98,0,1,34) for x in (-36,-26)]
fix('sarcophagus',-54.0,.06,-42.4,.0,.9); fix('sarcophagus',-46,.06,-42.4,.0,.6)
[surf(n,y_,*q,h=h_) for n, y_, q, h_ in (('tombHall',.06,(-57.6,-42.4,-47.6,-34),6),('tombTreasure',.06,(-37,-29,-51.6,-45.8),4),('tombUp',U,(-57.4,-42.6,-48.6,-36.6),6),('tombWay',.06,(-51.3,-48.7,-31,-14),3.4),('tombWay2',.06,(-40.6,-21.5,-43.3,-40.7),3.2),('tombUpway',U,(-65.8,-52.6,ZT-3.0,ZT-.4),3.4),('tombUpE',U,(-40.6,-31,-43.6,-41.0),3))]
