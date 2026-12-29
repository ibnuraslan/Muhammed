# exec'd by film.py: the one camera. Runs of monotone-cubic keys; a run ends at a hard reframe (whip), where the previous frame
# holds so motion blur never straddles the jump (C27 lesson). Focus follows the target; f-stop f/8-f/10 on macros.
CAMK = []
UPS = {}
def K(f, loc, tgt, lens, fs=4.0, cut=False, up=None):
    CAMK.append((f, Vector(loc), Vector(tgt), lens, fs, cut))
    if up is not None: UPS[f] = Vector(up)
def KT(f0, f1, fn_loc, fn_tgt, lens, fs=4.5, step=6, cut=True, up=None):
    """tracking keys sampled every `step` frames (faces that bob while skiing)"""
    fr = list(range(f0, f1, step)) + [f1]
    for i, f in enumerate(fr):
        L_ = lens(f) if callable(lens) else lens
        K(f, fn_loc(f), fn_tgt(f), L_, fs, cut and i == 0, up)
def look_up(loc, tgt, up):
    fwd = (tgt - loc).normalized(); r = fwd.cross(up).normalized(); u = r.cross(fwd)
    return Matrix((r, u, -fwd)).transposed().to_euler('XYZ')

def bone_w(f, bone, local=None, tail=False):
    sc.frame_set(f); vl.update()
    pb = rig.pose.bones['mixamorig:' + bone]
    if local is None: return rig.matrix_world @ (pb.tail if tail else pb.head)
    b_ = rig.data.bones['mixamorig:' + bone]
    return rig.matrix_world @ (pb.matrix @ (b_.matrix_local.inverted() @ local.to_4d())).to_3d()
EYE_R = Vector((0.0965, -0.038, 1.6365)); EYE_L = Vector((0.0965, 0.027, 1.6365)); FACE = Vector((0.10, -0.005, 1.60)); CHIN = Vector((0.10, 0, 1.53))
def face(f, d=Vector()): return bone_w(f, 'Head', FACE) + d
def eyeR(f, d=Vector()): return bone_w(f, 'Head', EYE_R) + d
def handR(f, d=Vector()): return bone_w(f, 'RightHand') + d
def plane_at(f):
    sc.frame_set(f); vl.update(); return proot.matrix_world.translation.copy()

# ---------------- A: camp (macro cameras on the +X+Y side, away from his right arm)
TINC = Vector((0.40, -0.13, 0.84))
# v204 checklist hook: MAIN on screen from frame 1 (face + the hand flicking the lid), slow push-in toward the tin
K(1, (1.55, 0.40, 1.50), Vector((0.30, -0.06, 1.18)), 42, 6)
K(40, (1.32, 0.33, 1.50), Vector((0.33, -0.08, 1.17)), 43, 6)
K(50, (1.48, 0.35, 1.58), Vector((0.34, -0.06, 1.16)), 42, 6)
K(60, (3.10, 0.38, 1.10), (0.70, 0.0, 0.64), 32, 4.5)
K(84, (3.40, 0.38, 1.05), (0.70, 0.0, 0.62), 32, 4.5)
K(118, (3.00, 0.30, 1.15), (0.45, 0.0, 0.50), 31, 4)
K(150, (2.90, 0.25, 1.20), (0.40, 0.0, 0.44), 30, 4)       # stays back: the logo plate never grows into the caption band
K(159, (1.05, 0.24, 1.56), face(155), 44, 4)
K(160, (0.62, 0.12, 1.01), TINC + Vector((0, 0, -0.02)), 60, 9, cut=True)
K(209, (0.56, 0.06, 0.97), TINC + Vector((0, 0, -0.02)), 64, 9)
KT(211, 278, lambda f: face(f, Vector((0.62, 0.10 + 0.14 * (f - 211) / 67, 0.04))), lambda f: face(f, Vector((0, 0.0, 0.02))), 58, 5.0, 12)
K(279, (-1.05, -0.62, 0.40), (0.02, 0.0, 0.12), 32, 5, cut=True)
K(329, (-0.98, -0.70, 0.38), (0.02, 0.0, 0.12), 34, 5)
K(348, (-0.30, -1.40, 0.95), (0.05, 0.0, 0.95), 34, 4.5)
K(367, (0.62, -0.95, 1.52), face(367), 40, 4)
K(368, (0.88, 0.36, 1.26), (0.38, -0.10, 0.92), 42, 5.6, cut=True)
K(465, (0.80, 0.30, 1.20), (0.38, -0.11, 0.92), 46, 5.6)
KT(466, 567, lambda f: handR(f, Vector((0.62, 0.22, 0.10))), lambda f: handR(f, Vector((0.10, 0.0, -0.05))), 42, 8, 10)
K(590, handR(590, Vector((0.62, 0.20, 0.14))), handR(590, Vector((0.08, 0.0, -0.02))), 42, 8)
K(612, (0.84, -0.02, 1.34), PALM, 50, 8)
K(640, (0.68, -0.14, 1.42), PALM, 55, 9)
K(698, (0.66, -0.12, 1.44), PALM, 58, 9)
KT(699, 749, lambda f: face(f, Vector((0.55, 0.14, 0.0))), lambda f: face(f), 50, 4.5, 8)
KT(750, 865, lambda f: face(f, Vector((0.08, -0.80, -0.02))), lambda f: face(f, Vector((0.02, 0, -0.03))), 46, 5, 8)
# v206 director: no isolated eye macro. Medium close-up of his face reacting (pupils dilating), 55->60 mm, slow push-in
KT(866, 908, lambda f: face(f, Vector((0.66 - 0.10 * min(1, (f - 866) / 42), -0.30 + 0.06 * min(1, (f - 866) / 42), 0.03))), lambda f: face(f, Vector((0, 0, 0.03))),
   lambda f: 55 + 5 * min(1, (f - 866) / 42), 5, 6)
