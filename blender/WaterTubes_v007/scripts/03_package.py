"""WaterTubes v007 stage C: render settings + pack everything into the delivered .blend (factory-startup safe).
blender -b b.blend --python 03_package.py -- <pkg_dir>"""
import bpy, sys, os, re
pkg = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
name = "WaterTubes_v007"
vo = os.path.join(pkg, name + "_VO.mp3")
se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
for s_ in list(strips):
    if s_.type == 'SOUND':
        s_.sound.filepath = vo
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
r = sc.render
r.engine = 'CYCLES'
r.filepath = "//render/" + name + "_####.png"; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps, r.fps_base = 60, 1.0
sc.frame_start, sc.frame_end = 1, 1769
r.use_motion_blur = False
c = sc.cycles
c.device = 'CPU'
c.samples = 24; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.05; c.adaptive_min_samples = 8
c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
try:
    c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
except Exception: pass
c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 2; c.transmission_bounces = 4; c.transparent_max_bounces = 12
c.volume_bounces = 0; c.caustics_reflective = False; c.caustics_refractive = False
c.sample_clamp_indirect = 6.0
r.use_persistent_data = True
r.use_simplify = True; r.simplify_subdivision_render = 2; c.texture_limit_render = '2048'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.2
sc.camera = bpy.data.objects["CAM_Film"]
sc.timeline_markers.clear()
# de-duplicate images appended twice (same file)
first = {}
for im in list(bpy.data.images):
    key = re.sub(r"\.\d{3}$", "", im.name)
    if key in first and im.size[:] == first[key].size[:] and im.filepath == first[key].filepath:
        im.user_remap(first[key]); bpy.data.images.remove(im)
    else:
        first.setdefault(key, im)
# texture budget (file < 95 MB): hero face/hair/jacket stay 2K; everything else 1K or less
def tgt_size(n):
    if n.startswith(("middleage_lightskinned_male_diffuse", "hero_jacket_diffuse")): return 2048
    if n.startswith(("teeth", "sss", "tongue")): return 512
    return 1024
for im in bpy.data.images:
    if im.size[0] == 0 or im.name.endswith(".hdr"): continue
    big = max(im.size); t = tgt_size(im.name)
    if big > t:
        im.scale(int(im.size[0] * t / big), int(im.size[1] * t / big)); im.pack()
        print("SHRUNK", im.name, t)
bpy.ops.outliner.orphans_purge(do_local_ids=True, do_linked_ids=True, do_recursive=True)
bpy.ops.file.pack_all()
for snd in bpy.data.sounds:
    if not snd.packed_file: snd.pack()
out = os.path.join(pkg, name + "_60fps.blend")
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
print("PACKED", out, os.path.getsize(out) // 1e6, "MB")
