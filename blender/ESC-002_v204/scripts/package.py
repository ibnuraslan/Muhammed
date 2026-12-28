"""(from C27/C32, adapted for ESC-002) Package for RenderStreet: final render settings, recompress big non-alpha textures to JPEG (alpha maps stay PNG, saved
with Image.save so alpha survives), decimate the bark-debris scatter meshes, pack everything, compressed save.
blender -b film.blend --python package.py -- OUT.blend VO.mp3 TMPDIR"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]
OUT, VO, TMP = a[0], a[1], a[2]
os.makedirs(TMP, exist_ok=True)
sc = bpy.context.scene; r = sc.render
# ---- final settings (SETTINGS.md mirrors these)
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1   # frame_end comes from the VO retime (SETTINGS.md)
r.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 16
r.use_motion_blur = True; r.motion_blur_shutter = 0.5
r.use_persistent_data = True; r.use_compositing = True; r.compositor_device = 'CPU'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '8'
r.filepath = '//render/ESC002_'
r.use_stamp = False
# compositor sizes are in pixels: the film was tuned at 1080 wide
for n in sc.compositing_node_group.nodes:
    if n.name.startswith('DIL_'): n.inputs['Size'].default_value = 5
    if n.name.startswith('BLR_'): n.inputs['Size'].default_value = (3, 3)
    if n.name.startswith('MBL_'): n.inputs['Size'].default_value = (4, 4)
# ---- VO in the sequencer (sound only, for sync reference): exactly one strip
if not sc.sequence_editor: sc.sequence_editor_create()
se = sc.sequence_editor
try:
    strips = list(se.strips_all)
except Exception:
    strips = list(se.sequences_all)
if not any(st.type == 'SOUND' for st in strips):
    try: se.strips.new_sound('VO', VO, 1, 1)
    except Exception as e: print('VO strip', e)
for snd in list(bpy.data.sounds):
    if snd.users == 0: bpy.data.sounds.remove(snd)
# ---- the developer is only ever a forearm + hand: drop his hidden meshes and his face shape keys
dev = bpy.data.collections.get('Developer')
if dev:
    for o in list(dev.objects):
        if o.type == 'MESH' and any(k in o.name for k in ('Hair', 'Eye', 'Teeth', 'Tongue', 'MouthBag', 'Trousers', 'Footwear', 'Shirt')):
            bpy.data.objects.remove(o, do_unlink=True)
        elif o.type == 'MESH' and o.data.shape_keys:
            o.shape_key_clear()
# ---- heavy far meshes: decimate (machines and traffic cars are never seen closer than a few metres)
import bmesh
for me in [m for m in bpy.data.meshes if len(m.vertices) > 25000 and not m.name.startswith('Main_')]:
    tmp = bpy.data.objects.new('dec_tmp', me); sc.collection.objects.link(tmp)
    d = tmp.modifiers.new('Dec', 'DECIMATE'); d.ratio = 0.4 if len(me.vertices) > 60000 else 0.6
    dg = bpy.context.evaluated_depsgraph_get(); new = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
    n0 = len(me.vertices); me.clear_geometry(); bm = bmesh.new(); bm.from_mesh(new); bm.to_mesh(me); bm.free(); bpy.data.meshes.remove(new)
    bpy.data.objects.remove(tmp); print('decimated', me.name, n0, '->', len(me.vertices))
# ---- textures: dedupe, cap at 2048 (character) / 1024 (props, sets), JPEG q88 except HDRIs and alpha cut-outs
seen = {}
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0 or not im.filepath: continue      # embedded GLB images have no path: never dedupe by name
    key = os.path.basename(im.filepath).replace('.001', '').replace('_j', '')
    if key in seen and tuple(seen[key].size) == tuple(im.size):
        im.user_remap(seen[key]); continue
    seen[key] = im
for im in list(bpy.data.images):
    if im.source != 'FILE' or im.users == 0 or im.size[0] == 0: continue
    name = (os.path.basename(im.filepath) or im.name).lower()
    if not im.filepath:          # embedded GLB textures: unique file names (never matched by name), JPEG unless alpha is used
        w, h = im.size
        if max(w, h) > 1024: im.scale(1024 * w // max(w, h), 1024 * h // max(w, h)); w, h = im.size
        import numpy as np
        if im.channels == 4:
            px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px)
            if px[3::4].min() < 0.98: continue
        EMB = globals().setdefault('EMB', [0]); EMB[0] += 1
        p = os.path.join(TMP, f'emb_{EMB[0]:03d}.jpg'); cs = im.colorspace_settings.name
        im.file_format = 'JPEG'
        try: im.save(filepath=p, quality=82)
        except Exception as e: print('skip', im.name, e); continue
        new = bpy.data.images.load(p); new.colorspace_settings.name = cs; new.alpha_mode = 'NONE'
        im.user_remap(new); new.name = im.name + '_k'
        continue
    if 'qwantani_dusk' in name and im.size[0] > 1024:      # night sky: blurred behind the streaks, 1k is enough
        im.scale(1024, 512); continue
    if name.endswith('.hdr') or name.endswith('.exr') and 'nor' not in name and 'rough' not in name and 'disp' not in name: continue
    if os.sep + 'labels' + os.sep in bpy.path.abspath(im.filepath): continue   # compositor number labels: RGBA, keep as PNG
    alpha = any(k in name for k in ('leaf', 'leaves', 'logo'))
    if alpha and max(im.size) > 512: im.scale(512, 512) or (im.alpha_mode != 'NONE' and im.depth in (32, 64, 128) and 'cheque' in name)
    if 'cheque' in name or 'photo' in name: continue
    w, h = im.size; cap = 2048 if (name.startswith('main_') or 'earth' in name or 'stars' in name) else (1024 if 'cart_tex' in name else 640)
    if max(w, h) > cap: im.scale(cap * w // max(w, h), cap * h // max(w, h))
    if alpha: continue
    p = os.path.join(TMP, os.path.splitext(os.path.basename(im.filepath) or im.name)[0] + '_pk.jpg')
    cs = im.colorspace_settings.name
    im.file_format = 'JPEG'
    try: im.save(filepath=p, quality=74)
    except Exception as e: print('skip', im.name, e); continue
    new = bpy.data.images.load(p); new.colorspace_settings.name = cs; new.alpha_mode = 'NONE'
    im.user_remap(new); new.name = im.name + '_k'
for im in list(bpy.data.images):
    if im.users == 0: bpy.data.images.remove(im)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.file.pack_all()
try: sc.sequence_editor.strips_all
except Exception: pass
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('PACKAGED', OUT, round(os.path.getsize(OUT) / 1e6, 1), 'MB')
