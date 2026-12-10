"""Hands of different people never meet: min distance between any two people's hand points (wrist + finger tips, bone
positions), every frame. blender -b film.blend --python hand_gap.py -- [min_cm=8]"""
import bpy, sys
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
MIN = float(a[0]) / 100 if a else 0.08
sc = bpy.context.scene
rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE' and "finger1-3.L" in o.data.bones]
bad = []
for f in range(sc.frame_start, sc.frame_end + 1):
    sc.frame_set(f); pts = {}
    for r in rigs:
        if r.hide_render: continue
        body = [c for c in r.children if c.type == 'MESH' and not c.hide_render]
        if not body: continue
        for s in "LR":
            pts[(r.name, s)] = [r.matrix_world @ r.pose.bones[b].tail for b in [f"finger{k}-3.{s}" for k in range(1, 6)] + ["wrist." + s]]
    keys = list(pts)
    for i in range(len(keys)):
        for j in range(i + 1, len(keys)):
            if keys[i][0] == keys[j][0]: continue
            d = min((p - q).length for p in pts[keys[i]] for q in pts[keys[j]])
            if d < MIN: bad.append((f, keys[i], keys[j], round(d * 100, 1)))
for b in bad[:60]: print("HANDGAP", *b)
print("HANDGAP_DONE", len(bad), "frames under", MIN * 100, "cm")
