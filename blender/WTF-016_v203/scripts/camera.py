# WTF-016 v203 camera (exec'd from film.py). Per-shot keys -> PCHIP per component, baked every frame; hard cuts between shots.
# Level horizon (image up = world Z, blending to +Y only when looking straight down). Faces at 50-60 mm (checklist).
cam_data = bpy.data.cameras.new('Cam'); CAM = bpy.data.objects.new('Cam', cam_data); sc.collection.objects.link(CAM); sc.camera = CAM
K = {s: [] for s in SH}
def ck(s, f, loc, tgt, lens=35.0): K[s].append((f, V(loc), V(tgt), lens))
def look_quat(loc, tgt):
    fwd = (tgt - loc).normalized()
    t = min(1.0, max(0.0, (abs(fwd.z) - 0.80) / 0.17)); t = t * t * (3 - 2 * t)
    up = (V((0, 0, 1)) * (1 - t) + V((0, 1, 0)) * t).normalized()
    right = fwd.cross(up).normalized(); upv = right.cross(fwd).normalized()
    return Matrix((right, upv, -fwd)).transposed().to_quaternion()
def face_cam(s, f, rig, dir_deg, dist, lens, dz=0.04, tdz=-0.04, side=0.0, bone='mixamorig:Head'):
    h = headp(rig, f, bone=bone); d = fwd_of(dir_deg)
    ck(s, f, h + d * dist + fwd_of(dir_deg - 90) * side + V((0, 0, dz)), h + V((0, 0, tdz)), lens)
def kid_head(f):
    sc.frame_set(f); bpy.context.view_layer.update(); pb = SRIG.pose.bones['Head']
    return SRIG.matrix_world @ pb.head.lerp(pb.tail, 0.5)
G = lambda o: o.matrix_world.translation.copy()

# S1 (0-3.2 s): from inside the rental, the family walks in through the door; camera dollies back with them (moving hook)
ck('1', 1, (-1.05, 0.30, 1.30), (-4.2, 0.98, 1.05), 30); ck('1', 70, (-0.95, 0.22, 1.34), (-3.2, 0.98, 1.10), 30)
ck('1', 140, (-0.62, 0.18, 1.40), (-2.3, 0.98, 1.20), 32); ck('1', 193, (-0.42, 0.20, 1.46), (-2.0, 1.0, 1.32), 34)
# S2: MAIN notices (MCU), then over his shoulder onto the print, pushing in
face_cam('2', 194, MRIG, 30, 1.55, 55); face_cam('2', 226, MRIG, 35, 1.45, 55)
for f, back, lat in ((248, 0.62, 0.20), (340, 0.52, 0.18), (431, 0.42, 0.16)):
    h = headp(MRIG, f); tgt = V((-0.15, 2.97, 1.40)); bk = (h - tgt).normalized(); rt = bk.cross(V((0, 0, 1))).normalized()
    ck('2', f, h + bk * back - rt * lat + V((0, 0, 0.06)), tgt, 35)
# S3a: into the print onto the young man (neon outline on his silhouette)
PM = print_point(headp(YRIG, 470, -0.15))
ck('3a', 432, PM + V((0.02, -0.75, 0.03)), PM, 40); ck('3a', 500, PM + V((0.0, -0.34, 0.0)), PM, 45)
# S3b: through the print into the live beach: his face, clearly MAIN (moustache, dark hair), waving at the drone
YH = lambda f: headp(YRIG, f)
dP = (PH_CAM_LOC - YH(540)).normalized()
ck('3b', 501, YH(501) + dP * 3.0 + V((0, 0, -0.2)), YH(501) + V((0, 0, -0.10)), 50); ck('3b', 592, YH(592) + dP * 1.45 + V((0, 0, -0.35)), YH(592) + V((0, 0, -0.04)), 55)
# S3c: MAIN today, same face: close-up 55 mm, slow push
face_cam('3c', 593, MRIG, 8, 1.40, 55, side=0.05); face_cam('3c', 658, MRIG, 6, 1.22, 55, side=0.03)
# S4: the two daughters lean in close to the photo (medium, from the photo's side)
def daughters_mid(f, dz=0.0): return (headp(WRIG, f) + headp(DRIG, f)) / 2 + V((0, 0, dz))
# camera along the wall on their side: both daughters in profile, the photo beside them on the wall (v203 audit point 5)
# from the room side, square to their gaze (they face the photo, up-left): both daughters in profile on the right, the photo on the left
for f, p in ((659, (0.52, 0.28, 1.50)), (720, (0.46, 0.36, 1.50)), (790, (0.40, 0.44, 1.48))):
    ck('4', f, p, (0.84, 2.30, 1.45), 22)
