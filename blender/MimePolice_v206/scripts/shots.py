# exec'd from film.py: performance of every actor, cars, props, cap rain, chart bars. Then devices.py.
# World: main street along X; taxi lane y=-2 (+X traffic), north lane y=+2 (-X traffic); zebra bars at x -1.5..1.5;
# north sidewalk y 4.1..7.5 (city hall balcony at x=-9, z=4.25); MAIN's corner (3.2, 5.3) by the fruit stall.
V = Vector
F = lambda t: 1 + round(t * 60)
BALC = 4.25
for a in ACT.values():
    a.stance(1, *PARK, 0)

def park(a, f): a.stance(f, *PARK, 0)
def hide_ranges(a, ranges):
    """meshes visible only inside the given frame ranges (also keeps hidden actors out of the BVH)."""
    for o in a.meshes + [c for c in a.rig.children if c not in a.meshes]:
        show_ranges(o, ranges)

# ================================================================== cars
# taxi: S1-S3 stopped at the zebra (lane y=-2), pulls off f292; S8 brakes in front of MAIN; stays to S11; S12 speeds
# in the north lane (heading -X) and slows; S13 waits at the north stop line.
TX0 = -5.4
car_keys(TAXI, [(1, TX0, -2.0, 0, 'CONSTANT'), (291, TX0, -2.0, 0, 'BEZIER'), (373, 26.0, -2.0, 0, 'CONSTANT'),
                (1296, -30.0, -2.0, 0, 'BEZIER'), (1352, -4.2, -2.0, 0, 'CONSTANT'),
                (2015, -4.2, -2.0, 0, 'CONSTANT'), (2016, 70.0, 2.0, 180, 'CONSTANT'), (2189, 24.0, 2.0, 180, 'LINEAR'), (2200, 24.0, 2.0, 180, 'LINEAR'), (2290, 0.0, 2.0, 180, 'BEZIER'), (2376, -9.0, 2.0, 180, 'CONSTANT'),
                (2377, 5.0, 2.0, 180, 'CONSTANT'), (FEND, 5.0, 2.0, 180, 'CONSTANT')], wheels=TAXI_W)
show_ranges(TAXI, [(1, 373), (1296, FEND)])
for o in list(TAXI.children): show_ranges(o, [(1, 373), (1296, FEND)])
# beetle (S10): north lane heading -X, brakes hard for the jaywalker at f1580
BEETLE.rotation_mode = 'XYZ'
car_keys(BEETLE, [(1540, 9.0, 2.0, 180, 'BEZIER'), (1580, -4.3, 2.0, 180, 'BEZIER'), (1600, -4.8, 2.0, 180, 'BEZIER'), (1681, -4.8, 2.0, 180, 'CONSTANT')], wheels=BEETLE_W)
for o in list(BEETLE.children): show_ranges(o, [(1540, 1681)])
show_ranges(BEETLE, [(1540, 1681)])
BMW.location = (-17.5, -3.05, 0.0); BMW.rotation_euler = (0, 0, 0)
# v205 PHYSICAL LOGIC: the beetle drives with a visible driver (EX1: the base body in a green shirt), seated on the
# front-left seat (beetle local: front = -Y, driver side = +X, bench top z 0.54, backrest face y 0.0, roof 1.44)
BD = EX1
BD.root.parent = BEETLE
for s_ in ('R', 'L'):
    BD.T[s_][0].parent = BEETLE; BD.T[s_][1].parent = BEETLE
# the same seat set-up as the taxi driver (0 crossings in that cabin): seat, scale, legs, wheel
BD.STANCES = []; BD.stance(1, 0.37, 0.40, 0, z=0.441)
BD.legs(1, 'sit'); BD.body(1, 4, 0, 0)
BD.LEGS[1].update({'LeftUpLeg': (80, 0, 0), 'RightUpLeg': (80, 0, 0), 'LeftLeg': (-66, 0, 0), 'RightLeg': (-66, 0, 0),
                   'LeftFoot': (-25, 0, 0), 'RightFoot': (-25, 0, 0)})
BD.root.scale = (0.78, 0.78, 0.78)
for side_ in ('L', 'R'):
    sg_ = 1 if side_ == 'L' else -1
    BD.hand(side_, 1, V((0.56, 0.33, 1.03)) + V((0.02, sg_ * 0.15, 0.03)), (0.25, 0, 1), (1, -sg_ * 0.3, 0), pk='low'); BD.grip(1, side_, 'fist')
BD.body(1570, 4, 0, 0); BD.body(1580, 12, 6, 0); BD.body(1600, 4, 0, 0)       # thrown forward on the brake
BD.fb(1, 'neutral', 4); BD.fb(1576, 'shock_peak', 6); BD.fb(1600, 'angry_s', 8); BD.blink(1550, 1620)
hide_ranges(EX1, [(1530, 1690)])

# ================================================================== YOUNG: the taxi driver, sits in the taxi (carrier = taxi)
YOUNG.root.parent = TAXI
for s in ('R', 'L'):
    YOUNG.T[s][0].parent = TAXI; YOUNG.T[s][1].parent = TAXI
SEAT = (0.37, 0.40)
YOUNG.STANCES = []; YOUNG.stance(1, SEAT[0], SEAT[1], 0, z=0.441)
YOUNG.legs(1, 'sit'); YOUNG.body(1, 4, 0, 0)
# car seat: thighs on the cushion, shins slanted forward to the pedals (feet stay on the cab floor, never under the car)
YOUNG.LEGS[1].update({'LeftUpLeg': (80, 0, 0), 'RightUpLeg': (80, 0, 0), 'LeftLeg': (-66, 0, 0), 'RightLeg': (-66, 0, 0),
                      'LeftFoot': (-25, 0, 0), 'RightFoot': (-25, 0, 0)})
# the stand-in body is too tall for this cab (head through the roof): scale 0.78 about the root -> head clears the headliner
YOUNG.root.scale = (0.78, 0.78, 0.78)
WHEEL_C = V((0.56, 0.33, 1.03))       # wheel raised 5 cm in film.py
def y_wheel(side, f):
    sg = 1 if side == 'L' else -1
    YOUNG.hand(side, f, WHEEL_C + V((0.02, sg * 0.15, 0.03)), (0.25, 0, 1), (1, -sg * 0.3, 0), pk='low')
# S1: left hand out of the window with the note (pinch), right on the wheel
for f in (1, 60, 118): y_wheel('R', f)
YOUNG.grip(1, 'R', 'fist')
YOUNG.hand('L', 1, V((0.34, 1.02, 1.16)), (0.15, 1, 0.05), (0, 0, -1), pk='out'); YOUNG.grip(1, 'L', 'pinch')
YOUNG.hand('L', 70, V((0.36, 1.10, 1.17)), (0.15, 1, 0.05), (0, 0, -1), pk='out')
YOUNG.hand('L', 140, V((0.36, 1.10, 1.17)), (0.15, 1, 0.05), (0, 0, -1), pk='out'); YOUNG.grip(140, 'L', 'pinch')
YOUNG.hand('L', 160, V((0.30, 0.80, 1.05)), (0.3, 1, 0.1), (0, 0, -1), pk='out'); YOUNG.grip(160, 'L', 'relaxed')
YOUNG.hand('L', 200, V((0.40, 0.52, 0.95)), (0.5, 0.5, 0.2), (0, 0, -1), pk='low')
y_wheel('L', 250)
YOUNG.body(60, 6, 0, 40, 0, 10); YOUNG.body(150, 6, 2, 45, 0, 12); YOUNG.body(247, 5, 0, 55, 2, 10); YOUNG.body(280, 5, -2, 50, -2, 8); YOUNG.body(330, 4, 0, 10)
YOUNG.fb(1, 'sly', 6); YOUNG.fb(90, 'smirk', 8); YOUNG.fb(255, 'smirk', 8); YOUNG.fb(268, 'wink_smile', 6); YOUNG.fb(300, 'smile', 8)
YOUNG.blink(52, 150, 290)
# S8-S9: brakes, then road rage on the horn (palm on the wheel centre), S11 laughs, S12 mortified
y_wheel('R', 1296); y_wheel('L', 1296)
YOUNG.body(1296, 4, 0, 0); YOUNG.body(1350, 12, 6, 0)              # thrown forward on the brake
YOUNG.fb(1330, 'shock_peak', 6); YOUNG.fb(1356, 'angry_s', 8); YOUNG.blink(1366)
for f in (1390, 1404, 1418, 1432):                                   # slaps the horn
    YOUNG.hand('R', f, WHEEL_C + V((0.0, 0.0, 0.05)), (0.3, 0, 1), (1, 0, -0.2), pk='low'); YOUNG.grip(f, 'R', 'flat')
    YOUNG.hand('R', f + 7, WHEEL_C + V((-0.08, -0.03, 0.14)), (0.3, 0, 1), (1, 0, -0.2), pk='low')
