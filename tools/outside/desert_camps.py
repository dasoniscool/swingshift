# ── the nomads' camp round a fire, and the dig with the bones of something very big
kr = random.Random(33)
def btent(x, z, w, d, h, face, n=3, seed=1): # long low tent of woven cloth, open on the side it faces (0 = +z, 1 = +x, 2 = -z, 3 = -x)
    R = random.Random(seed); c, s = ((1,0),(0,-1),(-1,0),(0,1))[face]; P = lambda u, y, v: (x+u*c-v*s*1.0, y, z+v*c+u*s) if face in (0,2) else (x+v*(1 if face == 1 else -1), y, z-u*(1 if face == 1 else -1)); y0 = gy(x,z)-.03; NU, NV = 9*n, 10
    def H(u, v): # height of the cloth over the floor plan
        q = abs(math.cos(math.pi*n*(u/w+.5))) ; t = v/d+.5; r = np.interp(t,(0,.32,.62,1),(h*.34,h*.86,h,h*.70)); return r-(1-q)*.42*(.35+.65*min(1,t*1.5))
    vs = [P(-w/2+w*i/NU,y0+H(-w/2+w*i/NU,-d/2+d*j/NV),-d/2+d*j/NV) for i in range(NU+1) for j in range(NV+1)]; S = SIGNS['tentK']; fs, uv = [], []; U_ = lambda i: S[0]+(S[2]-S[0])*i; V_ = lambda j: S[1]+(S[3]-S[1])*j
    for i in range(NU):
        for j in range(NV): a = i*(NV+1)+j; fs.append((a+1,a+NV+2,a+NV+1,a)); k = (i%9)/9; uv += [(U_(k),V_((j+1)/NV)),(U_(k+1/9),V_((j+1)/NV)),(U_(k+1/9),V_(j/NV)),(U_(k),V_(j/NV))]
    both(vs,fs,'pic',uv)
    def side(pts, m='canvasD'): # hanging wall under an edge of the roof
        vs = [q for a in pts for q in (a,(a[0]+R.uniform(-.05,.05),gy(a[0],a[2])-.06,a[2]+R.uniform(-.05,.05)))]; both(vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(pts)-1)],m,None,.015)
        for a, b in zip(pts[::3],pts[3::3]+pts[-1:]): solid(min(a[0],b[0])-.08,max(a[0],b[0])+.08,y0,y0+max(a[1],b[1])-y0,min(a[2],b[2])-.08,max(a[2],b[2])+.08)
    wv = lambda i: (.10*math.sin(i*2.1)); side([(lambda p: (p[0]+(wv(i) if face%2 else 0),p[1],p[2]+(0 if face%2 else wv(i))))(P(-w/2+w*i/NU,y0+H(-w/2+w*i/NU,-d/2)-.01,-d/2+.02)) for i in range(NU+1)]); [side([P(e*(w/2-.03),y0+H(e*w/2,-d/2+d*j/NV)-.01,-d/2+d*j/NV) for j in range(NV-2)],'clothK') for e in (-1,1)]
    for i in range(n+1):
        for v, t in ((-d/2+d*.62,0),(d/2-.06,1)): u = -w/2+w*i/n; u = max(-w/2+.1,min(w/2-.1,u)); p = P(u,0,v); rod((p[0],y0-.1,p[2]),(p[0],y0+H(u,v)+(.0 if t == 0 else .10),p[2]),.06,'woodY',8); solid(p[0]-.08,p[0]+.08,y0,y0+h*.6,p[2]-.08,p[2]+.08)
        u = -w/2+w*i/n; a = P(u,y0+H(u,d/2),d/2); b = P(u*1.05,0,d/2+2.3); b = (b[0],gy(b[0],b[2])-.05,b[2]); rod(a,b,.018,'rope',5); rod((b[0],b[1]-.1,b[2]),(b[0],b[1]+.38,b[2]),.04,'woodX',6); a = P(u,y0+H(u,-d/2),-d/2); b = P(u*1.05,0,-d/2-1.5); b = (b[0],gy(b[0],b[2])-.05,b[2]); rod(a,b,.018,'rope',5); rod((b[0],b[1]-.1,b[2]),(b[0],b[1]+.38,b[2]),.04,'woodX',6)
    for j in range(4): v0, v1 = -d/2+d*j/4, -d/2+d*(j+1)/4; a, b = P(-w/2,0,v0), P(w/2,0,v1); yy = min(H(0 if n%2 else w/n/2,v0),H(0 if n%2 else w/n/2,v1)); solid(min(a[0],b[0]),max(a[0],b[0]),y0+yy,y0+yy+.25,min(a[2],b[2]),max(a[2],b[2]))
    k = n; [(lambda a, b: pic([(min(a[0],b[0]),y0+.055,max(a[2],b[2])),(max(a[0],b[0]),y0+.055,max(a[2],b[2])),(max(a[0],b[0]),y0+.055,min(a[2],b[2])),(min(a[0],b[0]),y0+.055,min(a[2],b[2]))],R.choice(('rug1','rug2','rug3','rug4'))))(P(-w/2+w*(i+.12)/k,0,-d/2+.7),P(-w/2+w*(i+.88)/k,0,d/2-.7)) for i in range(k)]
    for i in range(n): # cushions along the back
        for q in range(3): p = P(-w/2+w*(i+.2+q*.28)/n,y0+.28,-d/2+.75); o = rbox((.75,.42,.42) if face%2 == 0 else (.42,.42,.75),R.choice(('clothR','clothO','clothB','clothW')),.16,2); o.location = g(*p); OB.append(o)
    a, b = P(-w/2+.4,0,-d/2+1.1), P(w/2-.4,0,d/2-.2); SURF.append(dict(n='tent%d'%seed,y=0,g=1,r=[round(v,2) for v in (min(a[0],b[0]),max(a[0],b[0]),min(a[2],b[2]),max(a[2],b[2]))],h=2.1))
