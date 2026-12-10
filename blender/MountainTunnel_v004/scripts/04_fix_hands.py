"""MountainTunnel v004, step 4: fingertip contacts to 0-3 mm (never inside), from a finger_scan.py report.
blender -b --factory-startup s3.blend --python 04_fix_hands.py -- scan.json out.blend [Rig:Side:f0:f1,...]  (skip list)

1. Held props (hammer, chisel, stretcher poles/slats/cloth): for every contact run that is INSIDE or GAP, the distal
   phalanx of that finger gets a small extra flex (about its local X, the flex axis the HandLimit constraints assume),
   found by bisection at the run's frames so the nearest tip vertex sits 0.5-2.0 mm above the prop. The correction is
   multiplied into that bone's rotation keys over the run (+-1 frame), so the grip pose stays the same shape.
2. Flying rock chips that pass within 10 mm of (or through) a fingertip: the chip's whole flight is moved 6 cm further
   from the hand (horizontally, away from the wrist), so no chip ever touches a finger.
3. Any other INSIDE contact (own or another person's clothes, skirt, rock, ground): the whole hand is pushed out
   along the surface normal (its IK_hand target, frame by frame) until the deepest fingertip is 1.5 mm out; the
   offset is eased in and out over 4 frames either side so the hand never pops. (Walking arm swings that brushed the
   trousers, the laughing villagers' hands, the wife's hand that sank into the kneeling man's trousers in 8a/8b.)
"""
import bpy, sys, json, math, re
from mathutils import Vector as V, Quaternion, Matrix
from mathutils.bvhtree import BVHTree

a = sys.argv[sys.argv.index("--") + 1:]
SCAN, OUT = a[0], a[1]
sc = bpy.context.scene
R = json.load(open(SCAN))
HELD = ("Hammer", "Chisel", "Stretcher")
LOG = []

def fcurves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return []
    out = []
    for layer in ad.action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                out.extend(cb.fcurves)
    return out

# tip vertex indices (same rule as finger_scan.py)
TIPS = {}
def tips_for(n):
    if n in TIPS:
        return TIPS[n]
    body = bpy.data.objects[n + ".body"]
    bones = set(bpy.data.objects[n].pose.bones.keys())
    gi = {g.index: g.name for g in body.vertex_groups if g.name in bones}
    dg = bpy.context.evaluated_depsgraph_get()
    be = body.evaluated_get(dg); me = be.to_mesh()
    sel = {}
    for v in me.vertices:
        best = max((g for g in v.groups if g.group in gi), key=lambda g: g.weight, default=None)
        if best and best.weight > 0.5 and re.match(r"finger\d-3\.", gi[best.group]):
            sel.setdefault(gi[best.group], []).append(v.index)
    be.to_mesh_clear()
    TIPS[n] = sel
    return sel

BVH = {}
def prop_tree(o):
    if o.name not in BVH:
        dg = bpy.context.evaluated_depsgraph_get()
        oe = o.evaluated_get(dg); me = oe.to_mesh()
        BVH[o.name] = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
        oe.to_mesh_clear()
    return BVH[o.name]

def tip_dist(n, bone, o):
    """min signed distance (m) of the bone's tip vertices to object o, in the CURRENT evaluated state"""
    tree = prop_tree(o); TT = tips_for(n)
    dg = bpy.context.evaluated_depsgraph_get()
    rig = bpy.data.objects[n]; pb = rig.pose.bones[bone]
    h = rig.matrix_world @ pb.head; t = rig.matrix_world @ pb.tail
    ax = t - h; L = ax.length; ax.normalize()
    be = bpy.data.objects[n + ".body"].evaluated_get(dg); me = be.to_mesh(); Mb = be.matrix_world.copy()
    oe = o.evaluated_get(dg); M = oe.matrix_world.copy(); Mi = M.inverted(); Rm = M.to_3x3()
    tree = prop_tree(o)
    best = None
    for i in TT[bone]:
        p = Mb @ me.vertices[i].co
        if (p - h).dot(ax) / L < 0.5:
            continue
        loc, nrm, idx, d = tree.find_nearest(Mi @ p, 0.2)
        if loc is None:
            continue
        wl = M @ loc; wn = (Rm @ nrm).normalized()
        sd = (p - wl).length * (1 if (p - wl).dot(wn) >= 0 else -1)
        best = sd if best is None else min(best, sd)
    be.to_mesh_clear()
    return best

def rot_fcurves(rig, bone):
    path = f'pose.bones["{bone}"].rotation_quaternion'
    return sorted([fc for fc in fcurves(rig) if fc.data_path == path], key=lambda fc: fc.array_index)

