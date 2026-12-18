# EagleBeak_v103: v102 rebuilt with the Sketchfab bald eagle (Alauddin_Rabbi, CC-BY 4.0), a wide tree-branch opening with a
# push-in on the hit, a two-handed press-and-smooth mould, and a river ending (Poly Haven CC0 assets).
#   EAGLE103=<eagle103.blend> PH_DIR=<polyhaven dir> blender -b EagleBeak_v101_60fps.blend --python build_v103.py -- <out.blend>
# Fixes every client note on v101 (see ../README.md): approved gradient sky, living rigged eagle, readable broken beak,
# close failed-eating shot, mould that wraps (never intersects), nitrile gloves, one hand only, centred CAD, prosthetic
# skinned to the head (cannot drift), real eating between the mandibles, every frame rendered.
import bpy, sys, os, math, random, bmesh
from mathutils import Vector, Matrix, Quaternion, Euler, noise

A = sys.argv[sys.argv.index("--") + 1:]
OUT = A[0]
SCRIPTS = os.path.dirname(os.path.abspath(__file__))
PIPE = os.path.normpath(os.path.join(SCRIPTS, "..", "..", "pipeline"))
EAGLE103 = os.environ["EAGLE103"]; PH_DIR = os.environ["PH_DIR"]
sc = bpy.context.scene
END = 1735
R_ = math.radians
UP = Vector((0, 0, 1))
def ob(n): return bpy.data.objects[n]
def F(sec): return 1 + round(sec * 60)

# ------------------------------------------------------------------ helpers
def _fcurves(act):
    if act is None: return []
    if hasattr(act, "fcurves") and len(getattr(act, "fcurves", [])): return list(act.fcurves)
    out = []
    for layer in getattr(act, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags: out += list(cb.fcurves)
    return out

def set_interp(idb, kind):
    ad = getattr(idb, "animation_data", None)
    if ad and ad.action:
        for fc in _fcurves(ad.action):
            for k in fc.keyframe_points: k.interpolation = kind

def key_windows(o, wins):
    """visible only inside [start, end) windows; hide_render + hide_viewport keyed together, constant"""
    if o.animation_data and o.animation_data.action:
        act = o.animation_data.action
        for layer in getattr(act, "layers", []):
            for strip in layer.strips:
                for cb in strip.channelbags:
                    for fc in list(cb.fcurves):
                        if fc.data_path in ("hide_render", "hide_viewport"): cb.fcurves.remove(fc)
    fr = {1: True}
    for a, b in wins:
        fr[max(1, a)] = False
        if b <= END: fr[b] = True
    for f in sorted(fr):
        o.hide_render = fr[f]; o.hide_viewport = fr[f]
        o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
    for fc in _fcurves(o.animation_data.action):
        if fc.data_path in ("hide_render", "hide_viewport"):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'

def mat(name, col, rough=0.4, metal=0.0, emit=None, es=0.0, spec=0.5, coat=0.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = col if len(col) == 4 else tuple(col) + (1,)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    b.inputs["Specular IOR Level"].default_value = spec; b.inputs["Coat Weight"].default_value = coat
    if emit:
        b.inputs["Emission Color"].default_value = emit; b.inputs["Emission Strength"].default_value = es
    return m

def lathe(name, prof, seg=40, material=None, smooth=True):
    bm = bmesh.new(); rings = []
    for (r, z) in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * k / seg), r * math.sin(2 * math.pi * k / seg), z)) for k in range(seg)])
    for a_, b_ in zip(rings, rings[1:]):
        for k in range(seg):
            try: bm.faces.new((a_[k], a_[(k + 1) % seg], b_[(k + 1) % seg], b_[k]))
            except ValueError: pass
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-7)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    if material: me.materials.append(material)
    return o

def ease(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)

# ------------------------------------------------------------------ 0. capture the v101 S3 camera (kept), clear v101 animation
CAM = ob("Cam"); TGT = ob("Cam_target"); SUN = ob("Key_sun")
S3CAM = []
for f in range(425, 516):
    sc.frame_set(f)
    S3CAM.append((f, CAM.matrix_world.translation.copy(), TGT.matrix_world.translation.copy(), CAM.data.lens, CAM.data.dof.aperture_fstop))
for idb in (CAM, TGT, CAM.data, SUN, SUN.data):
    if idb.animation_data: idb.animation_data_clear()
DEL = ["Bullet", "Bullet_trail", "Putty", "Pin_steel", "Prosthetic_hand", "Print", "Print_clip", "CAD_bg", "CAD_stump", "CAD_tip",
       "CAD_spin", "CAD_flat", "Hotend_nozzle", "Nozzle_hot", "Gantry_rail0", "Gantry_rail1", "Ground", "fence", "fence.001",
       "Bowl", "Bowl_stand", "Feather0", "Feather1", "Feather2"] + ["Tip_shard%d" % i for i in range(6)]
for n in DEL:
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n])
for n in ("Trout",):
    o = bpy.data.objects.get(n)
    if o and o.animation_data: o.animation_data_clear()
for o in sc.objects:
    if o.animation_data and o.animation_data.action and o.type != 'ARMATURE' and o.name not in ("Adam", "Mia"):
        o.animation_data_clear()
for o in sc.objects:
    o.hide_render = False; o.hide_viewport = False

