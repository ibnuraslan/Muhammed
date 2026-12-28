"""Package shrink (git limit): every tree instance shares one mesh (object scale compensates), prop textures > LIM px are
downscaled (characters 'Main_'/'Second_', UI/panel images and HDRIs keep their size), repack, save.
blender -b packed.blend --python shrink.py -- OUT.blend TEXDIR [LIM=512]"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]; OUT, TEX = a[0], a[1]; LIM = int(a[2]) if len(a) > 2 else 512
os.makedirs(TEX, exist_ok=True)
trees = [m for m in bpy.data.meshes if m.name.startswith('tree_small_02')]
if trees:
    keep = max(trees, key=lambda m: m.users); kd = keep.vertices[0].co if keep.vertices else None
    def h(me): return max(v.co.z for v in me.vertices) - min(v.co.z for v in me.vertices)
    hk = h(keep)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data in trees and o.data != keep:
            s = h(o.data) / hk; o.data = keep; o.scale = (o.scale[0] * s, o.scale[1] * s, o.scale[2] * s)
    for m in trees:
        if m != keep and m.users == 0: bpy.data.meshes.remove(m)
UI = ('ad_', 'card_', 'meter_', 'console_', 'label_', 'kiosk_', 'serving', 'price_', 'ticket', 'invoice', 'contract_', 'transfer_', 'wristband',
      'band_mia', 'drawing_dad', 'phone_market', 'plate', 'walk', 'dcard_', 'erased', 'display_', 'forged', 'shopsign', 'lethe_sign', 'suite_sign',
      'crosswalk', 'victor', 'replay', 'bedside', 'canister_label', 'DaKras', 'Main_', 'Second_')
n = 0
for im in list(bpy.data.images):
    if im.source != 'FILE' or not im.size[0]: continue
    nm = os.path.basename(im.filepath or im.name)
    if nm.startswith(UI) or im.name.startswith(UI) or nm.lower().endswith(('.hdr', '.exr')): continue
    w, hh = im.size
    if max(w, hh) <= LIM: continue
    s = LIM / max(w, hh); im.scale(max(4, int(w * s)), max(4, int(hh * s)))
    p = os.path.join(TEX, f'sh_{n}.png' if im.alpha_mode != 'NONE' and nm.lower().endswith('.png') else f'sh_{n}.jpg')
    cs = im.colorspace_settings.name; im.file_format = 'PNG' if p.endswith('.png') else 'JPEG'
    im.save(filepath=p, quality=88) if p.endswith('.jpg') else im.save(filepath=p)
    new = bpy.data.images.load(p); new.colorspace_settings.name = cs; new.alpha_mode = im.alpha_mode if p.endswith('.png') else 'NONE'
    im.user_remap(new); n += 1
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('SHRUNK', n, 'images', round(os.path.getsize(OUT) / 1e6, 1), 'MB')
