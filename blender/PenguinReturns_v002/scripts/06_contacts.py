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
# the cooler model's open lid stood on HIS side of the box, so his reaching hand passed through it:
# mirror the cooler body in X about its centre (lid hinge now on the far side); the logo decal is unparented first
lg = O["Logo_Cooler"]; Mw = lg.matrix_world.copy(); lg.parent = None; lg.matrix_world = Mw
co_ = O["Cooler"]
if co_.data.users > 1: co_.data = co_.data.copy()
cx = sum(v.co.x for v in co_.data.vertices) / len(co_.data.vertices)
xs = [v.co.x for v in co_.data.vertices]; cx = (min(xs) + max(xs)) / 2
for v in co_.data.vertices: v.co.x = 2 * cx - v.co.x
co_.data.flip_normals(); co_.data.update()
print("CONTACT cooler mirrored in X (lid hinge to the far side), logo kept on the front")
T_TOP = sc["T_TOP"]; TB = [O["Table"].matrix_world @ Vector(c) for c in O["Table"].bound_box]
TLO = Vector((min(v.x for v in TB), min(v.y for v in TB), 0)); THI = Vector((max(v.x for v in TB), max(v.y for v in TB), 0))
def deepest(f):
    """per side: (signed distance, normal) of the deepest hand vertex inside any surface"""
    fs(f); dg = bpy.context.evaluated_depsgraph_get(); e = BODY.evaluated_get(dg); m = e.to_mesh()
    P = {s: [e.matrix_world @ m.vertices[i].co for i in HV[s]] for s in "LR"}; e.to_mesh_clear()
    T = {n: bvh_of(O[n]) for n in SURF}; res = {}
    for s in "LR":
        best = (1.0, None, None)
        for n, t in T.items():
            for p in P[s]:
                if n == "Table" and TLO.x < p.x < THI.x and TLO.y < p.y < THI.y and T_TOP - 0.07 < p.z < T_TOP:
                    sd = p.z - T_TOP                            # under the tabletop: out is straight up
                    if sd < best[0]: best = (sd, Vector((0, 0, 1)), n)
                    continue
                co, nrm, idx, d = t.find_nearest(p, 0.06)
                if co is None: continue
                sd = d if (p - co).dot(nrm) >= 0 else -d
                if nrm.z > 0.5: nrm = Vector((0, 0, 1))
                if n == "Basin" and sd < 0 and abs(nrm.z) < 0.5:
                    # thin solidified wall: move toward the side of the wall the wrist is on (inside or outside the basin)
                    c_ = O["Basin"].matrix_world.translation; rad = p - c_; rad.z = 0
                    wr = MAN.matrix_world @ MAN.pose.bones["wrist." + s].head - c_; wr.z = 0
                    nrm = rad.normalized() if wr.length > rad.length else -rad.normalized()
                elif n == "Basin" and sd < 0:
                    nrm = Vector((0, 0, 1))                     # the floor: up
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
# last resort for the few frames a directional push cannot clear (fingertip inside the 3 mm basin shell):
# try small offsets of that hand, keep the first one the scan's own parity-confirmed measure calls clean
BT = None
def basin_depth(f, s):
    global BT
    fs(f); dg = bpy.context.evaluated_depsgraph_get(); e = BODY.evaluated_get(dg); m = e.to_mesh()
    P = [e.matrix_world @ m.vertices[i].co for i in HV[s]]; e.to_mesh_clear(); t = bvh_of(O["Basin"]); worst = 0.0
    for p in P:
        co, nrm, idx, d = t.find_nearest(p, 0.03)
        if co is None or (p - co).dot(nrm) >= 0: continue
        ins = 0
        for dv in (Vector((0, 0, 1)), Vector((1, 0, 0)), Vector((0, -1, 0))):
            o_, hits = p.copy(), 0
            for _ in range(12):
                loc, nn, ii, dd = t.ray_cast(o_, dv, 3.0)
                if loc is None: break
                hits += 1; o_ = loc + dv * 1e-5
            ins += hits % 2
        if ins >= 2: worst = min(worst, -d)
    return worst
c_ = O["Basin"].matrix_world.translation
fixed = 0; left = []
for f in list(range(330, 372)) + list(range(452, 475)):
    for s in "LR":
        if basin_depth(f, s) > -0.0005: continue
        fs(f); Wr_ = MAN.matrix_world @ MAN.pose.bones["wrist." + s].head; Tg_ = MAN.matrix_world @ MAN.pose.bones["IK_hand." + s].head
        if (Wr_ - Tg_).length > 0.002: push(f, s, Wr_ - Tg_)     # target beyond reach: snap it onto the wrist first
        fs(f); wr = MAN.matrix_world @ MAN.pose.bones["wrist." + s].head - c_; wr.z = 0; wr.normalize()
        ok = False
        for v in ((0, 0, .003), (0, 0, .006), "in4", "out4", "in4up3", "out4up3", (0, 0, .010), "in8", "out8",
                  "in20", "out20", "in35", "out35", (0, 0, .05), "in50", (0, 0, .09), "out50", (0, 0, .13), "in70", (0, 0, .16)):
            if isinstance(v, str):
                k = float(v[v.find("n") + 1 if v.startswith("in") else 3:].split("up")[0]) / 1000
                vec = (-wr if v.startswith("in") else wr) * k + (Vector((0, 0, .003)) if "up" in v else Vector())
            else: vec = Vector(v)
            push(f, s, vec)
            if basin_depth(f, s) > -0.0005: ok = True; break
            push(f, s, -vec)
        if ok: fixed += 1
        else: left.append((f, s))
print("CONTACT basin brute force fixed", fixed, "left", left[:20])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("CONTACTS_DONE", OUT)
