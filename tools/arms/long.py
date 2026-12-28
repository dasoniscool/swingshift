# The long guns: Skarn 90 (bolt action, one round one man), Cairn (its quick self-loading cousin), Heron (old wood and steel, hits hard), Stoat (small modern marksman rifle). Our own designs.
# Same grip and the same height of the barrel as the rifles, so every hand fits.
from base import *
import rifles
B = .046
def poly(vs, y0, y1, m, bevel=.0012, e=E, seg=3, angle=25): # an outline in (x, z), pulled along the gun
    n = len(vs); o = mesh('p',[(x,y0,z) for x,z in vs]+[(x,y1,z) for x,z in vs],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m); finish(o,m,bevel,seg,e,angle); return o
def octa(w, h, c, z): return [(-w,z-h+c),(-w+c,z-h),(w-c,z-h),(w,z-h+c),(w,z+h-c),(w-c,z+h),(-w+c,z+h),(-w,z+h-c)]
def pill(y0, y1, z, h, d=.06, x=0, slant=0): # a long hole with round ends, seen from the side
    r = h*.49; return prof([(y0,z-h/2,r),(y1,z-h/2,r),(y1+slant,z+h/2,r),(y0+slant,z+h/2,r)],d,'f_grime',raw=True,x=x,res=5)
def knurl(L, r, y0, y1, z, n=28, m='f_dark', t=.0010, ax='Y', c=None): # ridges round a drum
    for i in range(n):
        a = i*2*PI/n; d = y1-y0
        if ax == 'Y': L.append(box((.0013,d,t*2),(math.sin(a)*r,(y0+y1)/2,z+math.cos(a)*r),m,.0003,rot=(0,a,0),seg=1))
        elif ax == 'Z': L.append(box((.0013,t*2,d),(c[0]+math.sin(a)*r,c[1]+math.cos(a)*r,(y0+y1)/2),m,.0003,rot=(0,0,-a),seg=1))
        else: L.append(box((d,.0013,t*2),((y0+y1)/2,c[0]+math.sin(a)*r,c[1]+math.cos(a)*r),m,.0003,rot=(-a,0,0),seg=1))
def hexes(pts, x, r=.0026, m='f_dark'): # sunk screws with a six-sided hole, on both sides
    P = []
    for y, z in pts:
        for s in (-1,1): c = cyl(r,.0016,(s*x,y,z),m,'X',.0004,n=20,edge=E); cut(c,cc(r*.52,.0014,(s*(x+.0006),y,z),'X',n=6)); P.append(c)
    return P
