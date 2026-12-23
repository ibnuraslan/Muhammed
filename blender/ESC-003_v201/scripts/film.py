"""ESC-003 v201 stage 2: the film.  blender -b set.blend --python film.py -- RIG.blend TEX_DIR OUT.blend
Plan: blender/director/plans/ESC003_PLAN.md (f1-5916, 60 fps). One float level(f) drives the sea, the boat, the counter
pill and the gauge rings, so every number on screen agrees. Then: MAIN (cast rig) performance, devices, camera, grade."""
import bpy, bmesh, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hlib import *
import char as CH
from char import append_grafter, add_ik, key_ik, key_pose, grip, P

A = sys.argv[sys.argv.index('--') + 1:]
RIG, TEX, OUT = os.path.abspath(A[0]), os.path.abspath(A[1]), os.path.abspath(A[2])
FEND = 5916
sc = bpy.context.scene; vl = bpy.context.view_layer; OB = bpy.data.objects
sc.frame_start, sc.frame_end = 1, FEND
V = Vector
E = V(sc['E']); DECK = sc['DECK_Z'] + 0.05          # deck top surface
WT = V(sc['WALLTOP']); WIN_X = sc['WALL_IN_X']; SB = V(sc['START'])
DRAIN = V(sc['DRAIN']); POLE = V(sc['POLE']); GAUGE = V(sc['GAUGE']); SUB = V(sc['SUBWAY'])
C_CH = coll('CHAR'); C_DEV = coll('DEVICES'); C_FX = coll('FX')
rnd = random.Random(33)
logo_font = bpy.data.fonts.load(os.path.join(HERE, '..', '..', 'assets', 'fonts', 'Montserrat-ExtraBold.ttf'))
LIME, CYAN, ORANGE, RED, WHITE = '#B6FF3A', '#38E8F0', '#FF7A1A', '#FF3A3A', '#FFFFFF'

