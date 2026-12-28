"""MimePolice v201: multi-character actor helpers (built on the C27/C32 Grafter helpers).
Actor(key, rig_blend): appends the rig collection, prefixes every object/material with the key, adds a root empty
(yaw 0 = facing +X), IK arms with keyable targets + poles, FK body/legs stores, hands, grips, face beats, blinks.
All performance is stored first and written by finalize(), so shots can be authored in any order."""
import bpy, math
from mathutils import Vector, Matrix, Euler, Quaternion
from hlib import iter_fcurves, srgb

P = 'mixamorig:'
V = Vector
def yawM(yaw): return Matrix.Rotation(math.radians(yaw), 3, 'Z')
def eul(M): return [math.degrees(a) for a in M.to_euler('XYZ')]

FACE_KEYS = ['eyes_wide', 'brows_up', 'brows_down', 'brows_angry', 'brows_sad', 'smile', 'smile_L', 'smile_R', 'frown',
             'vis_A', 'vis_E', 'vis_O', 'vis_M', 'happy', 'sad', 'angry', 'surprised', 'stubborn', 'annoyed', 'regret']
EXPR = {
    'neutral': {}, 'focus': {'brows_down': 0.55, 'brows_angry': 0.25, 'vis_M': 0.25},
    'sly': {'smile_L': 0.65, 'brows_up': 0.35}, 'smirk': {'smile_R': 0.6, 'brows_down': 0.2},
    'greedy_peak': {'smile': 1.3, 'happy': 0.5, 'brows_up': 0.7, 'eyes_wide': 0.3},
    'shock_peak': {'surprised': 1.3, 'eyes_wide': 0.8, 'brows_up': 0.7, 'vis_O': 0.5},
    'eyeswide': {'eyes_wide': 0.8, 'brows_up': 0.5}, 'frown_s': {'frown': 0.7, 'brows_down': 0.5},
    'tsk': {'frown': 0.5, 'brows_down': 0.4, 'smile_R': 0.2, 'vis_M': 0.4},
    'disgust_peak': {'frown': 1.3, 'brows_angry': 1.0, 'angry': 0.5, 'annoyed': 0.6},
    'annoyed_s': {'annoyed': 0.7, 'brows_down': 0.3}, 'angry_s': {'angry': 0.85, 'brows_angry': 0.4},
    'angry_peak': {'angry': 1.35, 'brows_angry': 0.9, 'vis_A': 0.6},
    'jaw_drop': {'surprised': 1.2, 'eyes_wide': 0.9, 'vis_O': 0.8, 'brows_up': 0.8},
    'idea_peak': {'happy': 0.8, 'brows_up': 1.2, 'eyes_wide': 0.5, 'smile': 0.5},
    'delight_peak': {'smile': 1.3, 'happy': 0.9, 'brows_up': 0.8},
    'proud': {'happy': 0.95, 'brows_up': 0.45, 'smile': 0.3}, 'stern': {'stubborn': 0.7, 'brows_down': 0.5, 'vis_M': 0.4},
    'plan_peak': {'smile_L': 1.3, 'brows_down': 0.8, 'brows_angry': 0.3},
    'exagg_peak': {'brows_up': 1.4, 'smile': 0.4, 'vis_M': 0.6, 'stubborn': 0.4},
    'careless': {'smile_R': 0.55, 'brows_up': 0.25}, 'embarr_peak': {'brows_sad': 1.2, 'smile_L': 0.8, 'regret': 0.5, 'eyes_wide': 0.3},
    'sheepish': {'smile': 0.45, 'brows_sad': 0.5}, 'determined': {'brows_down': 0.45, 'stubborn': 0.5, 'smile': 0.25},
    'mortified_peak': {'brows_sad': 1.2, 'frown': 0.9, 'eyes_wide': 0.7, 'regret': 0.5},
    'effort': {'brows_down': 0.5, 'vis_M': 0.6, 'stubborn': 0.4},
    'triumph_peak': {'smile': 1.4, 'happy': 1.0, 'brows_up': 0.9},
    'warm': {'happy': 0.65, 'smile': 0.2}, 'laugh': {'happy': 1.0, 'vis_A': 0.6, 'brows_up': 0.4},
    'smile': {'smile': 0.7, 'happy': 0.3}, 'wink_smile': {'smile_L': 0.8, 'happy': 0.3},
    'shout': {'angry': 0.9, 'vis_A': 0.9, 'brows_angry': 0.6},
}


