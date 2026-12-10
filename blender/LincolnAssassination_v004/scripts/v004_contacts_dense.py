# LincolnAssassination v004, part 4: per-frame hand-contact pass (run on the v004_build.py output, before packaging):
#   blender -b work_v004.blend --python v004_contacts_dense.py -- out.blend
# Why: the build's IK pushes moved only the existing IK keys, so between keys the fingers sank back into the suit / lap /
# shoe (the final finger scan of the package found them). Here every frame of each flagged range is measured with the
# same inside test as finger_scan.py, the needed push-out is smoothed and baked as one IK-target key per frame.
# The torches: the thumb root (metacarpal1) sat 3 mm inside the handle; the thumb root is turned off it (smallest turn).
import bpy, sys, os, math, json
from mathutils import Vector as V
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
exec(open(os.path.join(HERE, "v004_contacts.py")).read())
OB = bpy.data.objects
SLEEVE = ("lowerarm", "wrist", "hand", "finger", "metacarpal")
MARGIN = 0.0010

def measure(rig, side, tgt, f, groups):
    """same inside test as finger_scan.py; push = the sunk surface's outward normal (toward the bone side), sized by depth.
    (pushing along the bone->skin line pointed down the finger, where a hanging arm has no reach left)"""
    if f is not None: sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); body = body_of(rig); dom = dom_of(rig)
    e = body.evaluated_get(dg); me = e.to_mesh(); M = e.matrix_world
    t = tgt() if callable(tgt) else tgt
    dep = 0.0; acc = V()
    for i, nm in enumerate(dom):
        if not nm.startswith(groups) or not nm.endswith("." + side): continue
        p = M @ me.vertices[i].co
        loc, nrm, idx, dist = t.find_nearest(p, 0.05)
        if loc is None: continue
        pb = rig.pose.bones.get(nm); h = rig.matrix_world @ pb.head; tl = rig.matrix_world @ pb.tail; d_ = tl - h
        u = max(0.0, min(1.0, (p - h).dot(d_) / max(1e-9, d_.length_squared))); A = h + d_ * u
        dv = p - A
        if dv.length < 1e-5: continue
        hl, hn, hi, hd = t.ray_cast(A, dv.normalized(), dv.length)
        if hl is None: continue
        s_ = (p - hl).length
        if s_ < 0.0002: continue
        n = hn.normalized()            # the cloth's own outward face normal (orienting it toward the bone flipped it
                                       # when the whole finger was buried)
        dep = max(dep, s_); acc += n * s_
    e.to_mesh_clear()
    if dep == 0: return 0.0, V()
    return dep, acc.normalized() * (dep + MARGIN)

def ik_curves(rig, side):
    n = "IK_hand." + side; dp = 'pose.bones["%s"].location' % n
    fcs = {fc.array_index: fc for fc in _fcs(rig) if fc.data_path == dp}
    if len(fcs) < 3:
        act = rig.animation_data.action
        pb = rig.pose.bones[n]
        for j in range(3):
            if j not in fcs:
                pb.keyframe_insert("location", index=j, frame=sc.frame_start, group=n)
        fcs = {fc.array_index: fc for fc in _fcs(rig) if fc.data_path == dp}
    return n, fcs

def smooth(offs, a, b, rmax=2, rblur=4):
    mx = {}
    for f in range(a, b + 1):
        cand = [offs.get(g, V()) for g in range(f - rmax, f + rmax + 1)]
        mx[f] = max(cand, key=lambda v: v.length)
    out = {}
    for f in range(a, b + 1):
        acc = V(); wsum = 0.0
        for g in range(f - rblur, f + rblur + 1):
            w = rblur + 1 - abs(g - f); acc += mx.get(g, V()) * w; wsum += w
        out[f] = acc / wsum
    return out

