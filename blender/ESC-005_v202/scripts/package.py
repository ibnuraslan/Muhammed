"""ESC-005 package for RenderStreet / split rendering: final farm settings, textures capped (characters 2048, everything else
1024, HDRI 2k kept), JPEG for non-alpha maps (alpha maps re-saved with Image.save so alpha survives), unused data purged,
everything packed, compressed save.  blender -b film_vo.blend --python package.py -- OUT.blend TMPDIR"""
import bpy, sys, os
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
OUT, TMP = a[0], a[1]
os.makedirs(TMP, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 12
r.use_simplify = True; sc.cycles.texture_limit_render = '2048'
r.use_motion_blur = False; r.use_persistent_data = True; r.use_compositing = True; r.compositor_device = 'CPU'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/ESC005_'
r.use_stamp = False
# ---- slim: identical meshes shared, colour variants as OBJECT-linked materials (crowd variants + duplicate walker rigs)
def share(objs):
    base = objs[0]
    for o in objs[1:]:
        if o.data == base.data or len(o.data.vertices) != len(base.data.vertices): continue
        mats = [sl.material for sl in o.material_slots]
        old = o.data; o.data = base.data
        for i, m in enumerate(mats):
            if i < len(o.material_slots):
                o.material_slots[i].link = 'OBJECT'; o.material_slots[i].material = m
        if old.users == 0: bpy.data.meshes.remove(old)
groups = {}
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    n = o.name
    if n.startswith('Crowd_'):            # Crowd_<Char>_<pose><colour>
        groups.setdefault(('crowd', n.split('_')[1], n.split('_')[2][0]), []).append(o)
    elif n.startswith('Far_'):
        groups.setdefault(('far', n.split('_')[1]), []).append(o)
    else:
        for ch in ('Woman', 'Second', 'Older'):
            if n.startswith(ch + '_') and o.parent and o.parent.type == 'ARMATURE':
                groups.setdefault(('rig', n.split('.')[0]), []).append(o)
for k, objs in groups.items():
    objs.sort(key=lambda o: o.name); share(objs)
print('SHARED groups', len(groups))
EMB = [0]
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0 or im.size[0] == 0: continue
    name = (os.path.basename(im.filepath) or im.name).lower()
    if name.endswith('.hdr') or name.endswith('.exr'): continue
    w, h = im.size
    cap = 2048 if any(k in im.name.lower() for k in ('main_', 'woman', 'older', 'second')) else 1024
    if 'gen' in name and name.endswith('.png'): cap = 1024
    if max(w, h) > cap: im.scale(cap * w // max(w, h), cap * h // max(w, h)); w, h = im.size
    alpha = False
    if im.channels == 4:
        px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); alpha = px[3::4].min() < 0.98
    EMB[0] += 1; cs = im.colorspace_settings.name
    if alpha:
        p = os.path.join(TMP, f'tex_{EMB[0]:04d}.png'); im.file_format = 'PNG'
        try: im.save(filepath=p)
        except Exception as e: print('skip', im.name, e); continue
    else:
        p = os.path.join(TMP, f'tex_{EMB[0]:04d}.jpg'); im.file_format = 'JPEG'
        try: im.save(filepath=p, quality=88)
        except Exception as e: print('skip', im.name, e); continue
    new = bpy.data.images.load(p); new.colorspace_settings.name = cs
    if not alpha: new.alpha_mode = 'NONE'
    im.user_remap(new); nm = im.name; bpy.data.images.remove(im); new.name = nm
for _ in range(3): bpy.data.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('PACKAGED', OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB', 'frames', sc.frame_start, sc.frame_end)
