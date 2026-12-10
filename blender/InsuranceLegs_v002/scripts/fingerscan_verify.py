"""Verify scan hits with a parity (ray-crossing) inside test and the true depth (distance to the nearest surface).
blender -b pkg.blend --python verify.py -- hits.json out.json
hits.json: [[frame, body, object], ...]; reports per hit the hand vertices that are INSIDE the object (odd crossings on
3 rays: +z, +x, -y; majority) and the deepest one's depth in mm."""
import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]
hits = json.load(open(a[0])); out = []
sc = bpy.context.scene
def hand_ids(b):
    arm = b.find_armature() or b.parent; bones = {x.name for x in arm.data.bones}; gi = {g.index: g.name for g in b.vertex_groups}
    dg = bpy.context.evaluated_depsgraph_get(); ev = b.evaluated_get(dg); me = ev.to_mesh(); ids = []
    for v in me.vertices:
        if any((gi.get(g.group, "") in ("HelperGeometry", "JointCubes") or gi.get(g.group, "").startswith("joint-")) and g.weight > 0.01 for g in v.groups): continue
        c = [g for g in v.groups if gi.get(g.group, "") in bones]
        if not c: continue
        n = gi[max(c, key=lambda g: g.weight).group]
        if n.startswith(("finger", "metacarpal", "wrist")): ids.append((v.index, n))
    ev.to_mesh_clear(); return ids
IDS = {}
def crossings(t, p, d):
    n = 0; o = p.copy()
    for _ in range(50):
        loc, nrm, idx, dist = t.ray_cast(o, d, 10.0)
        if loc is None: break
        n += 1; o = loc + d * 1e-5
    return n
for f, bn, on in hits:
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    b = bpy.data.objects[bn]; o = bpy.data.objects[on]
    if bn not in IDS: IDS[bn] = hand_ids(b)
    eo = o.evaluated_get(dg); me = eo.to_mesh(); Mw = o.matrix_world
    t = BVHTree.FromPolygons([Mw @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); eo.to_mesh_clear()
    ev = b.evaluated_get(dg); bm = ev.to_mesh(); M = ev.matrix_world
    ins = []
    for vi, g in IDS[bn]:
        p = M @ bm.vertices[vi].co
        near = t.find_nearest(p, 0.2)
        if near[0] is None: continue
        votes = sum(crossings(t, p, d) % 2 for d in (Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, -1, 0))))
        if votes >= 2: ins.append((round(near[3] * 1000, 1), g))
    ev.to_mesh_clear()
    ins.sort(reverse=True)
    r = [f, bn, on, len(ins), ins[:3]]; out.append(r); print("VER", r, flush=True)
json.dump(out, open(a[1], "w"))
