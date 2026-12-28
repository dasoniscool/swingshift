# The zoo's animal workshop: soft shapes melted together (sculpt.py), thinned to a few thousand triangles, with fur, stripes, spots and scales painted by formula.
# Animals are built in units of 10 cm, look towards +x and stand on y = 0. Which colour goes where follows from the part a point belongs to (tag) or from its place.
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dprops; from dprops import *; from sculpt import Field, ell, cap, poly, chain, fbm, noise3, rot; from sculpt import box as sbox
sm = lambda a, b, v: (lambda t: t*t*(3-2*t))(np.clip((np.asarray(v)-a)/(b-a), 0, 1))
QUICK = float(os.environ.get('ZQUICK', 1)) # 2 = half as fine, for a first look
def blade(a, b, ws, th, n, ths=None): # a flat leaf from a to b: half widths along the way, half thickness, the direction it is thin in. Ears, fins, wings, beaks.
    a, b = np.array(a,'f8'), np.array(b,'f8'); v = b-a; Lq = v@v; u = v/math.sqrt(Lq); n = np.array(n,'f8'); n -= u*(n@u); n /= np.linalg.norm(n); s = np.cross(u, n); T = np.linspace(0,1,len(ws)); ths = [th]*len(ws) if ths is None else ths
    def f(x, y, z):
        X, Y, Z = x-a[0], y-a[1], z-a[2]; t = (X*v[0]+Y*v[1]+Z*v[2])/Lq; c = np.clip(t,0,1); W = np.maximum(np.interp(c,T,ws),.02); H = np.maximum(np.interp(c,T,ths),.02); p = X*s[0]+Y*s[1]+Z*s[2]; q = X*n[0]+Y*n[1]+Z*n[2]; k = np.sqrt((p/W)**2+(q/H)**2); g_ = np.sqrt((p/W**2)**2+(q/H**2)**2); d = np.where(k < 1e-4, -np.minimum(W,H), k*(k-1)/np.maximum(g_,1e-6)); o = np.abs(t-c)*math.sqrt(Lq); return np.sqrt(np.maximum(d,0)**2+o**2)+np.minimum(d,0)
    m = max(ws)+th; return f, np.minimum(a,b)-m, np.maximum(a,b)+m
def eul(M): return tuple(Matrix(M.tolist()).to_euler('XYZ'))
class Beast:
    def __init__(s): s.L = []; s.balls = []; s.extra = []; s.F = Fr(s)
    def put(s, shape, k=.3, tag=None, cut=False): s.L.append((shape, k, tag, cut)); return s
    def e(s, c, r, k=.5, ro=None, tag=None, cut=False): return s.put(ell(c, r, ro), k, tag, cut)
    def c(s, a, b, ra, rb=None, k=.3, tag=None, cut=False): return s.put(cap(a, b, ra, rb), k, tag, cut)
    def ch(s, pts, rs, k=.3, tag=None, sub=3): # a limb along a smooth line
        q = [np.array(p,'f8') for p in pts]; P_, R_ = [], []
        for i in range(len(q)-1):
            a, b, c, d = q[max(i-1,0)], q[i], q[i+1], q[min(i+2,len(q)-1)]
            for j in range(sub): t = j/sub; P_.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3)); R_.append(rs[i]+(rs[i+1]-rs[i])*t)
        P_.append(q[-1]); R_.append(rs[-1]); [s.put(cap(a,b,p,r), k, tag) for a, b, p, r in zip(P_,P_[1:],R_,R_[1:])]; return s
    def dist(s, tag, x, y, z): return np.minimum.reduce([np.full(np.broadcast(x,y,z).shape, 9.)]+[np.broadcast_to(q[0][0](x,y,z), np.broadcast(x,y,z).shape) for q in s.L if q[2] == tag and not q[3]])
    def zone(s, tag, x, y, z): return np.minimum.reduce([np.full(np.broadcast(x,y,z).shape, 9.)]+[np.broadcast_to(q[0][0](x,y,z), np.broadcast(x,y,z).shape) for q in s.L if q[2] == tag])
    def field(s, h, add=()):
        S = [q for q in s.L if not q[3]]; lo = np.min([q[0][1] for q in S],0)-h*4; hi = np.max([q[0][2] for q in S],0)+h*4; f = Field(lo, hi, h); [f.put(q[0], q[1], cut=q[3]) for q in s.L]; [f.add(a, .8) for a in add]; f.d = np.maximum(f.d, -f.grid()[1]); return f
    def make(s, h, mat, masks=(), n=5000, add=(), phase=None, k=10, floor=True): # -> objects; masks: up to three, each a tag, (tag, off, soft), a function of x, y, z, or a list of those
        f = s.field(h*QUICK, add); o = f.mesh('x', 0); co = o.co; me = bpy.data.meshes.new('a'); st = np.cumsum(o.ls)-o.ls; me.vertices.add(len(co)); me.vertices.foreach_set('co', (np.stack([co[:,1],-co[:,0],co[:,2]],1)*k*U).astype('f4').ravel()); me.loops.add(len(o.lv)); me.loops.foreach_set('vertex_index', o.lv.astype('i4')); me.polygons.add(len(o.ls)); me.polygons.foreach_set('loop_start', st.astype('i4')); me.polygons.foreach_set('loop_total', o.ls.astype('i4')); me.update(calc_edges=True); q = bpy.data.objects.new('a', me); C().collection.objects.link(q); t0 = int((o.ls-2).sum())
        if t0 > n: m = q.modifiers.new('d','DECIMATE'); m.ratio = n/t0; e = q.evaluated_get(bpy.context.evaluated_depsgraph_get()); q.data = bpy.data.meshes.new_from_object(e); q.modifiers.clear(); me = q.data
        me.materials.clear(); me.materials.append(M[mat]); me.polygons.foreach_set('use_smooth', np.ones(len(me.polygons),bool)); v = np.empty(len(me.vertices)*3,'f4'); me.vertices.foreach_get('co', v); v = v.reshape(-1,3)/(k*U); x, y, z = -v[:,1], v[:,2], -v[:,0]; mk = np.zeros((len(v),4),'f4')
        def one(q_):
            if isinstance(q_, list): return np.maximum.reduce([one(a) for a in q_])
            if isinstance(q_, str): q_ = (q_, 0., .25)
            if isinstance(q_, tuple): return 1-sm(q_[1], q_[1]+q_[2], s.dist(q_[0],x,y,z))
            return np.clip(np.broadcast_to(np.asarray(q_(x,y,z),'f4'), x.shape),0,1)
        for i, m in enumerate(masks[:3]): mk[:,i] = one(m)
        if phase: mk[:,3] = phase(x,y,z)
        a = me.attributes.new('mk','FLOAT_COLOR','POINT'); a.data.foreach_set('color', mk.ravel()); me.update(); return [q]+[fn(k) for fn in s.balls]+s.extra
