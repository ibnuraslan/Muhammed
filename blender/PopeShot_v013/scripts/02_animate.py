"""PopeShot v013 stage B: acting, the bullet, set teleports, the ONE camera (no cuts), the light flashes, the VO.
blender -b a.blend --python 02_animate.py -- <vo.mp3> <out.blend>
Built to the client's VO (v012 recording, word times from pocketsphinx), frames 1-1475.
All rigs stay at the world origin; their root and IK bones carry them between sets. Every set change happens inside a
short full-frame warm flash (FlashCard in front of the lens): the camera, the characters and the bullet jump only there."""
import bpy, sys, math, random, os, json
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
import random
args = sys.argv[sys.argv.index("--") + 1:]
VO, OUT = args[0], args[1]
random.seed(31)
END = 1475
# set switches (first frame of the new set) and the set table
SW = [233, 441, 557, 698, 1057, 1263, 1401]
SETS = [(1, 232, "SQ"), (233, 440, "AN"), (441, 556, "SQ"), (557, 697, "TH"), (698, 1056, "CE"), (1057, 1262, "SH"), (1263, 1400, "AN"), (1401, END, "SH")]
F_SHOT1, F_SHOT2, F_HIT = 20, 44, 228
BEATS = [(1, "He fired straight at the Pope in the middle of a packed square"), (233, "Two bullets hit him"),
         (327, "one in the stomach"), (369, "and one in the hand"), (439, "He collapsed, badly hurt"),
         (554, "but emergency surgery saved him"), (696, "And years later, the Pope forgave the man who shot him"),
         (877, "and even visited him face to face in his prison cell"), (1058, "Then he had one of the bullets set into the crown of a statue"),
         (1265, "believing God had guided it away from his vital organs")]
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
AX, TX, CX, HX = Vector((100, 0, 0)), Vector((200, 0, 0)), Vector((300, 0, 0)), Vector((400, 0, 0))
POPE, SHOOT, AIDEA, AIDEB, SURG = O["Pope"], O["Shooter"], O["AideA"], O["AideB"], O["Surgeon"]
EXTRAS = [O["Ex%d" % i] for i in range(6)]
BUL, TRAIL, GUNP, FL, FLL = O["Bullet"], O["BulletTrail"], O["Pistol"], O["MuzzleFlash"], O["FlashLight"]
def rz(yaw): return Matrix.Rotation(math.radians(yaw), 3, 'Z')
def bvh_eval(obj):
    upd(); dg = bpy.context.evaluated_depsgraph_get(); e = obj.evaluated_get(dg); me = e.to_mesh(); Mw_ = obj.matrix_world
    b = BVHTree.FromPolygons([Mw_ @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return b
def yaw_to(src, dst):
    d = (Vector(dst) - Vector(src)).to_2d().normalized()      # rest faces -Y: R(yaw)(0,-1) = (sin, -cos)
    return math.degrees(math.atan2(d.x, -d.y))

# ================================================================== rigs (Actor from RooseveltSpeech v012, director-approved)
class Actor:
    def __init__(self, rig):
        self.rig = rig; self.CT = make_human_ctrl(rig); add_hand_limits(rig)
        for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
        for s in "LR":
            lo = rig.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
        self.H = Human(self.CT); self.hs = None
    def key_pole(self, s, f, target, kind="elbow"):
        n = ("Pole_elbow." if kind == "elbow" else "Pole_knee.") + s; pb = self.CT.PB[n]
        pb.location = self.CT.rest(n).to_3x3().inverted() @ (Vector(target) - self.CT.BN[n].head_local)
        pb.keyframe_insert("location", frame=f, group=n)
    def key_spine(self, f, flex=0.0, twist=0.0, side=0.0):
        for n, w in Human.SPINE_W.items():
            self.CT.key_rot(n, f, [("X", flex * w), ("Y", side * w), ("Z", twist * w)])
    def head_signs(self):
        if self.hs: return self.hs
        rig = self.rig; pb = rig.pose.bones["head"]; q0 = pb.rotation_quaternion.copy(); upd()
        e0 = Wh(rig, "eye.L"); out = {}
        for ax, i in (("X", 0), ("Z", 2)):
            pb.rotation_quaternion = Quaternion(Vector([1 if k == i else 0 for k in range(3)]), math.radians(10)); upd()
            out[ax] = rig.matrix_world.inverted() @ Wh(rig, "eye.L") - rig.matrix_world.inverted() @ e0; pb.rotation_quaternion = q0; upd()
        self.hs = (1 if out["X"].z < 0 else -1, 1 if out["Z"].x > 0 else -1)
        return self.hs
    def key_head(self, f, yaw, pitch, roll=0.0):
        """yaw +: toward his own left; pitch +: look down"""
        sx, sz = self.head_signs()
        for n, w in (("neck01", 0.25), ("neck02", 0.25), ("neck03", 0.2), ("head", 0.3)):
            self.CT.key_rot(n, f, [("X", sx * pitch * w), ("Y", roll * w), ("Z", sz * yaw * w)])
    def stand(self, f, base, yaw, flex=2.0, side=0.0, dz=0.0, feet=None, fz=None):
        base = Vector(base); R = rz(yaw)
        self.H.key_root(f, base + Vector((0, 0, self.H.root_head.z - 0.012 + dz)), yaw=yaw, flex=flex, side=side)
        for s, sg in (("L", 1), ("R", -1)):
            a = self.CT.BN["foot." + s].head_local
            off = (feet or {}).get(s, Vector((0, 0, 0)))
            tgt = base + R @ Vector((sg * 0.12 + off.x, off.y, 0)) + Vector((0, 0, a.z + off.z))
            if fz: tgt.z = fz[s] + a.z + off.z
            M = Matrix.Translation(tgt) @ R.to_4x4() @ Matrix.Translation(-a) @ self.CT.rest("IK_foot." + s)
            self.CT.key_world("IK_foot." + s, f, M)
            self.key_pole(s, f, tgt + R @ Vector((sg * 0.05, -0.8, 0.45)), kind="knee")
    def shoulder(self, s, f):
        fs(f); return Wh(self.rig, "upperarm01." + s)
    def hand(self, s, f, local_off, d_loc, n_loc, pole_loc, yaw, pose=None, amount=1.0, ref=None):
        R = rz(yaw); sh = self.shoulder(s, ref or f)
        W = sh + R @ Vector(local_off)
        self.H.key_hand(s, f, W, R @ Vector(d_loc), R @ Vector(n_loc), pole=sh + R @ Vector(pole_loc))
        if pose: apply_pose(self.rig, s, pose, f, amount=amount)
        return W
    def hang(self, s, f, yaw, fwd=0.11, drop=0.45, out=0.05, ref=None):
        sx = 1 if s == "L" else -1
        return self.hand(s, f, (sx * (0.075 + out), -fwd, -drop), (sx * 0.08, -0.25, -1.0), (-sx, 0.0, 0.0),
                         (sx * 0.25, 0.45, -0.25), yaw, pose="relaxed", ref=ref)

def copy_actor(src, name):
    r = src.copy(); r.name = name; bpy.data.collections["CHARS"].objects.link(r)
    if r.animation_data: r.animation_data_clear()
    for c in src.children:
        if c.type != 'MESH': continue
        c2 = c.copy(); c2.name = name + "." + c.name.split(".", 1)[1]; c2.parent = r
        bpy.data.collections["CHARS"].objects.link(c2)
        for m in c2.modifiers:
            if m.type == 'ARMATURE': m.object = r
    for pb in r.pose.bones:
        for c_ in pb.constraints:
            if getattr(c_, "target", None) == src: c_.target = r
            if getattr(c_, "pole_target", None) == src: c_.pole_target = r
    a = Actor.__new__(Actor); a.rig = r; a.CT = Rig(r); a.H = Human(a.CT); a.hs = None
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    return a

A_P, A_S, A_A, A_B, A_U = Actor(POPE), Actor(SHOOT), Actor(AIDEA), Actor(AIDEB), Actor(SURG)
CROWD = [Actor(e) for e in EXTRAS]
for k in range(6):
    CROWD.append(copy_actor(EXTRAS[k], "Cr%d" % k))

def fix_switches(obj, switches=SW):
    """hold every channel across each set switch: key(S-1) = last value of the old set (CONSTANT, vector handles),
    key(S) = first value of the new set -> no Bezier overshoot from the far-away teleport keys"""
    ad = obj.animation_data
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        for S in switches:
            kps = sorted(fc.keyframe_points, key=lambda k: k.co.x)
            before = [k for k in kps if k.co.x <= S - 1 + 1e-3]; after = [k for k in kps if k.co.x >= S - 1e-3]
            if not before or not after: continue
            vA = before[-1].co.y; vB = after[0].co.y
            if abs(before[-1].co.x - (S - 1)) > 1e-3: fc.keyframe_points.insert(S - 1, vA, options={'FAST'})
            if abs(after[0].co.x - S) > 1e-3: fc.keyframe_points.insert(S, vB, options={'FAST'})
        fc.update()
        for S in switches:
            for k in fc.keyframe_points:
                if abs(k.co.x - (S - 1)) < 1e-3:
                    k.interpolation = 'CONSTANT'; k.handle_left_type = 'VECTOR'; k.handle_right_type = 'VECTOR'
                if abs(k.co.x - S) < 1e-3:
                    k.handle_left_type = 'VECTOR'; k.handle_right_type = 'VECTOR'
        fc.update()

# ================================================================== SQUARE staging
J = O["SQ_Vehicle"]; BJ = bvh_eval(J)
def floor_at(x, y, z0=2.0):
    h = BJ.ray_cast(Vector((x, y, z0)), Vector((0, 0, -1)), 5.0); return h[0].z if h[0] else 0.0
P_SQ = Vector((-0.75, -0.05, 0.0)); P_YAW = 0.0
fzP = {"L": floor_at(P_SQ.x + 0.12, P_SQ.y), "R": floor_at(P_SQ.x - 0.12, P_SQ.y)}
for s in "LR":
    xs = P_SQ.x + (0.12 if s == "L" else -0.12)
    fzP[s] = max(floor_at(xs + dx, P_SQ.y + dy) for dx in (-0.03, 0.0, 0.03) for dy in (-0.12, 0.0, 0.06))
P_SQ.z = max(fzP.values())
log("pope floor", {k: round(v, 3) for k, v in fzP.items()})
A_POS = Vector((-1.22, 0.44, 0.0)); A_POS.z = max(floor_at(A_POS.x + dx, A_POS.y + dy) for dx in (-0.1, 0.0, 0.1) for dy in (-0.1, 0.1))
fzA = {"L": A_POS.z, "R": A_POS.z}
log("aide deck", round(A_POS.z, 3))
# the front grab rail (chrome) the Pope braces on: along X in front of him at hip height, two posts to the floor
exec(open(HERE + "/lib_build.py").read().split("# ------------------------------------------------------------------ characters")[0].split("from bl_ext")[0])
exec("def mat" + open(HERE + "/lib_build.py").read().split("def mat", 1)[1].split("# ------------------------------------------------------------------ characters")[0])
M_CHROME = bpy.data.materials.get("M_Steel")
RAIL_Y, RAIL_Z = P_SQ.y - 0.34, P_SQ.z + 0.96
bpy.ops.mesh.primitive_cylinder_add(radius=0.017, depth=0.78, location=(P_SQ.x, RAIL_Y, RAIL_Z), rotation=(0, math.pi / 2, 0), vertices=24)
RAIL = bpy.context.active_object; RAIL.name = "SQ_Rail"; RAIL.data.materials.append(M_CHROME)
for p in RAIL.data.polygons: p.use_smooth = True
posts = []
for sx in (-0.37, 0.37):
    zb = floor_at(P_SQ.x + sx, RAIL_Y)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.014, depth=RAIL_Z - zb, location=(P_SQ.x + sx, RAIL_Y, (RAIL_Z + zb) / 2), vertices=16)
    po = bpy.context.active_object; po.data.materials.append(M_CHROME); posts.append(po)
    for p in po.data.polygons: p.use_smooth = True
for o_ in [RAIL] + posts:
    for cc in list(o_.users_collection): cc.objects.unlink(o_)
    bpy.data.collections["SQUARE"].objects.link(o_)
G_SQ = Vector((1.55, -3.55, 0.0))
G_YAW = yaw_to(G_SQ, P_SQ)
B_SQ = Vector((1.05, -1.10, 0.0)); B_YAW = 200.0

# per-set positions
P_TH = TX + Vector((0.0, -0.08, 0.0))
P_CE = CX + Vector((0.37, 0.55, 0.0)); P_CE_YAW = -90.0
S_CE = CX + Vector((-0.37, 0.55, 0.0)); S_CE_YAW = 90.0
SB_Y = HX.y + 2.6
P_SH = HX + Vector((0.70, 1.75, 0.0)); P_SH_YAW = -90.0
U_TH = TX + Vector((-0.60, 0.02, 0.0)); U_YAW = 90.0           # surgeon at the +X side of the table, facing -X

# ================================================================== POPE body (all sets)
def pope_body():
    # SQ1: waving, steady; hit at F_HIT: jolt, sag; SQ2: sinking into the aide's hands
    for f, flex, side, dz, tw in ((1, 2.0, 0.0, 0.0, 4.0), (60, 3.0, -1.5, 0.0, -3.0), (120, 2.0, 1.5, 0.0, 5.0), (180, 3.0, -1.0, 0.0, -2.0),
                                  (F_HIT, 2.0, 0.0, 0.0, 0.0), (F_HIT + 4, -7.0, -2.0, -0.01, 6.0), (F_HIT + 14, 14.0, 3.0, -0.05, 2.0),
                                  (300, 20.0, 4.0, -0.04, -2.0), (440, 22.0, 4.0, -0.05, -2.0), (470, 25.0, 5.0, -0.06, -4.0),
                                  (520, 27.0, 6.0, -0.07, -5.0), (556, 28.0, 6.0, -0.07, -5.0)):
        A_P.stand(f, P_SQ, P_YAW, flex=flex * 0.45, side=side, dz=dz, fz=fzP)
        A_P.key_spine(f, flex=flex, twist=tw, side=side * 0.5)
    # TH: lying on the table, face up, head toward +Y
    root_h = A_P.H.root_head
    for f in (557, 600, 640, 697):
        br = 0.004 * math.sin(f / 18.0)
        M = Matrix.Translation(P_TH + Vector((0, -0.06, 0.92 + 0.115 + br))) @ (Matrix.Rotation(math.radians(-90), 4, 'X')) @ \
            Matrix.Translation(-root_h) @ A_P.CT.rest("root")
        A_P.CT.key_world("root", f, M)
        A_P.key_spine(f, flex=0.0)
        for s, sg in (("L", 1), ("R", -1)):
            a = A_P.CT.BN["foot." + s].head_local
            tgt = P_TH + Vector((sg * 0.11, -0.06 - (root_h.z - a.z) + 0.02, 0.92 + 0.10))
            Mf = Matrix.Translation(tgt) @ Matrix.Rotation(math.radians(-90), 4, 'X') @ Matrix.Translation(-a) @ A_P.CT.rest("IK_foot." + s)
            A_P.CT.key_world("IK_foot." + s, f, Mf)
            A_P.key_pole(s, f, tgt + Vector((sg * 0.05, 0.45, 0.8)), kind="knee")
    # CE: standing facing the shooter, leaning in as he forgives
    for f, flex, tw in ((698, 4.0, 0.0), (760, 6.0, -3.0), (779, 9.0, -8.0), (850, 8.0, -6.0), (900, 6.0, 2.0), (960, 7.0, -2.0), (1020, 6.0, 1.0), (1056, 6.0, 0.0)):
        A_P.stand(f, P_CE, P_CE_YAW, flex=flex * 0.4, fz={"L": 0.0, "R": 0.0} if False else None)
        A_P.key_spine(f, flex=flex, twist=tw)
    # SH: standing before the statue, looking up
    for f, flex in ((1057, 2.0), (1150, 1.0), (1262, 1.5), (1401, 1.0), (1440, 0.0), (END, 0.0)):
        A_P.stand(f, P_SH, P_SH_YAW, flex=flex)
        A_P.key_spine(f, flex=flex - 4.0, twist=0.0)
pope_body()
fix_switches(POPE)
# head and face
HEADK = [(1, -10, -4), (60, -18, -6), (120, -6, -5), (180, -14, -6), (F_HIT, -8, -4), (F_HIT + 6, -4, 8), (F_HIT + 20, -6, 12),
         (440, -8, 12), (500, -10, 14), (556, -10, 14),
         (557, 0, 0), (697, 0, 0),
         (698, 0, 6), (760, 0, 4), (800, 3, 8), (877, 0, 3), (960, -3, 5), (1056, 0, 4),
         (1057, -24, -16), (1120, -28, -22), (1180, -26, -24), (1262, -26, -20), (1401, -26, -18), (1440, -28, -20), (1460, -24, -8), (END, -24, -6)]
for f, y, p in HEADK: A_P.key_head(f, y, p)
for f, sm, br, jaw, sq in ((1, 0.55, 0.3, 0.05, 0.1), (F_HIT, 0.5, 0.3, 0.05, 0.1), (F_HIT + 6, 0.0, -0.6, 0.35, 0.5), (300, 0.0, -0.7, 0.25, 0.6),
                           (440, -0.2, -0.8, 0.30, 0.7), (556, -0.2, -0.8, 0.25, 0.7), (557, 0.0, 0.0, 0.0, 0.0), (697, 0.0, 0.0, 0.0, 0.0),
                           (698, 0.15, 0.3, 0.0, 0.0), (720, 0.2, 0.4, 0.18, 0.0), (745, 0.2, 0.4, 0.04, 0.0), (770, 0.25, 0.5, 0.2, 0.0),
                           (800, 0.35, 0.4, 0.05, 0.1), (830, 0.35, 0.4, 0.15, 0.1), (877, 0.4, 0.3, 0.03, 0.1), (920, 0.45, 0.3, 0.16, 0.15),
                           (960, 0.5, 0.3, 0.04, 0.15), (1056, 0.5, 0.3, 0.04, 0.15),
                           (1057, 0.2, 0.4, 0.0, 0.0), (1262, 0.3, 0.4, 0.0, 0.0), (1401, 0.3, 0.4, 0.0, 0.05), (END, 0.5, 0.3, 0.0, 0.1)):
    key_face(POPE, f, smile=sm, brow=br, jaw=jaw, squint=sq)
eyes_closed(POPE, 557, 697, ramp=1)
blinks(POPE, [90, 170, 470, 730, 850, 990, 1110, 1230, 1430])

# ---- POPE hands
# SQ: right hand braced on the front rail (wrap grip), left hand waving -> to the stomach after the hit
fs(1); upd()
def rail_grip(f):
    fs(f); upd(); sh = Wh(POPE, "upperarm01.R")
    C = Vector((sh.x - 0.04, RAIL_Y + 0.025, RAIL_Z + 0.017 - 0.025))      # palm on top of the bar, fingers draped over its front
    place_hand(POPE, "R", f, C, Vector((0, 0, -1)), Vector((0.0, -1.0, -0.35)).normalized(), skin=0.008)
    apply_pose(POPE, "R", "cup_hold", f)
# client fix 2: the right hand no longer touches the rail; it hangs relaxed at his side, every finger from the preset
for f in (1, 120, F_HIT, F_HIT + 14, 300, 440, 500, 556):
    A_P.hang("R", f, P_YAW, fwd=0.08, drop=0.46, out=0.07, ref=f)
WAVE = [(f, (0.30 + (0.07 if k % 2 else 0.0), -0.20, 0.12 + (0.03 if k % 2 else 0.0))) for k, f in enumerate([1, 14, 28, 42, 56, 70, 84, 100, 116, 132, 148, 164, 180, 196, 212])] + [(F_HIT, (0.33, -0.20, 0.13))]
for f, off in WAVE:
    A_P.hand("L", f, off, (0.05, -0.05, 1.0), (0.0, -1.0, 0.0), (0.45, 0.15, -0.20), P_YAW, pose="open_alarm", ref=f)
# after the hit the left hand comes down and presses flat on his stomach (palm 1.2 cm off the bodice surface)
BOD = O["Pope.bodice"]
def stomach_hand(f, side="L", up=0.0, yaw=None):
    yaw = P_YAW if yaw is None else yaw
    fs(f); upd(); bv = bvh_eval(BOD)
    sp = Wh(POPE, "spine03"); fwd = (rz(yaw) @ Vector((0, -1, 0)))
    sx = (0.05 if side == "L" else -0.05)
    o_ = sp + rz(yaw) @ Vector((sx, -0.5, 0.02 + up))
    hit = bv.ray_cast(o_, -fwd, 1.0)
    if hit[0] is None: log("stomach ray miss", f); return
    n = hit[1] if hit[1].dot(fwd) > 0 else -hit[1]
    place_hand(POPE, side, f, hit[0], -n, (rz(yaw) @ Vector((-1 if side == "L" else 1, 0, -0.6 if up < 0.1 else 0.3))).normalized(), skin=0.020)
    apply_pose(POPE, side, "flat_palm", f)
for f in [F_HIT + 10, F_HIT + 20] + list(range(260, 557, 15)) + [556]:
    stomach_hand(f, "L")
# TH: hands resting on the table at his sides (under the drape)
for f in (557, 697):
    fs(f); upd()
    for s, sg in (("L", 1), ("R", -1)):
        hp = Wh(POPE, "pelvis." + s) if ("pelvis." + s) in POPE.pose.bones else Wh(POPE, "root")
        W = P_TH + Vector((sg * 0.29, hp.y - P_TH.y + 0.02, 0.92 + 0.045))
        place_hand(POPE, s, f, W - Vector((0, 0, 0.03)), Vector((0, 0, -1)), Vector((0, -1, 0)), skin=0.03)
        apply_pose(POPE, s, "relaxed", f)
# CE: left hand hangs; right hand rises to the shooter's left shoulder at "forgave" (779) and stays
for f in (698, 760, 1056):
    A_P.hang("L", f, P_CE_YAW, ref=f)
for f in (698, 745):
    A_P.hang("R", f, P_CE_YAW, ref=f)
# (the shoulder contact is keyed after the shooter is posed, below)
# SH: both hands hang relaxed, a slight lift of the right hand to the chest at the end
for f in (1057, 1150, 1262, 1401, END):
    A_P.hang("L", f, P_SH_YAW, ref=f)
for f in (1057, 1150, 1262, 1401, 1418):
    A_P.hang("R", f, P_SH_YAW, ref=f)

# (the right hand to his heart at the end is keyed after the shrine poses: see below)
# ================================================================== SHOOTER
for f, flex, side in ((1, 4.0, 0.0), (F_SHOT1, 5.0, 0.0), (F_SHOT1 + 6, 2.0, 1.0), (F_SHOT2, 5.0, 0.0), (F_SHOT2 + 6, 1.5, 1.5), (120, 3.0, 0.5), (232, 2.0, 0.0),
                       (441, 3.0, 0.0), (556, 3.0, 0.0)):
    A_S.stand(f, G_SQ, G_YAW, flex=flex, side=side)
    A_S.key_spine(f, flex=flex + 2.0, twist=-6.0)
for f, flex, tw in ((698, 10.0, 0.0), (779, 11.0, 2.0), (820, 7.0, 0.0), (877, 4.0, -2.0), (960, 3.0, 2.0), (1056, 3.0, 0.0)):
    A_S.stand(f, S_CE, S_CE_YAW, flex=flex * 0.3)
    A_S.key_spine(f, flex=flex, twist=tw)
fix_switches(SHOOT)
for f, y, p in ((1, 4, 2), (F_SHOT2 + 10, 2, 0), (200, 10, 4), (232, 12, 5), (441, 10, 5), (698, 0, 22), (779, 3, 24), (830, 0, 10), (877, -3, 4), (960, 2, 2), (1056, 0, 4)):
    A_S.key_head(f, y, p)
for f, sm, br, jaw in ((1, -0.2, -0.6, 0.0), (232, -0.2, -0.6, 0.0), (698, -0.3, 0.6, 0.0), (779, -0.2, 0.8, 0.05), (830, 0.0, 0.7, 0.15),
                       (877, 0.1, 0.5, 0.03), (920, 0.15, 0.4, 0.12), (960, 0.2, 0.3, 0.03), (1056, 0.25, 0.3, 0.02)):
    key_face(SHOOT, f, smile=sm, brow=br, jaw=jaw)
blinks(SHOOT, [70, 160, 760, 900, 1010])
# right arm extended at the Pope's chest (elbow ~15 deg), wrist braced, recoil kicks at both shots
fs(1); upd(); AIM = Vector((P_SQ.x + 0.02, P_SQ.y - 0.05, P_SQ.z + 1.20))
def aim_dir(f):
    fs(f); sh = Wh(SHOOT, "upperarm01.R"); return (AIM - sh).normalized(), sh
for f, kick in ((1, 0.0), (F_SHOT1, 0.0), (F_SHOT1 + 3, 0.08), (F_SHOT1 + 10, 0.02), (F_SHOT2, 0.0), (F_SHOT2 + 3, 0.09), (F_SHOT2 + 10, 0.03),
                (90, 0.0), (232, 0.0), (441, -0.12), (556, -0.12)):
    d, sh = aim_dir(1)
    W = sh + d * 0.52 + Vector((0, 0, 0.02 + kick * 0.6))
    if f >= 441: W = sh + d * 0.36 + Vector((0, 0, -0.22))
    dd = (d + Vector((0, 0, kick * 2.5))).normalized()
    sideV = Vector((0, 0, 1)).cross(dd).normalized()
    A_S.H.key_hand("R", f, W, dd, sideV, pole=sh + Vector((0.1, 0.2, -0.45)))
apply_pose(SHOOT, "R", "wrap_grip", 1)
for f in (1, 90, 232, 441, 556):
    A_S.hang("L", f, G_YAW, ref=f)
# CE: hands hang, the right hand relaxes (no gun)
for f in (698, 779, 877, 1056):
    A_S.hang("L", f, S_CE_YAW, ref=f); A_S.hang("R", f, S_CE_YAW, ref=f)
fix_switches(SHOOT)

# ---- the pistol sits in the wrap grip: barrel along the hand, Child Of the wrist (grip solved so no finger is inside it)
me = GUNP.data
vs = [v.co.copy() for v in me.vertices]
zmin = min(v.z for v in vs); zmax = max(v.z for v in vs)
bot = [v for v in vs if v.z < zmin + 0.02]; top = [v for v in vs if v.z > zmax - 0.02]
gy = sum(v.y for v in bot) / len(bot); ty_far = max(v.y for v in top) if gy < 0 else min(v.y for v in top)
flip = 1.0 if gy < (min(v.y for v in vs) + max(v.y for v in vs)) / 2 else -1.0       # barrel toward +Y after the fix
if flip < 0: me.transform(Matrix.Rotation(math.pi, 4, 'Z'))
vs = [v.co.copy() for v in me.vertices]
bot = [v for v in vs if v.z < zmin + 0.025]; gb = sum(bot, Vector()) / len(bot)
mid = [v for v in vs if abs(v.z - (zmin + zmax) * 0.55) < 0.01 and v.y < gb.y + 0.04]
gt = (sum(mid, Vector()) / len(mid)) if mid else gb + Vector((0, 0.02, 0.06))
GAX = (gb - gt).normalized()                                   # grip axis, pointing down
GC = (gb + gt) / 2                                             # grip centre (local)
MUZ_L = Vector((0, max(v.y for v in vs), max(v.z for v in vs) - 0.018))
log("pistol flip", flip, "grip axis", tuple(round(x, 3) for x in GAX), "grip centre", tuple(round(x, 3) for x in GC), "muzzle", tuple(round(x, 3) for x in MUZ_L))
fs(1); upd()
rig = SHOOT; Mw = rig.matrix_world
def P(b, tail=False): return Mw @ (rig.pose.bones[b].tail if tail else rig.pose.bones[b].head)
curl = [((P("finger%d-1.R" % k) + P("finger%d-3.R" % k, True)) / 2) for k in (2, 3, 4, 5)]
C = sum(curl, Vector()) / 4
wr = P("wrist.R"); dvec = (P("finger3-1.R") - wr).normalized()
avec = (P("finger5-1.R") - P("finger2-1.R")).normalized()
nvec = dvec.cross(avec).normalized()
ly = Vector((0, 1, 0)); lg = GAX; ly2 = (ly - lg * ly.dot(lg)).normalized(); lx = ly2.cross(lg).normalized()
yw = (dvec - avec * dvec.dot(avec)).normalized(); xw = yw.cross(avec).normalized()
Ml = Matrix((lx, ly2, lg)).transposed(); Mwld = Matrix((xw, yw, avec)).transposed()
Rw = Mwld @ Ml.inverted()
GUNP.rotation_mode = 'QUATERNION'; best = None
FB = ["finger%d-%d.R" % (k, j) for k in (1, 2, 3, 4, 5) for j in (1, 2, 3)] + ["metacarpal%d.R" % k for k in (1, 2, 3, 4)]
for shift, sd in [(i * 0.003, j * 0.005) for i in range(-10, 11) for j in (-2, -1, 0, 1, 2)]:
    loc = C + nvec * shift + dvec * sd - Rw @ GC
    GUNP.matrix_world = Matrix.Translation(loc) @ Rw.to_4x4(); upd()
    inside = 0; near = 0; inv = GUNP.matrix_world.inverted()
    for b in FB:
        for u in (0.5, 1.0):
            p_ = P(b).lerp(P(b, True), u)
            ok, lc, nr, ix = GUNP.closest_point_on_mesh(inv @ p_)
            w_ = GUNP.matrix_world @ lc; nw = (GUNP.matrix_world.to_3x3() @ nr).normalized()
            dist = (p_ - w_).length * (1 if (p_ - w_).dot(nw) >= 0 else -1)
            if dist < 0.004: inside += 1
            if dist < 0.02: near += 1
    if best is None or (inside, -near) < (best[0], -best[1]): best = (inside, near, shift, sd)
loc = C + nvec * best[2] + dvec * best[3] - Rw @ GC
log("pistol grip: finger points inside", best[0], "near", best[1])
c = GUNP.constraints.new('CHILD_OF'); c.target = SHOOT; c.subtarget = "wrist.R"; fs(1); upd()
c.inverse_matrix = (SHOOT.matrix_world @ SHOOT.pose.bones["wrist.R"].matrix).inverted()
GUNP.matrix_basis = Matrix.Translation(loc) @ Rw.to_4x4(); upd()
FL.parent = GUNP; FL.matrix_parent_inverse = Matrix.Identity(4); FL.location = MUZ_L + Vector((0, 0.005, 0)); FL.rotation_mode = 'XYZ'; FL.rotation_euler = (-math.pi / 2, 0, 0)
FLL.parent = GUNP; FLL.matrix_parent_inverse = Matrix.Identity(4); FLL.location = MUZ_L + Vector((0, 0.08, 0.01))
for f, s_, e in ((1, 0.001, 0), (F_SHOT1 - 1, 0.001, 0), (F_SHOT1, 1.0, 300), (F_SHOT1 + 3, 1.3, 180), (F_SHOT1 + 6, 0.5, 40), (F_SHOT1 + 9, 0.001, 0),
                 (F_SHOT2 - 1, 0.001, 0), (F_SHOT2, 1.0, 300), (F_SHOT2 + 3, 1.4, 180), (F_SHOT2 + 6, 0.5, 40), (F_SHOT2 + 9, 0.001, 0)):
    FL.scale = (s_,) * 3; FL.keyframe_insert("scale", frame=f); FLL.data.energy = e; FLL.data.keyframe_insert("energy", frame=f)
vis(FL, 1, False); vis(FL, F_SHOT1, True); vis(FL, F_SHOT1 + 9, False); vis(FL, F_SHOT2, True); vis(FL, F_SHOT2 + 9, False)
vis(GUNP, 1, True); vis(GUNP, 557, False)

# ================================================================== the shoulder contact in the cell (Pope's right hand -> shooter's left shoulder)
SH_S = O["Shooter.male_casualsuit05"]
def shoulder_point(f):
    fs(f); upd(); bv = bvh_eval(SH_S)
    side = rz(S_CE_YAW) @ Vector((1, 0, 0))          # his left
    p0 = Wh(SHOOT, "upperarm01.L") + side * 0.035 + Vector((0, 0, 0.30))
    return bv.ray_cast(p0, Vector((0, 0, -1)), 0.6)
A_P.hand("R", 770, (-0.16, -0.30, -0.12), (0.0, -1.0, 0.2), (1.0, 0.0, 0.0), (-0.35, 0.15, -0.3), P_CE_YAW, pose="relaxed", ref=770)
for f in (785, 810, 850):
    hit = shoulder_point(f)
    if hit[0] is None: log("shoulder ray miss", f); continue
    fdir = (rz(S_CE_YAW) @ Vector((0.3, 1.0, 0))).normalized()     # fingers over the shoulder toward his back
    place_hand(POPE, "R", f, hit[0], Vector((0, 0, -1)), fdir, skin=0.014)
    apply_pose(POPE, "R", "cup_hold", f)
for f in (885, 960, 1056):
    A_P.hang("R", f, P_CE_YAW, ref=f)
for f in (1440, 1458, END):
    stomach_hand(f, "R", up=0.20, yaw=P_SH_YAW)
fix_switches(POPE)

# ================================================================== AIDES
# A: stands on the rear deck behind the Pope's right side, scanning; after the hit he steps in and holds him
fs(1)
A_YAW0 = -20.0
for f, flex, yaw in ((1, 3.0, A_YAW0), (100, 3.0, A_YAW0 - 15), (F_HIT, 3.0, A_YAW0), (F_HIT + 12, 14.0, -60.0), (300, 20.0, -70.0), (440, 22.0, -70.0),
                     (556, 24.0, -72.0)):
    A_A.stand(f, A_POS, yaw, flex=flex * 0.4, fz=fzA)
    A_A.key_spine(f, flex=flex, twist=0.0)
fix_switches(AIDEA)
for f, y, p in ((1, -10, 2), (60, 15, 0), (130, -18, 2), (F_HIT, 0, 4), (F_HIT + 8, 20, 18), (300, 10, 24), (556, 12, 26)):
    A_A.key_head(f, y, p)
for f, br, jaw in ((1, 0.0, 0.0), (F_HIT, 0.0, 0.0), (F_HIT + 8, 0.8, 0.3), (440, 0.9, 0.2), (556, 0.9, 0.25)):
    key_face(AIDEA, f, brow=br, jaw=jaw)
blinks(AIDEA, [80, 180, 480])
for f in (1, 120, F_HIT):
    A_A.hang("L", f, A_YAW0, ref=f); A_A.hang("R", f, A_YAW0, ref=f)
POPE_SHIRT = O["Pope.bodice"]
def aide_hold(f):
    fs(f); upd(); bv = bvh_eval(POPE_SHIRT)
    shR = Wh(POPE, "upperarm01.R"); back = Wh(POPE, "spine04")
    h1 = bv.ray_cast(shR + Vector((0.02, 0.03, 0.30)), Vector((0, 0, -1)), 0.6)          # top of his right shoulder
    h2 = bv.ray_cast(back + Vector((-0.02, 0.45, 0.06)), Vector((0, -1, 0)), 0.8)        # his upper back
    if h1[0] is not None:
        place_hand(AIDEA, "L", f, h1[0], Vector((0, 0, -1)), Vector((0.2, -1, 0)).normalized(), skin=0.007); apply_pose(AIDEA, "L", "cup_hold", f)
    A_A.hang("R", f, -70.0, fwd=0.10, drop=0.48, out=0.06, ref=f)
    log("aide hold", f, h1[0] is not None, h2[0] is not None)
for f in (F_HIT + 24, 300, 440, 500, 556):
    aide_hold(f)
# B: on the ground at the front-left, scanning; points toward the shooter after the shots, then reaches up toward the Pope
for f, flex, yaw in ((1, 3.0, B_YAW), (F_SHOT2 + 12, 4.0, B_YAW + 10), (120, 5.0, B_YAW + 12), (232, 4.0, B_YAW + 5), (441, 6.0, 300.0), (556, 8.0, 305.0)):
    A_B.stand(f, B_SQ, yaw, flex=flex * 0.4)
    A_B.key_spine(f, flex=flex)
for f, y, p in ((1, 18, 0), (60, -12, 0), (F_SHOT2 + 8, 25, -2), (232, 22, 0), (441, 0, -12), (556, 4, -14)):
    A_B.key_head(f, y, p)
for f, br, jaw in ((1, 0.0, 0.0), (F_SHOT2 + 8, 0.9, 0.35), (120, 0.8, 0.5), (232, 0.8, 0.2), (441, 0.9, 0.4), (556, 0.9, 0.3)):
    key_face(AIDEB, f, brow=br, jaw=jaw)
blinks(AIDEB, [30, 150, 500])
for f in (1, F_SHOT2 + 4):
    A_B.hang("L", f, B_YAW, ref=f); A_B.hang("R", f, B_YAW, ref=f)
for f in (F_SHOT2 + 16, 120, 232):
    A_B.hand("R", f, (-0.10, -0.55, 0.05), (0.0, -1.0, 0.05), (1.0, 0.0, 0.0), (-0.35, 0.1, -0.35), B_YAW + 12, pose="point", ref=f)
    A_B.hang("L", f, B_YAW + 12, ref=f)
for f in (441, 556):
    A_B.hang("R", f, 300.0, ref=f); A_B.hang("L", f, 300.0, ref=f)
fix_switches(AIDEB)

# ================================================================== SURGEON (theatre only; parked in the theatre the whole film)
for f, flex in ((1, 9.0), (557, 9.0), (600, 10.0), (650, 6.0), (697, 8.0), (END, 8.0)):
    A_U.stand(f, U_TH, U_YAW, flex=flex * 0.4)
    A_U.key_spine(f, flex=flex)
for f, y, p in ((1, 0, 4), (557, 0, 4), (610, -4, 6), (635, 25, -6), (660, 28, -8), (697, 10, 18), (END, 10, 18)):
    A_U.key_head(f, y, p)
blinks(A_U.rig, [580, 640, 690])
# hands rest on the drape over his chest/abdomen: placed after the drape is built (below)

# ================================================================== CROWD (square): both sides of the route
NEAR = [(-1.35, -3.55), (0.15, -3.75), (3.35, -3.6), (4.6, -3.85), (-3.0, -3.7), (5.9, -3.6)]
FAR = [(-3.1, 3.55), (-1.6, 3.45), (0.1, 3.7), (1.75, 3.5), (3.3, 3.75), (-4.6, 3.9), (4.9, 3.6), (-6.1, 3.7)]
spots = []
for i, a in enumerate(CROWD):
    near = i in (0, 3, 7, 10)
    xy = NEAR.pop(0) if near else FAR.pop(0)
    spots.append((a, Vector((xy[0], xy[1], 0.0)), near))
for i, (a, base, near) in enumerate(spots):
    rr = random.Random(200 + i)
    yaw = yaw_to(base, P_SQ) + rr.uniform(-12, 12)
    for f, flex, dz in ((1, 2.0, 0.0), (F_SHOT1 + 6, 2.0, 0.0), (F_SHOT1 + 16, -5.0, -0.015), (120, 0.0, 0.0), (F_HIT, 1.0, 0.0), (F_HIT + 10, -6.0, -0.02),
                        (441, 4.0, -0.01), (556, 6.0, -0.01)):
        a.stand(f, base, yaw, flex=flex * 0.4 + rr.uniform(-0.5, 0.5), dz=dz)
        a.key_spine(f, flex=flex, twist=rr.uniform(-5, 5))
    for f in (1, 60, F_SHOT1 + 4):
        a.key_head(f, rr.uniform(-10, 10), rr.uniform(-6, 2))
    a.key_head(F_SHOT1 + 14, -30 if base.x > G_SQ.x else 30, 0)
    for f in (150, F_HIT + 10, 441, 556):
        a.key_head(f, rr.uniform(-12, 12), rr.uniform(-4, 4))
    smile0 = rr.uniform(0.3, 0.7)
    for f, sm, br, jaw in ((1, smile0, 0.3, 0.1), (F_SHOT1 + 6, smile0, 0.3, 0.05), (F_SHOT1 + 14, -0.1, 0.9, 0.45), (150, 0.0, 0.6, 0.2),
                           (F_HIT + 10, -0.2, 1.0, 0.55), (441, -0.2, 1.0, 0.4), (556, -0.2, 0.9, 0.3)):
        key_face(a.rig, f, smile=sm, brow=br, jaw=jaw)
    blinks(a.rig, [rr.randint(30, 200), rr.randint(450, 540)])
    waver = (i % 3 == 1)
    if waver:     # one hand waves (raised beside the head, palm forward), until the shots
        for k, f in enumerate(range(1, F_SHOT1 + 12, 12)):
            off = (-0.22 + 0.05 * (k % 2), -0.14, 0.33)
            a.hand("R", f, off, (-0.05, -0.05, 1.0), (0.0, -1.0, 0.0), (-0.45, 0.15, -0.2), yaw, pose="open_alarm", ref=f)
        for f in (F_SHOT1 + 26, 120, 232, 441, 556):
            a.hang("R", f, yaw, ref=f)
    else:
        for f in (1, 120, 232, 441, 556):
            a.hang("R", f, yaw, ref=f)
    # left hand: relaxed; after the hit some raise both open hands in alarm at chest height (clear of the face)
    alarm = False
    for f in (1, 120, F_HIT):
        a.hang("L", f, yaw, ref=f)
    if alarm:
        for f in (F_HIT + 14, 441, 556):
            a.hand("L", f, (0.20, -0.40, -0.16), (0.1, -0.5, 1.0), (0.0, -1.0, 0.0), (0.4, 0.15, -0.3), yaw, pose="open_alarm", ref=f)
    else:
        for f in (441, 556):
            a.hang("L", f, yaw, ref=f)

# ================================================================== the theatre drape (computed over the lying body) + surgeon hands
fs(600); upd()
TB = [bvh_eval(o) for o in (O["Pope.body"], O["Pope.cassock"], O["Pope.bodice"], O["Pope.sash"], O["TH_TablePad"])]
def top_z(x, y):
    best = None
    for b in TB:
        h = b.ray_cast(Vector((x, y, 2.5)), Vector((0, 0, -1)), 3.0)
        if h[0] is not None and (best is None or h[0].z > best): best = h[0].z
    return best
neck_y = Wh(POPE, "neck01").y
nx, ny = 46, 90
x0, x1 = TX.x - 0.55, TX.x + 0.55; y0, y1 = TX.y - 1.05, neck_y - 0.02
import bmesh
bm = bmesh.new(); grid = {}
H_ = [[0.0] * nx for _ in range(ny)]
for j in range(ny):
    for i in range(nx):
        x = x0 + (x1 - x0) * i / (nx - 1); y = y0 + (y1 - y0) * j / (ny - 1)
        z = top_z(x, y); H_[j][i] = (z if z is not None else 0.92) + 0.045
for it in range(6):     # relax into a draped sheet (it never sinks below the body + 3.5 cm)
    H2 = [row[:] for row in H_]
    for j in range(1, ny - 1):
        for i in range(1, nx - 1):
            avg = (H_[j][i - 1] + H_[j][i + 1] + H_[j - 1][i] + H_[j + 1][i]) / 4
            H2[j][i] = max(H_[j][i] * 0.5 + avg * 0.5, (top_z(x0 + (x1 - x0) * i / (nx - 1), y0 + (y1 - y0) * j / (ny - 1)) or 0.9) + 0.04) if it == 5 else H_[j][i] * 0.5 + avg * 0.5
    H_ = H2
for j in range(ny):
    for i in range(nx):
        x = x0 + (x1 - x0) * i / (nx - 1); y = y0 + (y1 - y0) * j / (ny - 1)
        z = H_[j][i]
        edge = min(i, nx - 1 - i) / 3.0
        if edge < 1.0: z = z - (1.0 - edge) * 0.30          # the sheet falls over the table sides
        grid[(i, j)] = bm.verts.new((x, y, z))
for j in range(ny - 1):
    for i in range(nx - 1):
        bm.faces.new((grid[(i, j)], grid[(i + 1, j)], grid[(i + 1, j + 1)], grid[(i, j + 1)]))
dme = bpy.data.meshes.new("TH_Drape"); bm.to_mesh(dme); bm.free()
DRAPE = bpy.data.objects.new("TH_Drape", dme); bpy.data.collections["THEATRE"].objects.link(DRAPE)
DRAPE.data.materials.append(bpy.data.materials.get("M_Drape") or fabric("M_Drape", (0.05, 0.42, 0.62), scale=600, bump=0.2))
for p in DRAPE.data.polygons: p.use_smooth = True
so = DRAPE.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.004; so.use_rim = True
# the robes are off for surgery (hidden only in the theatre, inside the flashes)
for nm in ("Pope.cassock", "Pope.sash", "Pope.zucchetto", "Pope.bodice", "Pope.shirt"):
    vis(O[nm], 1, True); vis(O[nm], 557, False); vis(O[nm], 698, True)
# surgeon hands: resting flat on the drape over the lower chest / abdomen
BD = bvh_eval(DRAPE)
for f in (1, 557, 610, 650, 697, END):
    for s, dy in (("L", 0.10), ("R", -0.12)):
        x = TX.x - 0.10; y = TX.y + dy
        A_U.hang(s, f, U_YAW, fwd=0.08, drop=0.50, out=0.04, ref=f)
fix_switches(SURG)

# ================================================================== ECG: irregular -> steady (keyed node values, no scene clock)
ecg = bpy.data.materials["M_ECG"].node_tree.nodes
ph = ecg["Phase"].outputs[0]; ir = ecg["Irregular"].outputs[0]
for f, v in ((1, 0.0), (END, (END - 1) / 40.0)):
    ph.default_value = v; ph.keyframe_insert("default_value", frame=f)
for f, v in ((1, 1.0), (590, 1.0), (640, 0.0), (END, 0.0)):
    ir.default_value = v; ir.keyframe_insert("default_value", frame=f)
mat_ad = bpy.data.materials["M_ECG"].node_tree.animation_data
for fc in iter_fcurves(mat_ad.action):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ================================================================== pigeons on the cobbles (peck, then scatter up and away at the shots)
for k in range(9):
    pg = O["SQ_Pigeon%d" % k]; rr = random.Random(50 + k); pg.rotation_mode = 'XYZ'
    base = Vector((rr.uniform(1.4, 4.2), rr.uniform(-2.3, 2.3), 0.0)); yaw0 = rr.uniform(0, 6.28)
    for f in range(1, F_SHOT1 + 4, 6):
        pg.location = base; pg.rotation_euler = (math.radians(12 if (f // 6 + k) % 3 == 0 else 0), 0, yaw0); pg.keyframe_insert("location", frame=f); pg.keyframe_insert("rotation_euler", frame=f)
    up = Vector((rr.uniform(-1, 1), rr.uniform(0.5, 2.0), 0)).normalized()
    for f, u in ((F_SHOT1 + 4 + k, 0.0), (F_SHOT1 + 30 + k, 1.0), (F_SHOT1 + 90 + k, 3.2)):
        pg.location = base + up * 2.2 * u + Vector((0, 0, 1.6 * u)); pg.rotation_euler = (math.radians(-25 if u > 0 else 0), 0, math.atan2(up.y, up.x) - math.pi / 2)
        pg.keyframe_insert("location", frame=f); pg.keyframe_insert("rotation_euler", frame=f)
    vis(pg, 1, True); vis(pg, F_SHOT1 + 95 + k, False)

# ================================================================== the bullet: square flight -> explainer -> crown -> explainer -> crown
fs(F_SHOT2); upd()
MUZ = GUNP.matrix_world @ MUZ_L
fs(F_HIT); upd()
bv = bvh_eval(O["Pope.bodice"])
tgt = Vector((P_SQ.x + 0.03, P_SQ.y, P_SQ.z + 1.10))
hit = bv.ray_cast(MUZ, (tgt - MUZ).normalized(), 10.0)
B_HIT = hit[0].copy() if hit[0] else tgt
BDIR = (B_HIT - MUZ).normalized()
log("muzzle", tuple(round(x, 3) for x in MUZ), "hit", tuple(round(x, 3) for x in B_HIT), "dist", round((B_HIT - MUZ).length, 3))
BL = 0.0147
def qd(d): return Vector((0, 0, 1)).rotation_difference(Vector(d).normalized())
BUL.rotation_mode = 'QUATERNION'; spin = 0.0
def key_bul(f, base_loc, d, sp):
    BUL.location = base_loc; BUL.rotation_quaternion = qd(d) @ Quaternion((0, 0, 1), sp)
    BUL.keyframe_insert("location", frame=f); BUL.keyframe_insert("rotation_quaternion", frame=f)
for f in range(F_SHOT2, F_HIT + 1):
    spin += math.radians(10); u = (f - F_SHOT2) / (F_HIT - F_SHOT2)
    key_bul(f, MUZ.lerp(B_HIT, u) - BDIR * BL, BDIR, spin)
# ---- ANATOMY: measure the skeleton's spine front, build the aorta and the two glowing paths
SK = O["AN_Skeleton"]; skv = [SK.matrix_world @ v.co for v in SK.data.vertices]
lumb = [v for v in skv if abs(v.x - AX.x) < 0.035 and 0.98 < v.z < 1.22]
spine_front = min(v.y for v in lumb) if lumb else AX.y - 0.02
log("spine front y", round(spine_front - AX.y, 3), "n", len(lumb))
lhand = [v for v in skv if v.x > AX.x + 0.2 and 0.70 < v.z < 0.85]
LH = (sum(lhand, Vector()) / len(lhand)) if lhand else AX + Vector((0.3, 0.0, 0.78))
log("left hand centre", tuple(round(x - y, 3) for x, y in zip(LH, AX)))
def tube(name, pts, radius, material, coll="ANATOMY", res=2):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts) - 1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    cu.bevel_depth = radius; cu.bevel_resolution = res; cu.use_fill_caps = True
    o = bpy.data.objects.new(name, cu); bpy.data.collections[coll].objects.link(o); o.data.materials.append(material); return o
yA = spine_front - 0.012
if "M_Aorta" not in bpy.data.materials: mat("M_Aorta", (0.85, 0.02, 0.03), rough=0.25, coat=0.6)
AORTA = tube("AN_Aorta", [AX + Vector((0.012, yA - AX.y, 1.34)), AX + Vector((0.014, yA - AX.y - 0.004, 1.20)), AX + Vector((0.012, yA - AX.y - 0.008, 1.06)),
                          AX + Vector((0.008, yA - AX.y - 0.012, 0.99))], 0.012, bpy.data.materials["M_Aorta"])
for sx in (-1, 1):
    tube("AN_Iliac%d" % sx, [AX + Vector((0.008, yA - AX.y - 0.012, 0.99)), AX + Vector((0.008 + sx * 0.04, yA - AX.y - 0.02, 0.93)), AX + Vector((sx * 0.075, yA - AX.y - 0.03, 0.86))],
         0.008, bpy.data.materials["M_Aorta"])
# aorta glow pulse (keyed emission), shown when the path passes it
am = bpy.data.materials["M_Aorta"]; pa = am.node_tree.nodes["Principled BSDF"]
pa.inputs["Emission Color"].default_value = (1.0, 0.2, 0.1, 1)
for f, v in ((1, 0.0), (1300, 0.0), (1330, 1.2), (1350, 0.3), (1370, 1.2), (1390, 0.3), (END, 0.3)):
    pa.inputs["Emission Strength"].default_value = v; pa.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
M_PATH = bpy.data.materials.new("M_BulletPath"); M_PATH.use_nodes = True
pp = M_PATH.node_tree.nodes["Principled BSDF"]; pp.inputs["Base Color"].default_value = (1, 0.55, 0.1, 1)
pp.inputs["Emission Color"].default_value = (1.0, 0.55, 0.12, 1); pp.inputs["Emission Strength"].default_value = 6.0
# path 1 (stomach): in through the front of the abdomen, between the bowel loops, past the LEFT of the aorta and spine, out at the back
P1 = [AX + Vector((0.09, -0.75, 1.08)), AX + Vector((0.075, -0.16, 1.07)), AX + Vector((0.065, -0.06, 1.06)),
      AX + Vector((0.068, yA - AX.y, 1.05)), AX + Vector((0.085, yA - AX.y + 0.05, 1.04)), AX + Vector((0.11, 0.35, 1.02))]
PATH1 = tube("AN_Path1", P1, 0.0032, M_PATH, res=1)
P2 = [LH + Vector((0.0, -0.55, 0.03)), LH + Vector((0.0, 0.0, 0.0)), LH + Vector((0.0, 0.5, -0.03))]
PATH2 = tube("AN_Path2", P2, 0.0028, M_PATH, res=1)
def path_pt(pts, u):
    # piecewise-linear arc-length sample of the control polygon (close enough to the auto-Bezier for the bullet)
    L = [0.0]
    for a, b in zip(pts, pts[1:]): L.append(L[-1] + (b - a).length)
    t = u * L[-1]
    for k in range(len(pts) - 1):
        if L[k + 1] >= t:
            w = (t - L[k]) / max(1e-6, L[k + 1] - L[k]); return pts[k].lerp(pts[k + 1], w), (pts[k + 1] - pts[k]).normalized()
    return pts[-1], (pts[-1] - pts[-2]).normalized()
def grow(o, keys):
    for f, v in keys:
        o.data.bevel_factor_end = v; o.data.keyframe_insert("bevel_factor_end", frame=f)
# AN1: bullet 1 flies along path 1 (enters the bowel at 327), out at ~365; bullet 2 through the hand at 387
U1 = pchip([(233, 0.0), (300, 0.30), (327, 0.42), (350, 0.66), (366, 1.0)])
for f in range(233, 367):
    spin += math.radians(8); p, d = path_pt(P1, U1(f)); key_bul(f, p - d * BL, d, spin)
grow(PATH1, [(232, 0.0), (233, 0.0)] + [(f, U1(f)) for f in range(240, 367, 6)] + [(367, 1.0)])
U2 = pchip([(368, 0.0), (387, 0.52), (405, 1.0)])
for f in range(368, 406):
    spin += math.radians(8); p, d = path_pt(P2, U2(f)); key_bul(f, p - d * BL, d, spin)
grow(PATH2, [(367, 0.0)] + [(f, U2(f)) for f in range(370, 406, 4)] + [(406, 1.0)])
# SHRINE: the bullet set in the crown's front band, nose up and tilted out (constant from 1057)
CR = O["SH_Crown"]; crv = [CR.matrix_world @ v.co for v in CR.data.vertices]
czmin = min(v.z for v in crv); czmax = max(v.z for v in crv)
ccx = sum(v.x for v in crv) / len(crv); ccy = sum(v.y for v in crv) / len(crv)
band_z = czmin + 0.35 * (czmax - czmin)
bvc = bvh_eval(CR)
hc_ = bvc.ray_cast(Vector((ccx, ccy - 0.5, band_z)), Vector((0, 1, 0)), 1.0)
CR_FRONT = hc_[0] if hc_[0] else Vector((ccx, ccy - 0.08, band_z))
CDIR = Vector((0.0, -0.45, 1.0)).normalized()
CR_BASE = CR_FRONT + Vector((0, 0.004, 0)) - CDIR * 0.004
log("crown front", tuple(round(x, 3) for x in CR_FRONT))
for f in (1057, 1262):
    key_bul(f, CR_BASE, CDIR, 0.0)
# AN2: the bullet retraces path 1 slowly; the path glows in full, the aorta pulses as it slips past
U3 = pchip([(1263, 0.10), (1300, 0.40), (1340, 0.62), (1380, 0.80), (1400, 0.86)])
for f in range(1263, 1401):
    p, d = path_pt(P1, U3(f)); key_bul(f, p - d * BL, d, 0.4 * f)
grow(PATH1, [(1262, 1.0), (1263, 0.10)] + [(f, U3(f)) for f in range(1270, 1401, 10)] + [(1400, U3(1400))])
grow(PATH2, [(1262, 1.0), (1263, 0.0)])
for f in (1401, END):
    key_bul(f, CR_BASE, CDIR, 0.0)
set_interp(BUL, 'LINEAR'); quat_continuity(BUL)
vis(BUL, 1, False); vis(BUL, F_SHOT2 + 1, True); vis(BUL, F_HIT + 2, False); vis(BUL, 233, True); vis(BUL, 406, False); vis(BUL, 1057, True)
fix_switches(BUL)
for o_ in (PATH1, PATH2):
    for fc in iter_fcurves(o_.data.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# short trail behind the bullet in the square flight
TRAIL.rotation_mode = 'QUATERNION'
for f in range(F_SHOT2, F_HIT + 1, 2):
    u = (f - F_SHOT2) / (F_HIT - F_SHOT2); nose = MUZ.lerp(B_HIT, u)
    L_ = min(0.06, (nose - MUZ).length) * (1 - smoothstep((u - 0.8) / 0.2))
    TRAIL.location = nose - BDIR * BL; TRAIL.rotation_quaternion = qd(BDIR); TRAIL.scale = (1, 1, max(0.001, L_))
    for k in ("location", "rotation_quaternion", "scale"): TRAIL.keyframe_insert(k, frame=f)
vis(TRAIL, 1, False); vis(TRAIL, F_SHOT2 + 2, True); vis(TRAIL, F_HIT - 2, False)

DOOR = O["CE_Door"]; DOOR.rotation_mode = 'XYZ'; DOOR.rotation_euler = (0, 0, 0); DOOR.location = CX + Vector((0.0, -1.83, 0.0))
# ================================================================== the ONE camera
cam = O["CAM_Film"]; cam.rotation_mode = 'XYZ'
def face(rig, f): fs(f); upd(); return (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2
def chest(rig, f): fs(f); upd(); return Wh(rig, "spine04")
CAMK = []
def ck(f, loc, tgt, lens): CAMK.append((f, Vector(loc), Vector(tgt), lens))
# SQ1: over the shooter's right shoulder; then chase the bullet to his stomach
fs(1); upd(); gsh = Wh(SHOOT, "upperarm01.R"); fwdG = (P_SQ - G_SQ).normalized(); rightG = fwdG.cross(Vector((0, 0, 1))).normalized()
pf1 = face(POPE, 1); pc1 = chest(POPE, 1)
gface = face(SHOOT, 1)
ck(1, gface - fwdG * 1.30 + rightG * 0.55 + Vector((0, 0, 0.22)), pc1.lerp(pf1, 0.4), 30)
ck(F_SHOT1, gface - fwdG * 1.22 + rightG * 0.52 + Vector((0, 0, 0.20)), pc1.lerp(pf1, 0.4), 31)
ck(F_SHOT2, gface - fwdG * 1.05 + rightG * 0.45 + Vector((0, 0, 0.16)), pc1.lerp(pf1, 0.4), 32)
for f in range(F_SHOT2 + 18, F_HIT - 10, 20):
    u = (f - F_SHOT2) / (F_HIT - F_SHOT2); nose = MUZ.lerp(B_HIT, u)
    lift = 0.55 * math.sin(math.pi * min(1.0, u * 1.25))
    back = 0.20 + 0.55 * math.sin(math.pi * u)
    ck(f, nose - BDIR * back + rightG * (0.10 + 0.25 * math.sin(math.pi * u)) + Vector((0, 0, 0.06 + lift)),
       nose.lerp(pc1.lerp(pf1, 0.5), 0.35 + 0.3 * u), 34)
fh = face(POPE, F_HIT)
ck(F_HIT - 4, B_HIT - BDIR * 0.85 + rightG * 0.42 + Vector((0, 0, 0.42)), B_HIT.lerp(fh, 0.72), 32)
ck(232, B_HIT - BDIR * 0.72 + rightG * 0.38 + Vector((0, 0, 0.40)), B_HIT.lerp(fh, 0.68), 32)
# AN1: chase bullet 1 in, then down to the hand
for f in range(233, 368, 15):
    p, d = path_pt(P1, U1(f))
    ck(f, p + Vector((0.20 + 0.10 * (f - 233) / 135, -0.34 + 0.12 * (f - 233) / 135, 0.10)), p.lerp(AX + Vector((0.03, -0.03, 1.08)), 0.5), 40)
ck(385, LH + Vector((0.18, -0.42, 0.08)), LH + Vector((0, 0, 0.02)), 42)
ck(420, LH + Vector((0.26, -0.55, 0.18)), LH.lerp(AX + Vector((0.05, 0, 1.0)), 0.4), 38)
ck(440, LH + Vector((0.30, -0.62, 0.26)), LH.lerp(AX + Vector((0.05, 0, 1.05)), 0.5), 36)
# SQ2: close on his face and the aide behind; a slow arc; then a tilt up to the sun-bright sky
pf = face(POPE, 441); pfe = face(POPE, 540)
ck(441, pf + Vector((0.50, -1.15, -0.12)), pf + Vector((-0.18, 0, 0.10)), 32)
ck(480, pf + Vector((0.35, -1.10, -0.14)), pf + Vector((-0.20, 0, 0.10)), 32)
ck(520, pfe + Vector((0.15, -1.05, -0.12)), pfe + Vector((-0.20, 0, 0.12)), 32)
ck(547, pfe + Vector((0.05, -1.05, -0.10)), pfe + Vector((-0.18, 0, 0.15)), 32)
ck(556, pfe + Vector((0.0, -1.10, -0.20)), pfe + Vector((-0.10, 1.0, 3.2)), 30)
# TH: down from the lamp to his face, the surgeon, then the steady trace
fpT = face(POPE, 600); LC = TX + Vector((0.35, -0.25, 2.05)); MONP = TX + Vector((-0.62, 0.85, 1.45))
ck(557, LC + Vector((-0.25, -0.45, -0.55)), LC + Vector((0, 0, -0.05)), 30)
fsT = face(SURG, 620)
ck(575, TX + Vector((1.15, -0.35, 1.72)), fpT.lerp(fsT, 0.45), 22)
ck(620, TX + Vector((1.20, 0.0, 1.62)), fpT.lerp(fsT, 0.45), 22)
ck(665, TX + Vector((0.95, 0.30, 1.50)), fpT.lerp(MONP, 0.45), 26)
ck(690, TX + Vector((0.90, 0.34, 1.50)), fpT.lerp(MONP, 0.45), 26)
ck(697, LC + Vector((-0.10, -0.40, -0.45)), LC + Vector((0, 0, -0.04)), 30)
# CE: from the bright window down to the two men; the forgiving hand; orbit to the face-to-face profile two-shot; up to the window
fpC = face(POPE, 779); fsC = face(SHOOT, 779); mid = (fpC + fsC) / 2
WIN = CX + Vector((0, 1.95, 2.15))
ck(698, WIN + Vector((0.05, -0.30, -0.05)), WIN + Vector((0, 0.3, 0)), 30)
ck(725, mid + Vector((-0.30, -1.30, 0.30)), mid + Vector((0.05, 0, -0.15)), 30)
ck(779, mid + Vector((-0.50, -1.15, 0.10)), mid + Vector((0.08, 0, -0.16)), 32)
fpC2 = face(POPE, 900); fsC2 = face(SHOOT, 960); mid2 = (fpC2 + fsC2) / 2
ck(840, fsC2 + Vector((-0.55, -0.55, 0.06)), fpC2 + Vector((0, 0, -0.05)), 34)
ck(880, fsC2 + Vector((-0.40, -0.75, 0.04)), fpC2.lerp(fsC2, 0.25) + Vector((0, 0, -0.05)), 33)
ck(915, mid2 + Vector((0.0, -1.15, 0.02)), mid2 + Vector((0, 0, -0.06)), 30)
ck(950, fpC2 + Vector((0.42, -0.70, 0.04)), fsC2.lerp(fpC2, 0.25) + Vector((0, 0, -0.05)), 33)
ck(990, mid2 + Vector((0.18, -1.05, 0.02)), mid2 + Vector((0, 0, -0.05)), 31)
ck(1020, mid2 + Vector((-0.30, -1.00, 0.06)), mid2 + Vector((0, 0, -0.05)), 31)
ck(1044, mid2 + Vector((-0.45, -0.90, 0.25)), mid2.lerp(WIN, 0.25), 31)
ck(1056, WIN + Vector((0.0, -0.38, -0.12)), WIN + Vector((0, 0.3, 0.02)), 30)
# SH1: from the bright round window across to him and the statue; crane to the crown; macro on the bullet; pull back; push into its glint
fpS = face(POPE, 1100); RW = HX + Vector((-2.98, 0.6, 3.2)); MH = Vector((CR_FRONT.x, CR_FRONT.y, CR_FRONT.z))
CAMS = HX + Vector((0.10, 0.55, 1.45)); LOOKS = fpS.lerp(MH, 0.24) + Vector((0, 0, -0.12))
ck(1057, CAMS + Vector((-0.20, -0.20, 0.10)), LOOKS, 22)
ck(1100, CAMS + Vector((0.0, 0.05, 0.02)), LOOKS, 23)
ck(1125, CAMS + Vector((0.05, 0.20, 0.15)), LOOKS.lerp(MH, 0.15), 24)
ck(1155, MH + Vector((0.30, -0.50, -0.02)), MH, 34)
ck(1182, CR_FRONT + CDIR * 0.01 + Vector((-0.015, -0.068, 0.012)), CR_FRONT + CDIR * 0.008, 50)
ck(1205, CR_FRONT + Vector((-0.04, -0.16, 0.02)), CR_FRONT + Vector((0, 0, 0.005)), 50)
ck(1230, CR_FRONT + Vector((-0.10, -0.42, -0.06)), CR_FRONT + Vector((0, 0.02, -0.06)), 45)
ck(1262, CR_FRONT + CDIR * 0.008 + Vector((0, -0.05, 0.01)), CR_FRONT + CDIR * 0.008, 50)
# AN2: side-front of the lumbar region: the path curving round the aorta and spine
for f in range(1263, 1401, 20):
    p, d = path_pt(P1, U3(f)); a_ = (f - 1263) / 137
    ck(f, p + Vector((0.32 - 0.10 * a_, -0.30 - 0.06 * a_, 0.06 + 0.04 * a_)), p.lerp(AX + Vector((0.02, yA - AX.y, 1.05)), 0.5), 40)
ck(1400, P1[3] + Vector((0.24, -0.38, 0.12)), P1[3].lerp(AX + Vector((0.02, yA - AX.y, 1.05)), 0.5), 40)
# SH2: his face lifted to the crowned statue, a slow push
fpE = face(POPE, 1440); STH = Vector((CR_FRONT.x, CR_FRONT.y, CR_FRONT.z - 0.25))
ck(1401, CAMS + Vector((-0.12, -0.12, -0.05)), fpE.lerp(STH, 0.24) + Vector((0, 0, -0.14)), 22)
ck(1440, CAMS + Vector((0.0, 0.0, -0.04)), fpE.lerp(STH, 0.24) + Vector((0, 0, -0.14)), 23)
ck(END, CAMS + Vector((0.08, 0.10, -0.03)), fpE.lerp(STH, 0.24) + Vector((0, 0, -0.14)), 24)
CAMK.sort(key=lambda k: k[0])
def seg_interp(f):
    for a_, b_, _ in SETS:
        if a_ <= f <= b_:
            kk = [k for k in CAMK if a_ <= k[0] <= b_]
            loc = Vector([pchip([(k[0], k[1][i]) for k in kk])(f) for i in range(3)])
            tg = Vector([pchip([(k[0], k[2][i]) for k in kk])(f) for i in range(3)])
            return loc, tg, pchip([(k[0], k[3]) for k in kk])(f)
prev = None
for f in range(1, END + 1):
    loc, tg, lens = seg_interp(f)
    e = (tg - loc).to_track_quat('-Z', 'Y').to_euler('XYZ', prev) if prev else (tg - loc).to_track_quat('-Z', 'Y').to_euler()
    prev = e
    cam.location = loc; cam.rotation_euler = e; cam.data.lens = lens
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cam.data.keyframe_insert("lens", frame=f)
set_interp(cam, 'LINEAR'); set_interp(cam.data, 'LINEAR')

# ================================================================== the set-switch flashes (warm white card in front of the lens)
bpy.ops.mesh.primitive_plane_add(size=0.2, location=(0, 0, 0))
card = bpy.context.active_object; card.name = "FlashCard"; card.parent = cam; card.location = (0, 0, -0.0045)
fm = bpy.data.materials.new("M_FlashCard"); fm.use_nodes = True; nt = fm.node_tree
for n in list(nt.nodes):
    if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.93, 0.80, 1); em.inputs["Strength"].default_value = 3.0
mx = nt.nodes.new("ShaderNodeMixShader"); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"]); card.data.materials.append(fm)
card.visible_shadow = False; card.visible_diffuse = False; card.visible_glossy = False; card.visible_transmission = False
fac_ = mx.inputs[0]
FK = [(1, 0.0)]
for S in SW:
    FK += [(S - 6, 0.0), (S - 2, 0.85), (S - 1, 1.0), (S, 1.0), (S + 2, 0.85), (S + 7, 0.0)]
FK.append((END, 0.0))
for f, v in FK:
    fac_.default_value = v; fac_.keyframe_insert("default_value", frame=f)
for fc in iter_fcurves(fm.node_tree.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
for cc in list(card.users_collection): cc.objects.unlink(card)
bpy.data.collections["CHARS"].objects.link(card)

# ================================================================== VO + scene
sc = bpy.context.scene
if not sc.sequence_editor: sc.sequence_editor_create()
se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
strips.new_sound("VO", VO, 1, 1)
sc.frame_start, sc.frame_end = 1, END
for r in [POPE, SHOOT, AIDEA, AIDEB, SURG] + [a.rig for a in CROWD]:
    quat_continuity(r)
json.dump([{"beat": i + 1, "frame": f, "first_words": w} for i, (f, w) in enumerate(BEATS)], open(os.path.join(HERE, "..", "beats.json"), "w"), indent=1)
os.makedirs(os.path.join(HERE, "..", "review"), exist_ok=True)
open(os.path.join(HERE, "..", "review", "animate_log.txt"), "w").write("\n".join(LOG))
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("ANIM_DONE", OUT)
