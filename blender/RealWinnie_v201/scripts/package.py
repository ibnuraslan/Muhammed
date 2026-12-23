"""Package for RenderStreet: final render settings, drop the LIB source objects, shrink/recompress textures (alpha PNGs saved with
Image.save so alpha survives, EXR normals -> 8-bit PNG, HDRIs -> 1k), pack everything, compressed save.
blender -b film.blend --python package.py -- OUT.blend VO.mp3 TMPDIR"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
OUT, VO, TMP = a[0], a[1], a[2]
os.makedirs(TMP, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = 2760
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 12; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_motion_blur = False
r.use_persistent_data = True; r.use_compositing = True; r.compositor_device = 'CPU'
r.use_simplify = True; sc.cycles.texture_limit_render = '2048'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/RealWinnie_'
r.use_stamp = False
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 5
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (3, 3)
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (4, 4)
# every set collection on (the preview renderer toggles them)
for lc in bpy.context.view_layer.layer_collection.children:
    lc.exclude = (lc.name == 'LIB')
# drop the LIB source objects (instances keep their mesh data)
lib = bpy.data.collections.get('LIB')
if lib:
    for o in list(lib.all_objects):
        if len(o.users_collection) == 1: bpy.data.objects.remove(o)
    bpy.data.collections.remove(lib)
# VO strip
if not sc.sequence_editor: sc.sequence_editor_create()
se = sc.sequence_editor
have = [s for s in (se.strips_all if hasattr(se, 'strips_all') else se.sequences_all) if s.type == 'SOUND']
if not have:
    try: se.strips.new_sound('VO', VO, 1, 1)
    except Exception as e: print('VO strip', e)
bpy.ops.outliner.orphans_purge(do_recursive=True)
# textures
seen = {}
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0 or im.packed_file is not None and False: continue
    name = os.path.basename(im.filepath) or im.name
    low = name.lower()
    key = (low.replace('.001', ''), tuple(im.size))
    if key in seen: im.user_remap(seen[key]); continue
    seen[key] = im
    w, h = im.size
    if w == 0: continue
    if low.endswith('.hdr'):
        if w > 1024: im.scale(1024, 512)
        p = os.path.join(TMP, os.path.splitext(name)[0] + '_1k.hdr'); im.file_format = 'HDR'; im.save(filepath=p)
        new = bpy.data.images.load(p); new.colorspace_settings.name = im.colorspace_settings.name; im.user_remap(new); continue
    char = any(k in low for k in ('main_', 'tex_', 'texture_', 'body', 'basecolor', 'normal')) and w >= 4096
    lim = 2048 if char else (1024 if (w > 1024 and not any(k in low for k in ('logo', 'sketch'))) else w)
    alpha = low.endswith('.png') and im.alpha_mode != 'NONE' and im.depth in (32, 64, 128)
    if w > lim: im.scale(lim, int(h * lim / w))
    cs = im.colorspace_settings.name
    if alpha:
        p = os.path.join(TMP, os.path.splitext(name)[0] + '.png'); im.file_format = 'PNG'; im.save(filepath=p)
    elif low.endswith('.exr'):
        p = os.path.join(TMP, os.path.splitext(name)[0] + '.png'); im.file_format = 'PNG'; im.save(filepath=p)
    else:
        p = os.path.join(TMP, os.path.splitext(name)[0] + '.jpg'); im.file_format = 'JPEG'; im.save(filepath=p, quality=88)
    new = bpy.data.images.load(p); new.colorspace_settings.name = cs
    if not alpha: new.alpha_mode = 'NONE'
    im.user_remap(new); new.name = (im.name + '_p')[:60]
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('PACKAGED', OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')