def smooth(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def piece(keys, f, ease=True):
    """piecewise between (frame, value) keys, smoothstep-eased per segment"""
    if f <= keys[0][0]: return keys[0][1]
    for (f0, v0), (f1, v1) in zip(keys, keys[1:]):
        if f0 <= f <= f1:
            t = (f - f0) / float(f1 - f0); t = smooth(t) if ease else t
            return v0 + (v1 - v0) * t
    return keys[-1][1]

# ================================================================== the level (metres above the street)
SEA_DECK = DECK - 0.06
LEVEL_K = [(1, SEA_DECK), (110, SEA_DECK), (330, -0.6), (1760, -0.6), (2040, 0.20), (2110, 0.20), (2400, 1.50), (2560, 1.50),
           (2760, 3.3), (2900, 6.0), (2995, 6.0), (3400, 75.0), (5018, 75.0), (5480, SEA_DECK), (FEND, SEA_DECK)]
def lev_raw(f): return piece(LEVEL_K, f)
def level(f):
    # the rewind (110-330) drains faster than the camera falls: ease-in so the sea leads
    if 110 < f < 330:
        t = min(1.0, (f - 110) / 190.0); return SEA_DECK + (-0.6 - SEA_DECK) * (t ** 0.5)
    if 2995 < f < 3400:     # the year: a steady rise (ride), eased only at the ends
        t = (f - 2995) / 405.0; t = 0.5 - 0.5 * math.cos(math.pi * t); return 6.0 + 69.0 * t
    if 5018 < f < 5480:
        t = (f - 5018) / 462.0; t = 0.5 - 0.5 * math.cos(math.pi * t); return 75.0 + (SEA_DECK - 75.0) * t
    return lev_raw(f)
SEA = OB['Sea']
prev = None
for f in range(1, FEND + 1):
    l = level(f)
    if prev is not None and abs(l - prev) < 1e-5 and f not in (110, 330, 1760, 2040, 2110, 2400, 2560, 2900, 2995, 3400, 5018, 5480, FEND):
        continue
    SEA.location = (0, 0, l); SEA.scale = (1, 1, l + 2.2)
    SEA.keyframe_insert('location', index=2, frame=f); SEA.keyframe_insert('scale', index=2, frame=f); prev = l
set_interp(SEA, 'LINEAR')
key_hide(SEA, 1, False); key_hide(SEA, 331, True); key_hide(SEA, 1761, False)
sc['level'] = 0.0
for f in range(1, FEND + 1, 2):
    sc['level'] = level(f); sc.keyframe_insert('["level"]', frame=f)
set_interp(sc, 'LINEAR')

# ================================================================== MAIN: rig + IK
GROOT, RIGO, BODY = append_grafter(RIG, C_CH)
IKT = add_ik(RIGO, C_CH)
for s_ in ('R', 'L'): IKT[s_][2].pole_angle = 0.0
def yawM(yaw): return Matrix.Rotation(math.radians(yaw), 3, 'Z')
def eul(M): return [math.degrees(a) for a in M.to_euler('XYZ')]
ROOTK = {}        # frame -> (x, y, z, yaw, interp)
def stance(f, x, y, z, yaw, interp='CONSTANT'): ROOTK[f] = (x, y, z, yaw, interp)
def stance_at(f):
    ks = sorted(ROOTK); prev_ = [k for k in ks if k <= f]
    k0 = prev_[-1] if prev_ else ks[0]; nxt = [k for k in ks if k > f]
    x, y, z, yaw, it = ROOTK[k0]
    if nxt and it == 'LINEAR':
        k1 = nxt[0]; t = (f - k0) / float(k1 - k0); x1, y1, z1, yw1, _ = ROOTK[k1]
        return x + (x1 - x) * t, y + (y1 - y) * t, z + (z1 - z) * t, yaw + (yw1 - yaw) * t
    return x, y, z, yaw
def W(f, lx, ly, lz):
    x, y, z, yaw = stance_at(f); return V((x, y, z)) + yawM(yaw) @ V((lx, ly, lz))
def WD(f, d): return yawM(stance_at(f)[3]) @ V(d)
BPOSE = {}; LEGS = {}; FACE = []; ARMS = {}
def body(f, lean=0.0, pitch=0.0, yaw=0.0, tilt=0.0, twist=0.0):
    BPOSE[f] = {'Spine': (lean * 0.4, twist * 0.3, 0), 'Spine1': (lean * 0.4, twist * 0.35, 0), 'Spine2': (lean * 0.2, twist * 0.35, 0),
               'Neck': (pitch * 0.4, yaw * 0.4, tilt * 0.4), 'Head': (pitch * 0.6, yaw * 0.6, tilt * 0.6)}
def legs(f, kind, phase=0.0, lift=None):
    if kind == 'stand': d = 0.0; ul = (2, 2); lg = (-3, -3); ft = (1, 1)
    elif kind == 'sit': d = 0.44; ul = (84, 84); lg = (-80, -80); ft = (-4, -4)
    elif kind == 'crouch': d = 0.40; ul = (78, 78); lg = (-118, -118); ft = (40, 40)
    elif kind == 'kneel': d = 0.43; ul = (8, 8); lg = (-92, -92); ft = (-30, -30)
    elif kind == 'walk':
        s = math.sin(phase); d = 0.015 + 0.012 * abs(math.cos(phase))
        ul = (18 * s, -18 * s); lg = (-8 - 30 * max(0, math.cos(phase)), -8 - 30 * max(0, -math.cos(phase))); ft = (4 - 8 * s, 4 + 8 * s)
    ul = list(ul); lg = list(lg); ft = list(ft)
    if lift == 'L': ul[0] += 38; lg[0] -= 55; ft[0] += 10; d += 0.01
    if lift == 'R': ul[1] += 38; lg[1] -= 55; ft[1] += 10; d += 0.01
    LEGS[f] = {'LeftUpLeg': (ul[0], 0, 0), 'RightUpLeg': (ul[1], 0, 0), 'LeftLeg': (lg[0], 0, 0), 'RightLeg': (lg[1], 0, 0),
               'LeftFoot': (ft[0], 0, 0), 'RightFoot': (ft[1], 0, 0), '_d': d}
def walk_cycle(f0, f1, steps_per_s=1.9):
    n = max(2, int((f1 - f0) / 6))
    for i in range(n + 1):
        f = f0 + round((f1 - f0) * i / n); legs(f, 'walk', 2 * math.pi * steps_per_s / 2 * (f - f0) / 60.0)
# arm poses through the IK targets (the rig's rest pose is a relaxed hang): positions in his root frame
def arm_target(f, kind, sd):
    sg = -1 if sd == 'R' else 1; d = LEGS_AT(f)
    if kind == 'hips':    return W(f, 0.02, sg * 0.21, 0.98 - d), WD(f, (0.35, 0, -1)), WD(f, (0, -sg, 0)), 'out'
    if kind == 'balance': return W(f, 0.12, sg * 0.62, 1.08 - d), WD(f, (0.2, sg, -0.3)), V((0, 0, -1)), 'out'
    if kind == 'shrug':   return W(f, 0.32, sg * 0.32, 1.02 - d), WD(f, (0.7, sg * 0.5, 0.1)), V((0, 0, 1)), 'out'
    if kind == 'lap':     return W(f, 0.30, sg * 0.13, 0.60), WD(f, (1, 0, -0.25)), V((0, 0, -1)), 'low'
    if kind == 'gunwale': return W(f, 0.05, sg * 0.50, 0.50), WD(f, (0.4, sg * 0.6, -0.3)), V((0, 0, -1)), 'out'
def arms(f, kind='hang', side='both', kind2=None, t=0.0):
    for sd in (('R', 'L') if side == 'both' else ({'Left': 'L', 'Right': 'R'}.get(side, side),)):
        if kind == 'hang': rest(sd, f); continue
        p, fi, pa, pk = arm_target(f, kind, sd)
        if kind2:
            p2, fi2, pa2, _ = arm_target(f, kind2, sd); p = p.lerp(p2, t); fi = fi.lerp(fi2, t); pa = pa.lerp(pa2, t)
        hand(sd, f, p, fi, pa, 1.0, pk)
        grip(RIGO, f, sd, 'relaxed' if kind != 'balance' else 'flat')
def LEGS_AT(f):
    ks = [k for k in sorted(LEGS) if k <= f]; return LEGS[ks[-1]]['_d'] if ks else 0.0
def handM(side, fingers, palm):
    Y = V(fingers).normalized(); pn = V(palm); pn = (pn - pn.dot(Y) * Y).normalized()
    Z = -pn if side == 'R' else pn
    X = Y.cross(Z); return Matrix((X, Y, Z)).transposed()
def wrist_for(palm_c, M, side):
    pn = -M.col[2] if side == 'R' else M.col[2]
    return V(palm_c) - M.col[1] * 0.085 - pn * 0.028
def pole(side, f, kind='low'):
    sg = -1 if side == 'R' else 1
    if kind == 'low': return W(f, -0.35, sg * 0.75, 0.85)
    if kind == 'out': return W(f, 0.1, sg * 1.0, 1.2)
    if kind == 'back': return W(f, -0.6, sg * 0.5, 0.6)
def hand(side, f, palm_c, fingers, palm, infl=1.0, pk='low'):
    M = handM(side, fingers, palm); key_ik(IKT, side, f, wrist_for(palm_c, M, side), eul(M), pole(side, f, pk), infl)
def rest(side, f):
    tgt, po, ik, cr = IKT[side]; ik.influence = 0; cr.influence = 0
    ik.keyframe_insert('influence', frame=f); cr.keyframe_insert('influence', frame=f)
def fb(f, name, ramp=8): FACE.append((f, name, ramp))
CH.EXPR.update({
    'grimace': {'brows_down': 0.6, 'frown': 0.7, 'vis_E': 0.35, 'annoyed': 0.4},
    'eyeswide': {'eyes_wide': 0.85, 'brows_up': 0.6}, 'surprise_peak': {'surprised': 1.2, 'eyes_wide': 0.7, 'brows_up': 0.6, 'vis_O': 0.3},
    'shrug_face': {'brows_up': 0.7, 'smile_L': 0.4, 'vis_M': 0.3}, 'talk_A': {'vis_A': 0.5, 'brows_up': 0.3}, 'talk_O': {'vis_O': 0.5},
    'worried': {'brows_sad': 0.7, 'frown': 0.35, 'eyes_wide': 0.3}, 'disgust': {'frown': 0.8, 'brows_angry': 0.4, 'annoyed': 0.6},
    'resigned': {'sad': 0.45, 'brows_sad': 0.5, 'smile_L': 0.3}, 'jawdrop': {'surprised': 1.0, 'vis_O': 0.6, 'eyes_wide': 0.8},
})

# ---------------- stances (root = hips x,y on the floor plane z; yaw 0 = facing +X)
STOOP_TOP = 1.75 + 0.15
stance(1, E.x - 0.9, E.y - 5.45, DECK, -86)                        # S0/S1 the ESB deck, faces the camera (south)
stance(232, 3.0, -8.95, 0.15, 95)                                 # S1 end: by his stoop, faces the street (+Y), hidden swap in the dive
stance(425, 3.0, -8.95, 0.15, 95, 'LINEAR'); stance(458, 3.45, -7.75, 0.15, 92)     # S2 two steps to the curb by the drain
stance(845, 3.45, -7.75, 0.15, 92, 'LINEAR'); stance(868, 3.5, -6.0, 0.02, -90)    # S3 steps down into the gutter, kneels facing the curb
stance(1300, WIN_X + 0.95, WT.y + 0.4, 500.05, 180)               # S4/S5 the wall walkway (hidden at 1.2 km)
stance(1730, 1.25, -11.55, STOOP_TOP, 90)                         # S6 top of his stoop (hidden in the whip-dive)
BOAT_HOME = V((1.2, -5.15, 0.0))
# boat + seat: stance follows the boat every 2 frames (keys added after the boat path is known)

# ================================================================== the boat (Zodiac, white tubes), tied at his stoop, rides the level
BOAT = OB[sc['BOAT']]
bpy.context.view_layer.update()
B_SCALE = BOAT.scale.copy()
B_OFF = V((-0.79, -2.105, 0.0))      # the GLB root sits at the hull's corner (stern, port, keel): centre it
DRAFT = 0.18
def boat_xy(f):
    k = [(1, BOAT_HOME.x, BOAT_HOME.y), (5040, BOAT_HOME.x, BOAT_HOME.y), (5300, E.x - 48, E.y - 34), (5440, E.x - 18, E.y - 16), (5480, E.x - 3.0, E.y - 8.6)]
    if f <= k[0][0]: return V((k[0][1], k[0][2], 0))
    for a, b in zip(k, k[1:]):
        if a[0] <= f <= b[0]:
            t = smooth((f - a[0]) / float(b[0] - a[0])); return V((a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t, 0))
    return V((k[-1][1], k[-1][2], 0))
def boat_yaw(f): return piece([(1, 0.0), (5040, 0.0), (5300, 30.0), (5480, 0.0)], f)
def boat_z(f):
    l = level(f); bob = 0.03 * math.sin(f / 23.0) + 0.015 * math.sin(f / 9.0) if l > 0.4 else 0.0
    return max(0.02, l - DRAFT + bob)
def boat_M(f):
    """boat frame: origin at the hull centre on the keel; local +X across (to the north tube), +Y toward the bow (world -X at yaw 0)"""
    p = boat_xy(f); p.z = boat_z(f); fl = level(f) > 0.4
    r = 0.6 * math.sin(f / 31.0) if fl else 0.0; pz = 0.8 * math.sin(f / 19.0) if fl else 0.0
    return Matrix.Translation(p) @ Euler((math.radians(r), math.radians(pz), math.radians(90 + boat_yaw(f))), 'XYZ').to_matrix().to_4x4()
for f in range(1700, FEND + 1, 2):
    BOAT.matrix_world = boat_M(f) @ Matrix.Translation(B_OFF) @ Matrix.Diagonal((*B_SCALE, 1.0))
    BOAT.keyframe_insert('location', frame=f); BOAT.keyframe_insert('rotation_euler', frame=f)
set_interp(BOAT, 'LINEAR')
show_ranges(BOAT, [(2150, FEND)])
for o in BOAT.children_recursive: show_ranges(o, [(2150, FEND)])
SEAT_HIPS = V((-0.60, 0.75, 0.17))    # on the south tube, feet on the floor (floor 0.17 m above the keel), facing inboard (+X)
def seat_world(f):
    return boat_M(f) @ SEAT_HIPS
for f in range(2150, 5520, 2):
    p = seat_world(f); stance(f, p.x, p.y, p.z, 90 + boat_yaw(f) + 0.0, 'LINEAR')
stance(5520, E.x - 0.9, E.y - 5.45, DECK, -86)                    # S14/S15 standing on the roof deck (hidden in the mast tilt)

# ================================================================== the performance (FK body, legs, arms, IK palms, face)
# S0/S1 hook on the deck: grimace, lifts the left slide away from the ripple, arms out for balance; shakes head; then gone
legs(1, 'stand', lift='L'); legs(14, 'stand', lift='L'); legs(40, 'stand'); legs(230, 'stand')
arms(1, 'balance'); arms(40, 'hang'); arms(70, 'hips'); arms(230, 'hips')
body(1, -4, 14, -6, 4); body(20, -2, 18, 4, -3); body(45, 2, 22, 0, 0); body(62, 2, 20, -14, 0); body(76, 2, 20, 14, 0); body(90, 2, 18, -10, 0); body(110, 4, 8, 0, 0)
fb(1, 'grimace', 1); fb(30, 'disgust', 8); fb(60, 'worried', 8); fb(96, 'resigned', 10)
# S1 end at the stoop (f330-418): dry street, a shrug at "almost nothing"
body(232, 2, 6, 0, 0); body(340, 2, 2, -10, 0); body(372, 2, 4, 8, 4); body(396, 3, 2, 0, 0)
arms(232, 'hang'); arms(360, 'hang'); arms(378, 'shrug'); arms(404, 'shrug'); arms(420, 'hang')
legs(232, 'stand'); legs(424, 'stand')
fb(330, 'neutral'); fb(360, 'talk_A', 6); fb(378, 'shrug_face', 6); fb(410, 'halfsmile', 8)
# S2: two steps to the curb, crouches, points at the trickle running into the drain (443-560), stands, looks west (rivers)
walk_cycle(425, 458)
legs(462, 'stand'); legs(478, 'crouch'); legs(560, 'crouch'); legs(585, 'stand'); legs(844, 'stand')
body(460, 4, 10, 0, 0); body(480, 24, 30, 0, 0); body(520, 26, 34, 10, 0); body(560, 24, 30, -4, 0); body(590, 4, 0, -30, 0); body(700, 2, -6, -40, 0); body(844, 2, 4, 0, 0)
arms(458, 'hang'); arms(588, 'hang'); arms(844, 'hang', 'Left')
# right hand points down at the trickle (no contact)
hand('R', 478, W(478, 0.25, -0.22, 0.35), WD(478, (0.6, 0.0, -0.8)), WD(478, (0, 1, 0)), 0.0)
hand('R', 492, W(492, 0.55, -0.12, 0.32), WD(492, (0.75, 0.15, -0.65)), WD(492, (0, 0.2, -1)), 1.0, 'out')
hand('R', 552, W(552, 0.55, -0.14, 0.33), WD(552, (0.75, 0.2, -0.65)), WD(552, (0, 0.2, -1)), 1.0, 'out')
rest('R', 575); rest('L', 1)
grip(RIGO, 478, 'R', 'relaxed'); grip(RIGO, 492, 'R', 'point'); grip(RIGO, 556, 'R', 'point'); grip(RIGO, 572, 'R', 'relaxed')
grip(RIGO, 1, 'L', 'relaxed'); grip(RIGO, 1, 'R', 'relaxed')
fb(443, 'focus'); fb(500, 'talk_A', 6); fb(530, 'eyeswide', 6); fb(590, 'worried', 8); fb(700, 'talk_O', 6); fb(780, 'worried', 8)
# S3: into the gutter, kneels, SLAPS the orange seal mat flat on the grate with both palms (880), presses, sits back, stands
legs(846, 'walk', 0.0); legs(856, 'walk', 1.6); legs(866, 'stand'); legs(878, 'kneel'); legs(990, 'kneel'); legs(1010, 'stand'); legs(1214, 'stand')
body(866, 4, 10, 0, 0); body(876, 30, 26, 0, 0); body(884, 58, 22, 0, 0); body(905, 56, 20, 0, 0); body(960, 50, 4, 0, 0); body(990, 20, 0, 0, 0); body(1010, 4, 0, 0, 0)
MAT_C = DRAIN + V((0, 0, 0.035))
for sd, dy in (('R', -0.22), ('L', 0.22)):
    pc = lambda f, h: V((MAT_C.x + dy * (-1 if sd == 'R' else -1) * 0 + (dy), MAT_C.y + 0.05, MAT_C.z + h))
    # facing -Y: his right is -X... palms left/right of the drain centre along X
    hx = -0.2 if sd == 'R' else 0.2
    hand(sd, 866, W(866, 0.2, (-0.22 if sd == 'R' else 0.22), 0.9), WD(866, (0.2, 0, -1)), WD(866, (0, (1 if sd == 'R' else -1), 0)), 0.0)
    hand(sd, 874, V((MAT_C.x + hx, MAT_C.y + 0.12, MAT_C.z + 0.42)), V((0, -1, -0.25)), V((0, 0, -1)), 1.0, 'back')
    hand(sd, 880, V((MAT_C.x + hx, MAT_C.y + 0.08, MAT_C.z + 0.012)), V((0, -1, 0)), V((0, 0, -1)), 1.0, 'back')
    hand(sd, 960, V((MAT_C.x + hx, MAT_C.y + 0.08, MAT_C.z + 0.012)), V((0, -1, 0)), V((0, 0, -1)), 1.0, 'back')
    hand(sd, 978, V((MAT_C.x + hx * 1.3, MAT_C.y + 0.35, MAT_C.z + 0.5)), V((0, -0.6, -0.8)), V((0, 0.3, -1)), 1.0, 'back')
    rest(sd, 992)
    grip(RIGO, 872, sd, 'flat'); grip(RIGO, 976, sd, 'flat'); grip(RIGO, 994, sd, 'relaxed')
arms(992, 'hang')
fb(860, 'determined', 8); fb(878, 'effort', 4); fb(900, 'determined', 8); fb(990, 'proud', 8)
# S4 wall walkway: palms on the parapet top, looks over the city (1500-1640)
legs(1300, 'stand'); legs(1714, 'stand')
body(1300, 6, 14, 0, 0); body(1560, 10, 22, -8, 0); body(1600, 10, 26, 10, 0); body(1640, 4, 10, 0, 0)
PAR_TOP = 500.0 + 1.05
for sd, dy in (('R', 0.25), ('L', -0.25)):
    # facing -X: his right is +Y
    hand(sd, 1300, W(1300, 0.5, (-0.25 if sd == 'R' else 0.25), PAR_TOP - 500.05 + 0.012) , WD(1300, (1, 0, 0)), V((0, 0, -1)), 1.0)
    hand(sd, 1636, W(1636, 0.5, (-0.25 if sd == 'R' else 0.25), PAR_TOP - 500.05 + 0.012), WD(1636, (1, 0, 0)), V((0, 0, -1)), 1.0)
    grip(RIGO, 1300, sd, 'flat'); grip(RIGO, 1636, sd, 'flat')
rest('L', 1650)
fb(1300, 'awe', 8); fb(1560, 'awe_smile', 8); fb(1610, 'knowing', 8)
# S5 START: wind-up and a right palm slap on the button (1668), determined nod
BTN = SB + V((0, 0, 1.03))
hand('R', 1648, W(1648, 0.5, -0.25, PAR_TOP - 500.05 + 0.012), WD(1648, (1, 0, 0)), V((0, 0, -1)), 1.0)
hand('R', 1658, BTN + V((0.0, 0.0, 0.28)), V((-0.3, -0.2, -0.8)), V((0, 0, -1)), 1.0, 'out')
hand('R', 1668, BTN + V((0.0, 0.0, 0.012)), V((-0.6, -0.1, -0.2)), V((0, 0, -1)), 1.0, 'out')
hand('R', 1690, BTN + V((0.0, 0.0, 0.012)), V((-0.6, -0.1, -0.2)), V((0, 0, -1)), 1.0, 'out')
hand('R', 1706, BTN + V((0.05, 0.1, 0.3)), V((-0.5, 0, -0.8)), V((0, 0, -1)), 1.0, 'out')
rest('R', 1716)
grip(RIGO, 1650, 'R', 'flat'); grip(RIGO, 1716, 'R', 'relaxed'); arms(1650, 'hang', 'Left'); arms(1716, 'hang')
body(1648, 4, 10, 0, 0); body(1658, 6, 22, -30, 0); body(1668, 14, 30, -36, 0); body(1680, 6, 4, -20, 0); body(1690, 6, 18, -20, 0); body(1710, 4, 4, 0, 0)
fb(1648, 'determined', 6); fb(1668, 'determined', 4); fb(1690, 'proud', 8)
# S6 top of the stoop, the sea spreads; he looks down, steps back as it laps the bottom step, lifts a foot (2030)
legs(1730, 'stand'); legs(2018, 'stand'); legs(2030, 'stand', lift='R'); legs(2050, 'stand'); legs(2110, 'stand')
arms(1730, 'hang'); arms(1900, 'hips'); arms(2025, 'balance'); arms(2060, 'hang')
body(1730, 2, 4, 0, 0); body(1800, 6, 26, -10, 0); body(1880, 6, 30, 12, 0); body(1960, 6, 28, 0, 0); body(2030, 8, 34, 0, -4); body(2080, 4, 10, 0, 0)
fb(1740, 'neutral'); fb(1790, 'eyeswide', 6); fb(1880, 'worried', 8); fb(2010, 'surprise_peak', 5); fb(2045, 'disgust', 8)
# S7-S13 in the boat (seated): palms resting on the tube (gunwale), reactions, looking over the side
legs(2150, 'sit'); legs(5518, 'sit')
body(2150, 6, 6, 0, 0); body(2300, 10, 24, 30, 0); body(2380, 12, 30, 40, 0); body(2460, 6, 8, 0, 0); body(2560, 6, 10, -20, 0); body(2700, 14, 32, 45, 0)
body(2800, 10, 10, 20, -6); body(2900, 6, -4, 0, 0); body(3000, 2, -20, 0, 0); body(3150, 2, -32, 20, 0); body(3300, 6, 10, -10, 0); body(3420, 8, 30, 30, 0)
fb(2150, 'worried'); fb(2300, 'eyeswide', 6); fb(2380, 'surprise_peak', 6); fb(2470, 'worried', 8); fb(2700, 'grimace', 6); fb(2830, 'eyeswide', 6)
fb(2920, 'worried', 8); fb(3000, 'awe', 8); fb(3200, 'awe', 8); fb(3390, 'jawdrop', 6)
# S10: pats his pockets (hands on his own thighs = self-contact), jaw drop (phone!)
body(3460, 4, 10, 0, 0); body(3472, 14, 30, 0, 0); body(3500, 12, 26, 0, 0); body(3520, 2, -6, 0, 0); body(3560, 2, -14, 10, 0)
for f_ in (3470, 3482, 3494, 3506):
    for sd in ('R', 'L'):
        sg = -1 if sd == 'R' else 1
        up = 0.05 if (f_ // 12) % 2 else 0.0
        hand(sd, f_, W(f_, 0.25, sg * 0.16, 0.08 + up), WD(f_, (1, 0, -0.15)), V((0, 0, -1)), 1.0)
for sd in ('R', 'L'): grip(RIGO, 3468, sd, 'flat')
fb(3460, 'focus', 6); fb(3478, 'worried', 6); fb(3520, 'jawdrop', 5); fb(3600, 'worried', 8)
# S11: watches the dive panel beside the boat (head follows the icon down, then up), winces at the time
body(3750, 6, -6, -40, 0); body(3820, 8, 6, -42, 0); body(4000, 10, 22, -44, 0); body(4130, 10, 28, -40, 0); body(4300, 6, 4, -40, 0); body(4440, 4, -10, -30, 0); body(4480, 4, 0, -10, 0)
fb(3750, 'focus', 8); fb(3830, 'talk_A', 6); fb(3960, 'worried', 8); fb(4130, 'eyeswide', 5); fb(4250, 'effort', 8); fb(4440, 'grimace', 6)
# S12: points at the pools one by one (right arm), big eyes on "eight"
for i in range(8):
    f_ = 4840 + i * 12
    hand('R', f_, W(f_, 0.55, -0.35 + i * 0.03, 0.55 + i * 0.01), WD(f_, (0.9, -0.2 + i * 0.05, 0.1)), V((0, 0, -1)), 1.0, 'out')
grip(RIGO, 4830, 'R', 'point'); grip(RIGO, 4950, 'R', 'point'); grip(RIGO, 4975, 'R', 'relaxed'); rest('R', 4830 - 1) if False else None

body(4505, 6, 8, 0, 0); body(4600, 4, -10, -20, 0); body(4700, 4, -4, 0, 0); body(4840, 6, 0, -30, 0); body(4930, 6, 0, 20, 0); body(4990, 4, 6, 0, 0)
fb(4505, 'worried'); fb(4700, 'eyeswide', 6); fb(4850, 'talk_A', 6); fb(4930, 'surprise_peak', 6); fb(4980, 'resigned', 8)
# S13: looks up at the ESB crown approaching
body(5018, 4, -10, 0, 0); body(5200, 2, -28, -10, 0); body(5400, 2, -34, 10, 0); body(5520, 4, -10, 0, 0)
fb(5018, 'awe', 8); fb(5300, 'awe_smile', 8); fb(5450, 'eyeswide', 6)
# S14-S15 standing on the roof: plants the slides, palms on hips, looks around; the hook pose (lifts the slide), resigned shrug
legs(5520, 'stand'); legs(5700, 'stand'); legs(5716, 'stand', lift='L'); legs(5735, 'stand', lift='L'); legs(5760, 'stand'); legs(FEND, 'stand')
arms(5520, 'hips'); arms(5700, 'hips'); arms(5716, 'balance'); arms(5760, 'hang'); arms(5790, 'shrug'); arms(5840, 'shrug'); arms(5880, 'hang')
body(5520, 2, 6, 0, 0); body(5590, 2, 10, -40, 0); body(5640, 2, 10, 40, 0); body(5690, 2, 20, 0, 0); body(5716, -4, 16, -6, 4); body(5760, 2, 10, 0, 0); body(5810, 2, 4, 0, 6); body(FEND, 2, 2, 0, 0)
fb(5532, 'neutral'); fb(5590, 'awe', 8); fb(5650, 'worried', 8); fb(5712, 'grimace', 4); fb(5790, 'resigned', 8); fb(5850, 'shrug_face', 8)

# seated arms: follow the boat every 4 frames (lap <-> resting on the tube, blended over 24 frames)
SEAT_ARMS = [(2150, 'lap'), (2290, 'gunwale'), (2490, 'lap'), (2690, 'gunwale'), (2990, 'lap')]
def seat_mode(f):
    cur = SEAT_ARMS[0][1]
    for k, (f0, m) in enumerate(SEAT_ARMS):
        if f >= f0:
            prevm = SEAT_ARMS[k - 1][1] if k else m
            t = (f - f0) / 24.0
            cur = (prevm, m, smooth(t)) if t < 1 else (m, None, 0)
    return cur if isinstance(cur, tuple) else (cur, None, 0)
for f in range(2150, 5519, 4):
    m1, m2, t = seat_mode(f)
    for sd in ('R', 'L'):
        if 3456 <= f <= 3528 and True: continue                  # S10 pocket pats (both hands)
        if sd == 'R' and 4824 <= f <= 4980: continue             # S12 pointing at the pools
        arms(f, m1, sd, m2, t)

# ---------------- key it all
rngi = random.Random(7)
fr_sorted = sorted(BPOSE)
for f in fr_sorted: key_pose(RIGO, f, BPOSE[f])
for f in range(1, FEND, 36):          # breathing + micro drift on long holds
    prev_ = [g for g in fr_sorted if g <= f]
    if not prev_: continue
    nxt = [g for g in fr_sorted if g > f]
    if (nxt and nxt[0] - f < 12) or f - prev_[-1] < 12: continue
    br = 1.4 * math.sin(f / 36 * math.pi)
    pz = {k: (v[0] + (br if k in ('Spine1', 'Spine2') else 0) + rngi.uniform(-0.8, 0.8), v[1] + rngi.uniform(-2.5, 2.5), v[2]) for k, v in BPOSE[prev_[-1]].items()}
    key_pose(RIGO, f, pz)
hips = RIGO.pose.bones[P + 'Hips']
for f in sorted(LEGS):
    d = LEGS[f]; key_pose(RIGO, f, {k: v for k, v in d.items() if not k.startswith('_')})
    hips.location = (0, -d['_d'], 0); hips.keyframe_insert('location', frame=f)
for f in sorted(ROOTK):
    x, y, z, yaw, it = ROOTK[f]
    GROOT.location = (x, y, z); GROOT.rotation_euler = (0, 0, math.radians(yaw))
    GROOT.keyframe_insert('location', frame=f); GROOT.keyframe_insert('rotation_euler', frame=f)
for fc in iter_fcurves(GROOT.animation_data.action):
    for k in fc.keyframe_points:
        it = ROOTK.get(int(round(k.co.x)), (0, 0, 0, 0, 'CONSTANT'))[4]
        k.interpolation = 'LINEAR' if it == 'LINEAR' else 'CONSTANT'
def hold_gaps(idb, gap=40, path_filter=None):
    ad = idb.animation_data
    if not ad or not ad.action: return
    for fc in iter_fcurves(ad.action):
        if path_filter and not any(p in fc.data_path for p in path_filter): continue
        kp = fc.keyframe_points
        for i in range(len(kp) - 1):
            if kp[i + 1].co.x - kp[i].co.x > gap: kp[i].interpolation = 'CONSTANT'
hold_gaps(RIGO, 60, ['constraints'])
CH.face_beats(BODY, FACE, FEND)
blink_f = sorted(set([f for f in range(50, FEND, 150)] + [380, 600, 990, 1620, 2060, 2470, 3530, 4460, 5560, 5800]))
CH.blinks(BODY, blink_f)
sc['ROOT_JUMPS'] = [232, 1300, 1730, 2150, 5520]
exec(open(os.path.join(HERE, 'film_devices.py')).read())
exec(open(os.path.join(HERE, 'film_camera.py')).read())
bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False)
print('FILM_SAVED', OUT)
