# VenomMan v001 stage B part 3 (exec'd by 02_animate.py): the ONE camera, the light flashes at the scene changes, VO.
# Scene changes happen inside the camera move while a light fills the frame: the venom glow at the needle tip (into
# the blood), the next injection's glow (out of the blood), the window sky (out to the yard), the bite (into the
# blood again) and his glowing blood vial (into the lab). Approved technique (EscapeArtist v011, PrisonKeyCake v011).
def hd(rig, f): fs(f); return (Wh(rig, "eye.L") + Wh(rig, "eye.R")) / 2
def ow(obj, f, off=(0, 0, 0)): fs(f); return obj.matrix_world @ Vector(off)
TA, TB, TC, TD, TE = B[3], M0, D0, B[10], F0
FACE = lambda f: hd(MAN, f)
FACE_R = lambda f: hd(RES, f)
COBH = lambda f: (fs(f), COB["rig"].matrix_world @ COB["rig"].pose.bones["sp00"].head)[1]
NEED = lambda f: ow(SYR, f, NEEDLE_TIP)
SYRC = lambda f: ow(SYR, f)
CNTP = Vector(sc["CNT"])
HV = Vector(sc["HISVIAL"]) + P(0, 0, 0.05)
MIC = Vector(sc["MIC"])
FL = ll(18, -22)          # the map macro starts over southern Africa, well clear of them
_YN = {"mamba": 0, "cobra": 1, "rattle": 2}
def GLT(nm, f):
    g0, g1, q, cum, sh, L = GL[nm]; return along(q, cum, sh(f) - 0.45 * L) + P(0, 0, 0.02)
def GLC(nm, f):
    return GLT(nm, f) + P(0.12, -0.46, 0.30)
def FCAM(nm):
    t = BP[nm]; G, d, sd = YG[_YN[nm]]; body = P(CX, CY, t.z)
    side = sd if ((t + sd * 0.3) - body).length > ((t - sd * 0.3) - body).length else -sd
    return t + side * 0.42 - d * 0.20 + P(0, 0, 0.16)
def FACECAM(nm, f):
    t = BP[nm]; G, d, sd = YG[_YN[nm]]; body = P(CX, CY, t.z)
    side = sd if ((t + sd * 0.3) - body).length > ((t - sd * 0.3) - body).length else -sd
    return FACE(f) + side * 0.30 + P(0.0, -0.58, -0.05)
def BT(f, nm):                     # the bite framing: the forearm in the lower half, his face in the top third
    return BP[nm].lerp(FACE(f), 0.42)
def BOVER(f, nm, k=1.0):
    return BT(f, nm) + P(0.24, -0.70, 0.20) * k
def T3(f):                         # the montage medium: forearm on the knee and his face
    return BP["cobra"].lerp(FACE(f), 0.5)
def T5(f, u=0.45):                 # the rattlesnake's strike: forearm and face, a little closer
    return BP["rattle"].lerp(FACE(f), u)
def BTGT(nm):
    G, d, sd = YG[_YN[nm]]; return BP[nm] - d * 0.05 + P(0, 0, 0.01)
def BCAM(nm):
    G, d, sd = YG[_YN[nm]]
    t = BTGT(nm); body = P(CX, CY, t.z)
    side = sd if ((t + sd * 0.3) - body).length > ((t - sd * 0.3) - body).length else -sd   # the side away from his body
    return BTGT(nm) + side * 0.30 - d * 0.10 + P(0, 0, 0.10)
def ITGT(f):                       # injection medium: his face, the forearm and the whole logo in one frame
    return INJ.lerp(FACE(f), 0.50) + P(0.0, 0.0, -0.04)
def IMED(f, k=0):
    return ITGT(f) + P(0.40 + 0.05 * k, -0.86 - 0.04 * k, 0.12)
def DTGT(f):                       # the draw from the jar: the hand at the jar and his face together
    return VB_TOP.lerp(FACE(f), 0.55)
def DMED(f):
    return DTGT(f) + P(0.30, -0.95, 0.10)
def vcam(t, a=0.0, r=0.0, look=1.2, la=0.0, lr=0.0):
    return (lambda: vpt(t, a, r)), (lambda: vpt(t + look, la, lr))
