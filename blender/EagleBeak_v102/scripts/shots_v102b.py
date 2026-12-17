# EagleBeak_v102 part 2 (exec'd from build_v102.py): S4 mould, S5 CAD, S6 print, S7 pin, S8 prosthetic + glue,
# S9 eating outdoors, gloves, camera, sun, VO, save.
exec(open(os.path.join(PIPE, "hand_poses.py")).read())

# ------------------------------------------------------------------ gloved forearms (MPFB vets masked to forearm + hand)
def setup_forearm(vet, side):
    rig = ob(vet); body = ob(vet + ".body")
    for ch in [o for o in sc.objects if o.parent == rig and o != body]:
        ch.hide_render = True; ch.hide_viewport = True
    if rig.animation_data: rig.animation_data_clear()
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
    if "forearm_vis" not in body.vertex_groups:
        keep = ("lowerarm", "wrist", "finger", "metacarpal", "palm")
        vg = body.vertex_groups.new(name="forearm_vis")
        names = {g.index: g.name for g in body.vertex_groups}
        for v in body.data.vertices:
            w = sum(g.weight for g in v.groups if names[g.group].endswith("." + side) and names[g.group].startswith(keep))
            if w > 0.5: vg.add([v.index], 1.0, 'REPLACE')
    return rig, body