def eval_with_delta(n, bone, o, f, ang):
    sc.frame_set(f)
    rig = bpy.data.objects[n]; pb = rig.pose.bones[bone]
    q = pb.rotation_quaternion.copy()
    pb.rotation_quaternion = q @ Quaternion((1, 0, 0), ang)
    bpy.context.view_layer.update()
    d = tip_dist(n, bone, o)
    pb.rotation_quaternion = q
    return d

def solve(n, bone, o, f, lo=-0.5, hi=0.5, target=(0.0005, 0.0020)):
    """flex angle that puts the tip into the target band (bisection on the monotone part)"""
    d0 = eval_with_delta(n, bone, o, f, 0.0)
    if d0 is None:
        return None, None
    if target[0] <= d0 <= target[1]:
        return 0.0, d0
    # more flex (positive) moves the tip toward the palm side; find the direction that changes d toward target
    step = math.radians(1.0)
    dp = eval_with_delta(n, bone, o, f, step)
    if dp is None:
        return None, d0
    sign = 1.0 if ((d0 > target[1]) == (dp < d0)) else -1.0
    a0, a1 = 0.0, None
    ang = 0.0
    for k in range(1, 46):
        ang = sign * math.radians(k)
        d = eval_with_delta(n, bone, o, f, ang)
        if d is None:
            continue
        if target[0] <= d <= target[1]:
            return ang, d
        if (d0 > target[1] and d < target[0]) or (d0 < target[0] and d > target[1]):
            a1 = ang; break
        a0 = ang
    if a1 is None:
        return None, d0
    for _ in range(20):
        m = 0.5 * (a0 + a1)
        d = eval_with_delta(n, bone, o, f, m)
        if d is None:
            break
        if target[0] <= d <= target[1]:
            return m, d
        if (d0 > target[1] and d > target[1]) or (d0 < target[0] and d < target[0]):
            a0 = m
        else:
            a1 = m
    return None, d0

def apply_delta(n, bone, f0, f1, ang):
    rig = bpy.data.objects[n]
    fcs = rot_fcurves(rig, bone)
    if len(fcs) != 4:
        # bone not keyed: key it over the run with the delta on its current value
        pb = rig.pose.bones[bone]
        for f in (f0 - 1, f0, f1, f1 + 1):
            sc.frame_set(f)
            q = pb.rotation_quaternion.copy()
            if f0 <= f <= f1:
                q = q @ Quaternion((1, 0, 0), ang)
            pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f, group=bone)
        return
    # make sure the run edges are keyed, then rotate every key inside the run
    for f in (f0 - 1, f0, f1, f1 + 1):
        vals = [fc.evaluate(f) for fc in fcs]
        for fc, v in zip(fcs, vals):
            if not any(abs(k.co.x - f) < 0.01 for k in fc.keyframe_points):
                fc.keyframe_points.insert(f, v, options={"FAST"})
    keys = sorted({round(k.co.x, 3) for fc in fcs for k in fc.keyframe_points if f0 - 0.01 <= k.co.x <= f1 + 0.01})
    for x in keys:
        q = Quaternion([fc.evaluate(x) for fc in fcs])
        q2 = q @ Quaternion((1, 0, 0), ang)
        for fc, v in zip(fcs, q2):
            kp = next((k for k in fc.keyframe_points if abs(k.co.x - x) < 0.01), None)
            if kp is None:
                kp = fc.keyframe_points.insert(x, v, options={"FAST"})
            kp.co.y = v; kp.handle_left.y = v; kp.handle_right.y = v
    for fc in fcs:
        fc.update()

# ------------------------------------------------------------------ 3: push hands out of non-held surfaces
PAR_DIRS = [V((0.31, 0.17, 0.93)).normalized(), V((0.88, -0.41, 0.23)).normalized(), V((-0.27, 0.95, -0.12)).normalized()]
def parity_inside(tree, p):
    odd = 0
    for d in PAR_DIRS:
        o = p.copy(); n = 0
        for _ in range(40):
            hit = tree.ray_cast(o, d, 100.0)
            if hit[0] is None:
                break
            n += 1; o = hit[0] + d * 1e-5
        odd += n % 2
    return odd >= 2

def live_tree(o):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = o.evaluated_get(dg); me = oe.to_mesh()
    t = BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])
    M = oe.matrix_world.copy()
    oe.to_mesh_clear()
    return t, M

