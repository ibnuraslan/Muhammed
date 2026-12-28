# exec'd from film.py: the performance, shot by shot (director plan blender/director/plans/CantBlink_PLAN.md, VO-timed f1-2290).
# MAIN = the surgeon (on screen in all three acts), WOMAN = the patient. The eye macro carries all lid/brow acting.
SH = {1: (1, 70), 2: (71, 132), 3: (133, 280), 4: (281, 338), 5: (339, 375), 55: (376, 424), 6: (425, 504), 7: (505, 629),
      8: (630, 684), 9: (685, 755), 10: (756, 886), 11: (887, 947), 12: (948, 1079), 13: (1080, 1212), 14: (1213, 1300),
      15: (1301, 1396), 16: (1397, 1494), 17: (1495, 1630), 18: (1631, 1774), 19: (1775, 1932), 20: (1933, 2010),
      21: (2011, 2098), 22: (2099, 2183), 23: (2184, 2237), 24: (2238, FEND)}

# ------------------------------------------------------------------ set dressing that depends on the cast
tab = OB['EX_tablet']; tab.rotation_euler = (math.radians(-12), 0, math.radians(28))
for n in ('EX_deskmon', 'EX_deskmon_screen', 'EX_deskmon_post', 'EX_deskmon_base'):
    OB[n].location.y -= 0.30
OB['EX_desk_chair'].location = V((18.05, 1.78, 0))
TAB_C = V((18.38, 2.05, 0.6715 + 0.17))
TAB_N = (Matrix.Rotation(math.radians(28), 3, 'Z') @ Matrix.Rotation(math.radians(-12), 3, 'X') @ V((0, -1, 0))).normalized()
DESK_SCREEN = OB['EX_deskmon_screen'].location.copy()      # world (parent-less)
HEART_BTN = DESK_SCREEN + V((0.168, -0.006, -0.10))

# bedroom: hide the asset laptop, move the asset chair under her, place our laptop on the desk
bed_lap = OB.get('Laptop')
if bed_lap and bed_lap.type == 'EMPTY':
    for o in [bed_lap] + list(bed_lap.children_recursive): o.hide_render = True; o.hide_viewport = True
W_BED = V((81.02, -0.35, 0.0))
kursi = next((o for o in OB if o.name.startswith('Kursi') and o.type == 'EMPTY'), None)
def bounds_xy(root):
    pts = [o.matrix_world @ V(c) for o in [root] + list(root.children_recursive) if o.type == 'MESH' for c in o.bound_box]
    return V((sum(p.x for p in pts) / len(pts), sum(p.y for p in pts) / len(pts), 0)) if pts else V()
if kursi:
    bpy.context.view_layer.update(); cb = bounds_xy(kursi)
    kw = kursi.matrix_world.copy(); kw.translation += V((W_BED.x - 0.14 - cb.x, W_BED.y - cb.y, 0)); kursi.matrix_world = kw
    kursi.animation_data_clear()  # static Collada action would override the placement
    kw = kursi.matrix_world.copy(); kw.translation.z -= 0.025; kursi.matrix_world = kw  # legs end under the opaque floor: seat 0.507 -> 0.482 so her soles reach the floor (SEATING RULE)
LAPTOP.location = V((81.56, -0.35, 0.822))
KB.rotation_euler = (0, 0, math.radians(-90))
LAPTOP.name = 'LaptopNL'
for o in (LAPTOP,) + tuple(LAPTOP.children_recursive):
    pass
# school photo (D11 fade) on the bedroom desk is optional dressing: a standing frame
# ------------------------------------------------------------------ MAIN stances
M_MON = (19.25, 2.05, 0, -30); M_DESK = (18.62, 1.60, 0, 90); M_OR = (37.85, 0.575, 0.05, 0); M_STOOL = (19.45, 0.75, 0, 0)
M_OFFICE = (18.05, 1.78, 0.05, 90)
# SEATING RULE (measured, Dec 23): seats sized to the bodies so the buttocks rest ON the seat top and the soles on the floor.
# sit (MAIN): buttocks = hips - 0.132, soles = root z - 0.051; sit (WOMAN): buttocks = hips - 0.106, soles = root z - 0.102.
for _n, _s in (('EX_stool', 0.621), ('OR_stool', 0.955), ('EX_patient_chair', 0.908), ('EX_desk_chair', 0.978)):
    if OB.get(_n): OB[_n].scale = (_s, _s, _s)
