"""NeverBathed v004, step 2: ONE continuous camera (batch-3 spec) instead of 20 marker-bound shot cameras.

blender -b restyled.blend --python 02_one_camera.py -- out.blend

- A single camera CAM is baked frame by frame from the v003 shot framings (same VO timing, no time warp).
- Shot changes are no longer cuts. Each one is one of:
    blend : the camera flies from the outgoing framing to the incoming one (content is continuous there)
    whip  : a fast whip-tilt up into the open sky and down into the next place, 14 frames (0.23 s) in total;
            at the hand-over both framings look straight up with the same heading and lens, so the sky is identical
    flash : a white flash, 12 frames (0.2 s), for the age change (60 years) and the day-to-dusk ending
- Beat 7a (dung-cake insert) had no person for 1.4 s: the hermit now sits behind the dung cakes with the pipe at his
  lips (his 7b pose, held, breathing), the camera low behind the cakes; it then flies straight into 7b.
- One catchlight rides on CAM. No depth of field (backgrounds readable, STYLE_ANIMATED.md).
"""
import bpy, sys, math
from mathutils import Vector as V, Matrix, Quaternion

out = sys.argv[sys.argv.index("--") + 1]
sc = bpy.context.scene
OB = bpy.data.objects
F0, F1 = sc.frame_start, sc.frame_end
BASE_EXPO = sc.view_settings.exposure


def fcurves(idb):
    ad = getattr(idb, "animation_data", None)
    if not ad or not ad.action:
        return []
    res = []
    for layer in ad.action.layers:
        for strip in layer.strips:
            for cb in strip.channelbags:
                res.extend(cb.fcurves)
    return res


def ss(x):
    x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)


marks = sorted([m for m in sc.timeline_markers if m.camera], key=lambda m: m.frame)
shots = [(m.name, m.frame, m.camera) for m in marks]
starts = [s[1] for s in shots]

# ---------------------------------------------------------------- 7a: the hermit is in the dung-cake insert
f7a = next(f for n, f, c in shots if n == "S7a"); f7b = next(f for n, f, c in shots if n == "S7b")
rig = OB["AmouO"]
for fc in fcurves(rig):
    v = fc.evaluate(f7b)
    for f in (f7a, f7b - 1):
        fc.keyframe_points.insert(f, v)
    fc.update()
# breathing while he holds the pipe: a small chest rise, keyed on the spine (additive on the held value)
pb = rig.pose.bones.get("spine03") or rig.pose.bones.get("spine02")
if pb:
    sc.frame_set(f7b); q0 = pb.rotation_quaternion.copy()
    for i, f in enumerate(range(f7a, f7b, 22)):
        a = math.radians(1.6 if i % 2 else -0.4)
        pb.rotation_quaternion = q0 @ Quaternion((1, 0, 0), a)
        pb.keyframe_insert("rotation_quaternion", frame=f, group=pb.name)
    pb.rotation_quaternion = q0; pb.keyframe_insert("rotation_quaternion", frame=f7b, group=pb.name)


def key_vis(o, f, show):
    o.hide_render = o.hide_viewport = not show
    o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)


key_vis(OB["Pipe_7b"], f7a, True)        # the pipe is in his fingers from the start of 7a
key_vis(OB["Pipe"], f7a, False)          # one pipe only: the loose one on the rock is hidden in 7a/7b
sc.frame_set(f7b)
head7 = rig.matrix_world @ rig.pose.bones["head"].head
dung = (OB["D_Dung0"].matrix_world.translation + OB["D_Dung3"].matrix_world.translation) / 2


def look_mat(pos, tgt, roll_up=V((0, 0, 1))):
    d = (V(tgt) - V(pos)).normalized()
    back = -d
    right = d.cross(roll_up).normalized()
    up = back.cross(right)
    M = Matrix((right, up, back)).transposed().to_4x4()
    M.translation = V(pos)
    return M


def cam7a(f):
    u = ss((f - f7a) / float(f7b - f7a))
    pos = V((dung.x - 0.30, dung.y - 1.30, 0.55)).lerp(V((dung.x - 0.08, dung.y - 0.95, 0.64)), u)
    tgt = dung.lerp(head7, 0.36 + 0.06 * u) + V((0, 0, -0.05))
    return look_mat(pos, tgt), 28.0


# ---------------------------------------------------------------- 9a -> 9b is one walk now
# v003 restarted the 9b walk 0.43 m back down the lane (hidden by the cut). The rig, its flies and the 9b framing are
# moved forward by that amount for 9b so the walk is continuous and the camera can fly from 9a into 9b.
f9a = next(f for n, f, c in shots if n == "S9a"); f9b = next(f for n, f, c in shots if n == "S9b")
f10a = next(f for n, f, c in shots if n == "S10a")
sc.frame_set(f9b - 1); r_end = rig.matrix_world @ rig.pose.bones["root"].head
sc.frame_set(f9b - 2); r_end2 = rig.matrix_world @ rig.pose.bones["root"].head
sc.frame_set(f9b); r_new = rig.matrix_world @ rig.pose.bones["root"].head
OFF9 = (r_end + (r_end - r_end2)) - r_new
OFF9.z = 0.0
for fc in fcurves(rig):
    if fc.data_path == "location":
        for f in (f9b, f10a - 1):
            fc.keyframe_points.insert(f, fc.evaluate(f) + OFF9[fc.array_index])
        for k in fc.keyframe_points:
            if f9b - 1 <= k.co.x <= f10a - 1:
                k.interpolation = 'CONSTANT'
        fc.update()