btent(62,68.2,11.4,5.6,3.3,2,3,1); btent(75.6,58.4,10.4,5.4,3.2,3,3,2); btent(49,60,8.6,5.0,3.1,1,2,3); btent(62.4,47.6,8.4,5.0,3.1,0,2,4)
fx, fz = 62.4, 57.6; fy = gy(fx,fz) # fire
for i in range(11): a = i*2*PI/11; hewn((fx+math.cos(a)*1.05,fy+.10,fz+math.sin(a)*1.05),(.46,.40,.42),'rockD',i+31,.12,2,.05,a)
for i in range(7): a = i*.9; rod((fx+math.cos(a)*.75,fy+.05,fz+math.sin(a)*.75),(fx-math.cos(a)*.10,fy+.62,fz-math.sin(a)*.10),.085,'trunk',7,.06)
[sphere(.22,fx+math.cos(a)*.24,fy+.26,fz+math.sin(a)*.24,'glow',(1,1.8,1),10) for a in (0,2.1,4.2)]; sphere(.25,fx,fy+.45,fz,'glow',(1,2,1),10); LAMPS.append((fx,fy+1.5,fz,420)); solid(fx-.8,fx+.8,fy-.2,fy+.6,fz-.8,fz+.8)
for a in (.3,2.4,4.5): rod((fx+math.cos(a)*1.3,fy-.05,fz+math.sin(a)*1.3),(fx,fy+2.6,fz),.05,'woodY',7)
rod((fx,fy+2.5,fz),(fx,fy+1.55,fz),.02,'iron',5); turned([(0,0),(.26,.03),(.38,.22),(.34,.46),(.30,.50),(.26,.46),(.28,.22),(0,.10)],fx,fy+1.05,fz,'black',18)
for a, L in ((.9,2.2),(2.9,2.0),(5.3,2.3)): x, z = fx+math.cos(a)*3.2, fz+math.sin(a)*3.2; y = gy(x,z); dx, dz = -math.sin(a), math.cos(a); rod((x-dx*L/2,y+.24,z-dz*L/2),(x+dx*L/2,y+.24,z+dz*L/2),.27,'trunk',12); solid(x-abs(dx)*L/2-.18,x+abs(dx)*L/2+.18,y,y+.5,z-abs(dz)*L/2-.18,z+abs(dz)*L/2+.18)
# posts with lanterns on a line, a place to tie the camels
LP = [(54.6,53.0),(70.6,53.2),(70.0,63.4),(55.0,64.0)]
for x, z in LP: y = gy(x,z); rod((x,y-.2,z),(x,y+3.7,z),.075,'woodY',8); solid(x-.08,x+.08,y,y+3.6,z-.08,z+.08)
for (a, b), (c, d) in zip(LP,LP[1:]+LP[:1]):
    q = [(a+(c-a)*t,gy(a,b)+3.62-.75*4*t*(1-t),b+(d-b)*t) for t in np.linspace(0,1,9)]; wire(q,.015,'rope',5,2)
    for i in (2,4,6): p = q[i]; turned([(0,-.05),(.05,-.06),(.15,-.16),(.17,-.24),(.15,-.42),(.08,-.48),(0,-.5)],*p,('copper','brass')[i%4 == 0],10); turned([(.172,-.22),(.158,-.38)],*p,'glow',10)
