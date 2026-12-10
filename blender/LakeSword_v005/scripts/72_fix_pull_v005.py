"""LakeSword v005: shot 05 pull (f356-402). The sword's pommel sat 1-2 cm inside the girl's wrist/forearm skin
(body_prop_cross lowerarm01.R, inherited from v003): her grip runs only ~20-30 deg off the forearm.

blender -b in.blend --python 72_fix_pull_v005.py -- out.blend

Per frame, the hand (and the sword in it) is tilted at the wrist about the grip centre, about the axis perpendicular to
blade and forearm, by the smallest angle (0-40 deg, 2.5 deg steps) at which no skin edge of the forearm crosses the sword.
The grip in the fist does not change, so the fingers stay as solved. Angles are smoothed (5 frames) and never reduced
below the per-frame solution. The blade is still in the water/sand at the start, so the tilt reads as the pull's wobble.
Only skin edges count (MPFB helper cubes are masked out of the render).
"""
import bpy, sys, math
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
G = bpy.data.objects["Girl"]; body = bpy.data.objects["Girl.body"]; sw = bpy.data.objects["Sword_Found_05"]
for m in body.modifiers:
    if m.type != 'ARMATURE': m.show_viewport = False
bones = set(G.data.bones.keys()); gi = {g.index: g.name for g in body.vertex_groups}
bg = body.vertex_groups["body"].index
skin = {v.index for v in body.data.vertices if any(g.group == bg and g.weight > 0 for g in v.groups)}
arm = set()
for v in body.data.vertices:
    gs = [g for g in v.groups if gi[g.group] in bones and g.weight > 0]
    if gs and gi[max(gs, key=lambda g: g.weight).group] in ("lowerarm01.R", "lowerarm02.R", "wrist.R") and v.index in skin: arm.add(v.index)
EDG = [tuple(e.vertices) for e in body.data.edges if e.vertices[0] in arm and e.vertices[1] in arm]
def crossings():
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    e = body.evaluated_get(dg); me = e.to_mesh(); M = body.matrix_world
    s = sw.evaluated_get(dg); sm = s.to_mesh(); SM = sw.matrix_world
    t = BVHTree.FromPolygons([SM @ v.co for v in sm.vertices], [tuple(p.vertices) for p in sm.polygons]); s.to_mesh_clear()
    n = 0
    for a, b in EDG:
        p, q = M @ me.vertices[a].co, M @ me.vertices[b].co; d = q - p
        if d.length > 1e-7 and t.ray_cast(p, d.normalized(), d.length)[0] is not None: n += 1
    e.to_mesh_clear(); return n
pb = G.pose.bones["IK_hand.R"]
F0, F1 = 356, 402
base = {}
for f in range(F0, F1 + 1):
    sc.frame_set(f); base[f] = (pb.location.copy(), pb.rotation_quaternion.copy())
for f, (l, q) in base.items():
    pb.location = l; pb.rotation_quaternion = q
    pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
def tilt(f, ang, axis_w, pivot_w):
    """IK target rotated by ang about axis_w through pivot_w (world; the armature sits at the origin with no rotation)"""
    l, q = base[f]
    M0 = Matrix.Translation(l) @ q.to_matrix().to_4x4()          # basis (IK_hand has no parent)
    rest = G.data.bones["IK_hand.R"].matrix_local
    Mp = G.matrix_world @ rest @ M0                              # pose matrix in world
    R = Matrix.Translation(pivot_w) @ Matrix.Rotation(ang, 4, axis_w) @ Matrix.Translation(-pivot_w)
    B = rest.inverted() @ G.matrix_world.inverted() @ R @ Mp
    loc, rot, _ = B.decompose()
    pb.location = loc; pb.rotation_quaternion = rot
sol = {}; geo = {}
for f in range(F0, F1 + 1):
    sc.frame_set(f); bpy.context.view_layer.update()
    S = sw.matrix_world; ax = (S.to_3x3() @ Vector((0, 1, 0))).normalized()
    fa = ((G.matrix_world @ G.pose.bones["wrist.R"].head) - (G.matrix_world @ G.pose.bones["lowerarm02.R"].head)).normalized()
    axis = ax.cross(fa)
    axis = axis.normalized() if axis.length > 1e-6 else Vector((1, 0, 0))
    geo[f] = (axis, S.translation.copy())
    best = 0.0
    if crossings() > 0:
        best = None
        for k in range(1, 17):
            for sgn in (-1, 1):
                tilt(f, sgn * math.radians(2.5 * k), axis, S.translation)
                if crossings() == 0: best = sgn * math.radians(2.5 * k); break
            if best is not None: break
        if best is None: best = 0.0; print("PULL f%d unresolved" % f)
    sol[f] = best
    tilt(f, 0.0, axis, S.translation)
sm = {}
for f in sol:
    w = [sol[g] for g in range(max(F0, f - 2), min(F1, f + 2) + 1)]
    a = sum(w) / len(w)
    sm[f] = sol[f] if abs(sol[f]) > abs(a) else a
left = 0
for f in range(F0, F1 + 1):
    sc.frame_set(f)
    tilt(f, sm[f], *geo[f])
    pb.keyframe_insert("location", frame=f, group=pb.name); pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
    sc.frame_set(f); left += crossings() > 0
print("PULL max tilt %.1f deg, frames still crossing %d" % (max(abs(v) for v in sm.values()) * 180 / math.pi, left))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
