# Every prop of the desert map, made like the other outdoor props: real centimetres, .06 a centimetre here, origin = middle of the base, front = -Y. Statues and animals are sculpted with sculpt.py (units of 10 cm, facing +x).
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import oprops; from oprops import *; import numpy as np, dstone; from sculpt import Field, ell, cap, poly, chain, fbm, noise3; from sculpt import box as sbox
OP = dict(oprops.P); P.clear() if P is oprops.P else None; P = {}
def prop(n):
    def f(fn): P[n] = fn; return fn
    return f
LD = HERE+'/labels/'
def bands(name, ax, step, stops, rough, metal=0., tilt=0.): return pm(name, lambda t: t.ramp(t.math('DIVIDE', t.math('PINGPONG', t.math('ADD', t.axis(ax), t.math('MULTIPLY', t.axis((ax+1)%3), tilt)), step), step), stops), rough, metal)
def desert_materials():
    more_materials()
    for n in 'rug1 rug2 rug3 rug4 clothA clothB clothC tentK hierA hierB hierD sceneC beasts godA godB godC frieze map cartouche'.split(): label2('d_'+n, .9)
    for n, c, r in (('terra','#c4683a',.85),('terrad','#8f4526',.88),('terral','#dc9460',.85),('cream','#f0dfb8',.8),('lapisp','#24509a',.4),('turqp','#2f9a8f',.4),('redp','#b8402c',.7),('ebony','#1d1a1c',.3),('linenw','#eadcbc',.95),('sackc','#b8935a',.97),('khakip','#8d8a55',.45),('khakid','#6a6a40',.5),('hoof','#5a4632',.7),('horn','#4a3a2c',.5),('spine_','#f0e0b0',.8),('pinkf','#f0508a',.6),('dates_','#8a3d14',.4),('saff','#e8a01c',.95),('papri','#c0341c',.95),('indig','#3454a8',.95),('cumin','#a8762e',.95),('mint','#5f9a3a',.95),('leath','#8a4e28',.6),('leathd','#5a3018',.6),('water_','#2f8fa0',.1),('vult','#4a3c34',.85),('vultr','#d8a08a',.8),('ruff','#e8dcc8',.95),('beak','#e0b860',.5),('snake','#7a9a3a',.5),('snakeb','#e8d890',.5),('ember','#ffb045',.5),('reedp','#c0a45c',.9)): flat(n, c, r)
    metal('goldp','#ffc638',.22); metal('goldd','#c98a24',.35); speck('limep','#e2c38c','#a87f48',.92,2.4,.10); speck('sandst','#d6a566','#a0703a',.95,2.2,.12); speck('granp','#7a4a44','#2f2426',.4,3.6,.16); speck('basp','#34333a','#5a5a66',.35,3.8,.10); speck('gemr','#d8203a','#ff8aa0',.08,2.,.02); speck('gemg','#18a060','#80f0b0',.08,2.,.02); speck('gemb','#2050e0','#90b0ff',.08,2.,.02)
    skin('camelf','#b9854a','#d9ab6c',None,1.2,.95,(1,1,1)); skin('camelw','#8f5f34','#b98a55',None,2.4,.97,(1,1,.6)); skin('bonep','#d8c398','#f2e4c4',None,1.,.7,(1,1,1)); skin('cactg','#3f7f3c','#5fa354',None,1.,.6,(1,1,.4)); skin('cactp','#5a9048','#86b862','#f0e8b0',1.,.6,(1,1,1),3.4); skin('dry','#8a6a3a','#b8965a',None,2.,.95,(1,1,1)); skin('trunkp','#6f4f30','#a07a4c',None,1.6,.95,(1,1,5)); skin('shellt','#6a5a30','#a89350','#4a3c20',.9,.6,(1,1,1),1.5)
    bands('nemes',2,.34,[(.46,'#24509a'),(.54,'#f2bb3c')],.35); bands('sarcs',0,.42,[(.30,'#24509a'),(.36,'#f2bb3c'),(.62,'#f2bb3c'),(.68,'#b8402c')],.35); bands('sarcx',0,.8,[(.12,'#f2bb3c'),(.16,'#2f9a8f'),(.5,'#24509a'),(.54,'#f2bb3c'),(.62,'#b8402c'),(.90,'#f2bb3c')],.32)
    pm('wrap', lambda t: t.mix(t.ramp(t.math('PINGPONG', t.math('ADD', t.axis(2), t.math('MULTIPLY', t.math('SUBTRACT', t.noise(.9,2), .5), .8)), .22), [(.04,.62),(.16,1.)]), '#5a4628', t.ramp(t.noise(1.5,4), [(.3,'#cdb88c'),(.7,'#eadbb6')])), .97); pm('rosep', lambda t: t.ramp(t.math('PINGPONG', t.axis(2), .5), [(.3,'#c4683a'),(.7,'#d88a54')]), .9)
def fld(f, m, adapt=.3, s=10, zones=None, at=(0,0,0)): # a sculpture as a real mesh, s cm to a unit; zones = [(material, test(x,y,z) in sculpture units)]
    o = f.mesh('x', adapt); co = o.co; me = bpy.data.meshes.new('f'); st = np.cumsum(o.ls)-o.ls; w = np.stack([co[:,1], -co[:,0], co[:,2]],1)*s*U+np.array(at)*U; me.vertices.add(len(co)); me.vertices.foreach_set('co', w.astype('f4').ravel()); me.loops.add(len(o.lv)); me.loops.foreach_set('vertex_index', o.lv.astype('i4')); me.polygons.add(len(o.ls)); me.polygons.foreach_set('loop_start', st.astype('i4')); me.polygons.foreach_set('loop_total', o.ls.astype('i4')); me.materials.append(M[m]); mi = np.zeros(len(o.ls),'i4')
    if zones: c = np.add.reduceat(co[o.lv], st)/o.ls[:,None]; x, y, z = c[:,0], c[:,2], -c[:,1]; [(me.materials.append(M[a]), mi.__setitem__(np.asarray(t(x,y,z)), i+1)) for i, (a, t) in enumerate(zones)]
    me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', np.ones(len(o.ls),bool)); me.update(calc_edges=True); q = bpy.data.objects.new('f', me); C().collection.objects.link(q); return q
def drape(f, c, x0, x1, a0, a1, m, off=.12, nx=10, na=18, s=10, t=.10, wob=0.): # a cloth that lies on a sculpture: round the line (x, c[0], c[1])
    def hit(x, a, lift):
        dy, dz = math.cos(a), math.sin(a); r = 7.
        while r > .3:
            p = np.array([x, c[0]+dy*r, c[1]+dz*r]); i = np.round((p-f.lo)/f.h).astype(int)
            if (i >= 0).all() and (i < f.n).all() and f.d[tuple(i)] < lift: break
            r -= .05
        return Vector((x, c[0]+dy*r, c[1]+dz*r))
    vs, uv = [], []; N = (nx+1)*(na+1)
    for l in (off+t, off-.02):
        for i in range(nx+1):
            for j in range(na+1): p = hit(x0+(x1-x0)*i/nx, a0+(a1-a0)*j/na, l); vs.append((p.z*-1*s*U*-1 if False else -p.z*s*U, -p.x*s*U, p.y*s*U)); uv.append((i/nx, j/na))
    F = [(i*(na+1)+j,i*(na+1)+j+1,(i+1)*(na+1)+j+1,(i+1)*(na+1)+j) for i in range(nx) for j in range(na)]; F += [tuple(q+N for q in g_[::-1]) for g_ in F]; e = [i*(na+1) for i in range(nx+1)]; k = [i*(na+1)+na for i in range(nx+1)]; F += [(b,a,a+N,b+N) for a, b in zip(e,e[1:])]+[(a,b,b+N,a+N) for a, b in zip(k,k[1:])]+[(j,j+1,j+1+N,j+N) for j in range(na)]+[(nx*(na+1)+j+1,nx*(na+1)+j,nx*(na+1)+j+N,nx*(na+1)+j+1+N) for j in range(na)]
    me = bpy.data.meshes.new('dr'); me.from_pydata(vs, [], F); me.materials.append(M[m]); l = me.uv_layers.new(name='L'); [setattr(l.data[i], 'uv', uv[me.loops[i].vertex_index]) for i in range(len(me.loops))]; [setattr(p, 'use_smooth', True) for p in me.polygons]; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free(); me.update(); o = bpy.data.objects.new('dr', me); C().collection.objects.link(o); return o
def tassels(o_pts, m='saff', l=7): return [q for p in o_pts for q in (Tu(p,(p[0],p[1],p[2]-l),.5,1.1,m,7), Ba(1.0,p,m,n=8))]
def vase(pr, m, bs=(), n=44, handles=(), rope=None): # pot with painted rings (z0, z1, material); outline also gives the ring its radius
    zs = [p[1] for p in pr]; k = zs.index(max(zs)); R = lambda z: float(np.interp(z, zs[:k+1], [p[0] for p in pr[:k+1]])); O = [L(pr, m, n)]
    for a, b, c in bs: O.append(L([(R(a),a),*[(R(z)+.28,z) for z in np.linspace(a+.1,b-.1,4)],(R(b),b)], c, n))
    return O+[Wire(h,1.35,m,8,5) for h in handles]
def smooth_pr(q, sub=4): 
    q = [Vector(p) for p in q]; out = []
    for i in range(len(q)-1):
        a, b, c, d = q[max(i-1,0)], q[i], q[i+1], q[min(i+2,len(q)-1)]
        for j in range(sub): t = j/sub; v = .5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3); out.append((max(v.x,0), v.y))
    return out+[tuple(q[-1])]
def needles(L, m='spine_'): # many thin spikes (from, to, thickness) in one mesh
    vs, fs = [], []
    for a, b, r in L: d = (b-a).normalized(); x = d.cross(Vector((.3,.2,.93))).normalized(); y = d.cross(x); k = len(vs); vs += [(a+x*r)*U, (a-x*r*.5+y*r*.87)*U, (a-x*r*.5-y*r*.87)*U, b*U]; fs += [(k,k+1,k+3),(k+1,k+2,k+3),(k+2,k,k+3)]
    return mesh('ne', vs, fs, m)
def coins(L, m='goldp', n=10): # (middle, tilt x, tilt y, radius, thickness)
    vs, fs = [], []
    for c, a, b, r, h in L:
        R = Matrix.Rotation(a,3,'X')@Matrix.Rotation(b,3,'Y'); c = Vector(c); k = len(vs)
        for z, q in ((0,1.),(h,1.),(h,.80),(h*.72,.74)): vs += [(c+R@Vector((math.cos(i*2*PI/n)*r*q,math.sin(i*2*PI/n)*r*q,z)))*U for i in range(n)]
        fs += [(k+j*n+i,k+j*n+(i+1)%n,k+(j+1)*n+(i+1)%n,k+(j+1)*n+i) for j in range(3) for i in range(n)]+[tuple(k+3*n+i for i in range(n)), tuple(k+n-1-i for i in range(n))]
    return mesh('co', vs, fs, m)
