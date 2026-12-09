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
PH = Vector((X0, -1.25, 1.67))          # prisoner's head at the dock
JH = Vector((X0, 1.66, 1.64))           # judge's head
def cc(d): return card_c(d)
WED_T = Vector((X0 + 1.55, 2.565, 2.04))
# (frame, loc, target, lens, fstop)
COURT = [
    (1,   (X0 - 0.27, 0.70, 1.31), (X0 - 0.42, 1.10, 1.30), 50, 2.8),
    (14,  (X0 - 0.29, 0.72, 1.29), (X0 - 0.42, 1.10, 1.27), 50, 2.8),
    (40,  (X0 - 0.18, 0.50, 1.36), (X0 - 0.26, 1.10, 1.30), 40, 4.0),
    (62,  (X0 - 0.06, 0.42, 1.52), (X0, 1.70, 1.60), 35, 4.0),
    (76,  (X0 + 0.02, 0.41, 1.56), (X0 + 1.6, 0.0, 1.55), 35, 4.0),       # whip (turning right through empty air)
    (90,  (X0 + 0.04, 0.38, 1.60), PH, 35, 4.0),
    (130, (X0 + 0.03, -0.42, 1.66), PH, 50, 2.8),
    (200, (X0 + 0.30, -0.62, 1.70), PH, 50, 2.8),
    (262, (X0 + 0.42, -1.62, 1.80), JH, 40, 4.0),
    (330, (X0 + 0.90, -0.55, 1.98), (X0 + 1.55, 2.575, 2.05), 35, 5.6),
    (405, (X0 + 0.32, 0.55, 1.70), JH, 85, 2.8),
    (470, (X0 + 0.60, 0.85, 1.92), WED_T, 40, 4.0),
    (560, (X0 + 1.55, 1.55, 2.05), WED_T, 40, 4.0),
    (609, (X0 + 1.55, 2.02, 2.045), WED_T, 50, 4.0),
]
def tm(p): return TMATCH @ Vector(p)
CELL0 = [(f, tm(l), tm(t), ln, fs_) for (f, l, t, ln, fs_) in COURT if f >= 470]
PF = Vector((-0.35, 1.05, 1.30))         # his face seated
CELL = CELL0[:-1] + [(609.5, CELL0[-1][1], CELL0[-1][2], 50, 4.0)] + [
    (680,  (-0.30, -0.45, 1.50), (-1.2, 0.50, 1.35), 28, 5.6),
    (769,  (0.35, -0.25, 1.32), PF, 40, 4.0),
    (869,  (0.02, 1.12, 1.52), cc("THU"), 35, 5.6),
    (944,  (-0.48, 0.15, 1.42), cc("FRI"), 35, 4.0),
    (1100, (-0.80, 0.50, 1.36), PF + Vector((-0.04, -0.02, 0.0)), 50, 2.8),
    (1194, (-0.62, 0.72, 1.33), PF + Vector((-0.06, -0.04, 0.0)), 50, 4.0),
    (1290, (-0.25, 0.15, 1.45), (-1.2, 0.60, 1.42), 35, 5.6),
    (1369, (-1.00, 0.62, 1.47), cc("FRI"), 35, 4.0),
    (1440, (-0.72, 0.38, 1.50), (-1.575, 0.42, 1.47), 30, 5.6),
    (1600, (-0.80, 0.10, 1.48), (-1.575, 0.05, 1.47), 30, 5.6),
    (1669, (-0.88, -0.10, 1.47), cc("WED"), 35, 4.0),
    (1769, (-0.40, 0.30, 1.45), (-1.15, 0.55, 1.38), 28, 5.6),
    (1880, (-0.80, 0.30, 1.47), cc("THU"), 35, 4.0),
    (1944, (-1.05, 0.26, 1.47), cc("THU"), 35, 4.0),
    (2040, (-0.85, 0.10, 1.48), (-1.575, 0.05, 1.47), 30, 5.6),
    (2169, (-0.98, -0.14, 1.48), cc("WED"), 35, 4.0),
    (2244, (-0.98, -0.54, 1.48), cc("TUE"), 35, 4.0),
    (2319, (-0.98, -0.94, 1.48), cc("MON"), 35, 4.0),
    (2440, (0.95, -1.35, 1.65), (-0.9, 0.45, 1.20), 24, 5.6),
    (2580, (0.35, 0.15, 1.62), (-0.35, 1.38, 1.25), 35, 5.6),
    (2700, (-0.12, 0.62, 1.36), (-0.35, 1.36, 1.28), 50, 4.0),
    (2780, (-0.15, 0.45, 1.20), (0.10, 1.80, 2.20), 28, 5.6),
    (2826, (0.10, 0.30, 1.30), (0.55, 1.7, 1.6), 28, 5.6),
    (2848, (0.30, 0.15, 1.40), (1.60, -0.25, 1.15), 24, 5.6),         # whip to the door as it bangs
    (2920, (0.95, -1.25, 1.70), (-0.20, 0.70, 1.20), 24, 5.6),
    (2975, (0.30, 0.05, 1.52), (-0.35, 1.00, 1.25), 28, 5.6),
    (3020, (-0.10, -0.10, 1.62), (-0.35, 0.90, 1.55), 35, 4.0),
    (3070, (-0.35, 0.42, 1.66), (-0.35, 0.85, 1.66), 50, 2.8),
    (3140, (-0.25, -0.45, 1.66), (-0.20, 0.60, 1.50), 28, 5.6),
    (3260, (-0.40, -1.25, 1.65), (0.50, 0.20, 1.45), 24, 5.6),
    (3360, (-0.55, -0.70, 1.52), cc("WED"), 30, 5.6),
    (3600, (-0.98, -0.16, 1.47), cc("WED"), 40, 4.0),
    (3725, (-1.08, -0.15, 1.475), cc("WED"), 50, 4.0),
    (END,  (-1.13, -0.145, 1.48), cc("WED"), 50, 4.0),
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
