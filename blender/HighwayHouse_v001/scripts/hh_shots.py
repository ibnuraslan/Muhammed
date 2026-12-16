"""Acting + camera for the 12 shots. World: house front +X (facade x=2.84), interior floor z=0.42, roof z=7.71."""
import bpy, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
from hh_common import *
import hh_env as E
import hh_house as HH
import hh_vehicles as VH
import hh_anim as A
from hh_story import pchip, lin, ease_pts, hold, FEND, place
import hh_mocap as MC

FLOOR = 0.42; ROOF = 7.745; YARD = 0.02
BED_TOP = 0.42 + 0.58      # mattress top (bed frame springs ~0.43 + mattress 0.15)
DOOR_Y = 1.94; WIN_Y = -1.75
STEP_X = 3.15

def zfloor(x, y):
    if x < 3.14 and -4.0 < y < 3.8 and x > -3.6:
        return FLOOR
    if x < 3.42 and 0.95 < y < 2.92 and x > 2.7:     # the door step slab (top = FLOOR); feet sank into it before
        return FLOOR
    return YARD

def V2(x, y):
    return Vector((x, y, 0))

def seg_path(pts):
    """pts [(f,x,y)] -> path(f) linear between points (eased)."""
    fx = ease_pts([(p[0], p[1]) for p in pts]); fy = ease_pts([(p[0], p[2]) for p in pts])
    return lambda f: Vector((fx(f), fy(f), 0))

def lin_path(pts):
    fx = lin([(p[0], p[1]) for p in pts]); fy = lin([(p[0], p[2]) for p in pts])
    return lambda f: Vector((fx(f), fy(f), 0))

def yaw_to(a, b):
    """yaw (deg) for facing from a to b (0 = facing -Y)."""
    d = Vector(b) - Vector(a)
    return math.degrees(math.atan2(d.x, -d.y))

class Act:
    """Thin helpers on Actor with absolute floor heights."""
    def __init__(self, ac):
        self.a = ac; self.H = ac.H
    def stand(self, f, pos, yaw, z, lean=0.0, head=(0, 0, 0), arms=True, drop=0.0, side=0.0, twist=0.0, width=1.0, feet=True):
        a = self.a
        a.key_root(f, pos, yaw, lean * 0.35, side, drop - (z - 0.0))
        a.key_spine(f, lean, twist, 0.0, head)
        if feet:
            a.stance_feet(f, pos, yaw, width, z)
        if arms:
            a.arms_relaxed(f, pos, yaw, drop=drop - z)
    def hand(self, f, s, pos, yaw, v, d, n, pole=None):
        a = self.a
        W = a.local(pos, yaw, (v[0], v[1], 0), z=v[2])
        P = a.local(pos, yaw, (pole[0], pole[1], 0), z=pole[2]) if pole else None
        a.key_hand(s, f, W, a.ldir(yaw, d), a.ldir(yaw, n), P)
    def fold_arms(self, f, pos, yaw, z, lift=0.0):
        """Stubborn stance WITHOUT crossed arms (client fault): arms down at the sides, hands well apart
        and clear of the body (no forearm-on-forearm, no hands touching the torso)."""
        for s, sx in (("Left", 1), ("Right", -1)):
            self.hand(f, s, pos, yaw, (sx * 0.29, -0.05, z + 0.86 + lift), (sx * 0.08, -0.15, -1), (-sx * 1.0, 0.1, 0), pole=(sx * 0.5, 0.45, z + 1.0))
    def fists_hips(self, f, pos, yaw, z):
        # hands resting ON the hips from the outside (wrists 5 cm out from the body surface), elbows out
        self.hand(f, "Left", pos, yaw, (0.34, -0.02, z + 0.99), (-0.25, 0.55, -0.75), (-1, 0, 0), pole=(0.9, 0.25, z + 1.15))
        self.hand(f, "Right", pos, yaw, (-0.34, -0.02, z + 0.99), (0.25, 0.55, -0.75), (1, 0, 0), pole=(-0.9, 0.25, z + 1.15))
    def brow(self, f, pos, yaw, z, s="Right"):
        sx = 1 if s == "Left" else -1
        self.hand(f, s, pos, yaw, (sx * 0.05, -0.17, z + 1.58), (-sx, -0.1, 0.15), (0, 0, -1), pole=(sx * 0.55, -0.1, z + 1.35))

