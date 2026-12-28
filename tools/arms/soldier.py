# The soldier of Free For All, our own design: sculpted fine (stitches, piping, webbing, cloth that really buckled), then baked onto a light skin.  blender -b --factory-startup -P tools/arms/soldier.py -- <work folder> [look|all]
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import numpy as np, garment; from garment import drape, soft
from trooper import BONES, DIR, SHO, ELB, WRI, HIP, KNE, ANK, sm, torso, armw, legw, rigid, side, mats, X, Y, Z; from hands import hand
T0 = time.time(); PARTS = [] # (name, fine object, triangles of the light one, weights)
def add(name, o, k, w): o.name = name; PARTS.append((name,o,k,w)); return o
_r = np.random.default_rng(3).random(4096); _p = np.random.default_rng(4).permutation(4096)
def n3(P, k, s=0):
    P = np.asarray(P)*k+s*7.31; i = np.floor(P).astype(int); f = P-i; f = f*f*(3-2*f); o = 0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): o = o+_r[(_p[(_p[(i[...,0]+a)&4095]+i[...,1]+b)&4095]+i[...,2]+c)&4095]*(f[...,0] if a else 1-f[...,0])*(f[...,1] if b else 1-f[...,1])*(f[...,2] if c else 1-f[...,2])
    return o*2-1
def fb(P, k, s=0): return n3(P,k,s)*.55+n3(P,k*2.1,s+1)*.28+n3(P,k*4.3,s+2)*.17
def obj(P, F, m, name='o', smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata(np.asarray(P).tolist(),[],np.asarray(F).tolist()); me.materials.append(M[m] if m in M else bpy.data.materials[m]); me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); me.update(); o = bpy.data.objects.new(name,me); C().collection.objects.link(o); return o
def co(o): a = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
def setco(o, P): o.data.vertices.foreach_set('co',np.asarray(P).ravel()); o.data.update(); return o
def dress(o, m): o.data.materials.clear(); o.data.materials.append(M[m]); return o
def grid(P, m, wrap=False, name='o'): # [rows, cols, 3], outside = rows x cols
    a, b = P.shape[:2]; i = np.arange(a*b).reshape(a,b); j = np.roll(i,-1,1) if wrap else i[:,1:]; i_ = i if wrap else i[:,:-1]; return obj(P.reshape(-1,3),np.stack([i_[:-1],j[:-1],j[1:],i_[1:]],-1).reshape(-1,4),m,name)
def cube(h, step): # a box surface as a fine grid, denser at its edges
    V, F = [], []; k = 0
    for ax in range(3):
        u, v = [i for i in range(3) if i != ax]; nu, nv = (max(4,min(110,int(2*h[i]/step))) for i in (u,v)); e = lambda n: (lambda t: np.sign(t)*(1-(1-abs(t))**1.5))(np.linspace(-1,1,n+1))
        for s in (-1,1):
            A, B = np.meshgrid(e(nu),e(nv),indexing='ij'); Q = np.zeros((*A.shape,3)); Q[...,ax] = s; Q[...,u] = A; Q[...,v] = B; i = k+np.arange(A.size).reshape(A.shape); f = np.stack([i[:-1,:-1],i[1:,:-1],i[1:,1:],i[:-1,1:]],-1).reshape(-1,4); F.append(f if (s > 0) == (ax != 1) else f[:,::-1]); V.append(Q.reshape(-1,3)); k += A.size
    return np.concatenate(V), np.concatenate(F)
def puff(size, m, r=.007, bulge=.006, step=.0022, pipe=.0013, stitch=.0007, wr=.0014, seed=0, taper=(1,1), hug=0., shape=None, side_=1, inset=.009): # something sewn and filled: +y is its front
    h = np.array(size)/2; Q, F = cube(h,step); r = min(r,h.min()*.95); q = Q*h; c = np.clip(q,-(h-r),h-r); d = q-c; l = np.linalg.norm(d,axis=1,keepdims=True); P = c+np.where(l > 1e-9,d/np.maximum(l,1e-9),0)*r; x, y, z = Q.T; f = np.clip((y-.6)/.4,0,1); lx, lz = h[0]-abs(P[:,0]), h[2]-abs(P[:,2]); e = np.minimum(lx,lz); g = (1-x**4)*(1-z**4); P[:,1] += y*bulge*g
    n = f*(l[:,0] >= 0); P[:,1] += f*(pipe*np.exp(-((e-.0035)/.0017)**2)-stitch*np.exp(-((e-inset)/.0011)**2)*(.75+.25*np.sign(np.sin((P[:,0]+P[:,2])*2400))))
    P[:,0] += np.sign(x)*(abs(x) > .99)*bulge*.5*(1-z**4)*(1-y**4); w = fb(P+seed*.37,55,seed)*wr+fb(P*np.array([1,1,2.2])+seed*.11,24,seed+3)*wr*1.3; P += np.stack([w*.3,w*(.4+.6*abs(y)),w*.3],1)*(1-np.exp(-(e/.006)**2))[:,None]; t = (z+1)/2; P[:,0] *= taper[0]*(1-t)+taper[1]*t
    if shape: P = shape(P,Q)
    P[:,1] -= hug*P[:,0]**2; o = obj(P,F,m); sel(o); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.remove_doubles(threshold=1e-6); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); return o
def place(o, p, a=0., rot=(0,0,0)): o.rotation_euler = (rot[0],rot[1],a+rot[2]); o.location = p; apply(o,True); return o
def web(path, w, t, m='t_strap', tack=None, side_=(1,0,0), n=60): # a woven strap along a path: ribbed edge, slightly domed
    P = np.array(path,float); d = np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; u = np.linspace(0,d[-1],max(4,int(d[-1]/.002))); C_ = np.stack([np.interp(u,d,P[:,i]) for i in range(3)],1)
    for _ in range(12 if len(P) > 2 else 0): C_[1:-1] = .5*C_[1:-1]+.25*(C_[2:]+C_[:-2])
    D = np.gradient(C_,axis=0); D /= np.linalg.norm(D,axis=1,keepdims=True); S = np.array(side_,float); S = S-D*(D@S)[:,None]; S /= np.linalg.norm(S,axis=1,keepdims=True); N = np.cross(S,D); a = np.array([(-1,-1),(-1,.55),(-.93,1.),(-.82,.72),(-.4,.8),(0,.82),(.4,.8),(.82,.72),(.93,1.),(1,.55),(1,-1)]); lift = np.zeros(len(u))
    if tack: lift = abs(np.sin(math.pi*u/tack))**.4*.0012-.0006
    G = C_[:,None]+S[:,None]*(a[None,:,0,None]*w/2)+N[:,None]*((a[None,:,1]*t/2+(a[None,:,1] > 0)*lift[:,None])[...,None]); return grid(G,m,True)
