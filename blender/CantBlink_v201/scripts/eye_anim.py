# exec'd from shots.py: eye-macro performance (lid, brow, window, slot, ghost, sling, frontalis), shot props (drape, pillow,
# plaster, kids, whisper bubbles, hearts, comment bubbles, Share ring) and the highlight devices + compositor grade, then camera.py.
LID = OB['EyeLidUpper']; BROW = OB['BrowCtl']; SLINGC = OB['SlingCurve']
def mv(mat, label): return bpy.data.materials[mat].node_tree.nodes[label].outputs[0]
def kv(mat, label, keys):
    s = mv(mat, label)
    for f, v in keys:
        s.default_value = v; s.keyframe_insert('default_value', frame=f)
def klid(keys):
    for f, v in keys:
        LID.rotation_euler.x = v; LID.keyframe_insert('rotation_euler', index=0, frame=f)
def kbrow(keys):
    for f, z in keys:
        BROW.location.z = z; BROW.location.y = -0.12 * z
        BROW.keyframe_insert('location', index=2, frame=f); BROW.keyframe_insert('location', index=1, frame=f)
DROOP, OPEN, CLOSED = -0.07, -0.56, 0.37
# ---- S01 hook (1-70): the heavy lid shudders up twice and fails; the brow strains with it
klid([(1, -0.10), (8, -0.08), (14, -0.06), (20, -0.26), (24, -0.23), (30, -0.03), (36, -0.085), (44, -0.09), (49, -0.28), (53, -0.25), (59, -0.03), (65, -0.075)])
kbrow([(1, 0.012), (12, 0.008), (20, 0.036), (26, 0.03), (31, 0.006), (44, 0.008), (49, 0.042), (55, 0.035), (60, 0.004), (70, 0.006)])
# ---- S02 (71-132): window opens over the empty slot; the ghost of the missing muscle flickers in and dissolves upward
klid([(71, -0.07), (86, -0.085), (100, -0.07), (116, -0.08), (132, -0.07)])
kbrow([(71, 0.006), (132, 0.004)])
kv('EyeSkin', 'WINDOW', [(1, 0.0), (71, 0.0), (74, 0.5), (86, 1.0), (132, 1.0), (133, 0.0), (755, 0.0), (756, 1.0), (886, 1.0), (887, 0.0),
                         (1079, 0.0), (1080, 1.0), (1340, 1.0), (1341, 0.0), (1445, 0.0), (1446, 1.0), (1476, 1.0), (1477, 0.0)])
kv('SlotGlow', 'SLOT', [(1, 0.0), (71, 0.0), (79, 1.0), (132, 1.0), (133, 0.0), (755, 0.0), (756, 1.0), (812, 1.0), (845, 0.0)])
kv('SlotRecess', 'RECESS', [(1, 0.0), (71, 0.0), (79, 1.0), (132, 1.0), (133, 0.0), (755, 0.0), (756, 1.0), (812, 1.0), (845, 0.0)])
kv('GhostLevator', 'GHOST', [(1, 0.0), (89, 0.0), (94, 1.0), (97, 0.45), (100, 1.0), (104, 0.7), (108, 1.0), (130, 0.0)])
# ---- S05a (339-400): the blink falls, the lid cannot rise back past half; it trembles
klid([(338, -0.07), (339, -0.07), (343, 0.37), (348, 0.37), (356, 0.02), (364, -0.12), (369, -0.04), (377, -0.11), (383, -0.03), (391, -0.09), (400, -0.06)])
kbrow([(338, 0.004), (360, 0.01), (364, 0.032), (370, 0.008), (377, 0.03), (384, 0.006), (400, 0.005)])
# ---- S10 (756-886): the sling grows from the lid plate up under the skin to the frontalis; the brow muscle lights cyan
kv('SlingGlow', 'SLING', [(1, 0.0), (755, 0.0), (756, 1.0), (858, 1.0), (862, 2.2), (870, 1.0), (1082, 1.0), (1087, 1.9), (1096, 1.0),
                          (1450, 1.0), (1455, 2.2), (1464, 1.0), (1476, 1.0), (1477, 0.0)])
