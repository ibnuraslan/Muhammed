# exec'd from film.py: prop animation (mill, space, stadium), the fan crowd, devices, compositor labels + grade, the camera, save.

# ================================================================== MILL props
LP = OB['LadlePivot']
for f, a in ((1, 34), (40, 40), (150, 41), (330, 41)):
    LP.rotation_euler = (math.radians(a), 0, 0); LP.keyframe_insert('rotation_euler', frame=f)
# pour stream: thickens as the ladle tilts; flow texture moves (W offset of the 4D noise)
POUR = OB['PourStream']
for f, b in ((1, 0.075), (40, 0.10), (330, 0.10)):
    POUR.data.bevel_depth = b; POUR.data.keyframe_insert('bevel_depth', frame=f)
for m_, sp in ((bpy.data.materials['Pour'], 0.12), (bpy.data.materials['Molten'], 0.012), (bpy.data.materials['PoolMolten'], 0.02), (bpy.data.materials['HotRod'], 0.05)):
    nz = m_.node_tree.nodes['Bubble']
    nz.inputs['W'].default_value = 0.0; nz.inputs['W'].keyframe_insert('default_value', frame=1)
    nz.inputs['W'].default_value = sp * FEND; nz.inputs['W'].keyframe_insert('default_value', frame=FEND)
    set_interp(m_.node_tree, 'LINEAR')
# pool surface rises a little (fills) 1-260
POOL = OB['Pool']
for f, z in ((1, TR_Z - 0.10), (260, TR_Z), (FEND, TR_Z)):
    POOL.location.z = z; POOL.keyframe_insert('location', index=2, frame=f)
# sparks: short ballistic arcs from the splash point, re-launched every ~40 frames (<= 36 objects)
SPLASH = V((1.5, TR_Y, TR_Z + 0.03))
for k in range(36):
    s = OB[f'Spark{k}']
    t0 = 1 + (k * 11) % 40
    for cyc in range(8):
        f0 = t0 + cyc * 40
        if f0 > 330: break
        v0 = V((rnd.uniform(-1.4, 1.4), rnd.uniform(-1.6, -0.2), rnd.uniform(1.2, 2.6)))
        for j in range(0, 26, 3):
            t = j / 60.0; p = SPLASH + v0 * t + V((0, 0, -4.9 * t * t))
            p.z = max(TR_Z - 0.4, p.z); s.location = p; s.keyframe_insert('location', frame=f0 + j)
    show_ranges(s, [(1, 330)])
# hot rod into the die + the wire tip travelling die -> capstan (330-440), then steady
WIRE = OB['Wire']
for f, v in ((1, 0.0), (335, 0.0), (440, 1.0), (FEND, 1.0)):
    WIRE.data.bevel_factor_end = v; WIRE.data.keyframe_insert('bevel_factor_end', frame=f)
ROD = OB['HotRod']
for f, x in ((1, DIE.x - 1.6), (335, DIE.x - 1.6), (440, DIE.x - 0.85)):
    ROD.location.x = x; ROD.keyframe_insert('location', index=0, frame=f)
# capstan + rollers spin
for nm, ax, turns in (('Capstan', 2, 6), ('CapstanCoil', 2, 6), ('DieRoller0', 1, 14), ('DieRoller1', 1, -14)):
    o = OB[nm]; o.rotation_mode = 'XYZ'
    base = list(o.rotation_euler)
    o.keyframe_insert('rotation_euler', index=ax, frame=330)
    e = list(base); e[ax] += 2 * math.pi * turns; o.rotation_euler = e; o.keyframe_insert('rotation_euler', index=ax, frame=800)
    set_interp(o, 'LINEAR')
# 1 cm device on the wire (3D, in focus with the wire macro): two lime ticks + a bracket + "1 cm" text
M_LIME = emit_mat('DevLime', '#B6FF3A', 9.0)
CALX = 8.70
cal = OB.new('Caliper', None); C_DEV.objects.link(cal); cal.location = (CALX, TR_Y, 0.92)
for sz in (-1, 1):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0); bmesh.ops.scale(bm, vec=(0.0015, 0.0015, 0.028), verts=bm.verts)
    me = bpy.data.meshes.new('CalTick'); bm.to_mesh(me); bm.free(); me.materials.append(M_LIME)
    t_ = OB.new(f'CalTick{sz}', me); C_DEV.objects.link(t_); t_.parent = cal; t_.location = (0, -0.006, sz * 0.0052); t_.rotation_euler = (math.radians(90), 0, 0)
    t_.visible_shadow = False
