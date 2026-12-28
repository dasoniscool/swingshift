# The soldier's gloved hands, sculpted: the right one round a grip with its finger along the trigger, the left one open like a cup under a handguard.  Pictures: blender -b --factory-startup -P tools/arms/hands.py -- <folder>
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from base import *
import numpy as np; from trooper import DIR, WRI, side, Y
D, N, T = Vector((0,1,0)), Vector((0,0,-1)), Vector((-1,0,0)); LEN = (.0455,.0490,.0465,.0375); RAD = (.0104,.0108,.0104,.0094); AT = [(.086-(.002,0,.003,.009)[i],.001,.0315-.0213*i) for i in range(4)]
FINGERS = {'R':((.12,.42,.80),(.80,1.95,2.95),(.84,2.00,3.00),(.90,2.05,3.05)), 'L':((.78,1.60,2.25),(.86,1.72,2.40),(.90,1.78,2.45),(.95,1.82,2.45))}
THUMB = {'R':((.046,(.62,.36,.66)),(.034,(.72,.66,.02)),(.028,(.62,.74,-.30))), 'L':((.046,(.22,.84,.50)),(.034,(.40,.90,.12)),(.028,(.58,.80,.0)))}
pt = lambda d, n, t: D*d+N*n+T*t
def hand(s):
    k = 'L' if s < 0 else 'R'; P, S, J = [], [], [] # shapes; segments (a, b, inner side); joints
    rows = [(-.020,.0265,.0195,.000,.000),(.000,.0275,.0200,.001,.000),(.018,.0335,.0195,.002,.001),(.040,.0395,.0180,.001,.001),(.064,.0425,.0158,.000,.000),(.084,.0425,.0135,.000,-.001),(.094,.0405,.0090,.001,-.002)]
    P.append(loft([(pt(d,n,t),(a,b),T,N) for d, a, b, n, t in rows],'t_glove',32,5,1.18)); P.append(ball(.019,pt(.030,.011,.021),'t_glove',(.95,1.5,.85),20)); P.append(ball(.0165,pt(.036,.010,-.021),'t_glove',(.85,1.9,.75),20))
    def seg(a, b, ra, rb, inn): P.append(tube(a,b,ra,rb,'t_glove',18,.0002)); S.append((a,b,inn))
    for i in range(4):
        c = pt(*AT[i]); fan = (.05,.01,-.02,-.05)[i]*(1 if k == 'L' else .3); P.append(ball(RAD[i]*1.16,c,'t_glove',(1,1,1),16))
        for j, a in enumerate(FINGERS[k][i]):
            v = (D*math.cos(a)+N*math.sin(a)+T*fan).normalized(); L = LEN[i]*(1,.66,.56)[j]; r0, r1 = RAD[i]*(1.05,.96,.90)[j], RAD[i]*(.95,.89,.78)[j]; e = c+v*L; inn = (N*math.cos(a)-D*math.sin(a)).normalized(); seg(c,e,r0,r1,inn); P.append(ball(RAD[i]*(1.0,.94,.80)[j],e,'t_glove',(1,1,1),16))
            if j: J.append((c,v,-inn))
            c = e
    c = pt(.020,.007,.030); P.append(ball(.0150,c,'t_glove',(1,1,1),16))
    for j, (L, v) in enumerate(THUMB[k]): v = (D*v[0]+N*v[1]+T*v[2]).normalized(); e = c+v*L; r = (.0142,.0122,.0112)[j]; inn = (D-v*D.dot(v)).normalized() if k == 'L' else (N-v*N.dot(v)-T*.6).normalized(); seg(c,e,r,(.0120,.0112,.0092)[j],inn); P.append(ball((.0124,.0114,.0094)[j],e,'t_glove',(1,1,1),16)); J.append((c,v,-inn)) if j else 0; c = e
    h = blob(P,['t_glove','t_palm'],.0016,5,1.); m = h.data; q = np.empty(len(m.vertices)*3); m.vertices.foreach_get('co',q); q = q.reshape(-1,3); nn = np.empty(len(q)*3); m.vertices.foreach_get('normal',nn); nn = nn.reshape(-1,3); arr = np.array
    dist = np.full(len(q),9.); inner = np.zeros((len(q),3))
    for a, b, i_ in S: a, b = arr(a), arr(b); u = np.clip(((q-a)@(b-a))/((b-a)@(b-a)),0,1); d = np.linalg.norm(q-a-u[:,None]*(b-a),axis=1)-.0100; w = d < dist; dist[w] = d[w]; inner[w] = arr(i_)
    pal = (q@arr(D) < .080)&(dist > .0045); inner[pal] = arr(N); f = np.einsum('ij,ij->i',nn,inner); mv = np.zeros(len(q))
    for c, v, o in J: r = q-arr(c); x = r@arr(v); y = np.linalg.norm(r-x[:,None]*arr(v),axis=1); w = np.exp(-(x/.0075)**2)*(y < .016); mv += w*np.sin(x*1500)*.00028*np.where(f < .2,1,.8) # folds over the joints
    dd, tt = q@arr(D), q@arr(T); mv += np.where(pal&(f > .3),-.0007*np.exp(-((dd-.066+.20*(tt-.0))/.0014)**2)-.0007*np.exp(-((dd-.034-.28*(tt))/.0014)**2),0) # creases of the palm
    mv += -.0007*np.exp(-((f-.16)/.085)**2)+.0004*np.exp(-((f+.06)/.09)**2) # the seam where leather meets cloth
    mv += .0006*(f > .22); m.vertices.foreach_set('co',(q+nn*mv[:,None]).ravel()); m.update(); fv = np.zeros(len(m.loops),'i4'); m.loops.foreach_get('vertex_index',fv)
    for p in m.polygons: p.material_index = int(sum(f[v] for v in p.vertices)/len(p.vertices) > .18)
    out = [h]
    for i in range(4): # hard knuckles, and a rib along the back of each finger
        c = pt(*AT[i]); out.append(ball(.0100,c+D*(.000)-N*.0105,'t_pad',(1.0,1.35,.62),20)); a = FINGERS[k][i][0]; b = (D*math.cos(a)+N*math.sin(a)); o = (D*math.sin(a)-N*math.cos(a))
        out.append(sweep([c+b*x*LEN[i]+o*(RAD[i]*.93+.0004) for x in (.36,.50,.64,.78)],.0052,.0022,'t_pad',T,12,4,1))
    out.append(box((.066,.018,.0055),pt(.070,-.0150,-.001),'t_pad',.0024,seg=3)); out.append(loft([(pt(d,0,0),(.0290+.0010*(d > -.013),.0225+.0012*(d > -.016)),T,N) for d in (-.021,-.0195,-.012,-.003,-.0015)],'t_strap',40,3,1.12)); out.append(box((.022,.016,.0050),pt(-.0110,-.0225,.004),'t_hard',.0018,seg=2)); j = join('hand',out)
    if s < 0: j.scale = (-1,1,1); apply(j); bpy.context.view_layer.update(); j.data.flip_normals()
    d = side(DIR,s); n = Vector((DIR.z*s,0,-DIR.x)); n = (n-d*n.dot(d)).normalized(); t = Y # palms look at the body, thumbs forward
    B = Matrix(((-s*t.x,d.x,-n.x),(-s*t.y,d.y,-n.y),(-s*t.z,d.z,-n.z))); j.data.transform(B.to_4x4()); j.data.transform(Matrix.Translation(side(WRI,s))); return j
