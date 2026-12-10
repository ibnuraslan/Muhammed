"""LakeSword v005: the girl's right-hand grip on the sword in 05 (f360-450).

blender -b in.blend --python 71_fix_grip_fingers_v005.py -- out.blend

 - body_prop_cross (also in v003): her middle finger sank 3-5 mm into the grip (f385-449). finger_scan.py missed it: the
   Sketchfab sword has a tang mesh inside the grip, so ray parity reads "outside". Here the test is radial against the
   grip's OUTER profile (per 5 mm band along the blade axis and per 20-degree sector around it: the grip is oval).
 - qa_check CLAW (fan rule, added by the v004 curl fix): the ring finger was bent much more than its neighbours and the
   little finger opened late in the shot, so the fingertips fanned >30 deg apart.
Per frame: (1) the middle finger opens (its three joints together, 30/40/30) until every vertex of its last two phalanges
sits >= 0.5 mm outside the grip; (2) ring and little fingers take the middle finger's joint bends (measured the way
qa_check measures them); (3) any finger 2-5 still inside the grip opens the same way. Tried and dropped: hand_poses'
"wrap_grip" preset (left every finger 8-18 mm off the grip on this child-sized hand) and copying joint quaternions
between fingers (each finger has its own rest roll, so the bends differ).
"""
import bpy, sys, math
from mathutils import Vector, Quaternion
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
G = bpy.data.objects["Girl"]; body = bpy.data.objects["Girl.body"]; sw = bpy.data.objects["Sword_Found_05"]
for m in body.modifiers:
    if m.type != 'ARMATURE': m.show_viewport = False
bones = set(G.data.bones.keys()); gi = {g.index: g.name for g in body.vertex_groups}
bodyg = body.vertex_groups.get("body")
DOM = {}
for v in body.data.vertices:
    gs = [g for g in v.groups if gi[g.group] in bones and g.weight > 0]
    if not gs: continue
    if bodyg is not None and not any(g.group == bodyg.index and g.weight > 0 for g in v.groups): continue
    DOM[v.index] = gi[max(gs, key=lambda g: g.weight).group]
prof = {}
for v in sw.data.vertices:
    k = round(v.co.y / 0.005); a = int((math.degrees(math.atan2(v.co.z, v.co.x)) + 180) // 20) % 18
    prof[(k, a)] = max(prof.get((k, a), 0.0), (v.co.x ** 2 + v.co.z ** 2) ** 0.5)
def grip_r(y, x, z):
    a0 = int((math.degrees(math.atan2(z, x)) + 180) // 20) % 18
    rs = [prof[(k, a)] for (k, a) in prof if abs(k * 0.005 - y) <= 0.0075 and min((a - a0) % 18, (a0 - a) % 18) <= 1]
    return max(rs) if rs else None
from mathutils.bvhtree import BVHTree
SW_T = [None, None]
def sword_tree():
    f = sc.frame_current
    if SW_T[0] != f:
        dg = bpy.context.evaluated_depsgraph_get(); e = sw.evaluated_get(dg); me = e.to_mesh(); M = sw.matrix_world
        SW_T[1] = BVHTree.FromPolygons([M @ v.co for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); e.to_mesh_clear(); SW_T[0] = f
    return SW_T[1]
EDGES = {}
def measure(idx):
    """radial clearance outside the grip (m); -1 mm if any edge of these phalanges crosses the sword (guard included)"""
    dg = bpy.context.evaluated_depsgraph_get(); dg.update()
    e = body.evaluated_get(dg); me = e.to_mesh(); M = body.matrix_world; Si = sw.matrix_world.inverted(); g = 1.0
    P = {i: M @ me.vertices[i].co for i in idx}
    for i, w in P.items():
        p = Si @ w
        if -0.05 <= p.y <= 0.065:
            r = grip_r(p.y, p.x, p.z)
            if r: g = min(g, (p.x ** 2 + p.z ** 2) ** 0.5 - r)
    key = tuple(sorted(idx))
    if key not in EDGES:
        s_ = set(idx); EDGES[key] = [tuple(ed.vertices) for ed in body.data.edges if ed.vertices[0] in s_ and ed.vertices[1] in s_]
    t = sword_tree()
    for a, b in EDGES[key]:
        d = P[b] - P[a]
        if d.length > 1e-7 and t.ray_cast(P[a], d.normalized(), d.length)[0] is not None: g = min(g, -0.001); break
    e.to_mesh_clear(); return g
def bend(n):                                       # qa_check.py's measure
    pb = G.pose.bones[n]; par = pb.parent
    rel = par.matrix.to_3x3().inverted() @ pb.matrix.to_3x3()
    rest = par.bone.matrix_local.to_3x3().inverted() @ pb.bone.matrix_local.to_3x3()
    return math.degrees((rest.inverted() @ rel).to_euler().x)
W = (0.3, 0.4, 0.3)
def open_until_clear(k):
    names = ["finger%d-%d.R" % (k, j) for j in (1, 2, 3)]
    VS = [i for i, n in DOM.items() if n in names[1:]]
    c0 = measure(VS)
    if c0 >= 0.0005: return c0
    base = {n: G.pose.bones[n].rotation_quaternion.copy() for n in names}
    def setd(d):
        for n, w in zip(names, W): G.pose.bones[n].rotation_quaternion = base[n] @ Quaternion((1, 0, 0), d * w)
    setd(math.radians(5)); sign = 1.0 if measure(VS) > c0 else -1.0
    lo, hi = 0.0, math.radians(45)
    for _ in range(14):
        mid = (lo + hi) / 2; setd(sign * mid)
        if measure(VS) < 0.001: lo = mid
        else: hi = mid
    setd(sign * hi); return measure(VS)
rep = {k: 1.0 for k in (2, 3, 4, 5)}
for f in range(360, 451):
    sc.frame_set(f)
    rep[3] = min(rep[3], open_until_clear(3))
    for k in (4, 5):                               # match the middle finger's bends joint by joint
        for j in (1, 2, 3):
            n = "finger%d-%d.R" % (k, j); bpy.context.view_layer.update()
            d = bend("finger3-%d.R" % j) - bend(n)
            G.pose.bones[n].rotation_quaternion = G.pose.bones[n].rotation_quaternion @ Quaternion((1, 0, 0), math.radians(d))
            bpy.context.view_layer.update()
            d2 = bend("finger3-%d.R" % j) - bend(n)  # local X sign differs per rig side: flip if it moved the wrong way
            if abs(d2) > abs(d) * 0.5:
                G.pose.bones[n].rotation_quaternion = G.pose.bones[n].rotation_quaternion @ Quaternion((1, 0, 0), math.radians(-2 * d))
    for k in (2, 4, 5):
        rep[k] = min(rep[k], open_until_clear(k))
    for k in range(1, 6):
        for j in (1, 2, 3):
            n = "finger%d-%d.R" % (k, j); G.pose.bones[n].keyframe_insert("rotation_quaternion", frame=f, group=n)
for k, c in sorted(rep.items()):
    print("GRIP finger%d: min clearance from the grip %.1f mm" % (k, c * 1000))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("SAVED", OUT)
