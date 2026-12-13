"""Hand self-clipping scan: the man's hand skin vs his own clothes and legs (no hands through the thighs or the tee).
blender --factory-startup -b file.blend --python hand_clip_scan.py -- [step]
Builds a BVH of the hand faces of the deformed body and one of the clothes mesh each frame and counts overlapping
face pairs. Prints the frame ranges with any overlap."""
import bpy, sys
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
STEP = int(a[0]) if a else 2
sc = bpy.context.scene; O = bpy.data.objects; BODY = O["Man.body"]; CL = O["Man.clothes"]
names = {g.index: g.name.lower() for g in BODY.vertex_groups}
def hand_faces(m):
    hv = {v.index for v in m.vertices if any(g.weight > 0.3 and any(k in names.get(g.group, "") for k in ("finger", "metacarpal", "wrist", "thumb")) for g in v.groups)}
    return [tuple(p.vertices) for p in m.polygons if all(i in hv for i in p.vertices)]
hits = []
for f in range(1, sc.frame_end + 1, STEP):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    e = BODY.evaluated_get(dg); m = e.to_mesh(); vs = [e.matrix_world @ v.co for v in m.vertices]; hf = hand_faces(m)
    H = BVHTree.FromPolygons(vs, hf); e.to_mesh_clear()
    c = CL.evaluated_get(dg); cm = c.to_mesh(); C = BVHTree.FromPolygons([c.matrix_world @ v.co for v in cm.vertices], [tuple(p.vertices) for p in cm.polygons]); c.to_mesh_clear()
    n = len(H.overlap(C))
    if n: hits.append((f, n))
out = []
for f, n in hits:
    if out and f - out[-1][1] <= STEP: out[-1][1] = f; out[-1][2] = max(out[-1][2], n)
    else: out.append([f, f, n])
print("HANDCLIP ranges (f0, f1, max overlapping face pairs):", out)
print("HANDCLIP_DONE")
