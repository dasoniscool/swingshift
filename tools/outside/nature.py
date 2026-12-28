# The wild half of Snowline: firs made of real boughs, rock broken along its layers, snow with a shape of its own, mountains. Everything our own, worked out with noise.
import math, random, numpy as np; import world; from world import *; from geo import Geo
def lat(seed): return np.random.default_rng(seed).random(4096), np.random.default_rng(seed+99).permutation(4096)
_L = {}
def n3(x, y, z, seed=0): # smooth noise 0..1 at points
    r, p = _L.setdefault(seed, lat(seed)); i, j, k = (np.floor(v).astype(int) for v in (x,y,z)); a, b, c = x-i, y-j, z-k; a, b, c = (v*v*v*(v*(v*6-15)+10) for v in (a,b,c)); h = lambda u, v, w: r[(p[(p[(i+u)&4095]+j+v)&4095]+k+w)&4095]; o = 0
    for u in (0,1):
        for v in (0,1):
            for w in (0,1): o = o+h(u,v,w)*(a if u else 1-a)*(b if v else 1-b)*(c if w else 1-c)
    return o
def fbm(x, y, z, seed=0, oct=5, gain=.5, ridge=False):
    s = t = 0; a = 1.
    for o in range(oct):
        n = n3(x*2**o+o*17.3, y*2**o+o*5.1, z*2**o-o*9.7, seed+o); n = (1-abs(n*2-1)*1.0)**2 if ridge else n; s = s+n*a; t += a; a *= gain
    return s/t
def blocks(x, y, z, seed): # which broken block a point belongs to: its number 0..1, how near its edge is
    r, p = _L.setdefault(seed, lat(seed)); i, j, k = (np.floor(v).astype(int) for v in (x,y,z)); d1 = np.full(x.shape,9.); d2 = d1.copy(); w = np.zeros(x.shape)
    for u in (-1,0,1):
        for v in (-1,0,1):
            for q in (-1,0,1):
                h = p[(p[(p[(i+u)&4095]+j+v)&4095]+k+q)&4095]; d = np.maximum(np.maximum(abs(i+u+r[h]-x), abs(j+v+r[(h+7)&4095]-y)), abs(k+q+r[(h+19)&4095]-z)); c = d < d1; d2 = np.where(c,d1,np.minimum(d2,d)); d1 = np.where(c,d,d1); w = np.where(c,r[(h+31)&4095],w)
    return w, d2-d1
def sheet(P, m, keep=None, wrap=False, flat_=0., uv=None): # points [rows, columns, 3] in game axes -> a smooth surface; faces look to (columns x rows); keep = which squares stay
    R, K = P.shape[:2]; C = np.stack([P[...,0],-P[...,2],P[...,1]],-1).reshape(-1,3); a = np.arange(R*K).reshape(R,K); b = np.roll(a,-1,1) if wrap else a[:,1:]; a_ = a if wrap else a[:,:-1]; F = np.stack([a_[:-1],b[:-1],b[1:],a_[1:]],-1); F = (F[keep] if keep is not None else F.reshape(-1,4)).reshape(-1,4)
    if not len(F): return
    d = np.linalg.norm(C[F[:,0]]-C[F[:,2]],axis=1) > np.linalg.norm(C[F[:,1]]-C[F[:,3]],axis=1); T_ = np.concatenate([np.where(d[:,None],F[:,[0,1,3]],F[:,[0,1,2]]), np.where(d[:,None],F[:,[1,2,3]],F[:,[0,2,3]])]); n = np.cross(C[T_[:,1]]-C[T_[:,0]], C[T_[:,2]]-C[T_[:,0]]); ok = np.linalg.norm(n,axis=1) > 1e-7; T_, n = T_[ok], n[ok]; N = np.zeros_like(C); [np.add.at(N, T_[:,k], n) for k in range(3)]; N /= np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); fn = n/np.linalg.norm(n,axis=1,keepdims=True); no = N[T_]*(1-flat_)+fn[:,None]*flat_; no /= np.maximum(np.linalg.norm(no,axis=2,keepdims=True),1e-9)
    us, ix = np.unique(T_, return_inverse=True); o = Geo(C[us], (ix.ravel().astype('i4'), np.full(len(T_),3,'i4')), m, None, no.reshape(-1,3)); OB.append(o); return o
