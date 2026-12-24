"""(from C27 FortyFruitTree_v201, adapted) The Grafter: append the rigged cast-v2 character, mustard tee, IK arms with keyable targets, FK pose helpers,
finger grips, face beats and blinks."""
import bpy, math
from mathutils import Vector, Euler, Quaternion, Matrix
from hlib import *
import hairfix

P = 'mixamorig:'

def append_grafter(blend, target_coll):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == 'Main']
    c = bpy.data.collections['Main']; c.name = 'Grafter'; target_coll.children.link(c)
    rig = bpy.data.objects['Main_Rig']; body = bpy.data.objects['Main_Body']
    root = bpy.data.objects.new('Grafter_ROOT', None); c.objects.link(root); root.empty_display_size = 0.3
    off = rig.location.copy(); rig.parent = root; rig.location = off     # rig file is recentred on the hips
    hairfix.apply()
    # mustard tee #C9961E through the cast v2 ShirtSwap group (folds kept)
    m = bpy.data.materials['Main_Shirt']
    for n in m.node_tree.nodes:
        if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
            n.inputs['Use Original'].default_value = 0.0
            n.inputs['Shirt Colour'].default_value = (*srgb('#C9961E'), 1)
    return root, rig, body

def root_keys(root, keys):
    """(frame, x, y, yaw_deg) ; yaw 0 = facing +X (Tripo rest of this rig), 90 = facing +Y. CONSTANT jumps (hidden in whips)."""
    for f, x, y, yaw in keys:
        root.location = (x, y, 0); root.rotation_euler = (0, 0, math.radians(yaw))
        root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
    for fc in iter_fcurves(root.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

# ---------------- IK rig (added once)
def add_ik(rig, coll_):
    T = {}
    for s, S in (('R', 'Right'), ('L', 'Left')):
        tgt = bpy.data.objects.new('IK_' + s, None); tgt.empty_display_type = 'ARROWS'; tgt.empty_display_size = 0.05; coll_.objects.link(tgt)
        pole = bpy.data.objects.new('Pole_' + s, None); pole.empty_display_size = 0.05; coll_.objects.link(pole)
        fa = rig.pose.bones[P + S + 'ForeArm']
        ik = fa.constraints.new('IK'); ik.name = 'IK'; ik.target = tgt; ik.pole_target = pole; ik.chain_count = 2
        ik.pole_angle = math.radians(0); ik.use_tail = True; ik.influence = 0.0
        hb = rig.pose.bones[P + S + 'Hand']
        cr = hb.constraints.new('COPY_ROTATION'); cr.name = 'HandRot'; cr.target = tgt; cr.influence = 0.0
        T[s] = (tgt, pole, ik, cr)
    return T

def key_ik(T, side, f, loc, rot_euler_deg, pole, infl=1.0, rot_infl=None):
    tgt, po, ik, cr = T[side]
    tgt.location = loc; tgt.rotation_euler = Euler([math.radians(a) for a in rot_euler_deg], 'XYZ'); po.location = pole
    tgt.keyframe_insert('location', frame=f); tgt.keyframe_insert('rotation_euler', frame=f); po.keyframe_insert('location', frame=f)
    ik.influence = infl; ik.keyframe_insert('influence', frame=f)
    cr.influence = infl if rot_infl is None else rot_infl; cr.keyframe_insert('influence', frame=f)

# ---------------- FK: rotations as local euler degrees on top of the rest pose
def key_pose(rig, f, pose, interp=None):
    for bn, e in pose.items():
        pb = rig.pose.bones[P + bn]
        pb.rotation_mode = 'QUATERNION'
        pb.rotation_quaternion = Euler([math.radians(a) for a in e], 'XYZ').to_quaternion()
        pb.keyframe_insert('rotation_quaternion', frame=f)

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
         'point': (0, 0, 0, 75, (20, 20, 10)),
         'phone': (-12, -8, -4, -12, (-25, -10, 0))}[preset]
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

# ---------------- face (keys from the cast v2 rig)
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
    'proud': {'happy': 0.95, 'brows_up': 0.45, 'smile': 0.3},
    'proud_peak': {'happy': 1.35, 'brows_up': 0.7, 'eyes_wide': 0.25},
    'effort': {'brows_down': 0.4, 'vis_E': 0.35, 'stubborn': 0.3},
    'wipe_tired': {'brows_sad': 0.45, 'vis_O': 0.3, 'sad': 0.2},
    'warm': {'happy': 0.65, 'smile': 0.2},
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