tcu = bpy.data.curves.new('CalText', 'FONT'); tcu.body = '1 cm'; tcu.align_x = 'CENTER'; tcu.size = 0.011
tcu.font = bpy.data.fonts.load(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'))
txo = OB.new('CalText', tcu); C_DEV.objects.link(txo); tcu.materials.append(M_LIME); txo.parent = cal
txo.location = (0.0, 0.0, 0.014); txo.visible_shadow = False
CALCAM = V((CALX, TR_Y, 0.92)) + V((0.05, 0.12, 0.26))   # steep, from above the open side: only the clean floor behind the wire
cal.rotation_euler = (CALCAM - cal.location).to_track_quat('Z', 'Y').to_euler()
for o in [cal] + list(cal.children): show_ranges(o, [(470, 551)])
show_ranges(txo, [(FEND + 5, FEND + 6)])   # the 1 cm text is a compositor label instead (legible at preview size)

# ================================================================== SPACE props
EPIV = OB['EarthSpin']
for f, a in ((1, 88), (J_SPACE1, 88), (J_STAD1, 98), (J_SPACE2, 150), (J_STAD2, 158)):
    EPIV.rotation_euler = (0, 0, math.radians(a)); EPIV.keyframe_insert('rotation_euler', frame=f)
set_interp(EPIV, 'LINEAR')
for fc in iter_fcurves(EPIV.animation_data.action):
    for k in fc.keyframe_points:
        if int(k.co.x) in (J_STAD1,): k.interpolation = 'CONSTANT'
BAND = OB['Band']
for f, s in ((1, 0.001), (660, 0.001), (690, 0.08), (740, 0.6), (790, 1.0), (805, 1.0)):
    BAND.scale = (1, 1, s); BAND.keyframe_insert('scale', frame=f)
show_ranges(BAND, [(660, 806)])
# make the band thickness grow in the tube (scale z only flattens); swap: scale the minor radius by a shape key instead
bk = BAND.shape_key_add(name='Basis'); thick = BAND.shape_key_add(name='Thick', from_mix=False)
cen = BAND.location.copy()
for i, v in enumerate(BAND.data.vertices):
    co = v.co.copy(); rr = math.hypot(co.x, co.y); ring_c = V((co.x / rr * ER * 1.03, co.y / rr * ER * 1.03, 0))
    d = co - ring_c; thick.data[i].co = ring_c + d * 5.0
    bk.data[i].co = ring_c + d * 0.02
BAND.scale = (1, 1, 1)
BAND.animation_data_clear()
show_ranges(BAND, [(660, 806)])
for f, v in ((660, 0.0), (690, 0.15), (740, 0.55), (790, 1.0)):
    thick.value = v; thick.keyframe_insert('value', frame=f)
# straight line: 12 pieces tangent to the equator at the camera-facing point, shoots off (806-830), ticks + gaps (980-1080)
P0 = E + V((0, -ER * 1.045, 0)); XD = V((1, 0, 0))
PIECES = [OB[f'LinePiece{k}'] for k in range(12)]
TICKS = []
for k, p_ in enumerate(PIECES):
    p_.rotation_euler = (0, math.radians(90), 0)
    c0 = P0 + XD * (12 + 24 * k)
    fa = 806 + 2 * k
    p_.location = c0; p_.scale = (1, 1, 0.001); p_.keyframe_insert('scale', frame=fa - 1); p_.keyframe_insert('location', frame=fa - 1)
    p_.scale = (1, 1, 1.0); p_.keyframe_insert('scale', frame=fa + 4)
    gap_f = 985 + 8 * k
    p_.location = c0; p_.keyframe_insert('location', frame=gap_f)
    p_.location = c0 + XD * (k * 1.1); p_.keyframe_insert('location', frame=gap_f + 10)
    show_ranges(p_, [(fa, 1094)])
    if k:
        bpy.ops.mesh.primitive_torus_add(major_radius=1.6, minor_radius=0.12, location=P0 + XD * (24 * k + (k - 0.5) * 1.1))
        t_ = bpy.context.active_object; t_.name = f'Tick{k}'; link_to(t_, C_DEV); t_.data.materials.append(emit_mat(f'TickM{k}', '#38E8F0', 12.0))
        t_.rotation_euler = (0, math.radians(90), 0); t_.visible_shadow = False
        show_ranges(t_, [(gap_f - 2, 1094)])
        TICKS.append(t_)
# falling sparks: 420 points from the line to the day side, GN instanced glowing beads, progress via a keyed modifier input
fm = bpy.data.meshes.new('FallPts'); pts0 = []; pts1 = []
for i in range(420):
    a = P0 + XD * rnd.uniform(0, 300) + V((0, rnd.uniform(-1, 1), rnd.uniform(-1, 1)))
    th = rnd.uniform(-1.2, 1.2); ph = rnd.uniform(-0.9, 0.9)
    b = E + V((ER * 1.0 * math.sin(th) * math.cos(ph), -ER * math.cos(th) * math.cos(ph), ER * math.sin(ph)))
    pts0.append(a); pts1.append(b)
fm.from_pydata([tuple(p) for p in pts0], [], [])
at = fm.attributes.new('p1', 'FLOAT_VECTOR', 'POINT'); at.data.foreach_set('vector', [c for p in pts1 for c in p])
ad_ = fm.attributes.new('delay', 'FLOAT', 'POINT'); ad_.data.foreach_set('value', [rnd.uniform(0, 0.35) for _ in pts0])
FALL = OB.new('FallSparks', fm); C_DEV.objects.link(FALL)
def gn_progress(name, inst_obj, scale):
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Progress', in_out='INPUT', socket_type='NodeSocketFloat')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    Nn = ng.nodes; Ln = ng.links
    gi = Nn.new('NodeGroupInput'); go = Nn.new('NodeGroupOutput')
    p1 = Nn.new('GeometryNodeInputNamedAttribute'); p1.data_type = 'FLOAT_VECTOR'; p1.inputs['Name'].default_value = 'p1'
    dl = Nn.new('GeometryNodeInputNamedAttribute'); dl.data_type = 'FLOAT'; dl.inputs['Name'].default_value = 'delay'
    pos = Nn.new('GeometryNodeInputPosition')
    sub = Nn.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; Ln.new(gi.outputs['Progress'], sub.inputs[0]); Ln.new(dl.outputs['Attribute'], sub.inputs[1])
    mul = Nn.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.use_clamp = True; mul.inputs[1].default_value = 1.6; Ln.new(sub.outputs[0], mul.inputs[0])
    mx = Nn.new('ShaderNodeMix'); mx.data_type = 'VECTOR'; Ln.new(mul.outputs[0], mx.inputs['Factor']); Ln.new(pos.outputs[0], mx.inputs[4]); Ln.new(p1.outputs['Attribute'], mx.inputs[5])
    sp_ = Nn.new('GeometryNodeSetPosition'); Ln.new(gi.outputs['Geometry'], sp_.inputs['Geometry']); Ln.new(mx.outputs[1], sp_.inputs['Position'])
    oi = Nn.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = inst_obj
    io = Nn.new('GeometryNodeInstanceOnPoints'); Ln.new(sp_.outputs[0], io.inputs['Points']); Ln.new(oi.outputs['Geometry'], io.inputs['Instance'])
    io.inputs['Scale'].default_value = (scale, scale, scale)
    Ln.new(io.outputs[0], go.inputs[0])
    return ng
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
bead_me = bpy.data.meshes.new('Bead'); bm.to_mesh(bead_me); bm.free(); bead_me.materials.append(emit_mat('FallSpark', '#FFC870', 25.0))
BEAD = OB.new('Bead', bead_me); bpy.data.collections['LIB'].objects.link(BEAD)
gm = FALL.modifiers.new('Fall', 'NODES'); gm.node_group = gn_progress('FallGN', BEAD, 0.9)
sock = [s.identifier for s in gm.node_group.interface.items_tree if s.name == 'Progress'][0]
for f, v in ((1, 0.0), (1094, 0.0), (1165, 1.35)):
    it = getattr(gm.properties.inputs, sock); it.value = v; it.keyframe_insert('value', frame=f)
show_ranges(FALL, [(1095, 1170)])
FALL.visible_shadow = False
# chain rings (80,000 km = 2 x around): reveal along the equator, loop 1 then loop 2
CR = [OB['ChainRing0'], OB['ChainRing1']]
for o, (fa, fb_) in zip(CR, ((2470, 2650), (2652, 2758))):
    o.data.bevel_factor_end = 0.0; o.data.keyframe_insert('bevel_factor_end', frame=fa)
    o.data.bevel_factor_end = 1.0; o.data.keyframe_insert('bevel_factor_end', frame=fb_)
    show_ranges(o, [(fa, J_STAD2 - 1)])
# chain head: a bright bead riding the reveal front
# (the ring end itself reads; no extra head)

# ================================================================== STADIUM: fan crowd (instanced MAIN proxies, coils glow staggered)
def make_proxy():
    acts = {}
    for o in [RIGO, GROOT] + [IKT[s][0] for s in 'RL'] + [IKT[s][1] for s in 'RL']:
        acts[o.name] = o.animation_data.action if o.animation_data else None
        if o.animation_data: o.animation_data.action = None
    kacts = {}
    for o in RIGO.children:
        if o.type == 'MESH' and o.data.shape_keys and o.data.shape_keys.animation_data:
            kacts[o.name] = o.data.shape_keys.animation_data.action; o.data.shape_keys.animation_data.action = None
    GROOT.location = (0, 0, 0); GROOT.rotation_euler = (0, 0, 0)
    for pb in RIGO.pose.bones:
        pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0); pb.location = (0, 0, 0)
    for s, y in (('R', -0.14), ('L', 0.14)):
        tgt, po, ik, cr = IKT[s]
        tgt.location = (0.30, y, 1.62); tgt.rotation_euler = (0, 0, 0); po.location = (-0.2, y * 6, 1.0); ik.influence = 1.0; cr.influence = 0.0
    vl.update(); dg = bpy.context.evaluated_depsgraph_get()
    parts = []
    for nm in ('Main_Body', 'Main_Shirt', 'Main_Trousers', 'Main_Hair', 'Main_Footwear'):
        o = OB[nm]; me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
        p = OB.new('Prx_' + nm, me); bpy.data.collections['LIB'].objects.link(p); p.matrix_world = o.matrix_world.copy()
        if me.shape_keys: p.shape_key_clear()
        parts.append(p)
    for o, a in zip([RIGO, GROOT] + [IKT[s][0] for s in 'RL'] + [IKT[s][1] for s in 'RL'], acts.values()):
        if o.animation_data: o.animation_data.action = a
    for nm, a in kacts.items(): OB[nm].data.shape_keys.animation_data.action = a
    for s in 'RL': IKT[s][2].influence = 0.0
    bpy.ops.object.select_all(action='DESELECT')
    for p in parts:
        p.select_set(True)
        dm = p.modifiers.new('D', 'DECIMATE'); dm.ratio = 0.03
    vl.objects.active = parts[0]
    for p in parts:
        vl.objects.active = p; bpy.ops.object.modifier_apply(modifier='D')
    vl.objects.active = parts[0]
    for p in parts: p.select_set(True)
    bpy.ops.object.join(); prx = vl.objects.active; prx.name = 'FanProxy'
    # coil in his hands (glowing lime, staggered by the instance random)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.16, minor_radius=0.045, major_segments=24, minor_segments=8, location=(0.36, 0, 1.62), rotation=(0, math.radians(90), 0))
    co = bpy.context.active_object; co.name = 'FanCoil'
    M_FC = bpy.data.materials.new('FanCoil'); M_FC.use_nodes = True
    Nf = M_FC.node_tree.nodes; Lf = M_FC.node_tree.links; Pf = Nf['Principled BSDF']
    Pf.inputs['Base Color'].default_value = (*srgb('#C9CED4'), 1); Pf.inputs['Metallic'].default_value = 1.0; Pf.inputs['Roughness'].default_value = 0.3
    Pf.inputs['Emission Color'].default_value = (*srgb('#B6FF3A'), 1)
    oi = Nf.new('ShaderNodeObjectInfo'); gv = Nf.new('ShaderNodeValue'); gv.name = 'Glow'
    sb = Nf.new('ShaderNodeMath'); sb.operation = 'MULTIPLY_ADD'; Lf.new(oi.outputs['Random'], sb.inputs[0]); sb.inputs[1].default_value = -0.6; Lf.new(gv.outputs[0], sb.inputs[2])
    cl = Nf.new('ShaderNodeMath'); cl.operation = 'MULTIPLY'; cl.use_clamp = True; cl.inputs[1].default_value = 5.0; Lf.new(sb.outputs[0], cl.inputs[0])
    st_ = Nf.new('ShaderNodeMath'); st_.operation = 'MULTIPLY'; st_.inputs[1].default_value = 2.5; Lf.new(cl.outputs[0], st_.inputs[0]); Lf.new(st_.outputs[0], Pf.inputs['Emission Strength'])
    co.data.materials.append(M_FC)
    co.select_set(True); prx.select_set(True); vl.objects.active = prx; bpy.ops.object.join()
    prx = vl.objects.active; link_to(prx, bpy.data.collections['LIB'])
    # shirt slot -> random palette (Object Info Random per instance)
    M_FS = bpy.data.materials.new('FanShirt'); M_FS.use_nodes = True
    Ns_ = M_FS.node_tree.nodes; Ls_ = M_FS.node_tree.links; Ps_ = Ns_['Principled BSDF']
    oi2 = Ns_.new('ShaderNodeObjectInfo'); crp = Ns_.new('ShaderNodeValToRGB'); crp.color_ramp.interpolation = 'CONSTANT'
    cols = ['#C9961E', '#2E6FD0', '#D7332B', '#2BA6A0', '#EDEDED', '#7A3FB0']
    crp.color_ramp.elements[0].color = (*srgb(cols[0]), 1)
    for i, c_ in enumerate(cols[1:]):
        e_ = crp.color_ramp.elements.new((i + 1) / len(cols)); e_.color = (*srgb(c_), 1)
    Ls_.new(oi2.outputs['Random'], crp.inputs['Fac']); Ls_.new(crp.outputs['Color'], Ps_.inputs['Base Color']); Ps_.inputs['Roughness'].default_value = 0.7
    for i, m_ in enumerate(prx.data.materials):
        if m_ and m_.name.startswith('Main_Shirt'): prx.data.materials[i] = M_FS
    prx.location = (0, 0, 0)
    return prx, M_FC
