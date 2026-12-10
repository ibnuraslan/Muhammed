"""SneezeSpine v001 stage B: staging, acting, props, effects (keyed in time order), then 02c_camera.py (the ONE camera,
the light transitions, the VO). blender -b a.blend --python 02_animate.py -- <timing.json> <out.blend> [vo.mp3]
Every beat is keyed from the frames in timing.json (T), so a VO retime re-runs this script with new beat frames:
character actions play at 1x and holds stretch (never time-stretched animation).
Scene changes happen while a light fills the frame; Nora relocates only while the camera cannot see her."""
import bpy, bmesh, sys, math, random, json, os
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
_Wfn = W
exec(open(HERE + "/lib_build.py").read())
W = _Wfn
args = sys.argv[sys.argv.index("--") + 1:]
T = json.load(open(args[0])); OUT = args[1]; VO = args[2] if len(args) > 2 else None
END = T["END"]
random.seed(12)
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
NORA, SURG = O["Nora"], O["Surgeon"]
NB = O["Nora.body"]; SBODY = O["Surgeon.body"]
for o in O:
    for m in getattr(o, "modifiers", []):
        if m.type == 'SUBSURF': m.show_viewport = False
SX, OX, BX, PY = 100.0, -60.0, 60.0, 200.0
sc.frame_start, sc.frame_end = 1, END

# ================================================================== rigs
CTRL = {}
for r in (NORA, SURG):
    CTRL[r.name] = make_human_ctrl(r)
    add_hand_limits(r)
    for pb in r.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":
        lo = r.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
NC, SC_ = CTRL["Nora"], CTRL["Surgeon"]
HN, HS = Human(NC), Human(SC_)
HUM = {"Nora": HN, "Surgeon": HS}
exec(open(HERE + "/lib_story.py").read())

def rigid(H, pos, yaw=0.0, flex=0.0, side=0.0):
    Rw = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(flex), 3, 'X') @ Matrix.Rotation(math.radians(side), 3, 'Y')
    return Matrix.Translation(Vector(pos)) @ Rw.to_4x4() @ Matrix.Translation(-H.root_head)
def rest_pt(rig, bone): return rig.data.bones[bone].head_local.copy()
def ik_feet_rigid(ctrl, f, M, dk=0.0, knee_pole=None):
    """feet IK targets carried rigidly with the body (lying): dk pulls the feet toward the pelvis (knees bend)"""
    for s in "LR":
        n = "IK_foot." + s
        off = Matrix.Translation((0, 0, dk))
        ctrl.key_world(n, f, M @ off @ ctrl.rest(n))
        kn = rest_pt(ctrl.o, "lowerleg01." + s)
        key_pole(ctrl, s, f, M @ (kn + Vector((0, -0.6, 0.0))) if knee_pole is None else knee_pole, kind="knee")
def rig_vis(rig, f, show):
    for o in [rig] + [c for c in rig.children]:
        vis(o, f, show)
