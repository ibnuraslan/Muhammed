"""LakeSword v004: merge the finger-fix results of parallel 40_finger_fix_v004.py runs (disjoint hands) into one file.

blender -b in.blend --python 41_merge_fix_v004.py -- out.blend part1.json part2.json ...
Each part replaces the keyframes of exactly the IK_hand / finger fcurves it exported; nothing else is touched.
"""
import bpy, sys, json
a = sys.argv[sys.argv.index("--") + 1:]
OUT, PARTS = a[0], a[1:]
sc = bpy.context.scene
logs = []
for p in PARTS:
    d = json.load(open(p)); logs += d["log"]
    for e in d["fcurves"]:
        ob = bpy.data.objects[e["obj"]]; ad = ob.animation_data
        cb = ad.action.layers[0].strips[0].channelbag(ad.action_slot)
        fc = cb.fcurves.find(e["path"], index=e["index"])
        if fc is None: fc = cb.fcurves.new(e["path"], index=e["index"], group_name=e["group"] or None)
        fc.keyframe_points.clear()
        fc.keyframe_points.add(len(e["keys"]))
        for kp, (x, y, ip, hlt, hrt, hlx, hly, hrx, hry) in zip(fc.keyframe_points, e["keys"]):
            kp.co = (x, y); kp.interpolation = ip; kp.handle_left_type = hlt; kp.handle_right_type = hrt
            kp.handle_left = (hlx, hly); kp.handle_right = (hrx, hry)
        fc.update()
    print("MERGED", p, len(d["fcurves"]), "fcurves")
sc["finger_fix_v004"] = "\n".join(logs)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("MERGE saved", OUT)
