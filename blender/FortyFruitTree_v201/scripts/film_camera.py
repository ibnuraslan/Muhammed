# exec'd from film_devices.py: S14/S17 tape band + light sweep, the one camera (keys per shot, PCHIP inside a shot,
# whips / leaf lens-wipes / push-throughs between shots), DOF and motion blur, then save.
V3 = Vector
def face_pos(f):
    x, y, yaw = stance_at(f); fw = Matrix.Rotation(math.radians(yaw), 3, 'Z') @ V3((1, 0, 0))
    return V3((x, y, 1.655)) + fw * 0.09

# ---------------- S17: a new tape band on branch B under his thumb; S16: cupping the peach (IK)
BB = bpy.data.objects['BranchB']; BBP = [BB.matrix_world @ p.co for p in BB.data.splines[0].bezier_points]
BBR = [p.radius for p in BB.data.splines[0].bezier_points]
GB = BBP[2]; DB = (BBP[3] - BBP[1]).normalized(); NB = (V3((0, -1, 0.3)) - V3((0, -1, 0.3)).dot(DB) * DB).normalized()
TAPE4, TAPE4P = tape_spiral('Tape4', GB, DB, NB, BBR[2], 0.045, 5)
TAPE4.data.bevel_factor_end = 0.0; TAPE4.data.keyframe_insert('bevel_factor_end', frame=1); TAPE4.data.keyframe_insert('bevel_factor_end', frame=2026)
TAPE4.data.bevel_factor_end = 1.0; TAPE4.data.keyframe_insert('bevel_factor_end', frame=2090)
key_hide(TAPE4, 1, True); key_hide(TAPE4, 2025, False)
TM4 = frame_from((DB * 0.3 + V3((0, 1, 0)) * 0.6 + V3((0, 0, -0.6))).normalized(), V3((0.9, -0.2, 0.2)))
tb0 = TAPE4P[0] + NB * 0.0005
grip(rig, 2014, 'R', 'thumbpress')
key_ik(IKT, 'R', 2013, hand_target(tb0 + NB * 0.01, TM4, C_THUMB), eul(TM4), pole('R', 2013), 1.0)
for f in (2026, 2060, 2088): key_ik(IKT, 'R', f, hand_target(tb0, TM4, C_THUMB), eul(TM4), pole('R', f), 1.0)
key_ik(IKT, 'R', 2098, hand_target(tb0 + NB * 0.04, TM4, C_THUMB), eul(TM4), pole('R', 2098), 1.0)
key_ik(IKT, 'R', 2125, hand_target(tb0 + NB * 0.2 + V3((0, -0.1, -0.35)), TM4, C_THUMB), eul(TM4), pole('R', 2125), 0.0)
grip(rig, 2128, 'R', 'relaxed')
# S16 cup: palm up under the first peach of shoot 1
PCH = SH1['fruits'][0].location.copy()
xE, yE, yawE = stance_at(1950)
fwE = (PCH - V3((xE, yE, PCH.z))).normalized()
CM = frame_from(fwE, fwE.cross(V3((0, 0, -1))))       # Y toward the fruit, Z down -> palm (-Z) up
cup_c = PCH + V3((0, 0, -0.012))
key_ik(IKT, 'R', 1944, hand_target(cup_c + V3((0, -0.05, -0.16)), CM, C_CUP), eul(CM), pole('R', 1944), 0.0)
key_ik(IKT, 'R', 1958, hand_target(cup_c + V3((0, 0, -0.03)), CM, C_CUP), eul(CM), pole('R', 1958), 1.0)
for f in (1972, 1995, 2010): key_ik(IKT, 'R', f, hand_target(cup_c + V3((0, 0, 0.002 if f > 1975 else 0)), CM, C_CUP), eul(CM), pole('R', f), 1.0)
# S18 right palm flat on the trunk next to the old scar
xG2, yG2, yawG2 = stance_at(2290)
PALM_P = SCAR_P + V3((0, 0, 0.09)) + SCAR_N * 0.006
FM = frame_from(V3((0, 0, 1)), SCAR_N.cross(V3((0, 0, 1))))     # fingers up the trunk, palm (-Z) onto the bark
if (FM @ V3((0, 0, -1))).dot(-SCAR_N) < 0: FM = frame_from(V3((0, 0, 1)), -SCAR_N.cross(V3((0, 0, 1))))
grip(rig, 2270, 'R', 'relaxed'); grip(rig, 2292, 'R', 'flat')
key_ik(IKT, 'R', 2270, hand_target(PALM_P + SCAR_N * 0.2 + V3((0, 0, -0.3)), FM, C_PALM), eul(FM), pole('R', 2270), 0.0)
key_ik(IKT, 'R', 2292, hand_target(PALM_P, FM, C_PALM), eul(FM), pole('R', 2292), 1.0)
key_ik(IKT, 'R', 2345, hand_target(PALM_P, FM, C_PALM), eul(FM), pole('R', 2345), 1.0)

