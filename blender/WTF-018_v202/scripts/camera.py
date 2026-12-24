# WTF-018 camera (exec'd from build.py). Per-set key poses -> PCHIP per component, baked every frame; Track-To style with world up
# (level horizon, no roll). Hard cuts only at the set changes, each hidden under a bubble wipe.
K = {s: [] for s in SH}
def ck(s, f, loc, tgt, lens=30.0): K[s].append((f, V(loc), V(tgt), lens))
mid = lambda a, b, t=0.5: V(a).lerp(V(b), t)
HEADC = V((MX + 0.08, MY, FLOOR + 1.55))
# S1 boat hook: front-right over the water, MAIN pointing; dolly in and tilt down to the water as the wipe starts
ck(1, 1, (MX + 1.75, MY - 1.3, FLOOR + 1.65), HEADC + V((0.05, 0.32, -0.38)), 25)
ck(1, 40, (MX + 1.55, MY - 1.0, FLOOR + 1.6), HEADC + V((0.05, 0.3, -0.32)), 26)
ck(1, 70, (MX + 1.5, MY - 0.9, FLOOR + 1.55), HEADC + V((0.05, 0.28, -0.3)), 26)
ck(1, 84, (MX + 1.8, MY - 0.95, FLOOR + 1.3), mid(HEADC, WATER, 0.45), 27)
# S2 reef: dolphin into the school -> single one out -> side-track chase -> front -> stress orbit -> burst pull-back -> brake arc -> gulp
CL = hm0 + hd0 * 1.0
ck(2, 85, dpos2(85) + V((-3.2, -3.0, 0.2)), mid(dpos2(85), school_center(85), 0.3), 26)
ck(2, 120, dpos2(120) + V((-3.0, -2.8, 0.1)), mid(dpos2(120), school_center(120), 0.4), 26)
ck(2, 150, dpos2(150) + V((-2.8, -2.6, 0.0)), mid(dpos2(150), school_center(150), 0.5), 26)
ck(2, 175, R(-1.2, -3.6, 2.7), mid(dpos2(175), hpos(175), 0.6), 28)
ck(2, 205, dpos2(205) + V((-0.6, -2.2, 0.1)), hpos(205), 30)
ck(2, 240, mid(dpos2(240), hpos(240)) + V((4.4, -1.4, -0.4)), mid(dpos2(240), hpos(240), 0.55), 26)
ck(2, 275, mid(dpos2(275), hpos(275)) + V((4.6, -0.8, -0.3)), mid(dpos2(275), hpos(275), 0.55), 26)
ck(2, 305, mid(dpos2(305), hpos(305)) + V((4.2, 0.6, -0.4)), mid(dpos2(305), hpos(305), 0.55), 26)
ck(2, 335, hpos(335) + V((2.2, 3.4, 0.0)), mid(dpos2(335), hpos(335), 0.5), 26)
ck(2, 370, hpos(370) + V((1.2, 1.6, -0.15)), hpos(370), 30)
ck(2, 420, hpos(420) + V((0.85, 0.8, -0.1)), hpos(420), 34)
ck(2, 470, hpos(470) + V((1.0, 0.3, -0.1)), hpos(470), 34)
ck(2, 515, hpos(515) + V((0.9, 0.75, -0.05)), hpos(515), 34)
ck(2, 545, CL + V((1.5, 0.4, -0.2)), mid(hm0, CL, 0.6), 30)
ck(2, 610, CL + V((2.0, -0.3, -0.3)), CL, 28)
# v202 (director review): the hover is framed over the dolphin's shoulder - whole dolphin in the foreground, the cloud beyond, camera drifting
def _hov(f, back, side, up):
    d = dpos2(f); u = (CL - d); u.z = 0; u = u.normalized(); s = V((u.y, -u.x, 0))
    return d - u * back + s * side + V((0, 0, up))
