"""MountainTunnel v004, step 4c: the last hand contacts the per-frame push could not settle.
blender -b --factory-startup in.blend --python 04c_clear_hands.py -- out.blend

1. 8a/8b (1379-1501): the man knelt on the wife's right hand (her fingertips came out through his trouser leg).
   He now kneels 12 cm further from her; his hands are re-keyed to their old world positions on the bamboo pole.
   Her hand keeps its original lying pose (04_fix_hands skips it; 04b is no longer used).
2. The man's three walks (4a 463-574, 9a turn 1502-1561, 11c 1747-1824): the arm swing brushed the fingertips through
   the trouser sides for 1-3 frames at a time. Both hands swing 6 cm further out from the body for the whole walk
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

# 1: 8a/8b: the man knelt on the wife's right hand. She keeps her original lying pose; the man kneels 12 cm further
#    from her (+Y), and his hands are re-keyed to the SAME world positions on the bamboo pole, so only his body moves.
M = bpy.data.objects["Man"]
F0, F1, DY = 1379, 1501, 0.12
W = bpy.data.objects["Wife"]
hands = {}
for s in "LR":
    for f in range(F0, F1 + 1):
        sc.frame_set(f)
        hands[(s, f)] = M.matrix_world @ M.pose.bones["IK_hand." + s].matrix.translation
locs = [fc for fc in fcurves(M) if fc.data_path == "location"]
for fc in locs:
    base = {f: fc.evaluate(f) for f in (F0 - 1, F0, F1, F1 + 1)}
    for f in (F0 - 1, F0, F1, F1 + 1):
        v = base[f] + (DY if (fc.array_index == 1 and F0 <= f <= F1) else 0.0)
        k = fc.keyframe_points.insert(f, v, options={"FAST"}); k.interpolation = "CONSTANT"
    fc.update()
for s in "LR":
    bake(M, s, range(F0, F1 + 1), lambda f, s=s: hands[(s, f)])
LOG.append("8a/8b: man kneels 12 cm further from the wife (hands kept on the pole); her right hand keeps its pose")

# 2: the man's walks, hands 3.5 cm further out
M = bpy.data.objects["Man"]
for a, b in ((463, 574), (1502, 1561), (1747, 1824)):
    for s in "LR":
        def out_fn(f, a=a, b=b, s=s):
            ease = min(1.0, (f - a + 1) / 6.0, (b - f + 1) / 6.0)
            sc.frame_set(f)
            hand = M.matrix_world @ M.pose.bones["IK_hand." + s].matrix.translation
            root = wpos(M, "root")
            d = hand - root; d.z = 0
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
