"""Procedural character animation for the auto-rigged Tripo characters (mixamo bone names).
All controls are in WORLD space (rig object stays at the origin): body root, IK feet, IK hands, spine/head FK."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion, Euler
from hh_common import fcurves

R_ = math.radians
B = "mixamorig:"

def ev():
    bpy.context.view_layer.update()

def smooth(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

class Actor:
    def __init__(self, rig, body):
        self.rig, self.body = rig, body
        rig.location = (0, 0, 0); rig.rotation_euler = (0, 0, 0)
        bpy.context.view_layer.objects.active = rig
        for o in bpy.context.selected_objects:
            o.select_set(False)
        rig.select_set(True)
        bpy.ops.object.mode_set(mode="EDIT")
        eb = rig.data.edit_bones
        for s in ("Left", "Right"):
            for src, nm in ((B + s + "Foot", "IK_Foot_" + s), (B + s + "Hand", "IK_Hand_" + s)):
                b = eb.new(nm); b.head, b.tail, b.roll = eb[src].head.copy(), eb[src].tail.copy(), eb[src].roll
                b.use_deform = False; b.parent = None
            kn = eb[B + s + "Leg"].head.copy()
            p = eb.new("Pole_Knee_" + s); p.head = kn + Vector((0, -0.6, 0)); p.tail = p.head + Vector((0, 0, 0.1)); p.use_deform = False
            el = eb[B + s + "ForeArm"].head.copy(); sx = 1 if s == "Left" else -1
            p = eb.new("Pole_Elbow_" + s); p.head = el + Vector((0.2 * sx, 0.5, -0.1)); p.tail = p.head + Vector((0, 0, 0.1)); p.use_deform = False
        bpy.ops.object.mode_set(mode="POSE")
        self.PB = rig.pose.bones; self.BN = rig.data.bones
        for pb in self.PB:
            pb.rotation_mode = "QUATERNION"
        for s in ("Left", "Right"):
            for end, tgt, pole in ((B + s + "Leg", "IK_Foot_" + s, "Pole_Knee_" + s), (B + s + "ForeArm", "IK_Hand_" + s, "Pole_Elbow_" + s)):
                c = self.PB[end].constraints.new("IK"); c.target = rig; c.subtarget = tgt
                c.pole_target = rig; c.pole_subtarget = pole; c.chain_count = 2; c.iterations = 200
                c.use_tail = True
            for bone, tgt in ((B + s + "Foot", "IK_Foot_" + s), (B + s + "Hand", "IK_Hand_" + s)):
                cr = self.PB[bone].constraints.new("COPY_ROTATION"); cr.target = rig; cr.subtarget = tgt
        # IK targets on the bone TAIL (use_tail) -> target the ankle: put IK at foot head, so shift: chain end = Leg, tail = ankle
        self._calibrate_poles()
        bpy.ops.object.mode_set(mode="OBJECT")
        self.hips0 = self.BN[B + "Hips"].head_local.copy()
        self.ankle = {s: self.BN[B + s + "Foot"].head_local.copy() for s in ("Left", "Right")}
        self.wrist = {s: self.BN[B + s + "Hand"].head_local.copy() for s in ("Left", "Right")}
        self.H = rig.get("H", 1.7)

    def _calibrate_poles(self):
        import json, os
        from hh_common import ROOT
        cache = os.path.join(ROOT, "assets", "rigs", "poles.json")
        key = self.rig.name.replace("_LS", "")
        data = json.load(open(cache)) if os.path.exists(cache) else {}
        if key in data:
            for s in ("Left", "Right"):
                for end in (B + s + "Leg", B + s + "ForeArm"):
                    self.PB[end].constraints["IK"].pole_angle = data[key][end]
            return
        self._calibrate_poles_slow()
        data[key] = {end: self.PB[end].constraints["IK"].pole_angle for s in ("Left", "Right") for end in (B + s + "Leg", B + s + "ForeArm")}
        json.dump(data, open(cache, "w"), indent=1)

    def _calibrate_poles_slow(self):
        for s in ("Left", "Right"):
            for end, mid in ((B + s + "Leg", B + s + "Leg"), (B + s + "ForeArm", B + s + "ForeArm")):
                c = self.PB[end].constraints["IK"]
                ref = self.BN[mid].head_local.copy(); best = (0, 9)
                for d in range(-180, 180, 3):
                    c.pole_angle = R_(d); ev(); e = (self.PB[mid].head - ref).length
                    if e < best[1]:
                        best = (d, e)
                for d10 in range((best[0] - 3) * 10, (best[0] + 3) * 10):
                    c.pole_angle = R_(d10 / 10); ev(); e = (self.PB[mid].head - ref).length
                    if e < best[1]:
                        best = (d10 / 10, e)
                c.pole_angle = R_(best[0])

    # ---------------------------------------------------------------- low level
    def rest(self, n):
        return self.BN[n].matrix_local.copy()

    def key_world(self, n, f, M, rot=True, loc=True):
        pb = self.PB[n]
        pb.matrix = M  # rig at identity: armature space == world
        ev()
        if loc:
            pb.keyframe_insert("location", frame=f, group=n)
        if rot:
            pb.keyframe_insert("rotation_quaternion", frame=f, group=n)

    def key_rot(self, n, f, q):
        pb = self.PB[n]; pb.rotation_quaternion = q
        pb.keyframe_insert("rotation_quaternion", frame=f, group=n)

    def key_eul(self, n, f, x=0.0, y=0.0, z=0.0):
        """Local rotation in the bone's own axes (degrees)."""
        self.key_rot(n, f, Euler((R_(x), R_(y), R_(z)), "XYZ").to_quaternion())

    # ---------------------------------------------------------------- body
    def key_root(self, f, pos, yaw=0.0, lean=0.0, side=0.0, drop=0.0):
        """pos = (x, y) ground position of the pelvis; yaw: facing angle in degrees (0 = facing -Y)."""
        Rw = Matrix.Rotation(R_(yaw), 4, "Z") @ Matrix.Rotation(R_(-lean), 4, "X") @ Matrix.Rotation(R_(side), 4, "Y")
        p = Vector((pos[0], pos[1], self.hips0.z - drop))
        M = Matrix.Translation(p) @ Rw @ Matrix.Translation(-self.hips0) @ self.rest(B + "Hips")
        self.key_world(B + "Hips", f, M)

    def key_spine(self, f, flex=0.0, twist=0.0, side=0.0, head=(0.0, 0.0, 0.0)):
        """flex >0 bends forward (deg, distributed), twist turns the chest, head = (nod down, turn, tilt)."""
        for n, w in ((B + "Spine", 0.3), (B + "Spine1", 0.35), (B + "Spine2", 0.35)):
            self.key_eul(n, f, flex * w, twist * w, -side * w)
        self.key_eul(B + "Neck", f, head[0] * 0.4, head[1] * 0.4, -head[2] * 0.4)
        self.key_eul(B + "Head", f, head[0] * 0.6, head[1] * 0.6, -head[2] * 0.6)

    def key_foot(self, s, f, xy, yaw, lift=0.0, pitch=0.0, z=0.0):
        a = self.ankle[s]
        M = Matrix.Translation(Vector((xy[0], xy[1], z + a.z + lift))) @ Matrix.Rotation(R_(yaw), 4, "Z") @ \
            Matrix.Rotation(R_(pitch), 4, "X") @ Matrix.Translation(-a) @ self.rest("IK_Foot_" + s)
        self.key_world("IK_Foot_" + s, f, M)
        # knee pole in front of the knee
        pole = Vector((xy[0], xy[1], z + 0.5)) + Matrix.Rotation(R_(yaw), 3, "Z") @ Vector((0, -0.8, 0))
        self._key_pole("Pole_Knee_" + s, f, pole)

    def _key_pole(self, n, f, P):
        pb = self.PB[n]
        pb.location = self.rest(n).to_3x3().inverted() @ (P - self.BN[n].head_local)
        pb.keyframe_insert("location", frame=f, group=n)

    def hand_basis_rest(self, s):
        M = self.rest(B + s + "Hand").to_3x3()
        return M

    def key_hand(self, s, f, W, d, n, pole=None):
        """Wrist at world W; fingers point along d; palm faces n. Elbow pole (world) optional."""
        d = Vector(d).normalized(); n = Vector(n)
        z = -(n - d * n.dot(d)).normalized()        # bone Z ~ back of the hand
        x = d.cross(z).normalized()
        Rm = Matrix((x, d, z)).transposed().to_4x4()
        M = Matrix.Translation(Vector(W)) @ Rm
        self.key_world("IK_Hand_" + s, f, M)
        if pole is None:
            sx = 1 if s == "Left" else -1
            pole = Vector(W) + Vector((0.35 * sx, 0.45, -0.25))
        self._key_pole("Pole_Elbow_" + s, f, Vector(pole))

    # ---------------------------------------------------------------- composites
    def stance_feet(self, f, pos, yaw, width=1.0, z=0.0, toe_out=6.0):
        for s in ("Left", "Right"):
            sx = 1 if s == "Left" else -1
            o = Matrix.Rotation(R_(yaw), 3, "Z") @ Vector((self.ankle[s].x * width, self.ankle[s].y - self.hips0.y, 0))
            self.key_foot(s, f, (pos[0] + o.x, pos[1] + o.y), yaw + sx * toe_out, z=z)

    def local(self, pos, yaw, v, z=None):
        """Point given in the character's frame (x right(+X = his left), y back, z up) -> world."""
        o = Matrix.Rotation(R_(yaw), 3, "Z") @ Vector(v)
        return Vector((pos[0] + o.x, pos[1] + o.y, o.z if z is None else z))

    def ldir(self, yaw, v):
        return Matrix.Rotation(R_(yaw), 3, "Z") @ Vector(v)

    def arms_relaxed(self, f, pos, yaw, drop=0.0, swing=0.0, lean=0.0):
        """Hands hanging by the thighs, slightly forward, elbows soft. swing (-1..1) for walking."""
        H = self.H
        for s in ("Left", "Right"):
            sx = 1 if s == "Left" else -1
            sw = swing * (1 if s == "Right" else -1)
            W = self.local(pos, yaw, (sx * getattr(self, 'arm_w', 0.27) * H / 1.7, -0.03 - 0.10 * sw - lean * 0.004, 0), z=0.86 * H / 1.7 + 0.03 * abs(sw) - drop)
            d = self.ldir(yaw, (sx * 0.05, -0.15 - 0.2 * sw, -1.0))
            n = self.ldir(yaw, (-sx * 1.0, 0.1, 0))
            pole = self.local(pos, yaw, (sx * 0.6, 0.5, 0), z=1.0 * H / 1.7 - drop)
            self.key_hand(s, f, W, d, n, pole)

    def walk(self, path, yaw_fn, f0, f1, stride=0.62, duty=0.6, lift=0.07, bob=0.018, drop=0.02, lean=4.0, step=2,
             arms=True, z_fn=None, swing_amp=0.6, crouch_fn=None, head_fn=None):
        """path(f)->Vector(x,y); yaw_fn(f)->deg. Planted feet, swinging arms, bob."""
        frames = list(range(f0, f1 + 1)); dist = [0.0]
        for a_, b_ in zip(frames, frames[1:]):
            dist.append(dist[-1] + (path(b_) - path(a_)).length)
        zf = z_fn or (lambda x, y: 0.0)
        def foot_xy(s, f):
            p = path(f); yw = yaw_fn(f)
            o = Matrix.Rotation(R_(yw), 3, "Z") @ Vector((self.ankle[s].x * 0.8, 0, 0))
            return Vector((p.x + o.x, p.y + o.y)), yw
        for s, ph in (("Left", 0.0), ("Right", 0.5)):
            cyc = [d / stride + ph for d in dist]
            plant = {}
            per = {}
            for i, c in enumerate(cyc):
                per.setdefault(int(math.floor(c)), []).append(i)
            for pid, idx in per.items():
                st = [i for i in idx if (cyc[i] % 1.0) < duty]
                if st:
                    im = min(st, key=lambda i: abs((cyc[i] % 1.0) - duty / 2))
                    plant[pid] = foot_xy(s, frames[im])
            first = foot_xy(s, f0); last = foot_xy(s, f1)
            for i, f in enumerate(frames):
                if (i % step) and i != len(frames) - 1:
                    continue
                pid = int(math.floor(cyc[i])); fr = cyc[i] % 1.0
                if fr < duty:
                    xy, yw = plant.get(pid, first if i < len(frames) / 2 else last); lf = 0.0; pt = 0.0
                else:
                    a_ = plant.get(pid, first); b_ = plant.get(pid + 1, last); u = (fr - duty) / (1 - duty)
                    xy = a_[0].lerp(b_[0], smooth(u)); yw = a_[1] + (b_[1] - a_[1]) * smooth(u)
                    lf = lift * math.sin(math.pi * u); pt = 18 * math.sin(math.pi * u) - 6
                self.key_foot(s, f, xy, yw, lf, pt, z=zf(xy.x, xy.y))
        for i, f in enumerate(frames):
            if (i % step) and i != len(frames) - 1:
                continue
            p = path(f); c = (dist[i] / stride) % 1.0
            cr = crouch_fn(f) if crouch_fn else 0.0
            dz = drop + cr + bob * (0.5 + 0.5 * math.cos(4 * math.pi * c))
            yw = yaw_fn(f)
            zz = zf(p.x, p.y)
            self.key_root(f, (p.x, p.y), yaw=yw, lean=lean * 0.4 + cr * 40, side=2.5 * math.sin(2 * math.pi * c), drop=dz - zz)
            hd = head_fn(f) if head_fn else (0.0, 0.0, 0.0)
            self.key_spine(f, flex=lean + cr * 60, twist=-5 * math.sin(2 * math.pi * c), head=hd)
            if arms:
                self.arms_relaxed(f, (p.x, p.y), yw, drop=dz - zz, swing=swing_amp * math.sin(2 * math.pi * c), lean=lean)

    def stand(self, f, pos, yaw, breathe=0.0, lean=0.0, head=(0, 0, 0), drop=0.0, arms=True, side=0.0, twist=0.0):
        self.key_root(f, pos, yaw=yaw, lean=lean * 0.3, drop=drop + 0.004 * breathe, side=side)
        self.key_spine(f, flex=lean + 1.5 * breathe, head=head, twist=twist)
        if arms:
            self.arms_relaxed(f, pos, yaw, drop=drop)

    def face(self, f, **vals):
        """Expressions are on hold (client, Dec 16): faces stay neutral and clean, no face keys are animated."""
        return
        kb = self.body.data.shape_keys.key_blocks
        for n in ("smile", "frown", "brows_up", "brows_down", "jaw_open", "squint"):
            if n in kb:
                kb[n].value = vals.get(n, 0.0)
                kb[n].keyframe_insert("value", frame=f)

    def finalize(self):
        """Quaternion continuity (no sign flips), then Bezier keys with auto-clamped handles (no overshoot)."""
        quat_continuity(self.rig)
        for fc in fcurves(self.rig):
            for kp in fc.keyframe_points:
                kp.interpolation = "BEZIER"
                kp.handle_left_type = kp.handle_right_type = "AUTO_CLAMPED"
            fc.update()


def quat_continuity(obj):
    """Make successive quaternion keys lie in the same hemisphere (q and -q are the same rotation)."""
    groups = {}
    for fc in fcurves(obj):
        if fc.data_path.endswith("rotation_quaternion"):
            groups.setdefault(fc.data_path, {})[fc.array_index] = fc
    for path, chans in groups.items():
        if len(chans) != 4:
            continue
        frames = sorted({round(kp.co.x, 3) for fc in chans.values() for kp in fc.keyframe_points})
        def kpmap(fc):
            return {round(kp.co.x, 3): kp for kp in fc.keyframe_points}
        maps = [kpmap(chans[i]) for i in range(4)]
        prev = None
        for f in frames:
            if not all(f in m for m in maps):
                continue
            q = [maps[i][f].co.y for i in range(4)]
            if prev is not None and sum(a * b for a, b in zip(q, prev)) < 0:
                for i in range(4):
                    kp = maps[i][f]; kp.co.y = -kp.co.y
                    kp.handle_left.y = -kp.handle_left.y; kp.handle_right.y = -kp.handle_right.y
                q = [-x for x in q]
            prev = q
        for fc in chans.values():
            fc.update()
