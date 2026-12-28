# The zoo: savanna, lion rock, polar coast, aquarium, rainforest hall, flamingo lake, tigers, pandas, farm, reptiles, outback, northwoods, and everything visitors need. Same coordinates as the other maps.  blender -b --factory-startup -P zoo.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *; import world, zlib; from sculpt import *; from sculpt import box as sbox, cap as scap, poly as spoly, rot as srot; import dstone; from dstone import rockify, layers
X, Z = 96, 80; SIGNS.clear(); SIGNS.update(json.load(open(HERE+'/labels/_zsigns.json'))); SIGNS['pl1'] = SIGNS['aExit']
D = dict(grass=('#62a034',7,.95,0), grassF=('#4f8a34',7,.95,0), moss=('#4a7434',7,.96,0), dry=('#c2a14e',7,.96,0), dirt=('#a57a4c',16,.98,0), soil=('#6d4c30',16,.98,0), redS=('#c96f3e',23,.97,0), sandZ=('#e3c284',23,.97,0), snow=('#eef5fb',23,.80,0), mudB=('#7d684a',16,.9,0), pave=('#c0a084',3,.82,0), paveG=('#aaa69c',3,.85,0), cobble=('#b09a80',18,.85,0), curb=('#d2cabb',12,.9,0), deckX=('#a9764a',1,.7,0), deckZ=('#a9764a',1,.7,0),
    rock=('#b98f62',27,.95,0), rockG=('#8f8b82',27,.95,0), rockO=('#c4643a',27,.95,0), rockM=('#7f8468',27,.95,0), ice=('#c4e2f2',27,.35,0), iceB=('#a4d2ec',0,.18,0), stone=('#cfc4ae',12,.85,0), stoneD=('#a39a8a',12,.88,0), ruin=('#a8a58c',24,.95,0), brickR=('#a8503a',2,.9,0), brickT=('#c9a678',2,.9,0), plW=('#f2ead8',13,.95,0), plY=('#f0cf86',13,.95,0), plB=('#7fb0c8',13,.95,0), plG=('#a4c49a',13,.95,0), plN=('#3f86bc',13,.9,0), plD=('#2f6494',13,.9,0), tiles=('#d8e4ea',19,.2,0), tilesD=('#4f86ac',19,.2,0), mudW=('#c99a66',25,.96,0), thatch=('#c8a458',1,.97,0),
    woodX=('#a8703e',1,.6,0), woodY=('#a8703e',1,.6,0), woodZ=('#a8703e',1,.6,0), darkX=('#6a4228',1,.55,0), darkY=('#6a4228',1,.55,0), darkZ=('#6a4228',1,.55,0), greyX=('#8f8a80',1,.8,0), greyY=('#8f8a80',1,.8,0), greyZ=('#8f8a80',1,.8,0), redX=('#b2382c',1,.7,0), redY=('#b2382c',1,.7,0), redZ=('#b2382c',1,.7,0), whiteX=('#f2eee2',1,.6,0), whiteY=('#f2eee2',1,.6,0), bark=('#7a5a3c',20,.95,0), barkG=('#a39a86',20,.95,0), trunk=('#8d6a45',20,.95,0), boot=('#a98254',0,.95,0), dates=('#d8902a',0,.5,0), figG=('#4c8a34',0,.7,0), bam=('#8fb84a',0,.45,0), bamK=('#6a8a34',0,.5,0), vine=('#3f6a2a',0,.8,0),
    trimW=('#f3ecdc',0,.5,0), trimD=('#4a3a30',0,.5,0), roofR=('#a8492e',22,.9,0), roofG=('#3f6a52',22,.9,0), roofB=('#4a6a8a',22,.9,0), roof=('#5b5a60',14,.95,0), corr=('#9aa3a8',21,.5,0), corrR=('#b04a34',21,.6,0), water=('#3fa0b4',15,.05,0), waterG=('#5f8a4a',15,.06,0), waterI=('#4fb4dc',15,.05,0), lily=('#4f9a3a',0,.6,0), petP=('#f27aa8',0,.7,0), petW=('#fff6ee',0,.7,0), petY=('#ffcc2a',0,.7,0), petR=('#e03a2c',0,.7,0), petV=('#8a5ad0',0,.7,0), reed=('#8fa04a',0,.8,0), leafcore=('#2f4f1c',0,1,0), corepink=('#a85a70',0,1,0), hedge=('#33561f',0,1,0),
    gold=('#f2bb3c',5,.24,1), brass=('#d8a83e',5,.3,1), iron=('#2a2c31',0,.5,0), steel=('#b9bfc6',5,.32,1), black=('#17181c',0,.35,0), rub=('#1f2024',0,.85,0), chrome=('#d5dade',5,.14,1), rope=('#c9a468',1,.95,0), pane=('#26435c',10,.06,0), lit=('#ffcf86',11,.12,0), cGlass=('#1c2c38',10,.05,0), glow=('#ffd89a',9,1,0), glowB=('#5ac8ff',9,1,0), glowP=('#c88aff',9,1,0), bulb=('#fff0c4',9,1,0), lampW=('#fff6dc',9,.2,0), lampR=('#c81e14',0,.2,0), lampO=('#f08a1a',0,.2,0), sign=('#ffffff',8,.6,0), pic=('#ffffff',8,.8,0),
    red=('#cc3226',0,.42,0), blue=('#2f6fb4',0,.42,0), green=('#2f7a4a',0,.45,0), teal=('#2f8f8a',0,.42,0), yellow=('#f6b81c',0,.4,0), cream=('#f4e6c4',0,.55,0), white=('#f4f1e8',0,.4,0), pink=('#f08ab0',0,.5,0), purple=('#7a4ab8',0,.45,0), orange=('#ee7a26',0,.45,0), navy=('#22365c',0,.45,0), clothR=('#cc3a30',0,.95,0), clothW=('#f6eedc',0,.95,0), clothG=('#2f8a52',0,.95,0), clothB=('#3a84c0',0,.95,0), clothY=('#f0b830',0,.95,0), clothP=('#e87aa8',0,.95,0), sail=('#efe4cc',0,.95,0), straw=('#dcb458',1,.98,0))
