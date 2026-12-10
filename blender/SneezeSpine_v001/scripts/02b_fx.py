# SneezeSpine v001 stage B part 2 (exec'd by 02_animate.py): effects, props and set animation, all driven by keyed values
# (never Scene Time), so they follow a VO retime of the beat frames.
HL0 = X5 - 88          # the hallucination: about 1.5 s, smooth (no strobe)
def to_col(o, c):
    for cc in list(o.users_collection): cc.objects.unlink(o)
    c.objects.link(o)
    return o
def key_val(sock, f, v, attr="default_value"):
    setattr(sock, attr, v); sock.keyframe_insert(attr, frame=f)
def emission_mat(name, colr, strength, alpha_grad=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_MATERIAL': nt.nodes.remove(n)
    e = nt.nodes.new("ShaderNodeEmission"); e.inputs["Color"].default_value = (*colr, 1); e.inputs["Strength"].default_value = strength
    if alpha_grad:
        tc = nt.nodes.new("ShaderNodeTexCoord"); gr = nt.nodes.new("ShaderNodeTexGradient"); gr.gradient_type = 'SPHERICAL'
        tr = nt.nodes.new("ShaderNodeBsdfTransparent"); mx = nt.nodes.new("ShaderNodeMixShader")
        pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 1.6
        nt.links.new(tc.outputs["Object"], gr.inputs["Vector"]); nt.links.new(gr.outputs["Fac"], pw.inputs[0])
        nt.links.new(pw.outputs[0], mx.inputs["Fac"]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    else:
        nt.links.new(e.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    return m, e
def child_of_bone(o, rig, bone, f):
    fs(f); Mw = o.matrix_world.copy()
    c = o.constraints.new('CHILD_OF'); c.target = rig; c.subtarget = bone
    c.inverse_matrix = (rig.matrix_world @ rig.pose.bones[bone].matrix).inverted()
    o.matrix_world = Mw
    return c
def set_hard_switch(objs, frames):
    """no drift before a relocation: the key just before each switch frame holds (constant) and has vector handles"""
    for o in objs:
        ad = o.animation_data
        if not ad or not ad.action: continue
        for fc in iter_fcurves(ad.action):
            kps = fc.keyframe_points
            for sf in frames:
                prev = [k for k in kps if sf - 40 <= k.co.x < sf]
                nxt = [k for k in kps if sf <= k.co.x < sf + 40]
                if not prev or not nxt: continue
                kp = max(prev, key=lambda k: k.co.x); kn = min(nxt, key=lambda k: k.co.x)
                if abs(kp.co.y - kn.co.y) < 1e-4: continue
                kp.interpolation = 'CONSTANT'; kp.handle_left_type = 'VECTOR'; kn.handle_right_type = 'VECTOR'
            fc.update()

# ================================================================== 1. the sneeze spray (slow motion, from the mouth)
fs(1)
eye1 = EYE(NORA, 1); hd1 = Wh(NORA, "head"); fwd1 = eye1 - hd1; fwd1.z = 0; fwd1.normalize()
MOUTH = eye1 - Vector((0, 0, 0.062)) + fwd1 * 0.085      # just in front of the lips (never inside the head)
M_DROP = bpy.data.materials.new("M_Droplet"); M_DROP.use_nodes = True
pd = M_DROP.node_tree.nodes["Principled BSDF"]; pd.inputs["Base Color"].default_value = (0.80, 0.93, 1.0, 1)
pd.inputs["Roughness"].default_value = 0.04; pd.inputs["Coat Weight"].default_value = 1.0; pd.inputs["Transmission Weight"].default_value = 0.55
pd.inputs["Emission Color"].default_value = (0.80, 0.93, 1.0, 1); pd.inputs["Emission Strength"].default_value = 0.9
M_MIST, e_mist = emission_mat("M_SneezeMist", (0.90, 0.96, 1.0), 1.2, alpha_grad=True)
def sim_t(f):
    """slow-motion clock (s): 0.2x until the snap is over, then a speed ramp to 1x by WD['sneeze_end']"""
    a, b = SN + 10, WD["sneeze_end"]
    if f <= a: return (f - 1) / 60 * 0.2
    t_a = (a - 1) / 60 * 0.2
    if f >= b: return t_a + (b - a) / 60 * 0.6 + (f - b) / 60
    u = (f - a) / (b - a); return t_a + (f - a) / 60 * (0.2 + 0.8 * u * 0.5)
C_FX = bpy.data.collections.get("FX") or bpy.data.collections.new("FX")
if C_FX.name not in sc.collection.children: sc.collection.children.link(C_FX)
rr = random.Random(77)
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1.0); dsrc = bpy.context.active_object; dsrc.data.materials.append(M_DROP)
for p in dsrc.data.polygons: p.use_smooth = True
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0); msrc = bpy.context.active_object; msrc.data.materials.append(M_MIST)
for p in msrc.data.polygons: p.use_smooth = True
lf1 = Vector((-fwd1.y, fwd1.x, 0))
def spray(src, n, tb_rng, sp_rng, cone_max, radii, life, prefix):
    for i in range(n):
        o = src.copy(); o.data = src.data; o.name = prefix + "%03d" % i; C_FX.objects.link(o)
        o.visible_shadow = False
        tb = rr.uniform(*tb_rng); sp = rr.uniform(*sp_rng)
        ang = rr.uniform(0, 2 * math.pi); cone = math.radians(rr.uniform(0, cone_max) ** 1.0)
        dirv = (fwd1 * math.cos(cone) + (lf1 * math.cos(ang) + Vector((0, 0, 1)) * math.sin(ang) * 0.75) * math.sin(cone) + Vector((0, 0, -0.10))).normalized()
        rad = rr.choice(radii)
        for f in range(1, X1 - 10, 2):
            t = sim_t(f) - tb
            if t < 0:
                o.location = MOUTH; o.scale = (0.00001,) * 3
            else:
                p = MOUTH + dirv * (0.05 + sp * t * (1 - 0.35 * min(1.0, t / 0.4))) + Vector((0, 0, -1.0 * t * t))
                o.location = p; travel = (p - MOUTH).length
                grow = (1.0 + 2.0 * min(1.0, travel / 0.6)) if prefix == "FX_Mist" else 1.0
                s_ = rad * grow * (1.0 if travel < life else max(0.00001, 1 - (travel - life) / 0.35))
                if prefix == "FX_Mist": s_ *= max(0.00001, min(1.0, (75 - f) / 30.0))
                o.scale = (s_, s_, s_ * (1.0 if prefix == "FX_Mist" else 1.3))
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
        set_interp(o, 'LINEAR')
        vis(o, 1, True); vis(o, X1 - 10, False)
spray(dsrc, 520, (-0.10, 0.05), (1.2, 2.8), 28, (0.0004, 0.0006, 0.0008, 0.0011, 0.0015, 0.002), 0.50, "FX_Drop")
M_VMIST = bpy.data.materials.new("M_MistVolume"); M_VMIST.use_nodes = True; ntv = M_VMIST.node_tree
for n_ in list(ntv.nodes):
    if n_.type != 'OUTPUT_MATERIAL': ntv.nodes.remove(n_)
vs_ = ntv.nodes.new("ShaderNodeVolumePrincipled"); vs_.inputs["Color"].default_value = (0.92, 0.97, 1.0, 1); vs_.inputs["Density"].default_value = 6.0
ntv.links.new(vs_.outputs[0], ntv.nodes["Material Output"].inputs["Volume"])
msrc.data.materials.clear(); msrc.data.materials.append(M_VMIST)
spray(msrc, 10, (-0.08, 0.0), (1.2, 2.0), 14, (0.008, 0.011, 0.014), 0.45, "FX_Mist")
bpy.data.objects.remove(dsrc, do_unlink=True); bpy.data.objects.remove(msrc, do_unlink=True)

# ================================================================== 2. the pain glow on her lower back (through the tee)
SUIT = O["Nora.female_casualsuit01"]
fs(JOLT + 30)
sp4 = Wh(NORA, "spine04"); fwdb = EYE(NORA, JOLT + 30) - Wh(NORA, "head"); fwdb.z = 0; fwdb.normalize()
bv_s = world_bvh(SUIT)
h_ = bv_s.ray_cast(sp4 - fwdb * 0.6 + Vector((0, 0, 0.065)), fwdb, 1.0)
BACKP = h_[0] if h_[0] is not None else sp4 - fwdb * 0.15
bpy.ops.object.empty_add(location=BACKP + fwdb * 0.03); GLOW = bpy.context.active_object; GLOW.name = "FX_BackGlowCentre"
fs(JOLT + 30); bwm = NORA.matrix_world @ NORA.pose.bones["spine04"].matrix
cg = GLOW.constraints.new('CHILD_OF'); cg.target = NORA; cg.subtarget = "spine04"
cg.inverse_matrix = bwm.inverted() @ GLOW.matrix_world.copy(); GLOW.matrix_world = Matrix.Identity(4)
GSTR = None
for m in SUIT.data.materials:
    nt = m.node_tree; pr = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    tc = nt.nodes.new("ShaderNodeTexCoord"); tc.object = GLOW
    ln = nt.nodes.new("ShaderNodeVectorMath"); ln.operation = 'LENGTH'
    mr = nt.nodes.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = 0.0; mr.inputs["From Max"].default_value = 0.17
    mr.inputs["To Min"].default_value = 1.0; mr.inputs["To Max"].default_value = 0.0; mr.clamp = True
    pw = nt.nodes.new("ShaderNodeMath"); pw.operation = 'POWER'; pw.inputs[1].default_value = 2.6
    vv = nt.nodes.new("ShaderNodeValue"); vv.name = "GLOW_STR"; vv.outputs[0].default_value = 0.0
    mu = nt.nodes.new("ShaderNodeMath"); mu.operation = 'MULTIPLY'
    nt.links.new(tc.outputs["Object"], ln.inputs[0]); nt.links.new(ln.outputs["Value"], mr.inputs["Value"])
    nt.links.new(mr.outputs["Result"], pw.inputs[0]); nt.links.new(pw.outputs[0], mu.inputs[0]); nt.links.new(vv.outputs[0], mu.inputs[1])
    nt.links.new(mu.outputs[0], pr.inputs["Emission Strength"]); pr.inputs["Emission Color"].default_value = (1.0, 0.07, 0.02, 1)
    # the glow reads THROUGH the fabric: the emission colour carries the tee's own weave texture (no flat ball)
    if pr.inputs["Base Color"].is_linked:
        src = pr.inputs["Base Color"].links[0].from_socket
        em = nt.nodes.new("ShaderNodeMix"); em.data_type = 'RGBA'; em.blend_type = 'MULTIPLY'; em.inputs["Factor"].default_value = 0.85
        em.inputs["A"].default_value = (1.0, 0.10, 0.04, 1); nt.links.new(src, em.inputs["B"]); nt.links.new(em.outputs["Result"], pr.inputs["Emission Color"])
    GSTR = vv.outputs[0]
# a soft heartbeat pulse (throb up, ease down) rather than a steady ball; it swells into the push through the back
GK = [(1, 0.0), (JOLT - 2, 0.0), (JOLT + 6, 6.0)]
f_, hi = JOLT + 6, True
while f_ + 16 < X1 - 24:
    f_ += 16 if hi else 12; hi = not hi; GK.append((f_, 6.5 if hi else 2.0))
GK += [(X1 - 4, 9.0)]
f_, hi = X1 - 4, False                      # during the x-ray the glow keeps throbbing round the window's edge
while f_ + 16 < X2 - 6:
    f_ += 16 if hi else 12; hi = not hi; GK.append((f_, 7.0 if hi else 3.0))
GK += [(X2 + 6, 6.0)]
f_, hi = X2 + 6, True
while f_ + 16 < SIT - 6:
    f_ += 16 if hi else 12; hi = not hi; GK.append((f_, 5.0 if hi else 1.5))
GK += [(SIT - 4, 2.0), (SIT + 4, 0.0)]
for f, v in GK:
    key_val(GSTR, f, v)

# ================================================================== 3. spine island: the rupture, the pinched nerve, the cage
SP = sc["SP45"]; C45 = Vector(SP["c"]); N45 = Vector(SP["n"]); PO45 = Vector(SP["post"]); LA45 = Vector(SP["lat"])
HERN = O["SP_Herniation"]; HM = Matrix([list(r) for r in sc["HERN_M"]])
hl_, hq_, hs_ = HM.decompose()
HERN.rotation_mode = 'QUATERNION'; HERN.rotation_quaternion = hq_
RUP = WD["ruptured"]
for f, s_, dp in ((1, 0.25, -0.55), (RUP - 8, 0.30, -0.50), (RUP - 2, 0.55, -0.30), (RUP + 4, 1.15, 0.05), (RUP + 10, 0.95, 0.0), (RUP + 16, 1.0, 0.0),
                  (WD["trapped"], 1.0, 0.0), (WD["trapped"] + 20, 1.08, 0.02), (WD["cage"] + 30, 1.0, 0.0), (WD["cage"] + 70, 0.35, -0.45)):
    HERN.location = hl_ + PO45 * dp * SP["ep"] * 0.6
    HERN.scale = hs_ * s_
    HERN.keyframe_insert("location", frame=f); HERN.keyframe_insert("scale", frame=f)
vis(HERN, 1, True); vis(HERN, WD["cage"] + 70, False)
# gel fragments squirting out at the rupture (speed ramp: fast out, slow drift)
M_NUC = bpy.data.materials["M_Nucleus"]
FRAGS = []
rr = random.Random(5)
for i in range(4):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=16, ring_count=8); o = bpy.context.active_object
    o.name = "SP_Frag%d" % i; o.data.materials.append(M_NUC)
    for p in o.data.polygons: p.use_smooth = True
    d_ = (PO45 * rr.uniform(0.6, 1.0) + LA45 * rr.uniform(-0.6, 0.9) + N45 * rr.uniform(-0.4, 0.4)).normalized()
    r_ = rr.uniform(0.005, 0.009)
    start = hl_ + PO45 * SP["ep"] * 0.05
    for f, u in ((RUP - 1, 0.0), (RUP + 3, 0.55), (RUP + 10, 0.85), (RUP + 40, 1.0), (X2, 1.06)):
        o.location = start + d_ * u * rr.uniform(0.05, 0.10) if u > 0 else start
        o.scale = (r_, r_, r_) if u > 0 else (r_ * 0.2,) * 3
        o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
    vis(o, 1, False); vis(o, RUP - 1, True); vis(o, X2, False)
    FRAGS.append(o)