YOUNG.body(1390, 10, -4, 15, 0); YOUNG.body(1420, 14, -6, 20, 3); YOUNG.body(1460, 8, 0, 10)
YOUNG.fb(1396, 'angry_peak', 6); YOUNG.fb(1424, 'shout', 6); YOUNG.fb(1446, 'angry_s', 8); YOUNG.blink(1440, 1490)
y_wheel('R', 1460); YOUNG.grip(1460, 'R', 'fist')
YOUNG.fb(1900, 'laugh', 8); YOUNG.fb(1935, 'laugh', 6); YOUNG.fb(1970, 'smile', 8); YOUNG.body(1900, 8, -6, 60, 4); YOUNG.body(1960, 6, 4, 55, -3); YOUNG.blink(1950)
YOUNG.hand('L', 1880, V((0.42, 0.80, 1.12)), (1, 0.1, 0), (0, 1, -0.3), pk='out')   # arm out over the sill, never through the door
YOUNG.hand('L', 1897, V((0.40, 0.98, 1.10)), (1, 0.1, 0), (0, 1, -0.3), pk='out')
YOUNG.hand('L', 1925, V((0.40, 0.93, 1.02)), (1, 0.1, 0), (0, 1, -0.3), pk='out'); YOUNG.grip(1925, 'L', 'flat')    # slaps the door sill
YOUNG.hand('L', 1932, V((0.40, 0.95, 1.06)), (1, 0.1, 0), (0, 1, -0.3), pk='out'); y_wheel('L', 2010)
y_wheel('R', 2190); y_wheel('L', 2190)
YOUNG.fb(2200, 'smirk', 8); YOUNG.fb(2240, 'greedy_peak', 8); YOUNG.fb(2300, 'mortified_peak', 6); YOUNG.fb(2345, 'sheepish', 10)
YOUNG.body(2200, 10, 0, 0); YOUNG.body(2300, 6, -10, 55, 0); YOUNG.body(2340, 2, 6, 45, 0)  # sinks a little in the seat
YOUNG.blink(2252, 2350)
y_wheel('R', 2377); y_wheel('L', 2377); YOUNG.fb(2380, 'warm', 10); YOUNG.blink(2430, 2600); YOUNG.body(2377, 4, 0, 10)
hide_ranges(YOUNG, [(1, 373), (1296, FEND)])

# ================================================================== SECOND: the corrupt cop
COPW = (TX0 + 0.35, -0.45)               # at the driver window
SECOND.stance(1, COPW[0], COPW[1], -90); SECOND.legs(1, 'lean'); SECOND.body(1, 18, 6, 0, 0)
SECOND.rest('L', 1); SECOND.rest('R', 1)
# right hand rises palm-up under the window (f30), takes the note (f140), fist, tucks it into the shirt pocket (f205-235)
SECOND.hand('R', 30, V((TX0 + 0.36, -0.98, 0.99)), (0.15, -1, 0.1), (0, 0, 1), pk='low'); SECOND.grip(30, 'R', 'cup')
SECOND.hand('R', 120, V((TX0 + 0.36, -1.00, 1.02)), (0.15, -1, 0.1), (0, 0, 1), pk='low')
SECOND.hand('R', 138, V((TX0 + 0.36, -1.02, 1.07)), (0.15, -1, 0.1), (0, 0, 1), pk='low'); SECOND.grip(138, 'R', 'cup'); SECOND.grip(146, 'R', 'fist')
SECOND.hand('R', 165, V((TX0 + 0.30, -0.80, 1.18)), (0.2, -1, 0.3), (0.3, 0, 1), pk='low')
SECOND.hand('R', 205, SECOND.W(205, 0.30, -0.26, 1.12), SECOND.WD(205, (0.2, -0.1, -1)), SECOND.WD(205, (0, 1, 0)), pk='low')
SECOND.hand('R', 232, SECOND.W(232, 0.06, -0.25, 0.96), SECOND.WD(232, (0.1, -0.1, -1)), SECOND.WD(232, (0, 1, 0)), pk='low')    # into his right trouser pocket (outside the hip)
SECOND.rest('R', 252)
SECOND.body(120, 20, 6, 0); SECOND.body(165, 8, -4, 10, 4); SECOND.body(185, 8, -2, -18); SECOND.body(195, 8, -2, 18); SECOND.body(215, 6, 4, 0)
SECOND.fb(1, 'sly', 6); SECOND.fb(90, 'sly', 8); SECOND.fb(150, 'smile', 8); SECOND.fb(160, 'greedy_peak', 8); SECOND.fb(190, 'sly', 6); SECOND.fb(220, 'smirk', 8)
SECOND.blink(105, 200)
# S3 BG: waves the taxi on
SECOND.stance(252, TX0 - 0.7, -0.15, -90); SECOND.legs(252, 'stand'); SECOND.body(252, 2, 0, 0)
SECOND.hand('R', 276, SECOND.W(276, 0.35, -0.35, 1.25), SECOND.WD(276, (0.6, 0.6, 0.6)), SECOND.WD(276, (0, 1, 0)), pk='low'); SECOND.grip(276, 'R', 'flat')
SECOND.hand('R', 290, SECOND.W(290, 0.15, -0.55, 1.20), SECOND.WD(290, (0.2, 0.6, 0.7)), SECOND.WD(290, (0.4, 1, 0)), pk='low')
SECOND.rest('R', 320)
# S4a: by the parked BMW, fanning a second bribe (3 notes) in both hands; S5b on the zebra: shock, cap fling
SECOND.stance(374, -17.2, -1.55, -95); SECOND.legs(374, 'stand'); SECOND.body(374, 10, 14, 0)
SECOND.hand('R', 374, SECOND.W(374, 0.38, -0.12, 1.12), SECOND.WD(374, (0.2, 0.4, 0.9)), SECOND.WD(374, (-1, 0, 0)), pk='low'); SECOND.grip(374, 'R', 'pinch')
SECOND.hand('L', 374, SECOND.W(374, 0.36, 0.14, 1.08), SECOND.WD(374, (0.2, -0.3, 0.9)), SECOND.WD(374, (-1, 0, 0)), pk='low'); SECOND.grip(374, 'L', 'cup')
SECOND.hand('R', 420, SECOND.W(420, 0.38, -0.06, 1.14), SECOND.WD(420, (0.2, 0.6, 0.8)), SECOND.WD(420, (-1, 0, 0)), pk='low')
SECOND.fb(374, 'greedy_peak', 8); SECOND.fb(410, 'sly', 8); SECOND.blink(430)
SECOND.hand('R', 560, SECOND.W(560, 0.40, -0.04, 1.16), SECOND.WD(560, (0.2, 0.5, 0.85)), SECOND.WD(560, (-1, 0, 0)), pk='low')
SECOND.fb(560, 'greedy_peak', 8)
SECOND.rest('R', 612); SECOND.rest('L', 612)
SECOND.stance(693, -0.8, -1.0, 105); SECOND.legs(693, 'stand'); SECOND.body(693, 0, 0, 0)
SECOND.fb(693, 'smirk', 8); SECOND.fb(733, 'jaw_drop', 6); SECOND.fb(760, 'angry_s', 6); SECOND.fb(790, 'angry_peak', 8); SECOND.blink(752)
SECOND.body(733, -6, -8, 0); SECOND.body(760, 6, 4, 0, 0)
# right hand up to the cap brim (f765), the cap leaves on the fling (f786), arm follows through upward, comes down
SECOND.hand('R', 748, SECOND.W(748, 0.22, -0.32, 1.25), SECOND.WD(748, (0, 0.2, 1)), SECOND.WD(748, (-1, 0, 0)), pk='low')
SECOND.hand('R', 768, SECOND.W(768, 0.16, -0.10, 1.86), SECOND.WD(768, (0.3, 0.3, 1)), SECOND.WD(768, (0, 1, 0)), pk='out'); SECOND.grip(768, 'R', 'fist')
SECOND.hand('R', 778, SECOND.W(778, -0.05, -0.16, 1.80), SECOND.WD(778, (0.1, 0.2, 1)), SECOND.WD(778, (0, 1, 0)), pk='out')
SECOND.hand('R', 788, SECOND.W(788, 0.30, -0.22, 2.02), SECOND.WD(788, (0.5, 0.1, 1)), SECOND.WD(788, (0, 1, 0)), pk='out'); SECOND.grip(788, 'R', 'flat')
SECOND.hand('R', 812, SECOND.W(812, 0.35, -0.32, 1.30), SECOND.WD(812, (0.6, 0, 0.6)), SECOND.WD(812, (0, 1, 0)), pk='low')
SECOND.rest('R', 840)
SECOND.body(778, -6, -12, 0); SECOND.body(790, 4, -18, 0); SECOND.body(830, 0, -10, -10)
park(SECOND, 919)
hide_ranges(SECOND, [(1, 930)])

