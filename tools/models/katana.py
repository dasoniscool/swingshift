# The admin's katana and its sheath. Handle along +Y, blade forward, the edge hangs down (-Z), the back is up. The right hand holds the origin, just under the guard; the left one is at -.125.
# The sheath sits in the same place as the sword when the sword is all the way in.
from kit import *
Y0=.0985; L=.80; SORI=.036; HW=.0168  # where the steel leaves the collar, its length, how far it bends up, half its height
def bend(y): u=(y-Y0)/L; return SORI*u*u*(1 if u>0 else .15)
def lean(y): return math.atan(2*SORI*max((y-Y0)/L,0)/L)
def put(y,z,x=0): a=lean(y); return (x, y-math.sin(a)*z, bend(y)+math.cos(a)*z)
def mats():
    mat('katsteel',(120,126,138),.17,1.); mat('kathi',(24,12,16),.35,.8); mat('kathamon',(214,222,232),.34,.45); mat('katedge',(250,252,255),.12,.6); mat('katback',(70,75,86),.24,1.)
    mat('katgold',(224,170,72),.24,1.); mat('katgold2',(255,216,130),.18,1.); mat('katiron',(26,27,32),.42,.85); mat('katironedge',(92,96,108),.3,.95); mat('katsame',(222,214,198),.62); mat('katito',(16,16,21),.78); mat('katito2',(44,44,54),.7)
    mat('katlac',(9,8,11),.07,.15,coat=1.); mat('katlac2',(96,8,16),.12,.1); mat('kathorn',(20,18,20),.3); mat('katcord',(150,14,26),.72); mat('katcord2',(196,34,44),.66); mat('glow_kat',(255,40,46),.3,0,(255,26,34),3.4)
def cord(pts,r,m,n=8):  # a round string along any path
    P=[Vector(p) for p in pts]; vs=[]; F=[]; N=len(P); u=None
    for i,p in enumerate(P):
        d=(P[min(i+1,N-1)]-P[max(i-1,0)]).normalized(); u=(u-d*u.dot(d)).normalized() if u else d.orthogonal().normalized(); v=d.cross(u)
        for j in range(n): t=2*PI*j/n; vs.append(tuple(p+u*math.cos(t)*r+v*math.sin(t)*r))
    for i in range(N-1):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    F+=[tuple(range(n)),tuple((N-1)*n+j for j in range(n))]; o=mesh('cord',vs,F,m); [setattr(q,'use_smooth',True) for q in o.data.polygons]; return o
def wave(s):  # the hardened line: long waves with small cloves on them
    x=s*L*100; return .60+.10*math.sin(x*.47+.6)+.075*math.sin(x*1.13+1.9)+.05*max(0,math.sin(x*2.7+.4))**2-.03*math.sin(x*4.9)