# ---------------- light: noon key; S17 sun sweeps to golden; S18 golden (graded back to mid-key)
sun = bpy.data.objects['Sun']; wn = sc.world.node_tree.nodes
def key_light(f, elev, azim, energy, col, gold, skyg, hdr):
    sun.rotation_euler = Euler((math.radians(90 - elev), 0, math.radians(azim)), 'XYZ'); sun.keyframe_insert('rotation_euler', frame=f)
    sun.data.energy = energy; sun.data.keyframe_insert('energy', frame=f)
    sun.data.color = col; sun.data.keyframe_insert('color', frame=f)
    wn['GoldenMix'].inputs['Factor'].default_value = gold; wn['GoldenMix'].inputs['Factor'].keyframe_insert('default_value', frame=f)
    wn['SkyGold'].inputs['Factor'].default_value = skyg; wn['SkyGold'].inputs['Factor'].keyframe_insert('default_value', frame=f)
    wn['BGLight'].inputs['Strength'].default_value = hdr; wn['BGLight'].inputs['Strength'].keyframe_insert('default_value', frame=f)
key_light(1, 50, 40, 5.0, (1.0, 0.95, 0.88), 0.0, 0.0, 0.75)
key_light(2049, 50, 40, 5.0, (1.0, 0.95, 0.88), 0.0, 0.0, 0.75)
key_light(2140, 18, 28, 5.5, (1.0, 0.74, 0.48), 1.0, 0.45, 0.6)
key_light(2345, 16, 26, 5.5, (1.0, 0.72, 0.46), 1.0, 0.45, 0.6)
# falling leaves through the foreground during the time passage (S17)
for k in range(9):
    L_ = rnd.choice(LEAFS); lf = L_.copy(); lf.data = L_.data; C_FX.objects.link(lf); lf.name = 'FallLeaf'
    fx, fy = face_pos(2060).x + rnd.uniform(0.2, 0.9), face_pos(2060).y - rnd.uniform(0.3, 0.8)
    f0 = 2040 + k * 9
    lf.scale = (0.2, 0.2, 0.2)
    for f, z, rot in ((f0, 2.6, 0), (f0 + 60, 0.5, 4)):
        lf.location = (fx + 0.1 * rot / 4, fy, z); lf.rotation_euler = (rot, rot * 0.6, rot * 0.3)
        lf.keyframe_insert('location', frame=f); lf.keyframe_insert('rotation_euler', frame=f)
    key_hide(lf, 1, True); key_hide(lf, f0, False); key_hide(lf, f0 + 61, True)

# ---------------- camera
camd = bpy.data.cameras.new('FilmCam'); cam = bpy.data.objects.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.005; camd.clip_end = 400
camd.dof.use_dof = True
FACE = face_pos
FRUIT_S15 = sorted([o for o in CANOPY_FRUIT if o.location.y < -0.55 and 1.85 < o.location.z < 2.6], key=lambda o: o.location.y)[:40]
seen = set(); TRACK = []
for o in sorted(FRUIT_S15, key=lambda o: o.location.x):
    nm = o.name.split('.')[0]
    if nm not in seen and (not TRACK or abs(o.location.x - TRACK[-1].x) > 0.18):
        seen.add(nm); TRACK.append(o.location.copy())