# ── snow lying on something: thick in the middle, round at the edge, never quite even
def cap(size, m, place, seed=0): # size in its own axes (x, y up, z); place: (n,3) points -> game points
    sx, sy, sz = size; cell = lambda s: int(min(64, max(3, math.ceil(s/min(.42,max(.09,min(sx,sz)/6)))))); nx, nz = cell(sx), cell(sz); ease = lambda n: np.sign(np.linspace(-1,1,n+1))*(1-(1-abs(np.linspace(-1,1,n+1)))**1.25); u, w = np.meshgrid(ease(nx)*sx/2, ease(nz)*sz/2); e = min(sy*1.5, min(sx,sz)*.46); d = np.minimum(sx/2-abs(u), sz/2-abs(w)); q = place(np.stack([u.ravel(),u.ravel()*0,w.ravel()],1)).reshape(*u.shape,3); a = fbm(q[...,0]*.55,q[...,1]*.5,q[...,2]*.55,41,3); b = fbm(q[...,0]*2.3,q[...,1]*2.,q[...,2]*2.3,45,2)
    r = np.clip(d/e,0,1); y = -sy/2+sy*np.sqrt(1-(1-r)**2)*(.72+.62*a+.16*(b-.5)); out = (d < 1e-6)*(b-.55)*min(sy,.35)*.9; u = u+np.sign(u)*out*(abs(abs(u)-sx/2) < 1e-6); w = w+np.sign(w)*out*(abs(abs(w)-sz/2) < 1e-6)
    p = place(np.stack([u.ravel(),y.ravel(),w.ravel()],1)).reshape(*u.shape,3); return sheet(p[::-1], m)
def snowbox(x0, x1, y0, y1, z0, z1, m): c = np.array([(x0+x1)/2,(y0+y1)/2,(z0+z1)/2]); return cap((x1-x0,y1-y0,z1-z0), m, lambda p: p+c)
def snowslab(p, s, r, m): R = np.array(Matrix.Rotation(r[0],3,'X')@Matrix.Rotation(r[1],3,'Y')@Matrix.Rotation(r[2],3,'Z')); return cap(s, m, lambda q: q@R.T+np.array(p))
# ── rock: a rounded block whose sides are broken into layers and blocks. Stays inside the box that stops you
def crag(x0, x1, z0, z1, y0, y1, seed=1, m='rock', out=(66.4,46.4), st=.52):
    W, D, H = x1-x0, z1-z0, y1-y0; low = H < 6.2; r = min(1.5, W*.3, D*.3); L = []
    for (cx, cz, a0) in ((x1-r,z1-r,0),(x1-r,z0+r,1),(x0+r,z0+r,2),(x0+r,z1-r,3)): L += [(cx+r*math.cos(t), cz+r*math.sin(t), math.cos(t), math.sin(t)) for t in [PI/2-a0*PI/2-i*PI/8 for i in range(5)]] # clockwise from above, starting in the south
    P = []
    for a, b in zip(L, L[1:]+L[:1]): d = math.hypot(b[0]-a[0],b[1]-a[1]); n = max(1, round(d/st)); P += [tuple(a[k]+(b[k]-a[k])*i/n for k in range(4)) for i in range(n)]
    P = np.array(P); rows = max(5, round(H/.46)); v = np.linspace(0,1,rows+1)[:,None]; X = np.repeat(P[None,:,0],rows+1,0); Z = np.repeat(P[None,:,1],rows+1,0); NX, NZ = P[None,:,2], P[None,:,3]; Y = y0+H*v+0*X; s = seed*13.7
    dip = X*.10+Z*.06+(fbm(X*.12+s,Y*.12,Z*.12,3,2)-.5)*2.2; yl = Y+dip; big = fbm(X*.16+s,Y*.10,Z*.16,11,3); led = yl/1.55+fbm(X*.3,Y*.2,Z*.3+s,14,2)*.8; f = led-np.floor(led); step = (np.floor(led)+np.clip((f-.72)/.28,0,1))*1.55; b1, e1 = blocks(X*.42+s,yl*.55,Z*.42,21); b2, e2 = blocks(X*1.05+s,yl*1.25,Z*1.05,27); fine = fbm(X*1.5+s,Y*1.7,Z*1.5,31,3)
    lean = (step-y0-dip)*(.10 if low else .19); o = .10+np.clip(lean,0,9)+big*(.5 if low else 1.25)+b1*(.35 if low else .85)+b2*.26+fine*.24+np.exp(-(e1/.07)**2)*.35; o = np.clip(o*np.clip(v*3+.55,0,1),.02,(.9 if low else 2.75)); top = fbm(X*.2+s,Y*0,Z*.2,37,3); Y = Y+(v**3)*(top-.62)*(.3 if low else 2.6)+(fine-.5)*.22*(v > 0); Y[0] = y0-.05
    PX, PZ = X-NX*o, Z-NZ*o; ring = [np.stack([PX,Y,PZ],-1)]; cx, cz = (x0+x1)/2, (z0+z1)/2; T_ = ring[0][-1]
    for k in (.86,.62,.34,.02): # the top closes with rounded shoulders
        q = T_.copy(); q[:,0] = cx+(T_[:,0]-cx)*k; q[:,2] = cz+(T_[:,2]-cz)*k; t = fbm(q[:,0]*.22+s,q[:,0]*0,q[:,2]*.22,37,3); q[:,1] = T_[:,1]*k**2+(y1+(t-.5)*(.2 if low else 1.5))*(1-k**2)+(.0 if low else .35)*(1-k); ring.append(q[None])
    A = np.concatenate(ring); hid = lambda c: ((abs(c[...,0]) > out[0]) | (abs(c[...,2]) > out[1])); h = hid(A); n_ = np.roll(h,-1,1); keep = ~(h[:-1] & h[1:] & n_[:-1] & n_[1:]); sheet(A, m, keep, True, .38)
