# Snowline: a cable car station in the mountains, for Free For All. A lodge (west), a ski shop (east, further south), the platform (north, high), the square with a ski bus, a snow groomer and a cabin set down for repair, and an ice cellar under it all.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import world; from world import *
BASE.update(snow=('#e8eef5',13,.95,0), snowP=('#cfd8e2',16,.95,0), rock=('#747a82',12,.95,0), rockD=('#5a6068',12,.95,0), ice=('#a9cfe0',12,.25,0), logX=('#8a5a34',1,.75,0), logY=('#8a5a34',1,.75,0), logZ=('#8a5a34',1,.75,0), conc=('#9a9c9e',13,.9,0), olive=('#565c42',0,.7,0), busB=('#2c5f7c',0,.35,0), busW=('#dfe3e2',0,.35,0), groom=('#c8481f',0,.4,0), cabin=('#b3261e',0,.25,0), skin=('#d9d3c8',0,.45,0), jacketA=('#e08a1e',0,.9,0), jacketB=('#1f7f86',0,.9,0), jacketC=('#a22f52',0,.9,0), pantsA=('#2b3140',0,.9,0), sack=('#8d8465',0,.95,0), print=('#a9b6c8',0,.95,0), burn=('#ff9a3c',9,1,0), fir=('#2f4f38',0,1,0), alu=('#7d848c',5,.62,1), body=('#e6dfd2',0,.38,0), seam=('#b9b0a2',0,.5,0), boot=('#23262c',0,.4,0), gold=('#d9902a',0,.12,0), snowT=('#e8eef5',0,.95,0), farR=('#7f8a9a',12,.95,0), farS=('#e4ebf4',0,.95,0))
PAL = dict(snow='#e6ebf0', snowP='#cfd4d8', rock='#6d6e70', rockD='#54565a', logX='#6f5138', logY='#6f5138', logZ='#6f5138', conc='#8c8c88', olive='#4d5140', busB='#34505f', busW='#c9cac4', groom='#a4502c', cabin='#8e2a22', jacketA='#a8703a', jacketB='#3c6468', jacketC='#6e3a48', pantsA='#2c3038', sack='#857b60', fir='#26382a', alu='#7d8186', red='#8f2f26', blue='#38566e', green='#3a5243', teal='#3a6460', yellow='#c0922e', cream='#cfc4a8', white='#d2d0c8', plum='#4c3344', navy='#28323f', orange='#b0622e', stone='#a59c8c', stoneD='#807a70', paveG='#8d8a84', asph='#3f4043', curb='#a09c94', trimW='#cfc8b8', trimD='#40342b', plC='#c2b69c', plG='#9aa493', plB='#8f9da4', plP='#b0998a', plO='#b08560', farR='#68707a', farS='#d5dce4', corr='#878d90', corrB='#4b6472', roof='#4c4c50', roofR='#74443a', clothR='#8c3a32', clothW='#cfc8b8', clothG='#3d5f4c', clothB='#44607a', clothY='#b4913c', grass='#5e6a44', hedge='#33472f') # muted, as things look outdoors in winter
for k, v in PAL.items():
    if k in BASE: BASE[k] = (v,*BASE[k][1:])
world.GRID = set(world.GRID)|{'fir','snowT','sack','bark','rub','chrome','farR','farS','skin','jacketA','jacketB','jacketC','pantsA','busB','busW','groom','cabin','red','navy','white','plum','alu','body','seam','boot','gold','teal','cream','print'}; materials(BASE); X, Z = 58, 38; F1 = 5.2; F2 = 10.2; PY = 3.6; CY = -4.8
LO = (-29,-13,-11,7); SH = (13,29,-4,16); CEL = (-27,27,1,6)  # lodge, shop, cellar tunnel: x0 x1 z0 z1
HOLES = [(-35,-27,1,6), (27,35,1,6)]; HL, HS = (-27,-19,1,6), (19,27,1,6)  # where the two cellar stairs go down
class moved:  # what is built inside is pushed aside afterwards, collisions, lamps and leaves too
    def __init__(s, dx, dz=0.): s.d = (dx, dz)
    def __enter__(s): s.n = [len(q) for q in (OB, GL, SOL, LAMPS, LEAF)]
    def __exit__(s, *e):
        dx, dz = s.d; a, b, c, d, f = s.n
        for o in [*OB[a:], *GL[b:]]: o.location = Vector(o.location)+Vector((dx,-dz,0))
        for q in SOL[c:]:
            if 'b' in q: v = q['b']; q['b'] = [round(v[0]+dx,3), round(v[1]+dx,3), v[2], v[3], round(v[4]+dz,3), round(v[5]+dz,3)]
            else: q['p'] = [round(q['p'][0]+dx,3), q['p'][1], round(q['p'][2]+dz,3)]; v = q['a']; q['a'] = [round(v[0]+dx,3), round(v[1]+dx,3), v[2], v[3], round(v[4]+dz,3), round(v[5]+dz,3)]
        LAMPS[d:] = [(x+dx,y,z+dz,w) for x,y,z,w in LAMPS[d:]]; LEAF[f:] = [(q[0]+Vector((dx,0,dz)),*q[1:]) for q in LEAF[f:]]
# ── pieces of building
def slab(x0, x1, z0, z1, y, t, top, under, holes=()):  # a floor with holes, solid
    flat(x0, x1, z0, z1, y, top, cut=list(holes)); xs = sorted({x0, x1, *[min(max(v,x0),x1) for h in holes for v in h[:2]]}); zs = sorted({z0, z1, *[min(max(v,z0),z1) for h in holes for v in h[2:4]]})
    for a, b in zip(xs, xs[1:]):
        for c, d in zip(zs, zs[1:]):
            if not any(h[0] < (a+b)/2 < h[1] and h[2] < (c+d)/2 < h[3] for h in holes): solid(a, b, y-t, y, c, d); under and quads([(a,y-t,c),(b,y-t,c),(b,y-t,d),(a,y-t,d)], [(0,1,2,3)], under)
    for h in holes:  # the edge of the hole
        for p, q in (((h[0],h[2]),(h[1],h[2])),((h[1],h[2]),(h[1],h[3])),((h[1],h[3]),(h[0],h[3])),((h[0],h[3]),(h[0],h[2]))): quads([(p[0],y,p[1]),(q[0],y,q[1]),(q[0],y-t,q[1]),(p[0],y-t,p[1])], [(0,1,2,3),(3,2,1,0)], under or top)
import snow_kit as kit
def shell(b, y0, y1, m, inner, open_, t=.5, frame='logY', style=None):  # four walls of one storey; open_[side] = [(u0,u1,y0,y1,glass?)] heights from the floor
    style and kit.dress(b, y0, open_, style, t)
    for k in 'nsew':
        s = Side(k, *b); ops = [(q[0],q[1],y0+q[2],y0+q[3],*q[4:]) for q in open_.get(k, [])]; holes = [(*q[:4],None) for q in ops]; wall(s, y0, y1, m, holes, 0., deep=t); wall(s, y0, y1, inner, holes, -t, t, s.W-t, .001, back=True); cuts = sorted({0, s.W, *[q[i] for q in ops for i in (0,1)]})
        for a, c in zip(cuts, cuts[1:]):
            L = sorted([q for q in ops if q[0] <= a+1e-4 and q[1] >= c-1e-4], key=lambda q: q[2]); y = y0
            for q in L:
                if q[2]-y > .05: s.solid(a, c, y, q[2], -t, 0)
                y = q[3]
            if y1-y > .05: s.solid(a, c, y, y1, -t, 0)
        for q in ops:
            for e in ((q[0]-.16,q[0],q[2],q[3]+.2),(q[1],q[1]+.16,q[2],q[3]+.2),(q[0],q[1],q[3],q[3]+.2)): s.bx(*e, -.06, .10, frame, .02)
            if len(q) > 4: # a pane that breaks later, bars round it
                s.quad(q[0], q[1], q[2], q[3], -t*.5, 'pane', glass=True); s.bx(q[0]-.2, q[1]+.2, q[2]-.16, q[2], -.1, .26, frame, .02); n = max(1, round((q[1]-q[0])/2.2)); [s.bx(q[0]+(q[1]-q[0])*i/n-.05, q[0]+(q[1]-q[0])*i/n+.05, q[2], q[3], -t*.6, -t*.4, frame, 0) for i in range(n+1)]
