# The desert: a pyramid you can walk into, the sphinx, a temple, a mud brick town, an oasis, tents, a dig and a canyon, on real dunes. Same coordinates as the other maps.  blender -b --factory-startup -P desert.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *; import world, zlib; from sculpt import *; from sculpt import box as sbox, cap as scap, poly as spoly, rot as srot; import dstone; from dstone import rockify, layers
X, Z = 96, 80; SIGNS.clear(); SIGNS.update(json.load(open(HERE+'/labels/_dsigns.json')))
SIGNS['pl1'] = SIGNS['frieze']
D = dict(sand=('#e6b46a',23,.97,0), sandF=('#e6b46a',23,.97,0), sandW=('#b98a52',23,.9,0), lime=('#dcb67c',24,.92,0), limeD=('#c49a63',24,.94,0), limeW=('#ecd9b4',24,.85,0), block=('#d9b078',12,.93,0), blockD=('#bd9058',12,.95,0), casing=('#efe0bf',12,.7,0), sculp=('#d6ab70',27,.93,0), rock=('#cf8450',27,.95,0), rockD=('#b06a40',27,.95,0), rockF=('#cf8450',27,.95,0), limeF=('#d0a873',24,.95,0), granite=('#8d5a4c',12,.45,0), basalt=('#3d3b40',12,.4,0), carved=('#ffffff',26,.9,0), pic=('#ffffff',8,.9,0),
    mud=('#cf9a60',25,.96,0), mudD=('#b57f4c',25,.97,0), mudW=('#ecdcbc',25,.93,0), mudO=('#dcaa62',25,.95,0), mudR=('#c07a50',25,.95,0), brickM=('#bd8350',2,.95,0), earth=('#a97b4c',16,.98,0), woodX=('#8f6238',1,.75,0), woodY=('#8f6238',1,.75,0), woodZ=('#8f6238',1,.75,0), darkX=('#553621',1,.65,0), darkY=('#553621',1,.65,0), darkZ=('#553621',1,.65,0), doorB=('#2f6f86',0,.6,0), doorG=('#3f7a5c',0,.6,0), trunk=('#8d6a45',20,.95,0), boot=('#a98254',0,.95,0), dates=('#b2541e',0,.5,0), water=('#2f9a94',15,.05,0), lily=('#4f9a3a',0,.6,0), petP=('#f7b8d0',0,.7,0), petW=('#fff6ee',0,.7,0), reed=('#8fa04a',0,.8,0), leafcore=('#3a5a22',0,1,0),
    gold=('#f2bb3c',5,.24,1), brass=('#d8a03e',5,.3,1), copper=('#b8693a',5,.34,1), iron=('#33302e',0,.55,0), steel=('#b4b2ac',5,.4,1), glow=('#ffb45e',9,1,0), bulb=('#ffe2a8',9,1,0), pane=('#26333c',10,.06,0), clothR=('#b8402c',0,.95,0), clothW=('#f0e2c4',0,.95,0), clothB=('#2f7090',0,.95,0), clothO=('#dc9434',0,.95,0), clothK=('#2c2624',0,.97,0), canvas=('#d8c090',0,.95,0), canvasD=('#a88c5c',0,.95,0), khaki=('#a3895a',0,.4,0), bone=('#dcc79c',12,.7,0), rope=('#c9a468',1,.95,0), clay=('#c4683a',12,.8,0), black=('#17181c',0,.35,0), rub=('#1f2024',0,.85,0), chrome=('#d5dade',5,.14,1), cGlass=('#1c2c38',10,.05,0), lampW=('#fff6dc',9,.2,0), lampR=('#c81e14',0,.2,0), lampO=('#f08a1a',0,.2,0), sign=('#ffffff',8,.9,0), white=('#f4f1e8',0,.4,0), red=('#c4322a',0,.42,0), stoneD=('#a98a60',12,.9,0), trimD=('#553621',1,.65,0), lapis=('#24509a',0,.35,0), turq=('#2f9a8f',0,.35,0), figG=('#4c7a34',0,.8,0))
