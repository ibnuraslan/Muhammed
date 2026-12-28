# exec'd from film.py: S33-S38. The flashback (daylight, historical): MAIN in his clean tee at the ship's rail, the torpedo
# wake, the fireball, the ship going down; then alone on the raft with almost nothing (torch, tin, rope coil, knife).
FB0, FB1 = 1503, 1646
ship.location = SHIP_OFF; ship.rotation_euler = (0, 0, 0)
ship.keyframe_insert('location', frame=1); ship.keyframe_insert('location', frame=1645)
ship.keyframe_insert('rotation_euler', frame=1); ship.keyframe_insert('rotation_euler', frame=1645)
for x in [ship] + list(ship.children_recursive):
    if x.type == 'MESH': x.pass_index = 10
show_between(ship, FB0, 1706)
# the raft and everything on it is hidden while he is on the ship
RAFT_OBJS = [o for o in bpy.data.collections['RAFT'].all_objects if o.name != 'RaftRig']
for o in RAFT_OBJS:
    if o.type != 'EMPTY': show_between(o, 1, FB0) if False else None
for o in RAFT_OBJS:
    if o.type in ('MESH', 'CURVE'):
        key_hide(o, 1, False); key_hide(o, FB0, True); key_hide(o, FB1, False)
for o in (TORCH_DECK, KN_DECK):
    for x in [o] + list(o.children_recursive):
        key_hide(x, FB0, True); key_hide(x, FB1, False)
# ---- S33: he looks out over the rail (clean look); S34 the wake streaks in; S35 the hit, he ducks behind one raised forearm
sc.frame_set(1540); bpy.context.view_layer.update(); _dg = bpy.context.evaluated_depsgraph_get()
_h = sc.ray_cast(_dg, V3((7.0, -40.0, 1.5)), V3((0, 1, 0)), distance=60)
HIT = (_h[1] + V3((0, -0.3, 0))) if _h[0] else V3((7.0, -3.6, 1.2))     # on the hull at the waterline, below/right of him
print('HIT', HIT)
grip(rig, FB0, 'L', 'relaxed'); grip(rig, FB0, 'R', 'relaxed')
RAIL_Z = SHIP_DECK_Z + 1.05
for f in (FB0, 1530, 1561, 1590):
    hand('L', f, local_pt(f, 0.42, 0.22, RAIL_Z), swing=75, twist=0, preset='relaxed')
    hand('R', f, local_pt(f, 0.42, -0.22, RAIL_Z), swing=75, twist=0, preset='relaxed')
bodies([(FB0, 4, 6, 10), (1530, 4, 4, -6, 2), (1561, 10, 24, -30), (1585, 12, 30, -34)])
face(FB0, 'content'); face(1518, 'neutral'); face(1534, 'wonder'); face(1556, 'surprise', 5); face(1570, 'fear', 5); face(1586, 'jawdrop', 5)
blink(1525)
# ducking: right forearm up as a shield in front of the face (no crossed arms), knees bend, turns away from the blast
hand('R', 1604, local_pt(1604, 0.40, -0.12, SHIP_DECK_Z + 1.45), swing=120, twist=70, preset='fist')
hand('L', 1604, local_pt(1604, 0.10, 0.25, SHIP_DECK_Z + 0.95), swing=30, preset='relaxed')
grip(rig, 1604, 'R', 'fist')
for f in (1625, 1646):
    hand('R', f, local_pt(f, 0.42, -0.10, SHIP_DECK_Z + 1.42), swing=120, twist=70, preset='fist')
    hand('L', f, local_pt(f, 0.10, 0.25, SHIP_DECK_Z + 0.95), swing=30, preset='relaxed')
bodies([(1601, 16, 20, 30, -6), (1625, 18, 22, 34, -6), (1646, 16, 20, 30)])
face(1598, 'fear', 3); face(1612, 'jawdrop', 6); face(1630, 'fear')
# torpedo wake: a white foam ribbon growing toward the hull (1561 -> 1598)
wk_pts = [(HIT.x - 26 + 26 * k / 30, HIT.y - 22 + 22 * k / 30 + 0.6 * math.sin(k * 0.5), -0.07) for k in range(31)]
bm = bmesh.new(); vs_ = []
for k_ in range(41):
    t_ = k_ / 40; w_ = 0.12 + 0.35 * t_
    vs_.append((bm.verts.new((t_, -w_ / 30, 0)), bm.verts.new((t_, w_ / 30, 0))))
