"""WaterTubes v007 stage B: the acting, the tube fill, the flood, the floaters and spray, the ONE camera, the VO.
blender -b a.blend --python 02_animate.py -- <vo.mp3> <out.blend>
Built to the client's VO from the start (v006 recording, frames 1-1769). Beats (word starts, frame = 1 + round(s*60)):
 1 f1 'He filled a long tube'  2 f177 'then added more tubes'  3 f414 'Then the flood hit'  4 f529 'Water rushed through'
 5 f720 'But the tubes around his house'  6 f927 'making them far too heavy'  7 f1094 'The water hit the barrier'
 8 f1274 'When it was over'  9 f1339 'the homes nearby were wrecked'  10 f1439 'but his house was completely dry'
 11 f1560 'He used water to stop water'
One camera, no cuts. The cutaway is entered and left by a fast tilt up across the open sky (f818-845, f1074-1100); the
MAIN/CUT collection switch happens on the sky frames (f831, f1087). Nothing reads the scene clock."""
import bpy, sys, math, random, os
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(PIPE + "/hand_poses.py").read())
exec(open(HERE + "/lib_anim.py").read())
exec(open(HERE + "/lib_wt.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
VO, OUT = args[0], args[1]
random.seed(33)
LOG = []
def log(*a):
    s = " ".join(str(x) for x in a); LOG.append(s); print("LOG", s)
O = bpy.data.objects
X0 = Vector((300.0, 0.0, 0.0))
SW_IN, SW_OUT = 831, 1087           # MAIN -> CUT and CUT -> MAIN (sky frames inside the tilt)
def kf(obj, path, f, val, interp=None):
    setattr(obj, path, val) if not isinstance(val, tuple) else setattr(obj, path, val)
    obj.keyframe_insert(path, frame=f)

# ================================================================== the fill (TubeCtl), valve rides the tube top
PTS, PERIM = ring_points(0.1)
TC = O["TubeCtl"]
for f, A, B in fill_keys(PERIM):
    TC.location = (A, B, 0.0); TC.keyframe_insert("location", frame=f)
def fcv(obj, path, idx):
    for fc in iter_fcurves(obj.animation_data.action):
        if fc.data_path == path and fc.array_index == idx: return fc
A_fc = fcv(TC, "location", 0)
def fill_at(s, f):
    A = A_fc.evaluate(f); u = max(0.0, min(1.0, (A - s) / FILL_RAMP)); return u * u * (3 - 2 * u)
VALVE = O["Valve"]
S_VALVE = 0.35
zg_valve = VALVE.location.z - 0.03
GB = None
def bvh_eval(obj):
    upd(); dg = bpy.context.evaluated_depsgraph_get(); e = obj.evaluated_get(dg); me = e.to_mesh(); Mw = obj.matrix_world
    b = BVHTree.FromPolygons([Mw @ v.co for v in me.vertices], [p.vertices[:] for p in me.polygons]); e.to_mesh_clear(); return b
def tube_top(x, y, f):
    fs(f); b = bvh_eval(O["TubeRing"]); h = b.ray_cast(Vector((x, y, 3.0)), Vector((0, 0, -1)), 6.0)
    return (h[0], h[1]) if h[0] is not None else (None, None)
vx, vy = VALVE.location.x, VALVE.location.y
for f in list(range(1, 200, 3)) + [200]:
    p, n = tube_top(vx, vy, f)
    VALVE.location = (vx, vy, (p.z if p else 0.03) + 0.024); VALVE.keyframe_insert("location", frame=f)
set_interp(VALVE, 'LINEAR')

# ================================================================== the flood (FloodCtl: x = front, y = flow phase, z = level)
FC, FC2, CLK = O["FloodCtl"], O["FloodCtl2"], O["ClockCtl"]
FRONT = [(1, 140.0), (400, 72.0), (440, 52.0), (470, 44.0), (528, 36.0), (600, 30.0), (660, 25.0), (720, 20.0), (780, 17.6), (818, 16.7),
         (1060, 14.6), (1087, 13.6), (1100, 12.0), (1118, 9.0), (1180, 0.0), (1232, -10.5), (1280, -18.0), (1400, -62.0),
         (1500, -120.0), (END, -200.0)]
LEVEL = [(1, 0.30), (528, 0.40), (700, 0.50), (1118, 0.56), (1284, 0.56), (1294, 0.45), (1316, 0.0), (1326, -0.10), (END, -0.10)]
fF = pchip(FRONT); fL = pchip(LEVEL)
for f in list(range(1, END + 1, 4)) + [END]:
    FC.location = (fF(f), 1.8 * (f - 1) / 60.0, fL(f)); FC.keyframe_insert("location", frame=f)
set_interp(FC, 'LINEAR')
CREST = pchip([(1, 0.34), (720, 0.30), (1118, 0.30), (1200, 0.18), (1284, 0.06), (1320, 0.0), (END, 0.0)])
PILE = pchip([(1, 0.0), (1110, 0.0), (1124, 0.32), (1180, 0.16), (1284, 0.10), (1326, 0.0), (END, 0.0)])
FOAM = pchip([(1, 0.0), (1112, 0.0), (1128, 1.0), (1284, 0.7), (1326, 0.0), (END, 0.0)])
for f in list(range(1, END + 1, 4)) + [END]:
    FC2.location = (CREST(f), PILE(f), FOAM(f)); FC2.keyframe_insert("location", frame=f)
set_interp(FC2, 'LINEAR')
CLK.location = (1.0, 0, 0); CLK.keyframe_insert("location", index=0, frame=1)
CLK.location = (float(END), 0, 0); CLK.keyframe_insert("location", index=0, frame=END)
set_interp(CLK, 'LINEAR')
def front_frame(x, y):
    """first frame the flood front reaches (x, y)"""
    for f in range(1, END + 1):
        if x - front_eff(fF(f), y) > 0.8: return f
    return 99999
def water_z(x, y, f):
    F = fF(f); d = x - front_eff(F, y); u = max(0.0, min(1.0, d / 3.0)); a = u * u * (3 - 2 * u)
    crest = CREST(f) * math.exp(-((d - 1.6) / 1.3) ** 2)
    return a * (fL(f) + crest) + (1 - a) * (-0.7), a
log("front reaches east house wall f", front_frame(29.7, 0.0), "ring east face f", front_frame(RC.x + RH.x + TUBE_HW, 0.0),
    "ring west f", front_frame(RC.x - RH.x - TUBE_HW, 0.0))

HC = O["HouseCtl"]
fh = front_frame(29.7, 0.0)
for f, pp, ff in ((1, 0.0, 0.0), (fh - 6, 0.0, 0.0), (fh + 6, 0.30, 0.6), (fh + 90, 0.25, 0.6), (760, 0.15, 0.5), (1290, 0.15, 0.6), (1320, 0.0, 0.0), (END, 0.0, 0.0)):
    HC.location = (pp, ff, 0.0); HC.keyframe_insert("location", frame=max(1, f))
# spray impact frames from the front
for name in ("SprayHouse", "SprayRing"):
    me = O[name].data; t0 = me.attributes["t0"]
    for i, v in enumerate(me.vertices):
        jit = t0.data[i].value - 9000.0
        t0.data[i].value = front_frame(v.co.x + (0.6 if name == "SprayRing" else 0.4), v.co.y) + jit
log("spray t0 set")

# mud after the flood (MudMask group value)
mud = bpy.data.node_groups["MudMask"].nodes["MudAmt"].outputs[0]
for f, v in ((1, 0.0), (1286, 0.0), (1320, 1.0), (END, 1.0)):
    mud.default_value = v; mud.keyframe_insert("default_value", frame=f)

# ================================================================== ground + floaters
GROUND = [o for o in O if o.type == 'MESH' and o.name.startswith(("Ground", "Street", "Kerb", "Sidewalk", "Drive", "LawnPatch"))]
def bvh_many(objs):
    vs, fcs = [], []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        e = o.evaluated_get(dg); me = e.to_mesh(); b0 = len(vs)
        vs += [o.matrix_world @ v.co for v in me.vertices]; fcs += [[b0 + i for i in p.vertices] for p in me.polygons]; e.to_mesh_clear()
    return BVHTree.FromPolygons(vs, fcs)
fs(1); GBV = bvh_many(GROUND)
def gz(x, y):
    h = GBV.ray_cast(Vector((x, y, 5.0)), Vector((0, 0, -1)), 20.0); return h[0].z if h[0] is not None else 0.0

def float_sim(obj, draft, vel, yclamp=None, spin=0.0, bob=0.03, stop_frame=1330, seed=1, base_rot=None):
    rnd = random.Random(seed)
    obj.rotation_mode = 'XYZ'
    p = obj.location.copy(); rz0 = obj.rotation_euler.z; rz = rz0
    zg0 = gz(p.x, p.y); p.z = zg0
    rest_dz = obj.location.z - zg0 if obj.location.z - zg0 < 0.2 else 0.0
    afloat = False; ph = rnd.uniform(0, 6.28)
    for f in range(1, END + 1, 2):
        wz, a = water_z(p.x, p.y, f)
        L = fL(f)
        zg = gz(p.x, p.y)
        if a > 0.6 and wz - draft > zg and f < stop_frame:
            afloat = True
            k = min(1.0, max(0.0, (L - 0.15) / 0.3))
            p.x += vel.x * k * 2 / 60.0; p.y += vel.y * k * 2 / 60.0
            if yclamp: p.y = max(yclamp[0], min(yclamp[1], p.y))
            rz += spin * k * 2 / 60.0
            z = wz - draft + bob * math.sin(f * 0.11 + ph)
        else:
            z = zg + rest_dz
        obj.location = (p.x, p.y, max(z, zg + rest_dz)); obj.rotation_euler.z = rz
        obj.rotation_euler.x = (base_rot[0] if base_rot else obj.rotation_euler.x) + (0.05 * math.sin(f * 0.07 + ph) if afloat and f < stop_frame else 0.0)
        obj.keyframe_insert("location", frame=f); obj.keyframe_insert("rotation_euler", frame=f)
    set_interp(obj, 'LINEAR')
    return p
for i, (bn, v) in enumerate((("Bin_1", Vector((-1.6, -0.25, 0))), ("Bin_3", Vector((-1.9, 0.35, 0))), ("Bin_0", Vector((-1.7, 0.4, 0))))):
    end = float_sim(O[bn], 0.55, v, yclamp=(-21.0, -12.2), spin=0.4, seed=i + 1)
    log("bin", bn, "ends", tuple(round(x, 2) for x in end))
for i in range(12):
    pl = O["Plank_%d" % i]
    pl.location = (24.0 + (i % 6) * 1.0, -7.4 + (i // 6) * 1.1 + (i % 3) * 0.3, gz(24.0 + (i % 6), -7.0) + 0.02 + 0.03 * (i % 2))
    pl.rotation_euler = (0, 0, math.radians(8 * i))
    end = float_sim(pl, 0.01, Vector((-0.55 - 0.05 * i, -0.35 if i % 2 else -0.15, 0)), yclamp=(-10.5, -4.0), spin=0.3 * (1 if i % 2 else -1), seed=10 + i)
car = O["FloatCar"]
end = float_sim(car, 0.30, Vector((-0.55, 0.12, 0)), yclamp=(-18.6, -13.4), spin=0.12, bob=0.01, seed=20)
log("car ends", tuple(round(x, 2) for x in end))
# fence between the lots: pushed over (toward the west) when the water reaches it
for i in ():
    fe = O["Fence_%d" % i]; fe.rotation_mode = 'XYZ'
    f0 = front_frame(fe.location.x + 0.3, fe.location.y + 1.5)
    fe.rotation_euler = (0, 0, 0); fe.keyframe_insert("rotation_euler", frame=max(2, f0 + 2 + i * 3))
    fe.rotation_euler = (0, math.radians(-12), 0); fe.keyframe_insert("rotation_euler", frame=f0 + 14 + i * 3)
    fe.rotation_euler = (0, math.radians(-84), 0); fe.keyframe_insert("rotation_euler", frame=f0 + 34 + i * 3)
    log("fence", i, "falls at", f0)
# the wet sofa on the neighbour's lawn appears while the camera is on the far side of the ring (see review) and rests on the ground
so = O["WetSofa"]; upd()
bbz = min((so.matrix_world @ Vector(c)).z for c in so.bound_box); so.location.z += gz(so.location.x, so.location.y) - bbz + 0.005
log("sofa base z", round(bbz, 3), "->", round(so.location.z, 3))


# ================================================================== people: rigs, limits
def setup_rig(rig):
    CT_ = make_human_ctrl(rig)
    add_hand_limits(rig)
    for pb in rig.pose.bones: pb.rotation_mode = 'QUATERNION'
    for s in "LR":
        lo = rig.pose.bones["lowerarm01." + s]; lo.use_ik_limit_x = True; lo.ik_min_x = math.radians(-40); lo.ik_max_x = math.radians(145)
    return CT_, Human(CT_)
HR, NR = O["Hero"], O["Neighbour"]
HCT, HH = setup_rig(HR); NCT, NH = setup_rig(NR)
HCL = O["Hero.clothes"]; NCL = O["Neighbour.clothes"]; HBODY = O["Hero.body"]; NBODY = O["Neighbour.body"]
HPOS = Vector((5.6, -7.70)); NPOS = Vector((19.4, -7.0))

class Actor:
    def __init__(s_, rig, CT_, H_, cl, body, pos):
        s_.rig, s_.CT, s_.H, s_.cl, s_.body, s_.pos = rig, CT_, H_, cl, body, pos; s_._hs = None
    def key_pole(s_, side, f, target, kind="elbow"):
        n = ("Pole_elbow." if kind == "elbow" else "Pole_knee.") + side; pb = s_.CT.PB[n]
        pb.location = s_.CT.rest(n).to_3x3().inverted() @ (Vector(target) - s_.CT.BN[n].head_local)
        pb.keyframe_insert("location", frame=f, group=n)
    def stand(s_, f, flex=2.0, side=0.0, dz=0.0):
        zg_ = gz(s_.pos.x, s_.pos.y)
        s_.H.key_root(f, Vector((s_.pos.x, s_.pos.y, zg_ + s_.H.root_head.z - 0.012 + dz)), yaw=0.0, flex=flex, side=side)
        for sd, sg in (("L", 1), ("R", -1)):
            a_ = s_.CT.BN["foot." + sd].head_local
            tgt = Vector((s_.pos.x + sg * 0.12, s_.pos.y, a_.z + gz(s_.pos.x + sg * 0.12, s_.pos.y)))
            M = Matrix.Translation(tgt) @ Matrix.Translation(-a_) @ s_.CT.rest("IK_foot." + sd)
            s_.CT.key_world("IK_foot." + sd, f, M)
            s_.key_pole(sd, f, tgt + Vector((sg * 0.05, -0.8, 0.45)), kind="knee")
    def spine(s_, f, flex=0.0, twist=0.0, side=0.0):
        for n, w in Human.SPINE_W.items():
            s_.CT.key_rot(n, f, [("X", flex * w), ("Y", side * w), ("Z", twist * w)])
    def head_signs(s_):
        if s_._hs: return s_._hs
        pb = s_.rig.pose.bones["head"]; q0 = pb.rotation_quaternion.copy(); upd()
        e0 = Wh(s_.rig, "eye.L"); out = {}
        for ax, i in (("X", 0), ("Z", 2)):
            pb.rotation_quaternion = Quaternion(Vector([1 if k == i else 0 for k in range(3)]), math.radians(10)); upd()
            out[ax] = Wh(s_.rig, "eye.L") - e0; pb.rotation_quaternion = q0; upd()
        s_._hs = (1 if out["X"].z < 0 else -1, 1 if out["Z"].x > 0 else -1)
        return s_._hs
    def head(s_, f, yaw, pitch, roll=0.0):
        """yaw +: toward his own left (+X, east); pitch +: look down"""
        sx, sz = s_.head_signs()
        for n, w in (("neck01", 0.25), ("neck02", 0.25), ("neck03", 0.2), ("head", 0.3)):
            s_.CT.key_rot(n, f, [("X", sx * pitch * w), ("Y", roll * w), ("Z", sz * yaw * w)])
    def hang(s_, side, f, fwd=0.06, drop=0.50, out_extra=0.0, pose="relaxed"):
        sx = 1 if side == "L" else -1
        fs(f); sh = Wh(s_.rig, "upperarm01." + side)
        z = sh.z - drop; y = sh.y - fwd
        hit = ray_surface([s_.cl, s_.body], (sh.x + sx * 0.8, y, z), (-sx, 0, 0))
        surf_x = hit[0].x if hit else sh.x + sx * 0.05
        wrist = Vector((surf_x + sx * (0.025 + out_extra), y, z))
        d = Vector((sx * 0.08, -0.25, -1.0)).normalized(); n = Vector((-sx, 0.0, 0.0))
        s_.H.key_hand(side, f, wrist, d, n, pole=sh + Vector((sx * 0.12, 0.50, -0.30)))
        apply_pose(s_.rig, side, pose, f)
def ray_surface(objs, origin, direction):
    best = None
    for o in objs:
        h = bvh_eval(o).ray_cast(Vector(origin), Vector(direction).normalized(), 5.0)
        if h[0] is not None and (best is None or h[3] < best[3]): best = h
    return best
HERO = Actor(HR, HCT, HH, HCL, HBODY, HPOS); NEI = Actor(NR, NCT, NH, NCL, NBODY, NPOS)

# ================================================================== HERO acting (feet planted on his lawn the whole film)
# body: lean over the tube to test it with his right palm (f96-150), then upright; flinch back at the impact (1118)
STAND = [(1, 2.0, 0.0, 0.0), (60, 2.5, 0.5, 0.0), (96, 3.0, -0.6, 0.0), (120, 6.0, -1.0, -0.01), (150, 5.0, -1.0, -0.01),
         (172, 4.0, -0.5, 0.0), (260, 2.0, 0.6, 0.0), (414, 2.0, 0.0, 0.0), (450, -1.5, 0.6, 0.0), (720, 1.0, 0.8, 0.0),
         (1100, 2.0, 0.6, 0.0), (1118, 2.0, 0.6, 0.0), (1128, -6.0, 1.0, 0.0), (1170, -2.0, 0.6, 0.0), (1273, 1.0, 0.0, 0.0),
         (1460, 4.0, 0.0, -0.004), (1500, 1.0, 0.0, 0.0), (1600, -1.5, 0.0, 0.0), (END, -1.0, 0.0, 0.0)]
for f, fl_, sd, dz in STAND: HERO.stand(f, flex=fl_, side=sd, dz=dz)
def h_breath(f):
    per = 230 if f < 414 else (120 if f < 1300 else 210); amp = 1.0 if (f < 414 or f > 1300) else 1.5
    return amp * math.sin(2 * math.pi * f / per)
SFLEX = pchip([(1, 2.0), (96, 3.0), (120, 7.0), (150, 6.0), (172, 2.0), (414, 2.0), (450, -1.0), (1118, 1.0), (1128, -5.0),
               (1180, 0.0), (1440, 2.0), (1470, 8.0), (1500, 1.0), (END, 0.0)])
STWIST = pchip([(1, 4.0), (60, -6.0), (96, -4.0), (172, -6.0), (230, -12.0), (330, 6.0), (414, 4.0), (450, 16.0), (720, 16.0),
                (1100, 14.0), (1118, 14.0), (1180, 4.0), (1232, -8.0), (1300, 0.0), (1440, 6.0), (1520, -6.0), (1600, 4.0), (END, 2.0)])
for f in list(range(1, END + 1, 20)) + [END]:
    HERO.spine(f, flex=SFLEX(f) + h_breath(f), twist=STWIST(f))
# head: watches the valve, follows the fill west, looks up along the ring, snaps east at the flood, tracks the water around,
# looks down at his dry lawn, then up to the rising camera
HEADK = [(1, 18, 22), (40, 22, 26), (80, -10, 26), (112, -16, 18), (124, -16, 30), (136, -16, 16), (150, -20, 22), (172, -30, 12), (230, -46, -2), (300, -10, -10),
         (360, 20, -6), (414, 26, -4), (440, 52, -4), (470, 58, -6), (600, 56, -3), (720, 50, -2), (800, 44, 0), (1100, 46, 2),
         (1118, 40, -2), (1140, 30, 0), (1180, 6, 4), (1232, -26, 6), (1273, -12, 2), (1320, 18, 0), (1380, 34, -2),
         (1439, 20, 4), (1470, -6, 30), (1500, 10, 22), (1530, 6, 2), (1600, 8, -10), (1680, 6, -16), (END, 4, -18)]
hy = pchip([(f, y) for f, y, p in HEADK]); hp = pchip([(f, p) for f, y, p in HEADK])
for f in list(range(1, END + 1, 4)) + [END]:
    HERO.head(f, hy(f), hp(f))
FACE = [(1, 0.10, 0.1, 0.0, 0.0), (120, 0.25, 0.2, 0.0, 0.1), (172, 0.30, 0.2, 0.0, 0.1), (414, 0.15, 0.0, 0.0, 0.0),
        (440, -0.10, 0.9, 0.30, 0.0), (520, -0.15, 0.8, 0.15, 0.0), (720, -0.20, -0.4, 0.05, 0.2), (1100, -0.20, -0.4, 0.05, 0.2),
        (1118, -0.25, 0.9, 0.35, 0.0), (1180, -0.10, 0.6, 0.15, 0.0), (1273, 0.0, 0.3, 0.05, 0.0), (1439, 0.05, 0.2, 0.0, 0.0),
        (1480, 0.15, 0.6, 0.20, 0.0), (1510, 0.55, 0.4, 0.05, 0.1), (1560, 0.85, 0.3, 0.05, 0.15), (1625, 0.95, 0.6, 0.25, 0.2), (END, 0.9, 0.5, 0.15, 0.2)]
for f, sm, br, jw, sq in FACE: key_face(HR, f, smile=sm, brow=br, jaw=jw, squint=sq)
blinks(HR, [30, 190, 330, 520, 760, 1240, 1300, 1420, 1545, 1700])
saccades(HCT, 1, END, every=38, amp=(1.5, 2.5), seed=4)

# arms: both hang relaxed; the right palm goes flat on the full tube (inner top) f120-150 to test it
def hang_both(act, frames, seed=1):
    rnd = random.Random(seed)
    for f in frames:
        for sd in "LR":
            act.hang(sd, f, fwd=0.09 + rnd.uniform(-0.015, 0.015), drop=0.50 + rnd.uniform(-0.01, 0.01))
def arm_key(act, side, f, rel, d, n, pose, pole_rel):
    sx = 1 if side == "L" else -1
    fs(f); sh = Wh(act.rig, "upperarm01." + side)
    R = lambda v: Vector((v[0] * sx, v[1], v[2]))
    act.H.key_hand(side, f, sh + R(rel), R(d).normalized(), R(n).normalized(), pole=sh + R(pole_rel))
    apply_pose(act.rig, side, pose, f)
GEST = {   # rel wrist from shoulder (x mirrored per side), finger dir, palm normal, pose, elbow pole
    "surprise": ((0.20, -0.32, -0.24), (0.1, -0.25, 1.0), (0.0, -1.0, 0.0), "open_alarm", (0.40, 0.10, -0.35)),
    "point":    ((0.28, -0.44, -0.30), (0.35, -0.75, -0.55), (0.0, 0.3, -1.0), "point", (0.45, 0.25, -0.20)),
    "present":  ((0.25, -0.32, -0.42), (0.55, -0.70, -0.15), (0.0, 0.0, 1.0), "relaxed", (0.40, 0.30, -0.35)),
    "fist_up":  ((0.22, -0.12, 0.40), (0.10, -0.05, 1.0), (-1.0, 0.0, 0.0), "power_fist", (0.50, 0.15, -0.10)),
    "fist_mid": ((0.24, -0.16, 0.26), (0.10, -0.10, 1.0), (-1.0, 0.0, 0.0), "power_fist", (0.50, 0.15, -0.15)),
    "dismay":   ((0.15, -0.27, -0.40), (0.20, -0.85, 0.10), (0.0, 0.0, 1.0), "relaxed", (0.30, 0.30, -0.35)),
}
def schedule(act, side, plan):
    for f, kind in plan:
        if kind == "hang": act.hang(side, f, fwd=0.09, drop=0.48)
        else: arm_key(act, side, f, *GEST[kind])
BASE = [(1, "hang"), (50, "hang"), (96, "hang"), (172, "hang"), (230, "hang"), (320, "hang"), (420, "hang"),
        (442, "surprise"), (505, "surprise"), (545, "hang"), (600, "hang"), (720, "hang"), (900, "hang"), (1100, "hang"),
        (1114, "hang"), (1128, "surprise"), (1165, "surprise"), (1200, "hang"), (1273, "hang"), (1380, "hang"), (1470, "hang"),
        (1495, "present"), (1540, "present"), (1572, "hang"), (1600, "hang"), (1622, "fist_up"), (1645, "fist_mid"),
        (1665, "fist_up"), (1690, "fist_mid"), (1712, "fist_up"), (1745, "fist_up"), (END, "fist_up")]
schedule(HERO, "L", BASE)
RPLAN = [k for k in BASE if not (720 <= k[0] <= 900)] + [(722, "hang"), (742, "point"), (790, "point"), (815, "hang"), (900, "hang")]
schedule(HERO, "R", sorted(RPLAN))
# (blocking pass: a palm-on-tube test failed the reach audit -- wrist 42 mm short, fingers into the vinyl -- so it was
#  re-staged without any hand contact: he watches the fill, nods, and both hands hang relaxed; LESSONS rule 15)
# ================================================================== NEIGHBOUR acting (only seen after the flood, on her muddy lawn)
for f, fl_, sd in ((1, 2.0, 0.0), (1300, 6.0, 0.4), (1380, 9.0, -0.4), (1439, 7.0, 0.0), (END, 7.0, 0.0)):
    NEI.stand(f, flex=fl_, side=sd)
for f in list(range(1, END + 1, 20)) + [END]:
    NEI.spine(f, flex=6.0 + 1.2 * math.sin(2 * math.pi * f / 150), twist=pchip([(1, 0), (1300, -14), (1360, -12), (1400, 14), (1440, 6), (END, 0)])(f))
NHEAD = [(1, 0, 10), (1300, -20, 8), (1340, -40, 4), (1352, -18, 6), (1362, -38, 6), (1374, -16, 8), (1392, 30, 16), (1410, 44, 22), (1428, 20, 10), (1446, 4, 6), (END, 0, 8)]
hy2 = pchip([(f, y) for f, y, p in NHEAD]); hp2 = pchip([(f, p) for f, y, p in NHEAD])
for f in list(range(1, END + 1, 4)) + [END]:
    NEI.head(f, hy2(f), hp2(f))
for f, sm, br, jw, sq in ((1, -0.3, -0.6, 0.05, 0.2), (1340, -0.4, -0.7, 0.10, 0.2), (1400, -0.35, -0.8, 0.15, 0.3), (END, -0.3, -0.6, 0.05, 0.2)):
    key_face(NR, f, smile=sm, brow=br, jaw=jw, squint=sq)
blinks(NR, [1310, 1395, 1500])
saccades(NCT, 1250, END, every=30, amp=(1.5, 2.5), seed=7)
NPLAN = [(1, "hang"), (1300, "hang"), (1352, "hang"), (1374, "dismay"), (1410, "dismay"), (1470, "dismay"), (END, "dismay")]
for sd in "LR":
    for f, kind in NPLAN:
        if kind == "hang": NEI.hang(sd, f, fwd=0.06)
        else: arm_key(NEI, sd, f, *GEST[kind])


# ================================================================== the ONE camera
CAM = O["CAM_Film"]; CAM.rotation_mode = 'QUATERNION'; cd = CAM.data
def look_q(p, a, up=Vector((0, 0, 1))):
    d = (a - p).normalized(); return d.to_track_quat('-Z', 'Y')
def sky(p, toward, pitch=74):
    d = (Vector(toward) - Vector(p)); d.z = 0; d.normalize()
    return Vector(p) + (d * math.cos(math.radians(pitch)) + Vector((0, 0, math.sin(math.radians(pitch))))) * 10.0
V3 = lambda *x: Vector(x)
P1 = [  # MAIN part 1: (frame, position, target, lens)
    (1, V3(6.60, -12.80, 1.40), V3(5.35, -8.10, 0.95), 30), (60, V3(5.30, -12.35, 1.55), V3(4.65, -8.10, 0.95), 30), (110, V3(4.65, -12.10, 1.48), V3(4.45, -8.05, 0.98), 30),
    (160, V3(4.25, -12.30, 1.70), V3(4.30, -7.90, 1.00), 29), (205, V3(4.6, -12.9, 2.3), V3(3.9, -7.0, 0.9), 28),
    (230, V3(6.80, -14.20, 3.60), V3(2.80, -3.80, 0.70), 27), (320, V3(13.0, -18.6, 7.6), V3(0.8, -0.6, 0.0), 24),
    (405, V3(17.0, -21.2, 10.0), V3(0.2, 0.8, 0.0), 24), (470, V3(23.0, -20.6, 5.6), V3(42.0, -14.0, 0.4), 27),
    (528, V3(23.6, -18.2, 4.0), V3(33.0, -8.0, 0.4), 27), (565, V3(22.0, -16.2, 3.6), V3(29.0, -4.5, 0.4), 26), (605, V3(21.4, -15.6, 3.4), V3(27.6, -4.5, 0.4), 26),
    (650, V3(20.6, -15.0, 3.2), V3(25.6, -5.0, 0.45), 26), (690, V3(19.6, -14.4, 3.0), V3(23.6, -5.5, 0.5), 27), (712, V3(18.6, -14.0, 2.9), V3(22.4, -6.0, 0.5), 27),
    (738, V3(13.2, -12.5, 2.2), V3(8.0, -8.3, 1.0), 30),
    (760, V3(10.2, -11.4, 1.80), V3(5.8, -8.0, 1.20), 34), (805, V3(9.4, -10.95, 1.75), V3(5.7, -7.9, 1.30), 36),
    (826, V3(9.28, -10.88, 1.76), V3(5.7, -7.9, 1.50), 36), (SW_IN, V3(9.25, -10.85, 1.80), sky((9.25, -10.85, 1.8), (5.0, -8.3, 1.8), 62), 36)]
CX = X0.x
P2 = [  # CUT
    (SW_IN, V3(CX - 0.40, -3.25, 0.95), sky((CX - 0.40, -3.25, 0.95), (CX, 0.4, 0.95), 62), 31), (837, V3(CX - 0.38, -3.10, 0.80), V3(CX - 0.05, 0.40, 0.62), 30),
    (845, V3(CX - 0.35, -3.00, 0.74), V3(CX - 0.02, 0.40, 0.42), 30), (926, V3(CX + 0.40, -2.70, 0.76), V3(CX + 0.02, 0.40, 0.44), 30),
    (990, V3(CX - 0.70, -2.60, 0.88), V3(CX - 0.25, 0.40, 0.46), 30), (1060, V3(CX - 0.25, -2.30, 0.80), V3(CX - 0.05, 0.40, 0.46), 30),
    (1081, V3(CX - 0.22, -2.25, 0.80), V3(CX - 0.05, 0.40, 0.70), 30), (SW_OUT, V3(CX - 0.20, -2.20, 1.05), sky((CX - 0.2, -2.2, 1.05), (CX - 4, 1.0, 1.05), 62), 30)]
P3 = [  # MAIN part 2
    (SW_OUT, V3(14.9, -15.8, 3.50), sky((14.9, -15.8, 3.5), (8.5, -7.5, 3.5), 62), 26), (1093, V3(14.75, -15.7, 3.4), V3(8.6, -7.4, 1.4), 26),
    (1100, V3(14.6, -15.6, 3.30), V3(8.6, -7.4, 0.55), 26), (1150, V3(13.8, -16.6, 3.9), V3(6.8, -6.6, 0.45), 26),
    (1232, V3(10.6, -20.2, 7.0), V3(2.4, -3.2, 0.3), 25), (1273, V3(11.4, -20.6, 7.0), V3(3.4, -3.0, 0.3), 25), (1305, V3(12.2, -20.0, 6.2), V3(5.0, -3.0, 0.3), 26), (1345, V3(16.6, -11.8, 2.1), V3(20.0, -6.6, 1.15), 32), (1395, V3(19.8, -12.0, 1.9), V3(20.6, -6.8, 1.25), 34), (1432, V3(22.6, -11.2, 1.85), V3(20.6, -6.9, 1.30), 35), (1456, V3(12.0, -14.2, 3.3), V3(6.5, -8.0, 1.1), 32),
    (1480, V3(7.70, -11.40, 2.45), V3(5.6, -7.8, 1.30), 35), (1559, V3(7.10, -10.70, 2.30), V3(5.6, -7.8, 1.45), 38),
    (1650, V3(9.8, -15.6, 4.8), V3(4.0, -5.0, 0.8), 28), (1710, V3(12.0, -18.6, 7.4), V3(2.8, -2.8, 0.5), 26), (END + 80, V3(16.5, -23.5, 12.0), V3(1.2, -0.4, 0.2), 24)]
CAMK = {}
for seg in (P1, P2, P3):
    fr0, fr1 = seg[0][0], min(seg[-1][0], END)
    comp = [pchip([(k[0], k[1][i]) for k in seg]) for i in range(3)]
    tcomp = [pchip([(k[0], k[2][i]) for k in seg]) for i in range(3)]
    lc = pchip([(k[0], k[3]) for k in seg])
    for f in range(fr0, fr1 + 1):
        if seg is not P1 and f == fr0: continue        # the switch frame belongs to the next segment
        if seg is P1 and f == fr1: continue
        p = Vector([c(f) for c in comp]); a_ = Vector([c(f) for c in tcomp])
        CAMK[f] = (p, look_q(p, a_), lc(f))
CAMK[SW_IN] = (P2[0][1], look_q(P2[0][1], P2[0][2]), P2[0][3])
CAMK[SW_OUT] = (P3[0][1], look_q(P3[0][1], P3[0][2]), P3[0][3])
prev = None
for f in range(1, END + 1):
    p, q, ln = CAMK[f]
    if prev is not None and prev.dot(q) < 0: q = -q
    prev = q
    CAM.location = p; CAM.rotation_quaternion = q; cd.lens = ln
    CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f); cd.keyframe_insert("lens", frame=f)
set_interp(CAM, 'LINEAR'); set_interp(cd, 'LINEAR')
log("camera keyed", len(CAMK))

# ================================================================== set switch MAIN <-> CUT (both flags, on sky frames)
OWN_VIS = {}
def own(o, events): OWN_VIS[o.name] = events
own(O["WetSofa"], [(1, False), (1180, True)])
for o in [NR] + list(NR.children): own(o, [(1, False), (1250, True)])
def vis_at(o, f, in_main):
    v = (f < SW_IN or f >= SW_OUT) if in_main else (SW_IN <= f < SW_OUT)
    ev = OWN_VIS.get(o.name)
    if ev:
        cur = True
        for fe, sh in ev:
            if f >= fe: cur = sh
        v = v and cur
    return v
skip = set(bpy.data.collections["GrassClumps"].all_objects)
nkeyed = 0
for cname, in_main in (("MAIN", True), ("CUT", False)):
    for o in list(bpy.data.collections[cname].all_objects):
        if o is None or o in skip: continue
        frames = sorted({1, SW_IN, SW_OUT} | {fe for fe, _ in OWN_VIS.get(o.name, [])})
        for f in frames:
            v = vis_at(o, f, in_main)
            o.hide_render = not v; o.hide_viewport = not v
            o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)
        set_interp(o, 'CONSTANT', "hide"); nkeyed += 1
log("visibility keyed on", nkeyed, "objects")
# the cutaway arrows: the water's weight presses down (white, 900-1040); the flood's push comes from the street side (990-1074)
for i in range(3):
    w_ = O["CUT_ArrowWeight_%d" % i]; z0 = w_.location.z
    for f, z, s in ((SW_IN, 2.2, 0.001), (880 + i * 6, 2.2, 0.001), (898 + i * 6, 1.9, 1.0), (930 + i * 6, 1.40, 1.0),
                    (950 + i * 6, 1.43, 1.0), (975 + i * 6, 1.40, 1.0), (1000 + i * 6, 1.43, 1.0), (1040, 1.40, 1.0)):
        w_.location.z = z; w_.scale = (s, s, s); w_.keyframe_insert("location", frame=f); w_.keyframe_insert("scale", frame=f)
    p_ = O["CUT_ArrowPush_%d" % i]
    x_stop = CX - TUBE_HW - 0.62 - 0.04 - (0.06 if i == 1 else 0.0)
    for f, x, s in ((SW_IN, CX - 2.6, 0.001), (972 + i * 5, CX - 2.6, 0.001), (990 + i * 5, CX - 2.0, 1.0), (1012 + i * 5, x_stop, 1.0),
                    (1020 + i * 5, x_stop - 0.10, 1.0), (1032 + i * 5, x_stop, 1.0), (1044 + i * 5, x_stop - 0.08, 1.0), (1056 + i * 5, x_stop, 1.0)):
        p_.location.x = x; p_.scale = (s, s, s); p_.keyframe_insert("location", frame=f); p_.keyframe_insert("scale", frame=f)
cf = O["CUT_Flood"]
for f, top in ((SW_IN, -0.12), (968, -0.12), (1000, 0.30), (1030, 0.52), (1050, 0.56), (SW_OUT, 0.56)):
    cf.location.z = top - 0.5; cf.keyframe_insert("location", index=2, frame=f)
# the water inside the cut tube shimmers (keyed mapping offset)
mp = bpy.data.materials["M_TubeWater"].node_tree.nodes["WaterFlow"]
for f, v in ((SW_IN, 0.0), (SW_OUT, 0.9)):
    mp.inputs["Location"].default_value = (v * 0.3, 0.0, v); mp.inputs["Location"].keyframe_insert("default_value", frame=f)

# ================================================================== VO strip
sc.sequence_editor_create()
se = sc.sequence_editor
strips = se.strips if hasattr(se, "strips") else se.sequences
snd = strips.new_sound("VO", VO, 3, 1)
quat_continuity(HR); quat_continuity(NR)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
open(OUT + ".animate_log.txt", "w").write("\n".join(LOG))
print("ANIMATE OK", OUT)
