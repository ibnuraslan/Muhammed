"""PenguinReturns v004: steady flipper pose for every stretch still touching him after 08_flippers.py (pass 1).
blender --factory-startup -b h.blend --python 09_flipper_runs.py -- out.blend

For each stretch of frames where a flipper still overlaps his body or clothes (gaps <= 8 frames merged, padded 4):
one rotation about the flipper shoulder plus, if needed, a fold toward the shoulder (flip1 scale >= 0.45, e.g. where
the flipper is pinned between the penguin and his chest during the lift) that clears EVERY frame of the stretch;
eased in and out over 8 frames, keyed every frame, then verified on the real armature mesh. Repeats until clean
(max 4 rounds). "Touching" = intersecting or within 2.5 cm of his body/clothes. Every round re-solves each (merged) stretch from the ORIGINAL pose, so turns never stack.
Step 0, the lift (150-195): the penguin is held pressed into his tee, so the flipper root sits inside the shirt and no
turn can clear it; the penguin root and both of his hand targets move together, horizontally away from his chest, by
the smallest offset that clears (eased in, held to the 196 camera cut)."""
import bpy, sys, math
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; O = bpy.data.objects; END = sc.frame_end
MAN, PENG = O["Man"], O["Peng"]; BODY, CLOTH, PB = O["Man.body"], O["Man.clothes"], O["Peng.body"]
def log(*x): print("F9", *x, flush=True)
def fs(f): sc.frame_set(int(f))
def wb(r, b, t=False): pb = r.pose.bones[b]; return r.matrix_world @ (pb.tail if t else pb.head)
def fcurves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action: return []
    return [fc for L in ad.action.layers for st in L.strips for cb in st.channelbags for fc in cb.fcurves]
