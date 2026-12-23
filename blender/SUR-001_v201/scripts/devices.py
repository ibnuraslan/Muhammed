# exec'd from film.py: highlight devices (one named object at a time, on its word), ward lights + time of day, logo decals.
def glow_mat(name, hexc, strength=8.0, alpha_key=None, outline=False):
    """emission; outline=True -> back faces emit, front faces transparent (inverted-hull outline). 'AMT' value node = strength mult."""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*srgb(hexc), 1); e.inputs['Strength'].default_value = strength
    tr = N.new('ShaderNodeBsdfTransparent'); amt = N.new('ShaderNodeValue'); amt.name = 'AMT'; amt.outputs[0].default_value = 1.0
    fac = amt.outputs[0]
    if outline:
        g = N.new('ShaderNodeNewGeometry')                      # displaced shell: only its far (back-facing) side emits -> a rim
        mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
        L.new(g.outputs['Backfacing'], mu.inputs[0]); L.new(amt.outputs[0], mu.inputs[1]); fac = mu.outputs[0]
    mx = N.new('ShaderNodeMixShader'); L.new(fac, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs[0]); return m
def key_amt(m, keys):
    s = m.node_tree.nodes['AMT'].outputs[0]
    for f, v in keys: s.default_value = v; s.keyframe_insert('default_value', frame=f)
def on_off(f0, f1, r=10, peak=1.0):
    return [(1, 0.0), (f0, 0.0), (f0 + r, peak), (f1 - r, peak), (f1, 0.0)]
def hull(src, name, thick, mat, parent=None):
    o = OB.new(name, src.data); C_DEV.objects.link(o); o.parent = src.parent; o.matrix_parent_inverse = src.matrix_parent_inverse.copy()
    o.matrix_basis = src.matrix_basis.copy()
    if src.parent_type == 'BONE': o.parent_type = 'BONE'; o.parent_bone = src.parent_bone
    dp = o.modifiers.new('Hull', 'DISPLACE'); dp.direction = 'NORMAL'; dp.mid_level = 0.0; dp.strength = thick
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat
    return o

YEL = '#FFE23A'; RED = '#FF2B2B'; CYAN = '#3FE6FF'; GREEN = '#4CFF7A'; LIME = '#B6FF3A'
# ---- knife outlines (inverted hull on the knife meshes)
m_kh = glow_mat('Dev_KnifeHeadOutline', YEL, 9.0, outline=True)
KH_O = hull(KN, 'Dev_KnifeHeadHull', 0.0022, m_kh)
key_amt(m_kh, on_off(20, 112) + [(877, 0.0), (887, 1.0), (950, 1.0), (962, 0.0)])
hide_ranges(KH_O, [(18, 114), (875, 964)])
m_kf = glow_mat('Dev_KnifeFreeOutline', YEL, 9.0, outline=True)
KF_O = hull(KF, 'Dev_KnifeFreeHull', 0.0022, m_kf)
key_amt(m_kf, [(1, 0.0), (2620, 0.0), (2630, 1.0), (2690, 1.0), (2700, 0.0), (3460, 0.0), (3470, 1.0), (3521, 1.0)])
hide_ranges(KF_O, [(2618, 2702), (3458, 3521)])
# ---- white ring pop on the gauze ring (right eye) f150
m_wr = glow_mat('Dev_EyeRing', '#FFFFFF', 6.0)
ER = torus('Dev_EyeRingPop', 0.03, 0.0018, C_DEV, m_wr); ER.data.materials[0] = m_wr
ER.matrix_world = RING.matrix_world.copy(); ER.parent = RING.parent; ER.parent_type = RING.parent_type; ER.parent_bone = RING.parent_bone
ER.matrix_parent_inverse = RING.matrix_parent_inverse.copy(); ER.matrix_basis = RING.matrix_basis.copy()
for f, s_ in ((146, 0.4), (152, 1.15), (158, 1.0), (176, 1.0), (184, 0.3)):
    ER.scale = (s_, s_, s_); ER.keyframe_insert('scale', frame=f)
