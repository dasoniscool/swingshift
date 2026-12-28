# Shared by the street and the garden. Game coordinates: x right, y up, z towards the south; 1.5 game metres = 1 real metre, so players are life size.
# Every solid also goes into the collision list. finish() unwraps everything for the baked light and writes <map>.blend + <map>.json.
import bpy, os, sys, json, math, random, time, functools; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kitchen')
bpy.ops.wm.read_factory_settings(use_empty=True)
import mats; from mats import *; import numpy as np; import geo; from geo import Geo, rbox, ball, turned as spin
HERE = os.path.dirname(os.path.abspath(__file__)); T0 = time.time(); print = functools.partial(print, flush=True); g = lambda x, y, z: Vector((x, -z, y)); SIGNS = json.load(open(HERE+'/labels/_signs.json'))
LEAFQ = []; LEAFU = []; CAPS = {}; SOL = [] # LEAFU: leaf sheets with a picture of their own; CAPS: materials whose boxes become something else (snow with round edges)
SOL = []; SURF = []; LAMPS = []; LEAF = []; FIX = []; PADS = []; MATS = {}; names = []; CORES = []
class Shelf(list):
    def append(self, o): super().append(o); isinstance(o, Geo) or o.users_collection and [c.objects.unlink(o) for c in o.users_collection]
OB = Shelf(); GL = Shelf(); KEEP = Shelf()
# kinds: 0 paint 1 wood 2 brick 3 paving 4 asphalt 5 metal 6 road paint 7 grass 8 sign 9 glow 10 window 11 lit window 12 stone 13 plaster 14 roof 15 water 16 gravel 17 gingham 18 cobbles 19 floor tiles 20 bark 21 corrugated
def materials(d):
    for n, v in d.items():
        MATS[n] = v; names.append(n); pm(n, lambda t, c=v[0]: c, max(v[2],.3), 0)
        if v[1] == 9: b = M[n].node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value = rgba(v[0]); b.inputs['Emission Strength'].default_value = 5
BASE = dict(brickR=('#a8503a',2,.9,0), brickB=('#7a3f30',2,.9,0), brickO=('#c4714a',2,.9,0), brickT=('#c9a678',2,.9,0), brickG=('#8d8f8c',2,.9,0), plC=('#e8d3a8',13,.95,0), plG=('#a9c2a0',13,.95,0), plB=('#9db9c9',13,.95,0), plP=('#dba48e',13,.95,0), plO=('#d98a4e',13,.95,0), stone=('#cfc4ae',12,.85,0), stoneD=('#a39a8a',12,.88,0), curb=('#bdb6a8',12,.9,0), pave=('#a07a68',3,.8,0), paveG=('#a8a49a',3,.85,0), asph=('#4a4c52',4,.93,0), cobble=('#8f8478',18,.85,0), line=('#f0ede2',6,.8,0), liney=('#f0b824',6,.8,0), grass=('#5f9a34',7,.95,0), dirt=('#9a7850',16,.98,0), gravel=('#c9b48c',16,.98,0),
    trimW=('#f3ecdc',0,.5,0), trimD=('#4a3a30',0,.5,0), woodX=('#a8703e',1,.6,0), woodY=('#a8703e',1,.6,0), woodZ=('#a8703e',1,.6,0), darkX=('#6a4228',1,.55,0), darkY=('#6a4228',1,.55,0), darkZ=('#6a4228',1,.55,0), greyX=('#8a8176',1,.8,0), greyY=('#8a8176',1,.8,0), greyZ=('#8a8176',1,.8,0), iron=('#2a2c31',0,.5,0), steel=('#b9bfc6',5,.32,1), brass=('#d8a83e',5,.3,1), copper=('#6fae9a',5,.6,0), rub=('#1f2024',0,.85,0), sign=('#ffffff',8,.55,0), glow=('#ffd89a',9,1,0), bulb=('#fff0c4',9,1,0), pane=('#26435c',10,.06,0), lit=('#ffcf86',11,.12,0), roof=('#5b5a60',14,.95,0), roofR=('#a8492e',14,.9,0), water=('#4fb0c9',15,.05,0), checkR=('#d83a34',17,.95,0), tileW=('#e9e3d4',19,.3,0), tileB=('#3f6f86',19,.3,0), corr=('#9aa3a8',21,.5,0), corrB=('#3a6f9a',21,.5,0), grassF=('#5f9a34',7,.95,0), roofT=('#b04a30',22,.85,0), roofS=('#6f7f86',22,.9,0), mintY=('#8fc4ae',1,.6,0), whiteY=('#f1ede0',1,.55,0), whiteX=('#f1ede0',1,.55,0), whiteZ=('#f1ede0',1,.55,0), sand=('#e6cf94',16,.98,0), checkB=('#3a78c8',17,.95,0), sky1=('#9fc8e8',0,.6,0), lily=('#4f9a3a',0,.6,0), petW=('#ffffff',0,.7,0), petY=('#ffcf2e',0,.7,0), petR=('#e8402f',0,.7,0), petP=('#f27fb4',0,.7,0), petV=('#8f62d8',0,.7,0), petB=('#4f8ae8',0,.7,0), stem=('#4f8a2c',0,.8,0), bark=('#94694a',20,.95,0), corepink=('#b8607c',0,1,0), leafcore=('#3a7022',0,1,0), hedge=('#3a6e24',0,1,0),
    red=('#c4322a',0,.42,0), blue=('#2f6fb4',0,.42,0), green=('#2f6f4a',0,.45,0), teal=('#2f8f8a',0,.42,0), yellow=('#f2b21c',0,.4,0), cream=('#f0e2c0',0,.55,0), white=('#f4f1e8',0,.4,0), black=('#17181c',0,.35,0), pink=('#e88aa4',0,.5,0), plum=('#6a2f58',0,.45,0), navy=('#22365c',0,.45,0), orange=('#e8742a',0,.45,0), clothR=('#c83a30',0,.95,0), clothW=('#f3ead8',0,.95,0), clothG=('#2f7a52',0,.95,0), clothB=('#3a78ac',0,.95,0), clothY=('#e8b030',0,.95,0),
    cTaxi=('#f2ab14',0,.2,0), cRed=('#c22a22',0,.2,0), cBlue=('#2f6aa8',0,.2,0), cMint=('#8ecbb4',0,.2,0), cWhite=('#efece2',0,.22,0), cGreen=('#3f7a4a',0,.2,0), cGlass=('#1c2c38',10,.05,0), chrome=('#d5dade',5,.14,1), lampW=('#fff6dc',9,.2,0), lampR=('#c81e14',0,.2,0), lampO=('#f08a1a',0,.2,0), tR=('#ff3a24',9,.2,0), tY=('#5a4210',0,.3,0), tG=('#0f4a22',0,.3,0))
def solid(x0, x1, y0, y1, z0, z1, **k): SOL.append(dict(b=[round(float(v),3) for v in (min(x0,x1),max(x0,x1),y0,y1,min(z0,z1),max(z0,z1))], **k))
def tilted(p, s, r): # a turned box: centre, size, rotation (game axes)
    e = Matrix.Rotation(r[2],3,'Z'); m = Matrix.Rotation(r[0],3,'X')@Matrix.Rotation(r[1],3,'Y')@e; h = [sum(abs(m[i][k])*s[k]/2 for k in range(3)) for i in range(3)]; SOL.append(dict(p=[round(v,3) for v in p], s=[round(v,3) for v in s], r=[round(v,4) for v in r], a=[round(v,3) for q in range(3) for v in (p[q]-h[q], p[q]+h[q])]))