# S5a: print onto the brother (neon outline); S5b: live: the brother up close
PB = print_point(G(KYR) + V((0, 0, 0.55)))
ck('5a', 791, PB + V((-0.02, -0.55, 0.02)), PB, 45); ck('5a', 826, PB + V((0.0, -0.30, 0.0)), PB, 50)
KB = lambda: G(KYR) + V((0, 0, 0.62)); dK = (PH_CAM_LOC - KB()).normalized()
ck('5b', 827, KB() + dK * 2.2 + V((0, 0, -0.4)), KB(), 50); ck('5b', 868, KB() + dK * 1.6 + V((0, 0, -0.5)), KB(), 55)
# S6: the son today, in the room, looking up at the photo (low, from the photo's side)
for f, d in ((869, 0.66), (936, 0.56)):
    h = kid_head(f); ck('6', f, h + fwd_of(100) * d + V((0, 0, 0.12)), h + V((0, 0, -0.03)), 35)
# S7a: live: the girls in the swimsuits they remember (neon outline)
GM = lambda: (G(G1R) + G(G2R)) / 2 + V((0, 0, 0.75)); dG = (PH_CAM_LOC - GM()).normalized()
ck('7a', 937, GM() + dG * 3.2 + V((0, 0, -0.6)), GM(), 45); ck('7a', 1000, GM() + dG * 2.4 + V((0, 0, -0.7)), GM(), 50)
# S7b: the daughters laugh and look at each other
for f, p in ((1001, (0.38, 0.46, 1.50)), (1040, (0.45, 0.38, 1.50)), (1079, (0.52, 0.30, 1.52))):
    ck('7b', f, p, (0.86, 2.30, 1.46), 22)
# S8: MAIN, confused, raises the phone to his ear (from his right / phone side)
for f, dd, dist in ((1080, -70, 1.75), (1140, -62, 1.55), (1200, -56, 1.45)):
    h = headp(MRIG, f); ck('8', f, h + fwd_of(POS['MB'][1] + dd + 38) * dist + V((0, 0, -0.10)), h + V((0, 0, -0.16)), 50)
# S9: the owner answers in his study (OLDER), phone at his ear
for f, dist in ((1201, 1.75), (1262, 1.50)):
    h = headp(ORIG, f); ck('9', f, h + fwd_of(-80 - 25) * dist + V((0, 0, -0.06)), h + V((0, 0, -0.12)), 50)
# S10a: the photographer on the beach flies the drone (low angle, the drone rising); S10b: the drone over the beach
hP = lambda f: headp(PRIG, f)
for f, dd, d, z in ((1263, -30, 2.0, 1.10), (1300, -42, 1.8, 1.05), (1340, -54, 1.6, 1.00)):
    ck('10a', f, SEC_POS + fwd_of(-95 + dd) * d + V((0, 0, z)), hP(f) + V((0, 0, -0.28)), 35)
for f in (1341, 1375, 1410):
    sc.frame_set(f); dp_ = G(DRONE)
    ck('10b', f, dp_ + V((1.0, -3.4, 1.0)), dp_ + V((-0.3, 3.0, -1.4)), 32)      # behind the drone, towards the beach
# S11: the owner levels the print in the empty rental ("to decorate vacation homes")
for f, p, t in ((1411, (0.25, 1.35, 1.55), (-0.85, 2.70, 1.50)), (1470, (0.10, 1.25, 1.55), (-0.80, 2.72, 1.48)), (1513, (-0.10, 1.10, 1.50), (-0.95, 2.62, 1.42))):
    ck('11', f, p, t, 32)
