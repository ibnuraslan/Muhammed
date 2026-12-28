# exec'd from film.py after crowd.py (v205 client rework): the phone, the diving gear, the underwater look, the thought bubble,
# the eight real Olympic pools outside Manhattan.
def mat_rgb(name, hexc, rough=0.5, metal=0.0, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (*srgb(hexc), 1); p.inputs['Roughness'].default_value = rough; p.inputs['Metallic'].default_value = metal
    if emit: p.inputs['Emission Color'].default_value = (*srgb(hexc), 1); p.inputs['Emission Strength'].default_value = emit
    return m
def box_obj(name, size, loc, mat, col=C_DEV, bev=0.0, rot=(0, 0, 0)):
    o = OB.new(name, bpy.data.meshes.new(name)); col.objects.link(o)
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=2, affect='EDGES')
    bm.to_mesh(o.data); bm.free(); o.data.materials.append(mat); o.location = loc; o.rotation_euler = rot
    for p_ in o.data.polygons: p_.use_smooth = bool(bev)
    return o
def cyl_obj(name, r, h, loc, mat, rot=(0, 0, 0), seg=24, col=C_DEV):
    o = OB.new(name, bpy.data.meshes.new(name)); col.objects.link(o)
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=h); bm.to_mesh(o.data); bm.free()
    o.data.materials.append(mat); o.location = loc; o.rotation_euler = rot
    for p_ in o.data.polygons: p_.use_smooth = True
    return o
def bone_world(bn, f):
    sc.frame_set(f); pb = RIGO.pose.bones[P + bn]; return RIGO.matrix_world @ pb.matrix
def attach(o, bn, f, world_M):
    o.parent = RIGO; o.parent_type = 'BONE'; o.parent_bone = P + bn
    sc.frame_set(f); bpy.context.view_layer.update(); o.matrix_world = world_M
def pop_vis(o, f_in, f_out, dur=6):
    s1 = o.scale.copy()
    show_ranges(o, [(f_in, f_out)])
    for f_, k in ((f_in, 0.01), (f_in + dur, 1.12), (f_in + dur + 3, 1.0)):
        o.scale = s1 * k; o.keyframe_insert('scale', frame=f_)
# ------------------------------------------------------------------ his phone on the inner sill of the garden window
M_PH = mat_rgb('PhoneBody', '#1B1D22', 0.3, 0.4); M_SCR = mat_rgb('PhoneScreen', '#7FD8FF', 0.2, 0.0, 3.0)
def phone(name):
    root_ = OB.new(name, None); C_DEV.objects.link(root_)
    b_ = box_obj(name + 'Body', (0.075, 0.009, 0.15), (0, 0, 0), M_PH, bev=0.006); b_.parent = root_
    s_ = box_obj(name + 'Scr', (0.066, 0.002, 0.135), (0, 0.0055, 0), M_SCR); s_.parent = root_
    return root_, (b_, s_)
# his garden window as a real opening: the solid frame slab becomes 4 bars around a dark room behind (the phone glows on the inner sill)
GWF = OB.get('GardenWinF2')
if GWF:
    bb = [GWF.matrix_world @ V(c_) for c_ in GWF.bound_box]
    x0_, x1_ = min(p.x for p in bb), max(p.x for p in bb); z0_, z1_ = min(p.z for p in bb), max(p.z for p in bb); yf = max(p.y for p in bb)
    GWF.animation_data_clear(); GWF.hide_render = True; GWF.hide_viewport = True
    M_WF = mat_rgb('WinFrameV5', '#ECE6DA', 0.5); M_ROOM = mat_rgb('RoomDark', '#2B211C', 0.9)
    cx_, cz_, w_, h_ = (x0_ + x1_) / 2, (z0_ + z1_) / 2, x1_ - x0_, z1_ - z0_
    box_obj('GardenRoom2', (w_ - 0.06, 0.02, h_ - 0.06), (cx_, -11.995, cz_), M_ROOM, col=C_FX)
    for nm_, sz, lc in (('T', (w_, 0.08, 0.07), (cx_, yf - 0.04, z1_ - 0.035)), ('B', (w_, 0.16, 0.07), (cx_, yf - 0.08, z0_ + 0.035)),
                        ('L', (0.07, 0.08, h_), (x0_ + 0.035, yf - 0.04, cz_)), ('R', (0.07, 0.08, h_), (x1_ - 0.035, yf - 0.04, cz_))):
        box_obj('GardenFrame2' + nm_, sz, lc, M_WF, col=C_FX)
    PHONE_P = V((cx_ + 0.12, -11.95, z0_ + 0.07 + 0.075))
    print('GARDEN_WINDOW', x0_, x1_, z0_, z1_, yf, PHONE_P)
