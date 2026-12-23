"""Package for RenderStreet: final render settings, recompress big non-alpha textures to JPEG (alpha maps stay PNG, saved
with Image.save so alpha survives), decimate the bark-debris scatter meshes, pack everything, compressed save.
blender -b film.blend --python package.py -- OUT.blend VO.mp3 TMPDIR"""
import bpy, sys, os
def iter_fcurves(action):
    try:
        for layer in action.layers:
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in cb.fcurves: yield fc
        return
    except AttributeError: pass
    for fc in action.fcurves: yield fc
a = sys.argv[sys.argv.index('--') + 1:]
OUT, VO, TMP = a[0], a[1], a[2]
os.makedirs(TMP, exist_ok=True)
sc = bpy.context.scene; r = sc.render
# ---- final settings (SETTINGS.md mirrors these)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = 2455
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 16; sc.cycles.transmission_bounces = 4
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.use_persistent_data = True; r.use_compositing = True; r.compositor_device = 'CPU'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/ConcreteDrain_'
r.use_stamp = False
# compositor sizes are in pixels: the film was tuned at 1080 wide
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 5
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (3, 3)
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (4, 4)
# (v202: the final grade lives in comp.py and is rendered natively in the preview; nothing to override here)
# ---- VO in the sequencer (sound only, for sync reference; muted image strips none)
if not sc.sequence_editor: sc.sequence_editor_create()
se = sc.sequence_editor
if not any(st.name == 'VO' for st in se.strips_all):
    try: se.strips.new_sound('VO', VO, 1, 1)
    except Exception as e: print('VO strip', e)
vl0 = bpy.context.view_layer
try: vl0.layer_collection.children['LIB'].exclude = True
except Exception: pass
# ---- debris scatter meshes: decimate (far ground dressing, 2% of the scatter)
# unused LOD1 tree mesh (left in LIB by the asset append) and the mosquito mesh's loose vertices (render-neutral)
for o in [o for o in bpy.data.objects if o.name.startswith('island_tree_01_LOD1')]: bpy.data.objects.remove(o, do_unlink=True)
import bmesh as _bm
mq_ = bpy.data.objects.get('MosquitoMesh')
if mq_:
    b_ = _bm.new(); b_.from_mesh(mq_.data); lv = [v for v in b_.verts if not v.link_faces]; _bm.ops.delete(b_, geom=lv, context='VERTS'); b_.to_mesh(mq_.data); b_.free()
    print('mosquito loose verts removed', len(lv))
# background trees: the TreeLib instances used Poly Haven's realised LOD0 mesh (1.2 M verts, ~50 MB). Swap in the same
# asset's own geometry-nodes tree (identical branches/leaves, built from instances at render time) to stay under 95 MB.
tl_ = bpy.data.collections.get('TreeLib'); gn_ = bpy.data.objects.get('island_tree_01_geometry_nodes')
if tl_ and gn_:
    for o in list(tl_.objects):
        if o.name.startswith('island_tree_01_LOD0'): bpy.data.objects.remove(o, do_unlink=True)
    for u in list(gn_.users_collection): u.objects.unlink(gn_)
    tl_.objects.link(gn_); gn_.location = (0, 0, 0); gn_.hide_render = False
    print('TreeLib -> geometry-nodes tree')
# HDRIs light the scene only (camera rays see the brief's gradient sky): 1k versions of the same Poly Haven HDRIs
import os as _os
for im in bpy.data.images:
    if im.filepath.endswith('_2k.hdr'):
        p1 = im.filepath.replace('_2k.hdr', '_1k.hdr')
        if _os.path.exists(bpy.path.abspath(p1)): im.filepath = p1; im.reload(); print('HDRI 1k', p1)
DEC = {}
def _ratio(n):
    for k, r in DEC.items():
        if n.startswith(k): return r
    return None
for me in [m for m in bpy.data.meshes if _ratio(m.name) and len(m.polygons) > 100000]:
    tmp = bpy.data.objects.new('dec_tmp', me); sc.collection.objects.link(tmp)
    d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = _ratio(me.name)
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    n0 = len(me.polygons); me.clear_geometry(); 
    import bmesh; bm = bmesh.new(); bm.from_mesh(new); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(new)
    bpy.data.objects.remove(tmp); print('decimated', me.name, n0, '->', len(me.polygons))
