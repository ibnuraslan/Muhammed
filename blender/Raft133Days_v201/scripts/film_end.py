# exec'd from film.py: S39-S47. The catch chain on the line (present), the 133-day time-lapse with the counter, the rescue:
# a fishing boat's bow, a life ring on a rope from the bow rail, MAIN grabs it with both fists and is drawn in, laughing.
# ---- S39-S41: the line holds one of each catch, in order (small fish, strip, feather, shark strip)
CH = []
c1 = dup_tree(sfish, 'Chain'); c1.parent = RR; c1.location = on_line(0.20) + V3((0, 0, -0.13)); c1.rotation_euler = (math.radians(90), 0, math.radians(90))
c2 = hang_strip_mesh('ChainStrip'); c2.parent = RR; c2.location = on_line(0.40); c2.rotation_euler = (0, 0, math.radians(90))
c3 = feather('ChainFeather'); c3.parent = RR; c3.location = on_line(0.60); c3.rotation_euler = (0, 0, math.radians(90))
c4 = hang_strip_mesh('ChainShark', L=0.34, W=0.05, mat=M_SHSTRIP); c4.parent = RR; c4.location = on_line(0.80); c4.rotation_euler = (0, 0, math.radians(90))
for k, o in enumerate((c1, c2, c3, c4)):
    set_index(o, 20 + k); show_between(o, 1826, 2019); CH.append(o)
rest_hands(1826, l_up=0.88, r_up=0.88, fwd=0.06)
bodies([(1826, 0, -14, -40, 2), (1860, 0, -12, -20, -2), (1893, 0, -12, -4, 2), (1930, 0, -12, 14), (1960, 0, -10, 28, -2), (1990, 2, 0, 8), (2019, 2, 2, 0)])
face(1826, 'determined'); face(1846, 'focus'); face(1866, 'knowing'); face(1890, 'wonder'); face(1912, 'knowing'); face(1934, 'halfsmile')
face(1956, 'sly'); face(1976, 'knowing'); face(1992, 'proud', 5); face(2006, 'grin')
blink(1880, 1945, 2000)
# ---- S42: time-lapse (sun sweeps every ~0.35 s, always day) with pose jumps; S43 the counter locks on 133 (2090)
sunO = bpy.data.objects['Sun']
base_rot = tuple(sunO.rotation_euler)
sunO.keyframe_insert('rotation_euler', frame=1); sunO.keyframe_insert('rotation_euler', frame=2019)
for k, f in enumerate(range(2019, 2079, 6)):
    a = math.radians(-60 + (k % 2) * 120)
    sunO.rotation_euler = (math.radians(30 + 18 * (k % 2)), base_rot[1], base_rot[2] + a); sunO.keyframe_insert('rotation_euler', frame=f + 5)
sunO.rotation_euler = base_rot; sunO.keyframe_insert('rotation_euler', frame=2084)
for f in (2019, 2031, 2043, 2055, 2067):
    rest_hands(f) if stance_at(f)[4] != 'stand' else (hand('L', f, local_pt(f, 0.25, 0.20, 1.45), swing=100, preset='relaxed'), hand('R', f, local_pt(f, 0.25, -0.20, 1.45), swing=100, preset='relaxed'))
rest_hands(2078); rest_hands(2126)
bodies([(2019, 6, 10, 0), (2031, 14, 30, 0), (2043, 0, -20, 0), (2055, 4, 6, 20), (2067, 10, 20, -10), (2078, 0, -30, 0, 2), (2100, 0, -34, 6), (2126, 0, -6, 0)])
face(2019, 'tired'); face(2031, 'focus'); face(2043, 'squint_up'); face(2055, 'sad'); face(2067, 'determined'); face(2078, 'wonder', 5)
face(2092, 'awe', 5); face(2108, 'proud'); face(2120, 'tired')
blink(2085, 2115)
# the line fills and empties through the time-lapse
for k, hs in enumerate(HANG[:5]):
    f0 = 2019 + 6 * k
    hs2 = hs.copy(); hs2.data = hs.data; hs2.name = 'TL_' + hs.name; C_FX.objects.link(hs2); hs2.parent = RR
    hs2.animation_data_clear(); show_between(hs2, f0, f0 + 30 - 4 * k)