materials(D); world.GRID |= {'lily','petP','petW','petY','petR','petV','reed','dates','boot','rope','figG','bam','bamK','vine','glowB','glowP'}; FIELDS = []; EXT = {}
rnd = random.Random(7); smooth = lambda t: t*t*(3-2*t); S01 = lambda a, b, v: smooth(np.clip((v-a)/(b-a),0,1)); PI2 = 2*PI
# ── where everything is
def d_rect(x, z, x0, x1, z0, z1, r=0.): a = np.abs(x-(x0+x1)/2)-(x1-x0)/2+r; b = np.abs(z-(z0+z1)/2)-(z1-z0)/2+r; return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(np.maximum(a,b),0)-r
def d_line(x, z, P, w):
    d = np.full(np.shape(x), 1e9)
    for (a, b), (c, e) in zip(P, P[1:]): L = (c-a)**2+(e-b)**2; t = np.clip(((x-a)*(c-a)+(z-b)*(e-b))/L,0,1); d = np.minimum(d, np.hypot(x-a-t*(c-a), z-b-t*(e-b)))
    return d-w
def d_ell(x, z, cx, cz, rx, rz): u, v = (x-cx), (z-cz); a = np.sqrt((u/rx)**2+(v/rz)**2); b = np.sqrt((u/rx**2)**2+(v/rz**2)**2); return a*(a-1)/np.maximum(b,1e-6)
wob = lambda x, z, k=.12, a=1.6, s=8: (noise3(x*k,0*x,z*k,s)-.5)*a
PATHS = [([(0,79),(0,13),(5,3)],4.2), ([(1,15.5),(-94,15.5)],2.9), ([(-55,15),(-54.6,-18)],2.5), ([(-94,-18.2),(-18,-18.2)],2.9), ([(-27,-18),(-27,-77)],2.6), ([(-27,-42),(9,-42.4),(49,-42),(57,-41.4)],2.9), ([(9,-42),(9,-77)],2.3), ([(49,-42),(49,46)],2.7), ([(33,-18),(49,-18)],2.5), ([(49,-32.6),(94,-32.6)],2.5), ([(8,3.6),(49,4.2)],2.3), ([(49,12.6),(94,12.6)],2.5), ([(0,43),(49,43.6),(60,47.6),(94,47.6)],2.6), ([(0,58),(-48,58),(-48,15)],2.5), ([(0,58),(18,56)],4.0), ([(-55.4,-12),(-59.5,-10)],1.6), ([(-54.6,2),(-49,2)],1.6)]
EXH = dict(sav=(-92,-30,-76,-22), lion=(-23.6,6,-76,-46.4), pol=(12,46,-76,-46.4), tig=(-92,-59,-14,11.4), pan=(-50,-22,-13,11.4), farm=(-92,-52,20,75), croc=(-44,-20,41,54), out=(53,92,16.4,43.6), wood=(6,45,8,39.6))
PADS_ = [(-91,-77,-75,-62),(-46,-33,-75.4,-64),(58,93,-76,-36),(-90,-72,52.6,70),(-44,-20,20,38),(17,37,63,76),(-40,-15,62.6,76),(74,79.6,56,73),(-91,-86,24,30)] # floors of buildings
POND = [(8,-18,21.5,14.4,.75,'water'),(-62,-47,10.5,7,.95,'waterG'),(20.6,-52.4,6.6,3.8,.8,'waterI'),(38.6,-53,6.0,4.2,.9,'waterI'),(-32,47.6,9.4,4.7,.8,'waterG'),(-83,-9,5.2,3,.7,'waterG'),(-30,6.4,4.4,2.6,.5,'water'),(84,-24,4.4,2.7,.6,'water'),(27,22.6,4.4,2.6,.5,'water'),(-62,34,3.4,2.4,.4,'waterG')]
def shore(x, z): return np.minimum.reduce([d_ell(x,z,a,b,r,q)+wob(x,z,.32,1.0,8+i) for i, (a, b, r, q, _, _) in enumerate(POND)])
ISLE = (8,-18,5.6,3.8) # in the lake
def d_path(x, z): d = np.minimum.reduce([d_line(x,z,P,w) for P, w in PATHS]); return np.minimum(d, np.abs(d_ell(x,z,8,-18,26.6,19.6))-2.6)
def d_plaza(x, z): return np.minimum.reduce([d_ell(x,z,0,58,13.5,12.5), d_rect(x,z,-13,13,69,80), d_rect(x,z,16,59,49.6,61.4,1.5), d_ell(x,z,46,67,9.2,9.2), d_ell(x,z,0,-41,9,5), d_rect(x,z,-16,-13,60,66)])
def d_pad(x, z): return np.minimum.reduce([d_rect(x,z,*q) for q in PADS_])
def d_green(x, z): return d_line(x,z,[(53,-20),(60,-19),(70,-19.4),(74,-11),(67,-5),(58,-4),(56,-12),(58,-18.6)],1.6) # the way through the rainforest hall
MOUND = [(-11,28,4.6,4.6,1.5),(-11,43.6,4.,3.4,.5),(-44,-34,9,6,1.0),(-82,-36,8,7,1.1),(-70,-66,7,5,.7),(74,31,13,8,.8),(14,33,6,5,1.1),(38,12,6,4,.8),(-86,6,6,4,.8),(-38,-4,6,5,.7),(-64,44,7,6,.6),(-17,-72,6,4,.8),(47,-73,6,5,.9)]
def ground(x, z):
    x, z = np.asarray(x,'f8'), np.asarray(z,'f8'); d = np.minimum(np.minimum(d_path(x,z), d_plaza(x,z)), d_pad(x,z)); d = np.minimum(d, np.minimum(d_rect(x,z,53,93,-30,10), d_rect(x,z,60,93,49,76)) ); m = S01(.4,6.5,d)
    h = (fbm(x*.055,0*x,z*.055,3,3)-.32)*1.9*m; ins = np.maximum(np.abs(x)-X,np.abs(z)-Z)
    for cx, cz, rx, rz, hh in MOUND: h = h+hh*np.exp(-((x-cx)/rx)**2-((z-cz)/rz)**2)*S01(0,3,d)
    out = S01(.5,22,ins); h = h*(1-S01(-2,.5,ins))+out*(7.5+7*noise3(x*.03,0*x,z*.03,9))+S01(30,130,ins)*16*noise3(x*.012,0*x+3,z*.012,4)
    s = shore(x,z); dep = np.zeros_like(h)
    for i, (a, b, r, q, dp, _) in enumerate(POND): dep = np.maximum(dep, np.where(d_ell(x,z,a,b,r+3,q+3) < 0, dp, 0))
    h = np.where(s < 3, h*S01(.2,3.,s)-dep*S01(.15,-1.9,s), h); q = d_ell(x,z,*ISLE); h = np.where(q < 2.4, h+(1.15+.0*h)*S01(2.2,-1.4,q), h)
    p = d_pad(x,z); return np.where(p < 0, np.minimum(h,-.06), h)
