# exec'd after f_dev: the one camera (PCHIP keys; keys <= 4 frames apart = a deliberate hard reframe), render settings, VO, save.
camd = bpy.data.cameras.new('FilmCam'); cam = OBJ.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.02; camd.clip_end = 400
camd.dof.use_dof = True
CK = []
def ck(f, loc, tgt, lens, fs=8.0): CK.append((f, V(loc), V(tgt), lens, fs))
_hc = {}
def HEAD(a, f, fwd=0.05, up=0.02):
    k = (a.name, f)
    if k not in _hc:
        Mh = bone_w(a.rig, 'Head', f); _hc[k] = Mh.translation.copy()
    return _hc[k] + V((0, 0, 0.08 + up))
# B1 hook (1-57): CU OLDER peering over the side fence, bright day
ck(1, HEAD(oA, 1, 0, -0.07) + V((0.80, -0.30, -0.02)), HEAD(oA, 1, 0, -0.07), 50)
ck(40, HEAD(oA, 40, 0, -0.07) + V((0.72, -0.26, -0.02)), HEAD(oA, 40, 0, -0.07), 52)
# B2 (58-124): whip along his eyeline to the house, MAIN sneaking to the hatch, pushes it in
ck(56, HEAD(oA, 56, 0, -0.07) + V((0.70, -0.25, -0.02)), HEAD(oA, 56, 0, -0.07), 52)
ck(70, (-4.2, -3.2, 1.45), mA.W(70, 0.0, 0.0, 0.95), 28)
ck(88, (-2.9, -3.3, 1.25), mA.W(88, 0.0, 0.0, 0.9), 28)
ck(108, (-1.95, -2.35, 1.05), V((-1.15, -0.25, 0.75)), 28)
ck(122, (-1.75, -2.0, 0.95), V((-1.15, -0.1, 0.62)), 28)
# B3 (125-179): crane up the facade (the kid's drawing in the window), to the whole house
ck(140, (-0.9, -3.4, 1.9), V((0.6, 0.0, 2.25)), 28)
ck(158, (-0.2, -3.9, 2.5), V((1.0, 0.0, 2.3)), 30)
ck(179, (-1.2, -6.2, 2.7), V((-0.2, 0.0, 2.0)), 22)
# B4 (180-323): back to OLDER, phone up to his ear, police lights wash in
ck(196, (-3.5, -3.6, 1.75), HEAD(oA, 196), 30)
ck(232, (-4.35, -3.0, 1.68), HEAD(oA, 232, 0, -0.06), 34)
ck(290, (-4.30, -3.15, 1.62), HEAD(oA, 290, 0, -0.04), 34)
ck(323, (-3.6, -3.9, 1.3), V((-2.0, -0.5, 0.8)), 26)
# B5 (324-486): low push across the lawn to the hatch; beams; burst; push through the opening into the den
ck(345, (-0.7, -4.3, 0.75), V((-1.2, 0.0, 0.5)), 24)
ck(376, (-1.0, -2.5, 0.62), V((-1.2, 0.0, 0.5)), 26)
ck(398, (-1.15, -1.45, 0.58), V((-1.15, 0.6, 0.45)), 26)
ck(430, (-1.20, -0.35, 0.55), V((-0.6, 2.6, 0.45)), 24)
ck(455, (-1.15, 0.55, 0.48), V((-0.1, 2.6, 0.6)), 26)
ck(486, (-0.80, 1.25, 0.50), HEAD(mA, 486), 30)
# B6 (487-577): MAIN frozen in the beams, half-raised hands
ck(530, (-0.48, 1.80, 0.66), HEAD(mA, 530, 0, -0.06), 34)
ck(577, (-0.42, 1.90, 0.72), HEAD(mA, 577, 0, -0.04), 36)
# B7 (578-714): arc back and up to reveal the den (string lights, rug, bed)
ck(610, (0.6, 1.2, 0.65), V((0.0, 3.2, 0.1)), 24)
ck(660, (2.6, 0.9, 0.8), V((0.0, 3.6, -0.1)), 20)
ck(714, (3.8, 1.5, 0.9), V((0.3, 4.2, -0.2)), 20)
# B8 (715-815): whip right to the TV stack, they click on one by one
ck(738, (1.6, 3.9, 0.22), V((0.4, 5.95, 0.05)), 22)
ck(800, (1.3, 4.3, 0.15), V((0.4, 5.95, 0.05)), 24)
# B9 (816-886): tilt down to the consoles and pads
ck(836, (1.1, 4.0, -0.1), V((0.4, 5.3, -0.75)), 26)
ck(880, (0.9, 4.2, -0.25), V((0.4, 5.3, -0.8)), 28)
# B10 (887-931): pan to the kitchenette
ck(905, (1.7, 4.3, 0.3), V((3.3, 5.9, 0.1)), 26)
ck(931, (1.9, 4.5, 0.35), V((3.3, 5.9, 0.05)), 26)
# B11 (932-1068): tilt up to the hanging bulbs (his head at the bottom)
ck(962, (1.2, 2.3, 0.1), V((0.0, 3.2, 0.72)), 22)
ck(1035, (1.6, 2.0, 0.0), V((-0.6, 3.4, 0.78)), 20)
ck(1066, (2.4, 2.0, -0.1), V((1.8, 4.0, -0.6)), 24)
# B12 (1069-1162): follow the orange cable (pulses) along the floor to the front wall, up the wall and out of the cut side
ck(1085, (1.4, 4.9, 0.25), V((2.6, 3.2, -0.6)), 22)
ck(1112, (1.5, 2.6, 0.2), V((2.5, 0.8, -0.3)), 22)
ck(1135, (1.7, 1.5, 0.3), V((2.45, 0.38, 0.5)), 24)
ck(1150, (2.2, 1.4, 0.85), V((2.45, 0.38, 1.05)), 26)
ck(1170, (5.6, 1.2, 1.0), V((2.45, 0.40, 1.3)), 26)
# B13 (1171-1344): rise outside the cut to the living room: the socket, WOMAN with the bill, the shrug
ck(1195, (6.4, 1.6, 2.0), V((1.5, 2.3, 1.9)), 24)
ck(1225, (2.6, 3.0, 2.5), HEAD(wA, 1225), 30)
ck(1250, (0.95, 3.45, 2.55), HEAD(wA, 1250, 0, -0.08), 34)
ck(1300, (1.05, 3.40, 2.5), HEAD(wA, 1300, 0, -0.12), 32)
ck(1340, (4.0, 3.2, 2.0), V((0.0, 3.4, 1.7)), 26)
# B14 (1345-1439): both floors in one frame: her feet on the boards above his upturned face
ck(1385, (6.8, 3.2, 1.35), V((0.2, 3.25, 1.28)), 30)
ck(1439, (6.3, 3.1, 1.35), V((0.4, 3.0, 1.3)), 32)
# B15 (1440-1611): she talks; cyan rings travel down through the floor to him
ck(1500, (5.9, 3.3, 1.45), V((0.4, 3.0, 1.35)), 30)
ck(1611, (6.2, 2.6, 1.15), V((0.2, 2.6, 0.95)), 28)
# B16 (1612-1759): den in section; the hatch bursts again, he spins round, hands up
ck(1650, (6.5, 1.9, 0.35), V((-0.3, 1.9, 0.0)), 24)
ck(1705, (5.4, 2.4, 0.32), V((0.3, 2.5, 0.42)), 30)
ck(1759, (5.2, 2.7, 0.55), V((0.4, 2.9, 0.62)), 32)
# B17 (1760-1836): up into the living room: the crayon family drawing, the toy duck
ck(1778, (5.3, 3.4, 1.7), V((0.0, 3.8, 2.0)), 28)
ck(1800, (-1.2, 4.3, 2.42), V((-4.23, 4.0, 2.33)), 34)
ck(1836, (-1.5, 4.25, 2.40), V((-4.23, 4.0, 2.33)), 34)
# B18 (1837-1968): the full dollhouse wide, the glowing plumb line from her down to him
ck(1885, (9.6, 3.2, 1.65), V((0.0, 3.2, 1.5)), 38)
ck(1968, (8.9, 3.1, 1.7), V((0.0, 3.2, 1.6)), 38)
# B19 (1969-2057): dive into the den to his wall calendar, the red Xs fill three months
ck(1992, (5.5, 2.2, 0.45), V((-2.0, 2.6, 0.3)), 28)
ck(2015, (0.5, 2.0, 0.34), V((-3.355, 2.9, 0.30)), 30)
ck(2050, (-1.6, 2.35, 0.32), V((-3.355, 2.88, 0.30)), 30)
# B20 (2058-2172): turn to the moving box with the DA KRAS FILMS print, slow drift
ck(2085, (-1.0, 1.9, -0.12), V((-2.235, 1.38, -0.44)), 28)
ck(2172, (-0.75, 2.0, -0.04), V((-2.235, 1.38, -0.42)), 30)