for f, v in ((1, 0.0), (760, 0.0), (845, 1.0)):
    SLINGC.data.bevel_factor_end = v; SLINGC.data.keyframe_insert('bevel_factor_end', frame=f)
kv('Frontalis', 'MUSCLE', [(1, 0.0), (850, 0.0), (857, 1.0), (886, 0.8), (887, 0.0), (1094, 0.0), (1104, 1.0), (1200, 1.0), (1227, 1.0), (1240, 0.0),
                           (1447, 0.0), (1452, 1.0), (1470, 1.0), (1476, 0.0)])
klid([(756, -0.07), (886, -0.075)])
kbrow([(756, 0.004), (850, 0.004), (858, 0.012), (870, 0.006), (886, 0.005)])
# ---- S13 (1080-1212): brow rises (anticipation 8 f) -> frontalis fires -> sling tightens (chevrons climb) -> the lid lifts open
kbrow([(1080, 0.004), (1095, 0.004), (1112, 0.03), (1135, 0.05), (1212, 0.05)])
klid([(1080, -0.07), (1112, -0.08), (1130, -0.38), (1146, -0.56), (1212, -0.55)])
kv('SlingGlow', 'CHEV', [(1, 0.0), (1100, 0.0), (1160, 1.6), (1212, 2.2), (1450, 2.2), (1470, 3.0)])
# ---- S14 (1213-1255): she relaxes the muscle: brow drops, glow fades, the lid starts down
kbrow([(1213, 0.05), (1220, 0.05), (1248, 0.004)])
klid([(1213, -0.55), (1225, -0.54), (1255, -0.38)])
# ---- S15 (1301-1340): the eyelid closes again
klid([(1301, -0.38), (1303, -0.36), (1323, 0.37), (1340, 0.37)])
kbrow([(1301, 0.004), (1340, 0.004)])
# ---- S16 insert (1446-1476): a full blink by the brow
klid([(1446, 0.37), (1452, 0.36), (1460, -0.5), (1476, -0.52)])
kbrow([(1446, 0.004), (1450, 0.004), (1458, 0.045), (1476, 0.045)])
# ---- S24 (2263-2290): the loop frame: the brow lifts and the lid opens fully, lime glint
klid([(2262, -0.07), (2266, -0.07), (2270, -0.09), (2280, -0.56), (2290, -0.56)])
kbrow([(2262, 0.004), (2266, 0.004), (2276, 0.045), (2290, 0.045)])
for o in (LID, BROW):
    for fc in iter_fcurves(o.animation_data.action):
        for k in fc.keyframe_points:
            if int(k.co.x) in (338, 755, 1079, 1300, 1445, 2262): k.interpolation = 'CONSTANT'
# rings on the macro: lime "born" ring (S01), pink alarm (S05a), lime glint (S24); lime brow ring hop in S17 is on her real face
def ring_keys(name, keys):
    o = OB[name]
    for f, v in keys:
        mv(name + '_m', 'RING').default_value = v; mv(name + '_m', 'RING').keyframe_insert('default_value', frame=f)
        s = 0.80 + 0.20 * min(v, 1.0); o.scale = (s, s, s); o.keyframe_insert('scale', frame=f)
# audit: no circles; the macro lid gets a pink neon outline instead (compositor device 'lid')
ring_keys('RingLid', [(1, 0.0)])
ring_keys('RingAlarm', [(1, 0.0)])
ring_keys('RingBrow', [(1, 0.0)])