def bx(x0, x1, y0, y1, z0, z1, m, b=.03, s=True, seg=1):
    if m in CAPS and y1-y0 < 1.2: CAPS['box'](min(x0,x1), max(x0,x1), y0, y1, min(z0,z1), max(z0,z1), m); s and solid(x0, x1, y0, y1, z0, z1); return
    x0, x1, z0, z1 = min(x0,x1), max(x0,x1), min(z0,z1), max(z0,z1); b = 0 if y0 > 5.3 or min(x1-x0,y1-y0,z1-z0) < .1 or max(x1-x0,y1-y0,z1-z0) < .3 else b; o = rbox((x1-x0, y1-y0, z1-z0), m, b, seg); o.location = g((x0+x1)/2, (y0+y1)/2, (z0+z1)/2); OB.append(o)
    if s: solid(x0, x1, y0, y1, z0, z1)
    return o
def tb(p, s, r, m, b=.03, sol=True, ramp=True): # turned box, r = rotation in game axes
    if m in CAPS and s[1] < 1.2: CAPS['slab'](p, s, r, m); sol and tilted(p, s, r); return
    o = rbox(s, m, b); R = Matrix.Rotation(r[0],3,'X')@Matrix.Rotation(r[1],3,'Y')@Matrix.Rotation(r[2],3,'Z'); K = Matrix(((1,0,0),(0,0,-1),(0,1,0))); o.data.transform((K@R@K.transposed()).to_4x4()); o.location = g(*p); OB.append(o)
    if sol: tilted(p, s, r)
    return o
def add(o, s=None): OB.append(o); s and solid(*s); return o
def rod(a, b, r, m, n=10, r2=None): return add(geo.rod(g(*a), g(*b), r, m, n, r if r2 is None else r2))
def wire(pts, r, m, n=10, sub=5):
    P = [g(*p) for p in pts]; S = []; up = Vector((.013,.02,1)).normalized()
    for i, p in enumerate(P): d = (P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); x = d.cross(up if abs(d.dot(up)) < .95 else Vector((1,.01,0))).normalized(); q = r[i] if isinstance(r, (list,tuple)) else r; S.append((p, (q, q), x, x.cross(d).normalized()))
    for i in range(1, len(S)):
        if S[i][2].dot(S[i-1][2]) < 0: c, q, x, y = S[i]; S[i] = (c, q, -x, -y)
    return add(loft(S, m, n, sub))
def turned(pr, x, y, z, m, n=28): return add(spin(pr, x, y, z, m, n))
def sphere(r, x, y, z, m, sc=(1,1,1), n=14): o = ball(r, (0,0,0), m, (sc[0],sc[2],sc[1]), n); o.location = g(x,y,z); return add(o)
def quads(vs, fs, m, mids=None, uv=None, glass=False): # raw faces, seen from the side they wind around
    o = Geo([(x,-z,y) for x, y, z in vs], fs, m, mids, None, uv); (GL if glass else OB).append(o); return o
def flat(x0, x1, z0, z1, y, m, cut=None): # a piece of ground; cut = holes [(x0,x1,z0,z1)]
    X = sorted({x0, x1, *[min(max(c[i],x0),x1) for c in cut or [] for i in (0,1)]}); Z = sorted({z0, z1, *[min(max(c[i],z0),z1) for c in cut or [] for i in (2,3)]}); vs, fs, ix = [], [], {}
    def v(x, z):
        if (x,z) not in ix: ix[(x,z)] = len(vs); vs.append((x,y,z))
        return ix[(x,z)]
    for a, b in zip(X, X[1:]):
        for c, d in zip(Z, Z[1:]):
            mx, mz = (a+b)/2, (c+d)/2
            if any(h[0] < mx < h[1] and h[2] < mz < h[3] for h in cut or []): continue
            fs.append((v(a,d), v(b,d), v(b,c), v(a,c)))
    return quads(vs, fs, m)
def surf(name, y, x0, x1, z0, z1, h=99): SURF.append(dict(n=name, y=round(y,3), r=[round(v,2) for v in (x0,x1,z0,z1)], h=h))
def fix(n, x, y, z, a=0., p=1.): FIX.append([n, round(x,3), round(y,3), round(z,3), round(a,3), p]) # a prop with a place of its own; p = how often it is there
# ── sides of buildings: (left edge, along, outwards) seen from outside
class Side:
    def __init__(s, k, x0, x1, z0, z1): s.k = k; s.O, s.U, s.N, s.W = dict(s=((x0,z1),(1,0),(0,1),x1-x0), n=((x1,z0),(-1,0),(0,-1),x1-x0), e=((x1,z1),(0,-1),(1,0),z1-z0), w=((x0,z0),(0,1),(-1,0),z1-z0))[k]
    def p(s, u, y, d=0.): return (s.O[0]+s.U[0]*u+s.N[0]*d, y, s.O[1]+s.U[1]*u+s.N[1]*d)
    def bx(s, u0, u1, y0, y1, d0, d1, m, b=.03, sol=False): a, c = s.p(u0,0,d0), s.p(u1,0,d1); return bx(a[0], c[0], y0, y1, a[2], c[2], m, b, sol)
    def solid(s, u0, u1, y0, y1, d0, d1): a, c = s.p(u0,0,d0), s.p(u1,0,d1); solid(a[0], c[0], y0, y1, a[2], c[2])
    def quad(s, u0, u1, y0, y1, d, m, **k): return quads([s.p(u0,y0,d), s.p(u1,y0,d), s.p(u1,y1,d), s.p(u0,y1,d)], [(0,1,2,3)], m, **k)
    def sign(s, n, u, y, h, d=.08, w=None, box_=.10, frame='trimD'): # a painted board from the sheet, centred at u, y
        r = SIGNS[n]; w = w or h*r[4]; s.quad(u-w/2, u+w/2, y-h/2, y+h/2, d+box_+.005, 'sign', uv=[(r[0],r[1]),(r[2],r[1]),(r[2],r[3]),(r[0],r[3])]); s.bx(u-w/2-.05, u+w/2+.05, y-h/2-.05, y+h/2+.05, d, d+box_, frame, .02)
    def rod(s, a, b, r, m, n=8): return rod(s.p(*a), s.p(*b), r, m, n)
