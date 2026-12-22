"""04: purge, pack and save the RenderStreet package. blender -b anim.blend --python 04_pack.py -- out.blend"""
import bpy, sys
out = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im)
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
sc.render.filepath = '//render/EarringBuried_'
sc.render.image_settings.file_format = 'PNG'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps = 60; sc.frame_step = 1
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print('PACKED', out, [ (i.name, i.size[:]) for i in bpy.data.images])
