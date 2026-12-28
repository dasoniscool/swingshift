# Cleans the raw light map from bakeroom.py (room) and writes public/kitchen/room.webp.   python filterlight.py <folder with lm.npz> [kitchen|street|garden]
import numpy as np, sys, os, time
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
t0 = time.time(); Z = np.load(sys.argv[1]+'/lm.npz'); lm = Z['lm'].astype('f4'); pos = Z['pos']; raw = Z['nor'].astype('f4'); RANGE = 2. if sys.argv[-1] == 'snow' else 8.
enc = (raw+1)/2; full = np.abs(enc).sum(2) > 1e-3; nor = raw/np.maximum(np.linalg.norm(raw, axis=2), 1e-6)[...,None]; dead = full & (lm.sum(2) < 1e-4); good = full & ~dead; H = lm.shape[0]
print('used', round(float(full.mean()),3), 'inside things', int(dead.sum()), 'load', round(time.time()-t0), flush=True)
def strips(fn, pad, n=32, w=6):
    e = np.linspace(0, H, n+1).astype(int)
    def one(i): a, b = max(0, e[i]-pad), min(H, e[i+1]+pad); r = fn(slice(a, b)); return [q[e[i]-a:e[i+1]-a] for q in r]
    with ThreadPoolExecutor(w) as ex: R = list(ex.map(one, range(n)))
    return [np.concatenate(c) for c in zip(*R)]
sh = lambda a, y, x: np.roll(a, (y, x), (0,1))
for step, rad in ((1,.30),(2,.42),(4,.62),(1,.25)): # only texels on the same flat piece, close by, take part
    def f(s):
        L, P, N, g0 = lm[s], pos[s], nor[s], good[s]; acc = L*g0[...,None]*.25; W = g0.astype('f4')*.25
        for y in (-step,0,step):
            for x in (-step,0,step):
                if not (x or y): continue
                d = sh(P,y,x)-P; w = (sh(g0,y,x)*(np.einsum('ijk,ijk->ij',d,d) < rad*rad*2.2)*(np.einsum('ijk,ijk->ij',sh(N,y,x),N) > .94)*(.125 if x and y else .25)).astype('f4'); acc += sh(L,y,x)*w[...,None]; W += w
        ok = (W > 1e-4) & full[s]; return np.where(ok[...,None], acc/np.maximum(W,1e-4)[...,None], L), ok
    lm, good = strips(f, step)
if os.environ.get('HUE'): # wide smooth snow shows every blotch of colour: the colour (not the brightness) is spread much further
    LU = np.array([.3,.59,.11],'f4'); L0 = lm @ LU; keep = lm.copy()
    for step, rad in ((6,1.2),(12,2.2),(24,4.),(9,1.6)): lm, _ = strips(f, step); lm = lm.astype('f4')
    lm = lm*(L0/np.maximum(lm @ LU, 1e-5))[...,None]; lm[~full] = keep[~full]; lm = lm.astype('f4')
print('filtered', round(time.time()-t0), 'still empty', int((full&~good).sum()), flush=True)
for _ in range(6): # grow the edges so smooth sampling never meets an empty texel
    def f(s):
        L, g0 = lm[s].copy(), good[s]; acc = np.zeros_like(L); W = np.zeros(g0.shape,'f4')
        for y, x in ((0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)): g = sh(g0,y,x); acc += sh(L,y,x)*g[...,None]; W += g
        new = ~g0 & (W > 0); L[new] = acc[new]/W[new][:,None]; return L, g0|new
    lm, good = strips(f, 1)
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/'+(sys.argv[2] if len(sys.argv) > 2 else 'kitchen')+'/room.webp')
Image.fromarray((np.sqrt(np.clip(lm[::-1]/RANGE,0,1))*255+.5).astype('u1')).save(out, quality=int(os.environ.get('LQ',94)), method=4); print('light map', os.path.getsize(out)//1024, 'KB', round(time.time()-t0))