def wall(s, y0, y1, m, holes=(), d=0., u0=0., u1=None, deep=.32, reveal=None, back=False): # one wall face with recessed holes [(u0,u1,y0,y1,pane material or None)]
    if CAPS and s.k in 'ew' and m[-1] == 'X' and m[:-1]+'Z' in MATS: m = m[:-1]+'Z' # boards run along the wall
    u1 = s.W if u1 is None else u1; X = sorted({u0,u1,*[q[i] for q in holes for i in (0,1)]}); Y = sorted({y0,y1,*[q[i] for q in holes for i in (2,3)]}); vs, fs, mi, ix = [], [], [], {}; ms = [m]
    def v(u, y, e=0.):
        k = (round(u,4), round(y,4), round(e,4))
        if k not in ix: ix[k] = len(vs); vs.append(s.p(u, y, d-e))
        return ix[k]
    def mat_(n):
        if n not in ms: ms.append(n)
        return ms.index(n)
    F = lambda a, b, c, e: (a,b,c,e)[::-1] if back else (a,b,c,e)
    for a, b in zip(X, X[1:]):
        for c, e in zip(Y, Y[1:]):
            mu, my = (a+b)/2, (c+e)/2
            if any(q[0] < mu < q[1] and q[2] < my < q[3] for q in holes): continue
            fs.append(F(v(a,c), v(b,c), v(b,e), v(a,e))); mi.append(0)
    rm = mat_(reveal or m)
    for q in holes:
        a, b, c, e, pn = q; k = len(vs); vs += [s.p(a,c,d), s.p(b,c,d), s.p(b,e,d), s.p(a,e,d), s.p(a,c,d-deep), s.p(b,c,d-deep), s.p(b,e,d-deep), s.p(a,e,d-deep)]
        for f in ((0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): fs.append(F(*[k+i for i in f])); mi.append(rm)
        if pn: fs.append(F(k+4,k+5,k+6,k+7)); mi.append(mat_(pn))
    return quads(vs, fs, ms, mi)
def window(s, u, y, w, h, trim='trimW', style=0, d=0., deep=.32): # everything round one window hole
    a, b = u-w/2, u+w/2; f = .11
    s.bx(a-.16, b+.16, y-.16, y+.02, d-.05, d+.24, trim, .03); 
    if style == 0: s.bx(a-.2, b+.2, y+h, y+h+.30, d-.02, d+.13, trim, .03); s.bx(u-.18, u+.18, y+h-.02, y+h+.40, d, d+.19, trim, .03)
    elif style == 1: s.bx(a-.22, b+.22, y+h, y+h+.18, d-.02, d+.22, trim, .03); s.bx(a-.12, a, y, y+h, d-.02, d+.07, trim, .02); s.bx(b, b+.12, y, y+h, d-.02, d+.07, trim, .02)
    elif style == 2: s.bx(a-.62, a-.06, y+.02, y+h, d, d+.08, 'teal' if trim == 'trimW' else 'green', .02); s.bx(b+.06, b+.62, y+.02, y+h, d, d+.08, 'teal' if trim == 'trimW' else 'green', .02)
    e = d-deep; z0, z1 = e+.01, e+.12
    for q in ((a,b,y,y+f),(a,b,y+h-f,y+h),(a,a+f,y,y+h),(b-f,b,y,y+h),(a,b,y+h*.5-.05,y+h*.5+.05),(u-.035,u+.035,y,y+h)): s.bx(*q, z0, z1 if q[0] != u-.035 else z1-.03, trim, 0)
def awning(s, u0, u1, y, out, a, b, drop=.95, n=None): # striped cloth over a shop window
    n = n or max(4, int((u1-u0)/.62)); n += 1-n%2; w = (u1-u0)/n
    for i in range(n):
        p, q = u0+i*w, u0+(i+1)*w; m = a if i%2 == 0 else b; vs = [s.p(p,y,.04), s.p(q,y,.04), s.p(q,y-drop,out), s.p(p,y-drop,out), s.p(q,y-drop-.34,out+.01), s.p(p,y-drop-.34,out+.01)]; vs.append(s.p((p+q)/2,y-drop-.46,out+.01)); vs2 = [(x,yy-.03,z) for x,yy,z in vs]
        quads(vs+vs2, [(0,3,2,1),(3,5,6,4,2),(7,8,9,10),(10,9,11,13,12)], m)
    s.rod((u0,y-drop,out),(u1,y-drop,out),.03,'iron',6); s.solid(u0, u1, y-drop-.1, y-drop*.4, .1, out)
def lamp_wall(s, u, y): s.bx(u-.12,u+.12,y-.2,y+.2,0,.08,'iron',.02); s.rod((u,y+.1,.05),(u,y+.25,.45),.035,'iron',6); p = s.p(u,y-.05,.45); turned([(0,.36),(.10,.34),(.30,.05),(.28,.03),(0,.10)],*p,'iron',16); sphere(.13,p[0],p[1]+.02,p[2],'glow',n=10)
def door(s, u, w, h, col='green', d=-.32, trim='trimW', y=0., glass=True): # sits in a hole
    a, b = u-w/2, u+w/2; s.bx(a, b, y, y+h, d-.02, d+.06, col, .02)
    if glass: s.bx(a+.18*w, b-.18*w, y+h*.42, y+h*.90, d+.05, d+.075, 'pane', 0); s.bx(u-.03, u+.03, y+h*.42, y+h*.9, d+.07, d+.1, col, 0)
    else: s.bx(a+.16*w, b-.16*w, y+h*.52, y+h*.90, d+.05, d+.10, col, .03)
    s.bx(a+.16*w, b-.16*w, y+h*.08, y+h*.34, d+.05, d+.10, col, .03); p = s.p(b-.12*w, y+h*.45, d+.16); sphere(.07, *p, 'brass', n=10)
    for q in ((a-.16,a,y,y+h+.16),(b,b+.16,y,y+h+.16),(a,b,y+h,y+h+.16)): s.bx(*q, -.05, .10, trim, .03)
def cornice(s, y, m='stone', e=.35, brackets=True, step=1.5):
    s.bx(-e, s.W+e, y-.22, y, 0, e, m, .04); s.bx(-e*.6, s.W+e*.6, y-.62, y-.22, 0, e*.55, m, .04)
    if brackets: n = max(2, int(s.W/step)); [s.bx((i+.5)*s.W/n-.1, (i+.5)*s.W/n+.1, y-.58, y-.2, e*.3, e*.86, m, .03) for i in range(n)]
def ac(x, y, z, k='z'): bx(x-.7,x+.7,y,y+1.1,z-.45,z+.45,'white',.06); o = turned([(0,.02),(.4,.02),(.42,0)],0,0,0,'iron',18); o.data.transform(Matrix.Rotation(PI/2,4,'X')); o.location = g(x-.1,y+.55,z+.46)
def pipe(s, u, y1, m='iron'): s.rod((u,0,.14),(u,y1,.14),.09,m,8); [s.bx(u-.14,u+.14,y,y+.1,0,.24,m,.02) for y in (1.2,y1*.5,y1-.6)]
def building(x0, x1, z0, z1, h, m, trim='stone', floors=((5.4,2.6,1.7),), sides='nsew', style=0, plan={}, gap=2.9, base='stoneD', parapet=.9, lit=.18, seed=1, quoin=True, roofm='roof', core=True, notch={}): # a block with windows on every side; plan[side] = function that does the ground floor and returns its holes
    R = random.Random(seed); S = {}
    if core: solid(x0, x1, 0, h, z0, z1)
    for k in sides:
        s = S[k] = Side(k, x0, x1, z0, z1); holes = []; tr = 'trimW' if trim == 'stone' else trim; gh = plan[k](s) if k in plan else []; holes += gh or []
        n = max(1, int((s.W-1.2)/gap)); ws = [(i+.5)*(s.W-1.0)/n+.5 for i in range(n)]; todo = []
        for fi, (y, wh, ww) in enumerate(floors):
            if y < 3 and k in plan: continue
            for u in ws:
                if any(q[0]-.3 < u+ww/2 and q[1]+.3 > u-ww/2 and q[2] < y+wh+.3 and q[3] > y-.3 for q in gh or []): continue
                holes.append((u-ww/2, u+ww/2, y, y+wh, 'lit' if R.random() < lit else 'pane')); todo.append((u,y,ww,wh))
        wall(s, 0, h, m, holes); [window(s,u,y,ww,wh,tr,style) for u, y, ww, wh in todo]
        if base and k not in plan: s.bx(0, s.W, 0, .9, 0, .1, base, .03)
        cornice(s, h, trim, .38 if h > 7 else .28); [(s.bx(a, b, h, h+parapet, -.35, 0, m if parapet > .5 else trim, 0, True), s.bx(a-.06, b+.06, h+parapet, h+parapet+.14, -.42, .07, trim, .03)) for a, b in (((0,notch[k][0]),(notch[k][1],s.W)) if k in notch else ((0,s.W),))]
        if quoin: [s.bx(*(q if (i%2 == 0) else (q[0]-(.25 if q[0] > 1 else 0), q[1]+(.25 if q[0] < 1 else 0))), i*.62+.92, i*.62+1.46, 0, .055, trim, .02) for i in range(int((h-2.2)/.62)) for q in ((0,.55),(s.W-.55,s.W))]
    flat(x0+.3, x1-.3, z0+.3, z1-.3, h+.02, roofm); return S
def shopfront(name, col, door_u=None, sg=.8, aw=None, y=4.9, win='lit', seed=0): # a wooden shop front as ground floor; returns the plan function
    def f(s):
        W = s.W; du = W*.5 if door_u is None else door_u; H = []; a = [(.5, du-1.05), (du+1.05, W-.5)]
        for u0, u1 in a:
            if u1-u0 < 1.2: continue
            H.append((u0+.25,u1-.25,1.0,3.75,win)); n = max(1, round((u1-u0)/2.1)); s.bx(u0,u1,.15,1.0,0,.14,col,.03); s.bx(u0,u1,3.75,4.02,0,.14,col,.03); [s.bx(u0+(u1-u0)*i/n-(.1 if i else 0),u0+(u1-u0)*i/n+(.1 if i < n else 0)+(.25 if i == 0 else 0)-(.25 if i == n else 0)*0,1.0,3.75,-.1,.12,col,.02) for i in range(n+1)]; [s.bx(u0+(u1-u0)*(i+.12)/n,u0+(u1-u0)*(i+.88)/n,.32,.84,.12,.18,col,.03) for i in range(n)]; s.bx(u0+.25,u1-.25,3.0,3.08,-.3,-.05,col,0)
        H.append((du-.85,du+.85,.02,3.75,None)); door(s,du,1.66,3.1,col,-.32,col,.02); s.bx(du-.85,du+.85,3.22,3.75,-.34,-.28,'pane',0); s.bx(du-1.0,du+1.0,-.05,.06,0,.5,'stone',.02); s.bx(0,W,0,.16,0,.2,'stoneD',.02)
        s.bx(.25,W-.25,4.02,4.12+sg+.16,0,.18,col,.03); s.bx(.1,W-.1,4.12+sg+.16,4.12+sg+.34,0,.36,col,.04); w = min(W*.74, sg*SIGNS[name][4]); s.sign(name, W/2, 4.18+sg/2, w/SIGNS[name][4], .15, w, .05, col); [s.bx(q,q+.4,.16,4.12+sg+.16,0,.2,col,.04) for q in (.1,W-.5)]
        if aw: awning(s, .6, W-.6, 4.02, 1.7, *aw)
        return H
    return f
def stoop(cols=('green',), at=None, w=1.7, fancy=True): # doors with steps, for houses
    def f(s):
        H = []
        for i, c in enumerate(cols):
            u = (at or [s.W*(j+.5)/len(cols) for j in range(len(cols))])[i]; H.append((u-w/2,u+w/2,.62,4.0,None)); door(s,u,w-.02,3.0,c,-.32,'trimW',.62); s.bx(u-w/2,u+w/2,3.66,4.0,-.34,-.28,'lit',0)
            for j in range(3): s.bx(u-w/2-.35,u+w/2+.35,0,.62-j*.205,j*.42,1.1+j*.42 if j == 0 else .68+(j+1)*.42,'stone',.03,True)
            s.bx(u-w/2-.35,u+w/2+.35,4.16,4.4,0,.75,'stone',.04); [s.bx(q-.12,q+.12,3.7,4.16,0,.5,'stone',.03) for q in (u-w/2-.18,u+w/2+.18)]
            if fancy: [(s.rod((q,0,1.75),(q,1.7,1.75),.05,'iron'), s.rod((q,1.7,1.75),(q,2.3,.1),.04,'iron'), s.rod((q,.8,.95),(q,2.0,.95),.03,'iron')) for q in (u-w/2-.28,u+w/2+.28)]
        n = max(0,int((s.W-1)/2.9)); 
        for i in range(n):
            u = (i+.5)*(s.W-1)/n+.5
            if any(abs(u-(q[0]+q[1])/2) < 2.0 for q in H): continue
            H.append((u-.8,u+.8,1.5,3.9,'pane')); window(s,u,1.5,1.6,2.4,'trimW',0)
        s.bx(0,s.W,0,.62,0,.1,'stoneD',.03); return H
    return f
def alley(n=1, seed=3): # plain back or side wall
    def f(s):
        R = random.Random(seed); H = []; s.bx(0,s.W,0,.7,0,.08,'stoneD',.02)
        for i in range(max(1,int(s.W/5))): u = (i+.5)*s.W/max(1,int(s.W/5)); H.append((u-.6,u+.6,2.4,3.9,'pane')); [s.rod((u-.45+q*.22,2.4,-.12),(u-.45+q*.22,3.9,-.12),.025,'iron',5) for q in range(5)]; s.bx(u-.75,u+.75,2.24,2.4,0,.18,'stone',.02)
        pipe(s, s.W-.5, 7); return H
    return f
# ── rooms you can walk into: walls with real openings, floor and ceiling
FLOOR = .175
def room(x0, x1, z0, z1, h, m, inner, floor, open_, ceil='white', t=.5, dado=None, art=()): # open_[side] = [(u0,u1,y0,y1,glass?)]
    for k in 'nsew':
        s = Side(k, x0, x1, z0, z1); ops = open_.get(k, []); holes = [(*q[:4],None) for q in ops]
        inn = Side(k, x0+t, x1-t, z0+t, z1-t); wall(s, 0, h, m, holes, 0., deep=t); wall(inn, 0, h, inner, [], 0, back=True) if not ops else wall(s, 0, h, inner, holes, -t, t, s.W-t, 0.001, back=True); cuts = sorted({0, s.W, *[q[0] for q in ops], *[q[1] for q in ops]}); inn.bx(0,inn.W,0,.22,-.06,0,'trimD',.02) if not ops else None
        if dado: # panelling round the room
            for a, b in zip(cuts, cuts[1:]):
                a, b = max(a,t), min(b,s.W-t); hole = any(q[0] <= a+1e-3 and q[1] >= b-1e-3 and q[2] < 1.2 for q in ops)
                if b-a < .1 or hole and any(q[0] <= a+1e-3 and q[1] >= b-1e-3 and q[2] < .3 for q in ops): continue
                top = .98 if hole else 1.35; s.bx(a, b, FLOOR, top-.12, -t-.05, -t, dado, 0); s.bx(a, b, top-.12, top, -t-.10, -t, dado, 0); n = max(1, round((b-a)/1.1)); [s.bx(a+(b-a)*(i+.14)/n, a+(b-a)*(i+.86)/n, FLOOR+.22, top-.28, -t-.085, -t-.04, dado, 0) for i in range(n)]
        for a, b in zip(cuts, cuts[1:]):
            q = next((q for q in ops if q[0] <= a+1e-4 and q[1] >= b-1e-4), None)
            if not q: s.solid(a, b, 0, h, -t, 0); continue
            if q[2] > .2: s.solid(a, b, 0, q[2], -t, 0)
            if q[3] < h: s.solid(a, b, q[3], h, -t, 0)
            if len(q) > 4 and q[4]:
                s.quad(q[0], q[1], q[2], q[3], -t*.5, 'pane', glass=True); s.solid(a, b, q[2], q[3], -t*.55, -t*.45); n = max(1, round((q[1]-q[0])/2.2)); [s.bx(q[0]+(q[1]-q[0])*i/n-.05,q[0]+(q[1]-q[0])*i/n+.05,q[2],q[3],-t*.6,-t*.4,q[4],0) for i in range(n+1)]; [s.bx(q[0],q[1],y-.05,y+.05,-t*.6,-t*.4,q[4],0) for y in (q[2]+.05,q[3]-.05)]
    flat(x0+.02, x1-.02, z0+.02, z1-.02, FLOOR, floor); quads([(x0+t,h-.3,z0+t),(x1-t,h-.3,z0+t),(x1-t,h-.3,z1-t),(x0+t,h-.3,z1-t)], [(0,1,2,3)], ceil); solid(x0, x1, h-.3, h, z0, z1)
    for k, u, y, hh, n in art: # pictures on the inside of a wall
        q = Side(dict(n='s',s='n',e='w',w='e')[k], *dict(n=(x0,x1,z0-9,z0+t),s=(x0,x1,z1-t,z1+9),e=(x1-t,x1+9,z0,z1),w=(x0-9,x0+t,z0,z1))[k]); q.sign(n, u, y, hh, .01, None, .06, 'darkY')
def hang(x, y1, y, z, r=.42, m='red', e=300): rod((x,y1,z),(x,y+r*.7,z),.025,'black',6); turned([(0,r*.8),(r*.22,r*.78),(r,.06),(r*.96,0),(r*.2,r*.62),(0,r*.62)],x,y,z,m,24); sphere(r*.30,x,y+r*.12,z,'bulb',n=10); LAMPS.append((x,y-.05,z,e))
def shelves(x0, x1, z0, z1, ys, m='woodX', side='darkY', top=None, back=None): # open shelves; back = 'n','s','e','w' closed side
    top = top or ys[-1]+1.2; [bx(x0,x1,y-.09,y,z0,z1,m,.02) for y in ys]; alongx = x1-x0 > z1-z0; L = x1-x0 if alongx else z1-z0; n = max(1, round(L/3.2))
    for i in range(n+1): a = (x0 if alongx else z0)+L*i/n; bx(*((a-.06,a+.06,0,top,z0,z1) if alongx else (x0,x1,0,top,a-.06,a+.06)), side, .02)
    if back: bx(*dict(n=(x0,x1,0,top,z0-.03,z0+.04),s=(x0,x1,0,top,z1-.04,z1+.03),w=(x0-.03,x0+.04,0,top,z0,z1),e=(x1-.04,x1+.03,0,top,z0,z1))[back], side, 0)
# ── things that stand outside
def lamppost(x, z, dx, dz, h=8.2): # curved arm towards (dx, dz)
    turned([(0,0),(.34,0),(.34,.25),(.24,.4),(.2,1.3),(.14,1.45),(0,1.45)],x,.0,z,'iron',14); wire([(x,1.3,z),(x,h*.55,z),(x,h*.86,z),(x+dx*.5,h*.98,z+dz*.5),(x+dx*1.5,h*1.03,z+dz*1.5),(x+dx*2.2,h*1.02,z+dz*2.2)],[.12,.11,.10,.09,.08,.07],'iron',8,4); a = math.atan2(dz,dx); o = rbox((1.25,.20,.5),'iron',.07,2); o.data.transform(Matrix.Rotation(-a,4,'Z')); o.location = g(x+dx*2.6,h*1.02,z+dz*2.6); OB.append(o); o = rbox((1.0,.08,.36),'lampW',.03); o.data.transform(Matrix.Rotation(-a,4,'Z')); o.location = g(x+dx*2.6,h*1.02-.12,z+dz*2.6); OB.append(o); solid(x-.2,x+.2,0,h,z-.2,z+.2)
def trafficlight(x, z, dx, dz, arm=0, on=0): # looks towards (dx, dz)
    rod((x,0,z),(x,6.6,z),.11,'iron',10); turned([(0,0),(.32,0),(.3,.3),(.14,.42),(0,.42)],x,0,z,'iron',14); solid(x-.18,x+.18,0,6.6,z-.18,z+.18); y = 5.0; bx(x-.28,x+.28,y-.05,y+1.65,z-.28,z+.28,'black',.08,False)
    for i, (m, o) in enumerate((('tR','lampR'),('lampO','tY'),('tG','tG'))): q = turned([(0,.02),(.14,.03),(.19,0)],0,0,0,m if i == on else o,14); q.data.transform(Matrix.Rotation(PI/2,4,'X')@Matrix.Rotation(0,4,'Z')); q.data.transform(Matrix.Rotation(-math.atan2(dz,dx)+PI/2,4,'Z')); q.location = g(x+dx*.29,y+1.35-i*.53,z+dz*.29); tb((x+dx*.40,y+1.58-i*.53,z+dz*.40),(.42 if dz else .26,.04,.26 if dz else .42),(0,0,0),'black',.01,False)
def tree(x, z, h=7., r=3., seed=1, y=0., hue=0, blobs=None, n=230, col=True): # trunk, branches, and a head made of leaf cards
    R = random.Random(seed); lean = (R.uniform(-.25,.25), R.uniform(-.25,.25)); top = (x+lean[0], y+h*.62, z+lean[1]); wire([(x,y-.1,z),(x+lean[0]*.2,y+h*.2,z+lean[1]*.2),(x+lean[0]*.6,y+h*.42,z+lean[1]*.6),top],[.44,.30,.26,.22],'bark',10,4)
    for k in range(5): a = k*1.257+R.random(); rod((x+math.cos(a)*.2,y+.25,z+math.sin(a)*.2),(x+math.cos(a)*.75,y-.06,z+math.sin(a)*.75),.17,'bark',7,.05)
    B = blobs or [(0,h*.78,0,r)]+[(math.cos(a)*r*.62,h*.70+R.uniform(-.1,.35)*r,math.sin(a)*r*.62,r*R.uniform(.55,.72)) for a in [k*2*PI/5+R.random()*.5 for k in range(5)]]+[(R.uniform(-.2,.2)*r,h*.78+r*.55,R.uniform(-.2,.2)*r,r*.62)]
    for i in range(3): b = B[1+i*2 if 1+i*2 < len(B) else 0]; rod((x+lean[0]*.5,y+h*.42+i*.3,z+lean[1]*.5),(x+b[0]*.8,y+b[1]-b[3]*.2,z+b[2]*.8),.15,'bark',7,.07)
    foliage([(x+b[0],y+b[1],z+b[2],b[3]) for b in B], n, r*.36, hue, seed)
    if col: solid(x-.32,x+.32,y,y+h*.6,z-.32,z+.32)
def foliage(B, n, size, hue=0, seed=1, squash=.9, core=.80, floor=-99): # balls (x,y,z,r) -> leaf cards on their surface, only where no other ball covers them
    R = random.Random(seed); tot = sum(b[3]**2 for b in B); c = sum((Vector(b[:3])*b[3]**3 for b in B), Vector())/sum(b[3]**3 for b in B)
    for b in B: # a dark ball inside so you never see through
        o = ball(b[3]*core,(0,0,0),'corepink' if hue == 3 else 'leafcore',(1,1,squash),12); o.data.transform(Matrix.Translation(g(*b[:3]))); OB.append(o); CORES.append(o)
    for b in B:
        m = max(6, int(n*b[3]**2/tot*1.5))
        for i in range(m):
            t = (i+.5)/m; ph = i*2.39996+R.random()*.4; cy = 1-2*t; sr = math.sqrt(1-cy*cy); d = Vector((math.cos(ph)*sr, cy, math.sin(ph)*sr)); p = Vector(b[:3])+Vector((d.x,d.y*squash,d.z))*b[3]*R.uniform(.90,1.04)
            if p.y < floor or any(q is not b and (p-Vector(q[:3])).length < q[3]*.86 for q in B): continue
            nn = (d*.75+(p-c).normalized()*.45+Vector((0,.12,0))).normalized(); s = size*R.uniform(.78,1.2); up = (d+Vector((R.uniform(-.5,.5),R.uniform(-.3,.6),R.uniform(-.5,.5)))).normalized(); a = up.cross(Vector((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-1,1)))).normalized(); e = up.cross(a).normalized(); LEAF.append((p, a*s, e*s, nn, hue, R.random(), min(1,max(0,(p.y-c.y)/6+.5))))
