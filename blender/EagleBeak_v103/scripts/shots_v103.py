# EagleBeak_v103 part 2 (exec'd from build_v103.py): S4 two-handed press-and-smooth mould, S5 CAD, S6 print, S7 pin,
# S8 prosthetic + glue, S9 eating at the river, gloves, camera, sun, VO, save.
exec(open(os.path.join(PIPE, "hand_poses.py")).read())

# ------------------------------------------------------------------ gloved forearms (MPFB vets masked to forearm + hand)
def setup_forearm(vet, side):
    rig = ob(vet); body = ob(vet + ".body")
    for ch in [o for o in sc.objects if o.parent == rig and o != body]:
        ch.hide_render = True; ch.hide_viewport = True
    if rig.animation_data: rig.animation_data_clear()
    for pb in rig.pose.bones:
        pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0); pb.scale = (1, 1, 1)
    if "forearm_vis" in body.vertex_groups: body.vertex_groups.remove(body.vertex_groups["forearm_vis"])
    if True:
        keep = ("upperarm", "lowerarm", "wrist", "finger", "metacarpal", "palm")       # v103: the sleeved upper arm shows too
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
def scrub_sleeve(body, side):
    """the vet's scrub top: the upper arm is covered by a teal cotton sleeve (the arm reads as a person, not a floating glove)"""
    me = body.data
    m = bpy.data.materials.get("Scrubs_teal")
    if m is None:
        m = bpy.data.materials.new("Scrubs_teal"); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
        b = N["Principled BSDF"]; b.inputs["Base Color"].default_value = lin("1C7C86"); b.inputs["Roughness"].default_value = 0.85
        b.inputs["Sheen Weight"].default_value = 0.4
        wv = N.new("ShaderNodeTexWave"); wv.inputs["Scale"].default_value = 900; wv.inputs["Distortion"].default_value = 2
        bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.15; bp.inputs["Distance"].default_value = 0.0004
        L.new(wv.outputs["Fac"], bp.inputs["Height"]); L.new(bp.outputs[0], b.inputs["Normal"])
    me.materials.append(m); mi = len(me.materials) - 1
    gi = me.materials.find("Nitrile_glove")
    names = {g.index: g.name for g in body.vertex_groups}
    def w(v): return sum(g.weight for g in me.vertices[v].groups if names[g.group].endswith("." + side) and names[g.group].startswith(("upperarm", "clavicle", "shoulder")))
    n = 0
    for p in me.polygons:
        if p.material_index != gi and any(w(v) > 0.4 for v in p.vertices):
            p.material_index = mi; n += 1
    return n
print("SCRUB_SLEEVE", scrub_sleeve(bodyA, "R"), scrub_sleeve(bodyB, "L"))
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
    def closed(o):
        b_ = bmesh.new(); b_.from_mesh(o.data)
        be = [e for e in b_.edges if e.is_boundary]
        if be: bmesh.ops.holes_fill(b_, edges=be, sides=0)
        P_ = [v.co.copy() for v in b_.verts]; vi = {v: i for i, v in enumerate(b_.verts)}
        F_ = [tuple(vi[v] for v in f.verts) for f in b_.faces]; b_.free()
        return bvt.BVHTree.FromPolygons(P_, F_)
    t_st = closed(st); t_lo = closed(lo_)                            # open shells (cut from the model) capped -> true parity
    def inside_(p): return par(t_st, p) or par(t_lo, p)
    for _ in range(60):
        moved = 0
        for v in me.vertices:
            loc, n, i, d = tree.find_nearest(v.co)
            if inside_(v.co) or d < 0.0042:
                dirv = (v.co - cen).normalized(); v.co = v.co + (dirv + n * 0.5).normalized() * 0.001; moved += 1
        if not moved: break
    print("MOLD pushout last pass moved", moved)
    # round it off: alternate smoothing and push-out (soft putty, no flat facets), never closer than 3.5 mm
    for rnd in range(int(os.environ.get("MOLD_SMOOTH", "12"))):
        b_ = bmesh.new(); b_.from_mesh(me)
        bmesh.ops.smooth_vert(b_, verts=b_.verts[:], factor=0.6, use_axis_x=True, use_axis_y=True, use_axis_z=True)
        b_.to_mesh(me); b_.free()
        for _ in range(30):
            moved = 0
            for v in me.vertices:
                loc, n, i, d = tree.find_nearest(v.co)
                if inside_(v.co) or d < 0.0042:
                    dirv = (v.co - cen).normalized(); v.co = v.co + (dirv + n * 0.5).normalized() * 0.0006; moved += 1
            if not moved: break
    print("MOLD smoothed, last pushout moved", moved)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new("Mold", me); sc.collection.objects.link(o); o.matrix_world = EW.copy()
    pm = mat("Mold_putty", lin("DCEFE6"), 0.5, spec=0.45, coat=0.1)
    if not any(n.type == 'BUMP' for n in pm.node_tree.nodes):
        N_ = pm.node_tree.nodes; L_ = pm.node_tree.links
        nz_ = N_.new("ShaderNodeTexNoise"); nz_.inputs["Scale"].default_value = 900.0; nz_.inputs["Detail"].default_value = 4
        bp_ = N_.new("ShaderNodeBump"); bp_.inputs["Strength"].default_value = 0.25; bp_.inputs["Distance"].default_value = 0.0003
        L_.new(nz_.outputs["Fac"], bp_.inputs["Height"]); L_.new(bp_.outputs["Normal"], N_["Principled BSDF"].inputs["Normal"])
        b_ = N_["Principled BSDF"]; b_.inputs["Subsurface Weight"].default_value = 0.25; b_.inputs["Subsurface Scale"].default_value = 0.002
    me.materials.append(pm)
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
    skin_to(o, RIG, "mold")
    ss = o.modifiers.new("smooth_putty", 'SUBSURF'); ss.levels = 1; ss.render_levels = 2
    return o, (lump, front, sleeve, co)

