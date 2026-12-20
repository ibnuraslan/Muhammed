"""LicensedIdentity v101 - shot helpers on top of the studio MPFB pipeline (anim_lib.Human, hand_poses, Batch-3 lib_anim).
exec'd by the build scripts:  exec(open(".../li.py").read())   (needs HERE = scripts dir)"""
import bpy, os, sys, math, random
from mathutils import Vector, Matrix, Quaternion, Euler
PIPE = os.path.join(HERE, "..", "..", "pipeline")
sys.path.insert(0, os.path.join(HERE, "b3lib"))
exec(open(os.path.join(PIPE, "anim_lib.py")).read())
exec(open(os.path.join(PIPE, "hand_poses.py")).read())
exec(open(os.path.join(HERE, "b3lib", "lib_anim.py")).read())
# card pinch: thumb pad 2 cm from the index tip (finger radius x2 + card), so the card fits between them without clipping
POSES["card_pinch"] = dict(curl={2: (40, 45, 25), 3: (32, 45, 25), 4: (40, 60, 35), 5: (48, 68, 40)}, spread=0.0, thumb=("index_tip", 0.020))
D = bpy.data
FPS = 60
LINE_S = [0.00, 5.47, 11.86, 14.84, 17.18, 21.08, 23.30, 27.59, 30.16, 32.67, 36.01, 38.12, 41.82, 45.98, 48.58,
          50.99, 51.81, 52.98, 54.32, 59.02, 61.34, 63.15, 65.26, 67.34, 69.05, 71.23, 72.83, 75.09, 77.80, 79.71,
          82.46, 83.43, 84.78, 85.89, 87.22, 89.13, 94.03, 95.92, 99.38]
L = [None] + [1 + round(t * FPS) for t in LINE_S]
END = 6113


def Fs(t): return 1 + round(t * FPS)


def fwd_of(yaw): return Matrix.Rotation(R_(yaw), 3, 'Z') @ Vector((0, -1, 0))
def left_of(yaw): return Matrix.Rotation(R_(yaw), 3, 'Z') @ Vector((1, 0, 0))
def yaw_to(a, b):
    d = Vector((b[0] - a[0], b[1] - a[1]))
    return math.degrees(math.atan2(d.x, -d.y))


def ground_z(x, y):
    """walkable surface height: street sidewalks 0.08, booth platform 0.12, else 0."""
    if 170 < x < 255 and (y > 0.0 or y < -7.5): return 0.08
    if x * x + y * y < 2.3 ** 2: return 0.12
    return 0.0