def blade():
    K=.944; ST=[K*i/188 for i in range(188)]+[K+(1-K)*(1-(1-i/22)**1.5) for i in range(23)]; N=len(ST)-1; vs=[]; F=[]; mi=[]; n=14
    for i in range(N+1):
        s=ST[i]; w=HW*(1-.20*s); t=.0040*(1-.24*s); up=w; lo=-w; r=.30*w; y=Y0+L*s; g=min(max((s-.012)/.010,0),1)*min(max((.70-s)/.022,0),1); g=g*g*(3-2*g)
        if s>K:
            u=(s-K)/(1-K); lo=-w+(2*w*.985)*(1-math.sqrt(max(0,1-u**1.75))); r=r+(up-r)*u**1.3*.96; t*=max(1-u**2.2,.02)
        h=lo+(r-lo)*min(wave(s),.93)*(1 if s<=K else 1-.35*(s-K)/(1-K)); T=up-r; eh=lo+(h-lo)*.16
        P=[(0,lo),(t*.115,eh),(t*(h-lo)/max(r-lo,1e-5)*.98,h),(t,r),(t*(1-.03*g),r+.14*T),(t*(1-.62*g),r+.24*T),(t*(1-.62*g),r+.50*T),(t*(1-.03*g)*.97,r+.60*T),(t*.72,up*.93+r*.07)]
        ring=[P[0]]+P[1:]+[(0,up)]+[(-x,z) for x,z in P[:0:-1]]; n=len(ring)
        vs+=[put(y,z,x) for x,z in ring]
    band=[2,1,0,0,3,5,3,0,4]  # edge, hardened, steel, ridge, groove side, the light in the groove, side, steel, back
    for i in range(N):
        for j in range(n):
            a=i*n+j; b=i*n+(j+1)%n; F.append((a,b,b+n,a+n)); k=j if j<n//2 else n-1-j; m=band[k]; s=ST[i]; mi.append({3:3,5:5}.get(m,m) if .012<s<.715 or m not in(3,5) else 0)
    F.append(tuple(range(n-1,-1,-1))); mi.append(0); F.append(tuple(N*n+j for j in range(n))); mi.append(2)
    o=mesh('kblade',vs,F,['katsteel','kathamon','katedge','kathi','katback','glow_kat'],mi)
    for p in o.data.polygons: p.use_smooth=True
    sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(14)); mods(o); return o
def oval(y0,y1,a,b,m,bevel=.0006,edge=None,n=40): o=lathe([(0,y0),(1,y0),(1,y1),(0,y1)],(0,0,0),m,'Y',n); o.scale=(a,1,b); apply(o); return finish(o,m,bevel,2,edge) if bevel else o
def guard():
    # four lobes, four windows, a gold rim
    n=112; hole=(.0068,.0205); R=lambda a: .0395*(1-.045*math.cos(4*a)); rs=[.0,.36,.60,.90,1.]; bm=bmesh.new(); V=[]
    for i in range(n):
        a=2*PI*i/n; ca,sa=math.cos(a),math.sin(a); h=1/math.sqrt((ca/hole[0])**2+(sa/hole[1])**2); V.append([bm.verts.new((ca*(h+(R(a)-h)*q),0,sa*(h+(R(a)-h)*q))) for q in rs])
    for i in range(n):
        a=2*PI*(i+.5)/n; d=abs(((a+PI/4)%(PI/2))-PI/4); win=(d>.17)  # windows on the diagonals
        for j in range(4):
            if j in(1,2) and d>.205: continue
            bm.faces.new((V[i][j],V[(i+1)%n][j],V[(i+1)%n][j+1],V[i][j+1]))
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces); me=bpy.data.meshes.new('tsuba'); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new('tsuba',me); C().collection.objects.link(o); me.materials.append(M['katiron']); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0046; s.offset=0; mods(o); finish(o,'katiron',.0008,2,'katironedge'); o.location=(0,.0790,0); apply(o,True)
    pts=[(math.cos(2*PI*i/n)*R(2*PI*i/n),.0790,math.sin(2*PI*i/n)*R(2*PI*i/n)) for i in range(n+1)]; rim=cord(pts,.0021,'katgold',8); return [o,rim]
