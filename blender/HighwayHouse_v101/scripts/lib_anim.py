"""Pose/animation helpers for the hand-built cast rigs (01_rig.py). exec() this file."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion
R_ = math.radians
AX = {'X': Vector((1, 0, 0)), 'Y': Vector((0, 1, 0)), 'Z': Vector((0, 0, 1))}
def rotw(seq):
    M = Matrix.Identity(3)
    for ax, d in seq: M = Matrix.Rotation(R_(d), 3, AX[ax]) @ M
    return M
def qkey(rig, n, f, seq, interp=None):
    """rotate bone n (relative to its parent, in rest armature-space axes) by seq [(axis,deg),...]"""
    R = rig.data.bones[n].matrix_local.to_3x3().normalized()
    q = (R.inverted() @ rotw(seq) @ R).to_quaternion()
    pb = rig.pose.bones[n]
    if pb.rotation_quaternion.dot(q) < 0: q = -q
    pb.rotation_quaternion = q; pb.keyframe_insert('rotation_quaternion', frame=f, group=n)
def lkey(rig, n, f, loc):
    """bone head offset in armature axes (for unrotated parent chain: root / foot_ik)"""
    R = rig.data.bones[n].matrix_local.to_3x3().normalized()
    pb = rig.pose.bones[n]; pb.location = R.inverted() @ Vector(loc); pb.keyframe_insert('location', frame=f, group=n)
def okey(obj, f, loc=None, rz=None, const=True):
    if loc is not None: obj.location = loc; obj.keyframe_insert('location', frame=f)
    if rz is not None: obj.rotation_euler = (0, 0, R_(rz)); obj.keyframe_insert('rotation_euler', frame=f)
def rest_ankle(rig, side):
    return rig.data.bones['foot_ik'+side].head_local.copy()
def pose(rig, f, P):
    """P: dict bone -> seq ; special keys: 'root' -> loc, 'foot_ik.L/R' -> loc offset"""
    for n, v in P.items():
        if n in ('root', 'foot_ik.L', 'foot_ik.R'): lkey(rig, n, f, v)
        else: qkey(rig, n, f, v)
# --- standard poses (Leo faces -Y; +X rotation tips a down-pointing bone backward)
IDLE = {'upperarm.L': [('Y', -7), ('X', -3)], 'upperarm.R': [('Y', 7), ('X', -3)],
        'forearm.L': [('X', -12)], 'forearm.R': [('X', -12)], 'hand.L': [], 'hand.R': [],
        'hips': [], 'spine': [], 'chest': [], 'neck': [], 'head': []}
def idle(rig, f, extra=None, breathe=0.0):
    P = {k: list(v) for k, v in IDLE.items()}
    if breathe: P['chest'] = [('X', -breathe)]
    if extra:
        for k, v in extra.items(): P[k] = v
    pose(rig, f, P)
def walk(rig, f0, nsteps, stride=0.62, steps_per_s=1.8, fps=60, crouch=0.0, start_left=True, lean=0.0, swing=18, droop=0.0):
    """Walk along armature -Y from the rest stance. Keys root + foot_ik with planted feet (no slide). Returns end frame.
    crouch: 0..1 lowers the hips, bends knees and torso. droop: head down (deg)."""
    T = fps/steps_per_s
    dz = -0.30*crouch; lift = 0.09 + 0.03*crouch
    feet = {'.L': 0.0, '.R': 0.0}
    order = ['.L', '.R'] if start_left else ['.R', '.L']
    lkey(rig, 'root', f0, (0, 0, 0 if crouch == 0 else dz))
    for k in range(nsteps):
        s = order[k % 2]; o = order[(k+1) % 2]; f = f0 + k*T
        y0 = feet[s]
        if k == nsteps-1: y1 = feet[o]
        elif k == 0: y1 = y0 - stride*0.5
        else: y1 = feet[o] - stride*0.5
        lkey(rig, 'foot_ik'+s, f, (0, y0, 0)); qkey(rig, 'foot_ik'+s, f, [])
        lkey(rig, 'foot_ik'+s, f+T*0.5, (0, (y0+y1)/2, lift)); qkey(rig, 'foot_ik'+s, f+T*0.5, [('X', 10)])
        lkey(rig, 'foot_ik'+s, f+T*0.92, (0, y1, 0)); qkey(rig, 'foot_ik'+s, f+T*0.92, [])
        lkey(rig, 'foot_ik'+o, f, (0, feet[o], 0)); lkey(rig, 'foot_ik'+o, f+T*0.92, (0, feet[o], 0))
        feet[s] = y1
        ym = (feet['.L']+feet['.R'])/2
        lkey(rig, 'root', f+T*0.5, (0, (ym + (y0+feet[o])/2)/2 - 0.02, dz+0.02))
        lkey(rig, 'root', f+T, (0, ym - (0.08 if k < nsteps-1 else 0), dz))
        fwd = 'upperarm.R' if s == '.L' else 'upperarm.L'; back = 'upperarm.L' if s == '.L' else 'upperarm.R'
        ab = 6 + 12*crouch
        qkey(rig, fwd, f+T*0.5, [('Y', -ab if '.L' in fwd else ab), ('X', -swing - 22*crouch)])
        qkey(rig, back, f+T*0.5, [('Y', -ab if '.L' in back else ab), ('X', swing*0.8 - 22*crouch)])
        qkey(rig, 'forearm.L', f+T*0.5, [('X', -24 if fwd == 'upperarm.L' else -10)])
        qkey(rig, 'forearm.R', f+T*0.5, [('X', -24 if fwd == 'upperarm.R' else -10)])
        qkey(rig, 'hips', f+T*0.5, [('Z', 4 if s == '.L' else -4)])
        qkey(rig, 'chest', f+T*0.5, [('X', (lean+22*crouch)), ('Z', -5 if s == '.L' else 5)])
        qkey(rig, 'head', f+T*0.5, [('X', -14*crouch + droop)])
        qkey(rig, 'neck', f+T*0.5, [('X', droop*0.5)])
    fe = f0 + nsteps*T
    ab = 6 + 12*crouch
    idle(rig, fe, {'chest': [('X', (lean+22*crouch))], 'head': [('X', -14*crouch+droop)], 'neck': [('X', droop*0.5)],
                   'upperarm.L': [('Y', -ab), ('X', -3-22*crouch)], 'upperarm.R': [('Y', ab), ('X', -3-22*crouch)]})
    return fe, feet['.L']
