"""Shrink the slim film for the <=95 MB packed deliverable without changing what renders:
- shape keys that are never animated and sit at 0 are removed (each 57k-vertex body copy carried 22 keys)
- the hidden extras-source rig (used only to bake the extras snapshots) is deleted
- far trees decimated to 40 %
- every non-alpha image >= 256x256 still in PNG becomes JPEG q88; book/magazine covers capped at 512 px
blender -b slim.blend --python deliver_slim.py -- OUT.blend TMPDIR"""
import bpy, sys, os
from hlib import iter_fcurves
a = sys.argv[sys.argv.index('--') + 1:]; OUT, TMP = a[0], a[1]; os.makedirs(TMP, exist_ok=True)
# ---- shape keys
nk = 0
for k in bpy.data.shape_keys:
    animated = set()
    if k.animation_data and k.animation_data.action:
        for fc in iter_fcurves(k.animation_data.action):
            if fc.data_path.startswith('key_blocks['): animated.add(fc.data_path.split('"')[1])
    drv = set()
    if k.animation_data:
        for d in k.animation_data.drivers:
            if d.data_path.startswith('key_blocks['): drv.add(d.data_path.split('"')[1])
    owner = k.user
    obs = [o for o in bpy.data.objects if o.data is owner]
    for kb in list(k.key_blocks)[1:]:
        if kb.name in animated or kb.name in drv or abs(kb.value) > 1e-6: continue
        for o in obs:
            if o.data.shape_keys and kb.name in o.data.shape_keys.key_blocks:
                o.shape_key_remove(o.data.shape_keys.key_blocks[kb.name]); nk += 1; break
print('SHAPEKEYS removed', nk)
# ---- extras source rig (hidden; snapshots already baked)
src = bpy.data.collections.get('Sup')
nsrc = 0
if src:
    for o in list(src.all_objects): bpy.data.objects.remove(o, do_unlink=True); nsrc += 1
    bpy.data.collections.remove(src)
print('SUPSRC removed', nsrc)
# ---- trees
for me in [m for m in bpy.data.meshes if m.name.startswith('tree_small_02') and len(m.vertices) > 200000]:
    tmp = bpy.data.objects.new('dec_tmp', me); bpy.context.scene.collection.objects.link(tmp)
    d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.4
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    import bmesh; bm = bmesh.new(); bm.from_mesh(new); n0 = len(me.vertices); me.clear_geometry(); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(new)
    bpy.data.objects.remove(tmp); print('TREE', me.name, n0, '->', len(me.vertices))
# ---- images (never touch one whose Alpha output is used anywhere)
ALPHA = set()
def _scan(nt):
    for n in nt.nodes:
        if n.type == 'TEX_IMAGE' and n.image and n.outputs['Alpha'].is_linked: ALPHA.add(n.image.name)
        if n.type == 'GROUP' and n.node_tree: _scan(n.node_tree)
for m in bpy.data.materials:
    if m.node_tree: _scan(m.node_tree)
for g in bpy.data.node_groups: _scan(g)
nj = 0
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0 or im.size[0] * im.size[1] < 256 * 256 or im.name in ALPHA: continue
    nm = (os.path.basename(im.filepath) or im.name).lower()
    if nm.endswith(('.hdr', '.exr')) or im.file_format == 'JPEG' and not any(k in nm for k in ('cover',)): continue
    if any(k in nm for k in ('alpha', 'leaf', 'leaves', 'grass', 'logo', 'hud', 'cap_', 'c_', 'icon', 'holo', 'branch')): continue
    if im.alpha_mode != 'NONE' and im.depth in (32, 64, 128) and nm.endswith('.png') and 'ui' in nm: continue
    if any(k in nm for k in ('cover', 'magazine', 'catalogue')) and max(im.size) > 512:
        w, h = im.size; s = 512 / max(w, h); im.scale(max(1, int(w * s)), max(1, int(h * s)))
    p = os.path.join(TMP, f'd{nj:04d}.jpg'); cs = im.colorspace_settings.name
    im.file_format = 'JPEG'; im.save(filepath=p, quality=88)
    new = bpy.data.images.load(p); new.colorspace_settings.name = cs; new.alpha_mode = 'NONE'; im.user_remap(new); new.name = im.name + '_d'; nj += 1
print('IMAGES jpeg', nj)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('DELIVER_SLIM', OUT)