gy = lambda x, z: float(ground(np.array([x]), np.array([z]))[0])
s_ = open(HERE+'/desert.py', encoding='utf8').read(); exec(compile(s_[s_.index('def surfg('):s_.index('def rows(')], 'desert.py', 'exec')); s_ = open(HERE+'/desert_oasis.py', encoding='utf8').read(); exec(compile(s_[:s_.index('quads([(48,-.16')], 'desert_oasis.py', 'exec')); s_ = open(HERE+'/desert_rocks.py', encoding='utf8').read(); exec(compile(s_[:s_.index('CN = soft')], 'desert_rocks.py', 'exec'))
def an(n, x, z, a=0., p=.94): fix(n, x, gy(x,z)-.02, z, a, p) # an animal on the ground, looking towards a (0 = south, pi/2 = east)
def many(names, spots, p=.94, seed=1): R = random.Random(seed); names = names.split(); [an(names[i%len(names)], q[0], q[1], q[2] if len(q) > 2 else R.uniform(-PI,PI), p) for i, q in enumerate(spots)]
# ── fences, signs, roofs, plants
yaw_ = lambda dx, dz: math.atan2(-dz,dx)
def fence(P, style, gates=(), closed=True, h=1.2): # P corners; gates = (side, metres from its start, width)
    P = list(P)+([P[0]] if closed else [])
    for i, ((a, b), (c, e)) in enumerate(zip(P, P[1:])):
        L = math.hypot(c-a,e-b); dx, dz = (c-a)/L, (e-b)/L; cuts = [(0.,L)]
        for k, t, w in gates:
            if k == i: cuts = [q for u, v in cuts for q in ((u,min(v,t-w/2)),(max(u,t+w/2),v)) if q[1]-q[0] > .3]; [gatepost(a+dx*u,b+dz*u,style) for u in (t-w/2,t+w/2)]
        for u, v in cuts:
            n = max(1, round((v-u)/2.4)); pts = [(a+dx*(u+(v-u)*j/n), b+dz*(u+(v-u)*j/n)) for j in range(n+1)]; ys = [gy(*p) for p in pts]
            for j, (p, y) in enumerate(zip(pts, ys)): post(p[0],y,p[1],style,h)
            for (p, y), (q, w) in zip(zip(pts,ys), list(zip(pts,ys))[1:]): span(p,y,q,w,style,h,yaw_(dx,dz)); y0, y1 = min(y,w)-.4, max(y,w)+h; tilted(((p[0]+q[0])/2,(y0+y1)/2,(p[1]+q[1])/2),(math.hypot(q[0]-p[0],q[1]-p[1]),y1-y0,.22),(0,yaw_(dx,dz),0))
