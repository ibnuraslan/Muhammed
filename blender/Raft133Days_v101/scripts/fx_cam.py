# exec'd by 03_anim.py after the bake: ship + torpedo + fireball, rescue boat, sun time-lapse, day counter, camera.
FX = bpy.data.collections.new("FX"); sc.collection.children.link(FX)
# ---------- cargo ship broadside on the horizon (flashback), torpedo wake, fireball, sinking ----------
SHIP_C = Vector((430.0, 25.0, 0.0))
ship.location = SHIP_C; ship.rotation_euler = (0, 0, R(90)); ship.keyframe_insert("location", frame=2392); ship.keyframe_insert("rotation_euler", frame=2392)
ship.keyframe_insert("location", frame=2515); ship.keyframe_insert("rotation_euler", frame=2515)
ship.location = SHIP_C + Vector((0, 0, -9)); ship.rotation_euler = (R(-9), R(4), R(90)); ship.keyframe_insert("location", frame=2640); ship.keyframe_insert("rotation_euler", frame=2640)
ship.location = SHIP_C + Vector((0, 0, -45)); ship.rotation_euler = (R(-16), R(6), R(90)); ship.keyframe_insert("location", frame=2745); ship.keyframe_insert("rotation_euler", frame=2745)
# wake: a foam streak drawn across the water toward the hull
foam = mat_simple("Foam", (1, 1, 1, 1), rough=0.6, emit=((1, 1, 1, 1), 0.6))
wake = make_poly_curve("TorpedoWake", 2, 0.0, foam, FX)
wake.data.bevel_depth = 0; wake.data.extrude = 0; wake.data.bevel_mode = 'ROUND'
wake.data.bevel_depth = 0.9; wake.data.splines[0].points[0].co = (*(SHIP_C + Vector((-150, -260, 0.1))), 1)
W0 = SHIP_C + Vector((-150, -260, 0.1)); W1 = SHIP_C + Vector((-6, -6, 0.1))
for f, t in ((2392, 0.0), (2425, 0.02), (2503, 1.0)):
    p = W0.lerp(W1, t); wake.data.splines[0].points[1].co = (*p, 1); wake.data.splines[0].points[1].keyframe_insert("co", frame=f)
wake.scale = (1, 1, 0.02)
hide_key(wake, 1, True); hide_key(wake, 2420, False); hide_key(wake, 2560, True)
# fireball: emissive noise spheres + an orange light
fm = bpy.data.materials.new("Fireball"); fm.use_nodes = True; N = fm.node_tree.nodes; Lk = fm.node_tree.links
N.remove(N["Principled BSDF"]); em = N.new("ShaderNodeEmission"); nz = N.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = 2.5; nz.inputs["Detail"].default_value = 8
cr = N.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (0.9, 0.04, 0.0, 1); cr.color_ramp.elements[1].color = (1.0, 0.35, 0.02, 1)
Lk.new(nz.outputs["Fac"], cr.inputs[0]); Lk.new(cr.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.4
Lk.new(em.outputs[0], N["Material Output"].inputs[0])
balls = []
for i, off in enumerate([(0, 0, 8), (-10, 3, 14), (9, -2, 12), (2, 2, 24), (-4, -3, 30)]):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1)
    b = bpy.context.object; b.name = f"Fireball{i}"
    for c in b.users_collection: c.objects.unlink(b)
    FX.objects.link(b); b.data.materials.append(fm)
    d = b.modifiers.new("d", 'DISPLACE'); tx = bpy.data.textures.new(f"fb{i}", 'CLOUDS'); tx.noise_scale = 0.5; d.texture = tx; d.strength = 0.9
    c = SHIP_C + Vector(off)
    for f, s_ in ((2502, 0.01), (2510 + i * 3, 12 + i * 2), (2560 + i * 5, 17 + i * 2), (2600 + i * 4, 0.01)):
        b.location = c + Vector((0, 0, (f - 2502) * 0.08)); b.scale = (s_, s_, s_ * 0.85)
        b.keyframe_insert("location", frame=f); b.keyframe_insert("scale", frame=f)
    hide_key(b, 1, True); hide_key(b, 2502, False); hide_key(b, 2601, True)
