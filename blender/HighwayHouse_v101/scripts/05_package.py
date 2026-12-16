"""Package the farm file: final render settings, VO+SFX sound strip, every image packed, compressed save.
blender -b anim.blend --python 05_package.py -- MIX.mp3 OUT.blend [max_tex=2048]"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--')+1:]; MIX, OUT = a[0], a[1]; MAXT = int(a[2]) if len(a) > 2 else 2048
sc = bpy.context.scene; r = sc.render
sc.frame_start, sc.frame_end, sc.frame_step = 1, 2543, 1
r.fps = 60; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.engine = 'CYCLES'; sc.cycles.samples = 128; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
r.use_motion_blur = True; r.motion_blur_shutter = 0.4
r.use_persistent_data = False; r.use_simplify = False; r.use_stamp = False
r.image_settings.file_format = 'PNG'; r.filepath = '//render/HighwayHouse_v101_####'
r.use_compositing = False; r.use_sequencer = False   # audio strip is for reference/sync; frames render from the cameras
# sound strip (VO + SFX), frame 1
if not sc.sequence_editor: sc.sequence_editor_create()
se = sc.sequence_editor
strips = se.strips if hasattr(se, 'strips') else se.sequences
for s in list(strips): strips.remove(s)
snd = strips.new_sound('VO_SFX', MIX, channel=1, frame_start=1)
# compact textures: EXR -> 8-bit PNG; images with no real alpha -> JPEG q90 (Image.save keeps alpha where it matters)
import numpy as np, tempfile
TMP = tempfile.mkdtemp()
for i, im in enumerate(list(bpy.data.images)):
    if im.source != 'FILE' or im.size[0] == 0: continue
    if im.name in ('cheque.png',) or 'logo' in im.name.lower(): continue
    try:
        px = np.empty(im.size[0]*im.size[1]*4, dtype=np.float32); im.pixels.foreach_get(px)
    except Exception as e:
        print('SKIP', im.name, e); continue
    has_alpha = im.channels == 4 and px[3::4].min() < 0.99
    fmt = 'PNG' if has_alpha else 'JPEG'
    ext = '.png' if has_alpha else '.jpg'
    if im.size[0] > MAXT:
        f = MAXT/im.size[0]; im.scale(int(im.size[0]*f), int(im.size[1]*f))
    cs = im.colorspace_settings.name
    path = os.path.join(TMP, f'img{i}{ext}')
    sc.render.image_settings.quality = 90
    im.file_format = fmt; im.filepath_raw = path
    try:
        im.save(filepath=path, quality=90) if fmt == 'JPEG' else im.save(filepath=path)
    except TypeError:
        im.save()
    new = bpy.data.images.load(path); new.colorspace_settings.name = cs
    if im.alpha_mode: new.alpha_mode = im.alpha_mode
    im.user_remap(new); new.pack(); nm = im.name; bpy.data.images.remove(im); new.name = nm
bpy.ops.file.pack_all()
for s in bpy.data.sounds:
    if not s.packed_file: s.pack()
# drop unused data
bpy.data.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True, relative_remap=True)
missing = [im.name for im in bpy.data.images if im.source == 'FILE' and not im.packed_file]
print('PACKAGE_OK', OUT, 'unpacked images:', missing)
