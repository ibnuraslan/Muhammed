"""preview renderer: 540x960, every 2nd frame (30 fps), Cycles low spp + OIDN, persistent data, frame number burned in.
blender -b film.blend --python prev.py -- OUTDIR START END [spp=8]"""
import bpy, sys, time
a = sys.argv[sys.argv.index('--')+1:]; out = a[0]; f0, f1 = int(a[1]), int(a[2]); spp = int(a[3]) if len(a) > 3 else 8
sc = bpy.context.scene; r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
sc.cycles.samples = spp; sc.cycles.use_adaptive_sampling = False; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
r.use_persistent_data = True; r.use_motion_blur = False
r.use_simplify = True; r.simplify_subdivision_render = 0
sc.cycles.max_bounces = 3; sc.cycles.diffuse_bounces = 2; sc.cycles.glossy_bounces = 2
r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 90
r.use_stamp = False
for k in ("date", "time", "render_time", "camera", "lens", "scene", "filename", "memory", "hostname", "marker", "sequencer_strip", "note", "frame_range"):
    if hasattr(r, "use_stamp_" + k): setattr(r, "use_stamp_" + k, False)
r.use_stamp_frame = True; r.stamp_font_size = 14
sc.frame_start, sc.frame_end, sc.frame_step = f0, f1, 2
r.filepath = out.rstrip('/') + '/f_'
t = time.time(); bpy.ops.render.render(animation=True); print('PREV_DONE', f0, f1, '%.0fs' % (time.time()-t))