# ------------------------------------------------------------------ 1. eagle rig, beak, eyes (rig_v103 + beak_v103 + eagle_setup)
exec(open(os.path.join(SCRIPTS, "eagle_setup.py")).read())
S3CAM = [(f, l + SEAT_DELTA, t + SEAT_DELTA, ln, fs) for f, l, t, ln, fs in S3CAM]
print("BEAK_DIMS L_UP", round(L_UP, 4), "L_LO", round(L_LO, 4), "X_BREAK", round(X_BREAK, 4))
exec(open(os.path.join(SCRIPTS, "grade_v103.py")).read())
wire_grade(sc)
sc.render.use_stamp = False
for k in [a for a in dir(sc.render) if a.startswith("use_stamp_")]:
    try: setattr(sc.render, k, False)
    except Exception: pass
sc.frame_start, sc.frame_end, sc.frame_step = 1, END, 1
sc.render.fps = 60; sc.render.fps_base = 1.0

RIG["beak_O"] = list(BF.O); RIG["beak_f"] = list(BF.f); RIG["beak_s"] = list(BF.s); RIG["x_break"] = X_BREAK
EW = E.matrix_world.copy()                    # eagle object matrix at the clinic rest placement
SKY = Vector((0.0, -60.0, 40.0))
CLINIC = RIG.matrix_world.translation.copy()
OUTD = Vector((-0.15, 250.0, 1.245))          # the river set, far from the v101 clinic building
RIGLOC = [(1, SKY), (170, CLINIC), (1389, OUTD)]
for f, p in RIGLOC:
    RIG.location = p; RIG.keyframe_insert("location", frame=f)
set_interp(RIG, 'CONSTANT')
exec(open(os.path.join(SCRIPTS, "env_v103.py")).read())
hdri_world()
build_env(SKY, OUTD, CLINIC)
key_windows(PERCH_ROCK, []); key_windows(ENV["pad"], [(170, 1389)])
for o in ENV["s1"]: key_windows(o, [(1, 170)])
for o in ENV["s9"]: key_windows(o, [(1389, END + 1)])
if "Towel" in bpy.data.objects: key_windows(ob("Towel"), [])

FWD = (EW.to_3x3() @ BF.f).normalized(); SIDE = (EW.to_3x3() @ BF.s).normalized()     # world (rig rot is constant)
KAX = UP.cross(FWD).normalized()              # pitch axis (+ = forward/down)
def ES(p): return Vector(p)                   # eagle-local (armature space) point

# ------------------------------------------------------------------ 2. eagle acting: channel tracks, baked every frame
CH = {}
def K(ch, f, v): CH.setdefault(ch, []).append((f, v))
def Ks(ch, pts):
    for f, v in pts: K(ch, f, v)
def sample(ch, f, default=0.0):
    ks = sorted(CH.get(ch, []))
    if not ks: return default
    if f <= ks[0][0]: return ks[0][1]
    for (f0, v0), (f1, v1) in zip(ks, ks[1:]):
        if f0 <= f <= f1:
            return v0 + (v1 - v0) * ease((f - f0) / max(1e-6, (f1 - f0)))
    return ks[-1][1]
def P(f, **kw):
    for k, v in kw.items(): K(k, f, v)
def hold(f0, f1, **kw):
    P(f0, **kw); P(f1, **kw)
BLINKS = []
def blink(f): BLINKS.append(f)

