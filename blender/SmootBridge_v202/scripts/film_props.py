# exec'd from film.py: props in hands, chalk lines, paint can (logo), painted letters, phone + screens, traffic, map route,
# ghost, the stack of Smoots and the leg.

def hold(obj, rig, bone, local_M, frame=1):
    """static bone parent with an exact hand-local offset (no gap: the prop sits in the fist)"""
    sc.frame_set(frame); bpy.context.view_layer.update()
    pb = rig.pose.bones['mixamorig:' + bone]
    Wb = rig.matrix_world @ pb.matrix
    obj.parent = rig; obj.parent_type = 'BONE'; obj.parent_bone = 'mixamorig:' + bone
    bpy.context.view_layer.update()
    obj.matrix_world = Wb @ local_M
    return obj

ALONG_X = Matrix(((0, 0, 1), (1, 0, 0), (0, 1, 0)))     # prop local z -> bone X (through the fist, pinky side), x -> bone Y, y -> bone Z
def tool_local(tip_local, length):
    M = ALONG_X.to_4x4(); M.translation = V(tip_local) - V((1, 0, 0)) * length; return M
# chalk in YOUNG A's right fist (tip out of the pinky side, pointing down while drawing)
chalk = inst('prop_chalk', 'Chalk_A', C_FX)
hold(chalk, YA.rig, 'RightHand', tool_local(TIP_CHALK, 0.085))
vis(chalk, [(1, 125), (540, 910)])
# brush (long axis = prototype X; bristles at -X end, measured on the test sheet), in the right fist
brush = inst('prop_brush', 'Brush_A', C_FX)
pv = [v.co for v in bpy.data.objects['prop_brush'].data.vertices]
wpos = max(abs(v.y) for v in pv if v.x > 0.08); wneg = max(abs(v.y) for v in pv if v.x < -0.08)
sb = 1 if wpos > wneg else -1          # bristle end = the wider end
Mb = Matrix.Diagonal((sb, sb, 1, 1)); Mb.translation = TIP_BRUSH - V((0.13, 0, 0))
print('BRUSH bristles at', sb, round(wpos, 3), round(wneg, 3))
hold(brush, YA.rig, 'RightHand', Mb, 1136)
vis(brush, [(1064, 1300), (1523, 1704)])
# tape measure case in the right fist (S03), blade grows forward then buckles; tossed over the shoulder at f300
tape = inst('prop_tape', 'Tape_A', C_FX)
Mt = Matrix.Rotation(math.radians(90), 4, 'Y'); Mt.translation = V((0.0, 0.068, -0.03))
hold(tape, YA.rig, 'RightHand', Mt, 200)
vis(tape, [(126, 299)])
M_BLADE = bpy.data.materials.new('TapeBlade'); M_BLADE.use_nodes = True
pbld = M_BLADE.node_tree.nodes['Principled BSDF']; pbld.inputs['Base Color'].default_value = (*srgb('#FFD21A'), 1); pbld.inputs['Roughness'].default_value = 0.3
bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=24, y_segments=1, size=0.5)
for v in bm.verts: v.co.x = (v.co.x + 0.5) * 0.45; v.co.y *= 0.05; v.co.z = 0.004 * (1 - (2 * v.co.y / 0.05) ** 2)
me = bpy.data.meshes.new('TapeBlade'); bm.to_mesh(me); bm.free(); me.materials.append(M_BLADE)
blade = bpy.data.objects.new('TapeBlade', me); C_FX.objects.link(blade)
BUCKLE = 65
sc.frame_set(220); bpy.context.view_layer.update()
blade.parent = tape; blade.matrix_parent_inverse = Matrix()
# blade base at the case front, pointing down the bridge (+Y world) in the case's frame at f220
Wt = tape.matrix_world.copy()
blade.matrix_world = Matrix.Translation(Wt.translation + V((0, 0.045, 0.0))) @ (V((0, 1, 0)).to_track_quat('X', 'Z').to_matrix().to_4x4())
# the blade slides out, then buckles: a hinge at the case (delta rotation, the tip drops toward the pavement); no deform modifiers
for f, sx, ang in ((205, 0.02, 0), (245, 1.0, 0), (252, 1.0, 0), (259, 1.0, BUCKLE), (264, 1.0, BUCKLE), (270, 0.02, BUCKLE)):   # snaps back in before the toss
    blade.scale = (sx, 1, 1); blade.keyframe_insert('scale', frame=f)
    blade.delta_rotation_euler = (0, math.radians(ang), 0); blade.keyframe_insert('delta_rotation_euler', frame=f)
