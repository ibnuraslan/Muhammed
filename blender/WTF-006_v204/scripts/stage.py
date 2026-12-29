# exec'd from film.py: the cross-section stage (SET_C, sky-blue cyc at y 42). MAIN's own meshes at rest, cut at the midline plane
# (camera side removed); the cut faces read as solid peach caps (back faces shaded flat). Oesophagus, stomach (cut open), spine,
# the key pile (rigid-body drop inside the stomach's far half), ulcers, scope tube + LED tip + forceps.
D = V((0, 40, 0))
MRIG.data.pose_position = 'REST'
for w in WARPS: w.strength = 0.7
for kb_ in (MBODY.data.shape_keys.key_blocks if MBODY.data.shape_keys else []):
    if kb_.name != 'Basis': kb_.value = 0.0
# v202 (director): the cut-away must read as MAIN -> his real head stays whole (moustache, hair, eyes), mouth open for the scope
OPEN = {'vis_O': 0.5}
for k_, v_ in OPEN.items():
    if MBODY.data.shape_keys and k_ in MBODY.data.shape_keys.key_blocks: MBODY.data.shape_keys.key_blocks[k_].value = v_
mouth_z = sum((OB['Main_MouthBag'].matrix_world @ v.co).z for v in OB['Main_MouthBag'].data.vertices) / len(OB['Main_MouthBag'].data.vertices)
Z_HEAD = mouth_z - 0.075          # above this the meshes are not cut (whole head); below it the midline section
vl.update(); dg = bpy.context.evaluated_depsgraph_get()
YC = (MRIG.matrix_world @ MRIG.pose.bones[P + 'Head'].head).y
def restp(b): return MRIG.matrix_world @ MRIG.pose.bones[P + b].head + D
PL_Y = YC + D.y
def cap_material(m, hexc, emit=0.12):
    m2 = m.copy(); m2.name = m.name + '_cut'; N = m2.node_tree.nodes; L = m2.node_tree.links
    out = [n for n in N if n.type == 'OUTPUT_MATERIAL'][0]
    lk = [l for l in L if l.to_node == out and l.to_socket.name == 'Surface']
    if not lk: return m2
    src = lk[0].from_socket
    cap = N.new('ShaderNodeBsdfPrincipled'); cap.inputs['Base Color'].default_value = (*srgb(hexc), 1)
    cap.inputs['Roughness'].default_value = 0.55; cap.inputs['Emission Color'].default_value = (*srgb(hexc), 1); cap.inputs['Emission Strength'].default_value = emit
    g = N.new('ShaderNodeNewGeometry'); mx = N.new('ShaderNodeMixShader')
    L.new(g.outputs['Backfacing'], mx.inputs[0]); L.new(src, mx.inputs[1]); L.new(cap.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    return m2
def cut(o, keep_cap=True, renorm=False, keep_head=False):
    bm = bmesh.new(); bm.from_mesh(o.data); mw = o.matrix_world
    if renorm: bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=mw.inverted() @ V((0, PL_Y, 0)),
                           plane_no=(mw.inverted().to_3x3() @ V((0, 1, 0))).normalized(), clear_inner=not keep_head)
    if keep_head:
        dead = [f for f in bm.faces if (mw @ f.calc_center_median()).y < PL_Y and (mw @ f.calc_center_median()).z < Z_HEAD]
        bmesh.ops.delete(bm, geom=dead, context='FACES')
    bm.to_mesh(o.data); bm.free()
CAPC = {'Main_Body': '#F2A48C', 'Main_Shirt': '#F2A48C', 'Main_Trousers': '#F2A48C', 'Main_Hair': '#4A3426', 'Main_TeethUpper': '#F4EFE6',
        'Main_TeethLower': '#F4EFE6', 'Main_Tongue': '#D96A72', 'Main_MouthBag': '#B84E5A', 'Main_Eye_L': '#FFFFFF', 'Main_Eye_R': '#FFFFFF'}