hide_ranges(ER, [(146, 184)])
# ---- S17 ghost knife at frame 1's handle position (head space), yellow, dissolves upward
m_gk = glow_mat('Dev_GhostKnife', YEL, 6.0)
GK = OB.new('Dev_GhostKnife', KN.data); C_DEV.objects.link(GK); 
GK.material_slots[0].link = 'OBJECT'; GK.material_slots[0].material = m_gk
GKP = OB.new('Dev_GhostKnifePivot', None); C_DEV.objects.link(GKP); GK.parent = GKP
GKP.parent = KPV.parent; GKP.parent_type = 'BONE'; GKP.parent_bone = KPV.parent_bone
GKP.matrix_parent_inverse = KPV.matrix_parent_inverse.copy(); GKP.matrix_basis = KPV.matrix_basis.copy()
key_amt(m_gk, [(1, 0.0), (4669, 0.0), (4681, 0.55), (4900, 0.55), (4930, 0.0)])
GK.location = (0, 0, 0); GK.keyframe_insert('location', frame=4900); GK.location = (0, -0.06, 0); GK.keyframe_insert('location', frame=4930)
hide_ranges(GKP, [(4667, 4932)])
# ---- scan: cyan frame round the boom monitor + a scan bar sweeping down; artery rings on the CT image (S7)
def screen_frame(mon_root, w, h, name, mat, depth=0.05):
    parts = []
    for nm, sz, lc in ((name + 'T', (w + 0.05, 0.006, 0.012), (0, -depth / 2 - 0.004, h / 2 + 0.019)), (name + 'B', (w + 0.05, 0.006, 0.012), (0, -depth / 2 - 0.004, -h / 2 - 0.019)),
                       (name + 'L', (0.012, 0.006, h + 0.05), (-w / 2 - 0.019, -depth / 2 - 0.004, 0)), (name + 'R', (0.012, 0.006, h + 0.05), (w / 2 + 0.019, -depth / 2 - 0.004, 0))):
        bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.name = nm; o.scale = sz; bpy.ops.object.transform_apply(scale=True)
        o.data.materials.append(mat); link_to(o, C_DEV); o.parent = mon_root; o.location = lc; parts.append(o)
    return parts
MONR = OB['BoomMon']
m_cf = glow_mat('Dev_MonFrameCyan', CYAN, 10.0); key_amt(m_cf, on_off(1290, 1400) + [(1505, 0.0), (1515, 1.0), (1585, 1.0), (1592, 0.0)])
for o in screen_frame(MONR, 0.48, 0.853, 'Dev_MonCyan', m_cf): hide_ranges(o, [(1288, 1402), (1503, 1594)])
m_rf = glow_mat('Dev_MonFrameRed', RED, 10.0); key_amt(m_rf, [(1, 0.0), (3301, 0.0), (3305, 1.0), (3312, 0.2), (3318, 1.0), (3326, 0.2), (3332, 1.0), (3341, 0.0)])
for o in screen_frame(MONR, 0.48, 0.853, 'Dev_MonRed', m_rf): hide_ranges(o, [(3299, 3342)])
m_gf = glow_mat('Dev_MonFrameGreen', GREEN, 10.0); key_amt(m_gf, on_off(3470, 3521, r=6))
for o in screen_frame(MONR, 0.48, 0.853, 'Dev_MonGreen', m_gf): hide_ranges(o, [(3468, 3521)])
bpy.ops.mesh.primitive_plane_add(size=1); bar = bpy.context.active_object; bar.name = 'Dev_ScanBar'
bar.scale = (0.48, 0.012, 1); bar.rotation_euler = (math.radians(90), 0, 0); bpy.ops.object.transform_apply(scale=True, rotation=True)
bar.data.materials.append(glow_mat('Dev_ScanBarMat', CYAN, 12.0)); link_to(bar, C_DEV); bar.parent = MONR
for f, z in ((1290, 0.42), (1400, -0.42)):
    bar.location = (0, -0.031, z); bar.keyframe_insert('location', frame=f)
