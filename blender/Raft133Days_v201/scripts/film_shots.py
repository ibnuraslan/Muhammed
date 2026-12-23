# exec'd from film.py: stances for the whole film, then S01-S32 (raft beats: spring, fish, tuna, strips, gull, shark, tin).
# Raft space: deck top z = 0.16, bow edge x = +0.74, drying line along Y at x = -0.60 (z ~1.52-1.62).

# ---------- ship placement for the flashback (deck spot near the origin; raft hidden then) ----------
def ship_setup():
    ship.location = (0, 0, 0); ship.rotation_euler = (0, 0, 0); bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    best = None
    for xs in [i * 1.0 for i in range(-12, 13)]:
        for ys in (-6.0,):
            hit, loc, nrm, idx, ob, mw = sc.ray_cast(dg, V3((xs, ys, 80)), V3((0, 0, -1)), distance=200)
            if hit and nrm.z > 0.9 and loc.z > 4:
                if best is None or abs(xs) < abs(best.x): best = loc.copy()
    return best
DSPOT = ship_setup()
print('SHIP deck spot', DSPOT)
# MAIN stands at the rail looking out at the sea: put that deck spot at raft-space (0, 0, ship_z); the ship is shifted so
SHIP_OFF = V3((-DSPOT.x, -DSPOT.y, 0))
SHIP_DECK_Z = DSPOT.z

# ---------- stances (frame, x, y, yaw, legs) ----------
stance(1, 0.12, -0.05, 0, 'kneel')                   # S01-S14 kneeling at the bow side
stance(643, -0.12, -0.35, 180, 'stand')              # S15 at the drying line (facing -X)
stance(670, -0.12, 0.05, 180, 'stand'); stance(688, -0.12, 0.45, 180, 'stand')   # time-lapse jumps along the line
stance(705, -0.05, 0.25, 180, 'kneel')               # S16-S17 kneeling under the strips
stance(811, -0.05, 0.25, 160, 'kneel')
stance(901, -0.28, 0.72, 105, 'stand')               # S20-S21 at the post with the gull
stance(977, 0.12, -0.05, 0, 'kneel')                 # S22-S24 fishing again
stance(1106, -0.38, -0.05, 0, 'brace')               # S25 haul (standing braced)
stance(1247, -0.47, 0.05, 0, 'sitback')              # S28 knocked back onto his palms
stance(1292, -0.38, -0.45, 0, 'kneel1')              # S29 grab the tin
stance(1347, -0.12, -0.62, 0, 'stand')               # S30-S31 the tin overhead, the blows
stance(1452, 0.0, 0.2, -30, 'kneel')                 # S32 eating (shark strips on the line behind)
stance(1503, 0.0, 0.0, -90, 'stand', z=SHIP_DECK_Z)  # S33-S35 flashback on the ship deck, at the rail (facing -Y, the sea side)
stance(1646, 0.05, 0.05, 30, 'heels')                # S36-S38 alone on the raft
stance(1826, -0.22, 0.0, 0, 'kneel')                # S39-S41 by the line (present)
stance(2019, 0.05, 0.0, 30, 'heels')                 # S42 time-lapse (poses jump)
stance(2031, 0.1, -0.3, 0, 'kneel'); stance(2043, -0.2, 0.3, 180, 'stand'); stance(2055, 0.0, 0.0, 90, 'heels'); stance(2067, 0.15, 0.1, -40, 'kneel')
stance(2078, 0.05, 0.0, 20, 'heels')                 # S43 counter
stance(2126, 0.1, -0.05, 170, 'kneel')               # S44 squinting at the far horizon (-X); the bow comes up behind him (+X)
stance(2189, 0.12, -0.05, 10, 'kneel'); stance(2230, 0.12, -0.05, 0, 'kneel', interp='BEZIER'); stance(2237, 0.17, -0.05, 0, 'kneel1', interp='BEZIER')
stance(2244, 0.22, -0.05, 0, 'stand')                # S46-S47 standing, grabbing the ring
stance(410, 0.12, -0.05, 0, 'kneel', interp='BEZIER'); stance(426, 0.12, -0.05, 0, 'kneel_lean', interp='BEZIER'); stance(452, 0.12, -0.05, 0, 'kneel_lean')
stance(499, 0.08, -0.05, 0, 'kneel_lean', interp='BEZIER'); stance(512, 0.0, -0.05, 0, 'kneel')
stance(1399, -0.12, -0.62, 0, 'stand', interp='BEZIER'); stance(1405, -0.12, -0.62, 0, 'brace', interp='BEZIER'); stance(1420, -0.12, -0.62, 0, 'stand', interp='BEZIER')
stance(1430, -0.12, -0.62, 0, 'brace', interp='BEZIER'); stance(1446, -0.12, -0.62, 0, 'stand')
stance(1590, 0.0, 0.0, -90, 'stand', z=SHIP_DECK_Z, interp='BEZIER'); stance(1601, 0.0, 0.0, -90, 'brace', z=SHIP_DECK_Z)
build_stances()

# ---------- body (spine/neck/head) idle drift helper ----------
def bodies(keys):
    for k in keys: body(*k)

# ==================== S01-S05: spring out of the torch, bent into a hook ====================
T_C = local_pt(1, 0.30, 0.07, 0.90)                  # LH fist on the torch, torch upright
RL_T = hand('L', 1, T_C, swing=62, twist=0, yaw=-8)
grip(rig, 1, 'L', 'fist')
for f, dz in ((60, 0.01), (120, 0.0), (150, -0.01), (181, 0.0), (200, -0.02)):
    hand('L', f, T_C + V3((0, 0, dz)), swing=62, yaw=-8)