def longscope(z, y0=-.106, R=.0290, tan=False): # eyepiece, power ring with a fin, two tall drums, side wheel, sunshade, open caps, two mounts
    k = 'f_dark'; P = [ring([(.0150,y0),(.0205,y0),(.0214,y0+.003),(.0214,y0+.026),(.0204,y0+.030),(.0204,y0+.050),(.0172,y0+.056),(.0154,y0+.064),(.0154,.128),(.0170,.136),(R-.003,.176),(R,.182),(R,.236),(R-.0012,.239),(R-.0030,.239),(R-.0030,.190),(.0120,.13),(.0120,y0+.06),(.0150,y0+.03)],z,k,n=56)]
    knurl(P,.0214,y0+.006,y0+.022,z,34); P += [ring([(.0200,y0+.033),(.0222,y0+.034),(.0222,y0+.046),(.0200,y0+.047)],z,k,n=48),box((.0050,.0085,.0110),(.0150,y0+.040,z+.0205),k,.0014,rot=(0,.62,0),edge=E)]
    knurl(P,.0222,y0+.0355,y0+.0445,z,40,t=.0007); P += [box((.0008,.0050,.0018),(0,y0+.049,z+.0207),'f_ink',.0002)]
    P += [ring([(R-.0004,.202),(R+.0008,.203),(R+.0008,.206),(R-.0004,.207)],z,E,n=56)]
    # the saddle with its drums
    P += [ball(.0215,(0,.040,z),k,(1.02,1.10,1.02),30)]
    top = z+.0190; P += [lathe([(.0001,0),(.0118,0),(.0118,.0030),(.0128,.0040),(.0128,.0170),(.0118,.0184),(.0050,.0188),(.0001,.0188)],(0,.040,top),k,'Z',40,.0005,E)]; knurl(P,.0128,top+.0056,top+.0160,0,30,ax='Z',c=(0,.040),t=.0007)
    for i in range(20): a = i*2*PI/20; P.append(box((.0005,.0005,.0022 if i%5 else .0032),(math.sin(a)*.0119,.040+math.cos(a)*.0119,top+.0018),'f_ink',0,rot=(0,0,-a)))
    P += [lathe([(.0001,0),(.0112,0),(.0112,.0026),(.0122,.0036),(.0122,.0145),(.0110,.0158),(.0001,.0158)],(.0180,.040,z),k,'X',40,.0005,E)]; knurl(P,.0122,.0230,.0330,0,28,ax='X',c=(.040,z),t=.0007)
    P += [lathe([(.0001,0),(.0165,0),(.0165,-.0016),(.0178,-.0026),(.0178,-.0098),(.0165,-.0108),(.0001,-.0108)],(-.0180,.040,z),k,'X',44,.0005,E)]; knurl(P,.0178,-.0275,-.0210,0,36,ax='X',c=(.040,z),t=.0007); P += [cyl(.0090,.0006,(-.0290,.040,z),'f_grime','X',0,n=30),cyl(.0024,.0008,(-.0293,.040,z),E,'X',0,n=12)]
    # a cap, standing open on its hinge (the one at the eye would stand in the view)
    for y, r, s in ((.239,R,1),): P += [box((.0090,.0060,.0050),(0,y,z+r+.0008),k,.0010,edge=E),cyl(r+.0004,.0024,(0,y+s*.0060,z+r*2+.0010),k,'Y',.0008,n=44,rot=(PI/2-s*.16,0,0),edge=E)]
    # two mounts, each with four screws and a clamp below
    for y in (-.008,.088):
        P += [ring([(.0150,y-.0100),(.0186,y-.0100),(.0186,y+.0100),(.0150,y+.0100)],z,'f_poly',n=44),prof([(y-.0100,.0700),(y+.0100,.0700),(y+.0100,z-.0110,.002),(y-.0100,z-.0110,.002)],.0220,'f_poly',.0012,edge=E),box((.0360,.0190,.0090),(0,y,.0725),'f_poly',.0014,edge=E)]
        for s in (-1,1): P += [box((.0062,.0200,.0090),(s*.0186,y,z),'f_poly',.0010,edge=E),*[cyl(.0019,.0010,(s*.0186,y+q,z+.0047),E,'Z',.0002,n=6) for q in (-.0060,.0060)],cyl(.0042,.0036,(s*.0192,y,.0725),'f_dark','X',.0006,n=6,edge=E)]
    return P, [y0+.008,.226], .0150, R-.0030
