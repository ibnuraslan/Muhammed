"""Hen controller (rig from rig_hen.py)."""
import bpy, math
from mathutils import Vector, Matrix, Euler
import hh_anim as A

R_ = math.radians

class Hen:
    def __init__(self, rig):
        self.rig = rig
        rig.location = (0, 0, 0)
        self.PB = rig.pose.bones; self.BN = rig.data.bones
        self.foot = {s: self.BN["IK_foot." + s].head_local.copy() for s in "LR"}

    def rest(self, n):
        return self.BN[n].matrix_local.copy()

    def key_world(self, n, f, M):
        pb = self.PB[n]; pb.matrix = M; A.ev()
        pb.keyframe_insert("location", frame=f, group=n); pb.keyframe_insert("rotation_quaternion", frame=f, group=n)

    def key_root(self, f, pos, yaw, z=0.0, pitch=0.0, bob=0.0, roll=0.0):
        """pos (x,y), yaw deg (0 = facing -Y), z ground height, pitch deg (+ = nose down)."""
        M = Matrix.Translation(Vector((pos[0], pos[1], z + bob))) @ Matrix.Rotation(R_(yaw), 4, "Z") @ \
            Matrix.Rotation(R_(-pitch), 4, "X") @ Matrix.Rotation(R_(roll), 4, "Y") @ self.rest("root")
        self.key_world("root", f, M)

    def key_pose(self, f, neck=0.0, head=0.0, tail=0.0, wing=0.0, turn=0.0):
        """neck/head: + bends down (deg). wing: + spreads. turn: head yaw."""
        def q(x=0, y=0, z=0):
            return Euler((R_(x), R_(y), R_(z)), "XYZ").to_quaternion()
        for n, v in (("neck", q(neck, 0, turn * 0.5)), ("head", q(head, 0, turn * 0.5)), ("tail", q(tail))):
            self.PB[n].rotation_quaternion = v; self.PB[n].keyframe_insert("rotation_quaternion", frame=f, group=n)
        for s, sg in (("L", 1), ("R", -1)):
            pb = self.PB["wing." + s]; pb.rotation_quaternion = q(0, 0, -sg * wing)
            pb.keyframe_insert("rotation_quaternion", frame=f, group="wing." + s)

    def key_feet(self, f, pos, yaw, z=0.0, lift=(0.0, 0.0), spread=1.0):
        for s, l in (("L", lift[0]), ("R", lift[1])):
            a = self.foot[s]
            o = Matrix.Rotation(R_(yaw), 3, "Z") @ Vector((a.x * spread, a.y, 0))
            M = Matrix.Translation(Vector((pos[0] + o.x, pos[1] + o.y, z + a.z + l))) @ Matrix.Rotation(R_(yaw), 4, "Z") @ \
                Matrix.Translation(-a) @ self.rest("IK_foot." + s)
            self.key_world("IK_foot." + s, f, M)

    def stand(self, f, pos, yaw, z=0.0, **pose):
        self.key_root(f, pos, yaw, z)
        self.key_feet(f, pos, yaw, z)
        self.key_pose(f, **pose)

    def peck(self, f, pos, yaw, z=0.0):
        """A peck: 10 frames down, 8 up."""
        self.stand(f, pos, yaw, z, neck=0, head=0)
        self.key_root(f + 6, pos, yaw, z, pitch=25); self.key_pose(f + 6, neck=55, head=30)
        self.key_root(f + 10, pos, yaw, z, pitch=30); self.key_pose(f + 10, neck=60, head=35)
        self.key_root(f + 18, pos, yaw, z, pitch=0); self.key_pose(f + 18, neck=0, head=-5)

    def walk(self, path, yaw_fn, f0, f1, z_fn=None, stride=0.11, step=2, hop=0.0):
        """Small quick steps; head bobs (stays still then thrusts)."""
        zf = z_fn or (lambda x, y: 0.0)
        frames = list(range(f0, f1 + 1)); dist = [0.0]
        for a_, b_ in zip(frames, frames[1:]):
            dist.append(dist[-1] + (path(b_) - path(a_)).length)
        for i, f in enumerate(frames):
            if (i % step) and i != len(frames) - 1:
                continue
            p = path(f); yw = yaw_fn(f); c = (dist[i] / stride) % 1.0
            z = zf(p.x, p.y)
            liftL = 0.03 * max(0.0, math.sin(2 * math.pi * c)); liftR = 0.03 * max(0.0, -math.sin(2 * math.pi * c))
            fw = Matrix.Rotation(R_(yw), 3, "Z") @ Vector((0, -1, 0))
            oL = 0.5 * stride * math.cos(2 * math.pi * c); oR = -oL
            for s, off, l in (("L", oL, liftL), ("R", oR, liftR)):
                a = self.foot[s]
                o = Matrix.Rotation(R_(yw), 3, "Z") @ Vector((a.x, a.y, 0))
                P = Vector((p.x + o.x, p.y + o.y, z + a.z + l)) + fw * off
                M = Matrix.Translation(P) @ Matrix.Rotation(R_(yw), 4, "Z") @ Matrix.Translation(-a) @ self.rest("IK_foot." + s)
                self.key_world("IK_foot." + s, f, M)
            self.key_root(f, (p.x, p.y), yw, z, bob=0.008 * abs(math.sin(2 * math.pi * c)) + hop, pitch=4)
            self.key_pose(f, neck=-8 + 10 * math.sin(4 * math.pi * c), head=0)