class Fr: # a place with a direction of its own (a head, a wing): everything put here turns with it
    def __init__(s, b, o=(0,0,0), k=1., pitch=0., yaw=0., roll=0., M_=None): s.b = b; s.o = np.array(o,'f8'); s.k = k; s.M = rot((0,yaw,0))@rot((0,0,pitch))@rot((roll,0,0)) if M_ is None else M_
    def p(s, x, y, z): return tuple(s.o+s.M@(np.array((x,y,z),'f8')*s.k))
    def d(s, x, y, z): return tuple(s.M@np.array((x,y,z),'f8'))
    def sub(s, o, k=1., pitch=0., yaw=0., roll=0.): return Fr(s.b, s.p(*o), s.k*k, M_=s.M@rot((0,yaw,0))@rot((0,0,pitch))@rot((roll,0,0)))
    def e(s, c, r, k=.2, ro=(0,0,0), tag=None, cut=False): s.b.put(ell(s.p(*c), tuple(q*s.k for q in r), eul(s.M@rot(ro or (0,0,0)))), k*s.k, tag, cut); return s
    def c(s, a, b, ra, rb=None, k=.2, tag=None, cut=False): s.b.put(cap(s.p(*a), s.p(*b), ra*s.k, None if rb is None else rb*s.k), k*s.k, tag, cut); return s
    def ch(s, pts, rs, k=.2, tag=None, sub=3): s.b.ch([s.p(*p) for p in pts], [r*s.k for r in rs], k*s.k, tag, sub); return s
    def bl(s, a, b, ws, th, n, k=.1, tag=None, cut=False, ths=None): s.b.put(blade(s.p(*a), s.p(*b), [w*s.k for w in ws], th*s.k, s.d(*n), None if ths is None else [w*s.k for w in ths]), k*s.k, tag, cut); return s
    def ear(s, a, b, ws, n, th=.16, inner='ear', k=.12, deep=.7): # an ear with a hollow; n = the way it opens
        s.bl(a, b, ws, th, n, k); n = np.array(n,'f8'); n /= np.linalg.norm(n); a2, b2 = [tuple(np.array(q)+n*th*1.05) for q in (a,b)]; a3 = tuple(np.array(a2)+(np.array(b2)-np.array(a2))*.12); b3 = tuple(np.array(a2)+(np.array(b2)-np.array(a2))*.86); s.b.put(blade(s.p(*a3), s.p(*b3), [w*s.k*.68 for w in ws], th*s.k*deep, s.d(*n)), .05*s.k, inner+'_', True); s.b.L.append((blade(s.p(*a3), s.p(*b3), [w*s.k*.66 for w in ws], th*s.k*.8, s.d(*n)), 0, inner, None)); return s
    def ball(s, c, r, m, sc=(1,1,1), n=16): p = s.p(*c); R_ = Matrix(((0,0,-1),(-1,0,0),(0,1,0)))@Matrix(s.M.tolist()); s.b.balls.append(lambda k: _ball(p, r*s.k, m, sc, n, R_, k)); return s
    def eye(s, x, y, z, r, iris='eyebr', lid=True, look=(.75,.12), pupil=.62, both=True, white=False): # both eyes, their lids, pupils and a glint
        for e in ((-1,1) if both else (1,)):
            out = np.array((look[0], look[1], e*math.sqrt(max(0,1-look[0]**2-look[1]**2)))); s.e((x,y,e*z), (r*1.12,)*3, r*.25, cut=True); s.ball((x,y,e*z), r, iris, n=18); c = np.array((x,y,e*z)); up = np.array((0,1.,0)); q = c+out*r*.40; s.ball(tuple(q), r*pupil+r*.10, 'eyeb', n=14); g_ = c+out*r*.86+up*r*.34+np.array((0,0,-e*r*.12)); s.ball(tuple(g_), r*.20, 'eyew', n=8)
            if lid: sd = np.cross(up, out); sd /= np.linalg.norm(sd); a, m, b = c+sd*r*1.02+out*r*.1, c+up*r*.80+out*r*.62, c-sd*r*1.02+out*r*.1; s.ch([tuple(a),tuple(m),tuple(b)], [r*.22,r*.30,r*.22], r*.25, 'lid', 4); m2 = c-up*r*.86+out*r*.5; s.ch([tuple(a),tuple(m2),tuple(b)], [r*.16,r*.2,r*.16], r*.2, 'lid', 4)
        return s