# the nerve root pain pulse, then red -> calm blue when the cage relieves the pressure
MH = bpy.data.materials["M_NerveHot"].node_tree.nodes["Principled BSDF"]
es = MH.inputs["Emission Strength"]; ec = MH.inputs["Emission Color"]; bc = MH.inputs["Base Color"]
key_val(es, 1, 0.0); key_val(es, WD["trapped"] - 6, 0.0)
f = WD["trapped"]; k = 0
while f < X2:
    key_val(es, f, 14.0 if k % 2 == 0 else 2.5); f += 14; k += 1
key_val(es, X2 - 14, 6.0); key_val(es, X2, 8.0); key_val(es, X2 + 1, 4.0); key_val(es, X5, 4.0)
f = X5 + 4; k = 0
while f < WD["relieve"]:
    key_val(es, f, 14.0 if k % 2 == 0 else 2.5); f += 16; k += 1
key_val(es, WD["relieve"] + 50, 6.0); key_val(es, X6 - 16, 7.0); key_val(es, X6, 7.0)
for f, c_ in ((1, (1.0, 0.05, 0.02)), (WD["relieve"], (1.0, 0.05, 0.02)), (WD["relieve"] + 50, (0.05, 0.45, 1.0))):
    ec.default_value = (*c_, 1); ec.keyframe_insert("default_value", frame=f)