# ================================================================== OLDER: the mayor (balcony; S12 at the plaza table)
MB_BALC = (-9.0, 7.0)
# v206: the mayor's scenes (f374-1092) play in his office (desk, window, flags), built away from the street at x=-120;
# his cameras are keyed relative to his head, so they follow. He is back on the balcony at f1093 ("he hired mimes").
MB = (-120.0, 7.0); BALC_B = BALC; BALC = 0.0
def _box(name, size, loc, mat, rot=0.0):
    bm_ = bmesh.new(); bmesh.ops.create_cube(bm_, size=1); bmesh.ops.scale(bm_, vec=size, verts=bm_.verts)
    me_ = bpy.data.meshes.new(name); bm_.to_mesh(me_); bm_.free(); me_.materials.append(mat)
    o_ = OB.new(name, me_); C_PROPS.objects.link(o_); o_.location = loc; o_.rotation_euler = (0, 0, rot); return o_
M_OFW = mat_basic('OfficeWall', '#C9B48A', 0.75); M_OFP = mat_basic('OfficePanel', '#5A3A22', 0.45, coat=0.3)
M_OFF = mat_basic('OfficeFloor', '#6B4428', 0.4, coat=0.4); M_OFD = mat_basic('OfficeDesk', '#4A2C18', 0.35, coat=0.5)
M_OFC = mat_basic('OfficeCeil', '#EFE6D6', 0.8); M_GOLD = mat_basic('OfficeGold', '#D8A93A', 0.3, metal=1.0)
M_SKY = emit_mat('OfficeSky', '#BFE3F2', 2.2); M_FLG1 = mat_basic('FlagCity', '#C8202E', 0.7); M_FLG2 = mat_basic('FlagCity2', '#F2C230', 0.7)
M_PAPER = mat_basic('OfficePaper', '#F4F1E8', 0.8); M_LEATH = mat_basic('OfficeLeather', '#2B1A12', 0.5)
OX, OY = MB
_box('OfficeFloor', (7.0, 6.0, 0.05), (OX, OY - 1.0, -0.025), M_OFF)
_box('OfficeCeil', (7.0, 6.0, 0.05), (OX, OY - 1.0, 3.3), M_OFC)
_box('OfficeBackWall', (7.0, 0.12, 3.3), (OX, OY + 1.45, 1.65), M_OFW)
_box('OfficeWainscot', (7.0, 0.05, 1.05), (OX, OY + 1.37, 0.525), M_OFP)
for sx in (-1, 1):
    _box(f'OfficeSideWall{sx}', (0.12, 6.0, 3.3), (OX + sx * 3.5, OY - 1.0, 1.65), M_OFW)
    _box(f'OfficeSideWainscot{sx}', (0.05, 6.0, 1.05), (OX + sx * 3.42, OY - 1.0, 0.525), M_OFP)
# window behind him (frame + glazing bars + bright sky), slightly to his left so his head reads against the wall
for nm, sz, lc in (('OfficeWinTop', (1.5, 0.14, 0.1), (OX + 0.95, OY + 1.36, 2.65)), ('OfficeWinBot', (1.5, 0.14, 0.1), (OX + 0.95, OY + 1.36, 1.05)),
                   ('OfficeWinL', (0.1, 0.14, 1.7), (OX + 0.25, OY + 1.36, 1.85)), ('OfficeWinR', (0.1, 0.14, 1.7), (OX + 1.65, OY + 1.36, 1.85)),
                   ('OfficeWinMid', (0.05, 0.14, 1.6), (OX + 0.95, OY + 1.36, 1.85)), ('OfficeWinX', (1.4, 0.14, 0.05), (OX + 0.95, OY + 1.36, 1.95))):
    _box(nm, sz, lc, M_OFD)
_box('OfficeWinSky', (1.4, 0.02, 1.5), (OX + 0.95, OY + 1.385, 1.85), M_SKY)
# two flags on gold poles either side behind him
for sx, mf in ((-1, M_FLG1), (1, M_FLG2)):
    px = OX + sx * 1.6
    pole = _box(f'OfficeFlagPole{sx}', (0.04, 0.04, 2.5), (px, OY + 1.05, 1.25), M_GOLD)
    _box(f'OfficeFlagTop{sx}', (0.09, 0.09, 0.09), (px, OY + 1.05, 2.55), M_GOLD)
    fl = _box(f'OfficeFlag{sx}', (0.62, 0.02, 0.95), (px + sx * 0.0, OY + 1.0, 1.95), mf)
    _box(f'OfficeFlagBand{sx}', (0.62, 0.025, 0.25), (px, OY + 0.99, 1.95), M_FLG2 if mf is M_FLG1 else M_FLG1)
# standing desk in front of him: top at the old rail height (his hands rest on it), papers, a lamp, a leather pad
_box('OfficeDeskTop', (1.9, 0.75, 0.06), (OX, OY - 0.80, BALC + 0.99), M_OFD)
_box('OfficeDeskFront', (1.9, 0.05, 0.95), (OX, OY - 1.15, BALC + 0.48), M_OFD)
for sx in (-1, 1): _box(f'OfficeDeskSide{sx}', (0.05, 0.75, 0.95), (OX + sx * 0.93, OY - 0.80, BALC + 0.48), M_OFD)
_box('OfficeDeskPad', (0.7, 0.45, 0.01), (OX, OY - 0.85, BALC + 1.025), M_LEATH)
for k in range(3): _box(f'OfficePaper{k}', (0.21, 0.30, 0.004), (OX - 0.55 + k * 0.05, OY - 0.80 - k * 0.03, BALC + 1.026 + k * 0.004), M_PAPER, rot=0.15 * k)
_box('OfficeLampBase', (0.12, 0.12, 0.03), (OX + 0.70, OY - 0.70, BALC + 1.035), M_GOLD)
_box('OfficeLampStem', (0.02, 0.02, 0.35), (OX + 0.70, OY - 0.70, BALC + 1.2), M_GOLD)
_box('OfficeLampShade', (0.22, 0.14, 0.10), (OX + 0.70, OY - 0.78, BALC + 1.38), mat_basic('OfficeLampGreen', '#1F5A3A', 0.4, emit=0.6, emit_col='#FFE7B0'))
for nm, en, lc, sz in (('OfficeKey', 220.0, (OX - 0.9, OY - 2.6, 2.9), 2.0), ('OfficeFillWin', 120.0, (OX + 0.95, OY + 1.2, 1.9), 1.4)):
    ld = bpy.data.lights.new(nm, 'AREA'); ld.energy = en; ld.size = sz; ld.color = (1.0, 0.92, 0.80) if nm == 'OfficeKey' else (0.85, 0.93, 1.0)
    lo = OB.new(nm, ld); C_PROPS.objects.link(lo); lo.location = lc
    lo.rotation_euler = ((V((OX, OY, 1.5)) - V(lc)).to_track_quat('-Z', 'Y').to_euler())
OLDER.stance(374, MB[0], MB[1], -90, z=BALC); OLDER.legs(374, 'stand'); OLDER.body(374, 2, 0, 0)
OLDER.rest('L', 374); OLDER.rest('R', 374)
# hands on the balcony rail (rail top ~BALC+1.0, front edge y~6.15)
def rail_hands(f):
    for s, dx in (('R', -0.28), ('L', 0.28)):
        OLDER.hand(s, f, V((MB[0] + dx, 6.24, BALC + 1.04)), (0, -1, -0.2), (0, 0, -1), pk='low'); OLDER.grip(f, s, 'cup')
