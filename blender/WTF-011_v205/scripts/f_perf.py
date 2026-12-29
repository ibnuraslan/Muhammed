# exec'd from film.py after f_setup: performances + story props for WTF-011 (beats from director/plans/WTF-011_PLAN.md,
# frames = 1 + round(VO word time x 60)). Rigs face +X at yaw 0.
from actor import child_of, follow
mA, wA, oA = ACTORS['MAIN'], ACTORS['WOMAN'], ACTORS['OLDER']
EXTRA = {
    'alarm': {'eyes_wide': 0.65, 'brows_up': 0.6, 'vis_O': 0.65, 'surprised': 0.8}, 'startle': {'eyes_wide': 0.6, 'brows_up': 0.6, 'vis_O': 0.55, 'surprised': 0.6},
    'dread': {'eyes_wide': 0.6, 'brows_sad': 0.7, 'brows_up': 0.4, 'vis_M': 0.3}, 'curious': {'brows_up': 0.55, 'smile': 0.15, 'vis_M': 0.2},
    'puzzled': {'brows_up': 0.35, 'brows_angry': 0.3, 'frown': 0.35, 'vis_M': 0.3}, 'smirk': {'smile_L': 1.1, 'brows_up': 0.45, 'happy': 0.35, 'smile': 0.3},
    'freeze': {'smile_L': 0.35, 'eyes_wide': 0.35, 'brows_up': 0.35}, 'content': {'smile': 0.55, 'brows_up': 0.2},
    'sneaky': {'brows_down': 0.55, 'smile_L': 0.5, 'vis_M': 0.2}, 'peer': {'brows_down': 0.7, 'brows_angry': 0.2, 'vis_M': 0.25},
    'talk_a': {'vis_A': 0.55, 'smile': 0.35, 'brows_up': 0.35}, 'talk_o': {'vis_O': 0.45, 'smile': 0.25, 'brows_up': 0.2},
    'talk_e': {'vis_E': 0.45, 'smile': 0.4, 'brows_up': 0.3}, 'urgent_a': {'vis_A': 0.6, 'brows_up': 0.55, 'eyes_wide': 0.35},
    'urgent_o': {'vis_O': 0.55, 'brows_sad': 0.4, 'eyes_wide': 0.35}, 'listen': {'brows_up': 0.45, 'smile_L': 0.6, 'eyes_wide': 0.2},
    'o_surp': {'eyes_wide': 0.6, 'brows_up': 0.6, 'vis_A': 0.3}, 'o_startle': {'eyes_wide': 0.6, 'brows_up': 0.55, 'vis_A': 0.4},
    'o_alarm': {'eyes_wide': 0.6, 'brows_up': 0.55, 'vis_A': 0.55}, 'urgent_e': {'vis_E': 0.5, 'brows_up': 0.5, 'eyes_wide': 0.3},
    'beam_squint': {'brows_down': 0.9, 'brows_sad': 0.3, 'vis_E': 0.4, 'frown': 0.3},
}
CH.EXPR.update(EXTRA)
def yawd(a): return Matrix.Rotation(math.radians(a), 3, 'Z')
def key_tf(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=f)
    if scale is not None: o.scale = scale if hasattr(scale, '__len__') else (scale,) * 3; o.keyframe_insert('scale', frame=f)
def bone_w(rig, bone, f):
    sc.frame_set(f); vl.update(); return rig.matrix_world @ rig.pose.bones['mixamorig:' + bone].matrix
def consts(idb):
    if idb.animation_data and idb.animation_data.action:
        for fc in iter_fcurves(idb.animation_data.action):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
def talk(a, f0, f1, kinds=('talk_a', 'talk_o', 'talk_e'), step=9, end='neutral'):
    i = 0
    for f in range(f0, f1, step): a.fb(f, kinds[i % len(kinds)], 4); i += 1
    a.fb(f1, end, 6)
def show_actor(a, ranges):
    for o_ in a.rig.children_recursive:
        if o_.type == 'MESH': show_ranges(o_, ranges)
TELE = {}     # actor name -> frames where the root jumps (CONSTANT before); every other root key is eased
UP, LO = FLOORZ, APTZ
# ---------------- set additions: side fence between the yards (OLDER leans on it), hedge clear of it
for k in range(12):
    box('SidePicket%d' % k, (-5.3, -4.05 + k * 0.31, 0.47), (0.03, 0.08, 0.94), M['fence'], bevel=0.008)
box('SideRail', (-5.3, -2.35, 0.86), (0.035, 3.6, 0.06), M['fence']); box('SideRailLo', (-5.3, -2.35, 0.3), (0.035, 3.6, 0.05), M['fence'])
RAILZ = 0.89

# ================================================================== OLDER: the neighbour at the side fence (f1-520)
o = oA
o.stance(1, -5.78, -2.25, 0.0, 8); o.legs(1, 'stand')
for f, le, pi, ya, ti in ((1, 6, -8, -6, 0), (14, 8, -10, 0, 3), (30, 10, -10, 4, 2), (58, 12, -6, 6, 0), (90, 12, -4, 10, -2), (124, 10, -2, 10, 0),
                          (180, 6, 2, 10, 0), (205, 4, 0, -6, 4), (240, 3, -4, -12, 5), (263, 6, -6, -18, 3), (300, 4, -2, -8, 4), (330, 4, 0, 0, 2), (520, 4, 0, 0, 0)):
    o.body(f, le, pi, ya, ti)
o.handL('L', 1, (0.44, 0.20, RAILZ - 0.015), (0.85, -0.2, -0.2), (0, 0, -1), 1.0, 'low'); o.grip(1, 'L', 'relaxed')
o.handL('L', 520, (0.44, 0.20, RAILZ - 0.015), (0.85, -0.2, -0.2), (0, 0, -1), 1.0, 'low')
# right hand holds the phone on the rail, lifts it to his ear at "called" (227) and keeps it there
PH_REST = ((0.40, -0.20, RAILZ + 0.035), (0.85, 0.15, 0.1), (0, 1, 0))
PH_EAR = ((0.10, -0.19, 1.46), (0.0, 0.25, 1.0), (-0.15, 1.0, 0.0))
for f, (lc, lf, lp) in ((1, PH_REST), (196, PH_REST), (212, ((0.32, -0.24, 1.18), (0.3, 0.3, 0.9), (-0.4, 0.9, 0.0))), (226, PH_EAR), (520, PH_EAR)):
    o.handL('R', f, lc, lf, lp, 1.0, 'low')
