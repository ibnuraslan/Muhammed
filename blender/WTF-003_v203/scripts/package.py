"""(from SUR-001 v201 / C32, adapted) Package for RenderStreet: final render settings, recompress big non-alpha textures to JPEG (alpha maps and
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
r.fps = 60; sc.frame_start = 1; sc.frame_end = int(sc.get('FEND', 5301))
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.use_persistent_data = False
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/WTF003_'
r.use_stamp = False
if VO and os.path.exists(VO):
    if not sc.sequence_editor: sc.sequence_editor_create()
    se = sc.sequence_editor
    try: strips = list(se.strips_all)
    except Exception: strips = list(se.sequences_all)
    if not any(st.type == 'SOUND' for st in strips): se.strips.new_sound('VO', VO, 1, 1)
# ---- textures: cap 2048 (cast) / 1024 (sets, props), JPEG q80 unless alpha is used or it is a graphic/EXR
import bmesh
# ---- the scanned ward room: decimate the background scan meshes (cabinets, ceiling unit, dispensers); the bed keeps 70 %
for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.startswith('Scaniverse') and len(o.data.vertices) > 20000]:
    me = o.data; ratio = 0.5 if 'main.003' in o.name else 0.3
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-5); bm.to_mesh(me); bm.free()
    d = o.modifiers.new('Dec', 'DECIMATE'); d.ratio = ratio
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.remove(d)
    n0 = len(me.vertices); me.clear_geometry(); bm = bmesh.new(); bm.from_mesh(new); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(new)
    print('decimated', o.name, n0, '->', len(me.vertices))
# ---- WTF-003: bake the intestine decimation (ratio 0.3) into the mesh data, so the file stays under 95 MB
for o in bpy.data.objects:
    if o.type == 'MESH' and len(o.data.vertices) > 9000 and o.users_collection and o.users_collection[0].name in ('SET_A', 'SET_B', 'SET_K', 'DEVICES', 'SET_CR') \
            and not o.data.shape_keys and 'Dec' not in o.modifiers:
        o.modifiers.new('Dec', 'DECIMATE').ratio = 0.4
for o in [o for o in bpy.data.objects if o.type == 'MESH' and 'Dec' in o.modifiers]:
    if o.modifiers['Dec'].ratio > 0.3: o.modifiers['Dec'].ratio = 0.3
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False)
    slots = [(s.link, s.material) for s in o.material_slots]          # keep object-level material overrides (e.g. the blue car)
    old = o.data; o.data = new; o.modifiers.remove(o.modifiers['Dec']); new.materials.clear()
    for m in old.materials: new.materials.append(m)
    for s, (lk, m) in zip(o.material_slots, slots):
        s.link = lk
        if lk == 'OBJECT': s.material = m
    print('baked', o.name, len(old.polygons), '->', len(new.polygons))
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
    if any(k in name for k in ('ct_', 'brain_', 'vitals', 'ecg', 'logo')): continue   # monitor graphics + logo: PNG as made
    w, h = im.size
    cast = any(name.startswith(k) or im.name.lower().startswith(k) for k in ('main', 'older', 'second'))
    cap = 2048 if (cast and (name.startswith('main') or im.name.lower().startswith('main'))) else 1024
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