for f, c_ in ((1, (1.0, 0.82, 0.12)), (WD["trapped"], (1.0, 0.82, 0.12)), (WD["trapped"] + 14, (0.95, 0.06, 0.03)), (WD["relieve"], (0.95, 0.06, 0.03)),
              (WD["relieve"] + 50, (0.05, 0.40, 1.0))):
    bc.default_value = (*c_, 1); bc.keyframe_insert("default_value", frame=f)
# the cage slides in from the patient's right side into the L4-L5 space as the damaged disc gives way
CAGE = O["SP_Cage"]; D45 = O["SP_Disc_L04_L05"]
CAGE.data.transform(Matrix.Diagonal((1, 1, (2 * SP["en"] * 0.93) / (SP["en"] * 1.7), 1)))
Rc = Matrix((LA45, PO45, N45)).transposed().to_4x4()
CAGE.matrix_world = Matrix.Identity(4); CAGE.rotation_mode = 'QUATERNION'; CAGE.rotation_quaternion = Rc.to_quaternion()
CG = WD["cage"]
for f, u in ((X5, 1.0), (X5 + 12, 1.0), (CG + 40, 0.0), (CG + 60, 0.0)):
    CAGE.location = C45 - PO45 * SP["ep"] * 0.15 + (LA45 * 2.4 - PO45 * 1.2) * SP["el"] * u; CAGE.keyframe_insert("location", frame=f)
