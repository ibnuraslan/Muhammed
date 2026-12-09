# The ONE camera (exec'd by 02_animate.py): three continuous runs joined by two plunges through brown water
# (A -> memory B at b5, B -> A at b6). Keys: (frame, position, look-at). PCHIP per axis, keyed every 2 frames.
b = BF
S1 = [  # A: the dining room filling with clean water, out through the open east window, the river, the sign, the dive
    (1, (-2.3, 0.45, 0.80), (0.0, 2.6, 0.95)), (60, (-1.7, 0.85, 0.92), (0.1, 2.7, 1.15)), (130, (-0.95, 1.25, 1.28), (0.3, 2.9, 1.45)),
    (210, (-0.25, 1.70, 1.50), (0.3, 2.9, 1.52)), (290, (0.85, 1.55, 1.38), (0.0, 2.6, 1.2)), (b["b2"], (0.35, 1.75, 1.32), (0.05, 2.45, 1.15)),
    (440, (-0.45, 1.85, 1.15), (-1.3, 1.4, 0.80)), (490, (-1.45, 1.55, 1.05), (-2.2, 1.0, 0.75)), (520, (-0.7, 1.0, 1.45), (0.5, 2.6, 1.6)),
    (560, (1.4, 2.0, 1.85), (5.2, 4.1, 2.0)), (588, (3.6, 3.85, 2.05), (8.0, 4.1, 2.0)), (604, (5.15, 4.1, 2.1), (9.5, 3.7, 1.7)),
    (640, (8.4, 3.3, 2.6), (12.0, -1.0, 1.0)), (680, (8.0, -6.0, 4.4), (3.6, 1.0, 2.6)), (720, (3.6, -10.4, 4.6), (2.6, 0.0, 3.6)),
    (775, (4.3, -9.6, 4.2), (3.0, 0.5, 3.0)), (805, (7.6, -5.4, 2.0), (8.4, 4.0, 1.0)), (832, (8.5, -2.7, 1.2), (9.0, 3.0, 0.6)),
    (b["b5"] - 1, (8.8, -1.7, 0.55), (9.0, 2.5, 0.2))]
S2 = [  # B: the memory, the surge bursts the doors and wrecks the room; the water rises over the lens
    (b["b5"], (100.4, -4.3, 0.55), (100.0, 0.0, 0.9)), (b["b5"] + 9, (100.35, -4.0, 1.25), (100.0, 0.0, 1.0)),
    (b["b5"] + 31, (100.2, -3.0, 1.5), (100.0, 1.0, 1.0)), (b["b5"] + 62, (100.0, -0.6, 1.62), (99.9, 3.0, 1.0)),
    (b["b5"] + 88, (99.8, 1.2, 1.75), (99.0, 4.5, 0.8)), (b["b5"] + 146, (98.6, 2.4, 2.0), (96.8, 4.8, 0.9)),
    (b["b5"] + 206, (101.4, 2.2, 2.1), (103.0, 5.0, 0.9)), (b["b5"] + 276, (100.5, 2.9, 1.95), (100.5, 6.5, 1.0)),
    (b["b6"] - 22, (100.4, 2.6, 1.7), (100.4, 5.0, 1.3)), (b["b6"] - 1, (100.4, 2.5, 1.1), (100.4, 5.0, 1.0))]