def gatepost(x, z, s): y = gy(x,z); rod((x,y-.3,z),(x,y+1.9,z),.15,'darkY' if s != 'pad' else 'whiteY',9); sphere(.21,x,y+1.95,z,'woodX' if s != 'pad' else 'red',n=10); solid(x-.15,x+.15,y-.3,y+2.,z-.15,z+.15)
def post(x, y, z, s, h):
    if s == 'log': rod((x,y-.3,z),(x,y+h+.08,z),.115,'bark',8,.10)
    elif s == 'glass': bx(x-.13,x+.13,y-.3,y+h+.06,z-.13,z+.13,'stoneD',.03,False)
    elif s == 'bam': rod((x,y-.3,z),(x,y+h+.1,z),.085,'bamK',7)
    elif s == 'pad': bx(x-.08,x+.08,y-.3,y+h+.06,z-.08,z+.08,'whiteY',.02,False)
    elif s == 'iron': rod((x,y-.3,z),(x,y+h+.1,z),.055,'iron',7); sphere(.085,x,y+h+.14,z,'iron',n=8)
    elif s == 'rope': rod((x,y-.3,z),(x,y+h-.1,z),.12,'darkY',9,.13); rod((x,y+h-.34,z),(x,y+h-.22,z),.15,'rope',9)
def span(p, y, q, w, s, h, a):
    mx, my, mz = (p[0]+q[0])/2, (y+w)/2, (p[1]+q[1])/2; L = math.hypot(q[0]-p[0],q[1]-p[1]); at = lambda t, k: (p[0]+(q[0]-p[0])*t, y+(w-y)*t+k, p[1]+(q[1]-p[1])*t); tl = math.atan2(w-y,L)
    if s == 'log': [rod(at(-.03,k),at(1.03,k+.03),.07,'bark',7) for k in (h*.40,h*.84)]
    elif s == 'glass': tb((mx,my+.02,mz),(L,.72,.34),(0,a,tl),'stoneD',.03,False); quads([at(.05,.38),at(.95,.38),at(.95,h-.03),at(.05,h-.03)],[(0,1,2,3)],'pane',glass=True); rod(at(0,h),at(1,h),.045,'steel',6)
    elif s == 'bam': n = max(2,int(L/.27)); [rod(at((j+.5)/n,-.1),at((j+.5)/n,h-.05+.12*((j*7)%3)/2),.055,('bam','bamK')[j%4 == 0],6) for j in range(n)]; [rod(at(0,k),at(1,k),.04,'rope',5) for k in (h*.3,h*.78)]
    elif s == 'pad': [tb((mx,my+k,mz),(L,.19,.05),(0,a,tl),'whiteX',.0,False) for k in (h*.30,h*.62,h*.94)]
    elif s == 'iron': [rod(at(0,k),at(1,k),.028,'iron',5) for k in (.14,h*.96)]; n = max(2,int(L/.30)); [rod(at((j+.5)/n,.1),at((j+.5)/n,h),.016,'iron',4) for j in range(n)]
    elif s == 'rope': [wire([at(0,k),at(.5,k-.16),at(1,k)],.05,'rope',6,4) for k in (h*.42,h*.80)]
