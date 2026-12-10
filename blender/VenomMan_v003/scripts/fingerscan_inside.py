import bpy, sys, collections
from mathutils import Vector
sc = bpy.context.scene
bodies = [bpy.data.objects[n] for n in ("Man.body", "Res.body")]
for b in bodies:
    for m in b.modifiers:
        if m.type in ('MASK', 'SUBSURF'): m.show_viewport = False
def hand_verts(body):
    rig = body.parent; names = {bb.name for bb in rig.data.bones}
    vg = {g.index: g.name for g in body.vertex_groups if g.name in names}
    res = {}
    for v in body.data.vertices:
        gs = [g for g in v.groups if g.group in vg]
        if not gs: continue
        n = vg[max(gs, key=lambda g: g.weight).group]
        if any(k in n for k in ("finger", "thumb", "metacarpal", "wrist")): res[v.index] = n
    return res
HV = {b.name: hand_verts(b) for b in bodies}
SURF = ["ROOM_Table", "LAB_MapTable", "LAB_Land", "LAB_Ocean", "LAB_Bench", "LAB_Shield", "OUT_Crate"]
SURF = [s for s in SURF if s in bpy.data.objects] + [o.name for o in bpy.data.objects if o.type == 'MESH' and ("Crate" in o.name or "Bench" in o.name) and o.name not in SURF]
def inside(oe, p):
    W = oe.matrix_world; Wi = W.inverted(); d = (Wi.to_3x3() @ Vector((0, 0, 1))).normalized()
    o = Wi @ p; n = 0; last = None
    for _ in range(40):
        ok, loc, nrm, idx = oe.ray_cast(o, d, distance=2.0)
        if not ok: break
        n += 1; last = W @ loc; o = loc + d * 1e-4
    return (n % 2 == 1), last
frames = list(range(int(sys.argv[-3]), int(sys.argv[-2]) + 1, int(sys.argv[-1])))
agg = collections.defaultdict(lambda: [0, 0.0, None, collections.Counter()])
for f in frames:
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
    for b in bodies:
        be = b.evaluated_get(dg); me = be.to_mesh(); M = be.matrix_world
        pts = [(M @ me.vertices[i].co, n) for i, n in HV[b.name].items()]; be.to_mesh_clear()
        lo = Vector((min(p.x for p, _ in pts), min(p.y for p, _ in pts), min(p.z for p, _ in pts)))
        hi = Vector((max(p.x for p, _ in pts), max(p.y for p, _ in pts), max(p.z for p, _ in pts)))
        for sn in SURF:
            o = bpy.data.objects[sn]; oe = o.evaluated_get(dg)
            if oe.hide_render: continue
            bb = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
            if min(v.x for v in bb) > hi.x or max(v.x for v in bb) < lo.x or min(v.y for v in bb) > hi.y or max(v.y for v in bb) < lo.y or min(v.z for v in bb) > hi.z or max(v.z for v in bb) < lo.z: continue
            for p, n in pts:
                ins, top = inside(oe, p)
                if ins:
                    k = (b.name, sn); a = agg[k]; d = (top.z - p.z) if top else 0
                    a[3][n] += 1
                    if d > a[1]: a[1] = d; a[2] = (f, n, tuple(round(c, 3) for c in p))
                    a[0] = a[0] + 1
    if f % 100 == 0: print("..", f); sys.stdout.flush()
for k, a in agg.items():
    print("INSIDE", k, "vertex-frames", a[0], "deepest %.1f mm" % (a[1] * 1000), a[2], "bones", a[3].most_common(5))
print("SURF", SURF); print("DONE")