def _ball(p, r, m, sc, n, R_, k): o = Ba(r*k, (0,0,0), m, sc, n); apply(o, True); o.data.transform(R_.to_4x4()); o.data.transform(Matrix.Translation((-p[2]*k*U, -p[0]*k*U, p[1]*k*U))); return o
# cut shapes that only mark a colour (cut = None) are skipped when the field is filled
_f0 = Beast.field
def _field(s, h, add=()): L = s.L; s.L = [q for q in L if q[3] is not None]; f = _f0(s, h, add); s.L = L; return f
Beast.field = _field
# ── paint
def coat(name, a, b, c1='#ffffff', c2='#222222', c3='#c08080', pat=None, rough=.85, streak=(1.,1.,1.), sc=1.1, rag=.5, fine=.20, over=(1,1,1)): # over: which masks lie above the pattern
    def f(t):
        A = t.n('ShaderNodeAttribute'); A.attribute_name = 'mk'; s = t.n('ShaderNodeSeparateColor'); t.link(A.outputs['Color'], s.inputs[0]); R_, G_, B_ = s.outputs; w = t.math('MULTIPLY', t.math('SUBTRACT', t.noise(5.,4,.6), .5), rag*1.6)
        edge = lambda m: t.ramp(t.math('ADD', m, w), [(.32, 0.), (.68, 1.)]); col = t.ramp(t.noise(sc,5,.6,.4,streak), [(.34, a), (.66, b)]); L_ = list(zip((R_,G_,B_), (c1,c2,c3), over))
        for m, c, o in L_:
            if not o: col = t.mix(edge(m), col, c)
        if pat: col = pat(t, col, A.outputs['Alpha'])
        for m, c, o in L_:
            if o: col = t.mix(edge(m), col, c)
        fu = t.ramp(t.noise(9.,3,.65,0,streak), [(.25, 1-fine), (.75, 1.)]); return t.mix(1., col, fu, 'MULTIPLY')
    return pm(name, f, rough)
def stripes(c, thr=.1, wob=1.6, sc=1.2, vary=.8, soft=.12): # follows the phase painted on the body
    def f(t, col, ph): v = t.math('SINE', t.math('ADD', t.math('MULTIPLY', ph, 6.2832), t.math('MULTIPLY', t.math('SUBTRACT', t.noise(sc,3), .5), wob*4))); v = t.math('ADD', v, t.math('MULTIPLY', t.math('SUBTRACT', t.noise(sc*.8,2,.5,0,(1.3,1,.7)), .5), vary*2)); return t.mix(t.ramp(t.math('MULTIPLY', t.math('ADD', v, 1.), .5), [(.5+thr/2-soft/2, 0.), (.5+thr/2+soft/2, 1.)]), col, c)
    return f
