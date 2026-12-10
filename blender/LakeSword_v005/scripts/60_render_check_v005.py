"""LakeSword v004: render check on the EXACT delivered file (PRODUCTION_RULES.md "Zero-error checks").

blender --factory-startup -b LakeSword_v004_60fps.blend --python 60_render_check_v004.py -- out.json f1,f2,... [out_dir]

1. opens in factory-startup Blender: no linked libraries, no unpacked images/fonts/sounds
2. one camera, scene camera set, 1080x1920 at 100 %, 60 fps, frame range, PNG output path, VO strip present
3. renders the listed frames at full resolution with the file's own settings, timing each one (4-core CPU here);
   none may be black, empty or pink (missing texture)
"""
import bpy, sys, os, json, time
a = sys.argv[sys.argv.index("--") + 1:]
OUT = a[0]; FRAMES = [int(x) for x in a[1].split(",")]; DIR = a[2] if len(a) > 2 else os.path.join(os.path.dirname(OUT), "render_check")
os.makedirs(DIR, exist_ok=True)
sc = bpy.context.scene; r = sc.render
res = dict(file=bpy.data.filepath, blender=bpy.app.version_string, threads=r.threads, frames={}, problems=[])
P = res["problems"]
if bpy.data.libraries: P.append("linked libraries")
for im in bpy.data.images:
    if im.source == 'FILE' and not im.packed_file: P.append("unpacked image " + im.name)
for fo in bpy.data.fonts:
    if fo.filepath != "<builtin>" and not fo.packed_file: P.append("unpacked font " + fo.name)
for sn in bpy.data.sounds:
    if not sn.packed_file: P.append("unpacked sound " + sn.name)
cams = [o for o in bpy.data.objects if o.type == 'CAMERA']
if len(cams) != 1 or sc.camera != cams[0]: P.append("camera")
if (r.resolution_x, r.resolution_y, r.resolution_percentage) != (1080, 1920, 100): P.append("resolution")
if (r.fps, r.fps_base) != (60, 1.0): P.append("fps")
if r.engine != 'CYCLES': P.append("engine")
if r.image_settings.file_format != 'PNG' or not r.filepath: P.append("output")
if not (sc.sequence_editor and any(s.type == 'SOUND' for s in sc.sequence_editor.strips_all)): P.append("VO strip")
res.update(frame_range=[sc.frame_start, sc.frame_end], camera=sc.camera.name, output=r.filepath, samples=sc.cycles.samples,
           adaptive=sc.cycles.adaptive_threshold, denoiser=sc.cycles.denoiser, view=[sc.view_settings.view_transform, sc.view_settings.look])
out_path = r.filepath
for f in FRAMES:
    sc.frame_set(f); r.filepath = os.path.join(DIR, "check_%04d.png" % f)
    t = time.time(); bpy.ops.render.render(write_still=True); dt = time.time() - t
    img = bpy.data.images.load(r.filepath); px = list(img.pixels[:]); bpy.data.images.remove(img)
    n = len(px) // 4; step = max(1, n // 20000)
    lum = 0.0; pink = 0; dark = 0; k = 0
    for i in range(0, n, step):
        rr, gg, bb = px[4 * i], px[4 * i + 1], px[4 * i + 2]
        l = 0.2126 * rr + 0.7152 * gg + 0.0722 * bb; lum += l; k += 1
        if rr > 0.8 and bb > 0.8 and gg < 0.2: pink += 1
        if l < 0.02: dark += 1
    m = lum / k; pk = pink / k; dk = dark / k
    ok = m > 0.08 and pk < 0.01 and dk < 0.5
    res["frames"][f] = dict(seconds=round(dt, 1), mean_lum=round(m, 3), pink=round(pk, 4), dark=round(dk, 3), ok=ok)
    if not ok: P.append("frame %d black/empty/pink" % f)
    print("RENDERCHECK frame", f, "%.1fs" % dt, "lum %.2f" % m, "OK" if ok else "BAD", flush=True)
r.filepath = out_path
res["worst_seconds"] = max(v["seconds"] for v in res["frames"].values())
res["worst_frame"] = max(res["frames"], key=lambda k: res["frames"][k]["seconds"])
res["pass"] = not P and res["worst_seconds"] <= 120
json.dump(res, open(OUT, "w"), indent=1)
print("RENDERCHECK", "PASS" if res["pass"] else "FAIL", "worst %.1fs @%s" % (res["worst_seconds"], res["worst_frame"]), P or "no problems")