def hedge(x0, x1, y, h, z0, z1, hue=1, seed=1, dens=5.5, sol=True, size=.55): # clipped hedge
    R = random.Random(seed); bx(x0+.14,x1-.14,y,y+h-.12,z0+.14,z1-.14,'hedge',.1,False); sol and solid(x0,x1,y,y+h,z0,z1); W, D = x1-x0, z1-z0
    for nn, A, B, O in ((Vector((0,1,0)),Vector((W,0,0)),Vector((0,0,D)),Vector((x0,y+h,z0))),(Vector((0,0,1)),Vector((W,0,0)),Vector((0,h,0)),Vector((x0,y,z1))),(Vector((0,0,-1)),Vector((W,0,0)),Vector((0,h,0)),Vector((x0,y,z0))),(Vector((1,0,0)),Vector((0,0,D)),Vector((0,h,0)),Vector((x1,y,z0))),(Vector((-1,0,0)),Vector((0,0,D)),Vector((0,h,0)),Vector((x0,y,z0)))):
        for i in range(int(A.length*B.length*dens)+2): p = O+A*R.random()+B*R.random()+nn*R.uniform(-.1,.05); s = size*R.uniform(.7,1.15); f = (nn+Vector((R.uniform(-.55,.55),R.uniform(-.55,.55),R.uniform(-.55,.55)))).normalized(); a = f.cross(Vector((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-1,1)))).normalized(); LEAF.append((p, a*s, f.cross(a)*s, (nn+Vector((0,.15,0))).normalized(), hue, R.random(), .05))
