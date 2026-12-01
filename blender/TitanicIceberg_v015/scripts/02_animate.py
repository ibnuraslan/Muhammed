"""TitanicIceberg v015 stage B: the ONE camera, the acting, the night replay, the effects, the VO.
blender -b a.blend --python 02_animate.py -- <vo.mp3> <out.blend>
Built to the client's VO from the start (v014 recording, frames 1-1464). Word starts (s -> frame = 1 + round(s*60)):
  took a photo 0.00 (1) | and claimed ... sank the Titanic 1.48 (90) | You see, it had a streak 4.62 (278), red 5.98 (360)
  and his ship was passing 8.16 (491) | where the Titanic had gone down 10.52 (632) | When the film was developed 13.54 (813)
  experts studied it closely 15.02 (902) | The red streak matched 16.84 (1011) | which means this could be 20.42 (1226)
Scene changes inside the one move:
  f80-112   whip from the steward to the berg; push in; macro along the smear; fly back over the debris to him (f600)
  f650-690  whip to the berg again while the day turns to night (the replay of the night before); the liner scrapes the spur
  f807      push into the fresh red smear -> the same smear on the print in the developer tray (SWAP1), pull back to him
  f902-965  out through the darkroom door into the office: the experts over the mounted print
  f1011     along the liner model's red band to the enlargement on the easel; push into the print -> the live berg (SWAP2)
"""
import bpy, sys, math, random, os, json
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
VO, OUT = args[0], args[1]
random.seed(35)
END = 1464
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
sc = bpy.context.scene
DZ = 6.0; X0 = 5000.0
SPUR_Y = sc["SPUR_Y"]; LANE_Y = sc["LANE_Y"]; LIN_BOW = sc["LIN_BOW"]
RAIL_TOP = DZ + 1.05
RAIL_Y = O["SHIP_RailCap"].data.splines[0].points[0].co.y if False else None
from_build = {k: sc[k] for k in sc.keys()}
CAM_BACK_Y = sc["CAM_BACK_Y"]; CAM_TOP_Z = sc["CAM_TOP_Z"]; CAM_HALF_X = sc["CAM_HALF_X"]
CAMP = O["PROP_BellowsCamera"]
RAIL_Y = CAMP.location.y - 0.02
DESK_TOP = sc["DESK_TOP"]; DESK_Y = sc["DESK_Y"]; DESK_X = sc["DESK_X"]
BENCH_TOP = 0.92; BENCH_FRONT = -0.45
SWAP1, SWAP2 = 818, 1292
BERG_OBJ = O["BERG_Ice"]
def centre(o):
    M = o.matrix_world; vs = o.data.vertices
    return sum((M @ v.co for v in vs), Vector()) / len(vs)

# ================================================================== rigs
class Actor:
    def __init__(self, name):
        self.rig = O[name]; self.name = name
        self.ct = make_human_ctrl(self.rig); add_hand_limits(self.rig)
        for pb in self.rig.pose.bones: pb.rotation_mode = 'QUATERNION'
        for s in "LR":
            lo = self.rig.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
        self.h = Human(self.ct); self._hs = None
        self.body = O[name + ".body"]
        self.yaw = 0.0
    def R(self, v):   # rotate a local (rest-facing -Y) vector by the current yaw
        return Matrix.Rotation(math.radians(self.yaw), 3, 'Z') @ Vector(v)
    def stand(self, f, pos, yaw=0.0, flex=2.0, side=0.0, dz=0.0, feet=0.12):
        self.yaw = yaw; pos = Vector(pos)
        self.h.key_root(f, Vector((pos.x, pos.y, pos.z + self.h.root_head.z - 0.012 + dz)), yaw=yaw, flex=flex, side=side)
        for s, sg in (("L", 1), ("R", -1)):
            a = self.ct.BN["foot." + s].head_local
            tgt = pos + self.R((sg * feet, 0.0, 0.0)); tgt.z = pos.z + a.z
            M = Matrix.Translation(tgt) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Translation(-a) @ self.ct.rest("IK_foot." + s)
            self.ct.key_world("IK_foot." + s, f, M)
            self.pole(s, f, tgt + self.R((sg * 0.05, -0.8, 0.45)), "knee")
    def pole(self, s, f, target, kind="elbow"):
        n = ("Pole_elbow." if kind == "elbow" else "Pole_knee.") + s; pb = self.ct.PB[n]
        pb.location = self.ct.rest(n).to_3x3().inverted() @ (Vector(target) - self.ct.BN[n].head_local)
        pb.keyframe_insert("location", frame=f, group=n)
    def spine(self, f, flex=0.0, twist=0.0, side=0.0):
        for n, w in Human.SPINE_W.items():
            self.ct.key_rot(n, f, [("X", flex * w), ("Y", side * w), ("Z", twist * w)])
    def head_signs(self):
        if self._hs: return self._hs
        rig = self.rig; pb = rig.pose.bones["head"]; q0 = pb.rotation_quaternion.copy(); upd()
        e0 = Wh(rig, "eye.L"); out = {}
        for ax, i in (("X", 0), ("Z", 2)):
            pb.rotation_quaternion = Quaternion(Vector([1 if k == i else 0 for k in range(3)]), math.radians(10)); upd()
            out[ax] = Wh(rig, "eye.L") - e0; pb.rotation_quaternion = q0; upd()
        self._hs = (1 if out["X"].z < 0 else -1, 1 if out["Z"].x > 0 else -1)
        return self._hs
    def head(self, f, yaw, pitch, roll=0.0):
        """yaw +: toward his own left; pitch +: look down"""
        sx, sz = self.head_signs()
        for n, w in (("neck01", 0.25), ("neck02", 0.25), ("neck03", 0.2), ("head", 0.3)):
            self.ct.key_rot(n, f, [("X", sx * pitch * w), ("Y", roll * w), ("Z", sz * yaw * w)])
    def palm(self, s, f, point, normal, fdir, pose="relaxed", pole=None, skin=0.012):
        place_hand(self.rig, s, f, Vector(point), Vector(normal), Vector(fdir), skin=skin)
        apply_pose(self.rig, s, pose, f)
        if pole is not None: self.pole(s, f, pole)
    def shoulder(self, s, f):
        fs(f); return Wh(self.rig, "upperarm01." + s)