def nitrile():
    m = bpy.data.materials["Nitrile_glove"]; nt = m.node_tree; N = nt.nodes; L = nt.links
    for n in list(N):
        if n.type not in ('OUTPUT_MATERIAL',): N.remove(n)
    b = N.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = lin("4A6FD0"); b.inputs["Roughness"].default_value = 0.30
    b.inputs["Specular IOR Level"].default_value = 0.55
    b.inputs["Sheen Weight"].default_value = 0.35; b.inputs["Sheen Tint"].default_value = (0.75, 0.82, 1.0, 1)
    b.inputs["Coat Weight"].default_value = 0.35; b.inputs["Coat Roughness"].default_value = 0.22
    b.inputs["Subsurface Weight"].default_value = 0.12; b.inputs["Subsurface Radius"].default_value = (0.4, 0.6, 1.0)
    b.inputs["Subsurface Scale"].default_value = 0.002
    tc = N.new("ShaderNodeTexCoord")
    n1 = N.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 140; n1.inputs["Detail"].default_value = 6
    n1.inputs["Roughness"].default_value = 0.65
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 3.5, 1.0)        # stretched = fine wrinkles
    L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], n1.inputs["Vector"])
    vo = N.new("ShaderNodeTexVoronoi"); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs["Scale"].default_value = 55
    L.new(mp.outputs[0], vo.inputs["Vector"])
    mx = N.new("ShaderNodeMath"); mx.operation = 'MULTIPLY_ADD'; mx.inputs[1].default_value = 0.5
    L.new(vo.outputs["Distance"], mx.inputs[0]); L.new(n1.outputs["Fac"], mx.inputs[2])
    bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.35; bp.inputs["Distance"].default_value = 0.0006
    L.new(mx.outputs[0], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    # subtle colour variation (thinner = lighter over the knuckles)
    cr = N.new("ShaderNodeValToRGB"); L.new(n1.outputs["Fac"], cr.inputs[0])
    cr.color_ramp.elements[0].color = lin("3E62C4"); cr.color_ramp.elements[1].color = lin("6B8CE0")
    L.new(cr.outputs[0], b.inputs["Base Color"])
    L.new(b.outputs[0], N["Material Output"].inputs[0])
    return m

def add_cuff(rig, body, side):
    """rolled nitrile cuff: a thickened 15 mm band of the glove's own edge (same mesh + armature, so it deforms exactly)"""
    me = body.data; gi = me.materials.find("Nitrile_glove")
    names = {g.index: g.name for g in body.vertex_groups}
    vm = {}
    for p in me.polygons:
        for v in p.vertices: vm.setdefault(v, set()).add(p.material_index)
    def on_side(v): return any(names[g.group].endswith("." + side) and g.weight > 0.3 for g in me.vertices[v].groups)
    edge = [me.vertices[v].co.copy() for v, ms in vm.items() if len(ms) > 1 and gi in ms and on_side(v)]
    if not edge: return None
    vg = body.vertex_groups.get("cuff_" + side) or body.vertex_groups.new(name="cuff_" + side)
    glove_v = {v for p in me.polygons if p.material_index == gi for v in p.vertices}
    import mathutils.kdtree as kdt
    kd = kdt.KDTree(len(edge))
    for i, c in enumerate(edge): kd.insert(c, i)
    kd.balance()
    ids = [v for v in glove_v if on_side(v) and kd.find(me.vertices[v].co)[2] < 0.010]
    vg.add(ids, 1.0, 'REPLACE')
    cu = bpy.data.objects.new("Glove_cuff_" + rig.name, me); sc.collection.objects.link(cu)
    cu.parent = rig; cu.matrix_parent_inverse = body.matrix_parent_inverse.copy(); cu.matrix_basis = body.matrix_basis.copy()
    am = cu.modifiers.new("Armature", 'ARMATURE'); am.object = rig
    mk = cu.modifiers.new("cuff", 'MASK'); mk.vertex_group = "cuff_" + side
    sm = cu.modifiers.new("even", 'LAPLACIANSMOOTH'); sm.iterations = 12; sm.lambda_factor = 1.0; sm.lambda_border = 1.0
    sm.use_volume_preserve = True
    sd = cu.modifiers.new("sub", 'SUBSURF'); sd.levels = 1; sd.render_levels = 2
    so = cu.modifiers.new("roll", 'SOLIDIFY'); so.thickness = 0.0016; so.offset = 1.0; so.use_rim = True
    so.material_offset = 0
    return cu

def place_vet(rig, side, shoulder_w, face_dir, frame):
    th = math.atan2(face_dir.x, -face_dir.y)
    rig.rotation_mode = 'XYZ'; rig.rotation_euler = (0, 0, th)
    sh = rig.data.bones["upperarm01." + side].head_local
    rig.location = shoulder_w - Matrix.Rotation(th, 3, 'Z') @ sh
    rig.keyframe_insert("location", frame=frame); rig.keyframe_insert("rotation_euler", frame=frame)
    for fc in _fcurves(rig.animation_data.action):
        if fc.data_path in ("location", "rotation_euler"):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    bpy.context.view_layer.update()

def pinch_at(rig, s, frame, C, fdir, pnorm=Vector((0, 0, -1))):
    """thumb + index tips meet at C; fingers along fdir"""
    fW = (fdir - pnorm * fdir.dot(pnorm)).normalized()
    place_hand(rig, s, frame, C - fW * 0.075 - pnorm * 0.02, pnorm, fW)
    rot0 = _pose_rots(rig, s, "pinch"); Mw = rig.matrix_world
    _key(rig, s, rot0, frame, 1.0)
    for _ in range(12):
        sc.frame_set(int(frame)); H = _Hand(rig, s); Fk = H.fk(rot0)
        pp = Mw @ ((Fk[_b(1, 3, s)][1] + Fk[_b(2, 3, s)][1]) / 2)
        if (C - pp).length < 0.0008: break
        pb = rig.pose.bones["IK_hand." + s]; delta = Mw.inverted().to_3x3() @ (C - pp)
        pb.location = pb.location + rig.data.bones["IK_hand." + s].matrix_local.to_3x3().inverted() @ delta
        pb.keyframe_insert("location", frame=frame, group=pb.name)

PINCH_ERR = []
def pinch_check(rig, s, f, C, tag):
    """failed IK solves (> 2.5 mm off) lose their keys: the hand interpolates between the good neighbours"""
    e = (pinch_point(rig, s, f) - C).length
    if e > 0.0025:
        pb = rig.pose.bones["IK_hand." + s]
        for dp in ("location", "rotation_quaternion"):
            try: pb.keyframe_delete(dp, frame=f)
            except Exception: pass
        e2 = (pinch_point(rig, s, f) - C).length
        PINCH_ERR.append((tag + "_drop", f, round(e * 1000, 1), round(e2 * 1000, 1)))
        e = e2
    PINCH_ERR.append((tag, f, round(e * 1000, 1)))
def lift_off(rig, s, f0, f1, C, rise, fwd):
    """after letting go: the hand keeps its pinch shape and lifts straight up out of frame (same solver as the grip)"""
    for f in range(f0, f1 + 1):
        u = ease((f - f0) / max(1, f1 - f0))
        Ct = C + UP * (0.004 + rise * u) + fwd * u
        pinch_at(rig, s, f, Ct, -SIDE, pnorm=-UP); pinch_check(rig, s, f, Ct, "LIFT")

def pinch_point(rig, s, f):
    sc.frame_set(f)
    pb1 = rig.pose.bones[_b(1, 3, s)]; pb2 = rig.pose.bones[_b(2, 3, s)]
    return rig.matrix_world @ ((pb1.tail + pb2.tail) / 2)

def beak_dir_w(f):
    return (DEF("head", f).to_3x3() @ BF.f).normalized()

nitrile()
rigA, bodyA = setup_forearm("VetA", "R")
rigB, bodyB = setup_forearm("VetB", "L")
for b in (bodyA, bodyB):
    b.data.materials[0].node_tree  # skin stays
def long_cuff(body, side):
    """long-cuff nitrile glove: the glove material covers the whole visible forearm (the MPFB glove edge is jagged)"""
    me = body.data; gi = me.materials.find("Nitrile_glove")
    names = {g.index: g.name for g in body.vertex_groups}
    def w(v): return sum(g.weight for g in me.vertices[v].groups if names[g.group].endswith("." + side) and names[g.group].startswith(("lowerarm", "wrist", "finger", "metacarpal", "palm")))
    n = 0
    for p in me.polygons:
        if p.material_index != gi and all(w(v) > 0.45 for v in p.vertices):
            p.material_index = gi; n += 1
    return n
print("LONG_CUFF", long_cuff(bodyA, "R"), long_cuff(bodyB, "L"))
cuffA = cuffB = None

# ================================================================== S4: the mould (515-763)
def build_mold():
    """mould = convex hull of the stump's front 17 mm (fracture included) inflated 3.5 mm: it can only ever sit outside
    the beak. Shape keys carry it in as a ball ahead of the beak and wrap it on without crossing the keratin."""
    st = BEAK["stump"]
    def lx(p): return (p - BF.O).dot(BF.f)
    lo_ = BEAK["lower"]
    pts = [v.co.copy() for v in st.data.vertices if lx(v.co) > X_BREAK - 0.017] + \
          [v.co.copy() for v in lo_.data.vertices if lx(v.co) > X_BREAK - 0.017]
    bm = bmesh.new()
    for p in pts: bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    # even, round shell: subdivide + smooth the hull, then push out
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    ax0 = STUMP_FRONT; axd = BF.f
    for _ in range(2):
        bmesh.ops.smooth_vert(bm, verts=bm.verts[:], factor=0.5, use_axis_x=True, use_axis_y=True, use_axis_z=True)
    bm.normal_update()
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    me = bpy.data.meshes.new("Mold"); bm.to_mesh(me); bm.free()
    # inflate: every vertex at least 3.5 mm outside the stump surface (closest point test against the stump mesh)
    import mathutils.bvhtree as bvt
    VV = [v.co.copy() for v in st.data.vertices]; FF = [tuple(p.vertices) for p in st.data.polygons]
    off = len(VV); VV += [v.co.copy() for v in lo_.data.vertices]; FF += [tuple(i + off for i in p.vertices) for p in lo_.data.polygons]
    tree = bvt.BVHTree.FromPolygons(VV, FF)
    cen = sum(pts, Vector()) / len(pts)
    for v in me.vertices:
        c = v.co
        loc, n, i, d = tree.find_nearest(c)
        out = (c - cen); out.normalize()
        v.co = loc + (out * 0.6 + n * 0.4).normalized() * 0.0042 if n.dot(out) > 0 else loc + out * 0.0042
    # push-out pass: every vertex >= 3.5 mm from the beak, never inside (ray parity)
    t_st = bvt.BVHTree.FromPolygons([v.co for v in st.data.vertices], [tuple(p.vertices) for p in st.data.polygons])
    t_lo = bvt.BVHTree.FromPolygons([v.co for v in lo_.data.vertices], [tuple(p.vertices) for p in lo_.data.polygons])
    def par(t, p):
        votes = 0
        for dv in (Vector((0.013, 0.007, 1.0)), Vector((1.0, 0.011, 0.02)), Vector((0.017, 1.0, 0.009))):
            dv = dv.normalized(); cnt = 0; o_ = p.copy()
            for _ in range(40):
                h = t.ray_cast(o_, dv)
                if h[0] is None: break
                cnt += 1; o_ = h[0] + dv * 1e-6
            votes += cnt % 2
        return votes >= 2
    def inside_(p): return par(t_st, p) or par(t_lo, p)
    for _ in range(60):
        moved = 0
        for v in me.vertices:
            loc, n, i, d = tree.find_nearest(v.co)
            if inside_(v.co) or d < 0.0035:
                dirv = (v.co - cen).normalized(); v.co = v.co + (dirv + n * 0.5).normalized() * 0.001; moved += 1
        if not moved: break
    print("MOLD pushout last pass moved", moved)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new("Mold", me); sc.collection.objects.link(o); o.matrix_world = EW.copy()
    me.materials.append(mat("Mold_alginate", lin("E6F2EC"), 0.55, spec=0.45, coat=0.15))
    co = [v.co.copy() for v in me.vertices]
    def radial(p):
        q = p - ax0; along = q.dot(axd); return along, q - axd * along
    sleeve, front = [], []
    xs = [lx(p) for p in co]; x_min = min(xs)
    for p, x in zip(co, xs):
        along, r = radial(p)
        sp = ax0 + axd * along + r * 1.8
        sleeve.append(sp)
        nx = X_BREAK + 0.014 + (x - x_min) * 0.30
        front.append(sp + axd * (nx - x))
    cf = sum(front, Vector()) / len(front)
    c = BF.w(X_BREAK + 0.030, 0.0, (top_u(X_BREAK) + bot_u(X_BREAK)) / 2)
    lump = [c + (p - cf).normalized() * 0.0115 * (1.0 + 0.10 * math.sin(7 * (p - cf).x / 0.01 + 3 * (p - cf).z / 0.01)) for p in front]
    o.shape_key_add(name="Basis")
    for nm, P_ in (("sleeve", sleeve), ("front", front), ("lump", lump)):
        k = o.shape_key_add(name=nm, from_mix=False)
        for i, p in enumerate(P_): k.data[i].co = p
    skin_to(o, RIG, "mold")
    return o, (lump, front, sleeve, co)

def shot4():
    mold, states = build_mold()
    lump, front, sleeve, wrap = states
    KB = mold.data.shape_keys.key_blocks
    # values: lump 1 (carried) -> front (548-566) -> sleeve (566-590) -> wrapped (590-612)
    seq = [(515, 1, 0, 0), (548, 1, 0, 0), (566, 0, 1, 0), (590, 0, 0, 1), (612, 0, 0, 0), (763, 0, 0, 0)]
    for f, l_, fr_, sl_ in seq:
        KB["lump"].value = l_; KB["front"].value = fr_; KB["sleeve"].value = sl_
        for k in ("lump", "front", "sleeve"): KB[k].keyframe_insert("value", frame=f)
    for fc in _fcurves(mold.data.shape_keys.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    # the mould travels in with the hand (mold bone offset along the beak axis), arrives at f548
    pbm = RIG.pose.bones["mold"]
    for f, y, z in ((515, 0.085, 0.0), (530, 0.040, 0.0), (548, 0.0, 0.0)):
        pbm.location = (0, y, z); pbm.keyframe_insert("location", frame=f)
    for fc in _fcurves(RIG.animation_data.action):
        if fc.data_path.startswith('pose.bones["mold"]'):
            for k in fc.keyframe_points: k.interpolation = 'BEZIER'
    key_windows(mold, [(515, 764)])
    # front-centre point of the mould per frame (eagle-local, from the shape mix) -> world
    ids = sorted(range(len(wrap)), key=lambda i: -(wrap[i] - BF.O).dot(BF.f))[:12]
    def mix_pt(f):
        sc.frame_set(f)
        l_, fr_, sl_ = KB["lump"].value, KB["front"].value, KB["sleeve"].value
        pts = [wrap[i] + (lump[i] - wrap[i]) * l_ + (front[i] - wrap[i]) * fr_ + (sleeve[i] - wrap[i]) * sl_ for i in ids]
        cen = sum(pts, Vector()) / len(pts)
        x_front = max((p - BF.O).dot(BF.f) for p in pts)
        loc = cen + BF.f * (x_front - (cen - BF.O).dot(BF.f) + 0.0025)
        return DEF("mold", f) @ loc
    # Mia's right hand: thumb + index pinch the mould's front, fingers pointing back at the beak, forearm out of frame
    sc.frame_set(548); bd = beak_dir_w(548); C0 = mix_pt(548)
    shoulder = C0 + SIDE * 0.18 + UP * 0.26 + bd * 0.22
    place_vet(rigA, "R", shoulder, -SIDE, 515)
    for f in range(515, 661, 2):
        C = mix_pt(f); bdf = beak_dir_w(f)
        pinch_at(rigA, "R", f, C, -SIDE, pnorm=-UP); pinch_check(rigA, "R", f, C, "S4")
    # release, hand withdraws forward + up and out of frame
    sc.frame_set(660); C = mix_pt(660); bdf = beak_dir_w(660)
    lift_off(rigA, "R", 664, 710, C, -0.09, bdf * 0.13)
    # camera: 3/4 macro from the eagle's side, beak + mould centred, push in after the hand leaves
    bk = DEF("head", 600) @ STUMP_FRONT
    cam_key(515, bk + SIDE * 0.40 - bd * 0.03 + UP * 0.07, bk + bd * 0.03, 45, 11)
    cam_key(612, bk + SIDE * 0.36 - bd * 0.02 + UP * 0.06, bk + bd * 0.025, 45, 11)
    cam_key(700, bk + SIDE * 0.32 + bd * 0.05 + UP * 0.05, bk + bd * 0.01, 45, 11)
    cam_key(763, bk + SIDE * 0.25 + bd * 0.04 + UP * 0.04, bk, 45, 11)
    return dict(mold=mold)

# ================================================================== S5: CAD (764-864), model centred on the screen
def shot5():
    scr_c = Vector((9.748, 1.244, 1.043)); n_out = Vector((-1, 0, 0))
    bpy.ops.mesh.primitive_plane_add(size=1.0)
    bgp = bpy.context.active_object; bgp.name = "CAD_bg"
    bgp.rotation_euler = (math.pi / 2, 0, -math.pi / 2); bgp.scale = (0.586, 0.302, 1); bgp.location = scr_c + n_out * 0.0015
    m = bpy.data.materials.new("CAD_bg"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    em = N.new("ShaderNodeEmission"); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["UV"], sp.inputs[0])
    def grid(axis_out, k):
        mm = N.new("ShaderNodeMath"); mm.operation = 'MULTIPLY'; mm.inputs[1].default_value = k; L.new(axis_out, mm.inputs[0])
        fr = N.new("ShaderNodeMath"); fr.operation = 'FRACT'; L.new(mm.outputs[0], fr.inputs[0])
        lt = N.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.06; L.new(fr.outputs[0], lt.inputs[0]); return lt
    gx = grid(sp.outputs[0], 24); gy = grid(sp.outputs[1], 12)
    mxv = N.new("ShaderNodeMath"); mxv.operation = 'MAXIMUM'; L.new(gx.outputs[0], mxv.inputs[0]); L.new(gy.outputs[0], mxv.inputs[1])
    mc = N.new("ShaderNodeMix"); mc.data_type = 'RGBA'; L.new(mxv.outputs[0], mc.inputs["Factor"])
    mc.inputs[6].default_value = (0.010, 0.035, 0.09, 1); mc.inputs[7].default_value = (0.03, 0.16, 0.30, 1)
    L.new(mc.outputs[2], em.inputs[0]); em.inputs[1].default_value = 1.6
    L.new(em.outputs[0], N["Material Output"].inputs[0]); N.remove(N["Principled BSDF"])
    bgp.data.materials.append(m)
    flat = bpy.data.objects.new("CAD_flat", None); sc.collection.objects.link(flat)
    flat.location = scr_c + n_out * 0.004; flat.scale = (0.02, 1, 1)
    spin = bpy.data.objects.new("CAD_spin", None); sc.collection.objects.link(spin); spin.parent = flat
    spin.rotation_mode = 'XYZ'
    # geometry in eagle-local, centred on the beak model's centre
    stump_me = BEAK["stump"].data.copy(); stump_me.name = "CAD_stump"
    tip_me = BEAK["tip"].data.copy(); tip_me.name = "CAD_tip"
    allp = [v.co for v in stump_me.vertices] + [v.co for v in tip_me.vertices]
    lo = Vector((min(p.x for p in allp), min(p.y for p in allp), min(p.z for p in allp)))
    hi = Vector((max(p.x for p in allp), max(p.y for p in allp), max(p.z for p in allp)))
    cc = (lo + hi) / 2; rad = max((p - cc).length for p in allp)
    S = 0.105 / rad                       # bounding sphere 0.105 m: fits inside 0.302 x 0.586 with margin at any spin
    for me_ in (stump_me, tip_me):
        me_.transform(Matrix.Translation(-cc)); me_.materials.clear()
    stump = bpy.data.objects.new("CAD_stump", stump_me); sc.collection.objects.link(stump)
    w = stump.modifiers.new("wire", 'WIREFRAME'); w.thickness = 0.0006 / S * 1.0; w.use_replace = True; w.use_even_offset = False; w.use_relative_offset = False
    stump_me.materials.append(mat("CAD_cyan", (0.1, 0.8, 1.0, 1), 0.5, emit=(0.15, 0.85, 1.0, 1), es=4.0))
    tip = bpy.data.objects.new("CAD_tip", tip_me); sc.collection.objects.link(tip)
    tip_me.materials.append(mat("CAD_orange", (1.0, 0.3, 0.0, 1), 0.4, emit=(1.0, 0.25, 0.0, 1), es=2.0))
    for o in (stump, tip):
        o.parent = spin; o.scale = (S, S, S)
    spin.rotation_euler = (0, 0, R_(-35)); spin.keyframe_insert("rotation_euler", frame=764)
    spin.rotation_euler = (0, 0, R_(55)); spin.keyframe_insert("rotation_euler", frame=864)
    set_interp(spin, 'LINEAR')
    tcen = sum((v.co for v in tip_me.vertices), Vector()) / len(tip_me.vertices)
    tip.location = tcen * S * 1.2; tip.keyframe_insert("location", frame=790)
    tip.location = (0, 0, 0); tip.keyframe_insert("location", frame=838)
    for o in (bgp, stump): key_windows(o, [(764, 865)])
    key_windows(tip, [(790, 865)])
    # straight-on camera at the screen centre: the model sits in the middle with margin above and below
    cam_key(764, scr_c + n_out * 0.80 + Vector((0, -0.05, 0.0)), scr_c, 40, 8)
    cam_key(864, scr_c + n_out * 0.62 + Vector((0, -0.02, 0.0)), scr_c, 40, 8)
    return dict(scale=S)

# ================================================================== S6: 3D print, layer by layer (865-964)
def shot6():
    bed = Vector((9.660, -1.575, 1.0535))
    me = BEAK["tip"].data.copy(); me.name = "Print"
    me.transform(Matrix.Translation(-BF.w(X_BREAK, 0, 0)))
    rot = (-BF.f).rotation_difference(Vector((0, 0, -1))).to_matrix().to_4x4()
    me.transform(rot); me.transform(Matrix.Scale(0.82, 4))
    zs = [v.co.z for v in me.vertices]; me.transform(Matrix.Translation((0, 0, -min(zs))))
    hgt = max(zs) - min(zs)
    xs = [v.co.x for v in me.vertices]; ys = [v.co.y for v in me.vertices]
    me.transform(Matrix.Translation((-(max(xs) + min(xs)) / 2, -(max(ys) + min(ys)) / 2, 0)))
    me.materials.clear(); me.materials.append(BEAK["mats"]["pla"])
    pr = bpy.data.objects.new("Print", me); sc.collection.objects.link(pr); pr.location = bed
    for p in me.polygons: p.use_smooth = True
    pm = BEAK["mats"]["pla"].copy(); pm.name = "PLA_printing"; me.materials.clear(); me.materials.append(pm)
    N = pm.node_tree.nodes; Lk = pm.node_tree.links; bsdf = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); Lk.new(tc.outputs["Object"], sp.inputs[0])
    hv = N.new("ShaderNodeValue"); hv.name = "H"
    lt = N.new("ShaderNodeMath"); lt.operation = 'LESS_THAN'; Lk.new(sp.outputs[2], lt.inputs[0]); Lk.new(hv.outputs[0], lt.inputs[1])
    tp = N.new("ShaderNodeBsdfTransparent"); mx = N.new("ShaderNodeMixShader")
    Lk.new(lt.outputs[0], mx.inputs[0]); Lk.new(tp.outputs[0], mx.inputs[1]); Lk.new(bsdf.outputs[0], mx.inputs[2])
    dd = N.new("ShaderNodeMath"); dd.operation = 'SUBTRACT'; Lk.new(hv.outputs[0], dd.inputs[0]); Lk.new(sp.outputs[2], dd.inputs[1])
    gl = N.new("ShaderNodeMath"); gl.operation = 'LESS_THAN'; gl.inputs[1].default_value = 0.0006; Lk.new(dd.outputs[0], gl.inputs[0])
    gm = N.new("ShaderNodeMath"); gm.operation = 'MULTIPLY'; Lk.new(gl.outputs[0], gm.inputs[0]); Lk.new(lt.outputs[0], gm.inputs[1])
    em = N.new("ShaderNodeEmission"); em.inputs[0].default_value = (1.0, 0.45, 0.08, 1); em.inputs[1].default_value = 5.0
    ad = N.new("ShaderNodeAddShader"); Lk.new(mx.outputs[0], ad.inputs[0]); Lk.new(em.outputs[0], ad.inputs[1])
    mx2 = N.new("ShaderNodeMixShader"); Lk.new(gm.outputs[0], mx2.inputs[0]); Lk.new(mx.outputs[0], mx2.inputs[1]); Lk.new(ad.outputs[0], mx2.inputs[2])
    # back faces (the inside, seen through the open top) read as solid infill, not a hollow shell
    gmt = N.new("ShaderNodeNewGeometry"); fill = N.new("ShaderNodeEmission"); fill.inputs[0].default_value = lin("E9D29A"); fill.inputs[1].default_value = 0.9
    mx3 = N.new("ShaderNodeMixShader"); Lk.new(gmt.outputs["Backfacing"], mx3.inputs[0]); Lk.new(mx2.outputs[0], mx3.inputs[1])
    mxf = N.new("ShaderNodeMixShader"); Lk.new(lt.outputs[0], mxf.inputs[0]); Lk.new(tp.outputs[0], mxf.inputs[1]); Lk.new(fill.outputs[0], mxf.inputs[2])
    Lk.new(mxf.outputs[0], mx3.inputs[2])
    Lk.new(mx3.outputs[0], N["Material Output"].inputs[0])
    for f, v in ((865, -0.001), (868, 0.0), (950, hgt + 0.001)):
        hv.outputs[0].default_value = v; hv.outputs[0].keyframe_insert("default_value", frame=f)
    for fc in _fcurves(pm.node_tree.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    key_windows(pr, [(865, 965)])
    ob("Nozzle").hide_render = True; ob("Nozzle").hide_viewport = True
    blk = ob("Nozzle_block"); mw = blk.matrix_world.copy(); blk.parent = None; blk.matrix_world = mw
    tip0 = Vector((9.682, -1.569, 1.0605))
    blk.matrix_world = Matrix.Translation(tip0 + Vector((0, 0, 0.0085))) @ Matrix.Scale(0.42, 4) @ Matrix.Translation(-Vector((9.682, -1.569, 1.031))) @ mw
    noz = lathe("Hotend_nozzle", [(0.0, 0.0), (0.0006, 0.0), (0.0016, 0.0022), (0.0034, 0.0042), (0.0034, 0.0062), (0.0, 0.0062)], 24, mat("Brass_noz", lin("C9A040"), 0.25, 1.0))
    noz.location = tip0
    bpy.context.view_layer.update()
    rest_n = noz.location.copy(); rest_b = blk.location.copy()
    V = [v.co.copy() for v in me.vertices]
    for f in range(865, 965):
        t = min(1.0, max(0.0, (f - 868) / 82))
        h = -0.001 + (hgt + 0.0013) * t
        sl = [v for v in V if abs(v.z - h) < 0.0012] or [max(V, key=lambda v: v.z)]
        ang = f * R_(47)
        c = sum(sl, Vector()) / len(sl)
        pick = max(sl, key=lambda v: math.cos(math.atan2(v.y - c.y, v.x - c.x) - ang))
        tgt = bed + Vector((pick.x, pick.y, max(h, 0) + 0.0002))
        if f >= 951: tgt = bed + Vector((0.03, 0.0, hgt + 0.02)).lerp(bed + Vector((pick.x, pick.y, hgt + 0.0002)), max(0.0, 1 - (f - 951) / 8))
        d = tgt - tip0
        noz.location = rest_n + d; blk.location = rest_b + d
        noz.keyframe_insert("location", frame=f); blk.keyframe_insert("location", frame=f)
    for o in (noz, blk): set_interp(o, 'LINEAR')
    key_windows(noz, [(865, 965)]); key_windows(blk, [(865, 965)])
    for k, dy in enumerate((-0.006, 0.006)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0022, depth=0.9)
        rl = bpy.context.active_object; rl.name = "Gantry_rail%d" % k
        rl.rotation_euler = (0, math.pi / 2, 0); rl.data.materials.append(STEEL)
        for f in range(865, 965):
            sc.frame_set(f)
            bc = sum((blk.matrix_world @ Vector(b) for b in blk.bound_box), Vector()) / 8
            rl.location = Vector((9.62, bc.y + dy, bc.z + 0.002)); rl.keyframe_insert("location", frame=f)
        set_interp(rl, 'LINEAR'); key_windows(rl, [(865, 965)])
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0012, segments=16, ring_count=8)
    hot = bpy.context.active_object; hot.name = "Nozzle_hot"
    hot.data.materials.append(mat("Hot_tip", (1.0, 0.4, 0.05, 1), 0.3, emit=(1.0, 0.35, 0.03, 1), es=25.0))
    hot.location = tip0; bpy.context.view_layer.update()
    hot.parent = noz; hot.matrix_parent_inverse = noz.matrix_world.inverted()
    key_windows(hot, [(865, 951)])
    c = bed + Vector((0, 0, 0.010))
    cam_key(865, c + Vector((-0.075, -0.080, 0.030)), c, 60, 14)
    cam_key(964, c + Vector((-0.060, -0.085, 0.028)), c, 60, 14)
    return dict(print=pr)

# ================================================================== S7 pin (965-1159) + S8 prosthetic & glue (1160-1388)
PIN_IN = X_BREAK - 0.012; PIN_OUT = X_BREAK + 0.017
def shot78():
    PINM = mat("Pin_steel", (0.85, 0.86, 0.88, 1), 0.16, 1.0)
    rr = 0.0015
    pin = lathe("Pin_steel", [(0.0, 0.0), (rr * 0.8, 0.0), (rr, 0.0006), (rr, PIN_OUT - PIN_IN - 0.0008), (rr * 0.75, PIN_OUT - PIN_IN), (0.0, PIN_OUT - PIN_IN)], 20, PINM)
    q = Vector((0, 0, 1)).rotation_difference(BF.f).to_matrix().to_4x4()
    pin.data.transform(q); pin.data.transform(Matrix.Translation(BF.w(PIN_IN, 0, (top_u(X_BREAK) + bot_u(X_BREAK)) / 2 + 0.002)))
    pin.matrix_world = EW.copy(); skin_to(pin, RIG, "pin")
    pbp = RIG.pose.bones["pin"]
    for f, y in ((965, 0.095), (1000, 0.045), (1040, 0.024), (1076, 0.0)):
        pbp.location = (0, y, 0); pbp.keyframe_insert("location", frame=f)
    key_windows(pin, [(965, 1244)])
    pin_out_l = BF.w(PIN_OUT + 0.0018, 0, (top_u(X_BREAK) + bot_u(X_BREAK)) / 2 + 0.002)
    sc.frame_set(1000); bd = beak_dir_w(1000)
    C0 = DEF("pin", 1076) @ pin_out_l
    place_vet(rigA, "R", C0 + SIDE * 0.18 + UP * 0.26 + bd * 0.22, -SIDE, 965)
    for f in range(965, 1081, 2):
        pinch_at(rigA, "R", f, DEF("pin", f) @ pin_out_l, -SIDE, pnorm=-UP); pinch_check(rigA, "R", f, DEF("pin", f) @ pin_out_l, "S7")
    sc.frame_set(1080); C = DEF("pin", 1080) @ pin_out_l; bdf = beak_dir_w(1080)
    lift_off(rigA, "R", 1084, 1120, C, 0.12, bdf * 0.06)
    # ---- S8: the printed tip slides home on the pin (pros bone), held by its very point
    pro = BEAK["tip"]
    key_windows(pro, [(1160, END + 1)])
    pbr = RIG.pose.bones["pros"]
    for f, y in ((1160, 0.085), (1200, 0.035), (1228, 0.008), (1243, 0.0)):
        pbr.location = (0, y, 0); pbr.keyframe_insert("location", frame=f)
    for fc in _fcurves(RIG.animation_data.action):
        if fc.data_path.startswith('pose.bones["pros"]') or fc.data_path.startswith('pose.bones["pin"]'):
            for k in fc.keyframe_points: k.interpolation = 'BEZIER'
    hook_l = BF.w(L_UP + 0.0050, 0, bot_u(L_UP) + 0.0010)
    sc.frame_set(1200); bd = beak_dir_w(1200)
    place_vet(rigA, "R", (DEF("pros", 1243) @ hook_l) + SIDE * 0.18 + UP * 0.26 + bd * 0.22, -SIDE, 1160)
    for f in range(1160, 1251, 2):
        pinch_at(rigA, "R", f, DEF("pros", f) @ hook_l, -SIDE, pnorm=-UP); pinch_check(rigA, "R", f, DEF("pros", f) @ hook_l, "S8")
    sc.frame_set(1250); C = DEF("pros", 1250) @ hook_l; bdf = beak_dir_w(1250)
    lift_off(rigA, "R", 1254, 1290, C, 0.12, bdf * 0.06)
    key_windows(bodyA, [(515, 764), (965, 1160), (1160, 1300)])
    if cuffA: key_windows(cuffA, [(515, 764), (965, 1135), (1160, 1296)])
    # ---- glue: Adam's left hand brings the dental-glue syringe; the needle traces the seam, a clear bead follows it
    # seam = the outer arch of the fracture line (eagle-local), offset 0.8 mm outward
    seam = []
    for j in range(7, NJ - 6):
        ph = -math.pi / 2 + math.pi * j / NJ
        x = X_BREAK + jag(j); t, b, w = top_u(x), bot_u(x), wid_u(x)
        h = max(t - b, 0.0006); c_ = math.cos(ph)
        y = w * math.sin(ph); z = b + h * (c_ ** 0.62 if c_ > 0 else 0.0)
        nrm = Vector((0, math.sin(ph), max(0.15, c_))).normalized()
        seam.append(BF.w(x, y + nrm.y * 0.0009, z + nrm.z * 0.0009))
    cu = bpy.data.curves.new("Glue_bead", 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(seam) - 1)
    for i, p in enumerate(seam): sp.points[i].co = (p.x, p.y, p.z, 1)
    cu.bevel_depth = 0.0011; cu.bevel_resolution = 4; cu.use_fill_caps = True
    bead = bpy.data.objects.new("Glue_bead", cu); sc.collection.objects.link(bead)
    bead.data.materials.append(mat("Dental_glue", (0.93, 0.95, 1.0, 1), 0.06, spec=0.8, coat=0.8))
    bead.matrix_world = EW.copy()
    bead.parent = RIG; bead.parent_type = 'BONE'; bead.parent_bone = "head"
    hb_ = RIG.data.bones["head"]
    bead.matrix_basis = Matrix.Identity(4)
    bead.matrix_parent_inverse = (hb_.matrix_local @ Matrix.Translation((0, hb_.length, 0))).inverted()
    G0, G1 = 1282, 1334
    cu.bevel_factor_start = 0.0
    for f, v in ((1, 0.0), (G0, 0.0), (G1, 1.0)):
        cu.bevel_factor_end = v; cu.keyframe_insert("bevel_factor_end", frame=f)
    for fc in _fcurves(cu.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    key_windows(bead, [(G0, END + 1)])
    syr = ob("Glue_syringe"); syr.rotation_mode = 'QUATERNION'
    if syr.animation_data: syr.animation_data_clear()
    M0 = syr.matrix_world.copy()
    nidx = [i for i, m_ in enumerate(syr.data.materials) if m_ and "needle" in m_.name.lower()]
    nv = {v for p_ in syr.data.polygons if p_.material_index in nidx for v in p_.vertices}
    allc = sum((v.co for v in syr.data.vertices), Vector()) / len(syr.data.vertices)
    ncen = sum((syr.data.vertices[i].co for i in nv), Vector()) / max(1, len(nv))
    sax = (ncen - allc).normalized()
    lo = max((syr.data.vertices[i].co for i in nv), key=lambda c: (c - allc).dot(sax))   # needle tip (syringe space)
    print("SYRINGE axis", tuple(round(x, 3) for x in sax), "tip", tuple(round(x, 4) for x in lo))
    def needle_w(f):
        u = min(1.0, max(0.0, (f - G0) / (G1 - G0)))
        i = u * (len(seam) - 1); i0 = int(i); i1 = min(i0 + 1, len(seam) - 1)
        p = seam[i0].lerp(seam[i1], i - i0)
        return DEF("head", f) @ p
    sd_rest = (-BF.f * 0.40 - Vector((0, 0, 1)) * 0.85 + BF.s * 0.30).normalized()          # syringe axis, needle down-back
    def syr_at(f, back):
        sdw = (DEF("head", f).to_3x3() @ sd_rest).normalized()
        tipw = needle_w(f) - sdw * back
        qq = sax.rotation_difference(sdw)                             # syringe needle axis -> sdw
        syr.matrix_world = Matrix.Translation(tipw) @ qq.to_matrix().to_4x4() @ Matrix.Translation(-lo)
        syr.keyframe_insert("location", frame=f); syr.keyframe_insert("rotation_quaternion", frame=f)
        return tipw, sdw
    tw, sdw = syr_at(1262, 0.10)
    place_vet(rigB, "L", needle_w(1290) - sdw * 0.45 + SIDE * 0.06, sdw, 1260)
    for f in list(range(1262, 1282, 2)) + list(range(1282, 1335, 2)) + list(range(1336, 1352, 2)):
        back = 0.10 * (1 - ease((f - 1262) / 20)) if f < 1282 else (0.0006 if f <= 1334 else 0.0006 + 0.10 * ease((f - 1334) / 16))
        tw, sdw = syr_at(f, back)
        pinch_at(rigB, "L", f, tw - sdw * 0.070, sdw)
    key_windows(syr, [(1262, 1352)]); key_windows(bodyB, [(1262, 1352)])
    if cuffB: key_windows(cuffB, [(1262, 1352)])
    # cameras: S7 profile macro; S8 a lower 3/4 angle; both keep the whole beak + fingertips inside the frame
    SF = DEF("head", 1076) @ STUMP_FRONT; bd = beak_dir_w(1076)
    def pc(f, dist, fw, up, lens=45, tg=None):
        cam_key(f, SF + SIDE * dist + bd * fw + UP * up, tg if tg is not None else SF + bd * 0.012, lens, 13)
    pc(965, 0.44, 0.02, 0.07, tg=SF + bd * 0.045); pc(1010, 0.34, 0.0, 0.06, tg=SF + bd * 0.025)
    pc(1076, 0.27, -0.02, 0.05); pc(1159, 0.28, -0.03, 0.06)
    SF8 = DEF("head", 1243) @ STUMP_FRONT
    cam_key(1160, SF8 + SIDE * 0.46 + bd * 0.02 + UP * 0.07, SF8 + bd * 0.05, 45, 13)
    cam_key(1200, SF8 + SIDE * 0.34 - bd * 0.01 + UP * 0.06, SF8 + bd * 0.03, 45, 13)
    cam_key(1243, SF8 + SIDE * 0.27 - bd * 0.02 + UP * 0.05, SF8 + bd * 0.015, 45, 13)
    cam_key(1300, SF8 + SIDE * 0.22 + bd * 0.05 + UP * 0.07, SF8, 45, 13)
    cam_key(1388, SF8 + SIDE * 0.30 + bd * 0.10 + UP * 0.06, SF8 - bd * 0.02, 45, 13)
    key_windows(rigA, []) if False else None
    return dict(pin=pin, bead=bead)

# ================================================================== S9 outdoors: she eats normally again (1389-1735)
def shot9():
    fish = ob("Trout"); fish.rotation_mode = 'XYZ'
    for m in fish.modifiers: pass
    # lay it on its side: long axis across in front of her (SIDE), thickness vertical, 20 cm long
    d = fish.dimensions
    s = 0.20 / max(d)
    me = fish.data.copy(); me.name = "Trout_v102"; fish.data = me
    me.transform(Matrix.Scale(s, 4))
    fish.matrix_world = Matrix.Identity(4)
    # trout: x = length, y = thickness, z = height -> rotate so y (thickness) is vertical
    me.transform(Matrix.Rotation(R_(90), 4, 'X'))
    cc = sum((v.co for v in me.vertices), Vector()) / len(me.vertices); me.transform(Matrix.Translation(-cc))
    yaw = math.atan2(SIDE.y, SIDE.x)
    GP = [DEF("jaw", b["grip"]) @ jaw_grip_local(0.015) for b in BITES]
    gmid = (GP[0] + GP[1]) / 2
    fish.matrix_world = Matrix.Translation(gmid) @ Matrix.Rotation(yaw, 4, 'Z')
    bpy.context.view_layer.update()
    # raise/lower so the fish's top surface under the first bite point sits 2.5 mm above it
    dg = bpy.context.evaluated_depsgraph_get()
    def top_at(p):
        hit, loc, n, i, o, mw = sc.ray_cast(dg, p + UP * 0.2, -UP)
        return loc.z if hit and o == fish else None
    for o in sc.objects:
        if o != fish: o.hide_viewport = True
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    zt = [top_at(p) for p in GP]
    zt = [z for z in zt if z is not None]
    if len(zt) == 2: fish.location.z -= max(zt[0] - GP[0].z, zt[1] - GP[1].z) - 0.0015
    for o in sc.objects: o.hide_viewport = False
    bpy.context.view_layer.update()
    # apply the transform: fish mesh in world space
    me.transform(fish.matrix_world); fish.matrix_world = Matrix.Identity(4)
    FLESH = mat("Trout_flesh", lin("EDB9A6"), 0.5, spec=0.5, coat=0.2)
    me.materials.append(FLESH); fi = len(me.materials) - 1
    def cut(o, co, no, name):
        """split o by a plane: returns the + side as a new object; both sides capped with flesh"""
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], dist=1e-7, plane_co=co, plane_no=no)
        pos = [fc for fc in bm.faces if sum((v.co - co).dot(no) for v in fc.verts) / len(fc.verts) > 0]
        b2 = bmesh.new(); vm = {}
        uvl = bm.loops.layers.uv.active; uv2 = b2.loops.layers.uv.new("UVMap") if uvl else None
        for fc in pos:
            vs = []
            for v in fc.verts:
                if v not in vm: vm[v] = b2.verts.new(v.co)
                vs.append(vm[v])
            try:
                nf = b2.faces.new(vs); nf.material_index = fc.material_index; nf.smooth = fc.smooth
                if uvl:
                    for l1, l2 in zip(fc.loops, nf.loops): l2[uv2].uv = l1[uvl].uv
            except ValueError: pass
        bmesh.ops.delete(bm, geom=pos, context='FACES')
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
        for b_ in (bm, b2):
            be = [e for e in b_.edges if e.is_boundary]
            if be:
                r = bmesh.ops.holes_fill(b_, edges=be, sides=0)
                for fc in r["faces"]: fc.material_index = fi; fc.smooth = False
        bm.to_mesh(o.data); bm.free()
        m2 = bpy.data.meshes.new(name); b2.to_mesh(m2); b2.free()
        for mt in o.data.materials: m2.materials.append(mt)
        o2 = bpy.data.objects.new(name, m2); sc.collection.objects.link(o2)
        return o2
    chunks = []
    for k, gp in enumerate(GP):
        top = gp + UP * 0.0015
        ax = SIDE.copy(); ac = UP.cross(ax).normalized()
        a = cut(fish, gp + ax * 0.0065, ax, "tmpA")                # beyond +6.5 mm along the fish: put back later
        b = cut(fish, gp - ax * 0.0065, -ax, "tmpB")
        # fish now = the 28 mm slice; take its top 5 mm, inside +-9 mm across
        c1 = cut(fish, gp + ac * 0.0062, ac, "tmpC"); c2 = cut(fish, gp - ac * 0.0062, -ac, "tmpD")
        dg1 = (ax + ac).normalized(); dg2 = (ax - ac).normalized()
        c3 = cut(fish, gp + dg1 * 0.0075, dg1, "tmpE"); c4 = cut(fish, gp - dg1 * 0.0075, -dg1, "tmpF")
        c5 = cut(fish, gp + dg2 * 0.0075, dg2, "tmpG"); c6 = cut(fish, gp - dg2 * 0.0075, -dg2, "tmpH")
        ch = cut(fish, top - UP * 0.0034, UP, "Fish_chunk%d" % (k + 1))
        # join the rest back into the fish
        for o in bpy.context.view_layer.objects: o.select_set(False)
        for o in (a, b, c1, c2, c3, c4, c5, c6):
            o.select_set(True)
        fish.select_set(True); bpy.context.view_layer.objects.active = fish
        bpy.ops.object.join()
        for o in sc.objects: o.select_set(False)
        cc = sum((v.co for v in ch.data.vertices), Vector()) / max(1, len(ch.data.vertices))
        ch.data.transform(Matrix.Translation(-cc)); ch.location = cc; ch.rotation_mode = 'QUATERNION'
        chunks.append(ch)
    fish.data.name = "Trout_v102"
    # wooden feeding log under the fish (poly haven stick), across the frame
    log = ob("Perch_enclosure")
    if log.animation_data: log.animation_data_clear()
    bpy.context.view_layer.update()
    bb = [v.co for v in fish.data.vertices]; fz = min(p.z for p in bb)
    fc_ = sum(bb, Vector()) / len(bb)
    log.rotation_euler = (0, 0, yaw); log.scale = (1.0, 0.45, 0.7); bpy.context.view_layer.update()
    lb = [log.matrix_world @ Vector(c) for c in log.bound_box]
    ltop = max(p.z for p in lb); lc = sum(lb, Vector()) / 8
    log.location += Vector((fc_.x - lc.x, fc_.y - lc.y, fz - ltop + 0.003))
    # chunk motion: rests in the fish -> gripped (between the mandibles) -> torn up -> slides into the mouth -> hidden inside
    for k, (ch, b) in enumerate(zip(chunks, BITES)):
        r0 = ch.location.copy(); q0 = Quaternion()
        Jg = DEF("jaw", b["grip"])
        off = Jg.inverted() @ Matrix.Translation(r0)
        def key(f, l, q):
            ch.location = l; ch.rotation_quaternion = q
            ch.keyframe_insert("location", frame=f); ch.keyframe_insert("rotation_quaternion", frame=f)
        key(1389, r0, q0); key(b["grip"], r0, q0)
        for f in range(b["grip"] + 1, b["gulp"] + 1):
            l, q, _ = (DEF("jaw", f) @ off).decompose()
            if q0.dot(q) < 0: q = -q
            key(f, l, q)
        for f in range(b["gulp"] + 1, b["shut"] + 1):
            u = ease((f - b["gulp"]) / (b["shut"] - b["gulp"]))
            l, q, _ = (DEF("jaw", f) @ Matrix.Translation(-BF.f * 0.040 * u - Vector((0, 0, 0.002)) * u) @ off).decompose()
            if q0.dot(q) < 0: q = -q
            key(f, l, q)
        key_windows(ch, [(1389, b["shut"] + 1)])
    # the fish jolts a little when each strip tears off (it is held down by its own weight)
    for b in BITES:
        for f, a in ((b["tear"] - 1, 0.0), (b["tear"] + 2, 0.003), (b["tear"] + 6, -0.001), (b["tear"] + 10, 0.0)):
            fish.location = (0, 0, a); fish.keyframe_insert("location", frame=f)
    for o in (fish, log): key_windows(o, [(1389, END + 1)])
    # cameras: 1389-1548 medium on the head with the new beak (log and fish below frame); 1549+ close on the eating
    hc = DEF("head", 1420) @ HEAD_C; bd = beak_dir_w(1420)
    cam_key(1389, hc + SIDE * 0.62 + bd * 0.28 + UP * 0.04, hc - UP * 0.06, 40, 9)
    cam_key(1470, hc + SIDE * 0.55 + bd * 0.34 + UP * 0.03, hc - UP * 0.05, 40, 9)
    cam_key(1548, hc + SIDE * 0.50 + bd * 0.38 + UP * 0.02, hc - UP * 0.05, 40, 9)
    hu = DEF("head", 1600) @ HEAD_C
    e0 = gmid.lerp(hu, 0.5)
    cam_key(1549, e0 + bd * 0.30 + SIDE * 0.42 + UP * 0.02, e0, 40, 10)
    cam_key(1640, e0 + bd * 0.28 + SIDE * 0.38 + UP * 0.03, e0, 40, 10)
    cam_key(1735, e0 + bd * 0.26 + SIDE * 0.36 + UP * 0.05, e0 + UP * 0.02, 40, 10)
    return dict(fish=fish, chunks=chunks, log=log)

