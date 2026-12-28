# Every prop of the zoo: the animals (zanimals.py, zbirds.py), what keepers and visitors leave lying about, and things from the other maps.
import os, zkit, mprops; from mprops import *; from zkit import *; import zanimals, zbirds; from zanimals import A; OD = dprops.OP; DD = dprops.P; MD = mprops.P; P = {}
def materials_():
    paints(); mart_materials() if 'mblue' not in M else None; zanimals.coats(); zbirds.coats2(); [label2('z_'+n) for n in 'live crate2 ice pop dog sou cutout info feed scope grain map'.split()]
    for n, c, r in (('goldz','#e8b23c',.28),('stoneZ','#a8a294',.9),('corP','#f06a8a',.7),('corO','#f08a3a',.7),('corV','#9a5ad0',.7),('corY','#f2c838',.7),('kelp','#4a8a3a',.6),('anem','#e88ad0',.5),('shellz','#f4e0cc',.35),('meat','#b8322e',.45),('fatz','#f4dcc8',.5),('ice_','#bfe6f8',.12),('snowz','#f6fafd',.9),('bagel','#d89a4a',.6),('sausage','#a8442c',.35),('pinkz','#ff9ac0',.45),('mintz','#8ae0c0',.45),('vani','#fff0c8',.5),('redz','#d8281c',.35),('orngz','#f08a1c',.45)): flat(n, c, r, 0., .05)
    M['goldz'].node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.
def prop(n):
    def f(fn): P[n] = fn; return fn
    return f
def lb(n, w, h, x, y, z, rot=(0,0,0)): return flatlab((w,.35,h),(x,y,z),'L_o_z_'+n,rot)
def one(L): o = join('q', [q for q in L if q]); apply(o, True); return o
def mv(L, d=(0,0,0), k=1., rz=0., rx=0.): o = one(L); o.data.transform(Matrix.Translation([q*U for q in d])@Matrix.Rotation(rz,4,'Z')@Matrix.Rotation(rx,4,'X')@Matrix.Scale(k,4)); return [o]
def paint_(L, m): # the same animal in another material
    o = one(L); o.data.materials.clear(); o.data.materials.append(M[m]); o.data.polygons.foreach_set('material_index', [0]*len(o.data.polygons)); return [o]
def wheel(r, x, y, w=4, m='walnut', hub='brass'): return [To(r,1.6,(x,y,r+1.6),m,'X',36,8), *[Tu((x,y,r+1.6),(x,y+math.cos(a)*r,r+1.6+math.sin(a)*r),.9,.8,m,7) for a in [i*PI/4 for i in range(8)]], Cy(3.4,w+2,(x,y,r+1.6),hub,'X',.6)]
def striped(r, z, h, a, b, n=12, y=0): # a cart's parasol
    R_ = []; 
    for i in range(n): a0, a1 = i*2*PI/n, (i+1)*2*PI/n; me = bpy.data.meshes.new('u'); p = lambda q, t, d=0: ((math.cos(q)*r*t)*U, (y+math.sin(q)*r*t)*U, (z+h*(1-t**1.7)+d)*U); T_ = (0.02,.35,.7,1.); v = [p(a_,t,d) for d in (0,-.7) for t in T_ for a_ in (a0,a1)]+[p((a0+a1)/2,1.0,-9),p(a0,1.,-6),p(a1,1.,-6)]; f = [(2*j,2*j+1,2*j+3,2*j+2)[::-1] for j in range(3)]+[tuple(8+q for q in (2*j,2*j+1,2*j+3,2*j+2)) for j in range(3)]+[(6,7,18,16,17),(17,16,18,7,6)]; me.from_pydata(v,[],f); me.materials.append(M[(a,b)[i%2]]); me.update(); o = bpy.data.objects.new('u',me); C().collection.objects.link(o); R_.append(o)
    return R_+[Ba(3,(0,y,z+h+2),'brass',n=14), Tu((0,y,0),(0,y,z+h),1.7,1.7,'brass',14)]
