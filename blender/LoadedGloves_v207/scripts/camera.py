# exec'd from devices.py: the one camera. Per-shot key lists (frame, location, target, lens, f-stop), PCHIP inside a segment,
# hard reframes (keys <= 4 frames apart) split a shot and hold (CONSTANT), so the camera never travels through geometry and
# motion blur never mixes two set-ups. Positions are computed from the animated characters (faces, hands) at each key.
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.02; camd.clip_end = 400
camd.dof.use_dof = True
CK = {s: [] for s in SH}
def ck(s, f, loc, tgt, lens, fs=2.8):
    CK[s].append((f, V(loc), V(tgt), lens, fs))
def FACE(k, f): return head_w(k, f, fwd=0.07, up=0.09)
def FR(k, f, lx, ly, lz):
    """offset from k's face in k's root frame (x = where he faces, y = his left)"""
    _, x, y, z, yaw = loc_of(k, f); c, s_ = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
    return FACE(k, f) + V((c * lx - s_ * ly, s_ * lx + c * ly, lz))
MID = lambda f: (FACE('Y', f) + FACE('S', f)) / 2
# ---- S01: the hook (glove on the son's face, slow motion), medium, whip to SECOND, the combo arc
# v202 HOOK rule: the first 2 s are a moving 3D push-in on the dramatic moment (the hook landing), ~1.3 m -> 0.75 m
ck(1, 1, FR('Y', 1, 0.95, 0.90, 0.10), FR('Y', 1, 0.0, 0.05, -0.02), 40, 8)
ck(1, 22, FR('Y', 22, 0.62, 0.78, 0.06), FR('Y', 22, 0.0, 0.03, 0.0), 41, 8)
ck(1, 40, FR('Y', 40, 0.44, 0.62, 0.04), FR('Y', 40, 0.0, 0.0, 0.0), 42, 8)
ck(1, 41, (0.10, -1.55, 2.25), MID(50) + V((0, 0, -0.30)), 30, 5.6)
ck(1, 66, (0.00, -1.45, 2.28), MID(66) + V((0, 0, -0.30)), 31, 5.6)
ck(1, 67, FACE('S', 67) + V((0.52, -0.66, -0.06)), FACE('S', 67), 40, 4)
ck(1, 116, FACE('S', 116) + V((0.40, -0.48, -0.04)), FACE('S', 116), 44, 4)          # v202: slow dolly-in, not only a zoom
ck(1, 117, (-0.55, -1.35, 2.35), MID(130) + V((0, 0, -0.32)), 28, 5.6)
ck(1, 150, (-0.05, -1.45, 2.40), MID(150) + V((0, 0, -0.32)), 28, 5.6)
ck(1, 180, (0.45, -1.30, 2.38), MID(180) + V((0, 0, -0.32)), 29, 5.6)
# ---- S02: push along the glove's path into the son's face (slow-mo hook f196), then a slow orbit on his face (bruise blooms)
# son's front-left, above his gloves (they stay below the frame); SECOND's hook enters from screen left onto his cheek
ck(2, 181, FR('Y', 181, 0.62, 0.78, 0.22), FACE('Y', 196) + V((0, 0, 0.02)), 44, 5.6)
ck(2, 196, FR('Y', 196, 0.55, 0.72, 0.20), FACE('Y', 196) + V((0, 0, 0.02)), 48, 5.6)
ck(2, 236, FR('Y', 236, 0.50, 0.76, 0.18), FACE('Y', 236), 50, 5.6)
ck(2, 238, FR('Y', 238, 0.50, 0.80, 0.18), FACE('Y', 238), 48, 5.6)
ck(2, 250, FR('Y', 250, 0.50, 0.80, 0.18), FACE('Y', 250), 48, 5.6)
ck(2, 262, FR('Y', 262, 0.48, 0.82, 0.17), FACE('Y', 262), 48, 5.6)
ck(2, 300, FR('Y', 300, 0.42, 0.86, 0.16), FACE('Y', 300), 50, 5.6)
ck(2, 342, FR('Y', 342, 0.34, 0.90, 0.14), FACE('Y', 342), 52, 5.6)
# ---- S03: over the ring to the father at the ropes, then on the apron, 3/4 front of his face
# v206 (director: ropes across his face; wide-lens distortion): from his left, between the apron edge and the ropes, 55-58 mm
ck(3, 343, FR('M', 343, 0.40, 1.10, 0.04), FACE('M', 343) + V((0, 0, -0.10)), 52, 4)
ck(3, 430, FR('M', 430, 0.40, 0.92, 0.02), FACE('M', 430) + V((0, 0, -0.09)), 56, 4)
ck(3, 432, FR('M', 432, 0.42, -0.95, 0.02), FACE('M', 432) + V((0, 0, -0.10)), 55, 2.8)        # from his right, outside the ropes
ck(3, 526, FR('M', 526, 0.42, -0.84, 0.02), FACE('M', 526) + V((0, 0, -0.10)), 58, 2.8)
# ---- S04: push in on his eyes, over his shoulder to the son, bruise macro, back to the father pointing
ck(4, 527, FR('M', 527, 0.42, 0.82, 0.03), FACE('M', 527) + V((0, 0, -0.07)), 60, 2.8)     # v206: medium close-up from his left, push-in
ck(4, 604, FR('M', 604, 0.42, 0.68, 0.03), FACE('M', 604) + V((0, 0, -0.06)), 65, 2.8)
ck(4, 606, FR('M', 606, -0.32, -0.30, 0.20), FACE('Y', 620), 72, 4)
ck(4, 648, FR('M', 648, -0.30, -0.28, 0.21), FACE('Y', 648), 78, 4)
ck(4, 650, FR('Y', 650, 0.44, 0.36, -0.14), FR('Y', 650, 0.03, 0.06, -0.02), 55, 8)
ck(4, 719, FR('Y', 719, 0.38, 0.30, -0.13), FR('Y', 719, 0.03, 0.06, -0.02), 60, 8)
ck(4, 721, FR('M', 721, 0.42, -1.00, 0.04), FACE('M', 721) + V((0, 0, -0.12)), 52, 2.8)   # v206: from his right, outside the ropes
ck(4, 784, FR('M', 784, 0.42, -1.12, 0.04), FACE('M', 784) + V((0, 0, -0.14)), 50, 2.8)
# ---- S05: the winner celebrates (from the floor), then tracking the father's rush at chest height
ck(5, 785, (1.45, -5.30, 1.72), Wc('S', 800, (0, 0, 1.75)), 30, 4)
ck(5, 890, (1.10, -5.10, 1.80), Wc('S', 890, (0, 0, 1.75)), 32, 4)
def Wm(f, l):
    sc.frame_set(f); return mroot.matrix_world @ V(l)
