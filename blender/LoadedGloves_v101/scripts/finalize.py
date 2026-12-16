"""Rename the rig slots to the client cast (adam -> cole, benny -> frank) and set the output path.
blender -b retimed.blend --python finalize.py -- out.blend"""
import bpy, sys
out = sys.argv[sys.argv.index('--') + 1]
for coll in (bpy.data.objects, bpy.data.armatures, bpy.data.meshes, bpy.data.materials):
    for d in coll:
        d.name = d.name.replace('adam', 'cole').replace('benny', 'frank')
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.type == 'LIGHT': o.visible_camera = False   # area lights never show as white discs
sc.render.filepath = '//render/LoadedGloves_v101_'
sc.render.image_settings.file_format = 'PNG'
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print('FINAL', out, sc.frame_start, sc.frame_end)
