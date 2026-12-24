"""blender -b film.blend --python package.py -- OUT.blend : pack every external file (images, VO), purge orphans, set the render
output, save compressed. Then verify with factory startup (separate run)."""
import bpy, sys, os
OUT = sys.argv[sys.argv.index('--') + 1]
sc = bpy.context.scene
# drop the IK/pole helper empties from the viewport only (they drive the arms; keep them)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.file.pack_all()
# size budget (< 95 MB): halve heavy textures; EXR normal maps -> 8-bit PNG; the HDRI -> 1k
import tempfile
TMP = tempfile.mkdtemp()
for im in list(bpy.data.images):
    if not im.packed_file or im.size[0] == 0: continue
    big = im.packed_file.size > 2.4e6
    hdr = im.name.lower().endswith('.hdr')
    if not big: continue
    w, h = im.size
    im.scale(max(256, w // 2), max(128, h // 2))
    fmt = 'HDR' if hdr else 'PNG'
    p = os.path.join(TMP, bpy.path.clean_name(im.name) + ('.hdr' if fmt == 'HDR' else '.png'))
    im.filepath_raw = p; im.file_format = fmt
    if fmt == 'PNG': 
        try: im.save(filepath=p, quality=90)
        except TypeError: im.save()
    else: im.save()
    im.unpack(method='REMOVE') if im.packed_file else None
    im.filepath = p; im.reload(); im.pack()
    print('SHRUNK', im.name, w, h, '->', im.size[0], im.size[1], round(im.packed_file.size / 1e6, 2), 'MB')
for s in bpy.data.sounds:
    if not s.packed_file: s.pack()
sc.render.filepath = '//render/WTF021_####'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'
sc.frame_start, sc.frame_end = 1, 2070
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps = 60
missing = [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file]
print('UNPACKED IMAGES', missing)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=True)
print('PACKED', OUT, os.path.getsize(OUT) / 1e6, 'MB')
