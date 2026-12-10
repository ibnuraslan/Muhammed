"""Render check on the EXACT package: full resolution, delivery settings, 4 CPU threads, time per frame.
blender -b --factory-startup Film_60fps.blend --python render_check.py -- OUT_DIR f1,f2,... [threads=4]

Renders each frame at 1080x1920 with the file's own Cycles settings (48 samples, adaptive 0.05, OIDN), writes
OUT_DIR/rc_FFFF.png and prints RC <frame> <seconds> <mean> <frac_black> <frac_pink>. A frame fails when it takes
over 120 s, is black/empty (mean < 0.04), or shows missing-texture pink.
"""
import bpy, sys, time, json
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; FR = [int(x) for x in a[1].split(",")]
TH = int(a[2]) if len(a) > 2 else 4
sc = bpy.context.scene; r = sc.render
assert (r.resolution_x, r.resolution_y, r.resolution_percentage) == (1080, 1920, 100), "resolution"
r.threads_mode = "FIXED"; r.threads = TH
r.image_settings.file_format = "PNG"
res = []
for f in FR:
    sc.frame_set(f)
    r.filepath = f"{OUT}/rc_{f:04d}.png"
    t = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t
    im = bpy.data.images.load(r.filepath, check_existing=False)
    px = im.pixels[:]
    n = len(px) // 4
    stepn = max(1, n // 20000)
    s = 0.0; black = 0; pink = 0; k = 0
    for i in range(0, n, stepn):
        R_, G_, B_ = px[4 * i], px[4 * i + 1], px[4 * i + 2]
        s += (R_ + G_ + B_) / 3; k += 1
        if R_ + G_ + B_ < 0.03:
            black += 1
        if R_ > 0.8 and B_ > 0.8 and G_ < 0.2:
            pink += 1
    bpy.data.images.remove(im)
    row = dict(f=f, sec=round(dt, 1), mean=round(s / k, 3), black=round(black / k, 3), pink=round(pink / k, 4))
    res.append(row)
    print("RC", json.dumps(row), flush=True)
worst = max(res, key=lambda x: x["sec"])
ok = all(x["sec"] <= 120 and x["mean"] >= 0.04 and x["pink"] < 0.001 for x in res)
json.dump(dict(rows=res, worst=worst, threads=TH, ok=ok), open(f"{OUT}/render_check.json", "w"), indent=1)
print("RC_SUMMARY", json.dumps(dict(worst=worst, ok=ok, n=len(res))))