def sidestock(kind, m, e): # the back of a chassis: a beam, a butt that adjusts, a cheek piece on two posts
    P = [prof([(-.080,.0330,.002),(-.080,.0050,.002),(-.094,.0010,.006),(-.196,-.0060,.008),(-.216,.0070,.006),(-.216,.0310,.004)],.0270,m,.0026,seg=3,edge=e)]
    cut(P[0],pill(-.176,-.112,.0130,.0125,slant=.004),*[cc(.0022,.06,(0,-.192+i*.0085,.0225)) for i in range(2)]); P += hexes([(-.090,.0240),(-.100,.0085)],.0136)
    P += [cyl(.0052,.040,(s*.0072,-.226,z),'f_bolt','Y',.0006,n=18,edge=E) for s, z in ((0,.0230),(0,.0050))]; hv = kind == 'heavy'
    bt = prof([(-.232,.0400,.004),(-.232,-.0330,.004),(-.244,-.0560,.008),(-.262,-.0590,.004),(-.268,.0470,.005),(-.240,.0480,.005)],.0280,m,.0032,seg=4,edge=e); cut(bt,prof([(-.243,.0200,.004),(-.243,-.0300,.004),(-.254,-.0380,.003),(-.257,.0200,.003)],.0400,'f_grime',raw=True)); P.append(bt)
    P += [box((.0290,.0030,.0980),(0,-.2660-.0036*i,-.0055),'f_poly' if i%2 else 'f_dark',.0008,edge=E) for i in range(3 if hv else 2)]; q = -.2735-(.0036 if hv else 0); P += [prof([(q,.0450,.004),(q,-.0560,.004),(q-.0150,-.0570,.007),(q-.0190,-.0100,.02),(q-.0150,.0450,.007)],.0300,'f_rub',.0034)]; P += [box((.0304,.0016,.0024),(0,q-.0172+abs(i-5)*.00045,.036-i*.0090),'f_grime',0) for i in range(11)]
    P += [cyl(.0120,.0090,(0,-.2230,.0140),'f_dark','X',.0010,n=36,edge=E)]; knurl(P,.0120,-.0040,.0040,0,26,ax='X',c=(-.2230,.0140))
    if kind != 'light': # cheek piece with its thumb wheel
        P += [cyl(.0042,.0420,(0,y,.0400),'f_bolt','Z',.0006,n=16,edge=E) for y in (-.196,-.150-.020)]; ck = loft([((0,-.160,.0600),(.0110,.0050),(1,0,0),(0,0,1)),((0,-.170,.0640),(.0158,.0086),(1,0,0),(0,0,1)),((0,-.205,.0650),(.0168,.0092),(1,0,0),(0,0,1)),((0,-.232,.0640),(.0160,.0086),(1,0,0),(0,0,1)),((0,-.240,.0600),(.0120,.0050),(1,0,0),(0,0,1))],'f_poly',34,5,1.6); P += [finish(ck,'f_poly',0),*[box((.0344,.0018,.0040),(0,-.182-i*.0090,.0655),'f_grime',0) for i in range(5)],cyl(.0092,.0060,(0,-.183,.0375),'f_dark','Z',.0008,n=30,edge=E)]
    if hv: P += [cyl(.0062,.030,(0,-.246,-.0700),'f_dark','Z',.0008,n=20,edge=E),cyl(.0100,.0060,(0,-.246,-.0870),'f_rub','Z',.0014,n=24)]
    P += [cyl(.0058,.0030,(-.0136,-.110,.0215),'f_dark','X',.0006,n=22,edge=E),cyl(.0036,.0034,(-.0140,-.110,.0215),'f_grime','X',0,n=18)]; return P
def boxmag(w, y0, y1, h, tilt=0., pull=False, ribs=3, m=S_, round_=1.): # a straight box: ribs, a floor plate, a window with rounds
    z0 = .0150; P = [prof([(y0,z0,.001),(y1,z0,.001),(y1+tilt*h,-h,.003),(y0+tilt*h,-h,.003)],w,m,.0016,edge=E,seg=3)]; L = y1-y0
    cut(P[0],*[prof([(y0+.008+tilt*.02,-.008-i*.0125,.0015),(y1-.008+tilt*.02,-.008-i*.0125,.0015),(y1-.008+tilt*.02,-.0125-i*.0125,.0015),(y0+.008+tilt*.02,-.0125-i*.0125,.0015)],.0014,'f_grime',raw=True,x=s*w/2) for i in range(max(1,int((h-.012)/.0125))) for s in (-1,1)])
    P += [box((w+.0032,L+.0050,.0075),(0,(y0+y1)/2+tilt*(h+.002),-h-.0015),'f_poly',.0020,rot=(0,0,0),edge='f_pedge'),box((w*.5,.0024,.0090),(0,y0-.0010,-.004),'f_dark',.0008,edge=E)]
    if pull: c = (y0+y1)/2+tilt*h; P += [sweep([(0,c+.016,-h-.004),(0,c+.014,-h-.020),(0,c,-h-.027),(0,c-.014,-h-.020),(0,c-.016,-h-.004)],[.0095]*5,[.0022]*5,'f_rub',sub=6,n=12)]
    for i in range(2): P += cartridge(((.0035 if i%2 else -.0035),(y0+y1)/2-.004,z0+.0045-i*.0085),L=1.0*round_)
    return P