for k_ in range(40): bm.faces.new((vs_[k_][0], vs_[k_ + 1][0], vs_[k_ + 1][1], vs_[k_][1]))
me_ = bpy.data.meshes.new('TorpedoWake'); bm.to_mesh(me_); bm.free(); me_.materials.append(emit_mat('Wake', '#F4FFFF', 0.9))
WAKE = bpy.data.objects.new('TorpedoWake', me_); C_FX.objects.link(WAKE)
_d = (HIT - V3((HIT.x + 24, HIT.y - 20, 0))); _d.z = 0; L_ = _d.length
WAKE.location = HIT - _d + V3((0, 0, -0.07 - HIT.z)); WAKE.rotation_euler = (0, 0, math.atan2(_d.y, _d.x))
key_scale(WAKE, 1561, (0.02 * L_, 30, 1)); key_scale(WAKE, 1598, (L_, 30, 1))
show_between(WAKE, 1561, 1646); set_index(WAKE, 11)
# fireball: nested emissive noise spheres (orange core -> yellow), a smoke column, debris + a huge splash
def fire_mat(name, c1, c2, strength):
    m = bpy.data.materials.new(name); m.use_nodes = True; N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N):
        if n.type == 'BSDF_PRINCIPLED': N.remove(n)
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.5; nz.inputs['Detail'].default_value = 8
    cr = N.new('ShaderNodeValToRGB'); L.new(nz.outputs['Fac'], cr.inputs['Fac'])
    cr.color_ramp.elements[0].color = (*srgb(c1), 1); cr.color_ramp.elements[1].color = (*srgb(c2), 1)
    e = N.new('ShaderNodeEmission'); L.new(cr.outputs['Color'], e.inputs['Color']); e.inputs['Strength'].default_value = strength
    L.new(e.outputs[0], N['Material Output'].inputs[0]); return m
FIRE = []
PUFFS = [(1.6, '#FF9A10', '#FFD040', 3.2, (0, 0, 0)), (2.0, '#FF5A00', '#FF9A20', 2.0, (1.4, -0.4, 0.8)), (1.8, '#F04A00', '#FF8A10', 1.8, (-1.3, -0.2, 1.0)),
         (2.3, '#D83000', '#FF6A00', 1.3, (0.3, -0.8, 2.2)), (1.5, '#FF7010', '#FFB030', 2.4, (0.9, 0.3, -0.4)), (1.9, '#C02800', '#FF5A00', 1.0, (-0.6, -0.6, 2.8))]
for k, (r, c1, c2, st, po) in enumerate(PUFFS):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1.0)
    for v in bm.verts:
        n_ = v.co.copy(); v.co *= 1 + 0.22 * math.sin(n_.x * 7 + k * 1.7) * math.cos(n_.y * 6 - k) + 0.12 * math.sin(n_.z * 11 + k)
    me = bpy.data.meshes.new('Fire%d' % k); bm.to_mesh(me); bm.free(); me.materials.append(fire_mat('FireM%d' % k, c1, c2, st))
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('Fire%d' % k, me); C_FX.objects.link(o)
    f0_ = 1599 + k
    key_scale(o, f0_, 0.05); key_scale(o, f0_ + 7, r * 0.8); key_scale(o, 1630, r); key_scale(o, 1646, r * 1.1)
    key_loc(o, f0_, HIT + V3((0, -0.6, 0.5)) + V3(po) * 0.3); key_loc(o, 1646, HIT + V3((0, -1.2, 2.5)) + V3(po) * 1.3)
    show_between(o, 1599, 1680); set_index(o, 12); FIRE.append(o)
# warm key from the blast (point light, keyed)
fl = bpy.data.lights.new('BlastLight', 'POINT'); fl.color = srgb('#FF8A30'); fl.shadow_soft_size = 2.0
FL = bpy.data.objects.new('BlastLight', fl); C_FX.objects.link(FL); FL.location = HIT + V3((0, -3, 3))
for f, e in ((1, 0), (1598, 0), (1602, 60000), (1620, 35000), (1646, 20000), (1680, 0)):
    fl.energy = e; fl.keyframe_insert('energy', frame=f)
M_SMOKE = bpy.data.materials.new('Smoke'); M_SMOKE.use_nodes = True
_ps = M_SMOKE.node_tree.nodes['Principled BSDF']; _ps.inputs['Base Color'].default_value = (*srgb('#3A3532'), 1); _ps.inputs['Roughness'].default_value = 1
for k in range(6):
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
    for v in bm.verts: v.co *= 1 + 0.2 * math.sin(v.co.z * 6 + k)
    me = bpy.data.meshes.new('Smoke%d' % k); bm.to_mesh(me); bm.free(); me.materials.append(M_SMOKE)
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('Smoke%d' % k, me); C_FX.objects.link(o)
    f0 = 1608 + k * 4
    key_loc(o, f0, HIT + V3((rnd.uniform(-1, 1), -1.0, 2.0))); key_loc(o, f0 + 70, HIT + V3((rnd.uniform(-2, 2), -2.5, 9 + k * 1.5)))
    key_scale(o, f0, 0.5); key_scale(o, f0 + 70, 2.6 + k * 0.4)
    show_between(o, f0, 1706)
