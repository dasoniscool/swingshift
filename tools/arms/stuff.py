# What the streaks bring: a supply crate on runners with its parachute, the Watchpost (three legs, a gun with a shield), the Snow Owl with four rotors, and one charge of the Thunder Line. All our own shapes.
from base import *
PI = math.pi
def crate():
    P = [box((.92,.62,.50),(0,0,.36),'f_olive',.012,seg=2,edge=None) if 0 else box((.92,.62,.50),(0,0,.36),'f_olive',.012)]
    for x in (-.40,0,.40): P += [box((.055,.655,.535),(x,0,.36),'f_dark',.006)]
    for z in (.135,.585): P += [box((.955,.655,.045),(0,0,z),'f_dark',.006)]
    for s in (-1,1):
        P += [sweep([(-.62,s*.24,.115),(-.54,s*.24,.040),(-.40,s*.24,.022),(.40,s*.24,.022),(.54,s*.24,.040),(.62,s*.24,.115)],[.022]*6,[.012]*6,'f_steel')]
        P += [box((.030,.030,.10),(x,s*.24,.075),'f_dark',.004) for x in (-.36,0,.36)]
        P += [box((.12,.030,.05),(x,s*.336,.46),'f_steel',.006) for x in (-.20,.20)]
        P += [box((.20,.012,.11),(-.20,s*.318,.30),'f_yel',.002), box((.030,.013,.045),(-.24,s*.320,.30),'f_dark',.001), box((.030,.013,.075),(-.20,s*.320,.30),'f_dark',.001), box((.030,.013,.045),(-.16,s*.320,.30),'f_dark',.001)]
        P += [torus(.05,.008,(s*.49,0,.40),'f_steel','X',24,8), box((.02,.05,.03),(s*.478,0,.45),'f_dark',.003)]
    P += [box((.94,.05,.012),(0,y,.620),'t_strap',.003) for y in (-.18,.18)]+[box((.09,.10,.030),(0,0,.625),'f_steel',.006)]
    return P
def chute(): # a round canopy with panels in turn, lines down to the crate
    P = []; n = 16; R_ = 1.55; top = 3.35
    for i in range(n):
        a0, a1 = i*2*PI/n, (i+1)*2*PI/n; V_ = []; F = []
        for j in range(8):
            u = .06+j/7*.94; r = R_*math.sin(u*PI*.56)/math.sin(PI*.56); z = top-1.05*(1-math.cos(u*PI*.56))
            for k in range(5): t = k/4; a = a0+(a1-a0)*t; b = 1+.045*math.sin(t*PI)*u; V_.append((math.cos(a)*r*b,math.sin(a)*r*b,z+.05*math.sin(t*PI)*u))
        for j in range(7):
            for k in range(4): q = j*5+k; F.append((q,q+5,q+6,q+1))
        m = bpy.data.meshes.new('c'); m.from_pydata(V_,[],F); m.materials.append(M['t_tag' if i % 4 == 0 else 't_coat'] if 'M' in globals() and isinstance(globals()['M'],dict) else bpy.data.materials['t_tag' if i % 4 == 0 else 't_coat']); o = bpy.data.objects.new('c',m); C().collection.objects.link(o); s = o.modifiers.new('s','SOLIDIFY'); s.thickness = .012; P.append(o)
        a = a0; r = R_; P.append(cyl(.004,(Vector((math.cos(a)*r,math.sin(a)*r,2.30))-Vector((0,0,.95))).length,tuple((Vector((math.cos(a)*r,math.sin(a)*r,2.30))+Vector((0,0,.95)))/2),'t_strap','Z',0,n=5))
        o = P[-1]; d = Vector((math.cos(a)*r,math.sin(a)*r,1.35)); apply(o,True); c_ = Vector((math.cos(a)*r,math.sin(a)*r,2.30+.95-.95))
        c_ = (Vector((math.cos(a)*r,math.sin(a)*r,2.30))+Vector((0,0,.95)))/2; o.data.transform(Matrix.Translation(-c_)); o.data.transform(d.to_track_quat('Z','Y').to_matrix().to_4x4()); o.data.transform(Matrix.Translation(c_))
    P += [cyl(.030,.05,(0,0,.95),'f_steel','Z',.004)]
    for x, y in ((-.42,-.28),(.42,-.28),(-.42,.28),(.42,.28)): P.append(sweep([(x,y,.60),(x*.5,y*.5,.78),(0,0,.95)],[.008]*3,[.004]*3,'t_strap'))
    return P
