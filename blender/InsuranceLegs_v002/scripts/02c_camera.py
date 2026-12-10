"""InsuranceLegs v002: the ONE camera (exec'd at the end of 02_animate.py). One continuous path through every set:
the ER -> out of the corridor window -> the night road behind the bike -> ahead into town and in through the scan-room
window -> out of that window to the thermometer -> across the street under the rising garage door -> up past the bulb
through the skylight -> over the roof and in through the office window. Monotone (PCHIP) interpolation per axis, so the
path never overshoots into a wall; a level horizon (track to the look target, world up). DOF focuses on the target."""
import bpy, math
from mathutils import Vector
sc = bpy.context.scene
cam_d = bpy.data.cameras.new("CAM_Film"); cam_d.lens = 26; cam_d.clip_start = 0.01; cam_d.clip_end = 900
cam_d.sensor_fit = 'AUTO'; cam_d.sensor_width = 36
cam_d.dof.use_dof = True; cam_d.dof.aperture_blades = 7
CAM = bpy.data.objects.new("CAM_Film", cam_d); sc.collection.objects.link(CAM); sc.camera = CAM
CAM.rotation_mode = 'XYZ'
V = Vector
def bk(f, off):
    fs(f); return Vector(O["Moto"].matrix_world.translation) + V(off)