# the armchair seat is deeper than her thighs: chair moved back (+X, she faces -X) so her knees clear the front edge
if OB.get('EX_patient_chair'): OB['EX_patient_chair'].location.x += 0.10
M.stance(1, 14.6, 1.6, 0, 90); M.stance(339, *M_DESK);   # story order (client): MAIN is off screen until the VO says 'so doctors' (~7.1 s) M.stance(606, *M_OR); M.stance(948, *M_STOOL); M.stance(2099, *M_OFFICE)
M.legs(1, 'stand'); M.legs(338, 'stand'); M.legs(339, 'stand_w'); M.legs(605, 'stand_w'); M.legs(606, 'sit'); M.legs(947, 'sit')
M.legs(948, 'sit_stool'); M.legs(2098, 'sit_stool'); M.legs(2099, 'sit'); M.legs(FEND, 'sit')

def seat_hands(ch, f, side='both', z=None, fwd=0.30, out=0.12, grip='rest'):
    zz = z if z is not None else 0.60
    for s, sg in (('R', -1), ('L', 1)):
        if side not in ('both', s): continue
        ch.hand_local(s, f, (fwd, sg * out, zz), (1, 0, -0.3), (0, 0, -1), 1.0, 'seat'); ch.grip(f, s, grip)

# ---- S03 (133-280) standing by the wall monitor: points at the lid on screen (left hand), turns to her (eyes lead)
M.body(1, 0, 0, -10); M.body(133, 1, -2, -18, 2); M.body(160, 1, -6, -42, 3); M.body(185, 2, -8, -46, 2); M.body(208, 1, -4, -38, 0)
M.body(222, 2, 2, 10, -2); M.body(240, 3, 4, 26, -3); M.body(262, 3, 2, 30, -2); M.body(280, 3, 4, 24, 0)
M.rest('R', 1); M.rest('L', 1); M.rest('L', 170)
for f, dz in ((182, 0.0), (198, 0.015), (214, 0.0)):
    M.hand_local('L', f, (0.42, 0.40, 1.42 + dz), (0.62, 0.58, 0.38), (0, 0, -1), 1.0, 'out')
M.grip(170, 'L', 'relaxed'); M.grip(180, 'L', 'point'); M.grip(214, 'L', 'point'); M.grip(226, 'L', 'relaxed')
M.rest('L', 230)
M.hand_local('R', 236, (0.30, -0.22, 1.02), (0.6, -0.3, 0.2), (-0.2, 0.4, 0.8), 1.0, 'low'); M.grip(236, 'R', 'flat')   # open palm toward her
M.hand_local('R', 262, (0.32, -0.24, 1.05), (0.6, -0.3, 0.25), (-0.2, 0.4, 0.8), 1.0, 'low'); M.rest('R', 282)
for f, e, r in ((133, 'explain', 8), (152, 'explain_O', 6), (170, 'knowing', 8), (190, 'explain', 6), (206, 'focus', 6), (222, 'concern', 8),
                (240, 'explain', 6), (256, 'hopeful', 8), (272, 'warm', 6)):
    M.fb(f, e, r)
# ---- S05b (401-424) at the desk: concern -> resolve (close-up)
M.body(339, 2, 2, 30, 0); M.body(401, 2, 4, 34, 2); M.body(412, 2, 6, 30, -1); M.body(424, 3, 8, 18, 0)
M.rest('R', 339); M.rest('L', 339)
for f, e, r in ((339, 'concern', 6), (401, 'concern_peak', 6), (410, 'concern', 5), (416, 'resolve', 6), (424, 'determined', 6)):
    M.fb(f, e, r)
# ---- S06 (425-504) turns to the tablet, LEFT index swipes the glass (contact), the tablet never moves
M.body(425, 4, 10, 8, 0); M.body(442, 8, 22, -18, 2); M.body(470, 9, 24, -22, 2); M.body(495, 8, 20, -14, 0); M.body(504, 6, 14, -4, 0)
fing = (-TAB_N * 0.8 + V((0, 0, -0.35))).normalized()
palm_dn = V((0, 0, -1))
def tab_touch(dx):
    side_v = TAB_N.cross(V((0, 0, 1))).normalized()
    return TAB_C + side_v * dx + TAB_N * 0.004
