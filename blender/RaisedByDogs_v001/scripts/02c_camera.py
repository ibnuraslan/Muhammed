# RaisedByDogs v001: the ONE camera (exec'd at the end of 02_animate.py; uses its names).
# Position: PCHIP through keyed framings (monotone, no overshoot). Aim: a Track To empty with world up (level horizon);
# the aim point blends between per-key targets that may follow a moving subject (evaluated per frame).
# Scene changes (T1, T2) happen at the peak of a white flash from a light that fills the frame; the jump is hidden there.
CAMD = bpy.data.cameras.new("Cam"); CAM = bpy.data.objects.new("Cam", CAMD); sc.collection.objects.link(CAM); sc.camera = CAM
CAMD.sensor_fit = 'AUTO'; CAMD.clip_start = 0.03; CAMD.clip_end = 400
TGT = bpy.data.objects.new("CamTarget", None); sc.collection.objects.link(TGT)
tc = CAM.constraints.new('TRACK_TO'); tc.target = TGT; tc.track_axis = 'TRACK_NEGATIVE_Z'; tc.up_axis = 'UP_Y'
CAMD.dof.use_dof = True; CAMD.dof.focus_object = TGT; CAMD.dof.aperture_fstop = 8.0

def HEAD(dz=0.0, dx=0.0, dy=0.0, rig=None):
    rg = rig or GIRL
    def t(f):
        return (Wh(rg, "head") + Wh(rg, "neck01")) * 0.5 + Vector((dx, dy, dz))
    return t
def DOGHEAD(dog, dz=0.0):
    def t(f):
        return dog.matrix_world @ dog.pose.bones["Head_M_026"].head + Vector((0, 0, dz))
    return t
def MIX(a, b, u):
    def t(f): return a(f).lerp(b(f), u)
    return t
def PT(p):
    p = Vector(p); return lambda f: p
def OBJ(o, dz=0.0):
    return lambda f: o.matrix_world.translation + Vector((0, 0, dz))