STG = {}
for nm, cc in CAPC.items():
    src = OB[nm]; e = src.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e)
    if nm.startswith('Main_Eye'):          # procedural iris uses object coordinates -> keep the eye's own transform (blank-eye fix)
        o = obj('ST_' + nm[5:], me, C_ST); M0 = Matrix.Translation(D) @ src.matrix_world
        c0 = M0 @ (sum((v.co for v in me.vertices), V()) / len(me.vertices))
        o.matrix_world = Matrix.Translation(c0) @ Matrix.Rotation(math.radians(-38), 4, 'Z') @ Matrix.Translation(-c0) @ M0   # glance toward the camera side
    else:
        me.transform(src.matrix_world); me.transform(Matrix.Translation(D))
        o = obj('ST_' + nm[5:], me, C_ST)
    for i, m in enumerate(me.materials):
        if m and not nm.startswith('Main_Eye'): me.materials[i] = cap_material(m, cc)   # eyes keep iris + cornea (blank-eye fix)
    cut(o, renorm=nm not in ('Main_Hair', 'Main_Eye_L', 'Main_Eye_R'), keep_head=True); STG[nm] = o
for k_ in OPEN:
    if MBODY.data.shape_keys and k_ in MBODY.data.shape_keys.key_blocks: MBODY.data.shape_keys.key_blocks[k_].value = 0.0
BODY_VS = [v.co.copy() for n_ in ('Main_Body', 'Main_Shirt', 'Main_Trousers') for v in STG[n_].data.vertices]
MRIG.data.pose_position = 'POSE'
for w in WARPS: w.strength = 1.0
def prof(z, band=0.012):
    xs = [v.x for v in BODY_VS if abs(v.z - z) < band and v.y < PL_Y + 0.03]
    return (min(xs), max(xs)) if xs else (None, None)
mouth_z = sum((OB['Main_MouthBag'].matrix_world @ v.co).z for v in OB['Main_MouthBag'].data.vertices) / len(OB['Main_MouthBag'].data.vertices)
HEADP, NECKP, SP2, SP1, SP0, HIPS = (restp(b) for b in ('Head', 'Neck', 'Spine2', 'Spine1', 'Spine', 'Hips'))
bk_m, fr_m = prof(mouth_z)
print('STAGE mouth', mouth_z, bk_m, fr_m, 'neck', NECKP.z, 'sp2', SP2.z, 'sp1', SP1.z, 'sp0', SP0.z, 'hips', HIPS.z)
def xin(z, t):
    b, f = prof(z); return b + (f - b) * t
# oesophagus path (x, z) at the midline plane
zc = SP1.z - 0.03
OES = [V((fr_m + 0.004, PL_Y, mouth_z)), V((fr_m - 0.03, PL_Y, mouth_z - 0.004)), V((fr_m - 0.075, PL_Y, mouth_z - 0.03)),
       V((xin(NECKP.z, 0.42), PL_Y, NECKP.z)), V((xin(SP2.z + 0.08, 0.36), PL_Y, SP2.z + 0.08)), V((xin(SP2.z, 0.36), PL_Y, SP2.z)),
       V((xin(zc + 0.05, 0.40), PL_Y, zc + 0.05)), V((xin(zc, 0.45), PL_Y, zc))]