TORCH_UP = 0.035                                     # torch centre above the grip point
cT, aT, MhT = grip_world('L', 1, 'fist')
WT = Matrix.Translation(cT + V3((0, 0, TORCH_UP))) @ V3((0, 1, 0)).rotation_difference(V3((0, 0, 1))).to_matrix().to_4x4()
TORCH_IN = dup_tree(torch, 'Held'); hold_world(TORCH_IN, 'L', 1, WT)
TORCH_TOP = cT + V3((0, 0, TORCH_UP + 0.10))
# RH pinch pulls the spring straight up out of the tail
for f, h in ((1, 0.018), (14, 0.030), (28, 0.042), (40, 0.050), (47, 0.065)):
    hand('R', f, TORCH_TOP + V3((0, 0, h)), swing=48, twist=60, yaw=12, preset='pinch')
grip(rig, 1, 'R', 'pinch')
bodies([(1, 12, 30, -4), (24, 12, 31, -3), (47, 11, 26, -2)])
# S02 the spring pops free and lifts toward his face; S03 he studies it (squint -> concentration -> idea)
for f, p in ((62, local_pt(62, 0.30, -0.02, 1.02)), (86, local_pt(86, 0.28, -0.04, 1.06)), (106, local_pt(106, 0.27, -0.05, 1.07)), (127, local_pt(127, 0.30, -0.03, 1.02))):
    hand('R', f, p, swing=52, twist=60, yaw=14, preset='pinch')
bodies([(62, 9, 18, -2), (86, 6, 8, -4, 2), (100, 6, 10, 4, -2), (127, 8, 16, 0)])
# S04 the bend (wire straightens, then curls into a J against the torch barrel), wrist turns
for f, tw in ((140, 70), (160, 95), (178, 75)):
    hand('R', f, local_pt(f, 0.31, 0.0, 1.00), swing=55, twist=tw, yaw=10, preset='pinch')
bodies([(140, 10, 24, -3), (160, 10, 25, -2), (181, 7, 12, -4)])
# S05 present the hook to the lens; LH sets the torch down on the deck
for f, p, tw in ((196, local_pt(196, 0.42, -0.06, 1.10), 40), (214, local_pt(214, 0.46, -0.08, 1.14), 30), (225, local_pt(225, 0.44, -0.08, 1.10), 30)):
    hand('R', f, p, swing=72, twist=tw, yaw=6, preset='pinch')
T_DOWN = local_pt(222, 0.34, 0.24, DECK + 0.012)
hand('L', 212, T_C + V3((0.02, 0.08, -0.12)), swing=40, yaw=-8)
hand('L', 222, T_DOWN + V3((0, 0, 0.0)) - V3((0, 0, -0.03)), swing=10, yaw=-8)
hand('L', 236, local_pt(236, 0.17, 0.13, 0.56), swing=25, tilt=8, preset='relaxed'); grip(rig, 236, 'L', 'relaxed')
bodies([(196, 6, 6, -6, 2), (214, 4, 2, -8, 3), (225, 5, 4, -4)])
# torch: held copy until 222, deck copy after (lying on its side where the hand left it)
cT2, aT2, _ = grip_world('L', 222, 'fist')
TORCH_DECK = dup_tree(torch, 'Deck')
TORCH_DECK.location = local_pt(222, 0.36, 0.26, DECK + 0.0135); TORCH_DECK.rotation_euler = (0, math.radians(90), math.radians(20))
TORCH_DECK.parent = RR
show_between(TORCH_IN, 1, 222); show_between(TORCH_DECK, 222)
torch.location = (0, 0, -50)
# spring in the right pinch (origin at the pinched end, wire hanging down), 1 -> 225
cR, aR, MhR = grip_world('R', 1, 'pinch')
hold_world(SPRING, 'R', 1, Matrix.Translation(cR))
spring_shape(1, 0, 0); spring_shape(127, 0, 0); spring_shape(150, 1, 0); spring_shape(158, 1, 0); spring_shape(176, 0, 1); spring_shape(225, 0, 1)
show_between(SPRING, 1, 225)
set_index(SPRING, 1)
# faces S01-S05
face(1, 'focus', 4); face(18, 'concentrate'); face(34, 'focus'); face(50, 'wonder'); face(68, 'squint'); face(88, 'concentrate')
face(104, 'pursed'); face(116, 'idea', 5); face(134, 'focus'); face(152, 'strain', 5); face(166, 'concentrate'); face(184, 'proud', 6)
face(200, 'grin'); face(214, 'knowing')
blink(80, 148, (206, 'slow'))

# ==================== S06-S12: cast, small fish, bait, the big fish ====================
# hook on the line from 225; the line runs from the RH fist to the hook
grip(rig, 225, 'R', 'fist')
for f, p in ((225, local_pt(225, 0.36, -0.14, 0.92)), (236, local_pt(236, 0.06, -0.22, 0.72)), (248, local_pt(248, 0.50, -0.16, 1.02)),
             (262, local_pt(262, 0.48, -0.15, 0.95)), (290, local_pt(290, 0.50, -0.15, 0.88)), (305, local_pt(305, 0.50, -0.15, 0.86))):
    hand('R', f, p, swing=60, twist=10, yaw=0)
