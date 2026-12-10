"""HAND FIX: fingertips INSIDE a surface by more than 0.5 mm -> move the whole hand (IK_hand) out along the
surface normal so the deepest tip sits at 1.5 mm. With --settle, a hand whose closest tip hovers 3-8 mm off a
surface is also moved in so that tip sits at 1.5 mm. Per-frame keys, smoothed (median 5) and tapered over 8
frames before/after each run so the hand glides, never pops.
blender -b film.blend --python hand_fix.py -- scan.json out.blend"""
import bpy, sys, json
from collections import defaultdict
from mathutils import Vector
from mathutils.bvhtree import BVHTree
A = sys.argv[sys.argv.index("--") + 1:]; recs = json.load(open(A[0])); OUT = A[1]; SETTLE = "--settle" in A
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.type == 'MESH' and o.parent and o.parent.type == 'ARMATURE':
        for m in o.modifiers:
            if m.type == 'SUBSURF': m.levels = m.render_levels
allmin = defaultdict(dict)     # (char, side) -> {frame: closest tip record}
for r in recs:
    k = (r["char"], r["finger"][-1]); cur = allmin[k].get(r["f"])
    if cur is None or r["d_mm"] < cur["d_mm"]: allmin[k][r["f"]] = r
deep = defaultdict(dict)
for k, d in allmin.items():
    for f, r in d.items():
        if r["d_mm"] < -0.5 or (SETTLE and r["d_mm"] > 3.0): deep[k][f] = r
print("[hand] hands with penetrating tips:", {k: len(v) for k, v in deep.items()})
delta = defaultdict(dict)
frames = sorted({f for d in deep.values() for f in d})
for f in frames:
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); cache = {}
    for k, d in deep.items():
        if f not in d: continue
        r = d[f]; s = r["surf"]
        if s not in cache:
            o = bpy.data.objects[s]; ev = o.evaluated_get(dg); me = ev.to_mesh(); M = o.matrix_world
            cache[s] = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); ev.to_mesh_clear()
        P = Vector(r["p"]); loc, nor, i, dist = cache[s].find_nearest(P, 0.1)
        if loc is None: continue
        delta[k][f] = nor.normalized() * (-r["d_mm"] / 1000.0 + 0.0015)
def smooth(dd):
    fs = sorted(dd); out = {}
    for f in fs:
        w = [dd[g] for g in range(f - 2, f + 3) if g in dd]
        out[f] = Vector([sorted(v[i] for v in w)[len(w) // 2] for i in range(3)])
    runs = []
    for f in fs:
        if runs and f - runs[-1][1] <= 3: runs[-1][1] = f
        else: runs.append([f, f])
    for a, b in runs:
        for g in range(a, b + 1):
            if g not in out: out[g] = out[max(x for x in fs if x <= g)]
        for kk in range(1, 9):
            for g, base in ((a - kk, out[a]), (b + kk, out[b])):
                if g not in out: out[g] = base * (1 - kk / 9.0)
    return out
nkeys = 0
for (ch, side), dd in delta.items():
    rig = bpy.data.objects[ch]; bn = "IK_hand." + side; pb = rig.pose.bones[bn]; B = rig.data.bones[bn]
    sm = smooth(dd); base = {}
    for g in sorted(sm): sc.frame_set(g); base[g] = (pb.location.copy(), pb.rotation_quaternion.copy())
    toW = rig.matrix_world.to_3x3() @ B.matrix_local.to_3x3()
    for g in sorted(sm):
        pb.location = base[g][0] + toW.inverted() @ sm[g]; pb.rotation_quaternion = base[g][1]
        pb.keyframe_insert("location", frame=g, group=bn); pb.keyframe_insert("rotation_quaternion", frame=g, group=bn); nkeys += 1
    print("[hand] %s %s: %d frames, max offset %.1f mm" % (ch, side, len(sm), 1000 * max(v.length for v in sm.values())))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); print("[hand] keys", nkeys, "saved", OUT)