def skarn():
    P = []; m, e = 'f_olive', 'f_oedge'
    # the action: a round steel tube, open on the right, with a raceway for the handle
    ac = ring([(.0098,-.058),(.0160,-.058),(.0168,-.055),(.0168,.160),(.0098,.160)],B,S_,n=48); cut(ac,cb((.030,.078,.0200),(.0135,.080,.0500)),cb((.030,.0160,.0400),(.0140,-.040,.0400)),cb((.0220,.060,.0110),(.0140,-.010,.0500)),cb((.0300,.110,.0100),(0,.100,.0310))); P += [ac,ring([(.0100,.140),(.0186,.140),(.0186,.156),(.0100,.156)],B,S_,n=48)]
    P += [box((.0030,.0200,.0070),(-.0170,-.030,.0500),'f_dark',.0010,edge=E),cyl(.0024,.0030,(-.0186,-.036,.0500),E,'X',.0005,n=14)] # catch that lets the bolt out
    # the chassis
    ch = prof([(-.082,.0370,.002),(-.082,.0060,.003),(-.040,.0050,.004),(.086,.0060,.003),(.087,-.0150,.003),(.154,-.0150,.004),(.163,.0080,.006),(.176,.0120,.004),(.176,.0400,.002)],.0318,m,.0024,edge=e,seg=4)
    cut(ch,cb((.0262,.0600,.08),(0,.1205,-.0100)),*[prof([(-.030,.0125,.003),(.060,.0125,.003),(.070,.0230,.003),(-.020,.0230,.003)],.0028,'f_grime',raw=True,x=s*.0160) for s in (-1,1)],cb((.030,.0180,.0300),(.0200,-.041,.0400)),*[prof([(.094,-.0100,.002),(.148,-.0100,.002),(.152,.0020,.002),(.094,.0020,.002)],.0022,'f_grime',raw=True,x=s*.0162) for s in (-1,1)]); P.append(ch)
    P += hexes([(-.070,.0140),(-.070,.0300),(.082,.0300),(.166,.0220),(.166,.0340)],.0160); P += [box((.0006,.0010 if i%3 else .0026,.0036),(-.0162,.006+i*.0040,.0305),'f_ink',0) for i in range(12)]
    P += [box((.0362,.0100,.0060),(0,.0865,-.0040),'f_dark',.0014,edge=E),cyl(.0040,.0034,(.0170,-.052,.0245),E,'X',.0006,n=18),prof([(-.060,.0225,.001),(-.052,.0285,.002),(-.040,.0265,.002),(-.050,.0205,.002)],.0026,'f_dark',.0006,x=.0186,edge=E),box((.0006,.0036,.0036),(.0161,-.0340,.0315),'f_red',0)]
    # the hand guard: eight sides, long holes, a rail along the top
    a, b = .174, .430; fo = poly(octa(.0216,.0198,.0082,.0380),a,b,m,.0014,e,3); C_ = [cb((.0300,.5,.0270),(0,.30,.0390))]
    for i in range(5):
        y = a+.020+i*.047; C_ += [pill(y,y+.034,.0380,.0092),prof([(y,-.0046,.0045),(y+.034,-.0046,.0045),(y+.034,.0046,.0045),(y,.0046,.0045)],.06,'f_grime',raw=True)]; C_[-1].rotation_euler = (0,PI/2,0); C_[-1].location = (0,0,.020); apply(C_[-1],True)
    cut(fo,*C_); P.append(fo); P += [bar_(a-.002,b-.004,B,.0132,'f_dark',n=30),rail(a+.004,b-.006,.0570,.0196)]; P += hexes([(a+.010,.0380),(b-.010,.0290),(b-.010,.0470)],.0216,.0024)
    P.append(rail(-.050,.152,.0622,.0200))
    # a heavy barrel that gets thinner, with deep flutes in front
    bl = ring([(.0045,.150),(.0125,.150),(.0125,.420),(.0112,.450),(.0100,.640),(.0092,.664),(.0092,.672),(.0045,.672)],B,S_,n=48); cut(bl,*[cb((.0040,.150,.0052),(math.sin(q)*.0118,.545,B+math.cos(q)*.0118),(0,q,0)) for q in np_(0,2*PI,6)]); P.append(bl)
    # two legs, folded forward under the barrel
    P += [box((.0300,.0340,.0110),(0,.408,.0140),'f_dark',.0022,edge=E),cyl(.0062,.0420,(0,.424,.0090),'f_dark','X',.0008,n=24,edge=E)]
    for s in (-1,1):
        P += [cyl(.0062,.105,(s*.0135,.476,.0085),'f_dark','Y',.0008,n=22,edge=E),cyl(.0044,.070,(s*.0135,.556,.0085),'f_bolt','Y',.0006,n=18,edge=E),ring([(.0040,.526),(.0074,.526),(.0074,.534),(.0040,.534)],.0085,'f_dark',x=s*.0135),lathe([(.0001,0),(.0066,.002),(.0074,.010),(.0060,.018),(.0001,.018)],(s*.0135,.586,.0085),'f_rub','Y',22)]
        P += [torus(.0070,.0008,(s*.0135,.436+t*.0042,.0085),'f_bolt','Y',22,6) for t in range(18)]
    # guard round the trigger, the grip
    gd = prof([(.0260,.0080),(.0880,.0080),(.0880,-.0080,.003),(.0820,-.0300,.010),(.0440,-.0340,.010),(.0290,-.0190,.004)],.0140,m,.0016,edge=e,res=8); cut(gd,prof([(.0335,.0050,.002),(.0830,.0050,.002),(.0830,-.0070,.003),(.0795,-.0268,.008),(.0460,-.0308,.008),(.0335,-.0190,.004)],.05,S_,raw=True,res=8)); P.append(gd); P.append(prof([(.0850,.0010),(.0890,.0010),(.0895,-.0180,.002),(.0850,-.0250,.002),(.0815,-.0230,.002)],.0120,E,.0008))
    P += grip('f_poly','f_pedge'); return P