bodies([(225, 8, 14, -6), (236, 2, 18, -10, 0, -8), (248, 14, 20, -4, 0, 6), (262, 12, 24, -2), (305, 13, 26, -2)])
cR2, aR2, MhR2 = grip_world('R', 225, 'fist')
hold_world(E_LH, 'R', 225, Matrix.Translation(cR2))
show_between(LINE, 225, 548)
key_hide(LINE, 977, False); key_hide(LINE, 1200, True)
set_index(LINE, 0)
HOOK.parent = E_LE; HOOK.location = (0, 0, 0)
show_between(HOOK, 225, 548)
key_hide(HOOK, 977, False); key_hide(HOOK, 1200, True)
# far end: hangs, flies, splashes, sinks
LANDA = V3((1.65, -0.40, -0.10))
key_loc(E_LE, 225, cR2 + V3((0, 0, -0.22))); key_loc(E_LE, 236, cR2 + V3((-0.25, -0.05, -0.30)))
key_loc(E_LE, 248, cR2 + V3((0.25, 0, 0.05))); key_loc(E_LE, 258, (1.20, -0.32, 0.55)); key_loc(E_LE, 268, LANDA)
key_loc(E_LE, 290, LANDA + V3((-0.05, 0, -0.16))); key_loc(E_LE, 300, LANDA + V3((-0.08, 0.0, -0.18)))
line_sag(225, 0.0); line_sag(268, -0.05); line_sag(290, -0.02)
splash('SplashCast', LANDA, 268, n=14, spread=0.15, up=0.6, size=0.010); ripple('RipCast', LANDA + V3((0, 0, 0.02)), 268, 0.22, 30)
# small fish darts in and bites (296), yanked out (312), dangles
SF = dup_tree(sfish, 'Bait'); set_index(SF, 3)
SF.rotation_mode = 'XYZ'
key_loc(SF, 275, (2.30, -0.95, -0.24), (0, 0, 40)); key_loc(SF, 288, (1.85, -0.62, -0.22), (0, 0, 52)); key_loc(SF, 296, LANDA + V3((-0.07, -0.03, -0.21)), (0, 0, 60))
wiggle(SF, 275, 296, axis=2, amp=14, period=8, base=(0, 0, 50))
# from 296 the fish rides the line end (parent switch via a held copy)
SF2 = dup_tree(sfish, 'Hooked'); set_index(SF2, 3)
SF2.parent = E_LE; SF2.location = (0, 0, -0.03); SF2.rotation_euler = (math.radians(90), 0, 0)
wiggle(SF2, 296, 340, axis=1, amp=28, period=9, base=(90, 0, 0))
wiggle(SF2, 340, 452, axis=1, amp=10, period=24, base=(90, 0, 0))
show_between(SF, 275, 296); show_between(SF2, 296, 452 + 1)
sfish.location = (0, 0, -50)
# yank: the line end leaps out with the fish and swings below the raised fist
for f, p in ((308, local_pt(308, 0.50, -0.15, 0.95)), (320, local_pt(320, 0.46, -0.26, 1.10)), (335, local_pt(335, 0.44, -0.27, 1.12)),
             (348, local_pt(348, 0.42, -0.25, 1.08)), (380, local_pt(380, 0.42, -0.25, 1.06)), (410, local_pt(410, 0.44, -0.22, 1.04))):
    hand('R', f, p, swing=75, twist=10)
key_loc(E_LE, 306, LANDA + V3((-0.12, 0, -0.14))); key_loc(E_LE, 312, (1.25, -0.30, 0.25))
sc.frame_set(330); cH = grip_world('R', 330, 'fist')[0]
key_loc(E_LE, 322, cH + V3((0.08, 0.02, -0.26))); key_loc(E_LE, 334, cH + V3((-0.03, -0.01, -0.29)))
for f in range(348, 410, 12):
    c_ = grip_world('R', f, 'fist')[0]; key_loc(E_LE, f, c_ + V3((0.02 * math.sin(f * 0.2), 0.015 * math.cos(f * 0.17), -0.28)))
splash('SplashYank', LANDA + V3((-0.12, 0, 0)), 309, n=22, spread=0.22, up=1.0, size=0.012)
bodies([(308, 10, 22, -2), (320, 2, -4, -4, 3), (335, 0, -8, -6, 4), (348, 2, -2, -2), (380, 3, 0, 4, -2), (410, 6, 8, 0)])
face(275, 'focus'); face(290, 'hopeful'); face(312, 'jawdrop', 4); face(320, 'joy', 5); face(336, 'laugh', 6); face(352, 'grin')
face(370, 'knowing'); face(390, 'sly'); face(410, 'focus')
blink(300, 362, 400)
# S10: lowers the bait over the edge; it drops in (442) and sinks
for f, p in ((426, local_pt(426, 0.55, -0.14, 0.78)), (442, local_pt(442, 0.60, -0.15, 0.62)), (470, local_pt(470, 0.60, -0.15, 0.60)), (499, local_pt(499, 0.60, -0.15, 0.62))):
    hand('R', f, p, swing=55, twist=10)
