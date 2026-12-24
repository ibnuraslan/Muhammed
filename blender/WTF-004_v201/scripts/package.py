"""(from C27 via C25 CantBlink, adapted for WTF-004) Package for RenderStreet: final render settings, recompress big non-alpha textures to JPEG (alpha maps stay PNG, saved
with Image.save so alpha survives), decimate the bark-debris scatter meshes, pack everything, compressed save.
blender -b film.blend --python package.py -- OUT.blend VO.mp3 TMPDIR"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
OUT, VO, TMP = a[0], a[1], a[2]
os.makedirs(TMP, exist_ok=True)
sc = bpy.context.scene; r = sc.render
# ---- final settings (SETTINGS.md mirrors these)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = 2010
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 16
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.use_persistent_data = True; r.use_compositing = True; r.compositor_device = 'CPU'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/WTF-004_'
r.use_stamp = False
# compositor sizes are in pixels: the film was tuned at 1080 wide
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 5
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (3, 3)
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (4, 4)
# ---- VO in the sequencer (sound only, for sync reference): film.py already added it; re-point it to the package copy
if not sc.sequence_editor: sc.sequence_editor_create()
se = sc.sequence_editor
strips = list(getattr(se, 'strips_all', None) or getattr(se, 'sequences_all', []))
if not strips:
    try: se.strips.new_sound('VO', VO, 1, 1)
    except Exception as e: print('VO strip', e)
else:
    for st in strips:
        if st.type == 'SOUND': st.sound.filepath = VO
# ---- size budget (<95 MB): drop the unused scrub-cap shell, HDRI + non-character textures above 1K -> 1K
cap = bpy.data.objects.get('Main_ScrubCap')
if cap: bpy.data.objects.remove(cap, do_unlink=True)
for im in list(bpy.data.images):
    if im.size[0] * im.size[1] == 0 or im.name.startswith(('Main_', 'Woman_')): continue
    if im.name.endswith('.hdr') or im.filepath.endswith('.hdr'):
        if im.size[0] > 1024:
            im.scale(1024, 512); p = os.path.join(TMP, os.path.splitext(os.path.basename(im.filepath) or im.name)[0] + '_1k.hdr'); im.file_format = 'HDR'; im.save(filepath=p)
            new = bpy.data.images.load(p); im.user_remap(new); new.name = im.name + '_1k'
        continue
    nm_ = im.name.lower()
    if any(k in nm_ for k in ('post_', 'sticker', 'diag_', 'keyboard', 'eyechart', 'vitals', 'kid', 'whisper', 'paper', 'bubble')): continue
    big_surface = any(k in nm_ for k in ('terrazzo', 'plaster', 'tiles', 'wood_floor', 'oak_wood'))
    cap_ = 1024 if big_surface else 512      # small props are small on screen
    if max(im.size) > cap_:
        w, h = im.size; f_ = cap_ / max(w, h); im.scale(max(1, int(w * f_)), max(1, int(h * f_)))
        alpha_ = any(k in nm_ for k in ('opacity', 'alpha', 'logo')) or (im.alpha_mode != 'NONE' and im.depth in (32, 64, 128) and nm_.endswith('.png') and 'opacity' in nm_)
        cs = im.colorspace_settings.name
        base_ = os.path.splitext(os.path.basename(im.filepath) or im.name)[0] + '_%d' % cap_
        p = os.path.join(TMP, base_ + ('.png' if alpha_ else '.jpg'))
        im.file_format = 'PNG' if alpha_ else 'JPEG'; im.save(filepath=p, quality=88) if not alpha_ else im.save(filepath=p)
        new = bpy.data.images.load(p); new.colorspace_settings.name = cs
        if not alpha_: new.alpha_mode = 'NONE'
        im.user_remap(new); new.name = im.name + '_s'
# ---- textures
seen = {}
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0: continue
    key = os.path.basename(im.filepath).replace('.001', '')
    # embedded (GLB/Collada) images have no file name: never merge them (that swapped the bedroom textures)
    if key and key in seen and seen[key].size[:] == im.size[:]:
        im.user_remap(seen[key]); continue
    if key: seen[key] = im
    name = os.path.basename(im.filepath) or im.name
    is_hdr = name.lower().endswith('.hdr')
    has_alpha = 'alpha' in name.lower() or (im.depth in (32, 64, 128) and im.alpha_mode != 'NONE' and name.lower().endswith('.png') and
                                            any(k in name.lower() for k in ('kid', 'whisper', 'sticker', 'bubble', 'logo', 'alpha', 'opacity')))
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