o.grip(1, 'R', 'phone')
o.fb(1, 'squint', 2); o.fb(8, 'o_surp', 6); o.fb(26, 'o_startle', 6); o.fb(58, 'o_startle', 8); o.fb(96, 'o_alarm', 6); o.fb(130, 'dread', 8)
o.fb(185, 'o_alarm', 6); talk(o, 228, 330, ('urgent_a', 'urgent_e', 'o_alarm'), 8, 'dread')
o.blink(40, 150, 300, 420)
show_actor(o, [(1, 520)])

# ================================================================== MAIN: the squatter
m = mA
HATCH_ANG = []          # (frame, degrees) of the hatch door (inward opening = +Z rotation about the hinge)
m.stance(1, 2.9, -0.75, 0.0, 180)
m.legs(1, 'crouchstand'); m.walk(52, 100, (2.9, -0.75), (-1.20, -0.62)); m.walk_cycle(52, 100, 'crouch', 1.4)
m.stance(100, -1.20, -0.62, 0.0, 180)
m.stance(104, -1.20, -0.62, 0.0, 90)            # quarter turn to face the hatch (eased, short)
m.legs(100, 'crouchstand'); m.legs(104, 'crouch', 1.2); m.legs(110, 'crouchstand'); m.legs(156, 'crouchstand')
for f, le, pi, ya, ti in ((1, 32, -10, 0, 0), (60, 36, -14, -24, 0), (72, 34, -12, 30, 3), (85, 36, -14, -45, 0), (100, 34, -10, -55, -3), (106, 28, 6, -10, 0),
                          (118, 34, 8, 0, 0), (126, 48, 14, 0, 0), (140, 55, 18, 0, 0)):
    m.body(f, le, pi, ya, ti)
# right hand: on the hatch face (the door leaf swings inward with the push 104-122)
HATCH_ANG += [(1, 0), (104, 0), (124, 78), (196, 78), (212, 0)]
m.fb(52, 'sneaky', 8); m.fb(78, 'peer', 6); m.fb(98, 'sneaky', 8); m.fb(120, 'smirk', 8)
m.blink(70, 112)
# ducks in through the hatch 124-158 (camera has risen to the facade by then), then he is in the den
m.walk(136, 156, (-1.20, -0.62), (-1.20, 0.25))
m.stance(158, 0.0, 2.6, LO, 70); TELE['MAIN'] = {158}
m.legs(158, 'stand')
# den: watching the TVs, the burst at 378 -> turns to the hatch, frozen hands half-raised in the beams
for f, le, pi, ya, ti in ((158, 4, 2, 0, 0), (300, 4, 4, 10, 0), (378, 2, -4, -30, 4), (392, -4, -8, -10, -3), (410, -2, -6, 0, 0),
                          (440, -3, -10, 0, 3), (487, -2, -8, 4, -2), (520, -3, -10, -4, 2), (577, -2, -6, 0, 0), (620, 2, 0, -15, 0),
                          (660, 4, 2, 10, 0), (700, 2, -4, 20, 0), (760, 0, -8, 30, -2), (816, 6, 8, 25, 0), (887, 2, 0, 40, 0),
                          (932, -6, -30, 10, 0), (1000, -8, -34, -10, 3), (1068, 0, -10, 0, 0)):
    m.body(f, le, pi, ya, ti)
m.stance(378, 0.0, 2.6, LO, 70); m.stance(400, 0.0, 2.6, LO, -121)
m.legs(378, 'stand'); m.walk_cycle(380, 400, 'walk', 1.6); m.legs(402, 'stand')
for sd, sg in (('L', 1), ('R', -1)):
    m.rest(sd, 1)
    m.handL(sd, 392, (0.20, sg * 0.24, 1.0), (0.3, sg * 0.1, 1.0), (1, 0, 0.2), 1.0, 'low')
    m.handL(sd, 414, (0.30, sg * 0.30, 1.24), (0.1, sg * 0.05, 1.0), (1, 0, 0.0), 1.0, 'low')
    m.handL(sd, 560, (0.31, sg * 0.31, 1.22), (0.1, sg * 0.05, 1.0), (1, 0, 0.0), 1.0, 'low')
    m.handL(sd, 620, (0.24, sg * 0.26, 0.98), (0.3, sg * 0.1, 1.0), (1, 0, 0.2), 1.0, 'low')
    m.rest(sd, 660)
    m.grip(392, sd, 'flat')
m.fb(160, 'content', 8); m.fb(300, 'content', 8); m.fb(378, 'startle', 4); m.fb(400, 'alarm', 6); m.fb(487, 'beam_squint', 8)
m.fb(540, 'freeze', 8); m.fb(600, 'nervous', 8); m.fb(660, 'nervous2', 8)
m.blink(230, 470, 640)
# TVs/consoles/kitchen/lights tour: he turns toward the TVs (700-730), glances at the kitchen, looks up at the bulbs
m.legs(699, 'stand'); m.stance(700, 0.0, 2.6, LO, -121); m.stance(730, 0.0, 2.6, LO, 60); m.walk_cycle(700, 730, 'walk', 1.6); m.legs(732, 'stand')
m.fb(716, 'proud', 8); m.fb(760, 'grin', 8); m.fb(820, 'proud', 8); m.fb(890, 'nervous', 8); m.fb(935, 'awe_smile', 8); m.fb(1000, 'content', 8)
m.blink(800, 980)
# 1110: (off camera, the cable shot) he is under the living room spot, facing the cut side; looks up listening 1345-1611
m.legs(1056, 'stand'); m.stance(1058, 0.0, 2.6, LO, 60); m.stance(1078, 0.0, 2.6, LO, -42); m.walk_cycle(1058, 1078, 'walk', 1.6); m.legs(1080, 'stand')
m.legs(1083, 'stand'); m.walk(1085, 1125, (0.0, 2.6), (0.9, 2.0)); m.walk_cycle(1085, 1125, 'walk', 1.6); m.legs(1127, 'stand'); m.stance(1127, 0.9, 2.0, LO, -42)
m.stance(1260, 3.4, 3.0, LO, 20); TELE['MAIN'].add(1260)
for f, le, pi, ya, ti in ((1110, 2, 0, 0, 0), (1345, 0, -22, 10, 8), (1400, -2, -30, 18, 14), (1460, -2, -34, 22, 16), (1530, -3, -32, 14, 12),
                          (1611, -2, -26, 10, 8), (1651, 4, -4, -30, 0), (1670, -4, -8, -10, 0), (1700, -6, -4, -18, 3), (1720, 2, -10, 15, -3), (1738, -2, -22, 5, 4), (1760, -2, -8, -8, -2),
                          (1837, -3, -10, 0, 2), (1900, -2, -6, 0, 0), (1969, 2, 2, 10, 0), (2060, -2, -24, 10, 8), (2172, -2, -26, 12, 10)):
    m.body(f, le, pi, ya, ti)