# ───────── pots and jars
@prop('amphora')
def _(): pr = smooth_pr([(0,0),(7,0),(8,2),(13,16),(20,44),(21,58),(16,74),(8.4,82),(7.6,90),(10.6,95)])+[(10.6,97),(8.4,97),(6,90),(0,88)]; return vase(pr,'terra',((40,44,'cream'),(45,57,'terrad'),(58,62,'cream'),(72,74,'cream'),(16,18,'terrad')),48,[[(s*8,0,88),(s*17,0,89),(s*22,0,80),(s*18.6,0,69)] for s in (-1,1)])+[Tu((math.cos(a)*(20.7),math.sin(a)*20.7,46.5),(math.cos(a+.26)*21.2,math.sin(a+.26)*21.2,56),.8,.8,'cream',5) for a in [k*2*PI/16 for k in range(16)]]
@prop('jarBig')
def _(): pr = smooth_pr([(0,0),(14,0),(20,8),(33,34),(35,52),(28,70),(17,78),(17,82),(21,87)])+[(21,89),(18,89),(15,82),(0,80)]; return vase(pr,'terral',((30,33,'terrad'),(35,49,'cream'),(51,54,'terrad'),(68,70,'terrad')),52)+[Ba(2.6,(math.cos(a)*34.6,math.sin(a)*34.6,42),'terrad',(1,1,1),10) for a in [k*2*PI/14 for k in range(14)]]
@prop('jarLid')
def _(): pr = smooth_pr([(0,0),(10,0),(12,2),(22,20),(23,34),(17,46),(13,50)])+[(13,52),(0,52)]; return vase(pr,'lapisp',((8,10,'goldp'),(18,20,'goldp'),(34,36,'goldp'),(44,45.6,'goldp')),44)+[L([(0,52),(15,52),(15.4,54),(12,58),(4,61),(2,62),(3.4,65),(2.4,68),(0,69)],'goldp',40)]+[trn(L([(0,0),(3.4,0),(2.6,1.2),(0,1.6)],'turqp',12),(PI/2,0,0),(0,-22.4,27)) if False else Ba(2.3,(math.cos(a)*22.6,math.sin(a)*22.6,27),'turqp',(1,1,1.4),10) for a in [k*2*PI/12 for k in range(12)]]
@prop('waterJar')
def _(): pr = smooth_pr([(0,14),(6,15),(17,26),(25,48),(24,66),(15,80),(9,85),(9,90),(12,94)])+[(12,96),(9.6,96),(7,88),(0,86)]; return vase(pr,'rosep',((60,62,'cream'),(64,65.5,'cream')),44)+[To(17,1.7,(0,0,30),'walnut'), To(20,1.6,(0,0,6),'walnut'), *[Tu((math.cos(a)*23,math.sin(a)*23,0),(math.cos(a)*17.5,math.sin(a)*17.5,34),1.9,1.6,'walnutz',10) for a in [k*2*PI/4+.4 for k in range(4)]], L([(7,95),(8.6,96),(6,99),(0,100)],'oak',28), Tu((0,0,99),(0,0,103),1.4,1.8,'oak',10)]
def canopic(headf, z): pr = smooth_pr([(0,0),(12,0),(12.6,2),(16.4,22),(17.4,36),(14,46)])+[(12,48),(0,48)]; return [L(pr,'limep',44), *vase(pr,'limep',((40,41.6,'goldp'),(4,5.6,'goldp')),44)[1:], luv(arc('L_o_d_hierD',17.7,12,38,.42),'flat') if False else arc('L_o_d_hierD',17.5,10,38,.40), L([(0,47.6),(12.6,47.6),(13,49),(12,50.4),(0,50.4)],'goldp',40), headf()]
@prop('canopicDog')
def _():
    f = Field((-1.6,-.2,-1.4),(2.6,3.4,1.4),.07); f.put(cap((0,0,0),(.1,.8,0),1.02,.8),0); f.put(ell((.15,1.25,0),(.9,.72,.66)),.2); f.put(cap((.6,1.15,0),(1.9,.86,0),.44,.22),.16); f.put(ell((1.98,.9,0),(.18,.15,.17)),.05); [(f.put(poly([(.25,1.5),(-.35,1.6),(-.30,3.0),(-.12,3.0)],'z',e*.42,.13,.08),.10), f.put(ell((.78,1.42,e*.42),(.24,.12,.12)),.03)) for e in (-1,1)]; f.put(cap((1.5,.72,-.3),(1.5,.72,.3),.05),.05,cut=True); return canopic(lambda: fld(f,'ebony',.2,10,[('goldp',lambda x,y,z: (y > 1.75)&(x > -.12)&(np.abs(np.abs(z)-.42) < .5)&(x < .3)),('goldp',lambda x,y,z: (np.abs(y-.35) < .14))],(0,0,49.5)),0)
@prop('canopicKing')
def _(): f = Field((-3.4,-3.6,-3.6),(3.4,3.2,3.6),.13); dstone.head(f,(0,0,0),1.,False,1.); f.d = np.maximum(f.d, -2.6-f.grid()[1]); return canopic(lambda: fld(f,'nemes',.25,4.6,[('terral',lambda x,y,z: (x > .72)&(y > -1.95)&(y < 1.18)&(np.abs(z) < 1.32)),('goldp',lambda x,y,z: (y > 1.18)&(y < 1.75)&(x > .3)&(np.abs(z) < 1.5)|(y > 1.2)&(x > 1.5))],(0,0,61)),0)
# ───────── the tomb
@prop('sarcophagus')
def _(): # lies on its back, the feet towards -x
    out = [(-9.6,-2.6),(-9.4,2.6),(-7.4,2.7),(-4,2.9),(2,3.9),(4.6,4.1),(6.0,3.2),(7.2,2.7),(8.6,2.5),(9.6,1.6),(9.8,0)]; out = out+[(a,-b) for a, b in out[::-1][1:]]; g0 = Field((-10.4,-.3,-4.6),(10.4,3.4,4.6),.16); g0.put(poly([(a,b) for a, b in out],'y',1.45,1.5,.25),0); g0.put(poly([(a*1.02,b*1.06) for a, b in out],'y',2.75,.16,.1),.08)
    f = Field((-10.4,2.6,-4.6),(10.4,8.2,4.6),.13); f.put(poly([(a*.98,b*.97) for a, b in out],'y',3.1,.45,.3),0); f.put(ell((-1.5,3.3,0),(7.4,2.2,2.6)),.6); f.put(ell((3.6,3.5,0),(2.4,2.0,3.3)),.6); f.put(sbox((-8.7,4.3,0),(.8,1.6,1.7),.5),.5); f.put(ell((7.0,4.0,0),(2.1,2.1,2.3)),.5); f.put(ell((7.0,5.1,0),(1.25,1.15,1.05)),.3) # body, chest, feet, head
    for e in (-1,1): f.put(sbox((4.9,4.7,e*1.75),(1.5,.55,.55),.3),.3); f.put(cap((3.4,5.0,e*2.5),(2.0,5.55,-e*.75),.52,.42),.2); f.put(ell((7.3,6.1,e*.42),(.13,.14,.24)),.03); f.put(cap((7.62,6.12,e*.15),(7.55,6.0,e*.72),.07,.05),.05)
    f.put(cap((7.45,6.2,0),(6.85,6.38,0),.14,.2),.10); f.put(cap((6.45,6.1,-.3),(6.45,6.1,.3),.12),.08); f.put(cap((6.0,5.8,0),(4.7,5.9,0),.26,.3),.15); f.put(cap((2.0,5.7,.7),(4.6,6.0,1.5),.13),.05); f.put(cap((2.0,5.7,-.7),(4.6,6.0,-1.5),.13),.05); chain(f,[(4.6,6.0,1.5),(5.0,6.1,1.2),(4.9,6.1,.8)],[.13,.13,.12],.05)
    a = fld(g0,'sarcx',.3); b = fld(f,'goldp',.25,10,[('nemes',lambda x,y,z: (x > 3.4)&(np.abs(z) > 1.12)&(y > 4.2)&(x < 8.4)|(x > 8.0)),('sarcs',lambda x,y,z: (x < 1.4)&(x > -7.6)&(y > 3.7)),('lapisp',lambda x,y,z: (y > 3.7)&(x > 1.4)&(x < 2.3)&(np.abs(z) > 1.4)),('ebony',lambda x,y,z: (np.abs(np.abs(z)-.42) < .22)&(y > 6.12)&(np.abs(x-7.3) < .14))]); [trn(q,(0,0,PI/2)) for q in (a,b)]; return [a, b]
@prop('mummy')
def _(): # stands and stares
    f = Field((-3,-.1,-3.4),(3.4,18.4,3.4),.17); f.put(cap((0,1.2,0),(0,7.6,0),1.5,1.9),0); f.put(cap((0,7.6,0),(0,12.4,0),1.95,2.2),.8); f.put(ell((0,13.0,0),(1.5,1.4,2.9)),.7); f.put(cap((0,13.8,0),(.2,14.8,0),.9,.8),.4); f.put(ell((.2,16.2,0),(1.35,1.6,1.2)),.3); [f.put(sbox((.8,.6,e*.75),(1.5,.6,.62),.3),.3) for e in (-1,1)]
    for e in (-1,1): f.put(cap((0,13,e*2.5),(.7,10.2,e*2.75),.72,.62),.35); f.put(cap((.7,10.2,e*2.75),(1.9,11.6,-e*.6),.58,.46),.3); f.put(ell((2.05,11.7,-e*1.0),(.42,.4,.62)),.2); f.put(ell((1.42,16.5,e*.45),(.34,.24,.30)),.08,cut=True)
    f.add(lambda x,y,z: np.abs(((y+.35*z*np.sign(np.sin(y*.9+2))+.25*np.sin(x*1.7+z))*1.35)%1-.5)*.16+(fbm(x,y,z,3,3)-.5)*.12,.5); R = [fld(f,'wrap',.25)]
    return R+[Ba(1.5,(s*4.5,-14.6,165),'ember',n=12) for s in (-1,1)]+[Sw([(9,-17,120),(12,-19,112),(12,-17,100),(14,-18,90)],3.4,.4,'linenw',(1,0,0),8,4), Sw([(-20,-10,112),(-27,-12,104),(-27,-9,92)],3.2,.4,'linenw',(1,0,0),8,4)]