PH_SILL, ph_parts = phone('PhoneSill'); PH_SILL.location = PHONE_P; PH_SILL.rotation_euler = (math.radians(-12), 0, 0)
for o_ in (PH_SILL,) + ph_parts: show_ranges(o_, [(1, 4060)])
if 'GardenWinG2' in OB: show_ranges(OB['GardenWinG2'], [(1, 3800)])          # the window stands open for the grab
PH_HAND, ph2 = phone('PhoneHand')
wm = bone_world('RightHand', 4062); hpos = wm.translation + wm.to_3x3() @ V((0, 0.09, 0.02))
attach(PH_HAND, 'RightHand', 4062, Matrix.Translation(hpos) @ wm.to_3x3().to_4x4())
for o_ in (PH_HAND,) + ph2: show_ranges(o_, [(4060, 4498)])
# ------------------------------------------------------------------ the diving gear (pops on as he puts it on, 3748-3776)
M_MASK = mat_rgb('MaskRubber', '#16181C', 0.45); M_GLASS = mat_rgb('MaskGlass', '#BFE7F5', 0.05); M_TANK = mat_rgb('TankOrange', '#F06A1F', 0.3, 0.3)
M_FIN = mat_rgb('FinBlack', '#1E2228', 0.5)
hm = bone_world('Head', 3762); fwd = V((0, -1, 0)); up = V((0, 0, 1))
mask = box_obj('DiveMask', (0.19, 0.06, 0.09), (0, 0, 0), M_MASK, bev=0.02)
mglass = box_obj('DiveMaskGlass', (0.16, 0.012, 0.065), (0, -0.032, 0), M_GLASS, bev=0.01); mglass.parent = mask
strap = box_obj('DiveMaskStrap', (0.2, 0.2, 0.025), (0, 0.09, 0), M_MASK, bev=0.01); strap.parent = mask
attach(mask, 'Head', 3762, Matrix.Translation(hm.translation + fwd * 0.115 + up * 0.075))
s2 = bone_world('Spine2', 3770)
tank = cyl_obj('DiveTank', 0.085, 0.62, (0, 0, 0), M_TANK)
valve = cyl_obj('DiveTankValve', 0.03, 0.08, (0, 0, 0.34), M_GLASS); valve.parent = tank
attach(tank, 'Spine2', 3770, Matrix.Translation(s2.translation - fwd * 0.20 + up * -0.02))
fins = []
for sd_ in ('Left', 'Right'):
    fm = bone_world(sd_ + 'Foot', 3778)
    fn = box_obj('DiveFin' + sd_, (0.20, 0.52, 0.02), (0, 0, 0), M_FIN, bev=0.008)
    attach(fn, sd_ + 'Foot', 3778, Matrix.Translation(fm.translation + fwd * 0.26 + up * -0.06)); fins.append(fn)
pop_vis(mask, 3752, 4475); pop_vis(tank, 3764, 4475); [pop_vis(fn, 3774, 4475) for fn in fins]
for o_ in (mglass, strap, valve): show_ranges(o_, [(3752, 4475)])
# ------------------------------------------------------------------ underwater: the yellow liquid scatters while the camera is under it
ms_ = bpy.data.materials['YellowSea']; Ns_ = ms_.node_tree.nodes; Ls_ = ms_.node_tree.links
va_ = [n for n in Ns_ if n.type == 'VOLUME_ABSORPTION'][0]
vs_ = Ns_.new('ShaderNodeVolumeScatter'); vs_.inputs['Color'].default_value = (*srgb('#F3C243'), 1); vs_.inputs['Anisotropy'].default_value = 0.35
adv = Ns_.new('ShaderNodeAddShader'); Ls_.new(va_.outputs[0], adv.inputs[0]); Ls_.new(vs_.outputs[0], adv.inputs[1])
Ls_.new(adv.outputs[0], Ns_['Material Output'].inputs['Volume'])
for f_, da, ds in ((1, 0.12, 0.0), (3806, 0.12, 0.0), (3814, 0.010, 0.022), (4262, 0.010, 0.022), (4272, 0.12, 0.0)):
    va_.inputs['Density'].default_value = da; vs_.inputs['Density'].default_value = ds
    va_.inputs['Density'].keyframe_insert('default_value', frame=f_); vs_.inputs['Density'].keyframe_insert('default_value', frame=f_)