def catmull(pts, n=10):
    out = []
    P_ = [pts[0] + (pts[0] - pts[1])] + pts + [pts[-1] + (pts[-1] - pts[-2])]
    for i in range(1, len(P_) - 2):
        p0, p1, p2, p3 = P_[i - 1], P_[i], P_[i + 1], P_[i + 2]
        for k in range(n):
            t = k / n
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(pts[-1]); return out
def tube_mesh(name, pts, radii, mat, c=C_ST, thick=0.004, rings=24):
    """a tube along pts with per-point radius (frames from a fixed up = +Y = the cut normal, so the cut is clean)"""
    bm = bmesh.new(); rs = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        a = V((0, 1, 0)); b = t.cross(a).normalized(); a = b.cross(t).normalized()
        ring = [bm.verts.new(p + (a * math.cos(2 * math.pi * k / rings) + b * math.sin(2 * math.pi * k / rings)) * radii[i]) for k in range(rings)]
        rs.append(ring)
    for i in range(len(rs) - 1):
        for k in range(rings): bm.faces.new((rs[i][k], rs[i][(k + 1) % rings], rs[i + 1][(k + 1) % rings], rs[i + 1][k]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); o = obj(name, me, c); smooth(o); me.materials.append(mat)
    cut(o)
    so = o.modifiers.new('Sol', 'SOLIDIFY'); so.thickness = thick; so.offset = 1.0; so.use_rim = True
    return o
def lining_mat(name, hexc, hexc2):
    m = mat_basic(name, hexc, 0.28, coat=0.5); N = m.node_tree.nodes; L = m.node_tree.links; Pn = N['Principled BSDF']
    wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 9.0; wv.inputs['Distortion'].default_value = 6.0; wv.wave_type = 'BANDS'
    tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], wv.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; L.new(wv.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], Pn.inputs['Normal'])
    cr = N.new('ShaderNodeMix'); cr.data_type = 'RGBA'; L.new(wv.outputs['Fac'], cr.inputs['Factor'])
    cr.inputs[6].default_value = (*srgb(hexc), 1); cr.inputs[7].default_value = (*srgb(hexc2), 1); L.new(cr.outputs[2], Pn.inputs['Base Color'])
    return m
oes_m = lining_mat('Oesophagus', '#F07C82', '#F7A2A2'); sto_m = lining_mat('Stomach', '#F06E7A', '#FFA3A8')
OES_PTS = catmull(OES, 8)
OESO = tube_mesh('ST_Oesophagus', OES_PTS, [0.010 + 0.002 * math.sin(i) for i in range(len(OES_PTS))], oes_m, thick=0.003)
# stomach: a J in the midline plane, clamped inside the torso
z0 = zc; zb = SP0.z - 0.02
def sx(z, t):
    b, f = prof(z); return b + (f - b) * t
ST_CTRL = [V((sx(z0, 0.45), PL_Y, z0)), V((sx(z0 - 0.04, 0.42), PL_Y, z0 - 0.04)), V((sx(z0 - 0.10, 0.45), PL_Y, z0 - 0.10)),
           V((sx(zb + 0.02, 0.52), PL_Y, zb + 0.02)), V((sx(zb, 0.66), PL_Y, zb)), V((sx(zb + 0.04, 0.76), PL_Y, zb + 0.045))]
ST_PTS = catmull(ST_CTRL, 8)
nS = len(ST_PTS)
def srad(i):
    t = i / (nS - 1); return 0.022 + 0.048 * math.sin(math.pi * min(1.0, t * 1.15)) ** 0.8 if t < 0.92 else 0.022
STOM = tube_mesh('ST_Stomach', ST_PTS, [srad(i) for i in range(nS)], sto_m, thick=0.006)
# spine: cream vertebrae + blue-white discs along the back
bone_m = mat_basic('ST_Bone', '#F3E6C8', 0.45, coat=0.2); disc_m = mat_basic('ST_Disc', '#BFE3F2', 0.4)
zz = HIPS.z + 0.02
while zz < NECKP.z + 0.06:
    b, f = prof(zz); x = b + 0.035
    for h_, r_, m_, dz in ((0.017, 0.018, bone_m, 0.0), (0.005, 0.016, disc_m, 0.011)):
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=r_, depth=h_, location=(x + 0.006, PL_Y, zz + dz))
        cy = bpy.context.active_object; link_to(cy, C_ST); cy.data.materials.append(m_)
        bv = cy.modifiers.new('B', 'BEVEL'); bv.width = 0.004; bv.segments = 3; smooth(cy)
        bpy.ops.object.modifier_apply(modifier='B'); cut(cy); cy.name = 'ST_Vert'
    zz += 0.022
# ---- the pile: rigid-body drop into the stomach's far half, against a wall at the cut plane
STb = STOM.evaluated_get(bpy.context.evaluated_depsgraph_get())
bottom = min(ST_PTS, key=lambda p: p.z); low_i = ST_PTS.index(bottom)
PILE = []
def seg_d(p):
    best = (9, 0)
    for i in range(nS - 1):
        a_, b_ = ST_PTS[i], ST_PTS[i + 1]; ab = b_ - a_; t = max(0.0, min(1.0, (p - a_).dot(ab) / ab.length_squared))
        d_ = (p - (a_ + ab * t)).length
        if d_ < best[0]: best = (d_, i + t)
    return best
