"""SpiderBiteShot v002: after pipeline/retime_to_vo.py, remap the spider's NLA strips (not keyframes) through the same anchors.
blender -b retimed.blend --python 06_retime.py -- anchors.json out.blend"""
import bpy, sys, json
a = sys.argv[sys.argv.index("--") + 1:]
cfg = json.load(open(a[0])); FPS = cfg.get("fps", 60)
AN = [(o, n if n is not None else 1 + round(t * FPS)) for o, n, t in cfg["anchors"]]
def warp(x):
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
arm = bpy.data.objects["Spider.rig"]
for t in arm.animation_data.nla_tracks:
    for s in sorted(t.strips, key=lambda s: s.frame_start):   # every strip moves earlier: move the earliest first
        s0, s1 = s.frame_start, s.frame_end
        n0, n1 = warp(s0), warp(s1)
        sc_ = s.scale * (n1 - n0) / max(1e-6, (s1 - s0))
        bi, bo = s.blend_in, s.blend_out
        s.blend_in = s.blend_out = 0
        s.frame_start_ui = n0
        s.scale = sc_
        s.blend_in = min(bi, (n1 - n0) / 3); s.blend_out = min(bo, (n1 - n0) / 3)
        print("STRIP", s.name, round(s0), round(s1), "->", round(s.frame_start, 1), round(s.frame_end, 1))
sc = bpy.context.scene
sc.render.filepath = "//render/SpiderBiteShot_v002_####.png"
bpy.ops.wm.save_as_mainfile(filepath=a[1])
print("RETIME2_DONE", sc.frame_start, sc.frame_end)
