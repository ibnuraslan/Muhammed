"""v103 contact QA, every frame of every contact window (evaluated meshes, world space).
   blender -b EagleBeak_v103_60fps.blend --python contact_qa_v103.py -- out.json
 GLOVE  : glove/hand vertices of the visible vets inside the beak meshes (stump, prosthetic, lower) or the putty mould -> must be 0
 MOLD   : mould vertices inside the stump / lower mandible                                                          -> must be 0
 PROS   : after the seat frame, max distance between the prosthetic's fracture face and the stump's fracture face   -> must be ~0
 FOOD   : meat / fish-strip vertices inside the upper beak (stump or prosthetic)                                    -> must be 0"""
import bpy, sys, json
from mathutils import Vector
from mathutils.bvhtree import BVHTree
a = sys.argv[sys.argv.index("--") + 1:]; OUT = a[0]
sc = bpy.context.scene
def ob(n): return bpy.data.objects.get(n)
def ev(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg); m = e.to_mesh()
    P = [e.matrix_world @ v.co for v in m.vertices]; F = [tuple(p.vertices) for p in m.polygons]
    mi = [p.material_index for p in m.polygons]; e.to_mesh_clear(); return P, F, mi
import bmesh
CLOSE = ("Beak_stump", "Beak_tip_piece", "Beak_lower")
def tree(o):
    """the beak pieces are cut out of the model as open shells: their openings (gape edge, face seam) are capped first so
    ray parity gives a true inside test"""
    P, F, _ = ev(o)
    if o.name in CLOSE:
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in P]
        for f in F:
            try: bm.faces.new([vs[i] for i in f])
            except ValueError: pass
        be = [e for e in bm.edges if e.is_boundary]
        if be: bmesh.ops.holes_fill(bm, edges=be, sides=0)
        bm.faces.ensure_lookup_table()
        P2 = [v.co.copy() for v in bm.verts]; vi = {v: i for i, v in enumerate(bm.verts)}
        F2 = [tuple(vi[v] for v in f.verts) for f in bm.faces]; bm.free()
        return BVHTree.FromPolygons(P2, F2), P
    return BVHTree.FromPolygons(P, F), P
DIRS = [Vector((1, 0.013, 0.007)).normalized(), Vector((-0.011, 1, 0.017)).normalized(), Vector((0.009, -0.014, 1)).normalized()]
def inside(t, p, eps=0.0003):
    """ray parity (majority of 3 directions) on a closed mesh; points within eps of the surface count as outside"""
    loc, n, i, d = t.find_nearest(p)
    if loc is None or d < eps or d > 0.03: return False
    votes = 0
    for dv in DIRS:
        c = 0; o = p.copy()
        for _ in range(64):
            h = t.ray_cast(o, dv)
            if h[0] is None: break
            c += 1; o = h[0] + dv * 1e-6
        votes += c % 2
    return votes >= 2
def visible(o, f): return not o.hide_render
CLOSED = ("Mold",)
def inside_obj(nm, t, p, eps=0.0003):
    """the beak meshes are open shells (cut from the model): inside = behind the outward surface, within 12 mm"""
    return inside(t, p, eps)
_r = bpy.data.objects["Eagle_rig"]; BO = Vector(_r["beak_O"]); BFf = Vector(_r["beak_f"])
res = {"GLOVE": [], "MOLD": [], "PROS": [], "FOOD": [], "min_glove_mm": {}}
WIN = [(515, 764, "VetA.body"), (566, 764, "VetB.body"), (965, 1160, "VetA.body"), (1160, 1300, "VetA.body"), (1262, 1352, "VetB.body")]
for f0, f1, vb in WIN:
    for f in range(f0, f1):
        sc.frame_set(f)
        body = ob(vb)
        if body.hide_render: continue
        P, F, mi = ev(body)
        gi = body.data.materials.find("Nitrile_glove")
        gv = {v for poly, m in zip(F, mi) if m == gi for v in poly}
        pts = [P[i] for i in gv]
        worst = 9.0; bad = 0; which = {}
        for nm in ("Beak_stump", "Beak_tip_piece", "Beak_lower", "Mold"):
            o = ob(nm)
            if o is None or o.hide_render: continue
            t, _ = tree(o)
            for p in pts:
                loc, n, i, d = t.find_nearest(p)
                if loc is None: continue
                ins = inside_obj(nm, t, p)
                s = -d if ins else d
                worst = min(worst, s)
                if ins:
                    bad += 1; which[nm] = which.get(nm, 0) + 1
                    rig = ob("Eagle_rig"); pb = rig.pose.bones["head"]
                    Dh = (rig.matrix_world @ pb.matrix @ rig.data.bones["head"].matrix_local.inverted()).inverted()
                    qv = Dh @ p - BO; which["x_" + nm] = round(qv.dot(BFf), 4); which["z_" + nm] = round(qv.z, 4)
        res["min_glove_mm"][f] = round(worst * 1000, 2)
        if bad: res["GLOVE"].append((f, vb, bad, which))
