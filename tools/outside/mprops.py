# Every prop of the Wowmart map: packets from the shelves (a third larger than life, like the ones in the building), things from the other maps, and the store's own. Same rules as oprops.py.
import dprops; from dprops import *; from mpacks import PACK; OD = dprops.OP; P = {}; Q = 1.35; LD = HERE+'/labels/'
def prop(n):
    def f(fn): P[n] = fn; return fn
    return f
def mart_materials():
    desert_materials()
    for n in ['m_'+q for q in GOODS]+['m_'+q for q in 'logo menu1 register selfscreen ice propane tv5 mags cartonW ps1 ps4 tee0 tee1 tee3 pump greet'.split()]: label2(n, .42)
    for n, p in PACK.items():
        if n in GOODS: flat('mb_'+n, p['bg'][-1], .42, 0., .03); flat('ma_'+n, p['bg'][0], .42, 0., .03)
    for n, c, r in (('mblue','#0b5fd0',.4),('mnavy','#0a2f78',.45),('myel','#ffc21a',.4),('mred','#d8281c',.38),('mwhite','#f6f7f9',.35),('mgrey','#a8aeb8',.45),('mdark','#24272f',.45),('mblack','#111216',.4),('mscreen','#0c1a30',.12),('mskin','#e8d8c4',.6),('mfoam','#ff8a1c',.6),('mlime','#8ad04a',.45),('tshell','#2f8f46',.5),('trim_','#e8c860',.55),('tbody','#9ad04c',.55),('teye','#0c0d10',.08),('twhite','#ffffff',.15),('tcheek','#ff9ab0',.7),('fuzz','#b8763a',.95),('fuzzl','#e8bc84',.95),('felt1','#3aa85a',.95),('felt2','#f0d878',.95),('mpink','#ff5aa8',.45),('mpurp','#7a3ad0',.45),('maqua','#38b8e8',.12),('mglass','#bfe6f5',.06),('sofa_','#4a6a90',.95),('sofad','#3a5474',.95),('grav_','#d8a860',.9),('roast','#b8621c',.4),('mteal','#1fa89a',.45),('por','#f8fafc',.12),('mwood','#b9824a',.6)): flat(n, c, r, 0., .05)
def Sc(o, k=Q): # larger or smaller than modelled
    o = join('s', [q for q in (o if isinstance(o, list) else [o]) if q]); apply(o, True); o.data.transform(Matrix.Scale(k,4)); return [o]
def lcyl(o): # the picture once on the front half, once on the back half
    me = o.data; uv = me.uv_layers.get('L') or me.uv_layers.new(name='L'); zs = [v.co.z for v in me.vertices]; z0, z1 = min(zs), max(zs)
    for p in me.polygons:
        b = 0 if p.center.y < 0 else 1
        for i in p.loop_indices: c = me.vertices[me.loops[i].vertex_index].co; a = math.atan2(c.x,-c.y) if not b else math.atan2(-c.x,c.y); uv.data[i].uv = (min(.999,max(.001,a/PI+.5)), (c.z-z0)/(z1-z0))
    return o
# ── packets
GOODS = 'starhoops cocomoons berrybop dinocrunch honeybzz rocketos beans tomsoup corn macbox sauce rice ramen potatochip bbqchip popcorn cookies peanutbutter ketchup mustard coffee cola orangeade colapack energy water oj paper towels tissues detergent dishsoap allclean shampoo diapers dogfood catfood turtlefood blocks doll robot dino puzzle waterblast gamebox headphones batteries drill paint motoroil pizza nuggets icecream milk eggs bread toaster airfryer tentbox charcoal'.split()
def good(n):
    p = PACK[n]; w, h, d = p['w']*Q, p['h']*Q, p['d']*Q; k = p['k']; l = 'L_o_m_'+n; a, b = 'ma_'+n, 'mb_'+n; r = w/2
    if k == 'b':
        o = B((w,d,h),(0,0,h/2),l,.35,seg=2); o.data.materials.append(M[b])
        for q in o.data.polygons:
            if abs(q.normal.y) < .7: q.material_index = 1
        return [luv(o,'flat')]
    if k == 'g': return bag(l,w,d,h,b)
    if k == 'c': return [lcyl(L([(r,.02*h),(r,.98*h)],l,40)), L([(0,.3),(r-.5,.3),(r-.3,0),(r+.15,.1),(r+.15,.03*h),(r,.035*h)],'tin',40), L([(r,.965*h),(r+.15,.97*h),(r+.15,h),(r-.35,h),(r-.5,h-.5),(0,h-.5)],'tin',40)]
    if k == 'u': return [lcyl(L([(r*.86,0),(r*.98,.84*h)],l,40)), L([(0,.2),(r*.86,0),(r*.86,.1)],b,40), L([(r*.98,.82*h),(r*1.05,.83*h),(r*1.05,.97*h),(r*.98,h),(0,h)],a,40)]
    if k == 't':
        e = d/w; R = [lcyl(L([(r,.045*h),(r,.70*h)],l,40)), L([(0,.1),(r*.9,0),(r,.05*h)],b,40), S([(r,.70*h),(r*.94,.75*h),(r*.6,.83*h),(r*.40,.88*h),(r*.38,.9*h)],b,40), L([(r*.44,.88*h),(r*.44,.99*h),(r*.36,h),(0,h)],'mwhite' if len(n)%2 else 'mred',28)]
        if e < .95: [warp(o, lambda x,y,z: (x,y*e,z)) for o in R]
        return R
    # jug
    o = B((w,d,h*.76),(0,0,h*.38),l,2.2,seg=3); o.data.materials.append(M[b])
    for q in o.data.polygons:
        if abs(q.normal.y) < .7: q.material_index = 1
    return [luv(o,'flat'), loft([(Vector((x,0,z))*U,(u*U,v*U),(1,0,0),(0,1,0)) for x, z, u, v in ((0,h*.735,w*.47,d*.46),(-w*.04,h*.80,w*.40,d*.40),(-w*.10,h*.86,w*.26,d*.30),(-w*.12,h*.90,w*.17,w*.17))],b,28,3,2.4), Cy(w*.20,h*.09,(-w*.12,0,h*.955),a if n != 'milk' else 'mblue','Z',.4), Wire([(-w*.02,0,h*.90),(w*.22,0,h*.93),(w*.42,0,h*.86),(w*.44,0,h*.74)],w*.075,b,10,5)]
