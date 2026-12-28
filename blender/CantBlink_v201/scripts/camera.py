# exec'd from eye_anim.py: the one camera. Per-shot key lists (frame, location, target, lens, f-stop), PCHIP inside a shot;
# keys <= 4 frames apart mark a hard reframe (held, never travels through geometry, motion blur never mixes set-ups).
if OB.get('LogoSticker'):
    OB['LogoSticker'].animation_data_clear(); OB['LogoSticker'].hide_render = True; OB['LogoSticker'].hide_viewport = True   # client: no logo props
camd = bpy.data.cameras.new('FilmCam'); cam = OB.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.02; camd.clip_end = 300
camd.dof.use_dof = True
CK = {s: [] for s in SH}
def ck(s, f, loc, tgt, lens, fs=2.8):
    CK[s].append((f, V(loc), V(tgt), lens, fs))
def mid(a, b, t=0.5): return V(a).lerp(V(b), t)

def hm(f, up=0.06, fwd=0.05): return M.head(f, up, fwd)
def hw(f, up=0.07, fwd=0.05):
    if W: return W.head(f, up, fwd)
    if f < 606 or 948 <= f < 1631: return V((20.70, 0.75, 1.17))
    if f < 948: return V((38.85, 0.575, 0.92))
    if f < 1933:
        x, y, z, yaw = (59.25, 0.3 + (3.9 - 0.3) * min(1, max(0, (f - 1631) / 74)), 0, 90)
        return V((59.25, y + 0.08, 1.55))
    return V((81.12, -0.35, 1.17))
E = V((0, 0, 1.5))
def em(dx, dy, dz): return E + V((dx, dy, dz))       # eye-macro helper (eye centre at 0,0,1.5; face looks -Y)
# ---- S01 hook: extreme close-up of the drooping lid straining, slow push + 10 deg arc
# S01-S02 HOOK (0-2.2 s, director fix Dec 24): fast push-in on her real face, eyes wide open, unable to blink; the camera arcs in
# from head-and-shoulders to her eyes. (The isolated-eyelid macro opening was rejected.) The wall-monitor diagram follows at 133.
def hook(f, fwd, side, up=0.075): return hw(f, up, fwd) + V((0, side, 0))
ck(1, 1, hook(1, 1.05, 0.22, 0.10), hw(1, 0.05), 40, 2.8); ck(1, 36, hook(36, 0.80, 0.12, 0.085), hw(36, 0.06), 48, 2.8)
ck(1, 70, hook(70, 0.64, 0.05), hw(70, 0.07), 60, 2.8)
ck(2, 71, hook(71, 0.636, 0.048), hw(71, 0.07), 60, 2.8); ck(2, 100, hook(100, 0.54, 0.0), hw(100, 0.075), 74, 3.2)
ck(2, 132, hook(132, 0.48, -0.03), hw(132, 0.075), 88, 3.5)

