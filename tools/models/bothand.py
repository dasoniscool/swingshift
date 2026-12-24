# The robot's hand: rigid finger bones on steel pins. big(): your own arms up close (skinned, same skeleton as ever, so every grip still fits). small(): the one on a body.
# Left hand, wrist at the origin, fingers +Y, palm faces -Z, thumb on +X.
from kit import *
import robot as R_
X,Y,Z=Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
F=[((-.0325,.078,-.001),-.115,.058,.0098,.0080),((-.0115,.0875,.002),-.035,.071,.0106,.0086),((.0108,.0915,.003),.02,.077,.0109,.0088),((.0332,.088,.0005),.085,.070,.0108,.0087)]
SPLIT=(.46,.30,.24); TH=[Vector((.020,.016,-.008)),Vector((.0475,.049,-.013)),Vector((.0655,.0785,-.015)),Vector((.0755,.1055,-.015))]
NAMES=['Hand']+[f'F{i}{j}' for i in range(4) for j in range(3)]+['T0','T1','T2']
FIST=[(1.30,1.50,1.05,.03),(1.34,1.52,1.05,.01),(1.36,1.52,1.05,-.02),(1.30,1.50,1.05,-.05),(.55,.55,.85,.35)]
def chains():
    L=[]
    for k,fan,ln,r0,r1 in F:
        d=Vector((fan,1,-.02)).normalized(); p=[Vector(k)]
        for s in SPLIT: p.append(p[-1]+d*ln*s); d=(d+Vector((-fan*.25,0,-.03))).normalized()
        L.append((p,r0,r1,Z))
    return L+[(TH,.0138,.0100,Vector((.35,-.1,1)).normalized())]
def bent(a,b,sx,u,r,w,m,edge,hi,lift=.0030,over=.0): # a curved plate on the back of a finger bone
    nx,ny=(11,7) if hi else (5,3); vs,fs,mi=[],[],[]; d=(b-a)
    for lay in (0,1):
        for iy in range(ny):
            t=iy/(ny-1)
            for ix in range(nx):
                h=ix/(nx-1)*2-1; e=max(abs(h)**6,abs(2*t-1)**8); ang=h*w*(1-.16*abs(2*t-1)**3); q=r+(lift*(1-e*.72) if lay==0 else -.0012); vs.append(a+d*t+sx*math.sin(ang)*q+u*math.cos(ang)*q*.98)
    q=nx*ny
    for iy in range(ny-1):
        for ix in range(nx-1): k=iy*nx+ix; rim=ix in(0,nx-2) or iy in(0,ny-2); fs+=[(k,k+1,k+nx+1,k+nx),(q+k,q+k+nx,q+k+nx+1,q+k+1)]; mi+=[1 if rim and hi else 0,2]
    ring=[ix for ix in range(nx)]+[iy*nx+nx-1 for iy in range(1,ny)]+[(ny-1)*nx+ix for ix in range(nx-2,-1,-1)]+[iy*nx for iy in range(ny-2,0,-1)]
    for k in range(len(ring)): e,g=ring[k],ring[(k+1)%len(ring)]; fs.append((e,g,q+g,q+e)); mi.append(1)
    return R_.norm_(mesh('bent',vs,fs,[m,edge,'tgap'],mi),50)