def bush(x, z, r=1.1, y=0., hue=1, seed=1, sol=True, n=70): R = random.Random(seed); foliage([(x,y+r*.62,z,r)]+[(x+math.cos(a)*r*.7,y+r*.45,z+math.sin(a)*r*.7,r*.66) for a in (0,1.9,3.8,5.0)], n, r*.52, hue, seed, .85, .82, y+.02); sol and solid(x-r*.8,x+r*.8,y,y+r*1.25,z-r*.8,z+r*.8)
def ivy(s, u0, u1, y0, y1, seed=1, n=160, hue=1): 
    R = random.Random(seed)
    for i in range(n):
        u = R.uniform(u0,u1); k = 1-abs((u-(u0+u1)/2)/((u1-u0)/2))**2; y = y0+(y1-y0)*R.random()**1.3*(.45+.55*k); p = Vector(s.p(u,y,.09)); nn = Vector((s.N[0],0,s.N[1])); f = (nn+Vector((R.uniform(-.4,.4),R.uniform(-.2,.5),R.uniform(-.4,.4)))).normalized(); a = f.cross(Vector((R.uniform(-1,1),R.uniform(-1,1),R.uniform(-1,1)))).normalized(); sz = R.uniform(.35,.62); LEAF.append((p, a*sz, f.cross(a)*sz, nn, hue, R.random(), .02))
