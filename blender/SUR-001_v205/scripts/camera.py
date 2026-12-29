# exec'd from film.py: the one camera. Per-shot key lists (frame, loc, target, lens, f-stop), PCHIP inside a shot; keys <=4 f apart
# mark a hard reframe (portal / whip): the frames between hold the earlier key (CONSTANT), so the camera never travels through
# geometry and motion blur never mixes two set-ups. Then the S2 sticker panel, render settings, save.
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.02; camd.clip_end = 400
camd.dof.use_dof = True; cam.rotation_mode = 'QUATERNION'
CK = []
def ck(f, loc, tgt, lens, fs=8.0): CK.append((f, V(loc), V(tgt), lens, fs))
def head_basis(f):
    """MAIN's face point and basis (front, his right, up) at frame f, from the Head bone."""
    sc.frame_set(f); vl.update()
    Mh = MRIG.matrix_world @ MRIG.pose.bones[P + 'Head'].matrix
    Rr = MR.matrix_world.to_3x3()
    fr = (Rr @ V((1, 0, 0))).normalized(); up = (Rr @ V((0, 0, 1))).normalized(); rt = (Rr @ V((0, -1, 0))).normalized()
    face = Mh.translation + fr * 0.085 + up * 0.075
    return face, fr, rt, up
def around(f, az, el, dist, dz=0.0, look=V()):
    c, fr, rt, up = head_basis(f)
    d = (fr * math.cos(math.radians(az)) + rt * math.sin(math.radians(az))) * math.cos(math.radians(el)) + up * math.sin(math.radians(el))
    return c + d * dist + V((0, 0, dz)), c + look
def screen_geo(screen):
    sc.frame_set(1); vl.update(); Mw = screen.matrix_world; pl = screen.data.polygons[0]
    c = Mw @ pl.center; n = (Mw.to_3x3() @ pl.normal).normalized()
    room = V((0, 0.5, 1.2)) if screen.name.startswith('Boom') else WARD + V((0.5, 6.1, 1.0))
    if n.dot(room - c) < 0: n = -n                                         # faces the room
    return c, n
def screen_fill(screen, lens):
    c, n = screen_geo(screen)
    dist = 0.853 * lens / 36.0
    return c + n * dist, c
# ----------------------------------------------------------------- S1 hook: low 3/4 from his right, arc 12 deg toward the front + push
for f, az, el, d, ln in ((1, 58, -10, 0.85, 30), (60, 50, -7, 0.58, 30), (120, 45, -5, 0.45, 31), (202, 40, -3, 0.41, 32)):   # hook: a clear push-in
    l, t = around(f, az, el, d); ck(f, l, t, ln, 8)
# S2: rise + drift to his right profile (the panel pops in upper third)
for f, az, el, d, ln in ((250, 62, 6, 0.50, 32), (320, 74, 10, 0.55, 32), (381, 80, 12, 0.60, 30)):
    l, t = around(f, az, el, d, look=V((0, 0, -0.06))); ck(f, l, t, ln, 8)