rod((82.4,gy(82,46)+1.05,43.6),(82.4,gy(82,50)+1.05,50.4),.07,'woodY',8); [rod((82.4,gy(82,z)-.2,z),(82.4,gy(82,z)+1.25,z),.09,'woodX',8) for z in (43.8,47,50.2)]; solid(82.3,82.5,0,1.15,43.6,50.4); bx(84.2,85.2,0,.62,44.6,49.6,'woodZ',.03); bx(84.32,85.08,.45,.56,44.72,49.48,'water',0,False)
for i, q in enumerate(((52,73,51.6,56),(53,72,60,64),(76,88,42,53),(43,56,44,55),(80.5,89,54,70),(42,47,64,72))): surfg('camp%d'%i,*q)
# ── the dig
def vert(): # one bone of the back
    f = Field((-.75,-1.0,-1.25),(.75,1.7,1.25),.07); f.put(cap((-.36,0,0),(.36,0,0),.44),0); f.put(cap((-.42,0,0),(-.40,0,0),.55),.10); f.put(cap((.40,0,0),(.42,0,0),.55),.10); f.put(ell((-.6,0,0),(.12,.30,.30)),.05,cut=True); f.put(ell((.6,0,0),(.12,.30,.30)),.05,cut=True); f.put(sbox((-.12,.85,0),(.24,.62,.10),.08,(0,0,.22),.8),.14); f.put(ell((-.24,1.42,0),(.28,.16,.15)),.08)
    for e in (-1,1): f.put(cap((0,.28,e*.3),(-.10,.42,e*1.02),.16,.11),.12); f.put(ell((-.1,.44,e*1.04),(.17,.13,.14)),.06); f.put(cap((-.4,.36,e*.22),(.42,.44,e*.25),.10),.08)
    return f.add(lambda x,y,z: (fbm(x*4,y*4,z*4,3,3)-.5)*.05,.3)