fl = bpy.data.objects.new("FireLight", bpy.data.lights.new("FireLight", 'POINT')); FX.objects.link(fl)
fl.location = SHIP_C + Vector((-20, 0, 15)); fl.data.color = (1.0, 0.55, 0.2); fl.data.shadow_soft_size = 10
for f, e in ((2500, 0), (2506, 6.0e6), (2560, 3.0e6), (2600, 0)):
    fl.data.energy = e; fl.data.keyframe_insert("energy", frame=f)

# ---------- rescue boat: bow slides in over the raft ----------
boat_rot = R(180)   # model's bow points -X after this (towards the raft from +X)
for f, x in ((3230, 16.0), (3305, 5.75), (3330, 5.50), (3450, 5.45)):
    boat.location = (x, -0.05, -0.70); boat.rotation_euler = (0, 0, boat_rot)
    boat.keyframe_insert("location", frame=f); boat.keyframe_insert("rotation_euler", frame=f)

# ---------- sun: spins during the time-lapse (stays high: never night) ----------
sun = bpy.data.objects["Sun"]
sun.rotation_euler = (R(38), 0, R(125)); sun.keyframe_insert("rotation_euler", frame=1); sun.keyframe_insert("rotation_euler", frame=2034)
# B7-B8: the cameras look toward +X/+Y, so swap the key to the camera side (jump hidden in the fast camera move)
sun.rotation_euler = (R(40), 0, R(-35)); sun.keyframe_insert("rotation_euler", frame=2035); sun.keyframe_insert("rotation_euler", frame=TL0 - 1)
sun.rotation_euler = (R(38), 0, R(125)); sun.keyframe_insert("rotation_euler", frame=TL0)
sun.rotation_euler = (R(42), 0, R(-35 + 360 * 7)); sun.keyframe_insert("rotation_euler", frame=TL1)   # rescue: key from the camera side
sun.rotation_euler = (R(38), 0, R(-35 + 360 * 7)); sun.keyframe_insert("rotation_euler", frame=TL1 + 1)
for cb in sun.animation_data.action.layers[0].strips[0].channelbags:
    for fc in cb.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT' if int(round(kp.co.x)) in (2034, TL0 - 1) else 'LINEAR'

# ---------- camera (one continuous move) ----------
cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.sensor_width = 36; cam.data.clip_start = 0.02; cam.data.clip_end = 3000
tgt = bpy.data.objects.new("CamTarget", None); sc.collection.objects.link(tgt)
tr = cam.constraints.new('TRACK_TO'); tr.target = tgt; tr.track_axis = 'TRACK_NEGATIVE_Z'; tr.up_axis = 'UP_Y'
H = lambda x, y, z: Vector((x, y, z))
def FIN(f):
    a = (f - 1500) / 240 * 2.2 * math.pi + 1.0
    return Vector((1.0 + 3.4 * math.cos(a), 3.4 * math.sin(a), -0.05))