# ── animals, thinned a little: a hundred of them share one sheet and one file
TH = float(os.environ.get('ZTHIN', .6)); _mk = Beast.make
def _make(s, h, mat, masks=(), n=5000, *a, **k): return _mk(s, h, mat, masks, max(1500, int(n*TH)), *a, **k)
Beast.make = _make
for n_, f_ in A.items(): P[n_] = f_
# ── carts and stalls
def cart(lab, a, b, body): return [B((112,62,54),(0,0,58),body,2.5), lb(lab,84,46,0,-31.4,58), B((120,70,5),(0,0,87),'mwhite',1.4), *wheel(24,-58,14,4,'mred' if body != 'mred' else 'myel'), *wheel(24,58,14,4,'mred' if body != 'mred' else 'myel'), *[Tu((x*44,-22,32),(x*44,-24,0),2,1.6,'steel',10) for x in (-1,1)], *[Tu((x*40,30,80),(x*40,62,86),1.6,1.6,'steel',10) for x in (-1,1)], Tu((-46,62,86),(46,62,86),2.2,2.2,'rub',12), *striped(88,176,26,a,b,14,8)]
def cone_(x, y, z, m, k=1., m2=None): return [Tu((x,y,z),(x,y,z+11*k),.5*k,3.4*k,'bagel',14), Ba(3.9*k,(x,y,z+13*k),m,(1,1,.95),16)]+([Ba(3.4*k,(x+.3,y,z+18*k),m2,(1,1,.95),16)] if m2 else [])
P['iceCart'] = lambda: cart('ice','pinkz','mwhite','pinkz')+[L([(r_-1,89),(r_,89),(r_,97),(r_-1,97)],'steel',26,loc=(x,-6,0)) for x, r_ in ((-38,11),(-13,11),(12,11))]+[Ba(9.4,(x,-6,94),m,(1,1,.7),18) for x, m in ((-38,'pinkz'),(-13,'mintz'),(12,'vani'))]+cone_(40,-14,89,'pinkz',1.5,'vani')+cone_(48,6,89,'mintz',1.5)
def kernels(cx, cy, z, w, d, n, seed=2, h=8): R_ = random.Random(seed); return [Ba(R_.uniform(2.2,3.4),(cx+R_.uniform(-w,w),cy+R_.uniform(-d,d),z+R_.uniform(0,h)),('vani','mwhite','myel')[i%3],(1,1,.85),7) for i in range(n)]
P['popCart'] = lambda: cart('pop','mred','mwhite','mred')+[*[B((2.4,2.4,52),(x*36,-2+y*22,115),'brass',.5) for x in (-1,1) for y in (-1,1)], B((78,50,4),(0,-2,142),'mred',1.2), *kernels(0,-2,92,30,16,90,3,14), Cy(12,12,(0,-2,130),'steel'), Wire([(-12,-2,132),(-20,-2,140),(20,-2,140),(12,-2,132)],.9,'steel')]
P['dogCart'] = lambda: cart('dog','orngz','mwhite','orngz')+[B((60,36,5),(-20,-4,92),'steel',1), *[Tu((-44+i*9,-14,96),(-44+i*9,8,96),2.3,2.3,'sausage',10) for i in range(6)], *[S([(0,-9),(2.8,-8),(3.6,-3),(3.6,3),(2.8,8),(0,9)],'bagel',14,loc=(28+i*9,-8,93),axis='Y') for i in range(3)], *[L([(0,89),(3.4,89),(3.4,102),(1.2,106),(.6,111),(0,111)],m,18,loc=(x,14,0)) for x, m in ((26,'mred'),(36,'myel'))]]
P['souvenirCart'] = lambda: cart('sou','mteal','vani','mteal')+mv(MD['teddy'](),(-36,-4,89),.62)+mv(elephant_toy('sofa_'),(6,-2,89),.62)+mv(OD['beachball'](),(38,-4,89),.62)
def elephant_toy(m='mpurp'): return [Ba(15,(0,6,18),m,(1,1.25,1),22), Ba(12,(0,-16,30),m,(1,1,1),22), *[Tu((x*8,y,14),(x*9,y,0),5.4,5.8,m,14) for x in (-1,1) for y in (-6,18)], Wire([(0,-26,30),(0,-35,24),(0,-37,14),(0,-44,12)],3.2,m,10,5), *[Ba(9.5,(x*15,-14,33),m,(.9,.24,1.1),18) for x in (-1,1)], *[Ba(6.5,(x*15.4,-15.8,33),'mpink',(.9,.2,1.1),14) for x in (-1,1)], *[Ba(1.6,(x*5,-26.6,34),'teye',n=10) for x in (-1,1)], Wire([(0,24,22),(0,29,16),(1,30,10)],.9,m), Ba(2,(1,30,9),'mdark',n=8)]
def toy(body, belly, ear, h=1., snout='mwhite', kind='bear'):
    R_ = [Ba(14,(0,0,16),body,(1,.92,1.1),22), Ba(10.5,(0,-5.4,15),belly,(.95,.8,1),18), Ba(12.5,(0,-2,40),body,(1.05,.95,.95),22), *[Ba(5.2,(x*9,-13,5),body,(1,1.5,1),14) for x in (-1,1)], *[Ba(4.6,(x*14,-5,22),body,(1,1,1.7),14) for x in (-1,1)], *[Ba(1.7,(x*5,-13.4,43),'teye',n=10) for x in (-1,1)]]
    if kind == 'peng': return R_+[trn(L([(0,-6),(3.4,-1),(0,0)][::1],'orngz',14),(-PI/2,0,0),(0,-13,38)), Ba(8.5,(0,-7.5,38),'mwhite',(1.1,.7,.9),18)]
    if kind == 'gir': return R_[:2]+[Tu((0,2,24),(0,0,62),6.4,5.2,body,16), Ba(9,(0,-4,68),body,(1,1.25,.95),20), Ba(6,(0,-13,65),snout,(1,.9,.8),16), *R_[3:7], *[Ba(1.6,(x*5.4,-10.6,72),'teye',n=10) for x in (-1,1)], *[Tu((x*3.4,1,74),(x*4,1,84),1.1,1,'mwood',8) for x in (-1,1)], *[Ba(2,(x*4,1,85),'walnut',n=8) for x in (-1,1)], *[Ba(4,(x*11,2,72),body,(1,.3,.6),10) for x in (-1,1)], *[Ba(2.6,(math.cos(a)*(5.4+.0*i),1+math.sin(a)*5.6,28+i*3.2),'walnut',(1,1,1),8) for i, a in enumerate((0,2.2,4.4,1.1,3.3,5.5,.4,2.7,4.9,1.6))]]
    return R_+[Ba(5.6,(0,-12.6,37),snout,(1,.8,.75),14), Ba(1.7,(0,-17.2,38.6),'teye',(1.2,.8,.8),8), *[Ba(4.4,(x*10,0,50),ear,(1,.5,1),12) for x in (-1,1)]]+([To(12.6,4.6,(0,1,40),'mwood','Y',22,8), To(9.5,4.2,(0,4,48),'mwood','Y',18,8)] if kind == 'lion' else [])