vis(blade, [(205, 270)])
tape.pass_index = 5; blade.pass_index = 5
# the tossed copy: ballistic arc from the hand to the pavement behind A
tfree = inst('prop_tape', 'Tape_Free', C_FX)
sc.frame_set(299); bpy.context.view_layer.update()
p0 = tape.matrix_world.translation.copy(); p1 = AT + V((0.5, -2.3, 0.018))
for f in range(300, 313):
    u = (f - 300) / 12.0
    tfree.location = p0.lerp(p1, u) + V((0, 0, 0.9 * math.sin(math.pi * u) * (1 - u * 0.4)))
    tfree.rotation_euler = (u * 7.0, u * 3.0, 0); tfree.keyframe_insert('location', frame=f); tfree.keyframe_insert('rotation_euler', frame=f)
tfree.rotation_euler = (0, 0, 0.6); tfree.keyframe_insert('rotation_euler', frame=313)
vis(tfree, [(300, 440)])

# ---------------- chalk lines (one per lying position), drawn ones grow from x = 1.78 toward the curb
M_CHALKL = bpy.data.materials.get('chalk_white')
me = bpy.data.meshes.new('chalk_tick')
me.from_pydata([(-0.36, -0.022, 0.0025), (0.0, -0.022, 0.0025), (0.0, 0.022, 0.0025), (-0.36, 0.022, 0.0025)], [], [(0, 1, 2, 3)])
me.materials.append(M_CHALKL)
CHALK = {}
def chalk_tick(k, f_show, grow=None):
    o = bpy.data.objects.new('chalk_%03d' % k, me); C_FX.objects.link(o); o.location = (2.06, chalk_line_y(k), 0)
    if grow:
        for f, s in ((grow[0], 0.001), (grow[1], 1.0)):
            o.scale = (s, 1, 1); o.keyframe_insert('scale', frame=f)
    vis(o, [(f_show, FEND)]); CHALK[k] = o; return o
chalk_tick(0, 582, (582, 625)); chalk_tick(1, 860, (860, 890))
for j, ff in enumerate((925, 948, 966, 980, 992)): chalk_tick(2 + j, ff)
for k in range(7, int(kE)): chalk_tick(k, 1003)
CHALK[0].pass_index = 6

# ---------------- paint cans with the DA KRAS FILMS label (curb at the far end; again at the stack base)
can1 = inst('prop_bucket', 'PaintCan_End', C_FX, tuple(CANP), 0.0)
can2 = inst('prop_bucket', 'PaintCan_Base', C_FX, (SIDE.x + 0.55, SIDE.y + 0.55, ZB), math.radians(70))
vis([can1] + list(can1.children), [(1064, 1704)])
vis([can2] + list(can2.children), [(2256, FEND)])
# ---------------- far-end lettering: "364.4" pre-painted, "SMOOTS" painted letter by letter, "± 1 EAR" after
for nm in ('mark_end', 'mark_ear'):
    o = bpy.data.objects.get(nm)
    if o: bpy.data.objects.remove(o)
