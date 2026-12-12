"""Merge two half-film grip solves (A = 07 on 1..SPLIT-1, B = 07 on SPLIT..end, both from the same source file).
  blender -b B.blend --python 08_merge_halves.py -- dump keys.json SPLIT
  blender -b A.blend --python 08_merge_halves.py -- apply keys.json SPLIT out.blend
Every F-curve key at frame >= SPLIT in B replaces A's keys at those frames."""
import bpy, sys, json
a = sys.argv[sys.argv.index("--") + 1:]; MODE, JS, SPLIT = a[0], a[1], int(a[2])
def fcurves(obj):
    out = {}; ad = obj.animation_data
    if not (ad and ad.action): return out
    for l in ad.action.layers:
        for s in l.strips:
            for cb in s.channelbags:
                for fc in cb.fcurves: out[(fc.data_path, fc.array_index)] = (fc, cb)
    return out
if MODE == "dump":
    D = []
    for o in bpy.data.objects:
        for (dp, i), (fc, _) in fcurves(o).items():
            ks = [(k.co.x, k.co.y, k.interpolation, k.handle_left_type, k.handle_right_type, tuple(k.handle_left), tuple(k.handle_right))
                  for k in fc.keyframe_points if k.co.x >= SPLIT - 0.5]
            if ks: D.append([o.name, dp, i, fc.group.name if fc.group else "", ks])
    json.dump(D, open(JS, "w")); print("MERGE dumped curves", len(D))
else:
    OUT = a[3]; nk = 0; new = 0
    for name, dp, i, grp, ks in json.load(open(JS)):
        o = bpy.data.objects[name]; F = fcurves(o)
        if (dp, i) in F: fa = F[(dp, i)][0]
        else: fa = next(iter(F.values()))[1].fcurves.new(dp, index=i, group_name=grp); new += 1
        for k in [k for k in fa.keyframe_points if k.co.x >= SPLIT - 0.5][::-1]: fa.keyframe_points.remove(k)
        for x, y, ip, hl, hr, hlv, hrv in ks:
            n = fa.keyframe_points.insert(x, y, options={'FAST'})
            n.interpolation = ip; n.handle_left_type = hl; n.handle_right_type = hr; n.handle_left = hlv; n.handle_right = hrv; nk += 1
        fa.update()
    print("MERGE applied keys", nk, "new curves", new)
    bpy.ops.wm.save_as_mainfile(filepath=OUT)
