"""Package size pass: identical packed images -> one datablock; identical imported prop meshes (palms, umbrellas, same GLB imported
several times) -> shared mesh data. Characters (armature-deformed) are left alone. blender -b in.blend --python dedupe.py -- OUT.blend"""
import bpy, sys, hashlib, os
OUT = sys.argv[sys.argv.index('--') + 1]
seen = {}; n_im = 0
for im in list(bpy.data.images):
    pf = im.packed_file
    if not pf: continue
    h = hashlib.md5(pf.data).hexdigest() + str(tuple(im.size)) + im.colorspace_settings.name
    if h in seen and seen[h] != im:
        im.user_remap(seen[h]); n_im += 1
    else: seen[h] = im
mseen = {}; n_me = 0
for o in bpy.data.objects:
    if o.type != 'MESH' or any(m.type == 'ARMATURE' for m in o.modifiers) or o.data.shape_keys: continue
    me = o.data; v = me.vertices
    if len(v) < 200: continue
    key = (len(v), len(me.polygons), tuple(round(c, 5) for i in (0, len(v) // 2, len(v) - 1) for c in v[i].co),
           tuple((m.name.split('.')[0] if m else '') for m in me.materials))
    if key in mseen and mseen[key] != me:
        o.data = mseen[key]; n_me += 1
    else: mseen[key] = me
# cast copies: rig-deformed meshes WITHOUT shape keys (hair, trousers, footwear) can share one mesh: the armature modifier is per object
n_ch = 0
for base in ('Woman_Hair', 'Woman_Trousers', 'Woman_Footwear', 'Main_Hair', 'Main_Trousers', 'Main_Footwear'):
    obs = [o for o in bpy.data.objects if o.type == 'MESH' and o.data.name.split('.')[0] == base and not o.data.shape_keys]
    for o in obs[1:]:
        if len(o.data.vertices) == len(obs[0].data.vertices): o.data = obs[0].data; n_ch += 1
print('shared cast meshes', n_ch)
# the brother (tiny in every frame): decimate the 113k-vertex scan to 40 %
kid = bpy.data.objects.get('Brother')
if kid and len(kid.data.vertices) > 60000:
    me = kid.data; d = kid.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.4
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(kid.evaluated_get(dg)); kid.modifiers.remove(d)
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.data == me: o.data = new
    print('brother decimated', len(me.vertices), '->', len(new.vertices))
# materials that became identical copies are harmless; purge orphans
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('DEDUPE images', n_im, 'meshes', n_me, '->', OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')
