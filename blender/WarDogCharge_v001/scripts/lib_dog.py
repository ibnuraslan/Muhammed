# WarDogCharge v001: FK controller for the German Shepherd rig (CC-BY, PuppyClub) prepared by 00_dog_prep.py.
# The rig is FK only. Root_46 carries the import pose offset and is never keyed; every other bone is keyed as a
# rotation about world-anatomical axes (pitch = about the dog's lateral axis, yaw = about up, roll = about the spine).
import bpy, math
from mathutils import Vector, Matrix, Quaternion

class Dog:
    LEGS = {
        "FL": ["shoulder.L_23", "front_thigh.L_22", "front_shin.L_21", "front_foot.L_20", "front_toe.L_19"],
        "FR": ["shoulder.R_28", "front_thigh.R_27", "front_shin.R_26", "front_foot.R_25", "front_toe.R_24"],
        "HL": ["thigh.L_40", "shin.L_39", "foot.L_38", "toe.L_37"],
        "HR": ["thigh.R_44", "shin.R_43", "foot.R_42", "toe.R_41"],
    }
    SPINE_F = ["spine.005_34", "spine.006_33", "spine.007_32", "spine.008_31"]      # hips -> withers
    NECK = ["spine.009_18", "spine.010_17", "Head_16"]
    TAIL = ["spine.003_5", "spine.002_4", "spine.001_3", "spine_2"]
    def __init__(self, root, rig):
        self.root, self.rig = root, rig
        self.base_rot = Matrix.Rotation(-math.pi / 2, 3, 'Z')
        self.scale = root.scale.copy()
        root.rotation_mode = 'QUATERNION'; root.rotation_quaternion = self.base_rot.to_quaternion()
        for pb in rig.pose.bones:
            if pb.name != "Root_46": pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)
        bpy.context.view_layer.update()
        # local axes (at the rest pose, root at identity heading): world X = lateral, Z = up, Y = spine
        R0 = root.matrix_world.to_3x3().normalized()
        self.ax = {}
        for pb in rig.pose.bones:
            Mw = (rig.matrix_world @ pb.matrix).to_3x3().normalized()
            inv = Mw.inverted()
            # dog-space axes: lateral (dog's left = +X world when facing -Y? use world X), up Z, back +Y
            self.ax[pb.name] = (inv @ (R0 @ Vector((0, 1, 0))).normalized(),   # rig-space lateral after base rot
                                inv @ Vector((0, 0, 1)), inv @ (R0 @ Vector((1, 0, 0))).normalized())
        # sanity: the dog faces -Y at heading 0; the lateral axis is world X
        self.lat = {n: (inv_ax[0]) for n, inv_ax in self.ax.items()}
    def q(self, n, pitch=0.0, yaw=0.0, roll=0.0):
        a = self.ax[n]
        # pitch > 0: bone tip swings FORWARD (toward the nose) about the lateral axis; yaw > 0: toward the dog's left
        return (Quaternion(a[1], math.radians(yaw)) @ Quaternion(a[0], math.radians(pitch * self.PS)) @
                Quaternion(a[2], math.radians(roll)))
    PS = 1.0
    def key(self, f, pose):
        for n, v in pose.items():
            if isinstance(v, (int, float)): v = (v, 0.0, 0.0)
            pb = self.rig.pose.bones[n]; q = self.q(n, *v)
            if pb.rotation_quaternion.dot(q) < 0: q = -q
            pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
    def key_root(self, f, pos, heading=0.0, pitch_up=0.0, roll=0.0):
        R = Matrix.Rotation(math.radians(heading), 3, 'Z') @ Matrix.Rotation(math.radians(-pitch_up), 3, 'X') @ \
            Matrix.Rotation(math.radians(roll), 3, 'Y') @ self.base_rot
        q = R.to_quaternion()
        if self.root.rotation_quaternion.dot(q) < 0: q = -q
        self.root.location = pos; self.root.rotation_quaternion = q
        self.root.keyframe_insert("location", frame=f); self.root.keyframe_insert("rotation_quaternion", frame=f)

def calibrate_pitch_sign(dog):
    """make pitch>0 swing the front shin's tip toward the nose (-Y at heading 0)"""
    rig = dog.rig; n = "front_thigh.L_22"; pb = rig.pose.bones[n]
    bpy.context.view_layer.update(); t0 = (rig.matrix_world @ pb.tail).copy()
    pb.rotation_quaternion = dog.q(n, 20); bpy.context.view_layer.update(); t1 = rig.matrix_world @ pb.tail
    pb.rotation_quaternion = (1, 0, 0, 0); bpy.context.view_layer.update()
    if (t1 - t0).y > 0: dog.PS = -1.0
    print("DOG pitch sign", dog.PS, "dy", round((t1 - t0).y, 3))

# ------------------------------------------------------------------ poses (degrees; pitch>0 = forward)
def gallop_pose(p, amp=1.0):
    """rotary gallop at phase p in [0,1). Returns (bone pose dict, body bob z, body pitch)"""
    P = {}
    off = {"FL": 0.0, "FR": 0.08, "HL": 0.52, "HR": 0.60}
    for leg, o in off.items():
        ph = 2 * math.pi * (p + o)
        sw = math.cos(ph)                     # +1 reaching forward, -1 pushed back
        rec = max(0.0, -math.sin(ph))         # recovery: the leg folds while it swings FORWARD (foot in the air)
        ch = Dog.LEGS[leg]
        if leg[0] == "F":
            P[ch[1]] = 38 * sw * amp
            P[ch[2]] = (-55 * rec + 8 * sw) * amp
            P[ch[3]] = (40 * rec - 10 * max(0, -sw)) * amp
            P[ch[4]] = (-30 * rec) * amp
        else:
            P[ch[0]] = (40 * sw - 5) * amp
            P[ch[1]] = (-25 * rec - 10 * max(0, -sw)) * amp
            P[ch[2]] = (45 * rec + 15 * max(0, -sw)) * amp
            P[ch[3]] = (-35 * rec) * amp
    flex = math.sin(2 * math.pi * p + 0.6)    # spine flexion (bunched) / extension
    for i, n in enumerate(Dog.SPINE_F): P[n] = 4.0 * flex * amp
    bob = 0.05 * amp * math.sin(4 * math.pi * p)
    return P, bob, 4.0 * amp * math.sin(2 * math.pi * p)

def stand_pose():
    P = {}
    for ch in Dog.LEGS.values():
        for n in ch: P[n] = 0.0
    for n in Dog.SPINE_F + Dog.NECK + Dog.TAIL: P[n] = 0.0
    return P
