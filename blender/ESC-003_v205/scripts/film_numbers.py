# exec'd from film.py after film_camera.py (v205, client: numbers are 3D objects IN the world, never HUD pills).
# Each sign is extruded 3D text (white face, navy sides) placed in front of the camera of its beat, standing on / over the liquid,
# turned to that camera at its key frame and then fixed in the world (it drifts in frame as the camera moves, like the reference).
M_SGN_F = bpy.data.materials.new('SignFace'); M_SGN_F.use_nodes = True
pF = M_SGN_F.node_tree.nodes['Principled BSDF']; pF.inputs['Base Color'].default_value = (1, 1, 1, 1); pF.inputs['Roughness'].default_value = 0.35
pF.inputs['Emission Color'].default_value = (1, 1, 1, 1); pF.inputs['Emission Strength'].default_value = 0.55
M_SGN_S = bpy.data.materials.new('SignSide'); M_SGN_S.use_nodes = True
pS = M_SGN_S.node_tree.nodes['Principled BSDF']; pS.inputs['Base Color'].default_value = (*srgb('#1E3A8A'), 1); pS.inputs['Roughness'].default_value = 0.4
def sign3d(name, parts, size, depth_k=0.22):
    o, key = gn_text(name, parts, size, M_SGN_F)
    ng_ = o.modifiers['GN'].node_group; N_ = ng_.nodes; L_ = ng_.links
    fc_ = [n for n in N_ if n.bl_idname == 'GeometryNodeFillCurve'][0]; smt = [n for n in N_ if n.bl_idname == 'GeometryNodeSetMaterial'][0]
    ex = N_.new('GeometryNodeExtrudeMesh'); ex.mode = 'FACES'; ex.inputs['Offset Scale'].default_value = size * depth_k
    L_.new(fc_.outputs[0], ex.inputs['Mesh'])
    sm2 = N_.new('GeometryNodeSetMaterial'); sm2.inputs['Material'].default_value = M_SGN_S
    L_.new(ex.outputs['Mesh'], sm2.inputs['Geometry']); L_.new(ex.outputs['Side'], sm2.inputs['Selection'])
    L_.new(sm2.outputs[0], smt.inputs['Geometry']); L_.new(ex.outputs['Top'], smt.inputs['Selection'])
    o.visible_shadow = True
    return o, key
def face_cam(o, f, pos):
    loc, _ = cam_at(f); n = loc - pos; n.z = 0; n.normalize()
    o.location = pos; o.rotation_euler = (math.radians(90), 0, math.atan2(n.x, -n.y))
def in_front(f, dist, right=0.0, up=0.0, on_liquid=None):
    loc, tgt = cam_at(f); fw = (tgt - loc).normalized(); rt = fw.cross(V((0, 0, 1))).normalized()
    p = loc + fw * dist + rt * right + V((0, 0, up))
    if on_liquid is not None: p.z = level(f) + on_liquid
    return p
def counter(o, key, f0, f1, fn, step=2, **fixed):
    for f in range(f0, f1 + 1, step): key(f, **fn(f))
    const_interp(o)
def pop_sign(o, f_in, f_out):
    show_ranges(o, [(f_in, f_out)]); s1 = o.scale.copy()
    for f_, k in ((f_in, 0.01), (f_in + 7, 1.15), (f_in + 10, 1.0), (f_out - 6, 1.0), (f_out, 0.01)):
        o.scale = s1 * k; o.keyframe_insert('scale', frame=f_)
