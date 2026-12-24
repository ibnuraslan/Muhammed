# WTF-016 camera (exec'd from film.py). Per-shot key poses -> PCHIP per component, baked every frame; hard cuts between shots
# (the last frame of a shot is CONSTANT so motion blur never smears across a cut). Level horizon: the image "up" follows world Z,
# blending to world +Y only when the camera looks straight down (top-down aerial = the photograph's own orientation, land at the top).
def wpos(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()
def headp(rig, f, dz=0.0):
    sc.frame_set(f); bpy.context.view_layer.update(); pb = rig.pose.bones['mixamorig:Head']
    return rig.matrix_world @ pb.head.lerp(pb.tail, 0.45) + V((0, 0, dz))
K = {s: [] for s in SH}
def ck(s, f, loc, tgt, lens=35.0): K[s].append((f, V(loc), V(tgt), lens))
def look_quat(loc, tgt):
    fwd = (tgt - loc).normalized()
    t = min(1.0, max(0.0, (abs(fwd.z) - 0.80) / 0.17)); t = t * t * (3 - 2 * t)
    up = (V((0, 0, 1)) * (1 - t) + V((0, 1, 0)) * t).normalized()
    right = fwd.cross(up).normalized(); upv = right.cross(fwd).normalized()
    M = Matrix((right, upv, -fwd)).transposed()
    return M.to_quaternion()
CC = CANVAS['c'] + V((0, -0.02, 0))
FC = ground_to_canvas(FAMC)                 # family centre on the print
# ---- S1: low on the doormat logo, rising up MAIN's body (door, porch, palms and the aqua sky behind him)
ck(1, 1, (-1.50, 0.78, 0.62), (-2.32, 0.95, 0.10), 28); ck(1, 40, (-1.48, 0.66, 0.98), (-2.55, 0.96, 0.80), 28)
ck(1, 80, (-1.38, 0.54, 1.46), (-2.62, 0.97, 1.45), 30); ck(1, 186, (-1.26, 0.42, 1.60), (-2.62, 0.97, 1.60), 33)
# ---- S2: MCU of MAIN (front-left), double take, whip-pan to the print, push in
ck(2, 187, (-1.58, 1.52, 1.62), (-2.62, 0.98, 1.60), 40); ck(2, 211, (-1.55, 1.55, 1.61), (-2.62, 0.98, 1.60), 40)
ck(2, 224, (-1.50, 1.50, 1.60), (-0.62, 2.98, 1.48), 33); ck(2, 238, (-1.44, 1.40, 1.57), (0.0, 2.98, 1.45), 30)
ck(2, 340, (-0.62, 1.55, 1.50), (-0.08, 2.98, 1.42), 30)
PMc = ground_to_canvas(YR.location)
ck(2, 431, (PMc.x + 0.05, 1.85, PMc.z + 0.05), PMc, 35)
# ---- S3: into the print on the man, ring 1; slide out to the side-by-side with MAIN's face; ring 2 on "him"
ck(3, 432, PMc + V((0.03, -0.62, 0.03)), PMc, 35); ck(3, 495, PMc + V((0.0, -0.30, 0.0)), PMc, 35)
ck(3, 515, PMc + V((-0.02, -0.34, 0.01)), PMc, 35)
for f in (570, 612, 658):
    hp = headp(MRIG, f); mid = hp.lerp(PMc, 0.36)
    back = {570: 1.95, 612: 1.82, 658: 1.72}[f]
    ck(3, f, mid + V((0.0, -back, -0.04)), mid + V((0, 0, -0.07)), 35)
# ---- S4: two-shot (the daughter right of the print), push past into the print to the brother, ring
PKc = ground_to_canvas(KID.location)
ck(4, 659, (0.02, 0.05, 1.42), (0.0, 2.7, 1.32), 20); ck(4, 735, (0.06, 0.25, 1.44), (0.0, 2.7, 1.32), 20)
ck(4, 790, PKc + V((0.02, -0.85, 0.04)), PKc, 35); ck(4, 830, PKc + V((0.0, -0.40, 0.0)), PKc, 35); ck(4, 868, PKc + V((0.0, -0.36, 0.0)), PKc, 35)
# ---- S5: macro track brother -> girls, ring on the striped swimsuit; rack-pull out to the daughter's matching rugby shirt
PG1 = ground_to_canvas(G1R.location)
ck(5, 869, PKc + V((0.0, -0.34, 0.0)), PKc, 35); ck(5, 912, PG1 + V((0.0, -0.32, 0.0)), PG1, 35); ck(5, 960, PG1 + V((0.01, -0.36, 0.0)), PG1, 35)
wf = headp(WRIG, 1020, -0.12); mid5 = PG1.lerp(wf, 0.78)
ck(5, 1020, mid5 + V((0.05, -1.55, 0.0)), mid5, 35)
wf2 = headp(WRIG, 1079, -0.15); mid6 = PG1.lerp(wf2, 0.88)
ck(5, 1079, mid6 + V((0.35, -1.55, 0.05)), mid6, 35)
# ---- S6: MAIN on the phone, camera on his right (hand) side; arcs, then whip-pushes into the print (family centre)
fw6 = fwd_of(ROT_B); rt6 = fwd_of(ROT_B - 90)
h6 = headp(MRIG, 1080)
ck(6, 1080, h6 + (fw6 * 0.60 + rt6 * 0.55) * 1.45 + V((0, 0, -0.30)), h6 + V((0, 0, -0.34)), 35)
h6b = headp(MRIG, 1150)
ck(6, 1150, h6b + (fw6 * 0.75 + rt6 * 0.45) * 1.35 + V((0, 0, -0.22)), h6b + V((0, 0, -0.32)), 35)
h6c = headp(MRIG, 1235)
ck(6, 1240, h6c + (fw6 * 0.80 + rt6 * 0.40) * 1.30 + V((0, 0, -0.12)), h6c + V((0, 0, -0.22)), 34)
HB7 = 7.0; D_END = S_CAN * HB7
ck(6, 1296, FC + V((0, -D_END, 0)), FC, 35)
# ---- S7: the beach (the print's own scene): straight down over the family, rising with the drone, banking to the beach houses
G7 = V((FAMC.x, FAMC.y, 0))
ck(7, 1297, G7 + V((0, 0, HB7)), G7 + V((0, 0.001, 0)), 35); ck(7, 1340, G7 + V((0.6, 0.2, 9.0)), G7 + V((1.0, 0.8, 0)), 35)
ck(7, 1385, G7 + V((0.4, -3.5, 10.5)), G7 + V((1.6, 3.0, 3.0)), 32)
ck(7, 1440, G7 + V((-2.5, -3.0, 10.5)), G7 + V((-6.0, 14.0, 1.0)), 30); ck(7, 1513, G7 + V((-4.0, -2.0, 10.0)), G7 + V((-16.0, 12.0, 0.5)), 30)
# ---- S8: the drone's POV, straight down on the family; brackets close in; settles into the photo's composition
HB8 = GH * 35 / 36
ck(8, 1514, G7 + V((-0.55, 0.1, 5.4)), G7 + V((-0.55, 0.101, 0)), 35); ck(8, 1586, G7 + V((-0.4, 0.3, 6.0)), G7 + V((-0.4, 0.301, 0)), 35)
ck(8, 1650, G7 + V((0.6, 1.0, 7.6)), G7 + V((0.6, 1.001, 0)), 35)
ck(8, 1734, V((PH_C.x, PH_C.y, HB8)), V((PH_C.x, PH_C.y + 0.001, 0)), 35); ck(8, 1786, V((PH_C.x, PH_C.y, HB8 + 0.12)), V((PH_C.x, PH_C.y + 0.001, 0)), 35)
# ---- S9: out of the print, back into the room: the same house; callback ring; MAIN turns to camera; slow dolly-out (never static)
D9 = CANVAS['h'] * 35 / 36
ck(9, 1787, CC + V((0, -D9, 0)), CC, 35); ck(9, 1850, (0.0, 1.05, 1.50), (0.0, 2.9, 1.44), 30)
ck(9, 1905, (0.10, 0.0, 1.48), (0.0, 2.8, 1.36), 21); ck(9, 1990, (0.05, -0.15, 1.50), (-0.05, 2.8, 1.36), 21)
ck(9, 2040, (-0.45, 1.20, 1.60), (-0.72, 2.5, 1.55), 30); ck(9, 2100, (-0.38, 1.05, 1.62), (-0.62, 2.55, 1.52), 28)
ck(9, FEND, (-0.10, 0.55, 1.72), (-0.35, 2.6, 1.48), 26)

def key_camera():
    CAM.rotation_mode = 'QUATERNION'; cd = CAM.data; cd.sensor_fit = 'AUTO'; cd.sensor_width = 36; cd.clip_start = 0.02; cd.clip_end = 400
    for s, (a, b) in SH.items():
        ks = sorted(K[s], key=lambda k: k[0])
        fs = [k[0] for k in ks]
        if fs[0] > a: ks.insert(0, (a,) + ks[0][1:]); fs.insert(0, a)
        if fs[-1] < b: ks.append((b,) + ks[-1][1:]); fs.append(b)
        fl = [pchip(fs, [k[1][i] for k in ks]) for i in range(3)]
        ft = [pchip(fs, [k[2][i] for k in ks]) for i in range(3)]
        fn = pchip(fs, [k[3] for k in ks])
        prev = None
        for f in range(a, b + 1):
            loc = V([g(f) for g in fl]); tgt = V([g(f) for g in ft])
            q = look_quat(loc, tgt)
            if prev is not None and prev.dot(q) < 0: q.negate()
            prev = q
            CAM.location = loc; CAM.rotation_quaternion = q
            cd.lens = fn(f); cd.dof.focus_distance = (tgt - loc).length
            cd.dof.keyframe_insert('focus_distance', frame=f)
            CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_quaternion', frame=f); cd.keyframe_insert('lens', frame=f)
    cuts = {b for (a, b) in SH.values()}
    for idb in (CAM, cd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points:
                k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    cd.dof.use_dof = False
key_camera()
sc.frame_set(1)
