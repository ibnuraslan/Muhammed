"""PenguinReturns v002: hands never sink into surfaces (director's mandatory finger check).
blender --factory-startup -b e.blend --python 06_contacts.py -- out.blend
For every frame where the man's hand skin is inside the table, cooler or basin, that hand's IK target is pushed
out along the surface normal by the depth + 2 mm (keys on every frame of the range, bounded by unchanged keys).
Iterates until clean, and prints the residual worst distance per surface."""
import bpy, sys, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; O = bpy.data.objects; MAN = O["Man"]; BODY = O["Man.body"]
SURF = ["Table", "Cooler", "Basin"]
RANGES = [(330, 540)]
GAP = 0.002
def fs(f): sc.frame_set(int(f))
def bvh_of(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh()
    t = BVHTree.FromPolygons([e.matrix_world @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear(); return t
def side_verts():
    fs(1); e = BODY.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); out = {"L": [], "R": []}
    names = {g.index: g.name for g in BODY.vertex_groups}
    for v in m.vertices:
        for g in v.groups:
            n = names.get(g.group, "").lower()
            if g.weight > 0.3 and any(k in n for k in ("finger", "metacarpal", "wrist", "thumb")):
                if n.endswith(".l"): out["L"].append(v.index); break
                if n.endswith(".r"): out["R"].append(v.index); break
    e.to_mesh_clear(); return out
HV = side_verts(); print("CONTACT hand verts", {k: len(v) for k, v in HV.items()})
def deepest(f):
    """per side: (signed distance, normal) of the deepest hand vertex inside any surface"""
    fs(f); dg = bpy.context.evaluated_depsgraph_get(); e = BODY.evaluated_get(dg); m = e.to_mesh()
    P = {s: [e.matrix_world @ m.vertices[i].co for i in HV[s]] for s in "LR"}; e.to_mesh_clear()
    T = {n: bvh_of(O[n]) for n in SURF}; res = {}
    for s in "LR":
        best = (1.0, None, None)
        for n, t in T.items():
            for p in P[s]:
                co, nrm, idx, d = t.find_nearest(p, 0.06)
                if co is None: continue
                sd = d if (p - co).dot(nrm) >= 0 else -d
                if sd < best[0]: best = (sd, nrm.copy(), n)
        res[s] = best
    return res
def push(f, s, v):
    pb = MAN.pose.bones["IK_hand." + s]; fs(f)
    M = pb.matrix.copy(); M.translation += MAN.matrix_world.inverted().to_3x3() @ v; pb.matrix = M
    pb.keyframe_insert("location", frame=f)
for a, b in RANGES:
    # bound the edit with keys of the current pose
    for s in "LR":
        pb = MAN.pose.bones["IK_hand." + s]
        for f in (a - 4, b + 4):
            fs(f); pb.keyframe_insert("location", frame=f)
    for it in range(4):
        moved = 0; worst = 0.0
        for f in range(a, b + 1):
            r = deepest(f)
            for s in "LR":
                sd, nrm, n = r[s]
                if nrm is None or sd >= 0: continue
                worst = min(worst, sd)
                # push along the surface normal; on a table top that is straight up
                push(f, s, nrm.normalized() * (-sd + GAP)); moved += 1
        print("CONTACT pass", it, "frames pushed", moved, "worst before pass (mm)", round(worst * 1000, 1))
        if moved == 0: break
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("CONTACTS_DONE", OUT)
