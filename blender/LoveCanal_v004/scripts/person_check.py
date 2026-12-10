"""No stretch over 0.7 s without a person: for every `step`-th frame, ray-test the head, chest and pelvis of every placed
character from the camera. A person counts as in frame when at least one of those points projects inside the frame
and the first thing the camera ray hits belongs to that character.
blender -b film.blend -P person_check.py -- out.json [step=3]"""
import bpy, sys, json
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; step = int(a[1]) if len(a) > 1 else 3
sc = bpy.context.scene; cam = sc.camera; fps = sc.render.fps
rigs = [o for o in bpy.data.objects if o.type == 'ARMATURE' and any(c.name.endswith(".body") for c in o.children)]
def parked(o):
    p = o.matrix_world.translation; return abs(p.y) > 2000 or p.z < -100 or abs(p.x) > 4000
def root(o):
    while o.parent: o = o.parent
    return o
rows = []
for f in range(sc.frame_start, sc.frame_end + 1, step):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    co = cam.matrix_world.translation
    seen = []
    for r in rigs:
        if parked(r): continue
        for b in ("head", "spine03", "pelvis.L"):
            if b not in r.pose.bones: continue
            p = r.matrix_world @ r.pose.bones[b].head
            v = world_to_camera_view(sc, cam, p)
            if not (0.02 <= v.x <= 0.98 and 0.02 <= v.y <= 0.98 and v.z > 0): continue
            d = p - co
            hit, loc, n, i, ob, M = sc.ray_cast(dg, co, d.normalized(), distance=d.length + 0.3)
            if hit and root(ob) == r:
                seen.append(r.name); break
    rows.append((f, seen))
gaps = []; start = None
for f, s in rows:
    if not s and start is None: start = f
    if s and start is not None: gaps.append((start, f - step)); start = None
if start is not None: gaps.append((start, rows[-1][0]))
gaps = [(a_, b_, round((b_ - a_ + step) / fps, 2)) for a_, b_ in gaps]
worst = max([g[2] for g in gaps] or [0])
json.dump(dict(step=step, gaps=gaps, worst_gap_s=worst, frames=[dict(frame=f, people=s) for f, s in rows]), open(out, "w"), indent=0)
print("PERSON_CHECK", out, "gaps", gaps, "worst", worst, "s")
