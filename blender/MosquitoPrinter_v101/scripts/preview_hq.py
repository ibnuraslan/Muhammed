"""Preview render for review/delivery: 540x960, every 2nd frame (30 fps), Cycles low samples + OIDN, persistent data.
blender -b FILM.blend --python preview_hq.py -- OUT_DIR [start] [end]"""
import bpy, sys, time
a = sys.argv[sys.argv.index("--") + 1:]
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = 6; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 5; sc.cycles.glossy_bounces = 2; sc.cycles.transmission_bounces = 4; sc.cycles.diffuse_bounces = 2
r.use_simplify = True; r.simplify_subdivision_render = 1
r.use_persistent_data = True
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
r.use_stamp = False
sc.frame_step = 2
if len(a) > 2:
    sc.frame_start, sc.frame_end = int(a[1]), int(a[2])
r.filepath = a[0].rstrip("/") + "/f_"
t = time.time(); bpy.ops.render.render(animation=True)
print("PREVIEW_HQ_DONE", a[0], "%.0fs" % (time.time() - t))
