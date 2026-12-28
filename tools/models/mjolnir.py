# Mjolnir: a heavy block of steel with broad chamfers, carved panels on the slopes at both ends, a short leather handle with a silver wire wound round it, a carved cap and a wrist strap.
# The handle runs along +Y (the fist at the origin), the head strikes along Z. Measured off the picture: length : height : handle = 1 : .585 : 1.25
from kit import *
L=.300; ZB=.1125; HX,HY=.0825,.0880; CH=.0190; INS=.0314; CE=.0125; GR=.0180 # length, where the slopes start, half width and half height, chamfer, how far the ends go in, chamfer there, radius of the grip
Y0,Y1=-.1020,.2720; HC=Y1+HY-.0005 # the cap, the top of the head, the middle of the head
def ring(z,a,b,c): return [(a,-b+c,z),(a,b-c,z),(a-c,b,z),(-a+c,b,z),(-a,b-c,z),(-a,-b+c,z),(-a+c,-b,z),(a-c,-b,z)]
def at(P): return [(x,y+HC,z) for x,y,z in P]
def frame(P,d,h0,h1,rim,floor,A): # a carved panel on a slanted face: a raised border and a sunk floor. P: its four corners, counter-clockwise from outside
    P=[Vector(p) for p in P]; n=(P[1]-P[0]).cross(P[3]-P[0]).normalized(); k=len(P)
    def inn(o):
        out=[]
        for i in range(k):
            a=(P[i]-P[i-1]).normalized(); b=(P[(i+1)%k]-P[i]).normalized(); na=n.cross(a); nb=n.cross(b); m=(na+nb); m/=1+na.dot(nb); out.append(P[i]+m*o)
        return out
    loops=[(inn(.0012),-.0015,0),(inn(.0014),h1,0),(inn(d-.0006),h1,0),(inn(d+.0004),h0,1),(inn(d+.0014),h0-.0001,1)]; vs=[];fs=[];mi=[]
    for Q,h,_ in loops: vs+=[tuple(q+n*h) for q in Q]
    for a in range(1,len(loops)):
        for j in range(k): fs.append(((a-1)*k+j,(a-1)*k+(j+1)%k,a*k+(j+1)%k,a*k+j)); mi.append(1 if a>3 else 0)
    q=(len(loops)-1)*k; fs.append(tuple(range(q,q+k))); mi.append(2)
    o=mesh('frame',vs,fs,[rim,'mjcut',floor],mi); A(finish(o,rim,.0004,1,None,50,False))
def head(A):
    R=[ring(-L/2,HX-INS,HY-INS,CE),ring(-ZB,HX,HY,CH),ring(ZB,HX,HY,CH),ring(L/2,HX-INS,HY-INS,CE)]; vs=[p for r in R for p in at(r)]; fs=[tuple(range(8))[::-1],tuple(range(24,32))]; mi=[2,2]
    for i in range(3):
        for j in range(8): fs.append((i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j)); mi.append(0 if i==1 else 3)
    o=finish(mesh('head',vs,fs,['mjsteel','mjedge','mjend','mjcorner'],mi),'mjsteel',.0017,2,'mjedge',20); C_=[]
    # fine cuts: on both flat sides a line under the top edge that steps down in the middle; on top one line across on either side of the handle, with a notch where it crosses the chamfer
    yt=HC-HY; Z1,Z2=.050,.0585; a,b=yt+CH+.0045,yt+CH+.0165; w=.0011
    for s in(-1,1):
        P=[(-ZB+.002,a),(-Z2-.004,a),(-Z2+.0035,a+.0045),(-Z1+.0045,a+.0045),(-Z1+.013,b),(Z1-.013,b),(Z1-.0045,a+.0045),(Z2-.0035,a+.0045),(Z2+.004,a),(ZB-.002,a)]
        for (z0,y0),(z1,y1) in zip(P,P[1:]): d=math.hypot(z1-z0,y1-y0); C_.append(cb((.0028,w,d+w*.6),(s*HX,(y0+y1)/2,(z0+z1)/2),(math.atan2(-(y1-y0),z1-z0),0,0),'mjcut'))
        for z in(-Z2,Z2): q=CH/2; C_.append(cb((.0052,CH*1.52,.0022),(s*(HX-q),yt+q,z),(0,0,-s*PI/4 if 0 else s*PI/4),'mjcut')); C_.append(cb((.0060,CH*.55,.0050),(s*(HX-q-.0050),yt+q-.0050,z-math.copysign(.0015,z)),(0,0,s*PI/4),'mjcut'))
    for z in(-Z2,Z2): C_.append(cb((HX*2-CH*2+.004,.0028,w),(0,yt,z),(0,0,0),'mjcut')); 
    o=cut(o,*C_); A(o)
    for s in(-1,1): # the slopes at the ends: four carved panels each
        r0,r1=at(ring(s*ZB,HX,HY,CH)),at(ring(s*L/2,HX-INS,HY-INS,CE))
        for j in(0,2,4,6): q=[r0[j],r0[j+1],r1[j+1],r1[j]]; q=q if s>0 else q[::-1]; frame(q,.0046,.0002,.0019,'mjrim','mjcarve',A)
