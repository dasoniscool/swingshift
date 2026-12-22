# Left arm: one skinned mesh. Origin = wrist, fingers +Y, palm faces -Z, thumb on +X.
from kit import *
X, Z = Vector((1,0,0)), Vector((0,0,1))
#        knuckle                fan     length  r0     r1
F = [((-.0325,.078,-.001), -.115, .058, .0098, .0080), ((-.0115,.0875,.002), -.035, .071, .0106, .0086), ((.0108,.0915,.003), .02, .077, .0109, .0088), ((.0332,.088,.0005), .085, .070, .0108, .0087)]
SPLIT = (.46,.30,.24)
TH = [Vector((.020,.016,-.008)), Vector((.0475,.049,-.013)), Vector((.0655,.0785,-.015)), Vector((.0755,.1055,-.015))]

def build():
    bones = {}; parts = [] # parts: (object, weight function(vertex co)->{bone: w})
    bones['Hand'] = (Vector((0,0,0)), Vector((0,.06,0)), None); bones['Fore'] = (Vector((0,0,0)), Vector((0,-.25,0)), 'Hand')
    def sm(a, b, x): t = min(max((x-a)/(b-a),0),1); return t*t*(3-2*t)
    def rigid(b): return lambda c: {b:1}
    def wrist(c): w = sm(-.004,-.036,c.y); return {'Hand':1-w,'Fore':w}
    # palm: fused muscles, knuckles and wrist
    P = [loft([((0,-.05,0),(.029,.0215),X,Z),((0,-.02,0),(.0285,.0205),X,Z),((0,.008,0),(.033,.0195),X,Z),((0,.04,.0005),(.0415,.0178),X,Z),((0,.07,.001),(.0425,.0158),X,Z),((0,.088,.001),(.039,.0125),X,Z)],'glove',28,3,1.35)]
    P += [ball(.02,(.0285,.036,-.0105),'glove',(.95,1.6,.75)), ball(.017,(-.0285,.036,-.0085),'glove',(.85,1.9,.8)), ball(.0155,(-.016,.074,-.0075),'glove',(1.5,.7,.6)), ball(.0155,(.018,.078,-.007),'glove',(1.5,.7,.6))]
    for k,f,L,r0,r1 in F: P += [ball(r0*1.18,k,'glove'), tube(Vector(k)-Vector((k[0]*.35,.04,0)), k, r0*.8, r0*1.05, 'glove')]
    P += [tube(TH[0],TH[1],.0165,.0145,'glove'), ball(.0148,TH[1],'glove')]
    palm = blob(P, ['glove','palm','glove2'], .0019, 9, .42)
    for p in palm.data.polygons: # leather palm and a darker panel on the back
        c, n = p.center, p.normal
        if n.z < -.35 and .004 < c.y < .1: p.material_index = 1
        elif c.y < -.012: p.material_index = 2
    def pw(c):
        w = wrist(c); d = TH[1]-TH[0]; t = (c-TH[0]).dot(d)/d.length_squared; r = ((c-TH[0])-d*t).length
        if c.x > .026 and r < .024: k = sm(.1,.75,t)*sm(.024,.014,r); w = {'Hand':1-k,'T0':k}
        return w
    parts.append((palm, pw))
    def finger(nm, pts, r0, r1, hand):
        ax = [ (pts[i+1]-pts[i]).normalized() for i in range(3) ]; lens = [(pts[i+1]-pts[i]).length for i in range(3)]; tot = sum(lens); secs=[]; ids=[]
        up0 = Z if hand == 'Hand' else Vector((.35,-.1,1)).normalized()
        def at(s):
            for i in range(3):
                if s <= lens[i] or i==2: return pts[i]+ax[i]*s, ax[i]
                s -= lens[i]
        J1, J2 = lens[0], lens[0]+lens[1]
        prof_ = [(-.012,.98),(0,1.05),(J1*.3,1.),(J1*.62,.96),(J1-.007,1.03),(J1,1.075),(J1+.007,1.0),(J1+lens[1]*.5,.95),(J2-.005,.99),(J2,1.03),(J2+.005,.98),(J2+lens[2]*.45,1.02),(tot-.0055,.9),(tot-.0018,.62),(tot+.0002,.2)]
        for s,k in prof_:
            c,d = at(max(s,0)); c = c+d*min(s,0); sx = X-d*X.dot(d) if hand=='Hand' else d.cross(up0); sx.normalize(); u = sx.cross(d).normalized(); u = u if u.dot(up0)>0 else -u; r=(r0+(r1-r0)*max(s,0)/tot)*k; secs.append((c-u*(.0006 if abs(s-J1)<.001 or abs(s-J2)<.001 else 0),(r,r*.95),sx,u))
        ids=[0]*10+[1]*4
        o = loft(secs, ['glove','rubber','palm'], 20, 3, 1.12, ids); me=o.data
        for p in me.polygons:
            if p.material_index==0 and p.normal.dot(up0)<-.45: p.material_index=2
        names=[nm+c for c in '012']
        def w(c):
            s=None; best=1e9; acc=0
            for i in range(3):
                t=(c-pts[i]).dot(ax[i]); t2=min(max(t,-.02 if i==0 else 0),lens[i]+(.02 if i==2 else 0)); q=((c-pts[i])-ax[i]*t2).length
                if q<best-1e-6: best=q; s=acc+t2
                acc+=lens[i]
            a=sm(-.011,.009,s); b=sm(J1-.0085,J1+.0085,s); d=sm(J2-.007,J2+.007,s); par='Hand'
            return {par:1-a, names[0]:a*(1-b), names[1]:a*b*(1-d), names[2]:a*b*d}
        if nm=='T':
            w0=w
            def w(c): r=w0(c); r['T0']=r.pop('Hand')+r['T0']; return r
        parts.append((o,w)); prev=hand
        for i,b in enumerate(names): bones[b]=(pts[i],pts[i+1],prev); prev=b
        # seam ring at the base, armour on the back of the first two segments
        c,d=at(.0045 if nm!='T' else lens[0]+.006); u=(up0-d*up0.dot(d)).normalized(); sx=d.cross(u)
        rr=r0*1.0
        def ring(s,rad,th,m,bone):
            c,d=at(s); u=(up0-d*up0.dot(d)).normalized(); sx=d.cross(u); vs=[];fs=[];n=22;k=6
            for i in range(n):
                a=i*2*PI/n; o_=sx*math.cos(a)+u*math.sin(a)*.95
                for j in range(k): b=j*2*PI/k; vs.append(c+o_*(rad+math.cos(b)*th)+d*math.sin(b)*th*1.4)
            for i in range(n):
                for j in range(k): fs.append((i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k))
            q=mesh('ring',vs,fs,m); [setattr(p,'use_smooth',True) for p in q.data.polygons]; parts.append((q,rigid(bone)))
        if nm!='T': ring(lens[0]*.40,rr*.985,.0011,'glove2',names[0])
        ring(J2+.004,r1*1.1,.0009,'glove2',names[2])
        for i in ((0,1) if nm!='T' else (1,)):
            a=pts[i]+ax[i]*lens[i]*(.5 if i==0 else .2); b=pts[i]+ax[i]*lens[i]*.84; d=ax[i]; u=(up0-d*up0.dot(d)).normalized(); sx=d.cross(u); rad=(r0+(r1-r0)*(sum(lens[:i])+lens[i]*.5)/tot); vs=[];fs=[];nx,ny=9,6
            for layer in (0,1):
                for iy in range(ny):
                    t=iy/(ny-1)
                    for ix in range(nx):
                        h=ix/(nx-1)*2-1; ang=h*1.02*(1-.25*abs(t-.5)*2*(1 if layer==0 else 1)); lift=(.0026*(1-abs(h)**4)*(1-abs(2*t-1)**6)+.0006 if layer==0 else -.001); R_=rad*.98+lift; vs.append(a.lerp(b,t)+sx*math.sin(ang)*R_+u*math.cos(ang)*R_*.97)
            q=nx*ny
            for iy in range(ny-1):
                for ix in range(nx-1): k=iy*nx+ix; fs+= [(k,k+1,k+nx+1,k+nx),(q+k,q+k+nx,q+k+nx+1,q+k+1)]
            rim=[ix for ix in range(nx)]+[iy*nx+nx-1 for iy in range(1,ny)]+[(ny-1)*nx+ix for ix in range(nx-2,-1,-1)]+[iy*nx for iy in range(ny-2,0,-1)]
            for k in range(len(rim)): e,g=rim[k],rim[(k+1)%len(rim)]; fs.append((e,g,q+g,q+e))
            pl=mesh('plate',vs,fs,'orange'); finish(pl,'orange',.0004,1); parts.append((pl,rigid(names[i])))
    for (nm,(k,fan,L,r0,r1)) in zip(('F0','F1','F2','F3'),F):
        d=Vector((fan,1,-.02)).normalized(); p=[Vector(k)]
        for s in SPLIT: p.append(p[-1]+d*L*s); d=(d+Vector((-fan*.25,0,-.03))).normalized()
        finger(nm,p,r0,r1,'Hand')
    finger('T',TH,.0138,.0100,'T')
    bones['T0']=(TH[0],TH[1],'Hand')
    # moulded knuckle guard
    g=[]
    for i,(k,f,L,r0,r1) in enumerate(F): k=Vector(k); g.append(ball(.0102,k+Vector((0,-.003,.0088)),'orange',(1.0,1.25,.62)))
    for i in range(3): a,b=Vector(F[i][0]),Vector(F[i+1][0]); g.append(tube(a+Vector((0,-.008,.0098)),b+Vector((0,-.008,.0098)),.0046,.0046,'orange'))
    kg=blob(g,'orange',.0011,5,.4); parts.append((kg,rigid('Hand')))
    for i in range(4): k=Vector(F[i][0]); parts.append((box((.0085,.0022,.0016),k+Vector((0,-.004,.0152)),'black',.0006),rigid('Hand')))
    # back-of-hand plate with a status light
    bp=box((.044,.034,.0052),(.0005,.043,.0178),'polymer',.0022,edge='polyedge',taper=(1,1.14,1)); parts.append((bp,rigid('Hand'))); parts.append((box((.026,.0032,.0014),(.0005,.0515,.0206),'cyan',.0005),rigid('Hand'))); parts.append((box((.03,.014,.0014),(.0005,.038,.0206),'glove2',.0006),rigid('Hand')))
    for sx in(-1,1): parts.append((cyl(.0018,.0014,(.0005+sx*.0185,.031,.0207),'steel','Z',.0004,n=12),rigid('Hand')))
    # strap + buckle
    def band(y0,y1,rx,rz,m,sq=1.2,n=36):
        o=loft([((0,y0,0),(rx*.96,rz*.96),X,Z),((0,y0-.0015*(1 if y1<y0 else -1),0),(rx,rz),X,Z),((0,(y0+y1)/2,0),(rx*1.012,rz*1.012),X,Z),((0,y1+.0015*(1 if y1<y0 else -1),0),(rx,rz),X,Z),((0,y1,0),(rx*.96,rz*.96),X,Z)],m,n,2,sq); return o
    parts.append((band(-.004,-.022,.0324,.0246,'glove2'),wrist)); st=box((.021,.02,.0036),(.0,-.013,.0245),'polymer',.0012,edge='polyedge'); parts.append((st,rigid('Hand'))); parts.append((box((.013,.008,.0016),(.0,-.013,.0268),'orange',.0005),rigid('Hand')))
    # cuff and folded sleeve
    ro=rigid('Fore'); parts.append((band(-.034,-.049,.0405,.0335,'cuff',1.05,40),ro)); parts.append((band(-.047,-.064,.0425,.0355,'cuff',1.05,40),ro))
    inner=loft([((0,-.036,0),(.0385,.0315),X,Z),((0,-.0345,0),(.032,.025),X,Z),((0,-.044,0),(.028,.021),X,Z)],'grime',28,2,1,cap=False); parts.append((inner,ro))
    n,secs=44,[]; rows=64
    vs,fs,mi=[],[],[]
    for i in range(rows+1):
        t=i/rows; y=-.06-t*.46; base=.0405+.034*t**.85
        for k in range(n):
            a=k*2*PI/n; fold=.0030*math.sin(y*150+math.sin(a*2+y*21)*1.5)*(.45+.55*math.sin(a+.6+y*9)**2)*(1-.35*t)+.0045*noise.noise(Vector((math.cos(a)*1.7,y*17,math.sin(a)*1.7))); r=base+fold*(min(1,i/4)); vs.append((math.cos(a)*r,y,math.sin(a)*r*.88-.045*t*t))
    for i in range(rows):
        for k in range(n): fs.append((i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k)); mi.append(1 if 15<=i<=17 else (2 if i in(14,18) else 0))
    sl=mesh('sleeve',vs,fs,['sleeve','orange','sleeve2'],mi); [setattr(p,'use_smooth',True) for p in sl.data.polygons]; parts.append((sl,ro))
    # armature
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
    o=join('ArmLMesh',[p[0] for p in parts]); o.parent=arm; m=o.modifiers.new('a','ARMATURE'); m.object=arm
    print('HAND TRIS',sum(len(p.vertices)-2 for p in o.data.polygons)); return arm