def skull(): # long jaws, open; looks towards +x
    f = Field((-3.2,-.6,-2.0),(5.6,4.6,2.0),.085); f.put(ell((-1.2,2.75,0),(1.55,1.15,1.25)),0); f.put(ell((-2.05,2.35,0),(.7,1.2,1.5)),.3)
    for e in (-1,1):
        f.put(cap((-.8,3.0,e*.85),(4.4,2.15,e*.42),.55,.42),.35); f.put(cap((-.9,2.1,e*1.15),(4.2,1.62,e*.55),.34,.32),.25); f.put(cap((-1.9,1.5,e*1.25),(-1.1,2.6,e*1.2),.30,.36),.2); f.put(ell((-.05,3.35,e*.92),(.75,.26,.32),(0,0,-.2)),.15)
    f.put(sbox((2.0,2.55,0),(2.6,.42,.42),.3,(0,0,-.13)),.35); f.put(ell((4.6,2.0,0),(.62,.55,.62)),.3); f.put(ell((-2.3,3.5,0),(.9,.5,.35),(0,0,.35)),.3)
    for e in (-1,1):
        f.put(ell((-.15,2.75,e*1.15),(.58,.52,.75)),.10,cut=True); f.put(ell((-1.45,2.45,e*1.4),(.42,.85,.6),(0,0,.15)),.10,cut=True); f.put(ell((1.55,2.35,e*.95),(.85,.36,.5),(0,0,-.14)),.10,cut=True); f.put(ell((4.55,2.32,e*.42),(.30,.17,.3),(0,0,-.2)),.06,cut=True); f.put(ell((2.95,2.15,e*.75),(.35,.18,.3)),.06,cut=True)
    f.put(ell((1.6,1.35,0),(3.0,.55,.42)),.25,cut=True); f.put(ell((-1.2,1.6,0),(1.5,.9,.62)),.2,cut=True)
    for e in (-1,1):
        chain(f,[(-1.75,1.15,e*1.28),(-.4,.42,e*1.18),(2.2,.10,e*.78),(4.1,.12,e*.36),(4.5,.18,0)],[.30,.40,.32,.27,.27],.2); f.put(ell((-.8,.95,e*1.22),(.8,.5,.22)),.2)
        for i in range(11): t = i/10; x = .55+t*3.95; z = e*(.98-.62*t-.10*t*t); L = (.62,.78,.7,.85,.6,.8,.7,.55,.72,.6,.45)[i]; y = 1.52+.18*t; f.put(cap((x,y,z),(x-.10,y-L,z*.97),.145,.02),.05)
        for i in range(10): t = i/9; x = .8+t*3.3; z = e*(.86-.55*t); L = (.4,.55,.5,.62,.45,.6,.5,.55,.45,.4)[i]; f.put(cap((x,.32,z),(x-.06,.42+L,z*.98),.12,.02),.05)
    return f.add(lambda x,y,z: (fbm(x*1.4,y*1.4,z*1.4,5,3)-.5)*.10+np.maximum(.035-np.abs(noise3(x*1.1,y*.9,z*1.1,8)-.5),0)*1.1+(fbm(x*5,y*5,z*5,6,2)-.5)*.03,.35)
SKX, SKZ = -66., 31.; sy = gy(SKX,SKZ); VT = vert(); BN = [(-81.5,40.5,.35),(-79.6,38.2,.2),(-76.6,36.0,.9),(-73.0,34.0,3.0),(-69.0,32.6,4.5),(-65.0,31.0,4.9),(-61.2,29.0,4.4),(-58.2,26.6,3.2),(-55.8,24.4,2.2)]; NB = 30
def spine(t):
    k = t*(len(BN)-1); i = min(len(BN)-2,int(k)); f = k-i; p = [BN[max(0,min(len(BN)-1,i+q))] for q in (-1,0,1,2)]; return Vector([.5*((2*p[1][a])+(-p[0][a]+p[2][a])*f+(2*p[0][a]-5*p[1][a]+4*p[2][a]-p[3][a])*f*f+(-p[0][a]+3*p[1][a]-3*p[2][a]+p[3][a])*f**3) for a in (0,2,1)])
for i in range(NB):
    t = i/(NB-1); p = spine(t); d = (spine(min(1,t+.01))-spine(max(0,t-.01))).normalized(); s_ = .38+.95*math.sin(PI*min(1,.12+t*.86))**1.1; s_ *= 1 if t > .3 else .55+1.5*t; o = VT.mesh('bone',.3,0,(0,0,0),0.,1.); B_z = Vector((0,1,0)); z_ = d.cross(B_z).normalized(); y_ = z_.cross(d); G3 = lambda v: Vector((v.x,-v.z,v.y)); M3 = Matrix((G3(d),G3(-z_)*1,G3(y_))).transposed().to_4x4(); o.transform(M3@Matrix.Scale(s_*.98,4)); o.location = g(p.x,sy+p.y,p.z); OB.append(o)
    solid(p.x-.6*s_,p.x+.6*s_,sy+p.y-.5*s_,sy+p.y+1.3*s_,p.z-.6*s_,p.z+.6*s_)