def VK(f, t, a, r, look, la, lr, lens):
    pf, tf = vcam(t, a, r, look, la, lr); return (f, pf, tf, lens)

SEGS = [
  [  # A: the snake room. Frame 1: the cobra lunging at the lens over the jar -> fangs through the membrane, venom drips
     #    -> up to him (face) with the cobra reared -> his forearm, the needle goes in -> push to the needle tip (glow)
    (1,  lambda: P(-0.56, -0.42, TT + 0.24), lambda: P(0.06, 0.05, TT + 0.34), 28),     # the cobra, mouth open, with him behind it
    (26, lambda: P(-0.52, -0.39, TT + 0.24), lambda: P(0.06, 0.04, TT + 0.33), 29),
    (58, lambda: P(-0.62, -0.44, TT + 0.26), lambda: MEM_TOP + P(0.04, 0, 0.06), 36),
    (84, lambda: P(-0.58, -0.42, TT + 0.22), lambda: MEM_TOP + P(0.02, 0, -0.01), 42),
    (100, lambda: P(-0.45, -0.46, TT + 0.27), lambda: MEM_TOP.lerp(COBH(100), 0.5), 36),
    (B[2] + 22, lambda: P(-0.18, -1.00, 1.50), lambda: FACE(B[2] + 22).lerp(COBH(B[2] + 22), 0.25), 32),
    (B[2] + 45, lambda: P(-0.48, -0.62, 1.34), lambda: FACE(B[2] + 45).lerp(INJ, 0.55), 32),
    (B[2] + 95, lambda: IMED(B[2] + 95, 0), lambda: ITGT(B[2] + 95), 30),
    (B[2] + 150, lambda: IMED(B[2] + 150, 1), lambda: ITGT(B[2] + 150), 30),
    (TA - 12, lambda: IMED(TA - 12, 2), lambda: ITGT(TA - 12), 30),
    (TA - 1, lambda: IMED(TA - 1, 0), lambda: ITGT(TA - 1), 30),
    (TA + 44, lambda: FACE(TA + 44) + P(0.22, -0.58, -0.02), lambda: FACE(TA + 44).lerp(INJ, 0.25), 34),      # his wince
    (B[4] - 8, lambda: IMED(B[4] - 8, 1), lambda: ITGT(B[4] - 8), 30),
    (B[4] + 50, lambda: FACE(B[4] + 50) + P(0.26, -0.62, -0.04), lambda: FACE(B[4] + 50).lerp(INJ, 0.30), 34), # watching his arm
    (B[4] + 88, lambda: IMED(B[4] + 88, 2), lambda: ITGT(B[4] + 88), 30),
    (B[4] + 150, lambda: FACE(B[4] + 150) + P(0.20, -0.60, -0.02), lambda: FACE(B[4] + 150).lerp(INJ, 0.25), 34),
    (B[5] - 40, lambda: IMED(B[5] - 40, 0), lambda: ITGT(B[5] - 40), 30),
    (TB - 1, lambda: IMED(TB - 1, 1), lambda: ITGT(TB - 1), 30),
  ],
  [  # B: the blood stream: the venom cloud bursts in; red cells tumble; the plasma cell sheds antibodies that catch it
    VK(TA, 0.2, math.radians(90), 0.12, 1.4, math.radians(200), 0.1, 26),
    VK(TA + int(0.107 * (TB - TA)), 0.8, math.radians(110), 0.12, 1.4, math.radians(240), 0.15, 26),
    VK(TA + int(0.259 * (TB - TA)), 2.2, math.radians(60), 0.12, 1.7, math.radians(200), 0.20, 28),
    VK(TA + int(0.473 * (TB - TA)), 3.4, math.radians(10), 0.12, 1.6, math.radians(170), 0.20, 28),
    VK(TA + int(0.688 * (TB - TA)), 4.6, math.radians(-40), 0.12, 1.4, math.radians(130), 0.15, 30),
    VK(TA + int(0.893 * (TB - TA)), 6.2, math.radians(-90), 0.12, 1.6, 0.0, 0.0, 28),
    VK(TB - 1, 7.8, math.radians(-90), 0.05, 1.2, 0.0, 0.0, 30),
  ],
  [  # C: the 20 years: out of the needle in his arm -> an arc in front of him (counter, calendar, window behind)
     #    -> the bigger doses -> the counter at 700 -> into the window's sky
    (TB, lambda: IMED(TB, 1), lambda: ITGT(TB), 30),
    (TB + 40, lambda: IMED(TB + 40, 2), lambda: ITGT(TB + 40), 30),
    (CYC[0] + cf(30), lambda: DMED(CYC[0] + cf(30)), lambda: DTGT(CYC[0] + cf(30)), 30),
    (CYC[0] + cf(120), lambda: IMED(CYC[0] + cf(120), 1), lambda: ITGT(CYC[0] + cf(120)), 30),
    (CYC[1] + cf(30), lambda: DMED(CYC[1] + cf(30)), lambda: DTGT(CYC[1] + cf(30)), 30),
    (CYC[1] + cf(120), lambda: IMED(CYC[1] + cf(120), 0), lambda: ITGT(CYC[1] + cf(120)), 30),
    (CYC[1] + cf(200), lambda: P(0.70, -1.45, 1.55), lambda: P(0.36, 1.25, 1.45), 26),
    (CYC[2] + cf(45), lambda: DMED(CYC[2] + cf(45)), lambda: DTGT(CYC[2] + cf(45)), 30),
    (CYC[2] + cf(150), lambda: IMED(CYC[2] + cf(150), 2), lambda: ITGT(CYC[2] + cf(150)), 30),
    (B[8] - 68, lambda: P(0.70, -1.45, 1.55), lambda: P(0.36, 1.25, 1.45), 26),     # him (whole, head to waist) + the counter
    (B[8] - 30, lambda: P(0.76, -1.58, 1.57), lambda: P(0.38, 1.25, 1.47), 26),
    (TC - 1, lambda: P(0.74, -1.50, 1.58), lambda: P(0.40, 1.25, 1.48), 27),
  ],
  [  # D: the yard, 200 bites: out of the sky, down to him on the crate -> each strike seen close (head, fangs, forearm),
     #    his wince between, low ground-skimming moves -> his shrug -> push into the last bite
    (TC, lambda: P(CX - 0.6, CY - 3.4, 3.0), lambda: P(CX, CY - 0.4, 0.7), 26),
    (YLEV, lambda: P(CX + 0.05, CY - 1.65, 1.00), lambda: P(CX, CY, 0.85), 32),
    (YK2, lambda: P(CX + 0.05, CY - 1.50, 0.78), lambda: P(CX + 0.05, CY - 0.92, 0.0), 32),
    (YK2b, lambda: P(CX + 0.02, CY - 1.47, 0.76), lambda: P(CX + 0.02, CY - 0.90, 0.0), 32),
    (YK3, lambda: BOVER(YK3, "cobra"), lambda: BT(YK3, "cobra"), 30),             # high over his left side: the forearm big, his face above
    (BITES[1][1] + 6, lambda: BOVER(BITES[1][1] + 6, "cobra", 0.95), lambda: BT(BITES[1][1] + 6, "cobra"), 30),
    (YK3b, lambda: FACE(YK3b).lerp(BP["cobra"], 0.22) + P(0.22, -0.85, 0.02), lambda: FACE(YK3b).lerp(BP["cobra"], 0.22), 36),   # chest up: his face
    (YK4, lambda: P(CX + 0.0, CY - 1.52, 0.78), lambda: P(CX + 0.0, CY - 0.95, 0.0), 32),
    (YK4b, lambda: P(CX - 0.03, CY - 1.50, 0.76), lambda: P(CX - 0.03, CY - 0.93, 0.0), 32),
    (YK5, lambda: BOVER(YK5, "rattle"), lambda: BT(YK5, "rattle"), 30),
    (FB_R + 12, lambda: BOVER(FB_R + 12, "rattle", 0.95), lambda: BT(FB_R + 12, "rattle"), 30),
    (TD - 1, lambda: T5(TD - 1, 0.70) + P(0.22, -0.75, 0.02), lambda: T5(TD - 1, 0.70), 32),
    (TD + 60, lambda: BOVER(TD + 60, "rattle", 1.05), lambda: BT(TD + 60, "rattle"), 30),                    # he looks at the bites
    (TD + 90, lambda: BOVER(TD + 90, "rattle", 1.1), lambda: BT(TD + 90, "rattle"), 30),
    (TD + 150, lambda: T5(TD + 150, 0.72) + P(0.20, -0.72, 0.02), lambda: T5(TD + 150, 0.72), 33),             # his grin
    (TE - 1, lambda: T5(TE - 1, 0.75) + P(0.18, -0.68, 0.02), lambda: T5(TE - 1, 0.75), 34),
  ],
  [  # E: his blood: a swarm of golden antibodies
    VK(TD, 13.2, math.radians(70), 0.1, 1.4, math.radians(200), 0.1, 26),
    VK(TD + 80, 14.4, math.radians(20), 0.12, 1.5, math.radians(180), 0.2, 26),
    VK(TD + 160, 15.8, math.radians(-40), 0.12, 1.4, math.radians(140), 0.2, 28),
    VK(TE - 1, 17.0, math.radians(-90), 0.12, 1.0, 0.0, 0.0, 30),
  ],
  [  # F: the lab: out of his glowing vial -> the researcher at the microscope (the cooler with the logo) -> down into
     #    the world map -> the shield spreads; up to the two of them at the map
    (TE, lambda: HV + P(0.0, -0.22, 0.08), lambda: HV, 42),
    (FF(70), lambda: P(0.45, BENCH_Y - 0.95, 1.20), lambda: HV.lerp(FACE_R(FF(70)), 0.45), 32),
    (FF(150), lambda: P(-0.10, BENCH_Y - 1.60, 1.45), lambda: FACE_R(FF(150)).lerp(MIC, 0.55) + P(0, 0, -0.12), 25),   # her, the vial rack and the microscope
    (RELO - 1, lambda: P(-0.14, BENCH_Y - 1.66, 1.46), lambda: FACE_R(RELO - 1).lerp(MIC, 0.55) + P(0, 0, -0.12), 25),
  ],
  [  # F2: at the map (entered by a flash): the two of them, the shield spreads, faces up
    (RELO, lambda: P(0.0, MAPC.y - 1.00, 1.74), lambda: P(0.0, GAP, 1.40), 24),
    (B[12] + 12, lambda: P(0.0, MAPC.y - 0.95, 1.66), lambda: P(0.0, GAP, 1.50), 24),
    (B[12] + 120, lambda: P(-0.05, MAPC.y - 1.10, 1.78), lambda: P(0.0, GAP - 0.1, 1.45), 24),
    (END - 110, lambda: P(0.05, MAPC.y - 1.10, 1.78), lambda: P(0.0, GAP - 0.1, 1.48), 24),
    (END - 50, lambda: P(0.0, MAPC.y - 0.95, 1.62), lambda: P(0.0, GAP, 1.40), 24),       # both of them, faces up, centred
    (END, lambda: P(0.0, MAPC.y - 0.80, 1.62), lambda: P(0.0, GAP, 1.42), 25),
  ],
]
# the blood cuts: <= 0.6 s each, inside the room (B) and the yard (E) segments, with his face between them
VWIN = {1: [(TA, TA + 32), (B[4] + 3, B[4] + 35), (B[4] + 93, B[4] + 125)],
        4: [(TD, TD + 32), (TD + 100, TD + 132)]}