# -- S1 sky (1-169): bullet hits the beak at f29 (0.46 s "shattered")
P(1, body=-2, neck=-8, head=-4, yaw=26, roll=-4, jaw=0, wingL=0, wingR=0)
P(9, yaw=26, roll=-4); P(14, yaw=10, roll=2)                     # quick head snap toward the frame
P(22, yaw=10, head=-4, neck=-8); P(29, yaw=10, head=-4, neck=-8, body=-2, roll=2, jaw=0, wingL=0, wingR=0)
P(33, yaw=-12, roll=16, head=-16, neck=-16, body=-6, jaw=16, wingL=12, wingR=12)     # recoil from the hit
P(44, yaw=-6, roll=8, head=-8, neck=-12, body=-4, jaw=8, wingL=6, wingR=6)
P(50, yaw=14, roll=-10, head=-4); P(56, yaw=-12, roll=9); P(62, yaw=9, roll=-6); P(69, yaw=-3, roll=2, jaw=4)   # shakes
P(76, yaw=4, roll=0, head=2, neck=-6, body=-2, jaw=0, wingL=2, wingR=2)
P(96, yaw=4, head=2, neck=-6); P(104, yaw=20, head=12, neck=4, roll=6)      # looks down, turns the broken beak to us
P(126, yaw=20, head=12, neck=4, roll=6, wingL=0, wingR=0); P(132, yaw=14, head=9, roll=2); P(150, yaw=14, head=9, roll=2)
P(156, yaw=18, head=11, roll=5); P(169, yaw=18, head=11, roll=5)
for f in (8, 40, 88, 141): blink(f)
K("ruffle", 1, 0.0); K("ruffle", 29, 0.0); K("ruffle", 33, 1.0); K("ruffle", 60, 0.5); K("ruffle", 95, 0.0)
# -- S2 clinic (170-424): two failed bites, food slips out of the broken beak and falls
DIP = dict(body=13, neck=20, head=20)
P(170, body=2, neck=-4, head=4, yaw=-6, roll=0, jaw=0, wingL=0, wingR=0)
P(180, yaw=-6, head=4, jaw=0); P(185, yaw=2, head=12, neck=6, body=6)                      # spots the meat
P(190, jaw=20); P(198, yaw=0, roll=0, **DIP); P(208, jaw=20, body=14, neck=22, head=21)
P(212, jaw=12)                                                                       # closes on the meat
P(228, body=4, neck=-2, head=4, yaw=-4, jaw=12); P(236, jaw=12, head=4)
P(244, jaw=16, head=8, yaw=-2); P(258, jaw=10, head=10); P(266, jaw=2)             # it slips out of the front
P(272, yaw=-10, roll=-4, head=12); P(280, yaw=8, roll=4); P(288, yaw=-2, roll=0, head=8)
P(296, body=4, neck=-2, head=6, jaw=0)
P(298, jaw=0); P(302, jaw=22); P(308, **DIP); P(318, jaw=22, body=14, neck=22, head=21)
P(322, jaw=12)
P(334, body=4, neck=-2, head=4, yaw=4, jaw=12); P(340, jaw=12)
P(348, jaw=17, head=8, yaw=2); P(360, jaw=10, head=10); P(368, jaw=0)
P(372, yaw=-18, roll=-10, head=2, body=2); P(378, yaw=16, roll=9); P(384, yaw=-14, roll=-8); P(390, yaw=10, roll=5); P(397, yaw=0, roll=0)
P(404, yaw=-16, head=0, neck=-6); P(424, yaw=-18, head=-2, neck=-6, body=2, jaw=0)
K("ruffle", 360, 0.0); K("ruffle", 372, 0.9); K("ruffle", 398, 0.0)
K("wingL", 368, 0); K("wingL", 376, 7); K("wingL", 392, 0); K("wingR", 368, 0); K("wingR", 376, 7); K("wingR", 392, 0)
for f in (190, 262, 300, 352, 410): blink(f)
# -- S3 rescuers lean in (425-514): she watches them, quick head snaps
P(425, body=2, neck=-6, head=0, yaw=-18, roll=0, jaw=0, wingL=0, wingR=0)
P(440, yaw=-18); P(445, yaw=16, roll=6); P(468, yaw=16, roll=6); P(473, yaw=-22, roll=-4); P(494, yaw=-22); P(499, yaw=-4, roll=0)
K("wingL", 452, 0); K("wingL", 458, 6); K("wingL", 470, 0)
for f in (436, 486): blink(f)
# -- S4 mould (515-763): held steady by the vet, still alive (breathing, blinks, eye, wing shift)
REST = dict(body=2, neck=-6, head=2, yaw=-4, roll=0, jaw=0)
P(515, **REST, wingL=0, wingR=0); P(763, **REST)
P(700, yaw=-4); P(708, yaw=4, roll=3); P(740, yaw=4, roll=3); P(746, yaw=-2, roll=0)
K("wingR", 610, 0); K("wingR", 618, 5); K("wingR", 640, 0)
for f in (532, 590, 652, 716, 752): blink(f)
# -- S5/S6 (764-964): CAD + printer, eagle not on screen; keep idling
P(764, **REST); P(964, **REST)
# -- S7 pin (965-1159), S8 prosthetic + glue (1160-1388)
P(965, **REST); P(1345, **REST)
K("wingL", 1090, 0); K("wingL", 1098, 5); K("wingL", 1118, 0)
for f in (984, 1046, 1104, 1150, 1176, 1236, 1300, 1338): blink(f)
P(1350, yaw=-16, roll=-8); P(1356, yaw=14, roll=8); P(1362, yaw=-10, roll=-5); P(1368, yaw=6, roll=3); P(1374, yaw=-2, roll=0, jaw=0)
P(1378, jaw=9); P(1384, jaw=0); P(1388, **REST)
K("ruffle", 1344, 0.0); K("ruffle", 1352, 0.8); K("ruffle", 1376, 0.0)
blink(1380)
# -- S9 outdoors (1389-1735): new beak, looks around, then eats between the mandibles
P(1389, body=0, neck=-10, head=-6, yaw=12, roll=0, jaw=0, wingL=0, wingR=0)
P(1404, yaw=12); P(1409, yaw=-14, roll=-4); P(1426, yaw=-14, roll=-4); P(1431, yaw=16, roll=9, head=-2)
P(1446, yaw=16, roll=9); P(1452, yaw=4, roll=0)
K("ruffle", 1452, 0.0); K("ruffle", 1460, 1.0); K("ruffle", 1484, 0.0)               # feather shake
for f, y in ((1456, 5), (1460, -5), (1464, 5), (1468, -5), (1472, 4), (1476, -3), (1480, 0)): K("shimmy", f, y)
K("shimmy", 1452, 0); K("shimmy", 1484, 0)
P(1490, body=4, neck=0, head=8, yaw=2); P(1500, head=16, neck=8, body=6, yaw=0)     # looks down at the fish
P(1520, head=16, yaw=0); P(1525, head=14, yaw=-8, roll=-6); P(1540, yaw=-8, roll=-6); P(1546, yaw=0, roll=0)
BITES = [dict(dip=1552, open=1556, grip=1568, tear=1574, up=1590, gulp=1598, shut=1614, swallow=1616, yaw=-4),
         dict(dip=1636, open=1640, grip=1652, tear=1658, up=1672, gulp=1680, shut=1696, swallow=1698, yaw=7)]
