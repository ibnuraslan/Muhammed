"""JungleSoldier v003: the 540x960 / 30 fps review render from the EXACT packaged file (local CPU, free).
blender --factory-startup -b JungleSoldier_v003_60fps.blend --python render540.py -- <out_dir> [first] [last]
Cycles 12 samples (fixed) + OIDN, CPU, every 2nd frame of the 60 fps film (1, 3, 5, ...), no stamp, PNG per frame.
Resumable: frames already on disk are skipped; each frame is written to a temp name and renamed when complete.
Assemble with render540_mux.sh (VO only, padded to the video length)."""
import bpy, sys, os, time
a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; os.makedirs(out, exist_ok=True)
sc = bpy.context.scene; r = sc.render; cy = sc.cycles
first = int(a[1]) if len(a) > 1 else sc.frame_start
last = int(a[2]) if len(a) > 2 else sc.frame_end
r.engine = 'CYCLES'; cy.device = 'CPU'
r.resolution_x, r.resolution_y, r.resolution_percentage = 540, 960, 100
cy.samples = 12; cy.use_adaptive_sampling = False
cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'
r.use_stamp = False; r.use_persistent_data = True
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
frames = [f for f in range(sc.frame_start, sc.frame_end + 1, 2) if first <= f <= last]
todo = [f for f in frames if not (os.path.exists(os.path.join(out, "f_%04d.png" % f)) and os.path.getsize(os.path.join(out, "f_%04d.png" % f)) > 0)]
print("R540 frames", len(frames), "todo", len(todo), flush=True)
t0 = time.time()
for i, f in enumerate(todo):
    sc.frame_set(f)
    tmp = os.path.join(out, "tmp_%04d.png" % f); fin = os.path.join(out, "f_%04d.png" % f)
    r.filepath = tmp; t = time.time()
    bpy.ops.render.render(write_still=True)
    os.replace(tmp, fin)
    el = time.time() - t0
    print("R540 frame %d done %.0fs  (%d/%d, eta %.0f min)" % (f, time.time() - t, i + 1, len(todo), el / (i + 1) * (len(todo) - i - 1) / 60), flush=True)
print("R540_DONE", out, flush=True)
