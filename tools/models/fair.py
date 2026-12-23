# The Fairground: a train to ride, a wheel that turns, cannons for people, and everything else that map plays with.
# Sizes are metres in the game. +Y is forward for the train and the cannon.
from kit import *
RED,CREAM,TEAL,GOLD,INK='fairred','fairwhite','fairteal','fairgold','fairink'
def mats():
    mat('fairred',(214,38,40),.34,.08); mat('fairwhite',(240,232,214),.42); mat('fairteal',(20,132,150),.38,.06); mat('fairgold',(238,172,62),.24,.85); mat('fairink',(30,33,44),.5,.4); mat('fairedge',(255,120,96),.3,.1); mat('fairwood',(150,98,58),.7)
    mat('fairnavy',(34,48,92),.42,.1); mat('fairyellow',(255,196,40),.4,.05); mat('fairrub',(26,26,32),.85)
    mat('glow_bulb',(255,240,200),.3,0,(255,206,120),5.); mat('glow_fairred',(255,90,70),.3,0,(255,50,30),4.); mat('glow_fairblue',(120,210,255),.3,0,(40,170,255),4.); mat('glow_fairgold',(255,220,120),.3,0,(255,180,40),4.); mat('glow_fairgreen',(140,255,170),.3,0,(50,255,110),4.)
def B(s,l,m,b=.05,**k): return box(s,l,m,b if b>=.03 else 0,seg=2 if b>.07 else 1,**k)
def wheels(G,ys,r=.62,x=1.75,m=RED):
    for y in ys:
        for s in(-1,1):
            G.append(cyl(r,.26,(s*x,y,r+.05),INK,'X',0,n=20)); G.append(cyl(r*.80,.30,(s*x,y,r+.05),m,'X',0,n=16)); G.append(cyl(r*.24,.38,(s*x,y,r+.05),GOLD,'X',0,n=8))
        G.append(cyl(.12,3.4,(0,y,r+.05),INK,'X',.0,n=8))
def bulbs(G,pts,m='glow_bulb',r=.11):
    for p in pts: G.append(ball(r,p,m,n=8))
