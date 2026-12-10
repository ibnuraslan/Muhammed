"""Steering-wheel fix (render-check round): the steering wheels stay still in the car and no finger passes through a rim.

blender -b in.blend --python 06_driver_grip.py -- out.blend

1. 01_set collected every object whose name holds "wheel_" as a road wheel, so the steering wheels got a pivot
   under the car ROOT and 03_animate spun them about the axle like tyres (up to 77 degrees at frame 13), and the
   body's pitch did not move them. Here each steering pivot loses its animation and is parented to the car BODY
   at its frame-1 pose (rotation 0: the pose seat_driver measured the rim from).
2. seat_driver keys the same car-local rim point every few frames, but its grip search picked a different hand
   roll at each key, and some rolls (and the blends between them) sink fingers into the rim. The hands do not
   need to move on the wheel, so every IK_hand / finger key of each driver takes the values of the key where an
   edge ray cast (as body_prop_cross does) finds both hands clean, or the fewest crossings.
"""
import bpy, sys
from mathutils import Matrix, Vector, Quaternion
from mathutils.bvhtree import BVHTree

OUT = sys.argv[sys.argv.index("--") + 1]
O = bpy.data.objects
sc = bpy.context.scene
PAIRS = (("Driver1", "Car1"), ("Driver", "Car2"))
MOD_OFF = []
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type in ("SUBSURF", "MULTIRES", "MASK") and m.show_viewport: m.show_viewport = False; MOD_OFF.append(m)

def fcurves(obj):
    out = []
    for l in obj.animation_data.action.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out

# 1. steering pivots ------------------------------------------------------------------
sc.frame_set(1)
for _, car in PAIRS:
    piv = O[car + "_Steering_wheel_GEN4DR_INTERIOR_0_piv"]; body = O[car + "_body"]
    piv.animation_data_clear(); piv.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()
    rel = body.matrix_world.inverted() @ piv.matrix_world
    piv.parent = body; piv.matrix_parent_inverse = Matrix.Identity(4); piv.matrix_basis = rel
    print("DRVGRIP", piv.name, "-> parent", body.name, "local", [round(x, 3) for x in rel.translation])

# 2. one clean grip per driver ----------------------------------------------------------
HANDY = ("wrist", "finger", "metacarpal", "lowerarm")
def wear(rig):
    out = []; bones = {b.name for b in rig.data.bones}
    for c in rig.children_recursive:
        if c.type != 'MESH' or c.hide_render: continue
        gi = {g.index: g.name for g in c.vertex_groups}; lab = {}
        for v in c.data.vertices:
            gs = [g for g in v.groups if gi.get(g.group) in bones]
            if gs:
                b = gi[max(gs, key=lambda g: g.weight).group]
                if b.startswith(HANDY): lab[v.index] = b[-1]
        if lab: out.append((c, lab))
    return out