def flight(x0, x1, z0, z1, y0, y1, ax, m, rail=True):  # stairs from the x0/z0 end (y0) to the x1/z1 end (y1)
    a0, a1 = (x0, x1) if ax == 'x' else (z0, z1); w0, w1 = sorted((z0, z1) if ax == 'x' else (x0, x1)); L = math.hypot(a1-a0, y1-y0); a = math.atan2(y1-y0, abs(a1-a0)); sg = 1 if a1 > a0 else -1; n = max(3, int(abs(y1-y0)/.30)); mid = ((a0+a1)/2, (y0+y1)/2, (w0+w1)/2); d = .12
    if ax == 'x': tilted((mid[0]+sg*math.sin(a)*d, mid[1]-math.cos(a)*d+.04, mid[2]), (L+.1, .24, w1-w0), (0,0,sg*a))
    else: tilted((mid[2], mid[1]-math.cos(a)*d+.04, mid[0]+sg*math.sin(a)*d), (w1-w0, .24, L+.1), (-sg*a,0,0))
    for i in range(n):
        u0, u1 = a0+(a1-a0)*i/n, a0+(a1-a0)*(i+1)/n; y = y0+(y1-y0)*((i+1)/n if y1 > y0 else i/n); q = (u0, u1, y-.30, y, w0, w1) if ax == 'x' else (w0, w1, y-.30, y, u0, u1); bx(*q, m, .02, False)
    if rail:
        for w in (w0+.05, w1-.05): p, q = ((a0,y0+1.35,w),(a1,y1+1.35,w)) if ax == 'x' else ((w,y0+1.35,a0),(w,y1+1.35,a1)); rod(p, q, .05, 'iron', 7); [rod((p[0]+(q[0]-p[0])*i/5, p[1]+(q[1]-p[1])*i/5-1.35, p[2]+(q[2]-p[2])*i/5), (p[0]+(q[0]-p[0])*i/5, p[1]+(q[1]-p[1])*i/5, p[2]+(q[2]-p[2])*i/5), .035, 'iron', 6) for i in range(6)]
def rails(pts, y, m='logY'):  # a wooden railing along points
    for (a, b), (c, d) in zip(pts, pts[1:]):
        L = math.hypot(c-a, d-b); n = max(1, round(L/1.7)); rod((a,y+1.4,b),(c,y+1.4,d),.08,m,8); rod((a,y+.75,b),(c,y+.75,d),.05,m,7); [rod((a+(c-a)*i/n,y,b+(d-b)*i/n),(a+(c-a)*i/n,y+1.5,b+(d-b)*i/n),.08,m,8) for i in range(n+1)]; solid(min(a,c)-.07, max(a,c)+.07, y, y+1.45, min(b,d)-.07, max(b,d)+.07)
def gable(b, y, h, m, over=1.3, ax='x'):  # pitched roof under half a metre of snow, ridge along ax
    x0, x1, z0, z1 = b[0]-over, b[1]+over, b[2]-over, b[3]+over
    for sg in (-1, 1):
        half = ((z1-z0) if ax == 'x' else (x1-x0))/2; a = math.atan2(h, half); L = math.hypot(h, half); mx, mz = (x0+x1)/2, (z0+z1)/2
        for off, t, mm, sol in ((0, .3, m, True), (.34, .42, 'snow', False)):
            if ax == 'x': tb((mx, y+h/2+off, mz+sg*half/2), (x1-x0-(.0 if sol else .3), t, L), (sg*a,0,0), mm, .06, sol)
            else: tb((mx+sg*half/2, y+h/2+off, mz), (L, t, z1-z0-(.0 if sol else .3)), (0,0,-sg*a), mm, .06, sol)
    for e in ((b[0],b[1]) if ax == 'x' else (b[2],b[3])): # the triangles
        s = -1 if e in (b[0], b[2]) else 1; q = [(e,y,b[2]),(e,y,b[3]),(e,y+h*.93,(b[2]+b[3])/2)] if ax == 'x' else [(b[0],y,e),(b[1],y,e),((b[0]+b[1])/2,y+h*.93,e)]; quads(q, [(0,1,2),(2,1,0)], 'logY')
def logs(b, y0, y1, ks='nsew', r=.17):  # round logs on the corners of a wooden house
    for x in b[:2]:
        for z in b[2:]: [rod((x-.5,y,z),(x+.5,y,z),r,'logX',8) for y in np.arange(y0+.3,y1,.68)]; [rod((x,y+.34,z-.5),(x,y+.34,z+.5),r,'logZ',8) for y in np.arange(y0+.3,y1-.3,.68)]
def dummy(x, z, y, yaw, jk, pants='pantsA', pose=0, k=1.42):  # a shop dummy in ski clothes, our own: smooth head without a face, visible ball joints, on a round foot
    c, s = math.cos(yaw), math.sin(yaw); P = lambda a, b, d: (x+(a*c+d*s)*k, y+b*k, z+(-a*s+d*c)*k); turned([(0,0),(.26,0),(.26,.03),(0,.045)],x,y,z,'steel',20)
    arms = (((.34,1.02,.10),(.36,.78,.30)), ((.42,1.20,.16),(.36,1.46,.30)), ((.40,1.06,-.04),(.30,.88,.10)))[pose%3]; arm2 = (((-.34,1.04,.06),(-.32,.80,.20)), ((-.36,1.02,.12),(-.18,1.0,.32)), ((-.46,1.30,.06),(-.52,1.56,.10)))[pose%3]
    for sg in (-1, 1): wire([P(sg*.10,.06,.02),P(sg*.11,.46,.05),P(sg*.10,.88,0)],[.075,.085,.105],pants,10,4); wire([P(sg*.11,.05,-.05),P(sg*.11,.07,.14)],[.07,.06],'black',8,3)
    wire([P(0,.84,0),P(0,1.06,.01),P(0,1.30,0),P(0,1.42,0)],[.165,.155,.185,.09],jk,14,5); wire([P(0,1.42,0),P(0,1.50,0)],[.058,.055],'skin',10,2); sphere(.125*k,*P(0,1.60,.01),'skin',(.82,1.08,.95),16); turned([(0,.13),(.09,.11),(.128,.03),(.135,-.03),(0,-.02)],*[v*1. for v in P(0,1.655,0)],('jacketA','jacketB','jacketC')[(pose+1)%3],16)
    for sg, (e, h) in ((1, arms), (-1, arm2)): sphere(.075*k,*P(sg*.215,1.32,0),jk,n=10); wire([P(sg*.215,1.32,0),P(*e),P(*h)],[.066,.058,.046],jk,9,4); sphere(.06*k,*P(*h),'black',n=9)
    solid(x-.42, x+.42, y, y+2.45, z-.42, z+.42)
def bags(x, z, n, ax='x', rows=3, y=0.):  # sandbags
    R = random.Random(int(x*7+z*13))
    for r in range(rows):
        for i in range(n-(r%2)): u = (i+.5*(r%2)-(n-1)/2)*.92; o = ball(.5,(0,0,0),'sack',(1.0,.62,.40),10); o.data.transform(Matrix.Rotation(R.uniform(-.1,.1)+(0 if ax == 'x' else PI/2),4,'Z')); o.location = g(x+(u if ax == 'x' else 0), y+.18+r*.35, z+(0 if ax == 'x' else u)); OB.append(o)
    w = n*.46; solid(*((x-w,x+w,y,y+rows*.35,z-.3,z+.3) if ax == 'x' else (x-.3,x+.3,y,y+rows*.35,z-w,z+w)))