m.fb(1345, 'curious', 8); m.fb(1400, 'listen', 10); m.fb(1480, 'smirk', 10); m.fb(1560, 'listen', 8)
# B16 callback: the hatch bursts again at 1651, he spins toward it (yaw -60, face still to the cut side) and raises his hands
m.legs(1650, 'stand'); m.stance(1652, 3.4, 3.0, LO, 20); m.stance(1676, 3.4, 3.0, LO, -60); m.walk_cycle(1652, 1676, 'walk', 1.8); m.legs(1678, 'stand'); m.stance(1698, 3.4, 3.0, LO, -60); m.walk(1700, 1720, (3.4, 3.0), (3.55, 3.12)); m.legs(1700, 'back', 0.0); m.legs(1710, 'back', 1.6); m.legs(1722, 'stand'); m.stance(1722, 3.55, 3.12, LO, -60)
for sd, sg in (('L', 1), ('R', -1)):
    m.rest(sd, 1652)
    m.handL(sd, 1666, (0.20, sg * 0.24, 1.0), (0.3, sg * 0.1, 1.0), (1, 0, 0.2), 1.0, 'low')
    m.handL(sd, 1684, (0.30, sg * 0.30, 1.24), (0.1, sg * 0.05, 1.0), (1, 0, 0.0), 1.0, 'low')
    m.handL(sd, 1704, (0.28, sg * 0.28, 1.10), (0.2, sg * 0.05, 1.0), (1, 0, 0.1), 1.0, 'low')
    m.handL(sd, 1726, (0.32, sg * 0.31, 1.26), (0.1, sg * 0.05, 1.0), (1, 0, 0.0), 1.0, 'low')
    m.handL(sd, 1950, (0.31, sg * 0.31, 1.22), (0.1, sg * 0.05, 1.0), (1, 0, 0.0), 1.0, 'low')
    m.handL(sd, 1990, (0.24, sg * 0.26, 0.98), (0.3, sg * 0.1, 1.0), (1, 0, 0.2), 1.0, 'low')
    m.rest(sd, 2025)
    m.grip(1666, sd, 'flat')
m.fb(1652, 'startle', 4); m.fb(1672, 'alarm', 6); m.fb(1720, 'panic', 8); m.fb(1837, 'dread', 8); m.fb(1969, 'nervous', 8); m.fb(2060, 'dread', 10)
m.blink(1380, 1520, 1600, 1760, 1900, 2040, 2130)

# ================================================================== WOMAN: the mother upstairs (1150-2172)
w = wA
w.stance(1, -1.95, -0.62, 0.0, 40); w.legs(1, 'stand')   # v205: police officer at the hatch (326-1068), the mother from 1150
w.stance(1100, 2.4, 4.2, UP, -20)
for f, le, pi, ya, ti in ((1150, 4, 14, 0, 0), (1200, 6, 18, -6, 3), (1250, 5, 16, 4, -2), (1280, 2, 4, 0, 10), (1300, 0, 0, 0, 12), (1330, 2, 2, 0, 0),
                          (1440, 2, 0, 10, 0), (1465, 3, 4, 20, 5), (1490, 0, -2, 8, -4), (1515, 4, 6, 25, 3), (1540, 1, 0, 12, -5), (1570, 3, 5, 22, 4), (1611, 2, 2, 8, 0),
                          (1760, 2, 4, -10, 0), (1837, 2, 4, 0, 3), (1969, 2, 2, 6, 0), (2060, 6, 28, -15, 0), (2100, 8, 32, -10, 4), (2172, 8, 30, -8, 2)):
    w.body(f, le, pi, ya, ti)
# right hand holds the bill (pinch) at chest height, then lowers it as she walks
BILL_UP = ((0.30, -0.10, 1.16), (0.25, 0.25, 0.95), (-0.9, 0.2, 0.3))
BILL_DN = ((0.08, -0.22, 0.82), (0.25, 0.05, -1.0), (0.2, 0.95, 0.0))
for f, pose in ((1, BILL_UP), (1150, BILL_UP), (1290, BILL_UP), (1320, BILL_DN), (2172, BILL_DN)):   # v205: key at 1150 (after the officer torch pose)
    w.handL('R', f, *pose, 1.0, 'low')
w.grip(1, 'R', 'pinch')
# left hand: the shrug (palm up, out to the side) 1270-1305, rest during the walk, talking gestures 1450-1600
w.rest('L', 1); w.rest('L', 1262)

for f, lc in ((1470, (0.24, 0.16, 0.98)), (1500, (0.26, 0.12, 1.04)), (1530, (0.22, 0.17, 0.97)), (1565, (0.25, 0.13, 1.02))):
    w.handL('L', f, lc, (0.8, 0.0, 0.25), (0.1, -0.2, 1.0), 1.0, 'low')
w.rest('L', 1462); w.grip(1470, 'L', 'flat'); w.rest('L', 1592)
# the walk to the spot right above him (1330-1425), then she faces the off-screen right (+Y, the dad) and talks
w.legs(1328, 'stand'); w.walk(1330, 1425, (2.4, 4.2), (3.4, 3.0)); w.stance(1330, 2.4, 4.2, UP, -50); w.walk_cycle(1330, 1425, 'walk', 1.8)
w.stance(1426, 3.4, 3.0, UP, -50); w.stance(1446, 3.4, 3.0, UP, 95); w.legs(1426, 'walk', 0.8); w.legs(1440, 'stand')
w.fb(1150, 'puzzled', 8); w.fb(1212, 'frown_s', 8); w.fb(1250, 'confused', 8); w.fb(1280, 'puzzled', 6); w.fb(1330, 'neutral', 8)
talk(w, 1460, 1605, ('talk_a', 'talk_e', 'talk_o', 'talk_a', 'talk_e'), 8, 'warm')
w.fb(1760, 'warm', 8); w.fb(1837, 'content', 10); w.fb(1969, 'warm', 10); w.fb(2064, 'horror', 6); w.fb(2110, 'dread', 10)
w.legs(2056, 'stand'); w.stance(2058, 3.4, 3.0, UP, 95); w.stance(2078, 3.4, 3.0, UP, -20); w.walk_cycle(2058, 2078, 'walk', 1.6); w.legs(2080, 'stand')
w.blink(1180, 1260, 1400, 1520, 1680, 1820, 1950, 2090)
show_actor(w, [(326, 1068), (1150, 2172)])


