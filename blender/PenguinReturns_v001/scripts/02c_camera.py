"""PenguinReturns v001: the ONE camera (no cuts), keyed every frame from monotone (PCHIP) paths of position and aim.
blender -b b.blend --python 02c_camera.py -- <out.blend> [vo.mp3]
Level horizon (aim + world up), f/11 (no DOF blur), lens per beat. Prints a frustum check for every hidden relocation."""
import bpy, sys, math, json, os
from mathutils import Vector, Matrix
from bpy_extras.object_utils import world_to_camera_view
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
args = sys.argv[sys.argv.index("--") + 1:]
OUT = args[0]; VO = args[1] if len(args) > 1 else None
sc = bpy.context.scene; O = bpy.data.objects; END = sc.frame_end
BEAT = json.load(open(os.path.join(HERE, "beats_blocking.json")))
B = {int(b["beat"]): b["frame"] for b in BEAT}
def bf(n, k=0): return int(B[n] + k)
SWIM = [(f, Vector(p)) for f, p in json.loads(sc["SWIM"])]
sx = pchip([(f, p.x) for f, p in SWIM]); sy = pchip([(f, p.y) for f, p in SWIM]); sz = pchip([(f, p.z) for f, p in SWIM])
def swim_pos(f): return Vector((sx(f), sy(f), sz(f)))
def heading(f):
    d = swim_pos(f + 3) - swim_pos(f - 3)
    return d.normalized() if d.length > 1e-4 else Vector((0, -1, 0))

