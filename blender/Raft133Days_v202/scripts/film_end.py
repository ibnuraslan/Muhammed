# exec'd from film.py (v202): S39-S47. The catch chain on the line, the 133-day time-lapse, the rescue (see the v202 part below).
# (v202 rescue: a fishing boat comes in, a fisherman on its stern throws the life ring on its rope; MAIN grabs it from the water.)
# ---- S39-S41: the line holds one of each catch, in order (small fish, strip, feather, shark strip)
CH = []
c1 = dup_tree(sfish, 'Chain'); c1.parent = RR; c1.location = on_line(0.20) + V3((0, 0, -0.13)); c1.rotation_euler = (math.radians(90), 0, math.radians(90))
c2 = hang_strip_mesh('ChainStrip'); c2.parent = RR; c2.location = on_line(0.40); c2.rotation_euler = (0, 0, math.radians(90))
c3 = feather('ChainFeather'); c3.parent = RR; c3.location = on_line(0.60); c3.rotation_euler = (0, 0, math.radians(90))
c4 = hang_strip_mesh('ChainShark', L=0.34, W=0.05, mat=M_SHSTRIP); c4.parent = RR; c4.location = on_line(0.80); c4.rotation_euler = (0, 0, math.radians(90))
for k, o in enumerate((c1, c2, c3, c4)):
    set_index(o, 20 + k); show_between(o, 1826, 2019); CH.append(o)
rest_hands(1826)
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
# ---- v202: no floating "DAY 133" counter (director audit: no flat text overlays). S43 stays on his face, looking out to sea.
bodies([(2078, 0, -6, 0, 2), (2100, 0, -8, 6), (2126, 0, -4, 0)])
# ---- S44-S47 (v202, client Dec 28): the fishing boat comes in from the horizon he is facing, a fisherman (SECOND) on the
# stern deck throws the life ring on its rope; it lands in the water in front of MAIN, who sits on the bow edge with his feet
# in the water; he grabs it with both fists and lifts it; the fisherman pulls, the raft is drawn in. The rope runs from the
# fisherman's hands (and on to a cleat on the deck) to the ring, every frame. No name board, no outline on the ring.
SEC_BLEND = A[2]
with bpy.data.libraries.load(SEC_BLEND, link=False) as (src_, dst_):
    dst_.collections = [c for c in src_.collections if c == 'Second']
C_SEC = bpy.data.collections['Second']; C_CH.children.link(C_SEC)
SR = bpy.data.objects['Second_Rig']; SB = bpy.data.objects['Second_Body']
for o in C_SEC.all_objects:
    if o.type == 'MESH': o.pass_index = 0
# package size (GitHub limit): he is only seen at 2-5 m, so his 25 face shape keys (14 MB) go and his 4K maps become 2K
for n_, r_ in (('Second_Body', 0.4), ('Second_Shirt', 0.35), ('Second_Hair', 0.35), ('Second_Trousers', 0.4), ('Second_Footwear', 0.4)):
    o_ = bpy.data.objects[n_]
    if o_.data.shape_keys: o_.shape_key_clear()          # (shoulder correctives are 0 in every pose here; face keys unused at this distance)
    me0 = o_.data; me1 = me0.copy(); o_.data = me1
    bm_ = bmesh.new(); bm_.from_mesh(me1)
    tmp_ = bpy.data.objects.new('dec_' + n_, me1); sc.collection.objects.link(tmp_)
    d_ = tmp_.modifiers.new('Dec', 'DECIMATE'); d_.ratio = r_; d_.use_collapse_triangulate = False
    dg_ = bpy.context.evaluated_depsgraph_get(); new_ = bpy.data.meshes.new_from_object(tmp_.evaluated_get(dg_), preserve_all_data_layers=True, depsgraph=dg_)
    bpy.data.objects.remove(tmp_); bm_.free()
    o_.data = new_; new_.materials.clear()
    for m_ in me0.materials: new_.materials.append(m_)
    for p_ in new_.polygons: p_.use_smooth = True
    print('DECIMATED', n_, len(me0.vertices), '->', len(new_.vertices))
