"""SneezeSpine v001 stage C: pack everything into the delivered .blend (factory-startup safe).
blender -b b.blend --python 03_package.py -- <pkg_dir> [vo.mp3]"""
import bpy, sys, os, re
a = sys.argv[sys.argv.index("--") + 1:]
pkg = a[0]; vo_src = a[1] if len(a) > 1 else None
sc = bpy.context.scene
name = "SneezeSpine_v003"
vo = os.path.join(pkg, name + "_VO.mp3")
if sc.sequence_editor:
    se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
    for s_ in list(strips):
        if s_.type == 'SOUND': s_.sound.filepath = vo
for o in list(bpy.data.objects):
    if o.name.startswith(("GP_", "TMP_")): bpy.data.objects.remove(o, do_unlink=True)
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
sc.render.filepath = "//render/" + name + "_####.png"; sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGB'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.fps, sc.render.fps_base = 60, 1.0
# render-time budget (<= 120 s per 1080x1920 frame on a 4-core CPU): adaptive samples with OIDN, short light paths
cy = sc.cycles
cy.samples = 9; cy.use_adaptive_sampling = True; cy.adaptive_threshold = 0.06; cy.adaptive_min_samples = 4   # the x-ray surgery frame measured 163 s at 12 spp / 10 transparent bounces
cy.max_bounces = 4; cy.diffuse_bounces = 2; cy.glossy_bounces = 2; cy.transmission_bounces = 4; cy.transparent_max_bounces = 5   # 5 = the fewest that still shows the spine through drape + gown + skin (4 blacks it out)
cy.caustics_reflective = False; cy.caustics_refractive = False
cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
sc.render.use_persistent_data = True
# maple leaf cut-out: the GLB's leaf colour map has NO alpha (white card around each leaf) -> leaves rendered as square cards.
# Its ORM map paints the background magenta (R=1) and the leaves cyan (R~0): alpha = R < 0.5 gives a crisp leaf cut-out.
if "M_MapleLeaf" in bpy.data.materials:
    lm = bpy.data.materials["M_MapleLeaf"]; lnt = lm.node_tree; lp = lnt.nodes["Principled BSDF"]
    orm = [n for n in lnt.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.name == "Image_7"][0]
    sep = lnt.nodes.new("ShaderNodeSeparateColor"); lnt.links.new(orm.outputs["Color"], sep.inputs["Color"])
    lt = lnt.nodes.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.5
    lnt.links.new(sep.outputs["Red"], lt.inputs[0]); lnt.links.new(lt.outputs[0], lp.inputs["Alpha"])
    try: lm.surface_render_method = 'DITHERED'
    except Exception: pass
# render budget: random-walk SSS on the maple leaves (seen through the bedroom window and in the park) doubled the frame time
if "M_Leaf" in bpy.data.materials:
    for n in bpy.data.materials["M_Leaf"].node_tree.nodes:
        if n.type == 'BSDF_PRINCIPLED': n.inputs["Subsurface Weight"].default_value = 0.0
sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; cy.texture_limit_render = '2048'
# v003: de-duplicate ONLY pixel-identical images (the old name+size key merged different GLB "Image_N" textures:
# the nightstand wood and the bench metal were swapped for an unused beige texture in v002)
import hashlib
def _pix_hash(i):
    if i.size[0] == 0: return None
    return (tuple(i.size), hashlib.md5(bytes(memoryview(__import__("array").array("f", i.pixels[:])))).hexdigest())
first = {}
for im in list(bpy.data.images):
    k = _pix_hash(im)
    if k is None: continue
    if k in first and first[k] != im:
        print("DEDUP identical", im.name, "->", first[k].name); im.user_remap(first[k]); bpy.data.images.remove(im)
    else:
        first.setdefault(k, im)
KEEP2K = ("young_caucasian_female_diffuse", "nora_tee_diffuse", "DaKrasFilms")
for im in bpy.data.images:
    if im.size[0] == 0: continue
    big = max(im.size)
    tgt = min(big, 2048) if any(k in im.name for k in KEEP2K) else min(big, 1024)
    if big > tgt:
        im.scale(int(im.size[0] * tgt / big), int(im.size[1] * tgt / big)); im.pack(); print("SHRUNK", im.name, tgt)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.file.pack_all()
for snd in bpy.data.sounds:
    if not snd.packed_file: snd.pack()
out = os.path.join(pkg, name + "_60fps.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
print("PACKED", out, os.path.getsize(out) // 1e6, "MB", "frames", sc.frame_start, sc.frame_end)
