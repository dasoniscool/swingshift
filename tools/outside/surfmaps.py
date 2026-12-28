# The surfaces of Snowline, made from nothing: height fields worked out with noise, cracks, grain and wear, all tiling. python tools/outside/surfmaps.py [names]
# Each becomes public/snow/s<n>.webp: four grey pictures in one (colour strength, slope sideways, slope upwards, roughness), 1024 x 1024 each.
import numpy as np, sys, os, time; from PIL import Image
N = 1024; HERE = os.path.dirname(os.path.abspath(__file__)); OUT = HERE+'/../../public/snow/'; yy, xx = np.mgrid[0:N,0:N].astype(np.float32); FX = np.fft.fftfreq(N)*N; FR = np.hypot(FX[:,None], FX[None,:]); FR[0,0] = 1
def nz(seed, lo, hi, p=1.8, ax=1., ay=1.): # noise with details between lo and hi waves a tile; ax, ay stretch it
    r = np.random.default_rng(seed); f = np.hypot(FX[None,:]*ax, FX[:,None]*ay); f[0,0] = 1; w = np.where((f >= lo) & (f <= hi), f**-p, 0); a = np.fft.ifft2(np.fft.fft2(r.standard_normal((N,N)))*w).real; return (a/a.std()).astype(np.float32)
