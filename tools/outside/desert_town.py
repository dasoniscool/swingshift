# ── the town: mud brick houses round a market square, awnings, a well, a dove tower, stairs to every other roof
wr = random.Random(9); TW = .5
def patch(s, u, y, r, m='brickM', sd=0): # plaster has fallen off
    q = random.Random(sd); n = 11; P = [s.p(u,y,.014)]+[s.p(u+math.cos(a)*r*(1+q.uniform(-.35,.3)),y+math.sin(a)*r*.62*(1+q.uniform(-.35,.3)),.014) for a in [i*2*PI/n for i in range(n)]]; quads(P,[(0,1+i,1+(i+1)%n) for i in range(n)],m)
def spandrel(s, u, w, y, m, d=TW, n=8): # round top for an opening: fills the two corners
    r = w/2
    for sg in (-1,1):
        pts = [(u+sg*r*math.cos(a), y-r+r*math.sin(a)) for a in [i*PI/2/n for i in range(n+1)]]; c = (u+sg*r, y); F = [s.p(*p,0) for p in pts]+[s.p(*c,0)]; K = [s.p(*p,-d) for p in pts]+[s.p(*c,-d)]; k = n+1; fr = [(k,i+1,i) if sg > 0 else (k,i,i+1) for i in range(n)]; bk = [tuple(j+k+1 for j in f[::-1]) for f in fr]; un = [((i,i+1,i+1+k+1,i+k+1) if sg > 0 else (i+1,i,i+k+1,i+1+k+1)) for i in range(n)]; quads(F+K, fr+bk+un, m)
def ringstones(s, u, w, y, m='mudW', out=.05, n=9): # the edge of an arch
    r = w/2; h = y-r
    for i in range(n): a0, a1 = PI*i/n+.02, PI*(i+1)/n-.02; q = [(u+math.cos(a)*q_, h+math.sin(a)*q_) for q_, a in ((r,a0),(r+.24,a0),(r+.24,a1),(r,a1))]; P = [s.p(*p,out) for p in q]+[s.p(*p,-.02) for p in q]; quads(P,[(0,1,2,3),(1,5,6,2),(0,3,7,4),(4,5,1,0),(3,2,6,7)],m)
    for e in (-1,1): s.bx(u+e*(r+.12)-.12,u+e*(r+.12)+.12,0,h,-.02,out,m,0)
def slit(s, u, y, w=.8, h=1.1, kind=0, trim='mudW'): # small window: a deep hole with a wooden lattice
    s.quad(u-w/2,u+w/2,y,y+h,.012,'black') if kind == 9 else None; q = [s.p(u-w/2,y,.02),s.p(u+w/2,y,.02),s.p(u+w/2,y+h,.02),s.p(u-w/2,y+h,.02)]; quads(q,[(0,1,2,3)],'black'); s.bx(u-w/2-.14,u+w/2+.14,y-.16,y,0,.16,trim,.03); s.bx(u-w/2-.10,u-w/2,y,y+h,0,.09,trim,.02); s.bx(u+w/2,u+w/2+.10,y,y+h,0,.09,trim,.02); s.bx(u-w/2-.18,u+w/2+.18,y+h,y+h+.16,0,.13,'darkX',.02)
    if kind == 0: [s.bx(u-w/2+w*i/6-.018,u-w/2+w*i/6+.018,y,y+h,.02,.06,'darkY',0) for i in range(1,6)]; [s.bx(u-w/2,u+w/2,y+h*i/6-.018,y+h*i/6+.018,.03,.07,'darkX',0) for i in range(1,6)]
    else: c = ('doorB','doorG')[kind%2]; [(s.bx(*sorted((u+e*w*.5,u+e*(w*.5+.40))),y+.02,y+h-.02,.02,.07,c,.02), [s.bx(*sorted((u+e*(w*.5+.05),u+e*(w*.5+.35))),y+.12+i*.2,y+.17+i*.2,.07,.09,c,0) for i in range(int((h-.2)/.2))]) for e in (-1,1)]; s.bx(u-.02,u+.02,y,y+h,.02,.06,'darkY',0); s.bx(u-w/2,u+w/2,y+h*.5-.02,y+h*.5+.02,.02,.06,'darkX',0)
def wdoor(s, u, w, h, col='doorB', d=.03): # closed door under an arch
    r = w/2; n = 10; pts = [(u-r,0),(u+r,0)]+[(u+r*math.cos(a),h-r+r*math.sin(a)) for a in [i*PI/n for i in range(n+1)]]; quads([s.p(*p,d) for p in pts],[tuple(range(len(pts)))],col); ringstones(s,u,w,h,'mudW',.09); s.bx(u-.03,u+.03,0,h-.02,d,d+.05,'darkY',0)
    for e in (-1,1): [s.bx(u+e*r*.52-r*.34,u+e*r*.52+r*.34,y,y+hh,d,d+.035,col,.02) for y, hh in ((.2,h*.30),(h*.30+.36,h*.24))]; p = s.p(u+e*.14,h*.44,d+.07); sphere(.05,*p,'brass',n=8)
    for y in (.35,h*.62): s.bx(u-r*.96,u+r*.96,y,y+.07,d,d+.045,'iron',0)