def face(n, x, y, z, a, w=None, h=None, m='sign', lean=0.): # a picture that looks towards a
    r = SIGNS[n]; h = h or w/r[4]; w = w or h*r[4]; ux, uz = math.cos(a), -math.sin(a); nx, nz = math.sin(a), math.cos(a); p = lambda s, t: (x+ux*w/2*s-nx*h/2*t*math.sin(lean), y+h/2*t*math.cos(lean), z+uz*w/2*s-nz*h/2*t*math.sin(lean)); quads([p(-1,-1),p(1,-1),p(1,1),p(-1,1)],[(0,1,2,3)],m,uv=[(r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3])]); return w, h
def board(n, x, z, a, w=4.6, y=2.6, both=True, legs=True, y0=None, tm='darkX'): # a name board on two logs
    b = gy(x,z) if y0 is None else y0; h = w/SIGNS[n][4]; nx, nz, ux, uz = math.sin(a), math.cos(a), math.cos(a), -math.sin(a); tb((x,b+y,z),(w+.24,h+.24,.16),(0,a,0),tm,.03,legs); face(n,x+nx*.09,b+y,z+nz*.09,a,w); both and face(n,x-nx*.09,b+y,z-nz*.09,a+PI,w)
    if legs:
        for s in (-1,1): X_, Z_ = x+ux*s*(w/2+.08), z+uz*s*(w/2+.08); rod((X_,b-.3,Z_),(X_,b+y+h/2+.34,Z_),.15,'bark',9,.12); solid(X_-.14,X_+.14,b-.3,b+y+h/2+.3,Z_-.14,Z_+.14); [rod((X_,b+y+h/2+.02,Z_),(X_,b+y+h/2+.14,Z_),.17,'rope',9)]
def panel_(n, x, z, a, w=1.9): # what lives here: a sloping board
    b = gy(x,z); nx, nz, ux, uz = math.sin(a), math.cos(a), math.cos(a), -math.sin(a); h = w/SIGNS[n][4]; [rod((x+ux*s*w*.36-nx*.1,b-.2,z+uz*s*w*.36-nz*.1),(x+ux*s*w*.36-nx*.1,b+1.12,z+uz*s*w*.36-nz*.1),.07,'darkY',7) for s in (-1,1)]; tb((x,b+1.2,z),(w+.14,h+.14,.09),(0,0,0) if False else (0,a,0),'darkX',.02,True) if False else None
    q = rbox((w+.14,h+.14,.09),'darkX',.02); K = Matrix(((1,0,0),(0,0,-1),(0,1,0))); R3 = Matrix.Rotation(a,3,'Y')@Matrix.Rotation(-.7,3,'X'); q.data.transform((K@R3@K.transposed()).to_4x4()); q.location = g(x,b+1.22,z); OB.append(q); face(n,x+nx*.045*math.cos(.7),b+1.22+.052,z+nz*.045*math.cos(.7),a,w,None,'sign',.7); solid(x-.5,x+.5,b,b+1.25,z-.5,z+.5) if False else tilted((x,b+.65,z),(w,1.3,.5),(0,a,0))