D = DTOP
K = [
    (1, lambda: V((0.45, gy(1) - 1.6, 1.75)), lambda: V((0.0, gy(1) + 0.55, 1.05)), 20),
    (60, lambda: V((0.45, gy(60) - 2.3, 0.62)), lambda: V((0.0, gy(60) + 0.3, 1.02)), 21),
    (130, lambda: V((1.2, gy(130) - 0.95, 1.4)), lambda: V((0.0, gy(130) + 0.45, 1.05)), 24),
    (200, lambda: V((1.3, gy(200) + 0.3, 1.6)), lambda: V((0.0, gy(200) + 0.8, 1.18)), 26),
    (262, lambda: V((1.3, gy(262) + 0.05, 1.65)), lambda: V((0.0, gy(262) + 0.6, 1.15)), 24),
    (330, lambda: V((0.95, -7.0, 1.65)), lambda: V((0.0, -9.2, 1.35)), 24),
    (430, lambda: V((0.35, -7.3, 1.55)), lambda: V((0.0, -9.0, 1.55)), 24),
    (446, lambda: V((0.32, -7.6, 1.8)), lambda: V((0.0, -8.8, 2.3)), 28),
    (458, lambda: V((0.3, -8.0, 2.0)), lambda: V((0.0, -8.8, 2.42)), 28),
    (466, lambda: V((1.0, -7.6, 2.05)), lambda: V((6.0, -7.5, 1.8)), 24),
    (474, lambda: V((1.95, -7.5, 2.0)), lambda: V((12.0, -9.0, 1.4)), 24),
    (490, lambda: V((12.8, -10.5, 1.45)), lambda: bk(490, (0, 0, 1.0)), 24),
    (508, lambda: V((14.3, -7.4, 1.3)), lambda: bk(508, (0, 0.3, 1.0)), 26),
    (528, lambda: V((14.9, -3.3, 1.2)), lambda: bk(528, (0, 0, 1.0)), 26),
    (545, lambda: bk(545, (0.25, -2.1, 1.1)), lambda: bk(545, (0, -0.9, 1.05)), 28),
    (575, lambda: bk(575, (0.45, -2.6, 1.0)), lambda: bk(575, (0, -0.5, 1.05)), 24),
    (615, lambda: bk(615, (1.3, -0.7, 0.85)), lambda: bk(615, (0.1, 0.1, 0.95)), 28),
    (650, lambda: bk(650, (1.6, -1.2, 1.45)), lambda: bk(650, (0.1, -0.6, 1.2)), 28),
    (712, lambda: bk(712, (1.5, -0.7, 1.5)), lambda: bk(712, (0.05, -0.4, 1.25)), 28),
    (750, lambda: bk(750, (1.05, 0.05, 1.3)), lambda: bk(750, (0.0, -0.05, 1.32)), 30),
    (775, lambda: bk(775, (0.95, 1.1, 1.45)), lambda: bk(775, (0.0, -0.05, 1.42)), 28),
    (792, lambda: bk(792, (0.6, 3.0, 2.6)), lambda: bk(792, (0.0, 0.5, 1.2)), 24),
    (803, lambda: V((15.0, 68.5, 2.2)), lambda: V((6.0, 71.8, 1.7)), 22),
    (812, lambda: V((12.0, 71.9, 1.7)), lambda: V((6.0, 71.8, 1.6)), 24),
    (824, lambda: V((8.0, 71.9, 1.6)), lambda: V((4.0, 72.2, 1.6)), 24),
    (845, lambda: V((6.0, 71.8, 1.62)), lambda: V((3.2, 72.3, 1.6)), 24),
    (870, lambda: V((4.6, 71.0, 1.62)), lambda: V((2.6, 72.8, 1.62)), 26),
    (905, lambda: V((2.2, 71.6, 1.65)), lambda: V((3.15, 72.55, 1.6)), 26),
    (990, lambda: V((2.3, 71.5, 1.62)), lambda: V((3.2, 72.5, 1.62)), 27),
    (1060, lambda: V((2.0, 71.25, 1.68)), lambda: V((2.95, 72.65, 1.6)), 24),
    (1150, lambda: V((2.05, 71.2, 1.66)), lambda: V((3.0, 72.65, 1.6)), 24),
    (1215, lambda: V((2.6, 71.0, 1.65)), lambda: V((3.8, 72.35, 1.55)), 26),
    (1252, lambda: V((3.5, 70.9, 1.65)), lambda: V((4.3, 72.4, 1.6)), 26),
    (1290, lambda: V((4.0, 72.2, 1.75)), lambda: V((6.0, 72.0, 1.7)), 30),
    (1312, lambda: V((4.3, 72.6, 1.8)), lambda: V((9.0, 71.0, 2.05)), 45),
    (1388, lambda: V((4.4, 72.55, 1.82)), lambda: V((9.0, 71.0, 2.05)), 55),
    (1398, lambda: V((4.65, 72.45, 2.02)), lambda: V((9.0, 71.0, 2.05)), 44),
    (1406, lambda: V((5.3, 72.2, 2.06)), lambda: V((9.0, 71.0, 2.05)), 34),
    (1413, lambda: V((6.4, 71.8, 2.06)), lambda: V((9.0, 71.0, 2.0)), 28),
    (1424, lambda: V((8.55, 70.3, 2.1)), lambda: V((14.0, 70.0, 1.5)), 24),
    (1444, lambda: V((13.5, 69.9, 1.4)), lambda: V((22.3, 70.0, 0.9)), 24),
    (1462, lambda: V((17.0, 70.05, 1.02)), lambda: V((22.3, 70.0, 0.75)), 24),
    (1490, lambda: V((19.7, 70.3, 0.95)), lambda: V((22.4, 70.0, 0.7)), 24),
    (1625, lambda: V((20.85, 69.35, 0.85)), lambda: V((22.3, 70.0, 0.55)), 26),
    (1700, lambda: V((20.9, 69.4, 1.3)), lambda: V((22.7, 70.0, 1.3)), 26),
    (1760, lambda: V((21.15, 70.4, 1.45)), lambda: V((22.85, 70.0, 1.45)), 28),
    (1830, lambda: V((21.4, 69.7, 1.45)), lambda: V((23.2, 70.0, 1.55)), 28),
    (1900, lambda: V((21.75, 69.85, 1.4)), lambda: V((22.75, 70.0, 1.35)), 30),
    (1950, lambda: V((21.9, 69.9, 1.38)), lambda: V((22.72, 70.0, 1.36)), 32),
    (1965, lambda: V((22.3, 69.6, 2.3)), lambda: V((22.75, 70.0, 0.9)), 26),
    (1976, lambda: V((21.95, 69.9, 3.3)), lambda: V((22.7, 70.0, 0.9)), 26),
    (1984, lambda: V((22.4, 70.0, 4.0)), lambda: V((28.7, 70.0, 2.2)), 24),
    (1990, lambda: V((25.5, 70.0, 3.8)), lambda: V((28.9, 70.0, 1.8)), 24),
    (1996, lambda: V((27.0, 70.0, 3.2)), lambda: V((29.0, 70.0, 1.7)), 24),
    (2004, lambda: V((28.0, 70.0, 1.75)), lambda: V((31.5, 69.8, 1.3)), 24),
    (2034, lambda: V((29.6, 70.35, 1.4)), lambda: V((32.0, 69.6, 1.25)), 24),
    (2060, lambda: V((30.6, 70.6, 1.3)), lambda: V((32.0, 69.58, 1.2)), 24),
    (2100, lambda: V((31.0, 70.05, 1.25)), lambda: V((32.0, 69.58, 1.35)), 26),
    (2130, lambda: V((31.95, 70.32, 1.38)), lambda: V((32.0, 69.58, 1.45)), 28),
    (2160, lambda: V((33.05, 70.1, 1.3)), lambda: V((32.0, 69.58, 1.4)), 26),
    (2215, lambda: V((32.5, 70.1, 1.4)), lambda: V((32.0, 69.58, 1.38)), 28),
    (2268, lambda: V((32.4, 70.15, 1.42)), lambda: V((32.0, 69.58, 1.38)), 30),
    (2300, lambda: V((33.6, 68.4, 1.6)), lambda: V((32.0, 70.2, 1.0)), 22),
    (2340, lambda: V((32.75, 70.35, 1.3)), lambda: V((32.0, 69.6, 1.15)), 26),
    (2365, lambda: V((32.6, 70.25, 1.25)), lambda: V((32.05, 70.55, 0.88)), 26),
    (2405, lambda: V((32.02, 70.45, D + 0.6)), lambda: V((32.02, 70.62, D)), 35),
    (2450, lambda: V((32.02, 70.5, D + 0.45)), lambda: V((32.02, 70.62, D)), 35),
    (2462, lambda: V((32.04, 70.26, 1.3)), lambda: V((32.0, 70.3, 1.3)), 32),
    (2478, lambda: V((32.05, 70.25, 1.25)), lambda: V((32.0, 69.58, 1.2)), 30),
    (2496, lambda: V((32.1, 70.3, 1.3)), lambda: V((32.0, 69.6, 1.2)), 30),
    (2522, lambda: V((32.6, 70.05, 1.4)), lambda: V((31.95, 70.75, 1.15)), 26),
    (2537, lambda: V((32.05, 70.12, 1.16)), lambda: V((32.0, 70.6, D + 0.15)), 28),
    (2546, lambda: V((32.04, 70.16, 1.08)), lambda: V((32.0, 70.6, D)), 30),
    (2575, lambda: V((32.05, 70.18, 1.09)), lambda: V((32.0, 70.6, D)), 30),
    (2605, lambda: V((32.5, 70.3, 1.25)), lambda: V((32.05, 70.75, 0.95)), 26),
    (2662, lambda: V((32.45, 70.45, 1.2)), lambda: V((32.1, 70.8, D)), 26),
    (2682, lambda: V((32.3, 70.35, 1.3)), lambda: V((32.0, 69.6, 1.25)), 28),
    (2705, lambda: V((32.3, 70.3, 1.25)), lambda: V((32.0, 69.58, 1.22)), 30),
    (END, lambda: V((32.0, 70.1, 1.1)), lambda: V((31.97, 69.6, 1.25)), 32),
]
def anchor_w(f):
    return smoothstep((f - 522) / 23.0) * (1 - smoothstep((f - 792) / 12.0))