DROPB = V3((0.98, -0.30, -0.10))
c_ = grip_world('R', 426, 'fist')[0]; key_loc(E_LE, 426, c_ + V3((0.03, 0, -0.28)))
key_loc(E_LE, 442, DROPB); key_loc(E_LE, 470, DROPB + V3((0.15, -0.1, -0.30))); key_loc(E_LE, 490, DROPB + V3((0.25, -0.15, -0.35)))
splash('SplashBait', DROPB, 442, n=12, spread=0.12, up=0.5, size=0.009); ripple('RipBait', DROPB + V3((0, 0, 0.02)), 442, 0.2, 30)
bodies([(426, 14, 30, -2), (452, 18, 36, -2), (499, 18, 38, 0)])
face(426, 'focus'); face(446, 'pursed'); face(462, 'hopeful'); face(480, 'squint'); face(492, 'jawdrop', 4)
# S11: the big fish (tuna/dorado) rises out of the teal and strikes (490)
TU = dup_tree(tuna, 'Big'); set_index(TU, 4)
TU.rotation_mode = 'XYZ'
key_loc(TU, 452, (1.9, -1.4, -1.0), (-30, 0, 120)); key_loc(TU, 476, (1.45, -0.75, -0.50), (-28, 0, 128)); key_loc(TU, 490, DROPB + V3((0.25, -0.2, -0.38)), (-20, 0, 135))
wiggle(TU, 452, 490, axis=1, amp=10, period=12, base=(-26, 0, 128))
splash('SplashStrike', DROPB + V3((0.25, -0.15, 0)), 492, n=24, spread=0.3, up=1.1, size=0.014)
# S12 haul: both fists on the line, leaning back; the fish breaks the surface and lands on the planks (530)
grip(rig, 499, 'L', 'fist')
for f, pr, pl in ((499, (0.55, -0.15, 0.70), (0.62, -0.02, 0.72)), (508, (0.30, -0.15, 0.80), (0.48, -0.03, 0.82)), (518, (0.18, -0.16, 0.86), (0.40, -0.04, 0.86)),
                  (528, (0.10, -0.16, 0.90), (0.33, -0.05, 0.90)), (536, (0.10, -0.16, 0.92), (0.30, -0.05, 0.92))):
    hand('R', f, local_pt(f, *pr), swing=62, twist=10); hand('L', f, local_pt(f, *pl), swing=64, twist=0)
bodies([(499, 16, 30, -2), (508, -4, 10, -4, 0, -6), (518, -10, 4, -4, 0, 6), (528, -6, 10, -2), (536, 4, 20, 0)])
TU_DECK = V3((0.48, -0.50, DECK + 0.13))
key_loc(TU, 499, DROPB + V3((0.22, -0.18, -0.32)), (-20, 0, 135)); key_loc(TU, 512, (1.05, -0.45, 0.25), (0, 40, 160))
key_loc(TU, 522, (0.78, -0.48, 0.55), (0, 70, 175)); key_loc(TU, 530, TU_DECK, (0, 90, 180))
for f in range(499, 530, 2):
    pass
wiggle(TU, 530, 560, axis=2, amp=12, period=8, base=(0, 90, 180), step=2)
key_loc(TU, 560, TU_DECK, (0, 90, 180))
for f in range(499, 531, 3):
    c_ = grip_world('R', min(f, 536), 'fist')[0]
for f, p in ((499, DROPB + V3((0.22, -0.18, -0.28))), (512, V3((1.05, -0.45, 0.30))), (522, V3((0.80, -0.48, 0.62))), (530, TU_DECK + V3((0.2, 0, 0.05)))):
    key_loc(E_LE, f, p)
splash('SplashHaul', V3((1.05, -0.45, -0.10)), 510, n=30, spread=0.35, up=1.3, size=0.015)
splash('SplashDeck', TU_DECK + V3((0, 0, -0.1)), 530, n=16, spread=0.25, up=0.6, size=0.010)
face(499, 'strain', 4); face(510, 'puff'); face(520, 'strain'); face(530, 'joy', 5)
blink(540)
show_between(TU, 452, 680)
tuna.location = (0, 0, -50)
# the line is let go after the landing (end rests on the fish, hand releases at 545 -> rest)
grip(rig, 545, 'L', 'relaxed')

# ==================== S13-S16: knife, strips, drying line, sun ====================
KN = dup_tree(knife, 'Held'); set_index(KN, 0)
grip(rig, 536, 'R', 'fist')
STRIPS_FISH = []
FS = TU_DECK + V3((0.0, 0.0, 0.10))
for f, dy, dz in ((536, -0.30, 0.18), (545, -0.30, 0.06), (556, 0.12, 0.07), (562, -0.25, 0.08), (571, 0.12, 0.07), (577, -0.20, 0.08), (586, 0.15, 0.08)):
    hand('R', f, FS + V3((-0.05, dy, dz)), swing=80, twist=-70, yaw=-10)
hand('L', 536, local_pt(536, 0.17, 0.13, 0.56), swing=25, tilt=8, preset='relaxed')
bodies([(536, 20, 40, -8), (556, 22, 42, -10), (586, 20, 40, -6)])
cK, aK, MhK = grip_world('R', 536, 'fist')
WK = Matrix.Translation(cK) @ V3((1, 0, 0)).rotation_difference(aK).to_matrix().to_4x4()
hold_world(KN, 'R', 536, WK)
show_between(KN, 536, 640)
KN_DECK = dup_tree(knife, 'Deck'); KN_DECK.parent = RR
KN_DECK.location = local_pt(640, 0.30, -0.30, DECK + 0.02); KN_DECK.rotation_euler = (0, 0, math.radians(30))
show_between(KN_DECK, 640)
for f, p in ((600, FS + V3((-0.15, -0.35, 0.25))), (625, local_pt(625, 0.30, -0.28, 0.40)), (640, KN_DECK.location + V3((0, 0, 0.03)))):
    hand('R', f, p, swing=50, twist=-40)
knife.location = (0, 0, -50)
for k, (f, y) in enumerate(((556, 0.20), (566, 0.08), (576, -0.04), (586, -0.16), (596, -0.28))):
    st = strip_mesh('Strip%d' % k); st.parent = RR
    end = V3((TU_DECK.x - 0.24 - 0.012 * k, TU_DECK.y + y * 0.8 - 0.02, DECK + 0.012))
    key_loc(st, f, TU_DECK + V3((-0.02, y * 0.5, -0.05)), (0, 0, 8 * k)); key_loc(st, f + 8, end, (0, 0, -20 + 12 * k))
    show_between(st, f, 700); STRIPS_FISH.append(st); set_index(st, 5)