rail_hands(506); rail_hands(600)
OLDER.body(506, 6, 4, 0); OLDER.body(520, 6, 6, -6); OLDER.body(556, 6, 4, 14); OLDER.body(570, 6, 4, -14); OLDER.body(584, 6, 4, 10); OLDER.body(600, 4, 2, 0)
OLDER.fb(506, 'focus', 8); OLDER.fb(520, 'frown_s', 8); OLDER.fb(560, 'annoyed_s', 8); OLDER.fb(612, 'frown_s', 6); OLDER.fb(640, 'disgust_peak', 8)
OLDER.blink(600, 690)
# thumbs-down to the lens (right hand) f650-692
OLDER.rest('R', 640)
OLDER.hand('R', 650, OLDER.W(650, 0.42, -0.20, 1.40), OLDER.WD(650, (0.3, 0, -1)), OLDER.WD(650, (0, 1, 0)), pk='low'); OLDER.grip(650, 'R', 'thumb')
OLDER.hand('R', 692, OLDER.W(692, 0.44, -0.18, 1.36), OLDER.WD(692, (0.3, 0.1, -1)), OLDER.WD(692, (0, 1, 0)), pk='low')
OLDER.body(650, 8, 2, 0, -3); OLDER.body(692, 8, 4, 4, 2)
# S5a: point off right at "fired" (f727)
OLDER.hand('R', 712, OLDER.W(712, 0.30, -0.25, 1.30), OLDER.WD(712, (0.5, -0.5, 0)), OLDER.WD(712, (0, 0, -1)), pk='low')
OLDER.hand('R', 727, OLDER.W(727, 0.55, -0.40, 1.48), OLDER.WD(727, (0.6, -0.7, 0.1)), OLDER.WD(727, (0, 0, -1)), pk='out'); OLDER.grip(720, 'R', 'point')
OLDER.hand('R', 760, OLDER.W(760, 0.55, -0.42, 1.46), OLDER.WD(760, (0.6, -0.7, 0.1)), OLDER.WD(760, (0, 0, -1)), pk='out')
OLDER.fb(700, 'angry_s', 8); OLDER.fb(722, 'stern', 6); OLDER.body(712, 6, 0, -10); OLDER.body(727, 10, -2, -24, 0, -10); OLDER.blink(745)
OLDER.rest('R', 790); rail_hands(919)
# S6: frown -> eyes dart -> idea peak (index up f985) -> points down at the street f1021
OLDER.body(919, 4, 6, 0); OLDER.body(940, 4, 6, 12); OLDER.body(952, 4, 6, -10); OLDER.body(968, 2, 0, 0, 4); OLDER.body(1000, 2, 0, 0, -3)
OLDER.fb(919, 'frown_s', 8); OLDER.fb(940, 'focus', 6); OLDER.fb(962, 'neutral', 6); OLDER.fb(975, 'idea_peak', 6); OLDER.fb(1004, 'smile', 8); OLDER.blink(960, 1050)
OLDER.rest('L', 970)
OLDER.hand('L', 985, OLDER.W(985, 0.30, 0.20, 1.58), OLDER.WD(985, (0, 0, 1)), OLDER.WD(985, (1, 0, 0)), pk='low'); OLDER.grip(980, 'L', 'point')
OLDER.hand('L', 1005, OLDER.W(1005, 0.32, 0.20, 1.60), OLDER.WD(1005, (0, -0.05, 1)), OLDER.WD(1005, (1, 0, 0)), pk='low')
OLDER.hand('L', 1021, OLDER.W(1021, 0.50, 0.10, 1.28), OLDER.WD(1021, (0.8, -0.3, -0.6)), OLDER.WD(1021, (0, 0, -1)), pk='out')
OLDER.rest('L', 1060)
OLDER.body(1015, 2, -6, 6, 0); OLDER.body(1021, 2, -8, -16); OLDER.body(1060, 2, -8, -8); OLDER.body(1092, 2, -8, -8)      # v206: head up, his face stays visible
# S7: points at MAIN below (f1093-1101), then delighted
OLDER.stance(1093, MB_BALC[0], MB_BALC[1], -90, z=BALC_B)        # v206: back on the balcony
OLDER.hand('R', 1093, OLDER.W(1093, 0.50, -0.30, 1.30), OLDER.WD(1093, (0.7, -0.6, -0.5)), OLDER.WD(1093, (0, 0, -1)), pk='out')
OLDER.hand('R', 1101, OLDER.W(1101, 0.58, -0.40, 1.36), OLDER.WD(1101, (0.8, -0.6, -0.4)), OLDER.WD(1101, (0, 0, -1)), pk='out')
OLDER.body(1093, 12, 6, -22); OLDER.fb(1093, 'idea_peak', 6); OLDER.fb(1120, 'delight_peak', 8)
OLDER.rest('R', 1150)
BALC = BALC_B
# S12: at the table beside the open crate, open-arms "take one"
TBL = V((-3.4, 5.55, 0.15))
OLDER.stance(2016, TBL.x, 6.35, -90, z=0.15); OLDER.legs(2016, 'stand'); OLDER.body(2016, 4, 0, 0)
OLDER.rest('R', 2016); OLDER.rest('L', 2016)
for s, sg in (('R', -1), ('L', 1)):
    OLDER.hand(s, 2036, OLDER.W(2036, 0.30, sg * 0.30, 1.08), OLDER.WD(2036, (0.6, sg * 0.5, 0.3)), OLDER.WD(2036, (0, 0, 1)), pk='low'); OLDER.grip(2036, s, 'flat')
    OLDER.hand(s, 2050, OLDER.W(2050, 0.36, sg * 0.38, 1.14), OLDER.WD(2050, (0.5, sg * 0.8, 0.3)), OLDER.WD(2050, (0, 0, 1)), pk='out')
    OLDER.hand(s, 2066, OLDER.W(2066, 0.36, sg * 0.40, 1.12), OLDER.WD(2066, (0.5, sg * 0.8, 0.2)), OLDER.WD(2066, (0, 0, 1)), pk='out')
    OLDER.rest(s, 2100)
OLDER.fb(2016, 'warm', 8); OLDER.fb(2025, 'proud', 8); OLDER.fb(2060, 'smile', 8); OLDER.blink(2045); OLDER.body(2036, 6, -4, 8); OLDER.body(2066, 4, -6, -8)
park(OLDER, 2131)
hide_ranges(OLDER, [(374, 1195), (2016, 2130)])

# ================================================================== MAIN: the mime
MC = (4.1, 5.7)
yaw_to_taxi = math.degrees(math.atan2(-1.1 - MC[1], TX0 - MC[0]))
MAIN.stance(1, *PARK, 0)
MAIN.stance(247, MC[0], MC[1], yaw_to_taxi, z=0.15); MAIN.legs(247, 'stand'); MAIN.body(247, 2, 4, 0)
MAIN.rest('R', 247); MAIN.rest('L', 247)
MAIN.fb(299, 'neutral', 4); MAIN.fb(303, 'shock_peak', 6); MAIN.fb(326, 'eyeswide', 6); MAIN.fb(338, 'frown_s', 6); MAIN.fb(350, 'tsk', 6)
MAIN.body(303, -6, -8, 0); MAIN.body(330, 2, 2, 0, -4); MAIN.body(345, 4, 2, 0, 3); MAIN.body(360, 4, 2, 0, -3); MAIN.body(373, 4, 2, 0, 3)
MAIN.blink(320, 366)
# "tsk" finger wag: right index at shoulder height, apart from the body, 3 wags
for i, f in enumerate(range(345, 374, 7)):
    MAIN.hand_local('R', f, (0.36, -0.22 + (0.06 if i % 2 else -0.06), 1.52), (0.05 + (0.25 if i % 2 else -0.25), 0, 1), (1, 0, 0), pk='low')
MAIN.grip(345, 'R', 'point'); MAIN.rest('R', 340)
MAIN.hand_local('R', 380, (0.20, -0.25, 1.05), (0.3, 0, -1), (0, 1, 0), pk='low'); MAIN.rest('R', 395); MAIN.grip(395, 'R', 'relaxed')
# S4a: OTS witness (head turns follow the bribe); S5d: looks up at the cap rain
MAIN.stance(374, MC[0], MC[1], yaw_to_taxi - 25, z=0.15); MAIN.body(374, 2, 0, -10); MAIN.body(420, 2, 2, -14); MAIN.fb(380, 'frown_s', 8); MAIN.fb(420, 'annoyed_s', 8)
MAIN.stance(870, MC[0], MC[1], -110, z=0.15); MAIN.body(870, -4, -18, 0); MAIN.body(895, -4, -16, 10); MAIN.body(918, -3, -14, -8)
MAIN.fb(870, 'eyeswide', 6); MAIN.fb(880, 'shock_peak', 8); MAIN.fb(905, 'eyeswide', 6); MAIN.blink(905)
# S6c: invisible box (palms flat on the invisible wall, slide, other wall, beret tilt)
MAIN.stance(1021, MC[0] - 0.2, MC[1] - 0.2, -90, z=0.15); MAIN.legs(1021, 'standwide'); MAIN.body(1021, 2, 0, 0)
wall = [(1021, 0.0), (1036, 0.0), (1048, 0.12), (1060, 0.12), (1072, -0.10), (1092, -0.10)]
for f, dy in wall:
    MAIN.hand_local('R', f, (0.40, -0.20 + dy, 1.30), (0, 0, 1), (1, 0, 0), pk='low'); MAIN.grip(f, 'R', 'flat')
    MAIN.hand_local('L', f, (0.40, 0.22 + dy, 1.42 if f < 1060 else 1.30), (0, 0, 1), (1, 0, 0), pk='low'); MAIN.grip(f, 'L', 'flat')
MAIN.body(1036, 4, 0, 0, 0, 6); MAIN.body(1060, 4, 2, 8, 5, -6); MAIN.body(1080, 2, -2, -6, -4, 4)
MAIN.fb(1021, 'focus', 6); MAIN.fb(1040, 'eyeswide', 6); MAIN.fb(1060, 'sly', 6); MAIN.fb(1080, 'smile', 6); MAIN.blink(1052)
# S7: delight, two run steps to the kerb, leap + forward somersault, land on the intersection, ta-da
MAIN.rest('R', 1094); MAIN.rest('L', 1094)
MAIN.stance(1093, MC[0] - 0.2, MC[1] - 0.2, -100, z=0.15); MAIN.body(1093, -4, -10, 0)
MAIN.fb(1100, 'delight_peak', 6); MAIN.fb(1124, 'determined', 6); MAIN.blink(1112)
MAIN.walk(1116, 1128, (MC[0] - 0.2, MC[1] - 0.2), (3.6, 4.25), steps_per_s=3.0, stride=1.4)
# airborne: root travels in an arc (z keyed), hips rotate 360 about the lateral axis
JUMP = [(1129, 3.6, 4.25, 0.15), (1137, 3.25, 3.0, 1.15), (1145, 2.95, 1.9, 1.25), (1153, 2.75, 1.15, 0.55), (1158, 2.7, 0.95, 0.0)]
for f, x, y, z in JUMP: MAIN.stance(f, x, y, -100, z=z)
MAIN.legs(1129, 'lunge'); MAIN.legs(1135, 'tuck'); MAIN.legs(1150, 'tuck'); MAIN.legs(1156, 'crouch'); MAIN.legs(1166, 'standwide')
for f, a in ((1129, 0), (1133, 40), (1139, 140), (1145, 230), (1151, 320), (1156, 360)):
    MAIN.hips(f, a, 0, 0)