def loco():
    G=[]; wheels(G,(-3.1,-1.2,.7),.82); wheels(G,(2.9,),.55)
    G.append(B((3.5,9.0,.42),(0,-.1,1.62),INK,.08)); G.append(B((3.7,9.1,.16),(0,-.1,1.86),GOLD,.05))
    # boiler
    G.append(cyl(1.42,5.4,(0,1.35,3.15),RED,'Y',.10,n=40,edge='fairedge'))
    for y in(-1.0,.6,2.2,3.7): G.append(pipe(1.50,1.38,.16,(0,y,3.15),GOLD,'Y',.02,40))
    G.append(cyl(1.30,.30,(0,4.14,3.15),INK,'Y',.08,n=40)); G.append(cyl(.95,.16,(0,4.34,3.15),GOLD,'Y',.05,n=32)); G.append(cyl(.62,.22,(0,4.42,3.15),'glow_bulb','Y',.05,n=28)); G.append(pipe(.80,.62,.34,(0,4.46,3.15),CREAM,'Y',.03,28))
    # chimney, dome, bell
    G.append(lathe([(.42,0),(.46,.2),(.40,.5),(.42,1.0),(.70,1.45),(.78,1.60),(.70,1.72),(.50,1.72)],(0,3.05,4.35),INK,'Z',28,.02)); G.append(pipe(.80,.55,.10,(0,3.05,6.04),GOLD,'Z',.02,28))
    G.append(lathe([(.66,0),(.66,.25),(.58,.62),(.34,.86),(.0,.94)],(0,1.25,4.42),GOLD,'Z',28,.01)); G.append(lathe([(.34,0),(.30,.12),(.20,.36),(.10,.46),(0,.48)],(0,-.45,4.72),GOLD,'Z',20,.01)); G.append(B((.10,.12,.8),(-.42,-.45,4.85),INK,.02)); G.append(B((.10,.12,.8),(.42,-.45,4.85),INK,.02)); G.append(B((.96,.12,.12),(0,-.45,5.26),INK,.02))
    # cab
    G.append(B((3.5,2.9,1.5),(0,-3.05,2.7),RED,.09,edge='fairedge'))
    for x in(-1.62,1.62):
        for y in(-1.75,-4.35): G.append(B((.22,.22,1.7),(x,y,4.2),CREAM,.04))
    G.append(B((3.46,.14,.6),(0,-1.70,3.7),RED,.03)); G.append(B((4.1,3.6,.26),(0,-3.05,5.12),INK,.10)); G.append(B((3.4,3.0,.24),(0,-3.05,5.34),RED,.10)); G.append(B((4.16,.12,.10),(0,-1.24,5.05),GOLD,.02))
    G.append(cyl(.55,.08,(1.78,-3.05,2.75),CREAM,'X',.02,n=28)); G.append(cyl(.55,.08,(-1.78,-3.05,2.75),CREAM,'X',.02,n=28))
    for s in(-1,1):
        st=[(0.42*math.cos(PI/2+i*PI/5)*(1 if i%2==0 else .42),.42*math.sin(PI/2+i*PI/5)*(1 if i%2==0 else .42)) for i in range(10)]; o=prof([(a,b) for a,b in st],.05,RED,.004); o.location=(s*1.84,-3.05,2.75); apply(o,True); G.append(o)
    # cow catcher
    for i in range(9):
        x=(i-4)*.40; G.append(tube((x,4.35,1.5),(x*1.02,5.45-abs(i-4)*.20,.34),.085,.085,GOLD if i%2 else CREAM,8,0))
    G.append(B((3.6,.16,.18),(0,4.45,1.52),INK,.03)); pts=[((i-4)*.41,5.45-abs(i-4)*.20,.32) for i in range(9)]
    for a,b in zip(pts,pts[1:]): G.append(tube(a,b,.10,.10,INK,8,0))
    # rods along the driving wheels, steps, buffer beam
    for s in(-1,1): G.append(B((.10,4.3,.18),(s*1.98,-1.2,.72),GOLD,.03)); G.append(cyl(.40,1.9,(s*1.72,3.1,1.45),INK,'Y',.06,n=20)); G.append(cyl(.42,.14,(s*1.72,4.04,1.45),GOLD,'Y',.03,n=20)); G.append(B((.5,1.0,.10),(s*1.75,-3.05,1.05),INK,.02))
    bulbs(G,[(s*1.98,y,5.16) for s in(-1,1) for y in(-4.6,-3.8,-3.0,-2.2,-1.5)]+[((i-2)*.8,-4.86,5.16) for i in range(5)])
    r=join('FairLoco',G); return r
def coach():
    G=[]; wheels(G,(-3.2,-2.0,2.0,3.2),.58,m=GOLD); G.append(B((3.5,9.0,.36),(0,0,1.42),INK,.08)); G.append(B((3.7,9.06,.14),(0,0,1.64),GOLD,.04))
    G.append(B((3.5,8.8,3.1),(0,0,3.25),RED,.10,edge='fairedge')); G.append(B((3.56,8.86,.50),(0,0,2.30),CREAM,.04)); G.append(B((3.56,8.86,.16),(0,0,4.62),GOLD,.03))
    for s in(-1,1):
        for y in(-3.2,-1.07,1.07,3.2): G.append(B((.14,1.55,1.35),(s*1.76,y,3.55),GOLD,.03)); G.append(B((.16,1.30,1.10),(s*1.77,y,3.55),'glow_fairgold',.02)); G.append(B((.18,.07,1.14),(s*1.78,y,3.55),INK,.01)); G.append(B((.18,1.34,.07),(s*1.78,y,3.55),INK,.01))
    G.append(B((4.0,9.3,.22),(0,0,4.92),INK,.08)); G.append(B((3.3,8.8,.18),(0,0,5.08),TEAL,.06))
    for y in(-4.55,4.55): G.append(B((2.2,.16,.12),(0,y,1.9),INK,.02)); G.append(cyl(.16,.6,(0,y*1.03,1.45),INK,'Y',.02,n=12))
    bulbs(G,[(s*1.98,-4.2+i*1.2,4.94) for s in(-1,1) for i in range(8)])
    return join('FairCoach',G)
