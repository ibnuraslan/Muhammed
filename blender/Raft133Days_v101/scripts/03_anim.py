# C23 Raft133Days: animation, props, camera -> Raft133Days_v101_60fps.blend
# blender -b set.blend --python 03_anim.py -- out.blend
import bpy, sys, math, bmesh
from mathutils import Vector, Matrix, Euler, Quaternion
OUT = sys.argv[sys.argv.index("--") + 1]
SCR = "/home/user/Muhammed/blender/Raft133Days_v101/scripts/"
exec(open(SCR + "leo_lib.py").read())
exec(open(SCR + "props_lib.py").read())
D = sc["deck"]
rig = bpy.data.objects["LeoRig"]; body = bpy.data.objects["Leo.body"]
ctl = setup_controls(rig)
for o in bpy.data.objects:
    if o.name.startswith("Icosphere"): o.hide_render = o.hide_viewport = True

# ---------------- Leo placement (local frame: front -Y, deck z=0) ----------------
BASE = Matrix.Translation((0.1, 0, D)) @ Matrix.Rotation(R(90), 4, 'Z')   # Leo faces +X (raft front edge)
KNEEL_DZ = -0.41
def LW(p): return BASE @ Vector(p)
def LD(d): return BASE.to_3x3() @ Vector(d)

def place_rig(f, M=BASE, dz=KNEEL_DZ, lean=0.0, yaw=0.0):
    """root transform of the body in the Leo frame (dz lowers the pelvis, lean tilts forward about the knees)."""
    rig.matrix_world = M @ Matrix.Translation((0, 0, dz))
    key_obj(rig, f)

def feet_kneel(f, M=BASE):
    for s, k in (("L", 1), ("R", -1)):
        key_obj(ctl["foot" + s], f, M @ frame_from((k * 0.13, 0.47, 0.115), (0, 1, -0.15), (0, 0, 1)))
        key_obj(ctl["knee" + s], f, M @ Matrix.Translation((k * 0.15, -0.8, 0.3)))

def elbows(f, l=(0.45, 0.45, 0.55), r=(-0.45, 0.45, 0.55), M=BASE):
    key_obj(ctl["elbowL"], f, M @ Matrix.Translation(l)); key_obj(ctl["elbowR"], f, M @ Matrix.Translation(r))

def hand(s, f, pos, fd, pn, M=BASE):
    key_obj(ctl["hand" + s], f, M @ frame_from(pos, fd, pn))

def spine(f, bend=0.0, twist=0.0, side=0.0, head=(0, 0, 0)):
    for n, w in (("spine05", .3), ("spine04", .25), ("spine03", .2), ("spine02", .15), ("spine01", .1)):
        key_bone_rot(rig, n, f, (bend * w * 2.0, twist * w * 2.0, side * w * 2.0))
    key_bone_rot(rig, "neck01", f, (head[0] * .5, head[1] * .5, head[2] * .5))
    key_bone_rot(rig, "head", f, (head[0] * .5, head[1] * .5, head[2] * .5))