def buckle(p, w, a=0., m='t_hard', rot=(0,0,0)): # a side-release buckle
    L = [box((w*1.10,.0075,.022),(0,.003,.010),m,.0025,seg=2), box((w*.92,.0060,.030),(0,.003,-.012),m,.0025,seg=2), box((w*.30,.0085,.017),(-w*.50,.003,-.004),m,.002,seg=2), box((w*.30,.0085,.017),(w*.50,.003,-.004),m,.002,seg=2), box((w*1.0,.0050,.0050),(0,.0068,.021),m,.0015,seg=2), box((w*.55,.0030,.004),(0,.0072,.006),m,.001,seg=2)]; return place(join('b',L),p,a,rot)
def tubew(pts, r, m, n=10, sub=6): return sweep(pts,r,r,m,(1,0,0) if abs(pts[-1][0]-pts[0][0]) < .5*math.dist(pts[0],pts[-1]) else (0,0,1),n,sub,1)
def seam(o, rows_, cols, js, depth=.0011): # a sewn seam along a tube: a groove with a row of stitches each side
    P = co(o).reshape(rows_,cols,3); c = P.mean(1,keepdims=True); N = P-c; N /= np.linalg.norm(N,axis=-1,keepdims=True); i = np.arange(rows_)
    for j in js: P[:,j%cols] -= N[:,j%cols]*depth; [P.__setitem__((slice(None),(j+k)%cols),P[:,(j+k)%cols]+N[:,(j+k)%cols]*(.0007*(i%2))[:,None]) for k in (-1,1)]
    return setco(o,P.reshape(-1,3))
def dense(o, lv=1): m = o.modifiers.new('s','SUBSURF'); m.levels = m.render_levels = lv; mods(o); return o
def tubes(name, secs, m, **k): o = drape(name,secs,**k); return dress(o,m)
def at_(s): d = side(DIR,s); Q = side(SHO,s); W_ = d.cross(Y).normalized(); s_ = 1 if W_.z > 0 else -1; return d, W_, s_, (lambda t, o=0, y=0: Q+d*t+W_*o+Y*y)
# ── body
def clothes():
    S = [(.865,.186,.134,0),(.930,.184,.133,0),(1.00,.166,.122,.002),(1.08,.158,.114,.003),(1.18,.164,.117,.002),(1.30,.180,.123,0),(1.395,.186,.118,-.008),(1.446,.158,.102,-.012),(1.486,.108,.088,-.012)]; o = tubes('coat',[((0,cy,z),(rx,ry),X,Y) for z,rx,ry,cy in S][::-1],'t_coat',step=.0075,long=.03,wide=.02,pin=(.03,.0),gather=[(.80,.10,.10),(.93,.05,.10)],inner=.95,seed=5,outer=1.14); add('coat',dense(o),1500,torso)
    cl = drape('collar',[((0,cy,z),(a,b),X,Y) for z,a,b,cy in ((1.562,.084,.090,.000),(1.545,.086,.092,-.001),(1.505,.089,.090,-.006),(1.475,.104,.092,-.010),(1.452,.140,.100,-.012))],step=.0055,long=.10,wide=.02,inner=.96,outer=1.2,pin=(.03,.05),seed=15,slip=.008); cl = dense(dress(cl,'t_coat')); so_ = cl.modifiers.new('t','SOLIDIFY'); so_.thickness = .006; so_.offset = -1; mods(cl); add('collar',cl,700,torso)
    for s, n in ((-1,'L'),(1,'R')):
        d, W_, s_, at = at_(s); SL = [(at(-.100,-.024*s_,.004),(.050,.050)),(at(-.055,-.012*s_,.003),(.067,.064)),(at(.010),(.069,.067)),(at(.120),(.061,.061)),(at(.220),(.055,.056)),(at(.285,0,-.003),(.054,.056)),(at(.350),(.053,.053)),(at(.450),(.046,.045)),(at(.528),(.040,.038))]
        o = tubes('sleeve'+n,[(c,r,W_,Y) for c, r in SL],'t_coat',step=.0062,long=.05,wide=.04,pin=(.06,.03),gather=[(.60,.10,.16),(.90,.07,.14),(.22,.08,.05)],bend=.35,seed=11+s,grav=tuple(np.array(d)*.3+np.array((0,0,-.8))),inner=.91,outer=1.26); k = len(o.data.vertices); add('sleeve'+n,dense(o),1700,armw(s,n))
        add('cuff'+n,join('c',[loft([(at(.516),(.0370,.0360),W_,Y),(at(.520),(.0405,.0390),W_,Y),(at(.545),(.0400,.0385),W_,Y),(at(.549),(.034,.033),W_,Y)],'t_coat',48,4,1.05,cap=False),loft([(at(.527),(.0408,.0393),W_,Y),(at(.529),(.0422,.0406),W_,Y),(at(.541),(.0420,.0404),W_,Y),(at(.543),(.0405,.0390),W_,Y)],'t_strap',48,3,1.05,cap=False),place(box((.026,.006,.013),(0,0,0),'t_hard',.002,seg=2),at(.535,.040*s_),0,(0,0,0))]),160,rigid('Fore'+n))
        # sleeve pocket with a loop field and the band of the side one plays for
        pk = puff((.078,.016,.098),'t_coat',.006,.004,seed=3+s,wr=.002); fl = place(puff((.082,.010,.034),'t_coat',.004,.003,seed=9+s),(0,.009,.040)); lp = place(puff((.056,.004,.040),'t_strap',.0015,.0005,.0014,.0004,.0002,.0006),(0,.0125,-.012)); j = join('p',[pk,fl,lp]); B = Matrix((tuple(-W_*0+Y*-s),tuple(W_*s_),tuple(-d))).transposed().to_4x4(); j.data.transform(B); j.data.transform(Matrix.Translation(at(.092,.066*s_,.002))); add('pocket'+n,j,260,rigid('Arm'+n))
        bd = drape('band',[(at(t_),(r,r),W_,Y) for t_, r in ((.150,.0660),(.165,.0655),(.200,.0630),(.215,.0620))],step=.004,long=.05,wide=.03,inner=.97,pin=(.05,.05),seed=30+s,its=(60,30),slip=.004); add('band'+n,dense(dress(bd,'t_tag')),240,rigid('Arm'+n))
        # elbow: a sewn-in pad
        e = place(puff((.080,.018,.120),'t_vest',.008,.012,seed=17,hug=6.,wr=.001),(0,0,0)); e.data.transform(Matrix((tuple(W_*1),tuple(-Y),tuple(d))).transposed().to_4x4()); e.data.transform(Matrix.Translation(at(.290,0,-.050))); sel(e); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.mesh.normals_make_consistent(inside=False); bpy.ops.object.mode_set(mode='OBJECT'); add('elbow'+n,e,180,armw(s,n))
        # trousers
        cx = lambda z: s*(HIP.x+(KNE.x-HIP.x)*(HIP.z-z)/(HIP.z-KNE.z)) if z > KNE.z else s*(KNE.x+(ANK.x-KNE.x)*(KNE.z-z)/(KNE.z-ANK.z)); cy = lambda z: .004+(.008)*(HIP.z-z)/.418 if z > KNE.z else .012-.034*(KNE.z-z)/.414
        L = [(.985,.072,.100),(.930,.086,.104),(.860,.092,.104),(.760,.086,.096),(.650,.074,.082),(.560,.066,.073),(.512,.065,.073),(.460,.062,.068),(.380,.065,.075),(.300,.062,.070),(.240,.062,.068),(.212,.056,.062),(.196,.047,.054)]
        o = tubes('leg'+n,[((cx(z)*(1 if z < .95 else .84),cy(z),z),(a,b),X,Y) for z,a,b in L],'t_pants',step=.0070,long=.05,wide=.04,pin=(.05,.02),gather=[(.60,.09,.13),(.90,.08,.24),(.12,.07,.06)],bend=.35,seed=21+s*2,inner=.91,outer=1.25); add('leg'+n,dense(o),2100,legw(s,n))
        cp = join('cargo',[puff((.150,.030,.180),'t_pants',.008,.010,seed=6+s,wr=.0035,taper=(1,.95)),place(puff((.156,.012,.062),'t_pants',.005,.004,seed=8+s,wr=.002),(0,.018,.066)),place(puff((.010,.012,.165),'t_pants',.004,.002,seed=2),(0,.017,-.012)),*[place(puff((.020,.006,.020),'t_strap',.002,.001,.0015,.0004,.0002,.0002),(q,.0300,.044)) for q in (-.045,.045)]]); place(cp,(s*.182,-.006,.715),-s*PI/2+s*.18); add('cargo'+n,cp,420,rigid('Leg'+n))
        # knee pad: a hard cap with ribs over a soft one
        def dome(P, Q): P[:,1] += .024*np.clip(1-Q[:,0]**2*.9,0,1)*np.clip(1-Q[:,2]**2*.7,0,1)*(Q[:,1] > -.5); return P
        so = puff((.124,.022,.165),'t_vest',.009,.006,seed=4,hug=5.,shape=dome,wr=.001); hd = place(puff((.098,.014,.112),'t_pad',.006,.004,.0018,.0016,.0,0,seed=1,hug=6.,shape=dome,inset=.02),(0,.014,.006)); rb = [place(puff((.052-.006*abs(i),.006,.007),'t_pad',.0028,.001,.0012,0,0,0),(0,.0475-.0016*i*i,.006+i*.018)) for i in (-2,-1,0,1,2)]; add('knee'+n,place(join('k',[so,hd,*rb]),(cx(.505),.066,.505)),460,rigid('Shin'+n))
        for z, w in ((.565,'Leg'),(.446,'Shin')): add('kstrap%s%d'%(n,z*100),join('s',[loft([((cx(z),cy(z),z+q),(.0735+e_,.0795+e_),X,Y) for q, e_ in ((-.0125,0),(-.012,.003),(-.004,.0022),(.004,.0022),(.012,.003),(.0125,0))],'t_strap',64,2,1.05,cap=False),buckle((cx(z)+s*.079,cy(z)-.02,z),.022,-s*PI/2)]),150,rigid(w+n))
        boot(s,n,cx)
        w = lambda v, n=n: {'Shin'+n:sm(.095,.150,v.z),'Foot'+n:1-sm(.095,.150,v.z)}
    P = shellz([(.850,.112,.090,0),(.880,.148,.112,0),(.930,.168,.121,0),(1.00,.160,.115,0)],'t_pants',90,14,True); q = co(P); setco(P,q+np.stack([q[:,0],q[:,1],0*q[:,2]],1)/np.maximum(np.linalg.norm(q[:,:2],axis=1,keepdims=True),1e-6)*(fb(q*np.array([1,1,.6]),26)*.006)[:,None]); add('seat',P,420,rigid('Hips'))