materials(D); world.GRID |= {'gold','lily','petP','petW','reed','dates','boot','rope','bone','figG','turq','lapis','sculp'}; FIELDS = []; EXT = {}
rnd = random.Random(7); smooth = lambda t: t*t*(3-2*t); S01 = lambda a, b, v: smooth(np.clip((v-a)/(b-a),0,1))
# ── the ground: flat where things stand, dunes in between and all around
PX, PZ, PH, CH, CD = -50., -42., 30., 1.25, 1.0 # pyramid: middle, half width, height and depth of a step
AX = -42. # the long axis: pyramid, avenue, temple
FLATS = [(-22,36,-81,-58,5),(-17,4,62,77,4),(-83,-17,-75,-9,5),(-20,96,-56,-28,5),(36,96,-72,-14,5),(-14,33,-21,1,5),(-37,33,6,58,6),(40,90,-6,32,8),(42,88,42,73,7),(-88,-44,6,66,8),(-22,-12,-30,14,6),(-46,-30,20,46,7),(28,46,14,40,7),(30,44,-30,-12,6)] # x0 x1 z0 z1 edge
POND = [(62,13,11.5,8.2),(70,8.5,7.5,6.2),(54,18,6.5,5.2)]
def pond(x, z): return np.minimum.reduce([np.sqrt(((x-a)/r)**2+((z-b)/q)**2) for a, b, r, q in POND])+(noise3(x*.35,0*x,z*.35,8)-.5)*.22
def ground(x, z):
    x, z = np.asarray(x,'f8'), np.asarray(z,'f8'); n = noise3(x*.022+3,0*x,z*.022,1)-.5; n2 = noise3(x*.05,0*x,z*.05,2)-.5
    u = (x*.80+z*.60)/27+n*1.5+.15; v = (x*.80+z*.60)/15+n2*1.1+n*1.3; saw = lambda f: np.where(f < .70, smooth(np.clip(f/.70,0,1)), 1-np.clip((f-.70)/.30,0,1)**.92); a = saw(u-np.floor(u)); b = saw(v-np.floor(v)); fa = np.maximum(np.maximum(np.abs(x)-X,np.abs(z)-Z),0); fa = S01(2,12,fa); a = a*(1-fa)+fa*(.5-.5*np.cos(u*2*PI)); b = b*(1-fa); big = .35+.9*noise3(x*.018,0*x+4,z*.018,5)
    h = a*5.2*big+b*1.5*(1-a*.5)+n2*.8; edge = np.maximum(S01(X-22,X+8,np.abs(x)), S01(Z-15,Z+8,np.abs(z))); m = np.ones_like(h)
    for x0, x1, z0, z1, e in FLATS: d = np.hypot(np.maximum(np.maximum(x0-x,x-x1),0), np.maximum(np.maximum(z0-z,z-z1),0))+(noise3(x*.11,0*x,z*.11,6)-.5)*3; m = np.minimum(m, S01(-1,e*2.1,d))
    far = np.maximum(np.abs(x)-X, np.abs(z)-Z); h = h*m*(1+.35*edge)+edge*7.5*m+S01(4,60,far)*(6+10*noise3(x*.012,0*x,z*.012,9)); h = h+.10*(fbm(x*.2,0*x,z*.2,14,2)-.5)
    r = pond(x, z); h = np.where(r < 1.7, h*S01(1.0,1.7,r)-.42*S01(1.32,.86,r), h)
    q = np.maximum(np.abs(x-PX), np.abs(z-PZ))-PH; along = noise3(x*.16,0*x+2,z*.16,17); gap = np.minimum.reduce([np.hypot(x-PX,z-PZ-PH), np.hypot(x-PX-PH,z-AX)]); h = h+1.9*along**1.5*np.exp(-np.maximum(q,0)/2.3)*(q > -1.2)*S01(3.5,7,gap)-S01(-.8,-3,q)*.5 # sand blown against the pyramid
    for cx, cz, rx, rz, hh in BANK: h = h+hh*np.exp(-((x-cx)/rx)**2-((z-cz)/rz)**2)
    for x0, x1, z0, z1 in PADS_: h = np.where((x > x0)&(x < x1)&(z > z0)&(z < z1), np.minimum(h, -.06), h) # under floors
    return h