# ======================================================================================= CHARACTERS
def animate_oldman(OM, pr, P, H):
    a = OM.a
    S = OM
    # ---------------- S1 (f1-175): seated at the table (stool1) facing the window, cup in right hand
    sp = (0.42, -1.4); syaw = 90
    def sit(f, lean=8, head=(0, 0, 0), cup_z=1.32):
        a.key_root(f, sp, syaw, lean * 0.3, 0, a.hips0.z - (FLOOR + 0.53))
        a.key_spine(f, lean, 0, 0, head)
        for s in ("Left", "Right"):
            sx = 1 if s == "Left" else -1
            ft = a.local(sp, syaw, (sx * 0.12, -0.5, 0))
            a.key_foot(s, f, (ft.x, ft.y), syaw + sx * 5, z=FLOOR)
        # left forearm rests on the table, right hand holds the cup near the chest
        S.hand(f, "Left", sp, syaw, (0.16, -0.42, FLOOR + 0.84), (-0.3, -1, 0), (0, 0, -1), pole=(0.5, 0.1, FLOOR + 0.6))
        S.hand(f, "Right", sp, syaw, (-0.1, -0.36, cup_z), (0.6, -0.6, 0.4), (1, 0, 0), pole=(-0.5, 0.1, FLOOR + 0.55))
    sit(1); sit(60, head=(5, 0, 0)); sit(100, head=(-4, 0, 0), cup_z=FLOOR + 1.0); sit(140, head=(-8, 5, 0), cup_z=FLOOR + 1.02); sit(175, head=(0, 0, 0), cup_z=FLOOR + 0.95)
    a.face(1, brows_down=0.2); a.face(120, squint=0.5, brows_down=0.4)
    # ---------------- S2: morning. standing inside (hidden from camera until ~f250), then out to the step
    p_in = (1.75, 0.75)
    S.stand(200, p_in, 60, FLOOR, head=(0, 0, 0))
    S.stand(272, p_in, 55, FLOOR, head=(0, -10, 0))
    path = lin_path([(276, 1.75, 0.75), (306, 2.45, 1.65), (334, STEP_X, DOOR_Y)])
    MC.apply(a, "137_29-normal-walk", 276, 334, 120, path, lambda f: yaw_to((1.75, 0.75), (2.45, 1.65)) if f < 304 else 90, z_fn=zfloor)
    pos = (STEP_X, DOOR_Y)
    S.stand(345, pos, 90, FLOOR, lean=-3, head=(-6, 0, 0), arms=False)
    S.fold_arms(345, pos, 90, FLOOR)
    S.stand(375, pos, 88, FLOOR, lean=-5, head=(-10, -5, 0), arms=False); S.fold_arms(375, pos, 88, FLOOR, 0.01)
    S.stand(405, pos, 92, FLOOR, lean=-6, head=(-12, 4, 0), arms=False); S.fold_arms(405, pos, 92, FLOOR, 0.0)
    S.stand(430, pos, 90, FLOOR, lean=-6, head=(-10, 0, 0), arms=False); S.fold_arms(430, pos, 90, FLOOR, 0.01)
    MC.apply(a, "137_32-old-man-wait", 340, 432, 1440, lambda f: Vector((pos[0], pos[1], 0)), lambda f: 90, z_fn=zfloor, chains=("legs",))
    a.face(300, squint=0.3); a.face(345, squint=0.7, brows_down=0.6, frown=0.3); a.face(420, squint=0.6, brows_down=0.8, frown=0.4)
    # ---------------- S3 refusal f435-522: head shake, "no" palm, official drops the envelope on the step, he picks it up
    for k, f in enumerate(range(436, 468, 8)):
        S.stand(f, pos, 90, FLOOR, lean=-4, head=(-8, 22 if k % 2 == 0 else -22, 0), arms=False)
    S.stand(468, pos, 90, FLOOR, lean=-3, head=(-6, 0, 0), arms=False)
    S.fold_arms(436, pos, 90, FLOOR)
    S.hand(446, "Right", pos, 90, (-0.14, -0.48, FLOOR + 1.02), (0, -0.25, 1), (0, -1, 0), pole=(-0.6, 0.3, FLOOR + 0.9))
    S.hand(460, "Right", pos, 90, (-0.14, -0.54, FLOOR + 1.03), (0, -0.25, 1), (0, -1, 0), pole=(-0.6, 0.3, FLOOR + 0.9))
    S.hand(446, "Left", pos, 90, (0.29, -0.03, FLOOR + 0.88), (0.05, -0.15, -1), (-1, 0.1, 0), pole=(0.45, 0.5, FLOOR + 1.0))
    a.face(436, frown=0.9, brows_down=1.0, squint=0.4); a.face(470, frown=0.6, brows_down=0.7)
    # turn toward the door, see the envelope at his feet, pick it up
    S.stand(478, pos, 90, FLOOR, lean=8, head=(25, 0, 0))
    S.stand(490, pos, 120, FLOOR, lean=10, head=(30, -10, 0))
    # crouch pick (envelope lies on the step at (3.40, 1.70))
    S.stand(500, (3.12, 1.86), 135, FLOOR, lean=35, drop=0.42, head=(20, 0, 0), arms=False)
    S.hand(500, "Right", (3.12, 1.86), 135, (-0.02, -0.34, FLOOR + 0.06), (0.1, -1, -0.3), (0, 0, -1), pole=(-0.5, -0.2, FLOOR + 0.55))
    S.hand(500, "Left", (3.12, 1.86), 135, (0.33, -0.2, FLOOR + 0.55), (0.1, -0.5, -1), (-1, 0, 0), pole=(0.6, 0.1, FLOOR + 0.6))
    S.stand(507, (3.12, 1.86), 135, FLOOR, lean=37, drop=0.44, head=(22, 0, 0), arms=False)
    S.hand(507, "Right", (3.12, 1.86), 135, (-0.02, -0.34, FLOOR + 0.05), (0.1, -1, -0.3), (0, 0, -1), pole=(-0.5, -0.2, FLOOR + 0.55))
    S.hand(507, "Left", (3.12, 1.86), 135, (0.33, -0.2, FLOOR + 0.55), (0.1, -0.5, -1), (-1, 0, 0), pole=(0.6, 0.1, FLOOR + 0.6))
    S.stand(518, (3.05, 1.9), 200, FLOOR, lean=6, head=(15, 0, 0), arms=False)
    S.hand(518, "Right", (3.05, 1.9), 200, (-0.24, -0.38, FLOOR + 1.0), (0.4, -1, 0.1), (0.2, 0, -1), pole=(-0.6, 0.2, FLOOR + 0.9))
    S.hand(518, "Left", (3.05, 1.9), 200, (0.29, -0.03, FLOOR + 0.88), (0.05, -0.15, -1), (-1, 0.1, 0))
    a.face(495, frown=0.5, brows_up=0.5); a.face(515, frown=0.7, brows_down=0.6)
    # ---------------- S4 (f522-660): walk in, the table wobbles, fold the envelope, jam it under the short leg
    path = lin_path([(520, 3.05, 1.9), (536, 2.65, 1.55), (537, 2.45, 0.15), (556, 2.0, -0.55)])
    a.walk(path, lambda f: 200 if f < 545 else 190, 520, 556, z_fn=zfloor, arms=False, lean=4)
    vis(a.body, 525, False); vis(a.body, 540, True)
    for f in range(520, 557, 6):
        S.hand(f, "Right", path(f), 200, (-0.24, -0.38, FLOOR + 1.0), (0.4, -1, 0.1), (0.2, 0, -1), pole=(-0.6, 0.2, FLOOR + 0.9))
        S.hand(f, "Left", path(f), 200, (0.29, -0.03, FLOOR + 0.88), (0.05, -0.15, -1), (-1, 0.1, 0))
    tp = (2.0, -0.55)   # at the table's +X/+Y corner, facing it
    tyaw = yaw_to(tp, (1.55, -1.1))
    # left hand presses the table top -> wobble
    S.stand(562, tp, tyaw, FLOOR, lean=14, head=(20, 0, 0), arms=False)
    S.hand(562, "Left", tp, tyaw, (0.17, -0.46, FLOOR + 0.86), (0.2, -1, -0.15), (0, 0, -1), pole=(0.6, 0.2, FLOOR + 0.9))
    S.hand(562, "Right", tp, tyaw, (-0.24, -0.38, FLOOR + 1.0), (0.4, -1, 0.1), (0.2, 0, -1), pole=(-0.6, 0.2, FLOOR + 0.9))
    S.stand(575, tp, tyaw, FLOOR, lean=10, head=(30, 10, 0), arms=False)
    S.hand(575, "Left", tp, tyaw, (0.17, -0.45, FLOOR + 0.86), (0.2, -1, -0.15), (0, 0, -1), pole=(0.6, 0.2, FLOOR + 0.9))
    S.hand(575, "Right", tp, tyaw, (-0.24, -0.38, FLOOR + 1.0), (0.4, -1, 0.1), (0.2, 0, -1), pole=(-0.6, 0.2, FLOOR + 0.9))
    a.face(562, brows_up=0.8, jaw_open=0.2); a.face(578, brows_down=0.5, squint=0.4)
    # fold: both hands meet in front of the chest
    S.stand(588, tp, tyaw, FLOOR, lean=12, head=(28, 0, 0), arms=False)
    for f in (588, 596, 604):
        S.hand(f, "Right", tp, tyaw, (-0.09, -0.51, FLOOR + 1.08 - 0.01 * ((f - 588) // 8)), (0.6, -0.8, 0.2), (0.4, 0.2, -1), pole=(-0.6, 0.2, FLOOR + 0.9))
        S.hand(f, "Left", tp, tyaw, (0.11, -0.51, FLOOR + 1.08), (-0.6, -0.8, 0.2), (-0.4, 0.2, -1), pole=(0.6, 0.2, FLOOR + 0.9))
    # crouch at the short leg (table leg at ~(1.70, -2.22)); he moves to (2.15, -2.45) facing the leg
    cp = (2.18, -2.5); cyaw = yaw_to(cp, (1.70, -2.22))
    path = seg_path([(604, 2.0, -0.55), (626, cp[0], cp[1])])
    a.walk(path, lambda f: 190 if f < 618 else cyaw, 604, 626, z_fn=zfloor, arms=False, lean=6)
    for f in range(604, 627, 6):
        S.hand(f, "Right", path(f), 190, (-0.09, -0.51, FLOOR + 1.06), (0.6, -0.8, 0.2), (0.4, 0.2, -1), pole=(-0.6, 0.2, FLOOR + 0.9))
        S.hand(f, "Left", path(f), 190, (0.11, -0.51, FLOOR + 1.06), (-0.6, -0.8, 0.2), (-0.4, 0.2, -1), pole=(0.6, 0.2, FLOOR + 0.9))
    S.stand(636, cp, cyaw, FLOOR, lean=38, drop=0.45, head=(10, 0, 0), arms=False)
    S.hand(636, "Right", cp, cyaw, (-0.04, -0.42, FLOOR + 0.05), (0.0, -1, -0.15), (0, 0, -1), pole=(-0.5, -0.3, FLOOR + 0.5))
    S.hand(636, "Left", cp, cyaw, (0.12, -0.36, FLOOR + 0.13), (0.0, -1, -0.3), (0, 0, -1), pole=(0.5, -0.3, FLOOR + 0.5))
    S.stand(648, cp, cyaw, FLOOR, lean=38, drop=0.45, head=(14, 0, 0), arms=False)
    S.hand(648, "Right", cp, cyaw, (-0.04, -0.47, FLOOR + 0.04), (0.0, -1, -0.15), (0, 0, -1), pole=(-0.5, -0.3, FLOOR + 0.5))
    S.hand(648, "Left", cp, cyaw, (0.14, -0.40, FLOOR + 0.25), (0.0, -1, -0.3), (0, 0, -1), pole=(0.5, -0.3, FLOOR + 0.5))
    S.stand(672, cp, cyaw, FLOOR, lean=-3, head=(-6, 0, 0))
    S.stand(684, cp, cyaw, FLOOR, lean=-2, head=(8, 0, 0))   # nod
    S.stand(696, cp, cyaw, FLOOR, lean=-2, head=(-4, 0, 0))
    a.face(630, frown=0.2, brows_down=0.5); a.face(668, smile=1.0, brows_up=0.3); a.face(700, smile=0.8)
    # ---------------- S5 time-lapse (f700-789): stubborn stance at the door, three poses in the yard
    for k, (f0, f1, px) in enumerate(((704, 720, 3.6), (724, 740, 4.4), (744, 789, 3.8))):
        pp = (px, 1.6 - 0.3 * k)
        S.stand(f0, pp, 90 + 10 * k, YARD, lean=-4, head=(-10, 0, 0), arms=False); S.fold_arms(f0, pp, 90 + 10 * k, YARD)
        S.stand(f1, pp, 92 + 10 * k, YARD, lean=-5, head=(-12, 5, 0), arms=False); S.fold_arms(f1, pp, 92 + 10 * k, YARD)
    a.face(704, frown=0.5, brows_down=0.8)
    # ---------------- S7 tunnel (f901-1215): walks from inside the tunnel toward the island portal, bag in right hand
    TY0 = -12.2
    path = lin_path([(880, 14.0, TY0), (1110, 14.0, -8.1), (1205, 12.9, -6.4)])
    def tyaw(f):
        return 180 if f < 1100 else 180 + 30 * smooth01((f - 1100) / 40)
    def crouch(f):
        return 0.05 if 930 < f < 1100 else 0.0
    def headf(f):
        if 1000 <= f <= 1035:
            return (12, 0, 0)
        return (6, 0, 0) if f < 1100 else (-15, 0, 0)
    a.walk(path, tyaw, 880, 1205, z_fn=lambda x, y: 0.0, arms=True, lean=5, stride=0.6, crouch_fn=crouch, head_fn=headf, swing_amp=0.35)
    MC.apply(a, "111_36-walk-and-carry", 880, 1100, 455, path, tyaw, chains=("legs", "armL"))
    # right hand carries the bag (overrides the walking right arm)
    for f in range(880, 1206, 4):
        p = path(f); yw = tyaw(f)
        S.hand(f, "Right", (p.x, p.y), yw, (-0.34, -0.06, 0.78 - crouch(f)), (0.05, -0.2, -1), (1, 0, 0), pole=(-0.6, 0.5, 1.0))
    # head bump + rub (left hand to the top of the head) f1009-1040
    for f, rub in ((1004, 0), (1012, 1), (1028, 1), (1040, 0)):
        p = path(f)
        if rub:
            S.hand(f, "Left", (p.x, p.y), 180, (0.06, 0.02, 1.62 - 0.05), (-0.4, -0.6, 0.6), (0, 0.3, -1), pole=(0.55, -0.1, 1.45))
    a.face(900, brows_down=0.4, frown=0.3); a.face(1010, squint=1.0, frown=0.8, jaw_open=0.2); a.face(1045, frown=0.6, brows_down=0.6)
    a.face(1110, squint=0.6); a.face(1180, brows_up=0.4)
    hold(pr["bag"], a, "mixamorig:RightHand", 880, 1205, offset=Matrix.Translation((0, 0.10, -0.01)) @ Matrix.Rotation(math.radians(90), 4, "X"))
    # ---------------- S8 roof (f1215-1371): steps over the parapet onto the roof, walks to centre, fists on hips, pump
    path = lin_path([(1213, 2.3, -3.3), (1280, 1.1, -1.4)])
    def zroof(x, y):
        if y < -3.95:
            return 7.55
        if y < -3.55:
            return 7.88
        return ROOF
    MC.apply(a, "137_29-normal-walk", 1213, 1280, 120, path, lambda f: yaw_to((2.3, -3.3), (1.1, -1.4)), z_fn=lambda x, y: ROOF)
    S.stand(1286, (1.1, -1.4), 20, ROOF, lean=-4, head=(-6, 0, 0))
    rp = (1.1, -1.4); ryaw = -30   # faces the camera (SW); the road and the truck behind him
    S.stand(1292, rp, ryaw, ROOF, lean=-6, head=(-8, 0, 0), arms=False); S.fists_hips(1292, rp, ryaw, ROOF)
    S.stand(1300, rp, ryaw, ROOF, lean=-8, head=(-12, 0, 0), arms=False); S.fists_hips(1300, rp, ryaw, ROOF)
    # fist pump on "keep" (f1297): right fist up and down twice
    S.hand(1306, "Right", rp, ryaw, (-0.24, -0.22, ROOF + 1.40), (0.1, -0.2, 1), (1, 0, 0), pole=(-0.55, 0.15, ROOF + 0.95))
    S.hand(1316, "Right", rp, ryaw, (-0.23, -0.20, ROOF + 1.22), (0.1, -0.2, 1), (1, 0, 0), pole=(-0.55, 0.15, ROOF + 0.95))
    S.hand(1326, "Right", rp, ryaw, (-0.24, -0.22, ROOF + 1.40), (0.1, -0.2, 1), (1, 0, 0), pole=(-0.55, 0.15, ROOF + 0.95))
    S.hand(1338, "Right", rp, ryaw, (-0.33, -0.02, ROOF + 0.98), (0.3, 0.6, -0.7), (1, 0, 0), pole=(-0.9, 0.25, ROOF + 1.15))
    S.stand(1338, rp, ryaw, ROOF, lean=-8, head=(-6, -15, 0), arms=False)
    S.hand(1338, "Left", rp, ryaw, (0.33, -0.02, ROOF + 0.98), (-0.3, 0.6, -0.7), (-1, 0, 0), pole=(0.9, 0.25, ROOF + 1.15))
    S.stand(1371, rp, ryaw, ROOF, lean=-7, head=(-4, 10, 0), arms=False); S.fists_hips(1371, rp, ryaw, ROOF)
    MC.apply(a, "137_32-old-man-wait", 1288, 1372, 1460, lambda f: Vector((rp[0], rp[1], 0)), lambda f: ryaw, z_fn=lambda x, y: ROOF, chains=("legs",))
    a.face(1240, smile=0.4); a.face(1292, smile=1.0, brows_up=0.6); a.face(1330, smile=1.0, brows_up=0.8, jaw_open=0.25); a.face(1371, smile=0.9)
    ryaw = 150   # S9: turns to the road, into the headlights
    S.stand(1384, rp, 60, ROOF, lean=0, head=(-4, 20, 0))
    # ---------------- S9 (f1371-1485): grin falls, squints into headlights, hand to brow, backs off
    S.stand(1390, rp, 105, ROOF, lean=1, head=(-4, 10, 0))      # mid-turn key: hands follow the body (no hand through the chest)
    S.stand(1395, rp, ryaw, ROOF, lean=2, head=(-3, 0, 0), arms=False)
    S.hand(1395, "Right", rp, ryaw, (-0.29, -0.03, ROOF + 0.88), (-0.05, -0.15, -1), (1, 0.1, 0))
    S.hand(1395, "Left", rp, ryaw, (0.33, -0.02, ROOF + 0.98), (-0.3, 0.6, -0.7), (-1, 0, 0), pole=(0.9, 0.25, ROOF + 1.15))
    S.hand(1402, "Right", rp, ryaw, (-0.32, -0.38, ROOF + 1.25), (0.1, -0.5, 1), (1, 0, 0), pole=(-0.8, 0.2, ROOF + 1.1))   # hand rises in front, clear of the chest
    S.brow(1410, rp, ryaw, ROOF, "Right")
    S.stand(1410, rp, ryaw, ROOF, lean=4, head=(-2, 0, 0), arms=False)
    S.hand(1410, "Left", rp, ryaw, (0.29, -0.03, ROOF + 0.88), (0.05, -0.15, -1), (-1, 0.1, 0))
    path = seg_path([(1425, rp[0], rp[1]), (1450, 0.9, -1.5)])
    a.walk(path, lambda f: ryaw, 1425, 1450, z_fn=lambda x, y: ROOF, arms=False, lean=-2, stride=0.45)
    for f in range(1425, 1451, 5):
        p = path(f); S.brow(f, (p.x, p.y), ryaw, ROOF, "Right")
        S.hand(f, "Left", (p.x, p.y), ryaw, (0.29, -0.03, ROOF + 0.88), (0.05, -0.15, -1), (-1, 0.1, 0))
    a.face(1380, smile=0.3); a.face(1400, frown=0.6, squint=1.0, brows_down=0.7); a.face(1480, frown=0.8, squint=0.9)
    # ---------------- S10 (f1485-1890): seated on stool2 at the window side, eating rice; catch the egg; sigh
    sp2 = (2.12, -1.6); syaw2 = -90   # facing -X (camera side)
    def sit2(f, lean=10, head=(0, 0, 0), bowl=(0.14, -0.30, FLOOR + 0.86), chop=(-0.1, -0.33, FLOOR + 1.02), catch=None, side=0.0):
        a.key_root(f, sp2, syaw2, lean * 0.3, side, a.hips0.z - (FLOOR + 0.50))
        a.key_spine(f, lean, 0, 0, head)
        for s in ("Left", "Right"):
            sx = 1 if s == "Left" else -1
            ft = a.local(sp2, syaw2, (sx * 0.13, -0.45, 0))
            a.key_foot(s, f, (ft.x, ft.y), syaw2 + sx * 5, z=FLOOR)
        S.hand(f, "Left", sp2, syaw2, bowl, (-0.6, -0.6, 0.3), (0.3, 0, 1), pole=(0.5, 0.15, FLOOR + 0.6))
        if catch:
            S.hand(f, "Right", sp2, syaw2, catch, (-0.1, -1, 0.1), (0, 0, 1), pole=(-0.6, 0.0, FLOOR + 0.7))
        else:
            S.hand(f, "Right", sp2, syaw2, chop, (0.5, -0.8, 0.25), (0.6, 0, -1), pole=(-0.5, 0.1, FLOOR + 0.6))
    sit2(1453)
    for f in range(1485, 1650, 20):
        up = ((f - 1485) // 20) % 2
        sit2(f, lean=12 if up else 8, head=(14 if up else 4, 0, 0), chop=(-0.14, -0.30 + 0.02 * up, FLOOR + 0.95 + 0.08 * up))
    sit2(1660, lean=6, head=(-4, -25, 0))                 # headlight in the window: he turns his head
    sit2(1672, lean=4, head=(-6, -35, 0))                 # frozen, chopsticks mid-air
    sit2(1690, lean=4, head=(-2, 10, 0))
    # egg rolls off the wall shelf (to his right, toward +Y) -> right hand catch at f1717
    sit2(1705, lean=8, head=(10, 40, 0), side=-6, catch=(-0.42, 0.05, FLOOR + 0.92))
    sit2(1717, lean=8, head=(12, 45, 0), side=-8, catch=(-0.47, 0.08, FLOOR + 0.84))
    sit2(1735, lean=6, head=(6, 20, 0), side=-3, catch=(-0.25, -0.2, FLOOR + 0.95))
    sit2(1760, lean=14, head=(10, 0, 0), catch=(-0.18, -0.3, FLOOR + 0.98))   # sigh: chest drops
    sit2(1800, lean=10, head=(6, 0, 0), catch=(-0.16, -0.3, FLOOR + 0.98))
    sit2(1870, lean=12, head=(8, 0, 0), catch=(-0.16, -0.3, FLOOR + 0.98))
    a.face(1485, brows_down=0.3); a.face(1660, brows_up=0.4); a.face(1672, brows_up=1.0, jaw_open=0.5); a.face(1700, brows_up=0.8, jaw_open=0.3)
    a.face(1730, frown=0.6, brows_down=0.3); a.face(1765, frown=0.9, squint=0.4); a.face(1890, frown=0.8)
    # ---------------- S11 (f1890-2163): lying awake in bed; later packing a box by the door
    bp = (-2.0, 2.5)
    def lie(f, head=(0, 0, 0), side=0.0):
        # lying on his back along the bed (+Y = head end at the wall). Root pitched back 90 deg.
        a.key_root(f, bp, 0, 86, side, a.hips0.z - (BED_TOP + 0.11))
        a.key_spine(f, -4, 0, 0, head)
        for s in ("Left", "Right"):
            sx = 1 if s == "Left" else -1
            a.key_foot(s, f, (bp[0] + sx * 0.12, bp[1] - 0.86), 0, z=BED_TOP - a.ankle[s].z + 0.07, pitch=80)
        S.hand(f, "Left", bp, 0, (0.10, 0.22, BED_TOP + 0.24), (-1.0, 0.2, 0.0), (0, 0, -1), pole=(0.55, 0.1, BED_TOP + 0.3))
        S.hand(f, "Right", bp, 0, (-0.10, 0.30, BED_TOP + 0.24), (1.0, 0.2, 0.0), (0, 0, -1), pole=(-0.55, 0.1, BED_TOP + 0.3))
    for f, hd in ((1872, (0, 0, 0)), (1930, (0, 10, 0)), (1970, (0, -10, 0)), (2010, (0, 0, 0)), (2040, (0, 15, 0))):
        lie(f, hd)
    a.face(1890, squint=0.2, frown=0.7, brows_up=0.6); a.face(1990, frown=1.0, brows_up=0.9); a.face(2040, frown=0.8, brows_down=0.5, squint=0.6)
    # packing (morning f2062-2163): a box ON the table; the photo frame (face-down since S10) goes in
    tp2 = (2.12, -1.3); tyaw2 = -90
    def pack(f, lean, head, lh, rh):
        S.stand(f, tp2, tyaw2, FLOOR, lean=lean, head=head, arms=False)
        S.hand(f, "Left", tp2, tyaw2, lh, (0.1, -1, -0.5), (0, 0, -1), pole=(0.6, 0.1, FLOOR + 0.9))
        S.hand(f, "Right", tp2, tyaw2, rh, (-0.1, -1, -0.5), (0, 0, -1), pole=(-0.6, 0.1, FLOOR + 0.9))
    pack(2056, 18, (25, 0, 0), (0.17, -0.48, FLOOR + 0.98), (-0.17, -0.48, FLOOR + 0.98))
    pack(2080, 20, (28, 5, 0), (0.18, -0.50, FLOOR + 0.96), (-0.16, -0.5, FLOOR + 0.99))
    pack(2092, 16, (20, 25, 0), (0.18, -0.50, FLOOR + 0.96), (-0.16, -0.5, FLOOR + 0.99))     # hen hops in: he glances
    # right hand picks the face-down photo frame (at (1.62,-0.95) on the table) and drops it into the box
    pack(2100, 20, (26, -20, 0), (0.18, -0.50, FLOOR + 0.96), (-0.36, -0.46, FLOOR + 0.84))
    pack(2112, 22, (30, -5, 0), (0.18, -0.50, FLOOR + 0.96), (-0.12, -0.55, FLOOR + 1.04))
    pack(2122, 20, (28, 0, 0), (0.18, -0.50, FLOOR + 0.96), (-0.12, -0.52, FLOOR + 0.98))
    pack(2140, 8, (20, 0, 0), (0.2, -0.40, FLOOR + 0.93), (-0.2, -0.40, FLOOR + 0.93))
    a.face(2062, frown=0.5, brows_down=0.2); a.face(2100, frown=0.7, brows_up=0.5)
    hold(pr["photo"], a, "mixamorig:RightHand", 2100, 2112)
    # ---------------- S12 (f2163-2230): steps back, sees the envelope on the floor by the table leg, picks it up
    S.stand(2163, tp2, tyaw2, FLOOR, lean=6, head=(20, 0, 0))
    S.stand(2178, (2.18, -1.62), -60, FLOOR, lean=12, head=(38, 15, 0))
    kp = (2.15, -1.95); kyaw = yaw_to(kp, (1.78, -2.3))
    S.stand(2196, kp, kyaw, FLOOR, lean=38, drop=0.44, head=(18, 0, 0), arms=False)
    S.hand(2196, "Right", kp, kyaw, (-0.02, -0.36, FLOOR + 0.05), (0.1, -1, -0.3), (0, 0, -1), pole=(-0.5, -0.2, FLOOR + 0.55))
    S.hand(2196, "Left", kp, kyaw, (0.34, -0.2, FLOOR + 0.55), (0.1, -0.5, -1), (-1, 0, 0), pole=(0.85, 0.1, FLOOR + 0.6))
    S.stand(2204, kp, kyaw, FLOOR, lean=38, drop=0.44, head=(20, 0, 0), arms=False)
    S.hand(2204, "Right", kp, kyaw, (-0.02, -0.36, FLOOR + 0.05), (0.1, -1, -0.3), (0, 0, -1), pole=(-0.5, -0.2, FLOOR + 0.55))
    S.hand(2204, "Left", kp, kyaw, (0.34, -0.2, FLOOR + 0.55), (0.1, -0.5, -1), (-1, 0, 0), pole=(0.85, 0.1, FLOOR + 0.6))
    for f in (2222, 2245):
        S.stand(f, kp, kyaw, FLOOR, lean=8, head=(25, 0, 0), arms=False)
        S.hand(f, "Right", kp, kyaw, (-0.17, -0.44, FLOOR + 1.08), (0.4, -0.8, 0.3), (0.3, 0.3, -1), pole=(-0.75, 0.2, FLOOR + 0.9))
        S.hand(f, "Left", kp, kyaw, (0.36, -0.10, FLOOR + 0.88), (0.05, -0.15, -1), (-1, 0.1, 0), pole=(0.8, 0.4, FLOOR + 1.0))
    hold(pr["folded"], a, "mixamorig:RightHand", 2204, 2250)
    a.face(2178, brows_up=0.7); a.face(2222, frown=0.5, brows_up=0.6)
    # by the car on the service lane (teleport while the camera cranes over the road)
    CAR = (16.5, -37.2)          # car centre; he stands at its rear-right, facing the camera/house
    gp = (18.9, -36.0); gyaw = 30   # faces south-east (toward the camera); the house is behind him
    S.stand(2300, gp, gyaw, YARD, lean=10, head=(25, 0, 0), arms=False)
    def env_hands(f, spread, lift=0.0):
        # reads the card held in his right hand at chest height; left arm relaxed
        S.hand(f, "Right", gp, gyaw, (-0.13, -0.33, YARD + 1.10 + lift), (1.0, -0.1, 0.05), (0.0, -0.6, 0.8), pole=(-0.6, 0.15, YARD + 0.9))
        S.hand(f, "Left", gp, gyaw, (0.21, -0.03, YARD + 0.88), (0.05, -0.15, -1), (-1, 0.1, 0))
    env_hands(2300, 0.0); env_hands(2375, 0.0); env_hands(2392, 0.05); env_hands(2410, 0.06, 0.02)
    S.stand(2410, gp, gyaw, YARD, lean=12, head=(28, 0, 0), arms=False)
    S.stand(2440, gp, gyaw, YARD, lean=10, head=(24, 0, 0), arms=False); env_hands(2440, 0.06, 0.02)
    # looks back over his shoulder at the house (house is at the origin, behind-left of him)
    S.stand(2468, gp, gyaw, YARD, lean=4, head=(-4, 70, 0), twist=30, arms=False); env_hands(2468, 0.05, 0.0)
    S.stand(2495, gp, gyaw, YARD, lean=4, head=(-2, 75, 0), twist=32, arms=False); env_hands(2495, 0.05, 0.0)
    S.stand(2515, gp, gyaw, YARD, lean=6, head=(4, 20, 0), twist=10, arms=False); env_hands(2515, 0.04, -0.05)
    dpos = (16.9, -35.85)
    path = lin_path([(2500, gp[0], gp[1]), (2528, dpos[0], dpos[1])])
    MC.apply(a, "137_29-normal-walk", 2500, 2528, 150, path, lambda f: yaw_to(gp, dpos), z_fn=lambda x, y: YARD)
    S.stand(2534, dpos, 180, YARD, lean=25, drop=0.35, head=(10, 0, 0))
    vis(a.body, 2537, False)
    hold(pr["folded2"], a, "mixamorig:RightHand", 2300, 2380, offset="copy:EnvelopeFolded")
    hold(pr["card"], a, "mixamorig:RightHand", 2381, 2543,
         offset=Matrix.Translation((0.05, 0.06, -0.045)) @ Matrix.Rotation(math.radians(90), 4, "X") @ Matrix.Rotation(math.radians(90), 4, "Y"))
    a.face(2300, frown=0.4); a.face(2400, brows_up=0.8, frown=0.3); a.face(2455, smile=0.35, frown=0.4, brows_up=0.7)
    a.face(2500, smile=0.45, brows_up=0.5, squint=0.3); a.face(2543, smile=0.3, frown=0.3)
    vis(a.body, 1, True)
    for f0, f1 in ((176, 199), (697, 703), (790, 879), (1206, 1212), (1451, 1452), (1871, 1871), (2041, 2055), (2251, 2299)):
        vis(a.body, f0, False); vis(a.body, f1 + 1, True)
    return dict(car=CAR, gp=gp, gyaw=gyaw)

def animate_official(OF, pr, LS=None):
    a = OF.a; S = OF
    # walks in from the yard during the rewind (seen through the window), stops before the step
    pos = (4.3, 1.85); yaw = -90
    path = seg_path([(228, 7.6, 1.2), (330, pos[0], pos[1])])
    MC.apply(a, "07_01-walk", 228, 330, 5, path, lambda f: yaw_to((7.6, 1.2), pos), z_fn=lambda x, y: YARD, chains=("legs", "spine"))
    # envelope held in both hands in front of the chest during the walk (polite offer)
    def offer(f, push=0.0, lift=0.0, card_up=0.0, p=pos, yw=yaw):
        S.hand(f, "Left", p, yw, (0.12, -0.47 + push, 1.12 + lift), (-0.25, -0.9, 0.25), (-1, 0, 0.2), pole=(0.75, 0.1, 0.95))
        S.hand(f, "Right", p, yw, (-0.12, -0.47 + push, 1.12 + lift + card_up), (0.25, -0.9, 0.25), (1, 0, 0.2), pole=(-0.75, 0.1, 0.95))
    for f in range(228, 331, 6):
        q = path(f); offer(f, 0.1, -0.05, 0.0, (q.x, q.y), yaw_to((7.6, 1.2), pos))
    S.stand(340, pos, yaw, YARD, lean=14, head=(8, 0, 0), arms=False); offer(340, -0.06, 0.04)        # slight bow, offer
    S.stand(358, pos, yaw, YARD, lean=10, head=(2, 0, 0), arms=False); offer(358, -0.10, 0.08, 0.10)   # card slides up
    S.stand(400, pos, yaw, YARD, lean=10, head=(0, 3, 0), arms=False); offer(400, -0.10, 0.09, 0.10)
    S.stand(436, pos, yaw, YARD, lean=10, head=(0, 0, 0), arms=False); offer(436, -0.10, 0.08, 0.10)
    S.stand(462, pos, yaw, YARD, lean=4, head=(6, 0, 0), arms=False); offer(462, 0.02, 0.02, 0.06)      # pushed back
    # puts the envelope down on the step at OM's feet, then leaves
    S.stand(478, (3.75, 1.75), yaw, YARD, lean=40, drop=0.25, head=(15, 0, 0), arms=False)
    S.hand(478, "Right", (3.75, 1.75), yaw, (-0.05, -0.38, 0.48), (0.1, -1, -0.4), (0, 0, -1), pole=(-0.5, 0.0, 0.8))
    S.hand(478, "Left", (3.75, 1.75), yaw, (0.40, 0.02, 0.64), (0.1, -0.4, -1), (-1, 0, 0))
    S.stand(490, (3.85, 1.75), yaw, YARD, lean=6, head=(5, 0, 0))
    path2 = seg_path([(492, 3.85, 1.75), (620, 11.5, 3.2)])
    a.walk(path2, lambda f: yaw_to((3.85, 1.75), (11.5, 3.2)) if f > 500 else -90, 492, 620, z_fn=lambda x, y: YARD, lean=3)
    MC.apply(a, "137_29-normal-walk", 500, 620, 100, path2, lambda f: yaw_to((3.85, 1.75), (11.5, 3.2)), z_fn=lambda x, y: YARD)
    a.face(228, smile=0.6, brows_up=0.6); a.face(340, smile=1.0, brows_up=1.0); a.face(400, smile=0.9, brows_up=0.8)
    a.face(450, frown=0.6, brows_up=0.6); a.face(478, frown=0.4)
    vis_ranges(a.body, [(228, 640)])

def animate_livestreamer(LS, phone):
    a = LS.a; S = LS
    # on the north deck hard shoulder (inner rail side) filming the house, phone raised
    pos = (-9.0, E.hw(-9.0) + 1.0); yaw = yaw_to(pos, (0.5, -0.5))
    z = E.DZ
    for f, hd in ((1215, (0, 0, 0)), (1290, (-4, 8, 0)), (1371, (2, -6, 0)), (1485, (0, 0, 0))):
        S.stand(f, pos, yaw, z, lean=2, head=hd, arms=False)
        S.hand(f, "Right", pos, yaw, (-0.08, -0.42, z + 1.38), (0.1, -0.2, 1), (0, -1, 0.1), pole=(-0.6, 0.2, z + 1.1))
        S.hand(f, "Left", pos, yaw, (0.31, -0.03, z + 0.88), (0.05, -0.15, -1), (-1, 0.1, 0))
    a.face(1215, smile=0.6, brows_up=0.5)
    hold(phone, a, "mixamorig:RightHand", 1215, 1485, offset=Matrix.Translation((0, 0.09, 0.02)))
    vis_ranges(a.body, [(1215, 1485)])
    vis_ranges(phone, [(1215, 1485)])

def animate_hen(HN, pr, box_top):
    h = HN
    sill = (3.05, -2.30); sz = 1.57
    h.stand(1, sill, 90, sz, neck=40, head=30)
    h.stand(190, sill, 90, sz, neck=42, head=28)
    # hops down off the sill at dawn and walks out into the yard
    h.stand(200, sill, 70, sz, neck=-10, wing=10)
    h.stand(206, (3.35, -2.15), 70, 0.9, neck=-10, wing=45)
    h.stand(212, (3.6, -2.0), 70, YARD, neck=0, wing=10)
    path = seg_path([(214, 3.6, -2.0), (300, 4.0, 1.2)])
    h.walk(path, lambda f: yaw_to((3.6, -2.0), (4.0, 1.2)), 214, 300, z_fn=lambda x, y: YARD)
    h.peck(310, (4.0, 1.2), 40, YARD)
    h.peck(350, (4.0, 1.2), 70, YARD)     # the official's shoe (~(4.35, 1.75))
    h.peck(372, (4.0, 1.2), 20, YARD)
    h.stand(400, (4.0, 1.2), 0, YARD, neck=-10)
    h.stand(480, (4.0, 1.2), 0, YARD, neck=-15)
    h.stand(494, (4.0, 1.2), -100, YARD, neck=-20, head=-10, tail=-20)   # turns her back like him
    # S4: pecking in the yard (seen through the door/window)
    path = seg_path([(500, 4.0, 1.2), (580, 5.8, -0.7)])
    h.walk(path, lambda f: yaw_to((4.0, 1.2), (5.8, -0.7)), 500, 580, z_fn=lambda x, y: YARD)
    h.peck(590, (5.8, -0.7), -40, YARD); h.peck(620, (5.8, -0.8), -70, YARD)
    # S5: the excavator bucket stops in front of her; she stares it down
    hp = (5.8, -0.9)
    h.stand(648, hp, -90, YARD, neck=-5)
    h.stand(664, hp, -90, YARD, neck=-25, head=-15, tail=20, wing=8)
    h.stand(690, hp, -90, YARD, neck=-25, head=-15, tail=20, wing=8)
    h.stand(705, hp, -80, YARD, neck=0)
    h.peck(720, hp, -60, YARD)
    # S7: follows him through the tunnel; ducks when he ducks
    path = lin_path([(880, 14.35, -15.6), (1110, 14.35, -9.2), (1205, 12.9, -6.6)])
    h.walk(path, lambda f: 180 if f < 1110 else 200, 880, 1205, z_fn=lambda x, y: 0.0)
    for f, nk in ((1004, -5), (1012, 35), (1030, 30), (1044, -5)):
        h.key_pose(f, neck=nk, head=nk * 0.5)
    # S8: jumps onto the north parapet beside him and puffs up
    h.stand(1290, (1.4, 2.9), 180, ROOF, neck=0)
    h.stand(1312, (1.4, 3.15), 180, ROOF + 0.15, neck=-10, wing=40)
    h.stand(1322, (1.4, 3.45), 180, 8.0, neck=-20, wing=10, tail=20)
    h.stand(1371, (1.4, 3.45), 180, 8.0, neck=-25, head=-10, tail=25, wing=12)
    # S10: on the floor by the door
    h.stand(1485, (2.2, 1.2), -60, FLOOR)
    h.peck(1520, (2.2, 1.2), -60, FLOOR); h.peck(1600, (2.2, 1.1), -90, FLOOR)
    h.stand(1700, (2.2, 1.1), -150, FLOOR, neck=-20)
    # S11: flaps up onto the packing box on the table
    h.stand(2056, (1.95, -0.55), 160, FLOOR)
    h.stand(2080, (1.95, -0.55), 160, FLOOR, neck=10, wing=10)
    h.stand(2088, (1.6, -0.95), 150, 1.4, wing=50)
    h.stand(2096, (1.3, -1.25), 150, box_top, wing=15)
    h.stand(2245, (1.3, -1.25), 160, box_top, neck=-10)
    # S12: on the boxes on the car roof, looking back at the house like him
    hp2 = (16.1, -37.2); hz = 2.0
    h.stand(2300, hp2, 30, hz, neck=0)
    h.stand(2455, hp2, 30, hz, neck=0)
    h.stand(2470, hp2, 100, hz, neck=-10, turn=40)
    h.stand(2538, hp2, 110, hz, neck=-12, turn=45)
    for f in range(2540, FEND + 1):          # rides away on the boxes with the car
        t = (f - 2538) / 60.0
        h.stand(f, (hp2[0] + 2.0 * t * t, hp2[1]), 110, hz, neck=-12, turn=45)
    body = [o for o in h.rig.children if o.type == "MESH"][0]
    vis(body, 1, True)
    for f0, f1 in ((790, 879), (1206, 1289), (1372, 1484), (1761, 2055), (2246, 2299)):
        vis(body, f0, False); vis(body, f1 + 1, True)

# ======================================================================================= CAMERA
def camera_route():
    """(frame, loc, look-at, lens). Interpolated in position + yaw/pitch (PCHIP), baked per frame."""
    K = [
        # S1 hook: top-down night drone -> dive to the lit window
        (1, (2.2, -8.8, 21.0), (1.0, -1.6, 0.0), 24),
        (50, (6.0, -10.0, 20.0), (1.5, -1.8, 0.0), 24),
        (100, (10.0, -8.0, 14.0), (2.6, -2.0, 1.5), 24),
        (140, (9.5, -4.0, 6.5), (2.8, -1.9, 2.0), 26),
        (163, (4.6, WIN_Y, 2.15), (1.0, WIN_Y, 1.7), 24),
        (176, (2.15, WIN_Y, 2.0), (0.0, -1.5, 1.5), 22),
        # S2: whip to the window, watch the rewind; glide out of the door; two-shot
        (196, (1.75, -1.95, 1.85), (12.0, -2.2, 2.5), 22),
        (238, (1.45, -1.9, 1.8), (12.0, -2.0, 2.3), 24),
        (243, (0.8, -1.25, 1.75), (3.2, 1.4, 1.5), 22),      # swing back into the room: no blank wall in the whip
        (248, (1.25, 0.25, 1.65), (4.0, 1.94, 1.5), 22),
        (258, (1.75, 1.55, 1.6), (3.5, 1.94, 1.5), 22),
        (267, (2.35, DOOR_Y, 1.57), (5.0, 1.94, 1.5), 22),
        (276, (3.2, DOOR_Y, 1.55), (6.0, 1.7, 1.4), 22),
        (300, (5.0, 3.9, 1.55), (4.2, 1.6, 1.35), 24),
        (345, (4.35, 5.0, 1.45), (3.9, 1.85, 1.45), 32),
        (400, (4.2, 4.6, 1.45), (3.85, 1.85, 1.45), 36),
        (430, (4.05, 3.9, 1.5), (3.4, 1.94, 1.75), 40),
        # S3 refusal: low MCU, follow him as he picks up the envelope and goes in
        (448, (4.25, 2.95, 1.35), (3.2, 1.94, 1.95), 32),
        (480, (4.9, 3.2, 1.35), (3.4, 1.8, 1.2), 30),
        (505, (4.75, 3.0, 1.1), (3.3, 1.75, 0.75), 28),
        (522, (4.3, 3.25, 1.25), (3.4, 1.7, 0.5), 26),
        # S4: along the facade to the open window, in; he arrives at the table
        (538, (3.9, -1.75, 2.1), (2.0, -1.2, 1.4), 24),
        (552, (2.3, WIN_Y, 2.05), (2.0, -0.5, 1.3), 22),
        (585, (0.6, 0.9, 1.6), (2.0, -0.7, 1.4), 26),
        (604, (-0.8, -0.5, 1.7), (2.1, -1.6, 1.2), 26),
        (624, (-0.8, -2.45, 1.2), (2.1, -2.4, 0.8), 24),
        (642, (0.5, -3.0, 0.62), (1.75, -2.25, 0.5), 24),
        (660, (0.75, -2.9, 1.15), (2.1, -2.45, 1.5), 24),
        (676, (1.75, WIN_Y, 2.25), (6.0, WIN_Y, 2.0), 22),
        # S5 through the window into the yard (excavator vs hen), then rise and orbit the build
        (688, (3.7, WIN_Y, 2.3), (8.0, -1.2, 0.9), 22),
        (700, (5.2, 1.2, 2.0), (6.4, -1.1, 0.9), 26),
        (712, (5.6, 1.5, 3.2), (7.5, -1.5, 1.2), 24),
        (735, (9.0, -4.0, 19.0), (2.0, 0.0, 2.0), 24),
        (765, (-6.0, -32.0, 34.0), (0.0, 0.0, 2.0), 24),
        (789, (-21.0, -16.5, 10.0), (0.0, -2.0, 6.5), 24),
        # S6 along the south carriageway, curving round the house; over the island rail, down to the tunnel
        (830, (-7.0, -E.hw(-7.0) - 6.5, 9.0), (0.0, 0.0, 6.5), 24),
        (862, (5.0, -E.hw(5.0) - 6.5, 9.1), (1.5, -2.0, 6.0), 24),
        (878, (11.0, -E.hw(11.0) - 3.0, 9.0), (14.0, -E.hw(14.0), 2.5), 24),
        (889, (13.6, -4.2, 6.0), (14.0, -E.hw(14.0) - 3.0, 1.0), 24),
        (903, (14.0, -5.9, 1.45), (14.0, -14.0, 1.25), 24),
        # S7 push into the tunnel toward him, then back off ahead of him; wall towering; crane up
        (960, (14.0, -10.0, 1.35), (14.0, -14.0, 1.3), 28),
        (1012, (14.0, -9.5, 1.38), (14.0, -12.0, 1.4), 32),
        (1100, (13.4, -4.3, 1.3), (14.0, -8.5, 1.4), 26),
        (1140, (10.5, -2.8, 0.9), (12.8, -6.0, 3.2), 22),
        (1170, (8.5, -6.0, 2.6), (2.5, -3.5, 5.5), 22),
        (1192, (7.0, -6.6, 3.8), (2.8, -4.2, 6.6), 22),
        # S8 roof: behind him as he steps up, rising 3/4 side so road and roof read as one level
        (1218, (4.2, -6.4, 8.9), (2.3, -3.6, 8.6), 24),
        (1260, (3.4, -5.0, 9.3), (1.0, -1.0, 8.6), 24),
        (1300, (-0.9, -4.3, 9.0), (1.2, -0.8, 8.9), 26),
        (1340, (-1.5, -4.0, 9.6), (1.2, -0.3, 8.8), 26),
        (1371, (-1.8, -3.7, 10.0), (1.3, -0.2, 8.7), 26),
        # S9 descend the facade to the kitchen window, push in
        (1420, (4.5, -4.6, 9.0), (1.0, -1.2, 8.6), 24),
        (1455, (6.0, DOOR_Y, 3.4), (2.84, DOOR_Y, 1.6), 24),
        (1478, (3.7, DOOR_Y, 1.65), (1.0, 1.0, 1.4), 24),
        (1494, (2.3, DOOR_Y, 1.6), (0.5, -0.6, 1.4), 22),
        # S10 kitchen: arc round the table to face the window (he sits with the window behind him)
        (1530, (-0.35, -2.35, 1.7), (1.9, -1.6, 1.45), 28),
        (1640, (0.0, -2.25, 1.68), (1.9, -1.55, 1.45), 30),
        (1700, (0.15, -2.1, 1.65), (1.9, -1.4, 1.4), 30),
        (1745, (0.35, -2.0, 1.75), (1.9, -1.4, 1.35), 32),
        (1790, (0.3, -2.3, 1.7), (1.8, -1.5, 1.35), 32),
        (1822, (-0.3, -0.9, 2.1), (-2.0, 2.3, 1.0), 24),
        (1855, (-1.2, 0.6, 2.4), (-2.0, 2.4, 1.0), 24),
        # S11 bed top-down rotation, floor dip for the envelope, then the packing on the table
        (1900, (-1.85, 1.9, 2.75), (-2.0, 2.55, 0.9), 24),
        (1990, (-2.45, 2.2, 2.7), (-2.0, 2.6, 0.9), 24),
        (2005, (-0.6, -2.6, 1.5), (1.75, -2.2, 0.45), 24),
        (2020, (1.15, -2.95, 0.6), (1.85, -2.3, 0.43), 26),
        (2052, (1.3, -2.9, 0.56), (1.9, -2.32, 0.43), 28),
        (2068, (-0.2, -2.7, 1.2), (1.6, -1.3, 1.2), 26),
        (2085, (0.6, 0.35, 1.65), (1.6, -1.25, 1.35), 26),
        (2140, (0.7, 0.25, 1.65), (1.75, -1.3, 1.4), 30),
        # S12 the envelope pick at the leg; out of the window, crane over the road to the car; MCU; crane up
        (2175, (0.2, -2.5, 1.5), (2.0, -1.8, 1.0), 26),
        (2205, (0.55, -2.7, 0.95), (2.0, -2.1, 0.75), 28),
        (2230, (0.6, -2.6, 1.6), (2.2, -1.95, 1.5), 28),
        (2244, (1.4, WIN_Y, 2.6), (6.0, WIN_Y, 2.7), 22),
        (2252, (2.35, WIN_Y, 2.55), (6.0, WIN_Y, 2.8), 22),
        (2268, (4.4, WIN_Y, 3.4), (9.0, -6.0, 4.0), 22),
        (2295, (11.0, -16.0, 13.0), (18.0, -34.0, 2.0), 24),
        (2312, (19.5, -30.5, 7.0), (18.9, -36.0, 1.5), 24),
        (2325, (21.6, -39.6, 2.2), (18.9, -36.0, 1.4), 26),
        (2380, (20.8, -38.8, 1.7), (18.9, -36.0, 1.5), 34),
        (2412, (19.85, -37.3, 1.68), (18.95, -36.2, 1.4), 40),
        (2452, (19.75, -37.15, 1.66), (18.95, -36.2, 1.4), 44),
        (2440, (20.5, -38.5, 1.65), (18.9, -36.0, 1.5), 40),
        (2470, (21.5, -39.5, 3.0), (17.5, -34.5, 2.0), 30),
        (2505, (12.0, -24.0, 20.0), (5.0, -7.0, 0.0), 24),
        (FEND, (2.2, -8.8, 21.0), (1.0, -1.6, 0.0), 24),
    ]
    return tighten(K)

# Director (reference match): subjects fill 50-80% of the frame. For these ranges the camera is dollied in along its
# own line of sight (direction unchanged, so no new occluders) to the distance that frames H metres vertically.
TIGHT = [  # (f0, f1, H frame height m, lens)  -- camcheck-cleared (no camera inside bodies / furniture)
    (276, 300, 2.2, 30), (300, 440, 2.0, 32), (440, 500, 1.2, 35),
    (580, 600, 1.1, 32), (630, 670, 0.45, 40),
    (1215, 1380, 2.0, 32),
    (1525, 1800, 0.85, 40), (1895, 1995, 1.3, 30), (2012, 2060, 0.4, 40), (2080, 2140, 1.2, 35),
    (2185, 2215, 1.0, 40), (2320, 2460, 0.85, 40),
]
def tight_at(f):
    for f0, f1, H, L in TIGHT:
        if f0 <= f <= f1:
            return H, L
    return None

def tight_w(f, ramp=14):
    w = 0.0
    for f0, f1, H, L in TIGHT:
        if f0 - ramp <= f <= f1 + ramp:
            w = max(w, min(1.0, (f - (f0 - ramp)) / ramp, ((f1 + ramp) - f) / ramp))
    return w * w * (3 - 2 * w)

def tighten(K):
    out = []
    for k in K:
        f, loc, look, lens = k[:4]
        t = tight_at(f)
        if t:
            H, L = t
            lo, la = Vector(loc), Vector(look)
            d = (lo - la).length; dn = H * L / 36.0
            if dn < d:
                lo = la + (lo - la).normalized() * dn
            k = (f, tuple(lo), look, L)
        out.append(k)
    return out

def bake_camera(cam, K):
    K = sorted(K, key=lambda k: k[0])
    fs = [k[0] for k in K]
    locs = [Vector(k[1]) for k in K]
    yaws, pits = [], []
    prev = None
    for k in K:
        d = Vector(k[2]) - Vector(k[1])
        yw = math.atan2(d.y, d.x)
        if prev is not None:
            while yw - prev > math.pi:
                yw -= 2 * math.pi
            while yw - prev < -math.pi:
                yw += 2 * math.pi
        yaws.append(yw); prev = yw
        pits.append(math.atan2(d.z, d.to_2d().length))
    fx = pchip(fs, [l.x for l in locs]); fy = pchip(fs, [l.y for l in locs]); fz = pchip(fs, [l.z for l in locs])
    fyaw = pchip(fs, yaws); fpit = pchip(fs, pits); flens = pchip(fs, [k[3] for k in K])
    flx = pchip(fs, [k[2][0] for k in K]); fly = pchip(fs, [k[2][1] for k in K]); flz = pchip(fs, [k[2][2] for k in K])
    cam.rotation_mode = "XYZ"
    out = []
    for f in range(1, FEND + 1):
        loc = Vector((fx(f), fy(f), fz(f)))
        yw, pt = fyaw(f), fpit(f)
        # camera looks along -Z; build from yaw/pitch with world-up (level horizon, no roll)
        rot = Euler((math.pi / 2 + pt, 0, yw - math.pi / 2), "XYZ")
        cam.location = loc; cam.rotation_euler = rot
        cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
        cam.data.lens = flens(f); cam.data.keyframe_insert("lens", frame=f)
        # shallow DOF on the tight shots, focus on the look-at point (interpolated)
        cam.data.dof.use_dof = True
        la = Vector((flx(f), fly(f), flz(f)))
        cam.data.dof.focus_distance = max(0.2, (la - loc).length)
        cam.data.dof.aperture_fstop = 11.0 - 8.6 * tight_w(f)
        cam.data.dof.keyframe_insert("focus_distance", frame=f); cam.data.dof.keyframe_insert("aperture_fstop", frame=f)
        out.append((f, loc, yw, pt))
    set_interp(cam, "LINEAR"); set_interp(cam.data, "LINEAR")
    return out