MAIN.hips(1157, 0, 0, 0)
MAIN.hand_local('R', 1135, (0.30, -0.27, 0.60), (1, 0, -0.3), (0, 1, 0), pk='front'); MAIN.hand_local('L', 1135, (0.30, 0.27, 0.60), (1, 0, -0.3), (0, -1, 0), pk='front')
MAIN.rest('R', 1153); MAIN.rest('L', 1153)
# ta-da: both arms up and wide, palms open, wink
for s, sg in (('R', -1), ('L', 1)):
    MAIN.hand_local(s, 1166, (0.20, sg * 0.70, 1.78), (0.1, sg * 0.5, 1), (1, 0, 0), pk='out'); MAIN.grip(1166, s, 'flat')
    MAIN.hand_local(s, 1192, (0.22, sg * 0.74, 1.80), (0.1, sg * 0.55, 1), (1, 0, 0), pk='out')
MAIN.fb(1160, 'delight_peak', 6); MAIN.fb(1178, 'wink_smile', 6); MAIN.body(1166, -6, -6, 0); MAIN.body(1192, -6, -4, 6)
MAIN.rest('R', 1215); MAIN.rest('L', 1215)
# S8: on the zebra in the taxi lane facing the oncoming traffic (-X): bow, statue, then the stop palm as the taxi brakes
MAIN.stance(1196, 0.4, -1.9, 180, z=0.0); MAIN.legs(1196, 'stand'); MAIN.body(1196, 0, 0, 0)
MAIN.body(1252, 0, 0, 0); MAIN.body(1268, 40, 10, 0); MAIN.body(1284, 40, 10, 0); MAIN.body(1298, 0, -4, 0)   # bow to the street
MAIN.hand_local('R', 1258, (0.18, -0.10, 1.05), (0.2, 0.6, -0.6), (-0.3, 0, -1), pk='low'); MAIN.hand_local('L', 1258, (0.10, 0.35, 0.95), (-0.2, 0.3, -1), (0, -1, 0), pk='low')
MAIN.rest('R', 1296); MAIN.rest('L', 1296)
MAIN.fb(1250, 'smile', 6); MAIN.fb(1285, 'proud', 6); MAIN.fb(1316, 'stern', 6); MAIN.blink(1300, 1362)
MAIN.hand_local('R', 1320, (0.50, -0.14, 1.52), (0, 0.1, 1), (1, 0, 0), pk='low'); MAIN.grip(1318, 'R', 'flat')
MAIN.hand_local('R', 1328, (0.56, -0.12, 1.56), (0, 0.05, 1), (1, 0, 0), pk='low')
MAIN.hand_local('R', 1380, (0.58, -0.12, 1.55), (0, 0.05, 1), (1, 0, 0), pk='low')
MAIN.body(1320, 4, -2, 0, -3); MAIN.body(1352, 6, 0, 0, 3)
# S9a/b: mirrors the driver: invisible steering wheel, slaps an invisible horn, angry 1.4x caricature
MAIN.stance(1381, -0.6, -2.0, 180, z=0.0); MAIN.legs(1381, 'standwide')
for f in range(1445, 1500, 10):
    k = (f - 1445) // 10
    for s, sg in (('R', -1), ('L', 1)):
        MAIN.hand_local(s, f, (0.42, sg * (0.17 + (0.03 if k % 2 else -0.02)), 1.12 + (0.06 * sg if k % 2 else -0.06 * sg)), (0.1, sg * 0.2, 1), (1, 0, 0), pk='low'); MAIN.grip(f, s, 'cup')
MAIN.rest('R', 1381); MAIN.rest('L', 1381)
for f in (1458, 1478):
    MAIN.hand_local('R', f, (0.44, 0.0, 1.10), (0.2, 0, 1), (1, 0, -0.3), pk='low'); MAIN.grip(f, 'R', 'flat')
MAIN.body(1445, 10, -4, 10, 0); MAIN.body(1460, 14, -6, 18, 4); MAIN.body(1480, 12, -4, 12, -3)
MAIN.fb(1446, 'angry_peak', 6); MAIN.fb(1466, 'shout', 6); MAIN.fb(1486, 'angry_s', 6); MAIN.blink(1490)
# S9c: tiptoes behind the jaywalker (who crosses mid-block at x~-8.5, heading +Y)
MAIN.rest('R', 1500); MAIN.rest('L', 1500)
MAIN.stance(1500, -9.2, -5.6, 80, z=0.15)
MAIN.walk(1500, 1561, (-9.2, -5.6), (-8.95, -1.6), steps_per_s=2.2, kind='tiptoe', stride=0.8)
for s, sg in (('R', -1), ('L', 1)):
    MAIN.hand_local(s, 1506, (0.18, sg * 0.32, 1.30), (0.3, sg * 0.2, 1), (0, 0, -1), pk='out'); MAIN.grip(1506, s, 'claw')
MAIN.body(1506, 18, 4, 0); MAIN.fb(1506, 'sly', 6); MAIN.fb(1530, 'plan_peak', 8)
# S10: stops in the lane, grin, cracks his knuckles (hands apart)
MAIN.stance(1562, -8.95, -1.6, 70, z=0.0); MAIN.legs(1562, 'stand'); MAIN.body(1562, 6, 0, 10)
MAIN.rest('R', 1562); MAIN.rest('L', 1562)
MAIN.fb(1623, 'sly', 6); MAIN.fb(1640, 'plan_peak', 6); MAIN.fb(1662, 'wink_smile', 6); MAIN.blink(1665)
for s, sg in (('R', -1), ('L', 1)):
    MAIN.hand_local(s, 1650, (0.30, sg * 0.16, 1.02), (0.3, -sg * 0.6, 0.6), (0, -sg, 0), pk='low'); MAIN.grip(1650, s, 'flat'); MAIN.grip(1670, s, 'claw'); MAIN.grip(1678, s, 'fist')
MAIN.body(1640, 4, -6, 6, 4); MAIN.body(1668, 6, 2, 0, -3)
# S11: exaggerated copy of her walk behind her along the north sidewalk (+X), pose match, presenting palm, bow
MAIN.rest('R', 1682); MAIN.rest('L', 1682)
MAIN.stance(1682, -9.6, 5.6, 0, z=0.15)
MAIN.walk(1682, 1751, (-9.6, 5.6), (-5.9, 5.6), steps_per_s=1.9, kind='stomp', stride=1.3)
for f in range(1682, 1752, 16):
    MAIN.hand_local('R', f, (0.22, -0.40, 1.42), (0.5, -0.6, 0.4), (0, 0, -1), pk='out'); MAIN.grip(f, 'R', 'flat')     # nose-up wave-off arm
    MAIN.hand_local('R', f + 8, (0.40, -0.45, 1.36), (0.8, -0.3, 0.3), (0, 0, -1), pk='out')
MAIN.body(1690, -6, -16, 0, 6); MAIN.body(1720, -6, -18, 0, -6); MAIN.body(1750, -6, -14, 0, 4)
MAIN.fb(1700, 'exagg_peak', 8); MAIN.fb(1730, 'exagg_peak', 6); MAIN.blink(1745)
MAIN.walk(1752, 1801, (-5.9, 5.6), (-4.6, 5.6), steps_per_s=1.6, kind='walk', stride=0.8)
MAIN.rest('R', 1760)
MAIN.stance(1802, -4.6, 5.6, 0, z=0.15); MAIN.legs(1802, 'stand')
MAIN.fb(1805, 'eyeswide', 6); MAIN.fb(1830, 'smile', 8); MAIN.blink(1800, 1960)
MAIN.stance(1896, -4.6, 5.6, -40, z=0.15); MAIN.body(1896, 0, 0, 0)
MAIN.hand_local('R', 1960, (0.42, -0.35, 1.15), (0.6, -0.7, 0.1), (0, 0, 1), pk='out'); MAIN.grip(1960, 'R', 'flat')
MAIN.hand_local('R', 1990, (0.45, -0.45, 1.15), (0.5, -0.8, 0.1), (0, 0, 1), pk='out')
MAIN.body(1995, 32, 8, 0); MAIN.body(2012, 0, 0, 0); MAIN.rest('R', 2005)
MAIN.fb(1960, 'warm', 6); MAIN.fb(1995, 'smile', 8)
# S12: end of the resident line on the north kerb, thumbs-down at the taxi with his bare glove
MAIN.stance(2016, 0.45, 4.75, -90, z=0.15); MAIN.legs(2016, 'stand'); MAIN.body(2016, 0, 0, 0)
MAIN.fb(2140, 'determined', 8); MAIN.fb(2290, 'stern', 6); MAIN.fb(2330, 'smile', 8); MAIN.blink(2170, 2320)
MAIN.body(2200, 0, 0, 30); MAIN.body(2280, 0, 0, 10)
for k, f in enumerate(range(2299, 2377, 13)):      # "slow down": palm-down pats toward the taxi
    MAIN.hand_local('L', f, (0.46, 0.20, 1.18 if k % 2 == 0 else 1.06), (1, 0.15, 0), (0, 0, -1), pk='low'); MAIN.grip(f, 'L', 'flat')