WALK = 0.
def disc(x, z, r0, r1, y, m, n=40): quads([(x+math.cos(i*2*PI/n)*r,y,z+math.sin(i*2*PI/n)*r) for i in range(n) for r in (r0,r1)],[(2*i,2*((i+1)%n),2*((i+1)%n)+1,2*i+1)for i in range(n)],m)
def deck(x0, x1, y, z0, z1, rails, legs_=True): 
    bx(x0,x1,y-.12,y,z0,z1,'iron',.02); [bx(x0+.1+i*.3,x0+.22+i*.3,y,y+.012,z0+.05,z1-.05,'steel',0,False) for i in range(int((x1-x0)/.3))]
    for a, b, c, d in rails: rod((a,y+1.35,b),(c,y+1.35,d),.045,'iron',6); rod((a,y+.7,b),(c,y+.7,d),.03,'iron',5); n = max(1,int(math.hypot(c-a,d-b)/.9)); [rod((a+(c-a)*i/n,y,b+(d-b)*i/n),(a+(c-a)*i/n,y+1.35,b+(d-b)*i/n),.03,'iron',5) for i in range(n+1)]; solid(min(a,c)-.05,max(a,c)+.05,y,y+1.35,min(b,d)-.05,max(b,d)+.05)
    legs_ and [rod((x,0,z),(x,y,z),.08,'iron',7) for x in (x0+.1,x1-.1) for z in (z0+.1,z1-.1)]
def ramp(x0, x1, y0, y1, z0, z1, m='iron'): # a flight of steps along x
    L = math.hypot(x1-x0,y1-y0); a = math.atan2(y1-y0,x1-x0); c = ((x0+x1)/2,(y0+y1)/2,(z0+z1)/2); n = max(3,int(abs(y1-y0)/.34)); tilted((c[0]+math.sin(a)*.09,c[1]-math.cos(a)*.09+.06,c[2]),(L+.1,.18,z1-z0),(0,0,a))
    for i in range(n): t = (i+.5)/n; x = x0+(x1-x0)*t; y = y0+(y1-y0)*(i+1)/n; bx(x-.27,x+.27,y-.05,y,z0+.05,z1-.05,m,.01,False)
    for z in (z0,z1): rod((x0,y0-.05,z),(x1,y1-.05,z),.07,m,6); rod((x0,y0+1.35,z),(x1,y1+1.35,z),.045,m,6); [rod((x0+(x1-x0)*i/5,y0+(y1-y0)*i/5,z),(x0+(x1-x0)*i/5,y0+(y1-y0)*i/5+1.35,z),.03,m,5) for i in range(6)]
def swing(x, z):
    for s in (-1,1): [rod((x+s*2.3,WALK,z+q*1.3),(x+s*2.1,4.2,z),.10,'red') for q in (-1,1)]; solid(x+s*2.2-.12,x+s*2.2+.12,0,4.2,z-.9,z+.9) if False else [solid(x+s*2.25-.12,x+s*2.25+.12,0,2.4,z+q*.9-.15,z+q*.9+.15) for q in (-1,1)]
    rod((x-2.2,4.2,z),(x+2.2,4.2,z),.10,'red')
    for u in (-1,1): [rod((x+u*.95+q*.33,4.15,z),(x+u*.95+q*.33,1.0,z+.05),.022,'steel',5) for q in (-1,1)]; bx(x+u*.95-.42,x+u*.95+.42,.95,1.02,z-.16,z+.26,'woodX',.02,True)
def slide(x, z): # ladder on the left, down to the right
    deck(x-.75,x+.75,2.7,z-.75,z+.75,[(x-.75,z-.75,x+.75,z-.75),(x-.75,z+.75,x+.75,z+.75)]); [rod((x-1.5+.75*0,WALK,z+q*.5),(x-.75,2.7,z+q*.5),.07,'blue') for q in (-1,1)]; [rod((x-1.5+.75*i/6,WALK+2.54*i/6,z-.5),(x-1.5+.75*i/6,WALK+2.54*i/6,z+.5),.05,'yellow') for i in range(1,6)]
    pts = [(x+.75,2.7),(x+1.6,2.2),(x+2.9,1.15),(x+3.9,.55),(x+4.8,.45)]
    for (a, b), (c, d) in zip(pts, pts[1:]): L = math.hypot(c-a,d-b); an = math.atan2(d-b,c-a); tb(((a+c)/2,(b+d)/2,z),(L+.06,.08,1.0),(0,0,an),'yellow',.01); [tb(((a+c)/2,(b+d)/2+.14,z+q*.5),(L+.06,.36,.07),(0,0,an),'red',.02) for q in (-1,1)]