# ================================================================== v203: the father (SECOND) and the little daughter upstairs (from f1640;
# hidden behind the floor slab from the low den camera until the camera rises at ~f1760)
sA = ACTORS['SECOND']
sA.stance(1, -0.45, -0.65, 0.0, 150); sA.legs(1, 'stand')   # v205: police officer at the hatch (326-1068), the father from 1341
sA.stance(1341, 1.2, 5.6, UP, -60); sA.legs(1398, 'stand'); sA.walk(1400, 1450, (1.2, 5.6), (2.5, 3.9)); sA.walk_cycle(1400, 1450, 'walk', 1.7); sA.legs(1452, 'stand')
sA.stance(1452, 2.5, 3.9, UP, -45)
for f, le, pi, ya, ti in ((300, 30, 12, 0, 0), (360, 38, 16, 5, 0), (390, 26, 10, -5, 0), (700, 28, 12, 0, 0), (1068, 28, 12, 0, 0), (1341, 2, 2, 0, 0), (1460, 3, 4, -10, 3), (1490, 1, -2, 6, -3), (1520, 4, 5, -12, 4), (1555, 2, 0, 8, -3), (1590, 3, 4, -6, 2), (1640, 2, 4, 10, 0), (1760, 4, 10, 20, 3), (1790, 2, 6, -10, 0), (1820, 4, 12, 15, -3), (1860, 2, 4, 0, 0),
                          (2060, 6, 24, -10, 0), (2100, 8, 30, -6, 3), (2172, 7, 28, -4, 0)):
    sA.body(f, le, pi, ya, ti)
sA.fb(326, 'officer2' if 'officer2' in CH.EXPR else 'focus', 8); sA.fb(1341, 'neutral', 8); talk(sA, 1470, 1600, ('talk_e', 'talk_a', 'talk_o'), 10, 'warm'); sA.fb(1640, 'warm', 8); talk(sA, 1765, 1820, ('talk_a', 'talk_e', 'talk_o'), 9, 'warm'); sA.fb(1860, 'content', 10); sA.fb(2064, 'horror', 6); sA.fb(2110, 'dread', 10)
sA.blink(1700, 1810, 1900, 2000, 2120)
show_actor(sA, [(326, 1068), (1341, 2172)])
KID = import_glb('/home/user/work/kids/child_overalls.glb', C_P, 'Daughter', target_size=1.05, axis='z')[0]
kid_ms = [c for c in KID.children_recursive if c.type == 'MESH']
for c in kid_ms:
    for sl in c.material_slots:
        if sl.material and sl.material.use_nodes:
            for n in sl.material.node_tree.nodes:
                if n.type == 'TEX_IMAGE' and n.image: n.image.pack()
KID.location = (2.62, 3.45, UP); KID.rotation_euler = (0, 0, math.radians(-25))
for f in range(1640, FEND + 1, 24):     # small natural sway / weight shift (never a frozen pose)
    KID.rotation_euler = (math.radians(0.8 * math.sin(f / 19.0)), math.radians(1.2 * math.sin(f / 23.0)), math.radians(-25 + 4 * math.sin(f / 31.0)))
    KID.keyframe_insert('rotation_euler', frame=f)
for c in kid_ms: show_ranges(c, [(1757, 2172)])

# ---- v205 officers' hands: torch hands forward at chest height (fists); SECOND's right palm forces the hatch (keyed in the props section)
sA.handL('L', 326, (0.36, 0.12, 1.08), (1.0, 0.0, -0.25), (0, -1, 0), 1.0, 'low'); sA.grip(326, 'L', 'fist')
sA.handL('L', 1068, (0.36, 0.12, 1.08), (1.0, 0.0, -0.25), (0, -1, 0), 1.0, 'low'); sA.rest('L', 1069)
sA.rest('R', 326)
w.handL('R', 326, (0.36, -0.12, 1.06), (1.0, 0.0, -0.3), (0, 1, 0), 1.0, 'low'); w.grip(326, 'R', 'fist')
w.handL('R', 1068, (0.36, -0.12, 1.06), (1.0, 0.0, -0.3), (0, 1, 0), 1.0, 'low'); w.grip(1150, 'R', 'pinch')
w.rest('L', 326)
for f, le, pi, ya, ti in ((326, 28, 10, 0, 0), (380, 34, 14, 6, 0), (420, 26, 10, -4, 0), (1068, 26, 10, 0, 0)):
    w.body(f, le, pi, ya, ti)
w.fb(326, 'focus', 8)
TELE['SECOND'] = {1341}; TELE['WOMAN'] = {1100}   # v205: role swaps happen off camera, as jumps
# ---------------- bake all performances (+ eased root turns; CONSTANT only into the teleports)
for a in (mA, wA, oA, sA): a.finalize(breathe=True)
for a in (mA, wA, oA, sA):
    tl = TELE.get(a.name, set())
    if not a.root.animation_data: continue
    for fc in iter_fcurves(a.root.animation_data.action):
        kps = list(fc.keyframe_points)
        for i, k in enumerate(kps):
            nxt = kps[i + 1].co.x if i + 1 < len(kps) else None
            if nxt is not None and int(round(nxt)) in tl: k.interpolation = 'CONSTANT'
            else: k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'

# ================================================================== props
# ---- the hatch: MAIN's push 104-124 (hand baked on the leaf), shut 196-212 (off camera), shudder + burst (354-392),
#      shut 1200-1210 (camera upstairs), burst again 1651-1663
HATCH_ANG += [(354, 0), (358, 3), (362, -0.5), (367, 4.5), (371, 0), (378, 0), (384, 55), (392, 100), (1199, 100), (1210, 0), (1651, 0), (1656, 60), (1664, 102)]
for f, a_ in sorted(HATCH_ANG):
    HATCH.rotation_euler = (0, 0, math.radians(a_)); HATCH.keyframe_insert('rotation_euler', frame=f)
