# From the fine soldier to the one in the game: a light skin on bones, with the fine one's relief, shade and worn edges in two pictures.
from base import *
import numpy as np, bmesh; from mathutils.bvhtree import BVHTree; from trooper import BONES
N = 3072
def light(o, k, soft_): # fewer triangles, same outline
    q = o.copy(); q.data = o.data.copy(); C().scene.collection.objects.link(q); t = tris([q]); sel(q)
    if t > k: d = q.modifiers.new('d','DECIMATE'); d.ratio = max(k/t,.001); mods(q)
    q.data.polygons.foreach_set('use_smooth',[True]*len(q.data.polygons)); bpy.ops.object.shade_smooth_by_angle(angle=math.radians(180 if soft_ else 62)); return q
def clean(o, name): # no broken points, every shell the right way out
    P = np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',P); bad = np.nonzero(~np.isfinite(P.reshape(-1,3)).all(1))[0]
    if len(bad): print('BROKEN',name,len(bad),flush=True); m = bmesh.new(); m.from_mesh(o.data); m.verts.ensure_lookup_table(); bmesh.ops.delete(m,geom=[m.verts[i] for i in bad],context='VERTS'); m.to_mesh(o.data); m.free()
    m = bmesh.new(); m.from_mesh(o.data); bmesh.ops.recalc_face_normals(m,faces=m.faces); f = m.faces; f.ensure_lookup_table()
    if name in ('lens','gband') and sum((q.calc_center_median()-Vector((0,-.02,1.67))).dot(q.normal) for q in f) < 0: bmesh.ops.reverse_faces(m,faces=m.faces)
    m.to_mesh(o.data); m.free(); o.data.update()
def unseen(o, reach=.035, rays=40): # triangles from which no look ever gets out
    m = bmesh.new(); m.from_mesh(o.data); t = BVHTree.FromBMesh(m); g = np.random.default_rng(1); D = g.normal(size=(rays,3)); D /= np.linalg.norm(D,axis=1,keepdims=True); D = [Vector(d) for d in D]; gone = []
    for f in m.faces:
        n = f.normal; free = False
        for v in [f.calc_center_median()]+[v.co*.9+f.calc_center_median()*.1 for v in f.verts]:
            p = v+n*.0006
            for d in D:
                q = d if d.dot(n) > 0 else -d
                if q.dot(n) > .08 and t.ray_cast(p,q,reach)[0] is None: free = True; break
            if free: break
        if not free: gone.append(f)
    k = len(m.faces); bmesh.ops.delete(m,geom=gone,context='FACES'); m.to_mesh(o.data); m.free(); print('UNSEEN',len(gone),'of',k,flush=True)