@prop('chest')
def _(): # full to the brim
    R = [B((74,46,34),(0,0,20),'walnut',1.2), *[B((3.4,48,36),(x,0,20),'goldd',.8) for x in (-35,-12,12,35)], *[B((77,3,4),(0,s*22.6,z),'goldd',.8) for s in (-1,1) for z in (5,35)], *[B((3,49,4),(s*36.6,0,z),'goldd',.8) for s in (-1,1) for z in (5,35)], *[Ba(3.6,(x*34,y*20,2.6),'goldd',n=14) for x in (-1,1) for y in (-1,1)], B((12,3,13),(0,-24,31),'goldp',1.0), Cy(2.2,4,(0,-24.6,32),'ebony','Y')]
    n = 12; prof = [(math.cos(PI*i/n)*22.6, math.sin(PI*i/n)*15) for i in range(n+1)]; lid = []
    for i in range(n): (a, h), (c, k) = prof[i], prof[i+1]; lid.append(B((74,math.hypot(c-a,k-h)+.8,2.4),(0,(a+c)/2,(h+k)/2),'walnut',.4,(math.atan2(k-h,c-a),0,0)))
    lid += [Sw([(x,p[0]*1.04,p[1]*1.06) for p in prof],4,1.2,'goldd',(1,0,0),6,1) for x in (-35,-12,12,35)]+[B((74,44,2),(0,0,0),'walnut',.4)]; lid = [trn(o,(-1.15,0,0),(0,23+9,38+20.5)) for o in lid]; rnd = random.Random(4); R += lid+[warp(Ba(1,(0,0,0),'goldd',(1,1,1),24), lambda x,y,z: (x*33, y*20, z*9+37*U))]
    CO = []
    for i in range(150): x, y = rnd.uniform(-32,32), rnd.uniform(-18,18); z = 37+9.4*math.sqrt(max(0,1-(x/34)**2-(y/21)**2)); CO.append(((x,y,z+rnd.uniform(-.3,.9)),rnd.uniform(-.7,.7),rnd.uniform(-.7,.7),2.3,.6))
    R += [coins(CO), trn(L([(0,0),(5,0),(4.6,1),(1.1,2.4),(1,7),(4.6,10),(6,17),(5.4,17),(0,11)],'goldp',24),(.5,.4,0),(-16,-5,44)), Wire([(8,-20,45),(12,-23.6,38),(15,-24.6,30),(18,-23.6,38),(22,-18,45)],.55,'goldp'), *[Ba(1.25,(8+14*t,-20.6-4.6*math.sin(PI*t),45-15.6*math.sin(PI*t)),'cream',n=10) for t in [k/10 for k in range(11)]], *[trn(L([(0,-2.2),(2.8,.6),(1.7,1.9),(0,1.9)],m,8),(a,b,0),(x,y,z)) for m, x, y, z, a, b in (('gemr',14,-3,47.6,.6,.3),('gemg',-3,-10,46.4,-.5,.8),('gemb',22,6,45.4,.3,-.7),('gemr',-25,8,43.6,1.,0))]]; return R
@prop('goldheap')
def _():
    rnd = random.Random(9); R = [warp(Ba(1,(0,0,0),'goldd',(1,1,1),30), lambda x,y,z: (x*34, y*32, max(0,z)*23))]
    CO = []
    for i in range(210): a, q = rnd.random()*2*PI, rnd.random()**.6*36; h = 23*math.sqrt(max(0,1-(q/35)**2)); CO.append(((math.cos(a)*q,math.sin(a)*q*.94,h+.6),rnd.uniform(-.8,.8),rnd.uniform(-.8,.8),2.6,.65))
    R += [coins(CO), trn(L([(0,0),(6,0),(5.4,1.2),(1.4,3),(1.2,8),(5.6,12),(7.4,21),(6.8,21),(0,13)],'goldp',28),(.5,-.3,0),(10,-8,21)), trn(L(smooth_pr([(0,0),(4,0),(9,7),(8,14),(3.4,18),(4.6,22)])+[(4,22),(0,18)],'goldp',28),(-1.0,.5,0),(-16,-10,17)), *[trn(L([(0,-2.8),(3.4,.6),(2.1,2.2),(0,2.2)],m,8),(a,b,0),(x,y,z)) for m, x, y, z, a, b in (('gemr',-4,-20,20.4,.6,.3),('gemg',18,-18,16.4,-.5,.8),('gemb',-22,8,18.4,.3,-.7),('gemr',4,10,25,1.,0))], trn(To(8,1.3,(0,0,0),'goldp',n=30,k=8),(1.1,.2,0),(4,-24,16))]; return R
@prop('scarab')
def _():
    f = Field((-3.4,-.1,-2.8),(3.6,2.6,2.8),.09); f.put(ell((-.5,.95,0),(2.4,1.25,1.9)),0); f.put(ell((1.6,.95,0),(.9,.95,1.6)),.12); f.put(ell((2.5,.75,0),(.75,.55,1.0)),.10); f.put(cap((-2.9,2.0,0),(.9,2.2,0),.05),.10,cut=True); f.put(cap((.95,2.1,-1.5),(.95,2.1,1.5),.06),.12,cut=True)
    for e in (-1,1): [f.put(cap((-2.6,1.5,e*(.35+i*.36)),(.5,1.85-i*.12,e*(.35+i*.40)),.03),.06,cut=True) for i in range(4)]; chain(f,[(1.7,.5,e*1.4),(2.5,.45,e*2.2),(3.2,.3,e*1.7)],[.28,.22,.16],.08); chain(f,[(.2,.5,e*1.6),(.4,.45,e*2.4),(1.0,.2,e*2.6)],[.24,.2,.14],.08); chain(f,[(-1.3,.5,e*1.5),(-2.0,.45,e*2.3),(-2.9,.2,e*2.3)],[.24,.2,.14],.08); f.put(ell((2.8,.95,e*.5),(.2,.2,.2)),.04)
    return [fld(f,'lapisp',.25,10,[('goldp',lambda x,y,z: (y < .62)|(np.abs(x-.95) < .13)|(x > 2.45)&(np.abs(z) < .3)),('turqp',lambda x,y,z: (x > 1.05)&(x < 2.1)&(y > .62))])]
@prop('obelisk')
def _(): w, t, h = 17, 11.5, 138; R = [B((50,50,9),(0,0,4.5),'limep',.8), B((42,42,10),(0,0,14),'granp',.8)]; o = B((2*w,2*w,h),(0,0,19+h/2),'granp',.5,taper=t/w) if False else mesh('ob',[(a*k*U,b*k*U,z*U) for z, k in ((19,w),(19+h,t)) for a, b in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(0,0,(19+h+19)*U)],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'granp'); p = mesh('pt',[(a*t*U,b*t*U,(19+h)*U) for a, b in ((-1,-1),(1,-1),(1,1),(-1,1))]+[(0,0,(19+h+20)*U)],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],'goldp'); lab = [trn(luv(mesh('la',[(-9.6*U,-(w+.12)*U,0),(9.6*U,-(w+.12)*U,0),(7.2*U,-(t+.75)*U,120*U),(-7.2*U,-(t+.75)*U,120*U)],[(0,1,2,3)],'L_o_d_hierD'),'flat'),(0,0,k*PI/2),(0,0,27)) for k in range(4)]; return R+[o,p]+lab
@prop('catStatue')
def _():
    f = Field((-3.6,-.1,-2.4),(3.6,10.2,2.4),.12); f.put(sbox((0,.4,0),(3.1,.42,1.9),.12),0); f.put(ell((-1.1,2.4,0),(1.9,1.9,1.5)),0); f.put(cap((-.7,3.2,0),(.55,5.7,0),1.45,1.0),.6); f.put(ell((.7,5.0,0),(.95,1.4,.98)),.4); f.put(cap((.5,6.0,0),(.65,7.3,0),.80,.70),.3); f.put(ell((.75,7.95,0),(1.05,.88,.92)),.2); f.put(ell((1.55,7.62,0),(.55,.40,.46)),.2); chain(f,[(-2.8,1.1,.4),(-2.4,1.0,1.7),(-.6,1.0,1.95),(1.0,1.0,1.8)],[.32,.3,.27,.2],.1)
    for e in (-1,1): f.put(cap((1.1,4.6,e*.55),(1.35,1.2,e*.6),.46,.34),.2); f.put(ell((1.75,1.05,e*.6),(.62,.28,.36)),.1); f.put(ell((-.4,1.8,e*1.15),(1.3,1.2,.6)),.2); f.put(ell((.7,1.0,e*1.2),(.7,.25,.34)),.1); f.put(poly([(1.0,8.4),(.05,8.5),(.25,10.0),(.42,10.0)],'z',e*.58,.24,.12),.12); f.put(ell((.86,8.95,e*.70),(.14,.5,.13)),.05,cut=True); f.put(ell((1.45,8.1,e*.44),(.26,.17,.17)),.03)
    return [fld(f,'ebony',.25,10,[('goldp',lambda x,y,z: (y < .86)|(y > 5.6)&(y < 6.35)&(np.hypot(x-.6,z) < 1.6)|(np.abs(y-8.1) < .16)&(x > 1.52)&(np.abs(np.abs(z)-.44) < .2)|(x > 1.98)&(np.abs(y-7.7) < .13)|(y > 9.6))]), *[To(1.7,.35,(s*5.9,-3.4,96),'goldp','X',18,6) for s in (-1,1)]]
@prop('jackal')
def _(): f = dstone.jackal(.062); return [fld(f,'ebony',.35,21,[('hierz' if False else 'sarcs',lambda x,y,z: y < .97),('goldp',lambda x,y,z: (y >= .97)&(y < 1.17)|(np.abs(y-2.26) < .1)&(x > .5)&(x < 1.5)|(y > 3.05)&(x > .72)|(np.abs(y-2.86) < .07)&(np.abs(np.abs(z)-.19) < .08)&(x > 1.2)&(x < 1.42))])]
@prop('sphinxSmall')
def _():
    f = Field((-19,-1.6,-7.6),(20.4,17,7.6),.42); g_ = dstone.sphinx(.42); f.d = g_.d if g_.d.shape == f.d.shape else f.d; f = g_; f.put(sbox((.4,-.4,0),(19.0,.8,7.0),.3),.2); h = Field((3.6,7.2,-3.6),(11.2,15.4,3.6),.17); dstone.head(h,(8.2,11.6,0),1.04,False,1.); return [fld(f,'sandst',.35,4.1), fld(h,'sandst',.3,4.1)]