FONT = bpy.data.fonts.load(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'))
M_PAINT = bpy.data.materials['smoot_paint']
def floor_text(name, body, size, loc, mat=M_PAINT, c=C_FX):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = body; cu.size = size; cu.font = FONT; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
    o = bpy.data.objects.new(name, cu); c.objects.link(o); o.data.materials.append(mat)
    o.location = loc; o.rotation_euler = (0, 0, 0); return o
t364 = floor_text('Paint_364', '364.4', 0.26, (0.55, WYP, 0.004))
LET = []
for j, ch in enumerate('SMOOTS'):
    o = floor_text('Paint_L%d' % j, ch, 0.26, (1.08 + j * 0.155, WYP, 0.004))
    f_in = 1136 + (1230 - 1136) * j // 6 + 6
    o.scale = (0.001, 0.001, 0.001); o.keyframe_insert('scale', frame=f_in - 1)
    o.scale = (1, 1, 1); o.keyframe_insert('scale', frame=f_in + 8)
    o.pass_index = 7; LET.append(o)
tear_ = floor_text('Paint_EAR', '± 1 EAR', 0.15, (1.15, WYP - 0.3, 0.004))
vis(tear_, [(1231, FEND)])
# ---------------- phone resting on the railing cap (S14-S16), generic map app screens (no logos)
phone = inst('prop_phone', 'Phone', C_FX)
phone.rotation_euler = (0, math.radians(-90), 0); phone.location = (3.30 + 0.075, RY + 0.035, 1.21)
bpy.context.view_layer.update()
pts = [phone.matrix_world @ V(c) for c in phone.bound_box]
zt = max(p.z for p in pts); cx = sum(p.x for p in pts) / 8; cy = sum(p.y for p in pts) / 8
UI = os.path.join(HERE, '..', 'assets', 'ui')
SCR = []
for i, (nm, rng) in enumerate((('screen_0.png', (1705, 1873)), ('screen_1.png', (1874, 1905)), ('screen_2.png', (1906, 1955)), ('screen_3.png', (1956, FEND)))):
    img = bpy.data.images.load(os.path.join(UI, nm))
    ms = bpy.data.materials.new('Screen%d' % i); ms.use_nodes = True; N = ms.node_tree.nodes; L = ms.node_tree.links
    ti = N.new('ShaderNodeTexImage'); ti.image = img; ti.interpolation = 'Cubic'
    em = N.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 1.6; L.new(ti.outputs[0], em.inputs[0])
    L.new(em.outputs[0], N['Material Output'].inputs[0])
    bm = bmesh.new(); uvl = bm.loops.layers.uv.new()
    w_, l_ = 0.064, 0.064 * img.size[1] / img.size[0]
    vv = [bm.verts.new(p) for p in ((-l_ / 2, -w_ / 2, 0), (l_ / 2, -w_ / 2, 0), (l_ / 2, w_ / 2, 0), (-l_ / 2, w_ / 2, 0))]
    fc = bm.faces.new(vv)
    # image top -> +X (away from MAIN who reads it from x < 3.3), image left -> +Y side? reading facing +X: left = +Y
    for lp_ in fc.loops:
        co = lp_.vert.co; lp_[uvl].uv = ((w_ / 2 - co.y) / w_, (co.x + l_ / 2) / l_)
    me2 = bpy.data.meshes.new('ScreenM%d' % i); bm.to_mesh(me2); bm.free(); me2.materials.append(ms)
    so = bpy.data.objects.new('Screen%d' % i, me2); C_FX.objects.link(so); so.location = (cx, cy, zt + 0.0008)
    vis(so, [rng]); SCR.append(so)
vis([phone], [(1705, FEND)])
# ---------------- traffic: 4 lanes, 13 m/s, linear (the visible source of the traffic bed)
CARS = [n for n in INFO['cars'] if n != 'PROTO_car_9']
v_ = 13.0 / 60
for lane, (x, d) in enumerate(((-2.0, 1), (-5.3, 1), (-8.9, -1), (-12.2, -1))):
    y = -700.0 + rnd.uniform(0, 20)
    j = 0
    while y < 760:
        o = inst(rnd.choice(CARS), 'car_%d_%03d' % (lane, j), C_TR, (x, y, -0.15), 0 if d > 0 else math.pi)
        for f in (1, FEND):
            o.location.y = y + d * v_ * (f - 1); o.keyframe_insert('location', frame=f)
        for fc in iter_fcurves(o.animation_data.action):
            for kk in fc.keyframe_points: kk.interpolation = 'LINEAR'
        y += rnd.uniform(16, 34); j += 1

# ---------------- static copies of MAIN for the ghost, the map smoots and the stack
def bake_static(frame, name, mats=None):
    sc.frame_set(frame); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    parts = []
    for o in MAINA.meshes:
        if o.hide_render or o.name.endswith(('Tongue', 'MouthBag', 'TeethUpper', 'TeethLower')): continue
        me_ = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=False, depsgraph=dg)
        me_.transform(o.matrix_world); tmp = bpy.data.objects.new('tmp', me_); sc.collection.objects.link(tmp); parts.append(tmp)
    bpy.ops.object.select_all(action='DESELECT')
    for p_ in parts: p_.select_set(True)
    bpy.context.view_layer.objects.active = parts[0]; bpy.ops.object.join()
    o = bpy.context.view_layer.objects.active; o.name = name; o.data.name = name
    for u in list(o.users_collection): u.objects.unlink(o)
    C_FX.objects.link(o)
    if mats:
        o.data.materials.clear(); o.data.materials.append(mats)
    return o
