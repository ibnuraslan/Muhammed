# exec'd from film.py: the one camera (per-shot PCHIP key paths, baked per frame; a new shot = a hard cut), DOF on the
# target, level horizon (track quat with world up), render settings, save.
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.02; camd.clip_end = 20000; camd.dof.use_dof = True
def EYE(f):
    sc.frame_set(f); bpy.context.view_layer.update()
    hb = rig.pose.bones[P + 'Head']; m = rig.matrix_world @ hb.matrix
    return m @ V((0, 0.085, 0.075))
def FWD(f):
    sc.frame_set(f); return (groot.matrix_world.to_3x3() @ V((1, 0, 0))).normalized()
def LFT(f):
    sc.frame_set(f); return (groot.matrix_world.to_3x3() @ V((0, 1, 0))).normalized()
Z = V((0, 0, 1))
def rotz(v, deg): return Matrix.Rotation(math.radians(deg), 3, 'Z') @ v
def WP(o, local=(0, 0, 0), f=None):
    if f: sc.frame_set(f)
    bpy.context.view_layer.update(); return o.matrix_world @ V(local)
def LOTP(name, local, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return OB[name].matrix_world @ V(local)
SHOTS = []      # list of (start_frame, [(f, loc, tgt, lens, fstop), ...])
def shot(keys): SHOTS.append(keys)

houseA = lambda f: WP(OB['LotA_House'], (0, 0, 0), f) + V((0, 0, 3.5))
houseB = lambda f: WP(OB['LotB_House'], (0, 0, 0), f) + V((0, 0, 3.5))
CUFFW = lambda f: WP(cuff, (0, 0, 0), f)
CN = nrm.copy()
# ---- Sh1 hook: MCU face through the visor, Earth below; cuff ECU; face; whip over his left shoulder to the house
e1 = EYE(1); f1 = FWD(1); l1 = LFT(1)
def GZ(f, tgt):                       # unit gaze from his eyes to a target; right vector
    g = (tgt - EYE(f)).normalized(); r = g.cross(Z).normalized(); return g, r
def OTS(f, tgt, back=0.6, side=0.28, up=0.12):
    g, r = GZ(f, tgt); return EYE(f) - g * back - r * side + Z * up
def POVCUFF(f):                       # over his left shoulder, outside the helmet, looking down at the wrist display
    return EYE(f) + LFT(f) * 0.30 + Z * 0.12 - FWD(f) * 0.04
def WHIP(f0, f1, steps=6):
    """camera arc around his head (radius >= 0.75 m) from in front of him to the over-shoulder on house A."""
    e0 = EYE(f0); d0 = (FWD(f0) * 0.60 + Z * 0.12 + LFT(f0) * 0.12); d1 = OTS(f1, houseA(f1), 0.55, 0.40, 0.24) - EYE(f1)
    q0 = d0.normalized(); q1 = d1.normalized(); r0, r1 = max(0.75, d0.length), max(0.75, d1.length); out = []
    for i in range(steps + 1):
        t = i / steps; f = round(f0 + (f1 - f0) * t)
        ang = q0.angle(q1); s = smooth(t)
        q = ((q0 * math.sin((1 - s) * ang) + q1 * math.sin(s * ang)) / math.sin(ang)).normalized()
        r = r0 + (r1 - r0) * s + 0.15 * math.sin(math.pi * s)
        tg = EYE(f) * (1 - s) + houseA(f) * s
        out.append((f, EYE(f) + q * r, tg, 32 + 13 * s, 4.5 + 1.1 * s))
    return out
shot([(1, e1 + f1 * 0.64 + Z * 0.06 + l1 * 0.06, e1 - Z * 0.13, 24, 4.0),
      (110, EYE(110) + rotz(FWD(110), 15) * 0.62 + Z * 0.06, EYE(110) - Z * 0.13, 25, 4.0)])
shot([(111, EYE(111) + rotz(FWD(111), 62) * 1.25 - Z * 0.20, (EYE(111) + CUFFW(111)) / 2, 35, 5.6),
      (170, EYE(170) + rotz(FWD(170), 52) * 1.05 - Z * 0.18, (EYE(170) + CUFFW(170)) / 2, 38, 5.6)])
shot([(171, EYE(171) + FWD(171) * 0.60 + Z * 0.07, EYE(171) - Z * 0.10, 26, 4.0),
      (240, EYE(240) + FWD(240) * 0.60 + Z * 0.13 + LFT(240) * 0.06, EYE(240), 32, 4.0),
      *WHIP(262, 292),
      (354, OTS(354, houseA(354), 0.60, 0.28, 0.24), houseA(354), 60, 8.0)])
# ---- Sh2 over-shoulder push toward house A (helmet in the right foreground, house fills the frame)
shot([(355, OTS(355, houseA(355), 0.60, 0.28, 0.24), houseA(355), 60, 8.0),
      (444, OTS(444, houseA(444), 0.25, 0.30, 0.20), houseA(444), 85, 8.0)])
# ---- Sh3 house B slides out from behind A: truck right/out
shot([(445, OTS(445, houseA(445) * 0.5 + houseB(480) * 0.5, 0.45, 0.30, 0.12), houseA(445) * 0.5 + houseB(480) * 0.5, 62, 8.0),
      (513, OTS(513, houseA(513) * 0.45 + houseB(513) * 0.55, 0.70, 0.55, 0.25), houseA(513) * 0.45 + houseB(513) * 0.55, 50, 8.0)])
# ---- Sh4 crane up and out (MAIN small, lower left), glide through the suburb: lawn, car, mailbox, then the mint porch
SC = V((115.0, 45.0, 6.0))
shot([(514, EYE(514) - FWD(514) * 0.8 + LFT(514) * 1.6 + Z * 0.5, houseA(514), 30, 5.6),
      (600, M0 + V((-10.0, -22.0, 38.0)), SC + V((0.0, 0.0, -45.0)), 24, 8.0)])
LE = lambda x, y, z, f: LOTP('LotE', (x, y, z), f)
shot([(601, V((70.0, 0.0, 22.0)), LE(0, 0, 3, 601), 28, 8.0),
      (652, V((88.0, 22.0, 21.0)), LE(10, 0, 1, 652), 28, 8.0),
      (700, LE(15.2, 4.5, 1.6, 700), LE(12.2, 1.2, 0.0, 700), 26, 8.0),
      (724, LE(15.0, 3.6, 1.7, 724), LE(12.0, 0.8, 0.1, 724), 27, 8.0)])
shot([(725, LE(14.2, -11.6, 1.5, 725), LE(6.5, -7.5, 0.6, 725), 28, 8.0),
      (785, LE(13.4, -10.6, 1.4, 785), LE(6.5, -7.4, 0.6, 785), 30, 8.0)])
shot([(786, LE(14.0, 4.0, 1.5, 786), LE(11.8, 2.3, 1.0, 786), 36, 8.0),
      (815, LE(14.4, 4.6, 2.2, 815), LE(10.5, 2.6, 1.8, 815), 32, 8.0)])
# mint porch: camera through the gap between the porch columns (house y 1.39-2.63), MAIN floats in along y 2.2
shot([(816, HW(9.6, 1.55, 3.0), HW(2.6, 2.2, 1.8), 26, 8.0),
      (846, HW(6.1, 1.60, 2.3), HW(2.5, 2.2, 1.6), 28, 6.3)])
# ---- Sh5 palm on the door, it swings in, push with him to the warm doorway (over his right shoulder, +Y side)
shot([(847, HW(4.5, 3.05, 2.15), HW(2.45, 2.25, 1.55), 30, 5.6),
      (880, HW(4.05, 2.95, 2.05), HW(2.45, 2.25, 1.55), 32, 5.6),
      (925, HW(3.95, 2.85, 2.0), HW(1.6, 2.15, 1.6), 30, 5.6),
      (960, HW(3.85, 2.80, 2.0), HW(0.8, 2.1, 1.6), 30, 5.6)])
# ---- Sh6 dinner (pot + steam), his visor leaning in from the table end
shot([(961, HW(-2.22, 0.02, 1.80), HW(-2.6, 1.35, 1.36), 30, 5.0),
      (1030, HW(-2.15, 0.04, 1.80), HW(-2.35, 1.35, 1.50), 30, 5.0),
      (1074, HW(-2.02, 0.08, 1.84), HW(-1.9, 1.32, 1.78), 30, 5.0)])
# ---- Sh7 track to the TV (screen grows to ~70% of the frame)
bpy.context.view_layer.update(); SCRW = scr.matrix_world.translation.copy(); SCRN = (scr.matrix_world.to_3x3() @ V((0, 0, 1))).normalized()
shot([(1075, HW(0.60, -1.30, 1.95), EYE(1075), 30, 4.5),
      (1150, HW(0.68, -1.33, 1.92), EYE(1150), 30, 4.5),
      (1189, HW(0.70, -1.34, 1.92), EYE(1189), 31, 4.5)])
shot([(1190, SCRW + SCRN * 1.75 + Z * 0.20 + (HL.to_3x3() @ V((0.35, 0, 0))), SCRW, 35, 5.6),
      (1240, SCRW + SCRN * 1.45 + Z * 0.15 + (HL.to_3x3() @ V((0.25, 0, 0))), SCRW, 35, 5.6),
      (1296, SCRW + SCRN * 1.02 + Z * 0.05 + (HL.to_3x3() @ V((0.08, 0, 0))), SCRW, 35, 5.6)])
# ---- Sh8 truck along the sideboard photos (tags pop), then his face from the sideboard side
PH0 = [WP(fr) for fr, _, _ in PHOTOS]
shot([(1297, PH0[0] + HL.to_3x3() @ V((0.55, -0.75, 0.0)), PH0[0], 38, 5.0),
      (1350, PH0[0] + HL.to_3x3() @ V((0.20, -0.72, 0.0)), PH0[0] * 0.5 + PH0[1] * 0.5, 38, 5.0),
      (1400, PH0[1] + HL.to_3x3() @ V((0.10, -0.72, 0.0)), PH0[1] * 0.5 + PH0[2] * 0.5, 38, 5.0),
      (1440, PH0[2] + HL.to_3x3() @ V((0.10, -0.74, 0.02)), PH0[2], 38, 5.0)])
e41 = EYE(1441); e50 = EYE(1500)
shot([(1441, HW(-0.70, 2.00, 0) * 0 + (HL @ V((-0.70, 2.00, 0))).to_2d().to_3d() + V((0, 0, e41.z - 0.03)), e41, 32, 4.0),
      (1500, (HL @ V((-0.85, 1.98, 0))).to_2d().to_3d() + V((0, 0, e50.z - 0.02)), e50, 34, 4.0)])
# ---- Sh9 ECU visor, orbit around the helmet following his eyeline, ending over his right shoulder on the back wall
def orb(f, ang, r=0.62, up=0.04): return EYE(f) + rotz(FWD(f), ang) * r + Z * up
shot([(1501, orb(1501, 0), EYE(1501), 32, 4.0),
      (1560, orb(1560, -45), EYE(1560), 32, 4.0),
      (1599, orb(1599, -80, 0.75, 0.10), EYE(1599), 30, 4.0)])
# ---- Sh10 over-shoulder push to the family photo, then the face match (his face beside his face in the photo)
shot([(1600, HW(-1.6, -1.20, 2.70), HW(-4.9, 0.0, 2.15), 28, 5.6),
      (1760, HW(-2.70, -1.00, 2.56), HW(-4.9, 0.05, 2.17), 38, 5.6),
      (1835, HW(-3.20, -0.80, 2.48), HW(-4.9, 0.10, 2.18), 48, 6.3)])
shot([(1836, HW(-3.55, -1.05, 2.40), HW(-4.40, 0.28, 2.30), 26, 6.3),
      (1905, HW(-3.62, -0.98, 2.40), HW(-4.45, 0.30, 2.30), 28, 6.3)])
# ---- Sh11 macro: JUL 15 stamp beside his JUL 14 cuff
shot([(1906, HW(-4.22, -0.02, 1.92), HW(-4.70, 0.33, 1.76), 20, 16.0),
      (1974, HW(-4.28, 0.01, 1.91), HW(-4.71, 0.33, 1.76), 22, 16.0)])
# ---- Sh12 the rush to the window: whip-follow, chase dolly behind him
shot([(1975, HW(-2.35, -1.05, 2.70), EYE(1975), 26, 5.6),
      (2012, HW(-2.30, -1.10, 2.65), EYE(2012), 26, 5.6),
      (2060, HW(-2.10, -1.05, 2.45), EYE(2060), 26, 5.6),
      (2100, HW(-0.40, -0.85, 2.25), EYE(2100), 26, 4.5),
      (2130, HW(1.10, -0.90, 2.25), HW(3.3, -0.7, 2.05), 28, 4.5)])
# ---- Sh13 over his right shoulder through the window at the station; slide to his profile as it dissolves
STC = V((0.0, 0.0, 0.0))
shot([(2131, OTS(2131, STC, 0.55, 0.30, 0.10), STC, 40, 6.3),
      (2250, OTS(2250, STC, 0.42, 0.28, 0.08), STC, 55, 6.3),
      (2318, OTS(2318, STC, 0.36, 0.28, 0.08), STC, 60, 6.3)])
shot([(2319, HW(2.50, -1.45, 2.42), EYE(2319) + HL.to_3x3() @ V((0.06, 0, 0)), 32, 4.0),
      (2352, HW(2.52, -1.42, 2.40), EYE(2352) + HL.to_3x3() @ V((0.06, 0, 0)), 34, 4.0)])
# ---- Sh14 telephoto past his shoulder: the house materialises where the station was
HOMEC = OB['LotHome'].location + V((0, 0, 5.0))
shot([(2353, OTS(2353, HOMEC, 0.55, 0.26, 0.06), HOMEC, 50, 8.0),
      (2532, OTS(2532, HOMEC, 0.42, 0.24, 0.05), HOMEC, 65, 8.0)])
# ---- Sh15 cut to the childhood home: approach to the porch
shot([(2533, H5W(16.0, 4.5, 5.0), H5W(3.4, 0.75, 2.7), 28, 8.0),
      (2625, H5W(7.4, 1.6, 2.85), H5W(3.4, 0.75, 2.6), 30, 6.3)])
# ---- Sh16 CU of the teal door: the knob turns, it swings in
shot([(2626, H5W(5.7, 1.10, 2.45), H5W(3.4, 0.75, 2.55), 34, 5.6),
      (2736, H5W(5.1, 1.00, 2.55), H5W(3.4, 0.75, 2.70), 36, 5.6)])
# ---- Sh17 the mother steps out (knees-up framing); insert of MAIN at the window (f2840-2900); back to her
shot([(2737, H5W(5.35, 0.98, 2.65), H5W(3.0, 0.75, 2.75), 32, 5.6),
      (2800, H5W(5.25, 0.95, 2.72), H5W(3.65, 0.76, 2.85), 34, 5.6),
      (2839, H5W(5.05, 0.92, 2.80), H5W(3.72, 0.76, 2.95), 38, 5.6)])
e84 = EYE(2840); e90 = EYE(2900)
shot([(2840, e84 + FWD(2840) * 0.40 + Z * 0.01 - LFT(2840) * 0.05, e84, 30, 4.0),
      (2900, e90 + FWD(2900) * 0.38 + Z * 0.01 - LFT(2900) * 0.05, e90, 32, 4.0)])
shot([(2901, H5W(4.95, 0.90, 2.86), H5W(3.74, 0.76, 3.02), 40, 4.5),
      (2997, H5W(4.85, 0.88, 2.88), H5W(3.74, 0.76, 3.04), 42, 4.5)])
# ---- Sh18 MCU: "You took longer than the others."
shot([(2998, H5W(4.82, 0.86, 2.92), H5W(3.74, 0.76, 3.05), 42, 4.0),
      (3156, H5W(4.55, 0.84, 2.97), H5W(3.74, 0.76, 3.06), 48, 4.0)])
# ---- Sh19 pull-out: the childhood home floating among the suburb over the bright Earth
shot([(3157, H5W(4.85, 0.86, 2.95), H5W(3.74, 0.76, 3.0), 45, 5.6),
      (3220, H5W(12.0, 1.5, 4.5), H5W(2.0, 0.6, 3.0), 30, 8.0),
      (3331, H5W(40.0, -14.0, 16.0), H5W(0.0, 4.0, -2.0), 24, 8.0)])

# ---------------------------------------------------------------- bake per frame
cam.rotation_mode = 'QUATERNION'
noise = random.Random(11)
def bake(keys, a, b):
    xs = [k[0] for k in keys]
    if len(keys) == 1: keys = keys + [(keys[0][0] + 1,) + tuple(keys[0][1:])]; xs = [k[0] for k in keys]
    fl = [pchip(xs, [k[1][i] for k in keys]) for i in range(3)]
    ft = [pchip(xs, [k[2][i] for k in keys]) for i in range(3)]
    fz = pchip(xs, [k[3] for k in keys]); fs = pchip(xs, [k[4] for k in keys])
    for f in range(a, b + 1):
        loc = V([fl[i](f) for i in range(3)]); tgt = V([ft[i](f) for i in range(3)])
        # tiny living drift (a few mm), never on macros
        amp = 0.0 if fz(f) >= 45 else 0.003
        loc += V((math.sin(f * 0.071) * amp, math.sin(f * 0.053 + 1.3) * amp, math.sin(f * 0.061 + 2.1) * amp))
        d = tgt - loc
        cam.location = loc; cam.rotation_quaternion = d.to_track_quat('-Z', 'Y')
        camd.lens = fz(f); camd.dof.focus_distance = max(0.05, d.length); camd.dof.aperture_fstop = fs(f)
        cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
        camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
SHOTS.sort(key=lambda s: s[0][0])
for i, keys in enumerate(SHOTS):
    a = keys[0][0]; b = SHOTS[i + 1][0][0] - 1 if i + 1 < len(SHOTS) else FEND
    bake(keys, a, b)
set_interp(cam, 'LINEAR'); set_interp(camd, 'LINEAR')
sc['SHOT_STARTS'] = [s[0][0] for s in SHOTS]

# ---------------------------------------------------------------- render settings
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'
sc.cycles.samples = 96; sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6; sc.cycles.transparent_max_bounces = 16
sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False; sc.cycles.sample_clamp_indirect = 8.0
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.35
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.resolution_percentage = 100
sc.render.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.render.image_settings.file_format = 'PNG'
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print('FILM SAVED', OUT)