@prop('bust')
def _(): f = Field((-3.6,-5.4,-3.8),(3.6,3.2,3.8),.13); dstone.head(f,(0,0,0),1.,True,1.); f.put(sbox((-.2,-4.0,0),(1.7,1.0,2.9),.5),.4); f.put(sbox((0,-4.95,0),(2.1,.38,2.6),.1),.05); return [fld(f,'nemes',.25,8.4,[('goldp',lambda x,y,z: (x > .72)&(y > -1.95)&(y < 1.18)&(np.abs(z) < 1.32)|(y > 1.18)&(y < 1.75)&(x > .3)&(np.abs(z) < 1.5)|(y > 1.2)&(x > 1.5)|(y < -4.55)),('lapisp',lambda x,y,z: (x > 1.05)&(np.abs(z) < .42)&(y < -1.7)&(y > -4.4)),('ebony',lambda x,y,z: (np.abs(y-.22) < .19)&(x > 1.55)&(np.abs(np.abs(z)-.6) < .22))],(0,0,0))]
# ───────── stones
@prop('columnStump')
def _(): R = [B((62,62,8),(0,0,4),'limep',1.), L(smooth_pr([(28,8),(29,11),(27,14),(24,16)]),'limep',40), L(smooth_pr([(23,15),(25.6,24),(25.4,40),(24,62)])+[(20,66),(8,63),(0,69)],'limep',40)]; R[-1] = dimple(R[-1],1.6,.5); return R+[arc('L_o_d_sceneC',26.4,24,54,1.3), *[L([(25.2,z),(26.6,z+.2),(26.6,z+2.6),(25.2,z+2.8)],m,40) for z, m in ((20,'lapisp'),(55,'goldd'))], dimple(B((22,15,10),(33,-19,5),'limep',2,(0,0,.5)),1.2,.6), dimple(B((14,11,8),(-34,-17,4),'limep',2,(.1,0,1.1)),1.,.6)]
@prop('block')
def _(): f = Field((-4.8,-.1,-3.4),(4.8,5.4,3.4),.17); f.put(sbox((0,2.5,0),(4.3,2.5,2.9),.35),0); f.put(ell((4.5,5.0,2.4),(1.1,.9,1.3)),.3,cut=True); f.put(ell((-4.4,.6,3.2),(1.,1.1,.7)),.3,cut=True); f.add(lambda x,y,z: (fbm(x*.8,y*.8,z*.8,4,4)-.5)*.42+np.maximum(.05-np.abs(noise3(x*.5,y*.5,z*.5,7)-.5),0)*3,1.); return [fld(f,'sandst',.3)]
def rocky(seed, m, sc): 
    R = random.Random(seed); f = Field((-4.6,-.6,-4.2),(4.6,5.4,4.2),.19); [f.put(sbox((R.uniform(-1.4,1.4),1.2+R.uniform(-.2,1.2),R.uniform(-1.2,1.2)),(R.uniform(1.4,2.4),R.uniform(1.,1.7),R.uniform(1.3,2.1)),.6,(R.uniform(-.4,.4),R.uniform(0,3),R.uniform(-.4,.4))),.5) for _ in range(4)]; dstone.rockify(f,.42,seed,2.2,1.4).ground(0); return [fld(f,m,.3,sc)]
P['rockRed'] = lambda: rocky(5,'terral',11); P['rockSand'] = lambda: rocky(12,'sandst',9)
# ───────── animals
def camel_head(f, x, y, k=1.): 
    f.put(ell((x+.4,y,0),(1.35,1.0,.92)),.3); f.put(cap((x+.9,y-.05,0),(x+3.0,y-.75,0),.82,.62),.3); f.put(ell((x+3.25,y-.78,0),(.72,.62,.62)),.2); f.put(cap((x+3.9,y-.98,-.5),(x+3.9,y-.98,.5),.07),.10,cut=True); chain(f,[(x+2.5,y-1.15,.62),(x+3.5,y-1.02,.5),(x+3.95,y-.98,0)],[.05,.06,.06],.08) if False else None
    for e in (-1,1): f.put(ell((x-.35,y+.85,e*.75),(.28,.62,.30),(e*.5,0,.2)),.1); f.put(ell((x+1.05,y+.32,e*.72),(.42,.30,.26)),.12); f.put(ell((x+3.72,y-.55,e*.28),(.16,.10,.12)),.05,cut=True)
def camel_face(x, y, s=10): return [q for e in (-1,1) for q in (Ba(2.2,(-e*8.6,-(x+1.25)*s,(y+.32)*s),'ebony',(.6,1,.9),14), Sw([(-e*9.6,-(x+.75)*s,(y+.62)*s),(-e*10.2,-(x+1.25)*s,(y+.72)*s),(-e*9.6,-(x+1.7)*s,(y+.45)*s)],1.6,.8,'camelw',(1,0,0),6,3))]+[To(9.4,.7,(0,-(x+2.1)*s,(y-.42)*s),'redp','Y',24,6,(1,1,1.0)), To(10.6,.7,(0,-(x-.2)*s,(y-.05)*s),'redp','Y',24,6,(1,1,1.05)), *[Tu((e*9.6,-(x+2.1)*s,(y-.42)*s),(e*10.6,-(x-.2)*s,(y-.05)*s),.65,.65,'redp',6) for e in (-1,1)]]
@prop('camel')
def _():
    f = Field((-8.6,-.1,-3.8),(16.2,22,3.8),.21); f.put(ell((-.2,12.6,0),(6.2,3.3,2.7)),0); f.put(ell((3.4,12.0,0),(2.9,3.4,2.4)),.8); f.put(ell((-.8,15.9,0),(2.7,2.7,1.5)),1.0); f.put(ell((-4.6,12.4,0),(2.3,2.9,2.3)),.6); chain(f,[(5.2,12.2,0),(7.8,11.4,0),(9.6,13.4,0),(10.3,16.8,0),(10.9,19.4,0)],[2.2,1.65,1.3,1.1,1.0],.7); camel_head(f,11.0,19.9)
    for e in (-1,1):
        chain(f,[(3.8,11.0,e*1.6),(4.1,6.3,e*1.65),(4.0,1.0,e*1.65)],[1.45,.72,.50],.4); f.put(ell((4.15,6.2,e*1.65),(.82,.95,.78)),.15); f.put(ell((4.4,.55,e*1.65),(1.05,.55,.9)),.2); chain(f,[(-4.8,11.4,e*1.6),(-3.9,7.6,e*1.75),(-5.3,5.4,e*1.7),(-4.9,1.0,e*1.7)],[1.9,1.0,.72,.50],.4); f.put(ell((-5.3,5.6,e*1.7),(.75,.8,.66)),.15); f.put(ell((-4.5,.55,e*1.7),(1.05,.55,.9)),.2); [f.put(cap((c+1.2,1.0,e*1.67),(c+2.1,.2,e*1.67),.06),.12,cut=True) for c in (3.4,-5.5)]
    chain(f,[(-6.6,13.2,0),(-7.6,10.4,0),(-7.5,7.6,0)],[.34,.24,.30],.2); f.add(lambda x,y,z: (fbm(x*1.6,y*1.0,z*1.6,3,3)-.5)*.16+np.where((y > 17)&(x < 3)|(y < 13.4)&(x > 5.4)&(x < 11),(fbm(x*3.2,y*1.4,z*3.2,8,2)-.5)*.34,0),.5)
    R = [fld(f,'camelf',.4,10,[('camelw',lambda x,y,z: (y > 17.2)&(x < 3)|(x > 5.6)&(x < 9.8)&(y < 12.2)|(x < -7.1)&(y < 9)|(x > 10)&(x < 11.8)&(y > 20.65)),('hoof',lambda x,y,z: y < .42)])]; R += [drape(f,(12.4,0),-3.6,2.6,-1.95,1.95,'L_o_d_rug1',.14,14,26)]; sad = [S([(0,0),(9,1),(13,4),(11,8),(0,9)],'leath',28)]; sad[0] = warp(sad[0], lambda x,y,z: (x*1.25, y*1.5+.9*U*10, z+.5*abs(x))); sad = [trn(sad[0],(0,0,0),(0,0,183)), *[Tu((0,a,180),(0,a*1.1,203),2.2,1.6,'walnutz',10) for a in (-10,26)], *[Ba(3.2,(0,a*1.1,204),'goldd',n=12) for a in (-10,26)]]; return R+sad+camel_face(11.0,19.9)+tassels([(s*(27.5),-q*10,97) for s in (-1,1) for q in (-3.2,-1.6,0,1.6)][:0])
@prop('camelRest')
def _():
    f = Field((-9.2,-.1,-4.8),(14.2,16,4.8),.21); f.put(ell((-.6,4.6,0),(6.4,3.3,3.0)),0); f.put(ell((3.4,4.4,0),(2.8,3.2,2.6)),.8); f.put(ell((-1.0,8.0,0),(2.7,2.5,1.5)),1.0); chain(f,[(4.8,4.8,0),(7.0,5.0,0),(8.2,7.4,0),(8.4,10.8,0),(8.9,13.0,0)],[2.1,1.6,1.3,1.1,1.0],.7); camel_head(f,9.0,13.6)
    for e in (-1,1): chain(f,[(3.4,3.6,e*2.3),(6.0,.95,e*2.3),(2.6,.65,e*2.7)],[1.25,.75,.5],.3); f.put(ell((2.2,.55,e*2.75),(.95,.5,.7)),.15); f.put(ell((-4.2,3.0,e*2.5),(3.0,2.5,1.2)),.6); chain(f,[(-2.2,1.2,e*3.3),(-5.8,.75,e*3.2),(-2.6,.55,e*3.6)],[.95,.62,.48],.25); f.put(ell((-1.8,.5,e*3.7),(1.0,.48,.7)),.15)
    chain(f,[(-6.8,4.4,0),(-8.0,2.2,.6),(-8.2,.6,1.6)],[.34,.24,.32],.2); f.add(lambda x,y,z: (fbm(x*1.6,y*1.0,z*1.6,3,3)-.5)*.16+np.where((y > 9)&(x < 3)|(y < 6)&(x > 5.4)&(x < 11)&(y > 2),(fbm(x*3.2,y*1.4,z*3.2,8,2)-.5)*.34,0),.5)
    return [fld(f,'camelf',.4,10,[('camelw',lambda x,y,z: (y > 9.3)&(x < 3)|(x > 5.6)&(x < 8.0)&(y < 5.6)&(y > 2)|(x < -7.6)|(x > 8)&(x < 9.8)&(y > 14.35)),('hoof',lambda x,y,z: y < .30)]), drape(f,(4.4,0),-3.8,2.4,-1.75,1.75,'L_o_d_rug3',.14,14,24)]+camel_face(9.0,13.6)
@prop('vulture')
def _():
    f = Field((-3.8,-.1,-2.6),(3.4,8.8,2.6),.11); f.put(ell((-.3,4.0,0),(1.9,1.9,1.5),(0,0,.5)),0); f.put(cap((-1.0,3.6,0),(-3.0,1.7,0),1.0,.55),.5); f.put(ell((.7,5.5,0),(1.05,.6,1.15)),.35); chain(f,[(.9,5.6,0),(1.7,6.1,0),(1.75,7.0,0),(1.4,7.5,0)],[.5,.38,.32,.35],.12); f.put(ell((1.45,7.75,0),(.68,.48,.44)),.12); f.put(cap((1.9,7.7,0),(2.6,7.45,0),.26,.14),.08); f.put(cap((2.6,7.45,0),(2.72,7.05,0),.14,.05),.05)
    for e in (-1,1): f.put(ell((-.7,3.9,e*1.25),(2.2,1.75,.5),(0,0,.62)),.12); [f.put(cap((-1.1-i*.36,3.0-i*.05,e*(1.55-i*.10)),(-2.2-i*.40,1.5+i*.12,e*(1.2-i*.10)),.26,.14),.06) for i in range(4)]; f.put(cap((.2,2.6,e*.62),(.35,1.4,e*.65),.52,.24),.2); f.put(cap((.35,1.4,e*.65),(.4,.3,e*.65),.17,.16),.05); [f.put(cap((.4,.25,e*.65),(.4+math.cos(a)*.85,.13,e*.65+math.sin(a)*.6),.15,.07),.05) for a in (-.6,0,.6,3.1)]; f.put(ell((1.75,7.88,e*.36),(.14,.14,.10)),.02)
    f.add(lambda x,y,z: np.where(y < 5,np.sin(x*4.5+y*6+np.sin(z*3)*2)*.035,0)+np.where((y > 5)&(y < 6)&(x < 1.6),(fbm(x*3,y*3,z*3,2)-.5)*.3,0),.3); return [fld(f,'vult',.3,10,[('ruff',lambda x,y,z: (y > 5.02)&(y < 6.05)&(x < 1.75)),('vultr',lambda x,y,z: (y >= 6.05)|(y > 5.7)&(x >= 1.4)),('beak',lambda x,y,z: (x > 2.05)&(y > 6.8)|(y < 1.45)),('ebony',lambda x,y,z: (np.abs(np.abs(z)-.42) < .1)&(np.abs(y-7.88) < .12)&(np.abs(x-1.75) < .15))])]
