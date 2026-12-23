# Draws the poses written by batfilm.mjs: blender -b --factory-startup -P tools/batfilm.py -- <folder> [only frames containing this text]
import bpy, json, sys, math; from mathutils import Vector
a=sys.argv[sys.argv.index('--')+1:]; D=a[0]; only=a[1:]; F=json.load(open(D+'/film.json')); bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sh=sc.display.shading; sh.light='STUDIO'; sh.color_type='VERTEX'; sh.show_shadows=False; sh.show_cavity=True; sh.background_type='VIEWPORT'; sh.background_color=(.30,.42,.55); sc.render.film_transparent=False; sc.view_settings.view_transform='Standard'; sc.display.render_aa='8'
import os; k=int(os.environ.get('SIZE','640')); sc.render.resolution_x=k; sc.render.resolution_y=k*9//16; c=bpy.data.objects.new('c',bpy.data.cameras.new('c')); sc.collection.objects.link(c); sc.camera=c; c.data.clip_start=.01; g=lambda x: x**(1/2.2)
for n,f in enumerate(F):
    if only and not any(o in f['n'] for o in only): continue
    O=[]
    for m in f['m']:
        p=m['p']; me=bpy.data.meshes.new('m'); vs=[(p[i],-p[i+2],p[i+1]) for i in range(0,len(p),3)]; me.from_pydata(vs,[],[tuple(m['f'][i:i+3]) for i in range(0,len(m['f'])-2,3)]); at=me.color_attributes.new('c','FLOAT_COLOR','POINT'); C=m.get('c'); k=m['col']
        for i,d in enumerate(at.data): d.color=(C[i*3],C[i*3+1],C[i*3+2],1) if C else (*k,1)
        o=bpy.data.objects.new('m',me); sc.collection.objects.link(o); O.append(o)
        for q in me.polygons: q.use_smooth=True
    if f['eye']: c.location=(0,0,0); c.rotation_euler=(math.pi/2,0,0); c.data.sensor_fit='VERTICAL'; c.data.angle_y=math.radians(58)
    else: c.location=(1.9,3.1,1.7); c.rotation_euler=(Vector((0,.2,1.05))-c.location).to_track_quat('-Z','Y').to_euler(); c.data.sensor_fit='VERTICAL'; c.data.angle_y=math.radians(38)
    sc.render.filepath=f'{D}/f{n:02d}.png'; bpy.ops.render.render(write_still=True)
    for o in O: d=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(d)
