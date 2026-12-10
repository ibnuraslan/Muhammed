# SpiderBiteShot v002: measured hand-on-surface contact (the v001 hands sank 15-40 mm into tables/armrests/thighs).
# Measures the rendered (subsurf level 1) skin of a hand against surfaces and settles the hand ON them:
# palm 0.5-2.5 mm above, every finger's lowest point 0.5-2.5 mm above (never below). Used by 02_animate.py and the scan.
import bpy, math
from mathutils import Vector, Quaternion, Matrix
from mathutils.bvhtree import BVHTree

_IDX = {}          # (body name, side) -> {"palm": [...], 1..5: [...], "tip": {k: [...]}}  (evaluated-mesh indices)

def _subsurf_on(body, on):
    for m in body.modifiers:
        if m.type == 'SUBSURF':
            m.show_viewport = on
            if on: m.levels = m.render_levels

def bvh_of(obj, poly_filter=None, subsurf=False):
    """world-space BVH of the evaluated object; poly_filter(evaluated mesh, polygon) -> bool keeps a subset"""
    if subsurf: _subsurf_on(obj, True)
    hid = obj.hide_viewport                       # a viewport-hidden object is not evaluated (stale transform): unhide
    if hid: obj.hide_viewport = False; bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get(); e = obj.evaluated_get(dg); m = e.to_mesh(); mw = e.matrix_world.copy()
    vs = [mw @ v.co for v in m.vertices]
    ps = [p.vertices[:] for p in m.polygons if poly_filter is None or poly_filter(m, p)]
    e.to_mesh_clear()
    if hid: obj.hide_viewport = True; bpy.context.view_layer.update()
    if subsurf: _subsurf_on(obj, False)
    return BVHTree.FromPolygons(vs, ps) if ps else None

def leg_filter(obj, side):
    """keep only the clothes polygons skinned to that thigh (the hand rests on the trousers, not the sleeve)"""
    gi = {g.index for g in obj.vertex_groups if g.name in ("upperleg01." + side, "upperleg02." + side)}
    def f(m, p):
        n = 0
        for vi in p.vertices:
            if any(g.group in gi and g.weight > 0.3 for g in m.vertices[vi].groups): n += 1
        return n >= 2
    return f

def _indices(body, s, m):
    key = (body.name, s)
    if key in _IDX: return _IDX[key]
    names = {g.index: g.name for g in body.vertex_groups}
    want = {i: n for i, n in names.items() if n.endswith("." + s) and n.startswith(("finger", "metacarpal", "wrist"))}
    out = {"palm": [], 1: [], 2: [], 3: [], 4: [], 5: [], "tip": {k: [] for k in range(1, 6)}}
    for v in m.vertices:
        best, bw, tot = None, 0.0, 0.0
        for g in v.groups:
            if g.group in want:
                tot += g.weight
                if g.weight > bw: best, bw = want[g.group], g.weight
        if tot < 0.5 or best is None: continue
        if best.startswith("finger"):
            k = int(best[6]); out[k].append(v.index)
            if best[8] == "3": out["tip"][k].append(v.index)
        else:
            out["palm"].append(v.index)
    _IDX[key] = out
    return out

def clearance(p, surfs, U):
    """signed gap (m) of world point p to the surfaces along U (U = away from the surface); None if no surface near.
    surfs: list of (bvh, mode). 'top' = height field: the first upward-facing face met by a ray coming down from 12 cm
    above p (anything below that top inside the footprint counts as inside, so a finger that went right through a slab
    is caught). 'solid' = closed-mesh inside test (a ray along U meets a face from behind), for bars a hand wraps."""
    best = None
    for B, mode in surfs:
        if B is None: continue
        d = None
        if mode == 'top':
            o = p + U * 0.12; left = 0.30
            for _ in range(6):
                hit = B.ray_cast(o, -U, left)
                if hit[0] is None: break
                if hit[1].dot(U) > 0.6:
                    d = (p - hit[0]).dot(U); break
                o = hit[0] - U * 1e-4; left -= hit[3] + 1e-4
            if d is not None and d > 0.12: d = None        # hovering up to 12 cm is reported (so it can be pulled down)
        else:
            hit = B.ray_cast(p, U, 0.10)
            if hit[0] is not None and hit[1].dot(U) > 0.2: d = -hit[3]
            else:
                hit = B.ray_cast(p, -U, 0.03)
                if hit[0] is not None and hit[1].dot(U) > 0.2: d = hit[3]
        if d is not None: best = d if best is None else min(best, d)
    return best