def joined(name, L):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; C().view_layer.objects.active = L[0]; bpy.ops.object.join(); o = C().object; o.name = o.data.name = name; return o
def shift(o, K, sg): # every part stands on its own while the light is caught, so none shades or hides its neighbour
    a = np.empty(len(o.data.vertices),'i4'); o.data.attributes['part'].data.foreach_get('value',a); P = np.empty(len(a)*3); o.data.vertices.foreach_get('co',P); P = P.reshape(-1,3); P[:,0] += sg*(a%10)*1.6; P[:,1] += sg*(a//10)*1.6; o.data.vertices.foreach_set('co',P.ravel()); o.data.update()
def run(PARTS, out):
    import time; t0 = time.time(); kit.PARK = False; [C().scene.collection.objects.link(o) for _, o, _, _ in PARTS if not o.users_collection]; H, L = [], []; SOFT = ('coat','sleeve','leg','collar','gaiter','face','seat','roll','fist','band','lens')
    ad = bpy.data.armatures.new('Trooper'); arm = bpy.data.objects.new('Trooper',ad); C().scene.collection.objects.link(arm); bpy.ops.object.select_all(action='DESELECT'); arm.select_set(True); C().view_layer.objects.active = arm; bpy.ops.object.mode_set(mode='EDIT')
    for n_, (h,t,p) in BONES.items(): e = ad.edit_bones.new(n_); e.head = h; e.tail = t
    for n_, (h,t,p) in BONES.items():
        if p: ad.edit_bones[n_].parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for i, (name, o, k, w) in enumerate(PARTS):
        clean(o,name); q = light(o,k,name.startswith(SOFT)); q.vertex_groups.clear(); gs = {}
        for v in q.data.vertices:
            for b, x in w(v.co).items():
                if x > .002:
                    if b not in gs: gs[b] = q.vertex_groups.new(name=b)
                    gs[b].add([v.index],x,'REPLACE')
        for z in (o,q): a = z.data.attributes.new('part','INT','POINT'); a.data.foreach_set('value',[i]*len(z.data.vertices))
        H.append(o); L.append(q)
    hi = joined('Hi',H); lo = joined('TrooperMesh',L); print('LIGHT',tris([lo]),'from',tris([hi]),round(time.time()-t0,1),flush=True); bpy.ops.wm.save_as_mainfile(filepath=out+'/stage.blend'); finish_(hi,lo,arm,out)
def finish_(hi, lo, arm, out):
    import time; t0 = time.time()
    tr = lo.modifiers.new('t','TRIANGULATE'); mods(lo); lo.data.validate(); unseen(lo); [lo.data.uv_layers.remove(l) for l in list(lo.data.uv_layers)]; l = lo.data.uv_layers.new(name='UV'); l.active = l.active_render = True; C().scene.tool_settings.use_uv_select_sync = False
    sel(lo); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.reveal(); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=math.radians(82),island_margin=.0,area_weight=.5,correct_aspect=True,scale_to_bounds=False); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(rotate=True,margin=.0010,margin_method='FRACTION',shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); u = np.empty(len(lo.data.loops)*2,'f4'); lo.data.uv_layers[0].data.foreach_get('uv',u); u = u.reshape(-1,3,2); ar = abs(np.cross(u[:,1]-u[:,0],u[:,2]-u[:,0])).sum()/2; print('UV range',u.min(),u.max(),'covers',round(float(ar),3),'layers',len(lo.data.uv_layers),round(time.time()-t0,1),flush=True); assert ar > .2
    s = C().scene; s.render.engine = 'CYCLES'; p = C().preferences.addons['cycles'].preferences; p.compute_device_type = 'OPTIX'; p.get_devices(); [setattr(d,'use',d.type != 'CPU') for d in p.devices]; s.cycles.device = 'GPU'; b = s.render.bake; b.use_selected_to_active = True; b.cage_extrusion = .010; b.max_ray_distance = .030; b.margin = 6; w = bpy.data.worlds.new('w'); s.world = w; w.light_settings.distance = .06
    def picture(kind, fill, samples, dist=None, self_=False):
        im = bpy.data.images.new(kind,N,N,float_buffer=True); im.colorspace_settings.name = 'Non-Color'; im.generated_color = fill
        for m in lo.data.materials:
            m.use_nodes = True; t = m.node_tree.nodes; n = t.get('bk') or t.new('ShaderNodeTexImage'); n.name = 'bk'; n.image = im; t.active = n; [setattr(z,'select',z == n) for z in t]
        s.cycles.samples = samples; b.use_selected_to_active = not self_; w.light_settings.distance = dist or .06; bpy.ops.object.select_all(action='DESELECT'); hi.select_set(not self_); hi.hide_render = self_; lo.select_set(True); C().view_layer.objects.active = lo; bpy.ops.object.bake(type=kind,normal_space='TANGENT',use_clear=True,margin=6); a = np.empty(N*N*4,'f4'); im.pixels.foreach_get(a); [setattr(m.node_tree.nodes['bk'],'image',None) for m in lo.data.materials]; bpy.data.images.remove(im); print(kind,round(time.time()-t0,1),flush=True); return a.reshape(N,N,4)[...,:3].astype('f2')
    ao2 = picture('AO',(1,1,1,1),48,.30,True)[...,0]; shift(hi,0,1); shift(lo,0,1); nm = picture('NORMAL',(.5,.5,1,1),4); ao = picture('AO',(1,1,1,1),48,.05)[...,0]
    em = bpy.data.materials.new('edge'); em.use_nodes = True; t = em.node_tree; [t.nodes.remove(n) for n in list(t.nodes)]; g_ = t.nodes.new('ShaderNodeNewGeometry'); e = t.nodes.new('ShaderNodeEmission'); u = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(g_.outputs['Pointiness'],e.inputs[0]); t.links.new(e.outputs[0],u.inputs[0]); keep = list(hi.data.materials)
    for i in range(len(hi.data.materials)): hi.data.materials[i] = em
    ed = picture('EMIT',(.5,.5,.5,1),1)[...,0]; shift(lo,0,-1); np.savez(out+'/maps.npz',nm=nm[...,:3].astype('f2'),ao=ao.astype('f2'),ao2=ao2.astype('f2'),ed=ed.astype('f2')); bpy.data.objects.remove(hi)
    far = lo.copy(); far.data = lo.data.copy(); far.name = far.data.name = 'TrooperFar'; C().scene.collection.objects.link(far); d = far.modifiers.new('d','DECIMATE'); d.ratio = 4200/tris([lo]); mods(far)
    for q in (lo,far): q.data.attributes.remove(q.data.attributes['part']); q.parent = arm; m = q.modifiers.new('a','ARMATURE'); m.object = arm; print('TRIS',q.name,tris([q]))
    for m in lo.data.materials:
        for n in [n for n in m.node_tree.nodes if n.name == 'bk']: m.node_tree.nodes.remove(n)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in (arm,lo,far)]; file = ROOT+'/public/ffa/trooper.glb'; bpy.ops.export_scene.gltf(filepath=file,export_format='GLB',use_selection=True,export_apply=False,export_yup=True,export_animations=False,export_skins=True,export_texcoords=True,export_vertex_color='NONE',export_materials='EXPORT',export_image_format='NONE'); print('MADE trooper',os.path.getsize(file)//1024,'KB',round(time.time()-t0,1),'s')