splash('SplashTorpedo', HIT + V3((0, -0.8, 0)), 1599, n=70, spread=2.5, up=6.0, dur=40, size=0.05, seed=99)
# ---- S36: the ship goes down; he is alone on the raft (top-down, crane up)
for f, z, rl in ((1646, 0.0, 0), (1675, -4.0, 6), (1706, -11.0, 12)):
    ship.rotation_euler = (math.radians(rl), 0, 0); ship.keyframe_insert('rotation_euler', frame=f)
# (the ship sits clear of the raft: shift it 30 m out during the sinking so the raft floats in open water)
ship.keyframe_insert('location', frame=1645)
for fc in iter_fcurves(ship.animation_data.action):
    pass
ship.location = SHIP_OFF + V3((10, 26, 0)); ship.keyframe_insert('location', frame=1646)
ship.location = SHIP_OFF + V3((10, 26, -4)); ship.keyframe_insert('location', frame=1675)
ship.location = SHIP_OFF + V3((10, 26, -11)); ship.keyframe_insert('location', frame=1706)
for k, o in enumerate(FIRE):
    o.keyframe_insert('location', frame=1645)
    o.location = HIT + V3((10, 26, 2.5)) + V3(PUFFS[k][4]) * 1.3; o.keyframe_insert('location', frame=1646)
    o.location = HIT + V3((10, 26, -6.0)); o.keyframe_insert('location', frame=1680)
for k in range(3):
    ripple('RipSink%d' % k, V3((10 + SHIP_OFF.x * 0, 26 - 6, 0.03)), 1660 + k * 10, 6.0 + 3 * k, 46)
rest_hands(1646, l_up=0.42, r_up=0.42, fwd=0.25)
bodies([(1646, 8, 14, 0), (1675, 6, 4, 30, 4), (1706, 6, 0, -30, -4), (1730, 8, 10, 20, 2), (1753, 10, 20, 0)])
face(1646, 'despair'); face(1668, 'lost'); face(1690, 'sad'); face(1710, 'lost'); face(1724, 'wonder'); face(1738, 'lost')
blink(1700, 1745)
# ---- S38: the four things he has, on the planks; ends on his face (despair -> swallow -> jaw set)
TIN_D2 = dup_tree(tin, 'Deck2'); TIN_D2.parent = RR; TIN_D2.rotation_euler = (0, 0, math.radians(-15))
TIN_D2.location = local_pt(1646, 0.76, -0.42, DECK); TIN_D2.keyframe_insert('location', frame=1646)   # v202: clear of his crossed legs
TIN_D2.location = V3((0.42, -0.85, DECK)); TIN_D2.keyframe_insert('location', frame=1826)
for fc in iter_fcurves(TIN_D2.animation_data.action):
    if fc.data_path == 'location':
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'
show_between(TIN_D2, FB1, 2244); set_index(TIN_D2, 8)
for o_, f_ in ((TORCH_DECK, 222), (KN_DECK, 640)):
    o_.keyframe_insert('location', frame=f_); o_.keyframe_insert('rotation_euler', frame=f_)
TORCH_DECK.location = local_pt(1646, 0.55, 0.30, DECK + 0.0135); TORCH_DECK.keyframe_insert('location', frame=1646)
KN_DECK.location = local_pt(1646, 0.56, 0.05, DECK + 0.02); KN_DECK.rotation_euler = (0, 0, math.radians(75))
KN_DECK.keyframe_insert('location', frame=1646); KN_DECK.keyframe_insert('rotation_euler', frame=1646)
for o_ in (TORCH_DECK, KN_DECK):
    for fc in iter_fcurves(o_.animation_data.action):
        if not fc.data_path.startswith('hide'):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
bodies([(1790, 10, 22, -6), (1805, 8, 14, 4, 2), (1826, 6, 10, 0)])
face(1780, 'despair'); face(1796, 'lost'); face(1806, 'sad', 4); face(1814, 'determined', 6)
blink((1800, 'slow'))
for o_ in [ship] + FIRE:
    for fc in iter_fcurves(o_.animation_data.action):
        if fc.data_path == 'location':
            for kp in fc.keyframe_points:
                if abs(kp.co.x - 1645) < 0.5: kp.interpolation = 'CONSTANT'
print('FLASH_DONE')