# ------------------------------------------------------------------ OR props: pillow, drape, plaster
PILLOW = rbox('OR_pillow', (0.30, 0.46, 0.09), V((38.74, 0.575, 0.745)), bpy.data.materials.get('Gauze') or emit_mat('pw', '#FFFFFF', 0.5), C_FX, 0.04)
show_ranges(PILLOW, [(600, 947)])
def drape_mesh():
    bm = bmesh.new(); nx, ny = 30, 16; g = []
    for j in range(ny + 1):
        row = []
        for i in range(nx + 1):
            u, v = i / nx, j / ny
            x = 38.98 + 1.66 * u; y = 0.575 + (v - 0.5) * 0.86
            yy = abs(v - 0.5) * 2
            top = 0.86 + 0.08 * math.exp(-((u - 0.12) / 0.2) ** 2) - 0.03 * u
            z = top - 0.30 * max(0, yy - 0.55) ** 1.4 * 3.2 - 0.012 * math.sin(u * 23 + v * 7)
            row.append(bm.verts.new((x, y, z)))
        g.append(row)
    for j in range(ny):
        for i in range(nx): bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]))
    me = bpy.data.meshes.new('Drape'); bm.to_mesh(me); bm.free()
    for p_ in me.polygons: p_.use_smooth = True
    o = OB.new('OR_drape', me); C_FX.objects.link(o)
    s = o.modifiers.new('sol', 'SOLIDIFY'); s.thickness = 0.006; o.modifiers.new('sub', 'SUBSURF').levels = 1
    dm = bpy.data.materials.new('DrapeCloth'); dm.use_nodes = True; Nd = dm.node_tree.nodes; Ld = dm.node_tree.links; pd = Nd['Principled BSDF']
    pd.inputs['Base Color'].default_value = (*srgb('#2C8C93'), 1); pd.inputs['Roughness'].default_value = 0.9; pd.inputs['Sheen Weight'].default_value = 0.5
    nz = Nd.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 90; bpn = Nd.new('ShaderNodeBump'); bpn.inputs['Strength'].default_value = 0.15
    Ld.new(nz.outputs['Fac'], bpn.inputs['Height']); Ld.new(bpn.outputs[0], pd.inputs['Normal'])
    me.materials.append(dm)
    return o
DRAPE = drape_mesh(); show_ranges(DRAPE, [(600, 947)])
if W:   # conform the drape to her body (never cuts through chest or toes): ray-cast her posed meshes at f700
    sc.frame_set(700); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    from mathutils.bvhtree import BVHTree
    bv = []
    for nm in ('Woman_Shirt', 'Woman_Trousers', 'Woman_Footwear', 'Woman_Body'):
        o = OB.get(nm)
        if o: bv.append(BVHTree.FromObject(o, dg))
    me = DRAPE.data
    for v in me.vertices:
        top = None
        for t in bv:
            h = t.ray_cast(V((v.co.x, v.co.y, 2.0)), V((0, 0, -1)))
            if h[0] is not None: top = h[0].z if top is None else max(top, h[0].z)
        if top is not None: v.co.z = max(v.co.z, top + 0.035)
    # smooth the lifted sheet so it drapes instead of copying the body
    sm = DRAPE.modifiers.new('relax', 'SMOOTH'); sm.factor = 0.8; sm.iterations = 6
    DRAPE.modifiers.move(len(DRAPE.modifiers) - 1, 0)