if __name__ == '__main__':
    out = sys.argv[sys.argv.index('--')+1]; bpy.ops.wm.read_factory_settings(use_empty=True); fmats(); from soldier import studio, shoot; from trooper import mats; mats(); V_ = []
    for s in (-1,1):
        j = hand(s); d = side(DIR,s); n = Vector((DIR.z*s,0,-DIR.x)); n = (n-d*n.dot(d)).normalized(); w = side(WRI,s); print('HAND',s,tris([j])); a, b = ((.068,.040) if s < 0 else (.088,.036)); c = w+d*a+n*b; g = box((.046,.20,.050) if s < 0 else (.030,.13,.046),(0,0,0),'t_metal',.008,seg=4); g.matrix_world = Matrix.Translation(c)@Matrix((( n.x,Y.x,d.x),(n.y,Y.y,d.y),(n.z,Y.z,d.z))).to_4x4(); C().view_layer.update()
        q = w+d*.06+n*.02; V_ += [(q+Y*.55+d*.25+n*.12,q,85),(q-n*.6+Y*.12,q,85),(q+n*.55+d*.15-Y*.2,q,85)]
    [C().scene.collection.objects.link(o) for o in bpy.data.objects if o.type == 'MESH' and not o.users_collection]; studio((520,520),24); shoot(C().scene.camera,out,'hand',V_)