# S03 opens over her shoulder onto MAIN beside the wall monitor (no full-screen diagram)
# S03 (story order: no doctor yet): her face from three angles while the VO explains the muscle (no flat diagram)
ck(3, 133, (20.30, 0.05, 1.36), hw(133), 50, 2.8); ck(3, 209, (20.26, 0.12, 1.35), hw(209), 56, 2.8)
ck(3, 210, (19.98, 0.36, 1.31), hw(210), 58, 2.8); ck(3, 245, (19.99, 0.40, 1.30), hw(245), 62, 2.8)
ck(3, 246, (20.22, 1.30, 1.38), hw(246), 52, 2.8); ck(3, 280, (20.18, 1.24, 1.37), hw(280), 58, 2.8)
# ---- S04 her face (85 mm), chin up, brows up
ck(4, 281, (19.86, 0.30, 1.30), hw(281), 70, 2.8)
ck(4, 289, (19.80, 0.45, 1.28), hw(289), 85, 2.8); ck(4, 338, (19.92, 0.52, 1.25), hw(338), 85, 2.8)
# ---- S05a eye macro: quick tilt down onto the failing blink, micro push
ck(5, 339, em(0.00, -1.66, 0.19), em(0.0, 0.0, 0.22), 100, 9); ck(5, 346, em(0.00, -1.66, 0.09), em(0.0, 0.0, 0.10), 100, 9)
ck(5, 375, em(0.03, -1.52, 0.09), em(0.0, 0.0, 0.10), 100, 9)
# ---- S05b MAIN close-up at the desk: concern -> resolve
ck(55, 376, (19.93, 0.50, 1.26), hw(376), 70, 2.8); ck(55, 424, (19.97, 0.46, 1.27), hw(424), 76, 2.8)   # her reaction (story order: MAIN enters at 'so doctors')
# ---- S06 arc round his right/back to an over-the-shoulder on the tablet (left index swipes the glass)
ck(6, 425, (19.24, 2.30, 1.62), hm(425), 70, 2.8); ck(6, 437, (19.20, 2.24, 1.62), hm(437), 76, 2.8)
ck(6, 440, (18.22, 1.16, 1.86), TAB_C + V((0, 0, 0.06)), 40, 5.6); ck(6, 504, (18.27, 1.30, 1.74), TAB_C + V((0, 0, 0.02)), 50, 5.6)
# ---- S07 push into the tablet (lime loop draws), pull back to his determined nod, whip out
pT = TAB_C + TAB_N * 0.42 + V((0, 0, 0.06))
ck(7, 505, (18.27, 1.30, 1.74), TAB_C + V((0, 0, 0.02)), 50, 5.6); ck(7, 535, (18.25, 1.24, 1.79), TAB_C, 95, 8); ck(7, 562, (18.24, 1.22, 1.80), TAB_C, 112, 8)
ck(7, 574, (18.24, 1.22, 1.80), TAB_C, 115, 8); ck(7, 578, (19.25, 2.40, 1.62), hm(578), 60, 2.8); ck(7, 596, (19.30, 2.34, 1.62), hm(596), 65, 2.8)
ck(7, 604, (19.30, 2.34, 1.62), hm(596) + V((0.9, -0.4, 0.2)), 50, 2.8)
# OR: whip-in from high to the foot of the table
ck(7, 606, (39.6, -1.2, 2.55), (38.4, 0.6, 1.2), 30, 4); ck(7, 629, (40.55, -1.05, 1.48), hm(629), 40, 2.8)
# ---- S08 low dolly over the drape toward MAIN at the head end (his hands hidden below the table edge)
ck(8, 630, (40.55, -1.05, 1.48), hm(630), 40, 2.8); ck(8, 684, (40.05, -0.80, 1.42), hm(684), 50, 2.8)
# ---- S09 rack focus: MAIN's face -> the sling coil in the steel dish; then rise toward her eye
DISH = OB['OR_dish'].matrix_world.translation
ck(9, 685, (39.35, 2.35, 1.28), hm(685), 85, 2.8); ck(9, 700, (39.32, 2.32, 1.25), hm(700), 85, 2.8)
# S09 reframed (audit): MAIN's arm lifts the sling from the dish beside him and carries it to her brow
ck(9, 716, (38.98, 2.05, 1.36), mid(DISH, hm(716), 0.45), 42, 4); ck(9, 735, (38.96, 1.98, 1.34), mid(DISH + V((0, 0, 0.12)), hm(735), 0.5), 45, 4)
ck(9, 755, (38.95, 1.70, 1.38), mid(V((38.58, 0.86, 1.0)), hm(755), 0.5), 48, 4)
# ---- S10 eye macro: track along the growing sling, tilt up to the brow muscle
# S10 macro in two <=1 s beats around a cut to MAIN working (audit)
ck(10, 756, em(0.07, -1.31, 0.14), em(0.0, 0.0, 0.19), 100, 10); ck(10, 815, em(0.02, -1.23, 0.20), em(0.0, 0.0, 0.235), 100, 10)
ck(10, 816, (38.42, -0.42, 1.30), hm(816), 55, 2.8); ck(10, 845, (38.38, -0.36, 1.30), hm(845), 58, 2.8)
ck(10, 846, em(-0.05, -1.22, 0.24), em(0.0, 0.0, 0.27), 100, 10); ck(10, 886, em(0.03, -1.48, 0.28), em(0.0, 0.0, 0.30), 100, 10)
# ---- S11 OR medium: plaster on her brow, MAIN sits back + nods
ck(11, 887, (39.55, -0.75, 1.35), mid(hw(887), hm(887), 0.35), 45, 4); ck(11, 947, (39.45, -0.95, 1.42), mid(hw(947), hm(947), 0.4), 42, 4)
# ---- S12 follow-up two-shot arc: MAIN demonstrates, she copies, push into her brow
ck(12, 948, (18.95, 1.18, 1.46), hw(948), 45, 2.8); ck(12, 981, (19.00, 1.20, 1.45), hw(981), 52, 2.8)
ck(12, 984, (21.38, 0.38, 1.40), hm(984), 50, 2.8); ck(12, 1015, (21.30, 0.42, 1.38), hm(1015), 58, 2.8); ck(12, 1030, (21.29, 0.42, 1.38), hm(1030), 60, 2.8); ck(12, 1045, (20.18, 0.10, 1.30), hw(1045), 60, 2.8)
ck(12, 1079, (20.16, 0.36, 1.27), hw(1079, 0.11), 85, 2.8)
# ---- S13 eye macro: push up the sling as the brow lifts the lid
# S13 macro in two beats around her face (audit)
ck(13, 1080, em(0.00, -1.48, 0.12), em(0.0, 0.0, 0.15), 100, 10); ck(13, 1135, em(0.03, -1.45, 0.24), em(0.0, 0.0, 0.25), 100, 10)
ck(13, 1136, (19.98, 0.36, 1.31), hw(1136), 58, 2.8); ck(13, 1165, (20.02, 0.38, 1.30), hw(1165), 62, 2.8)
ck(13, 1166, em(0.03, -1.45, 0.25), em(0.0, 0.0, 0.26), 100, 10); ck(13, 1212, em(-0.05, -1.58, 0.22), em(0.0, 0.0, 0.23), 100, 10)
# ---- S14 reverse arc on the macro, then CUT to her face relaxing, MAIN leaning in
ck(14, 1213, (21.32, 0.41, 1.39), hm(1213), 55, 2.8); ck(14, 1255, (21.29, 0.43, 1.38), hm(1255), 60, 2.8)   # MAIN reacts (audit)
ck(14, 1256, (20.30, -0.40, 1.32), hw(1256), 50, 2.8); ck(14, 1300, (20.28, -0.12, 1.28), hw(1300), 60, 2.8)
# ---- S15 macro: the lid closes; CUT to the exam two-shot, she opens her eyes and smiles
ck(15, 1301, (20.00, 0.31, 1.31), hw(1301), 60, 2.8); ck(15, 1340, (19.99, 0.29, 1.31), hw(1340), 58, 2.8)   # her real lid closes (audit)
ck(15, 1341, (19.98, 0.28, 1.31), hw(1341), 55, 2.8); ck(15, 1396, (20.10, 0.38, 1.28), hw(1396), 70, 2.8)
# ---- S16 over MAIN's right shoulder onto her; macro insert at "blink" (1446-1476)
ck(16, 1397, (19.05, 0.42, 1.48), hw(1397), 85, 2.8); ck(16, 1445, (19.10, 0.40, 1.47), hw(1445), 90, 2.8)
ck(16, 1477, (19.12, 0.40, 1.47), hw(1477), 90, 2.8); ck(16, 1494, (19.15, 0.40, 1.46), hw(1494), 92, 2.8)
# ---- S17 her face (85) -> pull back to the two-shot, MAIN's thumbs-up, whip out
ck(17, 1495, (19.95, 0.52, 1.26), hw(1495), 85, 2.8); ck(17, 1530, (19.98, 0.40, 1.28), hw(1530), 75, 2.8)
ck(17, 1548, (20.0, 0.36, 1.28), hw(1548), 70, 2.8); ck(17, 1551, (21.38, 0.40, 1.40), hm(1551) + V((0, 0, -0.15)), 40, 2.8)
ck(17, 1610, (21.28, 0.44, 1.38), hm(1610) + V((0, 0, -0.12)), 48, 2.8); ck(17, 1623, (21.27, 0.45, 1.38), hm(1623) + V((0, 0, -0.10)), 50, 2.8)
ck(17, 1630, (21.28, 0.44, 1.38), hm(1610) + V((-0.6, -1.6, 0.1)), 40, 2.8)
# ---- S18 corridor: tracking in front of her as she walks (50), she stops; push in to her eyes (pink ring)
def wy(f): return 0.3 + (3.9 - 0.3) * min(1.0, max(0.0, (f - 1631) / 74.0))
ck(18, 1631, (59.75, wy(1631) + 2.3, 1.55), hw(1631), 40, 4); ck(18, 1665, (59.70, wy(1665) + 2.1, 1.55), hw(1665), 45, 4)
ck(18, 1700, (59.62, wy(1700) + 1.5, 1.55), hw(1700), 55, 2.8); ck(18, 1740, (59.45, 4.85, 1.56), hw(1740), 85, 2.8)
ck(18, 1774, (59.42, 4.75, 1.56), hw(1774), 90, 2.8)
# ---- S19 whip to the kids at the far end (pointing, whisper bubbles), whip back to her face (sad peak)
KIDC = V((60.3, 10.1, 1.0))
ck(19, 1775, (59.42, 4.75, 1.56), hw(1775), 90, 2.8); ck(19, 1783, (59.70, 6.55, 1.30), KIDC + V((0, 0, 0.12)), 38, 5.6)
ck(19, 1850, (59.85, 7.35, 1.22), KIDC + V((0, 0, 0.15)), 45, 5.6)
ck(19, 1858, (59.45, 5.05, 1.52), hw(1858), 60, 2.8); ck(19, 1932, (59.42, 5.45, 1.54), hw(1932), 80, 2.8)
# ---- S20 bedroom "years later": from beyond the laptop (logo sticker on the lid in the foreground) push toward her
ck(20, 1933, (82.18, -0.50, 1.21), (81.45, -0.37, 1.04), 30, 8); ck(20, 2010, (82.16, -0.41, 1.20), (81.40, -0.36, 1.06), 38, 8)
# ---- S21 her screen (POV): the Share button ring, then CUT over the laptop to her face as she clicks and smiles
SCR = SCR_C
ck(21, 2011, SCR + V((-0.32, 0.02, 0.10)), SCR + V((0, -0.03, -0.02)), 42, 8); ck(21, 2050, SCR + V((-0.28, 0.01, 0.08)), SCR + V((0, -0.04, -0.03)), 46, 8)
ck(21, 2051, (82.12, -0.38, 1.19), hw(2051), 65, 2.8); ck(21, 2098, (82.10, -0.36, 1.18), hw(2098), 75, 2.8)
# ---- S22 his office (mustard tee): push in, delight, the tap, the heart pops out of the screen
ck(22, 2099, (18.90, 2.30, 1.40), hm(2099), 40, 2.8); ck(22, 2140, (18.85, 2.18, 1.38), hm(2140), 48, 2.8)
ck(22, 2152, (18.98, 2.10, 1.40), mid(hm(2152), HEART_BTN), 30, 4); ck(22, 2183, (19.02, 2.04, 1.42), HEART_BTN + V((0.3, -0.25, 0.15)), 28, 4)
# ---- S23 bedroom: the heart lands on her screen, hearts + comments stream up around her
# S23+S24 are ONE continuous final shot (client, Dec 28: the credit sits over the last 2 s of the final shot): from the hearts
# framing over the laptop the camera keeps pushing into her face to the last frame
ck(23, 2184, (82.17, -0.42, 1.22), (81.35, -0.35, 1.22), 36, 4); ck(23, 2212, (82.11, -0.41, 1.23), mid((81.35, -0.35, 1.28), hw(2212), 0.5), 42, 3.2)
ck(23, 2237, (82.035, -0.40, 1.24), hw(2237), 49, 2.8)
# ---- S24 (2238-2290) the ending: a slow arcing push on her smiling face, camera moving to the last frame
# (client, Dec 28: end on the final action shot, no eye macro, no ring, no end card; close-ups at 50-65 mm)
ck(24, 2238, (82.02, -0.40, 1.24), hw(2238), 50, 2.8); ck(24, 2262, (81.88, -0.36, 1.25), hw(2262), 56, 2.8)
ck(24, 2290, (81.80, -0.28, 1.27), hw(2290), 62, 2.8)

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
                e = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
                if prev is not None: e.make_compatible(prev)
                prev = e
                cam.location = loc; cam.rotation_euler = e; camd.lens = cl(f)
                camd.dof.focus_distance = max(0.1, (tgt - loc).length); camd.dof.aperture_fstop = max(2.0, cf(f))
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

