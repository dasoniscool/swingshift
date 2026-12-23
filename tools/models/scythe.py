# Death's scythe: two hooked bat wings of dark violet steel on a shaft of twisted roots, a claw at the butt and a long spike on top.
# Shaft along +Y (spike forward), the great blade hangs down (-Z). The lower hand holds the origin. The outline is traced from the picture (scythe.json): a along the shaft, d towards the blade, in units of U.
from kit import *
import json, numpy as np
from mathutils.geometry import delaunay_2d_cdt
U=.0017; O=170
def P(a,d,x=0): return Vector((x*U,(a-O)*U,-d*U))
AX=np.array([.327,-.945])/np.hypot(.327,.945); NX=np.array([-AX[1],AX[0]])
def I(x,y): r=np.array([x-75.,y-985.]); return float(r@AX),float(r@NX) # a pixel of the picture
def K(x,y): return I(x/2+150,y/2) # a pixel of its enlarged head
def build():
    mat('scydark',(78,34,108),.30,.92); mat('scysteel',(148,92,190),.24,1.); mat('scyedge',(236,214,252),.12,1.); mat('scyblack',(26,20,36),.42,.7); mat('scybone',(88,70,106),.46,.45); mat('scybone2',(142,120,164),.40,.45); mat('scyhide',(46,22,58),.80); mat('scyhide2',(76,38,96),.72,.15)
    M['scyglow']=mat('glow_scy',(196,110,255),.25,0,(150,50,255),4.)
    g=empty('Scythe'); G=[]; y=lambda a:(a-O)*U; J=json.load(open(os.path.dirname(os.path.abspath(__file__))+'/scythe.json'))
    lt=lambda pr,m='scysteel',n=28,e=None: G.append(lathe([(r*U,y(a)) for r,a in pr],(0,0,0),m,'Y',n,0,e))
    def rs(L,st): # even steps along a line, its sharp points kept
        L=np.array(L,float); keep=[0]; ln=0
        for i in range(1,len(L)-1):
            ln+=np.linalg.norm(L[i]-L[i-1]); j,k=max(0,i-5),min(len(L)-1,i+5); p,q=L[i]-L[j],L[k]-L[i]; c=p@q/(np.linalg.norm(p)*np.linalg.norm(q)+1e-9)
            if ln>=st or (c<.35 and ln>st*.4): keep.append(i); ln=0
        return L[keep+[len(L)-1]]
    def bez(a,b,c,d,n): t=np.linspace(0,1,n)[:,None]; return (1-t)**3*np.array(a)+3*(1-t)**2*t*np.array(b)+3*(1-t)*t*t*np.array(c)+t**3*np.array(d)
    def seg(p,L,close=False): # distance from points to a line
        A=L if not close else L; B=np.roll(L,-1,0) if close else L[1:]; A=L if close else L[:-1]; D=B-A; t=np.clip(((p[:,None]-A)*D).sum(2)/((D*D).sum(1)+1e-9),0,1); return np.sqrt((((A+t[...,None]*D)-p[:,None])**2).sum(2).min(1))
    def inside(p,L):
        A,B=L,np.roll(L,-1,0); c=((A[:,1]>p[:,None,1])!=(B[:,1]>p[:,None,1]))&(p[:,None,0]<(B[:,0]-A[:,0])*(p[:,None,1]-A[:,1])/(B[:,1]-A[:,1]+1e-12)+A[:,0]); return c.sum(1)%2==1
    def plate(name,sharp,blunt,thick,mats,grid,extra=(),bev=26,ins=(1.6,4,8,14,21,28)):
        # sharp: the ground edge, blunt: the back. thick(p, ds, db) -> half thickness; mats(p, ds, db) -> material
        L=np.concatenate([sharp,blunt]); 
        if ((np.roll(L,-1,0)-L)[:,0]*(np.roll(L,-1,0)+L)[:,1]).sum()<0: s=1
        else: s=-1
        T=np.roll(L,-1,0)-np.roll(L,1,0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; Nn=np.stack([-T[:,1],T[:,0]],1); q=L+Nn*.6; Nn=Nn if inside(q,L).mean()>.5 else -Nn; Q=[]
        for w in ins: c=L[::1 if w<9 else 2]+Nn[::1 if w<9 else 2]*w; ok=inside(c,L); c=c[ok]; Q.append(c[seg(c,L,True)>w*.94])
        lo,hi=L.min(0),L.max(0); gx,gy=np.meshgrid(np.arange(lo[0],hi[0],grid),np.arange(lo[1],hi[1],grid)); gx=gx+(np.arange(gx.shape[0])%2)[:,None]*grid*.5; c=np.stack([gx.ravel(),gy.ravel()],1); c=c[inside(c,L)]; Q.append(c[seg(c,L,True)>ins[-1]+grid*.5])
        for e in extra: c=np.array(e); c=c[inside(c,L)]; Q.append(c[seg(c,L,True)>2.])
        I2=np.concatenate(Q); keep=[]; cell={}
        for i in list(range(len(I2)-1,-1,-1)): # nothing closer together than this
            k=(int(I2[i][0]//2.2),int(I2[i][1]//2.2))
            if any(np.hypot(*(I2[j]-I2[i]))<2.1 for u in(-1,0,1) for v in(-1,0,1) for j in cell.get((k[0]+u,k[1]+v),())): continue
            cell.setdefault(k,[]).append(i); keep.append(i)
        al=np.concatenate([L,I2[keep]]); n=len(L); R=delaunay_2d_cdt([Vector(p) for p in al],[(i,(i+1)%n) for i in range(n)],[],1,1e-4); v=np.array([p[:] for p in R[0]]); F=[tuple(f) for f in R[2]]; mid=np.array([v[list(f)].mean(0) for f in F]); ok=inside(mid,L); F=[f for f,o in zip(F,ok) if o]; mid=mid[ok]
        ds,db=seg(v,sharp),seg(v,np.concatenate([sharp[-1:],blunt,sharp[:1]])); b=np.minimum(ds,db)<.35; h=np.where(b,0,thick(v,ds,db)); mi=mats(mid,seg(mid,sharp),seg(mid,np.concatenate([sharp[-1:],blunt,sharp[:1]]))); V=[P(p[0],p[1],t) for p,t in zip(v,h)]; m0=len(V); idx=list(range(m0)); 
        for i in range(m0):
            if b[i]: idx[i]=i
            else: idx[i]=len(V); V.append(P(v[i][0],v[i][1],-h[i]))
        fs=F+[tuple(idx[i] for i in f[::-1]) for f in F]; fs=[f for f in fs if len(set(f))>2]; o=mesh(name,V,fs,['scydark','scysteel','scyedge','scyhide2'],list(mi)*2)
        for p in o.data.polygons: p.use_smooth=True
        sel(o); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(26)); mods(o); G.append(o); return v,h
    ss=lambda x:np.clip(x,0,1)**2*(3-2*np.clip(x,0,1))
    def rod(pts,r,m,n=6,sub=2): G.append(sweep([P(*p) for p in pts],[q*U for q in r] if isinstance(r,(list,tuple)) else r*U,[q*U for q in r] if isinstance(r,(list,tuple)) else r*U,m,n=n,sub=sub,sq=1))
    # ── the great blade
    B=np.array(J['blade']); tip=int(np.argmin(np.where(B[:,1]>300,B[:,0],9e9))); back=B[48:tip+1]; low=B[tip:1662]
    lo2=np.concatenate([low[:985-tip],bez(B[985],B[985]+(B[985]-B[960])*4.2,B[1352]-(B[1385]-B[1352])*3.0,B[1352],60),B[1352:1662]]); sharp=rs(lo2,5.); spine=rs(back,5.)
    blunt=np.concatenate([[[float(sharp[-1][0]),-4.]],[[float(spine[0][0]),-4.]],spine[:-1]])
    DIV=np.array([K(*p) for p in((985,514),(940,512),(905,498),(880,494),(850,470),(826,448),(800,438),(783,444),(780,462),(768,470),(748,480),(722,500),(704,515))]) # where the ornamented part ends
    dv=np.concatenate([bez(DIV[i],DIV[i]+(DIV[min(i+1,12)]-DIV[max(i-1,0)])/6,DIV[i+1]-(DIV[min(i+2,12)]-DIV[i])/6,DIV[i+1],6)[:-1] for i in range(12)]+[DIV[-1:]])
    dn=np.gradient(dv,axis=0); dn=np.stack([-dn[:,1],dn[:,0]],1)/np.linalg.norm(dn,axis=1)[:,None]; C0=np.array([905.,60.]); dn=dn if ((C0-dv)*dn).sum(1).mean()>0 else -dn
    def orn(p): # +: on the ornamented side
        j=((p[:,None]-dv)**2).sum(2).argmin(1); return ((p-dv[j])*dn[j]).sum(1)
    def fan(p,c,n): t=np.arctan2(p[:,0]-c[0],p[:,1]-c[1]); return np.abs(np.sin(t*n))**.6
    def tb(p,ds,db):
        w=np.where(orn(p)>0,15,30+8*np.sin(p[:,1]*.012)); e=np.clip(ds/w,0,1)**.82; t=5.4*e*np.clip(db/2.4,0,1)**.5; o=ss((orn(p)+.3)/1.6); near=np.exp(-((p[:,1]-6)/46)**2); return t+o*np.clip(np.minimum(ds/9,db/3),0,1)*(1.5+near*.6)
    def mb(p,ds,db):
        o=orn(p); return np.where(o>0,np.where(ds<4,2,np.where((p[:,1]<46)&(ds>4),3,0)),np.where(ds<14,2,np.where((ds<21)&(db>14),1,0)))
    plate('blade',sharp,blunt,tb,mb,9,[dv-dn*.7,dv+dn*1.3,[(a,46+s) for a in range(820,1000,5) for s in(-1.2,1.2)]])
    for q in(-1,1): # the trim along its end, the bones of the wing, the scrolls
        rod([(p[0],p[1],q*6.2) for p in dv[::3]],[2.4]*(len(dv[::3])-1)+[1.2],'scyedge',6,2)
        tips=[I2 for I2 in (K(519,370),K(484,314),K(704,512))]; roots=[(912,8),(890,8),(930,8)]; bow=[-18,-6,-36]
        for (a,d),(a0,d0),b in zip(tips,roots,bow): rod([(a0+(a-a0)*t+(-b)*4*t*(1-t),d0+(d-d0)*t,q*(7.4-3.8*t**3)) for t in(0,.2,.4,.6,.8,.97)],[4.4,3.8,3.2,2.6,2.0,.7],'scysteel',8,3)
        def spiral(cx,cy,r,a0,turns,hand,z=7.7,w=1.9): return rod([(*K(cx+math.cos(a0+hand*t*turns*2*PI)*r*(1-.80*t),cy+math.sin(a0+hand*t*turns*2*PI)*r*(1-.80*t)),q*z) for t in np.linspace(0,1,13)],[w*(1.05-.35*t) for t in np.linspace(0,1,13)],'scyedge',6,2)
        for s in((588,292,34,-2.6,1.25,1),(697,358,31,2.6,1.2,-1),(778,388,22,-2.4,1.15,1),(522,232,20,.4,1.1,-1),(640,318,17,.2,1.0,-1),(734,408,15,1.2,1.0,1),(548,322,15,2.2,1.0,-1)): spiral(*s)
        for c in(((505,205),(548,248),(560,300),(612,322),(650,300)),((612,322),(660,338),(690,398),(730,392),(752,366)),((720,335),(752,342),(790,360),(808,404)),((752,366),(790,420),(842,430),(884,486))): rod([(*K(*p),q*7.5) for p in c],[.6]+[1.9]*(len(c)-2)+[.6],'scyedge',6,4)
        for (cx,cy,an,l) in((618,262,-.9,22),(668,300,.7,18),(566,250,-.6,16),(724,322,.3,20),(820,408,.8,20),(660,372,2.4,18),(598,340,2.7,16)): L0=np.concatenate([sharp,blunt]); c0=np.array([K(cx+math.cos(an)*l*.6*s,cy+math.sin(an)*l*.6*s) for s in(-1,1)]); inside(c0,L0).all() and seg(c0,L0,True).min()>4 and rod([(*K(cx+math.cos(an)*l*(t-.5),cy+math.sin(an)*l*(t-.5)+5*math.sin(t*PI)),q*7.3) for t in(0,.33,.66,1)],[.4,2.8,2.0,.3],'scysteel',6,2)
        # a vein of light along the back, all the way into the point
        sp=np.array(spine); dd=np.gradient(sp,axis=0); nn=np.stack([-dd[:,1],dd[:,0]],1)/np.linalg.norm(dd,axis=1)[:,None]; C1=np.array([560.,250.]); nn=nn if ((C1-sp)*nn).sum(1).mean()>0 else -nn; ii=[i for i in range(len(sp)) if sp[i][1]>322][::3]; m2=len(ii); wd=lambda t:13*(1-t)**.6+2.6*t
        rod([(*(sp[i]+nn[i]*wd(k/m2)),q*(5.0-1.6*(k/m2)**2)) for k,i in enumerate(ii[:-2])],[.4]+[1.7*(1-.55*k/m2) for k in range(1,m2-3)]+[.3],'scyglow',5,2)
        for k in(3,7,11,16,21): # and what branches off it
            if k<m2-3: i=ii[k]; f=1-k/m2; p0=sp[i]+nn[i]*wd(k/m2); t=dd[i]/np.linalg.norm(dd[i]); rod([(*(p0+nn[i]*8*f*s+t*(-9*s+4*math.sin(s*5+k))*f),q*(5.1-1.0*s)) for s in(0,.4,.8,1.25)],[1.2*f+.3,1.0*f+.2,.7*f+.2,.2],'scyglow',5,2)
    # ── the wing at the back
    W=np.array(J['wing']); jt=int(np.argmin(W[340:460,0]))+340; cs=int(np.argmax(np.where(W[60:260,1]>-10,1,0)[::-1])); end=max(i for i in range(60,260) if W[i][1]>-9.6); top=min(i for i in range(60,260) if W[i][1]>-9.6)
    ws=rs(W[end:jt+1],4.5); wb=rs(np.concatenate([W[jt:],W[:top+1]]),4.5)[1:]; wb=np.concatenate([wb,[[float(wb[-1][0]),4.]],[[float(ws[0][0]),4.]]])
    hx=lambda p:ss((-p[:,1]-96)/34)
    def tw(p,ds,db): return (4.6+1.0*hx(p))*np.clip(ds/(12+8*hx(p)),0,1)**.8*np.clip(db/3,0,1)**.5+(1-hx(p))*0*np.clip(np.minimum(ds,db)/9,0,1)
    plate('wing',ws,wb,tw,lambda p,ds,db:np.where(ds<np.where(hx(p)>.5,11,4),2,np.where(hx(p)>.5,np.where(ds<16,1,0),3)),5,[[(a,-113+s) for a in range(830,985,4) for s in(-1.2,1.2)]],12,(1.6,4,7,11,16))
    for q in(-1,1):
        for (x,yy),(a0,d0),b in zip((K(272,290),K(353,277),K(335,76)),((925,-8),(903,-8),(940,-8)),(16,5,-33)): rod([(a0+(x-a0)*t+b*4*t*(1-t),d0+(yy-d0)*t,q*(6.6-3.2*t**3)) for t in(0,.2,.4,.6,.8,.97)],[4.0,3.4,2.9,2.4,1.8,.6],'scysteel',8,3)
        rod([(*K(*p),q*z) for p,z in(((300,130),5.6),((230,128),6.0),((160,142),5.8),((105,175),4.8),((74,215),3.2))],[1.,3.0,2.6,1.8,.4],'scysteel',8,3)
        rod([(*K(405+math.cos(-2.4+t*7.2)*24*(1-.8*t),214+math.sin(-2.4+t*7.2)*24*(1-.8*t)),q*6.4) for t in np.linspace(0,1,12)],1.6,'scyedge',6,2)
        rod([(*K(*p),q*z) for p,z in(((285,150),6.0),((215,150),5.9),((150,160),5.4),((105,190),4.2),((78,222),2.9))],[.3,1.3,1.3,.9,.2],'scyglow',5,3)
    # the wings are leather near the clasp, pleated like a bat's
    for q in(-1,1):
        for i in range(9):
            u=i/8; a0=876+u*66; a1=850+u*112; pts=[(a0+(a1-a0)*t,-8-100*t) for t in np.linspace(0,1,9)]; c=np.array(pts); L0=np.concatenate([ws,wb]); ok=inside(c,L0)&(seg(c,L0,True)>4); n0=0
            while n0<9 and ok[n0] or n0==0: n0+=1
            if n0>3: rod([(x,d,q*5.0) for x,d in pts[:n0]],[1.5]+[1.5]*(n0-2)+[.3],'scyhide',5,1)
        for i in range(7):
            u=i/6; a0=872+u*66; a1=884+u*66; pts=[(a0+(a1-a0)*t,8+37*t) for t in np.linspace(0,1,5)]; c=np.array(pts); L0=np.concatenate([sharp,blunt]); ok=inside(c,L0)&(seg(c,L0,True)>4)
            if ok[1:].all(): rod([(x,d,q*7.2) for x,d in pts],[1.6]*4+[.4],'scyhide',5,1)
    # ── the clasp both of them are hammered into: a square block between flanges, a stone of light on either side
    def bx(a,d,x,sa,sd,sx,m,b=1.6,e=None,rot=0): G.append(box((sx*U,sa*U,sd*U),P(a,d,x),m,b*U,(rot,0,0),None,2,e))
    bx(905,0,0,118,25,31,'scyblack',3,'scysteel'); bx(905,0,0,96,29,22,'scydark',2.4,'scysteel')
    for a,s in((842,1),(851,.86),(959,.86),(968,1)): bx(a,0,0,7,35*s,38*s,'scysteel',2.2,'scyedge')
    lt([(9,976),(17,977),(19,981),(19,988),(15,993),(10,996)],'scysteel',6); lt([(10,832),(17,833),(18,828),(15,822),(13,816)],'scysteel',22)
    for q in(-1,1):
        bx(905,0,q*16,46,17,3,'scysteel',1.4,'scyedge'); G.append(ball(1,(0,0,0),'scyglow',(2.9*U,17*U,5.6*U),16)); G[-1].location=P(905,0,q*17.2); apply(G[-1],True)
        for a in(867,943): G.append(cyl(3.2*U,3*U,P(a,0,q*16.5),'scyedge','X',.6*U,None,8))
        for a in(868,886,924,942): G.append(tube(P(a,-13.5,q*8),P(a,-17.5,q*8),2.4*U,1.6*U,'scyedge',7,0)); G.append(tube(P(a,13.5,q*8),P(a,17.5,q*8),2.4*U,1.6*U,'scyedge',7,0))
    # ── the spike: long, four-sided, thin as a needle at the end. A head goes on here
    lt([(9,992),(11,998),(8,1004),(7.4,1010),(10,1014),(10.5,1019),(7,1023),(6,1030)],'scysteel',18)
    prf=[(1022,3,3),(1031,14,7),(1036,14.6,7.6),(1050,11.4,6.6),(1075,8.2,5.2),(1105,5.4,3.8),(1135,2.9,2.2),(1160,.12,.12)]; vs=[];fs=[];mi=[]
    for a,w,t in prf: vs+=[P(a,w,0),P(a,w*.30,t),P(a,-w*.30,t),P(a,-w,0),P(a,-w*.30,-t),P(a,w*.30,-t)]
    for i in range(len(prf)-1):
        for j in range(6): k=(j+1)%6; fs.append((i*6+j,i*6+k,i*6+6+k,i*6+6+j)); mi.append(1 if j in(1,4) else 2)
    fs+=[tuple(range(6)),tuple(range(len(prf)*6-6,len(prf)*6))]; mi+=[1,1]; o=mesh('spike',vs,fs,['scydark','scysteel','scyedge'],mi); G.append(finish(o,'scysteel'))
    # ── the shaft: roots that have grown round each other, knots, thorns
    rnd=__import__('random').Random(7); lt([(7.4,-6),(7.6,820)],'scyblack',14); n=74; a0,a1=-4,826
    for s in range(4):
        ph=s*PI/2+.3; pts=[]; rr=[]; f=[rnd.uniform(.8,1.3) for _ in range(3)]
        for i in range(n):
            t=i/(n-1); a=a0+(a1-a0)*t; th=ph+t*2*PI*3.6+.42*math.sin(a*.021*f[0]+s)+.20*math.sin(a*.057*f[1]+s*2); k=1+.16*math.sin(a*.047*f[2]+s*1.7)+.12*math.sin(a*.11+s*3); grip=max(math.exp(-((a-170)/52)**4),math.exp(-((a-455)/60)**4)); r=(7.0 if s<3 else 5.6)*(k*(1-grip)+.82*grip); q=(6.0+.9*math.sin(a*.033+s*2)*(1-grip)); pts.append((a,math.cos(th)*q,math.sin(th)*q)); rr.append(max(r,1.5))
        rr[0]=rr[-1]=1.5; G.append(sweep([P(*p) for p in pts],[r*U for r in rr],[r*U*.86 for r in rr],'scybone' if s%2 else 'scybone2',n=8,sub=1,sq=1))
    for a,th,l in((790,2.2,17),(768,-.9,10),(700,.6,9),(640,3.6,11),(575,1.9,8),(382,2.8,9),(330,.4,8),(285,4.4,10),(62,3.4,11),(36,1.0,8)): # thorns
        c,s=math.cos(th),math.sin(th); rod([(a-6,c*8,s*8),(a,c*(10+l*.3),s*(10+l*.3)),(a+7,c*(10+l*.75),s*(10+l*.75)),(a+15,c*(10+l),s*(10+l))],[5.,3.8,2.1,.2],'scybone2',8,3)
    for a in(735,606,545,350,250,96,20): # knots
        th=rnd.uniform(0,6.28); G.append(ball(1,(0,0,0),'scybone',((9+rnd.random()*2.5)*U,(11+rnd.random()*7)*U,(9+rnd.random()*2.5)*U),10)); G[-1].location=P(a,math.cos(th)*3.4,math.sin(th)*3.4); apply(G[-1],True)
    # leather wound on where the hands go
    for b0,b1 in((118,226),(392,520)):
        k=int((b1-b0)/9); st=(b1-b0)/k; T=[]
        for i in range(k): b=b0+i*st; T+=[(10.3,b),(12.1,b+st*.2),(11.9,b+st*.8),(10.6,b+st*.97)]
        c=lathe([(r*U,y(a)) for r,a in T],(0,0,0),'scyhide','Y',22); c.data.materials.append(M['scyhide2'])
        for v in c.data.vertices: v.co.y+=st*U*.55*math.sin(math.atan2(v.co.z,v.co.x))
        for p in c.data.polygons:
            if int((p.center.y/U+O-b0)/st)%3==0: p.material_index=1
        G.append(c)
        for a in(b0-3,b1+3): lt([(9,a-5),(12.6,a-4),(13.8,a),(12.6,a+4),(9,a+5)],'scysteel',20)
    # the claw at the butt
    cl=[I(*p) for p in((80,978),(68,1000),(58,1018),(53,1036),(54,1055),(60,1074),(71,1091),(88,1102))]; rod([(a,d,0) for a,d in cl],[8.5,11,12.5,11.5,9.5,7.2,4.4,.3],'scysteel',12,4); rod([(*I(66,1034),0),(*I(47,1026),0),(*I(41,1012),0),(*I(44,1000),0)],[7,6,3.4,.2],'scysteel',10,4)
    lt([(8,18),(13,14),(14.5,6),(13,-2),(11,-8)],'scysteel',20); rod([(a,d,q*6.6) for q in(1,) for a,d in cl[2:6]],[.3,1.8,1.6,.3],'scyglow',5,3); rod([(a,d,-6.6) for a,d in cl[2:6]],[.3,1.8,1.6,.3],'scyglow',5,3)
    join('ScytheBody',G,(0,0,0),g); empty('ScytheTip',P(1160,0),g); print('SCYTHE tris',sum(len(p.vertices)-2 for p in bpy.data.objects['ScytheBody'].data.polygons),'hub',round(y(905),3),'spike',round(y(1160),3),'butt',round(y(cl[-1][0]),3),'blade',[round(v*U,3) for v in(B[tip][1],B[tip][0]-O)])
