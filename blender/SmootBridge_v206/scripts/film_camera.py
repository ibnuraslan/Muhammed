# exec'd from film_devices.py: map-world route + tiny smoots (S16), the one camera, HUD baking, DOF/motion blur, save.
def face(f, fw=0.08):
    Hm_ = WM[max(1, min(FEND, f))]['Head']; return Hm_ @ V((0, 0.07, fw))
def mixv(a, b, t): return V(a).lerp(V(b), t)

# ---------------- S16 map world: route line + a chain of tiny lying Smoots flopping along it
MAPW = INFO['MAPW']
def px2w(px, py): return V((X0 + (px / 4096 - 0.5) * MAPW, (0.5 - py / 4096) * MAPW, 0))
route_px = [(905, 1000), (1010, 1200), (1250, 1420), (1500, 1560), (1800, 1820), (2100, 2050), (2450, 2300), (2750, 2600), (3000, 2850), (3200, 3000)]
RP = [px2w(*p) + V((0, 0, 2.0)) for p in route_px]
line3d('Route', [tuple(p) for p in RP], LIME, 6.0, 2060, 2190, 2199, 5.0)
lie = bake_static(600, 'SmootLie')
hp6 = WM[600]['Hips'].translation
lie.data.transform(Matrix.Translation(-V((hp6.x, hp6.y, 0)))); lie.hide_render = True; lie.hide_viewport = True
tot = sum((RP[i + 1] - RP[i]).length for i in range(len(RP) - 1))
def route_head(f):
    u = max(0.0, min(1.0, (f - 2060) / 130)); d = tot * u; acc = 0
    for i in range(len(RP) - 1):
        seg = (RP[i + 1] - RP[i]).length
        if acc + seg >= d: return RP[i].lerp(RP[i + 1], (d - acc) / seg)
        acc += seg
    return RP[-1]
def route_dir(f):
    a_ = route_head(max(2060, f - 10)); b_ = route_head(min(2190, f + 10)) if f < 2190 else route_head(2190)
    if (b_ - a_).length < 1: a_, b_ = RP[-2], RP[-1]
    d_ = (b_ - a_); d_.z = 0; return d_.normalized()
NS = 34
for j in range(NS):
    d = tot * (j + 0.5) / NS; acc = 0
    for i in range(len(RP) - 1):
        seg = (RP[i + 1] - RP[i]).length
        if acc + seg >= d:
            u = (d - acc) / seg; p = RP[i].lerp(RP[i + 1], u); dirv = (RP[i + 1] - RP[i]).normalized(); break
        acc += seg
    o = bpy.data.objects.new('MapSmoot_%02d' % j, lie.data); C_DEV.objects.link(o)
    o.location = p + V((0, 0, 1.0)); o.rotation_euler = (0, 0, math.atan2(dirv.y, dirv.x) - math.pi / 2)
    pop(o, 2060 + round(130 * d / tot), 6, f_out=2199, s1=55.0, over=1.25)

# ---------------- S16 journey map (director audit v206): MAIN on a giant 3D city map, phone in hand, the journey laid out in lying Smoots
for o_ in [o for o in bpy.data.objects if o.name.startswith('MapSmoot_')] + [bpy.data.objects['Route']]: vis(o_, [])   # old flat map flyover retired
_mi = bpy.data.images.get('map_world.jpg')
def _jmat():
    m = bpy.data.materials.new('JourneyMap'); m.use_nodes = True; nt = m.node_tree; n = nt.nodes; l = nt.links
    ti = n.new('ShaderNodeTexImage'); ti.image = _mi; ti.interpolation = 'Cubic'; ti.extension = 'REPEAT'
    tc = n.new('ShaderNodeTexCoord'); mp_ = n.new('ShaderNodeMapping'); l.new(tc.outputs['UV'], mp_.inputs[0]); mp_.inputs['Scale'].default_value = (30, 30, 1); mp_.inputs['Location'].default_value = (0.5, 0.5, 0)
    l.new(mp_.outputs[0], ti.inputs[0]); b_ = n['Principled BSDF']; l.new(ti.outputs[0], b_.inputs['Base Color']); b_.inputs['Roughness'].default_value = 0.85
    return m