def fingers(hi):
    out=[]; n=20 if hi else 8
    for i,(p,r0,r1,up) in enumerate(chains()):
        ax=[(p[j+1]-p[j]).normalized() for j in range(3)]; lens=[(p[j+1]-p[j]).length for j in range(3)]; nm=[f'F{i}{j}' if i<4 else f'T{j}' for j in range(3)]; tot=sum(lens); acc=0
        for j in range(3):
            d=ax[j]; sx=(X-d*X.dot(d)).normalized() if i<4 else d.cross(up).normalized(); u=sx.cross(d).normalized(); u=u if u.dot(up)>0 else -u; ra=r0+(r1-r0)*acc/tot; rb=r0+(r1-r0)*(acc+lens[j])/tot; acc+=lens[j]; L=lens[j]; a=p[j]; at=lambda s,o=0: a+d*s+u*o
            # the bone: a rounded bar, waisted, that forks round the next pin
            if j<2: S=[(ra*.50,.80,.74),(ra*.80,.93,.90),(L*.34,.92,.90),(L*.62,.88,.86),(L-rb*.95,.97,.93),(L-rb*.55,.86,.80)]
            else: S=[(ra*.50,.80,.74),(ra*.80,.95,.92),(L*.45,.98,.95),(L*.72,.92,.90),(L-.0040,.74,.72),(L-.0012,.46,.44),(L+.0002,.14,.14)]
            out.append((loft([(at(s),(ra*kx,ra*kz),sx,u) for s,kx,kz in S],'tblack' if i<4 or j else 'tblack',n,2 if hi else 1,1.35),nm[j]))
            # the pin it turns on
            if i<4 or j: out+=[(o,nm[j]) for o in pin(a,sx,ra*(.86 if hi else .9),ra*.98,hi)]
            # plates on the back, pads on the palm side
            if j==0: out.append((bent(at(L*.20),at(L*.84),sx,u,ra*.93,1.06,'orange','orangedge',hi),nm[j]))
            elif j==1: out.append((bent(at(L*.24),at(L*.82),sx,u,ra*.92,1.02,'orange','orangedge',hi,.0026),nm[j]))
            else: out.append((bent(at(L*.34),at(L*.86),sx,u,ra*.88,.86,'tgun','tgunedge',hi,.0022),nm[j]))
            if hi and j<2: out.append((bent(at(L*.36),at(L*.76),-sx,-u,ra*.88,.74,'trub','trub',False,.0024),nm[j]))
            if j==2: out.append((loft([(at(s,-ra*.22),(ra*k*.86,ra*k*.80),sx,u) for s,k in ((L*.30,.62),(L*.42,.95),(L*.70,.98),(L*.90,.80),(L*1.0,.40))],'trub',n,2 if hi else 1,1.2),nm[j]))
            if hi and j<2: out.append((tube(at(L*.18,-ra*.05)+sx*ra*.86,at(L*.80,-ra*.05)+sx*rb*.86,.0011,.0011,'tsteel',8,0),nm[j]))
    return out
def pin(c,ax,r,w,hi):
    n=18 if hi else 7; q=ax.to_track_quat('X','Z').to_matrix().to_4x4(); q.translation=c; o=lathe([(0,-w),(r*.55,-w),(r*.62,-w+.0008),(r*.9,-w+.0008),(r,-w+.0020),(r,w-.0020),(r*.9,w-.0008),(r*.62,w-.0008),(r*.55,w),(0,w)] if hi else [(0,-w),(r,-w),(r,w),(0,w)],(0,0,0),['tgun','tsteel'],'X',n,ids=[1,1,0,0,0,0,0,1,1] if hi else [1,0,1]); o.data.transform(q); return [o]