for o in OB:
    if o.name.startswith("Fly") and o.animation_data:
        for fc in fcurves(o):
            if fc.data_path == "location":
                for k in fc.keyframe_points:
                    if f9b <= k.co.x <= f10a - 1:
                        d = OFF9[fc.array_index]
                        k.co.y += d; k.handle_left.y += d; k.handle_right.y += d
                fc.update()
print("9B_OFFSET", tuple(round(x, 3) for x in OFF9))

# ---------------------------------------------------------------- second logo placement: a crate stack in the lane
# (the crate logo in 3b is on screen for only ~1 s once the whips are in; here it reads for the whole 9a walk)
dec = OB["V_LogoDecal"]
SCL = 1.4                                   # bigger crates so the logo is >= 15 % of the frame width at ~5.5 m
lane = []
for nm, loc in (("V_CrateLane", (0.85, 7.7, 0.0)), ("V_CrateLane2", (0.85 + 0.6 * SCL, 7.75, 0.0)), ("V_CrateLane3", (0.85 + 0.3 * SCL, 7.75, 0.6 * SCL))):
    c = OB["V_Crate"].copy(); c.name = nm; c.animation_data_clear()
    for col in OB["V_Crate"].users_collection:
        col.objects.link(c)
    c.location = loc; c.rotation_euler = (0, 0, math.radians(90 if nm != "V_CrateLane2" else 84)); c.scale = (SCL,) * 3
    lane.append(c)
bpy.context.view_layer.update()
d2 = dec.copy(); d2.name = "V_LogoDecalLane"; d2.animation_data_clear()
for col in dec.users_collection:
    col.objects.link(d2)
# the v003 decal faces -X on the side of V_Crate3; the lane decal faces -Y (down the lane, toward the camera) on the
# front of the bottom-left lane crate, 2 mm proud of the planks
R = Matrix.Rotation(math.radians(90), 4, 'Z') @ dec.matrix_world.to_3x3().normalized().to_4x4()
sx = dec.matrix_world.to_scale()
front = V((0.85, 7.7 - 0.3 * SCL - 0.002, 0.3 * SCL))
d2.parent = None
d2.matrix_world = Matrix.Translation(front) @ R @ Matrix.Diagonal((sx.x * SCL, sx.y * SCL, sx.z * SCL, 1.0))
c0 = lane[0]
d2.parent = c0; d2.matrix_parent_inverse = c0.matrix_world.inverted()

# ---------------------------------------------------------------- per-frame framing of every shot
def shot_index(f):
    i = 0
    for j, s in enumerate(starts):
        if f >= s:
            i = j
    return i


def shot_pose(i, f):
    name, s, cam = shots[i]
    if name == "S7a":
        return cam7a(f)
    sc.frame_set(f)
    M = cam.matrix_world.copy()
    if name == "S9b":
        M.translation += OFF9
    return M, cam.data.lens


# transition per boundary (index of the incoming shot)
TR = {}
for i in range(1, len(shots)):
    TR[i] = "whip"
TR[[n for n, f, c in shots].index("SAmouO223")] = "flash"   # young -> old, same framing: age flash
TR[[n for n, f, c in shots].index("S11b")] = "flash"        # day -> dusk at the empty pit
TR[[n for n, f, c in shots].index("S7b")] = "blend"         # 7a -> 7b: same pose, fly in to the pipe
TR[[n for n, f, c in shots].index("S9b")] = "blend"         # 9a -> 9b: one continuous walk down the lane
W = 7          # frames on each side of a whip (14 = 0.23 s)
WF = 6         # flash half-width (12 frames = 0.2 s)
WB = 10        # blend half-width


def zenith(heading, lens):
    h = V((heading.x, heading.y, 0)).normalized()
    back = V((0, 0, -1)); up = -h; right = up.cross(back)
    return Matrix((right, up, back)).transposed().to_quaternion(), lens


def blend(M1, M2, l1, l2, u):
    q = M1.to_quaternion().slerp(M2.to_quaternion(), u)
    M = q.to_matrix().to_4x4(); M.translation = M1.translation.lerp(M2.translation, u)
    return M, l1 + (l2 - l1) * u