# S3: pull back to a medium from the foot-right diagonal (MAIN centre, OLDER left edge)
ck(430, (-1.15, -0.55, 1.42), (-0.12, 0.62, 1.22), 30, 8); ck(520, (-1.40, -0.72, 1.46), (-0.15, 0.62, 1.20), 30, 8)
ck(607, (-1.55, -0.80, 1.48), (-0.15, 0.60, 1.18), 30, 8)
# S4: MCU face -> hands CU -> feet CU, dolly along his right side ~0.55 m out
l, t = around(640, 60, 4, 0.62); ck(640, l, t, 34, 8); l, t = around(700, 62, 6, 0.60); ck(700, l, t, 34, 8)
sc.frame_set(770); vl.update(); HC = (IKM['R'][0].matrix_world.translation + IKM['L'][0].matrix_world.translation) / 2
ck(745, HC + V((-0.44, -0.22, 0.16)), HC + V((0, 0, 0.02)), 38, 8); ck(790, HC + V((-0.40, -0.26, 0.14)), HC + V((0, -0.02, 0.0)), 38, 8)
sc.frame_set(825); vl.update(); FT = (MRIG.matrix_world @ MRIG.pose.bones[P + 'RightFoot'].head + MRIG.matrix_world @ MRIG.pose.bones[P + 'LeftFoot'].head) / 2
ck(812, FT + V((-0.40, -0.02, 0.50)), FT + V((0.02, 0, 0.0)), 30, 8); ck(853, FT + V((-0.38, 0.03, 0.52)), FT + V((0.02, 0.0, 0.0)), 30, 8)   # top-down: background = pad + floor
# S5: rise to the handle macro (f/11), pull back to the face front CU; the back lowers (f1000-1090)
sc.frame_set(900); vl.update(); KM5 = KPV.matrix_world.copy(); HD5 = KM5.translation - KM5.col[1].xyz.normalized() * 0.07
ck(880, HD5 + V((-0.30, -0.18, 0.04)), HD5, 45, 11); ck(950, HD5 + V((-0.27, -0.12, 0.06)), HD5, 48, 11)
l, t = around(1000, 50, 10, 0.55); ck(1000, l, t, 34, 8); l, t = around(1057, 55, 15, 0.60); ck(1057, l, t, 34, 8)
l, t = around(1100, 30, 8, 0.75); ck(1100, l, t, 30, 8)
# S6: medium-wide from the right-foot diagonal (gantry behind the head), truck back, whip right to the boom monitor at f1280
ck(1114, (-1.85, -1.05, 1.80), (0.25, 1.20, 1.10), 22, 8); ck(1200, (-2.05, -1.35, 1.85), (0.30, 1.25, 1.10), 22, 8)
ck(1276, (-2.15, -1.50, 1.88), (0.35, 1.30, 1.15), 22, 8)
MC_, MN_ = screen_geo(OB['BoomMon_Screen'])
# S6 end / S7 (client hook rule: info screens only as <=1 s inserts): a 3D shot across MAIN's face + the knife handle (foreground)
# to the boom monitor (scan reveal, artery rings) behind him; slow push, his eye on the screen
ck(1290, (-0.86, 0.24, 1.42), (0.55, 0.84, 1.50), 24, 8); ck(1412, (-0.81, 0.27, 1.41), (0.60, 0.83, 1.52), 25, 8)
ck(1500, (-0.75, 0.31, 1.40), (0.66, 0.82, 1.54), 26, 8); ck(1592, (-0.71, 0.33, 1.40), (0.70, 0.81, 1.55), 27, 8)   # from his right-foot side (clear of OLDER)
# S8: whip down-left to his right side: hand, handle and face in frame
ck(1602, (-1.00, 0.18, 1.62), (-0.12, 0.88, 1.24), 32, 8); ck(1680, (-0.95, 0.28, 1.60), (-0.14, 0.88, 1.25), 34, 8)
ck(1749, (-0.85, 0.40, 1.62), (0.20, 0.82, 1.45), 32, 8)
# S9 portal 1: push into the boom monitor until it fills the frame at P_IN, then the Set C stage
FL, FT_ = screen_fill(OB['BoomMon_Screen'], 50)
ck(1772, FL + (FL - FT_).normalized() * 0.55 + V((0, -0.05, -0.12)), FT_ + V((0, 0, -0.03)), 46, 8); ck(P_IN, FL, FT_, 50, 8)   # under the lamp, on the screen axis
SEC_R = SEC['root'].matrix_world
def secw(p): return SEC_R @ V(p)
EYE_C = secw(SEC['eye']); TIP_C = secw(SEC['tip']); ART_C = secw(SEC['art0'])
SEC_IN_LOC = TIP_C + V((0.10, -1.15, 0.10)); SEC_IN_TGT = (EYE_C + TIP_C) / 2 + V((0, 0, 0.03))
ck(P_IN + 1, SEC_IN_LOC, SEC_IN_TGT, 40, 8)
ck(1900, TIP_C + V((0.30, -0.95, 0.18)), (TIP_C + ART_C) / 2, 42, 8)
ck(2000, TIP_C + V((0.20, -0.62, 0.20)), (TIP_C + ART_C) / 2, 46, 8)
ck(2062, TIP_C + V((-0.12, -0.88, 0.55)), secw(SEC['flap_c']), 40, 8)
# S10: skull-top 3/4 -> window CU -> (portal out) back in the room, pulling out of the screen
FC_ = secw(SEC['flap_c'])
ck(2150, FC_ + V((-0.32, -0.75, 0.65)), FC_, 40, 8); ck(2240, FC_ + V((-0.22, -0.66, 0.75)), FC_, 42, 8)   # behind the face: handle out of frame
ck(2330, FC_ + V((-0.14, -0.55, 0.55)), FC_ + V((0, 0.05, -0.08)), 42, 8); ck(2440, FC_ + V((-0.10, -0.58, 0.46)), FC_ + V((0, 0.08, -0.12)), 44, 8)
SEC_OUT_LOC = FC_ + V((-0.10, -0.66, 0.48)); SEC_OUT_TGT = FC_ + V((0, 0.08, -0.13))
ck(P_OUT - 1, SEC_OUT_LOC, SEC_OUT_TGT, 44, 8)
ck(P_OUT, FL, FT_, 50, 8)
ck(2532, FL + (FL - FT_).normalized() * 1.0 + V((-0.25, -0.30, -0.15)), FT_ + V((-0.4, -0.1, -0.35)), 40, 8)
# S11: low medium on the hand side; the hand + handle centre, monitor upper-left, his closed eye visible
sc.frame_set(2700); vl.update(); HW = KF_PV.matrix_world.translation.copy()
ck(2560, (-1.05, -0.25, 1.60), HW + V((0, 0.10, 0.08)), 32, 8); ck(2700, (-0.95, -0.15, 1.58), HW + V((0, 0.10, 0.08)), 34, 8)
ck(2892, (-0.85, -0.05, 1.55), HW + V((0, 0.08, 0.08)), 36, 8)
# S12: macro at the gauze ring (f/11) -> crane up to the monitor MCU (OLDER's hand lower-middle)
sc.frame_set(2930); vl.update(); KM12 = KF_PV.matrix_world.copy(); EW = KM12.translation + KM12.col[1].xyz.normalized() * 0.03
ck(2902, EW + V((-0.50, -0.30, -0.02)), EW + V((0, 0, -0.025)), 120, 16); ck(3040, EW + V((-0.47, -0.27, -0.01)), EW + V((0, 0, -0.02)), 120, 16)   # hand framed out (simplify rule)
ck(3050, (-0.92, -0.10, 1.60), HW + V((0, 0.10, 0.06)), 32, 8); ck(3200, (-0.84, 0.00, 1.62), HW + V((0, 0.08, 0.05)), 36, 8)   # S12: OLDER + MAIN mid shot (red ghost on the eye)
ck(3341, (-0.80, 0.08, 1.62), (0.0, 0.82, 1.38), 34, 8)
# S13: medium side view, the knife's full length; follow it up; then line up on the boom monitor for portal 2
sc.frame_set(3495); vl.update(); KH13 = KF_PV.matrix_world.translation.copy()
ck(3400, (-1.15, 0.35, 1.55), (-0.05, 0.85, 1.40), 32, 8); ck(3470, (-1.20, 0.40, 1.62), KH13 + V((0, 0, 0.0)), 32, 8)
ck(3505, (-1.10, 0.45, 1.72), KH13 + V((0.1, 0.1, 0.1)), 34, 8)
ck(P_WARD - 12, FL + (FL - FT_).normalized() * 0.55 + V((0, -0.05, -0.12)), FT_ + V((0, 0, -0.03)), 46, 8); ck(P_WARD, FL, FT_, 50, 8)   # under the lamp
# S14 portal 2: exit from the ward monitor, pull back to the bed (all three faces), slow arc; window light time-lapse
WL, WT = screen_fill(OB['WardMon_Screen'], 50)
ck(P_WARD + 1, WL, WT, 50, 8)
ck(3600, WL + (WL - WT).normalized() * 1.1 + V((0.3, -0.2, -0.2)), WARD + V((0.4, 6.0, 1.15)), 30, 8)
ck(3700, WARD + V((2.30, 4.40, 1.75)), WARD + V((0.45, 6.05, 1.05)), 24, 8)
ck(3820, WARD + V((2.05, 4.30, 1.70)), WARD + V((0.35, 6.10, 1.05)), 24, 8)
ck(3924, WARD + V((1.35, 4.70, 2.40)), WARD + V((0.10, 6.12, 1.00)), 26, 8)   # above OLDER's head
# S15: push to the face (front 3/4 from his right) as the sun beam arrives; the eye opens
for f, az, el, d, ln in ((3990, 40, 30, 0.85, 30), (4060, 36, 14, 0.52, 34), (4150, 34, 8, 0.48, 34)):
    l, t = around(f, az, el, d); ck(f, l, t, ln, 8)