def palm(hi):
    H=[]; n=30 if hi else 14; sb=3 if hi else 1; c=.0
    H.append(loft([((0,-.006,0),(.0245,.0170),X,Z),((0,.004,0),(.0300,.0185),X,Z),((0,.030,.0),(.0375,.0178),X,Z),((0,.060,.0008),(.0415,.0160),X,Z),((0,.076,.001),(.0410,.0135),X,Z),((0,.083,.001),(.0375,.0100),X,Z)],'tblack',n,sb,1.7))
    # saddles the finger pins sit in
    for k,fan,L,r0,r1 in F: k=Vector(k); H.append(tube(k-Vector((k.x*.12,.022,.0005)),k-Vector((0,.004,0)),r0*.95,r0*.92,'tgun',14 if hi else 8,.001 if hi else 0))
    # back plate in the colour of the player, with a light; the knuckle guard
    S=R_.Surf([(-.090,.0400,.0150,.001,1.6),(-.070,.0425,.0170,.0008,1.7),(-.040,.0400,.0180,0,1.7),(-.012,.0330,.0186,0,1.6),(.002,.0290,.0175,0,1.5)])
    def on(o): o.data.transform(Matrix(((1,0,0,0),(0,0,-1,0),(0,1,0,0),(0,0,0,1)))); return o # surface space (front +Y, up +Z) -> back of the hand +Z, fingers +Y
    sg=34 if hi else 16; pn=lambda *a,**k: on(R_.panel(S,*a,seg=sg if k.pop('big',1) else 14,**k)); g=.0014 if hi else 0
    H+=[pn(0,-.0400,.0265,.0220,.0052,'tred','tedge',3.4,taper=-.14,b=.0016,gap=g),pn(0,-.0290,.0130,.0052,.0020,'tglass','tbedge',3.6,off=.0048,gap=0,b=.0007),pn(0,-.0290,.0105,.0011,.0009,'tglow',None,3.6,off=.0066,gap=0,b=.0003,big=0),pn(0,-.0520,.0150,.0024,.0012,'twhite',None,3.6,off=.0048,gap=0,b=.0005,big=0)]
    if hi: H+=[pn(s*.52,-.0400,.0030,.0150,.0030,'tgun','tgunedge',3.6,b=.0007,gap=.0008,big=0) for s in(-1,1)]+[screw((s*.0205,y,.0238),.0019,'Y') for s in() for y in(.03,)]+[cyl(.0017,.0014,(s*.0195*(1.12 if y>.05 else .94),y,.0228),'tsteel','Z',.0004,n=10) for s in(-1,1) for y in(.0250,.0555)]
    # pads you hold things with
    for x,y,w,h in((-.0215,.0300,.0150,.0400),(.0150,.0640,.0420,.0150),(-.0185,.0640,.0200,.0150)): H.append(box((w,h,.0060),(x,y,-.0160 if y<.05 else -.0135),'trub',.0022,seg=2 if hi else 1))
    H.append(ball(.0170,(.0235,.0300,-.0085),'tblack',(1.,1.45,.80),18 if hi else 10))
    # knuckles
    for i,(k,fan,L,r0,r1) in enumerate(F):
        k=Vector(k); q=Matrix.LocRotScale(k+Vector((0,-.0050,r0*.86)),__import__('mathutils').Euler((.16,0,-fan*.8)),None); o=box((r0*1.82,.0150,.0056),(0,0,0),'orange',.0019,taper=(1,.84,1),edge='orangedge',seg=2 if hi else 1); o.data.transform(q); H.append(o)
        if hi: o=box((r0*.90,.0024,.0014),(0,-.0008,.0030),'tgap',.0004,seg=1); o.data.transform(q); H.append(o); H.append(tube((k.x*.62,.0610,.0142),(k.x,k.y-.0115,k.z+r0*.62),.0014,.0014,'tsteel',8,0))
    # the root of the thumb
    d=(TH[1]-TH[0]).normalized(); H.append(tube(TH[0]-d*.004,TH[0]+d*.010,.0135,.0125,'tgun',18 if hi else 8,.001 if hi else 0)); return H
def lim(o): o.data.transform(Matrix(((0,1,0,0),(0,0,-1,0),(-1,0,0,0),(0,0,0,1)))); return o # limb space (hand down, outside -X) -> hand space
def small(): # all in one mesh; _B says which bone a corner belongs to
    L=[(o,'Hand') for o in palm(False)]+fingers(False); K=1.05
    for o,b in L:
        apply(o,True); a=o.data.attributes.new('_B','FLOAT','POINT'); v=float(NAMES.index(b))
        for q in a.data: q.value=v
    h=join('DHand',[o for o,_ in L]); h.data.transform(Matrix(((0,0,-K,-.010),(K,0,0,0),(0,-K,0,0),(0,0,0,1)))); return h
