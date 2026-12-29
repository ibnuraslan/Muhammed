"""FIC-005 package (adapted from C27) for RenderStreet: final render settings, recompress big non-alpha textures to JPEG (alpha maps stay PNG, saved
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
r.fps = 60; sc.frame_start = 1; sc.frame_end = 3138   # retimed VO length (52.3 s)
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
r.use_motion_blur = False
r.use_persistent_data = True; r.use_compositing = True; r.compositor_device = 'CPU'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/FIC005_'
r.use_stamp = False
# ---- VO in the sequencer (sound only, for sync reference; muted image strips none)
if not sc.sequence_editor: sc.sequence_editor_create()
try:
    se = sc.sequence_editor
    if VO and os.path.exists(VO): se.strips.new_sound('VO', VO, 1, 1)
except Exception as e: print('VO strip', e)
# ---- debris scatter meshes: decimate (far ground dressing, 2% of the scatter)
for me in [m for m in bpy.data.meshes if m.name.startswith('bark_debris') and len(m.polygons) > 20000]:
    tmp = bpy.data.objects.new('dec_tmp', me); sc.collection.objects.link(tmp)
    d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.2
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    n0 = len(me.polygons); me.clear_geometry(); 
    import bmesh; bm = bmesh.new(); bm.from_mesh(new); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(new)
    bpy.data.objects.remove(tmp); print('decimated', me.name, n0, '->', len(me.polygons))
# ---- SLIM: drop never-rendered source copies (support-rig source; WOMAN is an animated actor now and is KEPT; the visitors are baked meshes) and the
# runners' face shape keys (background, never in a face shot)
for o in list(bpy.data.objects):
    if o.name.startswith('Sup_') and o.type in ('MESH', 'ARMATURE', 'EMPTY'):
        bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith(('Run1_', 'Run2_', 'Med2_')) and o.data.shape_keys:
        o.shape_key_clear()
# runners + second medic: one shared mesh set (looks are per-object attributes)
for pre in ('Run2_', 'Med2_'):
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(pre):
            src = bpy.data.objects.get('Run1_' + o.name[len(pre):])
            if src and src.type == 'MESH' and len(src.data.vertices) == len(o.data.vertices): o.data = src.data
def decimate_mesh(me, ratio):
    tmp = bpy.data.objects.new('dec_tmp', me); sc.collection.objects.link(tmp)
    d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = ratio
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    n0 = len(me.vertices); import bmesh as _b; bm = _b.new(); bm.from_mesh(new); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(new)
    bpy.data.objects.remove(tmp); print('decimated', me.name, n0, '->', len(me.vertices))
done = set()
for o in bpy.data.objects:
    if o.type != 'MESH' or o.data in done: continue
    me = o.data; nv = len(me.vertices)
    if o.name.startswith('Visitor') and nv > 20000: decimate_mesh(me, 0.33); done.add(me)
    elif not any(o.name.startswith(p_) for p_ in ('Main_', 'Older_', 'Second_', 'Woman_', 'Run1_', 'Run2_', 'Med2_')) and nv > 120000 and not me.shape_keys:
        decimate_mesh(me, 120000 / nv); done.add(me)
# lossless: drop shape keys that are never animated above 0 (and not the Basis / corrective keys)
from hlib import iter_fcurves
for o in bpy.data.objects:
    k = o.data.shape_keys if o.type == 'MESH' else None
    if not k or k.users > 1: continue
    used = set()
    if k.animation_data and k.animation_data.action:
        for fc in iter_fcurves(k.animation_data.action):
            if any(abs(kp.co.y) > 1e-4 for kp in fc.keyframe_points): used.add(fc.data_path.split('"')[1])
    for kb in list(k.key_blocks)[1:]:
        if kb.name in used or kb.name.startswith('shoulder_corr') or kb.mute: continue
        if kb.driver_add if False else False: pass
        if k.animation_data and any(d.data_path.find(kb.name) >= 0 for d in (k.animation_data.drivers or [])): continue
        o.shape_key_remove(kb)
# background runners / second medic: decimate their shared meshes (armature off while evaluating; weights kept)
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith('Run1_') and o.data not in done and len(o.data.vertices) > 8000:
        mods = [(m_, m_.show_viewport) for m_ in o.modifiers]
        for m_, _v in mods: m_.show_viewport = False
        d = o.modifiers.new('DecR', 'DECIMATE'); d.ratio = 0.4
        dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        o.modifiers.remove(d)
        for m_, v_ in mods: m_.show_viewport = v_
        old = o.data; n0 = len(old.vertices)
        for u in [x for x in bpy.data.objects if x.data == old]: u.data = new
        done.add(new); print('decimated runner', o.name, n0, '->', len(new.vertices))
# corrective smooth binds don't survive the decimation: drop them on the shared runner meshes
for o in bpy.data.objects:
    if o.type == 'MESH' and o.name.startswith(('Run1_', 'Run2_', 'Med2_')):
        for m_ in [m_ for m_ in o.modifiers if m_.type == 'CORRECTIVE_SMOOTH']: o.modifiers.remove(m_)
# ---- textures
seen = {}
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0: continue
    key = os.path.basename(im.filepath).replace('.001', '')
    if key in seen and seen[key].size[:] == im.size[:]:
        im.user_remap(seen[key]); continue
    seen[key] = im
    name = os.path.basename(im.filepath) or im.name
    is_hdr = name.lower().endswith('.hdr')
    has_alpha = 'alpha' in name.lower() or (im.depth in (32, 64, 128) and im.alpha_mode != 'NONE' and name.lower().endswith('.png') and
                                            any(k in name.lower() for k in ('leaf', 'leaves', 'grass', 'flower', 'celandine', 'dandelion', 'fern', 'shrub', 'logo', 'holo', 'decal', 'stitch', 'plant')))
    big = im.size[0] * im.size[1] >= 512 * 512
    if is_hdr or has_alpha or not big:
        continue
    w, h = im.size
    if w > 2048: im.scale(2048, 2048 * h // w)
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
