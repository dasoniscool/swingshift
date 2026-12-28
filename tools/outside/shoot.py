# What a bullet meets: for every solid of a map the material, how thick it really is and where the gaps are (fences, railings, shelves), taken from the model itself.
# blender -b <map>.blend -P shoot.py -- <map>. Writes public/<map>/shoot.bin, used by src/pierce.js. Again after every change of the map.
import bpy, sys, os, json, zlib, struct, time; import numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); NAME = sys.argv[sys.argv.index('--')+1]; J = json.load(open(HERE+'/%s.json' % NAME)); CELL = .05; T0 = time.time()
SNOW, WOOD, STONE, METAL, CLOTH, SAND, LEAF = 1, 2, 3, 4, 5, 6, 7; src = open(HERE+'/kinds.py').read(); exec(src[src.index('def kind'):src.index("o = bpy")])
def mat(n): return SAND if n.startswith('sack') else LEAF if n.startswith(('fir','hedge')) else kind(n)
me = bpy.data.objects['Room'].data; mi = np.empty(len(me.polygons),'i4'); me.polygons.foreach_get('material_index', mi); K = np.array([mat(m.name) for m in me.materials])[mi]
me.calc_loop_triangles(); t = len(me.loop_triangles); tv = np.empty(t*3,'i4'); me.loop_triangles.foreach_get('vertices', tv); tp = np.empty(t,'i4'); me.loop_triangles.foreach_get('polygon_index', tp); co = np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1,3)[:, [0,2,1]]*[1,1,-1]; P = co[tv.reshape(-1,3)]; KT = K[tp]; LO, HI = P.min(1), P.max(1)
def look(b, ax, I): # the box seen along one axis: which cells are filled, by what, from where to where
    u, v = [i for i in range(3) if i != ax]; e = .24 if .3 < b[ax*2+1]-b[ax*2] < .75 else .06; nu, nv = max(1,round((b[u*2+1]-b[u*2])/CELL)), max(1,round((b[v*2+1]-b[v*2])/CELL)); du, dv = (b[u*2+1]-b[u*2])/nu, (b[v*2+1]-b[v*2])/nv
    near = np.full((nv,nu), 1e9,'f4'); far = np.full((nv,nu), -1e9,'f4'); votes = np.zeros(8)
    for i in I:
        a, p, q = P[i]; i0, i1 = max(0,int((LO[i,u]-b[u*2])/du-.5)), min(nu-1,int((HI[i,u]-b[u*2])/du+.5)); k0, k1 = max(0,int((LO[i,v]-b[v*2])/dv-.5)), min(nv-1,int((HI[i,v]-b[v*2])/dv+.5)); D = (p[v]-q[v])*(a[u]-q[u])+(q[u]-p[u])*(a[v]-q[v])
        if i1 < i0 or k1 < k0 or abs(D) < 1e-7: continue
        x = b[u*2]+(np.arange(i0,i1+1)+.5)*du-q[u]; y = (b[v*2]+(np.arange(k0,k1+1)+.5)*dv-q[v])[:,None]; A = ((p[v]-q[v])*x+(q[u]-p[u])*y)/D; B = ((q[v]-a[v])*x+(a[u]-q[u])*y)/D; C = 1-A-B; z = A*a[ax]+B*p[ax]+C*q[ax]; ok = (A > -.001)&(B > -.001)&(C > -.001)&(z > b[ax*2]-e)&(z < b[ax*2+1]+e)
        if not ok.any(): continue
        votes[KT[i]] += ok.sum(); N, F = near[k0:k1+1,i0:i1+1], far[k0:k1+1,i0:i1+1]; N[ok] = np.minimum(N[ok], z[ok]); F[ok] = np.maximum(F[ok], z[ok])
    return near < 1e8, near, far, votes
out = bytearray(struct.pack('<H', len(J['solids']))); rows = []
for n, s in enumerate(J['solids']):
    b = s.get('b') or s.get('a')
    if not b: out += bytes([3,0]); continue
    d = [b[1]-b[0], b[3]-b[2], b[5]-b[4]]; ax = int(np.argmin(d)); rest = [d[i] for i in range(3) if i != ax]
    if rest[0]*rest[1] > 260 or b[2] < -.05 or b[2] > 25 or b[3] > 25: out += bytes([3,0]); continue # the ground and the edge of the world
    I = np.flatnonzero((HI[:,0] > b[0]-.24)&(LO[:,0] < b[1]+.24)&(HI[:,1] > b[2]-.24)&(LO[:,1] < b[3]+.24)&(HI[:,2] > b[4]-.24)&(LO[:,2] < b[5]+.24))
    axes = [ax] if d[ax] < .75 else [0,1,2]; L = [(a, *look(b, a, I)) for a in axes]; votes = sum(q[4] for q in L); what = int(votes.argmax()) if votes.sum() else 0; body = b''
    for a, full, near, far, _ in L:
        fill = full.mean(); lo = float(np.median(near[full])) if full.any() else b[a*2]; hi = float(np.median(far[full])) if full.any() else b[a*2+1]; use = .0 < fill < .97; bits = np.packbits(full.ravel()).tobytes() if use else b''; body += struct.pack('<BBHHHH', a, round(fill*255) if full.any() else 255, *([full.shape[1], full.shape[0]] if use else [0,0]), max(0,min(65535,round((lo-b[a*2])*1000))), max(0,min(65535,round((hi-b[a*2])*1000))))+bits
        rows.append((n, what, 'xyz'[a], len(L), round(fill,2), round(hi-lo,2), [round(q,2) for q in d]))
    out += bytes([what, len(L)])+body
z = zlib.compress(bytes(out), 9); open(HERE+'/../../public/%s/shoot.bin' % NAME,'wb').write(z); print('SHOOT tris', t, 'raw', len(out)//1024, 'zip', len(z)//1024, 'KB', round(time.time()-T0), 's'); json.dump(rows, open(os.environ.get('SHOOT_LOG', os.devnull),'w'))