def shellz(secs, m, n=60, sub=6, cap=False, sq=1.12): return loft([((0,cy,z),(rx,ry),X,Y) for z, rx, ry, cy in secs],m,n,sub,sq,cap=cap)
def boot(s, n, cx):
    a = side(ANK,s); w = lambda v: {'Shin'+n:sm(.095,.150,v.z),'Foot'+n:1-sm(.095,.150,v.z)}; R = np.random.default_rng(5+s)
    # one skin from the shaft to the toe: rows run down the leg and out along the foot
    sec = [((a.x,a.y-.002,.262),(.049,.055),0),((a.x,a.y-.002,.240),(.052,.058),0),((a.x,a.y-.002,.185),(.0485,.056),0),((a.x,a.y,.135),(.046,.060),.10),((a.x,a.y+.008,.098),(.045,.066),.45),((a.x+s*.001,a.y+.036,.074),(.0455,.060),.95),((a.x+s*.003,a.y+.070,.056),(.0485,.047),1.25),((a.x+s*.005,a.y+.102,.045),(.0500,.036),1.42),((a.x+s*.005,a.y+.134,.038),(.0455,.028),1.52),((a.x+s*.003,a.y+.156,.032),(.033,.020),1.56),((a.x+s*.002,a.y+.165,.030),(.012,.008),1.57)]
    up = loft([(c,r,X,Vector((0,math.cos(t),math.sin(t)))) for c, r, t in sec],'t_boot',72,7,1.12); heel = ball(.050,(a.x,a.y-.030,.052),'t_boot',(.92,1.02,1.0),40); sk = blob([up,heel,box((.080,.190,.030),(a.x+s*.002,a.y+.046,.030),'t_boot',.012)],'t_boot',.0022,3,1.); P = co(sk); z = P[:,2]; y = P[:,1]-a.y; N = np.empty(len(P)*3); sk.data.vertices.foreach_get('normal',N); N = N.reshape(-1,3)
    crease = np.exp(-((y-.072)/.022)**2)*np.clip((z-.045)/.02,0,1)*np.sin(y*420+fb(P,40)*4)*.0011+np.exp(-((z-.150)/.035)**2)*np.sin(z*330+fb(P,30)*5)*.0011; pan = -.0012*np.exp(-((z-.105-.35*np.clip(y,-.06,.05))/.0022)**2)*(y < .055)-.0012*np.exp(-((y-.098-.25*(z-.05))/.0020)**2); toe = .0016*sm_(.098,.104,y); setco(sk,P+N*(crease+pan+toe+fb(P,90)*.0006)[:,None]); L = [sk]
    L.append(web([(a.x,a.y-.060,.215),(a.x,a.y-.064,.265),(a.x,a.y-.056,.278),(a.x,a.y-.050,.262)],.022,.003,'t_strap')); tg = place(puff((.050,.012,.120),'t_strap',.005,.004,seed=4,wr=.001),(a.x,a.y+.052,.225),0,(.06,0,0)); L.append(tg)
    ey = [(.066,.082),(.060,.112),(.0575,.142),(.056,.172),(.0555,.202),(.0555,.232)]; f = lambda i, q: (a.x+q*(.021+.002*(i > 1)),a.y+ey[i][0]+.004+(.014 if i == 0 else 0),ey[i][1])
    for i in range(6): L += [torus(.0042,.0016,f(i,q),'t_metal','Y',14,8) for q in (-1,1)]
    for i in range(5):
        for q in (-1,1): p0, p1 = f(i,q), f(i+1,-q); L.append(tubew([p0,((p0[0]+p1[0])/2,max(p0[1],p1[1])+.007+(.002 if q > 0 else 0),(p0[2]+p1[2])/2),p1],.0021,'t_strap',8,5))
    for q in (-1,1): L.append(tubew([(a.x,a.y+.066,.236),(a.x+q*.016,a.y+.072,.247),(a.x+q*.024,a.y+.070,.234),(a.x+q*.010,a.y+.068,.232),(a.x+q*.020,a.y+.073,.214)],.0019,'t_strap',8,6))
    add('boot'+n,join('b',L),1500,w)
    O = np.array([(-.036,-.074),(-.020,-.084),(.020,-.084),(.038,-.072),(.043,-.030),(.042,.020),(.050,.070),(.053,.105),(.046,.142),(.028,.168),(.004,.176),(-.020,.170),(-.038,.148),(-.046,.110),(-.044,.070),(-.036,.020),(-.039,-.030)])*np.array([s,1]); O = O if s > 0 else O[::-1]; t = np.linspace(0,len(O),240,False); c = lambda k: O[(np.floor(t).astype(int)+k)%len(O)]; u = (t%1)[:,None]; E_ = .5*((2*c(0))+(-c(-1)+c(1))*u+(2*c(-1)-5*c(0)+4*c(1)-c(2))*u*u+(-c(-1)+3*c(0)-3*c(1)+c(2))*u**3); cc = E_.mean(0); lug = (np.sin(np.arange(240)*2*PI/240*30) > 0)*1.; rowsz = [(.0,.90,0),(.0,.965,1),(.004,.985,1),(.014,.99,1),(.0165,.985,0),(.019,1.0,0),(.027,1.0,0),(.030,.985,0),(.031,.93,0)]
    G = np.stack([np.concatenate([cc+(E_-cc)*(k-.035*lug*g_)[:,None] if False else cc+(E_-cc)*(k-.035*(1-lug)*g_)[:,None],np.full((240,1),z+.0)+(((E_[:,1]-.09).clip(0)*.10))[:,None]],1) for z, k, g_ in rowsz]); G[...,0] += a.x; G[...,1] += a.y; so = grid(G,'t_sole',True); B = G[0].mean(0); k = len(so.data.vertices); add('sole'+n,so,420,rigid('Foot'+n))
    bt = obj(np.r_[G[0],B[None]],[(240,(i+1)%240,i) for i in range(240)],'t_sole'); add('tread'+n,bt,60,rigid('Foot'+n))