TRACK = TRACK[:4] if len(TRACK) >= 3 else [V3((-0.6, -0.9, 2.0)), V3((0.0, -0.9, 2.1)), V3((0.6, -0.9, 2.0))]
print('S15 track fruit', [tuple(round(c, 2) for c in t) for t in TRACK])
fork = FORK_C
SC1 = SH1['fruits'][1].location; SC2 = SH2['fruits'][2].location; SC3 = SH3['fruits'][1].location; PL = PLUMS[2].location
# keys: (frame, cam_loc, target, lens, fstop, focus_override_distance or None)
K = {
 1: [(1, S1 + D1 * 0.22 + N1 * 0.08 + V3((0, 0, -0.045)), S1 - D1 * 0.004 - V3((0, 0, 0.004)), 85, 9.0),
     (40, S1 + D1 * 0.20 + N1 * 0.11 + V3((0, 0, -0.035)), S1 - D1 * 0.006, 90, 9.0),
     (70, S1 + D1 * 0.19 + N1 * 0.12 + V3((0, 0, -0.035)), S1 - D1 * 0.008, 95, 9.0),
     (95, S1 + D1 * 0.25 + N1 * 0.12 + V3((0, 0, -0.02)), S1 - D1 * 0.02, 80, 9.0)],
 2: [(96, S1 + D1 * 0.25 + N1 * 0.12 + V3((0, 0, -0.02)), S1 - D1 * 0.02, 75, 9.0), (112, S1 + D1 * 0.42 + N1 * 0.1 + V3((0, 0, 0.22)), PL, 55, 5.6),
     (125, (1.05, -1.98, 1.55), PL, 55, 4.0), (150, (1.0, -1.98, 1.62), PL + V3((-0.1, 0.1, 0.1)), 55, 4.0), (184, (0.86, -1.9, 1.68), FACE(160), 60, 2.8)],
 3: [(185, S1 + D1 * 0.30 + N1 * 0.24 + V3((0, 0, -0.075)), S1 + D1 * 0.004 + V3((0, 0, 0.002)), 70, 11.0),
     (230, S1 + D1 * 0.27 + N1 * 0.25 + V3((0, 0, -0.075)), S1 + V3((0, 0, 0.002)), 78, 11.0),
     (255, S1 + D1 * 0.27 + N1 * 0.25 + V3((0, 0, -0.07)), S1 + V3((0, 0, 0.002)), 78, 11.0),
     (256, (0.62, -1.48, 1.58), V3((2.75, -2.95, 2.0)), 50, 5.6), (290, (0.68, -1.55, 1.6), V3((2.75, -2.95, 2.0)), 75, 5.6),
     (336, (0.72, -1.6, 1.6), V3((2.72, -2.92, 2.0)), 95, 5.6)],
 4: [(337, (0.88, -0.84, 1.62), FACE(340), 45, 2.8), (390, (0.82, -0.70, 1.63), FACE(390), 48, 2.8),
     (420, (0.62, -0.78, 1.65), FACE(420), 60, 2.8), (461, (0.60, -0.80, 1.71), FACE(460), 60, 2.8)],
 5: [(462, G1 + D1 * 0.30 + N1 * 0.12 + V3((0, 0, -0.06)), G1, 70, 9.0), (510, G1 + D1 * 0.22 + N1 * 0.16, G1, 85, 9.0),
     (540, G1 + D1 * 0.12 + N1 * 0.15 + V3((0, 0, 0.03)), S1, 95, 8.0), (572, S1 + N1 * 0.045 + D1 * 0.01, S1, 80, 8.0)],
 6: [(573, G1 + D1 * 0.035 + N1 * 0.006, G1, 50, 5.6), (610, G1 + D1 * 0.12 + N1 * 0.04 + T1 * 0.03, G1, 60, 5.6),
     (660, G1 + D1 * 0.12 - N1 * 0.01 + T1 * 0.07, G1 + N1 * R1 * 0.5, 60, 5.6), (700, G1 + D1 * 0.07 + N1 * 0.03, G1 + N1 * R1 * 0.9, 70, 6.3),
     (719, G1 + D1 * 0.02 + N1 * 0.03, G1 + N1 * R1, 70, 6.3)],
 7: [(720, S1 + N1 * 0.18 + D1 * 0.06, S1 + N1 * 0.01, 60, 11.0), (760, (0.74, -1.22, 1.52), S1 + V3((0.2, -0.5, 0.85)) * 0.15, 50, 3.2),
     (800, (0.74, -1.28, 1.72), S1 + V3((0.2, -0.5, 0.85)) * 0.3, 50, 3.2), (850, (0.62, -1.5, 1.8), S1 + V3((0.2, -0.5, 0.85)) * 0.32, 45, 3.2),
     (886, (0.58, -1.55, 1.82), S1 + V3((0.2, -0.5, 0.85)) * 0.33, 45, 3.2)],
 8: [(887, (0.56, -1.24, 1.67), FACE(890), 70, 2.8), (938, (0.46, -1.18, 1.665), FACE(930), 80, 2.8),
     (941, (1.0, -1.95, 1.6), G2 + N2 * R2, 55, 5.6), (964, (0.98, -1.92, 1.6), G2 + N2 * R2, 62, 5.6),
     (966, (1.12, -2.15, 1.65), G3 + N3 * R3, 55, 5.6), (985, (1.1, -2.1, 1.64), G3 + N3 * R3, 62, 5.6),
     (1006, (1.05, -2.05, 1.62), G3 + N3 * R3, 70, 5.6)],
 9: [(1007, G2 + D2 * 0.30 + N2 * (R2 + 0.24) + V3((0, 0, -0.075)), G2 + N2 * R2, 72, 11.0), (1045, G2 + D2 * 0.27 + N2 * (R2 + 0.25) + V3((0, 0, -0.07)), G2 + N2 * R2, 78, 11.0),
     (1070, (0.80, -1.62, 1.62), G2 + V3((-0.1, -0.6, 0.8)) * 0.18, 50, 8.0), (1095, (0.66, -1.62, 1.68), SC2, 70, 8.0),
     (1146, (0.62, -1.75, 1.70), SC2, 75, 8.0)],
 10: [(1147, SC3 + V3((0.1, -0.4, 0.05)), SC3, 60, 11.0), (1185, SC3 + V3((0.05, -0.32, 0.03)), SC3, 70, 11.0),
      (1188, SC1 + V3((0.08, -0.36, -0.14)), SC1, 55, 11.0), (1224, SC1 + V3((-0.05, -0.38, -0.12)), SC1, 55, 11.0),
      (1227, PL + V3((0.2, -0.5, 0.06)), PL, 55, 11.0), (1258, PL + V3((0.16, -0.42, 0.05)), PL, 60, 11.0)],
 11: [(1259, (0.95, -1.5, 2.0), V3((0.1, -0.6, 2.1)), 35, 4.0), (1300, (1.4, -2.7, 1.95), V3((0.0, -0.55, 2.15)), 32, 4.0),
      (1330, (1.1, -2.9, 1.8), V3((-0.1, -0.5, 1.9)), 30, 4.0), (1357, (0.95, -2.6, 1.6), PBP[6], 35, 4.0)],
 12: [(1358, PBP[6] + V3((0.38, -0.3, 0.25)), PBP[5], 35, 4.0), (1400, PBP[3] + V3((0.35, -0.3, 0.22)), G1, 35, 4.0),
      (1450, PBP[1] + V3((0.1, -0.45, 0.15)), V3((0.05, -0.15, 0.9)), 30, 4.0), (1490, (0.1, -0.85, 0.55), V3((0.0, -0.22, 0.35)), 28, 4.0),
      (1525, (0.05, -0.5, 0.08), V3((0.02, -0.32, 0.0)), 28, 5.6)],
 13: [(1526, CX + V3((0.0, -0.55, -0.06)), CX + V3((0.0, -0.3, -0.35)), 24, 5.6), (1570, CX + V3((0.3, -1.75, -0.7)), CX + V3((0.0, SEC_Y, -0.75)), 22, 5.6),
      (1620, CX + V3((-0.65, -1.6, -0.6)), CX + V3((0.0, SEC_Y, -0.6)), 22, 5.6), (1650, CX + V3((-0.1, -1.0, 0.25)), CX + V3((0.0, -0.2, 0.45)), 24, 5.6),
      (1673, CX + V3((0.02, -0.55, 0.85)), CX + V3((0.02, -0.2, 0.95)), 26, 5.6)],
 14: [(1674, (0.02, -0.55, 0.86), V3((0.02, -0.2, 0.96)), 26, 5.6), (1700, (-0.45, -1.1, 1.95), V3((-0.1, -0.2, 2.5)), 22, 5.6),
      (1722, (-0.75, -1.95, 1.55), V3((-0.3, -0.75, 2.05)), 24, 5.6), (1734, (-1.0, -1.15, 1.55), V3((-0.4, -0.95, 1.8)), 30, 4.0), (1745, (-0.36, -0.88, 1.47), FACE(1745) + V3((0, 0, 0.02)), 40, 2.8),
      (1788, (-0.34, -0.9, 1.5), FACE(1785) + V3((0, 0, 0.02)), 45, 2.8)],
 15: [k for i, t in enumerate(TRACK) for k in ((1789 + i * 30, t + V3((0.05, -0.42, 0.02)), t, 70, 11.0),
                                                  (1789 + i * 30 + 24, t + V3((-0.03, -0.38, 0.02)), t, 75, 11.0))] + [(1910, TRACK[-1] + V3((-0.05, -0.36, 0.03)), TRACK[-1], 78, 11.0)],
 16: [(1911, fork + V3((0.2, -0.5, 0.06)), fork, 55, 4.0), (1940, fork + V3((0.28, -0.62, 0.06)), fork, 50, 8.0),
      (1980, fork + V3((0.12, -0.68, 0.12)), fork + V3((0, 0, 0.02)), 50, 8.0), (2012, fork + V3((0.05, -0.66, 0.14)), PCH, 55, 8.0)],
 17: [(2013, (-0.28, -0.72, 1.62), FACE(2013), 40, 2.8), (2060, (-0.18, -0.98, 1.62), FACE(2060), 42, 2.8),
      (2110, (-0.30, -0.70, 1.64), FACE(2110), 50, 2.8), (2160, (-0.42, -0.62, 1.66), FACE(2150), 50, 2.8)],
 18: [],
}
# S18 orbit around him under the loaded tree, push on "40", follow the palm to the trunk, push into the scar
OC = V3((0.55, 0.25, 1.5))
for f, ang, rad, z, lens, tgt in ((2161, -128, 2.6, 1.35, 28, None), (2200, -112, 2.5, 1.5, 28, None), (2238, -98, 2.2, 1.55, 35, 'face'),
                                  (2262, -90, 1.8, 1.6, 45, 'face'), (2290, -80, 1.5, 1.45, 40, 'palm'), (2320, -72, 0.8, 1.25, 40, 'palm'),
                                  (2345, -70, 0.42, 1.12, 50, 'scar')):
    a = math.radians(ang); loc = OC + V3((math.cos(a) * rad, math.sin(a) * rad, 0)); loc.z = z
    t = {'face': FACE(f), 'palm': PALM_P, 'scar': SCAR_P, None: V3((0.45, 0.3, 1.7))}[tgt]
    K[18].append((f, loc, t, lens, 3.2 if tgt else 4.5))