for im in bpy.data.images:
    if im.name.startswith('Second_') and im.size[0] > 1024:
        im.scale(1024, 1024); im.pack()
# --- boat: in from the far sea (+X) and stops with its stern (the open working deck) facing the raft, ~2.6 m off the bow edge
STERN_X = 2.70   # stern tip (the boat's open working deck starts 1.29 m inboard of it)
BOAT_X = 6.58 + (STERN_X - 1.159)          # v201 measured the stern tip at x 1.159 with the boat at 6.58
boat.animation_data_clear()
for f, x in ((1, 60.0), (2100, 46.0), (2126, 36.0), (2160, 19.0), (2185, 11.4), (2205, BOAT_X + 0.25), (2222, BOAT_X), (FEND, BOAT_X - 0.06)):
    boat.location = (x, -0.25, -0.35); boat.keyframe_insert('location', frame=f)
for fc in iter_fcurves(boat.animation_data.action):
    for kp in fc.keyframe_points: kp.interpolation = 'BEZIER'
for x in [boat] + list(boat.children_recursive):
    if x.type == 'MESH': x.pass_index = 0
show_between(boat, 2100)
# stern deck height under the fisherman (first upward-facing hit below 2 m, under the gantry), and the stern rail the rope runs over
sc.frame_set(2240); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
def down_hits(x, y):
    o_ = V3((x, y, 6.0)); hs = []
    for _ in range(12):
        h = sc.ray_cast(dg, o_, V3((0, 0, -1)), distance=10)
        if not h[0]: break
        hs.append((h[1].z, h[2].z, h[4].name)); o_ = h[1] + V3((0, 0, -0.003))
    return hs
STAND = V3((STERN_X + 1.29 + 0.32, -0.25, 0))
DECK_B = next((z for z, nz, n in down_hits(STAND.x, STAND.y) if nz > 0.9 and z < 2.0 and n not in ('Ocean', 'SeaFar', 'Deep')), 0.95)
RAIL_X = STERN_X + 0.45
RAIL_Z = DECK_B + 0.5
for c in [boat] + list(boat.children_recursive):
    if c.type == 'MESH':
        ce = c.evaluated_get(dg); me_ = ce.to_mesh(); mw_ = ce.matrix_world
        for v in me_.vertices:
            w = mw_ @ v.co
            if abs(w.x - RAIL_X) < 0.25 and abs(w.y + 0.25) < 0.35 and w.z < DECK_B + 1.1: RAIL_Z = max(RAIL_Z, w.z)
        ce.to_mesh_clear()
TRANSOM_X, TRANSOM_TOP = RAIL_X, RAIL_Z
print('BOAT stern deck', DECK_B, 'rail', RAIL_X, RAIL_Z, 'hits', [(round(a, 2), round(b, 2), c[:12]) for a, b, c in down_hits(STAND.x, STAND.y)])
# --- the fisherman: rides on the boat, faces the raft (-X), feet on the stern deck
SR.parent = None; SR.location = (STAND.x, STAND.y, DECK_B + 0.005); SR.rotation_euler = (0, 0, math.radians(180))
bpy.context.view_layer.update()
SR.parent = boat; SR.matrix_parent_inverse = boat.matrix_world.inverted()
show_between(SR, 2100)
for o in C_SEC.all_objects:
    if o is not SR: show_between(o, 2100)
import hands as _hd
_save = (_hd._REST, _hd._GRIP); _hd._REST = {}; _hd._GRIP = {}
ST = {}
for s_, S_ in (('R', 'Right'), ('L', 'Left')):
    fa = SR.pose.bones['mixamorig:' + S_ + 'ForeArm']; ikc = [c for c in fa.constraints if c.type == 'IK'][0]
    hr = [c for c in SR.pose.bones['mixamorig:' + S_ + 'Hand'].constraints if c.name == 'HandRot'][0]
    ST[s_] = (ikc.target, ikc.pole_target, ikc, hr)
