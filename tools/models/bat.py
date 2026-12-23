# Baseball bat, after the one a friend modelled: same long straight barrel, round end and short cone, but with a smooth taper, a real knob and grip tape.
# Between the hands is the origin, the barrel points forward (+Y).
from kit import *
def build():
    mat('batwood',(214,150,84),.42); mat('battape',(30,32,38),.86); mat('batline',(232,72,26),.45); mat('batend',(120,72,36),.5)
    g=empty('Bat'); k=.86/4.618; G=[]; o=-.105 # their bat is 4.618 long
    R,H=.2475*k,.107*k*.92; y=lambda u: u*.86+o
    # their three straight pieces, joined by curves instead of corners
    P=[(H*1.05,y(.030)),(H,y(.045)),(H*.985,y(.15)),(H*1.03,y(.27))]
    for i in range(1,15): t=i/14; s=t*t*(3-2*t); P.append((H*1.03+(R*.985-H*1.03)*s,y(.27+.25*t)))
    P+=[(R,y(.60)),(R*1.012,y(.74)),(R*1.0,y(.90))]
    for i in range(1,11): a=i/10*PI/2; P.append((max(R*math.cos(a),.0004),y(.90)+.86*.056*math.sin(a)*.62+.0+(.86*.044*.38*math.sin(a))))
    G.append(lathe(P,(0,0,0),'batwood','Y',48))
    # the knob: theirs was a flat step, this one is flared and rounded
    G.append(lathe(fillet_open([(.0004,y(0)),(.0080,y(0)),(.0225,y(0)+.0004),(.0300,y(.006)),(.0312,y(.013)),(.0275,y(.021)),(H*1.12,y(.034))]),(0,0,0),'batwood','Y',40))
    # tape: a wound strip with raised edges
    n=30; T=[]; a0,a1=y(.040),y(.262); st=(a1-a0)/n
    for i in range(n): b=a0+i*st; T+=[(H+.0008,b),(H+.0022,b+st*.18),(H+.0019,b+st*.86),(H+.0008,b+st)]
    t=lathe(T,(0,0,0),'battape','Y',36)
    for v in t.data.vertices: a=math.atan2(v.co.z,v.co.x); v.co.y+=st*a/(2*PI)*.98
    G.append(t); G.append(cyl(H+.0024,.0065,(0,a1+.004,0),'batline','Y',.0010,n=36)); G.append(cyl(H+.0024,.0050,(0,a0-.002,0),'batline','Y',.0010,n=36))
    for q,w in((.555,.009),(.578,.004)): G.append(cyl(R*1.013,w,(0,y(q),0),'batline','Y',.0006,n=48))
    join('BatBody',G,(0,0,0),g); empty('BatTip',(0,y(1),0),g)
def fillet_open(P):
    out=[P[0]]
    for i in range(1,len(P)-1):
        a,b,c=Vector(P[i-1]),Vector(P[i]),Vector(P[i+1]); p,q=b.lerp(a,.35),b.lerp(c,.35)
        for t in(0,.33,.66,1): out.append(tuple((p*(1-t)**2+b*2*t*(1-t)+q*t*t)))
    return out+[P[-1]]