for fc in iter_fcurves(ms_.node_tree.animation_data.action):
    if 'Density' in fc.data_path or 'inputs[1]' in fc.data_path:
        for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
# splashes: the entry (3814) and the surfacing (4266): a white-yellow crown of drops
M_SPL = mat_rgb('Splash', '#FFF1B8', 0.1, 0.0, 0.4)
def splash(name, p, f0):
    for k in range(14):
        a = 2 * math.pi * k / 14; r = 0.35 + 0.12 * (k % 3)
        d_ = cyl_obj(f'{name}{k}', 0.035, 0.28, p + V((math.cos(a) * r, math.sin(a) * r, 0.1)), M_SPL, rot=(math.cos(a) * 0.6, -math.sin(a) * 0.6, 0), seg=8)
        show_ranges(d_, [(f0, f0 + 16)])
        for f_, z_ in ((f0, 0.0), (f0 + 8, 0.55 + 0.1 * (k % 2)), (f0 + 16, -0.3)):
            d_.location.z = p.z + z_; d_.keyframe_insert('location', index=2, frame=f_)
splash('SplashIn', V((BF.x - 0.1, BF.y - 2.6, LV)), 3812)
splash('SplashOut', V((S1.x, S1.y, LV)), 4262)
# ------------------------------------------------------------------ the thought bubble (3500-3742): from his head, his street-level home + the phone
TH_IMG = os.path.join(TEX, 'thought_house.png')
M_CLOUD = mat_rgb('ThoughtCloud', '#FFFFFF', 0.6, 0.0, 0.35)
mbw = V((0.45, -5.65, 1.45)) + V((0, 0, LV))      # his face (boat, seated)
cloud_c = V((0.70, -5.05, LV + 2.55))
for k, (t_, r_) in enumerate(((0.25, 0.035), (0.5, 0.06), (0.75, 0.09))):
    p_ = mbw + V((0.05, 0.0, 0.22)) + (cloud_c - (mbw + V((0.05, 0, 0.22)))) * t_ * 0.72
    sp_ = OB.new(f'ThoughtDot{k}', bpy.data.meshes.new('td')); C_DEV.objects.link(sp_)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=8, radius=r_); bm.to_mesh(sp_.data); bm.free()
    sp_.data.materials.append(M_CLOUD); sp_.location = p_; pop_vis(sp_, 3500 + k * 5, 3742, 5)
cl = OB.new('ThoughtCloud', bpy.data.meshes.new('ThoughtCloud')); C_DEV.objects.link(cl)
bm = bmesh.new()
for a_, rr in ((0, 0.42), (0.9, 0.36), (1.8, 0.40), (2.7, 0.34), (3.6, 0.41), (4.5, 0.35), (5.4, 0.38)):
    g = bmesh.ops.create_uvsphere(bm, u_segments=20, v_segments=10, radius=rr)
    bmesh.ops.translate(bm, vec=(math.cos(a_) * 0.62, 0, math.sin(a_) * 0.40), verts=g['verts'])
g = bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=12, radius=0.62); bmesh.ops.scale(bm, vec=(1.15, 0.45, 0.8), verts=g['verts'])
bm.to_mesh(cl.data); bm.free(); cl.data.materials.append(M_CLOUD); cl.scale = (1, 0.35, 1)
for p_ in cl.data.polygons: p_.use_smooth = True
cl.location = cloud_c; pop_vis(cl, 3516, 3742, 7)
if os.path.exists(TH_IMG):
    th, th_h = plane_img('ThoughtView', TH_IMG, 0.98, cloud_c + V((0, 0.24, 0.02)), (math.radians(90), 0, math.radians(180)), emit=1.0)
    pop_vis(th, 3520, 3742, 7)
for o_ in [o for o in bpy.data.objects if o.name.startswith('Thought')]:
    o_.visible_shadow = False
