# What is inside: torn stumps, a neck with its spine, lumps of meat, bones, ribs. Stumps point up (+Z) out of the body.
from kit import *
import random
def rough(o, amp, f=26, seed=0):
    for v in o.data.vertices:
        n = noise.noise_vector(v.co*f+Vector((seed,seed*2.3,0))); v.co += n*amp
    return o
def torn(r, h, seed, m='meat', n=30): # a ragged plug of flesh: raised in rings, dark in the middle, strips at the rim
    rnd=random.Random(seed); vs=[(0,0,h*.35)]; fs=[]; mid=[]; R=[(.30,.42),(.58,.95),(.80,.62),(1.,.25),(1.04,-.35)]
    for k,(q,z) in enumerate(R):
        for i in range(n):
            a=i*2*PI/n; j=1+.10*math.sin(a*3+seed)+.07*math.sin(a*7+seed*2); zz=h*z*(1+.55*rnd.uniform(-1,1)*(1 if 0<k<4 else 0)); vs.append((math.cos(a)*r*q*j, math.sin(a)*r*q*j, zz))
    for i in range(n): fs.append((0,1+i,1+(i+1)%n)); mid.append(1)
    for k in range(len(R)-1):
        for i in range(n): a=1+k*n+i; b=1+k*n+(i+1)%n; fs.append((a,a+n,b+n,b)); mid.append(1 if k==0 else 0)
    o=mesh('torn',vs,fs,[m,'meat2'],mid); return finish(o,m,0,wn=False)
def strips(r, k, seed, L=.03): # hanging shreds
    rnd=random.Random(seed); out=[]
    for i in range(k):
        a=i*2*PI/k+rnd.uniform(-.3,.3); l=L*rnd.uniform(.5,1.3); c,s=math.cos(a),math.sin(a); p0=Vector((c*r*.92,s*r*.92,0)); p1=p0+Vector((c*l*.4,s*l*.4,l*.55)); p2=p1+Vector((c*l*.5,s*l*.5,-l*.1)); w=rnd.uniform(.0035,.007)
        out.append(sweep([tuple(p0),tuple(p1),tuple(p2)],[w,w*.9,w*.25],[w*.45,w*.4,w*.15],rnd.choice(('meat','flesh','skin'))))
    return out
def snapped(r, z0, z1, seed, m='bone', n=14): # a bone broken off in points, marrow showing
    rnd=random.Random(seed); vs=[]; fs=[]; mid=[]; H=[(r*1.0,z0,0),(r*.92,(z0+z1)/2,0),(r*.98,z1,1),(r*.55,z1-.004,1),(r*.45,z1-.014,0)]
    jag=[rnd.uniform(-.004,.016) for _ in range(n)]
    for q,z,j in H:
        for i in range(n): a=i*2*PI/n; vs.append((math.cos(a)*q,math.sin(a)*q,z+(jag[i] if j else 0)))
    for k in range(len(H)-1):
        for i in range(n): a=k*n+i; b=k*n+(i+1)%n; fs.append((a,b,b+n,a+n)); mid.append(1 if k==3 else 0)
    fs.append(tuple((len(H)-1)*n+i for i in range(n))); mid.append(1); return finish(mesh('bone',vs,fs,[m,'meat2'],mid),m,0,wn=False)
def vertebra(z, s=1., tilt=0.):
    p=[cyl(.0175*s,.0125*s,(0,.004,z),'bone','Z',.0035,n=18),box((.011*s,.030*s,.008*s),(0,-.020*s,z-.002),'bone',.003,rot=(.35,0,0)),box((.052*s,.010*s,.0075*s),(0,-.008*s,z),'bone',.003)]
    return p+[cyl(.0145*s,.006*s,(0,.004,z+.0095*s),'meat','Z',.002,n=16)]