vl.use_pass_object_index = True
OB['SlingCoil'].pass_index = 1; OB['OR_dish'].pass_index = 1
PLASTER = None
if W:
    sc.frame_set(900); bpy.context.view_layer.update()
    pb = W.rig.pose.bones[cast.P + 'Head']; Mh = W.rig.matrix_world @ pb.matrix
    upv = (Mh.to_3x3() @ V((0, 1, 0))).normalized(); fwv = (W.root.matrix_world.to_3x3() @ V((1, 0, 0))).normalized()
    brow_pt = Mh.translation + upv * 0.115 + fwv * 0.095
    # find the skin surface by a ray along -forward
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc_, nrm_, *_ = sc.ray_cast(dg, brow_pt + fwv * 0.2, -fwv, distance=0.4)
    pc_ = (loc_ + nrm_ * 0.002) if hit else brow_pt
    PLASTER = rbox('Plaster', (0.05, 0.016, 0.004), V(), bpy.data.materials.get('Gauze'), C_FX, 0.0018)
    side = (Mh.to_3x3() @ V((1, 0, 0))).normalized()
    nn = nrm_ if hit else fwv
    X_ = side - side.dot(nn) * nn; X_.normalize(); Y_ = nn.cross(X_)
    Mp = Matrix((X_, Y_, nn)).transposed().to_4x4(); Mp.translation = pc_ + nn * 0.002
    PLASTER.matrix_world = Mp @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(-90), 4, 'X')
    child_of(PLASTER, W.rig, cast.P + 'Head', 900)
    show_ranges(PLASTER, [(887, 947)]); PLASTER.pass_index = 2
# S09 (audit): MAIN's left hand picks the coil up at 724 (pinch) and carries it toward her brow; placed -> gone after the cut
_cc = child_of(OB['SlingCoil'], M.rig, cast.P + 'LeftHand', 724)
for _f, _v in ((1, 0.0), (723, 0.0), (724, 1.0)):
    _cc.influence = _v; _cc.keyframe_insert('influence', frame=_f)
for _f, _h in ((1, False), (756, True)): key_hide(OB['SlingCoil'], _f, _h)

