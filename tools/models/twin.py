# The double-bladed sword. Two blades, one long grip, and the grip comes apart in the middle: the front half flies, the chain between the halves is stored in the handle.
# Grip along +Y, the origin in the middle where it splits. Blade A points forward and its cutting edge hangs down (-Z); half B is the same thing turned round, so whichever way it spins both edges lead.
from kit import *
Y0=.262; L=.70; H=.0088 # where the blade starts, how long it is, half its thickness
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(max(0,min(1,(x-a)/(b-a))))
def edge(u): # the belly: narrow at the guard, wide past the middle, then up to the point
    z=-(.034+.052*sm(.02,.66,u)); return z if u<.66 else z+(.086+.066)*(1-math.sqrt(max(0,1-((u-.66)/.34)**2)))
def back(u): return .032-.010*math.sin(PI*min(u/.5,1))*.8+.034*sm(.45,1,u)-.016*math.exp(-((u-.80)/.09)**2)
def half(flip):
    G=[]; add=G.append; N=46; us=[(i/N) for i in range(N+1)]
    vs=[]; F=[]; mi=[]; K=8 # round each cross section: edge, bevel line, groove, ridge, back and the same on the other side
    for u in us:
        e,b=edge(u),back(u); 
        if u>.999: e=b=(e+b)/2
        w=b-e; k=min(1,(1-u)/.16)**.6 if u>.84 else 1; h=H*k*(1-.25*u); y=Y0+u*L
        for x,z in ((0,e),(h*.80,e+w*.36),(h,e+w*.60),(h*.72,b-w*.05),(0,b),(-h*.72,b-w*.05),(-h,e+w*.60),(-h*.80,e+w*.36)): vs.append((x,y,z))
    for i in range(N):
        for q in range(K):
            a,b=i*K+q,i*K+(q+1)%K; F.append((a,b,b+K,a+K)); mi.append(1 if q in(0,7) else 2 if q in(3,4) else 0)
    F.append(tuple(range(K))[::-1]); mi.append(0); o=mesh('blade',vs,F,['twinsteel','twinedge','twindark'],mi); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free()
    for p in o.data.polygons: p.use_smooth=True
    sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(16)); add(o)
    for s in(-1,1): # a groove down the flat, light at the bottom of it, broken into three
        for a,b in((.05,.30),(.335,.56),(.595,.74)):
            for wd,m,up in((.0068,'twindark',.0004),(.0026,'glow_twin',.0010)):
                P=[]; Q=[]; n=10; t0,t1=(a,b) if m=='twindark' else (a+.012,b-.012)
                for i in range(n+1):
                    u=t0+(t1-t0)*i/n; e,bk=edge(u),back(u); w=bk-e; z=e+w*.62; f=min(1,i/1.2,(n-i)/1.2)*.85+.15; x=s*(H*(1-.25*u)+up); P.append((x,Y0+u*L,z-wd*f)); Q.append((x,Y0+u*L,z+wd*f*.8))
                add(mesh('groove',P+Q,[(i,i+1,n+2+i,n+1+i) for i in range(n)],m))
        # teeth cut into the back near the guard
    for i in range(3):
        u=.045+i*.052; z=back(u); add(prof([(Y0+u*L,z-.006),(Y0+(u+.040)*L,z-.006),(Y0+(u+.012)*L,z+.020-.004*i)],.0085,'twindark',.0010,0,2,'twinedge',30))
    # the guard: two horns that sweep towards the blade, a gold heart between them
    for s in(-1,1):
        horn=[(Y0-.030,s*.010),(Y0-.034,s*.040),(Y0-.020,s*.068),(Y0+.022,s*.090),(Y0+.012,s*.070),(Y0+.006,s*.046),(Y0+.010,s*.020)]; add(prof(horn,.022,'twindark',.0026,0,3,'twingold',30))
        add(prof([(Y0-.026,s*.022),(Y0-.022,s*.040),(Y0-.010,s*.058),(Y0-.004,s*.042),(Y0-.008,s*.022)],.0262,'twingold',.0014,0,2,'twinedge',30))
    lt=lambda pr,m,n=32,e=None: add(lathe(pr,(0,0,0),m,'Y',n,.0005 if e else 0,e))
    lt([(.010,Y0-.052),(.0190,Y0-.050),(.0214,Y0-.044),(.0214,Y0-.034),(.0176,Y0-.031),(.0176,Y0-.026),(.0222,Y0-.022),(.0240,Y0-.010),(.0205,Y0+.006),(.0120,Y0+.016)],'twindark',32,'twingold')
    for s in(-1,1): add(ball(.0098,(s*.0200,Y0-.016,0),'glow_twin',(.55,1,1),18)); add(torus(.0105,.0018,(s*.0205,Y0-.016,0),'twingold','X',24,6))
    # the grip: cord over leather, crossed, so that diamonds of leather show through
    y0,y1=.034,Y0-.052; lt([(.0140,y0),(.0158,y0+.01),(.0165,(y0+y1)/2),(.0158,y1-.01),(.0140,y1)],'twinhide',28); n=9; st=(y1-y0-.006)/n
    for d in(-1,1):
        P=[]; m=n*10
        for i in range(m+1):
            a=d*i/10*PI+(.0 if d>0 else PI); y=y0+.003+st*i/10; r=.0172+.0012*abs(math.sin(a)) + (.0006 if d>0 else 0); P.append((math.sin(a)*r,y,math.cos(a)*r))
        vs=[]; F=[]
        for i,p in enumerate(P):
            q=Vector(P[min(i+1,m)])-Vector(P[max(i-1,0)]); q.normalize(); nr=Vector((p[0],0,p[2])).normalized(); sd=q.cross(nr).normalized()
            for x,z in((-.0052,-.0016),(-.0040,.0008),(.0040,.0008),(.0052,-.0016)): vs.append(tuple(Vector(p)+sd*x+nr*z))
            if i: 
                for j in range(3): F.append((i*4-4+j,i*4-3+j,i*4+1+j,i*4+j))
        c=mesh('cord',vs,F,'twincord'); 
        for p in c.data.polygons: p.use_smooth=True
        add(c)
    # the collar where the halves meet, with claws that lock, and the socket the chain comes out of
    lt([(.0085,.0012),(.0190,.0012),(.0212,.0040),(.0212,.0130),(.0186,.0155),(.0186,.0205),(.0206,.0230),(.0206,.0300),(.0175,.0345),(.0100,.0360)],'twingold',36,'twindark'); lt([(.0001,.0050),(.0100,.0050),(.0100,.0012),(.0086,.0008)],'twindark',24)
    for i in range(6): a=i*PI/3; add(box((.0052,.0110,.0030),(math.sin(a)*.0214,.0086,math.cos(a)*.0214),'twindark',.0006,rot=(0,a,0)))
    add(torus(.0172,.0013,(0,.0180,0),'glow_twin','Y',32,6))
    g=bpy.data.objects['Twin']; o=join('TwinB' if flip else 'TwinA',G,(0,0,0),g)
    if flip:
        me=bpy.data.objects['TwinB'].data
        for v in me.vertices: v.co=Vector((v.co.x,-v.co.y,-v.co.z))
        me.update()