def base():
    P = [cyl(.055,.10,(0,0,.70),'f_dark','Z',.004,edge=E), cyl(.040,.20,(0,0,.60),'f_steel','Z',.003,edge=E), cyl(.075,.030,(0,0,.755),'f_steel','Z',.004,edge=E)]
    for i in range(3):
        a = PI/2+i*2*PI/3; c, s = math.cos(a), math.sin(a); at = lambda r, z: (c*r,s*r,z)
        P += [sweep([at(.05,.64),at(.20,.43),at(.52,.045)],[.024,.022,.018],[.017,.015,.013],'f_olive'), sweep([at(.035,.52),at(.16,.44),at(.235,.385)],[.009]*3,[.009]*3,'f_steel'), cyl(.055,.016,at(.54,.012),'f_dark','Z',.004,edge=E), ball(.022,at(.525,.040),'f_steel',(1,1,1),14), box((.05,.05,.04),at(.06,.655),'f_dark',.006,rot=(0,0,a)), cyl(.009,.07,at(.215,.415),'f_steel','X' if abs(s) > .9 else 'Y',.001,n=12)]
    return P
def head(): # origin where it turns; barrel towards +Y
    P = [box((.030,.10,.17),(s*.085,0,.075),'f_olive',.006) for s in (-1,1)]+[box((.20,.10,.030),(0,0,.010),'f_olive',.006), cyl(.022,.21,(0,0,.12),'f_steel','X',.002,edge=E)]
    P += [prof([(-.23,.06),(-.23,.17,.02),(-.10,.195,.01),(.16,.195,.02),(.20,.165,.01),(.20,.075,.01),(.10,.055,.01)],.105,'f_dark',.004,edge=E), box((.075,.20,.016),(0,.02,.204),'f_steel',.003), box((.06,.09,.04),(0,-.18,.215),'f_dark',.005,edge=E), cyl(.017,.012,(0,-.225,.222),'f_lens' if 0 else 'f_red','Y',.001)]
    P += [ring([(.012,.20),(.034,.20),(.036,.22),(.036,.44),(.030,.455),(.012,.455)],.125,'f_dark',n=30), ring([(.008,.44),(.016,.44),(.016,.60),(.024,.61),(.024,.67),(.020,.68),(.008,.68)],.125,'f_steel',n=28)]
    for i in range(5):
        for k in range(6): a = k*PI/3+(i%2)*.5; P.append(cyl(.0075,.004,(math.cos(a)*.0350,.245+i*.042,.125+math.sin(a)*.0350),'f_grime','X' if abs(math.cos(a)) > .7 else 'Z',0,n=10))
    P += [box((.13,.19,.15),(.125,-.02,.105),'f_olive',.010), box((.10,.022,.03),(.125,.082,.15),'f_steel',.004), box((.135,.04,.014),(.125,-.02,.186),'f_steel',.003)]
    for i in range(7): P.append(cartridge((.052-i*.004,-.045+i*.004,.178+.012*math.sin(i*.5)),L=1.1))
    for s in (-1,1): P += [box((.150,.012,.24),(s*.185,.235,.115),'f_olive',.006,rot=(0,0,s*-.30)), box((.17,.014,.018),(s*.185,.238,.225),'f_dark',.003,rot=(0,0,s*-.30))]
    P += [box((.045,.004,.10),(-.20,.245,.11),'f_tan',.001,rot=(0,0,.30)), cyl(.006,.26,(-.06,-.16,.33),'f_dark','Z',.001,n=8), ball(.010,(-.06,-.16,.46),'f_red',(1,1,1),10)]
    return P