face(536, 'focus'); face(554, 'concentrate'); face(570, 'focus'); face(590, 'proud'); face(606, 'knowing', 5); face(622, 'grin')
blink(600)
# S15: strips hung over the line: one drape on camera (RH), then a time-lapse burst fills the line
HANG = []
for k in range(7):
    u = 0.12 + 0.12 * k
    hs = hang_strip_mesh('Hang%d' % k); hs.parent = RR; hs.location = on_line(u); hs.rotation_euler = (0, 0, math.radians(90))
    set_index(hs, 5); HANG.append(hs)
show_between(HANG[3], 662, 1503); show_between(HANG[4], 676, 1503); show_between(HANG[2], 682, 1503); show_between(HANG[5], 688, 1503)
show_between(HANG[1], 694, 1503); show_between(HANG[6], 698, 1503); show_between(HANG[0], 702, 1503)
grip(rig, 643, 'R', 'pinch'); grip(rig, 643, 'L', 'relaxed')
P3 = on_line(0.48)
for f, p in ((643, local_pt(643, 0.25, -0.20, 1.10)), (656, P3 + V3((0.03, 0, 0.02))), (662, P3 + V3((0.02, 0, 0.01))), (668, local_pt(668, 0.22, -0.18, 1.10))):
    hand('R', f, p, swing=95, twist=20, preset='pinch')
hand('L', 643, local_pt(643, 0.05, 0.22, 0.95), swing=15, preset='relaxed')
# the strip carried by the pinch until it lands on the line at 662
SC = strip_mesh('StripCarry'); set_index(SC, 5)
cP, aP, _ = grip_world('R', 643, 'pinch')
hold_world(SC, 'R', 643, Matrix.Translation(cP + V3((0, 0, -0.10))) @ Matrix.Rotation(math.radians(90), 4, 'X'))
show_between(SC, 643, 662)
for f, (u, z) in ((676, (0.58, 0)), (688, (0.30, 0)), (700, (0.70, 0))):
    pass
# jump-cut poses along the line during the burst (sun sweeps); the hand is on the line at each pose
for f, u in ((670, 0.36), (682, 0.24), (694, 0.60)):
    hand('R', f, on_line(u) + V3((0.03, 0, 0.01)), swing=95, twist=20, preset='pinch')
    hand('L', f, local_pt(f, 0.05, 0.22, 0.95), swing=15, preset='relaxed')
bodies([(643, 0, -12, 0), (656, -4, -20, 4), (668, 0, -10, 0), (682, -4, -22, 0), (700, 0, -8, 0)])
face(643, 'focus'); face(656, 'concentrate'); face(668, 'proud'); face(684, 'squint_up'); face(696, 'grin')
STRIP_DRY_F = (712, 745)
strip_dry(705, 0.0); strip_dry(745, 1.0)
# S16-S17 kneeling under the strips: squint at the sun, sniff, eyes follow the scent up
rest_hands(705)
bodies([(705, 0, -18, 6, 2), (725, 0, -24, -4, -2), (751, 2, -10, 10), (775, 0, -20, 14, 3), (811, 0, -26, 6)])
face(705, 'squint_up'); face(720, 'tired'); face(734, 'squint_up'); face(751, 'sniff', 5); face(764, 'wonder'); face(778, 'sniff'); face(792, 'idea', 5)
blink(716, 770)

# ==================== S18-S21: the bird ====================
POST_TOP = V3((-0.60, 1.12, 0.12 + 1.55))
GF = dup_tree(gull_fly, 'Fly'); set_index(GF, 6)
GF.rotation_mode = 'XYZ'
for f, p, r in ((811, (1.9, 3.3, 2.8), (0, 0, -150)), (830, (1.1, 2.6, 2.4), (8, 0, -148)), (846, (0.1, 1.6, 2.0), (12, 0, -152)), (856, POST_TOP + V3((0.15, 0.10, 0.12)), (25, 0, -160))):
    key_loc(GF, f, p, r)
wiggle(GF, 811, 856, axis=1, amp=9, period=30, base=(10, 0, -150))
show_between(GF, 811, 857)
gull_fly.location = (0, 0, -50)
GS = dup_tree(gull, 'Perch'); set_index(GS, 6); GS.rotation_mode = 'XYZ'; GS.parent = RR
key_loc(GS, 857, POST_TOP + V3((0, 0, 0.0)), (0, 0, 200)); key_loc(GS, 880, POST_TOP, (0, 0, 215)); key_loc(GS, 900, POST_TOP, (0, 0, 205))
for f in (865, 872, 890, 896):
    key_loc(GS, f, POST_TOP, (6 if f % 2 else -4, 0, 210))   # pecks / head bobs (body tilt)
show_between(GS, 857, 912)
gull.location = (0, 0, -50)
bodies([(811, 0, -20, 30, 2), (830, 0, -24, 40), (856, 0, -18, 46, 2), (866, 0, -12, 40), (885, 2, -14, 44, -3), (900, 4, -16, 30)])
face(811, 'neutral'); face(824, 'wonder'); face(842, 'surprise', 5); face(858, 'sly', 6); face(870, 'grin'); face(882, 'lick', 5); face(892, 'sly')
blink(850, 895)
rest_hands(811)
# S20 both fists close round the gull (912) from behind, S21 holds it at chest level
grip(rig, 901, 'R', 'cup'); grip(rig, 901, 'L', 'cup')
G_C = POST_TOP + V3((0, 0, 0.15))
for f, dr, dl in ((901, (0.05, -0.30, -0.30), (0.05, 0.30, -0.30)), (910, (0.06, -0.12, -0.04), (0.06, 0.12, -0.04)), (914, (0.04, -0.09, -0.02), (0.04, 0.09, -0.02))):
    pass