hide_ranges(bar, [(1290, 1400)])
# the CT image reveals under the bar: the boom screen mixes vitals -> CT by the bar height (keyed mask on the UV)
bm_ = BOOM_S.data.materials[0]; Nn = bm_.node_tree.nodes; Ll = bm_.node_tree.links
sel = Nn.get('SEL_ct_portrait.png')
if sel:
    tc = Nn.new('ShaderNodeTexCoord'); sx = Nn.new('ShaderNodeSeparateXYZ'); Ll.new(tc.outputs['UV'], sx.inputs[0])
    thr = Nn.new('ShaderNodeValue'); thr.name = 'SCAN'
    gt = Nn.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; Ll.new(sx.outputs['Y'], gt.inputs[0]); Ll.new(thr.outputs[0], gt.inputs[1])
    mu = Nn.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
    # keep the keyed switch factor: factor = switch * (uv.y > scan)
    fsw = Nn.new('ShaderNodeValue'); fsw.name = 'CTSW'
    for fc in iter_fcurves(bm_.node_tree.animation_data.action):
        if 'SEL_ct_portrait.png' in fc.data_path:
            for k in fc.keyframe_points:
                fsw.outputs[0].default_value = k.co.y; fsw.outputs[0].keyframe_insert('default_value', frame=int(k.co.x))
    Ll.new(fsw.outputs[0], mu.inputs[0]); Ll.new(gt.outputs[0], mu.inputs[1]); Ll.new(mu.outputs[0], sel.inputs['Factor'])
    for f, v in ((1, 1.01), (1290, 1.01), (1400, -0.01)):
        thr.outputs[0].default_value = v; thr.outputs[0].keyframe_insert('default_value', frame=f)
    for fc in iter_fcurves(bm_.node_tree.animation_data.action):
        if 'CTSW' in fc.data_path:
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def px_to_screen(px, py, w=0.48, h=0.853):
    return V(((px / 900 - 0.5) * w, -0.031, (0.5 - py / 1600) * h))
m_ar = glow_mat('Dev_ArteryRing', RED, 10.0)
key_amt(m_ar, [(1, 0.0), (1549, 0.0), (1553, 1.0), (1561, 0.3), (1567, 1.0), (1575, 0.3), (1581, 1.0), (1590, 0.0)])
for i, (px, py, r) in enumerate(((465, 514, 0.028), (438, 1232, 0.030))):
    o = torus(f'Dev_ArteryRing{i}', r, 0.0022, C_DEV, m_ar); o.data.materials[0] = m_ar
    o.parent = MONR; o.location = px_to_screen(px, py); o.rotation_euler = (math.radians(90), 0, 0); hide_ranges(o, [(1547, 1591)])
# ---- S11 green dotted blade path (along the axis, from the eye outward) + S12 mm ruler, in the OR
m_gp = glow_mat('Dev_PathGreen', GREEN, 8.0); key_amt(m_gp, on_off(2779, 2880, r=6))
sc.frame_set(2700); vl.update()
KPW = KF_PV.matrix_world.copy(); KTW = KPW.col[1].xyz.normalized()
ENTRY_W = KPW.translation + KTW * 0.035
for i in range(16):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0035, segments=12, ring_count=8, location=ENTRY_W - KTW * (0.02 + i * 0.018))
    o = bpy.context.active_object; o.name = f'Dev_PathDot{i}'; o.data.materials.append(m_gp); link_to(o, C_DEV)
    f0 = 2779 + i * 4; hide_ranges(o, [(f0, 2880)])