# finger-tip solver: the index fingertip (finger2-3 tail) on C; pose blended pinch -> point by w
def tip_at(rig, s, frame, C, fdir, pnorm, w=1.0):
    fW = (fdir - pnorm * fdir.dot(pnorm)).normalized()
    place_hand(rig, s, frame, C - fW * 0.085 - pnorm * 0.02, pnorm, fW)
    r0 = _pose_rots(rig, s, "pinch"); r1 = _pose_rots(rig, s, "point")
    rot = {}
    for n in r1:
        q0 = r0.get(n, Quaternion()); q1 = r1[n]
        if q0.dot(q1) < 0: q1 = -q1
        rot[n] = q0.slerp(q1, w)
    _key(rig, s, rot, frame, 1.0)
    Mw = rig.matrix_world
    for _ in range(12):
        sc.frame_set(int(frame)); H = _Hand(rig, s); Fk = H.fk(rot)
        pp = Mw @ Fk[_b(2, 3, s)][1]
        if (C - pp).length < 0.0006: break
        pb = rig.pose.bones["IK_hand." + s]; delta = Mw.inverted().to_3x3() @ (C - pp)
        pb.location = pb.location + rig.data.bones["IK_hand." + s].matrix_local.to_3x3().inverted() @ delta
        pb.keyframe_insert("location", frame=frame, group=pb.name)
LAST_ANG = {}
def tip_at_robust(rig, s, frame, C, fdir, pnorm, nsurf, w=1.0, tag=None):
    """tip_at, trying finger directions rotated about the surface normal (closest to the last good one first)"""
    last = LAST_ANG.get(rig.name, (0, 0))
    cands = sorted([(a, t) for a in (-75, -60, -45, -30, -15, 0, 15, 30, 45, 60, 75) for t in (0, -20, 20)],
                   key=lambda c: abs(c[0] - last[0]) + abs(c[1] - last[1]))
    tax = nsurf.cross(fdir).normalized()
    best = None
    for a in cands:
        q = Matrix.Rotation(R_(a[0]), 3, nsurf) @ Matrix.Rotation(R_(a[1]), 3, tax)
        fd = (q @ fdir).normalized(); pn = (q @ pnorm); pn = (pn - fd * pn.dot(fd)).normalized()
        tip_at(rig, s, frame, C, fd, pn, w)
        e = (tip_point(rig, s, frame) - C).length
        if best is None or e < best[0]: best = (e, a, fd, pn)
        if e < 0.0012: break
    if best[1] != a:
        tip_at(rig, s, frame, C, best[2], best[3], w)
    LAST_ANG[rig.name] = best[1]
    return best[0]
def tip_point(rig, s, f):
    sc.frame_set(f); return rig.matrix_world @ rig.pose.bones[_b(2, 3, s)].tail
def tip_check(rig, s, f, C, tag):
    e = (tip_point(rig, s, f) - C).length
    if e > 0.0025:
        pb = rig.pose.bones["IK_hand." + s]
        for dp in ("location", "rotation_quaternion"):
            try: pb.keyframe_delete(dp, frame=f)
            except Exception: pass
        PINCH_ERR.append((tag + "_drop", f, round(e * 1000, 1), round((tip_point(rig, s, f) - C).length * 1000, 1)))
        e = (tip_point(rig, s, f) - C).length
    PINCH_ERR.append((tag, f, round(e * 1000, 1)))