for n_ in GOODS: P[n_] = (lambda n: lambda: good(n))(n_)
for n_ in 'bananas pineapple melon pumpkin loaf baguette croissant cupcake cheeseWheel donutPink duck cactus kettle teapot eggplant broccoli blender plates'.split():
    if n_ in KP: P[n_] = (lambda f: lambda: Sc(f()))(KP[n_])
OWN = 'trolley bicycle grill mower wheelbarrow football basketball beachball cone tyre tyres drum parcel parcelBig parcelOpen crateApples crateOranges pallet cooler tent gardenchair deckchair parasolBlue parasol gnome flamingo potDaisy potPink potViolet topiary bushpot washer arcade machine armchair stepladder toolbox kickscooter skateboard boombox suitcase tricycle floorlamp plant trashbag trashcan bin wheelie milkcrate bucket soilbag lantern pigeon wateringCan sunflowers extinguisher barrier bench haybale barstool cafeChair stool crateWood radio bookpile menuboard birdhouse spinner hydrant'.split()
for n_ in OWN:
    f_ = OD.get(n_) or (n_ in KP and (lambda f: lambda: Sc(f()))(KP[n_])) or None
    if f_: P[n_] = f_
    else: print('no', n_)
# ── the turtle
def turtle_(s, shell='tshell', rim='trim_', body='tbody', groove=True, eye=1.):
    f = Field((-4.0,-.2,-3.4),(6.0,5.4,3.4),.10); f.put(ell((-.1,2.3,0),(2.95,2.25,2.55)),0); f.put(ell((-.1,1.55,0),(3.25,.42,2.85)),.12); f.put(ell((-.1,1.15,0),(2.7,.7,2.3)),.12); [f.put(cap((a*1.9,1.1,e*1.8),(a*2.35+.1,.5,e*2.35),.74,.66),.18) for a in (-1,1) for e in (-1,1)]; f.put(cap((2.4,1.7,0),(3.6,2.9,0),.72,.70),.2); f.put(ell((4.15,3.45,0),(1.28,1.15,1.18)),.25); f.put(ell((4.95,3.0,0),(.62,.5,.85)),.2); f.put(cap((-2.9,1.15,0),(-3.6,.85,0),.32,.10),.15)
    c = [(-.1+1.5*math.cos(a)*q,1.42*math.sin(a)*q) for q, n in ((0,1),(1,6),(1.72,11)) for a in [k*2*PI/n for k in range(n)]]
    def pl(x, y, z): d = np.sort(np.stack([np.hypot(x-a, z-b) for a, b in c]),0); return np.where((y > 1.95)&(x < 2.6)&(np.abs(z) < 3), np.clip(.20-(d[1]-d[0]),0,.20)*.75-np.clip(.62-d[0],0,.62)*.24, 0)
    if groove: f.add(pl,.4)
    dark = lambda x,y,z: (y > 1.95)&(x < 2.7)&((lambda d: d[1]-d[0] < .20)(np.sort(np.stack([np.hypot(x-a, z-b) for a, b in c]),0)))
    R = [fld(f,body,.22,s,[(shell,lambda x,y,z: (((x+.1)/2.98)**2+((y-2.3)/2.28)**2+(z/2.58)**2 < 1.16)&(y > 1.9)&(x < 2.75)),(('mlime' if groove else rim),dark),(rim,lambda x,y,z: (y > 1.12)&(y <= 1.92)&(np.hypot((x+.1)/3.25,z/2.85) > .86)&(x < 3.0))])]
    q = lambda x, y, z: (-z*s, -x*s, y*s)
    for e in (-1,1): R += [Ba(.50*s*eye,q(4.72,3.78,e*.66),'twhite',(.9,.75,1.05),22), Ba(.33*s*eye,q(5.02,3.80,e*.64),'teye',(.9,.6,1.05),18), Ba(.11*s*eye,q(5.24,3.98,e*.54),'twhite',(1,.6,1),10), Ba(.20*s,q(4.9,3.02,e*1.02),'tcheek',(.6,.8,.7),12)]
    return R+[Wire([q(5.35,2.94,-.52),q(5.52,2.78,-.26),q(5.57,2.74,0),q(5.52,2.78,.26),q(5.35,2.94,.52)],.045*s,'tshell',6,5)]