for i in range(10): # ribs: down on both sides into the sand
    t = .36+i*.047; p = spine(t); d = (spine(t+.01)-spine(t-.01)); d.y = 0; d.normalize(); s = Vector((-d.z,0,d.x)); w = 3.5*math.sin(PI*(.22+i*.065)); top = sy+p.y
    for e in (-1,1):
        if (i,e) in ((2,1),(6,-1)): continue
        brk = {(4,1):.62,(8,1):.7,(1,-1):.66}.get((i,e),1); K = [(0,0),(.35,.12),(.75,.02),(1.0,-.30),(1.04,-.62),(.90,-.88),(.70,-1.10)]; hh = top+.5-sy; P = [Vector((p.x,top,p.z))+s*e*(a*w+.25)+Vector((0,b*hh+.05,0))-d*(.25+a*.5) for a, b in K]; m = max(3,round(len(P)*brk)); wire([tuple(q) for q in P[:m]],[.24,.21,.19,.18,.18,.17,.16][:m],'bone',9,5)
        for a, b in zip(P[1:m],P[2:m]): c = (a+b)/2; hx, hy, hz = [abs(b[k]-a[k])/2+.12 for k in range(3)]; solid(c.x-hx,c.x+hx,c.y-hy,c.y+hy,c.z-hz,c.z+hz)
        if brk < 1: q = P[m-1]+s*e*.9; hewn((q.x,gy(q.x,q.z)+.12,q.z),(1.6,.30,.32),'bone',i+9,.13,2,.02,i)
SK = skull(); put(SK,'bone',(-52.2,gy(-52,22)-.28,21.6),.62,.2,.34)
for (x, z), yw, L in (((-61.4,34.6),.5,2.6),((-71.8,28.4),2.0,2.4)): # long leg bones
    y = gy(x,z)+.22; dx, dz = math.cos(yw)*L/2, -math.sin(yw)*L/2; wire([(x-dx,y,z-dz),(x-dx*.6,y+.05,z-dz*.6),(x,y+.1,z),(x+dx*.6,y+.05,z+dz*.6),(x+dx,y,z+dz)],[.34,.21,.18,.21,.33],'bone',10,4); [sphere(.30,x+q*dx*1.03+a*dz*.13,y+.02,z+q*dz*1.03-a*dx*.13,'bone',(1,.95,1),12) for q in (-1,1) for a in (-1,1)]; solid(x-abs(dx)-.2,x+abs(dx)+.2,y-.2,y+.32,z-abs(dz)-.2,z+abs(dz)+.2)