def inside(vs):
    for p in vs:
        if p.y < PL_Y + 0.0025: return False
        d_, it = seg_d(p)
        if d_ > srad(min(nS - 1, int(round(it)))) - 0.006: return False
    return True
placed = []
for i in range(32):
    o_ = make_key(f'PileKey{i:02d}', i, C_ST, 0.85) if i < 30 else make_magnet(f'PileMag{i - 30}', C_ST)
    best = None
    for tr in range(260):
        pidx = max(1, min(nS - 2, low_i + rnd.randint(-7, 6))); pc = ST_PTS[pidx]
        loc = V((pc.x + rnd.uniform(-0.04, 0.04), PL_Y + rnd.uniform(0.006, 0.05), pc.z + rnd.uniform(-0.05, 0.05)))
        nrm = V((rnd.uniform(-0.6, 0.6), -1.0, rnd.uniform(-0.6, 0.6))).normalized()
        q = nrm.to_track_quat('Z', 'Y') @ Quaternion((0, 0, 1), rnd.uniform(0, 6.283))
        M = Matrix.Translation(loc) @ q.to_matrix().to_4x4() @ Matrix.Scale(o_.scale.x, 4)
        vs = [M @ v.co for v in o_.data.vertices]
        if not inside(vs): continue
        bv_ = BVHTree.FromPolygons(vs, [p_.vertices[:] for p_ in o_.data.polygons])
        if any(bv_.overlap(b2) for b2 in placed): continue
        sc_ = loc.z + (loc.y - PL_Y) * 0.4
        if best is None or sc_ < best[0]: best = (sc_, M, bv_)
    if best is None:
        OB.remove(o_); continue
    o_.matrix_world = best[1]; placed.append(best[2]); PILE.append(o_)
print('PILE z', min(o_.location.z for o_ in PILE), max(o_.location.z for o_ in PILE), 'stomach bottom', bottom.z)
# ulcers: 3 glossy red patches on the inner wall near the pile (ray from the pile centre outward)
ulc_m = mat_basic('Ulcer', '#E3243B', 0.22, coat=0.6)
bvh = BVHTree.FromObject(STOM, bpy.context.evaluated_depsgraph_get())
PC = sum((o_.location for o_ in PILE), V()) / len(PILE)
ULC = []
for k, ang in enumerate((-50, 20, 160)):
    d_ = V((math.cos(math.radians(ang)), 0.25, math.sin(math.radians(ang)))).normalized()
    hit = bvh.ray_cast(PC + V((0, 0.01, 0.05)), d_)
    if hit[0] is None: continue
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.009, location=hit[0] - hit[1] * 0.004); u = bpy.context.active_object
    u.scale = (1.0, 1.0, 0.25); u.rotation_euler = hit[1].to_track_quat('Z', 'Y').to_euler(); link_to(u, C_ST); u.name = f'ST_Ulcer{k}'
    u.data.materials.append(ulc_m); smooth(u); ULC.append(u)
# ---- scope: tube path from outside (front-above the face) through the mouth down to the stomach
scope_m = mat_basic('ScopeBlack', '#22262C', 0.3, coat=0.4); tipm = mat_basic('ScopeTip', '#9AA4AE', 0.25, 1.0)
ledm = emit_mat('ScopeLED', '#F4FBFF', 30.0)
entry = OES[0]
far_out = entry + V((0.45, 0, 0.42))
SC_PATH = catmull([far_out, entry + V((0.18, 0, 0.12)), entry + V((0.05, 0, 0.01))] + OES[:] + [V((sx(z0 - 0.06, 0.47), PL_Y, z0 - 0.06)), PC + V((0.0, -0.004, 0.035))], 10)
cum = [0.0]
for i in range(1, len(SC_PATH)): cum.append(cum[-1] + (SC_PATH[i] - SC_PATH[i - 1]).length)
SLEN = cum[-1]; S_MOUTH = cum[[i for i, p in enumerate(SC_PATH) if (p - entry).length < 1e-6][0]] if any((p - entry).length < 1e-6 for p in SC_PATH) else SLEN * 0.35
def at_s(s):
    s = max(0.0, min(SLEN, s))
    for i in range(1, len(cum)):
        if cum[i] >= s:
            t = (s - cum[i - 1]) / max(1e-9, cum[i] - cum[i - 1]); p = SC_PATH[i - 1].lerp(SC_PATH[i], t)
            return p, (SC_PATH[i] - SC_PATH[i - 1]).normalized()
    return SC_PATH[-1], (SC_PATH[-1] - SC_PATH[-2]).normalized()
