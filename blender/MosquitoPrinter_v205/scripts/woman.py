# exec'd from film.py after perf.py: WOMAN (colleague), cast_nl rig. Faces +X at yaw 0, A-pose rest -> her hands are always IK-keyed
# (down and relaxed when idle). Arms stay below head height (README limit: armpit panel). Head axes as MAIN's.
WRIG_BLEND = os.environ.get('WOMAN_RIG', '')
if WRIG_BLEND and os.path.exists(WRIG_BLEND):
    with bpy.data.libraries.load(WRIG_BLEND, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if c == 'Woman']
    cw = bpy.data.collections['Woman']; C_CH.children.link(cw)
    WRIG = OB['Woman_Rig']; WBODY = OB['Woman_Body']
    WROOT = OB.new('Woman_ROOT', None); C_CH.objects.link(WROOT)
    WRIG.parent = WROOT
    WIKT = {}
    for s, S in (('L', 'Left'), ('R', 'Right')):
        tgt = OB['Woman_IK_' + s]; po = OB['Woman_Pole_' + s]
        for e in (tgt, po):
            mw = e.matrix_world.copy(); e.parent = None; e.matrix_world = mw
        ik = WRIG.pose.bones['mixamorig:' + S + 'ForeArm'].constraints['IK']
        cr = WRIG.pose.bones['mixamorig:' + S + 'Hand'].constraints['HandRot']
        WIKT[s] = (tgt, po, ik, cr)
    WST = []
    def wstance(f, x, y, yaw): WST.append((f, x, y, yaw))
    def wst_at(f):
        s = [x for x in sorted(WST) if x[0] <= f]; s = s[-1] if s else sorted(WST)[0]; return s[1], s[2], s[3]
    def WW(f, lx, ly, lz):
        x, y, yaw = wst_at(f); return V((x, y, 0)) + yawM(yaw) @ V((lx, ly, lz))
    def WWD(f, d): return yawM(wst_at(f)[2]) @ V(d)
    def wpole(side, f, kind='low'):
        sg = -1 if side == 'R' else 1
        return WW(f, -0.35, sg * 0.70, 0.80) if kind == 'low' else WW(f, 0.1, sg * 0.95, 1.1)
    def whand(side, f, palm_c, fingers, palm, infl=1.0, pk='low'):
        M = handM(side, fingers, palm); key_ik(WIKT, side, f, wrist_for(palm_c, M, side), eul(M), wpole(side, f, pk), infl)
    def wdown(f):
        for side, sg in (('R', -1), ('L', 1)):
            whand(side, f, WW(f, 0.05, sg * 0.20, 0.80), WWD(f, (0.12, sg * 0.02, -1)), WWD(f, (0, -sg, 0)), 1.0)
        grip(WRIG, f, 'R', 'relaxed'); grip(WRIG, f, 'L', 'relaxed')
    def wpoint(side, f, target, dist=0.40):
        sg = -1 if side == 'R' else 1
        sh = WW(f, 0.04, sg * 0.18, 1.34); d = (target - sh).normalized(); pc = sh + d * dist
        if pc.z > 1.42: pc.z = 1.42           # below head height
        whand(side, f, pc, d, V((0, 0, -1)), 1.0, 'out')
    WB = {}
    def wbody(f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0):
        WB[f] = {'Spine': (lean * 0.4, twist * 0.3, 0), 'Spine1': (lean * 0.4, twist * 0.35, 0), 'Spine2': (lean * 0.2, twist * 0.35, 0),
                 'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}
    WF = []
    def wfb(f, name, ramp=8): WF.append((f, name, ramp))
    PARK = (30.0, 30.0, 0)
    # ---- off stage until S3b, between beats she is parked out of every set
    wstance(1, *PARK)
    # S3b/3c (216-340): at the monitor, right of MAIN; leans in, points at the tube on screen (244), turns to MAIN, nods
    wstance(216, -0.72, 0.13, 116)
    wbody(216, 4, 6, -6, 0); wbody(230, 12, 8, -4, 2); wbody(236, 16, 10, -2, 3); wbody(262, 14, 6, 0, 0); wbody(290, 8, 2, 20, 0)
    wbody(300, 6, 0, 40, -3); wbody(318, 6, 10, 38, 0); wbody(326, 6, -2, 40, 2); wbody(340, 6, 4, 36, 0)
    wdown(216); wdown(230); wpoint('L', 238, SCR_C + V((0, 0, 0.02))); wpoint('L', 246, SCR_C + V((0, 0, 0.03))); wdown(254)
    grip(WRIG, 234, 'L', 'point'); grip(WRIG, 246, 'L', 'point'); grip(WRIG, 254, 'L', 'relaxed')
    wfb(216, 'curious', 4); wfb(236, 'wonder', 6); wfb(250, 'idea', 6); wfb(262, 'grin', 6); wfb(278, 'wonder_peak', 6); wfb(300, 'halfsmile', 8); wfb(318, 'grin', 6); wfb(332, 'knowing', 8)
    wstance(341, *PARK)
    # 5c (761-822): beside MAIN at the bench (both face the room): glances at the monitor then at him, head tilt
    wstance(761, -0.68, -0.06, -112)
    wbody(761, 3, 4, 30, 0); wbody(776, 3, 2, 40, 0); wbody(790, 4, 6, -40, 3); wbody(805, 4, 8, -44, 8); wbody(822, 4, 6, -40, 6)
    wdown(761); wdown(822)
    wfb(761, 'curious', 4); wfb(790, 'sad', 8); wfb(805, 'ouch', 8)
    wstance(823, *PARK)
    # 8b (1136-1230): left of the printer, looks at it, nods (1172), smile-lean toward MAIN (1200)
    wstance(1111, 0.42, 0.00, -15)    # v205: from 1111 (S8b starts earlier)
    wbody(1136, 3, 8, 30, 0); wbody(1150, 4, 10, 34, 0); wbody(1172, 4, 18, 30, 0); wbody(1180, 4, 6, 30, 0); wbody(1200, 6, 2, -6, 4); wbody(1230, 5, 4, -4, 3)
    wdown(1136); wdown(1230)
    wfb(1136, 'curious', 4); wfb(1150, 'wonder', 6); wfb(1172, 'grin', 6); wfb(1200, 'proud', 8)
    wstance(1231, *PARK)
    # 11b (1661-1740): left of MAIN at the monitor: leans in, nods, smiles at him
    wstance(1661, -0.58, 0.08, 116)
    wbody(1661, 6, 8, -4, 0); wbody(1668, 12, 10, -6, 0); wbody(1690, 10, 16, -4, 0); wbody(1700, 10, 4, -30, 0); wbody(1712, 10, 8, -34, 3); wbody(1740, 8, 6, -30, 2)
    wdown(1661); wdown(1740)
    wfb(1661, 'curious', 4); wfb(1668, 'wonder', 6); wfb(1690, 'grin', 6); wfb(1712, 'proud', 8)
    wstance(1700, *PARK)              # out of the 11b face shot (her hair merged with his chin behind him)
    # 13c (2100-2190): left of the printer: smiles, nods on "printer" (2141) with a small open palm toward it
    wstance(2096, 0.64, -0.02, -15)     # v203: closer to MAIN for the push-in
    wbody(2100, 4, 6, 30, 0); wbody(2120, 4, 8, 20, 0); wbody(2141, 5, 18, 24, 0); wbody(2150, 5, 4, 24, 0); wbody(2165, 4, 6, -10, 4); wbody(2190, 4, 4, -8, 3); wbody(2206, 4, 10, -6, 2); wbody(2220, 4, 4, -8, 3)    # v205: nods with him to the end
    wdown(2100); wdown(2134)
    PRW = MP0 + V((0.0, -0.05, 0.16))
    def wpresent(f):
        sh = WW(f, 0.05, -0.18, 1.32); d = (PRW - sh); d.z = 0; d = d.normalized()
        whand('R', f, sh + d * 0.34 + V((0, 0, -0.22)), (d + V((0, 0, 0.05))).normalized(), V((0, 0, 1)), 1.0, 'out')
    wpresent(2142); wpresent(2170); wpresent(2190); wpresent(2220)
    grip(WRIG, 2140, 'R', 'flat')
    wfb(2100, 'grin', 4); wfb(2141, 'grin_peak', 6); wfb(2165, 'proud', 8)
    # v205 reaction beats (director audit): at her monitor mark, watching the tube on the screen, reacting to the VO
    WY = float(os.environ.get('WBEAT_YAW', '-30'))
    def w_beat(f0, f1, faces):
        wstance(f0, -0.72, 0.13, 116); m = (f0 + f1) // 2
        wbody(f0, 4, -2, WY, 2); wbody(m, 6, -4, WY + 4, 0); wbody(f1, 5, -2, WY - 2, 0); wdown(f0); wdown(f1)
        for f, nm in faces: wfb(f, nm, 6)
    w_beat(591, 650, ((591, 'curious'), (612, 'sad'), (640, 'ouch')))
    w_beat(1441, 1475, ((1441, 'curious'), (1455, 'wonder')))
    w_beat(1811, 1870, ((1811, 'grin'), (1835, 'proud')))
    w_beat(1991, 2040, ((1991, 'curious'), (2010, 'wonder'), (2032, 'grin')))
    for f in (651, 1476, 1871, 2041): wstance(f, *PARK)
    # key root (constant), body, face, blinks, idle noise
    for (f, x, y, yaw) in sorted(WST):
        WROOT.location = (x, y, 0); WROOT.rotation_euler = (0, 0, math.radians(yaw))
        WROOT.keyframe_insert('location', frame=f); WROOT.keyframe_insert('rotation_euler', frame=f)
    set_interp(WROOT, 'CONSTANT')
    for f in sorted(WB): key_pose(WRIG, f, WB[f])
    face_beats(WBODY, WF, FEND)
    blinks(WBODY, [226, 282, 330, 784, 1160, 1214, 1680, 1726, 2124, 2176])
    for fc in iter_fcurves(WRIG.animation_data.action):
        for bn, amp in (('Spine2', 0.006), ('Neck', 0.008), ('Head', 0.010)):
            if fc.data_path == f'pose.bones["mixamorig:{bn}"].rotation_quaternion' and fc.array_index in (1, 2, 3):
                m = fc.modifiers.new('NOISE'); m.scale = 75 + 11 * fc.array_index; m.strength = amp * 2; m.phase = 37 + fc.array_index * 7
    print('WOMAN_DONE', len(WB), len(WF))
else:
    print('WOMAN rig not found, skipped')
