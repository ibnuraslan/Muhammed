"""MAIN pose library (body-frame relative rotations, see body.py conventions) + orientations."""
import math
from mathutils import Matrix, Vector
from body import E

def ORIENT_STAND(yaw=0.0):
    """upright, facing yaw (0 = +X, 90 = +Y)"""
    return Matrix.Rotation(math.radians(yaw), 3, 'Z')

def ORIENT_PRONE(head_dir_deg=90.0, roll=0.0):
    """lying face-down, head toward head_dir (90 = +Y): body X->-Z, Z->head dir, Y (his left) -> head dir rotated -90"""
    h = Matrix.Rotation(math.radians(head_dir_deg - 90), 3, 'Z')
    M = Matrix(((0, -1, 0), (0, 0, 1), (-1, 0, 0)))   # columns: X->(0,0,-1), Y->(-1,0,0), Z->(0,1,0)
    return h @ M @ Matrix.Rotation(math.radians(roll), 3, 'Z')

def ORIENT_TILT(pitch_deg, yaw=90.0):
    """standing body tipped forward by pitch about his left axis (0 = upright, 90 = prone), facing yaw"""
    return Matrix.Rotation(math.radians(yaw), 3, 'Z') @ Matrix.Rotation(math.radians(pitch_deg), 3, 'Y')

def merge(*ds):
    out = {}
    for d in ds:
        out.update(d)
    return {k: (E(*v) if isinstance(v, tuple) else v) for k, v in out.items()}

ARMS_RELAX = {'LeftArm': (0, -6, 0), 'LeftForeArm': (0, -14, 0), 'RightArm': (0, -6, 0), 'RightForeArm': (0, -14, 0),
              'LeftHand': (0, 0, 0), 'RightHand': (0, 0, 0)}
LEGS_STAND = {'LeftUpLeg': (0, 0, 0), 'LeftLeg': (0, 2, 0), 'RightUpLeg': (0, 0, 0), 'RightLeg': (0, 2, 0)}

def stand(head=(0, 0, 0), lean=0.0, arms=None):
    hp, hy, hr = head
    return merge(LEGS_STAND, ARMS_RELAX, arms or {},
                 {'Spine': (0, lean * 0.4, 0), 'Spine1': (0, lean * 0.3, 0), 'Spine2': (0, lean * 0.3, 0),
                  'Neck': (hr * 0.4, hp * 0.4, hy * 0.4), 'Head': (hr * 0.6, hp * 0.6, hy * 0.6)})

def kneel1(head=(0, 0, 0), lean=0.0):
    """right knee down, left foot planted forward, torso upright (lean>0 bends forward from the hips), hands resting / hanging"""
    hp, hy, hr = head
    return merge(ARMS_RELAX, {
        'RightUpLeg': (0, 5, 0), 'RightLeg': (0, 88, 0), 'RightFoot': (0, 40, 0),
        'LeftUpLeg': (0, -85, 0), 'LeftLeg': (0, 88, 0), 'LeftFoot': (0, -5, 0),
        'Hips': (0, lean * 0.5, 0), 'RightUpLeg': (0, 5 - lean * 0.5, 0), 'LeftUpLeg': (0, -85 - lean * 0.5, 0),
        'Spine': (0, 6 + lean * 0.2, 0), 'Spine1': (0, 4 + lean * 0.2, 0), 'Spine2': (0, 2 + lean * 0.1, 0),
        'LeftArm': (0, -20, 0), 'LeftForeArm': (0, -40, 0), 'RightArm': (0, -8, 0), 'RightForeArm': (0, -18, 0),
        'Neck': (hr * 0.4, hp * 0.4, hy * 0.4), 'Head': (hr * 0.6, hp * 0.6, hy * 0.6)})

def allfours(head=(0, 0, 0)):
    """with ORIENT_PRONE: thighs straight down to the knees, shins back on the ground, arms straight down to the palms"""
    hp, hy, hr = head
    return merge({
        'RightUpLeg': (0, -88, 0), 'RightLeg': (0, 92, 0), 'RightFoot': (0, 45, 0),
        'LeftUpLeg': (0, -88, 0), 'LeftLeg': (0, 92, 0), 'LeftFoot': (0, 45, 0),
        'Spine': (0, -4, 0), 'Spine1': (0, -4, 0), 'Spine2': (0, -2, 0),
        'RightArm': (6, -84, 0), 'RightForeArm': (0, -4, 0), 'RightHand': (0, 0, -80),
        'LeftArm': (-6, -84, 0), 'LeftForeArm': (0, -4, 0), 'LeftHand': (0, 0, 80),
        'Neck': (hr * 0.4, -20 + hp * 0.4, hy * 0.4), 'Head': (hr * 0.6, -15 + hp * 0.6, hy * 0.6)})

def sphinx(head=(0, 0, 0)):
    """with ORIENT_PRONE: hips + legs flat, chest up on the forearms, chin up, face to camera"""
    hp, hy, hr = head
    return merge({
        'RightUpLeg': (0, 0, 0), 'RightLeg': (0, 4, 0), 'RightFoot': (0, 55, 0),
        'LeftUpLeg': (0, 0, 0), 'LeftLeg': (0, 4, 0), 'LeftFoot': (0, 55, 0),
        'Spine': (0, -12, 0), 'Spine1': (0, -12, 0), 'Spine2': (0, -8, 0),
        'RightArm': (8, -100, 0), 'RightForeArm': (0, -38, 0), 'RightHand': (0, 20, -80),
        'LeftArm': (-8, -100, 0), 'LeftForeArm': (0, -38, 0), 'LeftHand': (0, 20, 80),
        'Neck': (hr * 0.4, -18 + hp * 0.4, hy * 0.4), 'Head': (hr * 0.6, -14 + hp * 0.6, hy * 0.6)})

