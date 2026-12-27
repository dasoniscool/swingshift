# Wowmart: a whole superstore with its car park.  blender -b --factory-startup -P tools/outside/mart.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from mart_kit import *; X, Z = 104, 90; T0 = time.time(); STR = []; SX0, SX1, SZ0, SZ1, H = -84, 52, -64, 8, 11.; BZ = -44; RY = 11.35
def rects(x0, x1, z0, z1, cut): # what is left of a rectangle with holes in it
    Xs = sorted({x0,x1,*[min(max(c[i],x0),x1) for c in cut for i in (0,1)]}); out = []
    for a, b in zip(Xs, Xs[1:]):
        z = z0
        for c in sorted([c for c in cut if c[0] < (a+b)/2 < c[1]], key=lambda c: c[2]):
            if c[2] > z: out.append((a,b,z,c[2]))
            z = max(z, c[3])
        if z < z1: out.append((a,b,z,z1))
    return out
def ceiling(x0, x1, z0, z1, y, m): quads([(x0,y,z0),(x1,y,z0),(x1,y,z1),(x0,y,z1)],[(0,1,2,3)],m)
def shell(k, q, h, m, inner, ops, t=.5, ih=None): # a building wall with openings (from, to, bottom, top, frame of the glass or None), seen from outside
    s = Side(k,*q); wall(s,0,h,m,[(*o[:4],None) for o in ops],0.,deep=t); wall(s,0,ih or h,inner,[(*o[:4],None) for o in ops],-t,t,s.W-t,.001,back=True); cuts = sorted({0,s.W,*[o[i] for o in ops for i in (0,1)]})
    for a, b in zip(cuts, cuts[1:]):
        o = next((o for o in ops if o[0] <= a+1e-4 and o[1] >= b-1e-4), None)
        if not o: s.solid(a,b,0,h,-t,0); continue
        if o[2] > .2: s.solid(a,b,0,o[2],-t,0)
        if o[3] < h: s.solid(a,b,o[3],h,-t,0)
    for o in ops:
        if len(o) > 4 and o[4]: s.quad(o[0],o[1],o[2],o[3],-t*.5,'pane',glass=True); s.solid(o[0],o[1],o[2],o[3],-t*.55,-t*.45); n = max(1,round((o[1]-o[0])/2.2)); [s.bx(o[0]+(o[1]-o[0])*i/n-.05,o[0]+(o[1]-o[0])*i/n+.05,o[2],o[3],-t*.6,-t*.4,o[4],0) for i in range(n+1)]; [s.bx(o[0],o[1],y-.05,y+.05,-t*.6,-t*.4,o[4],0) for y in (o[2]+.05,o[3]-.05)]
    return s
def part(x0, x1, z0, z1, h=H, m='wall1', y=F0): return bx(x0,x1,y,h,z0,z1,m,0) # an inner wall
def strip(x, z0, z1, y=9.7, e=1., top=None): # a row of light tubes along z
    bx(x-.16,x+.16,y,y+.16,z0,z1,'white',0,False); bx(x-.11,x+.11,y-.04,y,z0+.05,z1-.05,'glowW',0,False); n = max(1,round((z1-z0)/9)); L = (z1-z0)/n; [STR.append([x,round(y-.08,2),round(z0+(i+.5)*L,2),.3,round(L*.96,2),round(L*52*e,1)]) for i in range(n)]
    for i in range(int((z1-z0)/4)+1): zz = z0+.3+i*(z1-z0-.6)/max(1,int((z1-z0)/4)); rod((x,y+.16,zz),(x,top or H-.1,zz),.012,'steel',3)
materials(dict(glowW=('#fff8ea',9,1,0)))
# ── shell, floor, roof
SKY = [(-60,-52,-34,-29),(-30,-22,-34,-29),(0,8,-34,-29),(28,36,-24,-19)]; OPEN = {1,2}; HATCH = (24.4,34.2,-63.2,-59.2)
shell('s',(SX0,SX1,SZ0,SZ1),H+1.6,'stucco','wall1',[(3,13,1.0,4.2,'wallB'),(16,29,.9,4.4,'wallB'),(32,42,.0,5.2,None),(45,54,1.0,4.2,'wallB'),(58,68,1.0,4.2,'wallB'),(72,80,1.0,4.2,'wallB'),(84,91,1.0,4.2,'wallB'),(94,104,.0,5.2,None),(107,128,1.4,4.2,'wallB')],ih=H)
shell('n',(SX0,SX1,SZ0,SZ1),H+1.,'stuccoD','wallK',[(SX1-b,SX1-a,0,5.4,None) for a, b in ((-70,-63),(-58,-51),(-46,-39),(4,10))],ih=H)
shell('w',(SX0,SX1,SZ0,SZ1),H+1.,'stuccoD','wall1',[(3,8,0,4.6,None)],ih=H)
shell('e',(SX0,SX1,SZ0,SZ1),H+1.,'stuccoD','wall1',[(SZ1+12,SZ1+18.5,0,5.0,None)],ih=H) # u runs from the south end
for r in rects(SX0+.3,SX1-.3,SZ0+.3,SZ1-.3,SKY+[HATCH]): solid(r[0],r[1],H,RY,r[2],r[3]); ceiling(*r[:2],r[2],r[3],H,'deckC')
flat(SX0+.3,SX1-.3,SZ0+.3,SZ1-.3,RY,'roof',SKY+[HATCH])
for i, q in enumerate(SKY+[HATCH]): # frames of the openings
    x0,x1,z0,z1 = q; [bx(*b,'white',0) for b in ((x0-.2,x1+.2,H-.02,RY+.5,z0-.2,z0),(x0-.2,x1+.2,H-.02,RY+.5,z1,z1+.2),(x0-.2,x0,H-.02,RY+.5,z0,z1),(x1,x1+.2,H-.02,RY+.5,z0,z1))]
    if i < 4: 
        [bx(x0+(x1-x0)*j/3-.04,x0+(x1-x0)*j/3+.04,RY+.42,RY+.52,z0,z1,'steel',0,False) for j in range(1,3)]
        if i not in OPEN: quads([(x0,RY+.46,z1),(x1,RY+.46,z1),(x1,RY+.46,z0),(x0,RY+.46,z0)],[(0,1,2,3)],'pane',glass=True); solid(x0,x1,RY+.42,RY+.5,z0,z1)