SGL = {}
def sgl(side, preset):
    if (side, preset) not in SGL: SGL[(side, preset)] = _hd.grip_local(SR, side, preset, grip)
    return SGL[(side, preset)]
def s_hand(side, f, contact_local, swing=60, twist=0, yaw=0, tilt=0, preset='fist', pole=None):
    """fisherman's hand: grip point on contact (rig-local: +X = his front, +Y = his left, z up from the deck)"""
    R = _hd.hand_rot(SR, side, swing, twist, yaw, 0.0, tilt)
    c, a = sgl(side, preset)
    pl = pole if pole is not None else V3((-0.25, -0.55 if side == 'R' else 0.55, 0.9))
    _hd.place_hand(ST, side, f, V3(contact_local), R, c, pl, 1.0, key_ik=key_ik)
    grip(SR, f, side, preset)
def s_body(f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0):
    key_pose(SR, f, {'Spine': (lean * 0.4, 0, 0), 'Spine1': (lean * 0.4, 0, 0), 'Spine2': (lean * 0.2, 0, 0),
                     'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)})
def s_legs(f, kl=0.0, kr=0.0):
    key_pose(SR, f, {'LeftUpLeg': (kl * 0.6, 0, -3), 'RightUpLeg': (kr * 0.6, 0, 3), 'LeftLeg': (-kl, 0, 0), 'RightLeg': (-kr, 0, 0),
                     'LeftFoot': (kl * 0.4, 0, 0), 'RightFoot': (kr * 0.4, 0, 0)})
def to_world(f, p):
    sc.frame_set(f); bpy.context.view_layer.update(); return SR.matrix_world @ V3(p)
def to_local(f, p):
    sc.frame_set(f); bpy.context.view_layer.update(); return SR.matrix_world.inverted() @ V3(p)
# --- the ring, three copies (exactly one visible per frame): in his hands / flying + floating / in MAIN's fists
RING_A = RING; RING_A.parent = SR; RING_A.matrix_parent_inverse = Matrix.Identity(4); RING_A.rotation_mode = 'XYZ'
# held upright in front of his belly, his fists on the rim at 9 and 3 o'clock (ring plane across his front: local Y-Z)
HOLD = V3((0.36, 0.0, 1.02))
def ring_keys_a(f, c, rx=0.0, rz=0.0):
    RING_A.location = c; RING_A.rotation_euler = (math.radians(90 + rx), 0, math.radians(90 + rz)); RING_A.keyframe_insert('location', frame=f); RING_A.keyframe_insert('rotation_euler', frame=f)
# hold, look, the underarm swing back (2224), forward and release at chest height (2234)
A_KEYS = [(2100, HOLD, 0, 0), (2190, HOLD, 0, 0), (2206, HOLD + V3((0.02, 0, 0.02)), 0, 0), (2216, HOLD + V3((-0.02, 0, -0.10)), -10, 0),
          (2225, HOLD + V3((-0.22, -0.18, -0.30)), -35, -25), (2231, HOLD + V3((0.18, -0.04, 0.0)), 15, -5), (2234, HOLD + V3((0.38, 0.0, 0.18)), 30, 0)]
for f, c, rx, rz in A_KEYS: ring_keys_a(f, c, rx, rz)
show_between(RING_A, 2100, 2235)
sc.frame_set(2100)
def rim_local(f, side):
    """fist contact on the held ring's rim (rig-local), from the keyed ring transform"""
    sc.frame_set(f); bpy.context.view_layer.update()
    M = SR.matrix_world.inverted() @ RING_A.matrix_world
    return M @ V3((0.0, -0.27 if side == 'R' else 0.27, 0.0))
for f, c, rx, rz in A_KEYS:
    for s_ in ('R', 'L'):
        s_hand(s_, f, rim_local(f, s_), swing=55, twist=-80 if s_ == 'R' else -80, preset='fist')
s_legs(2100); s_legs(2216, 8, 8); s_legs(2225, 22, 18); s_legs(2234, 6, 14); s_legs(2250)
s_body(2100, 4, 6, 0); s_body(2150, 4, 8, 3); s_body(2190, 6, 10, 0); s_body(2216, 10, 14, 0); s_body(2225, 24, 18, -6); s_body(2234, 2, 4, 0); s_body(2250, 6, 10, 0)
# release: the ring flies (ballistic, slight spin, tips flat) and lands flat in the water in front of MAIN's feet
sc.frame_set(2234); bpy.context.view_layer.update()
P0 = RING_A.matrix_world.translation.copy()
LAND = V3((0.95, -0.52, 0.0))     # beside his right shin against the raft's bow edge, clear of his legs
def water_z(f, x, y):
    sc.frame_set(f); dg_ = bpy.context.evaluated_depsgraph_get(); o_ = V3((x, y, 3.0))
    for _ in range(6):
        h = sc.ray_cast(dg_, o_, V3((0, 0, -1)), distance=8)
        if not h[0]: return 0.0
        if h[4].name == 'Ocean': return h[1].z
        o_ = h[1] + V3((0, 0, -0.002))
    return 0.0
F_REL, F_LAND = 2234, 2268
LAND.z = water_z(F_LAND, LAND.x, LAND.y) + 0.015
T_ = (F_LAND - F_REL) / 60.0; G_ = V3((0, 0, -9.81))
V0 = (LAND - P0 - 0.5 * G_ * T_ * T_) / T_
print('THROW from', P0, 'to', LAND, 'v0', V0, V0.length)
RING_F = RING.copy(); RING_F.data = RING.data; RING_F.name = 'RingFlying'; C_FX.objects.link(RING_F); RING_F.parent = None
RING_F.animation_data_clear(); RING_F.rotation_mode = 'XYZ'
RF = {}   # frame -> (loc, euler) of the flying/floating ring (hidden objects are not evaluated, so read the keys from here)
sc.frame_set(2234); bpy.context.view_layer.update(); E0 = RING_A.matrix_world.to_euler('XYZ')
for f in range(F_REL, F_LAND + 1):
    t = (f - F_REL) / 60.0; u = (f - F_REL) / (F_LAND - F_REL)
    RING_F.location = P0 + V0 * t + 0.5 * G_ * t * t; RING_F.keyframe_insert('location', frame=f)
    e = (E0.x * (1 - u) ** 1.5, E0.y * (1 - u), E0.z + math.radians(40) * u)
    RING_F.rotation_euler = e; RING_F.keyframe_insert('rotation_euler', frame=f); RF[f] = (RING_F.location.copy(), Euler(e))
# floating: rides the actual sea surface (same water level as everything else), small drift toward him
for f in range(F_LAND + 2, 2290, 2):
    x = LAND.x - 0.04 * min(1.0, (f - F_LAND) / 20)
    RING_F.location = (x, LAND.y, water_z(f, x, LAND.y) + 0.015); RING_F.keyframe_insert('location', frame=f)
    RING_F.rotation_euler = (math.radians(2 * math.sin(f * 0.21)), math.radians(2 * math.cos(f * 0.17)), E0.z + math.radians(40)); RING_F.keyframe_insert('rotation_euler', frame=f)
    RF[f] = (RING_F.location.copy(), RING_F.rotation_euler.copy())
def rf_matrix(f):
    ks = sorted(RF); a_ = max([k for k in ks if k <= f] or [ks[0]]); b_ = min([k for k in ks if k >= f] or [ks[-1]])
    t = 0 if a_ == b_ else (f - a_) / (b_ - a_)
    loc = RF[a_][0].lerp(RF[b_][0], t); e = Euler([RF[a_][1][i] * (1 - t) + RF[b_][1][i] * t for i in range(3)])
    return Matrix.Translation(loc) @ e.to_matrix().to_4x4()
splash('SplashRing', LAND + V3((0, 0, -0.02)), F_LAND, n=30, spread=0.35, up=1.1, size=0.013, seed=7)
# fisherman after the release: right fist keeps the rope, left hand takes it ahead of the right; watches; then pulls hand over hand
for s_, f, p in (('R', 2240, (0.42, -0.10, 1.12)), ('L', 2240, (0.50, 0.06, 1.18)), ('R', 2268, (0.40, -0.10, 1.08)), ('L', 2268, (0.52, 0.04, 1.12)),
                 ('R', 2286, (0.40, -0.10, 1.08)), ('L', 2286, (0.52, 0.04, 1.12))):
    s_hand(s_, f, p, swing=50, twist=-80, preset='fist')
PULL = []
for k, f in enumerate(range(2290, FEND + 1, 12)):
    a_ = (k % 2 == 0)
    s_hand('L', f, (0.55, 0.04, 1.14) if a_ else (0.30, 0.02, 1.05), swing=50, twist=-80, preset='fist')
    s_hand('R', f, (0.28, -0.10, 1.02) if a_ else (0.50, -0.08, 1.10), swing=50, twist=-80, preset='fist')
    s_body(f, 2 if a_ else -6, 10, 0); s_legs(f, 10, 16)
SFX_PULL = list(range(2290, FEND + 1, 12))
_hd._REST, _hd._GRIP = _save
# --- MAIN: sitting on the bow edge, looking out; sees the boat (2150), waves (2196-2232), leans out, grabs the ring (2270),
# lifts it to his chest, is drawn in laughing
TH = 0.40
for f in (2126, 2160, 2190):
    hand('L', f, local_pt(f, 0.22, 0.13, TH), swing=20, tilt=8, preset='relaxed'); hand('R', f, local_pt(f, 0.22, -0.13, TH), swing=20, tilt=8, preset='relaxed')
    grip(rig, f, 'L', 'relaxed'); grip(rig, f, 'R', 'relaxed')
for f, p in ((2198, local_pt(2198, 0.30, -0.32, 1.18)), (2206, local_pt(2206, 0.28, -0.40, 1.22)), (2214, local_pt(2214, 0.30, -0.26, 1.20)),
             (2222, local_pt(2222, 0.28, -0.40, 1.22)), (2230, local_pt(2230, 0.30, -0.28, 1.18))):
    hand('R', f, p, swing=150, twist=-90, preset='flat'); grip(rig, f, 'R', 'flat')
hand('R', 2242, local_pt(2242, 0.24, -0.14, TH), swing=20, tilt=8, preset='relaxed'); grip(rig, 2242, 'R', 'relaxed')
hand('L', 2242, local_pt(2242, 0.24, 0.14, TH), swing=20, tilt=8, preset='relaxed')
bodies([(2126, 2, -2, 0), (2150, 4, -4, 2), (2165, 10, -2, 0), (2190, 6, -6, 0), (2210, 4, -8, -4, 3), (2230, 6, -6, 4), (2246, 6, 0, 0), (2262, 14, 10, 0),
        (2274, 48, 30, 0, 0, -8), (2284, 55, 32, 0, 0, -10), (2292, 30, 16, 0), (2300, 6, 4, 0), (2310, -6, -10, 4, 3), (2316, -8, -12, -4, -2), (2330, -6, -10, 2)])
face(2126, 'tired'); face(2142, 'squint_up'); face(2156, 'wonder', 5); face(2170, 'jawdrop', 5); face(2190, 'joy', 6); face(2212, 'laugh', 5)
face(2236, 'hopeful', 5); face(2256, 'wonder', 4); face(2270, 'focus', 4); face(2282, 'strain', 4); face(2292, 'joy', 5); face(2304, 'laugh', 5); face(2316, 'tears_joy'); face(2324, 'laugh')
blink(2148, 2240, 2306)
# reach (v202): he leans out over his right knee, the right fist closes on the near rim of the floating ring (2284) and lifts it
# out of the water; the left fist takes the other side of the rim (2300); he holds it at his chest
def rim_near(f):
    M = rf_matrix(max(f, F_LAND + 4)); c = M.translation
    sh = local_pt(f, 0.05, -0.20, 0.85); d = V3((sh.x - c.x, sh.y - c.y, 0)).normalized()
    return c + d * 0.27 + V3((0, 0, 0.05))
for f, off in ((2262, V3((-0.16, 0.10, 0.30))), (2274, V3((-0.05, 0.03, 0.10))), (2280, V3((0, 0, 0.03))), (2284, V3((0, 0, 0)))):
    hand('R', f, rim_near(f) + off, swing=35, twist=-40, preset='fist' if f >= 2284 else 'relaxed')
grip(rig, 2262, 'R', 'relaxed'); grip(rig, 2280, 'R', 'relaxed'); grip(rig, 2284, 'R', 'fist')
hand('L', 2262, local_pt(2262, 0.24, 0.14, TH), swing=20, tilt=8, preset='relaxed'); hand('L', 2290, local_pt(2290, 0.26, 0.15, TH + 0.02), swing=20, tilt=8, preset='relaxed')
RING_H = RING.copy(); RING_H.data = RING.data; RING_H.name = 'RingHeld'; C_FX.objects.link(RING_H); RING_H.animation_data_clear()
RING_H.parent = None; RING_H.matrix_world = rf_matrix(2284)
sc.frame_set(2284); bpy.context.view_layer.update()
hold_world(RING_H, 'R', 2284, rf_matrix(2284))
show_between(RING_F, F_REL + 1, 2284); show_between(RING_H, 2284)
# lift: the right fist brings the ring up out of the water (2284-2299); during the whip to S47 he has it upright in front of his
# chest in both fists (a second copy, swapped inside the whip at 2300), and holds on while the raft is drawn in
for f, p in ((2292, local_pt(2292, 0.40, -0.50, 0.56)), (2299, local_pt(2299, 0.32, -0.48, 0.72))):   # out to his right, clear of his legs
    hand('R', f, p, swing=40, twist=-50, preset='fist')
show_between(RING_H, 2284, 2300)
HC = 0.78   # ring centre height in front of his chest (its lower rim clear of his thighs)
for f in (2300, 2312, 2322, FEND):
    c = local_pt(f, 0.54, 0.0, HC + (0.02 if f in (2312, FEND) else 0.0))
    s_ = stance_at(f); yw = math.radians(s_[3]); lf = V3((-math.sin(yw), math.cos(yw), 0))
    hand('R', f, c - lf * 0.27, swing=60, twist=-80, preset='fist'); hand('L', f, c + lf * 0.27, swing=60, twist=-80, preset='fist')
    grip(rig, f, 'R', 'fist'); grip(rig, f, 'L', 'fist')
RING_H2 = RING.copy(); RING_H2.data = RING.data; RING_H2.name = 'RingHeld2'; C_FX.objects.link(RING_H2); RING_H2.animation_data_clear(); RING_H2.parent = None
sc.frame_set(2300); bpy.context.view_layer.update()
cR_ = grip_world('R', 2300, 'fist')[0]; cL_ = grip_world('L', 2300, 'fist')[0]; cc = (cR_ + cL_) / 2
yw = math.radians(stance_at(2300)[3])
W2 = Matrix.Translation(cc) @ Euler((math.radians(90), 0, yw + math.radians(90))).to_matrix().to_4x4()
RING_H2.matrix_world = W2; hold_world(RING_H2, 'R', 2300, W2); show_between(RING_H2, 2300)
grip(rig, 2292, 'L', 'relaxed')
RING.location = (0, 0, -50)
for o in (RING_A, RING_F, RING_H, RING_H2): set_index(o, 0)
# raft drawn toward the boat once the rope is taut and he holds on (2290 -> end)
fcx = [fc for fc in iter_fcurves(RR.animation_data.action) if fc.data_path == 'location' and fc.array_index == 0]
for fc in fcx:
    for i_ in reversed(range(len(fc.keyframe_points))):
        if fc.keyframe_points[i_].co.x > 2200: fc.keyframe_points.remove(fc.keyframe_points[i_])
for f in range(2298, FEND + 1, 2):
    t = max(0.0, min(1.0, (f - 2300) / 30)); RR.location.x = 0.7 * (3 * t * t - 2 * t ** 3); RR.keyframe_insert('location', index=0, frame=f)
# --- the rope (keyed every frame from the evaluated hands and ring): cleat on the deck -> fisherman's right fist -> left fist
#     -> over the transom -> (slack: along the water) -> the ring's rim nearest the boat
NP = 28
ROPE_E = [bpy.data.objects.new('RescueRope_E%02d' % i, None) for i in range(NP)]
for e in ROPE_E: C_FX.objects.link(e)
RROPE = poly_curve('RescueRope', [(0, 0, 0)] * NP, 0.009, bpy.data.materials['Rope'])
for i, e in enumerate(ROPE_E):
    hk = RROPE.modifiers.new('H%02d' % i, 'HOOK'); hk.object = e; hk.vertex_indices_set([i])
show_between(RROPE, 2100)
CLEAT_L = V3((-0.45, -0.32, 0.03))
def s_grip_w(side):
    S_ = 'Right' if side == 'R' else 'Left'
    Mh = SR.matrix_world @ SR.pose.bones['mixamorig:' + S_ + 'Hand'].matrix
    return Mh @ SGL[(side, 'fist')][0]
def active_ring(f):
    return RING_A if f < F_REL + 1 else (None if f < 2284 else (RING_H if f < 2300 else RING_H2))
def poly(pts, n):
    """resample a polyline to n points"""
    L_ = [0.0]
    for i in range(1, len(pts)): L_.append(L_[-1] + (pts[i] - pts[i - 1]).length)
    out = []
    for k in range(n):
        d = L_[-1] * k / (n - 1); i = max(j for j in range(len(L_)) if L_[j] <= d + 1e-9); i = min(i, len(pts) - 2)
        t = 0 if L_[i + 1] == L_[i] else (d - L_[i]) / (L_[i + 1] - L_[i]); out.append(pts[i].lerp(pts[i + 1], t))
    return out
def bez(a, c, b, n):
    return [a * (1 - t) ** 2 + c * 2 * t * (1 - t) + b * t * t for t in [k / (n - 1) for k in range(n)]]
for f in range(2100, FEND + 1):
    sc.frame_set(f); bpy.context.view_layer.update()
    gr = s_grip_w('R'); gl_ = s_grip_w('L'); cle = SR.matrix_world @ CLEAT_L
    rg = active_ring(f); RW_ = rg.matrix_world if rg is not None else rf_matrix(f)
    # rim point nearest the boat (largest x)
    rims = [RW_ @ V3((0.27 * math.cos(a), 0.27 * math.sin(a), 0)) for a in [2 * math.pi * k / 16 for k in range(16)]]
    rim = max(rims, key=lambda p: p.x)
    deck_part = bez(cle, (cle + gr) / 2 + V3((0, 0, -0.15)), gr, 6)
    if f <= F_REL:                                  # ring in his hands: short tail from the right fist to the rim
        out_part = [gr, (gr + rim) / 2 + V3((0, 0, -0.06)), rim]
    elif f < F_LAND:                                # flying: the rope pays out behind the ring, sagging
        u = (f - F_REL) / (F_LAND - F_REL)
        out_part = [gl_] + bez(gl_, (gl_ + rim) / 2 + V3((0, 0, -0.25 - 0.5 * u)), rim, 10)[1:]
    else:
        wz = water_z(f, (rim.x + TRANSOM_X) / 2, rim.y) + 0.01
        top = V3((TRANSOM_X + 0.02, rim.y * 0.5 + gl_.y * 0.5, TRANSOM_TOP + 0.012))
        slack = max(0.0, min(1.0, 1.0 - (f - 2286) / 14.0))   # taut once he lifts it and the fisherman pulls
        mid_w = V3((TRANSOM_X - 0.35, top.y, wz))
        straight = rim.lerp(top, 0.85)
        mid = mid_w.lerp(straight, 1.0 - slack)
        top_ = top if (gl_ - rim).length > 0 else top
        out_part = [gl_, top_] + bez(top_, mid, rim, 10)[1:]
    pts = poly(deck_part + [gl_] + out_part[1:], NP)
    for e, p in zip(ROPE_E, pts):
        e.location = p; e.keyframe_insert('location', frame=f)
print('END_DONE (v202)')
