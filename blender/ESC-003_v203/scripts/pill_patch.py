"""Render the counter pill alone (transparent film, everything else hidden) for preview frames A..B, to composite over frames
rendered before a pill-text fix. The pill is camera-parented, emission-only and constant in screen space, so the patch matches.
blender -b --factory-startup PACKED.blend --python pill_patch.py -- OUTDIR A B"""
import bpy, sys, os
a = sys.argv[sys.argv.index('--') + 1:]; out, f0, f1 = a[0], int(a[1]), int(a[2]); os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render; c = sc.cycles
r.resolution_x, r.resolution_y = 540, 960; r.film_transparent = True; r.use_compositing = False; r.use_motion_blur = False
c.samples = 2; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.denoising_prefilter = 'FAST'; c.use_adaptive_sampling = False
keep = {o.name for o in bpy.data.objects if o.name in ('Pill', 'PillBack', 'PillText', 'FilmCam')}
for o in bpy.data.objects:
    if o.name not in keep and o.type not in ('CAMERA',):
        o.animation_data_clear() if (o.animation_data and o.name not in keep) else None
        o.hide_render = True
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'
for f in range(f0, f1 + 1):
    if f % 2 == 0: continue
    sc.frame_set(f); r.filepath = f'{out}/p_{f:04d}.png'; bpy.ops.render.render(write_still=True)
print('PILL_DONE')
