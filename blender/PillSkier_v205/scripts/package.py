# (from C27 FortyFruitTree_v201, adapted for C30)
"""Package for RenderStreet: final render settings, recompress big non-alpha textures to JPEG (alpha maps stay PNG, saved
with Image.save so alpha survives), decimate the bark-debris scatter meshes, pack everything, compressed save.
blender -b film.blend --python package.py -- OUT.blend VO.mp3 TMPDIR"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
OUT, VO, TMP = a[0], a[1], a[2]
os.makedirs(TMP, exist_ok=True)
sc = bpy.context.scene; r = sc.render
# ---- final settings (SETTINGS.md mirrors these)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = 2820
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.use_persistent_data = True; r.use_compositing = True; r.compositor_device = 'CPU'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/PillSkier_'
r.use_stamp = False
# compositor sizes are in pixels: the film was tuned at 1080 wide
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 5
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (3, 3)
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (4, 4)
# ---- VO in the sequencer (sound only, for sync reference; muted image strips none)
if not sc.sequence_editor: sc.sequence_editor_create()
try:
    se = sc.sequence_editor
    se.strips.new_sound('VO', VO, 1, 1)
except Exception as e: print('VO strip', e)
# ---- debris scatter meshes: decimate (far ground dressing, 2% of the scatter)
for me in [m for m in bpy.data.meshes if m.name.startswith('bark_debris') and len(m.polygons) > 20000]:
    tmp = bpy.data.objects.new('dec_tmp', me); sc.collection.objects.link(tmp)
    d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.2
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    n0 = len(me.polygons); me.clear_geometry(); 
    import bmesh; bm = bmesh.new(); bm.from_mesh(new); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(new)
    bpy.data.objects.remove(tmp); print('decimated', me.name, n0, '->', len(me.polygons))
# ---- lossless trims: unused rock library pieces, SECOND's unused face keys
used = set(o.instance_collection for o in bpy.data.objects if o.instance_type == 'COLLECTION' and o.instance_collection)
for c in list(bpy.data.collections):
    if c.name.startswith('R_') and c not in used:
        for o in list(c.objects): bpy.data.objects.remove(o)
        bpy.data.collections.remove(c)
import bmesh
from mathutils import Vector
# v203: SECOND is the rescuer at ~2 m: no face keys (neutral face, as in the preview), face kept at full detail, hair and clothes decimated 0.45
sb = bpy.data.objects.get('Second_Body')
if sb and sb.data.shape_keys:
    for kb in list(sb.data.shape_keys.key_blocks)[::-1]:
        if kb.name not in ('Basis',): sb.shape_key_remove(kb)
    if sb.data.shape_keys: sb.shape_key_remove(sb.data.shape_keys.key_blocks['Basis'])
for nm in ('Second_Body', 'Second_Shirt', 'Second_Hair', 'Second_Trousers', 'Second_Footwear'):
    o = bpy.data.objects.get(nm)
    if not o: continue
    if o.data.shape_keys:
        for kb in list(o.data.shape_keys.key_blocks)[::-1]: o.shape_key_remove(kb)
    if nm == 'Second_Body': continue
    me = o.data; bm = bmesh.new(); bm.from_mesh(me)
    n0 = len(bm.verts)
    bm.to_mesh(me); bm.free()
    tmp = bpy.data.objects.new('dec_' + nm, me); sc.collection.objects.link(tmp)
    d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.45; d.use_symmetry = False
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    bpy.data.objects.remove(tmp)
    o.data = new; print('second dec', nm, n0, '->', len(new.vertices))
# v205: OLDER (the two enemy riflemen, ~3-4 m from camera, one shot): no face keys, meshes decimated, maps at 1K
for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Older_')]:
    if o.data.users > 1 and o.data.get('v205_done'): continue
    if o.data.shape_keys:
        for kb in list(o.data.shape_keys.key_blocks)[::-1]: o.shape_key_remove(kb)
    if len(o.data.vertices) > 3000 and not o.data.get('v205_done') and o.name != 'Older_Glasses':
        users = [u for u in bpy.data.objects if u.data == o.data]
        tmp = bpy.data.objects.new('dec_' + o.name, o.data); sc.collection.objects.link(tmp)
        d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.25; d.use_symmetry = False
        dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        bpy.data.objects.remove(tmp); new['v205_done'] = 1
        for u in users: u.data = new
        print('older dec', o.name, '->', len(new.vertices))
for im in bpy.data.images:
    if im.name.startswith('Older_') and im.size[0] > 1024: im.scale(1024, 1024)
# MAIN hair under the knitted cap is never visible: drop hair vertices well inside the cap shell
hair = bpy.data.objects.get('Main_Hair')
if hair:
    bm = bmesh.new(); bm.from_mesh(hair.data)
    cut = [v for v in bm.verts if v.co.z > 1.672 + 0.32 * (v.co.x - 0.02) + 0.03]
    bmesh.ops.delete(bm, geom=cut, context='VERTS'); bm.to_mesh(hair.data); bm.free(); print('hair trimmed', len(cut))
# ---- smooth snow grounds: planar decimate (low-frequency hills, smooth shaded: visually identical)
for lname, ratio in (('dead_tree', 0.3), ('tt_01_rep', 0.4)):
    for me in [m for m in bpy.data.meshes if m.name.startswith(lname) and len(m.vertices) > 8000]:
        tmp = bpy.data.objects.new('dec_tmp', me); sc.collection.objects.link(tmp)
        d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = ratio
        dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
        n0 = len(me.vertices); bpy.data.objects.remove(tmp); me.user_remap(new); print('decimated', me.name, n0, '->', len(new.vertices))
for gname in ('Ground_A', 'Ground_B', 'Ground_C'):
    g = bpy.data.objects.get(gname)
    if not g: continue
    d = g.modifiers.new('Dec', 'DECIMATE'); d.decimate_type = 'COLLAPSE'; d.ratio = 0.3
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(g.evaluated_get(dg))
    n0 = len(g.data.vertices); g.modifiers.remove(d); old = g.data; g.data = new; new.materials.clear()
    for m in old.materials: new.materials.append(m)
    for pl in new.polygons: pl.use_smooth = True
    print('ground', gname, n0, '->', len(new.vertices))
# ---- textures
seen = {}
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0: continue
    key = os.path.basename(im.filepath).replace('.001', '')
    if key in seen and seen[key].size[:] == im.size[:]:
        im.user_remap(seen[key]); continue
    seen[key] = im
    name = os.path.basename(im.filepath) or im.name
    is_hdr = name.lower().endswith('.hdr')
    has_alpha = any(k in name.lower() for k in ('alpha', 'logo'))
    big = im.size[0] * im.size[1] >= 512 * 512
    if is_hdr and im.size[0] > 1024:
        im.scale(1024, 512); hp = os.path.join(TMP, 'sky_1k.hdr'); im.filepath_raw = hp; im.file_format = 'HDR'; im.save()
        nh = bpy.data.images.load(hp); im.user_remap(nh); print('hdri 1k'); continue
    if is_hdr or has_alpha or not big:
        continue
    w, h = im.size
    if 'normal' in name.lower() and w > 2048: im.scale(2048, 2048)
    if any(k in name.lower() for k in ('main_color', 'second_color')) and w > 2048: im.scale(2048, 2048)
    if 'knitted_fleece' in name.lower() and w > 1024: im.scale(1024, 1024)
    if '_rm' in name.lower() and w > 1024: im.scale(1024, 1024)
    p = os.path.join(TMP, os.path.splitext(name)[0] + '.jpg')
    cs = im.colorspace_settings.name
    im.file_format = 'JPEG'
    im.save(filepath=p, quality=90)
    new = bpy.data.images.load(p); new.colorspace_settings.name = cs; new.alpha_mode = 'NONE'
    im.user_remap(new); new.name = im.name + '_j'
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
try: sc.sequence_editor.strips_all
except Exception: pass
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('PACKAGED', OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')