MAIN.rest('L', 2290)
# S13: directing traffic with big mime arms, then the chart: presses the last bar down (gloves above the bar), bow
MAIN.stance(2377, 2.6, -3.85, 160, z=0.0); MAIN.legs(2377, 'standwide')
for f, ang in ((2390, 0), (2410, 1), (2430, 0), (2450, 1)):
    MAIN.hand_local('R', f, (0.30, -0.70 if ang else -0.40, 1.65 if ang else 1.30), (0.2, -0.8, 0.5) if ang else (0.4, -0.3, 0.8), (1, 0, 0), pk='out'); MAIN.grip(f, 'R', 'flat')
    MAIN.hand_local('L', f, (0.40, 0.30, 1.25 if ang else 1.55), (1, 0.2, 0.1), (0, -1, 0), pk='out'); MAIN.grip(f, 'L', 'flat')
MAIN.body(2390, 2, -2, 14); MAIN.body(2430, 2, -2, -10); MAIN.fb(2390, 'stern', 6); MAIN.fb(2440, 'proud', 8); MAIN.blink(2420)
MAIN.rest('R', 2470); MAIN.rest('L', 2470)
MAIN.stance(2471, -0.78, -3.15, 0, z=0.0); MAIN.legs(2471, 'stand'); MAIN.body(2471, 0, -6, 0)
MAIN.fb(2480, 'eyeswide', 6); MAIN.fb(2520, 'smile', 8); MAIN.blink(2530)
# the last bar (y=-3.15) sits just left of him (local +Y): palms flat 5 cm above its falling top
LASTBAR_H = lambda f: 1.5 - 0.82 * max(0.0, min(1.0, (f - 2560) / 59.0))
for f in (2548, 2560, 2575, 2590, 2605, 2619, 2635):
    h = LASTBAR_H(f)
    for s, dy in (('R', -0.13), ('L', 0.13)):
        MAIN.hand(s, f, V((-0.10, -3.15 + dy, h + 0.06)), (1.0, 0.0, 0.0), (0, 0, -1), pk='low'); MAIN.grip(f, s, 'flat')
MAIN.body(2560, 14, 8, 0, 0); MAIN.body(2600, 22, 10, 0, 0); MAIN.fb(2560, 'effort', 6); MAIN.fb(2590, 'effort', 6); MAIN.fb(2619, 'triumph_peak', 6)
MAIN.rest('R', 2640); MAIN.rest('L', 2640)
# bow to the lens with an invisible-hat tip, palm sweep right->left (loop), wink
MAIN.stance(2640, 0.9, -3.9, 0, z=0.0); MAIN.legs(2640, 'stand'); MAIN.body(2640, 0, 0, 0)
MAIN.hand_local('R', 2648, (0.27, -0.10, 1.86), (0, 0, 1), (1, 0, 0), pk='high'); MAIN.grip(2648, 'R', 'pinch')
MAIN.hand_local('R', 2662, (0.55, -0.28, 1.25), (0.6, -0.4, -0.3), (0, 0, 1), pk='out'); MAIN.grip(2662, 'R', 'flat')
MAIN.body(2650, 0, 0, 0); MAIN.body(2668, 42, 14, 0); MAIN.body(2680, 40, 12, 0); MAIN.body(2692, 6, -4, 0)
MAIN.hand_local('R', 2684, (0.55, -0.35, 1.10), (0.6, -0.6, 0), (0, 0, 1), pk='out')
MAIN.hand_local('R', 2700, (0.55, 0.25, 1.15), (0.6, 0.6, 0), (0, 0, 1), pk='out')
MAIN.fb(2648, 'proud', 6); MAIN.fb(2686, 'wink_smile', 6); MAIN.blink(2690)
hide_ranges(MAIN, [(1093, FEND)])          # v205 STORY ORDER: no mime before 'he hired mimes' (18.2 s)

# ================================================================== WOMAN: the jaywalker, then the resident with a card
WOMAN.stance(1500, -8.6, -4.5, 80, z=0.15)
WOMAN.walk(1500, 1561, (-8.6, -4.5), (-8.3, -0.6), steps_per_s=1.8)
WOMAN.fb(1500, 'neutral', 6); WOMAN.blink(1530); WOMAN.body(1500, 6, 14, 0)        # head down (phone-less, ignoring the zebra)
WOMAN.walk(1562, 1620, (-8.3, -0.6), (-7.8, 4.7), steps_per_s=1.8)
WOMAN.fb(1590, 'careless', 6); WOMAN.fb(1615, 'smirk', 6); WOMAN.body(1575, 2, 4, -30); WOMAN.body(1610, 2, 0, 0)
WOMAN.hand_local('R', 1604, (0.30, -0.42, 1.30), (0.4, -0.7, 0.3), (0, -1, 0), pk='out'); WOMAN.grip(1604, 'R', 'flat')   # flick-off, no contact
WOMAN.hand_local('R', 1614, (0.25, -0.50, 1.36), (0.2, -0.9, 0.3), (0, -1, 0), pk='out'); WOMAN.rest('R', 1600); WOMAN.rest('R', 1630)
WOMAN.stance(1621, -7.8, 4.7, 80, z=0.15); WOMAN.legs(1621, 'stand')
WOMAN.stance(1682, -8.0, 5.6, 0, z=0.15)
WOMAN.walk(1682, 1801, (-8.0, 5.6), (-3.2, 5.6), steps_per_s=1.8)
WOMAN.fb(1682, 'careless', 8); WOMAN.blink(1720, 1790); WOMAN.body(1690, 2, 2, 0)
WOMAN.stance(1802, -3.2, 5.6, 180, z=0.15); WOMAN.legs(1802, 'stand')                # turned round during the whip
WOMAN.fb(1812, 'shock_peak', 6); WOMAN.fb(1834, 'eyeswide', 6); WOMAN.fb(1856, 'embarr_peak', 6); WOMAN.fb(1900, 'sheepish', 8); WOMAN.fb(1930, 'smile', 8)
WOMAN.blink(1848, 1940)

WOMAN.body(1860, 8, 10, 0, 6); WOMAN.body(1890, 6, 6, 0, -3)
WOMAN.walk(1920, 2015, (-3.2, 5.6), (-0.4, 4.55), steps_per_s=1.7)
# S12: takes a card from the crate (f2085), joins the line on the kerb, raises it at the taxi (f2299)
WOMAN.stance(2016, -2.55, 5.1, 180, z=0.15); WOMAN.legs(2016, 'stand'); WOMAN.body(2016, 10, 10, 0)
CRATE_P = V((TBL.x, TBL.y, 0.15 + 2 * PCH))
WOMAN.hand('R', 2070, CRATE_P + V((0.20, -0.05, 0.46)), (0, 0, -1), (0, -1, 0), pk='low'); WOMAN.grip(2070, 'R', 'cup')
WOMAN.hand('R', 2082, CRATE_P + V((0.20, -0.05, 0.31)), (0, 0, -1), (0, -1, 0), pk='low'); WOMAN.grip(2084, 'R', 'fist')
WOMAN.hand('R', 2110, CRATE_P + V((0.42, -0.20, 0.70)), (0.3, 0, -1), (0, -1, 0), pk='low')
WOMAN.rest('R', 2060)
WOMAN.walk(2131, 2190, (-2.55, 5.1), (-0.6, 4.75), steps_per_s=1.7)
WOMAN.stance(2191, -0.6, 4.75, -90, z=0.15); WOMAN.legs(2191, 'stand')
WOMAN.hand_local('R', 2140, (0.24, -0.20, 0.95), (0.2, 0, -1), (1, 0, 0), pk='low')
WOMAN.hand_local('R', 2296, (0.26, -0.22, 0.98), (0.2, 0, -1), (1, 0, 0), pk='low')
WOMAN.hand_local('R', 2304, (0.40, -0.20, 1.24), (0.3, 0, -1), (1, 0, 0), pk='low')
WOMAN.hand_local('R', 2376, (0.41, -0.20, 1.26), (0.3, 0, -1), (1, 0, 0), pk='low')
WOMAN.fb(2150, 'determined', 8); WOMAN.fb(2300, 'stern', 6); WOMAN.fb(2340, 'smile', 8); WOMAN.blink(2180, 2330)
WOMAN.rest('R', 2377)
# S13: crosses on the zebra, smiling
WOMAN.stance(2377, 0.3, 4.4, -90, z=0.0)
WOMAN.walk(2377, 2468, (0.3, 4.4), (0.3, -4.5), steps_per_s=1.8)
WOMAN.fb(2380, 'warm', 8); WOMAN.blink(2420)
WOMAN.stance(2469, 0.3, -4.9, -90, z=0.15); WOMAN.legs(2469, 'stand'); WOMAN.stance(2560, *PARK, 0)
hide_ranges(WOMAN, [(1500, 2559)])

