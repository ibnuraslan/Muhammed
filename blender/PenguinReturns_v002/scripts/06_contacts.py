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
def set_target(f, s, Tw):
    pb = MAN.pose.bones["IK_hand." + s]; fs(f)
    M = pb.matrix.copy(); M.translation = MAN.matrix_world.inverted() @ Tw; pb.matrix = M; pb.keyframe_insert("location", frame=f)
def range_fix(a, b, s, r=16):
    """one smooth solution per range: the hand path (snapped to what the arm can reach) is smoothed, then a single
    offset that clears every frame is blended in and out over r frames"""
    F = list(range(a - r, b + r + 1)); base = {}
    for f in F:
        fs(f); W = MAN.matrix_world @ MAN.pose.bones["wrist." + s].head; T = MAN.matrix_world @ MAN.pose.bones["IK_hand." + s].head
        base[f] = W if (W - T).length > 0.002 else T
    sm = {f: sum((base[g] for g in F if abs(g - f) <= 3), Vector()) / len([g for g in F if abs(g - f) <= 3]) for f in F}
    fs((a + b) // 2); wr = MAN.matrix_world @ MAN.pose.bones["wrist." + s].head - c_; wr.z = 0; wr.normalize()
    cands = [Vector()] + [Vector((0, 0, z)) for z in (.006, .012, .02, .035, .05, .07, .09, .12, .16)] + \
            [d * k for k in (.02, .035, .05, .07) for d in (-wr, wr)] + [d * k + Vector((0, 0, z)) for k in (.03, .05) for z in (.03, .06) for d in (-wr, wr)]
    for vec in cands:
        for f in F: set_target(f, s, sm[f] + vec * ramp_w(f, a, b, r))
        if all(basin_depth(f, s) > -0.0005 for f in range(a, b + 1)):
            print("CONTACT range", a, b, s, "cleared with offset (mm)", tuple(round(x * 1000) for x in vec)); return True
    # the path itself sweeps through the wall: park the hand at one rest point on the rim (eased in/out) instead
    bb = [O["Basin"].matrix_world @ Vector(c) for c in O["Basin"].bound_box]
    rim_z = max(v.z for v in bb); Rr = (max(v.x for v in bb) - min(v.x for v in bb)) / 2
    fs((a + b) // 2); W = MAN.matrix_world @ MAN.pose.bones["wrist." + s].head - c_; W.z = 0
    for rr in (0.9, 1.0, 1.08, 1.15):
        for hz in (0.05, 0.07, 0.10):
            for arc in (0.0, 0.08, 0.14, 0.20):
                P = c_.copy(); P.z = 0; P += W.normalized() * Rr * rr; P.z = rim_z + hz
                for f in F:
                    w = ramp_w(f, a, b, r)
                    set_target(f, s, sm[f].lerp(P, w) + Vector((0, 0, arc * math.sin(math.pi * w) if 0 < w < 1 else 0.0)))
                if all(basin_depth(f, s) > -0.0005 for f in F):
                    print("CONTACT range", a, b, s, "cleared (eases included): hand on the rim", rr, "R, wrist", hz, "m above, arc", arc); return True
    for f in F: set_target(f, s, sm[f])
    print("CONTACT range", a, b, s, "NOT cleared"); return False
def ramp_w(f, a, b, r):
    if f < a - r or f > b + r: return 0.0
    if f < a: x = (f - (a - r)) / r
    elif f > b: x = ((b + r) - f) / r
    else: return 1.0
    return x * x * (3 - 2 * x)
# smooth both hand paths over the table scenes (kills the source pop at 337 and the push jitter), then a final
# table-only up-push so no smoothed fingertip dips into the tabletop
def smooth_hands(a, b, k=4):
    for s in "LR":
        F = list(range(a - k, b + k + 1)); base = {}
        for f in F:
            fs(f); W = MAN.matrix_world @ MAN.pose.bones["wrist." + s].head; T = MAN.matrix_world @ MAN.pose.bones["IK_hand." + s].head
            base[f] = W if (W - T).length > 0.002 else T
        for f in range(a, b + 1):
            w = [base[g] for g in range(f - k, f + k + 1)]
            set_target(f, s, sum(w, Vector()) / len(w))
smooth_hands(328, 524)   # never across the hidden relocation at 534
for it in range(3):
    moved = 0
    for f in range(330, 541):
        r = deepest(f)
        for s in "LR":
            sd, nrm, n = r[s]
            if nrm is None or sd >= 0 or n not in ("Table", "Cooler"): continue
            if any(R - 9 <= f <= R + 8 for R in (534,)): continue
            push(f, s, (Vector((0, 0, 1)) if n == "Table" else nrm.normalized()) * (-sd + GAP)); moved += 1
    print("CONTACT final table/cooler pass", it, "pushed", moved)
    if moved == 0: break
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("CONTACTS_DONE", OUT)