def crate(x, z, s=1.5, y=0., m='olive'): bx(x-s/2,x+s/2,y,y+s*.72,z-s/2,z+s/2,m,.05); [bx(x-s/2-.03,x+s/2+.03,y+h,y+h+.09,z-s/2-.03,z+s/2+.03,'iron',.02,False) for h in (.12,s*.72-.2)]; kit.crate_bits(x,z,s,y,m)
def pine(x, z, h=9., y=0., seed=1, col=True):  # a snowy fir: tiers that hang, white on top
    R = random.Random(seed); rod((x,y,z),(x,y+h*.95,z),.26,'bark',9,.05); n = max(5, int(h/1.15)); col and solid(x-.3,x+.3,y,y+h*.5,z-.3,z+.3)
    for i in range(n):
        t = i/(n-1); r = (1-t)**.8*h*.27+.25; yy = y+h*(.16+.80*t); m = 11; vs = [(x,yy+h*.13,z)]; [vs.append((x+math.cos(a)*q, yy-(.34 if j%2 == 0 else .02)*r*.8, z+math.sin(a)*q)) for j in range(m*2) for a in [j*PI/m+i*.7+R.uniform(-.08,.08)] for q in [r*(1. if j%2 == 0 else .62)*R.uniform(.9,1.08)]]
        quads(vs, [(0,1+(j+1)%(2*m),1+j) for j in range(2*m)]+[(0,1+j,1+(j+1)%(2*m)) for j in range(2*m)], 'fir'); w = [(x,yy+h*.135,z)]+[(x+(a-x)*.74,yy+h*.135+(b-yy-h*.13)*.70+.05,z+(c-z)*.74) for a, b, c in vs[1:]]; quads(w, [(0,1+(j+1)%(2*m),1+j) for j in range(2*m)], 'snowT')
def crag(x0, x1, z0, z1, y0, y1, seed=1, m='rock', sol=True, cap=True):  # a rock face: a lumpy block with snow on it
    kit.cliff(x0, x1, z0, z1, y0, y1, seed, m, cap); sol and solid(x0, x1, y0, y1, z0, z1); return
    R = random.Random(seed); nx, nz, ny = max(2,int((x1-x0)/1.6)), max(2,int((z1-z0)/1.6)), max(2,int((y1-y0)/1.7)); J = lambda q=.34: R.uniform(-q,q)
    def sheet(P, U, V, a, b, N, mm):
        vs = [tuple(P[i]+U[i]*u/a+V[i]*v/b+N[i]*(J() if 0 < v < b and 0 < u < a else 0)+(J(.2) if N[i] == 0 and 0 < u < a and 0 < v < b else 0) for i in range(3)) for v in range(b+1) for u in range(a+1)]; quads(vs, [(v*(a+1)+u, v*(a+1)+u+1, (v+1)*(a+1)+u+1, (v+1)*(a+1)+u) for v in range(b) for u in range(a)], mm)
    W, D, H = x1-x0, z1-z0, y1-y0; sheet((x0,y0,z1),(W,0,0),(0,H,0),nx,ny,(0,0,1),m); sheet((x1,y0,z0),(-W,0,0),(0,H,0),nx,ny,(0,0,-1),m); sheet((x1,y0,z1),(0,0,-D),(0,H,0),nz,ny,(1,0,0),m); sheet((x0,y0,z0),(0,0,D),(0,H,0),nz,ny,(-1,0,0),m); sheet((x0,y1,z1),(W,0,0),(0,0,-D),nx,nz,(0,1,0),'snow' if cap else m); sol and solid(x0, x1, y0, y1, z0, z1)
def group(f, x, z, yaw, y=0.): # build something round 0,0 and turn it into place, collisions too
    a, b = len(OB), len(SOL); f(); R = Matrix.Rotation(yaw,4,'Z')
    for o in OB[a:]:
        L = Matrix.Translation(o.location); o.data.transform(L); o.location = Vector((0,0,0)); o.data.transform(R); o.location = g(x,y,z)
    new = SOL[b:]; del SOL[b:]; c, s = math.cos(yaw), math.sin(yaw); T = lambda p: (x+p[0]*c+p[2]*s, y+p[1], z-p[0]*s+p[2]*c)
    for q in new:
        if 'b' in q: v = q['b']; p = ((v[0]+v[1])/2,(v[2]+v[3])/2,(v[4]+v[5])/2); z_ = (v[1]-v[0],v[3]-v[2],v[5]-v[4]); r = (0,0,0)
        else: p, z_, r = q['p'], q['s'], q['r']
        P = T(p); q4 = (yaw/(PI/2))%1
        if r == (0,0,0) and min(q4,1-q4) < 1e-3: w, d = (z_[0],z_[2]) if round(yaw/(PI/2))%2 == 0 else (z_[2],z_[0]); solid(P[0]-w/2,P[0]+w/2,P[1]-z_[1]/2,P[1]+z_[1]/2,P[2]-d/2,P[2]+d/2)
        elif r[0] == 0 and r[2] == 0: tilted(P, z_, (0,r[1]+yaw,0))
        else: e = (Matrix.Rotation(yaw,3,'Y')@Matrix.Rotation(r[0],3,'X')@Matrix.Rotation(r[1],3,'Y')@Matrix.Rotation(r[2],3,'Z')); X_ = e.to_euler('ZYX'); ry = math.asin(max(-1,min(1,e[0][2]))); rx = math.atan2(-e[1][2],e[2][2]); rz = math.atan2(-e[0][1],e[0][0]); tilted(P, z_, (rx,ry,rz))
# ── ground, with the two stairwells
slab(-X-8, X+8, -Z-8, Z+8, 0, .5, 'snow', None, HOLES); flat(-12, 12, -23, 46, .02, 'asph', cut=[]); flat(-17.6, -12.4, -23, 36, .17, 'paveG'); flat(12.4, 17.6, -23, 36, .17, 'paveG')
for sg in (-1, 1): solid(*sorted((sg*12,sg*17.6)), 0, .17, -23, 36); [bx(*sorted((sg*12,sg*12.4)), 0, .2, z+.02, z+1.98, 'curb', .04, False) for z in range(-23,36,2)]; bx(*sorted((sg*17.6,sg*17.9)), 0, .2, -23, 36, 'curb', .03, False)
[flat(-.1, .1, z, z+2.2, .035, 'line') for z in range(-14,36,5)]; [flat(x, x+1.1, -16.4, -13.2, .035, 'line') for x in np.arange(-11,11,2.1)]
flat(-57, -40.6, -30, 34, .02, 'snowP'); flat(40.6, 57, -30, 34, .02, 'snowP')
def heap_(x, z, r, h, seed): # snow the plough left behind
    R = random.Random(seed); n = 14; vs = [(x,h,z)]+[(x+math.cos(a)*r*q*k,h*(1-k)**.7*R.uniform(.85,1.1) if k < 1 else -.05,z+math.sin(a)*r*.62*q*k) for k in (.45,.75,1.) for i in range(n) for a in [i*2*PI/n] for q in [R.uniform(.86,1.12)]]; quads(vs, [(0,1+(i+1)%n,1+i) for i in range(n)]+[(1+k*n+i,1+k*n+(i+1)%n,1+(k+1)*n+(i+1)%n,1+(k+1)*n+i) for k in (0,1) for i in range(n)], 'snow'); solid(x-r*.5, x+r*.5, 0, h*.8, z-r*.3, z+r*.3)
