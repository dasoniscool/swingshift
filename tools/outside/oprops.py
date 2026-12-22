# Every prop of the two outdoor maps. Sizes are real centimetres, modelled at .06 a centimetre (so the materials look right) and shrunk to .015 when packed. Origin = middle of the base, front = -Y.
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../kitchen')
import mats; from mats import *
import random
_src = open(HERE+'/../kitchen/kprops.py', encoding='utf8').read(); exec(compile(_src.replace('U = .14; P = {}', 'U = .06; P = {}'), 'kprops', 'exec')); KP = dict(P); P.clear(); HERE = os.path.dirname(os.path.abspath(__file__)) # the kitchen's helpers and props, at this scale
def label2(name, rough=.45):
    def f(t):
        x = t.n('ShaderNodeTexImage'); x.image = bpy.data.images.load(HERE+'/labels/'+name+'.png', check_existing=True); x.extension = 'EXTEND'; u = t.n('ShaderNodeUVMap'); u.uv_map = 'L'; t.link(u.outputs[0], x.inputs[0]); return x.outputs[0]
    return pm('L_o_'+name, f, rough)
def more_materials():
    all_materials()
    for n in 'parcel parcelside news machine menu stop walk post closed arcade soilbag boombox ext gas paint lemonade cooler phone meter oven art'.split(): label2(n)
    for n, c, r in (('conc','#b9b4a8',.9),('concd','#8e8a82',.92),('dirtd','#4a3524',.98),('taxiy','#f5b01a',.3),('coneo','#f0561c',.55),('hydr','#d42a1e',.35),('mailb','#1c4fa8',.35),('gbag','#1b1c22',.32),('wheel','#2f6b3a',.55),('skin','#f0b48c',.6),('beard','#f4f0e8',.8),('gnomeb','#2f6fc0',.6),('gnomer','#d8322a',.6),('flam','#ff7aa0',.45),('flamd','#e8527f',.45),('frog','#5faa3a',.5),('straw','#e2bf62',.95),('canvasr','#d8402f',.9),('canvasw','#f6efdf',.92),('canvasb','#3a86b8',.9),('tent','#e8902a',.85),('tentd','#b8641a',.9),('basket','#e0691c',.7),('foot','#f4f2ec',.5),('pblue','#3f7fd8',.6),('ppink','#ff7fb0',.6),('pwhite','#fdfbf4',.6),('pyel','#ffc81e',.6),('porange','#ff8a1f',.6),('pviol','#9a5ad8',.6),('pred','#e8303a',.6),('core','#e8941a',.8),('pig1','#7d8aa6',.6),('pig2','#46546f',.55),('pig3','#3f8f7a',.35),('fur','#d98a3c',.9),('furw','#f8efe2',.9),('metalg','#4f7a5a',.5),('smoke','#2b2d33',.4),('waterb','#8fd0e8',.12),('glow2','#ffd98a',.4),('redleat','#a8322a',.45),('greenv','#2f7a5a',.7)): flat(n, c, r)
    wood('bark','#4a3322','#6b4c33','#8a6a4a',2,1.2,.9); wood('barkx','#4a3322','#6b4c33','#8a6a4a',0,1.2,.9); pm('rings', lambda t: t.ramp(t.math('PINGPONG', t.math('ADD', t.vor(.0001), t.math('SQRT', t.math('ADD', t.math('POWER', t.axis(0), 2.), t.math('POWER', t.axis(1), 2.)))), .12), [(.1,'#c89a60'),(.9,'#e8c48a')]), .9)
    skin('moss','#4d8a2c','#76b43f',None,3.,.9,(1,1,1)); skin('boxw','#2f6a28','#5a9a3c','#8cc25a',3.,.85,(1,1,1),4.); pm('rust', lambda t: t.mix(t.ramp(t.noise(1.3,6,.7), [(.52,0.),(.66,.85)]), '#2f6fa8', '#8a4a24'), .55); pm('camo', lambda t: t.ramp(t.noise(.9,3), [(.4,'#d8583a'),(.5,'#f0c03a')]), .5)
def trn(o, rot, loc=(0,0,0)): apply(o, True); return turn(o, rot, loc) # keeps where the piece already was
# ── helpers for things that grow
def petals(x, y, z, r, m, core='core', n=9, tilt=.25, turn_=0., lean=(0,0), cz=.22): # one flower head; every petal is a bent double-sided strip
    vs, fs = [], []; R = Matrix.Rotation(lean[0], 4, 'X')@Matrix.Rotation(lean[1], 4, 'Y')
    for k in range(n):
        a = turn_+k*2*PI/n; w = r*2.4/n*1.15; d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y, d.x, 0)); b = len(vs)
        for t, ww, zz in ((.18,.45,0.),(.6,1.,tilt*.7),(.92,.72,tilt*.75),(1.02,.2,tilt*.6)):
            for q in (-1,1): vs.append(R@(d*r*t+s*q*w*ww*.5+Vector((0,0,r*zz))))
        for i in range(3): q = b+i*2; fs.append((q,q+1,q+3,q+2))
    N = len(vs); vs += [v-Vector((0,0,r*.05)) for v in vs]; fs += [tuple(i+N for i in reversed(f)) for f in fs[:]]; vs = [((v.x+x)*U, (v.y+y)*U, (v.z+z)*U) for v in vs]; me = bpy.data.meshes.new('fl'); me.from_pydata(vs, [], fs); me.materials.append(M[m]); me.update(); o = bpy.data.objects.new('fl', me); C().collection.objects.link(o); c = R@Vector((0,0,r*.06)); return [o, Ba(r*.27, (x+c.x, y+c.y, z+c.z), core, (1,1,cz*3), 12)]
def blades(x, y, z, n, l, w, m, seed=1, up=.9, spread=1.): # arching leaves from one spot
    rnd = random.Random(seed); vs, fs = [], []
    for k in range(n):
        a = k*2.399+rnd.random()*.5; L0 = l*rnd.uniform(.7,1.1); e = up*rnd.uniform(.6,1.2); d = Vector((math.cos(a), math.sin(a), 0)); s = Vector((-d.y,d.x,0)); b = len(vs); p = Vector((x,y,z))+d*rnd.uniform(0,.12)*l
        for i in range(5):
            t = i/4; q = p+d*(L0*(t*.55+t*t*.45)*spread*math.cos(e*.8))+Vector((0,0,L0*(math.sin(e)*t*1.25-t*t*.62))); ww = w*math.sin(PI*min(1,t*.85+.12))**.8
            for g in (-1,1): vs.append(q+s*g*ww/2+Vector((0,0,ww*.12)))
        for i in range(4): q = b+i*2; fs.append((q,q+1,q+3,q+2))
    N = len(vs); vs += [v-Vector((0,0,.18)) for v in vs]; fs += [tuple(i+N for i in reversed(f)) for f in fs[:]]; me = bpy.data.meshes.new('bl'); me.from_pydata([v*U for v in vs], [], fs); me.materials.append(M[m]); me.update(); [setattr(p, 'use_smooth', True) for p in me.polygons]; o = bpy.data.objects.new('bl', me); C().collection.objects.link(o); return o
def clump(r, loc, m='boxw', sc=(1,1,1), amp=2.2, f=2.2, n=30): return dimple(Ba(r, loc, m, sc, n), amp, f/U*.06) # leafy ball
def bunch(R, z, h, n, cols, r=5, seed=3, x=0, y=0, leaf_='leafd'): # a head of flowers on stems
    rnd = random.Random(seed); O = [blades(x, y, z, 12, h*.9, r*1.1, 'leaf', seed), blades(x, y, z, 8, h*.6, r*1.3, leaf_, seed+9, .6, 1.2)]
    for i in range(n):
        a = i*2.399; q = R*math.sqrt((i+.4)/n); zz = z+h*rnd.uniform(.8,1.12)*(1.12-.25*q/R); X, Y = x+math.cos(a)*q, y+math.sin(a)*q; le = q/R*.7; O += petals(X, Y, zz, r*rnd.uniform(.85,1.15), cols[i%len(cols)], 'core' if cols[i%len(cols)] != 'pyel' else 'crustc', 9, .25, i, (-math.sin(a)*le, math.cos(a)*le)); O.append(Tu((x+math.cos(a)*q*.25, y+math.sin(a)*q*.25, z), (X, Y, zz), .35, .3, 'leaf', 5))
    return O
def legs(pts, r, m, r2=None, n=12): return [Tu(a, b, r, r2 or r, m, n) for a, b in pts]
def sq(o): return o
def flatlab(s, loc, m, rot=(0,0,0), b=0.): return luv(B(s, loc, m, b, rot), 'flat')
def pot(m='clay', r=12, h=20): return [L([(0,0),(r*.68,0),(r*.72,.4),(r*.93,h*.78),(r*1.06,h*.78),(r*1.08,h),(r*.95,h),(r*.9,h*.86),(0,h*.86)], m, 40), L([(0,h*.86),(r*.5,h*.9),(r*.9,h*.87)], 'soil', 24)]
# ───────── street
@prop('cone')
def _(): return [B((36,36,3),(0,0,1.5),'coneo',1.2), L([(12.5,3),(12.2,4),(3.2,66),(2.8,67),(1.9,67),(2.4,64)], 'coneo', 40), L([(9.9,20.6),(10.1,20.6),(7.9,35.6),(7.7,35.6)], 'white', 40), L([(6.4,44.6),(6.6,44.6),(5.2,54),(5.0,54)], 'white', 40)]
def carton(w, d, h, op=False):
    R = [luv(B((w,d,h),(0,0,h/2),'L_o_parcel',.5),'flat')]
    for p in R[0].data.polygons:
        if abs(p.normal.x) > .7 or abs(p.normal.z) > .7: p.material_index = 1
    R[0].data.materials.append(M['card']); R += [B((w-1,3.2,.25),(0,0,h+.05),'canvasw',.05)]
    R += [flatlab((.3,d*.9,h*.9),(s*(w/2+.05),0,h/2),'card') for s in (-1,1)]
    if op: R += [B((w*.98,d*.46,.5),(0,s*d*.70,h+3.2),'card',.1,(s*-.35,0,0)) for s in (-1,1)]
    return R
