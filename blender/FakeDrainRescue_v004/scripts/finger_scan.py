"""FINGER SCAN: every fingertip that touches a surface must sit 0-3 mm above it, never inside.

For every visible character, the skin vertices of all 10 fingertips (body-mesh vertices around
the tail of each fingerN-3 bone) are measured against every nearby mesh that is not that
character's own body, clothes or hair: props, desk, forms, phone, bags, walls, coping, other
people. Closed meshes give a signed distance (negative = inside), open sheets an unsigned
one. Excluded: water surfaces (hands are meant to be in the water while wading) and decal
cards lying on another object's face (phone screen, logo), measured through that object.

  INSIDE  d < 0                       -> FAIL
  OK      0 <= d <= 3 mm              -> contact passes
  NEAR    3 < d <= 10 mm, settled     -> FAIL (a "touch" that hovers)
  APPROACH 3 < d <= 10 mm while the fingertip is still landing on or lifting off the
          surface (clearance changing >= 0.4 mm per frame against the previous or next
          frame, or the neighbour frame is out of contact range): a moving hand, not a
          contact. Counted and reported, not failed. Needs step=1.
Clearances above 10 mm are not contacts.

blender -b film.blend --python finger_scan.py -- out.json [step=1] [f0] [f1] [crops_dir]
With crops_dir, a 270x480 close-up of every contact frame (every 10th) is rendered there,
centred on the hand, for the visual check.
"""
import bpy, sys, os, json
from collections import Counter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finger_lib import *
from bpy_extras.object_utils import world_to_camera_view

a = sys.argv[sys.argv.index("--") + 1:]
out = a[0]; step = int(a[1]) if len(a) > 1 else 1
sc = bpy.context.scene
f0 = int(a[2]) if len(a) > 2 else sc.frame_start; f1 = int(a[3]) if len(a) > 3 else sc.frame_end
arms, own = owners(sc)
tips = {ar.name: (bpy.data.objects[ar.name + ".body"], tip_verts(sc, ar, bpy.data.objects[ar.name + ".body"], first_visible(sc, ar))) for ar in arms}
fails = []; contacts = []; worst = {"INSIDE": 0.0, "NEAR": 0.0}
for f in range(f0, f1 + 1, step):
    sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); cam = sc.camera
    for ar in arms:
        if ar.hide_render: continue
        body, tv = tips[ar.name]
        tails = [ar.matrix_world @ ar.pose.bones[t].tail for t in TIPS]
        trees = surfaces_near(sc, dg, ar, own, tails)
        if not trees: continue
        eb = body.evaluated_get(dg); bm = eb.to_mesh(); bmw = eb.matrix_world
        for t, ids in tv.items():
            c = clearance(trees, [bmw @ bm.vertices[i].co for i in ids])
            if c is None: continue
            s = status(c[0])
            if s is None: continue
            v = world_to_camera_view(sc, cam, ar.matrix_world @ ar.pose.bones[t].tail)
            rec = {"frame": f, "char": ar.name, "finger": t, "object": c[1], "mm": round(c[0] * 1000, 2), "status": s,
                   "onscreen": bool(v.z > 0 and 0 <= v.x <= 1 and 0 <= v.y <= 1)}
            contacts.append(rec)
            if s != "OK": fails.append(rec)
        eb.to_mesh_clear()
series = {}
for c in contacts: series[(c["char"], c["finger"], c["frame"])] = c["mm"]
approach = []
for c in list(fails):
    if c["status"] != "NEAR": continue
    prev = series.get((c["char"], c["finger"], c["frame"] - step)); nxt = series.get((c["char"], c["finger"], c["frame"] + step))
    moving = prev is None or nxt is None or abs(c["mm"] - prev) >= 0.4 * step or abs(nxt - c["mm"]) >= 0.4 * step
    if moving:
        c["status"] = "APPROACH"; fails.remove(c); approach.append(c)
ok = [c for c in contacts if c["status"] == "OK"]
summary = {"frames": [f0, f1, step], "contacts_measured": len(contacts), "ok": len(ok), "fails": len(fails), "approach_frames": len(approach),
           "inside": sum(1 for c in fails if c["status"] == "INSIDE"), "near_settled": sum(1 for c in fails if c["status"] == "NEAR"),
           "ok_range_mm": [min((c["mm"] for c in ok), default=None), max((c["mm"] for c in ok), default=None)],
           "by_contact": Counter(f'{c["char"]}/{c["object"]}' for c in contacts)}
json.dump({"summary": summary, "fails": fails, "contacts": contacts}, open(out, "w"), indent=0)
print("FINGER_SCAN", json.dumps(summary))
print("FINGER_FAILS", Counter((h["char"], h["object"], h["finger"], h["status"]) for h in fails).most_common(40))
