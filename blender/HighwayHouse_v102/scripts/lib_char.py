"""Character helpers: append rigged cast, root motion, NLA strips, face beats, blinks, additive head/eye turns."""
import bpy, math
from mathutils import Vector, Euler, Quaternion
from lib import *

def append_char(blend, coll_name, target, rest_yaw=0.0, actions_blend=None):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == coll_name]
        if not actions_blend: dst.actions = [a for a in src.actions]
    if actions_blend:
        with bpy.data.libraries.load(actions_blend, link=False) as (src, dst):
            dst.actions = [a for a in src.actions if a.startswith(coll_name + '_')]
    c = bpy.data.collections[coll_name]
    target.children.link(c)
    rig = [o for o in c.all_objects if o.type == 'ARMATURE'][0]
    body = [o for o in c.all_objects if o.type == 'MESH' and o.data.shape_keys][0]
    root = bpy.data.objects.new(coll_name + '_ROOT', None); c.objects.link(root); root.empty_display_size = 0.3
    rig.parent = root; rig.rotation_euler = (0, 0, math.radians(rest_yaw))
    body = bpy.data.objects.get(coll_name + '_Body') or body
    return root, rig, body

# ---------------- root motion: list of (frame, x, y, yaw_deg[, z]); yaw 0 = facing -Y (Tripo rest), +90 = facing +X
def root_keys(root, keys, interp=None):
    for k in keys:
        f, x, y, yaw = k[:4]; z = k[4] if len(k) > 4 else 0.0
        root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(yaw))
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
    if interp:
        for fc in iter_fcurves(root.animation_data.action):
            for kp in fc.keyframe_points:
                f = int(round(kp.co.x))
                kp.interpolation = interp.get(f, 'BEZIER') if isinstance(interp, dict) else interp

def yaw_to(src, dst):
    """yaw (deg) that faces from src (x,y) to dst (x,y), with yaw 0 = facing -Y"""
    dx, dy = dst[0] - src[0], dst[1] - src[1]
    return math.degrees(math.atan2(dx, -dy))

# ---------------- NLA
def nla_track(rig, name):
    ad = rig.animation_data or rig.animation_data_create()
    t = ad.nla_tracks.get(name) or ad.nla_tracks.new(); t.name = name
    return t

def strip(track, action, start, end=None, repeat=None, blend_in=0, blend_out=0, blend='REPLACE', a0=None, a1=None, name=None, hold='NOTHING', influence=None):
    act = bpy.data.actions[action] if isinstance(action, str) else action
    s = track.strips.new(name or act.name, int(start), act)
    if a0 is not None: s.action_frame_start = a0
    if a1 is not None: s.action_frame_end = a1
    L = s.action_frame_end - s.action_frame_start
    if repeat is None and end is not None:
        s.repeat = max(0.01, (end - start) / max(L, 1))
    elif repeat is not None:
        s.repeat = repeat
    s.blend_in = blend_in; s.blend_out = blend_out; s.blend_type = blend
    s.extrapolation = hold
    s.use_auto_blend = False
    if influence is not None:
        s.use_animated_influence = True
    return s

# ---------------- face: shape key beats
FACE_KEYS = ['eyes_wide', 'brows_up', 'brows_down', 'brows_angry', 'brows_sad', 'smile', 'smile_L', 'smile_R', 'frown',
             'vis_A', 'vis_E', 'vis_O', 'vis_M', 'happy', 'sad', 'angry', 'surprised', 'stubborn', 'annoyed', 'regret']
EXPR = {
    'neutral': {},
    'content': {'smile': 0.25, 'happy': 0.1},
    'friendly': {'happy': 0.75, 'brows_up': 0.25},
    'sell': {'happy': 0.9, 'brows_up': 0.6, 'eyes_wide': 0.2},
    'surprise': {'surprised': 1.0},
    'suspicious': {'brows_down': 0.5, 'brows_angry': 0.3, 'frown': 0.2},
    'stubborn': {'stubborn': 1.0},
    'disappointed': {'brows_sad': 0.7, 'brows_up': 0.3, 'frown': 0.45},
    'proud': {'happy': 0.6, 'brows_up': 0.3},
    'smug': {'smile_L': 0.7, 'smile': 0.3, 'brows_up': 0.25},
    'annoyed': {'annoyed': 1.0},
    'angry': {'angry': 0.9},
    'tired': {'sad': 0.35, 'brows_sad': 0.4, 'frown': 0.3},
    'sad': {'sad': 0.85},
    'regret': {'regret': 1.0},
    'sigh': {'sad': 0.6, 'brows_sad': 0.6, 'vis_O': 0.25},
}
def face_beats(body, beats, f_end):
    """beats: list of (frame, expr_name, ramp_frames). Keys every FACE_KEY at the start (previous expr) and end of each ramp."""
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

def blinks(body, frames, dur=None):
    """standard blink 10 f: close 3, hold 2, open 5; (frame, 'slow') -> 20 f"""
    kb = body.data.shape_keys.key_blocks
    for item in frames:
        f, slow = (item, False) if isinstance(item, int) else (item[0], True)
        c, h, o = (5, 6, 9) if slow else (3, 2, 5)
        for k in ('blink_L', 'blink_R'):
            if k not in kb: continue
            for ff, v in ((f - 1, 0.0), (f + c, 1.0), (f + c + h, 1.0), (f + c + h + o, 0.0)):
                kb[k].value = v; kb[k].keyframe_insert('value', frame=ff)

def auto_blinks(explicit, f0, f1, gap=(130, 210), seed=1):
    import random
    rnd = random.Random(seed); allf = list(explicit)
    fr = [e if isinstance(e, int) else e[0] for e in explicit]
    f = f0 + 40
    while f < f1:
        if all(abs(f - e) > 70 for e in fr): allf.append(f)
        f += rnd.randint(*gap)
    return sorted(allf, key=lambda x: x if isinstance(x, int) else x[0])