vis(CAGE, 1, False); vis(CAGE, X5, True); vis(CAGE, X6, False)
# the damaged disc shrinks away ahead of the cage (from the cage side)
dc_ = sum((v.co for v in D45.data.vertices), Vector()) / len(D45.data.vertices)
D45.data.transform(Matrix.Translation(-dc_)); D45.location = dc_
for f, s_ in ((1, 1.0), (CG - 20, 1.0), (CG + 38, 0.02)):
    D45.scale = (s_, s_, 1.0 if s_ > 0.5 else 0.6); D45.keyframe_insert("scale", frame=f)
vis(D45, 1, True); vis(D45, CG + 38, False); vis(D45, X6, False)
# pedicle screws into L4 and L5 (right side, from behind), then the rod drops onto their heads
def body_centre(o):
    vs = [v.co for v in o.data.vertices]; ys = [p.y for p in vs]; y0, y1 = min(ys), max(ys)
    band = [p for p in vs if p.y < y0 + 0.36 * (y1 - y0)]
    return sum(band, Vector()) / len(band), y1 - y0
SCR = []
for k, o in (("L04", O["SP_Screw_L04"]), ("L05", O["SP_Screw_L05"])):
    bc_, depth = body_centre(O["SP_" + k])
    entry = bc_ + PO45 * depth * 0.42 + LA45 * SP["el"] * 0.42 + N45 * 0.006
    axis = (-PO45 * 0.94 - LA45 * 0.30).normalized()
    o.data.transform(Matrix.Translation((0, 0, -0.0225 * 3)))        # pivot at the screw head
    q = Vector((0, 0, -1)).rotation_difference(axis)
    o.rotation_mode = 'QUATERNION'
    t0 = WD["damaged"] + (0 if k == "L04" else 18)
    for f, u, spin in ((X5, -1.6, 0), (t0, -1.6, 0), (t0 + 40, 0.0, 6 * math.pi)):
        o.location = entry - axis * (0.035 + abs(u) * 0.06)
        o.rotation_quaternion = q @ Quaternion((0, 0, 1), spin)
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_quaternion", frame=f)
    vis(o, 1, False); vis(o, X5, True); vis(o, X6, False)
    SCR.append((entry, axis))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.011 * 3 / 3 * 1.0, segments=20, ring_count=10); th = bpy.context.active_object
    th.name = "SP_ScrewHead_" + k; th.data.materials.append(bpy.data.materials["M_Titanium"]); th.scale = (1, 1, 0.8)
    for p_ in th.data.polygons: p_.use_smooth = True
    th.parent = o; th.location = (0, 0, 0.004); to_col(th, bpy.data.collections["SPINE"])
    vis(th, 1, False); vis(th, X5, True); vis(th, X6, False)
ROD = O["SP_Rod"]
h4, h5 = SCR[0][0] - SCR[0][1] * 0.039, SCR[1][0] - SCR[1][1] * 0.039
mid = (h4 + h5) / 2; ax_r = (h4 - h5).normalized()
ROD.data.transform(Matrix.Diagonal((1.6, 1.6, ((h4 - h5).length + 0.05) / (0.055 * 3), 1)))
ROD.rotation_mode = 'QUATERNION'; ROD.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(ax_r)
tr0 = WD["damaged"] + 66
for f, u in ((X5, 1.0), (tr0, 1.0), (tr0 + 22, 0.0)):
    ROD.location = mid + PO45 * 0.12 * u; ROD.keyframe_insert("location", frame=f)
vis(ROD, 1, False); vis(ROD, tr0, True); vis(ROD, X6, False)

# ================================================================== 3b. OR: the hospital gown (no red tee in the OR)
for m in SUIT.data.materials:
    nt = m.node_tree; pr = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    if not pr.inputs["Base Color"].is_linked: continue
    src = pr.inputs["Base Color"].links[0].from_socket
    tc = nt.nodes.new("ShaderNodeTexCoord"); ck = nt.nodes.new("ShaderNodeTexChecker"); ck.inputs["Scale"].default_value = 140.0
    ck.inputs["Color1"].default_value = (0.62, 0.80, 0.95, 1); ck.inputs["Color2"].default_value = (0.82, 0.90, 0.98, 1)
    nt.links.new(tc.outputs["UV"], ck.inputs["Vector"])
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.name = "GOWN_MIX"
    nt.links.new(src, mx.inputs["A"]); nt.links.new(ck.outputs["Color"], mx.inputs["B"]); nt.links.new(mx.outputs["Result"], pr.inputs["Base Color"])
    fsk = mx.inputs["Factor"]
    for f, v in ((1, 0.0), (X3 - 1, 0.0), (X3, 1.0), (X4 - 1, 1.0), (X4, 0.0), (X5 - 1, 0.0), (X5, 1.0), (X6 - 1, 1.0), (X6, 0.0)):
        fsk.default_value = v; fsk.keyframe_insert("default_value", frame=f)
    for fc in iter_fcurves(nt.animation_data.action):
        if "GOWN_MIX" in fc.data_path:
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'