def shot4():
    """the vet carries a soft ball of putty in, PRESSES it onto the broken front, then both index fingers SMOOTH it back
    over the stump: the putty rolls back as a ridge ahead of the fingertips (the mould never grows out of nothing)"""
    mold, states = build_mold()
    _l, _f, _s, wrap = states
    # the putty arrives as a real ball (12.5 mm, volume of the shell), centred ahead of the broken front
    cw = sum(wrap, Vector()) / len(wrap)
    cball = BF.w(max(X_BREAK + 0.030, L_LO + 0.016), 0.0, (top_u(X_BREAK) + bot_u(X_BREAK)) / 2 + 0.004)
    lump = []
    for p in wrap:
        dv = (p - cw); dv = Vector((dv.x * 0.8, dv.y, dv.z)).normalized() if dv.length > 1e-6 else Vector((0, 0, 1))
        lump.append(cball + dv * 0.0125 * (1.0 + 0.06 * noise.noise(dv * 3.0)))
    me = mold.data; NV = len(wrap)
    bm_ = bmesh.new(); bm_.from_mesh(me); bm_.verts.ensure_lookup_table(); bm_.normal_update()
    nrm = [v.normal.copy() for v in bm_.verts]; bm_.free()
    def lx(p): return (p - BF.O).dot(BF.f)
    ctr = STUMP_FRONT
    def ang(p):
        q = p - ctr; return math.atan2(q.dot(BF.u), q.dot(BF.s))
    X = [lx(p) for p in wrap]; A = [ang(p) for p in wrap]
    x_min, x_max = min(X), max(X)
    def adiff(a, b): d = abs(a - b) % (2 * math.pi); return min(d, 2 * math.pi - d)
    def ridge(fx):
        """vertices ahead of the fingertip line fx: smoothed (final); behind it: piled up as a ridge on the smoothed
        surface at fx (same angle, pushed out by the amount of putty still to spread)"""
        out = []
        cand = [j for j in range(NV) if X[j] >= fx - 0.0008]
        for i in range(NV):
            if X[i] >= fx: out.append(wrap[i].copy()); continue
            j = min(cand, key=lambda j: adiff(A[j], A[i]) + 60.0 * abs(X[j] - fx))
            bulge = min(0.0040, 0.0010 + 0.25 * (fx - X[i]))
            out.append(wrap[j] + nrm[j] * bulge - BF.f * min(0.002, 0.15 * (fx - X[i])))
        return out
    FX0 = x_max - 0.003                                                  # pressed as a pad in front of BOTH mandibles
    NST = 14
    FXS = [FX0 - (FX0 - (x_min - 0.0005)) * k / NST for k in range(NST + 1)]   # stroke stations, last = fully smoothed
    import mathutils.bvhtree as bvt
    def capped(o):
        b_ = bmesh.new(); b_.from_mesh(o.data)
        be = [e for e in b_.edges if e.is_boundary]
        if be: bmesh.ops.holes_fill(b_, edges=be, sides=0)
        P_ = [v.co.copy() for v in b_.verts]; vi = {v: i for i, v in enumerate(b_.verts)}
        F_ = [tuple(vi[v] for v in f.verts) for f in b_.faces]; b_.free()
        return bvt.BVHTree.FromPolygons(P_, F_)
    t_st = capped(BEAK["stump"]); t_lo = capped(BEAK["lower"])
    DV3 = [Vector((0.013, 0.007, 1.0)).normalized(), Vector((1.0, 0.011, 0.02)).normalized(), Vector((0.017, 1.0, 0.009)).normalized()]
    def par_in(t, p):
        votes = 0
        for dv in DV3:
            cnt = 0; o_ = p.copy()
            for _ in range(40):
                h = t.ray_cast(o_, dv)
                if h[0] is None: break
                cnt += 1; o_ = h[0] + dv * 1e-6
            votes += cnt % 2
        return votes >= 2
    def clear_of_beak(P_, margin=0.0015):
        out = []
        for p in P_:
            q = p.copy()
            for _ in range(60):
                bad = False
                for t in (t_st, t_lo):
                    loc, n, i, d = t.find_nearest(q)
                    if loc is None: continue
                    if par_in(t, q) or d < margin:
                        out_d = (q - loc); out_d = n if par_in(t, q) or out_d.length < 1e-9 else out_d.normalized()
                        if out_d.dot(n) < 0: out_d = n
                        q = loc + out_d * (margin + 0.0004); bad = True
                if not bad: break
            out.append(q)
        return out
    r0 = ridge(FXS[0])
    NPRESS = 12
    press = [("p%d" % k, clear_of_beak([a.lerp(b, k / NPRESS) for a, b in zip(lump, r0)])) for k in range(1, NPRESS)]
    states_ = [("lump", lump)] + press + [("r%d" % k, clear_of_beak(ridge(fx)) if k else clear_of_beak(r0)) for k, fx in enumerate(FXS[:-1])]
    for nm, P_ in states_:
        k = mold.shape_key_add(name=nm, from_mix=False)
        for i, p in enumerate(P_): k.data[i].co = p
    KB = me.shape_keys.key_blocks
    names = [n for n, _ in states_] + [None]                # None = basis (smoothed)
    # timeline: carried in 515-548 (lump), pressed 548-568 (lump -> r0), smoothing stroke 580-628 (r0 -> ... -> basis)
    T_PRESS0, T_PRESS1, T_S0, T_S1 = 548, 568, 580, 628
    def state_at(f):
        if f <= T_PRESS0: return 0.0
        if f <= T_PRESS1: return NPRESS * ease((f - T_PRESS0) / (T_PRESS1 - T_PRESS0))
        if f <= T_S0: return float(NPRESS)
        if f <= T_S1: return NPRESS + (len(names) - 1 - NPRESS) * ((f - T_S0) / (T_S1 - T_S0))
        return float(len(names) - 1)
    def fx_at(f):
        u = min(1.0, max(0.0, (f - T_S0) / (T_S1 - T_S0))); return FX0 + (FXS[-1] - FX0) * u
    for f in range(515, 764):
        t = state_at(f); i0 = min(int(t), len(names) - 2); a_ = t - i0
        for k, n in enumerate(names):
            if n is None: continue
            v = (1 - a_) if k == i0 else (a_ if k == i0 + 1 else 0.0)
            KB[n].value = v; KB[n].keyframe_insert("value", frame=f)
    for fc in _fcurves(me.shape_keys.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
    # the ball travels in with the hand (mold bone offset along the beak axis), touches the front at f548
    pbm = RIG.pose.bones["mold"]
    for f, y in ((515, 0.085), (530, 0.040), (548, 0.0)):
        pbm.location = (0, y, 0); pbm.keyframe_insert("location", frame=f)
    for fc in _fcurves(RIG.animation_data.action):
        if fc.data_path.startswith('pose.bones["mold"]'):
            for k in fc.keyframe_points: k.interpolation = 'BEZIER'
    key_windows(mold, [(515, 764)])
    # mixed shape (eagle-local) at frame f
    def mixed(f, idx):
        sc.frame_set(f)
        out = []
        for i in idx:
            p = wrap[i].copy()
            for n in names:
                if n is None: continue
                v = KB[n].value
                if v: p = p + (KB[n].data[i].co - wrap[i]) * v
            out.append(p)
        return out
    front_ids = sorted(range(NV), key=lambda i: -(lump[i] - BF.O).dot(BF.f))[:12]
    def front_pt(f):
        pts = mixed(f, front_ids); cen = sum(pts, Vector()) / len(pts)
        xf = max(lx(p) for p in pts)
        return DEF("mold", f) @ (cen + BF.f * (xf - lx(cen) + 0.0130) + BF.u * 0.006)
    # stroke contact: on the smoothed surface 4 mm ahead of the ridge line, upper flank at +-55 deg from the top
    PHI = {"R": math.radians(35), "L": math.radians(145)}          # angle from +s (near side, camera) around the axis
    def surf(f, s_):
        fx = fx_at(f) + 0.008
        j = min(range(NV), key=lambda j: adiff(A[j], PHI[s_]) + 60.0 * abs(X[j] - fx))
        Dm = DEF("mold", f)
        n_w = (Dm.to_3x3() @ nrm[j]).normalized()
        return Dm @ wrap[j], n_w
    TIP = 0.0095                                                      # fingertip centre-line -> pad surface
    NS = {}
    def stroke_target(f, s_):
        f0_ = f
        if s_ == "R": f = min(f, int(os.environ.get("S4_RSTOP", "618")))     # the right hand's reach ends by the eye
        if s_ == "L": f = min(f, int(os.environ.get("S4_LSTOP", "612")))
        p, n_w = surf(f, s_); bd = beak_dir_w(f)
        fdir = (-n_w * 0.8 - bd * 0.6).normalized()
        pn = (-n_w - fdir * (-n_w).dot(fdir)).normalized()
        NS[(f, s_)] = n_w; NS[(f0_, s_)] = n_w
        return p + n_w * TIP, fdir, pn
    sc.frame_set(548); bd = beak_dir_w(548); C0 = front_pt(548)
    # right hand (VetA): carries + presses with a pinch, then switches to the index fingertip for the near-side stroke
    SHO = {}
    def search_shoulder(rig, s_, tests, base, dirs):
        best = None
        for dv in dirs:
            for dist in (0.24, 0.30, 0.36):
                sh = base + dv.normalized() * dist
                fdh = (base - sh); fdh.z = 0; fdh.normalize()
                place_vet(rig, s_, sh, fdh, 515)
                err = 0.0
                for kind, f, C, fd, pn in tests:
                    if kind == "pinch": pinch_at(rig, s_, f, C, fd, pnorm=pn); e = (pinch_point(rig, s_, f) - C).length
                    else: e = tip_at_robust(rig, s_, f, C, fd, pn, NS.get((f, s_), -pn))
                    err = max(err, e)
                if best is None or err < best[0]: best = (err, sh.copy(), fdh.copy())
        print("SHOULDER", rig.name, "max err mm", round(best[0] * 1000, 1))
        place_vet(rig, s_, best[1], best[2], 515); SHO[s_] = best[1]
        return best
    sc.frame_set(T_S0)
    testsA = [("pinch", f, front_pt(f), -SIDE, -UP) for f in (515, 548, 568)] + [("tip", f) + stroke_target(f, "R") for f in (T_S0, (T_S0 + T_S1) // 2, T_S1)]
    Cs_, fd_, _pn = stroke_target(T_S0, "R")
    dirsA = [UP * a + bd * b + SIDE * c - fd_ * d for a in (0.4, 0.8) for b in (0.2, 0.7) for c in (0.2, 0.7) for d in (0.0, 0.6)]
    search_shoulder(rigA, "R", testsA, Cs_ - fd_ * 0.15, dirsA)
    for f in range(515, T_PRESS1 + 1):
        C = front_pt(f); pinch_at(rigA, "R", f, C, -SIDE, pnorm=-UP); pinch_check(rigA, "R", f, C, "S4")
    Cp = front_pt(T_PRESS1)
    Cs, fd_s, pn_s = stroke_target(T_S0, "R")
    for f in range(T_PRESS1 + 2, T_S0 + 1, 2):                    # lift off the front, arc over to the flank
        u = ease((f - T_PRESS1) / (T_S0 - T_PRESS1))
        C = Cp.lerp(Cs, u) + (UP * 0.6 + bd * 0.4).normalized() * 0.018 * math.sin(math.pi * u)
        fd = (-SIDE).lerp(fd_s, u).normalized(); pn = (-UP).lerp(pn_s, u); pn = (pn - fd * pn.dot(fd)).normalized()
        tip_at(rigA, "R", f, C, fd, pn, w=u); tip_check(rigA, "R", f, C, "S4T")
    # left hand (VetB) comes down from above-front onto the far flank
    sc.frame_set(T_S0); CsL, fdL, pnL = stroke_target(T_S0, "L")
    testsB = [("tip", f) + stroke_target(f, "L") for f in (T_S0, (T_S0 + T_S1) // 2, T_S1)]
    dirsB = [UP * a + bd * b - SIDE * c - fdL * d for a in (0.4, 0.8) for b in (0.2, 0.7) for c in (0.2, 0.7) for d in (0.0, 0.6)]
    search_shoulder(rigB, "L", testsB, CsL - fdL * 0.17, dirsB)
    for f in range(564, T_S0 + 1, 2):
        u = ease((f - 564) / (T_S0 - 564))
        C = CsL + ((SHO["L"] - CsL).normalized() * 0.15 + UP * 0.05) * (1 - u)
        tip_at_robust(rigB, "L", f, C, fdL, pnL, NS[(T_S0, "L")]); tip_check(rigB, "L", f, C, "S4L")
    for f in range(T_S0, T_S1 + 1, 2):
        for rg, s_, tag in ((rigA, "R", "S4R"), (rigB, "L", "S4L")):
            C, fd, pn = stroke_target(f, s_); tip_at_robust(rg, s_, f, C, fd, pn, NS[(f, s_)]); tip_check(rg, s_, f, C, tag)
    # a last press at the end of the stroke, then both lift away (up + forward, out of frame)
    for f in range(T_S1 + 2, 646, 2):
        for rg, s_, tag in ((rigA, "R", "S4R"), (rigB, "L", "S4L")):
            C, fd, pn = stroke_target(T_S1, s_); tip_at_robust(rg, s_, f, C, fd, pn, NS[(T_S1, s_)]); tip_check(rg, s_, f, C, tag)
    for f in range(646, 700, 2):
        u = ease((f - 646) / 52.0)
        for rg, s_, tag, sd in ((rigA, "R", "S4R", 1), (rigB, "L", "S4L", -1)):
            C, fd, pn = stroke_target(T_S1, s_)
            C = C + (UP * 0.004 + (SHO[s_] - C).normalized() * 0.15) * u      # retract toward the shoulder, out of frame
            tip_at_robust(rg, s_, f, C, fd, pn, NS[(T_S1, s_)]); tip_check(rg, s_, f, C, tag + "U")
    # camera: 3/4 macro from the eagle's side and a little above (both hands + the whole mould readable)
    bk = DEF("head", 600) @ STUMP_FRONT
    BKc = bk - bd * 0.012                                                     # the beak's middle: frame centre
    cam_key(515, BKc + SIDE * 0.95 + UP * 0.22 - bd * 0.02, BKc + bd * 0.06 + UP * 0.06, 35, 11)   # sleeved arm comes in
    cam_key(556, BKc + SIDE * 0.44 + UP * 0.10 - bd * 0.02, BKc + bd * 0.01 + UP * 0.01, 40, 11)
    cam_key(590, BKc + (SIDE * 0.36 + UP * 0.08) * 1.15, BKc, 45, 11)                            # beak big and centred
    # (no 640 key: it made the camera nearly stop at f641-643, which mpdecimate dropped; 590->700 is one smooth Hermite move, see S4_SMOOTH)
    cam_key(700, BKc + (SIDE * 0.32 + UP * 0.06) * 1.15, BKc, 45, 11)
    cam_key(763, BKc + SIDE * 0.26 + bd * 0.04 + UP * 0.05, BKc, 45, 11)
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
VETB_WIN = []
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
    VETB_WIN.append((566, 764))
    if cuffA: key_windows(cuffA, [(515, 764), (965, 1135), (1160, 1296)])
    # ---- glue: Adam's left hand brings the dental-glue syringe; the needle traces the seam, a clear bead follows it
    # seam = the outer arch of the fracture line (eagle-local), offset 0.8 mm outward
    cz = (top_u(X_BREAK) + bot_u(X_BREAK)) / 2
    def a_from_bottom(q): return (math.atan2(q.z - cz, q.y) + math.pi / 2) % (2 * math.pi)
    sp_ = sorted(SEAM, key=a_from_bottom)
    sp_ = [q for q in sp_ if q.z > bot_u(X_BREAK) + 0.0025]            # the lower edge (gape) is not glued
    seam = []
    for q in sp_[::2]:
        nv = Vector((0, q.y, q.z - cz)); nv = nv.normalized() if nv.length > 1e-6 else Vector((0, 0, 1))
        seam.append(BF.w(q.x, q.y + nv.y * 0.0009, q.z + nv.z * 0.0009))
    print("GLUE seam points", len(seam))
    cu = bpy.data.curves.new("Glue_bead", 'CURVE'); cu.dimensions = '3D'
    sp = cu.splines.new('POLY'); sp.points.add(len(seam) - 1)
    for i, p in enumerate(seam): sp.points[i].co = (p.x, p.y, p.z, 1)
    cu.bevel_depth = 0.0011; cu.bevel_resolution = 4; cu.use_fill_caps = True
    bead = bpy.data.objects.new("Glue_bead", cu); sc.collection.objects.link(bead)
    bead.data.materials.append(mat("Dental_glue", (0.93, 0.95, 1.0, 1), 0.06, spec=0.8, coat=0.8))
    glue_subtle(cu)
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
    key_windows(syr, [(1262, 1352)]); key_windows(bodyB, VETB_WIN + [(1262, 1352)])
    if cuffB: key_windows(cuffB, [(1262, 1352)])
    # cameras: S7 profile macro; S8 a lower 3/4 angle; both keep the whole beak + fingertips inside the frame
    SF = DEF("head", 1076) @ STUMP_FRONT; bd = beak_dir_w(1076)
    S7D = (-SIDE * 0.72 + bd * 0.70).normalized()                       # S7 from the eagle's OTHER side, front 3/4
    def pc(f, dist, fw, up, lens=45, tg=None):
        cam_key(f, SF + S7D * dist + bd * fw + UP * up, tg if tg is not None else SF + bd * 0.012, lens, 13)
    pc(965, 0.44, 0.02, 0.07, tg=SF + bd * 0.045); pc(1010, 0.34, 0.0, 0.06, tg=SF + bd * 0.025)
    pc(1076, 0.27, -0.02, 0.05); pc(1159, 0.28, -0.03, 0.06)
    SF8 = DEF("head", 1243) @ STUMP_FRONT
    cam_key(1160, SF8 + SIDE * 0.46 + bd * 0.02 + UP * 0.07, SF8 + bd * 0.05, 45, 13)
    cam_key(1200, SF8 + SIDE * 0.34 - bd * 0.01 + UP * 0.06, SF8 + bd * 0.03, 45, 13)
    cam_key(1243, SF8 + SIDE * 0.27 - bd * 0.02 + UP * 0.05, SF8 + bd * 0.015, 45, 13)
    cam_key(1300, SF8 + SIDE * 0.22 + bd * 0.05 + UP * 0.07, SF8, 45, 13)       # (a lower key put the glue hand in silhouette)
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
    for m_ in me.materials:                                          # matte fish skin (the model ships metallic chrome)
        if not m_: continue
        bb = [n for n in m_.node_tree.nodes if n.type == 'BSDF_PRINCIPLED']
        if bb and bb[0].inputs["Metallic"].default_value > 0.5:
            b0 = bb[0]; b0.inputs["Metallic"].default_value = 0.1; b0.inputs["Roughness"].default_value = 0.42
            b0.inputs["Coat Weight"].default_value = 0.25; b0.inputs["Coat Roughness"].default_value = 0.2
            bc = b0.inputs["Base Color"]
            if bc.links:
                mx = m_.node_tree.nodes.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 1.0
                m_.node_tree.links.new(bc.links[0].from_socket, mx.inputs[6]); mx.inputs[7].default_value = (0.85, 0.9, 0.7, 1)
                m_.node_tree.links.new(mx.outputs[2], bc)
    for m_ in me.materials:
        if m_ and m_.name.startswith("Material"): trout_skin(m_)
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
    # the fish lies on a river rock ledge (Poly Haven boulder_01) in front of the eagle
    log = ob("Perch_enclosure")
    if log.animation_data: log.animation_data_clear()
    bpy.context.view_layer.update()
    bb = [v.co.copy() for v in fish.data.vertices]; fz = min(p.z for p in bb)
    belly = [p for p in bb if p.z < fz + 0.004]
    import mathutils.bvhtree as bvt
    def eagle_in_rock(ro, frames=(1500, 1556, 1568, 1640, 1652, 1690)):
        Rw = [ro.matrix_world @ v.co for v in ro.data.vertices]; t_ = bvt.BVHTree.FromPolygons(Rw, [tuple(p.vertices) for p in ro.data.polygons])
        dv = Vector((0.013, 0.007, 1.0)).normalized(); n_in = 0
        for f in frames:
            sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
            e_ = E.evaluated_get(dg); m_ = e_.to_mesh(); Pw = [e_.matrix_world @ v.co for v in list(m_.vertices)[::5]]; e_.to_mesh_clear()
            for q in Pw:
                if t_.find_nearest(q)[3] is None or t_.find_nearest(q)[3] > 0.3: continue
                hits = 0; o_ = q.copy()
                for _ in range(30):
                    h = t_.ray_cast(o_, dv)
                    if h[0] is None: break
                    hits += 1; o_ = h[0] + dv * 1e-6
                n_in += hits % 2
        return n_in
    best = None
    bdl = beak_dir_w(1568); bdl.z = 0; bdl.normalize()
    for sh in (0.03, 0.05, 0.07):
        for sc_ in (0.27, 0.22, 0.18):
            for yw in (0.9, 2.4, 4.0, 5.5):
                ledge = seat_ledge(belly, None, scale=sc_, yaw=yw, shift=bdl * sh)
                n_in = eagle_in_rock(ledge) + eagle_in_rock(bpy.data.objects["S9_rock_ledge_base"])
                print("LEDGE_TRY shift", sh, "scale", sc_, "yaw", yw, "eagle verts inside", n_in)
                if best is None or n_in < best[0]: best = (n_in, sc_, yw, sh)
                if n_in == 0: break
            if best[0] == 0: break
        if best[0] == 0: break
    ledge = seat_ledge(belly, None, scale=best[1], yaw=best[2], shift=bdl * best[3]); print("LEDGE_CHOSEN", best)
    for ro in (bpy.data.objects["S9_rock_ledge_base"],):
        fr_ = foam_ring(ro, ENV["Wz"])
        if fr_: key_windows(fr_, [(1389, END + 1)])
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
    key_windows(fish, [(1389, END + 1)]); key_windows(log, [])
    # nothing of the eagle may sit inside the rocks (tail, wing tips, breast): report it
    dg = bpy.context.evaluated_depsgraph_get()
    for f in (1395, 1500, 1560, 1600, 1660, 1735):
        sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get()
        e_ = E.evaluated_get(dg); m_ = e_.to_mesh(); Pw = [e_.matrix_world @ v.co for v in list(m_.vertices)[::7]]; e_.to_mesh_clear()
        for ro in (ledge, bpy.data.objects["S9_rock_perch"]):
            import mathutils.bvhtree as bvt
            Rw = [ro.matrix_world @ v.co for v in ro.data.vertices]; t_ = bvt.BVHTree.FromPolygons(Rw, [tuple(p.vertices) for p in ro.data.polygons])
            n_in = 0
            for q in Pw:
                hits = 0; o_ = q.copy()
                for _ in range(30):
                    h = t_.ray_cast(o_, Vector((0.013, 0.007, 1.0)).normalized())
                    if h[0] is None: break
                    hits += 1; o_ = h[0] + Vector((0.013, 0.007, 1.0)).normalized() * 1e-6
                n_in += hits % 2
            print("ROCK_CHECK f", f, ro.name, "eagle verts inside (1/7 sample)", n_in)
    # cameras: 1389-1548 medium on the head with the new beak (log and fish below frame); 1549+ close on the eating
    hc = DEF("head", 1420) @ HEAD_C; bd = beak_dir_w(1420)
    BC9 = DEF("body", 1389) @ Vector((HIP.x, HIP.y, 0.40))
    cam_key(1389, BC9 + SIDE * 1.50 + bd * 1.30 + UP * 0.75, BC9 - UP * 0.10, 30, 9)    # high wide, looking down at the river
    cam_key(1430, BC9 + SIDE * 1.30 + bd * 1.15 + UP * 0.70, BC9.lerp(hc, 0.4), 33, 9)
    cam_key(1490, hc + SIDE * 0.40 + bd * 0.62 - UP * 0.12, hc - UP * 0.04, 38, 9)        # arcs to a low front 3/4
    cam_key(1548, hc + SIDE * 0.28 + bd * 0.62 - UP * 0.16, hc - UP * 0.04, 40, 9)
    hu = DEF("head", 1600) @ HEAD_C
    e0 = gmid.lerp(hu, 0.5)
    cam_key(1549, gmid + bd * 0.30 + SIDE * 0.18 - UP * 0.01, e0, 38, 10)    # from the fish's side, looking up at the beak
    cam_key(1640, gmid + bd * 0.28 + SIDE * 0.06 - UP * 0.01, e0, 38, 10)
    cam_key(1735, gmid + bd * 0.30 - SIDE * 0.06 + UP * 0.01, e0 + UP * 0.02, 38, 10)
    return dict(fish=fish, chunks=chunks, log=log)

S4 = shot4(); print("S4 OK")
if os.environ.get("ONLY_S4"):
    for tag in ("S4", "S4T", "S4R", "S4L", "S4RU", "S4LU"):
        es = [x[2] for x in PINCH_ERR if x[0] == tag]
        if es: print("PINCH_ERR", tag, "max mm", max(es), "dropped", [x[1] for x in PINCH_ERR if x[0] == tag + "_drop"])
    fast(False); key_windows(ob("VetB.body"), [(566, 764)]); finish_cam()
    key_windows(BEAK["tip"], [(1160, END + 1)]); key_windows(ob("Glue_syringe"), [])
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True); raise SystemExit
S5 = shot5(); print("S5 OK")
S6 = shot6(); print("S6 OK")
S78 = shot78(); print("S78 OK")
S9 = shot9(); print("S9 OK")
for tag in ("S4", "S4T", "S4R", "S4L", "S4RU", "S4LU", "S7", "S8", "LIFT"):
    es = [x[2] for x in PINCH_ERR if x[0] == tag]
    if es: print("PINCH_ERR", tag, "max mm", max(es), "worst", sorted([x for x in PINCH_ERR if x[0] == tag], key=lambda x: -x[2])[:4],
                 "dropped", [x[1] for x in PINCH_ERR if x[0] == tag + "_drop"])

# vets: only visible in their windows (set in shot78)
for o in ("Perch_enclosure",):
    pass
# ------------------------------------------------------------------ finish: camera, sun, misc visibility, VO
finish_cam()
CAM.data.clip_end = 3000.0                                    # the landscapes run to the horizon
# S4_SMOOTH: 590->700 as a Hermite segment that keeps the incoming/outgoing camera speed (no ease-in/out stall mid-shot)
for fc in _fcurves(CAM.animation_data.action):
    if fc.data_path != "location": continue
    m0 = fc.evaluate(590) - fc.evaluate(589); m1 = fc.evaluate(701) - fc.evaluate(700)
    K = {int(round(k.co.x)): k for k in fc.keyframe_points}; xs = sorted(K)
    pa = xs[xs.index(590) - 1]; nb = xs[xs.index(700) + 1] if xs.index(700) + 1 < len(xs) else 760
    a, b = K[590], K[700]
    for k in (a, b): k.handle_left_type = 'FREE'; k.handle_right_type = 'FREE'
    a.handle_right = (590 + 110 / 3, a.co.y + m0 * 110 / 3); a.handle_left = (590 - (590 - pa) / 3, a.co.y - m0 * (590 - pa) / 3)
    b.handle_left = (700 - 110 / 3, b.co.y - m1 * 110 / 3); b.handle_right = (700 + (nb - 700) / 3, b.co.y + m1 * (nb - 700) / 3)
    fc.update()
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
# S4 coast: the 608-640 bump ends at full speed; instead of stopping dead at f640 (mpdecimate dropped f627-643)
# the offset coasts on and decays (tau 8 frames), holds to the S4/S5 cut and is zeroed on the cut frame 764
_v = offs[640] - offs[639]
for f in range(641, 764): offs[f] = _v * 8.0 * (1 - math.exp(-(f - 640) / 8.0))
offs[764] = Vector()
# the bump's turnaround (~f624) has zero orbit speed: a 5 mm vertical bob (zero with zero slope at both ends) keeps f612-636 moving
for f in range(612, 637):
    u = (f - 612) / 24; offs[f] = offs[f] + Vector((0, 0, 0.005 * math.sin(2 * math.pi * u) * math.sin(math.pi * u) ** 2))
for f in sorted(offs):
    if 1 <= f <= END:
        CAM.delta_location = offs[f]; CAM.keyframe_insert("delta_location", frame=f)
for fc in _fcurves(CAM.animation_data.action):
    if fc.data_path == "delta_location":
        ks = list(fc.keyframe_points)
        for i, kp in enumerate(ks):
            nxt = ks[i + 1].co.x if i + 1 < len(ks) else None
            kp.interpolation = 'LINEAR' if (nxt is not None and nxt == kp.co.x + 1 and kp.co.x != 763) else 'CONSTANT'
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
sc.render.motion_blur_position = 'START'        # the shutter never reaches back across a hard cut (no ghost of the previous shot)
sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = "//render/EagleBeak_v103_####"
sc.frame_set(1)
for im in bpy.data.images:
    if im.source == 'FILE' and not im.packed_file and im.filepath:
        try: im.pack()
        except Exception as ex: print("PACK_FAIL", im.name, ex)
print("IMAGES_UNPACKED", [im.name for im in bpy.data.images if im.source == 'FILE' and not im.packed_file])
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
print("V103_SAVED", OUT)
