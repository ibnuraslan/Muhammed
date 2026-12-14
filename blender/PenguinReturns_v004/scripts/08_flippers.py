"""PenguinReturns v004: flippers never pass through his hands, arms or body (replaces 07 section 4).
blender --factory-startup -b g.blend --python 08_flippers.py -- out.blend          (pass 1)
blender --factory-startup -b out.blend --python 08_flippers.py -- out2.blend nocalm  (pass 2: the frames still touching)

07's flipper test indexed base-mesh faces on the SUBDIVIDED evaluated mesh, so it tested the wrong faces and left the
flippers through his hand and forearm (161-191, 291-316). Here the test runs on the armature-only mesh (subsurf off
while testing), on every frame the penguin is within 1.4 m of him:
1. near him the flapping is calmed (70 % toward a 21-frame average), so no ghosted flipper smears over his hand;
2. per frame, the flipper is turned rigidly about its shoulder (26 axes x 0-120 deg) to the smallest turn that clears
   his body and clothes without sinking further into the penguin, preferring the previous frame's turn;
3. the turn is dilated +-6 frames and smoothed, keyed on every frame, then re-verified on the real deformed mesh."""
import bpy, sys, math
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
ARGS = sys.argv[sys.argv.index("--") + 1:]; OUT = ARGS[0]; CALM = "nocalm" not in ARGS   # 2nd pass: nocalm
sc = bpy.context.scene; O = bpy.data.objects; END = sc.frame_end
MAN, PENG = O["Man"], O["Peng"]; BODY, CLOTH, PB = O["Man.body"], O["Man.clothes"], O["Peng.body"]
def log(*x): print("F8", *x, flush=True)
def fs(f): sc.frame_set(int(f))
def wb(r, b, t=False): pb = r.pose.bones[b]; return r.matrix_world @ (pb.tail if t else pb.head)
def fcurves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action: return []
    return [fc for L in ad.action.layers for st in L.strips for cb in st.channelbags for fc in cb.fcurves]
