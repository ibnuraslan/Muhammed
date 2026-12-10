"""After pipeline/retime_to_vo.py: warp the stored beat/event tables (sc["B"], sc["E"]) with the same anchors.
blender -b synced.blend --python 04_retime_meta.py -- anchors.json"""
import bpy, sys, json
cfg = json.load(open(sys.argv[sys.argv.index("--") + 1]))
AN = [(o, n) for o, n, t in cfg["anchors"]]
def warp(x):
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
sc = bpy.context.scene
for k in ("B", "E"):
    d = json.loads(sc[k]); sc[k] = json.dumps({kk: int(round(warp(v))) for kk, v in d.items()}); print(k, sc[k])
sc["B"] = json.dumps(dict(json.loads(sc["B"]), end=cfg["end"]))
sc.frame_end = cfg["end"]
bpy.ops.wm.save_mainfile()