def heap(x, z, r, h, seed, w=.62): # what the plough left behind: broken lumps under fresh snow
    n = 84; t = np.linspace(0,1,30)[:,None]; a = np.linspace(0,2*PI,n,False)[None]; k = 1+.20*(fbm(np.cos(a)*1.3+seed,a*0,np.sin(a)*1.3,57,3)-.5)*2; X, Z = x+np.cos(a)*r*t*k, z+np.sin(a)*r*w*t*k; b, e = blocks(X*1.25+seed,X*0+.5,Z*1.25,51); b2, e2 = blocks(X*3.1+seed,X*0+.5,Z*3.1,52); f = fbm(X*.9+seed,X*0,Z*.9,55,3); g_ = fbm(X*3.5+seed,X*0,Z*3.5,58,3)
    fall = np.clip(1-t**1.7,0,1); lum = b*.34*np.clip(e*2.2,0,1)**.7+b2*.10*np.clip(e2*2.2,0,1)**.7; Y = h*fall*(.50+.62*f)+h*.8*lum*np.clip(fall*1.6,0,1)*(.4+.6*fall)+(g_-.5)*.10*fall
    for _ in range(2): Y[1:-1] = .5*Y[1:-1]+.125*(Y[2:]+Y[:-2])+.125*(np.roll(Y,1,1)+np.roll(Y,-1,1))[1:-1]
    Y[0] = Y[1].mean(); Y -= .05; Y[-1] = -.09; sheet(np.stack([X,Y,Z],-1), 'snowT', None, True, .0)
# ── a fir: tiers of boughs, each a folded sheet with its picture (the picture is drawn in src/real.js)
def bough(o, d, L, w, dr, hue, ph, sw, mid=False, u=(0.,.5)): # from o outwards along d (flat), length L, half width w, dr = how far the tip hangs down
    d = np.array(d,float); s = np.array([-d[2],0,d[0]]); T_ = (0,.52,1.) if mid else (0,1.); pt = lambda t: np.array(o)+d*L*t+np.array([0,-dr*t*t*.9+.10*L*t*(1-t),0]); um = (u[0]+u[1])/2
    for t0, t1 in zip(T_, T_[1:]):
        a, b = pt(t0), pt(t1); f = np.array([0,-w*.42,0]); up = (np.array([0,1.,0])+d*(.25+.35*t1)); up /= np.linalg.norm(up)
        for sg in (-1,1):
            c = (a+s*w*sg+f, a, b, b+s*w*sg+f); uv = ((u[0] if sg < 0 else u[1],t0),(um,t0),(um,t1),(u[0] if sg < 0 else u[1],t1)); n = up+s*sg*.45; n /= np.linalg.norm(n); q = [0,1,2,3] if sg > 0 else [3,2,1,0]; world.LEAFU.append(([Vector(c[i]) for i in q],[Vector(n)]*4,hue,[(ph,sw*(t0 if i < 2 else t1)) for i in q],[uv[i] for i in q]))
