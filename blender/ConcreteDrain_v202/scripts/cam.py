# exec'd from comp.py: the one camera (per-beat PCHIP keys; keys closer than 5 frames = hard reframe), DOF, face lights,
# truck decal placement, render settings, VO strip, save.
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.02; camd.clip_end = 1500
camd.dof.use_dof = True
CK = {s: [] for s in B}
def ck(s, f, loc, tgt, lens, fs=4.0):
    CK[s].append((f, V(loc), V(tgt), lens, fs))
W = ACT['HOME'][1]; W_N = ACT['NB'][1]                       # WOMAN (homeowner) / MAIN (neighbour) local -> world
def FACE(f, up=1.66, fwd=0.10): return W(f, fwd, 0, up)            # (heights scale to her 1.68 m inside W)
def FACE_N(f, up=1.66, fwd=0.10): return W_N(f, fwd, 0, up)
def GRIPC(f): return (wb_world(f, GRIP_L['R']) + wb_world(f, GRIP_L['L'])) / 2
def LIPW(f): return wb_world(f, LIP_L)
# ---- B1 hook (1-68): his fists tip the barrow; concrete slides to the lip. Camera on his left (+X) side, face out of frame
ck(1, 1, (0.98, 1.30, 1.04), GRIPC(1) * 0.55 + LIPW(1) * 0.45, 36, 8)
ck(1, 30, (0.92, 1.24, 1.02), GRIPC(30) * 0.55 + LIPW(30) * 0.45, 38, 8)
ck(1, 56, (0.80, 1.30, 0.98), LIPW(56) + V((0, 0.15, 0.05)), 34, 8)
ck(1, 68, (0.78, 1.10, 0.92), LIPW(68) + V((0, 0.05, -0.05)), 34, 8)
# ---- B2 (69-169): low at the box corner; concrete glugs over the lip into the opening; slow 15 deg arc + push
ck(2, 69, (0.95, 0.15, 0.62), V((0.0, 0.80, 0.05)), 30, 8)
ck(2, 125, (0.74, 0.0, 0.57), V((0.0, 0.83, 0.0)), 35, 8)
ck(2, 128, W_N(130, 1.25, -0.15, 1.52), FACE_N(130), 38, 2.8)      # the neighbour watches from her lawn and shakes his head
ck(2, 169, W_N(169, 1.10, -0.10, 1.54), FACE_N(169), 44, 2.8)
# ---- B3 (170-246): pull back + crane up: him tipping, the yard and the house behind
ck(3, 170, (1.1, -0.9, 0.75), FACE(170, 1.25), 28, 5.6)
ck(3, 210, (1.9, -3.0, 1.55), FACE(210, 1.10) + V((0, 0.5, 0)), 24, 5.6)
ck(3, 246, (2.3, -4.6, 2.2), FACE(246, 1.0) + V((0, 1.2, 0.2)), 22, 5.6)
# ---- B4 (247-372): dive into the opening, turn to the pipe mouth (ring at 276), then inside the pipe facing back as the concrete fills to the lens
ck(4, 247, (0.05, 0.42, 1.15), V((0.0, 0.55, -0.6)), 24, 8)
ck(4, 256, (0.30, 0.42, 0.30), V((0.05, 0.75, -1.2)), 22, 8)
ck(4, 262, (0.40, 0.42, -0.60), V((-0.05, 1.3, -1.0)), 22, 8)
ck(4, 265, (SX + 1.25, -3.6, -0.85), V((SX + 1.0, 0.0, -1.05)), 26, 8)   # cut to the cross-section before the dark pipe mouth (director fault 1)   # cross-section: the concrete fills her riser and seals the pipe
ck(4, 372, (SX + 1.05, -3.0, -1.0), V((SX + 1.0, 0.0, -1.20)), 28, 8)
# ---- B5 (373-534): his feet by the plug (no face on "She"), MCU face, CU trickle into the box, face again
ck(5, 373, (0.55, -0.35, 0.42), V((0.45, 1.2, 0.25)), 30, 8)
ck(5, 392, (0.62, -0.30, 0.45), V((0.5, 1.2, 0.28)), 32, 8)
ck(5, 393, W(393, 1.05, -0.25, 1.46), FACE(393, 1.60), 40, 2.8)
ck(5, 440, W(440, 0.95, -0.15, 1.48), FACE(440, 1.60), 46, 2.8)
ck(5, 442, (1.35, -0.25, 0.55), V((0.92, 0.6, 0.12)), 34, 8)
ck(5, 500, (1.25, -0.15, 0.50), V((0.85, 0.6, 0.12)), 38, 8)
ck(5, 502, W(502, 1.0, -0.30, 1.46), FACE(502, 1.60), 42, 2.8)
ck(5, 534, W(534, 0.92, -0.25, 1.48), FACE(534, 1.60), 46, 2.8)
# ---- B6 (535-610): top-down CU on the sinkhole, small push
ck(6, 535, (1.62, 0.28, 1.25), V((1.65, 0.72, 0.0)), 34, 8)
ck(6, 610, (1.64, 0.40, 1.05), V((1.65, 0.72, 0.0)), 38, 8)
# ---- B7 (611-779): CU on the smooth plug, whip up to his face, nods + thumbs-up
ck(7, 611, (0.45, -0.35, 0.72), V((0.0, 0.58, 0.10)), 32, 8)
ck(7, 658, (0.35, -0.25, 0.65), V((0.0, 0.58, 0.10)), 36, 8)
ck(7, 662, W(662, 1.25, -0.35, 1.5), FACE(662, 1.45), 32, 2.8)
ck(7, 693, W(693, 1.05, -0.30, 1.5), FACE(693, 1.48), 36, 2.8)
ck(7, 779, W(779, 0.90, -0.25, 1.55), FACE(779, 1.5), 40, 2.8)
# ---- B8 (780-1000): the cut face under his feet: him small on top, his inlet, riser and pipe; slow lateral track
ck(8, 780, (SX + 2.2, -6.2, -0.35), V((SX + 1.0, 0.0, -0.75)), 22, 8)
ck(8, 860, (SX + 1.3, -4.9, -0.45), V((SX + 0.6, 0.0, -0.80)), 24, 8)
ck(8, 863, (SX + 0.3, -2.5, -0.80), V((SX - 0.15, 0.0, -1.0)), 26, 8)        # CU his riser: the water runs down it
ck(8, 930, (SX + 0.2, -2.3, -1.45), V((SX - 0.05, 0.0, -1.80)), 28, 8)
ck(8, 933, (SX + 2.6, -2.7, -1.55), V((SX + 5.0, 0.0, -1.90)), 26, 8)        # along the trunk, away from his house
ck(8, 1000, (SX + 6.0, -2.9, -1.50), V((SX + 8.6, 0.0, -1.90)), 26, 8)
# ---- B9 (1001-1111): track along the trunk past the neighbours' inlets (dashes from 1039)
ck(9, 1001, (SX + 12.0, -8.5, -0.6), V((SX + 12.0, 0.0, -1.0)), 22, 8)
ck(9, 1111, (SX - 22.0, -8.5, -0.6), V((SX - 22.0, 0.0, -1.0)), 22, 8)
# ---- B10 (1112-1336): ride downstream with the water to the outfall, rise to the pond
ck(10, 1112, (SX + 37.0, -4.2, -1.5), V((SX + 40.2, 0.0, -1.9)), 26, 8)   # lands on the outfall: the water pours into the pond
ck(10, 1230, (SX + 38.2, -4.8, -1.2), V((SX + 41.5, 0.0, -1.85)), 26, 8)
ck(10, 1336, (SX + 45.5, -6.8, 0.2), V((SX + 48.0, 1.5, -1.7)), 26, 8)
# ---- B11 (1337-1436): whip back to his plug in the trunk
ck(11, 1337, (SX + 1.6, -5.2, -1.3), V((SX + 1.2, 0.0, -1.6)), 24, 8)
ck(11, 1436, (SX + 1.3, -4.4, -1.4), V((SX + 1.1, 0.0, -1.65)), 26, 8)
# ---- B12 (1437-1519): water presses on the plug, then up the neighbour's riser toward the street
ck(12, 1437, (SX - 1.0, -3.6, -1.55), V((SX - 1.0, 0.0, -1.75)), 26, 8)
ck(12, 1450, (SX - 1.6, -3.5, -1.55), V((SX - 1.6, 0.0, -1.7)), 26, 8)
ck(12, 1453, (SX - 12.0, -3.4, -1.4), V((SX - 12.0, 0.0, -1.5)), 26, 8)
ck(12, 1519, (SX - 12.0, -3.2, -0.1), V((SX - 12.0, 0.0, -0.4)), 28, 8)
# ---- B13 (1520-1668): street, rain starts; water climbs over the plugged inlet; his feet step back
ck(13, 1520, (0.95, -0.95, 0.38), V((0.25, 0.6, 0.12)), 30, 8)
ck(13, 1590, (0.85, -0.80, 0.40), V((0.25, 0.6, 0.14)), 34, 8)
ck(13, 1594, (NBX + 1.9, -2.6, 0.75), W_N(1600, 0, 0, 0.7), 28, 5.6)
ck(13, 1668, (NBX + 1.7, -2.2, 0.85), W_N(1660, 0, 0, 0.9), 30, 5.6)
# ---- B14 (1669-1811): the street lake and lawns, slow arc, push to him
ck(14, 1669, (NBX + 7.5, -7.5, 2.6), V((NBX + 2.0, 2.0, 0.6)), 24, 5.6)
ck(14, 1740, (NBX + 5.6, -4.8, 2.1), V((NBX + 2.2, 3.4, 0.9)), 26, 5.6)
ck(14, 1811, (NBX + 3.4, 1.0, 1.75), FACE_N(1800), 40, 2.8)
# ---- B15 (1812-2047): ECU the mosquito lands on still water; pull back to the swarm; MCU him swatting
ck(15, 1812, LAND + V((0.09, -0.12, 0.05)), LAND + V((0, 0, 0.01)), 50, 11)
ck(15, 1890, LAND + V((0.075, -0.10, 0.045)), LAND + V((0, 0, 0.012)), 55, 11)
ck(15, 1893, (NBX + 3.2, -5.0, 1.7), SW_C, 26, 5.6)
ck(15, 1960, (NBX + 2.4, -3.9, 1.6), SW_C + V((0.4, 0.8, 0.1)), 28, 5.6)
ck(15, 1963, W_N(1965, 1.35, -0.30, 1.55), FACE_N(1965), 34, 2.8)
ck(15, 2047, W_N(2047, 1.15, -0.20, 1.58), FACE_N(2047), 40, 2.8)
# ---- B16 (2048-2228): the county truck pulls up behind the stake; OTS on the notice; his shock
ck(16, 2048, (-0.1, 3.7, 2.35), V((-0.6, -0.9, 0.9)), 24, 5.6)
ck(16, 2104, (-0.4, 3.3, 2.2), V((-0.7, -0.9, 0.95)), 26, 5.6)
ck(16, 2106, (-1.55, 2.40, 1.92), NOTICE.location + V((0, 0, 0.02)), 34, 8)
ck(16, 2147, (-1.25, 1.72, 1.40), NOTICE.location + V((0, 0, 0.04)), 46, 8)
ck(16, 2165, (-1.20, 1.62, 1.33), NOTICE.location + V((0, 0, 0.04)), 50, 8)
ck(16, 2168, W(2170, 1.15, -0.25, 1.50), FACE(2170, 1.62), 36, 2.8)
ck(16, 2228, W(2228, 0.95, -0.15, 1.52), FACE(2228, 1.62), 42, 2.8)
# ---- B17 (2229-2455): face, counter rises from the water ($300), face, shrug, counter ticks, head sinks, pull back to the frame-1 curb composition
ck(17, 2229, W_N(2229, 1.2, -0.25, 1.52), FACE_N(2229), 34, 2.8)    # the neighbour reacts to the fine
ck(17, 2262, W_N(2262, 1.05, -0.20, 1.55), FACE_N(2262), 38, 2.8)
ck(17, 2265, (1.05, -0.75, 0.80), CNT_P + V((0, 0, 0.02)), 34, 8)
ck(17, 2300, (1.02, -0.65, 0.78), CNT_P + V((0, 0, 0.02)), 38, 8)
ck(17, 2303, W(2303, 1.55, -0.10, 1.30), FACE(2303, 1.30), 28, 4)
ck(17, 2348, W(2348, 1.45, -0.05, 1.30), FACE(2348, 1.30), 30, 4)
ck(17, 2351, (1.0, -0.72, 0.80), CNT_P + V((0, 0, 0.02)), 34, 8)
ck(17, 2408, (0.97, -0.60, 0.76), CNT_P + V((0, 0, 0.02)), 40, 8)
ck(17, 2411, W(2411, 1.2, -0.2, 1.45), FACE(2411, 1.4), 34, 2.8)
ck(17, 2425, W(2425, 1.4, -0.3, 1.5), FACE(2425, 1.35), 30, 4)
ck(17, FEND, (2.4, -2.6, 1.4), V((0.9, 0.9, 0.7)), 26, 5.6)