def flat():
    G=[]; wheels(G,(-3.2,-2.0,2.0,3.2),.58,m=TEAL); G.append(B((3.5,9.0,.36),(0,0,1.42),INK,.08)); G.append(B((3.7,9.06,.12),(0,0,1.62),GOLD,.03))
    for i in range(15): G.append(B((3.5,.56,.10),(0,-4.2+i*.6,1.70),'fairwood',.02))
    for s in(-1,1):
        for y in(-4.3,-1.45,1.45,4.3): G.append(B((.16,.16,1.0),(s*1.72,y,2.2),GOLD,.03))
        for z in(2.0,2.55): G.append(B((.10,8.7,.26),(s*1.72,0,z),RED if z<2.2 else CREAM,.03))
    # cargo: two crates and a barrel organ
    for y,z,s in((-1.9,0,1.9),(1.6,0,1.6)):
        G.append(B((s,s,s),(0,y,1.75+s/2),'fairnavy',.05))
        for a in(-1,1):
            for b in(-1,1): G.append(B((.16,.16,s+.06),(a*s*.47,y+b*s*.47,1.75+s/2),GOLD,.02))
        for h in(.06,s-.06): G.append(B((s+.08,s+.08,.14),(0,y,1.75+h),GOLD,.02))
    return join('FairFlat',G)
def wheel():
    R=18.; G=[]
    for x in(-3.5,3.5):
        G.append(torus(R,.20,(x,0,0),RED,'X',72,8)); G.append(torus(R-1.9,.13,(x,0,0),CREAM,'X',72,6)); G.append(torus(5.2,.14,(x,0,0),TEAL,'X',40,6)); G.append(cyl(1.9,.5,(x,0,0),RED,'X',.12,n=36,edge='fairedge')); G.append(cyl(1.35,.62,(x,0,0),CREAM,'X',.08,n=32)); G.append(cyl(.8,.80,(x,0,0),GOLD,'X',.08,n=24))
        for i in range(20):
            a=i*PI/10; c,s=math.cos(a),math.sin(a); G.append(tube((x,1.7*c,1.7*s),(x,(R-.1)*c,(R-.1)*s),.11,.09,INK if i%2 else CREAM,6,0)); b=a+PI/10; G.append(tube((x,(R-1.9)*c,(R-1.9)*s),(x,(R-.1)*math.cos(b),(R-.1)*math.sin(b)),.06,.06,GOLD,6,0))
    for i in range(20):
        a=i*PI/10; c,s=math.cos(a),math.sin(a)
        if i%2: G.append(tube((-3.5,(R-1.9)*c,(R-1.9)*s),(3.5,(R-1.9)*c,(R-1.9)*s),.08,.08,INK,6,0))
        else: G.append(tube((-3.5,R*c,R*s),(3.5,R*c,R*s),.13,.13,GOLD,10,0))
    o=join('FairWheel',G); L=[]
    for x in(-3.78,3.78):
        for i in range(60): a=i*PI/30; L.append(ball(.17,(x,R*math.cos(a),R*math.sin(a)),'glow_bulb',n=8))
        for i in range(20):
            a=i*PI/10
            for r in(4.,7.,10.,13.): L.append(ball(.12,(x,r*math.cos(a),r*math.sin(a)),'glow_fairred' if i%2 else 'glow_fairblue',n=6))
    l=join('FairWheelLamps',L); return o,l