@prop('tortoise')
def _():
    f = Field((-3.6,-.1,-2.8),(4.4,3.6,2.8),.10); f.put(ell((-.2,1.5,0),(2.5,1.75,2.0)),0); f.put(ell((-.2,.95,0),(2.75,.32,2.2)),.15); f.put(cap((2.1,1.3,0),(3.1,1.9,0),.45,.40),.15); f.put(ell((3.45,2.05,0),(.66,.48,.48)),.12); [(f.put(cap((a*1.6,.9,e*1.5),(a*2.1,.35,e*1.9),.55,.48),.15), f.put(ell((3.7,2.22,e*.36),(.13,.13,.1)),.02)) for a in (-1,1) for e in (-1,1)]; f.put(cap((-2.5,.8,0),(-3.1,.55,0),.2,.07),.1)
    c = [(-.2+1.35*math.cos(a)*q,0,1.2*math.sin(a)*q) for q, n in ((0,1),(1,6),(1.72,10)) for a in [k*2*PI/n for k in range(n)]]
    def pl(x, y, z): d = np.sort(np.stack([np.hypot(x-a, z-b) for a, _, b in c]),0); return np.where((y > 1.0)&(x < 2.3), np.clip(.16-(d[1]-d[0]),0,.16)*.9-np.clip(.5-d[0],0,.5)*.22, 0)
    f.add(pl,.4); return [fld(f,'shellt',.25,12,[('cactp',lambda x,y,z: (x > 2.15)|(y < .72)|(x < -2.75)),('ebony',lambda x,y,z: (np.abs(np.abs(z)-.38) < .1)&(np.abs(y-2.22) < .12)&(np.abs(x-3.72) < .14))])]
@prop('snakeBasket')
def _():
    R = [L(smooth_pr([(0,0),(20,0),(26,8),(28,22),(24,38),(20,44)])+[(18,44),(21,36),(0,30)],'wicker',44), To(20,1.6,(0,0,44),'reedp'), To(27.6,1.2,(0,0,22),'redp'), trn(L([(0,5),(3,5),(20,1.4),(22,0),(20,-1),(0,-1)],'wicker',40),(1.15,0,0),(0,31,20))]; f = Field((-2.6,2.6,-2.6),(3.6,11.4,2.6),.10); chain(f,[(-1.2,3.2,.6),(.2,3.4,1.2),(1.0,3.9,0),(.2,4.6,-.9),(-.9,5.4,-.2),(-.6,6.6,.2),(.1,7.8,0),(.2,8.9,0)],[.48,.48,.46,.45,.44,.42,.40,.36],.12); f.put(ell((.18,8.9,0),(.30,1.35,1.15)),.35); f.put(ell((.75,10.05,0),(.80,.38,.46)),.2); [f.put(ell((.95,10.28,e*.32),(.15,.15,.12)),.03) for e in (-1,1)]
    return R+[fld(f,'snake',.25,10,[('snakeb',lambda x,y,z: (x > .30)&(y > 6.2)&(y < 10.0)&(np.abs(z) < .8)&((y*2.2)%1 > .3)),('ebony',lambda x,y,z: (np.abs(np.abs(z)-.38) < .09)&(np.abs(y-10.28) < .12)&(np.abs(x-.98) < .13))]), Wire([(0,-15,99.6),(0,-19,99),(-1.4,-21.5,98)],.25,'redp',5,3), Wire([(0,-19,99),(1.4,-21.5,98)],.25,'redp',5,3)]
@prop('skullCow')
def _():
    f = Field((-2.6,-.1,-6.8),(4.2,4.6,6.8),.13); f.put(ell((-.8,2.2,0),(1.4,1.3,1.5)),0); f.put(cap((0,2.1,0),(3.2,1.1,0),1.1,.62),.4); f.put(ell((3.4,1.0,0),(.6,.62,.75)),.2); f.put(ell((-.9,.6,0),(1.0,.7,.9)),.3)
    for e in (-1,1): f.put(ell((-.05,2.45,e*1.15),(.55,.5,.6)),.08,cut=True); f.put(ell((3.2,1.5,e*.32),(.62,.26,.2)),.06,cut=True); f.put(ell((.2,2.95,e*1.05),(.5,.2,.35)),.12); chain(f,[(-1.2,3.0,e*1.2),(-1.5,3.3,e*3.0),(-1.0,3.6,e*4.8),(.1,4.1,e*6.1)],[.52,.42,.28,.08],.1); [f.put(ell((1.0+i*.42,.65,e*.62),(.2,.4,.2)),.04) for i in range(5)]
    f.add(lambda x,y,z: (fbm(x*1.5,y*1.5,z*1.5,4,3)-.5)*.14+np.maximum(.03-np.abs(noise3(x*1.2,y,z*1.2,3)-.5),0)*1.6,.3); return [fld(f,'bonep',.25,10,[('horn',lambda x,y,z: np.abs(z) > 1.75)])]
# ───────── plants
def ribbed(pts, r, n=12, m='cactg', sd=1): # column cactus with ribs and spines
    P0 = [Vector(p) for p in pts]; F = 14; R = random.Random(sd); vs, fs = [], []; path = []
    for i in range(F+1): t = i/F*(len(P0)-1); k = min(int(t),len(P0)-2); f = t-k; a, b, c, d = P0[max(k-1,0)], P0[k], P0[k+1], P0[min(k+2,len(P0)-1)]; path.append(.5*((2*b)+(-a+c)*f+(2*a-5*b+4*c-d)*f*f+(-a+3*b-3*c+d)*f**3))
    up = Vector((.02,1,.01)); K = n*2; O = []
    for i, p in enumerate(path):
        d = (path[min(i+1,F)]-path[max(i-1,0)]).normalized(); x = d.cross(up).normalized(); y = d.cross(x); t = i/F; rr = r*(math.sqrt(max(0,1-((t-.86)/.14)**2)) if t > .86 else 1)*(.86+.14*min(1,t*5))
        for j in range(K): a = j*2*PI/K; q = rr*(1 if j%2 else .80); w = p+x*math.cos(a)*q+y*math.sin(a)*q; vs.append(w*U); (i%1 == 0 and j%4 == 1 and 0 < i < F and O.extend([(w,w+(x*math.cos(a+e)+y*math.sin(a+e)).normalized()*2.8+Vector((0,0,.8*e)),.28) for e in (-.6,.6)]))
    for i in range(F): fs += [(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j) for j in range(K)]
    vs += [path[-1]*U]; fs += [(F*K+j,F*K+(j+1)%K,len(vs)-1) for j in range(K)]; return [mesh('ca',vs,fs,m), needles(O)]
@prop('saguaro')
def _(): R = ribbed([(0,0,0),(1,0,50),(-1,0,100),(0,0,172)],17,12); R += ribbed([(12,0,70),(38,2,74),(46,2,96),(45,2,134)],11.5,10,'cactg',2); R += ribbed([(-12,0,54),(-34,-3,58),(-41,-3,76),(-40,-3,104)],10.5,10,'cactg',3); return R+petals(2,-3,172,8,'pwhite','pyel',10,.5)+petals(45,2,134,6.5,'pinkf','pyel',9,.5)+[dimple(Ba(30,(0,0,0),'sandst',(1,1,.2),24),.8,.5)]
@prop('pricklyPear')
def _():
    NE = []; rnd = random.Random(8); R = [dimple(Ba(26,(0,0,0),'sandst',(1,1,.2),22),.8,.5)]
    def pad(b, d, l, k, yaw):
        c = b+d*l*.48; o = Ba(1,(0,0,0),'cactp',(1,1,1),20); rot_ = d.to_track_quat('Z','Y').to_matrix().to_4x4()@Matrix.Rotation(yaw,4,'Z'); o.data.transform(Matrix.Translation(c*U)@rot_@Matrix.Diagonal((l*.40,l*.12,l*.53,1))); apply(o,True); R.append(o)
        for i in range(16): a, q = i*2.4, math.sqrt((i+.5)/16)*.8; s = 1 if i%2 else -1; p = c+(rot_@Vector((math.cos(a)*q*l*.40, s*l*.12*math.sqrt(1-q*q), math.sin(a)*q*l*.53))); nn = (rot_@Vector((0,s,0))).normalized(); NE.extend([(p,p+nn*3+Vector((rnd.uniform(-1.6,1.6),0,rnd.uniform(-1.6,1.6))),.26) for _ in range(3)])
        if k:
            for e in ((-.6,.62) if k > 1 else (rnd.choice((-.5,.5)),)): dd = (d+(rot_@Vector((e*1.25,0,0)))+Vector((0,rnd.uniform(-.3,.3),.25))).normalized(); pad(b+d*l*.90+(rot_@Vector((e*l*.30,0,0))),dd,l*rnd.uniform(.74,.88),k-1,yaw+rnd.uniform(-.7,.7))
        else: t = b+d*l*1.0; R.extend([L([(0,0),(2.6,1),(3.4,5),(2.8,8),(0,7.4)],'pinkf',14,loc=tuple(t+(rot_@Vector((q*l*.18,0,0)))-Vector((0,0,1.5)))) for q in (-1,0,1)])
    pad(Vector((-6,0,0)),Vector((-.22,0,1)).normalized(),44,2,.3); pad(Vector((9,3,0)),Vector((.36,.1,1)).normalized(),38,2,-.6); pad(Vector((2,-9,0)),Vector((.05,-.4,1)).normalized(),30,1,1.2); return R+[needles(NE)]
