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
r.fps = 60; sc.frame_start = 1; sc.frame_end = 3270
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.use_persistent_data = True; r.use_compositing = True; r.compositor_device = 'CPU'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/SurpriseExecution_v202_'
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
    if not any(getattr(st_, 'type', '') == 'SOUND' for st_ in se.strips_all):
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
# ---- supporting cast meshes halved (judge / guards are never closer than a medium shot; weights carry through Decimate)
for on, ratio in (('Judge_Body', 0.5), ('Judge_Robe', 0.5), ('GuardA_Body', 0.5), ('GuardB_Body', 0.5)):
    o = bpy.data.objects.get(on)
    if not o or o.data.users != 1: continue
    n0 = len(o.data.polygons)
    d = o.modifiers.new('PkgDec', 'DECIMATE'); d.ratio = ratio
    while o.modifiers[0] != d: bpy.ops.object.modifier_move_up({'object': o}, modifier='PkgDec') if False else o.modifiers.move(len(o.modifiers) - 1, 0)
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.object.modifier_apply(modifier='PkgDec')
    print('decimated', on, n0, '->', len(o.data.polygons))
# ---- the two guards share one mesh (object-level material slots keep their own uniform colours)
import hashlib
ga, gb = bpy.data.objects.get('GuardA_Body'), bpy.data.objects.get('GuardB_Body')
if ga and gb and ga.data != gb.data and len(ga.data.vertices) == len(gb.data.vertices):
    mats = [s_.material for s_ in gb.material_slots]
    old = gb.data; gb.data = ga.data
    for i, s_ in enumerate(gb.material_slots):
        s_.link = 'OBJECT'; s_.material = mats[i]
    for i, s_ in enumerate(ga.material_slots):
        m_ = s_.material; s_.link = 'OBJECT'; s_.material = m_
    if old.users == 0: bpy.data.meshes.remove(old)
    print('guards share one mesh')
# ---- textures: dedupe by pixel-file hash (GLB images have no file path), recompress big non-alpha maps (EXR included) to JPEG
def ihash(im):
    if im.packed_file: return hashlib.md5(im.packed_file.data).hexdigest()
    try: return hashlib.md5(open(bpy.path.abspath(im.filepath), 'rb').read()).hexdigest()
    except Exception: return 'name:' + im.name
seen = {}
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0: continue
    k = ihash(im)
    if k in seen and seen[k].size[:] == im.size[:]:
        im.user_remap(seen[k]); print('dedupe', im.name, '->', seen[k].name); continue
    seen[k] = im
for im in list(seen.values()):
    name = os.path.basename(im.filepath) or im.name
    low = name.lower()
    is_hdr = low.endswith('.hdr')
    has_alpha = 'alpha' in low or (low.endswith('.png') and any(k_ in low for k_ in ('leaf', 'logo')))
    big = im.size[0] * im.size[1] >= 1024 * 1024
    if is_hdr or has_alpha:
        continue
    w, h = im.size
    if ('normal' in low or 'nor_gl' in low or low.endswith('_rm') or 'rough' in low) and w > 2048: im.scale(2048, 2048)
    if 'cover' in low and max(w, h) > 512:        # book-cover textures (dozens of them, seen tiny on the shelves)
        k_ = 512 / max(w, h); im.scale(max(8, int(w * k_)), max(8, int(h * k_)))
    p = os.path.join(TMP, ''.join(c for c in os.path.splitext(name)[0] if c.isalnum() or c in '_-.') + '_' + str(abs(hash(im.name)) % 100000) + '.jpg')
    cs = im.colorspace_settings.name
    im.file_format = 'JPEG'
    im.save(filepath=p, quality=88)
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
