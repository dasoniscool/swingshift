from kit import *
def run(out):
    S=C().scene; w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.42,.48,.56,1); w.node_tree.nodes['Background'].inputs[1].default_value=.7
    for loc,e,sz in (((-1.5,-1,2.5),60,1.),((2,1.5,1.5),40,.8),((0,2.5,.6),25,1.5)):
        l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=sz; o=bpy.data.objects.new('l',l); o.location=loc; o.rotation_euler=(-Vector(loc)).to_track_quat('-Z','Y').to_euler(); S.collection.objects.link(o)
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); S.collection.objects.link(co); S.camera=co; S.render.engine='BLENDER_EEVEE'; S.eevee.taa_render_samples=16; S.render.resolution_x=1100; S.render.resolution_y=620; cam.clip_start=.01
    roots=[o for o in bpy.data.objects if o.parent is None and o.type in('MESH','EMPTY','ARMATURE')]
    def only(*names):
        for r in roots:
            on=r.name in names
            for o in [r]+list(r.children_recursive): o.hide_render=not on
    def shot(name,loc,tgt,lens,*names): only(*names); co.location=loc; co.rotation_euler=(Vector(tgt)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); cam.lens=lens; S.render.filepath=out+'/'+name+'.png'; bpy.ops.render.render(write_still=True)
    for i,n in enumerate(['DPelvis','DChest','DHead','DEyes']): bpy.data.objects[n].location=(0,0,[.95,1.05,1.43,1.43][i])
    for n,p in (('DUarm',(.2,0,1.365)),('DFarm',(.2,0,1.085)),('DThigh',(.095,0,.88)),('DShin',(.095,0,.46))):
        bpy.data.objects[n].location=p; o=bpy.data.objects[n].copy(); o.name=n+'2'; o.location=(-p[0],p[1],p[2]); S.collection.objects.link(o); roots.append(o)
    for i,n in enumerate(['GNeck','GLimb','GGib1','GGib2','GGib3','GBone','GRib']): bpy.data.objects[n].location=((i-3)*.17,0,0)
    if '--gore' in sys.argv:
        shot('gore',(0,-.95,.55),(0,0,.0),38,'GNeck','GLimb','GGib1','GGib2','GGib3','GBone','GRib'); shot('sword_R',(1.05,-.10,.42),(0,.38,.0),40,'Sword'); shot('sword_grip',(.26,-.20,.18),(0,.06,0),45,'Sword'); return
    shot('hand_back',(-.18,-.16,.42),(.0,.03,0),50,'ArmL'); shot('hand_palm',(.22,.10,-.36),(.01,.05,0),50,'ArmL')
    a=bpy.data.objects['ArmL']; sel(a); bpy.ops.object.mode_set(mode='POSE')
    for b in a.pose.bones:
        if b.name[0] in 'FT' and b.name!='Fore': b.rotation_mode='XYZ'; ax=b.bone.matrix_local.to_3x3().inverted()@Vector((1,0,0)); b.rotation_mode='QUATERNION'; from mathutils import Quaternion; b.rotation_quaternion=Quaternion(ax,-(.75 if b.name[0]=='F' else .25))
    bpy.ops.object.mode_set(mode='OBJECT'); shot('hand_curl',(-.30,.05,.26),(.0,.05,-.01),50,'ArmL')
    shot('pistol_L',(-.36,-.06,.12),(0,.055,-.015),50,'Pistol'); shot('pistol_R',(.30,-.22,.16),(0,.05,-.01),50,'Pistol')
    shot('ak_L',(-.95,.02,.24),(0,.105,.0),45,'AK'); shot('ak_R',(.80,.40,.30),(0,.12,.005),45,'AK'); shot('ak_close',(.34,-.16,.24),(0,.07,.03),40,'AK')
    shot('launcher_L',(-.80,.16,.42),(0,.05,.05),42,'Launcher'); shot('launcher_R',(.66,.62,.40),(0,.07,.05),42,'Launcher'); shot('rocket',(-.22,.10,.12),(0,0,0),50,'Rocket')
    shot('grapple_L',(-.62,-.12,.26),(0,.18,.03),45,'Gun'); shot('grapple_F',(-.34,.86,.26),(0,.26,.05),45,'Gun')
    shot('dummy',(-1.5,3.4,1.5),(0,0,.95),42,'DPelvis','DChest','DHead','DEyes','DUarm','DFarm','DThigh','DShin','DUarm2','DFarm2','DThigh2','DShin2')
