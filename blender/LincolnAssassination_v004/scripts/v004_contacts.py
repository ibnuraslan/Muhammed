# LincolnAssassination v004, part 3 (exec'd by v004_build.py): hand contacts (FINGER SCAN fixes).
# Rule: every fingertip that touches a surface sits 0-3 mm above it, never inside.
# Same measure as finger_scan.py: a skin vertex is INSIDE a surface when the segment from its own bone's axis to the
# vertex crosses that surface; otherwise its distance is the nearest-point distance.
# Fixes, all as small deltas on the existing v003 keys (no re-animation):
#   - a prop whose surface sits inside the PALM is slid out of the palm (Child Of delta, constant: the prop stays in the hand)
#   - each finger is opened (or closed) by a delta rotation on its three phalanx keys until its skin is 0.3-2.5 mm off
#   - a hand inside another surface (the shoe in the barn crouch) is moved out by its IK target keys
from mathutils.bvhtree import BVHTree
CT_LOG = []
def _fcs(o):
    ad = o.animation_data
    return [fc for l in ad.action.layers for s_ in l.strips for cb in s_.channelbags for fc in cb.fcurves] if ad and ad.action else []

def _dom(obj):
    names = {g.index: g.name for g in obj.vertex_groups}
    e = obj.evaluated_get(bpy.context.evaluated_depsgraph_get()); em = e.to_mesh(); dom = []
    for v in em.vertices:
        best, bw = "", 0
        for g in v.groups:
            n = names.get(g.group, "")
            if g.weight > bw and "." in n and not n.startswith(("Left", "Right", "Mid", "Helper", "Joint")): best, bw = n, g.weight
        dom.append(best)
    e.to_mesh_clear(); return dom
_DOMC = {}
def body_of(rig):
    return max([c for c in rig.children if c.type == 'MESH' and c.name.endswith(".body")], key=lambda c: len(c.data.vertices))
def dom_of(rig):
    if rig.name not in _DOMC: _DOMC[rig.name] = _dom(body_of(rig))
    return _DOMC[rig.name]

_EXC = {}
def target_bvh(obj, exclude_groups=None):
    ex = None
    if exclude_groups:
        if obj.name not in _EXC: _EXC[obj.name] = set(i for i, n in enumerate(_dom(obj)) if n.startswith(exclude_groups))
        ex = _EXC[obj.name]
    dg = bpy.context.evaluated_depsgraph_get(); e = obj.evaluated_get(dg); me = e.to_mesh(); M = e.matrix_world
    polys = [tuple(p.vertices) for p in me.polygons if not (ex and any(i in ex for i in p.vertices))]
    t = BVHTree.FromPolygons([M @ v.co for v in me.vertices], polys); e.to_mesh_clear(); return t

def skin_sd(rig, groups_prefix, side, tgt, frame=None, near=0.03):
    """[(vertex, signed distance, push dir)] for skin verts whose dominant group starts with one of groups_prefix (side)"""
    if frame is not None: sc.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get(); body = body_of(rig); dom = dom_of(rig)
    e = body.evaluated_get(dg); me = e.to_mesh(); M = e.matrix_world
    t = tgt() if callable(tgt) else tgt
    out = []
    for i, n in enumerate(dom):
        if not n.startswith(groups_prefix) or not n.endswith("." + side): continue
        p = M @ me.vertices[i].co
        loc, nrm, idx, dist = t.find_nearest(p, near)
        if loc is None: continue
        pb = rig.pose.bones.get(n); h = rig.matrix_world @ pb.head; tl = rig.matrix_world @ pb.tail; d_ = tl - h
        u = max(0.0, min(1.0, (p - h).dot(d_) / max(1e-9, d_.length_squared))); A = h + d_ * u
        sd, push = dist, None
        dv = p - A
        if dv.length > 1e-5:
            hl, hn, hi, hd = t.ray_cast(A, dv.normalized(), dv.length)
            if hl is not None: sd = -(p - hl).length; push = dv.normalized()
        out.append((i, sd, push))
    e.to_mesh_clear(); return out