# ================================================================== extras: residents / bystanders (S11 laugh, S12 cards)
for a, (x, y, yw) in ((EX2, (-1.0, 6.8, -115)),):
    a.stance(1896, x, y, yw, z=0.15); a.legs(1896, 'stand')
    a.fb(1910, 'laugh', 8); a.fb(1945, 'laugh', 6); a.fb(1985, 'smile', 8); a.blink(1930, 1990)
    a.body(1910, 8, -4, 0, 4); a.body(1940, 4, 6, 0, -4); a.body(1970, 6, -2, 0, 2)
EX2.stance(2016, 0.0, 4.75, -90, z=0.15)

for a in (EX2,):
    a.legs(2016, 'stand'); a.fb(2150, 'determined', 8); a.fb(2300, 'stern', 6); a.fb(2340, 'smile', 8)
    a.hand_local('R', 2140, (0.22, -0.20, 0.95), (0, 0, 1), (1, 0, 0), pk='low'); a.grip(2140, 'R', 'fist')
    a.hand_local('R', 2298, (0.25, -0.22, 0.98), (0, 0, 1), (1, 0, 0), pk='low')
    a.hand_local('R', 2306, (0.42, -0.22, 1.62), (0, 0, 1), (1, 0, 0), pk='low')
    a.hand_local('R', 2376, (0.44, -0.22, 1.64), (0, 0, 1), (1, 0, 0), pk='low')
    a.blink(2200, 2350); a.rest('R', 2130); a.rest('R', 2377)
    park(a, 2377)
    hide_ranges(a, [(FEND + 5, FEND + 6)])      # no extras: every extra would be a clone of a cast face

# ================================================================== write all performances
# v206: the cop and a second officer walk off (before finalize)
SECOND.stance(800, -0.8, -1.0, 180); SECOND.walk(800, 918, (-0.8, -1.0), (-5.2, -1.4), steps_per_s=1.7)
SECOND.fb(800, 'sheepish', 10)
EX2.stance(790, 0.7, -1.9, 180, z=0.0); EX2.legs(790, 'stand'); EX2.walk(800, 918, (0.7, -1.9), (-4.4, -2.3), steps_per_s=1.8)
EX2.fb(800, 'sheepish', 10)
hide_ranges(EX2, [(790, 930), (1890, FEND)])
for a in ACT.values(): a.finalize(FEND)
vl.update()

# ================================================================== props that follow hands (baked per frame from the bones)
def bone_w(a, bn, f, tail=False):
    pb = a.rig.pose.bones[AC.P + bn]; return a.rig.matrix_world @ (pb.tail if tail else pb.head)
def hand_frame(a, side, f):
    S = 'Right' if side == 'R' else 'Left'
    pb = a.rig.pose.bones[AC.P + S + 'Hand']; M = a.rig.matrix_world @ pb.matrix
    return M
ROT_OFF = {}
def bake_follow(o, a, side, f0, f1, mode, step=1):
    """mode 'pinch' = between thumb and index tips ; 'fist' = inside the closed fist ; 'palm' = on the palm."""
    S = 'Right' if side == 'R' else 'Left'
    for f in range(f0, f1 + 1, step):
        sc.frame_set(f)
        M = hand_frame(a, side, f); R = M.to_3x3().normalized()
        if mode == 'pinch':
            p = (bone_w(a, S + 'HandIndex3', f, True) + bone_w(a, S + 'HandThumb3', f, True)) / 2
        elif mode == 'fist':
            p = (bone_w(a, S + 'HandMiddle1', f) + bone_w(a, S + 'HandIndex2', f)) / 2 + (R @ V((0, 0, 0.02 if side == 'R' else -0.02)))
        else:
            p = bone_w(a, S + 'HandMiddle1', f)
        o.matrix_world = Matrix.Translation(p) @ R.to_4x4() @ ROT_OFF[o.name].to_4x4()
        o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)
# the note: YOUNG's pinch f1-139 (sticks out of the window), SECOND's fist f140-232, then in the pocket (hidden)
ROT_OFF[NOTE.name] = Euler((0, 0, math.radians(90)), 'XYZ').to_matrix()
NOTE.rotation_mode = 'XYZ'
bake_follow(NOTE, YOUNG, 'L', 1, 139, 'pinch')
bake_follow(NOTE, SECOND, 'R', 140, 232, 'fist')
show_ranges(NOTE, [(1, 232)])
for i, n in enumerate(NOTE2):           # the S4a fan of notes in SECOND's right pinch
    ROT_OFF[n.name] = Euler((0, math.radians(-12 + 12 * i), math.radians(90 + 14 * (i - 1))), 'XYZ').to_matrix(); n.rotation_mode = 'XYZ'
    bake_follow(n, SECOND, 'R', 374, 610, 'pinch', step=2)
    show_ranges(n, [(374, 444), (552, 610)])