P['parcel'] = lambda: carton(58,44,42); P['parcelBig'] = lambda: carton(78,62,66)
@prop('parcelOpen')
def _():
    w, d, h, t = 60, 48, 40, .8; R = [B((w,d,t),(0,0,t/2),'card',.1), flatlab((w,t,h),(0,-d/2,h/2),'L_o_parcel'), B((w,t,h),(0,d/2,h/2),'card',.1), *[B((t,d,h),(s*w/2,0,h/2),'card',.1) for s in (-1,1)], *[B((w*.97,20,t),(0,s*(d/2+8.4),h+4.2),'card',.1,(-s*.5 if s > 0 else .5,0,0)) for s in (-1,1)], *[B((18,d*.97,t),(s*(w/2+8.2),0,h+2),'card',.1,(0,s*.25,0)) for s in (-1,1)]]; random.seed(4); return R+[dimple(Ba(random.uniform(4,6),(-22+(i%6)*9,-15+(i//6)*10,h-9+random.uniform(-2,2)),'pwhite',(1,1,.8),10),.8,3.) for i in range(24)]
@prop('crateWood')
def _():
    s = 62; R = [B((s-6,s-6,s-6),(0,0,s/2),'walnut',.3)]
    for k in range(4):
        a = k*PI/2; ro = Matrix.Rotation(a,3,'Z'); f = lambda sz, lo, m='crate', r=0: trn(B(sz,(0,0,0),m,.5,(0,r,0)), (0,0,a), tuple(ro@Vector(lo)))
        R += [f((s,3,9),(0,-s/2+1.5,z)) for z in (4.5,s-4.5)]+[f((9,3.4,s-18),(x,-s/2+1.5,s/2)) for x in (-s/2+4.5,s/2-4.5)]+[f((s*1.02,2.4,8),(0,-s/2+2.4,s/2),'crate',.72)]
    return R+[B((9.6,s,2.2),(x,0,s-.4),'crate',.4) for x in (-26,-15.6,-5.2,5.2,15.6,26)]
@prop('hydrant')
def _(): return [L([(0,0),(15,0),(15,4),(11,5),(10.5,8),(10.5,48),(13,49),(13,53),(11.5,54),(11,60),(8,67),(4,70),(3,71),(3,75),(0,75)], 'hydr', 44), *[trn(L([(0,0),(6,0),(6,8),(7.4,8.4),(7.4,12),(6,13),(2.4,13.4),(2.2,16),(0,16)], 'hydr', 28),(0,s*PI/2,0),(s*8,0,38)) for s in (-1,1)], trn(L([(0,0),(7.6,0),(7.6,7),(9,7.4),(9,11.5),(7,12.6),(2.6,13),(2.4,15.6),(0,15.6)], 'yellow', 28),(PI/2,0,0),(0,-7.5,34)), *[Cy(1.3,2.4,(math.cos(a)*12.6,math.sin(a)*12.6,4.8),'steelr','Z',.3,n=6) for a in [k*PI/4 for k in range(8)]], *[Cy(1.0,2,(math.cos(a)*11.6,math.sin(a)*11.6,54),'steelr','Z',.3,n=6) for a in [k*PI/4 for k in range(8)]], To(10.8,.7,(0,0,16),'hydr')]
@prop('bin')
def _(): # wooden litter bin
    R = [Cy(19,62,(0,0,36),'iron',b=.5,n=32), L([(20,68),(24,68.4),(24.4,70),(23,72.6),(16,73.4),(14.6,71),(15,68)], 'metalg', 44), L([(0,0),(20,0),(20,4),(17,5.4),(0,5.4)], 'metalg', 40)]
    return R+[trn(B((6.4,2.2,58),(0,-21.2,37),'oakz',.5),(0,0,k*2*PI/20)) for k in range(20)]+[To(22.6,.8,(0,0,z),'metalg',n=48,k=6) for z in (18,54)]
@prop('trashcan')
def _(): return [L([(0,0),(21,0),(21.6,1),(24.6,58),(26,58.4),(26,60.6),(0,60.6)], 'steelr', 48), *[To(21.8+z*.052,.8,(0,0,z),'steelr',n=48,k=6) for z in (12,30,46)], *[trn(B((1.6,1.2,50),(0,-23.3,31),'steel',.4,(-.052,0,0)),(0,0,k*2*PI/22)) for k in range(22)], trn(L([(26.8,58),(27.2,60),(26.4,62),(16,67.6),(5,69.4),(0,69.6)], 'steelr', 48),(.05,0,0),(0,-.6,1.2)), Wire([(-7,0,69.6),(-6,0,74),(6,0,74),(7,0,69.6)],1.0,'steelr'), *[Wire([(s*23.6,-6,42),(s*28,-6,41),(s*28,6,41),(s*23.6,6,42)],1.0,'steelr') for s in (-1,1)]]
@prop('trashbag')
def _():
    o = S([(0,0),(17,0),(24,5),(27,18),(24,32),(14,43),(6,49),(3.6,52),(5.6,57),(8.4,62),(0,58)], 'gbag', 44, 4); 
    def f(x,y,z): a = math.atan2(y,x); k = 1+.055*math.sin(a*7+z/U*.05)*min(1,z/U/12)+.05*math.sin(a*3+1)-(.10*math.sin(a*11) if z/U > 40 else 0); return (x*k*1.05, y*k*.94, z)
    return [dimple(warp(o,f),1.1,1.1), To(4,1.0,(0,0,52),'pred',n=20,k=6)]
@prop('wheelie')
def _():
    R = [box(tuple(c*U for c in (50,58,84)),tuple(c*U for c in (0,0,50)),'wheel',2.5*U,(0,0,0),None,3)]; warp(R[0], lambda x,y,z: (x*(.80+.0022*z/U), y*(.80+.0022*z/U), z)); return R+[B((56,66,4),(0,-1,95),'wheel',1.6,(-.04,0,0)), B((54,62,3),(0,-1,97.6),'metalg',1.2,(-.04,0,0)), B((44,5,5),(0,33,91),'wheel',2), *[Cy(10,5,(s*22,24,10),'rub','X',1.2) for s in (-1,1)], *[Cy(5,5.6,(s*22,24,10),'steelr','X',.5) for s in (-1,1)], B((24,.8,18),(0,-26.6,62),'canvasw',.3,(.075,0,0))]
@prop('bench')
def _():
    R = [B((168,5.6,3.4),(0,y,z),'oak',.8,(r,0,0)) for y, z, r in ((-22,44.4,.06),(-15,44.8,0),(-8,44.8,0),(-1,44.6,0),(6,44.2,-.05))]+[B((168,3.2,7),(0,13.4+i*3.1,56+i*9.4),'oak',.8,(-.30,0,0)) for i in range(3)]
    for s in (-1,1): R += [Wire([(s*66,-26,0),(s*66,-24,26),(s*66,-24,42),(s*66,8,42),(s*66,14,56),(s*66,25,86)],2.0,'iron'), Wire([(s*66,20,0),(s*66,12,22),(s*66,9,42)],2.0,'iron'), Wire([(s*66,-24,42),(s*66,-25,58),(s*66,-18,64),(s*66,14,64)],1.7,'iron'), B((5,12,2),(s*66,-26,1),'iron',.5), B((5,12,2),(s*66,20,1),'iron',.5)]
    return R
@prop('cafeChair')
def _(): # the folding one from the terrace
    R = [B((39,4.6,2),(0,y,46),'redleat',.6) for y in (-17,-11.4,-5.8,-.2,5.4,11)]+[B((38,2,6.4),(0,20.6,z),'redleat',.7,(-.14,0,0)) for z in (70,80.5)]
    for s in (-1,1): R += [sweep([[c*U for c in p] for p in ((s*20.4,-21,0),(s*20.4,4,42),(s*20.4,18,66),(s*20.4,21.4,87))],1.9*U,1.1*U,'redleat',(0,1,0),8,3), sweep([[c*U for c in p] for p in ((s*18,20,0),(s*18,-2,28),(s*18,-19,45))],1.8*U,1.0*U,'redleat',(0,1,0),8,3)]
    return R+[Tu((-20,-13,14),(20,-13,14),.8,.8,'steelr',8), Tu((-18,12,10),(18,12,10),.8,.8,'steelr',8), Tu((-20,3.4,40),(20,3.4,40),.8,.8,'steelr',8)]
@prop('cafeTable')
def _(): return [L([(0,71),(33,71),(34,71.8),(34,73.6),(33,74.4),(0,74.4)], 'white', 56), To(34,1.0,(0,0,72.7),'brass',n=56,k=8), L([(0,71),(6,71),(6,68),(2.6,66),(2.4,12),(4,8),(0,8)], 'iron', 24), *[Wire([(0,0,12),(math.cos(a)*10,math.sin(a)*10,10),(math.cos(a)*23,math.sin(a)*23,2.4),(math.cos(a)*27,math.sin(a)*27,1.6)],1.7,'iron') for a in (.785,2.356,3.927,5.498)], *[Ba(2.2,(math.cos(a)*27,math.sin(a)*27,2.0),'iron',n=12) for a in (.785,2.356,3.927,5.498)]]
def parasol(a, b):
    R = [L([(0,0),(24,0),(24,5),(20,7),(6,9),(4,14),(0,14)], 'conc', 40), Tu((0,0,8),(0,0,238),2.0,2.0,'oakz',16)]; n = 8; vs, fs, mi = [], [], []
    for lay in (0,1):
        for k in range(n*2+1):
            t = k*PI/n; r = 118*(1 if k%2 == 0 else .955); z = 192+(2 if k%2 else 0)-lay*1.0; vs += [(0,0,(236-lay)*U),(math.cos(t)*r*.52*U,math.sin(t)*r*.52*U,(219-lay)*U),(math.cos(t)*r*U,math.sin(t)*r*U,z*U),(math.cos(t)*r*U,math.sin(t)*r*U,(z-13)*U)]
        o0 = lay*(n*2+1)*4
        for k in range(n*2):
            for j in range(3): q = o0+k*4+j; f = (q,q+4,q+5,q+1); fs.append(f if lay else f[::-1]); mi.append((k+1)//2%2)
    me = bpy.data.meshes.new('ps'); me.from_pydata(vs,[],fs); me.materials.append(M[a]); me.materials.append(M[b]); me.update(); [setattr(p,'material_index',i) for p, i in zip(me.polygons,mi)]; o = bpy.data.objects.new('ps',me); C().collection.objects.link(o); return R+[o, Ba(3.4,(0,0,239),'oakz')]+[Tu((0,0,205),(math.cos(k*PI/4)*62,math.sin(k*PI/4)*62,214),.6,.6,'steelr',6) for k in range(8)]
P['parasol'] = lambda: parasol('canvasr','canvasw'); P['parasolBlue'] = lambda: parasol('canvasb','canvasw')
@prop('bollard')
def _(): return [L([(0,0),(9,0),(9,1),(8,2),(8,84),(7,90),(4,93.6),(0,94.6)], 'taxiy', 36), L([(8.1,66),(8.3,66),(8.3,76),(8.1,76)], 'white', 36), L([(0,0),(11,0),(11,2.4),(8.6,3),(0,3)], 'iron', 32)]
@prop('meter')
def _(): return [L([(0,0),(9,0),(9,2),(3,4),(3,100),(5,102),(0,102)], 'steelr', 28), B((22,15,30),(0,0,116),'smoke',4), trn(L([(0,-7.5),(11,-7.5),(11,7.5),(0,7.5)],'smoke',32),(PI/2,0,0),(0,0,131)), flatlab((15,.6,15),(0,-7.8,129),'L_o_meter'), B((3,2,7),(0,-8.4,112),'steel',.5), Cy(2.4,2,(6,-8.4,112),'brass','Y',.5)]
@prop('mailbox')
def _(): 
    R = [prof([(-24*U,18*U),(24*U,18*U),(24*U,92*U),(24*U,116*U,24*U),(-24*U,116*U,24*U),(-24*U,92*U)],54*U,'mailb',1.0*U,res=7), B((56.4,50,3),(0,0,19),'mailb',1), B((36,2,3.4),(0,-24.6,88),'smoke',.4), B((38,5,2),(0,-26,91),'mailb',.6,(.3,0,0)), flatlab((34,.6,24),(0,-24.2,62),'L_o_post'), *[B((6,6,20),(x*22,y*19,10),'mailb',1) for x in (-1,1) for y in (-1,1)]]; return R
@prop('newsbox')
def _(): return [B((44,38,62),(0,0,58),'pyel',2), B((47,41,5),(0,0,90),'pyel',1.6), B((36,1.2,42),(0,-19.2,64),'smoke',.5), flatlab((31,.8,38),(0,-19.8,64),'L_o_news'), B((37,1.6,8),(0,-19.6,36),'white',.6), B((10,2.4,2.4),(0,-21,40),'steel',.7), B((10,10,8),(12,0,96),'smoke',1.4), *[B((5,5,28),(x*17,y*14,14),'smoke',1) for x in (-1,1) for y in (-1,1)], B((40,34,3),(0,0,1.5),'smoke',1)]
def planter(cols, seed, w=84, d=40): return [*[B((w,2.6,9.4),(0,s*d/2,z),'crate',.6) for s in (-1,1) for z in (7,17,27,37)], *[B((2.6,d,9.4),(s*w/2,0,z),'crate',.6) for s in (-1,1) for z in (7,17,27,37)], *[B((5,5,42),(x*w/2,y*d/2,21),'walnutz',.8) for x in (-1,1) for y in (-1,1)], B((w-2,d-2,3),(0,0,36),'soil',.4), *bunch(12,37,30,7,cols,6.5,seed,-24), *bunch(13,37,34,8,cols[1:]+cols[:1],6.5,seed+1,2,2), *bunch(12,37,29,7,cols,6.5,seed+2,27)]
P['planter'] = lambda: planter(['pwhite','porange','pwhite'], 5); P['planterPink'] = lambda: planter(['ppink','pwhite','pviol'], 15)
def tub(h=1., c='conc'): return [L([(0,0),(23,0),(25,1.4),(30,40),(33,41),(33,47),(28,47),(27,43),(0,43)], c, 8 if c == 'crate' else 44), L([(0,43),(27,43.6)],'soil',32), clump(33,(0,0,78),'boxw',(1,1,1),2.4)]
P['bushpot'] = tub
@prop('drum')
def _(): return [L([(0,0),(28,0),(29.6,.8),(29.6,2.4),(28.4,3),(28.4,28),(30,29.4),(28.4,31),(28.4,56),(30,57.4),(28.4,59),(28.4,85),(29.6,86),(29.6,88),(28,88.4),(27,87),(0,87)], 'rust', 52), Cy(3,1.6,(14,8,87.6),'steelr',b=.4), Cy(1.8,1.6,(-15,-6,87.6),'steelr',b=.4)]
@prop('tyre')
def _(): 
    o = lathe([(q[0]*U,q[1]*U) for q in ((19,2),(22,0),(30,0),(33.4,2.4),(34,9),(33.4,15.6),(30,18),(22,18),(19,16),(20.5,9))],(0,0,0),'rub','Z',44,0,closed=True); return [o]+[trn(B((3.4,2.4,17),(0,-33.6,9),'rub',0,(0,.32,0)),(0,0,k*2*PI/24)) for k in range(24)]
@prop('tyres')
def _(): 
    R = []; 
    for i, (x, y) in enumerate(((0,0),(2,-1.5),(-1.5,1),(1,2))): o = join('t', P['tyre']()); R.append(trn(o,(0,0,i*.4),(x,y,i*18.2)))
    return R
@prop('suitcase')
def _(): return [B((66,24,46),(0,0,25),'redleat',3), *[B((5,25,47.4),(x,0,25),'walnut',1) for x in (-20,20)], *[B((8,25.4,8),(x*30,0,z),'walnut',1.6) for x in (-1,1) for z in (5.6,44.4)], Wire([(-9,0,48),(-8,0,54),(8,0,54),(9,0,48)],1.4,'walnut'), *[B((6,2,5),(x,-12.8,44),'brass',.5) for x in (-12,12)], *[Ba(1.4,(x*28,y*8,1),'brass',n=10) for x in (-1,1) for y in (-1,1)]]
@prop('skateboard')
def _(): 
    d = B((21,82,1.6),(0,0,12),'camo',.6,seg=2); warp(d, lambda x,y,z: (x, y, z+max(0,abs(y/U)-30)**1.6*.085*U)); g = B((20.4,80,.5),(0,0,13.1),'smoke',.2); warp(g, lambda x,y,z: (x*(1-.0*y), y, z+max(0,abs(y/U)-30)**1.6*.085*U)); return [d, g]+[Cy(3,4,(x*9,y*24,3),'pyel','X',.8) for x in (-1,1) for y in (-1,1)]+[Tu((-8,y*24,3),(8,y*24,3),.8,.8,'steel',10) for y in (-1,1)]+[B((6,8,6),(0,y*24,7.6),'steelr',1) for y in (-1,1)]
@prop('bicycle')
def _():
    R = []; W = 33
    for y in (-52,52): R += [To(W-2,2.0,(0,y,W),'rub','X',48,10), To(W-4.6,1.0,(0,y,W),'steel','X',48,6), Cy(2.4,9,(0,y,W),'steel','X',.5), *[Tu((0,y,W),(0,y+math.cos(k*PI/7)*(W-5),W+math.sin(k*PI/7)*(W-5)),.18,.18,'steel',4) for k in range(14)]]
    a, b, c, d, e = (0,52,33), (0,8,30), (0,22,74), (0,-34,76), (0,-37,66); f = 'pblue'; R += legs(((a,b),(a,c),(b,c),(c,d),(b,e)),1.6,f)+[Tu((0,-33,84),(0,-52,33),1.7,1.2,f), Tu((0,22,72),(0,24,88),1.2,1.2,'steel'), sweep([[q*U for q in p] for p in ((0,36,90),(0,28,91),(0,14,89.5),(0,8,88.5))],[7*U,8*U,3*U,2*U],[2*U,2.4*U,2*U,1.6*U],'redleat',(1,0,0),12,4), Wire([(-29,-22,92),(-26,-30,94),(-10,-34,93),(10,-34,93),(26,-30,94),(29,-22,92)],1.1,'steel'), Tu((-30,-18,91.6),(-26,-30,94),1.7,1.7,'redleat'), Tu((30,-18,91.6),(26,-30,94),1.7,1.7,'redleat'), Tu((0,-33,84),(0,-33,94),1.2,1.2,'steel'), Cy(8,1,(3.4,8,30),'steel','X',.2), Tu((4,8,30),(5,18,18),1,1,'steel',8), Tu((-4,8,30),(-5,-2,42),1,1,'steel',8), B((8,9,2),(9,18,18),'smoke',.5), B((8,9,2),(-9,-2,42),'smoke',.5), B((34,24,20),(0,-54,86),'wicker',3), Tu((0,20,2),(12,26,2),0.1,.1,'steel',4), Tu((2,14,28),(15,18,1),1,1,'steel',8)]
    return R
@prop('kickscooter')
def _(): return [B((14,70,3),(0,4,12),'greenv',1.2), B((13,60,.6),(0,6,13.7),'smoke',.2), *[Cy(9,4,(0,y,9),'rub','X',1.2) for y in (-42,42)], *[Cy(5,4.6,(0,y,9),'pyel','X',.5) for y in (-42,42)], Tu((0,-40,9),(0,-32,96),2,1.7,'steel',16), Tu((-20,-32,96),(20,-32,96),1.5,1.5,'smoke',12), *[Tu((s*13,-32,96),(s*23,-32,96),2.3,2.3,'pyel',14) for s in (-1,1)], B((5,8,12),(0,-38,14),'greenv',1.2), B((7,16,2),(0,42,19.6),'steelr',.6,(-.2,0,0)), Tu((3,14,11),(13,18,1),1.,1.,'steel',8)]
@prop('barrier')
def _(): return [*[flatlab((130,2.4,20),(0,0,z),'L_o_closed') for z in (82,54)], *[B((6,4,100),(x*56,2.6,50),'oakz',.8) for x in (-1,1)], *[B((6,56,5),(x*56,2.6,2.5),'oak',.8) for x in (-1,1)], *[Tu((x*56,26,4),(x*56,4,56),1.6,1.6,'oakz',10) for x in (-1,1)], *[trn(L([(0,-3),(6,-3),(7,0),(6,3),(0,3)],'porange',24),(PI/2,0,0),(x*50,1,106)) for x in (-1,1)], *[B((8,5,5),(x*50,1,98),'smoke',.8) for x in (-1,1)]]
@prop('menuboard')
def _(): 
    R = []
    for s in (-1,1): 
        o = join('m',[flatlab((52,1.2,82),(0,-1.3,50),'L_o_menu'), B((60,2.4,96),(0,0,50),'oakz',.6), B((60,3,6),(0,-1,96),'oak',.8), B((60,3,6),(0,-1,5),'oak',.8), *[B((5,3,96),(x*28,-1,50),'oakz',.8) for x in (-1,1)]]); trn(o,(-.19,0,0),(0,-19,0)); R.append(trn(o,(0,0,0 if s < 0 else PI)))
    return R+[Tu((s*26,-12,34),(s*26,12,34),.5,.5,'brass',6) for s in (-1,1)]
def signpost(sh, m, round_=False): return [Tu((0,1.6,0),(0,1.6,208),2.4,2.4,'steelr',18), L([(0,0),(12,0),(12,2.6),(5,4),(0,4)],'concd',28), sh, *[B((8,3,2.4),(0,1.4,z),'steelr',.4) for z in (172,196)]]
@prop('stopsign')
def _():
    n = 8; R0 = 31; vs = [(math.cos(PI/8+k*PI/4)*R0*U,(y)*U,(184+math.sin(PI/8+k*PI/4)*R0)*U) for y in (-1.6,-.4) for k in range(8)]; o = mesh('oct',vs,[tuple(range(8)),tuple(range(15,7,-1))]+[(k,(k+1)%8,(k+1)%8+8,k+8) for k in range(8)],['L_o_stop','steelr']); [setattr(p,'material_index',0 if p.normal.y < -.5 else 1) for p in o.data.polygons]; luv(o,'flat',z=(152*U,216*U),x=(-32*U,32*U)); return signpost(o,'')
P['walksign'] = lambda: signpost(luv(B((58,1.6,58),(0,-1.2,184),'L_o_walk',.4),'flat'),'')
@prop('machine')
def _(): return [B((88,74,178),(0,0,93),'mailb',3), flatlab((78,1.2,162),(0,-37.4,96),'L_o_machine'), B((92,78,5),(0,0,181),'smoke',1.4), *[B((8,8,6),(x*36,y*28,3),'smoke',1) for x in (-1,1) for y in (-1,1)], *[B((2.6,2.6,166),(x*41.5,-37.6,96),'steel',.6) for x in (-1,1)]]
@prop('extinguisher')
def _(): return [L([(0,0),(8.4,0),(9.4,1.6),(9.4,40),(8.6,45),(5,49.6),(2.8,51),(2.8,54),(0,54)],'hydr',40), arc('L_o_ext',9.55,14,34,1.3), B((4,14,2),(0,-2,58),'smoke',.6,(.2,0,0)), B((4,14,2),(0,-1,54.6),'steelr',.6), Wire([(3,2,55),(10,4,52),(13,3,34),(12,-1,16)],1.2,'rub'), Tu((12,-1,16),(12,-2,7),1.2,2.4,'smoke',14), Cy(2.6,1.6,(0,-4.4,53),'white','Y',.3)]
@prop('stepladder')
def _(): 
    R = [Tu((s*24,-30,0),(s*17,0,126),1.8,1.6,'steel',4) for s in (-1,1)]+[Tu((s*22,34,0),(s*16,2,124),1.5,1.4,'steel',4) for s in (-1,1)]+[B((44-i*2.8,13,2.6),(0,-26+i*6.2,16+i*26),'steelr',.6) for i in range(4)]+[B((37,24,4),(0,2,126),'coneo',1.4), Tu((-20,24,40),(20,24,40),1.,1.,'steel',8), Tu((-18,14,80),(18,14,80),1.,1.,'steel',8)]; return R
@prop('toolbox')
def _(): return [B((52,24,20),(0,0,10),'hydr',1.4), prof([(-12.6*U,20*U),(12.6*U,20*U),(9*U,29*U,2*U),(-9*U,29*U,2*U)],53*U,'hydr',.6*U), B((54,26,1.4),(0,0,20.4),'smoke',.4), Wire([(-14,0,28.6),(-13,0,35),(13,0,35),(14,0,28.6)],1.3,'steel'), Tu((-10,0,35),(10,0,35),1.9,1.9,'smoke'), *[B((5,1.6,7),(x,-12.8,19.6),'steel',.5) for x in (-17,17)]]
@prop('paintcan')
def _(): return [L([(0,0),(12.4,0),(12.8,.6),(12.8,28),(13.2,28.6),(13.2,30),(12,30.2),(11.4,29),(0,29)],'steel',44), luv(L([(12.9,3),(12.95,3),(12.95,26),(12.9,26)],'L_o_paint',44),'cyl'), Wire([(-13,0,25),(-14,-4,20),(-9,-13.6,14),(0,-16,12),(9,-13.6,14),(14,-4,20),(13,0,25)],.4,'steel',6,5), dimple(L([(0,29),(8,29.4),(11.2,29.2)],'pblue',24),.2,2.), Sw([(10,-9,30),(11.2,-10.4,28),(11.6,-10.6,20),(11.4,-10.3,13)],[2,2.4,1.6,1.2],.5,'pblue')]
@prop('gascan')
def _(): return [B((34,18,38),(0,0,20),'hydr',3), flatlab((22,.4,26),(0,-9.1,20),'L_o_gas'), Wire([(-12,0,38),(-11,0,46),(4,0,46),(6,0,39)],2.0,'hydr'), Tu((11,0,36),(18,0,52),2.6,1.6,'smoke',16), Cy(3.6,4,(11,0,39),'smoke',b=.8)]
@prop('milkcrate')
def _():
    R = [B((36,36,1.6),(0,0,.8),'pblue',.4)]
    for k in range(4): R += [trn(B((36,1.8,4),(0,-17,z),'pblue',.6),(0,0,k*PI/2)) for z in (3,29)]+[trn(B((2.2,1.6,28),(x,-17,15),'pblue',.4),(0,0,k*PI/2)) for x in (-17,-10,-3.4,3.4,10,17)]+[trn(B((35,1.4,2),(0,-17,z),'pblue',.4),(0,0,k*PI/2)) for z in (12,20)]
    return R+[trn(o,(0,0,0),(x*8,y*8,2)) for x in (-1,1) for y in (-1,1) for o in ([L([(0,0),(5,0),(5.4,.6),(5.4,16),(4,21),(2,24),(2,28),(0,28)],'canvasw',18), L([(0,28),(2.3,28),(2.3,30),(0,30)],'pred',14)])]
def fruitcrate(m, r, n, seed, sc=(1,1,.95)):
    R = [B((54,1.6,7),(0,s*18,z),'crate',.4) for s in (-1,1) for z in (5,14)]+[B((1.8,37,20),(s*27,0,10),'crate',.4) for s in (-1,1)]+[B((54,36,1.4),(0,0,1.2),'crate',.3)]+[B((3,3,20),(x*25,y*16,10),'crate',.4) for x in (-1,1) for y in (-1,1)]; rnd = random.Random(seed)
    for lay in (0,1):
        nx = int(50/(2*r)); ny = int(33/(2*r)); nx -= lay; ny -= lay
        for i in range(nx):
            for j in range(ny): R.append(dimple(Ba(r*rnd.uniform(.94,1.06),((i-(nx-1)/2)*r*2.05,(j-(ny-1)/2)*r*2.05,12+lay*r*1.35+rnd.uniform(-.5,.5)),m,sc,14),.12,3.))
    return R
P['crateApples'] = lambda: fruitcrate('apple',4.6,0,1); P['crateOranges'] = lambda: fruitcrate('orange',4.9,0,2); P['crateLettuce'] = lambda: [*fruitcrate('crate',30,0,3), *[dimple(Ba(8.4,(x*17,y*8.6,17),'moss',(1,1,.85),22),2.6,1.6) for x in (-1,0,1) for y in (-1,1)]]
@prop('trolley')
def _(): 
    R = []; n = 'steel'; 
    for z, w in ((46,20),(62,22),(78,24),(94,26)): k = (z-46)/48; yf = -38-k*8; R.append(join('r',[Tu((-w,yf,z),(w,yf,z),.7,.7,n,6),Tu((w,yf,z),(w+1,36,z+3),.7,.7,n,6),Tu((-w,yf,z),(-w-1,36,z+3),.7,.7,n,6),Tu((-w-1,36,z+3),(w+1,36,z+3),.7,.7,n,6)]))
    for i in range(9): t = i/8; R += [Tu((s*20,-38+74*t,46+3*t),(s*26.4,-46+82*t,94+3*t),.4,.4,n,5) for s in (-1,1)]+[Tu((-20,-38+74*t,46+3*t),(20,-38+74*t,46+3*t),.4,.4,n,5)]
    for i in range(6): x = -20+i*8; R += [Tu((x,-38,46),(x*1.3,-46,94),.4,.4,n,5), Tu((x,36,49),(x*1.3,36,97),.4,.4,n,5), Tu((x,-38,46),(x,36,49),.4,.4,n,5)]
    return R+[Tu((s*20,34,49),(s*20,30,14),1.3,1.3,n,8) for s in (-1,1)]+[Tu((s*20,30,14),(s*17,-36,14),1.3,1.3,n,8) for s in (-1,1)]+[Tu((-26,44,101),(26,44,101),2,2,'pred',14), *[Tu((s*25,36,97),(s*25,44,101),1.2,1.2,n,8) for s in (-1,1)], *[Cy(6,3,(x*18,y,6),'rub','X',.8) for x in (-1,1) for y in (-34,29)], *[Tu((x*18,y,7),(x*18,y,14),1.,1.,n,8) for x in (-1,1) for y in (-34,29)]]
@prop('phonebox')
def _():
    r = 'hydr'; R = [B((92,92,8),(0,0,4),'concd',1.5), B((90,90,14),(0,0,205),r,2), B((82,82,12),(0,0,216),r,5), *[flatlab((66,.8,14),(0,-45.2,205),'L_o_phone')], *[B((8,8,196),(x*40,y*40,104),r,1) for x in (-1,1) for y in (-1,1)]]
    for k in range(4):
        z = [trn(o,(0,0,k*PI/2)) for o in ([B((72,4,22),(0,-41,20),r,.8), B((72,2,150),(0,-40,112),'waterb',.2), *[B((2.4,5,152),(x,-41,112),r,.5) for x in (-34,-12,12,34)], *[B((72,5,2.4),(0,-41,31+i*25),r,.5) for i in range(7)]])]; R += z
    return R
@prop('football')
def _():
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1); bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); L0 = bm.edges[0].calc_length(); bmesh.ops.bevel(bm, geom=bm.verts[:], offset=L0/3, segments=1, affect='VERTICES')
    for f in bm.faces: f.material_index = 1 if len(f.verts) == 5 else 0
    bmesh.ops.poke(bm, faces=bm.faces[:]); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True); bmesh.ops.triangulate(bm, faces=bm.faces[:])
    for v in bm.verts: v.co = v.co.normalized()*16*U+Vector((0,0,16*U))
    me = bpy.data.meshes.new('fb'); bm.to_mesh(me); bm.free(); me.materials.append(M['foot']); me.materials.append(M['smoke']); [setattr(p,'use_smooth',True) for p in me.polygons]; o = bpy.data.objects.new('fb',me); C().collection.objects.link(o); return [trn(o,(.3,.2,0),(0,0,0))]
@prop('basketball')
def _(): o = Ba(17,(0,0,17),'basket',(1,1,1),40); return [dimple(o,.1,8.), To(17.05,.28,(0,0,17),'smoke','X',56,5), To(17.05,.28,(0,0,17),'smoke','Y',56,5), To(17.05,.28,(0,0,17),'smoke','Z',56,5)]
@prop('boombox')
def _(): return [luv(B((66,20,31),(0,0,17),'L_o_boombox',1.4),'flat'), B((67,17,32),(0,2,17),'smoke',1.6), Wire([(-28,2,32),(-27,2,42),(27,2,42),(28,2,32)],1.6,'steelr'), *[B((10,16,2),(x*22,0,1),'rub',.4) for x in (-1,1)], Tu((26,8,33),(40,10,70),.4,.3,'steel',6)]
@prop('pigeon')
def _(): # suspiciously large
    k = 1.7; b = loft([(Vector(p)*U*k,(rx*U*k,rz*U*k),Vector((1,0,0)),Vector((0,.35,1)).normalized()) for p, rx, rz in (((0,17,12),.8,.4),((0,12,12.4),2.6,1.5),((0,4,13),5.4,5.2),((0,-4,15),5.8,6.4),((0,-9,19),4,4.4),((0,-10.6,24),2.8,2.8),((0,-11.6,27.5),2.9,2.8),((0,-12.4,30),1.4,1.2))],'pig1',24,4); nk = loft([(Vector(p)*U*k,(r*U*k,r*U*k),Vector((1,0,0)),Vector((0,.4,1)).normalized()) for p, r in (((0,-7.6,18.4),4.6),((0,-9.7,21.6),3.6),((0,-10.8,24.6),2.95))],'pig3',24,3)
    w = [warp(Ba(1,(0,0,0),'pig2',(1,1,1),16), lambda x,y,z,s=s: (x*1.5*k+s*5.0*U*k, y*10*k-(-3)*U*k, z*4.2*k*(1-.35*(y/U))+13.6*U*k)) for s in (-1,1)]; return [b, nk, *w, *[Ba(.75*k,(s*2.5*k,-12.9*k,28.2*k),'coneo',n=12) for s in (-1,1)], *[Ba(.36*k,(s*3.05*k,-13.1*k,28.2*k),'smoke',n=8) for s in (-1,1)], Tu((0,-13.8*k,27.2*k),(0,-17.4*k,26.2*k),1.1*k,.2*k,'smoke',10), *[Tu((s*2.4*k,-2*k,9*k),(s*2.6*k,-3*k,.6*k),.6*k,.5*k,'flam',8) for s in (-1,1)], *[Tu((s*2.6*k,-3*k,.6*k),((s*2.6+q)*k,-6.6*k,.4*k),.5*k,.3*k,'flam',6) for s in (-1,1) for q in (-1.8,0,1.8)]]
@prop('cat')
def _(): # sits very still
    k = 1.15; g = lambda *p: tuple(c*k for c in p); R = [warp(S([(0,0),(12,0),(14,5),(12.6,16),(9,28),(6.4,35),(0,37)],'fur',32), lambda x,y,z: (x*.86*k,(y*1.12-(z/U)*.16*U)*k,z*k)), Ba(8.4*k,g(0,-8,42),'fur',(1.08,.94,.92),28), Ba(3.6*k,g(0,-14.6,39.6),'furw',(1.2,.9,.8),16), Ba(5.6*k,g(0,-9.5,25),'furw',(.9,.7,1.5),18)]
    for s in (-1,1): R += [Tu(g(s*5,-7,47),g(s*6.6,-7,55),3.2*k,.3*k,'fur',12), Tu(g(s*5.1,-8.2,47.4),g(s*6.4,-8.0,53),1.9*k,.2*k,'flam',10), Ba(1.5*k,g(s*3.6,-15.2,43.4),'greenv',(1,.5,1.1),14), Ba(.8*k,g(s*3.6,-15.9,43.4),'smoke',(.6,.5,1.4),10), Tu(g(s*5,-11,22),g(s*4.6,-15,2),2.6*k,2.4*k,'fur',14), Ba(3*k,g(s*4.6,-16.4,2),'furw',(1,1.4,.7),14), Ba(7.4*k,g(s*8,2,7.4),'fur',(.75,1.2,1),18)]
    return R+[Ba(.8*k,g(0,-18,41),'flam',n=10), Wire([g(2,13,3),g(14,14,2.6),g(19,4,2.6),g(17,-8,2.6),g(11,-14,3)],2.4*k,'fur',12,6), To(6.0*k,.9*k,g(0,-6.8,35.4),'pred',n=28,k=8), Ba(1.6*k,g(0,-13.4,34),'brass',n=12)]
@prop('armchair')
def _(): return [B((84,70,22),(0,2,24),'greenv',5), B((56,58,15),(0,-6,40),'greenv',5), B((84,20,72),(0,30,58),'greenv',7,(-.12,0,0)), *[B((17,70,44),(s*35,-2,38),'greenv',6) for s in (-1,1)], *[trn(L([(0,-34),(8,-34),(9,-32),(9,32),(8,34),(0,34)],'greenv',24),(PI/2,0,0),(s*35,-2,60)) for s in (-1,1)], *[Tu((x*34,y,0),(x*32,y,14),2.0,3.2,'walnutz',12) for x in (-1,1) for y in (-28,30)], trn(B((34,12,30),(0,0,0),'pyel',5),(-.35,.12,.1),(4,13,60))]
@prop('floorlamp')
def _(): return [L([(0,0),(15,0),(15.6,1),(15,3),(3,5),(0,5)],'brass',40), Tu((0,0,4),(0,0,140),1.4,1.2,'brass',14), L([(24,128),(24.4,128),(14.4,166),(14,166)],'canvasw',44), L([(0,140),(5,141),(6,146),(4,151),(0,153)],'glow2',20), To(24.2,.6,(0,0,128),'pred',n=44,k=6), To(14.2,.5,(0,0,166),'pred',n=36,k=6)]
@prop('plant')
def _(): return [*pot('white',17,30), blades(0,0,26,14,52,14,'leafd',4,1.15,1.1), blades(0,0,26,10,64,13,'leaf',11,1.4,.9), *[Tu((0,0,24),(math.cos(a)*5,math.sin(a)*5,48),.9,.6,'stem',7) for a in (0,2,4)]]
@prop('arcade')
def _(): return [prof([(-34*U,0),(34*U,0),(34*U,168*U,4*U),(-24*U,168*U,3*U),(-30*U,146*U),(-14*U,136*U),(-8*U,98*U),(-34*U,86*U,2*U),(-34*U,72*U),(-28*U,66*U)],66*U,'pviol',1.*U), flatlab((58,.8,42),(0,-12.2,117),'L_o_arcade',(-.156,0,0)), *[prof([(-35*U,0),(35*U,0),(35*U,170*U),(-25*U,170*U),(-32*U,146*U),(-16*U,136*U),(-10*U,98*U),(-36*U,86*U),(-36*U,70*U),(-30*U,64*U)],3*U,'smoke',.6*U,x=s*33.6*U) for s in (-1,1)], flatlab((60,1,16),(0,-27.8,156),'L_o_arcade',(.28,0,0)), Tu((-14,-22,91),(-14,-24,101),.8,.8,'steel',8), Ba(3,(-14,-24.4,102),'pred',n=16), *[Cy(2.4,2.4,(4+i*8,-21+(i%2)*3,93+(i%2)*1.2),c,'Z',.6) for i, c in enumerate(('pyel','pblue','pred'))], *[B((9,1.4,14),(s*9,-29.4,36),'smoke',.6,(.04,0,0)) for s in (-1,1)]]
@prop('washer')
def _(): return [B((62,60,86),(0,0,46),'white',2.4), flatlab((54,1,43),(0,-30.2,40),'L_o_oven'), To(18.4,2.2,(0,-31,37),'steel','Y',44,10), B((62,3,14),(0,-29.6,80),'steelr',1), *[Cy(3,3,(x,-31.4,80),'smoke','Y',.6) for x in (16,24)], B((18,2,6),(-18,-31,80),'canvasb',.6), *[Cy(3,4,(x*24,y*24,2),'rub') for x in (-1,1) for y in (-1,1)]]
@prop('barstool')
def _(): return [L([(0,70),(15,70),(17,71.6),(17,75),(15,78),(6,79),(0,79)],'redleat',44), To(17,.9,(0,0,72),'steel',n=44,k=8), Tu((0,0,3),(0,0,70),2.2,2.2,'steel',20), L([(0,0),(19,0),(20,1),(18,3),(4,5),(0,5)],'steel',44), To(12.6,1.0,(0,0,26),'steel',n=40,k=8), *[Tu((0,0,26),(math.cos(a)*12,math.sin(a)*12,26),.8,.8,'steel',8) for a in (0,2.094,4.189)]]
def _bp():
    random.seed(6); R = []; z = 0
    for i, c in enumerate(['redleat','navy','greenv','pyel','walnut','pviol','teal','cream']):
        w, d, h, a = random.uniform(24,34), random.uniform(18,24), random.uniform(3.6,6.4), random.uniform(-.5,.5); o = join('b',[B((w,d,.7),(0,0,.35),c,.15), B((w,d,.7),(0,0,h-.35),c,.15), B((.8,d,h),(-w/2,0,h/2),c,.2), B((w-1.4,d-1.4,h-1.2),(.3,0,h/2),'pages',.1)]); R.append(trn(o,(0,0,a),(random.uniform(-2,2),random.uniform(-2,2),z))); z += h
    return R
P['bookpile'] = _bp
@prop('pallet')
def _(): return [*[B((100,11,2.4),(0,y,13.4),'crate',.4) for y in (-44,-29.4,-14.7,0,14.7,29.4,44)], *[B((9,99,9),(x,0,7.6),'crate',.5) for x in (-45,0,45)], *[B((100,11,2.2),(0,y,1.6),'crate',.4) for y in (-44,0,44)]]
@prop('amp')
def _(): return [B((66,34,58),(0,0,32),'smoke',2), B((58,1,38),(0,-17,26),'rub',.4), *[To(12.6,.6,(x*14,-17.8,26),'steelr','Y',32,6) for x in (-1,1)], *[Cy(5,1.4,(x*14,-17.6,26),'steelr','Y',.5) for x in (-1,1)], B((60,1.4,9),(0,-17.4,53),'brass',.4), *[Cy(1.8,2.6,(-22+i*9,-18.8,53),'canvasw','Y',.5,n=14) for i in range(6)], *[B((8,36,8),(x*30,0,z),'steelr',1.6) for x in (-1,1) for z in (6,58)], Wire([(-12,0,61),(-11,0,65),(11,0,65),(12,0,61)],1.2,'rub')]
# ───────── garden
P['picnicbasket'] = lambda: [prof([(-17*U,0),(17*U,0),(20*U,24*U),(-20*U,24*U)],52*U,'wicker',2*U), B((54,20,2.4),(0,-10.6,25),'wicker',.9,(.06,0,0)), B((54,20,2.4),(0,10.6,25),'wicker',.9,(-.06,0,0)), Wire([(-27,0,16),(-27,0,30),(-18,0,43),(0,0,47),(18,0,43),(27,0,30),(27,0,16)],1.5,'wicker'), B((26,12,1.2),(8,-20,22),'gingham',.4,(1.2,0,0))]
@prop('cooler')
def _(): return [B((62,38,34),(0,0,18),'pblue',2.4), flatlab((46,.6,24),(0,-19.1,18),'L_o_cooler'), B((65,41,8),(0,0,39),'canvasw',2.6), Wire([(-33,0,32),(-35,0,48),(-28,0,53),(28,0,53),(35,0,48),(33,0,32)],1.7,'canvasw'), B((8,2,8),(0,-20,35),'canvasw',.8)]
def big(n, k): # a kitchen prop, enlarged
    def f(): o = join('k', KP[n]()); o.scale = (k,)*3; apply(o); return [o]
    return f
P['melon'] = big('melon',2.1); P['pumpkin'] = big('pumpkin',2.4); P['wateringCan'] = big('wateringCan',1.7); P['bucket'] = big('bucket',1.5); P['radio'] = big('radio',1.4); P['cactus'] = big('cactus',3.2); P['cake'] = big('cupcake',4.4); P['teapot'] = big('teapot',2.2); P['duck'] = big('duck',4.2); P['cheese'] = big('cheeseWheel',1.9); P['stool'] = big('stool',1.35)
@prop('lemonade')
def _(): return [L([(0,0),(15,0),(16,1.4),(16,4),(0,4)],'oak',40), L([(0,4),(14.6,4),(15.4,6),(15.4,38),(13,42),(0,42)],'honey',44), luv(L([(15.5,10),(15.6,10),(15.6,31),(15.5,31)],'L_o_lemonade',44),'cyl',2), L([(0,42),(14,42),(14.6,43),(14.6,46),(3,49),(3,53),(0,53.6)],'steel',40), trn(L([(0,0),(1.8,0),(1.8,6),(0,6)],'steel',16),(PI/2,0,0),(0,-15,8)), B((1.4,1.4,6),(0,-19,11),'steel',.3), *[Cy(3.4,.8,(math.cos(a)*9,math.sin(a)*9,38+(i%2)*2),'lemon','Z',.2) for i, a in enumerate((0,1.4,2.8,4.2))]]
@prop('gnome')
def _():
    R = [L([(0,0),(13,0),(14,1.6),(13,3),(0,3)],'moss',32), *[Ba(5.6,(s*5.4,-3,5),'walnut',(1,1.5,.8),20) for s in (-1,1)], S([(0,4),(10,4.4),(12.4,10),(12.6,18),(10.4,27),(6,31),(0,31)],'gnomeb',36), To(12.4,1.5,(0,0,16),'walnut',n=36,k=8), B((5,2,4.4),(0,-12.6,16),'brass',.6), Ba(8.6,(0,-1,37),'skin',(1,.95,.95),28), Ba(2.6,(0,-10,37.4),'skin',(1,1,.95),16), S([(0,42),(9.8,41.4),(10.4,42.6),(8.6,48),(5,58),(1.8,66),(0,68)],'gnomer',32)]
    b = Ba(9.6,(0,-4.6,29.4),'beard',(1,.75,1.25),26); warp(b, lambda x,y,z: (x*(1-.0*z), y, z if z > 26*U else z-(26*U-z)*.35)); R.append(b); R += [Ba(3.2,(s*4.2,-9.6,34.4),'beard',(1.5,.8,.7),14) for s in (-1,1)]+[Ba(1.0,(s*3.2,-8.8,40),'smoke',n=10) for s in (-1,1)]
    for s in (-1,1): R += [Wire([(s*9.4,0,27),(s*14.4,-3,21),(s*10,-11.4,17.6)],3.1,'gnomeb',12), Ba(3.4,(s*9,-12.6,17.4),'skin',n=14)]
    return R+[Tu((12,-13,1),(12,-13,40),.9,.8,'oakz',10), B((9,1.4,11),(12,-13.4,45),'steelr',.6)]
@prop('wheelbarrow')
def _():
    o = loft([(Vector((0,0,z))*U,(rx*U,ry*U),Vector((1,0,0)),Vector((0,1,0))) for z, rx, ry in ((34,19,28),(37,22,31),(58,30,40),(59.6,31.4,41.4))],'greenv',36,2,1.7); R = [trn(o,(.06,0,0),(0,-4,0)), dimple(Ba(1,(0,0,0),'soil',(1,1,1),26),0,1.)]; R[1].data.transform(Matrix.Translation((0,-4*U,56*U))@Matrix.Diagonal((28*U,37*U,11*U,1))); R += [Cy(18,7,(0,-52,18),'rub','X',2.4,n=36), Cy(9,8,(0,-52,18),'pyel','X',.8), Tu((-6,-52,18),(6,-52,18),1.4,1.4,'steel',10)]
    for s in (-1,1): R += [Tu((s*6,-54,18),(s*14,0,33),1.7,1.7,'oakz',12), Tu((s*14,0,33),(s*24,66,50),1.7,1.7,'oakz',12), Tu((s*24,62,49),(s*26,76,52.6),2.4,2.4,'rub',14), Tu((s*17,18,36),(s*20,28,0),1.6,1.6,'steel',10)]
    return R+[Tu((-19,27,3),(19,27,3),1.4,1.4,'steel',8), *bunch(12,62,18,6,['ppink','pwhite','pyel'],6,31,-6,-12), *bunch(10,62,16,5,['pviol','porange'],6,37,8,12)]
def flowerpot(cols, seed, r=6.4, m='clay'): return lambda: [*pot(m,17,27), *bunch(15,24,34,10,cols,r,seed)]
P['potDaisy'] = flowerpot(['pwhite','pwhite','pyel'],41); P['potPink'] = flowerpot(['ppink','pred'],43,6.8,'white'); P['potViolet'] = flowerpot(['pviol','pblue'],47,6.2)
@prop('sunflowers')
def _(): R = pot('teal',18,28)+[blades(0,0,24,12,48,16,'leaf',51,1.2,.8)]; return R+[o for i, (x, y, z, l) in enumerate(((-9,-4,104,.9),(9,-2,120,1.0),(1,8,88,.7))) for o in [Tu((x*.3,y*.3,24),(x,y,z),1.1,.9,'leaf',8), *petals(x,y-2,z,16,'pyel','walnut',16,.12,0,(l,0),.2), *petals(x,y-1.4,z-.6,15,'porange','walnut',14,.2,.2,(l,0),.1)]]
@prop('birdhouse')
def _(): return [B((9,9,128),(0,0,64),'oakz',1), trn(prof([(-14*U,0),(14*U,0),(14*U,24*U),(0,39*U),(-14*U,24*U)],30*U,'teal',.8*U),(0,0,PI/2),(0,0,128)), *[trn(B((23,36,2.2),(0,0,0),'pred',.6),(0,s*.82,0),(s*8.4,0,162)) for s in (-1,1)], Cy(4.4,1.4,(0,-15.4,146),'smoke','Y',.2), To(4.6,.8,(0,-15.6,146),'canvasw','Y',24,6), Tu((0,-15,137),(0,-22,137),.9,.9,'oak',8), B((34,34,2.4),(0,0,128),'oak',.8), B((26,26,3),(0,0,1.5),'oak',1)]
@prop('birdbath')
def _(): return [L([(0,0),(21,0),(22,2),(20,5),(12,8),(8,14),(7,24),(9,34),(8,46),(10,56),(18,62),(34,68),(39,72),(39.4,76),(37,77),(33,72),(16,69.4),(0,69)],'conc',52), L([(0,72.6),(33.4,72.6)],'waterb',48), To(9.2,1.2,(0,0,34),'conc',n=36,k=8), To(12,1.2,(0,0,57),'conc',n=36,k=8)]
@prop('beehive')
def _(): return [*[B((50,46,22),(0,0,22+i*23),c,1.6) for i, c in enumerate(('canvasw','pyel','canvasw'))], B((56,52,6),(0,0,83),'steelr',1.6), *[B((14,2.6,3),(0,-24,24+i*23),'walnut',.8) for i in (0,1,2)], B((28,3,3.4),(0,-23.4,13),'smoke',.4), B((44,14,2),(0,-28,10),'oak',.6), *[B((6,6,11),(x*20,y*18,5.5),'oakz',.8) for x in (-1,1) for y in (-1,1)]]
def deckchair(a, b):
    vs, fs, mi = [], [], []; pts = [(-36,34),(-20,22),(0,20),(20,34),(36,62),(48,92)]; n = 9; q = [Vector(p) for p in pts]; path = []
    for i in range(len(q)-1):
        A, B0, C0, D = q[max(i-1,0)], q[i], q[i+1], q[min(i+2,len(q)-1)]
        for j in range(5): t = j/5; path.append(.5*((2*B0)+(-A+C0)*t+(2*A-5*B0+4*C0-D)*t*t+(-A+3*B0-3*C0+D)*t**3))
    path.append(q[-1])
    for lay in (0,1):
        for p in path: vs += [((-26+52*i/n)*U,p.x*U,(p.y-lay*.7)*U) for i in range(n+1)]
        for i in range(len(path)-1):
            for j in range(n): o = lay*len(path)*(n+1); f = (o+i*(n+1)+j,o+i*(n+1)+j+1,o+(i+1)*(n+1)+j+1,o+(i+1)*(n+1)+j); fs.append(f[::-1] if lay else f); mi.append(j%2)
    me = bpy.data.meshes.new('dc'); me.from_pydata(vs,[],fs); me.materials.append(M[a]); me.materials.append(M[b]); me.update(); [(setattr(p,'material_index',i),setattr(p,'use_smooth',True)) for p, i in zip(me.polygons,mi)]; c = bpy.data.objects.new('dc',me); C().collection.objects.link(c)
    return [c, *[Tu((s*29,-40,0),(s*29,50,95),1.7,1.7,'oakz',10) for s in (-1,1)], *[Tu((s*25.6,44,0),(s*25.6,-38,36),1.7,1.7,'oakz',10) for s in (-1,1)], Tu((-29,49,94),(29,49,94),1.6,1.6,'oak',10), Tu((-29,-37,35),(29,-37,35),1.6,1.6,'oak',10), Tu((-29,43,1.8),(29,43,1.8),1.5,1.5,'oak',10), Tu((-29,-38,2),(29,-38,2),1.5,1.5,'oak',10), *[Tu((s*31.5,16,58),(s*31.5,44,14),1.4,1.4,'oakz',8) for s in (-1,1)]]
P['deckchair'] = lambda: deckchair('pred','canvasw'); P['deckchairBlue'] = lambda: deckchair('canvasb','canvasw')
@prop('grill')
def _(): return [S([(0,58),(12,59),(23,66),(27,76),(27.4,81),(0,81)],'hydr',44), S([(27.8,82),(27,90),(21,100),(10,106),(0,107)],'hydr',44), To(27.6,1.1,(0,0,81.4),'smoke',n=48,k=8), Tu((-6,0,112),(6,0,112),1.6,1.6,'oak',12), *[Tu((s*6,0,106),(s*6,0,112),.7,.7,'steel',8) for s in (-1,1)], *[Tu((math.cos(a)*14,math.sin(a)*14,64),(math.cos(a)*27,math.sin(a)*27,0 if i else 9),1.5,1.4,'smoke',12) for i, a in enumerate((PI/2,PI/2+2.094,PI/2-2.094))], *[Cy(9,4,(x,27,9),'rub','X',1) for x in (-3,3)], Cy(3,1.6,(10,-20,98),'steel','Y',.3)]
@prop('log')
def _(): 
    o = trn(L([(0,-46),(17,-46),(19,-44.6),(18.4,-20),(19.4,5),(18.6,30),(19.4,44),(17.6,46),(0,46)],'bark',30),(0,PI/2,0),(0,0,18.4)); dimple(o,1.2,1.4); return [o, *[trn(L([(0,0),(16.6,0),(16.6,.5),(0,.5)],'rings',30),(0,s*PI/2,0),(s*46,0,18.4)) for s in (-1,1)], Tu((14,-8,28),(24,-20,40),4.4,3.6,'bark',14), dimple(Ba(11,(-20,3,33),'moss',(1.7,1,.42),18),.8,2.), dimple(Ba(8,(22,8,33),'moss',(1.5,1,.45),16),.8,2.), *mush(-34,-12,0,.55)]
def mush(x, y, z, k=1., m='pred'): 
    cap = S([(0,30),(6,30.4),(16,27),(17.4,29),(16,36),(10,43),(0,46)],m,30); st = S([(0,0),(7,0),(7.4,3),(5,14),(4.6,26),(5.4,31),(0,31)],'furw',20); R = [cap, st]; q = [(10,0,42.2),(3,9.4,42.6),(-8,6,42.4),(-9,-7,41.4),(2,-10.4,42),(1,0,45.4),(13.6,7,37.4),(-14.6,1,37.6),(6,-13.8,37.2),(-3,14.8,37.4)]; R += [Ba(2.1,p,'furw',(1,1,.5),10) for p in q]; o = join('mu',R); o.scale = (k,)*3; apply(o); return [trn(o,(0,0,x),(x,y,z))]
P['mushrooms'] = lambda: [*mush(0,0,0,1.5), *mush(27,-12,0,.95), *mush(-22,-18,0,.75), dimple(Ba(1,(0,0,0),'moss',(38*U,30*U,4*U),30),.3,1.)]; P['mushroomsBrown'] = lambda: [*mush(0,0,0,1.3,'crust'), *mush(-24,-9,0,.9,'crust2'), *mush(17,-20,0,.7,'crust'), dimple(Ba(1,(0,0,0),'moss',(34*U,28*U,4*U),30),.3,1.)]
@prop('stump')
def _(): o = L([(0,0),(34,0),(30,4),(25,12),(23,26),(23.6,38),(23,40),(0,40)],'bark',40); warp(o, lambda x,y,z: (x*(1+.09*math.sin(5*math.atan2(y,x))*(1-z/(42*U))), y*(1+.09*math.sin(5*math.atan2(y,x))*(1-z/(42*U))), z)); return [dimple(o,.7,2.), L([(0,40),(21.6,40.2),(21.6,40.6),(0,40.7)],'rings',36), dimple(Ba(9,(-20,-16,8),'moss',(1.5,1,.7),16),.8,2.)]
@prop('topiary')
def _(): return [*tub()[:2], Tu((0,0,42),(0,0,132),2.4,2.,'bark',10), clump(27,(0,0,66),'boxw',(1,1,.9)), clump(21,(0,0,108),'boxw',(1,1,.9),2.), clump(14,(0,0,139),'boxw',(1,1,.95),1.6)]
@prop('topiaryCone')
def _(): o = S([(0,40),(28,42),(31,50),(26,80),(17,112),(7,138),(0,146)],'boxw',44,5); return [*tub()[:2], dimple(o,2.4,2.2)]
@prop('beachball')
def _():
    o = Ba(27,(0,0,27),'canvasw',(1,1,1),48); [o.data.materials.append(M[m]) for m in ('pred','pyel','pblue')]; c = Vector((0,0,27*U)); 
    for p in o.data.polygons: d = p.center-c; p.material_index = [0,1,0,2,0,3][int((math.atan2(d.y,d.x)/(2*PI)+.5)*6)%6]
    return ground([trn(o,(.5,.2,0))])
@prop('mower')
def _(): return [B((50,62,14),(0,0,18),'hydr',4), Cy(15,16,(0,-4,32),'smoke',b=3,n=32), Cy(10,5,(0,-4,42),'steelr',b=1), B((16,12,8),(16,8,30),'smoke',2), *[Cy(11,6,(x*27,y*24,11),'rub','X',1.4) for x in (-1,1) for y in (-1,1)], *[Cy(6,6.6,(x*27,y*24,11),'canvasw','X',.6) for x in (-1,1) for y in (-1,1)], *[Tu((s*21,24,22),(s*21,72,92),1.4,1.4,'steel',10) for s in (-1,1)], Tu((-22,72,92),(22,72,92),2,2,'rub',12), B((44,44,30),(0,50,36),'greenv',8,(-.35,0,0))]
@prop('lantern')
def _(): return [L([(0,0),(14,0),(14,2),(11,4),(0,4)],'smoke',4), *[Tu((x*9,y*9,4),(x*9,y*9,34),.8,.8,'smoke',6) for x in (-1,1) for y in (-1,1)], L([(0,4),(4.6,4),(4.6,17),(0,17)],'wax',20), S([(0,17),(1.6,19),(1.2,22),(0,25)],'flame',12), trn(L([(15,34),(15,35.4),(6,45),(5,48),(0,48)],'smoke',4),(0,0,0)), To(4,.8,(0,0,52),'smoke','Y',24,8)]
@prop('flamingo')
def _(): return [warp(S([(0,-15),(6,-13),(11,-6),(12,2),(9,11),(4,18),(0,21)],'flam',30,axis='Y'), lambda x,y,z: (x*.8,y,z+76*U+(y*.18))), Wire([(0,-10,80),(0,-20,86),(0,-25,97),(0,-20,107),(0,-22,116),(0,-29,119)],3.0,'flam',14,6), Ba(4.8,(0,-28,119),'flam',(.9,1.25,.95),18), Tu((0,-32,118),(0,-39,113),2.4,1.6,'canvasw',12), Tu((0,-38.6,113.6),(0,-40,109),1.7,.4,'smoke',10), *[Ba(.9,(s*4,-30,120.4),'smoke',n=8) for s in (-1,1)], *[Tu((s*3,2,68),(s*3,4,0),.9,.9,'steelr',8) for s in (-1,1)], *[trn(leaf(22,11,(0,0,0),(0,0,0),'flamd',.35),(.1,s*1.1,0),(s*7,-4,80)) for s in (-1,1)], L([(0,0),(13,0),(12,2.4),(0,3.4)],'moss',24)]
@prop('frog')
def _(): # stone frog, very pleased
    R = [warp(S([(0,0),(17,0),(20,5),(18,16),(12,26),(0,30)],'frog',36), lambda x,y,z: (x,y*1.1-z*.12,z)), Ba(14,(0,-9,31),'frog',(1.18,.9,.72),28), Ba(12,(0,-9,14),'canvasw',(1.0,.75,1),22)]
    for s in (-1,1): R += [Ba(5.4,(s*8.6,-11,41),'frog',n=20), Ba(3.6,(s*8.8,-14.4,42),'canvasw',n=16), Ba(1.9,(s*8.9,-17.2,42.2),'smoke',n=12), Ba(11,(s*17,4,9),'frog',(.7,1.25,.95),20), Ba(6,(s*16,-13,3),'frog',(1.1,1.5,.5),16), Wire([(s*12,-10,22),(s*15,-16,12),(s*11,-19,2)],3,'frog',12)]
    return R+[Wire([(-13,-17.4,29.6),(-7,-21.2,27.4),(0,-22.2,26.8),(7,-21.2,27.4),(13,-17.4,29.6)],.6,'smoke',6)]
@prop('haybale')
def _(): o = B((88,48,42),(0,0,21),'straw',4,seg=4); bpy.context.view_layer.objects.active = o; m = o.modifiers.new('s','SUBSURF'); m.subdivision_type = 'SIMPLE'; m.levels = 2; kit.mods(o); return [dimple(o,1.4,3.), *[B((1.4,49.6,43.6),(x,0,21),'redleat',.5) for x in (-24,24)], *[Tu((random.Random(i).uniform(-42,42),-23-random.Random(i+9).random()*2,random.Random(i+5).uniform(4,38)),(random.Random(i).uniform(-42,42)+5,-27,random.Random(i+5).uniform(4,38)+3),.3,.2,'straw',4) for i in range(26)]]
@prop('kennel')
def _(): return [B((62,2.4,52),(0,31,26),'hydr',.6), *[B((2.4,62,44),(s*31,0,24),'hydr',.6) for s in (-1,1)], cut(trn(prof([(-32*U,0),(32*U,0),(32*U,44*U),(0,74*U),(-32*U,44*U)],3*U,'hydr',.2*U),(0,0,PI/2),(0,-31,0)), cb((30*U,10*U,34*U),(0,-31*U,17*U),m='hydr'), cc(15*U,10*U,(0,-31*U,34*U),'Y',m='hydr')), *[trn(B((50,74,3),(0,0,0),'canvasw',.8),(0,s*.76,0),(s*17.6,0,60)) for s in (-1,1)], B((62,62,3),(0,0,1.5),'oak',.5), B((60,30,46),(0,14,24),'smoke',.3), B((26,1.4,8),(0,-33,56),'canvasw',.6), L([(0,0),(9,0),(11,6),(9.4,6),(8,2),(0,2)],'pblue',28)]
@prop('tricycle')
def _(): return [Cy(17,5,(0,-30,17),'rub','X',1.6,n=36), Cy(11,5.8,(0,-30,17),'canvasw','X',.8), *[Cy(11,5,(s*20,26,11),'rub','X',1.4) for s in (-1,1)], *[Cy(7,5.8,(s*20,26,11),'canvasw','X',.6) for s in (-1,1)], Tu((-20,26,11),(20,26,11),1.3,1.3,'steel',10), Wire([(0,-24,42),(0,-10,34),(0,8,26),(0,26,13)],2.6,'pred',14), Tu((0,-30,18),(0,-22,54),2,1.7,'pred',14), Wire([(-18,-14,56),(-14,-20,57),(0,-22,55),(14,-20,57),(18,-14,56)],1.4,'steel'), *[Tu((s*17,-16,56),(s*20,-8,55),2.2,2.2,'pyel',12) for s in (-1,1)], Tu((0,6,27),(0,8,38),1.6,1.6,'steel',10), sweep([[q*U for q in p] for p in ((0,20,41),(0,12,41),(0,2,39.6),(0,-4,38.6))],[9*U,10*U,5*U,3*U],[2*U,2.6*U,2.2*U,1.6*U],'smoke',(1,0,0),14,4), *[B((10,8,2),(s*9,-30+s*6,17+s*7),'smoke',.6) for s in (-1,1)]]
@prop('tent')
def _(): 
    w, d, h, t = 62, 78, 96, 1.2; R = [*[trn(B((t,d*2,112),(0,0,0),'tent',.3),(0,-s*.559,0),(s*30.6,0,48)) for s in (-1,1)], mesh('tb',[tuple(c*U for c in v) for v in ((-60,d-2,0),(60,d-2,0),(0,d-2,h),(-60,d-3,0),(60,d-3,0),(0,d-3,h))],[(0,1,2),(5,4,3)],'tentd'), B((118,d*2-4,1.4),(0,0,.7),'tentd',.3), Tu((0,-d-4,h-1),(0,d+4,h-1),1.6,1.6,'oakz',10)]
    for s in (-1,1): v = [(s*60,-d+2,0),(s*22,-d+2,0),(s*9,-d+2,54),(0,-d+2,h),(s*60,-d+3,0),(s*22,-d+3,0),(s*9,-d+3,54),(0,-d+3,h)]; R.append(mesh('tf',[tuple(c*U for c in q) for q in v],[(0,1,2,3),(7,6,5,4)],'canvasw')); 
    return R
@prop('boulder')
def _(): o = Ba(32,(0,0,19),'concd',(1.1,.9,.75),36); dimple(o,9.,.55); dimple(o,1.4,3.); warp(o, lambda x,y,z: (x,y,max(z,0))); return [o, dimple(Ba(12,(-9,-4,42),'moss',(1.5,1.2,.4),18),1.2,1.6)]
@prop('soilbag')
def _(): o = B((44,16,62),(0,0,31),'greenv',5,seg=4); m = o.modifiers.new('s','SUBSURF'); m.subdivision_type = 'SIMPLE'; m.levels = 2; kit.mods(o); warp(o, lambda x,y,z: (x*(1+.05*math.sin(z/U*.2)), y*(1.15-.5*(z/U/62)**3)+math.sin(x/U*.3)*.4*U, z)); return [trn(dimple(o,.8,1.6),(-.05,0,0)), flatlab((34,.5,46),(0,-9.7,32),'L_o_soilbag',(-.05,0,0)), B((42,1.4,5),(0,1,62),'greenv',.5,(-.05,0,0))]
P['gardenchair'] = lambda: [*[B((5.4,48,2.4),(x,0,43),'canvasw',.8) for x in (-21,-14,-7,0,7,14,21)], *[B((5.4,2.4,50),(x,26,70),'canvasw',.8,(-.18,0,0)) for x in (-21,-14,-7,0,7,14,21)], B((52,3,7),(0,30,94),'canvasw',1,(-.18,0,0)), *[B((5,5,62),(s*27,-20,31),'canvasw',1) for s in (-1,1)], *[B((5,5,64),(s*27,22,32),'canvasw',1) for s in (-1,1)], *[B((8,56,3),(s*27,0,63.5),'canvasw',1) for s in (-1,1)], B((54,3,6),(0,-22,39),'canvasw',.8)]
P['firepit'] = lambda: [*[dimple(trn(Ba(10,(0,0,0),'concd',(1.2,1,.85),14),(0,0,k),(math.cos(k*PI/5)*34,math.sin(k*PI/5)*34,8)),1.4,1.2) for k in range(10)], L([(0,0),(30,0),(24,4),(0,5)],'smoke',28), *[Tu((math.cos(a)*24,math.sin(a)*24,5),(math.cos(a)*3,math.sin(a)*3,30),4,3.2,'bark',12) for a in (0,1.26,2.5,3.8,5.0)]]
P['shovelbucket'] = lambda: [*KP['bucket'](), trn(join('sp',[Tu((0,0,26),(0,0,92),1.6,1.6,'oakz',12), B((20,2,26),(0,0,14),'steelr',.8), Tu((-7,0,93),(7,0,93),1.8,1.8,'oakz',12)]),(.18,.2,0),(3,2,2))]
@prop('spinner')
def _(): R = [Tu((0,0,0),(0,0,86),1.3,1.1,'canvasw',10), L([(0,0),(12,0),(11,2),(0,3)],'moss',24), Ba(2.4,(0,-3.6,86),'pyel',n=12)]; return R+[trn(o,(0,k*PI/3,0),(0,-2,86)) for k in range(6) for o in [mesh('sp',[tuple(c*U for c in v) for v in ((0,0,0),(13,-1,12),(10,-7,25),(-2,-1.5,24),(0,.5,0),(13,-.5,12),(10,-6.5,25),(-2,-1,24))],[(0,1,2,3),(7,6,5,4)],['pred','pyel','pblue','ppink','porange','pviol'][k])]]
