"""Run blender/pipeline/retime_to_vo.py's warp, plus the timeline markers (camera cuts) which it does not move.
blender -b in.blend --python retime_markers.py -- anchors.json vo.mp3 out.blend"""
import sys, json, bpy, runpy
a = sys.argv[sys.argv.index("--") + 1:]
cfg = json.load(open(a[0])); FPS = cfg.get("fps", 60)
AN = [(o, n if n is not None else 1 + round(t * FPS)) for o, n, t in cfg["anchors"]]
def warp(x):
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
for m in bpy.context.scene.timeline_markers:
    m.frame = round(warp(m.frame)); print("MARKER", m.name, m.frame)
runpy.run_path("/home/user/Muhammed/blender/pipeline/retime_to_vo.py", run_name="__main__")