# transitions at shot starts: W = whip (deg, axis 'Z' horizontal / 'X' vertical), L = leaf lens-wipe, P = push-through
TRANS = {96: 'P', 185: ('W', 36, 'X'), 256: ('W', -45, 'Z'), 337: ('W', 40, 'Z'), 462: ('W', -36, 'Z'), 573: 'P', 720: 'P', 887: ('W', -38, 'Z'), 941: ('W', 36, 'Z'),
         966: ('W', -36, 'Z'), 1007: ('W', 40, 'X'), 1147: ('W', 36, 'Z'), 1188: ('W', -34, 'X'), 1227: ('W', 34, 'Z'), 1259: ('W', 36, 'Z'),
         1358: 'P', 1526: 'P', 1674: 'P', 1789: ('W', 36, 'Z'), 1819: ('W', 30, 'Z'), 1849: ('W', -30, 'Z'), 1879: ('W', 30, 'Z'), 1911: ('W', 36, 'X'), 2013: ('W', -36, 'Z'),
         2161: ('W', -40, 'Z')}
# all key lists flattened into contiguous segments that break at every transition frame
allk = sorted([k for v in K.values() for k in v], key=lambda k: k[0])
breaks = sorted(TRANS)
segs = []; cur_ = []
for k in allk:
    if cur_ and k[0] in breaks: segs.append(cur_); cur_ = []
    cur_.append(k)