for f in list(range(892, 948, 8)) + [947]:
    ck(5, f, Wm(f, (0.55, -1.15, 1.48)), Wm(f, (0.18, 0.0, 1.42)), 34, 2.8)
# ---- S06-S07: the grab (from the hand side), the squeeze, whip up to his face
GCv = V(sc['GC'])
ck(6, 948, GCv + V((1.20, -1.00, -0.02)), GCv + V((0, -0.02, 0.20)), 32, 8)      # whole face of SECOND above the grab, glove + hand clear
ck(6, 1056, GCv + V((1.02, -0.86, -0.02)), GCv + V((0, -0.02, 0.18)), 35, 8)
ck(7, 1057, GCv + V((0.44, -0.36, -0.07)), GCv + V((0, -0.05, -0.06)), 48, 9)
ck(7, 1099, GCv + V((0.40, -0.33, -0.07)), GCv + V((0, -0.05, -0.06)), 50, 9)
ck(7, 1101, FR('M', 1101, 0.42, 1.00, 0.02), head_w('M', 1101, fwd=0.0, up=0.05), 55, 2.8)   # v206: 55-58 mm from his left (his raised arm is on the right), outside the ropes
ck(7, 1122, FR('M', 1122, 0.42, 0.94, 0.02), head_w('M', 1122, fwd=0.0, up=0.05), 56, 2.8)
ck(7, 1136, FR('M', 1136, 0.42, 0.91, 0.02), head_w('M', 1136, fwd=0.0, up=0.05), 57, 2.8)
ck(7, 1145, FR('M', 1145, 0.42, 0.88, 0.02), head_w('M', 1145, fwd=0.0, up=0.05), 58, 2.8)
# ---- S08: the nowhere stage, slow orbit of the glove on its turntable (ghost of a normal glove inflates round it)
Cg = V((NW.x, NW.y, TZ + 0.15))
# v206 (director): MAIN at the table squeezing the glove, a 1 s insert of the thin-vs-normal ghost, back to his face
GTC8 = V((TABLE_C.x - 0.05, TABLE_C.y - 0.02, TT + 0.07))
ck(8, 1146, V((TABLE_C.x - 0.04, TABLE_C.y - 1.30, TT + 0.26)), GTC8 + V((0, 0.26, 0.34)), 44, 5.6)      # glove in his hands + his face
ck(8, 1204, V((TABLE_C.x - 0.05, TABLE_C.y - 1.18, TT + 0.27)), GTC8 + V((0, 0.26, 0.35)), 46, 5.6)
for f in (1205, 1225, 1245, 1264):
    a = math.radians(-100 + (f - 1146) / 169.0 * 70)
    ck(8, f, Cg + V((0.78 * math.cos(a), 0.78 * math.sin(a), 0.20)), Cg, 50, 8)