def key_camera():
    prev = None; cuts = set()
    for s, (a, b) in B.items():
        ks = sorted(CK[s], key=lambda k: k[0])
        if not ks: continue
        segs = [[ks[0]]]
        for k in ks[1:]:
            if k[0] - segs[-1][-1][0] <= 4: segs.append([k])
            else: segs[-1].append(k)
        for si, seg in enumerate(segs):
            f0 = a if si == 0 else seg[0][0]
            f1 = (segs[si + 1][0][0] - 1) if si + 1 < len(segs) else b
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
                camd.dof.focus_distance = max(0.1, (tgt - loc).length); camd.dof.aperture_fstop = max(1.8, cf(f))
                cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
                camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
        cuts.add(b)
    for idb in (cam, camd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    return cuts
CUTS = key_camera()
sc['cuts'] = sorted(CUTS)
# face key light that travels with him (warm soft key front-left above) + cool rim
for nm_, rt_ in (('W', W_ROOT), ('M', M_ROOT)):
    key_l = OB.new('FaceKey_' + nm_, bpy.data.lights.new('FaceKey_' + nm_, 'AREA')); C_CH.objects.link(key_l); key_l.data.size = 0.9
    key_l.data.color = srgb('#FFE6CC'); key_l.parent = rt_; key_l.location = (1.3, 0.9, 2.3)
    key_l.rotation_euler = (V((0.1, 0, 1.5)) - V((1.3, 0.9, 2.3))).to_track_quat('-Z', 'Y').to_euler()
    key_l.data.energy = 45; key_l.visible_camera = False; key_l.visible_glossy = False
    rim_l = OB.new('FaceRim_' + nm_, bpy.data.lights.new('FaceRim_' + nm_, 'AREA')); C_CH.objects.link(rim_l); rim_l.data.size = 0.6
    rim_l.data.color = srgb('#BFE4FF'); rim_l.parent = rt_; rim_l.location = (-1.2, -0.9, 2.1)
    rim_l.rotation_euler = (V((0.0, 0, 1.5)) - V((-1.2, -0.9, 2.1))).to_track_quat('-Z', 'Y').to_euler()
    rim_l.data.energy = 30; rim_l.visible_camera = False; rim_l.visible_glossy = False
# catchlight + soft eye fill on the camera (director: MAIN's eyes read as dark glasses): small, visible to glossy rays only
ctl = OB.new('EyeCatch', bpy.data.lights.new('EyeCatch', 'AREA')); sc.collection.objects.link(ctl); ctl.parent = cam
ctl.location = (0.0, 0.12, 0.05); ctl.data.size = 0.25; ctl.data.energy = 6.0; ctl.data.color = srgb('#FFF6EA'); ctl.visible_camera = False
for f, e in ((1, 6.0), (246, 6.0), (247, 0.0), (372, 0.0), (373, 6.0)):   # off in the box / section: it showed as a glint on wet concrete
    ctl.data.energy = e; ctl.data.keyframe_insert('energy', frame=f)
for fc in iter_fcurves(ctl.data.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# a small fill light on the camera inside the pipe (B4) so the concrete front reads
cl_ = OB.new('CamFill', bpy.data.lights.new('CamFill', 'POINT')); sc.collection.objects.link(cl_); cl_.parent = cam; cl_.location = (0.05, 0.08, 0.0)
cl_.data.shadow_soft_size = 0.05; cl_.visible_camera = False; cl_.visible_glossy = False
for f, e in ((1, 0.0), (279, 0.0), (280, 3.0), (372, 3.0), (373, 0.0)):
    cl_.data.energy = e; cl_.data.keyframe_insert('energy', frame=f)
for fc in iter_fcurves(cl_.data.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# inlet shaft light only while the camera is inside (B4)
shaft = OB['InletShaft']
for f, e in ((1, 0.0), (246, 0.0), (247, 2.5), (372, 2.5), (373, 0.0)):
    shaft.data.energy = e; shaft.data.keyframe_insert('energy', frame=f)
for fc in iter_fcurves(shaft.data.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# ---------------- render settings (final) + motion blur
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 16
sc.cycles.transmission_bounces = 4
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.filepath = '//render/ConcreteDrain_####.png'
vl.layer_collection.children['LIB'].exclude = True
if not sc.sequence_editor: sc.sequence_editor_create()
vo_path = os.path.join(AS, 'C22_VO.mp3')
if os.path.exists(vo_path):
    try: sc.sequence_editor.strips.new_sound('VO', vo_path, 1, 1)
    except Exception:
        sc.sequence_editor.sequences.new_sound('VO', vo_path, 1, 1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