[heap_(*q) for q in ((-14.6,-19.5,2.6,1.5,1),(14.8,30.5,2.8,1.7,2),(-14.9,31.6,2.4,1.3,3),(14.6,-20.6,2.4,1.4,4))]
# ── the lodge: bar and fire below, bunks above, a balcony over the square, stairs behind
with moved(-8,0):
    x0, x1, z0, z1 = LO
    flat(x0+.1, x1-.1, z0+.1, z1-.1, .04, 'woodX', cut=[HL])
    shell(LO, 0, F1, 'stoneD', 'logX', dict(e=[(2.0,4.4,0,3.5),(6.4,9.6,1.3,3.6,1),(13.0,15.4,0,3.5)], n=[(.8,3.0,0,3.5),(11,13.6,1.3,3.5,1)], w=[(3.0,5.4,0,3.5),(10.4,13.4,1.3,3.5,1)], s=[(2.2,5.2,1.3,3.5,1),(10.8,13.2,0,3.5)]), style='lodge'); kit.quoins(LO, 0, F1-.1); kit.lodge_in(F1, F2)
    ST0 = (-23.8,-15.8,-10.4,-7.6)  # inner stairs: hole in the upper floor
    slab(x0+.5, x1-.5, z0+.5, z1-.5, F1+.1, .4, 'woodZ', 'logX', [ST0]); flight(-16.0, -23.8, -10.4, -7.6, .04, F1+.1, 'x', 'darkX'); rails([(-23.8,-7.5),(-15.7,-7.5),(-15.7,-10.4)], F1+.1)
    shell(LO, F1, F2, 'logX', 'woodX', dict(e=[(2.4,4.8,.1,3.5),(6.2,11.8,1.2,3.9,1),(13.2,15.6,.1,3.5)], n=[(5,8,1.3,3.5,1)], w=[(8.9,11.3,.1,3.5),(13,15.6,1.3,3.5,1)], s=[(5,8,1.3,3.5,1)]), style='lodge'); logs(LO, F1, F2); gable(LO, F2, 5.2, 'roof'); kit.timber_roof(LO, F2, 5.2); kit.stack(-26.4, -.4, F2+3.0, F2+7.0)
    quads([(x0+.5,F2-.02,z0+.5),(x1-.5,F2-.02,z0+.5),(x1-.5,F2-.02,z1-.5),(x0+.5,F2-.02,z1-.5)], [(0,1,2,3)], 'woodX'); solid(x0, x1, F2-.1, F2+.2, z0, z1); [bx(x0+.5,x1-.5,F2-.55,F2-.02,z-.2,z+.2,'darkX',.04,False) for z in (-7,-2,3)]; [bx(x0+.5,x1-.5,F1-.75,F1-.3,z-.2,z+.2,'darkX',.04,False) for z in (-5.6,-1,3)]
    bx(-13,-10,F1-.2,F1+.1,-10,6,'woodZ',.03); rails([(-13,-10),(-10,-10),(-10,6),(-13,6)], F1+.1); [bx(-10.5,-10.1,0,F1-.2,z-.2,z+.2,'logY',.04) for z in (-9.6,-2,5.6)]
    bx(-32.4,-29,F1-.2,F1+.1,-2.4,2.2,'woodZ',.03); flight(-30.7, -30.7, 0, 0, 0, 0, 'z', 'woodZ') if False else flight(-32.4, -29.4, 11.4, 2.2, 0, F1+.1, 'z', 'woodZ'); rails([(-29,-2.4),(-32.4,-2.4),(-32.4,2.2)], F1+.1)
    # inside: bar, chimney, tables, bunks
    bx(-27.6,-22.4,0,1.65,-4.2,-3.0,'darkX',.05); bx(-27.8,-22.2,1.65,1.8,-4.4,-2.8,'woodX',.04); shelves(-27.6,-22.6,-7.0,-6.4,(1.6,2.7,3.7),'woodX','darkY',4.5,'n'); R = random.Random(4)
    for y in (1.6,2.7,3.7): [turned([(0,0),(.10,0),(.10,.34),(.04,.46),(.04,.62),(0,.62)],-27.3+i*.42,y,-6.7,R.choice(('green','brass','plum','pane','red')),9) for i in range(11) if R.random() < .8]
    bx(-17.2,-14.2,0,F1-.3,-1.6,.6,'stoneD',.05) if False else None; bx(-28.5,-27.2,0,F1-.3,-1.6,.6 if False else .8,'stoneD',.06); bx(-27.3,-26.9,.3,1.9,-1.0,.2,'black',.02,False); sphere(.45,-27.0,.6,-.4,'burn',(.6,.7,1),10); LAMPS.append((-26.4,1.0,-.4,260)); bx(-27.4,-26.6,2.1,2.35,-1.9,1.1,'darkZ',.04)
    for x, z in ((-20.4,-4.6),(-16.4,-3.4)): turned([(0,0),(.7,0),(.7,.06),(.12,.14),(.12,1.35),(1.25,1.38),(1.25,1.5),(0,1.5)],x,0,z,'woodX',26); solid(x-1,x+1,0,1.5,z-1,z+1); [turned([(0,0),(.34,0),(.34,.85),(.4,.88),(.4,1.0),(0,1.0)],x+math.cos(a)*1.75,0,z+math.sin(a)*1.75,'darkY',14) for a in (.3,2.4,4.3)]
    [hang(x,F1-.4,3.4,z,.44,'brass',240) for x, z in ((-25,-4),(-20.4,-4.6),(-16.4,-1.2))]; [hang(x,F2-.5,F1+3.5,z,.44,'brass',240) for x, z in ((-25,-6),(-25,3),(-17.4,1))]
    for z in (-6.4,.8,4.6): # bunk beds
        for y in (.5,2.3): bx(-28.3,-24.6,F1+y,F1+y+.16,z,z+1.6,'woodX',.03); bx(-28.2,-24.7,F1+y+.16,F1+y+.42,z+.08,z+1.52,'olive',.08,False); bx(-28.2,-27.3,F1+y+.42,F1+y+.60,z+.2,z+1.4,'clothW',.08,False)
        [bx(x-.08,x+.08,F1+.1,F1+3.4,q-.08,q+.08,'logY',.02) for x in (-28.3,-24.6) for q in (z,z+1.6)]
    bx(-19.6,-16.8,F1+.1,F1+1.5,1.4,3.0,'darkX',.04); crate(-15.2,-5.2,1.5,F1+.1); crate(-23.0,5.4,1.6,F1+.1)
# ── the ski shop: workshop below, showroom above
with moved(8,0):
    x0, x1, z0, z1 = SH
    flat(x0+.1, x1-.1, z0+.1, z1-.1, .04, 'conc', cut=[HS])
    shell(SH, 0, F1, 'corr', 'conc', dict(w=[(1.4,4.6,0,3.9),(7.2,11.6,1.0,3.7,1),(15.4,17.8,0,3.5)], n=[(4.4,6.8,0,3.5),(9.6,12.6,1.3,3.5,1)], e=[(3.4,5.8,0,3.5),(9.4,12.4,1.3,3.5,1)], s=[(3.0,7.4,1.0,3.7,1),(10.6,13.0,0,3.5)]), frame='trimD', style='shop'); kit.shop_in(F1, F2); kit.rooms2(F1, F2); kit.shop_out(F1, F2)
    ST1 = (15.8,23.8,12.6,15.4); slab(x0+.5, x1-.5, z0+.5, z1-.5, F1+.1, .4, 'woodX', 'white', [ST1]); flight(16.0, 23.8, 12.6, 15.4, .04, F1+.1, 'x', 'iron'); rails([(23.8,12.5),(15.7,12.5),(15.7,15.4)], F1+.1, 'steel')
    shell(SH, F1, F2, 'woodX', 'cream', dict(w=[(2.6,8.6,.7,4.0,1),(11.0,13.4,.1,3.5)], n=[(3,6,1.2,3.6,1),(9.8,12.2,.1,3.5)], e=[(6,10,1.2,3.6,1),(14.0,16.4,.1,3.5)], s=[(4,11,1.0,3.8,1)]), frame='trimD', style='shop'); quads([(x0+.5,F2-.13,z0+.5),(x1-.5,F2-.13,z0+.5),(x1-.5,F2-.13,z1-.5),(x0+.5,F2-.13,z1-.5)], [(0,1,2,3)], 'white')
    slab(x0-.6, x1+.6, z0-.6, z1+.6, F2+.5, .6, 'snow', 'trimD'); [bx(*q,F2+.4,F2+1.15,*w,'trimD',.03) for q, w in (((x0-.7,x1+.7),(z0-.7,z0-.4)),((x0-.7,x1+.7),(z1+.4,z1+.7)),((x0-.7,x0-.4),(z0-.7,z1+.7)),((x1+.4,x1+.7),(z0-.7,z1+.7)))]; ac(24,F2+.5,4); ac(18,F2+.5,10)
    bx(10.4,13,F1-.2,F1+.1,6.0,10.4,'iron',.03); rails([(13,6.0),(10.4,6.0),(10.4,10.4),(13,10.4)], F1+.1, 'steel'); [bx(10.6,10.9,0,F1-.2,z-.15,z+.15,'steel',.02) for z in (6.3,10.1)]
    bx(18.0,22.4,F1-.2,F1+.1,-7.2,-4,'iron',.03); rails([(18.0,-4),(18.0,-7.2),(22.4,-7.2)], F1+.1, 'steel'); flight(30.6, 22.4, -7.2, -4.6, 0, F1+.1, 'x', 'iron')
    bx(29,32.4,F1-.2,F1+.1,-.8,2.6,'iron',.03); rails([(29,-.8),(32.4,-.8),(32.4,2.6)], F1+.1, 'steel'); flight(29.4, 32.4, 11.6, 2.6, 0, F1+.1, 'z', 'iron')
    def skis(x, y, z, dx, dz, n, L=2.7): # pairs of skis leaning in a row
        for i in range(n): m = ('red','busB','jacketA','white','jacketC','teal')[i%6]; p, q = x+dx*i*.42, z+dz*i*.42; [tb((p+dx*e*.06,y+L*.5,q+dz*e*.06),(.05+.10*abs(dx),L,.05+.10*abs(dz)),(0,0,0),m,.02,False) for e in (-1,1)]
    bx(15,20.6,0,1.5,-2.6,-1.3,'woodX',.05); [bx(16+i*1.6,16.4+i*1.6,1.5,1.95,-2.3,-1.7,'red' if i%2 else 'iron',.04,False) for i in range(3)]; shelves(24,28.2,-3.2,-2.3,(.6,1.9,3.2),'steel','iron',4.4); [crate(24.8+i*1.4,-2.75,.95,y,('olive','jacketB','cartonB' if False else 'woodX')[(i+int(y))%3]) for i in range(3) for y in (.6,1.9)]
    bx(14,18.4,F1+.1,F1+1.55,-2.8,-1.6,'woodX',.04) if False else None; [bx(23.4,27.6,F1+.1,F1+1.4,z,z+1.2,'woodX',.05) for z in (3.0,9.4)]; [cloth_ for cloth_ in ()]; skis(16.6,F1+.1,-3.2,1,0,12); skis(28.2,F1+.1,4.6,0,1,9); bx(26.8,28.3,F1+.1,F1+1.7,12.2,15.2,'darkX',.05)
    [hang(x,F1-.4,3.6,z,.42,'white',240) for x, z in ((17,8),(24,9),(20,-1))]; [hang(x,F2-.3,F1+3.7,z,.42,'white',240) for x, z in ((17,2),(24,6),(18,10))]