def spots(c, sc=2.2, r=.24, ring=None, amt=1.): # dots, or rings with a darker middle; none where the phase is 0
    def f(t, col, ph):
        n = t.noise(3.,3); d = t.math('ADD', t.vor(sc,(1,1,1),.8), t.math('MULTIPLY', t.math('SUBTRACT', n, .5), .22)); o = t.ramp(d, [(r-.03, 1.), (r+.03, 0.)])
        if ring: col = t.mix(o, col, c); return t.mix(t.math('MULTIPLY', t.ramp(d, [(r*.55-.03, 1.), (r*.55+.03, 0.)]), 1.), col, ring)
        return t.mix(t.math('MULTIPLY', o, ph), col, c)
    return f
def nets(line, sc=.62, w=.055, amt=1., dark=None): # patches with pale lines between them: giraffe, scales, shell
    def f(t, col, ph):
        x = t.n('ShaderNodeTexVoronoi'); x.feature = 'DISTANCE_TO_EDGE'; q = t.map((sc,)*3); nn = t.n('ShaderNodeTexNoise'); t.link(t.map((1.6,)*3), nn.inputs['Vector']); nn.inputs['Scale'].default_value = 1; v = t.n('ShaderNodeVectorMath'); v.operation = 'MULTIPLY_ADD'; t.link(nn.outputs['Color'], v.inputs[0]); v.inputs[1].default_value = (.35,)*3; t.link(q, v.inputs[2]); t.link(v.outputs[0], x.inputs['Vector']); x.inputs['Scale'].default_value = 1; x.inputs['Randomness'].default_value = .85; k = t.ramp(x.outputs['Distance'], [(w*.8, 1.), (w*1.35, 0.)])
        if dark: col = t.mix(t.ramp(x.outputs['Distance'], [(.10, 0.), (.42, .55)]), col, dark)
        return t.mix(t.math('MULTIPLY', k, amt), col, line)
    return f
def patches(c, sc=.5, thr=.52): return lambda t, col, ph: t.mix(t.ramp(t.noise(sc,2,.4,.6), [(thr-.012, 0.), (thr+.012, 1.)]), col, c)
def mudding(c, top=3.): return lambda t, col, ph: t.mix(t.math('MULTIPLY', ph, t.ramp(t.noise(1.4,5,.7), [(.35,0.),(.6,.8)])), col, c)
# ── legs. step = how far each foot is moved: front right, front left, back right, back left (z > 0 first)
def legs(b, kind, xs, xh, H, wf, wh, r, step=(0,0,0,0), k=.6, foot='foot', hh=None, toes=True):
    hh = hh or H; T0, M0, L0, F0 = r
    for fr in (1,0):
        for i, e in enumerate((1,-1)):
            dx = step[(0 if fr else 2)+i]; x0, h, w = (xs, H, wf) if fr else (xh, hh, wh); q = dict(cat=[(0,.66),(-.05,.45),(.015,.20),(0,.075)] if fr else [(.02,.68),(.13,.44),(-.15,.23),(-.06,.065)], hoof=[(0,.62),(-.045,.46),(.02,.27),(-.005,.11),(.03,.055)] if fr else [(.03,.66),(.13,.47),(-.12,.29),(-.05,.11),(-.01,.055)], bear=[(0,.62),(-.05,.38),(.0,.13)] if fr else [(.02,.62),(.13,.36),(-.05,.12)], col=[(0,.6),(-.02,.34),(0,.09)] if fr else [(.02,.62),(.05,.36),(-.02,.09)])[kind]
            pts = [(x0+a*h+dx*(1-y/.7), y*h, e*w*(1 if j else .86)) for j, (a, y) in enumerate(q)]; rs = {2:[T0,L0], 3:[T0,M0,L0], 4:[T0,M0,L0,L0*.95], 5:[T0,M0,L0,L0*.82,L0*.95]}[len(pts)]; rs = rs if fr else [rs[0]*1.18, rs[1]*1.12, *rs[2:]]; b.ch(pts, rs, k, None, 3); X, Y, Z = pts[-1]
            if kind == 'cat':
                b.e((X+F0*.55,F0*.52,Z),(F0*1.25,F0*.62,F0*.95),k*.5); toes and [b.e((X+F0*(1.45-.16*abs(t)),F0*.40,Z+t*F0*.52),(F0*.42,F0*.40,F0*.30),F0*.12) for t in (-1.35,-.45,.45,1.35)]
            elif kind == 'hoof': b.put(blade((X-F0*.2,Y+F0*.25,Z),(X+F0*.45,0,Z),[F0*.72,F0*.95,F0*1.05],F0*.95,(1,.0,0)),.06,foot); b.c((X+F0*.5,F0*.9,Z),(X+F0*1.4,0,Z),F0*.10,F0*.10,.05,None,True)
            elif kind == 'bear':
                l = 1.5 if fr else 2.1; b.e((X+F0*(l-1)*.7,F0*.5,Z),(F0*l*.82,F0*.60,F0*.92),k*.5); [(b.e((X+F0*(l*.98-.1*abs(t)),F0*.40,Z+t*F0*.40),(F0*.36,F0*.36,F0*.24),F0*.12), b.c((X+F0*(l*1.18-.1*abs(t)),F0*.42,Z+t*F0*.40),(X+F0*(l*1.42-.1*abs(t)),F0*.10,Z+t*F0*.40),F0*.09,F0*.04,.04,'claw')) for t in (-1.7,-.85,0,.85,1.7)]
            elif kind == 'col': b.c((X,F0*.5,Z),(X,F0*.25,Z),F0*.96,F0*1.08,k*.4); [b.e((X+math.cos(a)*F0*1.02,F0*.30,Z+math.sin(a)*F0*1.02),(F0*.16,F0*.26,F0*.26),.06,(0,-a,0),foot) for a in (-1.,-.5,0,.5,1.)]
    return b
