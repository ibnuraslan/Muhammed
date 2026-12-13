"""FloatingCrosswalk v002: the director's 540x960 / 30 fps render (the render540 settings).
blender --factory-startup -b FloatingCrosswalk_v002_60fps.blend --python render540.py -- OUTDIR [budget_minutes]
Cycles 12 spp with OIDN on the CPU, no stamp, every 2nd frame from 1 to 2146 (1073 frames -> 30 fps). It is resumable:
frames already on disk are skipped, and it stops cleanly after the time budget so each run fits a 2 h job."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; budget = float(a[1]) * 60 if len(a) > 1 else 1e9
os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render; cy = sc.cycles
r.engine = 'CYCLES'; cy.device = 'CPU'
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
cy.samples = 12; cy.use_denoising = True
try: cy.denoiser = 'OPENIMAGEDENOISE'
except Exception: pass
r.use_stamp = False; r.use_persistent_data = True
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
t0 = time.time(); done = 0
for f in range(1, 2147, 2):
    path = os.path.join(out, "f_%04d.png" % f)
    if os.path.exists(path) and os.path.getsize(path) > 1000: continue
    if time.time() - t0 > budget: print("R540 budget reached", flush=True); break
    sc.frame_set(f); r.filepath = path; t = time.time()
    bpy.ops.render.render(write_still=True); done += 1
    print("R540", f, round(time.time() - t, 1), flush=True)
left = sum(1 for f in range(1, 2147, 2) if not os.path.exists(os.path.join(out, "f_%04d.png" % f)))
print("R540_DONE rendered", done, "remaining", left, flush=True)
