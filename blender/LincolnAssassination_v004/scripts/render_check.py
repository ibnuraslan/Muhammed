"""Render check on the exact delivered file:
   blender --factory-startup -b pkg.blend --python render_check.py -- outdir f1,f2,...
Renders full-res frames with the file's own settings on 4 threads, times each, and scans the image for
missing-texture pink (magenta) pixels and all-black frames."""
import bpy, sys, time, json
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; frames = [int(x) for x in a[1].split(",")]
sc = bpy.context.scene; r = sc.render
r.threads_mode = 'FIXED'; r.threads = 4
print("SETTINGS", r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps, sc.render.engine,
      sc.cycles.device, sc.cycles.samples, sc.frame_start, sc.frame_end, sc.camera.name)
missing = [i.name for i in bpy.data.images if i.source == 'FILE' and not i.packed_file]
print("UNPACKED_IMAGES", missing)
res = []
for f in frames:
    sc.frame_set(f)
    r.filepath = "%s/rc_%04d.png" % (out, f)
    t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    img = bpy.data.images.load(r.filepath); px = np.array(img.pixels[:]).reshape(-1, 4)[:, :3]
    pink = int(((px[:, 0] > 0.8) & (px[:, 1] < 0.15) & (px[:, 2] > 0.8)).sum())
    mean = float(px.mean()); bpy.data.images.remove(img)
    res.append(dict(frame=f, sec=round(dt, 1), pink_px=pink, mean=round(mean, 3)))
    print("FRAME", f, "%.1f s" % dt, "pink_px", pink, "mean %.3f" % mean, flush=True)
json.dump(res, open(out + "/render_check.json", "w"), indent=1)
print("WORST", max(res, key=lambda x: x["sec"]))
