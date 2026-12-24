"""(from C27/C32, generalised) Cast loader + posing helpers for the Mixamo cast rigs (MAIN, OLDER, SECOND).
append_char -> root empty, rig, body.  IK arms with keyable targets, FK euler keys, finger presets, face beats, blinks."""
import bpy, math
from mathutils import Vector, Euler, Quaternion, Matrix
from slib import *

P = 'mixamorig:'

def append_char(blend, cname, target_coll, root_name):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == cname]
    c = bpy.data.collections[cname]; target_coll.children.link(c)
    rig = bpy.data.objects[cname + '_Rig']; body = bpy.data.objects[cname + '_Body']
    # strip the rig files' own IK helpers (we add ours), keep everything else
    for pb in rig.pose.bones:
        for cn in list(pb.constraints):
            if cn.type == 'IK' or (getattr(cn, 'target', None) is not None and cn.target != rig): pb.constraints.remove(cn)
    for o in list(c.objects):
        if o.type == 'EMPTY' and ('_IK_' in o.name or '_Pole_' in o.name): bpy.data.objects.remove(o)
    root = bpy.data.objects.new(root_name, None); c.objects.link(root); root.empty_display_size = 0.3
    off = rig.location.copy(); rig.parent = root; rig.location = off
    return root, rig, body, c

def iter_fc(idb):
    ad = getattr(idb, 'animation_data', None)
    if ad and ad.action: yield from iter_fcurves(ad.action)

# ---------------- IK
def add_ik(rig, coll_, tag):
    T = {}
    for s, S in (('R', 'Right'), ('L', 'Left')):
        tgt = bpy.data.objects.new(f'{tag}_IKT_{s}', None); tgt.empty_display_type = 'ARROWS'; tgt.empty_display_size = 0.05; coll_.objects.link(tgt)
        pole = bpy.data.objects.new(f'{tag}_IKP_{s}', None); pole.empty_display_size = 0.05; coll_.objects.link(pole)
        fa = rig.pose.bones[P + S + 'ForeArm']
        ik = fa.constraints.new('IK'); ik.name = 'IK'; ik.target = tgt; ik.pole_target = pole; ik.chain_count = 2
        ik.pole_angle = math.radians(0); ik.use_tail = True; ik.influence = 0.0
        hb = rig.pose.bones[P + S + 'Hand']
        cr = hb.constraints.new('COPY_ROTATION'); cr.name = 'HandRot'; cr.target = tgt; cr.influence = 0.0
        T[s] = (tgt, pole, ik, cr)
    return T

def key_ik(T, side, f, loc, rot_euler_deg, pole, infl=1.0, rot_infl=None):
    tgt, po, ik, cr = T[side]
    tgt.rotation_euler = Euler([math.radians(a) for a in rot_euler_deg], 'XYZ'); tgt.keyframe_insert('rotation_euler', frame=f)   # Blender 5: key each property right after setting it
    tgt.location = loc; tgt.keyframe_insert('location', frame=f)
    po.location = pole; po.keyframe_insert('location', frame=f)
    ik.influence = infl; ik.keyframe_insert('influence', frame=f)
    cr.influence = infl if rot_infl is None else rot_infl; cr.keyframe_insert('influence', frame=f)

def key_ik_m(T, side, f, loc, M3, pole, infl=1.0):
    """hand target from a world rotation matrix"""
    tgt, po, ik, cr = T[side]
    tgt.rotation_euler = M3.to_euler('XYZ'); tgt.keyframe_insert('rotation_euler', frame=f)
    tgt.location = loc; tgt.keyframe_insert('location', frame=f)
    po.location = pole; po.keyframe_insert('location', frame=f)
    ik.influence = infl; ik.keyframe_insert('influence', frame=f); cr.influence = infl; cr.keyframe_insert('influence', frame=f)

# ---------------- FK
def key_pose(rig, f, pose):
    for bn, e in pose.items():
        pb = rig.pose.bones[P + bn]
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Euler([math.radians(a) for a in e], 'XYZ').to_quaternion()
        pb.keyframe_insert('rotation_quaternion', frame=f)

FINGERS = ['Index', 'Middle', 'Ring', 'Pinky']
GRIPS = {'relaxed': (12, 14, 10, 8, (10, 5, 5)),
         'fist': (80, 95, 70, 85, (25, 30, 25)),
         'wrap': (62, 70, 50, 70, (30, 25, 15)),          # wrap grip on a handle
         'pinch': (45, 40, 25, 60, (30, 25, 20)),
         'cup': (30, 30, 20, 25, (20, 10, 10)),
         'flat': (4, 4, 2, 2, (5, 0, 0)),
         'open': (2, 0, 0, 2, (2, 0, 0)),
         'point': (0, 0, 0, 75, (20, 20, 10)),
         'thumb': (85, 95, 70, 85, (-25, -5, 0))}        # thumbs-up (thumb straight)
