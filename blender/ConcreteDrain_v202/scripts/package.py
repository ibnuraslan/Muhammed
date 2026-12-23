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
# ---- final NL-K grade (stronger S-curve + saturation, measured: style_check 4/5, luma SD 49). The preview frames were
# rendered with the earlier grade and matched to this one with grade_lut.py (3D LUT fitted on old/new frame pairs).
ng_ = sc.compositing_node_group
cv_ = ng_.nodes['Grade']; c_ = cv_.mapping.curves[3]
while len(c_.points) > 2: c_.points.remove(c_.points[1])
c_.points[0].location = (0, 0); c_.points[1].location = (1, 1)
for x_, y_ in ((0.06, 0.035), (0.25, 0.175), (0.75, 0.88)): c_.points.new(x_, y_)   # no point near 1.0: it made the curve overshoot and inverted emissive hues
cv_.mapping.update()
ng_.nodes['Sat'].inputs['Saturation'].default_value = 1.12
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
    big = im.size[0] * im.size[1] >= 1024 * 1024
    if is_hdr or has_alpha or not big:
        continue
    w, h = im.size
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