# ---------------- B: forest run (root-relative)
K(909, RB(909, 1.7, -1.5, 0.85), RB(909, 0.2, 0, 0.85), 28, 4, cut=True)
K(950, RB(950, 1.3, -1.9, 0.80), RB(950, 0.2, 0, 0.90), 28, 4)
K(1003, RB(1003, 1.45, -2.6, 1.15), RB(1003, 0.2, 0, 1.0), 28, 4)      # v205 story order: enemies only from "enemy soldiers" (f1004)
E0c = Vector((rxB(1015) - 20.0, 1.4, 0.0))      # v205: the OLDER riflemen framed medium (real faces), slow push-in
K(1004, E0c + Vector((3.85, -1.0, 1.60)), E0c + Vector((-1.0, -0.9, 1.30)), 32, 4, cut=True)
K(1042, E0c + Vector((3.4, -0.9, 1.58)), E0c + Vector((-1.0, -0.9, 1.32)), 33, 4)
K(1043, RB(1043, 4.0, -1.8, 1.8), RB(1043, -4.0, 0, 1.0), 28, 4, cut=True)
K(1114, RB(1114, 5.5, -2.6, 3.6), RB(1114, -5.0, 0, 0.8), 26, 4)
K(1115, RB(1115, -3.0, -0.6, 2.9), RB(1115, 6.0, 0.70, 0.4), 26, 4, cut=True)
K(1160, RB(1160, -2.5, -0.7, 2.4), RB(1160, 6.0, 0.80, 0.6), 26, 4)
K(1200, RB(1200, -2.0, -0.8, 2.0), RB(1200, 5.0, 0.95, 0.8), 28, 4)
K(1201, RB(1201, 0.95, -0.85, 1.52), RB(1201, 0.20, 0, 1.38), 40, 4, cut=True)
K(1286, RB(1286, 1.05, -0.35, 1.50), RB(1286, 0.20, 0, 1.40), 40, 4)
KT(1287, 1352, lambda f: face(f, Vector((0.70 - 0.2 * (f - 1287) / 65, -0.42 + 0.1 * (f - 1287) / 65, 0.02))), lambda f: face(f), 58, 4.5, 6)
K(1353, RB(1353, 3.5, -1.8, 1.9), RB(1353, -5.0, 0, 1.0), 28, 4, cut=True)
K(1484, RB(1484, 4.8, -2.0, 2.5), RB(1484, -6.5, 0, 0.95), 26, 4)
K(1485, RB(1485, -3.2, -1.1, 2.4), RB(1485, 4, 0, 0.9), 32, 4, cut=True)
K(1585, RB(1585, -2.8, -0.9, 2.2), RB(1585, 4, 0, 1.0), 32, 4)
K(1586, RB(1586, 2.5, -2.7, 1.35), RB(1586, 0.4, -0.35, 1.55), 32, 4, cut=True)
K(1689, RB(1689, 2.0, -3.0, 1.45), RB(1689, 0.3, -0.35, 1.60), 32, 4)
K(1690, RB(1690, 3.0, -3.0, 2.4), RB(1690, 0, 0, 0.7), 30, 4, cut=True)
K(1811, RB(1811, 3.2, -3.0, 2.5), RB(1811, 0, 0, 0.75), 30, 4)      # v205: stays close (no tiny skier)
K(1812, RB(1812, 0.6, -2.3, 1.5), RB(1812, 0.3, 0, 1.35), 35, 4, cut=True)
KT(1850, 1990, lambda f: face(f, Vector((0.62, -0.75, 0.0))), lambda f: face(f), lambda f: 40 + 10 * min(1, (f - 1850) / 60), 4.5, 8, cut=False)
K(1991, RB(1991, 2.5, -3.0, 2.2), RB(1991, 0.6, -0.7, 1.9), 30, 4, cut=True)
K(2102, RB(2102, 4.0, -5.0, 3.5), RB(2102, 0.6, -0.8, 1.9), 30, 4)
K(2103, RB(2103, 1.6, -1.0, 0.5), RB(2103, 0, 0, 0.8), 28, 4, cut=True)
K(2156, RB(2156, 0.6, -1.4, 0.7), RB(2156, -0.4, 0, 0.9), 28, 4)
# ---------------- C: field
K(2157, MINE + Vector((0.95, -0.60, 0.26)), MINE + Vector((-0.25, 0.0, 0.08)), 35, 6, cut=True)
K(2196, MINE + Vector((0.85, -0.55, 0.24)), MINE + Vector((-0.05, 0.0, 0.06)), 38, 6)
K(2208, MINE + Vector((1.35, -1.25, 0.70)), Vector((MINE.x - 0.05, CC.y, 0.85)), 32, 5)
K(2222, MINE + Vector((3.4, -3.4, 1.7)), MINE + Vector((-0.5, 0, 1.2)), 28, 4)      # v205: closer on the blast
K(2246, MINE + Vector((1.2, -2.8, 1.5)), LY + Vector((-0.6, 0, 0.3)), 32, 4)
K(2290, face(2290, Vector((0.6, -1.0, 0.9))), face(2290), 40, 4)
K(2326, face(2326, Vector((0.35, -0.6, 0.65))), face(2326), 45, 4)
K(2327, face(2330, Vector((0.25, -0.85, 0.75))), face(2330), 40, 4.5, cut=True)
K(2370, face(2370, Vector((0.50, -0.72, 0.80))), face(2370), 42, 4.5)
K(2400, face(2400, Vector((0.55, -0.85, 0.75))), tin2.location.lerp(face(2400), 0.35), 40, 6)
K(2429, face(2429, Vector((0.55, -0.88, 0.72))), tin2.location.lerp(face(2429), 0.30), 40, 6)
# v206 director: a moving close-up cut into the lying stretch: slow arc from his clenching right hand up across the chest to his face
def _arc(f):
    t = min(1.0, max(0.0, (f - 2430) / 86.0)); t = t * t * (3 - 2 * t); return t
