# WorldWalker v001: quality-bar polish (exec'd after 04_camera.py; shares the namespace).
exec(open(HERE + "/lib_build.py").read())
# Camera-relative key + rim light, DOF with keyed focus on the look-at target, motion blur, the slam debris,
# the floe-edge break and splash, the swim splashes and underwater light shafts.
import random as _r
# ---- lights: a warm key from camera-left/above and a strong cool rim from behind the subject, keyed every 4 frames
SUN.parent = None
rim_d = bpy.data.lights.new("Rim", 'SUN'); rim_d.energy = 5.5; rim_d.color = (0.75, 0.88, 1.0); rim_d.angle = math.radians(2)
RIM = bpy.data.objects.new("Rim", rim_d); sc.collection.objects.link(RIM)
SUN.data.energy = 4.0; SUN.data.color = (1.0, 0.93, 0.80)
def aim_light(obj, f, d):
    """sun pointing along world direction d"""
    d = Vector(d).normalized(); q = Vector((0, 0, -1)).rotation_difference(d)
    obj.rotation_mode = 'QUATERNION'
    if obj.rotation_quaternion.dot(q) < 0: q = -q
    obj.rotation_quaternion = q; obj.keyframe_insert("rotation_quaternion", frame=f)
for f in range(1, END + 1, 4):
    fs(f); Mc = CAM.matrix_world
    fwd = -(Mc.to_3x3() @ Vector((0, 0, 1))).normalized(); rt = (Mc.to_3x3() @ Vector((1, 0, 0))).normalized()
    up = Vector((0, 0, 1))
    # far views (globe): light from the camera side so the visible hemisphere is lit
    alt = (Mc.translation - WORLD.matrix_world.translation).length - R
    key_dir = (fwd * 0.55 + rt * 0.55 - up * 0.75)
    # the B5 time-lapse: the sun sweeps round twice
    if TL0 <= f <= TL1:
        a_ = 4 * math.pi * (f - TL0) / (TL1 - TL0)
        key_dir = Vector((math.cos(a_), math.sin(a_), -0.9))
    aim_light(SUN, f, key_dir)
    aim_light(RIM, f, (-fwd * 0.9 - up * 0.45 + rt * 0.15))
for o in (SUN, RIM): set_interp(o, 'LINEAR')
# night-ish dip of the sky during the time-lapse (stays readable)
sky = sc.world.node_tree.nodes["SkyBG"]
TLL_ = TL1 - TL0   # r3: keys as fractions so they stay inside the (shorter) time-lapse
for f, s_ in ((0, 1.0), (TL0, 1.0), (TL0 + int(0.25 * TLL_), 0.45), (TL0 + int(0.5 * TLL_), 1.0), (TL0 + int(0.75 * TLL_), 0.45), (TL1, 1.0)):
    sky.inputs["Strength"].default_value = s_; sky.inputs["Strength"].keyframe_insert("default_value", frame=f)
# ---- DOF: focus on the look-at target every frame; shallow on macros, moderate elsewhere
cd = CAM.data; cd.dof.use_dof = True
for f in range(1, END + 1, 2):
    P_ = nvec(F_lat(f), F_lon(f)) * F_rad(f); T_ = Vector([F_t[i](f) for i in range(3)])
    dist = (P_ - T_).length
    cd.dof.focus_distance = max(0.1, dist); cd.dof.keyframe_insert("focus_distance", frame=f)
    cd.dof.aperture_fstop = 2.8 if dist < 1.4 else (4.0 if dist < 4.0 else 16.0)
    if S0 - 30 <= f <= S_END: cd.dof.aperture_fstop = max(cd.dof.aperture_fstop, 8.0)   # the swimmer's face and goggles stay sharp
    cd.dof.keyframe_insert("aperture_fstop", frame=f)
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.3
# ---- B1 slam: pebbles and grit kicked out of the impact
m_peb = bpy.data.materials.get("M_Rock")
for k in range(18):
    rnd = _r.Random(500 + k)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rnd.uniform(0.008, 0.022)); pb_ = bpy.context.active_object; pb_.name = "Pebble_%02d" % k
    pb_.data.materials.append(m_peb); pb_.parent = WORLD
    ang = rnd.uniform(0, 2 * math.pi); v0 = Vector((math.cos(ang) * rnd.uniform(0.6, 1.6), math.sin(ang) * rnd.uniform(0.6, 1.6), rnd.uniform(1.2, 2.6)))
    p0 = Vector((0.10, -0.05, 0.02))
    for df in range(0, 40, 2):
        t = df / 60.0; p = p0 + v0 * t + Vector((0, 0, -9.8 * t * t / 2))
        gz = 0.012
        if p.z < gz: p.z = gz
        pb_.matrix_basis = FR["CHILE"] @ Matrix.Translation((p.x, p.y, drop(p.x, p.y) + p.z)); pb_.keyframe_insert("location", frame=F1["stomp"] + df)
    vis(pb_, 0, False); vis(pb_, F1["stomp"], True); vis(pb_, F1["stomp"] + 90, False)
