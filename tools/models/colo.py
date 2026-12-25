# The Colosseum: a giant's sword stuck in the middle, columns, fire, swinging axes, spikes, and the people who came to watch.
# Sizes are metres in the game. Up is +Z here.
from kit import *
NAMES=['ColSword','ColPillar','ColFire','ColAxe','ColPlate','ColSpikes','ColBean','ColArm','ColBanner','ColGate','ColShield']
ST,SE,GO,IR,RD='colstone','colstoneedge','colgold','coliron','colred'
def mats():
    mat('colstone',(214,204,186),.78); mat('colstoneedge',(244,236,220),.7); mat('colgold',(240,176,64),.24,.9); mat('coliron',(58,62,74),.42,.8); mat('colironedge',(150,158,172),.28,.95); mat('colred',(214,46,34),.62); mat('colreddk',(130,22,20),.7)
    mat('colsteel',(168,178,192),.22,.95); mat('colsteeledge',(236,242,250),.14,1.); mat('colwrap',(44,52,84),.7); mat('colrock',(122,112,104),.92); mat('colskin',(255,255,255),.5); mat('coleye',(16,17,22),.25); mat('colwhite',(250,250,250),.35); mat('colhole',(14,13,16),.9)
    mat('glow_col',(255,190,110),.3,0,(255,120,30),4.)
def join(name,G,origin=None):
    bpy.ops.object.select_all(action='DESELECT')
    for o in G: o.select_set(True)
    C().view_layer.objects.active=G[0]; bpy.ops.object.join(); o=C().object; o.name=name; o.data.name=name; o.location=(0,0,0) if origin is None else origin; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); return o
def rock(r,loc,seed,sq=(1,1,.7)):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2,radius=r,location=(0,0,0)); o=C().object
    for v in o.data.vertices:
        n=noise.noise(v.co*(1.1/r)+Vector((seed,seed*2,0))); v.co=Vector((v.co.x*sq[0],v.co.y*sq[1],v.co.z*sq[2]))*(1+.38*n)
    o.location=loc; apply(o,True); o.data.materials.append(M['colrock'])
    for p in o.data.polygons: p.use_smooth=False
    return o
def sword():
    G=[]; w,t=.92,.20 # a blade 13 m tall, point in the ground
    def sect(z,k,q=1): return [(-w*k,0,z),(-w*k*.62,-t*q,z),(-w*k*.18,-t*q,z),(0,-t*q*.55,z),(w*k*.18,-t*q,z),(w*k*.62,-t*q,z),(w*k,0,z),(w*k*.62,t*q,z),(w*k*.18,t*q,z),(0,t*q*.55,z),(-w*k*.18,t*q,z),(-w*k*.62,t*q,z)]
    vs=[];fs=[];mi=[]; zs=[(-.6,.72),(1.6,.86),(4.,.94),(7.,1.),(9.6,1.06)]
    for z,k in zs: vs+=sect(z,k)
    for i in range(len(zs)-1):
        for j in range(12): a=i*12+j; b=i*12+(j+1)%12; fs.append((a,b,b+12,a+12)); mi.append(1 if j in(0,5,6,11) else 0)
    fs.append(tuple(range(12))[::-1]); mi.append(0); fs.append(tuple(range(48,60))); mi.append(0); o=mesh('b',vs,fs,['colsteel','colsteeledge'],mi)
    for p in o.data.polygons: p.use_smooth=False
    G.append(o)
    for i,z in enumerate((2.6,3.7,4.8,5.9,7.0,8.1)): # runes that glow in the groove
        for s in(-1,1):
            G.append(box((.10,.05,.62),(0,s*.13,z),'glow_col',0)); G.append(box((.30,.05,.09),(.06 if i%2 else -.06,s*.13,z+(.18 if i%3 else -.16)),'glow_col',0,rot=(0,.5*(1 if i%2 else -1),0)))
    G.append(box((4.6,.62,.52),(0,0,9.86),GO,.12,edge='colstoneedge')); 
    for s in(-1,1): G.append(ball(.46,(s*2.36,0,9.92),GO,n=20)); G.append(cyl(.30,.70,(s*1.2,0,9.86),'colred','Y',.05,n=8)); 
    G.append(cyl(.50,.74,(0,0,9.86),'glow_col','Y',.06,n=8)); G.append(pipe(.66,.48,.78,(0,0,9.86),GO,'Y',.03,8))
    for i in range(9): G.append(cyl(.31 if i%2 else .27,.27,(0,0,10.26+i*.25),'colwrap','Z',.05,n=16))
    G.append(lathe([(.30,0),(.46,.10),(.40,.26),(.56,.44),(.52,.80),(.26,.98),(0,1.02)],(0,0,12.42),GO,'Z',20,.01))
    for i in range(9): a=i*2*PI/9; r=1.05+.35*((i*7)%4)/4; G.append(rock(.62+.24*((i*5)%3)/2,(math.cos(a)*r*1.2,math.sin(a)*r,.10),i*3.1))
    return join('ColSword',G)