STW = Actor("Steward"); EXA = Actor("ExpertA"); EXB = Actor("ExpertB")
ACT = (STW, EXA, EXB)

# ================================================================== the steward
P_DECK = Vector((-0.55, RAIL_Y + 0.46, DZ))   # rail lean: beside the camera, never over it
P_DARK = Vector((X0 - 0.15, BENCH_FRONT + 0.43, 0.0))
TELE = 700                                   # off camera (the camera is on the night berg), he moves to the darkroom
def spline_keys(actor, keys, fn, step=6):
    for f in list(range(keys[0][0], keys[-1][0] + 1, step)) + [keys[-1][0]]:
        fn(f)
# body (root/feet/spine): deck lean over the camera -> straighten -> (off) -> lean on the rail looking down -> darkroom lean
DECK_FLEX = pchip([(1, 4.0), (16, 5.0), (30, 8.0), (44, 8.0), (62, 4.0), (110, 4.0), (300, 4.0), (560, 6.0), (600, 8.0), (640, 7.0), (655, 5.0), (TELE - 1, 5.0)])
P_DECK1 = Vector((0.0, RAIL_Y + 0.56, DZ))
for f in list(range(1, TELE, 6)) + [TELE - 1]:
    STW.stand(f, P_DECK1 if f < 330 else P_DECK, 0.0, flex=DECK_FLEX(f) * 0.35, side=0.4 * math.sin(f / 70.0))
    STW.spine(f, flex=DECK_FLEX(f) * 0.65 + 0.8 * math.sin(2 * math.pi * f / 210), twist=pchip([(1, 0), (60, 0), (90, 4), (TELE, 0)])(f))
DARK_FLEX = pchip([(TELE, 18.0), (860, 19.0), (885, 9.0), (END, 8.0)])
for f in list(range(TELE, END + 1, 6)) + [END]:
    STW.stand(f, P_DARK, 0.0, flex=DARK_FLEX(f) * 0.35, side=0.3 * math.sin(f / 60.0))
    STW.spine(f, flex=DARK_FLEX(f) * 0.65 + 0.8 * math.sin(2 * math.pi * f / 200))
# head: down into the finder, up to the berg, (off), down over the rail at the debris, up toward the berg; darkroom down at the tray
HEADK = [(1, -4, 2), (16, -3, 4), (30, 0, 24), (42, 0, 26), (52, 2, 12), (64, 6, -2), (100, 8, -3), (300, 0, 0), (560, 0, 24), (600, -4, 30), (628, 4, 26),
         (645, 8, 2), (TELE - 1, 8, 0), (TELE, 0, 12), (865, 2, 14), (884, -4, 2), (905, -8, 0), (END, -6, 2)]
hy = pchip([(f, y) for f, y, p in HEADK if f < TELE]); hp = pchip([(f, p) for f, y, p in HEADK if f < TELE])
hy2 = pchip([(f, y) for f, y, p in HEADK if f >= TELE]); hp2 = pchip([(f, p) for f, y, p in HEADK if f >= TELE])
for f in list(range(1, END + 1, 4)) + [TELE - 1, END]:
    if f < TELE: STW.head(f, hy(f), hp(f))
    else: STW.head(f, hy2(f), hp2(f))
for f, sm, br, jaw, sq in ((1, 0.0, 0.2, 0.0, 0.25), (40, 0.0, 0.1, 0.0, 0.35), (50, 0.25, 0.6, 0.1, 0.0), (90, 0.35, 0.4, 0.05, 0.0),
                           (560, 0.0, -0.2, 0.0, 0.1), (610, -0.25, -0.5, 0.1, 0.2), (640, -0.1, 0.5, 0.15, 0.0), (TELE - 1, 0.0, 0.3, 0.05, 0.0),
                           (TELE, 0.0, 0.0, 0.0, 0.2), (850, 0.0, 0.2, 0.0, 0.25), (880, 0.45, 0.7, 0.15, 0.0), (END, 0.5, 0.4, 0.05, 0.0)):
    key_face(STW.rig, f, smile=sm, brow=br, jaw=jaw, squint=sq)
blinks(STW.rig, [12, 70, 588, 636, 852, 878, 896])
saccades(STW.ct, 46, 120, every=30, amp=(1.0, 2.0), seed=3)
saccades(STW.ct, 600, 660, every=24, amp=(1.0, 2.0), seed=4)
saccades(STW.ct, 820, 960, every=28, amp=(1.0, 1.5), seed=5)
# hands. Deck: L palm on the camera's left side, R palm on its top (presses the button at f38-44); R moves to the rail cap at f50-66;
# for the rail look (f560+) the L hand moves from the camera to the rail cap too. Darkroom: both on the bench front edge.
cx = CAMP.location.x
CAM_SIDE_L = Vector((cx + CAM_HALF_X + 0.004, CAMP.location.y + 0.07, RAIL_TOP + 0.10))
upd(); _cb = [CAMP.matrix_world @ Vector(c_) for c_ in CAMP.bound_box]
CAM_SIDE_R = Vector((min(p_.x for p_ in _cb) - 0.012, CAMP.location.y + 0.07, RAIL_TOP + 0.10))
CAM_SIDE_L = Vector((max(p_.x for p_ in _cb) + 0.012, CAMP.location.y + 0.07, RAIL_TOP + 0.10))
log("camera prop x range", round(min(p_.x for p_ in _cb), 3), round(max(p_.x for p_ in _cb), 3))
CAM_TOP_R = Vector((cx - 0.05, CAMP.location.y + 0.10, CAM_TOP_Z))
RAIL_R = Vector((-0.86, RAIL_Y + 0.11, RAIL_TOP)); RAIL_L = Vector((-0.28, RAIL_Y + 0.11, RAIL_TOP))
def elbow_pole(actor, s, f):
    sx = 1 if s == "L" else -1
    sh = actor.shoulder(s, f)
    return sh + actor.R((sx * 0.45, 0.35, -0.45))