# Pose library (Leo-local coordinates). hand = (wrist pos, fingers dir, palm normal)
POSE = {
  # B1: torch held across the chest by the left fist, right hand pinching the spring at the torch tail
  "torch_hold": dict(L=((0.05, -0.36, 0.80), (-0.55, -0.55, -0.35), (-0.35, 0.2, -0.9)), R=((-0.22, -0.37, 0.82), (0.5, -0.85, -0.1), (0.6, 0.2, -0.75)),
                     cL=(0.95, 0.75), cR=(0.55, 0.85), bend=22, head=(28, 0, 0)),
  "spring_pull": dict(L=((0.05, -0.36, 0.80), (-0.55, -0.55, -0.35), (-0.35, 0.2, -0.9)), R=((-0.29, -0.37, 0.82), (0.15, -0.95, -0.1), (0.6, 0.2, -0.75)),
                     cL=(0.95, 0.75), cR=(0.55, 0.85), bend=22, head=(28, 0, -6)),
  "hook_bend": dict(L=((0.05, -0.36, 0.80), (-0.55, -0.55, -0.35), (-0.35, 0.2, -0.9)), R=((-0.30, -0.36, 0.90), (0.1, -0.7, 0.7), (-0.3, -0.6, 0.2)),
                     cL=(0.95, 0.75), cR=(0.55, 0.85), bend=22, head=(26, 0, -4)),
  "fish_ready": dict(L=((0.16, -0.30, 0.55), (-0.1, -0.5, -0.85), (-1, 0, 0)), R=((-0.14, -0.42, 0.72), (0.1, -0.9, -0.1), (0.9, 0.1, -0.3)),
                     cL=(0.5, 0.3), cR=(0.9, 0.7), bend=18, head=(14, 0, 0)),
  "toss_back": dict(L=((0.16, -0.30, 0.55), (-0.1, -0.5, -0.85), (-1, 0, 0)), R=((-0.28, 0.05, 0.50), (0.0, 0.3, -0.95), (0.9, 0, 0)),
                     cL=(0.5, 0.3), cR=(0.9, 0.7), bend=10, twist=-14, head=(10, 0, 0)),
  "toss_fwd": dict(L=((0.16, -0.30, 0.55), (-0.1, -0.5, -0.85), (-1, 0, 0)), R=((-0.12, -0.62, 0.86), (0.0, -0.95, 0.2), (0.95, 0, -0.1)),
                     cL=(0.5, 0.3), cR=(0.9, 0.7), bend=24, twist=6, head=(8, 0, 0)),
  "pull_a": dict(L=((0.08, -0.62, 0.48), (0, -0.9, -0.4), (-0.95, 0, 0.2)), R=((-0.10, -0.32, 0.62), (0, -0.9, -0.3), (0.95, 0, 0.2)),
                     cL=(0.9, 0.7), cR=(0.9, 0.7), bend=30, head=(20, 0, 0)),
  "pull_b": dict(L=((0.10, -0.30, 0.64), (0, -0.9, -0.3), (-0.95, 0, 0.2)), R=((-0.08, -0.62, 0.48), (0, -0.9, -0.4), (0.95, 0, 0.2)),
                     cL=(0.9, 0.7), cR=(0.9, 0.7), bend=30, head=(20, 0, 0)),
  "haul_back": dict(L=((0.10, -0.30, 0.70), (0, -0.9, -0.2), (-0.95, 0, 0.2)), R=((-0.10, -0.26, 0.66), (0, -0.9, -0.2), (0.95, 0, 0.2)),
                     cL=(0.9, 0.7), cR=(0.9, 0.7), bend=-8, head=(8, 0, 0)),
  "lower_bait": dict(L=((0.16, -0.30, 0.55), (-0.1, -0.5, -0.85), (-1, 0, 0)), R=((-0.10, -0.70, 0.42), (0, -0.6, -0.8), (0.95, 0, 0.2)),
                     cL=(0.5, 0.3), cR=(0.9, 0.7), bend=42, head=(30, 0, 0)),
  "cut": dict(L=((0.20, -0.62, 0.20), (-0.2, -0.5, -0.85), (0, 0, -1)), R=((-0.12, -0.55, 0.30), (0.3, -0.9, -0.2), (0.6, 0.1, -0.8)),
                     cL=(0.25, 0.2), cR=(0.9, 0.7), bend=30, head=(30, 0, 0)),
  "cut2": dict(L=((0.20, -0.62, 0.20), (-0.2, -0.5, -0.85), (0, 0, -1)), R=((-0.02, -0.62, 0.24), (0.3, -0.9, -0.2), (0.6, 0.1, -0.8)),
                     cL=(0.25, 0.2), cR=(0.9, 0.7), bend=32, head=(32, 0, 0)),
  "rest": dict(L=((0.20, -0.18, 0.42), (0, -0.3, -1), (-1, 0, 0)), R=((-0.20, -0.18, 0.42), (0, -0.3, -1), (1, 0, 0)),
                     cL=(0.35, 0.2), cR=(0.35, 0.2), bend=6, head=(6, 0, 0)),
}

def pose(name, f, **over):
    p = dict(POSE[name]); p.update(over)
    hand("L", f, *p["L"]); hand("R", f, *p["R"])
    key_curl(rig, "L", f, *p["cL"]); key_curl(rig, "R", f, *p["cR"])
    spine(f, p.get("bend", 0), p.get("twist", 0), p.get("side", 0), p.get("head", (0, 0, 0)))