FANP, M_FANCOIL = make_proxy()
pts = [V(p[:3]) for p in sc['FAN_PTS']]; yaws = [p[3] for p in sc['FAN_PTS']]
for (cx, cy, cz, yaw) in sc['TOWN']:
    c_ = V((cx, cy, cz)); Rz = Matrix.Rotation(yaw, 3, 'Z')
    for j in range(5):
        pts.append(c_ + Rz @ V((rnd.uniform(-30, 30), rnd.uniform(-18, 18), 0.0))); yaws.append(rnd.uniform(0, 6.28))
fme = bpy.data.meshes.new('FanPts'); fme.from_pydata([tuple(p) for p in pts], [], [])
ya = fme.attributes.new('yaw', 'FLOAT', 'POINT'); ya.data.foreach_set('value', yaws)
FANS = OB.new('Fans', fme); bpy.data.collections['STADIUM'].objects.link(FANS)
ng = bpy.data.node_groups.new('FansGN', 'GeometryNodeTree')
ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry'); ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
Nn = ng.nodes; Ln = ng.links; gi = Nn.new('NodeGroupInput'); go = Nn.new('NodeGroupOutput')
oi = Nn.new('GeometryNodeObjectInfo'); oi.inputs['Object'].default_value = FANP
yn = Nn.new('GeometryNodeInputNamedAttribute'); yn.data_type = 'FLOAT'; yn.inputs['Name'].default_value = 'yaw'
cxyz = Nn.new('ShaderNodeCombineXYZ'); Ln.new(yn.outputs['Attribute'], cxyz.inputs['Z'])
io = Nn.new('GeometryNodeInstanceOnPoints'); Ln.new(gi.outputs[0], io.inputs['Points']); Ln.new(oi.outputs['Geometry'], io.inputs['Instance']); Ln.new(cxyz.outputs[0], io.inputs['Rotation'])
Ln.new(io.outputs[0], go.inputs[0])
FANS.modifiers.new('Fans', 'NODES').node_group = ng
gv = M_FANCOIL.node_tree.nodes['Glow']
for f, v in ((1, 0.0), (1560, 0.0), (1625, 0.7), (FEND, 0.7)):
    gv.outputs[0].default_value = v; gv.outputs[0].keyframe_insert('default_value', frame=f)