def hand_worst(n, side, objs):
    """deepest fingertip of one hand against objs: (signed distance m, world normal)"""
    TT = tips_for(n)                               # first: these evaluate meshes, which would free a temp mesh
    trees = [live_tree(o) for o in objs]
    dg = bpy.context.evaluated_depsgraph_get()
    rig = bpy.data.objects[n]
    be = bpy.data.objects[n + ".body"].evaluated_get(dg); me = be.to_mesh(); Mb = be.matrix_world.copy()
    worst = (1.0, V((0, 0, 1)))
    for k in range(1, 6):
        bone = f"finger{k}-3.{side}"
        pb = rig.pose.bones[bone]
        h = rig.matrix_world @ pb.head; t = rig.matrix_world @ pb.tail
        ax = t - h; L = ax.length; ax.normalize()
        for i in TT[bone]:
            p = Mb @ me.vertices[i].co
            if (p - h).dot(ax) / L < 0.5:
                continue
            for tree, M in trees:
                Mi = M.inverted(); pl = Mi @ p
                loc, nrm, idx, d = tree.find_nearest(pl, 0.05)
                if loc is None:
                    continue
                wl = M @ loc; wn = (M.to_3x3() @ nrm).normalized()
                dd = (p - wl).length
                inside = (p - wl).dot(wn) < 0 and parity_inside(tree, pl)
                sd = -dd if inside else dd
                if sd < worst[0]:
                    worst = (sd, wn if not inside else wn)
    be.to_mesh_clear()
    return worst

def ik_fcurves(rig, side):
    path = f'pose.bones["IK_hand.{side}"].location'
    return sorted([fc for fc in fcurves(rig) if fc.data_path == path], key=lambda fc: fc.array_index)

push_runs = {}
# Skip list for contacts a later step re-stages by hand. Used for the wife's right hand in 8a/8b while 04c re-placed
# it; after 04c the final pass (run on 04c's output with a fresh scan) settles it like any other hand, so it is empty.
SKIP = [tuple(x.split(":")[:1]) + tuple(x.split(":")[1:2]) + tuple(int(v) for v in x.split(":")[2:4])
        for x in (a[2].split(",") if len(a) > 2 and a[2] else [])]
def skipped(g):
    return any(g["rig"] == r and g["tip"].endswith("." + s_) and g["f0"] <= b_ and g["f1"] >= a_ for r, s_, a_, b_ in SKIP)
for g in R["groups"]:
    if g["inside"] == 0 or g["obj"].startswith(HELD) or g["obj"].startswith("Chip") or skipped(g):
        continue
    key = (g["rig"], g["tip"][-1])
    for f in g["inside_frames"] or []:
        push_runs.setdefault(key, {}).setdefault(f, set()).add(g["obj"])
    # inside_frames is capped at 40 per group: take every frame of the group range for long runs
    if g["inside"] > len(g["inside_frames"]):
        for f in range(g["f0"], g["f1"] + 1):
            push_runs.setdefault(key, {}).setdefault(f, set()).add(g["obj"])
npush = 0
for (n, side), frames in push_runs.items():
    rig = bpy.data.objects[n]; pb = rig.pose.bones["IK_hand." + side]
    fcs = ik_fcurves(rig, side)
    if len(fcs) != 3:
        continue
    Rinv = rig.matrix_world.inverted().to_3x3()
    offs = {}
    for f in sorted(frames):
        objs = [bpy.data.objects[o] for o in frames[f]]
        sc.frame_set(f)
        base = pb.location.copy(); M0 = pb.matrix.copy()
        tot = V((0, 0, 0))
        sd, nrm = hand_worst(n, side, objs)
        for it in range(10):
            if sd >= 0.0008:
                break
            # a fingertip caught between the two shells of a solidified cloth sees the INNER shell's normal, which
            # points into the body: if a step makes it worse, take the opposite direction instead
            best = None
            for sgn in (1.0, -1.0):
                trial = tot + nrm * sgn * (0.0015 - sd)
                M = M0.copy(); M.translation = M0.translation + Rinv @ trial
                pb.matrix = M
                bpy.context.view_layer.update()
                sd2, nrm2 = hand_worst(n, side, objs)
                if best is None or sd2 > best[0]:
                    best = (sd2, nrm2, trial)
                if sd2 > sd:
                    break
            sd, nrm, tot = best
            M = M0.copy(); M.translation = M0.translation + Rinv @ tot
            pb.matrix = M
            bpy.context.view_layer.update()
        offs[f] = pb.location - base          # local-space delta of the IK target
        pb.location = base
    # max-filter (+-2) then ease 4 frames in/out, so the push is smooth and never smaller than needed
    allf = sorted(offs)
    keyed = {}
    for f in range(allf[0] - 4, allf[-1] + 5):
        cand = [offs[g_] for g_ in range(f - 2, f + 3) if g_ in offs]
        if cand:
            keyed[f] = max(cand, key=lambda v: v.length)
    for f in list(keyed):
        pass
    fs = sorted(keyed)
    runs = []
    for f in fs:
        if runs and f == runs[-1][-1] + 1:
            runs[-1].append(f)
        else:
            runs.append([f])
    final = {}
    for r in runs:
        for f in r:
            final[f] = keyed[f]
        for k in range(1, 5):
            w = 1.0 - k / 5.0
            fa, fb = r[0] - k, r[-1] + k
            if fa not in final:
                final[fa] = keyed[r[0]] * w
            if fb not in final:
                final[fb] = keyed[r[-1]] * w
    orig = {f: [fc.evaluate(f) for fc in fcs] for f in final}
    for f, off in final.items():
        for fc, v0, dv in zip(fcs, orig[f], off):
            k = fc.keyframe_points.insert(f, v0 + dv, options={"FAST"}); k.interpolation = "LINEAR"
    for fc in fcs:
        fc.update()
    npush += 1
    LOG.append(f"{n} hand {side}: pushed out of {sorted({o for s in frames.values() for o in s})} on {len(frames)} frames "
               f"({min(frames)}-{max(frames)}), max {max(v.length for v in offs.values()) * 1000:.1f} mm (local)")