# ============ timeline (60 fps) — see TIMING.md ============
place_rig(1); feet_kneel(1); elbows(1)
# B1 1-337: pull the spring out of the torch, straighten, bend into a hook
pose("torch_hold", 1); pose("torch_hold", 30); pose("spring_pull", 150); pose("spring_pull", 200)
pose("hook_bend", 300); pose("hook_bend", 330)
# B2 337-559: toss, bite, pull in the small fish
pose("fish_ready", 370); pose("toss_back", 400); pose("toss_fwd", 428); pose("toss_fwd", 450)
for i, f in enumerate(range(462, 530, 17)): pose("pull_a" if i % 2 == 0 else "pull_b", f)
pose("haul_back", 545)
# B3 559-847: lower the bait fish, tuna strikes, haul it in
pose("lower_bait", 600); pose("lower_bait", 700)
for i, f in enumerate(range(715, 800, 17)): pose("pull_a" if i % 2 == 0 else "pull_b", f)
pose("haul_back", 815); pose("rest", 845)
# B4 847-1189: cut strips, drape them on the line in front
PICK = dict(R=((-0.34, -0.15, 0.14), (0.05, -0.3, -0.95), (0.95, 0, 0)), cR=(0.3, 0.3), bend=34, head=(30, 0, 0))
pose("rest", 846, **PICK); pose("rest", 856, **dict(PICK, cR=(0.9, 0.7)))
for i, f in enumerate(range(870, 970, 25)): pose("cut" if i % 2 == 0 else "cut2", f)
pose("rest", 977, **dict(PICK, cR=(0.9, 0.7))); pose("rest", 982, **PICK)
STRIP_Y = [0.24, 0.37, 0.50, 0.63]          # all on his left (L hand drapes, clear of his head)          # world y of the drape points on the line
TUNA_C = Vector((0.40, 0.0, D + 0.07))         # tuna lying on the deck in front of his knees
def wl(p):   # world -> Leo local
    return Vector((p[1], 0.1 - p[0], p[2] - D))
DRAPE0 = 990
for i, ys in enumerate(STRIP_Y):
    f0 = DRAPE0 + i * 45
    tip = wl((TUNA_C.x + 0.02, ys * 0.5, TUNA_C.z + 0.08))
    pose("rest", f0, L=((tip.x + 0.02, tip.y + 0.12, tip.z + 0.06), (0, -0.55, -0.8), (0, 0.4, -0.9)), cL=(0.55, 0.85), bend=40, head=(28, 0, 0))
    pose("rest", f0 + 8, L=((tip.x + 0.02, tip.y + 0.12, tip.z + 0.06), (0, -0.55, -0.8), (0, 0.4, -0.9)), cL=(0.55, 0.85), bend=40, head=(28, 0, 0))
    lp = wl((0.80, ys, D + 1.34))
    pose("rest", f0 + 28, L=((lp.x, lp.y + 0.09, lp.z - 0.07), (0, -0.6, 0.8), (0, -0.8, -0.6)), cL=(0.55, 0.85), bend=8, head=(-18, 0, 0))
    pose("rest", f0 + 36, L=((lp.x, lp.y + 0.09, lp.z - 0.07), (0, -0.6, 0.8), (0, -0.8, -0.6)), cL=(0.2, 0.2), bend=8, head=(-18, 0, 0))
pose("rest", 1185, head=(-10, 0, 0)); pose("rest", 1240, head=(-30, 0, 4)); pose("rest", 1290, head=(-36, 0, 0))
# B5 1189-1507: gull lands on the line (1309), pecks, both hands close round it (1360), lift away (1440)
GULL_Y = 0.10
G = wl((0.80, GULL_Y, D + 1.48))
pose("rest", 1335, L=((G.x + 0.20, G.y + 0.16, G.z - 0.10), (-0.3, -0.6, 0.7), (-0.8, 0, 0.1)), R=((G.x - 0.20, G.y + 0.16, G.z - 0.10), (0.3, -0.6, 0.7), (0.8, 0, 0.1)),
     cL=(0.3, 0.3), cR=(0.3, 0.3), bend=0, head=(-22, 0, 0))
GRAB = dict(L=((G.x + 0.115, G.y + 0.06, G.z - 0.06), (-0.15, -0.6, 0.75), (-1, 0, 0)), R=((G.x - 0.115, G.y + 0.06, G.z - 0.06), (0.15, -0.6, 0.75), (1, 0, 0)),
            cL=(0.55, 0.4), cR=(0.55, 0.4), bend=4, head=(-22, 0, 0))
pose("rest", 1360, **GRAB)
pose("rest", 1372, **GRAB)
GRAB2 = dict(GRAB); GRAB2["L"] = ((-0.0 + 0.115, -0.30, 0.95), (-0.15, -0.6, 0.75), (-1, 0, 0)); GRAB2["R"] = ((-0.115, -0.30, 0.95), (0.15, -0.6, 0.75), (1, 0, 0))
GRAB2["bend"] = -6; GRAB2["head"] = (-5, 0, 0)
pose("rest", 1420, **GRAB2)
pose("rest", 1470, L=((0.20, -0.18, 0.42), (0, -0.3, -1), (-1, 0, 0)), R=((-0.20, -0.18, 0.42), (0, -0.3, -1), (1, 0, 0)))

