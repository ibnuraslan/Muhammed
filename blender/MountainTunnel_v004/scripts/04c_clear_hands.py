"""MountainTunnel v004, step 4c: the last hand contacts the per-frame push could not settle.
blender -b --factory-startup in.blend --python 04c_clear_hands.py -- out.blend

1. 8a/8b (1379-1501): the man knelt on the wife's right hand (her fingertips came out through his trouser leg).
   Her right hand now lies flat beside her hip on the stretcher, inside the pole, clear of him (04_fix_hands skips it).
2b. The same walks: fingers 2-5 curl into a loose fist, so the fingertips tuck toward the palm, off the trouser side.
2. The man's three walks (4a 463-574, 9a turn 1502-1561, 11c 1747-1824): the v003 arm swing carried the hands across
   the front of his trousers (a hand at the crotch at 526) and through the trouser sides. Each hand is now kept at least
   28 cm out to its own side of his centre line for the whole walk
   (eased over 6 frames at each end), so the fingertips pass beside the trousers, never through them.
3. 1150-1158: the wife's right fingertips touched her own skirt for one frame on the stretcher: 2 cm further out.
"""
import bpy, sys, os, math
from mathutils import Vector as V, Quaternion
PIPE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "pipeline")
HP = {"bpy": bpy, "math": math, "__name__": "hp"}
exec("from mathutils import Vector, Matrix, Euler, Quaternion\nV = Vector", HP)
exec(open(os.path.join(PIPE, "anim_lib.py")).read(), HP)
exec(open(os.path.join(PIPE, "hand_poses.py")).read(), HP)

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
#    fingertips came out through his trouser leg). Her right hand now lies flat beside her hip on the stretcher deck,
#    just inside the bamboo pole (pole at y -70.58, her hip at -70.77, deck top z 0.072): palm down, fingers toward her
#    feet, flat_palm preset (hand_poses.place_hand + apply_pose). 8a and 8b both begin and end inside a camera whip.
W = bpy.data.objects["Wife"]
F0, F1 = 1379, 1501
for fc in fcurves(W):        # her old right-hand keys inside 8a/8b (incl. the 8a/8b boundary keys) go first
    if any(f'pose.bones["{b_}' in fc.data_path for b_ in ("IK_hand.R", "Pole_elbow.R", "wrist.R")) or \
            (fc.data_path.startswith('pose.bones["finger') and '.R"]' in fc.data_path):
        for i in reversed([i for i, k in enumerate(fc.keyframe_points) if F0 - 0.5 < k.co.x < F1 + 0.5]):
            fc.keyframe_points.remove(fc.keyframe_points[i], fast=True)
        fc.update()
for f in list(range(F0, F1 + 1, 4)) + [F1]:
    sc.frame_set(f)
    # beside her waist (x 42.30): 0.47 m from her shoulder, inside her reach (at x 42.12 it was 0.64 m, past it, so the
    # hand stopped short and sagged into the deck). palm_point 15 mm above the deck cloth; place_hand adds 12 mm skin
    HP["place_hand"](W, "R", f, V((42.30, -70.645, 0.090)), V((0, 0, -1)), V((-1, 0, -0.04)))
    HP["apply_pose"](W, "R", "flat_palm", f)      # straight fingers: nothing curls down into the slats
LOG.append("wife R hand flat beside her hip on the stretcher deck, 1379-1501")

# 2: the man's walks, hands 3.5 cm further out
M = bpy.data.objects["Man"]
for a, b in ((463, 574), (1502, 1561), (1747, 1824)):
    for s in "LR":
        def out_fn(f, a=a, b=b, s=s):
            ease = min(1.0, (f - a + 1) / 6.0, (b - f + 1) / 6.0)
            sc.frame_set(f)
            hand = M.matrix_world @ M.pose.bones["IK_hand." + s].matrix.translation
            root = wpos(M, "root")
            side = wpos(M, "upperarm01." + s) - root; side.z = 0
            if side.length < 1e-4:
                return None
            side.normalize()
            lat = (hand - root).dot(side)
            # the v003 swing carried the hand across the FRONT of his trousers (a hand at the crotch, frame 526);
            # keep each hand at least 28 cm out to its own side of his centre line (it still swings fore and aft)
            need = max(0.0, 0.28 - lat)
            return hand + side * need * max(0.0, ease)
        n2 = bake(M, s, range(a, b + 1), out_fn)
    LOG.append(f"man walk {a}-{b}: hands kept >= 28 cm to the side")

# 2b: at the bottom of the swing his arm is straight, so the target cannot move the hand further out; there the
#     fingertips (palm toward the thigh) touched the trouser side. Fingers 2-5 curl a little more into a loose relaxed
#     fist during the walks (distal +30 deg, middle +20 deg, eased over 6 frames): the tips tuck toward the palm, which
#     stays clear of the thigh.
def rot_fcs(rig, bone):
    return sorted([fc for fc in fcurves(rig) if fc.data_path == f'pose.bones["{bone}"].rotation_quaternion'],
                  key=lambda f: f.array_index)
for a, b in ((463, 574), (1502, 1561), (1747, 1824)):
    for s in "LR":
        for k in range(2, 6):
            for seg, deg in ((3, 30.0), (2, 20.0)):
                bone = f"finger{k}-{seg}.{s}"
                fcs = rot_fcs(M, bone)
                if len(fcs) != 4:
                    continue
                vals = {f: Quaternion([fc.evaluate(f) for fc in fcs]) for f in range(a, b + 1)}
                for f, q in vals.items():
                    ease = max(0.0, min(1.0, (f - a + 1) / 6.0, (b - f + 1) / 6.0))
                    q2 = q @ Quaternion((1, 0, 0), math.radians(deg) * ease)
                    for fc, v in zip(fcs, q2):
                        kk = fc.keyframe_points.insert(f, v, options={"FAST"}); kk.interpolation = "LINEAR"
                for fc in fcs:
                    fc.update()
    LOG.append(f"man walk {a}-{b}: fingers 2-5 in a loose fist")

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
