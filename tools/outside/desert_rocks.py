# ── rock: a slot canyon with caves, a natural bridge, spires, and mesas far away
def canyon():
    f = Field((-26,-2,-11.5),(26,15.5,11.5),.36); f.put(sbox((0,4.5,0),(23.5,7.4,8.6),3.2),0); [f.put(ell(c,r),2.4) for c, r in (((-15,8,-2),(9,6,8)),((-3,9,3),(8,5,6.4)),((11,8.6,-1),(10,6,8.4)),((19,5,2),(5.4,6,7)),((-22,3,1),(3.6,6.4,6.4)))]
    way = [(-27,-1.0),(-20,1.6),(-13,-1.8),(-6,-.4),(0,2.6),(7,.4),(13,-2.6),(20,0),(27,1.4)]
    for (a, b), (c, d) in zip(way,way[1:]): # the slot: wide at the bottom, narrow above, open to the sky here and there
        f.put(cap((a,1.6,b),(c,1.6,d),2.15),.8,cut=True); f.put(cap((a,4.6,b+.5),(c,4.6,d+.6),1.6),.9,cut=True); f.put(cap((a,8.0,b+.2),(c,8.0,d-.2),1.6),.8,cut=True); f.put(cap((a,11.0,b+.5),(c,11.0,d+.3),2.0),.7,cut=True); f.put(cap((a,14.2,b+.9),(c,14.2,d+.7),2.8),.8,cut=True)
    for x, z in ((-13,-1.8),(0,2.6),(13,-2.6)): f.put(cap((x,6,z),(x+.8,18,z),1.7,2.6),1.0,cut=True)
    f.put(ell((-6.5,1.6,4.2),(3.2,2.5,3.4)),.8,cut=True); f.put(ell((7.4,1.6,-4.0),(3.6,2.6,3.6)),.8,cut=True); f.put(cap((0,1.5,2),(1.4,1.5,12),1.75),.7,cut=True); f.put(cap((-13,1.4,-1.8),(-14.5,1.4,-12),1.7),.7,cut=True); f.put(cap((7.2,4,-4),(6.4,17,-5),1.0,1.5),.8,cut=True)
    return rockify(f,.58,4,1.15).ground(-1.4)
def spire(seed, h=9., r=2.4, cap_=True):
    R = random.Random(seed); f = Field((-r*2,-1,-r*2),(r*2,h+2.4,r*2),.26); chain(f,[(0,-1,0),(R.uniform(-.3,.3),h*.35,R.uniform(-.3,.3)),(R.uniform(-.5,.5),h*.66,R.uniform(-.5,.5)),(R.uniform(-.6,.6),h*.9,R.uniform(-.6,.6))],[r*1.35,r*.86,r*.62,r*.55],.9); cap_ and f.put(ell((.2,h+.5,0),(r*.98,1.1,r*.9)),.35); return rockify(f,.42,seed,1.6).ground(-.8)
def boulder(seed, r=2.): R = random.Random(seed); f = Field((-r*1.7,-.8,-r*1.6),(r*1.7,r*1.7,r*1.6),.18 if r < 2.4 else .24); [f.put(sbox((R.uniform(-.4,.4)*r,r*.42+R.uniform(-.1,.3)*r,R.uniform(-.4,.4)*r),(r*R.uniform(.5,.85),r*R.uniform(.4,.7),r*R.uniform(.5,.8)),r*.25,(R.uniform(-.3,.3),R.uniform(0,3),R.uniform(-.3,.3))),.4) for _ in range(4)]; return rockify(f,.26,seed,2.4,1.6).ground(-.5)
def mesa(seed, w=30., h=26.): R = random.Random(seed); f = Field((-w*1.25,-3,-w),(w*1.25,h+4,w),1.15); f.put(sbox((0,h*.45,0),(w*.72,h*.5,w*.5),6),0); f.put(ell((0,2,0),(w*1.1,h*.42,w*.85)),6); [f.put(sbox((R.uniform(-.6,.6)*w,h*.4,R.uniform(-.4,.4)*w),(w*.22,h*R.uniform(.38,.6),w*.2),5),4) for _ in range(5)]; f.put(sbox((0,h+30,0),(99,30,99)),1.5,cut=True); return rockify(f,1.9,seed,.42,9.).ground(-2)
def soft(f, n=2): # no shards where cracks cross
    for _ in range(n): f.d = (f.d*2+sum(np.roll(f.d, q, a) for a in range(3) for q in (-1,1)))/8
    return f
