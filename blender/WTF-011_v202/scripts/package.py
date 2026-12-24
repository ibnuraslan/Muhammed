"""(FIC-002 v201, from C22) Package for RenderStreet: final render settings, recompress big non-alpha textures to JPEG (alpha maps stay PNG, saved
with Image.save so alpha survives), decimate the bark-debris scatter meshes, pack everything, compressed save.
blender -b film.blend --python package.py -- OUT.blend VO.mp3 TMPDIR"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
OUT, VO, TMP = a[0], a[1], a[2]
os.makedirs(TMP, exist_ok=True)
sc = bpy.context.scene; r = sc.render
# ---- final settings (SETTINGS.md mirrors these)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = int(os.environ.get('FM_FEND', '2781'))
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12; sc.cycles.transmission_bounces = 6
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.use_persistent_data = True; r.use_compositing = True; r.compositor_device = 'CPU'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/WTF-011_v202_'
r.use_stamp = False
# compositor sizes are in pixels: the film was tuned at 1080 wide
# compositor outline sizes are in pixels; they were tuned on 540-wide previews and scale with resolution in Blender 5 (relative sizes)
# ---- VO in the sequencer (sound only, for sync reference; muted image strips none)
if not sc.sequence_editor: sc.sequence_editor_create()
se = sc.sequence_editor
if not any(st.name == 'VO' for st in se.strips_all):
    try: se.strips.new_sound('VO', VO, 1, 1)
    except Exception as e: print('VO strip', e)
vl0 = bpy.context.view_layer
try: vl0.layer_collection.children['LIB'].exclude = True
except Exception: pass
# HDRIs light the scene only (camera rays see the brief's gradient sky): 1k versions of the same Poly Haven HDRIs
import os as _os
for im in bpy.data.images:
    if im.filepath.endswith('_2k.hdr'):
        p1 = im.filepath.replace('_2k.hdr', '_1k.hdr')
        if _os.path.exists(bpy.path.abspath(p1)): im.filepath = p1; im.reload(); print('HDRI 1k', p1)
DEC = {}
# FIC-002: decimate the merged static sets and heavy background props (render-neutral at film distance)
def _decimate_obj(o, ratio):
    if o.type != 'MESH' or len(o.data.polygons) < 20000 or o.name not in bpy.context.view_layer.objects: return
    n0 = len(o.data.polygons)
    if o.data.users > 1: o.data = o.data.copy()
    d = o.modifiers.new('PkgDec', 'DECIMATE'); d.ratio = ratio
    bpy.context.view_layer.objects.active = o
    with bpy.context.temp_override(object=o, active_object=o):
        bpy.ops.object.modifier_apply(modifier='PkgDec')
    print('decimated', o.name, n0, '->', len(o.data.polygons))
for o in list(bpy.data.objects):
    if o.name.endswith('_MERGED'): _decimate_obj(o, float(os.environ.get('FM_SETDEC', '0.35')))
done_me = set()
for o in list(bpy.data.objects):
    if o.type == 'MESH' and o.data.name.startswith('Circle') and len(o.data.polygons) > 20000 and o.data.name not in done_me:
        done_me.add(o.data.name); _decimate_obj(o, 0.3)
    if o.type == 'MESH' and 'potted_plant_01_base' in o.data.name: _decimate_obj(o, 0.3)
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
                                            any(k in name.lower() for k in ('leaf', 'leaves', 'grass', 'flower', 'celandine', 'dandelion', 'fern', 'shrub', 'logo', 'banner', 'hair')))
    if any(k in name.lower() for k in ('_nor', '_rough', '_disp', '_arm', '_spec', '_ao')): has_alpha = False   # data maps carry no alpha
    big = im.size[0] * im.size[1] >= 512 * 512
    if is_hdr or has_alpha or not big:
        continue
    w, h = im.size
    if max(w, h) > 2048: im.scale(min(w, 2048 * w // max(w, h)), min(h, 2048 * h // max(w, h)))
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