# B6 1507-2017: bait, fin turns in, haul the shark aboard, it lunges, he recoils
pose("rest", 1600, head=(5, 0, 0))
pose("fish_ready", 1660); pose("toss_back", 1690); pose("toss_fwd", 1712); pose("toss_fwd", 1735)
for i, f in enumerate(range(1775, 1870, 16)): pose("pull_a" if i % 2 == 0 else "pull_b", f, bend=36)
pose("haul_back", 1885, bend=-14)
pose("rest", 1930, bend=8, head=(18, 0, 0))
GUARD = dict(L=((0.20, -0.30, 0.70), (0.1, -0.5, 0.85), (0, -0.85, -0.5)), R=((-0.20, -0.30, 0.70), (-0.1, -0.5, 0.85), (0, -0.85, -0.5)),
             cL=(0.25, 0.15), cR=(0.25, 0.15), bend=-16, head=(12, 0, 0))
pose("rest", 1950, bend=6, head=(18, 0, 0)); pose("rest", 1962, **GUARD); pose("rest", 2010, **GUARD)
# B7 2017-2383: grab the water tin (2077), three blows (2150/2190/2233), eat a strip
TIN_P = Vector((-0.18, -0.50, D))
tl = wl(TIN_P + Vector((0, 0, 0.36)))
pose("rest", 2045, R=((tl.x + 0.02, tl.y + 0.06, tl.z + 0.12), (0, -0.2, -1), (0.9, 0, 0)), cR=(0.3, 0.3), bend=24, twist=-25, side=-14, head=(20, 0, -10))
pose("rest", 2066, R=((tl.x + 0.02, tl.y + 0.06, tl.z + 0.09), (0, -0.2, -1), (0.9, 0, 0)), cR=(0.3, 0.3), bend=26, twist=-28, side=-16, head=(22, 0, -10))
pose("rest", 2077, R=((tl.x + 0.02, tl.y + 0.06, tl.z + 0.09), (0, -0.2, -1), (0.9, 0, 0)), cR=(0.95, 0.7), bend=26, twist=-28, side=-16, head=(22, 0, -10))
UP = dict(R=((-0.30, 0.12, 1.30), (-0.2, 0.25, 0.95), (1, 0, 0)), cR=(0.95, 0.7), bend=-14, twist=-8, head=(2, 0, 0))
HIT = dict(R=((-0.16, -0.36, 0.80), (0, -0.45, -0.9), (1, 0, 0)), cR=(0.95, 0.7), bend=34, twist=0, head=(25, 0, 0))
for fu, fh in ((2118, 2150), (2172, 2190), (2214, 2233)):
    pose("rest", fu, **UP); pose("rest", fh, **HIT); pose("rest", fh + 6, **HIT)
pose("rest", 2262, R=((-0.52, 0.12, 0.42), (0, -0.6, -0.8), (1, 0, 0)), cR=(0.95, 0.7), bend=26, head=(22, 0, 0))
pose("rest", 2282, R=((-0.52, 0.12, 0.42), (0, -0.6, -0.8), (1, 0, 0)), cR=(0.2, 0.2), bend=26, head=(22, 0, 0))
EATL = wl((0.80, 0.24, D + 1.28))
pose("rest", 2305, L=((EATL.x, EATL.y + 0.09, EATL.z - 0.06), (0, -0.6, 0.8), (0, -0.8, -0.6)), cL=(0.2, 0.2), bend=8, head=(-16, 0, 0))
pose("rest", 2313, L=((EATL.x, EATL.y + 0.09, EATL.z - 0.06), (0, -0.6, 0.8), (0, -0.8, -0.6)), cL=(0.55, 0.85), bend=8, head=(-16, 0, 0))
MOUTH = dict(L=((0.10, -0.33, 1.13), (-0.5, -0.2, 0.85), (-0.3, -0.9, 0.1)), cL=(0.55, 0.85), bend=4, head=(-6, 0, 0))
pose("rest", 2338, **MOUTH)
for k, fr in enumerate(range(2346, 2384, 9)):
    m2 = dict(MOUTH); m2["head"] = (-6 + (4 if k % 2 else -2), 0, 0); pose("rest", fr, **m2)