def pushup(head=(0, 0, 0)):
    """with ORIENT_PRONE: straight body on toes, arms extended under the shoulders"""
    hp, hy, hr = head
    return merge({
        'RightUpLeg': (0, 0, 0), 'RightLeg': (0, 2, 0), 'RightFoot': (0, -30, 0),
        'LeftUpLeg': (0, 0, 0), 'LeftLeg': (0, 2, 0), 'LeftFoot': (0, -30, 0),
        'Spine': (0, -2, 0), 'Spine1': (0, -2, 0), 'Spine2': (0, 0, 0),
        'RightArm': (8, -80, 0), 'RightForeArm': (0, -6, 0), 'RightHand': (0, 0, -80),
        'LeftArm': (-8, -80, 0), 'LeftForeArm': (0, -6, 0), 'LeftHand': (0, 0, 80),
        'Neck': (hr * 0.4, -16 + hp * 0.4, hy * 0.4), 'Head': (hr * 0.6, -12 + hp * 0.6, hy * 0.6)})

def plank_fall(head=(0, 0, 0)):
    """straight body falling forward (use ORIENT_TILT), arms coming forward to catch"""
    hp, hy, hr = head
    return merge(LEGS_STAND, {
        'RightArm': (6, -70, 0), 'RightForeArm': (0, -20, 0), 'LeftArm': (-6, -70, 0), 'LeftForeArm': (0, -20, 0),
        'RightHand': (0, 0, -60), 'LeftHand': (0, 0, 60),
        'Neck': (hr * 0.4, -12 + hp * 0.4, hy * 0.4), 'Head': (hr * 0.6, -10 + hp * 0.6, hy * 0.6)})

def step(phase, side='L', head=(0, 0, 0), arm_swing=1.0):
    """walk keys: phase 'contact' (stepping leg forward, heel down) or 'pass' (swing leg passing, knee up)"""
    hp, hy, hr = head
    a, b = ('Left', 'Right') if side == 'L' else ('Right', 'Left')
    sw = 18 * arm_swing
    if phase == 'contact':
        legs = {a + 'UpLeg': (0, -24, 0), a + 'Leg': (0, 6, 0), a + 'Foot': (0, -12, 0),
                b + 'UpLeg': (0, 14, 0), b + 'Leg': (0, 14, 0), b + 'Foot': (0, 18, 0)}
        arms = {a + 'Arm': (0, sw, 0), b + 'Arm': (0, -sw, 0), a + 'ForeArm': (0, -10, 0), b + 'ForeArm': (0, -26, 0)}
    else:
        legs = {a + 'UpLeg': (0, 2, 0), a + 'Leg': (0, 4, 0), a + 'Foot': (0, 0, 0),
                b + 'UpLeg': (0, -28, 0), b + 'Leg': (0, 55, 0), b + 'Foot': (0, 10, 0)}
        arms = {a + 'Arm': (0, -2, 0), b + 'Arm': (0, 2, 0), a + 'ForeArm': (0, -16, 0), b + 'ForeArm': (0, -16, 0)}
    return merge(ARMS_RELAX, legs, arms, {'Spine': (0, 2, 0), 'Spine1': (0, 1, 0),
                                         'Neck': (hr * 0.4, hp * 0.4, hy * 0.4), 'Head': (hr * 0.6, hp * 0.6, hy * 0.6)})


import os as _os
SQ_AB, SQ_FL, SQ_LK, SQ_FA = (float(x) for x in _os.environ.get('SQARM', '30,-40,0.4,-60').split(','))
def squat(head=(0, 0, 0), lean=30.0, knees=1.0, spread=10.0):
    """deep squat on the balls of the feet (heels up), knees forward and a little apart, torso leaning forward from the hips
    (NATURAL POSTURE RULE: no kneeling to work or wait)"""
    hp, hy, hr = head
    k = knees
    ab = 8 + (SQ_AB - 8) * min(1.0, max(0.0, (lean - 20) / 42))   # arms out past the thighs only in the deep lean
    return merge(ARMS_RELAX, {
        'Hips': (0, lean * 0.45, 0),
        'RightUpLeg': (-spread, -112 * k - lean * 0.45, 0), 'RightLeg': (0, 128 * k, 0), 'RightFoot': (0, -38 * k, spread * 0.6),
        'LeftUpLeg': (spread, -112 * k - lean * 0.45, 0), 'LeftLeg': (0, 128 * k, 0), 'LeftFoot': (0, -38 * k, -spread * 0.6),
        'Spine': (0, lean * 0.25, 0), 'Spine1': (0, lean * 0.2, 0), 'Spine2': (0, lean * 0.1, 0),
        'LeftArm': (ab, SQ_FL - lean * SQ_LK, 0), 'LeftForeArm': (0, SQ_FA, 0), 'RightArm': (-ab, SQ_FL - lean * SQ_LK, 0), 'RightForeArm': (0, SQ_FA, 0),
        'Neck': (hr * 0.4, hp * 0.4, hy * 0.4), 'Head': (hr * 0.6, hp * 0.6, hy * 0.6)})