ck(8, 1265, FR('M', 1265, 0.92, 0.18, -0.32), FACE('M', 1265) + V((0, 0, -0.04)), 56, 4)
ck(8, 1315, FR('M', 1315, 0.84, 0.15, -0.30), FACE('M', 1315) + V((0, 0, -0.04)), 58, 4)
# ---- S09: officials' table (father points), the magnifier, the holes, padding drifting out
ck(9, 1316, TABLE_C + V((0.40, -1.55, 1.36)), TABLE_C + V((0.0, 0.22, 1.12)), 30, 4)
ck(9, 1411, TABLE_C + V((0.18, -1.38, 1.30)), TABLE_C + V((0.0, 0.22, 1.10)), 32, 4)
sc.frame_set(1440); MAGC = OB['Magnifier'].matrix_world.translation.copy()
ck(9, 1413, MAGC + V((0.02, -0.30, 0.40)), MAGC + V((0, 0, -0.25)), 40, 8)
ck(9, 1435, MAGC + V((0.01, -0.22, 0.34)), MAGC + V((0, 0, -0.25)), 44, 8)
sc.frame_set(1440); HW_ = HOLES[1][0].matrix_world.translation.copy()
ck(9, 1437, HW_ + V((0.0, -0.13, 0.31)), HW_, 50, 11)
ck(9, 1463, HW_ + V((0.0, -0.12, 0.30)), HW_, 51, 11)
ck(9, 1465, FR('M', 1465, 0.82, -0.28, -0.34), FACE('M', 1465) + V((0, 0, -0.03)), 56, 4)      # v206: his reaction to the holes (low, under his eyeline)
ck(9, 1488, FR('M', 1488, 0.78, -0.25, -0.33), FACE('M', 1488) + V((0, 0, -0.03)), 58, 4)
# low in front of the table: the glove (holes up) in the lower frame, the father's whole face above it (no crop)
ck(9, 1490, V((TABLE_C.x + 0.10, TABLE_C.y - 0.70, TT + 0.20)), GTC + V((0, 0.30, 0.42)), 30, 5.6)
ck(9, 1594, V((TABLE_C.x + 0.02, TABLE_C.y - 0.62, TT + 0.22)), GTC + V((0, 0.30, 0.44)), 32, 5.6)
# ---- S10: orbit round the corner stool, push in to the son's bruised eye
for i, f in enumerate(range(1595, 1692, 16)):
    a = math.radians(12 + i * 4.5)          # arc kept clear of the corner post
    ck(10, f, Wc('Y', f, (1.65 * math.cos(a), 1.65 * math.sin(a), 1.30)), Wc('Y', f, (0.18, -0.25, 0.85)), 30, 4)
