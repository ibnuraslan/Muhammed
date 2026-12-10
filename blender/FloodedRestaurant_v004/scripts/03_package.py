"""FloodedRestaurant v004 stage C: pack everything into the delivered .blend (factory-startup safe).
blender -b b.blend --python 03_package.py -- <pkg_dir> [vo.mp3]"""
import bpy, sys, os, re
a = sys.argv[sys.argv.index("--") + 1:]; pkg = a[0]; vo = a[1] if len(a) > 1 else None
sc = bpy.context.scene
name = "FloodedRestaurant_v004"
if vo:
    se = sc.sequence_editor or sc.sequence_editor_create(); strips = se.strips if hasattr(se, "strips") else se.sequences
    for s_ in list(strips):
        if s_.type == 'SOUND': strips.remove(s_)
    try: strips.new_sound("VO", vo, 1, 1)
    except Exception: se.sequences.new_sound("VO", vo, 1, 1)
for o in list(bpy.data.objects):
    if o.name.startswith(("GP_",)): bpy.data.objects.remove(o, do_unlink=True)
sc.render.filepath = "//render/" + name + "_####.png"; sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
cy = sc.cycles
cy.samples = 14; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.08; cy.adaptive_min_samples = 4
cy.max_bounces = 4; cy.diffuse_bounces = 1; cy.glossy_bounces = 1; cy.transmission_bounces = 4; cy.transparent_max_bounces = 8
cy.volume_step_rate = 4.0; cy.volume_max_steps = 64
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
# de-duplicate images ONLY when their pixel data is identical (never by name: different textures can share a base name)
import hashlib
def _pix_hash(im):
    try:
        if im.size[0] == 0: return None
        px = im.pixels[:]
        return hashlib.sha1(("%dx%dx%d|" % (im.size[0], im.size[1], im.channels)).encode() + bytes(bytearray(int(max(0.0, min(1.0, v)) * 255) for v in px))).hexdigest()
    except Exception:
        return None
first = {}
for im in list(bpy.data.images):
    h = _pix_hash(im)
    if h is None: continue
    if h in first:
        print("DEDUP", im.name, "->", first[h].name); im.user_remap(first[h]); bpy.data.images.remove(im)
    else:
        first[h] = im
for im in bpy.data.images:
    if im.size[0] == 0: continue
    big = max(im.size); tgt = min(big, 2048) if ("DaKras" in im.name or "middleage" in im.name) else min(big, 1024)
    if big > tgt: im.scale(int(im.size[0] * tgt / big), int(im.size[1] * tgt / big)); im.pack()
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.file.pack_all()
for snd in bpy.data.sounds:
    if not snd.packed_file: snd.pack()
out = os.path.join(pkg, name + "_60fps.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
print("PACKED", out, os.path.getsize(out) // 1e6, "MB")
