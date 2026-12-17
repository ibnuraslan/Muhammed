# Retime the 57.5 s build onto the client VO (pipeline/retime_to_vo.py logic), keeping the animals'
# looping swim/flap cycles (actions on the imported glTF armatures) at their natural speed.
# blender -b film.blend --python 05_retime.py -- anchors.json vo.mp3 out.blend
import bpy, sys, json
a = sys.argv[sys.argv.index("--") + 1:]
cfg = json.load(open(a[0])); VO, OUT = a[1], a[2]
FPS = cfg.get("fps", 60)
AN = [(o, n if n is not None else 1 + round(t * FPS)) for o, n, t in cfg["anchors"]]
def warp(x):
    if x <= AN[0][0]: return AN[0][1] + (x - AN[0][0])
    for (a0, b0), (a1, b1) in zip(AN, AN[1:]):
        if x <= a1: return b0 + (x - a0) * (b1 - b0) / (a1 - a0)
    return AN[-1][1] + (x - AN[-1][0])
skip = {o.animation_data.action for o in bpy.data.objects
        if o.type == 'ARMATURE' and o.name not in ("LeoRig", "AdamRig") and o.animation_data and o.animation_data.action}
n = 0
for act in bpy.data.actions:
    if act in skip: continue
    for layer in act.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                for fc in cb.fcurves:
                    for kp in fc.keyframe_points:
                        kp.co.x = warp(kp.co.x); kp.handle_left.x = warp(kp.handle_left.x); kp.handle_right.x = warp(kp.handle_right.x); n += 1
                    fc.update()
sc = bpy.context.scene
sc.frame_start, sc.frame_end = 1, cfg["end"]
se = sc.sequence_editor or sc.sequence_editor_create()
strips = se.strips if hasattr(se, "strips") else se.sequences
for s in list(strips): strips.remove(s)
strips.new_sound("VO", VO, channel=1, frame_start=1)
print("RETIMED keys", n, "skipped actions", [x.name for x in skip], "end", sc.frame_end)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