PR = (-77.5,-55.6,-23,-5); flat(SX0+.3,SX1-.3,BZ,SZ1-.02,F0,'floorS',[PR,(-3.4,20.6,-38.4,-9.6)]); flat(*PR,F0,'floorB'); flat(-3.4,20.6,-38.4,-9.6,F0,'floorT'); flat(SX0+.3,SX1-.3,SZ0+.02,BZ,F0,'epoxy'); solid(SX0,SX1,-.5,F0,SZ0,SZ1)
for x in np.arange(SX0+4,SX1,6.8): # roof beams
    if any(q[0]-.2 < x < q[1]+.2 for q in SKY+[HATCH]): x += 0
    bx(x-.06,x+.06,H-.16,H-.04,SZ0+.6,SZ1-.6,'truss',0,False); bx(x-.05,x+.05,H-.95,H-.87,SZ0+.6,SZ1-.6,'truss',0,False); n = 40; quads([(x,H-(.16 if i%2 else .88),SZ0+.6+i*(SZ1-SZ0-1.2)/n) for i in range(n+1)]+[(x,H-(.16 if i%2 else .88)-.07,SZ0+.6+i*(SZ1-SZ0-1.2)/n+.05) for i in range(n+1)],[(i,i+1,i+n+2,i+n+1) for i in range(n)]+[(i+1,i,i+n+1,i+n+2) for i in range(n)],'truss')
for z in (-40.6,-10.4): # air ducts with vents
    rod((SX0+2,H-1.55,z),(SX1-2,H-1.55,z),.55,'duct',14); [rod((x,H-1.55,z),(x+.12,H-1.55,z),.60,'steel',14) for x in range(SX0+6,SX1-3,8)]; [bx(x-.7,x+.7,H-2.22,H-2.05,z-.4,z+.4,'white',0,False) for x in range(SX0+10,SX1-4,16)]
COLS = [(x,z) for x in (-57.4,-15,21.6) for z in (-40.9,-10.6)]+[(-79,-40.8),(-36,-10.6),(48.6,-29.4)]
for x, z in COLS: bx(x-.3,x+.3,F0,H,z-.3,z+.3,'white',0); bx(x-.36,x+.36,F0,F0+2.2,z-.36,z+.36,'wallB',0,False); bx(x-.36,x+.36,F0+2.2,F0+2.35,z-.36,z+.36,'wallY',0,False)
bx(SX0+.5,SX1-.5,6.6,7.5,BZ+.02,BZ+.06,'wallB',0,False); bx(SX0+.5,SX0+.55,6.6,7.5,BZ,SZ1-.6,'wallB',0,False); bx(SX1-.55,SX1-.5,6.6,7.5,BZ,SZ1-.6,'wallB',0,False)
# ── groceries
A = [-54+5.2*i for i in range(10)]; CW = [['bread'],['cereal'],['cans'],['pasta'],['snacks'],['spread','baking'],['coffee'],['soda'],['paper'],['laundry','clean']]; CE = [['cereal'],['cans'],['pasta'],['snacks'],['spread','baking'],['coffee','snacks'],['soda'],['paper'],['clean','laundry'],['beauty']]
for i, x in enumerate(A): gondola(x,-38.4,-13.6,CW[i],CE[i],3.05 if i < 9 else 2.6,.74,caps='sn',sign=('A1','A2','A3','A4','A5','A6','A7','A8','A9','B1')[i])
[strip(x+2.6,-42,-10.5) for x in A[:-1]]; [strip(x,-42,-10.5) for x in (-79.6,-70.3,-64.9,-58.4)]
print('groceries', len(OB), len(SOL), round(time.time()-T0))
for i, (x, a, b, sg_) in enumerate(((-73,['frozen'],['frozen'],'F1'),(-67.4,['frozen'],['frozen'],'F2'),(-61.8,['frozen'],['frozen'],'F3'))): freezer(x,-38.6,-26.0,a,b,sign=sg_)
cooler_('s',-83.2,-42.5,20,['meat'],'meat',col='white'); cooler_('s',-58.8,-42.5,19,['dairy'],'dairy',col='wallB'); cooler_('s',-39.4,-42.5,19,['dairy','soda','dairy'],None,col='wallB')
# milk stacked in open crates, pallets of drinks standing in the wide aisles
def pallet(x, z, w=1.7, d=1.5): [bx(x-w/2,x+w/2,F0+.13,F0+.19,z-d/2+i*d/6+.02,z-d/2+i*d/6+d/6-.04,'woodX',0,False) for i in range(6)]; [bx(x+q*(w/2-.1)-.08,x+q*(w/2-.1)+.08,F0,F0+.13,z-d/2,z+d/2,'woodZ',0,False) for q in (-1,0,1)]
def stackup(n, x, z, k='s', nx=2, nz=2, ny=4, tag='pr2'): # a pallet with goods on it
    p = PACK[n]; w, h, d = p['w']*S_, p['h']*S_, p['d']*S_; W, D = nx*(w+.02), nz*(d+.02); pallet(x,z,*( (W+.15,D+.15) if k in 'ns' else (D+.15,W+.15))); y = F0+.19; ux, uz, ox, oz = SIDE[k]
    for j in range(ny):
        for a in range(nx):
            for b in range(nz):
                if j == ny-1 and RS.random() < .4: continue
                u = (a+.5-nx/2)*(w+.02); e = (nz/2-b)*(d+.02); prod(n,k,x+ux*u+ox*e,y+j*h,z+uz*u+oz*e,0,True)
    hw, hd = (W/2,D/2) if k in 'ns' else (D/2,W/2); solid(x-hw,x+hw,F0,y+(ny-1)*h,z-hd,z+hd); surf('stk',y+ny*h if False else y+(ny-1)*h,x-hw,x+hw,z-hd,z+hd,.01) if False else None; board(tag,x,y+ny*h+.55,z,.5,k,True,.04,'white',None); rod((x,y+(ny-1)*h,z),(x,y+ny*h+.3,z),.02,'steel',4)
