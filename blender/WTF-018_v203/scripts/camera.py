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
ck(2, 200, dpos2(200) + V((1.2, -3.2, 0.4)), mid(dpos2(200), hpos(200), 0.6), 27)
ck(2, 214, dpos2(214) + V((2.8, -1.8, 0.4)), mid(dpos2(214), hpos(214), 0.6), 26)
# v203 chase: front-3/4 tracking of the pair (fish darting toward the lens, the dolphin on its tail), both always in frame
HC = hpos(365) - hpos(222); HC.z = 0; HC = HC.normalized(); SC = V((HC.y, -HC.x, 0))
mch = lambda f: mid(dpos2(f), hpos(f), 0.55)
for f_, sd_ in ((228, 1.9), (243, 1.9), (258, 1.8), (273, 1.6), (288, 1.0), (303, -0.2), (318, -1.2), (333, -1.7), (348, -1.9), (360, -1.9)):
    ck(2, f_, mch(f_) + SC * sd_ + HC * 2.6 + V((0, 0, 0.2)), mch(f_), 24)
# v203 panic: close on the darting fish, the herding dolphin beyond it (item 3)
ck(2, 395, hpos(395) + SD * -1.4 + HD * 1.2 + V((0, 0, 0.15)), mid(hpos(395), dpos2(395), 0.25), 32)
ck(2, 435, hpos(435) + SD * -1.1 + HD * 1.6 + V((0, 0, 0.3)), mid(hpos(435), dpos2(435), 0.25), 33)
ck(2, 475, hpos(475) + SD * -1.5 + HD * 0.8 + V((0, 0, 0.1)), mid(hpos(475), dpos2(475), 0.25), 33)
ck(2, 515, hpos(515) + SD * -1.2 + HD * 1.1 + V((0, 0, 0.2)), hpos(515), 34)
ck(2, 545, CL + SD * -1.7 + HD * 0.3 + V((0, 0, -0.1)), mid(hm0, CL, 0.6), 30)
ck(2, 610, CL + SD * -2.2 - HD * 0.4 + V((0, 0, -0.2)), CL, 28)
# v203 hover: dolphin close to the cloud and turning into it, framed over its shoulder (item 4)
def _hov(f, back, side, up):
    d = dpos2(f); u = (CL - d); u.z = 0; u = u.normalized(); s = V((u.y, -u.x, 0))
    return d - u * back + s * side + V((0, 0, up))
ck(2, 680, _hov(680, 3.5, -2.6, 0.6), mid(dpos2(680), CL, 0.45), 24)
ck(2, 740, _hov(740, 2.2, -3.4, 1.4), mid(dpos2(740), CL, 0.45), 25)     # rises round to the side
ck(2, 800, _hov(800, 0.8, -3.4, 0.2), mid(dpos2(800), CL, 0.45), 25)     # low, beside its head as it turns into the cloud
ck(2, 845, _hov(845, 1.6, -3.6, 0.5), mid(dpos2(845), CL, 0.5), 26)
ck(2, 887, mouth_cache[887] + SD * -3.3 + HD * 2.0 + V((0, 0, -0.4)), mid(mouth_cache[887], CL, 0.4), 30)
ck(2, 940, mouth_cache[940] + SD * -1.8 + HD * 1.6 + V((0, 0, -0.4)), mouth_cache[940], 28)
ck(2, 997, mouth_cache[997] + SD * -1.5 + HD * 1.3, mouth_cache[997] - HD * 0.5, 30)
# S3 boat (item 5): rise from the water to MAIN writing in his notebook, crane up over the page as the marks appear, then he shows the 11
ck(3, 998, (MX + 2.4, MY - 0.95, 0.32), mid(HEADC, NB_C, 0.5), 24)
ck(3, 1050, (MX + 1.75, MY - 1.0, FLOOR + 1.5), mid(HEADC, NB_C, 0.55), 28)
ck(3, 1100, (MX + 1.35, MY + 0.8, FLOOR + 2.05), mid(NB_C, HEADC, 0.38), 30)
ck(3, 1160, (MX + 1.2, MY + 0.6, FLOOR + 2.0), mid(NB_C, HEADC, 0.35), 33)
ck(3, 1196, (MX + 1.3, MY + 0.3, FLOOR + 1.85), mid(NB_C, HEADC, 0.4), 32)
ck(3, 1225, CAM_SHOW, mid(SHOW_C, HEADC, 0.4), 32)
ck(3, 1265, (MX + 1.6, MY - 0.75, FLOOR + 1.5), HEADC + V((0, 0, -0.2)), 30)
ck(3, 1303, (MX + 2.1, MY - 1.15, FLOOR + 1.25), mid(HEADC, WATER, 0.35), 26)
# S4 reef: dozens of small fish scattering, then the dolphin circles the full-bellied trevally (item 6), push to its belly on "meal"
C0S = R(-1.0, -2.6, 3.3)
ck(4, 1304, R(-1.2, -5.6, 3.1), C0S, 28)
ck(4, 1360, R(-0.2, -5.4, 3.0), mid(dpos4(1360), C0S, 0.6), 28)
ck(4, 1420, R(0.8, -5.2, 2.9), mid(dpos4(1420), C0S, 0.5), 28)
def hp4(f):
    sc.frame_set(f); bpy.context.view_layer.update(); return HERO.matrix_world.translation.copy()
ck(4, 1450, dpos4(1450) + V((2.4, -2.6, -0.2)), dpos4(1450), 27)
mp4 = lambda f: mid(hp4(f), dpos4(f), 0.5)
ck(4, 1490, mp4(1490) + V((0.6, -3.4, 0.4)), mp4(1490), 27)
ck(4, 1540, mp4(1540) + V((1.6, -3.1, 0.2)), mp4(1540), 27)
ck(4, 1590, mp4(1590) + V((1.9, -2.6, 0.3)), mp4(1590), 28)
ck(4, 1625, hp4(1625) + V((-0.5, -2.1, 0.25)), hp4(1625), 32)
ck(4, 1644, hp4(1644) + V((-0.6, -1.8, 0.15)), hp4(1644), 34)
# S5 ending (item 8): MAIN on the boat reacting, camera pushing in; no logo, no end card
ck(5, 1645, (MX + 2.0, MY - 1.3, FLOOR + 1.45), HEADC + V((0, 0, -0.3)), 30)
ck(5, 1700, (MX + 1.6, MY - 0.95, FLOOR + 1.55), HEADC + V((0, 0, -0.18)), 36)
ck(5, FEND, (MX + 1.3, MY - 0.7, FLOOR + 1.6), HEADC + V((0, 0, -0.08)), 44)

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
