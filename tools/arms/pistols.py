# Three pistols: Moth (plain and quick), Trill (steel, long, with a compensator), Hornet (machine pistol with a jacketed barrel). The magazine sits in the grip.
from base import *
RK = math.radians(13.2); Z0, Z1 = .0095, .0365; B = .0250
KIND = dict(Moth=dict(y0=-.046,y1=.128,w=.0256,frame='f_poly'), Trill=dict(y0=-.048,y1=.148,w=.0250,frame=S_), Hornet=dict(y0=-.044,y1=.092,w=.0290,frame='f_poly'))
def slide(N, k):
    a, b, w = k['y0'], k['y1'], k['w']
    if N == 'Hornet': # a square bolt housing with a round back
        s = prof([(a,Z0,.003),(a,Z1-.002,.009),(b,Z1-.002,.003),(b,Z0,.002)],w,S_,.0022,edge=E,seg=4); cut(s,cb((.0135,.034,.0190),(.0110,.046,.0270)),cb((.0170,.30,.0130),(0,.02,.0105))); P = [s]
        for q in range(9): P.append(box((w+.0008,.0016,.0150),(0,a+.012+q*.0042,.0235),S_,.0004,rot=(-.18,0,0),seg=1))
        P += [box((.0098,.0110,.0070),(0,a+.040,Z1+.0008),'f_dark',.0015,edge=E)]; P += mir(lambda t: [box((.0050,.0080,.0060),(t*(w/2+.0020),a+.040,.0290),'f_dark',.0014,edge=E)])
    else:
        ch = .0060 if N == 'Moth' else .0040; vs = [(-w/2,Z0),(w/2,Z0),(w/2,Z1-ch),(w/2-ch*.72,Z1),(-w/2+ch*.72,Z1),(-w/2,Z1-ch)]; n = 6; s = mesh('s',[(x,a,z) for x,z in vs]+[(x,b,z) for x,z in vs],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],S_); finish(s,S_,.0012,3,E,25)
        C_ = [cb((.0140,.0340,.0150),(.0085,.0360,.0325)),cb((.0165,.30,.0150),(0,.05,.0065)),cc(.0070,.06,(0,b,B),'Y')]
        for q in range(8 if N == 'Moth' else 11): C_ += [cb((.0022,.0016,.0215),(t*w/2,a+.010+q*.0036,.0225),(-.22 if N == 'Moth' else 0,0,0)) for t in (-1,1)]
        if N == 'Moth': C_ += [cb((.0022,.0016,.0150),(t*w/2,b-.012-q*.0036,.0205),(-.22,0,0)) for q in range(5) for t in (-1,1)]
        else: C_ += [prof([(.074+i*.022,.0200,.003),(.088+i*.022,.0200,.003),(.091+i*.022,.0320,.003),(.077+i*.022,.0320,.003)],.06,'f_grime',raw=True) for i in range(3)]
        cut(s,*C_); P = [s, prof([(b-.050,Z0+.0012),(b-.050,Z0+.0030),(b-.004,Z0+.0030),(b-.004,Z0+.0012)],w+.0006,'f_dark',.0004) if N == 'Moth' else box((.0050,b-a-.060,.0012),(0,(a+b)/2+.02,Z1+.0002),'f_dark',.0003)]
        P += [box((.0012,.0145,.0030),(w/2+.0002,.0605,.0290),'f_bolt',.0005,edge=E),cyl(.0040,.0014,(0,a-.0003,.0225),'f_dark','Y',.0004,n=18,edge=E)]
        P += [box((.0004,.0014 if i%3 else .0030,.0030),(-w/2-.0001,.020+i*.0040,.0245),'f_grime',0) for i in range(8)]
    return P
def irons(N, k):
    a, b = k['y0'], k['y1']; z = Z1-(.002 if N == 'Hornet' else 0); r = prof([(a+.006,z-.001),(a+.020,z-.001),(a+.016,z+.0075,.001),(a+.007,z+.0075,.001)],.0200,'f_dark',.0007,edge=E); cut(r,cb((.0036,.03,.0060),(0,a+.012,z+.0072))); f = prof([(b-.018,z-.001),(b-.006,z-.001),(b-.008,z+.0072,.001),(b-.013,z+.0072,.001)],.0034,'f_dark',.0005,edge=E)
    return [r,f]+[cyl(.0012,.0006,(s*.0056,a+.0068,z+.0044),'f_lume','Y',0,n=14) for s in (-1,1)]+[ball(.0013,(0,b-.0142,z+.0048),'f_lume',(1,.4,1),12)]
