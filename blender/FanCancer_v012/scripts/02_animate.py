"""FanCancer v012 stage B: all acting, the held props, the ONE camera (no cuts), the set switches and the VO.
blender -b a.blend --python 02_animate.py -- <vo.mp3> <out.blend>
Built to the client's VO (FanCancer v011 recording) from the start: frame = 1 + round(seconds * 60), frames 1-2120.
Set switches happen inside the move, on a frame the mole or a phone screen fills:
  291  his neck mole fills the frame -> the same mole on the skin cross-section (MACRO)
  497  the macro mole fills the frame -> his neck mole again (RINK)
  1141 his neck mole (he has walked off) fills the frame -> the same mole in the CLINIC
  1726 his phone screen (his post) fills the frame -> her phone screen with the same post (HOME)
  1841 her phone screen (a video call from the rink) fills the frame -> the rink itself (RINK, the presentation)"""
import bpy, sys, math, random, os
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__)); PKG = os.path.dirname(HERE)
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
VO, OUT = args[0], args[1]
random.seed(30)
END = 2120
SW1, SW2, SW3, SW4, SW5 = 291, 497, 1141, 1726, 1841
MX, CX, HX = Vector((60, 0, 0)), Vector((0, 60, 0)), Vector((-60, 0, 0))
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
def V(*v): return Vector(v)
def fr(t): return 1 + round(t * 60)