KT(2430, 2516, lambda f: handR(f).lerp(face(f), 0.35 + 0.65 * _arc(f)) + Vector((0.78 - 0.25 * _arc(f), -0.72, 0.78 - 0.08 * _arc(f))),
   lambda f: handR(f).lerp(face(f), 0.35 + 0.65 * _arc(f)), 50, 4.5, 6)
K(2517, face(2520, Vector((0.45, -0.75, 0.55))), face(2520), 40, 4, cut=True)
K(2570, face(2570, Vector((1.1, -1.0, 1.0))), face(2570, Vector((0.3, 0, -0.05))), 37, 4)
K(2622, face(2610, Vector((1.0, -1.7, 1.5))), face(2610, Vector((0.6, 0, -0.1))), 35, 4)
KT(2623, 2650, lambda f: face(f, Vector((0.32, -0.42, 0.38))), lambda f: face(f), 45, 4.5, 6)
# v206 director: the plane is never alone on an empty sky: low camera beside his head, aimed between his face and the plane, so his face
# and the treeline hold the bottom of the frame for scale while the camera tracks the plane in; then the landing with him in the foreground
def _bis(loc, a, b, w, emax=34.0):
    na = (a - loc).normalized(); nb = (b - loc).normalized(); d = (na * w + nb * (1 - w)).normalized()
    h = math.hypot(d.x, d.y); e = math.atan2(d.z, h); em = math.radians(emax)
    if e > em: d = Vector((d.x / h * math.cos(em), d.y / h * math.cos(em), math.sin(em)))     # treeline always in frame
    return loc + d * 10.0