def anchor(f):
    w = anchor_w(f)
    return bk(f, (0, 0, 0)) * w if w > 0 else Vector((0, 0, 0))
EV = []
for f, l, t, le in K:
    a_ = anchor(f); EV.append((f, l() - a_, t() - a_, le))
def pch_v(keys):
    fx = [pchip([(f, v[i]) for f, v in keys]) for i in range(3)]
    return lambda x: Vector((fx[0](x), fx[1](x), fx[2](x)))
P = pch_v([(f, l) for f, l, t, le in EV]); Tg = pch_v([(f, t) for f, l, t, le in EV]); Lf = pchip([(f, le) for f, l, t, le in EV])
CAMLOG = {}
for f in range(1, END + 1):
    a_ = anchor(f); loc = P(f) + a_; tgt = Tg(f) + a_; d = tgt - loc
    q = d.to_track_quat('-Z', 'Y')
    CAM.location = loc; CAM.rotation_euler = q.to_euler('XYZ', CAM.rotation_euler)
    cam_d.lens = Lf(f); cam_d.dof.focus_distance = max(0.05, d.length)
    cam_d.dof.aperture_fstop = 5.6 if d.length < 1.2 else 8.0
    for dp in ("location", "rotation_euler"): CAM.keyframe_insert(dp, frame=f)
    cam_d.keyframe_insert("lens", frame=f); cam_d.dof.keyframe_insert("focus_distance", frame=f); cam_d.dof.keyframe_insert("aperture_fstop", frame=f)
    CAMLOG[f] = (tuple(round(x, 3) for x in loc), tuple(round(x, 3) for x in tgt))
for o in (CAM, cam_d):
    for fc in iter_fcurves(o.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.15
sc.cycles.volume_step_rate = 4.0; sc.cycles.volume_max_steps = 64
print("CAMERA baked 1..", END)