# S16: two-shot (his face + OLDER's finger) -> hands CU -> feet CU (mirror of S4)
l, t = around(4220, 50, 8, 0.80, look=V((0, -0.10, 0.06))); ck(4220, l, t, 30, 8)
l, t = around(4330, 55, 10, 0.95, look=V((0, -0.15, 0.10))); ck(4330, l, t, 28, 8)
l, t = around(4420, 48, 6, 0.62); ck(4420, l, t, 32, 8)
sc.frame_set(4560); vl.update(); HC2 = (IKM['R'][0].matrix_world.translation + IKM['L'][0].matrix_world.translation) / 2
ck(4535, HC2 + V((0.10, -0.68, 0.18)), HC2, 34, 8); ck(4580, HC2 + V((0.18, -0.62, 0.14)), HC2, 34, 8)
sc.frame_set(4615); vl.update(); FT2 = (MRIG.matrix_world @ MRIG.pose.bones[P + 'RightFoot'].head + MRIG.matrix_world @ MRIG.pose.bones[P + 'LeftFoot'].head) / 2
ck(4600, WARD + V((2.35, 5.05, 1.30)), WARD + V((1.30, 6.13, 0.80)), 28, 8); ck(4644, WARD + V((2.30, 5.15, 1.36)), WARD + V((1.20, 6.13, 0.82)), 28, 8)
# S17: glide back to frame 1's composition (same az/el/dist in the head basis), then a slow push to the end
for f, az, el, d, ln in ((4720, 58, 4, 0.85, 28), (4800, 52, 2, 0.80, 28), (4958, 50, 0, 0.76, 28), (5100, 48, 0, 0.74, 28), (FEND, 46, 0, 0.72, 28)):
    l, t = around(f, az, el, d, look=V((0.13, 0, -0.04))); ck(f, l, t, ln, 8)   # face + the gown logo (tail)

