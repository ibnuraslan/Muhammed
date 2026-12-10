"""LakeSword v004: FINGER FIX. Every fingertip that touches a surface ends 0-3 mm above it (target 1.5 mm), never inside.

blender -b in.blend --python 40_finger_fix_v004.py -- scan.json out.blend

Input: a finger_scan.py report of the same file. Two fixes:

PUSH (a tip inside anything except the prop this hand holds: own jeans/trousers, own thigh, the other hand, a table...)
    The IK_hand target is baked to every frame of the affected range (+-6 frames), then per frame the hand is moved
    out along the exit direction of its deepest tip (tip -> nearest surface point) until that tip sits 1.5 mm off the
    surface (up to 6 passes, it re-measures every pass). The offsets are smoothed over 7 frames and re-solved, so the
    hand never jitters and never ends inside. A held prop follows the hand (Child Of the wrist), so the grip is kept.

CURL (a tip inside the held sword or hovering 3-8 mm off it)
    The finger's three joints are re-curled (extra flex about each joint's local X, split 30/40/30) by bisection until
    the tip sits 1.5 mm off the grip, keyed every 3 frames over the hold. The joint Limit Rotation constraints stay.

The scan is re-run afterwards (finger_scan.py) and its numbers go into the README.
"""
import bpy, sys, os, json, math
from mathutils import Vector, Quaternion
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); PIPE = os.path.join(HERE, "..", "..", "pipeline")
exec(open(os.path.join(PIPE, "contact_lib.py")).read())
a = sys.argv[sys.argv.index("--") + 1:]
SCAN, OUT = a[0], a[1]
ONLY = a[2].split(",") if len(a) > 2 and a[2] != "all" else None          # e.g. Girl.L,Dad.R
FR = tuple(int(x) for x in a[3].split("-")) if len(a) > 3 and a[3] != "all" else None   # limit to a frame window
EXPORT = a[4] if len(a) > 4 else None     # json of the changed fcurves (for 41_merge_fix_v004.py when hands run in parallel)
sc = bpy.context.scene
TARGET = 0.0015; LO = 0.0005; PAD = 6

scan = json.load(open(SCAN)); STEP = scan["step"]
chars, info = build_info()
held = held_map(chars)

def ranges_of(frames, gap):
    fr = sorted(set(frames)); out = []
    for f in fr:
        if out and f - out[-1][1] <= gap: out[-1][1] = f
        else: out.append([f, f])
    return out

PASS2 = os.environ.get("FIX_PASS2") == "1"     # pass 2: anything still inside after the push is opened finger-wise too
push, curl, targets = {}, {}, {}
for r in scan["rows"]:
    k = (r["char"], r["hand"])
    if r["char"] not in info: continue
    if ONLY and "%s.%s" % k not in ONLY: continue
    if FR and (r["f1"] < FR[0] or r["f0"] > FR[1]): continue
    hp = held.get(k, [])
    frames = list(range(r["f0"], r["f1"] + 1))
    if r["surf"] in hp:
        if r["cls"] == "INSIDE" or r["cls"] == "HOVER":
            curl.setdefault(k, []).extend(frames); targets.setdefault(k, set()).update(hp)
    elif r["cls"] == "INSIDE":
        push.setdefault(k, []).extend(frames)
        if PASS2: curl.setdefault(k, []).extend(frames); targets.setdefault(k, set()).add(r["surf"])

def fcurves(obj):
    ad = obj.animation_data
    return ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves

def bake_bone(arm, bone, f0, f1, props=("location", "rotation_quaternion")):
    """key the bone's current (fcurve-evaluated) basis values on every frame f0..f1 so later per-frame edits stay local"""
    pb = arm.pose.bones[bone]; vals = {}
    for f in range(f0, f1 + 1):
        sc.frame_set(f); vals[f] = (pb.location.copy(), pb.rotation_quaternion.copy())
    for f, (l, q) in vals.items():
        pb.location = l; pb.rotation_quaternion = q
        if "location" in props: pb.keyframe_insert("location", frame=f, group=bone)
        pb.keyframe_insert("rotation_quaternion", frame=f, group=bone)
    return vals

log = []
# ======================================================================================= PUSH
for (cn, s), frames in sorted(push.items()):
    I = info[cn]; arm = I["arm"]; bone = "IK_hand." + s; pb = arm.pose.bones[bone]
    rest3 = arm.data.bones[bone].matrix_local.to_3x3(); inv3 = arm.matrix_world.to_3x3().inverted()
    excl = set(held.get((cn, s), []))
    for a0, a1 in ranges_of(frames, STEP * 2 + 1):
        f0, f1 = max(sc.frame_start, a0 - PAD), min(sc.frame_end, a1 + PAD)
        base = bake_bone(arm, bone, f0, f1)
        off = {f: Vector() for f in range(f0, f1 + 1)}
        def solve(f, start):
            o = start.copy(); surf = None
            for it in range(7):
                pb.location = base[f][0] + rest3.inverted() @ (inv3 @ o); pb.keyframe_insert("location", frame=f, group=bone)
                sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
                pts = tip_points(I, s, dg)
                if pts is None: break
                if surf is None: surf = Surfaces(info, dg)        # only this hand moves between passes
                rep = tip_report(I, s, surf, pts, exclude=excl, near=0.008)
                ins = [(d, p, loc, sn) for d, sn, p, loc in rep.values() if d < LO]
                if not ins: break
                d, p, loc, sn = min(ins, key=lambda x: x[0])
                ex = (loc - p) if d < 0 else (p - loc)
                if ex.length < 1e-6: ex = Vector((0, 0, 1))
                o += ex.normalized() * (TARGET - d)
                if o.length > 0.08: o = o.normalized() * 0.08; break
            return o
        for f in range(f0, f1 + 1):
            off[f] = solve(f, Vector())
        # smooth (7 frames), then re-solve from the smoothed offsets so nothing ends inside
        sm = {}
        for f in range(f0, f1 + 1):
            w = [off[g] for g in range(max(f0, f - 3), min(f1, f + 3) + 1)]
            sm[f] = sum(w, Vector()) / len(w)
        worst = 0.0
        for f in range(f0, f1 + 1):
            off[f] = solve(f, sm[f]); worst = max(worst, off[f].length)
        log.append("PUSH %s %s f%d-%d max offset %.1f mm" % (cn, s, f0, f1, worst * 1000))
        print(log[-1], flush=True)

