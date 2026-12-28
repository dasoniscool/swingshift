# ── the ground itself: a net of squares, cut smoothly along the edges of paths, sand, snow and grass; then everything is handed on
def d_e(n, r=1.): return lambda x, z: d_rect(x,z,*EXH[n],3.)+wob(x,z,.25,1.0,30)
def d_(n): return lambda x, z: d_rect(x,z,*EXH[n],1.0)
REG = [('cobble',d_plaza),('pave',d_path),('cobble',lambda x, z: np.maximum(d_green(x,z), d_rect(x,z,53,92,-29,9))),
    ('mudB',lambda x, z: shore(x,z)-.35-.5*(noise3(x*.5,0*x,z*.5,3))),
    ('sandZ',lambda x, z: np.minimum(d_ell(x,z,-11,28,6.2,6.2)+wob(x,z,.3,1.2), d_ell(x,z,-62,-47,15,10.5)+wob(x,z,.22,3.6,5))),
    ('dirt',lambda x, z: np.minimum.reduce([d_ell(x,z,-84,-55,10,7)+wob(x,z,.2,4,6), d_ell(x,z,-40,-58,8,7)+wob(x,z,.2,4,7), d_ell(x,z,-9,-52,11,3.4)+wob(x,z,.2,3,8), d_ell(x,z,-76,-6,12,6)+wob(x,z,.2,4,9), d_ell(x,z,-75,48,16,4.6)+wob(x,z,.2,3,10), d_ell(x,z,-68,30,14,5)+wob(x,z,.2,4,11), d_ell(x,z,68,61,6.6,9.4)+wob(x,z,.2,1,12), d_ell(x,z,18,20,8,5)+wob(x,z,.2,3,13), d_ell(x,z,-11,43.6,5.4,4.8)+wob(x,z,.3,1,14)])),
    ('dry',d_('sav')),('dry',d_('lion')),('snow',d_('pol')),('redS',d_('out')),('soil',lambda x, z: d_rect(x,z,53,92,-29,9)),('moss',d_('wood')),('grassF',lambda x, z: np.maximum(np.maximum(-(np.abs(x)-95.4),-(np.abs(z)-79.4)) if False else -np.maximum(np.abs(x)-95.4,np.abs(z)-79.4), -99.)),('grass',None)]
