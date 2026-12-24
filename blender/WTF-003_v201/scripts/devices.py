# exec'd from film.py: highlight devices, one named object on its word (clamp outline, six-inch bracket, slot pulse, crack, break ring,
# intestine glow, pain ring, card pop, clock spin).
def glow_mat(name, hexc, strength=8.0, outline=False):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    e = N.new('ShaderNodeEmission'); e.inputs['Color'].default_value = (*srgb(hexc), 1); e.inputs['Strength'].default_value = strength
    tr = N.new('ShaderNodeBsdfTransparent'); amt = N.new('ShaderNodeValue'); amt.name = 'AMT'; amt.outputs[0].default_value = 1.0
    fac = amt.outputs[0]
    if outline:
        g = N.new('ShaderNodeNewGeometry'); mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'
        L.new(g.outputs['Backfacing'], mu.inputs[0]); L.new(amt.outputs[0], mu.inputs[1]); fac = mu.outputs[0]
    mx = N.new('ShaderNodeMixShader'); L.new(fac, mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(e.outputs[0], mx.inputs[2])
    L.new(mx.outputs[0], N['Material Output'].inputs[0]); return m
def key_amt(m, keys):
    s = m.node_tree.nodes['AMT'].outputs[0]
    for f, v in keys: s.default_value = v; s.keyframe_insert('default_value', frame=f)
def on_off(f0, f1, r=8, peak=1.0):
    return [(1, 0.0), (f0, 0.0), (f0 + r, peak), (f1 - r, peak), (f1, 0.0)]
def outline_clamp(root, name, mat, thick=0.0014):
    out = []
    for src in root.children:
        if src.hide_render and src.name.endswith(('_J', '_H')) and not src.animation_data: pass
        o = OB.new(f'{name}_{src.name[-1]}', src.data); C_DEV.objects.link(o); o.parent = root; o.matrix_basis = src.matrix_basis.copy()
        sol = o.modifiers.new('Sol', 'SOLIDIFY'); sol.thickness = 0.0025 + thick * 2; sol.offset = 0.0
        o.modifiers.new('Sub', 'SUBSURF').levels = 1
        dp = o.modifiers.new('Hull', 'DISPLACE'); dp.direction = 'NORMAL'; dp.mid_level = 0.0; dp.strength = thick
        o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = mat
        if src.name.endswith('_J') and root is SCB:      # the jaws piece moves at the break: follow it
            o.parent = src; o.matrix_basis = Matrix.Identity(4)
        out.append(o)
    return out
def torus(name, R, r, mat, coll_=C_DEV):
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=r, major_segments=64, minor_segments=8)
    o = bpy.context.active_object; o.name = name; link_to(o, coll_); o.data.materials.append(mat); return o
def pop_scale(o, keys):
    for f, s_ in keys: o.scale = (s_, s_, s_); o.keyframe_insert('scale', frame=f)

YEL = '#FFE23A'; RED = '#FF2B2B'; WHITE = '#FFFFFF'; PINK = '#FF6FA8'
# ---- S3: whole clamp outline on "clamp" (f347-420); S6: old clamp outline "sitting beside" (f735-800); S9: split outline red (f1200-1290)
m_o1 = glow_mat('Dev_ClampOutline', YEL, 9.0, outline=True)
O1 = outline_clamp(SCL, 'Dev_ClampHull', m_o1, 0.0016)
key_amt(m_o1, on_off(347, 425))
m_o2 = glow_mat('Dev_OldClampOutline', YEL, 9.0, outline=True)
O2 = outline_clamp(SCB, 'Dev_OldClampHull', m_o2, 0.0016)
key_amt(m_o2, on_off(738, 800) + [(1198, 0.0), (1204, 1.0), (1290, 1.0), (1300, 0.0)])
for o in O1: show_ranges(o, [(340, 430)], FEND)
for o in O2: show_ranges(o, [(730, 805), (1195, 1302)], FEND)
# break: outline colour turns red at the split
e2 = m_o2.node_tree.nodes['Emission'].inputs['Color']
for f, c in ((1, YEL), (1199, YEL), (1200, RED)):
    e2.default_value = (*srgb(c), 1); e2.keyframe_insert('default_value', frame=f)
const_interp(m_o2.node_tree) if False else None
# ---- S3 six-inch bracket: white bar with end ticks along the clamp, grows from its middle (f282-300), out f342
m_br = glow_mat('Dev_Bracket', WHITE, 5.0)
BR = OB.new('Dev_Bracket', None); C_DEV.objects.link(BR); BR.parent = SCL
y0, y1 = -0.164, 0.063; xo = 0.055
def bar(name, size, loc):
    bpy.ops.mesh.primitive_cube_add(size=1); o = bpy.context.active_object; o.name = name; link_to(o, C_DEV)
    o.scale = size; bpy.ops.object.transform_apply(scale=True); o.data.materials.append(m_br); o.parent = BR; o.location = loc; return o