def fir(x, z, h=9., y=0., seed=1, col=True):
    R = random.Random(seed); lean = (R.uniform(-.02,.02)*h, R.uniform(-.02,.02)*h); near = col; at = lambda t: (x+lean[0]*t*t, y+h*t, z+lean[1]*t*t); wire([(x,y-.2,z),at(.12),at(.5),at(.97)],[.030*h,.021*h,.012*h,.0012*h],'bark',10 if near else 6,3); col and solid(x-.3,x+.3,y,y+h*.5,z-.3,z+.3)
    n = int(h*(2.0 if near else 1.5)); full = R.uniform(.21,.27)
    for i in range(n):
        t = .10+.86*(i/(n-1))**.94; r = (1-t)**.82*h*full*1.22+.10; k = 9 if t < .55 else 7 if t < .8 else 6; k -= 0 if near else 1; a0 = i*2.4+R.random()
        for j in range(k):
            a = a0+j*2*PI/k+R.uniform(-.22,.22); q = r*R.uniform(.72,1.12)*(R.uniform(.5,.8) if R.random() < .12 else 1); dr = q*(.52-.75*t+R.uniform(-.08,.08)); o = at(t); bough((o[0],o[1]+R.uniform(-.1,.1),o[2]), (math.cos(a),0,math.sin(a)), q, q*R.uniform(.30,.38), dr, R.choice((0,0,1,2)), R.random(), .5, near and t < .7)
    for a in (0,PI/2): c, s, p, w, l = math.cos(a), math.sin(a), at(.90), .020*h, h*.17; world.LEAFU.append(([Vector((p[0]-c*w,p[1],p[2]-s*w)),Vector((p[0]+c*w,p[1],p[2]+s*w)),Vector((p[0]+c*w,p[1]+l,p[2]+s*w)),Vector((p[0]-c*w,p[1]+l,p[2]-s*w))],[Vector((0,1,0))]*4,1,[(.5,.4)]*4,[(0,0),(.5,0),(.5,1),(0,1)]))
def shrub(x, z, r=1., y=0., seed=1): # dwarf pine, half snowed in
    R = random.Random(seed); solid(x-r*.8,x+r*.8,y,y+r*1.25,z-r*.8,z+r*.8)
    for i in range(int(26*r)+12): a = R.uniform(0,2*PI); e = R.uniform(.05,1.)**.7; q = r*R.uniform(.85,1.25); d = (math.cos(a),0,math.sin(a)); bough((x+d[0]*r*.12,y+r*(.10+.5*e),z+d[2]*r*.12), d, q*(1.1-.45*e), q*.36, -q*(e*.85-.25), R.choice((0,1,2)), R.random(), .5, True)
def rough(rects, solids, X=57.7, Z=(-35.5,36.4), st=.55, hold=()): # the snow on the ground: soft lumps, drifts against walls, trodden thin where things stand; rects = where none lies
    xs = np.arange(-X, X+.01, 2*X/round(2*X/st)); zs = np.linspace(Z[0],Z[1],round((Z[1]-Z[0])/st)+1); gx, gz = np.meshgrid(xs,zs); inn = np.zeros(gx.shape,bool); near = np.full(gx.shape,9.)
    for a, b, c, d in rects: inn |= (gx > a) & (gx < b) & (gz > c) & (gz < d)
    for q in solids:
        if 'b' not in q: continue
        a, b, y0, y1, c, d = q['b']
        if y0 > .4 or y1 < .8 or b-a > 60 or d-c > 60: continue
        near = np.minimum(near, np.hypot(np.maximum(np.maximum(a-gx,gx-b),0), np.maximum(np.maximum(c-gz,gz-d),0)))
    a = fbm(gx*.16,gx*0,gz*.16,61,3); b = fbm(gx*.7,gx*0,gz*.7,65,3); wind = fbm(gx*.33+9,gx*0,gz*.33,68,2); y = .035+.12*np.clip(a-.35,0,1)+.05*b+(.12+.42*wind)*np.exp(-(near/.55)**1.3)+.24*np.exp(-((abs(gx)-18.75)/.5)**2)*np.clip(b*2.2-.7,0,1)*(gz > -23); edge = np.minimum(X-abs(gx), np.minimum(gz-Z[0],Z[1]-gz)); y += .55*np.exp(-(np.maximum(edge,0)/1.1)**1.5)*(.4+wind); y = np.where(inn,-.12,y); keep = ~(inn[:-1,:-1] & inn[1:,:-1] & inn[:-1,1:] & inn[1:,1:]); sheet(np.stack([gx,y,gz],-1)[::-1], 'snow', keep[::-1])
