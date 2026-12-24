"""Shrink packed textures for the <95 MB package: Woman 4K maps -> 2K JPEG, set-prop maps -> JPEG (rough/normal/disp 512,
colour 1024); leaf cut-outs stay PNG (alpha) at 512. Saved with Image.save (keeps alpha, lessons §3), re-packed.
blender -b IN.blend --python shrink.py -- TMPDIR OUT.blend"""
import bpy, sys, os
A = sys.argv[sys.argv.index('--') + 1:]; TMP, OUT = os.path.abspath(A[0]), os.path.abspath(A[1]); os.makedirs(TMP, exist_ok=True)
skip = ('RulerMarks', 'Render Result', 'Viewer Node')
for i, im in enumerate(list(bpy.data.images)):
    if im.name in skip or not im.packed_file or im.source != 'FILE' or im.size[0] == 0: continue
    n = im.name.lower(); w, h = im.size
    if im.file_format == 'HDR' or n.startswith(('scan_', 'compare_', 'xr_', 'lap_')): continue
    big = n.startswith('woman_')
    tgt = 2048 if big else (1024 if ('diff' in n or 'color' in n) else 512)
    if 'leaves' in n:
        fmt, ext, tgt = 'PNG', 'png', 512
    else:
        fmt, ext = 'JPEG', 'jpg'
    if max(w, h) <= tgt and im.file_format == fmt: continue
    cs = im.colorspace_settings.name
    if max(w, h) > tgt: im.scale(max(1, w * tgt // max(w, h)), max(1, h * tgt // max(w, h)))
    p = os.path.join(TMP, f'{i:03d}.{ext}')
    sc = bpy.context.scene; sc.render.image_settings.quality = 88
    im.file_format = fmt; im.filepath_raw = p; im.save(filepath=p, quality=88) if fmt == 'JPEG' else im.save(filepath=p)
    new = bpy.data.images.load(p); new.colorspace_settings.name = cs; new.alpha_mode = im.alpha_mode; new.pack()
    print('SHR', im.name, tuple(new.size), round(new.packed_file.size / 1e6, 2))
    im.user_remap(new); nm = im.name; bpy.data.images.remove(im); new.name = nm
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SHRUNK', OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')