def set_rot_keys(rig, bone, frames, q):
    dp = 'pose.bones["%s"].rotation_quaternion' % bone
    fcs = {fc.array_index: fc for fc in _fcs(rig) if fc.data_path == dp}
    pb = rig.pose.bones[bone]
    for f in frames:
        pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f)
    for fc in _fcs(rig):
        if fc.data_path == dp: fc.update()

def palm_normal(rig, side, f):
    sc.frame_set(f); W = rig.matrix_world
    pb = rig.pose.bones
    wr = W @ pb["wrist." + side].head; k2 = W @ pb["finger2-1." + side].head; k5 = W @ pb["finger5-1." + side].head
    tip = W @ pb["finger3-3." + side].tail
    n = (k2 - wr).cross(k5 - k2).normalized()
    mid = (k2 + k5) / 2
    if (tip - mid).dot(n) < 0: n = -n             # the side the fingers curl to = the palm side
    return n

def push_prop_out_of_palm(rig, side, prop, eval_frame, tgt, margin=0.0008, max_total=0.02):
    """slide a Child Of prop along the palm normal until the palm skin is clear by `margin`"""
    c = next(c for c in prop.constraints if c.type == 'CHILD_OF')
    total = V()
    for it in range(12):
        ss = skin_sd(rig, ("metacarpal",), side, tgt, eval_frame)
        m = min((s_ for _, s_, _ in ss), default=None)
        if m is None or m >= margin * 0.5 or total.length > max_total: break
        n = palm_normal(rig, side, eval_frame)
        w = n * (margin - m) * 0.9
        sc.frame_set(eval_frame)
        P = c.target.matrix_world @ c.target.pose.bones[c.subtarget].matrix if c.subtarget else c.target.matrix_world
        prop.delta_location = prop.delta_location + (P @ c.inverse_matrix).to_3x3().inverted() @ w; total += w
    ss = skin_sd(rig, ("metacarpal",), side, tgt, eval_frame); m = min((s_ for _, s_, _ in ss), default=None)
    CT_LOG.append(("prop", rig.name, side, prop.name, tuple(round(x * 1000, 2) for x in total), None if m is None else round(m * 1000, 2)))
    print("CONTACT prop", prop.name, "moved (mm)", tuple(round(x * 1000, 2) for x in total), "palm min (mm)", None if m is None else round(m * 1000, 2))

