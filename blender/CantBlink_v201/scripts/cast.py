"""CantBlink v201: the cast layer (adapted from C27 char.py + C32 shots.py helpers, generalised to several characters).
A Character wraps one appended cast rig (Mixamo bone names 'mixamorig:*', rest faces +X): root stances, FK body/head beats,
legs (stand/sit/walk/lie), IK hands with keyable targets, finger grips, face beats and blinks. Everything is collected in dicts
and keyed once in finish(), with idle breathing/sway between beats so no pose is ever frozen."""
import bpy, math, random
from mathutils import Vector, Euler, Matrix, Quaternion
from lib import *

P = 'mixamorig:'
V = Vector


def append_char(blend, coll_name, target_coll, new_name):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == coll_name]
    c = bpy.data.collections[coll_name]; c.name = new_name; target_coll.children.link(c)
    return c


FACE_KEYS = ['eyes_wide', 'brows_up', 'brows_down', 'brows_angry', 'brows_sad', 'smile', 'smile_L', 'smile_R', 'frown',
             'vis_A', 'vis_E', 'vis_O', 'vis_M', 'happy', 'sad', 'angry', 'surprised', 'stubborn', 'annoyed', 'regret']
EXPR = {
    'neutral': {}, 'focus': {'brows_down': 0.55, 'brows_angry': 0.25, 'vis_M': 0.25},
    'concentrate': {'brows_down': 0.6, 'smile_L': 0.35, 'vis_M': 0.4}, 'squint': {'brows_down': 0.8, 'brows_angry': 0.35, 'smile_R': 0.25},
    'concern': {'brows_sad': 0.7, 'brows_down': 0.25, 'frown': 0.35}, 'concern_peak': {'brows_sad': 1.1, 'frown': 0.6, 'sad': 0.3},
    'resolve': {'brows_down': 0.45, 'stubborn': 0.5, 'smile': 0.15}, 'determined': {'brows_down': 0.45, 'stubborn': 0.55, 'smile': 0.2},
    'explain': {'brows_up': 0.45, 'vis_E': 0.35, 'smile': 0.2}, 'explain_O': {'brows_up': 0.35, 'vis_O': 0.4},
    'aha': {'brows_up': 1.0, 'eyes_wide': 0.5, 'smile': 0.35, 'vis_O': 0.25}, 'knowing': {'smile_L': 0.6, 'smile': 0.25, 'brows_up': 0.45},
    'halfsmile': {'smile': 0.45, 'brows_up': 0.3}, 'warm': {'happy': 0.65, 'smile': 0.2},
    'hopeful': {'brows_sad': 0.4, 'brows_up': 0.5, 'smile': 0.2}, 'relief': {'happy': 0.7, 'brows_up': 0.4},
    'proud': {'happy': 0.95, 'brows_up': 0.45, 'smile': 0.3}, 'proud_peak': {'happy': 1.35, 'brows_up': 0.7, 'eyes_wide': 0.25},
    'browsup_peak': {'brows_up': 1.4, 'eyes_wide': 0.9, 'vis_O': 0.3, 'smile': 0.2},
    'delight_peak': {'happy': 1.35, 'surprised': 0.45, 'brows_up': 0.9, 'eyes_wide': 0.4},
    'stare': {'eyes_wide': 0.75, 'brows_up': 0.35}, 'stare_hard': {'eyes_wide': 1.0, 'brows_up': 0.55, 'frown': 0.15},
    'surprise': {'surprised': 1.0}, 'sad': {'sad': 0.85, 'brows_sad': 0.4}, 'sad_peak': {'sad': 1.3, 'brows_sad': 1.0, 'frown': 0.5},
    'hurt': {'sad': 0.6, 'brows_sad': 0.8, 'frown': 0.4}, 'shy': {'smile': 0.35, 'brows_sad': 0.35, 'sad': 0.15},
    'strain': {'brows_up': 1.2, 'eyes_wide': 0.3, 'frown': 0.25, 'vis_E': 0.2}, 'grin': {'happy': 1.1, 'smile': 0.4, 'brows_up': 0.5},
    'smile_peak': {'happy': 1.3, 'smile': 0.35, 'brows_up': 0.6}, 'calm': {'smile': 0.15}, 'type_focus': {'brows_down': 0.35, 'vis_M': 0.3, 'smile_L': 0.15},
    'exhale': {'sad': 0.25, 'vis_O': 0.35, 'brows_up': 0.2}, 'nod_ok': {'smile': 0.4, 'brows_up': 0.3, 'happy': 0.3},
    'smile_w': {'smile': 0.7, 'happy': 0.35, 'brows_up': 0.35, 'vis_E': 0.15}, 'smile_w2': {'smile': 0.9, 'happy': 0.5, 'brows_up': 0.45, 'vis_A': 0.12},
}