WRK = []
sR = stance_at(905); yaw = math.radians(sR[3])
fwd = V3((math.cos(yaw), math.sin(yaw), 0)); lef = V3((-math.sin(yaw), math.cos(yaw), 0))
for f, k, z in ((901, 0.30, -0.35), (910, 0.11, -0.03), (914, 0.085, -0.02), (933, 0.085, -0.02)):
    hand('R', f, G_C - lef * k + V3((0, 0, z)) - fwd * 0.04, swing=110, twist=80, preset='cup')
    hand('L', f, G_C + lef * k + V3((0, 0, z)) - fwd * 0.04, swing=110, twist=80, preset='cup')
CHEST = local_pt(955, 0.38, 0.0, 1.30)
for f, z in ((945, 0.0), (960, -0.01), (977, 0.0)):
    hand('R', f, CHEST - lef * 0.085 + V3((0, 0, z)), swing=80, twist=80, preset='cup')
    hand('L', f, CHEST + lef * 0.085 + V3((0, 0, z)), swing=80, twist=80, preset='cup')
GH = dup_tree(gull, 'Held'); set_index(GH, 6)
cg = (grip_world('R', 914, 'cup')[0] + grip_world('L', 914, 'cup')[0]) / 2
hold_world(GH, 'R', 914, Matrix.Translation(cg - V3((0, 0, 0.17))) @ Matrix.Rotation(math.radians(200 - 90 + sR[3] * 0 + 110), 4, 'Z'))
show_between(GH, 912, 977)
bodies([(901, 0, -30, 10), (914, 0, -32, 6), (933, 4, -6, 4), (955, 2, 4, -6, 3), (977, 2, 0, 4, -2)])
face(901, 'focus', 4); face(912, 'strain', 4); face(924, 'surprise'); face(936, 'joy', 5); face(948, 'grin'); face(960, 'proud_peak', 5) if 'proud_peak' in EXPR else face(960, 'proud')
face(970, 'sly')
blink(940)

# ==================== S22-S28: the shark ====================
grip(rig, 977, 'R', 'fist'); grip(rig, 977, 'L', 'relaxed')
for f, p in ((977, local_pt(977, 0.42, -0.14, 0.95)), (995, local_pt(995, 0.58, -0.15, 0.70)), (1010, local_pt(1010, 0.60, -0.15, 0.62)),
             (1040, local_pt(1040, 0.58, -0.15, 0.66)), (1065, local_pt(1065, 0.58, -0.15, 0.66)), (1080, local_pt(1080, 0.55, -0.15, 0.75)), (1100, local_pt(1100, 0.52, -0.15, 0.80))):
    hand('R', f, p, swing=58, twist=10)
hand('L', 977, local_pt(977, 0.17, 0.13, 0.56), swing=25, tilt=8, preset='relaxed')
# re-grip the line (the hand end follows the RH fist again from 977)
BAIT2 = strip_mesh('BaitStrip', L=0.12); BAIT2.parent = E_LE; BAIT2.location = (0, 0, -0.05); BAIT2.rotation_euler = (math.radians(90), 0, 0)
set_index(BAIT2, 5); show_between(BAIT2, 977, 1080)
DROPS = V3((1.10, -0.40, -0.10))
c_ = grip_world('R', 977, 'fist')[0]; key_loc(E_LE, 977, c_ + V3((0.05, 0, -0.25)))
key_loc(E_LE, 1010, DROPS); key_loc(E_LE, 1040, DROPS + V3((0.2, -0.1, -0.45))); key_loc(E_LE, 1075, DROPS + V3((0.35, -0.2, -0.6)))
splash('SplashBait2', DROPS, 1010, n=12, spread=0.12, up=0.5, size=0.009); ripple('RipBait2', DROPS + V3((0, 0, 0.02)), 1010, 0.2, 30)
bodies([(977, 8, 20, -2), (1010, 16, 34, -2), (1030, 10, 10, -20, 0), (1050, 8, 4, -24, 3), (1065, 14, 30, -4), (1100, 10, 24, 0)])
face(977, 'focus'); face(994, 'knowing'); face(1010, 'hopeful'); face(1024, 'neutral'); face(1036, 'surprise', 4); face(1044, 'jawdrop', 6); face(1062, 'fear', 5)
face(1080, 'jawdrop', 4); face(1092, 'determined')
blink(1000, 1070)
# the shark: fin circles (S23), rises and takes the bait (S24, 1078), hauled (S25), slides onto the raft (S26, 1188)
SK = dup_tree(shark, 'Sea'); set_index(SK, 7); SK.rotation_mode = 'XYZ'
for f, ang in ((1019, 200), (1040, 235), (1065, 270)):
    a = math.radians(ang); p = (DROPS.x + 2.5 * math.cos(a) + 3.5, DROPS.y + 2.5 * math.sin(a) + 0.5, -0.50)
    key_loc(SK, f, p, (0, 0, ang + 90))
