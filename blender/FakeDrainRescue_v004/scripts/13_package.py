"""FakeDrainRescue v004, step 13: package for the farm.
Output path, VO strip name, everything packed, orphans purged, compressed save.
blender -b in.blend --python 13_package.py -- out.blend
"""
import bpy, sys
out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
sc.render.filepath = "//render/FakeDrainRescue_v004_"
sc.render.image_settings.file_format = "PNG"
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
sc.frame_start, sc.frame_end = 1, 1752
sc.render.use_stamp = False
for s in bpy.data.sounds:
    s.name = "FakeDrainRescue_v004_VO"
    s.filepath = "//FakeDrainRescue_v004_VO.mp3"
    if not s.packed_file: s.pack()
for im in bpy.data.images:
    if im.source in ("FILE", "TILED") and not im.packed_file and im.has_data:
        im.pack()
bpy.ops.outliner.orphans_purge(do_recursive=True)
print("PACKAGE", out)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