def house(x0, x1, z0, z1, h, m='mud', room=None, wins=(), doors=(), stair=None, par=.75, dome=None, sd=1, beams='ns', y=0., floor='earth', hatch=None): # room = openings [(side,u,w,h)], stair = (side, from, to)
    R = random.Random(sd); S = {k: Side(k,x0,x1,z0,z1) for k in 'nsew'}; ops = {k: [q for q in (room or []) if q[0] == k] for k in 'nsew'}
    if room:
        for k, s in S.items():
            hs = [(q[1]-q[2]/2,q[1]+q[2]/2,-.2,q[3],None) for q in ops[k]]; wall(s,-.3,h,m,hs,0.,deep=TW); a = TW if k in 'ew' else TW; inn = [(q[0],q[1],q[2],q[3],None) for q in hs]; wall(s,-.3,h,'mudW',inn,-TW,TW,s.W-TW,0.001,back=True); cuts = sorted({0,s.W,*[q[0] for q in hs],*[q[1] for q in hs]})
            for a, b in zip(cuts,cuts[1:]): q = next((q for q in hs if q[0] <= a+1e-4 and q[1] >= b-1e-4),None); s.solid(a,b,(q[3]-.0 if q else -.3),h,-TW,0)
            for q in ops[k]:
                if q[3] > 1.9 or len(q) > 4: spandrel(s,q[1],q[2],q[3],m); ringstones(s,q[1],q[2],q[3],'mudW')
        flat(x0+.02,x1-.02,z0+.02,z1-.02,.04,floor); solid(x0,x1,-.5,.04,z0,z1); holes = [(hatch[0],hatch[1],h-1,h+1,hatch[2],hatch[3])] if hatch else []; mass([x0+.01,x1-.01,h-.34,h,z0+.01,z1-.01],holes,'mudD'); [rod((x,h-.42,z0+.2),(x,h-.42,z1-.2),.10,'darkZ',7) for x in np.arange(x0+1.0,x1-.6,1.15) if not hatch or not hatch[0]-.1 < x < hatch[1]+.1]
    else:
        for k, s in S.items(): wall(s,-.3,h,m)
        solid(x0,x1,-.5,h,z0,z1); quads([(x0,h,z1),(x1,h,z1),(x1,h,z0),(x0,h,z0)],[(0,1,2,3)],'mudD')
    for k, s in S.items(): # parapet, soft corners, beams that stick out, patches of bare brick
        gap = [stair[2]-.9,stair[2]+.9] if stair and stair[0] == k else None; segs = [(0,s.W)] if not gap else [(0,min(gap)),(max(gap),s.W)]
        for a, b in segs:
            if b-a > .1: o = rbox((b-a+.10,par+.1,.42) if k in 'ns' else (.42,par+.1,b-a+.10),m,.13,2); p = s.p((a+b)/2,h+par/2-.05,-.17); o.location = g(*p); OB.append(o); s.solid(a,b,h,h+par,-.38,.04)
        if par > .6: [OB.append(o) or setattr(o,'location',g(*s.p(u,h+par+.12,-.17))) for u in np.arange(.55,s.W-.3,1.5) if not gap or not min(gap)-.3 < u < max(gap)+.3 for o in [rbox((.62,.42,.40) if k in 'ns' else (.40,.42,.62),m,.12,2)]]
        if k in beams: [rod(s.p(u,h-.45,-.1),s.p(u,h-.45,.42+R.uniform(0,.2)),.085,'darkY',7) for u in np.arange(.7,s.W-.4,1.15)]
        for i in range(max(1,int(s.W/5))): u, yy, r = R.uniform(1,s.W-1), R.uniform(.5,h-1.2), R.uniform(.45,.95); (any(abs(u-q[1]) < q[2]/2+r+.2 and yy-r < q[3]+.3 for q in ops[k]) or any(q[0] == k and abs(u-q[1]) < 1.0+r and abs(yy-q[2]-.5) < 1+r for q in wins) or any(q[0] == k and abs(u-q[1]) < 1.2+r for q in doors) or u-r*1.3 < .1 or u+r*1.3 > s.W-.1) or patch(s,u,yy,r,'brickM',sd*31+i+ord(k))
        o = rbox((s.W+.2,.55,.34) if k in 'ns' else (.34,.55,s.W+.2),m,.15,2); 
        for a, b in (lambda c: list(zip(c[0::2],c[1::2])))([0]+[v for q in sorted(ops[k],key=lambda q: q[1]) for v in (q[1]-q[2]/2-.26,q[1]+q[2]/2+.26)]+[v for q in sorted([d for d in doors if d[0] == k],key=lambda q: q[1]) for v in (q[1]-.95,q[1]+.95)]+[s.W]) if not (ops[k] and [d for d in doors if d[0] == k]) else []: 
            if b-a > .3: o = rbox((b-a,.7,.30) if k in 'ns' else (.30,.7,b-a),m,.14,2); o.location = g(*s.p((a+b)/2,.0,.02)); OB.append(o)
    for ex in (x0,x1):
        for ez in (z0,z1): o = turned([(0,-.2),(.46,-.2),(.40,.5),(.30,h*.6),(.25,h+par*.6),(.12,h+par+.16),(0,h+par+.2)],ex-(.10 if ex > x0 else -.10),0,ez-(.10 if ez > z0 else -.10),m,12)
    for q in wins: slit(S[q[0]],q[1],q[2],*(q[3:5] if len(q) > 3 else (.8,1.1)),kind=(q[5] if len(q) > 5 else 0))
    for q in doors: wdoor(S[q[0]],q[1],q[2] if len(q) > 2 else 1.5,q[3] if len(q) > 3 else 2.9,q[4] if len(q) > 4 else 'doorB')
    if dome: cx, cz, r = dome; turned([(r+.25,0),(r+.25,.5),(r+.1,.62)]+[(r*math.cos(a),.62+r*.95*math.sin(a)) for a in [i*PI/2/9 for i in range(10)]],cx,h,cz,'mudW',28); turned([(0,0),(.12,.0),(.05,.3),(.14,.45),(.0,.75)],cx,h+.6+r*.95,cz,'gold',12); solid(cx-r*.8,cx+r*.8,h,h+r*1.3,cz-r*.8,cz+r*.8); [slit(Side(k,cx-r-.24,cx+r+.24,cz-r-.24,cz+r+.24),r+.24,h+.1,.01,.01,0) for k in ()]
    if stair: # steps outside, along a wall
        k, a, b = stair; s = S[k]; n = max(4,int(h/.36)); sg = 1 if b > a else -1; L_ = abs(b-a)-.9
        for i in range(n): u0 = a+sg*L_*i/n; u1 = a+sg*L_*(i+1)/n; s.bx(*sorted((u0,u1)),-.3,h*(i+1)/n,.0,1.5,m,.04,False)
        s.bx(*sorted((a+sg*L_,b+sg*.9)),-.3,h,0,1.5,m,.05,True); p0, p1 = s.p(a,0,.75), s.p(a+sg*L_,h,.75); an = math.atan2(h,L_); c = [(p0[i]+p1[i])/2 for i in range(3)]; LL = math.hypot(h,L_)+.3; dx, dz = s.U[0]*sg, s.U[1]*sg; al = abs(dx) > .5
        tilted((c[0]-(dx*-1)*0+(math.sin(an)*dx*1)*.0+dx*math.sin(an)*.12,c[1]-.10*math.cos(an)+.17,c[2]+dz*math.sin(an)*.12),(LL,.24,1.5) if al else (1.5,.24,LL),(0,0,an*dx) if al else (-an*dz,0,0)); s.solid(a+sg*L_*.35 if sg > 0 else a+sg*L_,a+sg*L_ if sg > 0 else a+sg*L_*.35,-.3,h*.33,0,1.5)