EYE = lambda rig, f: (fs(f), (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2)[1]

# body-local hand placement: W, d, n given in the rest frame of the rig and carried by M
def key_hand_local(H, s, f, M, Wl, dl, nl, pole_l=None):
    R3 = M.to_3x3()
    H.key_hand(s, f, M @ Vector(Wl), R3 @ Vector(dl), R3 @ Vector(nl), pole=(M @ Vector(pole_l)) if pole_l is not None else None)

# ================================================================== timing (frames)
B = T["beats"]            # beat starts: b1..b7
WD = T["words"]           # named word frames
X1, X2, X3, X4, X5, X6 = T["X"]     # light transitions (scene changes)
log("timing", B, X1, X2, X3, X4, X5, X6, END)

# ================================================================== NORA: LIVING ROOM (f1..X1, X2..X3)
P0 = Vector((0.15, 1.58, 0.0))
SOFA = O["LIV_Sofa"]
def ray_obj(o, p, d=Vector((0, 0, -1)), dist=5.0):
    b = world_bvh(o); return b.ray_cast(Vector(p), Vector(d), dist)
hit = ray_obj(SOFA, (0.15, 2.20, 2.0)); SEAT_Z = hit[0].z if hit[0] is not None else 0.45
hitf = ray_obj(SOFA, (0.15, 1.0, 0.30), Vector((0, 1, 0))); SEAT_FRONT = hitf[0].y if hitf[0] is not None else 1.92
log("sofa seat z", round(SEAT_Z, 3), "front y", round(SEAT_FRONT, 3))
ANK = {s: rest_pt(NORA, "foot." + s) for s in "LR"}
def feet_split(f, pos, yaw=0.0, fwd_l=0.17, back_r=0.12, width=0.10):
    fw = yaw_dir(yaw); lf = Vector((-fw.y, fw.x, 0))
    pts = {"L": Vector(pos) + lf * width + fw * fwd_l + Vector((0, 0, ANK["L"].z)),
           "R": Vector(pos) - lf * width - fw * back_r + Vector((0, 0, ANK["R"].z))}
    plant_feet(NC, f, pts, yaw)
    return pts
def stand_root(f, pos, yaw=0.0, flex=0.0, side=0.0, dz=0.0):
    HN.key_root(f, Vector((pos.x, pos.y, HN.root_head.z - 0.02 + dz)), yaw=yaw, flex=flex, side=side)

# lower-back pain hand (R): palm on the back beside the spine, fingers pointing down and in
def back_hand(f, M, press=0.0):
    # the classic back-pain hold: palm on the right side of the lower back at the waist, fingers toward the spine
    R3 = M.to_3x3()
    place_hand(NORA, "R", f, M @ Vector((-0.095, 0.118 + press, 1.00)), (R3 @ Vector((-0.15, 1.0, 0.0))).normalized(),
               (R3 @ Vector((0.80, 0.0, -0.60))).normalized(), skin=0.024)
    key_pole(NC, "R", f, M @ Vector((-0.50, 0.35, 1.02)))
    apply_pose(NORA, "R", "relaxed", f)
def hang_local(s, f, M, swing=0.0, out=0.0, pose="relaxed"):
    sg = 1 if s == "L" else -1
    key_hand_local(HN, s, f, M, (sg * (0.215 + out), -0.04 - swing, 0.80 + abs(swing) * 0.3), (sg * 0.10, -0.15 - swing, -1.0), (-sg, 0.0, 0.0),
                   pole_l=(sg * 0.35, 0.35, 1.0))
    apply_pose(NORA, s, pose, f)

# --- the sneeze (slow motion until WD["sneeze_end"]), then the pain jolt and the freeze
f0 = 1
SN = WD["sneeze_snap"]            # head fully snapped forward
JOLT = WD["jolt"]                 # the disc goes: pain jolt
for f, flex, side, dz, hp, swing in ((f0, 7, 1, -0.012, 9, 0.05), (SN, 20, 2, -0.035, 26, 0.10), (SN + 22, 14, 1, -0.025, 16, 0.06),
                                     (JOLT - 14, 6, 0, -0.010, 4, 0.03), (JOLT, -5, -3, 0.005, -6, 0.0), (JOLT + 10, -3, -2, 0.0, -4, 0.0)):
    stand_root(f, P0 + Vector((0, -0.02 if f >= SN else 0.0, 0)), flex=flex * 0.35, side=side, dz=dz)
    key_spine(NC, f, flex=flex, twist=0.0, side=side * 0.5)
    key_head(NC, f, 0.0, hp)
    feet_split(f, P0)
    M = rigid(HN, (P0.x, P0.y, HN.root_head.z - 0.02 + dz), flex=flex * 0.35, side=side)
    if f < JOLT:
        hang_local("L", f, M, swing=swing); hang_local("R", f, M, swing=swing * 0.8)
# pre-snap anticipation already happened before frame 1: eyes squeezed and mouth open at f1
key_face(NORA, f0, smile=0.0, jaw=0.55, brow=-0.6, squint=1.0)
eyes_closed(NORA, f0 - 8, SN + 30, ramp=6)
key_face(NORA, SN, smile=-0.2, jaw=0.25, brow=-0.8, squint=1.0)
key_face(NORA, SN + 34, smile=0.0, jaw=0.05, brow=-0.2, squint=0.2)
key_face(NORA, JOLT - 6, smile=0.0, jaw=0.05, brow=0.0, squint=0.0)
key_face(NORA, JOLT + 4, smile=-0.5, jaw=0.45, brow=1.0, squint=0.0)          # shock: eyes wide, mouth open
key_face(NORA, JOLT + 30, smile=-0.6, jaw=0.30, brow=-0.7, squint=0.6)       # pain
# the hand goes to the lower back (R); the L arm stiffens slightly out (balance)
MJ = rigid(HN, (P0.x, P0.y - 0.02, HN.root_head.z - 0.015), flex=-1.0, side=-2)
hang_local("R", JOLT, MJ, swing=0.02); hang_local("L", JOLT, MJ, swing=0.0)
back_hand(JOLT + 16, MJ, press=0.01); back_hand(JOLT + 24, MJ)
hang_local("L", JOLT + 14, MJ, out=0.05, pose="open_alarm")
# frozen in pain to X1 and while the camera is on the spine island; trembling + breathing
for f in range(JOLT + 24, X2 + 34, 12):
    k = (f // 12) % 2
    stand_root(f, P0 + Vector((0, -0.02, 0)), flex=-0.5 + 0.6 * k, side=-2, dz=0.0 - 0.003 * k)
    key_spine(NC, f, flex=-3 + 1.2 * k, side=-1.0); key_head(NC, f, 0.8 * k, -4 + 1.5 * k)
    feet_split(f, P0)
    Mf = rigid(HN, (P0.x, P0.y - 0.02, HN.root_head.z - 0.02 - 0.003 * k), flex=-0.5 + 0.6 * k, side=-2)
    back_hand(f, Mf); hang_local("L", f, Mf, out=0.05, pose="open_alarm")
key_face(NORA, X2, smile=-0.7, jaw=0.25, brow=-1.0, squint=0.9)
# x-ray rupture (director round 3): the camera cuts between her spine and her face, so she acts through it
for f, sm, jw, br, sq in ((X1, -0.5, 0.12, -0.6, 0.6), (WD["ruptured"] + 14, -0.9, 0.35, -1.0, 1.0), (WD["trapped"] + 10, -0.6, 0.15, -0.9, 0.8),
                          (WD["trapped"] + 60, -0.95, 0.40, -1.0, 1.0), (WD["trapped"] + 110, -0.7, 0.20, -1.0, 0.9)):
    key_face(NORA, f, smile=sm, jaw=jw, brow=br, squint=sq)
blinks(NORA, [JOLT + 60, X2 + 50])

# --- B2: the knees buckle, one step back, she drops onto the sofa (seat at the front edge), rocks in pain
BK = X2 + 34                     # buckle starts
SIT = WD["lost_move"]             # seat lands
SEAT_P = Vector((0.15, SEAT_FRONT + 0.20, SEAT_Z))
for f, py, z, flex, hp in ((BK, P0.y - 0.02, HN.root_head.z - 0.02, 2, -2), (BK + 18, P0.y + 0.03, HN.root_head.z - 0.09, 14, 10),
                           (BK + 36, P0.y + 0.12, HN.root_head.z - 0.16, 18, 12)):
    HN.key_root(f, Vector((P0.x, py, z)), flex=flex * 0.4, side=-2)
    key_spine(NC, f, flex=flex, side=-1); key_head(NC, f, 0, hp)
FEET_SEAT = {s: Vector((P0.x + (0.11 if s == "L" else -0.11), SEAT_FRONT - 0.30, ANK[s].z)) for s in "LR"}
feet_split(BK, P0); feet_split(BK + 10, P0)
# R foot steps back first, then the L foot
plant_feet(NC, BK + 30, {"L": feet_split(BK + 10, P0)["L"], "R": FEET_SEAT["R"]}, 0.0)
plant_feet(NC, BK + 44, FEET_SEAT, 0.0)
for f in range(BK, BK + 50, 6):
    Mf = rigid(HN, (P0.x, P0.y, HN.root_head.z - 0.05), flex=3, side=-2); back_hand(f, Mf)
hang_local("L", BK, MJ, out=0.08, swing=-0.10, pose="open_alarm"); hang_local("L", BK + 30, MJ, out=0.16, swing=-0.16, pose="open_alarm")
# the drop onto the seat (a soft bounce)
for f, z, flex in ((SIT - 8, SEAT_P.z + 0.22, 18), (SIT, SEAT_P.z + 0.155, 22), (SIT + 6, SEAT_P.z + 0.165, 20), (SIT + 14, SEAT_P.z + 0.16, 21)):
    HN.key_root(f, Vector((SEAT_P.x, SEAT_P.y, z)), flex=flex * 0.5, side=-1)
    key_spine(NC, f, flex=flex, side=-1); key_head(NC, f, 0, 4)
    plant_feet(NC, f, FEET_SEAT, 0.0)
def seated_M(f, flex=21.0, z=None):
    return rigid(HN, (SEAT_P.x, SEAT_P.y, z if z is not None else SEAT_P.z + 0.16), flex=flex * 0.5, side=-1)
def knee_hand(f, M):
    # L hand rests on the top of the L knee (palm down, fingers forward), from the seated body frame
    fs(f); kn = Wh(NORA, "lowerleg01.L"); hp_ = Wh(NORA, "upperleg01.L")
    top = hp_.lerp(kn, 0.92) + Vector((0.035, 0, 0.085))       # on the top of the left knee, outer side (never between the thighs)
    surface_hand(NC, "L", f, top, ((kn - hp_).normalized() + Vector((0.25, 0, 0))).normalized(), pose="relaxed", normal=(0, 0, -1), skin=0.03)
    key_pole(NC, "L", f, Wh(NORA, "upperarm01.L") + Vector((0.45, 0.25, -0.30)))
for f in range(SIT - 8, SIT + 20, 4):
    back_hand(f, seated_M(f, flex=20))
fs(SIT + 8); knee_hand(SIT + 8, None)
# rocking + breathing in extreme pain until X3
for i, f in enumerate(list(range(SIT + 20, X3 - 1, 16)) + [X3 - 1]):
    ph = math.sin(i * 0.9)
    fl = 22 + 8 * ph
    HN.key_root(f, Vector((SEAT_P.x, SEAT_P.y, SEAT_P.z + 0.16)), flex=fl * 0.5, side=-1)
    key_spine(NC, f, flex=fl, side=-1.0, twist=1.5 * ph); key_head(NC, f, 2 * ph, 2 - 6 * ph)
    plant_feet(NC, f, FEET_SEAT, 0.0)
    back_hand(f, seated_M(f, flex=fl)); knee_hand(f, None)
key_face(NORA, SIT - 4, smile=-0.6, jaw=0.6, brow=-1.0, squint=0.9)
key_face(NORA, SIT + 30, smile=-0.8, jaw=0.15, brow=-1.0, squint=1.0)
key_face(NORA, WD["extreme_pain"], smile=-0.9, jaw=0.55, brow=-1.0, squint=1.0)
key_face(NORA, WD["extreme_pain"] + 40, smile=-0.8, jaw=0.20, brow=-1.0, squint=0.8)
blinks(NORA, [SIT + 70, WD["extreme_pain"] + 60])

def M_now(f):
    fs(f); return (NORA.matrix_world @ NORA.pose.bones["root"].matrix) @ NORA.data.bones["root"].matrix_local.inverted()
for f in range(JOLT + 24, X3 - 1, 6):
    back_hand(f, M_now(f))

# ================================================================== NORA: OR (X3..X4) lying under the drape
OR_TOP = sc["OR_TOP"]
LIE_OR = Vector((OX - 0.78 + 0.64, 0.0, OR_TOP + 0.105))
def lying(f, pos, twist=0.0, head=(0.0, 0.0), dk=0.04, roll=0.0):
    M = rigid(HN, pos, yaw=90.0, flex=-90.0, side=roll)
    HN.key_root(f, Vector(pos), yaw=90.0, flex=-90.0, side=roll)
    pil = 14.0 if "LIE_BED" in globals() and (Vector(pos) - LIE_BED).length < 0.01 else (10.0 if (Vector(pos) - LIE_OR).length < 0.01 else 0.0)   # head up on the pillow
    key_spine(NC, f, flex=pil * 0.3, twist=twist); key_head(NC, f, head[0], head[1] + pil)
    ik_feet_rigid(NC, f, M, dk=dk)
    return M
def arms_lying_sides(f, M):
    for s, sg in (("L", 1), ("R", -1)):
        key_hand_local(HN, s, f, M, (sg * 0.22, 0.02, 0.83), (sg * 0.05, -0.05, -1.0), (-sg, 0, 0), pole_l=(sg * 0.35, 0.3, 1.0))
        apply_pose(NORA, s, "relaxed", f)
for f in list(range(X3, X4 - 1, 30)) + [X4 - 1]:
    M = lying(f, LIE_OR, head=(0, -6))
    arms_lying_sides(f, M)
key_face(NORA, X3, smile=0.0, jaw=0.0, brow=0.0, squint=0.0)
eyes_closed(NORA, X3 - 2, X4 + 2, ramp=2)
key_face(NORA, WD["nothing"], smile=0.0, jaw=0.0, brow=0.0, squint=0.0)
key_face(NORA, WD["nothing"] + 20, smile=-0.5, jaw=0.08, brow=-1.0, squint=0.6)       # winces in her sleep
key_head(NC, WD["nothing"] + 10, 0, 4); key_head(NC, WD["nothing"] + 30, 10, 6)

# ================================================================== NORA: OR again (X5..X6): the cage surgery, seen as an x-ray through the drape
for f in list(range(X5, X6 - 1, 30)) + [X6 - 1]:
    M = lying(f, LIE_OR, head=(0, -6))
    arms_lying_sides(f, M)
key_face(NORA, X5, smile=0.0, jaw=0.0, brow=-0.2, squint=0.0)
key_face(NORA, WD["damaged"], smile=-0.3, jaw=0.05, brow=-0.6, squint=0.3)
key_face(NORA, WD["relieve"] + 10, smile=0.0, jaw=0.0, brow=0.0, squint=0.0)
key_face(NORA, WD["relieve"] + 60, smile=0.45, jaw=0.02, brow=0.2, squint=0.1)    # the pressure is off: a calm half-smile
eyes_closed(NORA, X5 - 2, X6 + 2, ramp=2)

# ================================================================== NORA: BED (X4..X5)
BED = O["BED_Bed"]
hitb = ray_obj(BED, (BX - 1.35, 0.75, 2.0)); BED_Z = hitb[0].z if hitb[0] is not None else 0.55
PIL_Z = BED_Z + 0.10
log("bed top", round(BED_Z, 3), "pillow", round(PIL_Z, 3))
LIE_BED = Vector((BX - 2.22 + 0.64, 0.75, BED_Z + 0.115))
TOSS = [int(X4 + 30 + i * (WD["in_bed"] - 50 - X4 - 30) / 5) for i in range(6)]   # six tosses spread over the two years
def belly_hands(f, M, lift_r=0.0):
    for s, sg in (("L", 1), ("R", -1)):
        if s == "R" and lift_r > 0: continue
        key_hand_local(HN, s, f, M, (sg * 0.105, -0.205, 1.00 + (0.05 if s == "L" else -0.04)), (-sg * 0.35, -0.05, 0.9), (0, 1, 0),
                       pole_l=(sg * 0.45, 0.25, 1.0))
        apply_pose(NORA, s, "relaxed", f)
keys_bed = [(X4, 0, (0, -4)), (TOSS[0], 12, (28, -2)), (TOSS[1], -12, (-30, -4)), (TOSS[2], 10, (24, -6)), (TOSS[3], -12, (-28, -2)), (TOSS[4], 12, (26, -4)), (TOSS[5], -8, (-20, -4)), (WD["in_bed"], 0, (-6, -8))]
for f, tw, hd_ in keys_bed:
    M = lying(f, LIE_BED, twist=tw, head=hd_, dk=0.05); belly_hands(f, M)
key_face(NORA, X4, smile=-0.3, jaw=0.05, brow=-0.6, squint=0.3)
for f in TOSS: key_face(NORA, f, smile=-0.5, jaw=0.12, brow=-0.9, squint=0.7); key_face(NORA, f + 25, smile=-0.3, jaw=0.05, brow=-0.6, squint=0.4)
blinks(NORA, [X4 + 40, TOSS[1] + 30, WD["in_bed"] + 20])
# the pill: the R hand rises above the chest, palm up, a white pill resting on it; she looks at it; it glows
PK = WD["painkillers"]
M_B = rigid(HN, LIE_BED, yaw=90.0, flex=-90.0)
HAND_UP = (-0.05, -0.24, 1.26)       # rest-frame point above her right chest (the body frame is lying: -Y = up, +Z = head)
def pill_hand(f, M, pt):
    R3 = M.to_3x3()
    place_hand(NORA, "R", f, M @ Vector(pt), (R3 @ Vector((0, -1.0, 0.45))).normalized(), (R3 @ Vector((0.45, -0.1, 0.9))).normalized(), skin=0.012)
    key_pole(NC, "R", f, M @ Vector((-0.45, 0.15, 1.05)))
    apply_pose(NORA, "R", "hold_flat_object", f)
for f, w_ in ((PK - 50, None), (PK - 38, (-0.06, -0.30, 1.05)), (PK - 20, HAND_UP), (PK + 70, HAND_UP), (WD["halluc"] + 10, (-0.05, -0.23, 1.24))):
    M = lying(f, LIE_BED, twist=-3 if w_ else 0, head=(-12, -14) if w_ else (-6, -8), dk=0.05)
    if w_ is None:
        belly_hands(f, M)
    else:
        belly_hands(f, M, lift_r=1); pill_hand(f, M, w_)
PILL = O["BED_PillHero"]
def palm_center(rig, s, f):
    fs(f); wr = Wh(rig, "wrist." + s); m3 = Wh(rig, "finger3-1." + s); return wr.lerp(m3, 0.62)
fs(PK - 18)
wr_, d_, n_, a_ = hand_frame_world(NORA, "R")
pc = palm_center(NORA, "R", PK - 18)
up_ = (-n_ if (-n_).z > n_.z else n_).normalized()
dd_ = (d_ - up_ * d_.dot(up_)).normalized()
Mp = Matrix.Translation(pc + up_ * 0.017) @ Matrix((up_.cross(dd_), dd_, up_)).transposed().to_4x4()
c_ = PILL.constraints.new('CHILD_OF'); c_.target = NORA; c_.subtarget = "wrist.R"; fs(PK - 18)
c_.inverse_matrix = (NORA.matrix_world @ NORA.pose.bones["wrist.R"].matrix).inverted() @ Mp
PILL.matrix_basis = Matrix.Identity(4)
vis(PILL, 1, False); vis(PILL, PK - 19, False); vis(PILL, PK - 18, True); vis(PILL, X5, False)
MP = PILL.data.materials[0].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f, v in ((1, 0.0), (WD["halluc"] - 40, 0.0), (WD["halluc"] - 10, 0.8), (X5 - 12, 1.6), (X5, 14.0)):
    MP.default_value = v; MP.keyframe_insert("default_value", frame=f)
key_face(NORA, PK - 20, smile=-0.2, jaw=0.05, brow=-0.3, squint=0.2)
key_face(NORA, PK + 40, smile=-0.1, jaw=0.05, brow=0.2, squint=0.0)
# hallucination: eyes wide, slow head roll
HL = WD["halluc"]
for f, hy, hp, br in ((HL - 40, -12, -14, 0.3), (HL, 14, -10, 1.0), (HL + 40, -16, -12, 1.0), (X5 - 1, 10, -8, 1.0)):   # she is on the OR table from X5
    M = lying(f, LIE_BED, twist=4 if hy > 0 else -4, head=(hy, hp), dk=0.05)
    belly_hands(f, M, lift_r=1); pill_hand(f, M, (-0.05, -0.23, 1.24))
    key_face(NORA, f, smile=0.1, jaw=0.35, brow=br, squint=0.0)

# ================================================================== NORA: PARK (X6..END)
WALK0, STOP = X6, WD["terrified"]
PATH0 = Vector((0.0, PY + 4.6, 0)); PATH1 = Vector((0.05, PY + 4.6 - 1.08 * (STOP - WALK0) / 60.0 + 0.35, 0))
def ease_walk(f):
    u = (f - WALK0) / (STOP - WALK0); u = max(0.0, min(1.0, u))
    # constant speed, then a 0.6 s slow-down into the freeze
    k = 0.92
    s_ = u / k * (1 - 0.0) if u < k else 1 - (1 - u) ** 2 / (1 - k) * 0.5 - 0.5 * (1 - k) * 0
    s_ = min(1.0, u if u < k else k + (1 - k) * (1 - (1 - (u - k) / (1 - k)) ** 2))
    return s_
def wpath(f): return PATH0.lerp(PATH1, ease_walk(f))
HN.walk(wpath, lambda f: 0.0, WALK0, STOP, stride=0.72, lift=0.07, bob=0.02, lean=4.0)
_d = 0.0; _prev = wpath(WALK0)
for f in range(WALK0, STOP - 3):
    _p = wpath(f); _d += (_p - _prev).length; _prev = _p
    if (f - WALK0) % 4: continue
    ph = 2 * math.pi * _d / (2 * 0.72)
    for s_, sg in (("L", 1), ("R", -1)):
        hang_hand(NC, s_, f, swing=-0.17 * math.sin(ph) * sg, bend=0.28, out=0.065)
# mid-walk she tests her back: a careful twist left, right, then a relieved grin (director: add life to the park walk)
TT0 = WD["walking"] + 24; TT1 = TT0 + 84
def _tw(f):
    if TT0 <= f <= TT1:
        u = (f - TT0) / (TT1 - TT0); return 17.0 * math.sin(u * 2 * math.pi) * math.sin(u * math.pi)
    return 3 * math.sin(f * 0.17)
for f in sorted(set(list(range(WALK0, STOP, 12)) + list(range(TT0, TT1 + 1, 6)))):
    tw = _tw(f); key_spine(NC, f, flex=2.0, twist=tw); key_head(NC, f, 3 * math.sin(f * 0.05) + 0.9 * tw, -2 - (6 if TT0 <= f <= TT1 else 0))
key_face(NORA, TT0 - 6, smile=0.5, jaw=0.04, brow=0.2, squint=0.1)
key_face(NORA, TT0 + 20, smile=-0.1, jaw=0.06, brow=0.5, squint=0.3)      # careful... will it hurt?
key_face(NORA, TT1 - 10, smile=1.0, jaw=0.16, brow=0.6, squint=0.35)      # it doesn't: big grin
key_face(NORA, TT1 + 40, smile=0.8, jaw=0.08, brow=0.3, squint=0.2)
key_face(NORA, X6, smile=0.8, jaw=0.08, brow=0.3, squint=0.2)
key_face(NORA, WD["sneeze_caused"], smile=0.6, jaw=0.05, brow=0.2, squint=0.1)
blinks(NORA, [X6 + 30, X6 + 110, WD["sneeze_caused"] + 20])
# the seeds pass her face; the nose twitches (head jerks back a little), then the freeze in panic
TW = STOP - 50
key_face(NORA, TW, smile=0.5, jaw=0.05, brow=0.1, squint=0.0)
key_face(NORA, TW + 8, smile=-0.3, jaw=0.18, brow=0.6, squint=0.5)
key_face(NORA, TW + 16, smile=0.2, jaw=0.05, brow=0.2, squint=0.1)
key_face(NORA, STOP - 30, smile=-0.2, jaw=0.22, brow=0.5, squint=0.4)
key_face(NORA, STOP - 6, smile=-0.4, jaw=0.45, brow=0.8, squint=0.85)   # the "ah-" of a sneeze building
key_head(NC, STOP - 30, 0, -6); key_head(NC, STOP - 6, 0, -18)
key_face(NORA, STOP + 4, smile=-0.85, jaw=0.0, brow=1.0, squint=0.0)          # eyes wide, terrified
PSTOP = wpath(STOP)
stand_root(STOP + 2, PSTOP, flex=1.5, dz=-0.012)
key_spine(NC, STOP + 2, flex=-4); key_head(NC, STOP + 2, 0, -8)
# R index finger pressed flat under the nose (palm down, finger across to her left); solved on the evaluated face
FING_UP = STOP + 26
fs(STOP + 2)
_DBN = dom_bones(NB, NORA)
HEAD_VIDX = {i for i, bn in _DBN.items() if bn and bn.startswith(("head", "jaw", "levator", "risorius", "oris", "orbicularis", "nasal", "temporal", "oculi", "cheek", "special"))}
def nose_pt(f):
    eye = EYE(NORA, f); hd = Wh(NORA, "head"); fwd = (eye - hd); fwd.z = 0; fwd.normalize()
    dg = bpy.context.evaluated_depsgraph_get(); e = NB.evaluated_get(dg); me = e.to_mesh()
    best = None
    for v in me.vertices:
        if v.index not in HEAD_VIDX: continue
        p = NB.matrix_world @ v.co
        if not (eye.z - 0.055 < p.z < eye.z - 0.015): continue
        if abs((p - eye).dot(Vector((-fwd.y, fwd.x, 0)))) > 0.02: continue
        d = (p - eye).dot(fwd)
        if best is None or d > best[0]: best = (d, p)
    e.to_mesh_clear()
    tip = best[1]
    return tip, fwd
def tip_w(s_, k): return Wt(NORA, "finger%d-3.%s" % (k, s_))
_SKIN = {}
def skin_dist(p):
    f = sc.frame_current
    if f not in _SKIN: _SKIN.clear(); _SKIN[f] = world_bvh(NB)
    loc, nrm, idx, d = _SKIN[f].find_nearest(p)
    return d if loc is None or (p - loc).dot(nrm) >= 0 else -d
PINCH_LOG = []
def nose_pinch(f):
    """R thumb and index close on the two sides of the nose (the hand below and in front, palm toward the face, fingers up)"""
    tip, fwd = nose_pt(f); lf = Vector((-fwd.y, fwd.x, 0)); up = Vector((0, 0, 1))
    fdir_ = (up * 0.80 - fwd * 0.30 + lf * 0.25).normalized()
    best = None
    for depth, lat in [(d_, l_) for d_ in (0.004, 0.008, 0.012) for l_ in (-0.004, -0.002, 0.0, 0.002, 0.004)]:
        tgt = tip - fwd * depth - up * 0.004 + lf * lat
        for amt in (0.0, 0.08, 0.16, 0.24):
            place_hand(NORA, "R", f, tgt + fwd * 0.055 - up * 0.075 - lf * 0.01, -fwd, fdir_, skin=0.0)
            key_pole(NC, "R", f, Wh(NORA, "upperarm01.R") + up * -0.40 - lf * 0.20 + fwd * 0.25)
            apply_pose(NORA, "R", "relaxed", f); apply_pose(NORA, "R", "pinch", f, amount=amt)
            for _ in range(4):
                fs(f); mid = (tip_w("R", 1) + tip_w("R", 2)) / 2; dlt = tgt - mid
                if dlt.length < 0.0015: break
                Mh = W(NORA, "IK_hand.R").copy(); Mh.translation += dlt; NC.key_world("IK_hand.R", f, Mh)
            fs(f); t1, t2 = tip_w("R", 1), tip_w("R", 2)
            gap = (t1 - t2).length; d1, d2 = skin_dist(t1), skin_dist(t2)
            mid_err = ((t1 + t2) / 2 - tgt).length
            score = abs(d1 - 0.0065) + abs(d2 - 0.0065) + mid_err
            if best is None or score < best[0]: best = (score, amt, gap, d1, d2, mid_err, depth, lat)
    tgt = tip - fwd * best[6] - up * 0.004 + lf * best[7]
    amt = best[1]
    place_hand(NORA, "R", f, tgt + fwd * 0.055 - up * 0.075 - lf * 0.01, -fwd, fdir_, skin=0.0)
    key_pole(NC, "R", f, Wh(NORA, "upperarm01.R") + up * -0.40 - lf * 0.20 + fwd * 0.25)
    apply_pose(NORA, "R", "relaxed", f); apply_pose(NORA, "R", "pinch", f, amount=amt)
    for _ in range(4):
        fs(f); mid = (tip_w("R", 1) + tip_w("R", 2)) / 2; dlt = tgt - mid
        if dlt.length < 0.0015: break
        Mh = W(NORA, "IK_hand.R").copy(); Mh.translation += dlt; NC.key_world("IK_hand.R", f, Mh)
    fs(f); t1, t2 = tip_w("R", 1), tip_w("R", 2)
    log("PINCH", f, "depth_mm", best[6] * 1000, "amt", amt, "gap_mm", round((t1 - t2).length * 1000, 1), "thumb_skin_mm", round(skin_dist(t1) * 1000, 1),
        "index_skin_mm", round(skin_dist(t2) * 1000, 1), "mid_err_mm", round(((t1 + t2) / 2 - tgt).length * 1000, 1))
for f, hold in ((STOP + 2, False), (FING_UP, True), (END + 1, True)):
    stand_root(f, PSTOP, flex=1.5, dz=-0.012); key_spine(NC, f, flex=-4); key_head(NC, f, 0, -8)
    HN.key_foot("L", f, HN.foot_xy("L", PSTOP, 0.0) + Vector((0, -0.12)), 0.0); HN.key_foot("R", f, HN.foot_xy("R", PSTOP, 0.0) + Vector((0, 0.10)), 0.0)
    if hold:
        # the no-hand fallback (director): she freezes, holds her breath, shoulders up, fists clenched at her sides
        key_spine(NC, f, flex=-7); key_head(NC, f, 0, -6)
        hang_hand(NC, "R", f, swing=0.02, out=0.03, pose="power_fist"); hang_hand(NC, "L", f, swing=0.02, out=0.03, pose="power_fist")
    else:
        hang_hand(NC, "R", f, swing=0.05); hang_hand(NC, "L", f, swing=0.03)
def key_fear(rig, f, amt):
    up = Vector((0, 0, 1))
    for s_ in "LR":
        for bn, deg, d_ in (("orbicularis03." + s_, 10, up),):   # upper lids wide open; brows/levator stay with key_face (keying them here too kinked the brow)
            if bn in rig.pose.bones:
                pb = rig.pose.bones[bn]; pb.rotation_quaternion = Quaternion().slerp(nudge_q(rig, bn, d_, deg), amt); pb.keyframe_insert("rotation_quaternion", frame=f)
for f, amt in ((STOP - 2, 0.0), (STOP + 8, 1.0), (END - 30, 1.0), (END - 8, 0.5)):
    key_fear(NORA, f, amt)
# comic hold: tiny trembles, eyes darting, a held breath; a tiny relieved exhale at the end
key_head(NC, STOP + 2, 0, -2); key_head(NC, STOP + 12, 0, -16); key_head(NC, STOP + 26, 0, -10)
for i, f in enumerate(range(FING_UP + 6, END - 20, 7)):
    key_head(NC, f, 7.0 * math.sin(i * 1.3) * (1 if (f - FING_UP) < 70 else 0.35), -10 + 1.5 * math.sin(i * 2.3))
saccades(NC, FING_UP, END - 30, every=26, amp=(4, 9), seed=3)
key_face(NORA, FING_UP, smile=-0.85, jaw=0.0, brow=1.0, squint=0.0)
key_face(NORA, END - 40, smile=-0.7, jaw=0.0, brow=1.0, squint=0.0)
key_face(NORA, END - 10, smile=0.3, jaw=0.08, brow=0.5, squint=0.2)

# ================================================================== SURGEON (OR only)
SP0 = Vector((OX + 0.05, 0.78, 0.0))
def sterile_hands(f, M, lean=0.0):
    for s, sg in (("L", 1), ("R", -1)):
        key_hand_local(HS, s, f, M, (sg * 0.17, -0.27, 1.22), (sg * 0.18, -0.10, 1.0), (0, 1.0, 0), pole_l=(sg * 0.45, 0.3, 0.95))
        apply_pose(SURG, s, "relaxed", f)
for f, fl, hp in ((X3 - 1, 4, 18), (WD["three"], 16, 30), (WD["separate"], 10, 26), (WD["times"], 18, 32), (WD["nothing"], 8, 20), (X4 + 1, 8, 22)):
    HS.key_root(f, Vector((SP0.x, SP0.y, HS.root_head.z - 0.02)), yaw=0.0, flex=fl * 0.4)
    key_spine(SC_, f, flex=fl); key_head(SC_, f, 0, hp)
    plant_feet(SC_, f, {"L": SP0 + Vector((0.12, 0, rest_pt(SURG, "foot.L").z)), "R": SP0 + Vector((-0.12, 0, rest_pt(SURG, "foot.R").z))}, 0.0)
    sterile_hands(f, rigid(HS, (SP0.x, SP0.y, HS.root_head.z - 0.02), flex=fl * 0.4))
key_face(SURG, X3, smile=0.0, jaw=0.0, brow=-0.3, squint=0.2)
key_face(SURG, WD["nothing"] + 10, smile=0.0, jaw=0.0, brow=-0.8, squint=0.4)
blinks(SURG, [X3 + 50, WD["nothing"] + 25])
for f, fl, hp in ((X5, 14, 30), (WD["cage"] - 20, 20, 36), (WD["cage"] + 30, 16, 32), (WD["damaged"], 22, 38), (WD["relieve"], 12, 24), (X6 - 1, 8, 18)):
    HS.key_root(f, Vector((SP0.x, SP0.y, HS.root_head.z - 0.02)), yaw=0.0, flex=fl * 0.4)
    key_spine(SC_, f, flex=fl); key_head(SC_, f, 0, hp)
    plant_feet(SC_, f, {"L": SP0 + Vector((0.12, 0, rest_pt(SURG, "foot.L").z)), "R": SP0 + Vector((-0.12, 0, rest_pt(SURG, "foot.R").z))}, 0.0)
    sterile_hands(f, rigid(HS, (SP0.x, SP0.y, HS.root_head.z - 0.02), flex=fl * 0.4))
key_face(SURG, X5, smile=0.0, jaw=0.0, brow=-0.6, squint=0.4)
key_face(SURG, WD["relieve"] + 20, smile=0.5, jaw=0.0, brow=0.3, squint=0.3)      # behind the mask: the eyes smile
blinks(SURG, [X5 + 60, WD["damaged"] + 40])
rig_vis(SURG, 1, False); rig_vis(SURG, X3, True); rig_vis(SURG, X4, False); rig_vis(SURG, X5, True); rig_vis(SURG, X6, False)

# ================================================================== Nora visibility (one instance on screen)
rig_vis(NORA, 1, True)

exec(open(HERE + "/02b_fx.py").read())
exec(open(HERE + "/02d_xray.py").read())
exec(open(HERE + "/02c_camera.py").read())
for r in (NORA, SURG): quat_continuity(r); quat_continuity(r) if False else None
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
json.dump(LOG, open(OUT + ".log.json", "w"), indent=0)
print("ANIM_OK", OUT)