m_mm = glow_mat('Dev_Ruler', '#FFFFFF', 7.0); key_amt(m_mm, on_off(2893, 2965, r=5))
rul_side = side_dir.cross(KTW).normalized()
rb = ENTRY_W - KTW * 0.06 + rul_side * 0.045
bpy.ops.mesh.primitive_cylinder_add(radius=0.0012, depth=0.07, location=rb, vertices=8); o = bpy.context.active_object; o.name = 'Dev_RulerBar'
o.rotation_euler = KTW.to_track_quat('Z', 'Y').to_euler(); o.data.materials.append(m_mm); link_to(o, C_DEV); hide_ranges(o, [(2893, 2965)])
for i in range(8):
    p = rb + KTW * (-0.03 + i * 0.0085)
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0008, depth=0.012 if i % 2 == 0 else 0.007, location=p - rul_side * 0.004, vertices=6)
    t_ = bpy.context.active_object; t_.name = f'Dev_RulerTick{i}'; t_.rotation_euler = rul_side.to_track_quat('Z', 'Y').to_euler()
    t_.data.materials.append(m_mm); link_to(t_, C_DEV); hide_ranges(t_, [(2893 + (i // 3) * 22, 2965)])
# ---- S12 red ghost knife tilting sideways (what if), in the OR
m_rg = glow_mat('Dev_GhostRed', RED, 5.0); key_amt(m_rg, [(1, 0.0), (3060, 0.0), (3072, 0.5), (3150, 0.5), (3165, 0.0)])
RG = OB.new('Dev_GhostRedKnife', KN.data); C_DEV.objects.link(RG); 
RG.material_slots[0].link = 'OBJECT'; RG.material_slots[0].material = m_rg
RGP = OB.new('Dev_GhostRedPivot', None); C_DEV.objects.link(RGP); RG.parent = RGP
sc.frame_set(3073); vl.update(); M0 = KF_PV.matrix_world.copy(); piv = M0.translation + M0.col[1].xyz.normalized() * 0.035
for f, ang in ((3060, 0.0), (3073, 0.0), (3105, 6.0), (3150, 6.0)):
    R = Matrix.Translation(piv) @ Matrix.Rotation(math.radians(ang), 4, side_dir) @ Matrix.Translation(-piv)
    RGP.matrix_world = R @ knife_world(f); RGP.keyframe_insert('location', frame=f); RGP.keyframe_insert('rotation_euler', frame=f)
hide_ranges(RGP, [(3060, 3165)])

# ---- Set C devices: red ghost blade wobble, artery flashes / glow, cyan dotted skull-window line, flap lift, green access ring
sk_root = SEC['root']; kpvC = SEC['knife_pivot']
m_cg = glow_mat('Dev_SecGhost', RED, 5.0); key_amt(m_cg, [(1, 0.0), (1812, 0.0), (1819, 0.55), (1861, 0.55), (1870, 0.0)])
CG = OB.new('Dev_SecGhostKnife', KN.data); bpy.data.collections['SET_C'].objects.link(CG); 
CG.material_slots[0].link = 'OBJECT'; CG.material_slots[0].material = m_cg
CGP = OB.new('Dev_SecGhostPivot', None); bpy.data.collections['SET_C'].objects.link(CGP); CG.parent = CGP; CGP.parent = sk_root
CGP.matrix_basis = kpvC.matrix_basis.copy(); CGP.location = CGP.location + V((-0.004, 0, 0))
eyeC = SEC['eye']
for f, ang in ((1812, 0), (1826, 4), (1840, -4), (1854, 4), (1861, 0)):
    R = Matrix.Translation(eyeC) @ Matrix.Rotation(math.radians(ang), 4, 'X') @ Matrix.Translation(-eyeC)
    CGP.matrix_basis = R @ kpvC.matrix_basis; CGP.location = CGP.location + V((-0.004, 0, 0))
    CGP.keyframe_insert('location', frame=f); CGP.keyframe_insert('rotation_euler', frame=f)
hide_ranges(CGP, [(1812, 1870)])
art_m = bpy.data.materials['Sec_Artery']; Pn = art_m.node_tree.nodes['Principled BSDF']
Pn.inputs['Emission Color'].default_value = (*srgb('#FF3030'), 1)
for f, v in ((1, 0.0), (1885, 0.0), (1890, 3.0), (1900, 0.5), (1908, 3.0), (1918, 0.5), (1926, 3.0), (1945, 0.0), (2401, 0.0), (2410, 2.0),
             (2445, 2.0), (2470, 0.6), (2509, 0.6)):
    Pn.inputs['Emission Strength'].default_value = v; Pn.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
# dotted window line: dots on the skull surface round the flap (ray cast from outside), revealed one by one f2107-2197
sc.frame_set(2100); vl.update(); dg = bpy.context.evaluated_depsgraph_get()
skw = SEC['skull']; flap = SEC['flap']
fcW = sk_root.matrix_world @ SEC['flap_c']
ax = (sk_root.matrix_world.to_3x3() @ V((0, math.sin(math.radians(-20)), math.cos(math.radians(-20))))).normalized()
uax = ax.orthogonal().normalized(); vax = ax.cross(uax)
m_cd = glow_mat('Dev_CutDots', CYAN, 9.0); key_amt(m_cd, [(1, 0.0), (2105, 0.0), (2110, 1.0), (2290, 1.0), (2300, 0.0)])
nd = 30
for i in range(nd):
    a = i / nd * 2 * math.pi; p0 = fcW + (uax * math.cos(a) + vax * math.sin(a)) * 0.088 + ax * 0.4
    hit, loc, nor, idx, ob, mm = sc.ray_cast(dg, p0, -ax)
    if not hit: continue
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.0065, segments=12, ring_count=8, location=loc + nor * 0.004)
    o = bpy.context.active_object; o.name = f'Dev_CutDot{i}'; o.data.materials.append(m_cd); link_to(o, bpy.data.collections['SET_C'])
    hide_ranges(o, [(2107 + int(i * 90 / nd), 2300)])
# flap lifts along its outward axis and tips aside (f2221-2281), in the SEC root's space
flap_ax_local = sk_root.matrix_world.to_3x3().inverted() @ ax
for f, t in ((2221, 0.0), (2251, 0.5), (2281, 1.0), (2509, 1.0)):
    flap.location = flap_ax_local * (0.16 * t) + V((0.0, -0.06 * t, 0)); flap.rotation_euler = (math.radians(-25 * t), 0, 0)
    flap.keyframe_insert('location', frame=f); flap.keyframe_insert('rotation_euler', frame=f)
m_ac = glow_mat('Dev_AccessRing', GREEN, 8.0); key_amt(m_ac, on_off(2440, 2509, r=8))
AR = torus('Dev_AccessRing', 0.09, 0.004, bpy.data.collections['SET_C'], m_ac); AR.data.materials[0] = m_ac
AR.location = fcW + ax * 0.02; AR.rotation_euler = ax.to_track_quat('Z', 'Y').to_euler(); hide_ranges(AR, [(2438, 2509)])

# ---- logo decals: gantry foot side (S6) and the ward bedside table front (S14-S17)
LOGO = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), 'blender', 'assets', 'brand', 'DaKrasFilms_logo_dark.png')
if not os.path.exists(LOGO): LOGO = os.path.join(HERE, '..', '..', 'assets', 'brand', 'DaKrasFilms_logo_dark.png')
def decal(name, loc, rot, w, parent=None, coll_=C_DEV):
    im_ = bpy.data.images.load(os.path.abspath(LOGO), check_existing=True); ar = im_.size[1] / max(1, im_.size[0])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.active_object; o.name = name
    o.scale = (w, w * ar, 1); bpy.ops.object.transform_apply(scale=True)
    m = bpy.data.materials.new(name + 'Mat'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; Pn = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.image = im_; L.new(t.outputs['Color'], Pn.inputs['Base Color']); L.new(t.outputs['Alpha'], Pn.inputs['Alpha'])
    Pn.inputs['Roughness'].default_value = 0.5
    o.data.materials.append(m); link_to(o, coll_)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o
decal('Logo_Gantry', (-0.777, 0.0, 0.17), (math.radians(90), 0, math.radians(-90)), 0.48, OB['Gantry'], bpy.data.collections['SET_A'])
decal('Logo_Bedside', WARD + V((0.25, 7.05 - 0.212, 0.48)), (math.radians(90), 0, 0), 0.34, None, bpy.data.collections['SET_B'])

# ---- ward lights + time of day (evening amber -> night blue (bright) -> sunrise beam -> morning)
def area(name, loc, tgt, size, energy, col, coll_):
    l = OB.new(name, bpy.data.lights.new(name, 'AREA')); l.data.size = size; l.data.energy = energy; l.data.color = srgb(col)
    coll_.objects.link(l); l.location = loc; l.rotation_euler = (V(tgt) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return l
CB = bpy.data.collections['SET_B']
WK = area('Ward_Window', WARD + V((1.55, 4.35, 1.6)), WARD + V((0.6, 6.2, 0.9)), 1.6, 420, '#FFFFFF', CB)
WC = area('Ward_Ceiling', WARD + V((1.0, 6.0, 2.6)), WARD + V((0.8, 6.1, 0.8)), 2.2, 260, '#FFF4E6', CB)
WF = area('Ward_Fill', WARD + V((0.2, 4.6, 1.9)), WARD + V((0.2, 6.1, 1.0)), 1.6, 160, '#EAF6FF', CB)
WFace = area('Ward_FaceKey', WARD + V((0.3, 5.2, 1.65)), WARD + V((-0.12, 6.13, 1.02)), 0.6, 30, '#FFE9D2', CB)
SUN = OB.new('Ward_SunBeam', bpy.data.lights.new('Ward_SunBeam', 'SPOT')); SUN.data.spot_size = math.radians(22); SUN.data.spot_blend = 0.5
SUN.data.shadow_soft_size = 0.05; SUN.data.color = srgb('#FFD9A0'); CB.objects.link(SUN); SUN.location = WARD + V((1.7, 4.2, 2.1))
def track(l, f, tgt): l.rotation_euler = (V(tgt) - l.location).to_track_quat('-Z', 'Y').to_euler(); l.keyframe_insert('rotation_euler', frame=f)
track(SUN, 3925, WARD + V((1.4, 6.1, 0.7))); track(SUN, 4000, WARD + V((-0.12, 6.13, 1.02))); track(SUN, FEND, WARD + V((-0.05, 6.13, 1.0)))
def kcol(l, keys):
    for f, e, c in keys:
        l.data.energy = e; l.data.color = srgb(c); l.data.keyframe_insert('energy', frame=f); l.data.keyframe_insert('color', frame=f)
kcol(WK, [(WARD_F, 420, '#FFC489'), (3690, 420, '#FFC489'), (3760, 300, '#8FB6FF'), (3925, 300, '#8FB6FF'), (4000, 520, '#FFF1DC'), (FEND, 520, '#FFF4E4')])
kcol(WC, [(WARD_F, 260, '#FFF0DC'), (3690, 260, '#FFF0DC'), (3760, 200, '#CFE0FF'), (3925, 200, '#CFE0FF'), (4000, 260, '#FFF6EA'), (FEND, 260, '#FFF6EA')])
kcol(SUN, [(WARD_F, 0, '#FFD9A0'), (3925, 0, '#FFD9A0'), (3960, 900, '#FFD39A'), (4100, 700, '#FFE2B8'), (FEND, 600, '#FFE8C4')])
WSKY = bpy.data.materials['WinSky'].node_tree.nodes['E']
for f, c, s_ in ((WARD_F, '#FFB878', 4.0), (3690, '#FFB878', 4.0), (3760, '#6F95E0', 2.5), (3925, '#6F95E0', 2.5), (4000, '#CFEFFF', 4.5), (FEND, '#CFEFFF', 4.5)):
    WSKY.inputs['Color'].default_value = (*srgb(c), 1); WSKY.inputs['Strength'].default_value = s_
    WSKY.inputs['Color'].keyframe_insert('default_value', frame=f); WSKY.inputs['Strength'].keyframe_insert('default_value', frame=f)
# OR face key that travels with MAIN's head area (soft, front) + catchlight
FK = area('OR_FaceKey', (-0.9, 0.2, 1.9), (0, 0.75, 1.2), 0.7, 40, '#FFF0E0', bpy.data.collections['SET_A'])
