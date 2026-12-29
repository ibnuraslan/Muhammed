"""WTF-016 v203: procedural walk with IK-locked feet (feet are planted in world space during stance, so they never slide),
hip bob, free-arm swing, and a trolley suitcase pulled by one hand (hand IK on the handle, wheels on the floor).
Works for the Mixamo cast rigs (MAIN, WOMAN, copies) and for the auto-rigged boy (bone map KID)."""
import bpy, math
from mathutils import Vector as V, Matrix, Quaternion, Euler

MIX = dict(hips='mixamorig:Hips', upleg='mixamorig:{S}UpLeg', leg='mixamorig:{S}Leg', foot='mixamorig:{S}Foot',
           arm='mixamorig:{S}Arm', forearm='mixamorig:{S}ForeArm', sides={'L': 'Left', 'R': 'Right'})
KID = dict(hips='Hips', upleg='UpLeg.{S}', leg='Leg.{S}', foot='Foot.{S}', arm='Arm.{S}', forearm='ForeArm.{S}', sides={'L': 'L', 'R': 'R'})

def bn(m, key, s): return m[key].format(S=m['sides'][s])

def smooth(t): t = min(1.0, max(0.0, t)); return t * t * (3 - 2 * t)

class Walker:
    def __init__(self, rig, root, bmap, coll, tag):
        self.rig, self.root, self.m, self.tag = rig, root, bmap, tag
        bpy.context.view_layer.update()
        rz = root.rotation_euler.z
        self.T = {}
        for s in 'LR':
            tgt = bpy.data.objects.new(f'{tag}_FootT_{s}', None); tgt.empty_display_size = 0.06; coll.objects.link(tgt)
            pole = bpy.data.objects.new(f'{tag}_KneeP_{s}', None); pole.empty_display_size = 0.04; coll.objects.link(pole)
            leg = rig.pose.bones[bn(bmap, 'leg', s)]; foot = rig.pose.bones[bn(bmap, 'foot', s)]
            ik = leg.constraints.new('IK'); ik.name = 'LegIK'; ik.target = tgt; ik.pole_target = pole; ik.chain_count = 2
            ik.pole_angle = math.radians(-90); ik.use_tail = True; ik.influence = 0.0
            cr = foot.constraints.new('COPY_ROTATION'); cr.name = 'FootRot'; cr.target = tgt; cr.influence = 0.0
            # rest data in root space: ankle position, foot world rotation relative to the root's yaw
            Mr = rig.matrix_world @ foot.matrix
            loc_root = root.matrix_world.inverted() @ Mr.translation
            rot_root = (Matrix.Rotation(-rz, 3, 'Z') @ Mr.to_3x3()).normalized()
            self.T[s] = dict(tgt=tgt, pole=pole, ik=ik, cr=cr, loc=loc_root, rot=rot_root)
        hp = rig.pose.bones[bmap['hips']]; hp.rotation_mode = 'QUATERNION'

    def _key_foot(self, s, f, pos, yaw, pitch=0.0):
        d = self.T[s]
        M = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(math.radians(pitch), 3, 'Y') @ d['rot']
        d['tgt'].matrix_world = Matrix.Translation(pos) @ M.to_4x4()
        d['tgt'].keyframe_insert('location', frame=f); d['tgt'].keyframe_insert('rotation_euler', frame=f)

    def _key_pole(self, s, f, root_pos, yaw):
        d = self.T[s]; fw = V((math.cos(yaw), math.sin(yaw), 0)); lt = V((-math.sin(yaw), math.cos(yaw), 0))
        side = 1 if s == 'L' else -1
        d['pole'].location = root_pos + fw * 0.6 + lt * side * 0.12 + V((0, 0, 0.5)); d['pole'].keyframe_insert('location', frame=f)

    def ik_on(self, f, on=True):
        for s in 'LR':
            for c in (self.T[s]['ik'], self.T[s]['cr']):
                c.influence = 1.0 if on else 0.0; c.keyframe_insert('influence', frame=f)

    def stand_feet(self, f, pos, yaw):
        """both feet planted at their rest spots for a root at pos/yaw"""
        Rz = Matrix.Rotation(yaw, 3, 'Z')
        for s in 'LR':
            self._key_foot(s, f, pos + Rz @ V((self.T[s]['loc'].x, self.T[s]['loc'].y, 0)) + V((0, 0, self.T[s]['loc'].z)), yaw)
            self._key_pole(s, f, pos, yaw)

    def walk(self, f0, f1, p0, p1, stride=0.6, lift=0.08, bob=0.022, ease_in=10, ease_out=24, step=2, arm_swing=14.0,
             swing_arms='LR', lean=4.0):
        """root walks in a straight line p0->p1 between f0 and f1 (eased), feet IK-planted (stance 62 %), arms swing."""
        p0, p1 = V(p0), V(p1); dvec = p1 - p0; D = dvec.length; yaw = math.atan2(dvec.y, dvec.x)
        fw = dvec.normalized(); Rz = Matrix.Rotation(yaw, 3, 'Z')
        n = f1 - f0
        def u_of(f):        # eased distance (trapezoid speed profile)
            t = (f - f0) / n; a, b = ease_in / n, ease_out / n
            vmax = 1.0 / (1 - a / 2 - b / 2)
            if t < a: return vmax * t * t / (2 * a) * D
            if t > 1 - b: return (1 - vmax * (1 - t) ** 2 / (2 * b)) * D
            return vmax * (t - a / 2) * D
        cyc = 2 * stride; duty = 0.62
        self.root.rotation_euler = (0, 0, yaw)
        rig = self.rig; hp = rig.pose.bones[self.m['hips']]
        self.ik_on(f0 - 1, True)
        for f in list(range(f0, f1 + 1, step)) + [f1]:
            u = u_of(f); root_pos = p0 + fw * u
            self.root.location = root_pos; self.root.keyframe_insert('location', frame=f); self.root.keyframe_insert('rotation_euler', frame=f)
            for s, ph0 in (('L', 0.0), ('R', 0.5)):
                lat = Rz @ V((self.T[s]['loc'].x, self.T[s]['loc'].y, 0)); z0 = self.T[s]['loc'].z
                ph = (u / cyc + ph0) % 1.0; k = math.floor(u / cyc + ph0)
                plant_u = lambda kk: (kk + duty / 2 - ph0) * cyc
                if ph < duty:
                    fu = plant_u(k); z = 0.0; pitch = 0.0
                else:
                    tau = (ph - duty) / (1 - duty); a_ = plant_u(k); b_ = plant_u(k + 1)
                    fu = a_ + (b_ - a_) * smooth(tau); z = lift * math.sin(math.pi * tau); pitch = 18 * math.sin(math.pi * tau) - 6
                fu = min(max(fu, 0.0), D)          # never step behind the start or past the end
                if u >= D - 1e-4 or u <= 1e-4: z = 0.0; pitch = 0.0
                pos = p0 + fw * fu + lat + V((0, 0, z0 + z))
                self._key_foot(s, f, pos, yaw, pitch)
                self._key_pole(s, f, root_pos, yaw)
            phL = (u / cyc) % 1.0
            moving = 0.0 if (u <= 1e-4 or u >= D - 1e-4) else 1.0
            hp.location = (0, 0, 0)
            bpy.context.view_layer.update()
            Mh = hp.matrix.copy(); Mh.translation = Mh.translation + V((0, 0, -bob * moving * 0.5 * (1 + math.cos(4 * math.pi * phL))))
            hp.matrix = Mh; hp.keyframe_insert('location', frame=f)
            for s in swing_arms:
                sgn = 1 if s == 'L' else -1
                ang = arm_swing * moving * math.sin(2 * math.pi * phL) * (-sgn)
                self._arm(s, f, ang)
        # settle: both feet to their rest spots beside each other, after the last step
        self.stand_feet(f1 + 8, p1, yaw)
        return yaw

    def _arm(self, s, f, ang):
        rig = self.rig; m = self.m
        pb = rig.pose.bones[bn(m, 'arm', s)]; fa = rig.pose.bones[bn(m, 'forearm', s)]
        for b in (pb, fa): b.rotation_mode = 'QUATERNION'
        if m is KID:
            pb.rotation_quaternion = Euler((0, 0, math.radians(ang)), 'XYZ').to_quaternion()
            fa.rotation_quaternion = Euler((0, 0, math.radians(-10 - abs(ang) * 0.4)), 'XYZ').to_quaternion()
        else:
            # Mixamo arms: swing about the armature's lateral axis (Y), slight elbow bend
            pb.rotation_quaternion = (1, 0, 0, 0); fa.rotation_quaternion = (1, 0, 0, 0)
            bpy.context.view_layer.update()
            for b, a in ((pb, ang), (fa, -12 - abs(ang) * 0.3)):
                M = b.matrix.copy(); head = M.translation.copy()
                R = Matrix.Rotation(math.radians(a), 4, V((0, 1, 0)))
                b.matrix = Matrix.Translation(head) @ R @ Matrix.Translation(-head) @ M
                bpy.context.view_layer.update()
        pb.keyframe_insert('rotation_quaternion', frame=f); fa.keyframe_insert('rotation_quaternion', frame=f)

class Trolley:
    """a rolling suitcase towed behind the character's hand: wheels on the floor, tilted toward the hand, hand IK on the handle top"""
    def __init__(self, obj, handle_local, wheel_local, tilt_deg=38.0):
        self.o, self.h, self.w, self.tilt = obj, V(handle_local), V(wheel_local), math.radians(tilt_deg)
    def key(self, f, wheel_pos, yaw):
        R = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(-self.tilt, 3, 'Y')      # leans forward toward the walker (+X local = forward)
        loc = V(wheel_pos) - R @ self.w
        self.o.matrix_world = Matrix.Translation(loc) @ R.to_4x4() @ Matrix.Diagonal((*self.o.scale, 1))
        self.o.keyframe_insert('location', frame=f); self.o.keyframe_insert('rotation_euler', frame=f)
        return loc + R @ self.h