def build():
    if 'meat' not in M:
        mat('meat',(128,8,12),.22); mat('meat2',(58,2,6),.18); mat('flesh',(186,44,42),.3); mat('bone',(236,220,190),.4); mat('skin',(200,28,26),.5)
    join('GNeck',[torn(.060,.022,3)]+strips(.056,9,5,.034)+sum([vertebra(.022+i*.0215,1.-i*.05) for i in range(5)],[])+[tube((.020,.018,.0),(.027,.026,.040),.0060,.0050,'meat2',10,.001),tube((-.022,.016,.0),(-.031,.020,.034),.0055,.0045,'flesh',10,.001),tube((0,.030,.0),(.002,.036,.030),.0100,.0092,'flesh',14,.002)])
    join('GLimb',[torn(.050,.018,8)]+strips(.047,7,9,.028)+[snapped(.0165,-.01,.052,4),tube((.022,.012,0),(.028,.018,.026),.0042,.0036,'meat2',8,.001)])
    def lump(name,seed,parts,vox=.0075): b=rough(blob(parts,'meat',vox,3,.5),.010,34,seed); return b
    a=lump('a',1,[ball(.045,(0,0,0),'meat',(1.2,.9,.7)),ball(.032,(.04,.012,.01),'meat'),ball(.026,(-.035,.02,-.008),'meat')]); join('GGib1',[a,snapped(.011,-.0,.050,7),ball(.020,(-.018,-.018,.020),'flesh',(1.3,1,.6),12)]+strips(.036,4,2,.03))
    b=lump('b',2,[ball(.036,(0,0,0),'meat',(1,1.3,.8)),ball(.024,(.012,.038,.004),'meat')]); join('GGib2',[b,ball(.016,(.012,-.020,.018),'flesh',(1,1.4,.7),12)]+strips(.030,3,6,.026))
    c=lump('c',3,[ball(.024,(0,0,0),'meat',(1.4,.8,.7)),ball(.017,(.022,.004,.006),'meat')],.006); join('GGib3',[c])
    join('GBone',[tube((0,0,-.085),(0,0,.070),.0125,.0115,'bone',14,.002),ball(.0205,(.011,0,-.092),'bone',(1,1,.95),14),ball(.0195,(-.012,0,-.090),'bone',(1,1,.95),14),snapped(.0122,.066,.100,11),rough(ball(.021,(0,.004,.040),'meat',(1,1,1.5),14),.006,40,3)])
    R=[]
    for i in range(3):
        R+=vertebra(-.045+i*.040,1.35); z=-.045+i*.040
        for s in(-1,1):
            q=.075+.012*i; pts=[(s*q*math.sin(t*1.95)*1.05, -.012+q*.75*(1-math.cos(t*1.95)), z-.018*t) for t in (0.05,.25,.45,.65,.85,(1.,.72,.9)[(i+(s>0))%3])]; R.append(sweep(pts,[.0075]*5+[.0045],[.0045]*5+[.003],'bone'))
    m=rough(blob([ball(.05,(0,.012,-.02),'meat',(1.1,.55,1.2)),ball(.038,(.03,.02,.03),'meat',(1,.6,1)),ball(.03,(-.045,.03,-.03),'meat',(1,.7,1))],'meat',.008,3,.5),.012,30,5); join('GRib',R+[m]+strips(.05,5,12,.04))
def sword(): # katana: grip centre at the origin, blade forward (+Y), edge down
    G=[]; n=44; L=.86; vs=[]; fs=[]; mi=[]
    for i in range(n+1):
        t=i/n; y=.150+L*t; up=.040*t*t; w=.0165*(1-.18*t); tip=max(0,(t-.93)/.07); lo=-w+tip**1.6*(w*1.85); hi=w*.86; th=.0034*(1-.25*t)*(1-tip*.6)
        if i==n: lo=hi-.0004
        mid=lo+(hi-lo)*.62; ed=lo+(hi-lo)*.20; vs+= [(0,y,lo+up),(th*.55,y,ed+up),(th,y,mid+up),(th*.62,y,hi-.0006+up),(0,y,hi+up),(-th*.62,y,hi-.0006+up),(-th,y,mid+up),(-th*.55,y,ed+up)]
    for i in range(n):
        for k in range(8):
            a=i*8+k; b=i*8+(k+1)%8; fs.append((a,b,b+8,a+8)); mi.append(1 if k in(0,7) else 0)
    fs.append(tuple(range(8))[::-1]); mi.append(0); b=mesh('blade',vs,fs,['katana','kedge'],mi); finish(b,'katana',0,wn=False); G.append(b)
    G+=[box((.0092,.030,.036),(0,.137,0),'brass',.0016)]
    # guard: a rounded square with four windows
    g=lathe([(.0,-.0030),(.0400,-.0030,),(.0425,0),(.0400,.0030),(.0,.0030)],(0,.118,0),'gunmetal','Y',40,.0012,'gunedge'); G.append(g)
    G+=[torus(.0405,.0030,(0,.118,0),'brass','Y',40,8)]
    # grip: oval core, crossed wrap, end cap
    grip=lathe([(.0145,-.118),(.0158,-.09),(.0150,0),(.0156,.09),(.0165,.112)],(0,0,0),'polymer','Y',24); grip.scale=(.80,1,1.22); apply(grip); G.append(grip)
    for k in range(9):
        y=-.100+k*.0243
        for s in(-1,1):
            for f in(-1,1): G.append(box((.0032,.0310,.0070),(f*.0122,y,0),'kwrap',.0012,rot=(s*.72,0,0)))
        G.append(box((.0200,.0068,.0050),(0,y+.0121,.0186),'kwrap',.0015)); G.append(box((.0200,.0068,.0050),(0,y+.0121,-.0186),'kwrap',.0015))
    cap=lathe([(.0,-.012),(.0140,-.011),(.0172,-.004),(.0172,.012),(.0,.012)],(0,-.126,0),'brass','Y',24,.0008); cap.scale=(.84,1,1.24); apply(cap); G.append(cap)
    G+=[box((.0030,.020,.008),(s*.0136,.030,0),'brass',.0012) for s in(-1,1)]
    # a tassel cord off the end
    G.append(sweep([(0,-.134,-.004),(.004,-.150,-.022),(.002,-.156,-.050),(-.004,-.154,-.078)],[.0030,.0028,.0028,.0050],[.0030,.0028,.0028,.0050],'kwrap'))
    r=join('Sword',G); empty('SwTip',(0,.150+L,.040),r); empty('SwBase',(0,.150,0),r)
