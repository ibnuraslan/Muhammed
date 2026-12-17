"""v102 client preview: EVERY frame (60 fps, frame_step 1), 540x960, Cycles + OIDN, no stamp, no motion blur.
   blender -b EagleBeak_v102_60fps.blend --python preview_v102.py -- OUT_DIR [start end]"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = int(os.environ.get("SPP", "6")); sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
r.use_motion_blur = False; r.use_persistent_data = os.environ.get("PERSIST", "0") == "1"
c = sc.cycles
c.max_bounces = int(os.environ.get("BOUNCES", "4")); c.diffuse_bounces = 2; c.glossy_bounces = 2
c.transmission_bounces = 4; c.transparent_max_bounces = 8; c.volume_bounces = 0
c.use_adaptive_sampling = True; c.adaptive_threshold = 0.05
c.use_light_tree = True
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 92
r.use_stamp = False; r.use_stamp_frame = False
sc.frame_step = 1
if len(a) > 2: sc.frame_start, sc.frame_end = int(a[1]), int(a[2])
r.filepath = out.rstrip("/") + "/f_"
r.use_overwrite = False; r.use_placeholder = True
t = time.time(); bpy.ops.render.render(animation=True)
print("PREVIEW_DONE", sc.frame_start, sc.frame_end, "%.0fs" % (time.time() - t))