# ---- B3: the floe edge cracks off under his take-off and splashes; spray as he lands
m_spray = mat("M_Spray", (0.92, 0.97, 1.0), rough=0.1); m_spray.node_tree.nodes["Principled BSDF"].inputs["Transmission Weight"].default_value = 0.6
def spray(site, origin, f0, n, seed, speed=(0.8, 2.2), up=(1.5, 3.0), life=40, size=0.02):
    for k in range(n):
        rnd = _r.Random(seed * 100 + k)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=size * rnd.uniform(0.6, 1.4)); d_ = bpy.context.active_object
        d_.name = "Spray_%d_%02d" % (seed, k); d_.data.materials.append(m_spray); d_.parent = WORLD
        ang = rnd.uniform(0, 2 * math.pi); sp = rnd.uniform(*speed)
        v0 = Vector((math.cos(ang) * sp, math.sin(ang) * sp, rnd.uniform(*up))); p0 = Vector(origin)
        for df in range(0, life + 1, 2):
            t = df / 60.0; p = p0 + v0 * t + Vector((0, 0, -4.9 * t * t))
            d_.matrix_basis = FR[site] @ Matrix.Translation(p) @ Matrix.Scale(max(0.2, 1 - t), 4)
            d_.keyframe_insert("location", frame=f0 + df); d_.keyframe_insert("scale", frame=f0 + df)
        vis(d_, 0, False); vis(d_, f0, True); vis(d_, f0 + life, False)
bpy.ops.mesh.primitive_cube_add(size=1); CH = bpy.context.active_object; CH.name = "FloeChunk"; CH.scale = (0.7, 0.35, 0.36)
bpy.ops.object.transform_apply(scale=True); CH.data.materials.append(bpy.data.materials["M_Ice"])
bv_ = CH.modifiers.new("b", 'BEVEL'); bv_.width = 0.04; bv_.segments = 2; CH.parent = WORLD
for df, (dy, dz, ang) in ((0, (0, 0, 0)), (6, (0.05, -0.08, 8)), (14, (0.12, -0.30, 18)), (24, (0.16, -0.45, 24)), (60, (0.18, -0.50, 22))):
    CH.matrix_basis = FR["BERING"] @ Matrix.Translation((0.0, -4.05 + dy, sc["FLOE_TOP"] - 0.18 + dz)) @ Matrix.Rotation(math.radians(ang), 4, 'X')
    CH.keyframe_insert("location", frame=TAKEOFF + df); CH.keyframe_insert("rotation_euler", frame=TAKEOFF + df)
spray("BERING", (0.0, -3.6, 0.02), TAKEOFF + 12, 26, 3, speed=(0.4, 1.6), up=(1.2, 2.4))
spray("BERING", (0.0, y_land, 0.04), LAND, 14, 4, speed=(0.6, 1.4), up=(0.6, 1.2), size=0.025)   # snow puff on the landing
# ---- B7: a splash at every hand entry; light shafts under the water
for s in "LR":
    k = 0
    while True:
        f_e = S0 + int(PER * (k + (0.0 if s == "R" else 0.5)))
        if f_e > S_END - 10: break
        if f_e > S0 + 4:
            sx = 1 if s == "R" else -1
            spray("CASPIAN", (sx * 0.15, sy(f_e) + 0.75, 0.02), f_e, 7, 700 + k * 2 + (s == "L"), speed=(0.2, 0.8), up=(0.8, 1.6), life=26, size=0.018)
        k += 1
