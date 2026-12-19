import bpy, sys, math
from mathutils import Vector
sys.path.insert(0,'/home/user/Muhammed/blender/look'); import look_scene as LS
fbx, outdir = sys.argv[-2], sys.argv[-1]
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
bpy.ops.import_scene.fbx(filepath=fbx)
root = bpy.data.objects['ParentNode']; root.rotation_euler.z = math.radians(90)   # placement only: model faces +X
bpy.context.view_layer.update()
H = bpy.data.objects['Armature'].dimensions.z
LS.render_settings((540,960), 64, True); LS.world_soft()
T = Vector((0,0,H*0.5))
LS.light_rig(Vector((0,0,H*0.8)), dist=2.4, scale=1.8)
LS.compositor(True,(540,960))
s=bpy.context.scene; s.render.image_settings.file_format='PNG'
for name, az in (('front',0),('three_quarter',35),('side',90)):
    a=math.radians(az); d=H*2.75
    LS.camera(T+Vector((math.cos(a)*d, math.sin(a)*d, H*0.05)), T, 75)
    s.render.filepath=f'{outdir}/dakras_main_asis_{name}_540x960.png'
    bpy.ops.render.render(write_still=True); print('WROTE', s.render.filepath)
