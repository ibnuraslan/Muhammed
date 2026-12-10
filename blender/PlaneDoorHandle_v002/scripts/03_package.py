"""C07 PlaneDoorHandle v002 stage C: pack everything into the delivered .blend (factory-startup safe).
blender -b anim.blend --python 03_package.py -- <pkg_dir> [vo.mp3]"""
import bpy, sys, os, re
a = sys.argv[sys.argv.index("--") + 1:]
pkg = a[0]; VO = a[1] if len(a) > 1 else None
sc = bpy.context.scene
name = "PlaneDoorHandle_v002"
if VO:
    se = sc.sequence_editor
    if se:
        strips = se.strips if hasattr(se, "strips") else se.sequences
        for s_ in list(strips):                       # exactly one VO strip: the client VO at frame 1 (the base set carried its own)
            if s_.type == 'SOUND': strips.remove(s_)
    else:
        se = sc.sequence_editor_create(); strips = se.strips if hasattr(se, "strips") else se.sequences
    for snd in list(bpy.data.sounds):
        if snd.users == 0: bpy.data.sounds.remove(snd)
    vo_ = strips.new_sound("VO", VO, 1, 1); vo_.sound.pack()
# delete what never renders: hidden helpers and the parked prototypes
for o in list(bpy.data.objects):
    if o.name in ("RWY_LightProto", "FX_ForearmGripHelper"): continue      # the light mesh is instanced; the helper drives a hold
    if o.hide_render and not (o.animation_data and o.animation_data.action) and o.type == 'MESH' and o.name.startswith(("ENGINE", "PYLON", "CK_Door")):
        bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
sc.render.filepath = "//render/" + name + "_####.png"; sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
sc.render.compositor_device = 'CPU'; sc.render.use_compositing = True
sc.render.use_border = False; sc.render.use_stamp = False
c = sc.cycles
c.samples, c.use_adaptive_sampling, c.adaptive_threshold = 10, True, 0.12      # <= 120 s/frame on 4 CPU cores (render check)
c.use_denoising, c.denoiser = True, 'OPENIMAGEDENOISE'
c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = 3, 1, 1, 3, 8
c.caustics_reflective = c.caustics_refractive = False
sc.render.use_persistent_data = True
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2
# de-duplicate images ONLY when their pixels are identical (a name-based de-dup merged different GLB textures that share a
# name, e.g. Image_0 / Image_0.001, and swapped textures in the packed file)
import hashlib
import numpy as np
first = {}; merged = 0
for im in list(bpy.data.images):
    if im.size[0] == 0 or im.source not in ('FILE', 'GENERATED'): continue
    try:
        buf = np.empty(im.size[0] * im.size[1] * im.channels, dtype=np.float32); im.pixels.foreach_get(buf)
    except Exception:
        continue
    key = (tuple(im.size[:]), im.channels, hashlib.sha1(buf.tobytes()).hexdigest())
    if key in first and first[key] is not im:
        im.user_remap(first[key]); bpy.data.images.remove(im); merged += 1
    else:
        first.setdefault(key, im)
print("IMAGES merged (identical pixels):", merged)
def imgs_of(prefixes):
    out = set()
    for o in bpy.data.objects:
        if o.type == 'MESH' and o.name.startswith(prefixes):
            for m in o.data.materials:
                if m and m.use_nodes:
                    for n in m.node_tree.nodes:
                        if n.type == 'TEX_IMAGE' and n.image: out.add(n.image.name)
    return out
hero_imgs = imgs_of(("HERO.", "PAX4.", "CAPT."))
pax_imgs = imgs_of(("PAX1.", "PAX2.", "PAX3.", "PAX5.", "PAX6.", "PAX7.", "PAX8.", "PAX9.", "PAX10.", "FO."))
for im in bpy.data.images:
    if im.size[0] == 0: continue
    big = max(im.size)
    keep = im.name in hero_imgs or "logo" in im.name.lower() or "eyebrow" in im.name or "eyelash" in im.name
    tgt = 2048 if keep else (1024 if im.name in pax_imgs else 1024)
    if "teeth" in im.name or "tongue" in im.name or "_ao" in im.name: tgt = 512
    if big > tgt:
        im.scale(int(im.size[0] * tgt / big), int(im.size[1] * tgt / big)); im.pack()
        print("SHRUNK", im.name, tgt)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.file.pack_all()
for snd in bpy.data.sounds:
    if not snd.packed_file: snd.pack()
out = os.path.join(pkg, name + "_60fps.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
print("PACKED", out, os.path.getsize(out) // 1e6, "MB")
