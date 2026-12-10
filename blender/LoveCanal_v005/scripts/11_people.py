"""LoveCanal v004: a person in every shot (no stretch over 0.7 s without one).
blender -b work/a_restyle.blend -P 11_people.py -- out.blend
The v003 rigs and their actions are left untouched. Extra appearances use linked-duplicate rigs of the
same characters (same meshes, materials and garments) with their own actions, parked far away outside
their shots. S8's camera is raised so the boy on the lawn above the toxic pocket is in frame."""
import bpy, sys, os, math
from mathutils import Vector, Matrix, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.abspath(os.path.join(HERE, "..", "..", "pipeline"))
exec(open(os.path.join(PIPE, "anim_lib.py")).read())
exec(open(os.path.join(PIPE, "hand_poses.py")).read())
def ground_z(x, y): return 0.0
args = sys.argv[sys.argv.index("--") + 1:]; out = args[0]
sc = bpy.context.scene; OB = bpy.data.objects
R_ = math.radians

# ------------------------------------------------------------------ linked duplicates
def dup_char(src_name, new_name, park):
    src = OB[src_name]
    r2 = src.copy(); r2.name = new_name
    r2.animation_data_clear()
    for c in src.users_collection: c.objects.link(r2)
    for pb in r2.pose.bones:
        for con in pb.constraints:
            for attr in ("target", "pole_target"):
                if getattr(con, attr, None) == src: setattr(con, attr, r2)
        pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
    for ch in src.children:
        c2 = ch.copy(); c2.name = new_name + ch.name[len(src_name):]
        c2.animation_data_clear()
        for c in ch.users_collection: c.objects.link(c2)
        c2.parent = r2; c2.parent_type = ch.parent_type; c2.parent_bone = ch.parent_bone
        c2.matrix_parent_inverse = ch.matrix_parent_inverse.copy()
        for m in c2.modifiers:
            if hasattr(m, "object") and m.object == src: m.object = r2
        for con in c2.constraints:
            if getattr(con, "target", None) == src: con.target = r2
        c2.hide_render = ch.hide_render; c2.hide_viewport = ch.hide_viewport
    r2.animation_data_create()
    r2.rotation_mode = 'QUATERNION'
    r2.location = park; r2.rotation_quaternion = (1, 0, 0, 0)
    r2.keyframe_insert("location", frame=0); r2.keyframe_insert("rotation_quaternion", frame=0)
    return r2

def place(o, fa, fb, park, loc, yaw):
    """object at world loc/yaw from fa to fb (constant keys), parked before and after"""
    q = Quaternion((0, 0, 1), R_(yaw))
    for f, L, Q in ((fa, Vector(loc), q), (fb + 1, Vector(park), Quaternion())):
        o.location = L; o.rotation_quaternion = Q
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)

def constant_obj(o):
    a = o.animation_data.action
    for fc in fcurves(a):
        if fc.data_path in ("location", "rotation_quaternion"):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def fcurves(a):
    if hasattr(a, "fcurves"):
        try: return list(a.fcurves)
        except Exception: pass
    return [fc for l in a.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]

# ------------------------------------------------------------------ pose helpers (as in the v002/v003 build)
def stand(H, f, pos=(0, 0), yaw=0.0, flex=4, spine=4, twist=0.0, head=(4, 0), side=0.0, dz=0.0):
    H.key_root(f, Vector((pos[0], pos[1], H.root_head.z - 0.015 + dz)), yaw=yaw, flex=flex, side=side)
    H.key_spine(f, flex=spine, twist=twist, head=head)
    for s in "LR": H.key_foot(s, f, H.foot_xy(s, Vector(pos), yaw), yaw)

def hang_hand(H, s, f, root_off=Vector((0, 0, 0)), swing=0.0):
    """relaxed hand at the thigh, carried by the root offset (local frame, character faces -Y)"""
    sx = 1 if s == "L" else -1
    sh = H.r.BN["upperarm01." + s].head_local
    W = Vector((sh.x + 0.095 * sx, sh.y - 0.04 - swing, sh.z - 0.56)) + root_off
    H.key_hand(s, f, W, Vector((0, -0.12 - swing * 0.5, -1)), Vector((-sx, 0.0, 0)), pole=W + Vector((0.3 * sx, 0.5, 0.25)))

