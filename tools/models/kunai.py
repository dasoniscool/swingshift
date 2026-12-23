# The kunai a friend modelled (kunai.json is their mesh, untouched: tip +Y, width Z, thickness X). Added: steel, a ground cutting edge, cord round the grip.
# The middle of the grip is the origin.
import json, os
from kit import *
S=.0364; O=-.80 # their size to metres (36 cm in all), and the middle of their grip
def build():
    mat('kunsteel',(74,80,92),.30,.92); mat('kunedge',(214,224,234),.14,1.); mat('kunring',(50,54,64),.34,.9); mat('kuncord',(40,30,34),.88); mat('kuncord2',(150,30,30),.8)
    g=empty('Kunai'); D=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'kunai.json'))); V=D['v']; near={i:set() for i in range(len(V))}
    for f in D['f']:
        for a in f: near[a].update(f)
    parts=[]; left=set(near)
    while left:
        st=[left.pop()]; p=set(st)
        while st:
            for b in near[st.pop()]-p: p.add(b); left.discard(b); st.append(b)
        parts.append(sorted(p))
    G=[]
    for p in parts: # blade, collar, grip, ring
        at={i:n for n,i in enumerate(p)}; vs=[(V[i][0]*S,(V[i][1]-O)*S,V[i][2]*S) for i in p]; fs=[[at[i] for i in f] for f in D['f'] if f[0] in at]; hi=max(V[i][1] for i in p); blade=hi>5; ring=min(V[i][1] for i in p)<-4
        o=mesh('p',vs,fs,'kunsteel' if blade else 'kunring'); G.append(finish(o,'kunsteel',.0021,1,'kunedge',70) if blade else finish(o,'kunring'))
    # cord, wound over their flat grip
    n=15; a0,a1=(-2.10-O)*S,(.52-O)*S; st=(a1-a0)/n; T=[]; r=.0
    for i in range(n): b=a0+i*st; T+=[(1.02,b),(1.13,b+st*.22),(1.15,b+st*.5),(1.13,b+st*.78),(1.02,b+st*.98)]
    c=lathe(T,(0,0,0),'kuncord','Y',28); c.data.materials.append(M['kuncord2'])
    for q in c.data.polygons: # two red turns at each end
        if q.center.y>a1-st*2 or q.center.y<a0+st*2: q.material_index=1
    for v in c.data.vertices: # round -> the flat oval of their grip, and slanted like real winding
        a=math.atan2(v.co.z,v.co.x); R=math.hypot(v.co.x,v.co.z); u,w=math.cos(a),math.sin(a); e=.62; v.co.x=math.copysign(abs(u)**e,u)*(.19*S+(R-1)*.011); v.co.z=math.copysign(abs(w)**e,w)*(.40*S+(R-1)*.011); v.co.y+=st*.5*math.sin(a)
    G.append(c); join('KunaiBody',G,(0,0,0),g); empty('KunaiTip',(0,(5.78-O)*S,0),g)