def both(vs, fs, m, uv=None, t=.012): # thin cloth seen from both sides
    N = [Vector((0,0,0)) for _ in vs]
    for f in fs: q = [Vector(vs[i]) for i in f]; n = (q[2]-q[0]).cross(q[3]-q[1]) if len(q) > 3 else (q[1]-q[0]).cross(q[2]-q[0]); [N[i].__iadd__(n) for i in f]
    N = [n.normalized()*t if n.length > 1e-9 else n for n in N]; quads([tuple(Vector(v)+n) for v, n in zip(vs,N)],fs,m,uv=uv); quads([tuple(Vector(v)-n) for v, n in zip(vs,N)],[f[::-1] for f in fs],m,uv=uv and [uv[i*4+j] for i in range(len(fs)) for j in (3,2,1,0)])
def sail(P, n_, sag=.9, nx=8, nz=6, k=(0,3)): # cloth between four corners, hanging a little
    A_, B1, C_, D_ = [Vector(p) for p in P]; S = SIGNS[n_]; f = lambda i, j: (A_+(B1-A_)*i/nx)*(1-j/nz)+(D_+(C_-D_)*i/nx)*j/nz-Vector((0,sag*(4*(i/nx)*(1-i/nx)*.6+4*(j/nz)*(1-j/nz)*.4),0)); vs = [tuple(f(i,j)) for i in range(nx+1) for j in range(nz+1)]; fs, uv = [], []
    for i in range(nx):
        for j in range(nz): q = i*(nz+1)+j; fs.append((q,q+nz+1,q+nz+2,q+1)); a, b, c, d = i/nx, (i+1)/nx, j/nz, (j+1)/nz; m = lambda u, v: (S[0]+(S[2]-S[0])*min(.999,(u*k[1])%1.0001),S[1]+(S[3]-S[1])*v); uv += [m(a,c),m(a+1/nx*.999,c) if (a*k[1])%1+k[1]/nx <= 1.001 else m(a,c),m(a+1/nx*.999,d) if (a*k[1])%1+k[1]/nx <= 1.001 else m(a,d),m(a,d)]
    both(vs,fs,'pic',uv)