cu = bpy.data.curves.new('ScopeTube', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0055; cu.bevel_resolution = 4
spl = cu.splines.new('POLY'); spl.points.add(len(SC_PATH) - 1)
for i, p in enumerate(SC_PATH): spl.points[i].co = (*p, 1)
cu.bevel_factor_mapping_end = 'SPLINE'; cu.use_fill_caps = True
TUBE = obj('ST_ScopeTube', cu, C_ST); cu.materials.append(scope_m)
bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0068, depth=0.02); TIP = bpy.context.active_object; TIP.name = 'ST_ScopeTip'
TIP.data.transform(Matrix.Translation(V((0, 0, -0.008)))); TIP.data.materials.append(tipm); link_to(TIP, C_ST)
bpy.ops.mesh.primitive_circle_add(vertices=24, radius=0.0042, fill_type='NGON', location=(0, 0, 0.0021)); led = bpy.context.active_object
led.name = 'ST_ScopeLED'; led.data.materials.append(ledm); link_to(led, C_ST); led.parent = TIP
lt = OB.new('ST_ScopeLight', bpy.data.lights.new('ST_ScopeLight', 'SPOT')); C_ST.objects.link(lt); lt.data.energy = 2.5
lt.data.spot_size = math.radians(70); lt.data.shadow_soft_size = 0.004; lt.data.color = (1, 0.97, 0.92); lt.parent = TIP; lt.location = (0, 0, 0.004)
lt.rotation_euler = (math.radians(180), 0, 0)   # spot points -Z local -> flip to +Z (forward)
TIP.rotation_mode = 'QUATERNION'
# forceps jaws (two thin steel blades on a hinge at the tip front)
JAW = []
for sgn in (1, -1):
    bm = bmesh.new()
    pts = [(0, -0.0012, 0), (0.0, 0.0012, 0), (0.0011 * sgn * 0 + 0.0, 0.0008, 0.011), (0.0, -0.0008, 0.011)]
    vs = [bm.verts.new(p) for p in pts]; f_ = bm.faces.new(vs)
    ex = bmesh.ops.extrude_face_region(bm, geom=[f_]); [setattr(v, 'co', v.co + V((0.0016 * sgn, 0, 0))) for v in ex['geom'] if isinstance(v, bmesh.types.BMVert)]
    me = bpy.data.meshes.new('Jaw'); bm.to_mesh(me); bm.free(); j = obj(f'ST_Jaw{"A" if sgn > 0 else "B"}', me, C_ST); j.data.materials.append(tipm)
    jp = OB.new(j.name + 'Hinge', None); C_ST.objects.link(jp); jp.parent = TIP; j.parent = jp; JAW.append((jp, j, sgn))
def key_scope(f, s, jaw_ext=0.0, jaw_open=0.0):
    p, t = at_s(s)
    cu.bevel_factor_end = max(0.0, min(1.0, s / SLEN)); cu.keyframe_insert('bevel_factor_end', frame=f)
    TIP.location = p; TIP.rotation_quaternion = t.to_track_quat('Z', 'Y'); TIP.keyframe_insert('location', frame=f); TIP.keyframe_insert('rotation_quaternion', frame=f)
    for jp, j, sgn in JAW:
        jp.location = (0.0012 * sgn, 0, 0.002 + jaw_ext); jp.rotation_euler = (0, math.radians(sgn * jaw_open), 0)
        jp.keyframe_insert('location', frame=f); jp.keyframe_insert('rotation_euler', frame=f)