# ------------------------------------------------------------------ eight real Olympic pools outside Manhattan (across the East River)
M_DECKP = mat_rgb('PoolDeck', '#8C8983', 0.6); M_TILEB = mat_rgb('PoolTileBlue', '#0F6FB5', 0.25); M_LANEL = mat_rgb('PoolLaneLine', '#1F3F7A', 0.35)
M_ROPE = bpy.data.materials.new('LaneRope'); M_ROPE.use_nodes = True
nr = M_ROPE.node_tree.nodes; lr = M_ROPE.node_tree.links; pr = nr['Principled BSDF']
wv_ = nr.new('ShaderNodeTexWave'); wv_.wave_type = 'BANDS'; wv_.bands_direction = 'X'; wv_.inputs['Scale'].default_value = 3.0; wv_.inputs['Distortion'].default_value = 0
tc_ = nr.new('ShaderNodeTexCoord'); lr.new(tc_.outputs['Object'], wv_.inputs['Vector'])
cr_ = nr.new('ShaderNodeValToRGB'); cr_.color_ramp.interpolation = 'CONSTANT'; cr_.color_ramp.elements[0].color = (*srgb('#E63B2E'), 1); cr_.color_ramp.elements[1].position = 0.5
cr_.color_ramp.elements[1].color = (*srgb('#F5F5F5'), 1); lr.new(wv_.outputs['Fac'], cr_.inputs[0]); lr.new(cr_.outputs[0], pr.inputs['Base Color'])
M_PFILL = mat_rgb('PoolFillYellow', '#E09A12', 0.06); M_PFILL.node_tree.nodes['Principled BSDF'].inputs['Transmission Weight'].default_value = 0.15
M_BLOCK = mat_rgb('StartBlock', '#F2F2F2', 0.4)
PX = 2720.0; PY0 = E.y - 133.0; LAND_Z = 0.8
lawn = box_obj('OPoolLawn', (420.0, 460.0, 0.1), V((PX, PY0 + 133.0, LAND_Z + 0.02)), mat_rgb('PoolLawn', '#3A7228', 0.9))
show_ranges(lawn, [(4800, 5012)])
POOL_C = []
for i in range(8):
    c = V((PX, PY0 + i * 38.0, LAND_Z + 2.45)); POOL_C.append(c)       # on a plinth: the basin floor sits on the lawn
    parts = []
    parts.append(box_obj(f'OPoolDeckN{i}', (62.0, 4.5, 2.9), c + V((0, 14.75, -0.95)), M_DECKP))
    parts.append(box_obj(f'OPoolDeckS{i}', (62.0, 4.5, 2.9), c + V((0, -14.75, -0.95)), M_DECKP))
    parts.append(box_obj(f'OPoolDeckE{i}', (6.0, 25.0, 2.9), c + V((28.0, 0, -0.95)), M_DECKP))
    parts.append(box_obj(f'OPoolDeckW{i}', (6.0, 25.0, 2.9), c + V((-28.0, 0, -0.95)), M_DECKP))
    for nm_, sz, of in (('N', (50.0, 0.25, 2.5), (0, 12.4, -1.0)), ('S', (50.0, 0.25, 2.5), (0, -12.4, -1.0)), ('E', (0.25, 25.0, 2.5), (24.9, 0, -1.0)), ('W', (0.25, 25.0, 2.5), (-24.9, 0, -1.0))):
        parts.append(box_obj(f'OPoolWall{nm_}{i}', sz, c + V(of), M_TILEB))
    parts.append(box_obj(f'OPoolFloor{i}', (50.0, 25.0, 0.2), c + V((0, 0, -2.2)), M_TILEB))
    for j in range(8):
        parts.append(box_obj(f'OPoolLine{i}_{j}', (46.0, 0.25, 0.02), c + V((0, -10.94 + j * 3.125, -2.09)), M_LANEL))
    for j in range(9):
        ro = cyl_obj(f'OPoolRope{i}_{j}', 0.06, 50.0, c + V((0, -12.5 + j * 3.125, -1.9)), M_ROPE, rot=(0, math.radians(90), 0), seg=8); parts.append(ro)
    for j in range(8):
        parts.append(box_obj(f'OPoolBlock{i}_{j}', (0.6, 0.6, 0.75), c + V((-25.6, -10.94 + j * 3.125, 0.75)), M_BLOCK))
    fill = box_obj(f'OPoolFill{i}', (49.6, 24.6, 0.05), c + V((0, 0, -2.0)), M_PFILL); parts.append(fill)
    f0 = 4872 + i * 9
    for f_, z_ in ((1, -2.05), (f0, -2.05), (f0 + 70, 0.32)):
        fill.location.z = c.z + z_; fill.keyframe_insert('location', index=2, frame=f_)
        for j in range(9):
            ro = OB[f'OPoolRope{i}_{j}']; ro.location.z = c.z + z_ + 0.03; ro.keyframe_insert('location', index=2, frame=f_)
    for o_ in parts: show_ranges(o_, [(4800, 5012)])
print('V205_REWORK done', len(POOL_C), 'pools')