key_loc(SK, 1078, DROPS + V3((0.35, -0.2, -0.45)), (-10, 0, 160))
wiggle(SK, 1019, 1078, axis=1, amp=5, period=40, base=(0, 0, 200))
splash('SplashShark', DROPS + V3((0.35, -0.2, 0)), 1078, n=34, spread=0.45, up=1.5, size=0.017)
# haul (both fists), the shark thrashing at the surface toward the raft
grip(rig, 1106, 'L', 'fist')
for f, pr, pl in ((1106, (0.55, -0.14, 0.95), (0.70, -0.02, 1.00)), (1120, (0.35, -0.14, 1.00), (0.62, -0.02, 1.05)), (1134, (0.55, -0.14, 0.98), (0.40, -0.03, 1.02)),
                  (1148, (0.32, -0.14, 1.00), (0.62, -0.02, 1.04)), (1162, (0.55, -0.14, 0.98), (0.40, -0.03, 1.00)), (1176, (0.38, -0.14, 0.98), (0.58, -0.02, 1.00))):
    hand('R', f, local_pt(f, *pr), swing=70, twist=10); hand('L', f, local_pt(f, *pl), swing=72)
bodies([(1106, -6, 10, -4, 0, -6), (1120, -12, 6, -2, 0, 6), (1134, -4, 12, -4, 0, -6), (1148, -12, 6, -2, 0, 6), (1162, -4, 12, -4), (1176, -8, 14, 0)])
for f, p, r in ((1106, (1.9, -0.6, -0.15), (-8, 0, 170)), (1130, (1.55, -0.45, -0.05), (10, 0, 186)), (1150, (1.25, -0.35, -0.02), (-12, 0, 172)), (1176, (0.98, -0.25, 0.02), (5, 0, 182))):
    key_loc(SK, f, p, r)
wiggle(SK, 1106, 1176, axis=1, amp=22, period=10, base=(0, 0, 180))
for f in range(1106, 1177, 10):
    c_ = None
for f, p in ((1106, V3((1.75, -0.55, 0.05))), (1130, V3((1.40, -0.42, 0.10))), (1150, V3((1.10, -0.33, 0.12))), (1176, V3((0.85, -0.25, 0.15)))):
    key_loc(E_LE, f, p)
for k, f in enumerate((1112, 1138, 1160)):
    splash('SplashThrash%d' % k, V3((1.6 - 0.3 * k, -0.5 + 0.1 * k, -0.1)), f, n=18, spread=0.35, up=1.1, size=0.014, seed=k)
face(1106, 'strain', 4); face(1118, 'fear'); face(1130, 'strain'); face(1144, 'puff'); face(1156, 'fear'); face(1168, 'strain')
# S26 slides up over the edge onto the planks; S27 thrash + snap (jaws stop short of his shin); S28 he falls back
SK_DECK = V3((0.48, -0.10, DECK + 0.03))
for f, p, r in ((1188, (0.78, -0.12, DECK + 0.08), (-10, 0, 35)), (1200, SK_DECK, (0, 0, 8)), (1215, SK_DECK, (0, 0, 4))):
    key_loc(SK, f, p, r)
splash('SplashSlide', V3((0.74, -0.15, 0.1)), 1186, n=26, spread=0.3, up=0.9, size=0.013)
show_between(SK, 1019, 1452 + 1)
shark.location = (0, 0, -50)
# thrash on the deck: yaw swings, the head end reaches toward him (stays >= 0.15 m from his shin)
for f, yw, xo in ((1222, -14, 0.0), (1228, 16, 0.02), (1232, -20, 0.03), (1238, 12, 0.0), (1244, -10, 0.02), (1252, 8, 0.01), (1262, -4, 0.0), (1292, 0, 0.0)):
    key_loc(SK, f, SK_DECK + V3((xo, 0, 0.0)), (0, 0, yw))
wiggle(SK, 1215, 1300, axis=1, amp=7, period=7, base=(0, 0, 0))
for k, f in enumerate((1222, 1232, 1244)):
    splash('SplashDeckT%d' % k, SK_DECK + V3((0.1, 0.35 - 0.3 * k, 0)), f, n=14, spread=0.25, up=0.7, size=0.010, seed=10 + k)
grip(rig, 1176, 'R', 'relaxed'); grip(rig, 1176, 'L', 'relaxed')
for f, z in ((1190, 0.95), (1215, 0.98)):
    hand('R', f, local_pt(f, 0.30, -0.22, z), swing=40); hand('L', f, local_pt(f, 0.30, 0.22, z), swing=40)
hand('R', 1240, local_pt(1240, 0.25, -0.25, 1.05), swing=60, twist=60, preset='relaxed'); hand('L', 1240, local_pt(1240, 0.25, 0.25, 1.05), swing=60, twist=60, preset='relaxed')
bodies([(1190, 4, 20, -2), (1215, -4, 18, 0), (1232, -12, 10, -6, 3), (1246, -14, 8, 4, -3)])
face(1188, 'surprise', 4); face(1200, 'fear', 5); face(1222, 'jawdrop', 4); face(1234, 'fear', 5)
# fall back onto both palms (1247): palms planted behind on the deck
grip(rig, 1247, 'R', 'flat'); grip(rig, 1247, 'L', 'flat')
for f in (1250, 1292):
    hand('R', f, local_pt(f, -0.26, -0.20, DECK + 0.03), swing=-25, twist=0, preset='relaxed')
    hand('L', f, local_pt(f, -0.26, 0.20, DECK + 0.03), swing=-25, twist=0, preset='relaxed')
bodies([(1250, -6, 2, 0), (1262, -4, 4, 6, 3), (1276, -2, 6, -4, -2), (1292, 0, 8, 0)])
face(1250, 'fear', 3); face(1262, 'jawdrop', 6); face(1276, 'fury', 5); face(1286, 'determined')
blink(1270)

