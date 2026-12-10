# RaisedByDogs v001: the girl on all fours (hands and knees), exec'd after anim_lib, hand_poses, lib_anim, lib_story.
# Needs GC (her Rig ctrl), HG (her Human), GIRL (rig object).
import math
from mathutils import Vector, Matrix

def fwd_of(yaw): return Vector((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0))
def left_of(yaw): f = fwd_of(yaw); return Vector((-f.y, f.x, 0))      # the rig's own left (+X at rest)

GROUND = [0.0]          # ground height under the girl (snow / straw / floor are all z ~ 0)
def gz(): return GROUND[0]

def LOC(p, f=None):
    """world point -> the girl's armature space (her rig object is keyed in scale: 0.8 as a small child)"""
    if f is not None: fs(f)
    return GIRL.matrix_world.inverted() @ Vector(p)
def SC(f=None):
    if f is not None: fs(f)
    return GIRL.matrix_world.to_scale().x

def quad_root(f, P, yaw, hip_h=0.36, pitch=78.0, roll=0.0, scale=1.0):
    """P = ground point under the hips; the torso pitched forward (flex) so the shoulders sit over the hands"""
    Pl = LOC(Vector((P.x, P.y, gz())), f)
    HG.key_root(f, Pl + Vector((0, 0, hip_h)), yaw=yaw, flex=pitch, side=roll)

def quad_spine(f, arch=0.0, twist=0.0, side=0.0, head_pitch=-55.0, head_yaw=0.0, head_roll=0.0):
    """arch +: chest down / back hollow; head_pitch -: head up (looking forward along the ground)"""
    key_spine(GC, f, flex=arch, twist=twist, side=side)
    key_head(GC, f, head_yaw, head_pitch, head_roll)

def quad_hand(s, f, P, yaw, pose="flat_palm", out_deg=12.0, lift=0.0, skin=0.010, pole_back=0.35):
    """palm flat on the ground at P, fingers forward and a little outward; lift raises the hand (stride)"""
    sg = 1 if s == "L" else -1
    fdir = (Matrix.Rotation(math.radians(sg * out_deg), 3, 'Z') @ fwd_of(yaw)).normalized()
    if lift > 0.0:
        fdir = (fdir + Vector((0, 0, -0.6 * min(1.0, lift / 0.06)))).normalized()
    surface_hand(GC, s, f, Vector((P.x, P.y, gz() + lift)), fdir, pose=pose, skin=skin, normal=(0, 0, -1))
    sh = Wh(GIRL, "upperarm01." + s); k = SC()
    key_pole(GC, s, f, LOC(sh - fwd_of(yaw) * pole_back * k + left_of(yaw) * sg * 0.25 * k + Vector((0, 0, 0.05 * k))), kind="elbow")

def quad_knee(s, f, K, yaw, lift=0.0, toe_pitch=150.0, scale=1.0):
    """knee on the ground at K: the shin lies back along the ground, the foot extends behind it (top of the foot down)"""
    back = -fwd_of(yaw)
    a = HG.ankle[s]
    Kl = LOC(Vector((K.x, K.y, gz())), f); k = SC()
    A = Kl + back * 0.29 + Vector((0, 0, 0.055 + lift / k))
    M = Matrix.Translation(A) @ Matrix.Rotation(math.radians(yaw), 4, 'Z') @ Matrix.Rotation(math.radians(toe_pitch), 4, 'X') @ \
        Matrix.Translation(-a) @ GC.rest("IK_foot." + s)
    GC.key_world("IK_foot." + s, f, M)
    key_pole(GC, s, f, Kl + Vector((0, 0, 0.1)) + fwd_of(yaw) * 0.6 + Vector((0, 0, -0.05)), kind="knee")

def quad_pose(f, P, yaw, hip_h=0.36, pitch=78.0, arch=0.0, head_pitch=-55.0, head_yaw=0.0, head_roll=0.0, twist=0.0, side=0.0,
              hands=None, knees=None, lifts=None, scale=1.0, hand_pose="flat_palm", roll=0.0):
    """one all-fours pose. hands/knees: optional dict side -> ground point; default = under the shoulders / hips."""
    quad_root(f, P, yaw, hip_h, pitch, roll=roll, scale=scale)
    quad_spine(f, arch, twist, side, head_pitch, head_yaw, head_roll)
    fs(f)
    lifts = lifts or {}
    for s in "LR":
        sg = 1 if s == "L" else -1
        if hands and s in hands: Hp = hands[s]
        else:
            sh = Wh(GIRL, "upperarm01." + s); k = SC()
            Hp = Vector((sh.x, sh.y, 0)) + fwd_of(yaw) * 0.03 * k + left_of(yaw) * sg * 0.02 * k
        quad_hand(s, f, Hp, yaw, pose=hand_pose, lift=lifts.get("H" + s, 0.0))
        if knees and s in knees: Kp = knees[s]
        else:
            hp = Wh(GIRL, "upperleg01." + s); k = SC()
            Kp = Vector((hp.x, hp.y, 0)) + left_of(yaw) * sg * 0.025 * k - fwd_of(yaw) * 0.04 * k
        quad_knee(s, f, Kp, yaw, lift=lifts.get("K" + s, 0.0), scale=scale)