# town pitch outlines light up 1640-1690
M_OUT = bpy.data.materials['FieldOutline']; Pout = M_OUT.node_tree.nodes['Principled BSDF']
for f, v in ((1, 0.0), (1636, 0.0), (1672, 14.0), (FEND, 14.0)):
    Pout.inputs['Emission Strength'].default_value = v; Pout.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
# ghost 1 cm sparks rising from every stand + field into one skyward chain (2185-2420)
gme = bpy.data.meshes.new('GhostPts'); sel = rnd.sample(range(len(pts)), 700)
g0 = [pts[i] + V((0, 0, 1.7)) for i in sel]
g1 = [T + V((-PLX, 0, 0)) for PLX in [0]] and [T + V((rnd.uniform(-3, 3), rnd.uniform(-3, 3), 120 + rnd.uniform(0, 260))) for _ in sel]
gme.from_pydata([tuple(p) for p in g0], [], [])
a1 = gme.attributes.new('p1', 'FLOAT_VECTOR', 'POINT'); a1.data.foreach_set('vector', [c for p in g1 for c in p])
a2 = gme.attributes.new('delay', 'FLOAT', 'POINT'); a2.data.foreach_set('value', [rnd.uniform(0, 0.4) for _ in sel])
GH = OB.new('GhostSparks', gme); C_DEV.objects.link(GH)
bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0)
gb = bpy.data.meshes.new('GhostBead'); bm.to_mesh(gb); bm.free(); gb.materials.append(emit_mat('GhostGlow', '#7FF7FF', 16.0))
GB = OB.new('GhostBead', gb); bpy.data.collections['LIB'].objects.link(GB)
gm2 = GH.modifiers.new('Rise', 'NODES'); gm2.node_group = gn_progress('GhostGN', GB, 0.35)
sock2 = [s.identifier for s in gm2.node_group.interface.items_tree if s.name == 'Progress'][0]
for f, v in ((1, 0.0), (2185, 0.0), (2420, 1.05)):
    it = getattr(gm2.properties.inputs, sock2); it.value = v; it.keyframe_insert('value', frame=f)