# ---- unused asset leftovers in LIB's root (Poly Haven LOD1-3 meshes and the grass blend's own large geo-node variants:
# the scatters and instances use the LOD0 collections only)
import re as _re0
_lib = bpy.data.collections.get('LIB')
if _lib:
    dead = [o for o in _lib.objects if o.type == 'MESH' and (_re0.search(r'LOD[1-9]', o.name) or 'geonodes_large' in o.name)]
    print('LIB leftovers removed', len(dead))
    for o in dead: bpy.data.objects.remove(o, do_unlink=True)
# ---- face shape keys that the film never animates above zero (stored per vertex: ~0.6 MB each) are dropped
for bn in ('Main_Body', 'Woman_Body'):
    ob = bpy.data.objects.get(bn)
    if not ob or not ob.data.shape_keys: continue
    sk = ob.data.shape_keys; ad = sk.animation_data
    used = set()
    if ad and ad.action:
        for fc in iter_fcurves(ad.action) if 'iter_fcurves' in globals() else []:
            if any(abs(k.co.y) > 1e-4 for k in fc.keyframe_points): used.add(fc.data_path.split('"')[1])
    drv = set(d.data_path.split('"')[1] for d in (ad.drivers if ad else []) if '"' in d.data_path)
    for kb in list(sk.key_blocks)[1:]:
        if kb.name not in used and kb.name not in drv and not kb.name.startswith('shoulder_corr'):
            ob.shape_key_remove(kb)
    print('shape keys kept on', bn, [k.name for k in sk.key_blocks])
# ---- repeated glTF imports (the same house/palm/car file imported several times) duplicated meshes and embedded images:
# remap identical copies onto one datablock (render-neutral)
import hashlib
def _mhash(me):
    import array
    co = array.array('f', [0.0]) * (len(me.vertices) * 3); me.vertices.foreach_get('co', co)
    return (len(me.vertices), len(me.polygons), hashlib.md5(co.tobytes()).hexdigest())
seen_m = {}
for me in list(bpy.data.meshes):
    if me.shape_keys or len(me.vertices) < 500 or me.users == 0: continue
    h = _mhash(me)
    if h in seen_m and [m.name for m in seen_m[h].materials] and len(me.materials) == len(seen_m[h].materials):
        me.user_remap(seen_m[h]); continue
    seen_m[h] = me
seen_i = {}
for im in list(bpy.data.images):
    if im.packed_file and not im.filepath and im.users:
        h = hashlib.md5(im.packed_file.data).hexdigest()
        if h in seen_i: im.user_remap(seen_i[h])
        else: seen_i[h] = im
bpy.ops.outliner.orphans_purge(do_recursive=True)
print('dedupe: meshes kept', len(seen_m), 'embedded images kept', len(seen_i))
# ---- textures
seen = {}
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0: continue
    key = os.path.basename(im.filepath).replace('.001', '')
    if key and key in seen and seen[key].size[:] == im.size[:]:   # never dedupe glTF-embedded images (empty filepath)
        im.user_remap(seen[key]); continue
    if key: seen[key] = im
    name = os.path.basename(im.filepath) or im.name
    is_hdr = name.lower().endswith('.hdr')
    has_alpha = 'alpha' in name.lower() or (im.depth in (32, 64, 128) and im.alpha_mode != 'NONE' and name.lower().endswith('.png') and
                                            any(k in name.lower() for k in ('leaf', 'leaves', 'grass', 'flower', 'celandine', 'dandelion', 'fern', 'shrub', 'logo')))
    if any(k in name.lower() for k in ('_nor', '_rough', '_disp', '_arm', '_spec', '_ao')): has_alpha = False   # data maps carry no alpha
    big = im.size[0] * im.size[1] >= 512 * 512
    if is_hdr or has_alpha or not big:
        continue
    w, h = im.size
    lim = 2048 if (name.startswith('Main_') or name.startswith('Woman_') or im.name.startswith('Main_') or im.name.startswith('Woman_')) else 1024
    if lim == 1024 and any(k in name.lower() for k in ('_rough', '_metal', '_nor', '_ao', '_arm', '_spec', '_disp')): lim = 512   # data maps of props/ground
    if max(w, h) > lim:   # size budget (< 95 MB): set textures to 1k, character maps to 2k
        im.scale(int(w * lim / max(w, h)), int(h * lim / max(w, h))); w, h = im.size
    if 'normal' in name.lower() and w > 2048: im.scale(2048, 2048)
    import re as _re
    p = os.path.join(TMP, _re.sub(r'[^A-Za-z0-9_-]', '_', im.name) + '_%d.jpg' % len(os.listdir(TMP)))   # unique: glTF images share base names (Image_0, Image_0.001)
    cs = im.colorspace_settings.name
    im.file_format = 'JPEG'
    im.save(filepath=p, quality=84)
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