CAMK = [  # frame, camera loc, target, lens
 (1,    H(0.98, -0.34, 1.42), H(0.44, -0.08, 0.84), 36),
 (150,  H(0.92, -0.32, 1.38), H(0.44, -0.10, 0.86), 38),
 (230,  H(1.00, -0.42, 1.34), H(0.45, -0.16, 0.92), 36),
 (330,  H(1.10, -0.55, 1.32), H(0.47, -0.22, 0.96), 34),
 (372,  H(1.25, -1.40, 1.60), H(0.35, -0.05, 0.85), 30),
 (400,  H(0.30, -1.45, 1.80), H(0.90, -0.05, 0.60), 29),
 (420,  H(-0.35, -1.15, 1.75), H(1.20, -0.10, 0.50), 28),
 (545,  H(-0.30, -1.10, 1.70), H(0.60, -0.05, 0.55), 28),
 (578,  H(0.90, -1.70, 1.50), H(0.60, -0.05, 0.40), 28),
 (612,  H(1.60, -1.15, 1.05), H(0.95, -0.05, 0.15), 32),
 (660,  H(1.50, -0.70, 0.70), H(1.30, -0.02, -0.70), 34),
 (700,  H(1.65, -0.85, 0.80), H(1.45, 0.05, -0.75), 30),
 (760,  H(1.70, -1.05, 1.00), H(1.15, -0.02, -0.20), 26),
 (830,  H(1.40, -1.30, 1.25), H(0.45, 0.00, 0.30), 28),
 (960,  H(1.35, -0.85, 0.85), H(0.42, 0.00, 0.35), 30),
 (1060, H(1.95, 0.05, D + 0.55), H(0.80, 0.0, D + 1.30), 26),
 (1300, H(1.90, 0.15, D + 0.50), H(0.80, 0.08, D + 1.38), 26),
 (1470, H(1.88, 0.10, D + 0.50), H(0.80, 0.05, D + 1.25), 26),
 (1500, H(1.88, 0.10, D + 0.55), FIN(1500), 26),
 (1540, H(1.70, 0.60, 1.00), FIN(1540), 36),
 (1590, H(1.40, 1.30, 1.60), FIN(1590), 34),
 (1630, H(0.60, 1.75, 2.10), H(1.6, -0.2, 0.2), 30),
 (1660, H(-1.0, 1.4, 2.1), H(1.6, -0.2, 0.2), 28),
 (1860, H(-0.6, 1.1, 1.8), H(1.4, -0.1, 0.2), 28),
 (1895, H(1.20, 1.60, 1.40), H(0.9, -0.1, 0.4), 28),
 (1935, H(2.75, -0.30, D + 0.40), H(0.30, 0.0, D + 0.60), 26),
 (2010, H(2.70, -0.32, D + 0.42), H(0.30, 0.0, D + 0.62), 26),
 (2070, H(-0.55, -2.25, D + 0.70), H(0.38, 0.0, D + 0.70), 26),
 (2250, H(-0.50, -2.20, D + 0.75), H(0.38, 0.0, D + 0.72), 26),
 (2330, H(0.20, -1.40, 1.50), H(0.20, 0.0, 1.25), 30),
 (2372, H(0.30, -1.35, 1.62), H(0.50, 0.0, 2.00), 30),
 (2386, H(0.20, -1.30, 1.70), H(1.5, -1.0, 9.0), 30),
 (2392, H(-0.20, -1.00, 1.60), H(1.5, -0.6, 9.5), 30),
 (2400, H(-1.30, 0.22, 1.12), H(430.0, 25.0, 18.0), 35),
 (2600, H(-1.00, 0.18, 1.05), H(430.0, 25.0, 10.0), 48),
 (2650, H(-1.05, 0.15, 2.30), H(0.20, 0.0, 0.25), 35),
 (2700, H(-0.25, -0.35, 4.30), H(0.15, 0.02, 0.0), 35),
 (2749, H(0.10, -0.75, 5.6), H(0.15, 0.0, 0.0), 35),
]
# B9: slow circle around the top-down view (image rotates), then descend behind Leo for the rescue
for i in range(1, 9):
    f = 2749 + i * 60; a = -math.pi / 2 + i * (math.pi / 2) / 8
    CAMK.append((min(f, 3230), H(0.15 + 0.75 * math.cos(a), 0.75 * math.sin(a), 5.6 - i * 0.1), H(0.15, 0.0, 0.0), 35))
CAMK += [
 (3262, H(-0.50, -1.45, 2.60), H(0.6, -0.05, 1.0), 30),
 (3290, H(-0.70, -1.05, 1.20), H(1.2, -0.05, 1.55), 28),
 (3360, H(-0.55, -1.15, 1.20), H(0.95, -0.10, 1.65), 28),
 (3400, H(-0.35, -1.05, 1.05), H(0.05, -0.42, D + 0.05), 30),
 (3450, H(-0.25, -0.85, 0.72), H(0.05, -0.42, D + 0.02), 34),
]
for f, c, t, lens in CAMK:
    cam.location = c; tgt.location = t; cam.data.lens = lens
    cam.keyframe_insert("location", frame=f); tgt.keyframe_insert("location", frame=f); cam.data.keyframe_insert("lens", frame=f)
for o in (cam, tgt, cam.data):
    for cb in o.animation_data.action.layers[0].strips[0].channelbags:
        for fc in cb.fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'; kp.handle_left_type = kp.handle_right_type = 'AUTO_CLAMPED'
cam.data.dof.use_dof = False

# ---------- Adam on the bow: kneels in the bow, leans over and clasps Leo's raised hand ----------
arig = bpy.data.objects["AdamRig"]; actl = setup_controls(arig, "Adam")
MEET = Vector((1.12, -0.10, D + 1.58))
def adam_base(f):
    bx = boat.matrix_world.translation.x
    return Matrix.Translation((bx - 3.52, -0.08, 0.55)) @ Matrix.Rotation(R(-90), 4, 'Z')