sc["VES_SPANS"] = [x for _w in VWIN.values() for ab in _w for x in ab]       # read by 03_package (render budget)
VES_FRAMES = set()
for _w in VWIN.values():
    for _a, _b in _w: VES_FRAMES.update(range(_a, _b))

cam_d = bpy.data.cameras.new("CAM_Film"); CAM = bpy.data.objects.new("CAM_Film", cam_d); sc.collection.objects.link(CAM); sc.camera = CAM
cam_d.sensor_fit = 'AUTO'; cam_d.sensor_width = 36.0; cam_d.clip_start = 0.004; cam_d.clip_end = 200.0
cam_d.dof.use_dof = False
CAM.rotation_mode = 'QUATERNION'
seg_data = []
for seg in SEGS:
    ks = []
    for f, pf, tf, lens in seg:
        p = pf(); t = tf(); ks.append((f, Vector(p), Vector(t), lens))
    seg_data.append(ks)
for si, ks in enumerate(seg_data):                   # the keys of every segment must run forward, well spaced
    fr_ = [k[0] for k in ks]
    for a_, b_ in zip(fr_, fr_[1:]):
        if b_ - a_ < 14: print("CAMKEY_WARN seg", si, a_, b_)
    print("CAMKEYS", si, fr_)
RAW = {}; SRC = {}
for si, ks in enumerate(seg_data):
    f0, f1 = ks[0][0], ks[-1][0]
    fx = [pchip([(k[0], k[1][i]) for k in ks]) for i in range(3)]
    ft = [pchip([(k[0], k[2][i]) for k in ks]) for i in range(3)]
    fl = pchip([(k[0], k[3]) for k in ks])
    for f in range(f0, f1 + 1):
        if si in VWIN and not any(a_ <= f < b_ for a_, b_ in VWIN[si]): continue
        if si not in VWIN and f in RAW and SRC.get(f) in VWIN: continue
        RAW[f] = (Vector([fx[i](f) for i in range(3)]), Vector([ft[i](f) for i in range(3)]), fl(f)); SRC[f] = si