def ss(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def ramp_w(f, a, b, r):
    if f < a - r or f > b + r: return 0.0
    if f < a: return ss((f - (a - r)) / r)
    if f > b: return ss(((b + r) - f) / r)
    return 1.0
subd = [m for m in PB.modifiers if m.type == 'SUBSURF']
for m in subd: m.show_viewport = False
FV, FF = {}, {}; allflip = set()
for s in "LR":
    gi = {g.index for g in PB.vertex_groups if g.name.startswith("flip") and g.name.endswith("." + s)}
    FV[s] = sorted(v.index for v in PB.data.vertices if any(g.group in gi and g.weight > 0.5 for g in v.groups))
    loc = {i: k for k, i in enumerate(FV[s])}
    FF[s] = [tuple(loc[i] for i in p.vertices) for p in PB.data.polygons if all(i in loc for i in p.vertices)]
    allflip |= set(FV[s])
BF = [tuple(p.vertices) for p in PB.data.polygons if not any(i in allflip for i in p.vertices)]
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
def count(vs, faces, other): return len(BVHTree.FromPolygons(vs, faces).overlap(other))
MARGIN = 0.025      # a flipper lying ON his forearm reads as passing through it: keep 2.5 cm of air
WASH = (241, 330)   # the wash close-up: a flipper in front of his forearm reads as through it -> 8 cm of air
def mg(f): return 0.08 if WASH[0] <= f <= WASH[1] else MARGIN
def near(vs, faces, man, m=MARGIN):
    n = len(BVHTree.FromPolygons(vs, faces).overlap(man))
    return n + sum(1 for v in vs if man.find_nearest(v, m)[0] is not None)
FR = []
for f in range(1, END + 1):
    fs(f)
    if (wb(PENG, "root") - wb(MAN, "root")).length < 1.4: FR.append(f)
def scan(frames):
    bad = {s: [] for s in "LR"}
    for f in frames:
        fs(f); MB = man_bvh(); vs = peng_verts()
        for s in "LR":
            if near([vs[i] for i in FV[s]], FF[s], MB, mg(f)): bad[s].append(f)
    return bad
def franges(frs, gap=8, pad=4):
    out = []
    for f in sorted(frs):
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return [(max(1, a - pad), min(END, b + pad)) for a, b in out]
AX = [Vector((x, y, z)).normalized() for x in (-1, 0, 1) for y in (-1, 0, 1) for z in (-1, 0, 1) if (x, y, z) != (0, 0, 0)]
ANG = [0] + list(range(15, 166, 15)); SCL = [1.0, 0.8, 0.62, 0.45]
# ---- 0. the lift: penguin + his hands off his tee
def fc_loc(rig, bn): 
    d = {fc.array_index: fc for fc in fcurves(rig) if fc.data_path == 'pose.bones["%s"].location' % bn}; return [d[i] for i in range(3)]
def cloth_bvh():
    dg = bpy.context.evaluated_depsgraph_get(); e = CLOTH.evaluated_get(dg); m = e.to_mesh()
    t = BVHTree.FromPolygons([e.matrix_world @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]); e.to_mesh_clear(); return t
LA, LB, CUTF = 150, 195, 196
lift_bad = [f for f in range(LA, LB + 1) if (lambda: (fs(f), 0)[1])() == 0 and
            (lambda C, vs: any(count([vs[i] for i in FV[s]], FF[s], C) for s in "LR"))(cloth_bvh(), peng_verts())]
if lift_bad:
    a0 = lift_bad[0]
    def wlift(f): return 0.0 if f >= CUTF else (1.0 if f >= a0 else ss((f - (a0 - 10)) / 10.0))
    AW = {}
    for f in range(a0 - 10, CUTF):
        fs(f); d = wb(PENG, "root") - wb(MAN, "spine05"); d.z = 0; AW[f] = d.normalized()
    BONES = [(PENG, "root"), (MAN, "IK_hand.L"), (MAN, "IK_hand.R")]
    base = {(r.name, bn, f): r.pose.bones[bn].matrix.copy() for r, bn in BONES for f in range(a0 - 10, CUTF) if not fs(f)}
    def apply(amount):
        for f in range(a0 - 10, CUTF):
            fs(f)
            for r, bn in BONES:
                pb = r.pose.bones[bn]; M = base[(r.name, bn, f)].copy()
                M.translation += r.matrix_world.inverted().to_3x3() @ (AW[f] * amount * wlift(f)); pb.matrix = M
                bpy.context.view_layer.update(); pb.keyframe_insert("location", frame=f)
        for r, bn in BONES:
            for fc in fc_loc(r, bn):
                for k in fc.keyframe_points:
                    if abs(k.co.x - (CUTF - 1)) < 1e-3: k.interpolation = 'CONSTANT'
    res = {}
    for amount in (0.0, 0.02, 0.04, 0.06):
        apply(amount); left_ = 0
        for f in lift_bad:
            fs(f); C = cloth_bvh(); vs = peng_verts()
            left_ += sum(count([vs[i] for i in FV[s]], FF[s], C) for s in "LR")
        log("lift push", amount, "flipper-in-tee faces left", left_); res[amount] = left_
    chosen = min(res, key=lambda k: (res[k], k)); apply(chosen)      # the push only stays if it actually helps
    log("lift: penguin + hands moved", chosen, "m off his tee on", a0, "-", CUTF - 1)
BASEQ = {s: {} for s in "LR"}
for f in range(1, END + 1):
    fs(f)
    for s in "LR": BASEQ[s][f] = PENG.pose.bones["flip1." + s].rotation_quaternion.copy()
ALLBAD = {s: set() for s in "LR"}
bad = scan(FR); log("round 0 overlap frames", {s: len(v) for s, v in bad.items()})
for rnd_ in range(1, 5):
    if not any(bad.values()): break
    for s in "LR":
        nm = "flip1." + s; pb = PENG.pose.bones[nm]
        ALLBAD[s] |= set(bad[s])
        rr = [r for r in franges(ALLBAD[s]) if any(r[0] <= f <= r[1] for f in bad[s])]
        for a, b in rr:
            # back to the original pose on this stretch (no stacking), then solve
            for f in range(max(1, a - 8), min(END, b + 8) + 1):
                pb.rotation_quaternion = BASEQ[s][f]; pb.scale = Vector((1, 1, 1))
                pb.keyframe_insert("rotation_quaternion", frame=f); pb.keyframe_insert("scale", frame=f)
            samp = list(range(a, b + 1))
            data = []
            for f in samp:
                fs(f); vs = peng_verts()
                fv = [vs[i] for i in FV[s]]; H = wb(PENG, nm)
                data.append((fv, H, man_bvh(), BVHTree.FromPolygons(vs, BF), count(fv, FF[s], BVHTree.FromPolygons(vs, BF)), mg(f)))
            best = None
            for sc_ in SCL:
                for ang in ANG:
                    for ax in (AX if ang else AX[:1]):
                        M = Quaternion(ax, math.radians(ang)).to_matrix() * sc_
                        tot = 0; selfp = 0
                        for fv, H, MB, PT, p0, m_ in data:
                            rv = [H + M @ (v - H) for v in fv]
                            tot += near(rv, FF[s], MB, m_)
                            if tot > (best[1] if best else 1e9): break
                            selfp += max(0, count(rv, FF[s], PT) - p0)
                        score = tot * 100 + selfp * 2 + ang / 15.0 + (1 - sc_) * 40
                        if best is None or score < best[0]: best = (score, tot, ang, ax, sc_)
                if best and best[1] == 0: break        # smallest fold that clears
            _, tot, ang, ax, sc_ = best
            # key: eased turn + fold on top of the current pose, every frame of the stretch +-8
            keyf = list(range(max(1, a - 8), min(END, b + 8) + 1)); base = {}
            for f in keyf:
                fs(f); base[f] = (pb.matrix.copy(), wb(PENG, nm))
            for f in keyf:
                w = ramp_w(f, a, b, 8); fs(f)
                Mb, H = base[f]; A = PENG.matrix_world
                Rw = Quaternion(ax, math.radians(ang * w)).to_matrix().to_4x4()
                pb.matrix = A.inverted() @ Matrix.Translation(H) @ Rw @ Matrix.Translation(-H) @ A @ Mb
                pb.scale = Vector([1 + (sc_ - 1) * w] * 3)
                bpy.context.view_layer.update()
                pb.keyframe_insert("rotation_quaternion", frame=f); pb.keyframe_insert("scale", frame=f)
            # make sure the fold returns to 1 outside the stretch
            for f in (keyf[0] - 1, keyf[-1] + 1):
                if 1 <= f <= END:
                    fs(f); pb.scale = Vector((1, 1, 1)); pb.keyframe_insert("scale", frame=f)
            log("round", rnd_, "flipper", s, a, b, "turn", ang, "deg about", tuple(round(x, 2) for x in ax), "fold", sc_, "est overlap", tot)
    bad = scan(FR); log("round", rnd_, "overlap left", {s: v for s, v in bad.items()})
# scale keys are on every frame of the stretches; elsewhere flip1 scale stays 1
for m in subd: m.show_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("F9_DONE", OUT)