show_ranges(GH, [(2186, J_SPACE2 - 1)]); GH.visible_shadow = False
# the skyward chain that the sparks join (a glowing column above the pitch, grows 2280-2420)
M_CH = bpy.data.materials['ChainGlow']
bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.6, radius2=0.6, depth=1.0); bmesh.ops.translate(bm, vec=(0, 0, 0.5), verts=bm.verts)
chm = bpy.data.meshes.new('SkyChain'); bm.to_mesh(chm); bm.free(); chm.materials.append(M_CH)
SKC = OB.new('SkyChain', chm); C_DEV.objects.link(SKC); SKC.location = T + V((0, 0, 120)); SKC.visible_shadow = False
for f, s in ((2270, 0.001), (2420, 420.0)):
    SKC.scale = (1, 1, s); SKC.keyframe_insert('scale', frame=f)
show_ranges(SKC, [(2271, J_SPACE2 - 1)])
# the 1 cm piece: drops from the jaw into the tray at the snip (2140 -> 2150), then stays
PC = OB['OneCmPiece']
for f, z in ((1, 0.075), (2140, 0.075), (2146, 0.03), (2150, 0.012), (2153, 0.016), (2156, 0.012)):
    PC.location = (0.0, -0.08 if f >= 2146 else 0.0, z); PC.keyframe_insert('location', frame=f)