M.hand('L', 440, M.W(440, 0.25, 0.20, 0.95), fing, palm_dn, 0.0, 'low'); M.grip(440, 'L', 'relaxed')
M.hand('L', 452, tab_touch(0.07) - fing * 0.13 + TAB_N * 0.03, fing, palm_dn, 1.0, 'low'); M.grip(452, 'L', 'point')
M.hand('L', 460, tab_touch(0.07) - fing * 0.105, fing, palm_dn, 1.0, 'low')
M.hand('L', 480, tab_touch(-0.06) - fing * 0.105, fing, palm_dn, 1.0, 'low')
M.hand('L', 490, tab_touch(-0.06) - fing * 0.13 + TAB_N * 0.05, fing, palm_dn, 1.0, 'low')
M.hand('L', 506, M.W(506, 0.25, 0.20, 0.95), fing, palm_dn, 0.0, 'low'); M.grip(506, 'L', 'relaxed')
for f, e, r in ((425, 'focus', 6), (442, 'concentrate', 8), (462, 'knowing', 8), (482, 'halfsmile', 6), (496, 'determined', 6))[0:5]:
    M.fb(f, e, r)
# ---- S07 (505-605) looks from the tablet to camera-side, determined nod on "move"
M.body(530, 6, 14, -8); M.body(560, 4, 4, 18, 0); M.body(575, 4, 14, 20, 0); M.body(588, 4, 2, 20, 0); M.body(605, 3, 4, 16, 0)
for f, e, r in ((520, 'concentrate', 8), (555, 'determined', 6), (575, 'resolve', 6), (590, 'determined', 6)):
    M.fb(f, e, r)
# ---- S08-S11 (606-947) OR: seated at the head end, leaning in; hands below the table edge (out of frame)
for f in (606, 640, 700, 760, 820, 886):
    seat_hands(M, f, side=('R' if 700 < f < 800 else 'both'), fwd=0.24, out=0.17, z=0.60)   # hands on his own thighs, well clear of her head
M.body(606, 14, 22, 0); M.body(625, 15, 24, 4, 1, 3); M.body(640, 15, 26, -3, -1, -3); M.body(652, 15, 25, 3, 1, 3); M.body(665, 14, 22, -24, 0)
M.body(676, 15, 26, -2, 0, -2); M.body(690, 14, 18, -30, 2); M.body(712, 14, 20, -34, 2); M.body(735, 15, 24, -6, 0)
M.body(887, 13, 20, 0); M.body(900, 6, 6, 4, 2); M.body(915, 4, 2, 6, 0); M.body(924, 5, 10, 6, 0); M.body(934, 4, 0, 8, -2); M.body(947, 4, 2, 6, 0)
seat_hands(M, 905, fwd=0.30, out=0.14, z=0.60); seat_hands(M, 947, fwd=0.30, out=0.14, z=0.60)
# S09 (700-755): the tool cart stands at his left; his left hand lifts the sling coil from the dish and carries it to her brow
# the cart (long axis along Y) moves with everything on its top so it clears MAIN, his stool and the table; the dish slides to
# the cart's near corner (on the cart top, off the tray) within reach of his left hand
bpy.context.view_layer.update()
_dc = V((-0.30, -0.01, 0.0)); _top = []
for _o in OB:
    if _o.parent is None and _o.name not in ('OR_toolcart', 'OR_dish', 'SlingCoil'):
        _p = _o.matrix_world.translation
        if 38.30 <= _p.x <= 39.20 and 0.95 <= _p.y <= 2.15 and 0.85 <= _p.z <= 1.00: _top.append(_o)