LOGO = Vector(sc["LOGO_VAN"])
KEYS = [  # frame, camera position, aim (callable), lens
    # B1: inside the kennel door, she lunges at us; we back out through the door hole, drop low, orbit her
    (1, (0.70, 1.05, 0.50), HEAD(0.02), 22),
    (22, (0.70, 0.98, 0.48), HEAD(0.0), 22),
    (38, (0.71, 0.30, 0.45), HEAD(0.0), 22),
    (95, (0.74, -0.15, 0.44), HEAD(0.0), 22),
    (150, (0.95, -1.15, 0.40), HEAD(0.0), 21),
    (210, (1.95, -2.15, 0.36), HEAD(0.0), 24),
    (270, (1.25, -3.15, 0.32), HEAD(0.0), 26),
    (T1 - 10, (-0.35, -3.30, 0.34), HEAD(0.02), 26),
    (T1 - 1, (-0.60, -3.25, 0.36), HEAD(0.02), 26),
    # B2: the blizzard, years earlier; tracking beside her, then in through the door hole behind her
    (T1, (-0.25, -2.35, 0.85), HEAD(0.0), 32),
    (F_WALK1 - 30, (-0.05, -1.85, 0.72), HEAD(0.0), 30),
    (F_IN0, (0.15, -1.45, 0.52), HEAD(0.0), 28),
    (WF(21), (0.50, -1.10, 0.46), HEAD(0.0), 26),
    (WF(23) - 10, (0.95, 0.05, 0.30), HEAD(0.0), 24),
    (WF(25) - 10, (0.95, 0.95, 0.32), HEAD(0.0), 24),
    (F_LIE, (1.05, 1.22, 0.30), MIX(HEAD(0.0), PT((0.3, 2.1, 0.2)), 0.3), 22),
    (WF(28), (1.02, 1.30, 0.26), MIX(HEAD(0.0), PT((0.3, 2.1, 0.2)), 0.25), 24),
    # B3: morning, she gets up; out through the door ahead of her, crane up into the time-lapse, land in the last winter
    (F_WAKE, (0.95, 1.42, 0.24), HEAD(0.0), 32),
    (F_OUT0, (0.80, 0.98, 0.44), HEAD(0.0), 24),
    (F_OUT1 - 28, (0.73, -0.30, 0.50), HEAD(0.0), 22),
    (F_OUT1 + 14, (1.6, -2.6, 1.6), MIX(HEAD(0.0), PT((0.4, -2.2, 0.3)), 0.5), 22),
    (WF(38) + 6, (3.6, -5.2, 2.6), MIX(HEAD(0.0), PT((1.2, -2.6, 0.2)), 0.6), 24),
    (WF(40) + 4, (-1.6, -5.2, 2.4), MIX(HEAD(0.0), PT((0.0, -3.0, 0.2)), 0.6), 24),
    (WF(40) + 36, (-3.4, -4.8, 1.6), MIX(HEAD(0.0), PT((-0.8, -2.8, 0.3)), 0.5), 24),
    (WF(41) - 6, (-2.75, -4.05, 0.72), HEAD(0.0), 28),
    # B4: orbit girl + fawn dog, push in on "normal child"
    (WF(43), (-2.35, -4.45, 0.62), MIX(HEAD(0.0), DOGHEAD(DOGS["DogFawn"]), 0.5), 28),
    (WF(46), (-1.30, -4.55, 0.55), MIX(HEAD(0.0), DOGHEAD(DOGS["DogFawn"]), 0.5), 28),
    (WF(50), (-0.35, -4.10, 0.50), MIX(HEAD(0.0), DOGHEAD(DOGS["DogFawn"]), 0.5), 28),
    (WF(53), (-1.50, -3.55, 0.46), HEAD(0.0), 35),
    (WF(55), (-1.62, -3.38, 0.42), HEAD(0.0), 45),
    # B5: low on the bowls, up to her face, the lick, the failed words; light goes to dusk
    (WF(57) - 15, (-0.5, -3.9, 0.45), HEAD(0.0), 40),
    (WF(57) + 8, (0.35, -2.85, 0.30), HEAD(-0.03), 40),
    (WF(59), (0.30, -2.95, 0.26), HEAD(-0.03), 42),
    (WF(61), (-0.20, -3.40, 0.38), HEAD(0.0), 40),
    (WF(63), (0.08, -3.25, 0.42), HEAD(-0.02), 40),
    (WF(66), (-0.55, -3.30, 0.42), HEAD(0.0), 37),
    (WF(71), (-0.42, -3.25, 0.44), HEAD(0.0), 38),
    # B6: headlights; whip to the van, track the logo door; the rescuers; low between the dogs; slow lunge
    (WF(72) - 8, (-0.25, -3.30, 0.46), HEAD(0.0), 45),
    # round 3: the whip turns clockwise through fixed aim points (no aim line through the lens), then a slow push on the logo
    (WF(72), (0.06, -3.54, 0.58), PT((2.4, -0.2, 0.5)), 40),
    (WF(72) + 7, (0.33, -3.75, 0.68), PT((4.09, -2.38, 0.7)), 36),
    (WF(72) + 14, (0.59, -3.96, 0.78), PT((4.45, -5.0, 0.9)), 34),
    (WF(72) + 22, (0.9, -4.2, 0.9), PT((3.6, -6.2, 1.0)), 28),
    # logo: from inside the run, above the fence line (clear sight line past the fence end to the van side), held >1.5 s; then crane up
    (WF(72) + 52, (4.2, -3.5, 2.3), PT((LOGO.x, LOGO.y, LOGO.z)), 42),
    (WF(72) + 77, (4.5, -3.9, 2.35), PT((LOGO.x, LOGO.y, LOGO.z)), 45),
    (WF(72) + 138, (4.6, -4.1, 2.3), PT((LOGO.x, LOGO.y, LOGO.z)), 48),
    (WF(72) + 154, (4.0, -2.2, 3.4), PT((LOGO.x, LOGO.y, LOGO.z)), 24),
    (WF(80) + 16, (3.2, -2.6, 3.4), MIX(PT((-0.4, -2.6, 0.3)), HEAD(0.1, rig=R1), 0.4), 24),
    (WF(82) + 14, (-0.3, -1.5, 2.8), PT((-0.4, -2.6, 0.2)), 24),
    # the lunge and "protected her" from the south-west: the black dog beside her, Rescuer 1 to the right
    (WF(83), (-1.9, -4.9, 0.9), MIX(HEAD(0.0), HEAD(0.1, rig=R1), 0.5), 24),
    (WF(84), (-1.75, -4.75, 0.85), MIX(HEAD(0.0), DOGHEAD(DOGS["DogBlack"]), 0.4), 26),
    # B7: crane up over the scene to the east side; the throw seen past Rescuer 2 (Rescuer 1 in the background)
    (WF(84) + 14, (-0.9, -2.9, 2.0), MIX(HEAD(-0.2, rig=R1), HEAD(-0.3, rig=R2), 0.5), 22),
    (WF(85) - 15, (0.9, -2.7, 2.0), MIX(HEAD(-0.2, rig=R1), HEAD(-0.3, rig=R2), 0.5), 24),
    # cleanup round: round the north side to the west, so neither rescuer stands between the lens and her
    (WF(85), (-1.2, -2.1, 2.2), MIX(HEAD(0.0), HEAD(-0.3, rig=R2), 0.5), 24),
    (WF(87), (-1.6, -4.6, 1.5), MIX(HEAD(-0.30, rig=R2), HEAD(0.0), 0.35), 24),
    (F_REL, (-1.6, -4.6, 1.5), MIX(OBJ(MEAT), HEAD(-0.15, rig=R2), 0.5), 24),
    (F_REL + 14, (-1.6, -4.55, 1.6), OBJ(MEAT), 24),
    (F_LAND, (-1.5, -4.5, 1.6), MIX(PT((LAND.x, LAND.y, 0.3)), HEAD(0.0), 0.3), 24),
    (F_LAND + 37, (-0.9, -4.8, 1.2), MIX(PT((LAND.x, LAND.y, 0.3)), MIX(HEAD(0.0), HEAD(-0.40, rig=R1), 0.5), 0.85), 26),
    (WF(95), (-0.45, -4.6, 0.85), MIX(HEAD(0.0), HEAD(-0.30, rig=R1), 0.5), 26),
    (WF(97), (-0.40, -4.62, 0.74), MIX(HEAD(0.0), HEAD(-0.05, rig=R1), 0.45), 26),
    (T2 - 1, (-0.36, -4.56, 0.70), MIX(HEAD(0.0), HEAD(-0.05, rig=R1), 0.42), 26),
    # B8: the room: pull back to reveal, then a slow push-in on her face
    (T2, (RX + 0.05, -0.30, 1.10), HEAD(0.0), 32),
    (WF(103), (RX + 0.15, -0.60, 1.14), HEAD(-0.1), 40),
    (WF(106), (RX - 0.05, -0.42, 1.06), HEAD(0.0), 44),
    (WF(110), (RX + 0.22, -0.40, 0.98), HEAD(0.0), 44),
    (END, (RX + 0.04, -0.30, 1.03), HEAD(0.0), 50),
]
KEYS.sort(key=lambda k: k[0])
CUTS = [T1, T2]          # hidden jumps (inside the flashes)
def segments():
    segs = []; cur = []
    for k in KEYS:
        if k[0] in CUTS and cur: segs.append(cur); cur = []
        cur.append(k)
    segs.append(cur); return segs