# ------------------------------------------------------------------ S03 ring on the on-screen lid
def ring(name, loc, normal, radius, hexc, f_in, f_out, minor=0.004, strength=8.0, parent=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = minor; cu.bevel_resolution = 3
    sp = cu.splines.new('POLY'); sp.points.add(63); sp.use_cyclic_u = True
    for i in range(64):
        a = 2 * math.pi * i / 64; sp.points[i].co = (radius * math.cos(a), radius * math.sin(a), 0, 1)
    o = OB.new(name, cu); C_DEV.objects.link(o); cu.materials.append(emit_mat(name + '_M', hexc, strength))
    if parent: o.parent = parent
    o.location = loc; o.rotation_euler = V(normal).to_track_quat('Z', 'Y').to_euler(); o.visible_shadow = False
    pop(o, f_in, 7, f_out=f_out, over=1.2)
    return o
LIME, PINK, CYAN = '#B6FF3A', '#FF5FB0', '#38E8F0'
# (MonLidRing removed: audit, no circles)
# S17 / S18 rings on her real face (in front of the face, never touching it)
if W:
    def face_ring(name, f_in, f_out, up, fwd, radius, hexc, across_off=0.0, glow=9.0):
        sc.frame_set(f_in + 4); bpy.context.view_layer.update()
        pb = W.rig.pose.bones[cast.P + 'Head']; Mh = W.rig.matrix_world @ pb.matrix
        def eye_c(nm):
            dg_ = bpy.context.evaluated_depsgraph_get(); ev = OB[nm].evaluated_get(dg_); me_ = ev.to_mesh()
            c_ = sum((ev.matrix_world @ v.co for v in me_.vertices), V()) / len(me_.vertices); ev.to_mesh_clear(); return c_
        el, er = eye_c('Woman_Eye_L'), eye_c('Woman_Eye_R')
        em_ = (el + er) / 2; fwv = em_ - Mh.translation; across = (el - er).normalized()
        fwv = (fwv - fwv.dot(across) * across); upv = (Mh.to_3x3() @ V((0, 1, 0))).normalized()
        fwv = (fwv - fwv.dot(upv) * upv).normalized()
        o = ring(name, em_ + across * across_off + upv * (up - 0.075) + fwv * (fwd - 0.09), fwv, radius, hexc, f_in, f_out, 0.0022, glow)
        child_of(o, W.rig, cast.P + 'Head', f_in + 4)
        return o
    pass  # audit: face rings replaced by a neon outline on her eyes (compositor device 'eyes')

# ------------------------------------------------------------------ corridor: silhouette kids + whisper bubbles (S19)
KIDS = []
for i, (x, y, h) in enumerate([(59.55, 9.6, 1.30), (60.15, 10.2, 1.42), (60.75, 9.8, 1.24), (61.05, 10.9, 1.50)]):
    w = h * 560 / 900
    for k in 'ab':
        m_ = img_emit(f'Kid{i}{k}_M', TEX + f'kid{i}_{k}.png', 1.0, alpha=True)
        o = plane(f'Kid{i}{k}', w, h, V((x, y, h / 2)), (math.radians(90), 0, math.radians(180 + (-8 + 6 * i))), m_, C_FX)
        o.visible_shadow = False
        KIDS.append((o, i, k))
for o, i, k in KIDS:
    # 'a' = pointing/whispering pose, 'b' = second gesture; alternate every ~20 f during S19, before that stand in 'b'
    rng_ = []
    if k == 'b': rng_ = [(1631, 1790 + i * 4)]
    t = 1790 + i * 4; cur = 'a'
    while t < 1932:
        t2 = min(1932, t + 22 + 3 * i)
        if cur == k: rng_.append((t, t2 - 1))
        cur = 'b' if cur == 'a' else 'a'; t = t2
    if k == 'b' and rng_ and rng_[-1][1] < 1932 and cur == 'b': pass
    show_ranges(o, rng_)
for j, (f0, x, y) in enumerate([(1817, 59.7, 9.3), (1830, 60.4, 9.9), (1845, 60.9, 9.5), (1860, 60.0, 10.0), (1875, 61.0, 10.5)]):
    o = plane(f'Whisper{j}', 0.42, 0.26, V((x, y, 1.55 + 0.08 * (j % 2))), (math.radians(90), 0, math.radians(180)), WHISPER_M, C_FX)
    o.visible_shadow = False
    pop(o, f0, 7, f_out=min(1931, f0 + 55))
    for f, dy, dz in ((f0, 0, 0), (f0 + 55, -1.6, 0.25)):
        o.location = V((x - 0.3 * (dy != 0) * (1 if x > 60.2 else -1), y + dy, 1.55 + 0.08 * (j % 2) + dz)); o.keyframe_insert('location', frame=f)

# ------------------------------------------------------------------ hearts + comment bubbles (S22-S24)
H0 = heart_mesh('HeartOffice', 0.06, '#FF3D7F', C_FX)
H0.rotation_euler = (math.radians(90), 0, 0)
for f, p_ in ((2163, HEART_BTN + V((0.0, -0.03, 0.11))), (2172, HEART_BTN + V((0.18, 0.02, 0.28))), (2183, HEART_BTN + V((0.42, 0.10, 0.46)))):
    H0.location = p_; H0.keyframe_insert('location', frame=f)
pop(H0, 2163, 6, s1=1.0, over=1.35); key_hide(H0, 2184, True)
SCR_C = V((81.72, -0.35, 0.95))
HEARTS = []
for j in range(12):
    h = heart_mesh(f'HeartBed{j}', 0.035 + 0.012 * (j % 3), '#FF3D7F', C_FX)
    f0 = 2186 + j * 5
    side = 1 if j % 2 else -1; spread = 0.19 + 0.04 * ((j * 5) % 4)
    p0 = SCR_C + V((-0.12, 0.12 * side, 0.10)); p1 = SCR_C + V((-0.30 - 0.04 * (j % 3), spread * side, 0.24 + 0.08 * (j % 4)))
    p2 = p1 + V((-0.05, 0.06 * side, 0.45))
    for f, p_ in ((f0, p0), (f0 + 24, p1), (FEND, p2)):
        h.location = p_; h.keyframe_insert('location', frame=f)
    h.rotation_euler = (math.radians(90), 0, math.radians(-90)); h.keyframe_insert('rotation_euler', frame=f0)
    h.rotation_euler = (math.radians(90), math.radians(12 * (1 if j % 2 else -1)), math.radians(-90)); h.keyframe_insert('rotation_euler', frame=FEND)
    pop(h, f0, 7, s1=1.0, over=1.3)
    HEARTS.append(h)
for j in range(0):   # v201: the comment bubbles rendered blank and crossed her face -> hearts only
    b = bubble_mesh(f'Bubble{j}', 0.20, 0.10, f'bubble{j}.png', C_FX)
    f0 = 2196 + j * 9
    side = 1 if j % 2 else -1
    p0 = SCR_C + V((-0.02, 0.05 * side, 0.05)); p1 = SCR_C + V((-0.30, 0.42 * side, 0.42 + 0.14 * j)); p2 = p1 + V((-0.05, 0.08 * side, 0.22))
    for f, p_ in ((f0, p0), (f0 + 26, p1), (FEND, p2)):
        b.location = p_; b.keyframe_insert('location', frame=f)
    b.rotation_euler = (0, 0, math.radians(-90 + 10 * side))
    pop(b, f0, 8, s1=1.0, over=1.2)
# years later the tablet is gone from his desk (his reaching arm would cross it in S22)
for _n in ('EX_tablet', 'EX_tablet_screen', 'EX_tablet_stand', 'EX_tablet_post', 'TabLoop'):
    _o = OB.get(_n)
    if _o:
        for _f, _h in ((1, False), (2099, True)): key_hide(_o, _f, _h)  # stays hidden: the exam room is never on screen after 2183
# Share button ring on the laptop screen (S21, "shared" f2011): rounded lime frame on the lid, in front of the screen
cu = bpy.data.curves.new('ShareRing', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0016; cu.bevel_resolution = 2
sp = cu.splines.new('POLY'); sp.points.add(47); sp.use_cyclic_u = True
for i in range(48):
    a = 2 * math.pi * i / 48; sp.points[i].co = (-0.0025, -0.061 + 0.024 * math.cos(a), 0.039 + 0.010 * math.sin(a), 1)
SHARE = OB.new('ShareRing', cu); C_DEV.objects.link(SHARE); SHARE.parent = LHINGE; cu.materials.append(emit_mat('ShareRing_M', LIME, 9.0))
show_ranges(SHARE, [])  # audit: no ring; the laptop screen gets a lime neon outline instead
SHARE.hide_render = True

# ------------------------------------------------------------------ compositor: outlines by object index, glare, grade (NL-K)
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
N = ng.nodes; Lk = ng.links
rl_ = N.new('CompositorNodeRLayers'); out_ = N.new('NodeGroupOutput')
cur = rl_.outputs['Image']
DEV = []
def dev(name, idx, col, ramp): DEV.append((name, idx, col, ramp))
def on(f, hold=36, peak=1.0, r=18): return [(1, 0.0), (f, 0.0), (f + r, peak), (f + r + hold, peak * 0.85), (f + 2 * r + hold, 0.0)]
dev('coil', 1, LIME, on(686, 40))
dev('plaster', 2, LIME, on(888, 30))
# audit (Dec 28): neon outlines on the subject while the VO names it, replacing every circle
for _n in ('Woman_Eye_L', 'Woman_Eye_R'):
    if OB.get(_n): OB[_n].pass_index = 3
for _n in ('EyeLidUpper',):
    if OB.get(_n): OB[_n].pass_index = 5
if OB.get('LaptopScreen'): OB['LaptopScreen'].pass_index = 4
def pulses(*spans, r=18):   # 0.3 s fade in/out (client rule)
    k = [(1, 0.0)]
    for a, b in spans:
        rr = min(r, (b - a) // 3); k += [(a, 0.0), (a + rr, 1.0), (b - rr, 0.9), (b, 0.0)]
    return k
dev('eyes', 3, PINK, pulses((84, 132), (1446, 1476), (1514, 1549), (1704, 1760)))
dev('lid', 5, PINK, pulses((342, 375)))
dev('screen', 4, LIME, pulses((2011, 2050)))
def comp_dev(name, idx, col, ramp):
    global cur
    idm = N.new('CompositorNodeIDMask'); idm.name = 'IDM_' + name
    Lk.new(rl_.outputs['Object Index'] if 'Object Index' in rl_.outputs else rl_.outputs['IndexOB'], idm.inputs['ID value'])
    idm.inputs['Index'].default_value = idx; idm.inputs['Anti-Alias'].default_value = True
    mb_ = N.new('CompositorNodeBlur'); mb_.name = 'MBL_' + name; Lk.new(idm.outputs['Alpha'], mb_.inputs['Image']); mb_.inputs['Size'].default_value = (4, 4)
    th = N.new('ShaderNodeMapRange'); th.clamp = True; th.inputs['From Min'].default_value = 0.3; th.inputs['From Max'].default_value = 0.65
    Lk.new(mb_.outputs['Image'], th.inputs['Value']); msk = th.outputs['Result']
    st = N.new('ShaderNodeValue'); st.name = 'STR_' + name
    for f, v in ramp:
        st.outputs[0].default_value = v; st.outputs[0].keyframe_insert('default_value', frame=f)
    dl = N.new('CompositorNodeDilateErode'); dl.name = 'DIL_' + name; Lk.new(msk, dl.inputs['Mask'])
    try: dl.inputs['Type'].default_value = 'Distance'
    except Exception: pass
    dl.inputs['Size'].default_value = 5
    sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; sub.use_clamp = True; Lk.new(dl.outputs['Mask'], sub.inputs[0]); Lk.new(msk, sub.inputs[1])
    bl = N.new('CompositorNodeBlur'); bl.name = 'BLR_' + name; Lk.new(sub.outputs[0], bl.inputs['Image']); bl.inputs['Size'].default_value = (3, 3)
    mul = N.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; Lk.new(bl.outputs['Image'], mul.inputs[0]); Lk.new(st.outputs[0], mul.inputs[1])
    mul2 = N.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; Lk.new(mul.outputs[0], mul2.inputs[0]); mul2.inputs[1].default_value = 1.6
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'ADD'; mx.clamp_factor = False
    Lk.new(mul2.outputs[0], mx.inputs['Factor']); Lk.new(cur, mx.inputs[6]); mx.inputs[7].default_value = (*srgb(col), 1)
    cur = mx.outputs[2]
for d_ in DEV: comp_dev(*d_)
gl = N.new('CompositorNodeGlare'); gl.name = 'Glare'; Lk.new(cur, gl.inputs['Image'])
try:
    gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Threshold'].default_value = 1.0; gl.inputs['Strength'].default_value = 0.5
except Exception as e: print('glare', e)
cur = gl.outputs['Image']
cv = N.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Lk.new(cur, cv.inputs['Image'])
c_ = cv.mapping.curves[3]; c_.points[0].location = (0.0, 0.0); c_.points[1].location = (1.0, 1.0)
c_.points.new(0.06, 0.035); c_.points.new(0.25, 0.18); c_.points.new(0.75, 0.82); cv.mapping.update()
hs = N.new('CompositorNodeHueSat'); hs.name = 'Sat'; Lk.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.3
el = N.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
blv = N.new('CompositorNodeBlur'); Lk.new(el.outputs['Mask'], blv.inputs['Image']); blv.inputs['Size'].default_value = (220, 220)
vm = N.new('ShaderNodeMapRange'); Lk.new(blv.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.85; vm.inputs['To Max'].default_value = 1.0
vx = N.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Lk.new(hs.outputs['Image'], vx.inputs[6]); Lk.new(vm.outputs['Result'], vx.inputs[7])
Lk.new(vx.outputs[2], out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = -1.75
print('DEVICES_DONE')
exec(open(os.path.join(HERE, 'camera.py')).read())
