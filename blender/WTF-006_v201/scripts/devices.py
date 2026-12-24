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
decal('Logo_Towel', (-1.035, -0.646, tz + 0.0008), (0, 0, 0), 0.125, None, C_PR)
# row pings on "30 metal keys", magnet rings on "two magnets"
for r_, f0 in enumerate((1312, 1330, 1348)):
    ring(f'Dev_Row{r_}', 0.5, 0.0016, YEL, f0, 1398, loc=V((-0.949, -0.455 - r_ * 0.062, tz + 0.006)), sx=0.375, sy=0.062)
for i, m_ in enumerate(TRAY_MAGS):
    ring(f'Dev_Mag{i}', 0.024, 0.0018, YEL, 1398 + i * 8, 1446, loc=m_.location + V((0, 0, 0.006)))
# ---------------------------------------------------------------- stage rings
ring('Dev_TipRing', 0.016, 0.0012, CYAN, 400, 446, loc=V((0, 0, -0.004)), parent=TIP)
ring('Dev_PileRing', 0.072, 0.003, YEL, 570, 632, loc=PC + V((0, -0.012, 0.0)), normal=(0, -1, 0))
for i, u in enumerate(ULC):
    ring(f'Dev_UlcRing{i}', 0.016, 0.0013, RED, 668 + i * 8, 756, loc=u.location + V((0, -0.004, 0)), normal=(0, -1, 0))
ring('Dev_JawRing', 0.014, 0.0011, CYAN, 945, 992, loc=V((0, 0, 0.012)), parent=TIP)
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
# green ring round the flat belly on "single incision" (Spine bone, MAIN's front)
sc.frame_set(1520); vl.update()
spM = MRIG.matrix_world @ MRIG.pose.bones[P + 'Spine'].matrix
fr_w = MR.matrix_world.to_3x3() @ V((1, 0, 0))
GR = ring('Dev_BellyRing', 0.13, 0.0035, GREEN, 1500, 1570, loc=spM.translation + fr_w.normalized() * 0.15, normal=fr_w)
vl.update()   # MAIN is still during S8 (no bone parent: it read the transform before the update)
for l_ in [o for o in OB if o.type == 'LIGHT']:
    if not l_.name.startswith('ST_Scope'): l_.visible_camera = False