def grip(rig, f, side, preset):
    S = 'Right' if side == 'R' else 'Left'
    base, mid, tip, others, th = GRIPS[preset]
    for k, fn in enumerate(FINGERS):
        a = (base, mid, tip)
        if preset in ('pinch', 'point') and fn != 'Index': a = (others, others * 0.9, others * 0.6)
        for j in range(3):
            pb = rig.pose.bones.get(P + S + 'Hand' + fn + str(j + 1))
            if pb is None: continue
            pb.rotation_mode = 'QUATERNION'
            spread = (k - 1.5) * (4 if preset in ('flat', 'open') else 0)
            pb.rotation_quaternion = Euler((math.radians(-a[j]), 0, math.radians(spread) if j == 0 else 0), 'XYZ').to_quaternion()
            pb.keyframe_insert('rotation_quaternion', frame=f)
    for j in range(3):
        pb = rig.pose.bones.get(P + S + 'HandThumb' + str(j + 1))
        if pb is None: continue
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Euler((math.radians(-th[j]), 0, 0), 'XYZ').to_quaternion()
        pb.keyframe_insert('rotation_quaternion', frame=f)

# ---------------- face
FACE_KEYS = ['eyes_wide', 'brows_up', 'brows_down', 'brows_angry', 'brows_sad', 'smile', 'smile_L', 'smile_R', 'frown',
             'vis_A', 'vis_E', 'vis_O', 'vis_M', 'happy', 'sad', 'angry', 'surprised', 'stubborn', 'annoyed', 'regret']
EXPR = {
    'neutral': {}, 'calm': {'smile': 0.15},
    'halfsmile': {'smile': 0.45, 'brows_up': 0.3}, 'smile': {'smile': 0.7, 'happy': 0.3},
    'talk_A': {'vis_A': 0.45, 'brows_up': 0.25}, 'talk_E': {'vis_E': 0.5, 'smile': 0.2}, 'talk_O': {'vis_O': 0.45, 'brows_up': 0.2},
    'talk_M': {'vis_M': 0.6}, 'talk_up': {'vis_A': 0.35, 'brows_up': 0.6, 'smile': 0.25},
    'worried': {'brows_sad': 0.7, 'frown': 0.3}, 'wince': {'brows_down': 0.6, 'brows_angry': 0.3, 'smile_R': 0.3, 'vis_E': 0.3},
    'wince_smile': {'brows_sad': 0.4, 'smile_L': 0.5, 'vis_E': 0.2},
    'focus': {'brows_down': 0.55, 'brows_angry': 0.25, 'vis_M': 0.25}, 'squint': {'brows_down': 0.8, 'brows_angry': 0.35, 'vis_M': 0.3},
    'surprise': {'surprised': 0.9, 'eyes_wide': 0.6, 'brows_up': 0.6}, 'disbelief': {'brows_up': 1.0, 'eyes_wide': 0.4, 'vis_O': 0.2},
    'stern': {'stubborn': 0.6, 'brows_down': 0.4}, 'press': {'vis_M': 0.8, 'brows_down': 0.4, 'frown': 0.3},
    'relief': {'happy': 0.7, 'brows_up': 0.4}, 'proud': {'happy': 0.95, 'brows_up': 0.45, 'smile': 0.3},
    'laugh': {'happy': 1.2, 'vis_A': 0.35, 'brows_up': 0.5}, 'think': {'brows_up': 0.5, 'smile_L': 0.3, 'vis_M': 0.3},
    'warm': {'happy': 0.65, 'smile': 0.2}, 'grin': {'happy': 1.0, 'smile': 0.5, 'brows_up': 0.4},
    'eyeswide': {'eyes_wide': 0.8, 'brows_up': 0.5}, 'sleep': {'brows_sad': 0.1},
    'delight': {'brows_up': 0.9, 'happy': 0.8, 'eyes_wide': 0.3},
}
def face_beats(body, beats, f_end, cap=None):
    """beats: [(frame, expr, ramp)]. cap: dict key->max value (rig limits)."""
    kb = body.data.shape_keys.key_blocks
    cur = {k: 0.0 for k in FACE_KEYS}
    def key_all(f, vals):
        for k in FACE_KEYS:
            if k in kb:
                v = vals.get(k, 0.0)
                if cap and k in cap: v = min(v, cap[k])
                kb[k].value = v; kb[k].keyframe_insert('value', frame=f)
    key_all(1, cur)
    for f, name, ramp in sorted(beats):
        key_all(f, cur)
        new = {k: 0.0 for k in FACE_KEYS}; new.update(EXPR[name])
        key_all(f + ramp, new); cur = new
    key_all(f_end, cur)

def eyelid(body, side_keys, keys):
    """keys: [(frame, value)] for the given blink keys (e.g. a closed right lid, or sleep)"""
    kb = body.data.shape_keys.key_blocks
    for f, v in keys:
        for k in side_keys:
            kb[k].value = v; kb[k].keyframe_insert('value', frame=f)

def blinks(body, frames, keys=('blink_L', 'blink_R'), hold=None):
    kb = body.data.shape_keys.key_blocks
    for f in frames:
        for k in keys:
            for ff, v in ((f - 1, 0.0), (f + 3, 1.0), (f + 5, 1.0), (f + 10, 0.0)):
                kb[k].value = v; kb[k].keyframe_insert('value', frame=ff)
