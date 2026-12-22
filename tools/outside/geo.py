# Light-weight shapes for the outdoor maps: plain arrays instead of Blender objects, joined into one mesh at the end (seconds instead of minutes).
import bpy, math, numpy as np; from mathutils import Vector, Matrix; PI = math.pi
class Geo: # behaves like an object with a mesh as far as world.py needs it
    name = 'geo'
    def __init__(s, co, faces, mats, mi=None, no=None, uv=None): # faces: list of index tuples, or (loops, totals)
        s.co = np.asarray(co, 'f8').reshape(-1,3); s.lv, s.ls = (np.asarray(faces[0],'i4'), np.asarray(faces[1],'i4')) if isinstance(faces, tuple) else (np.fromiter((i for f in faces for i in f),'i4'), np.array([len(f) for f in faces],'i4')); s.mats = [mats] if isinstance(mats, str) else list(mats); s.mi = np.zeros(len(s.ls),'i4') if mi is None else np.asarray(mi,'i4'); s.no = s.flat() if no is None else np.asarray(no,'f8'); s.uv = None if uv is None else np.asarray(uv,'f4').reshape(-1,2); s.location = Vector((0,0,0))
    data = property(lambda s: s)
    def flat(s):
        st = np.cumsum(s.ls)-s.ls; f = np.repeat(np.arange(len(s.ls)), s.ls); nx = np.arange(len(s.lv))+1; e = st+s.ls-1; nx[e] = st; a, b = s.co[s.lv], s.co[s.lv[nx]]; n = np.zeros((len(s.ls),3)); np.add.at(n, f, np.cross(a, b)-0); n /= np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12); return n[f]
    def transform(s, m):
        m = np.array(m.to_4x4()); R = m[:3,:3]; s.co = s.co@R.T+m[:3,3]; s.no = s.no@np.linalg.inv(R); s.no = s.no/np.maximum(np.linalg.norm(s.no,axis=1,keepdims=True),1e-12)
def _boxes(seg): # rounded cube as sign, direction from the inner corner
    import bmesh; b = .1; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=2)
    if seg: bmesh.ops.bevel(bm, geom=bm.edges[:]+bm.verts[:], offset=b, segments=seg, profile=.5, affect='EDGES')
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.verts.index_update(); V = np.array([v.co[:] for v in bm.verts]); F = [[v.index for v in f.verts] for f in bm.faces]; bm.free(); S = np.sign(V); D = (V-S*(1-b))/b if seg else V*0; return S, D, (np.array([i for f in F for i in f],'i4'), np.array([len(f) for f in F],'i4'))
_T = {k: _boxes(k) for k in (0,1,2)}
def rbox(size, m, bevel=.03, seg=1): # size in game axes x, y, z
    h = np.array((size[0], size[2], size[1]))/2; bevel = min(bevel, min(h)*.9); S, D, F = _T[seg if bevel > 1e-4 else 0]; co = S*(h-(bevel if bevel > 1e-4 else 0))+D*bevel; no = None
    if bevel > 1e-4: n = D/np.maximum(np.linalg.norm(D,axis=1,keepdims=True),1e-9); no = n[F[0]]
    o = Geo(co, F, m, None, no); o.name = 'box'; return o
def rod(a, b, r, m, n, r2):
    a, b = Vector(a), Vector(b); q = np.array((b-a).to_track_quat('Z','Y').to_matrix()); t = np.arange(n)*2*PI/n; u = np.stack([np.cos(t),np.sin(t),t*0],1)@q.T; co = np.empty((2*n,3)); co[0::2] = np.array(a)+u*r; co[1::2] = np.array(b)+u*r2; k = np.arange(n); j = (k+1)%n; L = np.concatenate([np.stack([2*k,2*j,2*j+1,2*k+1],1).ravel(), 2*k[::-1], 2*k+1]); d = q[:,2]; no = np.concatenate([u[np.stack([k,j,j,k],1).ravel()], np.tile(-d,(n,1)), np.tile(d,(n,1))]); return Geo(co, (L, np.array([4]*n+[n,n])), m, None, no)
def ball(r, loc, m, scale=(1,1,1), n=20):
    k = n//2; sc = np.array(scale,'f8')*r; V = [(0,0,1)]; 
    for i in range(1,k): a = PI*i/k; V += [(math.sin(a)*math.cos(t*2*PI/n), math.sin(a)*math.sin(t*2*PI/n), math.cos(a)) for t in range(n)]
    V.append((0,0,-1)); e = len(V)-1; F = [(0,1+t,1+(t+1)%n) for t in range(n)]+[(1+(i-1)*n+t,1+i*n+t,1+i*n+(t+1)%n,1+(i-1)*n+(t+1)%n) for i in range(1,k-1) for t in range(n)]+[(1+(k-2)*n+t,e,1+(k-2)*n+(t+1)%n) for t in range(n)]; V = np.array(V); N = V/sc; N /= np.linalg.norm(N,axis=1,keepdims=True); o = Geo(V*sc+np.array(loc,'f8'), F, m); o.no = N[o.lv]; return o
