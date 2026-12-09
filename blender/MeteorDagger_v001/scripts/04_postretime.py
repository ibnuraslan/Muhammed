"""After retime_to_vo: remap raw-clock sources (particles) through the anchors, and update beats.json.
blender -b retimed.blend --python 04_postretime.py -- anchors.json beats.json vo_words.json out.blend"""
import bpy, sys, json
a = sys.argv[sys.argv.index("--") + 1:]; AN = json.load(open(a[0]))["anchors"]; OUTB = a[3]
P = [(o, n) for o, n, _ in AN]
def warp(x):
    for (a0, b0), (a1, b1) in zip(P, P[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return P[-1][1] + (x - P[-1][0])
for ps in bpy.data.particles:
    o0, o1 = ps.frame_start, ps.frame_end
    ps.frame_start = round(warp(o0)); ps.frame_end = round(warp(o1)); ps.lifetime = max(20, round(ps.lifetime * (ps.frame_end - ps.frame_start) / max(1, o1 - o0)))
    print("PARTICLES", ps.name, o0, o1, "->", ps.frame_start, ps.frame_end)
bj = json.load(open(a[1])); words = json.load(open(a[2]))
starts = [0.0, 4.66, 6.32, 8.82, 12.76, 16.08, 20.40, 23.30, 26.76, 30.04, 32.38]
for i, b in enumerate(bj["beats"]):
    b["t0"], b["t1"] = starts[i], starts[i + 1]; b["f0"], b["f1"] = 1 + round(starts[i] * 60), 1 + round(starts[i + 1] * 60)
bj["frame_end"] = bpy.context.scene.frame_end; bj["note"] = "built to the client VO (C04_VO.mp3, 32.8 s); beat starts from the VO word timings"
bj.pop("wps", None); json.dump(bj, open(a[1], "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUTB); print("POST_DONE")