SEGS = segments()
print("CAMERA segments", [(s[0][0], s[-1][0]) for s in SEGS])
for seg in SEGS:
    f0, f1 = seg[0][0], seg[-1][0]
    px = pchip([(k[0], k[1][0]) for k in seg]); py = pchip([(k[0], k[1][1]) for k in seg]); pz = pchip([(k[0], k[1][2]) for k in seg])
    pl = pchip([(k[0], k[3]) for k in seg])
    for f in range(f0, f1 + 1):
        CAM.location = (px(f), py(f), pz(f)); CAM.keyframe_insert("location", frame=f)
        CAMD.lens = pl(f); CAMD.keyframe_insert("lens", frame=f)
        CAMD.dof.aperture_fstop = 4.0 if pl(f) >= 38 else 8.0; CAMD.dof.keyframe_insert("aperture_fstop", frame=f)
    # aim: blend between consecutive key targets, each evaluated at the current frame
    for f in list(range(f0, f1 + 1, 2)) + [f1]:
        i = max(j for j in range(len(seg)) if seg[j][0] <= f)
        if i == len(seg) - 1: t = seg[i][2]
        else:
            a, b = seg[i], seg[i + 1]; u = smooth((f - a[0]) / max(1, b[0] - a[0]))
            fs(f); t = MIX(a[2], b[2], u)
        fs(f); TGT.location = t(f); TGT.keyframe_insert("location", frame=f)
