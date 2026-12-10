"""FloatingCrosswalk v001 stage C: the ONE camera (keyed every frame, level horizon, no cuts).
blender -b anim.blend --python 04_camera.py -- out.blend
Free stretches are monotone (PCHIP) splines through keyed framings; the in-car POV and the driver-window shot are locked to
the cars and blended in/out with smoothstep weights, so the move never snaps."""
import bpy, sys, os, math, json
from mathutils import Vector, Matrix, Quaternion
PIPE = "/home/user/Muhammed/blender/pipeline"
HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(PIPE + "/anim_lib.py").read())
exec(open(HERE + "/design.py").read())
OUT = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene; O = bpy.data.objects
T = {b[0]: b[1] for b in BEATS}
def FT(name, d=0.0): return FW(T_BLOCK[name] + d)
def smooth(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)

def fcv(obj, path, idx):
    ad = obj.animation_data
    acts = ad.action
    try: fcs = acts.fcurves
    except AttributeError:
        fcs = [fc for l in acts.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        if fc.data_path == path and fc.array_index == idx: return fc
    return None
def car_matrix(root, body, f, with_pitch=True):
    loc = Vector([fcv(root, "location", i).evaluate(f) for i in range(3)])
    M = Matrix.Translation(loc) @ root.rotation_euler.to_matrix().to_4x4()
    if with_pitch and body.animation_data:
        p = fcv(body, "rotation_euler", 0).evaluate(f)
        M = M @ Matrix.Translation(body.location) @ Matrix.Rotation(p, 4, 'X') @ Matrix.Translation(-body.location)
    return M
CAR1, CAR1B, CAR2, CAR2B = O["Car1"], O["Car1_body"], O["Car2"], O["Car2_body"]
EYE_L = Vector((-0.34, -0.25, 1.18))
EYE1 = Vector(sc["EYE1_L"]) + Vector((0, 0.04, 0.0))    # the blue car's driver's eyes (his head is masked out)

# ---------------------------------------------------------------- camera object
cam = O.get("FilmCam")
if cam is None:
    cam = bpy.data.objects.new("FilmCam", bpy.data.cameras.new("FilmCam")); sc.collection.objects.link(cam)
sc.camera = cam
cd = cam.data; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 36.0; cd.clip_start = 0.04; cd.clip_end = 900
cd.dof.use_dof = False
cam.rotation_mode = 'QUATERNION'

def look_quat(pos, tgt, roll=0.0):
    fwd = (Vector(tgt) - Vector(pos)).normalized()
    z = Vector((0, 0, 1))
    hz = Vector((fwd.x, fwd.y, 0))
    yawdir = hz.normalized() if hz.length > 1e-4 else Vector((0, 1, 0))
    w = smooth((abs(fwd.z) - 0.86) / 0.12)
    up_hint = (z * (1 - w) + yawdir * w * (1 if fwd.z < 0 else -1)).normalized()
    if abs(fwd.z) > 0.999: up_hint = Vector((0, 1, 0))
    right = fwd.cross(up_hint).normalized(); up = right.cross(fwd).normalized()
    R = Matrix((right, up, -fwd)).transposed()
    q = R.to_quaternion()
    if roll: q = q @ Quaternion((0, 0, 1), math.radians(roll))
    return q

# ---------------------------------------------------------------- locked stretches
def lock1(f):
    """the opening: the driver's POV in Car1, then out through the (removed) windshield and over the hood"""
    M = car_matrix(CAR1, CAR1B, f)
    fA, fB = FW(0.70), FW(1.75)
    pts = [(fA, EYE1), (FW(1.05), Vector((-0.31, 0.45, 1.10))), (FW(1.30), Vector((-0.27, 0.95, 1.10))),
           (FW(1.55), Vector((-0.18, 1.85, 1.14))), (fB, Vector((-0.05, 3.10, 1.26)))]
    if f <= fA: p_l = pts[0][1]
    else:
        fx = pchip([(a, b.x) for a, b in pts]); fy = pchip([(a, b.y) for a, b in pts]); fz = pchip([(a, b.z) for a, b in pts])
        p_l = Vector((fx(f), fy(f), fz(f)))
    tgt_l = Vector((p_l.x * 0.6, p_l.y + 12.0, 0.55))
    return M @ p_l, M @ tgt_l

def lock2(f):
    """the driver through the open window, tracking with Car2 (locked to the car root: the body's nose dive shows), then up
    over the hood to the design eye"""
    M = car_matrix(CAR2, CAR2B, f, with_pitch=False)
    head = Vector(sc["EYE2_L"]) + Vector((0, 0.0, -0.03))
    k = [(FW(28.60), Vector((-1.40, 0.70, 1.20)), head, 40.0),
         (FT("B5c_slow", 0.0), Vector((-1.30, 0.40, 1.22)), head, 40.0),
         (FT("B5c_slow", 1.2), Vector((-1.55, 1.30, 1.35)), Vector((-0.30, 0.2, 1.05)), 32.0),
         (FT("B6_barrier", 0.0), Vector((-1.70, 3.30, 1.95)), Vector((0.0, 8.0, 0.4)), 24.0),
         (FT("B6_barrier", 0.6), Vector((-0.70, 2.10, 1.35)), Vector((-0.3, 10.0, 0.1)), 20.0),
         (FT("B6_barrier", 1.1), Vector((-0.37, EYE_LOCK_Y, 1.20)), Vector((-0.37 + (0.5 - DRIVER_X), EYE_LOCK_Y + 9.0, 0.05)), 18.0)]
    if f <= k[0][0]: p, t, L = k[0][1], k[0][2], k[0][3]
    elif f >= k[-1][0]: p, t, L = k[-1][1], k[-1][2], k[-1][3]
    else:
        px = pchip([(a[0], a[1].x) for a in k]); py = pchip([(a[0], a[1].y) for a in k]); pz = pchip([(a[0], a[1].z) for a in k])
        tx = pchip([(a[0], a[2].x) for a in k]); ty = pchip([(a[0], a[2].y) for a in k]); tz = pchip([(a[0], a[2].z) for a in k])
        lz = pchip([(a[0], a[3]) for a in k])
        p = Vector((px(f), py(f), pz(f))); t = Vector((tx(f), ty(f), tz(f))); L = lz(f)
    return M @ p, M @ t, L

# the car stops with its eye 1.6 m behind E_B: E_B in car-local coordinates
fstop = max(int(kp.co.x) for kp in fcv(CAR2, "location", 1).keyframe_points)
y_root_stop = fcv(CAR2, "location", 1).evaluate(FT("B6_barrier", 0.5))
EYE_LOCK_Y = E_B.y - y_root_stop
print("CAM E_B local y", EYE_LOCK_Y)

# ---------------------------------------------------------------- painters' actual positions (evaluated rigs)
def rigpos(name, f):
    sc.frame_set(f); r = O[name]; return r.matrix_world @ r.pose.bones["root"].head
def facing(name, f):
    sc.frame_set(f); r = O[name]; pb = r.pose.bones
    e = (r.matrix_world @ pb["eye.L"].head + r.matrix_world @ pb["eye.R"].head) / 2 - r.matrix_world @ pb["head"].head
    e.z = 0; return e.normalized()
def w1cam(f, dist, h, side_deg):
    p = rigpos("W1", f); fw = facing("W1", f); p.z = 0
    d = Matrix.Rotation(math.radians(side_deg), 3, 'Z') @ fw
    return p + d * dist + Vector((0, 0, h)), p + fw * 0.6 + Vector((0, 0, 0.95))
def w2cam(f, dist, h, side_deg):
    p = rigpos("W2", f); fw = facing("W2", f); p.z = 0
    d = Matrix.Rotation(math.radians(side_deg), 3, 'Z') @ fw
    return p + d * dist + Vector((0, 0, h)), p + fw * 0.5 + Vector((0, 0, 0.85))
def w2roll(f, up=0.0):
    sc.frame_set(f); R = O["Roller2"].matrix_world; sl = R @ Vector((0.0, 1.45, 0.10)); sl.z = 0.05
    p = rigpos("W2", f); p.z = 0; fw = facing("W2", f)
    return sl + fw * 1.25 + Vector((0, 0, 0.55 + up)) + Vector((-fw.y, fw.x, 0)) * 0.35, sl + (p - sl) * 0.35 + Vector((0, 0, 0.15 + up * 0.6))

# ---------------------------------------------------------------- free framings (frame, position, target, lens)
fs_ = lambda n, d=0.0: FT(n, d)
p0, t0 = lock1(FW(1.75))
FREE = [
    (FW(1.75), p0, t0, 20.0),
    (FW(2.15), Vector((1.10, XW_A + 1.8, 1.55)), Vector((0.8, XW_A + 16, 0.5)), 21.0),
    (FW(2.75), Vector((0.70, -52.0, 3.0)), Vector((0.8, -30.0, 0.8)), 22.0),
    (FW(3.35), Vector((0.60, -24.0, 3.2)), Vector((2.0, -4.0, 0.8)), 23.0),
    (FW(4.00), *w1cam(FW(4.00), 3.6, 2.0, 30), 24.0),
    (FW(5.00), *w1cam(FW(5.00), 2.6, 1.6, 15), 28.0),
    (FW(5.90), *w1cam(FW(5.90), 2.4, 1.5, -5), 30.0),
    (FW(6.35), Vector((-0.9, -0.4, 3.3)), Vector((0.6, -2.8, 0.0)), 22.0),
    (FW(6.90), *w2cam(FW(6.90), 2.7, 1.45, 10), 28.0),
    (FW(7.60), *w2roll(FW(7.60)), 26.0),
    (FW(8.22), *w2cam(FW(8.22), 3.2, 1.7, 15), 24.0),
    (FW(9.30), Vector((-0.20, -3.00, 6.50)), Vector((0.0, -2.2, 0.0)), 24.0),
    (FW(10.50), Vector((0.00, -1.70, 13.5)), Vector((0.0, -1.60, 0.0)), 24.0),
    (FW(12.30), Vector((0.10, -1.85, 12.8)), Vector((0.1, -1.75, 0.0)), 24.0),
    (FW(14.00), Vector((0.70, -9.0, 7.6)), Vector((0.4, -1.2, 0.0)), 22.0),
    (FW(15.60), Vector((1.25, -14.2, 3.0)), Vector((0.5, -1.0, 0.0)), 20.0),
    (FW(17.20), Vector((1.38, -12.0, 1.45)), Vector((0.5, -0.5, 0.05)), 18.5),
    (FW(18.60), Vector(E_B), Vector((0.5, 0.0, 0.05)), 18.0),
    (FW(21.00), E_B + Vector((0, 0.10, 0)), Vector((0.5, 0.0, -0.45)), 26.0),
    (FW(23.60), E_B + Vector((0, 0.25, 0.0)), Vector((0.5, 0.0, -0.40)), 34.0),
    (FW(25.00), E_B + Vector((-0.10, -1.2, 0.02)), Vector((0.5, 0.0, 0.0)), 30.0),
    (FW(25.65), Vector((0.75, -13.2, 1.28)), Vector((-9.0, -15.0, 1.0)), 26.0),
    (FW(26.30), Vector((0.40, -17.0, 1.30)), Vector((1.6, -60.0, 0.8)), 26.0),
    (FW(27.70), Vector((0.10, -26.0, 1.30)), Vector((1.7, -46.0, 0.9)), 24.0),
]
# after the hood view the camera slides right, off the design axis; then a low side view while the car drives over
FREE2 = [
    (FT("B6_barrier", 1.1), None, None, 18.0),
    (FT("B6_barrier", 3.6), E_B + Vector((0.0, 0.05, 0.0)), Vector((0.5, 0.0, -0.05)), 28.0),
    (FT("B6b_disappears", 0.4), E_B + Vector((0.5, 0.15, 0.05)), Vector((0.5, 0.0, 0.0)), 24.0),
    (FT("B6b_disappears", 2.4), Vector((4.0, -8.0, 1.45)), Vector((0.6, -0.8, 0.0)), 20.0),
    (FT("B6c_seat", 0.0), Vector((5.6, -6.6, 1.50)), Vector((0.8, -0.6, 0.1)), 20.5),
    (FT("B6c_seat", 1.4), Vector((4.3, -4.6, 0.75)), Vector((2.4, -2.2, 0.30)), 24.0),
    (FRAME_END, Vector((4.6, -3.9, 0.48)), Vector((2.2, -0.4, 0.30)), 22.0),
]
def spline(keys):
    fx = [pchip([(k[0], k[i][j]) for k in keys]) for i, j in ((1, 0), (1, 1), (1, 2), (2, 0), (2, 1), (2, 2))]
    fl = pchip([(k[0], k[3]) for k in keys])
    return lambda f: (Vector((fx[0](f), fx[1](f), fx[2](f))), Vector((fx[3](f), fx[4](f), fx[5](f))), fl(f))
free1 = spline(FREE)

f_l2_in0, f_l2_in1 = FW(27.85), FW(28.60)
f_l2_out = FT("B6_barrier", 1.1)
pE, tE, lE = lock2(f_l2_out)
FREE2[0] = (f_l2_out, pE, tE, lE)
free2 = spline(FREE2)

def camera(f):
    if f <= FW(1.75):
        p, t = lock1(f); return p, t, 20.0
    if f < f_l2_in0:
        return free1(f)
    if f < f_l2_in1:
        w = smooth((f - f_l2_in0) / (f_l2_in1 - f_l2_in0))
        a = free1(min(f, FREE[-1][0])); b = lock2(f)
        return a[0].lerp(b[0], w), a[1].lerp(b[1], w), a[2] + (b[2] - a[2]) * w
    if f <= f_l2_out:
        return lock2(f)
    return free2(f)

prev = None
for f in range(1, FRAME_END + 1):
    p, t, L = camera(f)
    q = look_quat(p, t)
    if prev is not None and prev.dot(q) < 0: q = -q
    prev = q
    cam.location = p; cam.rotation_quaternion = q; cd.lens = L
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f); cd.keyframe_insert("lens", frame=f)
for ad_owner in (cam, cd):
    try: fcs = ad_owner.animation_data.action.fcurves
    except AttributeError:
        fcs = [fc for l in ad_owner.animation_data.action.layers for s in l.strips for cb in s.channelbags for fc in cb.fcurves]
    for fc in fcs:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'