# ── the mountains round the valley: one sheet from the edge of the map to the far ridges
def range_(seed=5, X=66.2, Z=46.2, far=330, n=420, rows=66):
    a = np.linspace(0,2*PI,n,False)[None]; c, s = np.cos(a), np.sin(a); e = np.minimum(X/np.maximum(abs(c),1e-6), Z/np.maximum(abs(s),1e-6)); t = np.linspace(0,1,rows)[:,None]**1.35; r = e+(far-e)*t; x, z = c*r, s*r; d = r-e
    q = lambda f, k, o, rd=True: fbm(x*f+seed,x*0+seed*.3,z*f-seed,70+k,o,.52,rd); wx = (q(.012,3,3,False)-.5)*70; wz = (q(.012,5,3,False)-.5)*70; rid = fbm((x+wx)*.0095+seed,x*0,(z+wz)*.0095,80,6,.50,True); mass = fbm(x*.006+3,x*0,z*.006+seed,90,3); up = np.clip((d-14)/170,0,1); up = up*up*(3-2*up); h = 7.0+(fbm(x*.05,x*0,z*.05,93,4)-.5)*9*np.clip(d/18,0,1)+up*(18+150*np.clip(rid-.16,0,1)*(.45+.95*mass))
    val = np.exp(-((x-4)/(15+d*.11))**2)*(z < 0); h = h*(1-.80*val)-val*(13+10*np.clip(d/60,0,1)); road = np.exp(-((x)/(15+d*.05))**4)*(z > 0)*np.clip(1-d/110,0,1); h = h*(1-road)+road*(-.4+d*.06); h[-1] -= 60; P = np.stack([x,h,z],-1); sheet(P, 'farR', None, True, .25); return x, z, h, d
def woods(G, n=1500, seed=3): # the forest on the lower slopes: whole trees as pictures, two crossed sheets each
    x, z, h, d = G; R = np.random.default_rng(seed); k = 0
    for _ in range(n*12):
        i, j = R.integers(1,x.shape[0]-1), R.integers(0,x.shape[1]); f, u = R.random(2); j2 = (j+1)%x.shape[1]; p = lambda A: (A[i,j]*(1-f)+A[i+1,j]*f)*(1-u)+(A[i,j2]*(1-f)+A[i+1,j2]*f)*u; X, Y, Z, D = p(x), p(h), p(z), p(d)
        if D < 5 or D > 200 or Y > 62+R.normal(0,7) or fbm(np.array([X*.03]),np.array([0.]),np.array([Z*.03]),97,2)[0] < .43+R.random()*.12 or (abs(X) < 11 and Z > 0) or (abs(X-4) < 7 and Z < 0 and D < 60): continue
        sl = abs(h[i+1,j]-h[i,j])/max(1,abs(d[i+1,j]-d[i,j]))
        if sl > 1.05: continue
        H = R.uniform(7,13); w = H*.23; hu = int(R.integers(3,5)); a = R.random()*PI
        for b in (a,a+PI/2): c, s = math.cos(b)*w, math.sin(b)*w; world.LEAFU.append(([Vector((X-c,Y-.4,Z-s)),Vector((X+c,Y-.4,Z+s)),Vector((X+c,Y+H,Z+s)),Vector((X-c,Y+H,Z-s))],[Vector((-X*.004,.75,-Z*.004)).normalized()]*4,hu,[(float(R.random()),0)]*4,[(.5,0),(1,0),(1,1),(.5,1)]))
        k += 1
        if k >= n: break
    print('trees on the slopes', k)