SIGNS = []
# the flood numbers (counting with the level)
s, k = sign3d('Num20cm', [('num', 'v', 0, 1), ' cm'], 0.42); face_cam(s, 2020, in_front(2020, 2.4, 0.35, up=-0.55))
counter(s, k, 1995, 2090, lambda f: {'v': max(0, min(20, round((level(f) + 0.0) * 100)))}); pop_sign(s, 1998, 2092); SIGNS.append(s)
s, k = sign3d('Num15m', [('num', 'v', 1), ' m'], 0.55); face_cam(s, 2265, in_front(2265, 5.0, 1.1, on_liquid=0.45))
counter(s, k, 2228, 2335, lambda f: {'v': max(0.0, min(1.5, round(level(f), 1)))}); pop_sign(s, 2232, 2336); SIGNS.append(s)
s, k = sign3d('Num6m', [('num', 'v', 1), ' m'], 0.9); face_cam(s, 2712, in_front(2712, 7.5, -0.5, on_liquid=0.7))
counter(s, k, 2684, 2760, lambda f: {'v': max(0.0, min(6.0, round(level(f), 1)))}); pop_sign(s, 2688, 2762); SIGNS.append(s)
s, k = sign3d('Num75m', [('num', 'v', 0, 1), ' m'], 1.0); face_cam(s, 3400, in_front(3400, 6.5, 0.45, on_liquid=0.9))
counter(s, k, 3362, 3450, lambda f: {'v': max(0, min(75, round(level(f))))}); pop_sign(s, 3366, 3452); SIGNS.append(s)
# the dive: speed and depth markers hanging in the yellow on his way down (static), the 2:30 trip timer at the surface
s, _ = sign3d('Num1ms', ['1 m/s'], 0.32); face_cam(s, 3880, V((-0.2, -8.2, LV - 14.0))); pop_sign(s, 3840, 3990); SIGNS.append(s)
for dpt, fk in ((25, 3890), (50, 3945), (72, 3996)):
    s, _ = sign3d(f'NumDepth{dpt}', [f'{dpt if dpt != 72 else 75} m'], 0.36); face_cam(s, fk, in_front(fk, 4.2, -1.1, up=-0.4)); pop_sign(s, fk - 30, fk + 40); SIGNS.append(s)
s, k = sign3d('NumTimer', [('num', 'mm', 0, 1), ':', ('num', 'ss', 0, 2)], 0.5); face_cam(s, 4330, in_front(4330, 3.4, -0.7, on_liquid=1.55))
def tm(f):
    secs = int(round(150 * smooth((f - 4296) / 110.0))); return {'mm': secs // 60, 'ss': secs % 60}
counter(s, k, 4284, 4498, tm); pop_sign(s, 4288, 4499); SIGNS.append(s)
# "+20,000,000 L": a big sign standing in the air over the sea in front of the wall crowd
s, k = sign3d('NumLitres', ['+', ('num', 'mil', 0, 1), ',000,000 L'], 5.0); face_cam(s, 4610, WC_IN + WC_INW * 42.0 + WC_T * 30.0 + V((0, 0, 10.0)))
counter(s, k, 4560, 4840, lambda f: {'mil': max(1, min(20, round(20 * smooth((f - 4600) / 200.0))))}); pop_sign(s, 4565, 4842); SIGNS.append(s)
s, _ = sign3d('NumPools', ['8 OLYMPIC POOLS'], 6.0); face_cam(s, 4930, in_front(4930, 75.0, 0.0, up=11.0)); pop_sign(s, 4890, 5009); SIGNS.append(s)
# "five years": YEAR 1 -> 5 riding beside the boat as the level climbs the ESB
s, k = sign3d('NumYear', ['YEAR ', ('num', 'y', 0, 1)], 0.9)
counter(s, k, 5012, 5470, lambda f: {'y': max(1, min(5, 1 + int(4 * (level(f) - 75.0) / (SEA_DECK - 75.0) + 0.0001)))}, step=4)
for f in range(5012, 5476, 4):
    face_cam(s, f, in_front(f, 7.5, 1.8, up=1.6)); s.keyframe_insert('location', frame=f); s.keyframe_insert('rotation_euler', frame=f)
pop_sign(s, 5014, 5474); SIGNS.append(s)
# hard cuts: hold the camera on the pre-cut key (the retime must never interpolate an in-between frame)
CUTS = (4499, 5009)
for ob_ in (cam, camd):
    for fc in iter_fcurves(ob_.animation_data.action):
        for kp in fc.keyframe_points:
            if int(round(kp.co.x)) in CUTS: kp.interpolation = 'CONSTANT'
print('V205_NUMBERS', len(SIGNS))