def pillar():
    G=[]; H=11.; n=20; vs=[];fs=[]; rows=[(1.05,0),(1.02,2.4),(.98,5.),(.92,8.),(.88,H-1.9)] # shaft, fluted
    for r,z in rows:
        for i in range(n*3):
            a=i*2*PI/(n*3); q=r*(.915 if i%3==1 else 1.); vs.append((math.cos(a)*q,math.sin(a)*q,z+.9))
    k=n*3
    for j in range(len(rows)-1):
        for i in range(k): a=j*k+i; b=j*k+(i+1)%k; fs.append((a,b,b+k,a+k))
    o=mesh('s',vs,fs,ST); G.append(finish(o,ST)); G.append(box((2.7,2.7,.42),(0,0,.21),ST,.07,edge=SE,seg=2)); G.append(lathe([(1.0,0),(1.28,.06),(1.32,.20),(1.20,.34),(1.10,.40),(1.16,.50),(1.02,.56)],(0,0,.40),SE,'Z',32,.01))
    G.append(lathe([(.86,0),(.98,.08),(.90,.20),(.96,.34),(1.34,.62),(1.36,.74),(.9,.76)],(0,0,H-1.05),SE,'Z',32,.01)); G.append(box((2.9,2.9,.34),(0,0,H-.17),ST,.06,edge=SE,seg=2)); G.append(pipe(.985,.86,.16,(0,0,H-1.35),GO,'Z',.02,32)); G.append(pipe(1.10,.9,.16,(0,0,1.30),GO,'Z',.02,32))
    return join('ColPillar',G)
def fire():
    G=[]; G.append(lathe([(.0,0),(.34,.02),(.62,.18),(.80,.46),(.86,.60),(.76,.60),(.68,.44),(.0,.34)],(0,0,.92),IR,'Z',28,.01)); G.append(pipe(.90,.80,.10,(0,0,1.52),GO,'Z',.02,28)); G.append(cyl(.70,.06,(0,0,1.36),'glow_col','Z',0,n=20))
    for i in range(3): a=i*2*PI/3+.3; G.append(tube((math.cos(a)*.62,math.sin(a)*.62,0),(math.cos(a)*.42,math.sin(a)*.42,1.02),.055,.045,IR,8,0)); G.append(ball(.09,(math.cos(a)*.63,math.sin(a)*.63,.07),GO,n=10)); 
    G.append(pipe(.50,.44,.05,(0,0,.5),IR,'Z',.01,20))
    for i in range(9): a=i*2.4; G.append(tube((math.cos(a)*.55,math.sin(a)*.55,1.36),(math.cos(a+2.6)*.30,math.sin(a+2.6)*.30,1.62+.1*(i%3)),.06,.05,'colhole',6,0))
    return join('ColFire',G)