def cloth_roof(s, u0, u1, y, out, n_, drop=.8): # awning of printed cloth on poles
    P = [s.p(u0,y,.05),s.p(u1,y,.05),s.p(u1,y-drop,out),s.p(u0,y-drop,out)]; sail(P,n_,.18,8,4,(0,2 if u1-u0 > 3.4 else 1)); [rod(s.p(u,-.1,out-.05),s.p(u,y-drop+.12,out-.05),.06,'woodY',7) for u in (u0+.08,u1-.08)]; s.rod((u0-.1,y-drop+.02,out-.04),(u1+.1,y-drop+.02,out-.04),.045,'woodX',6); s.solid(u0,u1,y-drop-.05,y-drop*.35,.2,out); [s.solid(u-.1,u+.1,0,y-drop,out-.15,out+.05) for u in (u0+.08,u1-.08)]
def basket(x, y, z, r, m, h=.42, seed=0): # basket heaped with something
    turned([(0,0),(r*.72,0),(r*.95,h*.7),(r,h),(r*.9,h),(r*.84,h*.72),(0,h*.72)],x,y,z,'rope',16); R = random.Random(seed); turned([(r*.88,0),(r*.55,h*.40),(0,h*.62)],x,y+h*.74,z,m,14)
def stall(x, z, w, d, n_, yaw=0, sd=0): # market stand along x, open to +z (or -z)
    R = random.Random(sd); s = 1 if yaw == 0 else -1; y0 = 0; bx(x-w/2,x+w/2,.95,1.05,z-d/2,z+d/2,'woodX',.02); [bx(x+a*(w/2-.12)-.07,x+a*(w/2-.12)+.07,0,.95,z+b*(d/2-.12)-.07,z+b*(d/2-.12)+.07,'woodY',.02) for a in (-1,1) for b in (-1,1)]; [rod((x+a*(w/2+.05),-.1,z+b*(d/2+.3)),(x+a*(w/2+.05),2.9+(.35 if b*s < 0 else 0),z+b*(d/2+.3)),.055,'woodY',7) for a in (-1,1) for b in (-1,1)]
    sail([(x-w/2-.25,3.28 if s > 0 else 2.92,z-d/2-.45),(x+w/2+.25,3.28 if s > 0 else 2.92,z-d/2-.45),(x+w/2+.25,2.92 if s > 0 else 3.28,z+d/2+.55),(x-w/2-.25,2.92 if s > 0 else 3.28,z+d/2+.55)],n_,.22,8,5,(0,2)); both([(x-w/2,.94,z+s*(d/2+.02)),(x+w/2,.94,z+s*(d/2+.02)),(x+w/2,.42,z+s*(d/2+.05)),(x-w/2,.42,z+s*(d/2+.05))],[(0,3,2,1)],'clothR' if sd%2 else 'clothB')
    for i in range(int(w/.75)): basket(x-w/2+.45+i*.75,1.05,z-s*d*.22,.30,R.choice(('clothO','clothR','dates','petP','turq','bone')),.30,sd*9+i)
    solid(x-w/2,x+w/2,0,1.05,z-d/2,z+d/2)
