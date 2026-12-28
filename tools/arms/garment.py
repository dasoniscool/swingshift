# Clothes with folds of their own: a sleeve or trouser leg is cut longer and wider than the limb inside it, and buckles until every thread has its length again. Our own small cloth solver, only for tubes.
import bpy, math, numpy as np
def rows(secs, k): # secs: [(centre, (rx, ry), ax, ay)] -> k+1 even rows, smooth through the given ones
    C = np.array([s[0] for s in secs],float); R = np.array([s[1] for s in secs],float); X = np.array([s[2] for s in secs],float); Y = np.array([s[3] for s in secs],float); d = np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; t = np.linspace(0,d[-1],k+1)
    def sp(V):
        g = np.gradient(V,d,axis=0); i = np.clip(np.searchsorted(d,t,'right')-1,0,len(d)-2); h = (d[i+1]-d[i])[:,None]; u = ((t-d[i])[:,None])/h; return V[i]*(1+2*u)*(1-u)**2+g[i]*h*u*(1-u)**2+V[i+1]*u*u*(3-2*u)+g[i+1]*h*u*u*(u-1)
    return sp(C), sp(X), sp(Y), sp(R), t
def length(secs): C = np.array([s[0] for s in secs],float); return np.linalg.norm(np.diff(C,axis=0),axis=1).sum()
def soft(a, s): # blur a closed grid of noise
    for _ in range(s): a = .5*a+.125*(np.roll(a,1,1)+np.roll(a,-1,1)+np.r_[a[:1],a[:-1]]+np.r_[a[1:],a[-1:]])
    return a
def solve(P, base, la, lg, body, keep, its, bend, grav, rng, step): # P [m,n,3]; la, lg: how much longer and wider the cloth is, per row; body(P) pushes out of the limb; keep: rows that are sewn down
    m, n = P.shape[:2]; dist = lambda A, B: np.linalg.norm(A-B,axis=-1); V = np.zeros_like(P); r = lambda a: np.roll(a,-1,1); la = la[:,None]; lg = lg[:,None]
    ax = dist(base[1:],base[:-1])*(1+(la[1:]+la[:-1])/2); gi = dist(r(base),base)*(1+lg); d1 = np.sqrt(ax**2+((gi[1:]+gi[:-1])/2)**2); ax2 = dist(base[2:],base[:-2])*(1+la[1:-1]); g2 = dist(np.roll(base,-2,1),base)*(1+lg); W = (1-keep)[:,None]; J = np.arange(n)
    def pair(ia, ja, ib, jb, L, k, only=False):
        A, B = P[ia,ja], P[ib,jb]; wa, wb = W[ia,0][...,None] if W[ia].ndim == 2 else W[ia,0], None; d = B-A; l = np.maximum(np.linalg.norm(d,axis=-1),1e-9); wa, wb = W[ia,0], W[ib,0]; e = l-L; e = np.minimum(e,0) if only else e; q = (d*(e/l/np.maximum(wa+wb,1e-6)*k)[...,None]); P[ia,ja] = A+q*wa[...,None]; P[ib,jb] = B-q*wb[...,None]
    I = np.arange(m); G = lambda i, j: np.meshgrid(i,j,indexing='ij'); B_ = []
    for o in (0,1): i, j = G(I[:-1][o::2],J); B_.append((i,j,i+1,j,ax[i,j],1.,False)); i, j = G(I,J[o::2]); B_.append((i,j,i,(j+1)%n,gi[i,j],1.,False))
    for o in (0,1):
        for s in (1,-1): i, j = G(I[:-1][o::2],J); B_.append((i,j,i+1,(j+s)%n,d1[i,j],.35,False))
    for o in (0,1,2,3): i, j = G(I[:-2][o::4],J); len(i) and B_.append((i,j,i+2,j,ax2[i,j],bend,True)); i, j = G(I,J[o::4]); B_.append((i,j,i,(j+2)%n,g2[i,j],bend,True))
    for it in range(its):
        old = P.copy(); P += V*.92*W[...,None]+np.array(grav)*step*step*W[...,None]
        for b in B_: pair(*b)
        P[:] = P+(body(P)-P)*W[...,None]; V = P-old; vl = np.linalg.norm(V,axis=-1,keepdims=True); V *= np.minimum(1,step*.35/np.maximum(vl,1e-9))
    return P