for q in (('colapack',-46.2,-10.8,'s',2,3,5,'pr1'),('water',-41,-10.8,'s',2,2,4,'pr5'),('paper',-30.6,-10.8,'s',2,2,3,'pr2'),('cookies',-25.4,-10.8,'s',4,4,3,'pr3'),('popcorn',-20.2,-10.8,'s',4,5,3,'pr6'),('diapers',-5,-10.6,'s',2,3,3,'pr5'),('towels',-10.2,-10.8,'s',2,3,4,'pr2'),('limepack',-51.4,-41,'s',2,3,4,'pr1'),('cocomoons',-35.8,-41,'s',4,5,3,'pr3'),('tissues',-20.2,-41,'s',3,5,5,'pr6'),('toaster',-9.6,-40.6,'s',3,3,3,'pr2'),('blocks',22.6,-10.6,'s',2,5,4,'pr1'),('dino',27,-10.6,'s',3,4,4,'pr3'),('tentbox',36.6,-10.6,'s',2,3,4,'pr5'),('storage',41.8,-10.6,'s',2,3,4,'pr2')): stackup(*q)
print('cold', len(OB), len(SOL), round(time.time()-T0))
# ── fruit and vegetables
FR = [('fRed',.115,1),('fGrn',.115,1),('fOrg',.125,1),('fYel',.105,1.2),('fLime',.09,1.25),('fPur',.085,1),('fBrn',.13,.8),('lettuce',.23,.85),('fRed',.09,.9),('fTan',.12,.75),('fGrn',.24,1.05),('t8',.11,1.2)]
def bin_(x0, x1, z0, z1, k, f): # a sloping tray
    m, r, sq = f; y0, y1 = F0+1.05, F0+1.6; along = 'z' if k in 'ns' else 'x'
    if k == 's': heap(x0+.08,x1-.08,z1-.1,z0+.1,y0,y1,r,m,sq,'z')
    if k == 'n': heap(x0+.08,x1-.08,z0+.1,z1-.1,y0,y1,r,m,sq,'z')
    if k == 'e': heap(x1-.1,x0+.1,z0+.08,z1-.08,y0,y1,r,m,sq,'x')
    if k == 'w': heap(x0+.1,x1-.1,z0+.08,z1-.08,y0,y1,r,m,sq,'x')
fi = 0
for zc in (-19.6,-14.4,-9.2): # three islands
    for xc in (-71.6,-61.6):
        L = 7.6; bx(xc-L/2,xc+L/2,F0,F0+.95,zc-1.45,zc+1.45,'woodX',.02); bx(xc-L/2,xc+L/2,F0+.9,F0+1.62,zc-.06,zc+.06,'darkX',0); [bx(xc+q*(L/2)-.05,xc+q*(L/2)+.05,F0+.9,F0+1.5,zc-1.45,zc+1.45,'darkZ',0,False) for q in (-1,1)]; [bx(xc-L/2,xc+L/2,F0+.9,F0+1.14,zc+q*1.42-.04,zc+q*1.42+.04,'darkX',0,False) for q in (-1,1)]; solid(xc-L/2,xc+L/2,F0+.9,F0+1.3,zc-1.45,zc+1.45)
        for i in range(4):
            a, b = xc-L/2+i*L/4, xc-L/2+(i+1)*L/4; [bx(a-.03,a+.03,F0+.9,F0+1.45,zc-1.42,zc+1.42,'darkZ',0,False)] if i else None
            for k, z0, z1 in (('s',zc+.08,zc+1.4),('n',zc-1.4,zc-.08)): 
                f = FR[fi%len(FR)]; fi += 1
                if fi%7 == 5: surf('prod',F0+1.3,a+.1,b-.1,z0+.05,z1-.05,1.2)
                else: bin_(a,b,z0,z1,k,f); face('pr%d'%(1+fi%6),k,(a+b)/2,F0+1.02,zc+(1.47 if k == 's' else -1.47),.24)
        rod((xc,F0+1.6,zc),(xc,F0+2.7,zc),.03,'steel',5); board(('pr1','pr3','pr6')[fi%3],xc,F0+3.0,zc,.62,'s')
cooler_('n',-56,-3.4,20,['meat','dairy'],None,2.6,1.2,'wallG') if False else None
strip(-71.6,-8,2,9.7); strip(-61.6,-8,2,9.7)
# ── deli and bakery on the west wall
def glasscase(x0, x1, z0, z1, m='wallN'): # a curved glass counter that looks to the east
    bx(x0,x1,F0,F0+1.05,z0,z1,m,.03); bx(x0,x0+.9,F0+1.05,F0+1.95,z0,z1,'counterT',0); bx(x0,x0+1.0,F0+1.95,F0+2.02,z0,z1,'counterT',0); bx(x0+.9,x1-.05,F0+1.05,F0+1.10,z0,z1,'steel',0,False); bx(x0+.9,x0+1.5,F0+1.48,F0+1.51,z0,z1,'pane',0,False); quads([(x1-.05,F0+1.08,z1),(x1-.05,F0+1.08,z0),(x1-.18,F0+1.65,z0),(x1-.18,F0+1.65,z1),(x0+1.0,F0+2.0,z0),(x0+1.0,F0+2.0,z1)],[(0,1,2,3),(3,2,4,5)],'pane',glass=True); solid(x0+.9,x1,F0+1.05,F0+2.0,z0,z1); [quads([(x0+.9,F0+1.08,z),(x1-.05,F0+1.08,z),(x1-.18,F0+1.65,z),(x0+1.0,F0+2.0,z)][::d],[(0,1,2,3)],'pane',glass=True) for z, d in ((z1-.01,1),(z0+.01,-1))]; bx(x0+1.0,x0+1.06,F0+1.88,F0+1.93,z0+.1,z1-.1,'glowW',0,False); [bx(x0+.9,x1-.04,F0+1.05,F0+1.12,z-.03,z+.03,'chrome',0,False) for z in (z0+.03,z1-.03)]
glasscase(-80.2,-77.8,-24,-12.6,'wallN'); glasscase(-80.2,-77.8,-38.4,-29.6,'darkY')
for i in range(13): # hams, cheeses, salads
    z = -23.4+i*.86; k = i%4
    if k == 0: [sphere(.24,-78.6+q*.42,F0+1.32,z+q*.05,('fRed','t7','fTan')[(i+q)%3],(1.25,.8,.95),12) for q in (0,1)]
    elif k == 1: [turned([(0,0),(.27,0),(.27,.26),(0,.26)],-78.8+q*.55,F0+1.10,z,('fYel','fOrg')[q],16) for q in (0,1)]
    else: [(turned([(0,.02),(.20,.02),(.28,.16),(.30,.16),(.20,0)],-78.8+q*.5,F0+1.10,z,'white',14), sphere(.22,-78.8+q*.5,F0+1.16,z,('lettuce','frost','fOrg','fRed')[(i+q)%4],(1,.5,1),10)) for q in (0,1)]
