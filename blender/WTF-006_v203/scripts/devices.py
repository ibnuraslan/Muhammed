# exec'd from film.py: the payoff tray (30 keys in 3 rows of 10 + 2 magnets + the logo on the towel), highlight rings on their words,
# the dashed "cut" line that never happens.
def glow_mat(name, hexc, strength=8.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*srgb(hexc), 1); e.inputs['Strength'].default_value = strength
    tr = N.new('ShaderNodeBsdfTransparent'); amt = N.new('ShaderNodeValue'); amt.name = 'AMT'; amt.outputs[0].default_value = 1.0
    mx = N.new('ShaderNodeMixShader'); L.new(amt.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs[0]); return m
def key_amt(m, keys):
    s = m.node_tree.nodes['AMT'].outputs[0]
    for f, v in keys: s.default_value = v; s.keyframe_insert('default_value', frame=f)
def on_off(f0, f1, r=8, peak=1.0):
    return [(1, 0.0), (f0, 0.0), (f0 + r, peak), (f1 - r, peak), (f1, 0.0)]
def pop(o, f0, f1):
    for f, s_ in ((f0, 0.3), (f0 + 6, 1.15), (f0 + 12, 1.0), (f1 - 8, 1.0), (f1, 0.4)):
        o.scale = (s_, s_, s_); o.keyframe_insert('scale', frame=f)
    hide_ranges(o, [(f0, f1)])
def ring(name, R, r, hexc, f0, f1, loc=None, normal=None, parent=None, sx=1.0, sy=1.0, strength=8.0):
    m = glow_mat(name + 'Mat', hexc, strength); key_amt(m, on_off(f0, f1))
    o = torus(name, R, r, C_DEV, m); o.data.materials[0] = m
    if sx != 1.0 or sy != 1.0:
        for v in o.data.vertices: v.co.x *= sx; v.co.y *= sy
    if parent is not None: o.parent = parent
    if loc is not None: o.location = loc
    if normal is not None: o.rotation_euler = V(normal).to_track_quat('Z', 'Y').to_euler()
    pop(o, f0, f1); return o
def outline_mat(name, hexc, strength=9.0):
    """inverted-hull rim: the displaced shell's back faces emit, its front faces are transparent -> a neon edge on the silhouette"""
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*srgb(hexc), 1); e.inputs['Strength'].default_value = strength
    tr = N.new('ShaderNodeBsdfTransparent'); amt = N.new('ShaderNodeValue'); amt.name = 'AMT'; amt.outputs[0].default_value = 0.0
    lw = N.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    mr = N.new('ShaderNodeMapRange'); L.new(lw.outputs['Facing'], mr.inputs['Value']); mr.inputs['From Min'].default_value = 0.62
    mr.inputs['From Max'].default_value = 0.92            # only the grazing (silhouette) band of the shell glows
    mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
    L.new(mr.outputs['Result'], mu.inputs[0]); L.new(amt.outputs[0], mu.inputs[1])
    mx = N.new('ShaderNodeMixShader'); L.new(mu.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs[0]); return m
def outline(objs, name, hexc, f0, f1, thick=0.0012, fade=18):
    """client rule Dec 28: the subject's OWN outline glows (keeps its colours), only while the VO names it, ~0.3 s fades"""
    m = outline_mat(name + 'Mat', hexc)
    key_amt(m, [(1, 0.0), (f0, 0.0), (f0 + fade, 1.0), (f1 - fade, 1.0), (f1, 0.0)])
    hs = []
    for i, src in enumerate(objs):
        o = OB.new(f'{name}{i:02d}', src.data); C_DEV.objects.link(o)
        o.parent = src.parent; o.parent_type = src.parent_type
        if src.parent_type == 'BONE': o.parent_bone = src.parent_bone
        o.matrix_parent_inverse = src.matrix_parent_inverse.copy(); o.matrix_basis = src.matrix_basis.copy()
        if src.animation_data and src.animation_data.action:
            o.animation_data_create(); o.animation_data.action = src.animation_data.action
        for md in src.modifiers:
            if md.type == 'BEVEL':
                b = o.modifiers.new(md.name, 'BEVEL'); b.width = md.width; b.segments = md.segments
        dp = o.modifiers.new('Hull', 'DISPLACE'); dp.direction = 'NORMAL'; dp.mid_level = 0.0; dp.strength = thick
        if not o.material_slots:
            o.data.materials.append(m)
        for sl in o.material_slots: sl.link = 'OBJECT'; sl.material = m
        o.visible_shadow = False
        hide_ranges(o, [(f0 - 1, f1 + 1)]); hs.append(o)
    return hs
YEL = '#FFE23A'; RED = '#FF2B3B'; CYAN = '#3FE6FF'; GREEN = '#4CFF7A'

