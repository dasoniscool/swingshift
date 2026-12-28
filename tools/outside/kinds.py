# What every floor and every wall of an outdoor map is made of, for steps and bullets: blender -b <map>.blend -P kinds.py -- <map>. Writes public/<map>/feet.bin
import bpy, sys, os, json, zlib, struct; import numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); NAME = sys.argv[sys.argv.index('--')+1]; J = json.load(open(HERE+'/%s.json' % NAME)); CELL = .5; X, Z, _ = J['size']
SNOW, WOOD, STONE, METAL, CLOTH = 1, 2, 3, 4, 5
def kind(n):
    if n.startswith(('snow','farS')): return SNOW
    if n.startswith(('wood','dark','grey','wall','log','white','mint','trimD','bark')) and n not in ('white','grey'): return WOOD
    if n.startswith(('iron','steel','brass','copper','corr','alu','chrome','red','blue','green','teal','yellow','cream','white','black','navy','plum','orange','bus','groom','cabin','c','gold','lamp','olive','body')) and not n.startswith(('cloth','cobble','conc','curb','check')): return METAL
    if n.startswith(('cloth','jacket','pants','sack','rub','skin','boot','fir','hedge')): return CLOTH
    return STONE
o = bpy.data.objects['Room']; me = o.data; n = len(me.polygons); nor = np.empty(n*3,'f4'); me.polygons.foreach_get('normal', nor); nor = nor.reshape(-1,3)[:, [0,2,1]]*[1,1,-1]; ar = np.empty(n,'f4'); me.polygons.foreach_get('area', ar); mi = np.empty(n,'i4'); me.polygons.foreach_get('material_index', mi); K = np.array([kind(m.name) for m in me.materials])[mi]
me.calc_loop_triangles(); t = len(me.loop_triangles); tv = np.empty(t*3,'i4'); me.loop_triangles.foreach_get('vertices', tv); tp = np.empty(t,'i4'); me.loop_triangles.foreach_get('polygon_index', tp); co = np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1,3)[:, [0,2,1]]*[1,1,-1]; P = co[tv.reshape(-1,3)]; N = nor[tp]; KT = K[tp]
nx, nz = int(2*X/CELL), int(2*Z/CELL); cells = {}; up = np.flatnonzero((N[:,1] > .45) & (P[:,:,1].max(1) < 14))
for i in up:
    a, b, c = P[i]; lo, hi = P[i].min(0), P[i].max(0); d = (b[2]-c[2])*(a[0]-c[0])+(c[0]-b[0])*(a[2]-c[2])
    if abs(d) < 1e-9: continue
    i0, i1, k0, k1 = max(0,int((lo[0]+X)/CELL)), min(nx-1,int((hi[0]+X)/CELL)), max(0,int((lo[2]+Z)/CELL)), min(nz-1,int((hi[2]+Z)/CELL)); gi, gk = np.meshgrid(np.arange(i0,i1+1), np.arange(k0,k1+1)); x, z = (gi+.5)*CELL-X, (gk+.5)*CELL-Z; u = ((b[2]-c[2])*(x-c[0])+(c[0]-b[0])*(z-c[2]))/d; v = ((c[2]-a[2])*(x-c[0])+(a[0]-c[0])*(z-c[2]))/d; w = 1-u-v; ok = (u > -.02)&(v > -.02)&(w > -.02); y = u*a[1]+v*b[1]+w*c[1]
    for g, h, q in zip(gi[ok], gk[ok], y[ok]): cells.setdefault((int(h),int(g)), []).append((float(q), int(KT[i])))
out = np.zeros((nz,nx,4,2),'u1')
for (h,g), L in cells.items():
    L.sort(); M = []
    for y, k in L:
        if M and y-M[-1][0] < .30: M[-1] = (y,k) # what lies on top counts
        else: M.append((y,k))
    for q, (y,k) in enumerate(M[:4]): out[h,g,q] = (min(255,max(0,round((y+2)/.06))), k)
C = P.mean(1); A = ar[tp]/np.bincount(tp)[tp]; side = np.abs(N[:,1]) < .5; Cs, As, Ks = C[side], A[side], KT[side]; what = []
for s in J['solids']:
    b = s.get('b') or s.get('a')
    if not b: what.append(0); continue
    e = .14; m = (Cs[:,0] > b[0]-e)&(Cs[:,0] < b[1]+e)&(Cs[:,1] > b[2]-e)&(Cs[:,1] < b[3]+e)&(Cs[:,2] > b[4]-e)&(Cs[:,2] < b[5]+e); what.append(int(np.bincount(Ks[m], As[m], 6).argmax()) if m.any() else 3)
raw = struct.pack('<HHH', nx, nz, len(what))+bytes(what)+out.tobytes(); z = zlib.compress(raw, 9); open(HERE+'/../../public/%s/feet.bin' % NAME,'wb').write(z); print('FEET', nx, nz, 'solids', np.bincount(what, minlength=6), 'floors', np.bincount(out[...,1].ravel(), minlength=6), len(z)//1024, 'KB')