for f in (3229, 3290, 3318, 3335, 3352, 3450):
    sc.frame_set(f); AB = adam_base(f)
    key_obj(arig, f, AB @ Matrix.Translation((0, 0, -0.39)))
    for s_, k in (("L", 1), ("R", -1)):
        key_obj(actl["foot" + s_], f, AB @ frame_from((k * 0.13, 0.45, 0.09), (0, 1, -0.15), (0, 0, 1)))
        key_obj(actl["knee" + s_], f, AB @ Matrix.Translation((k * 0.15, -0.8, 0.3)))
        key_obj(actl["elbow" + s_], f, AB @ Matrix.Translation((k * 0.45, 0.45, 0.4)))
    m = AB.inverted() @ MEET
    reach = f >= 3335
    if reach:
        key_obj(actl["handR"], f, AB @ frame_from((m.x - 0.03, m.y + 0.07, m.z + 0.03), (0.15, -0.7, -0.7), (0.95, 0, 0.2)))
    else:
        key_obj(actl["handR"], f, AB @ frame_from((-0.20, -0.30, 0.75), (0, -0.4, -0.9), (0.95, 0, 0)))
    key_obj(actl["handL"], f, AB @ frame_from((0.22, -0.32, 0.62), (0, -0.3, -0.95), (-1, 0, 0)))
    key_curl(arig, "R", f, 0.85 if f >= 3352 else 0.3, 0.6 if f >= 3352 else 0.2); key_curl(arig, "L", f, 0.6, 0.4)
    for n_, w in (("spine05", .3), ("spine04", .25), ("spine03", .2), ("spine02", .15), ("spine01", .1)):
        key_bone_rot(arig, n_, f, (78 * w * (1.0 if reach else 0.45), 0, 0))
    key_bone_rot(arig, "neck01", f, (-28 if reach else 5, 0, 0)); key_bone_rot(arig, "head", f, (-22 if reach else 5, 0, 0))
hide_key(arig, 1, True); hide_key(arig, 3229, False)
# clasp: both right hands meet midway between the two right shoulders (measured, not guessed)
for f in (3335, 3352, 3450):
    sc.frame_set(f)
    la = bone_w(rig, "upperarm01.R"); aa = bone_w(arig, "upperarm01.R"); mid = (la + aa) * 0.5
    print("CLASP", f, "shoulder gap", round((la - aa).length, 3))
    dL = (aa - la).normalized(); dA = -dL
    key_obj(ctl["handR"], f, frame_from(mid - dL * 0.06 + Vector((0, -0.018, 0)), dL, Vector((0, 1, 0))))
    key_obj(actl["handR"], f, frame_from(mid - dA * 0.06 + Vector((0, 0.018, 0)), dA, Vector((0, -1, 0))))
    key_curl(rig, "R", f, 0.6 if f >= 3352 else 0.3, 0.6 if f >= 3352 else 0.3); key_curl(arig, "R", f, 0.6 if f >= 3352 else 0.3, 0.6 if f >= 3352 else 0.3)

# ---------- DAY counter (GN text, keyed integer input = retime-safe), upper third of frame ----------
ng = bpy.data.node_groups.new("DayCounter", 'GeometryNodeTree')
ng.interface.new_socket("Geometry", in_out='OUTPUT', socket_type='NodeSocketGeometry')
sk = ng.interface.new_socket("Day", in_out='INPUT', socket_type='NodeSocketInt'); sk.default_value = 1
Nn = ng.nodes; Ln = ng.links
gi = Nn.new("NodeGroupInput"); go = Nn.new("NodeGroupOutput")
dayn = Nn.new("FunctionNodeInputInt"); dayn.name = "DayValue"; dayn.integer = 1
v2s = Nn.new("FunctionNodeValueToString"); Ln.new(dayn.outputs[0], v2s.inputs[0])
pre = Nn.new("FunctionNodeInputString"); pre.string = "DAY "
js = Nn.new("GeometryNodeStringJoin"); Ln.new(v2s.outputs[0], js.inputs["Strings"]); Ln.new(pre.outputs[0], js.inputs["Strings"])
s2c = Nn.new("GeometryNodeStringToCurves")
for nm_, vv in (("Align X", 'Center'), ("Align Y", 'Middle')):
    try: s2c.inputs[nm_].default_value = vv
    except Exception as e: print('ALIGN', e)