segs.append(cur_)
def seg_eval(seg, f):
    fr = [k[0] for k in seg]
    if len(seg) == 1: k = seg[0]; return V3(k[1]), V3(k[2]), k[3], k[4]
    out = []
    for i in range(3): out.append(pchip(fr, [V3(k[1])[i] for k in seg])(f))
    tg = [pchip(fr, [V3(k[2])[i] for k in seg])(f) for i in range(3)]
    return V3(out), V3(tg), pchip(fr, [k[3] for k in seg])(f), pchip(fr, [k[4] for k in seg])(f)
def seg_focus(seg, f, loc, tgt):
    prev = [k for k in seg if k[0] <= f]; nxt = [k for k in seg if k[0] > f]
    def fd(k): return (PEACHES[0].location - loc).length if (len(k) > 5 and k[5] == 'peach') else (tgt - loc).length
    a_ = prev[-1] if prev else seg[0]; b_ = nxt[0] if nxt else a_
    if a_ is b_ or a_[0] == b_[0]: return fd(a_)
    t = (f - a_[0]) / (b_[0] - a_[0]); t = t * t * (3 - 2 * t)
    return fd(a_) * (1 - t) + fd(b_) * t
# leaf wiper parented to the camera
wiper = bpy.data.objects.new('LeafWiper', None); C_FX.objects.link(wiper); wiper.parent = cam
for k in range(7):
    L_ = LEAFS[k % 3]; lw = L_.copy(); lw.data = L_.data; C_FX.objects.link(lw); lw.parent = wiper; lw.name = 'Wipe_leaf'
    lw.location = (rnd.uniform(-0.03, 0.03), rnd.uniform(-0.09, 0.05), rnd.uniform(-0.01, 0.01)); lw.scale = (0.9, 0.9, 0.9)
    lw.rotation_euler = (math.radians(rnd.uniform(70, 110)), rnd.uniform(-1, 1), rnd.uniform(0, 6.28))
