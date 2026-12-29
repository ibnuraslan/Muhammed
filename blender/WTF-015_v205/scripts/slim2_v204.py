"""v204 size pass 2 (< 95 MB plain git): dedupe identical packed images, SECOND decimated (medium shots only) + 1K maps,
shoes/trousers lightly decimated, the MRI scanner's heaviest meshes decimated. Characters' faces, hair and shirts untouched."""
import bpy, hashlib
def dec(o, r):
    if o.data.shape_keys:
        for kb in reversed(list(o.data.shape_keys.key_blocks)): o.shape_key_remove(kb)
    m = o.modifiers.new('Dec', 'DECIMATE'); m.ratio = r
    o.modifiers.move(o.modifiers.find('Dec'), 0)
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.modifier_apply(modifier='Dec')
# 1 dedupe images
h = {}
for im in list(bpy.data.images):
    if im.packed_file:
        k = hashlib.md5(im.packed_file.data).hexdigest()
        if k in h: im.user_remap(h[k])
        else: h[k] = im
# 2 SECOND
for n in ('Second_Body', 'Second_Shirt', 'Second_Hair', 'Second_Trousers', 'Second_Footwear'):
    o = bpy.data.objects.get(n)
    if o and len(o.data.vertices) > 20000: dec(o, 0.35)
for n in ('Second_color.png', 'Second_normal.png', 'Second_rm.png'):
    im = bpy.data.images.get(n)
    if im and im.size[0] > 1024: im.scale(1024, 1024); im.pack()
# 3 shoes + trousers (no shape keys on these)
for n, r in (('Woman_Footwear', 0.5), ('Main_Footwear', 0.5), ('Older_Footwear', 0.5),
             ('Woman_Trousers', 0.65), ('Main_Trousers', 0.65), ('Older_Trousers', 0.65)):
    o = bpy.data.objects.get(n)
    if o and not o.data.shape_keys and len(o.data.vertices) > 15000: dec(o, r)
# 4 MRI scanner heavy parts
for o in bpy.data.objects:
    if o.type == 'MESH' and o.data.name.startswith(('Material2.0', 'Material3.0')) and len(o.data.vertices) > 9000 and o.data.users == 1:
        dec(o, 0.5)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_mainfile(compress=True)
print('SLIM2 DONE')
