"""Package for RenderStreet: final render settings, recompress big non-alpha textures to JPEG (alpha maps stay PNG, saved
with Image.save so alpha survives), decimate the bark-debris scatter meshes, pack everything, compressed save.
blender -b film.blend --python package.py -- OUT.blend VO.mp3 TMPDIR"""
import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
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
r.filepath = '//render/SmootBridge_v202_'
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
# ---- baked static copies of MAIN (stack, map smoots, ghost, leg): decimate (seen small or as a silhouette)
import bmesh
for me in [m for m in bpy.data.meshes if m.name.startswith(('SmootStand', 'SmootLie', 'SmootGhost', 'SmootLeg'))]:
    tmp = bpy.data.objects.new('dec_tmp', me); sc.collection.objects.link(tmp)
    d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.3
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    n0 = len(me.polygons); bm = bmesh.new(); bm.from_mesh(new); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(new)
    bpy.data.objects.remove(tmp); print('decimated', me.name, n0, '->', len(me.polygons))
# unused prototypes (excluded PROTO collection): remove the ones nothing instances (e.g. the bench)
for o in list(bpy.data.objects):
    if o.name.startswith(('PROTO_', 'prop_')) and getattr(o.data, 'users', 2) <= 1 and not o.children:
        print('removed unused prototype', o.name); bpy.data.objects.remove(o)
# ---- YOUNG B shares YOUNG A's (identical) mesh; B's recolour moves to an object-level material slot
ya = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Young_Body') and o.parent and o.parent.name == 'YoungA_Rig']
yb = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Young_Body') and o.parent and o.parent.name == 'YoungB_Rig']
if ya and yb and len(ya[0].data.vertices) == len(yb[0].data.vertices):
    mB = bpy.data.materials.get('YoungB_Mat'); old = yb[0].data
    yb[0].data = ya[0].data
    yb[0].material_slots[0].link = 'OBJECT'; yb[0].material_slots[0].material = mB
    if old.users == 0: bpy.data.meshes.remove(old)
    print('YoungB shares the YoungA mesh')
# ---- duplicate packed images from appending the same rig twice ('model_rm' / 'model_rm.001', same size): merge
import re as _re
stems = {}
for im in list(bpy.data.images):
    if im.filepath or im.source != 'FILE' or not im.name.startswith('model_'): continue   # only the YOUNG rig's own textures
    stem = _re.sub(r'\.\d{3}$', '', im.name)
    if stem != im.name and stem in bpy.data.images and bpy.data.images[stem].size[:] == im.size[:]:
        im.user_remap(bpy.data.images[stem]); print('merged packed duplicate', im.name)
# ---- rig keys: the bake has a key on every frame (LINEAR); keep the odd frames (the 30 fps preview renders exactly these),
# even frames interpolate linearly between them (60 fps final)
from lib import iter_fcurves
for o in bpy.data.objects:
    if o.type != 'ARMATURE' or not o.animation_data or not o.animation_data.action: continue
    n0 = n1 = 0
    for fc in iter_fcurves(o.animation_data.action):
        kp = fc.keyframe_points; n0 += len(kp)
        rm = [i for i, k in enumerate(kp) if int(round(k.co.x)) % 2 == 0 and k.interpolation == 'LINEAR'
              and not (i > 0 and kp[i - 1].interpolation == 'CONSTANT')]   # keep the key after a teleport hold (else the hold runs one frame into the next set-up)
        for i in reversed(rm): kp.remove(kp[i], fast=True)
        fc.update(); n1 += len(kp)
    print('thinned keys', o.name, n0, '->', n1)
# ---- lighting HDRI: the 1k version of the same pure-sky HDRI (lighting only, the camera sees the gradient)
for im in list(bpy.data.images):
    if im.filepath.endswith('_2k.hdr'):
        p1 = im.filepath.replace('_2k.hdr', '_1k.hdr')
        if os.path.exists(bpy.path.abspath(p1)): im.filepath = p1; im.reload(); print('hdri ->', p1)
# ---- duplicate image loads (same file loaded by several materials): remap to one
byname = {}
for im in list(bpy.data.images):
    if im.source != 'FILE' or not im.filepath: continue      # packed GLB textures have no path: never merge them by name
    key = os.path.basename(im.filepath)
    if key in byname and byname[key].size[:] == im.size[:]: im.user_remap(byname[key])
    else: byname[key] = im
# ---- textures
seen = {}
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0: continue
    key = os.path.basename(im.filepath).replace('.001', '')
    if key and key in seen and seen[key].size[:] == im.size[:]:
        im.user_remap(seen[key]); continue
    seen[key] = im
    name = os.path.basename(im.filepath) or im.name
    is_hdr = name.lower().endswith('.hdr')
    if '_disp_' in name.lower() and im.depth > 32: im.colorspace_settings.name = 'Non-Color'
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