def frame(N, k):
    a, b, fr = k['y0'], k['y1'], k['frame']; fe = 'f_pedge' if fr == 'f_poly' else E; w = k['w']; e = b-.004
    d = prof([(a+.002,.0090),(a-.006,.0120,.003),(a-.010,.0040,.004),(-.034,-.006,.012),(.0290,-.006,.002),(.0900,-.004,.003),(e,-.002,.003),(e,.0100)],w-.0012,fr,.0020,edge=fe,seg=4); cut(d,cb((.0190,.0300,.03),(0,-.0100,-.0100),(-RK,0,0))) ; P = [d]
    P += grip(fr if fr == 'f_poly' else 'f_dark', fe, None if N != 'Trill' else 'f_wood')
    gd = prof([(.0250,-.0040),(.0880,-.0040),(.0880,-.0100,.003),(.0810,-.0320,.010),(.0440,-.0350,.010),(.0285,-.0210,.004)],.0118,fr,.0012,edge=fe,res=8); cut(gd,prof([(.0330,-.0060,.002),(.0815,-.0060,.002),(.0800,-.0110,.003),(.0775,-.0285,.008),(.0460,-.0312,.008),(.0330,-.0200,.004)],.05,fr,raw=True,res=8)); P.append(gd)
    P += [cyl(.0026,w+.0004,(0,.0585,.0000),'f_dark','X',.0005,n=18,edge=E),cyl(.0019,w+.0002,(0,-.030,.0030),'f_dark','X',.0004,n=14,edge=E)]
    P += mir(lambda s: [prof([(.002,.0050,.002),(.036,.0052,.002),(.036,.0085,.001),(.020,.0090,.001),(.002,.0085,.002)],.0022,'f_dark',.0006,x=s*(w/2+.0008),edge=E)]); P += [cyl(.0036,w+.0050,(0,.0225,-.0100),'f_dark','X',.0008,n=20,edge=E)]
    if N != 'Hornet': r = rail(e-.036,e-.002,0,.0190,fr if fr == 'f_poly' else 'f_dark',fe); r.data.transform(Matrix.Scale(-1,4,(0,0,1))); r.location = (0,0,-.0018); apply(r,True); bm = bmesh.new(); bm.from_mesh(r.data); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(r.data); bm.free(); P.append(r)
    # barrel
    if N == 'Moth': P.append(ring([(.0046,.02),(.0068,.02),(.0068,b+.0010),(.0062,b+.0018),(.0046,b+.0018)],B,'f_bolt'))
    if N == 'Trill': P += [ring([(.0046,.02),(.0068,.02),(.0068,b+.006),(.0046,b+.006)],B,'f_bolt')]; c = prof([(b+.0015,.0085,.002),(b+.0015,.0365,.003),(b+.0300,.0365,.005),(b+.0300,.0085,.003)],.0244,S_,.0012,edge=E,seg=3); cut(c,cc(.0060,.2,(0,b,B),'Y'),*[cb((.0130,.0050,.03),(0,b+.0090+i*.0085,.0420)) for i in range(2)],*[cb((.06,.0045,.0085),(0,b+.0090+i*.0085,.0245)) for i in range(2)]); P.append(c)
    if N == 'Hornet':
        j = ring([(.0110,b-.002),(.0142,b-.002),(.0142,b+.058),(.0126,b+.062),(.0110,b+.062)],B); cut(j,*[cc(.0036,.05,(0,b+.011+i*.0125,B),ax,n=16) for i in range(4) for ax in ('X','Z')]); P += [j,ring([(.0044,b-.01),(.0066,b-.01),(.0066,b+.070),(.0058,b+.072),(.0044,b+.072)],B,'f_dark')]; P += [box((.0200,.0190,.0100),(0,b-.012,.0040),fr,.002,edge=fe)]
    return P
def mag(k, L=.104, base=0): # box in the grip, a little out of it at the bottom
    m = box((.0200,.0310,L),(0,0,-L/2+.004),S_,.0022,edge=E,seg=3); P = [m]; cut(m,*[cc(.0016,.05,(0,.0060,-.030-i*.0125),n=12) for i in range(int((L-.03)/.0125))]); P.append(box((.0246,.0400,.0070 if not base else .0110),(0,.0010,-L+.0010),'f_poly',.0020,edge='f_pedge'))
    if base: P.append(sweep([(0,.018,-L-.002),(0,.014,-L-.020),(0,0,-L-.027),(0,-.012,-L-.020),(0,-.015,-L-.002)],[.0080]*5,[.0020]*5,'f_rub',sub=6,n=12))
    for i in range(2): c = cartridge((0,.0010,.0075-i*.0088),L=.62); P += c
    R = Matrix.Rotation(-RK,4,'X')
    for o in P: apply(o,True); o.data.transform(R); o.data.transform(Matrix.Translation((0,-.0030,.0000)))
    return P
def build():
    out = []
    for N, k in KIND.items():
        g = empty(N); join(N+'Body',frame(N,k),(0,0,0),g); sl = join(N+'Slide',slide(N,k),(0,0,0),g); join(N+'Irons',irons(N,k),(0,0,0),sl); trigger(N,g,'f_dark'); o = (0,-.0030,0); join(N+'Mag',mag(k),o,g); join(N+'MagBig',mag(k,.142),o,g); join(N+'MagQuick',mag(k,.104,1),o,g)
        b = k['y1']; e = dict(Moth=b+.002,Trill=b+.030,Hornet=b+.072)[N]; z = Z1-(.002 if N == 'Hornet' else 0); empty(N+'Muzzle',(0,e,B),g); empty(N+'Thread',(0,e-.001,B),g); empty(N+'Port',(.0140,.036,.0340),g); empty(N+'Rail',(0,.004,z),sl); empty(N+'Under',(0,b-.024,-.0095),g); empty(N+'Eye',(0,k['y0']+.012,z+.0070),g); empty(N+'Post',(0,b-.012,z+.0070),g); out.append(N)
    return out
VIEWS = [((.62,.02,.20),(0,.03,-.022)),((-.42,-.34,.24),(0,.03,-.018))]
