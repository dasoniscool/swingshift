# Are all magazines whole? blender -b --factory-startup -P tools/arms/magcheck.py : how much of the full height each one fills with steps no taller than 3 cm
import bpy, sys, os
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); bad = 0
for n in ('tarn','kesh','varg','moth','trill','hornet','skarn','cairn','heron','stoat','magpie','anvil'):
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{R}/public/ffa/{n}.glb')
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.endswith(('Mag','MagBig','MagQuick')):
            me = o.data; E_ = [sorted((me.vertices[a].co.z, me.vertices[b].co.z)) for a, b in (e.vertices for e in me.edges)]; z0 = min(v.co.z for v in me.vertices); z1 = max(v.co.z for v in me.vertices); E_.sort(); top = z0; gap = 0
            for a, b in E_: gap = max(gap, a-top); top = max(top, b)
            if gap > .004: bad += 1; print('BROKEN', o.name, round(gap,3))
print('MAGS', 'ALL WHOLE' if not bad else f'{bad} broken')
