"""FloatingCrosswalk v002: the director's camera fix round, re-keying FilmCam only inside the listed ranges.
blender -b in.blend --python 13_camera_v2.py -- out.blend
Every other frame keeps its v001 keys. Each override blends in and out of the v001 path with smoothstep weights,
so the one continuous camera never snaps.
 1. Opening POV (f1-37, out by f62): pull back 10 cm, up 4 cm, tilt down 6 deg, lens 17 mm.
    Both hands stay fully in frame on the wheel (every wrist and finger tip at least 6 % inside the frame).
 2. Overhead (f545-700): a dolly-zoom to a near-orthographic top view, 135 mm from about 76 m.
    The framing stays fixed while the perspective flattens, so the "bars" visibly lie down into flat paint. It reverses at the VO cue.
 3. Driver's eye (f700-1215): swoop down and back onto the design axis, then drive forward, decelerating like a car.
    It arrives at the design eye on "And that's exactly the point", then a short creep and push-in. No static hold.
 4. Red-car hood view (f1600-1840): RED_HOOD below. The car body stays >= 40 cm from the lens and <= 30 % of the frame."""
import bpy, sys, os, math
from mathutils import Vector, Matrix, Quaternion
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(HERE + "/design.py").read())
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; cam = bpy.data.objects["FilmCam"]; cd = cam.data
def smooth(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def fcurves(idb):
    act = idb.animation_data.action
    try: return list(act.fcurves)
    except AttributeError:
        return [fc for l in act.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
def fc_of(idb, path, idx=0):
    for fc in fcurves(idb):
        if fc.data_path == path and fc.array_index == idx: return fc
    raise KeyError(path)
N = FRAME_END
LOC = [fc_of(cam, "location", i) for i in range(3)]
ROT = [fc_of(cam, "rotation_quaternion", i) for i in range(4)]
LEN = fc_of(cd, "lens"); FD = fc_of(cd, "dof.focus_distance"); FS = fc_of(cd, "dof.aperture_fstop")
old = {}
for f in range(1, N + 1):
    old[f] = (Vector([c.evaluate(f) for c in LOC]), Quaternion([c.evaluate(f) for c in ROT]).normalized(),
              LEN.evaluate(f), FD.evaluate(f), FS.evaluate(f))

def look_quat(pos, tgt, roll=0.0):            # same as 04_camera.look_quat
    fwd = (Vector(tgt) - Vector(pos)).normalized()
    z = Vector((0, 0, 1)); hz = Vector((fwd.x, fwd.y, 0))
    yawdir = hz.normalized() if hz.length > 1e-4 else Vector((0, 1, 0))
    w = smooth((abs(fwd.z) - 0.86) / 0.12)
    up_hint = (z * (1 - w) + yawdir * w * (1 if fwd.z < 0 else -1)).normalized()
    if abs(fwd.z) > 0.999: up_hint = Vector((0, 1, 0))
    right = fwd.cross(up_hint).normalized(); up = right.cross(fwd).normalized()
    return Matrix((right, up, -fwd)).transposed().to_quaternion()
def target_of(f, dist=10.0):
    p, q = old[f][0], old[f][1]
    return p + (q.to_matrix() @ Vector((0, 0, -1))) * dist
def spline(keys):
    fx = [pchip([(k[0], k[i][j]) for k in keys]) for i, j in ((1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2))]
    fl = pchip([(k[0], k[3]) for k in keys])
    return lambda f: (Vector((fx[0](f), fx[1](f), fx[2](f))), Vector((fx[3](f), fx[4](f), fx[5](f))), fl(f))
def oldkey(f): return (f, old[f][0].copy(), target_of(f), old[f][2])

new = {}                                       # frame -> (pos, quat, lens) fully overridden
def put(f, p, q, L): new[f] = (p, q, L)

# ---- 1. opening POV
POV_END, POV_OUT = 37, 62
for f in range(1, POV_OUT + 1):
    w = 1.0 if f <= POV_END else 1.0 - smooth((f - POV_END) / (POV_OUT - POV_END))
    p, q, L = old[f][0], old[f][1], old[f][2]
    R = q.to_matrix()
    p2 = p + R @ Vector((0, 0.04 * w, 0.10 * w))
    q2 = (R @ Matrix.Rotation(math.radians(-6.0 * w), 3, 'X')).to_quaternion()
    put(f, p2, q2, L + (17.0 - L) * w)

# ---- 2. overhead dolly-zoom (framing fixed: height above the road = H * lens / 36)
O_IN, O_TOP0, O_TOP1, O_OUT = 560, 625, 655, 700
H = 13.5 * 36.0 / 24.0                         # the v001 overhead's visible height (20.25 m) at z 13.5, 24 mm
lensf = pchip([(O_IN, 24.0), (600, 100.0), (O_TOP0, 135.0), (O_TOP1, 135.0), (O_OUT, 50.0)])   # stays long into the descent
xyf = [pchip([(O_IN, a), (O_OUT, b)]) for a, b in ((0.0, 0.10), (-1.70, -1.85))]
def overhead(f):
    L = lensf(f); xy = Vector((xyf[0](f), xyf[1](f), 0.0))
    p = xy + Vector((0, 0, H * L / 36.0)); t = xy + Vector((0, 0.10, 0.0))
    return p, t, L
for f in range(O_IN, O_OUT + 1):
    p, t, L = overhead(f); put(f, p, look_quat(p, t), L)
# blend in from the v001 rise (f530-560)
rise = spline([oldkey(520), oldkey(530), (O_IN, *overhead(O_IN)[:2], 24.0)])
for f in range(531, O_IN):
    p, t, L = rise(f); put(f, p, look_quat(p, t), L)

# ---- 3. down and back onto the axis, then the drive-in to the design eye
ARR, HANDOFF = 1107, 1240                      # B4_point frame; the v001 back-off/whip from here on
p700, t700, _ = overhead(O_OUT)
DRIVE = [
    (O_OUT - 10, *overhead(O_OUT - 10)[:2], lensf(O_OUT - 10)),
    (O_OUT, p700, t700, 50.0),
    (730, Vector((0.6, -9.0, 14.0)), Vector((0.4, -1.6, 0.0)), 40.0),
    (770, Vector((1.20, -20.0, 4.4)), Vector((0.6, -1.0, 0.3)), 32.0),
    # the drive-in: a FIXED 24-26 mm lens, so the crosswalk visibly grows as the camera drives toward it (v002 first cut
    # zoomed out while it advanced and the crosswalk kept its size: it read as a hold). Level camera: the crosswalk sits
    # below centre with the street and the van above. It also comes DOWN from 3 m to the design eye height (1.2 m), so the
    # paint visibly rises into blocks on \"rise\"; decelerating like a braking car, still creeping after the eye point.
    (810, Vector((1.38, -19.0, 3.10)), Vector((0.6, 0.0, 0.40)), 30.0),
    (900, Vector((1.38, -15.5, 2.30)), Vector((0.55, 0.0, 0.70)), 28.0),
    (1000, Vector((1.38, -12.0, 1.55)), Vector((0.55, 0.0, 0.95)), 26.0),
    (ARR, Vector(E_B), Vector((0.5, 0.0, 1.0)), 24.0),
    (1200, E_B + Vector((0, 0.90, 0)), Vector((0.5, 0.0, 0.95)), 27.0),
    oldkey(HANDOFF), oldkey(HANDOFF + 10),
]
drive = spline(DRIVE)
for f in range(O_OUT + 1, HANDOFF):
    p, t, L = drive(f); put(f, p, look_quat(p, t), L)

# ---- 4. red-car hood view: filled in from the measurements (see RED_HOOD)
# v001 measured 32-39 cm from the hood at f1681-1841 (body 8-28 % of the frame). Move forward and up off the hood,
# with the aim kept on the same point 10 m ahead.
RH_IN0, RH_IN1, RH_OUT0, RH_OUT1 = 1650, 1680, 1850, 1880
RH_D = Vector((0.0, 0.30, 0.12))      # fully off the hood (a blurred red strip read as a blob)
# the move from the driver's window round the car's front (v001: the front corner filled 60 % of f1611-1616):
# routed 0.9 m wider (away from the car, -x) and 0.5 m higher
FP_IN0, FP_IN1, FP_OUT0, FP_OUT1 = 1548, 1582, 1636, 1668
FP_D = Vector((-2.2, -0.6, 1.3))
def win(f, a0, a1, b0, b1): return smooth((f - a0) / (a1 - a0)) * (1.0 - smooth((f - b0) / (b1 - b0)))
for f in range(FP_IN0, RH_OUT1 + 1):
    p = old[f][0] + RH_D * win(f, RH_IN0, RH_IN1, RH_OUT0, RH_OUT1) + FP_D * win(f, FP_IN0, FP_IN1, FP_OUT0, FP_OUT1)
    put(f, p, look_quat(p, target_of(f)), old[f][2])

# ---- 5. the whip from the design eye round to the oncoming red car (v001 f1240-1295) turns through the LEFT side,
# where a gap in the buildings shows the bare ground to the horizon (f1266-1271). Turn the other way, through the
# right-hand buildings: same start and end view, the yaw mapped linearly onto the longer arc.
def yaw_pitch(q):
    d = q.to_matrix() @ Vector((0, 0, -1)); return math.atan2(d.x, d.y), math.asin(max(-1.0, min(1.0, d.z)))
def cur(f): return new[f] if f in new else old[f][:3]
yaws = {}; prev_y = None; acc = 0.0
for f in range(1200, 1341):
    y, _ = yaw_pitch(cur(f)[1])
    if prev_y is not None:
        dy = (y - prev_y + math.pi) % (2 * math.pi) - math.pi; acc += dy
    yaws[f] = acc; prev_y = y
rate = {f: abs(yaws[f] - yaws[f - 1]) for f in range(1201, 1341)}
moving = [f for f in rate if rate[f] > math.radians(0.3)]
W0, W1 = min(moving) - 1, max(moving)
turn = yaws[W1] - yaws[W0]
if turn < 0:                                       # it turned through the left (negative yaw in this frame)
    k = (turn + 2 * math.pi) / turn
    for f in range(W0, W1 + 1):
        p, q, L = cur(f)
        y0, _ = yaw_pitch(cur(W0)[1]); _, pit = yaw_pitch(q)
        y = y0 + (yaws[f] - yaws[W0]) * k
        d = Vector((math.sin(y) * math.cos(pit), math.cos(y) * math.cos(pit), math.sin(pit)))
        put(f, p, look_quat(p, p + d * 10.0), L)
    print("CAM2 whip reversed", W0, W1, "turn deg", round(math.degrees(turn), 1), "->", round(math.degrees(turn * k), 1))

# ---------------------------------------------------------------- quaternion signs: every run of new keys follows its
# neighbours (motion blur interpolates between keys, so a sign flip would spin the camera inside a frame)
# Done over the WHOLE film: the reversed whip turns the long way round, which flips the quaternion sign relative to the
# v001 keys after it, so every later rotation key is re-signed too (same orientation, continuous sign).
qfinal = {}; prev = None; flips = 0
for f in range(1, N + 1):
    q = (new[f][1] if f in new else old[f][1]).copy()
    if prev is not None and prev.dot(q) < 0: q = -q
    if f not in new and q.dot(old[f][1]) < 0: flips += 1
    qfinal[f] = q; prev = q
print("CAM2 v001 rotation keys re-signed", flips)

# ---------------------------------------------------------------- write the keys back (location, rotation, lens, DOF)
for f in range(1, N + 1):
    cam.rotation_quaternion = qfinal[f]; cam.keyframe_insert("rotation_quaternion", frame=f)
    if f in new:
        p, q, L = new[f]
        cam.location = p; cd.lens = L
        cam.keyframe_insert("location", frame=f)
        cd.keyframe_insert("lens", frame=f)
        # focus on what the camera looks at: the road straight below in the overhead, else the v001 distance
        if O_IN - 30 <= f <= O_OUT:
            cd.dof.focus_distance = max(0.3, p.z); cd.dof.keyframe_insert("focus_distance", frame=f)
        elif O_OUT < f < HANDOFF:
            cd.dof.focus_distance = max(0.3, (Vector((0.5, -0.5, 0.0)) - p).length); cd.dof.keyframe_insert("focus_distance", frame=f)
for idb in (cam, cd):
    for fc in fcurves(idb):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# speed report on the new path
mx = (0, 0); mxa = (0, 0)
for f in range(2, N + 1):
    a = new.get(f, old[f][:3]); b = new.get(f - 1, old[f - 1][:3])
    d = (a[0] - b[0]).length; ang = math.degrees(a[1].rotation_difference(b[1]).angle); ang = min(ang, 360 - ang)
    if d > mx[0]: mx = (d, f)
    if ang > mxa[0]: mxa = (ang, f)
print("CAM2 overridden frames", len(new), "max speed m/frame", round(mx[0], 3), "at", mx[1], "max turn deg/frame", round(mxa[0], 2), "at", mxa[1])
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("CAM2_SAVED", OUT)
