"""MountainTunnel v004, step 4c: the last hand contacts the per-frame push could not settle.
blender -b --factory-startup in.blend --python 04c_clear_hands.py -- out.blend

1. 8a/8b (1379-1501): the man knelt on the wife's right hand (her fingertips came out through his trouser leg).
   Her right hand now rests beside her hip on the stretcher, inside the pole, clear of him (04_fix_hands skips it).
2. The man's three walks (4a 463-574, 9a turn 1502-1561, 11c 1747-1824): the arm swing brushed the fingertips through
   the trouser sides for 1-3 frames at a time. Both hands swing 6 cm further out to his sides (along the hip-to-shoulder side axis, so a forward swing
   still moves sideways) for the whole walk
   (eased over 6 frames at each end), so the fingertips pass beside the trousers, never through them.
3. 1150-1158: the wife's right fingertips touched her own skirt for one frame on the stretcher: 2 cm further out.
"""
import bpy, sys
from mathutils import Vector as V

OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
LOG = []

def fcurves(idb):
    out = []
    for layer in idb.animation_data.action.layers:
        for st in layer.strips:
            for cb in st.channelbags:
                out.extend(cb.fcurves)
    return out

def ik_fcs(rig, s):
    return sorted([fc for fc in fcurves(rig) if fc.data_path == f'pose.bones["IK_hand.{s}"].location'],
                  key=lambda f: f.array_index)

def bake(rig, s, frames, target_fn):
    """target_fn(f) -> world-space target for the IK hand at frame f (or None to keep); keys every frame"""
    pb = rig.pose.bones["IK_hand." + s]
    fcs = ik_fcs(rig, s)
    new = {}
    for f in frames:
        sc.frame_set(f)
        t = target_fn(f)
        if t is None:
            continue
        base = pb.location.copy(); M0 = pb.matrix.copy()
        Mn = M0.copy(); Mn.translation = rig.matrix_world.inverted() @ t
        pb.matrix = Mn
        new[f] = pb.location.copy()
        pb.location = base
    for f, v in new.items():
        for fc, x in zip(fcs, v):
            k = fc.keyframe_points.insert(f, x, options={"FAST"}); k.interpolation = "LINEAR"
    for fc in fcs:
        fc.update()
    return len(new)

def wpos(rig, bone, tail=False):
    pb = rig.pose.bones[bone]
    return rig.matrix_world @ (pb.tail if tail else pb.head)

# 1: 8a/8b: in v003 her right arm reached 0.5 m out to the side, at shoulder height, under the man's knee (her
#    fingertips came out through his trouser leg). Her right hand now rests beside her hip on the stretcher, just inside
#    the bamboo pole (pole at y -70.58, her hip at -70.77, deck top z 0.072): wrist at (42.20, -70.625, 0.14),
#    fingers toward her feet, clear of the pole and the man. Eased in/out over 4 frames.
W = bpy.data.objects["Wife"]
F0, F1, E = 1379, 1501, 4
REST = V((42.20, -70.625, 0.14))
def beside(f):
    w = 1.0 if F0 <= f <= F1 else 1.0 - min(abs(f - F0), abs(f - F1)) / (E + 1)
    sc.frame_set(f)
    hand = W.matrix_world @ W.pose.bones["IK_hand.R"].matrix.translation
    return hand.lerp(REST, w)
n1 = bake(W, "R", range(F0 - E, F1 + E + 1), beside)
LOG.append(f"wife R hand beside her hip inside the pole, {n1} frames 1375-1505")

# 2: the man's walks, hands 3.5 cm further out
M = bpy.data.objects["Man"]
for a, b in ((463, 574), (1502, 1561), (1747, 1824)):
    for s in "LR":
        def out_fn(f, a=a, b=b, s=s):
            ease = min(1.0, (f - a + 1) / 6.0, (b - f + 1) / 6.0)
            sc.frame_set(f)
            hand = M.matrix_world @ M.pose.bones["IK_hand." + s].matrix.translation
            root = wpos(M, "root")
            d = wpos(M, "upperarm01." + s) - root; d.z = 0     # his own side axis (sideways, not along the swing)
            if d.length < 1e-4:
                return None
            return hand + d.normalized() * 0.06 * max(0.0, ease)
        n2 = bake(M, s, range(a, b + 1), out_fn)
    LOG.append(f"man walk {a}-{b}: hands 6 cm out")

# 3: wife on the stretcher, one frame of fingertip on her skirt
def out_w(f):
    ease = min(1.0, (f - 1149) / 4.0, (1159 - f) / 4.0)
    sc.frame_set(f)
    hand = W.matrix_world @ W.pose.bones["IK_hand.R"].matrix.translation
    d = hand - wpos(W, "root"); d.z = 0
    return hand + d.normalized() * 0.02 * max(0.0, ease)
bake(W, "R", range(1150, 1159), out_w)
LOG.append("wife R hand 2 cm out 1150-1158")

sc.frame_set(1)
for l in LOG:
    print("CLEAR", l)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
