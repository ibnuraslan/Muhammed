"""Steering-wheel fix (render-check round): the steering wheels stay still in the car and no finger passes through a rim.

blender -b in.blend --python 06_driver_grip.py -- out.blend

1. 01_set collected every object whose name holds "wheel_" as a road wheel, so the steering wheels got a pivot
   under the car ROOT and 03_animate spun them about the axle like tyres (up to 77 degrees at frame 13), and the
   body's pitch did not move them. Here each steering pivot loses its animation and is parented to the car BODY
   at its frame-1 pose (rotation 0: the pose seat_driver measured the rim from).
2. wrap_grip closed through the rim and the red car's driver could not reach it: every hand key is re-solved
   with hand_poses.grip_object (palm on the back of the rim, fingers and thumb closed until they touch it), the
   red car's driver is moved toward the wheel until his wrists reach, and the grips are solved again.
"""
import bpy, sys, os, math
from mathutils import Matrix, Vector, Quaternion
from mathutils.bvhtree import BVHTree

OUT = sys.argv[sys.argv.index("--") + 1]
PIPE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "pipeline")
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

# 2. real grips: hand_poses.grip_object at every hand key of both drivers. The palm sits on the back of the rim
#    at ten-to-two and each finger and the thumb close until they touch the rim (no finger can end inside it).
#    The red car's driver also sat too far back for his arms (his hands stopped 8-32 cm short of the rim in the
#    original keys): his body moves toward the wheel per key until both wrists reach their targets, then the
#    grips are solved again at the new body positions.
import numpy as _np
exec(open(os.path.join(PIPE, "hand_poses.py")).read())
HANDY = ("wrist", "finger", "metacarpal")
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
def rim_bvh(wheel):
    dg = bpy.context.evaluated_depsgraph_get(); e = wheel.evaluated_get(dg); me = e.to_mesh()
    t = BVHTree.FromPolygons([wheel.matrix_world @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); e.to_mesh_clear()
    return t
def check(rig, Wr, wheel):
    """per side: (edge crossings through the rim, nearest palm/finger skin distance to the rim)"""
    t = rim_bvh(wheel); dg = bpy.context.evaluated_depsgraph_get(); n = {"L": 0, "R": 0}; g = {"L": 9.0, "R": 9.0}
    for c, lab in Wr:
        e = c.evaluated_get(dg); m = e.to_mesh(); mw = c.matrix_world; P = [mw @ v.co for v in m.vertices]
        for i, sd in lab.items():
            r = t.find_nearest(P[i])
            if r[0] is not None: g[sd] = min(g[sd], r[3])
        for ed in m.edges:
            i, j = ed.vertices; sd = lab.get(i) or lab.get(j)
            if not sd: continue
            d = P[j] - P[i]; L = d.length
            if L > 1e-7 and t.ray_cast(P[i], d / L, L)[0] is not None: n[sd] += 1
        e.to_mesh_clear()
    return n, g
def rim_geometry(wheel):
    """wheel-local: centre, normal (toward the driver), rim centreline radius, tube radius"""
    V = _np.array([v.co[:] for v in wheel.data.vertices]); c = V.mean(0)
    _, _, vt = _np.linalg.svd(V - c, full_matrices=False); n = vt[2]
    r = _np.linalg.norm((V - c) - _np.outer((V - c) @ n, n), axis=1)
    rim = V[r > r.max() * 0.80]; rr = _np.linalg.norm((rim - c) - _np.outer((rim - c) @ n, n), axis=1)
    return Vector(c.tolist()), Vector(n.tolist()).normalized(), float((rr.max() + rr.min()) / 2), float((rr.max() - rr.min()) / 2)
def grip_points(rig, wheel, s):
    c, n, R, tr = rim_geometry(wheel); Mw = wheel.matrix_world; R3 = Mw.to_3x3()
    cw = Mw @ c; nw = (R3 @ n).normalized()
    eye = rig.matrix_world @ rig.pose.bones["head"].head
    if nw.dot(eye - cw) < 0: nw = -nw                      # normal points at the driver
    up = (Vector((0, 0, 1)) - nw * nw.z).normalized(); rt = up.cross(nw).normalized()
    if rt.dot(rig.matrix_world @ rig.pose.bones["upperarm01.R"].head - cw) < 0: rt = -rt
    sg = 1 if s == "R" else -1
    rdir = (rt * sg * math.cos(math.radians(30)) + up * math.sin(math.radians(30))).normalized()
    sc_ = Mw.to_scale().x
    C = cw + rdir * R * sc_ + nw * tr * sc_                  # the back of the rim tube, facing the driver
    return C, -nw, -rdir                                     # contact, approach (hand -> rim), fingers point inward
def key_frames(rig):
    return sorted({round(k.co.x) for fc in fcurves(rig) if "IK_hand.L" in fc.data_path for k in fc.keyframe_points})
def grip_all(rn, car):
    rig = O[rn]; wheel = O[car + "_Steering_wheel_GEN4DR_INTERIOR_0"]
    for f in key_frames(rig):
        for s in "LR":
            sc.frame_set(f); C, ap, fd = grip_points(rig, wheel, s)
            grip_object(rig, s, f, wheel, C, ap, finger_dir=fd)
def root_fcs(rig):
    return {fc.array_index: fc for fc in fcurves(rig) if fc.data_path == 'pose.bones["root"].location'}
def reach(rn):
    rig = O[rn]; RL = root_fcs(rig); pb = rig.pose.bones["root"]; worst = 0.0
    for j in range(len(RL[0].keyframe_points)):
        f = round(RL[0].keyframe_points[j].co.x)
        for it in range(6):
            sc.frame_set(f); err = Vector()
            for sd in "LR":
                e = rig.pose.bones["IK_hand." + sd].matrix.translation - rig.pose.bones["wrist." + sd].matrix.translation
                if e.length > 0.003: err += e
            if err.length < 0.003: break
            M = pb.matrix.copy(); M.translation += err * 0.8; pb.matrix = M; bpy.context.view_layer.update()
            for i in range(3):
                kp = RL[i].keyframe_points[j]; v = pb.location[i]; dy = v - kp.co.y
                kp.co.y = v; kp.handle_left.y += dy; kp.handle_right.y += dy; RL[i].update()
        sc.frame_set(f)
        worst = max(worst, max((rig.pose.bones["IK_hand." + sd].matrix.translation - rig.pose.bones["wrist." + sd].matrix.translation).length for sd in "LR"))
    return worst
for rn, car in PAIRS:
    grip_all(rn, car)
    w = reach(rn); print("DRVGRIP", rn, "reach: worst wrist-target gap", round(w * 1000, 1), "mm", flush=True)
    grip_all(rn, car)
    rig = O[rn]; Wr = wear(rig); wheel = O[car + "_Steering_wheel_GEN4DR_INTERIOR_0"]; bad = []
    for f in key_frames(rig)[::2]:
        sc.frame_set(f); n, g = check(rig, Wr, wheel)
        if n["L"] or n["R"] or g["L"] > 0.006 or g["R"] > 0.006: bad.append((f, n, {k: round(v * 1000, 1) for k, v in g.items()}))
    print("DRVGRIP", rn, "keys checked", len(key_frames(rig)[::2]), "not clean (crossings, gap mm):", bad[:30], flush=True)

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