def sm_(a, b, x): t = np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
# ── what he carries
def molle(x0, x1, y, zs, hug=0., m='t_strap', c=.038): # rows of webbing sewn down every few centimetres, following a curved front
    k = max(2,round((x1-x0)/c)+1); xs = np.linspace(x0,x1,(k-1)*9+1); return [web([(x,y-hug*x*x,z) for x in xs],.0245,.0022,m,(x1-x0)/(k-1),side_=(0,0,1)) for z in zs]
def magpouch(p, a, seed, m='t_pouch'): # open top: a curved magazine held by a shock cord
    L = [puff((.078,.034,.128),m,.007,.004,seed=seed,wr=.0022), place(puff((.082,.038,.030),m,.005,.002,seed=seed+4),(0,.001,-.045)), place(box((.060,.020,.075),(0,0,0),'t_hard',.004,seg=2),(0,-.001,.078)), *[place(box((.0035,.0215,.060),(0,0,0),'t_hard',.001,seg=1),(q,-.001,.083)) for q in (-.018,0,.018)], place(box((.064,.024,.010),(0,0,0),'t_hard',.003,seg=2),(0,-.001,.116)), web([(-.028,.0235,-.01),(-.028,.0225,.050),(-.028,.012,.112),(0,.013,.123),(.028,.012,.112),(.028,.0225,.050),(.028,.0235,-.01)],.006,.0025,'t_strap'), web([(0,.0225,-.060),(0,.0262,.0),(0,.0215,.060)],.020,.002,'t_strap',.024)]; return place(join('m',L),p,a)
def flappouch(w, d, h, p, a, seed, m='t_pouch', bk=True):
    L = [puff((w,d,h),m,.008,.006,seed=seed,wr=.0024), place(puff((w*1.05,d*.55+.012,h*.40),m,.006,.004,seed=seed+7,wr=.0016),(0,d*.30,h*.32)), *[web([(q,d/2+.003,-h*.48),(q,d/2+.0082,-h*.15),(q,d*.575+.0125,h*.05)],.018,.002,'t_strap') for q in ((0,) if w < .1 else (-w*.27,w*.27))]]
    if bk: L += [buckle((q,d*.575+.0125,h*.08),.018) for q in ((0,) if w < .1 else (-w*.27,w*.27))]
    return place(join('p',L),p,a)
