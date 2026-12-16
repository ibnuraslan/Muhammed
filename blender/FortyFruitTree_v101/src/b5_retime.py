"""C27 stage 5: retime the whole film onto the client VO (piecewise-linear warp of every keyframe, as pipeline/retime_to_vo.py,
plus the tape Build modifiers), put the VO strip in, pack it, save compressed.
blender -b final.blend --python b5_retime.py -- vo_anchors.json C27_VO.mp3 out.blend"""
import sys, json, bpy
a = sys.argv[sys.argv.index("--") + 1:]
cfg = json.load(open(a[0])); VO, OUT = a[1], a[2]
FPS = cfg["fps"]
AN = [(o, n if n is not None else 1 + round(t * FPS)) for o, n, t in cfg["anchors"]]
def warp(x):
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
n = 0
for act in bpy.data.actions:
    fcs = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in getattr(strip, "channelbags", []): fcs += list(cb.fcurves)
    for fc in fcs:
        for kp in fc.keyframe_points:
            kp.co.x = warp(kp.co.x); kp.handle_left.x = warp(kp.handle_left.x); kp.handle_right.x = warp(kp.handle_right.x); n += 1
        fc.update()
for o in bpy.data.objects:
    for m in getattr(o, "modifiers", []):
        if m.type == 'BUILD':
            f0, f1 = warp(m.frame_start), warp(m.frame_start + m.frame_duration)
            m.frame_start = f0; m.frame_duration = max(1, f1 - f0); print("BUILD", o.name, round(f0), round(f1))
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, cfg["end"]
se = sc.sequence_editor or sc.sequence_editor_create()
strips = se.strips if hasattr(se, "strips") else se.sequences
for s in list(strips): strips.remove(s)
st = strips.new_sound("VO", VO, channel=1, frame_start=1)
for s in bpy.data.sounds: s.pack()
print("RETIMED keys", n, "end", sc.frame_end)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("RETIME_SAVED", OUT)
