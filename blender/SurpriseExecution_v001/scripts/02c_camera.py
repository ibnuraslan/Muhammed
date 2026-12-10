# exec'd by 02_animate.py: the ONE camera (CAM_Film), baked per frame from PCHIP-interpolated positions and yaw/pitch
# (no overshoot, level horizon), focus distance keyed to the subject, f-stop and lens keyed. The court -> cell switch is the
# matched calendar dive: the cell keys start with the court keys transformed by M_CELL @ M_COURT^-1 (identical calendars).
import math
from mathutils import Vector, Matrix
CAMD = bpy.data.cameras.new("CAM_Film"); CAM = bpy.data.objects.new("CAM_Film", CAMD); sc.collection.objects.link(CAM)
sc.camera = CAM; CAMD.sensor_fit = 'AUTO'; CAMD.sensor_width = 36; CAMD.clip_start = 0.02; CAMD.clip_end = 60
CAMD.dof.use_dof = True
CAM.rotation_mode = 'XYZ'
TCAL = Matrix.Translation((X0 + 1.55, 2.575, 2.05))
CCAL = Matrix.Translation((-1.575, -0.15, 1.48)) @ Matrix.Rotation(math.radians(90), 4, 'Z')
TMATCH = CCAL @ TCAL.inverted()
PH = Vector((X0, -0.96, 1.63))          # prisoner's eyes at the dock (probed)
JH = Vector((X0, 1.43, 1.68))           # judge's eyes (probed)
def cc(d): return card_c(d)
def cx(d, dist, dy=0.0, dz=0.0): p = cc(d); return (p.x + dist, p.y + dy, p.z + dz)
WED_T = Vector((X0 + 1.55, 2.565, 2.04))
# (frame, loc, target, lens, fstop)
COURT = [
    (1,   (X0 - 0.27, 0.68, 1.31), (X0 - 0.42, 1.10, 1.28), 45, 2.8),
    (14,  (X0 - 0.29, 0.69, 1.30), (X0 - 0.42, 1.10, 1.28), 50, 2.8),
    (40,  (X0 - 0.16, 0.30, 1.40), (X0 - 0.12, 1.10, 1.26), 26, 5.6),
    (92,  (X0 - 0.05, 0.24, 1.50), (X0 - 0.04, 1.60, 1.36), 26, 5.6),
    (114, (X0 - 0.03, 0.22, 1.52), (X0 - 0.03, 1.60, 1.38), 26, 5.6),
    (121, (X0 + 0.00, 0.23, 1.55), (X0 + 1.6, 0.6, 1.55), 30, 5.6),       # whip (turning right through empty air)
    (130, (X0 + 0.03, 0.22, 1.60), PH, 35, 4.0),
    (165, (X0 + 0.03, -0.42, 1.64), PH, 50, 2.8),
    (205, (X0 + 0.22, -0.50, 1.66), PH, 50, 2.8),
    (236, (X0 + 0.30, -0.45, 1.72), PH, 45, 2.8),
    (252, (X0 + 0.55, -0.40, 1.95), JH, 40, 4.0),
    (264, (X0 + 0.62, -0.38, 2.02), JH, 40, 4.0),        # rises in front of him (never behind his head)
    (330, (X0 + 0.95, -0.40, 1.98), (X0 + 1.55, 2.575, 2.05), 35, 5.6),
    (370, (X0 + 0.55, 0.30, 1.80), JH, 50, 4.0),
    (420, (X0 + 0.22, 0.80, 1.72), JH, 50, 2.8),
    (446, (X0 + 0.85, 0.70, 1.95), WED_T, 35, 4.0),     # out to the right, clear of the chair back
    (470, (X0 + 0.60, 0.85, 1.92), WED_T, 40, 4.0),
    (560, (X0 + 1.55, 1.55, 2.05), WED_T, 40, 4.0),
    (609, (X0 + 1.55, 2.02, 2.045), WED_T, 50, 4.0),
]
def tm(p): return TMATCH @ Vector(p)
CELL0 = [(f, tm(l), tm(t), ln, fs_) for (f, l, t, ln, fs_) in COURT if f >= 470]
E = Vector((-0.455, 0.85, 1.24))         # his eyes seated (probed)
EF = Vector((-0.94, -0.34, 0))           # his facing (toward the calendar)
def face(dist, side=0.0, dz=0.03):
    s_ = Vector((-EF.y, EF.x, 0)); return tuple(E + EF * dist + s_ * side + Vector((0, 0, dz)))
