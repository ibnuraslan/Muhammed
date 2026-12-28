# exec'd from film.py: the one camera. Keys per set-up (from the plan), monotone cubic inside, whips between set-ups,
# keyed every frame (level horizon, lib.camera_from_keys), DOF focus on the subject, motion blur.
camd = bpy.data.cameras.new('FilmCam'); cam = bpy.data.objects.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.clip_start = 0.02; camd.clip_end = 3000; camd.sensor_width = 36
_cache = {}
def ev(f):
    if f not in _cache:
        sc.frame_set(f); bpy.context.view_layer.update()
        mw = rig.matrix_world
        hb = rig.pose.bones['mixamorig:Head']
        head = mw @ hb.head; up = (mw.to_3x3() @ (hb.tail - hb.head)).normalized()
        eye = head + up * 0.085
        s = stance_at(f); yaw = math.radians(s[3]); fw = V3((math.cos(yaw), math.sin(yaw), 0))
        hr = mw @ rig.pose.bones['mixamorig:RightHand'].tail; hl = mw @ rig.pose.bones['mixamorig:LeftHand'].tail
        chest = mw @ rig.pose.bones['mixamorig:Spine2'].head
        _cache[f] = dict(eye=eye + fw * 0.06, fw=fw, lf=V3((-fw.y, fw.x, 0)), hr=hr, hl=hl, chest=chest, rr=RR.matrix_world.copy())
    return _cache[f]
def W(o, f):
    sc.frame_set(f); bpy.context.view_layer.update(); return o.matrix_world.translation.copy()
JSET = set(JUMPS)
def face_cam(f, dist, az, el, lens, tgt_off=V3((0, 0, 0)), shift=None):
    """camera looking at the eyes from azimuth az (deg, 0 = straight in front, + = his left), elevation el (deg)"""
    e = ev(f - 1 if f in JSET else f); a = math.radians(az); b = math.radians(el)
    d = (e['fw'] * math.cos(a) + e['lf'] * math.sin(a)) * math.cos(b) + V3((0, 0, math.sin(b)))
    t = e['eye'] + tgt_off
    return (f, t + d * dist, t, lens)
def obj_cam(f, tgt, offset, lens):
    tgt = V3(tgt); return (f, tgt + V3(offset), tgt, lens)
def rel(f, tgt, fwd, left, up, lens):
    e = ev(f - 1 if f in JSET else f); tgt = V3(tgt); return (f, tgt + e['fw'] * fwd + e['lf'] * left + V3((0, 0, up)), tgt, lens)
K = []
def k(*items):
    for it in items: K.append(it)
