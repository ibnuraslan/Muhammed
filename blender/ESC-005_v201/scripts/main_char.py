"""ESC-005: MAIN (the Grafter rig) for this film.
append_main()  -> root, rig, body (mustard tee + DA KRAS FILMS chest print, hair fix)
LegIK          -> planted-foot walks (feet locked on the floor while in stance, swing arcs, pelvis bob, arm swing)
Arm IK targets come from char.add_ik / key_ik (C27/C32)."""
import bpy, math, os
from mathutils import Vector, Matrix, Euler, Quaternion
from hlib import *
import char as CH

P = 'mixamorig:'
HERE = os.path.dirname(os.path.abspath(__file__))
BRAND = os.path.join(HERE, '..', '..', 'assets', 'brand')


def append_main(blend, target_coll):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == 'Main']
    c = bpy.data.collections['Main']; target_coll.children.link(c)
    rig = bpy.data.objects['Main_Rig']; body = bpy.data.objects['Main_Body']
    root = bpy.data.objects.new('MAIN_ROOT', None); c.objects.link(root); root.empty_display_size = 0.3
    off = rig.location.copy(); rig.parent = root; rig.location = off
    import hairfix
    try:
        hairfix.apply()
    except Exception as e:
        print('HAIRFIX skipped', e)
    logo_print(bpy.data.objects['Main_Shirt'], rig)
    return root, rig, body