@prop('barrelCactus')
def _():
    n = 20; O = []; vs, fs = [], []; K = n*2; F = 12
    for i in range(F+1):
        t = i/F; h = 44*t; r = 25*math.sin(PI*(.18+.76*t))**.62
        for j in range(K): a = j*2*PI/K; q = r*(1 if j%2 else .80); w = Vector((math.cos(a)*q,math.sin(a)*q,h)); vs.append(w*U); (j%2 and 1 < i < F and (i+j//2)%2 == 0 and O.extend([(w,w+Vector((math.cos(a+e)*3.8,math.sin(a+e)*3.8,1.4)),.34) for e in (-.7,0,.7)]))
    for i in range(F): fs += [(i*K+j,i*K+(j+1)%K,(i+1)*K+(j+1)%K,(i+1)*K+j) for j in range(K)]
    vs.append(Vector((0,0,43))*U); fs += [(F*K+j,F*K+(j+1)%K,len(vs)-1) for j in range(K)]; R = [mesh('bc',vs,fs,'cactg'),needles(O), dimple(Ba(30,(0,0,0),'sandst',(1,1,.14),22),.6,.5)]
    for k in range(7): a = k*2*PI/7; R += petals(math.cos(a)*8,math.sin(a)*8,43.4,5.4,'pyel','core',9,.6,k)
    return R
@prop('aloe')
def _(): return vase(smooth_pr([(0,0),(14,0),(20,14),(21,26),(19,30)])+[(17,30),(0,27)],'terral',((9,11,'lapisp'),(13,19,'cream'),(21,23,'lapisp')),40)+[blades(0,0,26,26,58,9,'cactp',5,1.15,.9), blades(0,0,28,12,40,7,'mint',9,1.4,.7), Tu((3,0,30),(6,1,86),.8,.6,'mint',7), *[Tu((6+math.cos(i*2.4)*1,1,62+i*2.2),(6+math.cos(i*2.4)*4.4,1+math.sin(i*2.4)*4.4,58+i*2.3),1.2,.7,'coneo',7) for i in range(12)]]
@prop('tumbleweed')
def _():
    R = random.Random(6); O = []
    for i in range(46):
        u = Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1))).normalized(); v = u.cross(Vector((R.gauss(0,1),R.gauss(0,1),R.gauss(0,1)))).normalized(); r = R.uniform(20,31); a0 = R.random()*6; O.append(Wire([tuple(Vector((0,0,31))+(u*math.cos(a0+t)+v*math.sin(a0+t))*r*(1-.10*t)+Vector((R.uniform(-2,2),R.uniform(-2,2),R.uniform(-2,2)))) for t in (0,.6,1.2,1.8,2.4,3.0)],R.uniform(.5,.95),'dry',5,2))
    return O
@prop('palmSmall')
def _():
    R = random.Random(4); O = [L(smooth_pr([(0,0),(15,0),(12,10),(9,40),(8.6,80),(10,96)])+[(0,100)],'trunkp',20)]
    for i in range(26): z = 4+i*3.6; a = i*2.4; r = float(np.interp(z,(0,10,40,96),(14,11.5,8.6,9.4))); [O.append(trn(B((9,3.2,9),(0,0,0),'dry' if i%2 else 'trunkp',.8,(-.4,0,0)),(0,0,a+q*2*PI/3+PI/2),(math.cos(a+q*2*PI/3)*r,math.sin(a+q*2*PI/3)*r,z))) for q in range(3)]
    vs, fs = [], []
    for i in range(15):
        a = i*2.39996; e = 1.25-1.35*i/15; d = Vector((math.cos(a),math.sin(a),0)); s = Vector((-d.y,d.x,0)); q = Vector((0,0,98)); l = R.uniform(84,104); pts = []
        for j in range(9): pts.append(q.copy()); q = q+(d*math.cos(e)+Vector((0,0,math.sin(e))))*l/8; e -= .16+.05*j
        O.append(Wire([tuple(p) for p in pts],.9,'mint',5,2))
        for j in range(1,17):
            t = j/16*7.9; k = min(7,int(t)); p = pts[k].lerp(pts[k+1],t-k); tg = (pts[k+1]-pts[k]).normalized(); nn = tg.cross(s); nn = nn if nn.z > 0 else -nn; L_ = 27*math.sin(PI*min(1,j/16*.84+.14))**.7
            for g_ in (-1,1): dr = (s*g_+tg*.65+nn*.15).normalized(); w = tg*1.9; m_ = p+dr*L_*.55; z_ = m_+(dr+Vector((0,0,-.55))).normalized()*L_*.5; b = len(vs); vs += [p-w*.5,p+w*.5,m_+w*.7,m_-w*.7,z_]; f = [(b,b+1,b+2,b+3),(b+3,b+2,b+4)]; b2 = len(vs); vs += [v-nn*.25 for v in vs[b:b+5]]; fs += f+[tuple(c+5 for c in x[::-1]) for x in f]
    me = bpy.data.meshes.new('pf'); me.from_pydata([v*U for v in vs],[],fs); me.materials.append(M['leaf']); me.update(); o = bpy.data.objects.new('pf',me); C().collection.objects.link(o); O.append(o); return O+[Ba(3.4,(math.cos(a)*13+R.uniform(-3,3),math.sin(a)*13+R.uniform(-3,3),86-j*4),'dates_',(1,1,1.4),8) for a in (.5,2.6,4.7) for j in range(6)]
# ───────── the market
def rug(n): return 'L_o_d_'+n
def rolled(l, r, n): # a rug rolled up, standing on its end
    vs, uv = [], []; N = 90; turns = 3.2; H = 8
    for k in range(N+1): a = k/N*turns*2*PI; q = 2.6+(r-2.6)*k/N; [vs.append((math.cos(a)*q*U, math.sin(a)*q*U, l*U*h/H)) or uv.append((k/N*1.6%1.0, h/H)) for h in range(H+1)]
    F = [(k*(H+1)+h,(k+1)*(H+1)+h,(k+1)*(H+1)+h+1,k*(H+1)+h+1) for k in range(N) for h in range(H)]; n0 = len(vs); vs += [(x*.955,y*.955,z) for x, y, z in vs]; F += [tuple(i+n0 for i in f[::-1]) for f in F]; F += [(k*(H+1)+H,(k+1)*(H+1)+H,(k+1)*(H+1)+H+n0,k*(H+1)+H+n0) for k in range(N)]+[(N*(H+1)+h,N*(H+1)+h+n0,N*(H+1)+h+1+n0,N*(H+1)+h+1) for h in range(H)]; me = bpy.data.meshes.new('ru'); me.from_pydata(vs,[],F); me.materials.append(M[rug(n)]); ly = me.uv_layers.new(name='L'); [setattr(ly.data[i],'uv',uv[me.loops[i].vertex_index%n0]) for i in range(len(me.loops))]; [setattr(p,'use_smooth',True) for p in me.polygons]; me.update(); o = bpy.data.objects.new('ru',me); C().collection.objects.link(o); return o
@prop('rugRoll')
def _(): return [rolled(128,13,'rug2'), *[To(13.4,1.0,(0,0,z),'sackc') for z in (34,92)], trn(rolled(104,10.5,'rug4'),(0,.0,1.),(23,6,0)), *[To(10.9,.9,(23,6,z),'sackc') for z in (30,74)]]
@prop('rugStack')
def _(): 
    R = []; z = 0; rnd = random.Random(3)
    for i, n in enumerate(('rug1','rug3','rug2','rug4','rug1','rug3')): h = 6.4; o = B((82,60,h),(0,0,0),'redp',2.8); R.append(trn(o,(0,0,rnd.uniform(-.09,.09)),(rnd.uniform(-2,2),rnd.uniform(-2,2),z+h/2))); t = luv(B((80,58,.5),(0,0,0),rug(n),.1),'top'); R.append(trn(t,(0,0,0),(0,0,z+h+.05))) if i == 5 else R.append(trn(luv(B((79,1.2,h-2.6),(0,-30,0),rug(n),.3),'flat'),(0,0,rnd.uniform(-.05,.05)),(0,-.4,z+h/2))); z += h
    return R
@prop('pouf')
def _(): o = S([(0,0),(22,0),(29,6),(31,17),(28,29),(16,35),(0,36)],'leath',48); return [warp(o, lambda x,y,z: (lambda a, r, k: (math.cos(a)*r*k, math.sin(a)*r*k, z))(math.atan2(y,x), math.hypot(x,y), 1-.05*abs(math.cos(math.atan2(y,x)*6))**8)), *[Wire([(math.cos(a)*r,math.sin(a)*r,z) for r, z in ((4,36.2),(16,35.2),(27.4,29.4),(30.0,17),(28.4,6))],.45,'goldd',5,3) for a in [k*PI/6 for k in range(12)]], luv(L([(0,36),(9,36),(9,36.8),(0,36.9)],'goldd',28),'top'), To(9,.8,(0,0,36.4),'redp')]
@prop('hookah')
def _():
    R = [S([(0,0),(11,0),(17,7),(16,17),(9,26),(5,33),(5,38)],'lapisp',44), L([(16.9,9),(17.4,9.3),(17.2,12.6),(16.7,13)],'goldp',44), L(smooth_pr([(5.4,37),(6.6,39),(3,43),(2.2,50),(4.6,56),(2,61),(1.8,72),(5,77),(2.4,81),(2,88)])+[(11,89),(12,90.4),(2,91),(2,95),(5,99),(6,103),(0,102)],'goldp',36), *[Ba(2,(math.cos(a)*2.6,math.sin(a)*2.6,103),'ember',(1,1,.8),8) for a in (0,2.1,4.2)]]
    return R+[Wire([(4,-3,41),(16,-10,46),(27,-14,34),(24,-18,14),(6,-24,3),(-16,-22,2.4),(-25,-10,2.4),(-22,6,8),(-19,8,30)],1.5,'redp',9,7), Tu((-19,8,30),(-17.6,9,44),1.7,.9,'goldp',10), To(1.9,.6,(-19,8,31),'goldp')]
@prop('lampGenie')
def _():
    f = Field((-3.6,-.1,-2.0),(5.4,4.6,2.0),.08); f.put(ell((0,1.9,0),(2.0,.98,1.6)),0); f.put(cap((0,1.0,0),(0,.5,0),.5,.55),.3); f.put(ell((0,.25,0),(1.2,.26,1.1)),.2); chain(f,[(1.5,1.9,0),(2.8,2.0,0),(3.7,2.6,0),(4.5,3.2,0)],[.75,.52,.38,.34],.3); f.put(ell((4.7,3.4,0),(.42,.18,.3)),.1); f.put(cap((4.6,3.2,0),(4.8,3.8,0),.18),.06,cut=True); f.put(ell((0,2.85,0),(1.1,.4,1.0)),.12); f.put(cap((0,3.2,0),(0,3.5,0),.25,.12),.15); f.put(ell((0,3.72,0),(.26,.28,.26)),.06); chain(f,[(-1.7,2.2,0),(-2.7,2.9,0),(-3.1,2.1,0),(-2.5,1.3,0),(-1.7,1.5,0)],[.22,.2,.18,.18,.2],.1); f.add(lambda x,y,z: np.where((np.abs(y-1.9) < .7)&(x < 1.9)&(x > -1.9),np.abs(np.sin(np.arctan2(z,x)*8))*.05,0),.3); return [fld(f,'goldp',.25,9.5,[('lapisp',lambda x,y,z: (np.abs(y-2.62) < .1)&(np.abs(x) < 1.5)),('gemr',lambda x,y,z: (y > 3.45)&(np.abs(x) < .5))])]
