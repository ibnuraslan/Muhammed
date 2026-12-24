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
r.fps = 60; sc.frame_start = 1; sc.frame_end = 6113
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.use_persistent_data = True; r.use_compositing = True; r.compositor_device = 'CPU'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/LicensedIdentity_'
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
# ---- textures
seen = {}
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0: continue
    # no de-duplication: GLB-packed textures have empty/identical paths, so merging by path swapped different textures
    name = os.path.basename(im.filepath) or im.name
    is_hdr = name.lower().endswith('.hdr')
    has_alpha = 'alpha' in name.lower() or (im.depth in (32, 64, 128) and im.alpha_mode != 'NONE' and name.lower().endswith('.png') and
                                            any(k in name.lower() for k in ('leaf', 'leaves', 'grass', 'flower', 'celandine', 'dandelion', 'fern', 'shrub', 'logo')))
    big = im.size[0] * im.size[1] >= 1024 * 1024
    if os.environ.get('PKG_JPEG') != '1': continue      # default: keep every texture as built (the JPEG re-encode shifted the character close-ups, mean 6.7/255)
    if is_hdr or has_alpha or not big or im.is_float:      # float images: Image.save() bakes colour management into the JPEG (shifted the skin/shirt)
        continue
    w, h = im.size
    if 'normal' in name.lower() and w > 2048: im.scale(2048, 2048)
    p = os.path.join(TMP, os.path.splitext(name)[0] + '.jpg')
    cs = im.colorspace_settings.name
    im.file_format = 'JPEG'
    im.save(filepath=p, quality=90)
    new = bpy.data.images.load(p); new.colorspace_settings.name = cs; new.alpha_mode = 'NONE'
    im.user_remap(new); new.name = im.name + '_j'
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im)
# images whose source file is gone (unused leftovers of library assets) would block pack_all: remap to neutral grey and log
grey = None
for im in list(bpy.data.images):
    if im.source == 'FILE' and not im.packed_file and not os.path.exists(bpy.path.abspath(im.filepath)):
        if grey is None:
            grey = bpy.data.images.new('MissingGrey', 4, 4); grey.generated_color = (0.5, 0.5, 0.5, 1)
        print('MISSING_IMAGE', im.name, im.users); im.user_remap(grey); bpy.data.images.remove(im)
bpy.ops.outliner.orphans_purge(do_recursive=True)
if os.environ.get('PKG_NOPACK') != '1': bpy.ops.file.pack_all()
try: sc.sequence_editor.strips_all
except Exception: pass
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('PACKAGED', OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')