def logo_print(shirt, rig):
    """Front chest print: a UV map projected from the rest pose (chest faces +X), mixed into the shirt colour."""
    me = shirt.data
    uv = me.uv_layers.new(name='LogoUV')
    # chest window in rest-pose world coords (rig at origin, faces +X)
    yc, zc, w = 0.0, 1.30, 0.24          # centre y, centre z, print width (m)
    img = bpy.data.images.load(os.path.join(BRAND, 'DaKrasFilms_logo_dark.png'), check_existing=True)
    h = w * img.size[1] / img.size[0]
    mw = shirt.matrix_world
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = mw @ me.vertices[me.loops[li].vertex_index].co
            front = v.x > 0.02
            u = (v.y - yc) / w + 0.5
            t = (v.z - zc) / h + 0.5
            uv.data[li].uv = (u, t) if front else (-5.0, -5.0)
    m = shirt.material_slots[0].material
    N = m.node_tree.nodes; L = m.node_tree.links
    out = next(n for n in N if n.type == 'OUTPUT_MATERIAL')
    bsdf = out.inputs['Surface'].links[0].from_node
    # find what feeds Base Color, then mix the print over it
    pb = bsdf if bsdf.type == 'BSDF_PRINCIPLED' else next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    base_link = pb.inputs['Base Color'].links[0] if pb.inputs['Base Color'].links else None
    uvn = N.new('ShaderNodeUVMap'); uvn.uv_map = 'LogoUV'
    ti = N.new('ShaderNodeTexImage'); ti.image = img; ti.extension = 'CLIP'; ti.interpolation = 'Cubic'
    L.new(uvn.outputs['UV'], ti.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.name = 'LogoMix'
    if base_link:
        L.new(base_link.from_socket, mx.inputs[6])
    else:
        mx.inputs[6].default_value = pb.inputs['Base Color'].default_value
    mx.inputs[7].default_value = (*srgb('#1B1B22'), 1)
    L.new(ti.outputs['Alpha'], mx.inputs['Factor'])
    L.new(mx.outputs[2], pb.inputs['Base Color'])


def recolour_tee(hexc='#C9961E'):
    m = bpy.data.materials['Main_Shirt']
    for n in m.node_tree.nodes:
        if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
            n.inputs['Use Original'].default_value = 0.0
            n.inputs['Shirt Colour'].default_value = (*srgb(hexc), 1)


# ------------------------------------------------------------------ legs
class LegIK:
    """Feet are world-space empties. The root carries the travel (x, y, yaw); the pelvis bob is the hips bone.
    plant(): feet fixed; walk(): planted steps along a straight segment."""
    def __init__(self, rig, root, coll_):
        self.rig, self.root = rig, root
        self.T = {}
        bpy.context.view_layer.update()
        for s, S in (('L', 'Left'), ('R', 'Right')):
            tgt = bpy.data.objects.new('FootIK_' + s, None); tgt.empty_display_size = 0.06; coll_.objects.link(tgt)
            pole = bpy.data.objects.new('KneePole_' + s, None); pole.empty_display_size = 0.04; coll_.objects.link(pole)
            lb = rig.pose.bones[P + S + 'Leg']
            ik = lb.constraints.new('IK'); ik.target = tgt; ik.pole_target = pole; ik.chain_count = 2
            ik.pole_angle = math.radians(135 if s == 'L' else 0); ik.use_tail = True
            fb = rig.pose.bones[P + S + 'Foot']
            cr = fb.constraints.new('COPY_ROTATION'); cr.target = tgt
            # rest foot matrix (world, rig at rest, root at origin) -> target basis
            rest = rig.matrix_world @ fb.bone.matrix_local
            self.T[s] = dict(tgt=tgt, pole=pole, ik=ik, rest_rot=rest.to_quaternion(),
                              rest_ankle=(rig.matrix_world @ fb.bone.head_local).copy(), side=1 if s == 'L' else -1)
        self.hips = rig.pose.bones[P + 'Hips']
        self.keys_root = []
        self.z = 0.0
        self.contacts = []

    def foot_world(self, s, x, y, yaw, lift=0.0, pitch=0.0, fwd=0.0):
        """ankle target for foot s when the body stands at (x, y, yaw); fwd = foot offset along the facing."""
        d = self.T[s]; R = Matrix.Rotation(math.radians(yaw), 3, 'Z')
        a = d['rest_ankle'].copy(); a.x += fwd
        p = Vector((x, y, self.z)) + R @ Vector((a.x, a.y, a.z + lift))
        q = (Quaternion((0, 0, 1), math.radians(yaw)) @ Quaternion(R @ Vector((0, 1, 0)), 0) ) if False else Quaternion((0, 0, 1), math.radians(yaw))
        qp = Quaternion(R @ Vector((0, 1, 0)), math.radians(pitch))
        return p, (qp @ q @ d['rest_rot'])

    def key_foot(self, s, f, p, q):
        t = self.T[s]['tgt']; t.rotation_mode = 'QUATERNION'
        t.location = p; t.rotation_quaternion = q
        t.keyframe_insert('location', frame=f); t.keyframe_insert('rotation_quaternion', frame=f)

    def key_pole(self, s, f, x, y, yaw):
        R = Matrix.Rotation(math.radians(yaw), 3, 'Z'); sd = self.T[s]['side']
        po = self.T[s]['pole']; po.location = Vector((x, y, self.z)) + R @ Vector((1.2, sd * 0.12, 0.55))
        po.keyframe_insert('location', frame=f)

    def key_root(self, f, x, y, yaw, interp='LINEAR'):
        ly = getattr(self, 'last_yaw', None)
        if ly is not None:
            while yaw - ly > 180: yaw -= 360
            while yaw - ly < -180: yaw += 360
        self.last_yaw = yaw
        self.root.location = (x, y, self.z); self.root.rotation_euler = (0, 0, math.radians(yaw))
        self.root.keyframe_insert('location', frame=f); self.root.keyframe_insert('rotation_euler', frame=f)
        self.keys_root.append((f, interp))

    def key_bob(self, f, down):
        self.hips.location = (0, -down, 0); self.hips.keyframe_insert('location', frame=f)

    def stand(self, f, x, y, yaw, down=0.0, stagger=0.0):
        """both feet planted under the body at f (stagger: left foot forward by m)."""
        self.key_root(f, x, y, yaw)
        for s in 'LR':
            p, q = self.foot_world(s, x, y, yaw, fwd=(stagger if s == 'L' else 0.0))
            self.key_foot(s, f, p, q); self.key_pole(s, f, x, y, yaw)
        self.key_bob(f, down)

    def walk(self, f0, p0, p1, yaw, stride=0.56, cadence=1.8, arms=None):
        """walk in a straight line from p0 to p1 (x, y) facing yaw, starting at f0. Returns the end frame.
        cadence = steps per second. Feet are locked in stance. arms(f, phase) is called for arm swing keys."""
        p0 = Vector((p0[0], p0[1], 0)); p1 = Vector((p1[0], p1[1], 0))
        dist = (p1 - p0).length
        n = max(2, round(dist / stride)); step = dist / n
        T = 60.0 / cadence                      # frames per step
        f1 = f0 + round(n * T)
        dirv = (p1 - p0).normalized() if dist > 1e-6 else Vector((1, 0, 0))
        def root_at(f):
            t = min(1, max(0, (f - f0) / (f1 - f0)))
            # ease the first and last half-step
            return p0 + dirv * dist * t
        # root: linear between keys every half step (constant speed)
        for i in range(0, 2 * n + 1):
            f = f0 + round(i * T / 2); r = root_at(f); self.key_root(f, r.x, r.y, yaw)
        # feet: foot k (alternating, left first) lands at step k*T; start feet planted side by side at p0
        R = Matrix.Rotation(math.radians(yaw), 3, 'Z')
        plants = {'L': [(f0, 0.0)], 'R': [(f0, 0.0)]}
        for k in range(1, n + 1):
            s = 'L' if k % 2 == 1 else 'R'
            plants[s].append((f0 + round(k * T), k * step))
        # last foot joins the other
        last = 'L' if n % 2 == 1 else 'R'; other = 'R' if last == 'L' else 'L'
        if plants[other][-1][1] < dist - 1e-4:
            plants[other].append((f1 + round(T * 0.6), dist))
        f_end = max(pl[-1][0] for pl in plants.values())
        for s in 'LR':
            pl = plants[s]
            for j, (fl, dpos) in enumerate(pl):
                base = p0 + dirv * dpos
                p, q = self.foot_world(s, base.x, base.y, yaw)
                self.key_foot(s, fl, p, q)
                if j > 0: self.contacts.append(fl)
                if j + 1 < len(pl):
                    fn, dn = pl[j + 1]
                    lift_f = fl + max(2, round((fn - fl) * 0.08))       # stays planted (toe-off) until here
                    self.key_foot(s, lift_f, p, q)
                    # swing: mid with lift and slight toe-up
                    for frac, lift, pitch in ((0.35, 0.09, -8), (0.7, 0.06, 6)):
                        fm = lift_f + round((fn - lift_f) * frac)
                        bm = p0 + dirv * (dpos + (dn - dpos) * (frac * 0.95))
                        pm, qm = self.foot_world(s, bm.x, bm.y, yaw, lift=lift, pitch=pitch)
                        self.key_foot(s, fm, pm, qm)
            for fl, dpos in pl:
                b = p0 + dirv * dpos; self.key_pole(s, fl, b.x, b.y, yaw)
        # pelvis bob: low at each contact, high mid-step
        for k in range(0, n + 1):
            fc = f0 + round(k * T)
            self.key_bob(fc, 0.028 if 0 < k < n else 0.0)
            if k < n: self.key_bob(fc + round(T / 2), 0.0)
        self.key_bob(f_end, 0.0)
        r = p1; self.key_root(f_end, r.x, r.y, yaw)
        if arms:
            for fa in range(f0, f_end + 1, 4):
                ph = math.pi * (fa - f0) / T
                amp = min(1.0, (fa - f0) / T, (f_end - fa) / T)
                arms(fa, math.sin(ph) * max(0, amp))
        return f_end

    def finish(self):
        """constant interpolation on root jumps between separate walks/stances"""
        pass


def turn(LG, f0, x, y, yaw0, yaw1, dur=24):
    """turn on the spot with two small steps (left foot, then right): never a slide-turn."""
    h = dur // 2
    while yaw1 - yaw0 > 180: yaw1 -= 360
    while yaw1 - yaw0 < -180: yaw1 += 360
    LG.key_root(f0, x, y, yaw0); LG.key_root(f0 + dur, x, y, yaw1)
    for i, s in enumerate('LR'):
        fa = f0 + i * h; fb = fa + h
        p0, q0 = LG.foot_world(s, x, y, yaw0); p1, q1 = LG.foot_world(s, x, y, yaw1)
        pm, qm = LG.foot_world(s, x, y, (yaw0 + yaw1) / 2, lift=0.05)
        if i == 1:
            LG.key_foot(s, f0, p0, q0)
        LG.key_foot(s, fa, p0, q0); LG.key_foot(s, fa + h // 2, pm, qm); LG.key_foot(s, fb, p1, q1)
        if i == 0:
            LG.key_foot(s, f0 + dur, p1, q1)
        LG.key_pole(s, fa, x, y, yaw0); LG.key_pole(s, fb, x, y, yaw1)
    LG.key_bob(f0, 0.0); LG.key_bob(f0 + h, 0.015); LG.key_bob(f0 + dur, 0.0)
    return f0 + dur


def fix_interp(objs, jump=0.9):
    """root/feet/poles: LINEAR for travel, CONSTANT before any key that jumps more than `jump` m (a hidden teleport)."""
    for o in objs:
        ad = o.animation_data
        if not ad or not ad.action: continue
        fcs = {}
        for fc in iter_fcurves(ad.action):
            fcs.setdefault(fc.data_path, {})[fc.array_index] = fc
        if 'location' not in fcs: continue
        loc = fcs['location']
        frames = sorted({round(k.co.x) for fc in loc.values() for k in fc.keyframe_points})
        def at(f): return Vector([loc[i].evaluate(f) if i in loc else 0 for i in range(3)])
        jumps = set()
        pos = {f: Vector([next((k.co.y for k in loc[i].keyframe_points if round(k.co.x) == f), loc[i].evaluate(f)) for i in range(3)]) for f in frames}
        for a, b in zip(frames[:-1], frames[1:]):
            if (pos[b] - pos[a]).length > jump: jumps.add(a)
        for path, chans in fcs.items():
            for fc in chans.values():
                for k in fc.keyframe_points:
                    f = round(k.co.x)
                    if f in jumps: k.interpolation = 'CONSTANT'
                    elif o.name.startswith(('MAIN_ROOT', 'W_ROOT')) or 'Pole' in o.name:
                        k.interpolation = 'LINEAR'


def _interp_at(obj, f, interp):
    ad = obj.animation_data
    for fc in iter_fcurves(ad.action):
        for k in fc.keyframe_points:
            if round(k.co.x) == f: k.interpolation = interp

def treadmill(LG, f0, f1, x, y, yaw, stride=0.56, cadence=1.8):
    """walk in place (the ground moves under him: the globe turns). Root fixed; each stance foot slides back at the
    ground speed (exactly what a treadmill/globe surface does), swing feet arc forward. Returns ground speed m/s."""
    T = 60.0 / cadence; R = Matrix.Rotation(math.radians(yaw), 3, 'Z')
    LG.key_root(f0, x, y, yaw); LG.key_root(f1, x, y, yaw)
    stance = T * 1.15            # frames a foot is on the ground per cycle (cycle = 2T)
    v = stride / stance          # m per frame of the ground under the foot
    k = 0; f = f0
    while f < f1:
        for i, s in enumerate('LR'):
            fl = round(f0 + (k * 2 + i) * T)
            if fl >= f1: continue
            fo = round(fl + stance)
            pf, qf = LG.foot_world(s, x, y, yaw, fwd=stride / 2)
            pb, qb = LG.foot_world(s, x, y, yaw, fwd=-stride / 2)
            LG.key_foot(s, fl, pf, qf); _interp_at(LG.T[s]['tgt'], fl, 'LINEAR'); LG.contacts.append(fl)
            LG.key_foot(s, fo, pb, qb)
            fm = round(fo + (2 * T - stance) * 0.45)
            pm, qm = LG.foot_world(s, x, y, yaw, lift=0.08, fwd=0.0, pitch=-6)
            LG.key_foot(s, fm, pm, qm)
            LG.key_pole(s, fl, x, y, yaw)
            LG.key_bob(fl, 0.028); LG.key_bob(round(fl + T / 2), 0.0)
        k += 1; f = f0 + k * 2 * T
    return v * 60.0