def build():
    mat('twinsteel',(120,126,138),.30,1.); mat('twinedge',(226,232,240),.16,1.); mat('twindark',(34,34,42),.42,.85); mat('twingold',(214,160,74),.26,1.); mat('twinhide',(26,18,22),.8); mat('twincord',(168,22,38),.72); mat('glow_twin',(255,60,70),.3,0,(255,30,46),4.)
    empty('Twin'); half(False); half(True)
    # one link of the chain: a stretched ring, long along Y
    R=.0165; r=.0046; P=[]; F=[]; n=14; k=5
    for i in range(n):
        a=i*2*PI/n; c=Vector((math.sin(a)*R,(.026 if math.cos(a)>0 else -.026)+math.cos(a)*R,0)); d=Vector((math.sin(a),math.cos(a),0))
        for j in range(k): b=j*2*PI/k; P.append(tuple(c+d*math.cos(b)*r+Vector((0,0,1))*math.sin(b)*r))
    for i in range(n):
        for j in range(k): F.append((i*k+j,i*k+(j+1)%k,((i+1)%n)*k+(j+1)%k,((i+1)%n)*k+j))
    l=mesh('link',P,F,'twinsteel')
    for p in l.data.polygons: p.use_smooth=True
    join('TwinLink',[l])
    for n in('TwinA','TwinB','TwinLink'):
        o=bpy.data.objects[n]; o.data.calc_loop_triangles(); print(n,'tris',len(o.data.loop_triangles),[m.name for m in o.data.materials],[round(x,3) for x in o.dimensions])
