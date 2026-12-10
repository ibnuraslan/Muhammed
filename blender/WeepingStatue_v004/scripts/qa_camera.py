"""Camera check: whips (view turning faster than 3 deg/frame) must last <= 15 frames (0.25 s); horizon roll stays < 2 deg;
jumps are allowed only at the shot cuts (beats.json). Time warp: the timeline is the VO's own (no retime in v004).
  blender -b film.blend --python qa_camera.py -- beats.json [report.txt]"""
import bpy, sys, json, math
a = sys.argv[sys.argv.index("--") + 1:]
cuts = {b["frame"] for b in json.load(open(a[0]))}
rep = a[1] if len(a) > 1 else None
sc = bpy.context.scene; cam = sc.camera
prev = None; run = []; whips = []; out = []; maxroll = 0
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f); m = cam.matrix_world
    fwd = -(m.to_3x3().col[2]).normalized(); right = m.to_3x3().col[0].normalized()
    roll = math.degrees(math.asin(max(-1, min(1, right.z)))); maxroll = max(maxroll, abs(roll))
    if prev is not None and f not in cuts:
        ang = math.degrees(fwd.angle(prev[0])); mv = (m.translation - prev[1]).length
        if mv > 0.5: out.append("CAMJUMP %d move %.2f m (not a cut)" % (f, mv))
        if ang > 3.0: run.append(f)
        elif run: whips.append((run[0], run[-1])); run = []
    elif run: whips.append((run[0], run[-1])); run = []
    prev = (fwd, m.translation.copy())
for w in whips: out.append("WHIP %d-%d %d frames %s" % (w[0], w[1], w[1] - w[0] + 1, "ok" if w[1] - w[0] + 1 <= 15 else "TOO LONG"))
bad = [x for x in out if "TOO LONG" in x or "CAMJUMP" in x]
out.append("MAXROLL %.2f deg %s" % (maxroll, "ok" if maxroll < 2 else "FAIL"))
out.append("CAMERA %s" % ("PASS" if not bad and maxroll < 2 else "FAIL"))
print("\n".join(out))
if rep: open(rep, "w").write("\n".join(out) + "\n")