poses = {}
for f in range(F0, F1 + 1):
    i = shot_index(f)
    M, lens = shot_pose(i, f)
    # outgoing side of the next boundary
    if i + 1 < len(shots):
        b = starts[i + 1]; t = TR[i + 1]
        if t == "whip" and f >= b - W:
            u = (f - (b - W) + 1) / float(W)                      # (0, 1]
            heading = M.to_3x3().col[2] * -1
            qz, lz = zenith(heading, 28.0)
            e = u * u                                              # accelerate away
            q = M.to_quaternion().slerp(qz, e)
            M2 = q.to_matrix().to_4x4(); M2.translation = M.translation
            M, lens = M2, lens + (lz - lens) * e
        if t == "blend" and f >= b - WB:
            Mb, lb = shot_pose(i + 1, b + WB)
            Ma, la = shot_pose(i, b - WB)
            u = ss((f - (b - WB)) / float(2 * WB))
            M, lens = blend(Ma, Mb, la, lb, u)
    # incoming side of this shot's boundary
    if i > 0:
        b = starts[i]; t = TR[i]
        if t == "whip" and f < b + W:
            # same zenith orientation as the outgoing side used (heading of the outgoing framing at b - W)
            Mo, lo = shot_pose(i - 1, b - W)
            heading = Mo.to_3x3().col[2] * -1
            qz, lz = zenith(heading, 28.0)
            u = (b + W - f) / float(W)                            # 1 at b, -> 0
            e = u * u                                              # decelerate into the new framing
            q = M.to_quaternion().slerp(qz, e)
            M2 = q.to_matrix().to_4x4(); M2.translation = M.translation
            M, lens = M2, lens + (lz - lens) * e
        if t == "blend" and f < b + WB:
            Mb, lb = shot_pose(i, b + WB)
            Ma, la = shot_pose(i - 1, b - WB)
            u = ss((f - (b - WB)) / float(2 * WB))
            M, lens = blend(Ma, Mb, la, lb, u)
    poses[f] = (M, lens)

# make the outgoing whip end on exactly the shared zenith (the slerp target used the outgoing heading at b - W
# for the incoming side; use the same heading for the outgoing side too)
for i in range(1, len(shots)):
    if TR[i] != "whip":
        continue
    b = starts[i]
    Mo, lo = shot_pose(i - 1, b - W)
    heading = Mo.to_3x3().col[2] * -1
    qz, lz = zenith(heading, 28.0)
    for f in range(b - W, b):
        Ms, ls = shot_pose(i - 1, f)
        u = (f - (b - W) + 1) / float(W); e = u * u
        q = Ms.to_quaternion().slerp(qz, e)
        M2 = q.to_matrix().to_4x4(); M2.translation = Ms.translation
        poses[f] = (M2, ls + (lz - ls) * e)

# ---------------------------------------------------------------- the camera
cd = bpy.data.cameras.new("CAM"); cam = bpy.data.objects.new("CAM", cd)
sc.collection.objects.link(cam)
cd.sensor_fit = shots[0][2].data.sensor_fit; cd.sensor_width = shots[0][2].data.sensor_width
cd.clip_start = 0.05; cd.clip_end = 600.0
cd.dof.use_dof = False
cam.rotation_mode = 'QUATERNION'
prev = None
for f in range(F0, F1 + 1):
    M, lens = poses[f]
    q = M.to_quaternion()
    if prev is not None and prev.dot(q) < 0:
        q = -q
    prev = q
    cam.location = M.translation; cam.rotation_quaternion = q; cd.lens = lens
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_quaternion", frame=f)
    cd.keyframe_insert("lens", frame=f)
for idb in (cam, cd):
    for fc in fcurves(idb):
        for k in fc.keyframe_points:
            k.interpolation = 'LINEAR'

# catchlight (all 20 were identical): one, riding on CAM
cl = OB["Catch_1a"]; cl.parent = cam; cl.matrix_parent_inverse = Matrix.Identity(4)
cl.location = (0.08, 0.1, 0.0)

# white flashes: exposure ramps up to white and back
for i in range(1, len(shots)):
    if TR[i] != "flash":
        continue
    b = starts[i]
    vs = sc.view_settings
    for f, ex in ((b - WF - 1, BASE_EXPO), (b - 2, BASE_EXPO + 7.0), (b + 1, BASE_EXPO + 7.0), (b + WF, BASE_EXPO)):
        vs.exposure = ex; vs.keyframe_insert("exposure", frame=f)
vs = sc.view_settings; vs.exposure = BASE_EXPO

# unbind the shot cameras and delete them (markers stay as beat labels)
for m in sc.timeline_markers:
    m.camera = None
for n, f, c in shots:
    for ch in list(c.children):
        if ch is not cl:
            bpy.data.objects.remove(ch, do_unlink=True)
    bpy.data.objects.remove(c, do_unlink=True)
for c in list(bpy.data.cameras):
    if c.users == 0:
        bpy.data.cameras.remove(c)
sc.camera = cam
print("TRANSITIONS", {shots[i][0]: (starts[i], TR[i]) for i in TR})
bpy.ops.wm.save_as_mainfile(filepath=out, compress=True)
print("CAMERA_OK", out)