def axe(): # hangs from (0,0,0) down; swings in the XZ plane
    G=[]; L=10.4; G.append(cyl(.15,L,(0,0,-L/2),IR,'Z',.02,n=12,edge='colironedge')); G.append(cyl(.34,.9,(0,0,0),IR,'Y',.05,n=20)); 
    for z in(-1.2,-3.6,-6.0,-8.4): G.append(cyl(.21,.18,(0,0,z),GO,'Z',.03,n=12))
    N=26; vs=[];fs=[];mi=[]; ks=[(0,.008,1),(.085,.075,0),(.10,.045,2),(.125,.045,0),(.14,.095,0),(.30,.115,0),(.31,.150,3),(.40,.150,0),(.41,.115,0),(.62,.140,0),(.63,.175,3),(.69,.175,0),(.70,.150,0),(1.,.200,0)]; m=len(ks) # a two-bitted axe: horned crescents, a groove behind the edge, gold inlay
    for s in(1,-1):
        base=len(vs)
        for k,t,_ in ks:
            H=.40+1.52*(1-k)**2.3; X=.16+1.42*(1-k)
            for i in range(N+1):
                u=2*i/N-1; x=s*(X+.50*(1-k)*(1-u*u)-.10*(1-k)**6*abs(u)**6); z=H*u; vs+=[(x,t*(1 if abs(u)<.97 else .35),z),(x,-t*(1 if abs(u)<.97 else .35),z)]
        w=2*(N+1)
        for j in range(m-1):
            for i in range(N): a=base+j*w+2*i; fs+=[(a,a+2,a+2+w,a+w),(a+1,a+1+w,a+3+w,a+3)]; mi+=[ks[j][2]]*2
            for a,b in((base+j*w,base+j*w+1),(base+j*w+2*N+1,base+j*w+2*N)): fs.append((a,b,b+w,a+w)); mi.append(ks[j][2] if ks[j][2]==1 else 0)
        for i in range(N): a=base+2*i; fs.append((a,a+1,a+3,a+2)); mi.append(1)
        for q in(-.62,0,.62):
            for y in(-1,1): G.append(ball(.075,(s*(.16+1.42*.48+.50*.48*(1-q*q)),y*.13,q*(.40+1.52*.48**2.3)-L+.2),GO,n=8))
        for q in(-.5,.5): G.append(tube((s*.30,0,q*.9-L+.2),(s*.02,0,q*2.3-L+.2),.07,.05,IR,8,0))
    o=mesh('bl',vs,fs,['colsteel','colsteeledge','colhole','colgold'],mi)
    for v in o.data.vertices: v.co.z-=L-.2
    for p in o.data.polygons: p.use_smooth=False
    G.append(o); G.append(cyl(.44,.50,(0,0,-L+.2),GO,'Y',.06,n=16)); G.append(pipe(.36,.28,.58,(0,0,-L+.2),IR,'Y',.01,16)); G.append(ball(.26,(0,.16,-L+.2),'colred',n=14)); G.append(ball(.26,(0,-.16,-L+.2),'colred',n=14)); [G.append(cyl(.26,.12,(0,0,-L+.2+q),GO,'Z',.03,n=14)) for q in(-.62,.62)]; G.append(lathe([(0,0),(.16,.30),(.24,.55),(.16,.7)],(0,0,-L-1.0),IR,'Z',12,.0))
    return join('ColAxe',G)
def plate():
    G=[box((5.,5.,.10),(0,0,.05),IR,.03,edge='colironedge',seg=2)]
    for i in range(5):
        for j in range(5): G.append(cyl(.27,.03,((i-2)*.92,(j-2)*.92,.112),'colhole','Z',0,n=12)); G.append(pipe(.32,.26,.05,((i-2)*.92,(j-2)*.92,.115),'colsteel','Z',.0,12))
    for s in(-1,1):
        for q in(0,1): G.append(box((4.9,.18,.02) if q else (.18,4.9,.02),(0,s*2.36,.112) if q else (s*2.36,0,.112),'colred',0))
    return join('ColPlate',G)
def spikes(): # tips at z=0 when they are down, they come up 1.7 m
    G=[]
    for i in range(5):
        for j in range(5): x,y=(i-2)*.92,(j-2)*.92; G.append(cyl(.19,1.15,(x,y,-.60),'colsteel','Z',0,r2=.05,n=8)); G.append(cyl(.05,.28,(x,y,.11),'colsteeledge','Z',0,r2=.002,n=8)); G.append(cyl(.20,.8,(x,y,-1.55),IR,'Z',0,n=8))
    return join('ColSpikes',G)
def bean():
    prof=[(0,0),(.20,.015),(.32,.07),(.36,.20),(.355,.55),(.345,.80),(.31,.98),(.22,1.12),(.10,1.19),(0,1.205)]; G=[lathe(prof,(0,0,0),'colskin','Z',11,0)]
    for s in(-1,1): G.append(ball(.095,(s*.125,.292,.86),'colwhite',n=7)); G.append(ball(.055,(s*.125,.368,.865),'coleye',n=5))
    m=[]; 
    for i in range(4): a=PI+PI*i/3; m.append((math.cos(a)*.085,.352,.70+math.sin(a)*.05))
    for a,b in zip(m,m[1:]): G.append(tube(a,b,.016,.016,'coleye',3,0))
    return join('ColBean',G)