ck(2, 680, _hov(680, 3.6, 2.6, 0.5), mid(dpos2(680), CL, 0.55), 25)
ck(2, 760, _hov(760, 3.4, 1.9, 0.8), mid(dpos2(760), CL, 0.6), 25)
ck(2, 830, _hov(830, 3.6, 2.3, 0.9), mid(dpos2(830), CL, 0.6), 26)
ck(2, 858, _hov(858, 1.2, 3.4, 0.6), mid(dpos2(858), CL, 0.5), 26)   # swing round the side, clear of body and cloud
ck(2, 887, mouth_cache[887] + V((3.3, 2.0, -0.4)), mid(mouth_cache[887], CL, 0.4), 30)
ck(2, 940, mouth_cache[940] + V((1.8, 1.6, -0.4)), mouth_cache[940], 28)
ck(2, 997, mouth_cache[997] + V((1.5, 1.3, -0.2)), mouth_cache[997] + V((0, -0.5, 0.05)), 30)
# S3 boat: rise from the water, MAIN + the tablet, closer on the tally, fist pump, then tilt down to the water (wipe)
ck(3, 998, (MX + 2.4, MY - 0.95, 0.32), mid(HEADC, TAB_C, 0.4) + V((0, 0, -0.15)), 24)
ck(3, 1060, (MX + 2.0, MY - 1.25, FLOOR + 1.45), mid(HEADC, TAB_C, 0.45), 27)
ck(3, 1140, (MX + 1.6, MY - 0.9, FLOOR + 1.45), mid(HEADC, TAB_C, 0.55), 29)
ck(3, 1200, (MX + 1.65, MY - 0.75, FLOOR + 1.5), mid(HEADC, TAB_C, 0.4), 27)
ck(3, 1250, (MX + 1.75, MY - 1.05, FLOOR + 1.45), mid(HEADC, TAB_C, 0.3), 27)
ck(3, 1303, (MX + 2.1, MY - 1.15, FLOOR + 1.25), mid(HEADC, WATER, 0.35), 26)
# S4 reef: dozens of small fish scattering from the lunges, then the full-bellied trevally, pull back to the new school + the boat above
C0S = R(-1.0, -2.6, 3.3)
ck(4, 1304, R(-1.2, -5.6, 3.1), C0S, 28)
ck(4, 1360, R(-0.2, -5.4, 3.0), mid(dpos4(1360), C0S, 0.6), 28)
ck(4, 1420, R(0.8, -5.2, 2.9), mid(dpos4(1420), C0S, 0.5), 28)
HP4 = lambda f: HERO.matrix_world.translation if False else None
def hp4(f):
    sc.frame_set(f); bpy.context.view_layer.update(); return HERO.matrix_world.translation.copy()
ck(4, 1460, dpos4(1460) + V((0.5, -4.2, -0.3)), dpos4(1460), 28)
# v202 (director review): no static tracking - orbit + rise + push-in around the dolphin shadowing the full-bellied trevally
ck(4, 1500, hp4(1500) + V((0.5, -1.7, 0.05)), mid(hp4(1500), dpos4(1500), 0.3), 29)
ck(4, 1545, hp4(1545) + V((1.7, -2.1, 0.55)), mid(hp4(1545), dpos4(1545), 0.4), 27)
ck(4, 1590, hp4(1590) + V((0.9, -2.6, 1.0)), mid(hp4(1590), dpos4(1590), 0.45), 26)
ck(4, 1635, hp4(1635) + V((-0.8, -2.0, 0.3)), mid(hp4(1635), dpos4(1635), 0.35), 28)
ck(4, 1690, hp4(1690) + V((-0.3, -1.25, -0.1)), hp4(1690), 32)
ck(4, 1735, hp4(1735) + V((0.8, -2.2, 0.1)), mid(hp4(1735), school_center(1735), 0.35), 28)
ck(4, FEND, hp4(FEND) + V((1.6, -3.8, -0.4)), mid(dpos4(FEND), school_center(FEND), 0.5), 25)

def key_camera():
    CAM.rotation_mode = 'XYZ'; cd = CAM.data; cd.sensor_fit = 'AUTO'; cd.sensor_width = 36; cd.clip_start = 0.03; cd.clip_end = 400
    cd.dof.use_dof = False
    for s, (a, b) in SH.items():
        ks = sorted(K[s], key=lambda k: k[0]); fs = [k[0] for k in ks]
        if fs[0] > a: ks.insert(0, (a,) + ks[0][1:]); fs.insert(0, a)
        if fs[-1] < b: ks.append((b,) + ks[-1][1:]); fs.append(b)
        fl = [pchip(fs, [k[1][i] for k in ks]) for i in range(3)]
        ft = [pchip(fs, [k[2][i] for k in ks]) for i in range(3)]
        fn = pchip(fs, [k[3] for k in ks])
        for f in range(a, b + 1):
            loc = V([g(f) for g in fl]); tgt = V([g(f) for g in ft])
            if s == 2 and 524 <= f <= 529: loc = loc + V(((-1) ** f * 0.02, 0, (-1) ** (f + 1) * 0.015))   # burst shake
            CAM.location = loc; CAM.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
            cd.lens = fn(f)
            CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_euler', frame=f); cd.keyframe_insert('lens', frame=f)
    for idb in (CAM, cd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'LINEAR'