BANK = [(-66,31,13,8,-.55)]; PADS_ = [(48.5,90,-65.6,-18.4)]
gy = lambda x, z: float(ground(x, z))
def surfg(name, x0, x1, z0, z1, h=99): SURF.append(dict(n=name, y=0, g=1, r=[round(v,2) for v in (x0,x1,z0,z1)], h=h))
def fixg(n, x, z, a=0., p=1.): fix(n, x, gy(x,z)-.02, z, a, p)
def panel(s, n, u, y, h, d=.03, w=None, m='carved'): r = SIGNS[n]; w = w or h*r[4]; s.quad(u-w/2,u+w/2,y-h/2,y+h/2,d,m,uv=[(r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3])]); return w
def pic(vs, n, m='pic', k=(0,1,0,1), back=False): r = SIGNS[n]; a, b, c, d = r[0]+(r[2]-r[0])*k[0], r[0]+(r[2]-r[0])*k[1], r[1]+(r[3]-r[1])*k[2], r[1]+(r[3]-r[1])*k[3]; uv = [(a,c),(b,c),(b,d),(a,d)]; quads(vs,[(0,1,2,3)],m,uv=uv); back and quads(vs[::-1],[(0,1,2,3)],m,uv=uv[::-1])
def put(f, m, at=(0,0,0), yaw=0., adapt=.12, col=.4, part=True, drop=None, box=None): # a sculpture in the world, and what players bump into
    L = [f.mesh(m, adapt, 0, at, yaw, 1, drop)]; part and hasattr(f,'part') and L.append(f.part().mesh(m, adapt, 0, at, yaw, 1)); [OB.append(o) for o in L]
    print('SCULPT', m, [round(v) for v in at], [int((o.ls-2).sum()) for o in L])
    if col: key = id(f); c = EXT.get(key) or EXT.setdefault(key, (len(FIELDS), FIELDS.append(f.coarse(col)))); q = FIELDS[c[0]]; lo = np.array(q['o']); hi = lo+(np.array(q['n'])-1)*q['h']; mid, hs = (lo+hi)/2, hi-lo; cs, sn = math.cos(yaw), math.sin(yaw); w = (mid[0]*cs+mid[2]*sn+at[0], mid[1]+at[1], -mid[0]*sn+mid[2]*cs+at[2]); ex, ez = abs(hs[0]*cs)+abs(hs[2]*sn), abs(hs[0]*sn)+abs(hs[2]*cs); SOL.append(dict(p=[round(v,3) for v in w], s=[round(v,3) for v in hs], r=[0,round(yaw,4),0], f=c[0], a=[round(v,3) for v in (w[0]-ex/2,w[0]+ex/2,w[1]-hs[1]/2,w[1]+hs[1]/2,w[2]-ez/2,w[2]+ez/2)]))
    return L
# ── hewn blocks: a rounded box with every corner a little off
_B = {k: geo._T[k] for k in (1,2)}
def hewn(p, s, m, seed, b=.09, seg=1, rough=.05, yaw=0., tilt=(0,0), skip=()): # p = middle; skip = sides nobody sees: 'b' bottom, 'n','s','e','w'
    h = np.array((s[0],s[2],s[1]))/2; b = min(b, min(h)*.8); S, Dr, F = _B[seg]; co = S*(h-b)+Dr*b; r = np.random.RandomState(int(abs(seed))%99991); co = co+S*(r.rand(3)*0)-S*(r.rand(*co.shape)**3)*rough*3+(r.rand(*co.shape)-.5)*rough; no = Dr/np.maximum(np.linalg.norm(Dr,axis=1,keepdims=True),1e-9); lv, ls = F
    if skip:
        st = np.cumsum(ls)-ls; f = np.repeat(np.arange(len(ls)), ls); fn = np.zeros((len(ls),3)); np.add.at(fn, f, S[lv]); fn /= ls[:,None]; ax = dict(b=(2,-1), n=(1,1), s=(1,-1), e=(0,1), w=(0,-1)); keep = np.ones(len(ls),bool)
        for k in skip: a, sg = ax[k]; keep &= ~(fn[:,a]*sg > .99)
        lv, ls = lv[keep[f]], ls[keep]
    o = Geo(co, (lv, ls), m, None, no[lv]); 
    if yaw or tilt[0] or tilt[1]: o.transform(Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(tilt[0],4,'X')@Matrix.Rotation(tilt[1],4,'Y'))
    o.location = g(*p); OB.append(o); return o
def rows(a, b, w, r): # cut a length into stones
    out = []; x = a
    while x < b-.05: e = min(b, x+w*r.uniform(.75,1.35)); e = b if b-e < w*.45 else e; out.append((x, e)); x = e
    return out
def minus(b, holes): # a box without some boxes
    L = [b]
    for h in holes:
        out = []
        for q in L:
            if q[0] >= h[1]-1e-6 or q[1] <= h[0]+1e-6 or q[2] >= h[3]-1e-6 or q[3] <= h[2]+1e-6 or q[4] >= h[5]-1e-6 or q[5] <= h[4]+1e-6: out.append(q); continue
            a = list(q)
            for i in (0,2,4):
                if a[i] < h[i]-1e-6: c = list(a); c[i+1] = h[i]; out.append(c); a[i] = h[i]
                if a[i+1] > h[i+1]+1e-6: c = list(a); c[i] = h[i+1]; out.append(c); a[i+1] = h[i+1]
        L = out
    return [q for q in L if min(q[1]-q[0],q[3]-q[2],q[5]-q[4]) > .02]