T_TOP, B_X, B_Y = sc["T_TOP"], sc["B_X"], sc["B_Y"]
P2 = Vector((B_X, B_Y, T_TOP))
CM = Vector(sc["COOLER_MIN"]); CX = Vector(sc["COOLER_MAX"]); CC = (CM + CX) / 2
V = Vector
# (frame, position, aim, lens)
K = [
    # 1 the oiled penguin on the rock: tight, already pushing in; orbit to reveal the man; crane up with the lift
    (1, V((-6.12, 1.07, 0.66)), V((-6.2, 0.15, 0.74)), 42),
    (60, V((-6.16, 0.79, 0.74)), V((-6.2, 0.15, 0.76)), 45),
    (110, V((-6.75, 1.6, 0.95)), V((-5.95, 0.23, 0.70)), 32),
    (165, V((-6.95, 1.3, 0.92)), V((-5.85, 0.19, 0.72)), 32),
    (190, V((-7.25, 0.2, 1.45)), V((-5.6, 0.2, 1.1)), 32),
    (215, V((-6.6, -0.8, 1.5)), V((-5.5, 0.25, 1.38)), 34),
    (236, V((-6.4, -0.9, 1.6)), V((-5.45, 0.25, 1.45)), 32),
    # whip up into the sky and down onto the yard table
    (244, V((-5.2, 1.6, 2.6)), V((2.0, 6.8, 12.0)), 28),
    (250, V((-1.0, 4.6, 3.8)), V((4.0, 9.5, 5.0)), 28),
    (262, V((1.6, 6.8, 3.0)), V((4.2, 10.4, 1.9)), 30),
    # 2 washing
    (bf(2, 36), V((3.4, 8.9, 2.45)), V((4.2, 10.6, 1.75)), 30),
    (bf(2, 100), V((5.0, 9.9, 2.1)), V((4.25, 10.75, 1.75)), 34),
    (bf(2, 160), V((4.95, 9.75, 2.05)), V((4.2, 10.6, 1.68)), 36),
    (bf(2, 196), V((4.95, 9.55, 1.66)), V((4.55, 10.35, 1.52)), 36),
    # 3 the cooler (logo), the fish, the snap, the flapping, then up and round to the ocean
    (bf(3, 30), V((4.95, 9.48, 1.62)), V((4.72, 10.32, 1.52)), 34),
    (bf(3, 90), V((4.85, 9.45, 2.30)), V((4.45, 10.35, 1.85)), 34),
    (bf(3, 135), V((4.55, 9.6, 2.45)), V((4.3, 10.40, 1.88)), 40),
    (bf(3, 175), V((4.5, 9.55, 2.35)), V((4.25, 10.40, 1.80)), 38),
    (bf(3, 230), V((3.95, 9.05, 1.95)), V((4.2, 10.40, 1.65)), 30),
    (bf(3, 262), V((3.8, 8.9, 2.1)), V((4.2, 10.4, 1.6)), 30),
    (bf(3, 284), V((3.6, 8.6, 2.3)), V((4.15, 10.4, 1.75)), 30),
    (bf(3, 291), V((3.4, 7.9, 3.2)), V((1.5, -25.0, 14.0)), 28),
    (bf(4, -27), V((3.0, 6.0, 3.0)), V((1.2, -25.0, 12.0)), 28),
    (bf(4, -17), V((2.6, 3.6, 2.2)), V((0.7, -2.0, 0.3)), 28),
    (bf(4, 0), V((2.2, 0.9, 0.9)), V((0.6, 0.85, 0.5)), 30),
    # 4 release at the water line (camera over the surf, looking back up the beach), the penguin follows him
    (bf(4, 14), V((1.7, -0.55, 0.85)), V((0.6, 0.95, 0.55)), 30),
    (bf(4, 70), V((1.45, -0.95, 1.25)), V((0.6, 1.05, 1.0)), 30),
    (bf(4, 130), V((1.0, -0.85, 1.05)), V((0.75, 1.3, 1.05)), 30),
    (bf(4, 170), V((0.35, -0.45, 0.42)), V((0.9, 1.5, 0.45)), 28),
    (bf(4, 230), V((0.45, 0.55, 0.8)), V((1.55, 3.0, 0.9)), 30),
    (bf(4, 275), V((1.2, 2.1, 1.05)), V((1.9, 3.8, 1.65)), 32),
    (bf(4, 300), V((1.35, 2.5, 1.2)), V((1.9, 3.8, 1.72)), 36),
    # 5 whip round to the sea; it waddles past into the surf and dives
    (bf(5, 12), V((1.0, 2.6, 1.05)), V((0.4, -2.0, 0.0)), 30),
    (bf(5, 50), V((0.85, 1.05, 0.80)), V((0.2, -1.0, 0.3)), 30),
    (bf(5, 90), V((0.95, -0.45, 0.75)), V((0.15, -1.2, 0.3)), 30),
    (bf(5, 125), V((3.6, 0.3, 1.1)), V((0.7, -0.6, 0.4)), 24),
    # 6 sunset, him alone
    (bf(6, 0), V((0.65, -0.55, 1.15)), V((1.1, 1.0, 1.45)), 34),
    (bf(6, 70), V((0.4, -0.45, 1.4)), V((1.1, 1.0, 1.65)), 38),
    (bf(6, 125), V((2.5, 0.05, 1.4)), V((1.05, 0.85, 1.55)), 34),
    (bf(6, 185), V((2.6, 0.9, 1.3)), V((1.6, 2.4, 1.4)), 30),
    (bf(6, 212), V((2.8, -0.6, 1.2)), V((2.2, 3.0, 1.5)), 28),
    # 7 months later: it bursts out of the surf, waddles to him
    (bf(7, 4), V((2.4, -3.4, 0.9)), V((2.05, 0.5, 0.6)), 30),
    (bf(7, 40), V((2.5, -2.6, 0.8)), V((2.05, 0.0, 0.55)), 30),
    (bf(7, 90), V((3.15, -0.25, 0.75)), V((2.08, 0.7, 0.55)), 30),
    (bf(7, 150), V((2.6, 0.55, 0.85)), V((2.15, 2.6, 0.95)), 30),
    (bf(7, 210), V((1.55, 1.4, 0.85)), V((2.15, 2.8, 0.85)), 30),
    # 8 back into the sea: the camera follows it through the surface
    (bf(8, 10), V((1.5, 1.5, 0.85)), V((2.15, 2.6, 0.6)), 30),
    (bf(8, 45), V((2.9, 0.9, 0.8)), V((2.05, 1.5, 0.35)), 30),
    (bf(8, 85), V((2.55, 0.45, 0.75)), V((2.05, -1.2, 0.3)), 30),
    (bf(8, 118), V((2.2, -0.2, 0.75)), V((2.05, -1.6, 0.0)), 30),
    (bf(8, 130), V((2.1, -1.0, 0.4)), V((2.05, -2.2, -0.3)), 28),
    (bf(8, 141), V((2.08, -1.65, 0.1)), V((2.05, -2.7, -0.45)), 28),
    (bf(8, 143), V((2.07, -1.85, -0.35)), V((2.05, -3.0, -0.6)), 28),
]
# 9 underwater: offsets in the penguin's heading frame (side, back, up), keyed and smoothed
UWO = [(bf(8, 150), (0.25, 1.3, 0.25), 28), (bf(9, 0), (0.9, 1.5, 0.35), 28), (bf(9, 60), (1.6, 0.4, 0.2), 30),
       (bf(9, 120), (1.0, -1.4, 0.25), 30), (bf(9, 170), (1.5, 1.4, 0.45), 28), (bf(9, 230), (1.7, 0.9, 0.5), 28),
       (bf(9, 280), (0.9, -1.6, 0.5), 30), (bf(9, 330), (1.2, 1.2, 0.5), 28), (bf(10, 10), (0.9, 1.6, 0.35), 28)]