def skarn_bolt(): # origin on the axis of the barrel: it turns, then it slides
    P = [ring([(.0001,-.050),(.0094,-.050),(.0094,.112),(.0082,.116),(.0001,.116)],0,'f_bolt',n=36)]; cut(P[0],*[cb((.0030,.090,.0040),(math.sin(q)*.0100,.040,math.cos(q)*.0100),(0,q,0)) for q in (.9,2.6,4.4,5.6)])
    P += [ring([(.0001,-.084),(.0078,-.084),(.0112,-.078),(.0126,-.066),(.0126,-.052),(.0112,-.049),(.0001,-.049)],0,'f_dark',n=36),cyl(.0030,.0050,(0,-.0860,0),'f_red','Y',.0008,n=16)]; P += [box((.0014,.0100,.0024),(math.sin(q)*.0128,-.060,math.cos(q)*.0128),'f_dark',.0004,rot=(0,q,0),seg=1) for q in np_(0,2*PI,14)]
    P += [ring([(.0090,-.047),(.0140,-.047),(.0140,-.033),(.0090,-.033)],0,'f_bolt',n=32),sweep([(.0090,-.040,-.0010),(.0220,-.0410,-.0040),(.0380,-.0440,-.0120),(.0500,-.0470,-.0205)],[.0064,.0054,.0046,.0044],[.0064,.0054,.0046,.0044],'f_bolt',side=(0,1,0),n=20,sub=5,sq=1)]
    kn = ball(.0096,(.0560,-.0485,-.0250),'f_dark',(1.16,1,1),26); kn.rotation_euler = (0,.62,0); P.append(kn); P += [torus(.0094,.0008,(.0560,-.0485,-.0250),E,'X',30,8)]; return P