# ── ice cellar under the square
x0, x1, z0, z1 = CEL; bx(-35,35,CY-.4,CY,z0-.5,z1+.5,'ice',0); 
for a, b in ((z0-.6,z0),(z1,z1+.6)): bx(-35,35,CY,-.02,a,b,'rockD',0)
[bx(a,b,CY,-.02,z0,z1,'rockD',0) for a, b in ((-35.6,-35),(35,35.6))]; [bx(x,x+6,-.62,-.12,z0-.1,z1+.1,'rockD',0) for x in range(-27,27,6)]; flight(-27, -35, 1.2, 3.4, CY, .04, 'x', 'stoneD'); flight(27, 35, 1.2, 3.4, CY, .04, 'x', 'stoneD')
for x in (-22,-14.7,-7.3,0,7.3,14.7,22): bx(x-.25,x+.25,CY,-.5,z0,z0+.4,'logY',.04); bx(x-.25,x+.25,CY,-.5,z1-.4,z1,'logY',.04); bx(x-.25,x+.25,-1.05,-.5,z0,z1,'logZ',.04,False); hang(x+3.4,-.5,-1.7,3.5,.34,'iron',200)
for x, z, n in ((-19,5.0,3),(-10,1.9,3),(4,5.0,3),(12.5,1.9,2),(20,5.0,3)): [bx(x+i*1.25,x+1.15+i*1.25,CY+j*.95,CY+.9+j*.95,z-.6,z+.6,'ice',.06) for i in range(n) for j in range(2 if i < n-1 else 1)]
rails([(-35,.9),(-27,.9)], .04); rails([(27,.9),(35,.9)], .04, 'steel'); [bx(*q,-.4,.04,3.4,6,'woodX' if q[0] < 0 else 'conc',.02) for q in ((-35,-27),(27,35))]
# ── the platform: concrete, two stairs, the wheel house
with moved(0,-8):
    P0 = (-11,13,-26,-16); bx(P0[0],P0[1],0,PY,P0[2],P0[3],'conc',.05); flat(P0[0],P0[1],P0[2],P0[3],PY+.015,'paveG'); [bx(P0[0]+i*2.4+.2,P0[0]+i*2.4+2.2,.5,PY-.5,P0[3],P0[3]+.10,'stoneD',.03,False) for i in range(10)]
    flight(-19.4, -11, -22, -18.6, 0, PY, 'x', 'conc'); flight(6.4, 9.8, -9.6, -16, 0, PY, 'z', 'conc'); rails([(-11,-18.6),(-11,-16.1),(6.4,-16.1)], PY, 'steel'); rails([(9.8,-16.1),(12.9,-16.1),(12.9,-21)], PY, 'steel'); crate(16,-24,2.2,0); crate(15.2,-21.4,1.7,0); bx(13,16.4,1.75 if False else 0,1.9,-25.9,-22.9,'olive',.05) if False else None
    bx(-11.0,-10.8,PY,PY+3.3,-26.0+7.45,-16.1,'woodX',.02); [bx(-11.06,-10.74,PY,PY+3.4,z-.09,z+.09,'darkX',.02,False) for z in (-18.5,-16.15)]; bx(-11.12,-10.68,PY+3.4,PY+3.55,-18.7,-15.95,'snowT',.03,False)
    for x in (-6.5,8.5): [bx(x-.35,x+.35,PY,PY+6.4,z-.35,z+.35,'steel',.05) for z in (-25,-18)]
    tb((1,PY+6.9,-21.5),(18.4,.4,10.6),(.10,0,0),'corr',.05); tb((1,PY+7.3,-21.5),(18.0,.4,10.2),(.10,0,0),'snow',.1,False); turned([(0,0),(.4,0),(.4,.5),(3.0,.55),(3.3,.42),(3.3,.78),(3.0,.68),(.4,.9),(0,.9)],1,PY+4.9,-21.5,'groom',40); rod((1,PY+5.6,-21.5),(1,PY+6.8,-21.5),.3,'iron',12)
    for s in (-1,1): wire([(1+s*3.2,PY+5.5,-21.5),(1+s*3.2,PY+7.5,-40),(1+s*3.4,PY+22,-95)],.07,'iron',6,6)
    bx(-5.4,-1.2,PY,PY+3.6,-25.6,-22.8,'busB',.08); bx(-5.0,-1.6,PY+1.5,PY+3.1,-22.8,-22.74,'pane',0,False); bx(-5.6,-1.0,PY+3.6,PY+3.8,-25.8,-22.6,'snow',.06); bx(3.2,7.2,PY,PY+1.5,-19.2,-18.2,'conc',.05); bags(-8.4,-17.0,5,'x',3,PY)
# ── the ski bus (walk through it), front to the south
def bus(x, z):
    w, L = 2.2, 7.6; bx(x-w,x+w,.75,.95,z-L,z+L,'black',.02); [bx(x+s*w-.08*s-.06,x+s*w-.08*s+.06,.95,2.2,a,b,'busB',.03) for s, a, b in ((-1,z-L,z-1.2),(-1,z+1.2,z+L),(1,z-L,z-4.0),(1,z-1.6,z+L))]
    [bx(x+s*w-.14*s-.05,x+s*w-.14*s+.05,2.2,3.9,q-.09,q+.09,'busW',.02) for s in (-1,1) for q in np.arange(z-L+.1,z+L,1.9) if not (s < 0 and abs(q-z) < 1.1) and not (s > 0 and z-3.9 < q < z-1.7)]; bx(x-w,x+w,3.9,4.5,z-L,z+L,'busW',.22); bx(x-w+.2,x+w-.2,4.5,4.8,z-L+.3,z+L-.3,'snow',.14,False)
    for e in (-1,1): bx(x-w,x+w,.95,2.3,z+e*L-.12,z+e*L+.12,'busB',.05); [bx(x+s*w-.1*s-.08,x+s*w-.1*s+.08,2.3,3.9,z+e*L-.1,z+e*L+.1,'busW',.02) for s in (-1,1)]; [turned([(0,.0),(.26,.02),(.3,-.05),(0,-.05)],0,0,0,'lampW' if e > 0 else 'lampR',16) and OB.pop() for _ in ()]; [bx(x+s*1.5-.28,x+s*1.5+.28,1.2,1.62,z+e*(L+.1)-.04,z+e*(L+.1)+.04,'lampW' if e > 0 else 'lampR',.03,False) for s in (-1,1)]; bx(x-w-.05,x+w+.05,.5,.85,z+e*(L+.12)-.12,z+e*(L+.12)+.12,'chrome',.06)
    for s in (-1,1):
        for q in (-4.9,4.6): o = spin([(0,.42),(.45,.42),(.55,.5),(.92,.46),(1.0,.3),(1.0,0),(0,0)],0,0,0,'rub',26); o.data.transform(Matrix.Rotation(s*PI/2,4,'Y')); o.location = g(x+s*(w-.35), 1.0, z+q); OB.append(o); o = spin([(0,.06),(.4,.05),(.44,0)],0,0,0,'chrome',18); o.data.transform(Matrix.Rotation(s*PI/2,4,'Y')); o.location = g(x+s*(w+.07), 1.0, z+q); OB.append(o)
        bx(x+s*w-.16,x+s*w+.16,0,.75,z-L,z+L,'black',.02); [bx(x+s*1.35-.5,x+s*1.35+.5,.95,1.65,q-.4,q+.4,'plum',.08) or bx(x+s*1.35-.5,x+s*1.35+.5,1.6,2.75,q+.28,q+.45,'plum',.06) for q in [z+a for a in ((-.5,1.1,2.6) if s > 0 else (-3.5,-2.1,2.5))]]; [solid(x+s*(w-1.0),x+s*w,.95,2.1,z+a-1.12,z+a+1.12) for a in (-5.6,4.6)]; solid(x-1.9,x+1.9,.95,1.7,z-L+.2,z-L+1.0) if s > 0 else solid(x-1.6,x-.6,.95,2.4,z+5.8,z+7.3)
    for a, b in ((x-w-1.0,x-w),(x+w,x+w+1.0)): q = z if a < x else z-2.8; bx(a,b,0,.45,q-1.1,q+1.1,'steel',.03)