# soft face key lights that ride with each character (warm key front-left-above, cool rim), keep faces modelled
def face_lights(ch, name, energy=35):
    k = OB.new(name + 'Key', bpy.data.lights.new(name + 'Key', 'AREA')); C_CH.objects.link(k); k.data.size = 0.8
    k.data.color = srgb('#FFE8D2'); k.parent = ch.root; k.location = (1.2, 0.8, 2.1); k.data.energy = energy
    k.rotation_euler = (V((0.1, 0, 1.4)) - V((1.2, 0.8, 2.1))).to_track_quat('-Z', 'Y').to_euler()
    r = OB.new(name + 'Rim', bpy.data.lights.new(name + 'Rim', 'AREA')); C_CH.objects.link(r); r.data.size = 0.5
    r.data.color = srgb('#BFE8FF'); r.parent = ch.root; r.location = (-1.0, -0.8, 2.0); r.data.energy = energy * 0.7
    r.rotation_euler = (V((0.0, 0, 1.4)) - V((-1.0, -0.8, 2.0))).to_track_quat('-Z', 'Y').to_euler()
    for l_ in (k, r): l_.visible_glossy = True
face_lights(M, 'Main')
if W: face_lights(W, 'Woman', 30)

# ---------------- render settings (final) + motion blur
r = sc.render
r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, 100
r.fps = 60; sc.frame_start = 1; sc.frame_end = FEND
sc.cycles.samples = 96; sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
sc.cycles.use_denoising = True; sc.cycles.denoiser = 'OPENIMAGEDENOISE'
sc.cycles.max_bounces = 6; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 3; sc.cycles.transparent_max_bounces = 16
r.use_motion_blur = True; r.motion_blur_shutter = 0.5; r.motion_blur_position = 'START'
r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGB'
r.filepath = '//render/CantBlink_####.png'
bpy.data.collections['LIB'].hide_render = True
if not sc.sequence_editor: sc.sequence_editor_create()
if os.path.exists(VO):
    try: sc.sequence_editor.strips.new_sound('VO', VO, 1, 1)
    except Exception:
        try: sc.sequence_editor.sequences.new_sound('VO', VO, 1, 1)
        except Exception as e: print('VO strip', e)
apply_set_ranges()
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