wiper.location = (0.6, 0, -0.14); wiper.keyframe_insert('location', frame=1)
key_hide(wiper, 1, True)
for b, tr in TRANS.items():
    if isinstance(tr, tuple) and tr[0] == 'L':
        for f, x in ((b - 7, 0.32), (b - 1, 0.0), (b, -0.02), (b + 6, -0.34)):
            wiper.location = (x, 0, -0.14); wiper.keyframe_insert('location', frame=f)
        for o in [wiper] + list(wiper.children):
            key_hide(o, b - 8, False); key_hide(o, b + 7, True)
prev_e = None
for f in range(1, FEND + 1):
    seg = [s_ for s_ in segs if s_[0][0] <= f][-1]
    loc, tgt, lens, fst = seg_eval(seg, f)
    q = (tgt - loc).to_track_quat('-Z', 'Y')
    # whips: angular offset easing out of the old set-up (4 f) and into the new one (5 f)
    for b, tr in TRANS.items():
        if isinstance(tr, tuple) and tr[0] == 'W':
            ang, ax = math.radians(tr[1]), tr[2]
            if b - 4 <= f < b: t = (f - (b - 5)) / 5; off = ang * t * t
            elif b <= f < b + 5: t = (b + 5 - f) / 5; off = -ang * t * t
            else: continue
            axis = V3((0, 0, 1)) if ax == 'Z' else (q @ V3((1, 0, 0)))
            q = Quaternion(axis, off) @ q
    e = q.to_euler('XYZ')
    if prev_e is not None: e.make_compatible(prev_e)
    prev_e = e
    cam.location = loc; cam.rotation_euler = e; camd.lens = lens
    camd.dof.focus_distance = seg_focus(seg, f, loc, tgt); camd.dof.aperture_fstop = fst
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_euler', frame=f)
    camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f)
JUMPS = set(TRANS) | {573, 720}
for idb in (cam, camd):
    for fc_ in iter_fcurves(idb.animation_data.action):
        for k in fc_.keyframe_points:
            # hold the last frame before every set-up change: no interpolated smear across a camera jump
            k.interpolation = 'CONSTANT' if int(round(k.co.x)) + 1 in JUMPS else 'LINEAR'
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
sc.render.motion_blur_position = 'START'   # blur samples [f, f+0.5]: a frame never mixes both sides of a jump
# deformation blur only matters on the camera + fast hands; keep it off on the static set for speed
for o in sc.objects:
    if o.type in ('MESH', 'CURVE') and o.name.startswith(('Ground', 'Scatter', 'Soil', 'Pit', 'CutTop', 'CutScatter')):
        o.cycles.use_motion_blur = False
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT)