H_ = house
H_(-33,-22,10,19,5.6,'mud',[('s',5.5,1.9,3.3),('e',4.2,1.5,2.7)],[('s',2.2,1.7),('s',9.0,1.7),('n',3,3),('n',8,3),('w',3,2),('w',6.6,2,.8,1.1,1)],(),('w',.6,8.2),sd=1)
H_(-19,-10.6,10,18,7.6,'mudO',None,[('s',1.6,4.8,.8,1.2,1),('s',4.2,4.8,.8,1.2,1),('s',6.8,4.8,.8,1.2,1),('s',6.6,1.7),('e',2,4.6),('e',5.8,4.6),('n',2.4,4.6),('n',6,4.6),('w',4,4.6)],[('s',2.6,1.6,3.0,'doorG')],None,.8,(-14.8,14,2.7),2)
H_(-33.4,-25.6,21.6,27.4,4.4,'mudR',None,[('s',5.8,1.6),('n',4,2.2),('w',3,1.8)],[('s',2.4,1.5,2.8)],('e',.4,5.0),sd=3)
H_(-21.6,-12.8,20.6,27.2,4.8,'mudW',[('s',4.4,3.6,3.4),('e',3.3,1.6,2.8)],[('w',3.3,1.7),('n',4.4,2.4)],(),None,.7,None,4,'n')
H_(5,13.6,9.4,18,6.2,'mud',[('s',4.3,1.9,3.3),('w',4.3,1.8,3.0)],[('s',1.6,3.9,.8,1.1,1),('s',7,3.9,.8,1.1,1),('e',2.4,2),('e',6,2),('n',4.3,3)],(),('n',.5,7.4),sd=5)
H_(16,24.6,9,17,8.6,'mudW',None,[('s',1.6,5.4,.9,1.4,2),('s',4.3,5.4,.9,1.4,2),('s',7,5.4,.9,1.4,2),('w',2.2,5.4,.9,1.4),('w',5.8,5.4,.9,1.4),('n',2,5.4),('n',6,5.4),('e',4,5.4),('s',6.8,1.7)],[('s',2.4,1.7,3.1,'doorB')],None,.9,(20.3,13,2.5),6)
H_(14.4,23,20.8,27.2,5.0,'mudO',[('s',4.3,4.2,3.5),('n',2.4,1.6,2.8)],[('w',3.2,1.7),('e',3.2,1.7)],(),None,.7,None,7,'n')
H_(26,32.6,14,25.6,4.6,'mudR',None,[('w',3,2.1),('w',8.4,2.1),('e',3,2.1),('s',4.6,2.1)],[('w',5.8,1.6,2.9,'doorG')],('n',.4,6.0),sd=8)
H_(-33.4,-23.6,34.6,43.4,6.0,'mudO',[('n',4.9,2.0,3.3),('e',5.8,1.5,2.8)],[('n',1.7,3.6,.8,1.2,2),('n',8.1,3.6,.8,1.2,2),('w',4,2),('s',3,2),('s',7,2)],(),('s',.5,8.4),sd=9)
H_(-20.4,-12.4,36,45,8.2,'mud',None,[('n',1.8,5.2,.8,1.2,1),('n',6.2,5.2,.8,1.2,1),('n',6.2,1.7),('e',2,5),('e',6.6,5),('w',3,5),('s',4,5)],[('n',2.8,1.7,3.0,'doorB')],None,.9,None,10)
H_(-20.4,-9.4,48.4,56.6,5.2,'mudR',[('n',3.0,1.8,3.1),('e',4.2,2.6,3.2)],[('n',8,1.8),('w',4,1.8),('s',3,1.8),('s',8,1.8)],(),('s',.6,8.6),sd=11)
H_(12.6,22.2,34.4,43.2,5.4,'mud',[('n',4.8,2.0,3.3),('w',4.4,1.6,2.9)],[('n',1.7,1.8),('n',7.9,1.8),('e',2.6,2),('e',6.4,2),('s',4.8,2)],(),('e',.5,8.0),sd=12)
H_(25.4,32.6,33,41.6,7.2,'mudW',None,[('n',1.6,4.4,.9,1.3,1),('n',5.6,4.4,.9,1.3,1),('w',2.2,4.4,.9,1.3,1),('w',6.4,4.4,.9,1.3,1),('w',6.6,1.6),('s',3.6,4.4)],[('w',2.8,1.6,3.0,'doorG')],None,.85,(29,37.3,2.3),13)
H_(4.6,13.2,47,56.4,6.4,'mudO',None,[('n',2,4),('n',6.6,4),('w',2.6,4),('w',6.8,4),('w',6.9,1.6),('e',4,4),('s',4,4)],[('w',3.2,1.6,2.9)],('n',.6,7.4),sd=14)
# caravan yard with arches
CX0, CX1, CZ0, CZ1 = 17,31.4,46,57
for k, ops in (('n',[(3.4,2.6),(7.2,2.6),(11,2.6)]),('w',[(3.4,2.4),(7.6,2.4)]),('s',[]),('e',[])): 
    s = Side(k,CX0,CX1,CZ0,CZ1); hs = [(u-w/2,u+w/2,-.2,3.2,None) for u, w in ops]; wall(s,-.3,4.2,'mud',hs,0,deep=TW); wall(s,-.3,4.2,'mudW',[(*q[:4],None) for q in hs],-TW,TW,s.W-TW,.001,back=True); cuts = sorted({0,s.W,*[v for q in hs for v in q[:2]]}); [s.solid(a,b,3.2 if any(q[0] <= a+1e-4 and q[1] >= b-1e-4 for q in hs) else -.3,4.2,-TW,0) for a, b in zip(cuts,cuts[1:])]; [(spandrel(s,u,w,3.2,'mud'),ringstones(s,u,w,3.2)) for u, w in ops]; o = rbox((s.W+.1,.34,.62) if k in 'ns' else (.62,.34,s.W+.1),'mud',.14,2); o.location = g(*s.p(s.W/2,4.28,-.25)); OB.append(o)
bx(CX0+.5,CX1-.5,3.0,3.24,CZ1-3.6,CZ1-.5,'mudD',0); [rod((x,0,CZ1-3.5),(x,3.0,CZ1-3.5),.13,'woodY',8) for x in np.arange(CX0+1,CX1,2.45)]; [solid(x-.13,x+.13,0,3,CZ1-3.63,CZ1-3.37) for x in np.arange(CX0+1,CX1,2.45)]; bx(CX0+.8,CX1-3,.0,.55,CZ1-1.2,CZ1-.5,'mud',.06); [rod((x,2.92,CZ1-3.7),(x,2.92,CZ1-.6),.08,'darkZ',6) for x in np.arange(CX0+1,CX1,1.2)]
# gates and the wall round the edge
def gate(x, z0, z1, h=5.6): 
    for a, b in ((z0,z0+1.6),(z1-1.6,z1)): frustum(x-.95,x+.95,a,b,-.4,h+.9,.14,.12,'mud')
    s = Side('w',x-.6,x+.6,z0,z1); wall(s,h-2.6,h,'mud',[(1.5,z1-z0-1.5,h-2.7,h-1.0,None)],0,deep=1.2) if False else bx(x-.6,x+.6,h-1.1,h,z0+1.4,z1-1.4,'mud',.08); [bx(x-.5,x+.5,h,h+.5,z,z+.6,'mud',.1,False) for z in np.arange(z0+1.8,z1-2,1.15)]; panel(Side('w',x-.62,x+.62,z0,z1),'frieze',(z1-z0)/2,h-.55,.8,.0,z1-z0-3.4); panel(Side('e',x-.62,x+.62,z0,z1),'frieze',(z1-z0)/2,h-.55,.8,.0,z1-z0-3.4)