def hold(actor, s, f, point, normal, fdir, pose="relaxed", skin=0.012):
    actor.palm(s, f, point, normal, fdir, pose=pose, pole=elbow_pole(actor, s, f), skin=skin)
def hang(actor, s, f, fwd=0.07, out=0.075, drop=0.53):
    """relaxed arm hanging by the side, elbow slightly bent, hand clear of the hip (no contact)"""
    sx = 1 if s == "L" else -1
    sh = actor.shoulder(s, f)
    wr = sh + actor.R((sx * out, -fwd, -drop))
    actor.h.key_hand(s, f, wr, actor.R((sx * 0.08, -0.25, -1.0)), actor.R((-sx, 0.0, 0.0)), pole=sh + actor.R((sx * 0.25, 0.45, -0.25)))
    apply_pose(actor.rig, s, "relaxed", f)
for f in (1, 20, 36, 50, 300):
    hang(STW, "L", f, fwd=0.09, out=0.07)
for f in (1, 20, 36, 50):
    hold(STW, "R", f, CAM_SIDE_R, (1, 0, 0), (0, -1, -0.25), pose="flat_palm", skin=0.03)
for f in (70, 110, 300):
    hold(STW, "R", f, CAM_SIDE_R, (1, 0, 0), (0, -1, -0.25), pose="flat_palm", skin=0.03)
