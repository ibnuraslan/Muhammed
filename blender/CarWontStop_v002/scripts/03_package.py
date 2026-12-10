"""CarWontStop v002 stage C: pack everything into the delivered .blend (factory-startup safe).
blender -b b.blend --python 03_package.py -- <pkg_dir>"""
import bpy, sys, os, re
pkg = sys.argv[sys.argv.index("--") + 1]
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(os.path.join(HERE, "timing.py")).read())
sc = bpy.context.scene
name = "CarWontStop_v002"
vo = os.path.join(pkg, name + "_VO.mp3")
se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
for s_ in list(strips):
    if s_.type == 'SOUND': s_.sound.filepath = vo
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
sc.render.filepath = "//render/" + name + "_####.png"; sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
sc.frame_start, sc.frame_end = 1, FRAME_END
cy = sc.cycles
cy.samples = 16; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.05; cy.adaptive_min_samples = 4
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
# de-dup ONLY byte-identical images (same size, channels and pixel hash). The v001 name-based de-dup merged different
# GLB textures that share a base name ("Image_5" / "Image_5.001"), which swapped textures on the traffic.
import hashlib, numpy as np
def pix_key(im):
    n = im.size[0] * im.size[1] * im.channels
    if n == 0: return None
    a = np.empty(n, dtype=np.float32); im.pixels.foreach_get(a)
    return (tuple(im.size), im.channels, hashlib.md5(a.tobytes()).hexdigest())
first = {}; merged = []
for im in list(bpy.data.images):
    if im.type != 'IMAGE': continue
    k = pix_key(im)
    if k is None: continue
    if k in first:
        merged.append((im.name, first[k].name)); im.user_remap(first[k]); bpy.data.images.remove(im)
    else:
        first[k] = im
print("DEDUP identical-pixel merges", merged)
for im in bpy.data.images:
    if im.size[0] == 0: continue
    big = max(im.size); tgt = min(big, 2048) if "DaKras" in im.name or "sign" in im.name else min(big, 1024)
    if big > tgt:
        im.scale(int(im.size[0] * tgt / big), int(im.size[1] * tgt / big)); im.pack(); print("SHRUNK", im.name, tgt)
# templates of the traffic pack that never render
for o in list(bpy.data.objects):
    if o.name.startswith("TPL_") and o.hide_render and not o.users_collection: bpy.data.objects.remove(o, do_unlink=True)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.file.pack_all()
for snd in bpy.data.sounds:
    if not snd.packed_file: snd.pack()
for t in list(bpy.data.texts): bpy.data.texts.remove(t)
out = os.path.join(pkg, name + "_60fps.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
print("PACKED", out, os.path.getsize(out) // 1e6, "MB")