def hilt():
    G=[]; y0,y1=-.186,.0655; prof_=lambda y: 1-.10*math.exp(-((y+.070)/.075)**2)+.05*((y+.06)/.12)**2
    N=40; core=[]; 
    st=[(y0+(y1-y0)*i/N) for i in range(N+1)]; vs=[];F=[]; n=28
    for y in st:
        k=prof_(y)
        for j in range(n): a=2*PI*j/n; vs.append((math.cos(a)*.0118*k,y,math.sin(a)*.0172*k))
    for i in range(N):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
    c=mesh('same',vs,F,'katsame'); [setattr(p,'use_smooth',True) for p in c.data.polygons]; G.append(c)
    # little nodes of the ray skin, where the wrap lets them through
    pitch=.0440; top=.0585; low=-.172
    for sgn in(1,-1):
        for ph in(0,PI):
            m=104; vs=[];F=[];mi=[]
            for i in range(m+1):
                y=top+(low-top)*i/m; a=sgn*2*PI*(top-y)/pitch+ph; k=prof_(y); over=.0008*math.cos(2*a+(0 if sgn>0 else PI)); ex,ez=.0118*k+.0013+over,.0172*k+.0013+over
                p=Vector((math.cos(a)*ex,y,math.sin(a)*ez)); d=Vector((-math.sin(a)*ex*sgn,-pitch/(2*PI),math.cos(a)*ez*sgn)).normalized(); nn=Vector((math.cos(a)/ex,0,math.sin(a)/ez)).normalized(); b=d.cross(nn).normalized(); w=.0043
                for q,h in((-w,-.0008),(-w*.86,.0009),(-w*.25,.0013),(w*.25,.0013),(w*.86,.0009),(w,-.0008)): vs.append(tuple(p+b*q+nn*h))
            for i in range(m):
                for j in range(5): F.append((i*6+j,i*6+j+1,i*6+6+j+1,i*6+6+j)); mi.append(1 if j==2 else 0)
            o=mesh('ito',vs,F,['katito','katito2'],mi); [setattr(p,'use_smooth',True) for p in o.data.polygons]; G.append(o)
    # collar and cap, both iron with a gold line; ornaments under the wrap; the cord's knot
    G.append(oval(.0585,.0735,.0142,.0200,'katiron',.0010,'katironedge')); G.append(oval(.0590,.0612,.0147,.0205,'katgold',.0004)); G.append(oval(.0708,.0728,.0147,.0205,'katgold',.0004))
    cap=lathe([(0,-.1985),(.0088,-.1978),(.0128,-.1945),(.0140,-.1885),(.0140,-.1735),(.0,-.1735)],(0,0,0),'katiron','Y',36,.0007,'katironedge'); cap.scale=(1.,1,1.42); apply(cap); G.append(cap); G.append(oval(-.1762,-.1738,.0146,.0205,'katgold',.0004))
    for s in(-1,1):
        G+=[ball(q,(s*.0119,y0,z),'katgold2',(.62,1.75,1),14) for y1 in(-.0310,-.1190) for q,y0,z in((.0036,y1,0),(.0030,y1+.0072,.0016),(.0030,y1-.0072,-.0016),(.0020,y1+.0132,.0006),(.0020,y1-.0132,-.0006))]
        o=ball(.0052,(s*.0135,-.186,0),'katito'); o.scale=(.55,1,1); G.append(o)
    return G
def sword():
    mats(); G=[blade()]+guard()+hilt()
    G.append(oval(.0735,.0758,.0168,.0228,'katgold2',.0004)); G.append(oval(.0822,.0845,.0168,.0228,'katgold2',.0004))
    # the collar that holds it in the sheath
    v=[]; 
    for y,k in((.0845,1.),(.1120,.93)):
        for x,z in((0,-.0178),(.0052,-.0110),(.0056,.0070),(.0044,.0168),(0,.0182),(-.0044,.0168),(-.0056,.0070),(-.0052,-.0110)): v.append((x*k,y,z*k+bend(y)))
    f=[(i,(i+1)%8,8+(i+1)%8,8+i) for i in range(8)]+[tuple(range(7,-1,-1)),tuple(range(8,16))]; G.append(finish(mesh('habaki',v,f,'katgold'),'katgold',.0007,2,'katgold2'))
    r=join('Sword',G); empty('SwTip',put(Y0+L,.012),r); empty('SwBase',(0,Y0,0),r); return r