@prop('teaTable')
def _(): 
    R = [L([(0,43),(37,43),(39,45.4),(38,46),(36,44.6),(0,44.6)],'goldp',56), *[Tu((math.cos(a)*30,math.sin(a)*30,0),(math.cos(a+1.0)*22,math.sin(a+1.0)*22,43),1.6,1.6,'walnutz',10) for a in [k*PI/3 for k in range(6)]], *[Tu((math.cos(a)*30,math.sin(a)*30,0),(math.cos(a-1.0)*22,math.sin(a-1.0)*22,43),1.6,1.6,'walnutz',10) for a in [k*PI/3 for k in range(6)]], *[To(r,.35,(0,0,44.7),'goldd',n=48,k=5) for r in (12,24,33)]]
    R += [trn(o,(0,0,0),(-6,5,44.6)) for o in (S([(0,0),(6,0),(9,5),(8,11),(4,15),(3.4,17)],'steelr',32), L([(3.6,17),(4,17.6),(2,20.6),(.8,22),(1.4,23.6),(0,25)],'steelr',28), Wire([(7,0,6),(12,0,9),(14.5,0,15),(17,0,16.4)],1.1,'steelr',8,5), Wire([(-6.6,0,12),(-12,0,13.6),(-12.6,0,6),(-7.6,0,4)],.8,'steelr',7,5))]; return R+[L([(0,44.6),(2.6,44.6),(3.6,50.6),(3.2,50.6),(2.6,46),(0,46)],m,20,loc=(x,y,0)) for x, y, m in ((14,-10,'terrad'),(20,4,'turqp'),(3,-18,'lapisp'),(-19,-12,'terrad'))]+[L([(0,44.6),(5,44.6),(9,47.6),(8.4,47.8),(4.6,45.4),(0,45.4)],'goldd',28,loc=(-20,14,0)), *[Ba(1.9,(-20+math.cos(i*2.4)*3.6,14+math.sin(i*2.4)*3.6,47.4+(i%3)*1.2),'dates_',(1,1.5,1),8) for i in range(9)]]
@prop('drumGoblet')
def _(): return [L(smooth_pr([(0,0),(13,0),(14,2),(9,16),(7.6,26),(12,36),(18,46),(18.6,56)])+[(18.6,58),(0,58)],'turqp',44), *vase(smooth_pr([(0,0),(13,0),(14,2),(9,16),(7.6,26),(12,36),(18,46),(18.6,56)])+[(18.6,58),(0,58)],'turqp',((3,5,'goldp'),(18,22,'cream'),(38,40,'goldp'),(44,50,'redp')),44)[1:], L([(0,59.2),(17.6,58.8),(19.4,57.4),(19.4,53),(18.4,52.8)],'linenw',44), *[Tu((math.cos(a)*19.4,math.sin(a)*19.4,54),(math.cos(a+.24)*18.2,math.sin(a+.24)*18.2,41),.35,.35,'sackc',5) for a in [k*2*PI/16 for k in range(16)]], *[Tu((math.cos(a)*19.4,math.sin(a)*19.4,54),(math.cos(a-.24)*18.2,math.sin(a-.24)*18.2,41),.35,.35,'sackc',5) for a in [k*2*PI/16 for k in range(16)]], To(18.3,.7,(0,0,41),'sackc')]
@prop('dateBasket')
def _(): 
    rnd = random.Random(2); R = [L(smooth_pr([(0,0),(17,0),(22,8),(26,22),(27,27)])+[(24.6,27),(20,10),(0,8)],'wicker',44), To(26.2,1.5,(0,0,27),'reedp',n=44), *[Wire([(s*26,-5,26),(s*31,-4,33),(s*31,4,33),(s*26,5,26)],1.2,'reedp',8,5) for s in (-1,1)], warp(Ba(1,(0,0,0),'dates_',(1,1,1),20), lambda x,y,z: (x*23.4,y*23.4,z*11+25*U))]
    for i in range(120): a, q = i*2.39996, math.sqrt((i+.5)/120)*23; R.append(trn(Ba(2.5,(0,0,0),'dates_' if i%3 else 'terrad',(1,1,1.6),8),(rnd.uniform(0,3),rnd.uniform(0,3),0),(math.cos(a)*q,math.sin(a)*q,25+11*math.sqrt(max(0,1-(q/24.6)**2)))))
    return R
def spice(m, r=21, h=40, x=0, y=0): # open sack with a cone of powder
    o = S([(0,0),(r*.86,0),(r*1.04,h*.16),(r*1.0,h*.62),(r*.88,h*.88)],'sackc',44); o = warp(o, lambda a,b,c: (lambda t, q: (math.cos(t)*q*(1+.035*math.sin(t*7+c*2)), math.sin(t)*q*(1+.035*math.sin(t*7+c*2)), c))(math.atan2(b,a), math.hypot(a,b))); return [trn(q,(0,0,0),(x,y,0)) for q in (o, L(smooth_pr([(r*.86,h*.86),(r*1.02,h*.90),(r*1.10,h*.98),(r*1.0,h*1.05),(r*.86,h*1.0),(r*.82,h*.9)]),'sackc',44), dimple(L(smooth_pr([(r*.92,h*.93),(r*.6,h*1.10),(r*.25,h*1.34),(0,h*1.44)]),m,40),.5,4.), *[Tu((r*.2,-r*.2,h*1.2),(r*.75,-r*.62,h*1.42),.8,.8,'walnut',8), Ba(3.4,(r*.15,-r*.15,h*1.18),'walnut',(1,1,.6),12)])]
P['spiceRed'] = lambda: spice('papri'); P['spiceYellow'] = lambda: spice('saff'); P['spiceBlue'] = lambda: spice('indig',19,36)
@prop('sacks')
def _():
    def sack(x, y, a, k=1., tie='redp', lean=(0,0)): # filled, tied at the neck, the cloth above it spread
        o = L(smooth_pr([(0,.4),(19,0),(24.5,5),(26,17),(24,32),(17,45),(8,52.5),(5.2,55.5),(6.4,59),(11,65),(12.4,67.5),(9.6,66),(4,60),(0,59)],3),'sackc',50)
        def f(p,q,r): t = math.atan2(q,p); d = math.hypot(p,q); z = r/U; n = max(0,min(1,(z-30)/22)); w = 1+.035*math.sin(t*3+a*5)*(1-n)+(.05+.16*n)*math.sin(t*11+z*.05)*n*(1 if z < 55 else .9)+.018*math.sin(t*5+z*.16); s = 1+.10*math.cos(t*4)*(1-n); return (math.cos(t)*d*w*s+lean[0]*U*(z/60)**2, math.sin(t)*d*w*s+lean[1]*U*(z/60)**2, r)
        return [trn(warp(q,(lambda p,q_,r: tuple(v*k for v in (p,q_,r)))),(0,0,a),(x,y,0)) for q in (warp(o,f), warp(To(6.6,1.3,(0,0,55.4),tie,'Z',22,7),lambda p,q,r: (p+lean[0]*U*.86,q+lean[1]*U*.86,r)), warp(L([(24.9,9.4),(26.2,9.6),(26.8,13.4),(25.4,13.6)],'redp',50),f))]
    return ground(sack(-20,-12,.3,1.,'redp',(-3,0))+sack(21,-6,1.7,.92,'redp',(4,1))+sack(-1,24,3.0,1.08,'redp',(0,3)))