P['turtle'] = lambda: turtle_(12.); P['turtleSmall'] = lambda: turtle_(6.5); P['plushTurtle'] = lambda: turtle_(8.,'felt1','felt2','felt2',False,.8)+[B((3,.4,5),(16,8,26),'mwhite',.1)]
def plush(k, a, b, bow): # a sitting bear
    z = lambda *q: tuple(c*k for c in q); return [dimple(o, .5, 5.) for o in (Ba(30*k,z(0,4,30),a,(1,.86,1.02),34), Ba(23*k,z(0,-3,82),a,(1.06,.95,.96),34), Ba(8.4*k,z(-19,2,102),a,(1,.6,1),18), Ba(8.4*k,z(19,2,102),a,(1,.6,1),18), Ba(12*k,z(-31,-6,46),a,(.8,1.1,1.5),20), Ba(12*k,z(31,-6,46),a,(.8,1.1,1.5),20), Ba(13*k,z(-20,-30,14),a,(1,1.5,.98),22), Ba(13*k,z(20,-30,14),a,(1,1.5,.98),22))]+[Ba(21*k,z(0,-10,30),b,(1,.8,1.05),26), Ba(9.6*k,z(0,-22,76),b,(1.1,.8,.82),20), Ba(3*k,z(0,-30,79),'teye',(1.2,.8,.9),12), *[Ba(2.7*k,z(s*9,-23,87),'teye',(1,.7,1.1),12) for s in (-1,1)], *[Ba(5*k,z(s*19,-2.6,102),b,(1,.5,1),14) for s in (-1,1)], *[Ba(8.6*k,z(s*20,-48,14),b,(1,.3,1),18) for s in (-1,1)], *[Ba(7*k,z(s*8,-22,60),bow,(1.1,.5,.8),14) for s in (-1,1)], Ba(3.4*k,z(0,-25,60),bow,(1,.8,1),10), *[Wire([z(0,-31.2,76),z(s*2.5,-30.6,73),z(s*5,-28.6,73)],.5*k,'teye',5,3) for s in (-1,1)]]
P['teddy'] = lambda: plush(.62,'fuzz','fuzzl','mred'); P['teddyHuge'] = lambda: plush(2.1,'fuzz','fuzzl','mblue')
# ── fittings and machines
def lab(n, w, h, x, y, z, rot=(0,0,0)): return flatlab((w,.35,h),(x,y,z),'L_o_m_'+n,rot)
@prop('shopbasket')
def _():
    R = [B((44,30,1.4),(0,0,1),'mblue',.4), *[turn(B((44+i*2.2,1,3.2),(0,0,0),'mblue',.25),(0,0,0),(0,s*(15+i*.8),4+i*5.4)) for i in range(5) for s in (-1,1)], *[B((1,30+i*1.6,3.2),(s*(22+i*1.1),0,4+i*5.4),'mblue',.25) for i in range(5) for s in (-1,1)], *[Tu((x*1.0,s*15,2),(x*1.1,s*18.4,27),.7,.7,'mblue',5) for x in range(-20,21,8) for s in (-1,1)], *[Tu((s*22,y,2),(s*26.6,y*1.16,27),.7,.7,'mblue',5) for y in (-11,-4,4,11) for s in (-1,1)], *[Wire([(-26,s*2,26),(-25,s*9,36),(0,s*13,41),(25,s*9,36),(26,s*2,26)],1.,'mdark',8,5) for s in (-1,1)]]; return R+[lab('logo',26,5.2,0,-18.6,20)]