class Actor:
    def __init__(self, name):
        self.name = name
        self.obj = D.objects[name]
        self.R = Rig(self.obj)
        self.H = Human(self.R)
        self.body = D.objects[name + ".body"]
        self.objs = [self.obj] + list(self.obj.children)
        B = self.R.BN
        self.sh = {s: B["upperarm01." + s].head_local - Vector((self.H.root_head.x, self.H.root_head.y, 0)) for s in "LR"}
        self.arm_len = (B["upperarm01." + s].head_local - B["wrist." + s].head_local).length if (s := "L") else 0
        self.head_h = B["head"].head_local.z
        self.pos = Vector((0, 0, 0)); self.yaw = 0.0
        self.flex = 0.0

    # character space -> world for a given stance
    def cw(self, p, pos=None, yaw=None):
        pos = self.pos if pos is None else Vector(pos); yaw = self.yaw if yaw is None else yaw
        return Vector((pos.x, pos.y, 0)) + Matrix.Rotation(R_(yaw), 3, 'Z') @ Vector(p)

    def stand(self, f, pos, yaw, crouch=0.0, flex=0.0, side=0.0, spread=1.0, feet=True, stagger=0.0):
        pos = Vector((pos[0], pos[1], 0)); self.pos = pos; self.yaw = yaw
        self.H.key_root(f, Vector((pos.x, pos.y, ground_z(pos.x, pos.y) + self.H.root_head.z - crouch)), yaw=yaw, flex=flex, side=side)
        if feet:
            for s in "LR":
                xy = self.H.foot_xy(s, pos, yaw)
                o = left_of(yaw) * (0.025 * spread * (1 if s == "L" else -1)) + fwd_of(yaw) * (stagger * (1 if s == "L" else -1))
                self.H.key_foot(s, f, Vector((xy.x + o.x, xy.y + o.y)), yaw + (5 if s == "L" else -5))

    def sit(self, f, pos, yaw, seat_h, feet_fwd=0.42, flex=0.0, spread=0.13, side=0.0):
        pos = Vector((pos[0], pos[1], 0)); self.pos = pos; self.yaw = yaw
        self.H.key_root(f, Vector((pos.x, pos.y, seat_h + 0.09)), yaw=yaw, flex=flex, side=side)
        for s in "LR":
            sx = 1 if s == "L" else -1
            xy = pos + fwd_of(yaw) * feet_fwd + left_of(yaw) * (sx * spread)
            self.H.key_foot(s, f, Vector((xy.x, xy.y)), yaw + 4 * sx)

    def knee_hands(self, f, seat_h, feet_fwd=0.42, pose="relaxed"):
        for s in "LR":
            sx = 1 if s == "L" else -1
            self.hand(f, s, (sx * 0.15, -feet_fwd + 0.12, seat_h + 0.17), (0, -1, -0.35), (0, 0, -1), pose=pose,
                      pole_char=(sx * 0.55, 0.3, seat_h + 0.3))

    def spine(self, f, flex=0.0, twist=0.0, side=0.0, head=(0.0, 0.0)):
        self.H.key_spine(f, flex=flex, twist=twist, side=side, head=head)

    def hand(self, f, s, p_char, d_char=(0, 0, -1), n_char=None, pole_char=None, pose=None, amount=1.0):
        """wrist at character-space point; d = finger direction, n = palm normal (character space: x left(+X of L), y back, z up;
        the character faces -Y)."""
        sx = 1 if s == "L" else -1
        if n_char is None:
            n_char = (-sx, 0, 0)
        M = Matrix.Rotation(R_(self.yaw), 3, 'Z')
        W = self.cw(p_char)
        pole = self.cw(pole_char) if pole_char else self.cw((Vector(p_char).x + 0.35 * sx, 0.55, Vector(p_char).z + 0.15))
        self.H.key_hand(s, f, W, M @ Vector(d_char), M @ Vector(n_char), pole=pole)
        if pose:
            apply_pose(self.obj, s, pose, f, amount=amount)

    def arms_idle(self, f, out=0.10, fwd=0.03, pose="relaxed", sides="LR", drop=0.0):
        for s in sides:
            sx = 1 if s == "L" else -1
            sh = self.sh[s]
            p = Vector((sh.x + sx * out, sh.y - fwd, sh.z - 0.56 + drop + ground_z(self.pos.x, self.pos.y)))
            self.hand(f, s, p, (0.0, -0.08, -1), (-sx, 0.15, 0), pose=pose)

    def walk(self, pts, f0, f1, stride=0.74, step=2, arms=True, backward=False, lean=6.0, yaw_fn=None, **kw):
        P = [Vector((p[0], p[1], 0)) for p in pts]
        segl = [(P[i + 1] - P[i]).length for i in range(len(P) - 1)]; tot = sum(segl)
        def path(f):
            u = smooth((f - f0) / max(1, f1 - f0)) if kw.pop("ease", None) else (f - f0) / max(1, f1 - f0)
            u = min(1.0, max(0.0, u)); d = u * tot
            for i, sl in enumerate(segl):
                if d <= sl or i == len(segl) - 1:
                    return P[i].lerp(P[i + 1], min(1.0, d / sl) if sl else 0)
                d -= sl
        # ease in/out so the walk starts and ends from rest
        def path_e(f):
            u = (f - f0) / max(1, f1 - f0); u = min(1.0, max(0.0, u))
            ue = u + 0.0
            ramp = min(0.25, 30.0 / max(1, f1 - f0))
            if u < ramp: ue = u * u / (2 * ramp)
            elif u > 1 - ramp: ue = (1 - ramp) - (1 - u) ** 2 / (2 * ramp)   # continuous with the cruise segment (was +ramp: every walk jumped forward)
            else: ue = u - ramp / 2
            ue = ue / (1 - ramp)
            d = min(1.0, max(0.0, ue)) * tot
            for i, sl in enumerate(segl):
                if d <= sl or i == len(segl) - 1:
                    return P[i].lerp(P[i + 1], min(1.0, d / sl) if sl else 0)
                d -= sl
        def yawf(f):
            a, b = path_e(max(f0, f - 3)), path_e(min(f1, f + 3))
            dv = b - a
            if dv.length < 1e-4: dv = P[-1] - P[0]
            y = math.degrees(math.atan2(dv.x, -dv.y))
            return y + (180 if backward else 0)
        yf = yaw_fn or yawf
        self.H.walk(path_e, yf, f0, f1, stride=stride, step=step, lean=(-3 if backward else lean))
        if arms:
            dist = 0.0; prev = path_e(f0)
            for f in range(f0, f1 + 1, 4):
                p = path_e(f); dist += (p - prev).length; prev = p
                ph = math.sin(2 * math.pi * dist / stride)
                self.pos = p; self.yaw = yf(f)
                for s in "LR":
                    sx = 1 if s == "L" else -1
                    sw = 0.13 * ph * (1 if s == "R" else -1) * (-1 if backward else 1)
                    sh = self.sh[s]
                    self.hand(f, s, (sh.x + sx * 0.07, sh.y - sw - 0.02, sh.z - 0.55 + abs(sw) * 0.25 + ground_z(p.x, p.y)), (0, -sw * 0.6, -1), (-sx, 0.1, 0))
        self.pos = path_e(f1); self.yaw = yf(f1)
        return f1

    def at_frame(self, f):
        """set self.pos / self.yaw from the evaluated root at frame f (hand keys during a walk must use these)."""
        sc.frame_set(f)
        pb = self.obj.pose.bones["root"]
        M = self.obj.matrix_world @ pb.matrix; Mr = self.obj.matrix_world @ pb.bone.matrix_local
        R = (M.to_3x3() @ Mr.to_3x3().inverted())
        fw = R @ Vector((0, -1, 0))
        self.pos = Vector((M.translation.x, M.translation.y, 0)); self.yaw = math.degrees(math.atan2(fw.x, -fw.y))

    def arms_side(self, f, sides="LR", out=0.12, fwd=0.05, drop=0.0, pose="relaxed"):
        """arms hanging naturally at the sides, elbows pointing out and slightly back (never behind the body)."""
        for s in sides:
            sx = 1 if s == "L" else -1
            sh = self.sh[s]
            p = Vector((sh.x + sx * out, sh.y - fwd, sh.z - 0.55 + drop + ground_z(self.pos.x, self.pos.y)))
            self.hand(f, s, p, (0.0, -0.1, -1), (-sx, 0.1, 0), pose=pose, pole_char=(p.x + sx * 0.4, 0.18, p.z + 0.35))

    def turn(self, f0, f1, pos, y0, y1, arms=True):
        """turn on the spot with small steps (no pivot-slide): a 4 mm walk whose heading eases y0 -> y1."""
        dy = ((y1 - y0 + 180.0) % 360.0) - 180.0
        self.walk([pos, (pos[0] + 0.004, pos[1] + 0.004)], f0, f1, stride=0.3, arms=False,
                  yaw_fn=lambda f: y0 + dy * smooth(min(1.0, max(0.0, (f - f0) / max(1, f1 - f0)))))
        self.yaw = y0 + dy
        if arms:                       # arms follow the turning body (keys written before the turn stay behind otherwise)
            for f in list(range(f0, f1, 4)) + [f1]:
                self.at_frame(f); self.arms_side(f)
        return f1

    def face(self, f, smile=0.0, jaw=0.0, brow=0.0, squint=0.0):
        if smile > 0.3:  # a smile reads only with relaxed brows and raised cheeks (Duchenne); never bared teeth
            brow = min(brow, 0.2); squint = min(1.0, squint + 0.35 * smile); jaw = min(jaw, 0.3)
        key_face(self.obj, f, smile=smile, jaw=jaw, brow=brow, squint=squint)

    def talk(self, f0, f1, amp=0.5, seed=1, base=None):
        rnd = random.Random(seed); f = f0
        b = base or {}
        while f < f1:
            self.face(f, jaw=amp * rnd.uniform(0.3, 1.0), **b)
            f += rnd.randint(5, 9)
            self.face(f, jaw=amp * rnd.uniform(0.0, 0.25), **b)
            f += rnd.randint(4, 7)
        self.face(f1, jaw=0.0, **b)

    def blink(self, f0, f1, seed=1, every=(110, 220)):
        rnd = random.Random(seed + len(self.name)); fr = []; f = f0 + rnd.randint(10, 60)
        while f < f1 - 12:
            fr.append(f); f += rnd.randint(*every)
        blinks(self.obj, fr)

    def vis(self, f0, f1):
        vis_obj(self.objs, f0, f1)