def vest():
    ch = rigid('Chest'); hp = rigid('Hips'); HG = 1.25
    def cutc(P, Q): t = np.clip((P[:,2]-.055)/.11,0,1); P[:,0] *= 1-.36*t**1.2; return P # corners taken off at the shoulders
    for s in (1,-1): o = puff((.292,.046,.345),'t_vest',.013,.006,.0028,.0016,.0008,.0016,seed=3+s,hug=HG,shape=cutc,inset=.012); place(o,(0,(.130 if s > 0 else -.142),1.265),0 if s > 0 else PI); add('plate%d'%s,o,620,ch)
    add('wfront',join('w',molle(-.128,.128,.1605,(1.136,1.176,1.216,1.256),HG)),420,ch); add('wback',join('w',[place(o,(0,0,0),PI) for o in molle(-.120,.120,.1690,(1.110,1.150),HG)]),180,ch)
    add('loop',place(puff((.170,.005,.060),'t_strap',.002,.0004,.0014,.0005,.0003,.0004,hug=HG),(0,.1610,1.372)),70,ch); add('patch',place(join('p',[puff((.074,.004,.042),'t_tag',.0015,.0003,.0010,.0009,.0003,.0002,inset=.005),place(puff((.030,.003,.004),'t_strap',.001,0,.001,0,0,0),(0,.002,.006)),place(puff((.044,.003,.004),'t_strap',.001,0,.001,0,0,0),(0,.002,-.006))]),(-.036,.1645,1.372)),60,ch)
    for s in (-1,1): # side panels, shoulder pads
        for i, z in enumerate((1.115,1.178,1.241)): o = puff((.190,.016,.058),'t_vest',.006,.003,seed=5+i+s,hug=4.2,wr=.0012); add('cum%d%d'%(s,i),place(join('c',[o,web([(x,.0128-4.2*x*x,0) for x in np.linspace(-.085,.085,31)],.0245,.0022,'t_strap',.038,side_=(0,0,1))]),(s*.192,-.004,z),-s*PI/2),190,ch)
        pth = [(s*.088,.146,1.385),(s*.096,.122,1.452),(s*.103,.045,1.503),(s*.105,-.040,1.505),(s*.098,-.115,1.452),(s*.086,-.150,1.385)]; o = web(pth,.062,.018,'t_vest'); q = co(o); setco(o,q+np.array([0,0,1])*(fb(q,40,s)*.0014)[:,None]); add('strap%d'%s,join('s',[o,web([(x*1.0,y*1.075,z+.011) for x,y,z in pth],.026,.0025,'t_strap',.04),buckle((s*.094,.150,1.425),.030,0,'t_hard',(-.45,0,0))]),420,ch)
    for i, x in enumerate((-.088,0,.088)): add('mag%d'%i,magpouch((x,.176-HG*x*x*1.0,1.160),-x*1.6,40+i),420,ch)
    add('admin',flappouch(.120,.024,.070,(.046,.166,1.312),-.10,61,bk=False),200,ch)
    # radio with cable and talk button, grenade, shears, torch
    rd = join('r',[puff((.052,.036,.105),'t_pouch',.007,.003,seed=71),place(box((.046,.030,.060),(0,0,0),'t_hard',.005,seg=3),(0,0,.072)),cyl(.0075,.012,(-.014,0,.108),'t_hard','Z',.002,n=20),cyl(.0060,.010,(.010,.004,.107),'t_pad','Z',.0015,n=20),web([(-.017,.0225,-.02),(-.017,.0225,.045),(-.017,.016,.080),(.017,.016,.080),(.017,.0225,.045),(.017,.0225,-.02)],.010,.002,'t_strap')]); add('radio',place(rd,(-.112,.156,1.318),.22),420,ch)
    add('aerial',tube(Vector((-.126,.154,1.425)),Vector((-.136,.128,1.600)),.0040,.0026,'t_hard',12,.0005),40,ch); add('cable',tubew([(-.104,.160,1.424),(-.080,.178,1.445),(-.052,.176,1.420),(-.050,.170,1.392),(-.070,.150,1.440),(-.082,.110,1.488),(-.084,.060,1.530)],.0030,'t_hard',10,10),200,ch); add('ptt',place(join('q',[box((.030,.016,.044),(0,0,0),'t_hard',.005,seg=3),cyl(.0095,.006,(0,.010,.004),'t_pad','Y',.002,n=24)]),(-.050,.176,1.402),.05),110,ch)
    add('knife',place(join('k',[box((.026,.012,.112),(0,0,0),'t_hard',.004,seg=2),box((.030,.020,.012),(0,0,.060),'t_hard',.003,seg=2),loft([((0,0,.066+z),(r,r*.72),X,Y) for z, r in ((0,.011),(.012,.013),(.030,.0115),(.050,.0125),(.068,.0135),(.078,.010))],'t_pad',24,4,1.2)]),(.128,.146,1.360),-.35,(0,.12,0)),240,ch)
    # belt, holster, pouches
    add('belt',join('b',[loft([((0,.002,.978+q),(.186+e,.139+e),X,Y) for q, e in ((-.026,-.006),(-.025,.004),(-.012,.007),(.012,.007),(.025,.004),(.026,-.006))],'t_vest',120,4,1.12,cap=False),loft([((0,.002,.978+q),(.1935+e,.1465+e),X,Y) for q, e in ((-.0135,-.002),(-.013,.0016),(0,.001),(.013,.0016),(.0135,-.002))],'t_strap',120,2,1.12,cap=False),place(join('c',[box((.050,.012,.040),(0,0,0),'t_hard',.004,seg=3),box((.020,.010,.046),(-.028,-.001,0),'t_metal',.003,seg=2),box((.020,.010,.046),(.028,-.001,0),'t_metal',.003,seg=2)]),(0,.152,.978))]),480,hp)
    for i, (a, w, d, h) in enumerate(((.78,.080,.042,.110),(-.78,.080,.042,.110),(2.20,.110,.055,.130),(-2.20,.110,.055,.130),(3.14,.150,.050,.110))): add('bp%d'%i,flappouch(w,d,h,(-math.sin(a)*.200,math.cos(a)*.150,.962),a,80+i),330,hp)
    hl = join('h',[puff((.030,.075,.170),'t_hard',.008,.002,.0022,.0008,0,0,taper=(.8,1.05),inset=.02),box((.012,.092,.120),(-.020,0,.03),'t_hard',.004,seg=2),*[cyl(.0045,.006,(.016,y,z),'t_metal','X',.001,n=16) for y, z in ((-.024,.05),(.024,.05),(0,-.05))],box((.026,.044,.030),(.0,-.004,.092),'t_pad',.006,seg=3,rot=(.2,0,0)),loft([((0,-.018-.16*z,.095+z),(.0135,.021),X,Y) for z in (0,.02,.045,.070,.078)],'t_pad',28,5,1.35),torus(.017,.0030,(0,.020,.090),'t_hard','X',24,10)]); add('holster',place(hl,(.216,.010,.800),0,(0,.05,0)),560,rigid('LegR'))
    for z in (.842,.752): add('hs%d'%(z*100),loft([((.101,.004,z+q),(.0965+e,.108+e),X,Y) for q, e in ((-.0145,0),(-.014,.0035),(0,.0026),(.014,.0035),(.0145,0))],'t_strap',72,2,1.05,cap=False),110,rigid('LegR'))
    # assault pack: main bag, front bag, straps, a rolled mat
    pk = join('k',[puff((.250,.110,.330),'t_pouch',.026,.012,.0034,.0016,.0008,.005,seed=90,taper=(1,.88)),place(puff((.200,.055,.170),'t_pouch',.018,.010,.0030,.0016,.0008,.004,seed=93),(0,.074,-.060)),place(puff((.190,.040,.090),'t_pouch',.014,.006,.0028,.0014,.0008,.003,seed=95),(0,.064,.090)),tubew([(-.118,.030,-.10),(-.112,.034,.06),(-.085,.034,.150),(0,.034,.172),(.085,.034,.150),(.112,.034,.06),(.118,.030,-.10)],.0030,'t_strap',10,10),tubew([(-.080,.099,.010),(0,.103,.026),(.080,.099,.010)],.0026,'t_strap',10,8),*[q for s in (-1,1) for q in (web([(s*.082,-.050,.172),(s*.080,.030,.172),(s*.078,.082,.120),(s*.078,.092,.0),(s*.078,.104,-.08),(s*.078,.060,-.166),(s*.078,-.050,-.168)],.022,.0025,'t_strap'),buckle((s*.078,.098,.028),.022))]]); add('pack',place(pk,(0,-.232,1.290),PI),1500,ch); add('wpack',join('w',[place(o,(0,0,0),PI) for o in molle(-.076,.076,.350,(1.205,1.245))]),120,ch)
    rl = drape('roll',[((x,-.235,1.085),(r,r),Y,Z) for x, r in ((-.165,.040),(-.155,.050),(-.08,.052),(0,.050),(.08,.052),(.155,.050),(.165,.040))],step=.006,long=.05,wide=.05,inner=.95,pin=(.03,.03),seed=8,grav=(0,0,-.5),its=(80,40),slip=.006); add('roll',join('r',[dense(dress(rl,'t_coat')),*[loft([((s*.085+q,-.235,1.085),(.054+e,.054+e),Y,Z) for q, e in ((-.0125,-.002),(-.012,.002),(0,.001),(.012,.002),(.0125,-.002))],'t_strap',48,2,1.0,cap=False) for s in (-1,1)]]),520,ch)
    for s, n in ((-1,'L'),(1,'R')): f = hand(s); q = co(f); N = np.empty(len(q)*3); f.data.vertices.foreach_get('normal',N); setco(f,q+N.reshape(-1,3)*(fb(q,120,s)*.0005+fb(q,45,s)*.0007)[:,None]); add('fist'+n,f,2300,rigid('Hand'+n))