def arm(): # both arms up, turning about the shoulders at (+-.33, .62)
    G=[]
    for s in(-1,1): G.append(tube((s*.32,0,.66),(s*.50,.02,1.12),.075,.062,'colskin',6,0)); G.append(ball(.095,(s*.52,.02,1.18),'colwhite',n=6))
    return join('ColArm',G)
def banner(): # hangs from z=0 down, front towards +Y
    W,H=2.1,5.6; N=12;K=8; vs=[];fs=[];mi=[]
    for j in range(N+1):
        for i in range(K+1): u=i/K-.5; v=j/N; z=-v*H-(0 if j<N else (.75-1.5*abs(u))); vs.append((u*W,.07*math.sin(u*9.+v*3)*(.3+v)+.02,z))
    for j in range(N):
        for i in range(K): a=j*(K+1)+i; fs.append((a,a+1,a+K+2,a+K+1)); mi.append(1 if i in(0,K-1) else 0)
    o=mesh('cl',vs,fs,['colred','colgold'],mi); f=[(p.vertices[0],) for p in o.data.polygons]; sol=o.modifiers.new('s','SOLIDIFY'); sol.thickness=.04; mods(o); G=[finish(o,'colred')]
    G.append(cyl(.07,W+.5,(0,0,.04),GO,'X',.02,n=12)); 
    for s in(-1,1): G.append(ball(.13,(s*(W/2+.27),0,.04),GO,n=12))
    for s in(-1,1): # two swords, crossed
        R=(0,s*.62,0); c=math.cos(.62); q=math.sin(.62); G.append(box((.17,.05,1.9),(0,.14,-2.3),'colwhite',.02,rot=R,seg=1)); G.append(box((.62,.06,.12),(-s*q*.72,.15,-2.3-c*.72),GO,.02,rot=R,seg=1)); G.append(box((.12,.06,.40),(-s*q*.95,.15,-2.3-c*.95),'coleye',.01,rot=R,seg=1))
    G.append(pipe(.92,.80,.06,(0,.12,-2.3),GO,'Y',.01,32)); return join('ColBanner',G)
def gate(): # stands on the ground, front towards +Y, .5 m deep
    G=[]; w,h=2.1,3.0
    for s in(-1,1): G.append(box((.62,.62,h),(s*(w+.31),0,h/2),ST,.06,edge=SE,seg=2)); G.append(box((.80,.80,.30),(s*(w+.31),0,h+.05),SE,.05,seg=2)); G.append(box((.78,.78,.34),(s*(w+.31),0,.17),SE,.05,seg=2))
    n=9
    for i in range(n):
        a=PI*(i+.5)/n; r=w+.32; G.append(box((.66,.60 if i!=n//2 else .78,PI*r/n*.97),(math.cos(a)*r,0,h+.20+math.sin(a)*r*.62),ST if i!=n//2 else GO,.05,rot=(0,-a+0.0,0),edge=SE,seg=2))
    G.append(box((w*2+.3,.10,h+1.7),(0,-.16,(h+1.7)/2),'colhole',0))
    for i in range(7): x=(i-3)*.60; H=h+.25+1.25*math.sqrt(max(0,1-(x/(w+.1))**2)); G.append(cyl(.06,H,(x,0,H/2),IR,'Z',0,n=8))
    for z in(.7,1.6,2.5,3.3): G.append(box((w*2,.07,.11),(0,.03,z),IR,.0))
    return join('ColGate',G)
def shield():
    G=[lathe([(0,.0),(.0,.20),(.22,.19),(.50,.13),(.80,.03),(.80,-.03),(.4,-.02)],(0,0,0),'colred','Y',28,0),pipe(.88,.74,.12,(0,.02,0),GO,'Y',.02,28),lathe([(.24,.0),(.22,.12),(.12,.20),(0,.22)],(0,.14,0),GO,'Y',18,.0)]
    for i in range(8): a=i*PI/4; G.append(ball(.045,(math.cos(a)*.81,.10,math.sin(a)*.81),SE,n=8)); 
    for i in range(4): a=i*PI/2+PI/4; G.append(box((.50,.05,.09),(math.cos(a)*.47,.135,math.sin(a)*.47),'colwhite',.0,rot=(0,-a,0)))
    return join('ColShield',G)
def build():
    mats(); [f() for f in(sword,pillar,fire,axe,plate,spikes,bean,arm,banner,gate,shield)]
