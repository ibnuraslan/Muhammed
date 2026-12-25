"""Render check (PRODUCTION_RULES zero-error checks): 3 frames at FULL settings (1080x1920, 64 spp adaptive, OIDN) from the packed file.
blender -b --factory-startup WTF007_v201_60fps.blend --python render_check.py -- OUTDIR F1,F2,F3"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index('--') + 1:]; out = a[0]; fr = [int(x) for x in a[1].split(',')]
os.makedirs(out, exist_ok=True); sc = bpy.context.scene; r = sc.render
r.image_settings.file_format = 'PNG'
for f in fr:
    sc.frame_set(f); r.filepath = f'{out}/full_{f:04d}.png'; t = time.time(); bpy.ops.render.render(write_still=True)
    print(f'FULLFRAME {f} {time.time() - t:.1f}s {r.resolution_x}x{r.resolution_y} spp {sc.cycles.samples}', flush=True)