EATDIP = dict(body=11, neck=20, head=18)
for b in BITES:
    yb = b["yaw"]
    P(b["dip"], jaw=0, yaw=yb, roll=0, **EATDIP); P(b["open"], jaw=24)
    P(b["grip"] - 2, jaw=24, yaw=yb, **EATDIP)
    P(b["grip"], jaw=13, yaw=yb)
    P(b["tear"], body=EATDIP["body"] - 2, neck=EATDIP["neck"] - 6, head=EATDIP["head"] - 6, yaw=yb + 6, roll=4, jaw=13)   # tear: pull up
    P(b["tear"] + 6, yaw=yb - 6, roll=-4); P(b["tear"] + 10, yaw=yb + 3, roll=2)
    P(b["up"], body=4, neck=-6, head=-2, yaw=0, roll=0, jaw=13)
    P(b["gulp"], head=-16, neck=-12, body=2, jaw=16)                                    # head back, beak opens, gulp
    P(b["shut"], head=-10, neck=-10, jaw=0)
    K("gulpn", b["swallow"], 0.0); K("gulpn", b["swallow"] + 6, 1.0); K("gulpn", b["swallow"] + 22, 0.0)
P(1714, head=-8, neck=-12, body=0, yaw=8); P(1735, head=-8, neck=-12, yaw=10, roll=3)
for f in (1398, 1440, 1494, 1532, 1626, 1708, 1726): blink(f)
K("wingL", 1700, 0); K("wingL", 1708, 6); K("wingL", 1724, 2)

# contact windows: micro noise reduced (hands on the beak)
CONTACT = [(515, 700), (965, 1140), (1160, 1350), (1550, 1700)]
def amp_at(f):
    a = 1.0
    for s0, s1 in CONTACT:
        if s0 - 10 <= f <= s1 + 10:
            a = min(a, 0.25 + 0.75 * min(1.0, (min(abs(f - s0), abs(f - s1)) if not (s0 <= f <= s1) else 0) / 10.0))
    return a
def nz(f, seed, freq=0.012):
    return noise.noise(Vector((f * freq, seed * 7.31, 0.5)))

def bone_q(name, Rw):
    B = RIG.data.bones[name].matrix_local.to_3x3().normalized()
    Rl = Rw   # armature space (the rig object carries only a translation per shot + the clinic rotation)
    return (B.inverted() @ Rl @ B).to_quaternion()
Fl = BF.f.copy(); Sl = BF.s.copy(); Ul = Vector((0, 0, 1)); Kl = Ul.cross(Fl).normalized()
def R(axis, deg): return Matrix.Rotation(R_(deg), 3, axis)
def eagle_pose(f):
    a = amp_at(f)
    body = sample("body", f) + 0.5 * a * nz(f, 1)
    neck = sample("neck", f) + 1.0 * a * nz(f, 2)
    head = sample("head", f) + 1.2 * a * nz(f, 3, 0.02)
    yaw = sample("yaw", f) + 2.0 * a * nz(f, 4, 0.015) + sample("shimmy", f)
    roll = sample("roll", f) + 1.5 * a * nz(f, 5, 0.018)
    jaw = max(0.0, sample("jaw", f))
    rq = {}
    rq["body"] = R(Kl, body) @ R(Ul, 0.4 * sample("shimmy", f))
    rq["neck1"] = R(Kl, neck * 0.30)
    rq["neck2"] = R(Kl, neck * 0.35)
    rq["neck3"] = R(Kl, neck * 0.35) @ R(Ul, yaw * 0.35)
    rq["head"] = R(Kl, head) @ R(Ul, yaw * 0.65) @ R(Fl, roll)
    rq["jaw"] = R(Kl, jaw)
    wl = sample("wingL", f) + 1.2 * nz(f, 8, 0.01); wr = sample("wingR", f) + 1.2 * nz(f, 9, 0.01)
    rq["wing.L"] = R(Fl, -wl) @ R(Kl, -0.3 * wl)
    rq["wing.R"] = R(Fl, wr) @ R(Kl, -0.3 * wr)
    rq["tail"] = R(Kl, 2.0 * nz(f, 10, 0.02) + 0.4 * sample("shimmy", f))
    return rq
POSE_BONES = ["body", "neck1", "neck2", "neck3", "head", "jaw", "wing.L", "wing.R", "tail"]
for pb in RIG.pose.bones: pb.rotation_mode = 'QUATERNION'
prev = {}
for f in range(1, END + 1):
    rq = eagle_pose(f)
    for n in POSE_BONES:
        q = bone_q(n, rq[n])
        if n in prev and prev[n].dot(q) < 0: q = -q
        prev[n] = q
        pb = RIG.pose.bones[n]; pb.rotation_quaternion = q; pb.keyframe_insert("rotation_quaternion", frame=f, group=n)
    br = RIG.pose.bones["breath"]
    s = 1.0 + 0.028 * (0.5 + 0.5 * math.sin(2 * math.pi * f / 96.0))
    br.scale = (s, 1.0, s); br.keyframe_insert("scale", frame=f, group="breath")
    g = sample("gulpn", f)
    n2 = RIG.pose.bones["neck2"]; n2.scale = (1 + 0.07 * g, 1.0, 1 + 0.07 * g); n2.keyframe_insert("scale", frame=f, group="neck2")