def halls(R, floor, wall_, ceil, open_=()): # the inside faces of rooms that run into each other: R = boxes, open_ = sides to leave away (axis, value)
    A = [sorted({round(r[i+k],3) for r in R for k in (0,1)}) for i in (0,2,4)]; inn = np.zeros([len(a)-1 for a in A], bool)
    for r in R:
        s = [slice(A[i//2].index(round(r[i],3)), A[i//2].index(round(r[i+1],3))) for i in (0,2,4)]; inn[tuple(s)] = True
    V = dict(f=[], w=[], c=[])
    for ax in range(3):
        for sg in (-1,1):
            nb = np.zeros_like(inn); a = [slice(None)]*3; b = [slice(None)]*3; a[ax], b[ax] = (slice(1,None), slice(None,-1)) if sg < 0 else (slice(None,-1), slice(1,None)); nb[tuple(a)] = inn[tuple(b)]
            for i, j, k in np.argwhere(inn & ~nb):
                x0, x1, y0, y1, z0, z1 = A[0][i], A[0][i+1], A[1][j], A[1][j+1], A[2][k], A[2][k+1]; v = (x0,x1,y0,y1,z0,z1)[ax*2+(sg > 0)]
                if any(o[0] == ax and abs(o[1]-v) < .01 for o in open_): continue
                if ax == 0: q = [(v,y0,z1),(v,y0,z0),(v,y1,z0),(v,y1,z1)]; q = q if sg > 0 else q[::-1]
                elif ax == 1: q = [(x0,v,z1),(x1,v,z1),(x1,v,z0),(x0,v,z0)]; q = q if sg < 0 else q[::-1]
                else: q = [(x0,y0,v),(x1,y0,v),(x1,y1,v),(x0,y1,v)]; q = q if sg > 0 else q[::-1]
                if ax == 0: q = q[::-1]
                if ax == 2: q = q[::-1]
                V['w' if ax != 1 else 'f' if sg < 0 else 'c'].append(q)
    for k, m in (('f',floor),('w',wall_),('c',ceil)): vs = [p for q in V[k] for p in q]; vs and quads(vs, [tuple(range(i*4,i*4+4)) for i in range(len(vs)//4)], m)
def torch(x, y, z, nx, nz, e=60): # on a wall, burning
    rod((x,y-.5,z),(x+nx*.34,y,z+nz*.34),.05,'iron',7,.07); turned([(0,0),(.10,0),(.17,.2),(.13,.2),(0,.12)],x+nx*.34,y-.02,z+nz*.34,'brass',12); bx(x-.09+nx*.05,x+.09+nx*.05,y-.72,y-.35,z-.09+nz*.05,z+.09+nz*.05,'iron',.02,False); sphere(.13,x+nx*.34,y+.26,z+nz*.34,'glow',(1,1.7,1),10); LAMPS.append((x+nx*.7,y+.75,z+nz*.7,e*3.6))
def bowl(x, y, z, r=.6, h=1.1, e=90): turned([(0,0),(r*.7,0),(r*.6,.1),(r*.16,.2),(r*.13,h*.7),(r*.3,h*.78),(r,h),(r*.92,h),(r*.3,h*.86),(0,h*.86)],x,y,z,'brass',24); [sphere(r*.32,x+math.cos(a)*r*.4,y+h+.03,z+math.sin(a)*r*.4,'glow',(1,1.5,1),10) for a in (0,2.1,4.2)]; sphere(r*.4,x,y+h+.16,z,'glow',(1,1.9,1),10); solid(x-r*.6,x+r*.6,y,y+h,z-r*.6,z+r*.6); LAMPS.append((x,y+h+1.2,z,e*3.6))
for part_ in ('pyramid','temple','town','oasis','camps','rocks','ends'):
    if part_ in os.environ.get('SKIP','').split(): continue
    exec(compile(open(HERE+'/desert_%s.py' % part_, encoding='utf8').read(), 'desert_%s.py' % part_, 'exec')); print('part', part_, len(OB), len(SOL), sum(len(getattr(o,'lv',())) if hasattr(o,'lv') else 0 for o in OB), round(time.time()-T0))