# ================================================================== 4. OR: the three lamp flashes, the drape over Nora
for i in range(3):
    hd_, ln_, spl = O["OR_LampHead%d" % i], O["OR_LampLens%d" % i], O["OR_LampSpot%d" % i]
    em = ln_.data.materials[0].node_tree.nodes["Emission"].inputs["Strength"]
    fl_ = (WD["three"], WD["separate"], WD["times"])[i]
    for f, v, e_ in ((1, 1.2, 60), (fl_ - 2, 1.2, 60), (fl_ + 2, 45.0, 1600), (fl_ + 14, 9.0, 650), (WD["nothing"], 9.0, 650), (WD["nothing"] + 20, 2.0, 200)):
        key_val(em, f, v); spl.data.energy = e_; spl.data.keyframe_insert("energy", frame=f)
for nm in ("OR_Fill", "OR_Fill2"):
    l_ = O[nm].data
    for f, e_ in ((1, l_.energy), (WD["nothing"], l_.energy), (WD["nothing"] + 20, l_.energy * 0.55)):
        l_.energy = e_; l_.keyframe_insert("energy", frame=f)

def eval_tris(objs, skip_bones=None):
    verts, tris = [], []
    dg = bpy.context.evaluated_depsgraph_get()
    for o in objs:
        e = o.evaluated_get(dg); me = e.to_mesh(); Mw = o.matrix_world
        keep_v = None
        if skip_bones:
            rig = o.parent; db = dom_bones(o, rig) if o.name.endswith(".body") else None
        base = len(verts); verts += [Mw @ v.co for v in me.vertices]
        for p in me.polygons:
            tris.append(tuple(base + i for i in p.vertices))
        e.to_mesh_clear()
    return BVHTree.FromPolygons(verts, tris)