CURBS = 3 # the first regions get a kerb stone
def carpet(xs, zs, H, hole):
    nx, nz = len(xs), len(zs); XX, ZZ = np.repeat(xs,nz).reshape(nx,nz), np.tile(zs,nx).reshape(nx,nz); gx, gz = np.gradient(H, xs, zs); S = [f(XX,ZZ) if f else np.full((nx,nz),-1.) for _, f in REG]; ms = list(dict.fromkeys(n for n, _ in REG)); 
    cx, cz = (XX[:-1,:-1]+XX[1:,1:])/2, (ZZ[:-1,:-1]+ZZ[1:,1:])/2; todo = ~hole(cx,cz); full = np.full(todo.shape,-1); cor = lambda s: np.stack([s[:-1,:-1],s[:-1,1:],s[1:,1:],s[1:,:-1]]); mixed = np.zeros_like(todo)
    for r in range(len(REG)): c = cor(S[r]) < 0; al = c.all(0)&todo; full[al] = r; todo &= ~al; mx = c.any(0)&todo; mixed |= mx; todo &= ~mx
    V = {}; P, N, F, MI = [], [], [], []; rib = []
    def vert(q, w=0): # w = the block of a path: the light of paths is kept in pieces, not in one net across the whole zoo
        k = (round(q[0]*500),round(q[2]*500),w); i = V.get(k)
        if i is None: i = V[k] = len(P); P.append((q[0],-q[2],q[1])); N.append((-q[3],q[4],1.))
        return i
    def node(i, k): return np.array([xs[i],H[i,k],zs[k],gx[i,k],gz[i,k],*[s[i,k] for s in S]])
    blk = lambda i, k, r: 1+(i//25)*100+k//25 if REG[r][0] == 'pave' else 0
    for i, k in np.argwhere(full >= 0): F.append([vert((xs[a],H[a,b],zs[b],gx[a,b],gz[a,b]),blk(i,k,full[i,k])) for a, b in ((i,k),(i,k+1),(i+1,k+1),(i+1,k))]); MI.append(ms.index(REG[full[i,k]][0]))
    for i, k in np.argwhere(mixed):
        L = [[node(i,k),node(i,k+1),node(i+1,k+1),node(i+1,k)]]
        for r in range(len(REG)):
            nxt = []
            for q in L:
                a_, b_, cut = [], [], []
                for u, v in zip(q, q[1:]+q[:1]):
                    su, sv = u[5+r], v[5+r]; (a_ if su < 0 else b_).append(u)
                    if (su < 0) != (sv < 0): w = u+(v-u)*(su/(su-sv)); w[5+r] = 0.; a_.append(w); w2 = w.copy(); w2[5+r] = 1e-9; b_.append(w2); cut.append(w)
                if len(a_) > 2: F.append([vert(w,blk(i,k,r)) for w in a_]); MI.append(ms.index(REG[r][0])); F[-1] = list(dict.fromkeys(F[-1])); (len(F[-1]) < 3) and (F.pop(), MI.pop())
                if len(b_) > 2: nxt.append(b_)
                if len(cut) == 2 and r < CURBS and all(min(c[5+j] for j in range(CURBS)) > -.02 for c in cut) and len(a_) > 2: m = sum(a_)/len(a_); rib.append((cut[0],cut[1],m))
            L = nxt
            if not L: break
    N = np.array(N); N /= np.linalg.norm(N,axis=1,keepdims=True); lv = np.array([j for f in F for j in f]); o = Geo(P,(lv,np.array([len(f) for f in F])),ms,MI,N[lv]); OB.append(o)
    vs, fs = [], []
    for a, b, m in rib: # kerb stones, a flat band with two sides
        a, b, m = a[:3], b[:3], m[:3]; d = b-a; l = math.hypot(d[0],d[2]); 
        if l < .02: continue
        n = np.array((-d[2]/l,0,d[0]/l)); n = n if n@(m-a) > 0 else -n; (a, b) = (a, b) if np.cross(b-a,n)[1] > 0 else (b, a); up = np.array((0,.075,0)); w = n*.17; k = len(vs); vs += [a-w-up,b-w-up,b-w+up,a-w+up,b+w*.3+up,a+w*.3+up,b+w*.3-up,a+w*.3-up]; fs += [(k+3,k+2,k+4,k+5),(k,k+1,k+2,k+3),(k+5,k+4,k+6,k+7)]
    co = np.array([(x,-z,y) for x, y, z in vs]); fs = np.array(fs); q = co[fs]; nn = np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]); mid = co.reshape(-1,8,3).mean(1).repeat(3,0); wr_ = ((q.mean(1)-mid+np.array((0,0,1e-4)))*nn).sum(1) < 0; fs[wr_] = fs[wr_][:,::-1]; OB.append(Geo(co,[tuple(f) for f in fs.tolist()],'curb')); print('ground', len(F), 'faces,', len(rib), 'kerbs')