def dense_push(rig, side, tgt, a, b, own, tag, passes=7, rmax=2, rblur=3):
    groups = ("finger",) if own else ("finger", "metacarpal")
    n, fcs = ik_curves(rig, side)
    R0 = rig.data.bones[n].matrix_local.to_3x3().inverted() @ rig.matrix_world.to_3x3().inverted()
    lo, hi = max(sc.frame_start, a - 6), min(sc.frame_end, b + 6)
    total = 0.0; last = None
    for ps in range(passes):
        offs = {}; worst = 0.0
        for f in range(a, b + 1):
            dep, w = measure(rig, side, tgt, f, groups)
            if dep > 0: offs[f] = w; worst = max(worst, dep)
        last = worst
        if not offs: break
        sm = smooth(offs, lo, hi, rmax, rblur)
        # per frame: the IK target is put on the wrist's actual position (+ the smoothed push). A hanging arm's target sits
        # far beyond reach (the arm is just stretched toward it), so a push on the far-away target barely moved the hand;
        # on the wrist it is exact. With no push the pose is unchanged (a stretched arm reaching its target = the same pose).
        newv = {}
        pb = rig.pose.bones[n]; Mw = rig.matrix_world
        for f in range(lo, hi + 1):
            sc.frame_set(f)
            wr = Mw @ rig.pose.bones["wrist." + side].head; th = Mw @ pb.head
            J = (Mw.to_3x3() @ pb.matrix.to_3x3() @ pb.matrix_basis.to_3x3().inverted())
            dworld = (wr + sm[f]) - th
            dl = J.inverted() @ dworld
            newv[f] = [pb.location[j] + dl[j] for j in range(3)]
        for j in range(3):
            kp = fcs[j].keyframe_points
            for idx in reversed(range(len(kp))):
                if lo - 0.5 <= kp[idx].co[0] <= hi + 0.5: kp.remove(kp[idx], fast=True)
        for f in range(lo, hi + 1):
            for j in range(3):
                k = fcs[j].keyframe_points.insert(f, newv[f][j], options={'FAST'}); k.interpolation = 'LINEAR'
        for fc in fcs.values(): fc.update()
        total = max(total, max(v.length for v in sm.values()))
        print("DENSE", tag, rig.name, side, a, b, "pass", ps, "frames in", len(offs), "deepest mm %.2f" % (worst * 1000), flush=True)
    # final residual
    res = max((measure(rig, side, tgt, f, groups)[0] for f in range(a, b + 1)), default=0.0)
    CT_LOG.append(("dense", tag, rig.name, side, a, b, round(total * 1000, 1), round(res * 1000, 2)))
    print("DENSE_DONE", tag, rig.name, side, a, b, "max push mm %.1f" % (total * 1000), "residual mm %.2f" % (res * 1000), flush=True)

def lateral_push(rig, side, tgts, a, b, tag, step=0.006, nmax=12):
    """hands hanging beside the seat, wedged between trouser leg and jacket hem (and the chair): pushing off one surface
    pressed them into the other. Here the hand goes straight out sideways (horizontal, away from the body) by the
    smallest step that clears every target; the per-frame amounts are smoothed and baked like dense_push."""
    n, fcs = ik_curves(rig, side); pb = rig.pose.bones[n]; Mw = rig.matrix_world
    lo, hi = max(sc.frame_start, a - 6), min(sc.frame_end, b + 6)
    def depth():
        return max(measure(rig, side, t, None, ("finger",))[0] for t in tgts)
    for fc in fcs.values(): fc.mute = True
    offs = {}; worst_left = 0.0
    for f in range(a, b + 1):
        sc.frame_set(f)
        base = V([fcs[j].evaluate(f) for j in range(3)]); pb.location = base; bpy.context.view_layer.update()
        wr = Mw @ rig.pose.bones["wrist." + side].head; th = Mw @ pb.head
        root = Mw @ rig.pose.bones["root"].head
        lat = (wr - root); lat.z = 0; lat.normalize()
        J = (Mw.to_3x3() @ pb.matrix.to_3x3() @ pb.matrix_basis.to_3x3().inverted()).inverted()
        best = (9.0, 0)
        for k in range(nmax + 1):
            pb.location = base + J @ ((wr + lat * (k * step)) - th); bpy.context.view_layer.update()
            d = depth()
            if d < best[0]: best = (d, k)
            if d == 0: break
        if best[1]: offs[f] = lat * (best[1] * step + MARGIN)
        worst_left = max(worst_left, best[0])
    for fc in fcs.values(): fc.mute = False
    sm = smooth(offs, lo, hi, 2, 4)
    newv = {}
    for f in range(lo, hi + 1):
        sc.frame_set(f)
        wr = Mw @ rig.pose.bones["wrist." + side].head; th = Mw @ pb.head
        J = (Mw.to_3x3() @ pb.matrix.to_3x3() @ pb.matrix_basis.to_3x3().inverted())
        dl = J.inverted() @ ((wr + sm[f]) - th)
        newv[f] = [pb.location[j] + dl[j] for j in range(3)]
    for j in range(3):
        kp = fcs[j].keyframe_points
        for idx in reversed(range(len(kp))):
            if lo - 0.5 <= kp[idx].co[0] <= hi + 0.5: kp.remove(kp[idx], fast=True)
    for f in range(lo, hi + 1):
        for j in range(3):
            k = fcs[j].keyframe_points.insert(f, newv[f][j], options={'FAST'}); k.interpolation = 'LINEAR'
    for fc in fcs.values(): fc.update()
    mx = max((v.length for v in sm.values()), default=0)
    print("LATERAL", tag, rig.name, side, a, b, "frames pushed", len(offs), "max out mm %.1f" % (mx * 1000),
          "unclearable mm %.2f" % (worst_left * 1000), flush=True)
    CT_LOG.append(("lateral", tag, rig.name, side, a, b, round(mx * 1000, 1), round(worst_left * 1000, 2)))