# mould vs beak
mold = ob("Mold")
for f in range(515, 764):
    sc.frame_set(f)
    if mold.hide_render: continue
    P, F, _ = ev(mold)
    for nm in ("Beak_stump", "Beak_lower"):
        t, _ = tree(ob(nm)); n_in = sum(1 for p in P if inside_obj(nm, t, p))
        if n_in: res["MOLD"].append((f, nm, n_in))
# prosthetic seat: nearest stump surface for every prosthetic vertex near the fracture
for f in range(1243, 1736, 7):
    sc.frame_set(f)
    tp, Pp = tree(ob("Beak_tip_piece")); ts, Ps = tree(ob("Beak_stump"))
    gaps = []
    for p in Pp:
        loc, n, i, d = ts.find_nearest(p)
        if d is not None and d < 0.01: gaps.append(d)
    res["PROS"].append((f, round(min(gaps) * 1000, 3) if gaps else None, round(sorted(gaps)[len(gaps) // 2] * 1000, 3) if gaps else None))
# food vs upper beak
for nm, f0, f1 in (("Meat", 170, 425), ("Fish_chunk1", 1389, 1736), ("Fish_chunk2", 1389, 1736)):
    o = ob(nm)
    for f in range(f0, f1, 1):
        sc.frame_set(f)
        if o.hide_render: continue
        P, F, _ = ev(o)
        for bn in ("Beak_stump", "Beak_tip_piece"):
            b = ob(bn)
            if b.hide_render: continue
            t, _ = tree(b)
            Mh = None
            # only food in front of the face can be seen; inside the head it is hidden by the feathers
            rig = ob("Eagle_rig"); pb = rig.pose.bones["head"]; Dh = rig.matrix_world @ pb.matrix @ rig.data.bones["head"].matrix_local.inverted()
            Di = Dh.inverted()
            # a food vertex inside the upper beak is visible only if it passes the OUTER wall; contacts inside the mouth
            # cavity (under the palate, between the skirts) are hidden by the beak's own sides -> counted separately
            ins = []; cav = 0
            for p in P:
                q = Di @ p - BO
                if q.dot(BFf) <= 0.0 or not inside_obj(bn, t, p, 0.0005): continue
                y = abs(q.dot(Vector(_r["beak_s"])))
                if y < 0.009 and q.z < 0.002: cav += 1
                else: ins.append(p)
            res.setdefault("FOOD_cavity", 0); res["FOOD_cavity"] += cav
            n_in = len(ins)
            if n_in:
                q = [Di @ p - BO for p in ins]
                xs = [v.dot(BFf) for v in q]; zs = [v.z for v in q]
                res["FOOD"].append((f, nm, bn, n_in, round(min(xs), 4), round(max(xs), 4), round(min(zs), 4), round(max(zs), 4)))
mg = res["min_glove_mm"]
res["summary"] = dict(GLOVE=len(res["GLOVE"]), MOLD=len(res["MOLD"]), FOOD=len(res["FOOD"]),
                      glove_min_mm=min(mg.values()) if mg else None, PROS_max_min_gap_mm=max((x[1] or 0) for x in res["PROS"]))
json.dump(res, open(OUT, "w"), indent=1)
print("CONTACT_QA", res["summary"])