# cloud cards: above the mill roof (the rise), above the stadium (the descents) - alpha noise planes
M_CC = bpy.data.materials.new('CloudCard'); M_CC.use_nodes = True
Nc = M_CC.node_tree.nodes; Lc = M_CC.node_tree.links
for n in list(Nc):
    if n.type == 'BSDF_PRINCIPLED': Nc.remove(n)
tcn = Nc.new('ShaderNodeTexCoord'); nzc = Nc.new('ShaderNodeTexNoise'); nzc.inputs['Scale'].default_value = 3.0; nzc.inputs['Detail'].default_value = 8
Lc.new(tcn.outputs['Generated'], nzc.inputs['Vector'])
gr = Nc.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; mpc = Nc.new('ShaderNodeMapping'); mpc.inputs['Location'].default_value = (-0.5, -0.5, 0)
Lc.new(tcn.outputs['Generated'], mpc.inputs['Vector']); Lc.new(mpc.outputs[0], gr.inputs['Vector'])
mulc = Nc.new('ShaderNodeMath'); mulc.operation = 'MULTIPLY'; Lc.new(nzc.outputs['Fac'], mulc.inputs[0]); Lc.new(gr.outputs['Fac'], mulc.inputs[1])
rc = Nc.new('ShaderNodeMapRange'); rc.inputs['From Min'].default_value = 0.22; rc.inputs['From Max'].default_value = 0.42; Lc.new(mulc.outputs[0], rc.inputs['Value'])
tr_ = Nc.new('ShaderNodeBsdfTransparent'); df = Nc.new('ShaderNodeBsdfDiffuse'); df.inputs['Color'].default_value = (1, 1, 1, 1)
em_ = Nc.new('ShaderNodeEmission'); em_.inputs['Strength'].default_value = 0.6
ad2 = Nc.new('ShaderNodeAddShader'); Lc.new(df.outputs[0], ad2.inputs[0]); Lc.new(em_.outputs[0], ad2.inputs[1])
mxs = Nc.new('ShaderNodeMixShader'); Lc.new(rc.outputs['Result'], mxs.inputs['Fac']); Lc.new(tr_.outputs[0], mxs.inputs[1]); Lc.new(ad2.outputs[0], mxs.inputs[2])
Lc.new(mxs.outputs[0], Nc['Material Output'].inputs[0])
def cloud_cards(centre, n, z0, z1, spread, size, tag):
    for k in range(n):
        bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=size / 2)
        me = bpy.data.meshes.new(f'Cloud{tag}{k}'); bm.to_mesh(me); bm.free(); me.materials.append(M_CC)
        o = OB.new(f'Cloud{tag}{k}', me); C_FX.objects.link(o)
        o.location = centre + V((rnd.uniform(-spread, spread), rnd.uniform(-spread, spread), z0 + (z1 - z0) * k / max(1, n - 1)))
        o.rotation_euler = (0, 0, rnd.uniform(0, 6.28)); o.visible_shadow = False
        show_ranges(o, RNG_[tag])