def prime_faces(actors):
    """compute face nudge directions with every rig at rest (cache in lib_anim._NUDGE)."""
    sc.frame_set(0)
    for a in actors:
        for k in (dict(smile=1), dict(smile=-1), dict(brow=1), dict(brow=-1), dict(squint=1), dict(jaw=1)):
            key_face(a.obj, -100, **k)


# ------------------------------------------------------------------ materials and simple geometry
def hexc(h):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(((x + 0.055) / 1.055) ** 2.4 if x > 0.04045 else x / 12.92 for x in c)


def mat(name, col, rough=0.45, metal=0.0, emit=None, estr=0.0, coat=0.0, alpha=1.0):
    m = D.materials.get(name) or D.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat: b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    if alpha < 1: b.inputs["Alpha"].default_value = alpha
    return m


def mat_img(name, path, strength=1.4, alpha=False, emissive=True):
    m = D.materials.get(name)
    if m: return m
    m = D.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new("ShaderNodeOutputMaterial"); tx = nt.nodes.new("ShaderNodeTexImage")
    tx.image = D.images.load(path, check_existing=True); tx.extension = 'CLIP'; tx.name = "IMG"
    if emissive:
        sh = nt.nodes.new("ShaderNodeEmission"); sh.inputs[1].default_value = strength
        nt.links.new(tx.outputs[0], sh.inputs[0])
    else:
        sh = nt.nodes.new("ShaderNodeBsdfPrincipled"); nt.links.new(tx.outputs[0], sh.inputs["Base Color"])
        sh.inputs["Roughness"].default_value = 0.5
    last = sh
    if alpha:
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
        fade = nt.nodes.new("ShaderNodeMath"); fade.operation = 'MULTIPLY'; fade.inputs[1].default_value = 1.0; fade.name = "FADE"
        nt.links.new(tx.outputs["Alpha"], fade.inputs[0]); nt.links.new(fade.outputs[0], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(sh.outputs[0], mx.inputs[2]); last = mx
    nt.links.new(last.outputs[0], out.inputs[0])
    return m


def link(o, col=None):
    (col or sc.collection).objects.link(o); return o


def plane(name, w, h, loc, rot=(0, 0, 0), m=None, col=None):
    me = D.meshes.new(name)
    me.from_pydata([(-w / 2, -h / 2, 0), (w / 2, -h / 2, 0), (w / 2, h / 2, 0), (-w / 2, h / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    for i, c in enumerate([(0, 0), (1, 0), (1, 1), (0, 1)]): uv.data[i].uv = c
    o = D.objects.new(name, me); o.location = loc; o.rotation_euler = [R_(a) for a in rot]
    if m: me.materials.append(m)
    return link(o, col)


def box(name, dims, loc, m=None, col=None, bevel=0.01, rot=(0, 0, 0)):
    me = D.meshes.new(name); x, y, z = (d / 2 for d in dims)
    vs = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    me.from_pydata(vs, [], [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    me.uv_layers.new(name="UVMap")
    o = D.objects.new(name, me); o.location = loc; o.rotation_euler = [R_(a) for a in rot]
    if m: me.materials.append(m)
    if bevel:
        b = o.modifiers.new("bev", 'BEVEL'); b.width = bevel; b.segments = 2; b.limit_method = 'ANGLE'
    return link(o, col)


def cyl(name, r, h, loc, m=None, col=None, verts=48, rot=(0, 0, 0), bevel=0.0):
    me = D.meshes.new(name)
    vs = [(r * math.cos(2 * math.pi * i / verts), r * math.sin(2 * math.pi * i / verts), z) for z in (-h / 2, h / 2) for i in range(verts)]
    fs = [tuple(range(verts))[::-1], tuple(range(verts, 2 * verts))] + [(i, (i + 1) % verts, verts + (i + 1) % verts, verts + i) for i in range(verts)]
    me.from_pydata(vs, [], fs); me.uv_layers.new(name="UVMap")
    for p in me.polygons: p.use_smooth = len(p.vertices) == 4
    o = D.objects.new(name, me); o.location = loc; o.rotation_euler = [R_(a) for a in rot]
    if m: me.materials.append(m)
    if bevel:
        b = o.modifiers.new("bev", 'BEVEL'); b.width = bevel; b.segments = 3; b.limit_method = 'ANGLE'
    return link(o, col)


VIS = {}


def vis_obj(objs, f0, f1):
    """register a visible range; keys are written once by finalize_vis() (ranges of the same object merge)."""
    for o in objs:
        VIS.setdefault(o.name, []).append((int(f0), int(f1)))


def _merge(rngs):
    rngs = sorted(rngs); merged = []
    for a_, b_ in rngs:
        if merged and a_ <= merged[-1][1] + 1: merged[-1][1] = max(merged[-1][1], b_)
        else: merged.append([a_, b_])
    return merged


def finalize_vis():
    # a child is never visible while its (registered) parent is hidden
    for nm in list(VIS.keys()):
        o = D.objects.get(nm)
        if o is None: continue
        p = o.parent
        while p is not None:
            if p.name in VIS:
                pr = _merge(VIS[p.name]); out = []
                for a0, b0 in _merge(VIS[nm]):
                    for a1, b1 in pr:
                        lo, hi = max(a0, a1), min(b0, b1)
                        if lo <= hi: out.append((lo, hi))
                VIS[nm] = out if out else [(END + 5, END + 5)]
            p = p.parent
    for nm, rngs in VIS.items():
        o = D.objects.get(nm)
        if o is None: continue
        rngs = sorted(rngs); merged = []
        for a_, b_ in rngs:
            if merged and a_ <= merged[-1][1] + 1:
                merged[-1][1] = max(merged[-1][1], b_)
            else:
                merged.append([a_, b_])
        keys = {1: any(a_ <= 1 <= b_ for a_, b_ in merged)}
        for a_, b_ in merged:
            if a_ > 1: keys[a_] = True
            keys[b_ + 1] = False
        for f, v in sorted(keys.items()):
            o.hide_render = not v; o.hide_viewport = not v
            o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
        set_interp(o, 'CONSTANT', "hide")
        o.hide_viewport = False


def key_val(sock_owner, attr, f, v, interp=None):
    setattr(sock_owner, attr, v) if not hasattr(sock_owner, "default_value") else None
    sock_owner.default_value = v
    sock_owner.keyframe_insert("default_value", frame=f)