def grip_fingers(rig, side, tgt, key_frames, eval_frames, lo=0.0003, hi=0.0025, tag="", fingers=(1, 2, 3, 4, 5)):
    """close each finger joint by joint from straight until its skin touches the prop (lo..hi), never inside"""
    rep = {}
    def meas(pref):
        v = []
        for ef in eval_frames:
            ss = skin_sd(rig, pref, side, tgt, ef, near=0.06)
            v.append(min((s_ for _, s_, _ in ss), default=1.0))
        return min(v)
    for fn in fingers:
        bones = ["finger%d-%d.%s" % (fn, k, side) for k in (1, 2, 3)]
        orig = {b: rig.pose.bones[b].rotation_quaternion.copy() for b in bones}
        for b in bones: set_rot_keys(rig, b, key_frames, Quaternion())
        # flex axis and sign: the one that brings the distal segment closest to the prop
        best_ax = None
        for ax in (V((1, 0, 0)), V((0, 0, 1)), V((0, 0, -1)), V((-1, 0, 0))):
            set_rot_keys(rig, bones[0], key_frames, Quaternion(ax, 0.5)); set_rot_keys(rig, bones[1], key_frames, Quaternion(ax, 0.5))
            d = meas(("finger%d-3" % fn,))
            if best_ax is None or d < best_ax[1]: best_ax = (ax, d)
            for b in bones[:2]: set_rot_keys(rig, b, key_frames, Quaternion())
        ax = best_ax[0]
        ang = [0.0, 0.0, 0.0]
        status = []
        for k in range(3):
            pref = tuple("finger%d-%d" % (fn, j) for j in range(k + 1, 4))
            m0 = meas(pref)
            if m0 < lo:                       # already inside while straight: leave it straight (prop must move)
                status.append("in@%d %.1f" % (k + 1, m0 * 1000)); break
            a_lo, a_hi = 0.0, math.radians(95 if fn > 1 else 60)
            set_rot_keys(rig, bones[k], key_frames, Quaternion(ax, a_hi))
            if meas(pref) > hi:               # closes fully without touching: keep it fully closed for this joint
                ang[k] = a_hi; continue
            for it in range(12):
                mid = (a_lo + a_hi) / 2; set_rot_keys(rig, bones[k], key_frames, Quaternion(ax, mid)); m = meas(pref)
                if m < lo: a_hi = mid
                else:
                    a_lo = mid
                    if m <= hi: break
            ang[k] = a_lo; set_rot_keys(rig, bones[k], key_frames, Quaternion(ax, a_lo))
            if meas(pref) <= hi: break        # touching: the rest of the finger keeps its natural follow-through
        for k in range(3):
            if ang[k] == 0.0 and k > 0 and ang[k - 1] > 0.3:
                # follow-through curl on the remaining joints, only as far as it stays clear
                pref = tuple("finger%d-%d" % (fn, j) for j in range(k + 1, 4))
                a = 0.6 * ang[k - 1]
                while a > 0.02:
                    set_rot_keys(rig, bones[k], key_frames, Quaternion(ax, a))
                    if meas(pref) >= lo: ang[k] = a; break
                    a *= 0.6
                set_rot_keys(rig, bones[k], key_frames, Quaternion(ax, ang[k]))
        mf = meas(("finger%d-" % fn,))
        if mf < lo:
            # fallback: the straight finger is inside the prop -> scan a whole-finger curl (all joints) on every axis,
            # keep the pose that is clear and closest to touching (else the clearest one)
            cand = []
            for ax2 in (V((1, 0, 0)), V((-1, 0, 0)), V((0, 0, 1)), V((0, 0, -1))):
                for deg in range(10, 111, 10):
                    a_ = math.radians(deg)
                    for k, r_ in enumerate((1.0, 0.9, 0.7)): set_rot_keys(rig, bones[k], key_frames, Quaternion(ax2, a_ * r_))
                    m = meas(("finger%d-" % fn,)); cand.append((m, deg, ax2.copy()))
            ok = [c for c in cand if c[0] >= lo]
            pick = min(ok, key=lambda c: abs(c[0] - 0.0015)) if ok else max(cand, key=lambda c: c[0])
            m, deg, ax2 = pick
            # refine around the pick (5 deg steps)
            for d2 in (-5, 5):
                a_ = math.radians(deg + d2)
                for k, r_ in enumerate((1.0, 0.9, 0.7)): set_rot_keys(rig, bones[k], key_frames, Quaternion(ax2, a_ * r_))
                m2 = meas(("finger%d-" % fn,))
                if m2 >= lo and (m < lo or abs(m2 - 0.0015) < abs(m - 0.0015)): m, deg = m2, deg + d2
            for k, r_ in enumerate((1.0, 0.9, 0.7)): set_rot_keys(rig, bones[k], key_frames, Quaternion(ax2, math.radians(deg) * r_))
            mf = meas(("finger%d-" % fn,)); ax = ax2; ang = [math.radians(deg) * r_ for r_ in (1.0, 0.9, 0.7)]
            status.append("curl-scan")
        rep[fn] = "%s ang=%s min=%.2fmm %s" % (tuple(round(x, 2) for x in ax), [round(math.degrees(a)) for a in ang], mf * 1000, " ".join(status))
    CT_LOG.append(("grip", rig.name, side, tag, rep)); print("CONTACT grip", rig.name, side, tag, rep)

