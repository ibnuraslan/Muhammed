"""SwedishCoffee v013: a small person-control layer over anim_lib (make_human_ctrl / Human) and hand_poses.
Every MPFB rig stays at the origin; the root bone is keyed to place the body (world = armature space)."""
import bpy, math
from mathutils import Vector, Matrix, Quaternion, Euler
from mathutils.bvhtree import BVHTree

GZ = {"v": 0.0}
def ground_z(x, y):            # overrides anim_lib's ground (the walk/foot helpers read the current floor height)
    return GZ["v"]

def Rz(deg): return Matrix.Rotation(math.radians(deg), 3, 'Z')
def fwd_of(yaw): return Rz(yaw) @ Vector((0, -1, 0))
def left_of(yaw): return Rz(yaw) @ Vector((1, 0, 0))
def yaw_to(dx, dy):
    """yaw so the character (rest facing -Y) faces the direction (dx, dy)"""
    return math.degrees(math.atan2(dx, -dy))

def bvh_eval(obj):
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); e = obj.evaluated_get(dg); me = e.to_mesh(); Mw = obj.matrix_world
    b = BVHTree.FromPolygons([Mw @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return b
def ray_hit(objs, origin, direction, dist=5.0):
    best = None
    for o in objs:
        h = bvh_eval(o).ray_cast(Vector(origin), Vector(direction).normalized(), dist)
        if h[0] is not None and (best is None or h[3] < best[3]): best = h
    return best

class Person:
    def __init__(self, name):
        self.n = name; self.rig = bpy.data.objects[name]
        self.CT = make_human_ctrl(self.rig)
        add_hand_limits(self.rig)
        for pb in self.rig.pose.bones: pb.rotation_mode = 'QUATERNION'
        for s in "LR":
            lo = self.rig.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True
            lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
        self.H = Human(self.CT)
        self.body = bpy.data.objects[name + ".body"]; self.clothes = bpy.data.objects.get(name + ".clothes")
        self.meshes = [c for c in self.rig.children if c.type == 'MESH']
        self.meshes += [o for o in bpy.data.objects if o.type == 'MESH' and o not in self.meshes and any(c.type == 'CHILD_OF' and c.target == self.rig and c.name == "on_head" for c in o.constraints)]   # hats, crown, gems
        self._hs = None
        # lower-lip point in the head bone's rest frame (for drinking)
        B = self.rig.data.bones; eL = B["eye.L"].head_local; eR = B["eye.R"].head_local; ez = (eL.z + eR.z) / 2
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); ev_ = self.body.evaluated_get(dg); me_ = ev_.to_mesh()
        cand = [v.co.copy() for v in me_.vertices if abs(v.co.x) < 0.01 and ez - 0.10 < v.co.z < ez - 0.06]
        ev_.to_mesh_clear()
        lip = min(cand, key=lambda c: c.y)
        self.lip_local = B["head"].matrix_local.inverted() @ lip
        self.eye_mid_local = B["head"].matrix_local.inverted() @ ((eL + eR) / 2)
        self.L1 = (B["upperleg01.L"].head_local - B["lowerleg01.L"].head_local).length
        self.L2 = (B["lowerleg01.L"].head_local - B["foot.L"].head_local).length
        self.ankle_h = B["foot.L"].head_local.z
        self.hip_h = B["upperleg01.L"].head_local.z

    # ---------------------------------------------------------------- body
    def root(self, f, pos, yaw=0.0, flex=0.0, side=0.0):
        self.H.key_root(f, Vector(pos), yaw=yaw, flex=flex, side=side)

    def feet(self, f, pos, yaw, floor=0.0, spread=0.11, fwd=(0.0, 0.0), lift=(0.0, 0.0), pitch=(0.0, 0.0)):
        for i, (s, sg) in enumerate((("L", 1), ("R", -1))):
            a = self.CT.BN["foot." + s].head_local
            off = Rz(yaw) @ Vector((sg * spread, a.y - self.H.root_head.y - fwd[i], 0))
            tgt = Vector((pos[0], pos[1], floor + a.z + lift[i])) + off
            M = Matrix.Translation(tgt) @ Rz(yaw).to_4x4() @ Matrix.Rotation(math.radians(pitch[i]), 4, 'X') @ Matrix.Translation(-a) @ self.CT.rest("IK_foot." + s)
            self.CT.key_world("IK_foot." + s, f, M)
            self.pole(s, f, tgt + Rz(yaw) @ Vector((sg * 0.05, -0.8, 0.45)), "knee")

    def stand(self, f, xy, yaw, floor=0.0, flex=2.0, side=0.0, dz=0.0, spread=0.11, fwd=(0.0, 0.0)):
        GZ["v"] = floor
        self.root(f, Vector((xy[0], xy[1], floor + self.H.root_head.z - 0.012 + dz)), yaw=yaw, flex=flex, side=side)
        self.feet(f, xy, yaw, floor, spread=spread, fwd=fwd)

    def sit(self, f, seat, yaw, flex=4.0, knee_fwd=0.0, spread=0.13, floor=0.0, side=0.0):
        """pelvis ON the seat surface point `seat` (world), thighs forward, feet flat on the floor"""
        F = fwd_of(yaw)
        hip = Vector(seat) + Vector((0, 0, 0.095))
        pos = hip + Vector((0, 0, self.H.root_head.z - self.hip_h))
        self.root(f, pos, yaw=yaw, flex=flex, side=side)
        for s, sg in (("L", 1), ("R", -1)):
            a = self.CT.BN["foot." + s].head_local
            ank = hip + F * (self.L1 * 0.92 + knee_fwd) + left_of(yaw) * sg * spread
            ank.z = floor + self.ankle_h
            M = Matrix.Translation(ank) @ Rz(yaw).to_4x4() @ Matrix.Translation(-a) @ self.CT.rest("IK_foot." + s)
            self.CT.key_world("IK_foot." + s, f, M)
            self.pole(s, f, ank + F * 0.8 + Vector((0, 0, 0.5)) + left_of(yaw) * sg * 0.08, "knee")

    def spine(self, f, flex=0.0, twist=0.0, side=0.0):
        for n, w in Human.SPINE_W.items():
            self.CT.key_rot(n, f, [("X", flex * w), ("Y", side * w), ("Z", twist * w)])

    def head_signs(self):
        if self._hs: return self._hs
        rig = self.rig; pb = rig.pose.bones["head"]; q0 = pb.rotation_quaternion.copy(); bpy.context.view_layer.update()
        e0 = rig.pose.bones["eye.L"].head.copy(); out = {}
        for ax, i in (("X", 0), ("Z", 2)):
            pb.rotation_quaternion = Quaternion(Vector([1 if k == i else 0 for k in range(3)]), math.radians(10)); bpy.context.view_layer.update()
            out[ax] = rig.pose.bones["eye.L"].head - e0; pb.rotation_quaternion = q0; bpy.context.view_layer.update()
        self._hs = (1 if out["X"].z < 0 else -1, 1 if out["Z"].x > 0 else -1)
        return self._hs

    def head(self, f, yaw=0.0, pitch=0.0, roll=0.0):
        """yaw +: toward the character's own left; pitch +: look down"""
        sx, sz = self.head_signs()
        for n, w in (("neck01", 0.25), ("neck02", 0.25), ("neck03", 0.2), ("head", 0.3)):
            self.CT.key_rot(n, f, [("X", sx * pitch * w), ("Y", roll * w), ("Z", sz * yaw * w)])

    def pole(self, s, f, target, kind="elbow"):
        n = ("Pole_elbow." if kind == "elbow" else "Pole_knee.") + s; pb = self.CT.PB[n]
        pb.location = self.CT.rest(n).to_3x3().inverted() @ (Vector(target) - self.CT.BN[n].head_local)
        pb.keyframe_insert("location", frame=f, group=n)

    # ---------------------------------------------------------------- world reads (after keys, at frame f)
    def bw(self, bone): return self.rig.matrix_world @ self.rig.pose.bones[bone].matrix
    def bh(self, bone): return self.rig.matrix_world @ self.rig.pose.bones[bone].head
    def lip(self, f=None):
        if f is not None: bpy.context.scene.frame_set(int(f))
        return self.bw("head") @ self.lip_local
    def face_dir(self, f=None):
        if f is not None: bpy.context.scene.frame_set(int(f))
        M = self.bw("head").to_3x3(); eL = self.bh("eye.L"); eR = self.bh("eye.R")
        up = (M @ Vector((0, 1, 0))).normalized()
        d = (eR - eL).cross(up) if False else up.cross(eR - eL)
        d.normalize()
        if d.dot(self.bh("eye.L") - self.bh("head")) < 0: d = -d
        return d

    # ---------------------------------------------------------------- hands
    def hand(self, s, f, palm_point, palm_normal, finger_dir, pose="relaxed", pole=None, skin=0.012, amount=1.0):
        place_hand(self.rig, s, f, palm_point, palm_normal, finger_dir, skin=skin)
        if pole is not None: self.pole(s, f, pole)
        if pose: apply_pose(self.rig, s, pose, f, amount=amount)

    def hang(self, s, f, yaw, fwd=0.05, drop=0.50, out=0.045, pose="relaxed"):
        """hand hanging relaxed by the side, `out` m outside the hip surface (ray-cast on clothes/body)"""
        sx = 1 if s == "L" else -1
        bpy.context.scene.frame_set(int(f)); sh = self.bh("upperarm01." + s)
        L = left_of(yaw); F = fwd_of(yaw)
        p = sh + F * fwd - Vector((0, 0, drop))
        hit = ray_hit([o for o in (self.clothes, self.body) if o], p + L * sx * 0.8, -L * sx)
        surf = hit[0] if hit else p + L * sx * 0.2
        surf_off = (surf - p).dot(L * sx)
        wrist = p + L * sx * (surf_off + out)
        d = (Vector((0, 0, -1)) + F * 0.25 + L * sx * 0.08).normalized()
        place_hand(self.rig, s, f, wrist + d * 0.07, -L * sx, d, skin=0.0)
        self.pole(s, f, sh + L * sx * 0.25 - F * 0.45 - Vector((0, 0, 0.25)))
        if pose: apply_pose(self.rig, s, pose, f)

    def wrist_world_key(self, s, f, Mw):
        """key IK_hand so the wrist bone sits at world matrix Mw (rig at origin: armature space = world)"""
        self.CT.key_world("IK_hand." + s, f, self.rig.matrix_world.inverted() @ Mw)

    # ---------------------------------------------------------------- visibility
    def visible(self, ranges, extra=()):
        set_vis(self.meshes + list(extra), ranges)

VIS_PENDING = []
def set_vis(objs, ranges, end=2000):
    """deferred (hidden objects are not evaluated, so keys go in at the end): ranges = [(f0, f1)] inclusive visible spans"""
    VIS_PENDING.append((list(objs), list(ranges), end))
def flush_vis():
    last = {}
    for objs, ranges, end in VIS_PENDING:          # a later call for an object overrides earlier ones (collection-wide first)
        for o in objs: last[o.name] = (o, ranges, end)
    for o, ranges, end in last.values():
        _set_vis([o], ranges, end)
def _set_vis(objs, ranges, end=2000):
    for o in objs:
        o.animation_data_clear() if False else None
        state = None
        for f in range(0, end + 2):
            on = any(a <= f <= b for a, b in ranges)
            if on != state:
                o.hide_render = not on; o.hide_viewport = not on
                o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
                state = on
        ad = o.animation_data
        if ad and ad.action:
            for fc in iter_fcurves(ad.action):
                if "hide" in fc.data_path:
                    for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

def key_loc_rot(o, f, loc=None, rot=None, interp='CONSTANT'):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None:
        o.rotation_mode = 'XYZ'; o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)
    ad = o.animation_data
    if ad and ad.action:
        for fc in iter_fcurves(ad.action):
            for kp in fc.keyframe_points:
                if abs(kp.co.x - f) < 0.5: kp.interpolation = interp