# B8 2392-2749 (flashback, swapped while the camera looks at the sky): he sits on the raft, watching his ship
SITB = BASE
def sit_pose(f, head=(0, 0, 0), hug=False):
    rig.matrix_world = SITB @ Matrix.Translation((0, 0, -0.80)); key_obj(rig, f)
    for s_, k in (("L", 1), ("R", -1)):
        key_obj(ctl["foot" + s_], f, SITB @ frame_from((k * 0.15, -0.50, 0.12), (0, -1, -0.12), (0, 0, 1)))
        key_obj(ctl["knee" + s_], f, SITB @ Matrix.Translation((k * 0.25, -1.4, 1.2)))
    if hug:
        hand("L", f, (0.10, -0.38, 0.40), (-0.6, -0.1, -0.75), (-0.2, 0.9, 0)); hand("R", f, (-0.10, -0.38, 0.40), (0.6, -0.1, -0.75), (0.2, 0.9, 0))
    else:
        hand("L", f, (0.17, -0.40, 0.50), (0, -0.5, -0.85), (-1, 0, 0)); hand("R", f, (-0.17, -0.40, 0.50), (0, -0.5, -0.85), (1, 0, 0))
    key_curl(rig, "L", f, 0.5, 0.3); key_curl(rig, "R", f, 0.5, 0.3)
    spine(f, 16, 0, 0, head)
def kneel_pose(f, name, **o):
    place_rig(f); feet_kneel(f); pose(name, f, **o)
kneel_pose(2391, "rest")
sit_pose(2392, (-6, 0, 0)); sit_pose(2600, (-4, 0, 0)); sit_pose(2700, (14, 0, 0))
# B9 2749-3235: time-lapse, pose changes every 21 frames (held, no in-betweens)
CYC = ["sit_hug", "fish", "sit", "drape", "rest", "sit_hug"]
TL0, TL1 = 2749, 3235
for i, f in enumerate(range(TL0, TL1, 21)):
    c = CYC[i % len(CYC)]
    if c == "sit_hug": sit_pose(f, (12, 0, 0))
    elif c == "sit": sit_pose(f, (-4, 0, 8))
    elif c == "fish": kneel_pose(f, "lower_bait")
    elif c == "drape":
        lp = wl((0.80, 0.37, D + 1.33)); kneel_pose(f, "rest", L=((lp.x, lp.y + 0.09, lp.z - 0.07), (0, -0.6, 0.8), (0, -0.8, -0.6)), bend=8, head=(-18, 0, 0))
    else: kneel_pose(f, "rest", head=(-8, 0, 0))
# rescue 3235-3450: he stands up at the front edge and reaches up to the hand from the boat's bow
kneel_pose(TL1, "rest", head=(-20, 0, 0))
STB = Matrix.Translation((0.48, -0.05, D)) @ Matrix.Rotation(R(90), 4, 'Z')
def stand_pose(f, **o):
    rig.matrix_world = STB; key_obj(rig, f)
    for s_, k in (("L", 1), ("R", -1)):
        key_obj(ctl["foot" + s_], f, STB @ (rig.data.bones["foot." + s_].matrix_local))
        key_obj(ctl["knee" + s_], f, STB @ Matrix.Translation((k * 0.15, -0.8, 0.5)))
    elbows(f, M=STB)
    p = dict(POSE["rest"]); p.update(o)
    hand("L", f, *p["L"], M=STB); hand("R", f, *p["R"], M=STB)
    key_curl(rig, "L", f, *p["cL"]); key_curl(rig, "R", f, *p["cR"])
    spine(f, p.get("bend", 0), p.get("twist", 0), p.get("side", 0), p.get("head", (0, 0, 0)))
SREST = dict(L=((0.27, -0.02, 0.88), (0, -0.1, -1), (-1, 0, 0)), R=((-0.27, -0.02, 0.88), (0, -0.1, -1), (1, 0, 0)))
stand_pose(3290, **SREST, head=(-22, 0, 0))
REACH = dict(SREST); REACH.update(R=((-0.05, -0.56, 1.53), (0.0, -0.75, 0.65), (0.95, 0, 0)), cR=(0.35, 0.3), bend=16, head=(-34, 0, 0))
stand_pose(3335, **REACH); stand_pose(3352, **dict(REACH, cR=(0.85, 0.7))); stand_pose(3450, **dict(REACH, cR=(0.85, 0.7)))
# hold the time-lapse keys (no blending between the jumps)
for fc_owner in (rig, ctl["handL"], ctl["handR"], ctl["footL"], ctl["footR"], ctl["kneeL"], ctl["kneeR"]):
    ad = fc_owner.animation_data
    if not ad or not ad.action: continue
    for cb in ad.action.layers[0].strips[0].channelbags:
        for fc in cb.fcurves:
            for kp in fc.keyframe_points:
                if (TL0 - 1 <= kp.co.x < TL1) or abs(kp.co.x - 2391) < 0.5: kp.interpolation = "CONSTANT"

exec(open(SCR + "props_beats.py").read())
run_bake(1, int(globals().get("BAKE_END", 3450)))
exec(open(SCR + "fx_cam.py").read())
bpy.context.scene.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT)