RNG_ = {'M': [(FEND + 5, FEND + 6)], 'S': [(FEND + 5, FEND + 6)]}   # v202: no clouds anywhere (director sky rule)
cloud_cards(V((9.3, 1.0, 0)), 4, 70, 140, 6, 60, 'M')
cloud_cards(CART_P, 3, 150, 220, 40, 120, 'S')

# ================================================================== compositor: labels (image overlays, upper frame) + grade
vl.use_pass_object_index = True
ng = bpy.data.node_groups.new('Comp', 'CompositorNodeTree'); sc.compositing_node_group = ng
ng.interface.new_socket('Image', in_out='OUTPUT', socket_type='NodeSocketColor')
Nn = ng.nodes; Ln = ng.links
rl_ = Nn.new('CompositorNodeRLayers'); out_ = Nn.new('NodeGroupOutput'); cur = rl_.outputs['Image']
gl = Nn.new('CompositorNodeGlare'); gl.name = 'Glare'; Ln.new(cur, gl.inputs['Image'])
gl.inputs['Type'].default_value = 'Fog Glow'; gl.inputs['Threshold'].default_value = 1.2; gl.inputs['Strength'].default_value = 0.35
cur = gl.outputs['Image']
cv = Nn.new('CompositorNodeCurveRGB'); cv.name = 'Grade'; Ln.new(cur, cv.inputs['Image'])
c = cv.mapping.curves[3]; c.points[0].location = (0.0, 0.0); c.points[1].location = (1.0, 1.0)
c.points.new(0.06, 0.05); c.points.new(0.25, 0.20); c.points.new(0.75, 0.82); cv.mapping.update()
hs = Nn.new('CompositorNodeHueSat'); hs.name = 'Sat'; Ln.new(cv.outputs['Image'], hs.inputs['Image']); hs.inputs['Saturation'].default_value = 1.08
el = Nn.new('CompositorNodeEllipseMask'); el.inputs['Size'].default_value = (0.95, 0.85)
blv = Nn.new('CompositorNodeBlur'); Ln.new(el.outputs['Mask'], blv.inputs['Image']); blv.inputs['Size'].default_value = (220, 220)
vm = Nn.new('ShaderNodeMapRange'); Ln.new(blv.outputs['Image'], vm.inputs['Value']); vm.inputs['To Min'].default_value = 0.86; vm.inputs['To Max'].default_value = 1.0
vx = Nn.new('ShaderNodeMix'); vx.data_type = 'RGBA'; vx.blend_type = 'MULTIPLY'; vx.inputs['Factor'].default_value = 1.0
Ln.new(hs.outputs['Image'], vx.inputs[6]); Ln.new(vm.outputs['Result'], vx.inputs[7]); cur = vx.outputs[2]
LABELS = [   # key, f_in, f_out, y (px from frame centre, +up, 1080x1920 design), scale
    ('year', 150, 329, 560, 1.0), ('cmthick', 466, 551, 560, 1.0),
    ('cnt3_0', 690, 699, 600, 1.0), ('cnt3_1', 700, 709, 600, 1.0), ('cnt3_2', 710, 719, 600, 1.0), ('cnt3_3', 720, 729, 600, 1.0),
    ('cnt3_4', 730, 739, 600, 1.0), ('cnt3_5', 740, 749, 600, 1.0), ('cnt3_6', 750, 769, 600, 1.0), ('bn3', 770, 870, 600, 1.0),
    ('div', 985, 1085, 600, 1.0),
    ('m360', 1368, 1555, 640, 1.0),
    ('m346', 1872, 1984, 620, 1.0), ('fits', 1986, 2062, 620, 1.0),
    ('cm1', 2142, 2235, 620, 1.0),
    ('cnt8_0', 2510, 2529, 600, 1.0), ('cnt8_1', 2530, 2549, 600, 1.0), ('cnt8_2', 2550, 2569, 600, 1.0), ('cnt8_3', 2570, 2589, 600, 1.0),
    ('cnt8_4', 2590, 2609, 600, 1.0), ('cnt8_5', 2610, 2652, 600, 1.0), ('x1', 2653, 2758, 600, 1.0), ('x2', 2759, 2800, 600, 1.0),
    ('left360', 2955, 2989, 640, 1.0), ('left35999', 2990, 3050, 640, 1.0),
]
def res_driver(sock, expr, propname=None):
    fc = sock.driver_add('default_value'); d = fc.driver; d.type = 'SCRIPTED'
    for vn, path in (('rx', 'render.resolution_x'), ('pc', 'render.resolution_percentage')):
        v = d.variables.new(); v.name = vn; v.type = 'SINGLE_PROP'; v.targets[0].id_type = 'SCENE'; v.targets[0].id = sc; v.targets[0].data_path = path
    if propname:
        v = d.variables.new(); v.name = 'k'; v.type = 'SINGLE_PROP'; v.targets[0].id_type = 'SCENE'; v.targets[0].id = sc; v.targets[0].data_path = f'["{propname}"]'
    d.expression = expr