def measure(rig, s, surfs, U, keep_subsurf=False):
    """-> dict palm=min gap of palm/wrist skin, f[k]=min gap of finger k, tip[k]=min gap of its distal pad (m, None=no surface)"""
    body = bpy.data.objects[rig.name + ".body"]
    if not keep_subsurf: _subsurf_on(body, True)
    dg = bpy.context.evaluated_depsgraph_get(); e = body.evaluated_get(dg); m = e.to_mesh(); mw = e.matrix_world
    I = _indices(body, s, m)
    def mn(ids):
        r = None
        for i in ids:
            d = clearance(mw @ m.vertices[i].co, surfs, U)
            if d is not None: r = d if r is None else min(r, d)
        return r
    res = {"palm": mn(I["palm"]), "f": {k: mn(I[k]) for k in range(1, 6)}, "tip": {k: mn(I["tip"][k]) for k in range(1, 6)}}
    e.to_mesh_clear()
    if not keep_subsurf: _subsurf_on(body, False)
    return res

def _shift_hand(rig, s, f, dv):
    pb = rig.pose.bones["IK_hand." + s]
    Mw = rig.matrix_world @ pb.matrix
    pb.matrix = rig.matrix_world.inverted() @ (Matrix.Translation(dv) @ Mw)
    bpy.context.view_layer.update()
    pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)

def _bend(rig, s, k, f, deg):
    """add `deg` of flex to finger k (spread over its 3 joints); the hand limits clamp it"""
    for j, w in ((1, 0.45), (2, 0.35), (3, 0.20)):
        pb = rig.pose.bones["finger%d-%d.%s" % (k, j, s)]; pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = pb.rotation_quaternion @ Quaternion((1, 0, 0), math.radians(deg * w))
        pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)

def _set_hand(rig, s, f, M0, w, U, fd, x):
    """IK hand = M0 lifted x[0] mm along U, pitched x[1] deg and rolled x[2] deg about the wrist point w"""
    lat = fd.cross(U).normalized()
    R = Matrix.Translation(w + U * (x[0] / 1000.0)) @ Matrix.Rotation(math.radians(x[1]), 4, lat) @ \
        Matrix.Rotation(math.radians(x[2]), 4, fd) @ Matrix.Translation(-w)
    pb = rig.pose.bones["IK_hand." + s]
    pb.matrix = rig.matrix_world.inverted() @ (R @ M0); bpy.context.view_layer.update()
    pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)

def _cost(r, lo, hi, curl, palm_w=1.0):
    mid = (lo + hi) / 2 * 1000
    c = 0.0
    parts = [("palm", r["palm"], palm_w)] + [(k, r["f"][k], 0.6 if k == 1 else 1.0) for k in range(2, 6)] + [(1, r["f"][1], 0.4)]
    for k, g, w in parts[:6]:
        if g is None: c += 3000.0 * w; continue
        if w == 0: continue           # off the surface entirely: worse than hovering
        g *= 1000
        if g < 0: c += 80.0 * g * g
        elif curl or k == "palm": c += w * (g - mid) ** 2
        elif g > hi * 1000: c += 0.1 * w * (g - mid)   # no curl: fingers may hover, but stay low
    return c