def pointer(x, z, L): # a pole full of arrows: (sign, direction it points to)
    b = gy(x,z); rod((x,b-.3,z),(x,b+4.6,z),.13,'darkY',10,.10); sphere(.2,x,b+4.7,z,'gold',n=12); solid(x-.15,x+.15,b,b+4.6,z-.15,z+.15)
    for i, (n, d) in enumerate(L):
        y = b+4.2-i*.56; w, h = 1.96, .49; dx, dz = math.sin(d), math.cos(d); cx, cz = x+dx*.95, z+dz*.95; a = d-PI/2; tb((cx,y,cz),(w+.06,h+.05,.08),(0,a,0),'woodX',.02,False); 
        for s in (1,): face(n,cx+math.sin(a)*.045,y,cz+math.cos(a)*.045,a,w)
        r = SIGNS[n]; ux, uz = math.cos(a), -math.sin(a); e = -.045; p = lambda s, t: (cx+math.sin(a)*e+ux*w/2*s, y+h/2*t, cz+math.cos(a)*e+uz*w/2*s); quads([p(1,-1),p(-1,-1),p(-1,1),p(1,1)],[(0,1,2,3)],'woodX')
def gable(x0, x1, z0, z1, y, rise, m, ax='x', over=.7, gm=None, t=.2): # a pitched roof, ridge along ax
    A = (x1-x0) if ax == 'z' else (z1-z0); B = (z1-z0) if ax == 'z' else (x1-x0); a = math.atan2(rise,A/2); w = A/2+over; mx, mz = (x0+x1)/2, (z0+z1)/2
    for s in (-1,1): c = (mx+s*w/2,y+rise-w/2*math.tan(a),mz) if ax == 'z' else (mx,y+rise-w/2*math.tan(a),mz+s*w/2); tb((c[0],c[1]+t/2,c[2]),(w/math.cos(a),t,B+2*over) if ax == 'z' else (B+2*over,t,w/math.cos(a)),(0,0,-s*a) if ax == 'z' else (s*a,0,0),m,.02)
    e = [(x0,y,z1),(x1,y,z1),(mx,y+rise,z1)] if ax == 'z' else [(x1,y,z1),(x1,y,z0),(x1,y+rise,mz)]; f = [(x1,y,z0),(x0,y,z0),(mx,y+rise,z0)] if ax == 'z' else [(x0,y,z0),(x0,y,z1),(x0,y+rise,mz)]; gm and [quads(q,[(0,1,2)],gm) for q in (e,f)]
def conical(x, z, y, r, h, ms, n=16, over=0., drop=.35): # a tent roof in stripes, with a scalloped edge
    for i in range(n): a, b = i*PI2/n, (i+1)*PI2/n; m = ms[i%len(ms)]; p = lambda q, k, yy: (x+math.cos(q)*r*k,yy,z+math.sin(q)*r*k); ys = lambda k: y+h*(1-k)**1.25; [quads([p(a,k,ys(k)),p(a,k2,ys(k2)),p(b,k2,ys(k2)),p(b,k,ys(k))],[(0,3,2,1),(0,1,2,3)],m) for k, k2 in ((.02,.3),(.3,.62),(.62,1))]; quads([p(a,1,y),p(b,1,y),p(b,1,y-drop*.6),p((a+b)/2,1,y-drop),p(a,1,y-drop*.6)],[(0,1,2,3,4),(4,3,2,1,0)],m)
def cylsolid(x, z, r, y0, y1, n=3): # a round thing made of a few turned boxes
    for i in range(n): a = i*PI/n; tilted((x,(y0+y1)/2,z),(2*r*math.cos(PI/2/n),y1-y0,2*r*math.sin(PI/2/n)),(0,a,0))
def acacia(x, z, h=7., r=4.2, seed=1): # flat top
    R = random.Random(seed); y = gy(x,z); lx, lz = R.uniform(-.7,.7), R.uniform(-.7,.7); wire([(x,y-.3,z),(x+lx*.3,y+h*.3,z+lz*.3),(x+lx,y+h*.62,z+lz)],[.42,.28,.22],'bark',9,3); B = []
    for i in range(6): a = i*PI2/6+R.random()*.7; q = r*R.uniform(.42,.7) if i else 0; e = (x+lx+math.cos(a)*q,y+h*R.uniform(.88,1.0),z+lz+math.sin(a)*q); wire([(x+lx*.8,y+h*.52,z+lz*.8),(x+lx+math.cos(a)*q*.55,y+h*.74,z+lz+math.sin(a)*q*.55),e],[.16,.12,.06],'bark',6,3); B.append((*e,r*R.uniform(.46,.62)))
    foliage(B,130,1.0,(0,4)[seed%3 == 0],seed,.34,.80); solid(x-.3,x+.3,y,y+h*.6,z-.3,z+.3); [solid(b[0]-b[3]*.7,b[0]+b[3]*.7,b[1]-b[3]*.2,b[1]+b[3]*.27,b[2]-b[3]*.7,b[2]+b[3]*.7) for b in B[:4]]