@prop('tv')
def _(): return [B((130,5,76),(0,0,46),'mblack',1.2), lab('tv5',124,70,0,-2.6,46.6), *[turn(B((3,34,2),(0,0,0),'mdark',.6),(0,0,s*.2),(s*44,0,1.2)) for s in (-1,1)], *[B((3,4,9),(s*44,0,5),'mdark',.6) for s in (-1,1)], B((60,6,30),(0,4,40),'mdark',1.5)]
@prop('tvbox')
def _(): return [luv(B((150,18,92),(0,0,46),'mnavy',.8),'flat'), lab('tv5',112,63,0,-9.1,52), lab('tv5',112,63,0,9.1,52,(0,0,PI)), lab('logo',40,8,-48,-9.1,10), B((26,.5,9),(54,-9.1,10),'myel',.1), B((40,3,4),(0,0,91),'mblack',1)]
@prop('kiosk')
def _(): return [B((62,52,84),(0,2,42),'mgrey',2), B((58,14,62),(0,16,114),'mnavy',2.4), turn(lab('selfscreen',46,36,0,0,0),(-.16,0,0),(0,7.6,118)), B((50,34,1.6),(0,-6,85),'mblack',.4), B((34,24,.6),(0,-6,86),'mscreen',.1), B((14,8,20),(20,-23,64),'mdark',1.5), B((9,.6,7),(20,-27.2,68),'mlime',.1), Tu((-24,18,145),(-24,18,186),1.4,1.4,'steel',10), Cy(5,15,(-24,18,193),'mlime','Z',1), B((56,48,72),(62,4,36),'steel',2), *[Tu((62+s*20,24,72),(62+s*20,24,118),1.2,1.2,'steel',8) for s in (-1,1)], turn(B((40,.8,46),(0,0,0),'mwhite',.2),(.06,0,0),(62,20,96)), lab('logo',30,6,0,-24.2,20)]
@prop('till')
def _(): return [B((40,42,12),(0,0,6),'mdark',1.5), B((32,8,8),(0,10,15),'mdark',1.5), turn(lab('register',36,26,0,0,0),(-.3,0,0),(0,3,32)), turn(B((39,2.4,29),(0,0,0),'mblack',.8),(-.3,0,0),(0,5,32)), B((30,14,1.4),(0,-13,13),'mgrey',.3), *[B((3.2,2.6,1),(-10+i*4.4,-17+j*4,14),('mwhite','myel','mlime')[(i+j)%3],.3) for i in range(5) for j in range(3)]]
def dummy(top, legs_, arm=0): # a shop dummy with clothes on
    lo = lambda pts, m, n=24: loft([(Vector((x,y,z))*U,(a*U,b*U),(1,0,0),(0,1,0)) for x, y, z, a, b in pts], m, n, 4); R = [L([(0,0),(17,0),(17,1),(2,2)],'steel',36), Tu((4,8,1),(4,6,44),1.2,1.2,'steel',10)]
    for s in (-1,1): R += [lo([(s*9,2,88,9.6,10),(s*9.6,1,62,7.6,8.2),(s*9.6,0,46,6.2,6.6),(s*10,1,20,5.4,5.8),(s*10,1,8,5,5.4)],legs_), Ba(5.4,(s*10,-3,3.6),'mblack',(1,1.9,.72),14)]
    R += [lo([(0,2,86,17.4,11.6),(0,1.6,96,17,11.2),(0,.6,110,14.6,10),(0,0,126,17.6,11.2),(0,.6,138,19,10),(0,1,145,12,7.4),(0,1,149,6,5.8)],top,30), lo([(0,1,146,5,5),(0,.4,154,4.6,4.8),(0,0,160,5,5.2)],'mskin'), Ba(10.4,(0,-.6,170),'mskin',(.86,1.02,1.18),26)]
    for s in (-1,1): e = (s*31,-4,108) if not (arm and s > 0) else (s*34,-8,122); h_ = (s*30,-14,86) if not (arm and s > 0) else (s*24,-14,96); R += [lo([(s*17,.6,140,6,6),(s*(22),0,132,6.2,6.2),(s*26,-1,120,6,6)],top,16), Tu((s*25,-1,122),e,3.6,3.2,'mskin',12), Tu(e,h_,3.2,2.4,'mskin',12), Ba(4,(h_[0],h_[1]-1,h_[2]-4),'mskin',(.8,.9,1.4),12)]
    return R+[lab('tee1' if top == 'mblue' else 'tee3' if top == 'mblack' else 'tee0',17,20,0,-10.9,122,(.05,0,0))]
P['mannequin'] = lambda: dummy('mblue','mdark'); P['mannequinCool'] = lambda: dummy('mblack','mred',1)
@prop('clothesrack')
def _():
    R = [*[Tu((s*56,0,2),(s*56,0,142),1.6,1.6,'steel',10) for s in (-1,1)], Tu((-56,0,142),(56,0,142),1.6,1.6,'steel',10), *[Tu((s*56,-26,5),(s*56,26,5),1.6,1.6,'steel',8) for s in (-1,1)], *[Cy(4,2.6,(s*56,y,4),'rub','X',.5) for s in (-1,1) for y in (-26,26)]]; C_ = ('mred','mblue','mwhite','myel','mteal','mpink','mdark','mpurp')
    for i in range(15): x = -49+i*7; m = C_[(i*3)%8]; pts = [(-22,0),(22,0),(20,46),(30,28),(35,33),(22,57),(8,62),(0,58),(-8,62),(-22,57),(-35,33),(-30,28),(-20,46)]; R += [turn(warp(prof([(a*U,b*U) for a, b in pts],3.2*U,m,.3*U,res=1),lambda x,y,z: (y,x,z)),(0,0,(i%3-1)*.07),(x,0,72+(i%2)*2)), Wire([(x,-18,130),(x,0,136),(x,18,130)],.6,'mdark',5,3), Wire([(x,0,136),(x,0,142),(x,-1.5,145)],.4,'steel',5,2)]
    return R