# ── cars: smooth lofted bodies, front towards local -z
def car(kind, col, x, z, yaw=0., y=0., plate='pl1', taxi=False, stripe=None):
    P0 = len(OB); K = dict(sedan=dict(L=6.9,W=2.75,cab=(-1.15,2.35),roof=(-.28,1.55),rh=2.28,belt=1.42,hood=1.30,tail=1.34), hatch=dict(L=5.6,W=2.6,cab=(-1.2,2.55),roof=(-.45,1.75),rh=2.36,belt=1.45,hood=1.30,tail=1.42), van=dict(L=7.4,W=3.0,cab=(-3.0,-.55),roof=(-2.2,-.6),rh=3.0,belt=1.75,hood=1.62,tail=1.6), pickup=dict(L=7.6,W=2.9,cab=(-1.3,.95),roof=(-.55,.62),rh=2.62,belt=1.62,hood=1.55,tail=1.5))[kind]; L, W, B = K['L'], K['W'], K['belt']; f, r = -L/2, L/2; X, Y = Vector((1,0,0)), Vector((0,0,1)); G = lambda x, y, z: Vector((x,-z,y))
    def ring(z, w, lo, hi): return (G(0,(lo+hi)/2,z), (w/2,(hi-lo)/2), X, Y)
    st = [ring(f+.02,W*.78,.52,.92), ring(f+.10,W*.90,.42,1.06), ring(f+.45,W*.97,.36,K['hood']-.12), ring(f+1.1,W,.34,K['hood']), ring(K['cab'][0],W,.33,B), ring(0,W*1.01,.33,B+.02), ring(K['cab'][1]-.2,W,.33,B), ring(r-.9,W,.34,K['tail']+.02), ring(r-.35,W*.97,.36,K['tail']-.04), ring(r-.08,W*.90,.44,K['tail']-.16), ring(r-.02,W*.80,.55,K['tail']-.32)]
    st.sort(key=lambda q: -q[0].y); OB.append(loft(st, col, 28, 3, 3.4)); R = K['rh']; c0, c1 = K['cab']; r0, r1 = K['roof']
    cab = lambda m, sc, top, lo, a=0.: loft([(G(0,y,(z0+z1)/2),(W*w/2*sc,(z1-z0)/2*sc),X,Vector((0,1,0))) for y, w, z0, z1 in lo], m, 32, 2, 3.2, cap=True)
    OB.append(cab('cGlass', 1., R, [(B-.15,.94,c0,c1),(B+.02,.94,c0+.02,c1-.02),(B+(R-B)*.55,.86,c0+(r0-c0)*.6,c1+(r1-c1)*.6),(R-.10,.78,r0,r1)])); OB.append(cab(col, 1.02, R, [(R-.16,.79,r0-.02,r1+.02),(R-.05,.78,r0+.02,r1-.02),(R+.01,.70,r0+.16,r1-.16),(R+.03,.4,r0+.6,r1-.6)]))
    for s in (-1,1):
        q = lambda y, w, z: (s*W*w/2, y, z)
        cc, rc, hc, hr = (c0+c1)/2, (r0+r1)/2, (c1-c0)/2*.915, (r1-r0)/2*.93; pts = [((B-.04,.94*.915,cc-hc),(R-.09,.79*.93,rc-hr)),((B-.04,.94*.915,cc+hc),(R-.09,.79*.93,rc+hr)),((B-.02,.96,(r0+r1)/2+.1),(R-.08,.80,(r0+r1)/2+.1))]
        for (a, b) in pts[:3 if r1-r0 > 1.4 else 2]: rod(q(*a), q(*b), .055, col, 6)
        for wz in (f+1.32,r-1.38):
            arch = turned([(0,.05),(.68,.05),(.70,.0),(.70,-.2)],0,0,0,'rub',26); arch.data.transform(Matrix.Rotation(s*PI/2,4,'Y')); arch.location = G(s*(W/2-.13),.56,wz); t = turned([(0,.20),(.30,.20),(.34,.27),(.46,.30),(.56,.26),(.58,.12),(.56,-.02)],0,0,0,'rub',24); t.data.transform(Matrix.Rotation(s*PI/2,4,'Y')); t.location = G(s*(W/2-.16),.56,wz); h = turned([(0,.31),(.08,.31),(.12,.26),(.30,.22),(.345,.275),(.345,.12)],0,0,0,'chrome',20); h.data.transform(Matrix.Rotation(s*PI/2,4,'Y')); h.location = G(s*(W/2-.16),.56,wz)
        for dz in ([c0+.05,(r0+r1)/2+.1,c1-.35] if kind in ('sedan','hatch') else [c0+.1,c1-.05]): o = rbox((.012,B-.62,.02),'black',0); o.location = G(s*(W/2*1.004),(B+.5)/2,dz); OB.append(o)
        for dz in ([(r0+r1)/2-.25,c1-.62] if kind in ('sedan','hatch') else [c1-.35]): o = rbox((.05,.07,.26),'chrome',.02); o.location = G(s*(W/2+.012),B-.22,dz); OB.append(o)
        o = rbox((.24,.2,.13),col,.05,2); o.location = G(s*(W/2+.10),B+.12,c0+.34); OB.append(o); o = rbox((.03,.10,L*.5),'rub',.01); o.location = G(s*(W/2+.005),.72,0); OB.append(o)
        l = ball(.20,(0,0,0),'lampW',(1.35,.55,.85),14); l.location = G(s*W*.355,.98,f+.12); OB.append(l); l = ball(.09,(0,0,0),'lampO',(1.4,.6,.8),10); l.location = G(s*W*.44,.98,f+.22); OB.append(l); o = rbox((.50,.24,.08),'lampR',.03); o.location = G(s*W*.35,K['tail']-.34,r-.05); OB.append(o); o = rbox((.16,.20,.08),'lampO',.03); o.location = G(s*W*.22,K['tail']-.34,r-.035); OB.append(o)
    for zz, e in ((f-.05,-1),(r+.02,1)): o = rbox((W*.94,.20,.20),'chrome',.08,2); o.location = G(0,.52,zz); OB.append(o)
    o = rbox((W*.42,.20,.06),'black',.03); o.location = G(0,.86,f+.0); OB.append(o); [OB.append(rbox((W*.40,.025,.03),'chrome',.008)) or setattr(OB[-1],'location',G(0,.79+i*.05,f-.03)) for i in range(4)]
    for zz, e in ((f-.165,1),(r+.135,-1)):
        r0_ = SIGNS[plate]; w, h = .62, .2; v = [(-w/2*e,.42,zz),(w/2*e,.42,zz),(w/2*e,.42+h,zz),(-w/2*e,.42+h,zz)]; quads(v, [(3,2,1,0)], 'sign', uv=[(r0_[2],r0_[3]),(r0_[0],r0_[3]),(r0_[0],r0_[1]),(r0_[2],r0_[1])])
    if taxi:
        o = rbox((.85,.30,.34),'yellow',.05); o.location = G(0,R+.18,(r0+r1)/2-.2); OB.append(o); T = SIGNS['taxi']; D = SIGNS['taxid']
        for e in (-1,1): zz = (r0+r1)/2-.2+e*.176; v = [(-.40*e,R+.05,zz),(.40*e,R+.05,zz),(.40*e,R+.31,zz),(-.40*e,R+.31,zz)]; quads(v,[(0,1,2,3)],'sign',uv=[(T[0],T[1]),(T[2],T[1]),(T[2],T[3]),(T[0],T[3])])
        for s in (-1,1): xx = s*(W/2*1.012); a, b = (.95,-.75) if s > 0 else (-.75,.95); v = [(xx,.80,a),(xx,.80,b),(xx,1.22,b),(xx,1.22,a)]; quads(v,[(0,1,2,3)],'sign',uv=[(D[0],D[1]),(D[2],D[1]),(D[2],D[3]),(D[0],D[3])])
    if kind == 'van':
        o = rbox((W*.98,2.55,4.15),col,.14,2); o.location = G(0,1.92,1.45); OB.append(o); D = SIGNS['snail']
        for s in (-1,1): xx = s*(W*.49+.006); a, b = (3.0,0.) if s > 0 else (0.,3.0); quads([(xx,1.35,a),(xx,1.35,b),(xx,2.85,b),(xx,2.85,a)],[(0,1,2,3)],'sign',uv=[(D[0],D[1]),(D[2],D[1]),(D[2],D[3]),(D[0],D[3])])
        [OB.append(rbox((.02,2.0,.02),'black',0)) or setattr(OB[-1],'location',G(0,1.9,3.54)), OB.append(rbox((.06,.3,.06),'chrome',.01)) or setattr(OB[-1],'location',G(.2,1.7,3.56))]
    if kind == 'pickup':
        for a in ((-W/2*.99,-W/2*.99+.12,1.2,3.5),(W/2*.99-.12,W/2*.99,1.2,3.5)): o = rbox((.12,.55,2.5),col,.03); o.location = G((a[0]+a[1])/2,1.72,2.3); OB.append(o)
        o = rbox((W*.98,.55,.12),col,.03); o.location = G(0,1.72,3.55); OB.append(o); o = rbox((W*.9,.03,2.4),'darkX',0); o.location = G(0,1.60,2.3); OB.append(o)
    R3 = Matrix.Rotation(yaw,4,'Z')
    for o in OB[P0:]: o.data.transform(R3@Matrix.Translation(o.location)); o.location = g(x,y,z)
    def sb(z0, z1, y0, y1, w): 
        c = (z0+z1)/2; q = (x+math.sin(yaw)*c, y+(y0+y1)/2, z+math.cos(yaw)*c); a = abs(math.sin(yaw))
        if a < .01: solid(x-w/2,x+w/2,y+y0,y+y1,q[2]-(z1-z0)/2,q[2]+(z1-z0)/2)
        elif a > .99: solid(q[0]-(z1-z0)/2,q[0]+(z1-z0)/2,y+y0,y+y1,z-w/2,z+w/2)
        else: tilted(q,(w,y1-y0,z1-z0),(0,yaw,0))
    if kind == 'van': sb(f,-.6,.25,1.55,W); sb(-2.9,-.6,1.5,R,W*.9); sb(-.62,r-.15,.25,3.2,W)
    elif kind == 'pickup': sb(f,1.05,.25,1.5,W); sb(c0+.3,c1-.05,1.4,R,W*.86); sb(1.0,r,.25,1.6,W)
    else: sb(f,r,.25,B-.08,W); sb(c0+.55,c1-.45,1.3,R,W*.84)
