# ── the sand itself, and everything that is handed on
def sheet(xs, zs, H, hole=None, m='sand'): # a net of squares over the ground
    nx, nz = len(xs), len(zs); P = np.stack([np.repeat(xs,nz), -np.tile(zs,nx), H.ravel()],1); i, k = np.meshgrid(np.arange(nx-1),np.arange(nz-1),indexing='ij'); a = (i*nz+k).ravel(); F = np.stack([a,a+1,a+nz+1,a+nz],1); cx, cz = (xs[i]+xs[i+1]).ravel()/2, (zs[k]+zs[k+1]).ravel()/2; keep = np.ones(len(F),bool)
    if hole is not None: keep = ~hole(cx, cz)
    F = F[keep]; e = .5; xx, zz = np.repeat(xs,nz), np.tile(zs,nx); gx, gz = np.gradient(H, xs, zs); nn = np.stack([-gx.ravel(), gz.ravel(), np.ones(len(xx))],1); nn /= np.linalg.norm(nn,axis=1,keepdims=True); o = Geo(P, (F.ravel(), np.full(len(F),4)), m, None, nn[F.ravel()]); OB.append(o); return o
B_, BZ, s1 = 100.8, 84.0, .8; xs = np.linspace(-B_,B_,round(2*B_/s1)+1); zs = np.linspace(-BZ,BZ,round(2*BZ/s1)+1); HG = ground(np.repeat(xs,len(zs)),np.tile(zs,len(xs))).reshape(len(xs),len(zs))
for _ in range(3): q_ = np.pad(HG,1,mode='edge'); HG = (q_[1:-1,1:-1]*4+q_[:-2,1:-1]+q_[2:,1:-1]+q_[1:-1,:-2]+q_[1:-1,2:])/8
E1 = 5 # the rim follows the coarser net outside
for arr in (HG[0], HG[-1], HG[:,0], HG[:,-1]): n = len(arr); arr[:] = np.interp(np.arange(n), np.arange(0,n,E1), arr[::E1].copy())
def under(x, z): return (np.abs(x-PX) < PH-3)&(np.abs(z-PZ) < PH-3) | (x > 49)&(x < 89.4)&(z > -65)&(z < -19)
sheet(xs, zs, HG, under); x2 = np.arange(-B_-160,B_+160.1,4.0); z2 = np.arange(-BZ-160,BZ+160.1,4.0); H2 = ground(np.repeat(x2,len(z2)),np.tile(z2,len(x2))).reshape(len(x2),len(z2)); i0, k0 = int(round(160/4)), int(round(160/4)); H2[i0:-i0,k0:-k0] = HG[::5,::5]; sheet(x2, z2, H2, lambda x, z: (np.abs(x) < B_)&(np.abs(z) < BZ), 'sandF')
HG2 = np.round(HG*200).astype('i2'); EXTRA = dict(n=[len(xs),len(zs)], o=[-B_,-BZ], h=s1, q=.005)
blob = b''; FM = []
for f in FIELDS: a = f['d']; FM.append(dict(o=[round(v,4) for v in f['o']], h=round(f['h'],5), n=f['n'], b=f['band'], at=len(blob))); blob += np.diff(a.astype('i2'),axis=2,prepend=0).astype('i1').tobytes()
g2 = np.diff(HG2.astype('i4'),axis=1,prepend=0).astype('i2'); EXTRA['at'] = len(blob); blob += np.stack([g2.view('u1')[...,0::2],g2.view('u1')[...,1::2]]).tobytes(); os.makedirs(HERE+'/../../public/desert',exist_ok=True); open(HERE+'/../../public/desert/ground.bin','wb').write(zlib.compress(blob,9)); print('PACK ground', len(blob)//1024, 'KB raw', os.path.getsize(HERE+'/../../public/desert/ground.bin')//1024, 'KB', len(FIELDS), 'fields')
np.savez(HERE+'/desert_fields.npz', hg=HG, o=[-B_,-BZ], h=s1, **{'d%d'%i: f['d'] for i, f in enumerate(FIELDS)})
for q in ((-X-.8,-X,-3,60,-Z-2,Z+2),(X,X+.8,-3,60,-Z-2,Z+2),(-X-2,X+2,-3,60,-Z-.8,-Z),(-X-2,X+2,-3,60,Z,Z+.8)): SOL.append(dict(b=list(map(float,q)), inv=1))
SPAWN = dict(seek=[[-6,0,-26],[-3,0,-24.6],[-9,0,-24.6],[-6,0,-23]], hide=[[-10,0,30],[14,0,30.5],[46,0,6],[60,0,30],[62,0,56],[-60,0,40],[-74,0,20],[-50,.06,-36],[26,0,-42],[62,.2,-37],[-24,0,18],[36,0,22],[80,0,-10],[-10,0,-60]])
for k in SPAWN: 
    for q in SPAWN[k]: q[1] = max(q[1], round(gy(q[0],q[2]),2))
finish('desert',[X,Z,20],SPAWN,low=dict(sand=.42,sandF=.04,rockF=.05,limeF=.05,block=.55,blockD=.55,rock=.5,sculp=.7,mud=.7,mudW=.7,mudO=.7,mudD=.7,mudR=.7,basalt=.7,granite=.7),extra=dict(step=[2.6,2.1,2.6],lobby=dict(at=[2,9,8],sway=14,look=[-30,9,-34]),eye=[-6,7,-24],yaw=-.6,tall=46,haze=.0034,ground=EXTRA,fields=FM,hues=[[.10,.24,.03],[.17,.30,.05],[.26,.33,.07],[.42,.36,.10],[.60,.50,.16]]))