def sheath():
    G=[]; y0,y1=.0862,Y0+L+.030; N=60; n=36; rows=[]
    def ring(y,a,b,vs): 
        for j in range(n): t=2*PI*j/n; c,s=math.cos(t),math.sin(t); vs.append(put(y,math.copysign(abs(s)**.86,s)*b,math.copysign(abs(c)**.86,c)*a))
    vs=[];F=[];mi=[]
    for i in range(N+1): y=y0+(y1-y0)*i/N; k=1-.14*(i/N); ring(y,.0136*k,.0238*k,vs)
    for i in range(N):
        for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j)); mi.append(0)
    o=mesh('saya',vs,F,['katlac'],mi); [setattr(p,'use_smooth',True) for p in o.data.polygons]; G.append(o)
    def band(ya,yb,m,ex=.0008,bev=.0005):
        k=lambda y:1-.14*(y-y0)/(y1-y0); vs=[]; ys=[ya,ya+.0006,yb-.0006,yb]; e=[0,ex,ex,0]; F=[]
        for y,q in zip(ys,e): ring(y,.0136*k(y)+q,.0238*k(y)+q,vs)
        for i in range(3):
            for j in range(n): F.append((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j))
        o=mesh('band',vs,F,m); [setattr(p,'use_smooth',True) for p in o.data.polygons]; sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(35)); mods(o); G.append(o)
    # the mouth: horn, with the dark slot in it
    band(y0,y0+.018,'kathorn',.0014); band(y0+.018,y0+.0205,'katgold',.0017); vs=[]; ring(y0,.0136,.0238,vs); ring(y0-.0004,.0058,.0185,vs); ring(y0+.02,.0050,.0178,vs); F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(2) for j in range(n)]; m=mesh('mouth',vs,F,['kathorn','katiron'],[0]*n+[1]*n); G.append(m)
    # lacquer lines and three bright cuts across it, the owner's mark
    for y in(.262,.268): band(y,y+.0024,'katlac2',.0004)
    for y in(.60,.612,.624): band(y,y+.0052,'glow_kat' if y==.612 else 'katlac2',.0004)
    # the end: iron with gold
    band(y1-.052,y1-.0495,'katgold',.0012); vs=[]; ks=[(y1-.0495,1.,.0009),(y1-.010,1.,.0011),(y1,.94,.0008),(y1+.0045,.70,0),(y1+.0060,.30,0)]
    for y,k,e in ks: q=.86; ring(y,.0136*q*k+e,.0238*q*k+e,vs)
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(4) for j in range(n)]+[tuple(4*n+j for j in range(n))]; o=mesh('kojiri',vs,F,'katiron'); [setattr(p,'use_smooth',True) for p in o.data.polygons]; G.append(o)
    # the knob on its outer side and the cord through it
    yk=.196; G.append(box((.0105,.026,.0125),put(yk,.006,-.0170),'kathorn',.0030)); G.append(torus(.0046,.0012,put(yk,.006,-.0195),'katgold','Y',18,8))
    for i in range(5): y=yk-.020-.0062*i; k=1-.14*(y-y0)/(y1-y0); pts=[put(y+.0012*math.sin(2*PI*j/24),math.sin(2*PI*j/24)*(.0238*k+.0020),math.cos(2*PI*j/24)*(.0136*k+.0020)) for j in range(25)]; G.append(cord(pts,.0029,'katcord' if i%2 else 'katcord2',7))
    for q,(dx,dz,l) in enumerate(((-.010,-.016,.15),(-.004,-.028,.19))):
        p0=Vector(put(yk,.004,-.0205)); pts=[p0+Vector((dx*math.sin(u*PI)*1.2-.004*u,l*u*.75,dz*u*1.2-.05*math.sin(u*PI)*.55)) for u in [i/16 for i in range(17)]]; G.append(cord(pts,.0026,'katcord2' if q else 'katcord',7)); e=pts[-1]; G.append(lathe([(0,0),(.0042,.001),(.0046,.006),(.0030,.010),(.0050,.030),(0,.031)],tuple(e-Vector((0,.002,0))),'katcord','Y',12))
    return join('Saya',G)
def build(): sword(); sheath()