@prop('barrel')
def _(): return [S([(0,0),(23,0),(24,1),(29.6,24),(31,44),(29.6,64),(24,87),(23,88)],'walnutz',40), L([(0,85),(22,85)],'oak',30), *[L([(r-.4,z-3.4),(r+.9,z-3),(r+1.1,z+3),(r-.4,z+3.4)],'iron',40) for z, r in ((8,25.8),(26,30.0),(62,30.0),(80,25.8))], *[Tu((math.cos(a)*23.4,math.sin(a)*23.4,88),(math.cos(a)*23.6,math.sin(a)*23.6,83),.3,.3,'ebony',4) for a in [k*2*PI/20 for k in range(20)]], Tu((0,-30,40),(0,-38,39),2,1.7,'oak',12), Tu((0,-36,36),(0,-36,45),1.3,1.6,'oak',10)]
@prop('cartWheel')
def _(): R = [To(52,4.2,(0,7,56),'walnut','Y',56,10), To(54.8,1.9,(0,7,56),'iron','Y',56,8), Cy(9,17,(0,5,56),'walnut','Y',1.5), Cy(4,20,(0,5,56),'iron','Y',.6), *[Tu((math.cos(a)*8,7,56+math.sin(a)*8),(math.cos(a)*50,7,56+math.sin(a)*50),2.6,2.0,'walnutz',10) for a in [k*2*PI/12 for k in range(12)]]]; return [trn(q,(-.10,0,0),(0,0,0)) for q in R]+[dimple(Ba(27,(0,0,0),'sandst',(1.3,.9,.26),22),.8,.5)]
@prop('handcart')
def _():
    R = [B((78,122,3),(0,0,47),'walnut',.6), *[B((3,122,18),(s*38,0,57),'walnut',.6) for s in (-1,1)], B((78,3,18),(0,60,57),'walnut',.6), *[Tu((s*34,58,45),(s*31,-104,52),2.6,2.0,'walnut',12) for s in (-1,1)], Tu((-32,-98,52),(32,-98,52),2,2,'walnut',12), Tu((-46,14,33),(46,14,33),2.6,2.6,'iron',12), *[Tu((s*28,-52,46),(s*30,-55,0),2.4,2,'walnutz',10) for s in (-1,1)]]
    for s in (-1,1): R += [To(30,2.8,(s*44,14,33),'walnut','X',40,8), To(32,1.2,(s*44,14,33),'iron','X',40,6), Cy(6,9,(s*44,14,33),'walnut','X',1.), *[Tu((s*44,14+math.cos(a)*5,33+math.sin(a)*5),(s*44,14+math.cos(a)*29,33+math.sin(a)*29),1.8,1.4,'walnutz',8) for a in [k*PI/4 for k in range(8)]]]
    rnd = random.Random(5); return R+[dimple(Ba(rnd.uniform(9.5,12.5),(-24+(i%4)*16+rnd.uniform(-2,2),-42+(i//4)*19,58+rnd.uniform(0,3)),'melonr' if i%3 else 'melon',(1,1.12,.95),20),.4,2.) for i in range(20)]+[dimple(Ba(11,(-14+(i%3)*15,-28+(i//3)*22,74),'melonr',(1,1.1,.95),20),.4,2.) for i in range(9)]
@prop('pillowPile')
def _(): 
    def cu(s, m): o = Ba(1,(0,0,0),m,(1,1,1),26); return warp(o, lambda x,y,z: (abs(x/U)**.62*math.copysign(1,x)*s*U, abs(y/U)**.62*math.copysign(1,y)*s*U, z*s*.40*(1-.45*abs(x*y)/U/U)))
    return ground([q for i, (m, x, y, z, r) in enumerate((('redp',-20,6,9,.3),('indig',21,4,9,-.2),('saff',0,-15,9,.8),('turqp',-3,14,21,.1),('papri',4,-4,29,.6))) for q in ([trn(cu(23,m),(.12*(i%3-1),.1*(i%2),r),(x,y,z))]+[trn(Ba(2.2,(a*21,b*21,0),'goldd',n=8),(.12*(i%3-1),.1*(i%2),r),(x,y,z)) for a in (-1,1) for b in (-1,1)])])
@prop('brazier')
def _(): return [L(smooth_pr([(0,58),(10,58),(24,66),(29,76),(29,80)])+[(26,80),(20,70),(0,68)],'goldd',44), To(28,1.4,(0,0,79),'goldp',n=44), *[Wire([(math.cos(a)*9,math.sin(a)*9,60),(math.cos(a)*15,math.sin(a)*15,36),(math.cos(a)*12,math.sin(a)*12,16),(math.cos(a)*24,math.sin(a)*24,1.6)],1.9,'goldd',8,6) for a in [k*2*PI/3+PI/2 for k in range(3)]], To(13,1.1,(0,0,24),'goldd'), *[dimple(Ba(6.4,(math.cos(i*2.4)*(3+i*1.5),math.sin(i*2.4)*(3+i*1.5),75),'ebony' if i%3 else 'ember',(1,1,.7),10),1.,1.) for i in range(11)], *[warp(S([(0,0),(5,3),(6,9),(3,19),(0,27)],'ember' if j else 'coneo',16), lambda x,y,z,j=j: (x+math.sin(z*1.6+j)*.12+(j-1)*.42, y+math.cos(z*1.3+j*2)*.12+(j%2)*.3, z*(1-.2*j)+77*U)) for j in range(3)]]
@prop('waterSkin')
def _(): return [trn(warp(S([(0,0),(7,1),(15,12),(16,28),(9,42),(3.6,48),(3.4,54)],'leath',36), lambda x,y,z: (x*1.25,y*.72,z)),(0,0,0),(0,0,18)), Tu((0,0,70),(0,0,75),3.6,3.2,'leathd',12), *[Tu((a*34,b*18,0),(-a*3,-b*2,98),1.6,1.3,'walnutz',9) for a, b in ((1,1),(-1,1),(0,-1.3))], To(3.4,.9,(0,0,91),'sackc',n=16,k=6), Wire([(0,0,90),(0,0,82),(0,0,74)],.6,'sackc',6,3), Wire([(-13,0,60),(-18,-2,72),(-3,0,78)],.6,'sackc',6,4), Wire([(13,0,60),(18,-2,72),(3,0,78)],.6,'sackc',6,4)]
# ───────── the dig
@prop('digCrate')
def _(): # a find, packed in straw
    R = [B((72,50,3),(0,0,3),'crate',.4), *[B((72,2.6,11),(0,s*24,z),'crate',.5) for s in (-1,1) for z in (9,21.4,33.8)], *[B((2.6,46,11),(s*34.7,0,z),'crate',.5) for s in (-1,1) for z in (9,21.4,33.8)], *[B((5,5,38),(x*31,y*20.4,21),'oakz',.5) for x in (-1,1) for y in (-1,1)], trn(B((74,52,2.4),(0,0,0),'crate',.4),(1.32,.04,0),(4,38,27))]; rnd = random.Random(3); S_ = []
    for i in range(260): x, y = rnd.uniform(-31,31), rnd.uniform(-20,20); a = rnd.random()*6; l = rnd.uniform(6,12); S_.extend([(Vector((x,y,37+rnd.uniform(-1,3))),Vector((x+s*math.cos(a)*l,y+s*math.sin(a)*l*.6,33+rnd.uniform(-1,4))),.55) for s in (-1,1)])
    v = [trn(o,(1.15,.0,.5),(-10,8,39)) for o in P['amphora']()[:1]]; [o.data.transform(Matrix.Identity(4)) for o in v]; pr = smooth_pr([(0,0),(5,0),(11,12),(12,22),(6,32),(5,36),(7,40)])+[(6,40),(0,34)]; f = Field((-2.6,-3.4,-3.6),(3.4,3.2,3.6),.17); dstone.head(f,(0,0,0),1.,False,1.); f.d = np.maximum(f.d,-2.4-f.grid()[1]); [bpy.data.objects.remove(o) for o in v]; return R+[needles(S_,'straw'), B((66,44,3),(0,0,33),'straw',.5)]+[trn(o,(1.1,.0,.7),(-14,10,38)) for o in vase(pr,'terral',((14,16,'terrad'),(18,22,'lapisp')),32)]+[fld(f,'nemes',.25,4.4,[('goldp',lambda x,y,z: (x > .72)&(y > -1.95)&(y < 1.18)&(np.abs(z) < 1.32))],(15,-2,45))]
@prop('jerrycan')
def _(): R = [B((35,17,44),(0,0,23),'khakip',2.6), *[Sw([(-12,s*8.7,12),(0,s*8.9,24),(12,s*8.7,36)],2.4,1.0,'khakid',(1,0,1),6,3) for s in (-1,1)], *[Sw([(12,s*8.7,12),(0,s*8.9,24),(-12,s*8.7,36)],2.4,1.0,'khakid',(1,0,-1),6,3) for s in (-1,1)], *[Tu((-12,y,49),(8,y,49),1.1,1.1,'khakid',8) for y in (-5,0,5)], *[B((2.4,13,6),(x,0,47),'khakid',.6) for x in (-12,8)], trn(Cy(3.8,6,(0,0,0),'khakid',b=.8),(0,.6,0),(14.6,0,47))]; return R
@prop('pickShovel')
def _(): # tools leaning together on a heap of sand
    R = [dimple(L(smooth_pr([(38,0),(26,8),(12,18),(0,23)]),'sandst',36),2.0,.4)]; R += [trn(o,(.10,.20,0),(-6,2,12)) for o in (Tu((0,0,0),(0,0,96),1.8,1.7,'oakz',12), warp(Tu((-30,0,96),(30,0,96),2.2,2.2,'iron',10), lambda x,y,z: (x,y*(1.4-.5*abs(x)/(30*U)),z-(x/U)**2*.012*U)), B((8,5,7),(0,0,96),'iron',1.))]; blade = warp(B((21,1.2,27),(0,0,0),'steelr',.5), lambda x,y,z: (x*(1-.25*max(0,-z/(13*U))),y+(x/U)**2*.02*U,z)); return R+[trn(o,(-.12,-.16,.2),(12,4,8)) for o in (Tu((0,0,24),(0,0,104),1.7,1.7,'oakz',12), trn(blade,(PI,0,0),(0,0,16)), Tu((0,0,22),(0,0,32),2.2,1.9,'steelr',12), Tu((-7,0,106),(7,0,106),1.7,1.7,'oak',10))]+[L([(0,0),(9,0),(12,20),(11,20),(0,3)],'steelr',28,loc=(-24,-18,1)), Wire([(-35,-18,20),(-24,-18,33),(-13,-18,20)],.5,'steelr',6,6)]
@prop('tripod')
def _(): # surveyor's instrument
    top = 124; return [*[Tu((math.cos(a)*32,math.sin(a)*32,0),(math.cos(a)*5,math.sin(a)*5,top),2.0,1.6,'oakz',10) for a in [k*2*PI/3+PI/2 for k in range(3)]], *[Tu((math.cos(a)*32,math.sin(a)*32,0),(math.cos(a)*29.6,math.sin(a)*29.6,11),.9,2.3,'goldd',10) for a in [k*2*PI/3+PI/2 for k in range(3)]], Cy(9,3,(0,0,top+1),'goldd',b=.6), Cy(6,5,(0,0,top+5),'ebony',b=.6), *[B((2.6,5,17),(s*7.4,0,top+15),'khakip',.8) for s in (-1,1)], B((17,6,3),(0,0,top+8),'khakip',.8), Cy(5.4,19,(0,-1,top+19),'khakip','Y',.8), Cy(6.4,5,(0,-12,top+19),'goldd','Y',.6), Cy(5.4,.6,(0,-14.6,top+19),'water_','Y',.1), Cy(3.2,8,(0,12,top+19),'ebony','Y',.8), Cy(6,1.6,(9.6,0,top+19),'goldd','X',.4), Tu((0,0,top-4),(0,0,52),.3,.3,'sackc',5), L([(0,0),(2.6,7),(2.2,9),(0,9.4)],'goldp',16,loc=(0,0,43))]
@prop('campChair')
def _(): R = [*[Tu((x*27,-21,0),(x*27,24,52),1.8,1.8,'oakz',10) for x in (-1,1)], *[Tu((x*24,24,0),(x*24,-20,46),1.8,1.8,'oakz',10) for x in (-1,1)], *[Tu((x*27,17,44),(x*26,30,92),1.8,1.7,'oakz',10) for x in (-1,1)], *[B((5,46,2.4),(x*29,-1,62),'oak',.8) for x in (-1,1)], *[Tu((x*29,-19,44),(x*29,-19,62),1.5,1.5,'oakz',8) for x in (-1,1)], *[Tu((-26,y,z),(26,y,z),1.4,1.4,'oak',8) for y, z in ((-20,45),(22,49))]]; return R+[Sw([(0,-21,47),(0,-10,43.6),(0,4,43),(0,16,45.6),(0,23,51)],50,1.2,'canvasw',(1,0,0),14,4), Sw([(0,24,68),(0,27.6,80),(0,30,91)],52,1.2,'canvasw',(1,0,0),14,4), luv(B((50,.6,5),(0,25.4,79),'redp',.2,(-.24,0,0)),'flat')]
@prop('parasolSand')
def _():
    n = 8; R = [Cy(17,7,(0,0,3.5),'limep',b=1.5), Tu((0,0,5),(0,0,205),2.2,1.8,'walnutz',14), Ba(4,(0,0,214),'goldd',(1,1,1.2),14)]; vs, fs, mi = [(0,0,212*U)], [], []
    for r, z in ((36,205),(72,190),(100,172)): [vs.append((math.cos(a+PI/n)*r*(1 if k%2 == 0 else .965)*U,math.sin(a+PI/n)*r*(1 if k%2 == 0 else .965)*U,(z-(0 if k%2 == 0 else 1.6))*U)) for k, a in enumerate([k*PI/n for k in range(2*n)])]
    N = 2*n; fs = [(0,1+k,1+(k+1)%N) for k in range(N)]+[(1+q*N+k,1+(q+1)*N+k,1+(q+1)*N+(k+1)%N,1+q*N+(k+1)%N) for q in range(2) for k in range(N)]; b = len(vs); vs += [(x*.995,y*.995,z-1.1*U) for x, y, z in vs]; fs += [tuple(i+b for i in f[::-1]) for f in fs]+[(1+2*N+k,1+2*N+k+b,1+2*N+(k+1)%N+b,1+2*N+(k+1)%N) for k in range(N)]; o = mesh('pa',vs,fs,'canvasw'); o.data.materials.append(M['papri']); [setattr(p,'material_index',int((math.atan2(p.center.y,p.center.x)-PI/n)//(2*PI/n))%2) for p in o.data.polygons]; return R+[o, *[Tu((0,0,168),(math.cos(a+PI/n)*66,math.sin(a+PI/n)*66,190),1.0,.8,'walnut',7) for a in [k*2*PI/n for k in range(n)]], Cy(4,6,(0,0,168),'goldd',b=.8)]
for a in 'crateWood suitcase gascan stepladder lantern tyre toolbox'.split():
    if a in OP: P[a] = OP[a]