FOC = []   # (frame, focus point)
# ---- S01-S05 spring
TT = TORCH_TOP
k(rel(1, TT + V3((0, 0, 0.0)), 0.42, -0.36, 0.20, 50), rel(30, TT + V3((0, 0, 0.02)), 0.36, -0.32, 0.18, 54), rel(47, TT + V3((0, 0, 0.04)), 0.33, -0.34, 0.20, 54))
k(rel(66, ev(66)['hr'] + V3((0, 0, 0.02)), 0.15, -0.55, 0.30, 58), rel(80, ev(80)['hr'], 0.30, -0.52, 0.20, 55))
k(face_cam(88, 0.95, -18, 6, 50), face_cam(110, 0.85, -6, 4, 50), face_cam(127, 0.80, 8, 4, 52))
k(rel(135, ev(135)['hr'] + V3((0, 0, -0.05)), 0.50, 0.30, -0.02, 62), rel(160, ev(160)['hr'] + V3((0, 0, -0.05)), 0.45, 0.24, -0.04, 68), rel(181, ev(181)['hr'] + V3((0, 0, -0.04)), 0.45, 0.12, 0.02, 66))
k(rel(200, ev(200)['hr'] + V3((0, 0, -0.03)), 0.60, -0.16, 0.10, 55), rel(225, ev(225)['hr'] + V3((0, 0, -0.03)), 0.68, -0.10, 0.10, 50))
# ---- S06-S12 fishing
k(rel(235, ev(240)['chest'] + V3((0.35, 0, -0.1)), 0.6, -2.2, 0.25, 35), rel(262, ev(262)['chest'] + V3((0.7, 0, -0.2)), 0.8, -2.1, 0.2, 35))
k(obj_cam(277, LANDA + V3((0.15, -0.25, -0.25)), (-0.35, 0.75, 0.70), 40), obj_cam(305, LANDA + V3((-0.05, -0.05, -0.30)), (-0.30, 0.60, 0.60), 45))
k(face_cam(318, 1.6, -58, 0, 36, V3((0, -0.08, -0.34))), face_cam(348, 1.4, -50, 0, 40, V3((0, -0.08, -0.30))))
fe = W(E_LE, 370)
k(obj_cam(356, W(E_LE, 356) + V3((0, 0, -0.03)), (0.45, -0.55, 0.08), 60), obj_cam(383, fe + V3((0, 0, -0.03)), (0.62, -0.28, 0.10), 62), obj_cam(410, W(E_LE, 410) + V3((0, 0, -0.03)), (0.60, 0.15, 0.12), 62))
k(obj_cam(426, W(E_LE, 426), (0.6, -0.9, 0.35), 35), obj_cam(452, DROPB, (0.3, -1.1, 0.55), 35))
# v202 (director audit: dark underwater at 0:07.5): from behind his right shoulder, the strike in the water in front of him
k((460, ev(460)['eye'] + V3((0.25, -1.75, 0.05)), ev(460)['eye'] * 0.65 + DROPB * 0.35 + V3((0, 0, -0.10)), 28), (499, ev(499)['eye'] + V3((0.30, -1.65, 0.10)), ev(499)['eye'] * 0.65 + DROPB * 0.35 + V3((0, 0, -0.10)), 28))
k(rel(507, ev(510)['chest'] + V3((0.3, 0, -0.15)), 1.7, -1.4, 0.85, 30), rel(536, ev(530)['chest'] + V3((0.4, 0, -0.2)), 1.6, -1.2, 0.80, 30))
# ---- S13-S17 knife, strips, line, sun, smell
k(obj_cam(544, TU_DECK + V3((-0.15, -0.05, 0.05)), (0.45, -0.85, 1.25), 35), obj_cam(589, TU_DECK + V3((-0.18, -0.05, 0.05)), (0.40, -0.75, 1.10), 38))
k(rel(600, (TU_DECK + ev(600)['eye']) / 2 + V3((0, 0, 0.12)), 1.45, -1.35, 0.45, 28), rel(643, (TU_DECK + ev(643)['eye']) / 2, 0.9, -0.9, 0.25, 35))
LM = on_line(0.48)
k((652, V3((-1.55, -1.05, 1.05)), LM + V3((0.30, -0.25, -0.10)), 32), (690, V3((-1.60, -0.45, 1.00)), LM + V3((0.30, 0.10, -0.12)), 32), (705, V3((-1.55, -0.05, 1.00)), LM + V3((0.30, 0.30, -0.15)), 34))
# v202 (director audit: strips-only frames at 0:11.75): low angle with MAIN sitting under the drying strips
k((712, (LM + ev(712)['eye']) / 2 + V3((-1.45, -0.55, -0.35)), (LM + ev(712)['eye']) / 2 + V3((0, 0, -0.05)), 30), (751, (LM + ev(751)['eye']) / 2 + V3((-1.25, -0.40, -0.32)), (LM + ev(751)['eye']) / 2, 32))
k(face_cam(760, 0.9, 30, -12, 40, V3((0, 0, 0.18))), face_cam(811, 0.95, 40, -18, 38, V3((0, 0, 0.30))))
# ---- S18-S21 the bird
k((815, W(GF, 815) + V3((0.8, -1.9, -0.1)), W(GF, 815), 45), (826, W(GF, 826) + V3((0.9, -2.0, -0.1)), W(GF, 826), 48), (845, W(GF, 845) + V3((1.2, -1.9, -0.2)), W(GF, 845), 50), (866, POST_TOP + V3((1.4, -1.6, -0.15)), (POST_TOP + ev(866)['eye']) / 2, 40))
k(face_cam(874, 0.85, 10, 2, 50), face_cam(901, 0.72, 2, 2, 52))
k((909, POST_TOP + V3((0.85, 0.55, -0.30)), POST_TOP + V3((0.1, -0.2, -0.15)), 35), (933, POST_TOP + V3((0.95, 0.35, -0.40)), POST_TOP + V3((0.15, -0.25, -0.25)), 35))
k(face_cam(944, 1.1, 10, 0, 45, V3((0, 0, -0.18))), face_cam(977, 0.95, -4, 0, 50, V3((0, 0, -0.12))))
# ---- S22-S28 the shark
k(rel(986, (ev(986)['chest'] + DROPS) / 2, -0.35, -2.0, 0.55, 35), rel(1019, (ev(1018)['chest'] + DROPS) / 2, -0.25, -1.9, 0.50, 35))
k((1026, V3((4.9, -3.7, 1.25)), V3((1.0, -0.9, 0.75)), 30), (1065, V3((5.3, -3.4, 1.20)), V3((1.4, -1.1, 0.70)), 30))
k((1072, DROPS + V3((0.15, -0.6, 2.1)), DROPS + V3((0.35, -0.2, -0.6)), 35), (1106, DROPS + V3((0.10, -0.5, 1.8)), DROPS + V3((0.35, -0.2, -0.4)), 35))
k(rel(1114, ev(1114)['chest'] + V3((0.6, 0, -0.3)), -0.25, -2.1, 0.55, 28), rel(1176, ev(1175)['chest'] + V3((0.5, 0, -0.35)), -0.15, -2.0, 0.50, 28))
k((1182, V3((1.6, -1.9, 0.55)), SK_DECK + V3((0.1, 0, 0.05)), 24), (1215, V3((1.25, -1.45, 0.50)), SK_DECK + V3((0, 0, 0.05)), 24))
k((1222, V3((0.4, -1.9, 0.55)), (SK_DECK + ev(1222)['chest']) / 2, 30), (1247, V3((-0.2, -1.95, 0.60)), (SK_DECK + ev(1240)['chest']) / 2, 30))
k(face_cam(1255, 0.95, -20, -6, 45), face_cam(1292, 0.90, -8, -6, 45))
# ---- S29-S32 the tin
k(obj_cam(1300, TIN_TOP + V3((0, 0, -0.05)), (0.55, -0.80, 0.30), 50), obj_cam(1347, TIN_TOP + V3((0, 0, 0.05)), (0.60, -0.70, 0.30), 50))
k(rel(1356, ev(1356)['chest'] + V3((0, 0, 0.2)), 1.8, 1.3, -0.45, 24), rel(1399, ev(1399)['chest'] + V3((0, 0, 0.45)), 1.7, 1.2, -0.55, 24))
k((1405, V3((0.45, -2.75, 0.90)), (SK_HEAD + ev(1405)['chest']) / 2, 28), (1450, V3((0.65, -2.65, 0.90)), (SK_HEAD + ev(1440)['chest']) / 2, 28))
k(face_cam(1460, 0.95, 40, 2, 45), face_cam(1500, 0.80, 20, 2, 50))
# ---- S33-S38 flashback: whip up to the sky (2-12 frames) and down onto the ship rail
# v202 (director audit: blank teal frame at 0:25): hard cut into the flashback, no whip through the empty sky
k(face_cam(1504, 1.85, 16, 9, 38), face_cam(1512, 1.75, 13, 8, 39))   # (1503 is a stance jump: face_cam would read the raft pose)
CUTS = [1503]
k(face_cam(1520, 1.6, 10, 8, 40), face_cam(1561, 1.25, -14, 6, 42))
# v202 (director audit: dark hull close-up at 0:26): over MAIN's shoulder at the rail, the hit on the hull beyond him
k(face_cam(1570, 1.6, -28, -10, 32, V3((0, 0, -0.35))), face_cam(1595, 1.35, -20, -8, 34, V3((0, 0, -0.30))))
k((1606, V3((-3.5, -11.0, SHIP_DECK_Z + 1.5)), (HIT + ev(1600)['eye']) / 2, 24), (1646, V3((-5.5, -14.0, SHIP_DECK_Z + 1.8)), (HIT + ev(1600)['eye']) / 2, 22))
k((1656, V3((-1.5, -4.5, 4.5)), V3((0.0, 0.0, 0.4)), 24), (1706, V3((0.5, -1.4, 7.0)), V3((0.1, 0.2, 0.0)), 24))
k(face_cam(1716, 2.6, -30, 22, 35, V3((0, 0, -0.45))), face_cam(1753, 2.1, -20, 18, 35, V3((0, 0, -0.45))))
IC = local_pt(1760, 0.62, 0.04, 0.30)
k(rel(1762, IC, 1.05, -0.10, 0.42, 35), rel(1796, IC, 0.80, 0.02, 0.36, 38))
k(face_cam(1806, 0.80, -10, 2, 50), face_cam(1826, 0.72, 0, 2, 52))
# ---- S39-S41 the catch chain along the line, ends on his face
ln = [on_line(u) + V3((0, 0, -0.08)) for u in (0.20, 0.40, 0.60, 0.80)]
# v202: he sits (no kneeling), so the chain shot is aimed lower: his face in the lower third, the glowing catches above him
k((1836, V3((1.35, 0.55, 0.80)), V3((-0.45, 0.30, 1.10)), 24), (1893, V3((1.30, 0.22, 0.80)), V3((-0.45, 0.10, 1.10)), 24), (1951, V3((1.30, -0.20, 0.80)), V3((-0.45, -0.10, 1.10)), 24), (1985, V3((1.35, -0.50, 0.80)), V3((-0.45, -0.30, 1.10)), 24))
k(face_cam(2000, 0.85, 20, 2, 50), face_cam(2019, 0.80, 10, 2, 50))
# ---- S42-S43 time-lapse orbit; counter
for i, f in enumerate(range(2026, 2079, 13)):
    a = math.radians(30 + 80 * i)
    k((f, V3((3.2 * math.cos(a), 3.2 * math.sin(a), 6.0)), V3((0, 0, 0.3)), 24))