# ------------------------------------------------------------------ walkable surfaces
def ground_z(x, y):
    if abs(x) < 30 and abs(y) < 40:
        if y < -1.80: return 0.0
        if y < 0.0: return 0.15
        i = max(0, min(7, int((y - 0.08) // 0.90))); return 0.55 + 0.40 * i
    return 0.0

# ================================================================== characters
class Char:
    def __init__(self, name):
        self.n = name; self.o = O[name]; self.ct = make_human_ctrl(self.o); add_hand_limits(self.o)
        for pb in self.o.pose.bones: pb.rotation_mode = 'QUATERNION'
        for s in "LR":
            lo = self.o.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
        self.h = Human(self.ct)
        self.meshes = [c for c in self.o.children if c.type == 'MESH']
        self.body = [c for c in self.meshes if c.name.endswith(".body")][0]
        self.cloth = [c for c in self.meshes if c.name.endswith(".clothes")][0]
        self.BN = self.ct.BN; self._hs = None
        self.state = {}       # frame -> (pos(Vector floor point), yaw)
    def rest(self, b): return self.BN[b].head_local.copy()
    def R(self, yaw): return Matrix.Rotation(math.radians(yaw), 3, 'Z')
    # -------- body
    def stand(self, f, x, y, yaw=0.0, flex=2.0, side=0.0, dz=0.0, feet=0.11, z=None):
        gz = ground_z(x, y) if z is None else z
        self.state[f] = (V(x, y, gz), yaw)
        self.h.key_root(f, V(x, y, gz + self.h.root_head.z - 0.012 + dz), yaw=yaw, flex=flex, side=side)
        for s, sg in (("L", 1), ("R", -1)):
            o = self.R(yaw) @ V(sg * feet, 0.0, 0.0)
            self.h.key_foot(s, f, V(x + o.x, y + o.y), yaw)
    def spine(self, f, flex=0.0, twist=0.0, side=0.0):
        for n, w in Human.SPINE_W.items():
            self.ct.key_rot(n, f, [("X", flex * w), ("Y", side * w), ("Z", twist * w)])
    def head_signs(self):
        if self._hs: return self._hs
        pb = self.o.pose.bones["head"]; q0 = pb.rotation_quaternion.copy(); upd()
        e0 = Wh(self.o, "eye.L"); out = {}
        for ax, i in (("X", 0), ("Z", 2)):
            pb.rotation_quaternion = Quaternion(Vector([1 if k == i else 0 for k in range(3)]), math.radians(10)); upd()
            out[ax] = Wh(self.o, "eye.L") - e0; pb.rotation_quaternion = q0; upd()
        self._hs = (1 if out["X"].z < 0 else -1, 1 if out["Z"].x > 0 else -1); return self._hs
    def head(self, f, yaw, pitch, roll=0.0):
        """yaw +: toward own left; pitch +: look down (relative to the torso)"""
        sx, sz = self.head_signs()
        for n, w in (("neck01", 0.25), ("neck02", 0.25), ("neck03", 0.2), ("head", 0.3)):
            self.ct.key_rot(n, f, [("X", sx * pitch * w), ("Y", roll * w), ("Z", sz * yaw * w)])
    def face(self, f, **k): key_face(self.o, f, **k)
    # -------- hands
    def hand(self, s, f, W, d, n, pole=None): self.h.key_hand(s, f, W, d, n, pole=pole)
    def shoulder(self, s, f):
        fs(f); return Wh(self.o, "upperarm01." + s)
    def hang(self, s, f, fwd=0.04, drop=None, out=0.045, swing=0.0, pose="relaxed"):
        """hand hanging relaxed by the side, `out` outside the hip surface (ray-cast on the evaluated body/clothes)"""
        sx = 1 if s == "L" else -1
        pos, yaw = self.pose_at(f); Rm = self.R(yaw)
        sh = self.shoulder(s, f)
        drop = drop if drop is not None else 0.49 * (self.BN["upperarm01." + s].head_local.z / 1.44)
        z = sh.z - drop
        c = pos + V(0, 0, z - pos.z)
        lat = Rm @ V(sx, 0, 0); fwdv = Rm @ V(0, -1, 0)
        start = c + lat * 0.8 + fwdv * (fwd + swing)
        hit = ray_surface([self.cloth, self.body], start, -lat)
        surf = (hit[0] - c).dot(lat) if hit else 0.21
        W = c + lat * (surf + out) + fwdv * (fwd + swing)
        d = (lat * 0.08 + fwdv * (-0.25 + swing) + V(0, 0, -1)).normalized()
        self.hand(s, f, W, d, -lat, pole=sh + lat * 0.25 + Rm @ V(0, 0.45, -0.25))
        apply_pose(self.o, s, pose, f)
    def pose_at(self, f):
        ks = sorted(self.state)
        best = max([k for k in ks if k <= f], default=ks[0])
        return self.state[best]
    def look_at(self, f, target, base_pitch=0.0, roll=0.0, body_yaw=None):
        pos, yaw = self.pose_at(f)
        yaw = body_yaw if body_yaw is not None else yaw
        eye = pos + self.R(yaw) @ (self.rest("eye.L") + self.rest("eye.R")) / 2
        d = self.R(-yaw) @ (Vector(target) - eye)
        hy = math.degrees(math.atan2(d.x, -d.y)); hp = math.degrees(math.atan2(-d.z, math.hypot(d.x, d.y)))
        self.head(f, max(-70, min(70, hy)), max(-35, min(45, hp - base_pitch)), roll)
    def vis(self, ranges):
        for m in self.meshes + [c for c in O if c.parent and c.parent.name == self.n and c not in self.meshes]:
            vis_ranges(m, ranges)

def bvh_eval(obj):
    upd(); dg = bpy.context.evaluated_depsgraph_get(); e = obj.evaluated_get(dg); me = e.to_mesh(); Mw = obj.matrix_world
    b = BVHTree.FromPolygons([Mw @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return b
def ray_surface(objs, origin, direction):
    best = None
    for o in objs:
        h = bvh_eval(o).ray_cast(Vector(origin), Vector(direction).normalized(), 5.0)
        if h[0] is not None and (best is None or h[3] < best[3]): best = h
    return best

VISR = {}
def vis_ranges(o, ranges):
    """visible only in the given [a, b] frame ranges; recorded here (the last call wins), keyed once at the end"""
    VISR[o.name] = list(ranges)
def vis_apply(o, ranges):
    vis(o, 1, any(a <= 1 <= b for a, b in ranges))
    for a, b in ranges:
        if a > 1: vis(o, a, True)
        if b < END: vis(o, b + 1, False)

C = {n: Char(n) for n in ("Woman", "Man", "Doctor", "PlayerBlue", "PlayerRed", "SpecA", "SpecB", "SpecC")}
WO, MA, DO, PB_, PR_ = C["Woman"], C["Man"], C["Doctor"], C["PlayerBlue"], C["PlayerRed"]
log("woman eye z", round(WO.rest("eye.L").z, 3), "man eye z", round(MA.rest("eye.L").z, 3))

# ================================================================== positions
W_RINK = V(0.0, 0.50)                 # her spot in the stands (tier-0 floor z=0.55), facing the glass (-Y)
M_RINK = V(0.0, -0.64)                # his spot in the team box (floor z=0.15), facing the ice (-Y)
GLASS_IN = 0.046                      # stands-side face of the glass
END_POS = {"PlayerBlue": (-1.42, -0.50, 8.0), "Woman": (-0.55, -0.50, 0.0), "Man": (0.30, -0.50, -10.0), "PlayerRed": (1.10, -0.50, -12.0)}

# ================================================================== the man
# rink: watching the game (head follows play), turns round to the glass, reads, turns to the tunnel side and walks off
def m_stand(f, yaw=0.0, x=0.0, y=-0.64, flex=1.5, dz=0.0): MA.stand(f, x, y, yaw=yaw, flex=flex, dz=dz)
for f in (1, 120, 290, 497, 700, 938):
    m_stand(f, flex=1.5 + 0.6 * math.sin(f / 50))
# turn in place to face the glass (yaw 0 -> 180) with two steps
def step_turn(ch, f0, f1, x, y, y0, y1, first="L"):
    order = (first, "R" if first == "L" else "L"); fm = (f0 + f1) // 2
    pos = V(x, y)
    for f, yw in ((f0, y0), (f1, y1)):
        ch.state[f] = (V(x, y, ground_z(x, y)), yw)
        ch.h.key_root(f, V(x, y, ground_z(x, y) + ch.h.root_head.z - 0.012), yaw=yw, flex=1.5)
    ch.state[fm] = (V(x, y, ground_z(x, y)), (y0 + y1) / 2)
    ch.h.key_root(fm, V(x, y, ground_z(x, y) + ch.h.root_head.z - 0.032), yaw=(y0 + y1) / 2, flex=3.0)
    for s in "LR": ch.h.key_foot(s, f0, ch.h.foot_xy(s, pos, y0), y0)
    s1, s2 = order
    mid1 = (y0 + (y1 - y0) * 0.6)
    ch.h.key_foot(s1, f0 + (f1 - f0) * 0.10, ch.h.foot_xy(s1, pos, y0), y0)
    ch.h.key_foot(s1, f0 + (f1 - f0) * 0.30, ch.h.foot_xy(s1, pos, (y0 + mid1) / 2), (y0 + mid1) / 2, lift=0.06, pitch=10)
    ch.h.key_foot(s1, f0 + (f1 - f0) * 0.50, ch.h.foot_xy(s1, pos, y1), y1)
    ch.h.key_foot(s2, f0 + (f1 - f0) * 0.45, ch.h.foot_xy(s2, pos, y0), y0)
    ch.h.key_foot(s2, f0 + (f1 - f0) * 0.70, ch.h.foot_xy(s2, pos, (y0 + y1) / 2), (y0 + y1) / 2, lift=0.06, pitch=10)
    ch.h.key_foot(s2, f1, ch.h.foot_xy(s2, pos, y1), y1)
step_turn(MA, 940, 972, 0.0, -0.64, 0.0, 180.0, first="L")
for f in (990, 1028):
    MA.stand(f, 0.0, -0.64, yaw=180.0, flex=5.0 if f == 990 else 4.0)
step_turn(MA, 1031, 1052, 0.0, -0.64, 180.0, 90.0, first="R")
# walk along the team box toward +X (the tunnel), stop at x=2.05
WALK0, WALK1, WX1 = 1053, 1110, 1.90
def mpath(f):
    u = smoothstep((f - WALK0) / (WALK1 - WALK0)); return V(WX1 * u, -0.64, 0.15)
MA.h.walk(mpath, lambda f: 90.0, WALK0, WALK1, stride=0.62, lift=0.07, bob=0.018, crouch=0.025, lean=4.0)
for f in range(WALK0, WALK1 + 1, 2): MA.state[f] = (mpath(f), 90.0)
for f in (1112, 1126, 1140):
    MA.stand(f, WX1, -0.64, yaw=90.0, flex=2.0)
# the clinic: sitting on the exam table edge (table top z=0.80+paper), facing -Y; feet on the step
SEAT_Z = 0.806
def m_sit(f, flex=0.0, dz=0.0):
    x, y = CX.x, CX.y + 0.02
    MA.state[f] = (V(x, y, SEAT_Z), 0.0)
    MA.h.key_root(f, V(x, y, SEAT_Z + 0.155 + dz), yaw=0.0, flex=-2.0)
    for s, sg in (("L", 1), ("R", -1)):
        MA.h.key_foot(s, f, V(x + sg * 0.12, CX.y - 0.50), 0.0, lift=0.0 + 0.20 - 0.0)   # on the step (top z=0.20)
        pb = MA.ct.PB["Pole_knee." + s]; n = "Pole_knee." + s
        pole = V(x + sg * 0.14, CX.y - 1.2, SEAT_Z + 0.1)
        pb.location = MA.ct.rest(n).to_3x3().inverted() @ (pole - MA.ct.BN[n].head_local); pb.keyframe_insert("location", frame=f, group=n)
    MA.spine(f, flex=flex)
for f, fl in ((SW3, 4.0), (1250, 5.0), (1320, 4.0), (1345, 4.0), (1420, 5.0), (1470, 3.0), (1500, 1.0), (1530, 6.0), (1600, 8.0), (1680, 7.0), (SW4 - 1, 7.0)):
    m_sit(f, flex=fl)
# the presentation (rink end)
for f in (SW5, 1900, 1960, 2030, END):
    x, y, yw = END_POS["Man"]; MA.stand(f, x, y, yaw=yw, flex=1.0, dz=0.008 * math.sin(f / 9.0))

# ================================================================== the woman
def w_stand(f, flex=3.0, side=0.0, dz=0.0): WO.stand(f, W_RINK.x, W_RINK.y, yaw=0.0, flex=flex, side=side, dz=dz)
for f, fl in ((1, 3.0), (60, 2.0), (100, 9.0), (170, 12.0), (290, 11.0), (497, 10.0), (560, 6.0), (620, 4.0), (680, 6.0), (740, 8.0),
              (840, 8.0), (870, 12.0), (900, 15.0), (1000, 15.0), (1040, 13.0), (1100, 9.0), (1140, 8.0)):
    w_stand(f, flex=fl)
for f in (SW4, 1760, 1790, 1820, SW5 - 1):
    WO.stand(f, HX.x, HX.y + 0.30, yaw=0.0, flex=3.0 if f < 1790 else -2.0)
for f in (SW5, 1890, 1950, 2010, END):
    x, y, yw = END_POS["Woman"]; WO.stand(f, x, y, yaw=yw, flex=1.0, dz=0.010 * math.sin(f / 8.0) - 0.004)

# ================================================================== players
def glide(ch, f0, f1, x0, x1, y, yaw, push_per=36):
    """skating: a crouched glide; one skate pushes out-back and recovers each half cycle, the other carries the body"""
    for f in range(f0, f1 + 1, 2):
        u = (f - f0) / (f1 - f0); x = x0 + (x1 - x0) * u
        ph = (f - f0) / push_per
        ch.state[f] = (V(x, y, 0.0), yaw)
        sway = 5 * math.sin(math.pi * ph)
        ch.h.key_root(f, V(x, y, ch.h.root_head.z - 0.13), yaw=yaw, flex=24.0, side=sway)
        ch.spine(f, flex=12.0, twist=6 * math.sin(math.pi * ph))
        for s, sg in (("L", 1), ("R", -1)):
            k = (ph + (0 if s == "L" else 1)) % 2.0            # 0..1 pushing, 1..2 carrying
            Rm = ch.R(yaw)
            if k < 1.0:
                e = math.sin(math.pi * k)
                o = Rm @ V(sg * (0.13 + 0.22 * e), 0.30 * e, 0.0); lift = 0.015 * e
            else:
                e = math.sin(math.pi * (k - 1)); o = Rm @ V(sg * 0.10, -0.05 * e, 0.0); lift = 0.05 * e
            ch.h.key_foot(s, f, V(x + o.x, y + o.y), yaw + sg * 12 * (1 if k < 1 else 0), lift=lift)
for ch, f0, f1, x0, x1, y, yw in ((PB_, 1, 100, -4.4, 3.6, -2.45, 90.0),):
    glide(ch, f0, f1, x0, x1, y, yw)
    for s in "LR":
        for f in range(f0, f1 + 1, 12):
            sx = 1 if s == "L" else -1; Rm = ch.R(ch.pose_at(f)[1]); sh = ch.shoulder(s, f)
            sw = 0.06 * math.sin(f / 12.0 + (0 if s == "L" else math.pi))
            ch.hand(s, f, sh + Rm @ V(sx * 0.24, -0.30 - sw, -0.36), (Rm @ V(sx * 0.2, -0.6, -1)).normalized(), Rm @ V(-sx, 0, 0),
                    pole=sh + Rm @ V(sx * 0.45, 0.25, -0.2))
            apply_pose(ch.o, s, "relaxed", f)
    ch.state[f1 + 2] = (V(9.0, -26.0, 0.0), yw)
    ch.h.key_root(f1 + 2, V(9.0, -26.0, ch.h.root_head.z - 0.13), yaw=yw, flex=24.0)
PR_.state[1] = (V(9.0, -26.0, 0.0), -90.0); PR_.h.key_root(1, V(9.0, -26.0, PR_.h.root_head.z), yaw=-90.0)
for ch in (PB_, PR_):
    x, y, yw = END_POS[ch.n]
    for f in (SW5 - 1, SW5, 1890, 1950, 2020, END):
        ch.stand(f, x, y, yaw=yw, flex=1.0, dz=0.006 * math.sin(f / 7.0 + len(ch.n)))

# ================================================================== spectators (stands, behind the glass)
SPEC = {"SpecA": (-1.25, 1.12, 10.0), "SpecB": (0.62, 2.02, -6.0), "SpecC": (1.30, 1.12, -14.0)}
for nm, (x, y, yw) in SPEC.items():
    ch = C[nm]
    for f in range(1, END + 1, 90):
        ch.stand(f, x, y, yaw=yw, flex=2.0 + math.sin(f / 70 + x), side=1.5 * math.sin(f / 55 + x))

# ================================================================== arms, faces (idle defaults first)
for ch in C.values():
    for s in "LR":
        ks = sorted(ch.state)
        for f in ks[::max(1, len(ks) // 14)] if len(ks) > 14 else ks:
            pass
# idle arms (hanging, elbow bent, hands clear of the hips) on the frames each character stands still
def idle_arms(ch, frames, s_list="LR", **kw):
    for f in frames:
        for s in s_list: ch.hang(s, f, **kw)
for nm in ("SpecA", "SpecB", "SpecC"):
    idle_arms(C[nm], list(range(1, SW5, 180)) + [SW5 - 1])
idle_arms(MA, (1, 200, 290, 497, 700, 938, 948, 956, 964, 972, 980, 990, 1028, 1036, 1044, 1052, 1112, 1140), out=0.06)
for f in range(WALK0, WALK1 + 1, 6):           # arm swing while walking
    ph = math.sin(2 * math.pi * (f - WALK0) / 40.0)
    MA.hang("L", f, swing=0.10 * ph, out=0.05); MA.hang("R", f, swing=-0.10 * ph, out=0.05)
idle_arms(WO, (1, 100, 290, 497, 600), s_list="R", out=0.045)

# ================================================================== held props: phone (her), phone (him), dermatoscope, cheque
def hand_basis(ch, s):
    """thumb-side sign of the across-palm axis of Human.key_hand's basis, measured on the rest pose"""
    B = ch.BN; wr = B["wrist." + s].head_local
    dd = B["finger3-1." + s].head_local - wr; aa = B["finger2-1." + s].head_local - B["finger5-1." + s].head_local
    nn = dd.cross(aa) if s == "L" else aa.cross(dd)
    a_ = dd.normalized().cross(nn.normalized()) if s == "R" else nn.normalized().cross(dd.normalized())
    th = B["finger1-2." + s].head_local - wr
    return 1 if th.dot(a_) > 0 else -1
def frame_m(X, Y, Z, o):
    M = Matrix((X.normalized(), Y.normalized(), Z.normalized())).transposed().to_4x4(); M.translation = o; return M

# ---- her phone: lies on the left palm, long axis along the fingers, screen away from the palm
PH_W = O["PhoneW"]
def phone_in_hand(ch, s, f, Mp, pole=None, along=None, pose="cup_hold"):
    """key the hand so the phone (world matrix Mp: Y = long axis to the top, Z = screen normal) lies on the palm"""
    n = Mp.col[2].to_3d().normalized(); c = Mp.translation; X = Mp.col[0].to_3d().normalized()
    along = (ch is WO) if along is None else along
    if along:        # her phone: long axis along the fingers, pushed out so the thumb sits on the bottom bezel
        d = Mp.col[1].to_3d().normalized(); W = c - d * 0.095 - n * 0.024
    else:            # his phone: across the palm, fingers round one long edge
        pos, yaw = ch.pose_at(f); toward = ch.R(yaw) @ V(-1 if s == "L" else 1, 0, 0)
        d = X if X.dot(toward) > 0 else -X
        W = c - d * 0.070 - n * 0.018
    ch.hand(s, f, W, d, n, pole=pole)
    apply_pose(ch.o, s, pose, f)
def look_phone(c, toward, up_hint):
    """phone matrix at c, screen facing `toward` (a point), top of the phone along up_hint"""
    Z = (Vector(toward) - c).normalized(); Y = (Vector(up_hint) - Z * Vector(up_hint).dot(Z)).normalized(); X = Y.cross(Z)
    return frame_m(X, Y, Z, c)
def eyes(ch, f): fs(f); return (Wh(ch.o, "eye.L") + Wh(ch.o, "eye.R")) / 2
FW_ = V(0, -1, 0)
def w_phone_low(f):          # resting at her waist, screen up toward her
    p0 = V(0.06, W_RINK.y - 0.33, 0.55 + 1.02)
    return look_phone(p0, p0 + V(0, 0.35, 1.0), V(-0.4, -1.0, 0.2))
def w_phone_chest(f, dx=0.0):
    p0 = V(0.05 + dx, W_RINK.y - 0.36, 0.55 + 1.18)
    return look_phone(p0, eyes(WO, f), V(-0.25, -1.0, 0.35))
def w_phone_glass(f, z=1.80):
    c = V(0.02, GLASS_IN + 0.0045 + 0.010, z)
    return frame_m(V(-1, 0, 0), V(0, 0, 1), V(0, -1, 0), c)      # screen faces -Y (to him), portrait, her fingers between it and the glass
PHONE_W_KEYS = [(1, w_phone_low), (100, w_phone_low), (290, w_phone_low), (497, w_phone_low), (640, w_phone_low),
                (700, w_phone_chest), (842, w_phone_chest), (1095, w_phone_chest), (1140, w_phone_chest)]
def w_pole(f):
    pos, yaw = WO.pose_at(f)
    return pos + (V(0.55, 0.05, 1.45) if 860 <= f <= 1065 else V(0.60, 0.05, 1.05))
for f, fn in PHONE_W_KEYS:
    phone_in_hand(WO, "L", f, fn(f), pole=w_pole(f))
fs(1); PH_W.matrix_world = w_phone_low(1)
c_ = PH_W.constraints.new('CHILD_OF'); c_.target = WO.o; c_.subtarget = "wrist.L"
fs(1); c_.inverse_matrix = bone_world(WO.o, "wrist.L").inverted(); PH_W.matrix_world = w_phone_low(1)
upd(); log("phone W err at f1 (mm)", round((PH_W.matrix_world.translation - w_phone_low(1).translation).length * 1000, 1))
# reset basis so Child Of carries it: basis = phone world at f1 under the inverse
c_.inverse_matrix = bone_world(WO.o, "wrist.L").inverted()
PH_W.matrix_basis = w_phone_low(1)

# ---- the glass press: the phone leaves the palm hold (f843), is pressed flat to the glass and pinched at its side edge
owner_switch(PH_W, 843, None, log=log)
PRESS = [(843, None), (868, lambda f: w_phone_glass(f, 1.86)), (905, w_phone_glass), (1020, w_phone_glass),
         (1060, lambda f: w_phone_glass(f, 1.78)), (1094, w_phone_chest)]
for f, fn in PRESS[1:]:
    key_basis(PH_W, f, fn(f if f != 1094 else 1095))
set_interp(PH_W, 'LINEAR')
for fc_ in iter_fcurves(PH_W.animation_data.action):
    if not fc_.data_path.startswith("constraints"):
        for kp in fc_.keyframe_points: kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
for f in list(range(846, 1094, 6)) + [1093]:
    fs(f); Mp = PH_W.matrix_world.copy(); xa = Mp.col[0].to_3d()
    side = xa if xa.x > 0 else -xa
    grip_object(WO.o, "L", f, PH_W, Mp.translation + side * 0.036 + Mp.col[1].to_3d() * -0.02, -side)
owner_switch(PH_W, 1095, WO.o, "wrist.L", log=log)
# ---- her right index typing on the screen (f716-842), then the hand drops
def tip_world(ch, s, f): fs(f); return Wt(ch.o, "finger2-3." + s)
def tap(ch, s, f, target, d, n, pole=None):
    W = Vector(target) - d * 0.17; best = None
    for it in range(10):
        ch.hand(s, f, W, d, n, pole=pole); apply_pose(ch.o, s, "point", f)
        err = Vector(target) - tip_world(ch, s, f)
        if best is None or err.length < best[0]: best = (err.length, W.copy())
        W = W + err * 0.6
    ch.hand(s, f, best[1], d, n, pole=pole); apply_pose(ch.o, s, "point", f)
    return (Vector(target) - tip_world(ch, s, f)).length
for f in (640, 690):
    WO.hang("R", f, out=0.045)
tap_err = []
for i, f in enumerate(range(712, 846, 9)):
    fs(f); Mp = PH_W.matrix_world.copy(); Z = Mp.col[2].to_3d(); Yp = Mp.col[1].to_3d(); Xp = Mp.col[0].to_3d()
    hover = 0.004 if i % 2 == 0 else 0.016
    tgt = Mp.translation + Z * (0.0045 + hover) + Xp * (0.018 * math.sin(i * 1.7)) + Yp * (0.012 * math.cos(i * 1.3) - 0.01)
    d = (-Z * 0.8 + Yp * 0.6 - Xp * 0.2).normalized(); n = (-Z * 0.6 - Yp * 0.8).normalized()
    pos, yaw = WO.pose_at(f)
    tap_err.append(tap(WO, "R", f, tgt, d, n, pole=pos + V(-0.65, 0.05, 1.00)))
log("typing tip err mm max", round(max(tap_err) * 1000, 1))
for f in (858, 900, 1000, 1100, 1140):
    WO.hang("R", f, out=0.045, fwd=0.05)
# home: holding the phone at her chest (screen to her), the right hand to her mouth at the news, then down
def w_home_phone(f):
    p0 = HX + V(0.03, 0.30 - 0.36, 1.06)
    return look_phone(p0, p0 + V(0, 0.15, 1.0), V(-0.2, -1.0, 0.1))
# home: the phone is pinched at its side edge (as on the glass), so no finger lies over the screen at the screen pushes
owner_switch(PH_W, SW4, None, log=log)
for f in (SW4, 1760, 1800, 1830, SW5 - 1):
    key_basis(PH_W, f, w_home_phone(f))
for f in list(range(SW4, SW5 - 1, 6)) + [SW5 - 1]:
    fs(f); Mp = PH_W.matrix_world.copy(); ya = Mp.col[1].to_3d()
    grip_object(WO.o, "L", f, PH_W, Mp.translation - ya * 0.074, ya)        # pinched at the bottom edge (outside the fill view)
WO.hang("R", SW4, out=0.045); WO.hang("R", 1756, out=0.045)
def hand_to_mouth(f, gap=0.014):
    # (staged as a hand to her chest: safer than a hand at the mouth) palm 3 cm off the shirt, below the collarbone
    fs(f); pos, yaw = WO.pose_at(f); fwd = WO.R(yaw) @ V(0, -1, 0)
    z = eyes(WO, f).z - 0.30; c = V(pos.x - 0.03, pos.y, z)
    hit = ray_surface([WO.cloth, WO.body], c + fwd * 0.6, -fwd)
    palm = (hit[0] if hit else c + fwd * 0.12) + fwd * gap
    WO.o.pose.bones["IK_hand.R"]
    left = V(0, 0, 1).cross(fwd).normalized() * -1
    place_hand(WO.o, "R", f, palm, -fwd, (left * 0.6 + V(0, 0, 0.8)).normalized())
    apply_pose(WO.o, "R", "relaxed", f)
WO.hand("R", 1764, *(lambda pos_: (pos_ + V(-0.10, -0.42, 1.25), V(0.2, -0.3, 1).normalized(), V(0.3, 1, 0).normalized()))(WO.pose_at(1764)[0]))
for f in (1772, 1798):
    hand_to_mouth(f)
WO.hang("R", 1808, out=0.09, fwd=0.16); WO.hang("R", 1818, out=0.06, fwd=0.08); WO.hang("R", SW5 - 1, out=0.045)

# ---- the cheque at the presentation: held by both hands at its side edges (pinch), small happy bounce
CHQ = O["Cheque"]
def cheque_m(f):
    x, y, yw = END_POS["Woman"]
    return Matrix.Translation(V(x, y - 0.31, 1.22 + 0.012 * math.sin(f / 8.0))) @ Matrix.Rotation(math.radians(2.5 * math.sin(f / 23.0)), 4, 'Y')
CHQ.rotation_mode = 'QUATERNION'
for f in range(SW5, END + 1, 6):
    M_ = cheque_m(f); CHQ.location = M_.translation; CHQ.rotation_quaternion = M_.to_quaternion()
    CHQ.keyframe_insert("location", frame=f); CHQ.keyframe_insert("rotation_quaternion", frame=f)
set_interp(CHQ, 'LINEAR')
grip_ok = []
for f in list(range(SW5, END + 1, 6)) + [END]:
    fs(f); M_ = CHQ.matrix_world.copy(); xa = M_.col[0].to_3d()
    for s, sg in (("L", 1), ("R", -1)):
        edge = M_.translation + xa * sg * 0.452 + M_.col[2].to_3d() * 0.02
        r = grip_object(WO.o, s, f, CHQ, edge, -xa * sg)
        grip_ok.append(r)
log("cheque grips keyed", len(grip_ok))

# ---- his phone (clinic): on his left thigh, then raised to his chest; screen shows his post
PH_M = O["PhoneM"]
def m_phone_lap(f):
    p0 = CX + V(0.11, -0.22, SEAT_Z + 0.20)
    return look_phone(p0, p0 + V(0, 0.2, 1.0), V(0, -1, 0.1))
def m_phone_chest(f):
    p0 = CX + V(0.04, -0.40, 1.10)
    return look_phone(p0, p0 + V(0, 0.15, 1.0), V(-0.1, -1.0, 0.1))
for f, fn in ((SW3, m_phone_lap), (1500, m_phone_lap), (1545, m_phone_chest), (SW4 - 1, m_phone_chest)):
    phone_in_hand(MA, "L", f, fn(f), pole=CX + V(0.45, 0.1, 1.0))
fs(SW3); c2 = PH_M.constraints.new('CHILD_OF'); c2.target = MA.o; c2.subtarget = "wrist.L"
c2.inverse_matrix = bone_world(MA.o, "wrist.L").inverted(); PH_M.matrix_basis = m_phone_lap(SW3)
# his right hand: on his right thigh, then taps the post on (f1585-1640)
def m_rhand_thigh(f):
    p = CX + V(-0.12, -0.24, SEAT_Z + 0.17)
    place_hand(MA.o, "R", f, p, V(0, 0, -1), V(0.15, -1, 0).normalized(), skin=0.03); apply_pose(MA.o, "R", "relaxed", f)
for f in (SW3, 1300, 1500, 1560):
    m_rhand_thigh(f)
for i, f in enumerate(range(1572, 1645, 10)):
    fs(f); Mp = PH_M.matrix_world.copy(); Z = Mp.col[2].to_3d(); Yp = Mp.col[1].to_3d(); Xp = Mp.col[0].to_3d()
    tgt = Mp.translation + Z * (0.0045 + (0.004 if i % 2 == 0 else 0.015)) + Xp * (0.012 * math.sin(i)) + Yp * (-0.02 + 0.01 * i / 7)
    d = (-Z * 0.8 + Yp * 0.6 + Xp * 0.2).normalized(); n = (-Z * 0.6 - Yp * 0.8).normalized()
    tap(MA, "R", f, tgt, d, n, pole=CX + V(-0.45, 0.1, 1.05))
place_hand(MA.o, "R", 1652, CX + V(-0.15, -0.45, SEAT_Z + 0.40), V(0, 0, -1), V(0.1, -1, 0).normalized(), skin=0.03)
for f in (1668, 1690, SW4 - 1):
    p_ = CX + V(-0.15, -0.40, SEAT_Z + 0.22)
    place_hand(MA.o, "R", f, p_, V(0, 0, -1), V(0.1, -1, 0).normalized(), skin=0.035); apply_pose(MA.o, "R", "relaxed", f)

# ---- the neck mole and the bandage on his neck (bone-parented, shrink-wrapped onto the skin)
def neck_point():
    fs(1)
    hair = [c for c in MA.meshes if "short02" in c.name][0]
    bb, bh, bc = bvh_eval(MA.body), bvh_eval(hair), bvh_eval(MA.cloth)
    good = []
    for i in range(60):
        z = 0.15 + 1.62 + 0.0025 * i - 0.08
        o = V(0.006, 1.0, z); dvec = V(0, -1, 0)
        hb, hh, hc = bb.ray_cast(o, dvec, 3), bh.ray_cast(o, dvec, 3), bc.ray_cast(o, dvec, 3)
        if hb[0] is None: continue
        if (hh[0] is not None and hh[3] < hb[3] + 0.004) or (hc[0] is not None and hc[3] < hb[3] + 0.004): continue
        good.append((z, hb[0], hb[1]))
    zs = [g[0] for g in good]; log("neck skin band z", round(min(zs), 3), round(max(zs), 3), len(zs))
    g = good[len(good) // 2]; return g[1], g[2]
NP, NN = neck_point()
def bone_parent(o, rig, bone, Mw):
    o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = bone; upd(); o.matrix_world = Mw; upd()
def surf_frame(p, n, off):
    Z = Vector(n).normalized(); Y = (V(0, 0, 1) - Z * Z.z).normalized(); X = Y.cross(Z); return frame_m(X, Y, Z, p + Z * off)
MOLE = O["NeckMole"]; BAND = O["Bandage"]
bone_parent(MOLE, MA.o, "neck02", surf_frame(NP, NN, 0.0002))
bone_parent(BAND, MA.o, "neck02", surf_frame(NP, NN, 0.0010))
for o_, off in ((MOLE, 0.00025), (BAND, 0.0008)):
    sw = o_.modifiers.new("onskin", 'SHRINKWRAP'); sw.target = MA.body; sw.wrap_method = 'NEAREST_SURFACEPOINT'
    sw.wrap_mode = 'ABOVE_SURFACE'; sw.offset = off
for ch_ in BAND.children:
    sw = ch_.modifiers.new("onskin", 'SHRINKWRAP'); sw.target = MA.body; sw.wrap_method = 'NEAREST_SURFACEPOINT'; sw.wrap_mode = 'ABOVE_SURFACE'; sw.offset = 0.0016
SWAP_BAND = 1385
log("neck mole at", tuple(round(x, 3) for x in NP), "normal", tuple(round(x, 2) for x in NN))

# ---- the dermatoscope: upright in her right fist, lens facing the mole 1.5 cm off the skin
DS = O["Dermatoscope"]
hd_ = O["DS_Head"]; ln_ = O["DS_Lens"]; led_ = O["DS_LED"]
for o_ in (hd_, ln_):
    o_.location = (0, 0, 0.080); o_.rotation_euler = (math.pi / 2, 0, 0)
led_.location = (0, -0.0135, 0.080); led_.rotation_euler = (math.pi / 2, 0, 0)
DOC_POS = (CX.x + 0.34, CX.y + 0.46, -40.0)
for f in (SW3, 1180, 1200, 1250, 1330, 1350, 1380, 1450, 1520, 1600, SW4 - 1):
    DO.stand(f, DOC_POS[0], DOC_POS[1], yaw=DOC_POS[2] + (4 if f in (1250, 1450) else 0), flex=(13.0 if 1195 <= f <= 1330 else 6.0) if f < 1340 else 3.0)
def mole_w(f): fs(f); return MOLE.matrix_world.translation.copy(), (MOLE.matrix_world.to_3x3() @ V(0, 0, 1)).normalized()
TS = hand_basis(DO, "L")
def ds_hold(f, mode):
    p, n = mole_w(f)
    up = V(0, 0, 1); up = (up - n * n.dot(up)).normalized()
    if mode in ("exam", "back"):
        head_c = p + n * (0.030 if mode == "exam" else 0.11)
        pos, yaw = DO.pose_at(f); side = (pos - p); side = side - n * side.dot(n); side.z = 0; side.normalize()
        up = -(V(0, 0, -1) * 0.15 + side * 0.90); up = (up - n * up.dot(n)).normalized()   # handle runs from the head toward her and down (fist at her chest height)
    else:                    # lowered to her waist
        pos, yaw = DO.pose_at(f); head_c = pos + DO.R(yaw) @ V(0.18, -0.30, 1.02); n = DO.R(yaw) @ V(0, -1, 0); up = V(0, 0, 1)
    Y = n; Z = up; X = Y.cross(Z); Mds = frame_m(X, Y, Z, head_c - Z * 0.080)
    hc = Mds.translation + Z * 0.00               # handle centre (handle spans z -0.065..0.065)
    pos, yaw = DO.pose_at(f); sh = DO.shoulder("L", f)
    nh = (hc - sh); nh = (nh - Z * nh.dot(Z)); nh.z = 0; nh.normalize()
    best = None
    for sg in (1, -1):
        d = Z.cross(nh) * sg
        a_ = nh.cross(d)          # basis for L: a = n x d
        score = a_.dot(Z) * TS
        if best is None or score > best[0]: best = (score, d)
    d = best[1]
    W = hc - d * 0.055 - nh * 0.028
    DO.hand("L", f, W, d, nh, pole=sh + DO.R(yaw) @ V(0.30, 0.25, -0.35))
    apply_pose(DO.o, "L", "wrap_grip", f)
    return Mds
DS_KEYS = [(SW3, "low"), (1172, "low"), (1190, "back"), (1205, "exam"), (1230, "exam"), (1260, "exam"), (1290, "exam"), (1320, "exam"), (1336, "back"), (1352, "low"), (1400, "low"), (SW4 - 1, "low")]
DSM = {}
for f, mode in DS_KEYS:
    DSM[f] = ds_hold(f, mode)
# the dermatoscope is keyed in the world at the same frames as the fist that holds it (as the cheque), so the lens
# always faces the mole in the exam and the handle is always in her fist
for f, M_ in DSM.items(): key_basis(DS, f, M_)
set_interp(DS, 'LINEAR')
for f in (SW3, 1330, 1380, 1460, SW4 - 1): DO.hang("R", f, out=0.05, fwd=0.06)
for f in (SW3, 1240, 1320):
    DO.look_at(f, NP if False else mole_w(f)[0], base_pitch=0.0)
for f in (1360, 1420): DO.look_at(f, eyes(MA, f) if False else CX + V(0, -0.10, 1.55))
for f in (1470, 1520, SW4 - 1): DO.look_at(f, CX + V(0, 0.02, 1.45))

# ---- players / man at the presentation: one waving arm each (bent elbow, open hand beside the head), the other hangs
def wave(ch, s, f, k):
    pos, yaw = ch.pose_at(f); sx = 1 if s == "L" else -1; Rm = ch.R(yaw)
    sh = ch.shoulder(s, f)
    W = sh + Rm @ V(sx * (0.20 + 0.04 * math.sin(k)), -0.15, 0.25 + 0.03 * math.cos(k))
    d = (Rm @ V(sx * 0.15 * math.sin(k), -0.2, 1.0)).normalized(); n = Rm @ V(0, -1, 0)
    ch.hand(s, f, W, d, n, pole=sh + Rm @ V(sx * 0.6, 0.2, -0.3)); apply_pose(ch.o, s, "open_alarm", f)
for ch, s in ((PB_, "R"), (PR_, "L"), (MA, "R")):
    other = "L" if s == "R" else "R"
    for i, f in enumerate(range(SW5, END + 1, 14)):
        if f < 1860: ch.hang(s, f, out=0.05)
        else: wave(ch, s, f, i * 1.6)
        ch.hang(other, f, out=0.05)
# spectators cheer at the presentation (arms up, open hands), idle before
for nm in ("SpecA", "SpecB", "SpecC"):
    ch = C[nm]
    arms = {"SpecA": "LR", "SpecB": "L", "SpecC": "R"}[nm]
    for i, f in enumerate(range(SW5 + 3 * len(nm), END + 1, 15 + len(nm) % 3)):
        for s in "LR":
            if s in arms: wave(ch, s, f, i * 1.3 + (0 if s == "L" else 1.0) + len(nm))
            else: ch.hang(s, f, out=0.05)

# ================================================================== heads, faces, blinks
for f, tgt in ((1, V(-3, -8, 1.0)), (60, V(-1, -9, 1.0)), (130, V(2, -8, 1.0)), (200, V(3, -10, 1.0)), (290, V(1, -9, 1.0)),
               (497, V(-2, -9, 1.0)), (620, V(1, -8, 1.0)), (760, V(3, -9, 1.0)), (900, V(-1, -8, 1.0)), (948, V(0, -8, 1.1))):
    MA.look_at(f, tgt, base_pitch=2.0)
for f in (975, 995, 1028):
    MA.look_at(f, V(0.02, GLASS_IN, 1.80), base_pitch=0.0, roll=6.0 if f == 995 else 0.0)
MA.head(1040, 0, 4); MA.head(1055, 0, 6); MA.head(1110, 0, 10); MA.head(1140, 0, 10)
MA.head(SW3, 0, 14); MA.head(1320, 0, 14); MA.head(1345, 0, 6); MA.head(1420, -6, 8); MA.head(1470, 0, 2); MA.head(1500, 4, -4)
MA.head(1545, 0, 22); MA.head(1640, 0, 24); MA.head(SW4 - 1, 0, 24)
for f in (SW5, 1900, 1980, 2060, END):
    MA.look_at(f, eyes(WO, f) if f < 1960 else V(0.0, -3.5, 2.2))
MA.face(1, smile=0.1, brow=0.0); MA.face(948, smile=0.0, brow=0.2); MA.face(985, smile=0.0, brow=-0.5, squint=0.4)
MA.face(1012, smile=-0.2, brow=-0.7, squint=0.5); MA.face(1030, smile=-0.2, brow=-0.6); MA.face(1050, smile=0.0, brow=0.0)
MA.face(SW3, smile=0.0, brow=0.0); MA.face(1340, smile=-0.4, brow=-0.6, jaw=0.15); MA.face(1420, smile=-0.3, brow=-0.5)
MA.face(1470, smile=0.4, brow=0.4, jaw=0.1); MA.face(1505, smile=0.8, brow=0.3); MA.face(1560, smile=0.3, brow=0.0)
MA.face(SW5, smile=0.9, brow=0.4); MA.face(END, smile=0.9, brow=0.4)
blinks(MA.o, [70, 260, 560, 820, 1004, 1090, 1180, 1330, 1450, 1530, 1680, 1900, 2050])
# the woman
def mole_now(f): fs(f); return MOLE.matrix_world.translation.copy()
for f in (1, 50):
    WO.look_at(f, V(-1.0 + 0.02 * f, -8.0, 1.0), base_pitch=0.0)
for f in (90, 140, 200, 290, 497, 530):
    WO.look_at(f, mole_now(f), base_pitch=0.0)
WO.head(560, 25, 8); WO.head(590, 18, 10); WO.head(612, -22, 6); WO.head(640, -14, 10); WO.head(662, 0, 22); WO.head(675, 0, 14); WO.head(690, 0, 26)
for f in (716, 780, 842):
    fs(f); WO.look_at(f, PH_W.matrix_world.translation)
WO.head(868, 0, 12); WO.head(905, 0, 10)
for f in (950, 990, 1015):
    WO.look_at(f, eyes(MA, f))
for f in (1050, 1080, 1100, 1140):
    fs(f); WO.look_at(f, Wh(MA.o, "head"))
WO.face(1, smile=0.15); WO.face(80, smile=0.0, brow=0.2, squint=0.2); WO.face(130, smile=-0.2, brow=-0.6, squint=0.5)
WO.face(290, smile=-0.3, brow=-0.7, squint=0.4); WO.face(497, smile=-0.3, brow=0.6)
WO.face(540, smile=-0.45, brow=0.8, jaw=0.05, pucker=0.4); WO.face(600, smile=-0.35, brow=0.7, jaw=0.08)
WO.face(660, smile=0.0, brow=-0.3, jaw=0.0); WO.face(700, smile=0.1, brow=-0.4, squint=0.3); WO.face(842, smile=0.1, brow=-0.3)
WO.face(905, smile=0.25, brow=0.5); WO.face(990, smile=0.3, brow=0.6); WO.face(1040, smile=-0.3, brow=0.6); WO.face(1140, smile=-0.35, brow=0.5)
for f in (SW4, 1745):
    fs(f); WO.look_at(f, PH_W.matrix_world.translation)
WO.head(1765, 0, 4); WO.head(1795, 3, 0, -6); WO.head(1820, 0, 10); WO.head(SW5 - 1, 0, 20)
WO.face(SW4, smile=0.0, brow=0.3); WO.face(1752, smile=0.0, brow=1.0, jaw=0.45); WO.face(1790, smile=0.2, brow=1.0, jaw=0.35)
WO.face(1812, smile=0.9, brow=0.6, jaw=0.1); WO.face(SW5 - 1, smile=1.0, brow=0.5)
for f in (SW5, 1900, 1960, 2040, END):
    WO.look_at(f, V(0.05, -2.8, 1.75) if f < 1930 else V(-0.2, -3.6, 2.3))
WO.face(SW5, smile=1.0, brow=0.6, jaw=0.2); WO.face(1940, smile=1.0, brow=0.6, jaw=0.3); WO.face(1990, smile=1.0, brow=0.5, jaw=0.12); WO.face(2040, smile=1.0, brow=0.6, jaw=0.3); WO.face(END, smile=1.0, brow=0.5, jaw=0.15)
blinks(WO.o, [40, 160, 520, 610, 760, 930, 1060, 1760, 1880, 2000, 2090])
# the doctor
DO.face(SW3, smile=0.0, brow=-0.2, squint=0.3); DO.face(1340, smile=-0.1, brow=0.2, jaw=0.25); DO.face(1365, smile=-0.1, brow=0.3, jaw=0.05)
DO.face(1380, jaw=0.2); DO.face(1395, jaw=0.0); DO.face(1460, smile=0.7, brow=0.3); DO.face(SW4 - 1, smile=0.6, brow=0.2)
blinks(DO.o, [1200, 1370, 1500, 1650])
# players, spectators
for ch in (PB_, PR_):
    for f, tgt in ((1, V(0, -8, 1.0)), (100, V(3, -9, 1.0)), (SW5, eyes(WO, SW5)), (1950, V(0, -3.5, 2.2)), (END, V(0, -3.5, 2.2))):
        ch.look_at(f, tgt)
    ch.face(1, smile=0.1, brow=-0.2); ch.face(SW5, smile=0.9, brow=0.4); ch.face(END, smile=0.9, brow=0.4)
    blinks(ch.o, [1880, 2010])
for k, nm in enumerate(("SpecA", "SpecB", "SpecC")):
    ch = C[nm]
    for f in range(1, END + 1, 75):
        ch.look_at(f, V(-3 + 6 * math.sin(f / 90 + k), -9, 1.0) if f < SW5 else V(-0.55, -0.6, 1.5))
    ch.face(1, smile=0.2); ch.face(SW5, smile=0.9, jaw=0.4); ch.face(END, smile=0.9, jaw=0.3)
    blinks(ch.o, [300 + 211 * k, 900 + 97 * k, 1900 + 53 * k])

# ---- skate blades under the players' boots (foot bone children)
for pn in ("PlayerBlue", "PlayerRed"):
    rig = O[pn]
    for s in "LR":
        b_ = O["Blade_%s_%s" % (pn, s)]
        fs(1); ft = rig.data.bones["foot." + s]
        heel = rig.data.bones["foot." + s].head_local; toe = rig.data.bones["toe1-1." + s].head_local if ("toe1-1." + s) in rig.data.bones else ft.tail_local
        mid = (heel + toe) / 2; mid.z = 0.0 + 0.0225 - 0.002
        Y = (toe - heel); Y.z = 0; Y.normalize(); Z = V(0, 0, 1); X = Y.cross(Z)
        M0 = frame_m(X, Y, Z, mid + Y * 0.02)
        b_.parent = rig; b_.parent_type = 'BONE'; b_.parent_bone = "foot." + s
        # bone parenting relative to the REST pose of the foot: compute from rest matrices
        Mb = rig.matrix_world @ rig.data.bones["foot." + s].matrix_local @ Matrix.Translation(V(0, rig.data.bones["foot." + s].length, 0))
        b_.matrix_parent_inverse = Mb.inverted(); b_.matrix_basis = M0

# ================================================================== the icons that rise from his phone (the story spreads)
ICONS = [o for o in O if o.name.startswith("Icon") and not o.name.startswith("IconHeart")]
rnd = random.Random(4)
for k, ic in enumerate(ICONS):
    f0 = 1650 + k * 2
    ang = rnd.uniform(0, 2 * math.pi); rad = rnd.uniform(0.06, 0.14); rise = rnd.uniform(0.10, 0.20)
    ic.rotation_mode = 'QUATERNION'
    fe = 1706
    for f in (f0, f0 + 12, fe - 8, fe):
        fs(f); Mp = PH_M.matrix_world.copy(); c = Mp.translation + Mp.col[2].to_3d() * 0.01
        u = (f - f0) / (fe - f0)
        p = c + V(math.cos(ang) * (rad * u + 0.05), math.sin(ang) * rad * u * 0.6, rise * u)
        s_ = 0.001 if f in (f0, fe) else 0.8
        ic.location = p; ic.scale = (s_,) * 3
        ic.keyframe_insert("location", frame=f); ic.keyframe_insert("scale", frame=f)
    vis_ranges(ic, [(f0, 1706)])
    for ch_ in ic.children: vis_ranges(ch_, [(f0, 1706)])

# ================================================================== screens: her phone's note is typed in (reveal), the post, the call
def screen_nodes(phone):
    s_ = [c for c in phone.children if c.name.endswith("Screen")][0]; m = s_.data.materials[0]; return m, m.node_tree
mW, ntW = screen_nodes(PH_W)
# reveal: lines appear top -> bottom while she types; before 700 the screen shows a dim lock screen
tc = ntW.nodes.new("ShaderNodeTexCoord"); sp = ntW.nodes.new("ShaderNodeSeparateXYZ"); ntW.links.new(tc.outputs["UV"], sp.inputs[0])
rv = ntW.nodes.new("ShaderNodeValue"); rv.name = "Reveal"
cmp_ = ntW.nodes.new("ShaderNodeMath"); cmp_.operation = 'GREATER_THAN'; ntW.links.new(sp.outputs["Y"], cmp_.inputs[0])
one_m = ntW.nodes.new("ShaderNodeMath"); one_m.operation = 'SUBTRACT'; one_m.inputs[0].default_value = 1.0; ntW.links.new(rv.outputs[0], one_m.inputs[1])
ntW.links.new(one_m.outputs[0], cmp_.inputs[1])
blank = ntW.nodes.new("ShaderNodeMix"); blank.data_type = 'RGBA'; blank.inputs["A"].default_value = (1, 1, 1, 1)
note_img = [n for n in ntW.nodes if n.type == 'TEX_IMAGE' and n.image and n.image.name.startswith("phone_note")][0]
ntW.links.new(cmp_.outputs[0], blank.inputs["Factor"]); ntW.links.new(note_img.outputs[0], blank.inputs["B"])
mixpost = ntW.nodes["MixPost"]; ntW.links.new(blank.outputs["Result"], mixpost.inputs["A"])
emW = [n for n in ntW.nodes if n.type == 'EMISSION'][0]
for f, v in ((1, 0.0), (712, 0.0), (842, 1.0)):
    rv.outputs[0].default_value = v; rv.outputs[0].keyframe_insert("default_value", frame=f)
for f, v in ((1, 0.12), (690, 0.12), (700, 1.6), (END, 1.6)):
    emW.inputs["Strength"].default_value = v; emW.inputs["Strength"].keyframe_insert("default_value", frame=f)
mp = ntW.nodes["MixPost"].inputs["Factor"]; mc = ntW.nodes["MixCall"].inputs["Factor"]
for f, v in ((1, 0.0), (SW4 - 1, 0.0), (SW4, 1.0), (END, 1.0)):
    mp.default_value = v; mp.keyframe_insert("default_value", frame=f)
for f, v in ((1, 0.0), (1796, 0.0), (1806, 1.0), (END, 1.0)):
    mc.default_value = v; mc.keyframe_insert("default_value", frame=f)
mM, ntM = screen_nodes(PH_M); ntM.nodes["MixPost"].inputs["Factor"].default_value = 1.0
for m_ in (mW, mM):
    for fc_ in iter_fcurves(m_.node_tree.animation_data.action) if m_.node_tree.animation_data else []:
        for kp in fc_.keyframe_points: kp.interpolation = 'LINEAR'

# ================================================================== the cancer cells grow, the confetti falls (keyed empties)
CELL = O["CellCtl"]
for f, v in ((1, 0.0), (372, 0.0), (400, 0.003), (470, 0.0165), (END, 0.0165)):
    CELL.location.x = v; CELL.keyframe_insert("location", index=0, frame=f)
CONF = O["ConfettiCtl"]
for f, v in ((1, 0.0), (SW5, 0.0), (END, (END - SW5) / 60.0)):
    CONF.location.x = v; CONF.keyframe_insert("location", index=0, frame=f)
set_interp(CELL, 'LINEAR'); set_interp(CONF, 'LINEAR')

# ================================================================== camera: ONE camera, PCHIP paths through empty space, level horizon
cam_d = bpy.data.cameras.new("CAM_Film"); CAM = bpy.data.objects.new("CAM_Film", cam_d); sc.collection.objects.link(CAM); sc.camera = CAM
cam_d.sensor_fit = 'AUTO'; cam_d.sensor_width = 36; cam_d.dof.use_dof = False; cam_d.clip_start = 0.002; cam_d.clip_end = 80
CAM.rotation_mode = 'QUATERNION'
def look_q(p, a, up=V(0, 0, 1)):
    zc_ = (p - a).normalized(); up = Vector(up); yc = (up - zc_ * up.dot(zc_))
    yc = yc.normalized() if yc.length > 1e-6 else V(0, 1, 0)
    xc = yc.cross(zc_); return Matrix((xc, yc, zc_)).transposed().to_quaternion()
def mole_frame(f):
    fs(f); M_ = MOLE.matrix_world.copy(); return M_.translation.copy(), M_.col[2].to_3d().normalized(), M_.col[1].to_3d().normalized()
def mole_fill(f, d=0.016):
    p, n, y = mole_frame(f); return (lambda: p + n * d, lambda: p, 50, y)
MO = MX + V(0, 0.0058, 0.0004)
def face_c(ch, f): return eyes(ch, f) + V(0, 0, -0.03)
def scr(phone, f, d):
    fs(f); M_ = phone.matrix_world.copy(); c = M_.translation + M_.col[2].to_3d() * 0.0045
    return c + M_.col[2].to_3d() * d, c, M_.col[1].to_3d()
UP = V(0, 0, 1)
def K(f, p, a, lens, up=UP): return (f, p, a, lens, up)
SEG = []
# ---- R1: the rink, from the ice: the logo boards, him at the glass, her behind it; skaters glide past; orbit to his neck
fs(1)
R1 = [K(1, V(-1.95, -4.95, 1.52), V(0.15, -0.62, 1.66), 28), K(60, V(-1.55, -4.25, 1.60), V(0.10, -0.50, 1.74), 30),
      K(120, V(-1.00, -3.15, 1.74), V(0.05, -0.30, 1.86), 33), K(165, V(-0.95, -2.05, 1.84), V(0.0, -0.45, 1.80), 34),
      K(200, V(-0.88, -0.95, 1.95), V(0.0, -0.70, 1.88), 30), K(218, V(-0.75, -0.42, 1.95), V(0.0, -0.68, 1.84), 32),
      K(238, V(-0.45, -0.24, 1.90), V(0.0, -0.72, 1.74), 38)]
p7 = mole_frame(262); R1.append(K(262, p7[0] + p7[1] * 0.20 + V(-0.03, 0, 0.01), p7[0], 46))
p8 = mole_frame(SW1 - 1); R1.append(K(SW1 - 1, p8[0] + p8[1] * 0.016, p8[0], 50, p8[2]))
SEG.append((1, SW1 - 1, R1))
# ---- MACRO: the same mole on the cross-section; "odd colour" then the cut face with the cells spreading; back into the mole
MAC = [K(SW1, MO + V(0, 0, 0.016), MO, 50, V(0, 1, 0)), K(330, MO + V(0.004, -0.010, 0.034), MO, 46, V(0, 1, 0.2)),
       K(372, MX + V(0.008, -0.042, 0.014), MX + V(0, 0, -0.004), 42), K(425, MX + V(-0.004, -0.036, -0.002), MX + V(0, 0, -0.007), 42),
       K(458, MX + V(-0.010, -0.031, -0.003), MX + V(0, 0, -0.007), 44), K(480, MO + V(0.0, -0.022, 0.024), MO, 48, V(0, 0.6, 0.8)),
       K(SW2 - 1, MO + V(0, 0, 0.016), MO, 50, V(0, 1, 0))]
SEG.append((SW1, SW2 - 1, MAC))
# ---- R2: out of his neck, turn to her face through the glass, crane over the glass, typing, back over, he reads, walks off
pa = mole_frame(SW2)
R2 = [K(SW2, pa[0] + pa[1] * 0.016, pa[0], 50, pa[2]), K(522, pa[0] + pa[1] * 0.14 + V(-0.05, 0, 0.03), pa[0], 40),
      K(538, V(-0.32, -0.20, 1.90), V(0.0, -0.58, 1.82), 36), K(566, V(-0.24, -0.30, 1.86), face_c(WO, 566), 40),
      K(640, V(-0.13, -0.28, 1.92), face_c(WO, 640), 44), K(690, V(-0.06, -0.24, 1.86), V(0.02, 0.30, 1.95), 38),
      K(745, V(0.10, -0.18, 1.80), V(0.02, 0.28, 1.88), 34), K(800, V(0.20, -0.20, 1.83), V(0.02, 0.28, 1.88), 36),
      K(850, V(0.12, -0.24, 1.86), V(0.02, 0.20, 1.86), 34), K(900, V(-0.12, -0.30, 1.90), V(0.02, 0.06, 1.84), 32),
      K(935, V(-0.42, -0.40, 2.00), V(0.02, 0.05, 1.86), 34), K(975, V(-1.25, -0.12, 1.95), V(0.0, -0.12, 1.92), 22),
      K(1015, V(-1.15, -0.18, 1.93), V(0.0, -0.14, 1.90), 22), K(1042, V(-0.80, -0.78, 1.86), V(0.05, -0.50, 1.84), 30),
      K(1072, V(-0.30, -0.66, 1.80), V(0.8, -0.64, 1.72), 34)]
pb_ = mole_frame(1110); R2.append(K(1110, pb_[0] + pb_[1] * 0.42 + V(0, 0, 0.02), pb_[0], 40))
pc = mole_frame(1128); R2.append(K(1128, pc[0] + pc[1] * 0.10, pc[0], 46))
pd = mole_frame(SW3 - 1); R2.append(K(SW3 - 1, pd[0] + pd[1] * 0.016, pd[0], 50, pd[2]))
SEG.append((SW2, SW3 - 1, R2))
# ---- CLINIC: out of the mole, the dermatoscope and the doctor; round to his face (cancer); back to the bandage; his phone
pe = mole_frame(SW3); neck = pe[0]
CL = [K(SW3, pe[0] + pe[1] * 0.016, pe[0], 50, pe[2]), K(1156, pe[0] + pe[1] * 0.22 + V(-0.05, 0, 0.04), pe[0], 40), K(1172, CX + V(-0.55, 0.15, 1.62), CX + V(0.18, 0.35, 1.52), 30),
      K(1215, neck + V(-0.50, 0.0, 0.15), neck + V(0.20, 0.20, 0.08), 30), K(1262, neck + V(-0.28, 0.14, 0.08), neck + V(0.02, 0.05, 0.0), 40),
      K(1300, CX + V(-0.80, -0.30, 1.48), CX + V(0.0, 0.0, 1.45), 32), K(1345, CX + V(-0.50, -0.90, 1.44), face_c(MA, 1345) + V(0.0, 0.15, -0.02), 32),
      K(1392, CX + V(0.10, -0.98, 1.46), face_c(MA, 1392) + V(0.0, 0.2, -0.05), 32), K(1428, CX + V(-0.85, -0.25, 1.55), CX + V(0.0, 0.05, 1.45), 30)]
fs(1468); bw = BAND.matrix_world.translation.copy()
CL += [K(1462, bw + V(-0.30, 0.22, 0.10), bw, 36), K(1490, CX + V(-0.75, 0.0, 1.55), face_c(MA, 1490), 34),
       K(1515, CX + V(-0.70, -0.55, 1.50), face_c(MA, 1515), 34),
       K(1550, CX + V(-0.45, -0.80, 1.50), CX + V(0.02, -0.28, 1.32), 34), K(1610, CX + V(-0.25, -0.80, 1.55), CX + V(0.02, -0.28, 1.32), 36),
       K(1660, CX + V(-0.12, -0.72, 1.58), CX + V(0.04, -0.40, 1.28), 36)]
s1 = scr(PH_M, 1700, 0.30); CL.append(K(1700, s1[0] + V(0, -0.10, 0), s1[1], 44, s1[2]))
s2 = scr(PH_M, SW4 - 1, 0.150); CL.append(K(SW4 - 1, s2[0], s2[1], 50, s2[2]))
SEG.append((SW3, SW4 - 1, CL))
# ---- HOME: out of her screen (the same post), round to her face (found), back into her screen (the video call)
h1 = scr(PH_W, SW4, 0.150)
HM = [K(SW4, h1[0], h1[1], 50, h1[2]), K(1744, HX + V(-0.40, -0.36, 1.45), HX + V(0.02, 0.10, 1.42), 34),
      K(1768, HX + V(-0.58, -0.30, 1.55), face_c(WO, 1768), 36), K(1795, HX + V(-0.36, -0.58, 1.50), face_c(WO, 1795), 40),
      K(1815, HX + V(-0.45, -0.42, 1.42), HX + V(0.02, 0.05, 1.30), 34)]
h3 = scr(PH_W, 1830, 0.40); HM.append(K(1830, h3[0] + V(-0.10, -0.15, 0.10), h3[1], 44, h3[2]))
h4 = scr(PH_W, SW5 - 1, 0.150); HM.append(K(SW5 - 1, h4[0], h4[1], 50, h4[2]))
SEG.append((SW4, SW5 - 1, HM))
# ---- END: the rink (the call's own view), pan to her with the cheque, push, crane up and settle in the confetti
EN = [K(SW5, V(0.62, -2.55, 1.62), V(0.62, -0.55, 1.70), 32), K(1886, V(0.05, -2.80, 1.64), V(-0.45, -0.55, 1.55), 26),
      K(1950, V(-0.48, -2.20, 1.56), V(-0.55, -0.62, 1.40), 34), K(2010, V(-0.32, -2.62, 2.10), V(-0.30, -0.55, 1.52), 30),
      K(2070, V(-0.15, -3.55, 2.45), V(-0.16, -0.50, 1.42), 22), K(END, V(-0.15, -3.68, 2.52), V(-0.16, -0.50, 1.44), 22)]
SEG.append((SW5, END, EN))
CAMKEYS = {}
for f0, f1, keys in SEG:
    xs = [k[0] for k in keys]
    fp = [pchip([(k[0], k[1][i]) for k in keys]) for i in range(3)]
    fa = [pchip([(k[0], k[2][i]) for k in keys]) for i in range(3)]
    fu = [pchip([(k[0], k[4][i]) for k in keys]) for i in range(3)]
    fl = pchip([(k[0], k[3]) for k in keys])
    for f in range(f0, f1 + 1):
        p = V(*[fp[i](f) for i in range(3)]); a_ = V(*[fa[i](f) for i in range(3)]); u_ = V(*[fu[i](f) for i in range(3)])
        CAMKEYS[f] = (p, look_q(p, a_, u_), fl(f))
prev = None
for f in range(1, END + 1):
    p, q, l_ = CAMKEYS[f]
    if prev is not None and prev.dot(q) < 0: q = -q
    prev = q
    CAM.location = p; CAM.rotation_quaternion = q; cam_d.lens = l_
    CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f); cam_d.keyframe_insert("lens", frame=f)
set_interp(CAM, 'LINEAR'); set_interp(cam_d, 'LINEAR')
log("camera keyed", len(CAMKEYS))
# catchlight riding with the camera (eyes never read as black holes); off in the macro
cl = bpy.data.lights.new("Catch", 'AREA'); cl.energy = 3.0; cl.size = 0.3; cl.color = (1, 0.96, 0.92)
clo = bpy.data.objects.new("Catchlight", cl); sc.collection.objects.link(clo); clo.parent = CAM; clo.location = (0.0, 0.12, 0.0)
def scene_faces(f):
    if SW1 <= f < SW2: return []
    if f < SW3: return [WO, MA]
    if f < SW4: return [MA, DO]
    if f < SW5: return [WO]
    return [WO, MA, PB_, PR_]
for f in list(range(1, END + 1, 4)) + [END]:
    fc_ = scene_faces(f)
    if not fc_: e = 0.0
    else:
        fs(f); d_ = min((CAM.matrix_world.translation - eyes(ch, f)).length for ch in fc_)
        e = max(0.02, min(2.0, 2.0 * (d_ / 0.9) ** 2))
    cl.energy = e; cl.keyframe_insert("energy", frame=f)
set_interp(cl, 'LINEAR')

# ================================================================== set visibility (keyed hide_render + hide_viewport)
RINK_R = [(1, SW1 - 1), (SW2, SW3 - 1), (SW5, END)]
SETS = {"RINK": RINK_R, "MACRO": [(SW1, SW2 - 1)], "CLINIC": [(SW3, SW4 - 1)], "HOME": [(SW4, SW5 - 1)]}
for cn, rg in SETS.items():
    for o in bpy.data.collections[cn].all_objects:
        if o.name.startswith(("Icon",)): continue
        if o.type in ('MESH', 'CURVE', 'LIGHT', 'EMPTY'): vis_ranges(o, rg)
WO.vis([(1, SW1 - 1), (SW2, SW3 - 1), (SW4, END)])
MA.vis([(1, SW1 - 1), (SW2, SW4 - 1), (SW5, END)])
DO.vis([(SW3, SW4 - 1)])
for nm in ("PlayerBlue", "PlayerRed"):
    rg_ = [(1, 175), (SW5, END)] if nm == "PlayerBlue" else [(SW5, END)]
    C[nm].vis(rg_)
    for s in "LR":
        for o_ in (O["Blade_%s_%s" % (nm, s)], O["BladeHolder_%s_%s" % (nm, s)]): vis_ranges(o_, rg_)
for nm in ("SpecA", "SpecB", "SpecC"): C[nm].vis(RINK_R)
for o_ in [PH_W] + list(PH_W.children): vis_ranges(o_, [(1, SW1 - 1), (SW2, SW3 - 1), (SW4, SW5 - 1)])
for o_ in [PH_M] + list(PH_M.children): vis_ranges(o_, [(SW3, SW4 - 1)])
for o_ in [CHQ] + list(CHQ.children): vis_ranges(o_, [(SW5, END)])
vis_ranges(MOLE, [(1, SW1 - 1), (SW2, SWAP_BAND - 1)])
for o_ in [BAND] + list(BAND.children): vis_ranges(o_, [(SWAP_BAND, SW4 - 1), (SW5, END)])
for o_ in [DS] + list(DS.children): vis_ranges(o_, [(SW3, SW4 - 1)])
for nm in ("X_CellShape", "ConfettiPiece"): vis_ranges(O[nm], [])
vis_ranges(O["Confetti"], [(SW5, END)])

for nm_, rg_ in VISR.items(): vis_apply(O[nm_], rg_)
log("vis keyed", len(VISR))
log("quat flips fixed", sum(quat_continuity(c.o) for c in C.values()))
# ================================================================== VO, output
sc.frame_start, sc.frame_end = 1, END
if not sc.sequence_editor: sc.sequence_editor_create()
se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
strips.new_sound("VO", VO, 1, 1)
sc.render.filepath = "//render/FanCancer_v012_####.png"; sc.render.image_settings.file_format = 'PNG'
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
sc.frame_set(1)
open(os.path.join(os.path.dirname(OUT), "animate_log.txt"), "w").write("\n".join(LOG))
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("ANIM_DONE", OUT)