class Character:
    def __init__(self, prefix, rig, body, root, coll_):
        self.p = prefix; self.rig = rig; self.mesh = body; self.root = root; self.coll = coll_
        self.STANCES = []; self.BPOSE = {}; self.LEGS = {}; self.FACE = []; self.BLINKS = []; self.EXTRA = {}
        self.IKT = self.add_ik()
        self.lid_hold = {}      # (frame) -> (L, R) baseline lid closure (ptosis look for WOMAN)

    # ---------------- IK rig
    def add_ik(self):
        T = {}
        for s, S in (('R', 'Right'), ('L', 'Left')):
            tgt = bpy.data.objects.new(self.p + '_IK_' + s, None); tgt.empty_display_size = 0.05; self.coll.objects.link(tgt)
            pole = bpy.data.objects.new(self.p + '_Pole_' + s, None); pole.empty_display_size = 0.05; self.coll.objects.link(pole)
            fa = self.rig.pose.bones[P + S + 'ForeArm']
            ik = fa.constraints.new('IK'); ik.name = 'IK'; ik.target = tgt; ik.pole_target = pole; ik.chain_count = 2
            ik.pole_angle = 0.0; ik.use_tail = True; ik.influence = 0.0
            hb = self.rig.pose.bones[P + S + 'Hand']
            cr = hb.constraints.new('COPY_ROTATION'); cr.name = 'HandRot'; cr.target = tgt; cr.influence = 0.0
            T[s] = (tgt, pole, ik, cr)
        return T

    # ---------------- placement
    def stance(self, f, x, y, z, yaw, pitch=0.0):
        self.STANCES.append((f, x, y, z, yaw, pitch))

    def stance_at(self, f):
        s = [x for x in sorted(self.STANCES) if x[0] <= f]
        s = s[-1] if s else sorted(self.STANCES)[0]
        return s[1:5]

    def W(self, f, lx, ly, lz):
        """character-local (x fwd, y left, z up) -> world at frame f"""
        x, y, z, yaw = self.stance_at(f)
        return V((x, y, z)) + Matrix.Rotation(math.radians(yaw), 3, 'Z') @ V((lx, ly, lz))

    def WD(self, f, d):
        return Matrix.Rotation(math.radians(self.stance_at(f)[3]), 3, 'Z') @ V(d)

    # ---------------- body / legs
    def body(self, f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0, lean_side=0.0):
        """lean = forward bend (deg); pitch +down / yaw +to his right? (see rig: Head +Y turn right) / tilt; twist spine."""
        self.BPOSE[f] = {'Spine': (lean * 0.4, twist * 0.3, lean_side * 0.4), 'Spine1': (lean * 0.4, twist * 0.35, lean_side * 0.35),
                         'Spine2': (lean * 0.2, twist * 0.35, lean_side * 0.25),
                         'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}

    def legs(self, f, kind, phase=0.0):
        if kind == 'stand': d = 0.0; ul = (2, 2); lg = (-3, -3); ft = (1, 1)
        elif kind == 'stand_w': d = 0.01; ul = (6, -2); lg = (-8, -2); ft = (2, 1)
        elif kind == 'sit': d = 0.40; ul = (86, 86); lg = (-88, -88); ft = (2, 2)
        elif kind == 'sit_w': d = 0.40; ul = (94, 94); lg = (-96, -96); ft = (-34, -34)  # WOMAN, exam armchair: thighs level on a seat that rises to the front, toes to the floor
        elif kind == 'sit_wb': d = 0.40; ul = (94, 94); lg = (-96, -96); ft = (-32, -32)  # WOMAN, bedroom chair
        elif kind == 'sit_low': d = 0.47; ul = (92, 92); lg = (-100, -100); ft = (8, 8)
        elif kind == 'sit_stool': d = 0.24; ul = (70, 74); lg = (-78, -96); ft = (4, 10)
        elif kind == 'lie': d = 0.0; ul = (2, 2); lg = (-4, -4); ft = (-25, -25)
        elif kind == 'walk':
            s = math.sin(phase); d = 0.015 + 0.012 * abs(math.cos(phase))
            ul = (20 * s, -20 * s); lg = (-8 - 32 * max(0, math.cos(phase)), -8 - 32 * max(0, -math.cos(phase))); ft = (4 - 9 * s, 4 + 9 * s)
        self.LEGS[f] = {'LeftUpLeg': (ul[0], 0, 0), 'RightUpLeg': (ul[1], 0, 0), 'LeftLeg': (lg[0], 0, 0), 'RightLeg': (lg[1], 0, 0),
                        'LeftFoot': (ft[0], 0, 0), 'RightFoot': (ft[1], 0, 0), '_d': d}

    def walk_cycle(self, f0, f1, steps_per_s=1.9):
        n = max(2, int((f1 - f0) / 5))
        for i in range(n + 1):
            f = f0 + round((f1 - f0) * i / n); ph = 2 * math.pi * steps_per_s / 2 * (f - f0) / 60.0
            self.legs(f, 'walk', ph)

    # ---------------- hands (IK)
    @staticmethod
    def handM(side, fingers, palm):
        Y = V(fingers).normalized(); pn = V(palm); pn = (pn - pn.dot(Y) * Y).normalized()
        Z = -pn if side == 'R' else pn
        X = Y.cross(Z); return Matrix((X, Y, Z)).transposed()

    @staticmethod
    def wrist_for(palm_c, M, side):
        pn = -M.col[2] if side == 'R' else M.col[2]
        return V(palm_c) - M.col[1] * 0.085 - pn * 0.028

    def pole(self, side, f, kind='low'):
        sg = -1 if side == 'R' else 1
        if kind == 'low': return self.W(f, -0.35, sg * 0.75, 0.85)
        if kind == 'out': return self.W(f, 0.1, sg * 1.0, 1.2)
        if kind == 'high': return self.W(f, 0.25, sg * 0.95, 1.9)
        if kind == 'front': return self.W(f, 0.6, sg * 0.6, 1.0)
        if kind == 'seat': return self.W(f, -0.1, sg * 0.8, 0.55)
        if kind == 'back': return self.W(f, -0.8, sg * 0.4, 0.9)

    def hand(self, side, f, palm_c, fingers, palm, infl=1.0, pk='low', rot_infl=None):
        M = self.handM(side, fingers, palm)
        tgt, po, ik, cr = self.IKT[side]
        tgt.location = self.wrist_for(palm_c, M, side); tgt.rotation_euler = M.to_euler('XYZ'); po.location = self.pole(side, f, pk)
        tgt.keyframe_insert('location', frame=f); tgt.keyframe_insert('rotation_euler', frame=f); po.keyframe_insert('location', frame=f)
        ik.influence = infl; ik.keyframe_insert('influence', frame=f)
        cr.influence = infl if rot_infl is None else rot_infl; cr.keyframe_insert('influence', frame=f)

    def hand_local(self, side, f, lc, lfingers, lpalm, infl=1.0, pk='low', rot_infl=None):
        self.hand(side, f, self.W(f, *lc), self.WD(f, lfingers), self.WD(f, lpalm), infl, pk, rot_infl)

    def rest(self, side, f):
        tgt, po, ik, cr = self.IKT[side]; ik.influence = 0; cr.influence = 0
        ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)

    FINGERS = ['Index', 'Middle', 'Ring', 'Pinky']
    PRESETS = {'relaxed': (12, 14, 10, 8, (10, 5, 5)), 'fist': (80, 95, 70, 85, (25, 30, 25)), 'pinch': (45, 40, 25, 60, (30, 25, 20)),
               'cup': (30, 30, 20, 25, (20, 10, 10)), 'flat': (4, 4, 2, 2, (5, 0, 0)), 'point': (0, 0, 0, 75, (20, 20, 10)),
               'type': (28, 30, 18, 30, (15, 10, 5)), 'thumbsup': (85, 95, 70, 85, (-20, 0, 0)), 'rest': (22, 26, 16, 18, (12, 8, 5))}

    def grip(self, f, side, preset):
        S = 'Right' if side == 'R' else 'Left'
        base, mid, tip, others, th = self.PRESETS[preset]
        for k, fn in enumerate(self.FINGERS):
            a = (base, mid, tip)
            if preset in ('point',) and fn != 'Index': a = (others, others * 0.9, others * 0.6)
            for j in range(3):
                pb = self.rig.pose.bones.get(P + S + 'Hand' + fn + str(j + 1))
                if pb is None: continue
                pb.rotation_mode = 'QUATERNION'
                spread = (k - 1.5) * (3 if preset == 'flat' else 0)
                pb.rotation_quaternion = Euler((math.radians(-a[j]), 0, math.radians(spread) if j == 0 else 0), 'XYZ').to_quaternion()
                pb.keyframe_insert('rotation_quaternion', frame=f)
        for j in range(3):
            pb = self.rig.pose.bones.get(P + S + 'HandThumb' + str(j + 1))
            if pb is None: continue
            pb.rotation_mode = 'QUATERNION'
            if preset == 'thumbsup':
                e = (20, -30, 0) if j == 0 else (0, 0, 0)
                pb.rotation_quaternion = Euler([math.radians(v) for v in e], 'XYZ').to_quaternion()
            else:
                pb.rotation_quaternion = Euler((math.radians(-th[j]), 0, 0), 'XYZ').to_quaternion()
            pb.keyframe_insert('rotation_quaternion', frame=f)

    # ---------------- face
    def fb(self, f, name, ramp=8):
        self.FACE.append((f, name, ramp))

    def key_pose(self, f, pose):
        for bn, e in pose.items():
            pb = self.rig.pose.bones.get(P + bn)
            if pb is None: continue
            pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = Euler([math.radians(a) for a in e], 'XYZ').to_quaternion()
            pb.keyframe_insert('rotation_quaternion', frame=f)

    def finish(self, fend, seed=3):
        # root
        for (f, x, y, z, yaw, pitch) in sorted(self.STANCES):
            self.root.location = (x, y, z); self.root.rotation_euler = (0, math.radians(pitch), math.radians(yaw))
            self.root.keyframe_insert('location', frame=f); self.root.keyframe_insert('rotation_euler', frame=f)
        walk_starts = set(self.EXTRA.get('walk_starts', []))
        for fc in iter_fcurves(self.root.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'LINEAR' if int(k.co.x) in walk_starts else 'CONSTANT'
        # body beats + breathing/sway between them
        rng = random.Random(seed)
        fr = sorted(self.BPOSE)
        for f in fr: self.key_pose(f, self.BPOSE[f])
        for f in range(1, fend, 40):
            prev = [g for g in fr if g <= f]
            if not prev: continue
            nxt = [g for g in fr if g > f]
            if (nxt and nxt[0] - f < 12) or f - prev[-1] < 12: continue
            br = 1.2 * math.sin(f / 40 * math.pi)
            pz = {k: (v[0] + (br if k in ('Spine1', 'Spine2') else 0) + rng.uniform(-0.6, 0.6), v[1] + rng.uniform(-1.2, 1.2), v[2])
                  for k, v in self.BPOSE[prev[-1]].items()}
            self.key_pose(f, pz)
        hips = self.rig.pose.bones[P + 'Hips']
        for f in sorted(self.LEGS):
            d = self.LEGS[f]; self.key_pose(f, {k: v for k, v in d.items() if not k.startswith('_')})
            hips.location = (0, -d['_d'], 0); hips.keyframe_insert('location', frame=f)
            if '_hipsrot' in d:
                hips.rotation_mode = 'QUATERNION'; hips.rotation_quaternion = Euler([math.radians(a) for a in d['_hipsrot']]).to_quaternion()
                hips.keyframe_insert('rotation_quaternion', frame=f)
        # stance jumps must not interpolate poses across a cut: hold keys across long gaps
        def hold_gaps(idb, gap=40, flt=None):
            ad = idb.animation_data
            if not ad or not ad.action: return
            for fc in iter_fcurves(ad.action):
                if flt and not any(p_ in fc.data_path for p_ in flt): continue
                kp = fc.keyframe_points
                for i in range(len(kp) - 1):
                    if kp[i + 1].co.x - kp[i].co.x > gap: kp[i].interpolation = 'CONSTANT'
        hold_gaps(self.rig, 40, ['Hips', 'UpLeg', 'Leg"', 'Foot', 'Hand', 'constraints'])
        for side in ('R', 'L'):
            for o in self.IKT[side][:2]: hold_gaps(o, 40)
        if self.mesh.data.shape_keys: self.key_face(fend)

    def head(self, f, up=0.08, fwd=0.06):
        """world point in front of the face (eye height) at frame f, from the evaluated head bone."""
        sc = bpy.context.scene; sc.frame_set(f)
        pb = self.rig.pose.bones[P + 'Head']; Mh = self.rig.matrix_world @ pb.matrix
        hd = Mh.translation; upv = (Mh.to_3x3() @ V((0, 1, 0))).normalized()
        fw = (self.root.matrix_world.to_3x3() @ V((1, 0, 0))).normalized()
        return hd + upv * up + fw * fwd

    def bone(self, f, name, off=(0, 0, 0)):
        sc = bpy.context.scene; sc.frame_set(f)
        pb = self.rig.pose.bones[P + name]; Mh = self.rig.matrix_world @ pb.matrix
        return Mh @ V(off)

    def key_face(self, fend):
        kb = self.mesh.data.shape_keys.key_blocks if self.mesh.data.shape_keys else {}
        cur = {k: 0.0 for k in FACE_KEYS}
        def key_all(f, vals):
            for k in FACE_KEYS:
                if k in kb:
                    kb[k].value = vals.get(k, 0.0); kb[k].keyframe_insert('value', frame=f)
        key_all(1, cur)
        for f, name, ramp in sorted(self.FACE):
            key_all(f, cur)
            new = {k: 0.0 for k in FACE_KEYS}; new.update(EXPR[name])
            key_all(f + ramp, new); cur = new
        key_all(fend, cur)
        # blinks on top of a baseline lid closure (lid_hold: frame -> (L, R))
        base = sorted(self.lid_hold.items())
        def base_at(f):
            b = [v for k, v in base if k <= f]
            return b[-1] if b else (0.0, 0.0)
        pts = {'blink_L': {}, 'blink_R': {}}
        for f, v in base:
            pts['blink_L'][f] = v[0]; pts['blink_R'][f] = v[1]
        for item in self.BLINKS:
            f, slow = (item, False) if isinstance(item, int) else (item[0], True)
            c, h, o = (5, 6, 9) if slow else (3, 2, 5)
            bl = base_at(f)
            for k, b0 in (('blink_L', bl[0]), ('blink_R', bl[1])):
                for ff, v in ((f - 1, b0), (f + c, 1.0), (f + c + h, 1.0), (f + c + h + o, b0)):
                    pts[k][ff] = v
        for k in ('blink_L', 'blink_R'):
            if k not in kb: continue
            for ff in sorted(pts[k]):
                kb[k].value = pts[k][ff]; kb[k].keyframe_insert('value', frame=ff)


def child_of(o, rig, bone, f=1):
    """Child Of a bone with the inverse taken at frame f (prop stays exactly where it is at f, then follows)."""
    sc = bpy.context.scene; sc.frame_set(f); bpy.context.view_layer.update()
    c = o.constraints.new('CHILD_OF'); c.target = rig; c.subtarget = bone
    pb = rig.pose.bones[bone]
    c.inverse_matrix = (rig.matrix_world @ pb.matrix).inverted()
    return c