# v202: S43 on his face (no counter), S44 the boat comes in past his shoulder + his reaction, S45 the throw (fisherman, ring, MAIN
# in one 3/4 wide), S46 the ring lands in front of him and he grabs it, S47 drawn in, laughing
k(face_cam(2088, 1.15, -28, 4, 40), face_cam(2126, 0.95, -14, 2, 45))
k((2134, ev(2134)['eye'] + V3((-1.15, 0.45, 0.30)), ev(2134)['eye'] + V3((3.2, 0.10, -0.30)), 28), (2160, ev(2160)['eye'] + V3((-1.00, 0.40, 0.26)), ev(2160)['eye'] + V3((3.2, 0.15, -0.25)), 30))
k(face_cam(2166, 1.05, 18, 0, 45), face_cam(2189, 0.90, 8, 0, 48))
k((2196, V3((-1.60, -3.30, 1.55)), V3(((EDGE_X + STERN_X) / 2 + 0.6, -0.20, 1.10)), 24), (2250, V3((-1.40, -3.05, 1.45)), V3(((EDGE_X + STERN_X) / 2 + 0.4, -0.25, 1.00)), 24))
k((2256, V3((EDGE_X + 1.55, -1.75, 0.85)), V3((EDGE_X + 0.32, -0.32, 0.40)), 32), (2296, V3((EDGE_X + 1.40, -1.60, 0.92)), V3((EDGE_X + 0.25, -0.25, 0.55)), 32))
k(face_cam(2302, 1.4, 50, 6, 35, V3((0.15, 0, -0.10))), face_cam(2330, 2.1, 62, 12, 30, V3((0.25, 0, -0.05))))
camera_from_keys(cam, K, 1, FEND, cuts=CUTS)
# DOF: focus distance = distance to the key target, interpolated
camd.dof.use_dof = True
tk = sorted([(kk[0], kk[2], kk[3]) for kk in K], key=lambda x: x[0])
fr = [x[0] for x in tk]
for f in range(1, FEND + 1, 2):
    i = max(j for j in range(len(fr)) if fr[j] <= f) if f >= fr[0] else 0
    j = min(i + 1, len(fr) - 1); t = 0 if fr[j] == fr[i] else (f - fr[i]) / (fr[j] - fr[i])
    tg = tk[i][1] * (1 - t) + tk[j][1] * t; lens = tk[i][2] * (1 - t) + tk[j][2] * t
    sc.frame_set(f)
    d = (cam.matrix_world.translation - tg).length
    camd.dof.focus_distance = max(0.08, d); camd.dof.keyframe_insert('focus_distance', frame=f)
    camd.dof.aperture_fstop = 11.0 if lens >= 55 else (7.0 if lens >= 42 else 5.6); camd.dof.keyframe_insert('aperture_fstop', frame=f)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
print('CAMERA_DONE', len(K))
