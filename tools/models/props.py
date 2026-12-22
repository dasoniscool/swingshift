from kit import *
# ───────────────────────── props (origin on the surface they stand on)
def prop(name, objs): return join(name, objs)
# grapple anchor: hangs, origin = centre
prop('Anchor',[torus(.55,.075,(0,0,0),'orange','Y',48,12),torus(.55,.03,(0,.075,0),'oglow','Y',48,8),torus(.55,.03,(0,-.075,0),'oglow','Y',48,8),ball(.2,(0,0,0),'oglow',n=24),
   *[box((.28,.07,.07),(math.cos(k*PI/2+PI/4)*.35,0,math.sin(k*PI/2+PI/4)*.35),'dark',.015,rot=(0,-(k*PI/2+PI/4),0)) for k in range(4)], box((.24,.24,.16),(0,0,.67),'dark',.03), cyl(.05,.1,(0,0,.79),'steel','Z')])
prop('Lamp',[box((1,1,.12),(0,0,-.06),'dark',.02),box((.88,.88,.02),(0,0,-.125),'lamp',0)])
prop('Desk',[box((2.6,1,.09),(0,0,.86),'white',.02),*[box((.12,.12,.82),(sx*1.18,sy*.38,.41),'white',.015) for sx in(-1,1) for sy in(-1,1)],box((.5,.7,.5),(.8,0,.55),'white',.02),box((.44,.02,.2),(.8,-.355,.66),'steel',.005),box((.44,.02,.2),(.8,-.355,.42),'steel',.005)])
prop('Monitor',[box((.5,.3,.03),(0,0,.015),'black',.01),box((.1,.06,.3),(0,.05,.16),'black',.01),box((1.25,.07,.74),(0,0,.62),'black',.018)])
scr=box((1.17,.004,.66),(0,-.037,.62),'screen',0); join('MonitorScreen',[scr])
prop('Keyboard',[box((.62,.22,.03),(0,0,.015),'black',.008),*[box((.036,.036,.016),(-.27+c*.045,-.07+r*.047,.034),'dark' if (r+c)%7 else 'orange',.005,seg=1) for r in range(4) for c in range(13)]])
prop('Barrel',[cyl(.42,1.1,(0,0,.55),'orange','Z',.03),*[torus(.425,.028,(0,0,z),'dark','Z',36,8) for z in(.06,.38,.72,1.04)],cyl(.36,.02,(0,0,1.1),'dark','Z')])
prop('Cone',[box((.52,.52,.05),(0,0,.025),'black',.015),cyl(.2,.68,(0,0,.38),'orange','Z',.005,r2=.035),cyl(.152,.13,(0,0,.33),'white','Z',.002,r2=.121),cyl(.1,.1,(0,0,.53),'white','Z',.002,r2=.075)])
prop('JumpPad',[box((2.2,2.2,.12),(0,0,.06),'dark',.05),torus(.86,.055,(0,0,.13),'cyan','Z',48,8),torus(.52,.045,(0,0,.14),'cyan','Z',40,8),cyl(.26,.06,(0,0,.14),'orange','Z',.02)])
prop('Emitter',[box((.34,.34,.18),(0,0,.09),'dark',.03),cyl(.1,.08,(0,0,.2),'steel','Z'),cyl(.06,.05,(0,0,.25),'redglow','Z')])
prop('Core',[cyl(.36,.12,(0,0,-.56),'dark','Z',.03),cyl(.36,.12,(0,0,.56),'dark','Z',.03),cyl(.2,.08,(0,0,.65),'orange','Z',.02),cyl(.19,1.,(0,0,0),'green','Z',.05),*[cyl(.025,1.05,(math.cos(k*PI/2)*.31,math.sin(k*PI/2)*.31,0),'steel','Z',n=10) for k in range(4)]])
prop('CoreBase',[cyl(1.3,.14,(0,0,.07),'dark','Z',.04,n=48),torus(1.08,.05,(0,0,.14),'green','Z',56,8),cyl(.6,.12,(0,0,.17),'steel','Z',.03,n=40)])
fan=[cyl(.24,.2,(0,0,0),'dark')]
for i in range(5):
    a=i*2*PI/5; b=box((.42,.04,1.25),(0,0,.82),'steel',.012,rot=(0,0,.5)); b.matrix_world=Matrix.Rotation(a,4,'Y')@b.matrix_world; apply(b,True); fan.append(b)
prop('FanBlades',fan)
prop('FanFrame',[torus(1.62,.11,(0,0,0),'dark','Y',48,8),*[box((3.2,.05,.05),(0,-.22,0),'dark',.01,rot=(0,k*PI/4,0)) for k in range(4)],torus(.8,.025,(0,-.22,0),'dark','Y',40,6)])
# BOLT, the little test-lab bot (single wheel, big face, one floppy antenna)
bolt=empty('Bolt')
join('BoltWheel',[cyl(.15,.12,(0,0,.15),'black','X',.03),cyl(.08,.14,(0,0,.15),'orange','X',.01)],(0,0,.15),bolt)
join('BoltLegs',[box((.035,.09,.3),(s*.1,0,.25),'steel',.01) for s in(-1,1)]+[box((.24,.16,.06),(0,0,.4),'dark',.02)],parent=bolt)
bh=join('BoltHead',[box((.52,.42,.42),(0,0,.66),'white',.075,seg=5),box((.44,.03,.32),(0,.205,.66),'black',.03),*[cyl(.075,.05,(s*.275,0,.66),'orange','X',.012) for s in(-1,1)],
   tube((.12,-.05,.86),(.17,-.08,1.04),.011,.008,'dark',10,.001),ball(.035,(.17,-.08,1.05),'oglow')],(0,0,.45),bolt)
f=box((.38,.004,.26),(0,.223,.66),'screen',0); join('BoltFace',[f],(0,.223,.66),bh)

# planar UVs on the two screens
for n in ('MonitorScreen','BoltFace'):
    o=bpy.data.objects[n]; me=o.data; uv=me.uv_layers.active or me.uv_layers.new()
    xs=[v.co.x for v in me.vertices]; zs=[v.co.z for v in me.vertices]; fl=-1 if n=='BoltFace' else 1
    for l in me.loops:
        c=me.vertices[l.vertex_index].co; u=(c.x-min(xs))/(max(xs)-min(xs)); uv.data[l.index].uv=(u if fl>0 else 1-u,(c.z-min(zs))/(max(zs)-min(zs)))