def pine(x, z, h=9., r=2.4, seed=1, y=None, n=78, col=True): # a conifer; the ones people walk under have a bare trunk
    lo = .30 if col else .12
    R = random.Random(seed); y = gy(x,z) if y is None else y; rod((x,y-.3,z),(x,y+h*.9,z),.26,'bark',8,.05); OB.append(geo.rod(g(x,y+h*(lo+.02),z),g(x,y+h*.98,z),r*.62,'leafcore',9,.05))
    for i in range(n): t = ((i+.5)/n)**.8; a = i*2.39996+R.random()*.4; q = r*(1-t)*R.uniform(.80,1.06)+.12; d = Vector((math.cos(a),0,math.sin(a))); p = Vector((x,y+h*lo+h*(.98-lo)*t,z))+d*q; nn = (d*.8+Vector((0,.62,0))).normalized(); up = (d*.75+Vector((0,-.55,0))).normalized(); s = r*.40*(1.15-.62*t); w = Vector((-d.z,R.uniform(-.2,.2),d.x)).normalized(); LEAF.append((p,w*s*1.15,up*s,nn,2,R.random(),min(1,.2+t*.6)))
    if col: solid(x-.3,x+.3,y,y+h*.75,z-.3,z+.3)
def bamboo(x, z, n=9, h=6., seed=1, r=.9, y=None):
    R = random.Random(seed); y = gy(x,z) if y is None else y
    for i in range(n):
        a, q = R.random()*PI2, r*math.sqrt(R.random()); hh = h*R.uniform(.7,1.1); X_, Z_ = x+math.cos(a)*q, z+math.sin(a)*q; lx, lz = math.cos(a)*hh*.09, math.sin(a)*hh*.09; wire([(X_,y-.2,Z_),(X_+lx*.3,y+hh*.55,Z_+lz*.3),(X_+lx,y+hh,Z_+lz)],[.075,.06,.03],('bam','bamK')[i%3 == 0],6,2)
        for k in range(11): t = .30+.70*(k+R.random())/11; b = R.random()*PI2; d = Vector((math.cos(b),R.uniform(-.1,.35),math.sin(b))); p = Vector((X_+lx*t*t,y+hh*t,Z_+lz*t*t)); e = p+d*R.uniform(.5,.95); m = p.lerp(e,.5)+Vector((0,.10,0)); leafq(p,m,.02,.085,Vector((0,1,0)),1,R.random(),.2,.6); leafq(m,e,.085,.0,Vector((0,1,0)),1,R.random(),.6,1.)
    solid(x-r*.5,x+r*.5,y,y+h*.7,z-r*.5,z+r*.5)
def broad(x, z, n=9, l=2.0, seed=1, hue=1, y=None, w=.34, stem=.6): # banana, fern, and other big leaves
    R = random.Random(seed); y = gy(x,z) if y is None else y
    for i in range(n):
        a = i*2.39996+R.random()*.5; d = Vector((math.cos(a),0,math.sin(a))); s = Vector((-d.z,0,d.x)); L = l*R.uniform(.7,1.1); P = []; q = Vector((x,y+stem*R.uniform(.7,1.),z)); e = R.uniform(.9,1.25)
        for k in range(6): P.append(q.copy()); q = q+(d*math.cos(e)+Vector((0,math.sin(e),0)))*L/5; e -= .42
        ws = [.04,.75,1.,.92,.6,.02]
        for k in range(5):
            for sg in (-1,1): c = (P[k+1]-P[k]).normalized(); nn = c.cross(s).normalized(); nn = nn if nn.y > 0 else -nn; W0, W1 = w*ws[k]*L/2, w*ws[k+1]*L/2; dr = Vector((0,-.28,0)); LEAFQ.append(([P[k],P[k]+(s*sg+dr)*W0,P[k+1]+(s*sg+dr)*W1,P[k+1]],[(nn+s*sg*.3).normalized()]*4,hue,[(R.random(),.2+k*.12)]*4,0.))
        rod((x,y-.1,z),(x,y+stem*.7,z),.09 if stem > .3 else .03,'figG',6,.05) if i == 0 else None
def flowers(x0, x1, z0, z1, n=40, seed=1, y=None, cols=('petP','petY','petR','petW','petV')):
    R = random.Random(seed)
    for i in range(n): x, z = R.uniform(x0,x1), R.uniform(z0,z1); b = gy(x,z) if y is None else y; h = R.uniform(.28,.6); m = cols[i%len(cols)]; rod((x,b-.05,z),(x,b+h,z),.014,'figG',4); [sphere(.058,x+math.cos(a)*.075,b+h,z+math.sin(a)*.075,m,(1,.45,1),6) for a in [k*PI2/5 for k in range(5)]]; sphere(.05,x,b+h+.02,z,'petY' if m != 'petY' else 'boot',n=6); i%3 == 0 and tuft(x,z,5,.42,1,seed*50+i,b,.12)