S3 = [  # A again: he fills it first; the cross-section; the river drops; the pump; the room dries; open again
    (b["b6"], (-2.0, 0.8, 1.05), (0.3, 2.9, 1.2)), (b["b6"] + 66, (-1.3, 1.1, 1.3), (0.2, 2.9, 1.42)),
    (b["b6"] + 146, (-0.4, 1.4, 1.55), (0.3, 2.9, 1.55)), (b["b6"] + 226, (0.75, 1.5, 1.6), (0.2, 2.8, 1.45)),
    (1484, (0.5, 1.3, 1.45), (0.0, 2.45, 0.75)), (b["b7"], (0.3, 1.25, 1.6), (0.3, 2.9, 1.4)),
    (b["b7"] + 42, (0.3, -0.6, 1.95), (0.3, 2.9, 1.2)), (b["b7"] + 120, (0.0, -14.0, 3.2), (0.0, 3.0, 0.8)),
    (b["b7"] + 165, (0.2, -12.5, 3.0), (0.6, 3.0, 0.8)), (b["b7"] + 240, (4.0, -4.2, 1.6), (5.15, 1.0, 0.6)),
    (b["b7"] + 340, (7.4, -3.7, 1.8), (5.6, 1.5, 0.6)), (b["b7"] + 430, (2.0, -7.6, 2.4), (2.0, 2.5, 0.8)),
    (b["b8"], (0.5, -10.5, 2.8), (0.5, 3.0, 0.6)), (b["b8"] + 80, (3.5, -9.2, 2.6), (3.5, 3.0, 0.5)),
    (b["b8"] + 160, (7.9, -1.9, 1.6), (6.0, 4.0, 0.4)), (b["b8"] + 222, (3.5, -2.6, 1.9), (1.5, 3.5, 0.4)),
    (b["b9"] - 2, (0.3, -0.6, 1.6), (0.3, 2.9, 1.3)), (b["b9"] + 10, (0.3, 0.45, 1.6), (0.3, 2.9, 1.35)),
    (b["b9"] + 40, (-0.8, 1.55, 1.7), (0.3, 2.9, 1.6)), (b["b10"], (0.6, 1.2, 1.6), (0.3, 2.9, 1.55)),
    (b["b10"] + 50, (0.3, 1.0, 1.6), (0.3, 2.9, 1.4)), (b["b10"] + 105, (0.3, -1.2, 1.9), (0.6, 2.9, 1.8)),
    (F_END, (2.3, -9.6, 3.4), (2.2, 0.0, 3.3))]
def run(keys):
    fr = [k[0] for k in keys]
    P = [pchip([(k[0], k[1][i]) for k in keys]) for i in range(3)]
    T = [pchip([(k[0], k[2][i]) for k in keys]) for i in range(3)]
    for f in list(range(fr[0], fr[-1], 2)) + [fr[-1]]:
        cam.location = [P[i](f) for i in range(3)]; tgt.location = [T[i](f) for i in range(3)]
        cam.keyframe_insert("location", frame=f); tgt.keyframe_insert("location", frame=f)
for seg in (S1, S2, S3): run(seg)
for o in (cam, tgt):
    for fc in iter_fcurves(o.animation_data.action):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
# the two jumps happen between consecutive frames inside brown water: make them hard (CONSTANT on the last key of a run)
for o in (cam, tgt):
    for fc in iter_fcurves(o.animation_data.action):
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) in (b["b5"] - 1, b["b6"] - 1): kp.interpolation = 'CONSTANT'
# lens: 24 mm, a little longer on the sign and on the faces
for f, l in ((1, 22), (130, 26), (300, 24), (b["b3"], 20), (700, 26), (790, 22), (b["b5"], 20), (b["b6"], 24), (b["b6"] + 146, 28), (b["b7"] + 40, 24),
             (b["b7"] + 120, 22), (b["b8"] + 222, 22), (b["b9"] + 40, 26), (b["b10"] + 50, 28), (b["b10"] + 105, 22), (F_END, 24)):
    cd.lens = l; cd.keyframe_insert("lens", frame=f)
# A front doors: closed while it fills (b1-b6), open once the front is hidden for the section (for the open restaurant at the end)
for k, sgn in ((0, 1), (1, -1)):
    d = O["A_Door%d" % k]; d.rotation_mode = 'XYZ'
    d.rotation_euler = (0, 0, 0); d.keyframe_insert("rotation_euler", frame=1); d.keyframe_insert("rotation_euler", frame=b["b7"] + 60)
    d.rotation_euler = (0, 0, math.radians(sgn * 95)); d.keyframe_insert("rotation_euler", frame=b["b7"] + 61)