WIDE_L, WIDE_T = (0.35, -0.45, 1.42), (-0.95, 0.50, 1.28)
OTS_L = (-0.08, 1.00, 1.47)
ER = Vector((-0.34, 1.46, 1.34))         # eyes reclined
ES = Vector((-0.35, 0.755, 1.665))       # eyes standing
CELL = CELL0[:-1] + [(609.5, CELL0[-1][1], CELL0[-1][2], 50, 4.0)] + [
    (650,  (-1.00, -0.10, 1.48), (-1.575, -0.05, 1.45), 30, 5.6),
    (700,  WIDE_L, WIDE_T, 24, 5.6),
    (760,  (0.25, -0.25, 1.40), (-0.70, 0.65, 1.26), 26, 5.6),
    (792,  face(0.70, -0.10), E, 40, 4.0),
    (855,  face(0.62, -0.06), E, 40, 4.0),
    (878,  cx("THU", 0.62, -0.05), cc("THU"), 35, 5.6),
    (930,  cx("THU", 0.55, 0.05), cc("THU"), 35, 5.6),
    (952,  cx("FRI", 0.62, -0.05), cc("FRI"), 35, 5.6),
    (1005, cx("FRI", 0.52, 0.03), cc("FRI"), 35, 5.6),
    (1030, OTS_L, cc("FRI"), 30, 5.6),
    (1090, (-0.12, 0.92, 1.45), cc("FRI"), 32, 5.6),
    (1115, face(0.55, -0.05), E, 45, 4.0),
    (1170, face(0.42, -0.02), E, 50, 4.0),
    (1194, face(0.30, 0.0, 0.01), E, 50, 5.6),
    (1255, face(0.28, 0.01, 0.01), E, 50, 5.6),
    (1272, WIDE_L, WIDE_T, 24, 5.6),
    (1335, (0.15, -0.30, 1.42), (-1.0, 0.55, 1.35), 26, 5.6),
    (1362, cx("FRI", 0.62, -0.02), cc("FRI"), 35, 5.6),
    (1420, cx("FRI", 0.48, 0.02), cc("FRI"), 35, 5.6),
    (1462, face(0.55, -0.08), E, 40, 4.0),
    (1500, face(0.50, -0.05), E, 40, 4.0),
    (1530, WIDE_L, WIDE_T, 24, 5.6),
    (1600, (0.20, -0.20, 1.45), (-1.0, 0.30, 1.35), 26, 5.6),
    (1628, OTS_L, cc("WED"), 30, 5.6),
    (1662, cx("WED", 0.62, 0.05), cc("WED"), 35, 5.6),
    (1722, cx("WED", 0.55, 0.12), cc("WED"), 35, 5.6),
    (1748, (0.30, -0.45, 1.45), (-0.75, 0.55, 1.33), 22, 5.6),
    (1830, (0.35, -0.35, 1.45), (-0.75, 0.55, 1.30), 22, 5.6),
    (1852, face(0.55, -0.06), E, 40, 4.0),
    (1890, face(0.50, -0.04), E, 40, 4.0),
    (1912, cx("THU", 0.62, 0.0), cc("THU"), 35, 5.6),
    (1946, cx("THU", 0.58, 0.0), cc("THU"), 35, 5.6),
    (1978, cx("THU", 1.00, -0.05, 0.03), cc("THU"), 30, 5.6),
    (2005, WIDE_L, WIDE_T, 24, 5.6),
    (2060, (0.20, -0.30, 1.42), (-0.9, 0.55, 1.30), 26, 5.6),
    (2085, face(0.55, -0.06), E, 40, 4.0),
    (2140, face(0.50, -0.04), E, 40, 4.0),
    (2165, OTS_L, cc("WED"), 32, 5.6),                   # over his shoulder: the cascade burns behind his head
    (2240, (-0.06, 1.02, 1.47), cc("TUE"), 32, 5.6),
    (2315, (-0.04, 1.04, 1.47), cc("MON"), 32, 5.6),
    (2365, (0.00, 1.02, 1.48), (-1.575, -0.55, 1.45), 30, 5.6),
    (2410, (0.55, -1.05, 1.55), (-1.0, 0.25, 1.30), 24, 5.6),
    (2480, (0.45, -0.85, 1.50), (-0.9, 0.55, 1.25), 24, 5.6),
    (2580, (0.30, 0.10, 1.55), ER, 35, 5.6),
    (2700, (-0.12, 0.50, 1.42), ER, 40, 5.6),
    (2780, (-0.15, 0.45, 1.20), (0.10, 1.80, 2.20), 28, 5.6),
    (2826, (0.00, 0.35, 1.30), (0.55, 1.7, 1.6), 28, 5.6),
    (2846, (0.15, 0.20, 1.40), (1.60, -0.25, 1.15), 24, 5.6),         # whip to the door as it bangs
    (2880, (-0.30, -0.70, 1.55), (0.80, 0.10, 1.30), 24, 5.6),
    (2925, (-0.55, -0.90, 1.62), (0.0, 0.75, 1.25), 24, 5.6),
    (2975, (-0.25, -0.30, 1.52), (-0.35, 1.00, 1.25), 26, 5.6),
    (3020, (-0.35, -0.10, 1.62), ES, 35, 4.0),
    (3070, (-0.35, 0.40, 1.67), ES, 50, 4.0),
    (3125, (-0.35, 0.36, 1.66), ES, 50, 4.0),
    (3160, (-0.85, -0.50, 1.64), (-0.15, 0.55, 1.50), 28, 5.6),        # aside: the procession passes to the right
    (3200, (-0.95, -0.90, 1.62), (0.40, 0.20, 1.50), 24, 5.6),
    (3250, (-0.60, -0.85, 1.55), (-1.3, 0.05, 1.45), 26, 5.6),
    (3330, cx("WED", 1.55, -0.55, 0.05), cc("WED"), 24, 5.6),                # empty cell, door open, scorched board
    (3480, cx("WED", 1.20, -0.35, 0.03), cc("WED"), 26, 5.6),
    (3620, cx("WED", 0.80, -0.05), cc("WED"), 32, 5.6),
    (3722, cx("WED", 0.68, 0.0), cc("WED"), 35, 5.6),
    (END,  cx("WED", 0.62, 0.0), cc("WED"), 35, 5.6),
]
def angles(loc, tgt):
    d = Vector(tgt) - Vector(loc); yaw = math.atan2(-d.x, d.y); pitch = math.atan2(d.z, Vector((d.x, d.y)).length)
    return yaw, pitch, d.length