def push_hand_ik(rig, side, tgt, f0, f1, fade=6, margin=0.0008, groups=("finger", "metacarpal")):
    """hand inside a surface over f0..f1: per IK key, move the hand out by that key's own depth (smoothed)"""
    n = "IK_hand." + side; dp = 'pose.bones["%s"].location' % n
    fcs = {fc.array_index: fc for fc in _fcs(rig) if fc.data_path == dp}
    if len(fcs) < 3: print("CONTACT ik", rig.name, side, "no IK keys"); return
    kfs = sorted({int(round(k.co[0])) for k in fcs[0].keyframe_points if f0 - fade <= k.co[0] <= f1 + fade})
    R0 = rig.data.bones[n].matrix_local.to_3x3().inverted() @ rig.matrix_world.to_3x3().inverted()
    offs = {}
    for f in kfs:
        tot = V()
        for it in range(4):
            ss = skin_sd(rig, groups, side, tgt, f)
            pen = [(s_, d) for _, s_, d in ss if s_ < -0.0001 and d is not None]
            if not pen: break
            dep = -min(s_ for s_, _ in pen); dirw = sum((d * -s_ for s_, d in pen), V()).normalized()
            w = -dirw * (dep + margin); tot += w
            dl = R0 @ w
            for j in range(3):
                k = next(k for k in fcs[j].keyframe_points if abs(k.co[0] - f) < 0.5)
                k.co[1] += dl[j]; k.handle_left[1] += dl[j]; k.handle_right[1] += dl[j]
            for fc in fcs.values(): fc.update()
        offs[f] = tot
    mx = max((o.length for o in offs.values()), default=0)
    CT_LOG.append(("ik", rig.name, side, f0, f1, round(mx * 1000, 2)))
    print("CONTACT ik", rig.name, side, f0, f1, "keys", len(kfs), "max move (mm)", round(mx * 1000, 2))

def pose_curls(rig, side, curls, key_frames, axis=V((1, 0, 0))):
    """absolute forward curl (deg) per finger joint: curls = {finger: (j1, j2, j3)}"""
    for fn, js in curls.items():
        for k, d in enumerate(js):
            set_rot_keys(rig, "finger%d-%d.%s" % (fn, k + 1, side), key_frames, Quaternion(axis, math.radians(d)))

def place_prop_in_grip(rig, side, prop, tgt, eval_frames, touch=(3, 4, 5), step0=0.004, iters=40):
    """move a Child Of prop (constant offset in hand space) so no hand skin is inside it and the wrap fingers touch it"""
    c = next(c for c in prop.constraints if c.type == 'CHILD_OF')
    def cost():
        tot = 0.0
        for ef in eval_frames:
            ss = skin_sd(rig, ("finger", "metacarpal"), side, tgt, ef, near=0.04)
            dom = dom_of(rig)
            tot += sum(-s_ for _, s_, _ in ss if s_ < 0) * 50.0
            for fn in touch:
                m = min((s_ for i, s_, _ in ss if dom[i].startswith("finger%d-" % fn)), default=0.04)
                tot += max(0.0, m - 0.0025) * 20.0
        return tot
    def move(w):
        sc.frame_set(eval_frames[0])
        P = c.target.matrix_world @ c.target.pose.bones[c.subtarget].matrix
        prop.delta_location = prop.delta_location + (P @ c.inverse_matrix).to_3x3().inverted() @ w
    best = cost(); step = step0; total = V()
    axes = [V((1, 0, 0)), V((0, 1, 0)), V((0, 0, 1))]
    for it in range(iters):
        improved = False
        for a_ in axes:
            for sg in (1, -1):
                w = a_ * step * sg; move(w); cst = cost()
                if cst < best - 1e-7: best = cst; total += w; improved = True
                else: move(-w)
        if not improved:
            step *= 0.5
            if step < 0.0004: break
    print("CONTACT place", prop.name, "moved (mm)", tuple(round(x * 1000, 1) for x in total), "cost", round(best, 5))
    CT_LOG.append(("place", rig.name, side, prop.name, tuple(round(x * 1000, 1) for x in total), round(best, 5)))