S = lambda a, b, x: (lambda t: t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def warp(h, dx, dy): # push a picture about, still tiling
    x = (xx+dx)%N; y = (yy+dy)%N; i = x.astype(int); j = y.astype(int); u = x-i; v = y-j; i %= N; j %= N; a = (i+1)%N; b = (j+1)%N; return (h[j,i]*(1-u)+h[j,a]*u)*(1-v)+(h[b,i]*(1-u)+h[b,a]*u)*v
def cells(seed, n, sx=1., jit=1.): # distance to the nearest and second nearest of n x n points, and which one
    r = np.random.default_rng(seed); P = r.random((n,n,2))*jit+(1-jit)/2; c = N/n; gx = (xx/c).astype(int); gy = (yy/c).astype(int); d1 = np.full((N,N),9e9,np.float32); d2 = d1.copy(); w = np.zeros((N,N),int)
    for a in (-1,0,1):
        for b in (-1,0,1):
            i, j = gx+a, gy+b; q = P[j%n,i%n]; d = np.hypot(((i+q[...,0])*c-xx)*sx, (j+q[...,1])*c-yy).astype(np.float32); k = d < d1; d2 = np.where(k, d1, np.minimum(d2,d)); w = np.where(k, (j%n)*n+i%n, w); d1 = np.where(k, d, d1)
    return d1/c, d2/c, r.random(n*n)[w].astype(np.float32)
def blur(h, s): return np.fft.ifft2(np.fft.fft2(h)*np.exp(-2*(np.pi*FR*s/N)**2)).real.astype(np.float32)
def cracks(seed, n, w, warpby=14, keep=.0): # thin lines along the borders of cells, here and there
    d1, d2, _ = cells(seed, n); e = warp(d2-d1, nz(seed+1,2,60,1.4)*warpby, nz(seed+2,2,60,1.4)*warpby); return S(w,0,e)*S(keep-.3,keep+.4,nz(seed+3,1,6))
def wood(): # boards without paint: long grain, late wood standing proud, knots, splits
    kn = np.zeros((N,N),np.float32); push = np.zeros((N,N),np.float32); r = np.random.default_rng(5)
    for _ in range(7):
        x0, y0 = r.random(2)*N; R = r.uniform(9,17); dx = (xx-x0+N/2)%N-N/2; dy = (yy-y0+N/2)%N-N/2; q = np.hypot(dx*.45,dy)/R; kn = np.maximum(kn,np.exp(-q**4)); push += np.sign(dy)*np.exp(-(dx/(R*4.2))**2)*R*.9*np.exp(-np.abs(dy)/(R*3.2))
    y = yy+nz(1,1,8,1.6,ax=3.2)*9-push; ph = y/N*2*np.pi*34; ring = np.sin(ph+nz(2,1,12,1.4,ax=4)*1.1); ring = np.sign(ring)*np.abs(ring)**.7; fib = nz(3,16,460,.6,ax=26); fine = nz(4,60,500,.2,ax=40); sp = S(1.9,2.9,nz(6,8,260,.7,ax=36))*S(-.3,.9,nz(7,1,7)); h = ring*.55+fib*.42+fine*.18-sp*3.2+kn*1.0
    a = .5+ring*.055+fib*.045+nz(8,1,10,1.5,ax=5)*.045-sp*.26-kn*.24-np.exp(-((kn-.45)/.12)**2)*.10; return a, h, .72+fib*.03-ring*.05+sp*.2-kn*.12, 1.5
def conc(): # poured concrete: cloudy, pores, sand coming through, hairlines, runs of water
    big = nz(11,1,14,1.7); mid = nz(12,10,90,1.1); sand = nz(13,120,500,.2); d1, _, id_ = cells(14,46); r = .06+.20*id_**5; po = S(r,r*.45,d1)*(id_ > .55); d1, _, id_ = cells(15,150); fine = S(.24,.10,d1)*(id_ > .80); cr = cracks(16,5,.020,20,.55); run = np.maximum(0,nz(17,2,60,.9,ay=11)); chip = S(1.35,1.75,nz(18,4,60,1.2))
    return .5+big*.055+mid*.032+sand*.018-po*.16-fine*.10-cr*.24-S(.6,2.2,run)*.10+chip*.05, big*.9+mid*.42+sand*.16-po*3.4-fine*1.0-cr*2.6-chip*1.1, .86+mid*.02-S(.6,2.2,run)*.08+chip*.05, 1.7
def facets(seed, n, sx, wx, wy, steep): # broken faces: every block is a slanted plane of its own, the highest one wins, so edges are sharp and nothing is outlined
    r = np.random.default_rng(seed); P = r.random((n,n,2)); T = r.normal(0,steep,(n,n,2)); H = r.random((n,n)); c = N/n; X = xx+wx; Y = yy+wy; gx = np.floor(X/c).astype(int); gy = np.floor(Y/c).astype(int); top = np.full((N,N),-9e9,np.float32); w = np.zeros((N,N),np.float32); sec = top.copy()
    for i_ in range(-2,3):
        for j_ in range(-2,3):
            i, j = gx+i_, gy+j_; q = P[j%n,i%n]; dx = (X-(i+q[...,0])*c)/c; dy = (Y-(j+q[...,1])*c)/c; t = T[j%n,i%n]; z = (H[j%n,i%n]*1.1+dx*t[...,0]+dy*t[...,1]-(dx*dx*sx+dy*dy)*1.0).astype(np.float32); k = z > top; sec = np.where(k,top,np.maximum(sec,z)); top = np.where(k,z,top); w = np.where(k,H[j%n,i%n],w)
    return top, w.astype(np.float32), top-sec
def rock(): # grey mountain rock: slanted blocks, sharp breaks, layers, rough skin, lichen
    wx, wy = nz(21,1,40,1.5)*11, nz(22,1,40,1.5)*11; a1, i1, e1 = facets(23,4,2.4,wx,wy,.75); a2, i2, e2 = facets(24,11,2.0,wx*1.3,wy*1.3,.8); a3, i3, e3 = facets(20,30,1.6,wx*1.5,wy*1.5,.8); rid = 1-np.abs(nz(25,3,160,1.3)); g = nz(27,90,500,.4); lay = nz(30,2,40,1.0,ax=5); h = a1*22+a2*7.5+a3*2.5+rid*1.1+lay*1.0+g*.24; ck = cracks(28,3,.012,60,.6); h = h-ck*3; hb = np.clip(h-blur(h,10),-4,4); li = S(1.1,1.8,nz(19,3,90,1.0))
    return .5+(i1-.5)*.09+(i2-.5)*.10+(i3-.5)*.05+hb*.040+g*.022+nz(29,1,20,1.4)*.045+lay*.02+li*.08-ck*.16-S(.02,0,e2)*.05, h, .88-(i2-.5)*.08+g*.02, 2.0
def snow(): # wind has packed it: soft lumps, small ripples with a sharp side, crust, single grains
    big = nz(31,1,10,1.9); y = yy+nz(32,1,16,1.6)*20; ph = (y+xx*.0)/N*2*np.pi*13+nz(33,1,14,1.4)*1.5; t = (ph/(2*np.pi))%1; rip = np.where(t < .74, t/.74, (1-t)/.26); rip = blur(rip.astype(np.float32),2.6)*S(-.6,1.1,nz(34,1,7)); mid = nz(35,8,90,1.5); g = nz(36,150,512,.05); cl = S(1.5,2.4,nz(37,20,140,1.0)); h = big*2.0+rip*2.2+mid*.85+g*.13+cl*1.2
    return .5+(h-blur(h,9))*.020+big*.010+g*.010, h, .66+g*.05-rip*.06+mid*.02, 1.25
def plaster(): # rough render thrown on with a trowel, damp marks, small holes
    d1, d2, id_ = cells(41,64); lump = blur((1-d1)*(id_ > .25),1.6); tro = nz(42,4,70,1.2,ax=1.7); g = nz(43,90,500,.35); hole = S(1.9,2.5,nz(44,30,170,.7)); cr = cracks(45,4,.014,24,.75); damp = nz(46,1,9,1.7); return .5+lump*.03+tro*.035+g*.022-hole*.13-cr*.22+damp*.045, lump*1.9+tro*1.0+g*.30-hole*2.0-cr*2.0, .90+g*.02-damp*.02, 1.5
def paint(): # painted steel after ten winters: orange peel, scratches, chips down to the metal at A < .3, dust
    r = np.random.default_rng(6); sc = np.zeros((N,N),np.float32)
    for _ in range(210):
        x, y = r.random(2)*N; a = r.normal(0,.55)+(np.pi/2 if r.random() < .25 else 0); L = r.exponential(60)+14; n = int(L*2); t = np.linspace(0,1,n); k = r.uniform(.25,1); X = (x+np.cos(a)*L*t+np.sin(t*3)*r.normal(0,3)).astype(int)%N; Y = (y+np.sin(a)*L*t).astype(int)%N; sc[Y,X] = np.maximum(sc[Y,X],k*np.sin(t*np.pi)**.4)
    sc = np.clip(blur(sc,.7)*1.7,0,1); q = nz(51,6,300,1.05); ch = S(2.15,2.35,q); rim = S(1.85,2.15,q)-ch; peel = nz(52,40,160,.3); dust = nz(53,1,24,1.5); run = np.maximum(0,nz(54,3,90,.8,ay=13)); return np.clip(.5+dust*.030-S(.7,2.4,run)*.085+rim*.05+sc*.10-ch*.40,0,1), peel*.10-sc*.8-ch*1.5+rim*.3, .45+dust*.05+S(.7,2.4,run)*.18+sc*.12+ch*.25, .85
def asph(): # tar and stones, polished tops, cracks filled with grit
    d1, d2, id_ = cells(61,120); st = S(.62,.25,d1)*(.45+.55*id_); d1, d2, i2 = cells(62,62); st2 = S(.45,.2,d1)*(i2 > .72); g = nz(63,120,512,.2); cr = cracks(64,4,.026,30,.35); big = nz(65,1,12,1.6); return .5+st*.10*(id_-.35)*2+st2*.08+g*.03+big*.05-cr*.24, st*1.5+st2*1.4+g*.25-cr*4+big*.5, .90-st*.10+cr*.06, 1.5
def cloth(): # coarse weave with slack folds
    n = 64; u = xx/N*n*2*np.pi; v = yy/N*n*2*np.pi; w = nz(71,2,40,1.3)*.9; a = np.maximum(np.sin(u+w)*np.where(np.sin(v/2) > 0,1,-1),0)*.5+np.abs(np.cos(v/2+w))*.5; fold = nz(72,1,10,1.7,ax=1.6); fz = nz(73,60,500,.4); return .5+a*.09-.045+fz*.03+fold*.05+nz(74,1,20,1.5)*.03, a*1.7+fold*3.0+fz*.25, .94+fz*.02, 1.3
ALL = dict(wood=wood, conc=conc, rock=rock, snow=snow, plaster=plaster, paint=paint, asph=asph, cloth=cloth)
if __name__ == '__main__':
    t0 = time.time(); tot = 0
    for i, (n, f) in enumerate(ALL.items()):
        if sys.argv[1:] and n not in sys.argv[1:]: continue
        a, h, r, k = f(); gx = (np.roll(h,-1,1)-np.roll(h,1,1))*.5; gy = (np.roll(h,-1,0)-np.roll(h,1,0))*.5; q = lambda x: np.clip(x*255,0,255); s = 1/(np.percentile(np.abs(np.concatenate([gx,gy])),99.2)*2.1); P = np.block([[q(a),q(.5+gx*s)],[q(.5+gy*s),q(r)]]).astype(np.uint8); fn = OUT+f's{i}.webp'; Image.fromarray(P).convert('RGB').save(fn, quality=60, method=4); tot += os.path.getsize(fn); print(i, n, os.path.getsize(fn)//1024, 'KB', 'strength', round(float(a.mean()),2), round(float(a.std()),3), 'slope', k)
        if '-p' not in sys.argv: # a look at it, lit from the side
            nrm = np.stack([-gx*s*3,-gy*s*3,np.ones_like(gx)],-1); nrm /= np.linalg.norm(nrm,axis=-1,keepdims=True); l = np.array([-.55,-.55,.63]); sh = np.clip((nrm*l).sum(-1),0,1); Image.fromarray(np.clip(a*sh*1.75*255,0,255).astype(np.uint8)).resize((512,512)).save(os.environ.get('LOOK','.')+f'/surf{i}.png')
    print('ALL', tot//1024, 'KB', round(time.time()-t0,1), 's')
