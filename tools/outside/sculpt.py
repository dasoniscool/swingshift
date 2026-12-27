# Sculpting with distance fields: soft shapes are melted together on a fine grid of numbers, weathered, and turned into a mesh. The same field, coarser, is what players bump into.
import numpy as np, math, openvdb as vdb; from mathutils import Euler; from geo import Geo; PI = math.pi
def _hash(i, j, k, s): n = (i*374761393+j*668265263+k*1274126177+s*974634777) & 0x7fffffff; n = ((n ^ (n >> 13))*1274126177) & 0x7fffffff; return ((n ^ (n >> 16)) & 0xffff)/65535.
def noise3(x, y, z, s=0): # smooth random numbers 0..1
    x, y, z = np.broadcast_arrays(x, y, z); i, j, k = [np.floor(a).astype('i8') for a in (x,y,z)]; u, v, w = x-i, y-j, z-k; u, v, w = [a*a*(3-2*a) for a in (u,v,w)]; h = lambda a, b, c: _hash(i+a, j+b, k+c, s); L = lambda a, b, t: a+(b-a)*t
    return L(L(L(h(0,0,0),h(1,0,0),u),L(h(0,1,0),h(1,1,0),u),v), L(L(h(0,0,1),h(1,0,1),u),L(h(0,1,1),h(1,1,1),u),v), w).astype('f4')
def fbm(x, y, z, s=0, n=4, g=.5):
    t = a = 0.; w = 1.
    for q in range(n): t = t+noise3(x*2**q+q*7.3, y*2**q+q*3.1, z*2**q+q*5.7, s+q)*w; a += w; w *= g
    return t/a