prev_q = None
CAMKEYS = {}
CUTS = []
for f in sorted(RAW):
    p, t, l_ = RAW[f]
    q = (t - p).to_track_quat('-Z', 'Y')
    if prev_q is not None and prev_q.dot(q) < 0: q = -q
    prev_q = q
    CAMKEYS[f] = (p, q, l_, t)
    if f - 1 in SRC and SRC[f - 1] != SRC[f]: CUTS.append(f)
log("camera cuts (each inside a flash)", CUTS)
FLASH = [(f_, (1.0, 0.92, 0.45) if (SRC[f_] in VWIN or SRC[f_ - 1] in VWIN) else (0.95, 0.92, 0.85)) for f_ in CUTS]
cam_d.dof.use_dof = True
for f in sorted(CAMKEYS):
    p, q, l, t = CAMKEYS[f]
    CAM.location = p; CAM.rotation_quaternion = q; cam_d.lens = l
    CAM.keyframe_insert("location", frame=f); CAM.keyframe_insert("rotation_quaternion", frame=f); cam_d.keyframe_insert("lens", frame=f)
    dist = max(0.03, (t - p).length)
    # macro close-ups get a shallow depth of field (quality bar), wider shots stay sharp (f/8)
    cam_d.dof.focus_distance = dist; cam_d.dof.keyframe_insert("focus_distance", frame=f)
    cam_d.dof.aperture_fstop = max(5.6 + 2.4 * smoothstep((dist - 0.30) / 0.70), 12.0 - 22.0 * dist); cam_d.dof.keyframe_insert("aperture_fstop", frame=f)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.15