@prop('gumball')
def _(): random.seed(3); return [L([(0,0),(20,0),(20,3),(6,6),(5,42),(12,46)],'mred',32), B((26,24,30),(0,0,60),'mred',2), Cy(6,2,(0,-12.6,62),'steel','Y',.4), B((9,2,2),(0,-14.4,62),'steel',.4), B((8,3,8),(0,-12.4,50),'steel',.6), Ba(21,(0,0,94),'mglass',(1,1,1),30), *[Ba(3.6,(math.cos(i*2.4)*r_,math.sin(i*2.4)*r_,z),('mred','myel','mblue','mlime','mpink','mwhite','mfoam')[i%7],(1,1,1),10) for i in range(80) for z in [78+i*.38] for r_ in [math.sqrt(max(0,20.9**2-(z-94)**2))*(.985 if i%3 else .6)]], L([(12,112),(13,112),(13,115),(8,120),(0,121)],'mred',30)]
@prop('claw')
def _(): return [B((92,84,82),(0,0,41),'mpurp',2.5), B((96,88,20),(0,0,200),'mpurp',2.5), *[B((5,5,110),(x*43,y*39,136),'myel',.8) for x in (-1,1) for y in (-1,1)], B((88,2,108),(0,39,136),'mpink',.2), B((84,76,2),(0,0,83),'mpink',.2), *[Ba(9+i%3*2,(-30+(i%5)*15,-24+(i//5)*16+(i%2)*4,91+(i%3)*4),('felt1','fuzz','mpink','myel','maqua','mwhite','mred')[i%7],(1,1,.9),12) for i in range(20)], Tu((8,0,190),(8,0,152),1,1,'steel',8), Ba(6,(8,0,150),'steel',(1,1,.7),14), *[Wire([(8,0,149),(8+12*math.cos(a),12*math.sin(a),143),(8+7*math.cos(a),7*math.sin(a),130)],1,'steel',6,4) for a in (0,2.09,4.19)], B((60,16,10),(0,-48,76),'mdark',2), Tu((-14,-50,80),(-14,-52,94),1.2,1.2,'steel',8), Ba(4,(-14,-52,96),'mred',n=14), Cy(4,2.4,(12,-49,82),'mred','Z',.6), B((34,2,26),(18,-42.4,34),'mblack',1), flatlab((84,.4,18),(0,-44.2,200),'L_o_m_greet'), lab('ps4',26,34,-26,-42.4,38)]
@prop('icebox')
def _(): return [B((150,76,190),(0,0,97),'mwhite',2.4), *[B((68,3,150),(s*36,-39,108),'maqua',1) for s in (-1,1)], *[lab('ice',62,44,s*36,-41,140) for s in (-1,1)], *[B((3,5,34),(s*7,-43,96),'steel',1) for s in (-1,1)], B((144,3,20),(0,-37.6,18),'mdark',.6), B((150,78,14),(0,0,196),'mblue',1.5)]
@prop('propane')
def _():
    R = [B((120,64,4),(0,0,4),'mdark',.6), B((120,64,3),(0,0,82),'mdark',.6), B((120,64,3),(0,0,162),'mdark',.6), lab('propane',112,26,0,-33,176), B((120,3,30),(0,-31,176),'mdark',.5), *[B((4,4,176),(x*58,y*30,90),'mdark',.6) for x in (-1,1) for y in (-1,1)], *[Tu((x,-32,6),(x,-32,162),.7,.7,'mgrey',5) for x in range(-54,56,9)]]
    return R+[q for z in (6,84) for x in (-38,0,38) for q in (S([(0,z),(14,z+1),(17,z+8),(17,z+38),(13,z+47),(4,z+51),(0,z+51)],'mwhite',26,loc=(x,0,0)), L([(9,z+50),(10,z+50),(10,z+60),(9,z+60)],'mwhite',22,loc=(x,0,0)), Cy(3,4,(x,0,z+54),'brass'))]
@prop('fishtank')
def _(): random.seed(2); return [B((92,42,5),(0,0,2.5),'mblack',.6), B((90,40,48),(0,0,29),'maqua',.4), B((92,42,5),(0,0,55),'mblack',.6), B((84,34,8),(0,0,61),'mblack',2), B((90.4,40.4,7),(0,0,8.4),'grav_',.3)]+[q for i in range(6) for x, z, s in [(-34+i*13.5,22+(i*17)%24,1 if i%2 else -1)] for q in (Ba(4.6,(x,-20.2,z),('mfoam','myel','mred','mwhite','mpink')[i%5],(1.2,.25,.8),14), Ba(3,(x-s*6.6,-20.2,z),('mfoam','myel','mred','mwhite','mpink')[i%5],(.8,.2,1.1),10), Ba(.8,(x+s*3,-21.4,z+.8),'teye',(1,.6,1),8))]+[Wire([(x,-20.2,10),(x+2,-20.2,20),(x-2,-20.2,30),(x+1,-20.2,38)],1.2,'mlime',6,5) for x in (-40,-10,18,40)]
@prop('kayak')
def _(): return [loft([(Vector((0,y,14+abs(y/150)**3*12))*U,(w*U,h*U),(1,0,0),(0,0,1)) for y, w, h in ((-150,1.5,3),(-138,8,7),(-100,21,11.5),(-40,30,14),(20,32,14.4),(80,26,12.4),(130,11,8),(150,1.5,3))],'mfoam',30,5), Ba(20,(0,6,25),'mblack',(1,1.9,.32),26), B((30,8,22),(0,34,34),'mdark',3), *[Wire([(s*18,-110,27),(s*22,-70,29.4),(s*20,-40,30)],.8,'mblack',5,3) for s in (-1,1)], Tu((26,-80,32),(26,90,32),1.5,1.5,'mblack',8), *[Ba(9,(26,y,32),'myel',(.9,1.9,.2),14) for y in (-92,102)]]
@prop('treadmill')
def _(): return [B((74,160,16),(0,10,12),'mdark',3), B((52,150,2),(0,8,20.6),'mblack',.4), *[B((9,156,4),(s*31,10,21),'mgrey',1) for s in (-1,1)], *[Tu((s*33,-54,16),(s*33,-68,122),3.4,3,'mgrey',12) for s in (-1,1)], B((76,14,26),(0,-68,130),'mdark',3), turn(B((40,1,18),(0,0,0),'mscreen',.4),(.35,0,PI),(0,-60,134)), *[Tu((s*33,-66,116),(s*33,-26,110),2.4,2.4,'mblack',10) for s in (-1,1)], Ba(3,(0,-60,122),'mred',n=12)]
@prop('vacuum')
def _(): return [B((34,26,10),(0,-8,6),'mred',3), *[Cy(6,3,(s*15,8,6),'mdark','X',.6) for s in (-1,1)], turn(join('v',[S([(0,8),(12,8),(13.4,14),(13.4,52),(11,62),(0,64)],'mred',32), L([(13.7,20),(13.9,20),(13.9,46),(13.7,46)],'mglass',32), Tu((0,4,60),(0,6,112),1.8,1.8,'mgrey',12), Wire([(0,6,110),(0,3,122),(0,12,128),(0,18,120),(0,8,108)],1.8,'mdark',10,5), Wire([(10,4,54),(17,8,70),(14,8,30),(16,2,12)],2,'mdark',10,6)]),(-.24,0,0),(0,4,2))]
@prop('officechair')
def _(): return [*[Tu((0,0,9),(math.cos(a)*30,math.sin(a)*30,6),2.4,1.8,'mdark',10) for a in [i*PI/2.5 for i in range(5)]], *[Ba(3.4,(math.cos(a)*30,math.sin(a)*30,3.4),'rub',(1,1,1),12) for a in [i*PI/2.5 for i in range(5)]], Tu((0,0,8),(0,0,42),2.8,2.8,'steel',14), B((50,48,9),(0,0,47),'mblack',4,seg=5), turn(B((46,8,62),(0,0,0),'mblack',4,seg=5),(-.12,0,0),(0,26,88)), B((5,4,30),(0,30,56),'mdark',1), *[Wire([(s*24,10,46),(s*30,8,54),(s*30,4,66)],1.8,'mdark',8,4) for s in (-1,1)], *[B((7,28,3.4),(s*30,0,67),'mdark',1.4) for s in (-1,1)]]
@prop('sofa')
def _(): return [B((200,86,22),(0,0,24),'sofad',4,seg=4), B((200,24,62),(0,36,52),'sofa_',7,seg=5), *[B((24,88,52),(s*96,-1,36),'sofa_',7,seg=5) for s in (-1,1)], *[B((83,64,18),(s*42.5,-10,43),'sofa_',5,seg=5) for s in (-1,1)], *[turn(B((44,15,42),(0,0,0),m,6,seg=5),(-.25,0,s*.2),(s*58,14,68)) for s, m in ((-1,'myel'),(1,'mteal'))], *[Tu((s*88,y,0),(s*88,y,14),3,3.6,'mwood',10) for s in (-1,1) for y in (-34,34)]]
@prop('wetfloor')
def _(): return [turn(join('w',[B((30,1.6,62),(0,0,31),'myel',1), Ba(4,(0,-1,46),'mblack',(1,.2,1),14), Wire([(0,-1,42),(3,-1,34),(-4,-1,26)],1.8,'mblack',6,3), Wire([(3,-1,34),(12,-1,28)],1.6,'mblack',6,2), Wire([(0,-1,40),(-10,-1,42)],1.4,'mblack',6,2), B((24,.6,4),(0,-1,12),'mblack',.2)]),(s*.2 if s < 0 else -.2,0,0 if s < 0 else 0),(0,s*13,0)) for s in (-1,)]+[turn(B((30,1.6,62),(0,0,31),'myel',1),(.2,0,0),(0,13,0)), Tu((-13,0,60),(13,0,60),1.2,1.2,'myel',8)]
@prop('scrubber')
def _(): return [B((64,116,56),(0,8,40),'mblue',9,seg=5), B((66,60,30),(0,34,76),'mblue',8,seg=5), Cy(34,10,(0,-46,8),'mdark','Z',2), *[Cy(13,7,(s*28,40,13),'rub','X',1.5) for s in (-1,1)], *[Cy(6,7.4,(s*28,40,13),'mgrey','X',.8) for s in (-1,1)], B((92,8,8),(0,72,8),'mdark',2), B((44,40,10),(0,34,94),'mblack',4,seg=4), B((44,9,34),(0,56,112),'mblack',4,seg=4), Tu((0,-28,66),(0,-14,96),2.4,2.4,'mdark',10), turn(To(15,1.8,(0,0,0),'mblack'),(-.5,0,0),(0,-12,97)), lab('logo',46,9.2,0,-50.4,48), *[Cy(5,2,(s*20,-50,60),'mwhite','Y',.6) for s in (-1,1)]]
@prop('palletjack')
def _(): return [*[B((16,116,7),(s*19,18,9),'mred',1.6) for s in (-1,1)], B((56,14,34),(0,-42,24),'mred',2), Cy(9,16,(0,-46,9),'rub','X',1.4), *[Cy(4,9,(s*19,66,4),'rub','X',.8) for s in (-1,1)], Tu((0,-46,38),(0,-66,112),2.6,2.2,'mdark',12), Wire([(0,-66,112),(-14,-69,122),(-12,-71,134),(12,-71,134),(14,-69,122),(0,-66,112)],1.9,'mdark',10,5)]
@prop('rocketride')
def _(): return [B((96,64,24),(0,0,12),'mblue',4,seg=4), lab('greet',60,18,0,-32.4,13), Tu((0,0,20),(0,0,46),7,6,'steel',20), turn(join('r',[S([(0,-70),(14,-66),(21,-40),(22,0),(18,34),(9,58),(0,68)],'mwhite',36), S([(17.5,36),(12.6,52),(6,62),(0,69)],'mred',36), L([(0,-76),(12,-76),(9,-64)],'mdark',28), *[turn(prof([(0,0),(26*U,-22*U),(26*U,2*U),(0,30*U)],3*U,'mred',.6*U),(0,0,a),(math.cos(a)*18,math.sin(a)*18,-52)) for a in (0,PI/2,PI,PI*1.5)], Cy(8,3,(0,-21.5,14),'mblue','Y',.8), To(9,1.6,(0,0,0),'myel') if False else Cy(10,2.4,(0,-21.0,14),'myel','Y',.6)]),(0,PI/2-.3,0),(0,0,66)), B((34,26,8),(-4,0,84),'mred',4,seg=4), B((8,26,24),(-24,0,92),'mred',4,seg=4), To(9,1.4,(22,0,98),'mblack',axis='X'), B((22,18,34),(42,-34,42),'mgrey',2), B((10,1,3),(42,-43.4,50),'mblack',.2)]
@prop('chickenbox')
def _(): return [S([(0,0),(17,0),(20,2),(21,5),(0,5)],'mblack',36), dimple(Ba(13,(0,0,11),'roast',(1.05,1.3,.72),28),.5,3.), *[Ba(5.4,(s*10,-9,12),'roast',(.8,1.5,.8),16) for s in (-1,1)], *[Tu((s*8,-14,14),(s*5,-20,17),1.8,1.1,'mskin',9) for s in (-1,1)], *[Ba(4,(s*13,4,11),'roast',(.6,1.4,.8),12) for s in (-1,1)], S([(20.4,5),(20,14),(14,21),(0,23)],'mglass',36) if False else L([(20.4,4.6),(21.4,4.6),(21.4,6),(20.4,6)],'mblack',36)]
@prop('plunger')
def _(): return [S([(9,0),(9.6,1),(8.6,6),(4,10),(2,12.4),(0,12.6)],'mred',30), L([(0,.4),(8.8,.2)],'mdark',30), Tu((0,0,11),(0,0,62),1.3,1.2,'mwood',12)]
@prop('toilet')
def _(): f = lambda pts, m: loft([(Vector((0,y,z))*U,(a*U,b*U),(1,0,0),(0,1,0)) for y, z, a, b in pts],m,32,4); return [f([(6,0,11,17),(5,14,11,16),(0,28,16,21),(-2,37,19,24),(-2,40,19.4,24.6)],'por'), B((40,18,36),(0,24,57),'por',2.6,seg=4), B((43,20,4),(0,24,77),'por',1.4), f([(-2,40.2,20,25),(-2,43,20,25)],'mwhite'), turn(f([(0,0,19,24),(0,2.4,18.6,23.6)],'mwhite'),(1.42,0,0),(0,13,66)), Cy(1.8,3,(-14,14.4,66),'steel','Y',.4)]
@prop('bigcan')
def _(): return [lcyl(L([(44,10),(46,14),(46,150),(42,160)],'L_o_m_cola',56)), L([(0,3),(36,3),(38,0),(42,2),(44.4,10)],'tin',56), L([(42.4,159),(40,166),(38,166),(36,163),(0,163)],'tin',56), B((14,30,1.4),(0,-8,164),'steel',.5)]
@prop('ballcage')
def _(): R = [*[Tu((x*40,y*40,0),(x*40,y*40,130),1.2,1.2,'mblue',8) for x in (-1,1) for y in (-1,1)], *[q for z in (12,42,72,102,130) for q in (Tu((-40,-40,z),(40,-40,z),.9,.9,'mblue',6),Tu((-40,40,z),(40,40,z),.9,.9,'mblue',6),Tu((-40,-40,z),(-40,40,z),.9,.9,'mblue',6),Tu((40,-40,z),(40,40,z),.9,.9,'mblue',6))], B((80,80,2),(0,0,12),'mblue',.4)]; return R+[Ba(15.5,(-22+(i%3)*22+(i//9%2)*3,-22+(i//3%3)*22,29+(i//9)*27),('mred','myel','mlime','mpink','mfoam','mblue','mpurp')[(i*5)%7],(1,1,1),16) for i in range(27)]+[lab('greet',56,16,0,-41,120)]
@prop('magrack')
def _(): return [B((80,26,4),(0,0,2),'mdark',.6), turn(B((80,2,130),(0,0,65),'mdark',.5),(-.12,0,0),(0,4,2)), *[turn(lab('mags',76,25,0,0,14),(-.12,0,0),(0,-7+i*3.8,8+i*32)) for i in range(4)], *[B((80,8,3),(0,-7+i*3.8,7+i*32),'mdark',.5) for i in range(4)]]
@prop('balloons')
def _(): R = [B((12,12,14),(0,0,7),'mred',1)]; return R+[q for i, (x, y, z) in enumerate(((0,0,168),(-24,6,146),(24,-4,150),(-10,-20,128),(14,18,126),(-34,-8,112),(34,8,116))) for q in (S([(0,-19),(1.6,-18.6),(9,-11),(14.6,0),(14.4,8),(9.6,15),(0,18)],('mred','myel','mblue','mlime','mpink','mfoam','mpurp')[i],26,loc=(x,y,z)), Wire([(0,0,14),(x*.4,y*.4,z*.5),(x,y,z-19)],.35,'mwhite',5,4))]
@prop('mopbucket')
def _(): return [B((36,56,30),(0,0,24),'myel',4,seg=4), B((30,24,26),(0,14,48),'myel',2.4), B((24,18,4),(0,14,61),'mdark',.6), *[Ba(4,(x*15,y*24,4),'rub',(1,1,1),12) for x in (-1,1) for y in (-1,1)], Tu((0,-10,30),(-6,-2,150),1.4,1.4,'mwood',10), *[Wire([(0,-10,44),(math.cos(a)*6,-10+math.sin(a)*6,38),(math.cos(a)*8,-10+math.sin(a)*8,28)],1.4,'mwhite',6,4) for a in [i*PI/5 for i in range(10)]]]
@prop('hamster')
def _(): return [B((60,36,8),(0,0,4),'mblue',2), *[Tu((x,y*17,8),(x,y*17,38),.35,.35,'steel',5) for x in range(-28,29,4) for y in (-1,1)], *[Tu((x*29,y,8),(x*29,y,38),.35,.35,'steel',5) for y in range(-15,17,4) for x in (-1,1)], B((60,36,3),(0,0,39),'mblue',1.2), B((56,32,3),(0,0,8.6),'grav_',.5), To(11,.9,(14,0,22),'mred',axis='Y'), To(11,.9,(14,6,22),'mred',axis='Y'), Ba(6,(-12,-4,14),'fuzz',(1.3,1,.95),18), *[Ba(1.7,(-19,-4+s*3.4,19),'fuzzl',n=8) for s in (-1,1)], *[Ba(.8,(-19.4,-4+s*2.6,15.4),'teye',n=8) for s in (-1,1)], B((16,14,12),(-16,8,15),'mpink',2)]
@prop('cartonstack')
def _(): R = OD['pallet'](); R = R if isinstance(R, list) else [R]; return R+[q for z in range(3) for x in (-1,1) for y in (-1,1) for q in (luv(B((54,44,38),(x*28,y*23,34+z*39),'card',.6),'flat'), flatlab((50,.3,35),(x*28,-45.2 if y < 0 else 45.2,34+z*39),'L_o_m_cartonW',(0,0,0 if y < 0 else PI))) ]
@prop('cattree')
def _(): return [B((66,56,6),(0,0,3),'sofad',2), *[L([(5.4,6),(5.4,h)],'rugtan' if 'rugtan' in M else 'mwood',22,loc=(x,y,0)) for x, y, h in ((-20,-12,64),(18,12,118),(-16,16,150))], B((52,42,5),(-10,-2,66),'sofa_',2), B((40,34,34),(14,8,86) if False else (12,6,86),'sofa_',4,seg=4), Cy(10,2,(12,-11.4,86),'mblack','Y',.5), B((44,36,5),(10,8,120),'sofa_',2), S([(0,150),(16,150),(19,158),(17,159),(13,154),(0,153)],'sofa_',30,loc=(-16,16,0)), Wire([(-28,-18,62),(-28,-19,48)],.3,'mwhite',5,2), Ba(3.4,(-28,-19,46),'mred',n=12)]
@prop('minifridge')
def _(): return [B((52,52,88),(0,0,46),'mred',5,seg=5), B((50,3,58),(0,-27,34),'mred',2), B((50,3,22),(0,-27,76),'mred',2), *[B((3,5,12),(20,-31,z),'steel',1) for z in (52,74)], lab('logo',26,5.2,-6,-28.8,82)]