def key_camera():
    ks = sorted(CK, key=lambda k: k[0]); prev = None; cuts = set(); hold = {}
    segs = [[ks[0]]]
    for k in ks[1:]:
        if 1 <= k[0] - segs[-1][-1][0] <= 4: segs.append([k])          # hard reframe
        else: segs[-1].append(k)
    for si, seg in enumerate(segs):
        fr = [k[0] for k in seg]
        a = fr[0] if si > 0 else 1
        b = segs[si + 1][0][0] - 1 if si + 1 < len(segs) else FEND
        if len(fr) == 1: fr, seg = [fr[0], fr[0] + 1], [seg[0], seg[0]]
        ch = [pchip(fr, [k[1][i] for k in seg]) for i in range(3)]; ct = [pchip(fr, [k[2][i] for k in seg]) for i in range(3)]
        cl = pchip(fr, [k[3] for k in seg]); cf = pchip(fr, [k[4] for k in seg])
        for f in range(a, b + 1):
            loc = V([c(f) for c in ch]); tgt = V([c(f) for c in ct])
            q = (tgt - loc).to_track_quat('-Z', 'Y')
            if prev is not None and q.dot(prev) < 0: q.negate()
            prev = q
            cam.location = loc; cam.rotation_quaternion = q; camd.lens = cl(f)
            camd.dof.focus_distance = max(0.1, (tgt - loc).length); camd.dof.aperture_fstop = max(4.0, cf(f))
            cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
            camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
        cuts.add(b)
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    return cuts
CUTS = key_camera(); sc['cuts'] = sorted(CUTS)
print('CAMERA_CUTS', sorted(CUTS))

# ---- S2 sticker panel (cross-section still, white border) parented to the camera, upper third, pops f250-370
bpy.ops.mesh.primitive_plane_add(size=1); pan = bpy.context.active_object; pan.name = 'Dev_StickerPanel'
pan.scale = (0.052, 0.052 * 16 / 9, 1); bpy.ops.object.transform_apply(scale=True)
pm = bpy.data.materials.new('Dev_StickerMat'); pm.use_nodes = True; N = pm.node_tree.nodes; L = pm.node_tree.links
for n in list(N):
    if n.type == 'BSDF_PRINCIPLED': N.remove(n)
t = N.new('ShaderNodeTexImage'); t.image = bpy.data.images['portal_in']; e = N.new('ShaderNodeEmission'); L.new(t.outputs['Color'], e.inputs['Color'])
L.new(e.outputs[0], N['Material Output'].inputs[0]); pan.data.materials.append(pm); link_to(pan, C_DEV)
bpy.ops.mesh.primitive_plane_add(size=1); bd = bpy.context.active_object; bd.name = 'Dev_StickerBorder'
bd.scale = (0.057, 0.052 * 16 / 9 + 0.005, 1); bpy.ops.object.transform_apply(scale=True)
bd.data.materials.append(glow_mat('Dev_StickerBorderMat', '#FFFFFF', 2.5)); link_to(bd, C_DEV)
for o, z in ((pan, 0.0), (bd, -0.0005)):
    o.parent = cam; o.location = (0.046, 0.082, -0.25 + z)      # 0.25 m, upper-right corner: in front of everything, clear of the face
for o in (pan, bd):
    for f, s_ in ((244, 0.01), (250, 1.12), (256, 1.0), (364, 1.0), (372, 0.01)):
        o.scale = (s_, s_, s_); o.keyframe_insert('scale', frame=f)
    hide_ranges(o, [(244, 372)])

for l_ in [o for o in OB if o.type == 'LIGHT']:
    l_.visible_camera = False; l_.visible_glossy = False if l_.data.type == 'AREA' else l_.visible_glossy
# ---- render settings (final package) + preview tag
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.03
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transmission_bounces = 6
sc.cycles.transparent_max_bounces = 12; sc.cycles.caustics_reflective = False; sc.cycles.caustics_refractive = False
r.use_persistent_data = False; r.use_simplify = True; r.simplify_subdivision_render = 2
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'; r.filepath = '//render/SUR001_####'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = 0.0
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