# WOMAN's card: in her fist from f2084 to the end of S12; the other cards stand in the crate; the extras hold theirs
for i, c in enumerate(CARDS):
    c.rotation_mode = 'XYZ'
    c.location = CRATE_P + V(((i % 5 - 2) * 0.07, (i // 5 - 0.5) * 0.10, 0.03)); c.rotation_euler = (math.radians(rnd.uniform(-8, 8)), math.radians(rnd.uniform(-6, 6)), 0)
    show_ranges(c, [(2016, 2376)])
ROT_OFF[CARDS[0].name] = Euler((math.radians(90), 0, 0), 'XYZ').to_matrix().to_4x4() @ Matrix.Translation((0, 0, -0.27))
CARDS[0].location = CRATE_P + V((0.20, -0.05, 0.03)); CARDS[0].rotation_euler = (0, 0, 0)
c0_home = (CARDS[0].location.copy(), CARDS[0].rotation_euler.copy())
CARDS[0].keyframe_insert('location', frame=2016); CARDS[0].keyframe_insert('rotation_euler', frame=2016)
CARDS[0].keyframe_insert('location', frame=2083); CARDS[0].keyframe_insert('rotation_euler', frame=2083)
bake_follow(CARDS[0], WOMAN, 'R', 2084, 2376, 'fist', step=2)
for k, a in ():
    ROT_OFF[CARDS[k].name] = ROT_OFF[CARDS[0].name]; bake_follow(CARDS[k], a, 'R', 2016, 2376, 'fist', step=2)
# crate + table at the mayor's spot (S12 only)
TABLE.location = (TBL.x, TBL.y, 0.15); TABLE2.location = (TBL.x, TBL.y, 0.15 + PCH); TABLE.rotation_euler = (0, 0, 0.05); TABLE2.rotation_euler = (0, 0, -0.04)
CRATE.location = (TBL.x, TBL.y, 0.15 + 2 * PCH)
show_ranges(TABLE, [(2016, 2376)]); show_ranges(TABLE2, [(2016, 2376)]); show_ranges(CRATE, [(2016, 2376)])
# SECOND's cap: on his head to f777, in his hand to the fling, flies up and out of frame (spin), then joins the rain
cap_hero.rotation_mode = 'XYZ'
sc.frame_set(777); vl.update(); M0 = cap_hero.matrix_world.copy()
cap_hero.parent = None; cap_hero.matrix_world = M0
for f in range(1, 778, 6):
    sc.frame_set(f); hb = SECOND.rig.pose.bones[AC.P + 'Head']
    cap_hero.matrix_world = (SECOND.rig.matrix_world @ hb.matrix) @ cap_hero.get('_hm', Matrix()) if False else cap_hero.matrix_world
# simpler and robust: re-parent to the head for f1-777 via Child Of with influence keys
cap_hero.matrix_world = M0
cof = cap_hero.constraints.new('CHILD_OF'); cof.target = SECOND.rig; cof.subtarget = AC.P + 'Head'
sc.frame_set(777); vl.update()
cof.inverse_matrix = (SECOND.rig.matrix_world @ SECOND.rig.pose.bones[AC.P + 'Head'].matrix).inverted()
cof.influence = 1.0; cof.keyframe_insert('influence', frame=777); cof.influence = 0.0; cof.keyframe_insert('influence', frame=778)
for fc in iter_fcurves(cap_hero.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
sc.frame_set(778); cap_world = M0.translation.copy()
fly = [(778, cap_world + V((0, 0, 0.05))), (790, cap_world + V((0.3, -0.2, 2.6))), (806, cap_world + V((0.5, -0.4, 6.5)))]
for f, p in fly:
    cap_hero.location = p; cap_hero.rotation_euler = (math.radians((f - 778) * 14), math.radians((f - 778) * 9), 0)
    cap_hero.keyframe_insert('location', frame=f); cap_hero.keyframe_insert('rotation_euler', frame=f)
cap_hero.location = M0.translation; cap_hero.keyframe_insert('location', frame=777)
show_ranges(cap_hero, [(1, 806)])

# ================================================================== the cap rain (S5c-S8): 420 caps, baked fall, land and stay
C_CAPS = coll('CAPS')
M_CAPW = bpy.data.materials.new('CapTop'); M_CAPW.use_nodes = True
_N = M_CAPW.node_tree.nodes; _L = M_CAPW.node_tree.links; _P = _N['Principled BSDF']
_g = _N.new('ShaderNodeNewGeometry'); _vt = _N.new('ShaderNodeVectorTransform'); _vt.convert_from = 'WORLD'; _vt.convert_to = 'OBJECT'; _vt.vector_type = 'NORMAL'
_L.new(_g.outputs['Normal'], _vt.inputs[0]); _sz = _N.new('ShaderNodeSeparateXYZ'); _L.new(_vt.outputs[0], _sz.inputs[0])
_tc = _N.new('ShaderNodeTexCoord'); _so = _N.new('ShaderNodeSeparateXYZ'); _L.new(_tc.outputs['Object'], _so.inputs[0])
_mr = _N.new('ShaderNodeMapRange'); _L.new(_so.outputs['Z'], _mr.inputs['Value']); _mr.inputs['From Min'].default_value = cap_dim.z * 0.45; _mr.inputs['From Max'].default_value = cap_dim.z * 0.55
_cr = _N.new('ShaderNodeMix'); _cr.data_type = 'RGBA'; _L.new(_mr.outputs['Result'], _cr.inputs['Factor'])
_cr.inputs[6].default_value = (*srgb('#1B2A4A'), 1); _cr.inputs[7].default_value = (*srgb('#EDEFF2'), 1)
_L.new(_cr.outputs[2], _P.inputs['Base Color']); _P.inputs['Roughness'].default_value = 0.45; _P.inputs['Coat Weight'].default_value = 0.3
LIB_CAP.data.materials.clear(); LIB_CAP.data.materials.append(M_CAPW)
rcap = random.Random(2000)
def ground_z(x, y): return 0.15 if abs(y) > 4.11 else 0.0
CAPS = []
for i in range(560):
    if i < 420: x = rcap.uniform(-9.0, 9.0); y = rcap.uniform(-6.8, 6.8)
    else: x = rcap.uniform(-2.5, 4.0); y = rcap.uniform(-5.5, -2.5)
    if 8 < x < 20: continue
    f0 = 790 + int(rcap.uniform(0, 70)); dur = int(rcap.uniform(42, 60)); z0 = rcap.uniform(7.0, 13.0) if i < 420 else rcap.uniform(4.0, 7.0)
    o = OB.new(f'Cap{i:03d}', LIB_CAP.data); C_CAPS.objects.link(o); o.rotation_mode = 'XYZ'
    sc_ = 0.30 / max(cap_dim.x, cap_dim.y); o.scale = (sc_, sc_, sc_)
    gz = ground_z(x, y); dx = rcap.uniform(-1.2, 1.2); dy = rcap.uniform(-1.2, 1.2)
    spin = (rcap.uniform(-2.5, 2.5), rcap.uniform(-2.5, 2.5), rcap.uniform(-3, 3))
    land_rot = (math.radians(rcap.choice([0, 0, 0, 180]) + rcap.uniform(-12, 12)), math.radians(rcap.uniform(-12, 12)), rcap.uniform(0, 6.28))
    for k in range(0, dur + 1, 3):
        t = k / dur; e = t * t
        o.location = (x - dx * (1 - t), y - dy * (1 - t), z0 + (gz - z0) * e)
        if t < 1.0: o.rotation_euler = (land_rot[0] + spin[0] * (1 - t) * 6, land_rot[1] + spin[1] * (1 - t) * 6, land_rot[2] + spin[2] * (1 - t) * 4)
        else: o.rotation_euler = land_rot
        o.keyframe_insert('location', frame=f0 + k); o.keyframe_insert('rotation_euler', frame=f0 + k)
    o.location = (x, y, gz + (0.02 if land_rot[0] > 1 else 0.0)); o.rotation_euler = land_rot
    o.keyframe_insert('location', frame=f0 + dur); o.keyframe_insert('rotation_euler', frame=f0 + dur)
    set_interp(o, 'LINEAR')
    show_ranges(o, [(FEND + 5, FEND + 6)])   # v206: no flying caps at all (director: unreadable cloud)
    CAPS.append(o)
# v206 'almost 2,000 traffic officers': the cop and a second officer walk off down the street, caps handed in on a crate
CAPCRATE = OB.new('CapCrate', OB['Lib_PCrate'].data); C_PROPS.objects.link(CAPCRATE); CAPCRATE.location = (0.2, -2.75, 0.0)
_cs = 0.30 / max(cap_dim.x, cap_dim.y)
for k in range(9):
    o = OB.new(f'HandedCap{k}', LIB_CAP.data); C_PROPS.objects.link(o); o.scale = (_cs, _cs, _cs); o.rotation_mode = 'XYZ'
    o.location = (0.2 + (k % 3 - 1) * 0.13, -2.75 + (k // 3 - 1) * 0.11, PCH + 0.005 + (k // 3) * 0.035)
    o.rotation_euler = (math.radians(rcap.uniform(-6, 6)), math.radians(rcap.uniform(-6, 6)), rcap.uniform(0, 6.28))
    show_ranges(o, [(780, 930)])
show_ranges(CAPCRATE, [(780, 930)])
for m_ in {m for o_ in EX2.meshes for m in o_.data.materials if m and 'shirt' in m.name.lower()} | set(mats_like(EX2, 'Shirt')):
    for n_ in m_.node_tree.nodes:
        if n_.type == 'MIX' and n_.blend_type == 'MULTIPLY':
            for f_, hx in ((1, '#1F2A44'), (1880, '#E08A2E')):
                n_.inputs[6].default_value = (*srgb(hx), 1); n_.inputs[6].keyframe_insert('default_value', frame=f_)
            fc_ = m_.node_tree.animation_data.action
            for c_ in iter_fcurves(fc_):
                for kp in c_.keyframe_points: kp.interpolation = 'CONSTANT'
_bz = dims_of(OB['Lib_BMW']).z; PAD_BONNET.location = (BMW.location.x, BMW.location.y, _bz + 0.012)
PAD_PILE.location = (0.9, -1.0, 0.035); PAD_PILE.rotation_euler = (0, 0, math.radians(25)); show_ranges(PAD_PILE, [(FEND + 5, FEND + 6)])   # v205: no flat ticket pad
show_ranges(PAD_BONNET, [(374, 692)]); NOTE_TUCK.location = PAD_BONNET.location + V((0.0, 0.02, 0.012)); NOTE_TUCK.rotation_euler = (0, 0, math.radians(35)); show_ranges(NOTE_TUCK, [(374, 692)])
# belt pad visible while SECOND is (S1-S5)
PAD_BELT.matrix_parent_inverse = Matrix(); PAD_BELT.location = (0.14, 0.0, 0.10); PAD_BELT.rotation_euler = (math.radians(90), 0, math.radians(90))
show_ranges(PAD_BELT, [(FEND + 5, FEND + 6)])

# ================================================================== the chart: the 6 zebra bars rise into bars (S13)
ZEBRA = [OB[f'Zebra{i}'] for i in range(6)]
BAR_FINAL = [1.5, 1.36, 1.2, 1.03, 0.86, 0.68]      # index 0 = y +3.15 (screen left from +X), ..., 5 = y -3.15 (under half)
order = list(range(6))[::-1]
for i, zb in enumerate(ZEBRA[::-1]):
    pass
for i, zb in enumerate(ZEBRA):           # ZEBRA[0] is y=-3.15 ... ZEBRA[5] y=+3.15
    h_final = BAR_FINAL[5 - i]
    zb.rotation_mode = 'XYZ'
    base = zb.location.copy(); zb['base'] = base
    if 'unit' not in zb.data:
        zb.data.transform(Matrix.Diagonal((1, 1, 1 / 0.012, 1))); zb.data['unit'] = 1
    def key(f, h, sx):
        zb.scale = (sx, 1.0, h); zb.location = (base.x, base.y, h / 2.0)
        zb.keyframe_insert('scale', frame=f); zb.keyframe_insert('location', frame=f)
    key(1, 0.012, 1.0); key(2476 + i * 4, 0.012, 1.0); key(2476 + i * 4 + 26, 1.5, 0.16)
    if i < 5:
        key(2546 + (4 - i) * 12, 1.5, 0.16); key(2546 + (4 - i) * 12 + 22, h_final, 0.16)
    else:
        key(2560, 1.5, 0.16); key(2619, 0.68, 0.16)
    key(FEND, h_final, 0.16)
    zb.pass_index = 20 + i
print('SHOTS_DONE')
exec(open(os.path.join(HERE, 'devices.py')).read())