class Actor:
    def __init__(self, key, rig_blend, coll_parent, src_coll='Main'):
        self.key = key
        with bpy.data.libraries.load(rig_blend, link=False) as (src, dst):
            dst.collections = [c for c in src.collections if c == src_coll]
        c = dst.collections[0]; c.name = key; coll_parent.children.link(c); self.coll = c
        # prefix everything so several copies can coexist
        for o in c.all_objects:
            base = o.name.split('.')[0]
            for pre in ('Main_',):
                if base.startswith(pre): base = base[len(pre):]
            o.name = f'{key}_{base}'
            if o.type == 'MESH':
                for i, m in enumerate(o.data.materials):
                    if m and not m.name.startswith(key + '_'):
                        nm = m.copy(); nm.name = f'{key}_{m.name.split(".")[0].replace("Main_", "")}'; o.data.materials[i] = nm
                if o.data.shape_keys: o.data.shape_keys.name = key + '_Keys'
        for m in list(bpy.data.materials):
            if m.users == 0: bpy.data.materials.remove(m)
        self.rig = [o for o in c.all_objects if o.type == 'ARMATURE'][0]
        meshes = [o for o in c.all_objects if o.type == 'MESH']
        self.bodym = max((o for o in meshes if o.data.shape_keys), key=lambda o: len(o.data.vertices))
        self.meshes = meshes
        self.root = bpy.data.objects.new(key + '_ROOT', None); c.objects.link(self.root); self.root.empty_display_size = 0.3
        off = self.rig.location.copy(); self.rig.parent = self.root; self.rig.location = off
        self.STANCES = []; self.WALKS = []; self.BPOSE = {}; self.LEGS = {}; self.ARMS = {}; self.FACE = []; self.BLINKS = []
        self.HIPS = {}
        self.add_ik()

    # ------------------------------------------------ IK
    def add_ik(self):
        self.T = {}
        for s, S in (('R', 'Right'), ('L', 'Left')):
            tgt = bpy.data.objects.new(f'{self.key}_IK_{s}', None); tgt.empty_display_size = 0.05; self.coll.objects.link(tgt)
            pole = bpy.data.objects.new(f'{self.key}_Pole_{s}', None); pole.empty_display_size = 0.05; self.coll.objects.link(pole)
            fa = self.rig.pose.bones[P + S + 'ForeArm']
            ik = fa.constraints.new('IK'); ik.name = 'IK'; ik.target = tgt; ik.pole_target = pole; ik.chain_count = 2
            ik.pole_angle = 0.0; ik.use_tail = True; ik.influence = 0.0
            hb = self.rig.pose.bones[P + S + 'Hand']
            cr = hb.constraints.new('COPY_ROTATION'); cr.name = 'HandRot'; cr.target = tgt; cr.influence = 0.0
            self.T[s] = (tgt, pole, ik, cr)

    # ------------------------------------------------ placement
    def stance(self, f, x, y, yaw, z=0.0):
        self.STANCES = [st for st in self.STANCES if st[0] != f]; self.STANCES.append((f, x, y, z, yaw))
    def walk(self, f0, f1, p0, p1, yaw=None, steps_per_s=1.9, kind='walk', stride=1.0):
        """linear root move p0->p1 over f0..f1 with a leg cycle; yaw defaults to the travel direction."""
        if yaw is None: yaw = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0]))
        self.WALKS.append((f0, f1, p0, p1, yaw))
        n = max(2, int((f1 - f0) / 5))
        for i in range(n + 1):
            f = f0 + round((f1 - f0) * i / n); ph = math.pi * steps_per_s * (f - f0) / 60.0
            self.legs(f, kind, ph, stride)
        self.legs(f1 + 6, 'stand')
        return yaw
    def stance_at(self, f):
        s = [x for x in sorted(self.STANCES) if x[0] <= f]; s = s[-1] if s else sorted(self.STANCES)[0]
        fs, x, y, z, yaw = s
        for (f0, f1, p0, p1, wy) in self.WALKS:
            if f0 >= fs and f0 <= f:
                t = min(1.0, (f - f0) / float(f1 - f0)); x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t; yaw = wy
        return x, y, z, yaw
    def W(self, f, lx, ly, lz):
        """local (fwd, left, up) at frame f -> world"""
        x, y, z, yaw = self.stance_at(f); return V((x, y, z)) + yawM(yaw) @ V((lx, ly, lz))
    def WD(self, f, d): return yawM(self.stance_at(f)[3]) @ V(d)
    def head(self, f, up=1.62, fwd=0.08):
        return self.W(f, fwd, 0, up)

    # ------------------------------------------------ FK stores
    def body(self, f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0, side=0.0):
        self.BPOSE[f] = {'Spine': (lean * 0.4, twist * 0.3, side * 0.3), 'Spine1': (lean * 0.4, twist * 0.35, side * 0.35),
                         'Spine2': (lean * 0.2, twist * 0.35, side * 0.35),
                         'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}
    def legs(self, f, kind, phase=0.0, stride=1.0):
        s = math.sin(phase); c = math.cos(phase); k = stride
        if kind == 'stand': d = 0.0; ul = (2, 2); lg = (-3, -3); ft = (1, 1)
        elif kind == 'standwide': d = 0.02; ul = (4, 4); lg = (-6, -6); ft = (2, 2)
        elif kind == 'lean': d = 0.01; ul = (10, -4); lg = (-8, -2); ft = (2, 4)
        elif kind == 'sit': d = 0.42; ul = (84, 84); lg = (-86, -86); ft = (2, 2)
        elif kind == 'crouch': d = 0.40; ul = (78, 78); lg = (-118, -118); ft = (40, 40)
        elif kind == 'tuck': d = 0.25; ul = (110, 110); lg = (-130, -130); ft = (20, 20)
        elif kind == 'lunge': d = 0.18; ul = (45, -15); lg = (-50, -15); ft = (8, 12)
        elif kind == 'walk':
            d = 0.015 + 0.012 * abs(c)
            ul = (18 * k * s, -18 * k * s); lg = (-8 - 30 * k * max(0, c), -8 - 30 * k * max(0, -c)); ft = (4 - 8 * s, 4 + 8 * s)
        elif kind == 'stomp':       # exaggerated high-knee strut
            d = 0.02 + 0.03 * abs(c)
            ul = (34 * s if s > 0 else 14 * s, -34 * s if s < 0 else -14 * s); lg = (-10 - 55 * max(0, c), -10 - 55 * max(0, -c)); ft = (-8 * s, 8 * s)
        elif kind == 'tiptoe':
            d = -0.04 + 0.02 * abs(c)
            ul = (24 * s, -24 * s); lg = (-20 - 40 * max(0, c), -20 - 40 * max(0, -c)); ft = (-30, -30)
        self.LEGS[f] = {'LeftUpLeg': (ul[0], 0, 0), 'RightUpLeg': (ul[1], 0, 0), 'LeftLeg': (lg[0], 0, 0), 'RightLeg': (lg[1], 0, 0),
                        'LeftFoot': (ft[0], 0, 0), 'RightFoot': (ft[1], 0, 0), '_d': d}
    def hips(self, f, rx=0.0, ry=0.0, rz=0.0, dz=None):
        """whole-body rotation about the hips (somersault / bow); dz overrides the hip drop."""
        self.HIPS[f] = ((rx, ry, rz), dz)

    # ------------------------------------------------ arms (IK hand targets in world space)
    def handM(self, side, fingers, palm):
        Y = V(fingers).normalized(); pn = V(palm); pn = (pn - pn.dot(Y) * Y).normalized()
        Z = -pn if side == 'R' else pn
        X = Y.cross(Z); return Matrix((X, Y, Z)).transposed()
    def wrist_for(self, palm_c, M, side):
        pn = -M.col[2] if side == 'R' else M.col[2]
        return V(palm_c) - M.col[1] * 0.085 - pn * 0.028
    def pole(self, side, f, kind='low'):
        sg = -1 if side == 'R' else 1
        return {'low': self.W(f, -0.35, sg * 0.75, 0.85), 'out': self.W(f, 0.1, sg * 1.0, 1.2), 'high': self.W(f, 0.25, sg * 0.95, 1.9),
                'front': self.W(f, 0.6, sg * 0.6, 1.0), 'back': self.W(f, -0.6, sg * 0.5, 1.1)}[kind]
    def hand(self, side, f, palm_c, fingers, palm, infl=1.0, pk='low'):
        self.ARMS.setdefault(side, []).append(('ik', f, V(palm_c), V(fingers), V(palm), infl, pk))
    def hand_local(self, side, f, lp, lfing, lpalm, infl=1.0, pk='low'):
        """hand in the actor's local frame (fwd, left, up) at frame f."""
        self.hand(side, f, self.W(f, *lp), self.WD(f, lfing), self.WD(f, lpalm), infl, pk)
    def rest(self, side, f): self.ARMS.setdefault(side, []).append(('rest', f))

    # ------------------------------------------------ fingers / face
    def grip(self, f, side, preset): self.ARMS.setdefault('G' + side, []).append((f, preset))
    def fb(self, f, name, ramp=8): self.FACE.append((f, name, ramp))
    def blink(self, *frames): self.BLINKS += list(frames)

    # ------------------------------------------------ write everything
    def finalize(self, f_end):
        rig, root = self.rig, self.root
        # root
        keys = {}
        for (f, x, y, z, yaw) in sorted(self.STANCES): keys[f] = (x, y, z, yaw, 'C')
        for (f0, f1, p0, p1, wy) in self.WALKS:
            z = self.stance_at(f0)[2]
            keys[f0] = (p0[0], p0[1], z, wy, 'L'); keys[f1] = (p1[0], p1[1], z, wy, 'C')
        prev_yaw = None
        for f in sorted(keys):
            x, y, z, yaw, it = keys[f]
            if prev_yaw is not None:
                while yaw - prev_yaw > 180: yaw -= 360
                while yaw - prev_yaw < -180: yaw += 360
            prev_yaw = yaw
            root.location = (x, y, z); root.rotation_euler = (0, 0, math.radians(yaw))
            root.keyframe_insert('location', frame=f); root.keyframe_insert('rotation_euler', frame=f)
        lin = {f for f, v in keys.items() if v[4] == 'L'}
        for fc in iter_fcurves(root.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR' if int(k.co.x) in lin else 'CONSTANT'
        # FK body + legs (+ hip drop)
        def keyq(bn, e, f):
            pb = rig.pose.bones[P + bn]; pb.rotation_mode = 'QUATERNION'
            pb.rotation_quaternion = Euler([math.radians(a) for a in e], 'XYZ').to_quaternion(); pb.keyframe_insert('rotation_quaternion', frame=f)
        for f, pose in sorted(self.BPOSE.items()):
            for bn, e in pose.items(): keyq(bn, e, f)
        hb = rig.pose.bones[P + 'Hips']
        for f, pose in sorted(self.LEGS.items()):
            d = pose.pop('_d')
            for bn, e in pose.items(): keyq(bn, e, f)
            if f not in self.HIPS:
                hb.location = (0, -d, 0); hb.keyframe_insert('location', frame=f)    # mixamo hips: local -Y ~ down? (checked in test)
        for f, (r, dz) in sorted(self.HIPS.items()):
            keyq('Hips', r, f)
            if dz is not None: hb.location = (0, -dz, 0); hb.keyframe_insert('location', frame=f)
        # arms
        for s in ('R', 'L'):
            tgt, po, ik, cr = self.T[s]
            for ev in sorted(self.ARMS.get(s, []), key=lambda e: e[1]):
                if ev[0] == 'rest':
                    ik.influence = 0; cr.influence = 0; ik.keyframe_insert('influence', frame=ev[1]); cr.keyframe_insert('influence', frame=ev[1])
                    continue
                _, f, pc, fing, palm, infl, pk = ev
                M = self.handM(s, fing, palm)
                tgt.location = self.wrist_for(pc, M, s); tgt.rotation_euler = Euler([math.radians(a) for a in eul(M)], 'XYZ')
                po.location = self.pole(s, f, pk)
                for o_, p_ in ((tgt, 'location'), (tgt, 'rotation_euler'), (po, 'location')): o_.keyframe_insert(p_, frame=f)
                ik.influence = infl; cr.influence = infl; ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)
            # fingers
            for f, preset in sorted(self.ARMS.get('G' + s, [])): self._grip(f, s, preset)
        # face
        kb = self.bodym.data.shape_keys.key_blocks
        cur = {k: 0.0 for k in FACE_KEYS}
        def key_all(f, vals):
            for k in FACE_KEYS:
                if k in kb: kb[k].value = vals.get(k, 0.0); kb[k].keyframe_insert('value', frame=f)
        key_all(1, cur)
        for f, name, ramp in sorted(self.FACE):
            key_all(f, cur); new = {k: 0.0 for k in FACE_KEYS}; new.update(EXPR[name]); key_all(f + ramp, new); cur = new
        key_all(f_end, cur)
        for f in self.BLINKS:
            for k in ('blink_L', 'blink_R'):
                if k not in kb: continue
                for ff, v in ((f - 1, 0.0), (f + 3, 1.0), (f + 5, 1.0), (f + 10, 0.0)):
                    kb[k].value = v; kb[k].keyframe_insert('value', frame=ff)

    FINGERS = ['Index', 'Middle', 'Ring', 'Pinky']
    def _grip(self, f, side, preset):
        rig = self.rig; S = 'Right' if side == 'R' else 'Left'
        c = {'relaxed': (12, 14, 10, 8, (10, 5, 5)), 'fist': (80, 95, 70, 85, (25, 30, 25)),
             'pinch': (45, 40, 25, 60, (30, 25, 20)), 'cup': (30, 30, 20, 25, (20, 10, 10)), 'flat': (4, 4, 2, 2, (5, 0, 0)),
             'point': (0, 0, 0, 75, (20, 20, 10)), 'thumb': (85, 95, 70, 85, (-10, 0, 0)), 'claw': (40, 50, 40, 40, (15, 10, 5))}[preset]
        base, mid, tip, others, th = c
        for k, fn in enumerate(self.FINGERS):
            a = (base, mid, tip)
            if preset in ('pinch', 'point') and fn != 'Index': a = (others, others * 0.9, others * 0.6)
            for j in range(3):
                pb = rig.pose.bones.get(P + S + 'Hand' + fn + str(j + 1))
                if pb is None: continue
                pb.rotation_mode = 'QUATERNION'
                spread = (k - 1.5) * (4 if preset == 'flat' else 0)
                pb.rotation_quaternion = Euler((math.radians(-a[j]), 0, math.radians(spread) if j == 0 else 0), 'XYZ').to_quaternion()
                pb.keyframe_insert('rotation_quaternion', frame=f)
        for j in range(3):
            pb = rig.pose.bones.get(P + S + 'HandThumb' + str(j + 1))
            if pb is None: continue
            pb.rotation_mode = 'QUATERNION'
            if preset == 'pinch' and side == 'R':
                e = (48, -48, -40) if j == 0 else (-28, 0, 0)
                pb.rotation_quaternion = Euler([math.radians(v) for v in e], 'XYZ').to_quaternion()
            elif preset == 'thumb':       # thumbs up / down: thumb straight out
                pb.rotation_quaternion = Euler((math.radians(10 if j == 0 else 0), 0, math.radians(-25 if j == 0 else 0)), 'XYZ').to_quaternion()
            else:
                pb.rotation_quaternion = Euler((math.radians(-th[j]), 0, 0), 'XYZ').to_quaternion()
            pb.keyframe_insert('rotation_quaternion', frame=f)