def face(H, f, brow=0.0, lid=-6, jaw=0.0):
    if lid > -50: lid = max(lid, -12.0)
    brow = min(max(brow, -0.002), 0.003)
    PB_ = H.r.PB
    for s_ in "LR":
        for b_ in ("oculi01.", "oculi02."):
            if b_ + s_ in PB_:
                pb = PB_[b_ + s_]; pb.location = (0, 0, brow); pb.keyframe_insert("location", frame=f)
        if "orbicularis03." + s_ in PB_:
            pb = PB_["orbicularis03." + s_]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (R_(lid), 0, 0); pb.keyframe_insert("rotation_euler", frame=f)
    pb = PB_["jaw"]; pb.rotation_mode = 'XYZ'; pb.rotation_euler = (R_(jaw), 0, 0); pb.keyframe_insert("rotation_euler", frame=f)

def blinks(H, fa, fb, every=110, ofs=25):
    face(H, fa)
    for fb_ in range(fa + ofs, fb - 10, every):
        face(H, fb_); face(H, fb_ + 4, lid=-55); face(H, fb_ + 9)
    face(H, fb)

def head_keys(H, f, pitch, yaw):
    for n, w in H.HEAD_W.items():
        H.r.key_rot(n, f, [("X", pitch * w), ("Z", yaw * w)])

def idle(H, fa, fb, heads, spine=4, step=20, amp=1.2):
    """standing idle: breathing spine, weight shift, relaxed arms; heads = [(frame, pitch, yaw)] keyed on top"""
    for i, f in enumerate(list(range(fa, fb, step)) + [fb]):
        side = 1.2 * math.sin(i * 0.9)
        stand(H, f, (0, 0), 0.0, flex=3, spine=spine + amp * math.sin(i * 1.7), side=side)
        off = Vector((0, 0, 0))
        hang_hand(H, "L", f, off, swing=0.01 * math.sin(i * 1.3)); hang_hand(H, "R", f, off, swing=-0.01 * math.sin(i * 1.3))
    for f, p, y in heads: head_keys(H, f, p, y)
    for s in "LR": apply_pose(H.r.o, s, "relaxed", fa)
    blinks(H, fa, fb)

def walk_fwd(H, fa, fb, dist, heads, stride=0.68, ease=True):
    """walk forward (local -Y) `dist` metres from fa to fb, arms swinging, ending in a settle"""
    n = fb - fa
    def s_of(f):
        u = (f - fa) / n
        return dist * (u if not ease else (0.5 * u + 0.5 * (u * u * (3 - 2 * u))))
    path = lambda f: Vector((0, -s_of(min(max(f, fa), fb)), 0))
    H.walk(path, lambda f: 0.0, fa, fb, stride=stride, lift=0.07, lean=5.0, step=2)
    for f in list(range(fa, fb, 2)) + [fb]:
        cyc = (s_of(f) / stride) % 1.0
        z = -0.03 - 0.022 * (0.5 + 0.5 * math.cos(4 * math.pi * cyc))
        off = Vector((0, -s_of(f), z))
        sw = 0.09 * math.sin(2 * math.pi * cyc)
        hang_hand(H, "L", f, off, swing=-sw); hang_hand(H, "R", f, off, swing=sw)
    for f, p, y in heads: head_keys(H, f, p, y)
    for s in "LR": apply_pose(H.r.o, s, "relaxed", fa)
    blinks(H, fa, fb)

def finish(o):
    constant_obj(o)

# ------------------------------------------------------------------ staging
P = lambda i: (5000.0 + 40 * i, -6000.0, -600.0)          # park positions (far from every set and camera)
made = []