ck(10, 1692, Wc('Y', 1692, (1.65 * math.cos(math.radians(40)), 1.65 * math.sin(math.radians(40)), 1.30)), Wc('Y', 1692, (0.18, -0.25, 0.85)), 30, 4)
ck(10, 1694, FR('Y', 1694, 0.44, 0.16, -0.30), FR('Y', 1694, 0.02, 0.05, -0.05), 46, 5.6)
ck(10, 1815, FR('Y', 1815, 0.32, 0.12, -0.26), FR('Y', 1815, 0.02, 0.05, -0.05), 52, 5.6)
# ---- S11: eye macro, his blurred POV of his father, pull back from the gloves lying beside the stool
ck(11, 1816, FR('Y', 1816, 0.30, 0.13, -0.16), FR('Y', 1816, 0.03, 0.035, -0.03), 55, 8)
ck(11, 1888, FR('Y', 1888, 0.27, 0.11, -0.15), FR('Y', 1888, 0.03, 0.035, -0.03), 58, 8)
def HEADC(k, f): return head_w(k, f, fwd=0.0, up=0.10)     # eye level on the head axis
# v203 (director: the high-angle close-up squashed MAIN's face and showed his hair as a plastic swirl): eye-level medium
# close-up from in front of him, over his son's head, 50 mm (head to chest)
ck(11, 1890, FR('M', 1890, 1.15, 0.30, -0.02), FR('M', 1890, 0.0, 0.0, -0.12), 50, 4)
ck(11, 2003, FR('M', 2003, 1.02, 0.26, -0.02), FR('M', 2003, 0.0, 0.0, -0.11), 52, 4)
G0 = (GY_OFF[0].location + GY_OFF[1].location) / 2
ck(11, 2005, Wc('Y', 2005, (0.78, 1.00, 0.55)), G0, 40, 8)        # open front-left of the son (the start was inside his legs: black frames)
ck(11, 2060, Wc('Y', 2060, (1.15, 1.05, 1.00)), Wc('Y', 2060, (0.20, 0.20, 0.78)), 28, 5.6)
ck(11, 2114, Wc('Y', 2114, (1.60, 1.30, 1.30)), Wc('Y', 2114, (0.15, 0.05, 0.85)), 26, 5.6)
# ---- S12: the cell: truck past the bars, rack to the trainer, handcuff macro, the gloves on the hook + BANNED
# v204 (director: from above, the seated boxer read as standing): lower front-left 3/4 so both sitters' thighs read on the mattress
ck(12, 2115, CL + V((-1.35, 1.70, 0.95)), (FACE('S', 2120) + FACE('O', 2120)) / 2 + V((0, 0, -0.42)), 24, 4)
ck(12, 2158, CL + V((-1.12, 1.62, 0.95)), (FACE('S', 2158) + FACE('O', 2158)) / 2 + V((0, 0, -0.40)), 26, 4)
ck(12, 2160, CL + V((0.05, 1.25, 1.38)), FACE('O', 2160), 40, 2.8)
ck(12, 2215, CL + V((0.40, 1.30, 1.30)), FACE('O', 2215), 44, 2.8)
ck(12, 2270, CL + V((0.75, 1.42, 1.28)), FACE('O', 2270), 48, 2.8)
HG = HOOK + V((0, 0, -0.32))
ck(12, 2272, HG + V((0.10, 0.55, 0.05)), HG, 42, 5.6)
ck(12, 2331, HG + V((0.08, 0.80, 0.07)), HG, 40, 5.6)
# v207: the BANNED gloves for 1 s, then the trainer reacts (low enough to see his face under the cap)
ck(12, 2332, CL + V((0.30, 1.40, 1.02)), FACE('O', 2340) + V((0, 0, -0.03)), 55, 2.8)
ck(12, 2374, CL + V((0.26, 1.32, 1.00)), FACE('O', 2374) + V((0, 0, -0.03)), 58, 2.8)
# ---- S13: his face drops (he admits it), the cutaway glove on the nowhere stage, padding out, plaster hardens, glove flies
ck(13, 2375, FR('S', 2375, 0.58, 0.10, -0.34), FACE('S', 2375), 40, 2.8)
ck(13, 2446, FR('S', 2446, 0.52, 0.08, -0.42), FACE('S', 2446), 44, 2.8)
# v207 (director): glove inserts of 1 s or less, in the real room (officials' table), cut with MAIN and the trainer reacting;
# end on father and son with a clear push-in
Cc = V(sc['CUTP']) + V((0, 0, 0.15))
def CUT13(f, f0):
    t = (f - f0) / 60.0; a = math.radians(150 + t * 30); r_ = 0.70 - 0.12 * t
    return Cc + V((r_ * math.cos(a), r_ * math.sin(a), 0.16 - 0.04 * t)), Cc + V((0, 0, -0.02)), 50 + 4 * t
