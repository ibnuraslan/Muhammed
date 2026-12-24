"""(from SUR-001/C32, adapted for WTF-015) Package for RenderStreet: final render settings, recompress big non-alpha textures to JPEG (alpha maps and
monitor graphics stay PNG; Image.save keeps alpha), cap the HDRI, pack everything, compressed save.
blender -b film.blend --python package.py -- OUT.blend TMPDIR [VO.mp3]"""
import bpy, sys, os
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
OUT, TMP = a[0], a[1]; VO = a[2] if len(a) > 2 else None
os.makedirs(TMP, exist_ok=True)
sc = bpy.context.scene; r = sc.render
# ---- final settings (SETTINGS.md mirrors these)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = sc.frame_end
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
r.use_motion_blur = False; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.use_persistent_data = False
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/WTF015_'
r.use_stamp = False
if VO and os.path.exists(VO):
    if not sc.sequence_editor: sc.sequence_editor_create()
    se = sc.sequence_editor
    try: strips = list(se.strips_all)
    except Exception: strips = list(se.sequences_all)
    if not any(st.type == 'SOUND' for st in strips): se.strips.new_sound('VO', VO, 1, 1)
# ---- textures: cap 2048 (cast) / 1024 (sets, props), JPEG q80 unless alpha is used or it is a graphic/EXR
import bmesh
# ---- shape keys that stay at 0 for the whole film (never keyed above 0, not driven): removed (no visual change)
def iterfc(act):
    try:
        for ly in act.layers:
            for st in ly.strips:
                for cb in st.channelbags: yield from cb.fcurves
    except AttributeError:
        yield from act.fcurves
for me in [m for m in bpy.data.meshes if m.shape_keys]:
    sk = me.shape_keys; used = set()
    ad = sk.animation_data
    if ad:
        for d in ad.drivers: used.add(d.data_path.split('"')[1] if '"' in d.data_path else '')
        if ad.action:
            for fc in iterfc(ad.action):
                if any(abs(k.co.y) > 1e-4 for k in fc.keyframe_points): used.add(fc.data_path.split('"')[1] if '"' in fc.data_path else '')
    ob = next((o for o in bpy.data.objects if o.data == me), None)
    if ob is None: continue
    names = [kb.name for kb in list(sk.key_blocks)[1:] if kb.name not in used and abs(kb.value) < 1e-4 and not kb.name.startswith('shoulder_corr')]
    for n in names:
        ob.shape_key_remove(ob.data.shape_keys.key_blocks[n])
    if names: print('removed keys', me.name, names)
# ---- dedupe meshes imported more than once from the same GLB (same topology + same first vertex/material names)
sig = {}
for me in list(bpy.data.meshes):
    if me.shape_keys or len(me.polygons) < 2000: continue
    k = (len(me.vertices), len(me.polygons), tuple(round(c, 4) for c in me.vertices[0].co), tuple(m.name.split('.')[0] for m in me.materials if m))
    if k in sig: me.user_remap(sig[k]); print('dedupe', me.name, '->', sig[k].name)
    else: sig[k] = me
# ---- heavy prop meshes (not the cast): decimate to keep the package under GitHub's 100 MB
CAST = ('Woman_', 'Main_', 'Older_')
for ob in [o for o in bpy.data.objects if o.type == 'MESH' and not o.name.startswith(CAST)]:
    me = ob.data
    if me.shape_keys or len(me.polygons) < 15000 or me.get('dec'): continue
    users = [o for o in bpy.data.objects if o.data == me]
    bm_ = bmesh.new(); bm_.from_mesh(me)
    bmesh.ops.triangulate(bm_, faces=bm_.faces[:]); bm_.to_mesh(me); bm_.free()
    md = ob.modifiers.new('Dec', 'DECIMATE'); md.ratio = 0.4
    dg_ = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg_)
    new = bpy.data.meshes.new_from_object(ev); ob.modifiers.remove(md)
    n0 = len(me.polygons); me_old = me
    for u in users: u.data = new
    new['dec'] = 1; print('decimated', ob.name, n0, '->', len(new.polygons))
for im in list(bpy.data.images):
    try:
        if im.source == 'FILE' and im.size[0] == 0: im.reload(); _ = im.pixels[0]
    except Exception: pass
    if im.users == 0 or im.size[0] == 0 or im.source not in ('FILE',): continue
    name = (os.path.basename(im.filepath) or im.name).lower()
    if im.name.startswith('portal'): continue                             # portal stills (scene-linear EXR)
    if name.endswith('.hdr'):
        if im.size[0] > 1024:
            p = os.path.join(TMP, 'hdri_1k.hdr'); im.scale(1024, 512); im.file_format = 'HDR'; im.save(filepath=p)
            new = bpy.data.images.load(p); new.colorspace_settings.name = im.colorspace_settings.name; im.user_remap(new)
        continue
    if any(k in name for k in ('scan_', 'dakras')): continue   # screens + labels: PNG as made
    w, h = im.size
    cast = any(name.startswith(k) or im.name.lower().startswith(k) for k in ('main', 'older', 'woman'))
    cap = 2048 if cast else 1024
    if max(w, h) > cap: im.scale(cap * w // max(w, h), cap * h // max(w, h)); w, h = im.size
    if im.channels == 4:
        px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px)
        if px[3::4].min() < 0.98:                                             # alpha used: keep as PNG (background leaves at 512)
            if 'leaves' in name and max(w, h) > 512:
                im.scale(512, 512); pp = os.path.join(TMP, 'leaves_512.png'); im.file_format = 'PNG'; im.save(filepath=pp)
                nw = bpy.data.images.load(pp); nw.colorspace_settings.name = im.colorspace_settings.name; im.user_remap(nw)
            continue
    p = os.path.join(TMP, f'tx_{abs(hash(im.name)) % 10**8}.jpg'); cs = im.colorspace_settings.name
    im.file_format = 'JPEG'
    try: im.save(filepath=p, quality=68)
    except Exception as e: print('skip', im.name, e); continue
    new = bpy.data.images.load(p); new.colorspace_settings.name = cs; new.alpha_mode = 'NONE'
    im.user_remap(new); new.name = im.name + '_k'
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('PACKAGED', OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')