# S7 625-764: the neighbour walks along the lawn in front of the two houses on top of the cut-away
o = dup_char("Neighbour", "Neighbour_S7", P(0)); H = Human(Rig(o)); made.append(o)
# she walks toward the camera between the fence pieces (x 597.7 / 600.1), face to camera
place(o, 625, 764, P(0), (598.9, -2.95, 0.0), 0.0)
walk_fwd(H, 625, 764, 2.35, [(625, 2, 0), (690, 0, 12), (764, 3, -6)])
finish(o)

# S8 765-914 and S17 1495-1551: the boy
o = dup_char("Boy", "Boy_X", P(1)); H = Human(Rig(o)); made.append(o)
place(o, 765, 914, P(1), (598.9, -6.45, 0.0), -16.0)
idle(H, 765, 914, [(765, 6, 0), (800, 4, 22), (850, 12, -10), (914, 16, -4)])
place(o, 1495, 1551, P(1), (1501.35, -3.25, 0.0), -4.0)
idle(H, 1495, 1551, [(1495, 10, 0), (1520, 22, 18), (1551, 24, 22)])
finish(o)

# S11 1034-1135, S13 1136-1220, S14 1221-1282, S15 1283-1369: a site worker
o = dup_char("Worker", "Worker_B", P(2)); H = Human(Rig(o)); made.append(o)
place(o, 1034, 1135, P(2), (900.0, 14.0, 0.0), 0.0)   # between the two truck cabs, directing them
idle(H, 1034, 1135, [(1034, 0, -15), (1080, -4, 15), (1135, 0, 5)])
place(o, 1136, 1220, P(2), (895.5, -6.5, 0.0), -55.0)
idle(H, 1136, 1220, [(1136, 6, -30), (1180, 10, -38), (1220, 4, -20)])
place(o, 1221, 1282, P(2), (896.0, -6.0, 0.0), -55.0)
idle(H, 1221, 1282, [(1221, 2, 8), (1250, 4, 18), (1282, 2, 12)])
place(o, 1283, 1369, P(2), (588.6, 54.2, 0.0), -30.0)
idle(H, 1283, 1369, [(1283, 4, 30), (1325, 2, 0), (1369, 4, -25)])
finish(o)

# S16 1370-1494: the father in the basement, looking down at the seep
o = dup_char("Father", "Father_S16", P(3)); H = Human(Rig(o)); made.append(o)
place(o, 1370, 1494, P(3), (1199.6, 1.3, 0.0), 143.0)
idle(H, 1370, 1494, [(1370, 10, 0), (1420, 24, -6), (1494, 28, 4)], spine=8)
finish(o)

# S18 1552-1607: the mother walks across the foreground under the water tower
o = dup_char("Mother", "Mother_S18", P(4)); H = Human(Rig(o)); made.append(o)
place(o, 1552, 1607, P(4), (1803.0, -13.2, 0.0), -30.0)
walk_fwd(H, 1552, 1607, 1.05, [(1552, -6, 0), (1607, -10, 0)], ease=False)
finish(o)

# ------------------------------------------------------------------ camera re-paths (baked per-frame keys)
cam = sc.camera
def cam_fc(i): return next(fc for fc in fcurves(cam.animation_data.action) if fc.data_path == "location" and fc.array_index == i)
def remap(i, fa, fb, fn):
    fc = cam_fc(i); n = 0
    for k in fc.keyframe_points:
        if fa <= k.co.x <= fb:
            v = fn(k.co.x, k.co.y); d = v - k.co.y
            k.co.y = v; k.handle_left.y += d; k.handle_right.y += d; n += 1
    fc.update(); return n
# S8 765-914: pulled back and raised so the lawn with the boy AND the toxic pocket stay in frame; a slow 3 m push
u8 = lambda f: (f - 765) / 149.0
print("[people] S8 y", remap(1, 765, 914, lambda f, y: -18.5 + 3.0 * smooth(u8(f))))
print("[people] S8 z", remap(2, 765, 914, lambda f, z: -2.6 - 0.3 * u8(f)))
# S16 1370-1494: half the push-in so the father stays in frame
print("[people] S16 y", remap(1, 1370, 1494, lambda f, y: -1.7 + (y + 1.7) * 0.5))
for o in made: print("[people] made", o.name, len(o.children))
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("[people] saved", out)