# ------------------------------------------------------------------ 1: fingers on held props
done = 0; failed = []
for g in R["groups"]:
    bad = g["inside"] > 0 or g["gap"] > 0
    if not bad:
        continue
    obj = g["obj"]
    if obj.startswith("Chip"):
        continue
    held = obj.startswith(HELD)
    if not held:
        continue          # non-held surfaces were handled by the push above (GAP there = not touching)
    o = bpy.data.objects[obj]
    fm = g["inside_frames"][0] if g["inside_frames"] else (g["f0"] + g["f1"]) // 2
    ang, d = solve(g["rig"], g["tip"], o, fm)
    if ang is None:
        failed.append((g["rig"], g["tip"], obj, g["f0"], g["f1"], d))
        continue
    apply_delta(g["rig"], g["tip"], g["f0"], g["f1"], ang)
    done += 1
    LOG.append(f'{g["rig"]} {g["tip"]} on {obj} {g["f0"]}-{g["f1"]}: flex {math.degrees(ang):+.1f} deg -> {d * 1000:.2f} mm')

# ------------------------------------------------------------------ 2: chips away from the hands
moved = {}
for c in R["contacts"]:
    if not c["obj"].startswith("Chip"):
        continue
    moved.setdefault((c["obj"], c["rig"], c["tip"][-1]), []).append(c["f"])
for (chip, n, side), frames in moved.items():
    o = bpy.data.objects[chip]
    f = frames[0]
    sc.frame_set(f)
    rig = bpy.data.objects[n]
    wrist = rig.matrix_world @ rig.pose.bones["wrist." + side].head
    # chips start at the chisel tip, between the wrist and the rock: move them SIDEWAYS (along the rock face), to
    # the side away from the fingertips, never toward the rock
    tipc = sum((rig.matrix_world @ rig.pose.bones[f"finger{k}-3.{side}"].tail for k in range(1, 6)), V()) / 5
    to = o.matrix_world.translation - wrist; to.z = 0
    if to.length < 1e-4:
        to = V((1, 0, 0))
    away = V((-to.y, to.x, 0)).normalized()
    if away.dot(o.matrix_world.translation - tipc) < 0:
        away = -away
    away = away * 0.06
    # the flight this contact belongs to: keys between the chip's surrounding hide toggles
    locs = [fc for fc in fcurves(o) if fc.data_path == "location"]
    hides = [fc for fc in fcurves(o) if fc.data_path == "hide_render"]
    xs = sorted(k.co.x for fc in hides for k in fc.keyframe_points)
    lo = max([x for x in xs if x <= f] or [f - 60]); hi = min([x for x in xs if x > f] or [f + 60])
    for fc in locs:
        for k in fc.keyframe_points:
            if lo - 0.01 <= k.co.x <= hi + 0.01:
                k.co.y += away[fc.array_index]; k.handle_left.y += away[fc.array_index]; k.handle_right.y += away[fc.array_index]
        fc.update()
    LOG.append(f"chip {chip} flight {lo:.0f}-{hi:.0f} moved 6 cm away from {n} {side} hand")

sc.frame_set(1)
for l in LOG:
    print("FIX", l)
print("FIX_SUMMARY fingers", done, "failed", failed, "chips", len(moved))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