def posed(o,pose): # bend the small hand (used for the whole forearm; the game does the same with its own numbers)
    K=1.05; B=Matrix(((0,0,-K,-.010),(K,0,0,0),(0,-K,0,0),(0,0,0,1))); Bi=B.inverted(); M_={0:Matrix()}
    for i,(p,_,_,up) in enumerate(chains()):
        A=Matrix()
        for j in range(3):
            d=(p[j+1]-p[j]).normalized() if j<2 else (p[2]-p[1]).normalized() if i==4 else (p[3]-p[2]).normalized(); ax=-X if i<4 else d.cross(Vector((-.8,0,-.6))).normalized(); T=Matrix.Translation(p[j]); r=Matrix.Rotation(pose[i][j],4,ax)
            if j==0: r=Matrix.Rotation(pose[i][3],4,Z if i<4 else d.cross(Vector((0,0,-1))).normalized())@r
            A=A@T@r@T.inverted(); M_[1+i*3+j]=A.copy()
    at=o.data.attributes['_B'].data
    for v in o.data.vertices: v.co=B@(M_[round(at[v.index].value)]@(Bi@v.co))
    o.data.attributes.remove(o.data.attributes['_B']); o.data.update(); return o
def big():
    R_.paint(); bones={'Hand':(Vector((0,0,0)),Vector((0,.06,0)),None),'Fore':(Vector((0,0,0)),Vector((0,-.25,0)),'Hand')}
    for i,(p,_,_,_) in enumerate(chains()):
        par='Hand'
        for j in range(3): n=f'F{i}{j}' if i<4 else f'T{j}'; bones[n]=(p[j],p[j+1],par); par=n
    rigid=lambda b: (lambda c: {b:1})
    def sm(a,b,x): t=min(max((x-a)/(b-a),0),1); return t*t*(3-2*t)
    wrist=lambda c: {'Hand':1-sm(-.006,-.036,c.y),'Fore':sm(-.006,-.036,c.y)}
    parts=[(o,rigid('Hand')) for o in palm(True)]+[(o,rigid(b)) for o,b in fingers(True)]
    # wrist: rubber folds, two pistons, a steel collar
    parts.append((loft([((0,-.002-.0335*i/20,0),(.0262+(.004 if i%4 else 0)+.0012*(i%2),.0192+(.0036 if i%4 else 0)+.0012*(i%2)),X,Z) for i in range(21)],'trub',34,1,1.15),wrist))
    for s in(-1,1): parts+=[(tube((s*.0150,.006,.0170),(s*.0172,-.040,.0232),.0022,.0022,'tsteel',12,0),wrist),(cyl(.0040,.008,(s*.0150,.006,.0178),'tgun','Y',.0008,n=12),rigid('Hand'))]
    fo=rigid('Fore'); E=[]; ax='Y'
    # the gauntlet. Limb space first: down to the hand is -Z, the outside (what you look at) -X
    dr=lambda z: .045*max(0,(z+.0)/.46)**2
    def surf(L): return R_.Surf([(z-.52+.0,a,b,0,q) for z,a,b,q in L])
    # z here: 0 at the wrist going up the arm
    G=R_.Surf([(.0400,.0300,.0350,0,1.2),(.0440,.0345,.0405,0,1.25),(.0700,.0372,.0440,0,1.3),(.1300,.0415,.0490,0,1.3),(.2000,.0455,.0535,0,1.28),(.2600,.0465,.0545,0,1.25),(.2700,.0440,.0515,0,1.2)])
    H=R_.Surf([(.2640,.0405,.0480,0,1.2),(.3200,.0430,.0510,0,1.15),(.4200,.0500,.0580,0,1.1),(.5200,.0560,.0640,0,1.1)])
    P_=PI/2; E+=[R_.shell(G,'tred',nz=26,na=44,gz=(.1050,.2350),ga=((-P_+.86,.1050,.2350),(-P_-.86,.1050,.2350),(P_,.1050,.2350)),gw=.0024,gd=.0026),R_.shell(H,'tblack',nz=16,na=36,gz=(.290,.310,.330),gw=.0050,gd=.0030)]
    W=R_.Surf([(.0610,.0368,.0435,0,1.28),(.0628,.0390,.0458,0,1.28),(.0890,.0406,.0478,0,1.3),(.0908,.0386,.0456,0,1.3)]); E.append(R_.shell(W,'twhite',nz=5,na=44))
    E+=[lathe([(.0270,-.006),(.0360,-.006),(.0385,-.003),(.0385,.004),(.0360,.007),(.0270,.007)],(0,0,.0400),['tgun','tgunedge'],'Z',40,closed=True,ids=[0,1,0,1,0,0])]
    for i in range(10): a=i*2*PI/10+.3; E.append(cyl(.0015,.002,(math.cos(a)*.0385,math.sin(a)*.0385,.0405),'tsteel','X',0,n=8,rot=(0,PI/2,a)))
    # on top: the wrist computer, its plate, a vent, bolts; on the sides darker plates
    pn=lambda *a,**k: R_.panel(G,*a,**k)
    E+=[pn(-P_,.1680,.0235,.0500,.0060,'tblack','tbedge',4.2,b=.0022,seg=40),pn(-P_,.1520,.0178,.0262,.0024,'tgun','tgunedge',4.6,off=.0056,gap=0,b=.0010,seg=36),pn(-P_,.1520,.0152,.0232,.0010,'tglass',None,4.8,off=.0076,gap=0,b=.0006,seg=32)]
    E+=[pn(-P_+d,.1520+z,w,.0011,.0005,'tglow',None,5,off=.0086,gap=0,b=.0002,seg=12) for d,z,w in((0,-.0170,.0110),(-.075,-.0110,.0075),(-.03,-.0050,.0095),(-.11,.0010,.0055),(-.075,.0070,.0075),(.10,.0165,.0042),(-.14,.0165,.0042))]
    E+=[pn(-P_-.18,.1930,.0042,.0042,.0026,'taccent','orangedge',2.2,off=.0056,gap=0,b=.0010,seg=20),pn(-P_+.18,.1930,.0042,.0042,.0026,'tgun','tgunedge',2.2,off=.0056,gap=0,b=.0010,seg=20),pn(-P_,.2070,.0140,.0022,.0012,'twhite',None,4,off=.0056,gap=0,b=.0005,seg=16)]
    E+=[pn(-P_+s*1.42,.1700,.0150,.0520,.0046,'tpanel','tedge',4.,b=.0018,seg=32) for s in(-1,1)]+[pn(-P_+s*1.42,.1700+z,.0090,.0022,.0012,'tgap',None,4,off=.0042,gap=0,b=.0005,seg=14) for s in(-1,1) for z in(-.022,-.013,-.004)]+[pn(P_+s*.55,.1700,.0110,.0480,.0040,'tdark','tdedge',4.,b=.0016,seg=28) for s in(-1,1)]
    E+=[pn(-P_+s*.62,z,.0024,.0024,.0016,'tsteel',None,2,gap=.0006,b=.0005,seg=12) for s in(-1,1) for z in(.1160,.2230)]+[pn(-P_,.2500,.0200,.0050,.0030,'tdark','tdedge',3.6,b=.0012,seg=24)]
    E+=[tube((-.0300+0*s,s*.0270,.2620),(-.0340,s*.0330,.40),.0042,.0042,'tsteel',12,0) for s in(-1,1)]
    for o in E:
        apply(o,True)
        for v in o.data.vertices: v.co.x+=.045*max(0,(v.co.z-.06)/.46)**2 # the arm sinks away from the eye
        o.data.transform(Matrix(((0,1,0,0),(0,0,-1,0),(-1,0,0,0),(0,0,0,1)))); parts.append((o,fo))
    ad=bpy.data.armatures.new('ArmL'); arm=bpy.data.objects.new('ArmL',ad); C().collection.objects.link(arm); sel(arm); bpy.ops.object.mode_set(mode='EDIT')
    for n_,(h,t,p) in bones.items(): e=ad.edit_bones.new(n_); e.head=h; e.tail=t
    for n_,(h,t,p) in bones.items():
        if p: ad.edit_bones[n_].parent=ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for o,w in parts:
        apply(o,True); gs={}
        for v in o.data.vertices:
            for b,k in w(v.co).items():
                if k>.002:
                    if b not in gs: gs[b]=o.vertex_groups.new(name=b)
                    gs[b].add([v.index],k,'REPLACE')
    o=join('ArmLMesh',[p[0] for p in parts]); R_.shade(o,40,.05); o.parent=arm; m=o.modifiers.new('a','ARMATURE'); m.object=arm; print('HAND TRIS',sum(len(p.vertices)-2 for p in o.data.polygons)); return arm