def owl():
    P = [lathe([(.0001,-.27),(.06,-.262),(.105,-.21),(.130,-.10),(.135,.02),(.118,.14),(.075,.225),(.0001,.255)],(0,0,.02),'t_coat','Y',30)]
    P += [ring([(.128,-.02),(.140,-.02),(.140,.02),(.128,.02)],.02,'f_dark',n=30), box((.16,.24,.05),(0,-.02,-.095),'f_dark',.012,edge=E)]
    for s in (-1,1): # two big eyes and the ears of an owl
        P += [cyl(.047,.030,(s*.052,.205,.055),'f_dark','Y',.005,n=30,edge=E,rot=(0,0,0)) if 0 else cyl(.047,.030,(s*.052,.205,.055),'f_dark','Y',.005,n=30,edge=E), cyl(.034,.010,(s*.052,.223,.055),'f_red','Y',.002,n=26), box((.030,.080,.075),(s*.085,.10,.145),'f_dark',.006,rot=(.5,s*.35,0))]
        for t in (-1,1): c = (s*.34,t*.30,.075); P += [sweep([(s*.10,t*.09,.02),(s*.22,t*.20,.055),c],[.026,.020,.018],[.012,.010,.010],'t_coat'), cyl(.034,.070,(c[0],c[1],.070),'f_dark','Z',.004,edge=E), torus(.215,.009,(c[0],c[1],.095),'f_dark','Z',44,8), *[sweep([(c[0]+math.cos(a)*.03,c[1]+math.sin(a)*.03,.075),(c[0]+math.cos(a)*.212,c[1]+math.sin(a)*.212,.093)],[.005]*2,[.004]*2,'f_dark') for a in (PI/4,3*PI/4,5*PI/4,7*PI/4)]]
        P += [sweep([(s*.09,-.10,-.11),(s*.13,-.10,-.20),(s*.13,.02,-.215),(s*.13,.14,-.20)],[.007]*4,[.007]*4,'f_steel')]
    P += [ring([(.006,.02),(.016,.02),(.018,.03),(.018,.20),(.012,.205),(.012,.32),(.017,.325),(.017,.36),(.006,.36)],-.145,'f_dark',n=22), box((.05,.14,.05),(0,.0,-.140),'f_dark',.006,edge=E), box((.05,.02,.02),(0,.235,.010),'f_yel',.004,taper=(1,.3,.3)) if 0 else box((.030,.030,.022),(0,.245,.015),'f_yel',.004), box((.10,.16,.008),(0,-.24,.10),'t_tag',.002,rot=(-.35,0,0))]
    return P
def rotor(): return [cyl(.016,.030,(0,0,.010),'f_steel','Z',.002,edge=E,n=18), *[box((.180,.030,.0035),(s*.098,0,.016),'f_dark',.001,rot=(s*.22,0,0)) for s in (-1,1)]]
def shell():
    P = [lathe([(.0001,.46),(.020,.45),(.060,.36),(.088,.22),(.092,.05),(.088,-.14),(.060,-.26),(.045,-.30),(.045,-.40),(.0001,-.40)],(0,0,0),'f_olive','Y',30), ring([(.091,.08),(.095,.08),(.095,.13),(.091,.13)],0,'f_yel',n=30), cyl(.020,.04,(0,.455,0),'f_steel','Y',.004)]
    for i in range(4): a = PI/4+i*PI/2; P.append(box((.115,.17,.007),(math.cos(a)*.085,-.33,math.sin(a)*.085),'f_dark',.001,rot=(0,-a,0)))
    P.append(ring([(.125,-.42),(.132,-.42),(.132,-.32),(.125,-.32)],0,'f_dark',n=30)); return P
def flat(L): return [o for q in L for o in (flat(q) if isinstance(q,(list,tuple)) else [q])]
ALL = {'SupplyCrate':crate,'SupplyChute':chute,'PostBase':base,'PostHead':head,'OwlBody':owl,'OwlRotor':rotor,'ThunderShell':shell}
def build():
    mat('f_olive',(74,80,52),.62,.15); mat('f_yel',(206,164,48),.6); mat('t_coat',(196,202,204),.9); mat('t_tag',(214,104,34),.85); mat('t_strap',(60,62,54),.9); out = []
    for n, f in ALL.items(): g = empty(n); join(n+'Body',flat(f()),(0,0,0),g); out.append(n)
    return out
LENS = 45
VIEW = {'SupplyCrate':[((1.6,1.5,1.2),(0,0,.3))],'SupplyChute':[((4.6,4.2,1.4),(0,0,2.1))],'PostBase':[((1.4,1.3,1.0),(0,0,.36))],'PostHead':[((1.1,1.1,.6),(0,.12,.12)),((-1.0,-1.0,.6),(0,.12,.12))],'OwlBody':[((1.2,1.5,.5),(0,0,0))],'OwlRotor':[((.4,.4,.3),(0,0,0))],'ThunderShell':[((1.2,.9,.5),(0,0,0))]}