def stand(H=25.):
    G=[]
    for x in(-5.4,5.4):
        for s in(-1,1): G.append(tube((x*1.15,s*10.5,0),(x,s*.7,H-.4),.42,.32,TEAL,14,0)); G.append(cyl(.95,.5,(x*1.15,s*10.5,.25),INK,'Z',.08,n=24)); 
        for z in(7.,14.,20.):
            k=1-(z/(H-.4)); y=.7+9.8*k; G.append(tube((x*(1+.15*k),-y,z),(x*(1+.15*k),y,z),.16,.16,CREAM,8,0))
        G.append(cyl(1.15,1.1,(x,0,H),GOLD,'X',.12,n=30)); G.append(cyl(.75,1.3,(x,0,H),RED,'X',.08,n=24))
        for z0,z1 in((7.,14.),(14.,20.)):
            f=lambda z:.7+9.8*(1-z/(H-.4)); q=lambda z:x*(1+.15*(1-z/(H-.4)))
            for s in(-1,1): G.append(tube((q(z0),s*f(z0),z0),(q(z1),-s*f(z1),z1),.09,.09,INK,6,0))
    G.append(cyl(.50,11.,(0,0,H),INK,'X',.05,n=20)); return join('FairStand',G)
def gondola():
    G=[B((5.6,4.4,.30),(0,0,-.15),INK,.08)]
    for i in range(7): G.append(B((5.4,.56,.06),(0,-1.86+i*.62,.02),'fairwood' if i%2 else CREAM,.015))
    pr=lambda:None
    for s in(-1,1):
        G.append(B((5.6,.16,.85),(0,s*2.14,.45),TEAL,.05)); G.append(B((5.66,.22,.12),(0,s*2.14,.90),GOLD,.03)); G.append(B((.16,1.1,.85),(s*2.74,1.5,.45),TEAL,.05)); G.append(B((.16,1.1,.85),(s*2.74,-1.5,.45),TEAL,.05))
        G.append(tube((s*2.7,0,0),(s*2.7,0,4.0),.10,.10,GOLD,8,0))
    G.append(tube((-2.7,0,4.0),(2.7,0,4.0),.11,.11,GOLD,8,0)); G.append(torus(.42,.10,(0,0,4.0),'orange','Y',20,8))
    bulbs(G,[(-2.6+i*.65,s*2.28,.62) for s in(-1,1) for i in range(9)],r=.09); return join('FairGondola',G)
def cannon():
    G=[lathe([(1.02,-1.7),(1.52,-1.5),(1.62,-.9),(1.52,-.2),(1.42,2.4),(1.38,4.4),(1.62,4.55),(1.66,4.95),(1.55,5.1),(1.16,5.1),(1.12,4.9),(1.12,-.9),(.0,-1.0)],(0,0,0),['fairred'],'Y',36)]
    G.append(lathe([(0,-2.35),(.32,-2.3),(.42,-2.05),(.30,-1.8),(.9,-1.72)],(0,0,0),GOLD,'Y',28,.01))
    for y,r in((-1.1,1.68),(-.1,1.60),(1.2,1.53),(2.5,1.49),(3.8,1.47)): G.append(pipe(r,1.2,.20,(0,y,0),GOLD if y!=1.2 else CREAM,'Y',0,32))
    for i in range(12): a=i*PI/6; G.append(ball(.11,(1.62*math.cos(a),4.76,1.62*math.sin(a)),'glow_bulb',n=8))
    for s in(-1,1):
        G.append(cyl(.52,.9,(s*1.55,0,0),GOLD,'X',.06,n=24))
        st=[(.62*math.cos(PI/2+i*PI/5)*(1 if i%2==0 else .42),.62*math.sin(PI/2+i*PI/5)*(1 if i%2==0 else .42)) for i in range(10)]; o=prof([(a,b) for a,b in st],.08,CREAM,.01); o.location=(s*1.47,1.85,0); apply(o,True); G.append(o)
    b=join('FairCannon',G); G=[cyl(2.6,.40,(0,0,.20),INK,'Z',.08,n=48),pipe(2.68,2.3,.16,(0,0,.42),GOLD,'Z',.03,48),cyl(2.0,.24,(0,0,.52),RED,'Z',.05,n=40)]
    for s in(-1,1): G.append(prof([(-1.5,.6),(1.5,.6),(.75,2.75,.3),(-.75,2.75,.3)],.42,TEAL,.05,x=s*2.02)); G.append(cyl(.75,.5,(s*2.02,0,2.3),GOLD,'X',.06,n=28))
    for i in range(16): a=i*PI/8; G.append(ball(.10,(2.5*math.cos(a),2.5*math.sin(a),.46),'glow_fairred' if i%2 else 'glow_bulb',n=8))
    return b,join('FairCannonBase',G)