# strings on pegs over the ground, boards to walk on
for i in range(7): x = -78+i*4.0; q = [(x,z) for z in (20.4,42)]; [rod((x,gy(x,z)-.2,z),(x,gy(x,z)+.55,z),.035,'woodX',6) for x, z in q]; rod((x,gy(*q[0])+.42,20.4),(x,gy(*q[1])+.42,42),.012,'clothW',4) if i in (0,6) else None
for z in (20.4,42): rod((-78,gy(-78,z)+.42,z),(-54,gy(-54,z)+.42,z),.012,'clothW',4)
def wtent(x, z, w, d, m='canvas', ax='x', seed=1): # white walled tent of an expedition; ridge along ax
    y = gy(x,z)-.03; e_, r_ = 1.75, 3.35; P = (lambda u, h, v: (x+u,y+h,z+v)) if ax == 'x' else (lambda u, h, v: (x+v,y+h,z-u)); n = 8; roof = []
    for e in (-1,1):
        vs = [P(-w/2-.15+(w+.3)*i/n, (r_*(1-t)+e_*t)-.16*math.sin(PI*t)-(.07*math.sin(PI*i/n) if t < .1 else 0)+(-.10*abs(math.sin(i*PI/2)) if t > .9 else 0), e*(d/2+.22)*t) for i in range(n+1) for t in (0,.25,.5,.75,1)]; f = [(i*5+j,i*5+j+1,i*5+j+6,i*5+j+5) for i in range(n) for j in range(4)]; both(vs,f if e > 0 else [q[::-1] for q in f],m,None,.014)
        vs = [P(-w/2+w*i/n,h,e*(d/2+.03*math.sin(i*2.2))) for i in range(n+1) for h in (e_+.06,0)]; both(vs,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(n)],m,None,.014)
        for i in range(4): u = -w/2+w*i/3; a, b = P(u,e_,e*(d/2+.22)), P(u,0,e*(d/2+1.7)); b = (b[0],gy(b[0],b[2]),b[2]); rod(a,b,.014,'rope',5); rod((b[0],b[1]-.1,b[2]),(b[0],b[1]+.3,b[2]),.032,'woodX',6)
        a, b = P(-w/2,0,e*d/2-.05), P(w/2,e_,e*d/2+.05); solid(min(a[0],b[0]),max(a[0],b[0]),y,y+e_,min(a[2],b[2]),max(a[2],b[2])); a, b = P(-w/2,0,e*d*.12), P(w/2,0,e*d*.40); solid(min(a[0],b[0]),max(a[0],b[0]),y+2.3,y+2.75,min(a[2],b[2]),max(a[2],b[2]))
    a, b = P(-w/2,0,-d*.16), P(w/2,0,d*.16); solid(min(a[0],b[0]),max(a[0],b[0]),y+2.95,y+3.3,min(a[2],b[2]),max(a[2],b[2]))
    vs = [P(-w/2+.02,h,v) for v, h in ((-d/2,0),(d/2,0),(d/2,e_),(0,r_-.03),(-d/2,e_))]; quads(vs+[P(-w/2+.05,h,v) for v, h in ((-d/2,0),(d/2,0),(d/2,e_),(0,r_-.03),(-d/2,e_))],[(4,3,2,1,0),(5,6,7,8,9)] if ax == 'x' else [(4,3,2,1,0),(5,6,7,8,9)],m); a, b = P(-w/2-.05,0,-d/2), P(-w/2+.08,0,d/2); solid(min(a[0],b[0]),max(a[0],b[0]),y,y+2.4,min(a[2],b[2]),max(a[2],b[2]))
    for e in (-1,1): both([P(w/2-.02+q[0],q[1],e*q[2]) for q in ((0,0,d/2),(.35,0,d*.30),(.25,1.5,d*.24),(.05,r_-.1,.02),(0,e_,d/2))],[(0,1,2,4),(2,3,4,4)] if False else [(0,1,2,4)],m,None,.014); both([P(w/2-.02+q[0],q[1],e*q[2]) for q in ((.25,1.5,d*.24),(.05,r_-.1,.02),(0,e_,d/2))],[(0,1,2)],m,None,.014)
    for u in (-w/2+.1,w/2-.05): p = P(u,0,0); rod((p[0],y,p[2]),(p[0],y+r_-.03,p[2]),.05,'woodY',8)
    a, b = P(-w/2+.3,0,-d/2+.3), P(w/2-.3,0,d/2-.3); SURF.append(dict(n='digtent%d'%seed,y=0,g=1,r=[round(v,2) for v in (min(a[0],b[0]),max(a[0],b[0]),min(a[2],b[2]),max(a[2],b[2]))],h=1.7)); return P, y