for i, (key, fa, fb_, y, s) in enumerate(LABELS):
    im = Nn.new('CompositorNodeImage'); im.image = bpy.data.images.load(os.path.join(LBL, key + '.png'))
    tf = Nn.new('CompositorNodeTransform'); Ln.new(im.outputs['Image'], tf.inputs['Image'])
    pn = f'L{i}'; sc[pn] = 0.0
    hard = key.startswith('cnt8_') or key == 'x1'        # 80,000 km counter steps: hard swaps (no blink between values)
    seq = ([(1, 0.0), (fa - 1, 0.0), (fa, 1.0), (fb_, 1.0), (fb_ + 1, 0.0)] if hard or fb_ - fa <= 14 else
           [(1, 0.0), (fa - 1, 0.0), (fa, 0.55), (fa + 4, 1.12), (fa + 7, 1.0), (fb_ - 3, 1.0), (fb_, 0.0)])
    for f, v in seq:
        sc[pn] = v; sc.keyframe_insert(f'["{pn}"]', frame=max(1, f))
    res_driver(tf.inputs['Scale'], f'{s}*max(k,0.001)*rx*pc/100/1080', pn)
    res_driver(tf.inputs['Y'], f'{y}*rx*pc/100/1080')
    ao = Nn.new('CompositorNodeAlphaOver'); Ln.new(cur, ao.inputs['Background']); Ln.new(tf.outputs['Image'], ao.inputs['Foreground'])
    res_driver(ao.inputs['Factor'], 'min(1.0, k*3)', pn)
    cur = ao.outputs['Image']
for fc in iter_fcurves(sc.animation_data.action):
    if fc.data_path.startswith('["L'):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
Ln.new(cur, out_.inputs[0])
sc.render.use_compositing = True; sc.render.compositor_device = 'CPU'
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass
sc.view_settings.exposure = 0.6

exec(open(os.path.join(HERE, 'film_cam.py')).read())