def wrecker():
    G=[ball(2.2,(0,0,0),INK,n=26),torus(2.16,.20,(0,0,0),'fairyellow','Z',48,8),torus(1.0,.16,(0,0,1.95),'fairyellow','Z',30,8)]
    for i in range(10):
        a=i*PI/5; G.append(cyl(.34,.42,(2.22*math.cos(a),2.22*math.sin(a),0),GOLD,'Y',.05,n=12,rot=(0,PI/2,a)))
    for e in(.62,-.62):
        for i in range(8):
            a=i*PI/4+.4; d=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))); G.append(tube(d*2.05,d*2.85,.36,.02,'steel',10,0))
    G.append(cyl(.5,.6,(0,0,2.3),'steel','Z',.06,n=20)); G.append(torus(.55,.16,(0,0,2.9),'steel','Y',24,8)); return join('FairBall',G)
def link():
    return join('FairLink',[torus(.32,.10,(0,0,.33),'steel','Y',14,6,(1,1,1.35)),torus(.32,.10,(0,0,1.03),'steel','X',14,6,(1,1,1.35))])
def fan():
    G=[pipe(4.9,4.3,1.1,(0,0,.55),'fairyellow','Z',.08,64),pipe(5.0,4.85,.24,(0,0,1.0),INK,'Z',.02,64)]
    for r in(1.1,2.2,3.3): G.append(torus(r,.07,(0,0,1.02),INK,'Z',48,6))
    for i in range(8): a=i*PI/4; G.append(tube((.5*math.cos(a),.5*math.sin(a),1.02),(4.4*math.cos(a),4.4*math.sin(a),1.02),.07,.07,INK,6,0))
    G.append(cyl(.6,.3,(0,0,1.0),RED,'Z',.06,n=24)); 
    for i in range(24): a=i*PI/12; G.append(ball(.13,(4.93*math.cos(a),4.93*math.sin(a),.55),'glow_fairblue',n=8))
    f=join('FairFan',G); G=[cyl(.7,.5,(0,0,0),RED,'Z',.08,n=24)]
    for i in range(5):
        a=i*2*PI/5; v=[]
        for k in range(7):
            t=k/6; r=.6+3.5*t; w=.5+.5*math.sin(t*2.2); tw=.75-.45*t
            for s in(-1,1): u=s*w; v.append(Vector((r,u*math.cos(tw),u*math.sin(tw)*.6)))
        F=[(2*k,2*k+1,2*k+3,2*k+2) for k in range(6)]; o=mesh('bl',v,F,CREAM); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.08; mods(o); o.rotation_euler=(0,0,a); apply(o); [setattr(p,'use_smooth',True) for p in o.data.polygons]; G.append(o)
    return f,join('FairBlades',G)
def bumper():
    G=[lathe([(1.7,0),(1.75,.12),(1.62,.30),(1.18,.42),(1.12,1.5),(1.30,1.62)],(0,0,0),CREAM,'Z',28)]
    for i in range(12): a=i*PI/6; G.append(B((.12,.22,1.0),(1.15*math.cos(a),1.15*math.sin(a),.95),RED,.03,rot=(0,0,a)))
    G.append(torus(1.72,.20,(0,0,1.30),'glow_fairblue','Z',28,6)); b=join('FairBumper',G)
    G=[lathe([(1.30,1.55),(1.78,1.66),(1.86,1.82),(1.72,2.02),(1.2,2.28),(.55,2.40),(0,2.42)],(0,0,0),RED,'Z',28),torus(1.80,.09,(0,0,1.72),GOLD,'Z',28,4),lathe([(.0,2.45),(.72,2.42),(.60,2.56),(0,2.60)],(0,0,0),'glow_fairgold','Z',28,.01)]
    for i in range(8): a=i*PI/4; G.append(cyl(.20,.06,(1.30*math.cos(a),1.30*math.sin(a),2.235),'fairyellow','Z',0,n=10))
    return b,join('FairCap',G)