def settle(rig, s, f, surfs, U=(0, 0, 1), curl=True, lo=0.0005, hi=0.0025, it=20, log=print, tag="", verbose=False,
           x0=(0.0, 0.0, 0.0), orient=True, lim=((-15, 60), (-45, 55), (-40, 40)), palm_w=1.0):
    """Key the hand at frame f so it rests ON the surfaces. 1) lift/pitch/roll the IK hand about the wrist (pattern search)
    so the palm and the fingers sit lo..hi above; 2) bend/straighten each finger to lo..hi (curl=False: only straighten
    fingers out of the surface); 3) last resort: lift the whole hand clear. Returns (measure, x)."""
    sc = bpy.context.scene
    U = Vector(U).normalized(); mid = (lo + hi) / 2
    body = bpy.data.objects[rig.name + ".body"]; _subsurf_on(body, True)
    sc.frame_set(f)
    pb = rig.pose.bones["IK_hand." + s]; M0 = (rig.matrix_world @ pb.matrix).copy(); w = M0.translation.copy()
    fd = rig.matrix_world.to_3x3() @ (rig.pose.bones["wrist." + s].matrix.to_3x3() @ Vector((0, 1, 0)))
    fd = (fd - U * fd.dot(U)).normalized()
    def ev(x):
        _set_hand(rig, s, f, M0, w, U, fd, x); sc.frame_set(f)
        r = measure(rig, s, surfs, U, keep_subsurf=True); return _cost(r, lo, hi, curl, palm_w), r
    x = list(x0); best = ev(x)
    if orient and any(abs(v) > 1e-6 for v in x0):          # the carried-over start can be a bad basin: try neutral too
        b0 = ev([0.0, 0.0, 0.0])
        if b0[0] < best[0]: best, x = b0, [0.0, 0.0, 0.0]
        else: ev(x)
    if orient:
        step = [8.0, 10.0, 10.0]; LIM = list(lim)
        while step[0] > 0.4:
            improved = False
            for i in range(3):
                for sg in (1, -1):
                    y = list(x); y[i] = max(LIM[i][0], min(LIM[i][1], y[i] + sg * step[i]))
                    if y == x: continue
                    c = ev(y)
                    if c[0] < best[0] - 1e-6: best, x, improved = c, y, True; break
            if not improved: step = [v / 2 for v in step]
        _set_hand(rig, s, f, M0, w, U, fd, x); sc.frame_set(f)
        if verbose: log("  orient", [round(v, 1) for v in x], "cost", round(best[0], 2))
    # fingers
    sign = {k: 1.0 for k in range(1, 6)}; last = {}
    for i in range(it):
        sc.frame_set(f); r = measure(rig, s, surfs, U, keep_subsurf=True)
        if verbose: log("  it", i, "palm", r["palm"], "f", r["f"])
        bad = [k for k in range(1, 6) if r["f"][k] is not None and (r["f"][k] < lo or (curl and r["f"][k] > hi))]
        if not bad: break
        for k in bad:
            g = r["f"][k]
            deg = max(-10.0, min(10.0, (g - mid) * 1000 * 1.0))          # +: bend down toward the surface
            if k in last and abs(last[k][1]) > 0.5 and (g - last[k][0]) * last[k][1] * sign[k] > 0: sign[k] = -sign[k]
            _bend(rig, s, k, f, deg * sign[k]); last[k] = (g, deg)
    sc.frame_set(f); r = measure(rig, s, surfs, U, keep_subsurf=True)
    vals = [v for v in [r["palm"]] + [r["f"][k] for k in range(1, 6)] if v is not None]
    if vals and min(vals) < 0:                                            # last resort: lift it clear
        x[0] += (-min(vals) + lo) * 1000; _set_hand(rig, s, f, M0, w, U, fd, x); sc.frame_set(f)
        r = measure(rig, s, surfs, U, keep_subsurf=True)
    _subsurf_on(body, False)
    fmt = lambda v: "--" if v is None else "%.1f" % (v * 1000)
    log("CONTACT", tag, rig.name, s, f, "x", [round(v, 1) for v in x], "palm", fmt(r["palm"]),
        "fingers", " ".join(fmt(r["f"][k]) for k in range(1, 6)), "tips", " ".join(fmt(r["tip"][k]) for k in range(1, 6)))
    return r, x

def copy_hand_keys(rig, s, fa, fbs):
    """key the hand exactly as it is at frame fa (IK target, elbow pole, every finger) at each frame in fbs:
    the IK target is world space, so the hand stays put on its surface while the body moves"""
    names = ["IK_hand." + s, "Pole_elbow." + s] + ["finger%d-%d.%s" % (k, j, s) for k in range(1, 6) for j in (1, 2, 3)]
    ad = rig.animation_data
    fcs = [fc for fc in iter_fcurves(ad.action) if any('pose.bones["%s"]' % n in fc.data_path for n in names)]
    vals = [(fc, fc.evaluate(fa)) for fc in fcs]
    for fb in fbs:
        for fc, v in vals:
            fc.keyframe_points.insert(fb, v, options={'FAST'})
    for fc in fcs: fc.update()

def hand_cost(r, curl=True, palm_w=1.0, lo=0.0005, hi=0.0025):
    return _cost(r, lo, hi, curl, palm_w)

