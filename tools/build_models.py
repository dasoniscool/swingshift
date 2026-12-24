# Builds every SWINGSHIFT model from scratch:  npm run models   (add `-- --sheet <dir>` for preview renders)
import bpy, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT+'/tools/models'); sys.dont_write_bytecode = True
bpy.ops.wm.read_factory_settings(use_empty=True)
from kit import *
materials(); import robot, bothand, weapons, gore, guts, bat, kunai, axe, hammer, scythe, wheelset, buster, katana, fair, twin
bothand.big(); weapons.build(); robot.build(); gore.build(); guts.build(); bat.build(); kunai.build(); axe.build(); hammer.build(); scythe.build(); buster.build(); katana.build(); wheelset.build(); fair.build(); twin.build(); import props
os.makedirs(ROOT+'/public', exist_ok=True)
bpy.ops.export_scene.gltf(filepath=ROOT+'/public/models.glb', export_format='GLB', export_apply=True, export_yup=True, export_animations=False, export_skins=True, export_texcoords=True, export_attributes=True)
bpy.ops.wm.save_as_mainfile(filepath=ROOT+'/tools/models.blend')
print('TRIS', sum(len(p.vertices)-2 for o in bpy.data.objects if o.type=='MESH' for p in o.data.polygons))
if '--sheet' in sys.argv: import sheet; sheet.run(sys.argv[-1])