# ---------------------------------------------------------------- depth of field (quality bar): shallow on the close-ups only;
# the illusion, overhead and POV shots stay deep so the trick and geography read
cd.dof.use_dof = True
CLOSE = [(FW(4.3), FW(5.9), 2.8), (FW(6.9), FW(8.1), 2.4), (f_l2_in1, FT("B5c_slow", 1.0), 2.8), (FT("B6c_seat", 1.0), FRAME_END + 1, 3.2)]
for f in range(1, FRAME_END + 1):
    p, t, L = camera(f)
    fst = 16.0
    for a, b, v in CLOSE:
        w = min(smooth((f - a + 30) / 30.0), smooth((b + 30 - f) / 30.0))
        fst = math.exp(math.log(16.0) * (1 - w) + math.log(v) * w) if w > 0 else fst
    cd.dof.focus_distance = (t - p).length if f >= f_l2_in1 and f <= FT("B5c_slow", 1.0) else max(0.3, (t - p).length)
    cd.dof.aperture_fstop = fst
    cd.dof.keyframe_insert("focus_distance", frame=f); cd.dof.keyframe_insert("aperture_fstop", frame=f)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.2
# rim light: a low warm sun against the camera's main direction + the existing key; cool sky fill stays from the world
rim = O.get("RimSun") or bpy.data.objects.new("RimSun", bpy.data.lights.new("RimSun", 'SUN'))
if rim.name not in sc.collection.objects: sc.collection.objects.link(rim)
rim.data.energy = 1.6; rim.data.color = (1.0, 0.72, 0.45); rim.data.angle = math.radians(3)
rim.rotation_euler = Vector((-0.45, -0.85, -0.35)).to_track_quat('-Z', 'Y').to_euler()