m_shaft = bpy.data.materials.new("M_Shaft"); nt_ = m_shaft.node_tree if m_shaft.use_nodes else None
m_shaft.use_nodes = True; nt_ = m_shaft.node_tree
for n_ in list(nt_.nodes):
    if n_.type != 'OUTPUT_MATERIAL': nt_.nodes.remove(n_)
em_ = nt_.nodes.new("ShaderNodeEmission"); em_.inputs["Color"].default_value = (0.55, 0.9, 1.0, 1); em_.inputs["Strength"].default_value = 0.9
tr_ = nt_.nodes.new("ShaderNodeBsdfTransparent"); ad_ = nt_.nodes.new("ShaderNodeAddShader")
em_.inputs["Strength"].default_value = 0.18
gz_ = nt_.nodes.new("ShaderNodeTexCoord"); sz_ = nt_.nodes.new("ShaderNodeSeparateXYZ"); nt_.links.new(gz_.outputs["Generated"], sz_.inputs[0])
mz_ = nt_.nodes.new("ShaderNodeMath"); mz_.operation = 'MULTIPLY'; mz_.inputs[1].default_value = 0.35; nt_.links.new(sz_.outputs[2], mz_.inputs[0]); nt_.links.new(mz_.outputs[0], em_.inputs["Strength"])
nt_.links.new(tr_.outputs[0], ad_.inputs[0]); nt_.links.new(em_.outputs[0], ad_.inputs[1])
nt_.links.new(ad_.outputs[0], nt_.nodes["Material Output"].inputs["Surface"])
m_shaft.blend_method = 'BLEND' if hasattr(m_shaft, "blend_method") else None
for k in range(0):
    rnd = _r.Random(900 + k)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=rnd.uniform(0.25, 0.45), radius2=0.08, depth=2.8, end_fill_type='NOTHING')
    sh_ = bpy.context.active_object; sh_.name = "Shaft_%d" % k; sh_.data.materials.append(m_shaft)
    sh_.visible_shadow = False; sh_.visible_diffuse = False; sh_.visible_glossy = False
    x = rnd.uniform(-1.2, 1.6); y = rnd.uniform(-2.0, 3.0)
    sh_.matrix_world = FR["CASPIAN"] @ Matrix.Translation((x, y, -1.95)) @ Matrix.Rotation(math.radians(rnd.uniform(-12, 12)), 4, 'X') @ Matrix.Rotation(math.radians(rnd.uniform(-8, 18)), 4, 'Y')
    P(sh_) if False else None
    mw = sh_.matrix_world.copy(); sh_.parent = WORLD; sh_.matrix_parent_inverse = Matrix.Identity(4); sh_.matrix_basis = mw
    vis(sh_, 0, False); vis(sh_, S0 - 30, True); vis(sh_, S_END, False)
log("polish done")

# site grounds read as stickers from orbit: hidden while the camera is far (> 35 m up), with the WORLD swing hiding the switch
far_objs = [o for o in bpy.data.objects if o.name.startswith(("Ground_", "Sea_Bering", "Sea_Caspian", "Basin"))]
near_objs = [bpy.data.objects["HolePatch"]]
prev_far = None
CASP = [o for o in far_objs if o.name.startswith(("Sea_Caspian", "Basin"))]
SWIMSET = [bpy.data.objects[n] for n in ("SupportBoat", "Logo_Boat", "Goggle.L", "Goggle.R", "GoggleBridge")] + [bpy.data.objects["WalkS"]] + list(bpy.data.objects["WalkS"].children)
far_objs = [o for o in far_objs if o not in CASP]
prev_c = None
prev_s = None
for f in range(S0, S_END):
    fs_ = (F_rad(f) - R) > 26.0
    if fs_ != prev_s:
        for o in SWIMSET: vis(o, f, not fs_)
        prev_s = fs_
for f in range(1, END + 1):
    fc = (F_rad(f) - R) > 40.0
    if fc != prev_c:
        for o in CASP: vis(o, f, not fc)
        for o in near_objs: vis(o, f, fc)
        prev_c = fc
for f in range(1, END + 1):
    far = (F_rad(f) - R) > 35.0
    if far != prev_far:
        for o in far_objs: vis(o, f, not far)
        prev_far = far
