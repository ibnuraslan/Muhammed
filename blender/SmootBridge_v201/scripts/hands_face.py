"""Hands (finger grip presets, from C27 char.py) and MAIN face beats/blinks (cast v2 face keys)."""
import bpy, math
from mathutils import Euler
P = 'mixamorig:'
FINGERS = ['Index', 'Middle', 'Ring', 'Pinky']
def grip(rig, f, side, preset):
    """finger presets (curl = negative local X on this rig). Keys every finger bone at f."""
    S = 'Right' if side == 'R' else 'Left'; sg = 1 if side == 'R' else 1
    c = {'relaxed': (12, 14, 10, 8, (10, 5, 5)),
         'fist': (80, 95, 70, 85, (25, 30, 25)),          # knife handle fist (handle fills the gaps)
         'pinch': (45, 40, 25, 60, (30, 25, 20)),          # index + thumb pinch, others tucked
         'cup': (30, 30, 20, 25, (20, 10, 10)),            # cupping a fruit
         'flat': (4, 4, 2, 2, (5, 0, 0)),                  # open palm (present / on trunk)
         'thumbpress': (55, 60, 40, 60, (5, 0, 0)),
         'point': (0, 0, 0, 75, (20, 20, 10))}[preset]
    base, mid, tip, others, th = c
    for k, fn in enumerate(FINGERS):
        a = (base, mid, tip)
        if preset in ('pinch', 'point') and fn != 'Index': a = (others, others * 0.9, others * 0.6)
        for j in range(3):
            pb = rig.pose.bones[P + S + 'Hand' + fn + str(j + 1)]; pb.rotation_mode = 'QUATERNION'
            spread = (k - 1.5) * (3 if preset == 'flat' else 0)
            pb.rotation_quaternion = Euler((math.radians(-a[j] * sg), 0, math.radians(spread) if j == 0 else 0), 'XYZ').to_quaternion()
            pb.keyframe_insert('rotation_quaternion', frame=f)
    for j in range(3):
        pb = rig.pose.bones[P + S + 'HandThumb' + str(j + 1)]; pb.rotation_mode = 'QUATERNION'
        if preset == 'pinch' and side == 'R':   # solved: thumb tip meets index tip within 2.4 mm
            e = (48, -48, -40) if j == 0 else (-28, 0, 0)
            pb.rotation_quaternion = Euler([math.radians(v) for v in e], 'XYZ').to_quaternion()
        else:
            pb.rotation_quaternion = Euler((math.radians(-th[j]), 0, 0), 'XYZ').to_quaternion()
        pb.keyframe_insert('rotation_quaternion', frame=f)

FACE_KEYS = ['eyes_wide', 'brows_up', 'brows_down', 'brows_angry', 'brows_sad', 'smile', 'smile_L', 'smile_R', 'frown',
             'vis_A', 'vis_E', 'vis_O', 'vis_M', 'happy', 'sad', 'angry', 'surprised', 'stubborn', 'annoyed', 'regret']
EXPR = {
    'neutral': {},
    'focus': {'brows_down': 0.55, 'brows_angry': 0.25, 'vis_M': 0.25},
    'squint': {'brows_down': 0.8, 'brows_angry': 0.35, 'smile_R': 0.25, 'vis_M': 0.3},
    'concentrate': {'brows_down': 0.6, 'smile_L': 0.35, 'vis_M': 0.4},
    'aha': {'brows_up': 1.0, 'eyes_wide': 0.5, 'smile': 0.35, 'vis_O': 0.25},
    'knowing': {'smile_L': 0.6, 'smile': 0.25, 'brows_up': 0.45},
    'halfsmile': {'smile': 0.45, 'brows_up': 0.3},
    'determined': {'brows_down': 0.45, 'stubborn': 0.5, 'smile': 0.2},
    'hopeful': {'brows_sad': 0.4, 'brows_up': 0.5, 'smile': 0.2},
    'relief': {'happy': 0.7, 'brows_up': 0.4},
    'awe': {'surprised': 1.25, 'eyes_wide': 0.6, 'brows_up': 0.4},   # caricature peak x1.25
    'awe_smile': {'surprised': 0.5, 'happy': 0.6, 'brows_up': 0.6},
    'proud': {'happy': 1.2, 'brows_up': 0.6, 'smile': 0.5, 'vis_A': 0.12},
    'proud_peak': {'happy': 1.35, 'brows_up': 0.7, 'eyes_wide': 0.25},
    'effort': {'brows_down': 0.4, 'vis_E': 0.35, 'stubborn': 0.3},
    'wipe_tired': {'brows_sad': 0.45, 'vis_O': 0.3, 'sad': 0.2},
    'warm': {'happy': 0.65, 'smile': 0.2},
    'grin': {'happy': 1.25, 'smile': 0.75, 'brows_up': 0.65, 'vis_A': 0.22, 'eyes_wide': 0.1},
    'grin_big': {'happy': 1.5, 'smile': 0.85, 'brows_up': 0.9, 'vis_A': 0.38, 'eyes_wide': 0.3},
    'laugh': {'happy': 1.5, 'vis_A': 0.7, 'brows_up': 0.8, 'smile': 0.6},
    'smirk': {'smile_L': 1.0, 'smile': 0.4, 'brows_up': 0.45, 'happy': 0.4},
    'wow': {'surprised': 1.3, 'eyes_wide': 0.7, 'brows_up': 0.7, 'vis_O': 0.4},
    'jawdrop': {'surprised': 1.3, 'eyes_wide': 0.8, 'brows_up': 0.8, 'vis_A': 0.8},
    'sheepish': {'smile': 0.5, 'brows_sad': 0.4, 'brows_up': 0.2},
    'puff': {'vis_M': 0.8, 'brows_up': 0.3, 'eyes_wide': 0.2},
    'weary': {'brows_sad': 0.5, 'sad': 0.25, 'smile_R': 0.3},
    'squint_up': {'brows_down': 0.6, 'smile': 0.3},
    'no': {'brows_down': 0.3, 'smile_L': 0.5, 'frown': 0.2},
    'whistle': {'vis_O': 0.8, 'brows_up': 0.5},
}
def face_beats(body, beats, f_end):
    kb = body.data.shape_keys.key_blocks
    cur = {k: 0.0 for k in FACE_KEYS}
    def key_all(f, vals):
        for k in FACE_KEYS:
            if k in kb:
                kb[k].value = vals.get(k, 0.0); kb[k].keyframe_insert('value', frame=f)
    key_all(1, cur)
    for f, name, ramp in sorted(beats):
        key_all(f, cur)
        new = {k: 0.0 for k in FACE_KEYS}; new.update(EXPR[name])
        key_all(f + ramp, new); cur = new
    key_all(f_end, cur)

def blinks(body, frames):
    kb = body.data.shape_keys.key_blocks
    for f in frames:
        for k in ('blink_L', 'blink_R'):
            for ff, v in ((f - 1, 0.0), (f + 3, 1.0), (f + 5, 1.0), (f + 10, 0.0)):
                kb[k].value = v; kb[k].keyframe_insert('value', frame=ff)