for f in (340, 560, 600, 628, 650, TELE - 1):
    hang(STW, "R", f, fwd=0.07 + 0.02 * ((f // 20) % 2))
for f in (340, 560, 600, 628, 650, TELE - 1):
    hang(STW, "L", f, fwd=0.08 - 0.02 * ((f // 20) % 2))
BENCH_L = Vector((X0 - 0.15 + 0.30, BENCH_FRONT - 0.07, BENCH_TOP)); BENCH_R = Vector((X0 - 0.15 - 0.30, BENCH_FRONT - 0.07, BENCH_TOP))
for f in (TELE, 860, 890, END):
    hang(STW, "L", f, fwd=0.12, out=0.07)
    hang(STW, "R", f, fwd=0.12, out=0.07)

# ================================================================== the experts (office), from f700 (the office is only seen f930-1011)
MOUNT = O["OF_Mount"]; MC = centre(MOUNT)
P_A = Vector((MC.x - 0.10, DESK_Y[1] + 0.34, 0.0))
P_B = Vector((DESK_X[1] + 0.36, MC.y + 0.30, 0.0))
A_FLEX = pchip([(1, 14.0), (960, 15.0), (985, 11.0), (1011, 10.0), (END, 10.0)])
for f in list(range(1, END + 1, 6)) + [END]:
    EXA.stand(f, P_A, 0.0, flex=A_FLEX(f) * 0.35, side=0.3 * math.sin(f / 50.0))
    EXA.spine(f, flex=A_FLEX(f) * 0.65 + 0.8 * math.sin(2 * math.pi * f / 190))
    EXB.stand(f, P_B, -70.0, flex=4.0, side=0.3 * math.sin(f / 55.0 + 1))
    EXB.spine(f, flex=7.0 + 0.8 * math.sin(2 * math.pi * f / 230), twist=pchip([(1, 0), (960, 0), (980, -6), (END, -6)])(f))
for f, y, p in ((1, 0, 34), (950, 0, 34), (975, -6, 30), (990, -16, 12), (1005, -10, 20), (END, -10, 20)):
    EXA.head(f, y, p)
for f, y, p in ((1, -8, 26), (960, -8, 26), (985, -4, 30), (1000, 14, 8), (END, 14, 8)):
    EXB.head(f, y, p)
for f, sm, br, jaw, sq in ((1, 0.0, -0.3, 0.0, 0.35), (975, 0.0, -0.4, 0.0, 0.4), (992, 0.25, 0.6, 0.15, 0.0), (END, 0.3, 0.5, 0.1, 0.0)):
    key_face(EXA.rig, f, smile=sm, brow=br, jaw=jaw, squint=sq)
for f, sm, br, jaw, sq in ((1, 0.1, 0.2, 0.0, 0.1), (985, 0.1, 0.5, 0.1, 0.0), (1000, 0.45, 0.6, 0.12, 0.0), (END, 0.45, 0.5, 0.1, 0.0)):
    key_face(EXB.rig, f, smile=sm, brow=br, jaw=jaw, squint=sq)
blinks(EXA.rig, [940, 996]); blinks(EXB.rig, [955, 1004])
saccades(EXA.ct, 930, 1011, every=26, amp=(1.0, 1.5), seed=6); saccades(EXB.ct, 930, 1011, every=30, amp=(1.0, 1.5), seed=7)
for f in (1, 960, 990, END):
    hang(EXA, "L", f, fwd=0.08, out=0.08)
    hang(EXA, "R", f, fwd=0.08, out=0.08)
# B: left hand on the desk corner; right hand points at the streak on the print (fingertip 25 cm above it, never touching)
STREAK = MC + Vector((0.0, 0.03, 0.004))
for f in (1, 960, 990, END):
    hang(EXB, "R", f, fwd=0.06, out=0.09)
fs(970)
def point_at(f, reach):
    sh = EXB.shoulder("L", f)
    d = (STREAK + Vector((0, 0, 0.25)) - sh); dist = d.length; d.normalize()
    p = sh + d * min(reach, dist - 0.12)
    hold(EXB, "L", f, p, Vector((0, 0, -1)), d, pose="point" if reach > 0.3 else "relaxed")
fs(1); hang_b = EXB.shoulder("L", 1) + EXB.R((0.06, -0.10, -0.52))
for f in (1, 965):
    hold(EXB, "L", f, hang_b, EXB.R((-1, 0, 0)), Vector((0, 0, -1)))
for f, r in ((985, 0.42), (1011, 0.44), (END, 0.44)):
    point_at(f, r)

# ================================================================== the liner's hull profile (ray-measured, local coords) and the contact plan
LIN = O["LINER_Titanic"]
upd(); dgl = bpy.context.evaluated_depsgraph_get(); el = LIN.evaluated_get(dgl); mel = el.to_mesh()
LB = BVHTree.FromPolygons([v.co.copy() for v in mel.vertices], [p.vertices[:] for p in mel.polygons]); el.to_mesh_clear()
def half_beam(xl, z):
    h_ = LB.ray_cast(Vector((xl, -80.0, z)), Vector((0, 1, 0)), 200.0)
    return -h_[0].y if h_[0] else 0.0
prof = [(d, max(half_beam(LIN_BOW - d, z) for z in (0.3, 1.2, 2.2))) for d in range(0, 200, 2)]
HB = max(hb for d, hb in prof)
D_FULL = min(d for d, hb in prof if hb > HB - 0.12)
HB_UP = max(half_beam(LIN_BOW - d, z) for d in range(0, 270, 3) for z in (4, 6, 9, 13, 18, 24))
log("liner max half-beam (waterline)", round(HB, 2), "full beam", D_FULL, "m behind the bow; max half-beam above 3.5 m", round(HB_UP, 2))
LANE_Y = SPUR_Y + 0.10 + HB
# the berg above the waterline shelf leans away from the decks (>= 0.6 m clear of the widest deck edge)
lim_up = LANE_Y - HB_UP - 0.6
for v in BERG_OBJ.data.vertices:
    if v.co.z > 2.6:
        lim = min(SPUR_Y - 0.15, lim_up - 0.15 * max(0.0, v.co.z - 3.5))
        if v.co.z < 3.5: lim = SPUR_Y - 0.15 - (SPUR_Y - lim_up) * (v.co.z - 2.6) / 0.9
        if v.co.y > lim: v.co.y = lim - (v.co.y - lim) * 0.1
BERG_OBJ.data.update()
SPD = 1.2
BOW_AT_TIP = 706                                # the camera crosses the lane at ~f696, 30 m ahead of the bow
CONTACT0 = BOW_AT_TIP + int(round(D_FULL / SPD))   # full-beam contact (sparks, paint)
log("bow at the tip f", BOW_AT_TIP, "contact from f", CONTACT0)

# ================================================================== camera (ONE object; keys: frame, location, yaw deg, pitch deg, lens)
CAM = O["CAM_Film"]; PC = O["CAM_Photo"]; BERG = O["BERG_Ice"]
def aim(loc, tgt):
    d = Vector(tgt) - Vector(loc)
    return math.degrees(math.atan2(d.y, d.x)), math.degrees(math.atan2(d.z, d.to_2d().length))
def bvh_of(obj):
    upd(); dg = bpy.context.evaluated_depsgraph_get(); e = obj.evaluated_get(dg); me = e.to_mesh(); Mw = obj.matrix_world
    b = BVHTree.FromPolygons([Mw @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return b
BB = bvh_of(BERG)
def berg_hit(o, d):
    h = BB.ray_cast(Vector(o), Vector(d).normalized(), 500.0); return h
# --- deck: him at the camera, the name board beside him
fs(20); face = Wh(STW.rig, "head") + Vector((0, -0.02, 0.06))
K1 = []
for f, loc, tgt, lens in ((1, (0.30, RAIL_Y - 2.65, DZ + 1.50), (-0.26, RAIL_Y + 0.30, DZ + 1.18), 32.0),
                          (60, (0.22, RAIL_Y - 2.50, DZ + 1.52), (-0.25, RAIL_Y + 0.30, DZ + 1.20), 32.0),
                          (92, (0.22, RAIL_Y - 2.45, DZ + 1.52), (-0.27, RAIL_Y + 0.30, DZ + 1.20), 32.0)):
    y, p = aim(loc, tgt); K1.append((f, Vector(loc), y, p, lens))
# whip to the berg (yaw 90 -> -90 via 0: across the hull and the open sea), then the push to the spur
tgt_b = Vector((0.0, -128.0, 9.0))
K1.append((106, Vector((1.6, RAIL_Y - 3.4, DZ - 0.8)), 8.0, -4.0, 30.0))
loc = Vector((2.2, RAIL_Y - 4.5, DZ + 2.0)); y, p = aim(loc, tgt_b); K1.append((119, loc, -90.0 + (y + 90.0), p, 40.0))
# the push ends at the spur front with the smear starting at frame centre
hit = berg_hit((-6.0, -90.0, 1.8), (0, -1, 0))
s0 = hit[0] if hit[0] else Vector((-6.0, SPUR_Y - 1.0, 1.8))
loc = Vector((s0.x - 1.0, s0.y + 16.0, 3.0)); y, p = aim(loc, s0 + Vector((1.5, 0, 0.2))); K1.append((250, loc, y, p, 32.0))
# --- macro along the smear (3 m off the ice, eye at 1.9 m, lens 35)
mac = []
for f, x in ((278, -11.0), (340, -4.0), (400, 3.0), (450, 8.0)):
    h_ = berg_hit((x, -95.0, 1.8), (0, -1, 0))
    sp = h_[0] if h_[0] else Vector((x, SPUR_Y, 1.8))
    n = h_[1].copy() if h_[0] else Vector((0, 1, 0)); n.z = 0; n.normalize()
    loc = sp + n * 28.0 + Vector((-4.0, 0, 0)); loc.z = 1.8; y, p = aim(loc, sp + Vector((2.5, 0, 3.2)))
    K1.append((f, loc, y, p, 32.0)); mac.append((f, sp))
# --- fly back over the debris to him at the rail (he looks down at the debris)
loc = Vector((10.0, SPUR_Y + 34.0, 6.0)); y, p = aim(loc, (0.0, 10.0, 4.0)); K1.append((464, loc, y, p, 30.0))
loc = Vector((8.0, -60.0, 6.0)); y, p = aim(loc, (0.0, 10.0, 3.0)); K1.append((532, loc, y, p, 30.0))
loc = Vector((4.0, -17.0, 2.6)); y, p = aim(loc, (0.0, 10.4, 1.2)); K1.append((562, loc, y, p, 26.0))
loc = Vector((2.0, -5.0, 2.4)); y, p = aim(loc, (0.0, 10.4, 2.6)); K1.append((596, loc, y, p, 26.0))
D_LOC = Vector((0.2, RAIL_Y - 5.6, DZ + 0.9)); D_TGT = Vector((-0.45, RAIL_Y + 0.5, DZ + 1.20))
y, p = aim(D_LOC, D_TGT); K1.append((630, D_LOC, y, p, 34.0))
loc = D_LOC + Vector((-0.2, 0.6, 0.1)); y, p = aim(loc, D_TGT + Vector((0, 0, 0.1))); K1.append((650, loc, y, p, 34.0))
# --- whip to the night berg (yaw ~90 -> -90 via 0) while the day turns to night; fly round to the gap beside the spur
# a short look up into the sky (f663-673, 0.17 s) while the day turns to night: the ship/liner/paint switches happen there
K1.append((661, D_LOC + Vector((0.8, -1.0, 1.0)), 30.0, 40.0, 26.0))
K1.append((669, Vector((6.0, -6.0, 9.0)), -30.0, 38.0, 26.0))
loc = Vector((14.0, -18.0, 11.0)); y, p = aim(loc, (0, -125, 6)); K1.append((684, loc, y, p, 30.0))
NIGHT_LOC = Vector((44.0, SPUR_Y - 8.5, 4.6))
# the smear point on the spur's +X flank (seen from the gap), for the final push
fl = berg_hit((40.0, SPUR_Y - 2.6, 1.8), (-1, 0, 0))
FLANK = fl[0] if fl[0] else Vector((8.0, SPUR_Y - 2.6, 1.8)); FN = fl[1].copy() if fl[0] else Vector((1, 0, 0)); FN.z = 0; FN.normalize()
log("flank smear point", tuple(round(c, 2) for c in FLANK), "normal", tuple(round(c, 2) for c in FN))
tipx = max(((v.co.x, v.co.y) for v in BERG.data.vertices if 0.3 < v.co.z < 3.0), key=lambda t: t[1])[0]
TIP = Vector((tipx, SPUR_Y, 1.6))
loc = Vector((40.0, SPUR_Y - 15.0, 7.0)); y, p = aim(loc, TIP); K1.append((706, loc, y, p, 30.0))
y, p = aim(NIGHT_LOC, TIP + Vector((-4, 0, 1))); K1.append((728, NIGHT_LOC, y, p, 30.0))
loc = NIGHT_LOC + Vector((-3.0, 0.6, 0.3)); y, p = aim(loc, TIP + Vector((2, -1, 1))); K1.append((778, loc, y, p, 30.0))
# the last night look: grazing along the freshly painted cliff foot, the hull sliding past on the right
_yl = SPUR_Y - 0.9
_h = berg_hit((80.0, _yl, 1.5), (-1, 0, 0)); _hx = _h[0].x if _h[0] else 16.0
_h2 = berg_hit((80.0, SPUR_Y - 1.8, 1.6), (-1, 0, 0)); _hx2 = _h2[0].x if _h2[0] else _hx
CLOSE = Vector((max(_hx, _hx2) + 4.5, SPUR_Y - 1.8, 1.7)); C_TGT = Vector((_hx - 7.0, SPUR_Y - 0.3, 1.4))
loc = NIGHT_LOC + Vector((-4.5, 0.5, 0.4)); y, p = aim(loc, TIP + Vector((2, -1, 1.2))); K1.append((800, loc, y, p, 30.0))
CLOSE = NIGHT_LOC + Vector((-6.5, 0.6, 0.5)); y, p = aim(CLOSE, TIP + Vector((1.5, -0.5, 1.2))); K1.append((SWAP1 - 1, CLOSE, y, p, 32.0))
log("night close camera", tuple(round(c, 2) for c in CLOSE), "berg flank x", round(_hx, 2))
# yaw continuity for the whips: 90 -> -90 must pass through 0 (decreasing), not through 180
def unwrap(keys):
    out = []; prev = None
    for k in keys:
        f, l, y, p, ln = k
        if prev is not None:
            while y - prev > 180: y -= 360
            while y - prev < -180: y += 360
        out.append((f, l, y, p, ln)); prev = y
    return out
K1 = unwrap(K1)
log("cam yaw keys seg1", [(k[0], round(k[2], 1)) for k in K1])
# the streak's place in the photograph (CAM_Photo is VERTICAL-fit, 3:4 print)
fs(40)
_sp = berg_hit((1.0, -95.0, 1.75), (0, -1, 0))[0] or TIP
_vf = 2 * math.atan(12.0 / PC.data.lens); _lc = PC.matrix_world.inverted() @ _sp
V_S = 0.5 + (_lc.y / -_lc.z) / (2 * math.tan(_vf / 2)); U_S = 0.5 + (_lc.x / -_lc.z) / (2 * math.tan(_vf / 2) * 0.75)
# --- SWAP1: the print in the developer tray (image top toward +Y), the camera 10 cm above it, looking down toward +Y
PT = O["DR_PrintInTray"]
_lc = sum((v.co for v in PT.data.vertices), Vector()) / len(PT.data.vertices)
PT.data.transform(Matrix.Translation(_lc) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation(-_lc)); PT.data.update(); upd()
pt = centre(PT)
log('tray print centre', tuple(round(c, 3) for c in pt))
fs(SWAP1)
K2 = []
STK_T = pt + Vector(((U_S - 0.5) * 0.24, (V_S - 0.5) * 0.32, 0.0))
loc = STK_T + Vector((0.0, -0.10, 0.34)); K2.append((SWAP1, loc, 90.0, -74.0, 30.0))
loc = pt + Vector((0.0, -0.10, 0.62)); K2.append((834, loc, 90.0, -86.0, 24.0))
K2.append((840, Vector((pt.x + 0.05, -1.00, 1.45)), 25.0, -45.0, 24.0))
K2.append((845, Vector((X0 - 0.05, -1.05, 1.38)), 55.0, -6.0, 23.0))
fs(846); face = Wh(STW.rig, "head") + Vector((0, 0, 0.02))
DR_CAM = Vector((X0 - 0.12, -1.08, 1.33))
y, p = aim(DR_CAM, face); K2.append((852, DR_CAM, y, p, 22.0))
K2.append((870, DR_CAM + Vector((0.04, 0.01, 0.02)), y, p + 1.0, 22.0))
fs(895); face2 = Wh(STW.rig, "head") + Vector((0, 0, 0.05))
y, p = aim(DR_CAM + Vector((0.1, 0.02, 0.04)), face2); K2.append((900, DR_CAM + Vector((0.1, 0.02, 0.04)), y, p, 22.0))
# out through the door (y -0.65, z 1.45) into the office, turning to face the experts (+Y)
K2.append((916, Vector((X0 + 0.85, -0.75, 1.45)), 0.0, -2.0, 22.0))
K2.append((928, Vector((X0 + 1.65, -0.65, 1.45)), 0.0, -3.0, 22.0))
K2.append((942, Vector((X0 + 2.9, -1.1, 1.50)), 45.0, -16.0, 22.0))
fs(975); fa = Wh(EXA.rig, "head"); fb = Wh(EXB.rig, "head")
mid = (fa + fb) / 2 * 0.5 + (MC + Vector((0, 0, 0.05))) * 0.5
OF_CAM = Vector(((P_A.x + P_B.x) / 2 + 0.05, MC.y - 2.35, 1.60))
mid = Vector(((fa.x + fb.x) / 2, (fa.y + fb.y) / 2 * 0.5 + MC.y * 0.5, (fa.z + fb.z) / 2 * 0.6 + MC.z * 0.4))
y, p = aim(OF_CAM, mid); K2.append((962, OF_CAM, y, p, 20.0))
y, p = aim(OF_CAM + Vector((-0.08, 0.40, -0.06)), mid); K2.append((1006, OF_CAM + Vector((-0.08, 0.40, -0.06)), y, p, 20.0))
# --- along the model's red band to the enlargement at its bow end
MODEL = O["OF_LinerModel"]; EZ = O["OF_Easel"]; BIG = O["OF_PrintBig"]
band_z = sc["MODEL_BAND_Z"]
ms = MODEL.scale.x; mx0 = MODEL.location.x; my = MODEL.location.y
side_y = my - LANE_Y * 0 - (sc["LANE_Y"] - SPUR_Y) * ms - 0.0     # starboard side of the model (half-beam scaled)
side_y = my - (LANE_Y - SPUR_Y) * ms
K2.append((1024, Vector((mx0 - 1.75, my + 0.30, 1.32)), -20.0, -14.0, 26.0))
K2.append((1040, Vector((mx0 - 1.05, side_y - 0.22, band_z + 0.06)), 7.0, -2.0, 28.0))
K2.append((1090, Vector((mx0 - 0.60, side_y - 0.16, band_z)), 5.0, 0.0, 28.0))
K2.append((1150, Vector((mx0 - 0.05, side_y - 0.14, band_z)), 3.0, 0.0, 28.0))
K2.append((1205, Vector((mx0 + 0.55, side_y - 0.13, band_z)), 1.5, 0.0, 28.0))
# the enlargement: its centre height puts the streak at the band height (the streak's height in the photo, from the photo camera)
from bpy_extras.object_utils import world_to_camera_view
fs(40)
sm_pt = berg_hit((1.0, -95.0, 1.75), (0, -1, 0))[0] or TIP
uvw = world_to_camera_view(sc, PC, sm_pt)
# CAM_Photo is VERTICAL-fit 3:4: the print shows the full height; v from world_to_camera_view uses the scene aspect, so recompute
vfov = 2 * math.atan(12.0 / PC.data.lens)
loc_c = PC.matrix_world.inverted() @ sm_pt
v_frac = 0.5 + (loc_c.y / -loc_c.z) / (2 * math.tan(vfov / 2))
u_frac = 0.5 + (loc_c.x / -loc_c.z) / (2 * math.tan(vfov / 2) * 0.75)
EZ_H = 0.96
zc = band_z + (0.5 - v_frac) * EZ_H
EZ.location.z = zc - 1.40
log("streak in photo u,v", round(u_frac, 3), round(v_frac, 3), "easel centre z", round(zc, 3), "band z", round(band_z, 3))
upd()
bc = centre(BIG)
d_fill = (EZ_H / 2) / math.tan(vfov / 2)
SW2 = Vector((bc.x - d_fill, bc.y, bc.z))
K2.append((1245, Vector((mx0 + 0.95, side_y - 0.10, band_z + 0.02)), 0.5, 0.0, 28.0))
K2.append((SWAP2 - 1, SW2, 0.0, 0.0, PC.data.lens))
K2 = unwrap(K2)
# --- SWAP2: the photographer's view (same vertical field) -> push out and drift round the berg in the mist
pl = PC.location.copy(); pdir = PC.matrix_world.to_3x3() @ Vector((0, 0, -1))
py_, pp_ = math.degrees(math.atan2(pdir.y, pdir.x)), math.degrees(math.asin(pdir.z))
K3 = [(SWAP2, pl, py_, pp_, PC.data.lens)]
for f, loc, ln in ((1335, (-10.0, -22.0, 8.0), 28.0), (1395, (-60.0, -50.0, 10.0), 26.0), (END, (-130.0, -112.0, 13.0), 24.0)):
    y, p = aim(loc, (0.0, -132.0, 10.0)); K3.append((f, Vector(loc), y, p, ln))
K3 = unwrap(K3)
if K3[0][2] - K3[1][2] > 180: pass
CAM.rotation_mode = 'XYZ'
def key_seg(K, f0, f1):
    fx = pchip([(k[0], k[1].x) for k in K]); fy = pchip([(k[0], k[1].y) for k in K]); fz = pchip([(k[0], k[1].z) for k in K])
    fyaw = pchip([(k[0], k[2]) for k in K]); fp = pchip([(k[0], k[3]) for k in K]); fl = pchip([(k[0], k[4]) for k in K])
    for f in range(f0, f1 + 1):
        CAM.location = (fx(f), fy(f), fz(f))
        CAM.rotation_euler = (math.radians(90 + fp(f)), 0.0, math.radians(fyaw(f) - 90))
        CAM.data.lens = fl(f)
        CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_euler", frame=f); CAM.data.keyframe_insert("lens", frame=f)
key_seg(K1, 1, SWAP1 - 1); key_seg(K2, SWAP1, SWAP2 - 1); key_seg(K3, SWAP2, END)
set_interp(CAM, 'LINEAR'); set_interp(CAM.data, 'LINEAR')
# max rotation per frame (whip limit 60 deg/frame)
mx_rot = 0; prev = None
for f in range(1, END + 1):
    if f in (SWAP1, SWAP2): prev = None
    fs(f); q = CAM.matrix_world.to_quaternion()
    if prev is not None: a_ = math.degrees(prev.rotation_difference(q).angle); mx_rot = max(mx_rot, min(a_, 360 - a_))
    prev = q
log("max camera rotation deg/frame", round(mx_rot, 2))

# ================================================================== day / night, visibility
w = sc.world; nt = w.node_tree; dn = nt.nodes["DAYNIGHT"]
SUN, MOON = O["SUN_Dawn"], O["SUN_Moon"]
def kv(sock, f, v):
    sock.default_value = v; sock.keyframe_insert("default_value", frame=f)
for f, v in ((1, 0.0), (654, 0.0), (676, 1.0), (SWAP1 - 1, 1.0), (SWAP1, 0.0), (END, 0.0)):
    kv(dn.inputs["Fac"], f, v)
for f, v in ((1, 4.2), (656, 4.2), (680, 0.0), (SWAP1 - 1, 0.0), (SWAP1, 4.2), (END, 4.2)):
    SUN.data.energy = v; SUN.data.keyframe_insert("energy", frame=f)
for f, v in ((1, 0.0), (654, 0.0), (676, 1.8), (SWAP1 - 1, 1.8), (SWAP1, 0.0), (END, 0.0)):
    MOON.data.energy = v; MOON.data.keyframe_insert("energy", frame=f)
for f, v in ((1, 0.0), (654, 0.0), (676, 0.9), (808, 0.9), (SWAP1 - 1, 4.5), (SWAP1, 4.0), (SWAP1 + 9, 0.0), (END, 0.0)):   # the spark glow flashes up and clears in the darkroom
    sc.view_settings.exposure = v; sc.view_settings.keyframe_insert("exposure", frame=f)
MOONM = bpy.data.materials.new("M_Moon"); MOONM.use_nodes = True; mn = MOONM.node_tree
for n_ in list(mn.nodes):
    if n_.type != 'OUTPUT_MATERIAL': mn.nodes.remove(n_)
em_ = mn.nodes.new("ShaderNodeEmission"); em_.inputs["Color"].default_value = (1.0, 0.96, 0.85, 1); em_.inputs["Strength"].default_value = 6.0
tr_ = mn.nodes.new("ShaderNodeBsdfTransparent"); mx_ = mn.nodes.new("ShaderNodeMixShader"); mx_.name = "MOONMIX"
mn.links.new(tr_.outputs[0], mx_.inputs[1]); mn.links.new(em_.outputs[0], mx_.inputs[2]); mn.links.new(mx_.outputs[0], mn.nodes["Material Output"].inputs["Surface"])
bpy.ops.mesh.primitive_uv_sphere_add(radius=18.0, location=(0, 0, 0)); MO = bpy.context.active_object; MO.name = "FX_Moon"
MO.data.materials.append(MOONM); MO.visible_shadow = False
for o_ in list(MO.users_collection): o_.objects.unlink(MO)
bpy.data.collections["SEA"].objects.link(MO)
md_ = Vector((math.cos(math.radians(-10)) * math.cos(math.radians(36)), math.sin(math.radians(-10)) * math.cos(math.radians(36)), math.sin(math.radians(36))))
MO.location = Vector((6.0, -6.0, 9.0)) + md_ * 900.0
for f, v in ((1, 0.0), (654, 0.0), (676, 1.0), (SWAP1 - 1, 1.0), (SWAP1, 0.0), (END, 0.0)): kv(mx_.inputs["Fac"], f, v)
set_interp(MOONM.node_tree, 'LINEAR')
set_interp(w.node_tree, 'LINEAR'); set_interp(SUN.data, 'LINEAR'); set_interp(MOON.data, 'LINEAR')
for f, v in ((SWAP1 - 1, 0.0), (SWAP1, 1.0)): pass
# the ship, the steward's deck and the debris: on until the night whip has turned away, off for the replay, on again for the
# darkroom-office (unseen) and off from SWAP2 (the photographer's view looks away from the ship)
ship_objs = [o for o in bpy.data.collections["SHIP"].all_objects if o.type in ('MESH', 'CURVE')]
for o in ship_objs:
    vis(o, 1, True); vis(o, 665, False); vis(o, SWAP1, True); vis(o, SWAP2, False)
for o in (LIN, O["FX_SparkEmitter"]):
    vis(o, 1, False); vis(o, 665, True); vis(o, SWAP1, False)
MIST = O["FX_Mist"]; bpy.data.objects.remove(MIST, do_unlink=True)
# the smear: full by day; wiped at the darkest frame of the whip (the berg is off frame), painted on by the scrape
for f, v in ((1, 1.0), (664, 1.0), (665, 0.0), (CONTACT0, 0.0), (CONTACT0 + 40, 1.0), (END, 1.0)):
    BERG["reveal"] = v; BERG.keyframe_insert('["reveal"]', frame=f)
set_interp(BERG, 'LINEAR')
fc_ = [fc for fc in iter_fcurves(BERG.animation_data.action) if "reveal" in fc.data_path][0]
for kp in fc_.keyframe_points:
    if int(kp.co.x) in (664,): kp.interpolation = 'CONSTANT'

# ================================================================== the liner: 1.2 m/frame, starboard side 10 cm off the spur tip
for f in (665, SWAP1 - 1):
    LIN.location = (TIP.x - LIN_BOW + SPD * (f - BOW_AT_TIP), LANE_Y, 0.0); LIN.keyframe_insert("location", frame=f)
set_interp(LIN, 'LINEAR')
LBW = bvh_of(LIN)
def tip_gap(f):
    fs(f); LBW_ = bvh_of(LIN); h_ = LBW_.ray_cast(Vector((TIP.x, SPUR_Y - 3.0, 1.2)), Vector((0, 1, 0)), 50.0)
    return (h_[0].y - SPUR_Y) if h_[0] else 99.0
log("tip gaps (frame, m)", [(f, round(tip_gap(f), 3)) for f in range(CONTACT0 - 16, SWAP1, 10)])
# sparks at the tip, ice chunks breaking off the flank, splash rings where they land
EMI = O["FX_SparkEmitter"]; EMI.location = TIP + Vector((0.4, 0.05, 0.0))
pst = EMI.particle_systems[0].settings; pst.normal_factor = 1.5; pst.object_align_factor = (12.0, 0.0, 5.0)
pst.frame_start = CONTACT0; pst.frame_end = SWAP1 - 1
chunks = [O["FX_Chunk%d" % i] for i in range(9)]; rings = [O["FX_Splash%d" % i] for i in range(9)]
rnd = random.Random(9)
for i, (ch, rg) in enumerate(zip(chunks, rings)):
    f0 = CONTACT0 + 4 + i * 6
    z0 = rnd.uniform(2.5, 6.0); yy = SPUR_Y - rnd.uniform(1.5, 5.0)
    h_ = berg_hit((40.0, yy, z0), (-1, 0, 0))
    st = (h_[0] + Vector((0.5, 0.0, 0.0))) if h_[0] else Vector((6.0, yy, z0))
    land = st + Vector((rnd.uniform(1.0, 2.0), rnd.uniform(-0.3, 0.3), 0)); land.z = 0.05
    land.y = min(land.y, SPUR_Y - 0.9)
    T = 22
    ch.rotation_mode = 'XYZ'
    for k in range(T + 1):
        u = k / T; P = st.lerp(land, u); P.z = st.z + (land.z - st.z) * u * u
        ch.location = P; ch.rotation_euler = (u * 3.0, u * 2.0, u * 1.2)
        ch.keyframe_insert("location", frame=f0 + k); ch.keyframe_insert("rotation_euler", frame=f0 + k)
    for k in range(1, 4):
        ch.location = land + Vector((0.4 * k, 0, -0.05 * k)); ch.keyframe_insert("location", frame=f0 + T + 12 * k)
    vis(ch, 1, False); vis(ch, f0, True); vis(ch, SWAP1, False)
    rg.location = land; rg.scale = (0.2, 0.2, 0.4); rg.keyframe_insert("scale", frame=f0 + T)
    rg.scale = (2.2, 2.2, 0.25); rg.keyframe_insert("scale", frame=f0 + T + 24)
    vis(rg, 1, False)

# ================================================================== debris: floating ON the measured sea surface, bobbing, drifting
SEA = O["SEA_Ocean"]
deb = [o for o in bpy.data.collections["SHIP"].objects if o.name.startswith("DEB_")]
homes = [(-7.0, 8.6), (-3.2, 6.0), (2.4, 8.8), (5.8, 4.5), (9.5, 7.4), (-10.5, 3.2), (1.0, 2.2), (-5.5, 0.5), (7.5, 0.8), (13.0, 4.0),
         (-14.0, 7.0), (4.0, 6.8), (-2.0, -3.0), (3.5, -6.5), (8.0, -10.0), (-6.5, -8.0), (1.0, -12.0), (11.0, -4.0), (-1.0, -16.0),
         (6.0, -20.0), (-4.0, -24.0), (2.5, 4.0)]
rest = {}
for o, (x, y) in zip(deb, homes):
    k = o["kind"]; o.rotation_mode = 'XYZ'
    bb = [Vector(c) for c in o.bound_box]; zmin = min(v.z for v in bb); zmax = max(v.z for v in bb)
    if k == "chair": rot = (math.radians(166), 0, rnd.uniform(0, 6.28)); dz = 0.16
    elif k == "crate": rot = (0, 0, rnd.uniform(0, 6.28)); dz = -0.62 * (zmax - zmin)
    elif k == "buoy": rot = (math.radians(-90), 0, 0); dz = -0.04
    else: rot = (0, 0, rnd.uniform(0, 6.28)); dz = -0.025
    rest[o.name] = (Vector((x, y, 0)), rot, dz, rnd.uniform(0, 6.28))
kd_frames = list(range(1, 700, 8)) + [699]
for f in kd_frames:
    fs(f); dg = bpy.context.evaluated_depsgraph_get(); e = SEA.evaluated_get(dg); me = e.to_mesh(); Mw = SEA.matrix_world
    pts = [(Mw @ v.co) for v in me.vertices]
    kd = KDTree(len(pts))
    for i, p_ in enumerate(pts):
        if abs(p_.x) < 40 and -30 < p_.y < 15: kd.insert((p_.x, p_.y, 0), i)
        else: kd.insert((p_.x + 1e4, p_.y, 0), i)
    kd.balance()
    for o in deb:
        home, rot, dz, ph = rest[o.name]
        P = home + Vector((0.006 * f, 0.0, 0.0))
        near = kd.find_n((P.x, P.y, 0), 4)
        zs = sum(pts[i].z for _, i, _ in near) / len(near)
        o.location = (P.x, P.y, zs + dz)
        o.rotation_euler = (rot[0] + math.radians(4) * math.sin(f / 23 + ph), rot[1] + math.radians(4) * math.cos(f / 29 + ph), rot[2] + 0.0008 * f)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
    e.to_mesh_clear()
log("debris keyed", len(deb), "frames", len(kd_frames))

# ================================================================== the print develops in the tray (f807 faint -> f880 full)
dv = O["DR_PrintInTray"].data.materials[0].node_tree.nodes["DEVELOP"].inputs["Factor"]
for f, v in ((1, 0.1), (SWAP1, 0.6), (840, 0.9), (856, 1.0), (END, 1.0)): kv(dv, f, v)
set_interp(O["DR_PrintInTray"].data.materials[0].node_tree, 'LINEAR')

# ================================================================== quaternion continuity, VO, save
for a in ACT: quat_continuity(a.rig)
se = sc.sequence_editor_create()
coll = se.strips if hasattr(se, "strips") else se.sequences
snd = coll.new_sound("VO", VO, 1, 1)
bpy.ops.sound.pack() if False else None
for s_ in bpy.data.sounds: s_.pack()
sc.frame_set(1)
json.dump(LOG, open(os.path.join(os.path.dirname(OUT), "animate_log.json"), "w"), indent=1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("ANIM_DONE", OUT)