def drape(name, f, objs, x0, x1, y0, y1, top_fn, off, material, res=0.015, hang=(0.0, 0.0), smooth=12, ytop=None):
    """a static loose sheet over the posed body: each vertex drops onto max(body + off, support top); outside the support
    footprint it hangs down; then smoothed, solidified (no open edges seen from outside)"""
    fs(f); bv = eval_tris(objs)
    nx = int((x1 - x0) / res) + 1; ny = int((y1 - y0) / res) + 1
    Z = [[0.0] * ny for _ in range(nx)]; ZB = [[None] * ny for _ in range(nx)]
    for i in range(nx):
        for j in range(ny):
            x = x0 + i * res; y = y0 + j * res
            sup = top_fn(x, y)
            h = bv.ray_cast(Vector((x, y, sup + 1.5)), Vector((0, 0, -1)), 3.0)
            z = sup + 0.012
            if h[0] is not None and h[0].z + off > z: z = h[0].z + off; ZB[i][j] = h[0].z
            Z[i][j] = z
    # dilate the body footprint by the offset (a sheet rests on the highest point under it, not on the point below it)
    rad = max(1, int(off / res))
    ZD = [[Z[i][j] for j in range(ny)] for i in range(nx)]
    for i in range(nx):
        for j in range(ny):
            m_ = Z[i][j]
            for di in range(-rad, rad + 1):
                for dj in range(-rad, rad + 1):
                    ii, jj = i + di, j + dj
                    if 0 <= ii < nx and 0 <= jj < ny and ZB[ii][jj] is not None:
                        m_ = max(m_, ZB[ii][jj] + off * 0.85)
            ZD[i][j] = m_
    for _ in range(smooth):
        ZN = [[0.0] * ny for _ in range(nx)]
        for i in range(nx):
            for j in range(ny):
                acc = 0.0; n_ = 0
                for di in (-1, 0, 1):
                    for dj in (-1, 0, 1):
                        ii, jj = min(nx - 1, max(0, i + di)), min(ny - 1, max(0, j + dj)); acc += ZD[ii][jj]; n_ += 1
                v = acc / n_
                if ZB[i][j] is not None: v = max(v, ZB[i][j] + off * 0.75)
                ZN[i][j] = max(v, top_fn(x0 + i * res, y0 + j * res) + 0.010)
        ZD = ZN
    bm = bmesh.new(); grid = []
    for i in range(nx):
        grid.append([bm.verts.new((x0 + i * res, y0 + j * res, ZD[i][j])) for j in range(ny)])
    for i in range(nx - 1):
        for j in range(ny - 1):
            bm.faces.new((grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o)
    for p in o.data.polygons: p.use_smooth = True
    tex = bpy.data.textures.new(name + "_folds", 'CLOUDS'); tex.noise_scale = 0.12
    dd = o.modifiers.new("folds", 'DISPLACE'); dd.texture = tex; dd.strength = 0.008; dd.texture_coords = 'GLOBAL'
    so = o.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.006; so.offset = 1.0
    sd = o.modifiers.new("sub", 'SUBSURF'); sd.levels = 0; sd.render_levels = 1
    o.data.materials.append(material)
    return o
# OR drape: neck to past the feet, hanging over the table sides
fs(X3 + 40)
neck_or = Wh(NORA, "neck01"); feet_or = Wh(NORA, "foot.L")
def or_top(x, y):
    if abs(y) <= 0.28: return OR_TOP
    return OR_TOP - min(0.12, (abs(y) - 0.28) * 1.2)
M_DRAPE = fabric("M_Drape", (0.0, 0.38, 0.52), scale=700, bump=0.15)
DR = drape("OR_Drape", X3 + 40, [NB, SUIT, O["Nora.shoes01"]], neck_or.x - 0.01, feet_or.x + 0.30, -0.42, 0.42, or_top, 0.035, M_DRAPE)
to_col(DR, bpy.data.collections["OR"])
vis(DR, 1, True)
# bed duvet: from the chest down, over the mattress, hanging over the sides; the arms are left out (they lie on it)
fs(X4 + 20)
def bed_top(x, y):
    d = max(abs(y - 0.75) - 0.82, x - (BX - 0.45), 0.0)
    return BED_Z - min(0.38, d * 3.0)
ch_ = Wh(NORA, "spine04")          # the duvet starts at the waist; her arms rest on top of her, uncovered
NBC = NB.copy(); NBC.data = NB.data.copy(); NBC.name = "TMP_NoArms"; sc.collection.objects.link(NBC)
db = dom_bones(NB, NORA)
bm = bmesh.new(); bm.from_mesh(NBC.data)
kill = [v for v in bm.verts if db.get(v.index) and (db[v.index].startswith(("upperarm", "lowerarm", "wrist", "finger", "metacarpal", "clavicle")))]
bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(NBC.data); bm.free()
for m in list(NBC.modifiers):
    if m.type != 'ARMATURE': NBC.modifiers.remove(m)
M_DUVET = fabric("M_Duvet", (0.98, 0.70, 0.10), scale=500, bump=0.2)
DU = drape("BED_Duvet", X4 + 20, [NBC, O["Nora.shoes01"]], ch_.x + 0.02, BX - 0.33, 0.75 - 1.05, 0.75 + 1.05, bed_top, 0.045, M_DUVET, res=0.02)
bpy.data.objects.remove(NBC, do_unlink=True)
to_col(DU, bpy.data.collections["BED"])
# re-seat the belly hands ON the duvet (raycast its top surface), keeping their body-frame orientation
bvd = None
for f, tw, hd_ in keys_bed:
    for s in ("L", "R"):
        fs(f); wr = Wh(NORA, "wrist." + s); hh = eval_tris([NB, SUIT]).ray_cast(wr.lerp(Wh(NORA, "finger3-1." + s), 0.6) + Vector((0, 0, 0.5)), Vector((0, 0, -1)), 1.5)
        if hh[0] is None: continue
        pc_ = Wh(NORA, "wrist." + s).lerp(Wh(NORA, "finger3-1." + s), 0.6)
        M_ = W_ = None
        Mi = NORA.pose.bones["IK_hand." + s]
        dz = (hh[0].z + 0.022) - pc_.z
        Wm = W(NORA, "IK_hand." + s).copy(); Wm.translation.z += dz; NC.key_world("IK_hand." + s, f, Wm)
        log("bed hand", s, f, "dz", round(dz, 3))

# ================================================================== 5. bedroom time-lapse (two years) + hallucination
WL = O["BED_WindowLight"].data; SKYE = bpy.data.materials["M_BedSky"].node_tree.nodes["Emission"]
DAY, NIGHT = ((1.0, 0.92, 0.78), 1500, (0.35, 0.70, 1.0), 2.5), ((0.30, 0.40, 1.0), 40, (0.01, 0.02, 0.12), 0.4)
cyc = [X4, (X4 + WD["in_bed"]) // 2]
span = WD["in_bed"] - X4
for i in range(7):
    f = X4 + int(i * span / 6); st = DAY if i % 2 == 0 else NIGHT
    WL.color = st[0]; WL.energy = st[1]; WL.keyframe_insert("color", frame=f); WL.keyframe_insert("energy", frame=f)
    SKYE.inputs["Color"].default_value = (*st[2], 1); SKYE.inputs["Color"].keyframe_insert("default_value", frame=f)
    SKYE.inputs["Strength"].default_value = st[3]; SKYE.inputs["Strength"].keyframe_insert("default_value", frame=f)
    bfl = O["BED_Fill"].data; bfl.energy = 300 if i % 2 == 0 else 110; bfl.keyframe_insert("energy", frame=f)
spd = bpy.data.lights.new("BED_SunPatch", 'SPOT'); spd.spot_size = math.radians(16); spd.spot_blend = 0.25; spd.shadow_soft_size = 0.05
spd.color = (1.0, 0.85, 0.55)
SPO = bpy.data.objects.new("BED_SunPatch", spd); sc.collection.objects.link(SPO); SPO.location = (BX - 0.4, 2.4, 2.2)
for i in range(7):
    f0 = X4 + int(i * span / 6); f1 = X4 + int((i + 1) * span / 6)
    day = i % 2 == 0
    for f, u in ((f0, 0.0), (f1, 1.0)):
        tgt = Vector((BX - 2.55, -0.6 + 2.6 * u, 1.9 - 0.9 * u))
        SPO.rotation_euler = (tgt - SPO.location).to_track_quat('-Z', 'Y').to_euler(); SPO.keyframe_insert("rotation_euler", frame=f)
    for f, e_ in ((f0, 0.0), (f0 + 6, 2500.0 if day else 0.0), (f1 - 6, 2500.0 if day else 0.0), (f1, 0.0)):
        spd.energy = e_; spd.keyframe_insert("energy", frame=f)
spd.energy = 0.0; spd.keyframe_insert("energy", frame=WD["in_bed"] + 5)
LEAF = bpy.data.materials.get("M_MapleLeaf")
if LEAF and "SEASON" in LEAF.node_tree.nodes:
    hs = LEAF.node_tree.nodes["SEASON"]
    for f, hue in ((1, 0.5), (X4, 0.5), (X4 + span // 3, 0.40), (X4 + 2 * span // 3, 0.36), (WD["in_bed"], 0.5), (X6, 0.5)):
        key_val(hs.inputs["Hue"], f, hue)
def inject_hallu(m):
    nt = m.node_tree; pr = nt.nodes["Principled BSDF"]
    src = pr.inputs["Base Color"].links[0].from_socket if pr.inputs["Base Color"].is_linked else None
    base = pr.inputs["Base Color"].default_value[:]
    wv = nt.nodes.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 2.0; wv.inputs["Distortion"].default_value = 8.0
    cr = nt.nodes.new("ShaderNodeValToRGB"); cr.color_ramp.elements[0].color = (1.0, 0.1, 0.7, 1); cr.color_ramp.elements[1].color = (0.0, 0.85, 1.0, 1)
    cr.color_ramp.elements.new(0.5).color = (1.0, 0.85, 0.0, 1)
    mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["Factor"].default_value = 0.0
    tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Object"], wv.inputs["Vector"]); nt.links.new(wv.outputs["Fac"], cr.inputs["Fac"])
    if src: nt.links.new(src, mx.inputs["A"])
    else: mx.inputs["A"].default_value = base
    nt.links.new(cr.outputs["Color"], mx.inputs["B"]); nt.links.new(mx.outputs["Result"], pr.inputs["Base Color"])
    return mx, wv
for mn in ("M_Headboard",):
    mx_, wv_ = inject_hallu(bpy.data.materials[mn])
    for f, v in ((1, 0.0), (HL0, 0.0), (HL0 + 45, 0.8), (X5, 0.95)): key_val(mx_.inputs["Factor"], f, v)
    for f, v in ((1, 0.0), (HL0, 0.0), (X5, 6.0)): key_val(wv_.inputs["Phase Offset"], f, v)
lm_ = O["BED_PrintLogo"].data.materials[0]; ntl = lm_.node_tree; prl = ntl.nodes["Principled BSDF"]
al_src = prl.inputs["Alpha"].links[0].from_socket
mfade = ntl.nodes.new("ShaderNodeMath"); mfade.operation = 'MULTIPLY'; ntl.links.new(al_src, mfade.inputs[0]); ntl.links.new(mfade.outputs[0], prl.inputs["Alpha"])
for f, v in ((1, 1.0), (WD["in_bed"] - 22, 1.0), (WD["in_bed"] - 20, 0.0)): key_val(mfade.inputs[1], f, v)
# while the camera is on her face (the print is out of frame) the print becomes an abstract art piece, so it is never
# seen cropped or melting with the logo on it (logo 2 reads in full before this, f X4+30 .. in_bed-90)
mpp = O["BED_Print"].data.materials[0]; ntp = mpp.node_tree; prp = ntp.nodes["Principled BSDF"]
tcp = ntp.nodes.new("ShaderNodeTexCoord"); wvp = ntp.nodes.new("ShaderNodeTexWave"); wvp.inputs["Scale"].default_value = 3.0; wvp.inputs["Distortion"].default_value = 3.0
crp = ntp.nodes.new("ShaderNodeValToRGB"); crp.color_ramp.elements[0].color = (0.95, 0.35, 0.10, 1); crp.color_ramp.elements[1].color = (0.10, 0.55, 0.85, 1)
crp.color_ramp.elements.new(0.5).color = (0.98, 0.80, 0.15, 1)
ntp.links.new(tcp.outputs["Object"], wvp.inputs["Vector"]); ntp.links.new(wvp.outputs["Fac"], crp.inputs["Fac"])
mxp = ntp.nodes.new("ShaderNodeMix"); mxp.data_type = 'RGBA'; mxp.inputs["A"].default_value = prp.inputs["Base Color"].default_value[:]
ntp.links.new(crp.outputs["Color"], mxp.inputs["B"]); ntp.links.new(mxp.outputs["Result"], prp.inputs["Base Color"])
for f, v in ((1, 0.0), (WD["in_bed"] - 22, 0.0), (WD["in_bed"] - 20, 1.0)): key_val(mxp.inputs["Factor"], f, v)
hbm = O["BED_Headboard"].modifiers.new("sub", 'SUBSURF'); hbm.subdivision_type = 'SIMPLE'; hbm.levels = 0; hbm.render_levels = 4
BW = bpy.data.materials["M_BedWall"].node_tree.nodes
for f, mixv, hue in ((1, 0.0, 0.5), (HL0, 0.0, 0.5), (HL0 + 30, 0.75, 0.62), (HL0 + 60, 0.9, 0.85), (X5, 0.95, 1.0)):
    key_val(BW["HALLU_MIX"].inputs["Factor"], f, mixv); key_val(BW["HALLU_HSV"].inputs["Hue"], f, hue)
for f, ph in ((1, 0.0), (HL0, 0.0), (X5, 6.0)):
    key_val(BW["HALLU_WAVE"].inputs["Phase Offset"], f, ph)
# melting walls: a cloud displace whose texture space flows down (an empty), strength keyed
bpy.ops.object.empty_add(location=(BX, 0, 3.0)); FLOW = bpy.context.active_object; FLOW.name = "BED_MeltFlow"
for f, z in ((1, 3.0), (HL0, 3.0), (X5, 1.2)):
    FLOW.location.z = z; FLOW.keyframe_insert("location", frame=f)
tex = bpy.data.textures.new("MeltClouds", 'CLOUDS'); tex.noise_scale = 0.55; tex.noise_depth = 2
for o in O:
    if o.name.startswith(("BED_Wall", "BED_Ceil", "BED_WinL", "BED_WinR", "BED_WinB", "BED_WinT", "BED_Headboard", "BED_PrintFrame", "BED_Print")) and o.type == 'MESH':
        dm = o.modifiers.new("melt", 'DISPLACE'); dm.texture = tex; dm.texture_coords = 'OBJECT'; dm.texture_coords_object = FLOW
        dm.direction = 'NORMAL'; dm.mid_level = 0.5
        for f, v in ((1, 0.0), (HL0, 0.0), (HL0 + 45, 0.18), (X5, 0.30)):
            dm.strength = v; dm.keyframe_insert("strength", frame=f)
LAMP_B = O["BED_Lamp"]
for f, s_ in ((1, 1.0), (HL0 + 15, 1.0), (HL0 + 60, 1.6), (X5, 2.1)):
    LAMP_B.scale = (1.0 / math.sqrt(s_), 1.0 / math.sqrt(s_), s_); LAMP_B.keyframe_insert("scale", frame=f)
# the room light pulses with the hallucination colours
BF = O["BED_Fill"].data
for f, c_ in ((1, (0.95, 0.85, 1.0)), (HL0, (0.95, 0.85, 1.0)), (HL0 + 30, (1.0, 0.3, 0.8)), (HL0 + 60, (0.2, 0.9, 1.0)), (X5, (1.0, 0.85, 0.2))):
    BF.color = c_; BF.keyframe_insert("color", frame=f)

# ================================================================== 6. park: the dandelion seeds that pass her face
fs(TW); face_tw = EYE(NORA, TW) - Vector((0, 0, 0.05)) + Vector((0, -0.10, 0))
src = Vector((-1.15, face_tw.y - 1.6, 0.28))
rr = random.Random(9)
for i, o in enumerate(O[n] for n in sorted(x.name for x in O if x.name.startswith("PARK_Seed"))):
    off = Vector((rr.uniform(-0.30, 0.30), rr.uniform(-0.45, 0.45), rr.uniform(-0.22, 0.22)))
    t0 = TW - 90 + rr.randint(-10, 10)
    pts = [(t0, src + off * 0.2), (TW - 30, src.lerp(face_tw, 0.55) + off + Vector((0, 0, 0.35))), (TW, face_tw + off * 0.6 + Vector((0.06, 0, 0))),
           (TW + 60, face_tw + Vector((0.9, -0.6, 0.35)) + off * 1.6), (END, face_tw + Vector((2.6, -1.8, 1.2)) + off * 2.5)]
    for f, p in pts:
        o.location = p; o.keyframe_insert("location", frame=f)
    for f in range(t0, END, 9):
        o.rotation_euler = (rr.uniform(0, 6), rr.uniform(0, 6), rr.uniform(0, 6)); o.keyframe_insert("rotation_euler", frame=f)
    vis(o, 1, False); vis(o, X6, True)

# ================================================================== 7. the logo printed on the sofa cushion
CUSH = O["LIV_LogoCushion"]
hb = ray_obj(SOFA, (1.10, 1.2, SEAT_Z + 0.30), Vector((0, 1, 0)))
back_y = hb[0].y if hb[0] is not None else SEAT_FRONT + 0.60
CUSH.location = (1.16, back_y - 0.10, SEAT_Z + 0.235)
CUSH.rotation_euler = (math.radians(-14), 0, math.radians(-8))
lg = bpy.data.images.get("DaKrasFilms_logo_dark.png") or bpy.data.images.load("/home/user/Muhammed/blender/assets/brand/DaKrasFilms_logo_dark.png")
mcu = CUSH.data.materials[0]; nt = mcu.node_tree; p_ = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping")
asp = lg.size[0] / lg.size[1]; LWc = 0.34
mp.inputs["Location"].default_value = (0.5, 0.5, 0); mp.inputs["Scale"].default_value = (1 / LWc, 1 / (LWc / asp), 1)
sxz = nt.nodes.new("ShaderNodeSeparateXYZ"); cxz = nt.nodes.new("ShaderNodeCombineXYZ")
nt.links.new(tc.outputs["Object"], sxz.inputs[0]); nt.links.new(sxz.outputs["X"], cxz.inputs["X"]); nt.links.new(sxz.outputs["Z"], cxz.inputs["Y"])
nt.links.new(cxz.outputs[0], mp.inputs["Vector"])
ti = nt.nodes.new("ShaderNodeTexImage"); ti.image = lg; ti.extension = 'CLIP'; nt.links.new(mp.outputs[0], ti.inputs["Vector"])
front = nt.nodes.new("ShaderNodeMath"); front.operation = 'LESS_THAN'; front.inputs[1].default_value = 0.0
nt.links.new(sxz.outputs["Y"], front.inputs[0])
mul = nt.nodes.new("ShaderNodeMath"); mul.operation = 'MULTIPLY'; nt.links.new(ti.outputs["Alpha"], mul.inputs[0]); nt.links.new(front.outputs[0], mul.inputs[1])
base_col = p_.inputs["Base Color"].default_value[:]
mx = nt.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.inputs["A"].default_value = base_col
nt.links.new(mul.outputs[0], mx.inputs["Factor"]); nt.links.new(ti.outputs["Color"], mx.inputs["B"]); nt.links.new(mx.outputs["Result"], p_.inputs["Base Color"])
sc["LOGO_CUSH"] = tuple(CUSH.location)

# ================================================================== hard switches where Nora relocates (inside a flash)
set_hard_switch([NORA], [X3, X4, X5, X6])
log("fx done")

# ================================================================== the pill glow floods the frame before the jump to the spine
pl_ = bpy.data.lights.new("FX_PillLight", 'POINT'); pl_.energy = 0.0; pl_.color = (1.0, 0.55, 0.9); pl_.shadow_soft_size = 0.02
PLO = bpy.data.objects.new("FX_PillLight", pl_); sc.collection.objects.link(PLO)
PLO.parent = PILL; PLO.location = (0, 0, 0.06)
for f, e_ in ((1, 0.0), (WD["halluc"] - 20, 0.0), (WD["halluc"] + 10, 0.35), (X5 - 12, 1.2), (X5 - 2, 40.0), (X5 + 1, 0.0)):
    pl_.energy = e_; pl_.keyframe_insert("energy", frame=f)