def tramp():
    W=3.; G=[]
    for x,y,sx,sy in((0,W,2*W+.5,.5),(0,-W,2*W+.5,.5),(W,0,.5,2*W+.5),(-W,0,.5,2*W+.5)): G.append(B((sx,sy,.34),(x,y,.42),TEAL,.10,edge=CREAM))
    for x in(-W,W):
        for y in(-W,W): G.append(cyl(.24,.5,(x,y,.25),INK,'Z',.04,n=14)); G.append(ball(.17,(x,y,.68),'glow_bulb',n=10))
    for i in range(12):
        t=-W+.5+i*(2*W-1)/11
        for s in(-1,1): G.append(cyl(.05,.34,(t,s*(W-.36),.42),'steel','Y',0,n=6)); G.append(cyl(.05,.34,(s*(W-.36),t,.42),'steel','X',0,n=6))
    f=join('FairTramp',G); n=12; q=2.55; v=[(-q+2*q*i/n,-q+2*q*j/n,.42) for i in range(n+1) for j in range(n+1)]; F=[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n)]; o=mesh('FairCloth',v,F,[INK,'glow_fairblue'],None)
    for p in o.data.polygons:
        c=p.center; r=max(abs(c.x),abs(c.y)); p.material_index=1 if 1.25<r<1.75 else 0; p.use_smooth=True
    return f,o
def barrel():
    G=[lathe([(.70,0),(.78,.04),(.78,.12),(.74,.16),(.74,.62),(.79,.66),(.79,.74),(.74,.78),(.74,1.24),(.79,1.28),(.79,1.36),(.74,1.40),(.74,1.86),(.78,1.90),(.78,1.98),(.70,2.02),(.66,1.94),(0,1.94)],(0,0,0),RED,'Z',20),pipe(.765,.70,.40,(0,0,1.01),'fairyellow','Z',0,20),cyl(.12,.08,(.34,0,1.98),GOLD,'Z',.02,n=12)]
    for i in range(12): a=i*PI/6; G.append(B((.04,.16,.52),(.765*math.cos(a),.765*math.sin(a),1.01),INK,0,rot=(.62,0,a)))
    for s in(0,PI/2,PI,-PI/2): G.append(ball(.10,(.77*math.cos(s),.77*math.sin(s),1.58),'glow_fairred',n=8))
    return join('FairBarrel',G)
def button():
    G=[cyl(2.7,.34,(0,0,.17),INK,'Z',.08,n=56),cyl(2.35,.30,(0,0,.44),'fairyellow','Z',.06,n=56),pipe(2.05,1.62,.34,(0,0,.62),'steel','Z',.05,56)]
    for i in range(18): a=i*PI/9; G.append(B((.62,.30,.06),(2.52*math.cos(a),2.52*math.sin(a),.35),INK if i%2 else 'fairyellow',.01,rot=(0,0,a+.5)))
    for i in range(12): a=i*PI/6; G.append(ball(.12,(2.2*math.cos(a),2.2*math.sin(a),.62),'glow_bulb',n=8))
    b=join('FairButton',G); return b,join('FairPush',[lathe([(1.60,.50),(1.60,.92),(1.52,1.06),(1.1,1.16),(0,1.20)],(0,0,0),'glow_fairred','Z',52,.03)])
def pod():
    G=[lathe([(1.35,0),(1.40,.10),(1.25,.24),(.80,.34),(.62,.52),(.70,.66),(1.0,.76),(1.02,.86),(.9,.90),(.0,.82)],(0,0,0),INK,'Z',26),torus(1.0,.06,(0,0,.86),'glow_bulb','Z',36,6),pipe(1.42,1.30,.10,(0,0,.08),GOLD,'Z',.02,40)]; return join('FairPod',G)
