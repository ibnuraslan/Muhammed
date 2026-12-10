"""MeteorDagger v001 stage C: pack everything into the delivered .blend (factory-startup safe).
blender -b final.blend --python 03_package.py -- <pkg_dir>"""
import bpy, sys, os, re, hashlib
pkg = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; name = "MeteorDagger_v001"
vo = os.path.join(pkg, name + "_VO.mp3")
se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
for s_ in list(strips):
    if s_.type == 'SOUND': s_.sound.filepath = vo
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
sc.render.filepath = "//render/" + name + "_####.png"; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
sc.frame_start, sc.frame_end = 1, 2010
cy = sc.cycles
cy.samples = 12; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.08; cy.adaptive_min_samples = 6
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 8
cy.volume_bounces = 0; cy.volume_step_rate = 4.0; cy.volume_max_steps = 256; cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.render.use_persistent_data = True
# render budget: the impact plume is the heaviest shot; cheaper noise and no volume shadow rays
vp_ = bpy.data.objects.get("V_DustVolume")
if vp_:
    vp_.visible_shadow = False
    for n_ in vp_.active_material.node_tree.nodes:
        if n_.type == 'TEX_NOISE': n_.inputs["Detail"].default_value = 3
first = {}
for im in list(bpy.data.images):
    # same CONTENT only (glb textures share generic names like Image_0): packed bytes hash, else the resolved file path
    if im.packed_file: sig = hashlib.md5(im.packed_file.data).hexdigest()
    elif im.filepath: sig = os.path.realpath(bpy.path.abspath(im.filepath))
    else: continue
    key = (re.sub(r"\.\d{3}$", "", im.name), sig)
    if key in first and im.size[:] == first[key].size[:]:
        im.user_remap(first[key]); bpy.data.images.remove(im)
    else: first.setdefault(key, im)
for im in bpy.data.images:
    if im.size[0] == 0: continue
    big = max(im.size); hero = ("tomb_wall" in im.name or "DaKras" in im.name or ("diffuse" in im.name and "skin" in im.name))
    tgt = min(big, 2048 if hero else (512 if "_disp_" in im.name else 1024))   # repo file limit is 100 MB
    if big > tgt: im.scale(int(im.size[0] * tgt / big), int(im.size[1] * tgt / big)); im.pack(); print("SHRUNK", im.name, tgt)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.file.pack_all()
for snd in bpy.data.sounds:
    if not snd.packed_file: snd.pack()
for t in list(bpy.data.texts): bpy.data.texts.remove(t)
out = os.path.join(pkg, name + "_60fps.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
print("PACKED", out, os.path.getsize(out) // 1e6, "MB")