def crawl(path, yaw_fn, f0, f1, stride=0.42, duty=0.62, hip_h=0.36, pitch=78.0, head_pitch=-55.0, step=2, scale=1.0,
          lift_h=0.05, lift_k=0.035, head_yaw_fn=None, arch=0.0, bob=0.012, sway=3.0):
    """hands-and-knees crawl along path(f) (hip ground point), diagonal gait: hand L + knee R, then hand R + knee L.
    Hands and knees are planted (no sliding) while in stance."""
    frames = list(range(f0, f1 + 1)); dist = [0.0]
    for a_, b_ in zip(frames, frames[1:]): dist.append(dist[-1] + (path(b_) - path(a_)).to_2d().length)
    phase = {"HL": 0.0, "KR": 0.0, "HR": 0.5, "KL": 0.5}
    # body first (root + spine), so the limb anchors can be read from the evaluated shoulders/hips
    for i, f in enumerate(frames):
        if (i % step) and i != len(frames) - 1: continue
        c = (dist[i] / stride) % 1.0
        yw = yaw_fn(f)
        fs(f); stride_k = SC()
        quad_root(f, path(f), yw, hip_h + bob * math.cos(4 * math.pi * c), pitch, roll=sway * math.sin(2 * math.pi * c))
        hy = head_yaw_fn(f) if head_yaw_fn else 0.0
        quad_spine(f, arch, twist=-sway * 1.5 * math.sin(2 * math.pi * c), side=0.0, head_pitch=head_pitch + 3 * math.sin(4 * math.pi * c), head_yaw=hy)
    def anchor(limb, f):
        fs(f); yw = yaw_fn(f); s = limb[1]; sg = 1 if s == "L" else -1; k = SC()
        if limb[0] == "H":
            sh = Wh(GIRL, "upperarm01." + s)
            return Vector((sh.x, sh.y, 0)) + fwd_of(yw) * 0.03 * k + left_of(yw) * sg * 0.02 * k
        hp = Wh(GIRL, "upperleg01." + s)
        return Vector((hp.x, hp.y, 0)) + left_of(yw) * sg * 0.025 * k - fwd_of(yw) * 0.04 * k
    for limb, ph in phase.items():
        cyc = [d / stride + ph for d in dist]; per = {}
        for i, c in enumerate(cyc): per.setdefault(int(math.floor(c)), []).append(i)
        plant = {}
        for pid, idx in per.items():
            st = [i for i in idx if (cyc[i] % 1.0) < duty]
            if st:
                im = min(st, key=lambda i: abs((cyc[i] % 1.0) - duty / 2))
                # plant where the anchor will be mid-stance (lead it by half a stride)
                plant[pid] = (anchor(limb, frames[im]), yaw_fn(frames[im]))
        first = (anchor(limb, f0), yaw_fn(f0)); last = (anchor(limb, f1), yaw_fn(f1))
        keys = []
        for i, f in enumerate(frames):
            if (i % step) and i != len(frames) - 1: continue
            pid = int(math.floor(cyc[i])); fr = cyc[i] % 1.0
            if fr < duty:
                pt, yw = plant.get(pid, first if i < len(frames) / 2 else last); lf = 0.0
            else:
                a_ = plant.get(pid, first); b_ = plant.get(pid + 1, last); u = (fr - duty) / (1 - duty)
                pt = a_[0].lerp(b_[0], smooth(u)); yw = a_[1] + (b_[1] - a_[1]) * smooth(u)
                lf = (lift_h if limb[0] == "H" else lift_k) * math.sin(math.pi * u)
            keys.append((f, pt, yw, lf))
        for f, pt, yw, lf in keys:
            fs(f)
            if limb[0] == "H": quad_hand(limb[1], f, pt, yw, lift=lf)
            else: quad_knee(limb[1], f, pt, yw, lift=lf, scale=scale)