def handle(A):
    n=36; t0,t1=Y0+.026,Y1-.0205; N=10; p=(t1-t0+.0120)/N; prof_=[(0,-.0006,0),(.004,.0011,1),(.020,.0019,1),(.050,.0021,1),(.080,.0019,1),(.096,.0011,1),(.100,-.0006,0),(.135,.0001,0),(.25,.0006,0),(.5,.0009,0),(.75,.0006,0),(.965,.0001,0)]; k=len(prof_); vs=[];fs=[];mi=[] # ten lengths of leather, a slanted silver ring between two of them
    rows=[(i,ph,h,m) for i in range(N) for ph,h,m in prof_]+[(N,0,-.0006,0)]
    for i,ph,h,m in rows:
        for j in range(n): a=j/n*2*PI; y=t0-.0120+(i+ph)*p; y+=.0030*math.sin(a+.6)*min(1,(i+ph)*1.5); g=GR*(1+.05*math.sin(max(0,min(1,(y-Y0)/(Y1-Y0)))*PI)); vs.append((math.cos(a)*(g+h),max(t0,min(t1,y)),math.sin(a)*(g+h)))
    for r in range(len(rows)-1):
        for j in range(n):
            q=(r*n+j,r*n+(j+1)%n,(r+1)*n+(j+1)%n,(r+1)*n+j); Y=[vs[v][1] for v in q]
            if max(Y)-min(Y)<1e-6: continue
            fs.append(q); mi.append(0 if rows[r][3] and rows[r+1][3] else 1)
    o=mesh('wrap',vs,fs,['mjsilver','mjleather'],mi); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for q in o.data.polygons: q.use_smooth=True
    sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(50)); mods(o); A(o)
    A(lathe([(0,t0-.002),(GR-.002,t0-.002),(GR-.002,t1+.002),(0,t1+.002)],(0,0,0),'mjcut','Y',18)) # what is under it
    # collar: worn silver that widens towards the head
    g=GR; A(lathe([(g-.001,-.0010),(g+.0022,-.0010),(g+.0028,.0004),(g+.0026,.0022),(g+.0012,.0032),(g+.0010,.0100),(g+.0018,.0148),(g+.0042,.0182),(g+.0066,.0206),(g+.0070,.0224),(g+.0060,.0232),(g-.001,.0232)],(0,Y1-.0222,0),'mjcollar','Y',40))