ck(13, 2447, FR('M', 2447, 0.95, -0.40, -0.16), FACE('M', 2447) + V((0, 0, -0.05)), 55, 2.8)
ck(13, 2506, FR('M', 2506, 0.85, -0.36, -0.15), FACE('M', 2506) + V((0, 0, -0.05)), 58, 2.8)
for f in (2507, 2527, 2547, 2566):
    l_, t_, ln_ = CUT13(f, 2507); ck(13, f, l_, t_, ln_, 8)
ck(13, 2567, CL + V((0.30, 1.40, 0.90)), FACE('O', 2567) + V((0, 0, -0.03)), 55, 2.8)
ck(13, 2626, CL + V((0.26, 1.32, 0.88)), FACE('O', 2626) + V((0, 0, -0.04)), 58, 2.8)
for f in (2627, 2647, 2667, 2686):
    l_, t_, ln_ = CUT13(f, 2627); ck(13, f, l_, t_, ln_, 8)
ck(13, 2687, Wc('Y', 2687, (2.15 * math.cos(math.radians(26)), 2.15 * math.sin(math.radians(26)), 1.34)), Wc('Y', 2687, (0.10, -0.30, 1.00)), 32, 4)
ck(13, 2760, Wc('Y', 2760, (1.70 * math.cos(math.radians(31)), 1.70 * math.sin(math.radians(31)), 1.42)), Wc('Y', 2760, (0.06, -0.36, 1.18)), 36, 4)
ck(13, FEND, Wc('Y', FEND, (1.30 * math.cos(math.radians(36)), 1.30 * math.sin(math.radians(36)), 1.52)), Wc('Y', FEND, (0.02, -0.42, 1.36)), 40, 4)

def key_camera():
    prev = None; cuts = set()
    for s, (a, b) in SH.items():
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
                q = (tgt - loc).to_track_quat('-Z', 'Y')
                e = q.to_euler('XYZ', prev) if prev is not None else q.to_euler('XYZ')   # closest to the previous key: no 2*pi flips (f1715 motion-blur sweep)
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
# face key light that follows the camera (soft, warm, above-left of the lens) + a cool rim on the active subject side
key_l = OB.new('FaceKey', bpy.data.lights.new('FaceKey', 'AREA')); C_FX.objects.link(key_l); key_l.data.size = 0.8
key_l.data.color = srgb('#FFE6CC'); key_l.data.energy = 10
key_l.parent = cam; key_l.location = (-0.55, 0.45, 0.25); key_l.rotation_euler = (math.radians(-8), math.radians(-14), 0)
key_l.data.cycles.max_bounces = 2 if hasattr(key_l.data, 'cycles') else 0
key_l.visible_camera = False if hasattr(key_l, 'visible_camera') else None
# ---------------- render settings (final) + motion blur
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 12
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.filepath = '//render/LoadedGloves_####.png'
if not sc.sequence_editor: sc.sequence_editor_create()
vo_path = os.path.join(AS, 'C33_VO.mp3')
if os.path.exists(vo_path):
    try: sc.sequence_editor.strips.new_sound('VO', vo_path, 1, 1)
    except Exception:
        sc.sequence_editor.sequences.new_sound('VO', vo_path, 1, 1)
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
