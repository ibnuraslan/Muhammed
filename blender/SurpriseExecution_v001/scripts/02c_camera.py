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
    (1,   (X0 - 0.10, 1.00, 1.31), (X0 - 0.25, 1.42, 1.28), 45, 2.8),
    (14,  (X0 - 0.12, 1.01, 1.30), (X0 - 0.25, 1.42, 1.28), 50, 2.8),
    (40,  (X0 - 0.08, 0.30, 1.40), (X0 - 0.04, 1.10, 1.26), 26, 5.6),
    (92,  (X0 + 0.02, 0.24, 1.50), (X0 + 0.04, 1.60, 1.36), 26, 5.6),
    (114, (X0 + 0.03, 0.22, 1.52), (X0 + 0.05, 1.60, 1.38), 26, 5.6),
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
def OTS(d, lens=24, dz=0.0, back=0.0):              # over his right shoulder: head + shoulders big in the foreground (>1/4 frame), the board beyond
    return ((0.05 + back, 1.25 + back * 0.4, 1.38 + dz), Vector((-0.45, 0.85, 1.28)).lerp(cc(d), 0.7), lens, 5.6)
def SH(f, spec): l, t, ln, fs_ = spec; return (f, l, t, ln, fs_)
WED_C = cc("WED")
def END_OTS(dx, lens): return ((0.05 - dx, 1.18 - dx * 0.6, 1.80 - dx * 0.1), WED_C + Vector((0.30 - dx * 1.5, 0.30 - dx * 1.5, -0.05)), lens, 5.6)
# every framing is a pair of keys (arrive, leave) with <=15-frame transits between them: no stretch over 0.5 s without him
CELL = CELL0[:-1] + [(609.5, CELL0[-1][1], CELL0[-1][2], 50, 4.0)] + [
    (640,  (-1.05, -0.12, 1.48), cc("WED"), 30, 5.6),
    (655,  WIDE_L, WIDE_T, 24, 5.6),
    (760,  (0.25, -0.25, 1.40), (-0.70, 0.65, 1.26), 26, 5.6),
    (775,  face(0.70, -0.10), E, 40, 4.0),
    (866,  face(0.60, -0.06), E, 40, 4.0),
    (870, (0.15, 0.45, 1.45), E, 30, 5.6),                      # around his right side (never through his head)
    SH(875, OTS("THU")), SH(940, OTS("THU", 34, 0.01)),
    SH(952, OTS("FRI", 34)), SH(1010, OTS("FRI", 36, 0.01)), (1017, (0.15, 0.45, 1.45), E, 30, 5.6),
    (1025, face(0.55, -0.05), E, 45, 4.0),
    (1170, face(0.42, -0.02), E, 50, 4.0),
    (1185, face(0.30, 0.0, 0.01), E, 50, 5.6),
    (1255, face(0.28, 0.01, 0.01), E, 50, 5.6),
    (1262, (0.15, 0.45, 1.45), E, 30, 5.6),                      # around his right side (never through his head)
    SH(1270, OTS("FRI", 24)), SH(1350, OTS("FRI", 24, 0.01)),
    SH(1365, OTS("FRI", 38)), SH(1440, OTS("FRI", 40, 0.01)), (1447, (0.15, 0.45, 1.45), E, 30, 5.6),
    (1455, face(0.55, -0.08), E, 40, 4.0),
    (1505, face(0.50, -0.05), E, 40, 4.0),
    (1512, (0.15, 0.45, 1.45), E, 30, 5.6),                      # around his right side (never through his head)
    SH(1520, OTS("THU", 24)), SH(1610, OTS("WED", 24, 0.01)),
    SH(1625, OTS("WED", 38)), SH(1725, OTS("WED", 40, 0.01)),
    (1740, (0.30, -0.45, 1.45), (-0.75, 0.55, 1.33), 22, 5.6),
    (1835, (0.35, -0.35, 1.45), (-0.75, 0.55, 1.30), 22, 5.6),
    (1850, face(0.55, -0.06), E, 40, 4.0),
    (1895, face(0.50, -0.04), E, 40, 4.0),
    (1902, (0.15, 0.45, 1.45), E, 30, 5.6),                      # around his right side (never through his head)
    SH(1910, OTS("THU", 36)), SH(1990, OTS("THU", 32, 0.02, 0.08)),
    SH(2005, OTS("WED", 24)), SH(2065, OTS("WED", 24, 0.01)), (2072, (0.15, 0.45, 1.45), E, 30, 5.6),
    (2080, face(0.55, -0.06), E, 40, 4.0),
    (2145, face(0.50, -0.04), E, 40, 4.0),
    (2152, (0.15, 0.45, 1.45), E, 30, 5.6),                      # around his right side (never through his head)
    SH(2160, OTS("WED", 32)), SH(2228, OTS("WED", 32, 0.01)),
    SH(2240, OTS("TUE", 32)), SH(2303, OTS("TUE", 32, 0.01)),
    SH(2315, OTS("MON", 32)), SH(2365, OTS("MON", 30, 0.02, 0.05)),
    SH(2380, OTS("WED", 24)), SH(2455, OTS("WED", 24, 0.01)), (2462, (0.15, 0.45, 1.45), E, 30, 5.6), (2470, face(0.60, -0.06), E, 40, 4.0),
    (2580, (0.30, 0.10, 1.55), ER, 35, 5.6),
    (2700, (-0.12, 0.50, 1.42), ER, 40, 5.6),
    (2780, (0.25, 0.25, 1.05), (-0.20, 1.50, 1.75), 24, 5.6),            # low: him and the dawn window together
    (2832, (0.18, 0.25, 1.12), (-0.15, 1.55, 1.78), 24, 5.6),
    (2846, (0.15, 0.20, 1.40), (1.60, -0.25, 1.15), 24, 5.6),            # whip to the door as it bangs (14 frames)
    (2880, (-0.30, -0.70, 1.55), (0.80, 0.10, 1.30), 24, 5.6),
    (2925, (-0.55, -0.90, 1.62), (0.0, 0.75, 1.25), 24, 5.6),
    (2975, (-0.25, -0.30, 1.52), (-0.35, 1.00, 1.25), 26, 5.6),
    (3020, (-0.35, -0.10, 1.62), ES, 35, 4.0),
    (3070, (-0.35, 0.40, 1.67), ES, 50, 4.0),
    (3125, (-0.35, 0.36, 1.66), ES, 50, 4.0),
    (3140, (-0.30, -0.40, 1.66), ES, 35, 4.0),
    (3160, (-0.30, -0.55, 1.62), (-0.40, 0.85, 1.50), 24, 5.6),       # front: him held between the guards
    (3380, (-0.32, -0.48, 1.62), (-0.40, 0.85, 1.52), 26, 5.6),
    (3396, (-0.76, 0.39, 1.70), ES, 40, 4.0),                          # his face 3/4, turned to the board: realisation
    (3560, (-0.72, 0.43, 1.69), ES, 45, 4.0),
    (3576, (-1.05, -1.05, 1.60), (-1.08, 0.25, 1.52), 15, 5.6),       # two-shot: WED re-forms on the left, him centre, guards each side
    (3752, (-1.00, -0.98, 1.60), (-1.08, 0.25, 1.52), 16, 5.6),
    (3766, (-0.95, -0.15, 1.48), cc("WED"), 35, 5.6),                 # the stamp slams on "again": final 0.7 s close-up
    (END,  (-0.98, -0.15, 1.48), cc("WED"), 35, 5.6),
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