# ── light unwrap: neighbouring faces that look the same way form one piece; pieces are packed in rows
GRID = set('corepink petW petY petR petP petV petB stem lily iron black steel chrome brass bulb glow lit pane cGlass rub lampW lampR lampO tR tY tG leafcore hedge water copper'.split())
SMALL = (.42,.02) # smaller pieces get their light from the grid
def unwrap(o, SZ=4096, low={}, name='A'):
    me = o.data; nl = len(me.loops); np_ = len(me.polygons); no = np.empty(np_*3,'f4'); me.polygons.foreach_get('normal', no); no = no.reshape(-1,3); key = np.argmax(np.abs(no)+np.array([0,.001,.002],'f4'), 1); key = key*2+(no[np.arange(np_),key] > 0); st = np.empty(np_,'i4'); me.polygons.foreach_get('loop_start', st); tot = np.empty(np_,'i4'); me.polygons.foreach_get('loop_total', tot); lp = np.repeat(np.arange(np_), tot); e = np.empty(nl,'i4'); me.loops.foreach_get('edge_index', e); vi = np.empty(nl,'i4'); me.loops.foreach_get('vertex_index', vi); co = np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co', co); co = co.reshape(-1,3); mi = np.empty(np_,'i4'); me.polygons.foreach_get('material_index', mi)
    od = np.argsort(e, kind='stable'); a, b = od[:-1], od[1:]; same = (e[a] == e[b]) & (key[lp[a]] == key[lp[b]]) & (mi[lp[a]] == mi[lp[b]]); A, B = lp[a[same]], lp[b[same]]; lab = np.arange(np_)
    while True: # smallest label spreads through each piece
        m = np.minimum(lab[A], lab[B]); n = lab.copy(); np.minimum.at(n, A, m); np.minimum.at(n, B, m); n = n[n]
        if (n == lab).all(): break
        lab = n
    un, cid = np.unique(lab, return_inverse=True); ax = key[un]//2; lc = cid[lp]; P = co[vi]; pa = np.array([1,0,0])[ax][lc]; pb = np.array([2,2,1])[ax][lc]; uv = np.stack([P[np.arange(nl),pa], P[np.arange(nl),pb]], 1); K = len(un); lo = np.full((K,2),1e9); np.minimum.at(lo, lc, uv); hi = np.full((K,2),-1e9); np.maximum.at(hi, lc, uv); dn = np.array([low.get(m.name if m else '', 1.) for m in me.materials] or [1.])[mi[un]]; sz = (hi-lo)*dn[:,None]; off = np.array([m.name in GRID if m else False for m in me.materials])[mi[un]] | ((hi-lo).max(1) < SMALL[0]) | ((hi-lo).prod(1) < SMALL[1]); uv = (uv-lo[lc])*dn[lc][:,None]; tall = sz[:,1] > sz[:,0]; uv[tall[lc]] = uv[tall[lc]][:,::-1]; sz[tall] = sz[tall][:,::-1]; od = np.argsort(-sz[:,1]); od = od[~off[od]]; W, H = sz[od,0].tolist(), sz[od,1].tolist(); pad = 3.2/SZ
    def rows(k):
        x = y = h = 0.; out = []
        for w, t in zip(W, H):
            w = w*k+pad; t = t*k+pad
            if w > 1: return None
            if x+w > 1: x = 0.; y += h; h = 0.
            if t > h: h = t
            if y+h > 1: return None
            out.append((x,y)); x += w
        return out
    lo_, hi_ = 0., .2
    for _ in range(15): k = (lo_+hi_)/2; lo_, hi_ = (k, hi_) if rows(k) else (lo_, k)
    pos = np.zeros((K,2)); pos[od] = rows(lo_); od2 = np.argsort(-(hi-lo).prod(1)*dn**2*(~off)); print('biggest', [(me.materials[mi[un[i]]].name, [round(float(q),1) for q in (hi-lo)[i]*dn[i]]) for i in od2[:14]]); uv = uv*lo_+pos[lc]+pad/2; uv[off[lc]] = 0; l = me.uv_layers.get(name) or me.uv_layers.new(name=name); l.data.foreach_set('uv', uv.astype('f4').ravel()); print(o.name, 'pieces', len(od), 'of', K, 'light texels per metre', round(lo_*SZ,1))
def finish(name, size, spawn, low={}, extra={}, cull=True):
    coll = C().collection; print('shapes', len(OB), round(time.time()-T0)); r = geo.join('Room', OB, M, lambda top, n: (n[:,2] < -.9) & (top < .06) & (top > -.1)); "undersides that lie on the ground go, a cellar ceiling stays"; print('joined', round(time.time()-T0)); unwrap(r, low=low); print('unwrapped', round(time.time()-T0))
    if GL: gl = geo.join('Glass', GL, M); gl.data.uv_layers.new(name='A')
    vs, fs, uv, uw, nn, hu = [], [], [], [], [], []
    for p, a, e, n, h, ph, sw in LEAF:
        b = len(vs); vs += [p-a-e, p+a-e, p+a+e, p-a+e]; fs.append((b,b+1,b+2,b+3)); uv += [(0,0),(1,0),(1,1),(0,1)]; uw += [(ph,sw)]*4; nn += [n]*4; hu.append(h)
    for P4, n4, h, tl, c in LEAFQ: b = len(vs); vs += P4; fs.append((b,b+1,b+2,b+3)); uv += [(.5+c,.5),(.5+c,.52),(.52+c,.52),(.52+c,.5)]; uw += tl; nn += n4; hu.append(h)
    for P4, n4, h, tl, u4 in LEAFU: b = len(vs); vs += P4; fs.append((b,b+1,b+2,b+3)); uv += u4; uw += tl; nn += n4; hu.append(h)
    me = bpy.data.meshes.new('Leaves'); me.from_pydata([g(*v) for v in vs], [], fs)
    for i in range(5): m = bpy.data.materials.new('leaf%d'%i); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.12,.25,.05,1); me.materials.append(m)
    me.polygons.foreach_set('material_index', hu); t = me.uv_layers.new(name='T'); t.data.foreach_set('uv', [c for q in uw for c in q]); a = me.uv_layers.new(name='A'); a.data.foreach_set('uv', [c for q in uv for c in q]); me.polygons.foreach_set('use_smooth', [True]*len(me.polygons)); me.normals_split_custom_set_from_vertices([g(*n) for n in nn]); lo = bpy.data.objects.new('Leaves', me); coll.objects.link(lo)
    json.dump(dict(mats=[[n, *MATS[n]] for n in names], solids=SOL, pads=PADS, surf=SURF, fixed=FIX, spawn=spawn, lamps=LAMPS, size=size, **extra), open(HERE+'/%s.json' % name, 'w')); t = np.empty(len(r.data.polygons),'i4'); r.data.polygons.foreach_get('loop_total',t); print('DONE', name, 'tris', int((t-2).sum()), 'leaves', len(LEAF), 'solids', len(SOL), 'spots', len(FIX), round(time.time()-T0)); bpy.ops.wm.save_as_mainfile(filepath=HERE+'/%s.blend' % name)