_jm = bpy.data.meshes.new('JourneyFloor'); _bj = bmesh.new(); _uv = _bj.loops.layers.uv.new()
_JW = 3600.0
_vv = [_bj.verts.new((J0.x + x_ * _JW / 2, J0.y + y_ * _JW / 2, 0)) for x_, y_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
_fj = _bj.faces.new(_vv)
for lp_ in _fj.loops: lp_[_uv].uv = ((lp_.vert.co.x - J0.x) / _JW + 0.5, (lp_.vert.co.y - J0.y) / _JW + 0.5)
_bj.to_mesh(_jm); _bj.free(); _jm.materials.append(_jmat())
jfloor = bpy.data.objects.new('JourneyFloor', _jm); C_DEV.objects.link(jfloor)      # one map tile = 120 m: blocks ~7 m, streets ~0.6 m (a city map underfoot)
JR = [J0 + V(p_) for p_ in ((0, 0.45, 0.006), (0, 42, 0.006), (26, 42, 0.006), (26, 120, 0.006), (-18, 120, 0.006), (-18, 260, 0.006), (40, 260, 0.006), (40, 520, 0.006))]
jroute = line3d('JourneyRoute', [tuple(p_) for p_ in JR], LIME, 0.09, 2040, 2150, 2199, 2.0)
jroute.scale = (1, 1, 0.08)   # flat painted stripe on the map
_tot = sum((JR[i + 1] - JR[i]).length for i in range(len(JR) - 1))
def _along(d):
    acc = 0.0
    for i in range(len(JR) - 1):
        seg = (JR[i + 1] - JR[i]).length
        if acc + seg >= d: u = (d - acc) / seg; return JR[i].lerp(JR[i + 1], u), (JR[i + 1] - JR[i]).normalized()
        acc += seg
    return JR[-1], (JR[-1] - JR[-2]).normalized()
JS = []
NJ = 150
for j in range(NJ):
    d = 0.7 + j * LIE_L + 1.02
    if d > _tot - 2: break
    p_, dv = _along(d)
    o = bpy.data.objects.new('JourneySmoot_%03d' % j, lie.data); C_DEV.objects.link(o)
    o.location = (p_.x, p_.y, 0.0); o.rotation_euler = (0, 0, math.atan2(dv.y, dv.x) - math.pi / 2)
    pop(o, 2046 + round(110 * (d / _tot) ** 0.8), 6, f_out=2212, s1=1.0, over=1.12); vis(o, [(2046 + round(110 * (d / _tot) ** 0.8), 2199)]); JS.append(o)
vis([jfloor], [(2027, 2199)])
# phone in his right hand (screen = the route map), same model as the railing phone
phh = inst('prop_phone', 'PhoneHand', C_FX); phh.rotation_euler = (0, math.radians(-90), 0); phh.location = (0, 0, 0)
bpy.context.view_layer.update()
_pp = [phh.matrix_world @ V(c) for c in phh.bound_box]
_c = V((sum(p.x for p in _pp) / 8, sum(p.y for p in _pp) / 8, sum(p.z for p in _pp) / 8)); _zt = max(p.z for p in _pp)
phh.location = -_c
_scr = bpy.data.objects['Screen3'].copy(); _scr.data = bpy.data.objects['Screen3'].data; C_FX.objects.link(_scr)
_scr.animation_data_clear(); _scr.location = (0, 0, _zt - _c.z + 0.0008); _scr.rotation_euler = (0, 0, 0)
grip = bpy.data.objects.new('PhoneGrip', None); C_FX.objects.link(grip)
phh.parent = grip; _scr.parent = grip
# grip frame in the hand: phone long axis (+X of the phone frame) along the fingers (bone Y), screen (+Z) out of the palm (-bone Z)
_GM = Matrix(((0, 1, 0, 0), (1, 0, 0, 0), (0, 0, -1, 0), (0, 0, 0, 1)))   # columns: grip X = bone Y, grip Y = bone X, grip Z = -bone Z
_GM.translation = V((0.0, 0.085, -0.03))
hold(grip, M.rig, 'RightHand', _GM, 2060)
vis([phh, _scr], [(2027, 2199)])

# ---------------- camera keys: SHOTS = list of (f0, f1, [(frame, loc, target, lens, fstop)]); whips between shots
camd = bpy.data.cameras.new('FilmCam'); cam = bpy.data.objects.new('FilmCam', camd); sc.collection.objects.link(cam); sc.camera = cam
camd.sensor_fit = 'AUTO'; camd.sensor_width = 36; camd.clip_start = 0.01; camd.clip_end = 6000
camd.dof.use_dof = True
E_ = END
TPv = V(INFO['TOWER_P'])
SHOTS = []
def shot(f0, f1, keys): SHOTS.append((f0, f1, keys))
NOWHIP = {437, 1704, 1974, 2026, 2199, 2255}   # hard cuts: these whips only showed empty sky/water (director v2; f1804 swung through his shirt)
PALM0 = V((LX - 0.22, 0.12, 0.03))
shot(1, 121, [(1, (0.95, 1.55, 0.42), (1.32, -0.15, 0.55), 22, 6.3), (22, (1.06, 0.98, 0.40), (1.38, -0.2, 0.68), 24, 6.3),   # HOOK rule: clear push-in onto the slap from frame 1
              (40, (1.85, 1.45, 1.40), (1.45, -1.5, 0.95), 28, 6.3), (72, (2.45, 1.25, 1.35), (1.25, -1.4, 1.0), 30, 6.3),
              (121, (2.25, 0.95, 1.25), (1.35, -0.9, 1.0), 33, 6.3)])
shot(122, 193, [(122, (2.35, -2.5, 1.45), (0.9, 40, 0.6), 20, 8), (160, (2.65, -3.9, 2.6), (0.7, 80, 0.0), 20, 8),
                (193, (2.9, -5.1, 3.6), (0.5, 120, 0.0), 20, 8)])
TP3 = AT + V((-0.1, 0.33, 0.55))
shot(194, 316, [(194, (3.0, 0.85, 1.32), TP3, 48, 6.3), (230, (3.15, 0.55, 1.1), TP3 + V((0, 0.15, 0)), 50, 6.3),
                (262, (3.1, 0.6, 1.3), (1.6, -0.3, 1.15), 48, 6.3), (290, (3.2, 0.05, 1.35), (1.75, -0.5, 1.45), 45, 6.3),
                (316, (3.1, 0.25, 1.3), (1.6, -0.4, 1.2), 42, 6.3)])
shot(317, 437, [(317, (1.15, 1.25, 1.25), (1.45, -0.45, 1.1), 38, 6.3), (335, (0.95, 1.05, 1.2), (1.45, -0.45, 1.1), 38, 6.3),
                (390, (1.2, 0.55, 1.25), face(390), 70, 7.1), (425, (1.3, 0.42, 1.02), face(425), 85, 8), (437, (1.25, 0.45, 0.92), face(437), 85, 8)])
shot(438, 558, [(438, face(438) + V((-0.25, 0.75, 0.05)), face(438), 70, 7.1), (477, (2.2, 2.55, 1.2), (1.45, 0.45, 0.72), 36, 6.3),
                (500, (2.05, 2.65, 0.65), (1.45, 1.0, 0.3), 35, 6.3), (521, (2.3, 3.15, 0.5), (1.45, 0.85, 0.22), 28, 6.3),
                (558, (2.45, 2.7, 0.45), (1.45, 0.6, 0.2), 28, 6.3)])
shot(559, 598, [(559, (2.55, -0.85, 0.38), (1.45, 0.05, 0.1), 40, 6.3), (578, (2.45, 0.6, 0.45), (1.5, 1.5, 0.15), 40, 6.3),
                (598, (2.4, 0.75, 0.5), (1.5, 1.6, 0.2), 40, 6.3)])
# chalk line from beyond it (looking back at -Y): the line in front, A's hand drawing it, MAIN's face beside it; never through A
shot(599, 686, [(599, (1.97, 2.95, 0.95), (1.86, 1.88, 0.03), 45, 8), (640, (1.92, 2.8, 1.08), (1.82, 1.86, 0.03), 42, 8),
                (660, (2.1, 2.75, 0.72), face(660), 45, 7.1), (686, (2.05, 2.7, 0.68), face(686), 48, 7.1)])
shot(687, 745, [(687, (2.75, 0.4, 0.9), face(687), 35, 6.3), (710, (2.95, 0.3, 1.3), (1.45, 0.9, 0.7), 32, 6.3),
                (742, (2.85, 0.55, 1.5), face(742), 35, 6.3), (745, (2.85, 0.6, 1.5), face(745), 35, 6.3)])
shot(746, 818, [(746, (2.45, 0.8, 0.28), (1.45, 1.3, 0.12), 35, 6.3), (752, (2.45, 0.85, 0.28), (1.45, 1.35, 0.12), 35, 6.3),
                (782, (2.25, 2.75, 0.25), (1.45, 1.95, 0.05), 58, 8), (818, (2.3, 2.85, 0.5), (1.45, 1.95, 0.4), 45, 7.1)])
shot(819, 900, [(819, face(819) + V((0.65, 0.75, 0.0)), face(819), 50, 6.3), (835, (1.9, 5.3, 2.7), (1.45, 2.7, 0.3), 32, 7.1),
                (870, (1.8, 5.2, 2.6), (1.45, 2.8, 0.3), 32, 7.1), (900, (1.75, 5.0, 2.5), (1.45, 2.9, 0.3), 34, 7.1)])
def hd(f): return WM[f]['Head'].translation
shot(901, 939, [(f, V((2.6, hd(f).y - 1.9, 2.4)), V((1.45, hd(f).y + 0.2, 0.45)), 26, 7.1) for f in range(901, 940, 6)] + [(939, V((2.6, hd(939).y - 1.9, 2.4)), V((1.45, hd(939).y + 0.2, 0.45)), 26, 7.1)])
shot(940, 961, [(f, face(f) + V((0.8, 0.5, 0.05)), face(f), 60, 7.1) for f in range(940, 962, 3)])
shot(962, 1002, [(f, V((2.6, hd(f).y - 1.9, 2.4)), V((1.45, hd(f).y + 0.2, 0.45)), 26, 7.1) for f in range(962, 1000, 6)] + [(999, V((2.6, hd(999).y - 1.9, 2.4)), V((1.45, hd(999).y + 0.2, 0.45)), 26, 7.1)])
EARP = ear
shot(1003, 1063, [(1003, (1.0, E_ - 22, 6.5), (1.45, E_ - 1.2, 0.2), 24, 8), (1025, (2.85, E_ - 4.2, 1.45), (1.45, E_ - 0.9, 0.3), 38, 7.1),
                  (1040, EARP + V((0.55, 0.3, 0.12)), EARP, 80, 8), (1063, EARP + V((0.6, 0.15, 0.1)), EARP, 80, 8)])
shot(1064, 1099, [(1064, face(1064) + V((0.72, 0.45, 0.05)), face(1064), 70, 7.1), (1099, face(1099) + V((0.75, 0.25, 0.1)), face(1099), 70, 7.1)])
shot(1100, 1130, [(1100, CANP + V((0.3, -0.75, 0.3)), CANP + V((0, 0, 0.12)), 50, 7.1), (1130, CANP + V((0.22, -0.68, 0.34)), CANP + V((0, 0, 0.13)), 54, 7.1)])   # logo can + brush dip
shot(1131, 1180, [(1131, (2.35, WYP - 1.05, 0.75), (1.3, WYP, 0.02), 40, 7.1), (1180, (2.2, WYP - 1.2, 0.85), (1.4, WYP, 0.02), 38, 7.1)])
shot(1181, 1259, [(1181, (2.0, WYP - 1.0, 0.65), (1.45, WYP, 0.0), 45, 7.1), (1212, (2.05, WYP - 1.5, 0.95), (1.75, WYP + 0.25, 0.3), 36, 7.1),
                  (1242, (1.95, WYP - 1.9, 1.2), (1.75, WYP + 0.3, 0.42), 30, 7.1), (1259, (1.9, WYP - 2.05, 1.3), (1.7, WYP + 0.35, 0.48), 28, 7.1)])   # director v2: rise onto A behind the word
shot(1260, 1373, [(1260, (2.4, E_ + 2.6, 2.2), (0.9, E_ - 12, 0.0), 28, 8), (1300, (2.5, E_ + 4.0, 4.4), (0.9, E_ - 45, 0.0), 26, 8),
                  (1325, (2.65, E_ + 2.9, 2.4), (1.45, E_ - 2.0, 0.6), 30, 7.1), (1373, (2.75, E_ + 2.0, 1.9), face(1373), 35, 7.1)])
SYc = SY
shot(1374, 1452, [(1374, (2.25, SYc + 3.1, 1.55), (1.9, SYc, 1.3), 34, 7.1), (1415, face(1415) + V((0.45, 1.3, 0.05)), face(1415), 50, 7.1),
                  (1440, (2.0, SYc + 1.9, 1.5), face(1440), 48, 7.1), (1452, (1.9, SYc + 1.8, 1.45), face(1452), 50, 7.1)])
# the mark in the foreground, MAIN (warm smile) and A + B behind it: low camera beside the 360 mark, slow push
M360 = V((0.72, 360 * SMOOT + 0.35, 0.0))
shot(1453, 1522, [(1453, (1.98, SYc + 1.75, 1.38), face(1460), 45, 7.1), (1522, (1.88, SYc + 1.3, 1.28), face(1515), 56, 7.1)])
MP = V((0.72, M350 + 0.45, 0.05))
shot(1523, 1650, [(1523, (2.7, M350 - 0.9, 1.0), MP, 40, 8), (1541, (2.5, M350 - 0.7, 0.82), MP, 45, 8), (1577, (2.6, M350 - 0.45, 0.72), MP, 48, 8),
                  (1613, (2.4, M350 - 0.6, 0.78), MP, 50, 8), (1650, (2.5, M350 - 0.5, 0.72), MP, 50, 8)])
# the row of glowing marks (hard reframe: never swing the lens through A)
shot(1651, 1704, [(1651, (2.45, M350 - 1.4, 1.5), (1.0, M350 + 10, 0.0), 34, 8), (1704, (2.6, M350 - 1.9, 2.0), (1.0, M350 + 28, 0.0), 32, 8)])
PH = V((cx, cy, zt))
shot(1705, 1859, [(1705, (4.4, RY + 0.85, 1.3), face(1705) - V((0, 0, 0.12)), 40, 7.1), (1760, (4.15, RY + 0.65, 1.42), face(1760) - V((0, 0, 0.05)), 50, 7.1),
                  (1805, (3.95, RY + 0.5, 1.62), face(1805), 58, 7.1), (1859, (3.9, RY + 0.3, 1.55), face(1859), 68, 7.1)])   # story order: MAIN ('the unit became famous'); the phone waits for 'google' (f1847)
shot(1860, 1974, [(1860, (3.1, RY + 0.85, 1.8), PH, 58, 10), (1915, (3.15, RY + 0.64, 1.67), PH, 70, 11), (1974, (3.2, RY + 0.5, 1.56), PH, 84, 11)])   # steady push onto the screen
shot(1975, 2016, [(1975, (3.92, RY - 0.2, 1.56), face(1975), 60, 7.1), (2016, (3.95, RY - 0.1, 1.5), face(2016), 60, 7.1)])
shot(2017, 2026, [(2017, PH + V((-0.09, 0.0, 0.22)), PH + V((0.01, 0, 0)), 50, 8), (2026, PH + V((-0.05, 0.0, 0.075)), PH + V((0.01, 0, 0)), 50, 8)])   # the screen fills the frame (never vertical)
shot(2027, 2199, [(2027, JH + V((0.80, -0.62, 0.55)), JH + V((0.10, 0.28, 0.25)), 40, 5.6), (2062, JH + V((0.95, -0.85, 0.75)), JH + V((0.05, 0.25, 0.25)), 34, 6.3),
                  (2104, JH + V((1.7, -1.9, 1.3)), JH + V((0.0, 1.5, 0.1)), 28, 8), (2150, JH + V((1.6, -2.8, 2.4)), JH + V((0.0, 4.5, -0.3)), 26, 11),
                  (2199, JH + V((1.5, -3.8, 3.2)), JH + V((0.0, 7.0, -0.5)), 26, 11)])   # director audit v206: phone in his hand -> the journey ahead in Smoots
shot(2200, 2255, [(2200, (3.95, RY + 0.42, 1.6), face(2205), 52, 7.1), (2225, (3.9, RY + 0.3, 1.56), face(2225), 58, 7.1),   # out of the map: hard reframe to his face (never through his torso)

                  (2255, (3.95, RY + 0.2, 1.45), face(2254) + V((0, 0, 0.12)), 50, 7.1)])
B_ = BASE
shot(2256, 2402, [(2256, B_ + V((2.8, -0.4, 1.05)), B_ + V((0, 0, 1.0)), 35, 7.1), (2290, B_ + V((3.0, -0.7, 1.1)), B_ + V((0, 0, 1.0)), 35, 7.1),   # story order: no tower-alone shot before the VO names it (2345, B_ + V((3.2, -1.3, 1.15)), B_ + V((0, -0.4, 1.0)), 35, 7.1),
                  (2357, B_ + V((3.7, -1.6, 1.75)), B_ + V((0, 0, 2.4)), 30, 8), (2402, B_ + V((4.4, -2.2, 3.65)), B_ + V((0, 0, 5.5)), 28, 8)])
def stack_top(f):
    n = max(4, min(N_ST, 4 + round((N_ST - 5) * (f - F_RISE0) / (F_RISE1 - F_RISE0))))
    return BASE.z + n * SMOOT
k18 = []
for f in range(2403, 2565, 18):
    u = (f - 2403) / 161; top = stack_top(f)
    ang = math.radians(-30 + 80 * u); dist = 4.5 + 50 * math.sin(math.pi * (f - 2470) / 60) if 2470 < f < 2530 else 4.5
    k18.append((f, V((BASE.x + dist * math.cos(ang), BASE.y - dist * math.sin(ang), top - 1.5)), V((BASE.x, BASE.y, top - 0.5)), 30, 11))
k18.append((2564, V((BASE.x + 8.0, BASE.y - 4.0, BASE.z + N_ST * SMOOT - 0.5)), V((BASE.x, BASE.y, BASE.z + N_ST * SMOOT + 0.4)), 35, 11))
shot(2403, 2564, k18)
LEGTOP = V((BASE.x, BASE.y, BASE.z + N_ST * SMOOT + 0.8))
dirx = (V((BASE.x, BASE.y, 0)) - V((TPv.x, TPv.y, 0))).normalized()
side = V((-dirx.y, dirx.x, 0))
shot(2565, 2700, [(2565, LEGTOP + V((6.0, -4.0, -0.5)), LEGTOP, 40, 11), (2600, LEGTOP + dirx * 9 + side * 3 + V((0, 0, 0.3)), LEGTOP, 35, 11),
                  (2617, LEGTOP + dirx * 14 + side * 0.8 + V((0, 0, 0.0)), SPIRE, 30, 16), (2664, LEGTOP + dirx * 60 + side * 20 + V((0, 0, -6)), (LEGTOP + SPIRE) / 2, 26, 16),
                  (2700, LEGTOP + dirx * 80 + side * 30 + V((0, 0, -10)), (LEGTOP + SPIRE) / 2 - V((0, 0, 20)), 24, 16)])
SL = V((SIDE.x + 0.4, SIDE.y - 0.3, ZB + 0.03))
shot(2701, 2820, [(2701, SIDE + V((3.4, -0.75, 0.4)), face(2716), 40, 7.1), (2740, SIDE + V((2.2, -0.3, 0.05)), face(2740), 50, 7.1),
                  (2785, SIDE + V((2.3, -0.2, -0.5)), face(2785) + V((0, 0, 0.30)), 26, 7.1), (2820, SIDE + V((1.95, -0.1, -0.55)), face(2815) + V((0, 0, 0.32)), 24, 7.1)])   # proud low push-in
SHOTS.sort(key=lambda s_: s_[0])
# solve: PCHIP inside each shot; whip = 5 frames of fast extra pan at the end of a shot and 5 at the start of the next
WHIP = 5
CAMK = {}
for si, (f0, f1, ks) in enumerate(SHOTS):
    ks = sorted(ks, key=lambda k_: k_[0])
    fr = [k_[0] for k_ in ks]
    if len(fr) == 1:
        fr = [fr[0], f1]; ks = ks + [(f1,) + tuple(ks[0][1:])]
    fl = [pchip(fr, [V(k_[1])[i] for k_ in ks]) for i in range(3)]
    ft = [pchip(fr, [V(k_[2])[i] for k_ in ks]) for i in range(3)]
    fL = pchip(fr, [k_[3] for k_ in ks]); fF = pchip(fr, [k_[4] for k_ in ks])
    whip_in = si > 0 and (f0 - 1) not in NOWHIP; whip_out = si < len(SHOTS) - 1 and f1 not in NOWHIP   # f1804: the whip-out swung through his dark shirt (black frame)
    for f in range(f0, f1 + 1):
        loc = V([c(f) for c in fl]); tgt = V([c(f) for c in ft])
        d = tgt - loc; dist = d.length
        yaw_extra = 0.0
        if whip_out and f > f1 - WHIP: yaw_extra = math.radians(28) * ((f - (f1 - WHIP)) / WHIP) ** 2
        if whip_in and f < f0 + WHIP: yaw_extra = -math.radians(28) * (1 - (f - f0) / WHIP) ** 2
        if yaw_extra:
            d = Matrix.Rotation(yaw_extra, 3, 'Z') @ d
        CAMK[f] = (loc, loc + d, fL(f), fF(f), dist)
prev = None
for f in range(1, FEND + 1):
    loc, tgt, lens, fs, dist = CAMK[f]
    q = (tgt - loc).to_track_quat('-Z', 'Y')   # quaternion keys: an Euler key can flip to its twin solution (f377.5 spun the lens)
    if prev is not None and prev.dot(q) < 0: q.negate()
    prev = q
    cam.rotation_mode = 'QUATERNION'; cam.location = loc; cam.rotation_quaternion = q; camd.lens = lens
    camd.dof.aperture_fstop = fs; camd.dof.focus_distance = max(0.2, dist)
    cam.keyframe_insert('location', frame=f); cam.keyframe_insert('rotation_quaternion', frame=f)
    camd.keyframe_insert('lens', frame=f); camd.dof.keyframe_insert('aperture_fstop', frame=f); camd.dof.keyframe_insert('focus_distance', frame=f)
# constant interpolation on the last frame of every shot (motion blur never straddles a jump), linear elsewhere
jump_frames = set(s_[1] for s_ in SHOTS)
for idb in (cam, camd):
    for fc in iter_fcurves(idb.animation_data.action):
        for k_ in fc.keyframe_points:
            k_.interpolation = 'CONSTANT' if int(round(k_.co.x)) in jump_frames else 'LINEAR'
# soft fill light on the camera side, only for the three river-side face shots (his face is otherwise against the sun)
fl = bpy.data.lights.new('FaceFill', 'AREA'); fl.size = 0.6; fl.color = (1.0, 0.94, 0.88)
flo = bpy.data.objects.new('FaceFill', fl); sc.collection.objects.link(flo); flo.parent = cam; flo.location = (0.25, 0.15, 0.0)
for f, e in ((1, 0.0), (1704, 0.0), (1705, 4.0), (1859, 4.0), (1860, 0.0), (1974, 0.0), (1975, 4.0), (2016, 4.0), (2017, 0.0),
             (2199, 0.0), (2200, 4.0), (2255, 4.0), (2256, 0.0)):
    fl.energy = e; fl.keyframe_insert('energy', frame=f)
for fc in iter_fcurves(fl.animation_data.action):
    for k_ in fc.keyframe_points: k_.interpolation = 'CONSTANT'
# HUD: parented to the camera, placed at 0.85 x the focus distance (inside the DOF), scale so 1 unit = half the image height
HUD.parent = cam
for f in range(1, FEND + 1):
    loc, tgt, lens, fs, dist = CAMK[f]
    d = max(0.15, 0.6 * dist); s_ = d * 18.0 / lens
    HUD.location = (0, 0, -d); HUD.scale = (s_, s_, s_)
    HUD.keyframe_insert('location', frame=f); HUD.keyframe_insert('scale', frame=f)
for fc in iter_fcurves(HUD.animation_data.action):
    for k_ in fc.keyframe_points: k_.interpolation = 'CONSTANT' if int(round(k_.co.x)) in jump_frames else 'LINEAR'
sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5; sc.render.motion_blur_position = 'START'
# S18: the camera rides 443 m up in 2.7 s: a near-closed shutter keeps the stacked copies sharp (no vertical streak)
for f, v in ((1, 0.5), (936, 0.5), (937, 0.08), (962, 0.08), (963, 0.5), (2402, 0.5), (2403, 0.04), (2564, 0.04), (2565, 0.5)):   # + S09 face whips
    sc.render.motion_blur_shutter = v; sc.render.keyframe_insert('motion_blur_shutter', frame=f)
if sc.animation_data and sc.animation_data.action:
    for fc in iter_fcurves(sc.animation_data.action):
        if 'motion_blur_shutter' in fc.data_path:
            for k_ in fc.keyframe_points: k_.interpolation = 'CONSTANT'
json.dump({'shots': [(a, b) for a, b, _ in SHOTS]}, open(os.path.join(os.path.dirname(os.path.abspath(OUT)), 'shots.json'), 'w'))
sc.frame_set(1)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('FILM_SAVED', OUT, flush=True)