sc.render.keyframe_insert("motion_blur_shutter", frame=1)
for _nm, _fb in BITES[2:]:                 # the rattlesnake's dart: a visible blurred streak (longer shutter on it)
    for _f, _v in ((_fb - 6, 0.15), (_fb - 5, 0.5), (_fb + 7, 0.5), (_fb + 8, 0.15)):
        sc.render.motion_blur_shutter = _v; sc.render.keyframe_insert("motion_blur_shutter", frame=_f)
for _fc in iter_fcurves(sc.animation_data.action):
    if "motion_blur_shutter" in _fc.data_path:
        for _k in _fc.keyframe_points: _k.interpolation = 'CONSTANT'
sc.render.motion_blur_shutter = 0.15
set_interp(CAM, 'LINEAR'); set_interp(cam_d, 'LINEAR')   # linear between per-frame keys: no sub-frame jump in the shutter
for _o in (CAM, cam_d):                                       # hard cuts only across the flash-card segment changes
    for _fc in iter_fcurves(_o.animation_data.action):
        for _k in _fc.keyframe_points:
            if any(abs(_k.co.x - (_T - 1)) < 0.5 for _T in CUTS): _k.interpolation = 'CONSTANT'
# no particle closer than 0.32 m to the lens in the vessel (no blurred blobs sweeping the frame)
def _pos_fcurves(o):
    ad = o.animation_data
    if not ad or not ad.action: return {}
    return {fc.array_index: fc for fc in iter_fcurves(ad.action) if fc.data_path == "location"}