def drape(name, secs, step=.006, long=.12, wide=.05, inner=.90, pin=(.02,.02), gather=(), bend=.25, seed=0, grav=(0,0,-1.2), outer=1.30, its=(150,70), slip=.012):
    # gather: [(place 0..1, reach, extra length)], where the cloth bunches up: behind a knee, above a boot
    rng = np.random.default_rng(seed); L = length(secs); P = None
    for lev, h in enumerate((step*2,step)):
        k = int(L/h/2)*2; C, X, Y, R, t = rows(secs,k); girth = 2*math.pi*R.mean(); n = int(girth/h/4)*4; a = np.linspace(0,2*math.pi,n,False); base = C[:,None]+X[:,None]*(np.cos(a)[None,:,None]*R[:,None,:1])+Y[:,None]*(np.sin(a)[None,:,None]*R[:,None,1:]); u = t/t[-1]; la = np.full(k+1,long,float); lg = np.full(k+1,wide,float)
        for p, r, q in gather: g = np.exp(-((u-p)/r)**2); la += g*q; lg += g*q*.35
        ends = np.minimum(np.clip(u/max(pin[0],1e-3)/2.5,0,1) if pin[0] else 1,np.clip((1-u)/max(pin[1],1e-3)/2.5,0,1) if pin[1] else 1); lg *= ends; keep = np.maximum((u <= pin[0])*1. if pin[0] else 0*u,(u >= 1-pin[1])*1. if pin[1] else 0*u); ws = np.gradient(C,axis=0); ws /= np.linalg.norm(ws,axis=1,keepdims=True); d = np.r_[0,np.cumsum(np.linalg.norm(np.diff(C,axis=0),axis=1))]; T0 = ws.mean(0); T0 /= np.linalg.norm(T0); s0 = (C-C[0])@T0
        sb = (base-C[0])@T0
        def body(P, sb=sb, C=C, X=X, Y=Y, R=R, s0=s0):
            s = (P-C[0])@T0; e = s-sb; P = P-T0*(e-np.clip(e,-slip,slip))[...,None]; s = (P-C[0])@T0; f = lambda A: np.stack([np.interp(s,s0,A[:,i]) for i in range(A.shape[1])],-1); c, x, y, r = f(C), f(X), f(Y), f(R); q = P-c; a = (q*x).sum(-1); b = (q*y).sum(-1); z = q-x*a[...,None]-y*b[...,None]; e = np.sqrt((a/r[...,0])**2+(b/r[...,1])**2); k = np.clip(e,inner,outer)/np.maximum(e,1e-6); return c+x*(a*k)[...,None]+y*(b*k)[...,None]+z
        if P is None: nz = soft(rng.standard_normal((k+1,n)),6); nz /= nz.std(); N = base-C[:,None]; N /= np.linalg.norm(N,axis=-1,keepdims=True); P = base+N*(nz*.0016)[...,None]*(1-keep)[:,None,None]
        else: # finer cloth over the same folds
            m0, n0 = P.shape[:2]; fi = np.linspace(0,m0-1,k+1); fj = np.linspace(0,n0,n,False); i = np.clip(fi.astype(int),0,m0-2); j = fj.astype(int); fu = (fi-i)[:,None,None]; fv = (fj-j)[None,:,None]; j1 = (j+1)%n0; P = (P[i][:,j]*(1-fu)+P[i+1][:,j]*fu)*(1-fv)+(P[i][:,j1]*(1-fu)+P[i+1][:,j1]*fu)*fv; N = P-C[:,None]; N /= np.maximum(np.linalg.norm(N,axis=-1,keepdims=True),1e-9); P = P+N*(soft(rng.standard_normal((k+1,n)),2)*.0007)[...,None]*(1-keep)[:,None,None]; P[keep > 0] = base[keep > 0]
        P = solve(P,base,la,lg,body,keep,its[lev],bend,grav,rng,.02)
    m, n = P.shape[:2]; i = np.arange(m*n).reshape(m,n); j = np.roll(i,-1,1); F = np.stack([i[:-1],j[:-1],j[1:],i[1:]],-1).reshape(-1,4); me = bpy.data.meshes.new(name); me.from_pydata(P.reshape(-1,3).tolist(),[],F.tolist()); me.update(); c = P.reshape(-1,3); nr = np.array(me.vertices[n*(m//2)].normal); me.polygons.foreach_set('use_smooth',[True]*len(F)); o = bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o)
    if nr@(P[m//2,0]-P[m//2].mean(0)) < 0: me.flip_normals()
    return o
