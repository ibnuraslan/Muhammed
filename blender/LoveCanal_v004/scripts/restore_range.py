"""Copy a hand's IK_hand keys (per frame) from one .blend into another over a frame range.
blender -b SRC.blend -P restore_range.py -- dump out.json Rig side f0 f1
blender -b DST.blend -P restore_range.py -- load in.json out.blend"""
import bpy, sys, json
a = sys.argv[sys.argv.index("--") + 1:]
def fcs(o):
    ac = o.animation_data.action
    return [fc for l in ac.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves] if not hasattr(ac, "fcurves") else list(ac.fcurves)
if a[0] == "dump":
    rig, side, f0, f1 = a[2], a[3], int(a[4]), int(a[5]); o = bpy.data.objects[rig]
    d = {"rig": rig, "side": side, "f0": f0, "f1": f1, "curves": []}
    for fc in fcs(o):
        if fc.data_path in (f'pose.bones["IK_hand.{side}"].location', f'pose.bones["IK_hand.{side}"].rotation_quaternion'):
            d["curves"].append([fc.data_path, fc.array_index, [fc.evaluate(f) for f in range(f0, f1 + 1)]])
    json.dump(d, open(a[1], "w"))
else:
    d = json.load(open(a[1])); o = bpy.data.objects[d["rig"]]
    m = {(fc.data_path, fc.array_index): fc for fc in fcs(o)}
    for path, i, vals in d["curves"]:
        fc = m[(path, i)]
        for k, v in enumerate(vals):
            kp = fc.keyframe_points.insert(d["f0"] + k, v, options={'FAST'}); kp.interpolation = 'LINEAR'
        fc.update()
    bpy.ops.wm.save_as_mainfile(filepath=a[2], compress=True); print("[restore] saved", a[2])
