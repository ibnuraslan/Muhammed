"""Performance framework (from C32 shots.py, generalised to several actors on copies of the Grafter rig).
Actor: stances (root jumps/walks), FK body/legs, IK hands with finger presets, face beats, blinks, then finalize()."""
import bpy, math, random
from mathutils import Vector, Matrix, Euler
from hlib import iter_fcurves
import char as CH
V = Vector
P = 'mixamorig:'

def yawM(yaw): return Matrix.Rotation(math.radians(yaw), 3, 'Z')
def eul(M): return [math.degrees(a) for a in M.to_euler('XYZ')]

_EX = {
    'annoyed_s': {'annoyed': 0.7, 'brows_down': 0.3}, 'angry_s': {'angry': 0.85, 'brows_angry': 0.3},
    'angry_peak': {'angry': 1.35, 'brows_angry': 0.8, 'vis_A': 0.5}, 'shout': {'angry': 0.9, 'brows_angry': 0.5, 'vis_A': 0.8},
    'shout_O': {'angry': 0.7, 'brows_angry': 0.4, 'vis_O': 0.8},
    'stubborn_peak': {'stubborn': 1.3, 'brows_angry': 0.6, 'frown': 0.5}, 'sad_peak': {'sad': 1.3, 'brows_sad': 0.9, 'frown': 0.5},
    'regret_peak': {'regret': 1.3, 'brows_sad': 0.7, 'sad': 0.4}, 'regret_s': {'regret': 0.8, 'brows_sad': 0.3},
    'surprise_peak': {'surprised': 1.35, 'eyes_wide': 0.8, 'brows_up': 0.7, 'vis_O': 0.35}, 'eyeswide': {'eyes_wide': 0.8, 'brows_up': 0.5},
    'jawdrop': {'surprised': 1.1, 'eyes_wide': 1.0, 'brows_up': 0.8, 'vis_A': 0.9},
    'frown_s': {'frown': 0.7, 'brows_down': 0.5}, 'wince': {'brows_down': 0.8, 'brows_angry': 0.4, 'smile_R': 0.3, 'vis_E': 0.3},
    'squint': {'brows_down': 0.9, 'brows_angry': 0.3, 'smile_R': 0.2},
    'tempted': {'smile_L': 0.55, 'brows_up': 0.4, 'eyes_wide': 0.2}, 'happy_peak': {'smile': 1.35, 'brows_up': 1.05, 'eyes_wide': 0.35, 'vis_A': 0.3},
    'grin': {'smile': 1.05, 'brows_up': 0.7, 'vis_A': 0.12}, 'laugh': {'smile': 1.25, 'vis_A': 0.65, 'brows_up': 0.85},
    'nervous': {'smile': 0.45, 'brows_sad': 0.3, 'brows_up': 0.45}, 'nervous2': {'smile_L': 0.45, 'brows_sad': 0.3},
    'sigh': {'sad': 0.5, 'brows_sad': 0.6, 'vis_O': 0.3}, 'sad_s': {'sad': 0.75, 'brows_sad': 0.4},
    'panic': {'eyes_wide': 1.0, 'brows_sad': 0.8, 'brows_up': 0.5, 'vis_O': 0.4}, 'panic2': {'eyes_wide': 0.8, 'brows_sad': 1.0, 'vis_E': 0.5, 'sad': 0.4},
    'horror': {'eyes_wide': 1.3, 'brows_sad': 0.9, 'brows_up': 0.6, 'vis_O': 0.6, 'sad': 0.3},
    'confused': {'brows_up': 0.5, 'brows_angry': 0.3, 'frown': 0.45, 'smile_R': 0.15},
    'flinch': {'eyes_wide': 0.9, 'brows_up': 0.8, 'vis_E': 0.4}, 'despair': {'sad': 1.2, 'brows_sad': 1.0, 'vis_A': 0.35},
    'scream': {'angry': 0.6, 'brows_sad': 0.9, 'vis_A': 1.0, 'sad': 0.4},
    'cold': {'stubborn': 0.4, 'smile': 0.3}, 'cold_smile': {'stubborn': 0.3, 'smile': 0.55, 'smile_L': 0.2},
    'cold_blink': {'stubborn': 0.45, 'smile': 0.25, 'brows_down': 0.15}, 'cold_lid': {'stubborn': 0.35, 'smile_L': 0.4, 'brows_up': 0.1},
    'calm': {'smile': 0.4, 'brows_up': 0.25},
    'proud_s': {'smile': 0.9, 'brows_up': 0.55},
}
for _k, _d in _EX.items():
    _d = dict(_d)
    if 'eyes_wide' in _d: _d['eyes_wide'] = min(_d['eyes_wide'], 0.65)
    if 'surprised' in _d: _d['surprised'] = min(_d['surprised'], 1.0)
    if 'brows_up' in _d and ('eyes_wide' in _d or 'surprised' in _d): _d['brows_up'] = min(_d['brows_up'], 0.6)
    # v203 director audit (huge brows / broken moustaches): no shape key past these on any face
    CAP = {'brows_up': 0.55, 'brows_sad': 0.6, 'brows_angry': 0.5, 'brows_down': 0.5, 'frown': 0.5, 'sad': 0.7, 'angry': 0.8,
           'regret': 0.8, 'stubborn': 0.8, 'surprised': 0.8, 'smile': 0.9, 'vis_A': 0.6, 'vis_O': 0.5, 'vis_E': 0.4}
    for k_, v_ in CAP.items():
        if k_ in _d: _d[k_] = min(_d[k_], v_)
    _EX[_k] = _d