B_, BZ, s1 = 100.8, 84.0, .8; xs = np.linspace(-B_,B_,round(2*B_/s1)+1); zs = np.linspace(-BZ,BZ,round(2*BZ/s1)+1); HG = ground(np.repeat(xs,len(zs)),np.tile(zs,len(xs))).reshape(len(xs),len(zs))
q_ = np.pad(HG,1,mode='edge'); HG = (q_[1:-1,1:-1]*4+q_[:-2,1:-1]+q_[2:,1:-1]+q_[1:-1,:-2]+q_[1:-1,2:])/8
E1 = 5 # the rim follows the coarser net outside
for arr in (HG[0], HG[-1], HG[:,0], HG[:,-1]): n = len(arr); arr[:] = np.interp(np.arange(n), np.arange(0,n,E1), arr[::E1].copy())
carpet(xs, zs, HG, lambda x, z: d_pad(x,z) < -.9)
s_ = open(HERE+'/desert_ends.py', encoding='utf8').read(); exec(compile(s_[s_.index('def sheet('):s_.index('B_, BZ, s1')], 'desert_ends.py', 'exec'))
x2 = np.arange(-B_-160,B_+160.1,4.0); z2 = np.arange(-BZ-160,BZ+160.1,4.0); H2 = ground(np.repeat(x2,len(z2)),np.tile(z2,len(x2))).reshape(len(x2),len(z2)); i0 = int(round(160/4)); H2[i0:-i0,i0:-i0] = HG[::5,::5]; sheet(x2, z2, H2, lambda x, z: (np.abs(x) < B_)&(np.abs(z) < BZ), 'grassF')
HG2 = np.round(HG*200).astype('i2'); EXTRA = dict(n=[len(xs),len(zs)], o=[-B_,-BZ], h=s1, q=.005); blob = b''; FM = []
for f in FIELDS: a = f['d']; FM.append(dict(o=[round(v,4) for v in f['o']], h=round(f['h'],5), n=f['n'], b=f['band'], at=len(blob))); blob += np.diff(a.astype('i2'),axis=2,prepend=0).astype('i1').tobytes()
g2 = np.diff(HG2.astype('i4'),axis=1,prepend=0).astype('i2'); EXTRA['at'] = len(blob); blob += np.stack([g2.view('u1')[...,0::2],g2.view('u1')[...,1::2]]).tobytes(); os.makedirs(HERE+'/../../public/zoo',exist_ok=True); open(HERE+'/../../public/zoo/ground.bin','wb').write(zlib.compress(blob,9)); print('PACK ground', len(blob)//1024, 'KB raw', os.path.getsize(HERE+'/../../public/zoo/ground.bin')//1024, 'KB', len(FIELDS), 'fields')
np.savez(HERE+'/zoo_fields.npz', hg=HG, o=[-B_,-BZ], h=s1, **{'d%d'%i: f['d'] for i, f in enumerate(FIELDS)})
for q in ((-X-.8,-X,-3,60,-Z-2,Z+2),(X,X+.8,-3,60,-Z-2,Z+2),(-X-2,X+2,-3,60,-Z-.8,-Z),(-X-2,X+2,-3,60,Z,Z+.8)): SOL.append(dict(b=list(map(float,q)), inv=1))
SPAWN = dict(seek=[[-3.4,0,66],[3.4,0,66],[-5.6,0,64],[5.6,0,64]], hide=[[0,0,40],[-27,0,-30],[9,0,-49.5],[49,0,-10],[49,0,28],[-55,0,-6],[-48,0,30],[-70,0,15.5],[70,0,12.6],[70,0,-32.6],[-60,0,-18.2],[30,0,-42],[52,0,47],[24,0,55]])
for k in SPAWN:
    for q in SPAWN[k]: q[1] = max(q[1], round(gy(q[0],q[2]),2))
import json as js_
for m_ in (js_.load(open(HERE+'/zoo_moved.json')) if os.path.exists(HERE+'/zoo_moved.json') else []): # nudged to where there is room (tools/zoofixed.mjs write)
    for f in FIX:
        if f[0] == m_[0] and abs(f[1]-m_[1]) < .012 and abs(f[3]-m_[2]) < .012: f[1:5] = m_[3:7]
finish('zoo',[X,Z,20],SPAWN,low=dict(grassF=.05,grass=.42,dry=.42,snow=.5,moss=.45,redS=.45,rock=.5,rockG=.5,rockO=.4,rockM=.5,ice=.5,mudB=.4,ruin=.7,soil=.6),extra=dict(strips=STR,step=[2.6,2.1,2.6],lobby=dict(at=[2,8,6],sway=14,look=[-28,3,-34]),eye=[-6,6,30],eyeIn=[70,4,-46],yaw=0.,tall=30,haze=.0036,green=1,lawnY=0,ground=EXTRA,fields=FM,hues=[[.14,.33,.05],[.21,.41,.06],[.07,.21,.08],[.86,.40,.52],[.52,.44,.13]]))