gate(-35.4,27.0,33.8); gate(34.0,26.4,33.2); 
def lowwall(x0, x1, z0, z1, h, m='mud', sd=0):
    R = random.Random(sd); L = max(x1-x0,z1-z0); al = x1-x0 > z1-z0; n = max(1,round(L/1.7))
    for i in range(n): a, b = i/n, (i+1)/n; hh = h*R.choice((1,1,.96,.8,.6 if n > 3 else 1)); q = (x0+(x1-x0)*a,x0+(x1-x0)*b,z0,z1) if al else (x0,x1,z0+(z1-z0)*a,z0+(z1-z0)*b); o = rbox((q[1]-q[0]+.2,hh+.4,q[3]-q[2]+.2),m,.15,2); o.location = g((q[0]+q[1])/2,hh/2-.2,(q[2]+q[3])/2); OB.append(o); solid(q[0],q[1],-.3,hh,q[2],q[3])
for i, q in enumerate(((-35.8,-35.0,9,26.6,2.6),(-35.8,-35.0,34.2,47,2.4),(-34.8,-23,44.8,45.6,2.2),(33.6,34.4,34,46,2.6),(33.6,34.4,12,26,2.4),(-9.6,-2.4,8.6,9.4,2.0),(-9,-3,57,57.8,2.0),(24.8,33,8.8,9.6,2.4),(-22,-19.4,10.2,11,2.2))): lowwall(*q,sd=i)
# square: well, shade sails, stalls
turned([(1.5,0),(1.5,.9),(1.62,.95),(1.62,1.12),(1.18,1.12),(1.18,-1.2)],0,-.05,31,'limeD',26); turned([(1.2,0),(0,.01)],0,-.5,31,'water',20); [hewn((math.cos(a)*1.55,.42+j*.44,31+math.sin(a)*1.55),(.34,.40,.80),'limeD',int(a*10)+j,.07,1,.04,-a) for j in range(2) for a in [i*2*PI/12+j*.26 for i in range(12)]]; [bx(s*1.35-.11,s*1.35+.11,0,3.1,30.89,31.11,'woodY',.02) for s in (-1,1)]; rod((-1.6,2.95,31),(1.6,2.95,31),.09,'darkX',8); rod((0,2.95,31),(0,1.7,31),.02,'rope',5); turned([(0,0),(.17,0),(.22,.34),(.19,.34),(.15,.04)],0,1.35,31,'woodY',12); solid(-1.5,1.5,-.4,1.07,29.5,32.5)
sail([(-12.6,5.3,20.8),(5.0,5.9,17.6),(4.4,4.7,25.4),(-12.6,4.6,26.8)],'clothA',1.0,12,8,(0,6)); sail([(-23.4,5.4,34.8),(-20.6,7.6,36.2),(-21.2,4.7,27.0),(-25.8,4.3,27.2)],'clothB',.8,10,8,(0,1)); sail([(14.6,4.9,27.1),(22.8,4.9,27.1),(22,5.4,34.6),(12.8,5.4,34.6)],'clothC',.9,12,8,(0,3)); sail([(-12.4,7.6,37),(4.8,5.8,47.2),(-9.5,5.0,48.6),(-12.4,6.4,44)],'clothB',1.0,10,8,(0,4)) if False else None
for a, b in (((5.0,5.9,17.6),(4.8,0,17.7)),): pass
for x, z, w, c, yw, i in ((-7.6,24.2,3.6,'clothA',0,1),(4.6,24.4,3.4,'clothC',0,2),(-7.4,38.4,3.6,'clothB',1,3),(-1.6,40.8,3.4,'clothA',1,4),(5.6,38.2,3.4,'clothC',1,5),(9.0,30.4,3.0,'clothB',0,6)): stall(x,z,w,1.25,c,yw,i)
cloth_roof(Side('s',-21.6,-12.8,20.6,27.2),1.0,7.8,3.95,1.7,'clothB',.8); cloth_roof(Side('s',14.4,23,20.8,27.2),.8,7.8,4.1,1.5,'clothA',.8); cloth_roof(Side('n',-33.4,-23.6,34.6,43.4),.6,3.4,3.4,1.4,'clothC',.6); cloth_roof(Side('n',12.6,22.2,34.4,43.2),6.4,9.2,3.4,1.4,'clothA',.6); cloth_roof(Side('e',-20.4,-9.4,48.4,56.6),2.2,6.2,3.9,1.8,'clothC',.7)
for s, n_, u, y, h in ((Side('w',5,13.6,9.4,18),'rug1',7.0,2.4,3.0),(Side('e',-19,-10.6,10,18),'rug2',2.2,2.3,3.0),(Side('e',-19,-10.6,10,18),'rug4',5.0,2.3,3.0),(Side('n',25.4,32.6,33,41.6),'rug3',5.4,2.4,3.0),(Side('e',-20.4,-12.4,36,45),'rug1',3.4,2.4,3.0),(Side('e',-20.4,-12.4,36,45),'rug3',6.0,2.4,3.0)): panel(s,n_,u,y,h,.06,None,'pic'); w = h*SIGNS[n_][4]; s.rod((u-w/2-.2,y+h/2+.04,.09),(u+w/2+.2,y+h/2+.04,.09),.05,'darkX',7)
for s, n_, u in ((Side('s',-21.6,-12.8,20.6,27.2),'sPot',8.2),(Side('s',14.4,23,20.8,27.2),'sBread',.9),(Side('n',12.6,22.2,34.4,43.2),'sFish',6.6)): s.rod((u,4.35,0),(u,4.35,1.0),.04,'iron',6); q = s.p(u,0,.2); 
[panel(Side('e',-20.4,-9.4,48.4,56.6),'sPot',7.4,2.6,1.0,.05,None,'pic'), panel(Side('s',14.4,23,20.8,27.2),'sBread',7.4,2.2,1.0,.05,None,'pic') if False else None, panel(Side('n',12.6,22.2,34.4,43.2),'sFish',6.5 if False else 3.2-.0,2.4,.9,.05,None,'pic')]
# dove tower
DX, DZ = -29, 50.6; turned([(0,-.4),(3.0,-.4),(2.75,1.2),(2.3,5.5),(1.9,9.6),(1.95,10.0),(1.7,10.2),(1.5,11.6),(.9,12.8),(0,13.3)],DX,0,DZ,'mudW',30); [solid(DX-r*.88,DX+r*.88,a,b,DZ-r*.88,DZ+r*.88) for r, a, b in ((2.85,-.4,3),(2.4,3,6.4),(2.05,6.4,10.2),(1.3,10.2,12.6))]
for j in range(7):
    y = 2.6+j*1.02; r = 2.62-(y-1.2)*.103; n = 12
    for i in range(n): a = (i+j*.5)*2*PI/n; c, s_ = math.cos(a), math.sin(a); p = (DX+c*(r-.02),y,DZ+s_*(r-.02)); o = geo.turned([(0,.03),(.17,.03),(.2,0)],0,0,0,'black',10); o.transform(Matrix.Rotation(-PI/2,4,'Y')@Matrix.Scale(-1,4,(0,0,1)) if False else Matrix.Rotation(PI/2,4,'Y')); o.transform(Matrix.Rotation(-a,4,'Z')); o.location = g(*p); OB.append(o); j%2 == 0 and rod((DX+c*(r-.2),y-.3,DZ+s_*(r-.2)),(DX+c*(r+.5),y-.3,DZ+s_*(r+.5)),.045,'darkY',5)