S4 = shot4(); print("S4 OK")
S5 = shot5(); print("S5 OK")
S6 = shot6(); print("S6 OK")
S78 = shot78(); print("S78 OK")
S9 = shot9(); print("S9 OK")
for tag in ("S4", "S7", "S8", "LIFT"):
    es = [x[2] for x in PINCH_ERR if x[0] == tag]
    if es: print("PINCH_ERR", tag, "max mm", max(es), "worst", sorted([x for x in PINCH_ERR if x[0] == tag], key=lambda x: -x[2])[:4],
                 "dropped", [x[1] for x in PINCH_ERR if x[0] == tag + "_drop"])

# vets: only visible in their windows (set in shot78)
for o in ("Perch_enclosure",):
    pass
# ------------------------------------------------------------------ finish: camera, sun, misc visibility, VO
finish_cam()
# keep every frame moving: a slow orbit around the target where the shot would otherwise be near-static
# (mpdecimate must find no duplicate frames). (start, end, degrees, shape): ramp = 0 -> deg, down = deg -> 0, bump = 0 -> deg -> 0
DRIFT = [(495, 514, 5.0, "ramp"), (608, 640, 4.0, "bump"), (940, 964, 6.0, "ramp"), (1160, 1178, 5.0, "down"), (1478, 1518, 5.0, "bump"), (1712, 1735, 5.0, "ramp")]
# applied through delta_location (a separate channel), so the camera path outside these windows is untouched
offs = {}
for f0, f1, deg, shape in DRIFT:
    for f in range(f0, f1 + 1):
        sc.frame_set(f); cl = CAM.location.copy(); tl = TGT.location.copy()
        u = (f - f0) / (f1 - f0)
        k = u * u * 0.5 + u * 0.5 if shape == "ramp" else (1 - ease(u) if shape == "down" else math.sin(math.pi * u))
        offs[f] = Matrix.Rotation(R_(deg * k), 3, UP) @ (cl - tl) - (cl - tl)
    offs.setdefault(f0 - 1, Vector()); offs.setdefault(f1 + 1, Vector())