CH.EXPR.update(_EX)
for _k in list(CH.EXPR):      # the base character expressions too
    _d = dict(CH.EXPR[_k])
    for k_, v_ in {'brows_up': 0.55, 'brows_sad': 0.6, 'brows_angry': 0.5, 'brows_down': 0.5, 'frown': 0.5, 'sad': 0.7, 'angry': 0.8,
                   'regret': 0.8, 'stubborn': 0.8, 'surprised': 0.8, 'smile': 0.9}.items():
        if k_ in _d: _d[k_] = min(_d[k_], v_)
    CH.EXPR[_k] = _d

class Actor:
    def __init__(self, name, root, rig, body, ikt, fend):
        self.name, self.root, self.rig, self.bodyob, self.ikt, self.fend = name, root, rig, body, ikt, fend
        self.ST = []; self.WALK = []; self.BP = {}; self.LG = {}; self.FACE = []; self.BL = []
    # ---- placement
    def stance(self, f, x, y, z, yaw): self.ST.append((f, x, y, z, yaw))
    def walk(self, f0, f1, p0, p1): self.WALK.append((f0, f1, p0, p1))
    def at(self, f):
        s = [x for x in sorted(self.ST) if x[0] <= f]; s = s[-1] if s else sorted(self.ST)[0]
        x, y, z, yaw = s[1:]
        for (f0, f1, p0, p1) in self.WALK:
            if s[0] <= f0 <= f:
                t = min(1.0, (f - f0) / float(f1 - f0)); x = p0[0] + (p1[0] - p0[0]) * t; y = p0[1] + (p1[1] - p0[1]) * t
        return x, y, z, yaw
    def W(self, f, lx, ly, lz):
        x, y, z, yaw = self.at(f); return V((x, y, z)) + yawM(yaw) @ V((lx, ly, lz))
    def WD(self, f, d): return yawM(self.at(f)[3]) @ V(d)
    # ---- body
    def body(self, f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0):
        self.BP[f] = {'Spine': (lean * 0.4, twist * 0.3, 0), 'Spine1': (lean * 0.4, twist * 0.35, 0), 'Spine2': (lean * 0.2, twist * 0.35, 0),
                      'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}
    def legs(self, f, kind, phase=0.0):
        if kind == 'stand': d = 0.0; ul = (2, 2); lg = (-3, -3); ft = (1, 1)
        elif kind == 'sit': d = 0.40; ul = (86, 86); lg = (-88, -88); ft = (2, 2)
        elif kind == 'stool': d = 0.30; ul = (78, 74); lg = (-70, -82); ft = (-6, 0)
        elif kind == 'walk':
            s = math.sin(phase); d = 0.015 + 0.012 * abs(math.cos(phase))
            ul = (18 * s, -18 * s); lg = (-8 - 30 * max(0, math.cos(phase)), -8 - 30 * max(0, -math.cos(phase))); ft = (4 - 8 * s, 4 + 8 * s)
        elif kind == 'stride':
            s = math.sin(phase); d = 0.02 + 0.016 * abs(math.cos(phase))
            ul = (26 * s, -26 * s); lg = (-10 - 40 * max(0, math.cos(phase)), -10 - 40 * max(0, -math.cos(phase))); ft = (6 - 10 * s, 6 + 10 * s)
        elif kind == 'back':     # resisted backward walk
            s = math.sin(phase); d = 0.03 + 0.012 * abs(math.cos(phase))
            ul = (-12 * s + 6, 12 * s + 6); lg = (-14 - 22 * max(0, -math.cos(phase)), -14 - 22 * max(0, math.cos(phase))); ft = (2, 2)
        self.LG[f] = {'LeftUpLeg': (ul[0], 0, 0), 'RightUpLeg': (ul[1], 0, 0), 'LeftLeg': (lg[0], 0, 0), 'RightLeg': (lg[1], 0, 0),
                      'LeftFoot': (ft[0], 0, 0), 'RightFoot': (ft[1], 0, 0), '_d': d, '_k': kind}
    def walk_cycle(self, f0, f1, kind='walk', steps_per_s=1.9):
        n = max(2, int((f1 - f0) / 6))
        for i in range(n + 1):
            f = f0 + round((f1 - f0) * i / n); ph = 2 * math.pi * steps_per_s / 2 * (f - f0) / 60.0
            self.legs(f, kind, ph)
    # ---- hands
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
        return {'low': self.W(f, -0.35, sg * 0.75, 0.85), 'out': self.W(f, 0.1, sg * 1.0, 1.2), 'high': self.W(f, 0.25, sg * 0.95, 1.9),
                'front': self.W(f, 0.6, sg * 0.6, 1.0), 'back': self.W(f, -0.6, sg * 0.5, 1.0), 'down': self.W(f, 0.0, sg * 0.5, 0.2)}[kind]
    def hand(self, side, f, palm_c, fingers, palm, infl=1.0, pk='low'):
        M = self.handM(side, fingers, palm); CH.key_ik(self.ikt, side, f, self.wrist_for(palm_c, M, side), eul(M), self.pole(side, f, pk), infl)
    def handL(self, side, f, lc, lf, lp, infl=1.0, pk='low'):
        """hand in actor-local coords: palm centre (fwd,left,up), finger dir, palm normal"""
        self.hand(side, f, self.W(f, *lc), self.WD(f, lf), self.WD(f, lp), infl, pk)
    def rest(self, side, f):
        tgt, po, ik, cr = self.ikt[side]; ik.influence = 0; cr.influence = 0
        ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)
    def grip(self, f, side, preset): CH.grip(self.rig, f, side, preset)
    def fb(self, f, name, ramp=8): self.FACE.append((f, name, ramp))
    def blink(self, *fs): self.BL.extend(fs)
    # ---- bake
    def finalize(self, breathe=True, seed=7):
        rig = self.rig; rngi = random.Random(seed)
        frs = sorted(self.BP)
        for f in frs: CH.key_pose(rig, f, self.BP[f])
        if breathe and frs:
            for f in range(frs[0], self.fend, 30):
                prev = [g for g in frs if g <= f]; nxt = [g for g in frs if g > f]
                if not prev or (nxt and nxt[0] - f < 10) or f - prev[-1] < 10: continue
                br = 1.2 * math.sin(f / 30 * math.pi)
                pz = {k: (v[0] + (br if k in ('Spine1', 'Spine2') else 0) + rngi.uniform(-0.6, 0.6), v[1] + rngi.uniform(-1.5, 1.5), v[2] + rngi.uniform(-0.8, 0.8)) for k, v in self.BP[prev[-1]].items()}
                CH.key_pose(rig, f, pz)
        hips = rig.pose.bones[P + 'Hips']
        # a static leg pose (stand/sit/stool) HOLDS until the next leg key: no slow hip slide across a long shot
        # (the stool->sit interpolation sank the booth sitter 10 cm into the stool). Keys < 40 frames apart = a real move.
        lk = sorted(self.LG)
        for a_, b_ in zip(lk, lk[1:]):
            if self.LG[a_].get('_k') in ('stand', 'sit', 'stool') and b_ - a_ > 40 and (b_ - 1) not in self.LG:
                self.LG[b_ - 1] = dict(self.LG[a_])
        for f in sorted(self.LG):
            d = self.LG[f]; CH.key_pose(rig, f, {k: v for k, v in d.items() if not k.startswith('_')})
            hips.location = (0, -d['_d'], 0); hips.keyframe_insert('location', frame=f)
        keys = {}
        for (f, x, y, z, yaw) in sorted(self.ST): keys[f] = (x, y, z, yaw)
        starts = set()
        for (f0, f1, p0, p1) in self.WALK:
            x, y, z, yaw = self.at(f0); keys[f0] = (p0[0], p0[1], z, yaw); keys[f1] = (p1[0], p1[1], z, yaw); starts.add(f0)
        for f in sorted(keys):
            x, y, z, yaw = keys[f]
            self.root.location = (x, y, z); self.root.rotation_euler = (0, 0, math.radians(yaw))
            self.root.keyframe_insert('location', frame=f); self.root.keyframe_insert('rotation_euler', frame=f)
        if self.root.animation_data:
            for fc in iter_fcurves(self.root.animation_data.action):
                for k in fc.keyframe_points: k.interpolation = 'LINEAR' if int(k.co.x) in starts else 'CONSTANT'
        if self.FACE: CH.face_beats(self.bodyob, self.FACE, self.fend)
        if self.BL: CH.blinks(self.bodyob, sorted(set(self.BL)))