def ss(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def cam_cuts():
    out = set()
    for fc in fcurves(sc.camera):
        for k in fc.keyframe_points:
            if k.interpolation == 'CONSTANT': out.add(int(round(k.co.x)) + 1)
    return sorted(out)
CUTS = cam_cuts()
def seg(f): return sum(1 for c in CUTS if f >= c)
subd = [m for m in PB.modifiers if m.type == 'SUBSURF']
for m in subd: m.show_viewport = False                       # restored before saving
# flipper vertex / face sets on the (armature-only) mesh: same topology as the base mesh now
FV, FF, BF = {}, {}, None
allflip = set()
for s in "LR":
    gi = {g.index for g in PB.vertex_groups if g.name.startswith("flip") and g.name.endswith("." + s)}
    FV[s] = {v.index for v in PB.data.vertices if any(g.group in gi and g.weight > 0.5 for g in v.groups)}
    FF[s] = [tuple(p.vertices) for p in PB.data.polygons if all(i in FV[s] for i in p.vertices)]
    allflip |= FV[s]
BF = [tuple(p.vertices) for p in PB.data.polygons if not any(i in allflip for i in p.vertices)]
log("flipper faces", {s: len(FF[s]) for s in "LR"}, "penguin body faces", len(BF), "cuts", CUTS)
def peng_verts():
    dg = bpy.context.evaluated_depsgraph_get(); e = PB.evaluated_get(dg); m = e.to_mesh()
    vs = [e.matrix_world @ v.co for v in m.vertices]; e.to_mesh_clear(); return vs
def man_bvh():
    dg = bpy.context.evaluated_depsgraph_get(); vs, ps = [], []
    for ob in (BODY, CLOTH):
        e = ob.evaluated_get(dg); m = e.to_mesh(); o0 = len(vs)
        vs += [e.matrix_world @ v.co for v in m.vertices]; ps += [tuple(i + o0 for i in p.vertices) for p in m.polygons]
        e.to_mesh_clear()
    return BVHTree.FromPolygons(vs, ps)
def near(f):
    fs(f); return (wb(PENG, "root") - wb(MAN, "root")).length < 1.4
FR = [f for f in range(1, END + 1) if near(f)]
FRS = set(FR)
log("frames near him", len(FR))

# ---- 1. calm the flapping near him (flip1 and flip2 of both sides)
def qcurves(bone):
    d = {fc.array_index: fc for fc in fcurves(PENG) if fc.data_path == 'pose.bones["%s"].rotation_quaternion' % bone}
    return [d[i] for i in range(4)]
def qeval(fcs, f): return Quaternion([fc.evaluate(f) for fc in fcs]).normalized()
for bone in (("flip1.L", "flip1.R", "flip2.L", "flip2.R") if CALM else ()):
    fcs = qcurves(bone); base = {f: qeval(fcs, f) for f in range(1, END + 1)}
    new = {}
    for f in FR:
        acc = Vector((0, 0, 0, 0)); ref = base[f]
        for g in range(f - 10, f + 11):
            if 1 <= g <= END and seg(g) == seg(f):
                q = base[g]; v = Vector(q)
                if v.dot(Vector(ref)) < 0: v = -v
                acc += v
        avg = Quaternion(acc).normalized()
        # fade the calming in/out over 8 frames at the edges of the near range
        w = 0.7 * min(1.0, min(sum(1 for g in range(f - 8, f + 1) if g in FRS), sum(1 for g in range(f, f + 9) if g in FRS)) / 8.0)
        new[f] = base[f].slerp(avg, w)
    for f, q in new.items():
        for i in range(4): fcs[i].keyframe_points.insert(f, q[i], options={'FAST'})
    for fc in fcs: fc.update()
log("flapping calmed near him")

# ---- 2. per-frame clearance turn about the flipper shoulder
AX = []
for x in (-1, 0, 1):
    for y in (-1, 0, 1):
        for z in (-1, 0, 1):
            if (x, y, z) != (0, 0, 0): AX.append(Vector((x, y, z)).normalized())
ANG = list(range(10, 121, 10))
def count(vs, faces, other): return len(BVHTree.FromPolygons(vs, faces).overlap(other))
CH = {s: {} for s in "LR"}      # frame -> world rotation quaternion (about the flip1 head)
need = {s: [] for s in "LR"}
for f in FR:
    fs(f); MB = man_bvh(); vs = peng_verts()
    pbt = BVHTree.FromPolygons(vs, BF)
    for s in "LR":
        idx = sorted(FV[s]); loc = {i: k for k, i in enumerate(idx)}
        fv = [vs[i] for i in idx]; faces = [tuple(loc[i] for i in p) for p in FF[s]]
        n0 = count(fv, faces, MB)
        if n0 == 0: continue
        need[s].append(f)
        H = wb(PENG, "flip1." + s); p0 = count(fv, faces, pbt)
        prev = CH[s].get(f - 1)
        best = None
        for ang in ANG:
            for ax in AX:
                q = Quaternion(ax, math.radians(ang)); M = q.to_matrix()
                rv = [H + M @ (v - H) for v in fv]
                nm = count(rv, faces, MB); npg = count(rv, faces, pbt)
                score = nm * 10 + max(0, npg - p0) * 2 + ang / 10.0
                if prev is not None: score += q.rotation_difference(prev).angle * 180 / math.pi / 15.0
                if best is None or score < best[0]: best = (score, q, nm, ang)
            if best and best[2] == 0 and best[3] <= ang - 20: break
        CH[s][f] = best[1]
log("overlap frames before", {s: len(v) for s, v in need.items()})
# dilate + smooth the turn (in a consistent hemisphere), never across a camera cut
SM = {s: {} for s in "LR"}
for s in "LR":
    raw = {}
    for f in range(1, END + 1):
        cand = [(abs(g - f), CH[s][g]) for g in range(f - 6, f + 7) if g in CH[s] and seg(g) == seg(f)]
        raw[f] = min(cand, key=lambda c: c[0])[1] if cand else Quaternion()
    for f in range(1, END + 1):
        acc = Vector((0, 0, 0, 0)); n = 0
        for g in range(f - 4, f + 5):
            if 1 <= g <= END and seg(g) == seg(f):
                v = Vector(raw[g]);  v = -v if v.w < 0 else v; acc += v; n += 1
        SM[s][f] = Quaternion(acc / n).normalized()
# key: apply the world turn on top of the (calmed) pose, every frame where it is not identity
nk = 0
for s in "LR":
    nm = "flip1." + s; pb = PENG.pose.bones[nm]
    frs = [f for f in range(1, END + 1) if SM[s][f].angle > math.radians(0.5)]
    keyed = {}
    for f in frs:
        fs(f); H = wb(PENG, nm)
        A = PENG.matrix_world; Rw = SM[s][f].to_matrix().to_4x4()
        Mw = A @ pb.matrix
        Mw2 = Matrix.Translation(H) @ Rw @ Matrix.Translation(-H) @ Mw
        pb.matrix = A.inverted() @ Mw2; bpy.context.view_layer.update()
        keyed[f] = pb.rotation_quaternion.copy()
    fcs = qcurves(nm)
    for f, q in keyed.items():
        for i in range(4): fcs[i].keyframe_points.insert(f, q[i], options={'FAST'})
    for fc in fcs: fc.update()
    nk += len(keyed)
    log("flipper", s, "turned on", len(keyed), "frames, max", round(max([SM[s][f].angle for f in frs] or [0]) * 180 / math.pi), "deg")
# ---- 3. verify on the real (armature) mesh, every near frame
left = {s: [] for s in "LR"}
for f in FR:
    fs(f); MB = man_bvh(); vs = peng_verts()
    for s in "LR":
        idx = sorted(FV[s]); loc = {i: k for k, i in enumerate(idx)}
        n = count([vs[i] for i in idx], [tuple(loc[i] for i in p) for p in FF[s]], MB)
        if n: left[s].append((f, n))
log("overlap left", left)
for m in subd: m.show_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("F8_DONE", OUT)