bar('Dev_BracketBar', (0.0022, y1 - y0, 0.0022), (xo, (y0 + y1) / 2, 0))
for k, y in enumerate((y0, y1)): bar(f'Dev_BracketEnd{k}', (0.016, 0.0022, 0.0022), (xo, y, 0))
for k in range(1, 6):
    y = y0 + (y1 - y0) * k / 6; bar(f'Dev_BracketTick{k}', (0.008, 0.0016, 0.0016), (xo - 0.004, y, 0))
BR.location = (0, 0, 0)
for f, sy in ((282, 0.02), (298, 1.08), (304, 1.0), (338, 1.0), (346, 0.02)):
    BR.scale = (1, sy, 1); BR.keyframe_insert('scale', frame=f)
vis(BR, [(282, 346)])
# ---- S3 white ring pop on the clamp rings at "clamp" (f347)
m_rg = glow_mat('Dev_Ring', WHITE, 6.0)
RG = torus('Dev_RingPop', 0.05, 0.0025, m_rg); RG.parent = SCL; RG.location = (0.0, -0.135, 0.004)
pop_scale(RG, ((343, 0.3), (350, 1.15), (356, 1.0), (380, 1.0), (390, 0.2)))
vis(RG, [(343, 390)])
# ---- S2 / loop: the empty slot pulses red on the 1998 tray (f216-262)
m_sl = glow_mat('Dev_SlotMat', RED, 4.0)
for o in SLOT.children:
    o.material_slots[0].link = 'OBJECT'; o.material_slots[0].material = m_sl
key_amt(m_sl, [(1, 0.0), (216, 0.0), (224, 1.0), (234, 0.35), (244, 1.0), (254, 0.35), (264, 0.0)])
vis(SLOT, [(214, 266)])
# ---- S6: the crack grows across the lock (f770-800) + a small red ring
CRK.scale = (0.0001, 0.0009, 0.004); CRK.keyframe_insert('scale', frame=770)
CRK.scale = (0.009, 0.0009, 0.004); CRK.keyframe_insert('scale', frame=800)
m_rr = glow_mat('Dev_RedRing', RED, 6.0)
RR = torus('Dev_CrackRing', 0.028, 0.0018, m_rr); RR.parent = SCB; RR.location = (0, 0, 0.003)
pop_scale(RR, ((786, 0.3), (794, 1.2), (800, 1.0), (816, 1.0), (824, 0.2)))
vis(RR, [(786, 824)])
# ---- S9: the break flash ring at the split (f1200)
RB = torus('Dev_BreakRing', 0.03, 0.0022, m_rr); RB.parent = SCB; RB.location = (0, 0, 0.003)
pop_scale(RB, ((1198, 0.3), (1206, 1.35), (1214, 1.0), (1250, 1.0), (1262, 0.2)))
vis(RB, [(1198, 1262)])
# ---- S6: pink glow on the intestines on "intestines" (f762-825)
for mm in (M_INT, M_COL):
    pr = mm.node_tree.nodes['Principled BSDF']
    pr.inputs['Emission Color'].default_value = (*srgb(PINK), 1)
    for f, v in ((1, 0.0), (760, 0.0), (770, 0.6), (790, 0.15), (800, 0.6), (822, 0.0)):
        pr.inputs['Emission Strength'].default_value = v; pr.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
# ---- S7: red pain ring pulsing on MAIN's belly (f899-966), parented to the spine bone
m_pn = glow_mat('Dev_PainRing', RED, 7.0)
PN = torus('Dev_PainRing', 0.085, 0.004, m_pn)
sc.frame_set(899); vl.update()
bp_, fr_ = belly_pt(fwd=0.16)
PN.matrix_world = Matrix.Translation(bp_ + fr_ * 0.02) @ (fr_.to_track_quat('Z', 'Y').to_matrix().to_4x4())
mw = PN.matrix_world.copy(); PN.parent = MRIG; PN.parent_type = 'BONE'; PN.parent_bone = P + 'Spine'; vl.update(); PN.matrix_world = mw
for f, s_ in ((895, 0.3), (902, 1.15), (910, 0.95), (925, 1.1), (940, 0.95), (955, 1.1), (966, 0.3)):
    PN.scale = (s_, s_, s_); PN.keyframe_insert('scale', frame=f)
