"""Arms/hands through each other or through the own torso (client rule, Dec 16 2026): per frame, for every character,
left forearm+hand vertices vs right forearm+hand vertices (min distance), and hand/forearm vertices inside the torso.
blender -b FILM.blend --python arm_cross.py -- out.json STEP"""
import bpy, sys, json
from mathutils import kdtree
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view as w2c
a = sys.argv[sys.argv.index("--") + 1:]
OUT, STEP = a[0], int(a[1])
sc = bpy.context.scene
chars = []
for r in [o for o in bpy.data.objects if o.type == 'ARMATURE']:
    body = [c for c in r.children if c.type == 'MESH']
    if not body: continue
    b = body[0]; gi = {g.index: g.name for g in b.vertex_groups}
    L, Rr, T = [], [], []
    for v in b.data.vertices:
        if not v.groups: continue
        g = max(v.groups, key=lambda x: x.weight); n = gi[g.group]
        if n in ("forearm.L", "hand.L"): L.append(v.index)
        elif n in ("forearm.R", "hand.R"): Rr.append(v.index)
        elif n in ("spine", "chest", "pelvis"): T.append(v.index)
    chars.append((r, b, L[::3], Rr[::3], set(T)))
res = {}
for f in range(sc.frame_start, sc.frame_end + 1, STEP):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for r, b, L, Rr, T in chars:
        if b.hide_render: continue
        e = b.evaluated_get(dg); me = e.to_mesh(); mw = e.matrix_world
        vs = [mw @ v.co for v in me.vertices]; ps = [tuple(p.vertices) for p in me.polygons]
        e.to_mesh_clear()
        kd = kdtree.KDTree(len(Rr))
        for i, idx in enumerate(Rr): kd.insert(vs[idx], i)
        kd.balance()
        dmin = min(kd.find(vs[i])[2] for i in L) if L and Rr else 9
        tp = [p for p in ps if all(i in T for i in p)]
        bvh = BVHTree.FromPolygons(vs, tp) if tp else None
        inside = 0
        if bvh:
            for i in L + Rr:
                loc, nrm, _, d = bvh.find_nearest(vs[i], 0.1)
                if loc is not None and d > 0.02 and (vs[i] - loc).dot(nrm) < 0:
                    c = w2c(sc, sc.camera, vs[i])
                    if 0 <= c.x <= 1 and 0 <= c.y <= 1 and c.z > 0: inside += 1
        flag = []
        if dmin < 0.01: flag.append("ARMS_TOUCH %.3f" % dmin)
        if inside >= 5: flag.append("ARM_IN_TORSO %d" % inside)
        if flag: res.setdefault(f, []).append("%s: %s" % (r.name, ", ".join(flag)))
    if f % 300 == 1: print("AC", f, len(res), flush=True)
json.dump(res, open(OUT, "w"), indent=0)
print("AC_DONE flagged frames:", len(res), sorted(res)[:40])