from snow_kit import ghost, shuttle, piste, mannequin, cabin as cabin_; dummy_ = dummy; dummy = lambda *a, **k: (ghost(dummy_, *a, **k), mannequin(*a, **k)); ghost(bus,-6.4,9.5); shuttle(-6.4,9.5)
# ── the groomer: tracks, cab, blade (climb it)
def groomer(x, z):
    for s in (-1,1): bx(x-3.6,x+3.0,.25,1.35,z+s*2.0-.65,z+s*2.0+.65,'rub',.3,True,2); [bx(x-3.5+i*.42,x-3.32+i*.42,1.33,1.45,z+s*2.0-.68,z+s*2.0+.68,'steel',.01,False) for i in range(15)]; [rod((x-2.9+i*1.3,.8,z+s*2.0-.72),(x-2.9+i*1.3,.8,z+s*2.0+.72),.42,'iron',14) for i in range(5)]
    bx(x-3.4,x+2.6,1.0,1.95,z-1.4,z+1.4,'groom',.12,True,2); bx(x-.6,x+2.2,1.95,3.9,z-1.5,z+1.5,'pane',.25,True,2); [bx(x+a-.08,x+a+.08,1.95,3.9,z+s*1.5-.08,z+s*1.5+.08,'groom',.03,False) for a in (-.6,2.2) for s in (-1,1)]; bx(x-.8,x+2.4,3.9,4.15,z-1.65,z+1.65,'groom',.1); bx(x-3.2,x-.9,1.95,2.7,z-1.2,z+1.2,'black',.08)
    bx(x+3.9,x+4.2,.1,1.7,z-3.0,z+3.0,'groom',.06); [rod((x+2.4,1.1,z+s*1.0),(x+4.0,.8,z+s*1.0),.12,'steel',8) for s in (-1,1)]; [sphere(.17,x+2.0,4.3,z+s*1.2,'lampW',n=10) for s in (-1,1)]
ghost(groomer,6.4,-4.4); piste(6.4,-4.4)
# ── a cable car cabin set down on beams, doors open on both sides
def gondola(x, z):
    [bx(x-3.2,x+3.2,0,.4,z+s*1.4-.25,z+s*1.4+.25,'logX',.05) for s in (-1,1)]; bx(x-3.0,x+3.0,.4,.62,z-2.1,z+2.1,'steel',.05)
    for s in (-1,1):
        for a, b in ((x-3.0,x-1.0),(x+1.0,x+3.0)): bx(a,b,.62,1.9,z+s*2.05-.1,z+s*2.05+.1,'cabin',.06); bx(a+.12,b-.12,1.9,3.5,z+s*2.05-.04,z+s*2.05+.04,'steel',0,False) if False else quads([(a,1.9,z+s*2.05),(b,1.9,z+s*2.05),(b,3.5,z+s*2.05),(a,3.5,z+s*2.05)],[(0,1,2,3)],'pane',glass=True)
        bx(x+s*2.95-.1,x+s*2.95+.1,.62,1.9,z-2.05,z+2.05,'cabin',.06); quads([(x+s*2.95,1.9,z-2.0),(x+s*2.95,1.9,z+2.0),(x+s*2.95,3.5,z+2.0),(x+s*2.95,3.5,z-2.0)],[(0,1,2,3)],'pane',glass=True); [bx(x+s*a-.09,x+s*a+.09,1.9,3.5,z+q*2.05-.09,z+q*2.05+.09,'cabin',.03) for a in (1.0,2.95) for q in (-1,1)]
    bx(x-3.1,x+3.1,3.5,3.95,z-2.2,z+2.2,'cabin',.2,True,2); bx(x-2.8,x+2.8,3.95,4.2,z-1.9,z+1.9,'snow',.12,False); rod((x,4,z),(x,5.8,z+.2),.16,'iron',10); bx(x-1.3,x+1.3,5.6,6.0,z,z+.4,'iron',.06,False)
ghost(gondola,6.6,21.5); cabin_(6.6,21.5)
# ── soldiers have moved in: sandbags, crates, a radio post, nets
[bags(*q) for q in ((-1.4,-12.0,6),(12.6,3.0,5,'z'),(-13.4,-3.6,5,'z'),(-9.6,24.6,6),(3.0,30.6,6),(29,24.4,6),(-29,16.6,6),(-45,-18.4,5),(46,-6.4,5),(-50,30.6,5),(50,24.6,5))]
[crate(*q) for q in ((-10.8,-9.6,1.7),(-9.0,-10.2,1.2),(11.2,12.2,1.7),(10.6,14.0,1.3),(-11.0,.6,1.4),(56,18,1.8),(54.4,18.8,1.3),(-56,1.4,1.8),(-22.6,20.6,1.9),(-20.6,21.2,1.4),(22,26.8,1.9),(24,27.6,1.4),(33,-13.6,1.9),(35,-14.2,1.4),(-34,-18.4,2.0),(-32,-19.0,1.4),(-10.6,33.4,1.8),(19.6,-9.0,1.5))]
with moved(8,-6): rod((20.6,0,-20),(20.6,13,-20),.12,'steel',9); [rod((20.6,11,-20),(20.6+a,0,-20+b),.03,'iron',5) for a, b in ((4,2),(-3,4),(1,-5))]; bx(18.4,22.8,0,1.5,-18.6,-17.2,'woodX',.05); bx(19,20.4,1.5,2.4,-18.3,-17.5,'olive',.05); [rod((x,0,z),(x,4.6,z),.08,'logY',7) for x in (17.6,23.8) for z in (-21.4,-16.6)]; tb((20.7,4.7,-19),(7.2,.10,6.0),(.05,0,.03),'olive',.02)
with moved(-6,-6): bx(-24.6,-19.6,.25,3.7,-16.6,-13.8,'olive',.06); [bx(a,a+.14,.25,3.7,-13.8,-13.68,'olive',.03,False) for a in np.arange(-24.4,-19.7,.5)]; bx(-24.4,-19.8,0,.25,-16.4,-14.0,'iron',0); bx(-24.8,-19.4,3.7,3.95,-16.8,-13.6,'snow',.1,False)
[lamppost(sg*15,z,-sg,0,7.4) for sg, z in ((-1,-13),(1,-10.5),(-1,14),(1,23),(-1,28))]
# ── fences: boards with gaps, so a yard has more than one way in
def boards(x0, x1, z0, z1, h=2.7, m='logY'):
    n = max(1, round(max(x1-x0,z1-z0)/.42)); ax = x1-x0 > z1-z0
    for i in range(n): t = (i+.5)/n; hh = h*(1+.05*math.sin(i*2.4)); bx(*((x0+(x1-x0)*t-.19,x0+(x1-x0)*t+.19,0,hh,z0-.05,z0+.05) if ax else (x0-.05,x0+.05,0,hh,z0+(z1-z0)*t-.19,z0+(z1-z0)*t+.19)), m, .02, False)
    [bx(*((x0,x1,y,y+.18,z0+.05,z0+.14) if ax else (x0+.05,x0+.14,y,y+.18,z0,z1)), 'darkX', .02, False) for y in (.6,h-.7)]; bx(*((x0,x1,h*1.03,h*1.03+.12,z0-.12,z0+.12) if ax else (x0-.12,x0+.12,h*1.03,h*1.03+.12,z0,z1)), 'snow', .04, False); solid(*((x0,x1,0,h,z0-.12,z0+.14) if ax else (x0-.12,x0+.14,0,h,z0,z1)))