BOU = {}
def rocks(L, m='rock', col=.42): # (x, z, size 1.1..2.7, turn)
    for x, z, r, a in L: k = min((1.2,1.7,2.3,2.9), key=lambda v: abs(v-r)); q = BOU.setdefault(k, boulder(int(k*10),k)); put(q,m,(x,gy(x,z)-.25*k**.5,z),a,.22,col)
def pond_water(cx, cz, rx, rz, m, y=-.15): # squares of water wherever the ground is below it
    ax, az = np.meshgrid(np.arange(cx-rx-2,cx+rx+2,1.0),np.arange(cz-rz-2,cz+rz+2,1.0),indexing='ij'); wet = np.minimum.reduce([ground(ax+i,az+j) for i in (0,.5,1) for j in (0,.5,1)]) < y; quads([p for a, b, w in zip(ax.ravel(),az.ravel(),wet.ravel()) if w for p in ((a,y,b+1),(a+1,y,b+1),(a+1,y,b),(a,y,b))],[tuple(range(i*4,i*4+4)) for i in range(int(wet.sum()))],m)
def lamp(x, z, h=4.6): # an old lantern on a post
    y = gy(x,z); turned([(0,0),(.26,0),(.26,.16),(.15,.34),(.09,.6),(.075,h),(0,h)],x,y,z,'green',12); turned([(0,0),(.13,.02),(.21,.5),(.25,.56),(.05,.82),(0,.86)],x,y+h,z,'iron',10); sphere(.15,x,y+h+.27,z,'bulb',n=10); solid(x-.12,x+.12,y,y+h+.8,z-.12,z+.12)
def flag(x, z, h, m, y=None): y = gy(x,z) if y is None else y; rod((x,y,z),(x,y+h,z),.06,'steel',7); sphere(.1,x,y+h,z,'gold',n=8); V_ = [(x+.05+i*.42,y+h-.12-.05*math.sin(i*1.3),z+.16*math.sin(i*1.5)) for i in range(6)]; quads([q for p in V_ for q in (p,(p[0],p[1]-1.05,p[2]))],[f for i in range(5) for f in ((2*i+1,2*i+3,2*i+2,2*i),(2*i,2*i+2,2*i+3,2*i+1))],m)
def bunting(a, b, sag=.6, n=12, cols=('clothR','clothY','clothB','clothG','clothP')):
    P = [(a[0]+(b[0]-a[0])*t,a[1]+(b[1]-a[1])*t-sag*4*t*(1-t),a[2]+(b[2]-a[2])*t) for t in [i/n for i in range(n+1)]]; wire(P,.02,'rope',4,1)
    for i in range(n): p, q = P[i], P[i+1]; e = lambda t: tuple(p[k]+(q[k]-p[k])*t for k in range(3)); m = e(.5); quads([e(.15),e(.85),(m[0],m[1]-.42,m[2])],[(0,1,2),(2,1,0)],cols[i%len(cols)])
def bed(x0, x1, z0, z1, h=.34, seed=1, n=None, cols=('petP','petY','petR','petW','petV'), hd=False): # a flower bed with a stone rim
    y = gy((x0+x1)/2,(z0+z1)/2); [bx(*q[:2],y-.2,y+h,*q[2:],'stone',.04) for q in ((x0,x1,z0,z0+.24),(x0,x1,z1-.24,z1),(x0,x0+.24,z0+.24,z1-.24),(x1-.24,x1,z0+.24,z1-.24))]; bx(x0+.24,x1-.24,y-.2,y+h-.08,z0+.24,z1-.24,'soil',0); flowers(x0+.4,x1-.4,z0+.4,z1-.4,n or int((x1-x0)*(z1-z0)*5),seed,y+h-.08,cols)
PART = os.environ.get('ZOO','').split() # only some parts, for a quick look
for part_ in 'wild halls south town ends'.split():
    if PART and part_ not in PART+['ends']: continue
    exec(compile(open(HERE+'/zoo_%s.py' % part_, encoding='utf8').read(), 'zoo_%s.py' % part_, 'exec')); print('part', part_, len(OB), len(SOL), sum(len(getattr(o,'lv',())) if hasattr(o,'lv') else 0 for o in OB), round(time.time()-T0))