# ==================== S29-S32: the water container, the blows, eating ====================
TIN_DECK = V3((-0.40, -0.86, DECK))
TIN_D = dup_tree(tin, 'Deck'); TIN_D.parent = RR; TIN_D.location = TIN_DECK; TIN_D.rotation_euler = (0, 0, math.radians(20)); set_index(TIN_D, 8)
show_between(TIN_D, 1, 1332)
TIN_TOP = TIN_DECK + V3((0, 0, 0.345))
grip(rig, 1292, 'R', 'relaxed'); grip(rig, 1320, 'R', 'relaxed'); grip(rig, 1332, 'R', 'fist')
hand('R', 1300, TIN_TOP + V3((-0.02, -0.02, 0.20)), swing=60, twist=0)
hand('R', 1322, TIN_TOP + V3((0.0, 0.0, 0.04)), swing=78, twist=-80)
hand('R', 1332, TIN_TOP + V3((0.0, 0.0, 0.0)), swing=80, twist=-80)
hand('L', 1300, local_pt(1300, 0.20, 0.16, 0.58), swing=25, tilt=8, preset='relaxed')
bodies([(1292, 10, 26, -14), (1320, 18, 34, -18), (1340, 10, 20, -8)])
TIN_H = dup_tree(tin, 'Held'); set_index(TIN_H, 8)
cTn, aTn, MhTn = grip_world('R', 1332, 'fist')
hold_world(TIN_H, 'R', 1332, Matrix.Translation(cTn - V3((0, 0, 0.345))) @ Matrix.Rotation(math.radians(20 + stance_at(1332)[3]), 4, 'Z'))
show_between(TIN_H, 1332, 1452)
tin.location = (0, 0, -50)
face(1292, 'fury'); face(1306, 'determined'); face(1320, 'focus'); face(1334, 'fury', 5)
# overhead (S30) and two blows (1405, 1430) landing on the shark's head
SK_HEAD = SK_DECK + V3((-0.02, -0.66, 0.24))
for f, p, sw in ((1347, local_pt(1347, 0.25, -0.20, 1.10), 80), (1362, local_pt(1362, 0.22, -0.32, 1.70), 140), (1385, local_pt(1385, 0.20, -0.36, 1.90), 150),
                 (1399, local_pt(1399, 0.20, -0.36, 1.92), 152)):
    hand('R', f, p, swing=sw, twist=-80)
hand('L', 1347, local_pt(1347, 0.12, 0.25, 0.95), swing=20, preset='relaxed')
hand('L', 1399, local_pt(1399, 0.20, 0.30, 1.05), swing=40, preset='relaxed')
for k, fi in enumerate((1405, 1430)):
    hand('R', fi - 6, local_pt(fi - 6, 0.22, -0.34, 1.88), swing=150, twist=-80)
    hand('R', fi, SK_HEAD + V3((0, 0, 0.36)), swing=80, twist=-80)
    hand('R', fi + 8, SK_HEAD + V3((0, 0, 0.50)), swing=90, twist=-80)
    splash('SplashBlow%d' % k, SK_HEAD + V3((0, 0, 0.02)), fi, n=22, spread=0.3, up=1.0, size=0.012, seed=30 + k)
hand('R', 1450, local_pt(1450, 0.30, -0.22, 0.95), swing=45, twist=-60)
bodies([(1347, 2, 10, -6), (1385, -10, -10, -4), (1399, -12, -8, 0), (1405, 22, 30, -6), (1418, -6, 0, 0), (1430, 22, 30, -6), (1446, 4, 14, 0)])
face(1347, 'fury'); face(1366, 'angry'); face(1386, 'fury', 4); face(1404, 'strain', 3); face(1414, 'fury'); face(1429, 'strain', 3); face(1440, 'tired')
blink(1395, 1446)
# S32: eating a bitten strip (RH pinch), chewing; dark shark strips on the line behind
grip(rig, 1452, 'R', 'pinch'); grip(rig, 1452, 'L', 'relaxed')
for f, d in ((1452, 0.16), (1466, 0.11), (1478, 0.10), (1492, 0.12), (1503, 0.12)):
    hand('R', f, local_pt(f, 0.26 + d * 0.3, -0.05, 1.20), swing=88, twist=40, preset='pinch')
rest_hands(1452, r_up=0.56)
hand('R', 1452, local_pt(1452, 0.31, -0.05, 1.20), swing=88, twist=40, preset='pinch'); grip(rig, 1452, 'R', 'pinch')
EAT = strip_mesh('EatStrip', L=0.12, mat=M_SHSTRIP); set_index(EAT, 9)
cE, aE, _ = grip_world('R', 1452, 'pinch')
hold_world(EAT, 'R', 1452, Matrix.Translation(cE + V3((0, 0, -0.05))) @ Matrix.Rotation(math.radians(90), 4, 'X'))
show_between(EAT, 1452, 1503)
SHANG = []
for k in range(4):
    hs = hang_strip_mesh('SharkHang%d' % k, L=0.34, W=0.05, mat=M_SHSTRIP); hs.parent = RR; hs.location = on_line(0.20 + 0.18 * k) + V3((0, 0.03, 0))
    hs.rotation_euler = (0, 0, math.radians(90)); set_index(hs, 9); SHANG.append(hs); show_between(hs, 1452, 1503)
bodies([(1452, 4, 6, -8, 2), (1462, 4, 4, -6, -2), (1474, 4, 8, -10, 3), (1488, 4, 2, -4, -2), (1503, 4, 4, -6)])
for i, f in enumerate(range(1452, 1500, 8)):
    face(f, 'chew1' if i % 2 == 0 else 'chew2', 4)
face(1474, 'disgust', 4); face(1484, 'shrug', 4); face(1494, 'content', 4)
blink(1468)
print('SHOTS_A_DONE')
