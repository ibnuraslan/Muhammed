"""Gorilla control: body (root) + IK hands/feet in world space, procedural knuckle-walk / gallop with planted contacts."""
import math, bpy
from mathutils import Vector as V, Matrix as M
R_ = math.radians
HOME = {"hand.L": V((0.30, -0.37, 0.1811)), "hand.R": V((-0.30, -0.37, 0.1811)), "foot.L": V((0.25, 0.05, 0.1008)), "foot.R": V((-0.25, 0.05, 0.1008))}   # calibrated with contact_scan: knuckles and soles land 0-3 mm above the terrain
def smooth(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
class Ape:
    def __init__(self, rig, ground=lambda x, y: 0.0):
        self.r = rig; self.s = rig.scale.x; self.B = rig.data.bones; self.P = rig.pose.bones; self.gz = ground
        for pb in self.P: pb.rotation_mode = 'QUATERNION'
    def _kw(self, n, f, Marm, rot=True):
        pb = self.P[n]; basis = self.B[n].matrix_local.inverted() @ Marm
        loc, q, _ = basis.decompose()
        if pb.rotation_quaternion.dot(q) < 0: q = -q
        pb.location = loc; pb.keyframe_insert("location", frame=f, group=n)
        if rot: pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
    def body(self, f, pos, yaw=0.0, pitch=0.0, roll=0.0, poles=None):
        """pos = world point under the root (ground level); yaw deg (0 = facing -Y)."""
        p = V(pos) / self.s; rh = self.B["root"].head_local
        Mw = M.Translation(p) @ M.Rotation(R_(yaw), 4, 'Z') @ M.Rotation(R_(pitch), 4, 'X') @ M.Rotation(R_(roll), 4, 'Y') @ M.Translation(-rh) @ self.B["root"].matrix_local
        self._kw("root", f, Mw)
        for s, k in (("L", 1), ("R", -1)):
            pe = (poles or {}).get("elbow", V((0.75, 0.35, 0.7))); pe = V((k * pe.x, pe.y, pe.z))
            pk = (poles or {}).get("knee", V((0.55, -0.7, 0.5))); pk = V((k * pk.x, pk.y, pk.z))
            for pole, loc in (("Pole_elbow." + s, pe), ("Pole_knee." + s, pk)):
                w = M.Translation(p) @ M.Rotation(R_(yaw), 4, 'Z') @ M.Translation(loc - self.B[pole].head_local) @ self.B[pole].matrix_local
                self._kw(pole, f, w, rot=False)
    def limb(self, n, f, wpos, yaw=0.0, pitch=0.0, dirw=None):
        """place IK target of limb n ('hand.L' ...) with its contact (rest head) at world wpos;
        dirw: explicit world direction for the hand/foot bone (minimal rotation from rest)"""
        ik = "IK_" + n; h = self.B[ik].head_local
        if dirw is not None:
            rest_d = (self.B[ik].tail_local - h).normalized()
            Rm = rest_d.rotation_difference(V(dirw).normalized()).to_matrix().to_4x4()
        else:
            Rm = M.Rotation(R_(yaw), 4, 'Z') @ M.Rotation(R_(pitch), 4, 'X')
        Mw = M.Translation(V(wpos) / self.s) @ Rm @ M.Translation(-h) @ self.B[ik].matrix_local
        self._kw(ik, f, Mw)
    def home(self, n, pos, yaw):
        o = M.Rotation(R_(yaw), 3, 'Z') @ (HOME[n] * self.s); return V((pos[0] + o.x, pos[1] + o.y, self.gz(pos[0] + o.x, pos[1] + o.y) + HOME[n].z * self.s + (0.0006 if n.startswith("foot") else 0.0)))   # soles read -0.2..-1.3 mm: +0.6 mm
    def stand(self, f, pos, yaw):
        self.body(f, pos, yaw)
        for n in HOME: self.limb(n, f, self.home(n, pos, yaw), yaw)
    def locomote(self, path, yaw_fn, f0, f1, stride=0.9, gait="walk", lift=0.12, step=1, bob=0.03, pitch=0.0, duty=None, phases=None):
        """path(f)->Vector ground point; yaw_fn(f)->deg. Contacts planted during stance (no sliding).
        duty/phases override the gait table (slow-motion gallop: longer stance, hands out of phase so one knuckle is always down)."""
        frames = list(range(f0, f1 + 1)); dist = [0.0]
        for a, b in zip(frames, frames[1:]): dist.append(dist[-1] + (path(b) - path(a)).to_2d().length)
        if gait == "walk": ph = {"foot.L": 0.0, "hand.L": 0.25, "foot.R": 0.5, "hand.R": 0.75}; duty_ = 0.62
        else: ph = {"foot.L": 0.0, "foot.R": 0.12, "hand.L": 0.5, "hand.R": 0.62}; duty_ = 0.38
        if phases: ph = dict(phases)
        duty = duty if duty is not None else duty_
        s = self.s; stride = stride * s / 1.0 if gait == "walk" else stride
        for n, p0 in ph.items():
            cyc = [d / stride + p0 for d in dist]; plant = {}
            for i, c in enumerate(cyc):
                pid = int(math.floor(c))
                if (c % 1.0) < duty and (pid not in plant or abs((c % 1.0) - duty / 2) < plant[pid][1]):
                    plant[pid] = (self.home(n, path(frames[i]), yaw_fn(frames[i])) + M.Rotation(R_(yaw_fn(frames[i])), 3, 'Z') @ V((0, -stride * 0.0, 0)), abs((c % 1.0) - duty / 2), yaw_fn(frames[i]))
            first = (self.home(n, path(f0), yaw_fn(f0)), 0, yaw_fn(f0)); last = (self.home(n, path(f1), yaw_fn(f1)), 0, yaw_fn(f1))
            for i, f in enumerate(frames):
                if (i % step) and i != len(frames) - 1: continue
                pid = int(math.floor(cyc[i])); fr = cyc[i] % 1.0
                if fr < duty:
                    P_, _, yw = plant.get(pid, first if i < len(frames) / 2 else last); P_ = P_.copy()
                else:
                    a = plant.get(pid, first); b = plant.get(pid + 1, last); u = (fr - duty) / (1 - duty)
                    P_ = a[0].lerp(b[0], smooth(u)); P_.z += lift * s * math.sin(math.pi * u); yw = a[2] + (b[2] - a[2]) * smooth(u)
                self.limb(n, f, P_, yw, pitch=(-30 * math.sin(math.pi * u) if fr >= duty else 0.0))
        for i, f in enumerate(frames):
            if (i % step) and i != len(frames) - 1: continue
            p = path(f).copy(); c = (dist[i] / stride) % 1.0
            p.z += self.gz(p.x, p.y) + bob * s * (0.5 + 0.5 * math.cos(4 * math.pi * c if gait == "walk" else 2 * math.pi * c))
            self.body(f, p, yaw_fn(f), pitch=pitch + (4 * math.sin(2 * math.pi * c) if gait != "walk" else 0), roll=3 * math.sin(2 * math.pi * c) if gait == "walk" else 0)