for _o in [OB['OR_toolcart']] + _top: _o.location += _dc
OB['OR_dish'].location = V((38.27, 1.08, OB['OR_dish'].location.z - 0.018))
print('CART_TOP_MOVED', [o.name for o in _top])
bpy.context.view_layer.update()
_coil = OB['SlingCoil']; _mw = _coil.matrix_world.copy(); _coil.parent = None; _coil.matrix_world = _mw
DISH_N = OB['OR_dish'].matrix_world.translation.copy()
_fd = V((0.25, 0.35, -1.0)).normalized(); _pd = V((0.15, 0.1, -1.0))
M.hand('L', 712, DISH_N + V((0, 0, 0.12)), _fd, _pd, 1.0, 'low'); M.grip(708, 'L', 'pinch')
M.hand('L', 722, DISH_N + V((0, 0, 0.052)), _fd, _pd, 1.0, 'low')  # curled pinch closes on the coil (fingers clear of the dish)
M.hand('L', 726, DISH_N + V((0, 0, 0.065)), _fd, _pd, 1.0, 'low')
M.hand('L', 733, DISH_N + V((0, 0, 0.17)), _fd, _pd, 1.0, 'low')   # straight up out of the dish first
M.hand('L', 742, V((38.50, 1.00, 1.04)), V((0.6, -0.3, -0.7)), V((0.2, 0, -1)), 1.0, 'low')
M.hand('L', 755, V((38.58, 0.86, 1.02)), V((0.6, -0.4, -0.7)), V((0.2, 0, -1)), 1.0, 'low')
seat_hands(M, 800, side='L', fwd=0.24, out=0.17, z=0.60)
M.body(712, 18, 26, -34, 2, 0, 8); M.body(726, 18, 28, -30, 2, 0, 8); M.body(742, 16, 24, -12, 0, 0, 4)
M.fb(706, 'concentrate', 6); M.fb(726, 'focus', 6); M.fb(816, 'concentrate', 6); M.fb(832, 'focus', 6)
for f, e, r in ((606, 'focus', 6), (624, 'concentrate', 8), (640, 'squint', 6), (652, 'focus', 6), (665, 'knowing', 6), (676, 'focus', 6),
                (690, 'concentrate', 8), (712, 'halfsmile', 8), (735, 'focus', 6), (887, 'focus', 6), (900, 'exhale', 8), (914, 'relief', 8),
                (926, 'nod_ok', 6), (938, 'proud', 8)):
    M.fb(f, e, r)
# ---- S12 (948-1079) follow-up: demonstrates "raise your eyebrows" (palms lift + caricature brows), she copies
seat_hands(M, 948, z=0.76, fwd=0.32); seat_hands(M, 968, z=0.76, fwd=0.32)
M.body(948, 6, 4, 0); M.body(968, 4, 0, 6, 2); M.body(985, 2, -8, 4, 0); M.body(1005, 3, -6, 2, 0); M.body(1022, 6, 6, 8, 3); M.body(1045, 8, 8, 4, 0)
M.body(1079, 7, 6, 2, 0)
for f, z in ((988, 0.95), (998, 1.18), (1010, 1.20)):
    for s, sg in (('R', -1), ('L', 1)):
        M.hand_local(s, f, (0.34, sg * 0.22, z), (0.8, sg * 0.25, 0.3), (0, 0, 1), 1.0, 'low'); M.grip(f, s, 'flat')
seat_hands(M, 1024, z=0.76, fwd=0.32)
for f, e, r in ((948, 'warm', 6), (962, 'explain', 6), (976, 'explain_O', 6), (986, 'browsup_peak', 6), (1006, 'browsup_peak', 4), (1016, 'explain', 6),
                (1030, 'hopeful', 6), (1046, 'halfsmile', 6), (1062, 'warm', 6)):
    M.fb(f, e, r)