def picks():
    # double damage: a fist-sized star burst; haste: a bolt; shield; feather-light wings; frenzy: shells
    st=[(.62*math.cos(PI/2+i*PI/8)*(1 if i%2==0 else .56),.62*math.sin(PI/2+i*PI/8)*(1 if i%2==0 else .56)) for i in range(16)]; G=[prof(st,.22,'glow_fairred',.04)]; G+=[tube((-.13,-.26,-.26),(-.13,.26,.26),.07,.07,CREAM,8,0),tube((-.13,.26,-.26),(-.13,-.26,.26),.07,.07,CREAM,8,0),tube((.13,-.26,-.26),(.13,.26,.26),.07,.07,CREAM,8,0),tube((.13,.26,-.26),(.13,-.26,.26),.07,.07,CREAM,8,0)]; join('PickPower',G)
    join('PickHaste',[prof([(.10,.72),(-.42,-.08),(-.04,-.08),(-.18,-.72),(.42,.12),(.04,.12),(.34,.72)],.22,'glow_fairgold',.03)])
    sh=[(-.52,.50,.1),(0,.64,.1),(.52,.50,.1),(.48,-.05,.2),(0,-.68,.06),(-.48,-.05,.2)]; join('PickShield',[prof(sh,.16,'glow_fairblue',.03),prof([(a*.62,b*.62) for a,b,_ in sh],.26,CREAM,.02)])
    G=[]
    for s in(-1,1):
        for i in range(4): G.append(prof([(s*.08,.34-.22*i),(s*(.86-.15*i),.60-.24*i,.05),(s*(.78-.15*i),.34-.24*i,.08),(s*.08,.12-.22*i)],.14,CREAM if i%2 else 'glow_fairgreen',.02))
    join('PickWings',G); G=[]
    for i in(-1,0,1): G.append(cyl(.15,.62,(0,i*.38,-.10),GOLD,'Z',.02,n=18)); G.append(lathe([(.15,0),(.145,.14),(.09,.32),(0,.42)],(0,i*.38,.21),'glow_fairred','Z',18,.01)); G.append(cyl(.18,.08,(0,i*.38,-.42),GOLD,'Z',.01,n=18))
    join('PickAmmo',G)
def signal():
    G=[cyl(.13,4.4,(0,0,2.2),CREAM,'Z',.02,n=14),cyl(.45,.3,(0,0,.15),INK,'Z',.05,n=20)]
    for z in(.9,1.9,2.9): G.append(cyl(.14,.45,(0,0,z),RED,'Z',.01,n=14))
    for a in(.6,-.6): G.append(B((2.0,.10,.30),(0,-.16,4.05),CREAM,.03,rot=(0,a,0))); G.append(B((.62,.12,.31),(0,-.16,4.05),RED,.03,rot=(0,a,0)))
    for s in(-1,1): G.append(cyl(.34,.2,(s*.55,-.12,3.1),INK,'Y',.04,n=22)); G.append(pipe(.36,.28,.45,(s*.55,-.30,3.1),INK,'Y',.02,22))
    G.append(B((1.2,.10,.12),(0,0,3.1),INK,.02)); a=join('FairSignal',G); return a,join('FairSignalLamp',[cyl(.26,.12,(0,0,0),'glow_fairred','Y',.03,n=20)])