def bed(x, z, ax='x'): y = gy(x,z); l, w = (1.0,.45) if ax == 'x' else (.45,1.0); bx(x-l,x+l,y+.46,y+.56,z-w,z+w,'canvas',.03); [rod((x+a*l*.85,y,z+b*w*.8),(x-a*l*.85 if ax != 'x' else x+a*l*.55,y+.48,z-b*w*.8 if ax == 'x' else z+b*w*.55),.03,'woodX',6) for a in (-1,1) for b in (-1,1)]; o = rbox((.45,.18,.75) if ax == 'x' else (.75,.18,.45),'clothW',.08,2); o.location = g(x-l*.7 if ax == 'x' else x,y+.64,z if ax == 'x' else z-w*.7); OB.append(o); bx(x-(l*.25 if ax == 'x' else l*.98),x+l*.98,y+.55,y+.63,z-(w*.98 if ax == 'x' else w*.25),z+w*.98,'clothB',.03,False)
wtent(-52,48,6.4,4.6,'canvas','x',1); wtent(-52,56,6.4,4.6,'canvas','x',2); wtent(-68,56,7.4,5.0,'clothW','z',3); [bed(x,z) for x, z in ((-53.6,46.6),(-53.6,49.4),(-53.6,54.6))]
# table with the big map, board, crates
tx, tz = -62.0, 48.6; ty = gy(tx,tz); bx(tx-1.7,tx+1.7,ty+.98,ty+1.08,tz-1.0,tz+1.0,'woodX',.02); [rod((tx+a*1.5,ty-.05,tz+b*.8),(tx+a*1.1,ty+1.0,tz-b*.8),.05,'woodY',7) for a in (-1,1) for b in (-1,1)]; pic([(tx-1.1,ty+1.092,tz+.80),(tx+1.1,ty+1.092,tz+.80),(tx+1.1,ty+1.092,tz-.80),(tx-1.1,ty+1.092,tz-.80)],'map'); surf('digtable',ty+1.08,tx-1.6,tx+1.6,tz-.9,tz+.9,1.6)
[rod((tx+a*2.3,ty-.2,tz+b*1.7),(tx+a*2.3,ty+(3.0 if b < 0 else 2.6),tz+b*1.7),.05,'woodY',7) for a in (-1,1) for b in (-1,1)]; sail([(tx-2.6,ty+3.0,tz-2.0),(tx+2.6,ty+3.0,tz-2.0),(tx+2.6,ty+2.55,tz+2.0),(tx-2.6,ty+2.55,tz+2.0)],'clothB',.25,8,6,(0,2))
bxz = -44.6; by = gy(bxz,40); bx(bxz-.1,bxz+.1,by+.9,by+3.1,37.6,41.2,'woodX',.02); [rod((bxz+.05,by-.2,z),(bxz+.05,by+3.2,z),.07,'woodY',7) for z in (37.7,41.1)]; [panel(Side('w',bxz-.1,bxz+.1,37.6,41.2),'map',1.8,by+2.0,1.9,.02,None,'pic')]
def crate(x, z, w, h, d, yaw=0., y=None, m='woodX'):
    y = gy(x,z)-.02 if y is None else y; T_ = Matrix.Rotation(yaw,4,'Z'); L = []
    for q, s in (((0,h/2,0),(w-.08,h-.08,d-.08)),): o = rbox(s,m,.01); o.location = g(*q); L.append(o)
    for a in (-1,1):
        for b in (-1,1): o = rbox((.12,h,.12),'woodY',.015); o.location = g(a*(w/2-.05),h/2,b*(d/2-.05)); L.append(o)
        for yy in (.07,h-.07): o = rbox((w,.13,.05),'woodZ',.012); o.location = g(0,yy,a*(d/2-.01)); L.append(o); o = rbox((.05,.13,d),'woodZ',.012); o.location = g(a*(w/2-.01),yy,0); L.append(o)
    for o in L: l = Vector(o.location); o.location = Vector((0,0,0)); o.transform(T_@Matrix.Translation(l)); o.location = g(x,y,z); OB.append(o)
    solid(x-w*.5,x+w*.5,y,y+h,z-d*.5,z+d*.5); return y+h