# ghost (S13): the lying pose in flat opaque cyan, beside the marks
M_GHOST = emit_mat('GhostCyan', '#5CF2FF', 2.2)
ghost = bake_static(600, 'SmootGhost', M_GHOST)
gm_ = ghost.matrix_world.copy(); hp_ = WM[600]['Hips'].translation
ghost.data.transform(Matrix.Translation(-V((hp_.x, hp_.y, 0)))); ghost.location = (1.62, M350 + 1.95, 0.0)   # lying beyond A, head toward +Y
vis(ghost, []); ghost.pass_index = 8   # director v2: the cyan ghost is cut (MAIN walks to the railing live in the TODAY shot)
# stack copies: the stand-stiff pose, two face variants, scaled to exactly 1 smoot
st1 = bake_static(2330, 'SmootStandA'); st2 = bake_static(2300, 'SmootStandB')
for o in (st1, st2):
    vs = [v.co for v in o.data.vertices]; zmin = min(v.z for v in vs); zmax = max(v.z for v in vs)
    s_ = SMOOT / (zmax - zmin)
    o.data.transform(Matrix.Scale(s_, 4) @ Matrix.Translation(-V((BASE.x, BASE.y, zmin))))
    o.hide_render = True; o.hide_viewport = True
STACK = []
N_ST = 260
for i in range(N_ST):
    o = bpy.data.objects.new('Stack_%03d' % i, (st1 if i % 2 == 0 else st2).data); C_FX.objects.link(o)
    o.location = BASE + V((0, 0, i * SMOOT)); o.rotation_euler = (0, 0, math.radians(rnd.uniform(-6, 6)))
    STACK.append(o)
# copy 0 replaces MAIN at f2345 (he steps aside); copies 1-3 drop at 2357/2372/2387; the rest arrive with the rise (counter)
def land(o, f, fall=0.9, dur=6):
    z = o.location.z
    o.location.z = z + fall; o.keyframe_insert('location', frame=f - dur)
    o.location.z = z; o.keyframe_insert('location', frame=f)
    vis(o, [(f - dur, FEND)])
STACK[0].location = BASE; vis(STACK[0], [(2345, FEND)])
for i, f in ((1, 2357), (2, 2372), (3, 2387)): land(STACK[i], f)
F_RISE0, F_RISE1 = 2403, 2520
for i in range(4, N_ST):
    f = F_RISE0 + round((F_RISE1 - F_RISE0) * (i - 4) / (N_ST - 5))
    land(STACK[i], f, 1.2, 4)
STACK[1].pass_index = 9
# the leg (right leg of the stand pose, cut at the hip, capped), drops on top at "leg"
legme = st1.data.copy(); legme.name = 'SmootLeg'
bm = bmesh.new(); bm.from_mesh(legme)
cut = 0.47 * SMOOT
dele = [v for v in bm.verts if v.co.z > cut or (v.co.y > BASE.y and v.co.z > 0.02)]
bmesh.ops.delete(bm, geom=dele, context='VERTS')
edges = [e for e in bm.edges if e.is_boundary and all(v.co.z > cut - 0.06 for v in e.verts)]
if edges:
    try: bmesh.ops.holes_fill(bm, edges=edges, sides=0)
    except Exception: pass
bm.to_mesh(legme); bm.free()
leg = bpy.data.objects.new('SmootLeg', legme); C_FX.objects.link(leg)
leg.location = BASE + V((0, 0, N_ST * SMOOT)); leg.pass_index = 10
for f, dz, rx in ((2558, 3.0, 0), (2565, 0.0, 0), (2572, 0.0, 6), (2580, 0.0, -4), (2590, 0.0, 0)):
    leg.location.z = BASE.z + N_ST * SMOOT + dz; leg.rotation_euler = (math.radians(rx), 0, 0)
    leg.keyframe_insert('location', frame=f); leg.keyframe_insert('rotation_euler', frame=f)
