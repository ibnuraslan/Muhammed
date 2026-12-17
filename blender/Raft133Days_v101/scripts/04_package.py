# Pack textures, set the render output, save the delivery .blend.
# blender -b anim.blend --python 04_package.py -- out.blend
import bpy, sys
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
sc.render.filepath = "//render/Raft133Days_v101_"
sc.render.image_settings.file_format = 'PNG'
# frame range kept from the (retimed) scene
sc.frame_set(1)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("PACKED", OUT)
