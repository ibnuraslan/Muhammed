"""v204 helpers (applied on the packed v203 file): action fcurve access, key cleanup, seated legs, a procedural walk for the
Mixamo cast rigs (legs FK in armature space, rig forward = +X), IK target keying, camera shots, prop appends."""
import bpy, math
from mathutils import Vector as V, Matrix, Euler, Quaternion

sc = bpy.context.scene
FPS = 60
P = 'mixamorig:'
def F(t): return 1 + round(t * FPS)
def ss(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def lerp(a, b, t): return a + (b - a) * t
def upd(): bpy.context.view_layer.update()

def fcurves(idb):
    ad = getattr(idb, 'animation_data', None)
    a = ad.action if ad else None
    if a is None: return []
    if hasattr(a, 'fcurves') and len(a.fcurves): return list(a.fcurves)
    out = []
    for l in a.layers:
        for s in l.strips:
            for cb in s.channelbags: out += list(cb.fcurves)
    return out

def clear_keys(idb, f0, f1, pred=lambda fc: True):
    for fc in fcurves(idb):
        if not pred(fc): continue
        for k in [k for k in fc.keyframe_points if f0 - 0.01 <= k.co.x <= f1 + 0.01][::-1]:
            fc.keyframe_points.remove(k)

def interp_all(idb, kind='CONSTANT', f0=None, f1=None, pred=lambda fc: True):
    for fc in fcurves(idb):
        if not pred(fc): continue
        for k in fc.keyframe_points:
            if (f0 is None or k.co.x >= f0 - 0.01) and (f1 is None or k.co.x <= f1 + 0.01): k.interpolation = kind

def bone_path_pred(names):
    return lambda fc: any(('"%s"' % n) in fc.data_path for n in names)

LEGS = ['LeftUpLeg', 'LeftLeg', 'LeftFoot', 'RightUpLeg', 'RightLeg', 'RightFoot']

class Actor:
    def __init__(self, rig, root, T=None):
        self.rig = bpy.data.objects[rig]; self.root = bpy.data.objects[root]
        self.T = T        # dict side -> (target, pole, ik_constraint)
        self.pb = self.rig.pose.bones
    def hips_rest(self):
        """hip bone head in rig space with the root at the origin, unrotated, legs in rest"""
        return self.pb[P + 'Hips'].head.copy()
    # ---- root
    def key_root(self, f, loc, yaw_deg=0.0, roll=(0.0, 0.0)):
        self.root.location = loc; self.root.keyframe_insert('location', frame=f)
        self.root.rotation_euler = (math.radians(roll[0]), math.radians(roll[1]), math.radians(yaw_deg))
        self.root.keyframe_insert('rotation_euler', frame=f)
    # ---- legs (armature space). bend about the rig's lateral axis (local Y); negative = thigh forward
    def leg_rest_mats(self):
        """standing leg matrices (armature space) at the rest pose of the leg chain"""
        saved = {n: self.pb[P + n].rotation_quaternion.copy() for n in LEGS}
        for n in LEGS: self.pb[P + n].rotation_quaternion = (1, 0, 0, 0)
        upd()
        m = {n: self.pb[P + n].matrix.copy() for n in LEGS}
        for n, q in saved.items(): self.pb[P + n].rotation_quaternion = q
        upd()
        return m
    def set_legs(self, rest, ang):
        """ang: dict side -> (thigh_deg, knee_deg, ankle_deg); thigh rotation about lateral axis (neg = forward),
        knee bend relative to thigh (pos = shin back), ankle relative to shin (keeps the foot level when 0 = -(thigh+knee))"""
        for side in ('Left', 'Right'):
            th, kn, an = ang[side]
            up = self.pb[P + side + 'UpLeg']; lo = self.pb[P + side + 'Leg']; ft = self.pb[P + side + 'Foot']
            m = rest[side + 'UpLeg']; t = m.translation.copy()
            R1 = Matrix.Rotation(math.radians(th), 4, 'Y')
            nm = R1 @ Matrix.Translation(-t) @ m; nm.translation = t
            up.matrix = nm; upd()
            m2 = rest[side + 'Leg']; t2 = lo.matrix.translation.copy()
            R2 = Matrix.Rotation(math.radians(th + kn), 4, 'Y')
            n2 = R2 @ Matrix.Translation(-m2.translation) @ m2; n2.translation = t2
            lo.matrix = n2; upd()
            m3 = rest[side + 'Foot']; t3 = ft.matrix.translation.copy()
            R3 = Matrix.Rotation(math.radians(th + kn + an), 4, 'Y')
            n3 = R3 @ Matrix.Translation(-m3.translation) @ m3; n3.translation = t3
            ft.matrix = n3; upd()
    def key_legs(self, f):
        for n in LEGS: self.pb[P + n].keyframe_insert('rotation_quaternion', frame=f)
    def clear_legs(self, f0, f1):
        clear_keys(self.rig, f0, f1, bone_path_pred([P + n for n in LEGS]))
    def keep_legs_outside(self, f0, f1):
        """key the current (pre-edit) leg pose at f0-1 and f1+1 so edits inside stay inside"""
        out = {}
        for f in (f0 - 1, f1 + 1):
            sc.frame_set(f); out[f] = {n: self.pb[P + n].rotation_quaternion.copy() for n in LEGS}
        return out
    def restore_legs(self, saved):
        for f, d in saved.items():
            for n, q in d.items():
                self.pb[P + n].rotation_quaternion = q; self.pb[P + n].keyframe_insert('rotation_quaternion', frame=f)
    # ---- seated span: hip joint placed at world `hip` (x,y,z), facing yaw
    def seat(self, f0, f1, hip, yaw, thigh=-86, knee=84, foot=2, roll=(0, 0)):
        saved = self.keep_legs_outside(f0, f1)
        self.clear_legs(f0 - 1, f1 + 1)
        sc.frame_set(f0)
        rest = self.leg_rest_mats()
        hr = self.hips_rest()
        R = Matrix.Rotation(math.radians(yaw), 3, 'Z')
        loc = V(hip) - R @ hr
        for f in range(f0, f1 + 1, 1):
            self.key_root(f, loc, yaw, roll)
        self.set_legs(rest, {'Left': (thigh, knee, foot), 'Right': (thigh, knee, foot)})
        for f in (f0, f1): self.key_legs(f)
        self.restore_legs(saved)
        interp_all(self.rig, 'CONSTANT', f0 - 1, f0 - 1, bone_path_pred([P + n for n in LEGS]))
        interp_all(self.rig, 'CONSTANT', f1, f1, bone_path_pred([P + n for n in LEGS]))
        interp_all(self.root, 'CONSTANT')
        return loc
    # ---- walk along a path: pos(f) -> world (x,y) of the hips, yaw(f) in degrees; cadence from speed
    def walk(self, f0, f1, pos, yaw, step_len=0.56, amp=21, knee_swing=38, bob=0.025, standz=0.0, saved_extra=None):
        saved = self.keep_legs_outside(f0, f1)
        self.clear_legs(f0 - 1, f1 + 1)
        sc.frame_set(f0)
        rest = self.leg_rest_mats(); hr = self.hips_rest()
        dist = 0.0; prev = V(pos(f0))
        for f in range(f0, f1 + 1):
            p = V(pos(f)); dist += (p - prev).length; prev = p
            ph = (dist / (2 * step_len)) * 2 * math.pi          # one cycle = two steps
            moving = min(1.0, (V(pos(min(f + 3, f1))) - V(pos(max(f - 3, f0)))).length * 10)
            a = amp * moving
            ang = {}
            for side, off in (('Left', 0.0), ('Right', math.pi)):
                s = math.sin(ph + off)
                th = -a * s                                        # forward when s>0
                swing = max(0.0, math.cos(ph + off))               # knee bends while the leg swings forward
                kn = knee_swing * swing * moving + 4
                an = -(th + kn) * 0.6
                ang[side] = (th, kn, an)
            R = Matrix.Rotation(math.radians(yaw(f)), 3, 'Z')
            z = standz - bob * moving * abs(math.cos(ph))
            loc = V((p.x, p.y, 0.0)) - R @ V((hr.x, hr.y, 0.0)) + V((0, 0, z))
            self.key_root(f, loc, yaw(f))
            self.set_legs(rest, ang); self.key_legs(f)
        self.restore_legs(saved)
        interp_all(self.root, 'CONSTANT')

# ---- IK targets riding along (world positions per frame)
def key_target(name, f, loc, rot=None):
    o = bpy.data.objects[name]
    o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None:
        o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
def ik_con(rig, side):
    S = 'Left' if side == 'L' else 'Right'
    return [c for c in bpy.data.objects[rig].pose.bones[P + S + 'ForeArm'].constraints if c.type == 'IK'][0]
def key_infl(rig, side, f, v):
    c = ik_con(rig, side); c.influence = v; c.keyframe_insert('influence', frame=f)

# ---- camera
class Cam:
    def __init__(self):
        self.cam = sc.camera
        self.aim = [c.target for c in self.cam.constraints if c.type == 'TRACK_TO'][0]
    def put(self, f, cl, al, lens):
        self.cam.location = cl; self.cam.keyframe_insert('location', frame=f)
        self.aim.location = al; self.aim.keyframe_insert('location', frame=f)
        self.cam.data.lens = lens; self.cam.data.keyframe_insert('lens', frame=f)
    def shot(self, t0, t1, c0, c1, a0, a1, l0, l1, last=False, ease=True):
        f0, f1 = F(t0), F(t1)
        for f in range(f0, f1 + (1 if last else 0)):
            u = (f - f0) / max(1, f1 - f0); u = ss(u) if ease else u
            self.put(f, V(c0).lerp(V(c1), u), V(a0).lerp(V(a1), u), lerp(l0, l1, u))
    def track(self, t0, t1, fn, last=False):
        """fn(f, u) -> (cam_loc, aim_loc, lens)"""
        f0, f1 = F(t0), F(t1)
        for f in range(f0, f1 + (1 if last else 0)):
            u = (f - f0) / max(1, f1 - f0)
            c, a, l = fn(f, u); self.put(f, c, a, l)
    def linear(self):
        for idb in (self.cam, self.aim, self.cam.data):
            for fc in fcurves(idb):
                for k in fc.keyframe_points: k.interpolation = 'LINEAR'

def append_objects(blend, coll):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = list(src.objects)
    objs = [o for o in dst.objects if o]
    for o in objs: coll.objects.link(o)
    return objs

def hide(names):
    for n in names:
        o = bpy.data.objects.get(n)
        if o:
            o.hide_render = True; o.hide_viewport = True
            for c in o.children_recursive: c.hide_render = True; c.hide_viewport = True

def world_bone(rig, b):
    r = bpy.data.objects[rig]; return r.matrix_world @ r.pose.bones[P + b].head

SPINE = ['Spine', 'Spine1', 'Spine2']
def lean(actor, f0, f1, deg, ramp=24, step=3, bones=SPINE, axis='X'):
    """add a forward lean (deg split over the spine bones) inside [f0,f1], ramped in/out; keeps the existing idle motion"""
    rig = actor.rig; pb = actor.pb
    frames = sorted(set(list(range(f0, f1 + 1, step)) + [f1]))
    cur = {}
    for f in frames:
        sc.frame_set(f); cur[f] = {b: pb[P + b].rotation_quaternion.copy() for b in bones}
    clear_keys(rig, f0, f1, bone_path_pred([P + b for b in bones]))
    for f in frames:
        w = min(1.0, (f - f0) / ramp, (f1 - f) / ramp); w = ss(max(0.0, w))
        for b in bones:
            q = cur[f][b] @ Euler((math.radians(deg * w / len(bones)) if axis == 'X' else 0, 0, 0), 'XYZ').to_quaternion()
            pb[P + b].rotation_quaternion = q; pb[P + b].keyframe_insert('rotation_quaternion', frame=f)

def clear_infl(rig, side, f0, f1):
    S = 'Left' if side == 'L' else 'Right'
    clear_keys(bpy.data.objects[rig], f0, f1, lambda fc: ('"%s%sForeArm"' % (P, S)) in fc.data_path and 'influence' in fc.data_path)

def hand_flip(rig, side, tgt_name, f0, f1, extra=None, step=2):
    """palm-down hands: drive the HandRot copy-rotation with the hand's own IK-only rotation turned 180 deg about the finger axis"""
    r = bpy.data.objects[rig]; S = 'Left' if side == 'L' else 'Right'
    hb = r.pose.bones[P + S + 'Hand']
    cr = [c for c in hb.constraints if c.type == 'COPY_ROTATION'][0]
    clear_keys(r, f0 - 1, f1 + 1, lambda fc: ('"%s%sHand"' % (P, S)) in fc.data_path and 'influence' in fc.data_path)
    tg = bpy.data.objects[tgt_name]
    clear_keys(tg, f0 - 1, f1 + 1, lambda fc: fc.data_path == 'rotation_euler')
    cr.influence = 0.0
    frames = sorted(set(list(range(f0, f1 + 1, step)) + [f1]))
    rots = {}
    for f in frames:
        cr.influence = 0.0; sc.frame_set(f)
        cr.influence = 0.0; upd()
        m = r.matrix_world @ hb.matrix
        _, q, _ = m.decompose()
        R = q.to_matrix() @ Matrix.Rotation(math.pi, 3, 'Y')
        if extra: R = R @ extra
        rots[f] = R.to_euler('XYZ')
    for f in frames:
        tg.rotation_euler = rots[f]; tg.keyframe_insert('rotation_euler', frame=f)
    for f, v in ((f0 - 1, 0.0), (f0, 1.0), (f1, 1.0), (f1 + 1, 0.0)):
        cr.influence = v; cr.keyframe_insert('influence', frame=f)
