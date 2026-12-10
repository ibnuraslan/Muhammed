# v002 (finger scan): a wrap grip FITTED to a bar of radius R. The shared "wrap_grip" pose is a near-closed fist (a ~4 mm
# hollow), so round a 32-34 mm bar the bar ran through the palm and the curled fingers. Here, solved once per hand on the
# deformed mesh in the calibration pose (all in wrist space, so valid on every frame):
#   1. the bar axis sits off the palm by the palm's own skin + R + 1 mm (measured on the palm vertices),
#   2. each finger closes from "shield" toward "power_fist" only until its skin reaches the bar (bisection, 0-1 mm gap),
#   3. the thumb blends from "open_alarm" toward the wrap_grip thumb only as far as it stays outside the bar.
# exec'd by 02_animate.py after lib_story.py (needs calib, _pose_rots, _key, _Hand, Wh, fs, clear_keys_at, CAL).
BARW = {}
def _hand_verts(body, s):
    rig = body.find_armature() or body.parent
    gi = {g.index: g.name for g in body.vertex_groups}; bones = {b.name for b in rig.data.bones}
    out = {}
    ev = body.evaluated_get(bpy.context.evaluated_depsgraph_get()); me = ev.to_mesh()     # evaluated indices (helpers masked)
    for v in me.vertices:
        if any((gi.get(g.group, "") in ("HelperGeometry", "JointCubes") or gi.get(g.group, "").startswith("joint-")) and g.weight > 0.01 for g in v.groups): continue
        cand = [g for g in v.groups if gi.get(g.group, "") in bones]
        if not cand: continue
        n = gi[max(cand, key=lambda g: g.weight).group]
        if not n.endswith("." + s): continue
        if n.startswith("finger1"): k = "thumb"
        elif n.startswith("finger"): k = "f" + n[6]
        elif n.startswith(("metacarpal", "wrist")): k = "palm"
        else: continue
        out.setdefault(k, []).append(v.index)
    ev.to_mesh_clear(); return out
def _axis_dist(body, ids, c, a):
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh(); M = ev.matrix_world
    r = {}
    for k, vs in ids.items():
        m = 9.0
        for i in vs:
            p = M @ me.vertices[i].co - c; m = min(m, (p - a * p.dot(a)).length)
        r[k] = m
    ev.to_mesh_clear(); return r
def solve_bar_wrap(rig, s, R, gap=0.001):
    body = bpy.data.objects[rig.name + ".body"]
    ids = _hand_verts(body, s)
    calib(rig, s, "wrap_grip")
    op = _pose_rots(rig, s, "shield"); oa = _pose_rots(rig, s, "open_alarm"); cl = _pose_rots(rig, s, "power_fist"); wg = _pose_rots(rig, s, "wrap_grip")
    def put(rot): _key(rig, s, rot, CAL, 1.0); fs(CAL)
    put(op)
    wr, d, n, a = hand_frame_world(rig, s)
    base = wr.lerp(Wh(rig, "finger3-1." + s), 0.85)
    # 1. axis height off the palm
    h = 0.010
    while h < 0.06:
        if _axis_dist(body, {"palm": ids["palm"]}, base + n * h, a)["palm"] >= R + gap: break
        h += 0.0005
    c = base + n * h
    # 2. fingers (4 bisections in parallel) and 3. the thumb
    lo = {k: 0.0 for k in ("f2", "f3", "f4", "f5", "thumb")}; hi = {k: 1.0 for k in lo}
    def mix(u):
        rot = dict(op)
        for k in (2, 3, 4, 5):
            for j in (1, 2, 3):
                b = "finger%d-%d.%s" % (k, j, s); rot[b] = op[b].slerp(cl[b], u["f%d" % k])
        for j in (1, 2, 3):
            b = "finger1-%d.%s" % (j, s); rot[b] = oa[b].slerp(wg[b], u["thumb"])
        return rot
    for _ in range(9):
        u = {k: (lo[k] + hi[k]) / 2 for k in lo}
        put(mix(u)); dd = _axis_dist(body, {k: ids[k] for k in lo}, c, a)
        for k in lo:
            if dd[k] >= R + 0.0002: lo[k] = u[k]
            else: hi[k] = u[k]
    rot = mix(lo); put(rot); dd = _axis_dist(body, ids, c, a)
    clear_keys_at(rig, CAL)
    log("BARWRAP", rig.name, s, "R mm", R * 1000, "axis off palm mm", round(h * 1000, 1), "curl", {k: round(v, 2) for k, v in lo.items()},
        "skin gap mm", {k: round((v - R) * 1000, 1) for k, v in dd.items()})
    return rot, h
def bar_pose_name(rig, s, R):
    nm = "barwrap%d" % round(R * 1000); key = (rig.name, s, nm)
    if key not in BARW: BARW[key] = solve_bar_wrap(rig, s, R)
    return nm, BARW[key][1]
