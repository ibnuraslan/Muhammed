"""Render check on the EXACT package: full 1080x1920, the package's own Cycles settings, 4 threads.
blender --factory-startup -b Package.blend -P render_check.py -- OUTDIR f1,f2,...
Prints per-frame wall time and a black/empty/pink test per frame (mean, std, pink fraction)."""
import bpy, sys, time, json
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; frames = [int(x) for x in a[1].split(",")]
sc = bpy.context.scene; r = sc.render
r.threads_mode = 'FIXED'; r.threads = 4
sc.cycles.device = 'CPU'
res = []
missing = [i.filepath for i in bpy.data.images if i.source == 'FILE' and not i.packed_file and i.users]
print("RC_INFO res", r.resolution_x, r.resolution_y, r.resolution_percentage, "fps", r.fps, "range", sc.frame_start, sc.frame_end,
      "camera", sc.camera.name, "samples", sc.cycles.samples, "unpacked_images", missing, "libs", len(bpy.data.libraries),
      "sound_strips", [s.name for s in (sc.sequence_editor.strips_all if sc.sequence_editor else [])])
for f in frames:
    sc.frame_set(f); r.filepath = f"{out}/rc_{f:04d}.png"
    t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    img = bpy.data.images.load(r.filepath); px = list(img.pixels[:]); img_n = len(px) // 4
    lum = [0.2126 * px[i] + 0.7152 * px[i + 1] + 0.0722 * px[i + 2] for i in range(0, len(px), 4 * 37)]
    mean = sum(lum) / len(lum); std = (sum((l - mean) ** 2 for l in lum) / len(lum)) ** 0.5
    pink = sum(1 for i in range(0, len(px), 4 * 37) if px[i] > 0.9 and px[i + 1] < 0.1 and px[i + 2] > 0.9) / len(lum)
    bpy.data.images.remove(img)
    res.append(dict(frame=f, seconds=round(dt, 1), mean=round(mean, 3), std=round(std, 3), pink=round(pink, 4)))
    print("RC_FRAME", res[-1], flush=True)
json.dump(res, open(out + "/render_check.json", "w"), indent=1)
print("RC_DONE worst", max(res, key=lambda x: x["seconds"]))