P['plushElephant'] = lambda: elephant_toy('sofa_'); P['plushPenguin'] = lambda: toy('mnavy','mwhite','mnavy',kind='peng'); P['plushGiraffe'] = lambda: toy('myel','vani','myel',1.,'vani','gir'); P['plushLion'] = lambda: toy('orngz','vani','orngz',1.,'vani','lion'); P['plushPanda'] = lambda: toy('mwhite','mwhite','mblack')+[Ba(4,(x*5,-12.0,43),'mblack',(1,.35,1.1),12) for x in (-1,1)]+[Ba(1.4,(x*5,-14.2,43),'mwhite',n=8) for x in (-1,1)]; P['plushTiger'] = lambda: toy('orngz','mwhite','orngz')+[To(13.2-abs(z-16)*.18,.9,(0,0,z),'mblack',n=26,k=6,sc=(1,.92,1)) for z in (12,18,24)]
@prop('plushPile')
def _(): return [q for i, (f, x, y, z, k, rz) in enumerate(((elephant_toy,0,8,0,.9,.4),(P['plushPanda'],-24,-6,0,.8,-.5),(P['plushLion'],24,-4,0,.8,.6),(P['plushPenguin'],-6,-22,0,.62,.1),(P['plushTiger'],6,4,30,.62,-.3))) for q in mv(f(),(x,y,z),k,rz)]
# ── for visitors
@prop('viewer')
def _(): return [L([(0,0),(20,0),(20,3),(8,8),(6,14),(5,92),(9,96),(0,96)],'mblue',30), B((26,40,30),(0,0,113),'steel',7,seg=5), *[trn(L([(0,0),(7.4,0),(8.6,6),(8.6,16),(7,16),(7,12),(0,12)],'mdark',24),(PI/2,0,0),(x,-18,116)) for x in (-6.8,6.8)], *[Cy(6.4,.8,(x,-30.6,116),'mglass','Y',.2) for x in (-6.8,6.8)], *[Cy(5,8,(x,22,116),'mdark','Y',.6) for x in (-6.8,6.8)], lb('scope',17,17,0,-6.6,60), B((8,3,5),(0,-20.4,100),'brass',.6)]
def post2(w, h, top): return [B((7,7,top),(s*(w/2-4),2.4,top/2),'oakz',1) for s in (-1,1)]
P['infoSign'] = lambda: post2(92,0,112)+[B((96,4,66),(0,0,98),'oak',1.6,(-.32,0,0)), lb('info',88,58,0,-2.4,98,(-.32,0,0))]
P['feedSign'] = lambda: [Tu((0,1.4,0),(0,1.4,128),2.2,2.2,'steel',14), B((62,2,47),(0,0,122),'mred',.6), lb('feed',58,43,0,-1.2,122), L([(0,0),(13,0),(13,2),(4,5),(0,5)],'concd',24)]
P['mapBoard'] = lambda: post2(128,0,170)+[B((132,6,100),(0,0,122),'oak',1.6), lb('map',120,90,0,-3.3,122), trn(prof([(-74*U,0),(74*U,0),(0,26*U)],22*U,'mred',.8*U),(0,0,PI/2) if False else (0,0,0),(0,0,-400)) if False else trn(B((140,34,3),(0,0,0),'mred',1),(.32,0,0),(0,-14,178)), trn(B((140,34,3),(0,0,0),'mred',1),(-.32,0,0),(0,16,178))]
P['cutout'] = lambda: [B((104,3.4,138),(0,0,71),'mwhite',1), lb('cutout',100,133,0,-1.9,71), *[B((5,44,5),(s*40,16,2.5),'oak',.8) for s in (-1,1)], *[Tu((s*40,2,96),(s*40,36,4),1.8,1.8,'oak',8) for s in (-1,1)]]
def crate_(l, w=92, d=70, h=70, eyes=True): return [B((w,d,h),(0,0,h/2),'walnut',1), *[B((w+4,3,10.6),(0,s*(d/2+1),z),'crate',.6) for s in (-1,1) for z in [6+i*(h-12)/4 for i in range(5) if i != 3 or s > 0]], *[B((3,d+4,10.6),(s*(w/2+1),0,z),'crate',.6) for s in (-1,1) for z in [6+i*(h-12)/4 for i in range(5)]], *[B((9,4,h),(sx*(w/2-3),sy*(d/2+3),h/2),'crate',.8) for sx in (-1,1) for sy in (-1,1)], *[B((w+6,12.6,4),(0,y,h+2),'crate',.7) for y in np.linspace(-d/2+5,d/2-5,5)], lb(l,46,32,0,-d/2-3.1,h*.40)]+([Ba(3.4,(x,-d/2-.2,h*.76),'myel',(1,.5,1),12) for x in (-10,10)]+[Ba(1.7,(x,-d/2-1.6,h*.76),'mblack',(1,.5,1.3),10) for x in (-10,10)] if eyes else [])
P['liveCrate'] = lambda: crate_('live'); P['liveCrateTall'] = lambda: crate_('live',70,70,118); P['crateSmall'] = lambda: crate_('crate2',54,48,42,False)
@prop('hippoBin')
def _(): return [S([(0,0),(23,0),(27,14),(28,34),(25,56),(0,60)],'mpurp',34), Ba(24,(0,-2,68),'mpurp',(1.08,1.12,.72),26), Ba(17,(0,-19,63),'mpurp',(1.35,.85,.78),24), Ba(14,(0,-27,59),'mdark',(1.3,.62,.46),20), *[Ba(2.4,(x*7,-33,72),'mdark',(1,.6,1),10) for x in (-1,1)], *[Ba(5.6,(x*11,-14,86),'mpurp',n=14) for x in (-1,1)], *[Ba(4.4,(x*11,-17,87),'mwhite',n=14) for x in (-1,1)], *[Ba(2.3,(x*11,-20.6,87.4),'teye',n=10) for x in (-1,1)], *[Ba(4.6,(x*19,2,84),'mpink',(.6,.6,1),12) for x in (-1,1)], *[B((4.4,4,6),(x*6,-34,56),'mwhite',1.2) for x in (-1,1)], *[Ba(8,(x*14,-16,4),'mpurp',(1,1.3,.8),14) for x in (-1,1)]]
@prop('frogBin')
def _(): return [S([(0,0),(23,0),(27,14),(28,34),(26,54),(0,58)],'mlime',34), Ba(26,(0,0,64),'mlime',(1.08,1.02,.6),28), Ba(19,(0,-13,60),'mdark',(1.22,.82,.40),22), *[Ba(9,(x*15,-6,80),'mlime',n=18) for x in (-1,1)], *[Ba(7,(x*15,-11,81.4),'mwhite',n=16) for x in (-1,1)], *[Ba(3.6,(x*15,-16.8,82),'teye',n=12) for x in (-1,1)], Ba(19,(0,-10,28),'vani',(1,.96,1.2),22), *[Ba(4.4,(x*18+d*6,-24,3),'mfoam',(1,1.4,.7),10) for x in (-1,1) for d in (-1,0,1)]]
@prop('stroller')
def _(): return [*[q for x in (-22,22) for y, r in ((-30,9),(24,12)) for q in (To(r,2.2,(x,y,r+2.2),'rub','X',28,8), Cy(r*.55,2.4,(x,y,r+2.2),'steel','X',.4))], *[Wire([(x*20,-30,12),(x*20,-6,44),(x*20,40,98)],1.3,'steel') for x in (-1,1)], *[Tu((x*20,24,14),(x*20,-14,54),1.2,1.2,'steel',10) for x in (-1,1)], Tu((-20,40,98),(20,40,98),2.2,2.2,'rub',12), B((36,40,6),(0,2,42),'mteal',2.5), B((36,8,42),(0,24,62),'mteal',3,(-.35,0,0)), *[B((3,40,14),(x*18,2,50),'mteal',1.4) for x in (-1,1)], trn(luv(L([(24,0),(25,0),(18,16),(0,24),(0,23),(17,15)],'myel',26),'cyl'),(.6,0,0),(0,18,74)), B((36,28,16),(0,8,24),'mnavy',2)]
@prop('carouselHorse')
def _(): L_ = mv(zanimals.A['pony'](),(0,0,34),.78); return L_+[L([(0,0),(34,0),(36,3),(36,7),(30,10),(0,10)],'mred',40), Rg_(36.4,5,'brass'), Tu((0,-6,8),(0,-6,196),2.2,2.2,'brass',16), *[To(2.6,.5,(0,-6,20+i*8),'mwhite',n=16,k=6) for i in range(22)], Ba(4,(0,-6,199),'brass',n=16), B((30,34,7),(0,2,128),'mblue',3,seg=5), B((33,38,3),(0,2,122),'mred',1.4), B((22,7,14),(0,17,133),'mblue',2.6), *[Wire([(x*16,-2,122),(x*19,-3,100),(x*19,-3,92)],.8,'brass') for x in (-1,1)], *[Ba(3,(x*7,-46+i*7,142-i*2),('mred','myel','mlime')[i%3],n=10) for x in (-1,1) for i in range(4)]]
def Rg_(r, z, m): return To(r,1.1,(0,0,z),m,n=44,k=8)
def statue(f, m, r, ry, h, k=1.): return [B((r*2,ry*2,h*.75),(0,0,h*.375),'stoneZ',2.4), B((r*2-8,ry*2-8,h*.25+1),(0,0,h*.87),'stoneZ',1.6), B((r*.9,1.4,h*.34),(0,-ry-.3,h*.40),'goldz',.6)]+mv(paint_(f(),m),(0,0,h-.5),k)
P['statueElephant'] = lambda: statue(A['elephantBaby'],'goldz',30,62,34,.80); P['statueLion'] = lambda: statue(A['lionRest'],'stoneZ',40,92,30,.74); P['statueGorilla'] = lambda: statue(A['gorilla'],'goldz',42,50,30,.62); P['statueBear'] = lambda: statue(A['bearUp'],'stoneZ',42,42,26,.62)
# ── for keepers
P['fishBucket'] = lambda: OD['bucket']()+[q for i in range(7) for q in mv(zanimals.fishlet(0,0,0,.85),(math.cos(i*2.4)*5.4,math.sin(i*2.4)*5.4,31+i%3*2),1.,i*.9,PI/2-.5*(i%2))]
P['meatBowl'] = lambda: [L([(0,0),(19,0),(22,12),(23,12),(23,13.4),(20.6,13),(18,2.4),(0,2.4)],'steel',40), *[q for x, y, a in ((-6,-2,.3),(7,4,1.7),(1,-8,2.6)) for q in (trn(warp(Ba(9,(0,0,0),'meat',(1.25,.8,.62),20),lambda x,y,z: (x+.004*math.sin(y*30),y,z)),(0,0,a),(x,y,14)), trn(Ba(3.4,(0,0,0),'fatz',(1.2,1.,1.2),12),(0,0,a),(x+math.cos(a)*9,y+math.sin(a)*9,14)), Tu((x+math.cos(a)*9,y+math.sin(a)*9,14),(x+math.cos(a)*18,y+math.sin(a)*18,16),1.4,1.6,'mwhite',9))]]
P['steak'] = lambda: [trn(S([(0,-3.2),(20,-3),(25,-.6),(25,.8),(20,3),(0,3.2)],'meat',30),(0,0,0),(0,0,3.4)), To(24.4,2.4,(0,0,3.4),'fatz',n=36,k=10,sc=(1,1,1)), L([(0,6.4),(5,6.4),(5,7.4),(0,7.4)],'mwhite',18,loc=(8,4,0)), L([(0,6.6),(3,6.6),(3,7.8),(0,7.8)],'meat',14,loc=(8,4,0))]
P['bananaBunch'] = lambda: [Wire([(math.cos(a)*3,math.sin(a)*3,34),(math.cos(a)*(11+i%2*3),math.sin(a)*(11+i%2*3),24-i//7*7),(math.cos(a)*(12+i%2*3),math.sin(a)*(12+i%2*3),12-i//7*5),(math.cos(a)*6,math.sin(a)*6,3)],[1.2,3.1,3.3,.8] if False else 2.9,'myel',9,5) for i in range(14) for a in [i*2*PI/7+(i//7)*.45]]+[Tu((0,0,16),(1,0,46),2.6,1.8,'mwood',10)]
P['saltLick'] = lambda: [L([(0,0),(17,0),(17,3),(4,5),(4,40),(12,43),(0,43)],'oak',26), B((17,17,20),(0,0,53),'fatz',4.4,seg=5), Ba(7,(-5,-6,61),'mpink',(1,1,.5),14)]
P['grainSack'] = lambda: [warp(B((44,26,58),(0,0,29),'canvasw',9,seg=6), lambda x,y,z: (x*(1+.10*math.sin(z/U*.09)),y*(1+.18*math.sin(z/U*.055)),z)), lb('grain',34,14,0,-13.6-1.6,30), Tu((0,0,56),(0,0,66),5,8,'canvasw',16), To(5.4,1,(0,0,58),'mred',n=20,k=6)]
P['trough'] = lambda: [B((40,106,4),(0,0,18),'oak',.6), *[trn(B((4,106,28),(0,0,0),'oak',.8),(0,x*.32,0),(x*24.4,0,29)) for x in (-1,1)], *[B((58,5,28),(0,y,24),'oakz',1) for y in (-52,52)], *[B((6,6,20),(x*20,y,8),'oakz',.8) for x in (-1,1) for y in (-46,46)], warp(Ba(22,(0,0,32),'straw',(1.1,2.2,.30),24), lambda x,y,z: (x,y,z+.02*math.sin(y*22)))]
P['churn'] = lambda: [L([(0,0),(17,0),(18,1.4),(18,42),(16,50),(10,56),(9.6,64),(12,66),(12,69),(0,69)],'steel',38), *[Wire([(x*10,0,60),(x*18,0,58),(x*18,0,48)],1.2,'steel') for x in (-1,1)], *[To(18.1,.7,(0,0,z),'steel',n=38,k=6) for z in (8,38)]]
P['tyreSwing'] = lambda: [*[Tu((x*58,y*34,0),(x*44,0,196),4,3.4,'bark',12) for x in (-1,1) for y in (-1,1)], Tu((-58,0,192),(58,0,192),4.2,4.2,'bark',12), *[Wire([(x*3,0,190),(x*6,0,130),(x*4,0,84)],.9,'straw') for x in (-1,1)], To(22,8.4,(0,0,56),'rub','Y',34,14)]
P['nestEggs'] = lambda: [*[Wire([(math.cos(a)*(22+3*math.sin(i*2.1)),math.sin(a)*(22+3*math.sin(i*2.1)),4+i%5*2.4),(math.cos(a+.45)*(25+2*math.cos(i)),math.sin(a+.45)*(25+2*math.cos(i)),6+(i*3)%5*2.2),(math.cos(a+.95)*(21+3*math.sin(i)),math.sin(a+.95)*(21+3*math.sin(i)),4+(i*2)%5*2.6)],.75,('straw','oak')[i%2],5,3) for i in range(52) for a in [i*2.4]], L([(0,1),(20,1),(24,5),(18,4),(0,3)],'straw',26), *[S([(0,0),(5,1.4),(7.4,7),(6,13.4),(2.6,17.4),(0,18.2)],'shellz',22,loc=(x,y,3)) for x, y in ((-7,-3),(7,-4),(0,7))]]
P['net'] = lambda: [Tu((0,30,0),(0,-10,150),1.6,1.6,'oak',10), To(17,1,(0,-17,164),'steel','Y',26,6), *[Wire([(math.cos(a)*17,-17,164+math.sin(a)*17),(math.cos(a)*11,-2,160+math.sin(a)*11),(0,16,152)],.35,'mwhite',4,4) for a in [i*PI/7 for i in range(14)]], *[To(r,.3,(0,y,z),'mwhite','Y',20,4) for r, y, z in ((14,-9,162),(10,-1,159.6),(5,8,156))], L([(0,0),(14,0),(14,3),(3,6),(0,6)],'concd',22,loc=(0,30,0))]
P['iceBlock'] = lambda: [B((52,40,38),(0,0,19),'ice_',6,seg=4), *[q for q in mv(zanimals.fishlet(0,0,0,1.5),(0,-8,20),1.)], B((26,18,3),(8,4,38.6),'snowz',1.4)]
P['snowman'] = lambda: [Ba(28,(0,0,24),'snowz',(1,1,.92),30), Ba(20,(0,0,62),'snowz',(1,1,.92),26), Ba(14.5,(0,0,90),'snowz',(1,1,.95),24), trn(L([(0,0),(2.4,0),(0,15)],'orngz',12),(PI/2,0,0),(0,-13.4,90)), *[Ba(1.9,(x*5,-12.8,95),'mblack',n=8) for x in (-1,1)], *[Ba(1.8,(0,-19.4+abs(z-62)*.12,z),'mblack',n=8) for z in (54,62,70)], *[Wire([(x*18,0,66),(x*34,-3,76),(x*46,-4,86)],1.2,'bark') for x in (-1,1)], L([(0,102),(19,102),(19,104),(12,104),(12,122),(0,122)],'mblack',30), L([(12.1,105),(12.3,105),(12.3,109),(12.1,109)],'mred',30), To(14.6,3,(0,0,78),'mred',n=30,k=10)]
P['lifebuoy'] = lambda: [To(30,7.4,(0,0,38),'mwhite','Y',44,14), *[To(30.0,7.7,(0,0,38),'mred','Y',44,14) if False else trn(L([(7.5,-6),(7.9,-6),(7.9,6),(7.5,6)],'mred',16),(0,0,0),(0,0,0)) for _ in ()], *[trn(L([(0,-7),(7.9,-6.6),(7.9,6.6),(0,7)],'mred',18),(0,-a,0) if False else (0,PI/2-a+PI/2,0),(math.cos(a)*30,0,38+math.sin(a)*30)) for a in (PI/4,3*PI/4,5*PI/4,7*PI/4)], B((26,14,6),(0,2,3),'oak',1)]
# ── under water
def coral(m, seed, n=7, h=40, r0=4.4): 
    R_ = random.Random(seed); b = Beast(); b.e((0,.4,0),(1.7,.7,1.7),.3)
    def grow(p, d, r, L_, k):
        q = p+d*L_; b.c(tuple(p),tuple(q),r,r*.84,.18)
        if k: [grow(q, (lambda v: v/np.linalg.norm(v))(d+np.array((R_.uniform(-.9,.9),R_.uniform(-.05,.6),R_.uniform(-.9,.9)))), r*.80, L_*R_.uniform(.70,.95), k-1) for _ in range(2 if k > 1 else R_.choice((1,2)))]
        else: b.e(tuple(q),(r*.95,)*3,.05)
    [grow(np.array((math.cos(a)*.5,.6,math.sin(a)*.5)), (lambda v: v/np.linalg.norm(v))(np.array((math.cos(a)*.7,1.,math.sin(a)*.7))), .46, 1.35, 3) for a in [i*2*PI/4+R_.random() for i in range(4)]]; o = b.make(.12,m,(),4200); return o
P['coralPink'] = lambda: coral('corP',3); P['coralOrange'] = lambda: coral('corO',8); P['coralViolet'] = lambda: coral('corV',21)
@prop('brainCoral')
def _(): b = Beast(); b.e((0,1.3,0),(2.7,2.0,2.6)); return b.make(.10,'corY',(),4600,[lambda x,y,z: np.abs(np.sin(x*3.1+fbm(x*.8,y*.8,z*.8,4,2)*9)*np.cos(z*3.1+fbm(z*.8,x*.8,y*.8,7,2)*9))*.26-.1])
@prop('tubeSponge')
def _(): return [q for i, (x, y, h, r) in enumerate(((0,0,64,9),(-15,6,46,8),(14,8,52,7.4),(6,-14,34,7),(-10,-12,28,6.4))) for q in [trn(L([(0,0),(r*.7,0),(r,h*.5),(r*1.12,h),(r*.82,h+1),(r*.7,h*.8),(0,h*.8)],('corV','corO')[i%2],22),((y/90),(x/70),0),(x,y,0))]]
@prop('anemone')
def _(): R_ = random.Random(6); return [L([(0,0),(17,0),(15,6),(16,14),(20,18),(0,19)],'corO',30)]+[Wire([(math.cos(a)*r,math.sin(a)*r,16),(math.cos(a)*r*1.35,math.sin(a)*r*1.35,30-r*.3),(math.cos(a+.3)*r*1.6,math.sin(a+.3)*r*1.6,42-r*.8)],1.5,'anem',6,3) for i in range(46) for r in [4+15*math.sqrt((i+.5)/46)] for a in [i*2.4]]+[Ba(2.3,(math.cos(a+.3)*r*1.6,math.sin(a+.3)*r*1.6,42-r*.8),'corP',n=7) for i in range(46) for r in [4+15*math.sqrt((i+.5)/46)] for a in [i*2.4]]
@prop('clam')
def _():
    def half(s): return warp(Ba(34,(0,0,0),'shellz',(1.3,.95,.5),44), lambda x,y,z: (x*(1+.05*math.cos(math.atan2(y,x)*11)),y*(1+.08*math.cos(math.atan2(y,x)*11)),z*(1+.14*math.cos(math.atan2(y,x)*11)) if z*s > 0 else z*.12))
    a, b = half(-1), half(1); return [trn(a,(0,0,0),(0,0,18)), trn(b,(-.75,0,0),(0,14,40)), trn(Ba(26,(0,0,0),'corV',(1.4,.9,.28),26),(0,0,0),(0,-2,22)), Ba(7,(0,-9,31),'mwhite',n=20)]
@prop('kelpTall')
def _(): R_ = random.Random(4); return [L([(0,0),(14,0),(9,5),(0,7)],'stoneZ',18)]+[Sw([(x+6*math.sin(z*.05+i),y+5*math.cos(z*.045+i),z) for z in range(2,150+i*8,22)],[7]*len(range(2,150+i*8,22)),.8,'kelp',(math.cos(i),math.sin(i),0),4,3) for i, (x, y) in enumerate(((0,0),(-7,4),(6,5),(2,-7),(-5,-5)))]
@prop('diverHelmet')
def _(): return [L([(0,0),(25,0),(27,3),(22,10),(16,14),(0,14)],'copperz' if 'copperz' in M else 'brass',40), Ba(22,(0,0,34),'brass',(1,1,1),36), *[trn(L([(0,0),(9.4,0),(9.4,4),(7.4,4),(7.4,2),(0,2)],'brass',26),(PI/2 if s == 0 else 0, s*PI/2 if s else 0,0),((s*20,0,36) if s else (0,-20,36))) for s in (0,-1,1)], *[Ba(7.4,((s*21,0,36) if s else (0,-21,36)),'mglass',(.35 if s else 1,1 if s else .35,1),18) for s in (0,-1,1)], *[Ba(1.4,(math.cos(a)*24,math.sin(a)*24,5),'steel',n=8) for a in [i*PI/6 for i in range(12)]], Tu((0,14,52),(0,24,60),4,4,'brass',14)]
@prop('bambooPot')
def _(): R_ = random.Random(3); return pot('teal',17,28)+[q for i in range(9) for x, y, h in [(R_.uniform(-9,9),R_.uniform(-9,9),R_.uniform(110,176))] for q in [Tu((x,y,24),(x*1.3,y*1.3,h),1.7,1.3,'bampoo',9), *[To(1.8,.35,(x*(1+.3*t),y*(1+.3*t),24+(h-24)*t),'leafz',n=10,k=4) for t in (.2,.4,.6,.8)], *[leaf(24,5,(x*1.25,y*1.25,h*(.62+.09*j)),(.5,.15,j*2.2+i),'leafz') for j in range(5)]]]
@prop('sealBall')
def _(): return A['seal']()+mv(OD['beachball'](),(0,-80,74),.62)
@prop('toucanBox')
def _(): return A['toucan']()
del P['toucanBox']
@prop('birdBath2')
def _(): return OD['birdbath']()+mv(A['duckling'](),(0,-4,74),.7)
del P['birdBath2']
# ── from the other maps
for n in 'bench bin trashcan bucket crateApples crateLettuce crateOranges crateWood haybale wheelbarrow shovelbucket parasol parasolBlue cafeTable cafeChair planter planterPink potDaisy potViolet topiary bushpot pumpkin melon suitcase menuboard machine cone barrier boulder log stump mushrooms beachball tyre wateringCan parcelBig picnicbasket cooler kickscooter pigeon sunflowers cake drum cactus stool stepladder toolbox beehive birdhouse tricycle deckchair lantern'.split(): P[n] = OD[n]
for n in 'camel camelRest vulture palmSmall rockSand rockRed saguaro barrel chest pricklyPear'.split(): P[n] = DD[n]
for n in 'balloons gumball claw rocketride teddy teddyHuge plushTurtle shopbasket till wetfloor mopbucket icebox kayak magrack kiosk'.split(): P[n] = MD[n]