for i in range(9): # cakes and buns
    z = -37.8+i*.98; m = ('t7','white','breadX','fTan')[i%4]
    if i%2 == 0: turned([(0,0),(.36,0),(.36,.32),(.30,.36),(0,.36)],-78.6,F0+1.12,z,m,20); [sphere(.05,-78.6+math.cos(a)*.27,F0+1.50,z+math.sin(a)*.27,'fRed',(1,1,1),6) for a in np.arange(0,6.2,.9)]
    else: [sphere(.13,-78.95+q*.32,F0+1.18,z+w*.28-.14,'breadX',(1.1,.7,1),8) for q in range(3) for w in range(2)]
face('deli','e',-83.42,5.4,-18.3,1.2); face('bakery','e',-83.42,5.4,-34,1.2); face('menu3','e',-83.44,3.7,-15.6,1.9); face('ps3','e',-83.44,3.6,-22.4,2.0)
bx(-83.5,-82.3,F0,F0+1.1,-24,-12.6,'steel',.02); bx(-83.4,-82.4,F0+1.1,F0+2.3,-20.6,-18.6,'black',.03); quads([(-82.38,F0+1.2,-18.8),(-82.38,F0+1.2,-20.4),(-82.38,F0+2.2,-20.4),(-82.38,F0+2.2,-18.8)],[(0,1,2,3)],'lit'); [sphere(.2,-82.6,F0+1.5+(i//3)*.44,-20.1+(i%3)*.5,'breadX',(1,.8,1.1),10) for i in range(6)]
[(bx(-83.4,-82.0,F0,F0+3.6,z,z+2.0,'steel',.04), [quads([(-81.98,F0+y,z+1.75),(-81.98,F0+y,z+.25),(-81.98,F0+y+1.2,z+.25),(-81.98,F0+y+1.2,z+1.75)],[(0,1,2,3)],'lit') for y in (.5,2.0)]) for z in (-38,-35.6)]; bx(-83.4,-82.2,F0,F0+1.1,-33,-29.8,'darkY',.02); surf('deliback',F0+1.1,-83.3,-82.3,-32.8,-30,2)
def loaves(x, z, k='e', n=4): # a bakery rack with loaves
    ux, uz, ox, oz = SIDE[k]; w, d = (1.6,.8) if ux else (.8,1.6); [bx(x-w/2,x+w/2,F0+.4+i*.62,F0+.45+i*.62,z-d/2,z+d/2,'woodX',0) for i in range(n)]; [bx(x+a*(w/2-.03)-.03,x+a*(w/2-.03)+.03,F0,F0+.4+n*.62,z+b*(d/2-.03)-.03,z+b*(d/2-.03)+.03,'darkY',0,False) for a in (-1,1) for b in (-1,1)]
    for i in range(n): 
        if RS.random() < .25: surf('bake',F0+.45+i*.62,x-w/2+.05,x+w/2-.05,z-d/2+.05,z+d/2-.05,.55); continue
        [sphere(.17,x+ux*u+ox*.05,F0+.56+i*.62,z+uz*u+oz*.05,('breadX','fTan')[i%2],(1.9,.75,.8) if not ux else (.8,.75,1.9),9) for u in (-.55,-.18,.19,.56)]
[loaves(-76.2+i*0,z,'e') for i, z in enumerate((-29.4,-31.4,-37.6))]; [table(-75.8,z,1.8,1.8,1.1,'wood2',False) for z in (-34.6,)]; surf('baket',F0+1.1,-76.6,-75,-35.4,-33.8,1.4)
print('fresh', len(OB), len(SOL), round(time.time()-T0))
# ── clothes and shoes
[roundrack(x,z,k) for x, z, k in ((.4,-14,'tee'),(4.6,-13.4,'hood'),(.6,-19.4,'dress'),(5,-19,'tee'),(.4,-25,'hood'),(16.6,-14,'tee'),(17,-19.6,'dress'),(12.4,-24.6,'tee'),(17.4,-25.4,'hood'),(5.2,-31.6,'tee'))]
[rail(x,z,L,k,kd) for x, z, L, k, kd in ((9.6,-13.2,3.4,'z','pants'),(12.4,-14.6,3.4,'z','pants'),(9,-20,3.2,'z','tee'),(12.6,-19.4,3.2,'z','dress'),(.2,-30.6,3.4,'x','pants'),(11,-31.4,3.2,'x','hood'),(16.4,-31,3.4,'x','tee'))]
[table(x,z,3.0,1.9) for x, z in ((5.2,-24.8),(8.8,-26.4),(.4,-35.4),(12,-35.8))]
def shoeshelf(x, z0, z1): # low double shelf with shoes and boxes
    bx(x-.62,x+.62,F0,F0+.16,z0,z1,'kick',0); bx(x-.05,x+.05,F0,F0+2.0,z0,z1,'peg',0)
    for y in (.2,.86,1.5):
        bx(x-.62,x+.62,F0+y-.04,F0+y,z0,z1,'shelf',0); z = z0+.3
        while z < z1-.3:
            for s in (-1,1):
                if y > 1.4 or RS.random() < .4: c = RS.choice(TC); [(o := rbox((.42,.17,.13),c,.05), setattr(o,'location',g(x+s*.36,F0+y+.08,z+q*.09)), OB.append(o), bx(x+s*.36-.23,x+s*.36+.23,F0+y,F0+y+.045,z+q*.09-.07,z+q*.09+.07,'white',0,False), (h := rbox((.18,.16,.13),c,.04), setattr(h,'location',g(x+s*.27,F0+y+.2,z+q*.09)), OB.append(h))) for q in (-1,1)]
                else: [bx(x+s*.12,x+s*.58,F0+y+i*.17,F0+y+i*.17+.16,z-.24,z+.24,('fTan','t2','fRed','t3')[RS.randrange(4)],0,False) for i in range(3)]
            z += .56
[shoeshelf(x,-43,-39.4) for x in (.2,4,7.8,11.6,15.4)]; face('shoes','s',8,5.3,BZ+.07,1.3); [bx(x-1.2,x+1.2,F0,F0+.62,-37.9,-37.2,'t4',.1) for x in (5.9,13.5)]
for x in (17.9,20.1): bx(x-.1,x+.1,F0,F0+3.4,-43.9,-41.2,'wall1',0) if False else None
face('apparel','s',4.4,7.05,BZ+.08,.78); [board(n,x,5.6,z,1.7,'s',True,.06,'white',9.6) for n, x, z in (('ps6',2.6,-16.6),('apparel',8.6,-10.4),('ps6',14.6,-22))]
[strip(x,-42,-10.5) for x in (-2.4,4,10.4,16.8)]
# ── the other half: toys, sport, home, tools, cars
B = [24.4,29.6,34.8,40.0,45.2]; [gondola(x,-28.4,-13.6,a,b,2.9,.74,caps='sn',sign=s) for x, a, b, s in zip(B,(['home'],['toys'],['sport','toys'],['home'],['hard']),(['toys'],['sport','toys'],['home'],['hard'],['auto']),('T1','S1','H1','K1','K2'))]; [strip(x+2.6,-30,-10.5) for x in B]; strip(21.8,-42,-10.5)
wallbay('w',51.4,-28.6,8.6,['auto','hard'],4.4); face('automotive','w',51.42,5.5,-24.4,1.0)
[board(n,x,8.0,-11.2,1.15,'s',True,.12,'white',10.8) for n, x in (('market',-60),('seasonal',-36),('home',-10),('toys',25),('hardware',42))]; [board(n,x,8.0,-41.4,1.0,'s',True,.12,'white',10.8) for n, x in (('frozen',-68),('sport',36))]; board('produce',-66.5,7.0,-4.6,1.3,'s',True,.12,'white',10.8)
# electronics: a wall of televisions, glass counters
for i in range(5):
    for j in range(2): x = 22.7+i*2.9; y = 2.6+j*1.75; bx(x-1.32,x+1.32,y-.78,y+.78,BZ+.1,BZ+.24,'black',.03,False); face('tv%d'%(1+(i*3+j*4+i//3)%7),'s',x,y,BZ+.255,1.42,2.5,'screen')
solid(21.2,35.8,1.7,5.2,BZ,BZ+.26); bx(21.2,35.8,F0,F0+1.1,BZ+.02,BZ+.9,'black',.02); surf('tvs',F0+1.1,21.4,35.6,BZ+.3,BZ+.85,.55); face('electronics','s',28.6,6.15,BZ+.09,.95)
gondola(25,-39.6,-32.4,['elec'],['elec'],2.5,.72,caps='s'); gondola(33,-39.6,-32.4,['elec'],['elec'],2.5,.72,caps='s')
bx(27.6,30.4,F0,F0+.9,-37.4,-33.4,'wallN',.03); quads([(27.6,F0+.9,-33.4),(30.4,F0+.9,-33.4),(30.4,F0+1.5,-33.4),(27.6,F0+1.5,-33.4)],[(0,1,2,3)],'pane',glass=True); bx(27.6,30.4,F0+1.46,F0+1.52,-37.4,-33.4,'chrome',0); solid(27.6,30.4,F0,F0+1.5,-37.4,-33.4); surf('elt',F0+1.52,27.8,30.2,-37.2,-33.6,1.5); board('ps4',29,5.6,-35.4,1.9,'s',True,.06,'white',9.6)
[strip(x,-42,-31) for x in (27,31.6,37.4,42.4,47.6)]
# pets: tanks full of fish along the wall
gondola(40.6,-40.4,-32.4,['pet'],['pet'],2.6,.74,caps='s',sign='P1'); face('pets','w',51.42,5.6,-37,1.1)
for i in range(4):
    for j in range(2):
        z0 = -43.2+i*2.7; y = F0+.95+j*1.35; bx(50.3,51.5,y-.12,y,z0,z0+2.5,'black',0); bx(50.3,51.5,y+1.05,y+1.18,z0,z0+2.5,'black',0); face('tv4','w',50.36,y+.52,z0+1.25,1.04,2.46,'screen'); bx(50.4,51.5,y,y+1.05,z0,z0+2.5,'fridge',0)
bx(50.3,51.5,F0,F0+.83,-43.2,-32.5,'fridge',0)
PEN = (44.2,48.6,-39.6,-34.4); bx(*PEN[:2],F0,F0+.12,*PEN[2:],'fTan',0); [bx(a,b,F0,F0+.95,c,d,'woodX',.02) for a, b, c, d in ((PEN[0]-.1,PEN[1]+.1,PEN[2]-.1,PEN[2]),(PEN[0]-.1,PEN[1]+.1,PEN[3],PEN[3]+.1))]; [bx(a,b,F0,F0+.95,PEN[2],PEN[3],'woodZ',.02) for a, b in ((PEN[0]-.1,PEN[0]),(PEN[1],PEN[1]+.1))]; surf('turtles',F0+.12,PEN[0]+.1,PEN[1]-.1,PEN[2]+.1,PEN[3]-.1,1.4); board('ps2',46.4,4.8,-37,1.9,'s',True,.06,'white',9.6)
for x, z in ((46,-38),(47.6,-35.6)): sphere(.5,x,F0+.2,z,'stoneD',(1.3,.7,1),10)
print('departments', len(OB), len(SOL), round(time.time()-T0))
# ── tills
def till(x, n): # one staffed lane: the belt runs from north to south
    bx(x-.62,x+.62,F0,F0+1.28,-8.4,-2.2,'wallN',.03); bx(x-.66,x+.66,F0+1.28,F0+1.36,-8.5,-2.1,'steel',0); bx(x-.46,x+.46,F0+1.36,F0+1.385,-8.2,-5.0,'rub',0,False); bx(x-.40,x+.40,F0+1.36,F0+1.375,-4.6,-4.1,'black',0,False); surf('belt',F0+1.39,x-.45,x+.45,-8.1,-5.3,1.2)
    rod((x-.5,F0+1.36,-4.4),(x-.5,F0+2.0,-4.4),.04,'black',6); bx(x-.80,x-.2,F0+1.95,F0+2.4,-4.5,-4.4,'black',.02,False); face('register','s',x-.5,F0+2.18,-4.39,.38,.54,'screen'); bx(x+.1,x+.5,F0+1.36,F0+1.7,-3.9,-3.5,'black',.03,False)
    turned([(0,0),(.55,0),(.55,.06),(0,.06)],x,F0+1.37,-2.75,'chrome',18); [rod((x+math.cos(a)*.5,F0+1.4,-2.75+math.sin(a)*.5),(x+math.cos(a)*.5,F0+2.2,-2.75+math.sin(a)*.5),.02,'chrome',4) for a in (.5,2.6,4.7)]; [cloth('pants',x+math.cos(a)*.42,F0+2.1,-2.75+math.sin(a)*.42,a,'frost',.8,.03) for a in (1.6,3.6,5.7)]
    rod((x-.5,F0+1.36,-5.0),(x-.5,F0+4.1,-5.0),.035,'chrome',6); on = n%3 != 2; bx(x-.86,x-.14,F0+4.1,F0+4.8,-5.24,-4.76,'glowW' if on else 'cSilver',0,False); [face('lane%d'%n,k,x-.5,F0+4.45,-5+q*.245,.64,.64,'screen' if on else 'sign') for k, q in (('s',1),('n',-1))]
    X_ = x+1.9 # sweets and magazines opposite
    if n < 10: bx(X_-.32,X_+.32,F0,F0+1.9,-8.2,-5.0,'peg',.02); [(bx(X_-.5,X_+.5,F0+y-.04,F0+y,-8.2,-5.0,'shelf',0), row(BYCAT['snacks'][8:]+['jerky','gummies','granola','energy','batteries','cards'],'w',X_-.5,-8.15,3.1,F0+y,.2,.01,.05,'till',.1,.6), row(['gummies','granola','cards','jerky','bandage'],'e',X_+.5,-5.05,3.1,F0+y,.2,.01,.05,'till',.1,.6)) for y in (.3,.85)]; [face('mags',k,X_+q*.33,F0+1.6,-6.6,.62,None) for k, q in (('w',-1),('e',1))]
[till(-37.4+i*4.2,i+1) for i in range(10)]
def selfco(x0, z0, nx, names=True): # a pen with self checkouts, back to back
    w = nx*2.5; [(bx(a,b,F0,F0+.95,c,d,'wallB',.02), bx(a,b,F0+.95,F0+1.02,c,d,'chrome',0,False)) for a, b, c, d in ((x0-.1,x0,z0,z0+6.4),(x0+w+3,x0+w+3.1,z0,z0+6.4))]
    for j, (zz, k, q) in enumerate(((z0+1.0,'s',1),(z0+5.4,'n',-1))):
        for i in range(nx):
            x = x0+2.75+i*2.5; bx(x-.5,x+.5,F0,F0+1.2,zz-.35,zz+.35,'cSilver',.04); bx(x-.42,x+.42,F0+1.2,F0+2.3,zz-.24*q-.08,zz-.24*q+.08,'wallN',.03); face('selfscreen',k,x,F0+1.86,zz-.24*q+.09*q,.62,.76,'screen'); bx(x-.3,x+.3,F0+1.2,F0+1.23,zz-.1,zz+.3 if q > 0 else zz+.1,'black',0,False); bx(x+.55,x+1.35,F0,F0+.82,zz-.35,zz+.35,'steel',.03); surf('bag',F0+.82,x+.58,x+1.32,zz-.33,zz+.33,1.3); [rod((x+.6+q2*.7,F0+.82,zz-.3*q),(x+.6+q2*.7,F0+1.5,zz-.3*q),.02,'chrome',4) for q2 in (0,1)]; rod((x-.3,F0+2.3,zz-.24*q),(x-.3,F0+3.1,zz-.24*q),.025,'chrome',5); bx(x-.38,x-.22,F0+3.1,F0+3.34,zz-.24*q-.08,zz-.24*q+.08,'tG' if False else 'glowG',0,False)
    board('selfco',x0+w/2+1.5,4.9,z0+3.2,1.0,'s',True,.12,'white',9.6)
materials(dict(glowG=('#38e060',9,1,0))); selfco(-72.4,-7.8,4); selfco(24.4,-7.8,4)
[strip(x,-9.6,.4,8.8) for x in range(-50,22,6)]; [strip(x,-9.6,.4,8.8) for x in (26,31,36,42,47)]
gondola(43.4,-8.4,-2.6,['health'],['health','beauty'],2.2,.6,caps='n',sign='B2'); gondola(48,-8.4,-2.6,['health','baby'],['baby'],2.2,.6,caps='n')
print('tills', len(OB), len(SOL), round(time.time()-T0))
# ── the strip of little shops behind the front wall
V1, V2 = (-53,-41), (9,21); EDGE = [-84,-70,-53,-41,-28,-14,-2,9,21,46,52]
bx(SX0+.5,SX1-.5,5.2,H,.8,1.2,'wall1',0); bx(SX0+.5,SX1-.5,5.2,5.35,.75,1.25,'wallY',0,False)
for x in EDGE[1:-1]: part(x-.15,x+.15,.8,7.6,5.4 if x not in (-53,-41,9,21) else 5.4)
for r in rects(SX0+.5,SX1-.5,1.2,7.5,[]): ceiling(*r,5.3,'white'); solid(r[0],r[1],5.3,5.42,r[2],r[3]); flat(*r,5.43,'roof')
for a, b, n in zip(EDGE, EDGE[1:], ('restroom','snackbar',None,'hair','service','ps4','optic',None,'pharmacy',None)):
    if n and n != 'ps4': face(n,'n',(a+b)/2,6.3,.79,1.05 if n != 'pharmacy' else 1.3)
    if b-a > 8: [STR.append([(a+b)/2,5.2,4.3,(b-a)*.6,2.4,210]), bx((a+b)/2-(b-a)*.3,(a+b)/2+(b-a)*.3,5.26,5.29,3.7,4.9,'glowW',0,False)]
for n, x in (('exit',-47),('exit',15)): face(n,'n',x,6.2,.79,1.0); face('greet','n',x-3.8,6.2,.79,.9)
# restrooms: a tiled wall with two doors, drinks machines
part(-83.4,-70.2,3.0,3.3,5.3,'tileW'); [(bx(x-.9,x+.9,F0,F0+3.7,2.92,3.0,'wallB',0), face('restroom','n',x,F0+4.2,2.9,.5)) for x in (-80,-75.4)]
# the snack bar
bx(-68.6,-55,F0,F0+1.35,4.4,5.2,'vinyl',.03); bx(-68.8,-54.8,F0+1.35,F0+1.44,4.2,5.3,'steel',0); surf('snackc',F0+1.44,-68.4,-55.2,4.3,5.1,1.5); [face(n,'n',x,4.4,7.38,1.5,None,'screen') for n, x in (('menu1',-64.6),('menu2',-61.6),('menu1',-58.6))]; bx(-69,-54.6,F0,F0+1.2,6.8,7.5,'steel',.03); surf('snackb',F0+1.2,-68.6,-55,6.9,7.4,2)
for i, x in enumerate((-67.4,-64.2,-61,-57.8)): turned([(0,0),(.4,0),(.38,.05),(.06,.1),(.06,1.1),(0,1.1)],x,F0,2.4,'chrome',14); bx(x-.8,x+.8,F0+1.1,F0+1.18,1.7,3.1,'cream',.04); surf('snackt',F0+1.18,x-.7,x+.7,1.8,3.0,1.2); [bx(x+q*1.15-.3,x+q*1.15+.3,F0+.55,F0+.68,1.9,2.9,'vinyl',.05) for q in (-1,1)] if i%2 else [ (bx(x+q*1.2-.28,x+q*1.2+.28,F0,F0+.68,1.6,3.2,'vinyl',.05), bx(x+q*1.42-.09,x+q*1.42+.09,F0+.6,F0+1.8,1.6,3.2,'vinyl',.05)) for q in (-1,1)]
# hair
for x in (-38,-34.6,-31.2): bx(x-1.2,x+1.2,F0+1.6,F0+3.6,7.3,7.45,'cSilver',.02,False); bx(x-1.1,x+1.1,F0+1.7,F0+3.5,7.26,7.31,'pane',0,False); bx(x-1.2,x+1.2,F0,F0+1.15,6.8,7.5,'white',.03); surf('hairt',F0+1.15,x-1.1,x+1.1,6.85,7.2,1); turned([(0,0),(.5,0),(.48,.08),(.1,.14),(.1,.7),(0,.7)],x,F0,5.0,'chrome',16); bx(x-.5,x+.5,F0+.7,F0+.95,4.5,5.5,'t4',.1); bx(x-.5,x+.5,F0+.9,F0+2.0,4.4,4.62,'t4',.1)
bx(-40.4,-38,F0,F0+1.3,1.4,2.4,'pink',.04); surf('hairc',F0+1.3,-40.2,-38.2,1.5,2.3,1.2)
# customer service
bx(-27,-17.6,F0,F0+1.35,2.6,3.6,'wallB',.03); bx(-27.1,-17.5,F0+1.35,F0+1.43,2.5,3.7,'counterT',0); surf('srv',F0+1.43,-26.8,-17.8,2.6,3.6,1.6); wallbay('n',-15,7.4,12,['elec','home','toys'],3.6,.7); [bx(x-.3,x+.3,F0+1.43,F0+1.9,2.8,2.9,'black',.02,False) for x in (-24.6,-20)]
# arcade corner: carpet, ride-ons and claw machines are props
flat(-13.8,-2.2,1.3,7.4,F0+.012,'t8'); surf('arcade',F0+.012,-13.4,-2.6,1.8,7.2,5.2); face('ps4','n',-10.6,3.3,7.38,2.4); face('ps1','n',-5.4,3.3,7.38,2.4); face('layaway','n',-8,6.3,.79,1.05)
# vision center
wallbay('n',8.4,7.4,9.6,['health'],3.2,.5); bx(-.6,3.4,F0,F0+1.3,3.0,3.8,'teal',.03); surf('optc',F0+1.3,-.5,3.3,3.05,3.75,1.2); bx(5.4,7.4,F0+1.9,F0+3.6,.95,1.05,'white',0,False) if False else None
# pharmacy
bx(23,44,F0,F0+1.5,3.4,4.2,'white',.03); bx(22.9,44.1,F0+1.5,F0+1.58,3.3,4.3,'wallB',0); surf('phc',F0+1.58,23.2,43.8,3.4,4.2,1.5); wallbay('n',45.4,7.4,23,['health','beauty','health'],3.9,.6); [bx(x-.04,x+.04,F0+1.58,F0+3.4,3.7,3.8,'chrome',0,False) for x in (27,31,35,39)]
# entrances: rows of carts, posters, floor mats, gliding doors that stand open
for x0, x1 in (V1,V2):
    flat(x0+1.6,x1-1.6,1.4,7.6,F0+.01,'t4'); [face(n,k,x,3.2,z,2.2) for n, k, x, z in (('ps7','e',x0+.17,3),('ps5','w',x1-.17,3),('ps8','e',x0+.17,6),('ps6','w',x1-.17,6))]
    for xx in (x0+1.05,x1-1.05): [quads([(xx+q,F0+.1,z),(xx+q+.9 if False else xx+q,F0+4.6,z),(xx+q,F0+4.6,z+.01),(xx+q,F0+.1,z+.01)],[(0,1,2,3)],'pane',glass=True) for q, z in ()]; 
    s = Side('s',SX0,SX1,SZ0,SZ1); [s.bx(a-SX0,b-SX0,F0,4.9,-.35,-.2,'wallB',0) for a, b in ((x0+1,x0+1.25),(x1-1.25,x1-1))]; s.bx(x0+1-SX0,x1-1-SX0,4.7,5.2,-.4,-.15,'wallB',0,True)
    surf('vest',F0,x0+.4,x0+2.4,1.6,7.2,4); surf('vest',F0,x1-2.4,x1-.4,1.6,7.2,4); solid(x0+1,x1-1,F0+0.0,F0+.001,1,7) if False else None
print('strip', len(OB), len(SOL), round(time.time()-T0))
# ── stock room
OPS = [(-62.6,-59.6),(-14,-7.6),(17.4,20.6)]; xs = [SX0+.5,*[v for o in OPS for v in o],SX1-.5]
for a, b in zip(xs[::2],xs[1::2]): bx(a,b,F0,H,BZ-.2,BZ,'wall1',0)
for a, b in OPS: bx(a,b,5.0,H,BZ-.2,BZ,'wall1',0); face('employees','s',(a+b)/2,5.4,BZ+.03,.6); [(bx(x-.08,x+.08,F0,5.0,BZ-.28,BZ+.08,'steel',0)) for x in (a,b)]; [tb(((a if q < 0 else b)-q*.10,F0+2.0,BZ+(.9 if b-a > 4 else .7)),(.08,4.0,1.7 if b-a > 4 else 1.3),(0,q*.12,0),'cSilver',.0,False) for q in (-1,1)]
def cartons(x0, x1, z0, z1, y, h): # boxes piled inside a space
    x = x0+.05
    while x < x1-.5:
        w = min(RS.uniform(.8,1.5), x1-x); z = z0
        while z < z1-.5:
            d = min(RS.uniform(.8,1.3), z1-z); yy = y; t = RS.choice(('cartonW','cartonK'))
            while yy < y+h-.4 and RS.random() < .85: hh = min(RS.uniform(.55,.95), y+h-yy); bx(x+.03,x+w-.03,yy,yy+hh-.01,z+.03,z+d-.03,'fTan',0,True); [face(t,k,x+w/2,yy+hh/2,zz,hh-.02,w-.07) for k, zz in (('s',z+d-.026),('n',z+.026))]; yy += hh
            z += d
        x += w
def racking(x0, x1, z, n, ys=(0,2.9,5.7)): # tall pallet shelving
    L = (x1-x0)/n
    for i in range(n+1): x = x0+i*L; [bx(x-.08,x+.08,F0,F0+8.2,z+q-.08,z+q+.08,'rackB',0,True) for q in (-.85,.85)]; [rod((x,F0+.3+j*1.6,z-.85),(x,F0+1.8+j*1.6,z+.85),.03,'rackB',4) for j in range(5)]
    for y in ys[1:]: [bx(x0,x1,F0+y-.16,F0+y,z+q-.05,z+q+.05,'rackY',0,False) for q in (-.85,.85)]; bx(x0,x1,F0+y-.05,F0+y,z-.8,z+.8,'woodX',0,True)
    for y in ys:
        for i in range(n):
            r = RS.random(); a, b = x0+i*L+.2, x0+(i+1)*L-.2
            if r < .22: surf('rack',F0+y,a,b,z-.7,z+.7,2.5)
            elif r < .40: bx(a+.1,b-.1,F0+y+.15,F0+y+1.7,z-.65,z+.65,'wrap',.05); [bx(a+.08,b-.08,F0+y+.15+j*.5,F0+y+.18+j*.5,z-.67,z+.67,RS.choice(('t2','t1','t5')),0,False) for j in range(4)]
            else: cartons(a,b,z-.65,z+.65,F0+y+.02,RS.uniform(1.0,2.3))
racking(-37,-1,-47.6,9); racking(-34,-1,-53.4,8); racking(-82,-66,-47.6,4); racking(11,21,-61.6 if False else -53.4,3); racking(26,50,-47.6,6)
for x, z in ((-60,-56),(-49,-52),(-22,-58.4),(-72,-55),(2,-58)): pallet(x,z); cartons(x-.8,x+.8,z-.7,z+.7,F0+.2,1.6)
surf('stock1',F0,-80,-40,-60,-50.5); surf('stock2',F0,-36,8,-61.6,-56); surf('stock3',F0,-82,14,-51,-49.6); surf('stock4',F0,24,50,-57.6,-50)
part(35.4,35.7,-63.5,-57.6,4.6,'wall1'); part(35.4,45,-57.8,-57.5,4.6,'wall1'); ceiling(35.4,51.5,-63.5,-57.5,4.55,'white'); bx(35.4,51.5,4.6,4.75,-63.5,-57.5,'wall1',0); STR.append([43.5,4.4,-60.5,5,2,170]); surf('stocktop',4.75,36,51,-63,-58,5); flat(35.8,51.4,-63.4,-57.8,F0+.01,'checkB') if False else None
bx(36,41,F0,F0+1.2,-63.4,-62.4,'teal',.03); surf('brk',F0+1.2,36.1,40.9,-63.3,-62.5,1.8); [(turned([(0,0),(.5,0),(.48,.05),(.07,.1),(.07,1.1),(0,1.1)],x,F0,-60.4,'chrome',14), turned([(0,0),(1.0,0),(1.0,.08),(0,.08)],x,F0+1.1,-60.4,'cream',24), solid(x-.8,x+.8,F0,F0+1.18,-61.2,-59.6), surf('brkt',F0+1.18,x-.7,x+.7,-61.1,-59.7,1.2)) for x in (42.4,47.6)]; surf('brkf',F0,37,51,-61.8,-58.2,3)
bx(-8+20,14.6,F0,F0+4.4,-63.4,-61.2,'cone',.05) if False else None; bx(-3,.4,F0,F0+4.6,-63.4,-61.4,'wallG',.05); bx(-2.6,0,F0+.6,F0+2.4,-61.42,-61.36,'fridge',0,False); face('bale','s',-1.3,F0+1.5,-61.34,1.6,2.4)
ramp(13.6,31.4,F0,RY,-62.8,-60.4,'steel'); bx(31.2,34.2,RY-.3,RY,-63.2,-59.2,'steel',0); 
[strip(x,-62.5,-45.5,9.4,.8) for x in range(-80,50,9)]; [face('ps7','s',x,3.4,BZ-.0-19.45,2.0) for x in (-34,-12)]
for a, b in ((-70,-63),(-58,-51),(-46,-39)): [bx(x-.25,x+.25,F0,F0+3,-63.45,-63.0,'safety',0) for x in (a-.3,b+.3)]; bx(a,b,5.5,6.1,-63.5,-63.0,'cSilver',.05,False); face('truckbay','s',(a+b)/2,6.8,-63.46,.7)
print('stock', len(OB), len(SOL), round(time.time()-T0))
# floor space for props
for q in (('main1',-76,-54,-4.4,.4),('main2',-40,6,-1.4,.6),('main3',23,48,-.8,3.0),('cross1',-54,-22,-12.6,-9.2),('cross2',-3,46,-12.4,-9.2),('cross3',-80,-16,-41.2,-39.6),('cross4',22,50,-31.4,-29.6),('cloth1',-2.4,19.6,-37,-11),('prodf',-77,-56,-22.4,-6),('petf',37.4,50,-43,-31),('elecf',21.4,36,-42.6,-31),('froz',-77,-57,-26,-23.4),('vests',-52,-42,-1,1),('garw',47,51,-19,-11),('deli',-77.4,-74.8,-24,-6)): surf(q[0],F0,*q[1:])
[surf('aisle',F0,x+1.1,x+4.1,-37.6,-14.6) for x in A[:-1]+B[:-1]]; [surf('aisle',F0,x,x+2.8,-38,-26.6) for x in (-71.6,-66)]
exec(compile(open(HERE+'/mart_out.py',encoding='utf8').read(),'mart_out.py','exec'))