def rot(r): return np.array(Euler(r, 'XYZ').to_matrix()) # game axes
class Field:
    def __init__(s, lo, hi, h): # box in game axes and size of one cell
        s.lo = np.array(lo,'f8'); s.h = h; s.n = [int(math.ceil((hi[i]-lo[i])/h))+1 for i in range(3)]; s.d = np.full(s.n, 4., 'f4'); s.ax = [(s.lo[i]+np.arange(s.n[i])*h).astype('f4') for i in range(3)]
    def grid(s): return s.ax[0][:,None,None], s.ax[1][None,:,None], s.ax[2][None,None,:]
    def _part(s, lo, hi, pad): 
        q = [(max(0, int((lo[i]-pad-s.lo[i])/s.h)), min(s.n[i], int((hi[i]+pad-s.lo[i])/s.h)+2)) for i in range(3)]
        if any(a >= b for a, b in q): return None, None
        sl = tuple(slice(a, b) for a, b in q); return sl, (s.ax[0][sl[0]][:,None,None], s.ax[1][sl[1]][None,:,None], s.ax[2][sl[2]][None,None,:])
    def put(s, shape, k=.0, cut=False, cap=False): # melt a shape in (k = how soft), carve it out, or keep only what is inside it
        f, lo, hi = shape
        if cap: x, y, z = s.grid(); e = np.broadcast_to(f(x,y,z), s.d.shape); s.d = _smax(s.d, e, k); return s
        sl, g = s._part(lo, hi, max(k*1.2, s.h*4)); 
        if sl is None: return s
        e = np.broadcast_to(f(*g), s.d[sl].shape).astype('f4'); s.d[sl] = _smax(s.d[sl], -e, k) if cut else _smin(s.d[sl], e, k); return s
    def add(s, f, near=1.5): # weathering: f(x,y,z) is added to the distance, only close to the surface
        x, y, z = np.broadcast_arrays(*s.grid()); m = np.abs(s.d) < near; s.d[m] += np.asarray(f(x[m], y[m], z[m]),'f4'); return s
    def ground(s, y0): s.d = np.maximum(s.d, y0-s.grid()[1]); return s
    def mesh(s, m, adapt=.0, smooth=0, at=(0,0,0), yaw=0., sc=1., drop=None):
        d = s.d
        for _ in range(smooth): d = (d+sum(np.roll(d, q, a) for a in range(3) for q in (-1,1)))/7
        d = d.copy()
        for a in range(3): i = [slice(None)]*3; i[a] = 0; d[tuple(i)] = np.maximum(d[tuple(i)], s.h*.5); i[a] = -1; d[tuple(i)] = np.maximum(d[tuple(i)], s.h*.5) # closed at the edge of the box
        gr = vdb.FloatGrid(9.); gr.copyFromArray(d.astype('f4')); P, T, Q = gr.convertToPolygons(0., adapt); P = np.asarray(P,'f8'); T, Q = np.asarray(T,'i8'), np.asarray(Q,'i8'); N = _grad(d, P); W = P*s.h+s.lo
        def ok(F):
            if not len(F): return F
            a, b, c, e = W[F[:,0]], W[F[:,1]], W[F[:,2]], W[F[:,-1]]; flip = (np.cross(c-a, e-b)*N[F].mean(1)).sum(1) < 0 if F.shape[1] == 4 else (np.cross(b-a, c-a)*N[F].mean(1)).sum(1) < 0; F = F.copy(); F[flip] = F[flip][:,::-1]; return F if drop is None else F[~drop(W[F].mean(1), N[F].mean(1))]
        T, Q = ok(T), ok(Q); lv = np.concatenate([T.ravel(), Q.ravel()]); ls = np.concatenate([np.full(len(T),3), np.full(len(Q),4)]); u, lv = np.unique(lv, return_inverse=True); W, N = W[u], N[u]; c, sn = math.cos(yaw), math.sin(yaw)
        def turn(v): return np.stack([v[:,0]*c+v[:,2]*sn, v[:,1], -v[:,0]*sn+v[:,2]*c],1)
        W = turn(W)*sc+np.array(at); N = turn(N); b = lambda v: np.stack([v[:,0],-v[:,2],v[:,1]],1); o = Geo(b(W), (lv, ls), m, None, b(N)[lv]); o.name = 'sculpt'; return o
    def coarse(s, h=.4, band=1.27): # what players bump into: true-ish distance in centimetres, one byte per cell
        k = max(1, round(h/s.h)); g = np.gradient(s.d, s.h); l = np.sqrt(sum(a*a for a in g)); d = (s.d/np.clip(l, .5, 2.))[::k,::k,::k]; return dict(o=s.lo.tolist(), h=s.h*k, n=list(d.shape), band=band, d=np.round(np.clip(d,-band,band)/band*127).astype('i1'))
def _smin(a, b, k):
    if k <= 0: return np.minimum(a, b)
    h = np.maximum(k-np.abs(a-b), 0)/k; return np.minimum(a, b)-h*h*k*.25
def _smax(a, b, k): return -_smin(-a, -b, k)
def _grad(d, P):
    n = np.array(d.shape); i = np.clip(P.astype(int), 1, n-3); f = P-i; out = np.zeros((len(P),3)); 
    for a in range(3):
        e = np.zeros(3,int); e[a] = 1; t = 0
        for dx in (0,1):
            for dy in (0,1):
                for dz in (0,1): q = i+(dx,dy,dz); w = (f[:,0] if dx else 1-f[:,0])*(f[:,1] if dy else 1-f[:,1])*(f[:,2] if dz else 1-f[:,2]); A, B = np.minimum(q+e, n-1), np.maximum(q-e, 0); t = t+w*(d[A[:,0],A[:,1],A[:,2]]-d[B[:,0],B[:,1],B[:,2]])
        out[:,a] = t
    return out/np.maximum(np.linalg.norm(out,axis=1,keepdims=True),1e-9)