def turned(pr, x, y, z, m, n=28, angle=38): # outline (radius, height) spun round the vertical
    P = np.array(pr,'f8'); d = np.diff(P,axis=0); ln = np.maximum(np.linalg.norm(d,axis=1),1e-9); N = np.stack([d[:,1],-d[:,0]],1)/ln[:,None]; mid = (P[1:]+P[:-1])/2-np.array([0,P[:,1].mean()]); f = np.argmax(np.linalg.norm(mid,axis=1)); s = 1 if N[f]@mid[f] > 0 else -1; N = N*s; K = len(d); A, B = N.copy(), N.copy(); c = math.cos(math.radians(angle))
    for i in range(K-1):
        if N[i]@N[i+1] > c: v = N[i]*ln[i]+N[i+1]*ln[i+1]; v = N[i]+N[i+1] if np.linalg.norm(v) < 1e-9 else v; v = v/np.linalg.norm(v); B[i] = A[i+1] = v
    t = np.arange(n)*2*PI/n; ct, st = np.cos(t), np.sin(t); q = len(P); co = np.stack([x+np.outer(ct,P[:,0]), -z+np.outer(st,P[:,0]), np.tile(y+P[:,1],(n,1))],2).reshape(-1,3); L, T, NN = [], [], []
    for k in range(K):
        r0, r1 = P[k,0], P[k+1,0]
        for i in range(n):
            j = (i+1)%n; C = [(i,k,A[k]),(j,k,A[k]),(j,k+1,B[k]),(i,k+1,B[k])]
            if r0 < 1e-6: C = C[1:] if False else [C[0],C[2],C[3]]
            elif r1 < 1e-6: C = C[:3]
            if s < 0: C = C[::-1]
            T.append(len(C)); [(L.append((a if P[b,0] > 1e-6 else 0)*q+b), NN.append((ct[a]*w[0],st[a]*w[0],w[1]))) for a, b, w in C]
    return Geo(co, (np.array(L), np.array(T)), m, None, NN)
def of(o): # a real Blender object as arrays
    if isinstance(o, Geo):
        g = o
    else:
        me = o.data; nv, nl, np_ = len(me.vertices), len(me.loops), len(me.polygons); get = lambda c, k, n, t: (lambda a: (c.foreach_get(k, a), a)[1])(np.empty(n, t)); no = get(me.corner_normals,'vector',nl*3,'f4').reshape(-1,3); u = me.uv_layers.get('T'); g = Geo(get(me.vertices,'co',nv*3,'f4'), (get(me.loops,'vertex_index',nl,'i4'), get(me.polygons,'loop_total',np_,'i4')), [x.name for x in me.materials] or [''], get(me.polygons,'material_index',np_,'i4'), no, get(u.data,'uv',nl*2,'f4') if u else None); m = o.matrix_basis; g.transform(m)
        return g
    if g.location.length_squared: g.co = g.co+np.array(g.location); g.location = Vector((0,0,0))
    return g
def join(name, L, M, drop=None): # list of shapes -> one mesh object with uv layer T
    L = [of(o) for o in L]; ms = []; ix = {}; nv = 0; co, lv, ls, mi, no, uv = [], [], [], [], [], []
    for o in L:
        t = np.array([ix.setdefault(n, len(ix)) for n in o.mats]); co.append(o.co); lv.append(o.lv+nv); nv += len(o.co); ls.append(o.ls); mi.append(t[np.minimum(o.mi,len(t)-1)]); no.append(o.no); uv.append(o.uv if o.uv is not None else np.zeros((len(o.lv),2),'f4'))
    co, lv, ls, mi, no, uv = map(np.concatenate, (co, lv, ls, mi, no, uv)); f = np.repeat(np.arange(len(ls)), ls)
    if drop: # faces nobody can see
        lo = np.full(len(ls),1e9); np.minimum.at(lo,f,-co[lv,2]); st = np.cumsum(ls)-ls; keep = ~drop(-lo, no[st]); kl = keep[f]; lv, no, uv, ls, mi = lv[kl], no[kl], uv[kl], ls[keep], mi[keep]; us, lv = np.unique(lv, return_inverse=True); co = co[us]
    me = bpy.data.meshes.new(name); me.vertices.add(len(co)); me.vertices.foreach_set('co', co.astype('f4').ravel()); me.loops.add(len(lv)); me.loops.foreach_set('vertex_index', lv.astype('i4').ravel()); me.polygons.add(len(ls)); me.polygons.foreach_set('loop_start', (np.cumsum(ls)-ls).astype('i4')); [me.materials.append(M[n] if n in M else bpy.data.materials.get(n)) for n in ix]; me.polygons.foreach_set('material_index', mi.astype('i4')); me.update(calc_edges=True); u = me.uv_layers.new(name='T'); u.data.foreach_set('uv', uv.astype('f4').ravel()); me.polygons.foreach_set('use_smooth', [True]*len(ls)); no = no/np.maximum(np.linalg.norm(no,axis=1,keepdims=True),1e-12); me.normals_split_custom_set(no.astype('f4').tolist()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