vis(PN, [(895, 966)])
# ---- S1: sticker card with the wrecked car over MAIN's head at "car accident" (f144-212)
sc.frame_set(150); vl.update()
hd = MRIG.matrix_world @ MRIG.pose.bones[P + 'Head'].head
CARD.location = hd + V((0.10, 0.30, 0.40)); CARD.rotation_euler = (0, 0, math.radians(120))
pop_scale(CARD, ((142, 0.01), (149, 1.12), (154, 1.0), (204, 1.0), (212, 0.01)))
for f in (142, 212):
    WR_R.rotation_euler = (0, 0, math.radians(-50 if f == 142 else -10)); WR_R.keyframe_insert('rotation_euler', frame=f)
vis(CARD, [(142, 212)])
# ---- S10: the wall clock's hands race (three hours, f1316-1400): minute hand 3 turns, hour hand 90 deg
def hand_obj(key): return next(o for o in CLK_O if key in o.name)
for key, turns in (('minute', 3.0), ('hours', 0.25), ('second', 12.0)):
    h_ = hand_obj(key)
    base = h_.rotation_euler.copy()
    for f, t in ((1, 0.0), (1316, 0.0), (1400, 1.0)):
        h_.rotation_euler = base; h_.rotation_euler.rotate_axis('Y', -turns * 2 * math.pi * t); h_.keyframe_insert('rotation_euler', frame=f)
# ---- logo: the ward bedside logo (SUR) + the mug; make sure the bedside one is on
LB = OB.get('Logo_Bedside')
if LB: LB.hide_render = False; LB.hide_viewport = False
# ---- ward: bedside dish with the two pieces (S11), on the bedside table top
BT = OB.get('Bedside_Table')
vl.update()
if BT:
    pts = [BT.matrix_world @ V(c) for c in BT.bound_box]
    bt_top = max(p.z for p in pts); btc = sum(pts, V()) / 8
    print('BEDSIDE', btc, bt_top)
    DISH2 = kidney('KidneyDishWard', C_PR); DISH2.location = V((btc.x, btc.y, bt_top + 0.001)); DISH2.rotation_euler = (0, 0, math.radians(20))
    for nm, src_, loc, rz in (('WardPieceA', 'H', (0.055, 0.0, 0.007), 94), ('WardPieceB', 'J', (-0.035, 0.008, 0.006), 275)):
        rt, objs = clamp_obj(nm, C_PR, RSC, M_STEEL_OLD)
        for o in objs:
            if not o.name.endswith(src_): o.hide_render = True; o.hide_viewport = True
        rt.parent = DISH2; rt.location = loc; rt.rotation_euler = (0, 0, math.radians(rz))
    show_ranges(DISH2, [(WH['s11'], WH['s11b'] - 1)], FEND)
    for o in DISH2.children_recursive:
        if o.type == 'MESH' and not o.hide_render: show_ranges(o, [(WH['s11'], WH['s11b'] - 1)], FEND)

# ---- eye tape while MAIN is under anaesthesia (both OR surgeries): two small white strips on the closed lids, on the head bone
M_TAPE = mat_basic('EyeTape', '#E7C3A1', rough=0.55)          # skin-tone medical tape (white read as blank eyes)
sc.frame_set(110); vl.update()
c_, fr_, rt_, up_ = basis(MRIG, MR, 110) if 'basis' in globals() else (None, None, None, None)
Rm_ = MR.matrix_world.to_3x3(); frw = (Rm_ @ V((1, 0, 0))).normalized()
hbone = MRIG.pose.bones[P + 'Head']; Hm = MRIG.matrix_world @ hbone.matrix
for nm in ('Main_Eye_L', 'Main_Eye_R'):
    e_ = OB[nm]; dg = bpy.context.evaluated_depsgraph_get(); ev = e_.evaluated_get(dg)
    vs = [ev.matrix_world @ v.co for v in ev.data.vertices]; ctr = sum(vs, V()) / len(vs)
    front = max(v.dot(frw) for v in vs)
    pos = ctr + frw * (front - ctr.dot(frw) + 0.004)
    bpy.ops.mesh.primitive_cube_add(size=1); tp = bpy.context.active_object; tp.name = 'Tape_' + nm[-1]; link_to(tp, C_PR)
    tp.scale = (0.034, 0.016, 0.0015); bpy.ops.object.transform_apply(scale=True); bevel_all(tp, 0.003, 2); tp.data.materials.append(M_TAPE)
    upw = (Hm.to_3x3() @ V((0, 1, 0))).normalized()
    side = upw.cross(frw).normalized(); upo = frw.cross(side).normalized()
    tp.matrix_world = Matrix.Translation(pos) @ Matrix((side, upo, frw)).transposed().to_4x4()
    mw = tp.matrix_world.copy(); tp.parent = MRIG; tp.parent_type = 'BONE'; tp.parent_bone = P + 'Head'; vl.update(); tp.matrix_world = mw
    show_ranges(tp, [(1, WH['s3'] - 1), (WH['s10'], WH['s11'] - 1), (WH['s11b'], FEND)], FEND)