[boards(*q) for q in ((-57.4,-48,-21,-21),(-44.6,-37,-21,-21),(-57.4,-52,27.6,27.6),(-48,-40,27.6,27.6),(-21,-21,9.4,15.6),(-21,-21,19.0,26),(-21,-21,29.4,35.8),(21,21,28.8,35.8),(37,45,20.4,20.4),(49,57.4,20.4,20.4),(21,21,-14,-5.6,3.5),(-21,-21,-22.6,-15.2,3.5),(21,21,18.6,25.4),(40,48,-11.6,-11.6),(51.6,57.4,-11.6,-11.6))]
# ── the lodge yard: an ice rink, a wood shed, a fire with benches, a hot tub
RX = (-56,-43.4,9.4,24.4); flat(*RX, .05, 'ice')
for a, b, c, d in ((RX[0],-52,RX[2],RX[2]),(-48.4,RX[1],RX[2],RX[2]),(RX[0],RX[1],RX[3],RX[3]),(RX[0],RX[0],RX[2],RX[3]),(RX[1],RX[1],RX[2],14.4),(RX[1],RX[1],18.4,RX[3])): bx(min(a,b)-.09,max(a,b)+.09,0,1.45,min(c,d)-.09,max(c,d)+.09,'white',.04); bx(min(a,b)-.11,max(a,b)+.11,1.45,1.56,min(c,d)-.11,max(c,d)+.11,'red',.03,False)
for z, s_ in ((10.6,1),(23.2,-1)): [rod((-49.7+a,.05,z),(-49.7+a,1.75,z),.06,'red',8) for a in (-1.2,1.2)]; rod((-50.9,1.75,z),(-48.5,1.75,z),.06,'red',8); solid(-51,-48.4,1.6,1.8,z-.08,z+.08)
WS = (-56.6,-48.6,-15.6,-9.6); shell(WS, 0, 3.7, 'logX', 'woodX', dict(e=[(1.6,4.2,0,3.2)], s=[(2.4,5.0,0,3.2)])); tb(((WS[0]+WS[1])/2,4.1,(WS[2]+WS[3])/2),(9.4,.3,7.6),(0,0,-.07),'roof',.05); tb(((WS[0]+WS[1])/2,4.45,(WS[2]+WS[3])/2),(9.2,.45,7.4),(0,0,-.07),'snow',.1,False)
def wood(x, z, n, rows, ax='x'): # split logs in a stack
    for r in range(rows):
        for i in range(n): u = i*.42+(r%2)*.21; rod(*(((x+u,.24+r*.36,z-.55),(x+u,.24+r*.36,z+.55)) if ax == 'x' else ((x-.55,.24+r*.36,z+u),(x+.55,.24+r*.36,z+u))), .20, 'bark' if (i+r)%3 else 'woodX', 7)
    solid(*((x-.2,x+n*.42,0,rows*.36+.1,z-.55,z+.55) if ax == 'x' else (x-.55,x+.55,0,rows*.36+.1,z-.2,z+n*.42)))
wood(-55.8,-14.4,9,6); wood(-47.6,-15.2,12,5,'z'); wood(-44.8,-6.6,11,5)
turned([(1.0,0),(1.3,.1),(1.3,.55),(1.0,.55),(1.0,.12),(0,.12)],-50.6,0,-1.6,'stoneD',20); sphere(.55,-50.6,.35,-1.6,'burn',(1,.5,1),10); LAMPS.append((-50.6,1.4,-1.6,260)); solid(-51.8,-49.4,0,.55,-2.8,-.4); [(rod((-50.6+math.cos(a)*3.2-math.sin(a)*1.3,.42,-1.6+math.sin(a)*3.2+math.cos(a)*1.3),(-50.6+math.cos(a)*3.2+math.sin(a)*1.3,.42,-1.6+math.sin(a)*3.2-math.cos(a)*1.3),.42,'bark',12), solid(-50.6+math.cos(a)*3.2-.9,-50.6+math.cos(a)*3.2+.9,0,.84,-1.6+math.sin(a)*3.2-.9,-1.6+math.sin(a)*3.2+.9)) for a in (.4,2.4,4.4)]
turned([(0,0),(1.9,0),(2.0,1.5),(1.75,1.5),(1.7,1.2),(0,1.2)],-43.6,0,3.6,'woodY',26); disc(-43.6,3.6,0,1.72,1.24,'water',26); solid(-45.4,-41.8,0,1.5,1.8,5.4)
# ── the shop yard: a practice slope with a tow, the garage, hoardings to run along
SL = (43,56,-32,-15); [tb((49.5,1.55,-22.6),(13,.5,13.6),(.24,0,0),'snow',.1)]; bx(43,56,0,3.0,-35,-29.2,'snow',.2); [rod((44.2,0,z),(44.2,h,z),.10,'steel',8) for z, h in ((-17,3.4),(-31,6.2))]; wire([(44.2,3.3,-17),(44.2,4.2,-24),(44.2,6.1,-31)],.035,'iron',5,4); [bx(*q,'red',.03) for q in ((46.8,47.0,.9,2.4,-20.2,-20.0),(51.6,51.8,1.6,3.1,-23.2,-23.0),(48.8,49.0,2.4,3.9,-26.4,-26.2))]
bx(43,43.3,3.0,6.2,-34.6,-29.6,'logY',.03); bx(42.9,43.4,6.2,6.4,-34.7,-29.5,'snow',.04,False); bx(46.4,53,3.0,4.3,-29.5,-29.25,'logY',.03)
GA = (47,56.4,3,13); shell(GA, 0, 4.4, 'corrB', 'conc', dict(w=[(1.6,5.6,0,3.7),(7.4,9.2,1.3,3.2,1)], s=[(3.6,6.0,0,3.4)], n=[(5.4,7.8,0,3.4)]), frame='trimD'); flat(47.1,56.3,3.1,12.9,.04,'conc'); slab(46.5,56.9,2.5,13.5,4.9,.4,'snow','trimD'); hang(51.6,4.4,3.3,8,.42,'white',240)
def sled(x, z, col, yaw=0.): # a snowmobile: two skis, a belt, a long seat
    def f():
        bx(-.42,.42,.12,.62,-.2,2.0,'rub',.12,False,2); [bx(s*.62-.12,s*.62+.12,.03,.12,-2.3,-.7,'black',.03,False) or rod((s*.62,.1,-1.5),(s*.34,.7,-1.2),.05,'steel',7) for s in (-1,1)]; bx(-.62,.62,.45,1.05,-1.9,.1,col,.18,False,2); bx(-.4,.4,.9,1.3,-1.2,-.2,col,.14,False,2); tb((0,1.55,-1.0),(.8,.55,.04),(.5,0,0),'pane',.01,False); bx(-.34,.34,.62,1.12,.0,1.9,'black',.12,False,2); rod((-.55,1.5,-.45),(.55,1.5,-.45),.045,'black',8); solid(-.7,.7,0,1.25,-2.1,2.0)
    kit.ghost(group, f, x, z, yaw); group(lambda: kit.snowmobile(col), x, z, yaw)