# ---------------------------------------------------------------- tray: 3 rows of 10 keys + 2 magnets + logo (on the Mayo towel)
TOW = OB['Mayo_Towel']; tz = 1.0705
TRAY_KEYS = []
for r_ in range(3):
    for c_ in range(10):
        k = make_key(f'TrayKey{r_}{c_}', r_ * 10 + c_ + 1)
        k.location = (-1.112 + c_ * 0.0362, -0.455 - r_ * 0.062, tz); k.rotation_euler = (0, 0, math.radians(-90 + rnd.uniform(-6, 6)))
        TRAY_KEYS.append(k)
TRAY_MAGS = []
for i, x in enumerate((-0.885, -0.830)):
    m_ = make_magnet(f'TrayMag{i}'); m_.location = (x, -0.646, tz + 0.004); TRAY_MAGS.append(m_)
LOGO = os.path.join(FILM, '..', 'assets', 'brand', 'DaKrasFilms_logo_dark.png')
def decal(name, loc, rot, w, parent=None, coll_=C_DEV):
    im_ = bpy.data.images.load(os.path.abspath(LOGO), check_existing=True); ar = im_.size[1] / max(1, im_.size[0])
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.active_object; o.name = name
    o.scale = (w, w * ar, 1); bpy.ops.object.transform_apply(scale=True)
    m = bpy.data.materials.new(name + 'Mat'); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links; Pn = N['Principled BSDF']
    t = N.new('ShaderNodeTexImage'); t.image = im_; L.new(t.outputs['Color'], Pn.inputs['Base Color']); L.new(t.outputs['Alpha'], Pn.inputs['Alpha'])
    Pn.inputs['Roughness'].default_value = 0.6
    o.data.materials.append(m); link_to(o, coll_)
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = rot; return o
# director audit Dec 28: no logos on props (towel decal removed; the gantry decal is deleted in film.py)
# highlights (client rule Dec 28: no rings; the subject's own outline glows while the VO names it)
for r_, f0 in enumerate((1312, 1330, 1348)):
    outline(TRAY_KEYS[r_ * 10:(r_ + 1) * 10], f'Dev_RowGlow{r_}', YEL, f0, 1398, thick=0.006)
outline(TRAY_MAGS, 'Dev_MagGlow', YEL, 1398, 1446, thick=0.005)
# ---------------------------------------------------------------- stage rings
outline([TIP], 'Dev_TipGlow', CYAN, 400, 446, thick=0.0010)
outline(PILE, 'Dev_PileGlow', YEL, 572, 632, thick=0.0010)
outline(ULC, 'Dev_UlcGlow', RED, 668, 756, thick=0.0008)
outline([j for (jp, j, sgn) in JAW], 'Dev_JawGlow', CYAN, 945, 992, thick=0.0006)
# story order: the ulcers form as the VO says "started damaging" (scale up f650-680), not before
for u in ULC:
    s0 = u.scale.copy()
    for f, k in ((1, 0.0), (650, 0.0), (680, 1.0)):
        u.scale = (s0.x * max(k, 0.001), s0.y * max(k, 0.001), s0.z * max(k, 0.001)); u.keyframe_insert('scale', frame=f)
    u.scale = s0
# dashed incision line across the stage belly (appears dash by dash on "cutting him open", then breaks away)
bvb = BVHTree.FromObject(STG['Main_Shirt'], bpy.context.evaluated_depsgraph_get())
dash_m = glow_mat('Dev_DashMat', RED, 7.0); key_amt(dash_m, [(1, 0.0), (820, 0.0), (826, 1.0), (872, 1.0), (892, 0.0)])
zl = SP0.z + 0.035; DASH = []
for i in range(8):
    y = PL_Y + 0.012 + i * 0.015
    hit = bvb.ray_cast(V((1.0, y, zl)), V((-1, 0, 0)))
    if hit[0] is None: continue
    bpy.ops.mesh.primitive_cylinder_add(vertices=12, radius=0.0022, depth=0.009, location=hit[0] + hit[1] * 0.004)
    d_ = bpy.context.active_object; d_.name = f'Dev_Dash{i}'; d_.rotation_euler = (math.radians(90), 0, 0); link_to(d_, C_DEV)
    d_.data.materials.append(dash_m); f0 = 822 + i * 3
    for f, s_ in ((f0, 0.01), (f0 + 4, 1.0), (872 + i * 2, 1.0), (886 + i * 2, 0.01)):
        d_.scale = (s_, s_, s_); d_.keyframe_insert('scale', frame=f)
    hide_ranges(d_, [(f0, 890 + i * 2)]); DASH.append(d_)
for l_ in [o for o in OB if o.type == 'LIGHT']:
    if not l_.name.startswith('ST_Scope'): l_.visible_camera = False