for fc in iter_fcurves(HATCH.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'BEZIER'
# MAIN's right palm on the leaf during the push (palm centre 1.2 cm off the outer face, fingers up)
for f in range(100, 125, 2):
    sc.frame_set(f); vl.update(); Mh = HATCH.matrix_world
    pc = Mh @ V((0.66, -0.036, 0.58)); nrm = (Mh.to_3x3() @ V((0, 1, 0))).normalized()
    m.hand('R', f, pc, V((0, 0, 1)), nrm, 1.0, 'low')
m.grip(100, 'R', 'flat'); m.rest('R', 132); m.rest('L', 132)
CH.key_pose  # (keys already baked by finalize; the late hand keys above are IK keys and stand on their own)

# ---- OLDER's phone (follows his right hand: a slim dark slab, call screen on the face toward his palm-out side)
PHONE = bpy.data.objects.new('Phone', None); C_P.objects.link(PHONE)
pb_ = box('PhoneBody', (0, 0, 0), (0.080, 0.012, 0.165), mat_basic('PhoneBlue', '#2F6BE8', 0.3, 0.2), C_P, 0.005); pb_.parent = PHONE
ps_ = plane('PhoneScreen', (0, -0.0065, 0), (0.070, 0.150), img_mat('PhoneScr', os.path.join(TEX, 'phone.png'), 0.2, 3.0), C_P, rot=(90, 0, 0)); ps_.parent = PHONE
# design at f226 (hand at the ear): phone long axis along the fingers, 1.4 cm in front of the palm, screen away from the palm
sc.frame_set(226); vl.update()
lc, lf, lp = PH_EAR
pc = o.W(226, *lc); fdir = o.WD(226, lf).normalized(); pn = o.WD(226, lp).normalized(); pn = (pn - pn.dot(fdir) * fdir).normalized()
X_ = fdir.cross(pn)
PHONE.matrix_world = Matrix.Translation(pc + pn * 0.016 + fdir * 0.02) @ Matrix((X_, -pn, fdir)).transposed().to_4x4()
_rel = bone_w(o.rig, 'RightHand', 226).inverted() @ PHONE.matrix_world
follow(PHONE, o.rig, 'RightHand', 1, 520, rel=_rel, step=2)
show_ranges(pb_, [(1, 520)]); show_ranges(ps_, [(1, 520)])

# ---- WOMAN's bill (pinched at its lower corner)
BILL = plane('Bill', (0, 0, 0), (0.15, 0.21), img_mat('BillMat', os.path.join(TEX, 'bill.png'), 0.6), C_P)
sc.frame_set(1200); vl.update()
lc, lf, lp = BILL_UP
pc = w.W(1200, *lc); fdir = w.WD(1200, lf).normalized(); pn = w.WD(1200, lp).normalized(); pn = (pn - pn.dot(fdir) * fdir).normalized()
X_ = fdir.cross(pn)
# the sheet faces her face (normal = -palm side), centred 9 cm past the fingertips line
BILL.matrix_world = Matrix.Translation(pc + fdir * 0.15 + pn * 0.02) @ Matrix((X_, fdir, -pn)).transposed().to_4x4()
_rel = bone_w(w.rig, 'RightHand', 1200).inverted() @ BILL.matrix_world
follow(BILL, w.rig, 'RightHand', 1150, 2172, rel=_rel, step=2)
show_ranges(BILL, [(1150, 2172)])

# ---- flashlight beams (police, off-frame outside) through the hatch: on 330-1068 and 1651-end
BEAM_T = bpy.data.objects.new('BeamTarget', None); C_P.objects.link(BEAM_T)
for f, p in ((1, V((HATCH_X, 0.0, 0.5))), (378, V((HATCH_X, 0.0, 0.5))), (396, V((0.0, 2.6, 0.35))), (1068, V((0.0, 2.6, 0.35))),
             (1651, V((0.0, 2.6, 0.35))), (1660, V((3.4, 3.0, 0.35))), (2172, V((3.4, 3.0, 0.35)))):
    key_tf(BEAM_T, f, loc=p)
BEAMS = []
for k, p in enumerate((V((-2.2, -2.5, 0.75)), V((-1.8, -2.7, 0.95)))):
    ld = bpy.data.lights.new('Beam%d' % k, 'SPOT'); ld.spot_size = math.radians(14); ld.spot_blend = 0.35; ld.color = srgb('#F4F8FF'); ld.shadow_soft_size = 0.02
    bo = OB.new('Beam%d' % k, ld); C_P.objects.link(bo); bo.location = p
    tc_ = bo.constraints.new('TRACK_TO'); tc_.target = BEAM_T; tc_.track_axis = 'TRACK_NEGATIVE_Z'; tc_.up_axis = 'UP_Y'
    for f, e in ((1, 0), (1651, 0), (1653, 1100)):
        ld.energy = e; ld.keyframe_insert('energy', frame=f)
    BEAMS.append(bo)
# beam sweep jitter (handheld): small target wobble
for f in range(330, 1068, 24): key_tf(BEAM_T, f, loc=BEAM_T.location)    # (kept on the keyed path)
# ---- police light wash (red/blue, from the street, out of frame) on the exterior 263-700
for k, (col, ph_) in enumerate((('#FF2A2A', 0), ('#2A5BFF', 1))):
    ld = bpy.data.lights.new('Police%d' % k, 'AREA'); ld.size = 3.0; ld.color = srgb(col)
    lo_ = OB.new('Police%d' % k, ld); C_S.objects.link(lo_); lo_.location = (-2.0 + 3.0 * k, -11.0, 1.6)
    lo_.rotation_euler = (V((-3.0, -1.0, 0.8)) - lo_.location).to_track_quat('-Z', 'Y').to_euler()
    ld.energy = 0; ld.keyframe_insert('energy', frame=1); ld.keyframe_insert('energy', frame=262)
    for f in range(263, 700, 12):
        ld.energy = 2600 if ((f - 263) // 12) % 2 == ph_ else 0; ld.keyframe_insert('energy', frame=f)
    ld.energy = 0; ld.keyframe_insert('energy', frame=700)
    consts(ld)

# ---- TV screens (emissive cards on the 3 TVs, click on at 757 / 771 / 785), console LEDs (830 / 838)
TVSCR = []
for k, (t_, f_on) in enumerate(zip(TVS, (757, 771, 785))):
    sc.frame_set(1); vl.update()
    bb = [t_.matrix_world @ V(c) for c in t_.bound_box]; mn = V([min(p[i] for p in bb) for i in range(3)]); mx = V([max(p[i] for p in bb) for i in range(3)])
    wdt = (mx.x - mn.x) * 0.80; hgt = (mx.z - mn.z) * (0.62 if k == 1 else 0.58)
    mt = img_mat('Screen%d' % k, os.path.join(TEX, 'screen%d.png' % k), 0.25, 0.0)
    Pn = mt.node_tree.nodes['Principled BSDF']
    for f, e in ((1, 0.0), (f_on - 1, 0.0), (f_on, 3.0), (f_on + 3, 1.0), (f_on + 6, 1.4)):
        Pn.inputs['Emission Strength'].default_value = e; Pn.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
    s_ = plane('TVScreen%d' % k, ((mn.x + mx.x) / 2, mn.y - 0.006, mn.z + (mx.z - mn.z) * (0.56 if k == 1 else 0.52)), (wdt, hgt), mt, C_P, rot=(90, 0, 0))
    TVSCR.append(s_)
    gl_ = point('TVGlow%d' % k, ((mn.x + mx.x) / 2, mn.y - 0.4, mn.z + 0.3), 0, ['#7FD8FF', '#FFB070', '#C080FF'][k], 0.2, C_P)
    for f, e in ((1, 0), (f_on - 1, 0), (f_on, 60)): gl_.data.energy = e; gl_.data.keyframe_insert('energy', frame=f)
LEDS = []
for k, (c_, f_on) in enumerate(zip(CONSOLES, (830, 838))):
    sc.frame_set(1); vl.update()
    bb = [c_.matrix_world @ V(cc) for cc in c_.bound_box]; mn = V([min(p[i] for p in bb) for i in range(3)]); mx = V([max(p[i] for p in bb) for i in range(3)])
    em = emit_mat('LED%d' % k, ['#3AFF8A', '#3AB8FF'][k], 0.0)
    for f, e in ((1, 0.0), (f_on - 1, 0.0), (f_on, 30.0)):
        em.node_tree.nodes['E'].inputs['Strength'].default_value = e; em.node_tree.nodes['E'].inputs['Strength'].keyframe_insert('default_value', frame=f)
    led = box('ConsoleLED%d' % k, (mx.x - 0.04, mn.y - 0.002, mn.z + (mx.z - mn.z) * 0.5), (0.05, 0.006, 0.008), em, C_P)
    LEDS.append(led)
# stove coil glow (the kitchen beat) + kettle
sc.frame_set(1); vl.update()
bb = [STOVE.matrix_world @ V(cc) for cc in STOVE.bound_box]; smx = V([max(p[i] for p in bb) for i in range(3)])
coil = lathe('StoveCoil', [(0.05, 0), (0.075, 0), (0.075, 0.004), (0.05, 0.004)], emit_mat('CoilEm', '#FF4A1A', 0.0), C_P, 32)
smn = V([min(p[i] for p in bb) for i in range(3)]); coil.location = ((smn.x + smx.x) / 2 - 0.1, (smn.y + smx.y) / 2 - 0.08, smx.z + 0.002)
cm = coil.data.materials[0].node_tree.nodes['E'].inputs['Strength']
for f, e in ((1, 0.0), (880, 0.0), (900, 8.0)): cm.default_value = e; cm.keyframe_insert('default_value', frame=f)
# bulbs sway (very gentle pendulum on the hang empties)
for k, (hb, parts) in enumerate(BULBS):
    for f in range(1, FEND + 1, 30):
        hb.rotation_euler = (math.radians(2.2 * math.sin(f / 37.0 + k)), math.radians(1.8 * math.cos(f / 41.0 + 2 * k)), 0)
        hb.keyframe_insert('rotation_euler', frame=f)

# ---- energy pulses along the stolen-power cable (1069-1200, then 1340-1440 for the section)
def cable_at(t):
    seg = [(CABLE_PTS[i] - CABLE_PTS[i + 1]).length for i in range(len(CABLE_PTS) - 1)]; L_ = sum(seg); d = t * L_
    for i, s_ in enumerate(seg):
        if d <= s_ or i == len(seg) - 1: return CABLE_PTS[i].lerp(CABLE_PTS[i + 1], min(1.0, d / s_))
        d -= s_
PULSES = []
pm = emit_mat('PulseEm', '#FFE14A', 40)
for k in range(6):
    p_ = lathe('Pulse%d' % k, [(0, -0.03), (0.016, -0.015), (0.018, 0.0), (0.016, 0.015), (0, 0.03)], pm, C_P, 16)
    PULSES.append(p_)
    t0 = 1060 + k * 14
    for f in range(1, FEND + 1, 2):
        u = ((f - t0) / 70.0)
        on_ = (1060 <= f <= 1240 or 1700 <= f <= 1960)
        if not on_:
            p_.location = (0, 0, -30)
        else:
            uu = (u % 1.0) if u >= 0 else 1.0 - ((-u) % 1.0)
            p_.location = cable_at(1.0 - uu)   # from the socket upstairs down into the den (power flowing to him)
        p_.keyframe_insert('location', frame=f)
    consts(p_)

# v205: no rings (client: no circles); the floor glows instead while the VO says 'through the floor'
# ---- plumb line "directly above" (1860-1968): glowing thin rod from her head top down to his feet
# v204: a DASHED line beside them (y=2.5, screen-left of WOMAN and MAIN, overlapping no body), dim, casting no light
rod = bpy.data.objects.new('PlumbLine', None); C_P.objects.link(rod)
rod.location = (3.4, 2.5, LO + 0.02); rod.scale = (1, 1, 0.001)
H_ = (UP + 1.95) - (LO + 0.02); n_d = 16
dm = emit_mat('PlumbEm', '#FFE46A', 4)
for k in range(n_d):
    d_ = lathe('PlumbDash%d' % k, [(0, 0), (0.011, 0), (0.011, 0.55 / n_d), (0, 0.55 / n_d)], dm, C_P, 12)
    d_.parent = rod; d_.location = (0, 0, k / n_d)
    d_.visible_diffuse = False; d_.visible_glossy = False; d_.visible_transmission = False; d_.visible_shadow = False
    show_ranges(d_, [(1860, 1980)])
for f, s_ in ((1, 0.001), (1860, 0.001), (1885, H_), (1968, H_), (1980, 0.001)):
    rod.scale = (1, 1, s_); rod.keyframe_insert('scale', frame=f)

# ---- the family's traces: crayon drawing on the living-room wall (+ one in the front window seen from outside), duck
DRAW_M = img_mat('DrawingMat', os.path.join(TEX, 'drawing.png'), 0.7)
DRAW_UP = plane('DrawingUp', (-4.232, 4.0, 2.35), (0.48, 0.64), DRAW_M, C_S, rot=(90, 0, 90))
DRAW_WIN = plane('DrawingWin', (1.0, 0.093, 2.3), (0.42, 0.56), DRAW_M, C_S, rot=(90, 0, 0))
# ---- the calendar (den left wall, facing +X) with X marks revealed in order by a keyed threshold
CAL_M = img_mat('CalendarMat', os.path.join(TEX, 'calendar.png'), 0.6)
Nn = CAL_M.node_tree.nodes; Ll = CAL_M.node_tree.links; Pc = Nn['Principled BSDF']
xt = Nn.new('ShaderNodeTexImage'); xt.image = bpy.data.images.load(os.path.join(TEX, 'calendar_x.png')); xt.image.colorspace_settings.name = 'Non-Color'
xt.interpolation = 'Closest'
Ll.new(Nn['IMG'].inputs['Vector'].links[0].from_socket if Nn['IMG'].inputs['Vector'].links else Nn.new('ShaderNodeTexCoord').outputs['UV'], xt.inputs['Vector'])
thr = Nn.new('ShaderNodeValue'); thr.name = 'XThr'
cmp_ = Nn.new('ShaderNodeMath'); cmp_.operation = 'LESS_THAN'; Ll.new(xt.outputs['Color'], cmp_.inputs[0]); Ll.new(thr.outputs[0], cmp_.inputs[1])
mxc = Nn.new('ShaderNodeMix'); mxc.data_type = 'RGBA'; Ll.new(cmp_.outputs[0], mxc.inputs['Factor']); Ll.new(Nn['IMG'].outputs['Color'], mxc.inputs[6])
mxc.inputs[7].default_value = (*srgb('#E8261E'), 1); Ll.new(mxc.outputs[2], Pc.inputs['Base Color'])
for f, v in ((1, 0.0), (1975, 0.0), (2050, 0.90)):
    thr.outputs[0].default_value = v; thr.outputs[0].keyframe_insert('default_value', frame=f)
CAL = plane('Calendar', (-3.355, 2.95, 0.30), (1.25, 0.54), CAL_M, C_S, rot=(90, 0, 90))
# ---- logo: a big moving box in the den corner with the DA KRAS FILMS print on its face toward the cut side (+X)
LB = box('LogoBox', (-2.55, 1.35, LO + 0.32), (0.62, 0.62, 0.64), mat_basic('Cardboard', '#C99A5E', 0.8), C_S, 0.01)
# side wall/foundation on the cut side: visible for the exterior shots, gone (both keys) from 330 on (camera is at the front then)
for o_ in SIDEWALL: show_ranges(o_, [(1, 329)])
show_ranges(DENWALL, [(400, 1140)])

# ================================================================== v205 props: officers (uniforms, caps, torches, the shove), the girl
def shirt_key(prefix, frames):
    mtl = bpy.data.materials.get(prefix + '_Shirt')
    g = next((n_ for n_ in mtl.node_tree.nodes if n_.type == 'GROUP' and n_.node_tree and n_.node_tree.name.startswith('ShirtSwap')), None)
    if g is None: print('no ShirtSwap', prefix); return
    for f, use_orig, col in frames:
        g.inputs['Use Original'].default_value = use_orig; g.inputs['Use Original'].keyframe_insert('default_value', frame=f)
        g.inputs['Shirt Colour'].default_value = (*srgb(col), 1); g.inputs['Shirt Colour'].keyframe_insert('default_value', frame=f)
    consts(mtl.node_tree)
shirt_key('Woman', [(1, 0.0, '#1A2744'), (1068, 0.0, '#1A2744'), (1100, 1.0, '#1A2744')])
shirt_key('Second', [(1, 0.0, '#1A2744'), (1068, 0.0, '#1A2744'), (1100, 0.0, '#6B1E2E')])
navy = mat_basic('CapNavy', '#1A2744', 0.5); visor = mat_basic('Visor', '#0D0F14', 0.25); badge = mat_basic('Badge', '#E8C34A', 0.3, 1.0)
for a_, nm in ((sA, 'CapA'), (wA, 'CapB')):
    sc.frame_set(330); vl.update()
    hb = a_.rig.pose.bones['mixamorig:Head']; Mhd = a_.rig.matrix_world @ hb.matrix
    tb = a_.rig.pose.bones.get('mixamorig:HeadTop_End'); topw = a_.rig.matrix_world @ (tb.head if tb else hb.tail)
    up = (topw - Mhd.translation).normalized(); fwd = (a_.rig.matrix_world.to_3x3() @ (Mhd.to_3x3() @ V((0, 0, 1)))).normalized()
    cap = bpy.data.objects.new(nm, None); C_P.objects.link(cap)
    parts = [lathe(nm + 'Crown', [(0, 0.075), (0.112, 0.07), (0.117, 0.06), (0.097, 0.03), (0.095, 0.0), (0, 0.0)], navy, C_P),
             lathe(nm + 'Band', [(0.096, 0.0), (0.099, 0.0), (0.099, 0.03), (0.096, 0.03)], visor, C_P)]
    for p_ in parts: p_.parent = cap
    vz = lathe(nm + 'Visor', [(0, 0), (0.08, 0), (0.08, 0.005), (0, 0.005)], visor, C_P, 24); vz.parent = cap; vz.scale = (0.75, 1.0, 1.0)
    vz.location = (0.07, 0, 0.0); vz.rotation_euler = (0, math.radians(15), 0); parts.append(vz)
    q = up.to_track_quat('Z', 'X'); cap.matrix_world = Matrix.Translation(topw - up * 0.065) @ q.to_matrix().to_4x4()
    # visor toward the face: rotate about up so local +X points along the face direction projected
    fx = (fwd - fwd.dot(up) * up).normalized(); lx = (cap.matrix_world.to_3x3() @ V((1, 0, 0))).normalized()
    ang = math.atan2(lx.cross(fx).dot(up), lx.dot(fx)); cap.matrix_world = Matrix.Translation(topw - up * 0.065) @ (Matrix.Rotation(ang, 4, up) @ q.to_matrix().to_4x4())
    child_of(cap, a_.rig, 'Head', 330)
    for p_ in parts: show_ranges(p_, [(326, 1068)])
# the shove: SECOND's right palm on the leaf by the knob 356-384 (follows the swinging leaf), then back to his side
for f in range(352, 386, 2):
    sc.frame_set(f); vl.update(); Mh = HATCH.matrix_world
    pc = Mh @ V((0.80, -0.036, 0.62)); nrm = (Mh.to_3x3() @ V((0, 1, 0))).normalized()
    sA.hand('R', f, pc, V((0, 0, 1)), nrm, 1.0, 'low')
sA.grip(352, 'R', 'flat'); sA.rest('R', 396)
# torches in the officers' fists (beams track the target: the hatch, then MAIN through the opening)
TORCHES = []
for a_, bone, nm in ((sA, 'LeftHand', 'TorchA'), (wA, 'RightHand', 'TorchB')):
    t_ = bpy.data.objects.new(nm, None); C_P.objects.link(t_)
    tb_ = lathe(nm + 'Body', [(0, -0.07), (0.016, -0.07), (0.016, 0.06), (0.022, 0.08), (0.022, 0.11), (0.0, 0.11)], mat_basic(nm + 'Blk', '#202226', 0.35, 0.5), C_P); tb_.parent = t_
    tl_ = lathe(nm + 'Lens', [(0, 0.111), (0.02, 0.111), (0.0, 0.112)], emit_mat(nm + 'Lens', '#FFF8E6', 25), C_P); tl_.parent = t_
    sc.frame_set(340); vl.update(); Mb = a_.rig.matrix_world @ a_.rig.pose.bones['mixamorig:' + bone].matrix
    t_.matrix_world = Mb @ Matrix.Translation((0, 0.05, 0)) @ Matrix.Rotation(math.radians(-90), 4, 'X')
    follow(t_, a_.rig, bone, 326, 1068, step=2)
    ld = bpy.data.lights.new(nm + 'Beam', 'SPOT'); ld.spot_size = math.radians(16); ld.spot_blend = 0.4; ld.color = srgb('#F4F8FF'); ld.shadow_soft_size = 0.02
    bo = OB.new(nm + 'Beam', ld); C_P.objects.link(bo); bo.parent = t_; bo.location = (0, 0, 0.12)
    tc_ = bo.constraints.new('TRACK_TO'); tc_.target = BEAM_T; tc_.track_axis = 'TRACK_NEGATIVE_Z'; tc_.up_axis = 'UP_Y'
    for f, e in ((1, 0), (343, 0), (345, 900), (1068, 900), (1069, 0)): ld.energy = e; ld.keyframe_insert('energy', frame=f)
    consts(ld)
    for p_ in (tb_, tl_): show_ranges(p_, [(326, 1068)])
    TORCHES.append(t_)
# the little daughter: long dark hair + a pink skirt on the kids-cast child (it has no girl variant)
sc.frame_set(1800); vl.update()
KR = KID.matrix_world.copy()
def kid_local(o_):
    o_.parent = KID; o_.matrix_parent_inverse = KR.inverted()
bb = [c.matrix_world @ V(v) for c in kid_ms for v in c.bound_box]; kmn = V([min(p[i] for p in bb) for i in range(3)]); kmx = V([max(p[i] for p in bb) for i in range(3)])
kc = (kmn + kmx) / 2; H_k = kmx.z - kmn.z; fwdk = (KR.to_3x3() @ V((1, 0, 0))).normalized(); fwdk.z = 0; fwdk.normalize()
hairm = mat_basic('GirlHair', '#3A2416', 0.55)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.118 * H_k / 1.05, location=(0, 0, 0), segments=32, ring_count=16); hs_ = bpy.context.object; hs_.name = 'GirlHairCap'
import bmesh as _bm
bm_ = _bm.new(); bm_.from_mesh(hs_.data)
kill = [f_ for f_ in bm_.faces if f_.calc_center_median().x > 0.035 and f_.calc_center_median().z < 0.045]
_bm.ops.delete(bm_, geom=kill, context='FACES'); bm_.to_mesh(hs_.data); bm_.free()
hs_.data.materials.append(hairm); link_to(hs_, C_P)
for p_ in hs_.data.polygons: p_.use_smooth = True
yawk = math.atan2(fwdk.y, fwdk.x)
hs_.matrix_world = Matrix.Translation(V((kc.x, kc.y, kmn.z + 0.885 * H_k)) - fwdk * 0.012) @ Matrix.Rotation(yawk, 4, 'Z') @ Matrix.Diagonal((1.0, 1.06, 1.02, 1))
drape = lathe('GirlHairDrape', [(0.0, 0.0), (0.09, 0.0), (0.105, 0.12), (0.0, 0.14)], hairm, C_P, 24)
drape.matrix_world = Matrix.Translation(V((kc.x, kc.y, kmn.z + 0.66 * H_k)) - fwdk * 0.06) @ Matrix.Rotation(yawk, 4, 'Z') @ Matrix.Diagonal((0.45, 1.0, 1.9, 1))
skirt = lathe('GirlSkirt', [(0.205 * H_k / 1.05, 0.0), (0.2 * H_k / 1.05, 0.01), (0.125 * H_k / 1.05, 0.25 * H_k / 1.05), (0.118 * H_k / 1.05, 0.27 * H_k / 1.05)], mat_basic('GirlSkirt', '#F06AA6', 0.6), C_P, 40)
sk_s = skirt.modifiers.new('Sol', 'SOLIDIFY'); sk_s.thickness = 0.006
skirt.matrix_world = Matrix.Translation(V((kc.x, kc.y, kmn.z + 0.36 * H_k))) @ Matrix.Rotation(yawk, 4, 'Z')
for o_ in (hs_, drape, skirt):
    kid_local(o_); show_ranges(o_, [(1757, 2172)])
print('PERF_DONE')