set_interp(RIG, 'LINEAR')
for fc in _fcurves(RIG.animation_data.action):
    if fc.data_path == "location":
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# feather ruffle: displacement strength + slowly drifting noise (no flicker: drift <= 0.25 noise cell / frame)
for f in range(1, END + 1, 2):
    r = max(0.0, sample("ruffle", f))
    RUFFLE.strength = 0.0045 * r + 0.0006; RUFFLE.keyframe_insert("strength", frame=f)
RUFFLE_EMPTY.location = (0, 0, 0); RUFFLE_EMPTY.keyframe_insert("location", frame=1)
RUFFLE_EMPTY.location = (0.35, 0.2, 0.1); RUFFLE_EMPTY.keyframe_insert("location", frame=END)
set_interp(RUFFLE_EMPTY, 'LINEAR')
for fc in _fcurves(E.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'LINEAR'
# blinks (both eyes together; lids sweep down 3 f, hold 1 f, up 5 f) + small eye darts
for sd, d in EYES.items():
    lid = d["lid"]; lid.rotation_euler = (LID_OPEN, 0, 0); lid.keyframe_insert("rotation_euler", frame=1)
    for b in BLINKS:
        for ff, ang in ((b - 3, LID_OPEN), (b, LID_SHUT), (b + 1, LID_SHUT), (b + 6, LID_OPEN)):
            lid.rotation_euler = (ang, 0, 0); lid.keyframe_insert("rotation_euler", frame=ff)
    eye = d["eye"]; eye.rotation_mode = 'XYZ'; base = eye.rotation_euler.copy()
    for ff in range(1, END + 1, 40):
        r = random.Random(ff + (0 if sd == "L" else 99))
        dx = R_(r.uniform(-5, 5)); dz = R_(r.uniform(-6, 6))
        for g in (ff, ff + 4):
            eye.rotation_euler = (base.x + dx, base.y, base.z + dz); eye.keyframe_insert("rotation_euler", frame=g)
print("EAGLE_BAKED blinks", len(BLINKS))

# ------------------------------------------------------------------ deformation helpers (after the bake)
MOD_OFF = []
def fast(on=True):
    """disable heavy modifiers while sampling bone matrices"""
    if on:
        for o in sc.objects:
            if o.type == 'MESH' and len(o.data.vertices) > 5000:
                for m in o.modifiers:
                    if m.show_viewport and m.type != 'ARMATURE' or (m.type == 'ARMATURE' and o.name in ("Eagle_body", "Adam", "Mia")):
                        m.show_viewport = False; MOD_OFF.append(m)
    else:
        for m in MOD_OFF: m.show_viewport = True
        MOD_OFF.clear()
def DEF(bone, f):
    """world deformation matrix of `bone` at frame f (rest eagle-local point -> world)"""
    sc.frame_set(f)
    pb = RIG.pose.bones[bone]
    return RIG.matrix_world @ pb.matrix @ RIG.data.bones[bone].matrix_local.inverted()
fast(True)

# ------------------------------------------------------------------ camera + sun
cam_keys = {}
def cam_key(f, loc, tgt, lens=40, fstop=9.0):
    cam_keys[f] = (Vector(loc), Vector(tgt), lens, fstop)
CUTS = [170, 300, 425, 515, 764, 865, 965, 1160, 1389, 1549]
def finish_cam():
    CAM.constraints.clear()
    tr = CAM.constraints.new('TRACK_TO'); tr.target = TGT; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
    CAM.data.dof.use_dof = True; CAM.data.dof.focus_object = TGT
    CAM.data.sensor_width = 36; CAM.data.clip_start = 0.005; CAM.data.clip_end = 3000
    for f in sorted(cam_keys):
        loc, tgt, lens, fs = cam_keys[f]
        CAM.location = loc; CAM.keyframe_insert("location", frame=f)
        TGT.location = tgt; TGT.keyframe_insert("location", frame=f)
        CAM.data.lens = lens; CAM.data.keyframe_insert("lens", frame=f)
        CAM.data.dof.aperture_fstop = fs; CAM.data.dof.keyframe_insert("aperture_fstop", frame=f)
    for idb in (CAM, TGT, CAM.data):
        for fc in _fcurves(idb.animation_data.action):
            ks = fc.keyframe_points
            for k in ks:
                k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            for c in CUTS:
                prev = [k for k in ks if k.co.x < c]
                if prev: prev[-1].interpolation = 'CONSTANT'
            fc.update()

def beakpt(bone, f, p_local):
    return DEF(bone, f) @ Vector(p_local)
STUMP_FRONT = BF.w(X_BREAK, 0.0, (top_u(X_BREAK) + bot_u(X_BREAK)) / 2)   # eagle-local centre of the fracture
BEAK_MID = BF.w(0.012, 0.0, 0.0)
HEAD_C = (BF.O + HB) / 2 + Vector((0, 0, 0.03))

# ================================================================== S1: sky, bullet-time hit (1-169)
def shot1():
    random.seed(7)
    full = BEAK["full"]; stump = BEAK["stump"]
    key_windows(full, [(1, 29)]); key_windows(stump, [(29, END + 1)])
    # shards: the front of the intact beak (= the prosthetic's shape) in keratin, split, flying in bullet-time
    sc.frame_set(29)
    dg = bpy.context.evaluated_depsgraph_get()
    tipe = BEAK["tip"].evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(tipe, depsgraph=dg)
    me.transform(BEAK["tip"].matrix_world)
    src = bpy.data.objects.new("Tip_intact_w", me); sc.collection.objects.link(src)
    KER = BEAK["mats"]["ker"]
    def bisect_split(o, co, no, name):
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-7, plane_co=co, plane_no=no)
        pos = [fc for fc in bm.faces if sum((v.co - co).dot(no) for v in fc.verts) / len(fc.verts) > 0]
        b2 = bmesh.new(); vm = {}
        for fc in pos:
            vs = []
            for v in fc.verts:
                if v not in vm: vm[v] = b2.verts.new(v.co)
                vs.append(vm[v])
            try: b2.faces.new(vs)
            except ValueError: pass
        bmesh.ops.delete(bm, geom=pos, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        for b_ in (bm, b2):
            be = [e for e in b_.edges if e.is_boundary]
            if be: bmesh.ops.holes_fill(b_, edges=be, sides=0)
        bm.to_mesh(o.data); bm.free()
        m2 = bpy.data.meshes.new(name); b2.to_mesh(m2); b2.free()
        o2 = bpy.data.objects.new(name, m2); sc.collection.objects.link(o2)
        return o2
    shards = [src]
    for i in range(5):
        big = max(shards, key=lambda x: len(x.data.vertices))
        cc = sum((v.co for v in big.data.vertices), Vector()) / len(big.data.vertices)
        nrm = Vector((random.uniform(-1, 1), random.uniform(-1, 1), random.uniform(-1, 1))).normalized()
        shards.append(bisect_split(big, cc, nrm, "Tip_shard%d" % (i + 1)))
    src.name = "Tip_shard0"
    hitp = sum((v.co for v in src.data.vertices), Vector()) / len(src.data.vertices)
    for sh in shards:
        cc = sum((v.co for v in sh.data.vertices), Vector()) / max(1, len(sh.data.vertices))
        sh.data.transform(Matrix.Translation(-cc)); sh.location = cc
        sh.data.materials.clear(); sh.data.materials.append(KER); sh.data.materials.append(BEAK["mats"]["frac"])
        for p in sh.data.polygons: p.use_smooth = False
    # bullet: copper jacket, rising across the beak front (from the eagle's lower right), bullet-time slow
    prof = [(0.0, 0.0), (0.0035, 0.0), (0.0045, 0.006), (0.0045, 0.016), (0.0040, 0.022), (0.0025, 0.028), (0.0008, 0.0315), (0.0, 0.032)]
    bullet = lathe("Bullet", prof, 24, mat("Copper", lin("E0874A"), 0.28, 0.55))
    bullet.scale = (1.4, 1.4, 1.4)
    dirn = (FWD * 0.15 + SIDE * 0.72 + UP * 0.62).normalized()
    bullet.rotation_mode = 'QUATERNION'; bullet.rotation_quaternion = dirn.to_track_quat('Z', 'Y')
    for fr, d in ((1, -0.20), (29, 0.0), (60, 0.22), (70, 2.5)):
        bullet.location = hitp + dirn * d; bullet.keyframe_insert("location", frame=fr)
    set_interp(bullet, 'LINEAR'); key_windows(bullet, [(1, 70)])
    # shards fly (slow until f60, then fall) and leave the frame
    for i, sh in enumerate(shards):
        p0 = sh.location.copy()
        v = (dirn * 0.5 + FWD * random.uniform(0.3, 0.8) + SIDE * random.uniform(-0.4, 0.4) + UP * random.uniform(-0.1, 0.25)).normalized()
        sh.rotation_mode = 'XYZ'; spin = [random.uniform(-1, 1) for _ in range(3)]
        for fr in range(29, 171, 4):
            t = (fr - 29) / 60.0
            tt = 0.05 * min(t, 0.5) + max(0.0, t - 0.5) * 0.6
            g = 1.5 * max(0.0, t - 0.4) ** 2
            sh.location = p0 + v * tt - UP * g
            sh.rotation_euler = (spin[0] * 6 * tt, spin[1] * 6 * tt, spin[2] * 6 * tt)
            sh.keyframe_insert("location", frame=fr); sh.keyframe_insert("rotation_euler", frame=fr)
        key_windows(sh, [(29, 170)])
    # 3 small white feathers knocked loose
    fm = mat("Feather_white", (0.85, 0.84, 0.8, 1), 0.6)
    for i in range(3):
        bm = bmesh.new()
        pts = [(k / 8 * 0.035, 0.007 * math.sin(math.pi * min(1, k / 8 * 1.1)) + 0.0006) for k in range(9)]
        left = [bm.verts.new((x, y, 0.0015 * math.sin(math.pi * x / 0.035))) for x, y in pts]
        right = [bm.verts.new((x, -y, 0.0015 * math.sin(math.pi * x / 0.035))) for x, y in pts]
        mid = [bm.verts.new((x, 0, 0.002 * math.sin(math.pi * x / 0.035))) for x, y in pts]
        for k in range(8):
            bm.faces.new((left[k], left[k + 1], mid[k + 1], mid[k])); bm.faces.new((mid[k], mid[k + 1], right[k + 1], right[k]))
        fme = bpy.data.meshes.new("Feather%d" % i); bm.to_mesh(fme); bm.free(); fme.materials.append(fm)
        fo = bpy.data.objects.new("Feather%d" % i, fme); sc.collection.objects.link(fo)
        fo.modifiers.new("s", 'SOLIDIFY').thickness = 0.0005
        p0 = hitp - FWD * (0.02 + 0.008 * i) + UP * (0.02 + 0.01 * i) + SIDE * (0.015 * (i - 1))
        fo.rotation_mode = 'XYZ'
        for fr in range(31, 171, 4):
            t = (fr - 31) / 140.0
            fo.location = p0 + FWD * (0.25 * t) + SIDE * ((i - 0.6) * 0.35 * t) + UP * (0.10 * t - 0.6 * t * t)
            fo.rotation_euler = (R_(40 * i + 300 * t), R_(30 + 200 * t), R_(90 * i + 340 * t))
            fo.keyframe_insert("location", frame=fr); fo.keyframe_insert("rotation_euler", frame=fr)
        key_windows(fo, [(31, 170)])
    # camera: head + chest against the gradient, slow orbit through bullet-time, ends on the broken beak in profile
    def hc(f): return DEF("head", f) @ HEAD_C
    H0 = hc(29)
    def orb(fr, deg, dist, h, lens, tg=None):
        a = R_(deg); dv = FWD * math.cos(a) + SIDE * math.sin(a)
        t_ = tg if tg is not None else H0
        cam_key(fr, t_ + dv * dist + UP * h, t_, lens, 9)
    BODYC = DEF("body", 1) @ Vector((HIP.x, HIP.y, 0.45))
    W0 = BODYC.lerp(H0, 0.35)
    WG = W0 - UP * 0.30
    # wide 3/4 FRONT from below in the tree -> front-3/4 close-up on the hit -> arc round to the broken beak
    WG = W0 - UP * 0.60
    orb(1, 38, 3.00, 1.00, 35, tg=WG); orb(20, 40, 2.85, 0.99, 35, tg=WG)      # a little above her: the land + tree line behind the tree
    orb(29, 33, 1.70, -0.30, 36, tg=W0.lerp(H0, 0.6))                           # the push-in starts with the hit
    orb(48, 28, 0.62, -0.06, 45); orb(70, 14, 0.55, -0.04, 45)                  # front 3/4 close-up, arcing to the front
    bk = DEF("head", 140) @ STUMP_FRONT
    orb(110, 42, 0.40, 0.00, 50, tg=H0.lerp(bk, 0.6)); orb(169, 62, 0.30, 0.01, 50, tg=H0.lerp(bk, 0.75))
    return dict(hit=hitp)

# ================================================================== S2: clinic, the food slips out (170-424)
STEEL = mat("Steel_bright", (0.8, 0.82, 0.85, 1), 0.18, 1.0)
def jaw_grip_local(x=0.020):
    """eagle-local point on the floor of the lower mandible (where food rests between the mandibles)"""
    return BF.w(x, 0.0, top_l(x) + 0.0028)
MEAT_X = float(os.environ.get("MEAT_X", "0.0565"))
def shot2():
    meat = ob("Meat"); meat.rotation_mode = 'QUATERNION'
    d = meat.dimensions; meat.scale = (0.032 / d.x * meat.scale.x, 0.016 / d.y * meat.scale.y, 0.0040 / d.z * meat.scale.z)
    bpy.context.view_layer.update()
    gp = BF.w(MEAT_X, 0.0, top_l(0.036) + 0.0024)
    off_l = Matrix.Translation(gp) @ BF.f.to_track_quat('X', 'Z').to_matrix().to_4x4()
    def jawM(f, pre=None, post=None):
        M = DEF("jaw", f) @ (pre or Matrix.Identity(4)) @ off_l @ (post or Matrix.Identity(4))
        l, q, _ = M.decompose(); return l, q
    def key(f, l, q):
        meat.location = l; meat.rotation_quaternion = q
        meat.keyframe_insert("location", frame=f); meat.keyframe_insert("rotation_quaternion", frame=f)
    gl, gq = jawM(212)
    floor_z = gl.z - 0.0019 - 0.0006
    yaw1 = math.atan2(FWD.y, FWD.x); flat_q = Quaternion((0, 0, 1), yaw1)
    sc.frame_set(200)
    bc0 = gl - FWD * 0.012
    base_z = surface_below([ENV["pad"], ob("Exam_top")], Vector((bc0.x, bc0.y, floor_z - 0.03)), 1.0) or 0.8865
    print("BOWL base_z", round(base_z, 4))
    stand_h = floor_z - 0.004 - base_z
    stand = lathe("Bowl_stand", [(0.0, 0.0), (0.075, 0.0), (0.078, 0.006), (0.07, 0.012), (0.014, 0.018), (0.011, 0.03),
                                 (0.011, stand_h - 0.01), (0.03, stand_h - 0.004), (0.035, stand_h), (0.0, stand_h)], 40, STEEL)
    bc = gl - FWD * 0.012
    stand.location = (bc.x, bc.y, base_z)
    bowl = lathe("Bowl", [(0.0, 0.0), (0.060, 0.0), (0.080, 0.008), (0.092, 0.015), (0.088, 0.016), (0.078, 0.010),
                          (0.058, 0.004), (0.0, 0.004)], 64, STEEL)
    bowl.location = (bc.x, bc.y, base_z + stand_h)
    def rest_at(xy, yaw): return Vector((xy.x, xy.y, floor_z + 0.0019)), Quaternion((0, 0, 1), yaw)
    def bite(f_close, f_slip, f_free, f_land, restL, restQ, landL, landQ):
        for f in range(f_close - 6, f_close + 1):          # the closing beak scoops it up
            u = ease((f - (f_close - 6)) / 6.0); l, q = jawM(f)
            if restQ.dot(q) < 0: q = -q
            key(f, restL.lerp(l, u), restQ.slerp(q, u))
        for f in range(f_close + 1, f_slip + 1): key(f, *jawM(f))
        for f in range(f_slip + 1, f_free + 1):             # slides forward out of the broken front, tipping down
            u = (f - f_slip) / (f_free - f_slip)
            key(f, *jawM(f, pre=Matrix.Translation(BF.f * (0.034 * u * u)), post=Matrix.Rotation(R_(-40) * u * u, 4, 'Y')))
        sc.frame_set(f_free); p0 = meat.location.copy(); q0 = meat.rotation_quaternion.copy()
        T = (f_land - f_free) / 60.0
        if q0.dot(landQ) < 0: landQ = -landQ
        for f in range(f_free + 1, f_land + 1):
            t = (f - f_free) / 60.0; u = t / T
            p = p0.lerp(landL, u); p.z = p0.z + (landL.z - p0.z) * u * u
            key(f, p, q0.slerp(landQ, ease(u)))
    r1L, r1Q = rest_at(gl, yaw1)
    key(170, r1L, r1Q); key(205, r1L, r1Q)
    l2, q2 = r1L.copy(), r1Q.copy()
    bite(212, 244, 256, 270, r1L, r1Q, l2, q2)
    key(315, l2, q2)
    l3, q3 = rest_at(gl + FWD * 0.010 - SIDE * 0.008, yaw1 - R_(18))
    bite(322, 348, 360, 374, l2, q2, l3, q3)
    key(424, l3, q3)
    key_windows(meat, [(170, 425)]); key_windows(bowl, [(170, 425)]); key_windows(stand, [(170, 425)])
    def hc(f): return DEF("head", f) @ HEAD_C
    mid = hc(240).lerp(gl, 0.55)
    K2 = 1.35; L2 = UP * 0.04                                          # v103 eagle is bigger: pull back, lift (head in frame)
    def c2(f, off, tg): cam_key(f, tg + off * K2 + L2, tg + L2, 45, 10)
    adam = ob("Adam"); sc.frame_set(200)
    AP = [adam.matrix_world @ v.co for v in list(adam.data.vertices)[::25]]
    az = max(p.z for p in AP)
    ac = Vector((sum(p.x for p in AP) / len(AP), sum(p.y for p in AP) / len(AP), az - 0.30))      # his shoulder line
    tgt2 = hc(240).lerp(gl, 0.45)
    toE = (tgt2 - ac); toE.z = 0; toE.normalize(); lat = UP.cross(toE).normalized()
    if lat.dot(FWD) < 0: lat = -lat                                    # look past the shoulder on the eagle's front side
    sh2 = ac + lat * 0.17
    cam_key(170, sh2 - toE * 0.32 + UP * 0.10 + lat * 0.05, tgt2 + UP * 0.02, 40, 6)
    cam_key(240, sh2 - toE * 0.26 + UP * 0.08 + lat * 0.07, tgt2, 45, 6)
    cam_key(299, sh2 - toE * 0.22 + UP * 0.08 + lat * 0.10, tgt2, 45, 6)
    bkf = DEF("head", 330) @ STUMP_FRONT
    BT2 = bkf - FWD * 0.035 + UP * 0.005                                # front-3/4 close-up at beak level (a head-on, looking-up
    cam_key(300, bkf + FWD * 0.24 + SIDE * 0.20, BT2, 40, 10)           # view blew the white head out against the ceiling light)
    cam_key(360, bkf + FWD * 0.22 + SIDE * 0.24 + UP * 0.01, BT2, 40, 10)
    cam_key(424, bkf + FWD * 0.24 + SIDE * 0.28 + UP * 0.03, BT2, 40, 10)
    return dict(meat=meat, bowl=bowl, grip=gl)

# ================================================================== S3: rescuers (425-514): v101 camera + cast kept
def shot3():
    for f, loc, tgt, lens, fs in S3CAM:
        if f in (425, 445, 465, 485, 505, 514):
            cam_key(f, loc, tgt, lens, fs)
    for n in ("Adam", "Mia"):
        key_windows(ob(n), [(170, 300), (425, 515)] if n == "Adam" else [(425, 515)])

if "S" in os.environ.get("V102_SKIP", ""):
    pass
S1 = shot1()
S2 = shot2()
S3 = shot3()
print("S1-S3 OK")
exec(open(os.path.join(SCRIPTS, "shots_v103.py")).read())