# ── head
HEADS = ('face','goggles','lens','gband','helmet','pads','rail-1','rail1','cup-1','cup1','arm-1','arm1','chin-1','chin1','mic','shroud','cords','strobe','battery')
def head():
    hd = rigid('Head'); nk = lambda v: {'Chest':(1-sm(1.47,1.52,v.z)),'Neck':sm(1.47,1.52,v.z)*(1-sm(1.56,1.61,v.z)),'Head':sm(1.56,1.61,v.z)}
    g_ = drape('gaiter',[((0,cy,z),(a,b),X,Y) for z,a,b,cy in ((1.588,.064,.078,.004),(1.570,.069,.080,.002),(1.545,.074,.081,-.001),(1.515,.078,.083,-.005),(1.490,.077,.081,-.007),(1.472,.074,.078,-.010))],step=.0050,long=.30,wide=.06,inner=.92,outer=1.17,pin=(.03,.03),seed=9,bend=.4,slip=.016); add('gaiter',dense(dress(g_,'t_mask')),1100,nk)
    a = np.linspace(0,2*PI,200,False); v = np.linspace(.02,.995,130)*PI; A, V_ = np.meshgrid(a,v); h = -np.cos(V_); r = np.sin(V_)**.80; ca, sa = np.cos(A), np.sin(A); fr = np.clip(sa,0,1); g = lambda x, c, w: np.exp(-((x-c)/w)**2); jaw = np.clip(-h,0,1); wx = .0765*r*(1-.16*jaw**1.6); wy = .0975*r; PX = ca*wx; PY = sa*wy; PZ = h*.122
    ax = abs(PX); f3 = fr**2; PY += f3*(.010*g(PZ,-.082,.024)*g(PX,0,.026)+.005*g(PZ,.026,.012)*g(ax,.026,.020)-.011*g(PZ,.004,.015)*g(ax,.031,.015)+.006*g(PZ,-.022,.020)*g(ax,.040,.016)-.004*g(PZ,-.054,.006)*g(PX,0,.028)+.006*g(PZ,-.046,.007)*g(PX,0,.022)+.005*g(PZ,-.061,.007)*g(PX,0,.018)); no = g(PX,0,.0115+.006*np.clip(-(PZ+.012)/.03,0,1)); PY += f3*no*.026*np.where(PZ > -.026,np.exp(-((PZ+.026)/.032)**2),np.exp(-((PZ+.026)/.0085)**2)); PY += .006*(sa < 0)*r*g(PZ,.02,.06); PX += np.sign(PX)*(-.006*g(PZ,.016,.03)*fr**.5)
    P = np.stack([PX,PY+.006,PZ+1.692],-1); N_ = np.stack([ca*r,sa*r,h],-1); st = np.clip(fb(P*np.array([1,1,2.6]),42,5),-.2,1)*g(PZ,-.075,.05)*.0030+fb(P,28,8)*.0012; P += N_*st[...,None]; add('face',grid(P[:,::1],'t_mask',True),1500,hd)
    # goggles: foam, frame, a curved lens, a wide band
    u = np.linspace(-1,1,90); top = lambda u: .0305-.010*abs(u)**3.2; bot = lambda u: -.0330+.0205*np.exp(-(u/.20)**2)+.012*abs(u)**3; wrap = lambda u, o: (np.sin(u*1.13)*(.0830+o),np.cos(u*1.13)*(.0850+o)+.028)
    def lens(o, k, bul, m, n=26, flip=False):
        t = np.linspace(0,1,n); G = np.zeros((n,len(u),3))
        for i, q in enumerate(t): z = (bot(u)*(1-q)+top(u)*q); z = z*k; w = o+bul*np.sin(PI*q)**.6*(1-u**6); x, y = wrap(u*(1-(1-k)*.9),w); G[i] = np.stack([x,y,z+1.700],-1)
        return grid(G[:,::-1] if not flip else G,m)
    ln = lens(.0135,.86,.0045,'t_lens',flip=True); th = np.linspace(0,1,240,False); 
    def ringz(k, o): # the outline once round
        U = np.r_[u,u[::-1]]; Zt = np.r_[top(u),bot(u)[::-1]]; d = np.r_[0,np.cumsum(np.hypot(np.diff(U*.09),np.diff(Zt)))]; L_ = d[-1]+math.hypot((U[0]-U[-1])*.09,Zt[0]-Zt[-1]); t = th*L_; U2 = np.interp(t,np.r_[d,L_],np.r_[U,U[0]]); Z2 = np.interp(t,np.r_[d,L_],np.r_[Zt,Zt[0]])
        for _ in range(8): U2 = .5*U2+.25*(np.roll(U2,1)+np.roll(U2,-1)); Z2 = .5*Z2+.25*(np.roll(Z2,1)+np.roll(Z2,-1))
        x, y = wrap(U2*(1-(1-k)*.9),o); return np.stack([x,y,Z2*k+1.700],-1)
    fm = grid(np.stack([ringz(k,o) for k, o in ((1.02,-.012),(1.10,-.006),(1.12,.004),(1.10,.012),(1.05,.0165),(.97,.0185),(.90,.0175),(.875,.0140),(.86,.0100))]),'t_hard',True); fo = grid(np.stack([ringz(k,o) for k, o in ((.96,-.020),(1.04,-.022),(1.09,-.018),(1.09,-.010))]),'t_pad',True)
    add('goggles',join('g',[fm,fo,*[place(box((.012,.010,.030),(0,0,0),'t_hard',.003,seg=2),(s*.0905,.052,1.700),-s*.9) for s in (-1,1)]]),760,hd); add('lens',ln,220,hd)
    an = np.linspace(.42,2*PI-.42,170); bd = np.stack([np.stack([np.sin(an)*(.0925+o),np.cos(an)*(.1130+o)-.002,np.full_like(an,1.702+z)+.018*(1-np.cos(an))/2],-1) for z, o in ((-.018,.0),(-.018,.0035),(-.012,.0030),(0,.0026),(.012,.0030),(.018,.0035),(.018,.0))]); add('gband',grid(bd,'t_strap'),260,hd)
    # helmet, cut high over the ears: shell, rim, cover seams, loop fields, rails, mount, cords
    n = 260; a = np.linspace(0,2*PI,n,False); fy = np.sin(a); back = np.clip(-fy,0,1); front = np.clip(fy,0,1); ear = np.exp(-((fy+.10)/.34)**2); rim = 1.744+.004*front-.054*sm_(.25,.95,back)-.006*ear; R_ = np.array([.1175,.1420]); cz = 1.706; H = 1.846-cz; rowsn = 100
    def dome(t, o=0.): # t = 0 rim .. 1 crown
        z0 = np.arcsin(np.clip((rim-cz)/H,-.9,.9)); e = z0+(PI/2-z0)*t; c = np.cos(e)**.92; x = np.cos(a)*(R_[0]+o)*c; y = np.sin(a)*(R_[1]+o)*c-.010; z = cz+np.sin(e)*(H+o); return np.stack([x,y,z],-1)
    ts = np.linspace(0,1,rowsn)**1.0; G = np.stack([dome(min(t,.997)) for t in ts]); Nn = G-np.array([0,-.010,cz-.02]); Nn /= np.linalg.norm(Nn,axis=-1,keepdims=True); x, y, z = G[...,0], G[...,1], G[...,2]; sl = np.zeros_like(x)
    for q in (-.040,.040): sl += -.0013*np.exp(-((x-q-.10*(x/ .12)*0)/.0013)**2)+.0007*(np.exp(-((x-q-.0042)/.0010)**2)+np.exp(-((x-q+.0042)/.0010)**2))*(np.sin(y*1700) > 0)
    def field(cx_, cy_, w, h, k): d = np.minimum(w/2-abs(k(x,y,z)[0]-cx_),h/2-abs(k(x,y,z)[1]-cy_)); return sm_(0,.0012,d)*.0016
    sl += field(0,-.01,.052,.115,lambda x,y,z: (x,y))*(z > 1.78); sl += (field(.02,1.775,.070,.040,lambda x,y,z: (y,z))+field(-.075,1.750,.060,.046,lambda x,y,z: (y,z)))*(abs(x) > .06); sl += field(0,1.728,.090,.040,lambda x,y,z: (x,z))*(y < -.10); sl += fb(G,34,4)*.0011+fb(G*np.array([1,1,2]),70,6)*.0005; G = G+Nn*sl[...,None]
    inn = np.stack([dome(0,.0),dome(0,.0022)+np.array([0,0,-.0015]),dome(0,.0022)+np.array([0,0,.007]),dome(.012,.0010)]); lip = np.stack([dome(0,-.012),dome(0,-.010)+np.array([0,0,-.0015]),dome(0,.0)+np.array([0,0,-.0025])]); shellG = np.concatenate([np.stack([dome(.25,-.012),dome(.1,-.012)]),lip,G]); hs = grid(shellG,'t_helm',True); rimo = grid(np.stack([dome(0,-.004)+np.array([0,0,-.0032]),dome(0,.0008)+np.array([0,0,-.0036]),dome(0,.0030)+np.array([0,0,-.0015]),dome(0,.0030)+np.array([0,0,.0030]),dome(0,.0012)+np.array([0,0,.0052])]),'t_pad',True); add('helmet',join('h',[hs,rimo]),1900,hd)
    pad = [place(puff((.055,.014,.050),'t_pad',.006,.004,seed=2,wr=.001,hug=4),p,a_) for p, a_ in (((0,.108,1.762),0),((.088,.040,1.765),-1.2),((-.088,.040,1.765),1.2),((0,-.122,1.715),PI))]; add('pads',join('p',pad),160,hd)
    for s in (-1,1):
        rail_ = [web([(s*(.1165-.55*(y_+.0)**2*1.0),y_-.010,1.768-.10*max(0,-y_)*1.0) for y_ in np.linspace(-.075,.060,20)],.024,.0075,'t_hard',side_=(0,.1,1))]; rail_ += [cyl(.0042,.005,(s*(.1215-.55*y_*y_),y_-.010,1.768-.10*max(0,-y_)),'t_metal','X',.001,n=16) for y_ in (-.062,.050)]; rail_ += [place(box((.004,.012,.012),(0,0,0),'t_pad',.001,seg=1),(s*(.1205-.55*y_*y_),y_-.010,1.768-.10*max(0,-y_))) for y_ in (-.036,-.012,.012,.034)]; add('rail%d'%s,join('r',rail_),200,hd)
        cup = join('c',[puff((.070,.030,.088),'t_hard',.013,.006,.0022,.0,.0,0,seed=2,inset=.02),place(puff((.050,.010,.062),'t_vest',.006,.004,.0016,.0012,.0006,.0004),(0,.017,.002)),place(puff((.074,.022,.092),'t_pad',.009,.003,.0025,0,0,.001),(0,-.018,0)),place(box((.006,.006,.050),(0,.022,0),'t_hard',.002,seg=2),(.022,0,0)),cyl(.0065,.008,(-.018,.020,-.026),'t_hard','Y',.0015,n=18)]); add('cup%d'%s,place(cup,(s*.0995,-.004,1.690),-s*PI/2,(0,.0,0)),420,hd); add('arm%d'%s,tubew([(s*.114,-.006,1.734),(s*.121,-.012,1.752),(s*.119,-.018,1.768)],.0040,'t_metal',10,6),60,hd)
        add('chin%d'%s,join('s',[web([(s*.102,.036,1.752),(s*.096,.054,1.700),(s*.076,.078,1.630),(s*.040,.098,1.588),(0,.104,1.580)],.015,.0025,'t_strap',side_=(0,.5,.3)),web([(s*.106,-.052,1.735),(s*.100,-.020,1.655),(s*.085,.052,1.640)],.014,.0025,'t_strap',side_=(0,.7,.3)),buckle((s*.080,.074,1.640),.015,-s*.9,'t_hard',(0,0,0))]),300,hd)
    add('mic',join('m',[tubew([(-.106,.022,1.664),(-.098,.070,1.640),(-.066,.108,1.628),(-.034,.122,1.630)],.0026,'t_hard',10,8),dense(ball(.0095,(-.030,.1225,1.630),'t_pad',(1.35,.85,.95),20))]),170,hd)
    sh = join('n',[place(puff((.044,.010,.046),'t_hard',.004,.001,.0018,.0008,0,0,inset=.02),(0,0,0)),box((.030,.010,.030),(0,.006,-.002),'t_hard',.003,seg=2),box((.016,.012,.022),(0,.010,-.002),'t_pad',.002,seg=2),*[cyl(.0030,.004,(q,.006,z_),'t_metal','Y',.0008,n=14) for q in (-.017,.017) for z_ in (-.016,.018)]]); add('shroud',place(sh,(0,.1290,1.787),0,(.52,0,0)),240,hd)
    add('cords',join('c',[tubew([(s*.060,.098,1.790),(s*.075,.030,1.830),(s*.070,-.045,1.828),(s*.052,-.110,1.780)],.0022,'t_strap',8,10) for s in (-1,1)]+[tubew([(-.075,.030,1.830),(0,.040,1.850),(.075,.030,1.830)],.0022,'t_strap',8,8)]),200,hd)
    add('strobe',place(join('s',[box((.034,.046,.016),(0,0,0),'t_hard',.005,seg=3),box((.022,.020,.008),(0,.006,.010),'t_metal',.003,seg=2)]),(.0,-.052,1.848),0,(-.32,0,0)),90,hd); add('battery',place(join('b',[puff((.086,.030,.046),'t_pouch',.008,.004,.0020,.0012,.0006,.001,seed=5,hug=5),place(puff((.050,.003,.022),'t_tag',.001,0,.001,.0005,.0002,0,hug=5,inset=.004),(0,.019,0))]),(0,-.158,1.742),PI),190,hd)