# potter's oven, benches, ovens, stacked wood
turned([(1.25,-.1),(1.2,.7),(.95,1.4),(.45,1.9),(.32,2.4),(.42,2.5),(.24,2.5),(.2,2.0)],-7.4,0,50.6,'mudR',22); solid(-8.5,-6.3,0,1.9,49.5,51.7); quads([(-6.24+.0,.05,50.3),(-6.24,.05,50.9),(-6.3,.62,50.9),(-6.3,.62,50.3)],[(3,2,1,0)],'glow'); LAMPS.append((-5.6,.6,50.6,90))
for x0, x1, z0, z1 in ((-31,-26.4,19.1,19.7),(6,11.6,18.1,18.7),(26,26,0,0),(-12.3,-11.7,38,43),(24.7,25.3,36,40.6),(13.2,16.2,43.3,43.9)): x1 > x0 and bx(x0,x1,-.2,.55,z0,z1,'mud',.1,True,2)
for x, z, a in ((-10.4,19.6,.4),(23.8,28.0,1.9),(-22.6,45.6,.0)): [rod((x+math.cos(a)*-.8+math.sin(a)*i*.17,.12+j*.2,z-math.sin(a)*-.8+math.cos(a)*i*.17),(x+math.cos(a)*.8+math.sin(a)*i*.17,.12+j*.2,z-math.sin(a)*.8+math.cos(a)*i*.17),.09,'trunk',7) for j in range(4) for i in range(5-j)]; solid(x-.7,x+.8,0,.75,z-.5,z+.9)
# inside the open houses: rugs, benches, shelves, hanging lamps
for x, z, n_, w, h, tn in ((-27.4,14.6,'rug1',3.4,5.0,0),(9.3,13.8,'rug2',3.2,4.6,1),(-17.2,24,'rug3',3.0,4.4,1),(18.7,24,'rug4',2.8,4.2,1),(-28.4,39,'rug4',3.6,5.2,1),(17.4,38.8,'rug1',3.4,5.0,1),(-14.6,52.6,'rug3',3.2,4.8,1),(0,0,'rug1',0,0,0)):
    if w: a, b = (w/2,h/2) if not tn else (h/2,w/2); q = [(x-a,.062,z+b),(x+a,.062,z+b),(x+a,.062,z-b),(x-a,.062,z-b)]; pic(q if not tn else q[1:]+q[:1],n_)