_pose_rots0 = _pose_rots
def _pose_rots(rig, s, name, spread=None):
    if name.startswith("barwrap"): return dict(BARW[(rig.name, s, name)][0])
    return _pose_rots0(rig, s, name, spread)

# ---- per-frame refit against the REAL bar (the wrist limits can leave the hand up to ~26 deg off the ideal frame, so the
# calibrated curl alone can cross the bar): push the palm out to the bar skin, then close each finger (and the thumb)
# only until it reaches the bar, counting only the skin that lies along the bar's real length (half-length L).
_HV, _RT = {}, {}
def _axis_dist_L(body, ids, c, a, L):
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh(); M = ev.matrix_world
    r = {}
    for k, vs in ids.items():
        m = (9.0, None)
        for i in vs:
            p = M @ me.vertices[i].co - c; t = p.dot(a)
            if abs(t) > L: continue
            q = p - a * t; l = q.length
            if l < m[0]: m = (l, q)
        r[k] = m
    ev.to_mesh_clear(); return r
REFIT = []
_AV = {}
def _inside_any(body, ids, avoid):
    """per group: True if any vertex lies inside one of the `avoid` meshes (parity of +z crossings, near verts only)"""
    if not avoid: return {k: False for k in ids}
    dg = bpy.context.evaluated_depsgraph_get(); ev = body.evaluated_get(dg); me = ev.to_mesh(); M = ev.matrix_world
    out = {k: False for k in ids}
    for o in avoid:
        if o.name not in _AV:
            eo = o.evaluated_get(dg); m_ = eo.to_mesh()
            _AV[o.name] = BVHTree.FromPolygons([v.co.copy() for v in m_.vertices], [p.vertices[:] for p in m_.polygons]); eo.to_mesh_clear()
        t = _AV[o.name]; Mi = o.matrix_world.inverted(); up = (Mi.to_3x3() @ Vector((0, 0, 1))).normalized()
        for k, vs in ids.items():
            if out[k]: continue
            for i in vs:
                lp = Mi @ (M @ me.vertices[i].co)
                nr = t.find_nearest(lp, 0.03)
                if nr[0] is None: continue
                if nr[3] < 0.0004: out[k] = True; break
                n_ = 0; q = lp.copy()
                for _ in range(40):
                    h = t.ray_cast(q, up, 5.0)
                    if h[0] is None: break
                    n_ += 1; q = h[0] + up * 1e-5
                if n_ % 2: out[k] = True; break
    ev.to_mesh_clear(); return out
def refit_grip(rig, s, f, C, A, R, L, gap=0.0005, avoid=()):
    body = bpy.data.objects[rig.name + ".body"]; key = (rig.name, s)
    if key not in _HV:
        _HV[key] = _hand_verts(body, s)
        _RT[key] = (_pose_rots0(rig, s, "shield"), _pose_rots0(rig, s, "open_alarm"), _pose_rots0(rig, s, "power_fist"), _pose_rots0(rig, s, "wrap_grip"))
    ids = _HV[key]; op, oa, cl, wg = _RT[key]; C = Vector(C); A = Vector(A).normalized(); ctrl = CTRL[rig.name]
    def mix(u):
        rot = dict(op)
        for k in (2, 3, 4, 5):
            for j in (1, 2, 3):
                b = "finger%d-%d.%s" % (k, j, s); rot[b] = op[b].slerp(cl[b], u["f%d" % k])
        for j in (1, 2, 3):
            b = "finger1-%d.%s" % (j, s); rot[b] = oa[b].slerp(wg[b], u["thumb"])
        return rot
    lo = {k: 0.0 for k in ("f2", "f3", "f4", "f5", "thumb")}; hi = {k: 1.0 for k in lo}
    _key(rig, s, mix(lo), f, 1.0)
    for _ in range(3):                                   # palm onto the bar skin (open hand)
        fs(f); d = _axis_dist_L(body, {"palm": ids["palm"]}, C, A, L)["palm"]
        if d[1] is None or d[0] >= R + gap: break
        M = W(rig, "IK_hand." + s).copy(); M.translation += d[1].normalized() * (R + gap + 0.0005 - d[0]); key_ik_world(ctrl, s, f, M)
    for _ in range(8):
        u = {k: (lo[k] + hi[k]) / 2 for k in lo}
        _key(rig, s, mix(u), f, 1.0); fs(f); dd = _axis_dist_L(body, {k: ids[k] for k in lo}, C, A, L)
        hit = _inside_any(body, {k: ids[k] for k in lo}, avoid)
        for k in lo:
            if dd[k][0] >= R + 0.0008 and not hit[k]: lo[k] = u[k]      # 0.8 mm: margin for the in-between frames
            else: hi[k] = u[k]
    _key(rig, s, mix(lo), f, 1.0); fs(f)
    dd = _axis_dist_L(body, ids, C, A, L)
    REFIT.append((rig.name, s, f, min(v[0] for v in dd.values()) - R))