def crossings(rig_obj, Wr, wheel):
    dg = bpy.context.evaluated_depsgraph_get()
    e = wheel.evaluated_get(dg); me = e.to_mesh()
    t = BVHTree.FromPolygons([wheel.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); e.to_mesh_clear()
    n = {"L": 0, "R": 0}
    for c, lab in Wr:
        e = c.evaluated_get(dg); m = e.to_mesh(); mw = c.matrix_world; P = [mw @ v.co for v in m.vertices]
        for ed in m.edges:
            i, j = ed.vertices; s = lab.get(i) or lab.get(j)
            if not s: continue
            d = P[j] - P[i]; L = d.length
            if L > 1e-7 and t.ray_cast(P[i], d / L, L)[0] is not None: n[s] += 1
        e.to_mesh_clear()
    return n

for rn, car in PAIRS:
    rig = O[rn]; Wr = wear(rig); wheel = O[car + "_Steering_wheel_GEN4DR_INTERIOR_0"]
    frames = set()
    for fc in fcurves(rig):
        if "IK_hand.L" in fc.data_path: frames |= {round(k.co.x) for k in fc.keyframe_points}
    best = {}
    for f in sorted(frames):
        sc.frame_set(f); n = crossings(rig, Wr, wheel)
        for s in "LR":
            if s not in best or n[s] < best[s][0]: best[s] = (n[s], f)
    print("DRVGRIP", rn, "clean key per hand (crossings, frame):", best)
    for fc in fcurves(rig):
        dp = fc.data_path
        if not dp.startswith('pose.bones["'): continue
        b = dp.split('"')[1]
        if not b.startswith(("IK_hand.", "finger", "metacarpal", "wrist")): continue
        fref = best[b[-1]][1]
        v = fc.evaluate(fref)
        for kp in fc.keyframe_points:
            dy = v - kp.co.y; kp.co.y = v; kp.handle_left.y += dy; kp.handle_right.y += dy
        fc.update()

# 2b. reach (after the freeze, which moves the IK targets): the red car's driver (casualsuit01) sat too far back for his arms; in the original keys his hands
#     stopped 8-32 cm short of the rim (1242-1386) and the right hand 7.5 cm short from 1626 on. Per root key,
#     move his body toward the wheel along the hands' reach error until both wrists reach their IK targets.
def root_fcs(rig):
    g = {}
    for fc in fcurves(rig):
        if fc.data_path == 'pose.bones["root"].location': g[fc.array_index] = fc
    return g
for rn, _ in PAIRS:
    rig = O[rn]; RL = root_fcs(rig); pb = rig.pose.bones["root"]
    nk = len(RL[0].keyframe_points); worst = 0.0; moved = 0.0
    for j in range(nk):
        f = round(RL[0].keyframe_points[j].co.x)
        for it in range(6):
            sc.frame_set(f)
            err = Vector()
            for sd in "LR":
                e = rig.pose.bones["IK_hand." + sd].matrix.translation - rig.pose.bones["wrist." + sd].matrix.translation
                if e.length > 0.003: err += e
            if err.length < 0.003: break
            M = pb.matrix.copy(); M.translation += err * 0.8; pb.matrix = M
            bpy.context.view_layer.update()
            for i in range(3):
                kp = RL[i].keyframe_points[j]; v = pb.location[i]; dy = v - kp.co.y
                kp.co.y = v; kp.handle_left.y += dy; kp.handle_right.y += dy
                RL[i].update()
        sc.frame_set(f)
        e = max((rig.pose.bones["IK_hand." + sd].matrix.translation - rig.pose.bones["wrist." + sd].matrix.translation).length for sd in "LR")
        worst = max(worst, e)
    print("DRVGRIP", rn, "reach pass: root keys", nk, "worst wrist-target gap after", round(worst * 1000, 1), "mm", flush=True)

# 3. the frozen grip still closed through the rim (wrap_grip is tighter than the rim): per hand, open the
#    fingers a little and slide the IK hand a few mm, keeping skin within 4 mm of the rim (no gap) ------------
import itertools
from mathutils import Vector, Quaternion
def chans(rig, side):
    g = {}
    for fc in fcurves(rig):
        dp = fc.data_path
        if dp.startswith('pose.bones["'):
            b = dp.split('"')[1]
            if b.endswith("." + side): g.setdefault(b, {}).setdefault(dp.rsplit(".", 1)[1], {})[fc.array_index] = fc
    return g
def set_all(fcs, vals):
    for i, fc in fcs.items():
        for kp in fc.keyframe_points:
            dy = vals[i] - kp.co.y; kp.co.y = vals[i]; kp.handle_left.y += dy; kp.handle_right.y += dy
        fc.update()
def gap(rig, Wr, wheel, side):
    dg = bpy.context.evaluated_depsgraph_get()
    e = wheel.evaluated_get(dg); me = e.to_mesh()
    t = BVHTree.FromPolygons([wheel.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); e.to_mesh_clear()
    best = 9.0
    for c, lab in Wr:
        e = c.evaluated_get(dg); m = e.to_mesh(); mw = c.matrix_world
        for i, sd in lab.items():
            if sd == side:
                r = t.find_nearest(mw @ m.vertices[i].co)
                if r[0] is not None: best = min(best, r[3])
        e.to_mesh_clear()
    return best
for rn, car in PAIRS:
    rig = O[rn]; Wr = wear(rig); wheel = O[car + "_Steering_wheel_GEN4DR_INTERIOR_0"]
    kf = sorted({round(k.co.x) for fc in fcurves(rig) if "IK_hand.L" in fc.data_path for k in fc.keyframe_points})
    fref = kf[len(kf) // 2]       # every hand key is identical now, so one frame stands for all
    for side in "LR":
        g = chans(rig, side)
        loc0 = [g["IK_hand." + side]["location"][i].keyframe_points[0].co.y for i in range(3)]
        fq0 = {b: [d["rotation_quaternion"][i].keyframe_points[0].co.y for i in range(4)]
               for b, d in g.items() if b.startswith("finger") and "rotation_quaternion" in d}
        res = []
        for k in (1.0, 0.8, 0.6, 0.45):
            for b, q in fq0.items():
                set_all(g[b]["rotation_quaternion"], list(Quaternion().slerp(Quaternion(q), k)))
            for off in itertools.product((-2, -1, 0, 1, 2), repeat=3):
                d = Vector(off) * 0.010
                set_all(g["IK_hand." + side]["location"], [loc0[i] + d[i] for i in range(3)])
                sc.frame_set(fref)
                n = crossings(rig, Wr, wheel)[side]
                if n <= 60:
                    gp = gap(rig, Wr, wheel, side)
                    if gp <= 0.004: res.append((n, round(1 - k, 2) + d.length, k, tuple(d)))
            if any(r[0] == 0 for r in res): break
        if not res: res = [(999, 0, 1.0, (0, 0, 0))]
        res.sort(); n, _, k, d = res[0]
        for b, q in fq0.items():
            set_all(g[b]["rotation_quaternion"], list(Quaternion().slerp(Quaternion(q), k)))
        set_all(g["IK_hand." + side]["location"], [loc0[i] + d[i] for i in range(3)])
        print("DRVGRIP", rn, side, "crossings", n, "finger open k", k, "IK offset", d, flush=True)

# 3b. the wrist limits clamp the hand roll differently as the body leans (braking, acting), so one offset is
#     not clean at every key: per IK key, walk the hand in 5 mm steps from the previous key's offset until the
#     rim is clean and the skin still touches it.
def score(rig, Wr, wheel, side, f):
    sc.frame_set(f)
    n = crossings(rig, Wr, wheel)[side]
    return n + max(0.0, gap(rig, Wr, wheel, side) - 0.004) * 1000     # graded, so the walk has a direction
DIRS = [Vector(v) * 0.005 for v in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))]
for rn, car in PAIRS:
    rig = O[rn]; Wr = wear(rig); wheel = O[car + "_Steering_wheel_GEN4DR_INTERIOR_0"]
    for side in "LR":
        L = chans(rig, side)["IK_hand." + side]["location"]
        base = [L[i].keyframe_points[0].co.y for i in range(3)]
        nk = len(L[0].keyframe_points)
        d = Vector(); bad = []
        for j in reversed(range(nk)):          # from the end (clean in the hold) back to the entry
            f = round(L[0].keyframe_points[j].co.x)
            def put(dd):
                for i in range(3):
                    kp = L[i].keyframe_points[j]; v = base[i] + dd[i]; dy = v - kp.co.y
                    kp.co.y = v; kp.handle_left.y += dy; kp.handle_right.y += dy
                    L[i].update()
            put(d); sc_ = score(rig, Wr, wheel, side, f); it = 0
            while sc_ > 0 and it < 14:
                cands = []
                for st in DIRS:
                    if (d + st).length > 0.05: continue
                    put(d + st); cands.append((score(rig, Wr, wheel, side, f), (d + st).length, d + st))
                cands.sort(key=lambda c: (c[0], c[1]))
                if not cands or cands[0][0] >= sc_: break
                sc_, _, d = cands[0]; d = d.copy(); it += 1
            put(d)
            if sc_ > 0: bad.append((f, round(sc_, 1)))
        print("DRVGRIP", rn, side, "per-key pass: keys", nk, "not clean", bad, flush=True)

# 4. the road wheels: 01_set took the rolling radius from the first "wheel_" object, the steering wheel
#    (0.151 m), so the tyres spun about twice too fast. Scale their spin to the tyre radius.
sc.frame_set(1)
for _, car in PAIRS:
    root = O[car]; r_old = root["wheel_r"]
    tyre = O[car + "_Wheel_FL_RIMSTOCK_02_1_0"]
    zs = [(tyre.matrix_world @ v.co).z for v in tyre.data.vertices]
    r_new = (max(zs) - min(zs)) / 2
    for p in root.children:
        if p.name.endswith("_piv") and "Steering" not in p.name and p.animation_data and p.animation_data.action:
            for fc in fcurves(p):
                if fc.data_path == "rotation_euler":
                    for kp in fc.keyframe_points:
                        for attr in ("co", "handle_left", "handle_right"):
                            v = getattr(kp, attr); v.y *= r_old / r_new
                    fc.update()
    root["wheel_r"] = r_new
    print("DRVGRIP", car, "tyre radius", round(r_new, 3), "spin scaled by", round(r_old / r_new, 3))

for m in MOD_OFF: m.show_viewport = True
bpy.ops.wm.save_as_mainfile(filepath=OUT)