K10 = [
    (bf(10, 26), V((2.25, -3.35, -0.25)), V((2.1, -1.9, 0.0)), 28),
    (bf(10, 36), V((2.3, -3.45, 0.55)), V((2.1, -1.85, 0.35)), 28),
    (bf(10, 90), V((2.45, -2.4, 0.65)), V((2.15, 0.2, 0.6)), 28),
    (bf(10, 160), V((2.0, -0.95, 0.70)), V((2.2, 1.2, 0.80)), 30),
    (bf(10, 215), V((2.9, -0.2, 0.85)), V((2.2, 1.3, 0.85)), 32),
    (bf(10, 265), V((3.35, 0.45, 0.85)), V((2.24, 1.35, 0.85)), 30),
    (END, V((3.45, 0.65, 0.85)), V((2.24, 1.38, 0.88)), 30),
]
def uw_cam(f):
    def comp(i): return pchip([(k[0], k[1][i]) for k in UWO])(f)
    side, back, up = comp(0), comp(1), comp(2); lens = pchip([(k[0], k[2]) for k in UWO])(f)
    h = heading(f); hz = Vector((h.x, h.y, 0)); hz = hz.normalized() if hz.length > 1e-4 else Vector((0, -1, 0))
    lft = Vector((-hz.y, hz.x, 0))
    p = swim_pos(f); return p + lft * side - h * back + Vector((0, 0, up)), p + h * 0.4, lens

fa, fb = bf(8, 146), bf(10, 26)
keys = K + [(f, *uw_cam(f)) for f in range(bf(8, 156), bf(10, 18), 6)] + K10
keys.sort(key=lambda k: k[0])
px = pchip([(k[0], k[1].x) for k in keys]); py = pchip([(k[0], k[1].y) for k in keys]); pz = pchip([(k[0], k[1].z) for k in keys])
# aim as heading/pitch angles (unwrapped) so the view turns the short way and never swings through the lens
YP = []; prev_y = None
for k in keys:
    d = k[2] - k[1]; yw = math.atan2(d.x, d.y); pt = math.atan2(d.z, d.to_2d().length)
    if prev_y is not None:
        while yw - prev_y > math.pi: yw -= 2 * math.pi
        while yw - prev_y < -math.pi: yw += 2 * math.pi
    prev_y = yw; YP.append((k[0], yw, pt))
ayaw = pchip([(f, y) for f, y, p_ in YP]); apit = pchip([(f, p_) for f, y, p_ in YP])
def aim_dir(f):
    y = ayaw(f); p_ = apit(f); return Vector((math.sin(y) * math.cos(p_), math.cos(y) * math.cos(p_), math.sin(p_)))
ln = pchip([(k[0], k[3]) for k in keys])