# ======================================================================================= CURL
FING = {"finger1": 1, "finger2": 2, "finger3": 3, "finger4": 4, "finger5": 5}
W = (0.3, 0.4, 0.3)
for (cn, s), frames in sorted(curl.items()):
    I = info[cn]; arm = I["arm"]
    hp = sorted(targets.get((cn, s), set()))
    bones = ["finger%d-%d.%s" % (k, j, s) for k in range(1, 6) for j in (1, 2, 3)]
    for a0, a1 in ranges_of(frames, STEP * 2 + 1):
        f0, f1 = max(sc.frame_start, a0 - PAD), min(sc.frame_end, a1 + PAD)
        kf = sorted(set(list(range(f0, f1 + 1, int(os.environ.get("FIX_CURL_STEP", "3")))) + [f1]))
        bases = {b: bake_bone(arm, b, f0, f1, props=("rotation_quaternion",)) for b in bones}
        worst = 0.0
        for f in kf:
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
            surf0 = Surfaces(info, dg)
            trees = [(surf0.tree(bpy.data.objects[h], cn, s), is_solid(bpy.data.objects[h])) for h in hp if h in bpy.data.objects and visible(bpy.data.objects[h])]
            trees = [t for t in trees if t[0] is not None]
            if not trees: continue
            def dist(fing):
                dg2 = bpy.context.evaluated_depsgraph_get(); dg2.update()
                pts = tip_points(I, s, dg2)
                if pts is None or fing not in pts: return 1.0
                best = 1.0
                for t, solid in trees:
                    for p in pts[fing]:
                        d, _ = signed(t, solid, p, radius=0.03)
                        if d is not None: best = min(best, d)
                return best
            def set_delta(k, delta):
                for j, w in zip((1, 2, 3), W):
                    b = "finger%d-%d.%s" % (k, j, s); q0 = bases[b][f][1]
                    arm.pose.bones[b].rotation_quaternion = q0 @ Quaternion((1, 0, 0), delta * w)
            for fing, k in FING.items():
                d0 = dist(fing)
                if d0 >= 0.008 or (LO <= d0 <= 0.003): continue          # not touching, or already 0.5-3 mm
                set_delta(k, math.radians(6)); dp = dist(fing); set_delta(k, 0.0)
                sign = 1.0 if dp < d0 else -1.0                           # the direction that curls INTO the grip
                # bisection on the curl delta: d(delta) falls as the finger curls in
                lo_, hi_ = (-math.radians(40), 0.0) if d0 < TARGET else (0.0, math.radians(40))
                for it in range(12):
                    mid = (lo_ + hi_) / 2; set_delta(k, sign * mid); dm = dist(fing)
                    if dm > TARGET: lo_ = mid
                    else: hi_ = mid
                set_delta(k, sign * (lo_ + hi_) / 2); dfin = dist(fing)
                if dfin < LO:                                            # never leave it inside: open until clear
                    dd = (lo_ + hi_) / 2
                    for it in range(20):
                        dd -= math.radians(1.0); set_delta(k, sign * dd)
                        if dist(fing) >= LO: break
                worst = max(worst, abs(dfin - TARGET))
            for b in bones:
                arm.pose.bones[b].keyframe_insert("rotation_quaternion", frame=f, group=b)
            # keep the baked in-between frames consistent with the new keys: drop them (keys every 3 frames carry it)
        for b in bones:
            for fc in fcurves(arm):
                if fc.data_path == 'pose.bones["%s"].rotation_quaternion' % b:
                    for i in reversed(range(len(fc.keyframe_points))):
                        fr = int(round(fc.keyframe_points[i].co.x))
                        if f0 < fr < f1 and fr not in kf: fc.keyframe_points.remove(fc.keyframe_points[i])
                    fc.update()
        log.append("CURL %s %s f%d-%d keys %d" % (cn, s, f0, f1, len(kf)))
        print(log[-1], flush=True)

sc["finger_fix_v004"] = "\n".join(log)
if EXPORT:
    done = set(push) | set(curl); dump = {"log": log, "fcurves": []}
    for (cn, s) in done:
        arm = info[cn]["arm"]
        for fc in fcurves(arm):
            dp = fc.data_path
            if ('"IK_hand.%s"' % s in dp) or (dp.startswith('pose.bones["finger') and ('.%s"]' % s) in dp):
                dump["fcurves"].append(dict(obj=arm.name, path=dp, index=fc.array_index, group=fc.group.name if fc.group else "",
                    keys=[[k.co.x, k.co.y, k.interpolation, k.handle_left_type, k.handle_right_type, k.handle_left.x, k.handle_left.y, k.handle_right.x, k.handle_right.y] for k in fc.keyframe_points]))
    json.dump(dump, open(EXPORT, "w"))
    print("FINGERFIX exported", EXPORT, len(dump["fcurves"]), "fcurves")
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("FINGERFIX saved", OUT, len(log), "ranges")