def cap(A):
    y=Y0; g=GR # the cup, wider towards the end, with a dark lip and a domed plate
    A(lathe([(g-.002,.0290),(g+.0014,.0290),(g+.0022,.0276),(g+.0022,.0250),(g+.0010,.0242),(g+.0014,.0170),(g+.0040,.0095),(g+.0058,.0060),(g+.0060,.0040),(g+.0036,.0028)],(0,y,0),'mjcap','Y',40))
    A(lathe([(g+.0030,.0036),(g+.0082,.0032),(g+.0092,.0014),(g+.0088,-.0010),(g+.0066,-.0024),(g+.0040,-.0026),(g+.0030,-.0040),(.0080,-.0066),(0,-.0072)],(0,y,0),['mjcapd','mjcap'],'Y',40,0,None,False,[0,0,0,0,0,1,1,1]))
    for s in(-1,1): # two carved tongues that run from the cup down over the leather: rings within rings, an eye in the middle
        def P(u,v,h): # u across (-1..1 of its width), v from the lip (0) to the tip (1)
            Y=y+.0046+v*.0520; a=u*1.16*(1-.60*v**1.35)*(1-.0*v); r=g+.0036+.0040*(1-v)**2+h; return (math.cos(a)*r*s,Y,math.sin(a)*r*s)
        def loop(f,n=36): # a rounded tongue drawn f times its size round the eye
            o=[]
            for i in range(n):
                a=i/n*2*PI; c,q=math.cos(a),math.sin(a); u=math.copysign(abs(c)**.62,c); v=.50+.50*math.copysign(abs(q)**.72,q); o.append((u*f,.40+(v-.40)*f))
            return o
        lv=[(1.0,-.0045,0),(1.0,.0008,0),(.955,.0016,0),(.86,.0016,0),(.83,.0004,1),(.79,.0004,1),(.76,.0013,0),(.66,.0015,0),(.63,.0003,1),(.58,.0003,1),(.55,.0013,0),(.46,.0016,0),(.42,.0004,1),(.33,.0003,1),(.30,.0014,0),(.17,.0024,0),(.02,.0026,0)]; n=36; vs=[];fs=[];mi=[]
        for f,h,_ in lv: vs+=[P(u,v,h) for u,v in loop(f,n)]
        for a in range(1,len(lv)):
            for j in range(n): fs.append(((a-1)*n+j,(a-1)*n+(j+1)%n,a*n+(j+1)%n,a*n+j)); mi.append(1 if lv[a][2] and lv[a-1][2] else 0)
        fs.append(tuple(range((len(lv)-1)*n,len(lv)*n))); mi.append(0); o=mesh('tongue',vs,fs,['mjcap','mjcut'],mi)
        for q in o.data.polygons: q.use_smooth=True
        sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(48)); mods(o); A(o)
        A(cyl(.0066,.0030,(0,y+.0142,s*(g+.0030)),'mjcap','Z',.0008,n=20)); A(cyl(.0046,.0036,(0,y+.0142,s*(g+.0032)),'mjcut','Z',.0003,n=16)) # the eyes the strap goes through
def strap(A): # hangs out behind; the game bends it
    y=Y0+.0142; z=GR+.0040; P=[(0,y+.001,z-.004),(0,y-.001,z+.004),(0,y-.012,z+.0095),(0,y-.040,z+.0125),(0,y-.080,z+.0110),(0,y-.118,z+.0050),(0,y-.146,z-.0070),(0,y-.156,0),(0,y-.146,-z+.0070),(0,y-.118,-z-.0050),(0,y-.080,-z-.0110),(0,y-.040,-z-.0125),(0,y-.012,-z-.0095),(0,y-.001,-z-.004),(0,y+.001,-z+.004)]
    Q=[Vector(p) for p in P]; secs=[]
    for i,p in enumerate(Q): d=(Q[min(i+1,14)]-Q[max(i-1,0)]).normalized(); u=min(i,14-i)/7; t=.95*math.sin(u*PI)*(1 if i<7 else -1); x=Matrix.Rotation(t,3,d)@Vector((1,0,0)); x=(x-d*x.dot(d)).normalized(); secs.append((p,(.0064,.0013),x,d.cross(x).normalized()))
    A(loft(secs,'mjstrap',12,5,2.6)); A(box((.0128,.0100,.0050),(0,y-.1555,0),'mjstrap',.0012,edge='mjworn')) # sewn together at the far end
def build():
    mat('mjsteel',(118,119,124),.46,.86); mat('mjend',(110,111,116),.44,.88); mat('mjcorner',(98,99,104),.48,.86); mat('mjedge',(196,198,203),.36,.95); mat('mjrim',(188,190,196),.36,.95); mat('mjcarve',(150,152,158),.42,.9); mat('mjcut',(20,19,22),.7,.4)
    mat('mjsilver',(214,215,220),.34,.95); mat('mjcollar',(168,169,174),.38,.92); mat('mjcap',(188,189,194),.38,.92); mat('mjcapd',(58,56,60),.5,.7); mat('mjleather',(50,32,29),.60); mat('mjstrap',(50,33,30),.7); mat('mjworn',(118,100,94),.7)
    g=empty('Mjolnir'); G=[]; head(G.append); handle(G.append); cap(G.append); join('MjolnirBody',G,(0,0,0),g); S=[]; strap(S.append); join('MjolnirStrap',S,(0,Y0+.0142,0),g)
    for n in('MjolnirBody','MjolnirStrap'): me=bpy.data.objects[n].data; me.calc_loop_triangles(); print('MJ',n,len(me.loop_triangles),[round(x,3) for x in bpy.data.objects[n].dimensions])