vis(leg, [])   # director v2: replaced by the lime leg bracket (film_devices)
# chalk "0" at the stack base (the loop's palm slap)
z0 = floor_text('Chalk_0', '0', 0.36, (SIDE.x + 0.75, SIDE.y - 0.05, ZB + 0.003), M_CHALKL)
z0.rotation_euler = (0, 0, math.radians(90))   # read from the +X side (the final ECU camera)
vis(MAINA.meshes, [(1, 1522), (1649, FEND)])
# director v2: the far ground under the stack ride was a flat green; procedural park (mottled lawn, tree clumps, paths)
mg = bpy.data.materials.get('bank_grass')
if mg:
    nt = mg.node_tree; n = nt.nodes; l = nt.links; b = n['Principled BSDF']
    tc = n.new('ShaderNodeTexCoord'); mpn = n.new('ShaderNodeMapping'); l.new(tc.outputs['Object'], mpn.inputs[0])
    n1 = n.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = 0.08; n1.inputs['Detail'].default_value = 8.0; l.new(tc.outputs['Generated'] if False else mpn.outputs[0], n1.inputs['Vector'])
    vo_ = n.new('ShaderNodeTexVoronoi'); vo_.inputs['Scale'].default_value = 0.35; l.new(mpn.outputs[0], vo_.inputs['Vector'])
    n2 = n.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 1.6; n2.inputs['Detail'].default_value = 4.0; l.new(mpn.outputs[0], n2.inputs['Vector'])
    br = n.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 0.012; br.inputs['Mortar Size'].default_value = 0.012
    br.inputs['Color1'].default_value = (1, 1, 1, 1); br.inputs['Color2'].default_value = (1, 1, 1, 1); br.inputs['Mortar'].default_value = (0, 0, 0, 1)
    l.new(mpn.outputs[0], br.inputs['Vector'])
    r1 = n.new('ShaderNodeValToRGB'); l.new(n1.outputs['Fac'], r1.inputs['Fac'])
    r1.color_ramp.elements[0].position = 0.35; r1.color_ramp.elements[0].color = (0.035, 0.11, 0.02, 1)
    r1.color_ramp.elements[1].position = 0.7; r1.color_ramp.elements[1].color = (0.16, 0.30, 0.06, 1)
    r2 = n.new('ShaderNodeValToRGB'); l.new(vo_.outputs['Distance'], r2.inputs['Fac'])   # tree clumps: dark round crowns
    r2.color_ramp.elements[0].position = 0.18; r2.color_ramp.elements[0].color = (0.0, 0.0, 0.0, 1)
    r2.color_ramp.elements[1].position = 0.26; r2.color_ramp.elements[1].color = (1, 1, 1, 1)
    m1 = n.new('ShaderNodeMix'); m1.data_type = 'RGBA'; m1.blend_type = 'MIX'; l.new(r2.outputs['Color'], m1.inputs[0])
    m1.inputs[6].default_value = (0.018, 0.06, 0.015, 1); l.new(r1.outputs['Color'], m1.inputs[7])
    m2 = n.new('ShaderNodeMix'); m2.data_type = 'RGBA'; m2.blend_type = 'OVERLAY'; m2.inputs[0].default_value = 0.35
    l.new(m1.outputs[2], m2.inputs[6]); l.new(n2.outputs['Color'], m2.inputs[7])
    m3 = n.new('ShaderNodeMix'); m3.data_type = 'RGBA'; m3.blend_type = 'MIX'; l.new(br.outputs['Fac'], m3.inputs[0])   # pale paths between the blocks
    m3.inputs[7].default_value = (0.42, 0.40, 0.34, 1); l.new(m2.outputs[2], m3.inputs[6])   # brick Fac = 1 on the mortar lines
    l.new(m3.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = 0.9
print('PROPS_DONE', len(STACK), len(CHALK), flush=True)
exec(open(os.path.join(HERE, 'film_devices.py')).read())