for x, z, w, h, d, a in ((-74.6,48.0,1.6,1.2,1.2,.1),(-76.6,48.6,1.4,1.4,1.4,-.2),(-75.4,50.2,2.0,1.0,1.2,.05),(-48.0,30.4,1.5,1.2,1.3,.15),(-47.6,32.6,1.3,1.0,1.3,-.1),(-57.6,60.2,1.5,1.2,1.2,.1),(-84.0,28,1.6,1.3,1.3,.2)): t = crate(x,z,w,h,d,a); surf('crate%d'%int(-x*10),t,x-w/2+.15,x+w/2-.15,z-d/2+.15,z+d/2-.15,2)
crate(-75.0,48.2,1.1,.9,1.0,.4,gy(-75,48)+1.18)
car('pickup','khaki',-82.6,54,.35,gy(-82.6,54)-.03)
# lookout made of poles with a ladder, over the bones
qx, qz = -80.4, 25.4; qy = gy(qx,qz); LV = 5.2
[rod((qx+a*1.75,qy-.3,qz+b*1.75),(qx+a*1.45,qy+LV+(1.1 if 1 else 0),qz+b*1.45),.10,'woodY',8) for a in (-1,1) for b in (-1,1)]; [solid(qx+a*1.6-.14,qx+a*1.6+.14,qy,qy+LV,qz+b*1.6-.14,qz+b*1.6+.14) for a in (-1,1) for b in (-1,1)]
for y in (1.6,3.6):
    f = 1.75-.3*y/6.3
    for a in (-1,1): rod((qx-f,qy+y,qz+a*f),(qx+f,qy+y+1.6,qz+a*f),.05,'woodX',6); rod((qx+a*f,qy+y,qz-f),(qx+a*f,qy+y,qz+f),.055,'woodX',6)
bx(qx-1.9,qx+1.9,qy+LV-.14,qy+LV-.04,qz-1.9,qz+1.9,'woodX',.0); [bx(qx-1.9+i*.38,qx-1.9+i*.38+.33,qy+LV-.04,qy+LV,qz-1.9,qz+1.9,('woodX','woodZ')[i%2],.012,False) for i in range(10)]; solid(qx-1.9,qx+1.9,qy+LV-.04,qy+LV,qz-1.9,qz+1.9); [rod((qx+a*1.45,qy+LV+1.0,qz-1.45),(qx+a*1.45,qy+LV+1.0,qz+1.45),.05,'woodX',6) for a in (-1,)]; [rod((qx-1.45,qy+LV+1.0,qz+a*1.45),(qx+1.45,qy+LV+1.0,qz+a*1.45),.05,'woodX',6) for a in (-1,1)]
bx(qx+1.9,qx+3.0,qy+LV-.14,qy+LV,qz-.75,qz+.75,'woodX',.0,False) if False else None; ramp(qx+1.9,qx+10.9,qy+0,qy+LV,qz-.75,qz+.75,'woodX') if False else None
nst = 15
for i in range(nst): y1 = qy+LV*(i+1)/nst; x0 = qx+1.9+(nst-1-i)*.52; bx(x0,x0+.62,y1-.09,y1,qz-.75,qz+.75,'woodX',.015,True)
for e in (-1,1): rod((qx+1.9+nst*.52,qy,qz+e*.72),(qx+1.9,qy+LV-.1,qz+e*.72),.09,'woodY',8)
tilted((qx+1.9+nst*.26,qy+LV/2-.08,qz),(math.hypot(nst*.52,LV),.16,1.5),(0,0,-math.atan2(LV,nst*.52))); [rod((qx+1.9+nst*.26,qy-.2,qz+e*.7),(qx+1.9+nst*.26,qy+LV/2,qz+e*.7),.07,'woodY',7) for e in (-1,1)]
surf('lookout',qy+LV,qx-1.5,qx+1.6,qz-1.5,qz+1.5,9)
for i, q in enumerate(((-86,-46,43,47),(-60,-46,36,44),(-70,-58,8,19),(-86,-72,8,20),(-86,-83,30,48),(-64,-57,51,64),(-78,-73,52,64),(-57,-45,8,17),(-70,-62,26,36))): surfg('dig%d'%i,*q)
for i in range(18): x, z = kr.uniform(-84,-48), kr.uniform(12,42); q = kr.uniform(.15,.4); hewn((x,gy(x,z)+q*.2,z),(q*1.8,q,q*1.3),kr.choice(('lime','rock')),i+500,.12 if q > .25 else .06,2,.03,kr.random()*3)
