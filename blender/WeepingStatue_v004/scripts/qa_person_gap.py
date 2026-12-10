"""Person-on-screen check: the longest stretch with no visible person must be <= 0.7 s (42 frames at 60 fps).
A person counts as visible when their head or chest projects inside the frame and a ray from the camera reaches
that point on the person (not hidden behind a wall, the statue or another set piece). The statue is not a person.
  blender -b film.blend --python qa_person_gap.py -- [f0 f1] [report.txt]
"""
import bpy, sys
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sc = bpy.context.scene
f0 = int(a[0]) if len(a) > 1 else sc.frame_start; f1 = int(a[1]) if len(a) > 1 else sc.frame_end
rep = a[2] if len(a) > 2 else None
rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE' and not o.name.startswith("S1_Statue")]
owner = {}
for r in rigs:
    for c in r.children_recursive: owner[c.name] = r.name
PTS = ("head", "neck02", "spine03", "spine04")
cam = sc.camera
vis_by_frame = {}
for f in range(f0, f1 + 1):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    co = cam.matrix_world.translation
    who = []
    for r in rigs:
        for b in PTS:
            p = r.matrix_world @ r.pose.bones[b].head
            if b == "head": p = r.matrix_world @ ((r.pose.bones[b].head + r.pose.bones[b].tail) / 2)
            v = world_to_camera_view(sc, cam, p)
            if not (0.02 < v.x < 0.98 and 0.02 < v.y < 0.98 and v.z > 0.05): continue
            d = p - co; L = d.length
            hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, co, d.normalized(), distance=L + 0.3)
            if hit and (owner.get(ob.name) == r.name or (loc - co).length > L - 0.12):
                who.append(r.name); break
    vis_by_frame[f] = who
gaps, run = [], None
for f in range(f0, f1 + 2):
    empty = f <= f1 and not vis_by_frame[f]
    if empty and run is None: run = f
    if not empty and run is not None: gaps.append((run, f - 1)); run = None
worst = max(gaps, key=lambda g: g[1] - g[0], default=None)
lines = ["PERSONGAP %d-%d len %d frames (%.2f s)" % (g[0], g[1], g[1] - g[0] + 1, (g[1] - g[0] + 1) / 60) for g in gaps]
wl = (worst[1] - worst[0] + 1) if worst else 0
lines.append("PERSONGAP_WORST %d frames (%.2f s) %s" % (wl, wl / 60, "PASS" if wl <= 42 else "FAIL"))
print("\n".join(lines))
if rep: open(rep, "w").write("\n".join(lines) + "\n")