_L1 = lambda f: face(f, Vector((0.42 + 0.10 * (f - 2651) / 27, -0.62, -0.02)))
KT(2651, 2678, _L1, lambda f: _bis(_L1(f), face(f), plane_at(min(f + 3, 2717)), 0.50), 22, 6, 6)
_L2 = lambda f: face(f, Vector((-1.10 - 0.20 * (f - 2679) / 38, 0.75, 0.42)))
KT(2679, 2717, _L2, lambda f: _bis(_L2(f), face(f, Vector((0.15, 0, -0.1))), plane_at(min(f + 2, 2717)), 0.45), 24, 5, 6)   # "spotted him": the plane comes in to land   # "spotted him": the plane comes in to land
# v205 final shot (f2718-FEND, from "and carried him"): MAIN helped to the plane by SECOND, medium 3/4 rear tracking shot, plane ahead of them in frame
KT(2718, FEND, lambda f: mid(f) + Vector((-1.30, 2.15, 1.55)) + WALK_DIR * 0.0012 * (f - 2718),
   lambda f: mid(f) + Vector((0.95, -2.00, 1.02)), 28, 4.5, 6)

# ---------------- build
CAMK.sort(key=lambda k: k[0])
runs = []; cur = []
for k in CAMK:
    if k[5] and cur: runs.append(cur); cur = []
    cur.append(k)
runs.append(cur)
foc = bpy.data.objects.new('CamFocus', None); C_DEV.objects.link(foc)
CAM.data.dof.use_dof = True; CAM.data.dof.focus_object = foc
CAM.data.sensor_fit = 'AUTO'; CAM.data.clip_start = 0.02; CAM.data.clip_end = 1500
prev = None
for ri, run in enumerate(runs):
    f0 = run[0][0]; f1 = (runs[ri + 1][0][0] - 1) if ri + 1 < len(runs) else FEND
    fr = [k[0] for k in run]
    if len(run) == 1:
        run = run + [(f1, run[0][1], run[0][2], run[0][3], run[0][4], False)]; fr = [f0, f1]
    ch = [pchip(fr, [k[1][i] for k in run]) for i in range(3)]
    ct = [pchip(fr, [k[2][i] for k in run]) for i in range(3)]
    cl = pchip(fr, [k[3] for k in run]); cf = pchip(fr, [k[4] for k in run])
    for f in range(f0, f1 + 1):
        loc = Vector([c(f) for c in ch]); tgt = Vector([c(f) for c in ct])
        upv = UPS.get(run[0][0])
        e = look_up(loc, tgt, upv) if upv is not None else look_euler(loc, tgt)
        if prev is not None: e.make_compatible(prev)
        prev = e
        CAM.location = loc; CAM.rotation_euler = e; CAM.data.lens = cl(f); CAM.data.dof.aperture_fstop = cf(f)
        foc.location = tgt
        CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_euler', frame=f)
        CAM.data.keyframe_insert('lens', frame=f); CAM.data.keyframe_insert('dof.aperture_fstop', frame=f); foc.keyframe_insert('location', frame=f)
ENDS = set(r_[0] - 1 for r_ in [rr[0] for rr in runs[1:]])
for idb in (CAM, CAM.data, foc):
    for fc in iter_fcurves(idb.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if int(round(k.co.x)) in ENDS else 'LINEAR'
CUTS = [r[0][0] for r in runs[1:]]
print('CAMERA runs', len(runs), 'cuts', CUTS)
sc['cuts'] = CUTS