def rot_keys_delta(rig, bone, frames, q_delta):
    """post-multiply the bone's rotation_quaternion keys at `frames` by q_delta"""
    pb = rig.pose.bones[bone]
    dp = 'pose.bones["%s"].rotation_quaternion' % bone
    fcs = {fc.array_index: fc for fc in _fcs(rig) if fc.data_path == dp}
    for f in frames:
        q = Quaternion([fcs[j].evaluate(f) for j in range(4)]) if len(fcs) == 4 else pb.rotation_quaternion.copy()
        pb.rotation_quaternion = q @ q_delta; pb.keyframe_insert("rotation_quaternion", frame=f)

def fix_fingers(rig, side, tgt, key_frames, eval_frames, lo=0.0003, hi=0.0025, tag="", fingers=(2, 3, 4, 5), max_ang=0.5):
    """from the current pose: per finger, a curl delta (local X on all three joints, either direction, within max_ang)
    so the finger's skin sits lo..hi from the prop (touching, never inside); bisection on the bracketed crossing"""
    rep = {}
    tgt_mid = (lo + hi) / 2
    for fn in fingers:
        bones = ["finger%d-%d.%s" % (fn, k, side) for k in (1, 2, 3)]
        pref = ("finger%d-" % fn,)
        def meas():
            return min(min((s_ for _, s_, _ in skin_sd(rig, pref, side, tgt, ef, near=0.06)), default=1.0) for ef in eval_frames)
        applied = [0.0]
        def setang(a_):
            d = a_ - applied[0]
            if abs(d) < 1e-9: return
            for k, b in enumerate(bones): rot_keys_delta(rig, b, key_frames, Quaternion(V((1, 0, 0)), d * (0.4, 0.35, 0.25)[k]))
            applied[0] = a_
        m0 = meas()
        if lo <= m0 <= hi: rep[fn] = "ok %.2f" % (m0 * 1000); continue
        found = None
        for sgn in (1.0, -1.0):
            # scan outward for a bracket where (m - target) changes sign
            prev_a, prev_m = 0.0, m0
            for step in range(1, 11):
                a_ = sgn * max_ang * step / 10; setang(a_); m = meas()
                if lo <= m <= hi: found = (a_, m); break
                if (prev_m - tgt_mid) * (m - tgt_mid) < 0:
                    a0, a1, m_a0 = prev_a, a_, prev_m
                    for it in range(12):
                        am = (a0 + a1) / 2; setang(am); mm = meas()
                        if lo <= mm <= hi: found = (am, mm); break
                        if (m_a0 - tgt_mid) * (mm - tgt_mid) < 0: a1 = am
                        else: a0, m_a0 = am, mm
                    break
                prev_a, prev_m = a_, m
            if found: break
            setang(0.0)
        if found: setang(found[0])
        else:
            setang(0.0)
            if m0 < lo:   # still inside and no touching pose: take the clearest pose in range
                best = max(((a_, (setang(a_), meas())[1]) for a_ in [max_ang * k / 10 * sg for k in range(1, 11) for sg in (1, -1)]), key=lambda t: t[1])
                setang(best[0]); found = (best[0], best[1])
        mf = meas()
        rep[fn] = "from %.2f -> %.2f mm (%+.0f deg)%s" % (m0 * 1000, mf * 1000, math.degrees(applied[0]), "" if found else " [no touching pose; left clear]")
    CT_LOG.append(("fingers", rig.name, side, tag, rep)); print("CONTACT fingers", rig.name, side, tag, rep)