# S12: over the photographer's shoulder: the RC screen shows the family; the shutter flashes on "captured"
sc.frame_set(1550); bpy.context.view_layer.update(); scr_c = SCR.matrix_world.translation.copy()
rcp = lambda f: (sc.frame_set(f), bpy.context.view_layer.update(), G(RC))[2]
ck('12', 1514, hP(1514) + V((0, 0, 0.26)) - fwP * 0.30 + rtP * 0.44, rcp(1514), 45); ck('12', 1630, hP(1630) + V((0, 0, 0.20)) - fwP * 0.22 + rtP * 0.38, rcp(1630), 50)
# S13: ten years earlier: the drone's view of the family in the water, moving in (young MAIN waving)
ck('13', 1631, PH_CAM_LOC + V((-2.5, -2.0, 2.5)), PH_TGT + V((-0.3, -1.0, 0.2)), 32); ck('13', 1786, PH_CAM_LOC + V((0.3, 5.5, -4.6)), PH_TGT + V((-0.1, -1.4, 0.4)), 45)
# S14: the family in front of their photo ("without knowing it"): moving arc
ck('14', 1787, (-0.35, -0.45, 1.50), (-0.20, 2.5, 1.32), 24); ck('14', 1876, (-0.30, 0.95, 1.55), (-0.80, 2.6, 1.55), 35)   # push in on MAIN beside the photo
# S15: the house exterior (the very house): crane up past the palms
ck('15', 1877, HOUSE + V((-4.0, -15.0, 1.3)), HOUSE + V((0, 0, 3.2)), 30); ck('15', 1960, HOUSE + V((1.5, -16.5, 5.0)), HOUSE + V((0, 0, 3.5)), 30)
# S16: the family looks from the photo to each other in shock; camera keeps moving to the end
face_cam('16a', 1961, MRIG, 4, 1.55, 55, side=0.10); face_cam('16a', 2040, MRIG, -4, 1.45, 50, side=0.25)
ck('16b', 2041, (1.05, 1.15, 1.45), daughters_mid(2041, -0.10), 30); ck('16b', 2130, (0.55, 0.45, 1.50), (0.0, 2.4, 1.40), 24)   # pull back from the daughters to the whole family + photo
ck('16b', FEND, (0.20, -0.60, 1.50), (0.20, 2.3, 1.38), 18)      # whole family (MAIN .. coral daughter) + photo

def key_camera():
    CAM.rotation_mode = 'QUATERNION'; cd = CAM.data; cd.sensor_fit = 'AUTO'; cd.sensor_width = 36; cd.clip_start = 0.02; cd.clip_end = 400
    prev = None
    for s, (a, b) in SH.items():
        ks = sorted(K[s], key=lambda k: k[0]); fs = [k[0] for k in ks]
        if fs[0] > a: ks.insert(0, (a,) + ks[0][1:]); fs.insert(0, a)
        if fs[-1] < b: ks.append((b,) + ks[-1][1:]); fs.append(b)
        fl = [pchip(fs, [k[1][i] for k in ks]) for i in range(3)]; ft = [pchip(fs, [k[2][i] for k in ks]) for i in range(3)]
        fn = pchip(fs, [k[3] for k in ks])
        for f in range(a, b + 1):
            loc = V([g(f) for g in fl]); tgt = V([g(f) for g in ft]); q = look_quat(loc, tgt)
            if prev is not None and prev.dot(q) < 0: q.negate()
            prev = q
            CAM.location = loc; CAM.rotation_quaternion = q; cd.lens = fn(f)
            CAM.keyframe_insert('location', frame=f); CAM.keyframe_insert('rotation_quaternion', frame=f); cd.keyframe_insert('lens', frame=f)
    cuts = {b for (a, b) in SH.values()}
    for idb in (CAM, cd):
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT' if int(round(k.co.x)) in cuts else 'LINEAR'
    cd.dof.use_dof = False
key_camera()
sc.frame_set(1)