for f in sorted(offs):
    if 1 <= f <= END:
        CAM.delta_location = offs[f]; CAM.keyframe_insert("delta_location", frame=f)
for fc in _fcurves(CAM.animation_data.action):
    if fc.data_path == "delta_location":
        ks = list(fc.keyframe_points)
        for i, kp in enumerate(ks):
            nxt = ks[i + 1].co.x if i + 1 < len(ks) else None
            kp.interpolation = 'LINEAR' if (nxt is not None and nxt == kp.co.x + 1) else 'CONSTANT'
for f in (1, 170, 425, 515, 764, 865, 965, 1160, 1389, 1549):
    sc.frame_set(f + 1)
    v = (TGT.matrix_world.translation - CAM.matrix_world.translation); v.z = 0; v.normalize()
    d = Matrix.Rotation(R_(40), 3, 'Z') @ v
    d = (d * math.cos(R_(48)) - UP * math.sin(R_(48))).normalized()
    SUN.rotation_mode = 'QUATERNION'; SUN.rotation_quaternion = d.to_track_quat('-Z', 'Y')
    SUN.keyframe_insert("rotation_quaternion", frame=f)
for f, e in ((1, 9.0), (170, 0.0), (1389, 9.0)):
    SUN.data.energy = e; SUN.data.keyframe_insert("energy", frame=f)
for idb in (SUN, SUN.data): set_interp(idb, 'CONSTANT')
# objects of the old film that must never show
for n in ("Nozzle",):
    if n in bpy.data.objects: key_windows(ob(n), [])
fast(False)
vo = os.environ.get("VO_MP3")
if vo:
    se = sc.sequence_editor or sc.sequence_editor_create()
    strips = se.strips if hasattr(se, "strips") else se.sequences
    for s_ in list(strips): strips.remove(s_)
    snd = strips.new_sound("VO", vo, channel=1, frame_start=1)
sc.render.engine = 'CYCLES'; sc.cycles.samples = 128; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = "//render/EagleBeak_v102_####"
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("V102_SAVED", OUT)