def model(): mats(); clothes(); print('CLOTH',round(time.time()-T0,1),flush=True); vest(); print('GEAR',round(time.time()-T0,1),flush=True); head(); [o.data.transform(Matrix.Translation(o.location*0+Vector((0,0,-.032)))) if False else setattr(o,'location',o.location+Vector((0,0,-.032))) for k_,o,_,_ in PARTS if k_ in HEADS]; [apply(o,True) for _,o,_,_ in PARTS]; [C().scene.collection.objects.link(o) for _,o,_,_ in PARTS if not o.users_collection]; print('SCULPT',tris([o for _,o,_,_ in PARTS]),'triangles',len(PARTS),'parts',round(time.time()-T0,1),flush=True)
def studio(res=(560,980), samples=24):
    s = C().scene; s.render.engine = 'CYCLES'; p = C().preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d,'use',d.type != 'CPU') for d in p.devices]; s.cycles.device = 'GPU'; s.cycles.samples = samples; s.cycles.use_denoising = True; s.render.use_persistent_data = True; s.render.resolution_x, s.render.resolution_y = res; w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.55,.63,.74,1); w.node_tree.nodes['Background'].inputs[1].default_value = .7; s.view_settings.view_transform = 'AgX'
    l = bpy.data.lights.new('sun','SUN'); l.energy = 4.2; l.angle = .02; l.color = (1,.92,.80); o = bpy.data.objects.new('sun',l); o.rotation_euler = (.85,.0,2.5); C().collection.objects.link(o); c = bpy.data.objects.new('cam',bpy.data.cameras.new('cam')); C().collection.objects.link(c); s.camera = c; return c
def shoot(c, folder, name, views):
    for i, (p, t, l) in enumerate(views): c.location = p; c.rotation_euler = (Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); c.data.lens = l; C().scene.render.filepath = f'{folder}/{name}{i}.png'; bpy.ops.render.render(write_still=True)
VIEWS = [((1.5,3.4,1.5),(0,0,.93),62),((-1.7,-3.3,1.6),(0,0,.93),62),((.55,1.15,1.72),(0,.03,1.56),62),((-.75,1.5,1.35),(0,.03,1.25),50)]
if __name__ == '__main__':
    out, what = (sys.argv[sys.argv.index('--')+1:]+['look'])[:2]; bpy.ops.wm.read_factory_settings(use_empty=True); fmats(); model()
    if what == 'look': c = studio(); shoot(c,out,'hi',VIEWS); print('PICTURES',round(time.time()-T0,1))
    else: import bake; bake.run(PARTS,out)