def skarn_brake():
    e = .672; m = poly([(-.0150,B-.0120),(.0150,B-.0120),(.0170,B-.0080),(.0170,B+.0090),(.0120,B+.0135),(-.0120,B+.0135),(-.0170,B+.0090),(-.0170,B-.0080)],e-.004,e+.062,S_,.0014,E); cut(m,cc(.0062,.3,(0,e,B),'Y'),*[prof([(e+.012+i*.0160,B-.0085,.001),(e+.0215+i*.0160,B-.0085,.001),(e+.0175+i*.0160,B+.0105,.001),(e+.008+i*.0160,B+.0105,.001)],.06,'f_grime',raw=True) for i in range(3)]); return [m,ring([(.0090,e-.014),(.0124,e-.014),(.0130,e-.012),(.0130,e-.004),(.0090,e-.004)],B,E),*[cyl(.0020,.0012,(s*.0172,e+.002,B),E,'X',.0003,n=6) for s in (-1,1)]]
def np_(a, b, n): return [a+(b-a)*i/n for i in range(n)]
def sniper(N, body, bolt, tip, stock, mags, e, rail_=.0704, zs=.1130, y0=-.106, R=.0290, bolto=(0,0,B), under=(0,.250,.0178), side=(.0216,.330,.0380), seat=(0,.1205,.0150)):
    g = empty(N); join(N+'Body',body,(0,0,0),g); ir = join(N+'Irons',(S := longscope(zs,y0,R))[0],(0,0,0),g); join(N+'Glass',[cyl(S[2],.0008,(0,S[1][0],zs),'f_glass','Y',0,n=40),cyl(S[3],.0008,(0,S[1][1],zs),'f_glass','Y',0,n=48)],(0,0,0),ir)
    join(N+'Tip',tip,(0,0,0),g); [join(N+k,stock(v),(0,0,0),g) for k, v in (('Stock','std'),('StockLight','light'),('StockHeavy','heavy'))]; trigger(N,g); bo = join(N+'Bolt',bolt,(0,0,0),g); bo.location = bolto
    for k, v in zip(('Mag','MagBig','MagQuick'),mags): join(N+k,v,seat,g)
    empty(N+'Muzzle',(0,e+.062,B),g); empty(N+'Thread',(0,e,B),g); empty(N+'Port',(.0180,.080,.0560),g); empty(N+'Rail',(0,.030,rail_),g); empty(N+'Under',under,g); empty(N+'Side',side,g); empty(N+'Eye',(0,.030,zs),g); empty(N+'Post',(0,.2,zs),g); return N
def Skarn(): mg = lambda h, **k: boxmag(.0252,.0925,.1485,h,.04,**k); return sniper('Skarn',skarn(),skarn_bolt(),skarn_brake(),lambda v: sidestock(v,'f_olive','f_oedge'),[mg(.050),mg(.074),mg(.050,pull=True)],.672)
KIND = dict(Skarn=Skarn)
def build(): mat('f_olive',(86,92,72),.62,.10); mat('f_oedge',(128,134,110),.55,.15); return [f() for f in KIND.values()]
RES = (1150,476); LENS = 62
VIEWS = [((1.45,-.10,.50),(0,.20,.015)),((-.95,-.62,.52),(0,.12,.04)),((.42,-.30,.36),(0,.05,.045))]