# camera speed report (m per frame) and angular speed (deg per frame)
mx = (0, 0); mxa = (0, 0); pp = None; pq = None
for f in range(1, FRAME_END + 1):
    p, t, L = camera(f); q = look_quat(p, t)
    if pp is not None:
        d = (p - pp).length
        a = math.degrees(pq.rotation_difference(q).angle)
        if a > 180: a = 360 - a
        if d > mx[0]: mx = (d, f)
        if a > mxa[0]: mxa = (a, f)
    pp, pq = p, q
print("CAM max speed m/frame", round(mx[0], 3), "at", mx[1], "max turn deg/frame", round(mxa[0], 2), "at", mxa[1])
# paint colours from lib_xwalk (kept in sync without rebuilding the set)
_PAINT = {"top": (0.88, 0.88, 0.86), "front": (0.006, 0.006, 0.007), "side": (0.018, 0.018, 0.02), "shadow": (0.002, 0.002, 0.0025)}
for nd in bpy.data.materials["Asphalt"].node_tree.nodes:
    if nd.type == "MIX" and nd.blend_type == "MULTIPLY": nd.inputs["B"].default_value = (0.88, 0.89, 0.94, 1)
for m in bpy.data.materials:
    if m.name.startswith("Paint_"):
        k = m.name.split("_")[1]
        if k in _PAINT:
            pb_ = m.node_tree.nodes["Principled BSDF"]
            pb_.inputs["Base Color"].default_value = (*_PAINT[k], 1)
            pb_.inputs["Specular IOR Level"].default_value = 0.0 if k != "top" else 0.15     # no grazing sky sheen on the dark paint
            pb_.inputs["Roughness"].default_value = 0.9
_ap = bpy.data.materials["Asphalt"].node_tree.nodes["Principled BSDF"]; _ap.inputs["Specular IOR Level"].default_value = 0.12
lea = bpy.data.materials.get("WheelLeather") or bpy.data.materials.new("WheelLeather"); lea.use_nodes = True
_lp = lea.node_tree.nodes["Principled BSDF"]; _lp.inputs["Base Color"].default_value = (0.16, 0.11, 0.08, 1); _lp.inputs["Roughness"].default_value = 0.45
for o in O:
    if o.type == 'MESH' and "Steering_wheel" in o.name:
        for i in range(len(o.data.materials)): o.data.materials[i] = lea
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("CAM_SAVED", OUT)