nclip = 0
for o in list(O):
    if not o.name.startswith(("VES_RBC", "VES_AB", "VES_Venom", "VES_ABG")): continue
    fcs = _pos_fcurves(o)
    if len(fcs) != 3: continue
    pts = list(zip(fcs[0].keyframe_points, fcs[1].keyframe_points, fcs[2].keyframe_points))
    for kx, ky, kz in pts:
        f = int(round(kx.co.x))
        if f not in CAMKEYS: continue
        cp = CAMKEYS[f][0]; p = Vector((kx.co.y, ky.co.y, kz.co.y)); d = p - cp
        if d.length < 0.90:
            q = cp + (d.normalized() if d.length > 1e-6 else Vector((0, 0, 1))) * 0.90
            kx.co.y, ky.co.y, kz.co.y = q.x, q.y, q.z
            for k in (kx, ky, kz): k.handle_left.y = k.co.y; k.handle_right.y = k.co.y
            nclip += 1
    for fc in fcs.values(): fc.update()
log("near-lens particle keys pushed out", nclip)
# the vessel lights ride with the camera (one warm light at the lens, one ahead)
VL, VF = O["VES_CamLight"], O["VES_FarLight"]
for f in sorted(CAMKEYS):
    if f in VES_FRAMES:
        if f % 2: continue
        p, q, l, _t = CAMKEYS[f]
        fwd = q @ Vector((0, 0, -1))
        VL.location = p + fwd * 0.15; VL.keyframe_insert("location", frame=f)
        VF.location = p + fwd * 2.2; VF.keyframe_insert("location", frame=f)
# flash card: a plane 8 mm in front of the lens, transparent except around each scene change
bpy.ops.mesh.primitive_plane_add(size=0.05, location=(0, 0, 0))
FC = bpy.context.active_object; FC.name = "CAM_FlashCard"; FC.parent = CAM; FC.location = (0, 0, -0.008); FC.visible_shadow = False
mf = bpy.data.materials.new("M_Flash"); mf.use_nodes = True; nt_ = mf.node_tree
for n_ in list(nt_.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt_.nodes.remove(n_)
fe = nt_.nodes.new("ShaderNodeEmission"); ftr = nt_.nodes.new("ShaderNodeBsdfTransparent"); fmx = nt_.nodes.new("ShaderNodeMixShader")
fe.inputs["Strength"].default_value = 6.0
nt_.links.new(ftr.outputs[0], fmx.inputs[1]); nt_.links.new(fe.outputs[0], fmx.inputs[2]); nt_.links.new(fmx.outputs[0], nt_.nodes["Material Output"].inputs["Surface"])
FC.data.materials.append(mf)
fmx.inputs["Fac"].default_value = 0.0; fmx.inputs["Fac"].keyframe_insert("default_value", frame=1)
for tf_, colr in FLASH:
    for f, v in ((tf_ - 4, 0.0), (tf_ - 1, 1.0), (tf_ + 1, 1.0), (tf_ + 5, 0.0)):      # <= 0.15 s of white
        fmx.inputs["Fac"].default_value = v; fmx.inputs["Fac"].keyframe_insert("default_value", frame=f)
    for f in (tf_ - 4, tf_ + 5):
        fe.inputs["Color"].default_value = (*colr, 1); fe.inputs["Color"].keyframe_insert("default_value", frame=f)
# catchlight: a tiny specular-only light just above the lens
cl_ = bpy.data.lights.new("CAM_Catch", 'POINT'); cl_.energy = 0.6; cl_.shadow_soft_size = 0.01; cl_.color = (1.0, 0.95, 0.9)
CLO = bpy.data.objects.new("CAM_Catch", cl_); sc.collection.objects.link(CLO); CLO.parent = CAM; CLO.location = (0, 0.06, 0.02)
CLO.visible_diffuse = False; CLO.visible_transmission = False; CLO.visible_volume_scatter = False
# VO
if VO != "none" and os.path.exists(VO):
    if not sc.sequence_editor: sc.sequence_editor_create()
    try:
        se = sc.sequence_editor; strips = se.strips if hasattr(se, "strips") else se.sequences
        snd = strips.new_sound("VO", VO, 1, 1)
    except Exception as e:
        log("vo strip failed", e)
sc.frame_start, sc.frame_end = 1, END
sc.frame_set(1)
sc.render.filepath = "//render/VenomMan_v003_####.png"; sc.render.image_settings.file_format = 'PNG'
log("camera done")
