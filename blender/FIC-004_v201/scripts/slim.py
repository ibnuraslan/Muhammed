"""Slim pass (memory + package size): every image > LIMIT px is scaled to LIMIT and re-saved 8-bit (JPEG for colour/no alpha,
PNG for alpha or non-colour data); UI atlases keep more resolution; meshes > MAXF faces are decimated (trees, scans, chairs).
blender -b film.blend --python slim.py -- TEXDIR LIMIT [MAXF] [OUT.blend]"""
import bpy, bmesh, os, sys
A = sys.argv[sys.argv.index('--') + 1:]
TEX, LIM = A[0], int(A[1]); MAXF = int(A[2]) if len(A) > 2 else 120000; OUT = A[3] if len(A) > 3 else None
os.makedirs(TEX, exist_ok=True)
n_im = 0
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.size[0] == 0: continue
    name = os.path.splitext(os.path.basename(im.filepath or im.name))[0].replace('.', '_')
    w, h = im.size
    ui = name.startswith(('ad_', 'card_', 'meter_', 'console_', 'label_', 'kiosk_', 'serving', 'price_', 'ticket', 'invoice', 'contract_', 'transfer_', 'wristband', 'band_mia', 'drawing_dad', 'phone_market', 'plate', 'walk', 'dcard_', 'erased', 'display_', 'forged', 'shopsign', 'lethe_sign', 'suite_sign', 'crosswalk', 'victor', 'replay', 'bedside', 'canister_label', 'DaKras'))
    lim = max(LIM, 2048) if name.startswith(('Main_', 'Second_')) else LIM
    if ui: lim = 1e9
    is_float = im.is_float or (im.filepath or '').lower().endswith(('.exr', '.hdr'))
    if (im.filepath or '').lower().endswith('.hdr'): continue
    if max(w, h) <= lim and not is_float: continue
    s = min(1.0, lim / max(w, h)); nw, nh = max(4, int(w * s)), max(4, int(h * s))
    cs = im.colorspace_settings.name; alpha = im.alpha_mode != 'NONE' and any(k in name.lower() for k in ('alpha', 'leaf', 'leaves', 'logo', 'opacity', 'mask'))
    try:
        if (nw, nh) != (w, h): im.scale(nw, nh)
        noncol = cs in ('Non-Color', 'Linear Rec.709') or is_float
        ext = 'png' if (alpha or noncol) else 'jpg'
        p = os.path.join(TEX, f'{name}_{n_im}.{ext}')
        im.filepath_raw = p; im.file_format = 'PNG' if ext == 'png' else 'JPEG'
        if ext == 'png':
            sc = bpy.context.scene; s_ = sc.render.image_settings
            im.save(filepath=p) if not is_float else im.save_render(filepath=p)
        else:
            im.save(filepath=p, quality=88)
        new = bpy.data.images.load(p); new.colorspace_settings.name = cs if cs != 'Linear Rec.709' else 'Non-Color'
        if not alpha: new.alpha_mode = 'NONE'
        im.user_remap(new); n_im += 1
    except Exception as e:
        print('IMG FAIL', im.name, e)
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im)
# heavy meshes: decimate shared mesh data once
sc = bpy.context.scene; done = set(); n_me = 0
for me in [m for m in bpy.data.meshes if len(m.polygons) > MAXF]:
    if any(o.modifiers for o in bpy.data.objects if o.data == me and o.type == 'MESH' and any(md.type == 'ARMATURE' for md in o.modifiers)): continue
    tmp = bpy.data.objects.new('dec_tmp', me); sc.collection.objects.link(tmp)
    d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = max(0.04, MAXF * 0.6 / len(me.polygons))
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    n0 = len(me.polygons); bm = bmesh.new(); bm.from_mesh(new); me.clear_geometry(); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(new)
    bpy.data.objects.remove(tmp); n_me += 1; print('decimated', me.name, n0, '->', len(me.polygons))
print('SLIM images', n_im, 'meshes', n_me)
if OUT: bpy.ops.wm.save_as_mainfile(filepath=OUT)
else: bpy.ops.wm.save_mainfile()