# ---- S14b/S15/S16/S17 (1256-1630) leaning in, nods, thumbs-up on "face"
M.body(1256, 10, 8, 4, 0); M.body(1275, 11, 10, 6, 2); M.body(1300, 10, 12, 4, 0)
M.body(1341, 6, 4, 6, 0); M.body(1356, 6, 14, 6, 0); M.body(1368, 6, 2, 6, 0); M.body(1382, 6, 12, 8, 2); M.body(1396, 6, 4, 6, 0)
M.body(1397, 6, 6, 4, 0); M.body(1430, 7, 8, 2, -2); M.body(1494, 6, 6, 0, 0)
M.body(1495, 6, 4, 4); M.body(1560, 4, 0, 8, 2); M.body(1590, 2, -4, 10, 3); M.body(1630, 3, 0, 8, 0)
seat_hands(M, 1256, z=0.76, fwd=0.32); seat_hands(M, 1560, z=0.76, fwd=0.32)
M.hand_local('R', 1578, (0.44, -0.14, 1.02), (1.0, 0.05, 0.15), (0, 0, 1), 1.0, 'low'); M.grip(1572, 'R', 'flat')   # open palm offered toward her
M.hand_local('R', 1610, (0.45, -0.13, 1.04), (1.0, 0.05, 0.15), (0, 0, 1), 1.0, 'low')
seat_hands(M, 1630, side='R', z=0.76, fwd=0.32)
for f, e, r in ((1256, 'focus', 6), (1272, 'hopeful', 8), (1288, 'knowing', 6), (1341, 'nod_ok', 6), (1356, 'proud', 6), (1372, 'warm', 6),
                (1397, 'warm', 6), (1420, 'halfsmile', 8), (1450, 'proud', 8), (1495, 'warm', 6), (1540, 'knowing', 6), (1578, 'proud_peak', 6),
                (1600, 'proud', 8)):
    M.fb(f, e, r)
# ---- S22 (2099-2183) years later, his office: sees her post, delight peak, taps the heart on the touchscreen
seat_hands(M, 2099, fwd=0.42, out=0.16, z=0.74 - M_OFFICE[2])  # desk-top rest stays at world z 0.74
M.body(2099, 8, 10, 0); M.body(2115, 9, 8, 2, 2); M.body(2130, 10, 4, 0, 0); M.body(2142, 6, -6, 0, 0); M.body(2155, 16, 6, 4, 0)
M.body(2170, 10, 2, 0, 0); M.body(2183, 8, 4, 0, 0)
fing2 = V((0.1, 1, -0.15)).normalized()
M.hand('R', 2148, M.W(2148, 0.40, -0.16, 0.76 - M_OFFICE[2]), fing2, V((0, 0, -1)), 1.0, 'low'); M.grip(2148, 'R', 'relaxed')
M.hand('R', 2156, HEART_BTN - fing2 * 0.13, fing2, V((0, 0, -1)), 1.0, 'low'); M.grip(2154, 'R', 'point')
M.hand('R', 2160, HEART_BTN - fing2 * 0.102, fing2, V((0, 0, -1)), 1.0, 'low')
M.hand('R', 2166, HEART_BTN - fing2 * 0.102, fing2, V((0, 0, -1)), 1.0, 'low')
M.hand('R', 2176, M.W(2176, 0.40, -0.16, 0.76 - M_OFFICE[2]), fing2, V((0, 0, -1)), 1.0, 'low'); M.grip(2178, 'R', 'rest')
for f, e, r in ((2099, 'focus', 6), (2112, 'hopeful', 6), (2126, 'aha', 6), (2134, 'delight_peak', 8), (2150, 'smile_peak', 6), (2166, 'proud', 6), (2178, 'warm', 6)):
    M.fb(f, e, r)
M.BLINKS = [60, 145, 200, 250, 300, 372, 430, 500, 548, 600, 640, 700, 790, 860, 898, 962, 1020, 1068, 1262, 1330, 1380, 1418, 1470,
            1515, 1560, 1620, 1700, 1820, 1950, 2040, 2108, 2140, 2172, 2230]