# counter: "DAY n" -> 133, GN string from a keyed integer
cnt = bpy.data.objects.new('DayCounter', bpy.data.meshes.new('DayCounter')); C_DEV.objects.link(cnt)
md = cnt.modifiers.new('GN', 'NODES'); ng = bpy.data.node_groups.new('CounterGN', 'GeometryNodeTree'); md.node_group = ng
ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
ng.interface.new_socket('Count', in_out='INPUT', socket_type='NodeSocketInt')
ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
Nn_ = ng.nodes; Ln_ = ng.links; gi = Nn_.new('NodeGroupInput'); go = Nn_.new('NodeGroupOutput')
vs = Nn_.new('FunctionNodeValueToString'); Ln_.new(gi.outputs['Count'], vs.inputs[0])
jn_s = Nn_.new('GeometryNodeStringJoin') if hasattr(bpy.types, 'GeometryNodeStringJoin') else None
pre = Nn_.new('FunctionNodeInputString'); pre.string = 'DAY '
jn_s = Nn_.new('GeometryNodeStringJoin'); Ln_.new(vs.outputs[0], jn_s.inputs['Strings']); Ln_.new(pre.outputs[0], jn_s.inputs['Strings'])
s2c = Nn_.new('GeometryNodeStringToCurves'); Ln_.new(jn_s.outputs[0], s2c.inputs['String'])
font = bpy.data.fonts.load(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'))
s2c.inputs['Font'].default_value = font; s2c.inputs['Size'].default_value = 0.5; s2c.inputs['Align X'].default_value = 'Center'; s2c.inputs['Align Y'].default_value = 'Middle'
rl = Nn_.new('GeometryNodeRealizeInstances'); Ln_.new(s2c.outputs['Curve Instances'], rl.inputs[0])
fc_ = Nn_.new('GeometryNodeFillCurve'); Ln_.new(rl.outputs[0], fc_.inputs[0])
ex = Nn_.new('GeometryNodeExtrudeMesh'); ex.mode = 'FACES'; Ln_.new(fc_.outputs[0], ex.inputs['Mesh']); ex.inputs['Offset Scale'].default_value = 0.06
jn = Nn_.new('GeometryNodeJoinGeometry'); Ln_.new(ex.outputs['Mesh'], jn.inputs[0]); Ln_.new(fc_.outputs[0], jn.inputs[0])
sm = Nn_.new('GeometryNodeSetMaterial'); Ln_.new(jn.outputs[0], sm.inputs['Geometry']); sm.inputs['Material'].default_value = emit_mat('CounterM', '#FFF4C8', 6.0)
Ln_.new(sm.outputs[0], go.inputs[0])
sid = gn_ids(cnt)['Count']
for f in range(2078, 2091):
    t = (f - 2078) / (2090 - 2078); v = max(1, min(133, round(1 + 132 * (t ** 1.6))))
    getattr(md.properties.inputs, sid).value = v; cnt.keyframe_insert(f'modifiers["GN"].properties.inputs.{sid}.value', frame=f)
for fcu in iter_fcurves(cnt.animation_data.action):
    for k in fcu.keyframe_points: k.interpolation = 'CONSTANT'
cnt.location = (0.0, 0.0, 2.75); cnt.rotation_euler = (math.radians(90), 0, math.radians(90))
cnt['pop'] = 1
key_hide(cnt, 1, True); key_hide(cnt, 2077, True); key_hide(cnt, 2078, False); key_hide(cnt, 2128, True)
key_scale(cnt, 2078, 0.001); key_scale(cnt, 2083, 1.15); key_scale(cnt, 2086, 1.0); key_scale(cnt, 2088, 1.0); key_scale(cnt, 2093, 1.25); key_scale(cnt, 2099, 1.0)
cnt.pass_index = 30
tt = cnt.constraints.new('TRACK_TO'); tt.target = None; tt.track_axis = 'TRACK_Z'; tt.up_axis = 'UP_Y'
CNT_TRACK = tt
# ---- S44-S47: the rescue boat
BOW_DIR = -1   # the boat model's bow points along -X after normalisation (checked in test frames); flip if needed
BOAT_X = 6.6
boat.rotation_euler = (0, 0, math.radians(0 if BOW_DIR < 0 else 180))
for f, x in ((1, 60.0), (2160, 26.0), (2189, 9.0), (2215, BOAT_X), (2275, BOAT_X - 0.1), (2330, BOAT_X - 0.25)):
    boat.location = (x, -0.25, -0.35); boat.keyframe_insert('location', frame=f)
show_between(boat, 2160)
for x in [boat] + list(boat.children_recursive):
    if x.type == 'MESH': x.pass_index = 0
# bow tip / rail position measured from the model (evaluated at 2215)
sc.frame_set(2215); bpy.context.view_layer.update()
dg = bpy.context.evaluated_depsgraph_get()
bowx = 1e9; bowz = 0
for c in [boat] + list(boat.children_recursive):
    if c.type == 'MESH':
        ce = c.evaluated_get(dg); me = ce.to_mesh(); mw = ce.matrix_world
        for vi in range(0, len(me.vertices), 7):
            w = mw @ me.vertices[vi].co
            if abs(w.y + 0.25) < 0.6 and w.x < bowx: bowx = w.x; bowz = w.z
        ce.to_mesh_clear()
railz = 0
for c in [boat] + list(boat.children_recursive):
    if c.type == 'MESH':
        ce = c.evaluated_get(dg); me = ce.to_mesh(); mw = ce.matrix_world
        for vi in range(0, len(me.vertices), 3):
            w = mw @ me.vertices[vi].co
            if w.x < bowx + 0.9 and abs(w.y + 0.25) < 0.9: railz = max(railz, w.z)
        ce.to_mesh_clear()
print('BOW tip', bowx, bowz, 'rail', railz)
RAIL = V3((bowx + 0.45, -0.25, railz - 0.05))
RING_HANG = V3((0.78, -0.05, 1.70))
# raft is drawn toward the boat as the rope tightens (2280 -> 2330)
for f in range(2271, 2331, 3):
    t = max(0.0, min(1.0, (f - 2275) / 55)); RR.location.x = 0.55 * (3 * t * t - 2 * t ** 3); RR.keyframe_insert('location', index=0, frame=f)
for fc in iter_fcurves(RR.animation_data.action):
    if fc.data_path == 'location' and fc.array_index == 0:
        for kp in list(fc.keyframe_points):
            if kp.co.x > 2271 and int(round(kp.co.x)) % 3 != 2271 % 3: fc.keyframe_points.remove(kp)
# the ring hangs on its rope (swaying), then is gripped (2262) by both fists
RING.rotation_euler = (math.radians(90), 0, math.radians(90))
for f, dx, dz in ((2189, 0.25, 0.25), (2205, 0.10, 0.08), (2222, -0.04, 0.0), (2240, 0.03, 0.0), (2255, 0.0, 0.0)):
    RING.location = RING_HANG + V3((dx, 0, dz)); RING.keyframe_insert('location', frame=f)
    RING.rotation_euler = (math.radians(90 + dx * 30), 0, math.radians(90)); RING.keyframe_insert('rotation_euler', frame=f)
show_between(RING, 2189)
set_index(RING, 31)
ROPE_TOP = bpy.data.objects.new('RingRopeTop', None); C_FX.objects.link(ROPE_TOP)
ROPE_BOT = bpy.data.objects.new('RingRopeBot', None); C_FX.objects.link(ROPE_BOT)
ROPE_BOT.parent = RING; ROPE_BOT.location = (0, 0.33, 0)
sc.frame_set(2215); bpy.context.view_layer.update(); ROPE_TOP.parent = boat; ROPE_TOP.matrix_world = Matrix.Translation(RAIL)
RROPE = poly_curve('RingRope', [(0, 0, 0)] * 2, 0.008, bpy.data.materials['Rope'])
for i, e in enumerate((ROPE_TOP, ROPE_BOT)):
    hk = RROPE.modifiers.new('H%d' % i, 'HOOK'); hk.object = e; hk.vertex_indices_set([i])
show_between(RROPE, 2189)
# MAIN: kneeling squint (S44), rises (S45), stands and grabs (S46), drawn in laughing (S47)
stance_keys = None
bodies([(2126, 2, -8, 10, 2), (2150, 2, -10, 2, -2), (2170, 0, -14, -8, 0), (2189, 0, -24, 0), (2215, -6, -28, 0, 2), (2244, -8, -30, 0)])
face(2126, 'squint_up'); face(2140, 'tired'); face(2154, 'squint'); face(2168, 'wonder', 4); face(2178, 'surprise', 4); face(2190, 'jawdrop', 5)
face(2206, 'joy', 5); face(2220, 'tears_joy'); face(2236, 'joy')
rest_hands(2189)
grip(rig, 2244, 'R', 'relaxed'); grip(rig, 2244, 'L', 'relaxed'); grip(rig, 2262, 'R', 'fist'); grip(rig, 2262, 'L', 'fist')
sc.frame_set(2262); bpy.context.view_layer.update()
RW = RING.matrix_world
gR = RW @ V3((0.0, -0.27, 0.0)) ; gL = RW @ V3((0.0, 0.27, 0.0))
gR = RING_HANG + V3((0, -0.20, 0.10)); gL = RING_HANG + V3((0, 0.20, 0.10))
for f, off in ((2244, V3((-0.25, 0, -0.45))), (2256, V3((-0.06, 0, -0.05))), (2262, V3((0, 0, 0))), (2290, V3((0, 0, 0))), (2330, V3((0, 0, 0)))):
    hand('R', f, gR + off - V3((RR.location.x, 0, 0)) * 0, swing=110, twist=-80, preset='fist')
    hand('L', f, gL + off, swing=110, twist=-80, preset='fist')
# from the grip on, the ring rides with his fists (it is in his hands; the raft moves with him)
RING2 = RING.copy(); RING2.data = RING.data; RING2.name = 'RingHeld'; C_FX.objects.link(RING2); RING2.animation_data_clear()
sc.frame_set(2262); bpy.context.view_layer.update()
cR3 = grip_world('R', 2262, 'fist')[0]; cL3 = grip_world('L', 2262, 'fist')[0]
mid = (cR3 + cL3) / 2
W = Matrix.Translation(mid - V3((0, 0, 0.03))) @ Euler((math.radians(90), 0, math.radians(90))).to_matrix().to_4x4()
hold_world(RING2, 'R', 2262, W)
show_between(RING, 2189, 2262); show_between(RING2, 2262)
ROPE_BOT2 = bpy.data.objects.new('RingRopeBot2', None); C_FX.objects.link(ROPE_BOT2); ROPE_BOT2.parent = RING2; ROPE_BOT2.location = (0, 0.33, 0)
RROPE2 = poly_curve('RingRope2', [(0, 0, 0)] * 2, 0.008, bpy.data.materials['Rope'])
for i, e in enumerate((ROPE_TOP, ROPE_BOT2)):
    hk = RROPE2.modifiers.new('H%d' % i, 'HOOK'); hk.object = e; hk.vertex_indices_set([i])
show_between(RROPE, 2189, 2262); show_between(RROPE2, 2262)
set_index(RING2, 31)
bodies([(2262, -4, -26, 0), (2280, -8, -32, -6, 3), (2296, -10, -40, 6, -3), (2312, -10, -44, -4, 2), (2330, -10, -46, 2)])
face(2256, 'determined', 4); face(2266, 'joy', 5); face(2280, 'tears_joy'); face(2292, 'laugh', 5); face(2306, 'joy'); face(2318, 'laugh')
blink(2272, 2310)
# logo: DA KRAS FILMS name board on the bow (readable 2195 -> 2330)
tcu = bpy.data.curves.new('BowName', 'FONT'); tcu.body = 'DA KRAS FILMS'; tcu.font = font; tcu.size = 0.32; tcu.extrude = 0.008
tcu.align_x = 'CENTER'; tcu.align_y = 'CENTER'
TX = bpy.data.objects.new('BowName', tcu); C_FX.objects.link(TX); tcu.materials.append(flat('NameWhite', '#FFF8E8', 0.4))
bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
for v in bm.verts: v.co = V3((v.co.x * 2.55, v.co.y * 0.45, v.co.z * 0.03))
me = bpy.data.meshes.new('NameBoard'); bm.to_mesh(me); bm.free(); me.materials.append(flat('NameBoardBlue', '#1C4E8A', 0.5))
NB = bpy.data.objects.new('NameBoard', me); C_FX.objects.link(NB); NB.modifiers.new('Bev', 'BEVEL').width = 0.02
for o in (TX, NB):
    o.parent = boat; o.matrix_parent_inverse = boat.matrix_world.inverted()
sc.frame_set(2215)
_hit, _loc, _n, _i, _o, _m = sc.ray_cast(bpy.context.evaluated_depsgraph_get(), V3((bowx + 2.4, -6.0, bowz - 0.7)), V3((0, 1, 0)), distance=10)
print('BOARD hull hit', _hit, _loc)
NB.location = (_loc + V3((0, -0.04, 0))) if _hit else V3((bowx + 2.4, -1.6, bowz - 0.7)); NB.rotation_euler = (math.radians(90), 0, 0)
TX.location = NB.location + V3((0, -0.035, 0)); TX.rotation_euler = (math.radians(90), 0, 0)
sc.frame_set(2215); bpy.context.view_layer.update()
for o in (TX, NB):
    W_ = Matrix.Translation(o.location) @ Euler(o.rotation_euler).to_matrix().to_4x4()
    o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_world = W_; show_between(o, 2160)
TX.pass_index = 32
print('END_DONE')
