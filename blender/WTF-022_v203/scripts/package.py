"""Pack everything and save the delivery file: blender -b film.blend --python package.py -- OUT.blend"""
import bpy, sys
out = sys.argv[sys.argv.index('--') + 1]
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
import os, tempfile
# de-duplicate identical asset images (.001 copies) and recompress the asset PBR maps to JPEG (character + logo untouched)
for im in list(bpy.data.images):
    base = im.name.rsplit('.', 1)[0] if im.name[-4:-3] == '.' and im.name[-3:].isdigit() else None
    if base and base in bpy.data.images: im.user_remap(bpy.data.images[base]); bpy.data.images.remove(im)
td = tempfile.mkdtemp()
for im in list(bpy.data.images):
    if not im.packed_file or im.name.startswith(('Main', 'DaKras')) or 'logo' in im.name.lower() or im.size[0] == 0: continue
    if any(k in im.name for k in ('_diff', '_nor', '_rough', '_arm', '_metal', '_ao', '_disp')):
        fp = os.path.join(td, f'{abs(hash(im.name))}.jpg')
        sc_ = bpy.context.scene; ims = sc_.render.image_settings
        ims.file_format = 'JPEG'; ims.quality = 88; ims.color_mode = 'RGB'
        cs = im.colorspace_settings.name
        if cs != 'sRGB': ims.color_management = 'OVERRIDE'; ims.view_settings.view_transform = 'Standard'
        im.save_render(fp, scene=sc_)
        ims.color_management = 'FOLLOW_SCENE'
        new = bpy.data.images.load(fp); new.colorspace_settings.name = cs; new.pack(); im.user_remap(new); nm = im.name; bpy.data.images.remove(im); new.name = nm
miss = [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file]
print('UNPACKED_IMAGES', miss, 'FONTS', [(f.name, bool(f.packed_file)) for f in bpy.data.fonts], 'SOUNDS', [(s.name, bool(s.packed_file)) for s in bpy.data.sounds])
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print('PACKED', out)
