"""FINGER FIX: bring every touching fingertip to 0.5-2.5 mm above its surface (never inside).
blender -b film.blend --python finger_fix.py -- scan.json out.blend [--inside-only]
For each flagged fingertip (INSIDE, or NEAR 3-8 mm) the two distal joints (fingerN-2, fingerN-3) are flexed or
opened about their own flex axis (local X) by the smallest angle that puts the pad at ~1.5 mm. The distal skin
moves rigidly with the bones, so the solve is exact for the pad; the result is keyed on that frame, smoothed over
time (median of 5) and tapered over 6 frames before and after each contact run, so fingers never pop.
"""
import bpy, sys, json, math
from collections import defaultdict
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from bpy_extras.anim_utils import action_get_channelbag_for_slot
A = sys.argv[sys.argv.index("--") + 1:]
recs = json.load(open(A[0])); OUT = A[1]
if "--inside-only" in A: recs = [r for r in recs if r["d_mm"] < 0]
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.type == 'MESH':
        for m in o.modifiers:
            if m.type == 'SUBSURF' and o.parent and o.parent.type == 'ARMATURE': m.levels = m.render_levels
TARGET, LO, HI = 0.0015, 0.0005, 0.0025
flag = [r for r in recs if r["d_mm"] < LO * 1000 or r["d_mm"] > HI * 1000]
by = defaultdict(dict)                       # (char, finger) -> {frame: rec}
for r in flag: by[(r["char"], r["finger"])][r["f"]] = r
print("[fix] flagged fingertip-frames", len(flag), "fingers", len(by))
def surf_bvh(name, dg):
    o = bpy.data.objects[name]; ev = o.evaluated_get(dg); me = ev.to_mesh(); M = o.matrix_world
    bvh = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); ev.to_mesh_clear(); return bvh
def sdist(bvh, P):
    loc, nor, i, d = bvh.find_nearest(P, 0.08)
    if loc is None: return 0.08
    return d if (P - loc).dot(nor) >= 0 else -d
def tip_vertices(rig, body, dg, bn):
    ev = body.evaluated_get(dg); me = ev.to_mesh(); gi = {g.index: g.name for g in body.vertex_groups}; M = body.matrix_world
    pts = [M @ v.co for v in me.vertices if any(gi.get(g.group) == bn and g.weight > 0.5 for g in v.groups)]
    ev.to_mesh_clear(); return pts
solved = defaultdict(dict)                    # (char, finger) -> {frame: angle}
frames_needed = sorted({f for d in by.values() for f in d})
for f in frames_needed:
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cache = {}
    for (ch, fn), d in by.items():
        if f not in d: continue
        r = d[f]; rig = bpy.data.objects[ch]; body = bpy.data.objects[ch + ".body"]
        side = fn[-1]; idx = fn.split("-")[0]                     # "finger3"
        b2, b3 = rig.pose.bones["%s-2.%s" % (idx, side)], rig.pose.bones["%s-3.%s" % (idx, side)]
        if r["surf"] not in cache: cache[r["surf"]] = surf_bvh(r["surf"], dg)
        bvh = cache[r["surf"]]
        pts = tip_vertices(rig, body, dg, fn)
        if not pts: continue
        W = rig.matrix_world; M2 = W @ b2.matrix; M3 = W @ b3.matrix
        L3 = [M3.inverted() @ p for p in pts]; R23 = M2.inverted() @ M3
        def dmin(a):
            Rx = Matrix.Rotation(math.radians(a / 2), 4, 'X')
            M3n = (M2 @ Rx) @ R23 @ Rx
            return min(sdist(bvh, M3n @ l) for l in L3)
        best = None
        for a in [x * 0.5 for x in range(-60, 81)]:            # -30..+40 deg total flex change
            dm = dmin(a); err = abs(dm - TARGET) + (0.01 if dm < 0 else 0)
            if best is None or err < best[0] or (abs(err - best[0]) < 1e-5 and abs(a) < abs(best[1])): best = (err, a, dm)
        solved[(ch, fn)][f] = (best[1], best[2])
print("[fix] solved", sum(len(v) for v in solved.values()))
# smooth, taper, key
def chan(rig):
    ad = rig.animation_data; return action_get_channelbag_for_slot(ad.action, ad.action_slot)
unresolved = []
for (ch, fn), d in solved.items():
    rig = bpy.data.objects[ch]; side = fn[-1]; idx = fn.split("-")[0]
    fs = sorted(d); ang = {f: d[f][0] for f in fs}
    for f in fs:
        if not (LO - 1e-4 <= d[f][1] <= HI + 1e-4): unresolved.append((ch, fn, f, round(d[f][1] * 1000, 2)))
    sm = {}
    for f in fs:
        w = sorted(ang[g] for g in range(f - 2, f + 3) if g in ang); sm[f] = w[len(w) // 2]
    # runs + taper
    full = dict(sm); runs = []
    for f in fs:
        if runs and f - runs[-1][1] <= 2: runs[-1][1] = f
        else: runs.append([f, f])
    for a, b in runs:
        for k in range(1, 7):
            for g, base in ((a - k, sm[a]), (b + k, sm[b])):
                if g not in full: full[g] = base * (1 - k / 7.0)
        for g in range(a, b + 1):
            if g not in full: full[g] = sm[max(x for x in fs if x <= g)]
    orig = {}
    for g in sorted(full):
        sc.frame_set(g)
        for bn in ("%s-2.%s" % (idx, side), "%s-3.%s" % (idx, side)):
            orig[(g, bn)] = rig.pose.bones[bn].rotation_quaternion.copy()
    for g in sorted(full):
        for bn in ("%s-2.%s" % (idx, side), "%s-3.%s" % (idx, side)):
            pb = rig.pose.bones[bn]; pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = orig[(g, bn)] @ Quaternion((1, 0, 0), math.radians(full[g] / 2))
            pb.keyframe_insert("rotation_quaternion", frame=g, group=bn)
print("[fix] unresolved after solve (pad outside 0.5-2.5 mm):", len(unresolved), unresolved[:30])
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[fix] saved", OUT)
