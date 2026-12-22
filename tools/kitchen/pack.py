# Compact mesh files for the kitchen: positions, normals, texture coordinates, one byte of material. The game unpacks them in src/kitchen.js.
import numpy as np, json, zlib
def arrays(o, uvs, mid): # triangle corners -> unique vertices, y up
    me = o.data; me.calc_loop_triangles(); nl = len(me.loops); co = np.empty(len(me.vertices)*3, 'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1,3); vi = np.empty(nl, 'i4'); me.loops.foreach_get('vertex_index', vi); no = np.empty(nl*3, 'f4'); me.corner_normals.foreach_get('vector', no); no = no.reshape(-1,3)
    lt = np.empty(len(me.loop_triangles)*3, 'i4'); me.loop_triangles.foreach_get('loops', lt); pm = np.empty(len(me.polygons), 'i4'); me.polygons.foreach_get('material_index', pm); ls = np.empty(len(me.polygons), 'i4'); me.polygons.foreach_get('loop_total', ls); lm = np.repeat(pm, ls)
    slot = np.array([mid(m.name if m else '') for m in me.materials] or [0], 'i4'); U = []
    for n in uvs: a = np.empty(nl*2, 'f4'); me.uv_layers[n].data.foreach_get('uv', a); U.append(a.reshape(-1,2))
    M = np.array(o.matrix_world, 'f8') if False else None; p = co[vi]; P = np.stack([p[:,0], p[:,2], -p[:,1]], 1); N = np.stack([no[:,0], no[:,2], -no[:,1]], 1); return P, N, U, slot[np.minimum(lm, len(slot)-1)], lt
def write(path, meshes, scale_uv=65535.): # meshes: [(name, P, N, [uv..], mat, tri)] ; uv layer 0 may be outside 0..1 -> stored as float16
    head = []; blobs = {k: [] for k in ('p','n','u','m','i')}; nv = ni = 0; kinds = len(meshes[0][3])
    for name, P, N, U, m, T in meshes:
        lo, hi = P.min(0), P.max(0); sz = np.maximum(hi-lo, 1e-6); q = np.round((P-lo)/sz*65535).astype('u2'); n = np.round(np.clip(N/np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9),-1,1)*127).astype('i1'); u = np.concatenate([np.clip(np.round(x*65535),0,65535).astype('u2') if k == len(U)-1 else x.astype('f2').view('u2') for k, x in enumerate(U)], 1)
        key = np.concatenate([q.astype('i4'), n.astype('i4'), u.astype('i4'), m.reshape(-1,1).astype('i4')], 1)[T]; uq, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1)
        order = np.full(len(uq), -1, 'i8'); first = np.full(len(uq), len(inv), 'i8'); np.minimum.at(first, inv, np.arange(len(inv))); rank = np.argsort(first); order[rank] = np.arange(len(uq)); idx = order[inv]; uq = uq[rank]
        blobs['p'].append(uq[:,0:3].astype('u2')); blobs['n'].append(uq[:,3:6].astype('i1')); blobs['u'].append(uq[:,6:6+2*len(U)].astype('u2')); blobs['m'].append(uq[:,-1].astype('u1')); blobs['i'].append(idx.astype('u4')); head.append(dict(n=name, v=len(uq), i=len(idx), lo=[round(float(x),5) for x in lo], sz=[round(float(x),6) for x in sz])); nv += len(uq); ni += len(idx)
    out = b''; 
    for k in 'pnum': a = np.concatenate(blobs[k]); a = a.reshape(len(a), -1); d = np.diff(a.astype('i4'), axis=0, prepend=0); w = a.dtype; b = np.ascontiguousarray(d.astype('i8').astype(w).T); out += (np.stack([b.view('u1').reshape(b.shape[0], -1)[:, j::w.itemsize] for j in range(w.itemsize)], 1).tobytes() if w.itemsize > 1 else b.tobytes()) # differences, split in byte planes: compresses far better
    i = np.concatenate(blobs['i']).astype('i8'); d = np.diff(i, prepend=0).astype('i4'); z = ((d << 1) ^ (d >> 31)).astype('u4'); out += np.stack([z.view('u1')[j::4] for j in range(4)]).tobytes()
    h = json.dumps(dict(nv=nv, ni=ni, uv=kinds, m=head), separators=(',',':')).encode(); raw = len(h).to_bytes(4,'little')+h+out; c = zlib.compress(raw, 9); open(path, 'wb').write(c); print('PACK', path.split('/')[-1], len(head), 'meshes', nv, 'verts', ni//3, 'tris', len(c)//1024, 'KB')