def mirror_hand(rig, f, c, src="L", dst="R"):
    """key the dst hand at f as the mirror image of the src hand about the plane x = c (armature space = world here;
    the MPFB rig is left/right symmetric): IK target and elbow pole by matrix, fingers by X-mirrored quaternions"""
    bpy.context.scene.frame_set(f)
    S = Matrix.Scale(-1, 4, (1, 0, 0)); Sc = Matrix.Translation((2 * c, 0, 0)) @ S
    for n in ("IK_hand.", "Pole_elbow."):
        pa, pb = rig.pose.bones[n + src], rig.pose.bones[n + dst]
        pb.matrix = Sc @ pa.matrix @ S; bpy.context.view_layer.update()
        pb.keyframe_insert("location", frame=f, group=pb.name)
        if n == "IK_hand.":
            pb.rotation_mode = 'QUATERNION'; pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
    for k in range(1, 6):
        for j in (1, 2, 3):
            pa, pb = rig.pose.bones["finger%d-%d.%s" % (k, j, src)], rig.pose.bones["finger%d-%d.%s" % (k, j, dst)]
            q = pa.rotation_quaternion; pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = Quaternion((q.w, q.x, -q.y, -q.z))
            pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)

def repair(rig, s, f0, f1, surfs, U=(0, 0, 1), step=2, floor=0.0003, margin=0.001, passes=6, log=print, tag=""):
    """walk f0..f1: where any part of the hand is below `floor` over the surfaces (the wrist limit can pitch the
    fingers down between keys when the forearm angle changes), key a lift-only correction at the worst frame of each bad
    run (lifted to `margin`), then re-check; repeats until clean. Returns the lowest gap found on the last pass."""
    sc = bpy.context.scene; U = Vector(U).normalized(); body = bpy.data.objects[rig.name + ".body"]
    low = None
    for p in range(passes):
        _subsurf_on(body, True)
        bad = []; run = []; low = None
        for f in range(f0, f1 + 1, step):
            sc.frame_set(f); r = measure(rig, s, surfs, U, keep_subsurf=True)
            v = [x for x in [r["palm"]] + [r["f"][k] for k in range(1, 6)] if x is not None]
            m = min(v) if v else None
            if m is not None and (low is None or m < low[0]): low = (m, f)
            if m is not None and m < floor: run.append((m, f))
            elif run: bad.append(min(run)); run = []
        if run: bad.append(min(run))
        _subsurf_on(body, False)
        if not bad: break
        for m, f in bad:
            sc.frame_set(f); pb = rig.pose.bones["IK_hand." + s]
            M0 = (rig.matrix_world @ pb.matrix).copy()
            _set_hand(rig, s, f, M0, M0.translation.copy(), U, Vector((0, 1, 0)) if abs(U.y) < 0.9 else Vector((1, 0, 0)),
                      [(-m + margin) * 1000, 0.0, 0.0])
            for k in range(1, 6):       # hold the fingers' current shape at the new key
                for j in (1, 2, 3):
                    b = rig.pose.bones["finger%d-%d.%s" % (k, j, s)]; b.keyframe_insert("rotation_quaternion", frame=f, group=b.name)
        log("REPAIR", tag, rig.name, s, "pass", p, "keys", [(f, round(m * 1000, 1)) for m, f in bad])
    if low and low[0] < floor:
        # single-frame lifts kept chasing neighbouring dips: raise every IK key of this hand in the range uniformly
        dz = floor + margin - low[0]; uniform_lift(rig, s, f0, f1, U * dz)
        log("REPAIR", tag, rig.name, s, "uniform lift %.2f mm over f%d-%d" % (dz * 1000, f0, f1))
        _subsurf_on(body, True); low = None
        for f in range(f0, f1 + 1, step):
            sc.frame_set(f); r = measure(rig, s, surfs, U, keep_subsurf=True)
            v = [x for x in [r["palm"]] + [r["f"][k] for k in range(1, 6)] if x is not None]
            if v and (low is None or min(v) < low[0]): low = (min(v), f)
        _subsurf_on(body, False)
    log("REPAIR", tag, rig.name, s, "lowest %.2f mm at f%d" % (low[0] * 1000, low[1]) if low else "no contact")
    return low

def uniform_lift(rig, s, f0, f1, dv):
    """move the IK target of this hand by the world vector dv at every one of its keys in f0..f1"""
    pb = rig.pose.bones["IK_hand." + s]
    fcs = [fc for fc in iter_fcurves(rig.animation_data.action) if fc.data_path == 'pose.bones["IK_hand.%s"].location' % s]
    frames = sorted({round(k.co.x) for fc in fcs for k in fc.keyframe_points if f0 <= k.co.x <= f1})
    new = {}
    for f in frames:
        bpy.context.scene.frame_set(f)
        M = rig.matrix_world @ pb.matrix; new[f] = rig.matrix_world.inverted() @ (Matrix.Translation(dv) @ M)
    for f in frames:
        bpy.context.scene.frame_set(f); pb.matrix = new[f]; bpy.context.view_layer.update()
        pb.keyframe_insert("location", frame=f, group=pb.name)
