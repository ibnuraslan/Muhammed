"""Skiing and acting helpers for MAIN (all IK targets are ROOT-local)."""
import bpy, math
from mathutils import Vector, Matrix, Euler, Quaternion
from lib import *
from char import *
from skier import hand_basis, wrist_for_grip, C_FIST

SH = {'L': Vector((-0.035, 0.18, 1.42)), 'R': Vector((-0.035, -0.18, 1.42))}
PIVOT = Vector((-0.03, 0.0, 1.0))

def shoulder(side, lean_deg, drop=0.0):
    v = SH[side] - PIVOT
    a = math.radians(lean_deg)
    v = Vector((v.x * math.cos(a) + v.z * math.sin(a), v.y, -v.x * math.sin(a) + v.z * math.cos(a)))
    return PIVOT + v + Vector((0, 0, drop))

def key_spine(rig, f, lean, side_bend=0.0, twist=0.0, head_pitch=0.0, head_yaw=0.0, head_roll=0.0):
    """forward lean (deg) shared over Spine/Spine1/Spine2 (+X = forward on this rig); the head counters to keep the eyes up."""
    key_pose(rig, f, {'Spine': (lean * 0.45, twist * 0.3, side_bend * 0.4), 'Spine1': (lean * 0.33, twist * 0.35, side_bend * 0.3),
                      'Spine2': (lean * 0.22, twist * 0.35, side_bend * 0.3),
                      'Neck': (-lean * 0.35 + head_pitch * 0.4, head_yaw * 0.4, head_roll * 0.4),
                      'Head': (-lean * 0.3 + head_pitch * 0.6, head_yaw * 0.6, head_roll * 0.6)})

def key_hand_grip(S, side, f, grip, pole_dir, lean, infl=1.0, pole_out=0.55):
    """hand IK so the pole fist sits at grip (root-local) with the pole along pole_dir."""
    sh = shoulder(side, lean)
    sg = 1 if side == 'L' else -1
    elbow = sh + (grip - sh) * 0.5 + Vector((-0.10, sg * 0.10, -0.02))
    fa = (grip - elbow)
    M = hand_basis(fa, pole_dir)
    wr = wrist_for_grip(grip, M)
    pole = sh + Vector((-0.45, sg * pole_out, -0.25))
    key_ik(S['T'], side, f, wr, eul_cont(S, side, M), pole, infl)

_PREV = {}
def eul_cont(S, side, M):
    """euler continuous with the previous key of the same target (no 360-degree flips between keys)"""
    k = (id(S['rig']), side)
    e = M.to_euler('XYZ', _PREV[k]) if k in _PREV else M.to_euler('XYZ')
    _PREV[k] = e.copy()
    return [math.degrees(v) for v in e]

def key_hand_free(S, side, f, wrist, M_rot, pole, infl=1.0):
    key_ik(S['T'], side, f, wrist, eul_cont(S, side, M_rot), pole, infl)

def double_pole(S, f0, f1, period=40, phase=0, bob=1.0):
    """double-poling cycle keys between f0 and f1 (both poles plant together, body folds over them)."""
    rig = S['rig']
    P = [  # (phase frac, lean, grip x, grip z, tip x, rig dz, knee)
        (0.00, 10, 0.48, 1.18, 0.20, -0.03),
        (0.28, 34, 0.12, 0.88, 0.05, -0.10),
        (0.50, 30, -0.38, 0.80, -0.55, -0.07),
        (0.75, 12, 0.10, 1.00, -0.30, -0.03),
    ]
    f = f0 - ((f0 - phase) % period)
    while f <= f1 + period:
        for fr, lean, gx, gz, tx, dz in P:
            ff = int(round(f + fr * period))
            if ff < f0 - 2 or ff > f1 + 2: continue
            key_spine(rig, ff, lean)
            for side, sg in (('L', 1), ('R', -1)):
                grip = Vector((gx, sg * 0.30, gz))
                tip = Vector((tx, sg * 0.40, 0.0))
                key_hand_grip(S, side, ff, grip, tip - grip, lean)
            rig.location = (0, 0, dz * bob); rig.keyframe_insert('location', frame=ff)
        f += period

def tuck(S, f, lean=40, low=-0.22):
    rig = S['rig']
    key_spine(rig, f, lean)
    for side, sg in (('L', 1), ('R', -1)):
        grip = Vector((0.42, sg * 0.25, 0.80)); tip = Vector((-0.85, sg * 0.32, 0.25))
        key_hand_grip(S, side, f, grip, tip - grip, lean)
    rig.location = (0, 0, low); rig.keyframe_insert('location', frame=f)

def stand_poles(S, f, lean=4):
    """standing on skis, poles planted beside the boots, hands on the grips at hip height"""
    rig = S['rig']
    key_spine(rig, f, lean)
    for side, sg in (('L', 1), ('R', -1)):
        grip = Vector((0.20, sg * 0.36, 1.02)); tip = Vector((0.25, sg * 0.42, 0.0))
        key_hand_grip(S, side, f, grip, tip - grip, lean)
    rig.location = (0, 0, -0.02); rig.keyframe_insert('location', frame=f)

def key_root(S, f, loc, yaw=0.0, pitch=0.0, roll=0.0, interp=None):
    r = S['root']; r.location = loc; r.rotation_euler = Euler((math.radians(roll), math.radians(pitch), math.radians(yaw)), 'XYZ')
    r.keyframe_insert('location', frame=f); r.keyframe_insert('rotation_euler', frame=f)

def root_world(S, f):
    sc = bpy.context.scene; cur = sc.frame_current
    sc.frame_set(f); M = S['root'].matrix_world.copy(); sc.frame_set(cur); return M