def lantern(x, y, z, e=150): rod((x,y+2,z),(x,y+.5,z),.018,'iron',5); turned([(0,.52),(.05,.5),(.16,.36),(.20,.30),(.20,.02),(.12,-.06),(0,-.12)],x,y,z,'brass',8); turned([(.205,.28),(.205,.04)],x,y,z,'glow',8); LAMPS.append((x,y-.1,z,e))
[lantern(*q) for q in ((-27.4,3.2,14.6),(9.3,3.7,13.8),(-17.2,2.5,24),(18.7,2.7,24),(-28.4,3.6,39),(17.4,3.0,38.8),(-14.6,2.8,52.6))]
def shelf(s, u0, u1, ys=(.7,1.5,2.3), d=.7, m='woodX'): [s.bx(u0,u1,y-.07,y,-TW-d,-TW,m,.02,True) for y in ys]; [s.bx(u-.05,u+.05,0,ys[-1]+.3,-TW-d,-TW-d+.1,'woodY',.0) for u in (u0+.06,(u0+u1)/2,u1-.06)]
SV = [('shA',Side('n',-33,-22,10,19),2,9),('shB',Side('n',5,13.6,9.4,18),1.6,7),('shC',Side('w',-21.6,-12.8,20.6,27.2),1.2,5.4),('shD',Side('e',14.4,23,20.8,27.2),1.2,5.2),('shE',Side('s',-33.4,-23.6,34.6,43.4),1.6,8.2),('shF',Side('e',12.6,22.2,34.4,43.2),1.4,7.4),('shG',Side('w',-20.4,-9.4,48.4,56.6),1.2,7.0)]
for n_, s, a, b in SV:
    shelf(s,a,b)
    for y in (.7,1.5,2.3): p, q = s.p(a+.1,0,-TW-.62), s.p(b-.1,0,-TW-.08); surf(n_+str(y),y,*sorted((p[0],q[0])),*sorted((p[2],q[2])),.72 if y < 2.2 else 1.6)
[bx(*q,'mud',.08,True,2) for q in ((-32.5,-31.4,.0,.6,12,17),(12.0,13.1,0,.6,11,16.4),(-20.9,-14,0,.9,21.2,22),(15.2,19.6,0,.95,21.4,22.1),(-29.8,-25.8,0,.6,35.2,36.1) if False else (-32.9,-31.9,0,.6,36.4,41.4),(13.1,14.1,0,.6,40,42.6),(-13,-10,0,.8,55.2,56.1))]
[surf(n,y_,*q,h=h_) for n, y_, q, h_ in (('houseA',.04,(-31.2,-22.8,11.2,18.2),4.6),('houseB',.04,(5.7,11.8,10.6,17.2),5),('shopC',.04,(-20.4,-13.4,22.3,26.6),3.6),('shopD',.04,(15.1,21.8,22.4,26.6),3.6),('houseE',.04,(-31.6,-24.4,35.4,42.2),4.8),('houseF',.04,(14.4,21.0,35.2,42.4),4.2),('houseG',.04,(-19.0,-10.2,49.2,54.8),4),('yardC',0,(17.8,30.8,47,56),2.8),('roofA',5.6,(-32.4,-22.6,10.6,18.4),9),('roofB',6.2,(5.6,13,10,17.4),9),('roofC',4.4,(-32.8,-26.4,22.2,26.8),9),('roofD',4.6,(26.6,32,14.6,25),9),('roofE',6.0,(-32.8,-24.2,35.2,42.8),9),('roofF',5.4,(13.2,21.4,35,42.6),9),('roofG',5.2,(-19.8,-10,49,56),9),('roofH',6.4,(5.2,12.6,47.6,55.8),9),('benchA',.6,(-32.4,-31.5,12.2,16.8),2),('counterC',.9,(-20.8,-14.2,21.25,21.95),2),('counterD',.95,(15.4,19.4,21.45,22.05),2))]
for i, q in enumerate(((-34,-13,27.8,33.6),(-11.6,-3,26,36.6),(3,12,26.4,29),(3,12,32,37),(13,33,28,33.4),(-10,-3,10,21),(-1.6,4.4,9.6,22.6),(-11.4,-3,42,47.6),(-1,3.8,42.6,56),(24,33,42.4,45.4),(14,24.8,17.8,20.2),(-23.4,-21.2,34.4,47),(13.8,16.4,44.4,56))): surfg('market%d'%i,*q)
for i, (x, z, w) in enumerate(((-7.6,24.2,3.6),(4.6,24.4,3.4),(-7.4,38.4,3.6),(-1.6,40.8,3.4),(5.6,38.2,3.4),(9.0,30.4,3.0))): s = -1 if z > 35 else 1; surf('stall%d'%i,1.05,x-w/2+.1,x+w/2-.1,*sorted((z+s*.05,z+s*.58)),1.5)

for zc, c in FLAG: both([(41.3+j*.225,19.3-abs(math.sin(j*.9))*.08-(0 if q else 1.5),zc+math.sin(j*1.1)*.22) for j in range(12) for q in (0,1)],[(2*j,2*j+2,2*j+3,2*j+1) for j in range(11)],('clothR','clothB')[c])