cd = bpy.data.cameras.new("CAM_Film"); cam = bpy.data.objects.new("CAM_Film", cd); sc.collection.objects.link(cam); sc.camera = cam
cd.sensor_fit = 'AUTO'; cd.sensor_width = 36; cd.clip_start = 0.03; cd.clip_end = 900; cd.dof.use_dof = False
cam.rotation_mode = 'QUATERNION'
prev = None; maxturn = 0
for f in range(1, END + 1):
    p = Vector((px(f), py(f), pz(f))); a = p + aim_dir(f)
    q = (a - p).to_track_quat('-Z', 'Y')
    if prev is not None and prev.dot(q) < 0: q = -q
    if prev is not None:
        tr = math.degrees(prev.rotation_difference(q).angle); maxturn = max(maxturn, tr)
        if tr > 12: print('TURN', f, round(tr, 1))
    prev = q
    cam.location = p; cam.rotation_quaternion = q; cd.lens = ln(f)
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); cd.keyframe_insert("lens", frame=f)
print("CAM max turn per frame (deg)", round(maxturn, 1))
# ---------------------------------------------------------------- focus pull: the subject nearest the frame centre (penguin eye or man's face)
cd.dof.use_dof = True
MAN_, PENG_ = O["Man"], O["Peng"]
raw = []
for f in range(1, END + 1):
    sc.frame_set(f)
    cm = cam.matrix_world; axis = -(cm.to_3x3() @ Vector((0, 0, 1))); cp = cm.translation
    cands = [(PENG_.matrix_world @ PENG_.pose.bones["head"].head).lerp(PENG_.matrix_world @ PENG_.pose.bones["head"].tail, 0.4),
             (MAN_.matrix_world @ MAN_.pose.bones["head"].head).lerp(MAN_.matrix_world @ MAN_.pose.bones["head"].tail, 0.5)]
    best = None
    for i_, c in enumerate(cands):
        d = c - cp
        if d.length < 0.05 or d.normalized().dot(axis) < 0.3: continue
        if i_ == 1 and cp.z < 0.0: continue                      # under water: always the penguin
        ang = d.normalized().angle(axis) * (0.5 if i_ == 0 else 1.0)
        if best is None or ang < best[0]: best = (ang, d.dot(axis))
    raw.append(best[1] if best else 6.0)
for f in range(1, END + 1):
    w = raw[max(0, f - 1 - 6): f + 6]; dist = sorted(w)[len(w) // 2]
    cd.dof.focus_distance = max(0.25, dist); cd.dof.keyframe_insert("focus_distance", frame=f)
    lens = ln(f); cd.dof.aperture_fstop = 2.8 if lens >= 36 else (3.5 if lens >= 31 else 4.5)
    cd.dof.keyframe_insert("aperture_fstop", frame=f)
print("FOCUS keyed")

# ---------------------------------------------------------------- frustum check for hidden relocations
def visible(pt, f, margin=0.08):
    sc.frame_set(f); v = world_to_camera_view(sc, cam, Vector(pt))
    return v.z > 0 and -margin < v.x < 1 + margin and -margin < v.y < 1 + margin
def rootpos(rig, f):
    sc.frame_set(f); return (rig.matrix_world @ rig.pose.bones["root"].head)
REL = [("Man", 244, 250), ("Peng", 244, 250), ("Man", bf(4, -34), bf(4, -30)), ("Peng", bf(4, -34), bf(4, -30)),
       ("Peng", bf(5), bf(5, 14)), ("Man", bf(4, 298), bf(5, 12))]
bad = 0
for nm, fa_, fb_ in REL:
    rig = O[nm]; prevp = rootpos(rig, fa_)
    for f in range(fa_ + 1, fb_ + 2):
        p = rootpos(rig, f)
        if (p - prevp).length > 0.25:
            hits = [(q_, ff) for q_, ff in ((prevp, f - 1), (prevp, f), (p, f)) for z in ((0.1, 0.9, 1.6) if nm == "Man" else (0.1, 0.4)) if visible(q_ + Vector((0, 0, z)), ff)]
            print("JUMP", nm, f, "from", tuple(round(x, 2) for x in prevp), "to", tuple(round(x, 2) for x in p), "visible" if hits else "hidden", [(tuple(round(c, 1) for c in q_), ff) for q_, ff in hits][:4])
            if hits: bad += 1
        prevp = p
print("FRUSTUM relocations checked, visible hits:", bad)
if VO:
    if not sc.sequence_editor: sc.sequence_editor_create()
    snd = sc.sequence_editor.strips.new_sound("VO", VO, 1, 1) if hasattr(sc.sequence_editor, "strips") else sc.sequence_editor.sequences.new_sound("VO", VO, 1, 1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("CAM_DONE", OUT)