E_ = [(50.2,6.0,'groom',0),(53.4,6.4,'busB',0),(43.6,-3.6,'jacketA',PI/2),(-13.9,20.4,'groom',0),(16.0,10.6-24.2,'busB',0)]
bx(40.6,40.9,0,4.2,-9.0,-2.0,'woodY',.03) if False else None; [(bx(x0,x1,0,4.6,z0,z1,m,.04), [bx(x0-.12,x1+.12,4.6,4.75,z0-.12,z1+.12,'snow',.04,False)]) for x0, x1, z0, z1, m in ((44.4,44.8,14.6,18.6,'busB'),(41.4,48.4,28.4,28.8,'groom'),(-41.4,-41.0,-14.4,-7.4,'olive'),(-52,-45,31.4,31.8,'jacketB'))]
[sled(x,z,c,a) for x, z, c, a in E_]; skis(43,0,1.6,0,1,9); rails([(42.8,1.2),(42.8,5.4)], 0)
[kit.hoard(*q) for q in ((44.4,44.8,14.6,18.6,'busB',0),(41.4,48.4,28.4,28.8,'groom',1),(-41.4,-41.0,-14.4,-7.4,'olive',2),(-52,-45,31.4,31.8,'jacketB',3))]; kit.pistemap(21.0,-17.0,-9.6,2.95,7.3); kit.yards(F1, PY); kit.kiosk(-15.1, 6.5)
# fuel store in the north east corner: two tanks on a frame, a roof of snow
bx(22.8,27.8,0,.4,-17.6,-14.2,'conc',.05); [rod((23.1,1.75,z),(27.5,1.75,z),.78,'olive',22) for z in (-16.75,-15.05)]; [bx(x-.08,x+.08,.4,3.4,z-.08,z+.08,'iron',.02,False) for x in (22.95,27.65) for z in (-17.5,-14.3)]; bx(22.6,28.0,3.4,3.6,-17.8,-14.0,'corr',.03,False); bx(22.7,27.9,3.6,3.9,-17.7,-14.1,'snow',.1,False); solid(22.8,27.8,.4,3.9,-17.6,-14.2)
[bush(x,z,r,0,1,60+i) for i, (x, z, r) in enumerate(((-19.4,9.0,.7),(-39,17.4,.9),(19.4,-5.2,.7),(39,16.6,.8),(-30,31.4,1.0),(27,33.4,.9),(-20,-15.6,.8),(23.6,-17.0,.8),(-54.6,-27,1.0),(40.6,-26,.9)))]
# ── ski class on the south side, window dummies, terrace, showroom
for i, (x, z, a, j) in enumerate(((42.6,26.0,2.9,'jacketA'),(45.4,26.6,3.3,'jacketB'),(48.2,26.0,3.0,'jacketC'),(51.0,26.7,3.4,'jacketA'),(46.8,23.2,.1,'red'))): dummy(x,z,0,a,j,('pantsA','navy','black')[i%3],i,1.42 if i == 4 else (1.12,1.0,1.2,1.05)[i%4])
for i, (x, z, y, a, j) in enumerate(((22.4,-1.4,F1+.1,-PI/2,'jacketC'),(22.4,1.6,F1+.1,-1.2,'jacketB'),(22.4,3.8,F1+.1,-1.9,'jacketA'),(27,5.4,F1+.1,.6,'red'),(30.4,8.2,F1+.1,2.2,'jacketB'),(-19.0,-8.6,F1+.1,1.4,'jacketA'),(-19.2,3.8,F1+.1,1.9,'jacketC'),(-23.0,3.6,.04,.4,'jacketB'),(10.6,-30.0,PY,-.5,'jacketC'),(-3.0,27.6,.02,.3,'jacketB'),(-27.0,1.4,F1+.1,1.2,'red'),(5.0,21.5,.62,1.6,'jacketA'),(-52.6,17,.05,1.5,'red'),(-47.0,20.2,.05,-2.0,'jacketB'),(-47.2,-.2,0,-1.9,'jacketA'),(-15.0,3.4,.17,1.5,'jacketC'),(15.2,17.4,.17,-1.4,'jacketB'),(50.6,-31,3.0,.1,'jacketA'),(40.0,9.6,0,.8,'red'))): dummy(x,z,y,a,j,('pantsA','navy','black')[i%3],i)
# ── edges: rock all round, a lane fence, trees and mountains behind
for i, q in enumerate(((-68,-57.6,-48,-20,0,9.5),(-68,-58,-20,8,0,8),(-68,-57.6,8,48,0,10),(57.6,68,-48,-16,0,10.5),(58,68,-16,14,0,8),(57.6,68,14,48,0,9.5),(-58,-36,-48,-33,0,9),(-36,-20,-48,-35,0,7),(-20,-11.4,-48,-35.4,0,6.8),(-11.4,13.2,-48,-34.4,-2,3.4),(13.2,30,-48,-35.4,0,7.6),(30,58,-48,-36,0,9),(-58,-34,35,48,0,9),(-34,-13,36,48,0,7),(13,36,36,48,0,7.6),(36,58,34.6,48,0,9.6))): crag(q[0],q[1],q[2],q[3],q[4],q[5],20+i)
# the road leaves through a gate in the south, closed
bx(-13,13,0,1.2,36.4,37.6,'conc',.08); [bx(x-.45,x+.45,0,6.2,36.2,37.8,'conc',.06) for x in (-12.6,12.6)]; bx(-13.2,13.2,5.6,6.4,36.4,37.6,'groom',.06); [rod((x,1.2,37),(x,5.6,37),.07,'steel',7) for x in np.arange(-11.6,12,.9)]
solid(-X-9, -57.4, 0, 40, -Z-9, Z+9); solid(57.4, X+9, 0, 40, -Z-9, Z+9); solid(-X, X, 0, 40, -Z-9, -35.6); solid(-X, X, 0, 40, 36, Z+9)
R = random.Random(9); [pine(x, s*R.uniform(39.5,46), R.uniform(8,14), 6.8, 300+i*2+(s > 0), False) for i in range(22) for s in (-1,1) for x in [-63+i*6+R.uniform(-2,2)] if abs(x) > 15]; [pine(s*R.uniform(60,67), -34+i*6.5+R.uniform(-2,2), R.uniform(8,13), 8, 400+i*2+(s > 0), False) for i in range(11) for s in (-1,1)]; [pine(*q) for q in ((-46,-26,10),(-55,-5.4,9),(-31,26,11),(-24,31,9),(-39.6,31,10),(38,-19,10),(31.4,30.4,10),(55.4,30.4,9.5),(41.6,-3.4 if False else 32,9))]
for i in range(26): # far peaks
    a = i/26*2*PI+R.uniform(-.08,.08); d = R.uniform(150,210); h = R.uniform(45,105)*(.7 if abs(math.cos(a)) > .8 else 1); r = h*R.uniform(.8,1.1); c = (math.cos(a)*d, -12, math.sin(a)*d); n = 11; rings = []
    for k in range(6): t = k/5; rings += [(c[0]+math.cos(b)*r*(1-t)*q, c[1]+h*t+R.uniform(-.03,.03)*h*(k > 0), c[2]+math.sin(b)*r*(1-t)*q) for j in range(n) for b in [j*2*PI/n+k*.2] for q in [R.uniform(.82,1.16)]]
    for k in range(5): quads(rings[k*n:(k+2)*n], [(j,n+j,n+(j+1)%n,(j+1)%n) for j in range(n)], 'farR' if k < 2 else 'farS')
flat(-220, 220, -220, -47, -2, 'farS'); flat(-220, 220, 47, 220, -2, 'farS'); flat(-220, -67, -47, 47, -2, 'farS'); flat(67, 220, -47, 47, -2, 'farS')
FFA = [[-54,0,-28,.8],[-42,0,-27,.6],[-54,0,3.6,1.6],[-46,0,16.6,1.6],[-54,0,31,2.4],[-37,0,29,2.4],[-31,.04,-9,0],[-33,F1+.1,-1.4,1.6],[-23,0,-28,1.2],[0,PY,-32,3.1],[11,PY,-32.6,3.6],[24,0,-29,2.9],[41,0,-32,2.6],[53,0,-13.4,2.4],[42,0,-8,2.2],[54,.04,11,1.2],[55,0,23,.8],[38.6,0,24,.8],[32,.04,10,0],[33.6,F1+.1,6,-1.6],[0,.02,33.6,.2],[-15,.17,24,.4],[0,CY,3.4,1.6],[17,0,33,.6]]
finish('snow', [X,Z,22], dict(seek=[q[:3] for q in FFA[:4]], hide=[q[:3] for q in FFA[4:]]), low=dict(farR=.012,farS=.012,snow=.5,rock=.35,rockD=.5,snowP=.8,roof=.35,bark=.3,hedge=.3,black=.5,iron=.6), extra=dict(real=1, ffa=FFA, lobby=dict(at=[0,18,34],sway=18,look=[0,3,-6]), eye=[0,6,-2], tall=30, haze=.0042))