CN = soft(canyon(),1); put(CN,'rock',(8,-.35,-69.5),.0,.05,.72)
AR = soft(dstone.arch(),1); put(AR,'rock',(-7,-.4,68.6),.22,.05,.64)
SP = [spire(3,9.5,2.5),spire(8,7.0,2.0),spire(14,12.5,2.9)]
for x, z, k, a in ((-88,-4,0,0),(-91,4,1,1.2),(-90,71,2,2.),(-82,73.6,1,.4),(90,-73.6,1,2.6),(41,76,0,1.0),(89,40.6,1,.3),(-33,-73.6,1,1.7),(31.6,71.4,1,2.9),(-40.6,-4.4,0,.9)): put(SP[k],'rock',(x,gy(x,z)-.4,z),a,.3,.52)
BO = [boulder(5,2.1),boulder(9,1.7),boulder(12,2.7)]
for x, z, k, a in ((-86.6,1.4,1,0),(-36.6,-2.6,0,.7),(-44,-6.4,1,2.),(38.6,-10.6,0,1.1),(-39,56,2,.5),(-41,70,0,2.),(24,68.6,2,1.3),(-20,-62,2,2.7),(37.4,-76,0,.2),(92,20,0,.9),(91,-10,1,1.9),(-30,62,1,.4),(44,-8.6,1,2.2),(-60,74.4,2,.9),(74,76.4,0,1.5),(-92,-60,2,.3),(-90,-76,0,1.2),(-70,-77.6,1,2.),(1,-14 if False else 61.4,1,.8),(38,12.4,1,.2),(-41.6,12.6,0,2.4)): put(BO[k],('rock','sculp')[(k+int(a*10))%3 == 0],(x,gy(x,z)-.35,z),a,.25,.42)
ME = [mesa(2,30,27),mesa(6,22,34)]
for x, z, k, a, s in ((-20,205,0,.3,1.3),(70,190,1,1.,1.1),(-120,190,1,2.,1.4),(190,120,0,1.4,1.4),(205,10,1,.2,1.2),(200,-90,0,2.2,1.2),(-205,60,0,1.7,1.5),(-200,-40,1,.6,1.3),(110,-205,0,.1,1.4),(-30,-200,1,1.2,1.0)): OB.append(ME[k].mesh('rockF',.5,0,(x,2+gy(x,z)*.5,z),a,s))
for x, z, b, h, n in ((-150,-185,44,58,30),(-210,-150,30,40,24),(-85,-215,22,30,18)): # the other pyramids on the horizon
    y = gy(x,z)-6; [bx(x-b*(1-i/n),x+b*(1-i/n),y+h*i/n,y+h*(i+1)/n+.02,z-b*(1-i/n),z+b*(1-i/n),'limeF',.0,False) for i in range(n)]
# stones and dry grass everywhere
sr = random.Random(77); OUT = [(-82,-18,-74,-10),(38,92,-70,-14),(-12,33,-21,-1),(-36,35,8,58),(46,82,-3,30),(-17,36,-80,-57)]; free = lambda x, z: not any(a < x < b and c < z < d for a, b, c, d in OUT)
nq = 0
while nq < 150:
    x, z = sr.uniform(-94,94), sr.uniform(-78,78)
    if not free(x,z): continue
    nq += 1; q = sr.uniform(.12,.55)**1.2; hewn((x,gy(x,z)+q*.15,z),(q*sr.uniform(1.3,2.1),q,q*sr.uniform(1,1.6)),sr.choice(('rock','rockD','lime')),nq+2000,min(.2,q*.35),2,q*.10,sr.random()*3); q > .42 and solid(x-q*.6,x+q*.6,gy(x,z)-.2,gy(x,z)+q*.6,z-q*.5,z+q*.5)
    if nq%2 == 0: tuft(x+sr.uniform(-1.5,1.5),z+sr.uniform(-1.5,1.5),14,sr.uniform(.35,.75),4,nq,None,.18)
for i, q in enumerate(((-14,0,-72,-66),(2,12,-72,-66),(16,30,-73,-66),(-80,-40,-7,4),(-14,32,-57,-49),(-34,-16,-8,4),(-18,4,62,72),(36,46,-8,20),(36,44,40,70),(-40,-28,58,72),(-14,30,1.5,7))): surfg('sand%d'%i,*q)

for x, z in ((1.6,-65.6),(15.4,-73.4),(-5,-71),(8.4,-59.6)): turned([(0,0),(.2,0),(.17,.05),(.17,.34),(.1,.42),(0,.44)],x,-.02,z,'brass',10); turned([(.175,.08),(.175,.32)],x,-.02,z,'glow',10); LAMPS.append((x,1.0,z,170))