def lying(b, xs, xh, wf, wh, r, l=1., k=.5): # front paws stretched out, back legs folded beside the body
    T0, L0, F0 = r
    for e in (1,-1):
        b.ch([(xs,F0*3.2,e*wf),(xs-.6*l,F0*1.0,e*wf*1.1),(xs+2.6*l,F0*.75,e*wf*.92),(xs+4.*l,F0*.55,e*wf*.86)],[T0,T0*.72,L0,L0],k); X = xs+4.2*l; b.e((X,F0*.5,e*wf*.86),(F0*1.2,F0*.58,F0*.92),.25); [b.e((X+F0*(.95-.14*abs(t)),F0*.38,e*wf*.86+t*F0*.48),(F0*.42,F0*.38,F0*.28),F0*.1) for t in (-1.35,-.45,.45,1.35)]
        b.e((xh+.2*l,F0*2.3,e*wh),(2.0*l,F0*2.1,T0*.95),k,(0,0,.25)); b.ch([(xh+1.3*l,F0*1.5,e*wh*1.25),(xh-1.0*l,F0*.8,e*wh*1.35),(xh+.9*l,F0*.55,e*wh*1.42)],[L0*1.3,L0,L0*.95],k*.6); X = xh+1.4*l; b.e((X,F0*.45,e*wh*1.42),(F0*1.35,F0*.52,F0*.85),.2)
    return b
def tail(b, pts, rs, k=.25, tag=None, tuft=None): b.ch(pts, rs, k, tag); tuft and b.e(pts[-1], tuft[0], .15, tuft[1] if len(tuft) > 1 else None, 'tuft'); return b
def shag(amp=.12, f=(1.2,.5,1.2), where=None, seed=3): # locks of hair
    def g(x, y, z): w = 1. if where is None else where(x,y,z); return -(1-np.abs(2*fbm(x*f[0],y*f[1],z*f[2],seed,3)-1)-.62)*amp*2.4*w
    return g
def wrinkles(amp=.06, f=2.4, where=None): return lambda x, y, z: ((np.abs(fbm(x*f*.5,y*f,z*f*.5,8,3)-.5)-.12)*-amp*3+np.sin(y*f*2+fbm(x,y,z,3,2)*6)*amp*.25)*(1. if where is None else where(x,y,z))
def paints():
    desert_materials() if 'terra' not in M else None
    for n, c, r in (('eyeb','#0c0a0a',.06),('eyew','#ffffff',.1),('eyebr','#5a3216',.08),('eyeam','#e09a1c',.08),('eyeye','#f2cf2a',.08),('eyegr','#8fb43a',.08),('eyebl','#5fa8d8',.08),('eyere','#d8381c',.08),('eyeor','#f07a1c',.08),('eyedk','#2a1a10',.06),('ivory','#f4e8cc',.35),('hornd','#3a2e26',.45),('hornl','#b99a6c',.5),('pinkn','#d88a86',.5),('nosek','#1a1516',.25),('bampoo','#8ab84a',.5),('leafz','#4f9a34',.6)): flat(n, c, r)