def key_camera():
    prev = None; cuts = set()
    ks = sorted(CK, key=lambda k: k[0])
    segs = [[ks[0]]]
    for k in ks[1:]:
        if k[0] - segs[-1][-1][0] <= 4: segs.append([k])
        else: segs[-1].append(k)
    for si, seg in enumerate(segs):
        f0 = 1 if si == 0 else seg[0][0]
        f1 = (segs[si + 1][0][0] - 1) if si + 1 < len(segs) else FEND
        if si + 1 < len(segs): cuts.add(f1)
        fr = [k[0] for k in seg]
        if len(fr) == 1: fr, seg = [fr[0], fr[0] + 1], [seg[0], seg[0]]
        ch = [pchip(fr, [k[1][i] for k in seg]) for i in range(3)]
        ct = [pchip(fr, [k[2][i] for k in seg]) for i in range(3)]
        cl = pchip(fr, [k[3] for k in seg]); cf = pchip(fr, [k[4] for k in seg])
        for f in range(f0, f1 + 1):
            loc = V([c(f) for c in ch]); tgt = V([c(f) for c in ct])
            e = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
            if prev is not None: e.make_compatible(prev)
            prev = e
            cam.location = loc; cam.rotation_euler = e; camd.lens = cl(f)
            camd.dof.focus_distance = max(0.1, (tgt - loc).length); camd.dof.aperture_fstop = max(8.0, cf(f))
            cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
            camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    print('CAMERA hard reframes at', sorted(cuts))
    return cuts
CUTS = key_camera(); sc['cuts'] = sorted(CUTS)
cf_ = OBJ.new('CamFill', bpy.data.lights.new('CamFill', 'AREA')); sc.collection.objects.link(cf_); cf_.parent = cam
cf_.data.size = 0.5; cf_.location = (0.15, 0.25, 0.1); cf_.data.color = srgb('#FFF1E2'); cf_.visible_camera = False; cf_.visible_glossy = False
cf_.data.energy = 5.0
# ---------------- render settings (final)
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 64; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.04
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
sc.cycles.transmission_bounces = 6; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_persistent_data = True
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.filepath = '//render/WTF-011_####.png'
try: sc.render.use_simplify = True; sc.render.simplify_subdivision_render = 2; sc.render.simplify_image_size = '2048'
except Exception: pass
# VO strip
VO = os.environ.get('FM_VO', '/home/user/work/vo/WTF-011_VO.mp3')
if not sc.sequence_editor: sc.sequence_editor_create()
try: sc.sequence_editor.strips.new_sound('VO', VO, 1, 1)
except Exception:
    sc.sequence_editor.sequences.new_sound('VO', VO, 1, 1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
