"""Package for RenderStreet: final render settings, textures recompressed (alpha maps keep PNG via Image.save), pack all,
compressed save.  blender -b film.blend --python package.py -- OUT.blend TMPDIR [VO.mp3]"""
import bpy, sys, os
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
OUT, TMP = a[0], a[1]; VO = a[2] if len(a) > 2 else None
os.makedirs(TMP, exist_ok=True)
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = 3374
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.use_persistent_data = True; r.use_compositing = True; r.compositor_device = 'CPU'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/ESC001_'; r.use_stamp = False
for n in sc.compositing_node_group.nodes:            # compositor sizes are in pixels: tuned at 1080 wide
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 5
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (3, 3)
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (4, 4)
if VO:
    if not sc.sequence_editor: sc.sequence_editor_create()
    try: sc.sequence_editor.strips.new_sound('VO', VO, 1, 1)
    except Exception as e: print('VO strip', e)
KEEP_HI = ('eastcoast_map', 'world_map', 'trailer_door', 'screen_', 'box_logo', 'ream_wrap', 'email_sheet')
EMB = [0]
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0 or im.size[0] == 0: continue
    name = (os.path.basename(im.filepath) or im.name).lower()
    if name.endswith('.hdr'): continue
    if name.endswith('.exr'):
        im.scale(1024, 1024 * im.size[1] // im.size[0])
    if any(k in name for k in ('book_', 'leaves', 'leaf')) and max(im.size) > 512:   # small cut-out props: 512 is plenty
        im.scale(512 * im.size[0] // max(im.size), 512 * im.size[1] // max(im.size))
    w, h = im.size
    cap = 2048 if (name.startswith('main_') or any(k in name for k in ('eastcoast_map', 'world_map'))) else (1024 if any(k in name for k in KEEP_HI) else 1024)
    if max(w, h) > cap: im.scale(cap * w // max(w, h), cap * h // max(w, h)); w, h = im.size
    if im.channels == 4:
        px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px)
        if px[3::4].min() < 0.98:           # real alpha: keep as packed PNG (leaf/cover cut-outs, capped at 512)
            if max(w, h) > 512: im.scale(512 * w // max(w, h), 512 * h // max(w, h))
            continue
    EMB[0] += 1; p = os.path.join(TMP, f'tx_{EMB[0]:03d}.jpg'); cs = im.colorspace_settings.name
    im.file_format = 'JPEG'
    try: im.save(filepath=p, quality=86 if any(k in name for k in KEEP_HI) else 80)
    except Exception as e: print('skip', im.name, e); continue
    new = bpy.data.images.load(p); new.colorspace_settings.name = cs; new.alpha_mode = 'NONE'
    im.user_remap(new); new.name = im.name + '_k'
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('PACKAGED', OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')