def bake(keys, f0, f1, frames=None):
    ks = []; prev = None
    for (f, l, t, ln, fstop) in keys:
        yw, pt, dist = angles(l, t)
        if prev is not None:
            while yw - prev > math.pi: yw -= 2 * math.pi
            while yw - prev < -math.pi: yw += 2 * math.pi
        prev = yw; ks.append((f, Vector(l), yw, pt, dist, ln, fstop))
    fx = pchip([(k[0], k[1].x) for k in ks]); fy = pchip([(k[0], k[1].y) for k in ks]); fz = pchip([(k[0], k[1].z) for k in ks])
    fyaw = pchip([(k[0], k[2]) for k in ks]); fpit = pchip([(k[0], k[3]) for k in ks]); fd = pchip([(k[0], k[4]) for k in ks])
    fl = pchip([(k[0], k[5]) for k in ks]); ff = pchip([(k[0], k[6]) for k in ks])
    for f in (frames or range(f0, f1 + 1)):
        CAM.location = (fx(f), fy(f), fz(f))
        CAM.rotation_euler = (math.pi / 2 + fpit(f), 0.0, fyaw(f))
        CAMD.lens = fl(f); CAMD.dof.aperture_fstop = ff(f); CAMD.dof.focus_distance = fd(f)
        CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_euler", frame=f)
        CAMD.keyframe_insert("lens", frame=f); CAMD.dof.keyframe_insert("aperture_fstop", frame=f); CAMD.dof.keyframe_insert("focus_distance", frame=f)
bake(COURT, 1, 609)
bake(CELL, 0, 0, frames=[609.5] + list(range(610, END + 1)))
for d_ in (CAM, CAMD):
    for fc in iter_fcurves(d_.animation_data.action):
        for kp in fc.keyframe_points:
            kp.interpolation = 'CONSTANT' if abs(kp.co.x - 609) < 0.01 else 'LINEAR'
# check the yaw step per frame (whips <= 60 deg/frame)
mx = 0.0; prev = None
for f in range(1, END + 1):
    fs(f); r = CAM.rotation_euler.z
    if prev is not None and f != 610: mx = max(mx, abs(math.degrees(r - prev)))
    prev = r
log("CAM max yaw step deg/frame", round(mx, 1))
# VO: none yet (the client VO replaces the 2.4 wps blocking); the frame range covers the scripted words
sc.frame_start, sc.frame_end = 1, END
sc.render.filepath = "//render/SurpriseExecution_v001_####"
sc.render.image_settings.file_format = 'PNG'
