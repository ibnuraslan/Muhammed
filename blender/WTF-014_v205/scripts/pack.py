import bpy
sc = bpy.context.scene
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
bpy.ops.file.pack_all()
bpy.ops.outliner.orphans_purge(do_recursive=True) if False else None
import sys
out = sys.argv[sys.argv.index('--') + 1]
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=False)
print('PACKED', out)
