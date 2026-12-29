# WTF-005 camera (exec'd from build.py: uses sc, CAM, SH, MC0, MB0, D, HERO, HG, rootA, SCR_C, FEND).
# Per-shot key poses -> PCHIP per component, baked every frame; hard cuts between shots (the last frame of a shot is CONSTANT,
# so motion blur never smears across a cut). Track-to with world up: level horizon, no roll.
def wpos(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()
K = {s: [] for s in SH}
def ck(s, f, loc, tgt, lens=35.0): K[s].append((f, V(loc), V(tgt), lens))
M = MC0
# S1 lab hook: front-right of MAIN at the eyepieces, knob hand + monitor in frame, fast push
ck(1, 1, (1.38, -0.98, 1.52), (0.48, 0.10, 1.28), 24); ck(1, 84, (1.12, -0.76, 1.46), (0.46, 0.14, 1.28), 24)
ck(1, 121, (0.98, -0.64, 1.42), (0.45, 0.16, 1.28), 24)   # hook rule: MAIN + moving camera for the first 2 s
# S2 micro: orbit 25 deg + push 15 %, the mother ~70 % of the width
for f, a, d, h in ((85, -26, 4.5, 0.55), (200, -4, 3.95, 0.4), (316, 18, 3.55, 0.3)):
    r = math.radians(a); ck(2, f, M + V((math.sin(r) * d, -math.cos(r) * d, h)), M + V((0, -0.12, 0.05)), 30)
# S3 micro: push toward the BABY (stays outside the shell), swing on "it can start" (f440)
hg = lambda f: wpos(HG, f)
hb = lambda f: wpos(HERO, f)
ck(3, 317, M + V((0.75, -3.7, 0.55)), hb(317), 30); ck(3, 438, M + V((0.38, -2.55, 0.28)), hb(438), 30)
ck(3, 470, M + V((-0.32, -2.42, 0.22)), hb(470).lerp(hg(470), 0.5), 30); ck(3, 560, M + V((-0.12, -1.92, 0.14)), hb(560).lerp(hg(560), 0.7), 30)
ck(3, 646, M + V((0.0, -1.68, 0.10)), hb(646).lerp(hg(646), 0.8), 30)
# v202 inserts (director audit: no 8.5 s of microscope view without MAIN)
# S11 lab (f229-316): close on MAIN at the eyepieces leaning in, eyes widening (50 mm, slow push)
ck(11, 229, (1.24, -0.86, 1.42), (0.44, 0.0, 1.32), 65); ck(11, 316, (1.14, -0.78, 1.42), (0.43, 0.0, 1.34), 65)
# S12 lab (f439-528): MAIN pulls back from the eyepieces and glances at the monitor (MAIN + monitor, arc)
ck(12, 439, (1.40, -1.00, 1.52), (0.50, 0.14, 1.30), 24); ck(12, 528, (1.26, -1.06, 1.50), (0.50, 0.20, 1.32), 24)
# S13 micro (f529-646): close push on the dividing cell -> the grandbaby
ck(13, 529, M + V((-0.20, -2.05, 0.16)), hb(529).lerp(hg(529), 0.6), 30); ck(13, 646, M + V((0.0, -1.68, 0.10)), hb(646).lerp(hg(646), 0.8), 30)
# S4 lab: low arc, MAIN straightens and points at the monitor
ck(4, 647, (1.48, -0.62, 1.16), (0.28, 0.05, 1.36), 28); ck(4, 720, (1.30, -1.00, 1.18), (0.32, 0.18, 1.38), 28)
ck(4, 791, (1.05, -1.32, 1.20), (0.40, 0.30, 1.40), 28)
# S5 micro: pull-out grandbaby -> baby -> whole mother
ck(5, 792, M + V((-0.18, -1.85, 0.14)), hg(792), 35); ck(5, 880, M + V((-0.05, -2.6, 0.3)), hb(880), 35)
ck(5, 1023, M + V((0.45, -5.0, 0.85)), M + V((0, -0.1, 0)), 35)
# S6 lab: MAIN leans to the monitor, monitor upper half, slow push
ck(6, 1024, (1.46, -0.66, 1.66), (0.46, 0.36, 1.40), 22); ck(6, 1146, (1.30, -0.50, 1.62), (0.48, 0.40, 1.38), 22)
# S7 micro: wall patch at the pole, micro-push, 4-frame shake on the tear (f1190), pull-back 12 %
P7 = M + D * 0.45
ck(7, 1147, M + V((0.35, -4.0, 1.7)), P7, 35); ck(7, 1188, M + V((0.30, -3.8, 1.62)), P7, 35)
ck(7, 1260, M + V((0.40, -4.35, 1.85)), P7 + D * 0.3, 35)
# S8 micro: wide, then track the hero baby out of the opening
ck(8, 1261, M + V((0.9, -5.4, 1.6)), M + D * 0.9, 35)
for f, off in ((1300, V((0.6, -2.6, 0.3))), (1349, V((0.4, -1.95, 0.15))), (1400, V((0.35, -1.9, 0.1))), (1461, V((0.3, -1.85, 0.05)))):
    p = hb(f); ck(8, f, p + off, p, 35)
# S9 micro: mother B (intact, before birth), 3/4 orbit 20 deg
for f, a in ((1462, -10), (1556, 10)):
    r = math.radians(a); ck(9, f, MB0 + V((math.sin(r) * 4.6, -math.cos(r) * 4.6, 0.7)), MB0 + V((0, -0.1, 0)), 35)
# S10 lab: MAIN laughs + the monitor flips to GRANDMA; arc, then push to the monitor in the last second
ck(10, 1557, (1.56, -0.74, 1.68), (0.44, 0.33, 1.44), 21); ck(10, 1590, (1.48, -0.74, 1.66), (0.42, 0.30, 1.45), 21)
ck(10, 1630, (1.10, -0.66, 1.60), (0.32, 0.18, 1.50), 28)
ck(10, 1662, (1.30, -0.92, 1.54), (0.46, 0.12, 1.34), 26)
ck(10, 1690, (1.24, -0.86, 1.50), (0.46, 0.14, 1.32), 28)
ck(10, FEND, (0.98, -0.62, 1.44), (0.38, 0.08, 1.40), 40)   # v203: slow push-in on his face as he looks up   # ending: MAIN looks from the microscope to the monitor, camera moving

# v203 inserts: S14 (f906-966) MAIN leaning toward the monitor feed; S15 (f1336-1400) MAIN at the eyepieces leaning back, eyes wide.
ck(14, 906, (1.42, -0.62, 1.66), (0.44, 0.34, 1.42), 24); ck(14, 966, (1.30, -0.52, 1.63), (0.44, 0.36, 1.40), 24)
ck(15, 1336, (1.30, -0.92, 1.50), (0.46, 0.06, 1.33), 30); ck(15, 1400, (1.20, -0.86, 1.49), (0.44, 0.06, 1.36), 30)
# the micro shots continue on their own camera paths across the cut-aways
K[16] = list(K[5]); K[17] = list(K[8])
def key_camera():
    CAM.rotation_mode = 'XYZ'; cd = CAM.data; cd.sensor_fit = 'AUTO'; cd.sensor_width = 36; cd.clip_start = 0.03; cd.clip_end = 200
    for s, (a, b) in SH.items():
        ks = sorted(K[s], key=lambda k: k[0])
        fs = [k[0] for k in ks]
        if fs[0] > a: ks.insert(0, (a,) + ks[0][1:]); fs.insert(0, a)
        if fs[-1] < b: ks.append((b,) + ks[-1][1:]); fs.append(b)
        fl = [pchip(fs, [k[1][i] for k in ks]) for i in range(3)]
        ft = [pchip(fs, [k[2][i] for k in ks]) for i in range(3)]
        fn = pchip(fs, [k[3] for k in ks])
        for f in range(a, b + 1):
            loc = V([g(f) for g in fl]); tgt = V([g(f) for g in ft])
            if s == 7 and 1190 <= f <= 1193:      # 4-frame shake on the tear
                loc = loc + V(((-1) ** f * 0.025, 0, (-1) ** (f + 1) * 0.02))
            CAM.location = loc; CAM.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
            cd.lens = fn(f); cd.dof.focus_distance = (tgt - loc).length
            cd.dof.keyframe_insert('focus_distance', frame=f)
            CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
    cuts = {b for (a, b) in SH.values()}
    for idb in (CAM, cd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    # euler continuity (no 360 flips between frames)
    for fc in iter_fcurves(CAM.animation_data.action):
        if fc.data_path == 'rotation_euler':
            prev = None
            for k in fc.keyframe_points:
                if prev is not None:
                    while k.co.y - prev > math.pi: k.co.y -= 2 * math.pi
                    while k.co.y - prev < -math.pi: k.co.y += 2 * math.pi
                prev = k.co.y
    # depth of field: on for micro shots (soft far colonies), focus on the subject
    cd.dof.use_dof = True; cd.dof.aperture_fstop = 8.0
key_camera()
sc.frame_set(1)