set_interp(CAM, 'LINEAR', "location"); set_interp(CAMD, 'LINEAR')
for fc in iter_fcurves(TGT.animation_data.action):
    for kp in fc.keyframe_points:
        if int(kp.co.x) + 1 in CUTS or int(kp.co.x) in CUTS: kp.interpolation = 'CONSTANT'
        else: kp.interpolation = 'LINEAR'
for fc in iter_fcurves(CAM.animation_data.action):
    for kp in fc.keyframe_points:
        if int(kp.co.x) + 1 in CUTS: kp.interpolation = 'CONSTANT'

# ---- the white flashes: an emissive card just in front of the lens (camera rays only)
bpy.ops.mesh.primitive_plane_add(size=1); FLASH = bpy.context.active_object; FLASH.name = "FlashCard"
FLASH.parent = CAM; FLASH.location = (0, 0, -0.05); FLASH.scale = (0.2, 0.2, 1)
fm = bpy.data.materials.new("M_Flash"); fm.use_nodes = True; nt = fm.node_tree; nt.nodes.remove(nt.nodes["Principled BSDF"])
em = nt.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1.0, 0.97, 0.9, 1); em.inputs["Strength"].default_value = 6.0
tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader"); mx.name = "FLASHMIX"
nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
FLASH.data.materials.append(fm)
FLASH.visible_diffuse = FLASH.visible_glossy = FLASH.visible_shadow = FLASH.visible_transmission = False
fi = mx.inputs["Fac"]
fi.default_value = 0.0; fi.keyframe_insert("default_value", frame=1)
for T in CUTS:
    for f, v in ((T - 9, 0.0), (T - 3, 1.0), (T + 2, 1.0), (T + 10, 0.0)):
        fi.default_value = v; fi.keyframe_insert("default_value", frame=f)

# ---- a soft face key that rides with the camera on the night beats (keeps faces readable)
FK.parent = CAM; FK.location = (0.35, 0.25, 0.1); FK.rotation_euler = (0, 0, 0)
for f, e in ((1, 7.0), (T1, 6.0), (WF(28) + 40, 4.0), (WF(33), 0.0), (WF(52), 0.0), (WF(54), 9.0), (WF(57), 9.0), (WF(59), 11.0),
             (WF(69), 9.0), (WF(70), 4.0), (WF(72) + 20, 6.0), (T2, 0.0)):
    FK.data.energy = e; FK.data.keyframe_insert("energy", frame=f)
# round 3: a warmer key on the faces in the close-ups (B4/B5), cooler-neutral at night
for f, c in ((1, (1.0, 0.92, 0.85)), (WF(33), (1.0, 0.92, 0.85)), (WF(52), (1.0, 0.78, 0.60)), (WF(70), (1.0, 0.78, 0.60)), (WF(72), (1.0, 0.92, 0.85))):
    FK.data.color = c; FK.data.keyframe_insert("color", frame=f)

# ---- falling snow follows the camera; on in the night / winter beats only
SE = O["SnowEmitter"]
for f in range(1, END + 1, 30):
    fs(f); c = CAM.matrix_world.translation
    SE.location = (c.x, c.y + 2.0, 6.0); SE.keyframe_insert("location", frame=f)
for f, on in ((1, True), (WF(33), False), (WF(72) - 30, True), (T2, False)):
    vis(SE, f, on)
print("CAMERA_OK")