def child_of(o, rig, bone, f_on, f_off=None):
    """attach prop o to a bone at f_on keeping its current world pose (no gap); optional release at f_off."""
    sc = bpy.context.scene; vl = bpy.context.view_layer
    c = o.constraints.new('CHILD_OF'); c.target = rig; c.subtarget = P + bone
    sc.frame_set(f_on); vl.update()
    c.inverse_matrix = (rig.matrix_world @ rig.pose.bones[P + bone].matrix).inverted()
    c.influence = 0.0; c.keyframe_insert('influence', frame=max(1, f_on - 1))
    c.influence = 1.0; c.keyframe_insert('influence', frame=f_on)
    if f_off:
        c.keyframe_insert('influence', frame=f_off); c.influence = 0.0; c.keyframe_insert('influence', frame=f_off + 1)
    for fc in iter_fcurves(o.animation_data.action):
        if 'influence' in fc.data_path:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    return c

def follow(o, rig, bone, f0, f1, rel=None, step=1):
    """bake o rigidly following a bone from f0..f1 (rel = bone-space matrix, default = pose at f0)."""
    sc = bpy.context.scene; vl = bpy.context.view_layer
    sc.frame_set(f0); vl.update()
    Mh0 = rig.matrix_world @ rig.pose.bones[P + bone].matrix
    if rel is None: rel = Mh0.inverted() @ o.matrix_world
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f); vl.update(); Mh = rig.matrix_world @ rig.pose.bones[P + bone].matrix
        o.matrix_world = Mh @ rel
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f); o.keyframe_insert('scale', frame=f)
    return rel