# ------------------------------------------------------------------ WOMAN
W_TYPE_ROT = float(os.environ.get('W_TYPE_ROT', '1.0'))
BED_LIFT = 0.115  # world targets (keyboard) given in her local frame subtract this
W_CHAIR = (20.80, 0.75, 0.14, 180); W_LIE = (40.33, 0.575, 0.82, 0, -90); W_CORR0 = (59.25, 0.3, 0, 90)
if W:
    W.stance(1, *W_CHAIR); W.stance(606, *W_LIE); W.stance(948, *W_CHAIR); W.stance(1631, *W_CORR0); W.stance(1933, W_BED.x, W_BED.y, BED_LIFT, 0)  # bedroom floor top is z 0.022; chair seat 0.507
    W.legs(1, 'sit_w'); W.legs(605, 'sit_w'); W.legs(606, 'lie'); W.legs(947, 'lie'); W.legs(948, 'sit_w'); W.legs(1630, 'sit_w')
    W.legs(1933, 'sit_wb'); W.legs(FEND, 'sit_wb')
    # corridor walk: 1631-1705 to y=3.9, stands, 1880-1932 walks on slowly
    W.STANCES.append((1631, 59.25, 0.3, 0, 90, 0)); W.STANCES.append((1705, 59.25, 3.9, 0, 90, 0))
    W.STANCES.append((1880, 59.25, 3.9, 0, 90, 0)); W.STANCES.append((1932, 59.25, 4.75, 0, 90, 0))
    W.EXTRA['walk_starts'] = [1631, 1880]
    W.walk_cycle(1631, 1705, 1.9); W.legs(1706, 'stand'); W.legs(1879, 'stand'); W.walk_cycle(1880, 1932, 1.6)
    # ptosis look: heavy lids before surgery (left heavier), lighter after; blinks complete from that baseline
    W.lid_hold = {1: (0.0, 0.0), 132: (0.0, 0.0), 133: (0.30, 0.16), 606: (1.0, 1.0), 948: (0.16, 0.10), 1341: (0.04, 0.02), 1631: (0.18, 0.06), 1933: (0.06, 0.03)}
    # S03/S04 exam (1-338): seated, listens; S04 chin up + brows up to see (the real ptosis sign)
    seat_hands(W, 1, fwd=0.24, z=0.555); seat_hands(W, 338, fwd=0.24, z=0.555)  # palms resting on her thighs
    W.body(1, 4, 2, 0); W.body(140, 4, -2, -20, 0); W.body(200, 4, -10, -30, 2); W.body(240, 4, 0, 14, 0); W.body(270, 4, -4, 8, -2)
    W.body(281, 3, -6, 4, 0); W.body(296, 2, -16, 2, 3); W.body(312, 2, -20, 0, 4); W.body(326, 2, -14, -4, 2); W.body(338, 3, -10, -2, 0)
    W.fb(1, 'stare', 2); W.fb(60, 'stare_hard', 20); W.fb(126, 'stare_hard', 2)  # HOOK: eyes wide, cannot blink
    for f, e, r in ((133, 'calm', 6), (170, 'hopeful', 8), (200, 'strain', 8), (230, 'shy', 8), (256, 'hopeful', 8), (281, 'calm', 4),
                    (292, 'strain', 6), (306, 'strain', 4), (318, 'hurt', 6), (330, 'strain', 6)):
        W.fb(f, e, r)
    # OR (606-947): asleep, eyes closed, breathing (body beats are tiny), hands at her sides under the drape
    W.rest('R', 606); W.rest('L', 606)
    for f in range(606, 948, 34): W.body(f, 0, 0, 0, 0, 1.5 * math.sin(f / 34))
    W.fb(606, 'calm', 4)
    # follow-up (948-1630): copies his brows (S12), relaxes (S14b), smiles (S15), grins (S17)
    seat_hands(W, 948, fwd=0.24, z=0.555); seat_hands(W, 1630, fwd=0.24, z=0.555)
    W.body(948, 4, 0, 0); W.body(990, 4, -4, 4, 0); W.body(1030, 3, -10, 2, 2); W.body(1052, 3, -12, 0, 2); W.body(1079, 3, -6, 0, 0)
    W.body(1256, 4, -4, 0); W.body(1278, 4, 2, 2, -2); W.body(1300, 4, 4, 0, 0)
    W.body(1341, 4, 0, 0); W.body(1360, 3, -4, 4, 2); W.body(1396, 3, -2, 6, 0); W.body(1397, 3, 0, 0); W.body(1450, 3, -4, -4, 2); W.body(1494, 3, 0, 0)
    W.body(1495, 3, -2, 0); W.body(1540, 3, -6, 4, 3); W.body(1590, 2, -4, 8, 4); W.body(1630, 3, -2, 4, 0)
    for f, e, r in ((948, 'hopeful', 6), (990, 'calm', 6), (1024, 'strain', 6), (1036, 'browsup_peak', 6), (1056, 'surprise', 6), (1070, 'shy', 6),
                    (1256, 'strain', 4), (1270, 'calm', 8), (1288, 'shy', 6), (1341, 'calm', 4), (1352, 'shy', 6), (1366, 'halfsmile', 6), (1382, 'warm', 6),
                    (1397, 'warm', 6), (1430, 'shy', 6), (1462, 'halfsmile', 6), (1495, 'halfsmile', 6), (1530, 'warm', 6), (1590, 'smile_w', 6), (1610, 'smile_w2', 8)):
        W.fb(f, e, r)
    # corridor (1631-1932): walks, slows, hears them; hunch + head bows (sad peak), walks on
    W.rest('R', 1631); W.rest('L', 1631)
    W.body(1631, 2, 2, 0); W.body(1660, 2, 4, 4); W.body(1700, 2, 0, 0); W.body(1720, 2, -2, 10, 0); W.body(1760, 2, 4, 6, 0)
    W.body(1800, 2, 2, 30, 2); W.body(1830, 3, 0, 40, 2); W.body(1860, 10, 24, 20, 4); W.body(1880, 12, 28, 6, 3); W.body(1910, 10, 22, 0, 0); W.body(1932, 9, 20, 0, 0)
    for f, e, r in ((1631, 'calm', 6), (1670, 'shy', 8), (1700, 'calm', 6), (1730, 'hurt', 8), (1770, 'calm', 6), (1800, 'hurt', 6), (1825, 'sad', 6),
                    (1850, 'hurt', 6), (1866, 'sad_peak', 8), (1890, 'sad', 8), (1915, 'hurt', 8)):
        W.fb(f, e, r)
    # bedroom (1933-2290): types her story, clicks Share, hearts arrive -> smile
    W.body(1933, 6, 14, 0); W.body(1960, 7, 18, -4, 0); W.body(2011, 8, 20, 0); W.body(2060, 8, 22, 4, 0); W.body(2100, 6, 12, 0)
    W.body(2184, 4, 4, 0); W.body(2200, 2, -8, 6, 2); W.body(2220, 2, -12, -6, -2); W.body(2238, 3, -4, 0); W.body(2262, 3, -2, 0)
    for f in range(1933, 2061, 6):
        k = (f - 1933) // 6
        for s, sg in (('R', -1), ('L', 1)):
            bob = 0.012 if (k + (s == 'L')) % 2 == 0 else 0.0
            W.hand_local(s, f, (0.40, sg * 0.10, 0.865 - BED_LIFT + bob), (1, 0, -0.35), (0, 0, -1), 1.0, 'seat', W_TYPE_ROT)
        if f == 1933: W.grip(f, 'R', 'type'); W.grip(f, 'L', 'type')
    W.hand_local('R', 2066, (0.33, -0.02, 0.858 - BED_LIFT), (1, 0.1, -0.3), (0, 0, -1), 1.0, 'seat', W_TYPE_ROT); W.grip(2062, 'R', 'point')
    W.hand_local('R', 2074, (0.33, -0.02, 0.850 - BED_LIFT), (1, 0.1, -0.3), (0, 0, -1), 1.0, 'seat', W_TYPE_ROT)
    W.hand_local('L', 2066, (0.30, 0.16, 0.86 - BED_LIFT), (1, 0, -0.35), (0, 0, -1), 1.0, 'seat', W_TYPE_ROT)
    seat_hands(W, 2110, fwd=0.26, out=0.12, z=0.58); seat_hands(W, FEND, fwd=0.26, out=0.12, z=0.58)  # lap, clear of the desk underside
    for f, e, r in ((1933, 'calm', 6), (1960, 'type_focus', 8), (1990, 'hopeful', 6), (2011, 'type_focus', 6), (2035, 'concentrate', 6), (2058, 'hopeful', 6),
                    (2075, 'shy', 8), (2100, 'calm', 6), (2184, 'surprise', 6), (2196, 'halfsmile', 6), (2210, 'halfsmile', 6), (2226, 'halfsmile', 8),
                    (2236, 'halfsmile', 4), (2244, 'halfsmile', 8), (2270, 'halfsmile', 8)):
        W.fb(f, e, r)
    W.BLINKS = [(1312, 's'), (1452, 's'), 180, 262, 330, 1000, 1110, 1180, 1270, 1352, 1410, 1480, 1530, 1600, 1650, 1720, 1790, 1845, 1910, 1960, 2030, 2090, 2150, 2214, 2250]

M.finish(FEND, 3)
if W: W.finish(FEND, 5)
print('ACTING_DONE')
exec(open(os.path.join(HERE, 'eye_anim.py')).read())
