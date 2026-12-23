"""FIC-003 package for RenderStreet: final render settings (SETTINGS.md mirrors these), recompress big non-alpha textures to
JPEG (alpha maps stay PNG via Image.save), purge, pack everything, compressed save.
blender -b film.blend --python package_fic.py -- OUT.blend TMPDIR [VO.mp3]"""
import bpy, sys, os, re
a = sys.argv[sys.argv.index('--') + 1:]
OUT, TMP = a[0], a[1]; VO = a[2] if len(a) > 2 else None
os.makedirs(TMP, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_step = 1   # frame_end comes from the VO retime (timemap.END)
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 16; sc.cycles.transmission_bounces = 6
r.use_motion_blur = True; r.motion_blur_shutter = 0.35
r.use_persistent_data = True
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/FIC-003_'; r.use_stamp = False; r.use_overwrite = True; r.use_placeholder = False
r.threads_mode = 'AUTO'
if VO and os.path.exists(VO):
    if not sc.sequence_editor: sc.sequence_editor_create()
    try: sc.sequence_editor.strips.new_sound('VO', VO, 1, 1)
    except Exception as e: print('VO strip', e)
# helper/library collections never render
for nm in ('LIB',):
    try: bpy.context.view_layer.layer_collection.children[nm].exclude = True
    except Exception: pass
# unused grass library (particles dropped)
lib = bpy.data.collections.get('LIB')
if lib:
    for o in list(lib.all_objects): bpy.data.objects.remove(o, do_unlink=True)
# cars: decimate (mid-distance props; 8 imports ~0.5 M verts)
import bmesh
dec_done = set()
for root in [o for o in bpy.data.objects if o.type == 'EMPTY' and o.name.startswith('Car')]:
    for o in root.children_recursive:
        if o.type != 'MESH' or o.data.name in dec_done or len(o.data.polygons) < 3000: continue
        dec_done.add(o.data.name)
        d = o.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.30
        dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
        o.modifiers.remove(d); me = o.data; n0 = len(me.polygons)
        bm = bmesh.new(); bm.from_mesh(new); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(new)
print('cars decimated', len(dec_done))
# MAIN's own clothes are hidden under the EVA suit for the whole film (the suit layers are separate copies): remove
for nm in ('Main_Shirt', 'Main_Trousers', 'Main_Footwear'):
    o = bpy.data.objects.get(nm)
    if o and o.hide_render: bpy.data.objects.remove(o, do_unlink=True)
# body normal / rm maps 4k -> 2k (colour maps stay 4k for the face close-ups)
for im in bpy.data.images:
    n = im.name.lower()
    if (n.startswith('woman_') or n.startswith('main_')) and ('normal' in n) and im.size[0] > 2048: im.scale(2048, 2048)
seen = {}
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0: continue
    key = os.path.basename(im.filepath)
    if key and key in seen and seen[key].size[:] == im.size[:]:
        im.user_remap(seen[key]); continue
    if key: seen[key] = im
    name = (os.path.basename(im.filepath) or im.name).lower()
    is_hdr = name.endswith('.hdr')
    has_alpha = name.endswith('.png') and any(k in name for k in ('tag_', 'leaf', 'grass', 'alpha', 'hair', 'lash', 'brow'))
    if any(k in name for k in ('_nor', '_rough', '_disp', '_arm', '_spec', '_ao')): has_alpha = False
    big = im.size[0] * im.size[1] >= 512 * 512
    if is_hdr or has_alpha or not big: continue
    w, h = im.size
    if w > 4096: im.scale(4096, int(4096 * h / w))
    if 'cloud' in name and w > 2048: im.scale(2048, 1024)
    p = os.path.join(TMP, re.sub(r'[^A-Za-z0-9_-]', '_', im.name) + '_%d.jpg' % len(os.listdir(TMP)))
    cs = im.colorspace_settings.name
    if name.endswith('.exr'):
        im.use_half_precision = False
    im.file_format = 'JPEG'; im.save(filepath=p, quality=82)
    new = bpy.data.images.load(p); new.colorspace_settings.name = cs; new.alpha_mode = 'NONE'
    im.user_remap(new); new.name = im.name + '_j'
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('PACKAGED', OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')