s2c.inputs["Size"].default_value = 0.085
Ln.new(js.outputs[0], s2c.inputs["String"])
ri = Nn.new("GeometryNodeRealizeInstances"); Ln.new(s2c.outputs["Curve Instances"], ri.inputs[0])
fc_ = Nn.new("GeometryNodeFillCurve"); Ln.new(ri.outputs[0], fc_.inputs[0])
ex = Nn.new("GeometryNodeExtrudeMesh"); ex.mode = 'FACES'; ex.inputs["Offset Scale"].default_value = 0.008; Ln.new(fc_.outputs[0], ex.inputs[0])
tm = mat_simple("DayText", (1.0, 0.82, 0.2, 1), rough=0.3, emit=((1.0, 0.9, 0.55, 1), 6.0))
smat = Nn.new("GeometryNodeSetMaterial"); smat.inputs["Material"].default_value = tm; Ln.new(ex.outputs[0], smat.inputs[0])
# dark outline plate: the same glyphs, slightly fattened, behind
ol = Nn.new("GeometryNodeCurveToMesh"); prof = Nn.new("GeometryNodeCurvePrimitiveCircle"); prof.inputs["Radius"].default_value = 0.0035
Ln.new(ri.outputs[0], ol.inputs["Curve"]); Ln.new(prof.outputs["Curve"], ol.inputs["Profile Curve"])
om = mat_simple("DayOutline", (0.02, 0.05, 0.08, 1), rough=0.6)
smo = Nn.new("GeometryNodeSetMaterial"); smo.inputs["Material"].default_value = om; Ln.new(ol.outputs[0], smo.inputs[0])
jg = Nn.new("GeometryNodeJoinGeometry"); Ln.new(smat.outputs[0], jg.inputs[0]); Ln.new(smo.outputs[0], jg.inputs[0])
Ln.new(jg.outputs[0], go.inputs[0])
dme = bpy.data.meshes.new("DayCounter"); day = bpy.data.objects.new("DayCounter", dme); FX.objects.link(day)
gm = day.modifiers.new("Counter", 'NODES'); gm.node_group = ng
day.parent = cam; day.location = (0, 0.36, -1.0); day.rotation_euler = (0, 0, 0)
day.visible_shadow = False
for f, v in ((1, 1), (TL0, 1), (TL1, 133), (3450, 133)):
    dayn.integer = v; dayn.keyframe_insert("integer", frame=f)
for cb in ng.animation_data.action.layers[0].strips[0].channelbags:
    for fc in cb.fcurves:
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
hide_key(day, 1, True); hide_key(day, TL0, False); hide_key(day, 3255, True)

# smoke: dark grey puffs rising after the blast (no simulation)
sm = mat_simple("Smoke", (0.08, 0.08, 0.09, 1), rough=1.0, spec=0.0)
for i in range(0):   # smoke removed: it read as a black ball in the sky
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1)
    b = bpy.context.object; b.name = f"Smoke{i}"
    for c in b.users_collection: c.objects.unlink(b)
    FX.objects.link(b); b.data.materials.append(sm)
    d = b.modifiers.new("d", 'DISPLACE'); tx = bpy.data.textures.new(f"sm{i}", 'CLOUDS'); tx.noise_scale = 0.6; d.texture = tx; d.strength = 1.2
    c0 = SHIP_C + Vector((-6 + 3 * i, 1, 14 + 5 * i))
    for f, s_, dz in ((2512 + 4 * i, 0.01, 0), (2540 + 4 * i, 10 + 2 * i, 10), (2700, 18 + 2 * i, 45)):
        b.location = c0 + Vector((0, 0, dz)); b.scale = (s_, s_, s_)
        b.keyframe_insert("location", frame=f); b.keyframe_insert("scale", frame=f)
    hide_key(b, 1, True); hide_key(b, 2512 + 4 * i, False); hide_key(b, 2749, True)

# ---------- soft key on the hands for the opening ECU (he shades his own hands; never open dark) ----------
hk = bpy.data.objects.new("HandKey", bpy.data.lights.new("HandKey", 'AREA')); sc.collection.objects.link(hk)
hk.data.shape = 'DISK'; hk.data.size = 1.2; hk.data.color = (1.0, 0.93, 0.85)
hk.location = (1.25, -0.55, 1.55)
hk.rotation_euler = (Vector((0.45, -0.10, 0.85)) - hk.location).to_track_quat('-Z', 'Y').to_euler()
for f, e in ((1, 55.0), (300, 55.0), (372, 0.0)):
    hk.data.energy = e; hk.data.keyframe_insert("energy", frame=f)
hk.visible_glossy = True
