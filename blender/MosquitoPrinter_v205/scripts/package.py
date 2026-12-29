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
r.fps = 60; sc.frame_start = 1; sc.frame_end = 2220
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.use_persistent_data = True; r.use_compositing = True; r.compositor_device = 'CPU'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/MosquitoPrinter_'
r.use_stamp = False
# compositor sizes are in pixels: the film was tuned at 1080 wide
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 6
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
# ---- size trims that do not change the picture: never-seen potting soil decimated, unused face keys removed
for o in [o for o in bpy.data.objects if o.type == 'MESH' and 'potted_plant_02_dirt' in o.name]:
    d = o.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.12
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.remove(d); old = o.data; o.data = new; print('decimated', o.name, len(old.vertices), '->', len(new.vertices))
for bn in ('Main_Body', 'Woman_Body'):
    ob = bpy.data.objects.get(bn)
    if ob and ob.data.shape_keys:
        for kn in ('angry', 'annoyed', 'regret', 'stubborn'):
            kb = ob.data.shape_keys.key_blocks.get(kn)
            if kb: ob.shape_key_remove(kb)
# ---- textures
seen = {}
for im in list(bpy.data.images):
    if im.source not in ('FILE', 'GENERATED') and not im.packed_file: continue
    if im.users == 0 or im.source == 'GENERATED': continue
    key = os.path.basename(im.filepath).replace('.001', '') or im.name
    if key in seen and seen[key].size[:] == im.size[:]:
        im.user_remap(seen[key]); continue
    seen[key] = im
    name = os.path.basename(im.filepath) or im.name
    is_hdr = name.lower().endswith('.hdr')
    nl = name.lower()
    has_alpha = ('leaves' in nl and 'diff' in nl) or 'logo' in nl or 'opacity' in nl or 'alpha' in nl or 'credit' in nl   # v205: credit layer keeps its alpha
    if has_alpha and im.size[0] > 1024 and 'leaves' in nl:
        im.scale(1024, 1024); im.file_format = 'PNG'
        p = os.path.join(TMP, os.path.splitext(name)[0] + '_1k.png'); im.save(filepath=p)     # Image.save keeps alpha
        new = bpy.data.images.load(p); new.colorspace_settings.name = im.colorspace_settings.name; im.user_remap(new); new.name = im.name + '_1k'; seen[key] = new
        continue
    if is_hdr and im.size[0] > 1024:      # ambient-only world light: 1K HDR
        im.scale(1024, 512); im.file_format = 'HDR'; p = os.path.join(TMP, os.path.splitext(name)[0] + '_1k.hdr'); im.save(filepath=p)
        new = bpy.data.images.load(p); new.colorspace_settings.name = im.colorspace_settings.name; im.user_remap(new); new.name = im.name + '_1k'; seen[key] = new
        continue
    big = im.size[0] * im.size[1] >= 1024 * 1024
    if is_hdr or has_alpha or not big:
        print('SKIP', name, is_hdr, has_alpha, big); continue
    w, h = im.size
    if w > 4096: im.scale(4096, int(4096 * h / w)); w, h = im.size
    if 'normal' in name.lower() and w > 2048: im.scale(2048, 2048)
    if not name.startswith(('Main_', 'Woman_')) and w >= 2048:      # set/prop maps: 1K is plenty at their screen size (keeps the file < 95 MB)
        im.scale(w // 2, h // 2); w, h = im.size
    p = os.path.join(TMP, os.path.splitext(name)[0] + '.jpg')
    cs = im.colorspace_settings.name
    im.file_format = 'JPEG'
    im.save(filepath=p, quality=90)
    new = bpy.data.images.load(p); new.colorspace_settings.name = cs; new.alpha_mode = 'NONE'
    im.user_remap(new); new.name = im.name + '_j'; seen[key] = new; print('JPG', name, w, h, round(os.path.getsize(p)/1e6, 2))
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
try: sc.sequence_editor.strips_all
except Exception: pass
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('PACKAGED', OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')