# ── shapes: (distance function, corners of the box around it)
def ell(c, r, ro=None):
    R = None if ro is None else rot(ro); m = max(r)
    def f(x, y, z):
        x, y, z = x-c[0], y-c[1], z-c[2]
        if R is not None: x, y, z = [R[0,i]*x+R[1,i]*y+R[2,i]*z for i in range(3)]
        a = np.sqrt((x/r[0])**2+(y/r[1])**2+(z/r[2])**2); b = np.sqrt((x/r[0]**2)**2+(y/r[1]**2)**2+(z/r[2]**2)**2); return a*(a-1)/np.maximum(b,1e-6)
    e = r if R is None else (m,)*3; return f, [c[i]-e[i] for i in range(3)], [c[i]+e[i] for i in range(3)]
def cap(a, b, ra, rb=None):
    rb = ra if rb is None else rb; a, b = np.array(a,'f8'), np.array(b,'f8'); v = b-a; L = max(v@v, 1e-9)
    def f(x, y, z): t = np.clip(((x-a[0])*v[0]+(y-a[1])*v[1]+(z-a[2])*v[2])/L, 0, 1); return np.sqrt((x-a[0]-v[0]*t)**2+(y-a[1]-v[1]*t)**2+(z-a[2]-v[2]*t)**2)-(ra+(rb-ra)*t)
    m = max(ra, rb); return f, np.minimum(a,b)-m, np.maximum(a,b)+m
def box(c, h, r=.0, ro=None, taper=None): # half sizes, rounding, turn; taper = narrowing towards the top
    R = None if ro is None else rot(ro); m = math.hypot(*h)
    def f(x, y, z):
        x, y, z = x-c[0], y-c[1], z-c[2]
        if R is not None: x, y, z = [R[0,i]*x+R[1,i]*y+R[2,i]*z for i in range(3)]
        t = 1 if taper is None else 1-(1-taper)*np.clip((y/h[1]+1)/2,0,1); a, b, d = np.abs(x)-(h[0]*t-r), np.abs(y)-(h[1]-r), np.abs(z)-(h[2]*t-r); return np.sqrt(np.maximum(a,0)**2+np.maximum(b,0)**2+np.maximum(d,0)**2)+np.minimum(np.maximum(a,np.maximum(b,d)),0)-r
    e = h if R is None else (m,)*3; return f, [c[i]-e[i] for i in range(3)], [c[i]+e[i] for i in range(3)]
def poly(pts, ax, c, h, r=0.): # an outline pushed along an axis: pts in the two other axes (ax x: z,y; z: x,y; y: x,z)
    P = np.array(pts,'f8'); n = len(P); i, j = dict(x=(2,1), z=(0,1), y=(0,2))[ax]; k = 'xyz'.index(ax)
    def f(x, y, z):
        q = (x, y, z); u, v = q[i], q[j]; d = 1e9; s = 1.
        for a in range(n):
            A, B = P[a], P[a-1]; e = B-A; wx, wy = u-A[0], v-A[1]; t = np.clip((wx*e[0]+wy*e[1])/(e@e),0,1); d = np.minimum(d, (wx-e[0]*t)**2+(wy-e[1]*t)**2); c1, c2, c3 = v >= A[1], v < B[1], e[0]*wy > e[1]*wx; s = np.where((c1&c2&c3)|(~c1&~c2&~c3), -s, s)
        d = s*np.sqrt(d); w = np.abs(q[k]-c)-h+r; d = d+r; return np.sqrt(np.maximum(d,0)**2+np.maximum(w,0)**2)+np.minimum(np.maximum(d,w),0)-r
    lo, hi = [0]*3, [0]*3; lo[i], lo[j], lo[k] = P[:,0].min(), P[:,1].min(), c-h; hi[i], hi[j], hi[k] = P[:,0].max(), P[:,1].max(), c+h; return f, lo, hi
def chain(s, pts, rs, k): # a limb through points
    for a, b, p, q in zip(pts, pts[1:], rs, rs[1:]): s.put(cap(a,b,p,q), k)
    return s