def lap_pose(rig, side, a, b, along=0.6, up=0.05, out=0.06):
    """seated: put the hand on top of the thigh (IK target on a point above the thigh, from the leg bones, every frame).
    v003 let the seated president's arms hang, and the hands curled up into the underside of his thighs."""
    n, fcs = ik_curves(rig, side); pb = rig.pose.bones[n]; Mw = rig.matrix_world
    newv = {}
    for f in range(a, b + 1):
        sc.frame_set(f)
        h = Mw @ rig.pose.bones["upperleg01." + side].head; k = Mw @ rig.pose.bones["lowerleg01." + side].head
        p = h.lerp(k, along); p.z = max(h.z, k.z) + up
        root = Mw @ rig.pose.bones["root"].head; lat = p - root; lat.z = 0; lat.normalize(); p += lat * out
        th = Mw @ pb.head
        J = (Mw.to_3x3() @ pb.matrix.to_3x3() @ pb.matrix_basis.to_3x3().inverted())
        dl = J.inverted() @ (p - th)
        newv[f] = [pb.location[j] + dl[j] for j in range(3)]
    for j in range(3):
        kp = fcs[j].keyframe_points
        for idx in reversed(range(len(kp))):
            if a - 0.5 <= kp[idx].co[0] <= b + 0.5: kp.remove(kp[idx], fast=True)
    for f in range(a, b + 1):
        for j in range(3):
            kk = fcs[j].keyframe_points.insert(f, newv[f][j], options={'FAST'}); kk.interpolation = 'LINEAR'
    for fc in fcs.values(): fc.update()
    print("LAP", rig.name, side, a, b, flush=True); CT_LOG.append(("lap", rig.name, side, a, b))

def own_suit(rn):
    o = OB[rn + ".male_elegantsuit01"]; return lambda: target_bvh(o, SLEEVE)

# ---- torches: the thumb root (metacarpal1) 3 mm inside the handle -> a small turn of the thumb root off the handle
# (sliding the torch instead pushed it into the other fingers). Smallest turn that clears every hand vertex.
from mathutils import Quaternion
EVF = (1040, 1080, 1120, 1270, 1306)
for i in (1, 2, 3):
    so, tch = OB["Soldier%d" % i], OB["Torch%d" % i]
    tg = lambda tch=tch: target_bvh(tch)
    bone = "metacarpal1.R"
    dp = 'pose.bones["%s"].rotation_quaternion' % bone
    kf = sorted({1025, 1130} | {int(round(k.co[0])) for fc in _fcs(so) if fc.data_path == dp for k in fc.keyframe_points if k.co[0] >= 1025})
    def pen():
        w = 0.0
        for f in EVF:
            ss = skin_sd(so, ("metacarpal", "finger"), "R", tg, f, near=0.05)
            w = max(w, max((-s_ for _, s_, _ in ss if s_ < -0.0002), default=0.0))
        return w
    p0 = pen(); best = (p0, None)
    if p0 > 0:
        for ang in (2, 4, 6, 8, 10, 12, 15):
            for ax in (V((1, 0, 0)), V((-1, 0, 0)), V((0, 0, 1)), V((0, 0, -1)), V((0, 1, 0)), V((0, -1, 0))):
                q = Quaternion(ax, math.radians(ang)); rot_keys_delta(so, bone, kf, q)
                pv = pen()
                if pv < best[0]: best = (pv, (ax, ang))
                rot_keys_delta(so, bone, kf, q.inverted())
            if best[0] == 0: break
        if best[1]: rot_keys_delta(so, bone, kf, Quaternion(best[1][0], math.radians(best[1][1])))
    print("TORCH", tch.name, "thumb root before mm %.2f" % (p0 * 1000), "turn", best[1] and (tuple(best[1][0]), best[1][1]), "after mm %.2f" % (best[0] * 1000), flush=True)
    CT_LOG.append(("thumbroot", tch.name, round(p0 * 1000, 2), round(best[0] * 1000, 2)))

# ---- per-frame pushes (ranges = final finger scan hits, padded)
JOBS = [
    ("Gunman", "L", "suit", [(101, 298), (356, 389), (451, 498), (528, 579), (816, 898), (1274, 1378)]),
    ("Gunman", "R", "suit", [(702, 805), (878, 890), (1274, 1379)]),
    ("Gunman", "R", "shoe", [(1131, 1258)]),
    ("ActorB", "R", "suit", [(1, 19), (88, 103)]),
]
# the president's hands: on his thighs (were hanging below the seat, curled into his thighs), then the per-frame pass
for sd in ("L", "R"):
    tg = [own_suit("President"), (lambda: target_bvh(OB["BoxChair"]))]
    lap_pose(OB["President"], sd, 1, 588)
    dense_push(OB["President"], sd, tg[0], 1, 588, own=True, tag="suit")
for rn, sd, kind, rngs in JOBS:
    tgt = own_suit(rn) if kind == "suit" else (lambda: target_bvh(OB["Gunman.shoes03"]))
    for a, b in rngs:
        dense_push(OB[rn], sd, tgt, a, b, own=(kind == "suit"), tag=kind)

sc["CONTACT_LOG"] = json.dumps(json.loads(sc.get("CONTACT_LOG", "[]")) + CT_LOG, default=str)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("DENSE_SAVED", OUT)
