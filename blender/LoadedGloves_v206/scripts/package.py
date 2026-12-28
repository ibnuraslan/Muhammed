"""Package for RenderStreet: final render settings, recompress big non-alpha textures to JPEG (alpha maps stay PNG, saved
with Image.save so alpha survives), decimate the (no debris meshes in this film), pack everything, compressed save.
blender -b film.blend --python package.py -- OUT.blend VO.mp3 TMPDIR"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
OUT, VO, TMP = a[0], a[1], a[2]
os.makedirs(TMP, exist_ok=True)
sc = bpy.context.scene; r = sc.render
# ---- final settings (SETTINGS.md mirrors these)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = 2825
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.use_persistent_data = True; r.use_compositing = True; r.compositor_device = 'CPU'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/LoadedGloves_'
r.use_stamp = False
# compositor sizes are in pixels: the film was tuned at 1080 wide
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 5
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (3, 3)
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (4, 4)
# ---- VO in the sequencer (sound only, for sync reference; muted image strips none)
if not sc.sequence_editor: sc.sequence_editor_create()
se = sc.sequence_editor
if not any(st.name.startswith('VO') for st in se.strips_all):
    try: se.strips.new_sound('VO', VO, 1, 1)
    except Exception as e: print('VO strip', e)
# ---- debris scatter meshes: decimate (far ground dressing, 2% of the scatter)
for me in [m for m in bpy.data.meshes if m.name.startswith('bark_debris') and len(m.polygons) > 20000]:
    tmp = bpy.data.objects.new('dec_tmp', me); sc.collection.objects.link(tmp)
    d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.2
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    n0 = len(me.polygons); me.clear_geometry(); 
    import bmesh; bm = bmesh.new(); bm.from_mesh(new); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(new)
    bpy.data.objects.remove(tmp); print('decimated', me.name, n0, '->', len(me.polygons))
# ---- glove meshes: the source model is 130k verts per glove x 13 gloves; decimate those without shape keys to 25 %
import bmesh
for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith(('Glove', 'PlasterWrap'))]:
    me = o.data
    if me.shape_keys or len(me.vertices) < 60000 or me.users > 1: continue
    bm0 = bmesh.new(); bm0.from_mesh(me); bmesh.ops.remove_doubles(bm0, verts=bm0.verts, dist=1e-5); bm0.to_mesh(me); bm0.free()   # the model's triangles are unwelded
    tmp = bpy.data.objects.new('dec_tmp', me.copy()); sc.collection.objects.link(tmp)
    d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.4
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    n0 = len(me.vertices); old = tmp.data; bpy.data.objects.remove(tmp); bpy.data.meshes.remove(old)
    me.clear_geometry(); bm = bmesh.new(); bm.from_mesh(new); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(new)
    for p_ in me.polygons: p_.use_smooth = True
    print('decimated glove', o.name, n0, '->', len(me.vertices))
# ---- background meshes (tribune, crowd) and the supporting-cast bodies: decimate (vertex groups kept; armature disabled while baking)
def dec_mesh(o, ratio):
    me = o.data
    if me.shape_keys: return
    mods = [(m, m.show_viewport) for m in o.modifiers]
    for m, _ in mods: m.show_viewport = False
    d = o.modifiers.new('DecPkg', 'DECIMATE'); d.ratio = ratio; d.show_viewport = True
    dg = bpy.context.evaluated_depsgraph_get()
    new = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    o.modifiers.remove(d)
    for m, v in mods: m.show_viewport = v
    n0 = len(me.loops); mats = list(me.materials)
    o.data = new; new.materials.clear()
    for m_ in mats: new.materials.append(m_)
    for p_ in new.polygons: p_.use_smooth = True
    print('decimated', o.name, n0, '->', len(new.loops), 'groups', len(o.vertex_groups))
def dec_shared(me_old, ratio):
    tmp = bpy.data.objects.new('dtmp', me_old); sc.collection.objects.link(tmp); dec_mesh(tmp, ratio)
    new = tmp.data
    for u in [x for x in bpy.data.objects if x.type == 'MESH' and x.data == me_old]: u.data = new
    bpy.data.objects.remove(tmp)
meshes = [o for o in bpy.data.objects if o.type == 'MESH']
crowd = {o.data for o in meshes if o.data.name.startswith('C_')}
bodies = [o for o in meshes if o.name in ('Young_Body', 'Second_Body', 'Older_Body')]
big = {o.data for o in meshes if len(o.data.loops) > 900000 and not o.data.shape_keys and o not in bodies and o.data not in crowd}
for o in bodies: dec_mesh(o, 0.47)
for me_ in list(crowd): dec_shared(me_, 0.25)
for me_ in list(big): dec_shared(me_, 0.35)
# editor-only selection layers carry no render data
for me_ in bpy.data.meshes:
    for at in [a.name for a in me_.attributes if a.name.startswith(('.select_', '.uv_select_'))]:
        try: me_.attributes.remove(me_.attributes[at])
        except Exception: pass
bpy.ops.outliner.orphans_purge(do_recursive=True)
# ---- texture budget: crowd-only images -> 1K, supporting cast 4K -> 2K (MAIN keeps 4K for his close-ups), HDRI -> 1K
crowd_imgs = set()
for me_ in {o.data for o in bpy.data.objects if o.type == 'MESH' and o.data.name.startswith('C_')}:
    for m_ in me_.materials:
        if m_ and m_.node_tree:
            for n_ in m_.node_tree.nodes:
                if n_.type == 'TEX_IMAGE' and n_.image: crowd_imgs.add(n_.image.name)
for im in bpy.data.images:
    if im.size[0] == 0: continue
    if im.name in crowd_imgs and im.size[0] > 1024: im.scale(1024, 1024 * im.size[1] // im.size[0])
    elif not im.name.startswith('Main_') and im.size[0] > 2048: im.scale(2048, 2048 * im.size[1] // im.size[0])
    elif any(k in im.name for k in ('concrete_floor', 'painted_plaster', 'rough_plaster', 'metal_plate')) and im.size[0] > 1024:
        im.scale(1024, 1024 * im.size[1] // im.size[0])          # walls / floor / steps: seen at distance or soft
    if im.name.lower().endswith('.hdr') and im.size[0] > 1024:
        im.scale(1024, 512); im.filepath_raw = os.path.join(TMP, 'studio_1k.hdr'); im.file_format = 'HDR'; im.save()
        im.filepath = im.filepath_raw; im.reload()
# ---- textures
seen = {}
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0: continue
    key = bpy.path.abspath(im.filepath) if (im.filepath and not im.packed_file) else None   # packed GLB textures share names (model_basecolor, Image_0): never merge them
    if key and key in seen and seen[key].size[:] == im.size[:]:
        im.user_remap(seen[key]); continue
    if key: seen[key] = im
    name = (os.path.basename(im.filepath) or im.name)
    name = im.name.replace('/', '_') + '__' + name                      # unique temp file per image
    is_hdr = name.lower().endswith('.hdr')
    has_alpha = 'alpha' in name.lower() or (im.depth in (32, 64, 128) and im.alpha_mode != 'NONE' and name.lower().endswith('.png') and
                                            any(k in name.lower() for k in ('leaf', 'leaves', 'grass', 'flower', 'celandine', 'dandelion', 'fern', 'shrub', 'logo')))
    big = im.size[0] * im.size[1] >= 1024 * 1024
    if is_hdr or has_alpha or not big:
        continue
    w, h = im.size
    if 'normal' in name.lower() and w > 2048: im.scale(2048, 2048)
    p = os.path.join(TMP, os.path.splitext(name)[0] + '.jpg')
    cs = im.colorspace_settings.name
    im.file_format = 'JPEG'
    im.save(filepath=p, quality=86)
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