def stall():
    G=[B((6.,3.4,1.15),(0,0,.58),RED,.06,edge='fairedge'),B((6.3,3.7,.14),(0,0,1.20),'fairwood',.04)]
    for i in range(7): G.append(B((.42,.06,.95),(-2.6+i*.86,-1.72,.55),CREAM,.02))
    for x in(-2.85,2.85):
        for y in(-1.55,1.55): G.append(cyl(.10,3.2,(x,y,2.7),GOLD,'Z',.02,n=12))
    n=12
    for i in range(n):
        x0=-3.3+6.6*i/n; x1=x0+6.6/n; m=CREAM if i%2 else RED
        for s in(-1,1):
            v=[(x0,s*2.1,4.1),(x1,s*2.1,4.1),(x1,0,5.35),(x0,0,5.35),(x0,s*2.1,3.98),(x1,s*2.1,3.98),(x1,0,5.23),(x0,0,5.23)]; G.append(mesh('aw',v,[(0,1,2,3),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m))
            xm=(x0+x1)/2; w=(x1-x0)/2; q=[(xm+w*math.cos(PI+PI*k/8),s*2.12,4.02+.42*math.sin(PI+PI*k/8)) for k in range(9)]; o=mesh('sc',q,[tuple(range(9))],m); k=o.modifiers.new('s','SOLIDIFY'); k.thickness=.05; mods(o); G.append(o)
    bulbs(G,[(-3.2+i*.8,s*2.18,4.08) for s in(-1,1) for i in range(9)]); 
    for i,(x,m) in enumerate(((-2.,'glow_fairblue'),(-1.,'fairyellow'),(0,'glow_fairred'),(1.,TEAL),(2.,'fairyellow'))): G.append(ball(.32,(x,.3,1.6),m,n=14)); G.append(cyl(.2,.1,(x,.3,1.3),GOLD,'Z',.02,n=12))
    return join('FairStall',G)
def tent():
    G=[]; n=16; R=11.6; prof_=[(R,0),(R*.80,1.0),(R*.48,3.2),(R*.20,6.0),(.25,8.6)]
    for i in range(n):
        a0,a1=i*2*PI/n,(i+1)*2*PI/n; v=[(r*math.cos(a),r*math.sin(a),h) for r,h in prof_ for a in(a0,(a0+a1)/2,a1)]; F=[(j*3+k,j*3+k+1,j*3+k+4,j*3+k+3) for j in range(4) for k in range(2)]; o=mesh('t',v,F,CREAM if i%2 else RED); [setattr(p,'use_smooth',True) for p in o.data.polygons]; m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.14; mods(o); G.append(o)
        q=[Vector((R*math.cos(a0+(a1-a0)*k/8),R*math.sin(a0+(a1-a0)*k/8),.05-1.1*math.sin(PI*k/8))) for k in range(9)]; o=mesh('s',q+[Vector((R*math.cos(a1),R*math.sin(a1),.15)),Vector((R*math.cos(a0),R*math.sin(a0),.15))],[tuple(range(11))],CREAM if i%2 else RED); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.08; mods(o); G.append(o)
        G.append(ball(.20,(R*1.01*math.cos(a0),R*1.01*math.sin(a0),.1),'glow_bulb',n=8))
    G.append(cyl(.12,3.4,(0,0,10.0),GOLD,'Z',.02,n=12)); G.append(ball(.45,(0,0,8.7),GOLD,n=18)); f=[(.1,0,11.5),(2.4,.15,11.0),(.1,0,10.5)]; o=mesh('fl',f,[(0,1,2)],TEAL); m=o.modifiers.new('s','SOLIDIFY'); m.thickness=.06; mods(o); G.append(o); return join('FairTent',G)
def balloons():
    G=[]
    for i,(x,y,z,m) in enumerate(((0,0,4.2,RED),(.7,.2,3.7,'fairyellow'),(-.6,.4,3.8,TEAL),(.15,-.6,3.5,CREAM),(-.45,-.35,4.5,'fairyellow'),(.55,.55,4.5,'fairnavy'))): G.append(ball(.55,(x,y,z),m,(1,1,1.18),n=18)); G.append(tube((x,y,z-.62),(0,0,.5),.018,.018,CREAM,5,0))
    G.append(cyl(.35,.5,(0,0,.25),INK,'Z',.05,n=18)); return join('FairBalloons',G)
def build():
    mats(); loco(); coach(); flat(); wheel(); stand(); gondola(); cannon(); wrecker(); link(); fan(); bumper(); tramp(); barrel(); button(); pod(); picks(); signal(); stall(); tent(); balloons()
NAMES='FairLoco FairCoach FairFlat FairWheel FairWheelLamps FairStand FairGondola FairCannon FairCannonBase FairBall FairLink FairFan FairBlades FairBumper FairCap FairTramp FairCloth FairBarrel FairButton FairPush FairPod PickPower PickHaste PickShield PickWings PickAmmo FairSignal FairSignalLamp FairStall FairTent FairBalloons'.split()
