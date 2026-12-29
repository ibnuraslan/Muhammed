"""WTF-007 "A Live Worm Was Crawling Under Her Eye" (TRUE WTF, client sheet Dec 23/24 2026).
blender -b base.blend --python film.py -- TEX_DIR ASSET_DIR BRAND_DIR VO.mp3 OUT.blend
base.blend = base_strip.py on CantBlink_v201 (our exam room, macro eye, MAIN + WOMAN rigs). This script adds the new sets
(sets_new.py), the worm / incision / tools, the performances, the cutaway, the globe, the camera, the compositor and the render
settings. Plan: blender/director/plans/WTF-007_PLAN.md (frames are VO frames: 1 + round(s * 60), film 1-1800).
Cast: WOMAN = the patient ("she"); MAIN = the eye doctor (mustard tee, his canon look)."""
import bpy, sys, os, math, random
from mathutils import Vector, Matrix, Euler, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from lib import *
import cast, worm
from cast import Character, P, child_of

A = sys.argv[sys.argv.index('--') + 1:]
TEX, AS, BRAND = [os.path.abspath(x) + '/' for x in A[:3]]
VO, OUT = os.path.abspath(A[3]), os.path.abspath(A[4])
FEND = 1800
sc = bpy.context.scene; OB = bpy.data.objects; V = Vector
sc.frame_start, sc.frame_end = 1, FEND
exec(open(os.path.join(HERE, 'sets_new.py')).read())


def key_hide_all(o, ranges):
    key_hide(o, 1, True)
    for a, b in ranges:
        key_hide(o, a, False); key_hide(o, b + 1, True)


# ====================================================================== SHOTS (frame ranges)
SH = {1: (1, 196), 2: (197, 412), 4: (413, 519), 5: (520, 757), 6: (758, 905), 7: (906, 1253),
      8: (1254, 1430), 9: (1431, 1671), 10: (1672, FEND)}
# v207 (director final review): the extraction macro and the cutaway are cut into short beats intercut with the characters
INTER = [(601, 655), (736, 757), (996, 1035), (1136, 1170)]
SET_RANGES = {'BATH': [(1, 412), (1672, FEND)], 'EYE': [(520, 600), (656, 735)],
              'EXAM': [(413, 519)] + INTER[:2] + [(758, 905)] + INTER[2:] + [(1254, 1671)], 'NEWPROPS': INTER[:2] + [(758, 905)] + INTER[2:] + [(1254, 1671)],
              'CUT': [(906, 995), (1036, 1135), (1171, 1253)]}
CHAR_RANGES = {'MAIN': [(488, 519), (601, 655), (758, 905), (996, 1035), (1254, 1671)],
               'WOMAN': [(1, 412), (413, 519), (601, 655), (736, 757), (758, 905), (996, 1035), (1136, 1170), (1254, 1671), (1672, FEND)]}


# ====================================================================== cast (existing rigs, existing IK rigs)
class Char(Character):
    def add_ik(self):
        T = {}
        for s, S in (('R', 'Right'), ('L', 'Left')):
            tgt = OB[self.p + '_IK_' + s]; pole = OB[self.p + '_Pole_' + s]
            ik = self.rig.pose.bones[P + S + 'ForeArm'].constraints['IK']; cr = self.rig.pose.bones[P + S + 'Hand'].constraints['HandRot']
            T[s] = (tgt, pole, ik, cr)
        return T


M = Char('Main', OB['Main_Rig'], OB['Main_Body'], OB['MAIN_ROOT'], bpy.data.collections['MAIN'])
W = Char('Woman', OB['Woman_Rig'], OB['Woman_Body'], OB['WOMAN_ROOT'], bpy.data.collections['WOMAN'])
# MAIN wardrobe: his canon mustard tee (brief: main man look), off-white chinos are the rig's own
for n in bpy.data.materials['Main_Shirt'].node_tree.nodes:
    if n.type == 'GROUP' and n.node_tree and n.node_tree.name.startswith('ShirtSwap'):
        n.inputs['Use Original'].default_value = 0.0; n.inputs['Shirt Colour'].default_value = (*srgb('#C9961E'), 1)


def seat_hands(ch, f, side='both', z=None, fwd=0.30, out=0.12, grip='rest'):
    zz = z if z is not None else 0.60
    for s, sg in (('R', -1), ('L', 1)):
        if side not in ('both', s): continue
        ch.hand_local(s, f, (fwd, sg * out, zz), (1, 0, -0.3), (0, 0, -1), 1.0, 'seat'); ch.grip(f, s, grip)


# positions (SEATING RULE values measured and checked in CantBlink_v201 for this exact chair, stool and these rigs)
W_BATH = (100.0, -0.14, 0.0, 90)          # standing at the vanity, facing the mirror (+Y)
W_CHAIR = (20.80, 0.75, 0.14, 180)        # exam armchair, facing the doctor (-X)
M_STOOL = (19.45, 0.75, 0.0, 0)           # exam stool, facing her (+X)
M_DESK = (18.64, 1.70, 0.0, 90)           # standing at the desk, facing it (+Y): dish and globe in front of him
W.stance(1, *W_BATH); W.stance(413, *W_CHAIR); W.stance(1672, *W_BATH)
W.rest('R', 1672); W.rest('L', 1672)
W.legs(1, 'stand'); W.legs(412, 'stand'); W.legs(413, 'sit_w'); W.legs(1671, 'sit_w'); W.legs(1672, 'stand'); W.legs(FEND, 'stand')
M.stance(1, *M_STOOL); M.stance(758, *M_DESK); M.stance(1431, *M_STOOL)
M.legs(1, 'sit_stool'); M.legs(757, 'sit_stool'); M.legs(758, 'stand_w'); M.legs(1430, 'stand_w'); M.legs(1431, 'sit_stool'); M.legs(FEND, 'sit_stool')

# ---------------------------------------------------------------- WOMAN, bathroom (S1, S2, S12)
W.rest('R', 1); W.rest('L', 1)
# S1 flinch: shoulders up, head jerks back + tilts, the right eye squeezes; then she leans to the mirror (S2)
for f, a in ((1, (2, -6, 4, 6)), (20, (0, -10, 8, 9)), (45, (1, -4, 2, 4)), (73, (0, -9, 10, 8)), (95, (2, -3, 4, 3)),
             (130, (3, -2, -2, 0)), (160, (4, -2, 4, -2)), (196, (6, -3, 2, 0)), (225, (12, -8, 0, -2)), (260, (16, -12, -2, -3)),
             (300, (17, -13, 2, -2)), (335, (18, -14, -2, -2))):
    W.body(f, *a)
for f, a in ((1672, (11, -12, 0, 0)), (1700, (12, -13, -2, -1)), (1730, (12, -12, 2, 1)), (1766, (8, -6, 2, 2)), (1784, (2, -10, 9, 8)), (1800, (3, -7, 4, 6))):
    W.body(f, *a)
for f, e, r in ((1, 'hurt', 4), (24, 'strain', 6), (52, 'surprise', 6), (80, 'hurt', 6), (108, 'strain', 6), (136, 'surprise', 6),
                (166, 'concern', 6), (200, 'concern', 6), (236, 'strain', 6), (268, 'surprise', 8), (300, 'surprise', 6), (322, 'strain', 4),
                (1672, 'strain', 4), (1698, 'surprise', 6), (1730, 'strain', 6), (1766, 'concern', 4), (1782, 'hurt', 4), (1792, 'strain', 4)):
    W.fb(f, e, r)
# S2: she leans in to the mirror with both palms flat on the vanity counter (the plan's one contact; out of the S1 close-up)
_hit = bpy.context.scene.ray_cast(bpy.context.view_layer.depsgraph, V((100.0, VAN_FRONT + 0.06, 1.5)), V((0, 0, -1)))
COUNTER_Z = _hit[1].z if _hit[0] and _hit[1].z < 0.98 else 0.86
print('COUNTER_Z', COUNTER_Z, _hit[4].name if _hit[0] else None)
for s_, sg in (('R', 1), ('L', -1)):
    palm = V((100.0 + sg * 0.20, VAN_FRONT + 0.075, COUNTER_Z + 0.018))
    W.hand(s_, 206, palm + V((0, -0.06, 0.10)), V((0, 1, -0.25)), V((0, 0, -1)), 0.0, 'low'); W.grip(206, s_, 'relaxed')
    W.hand(s_, 222, palm + V((0, -0.01, 0.02)), V((0, 1, -0.10)), V((0, 0, -1)), 1.0, 'low'); W.grip(222, s_, 'flat')
    W.hand(s_, 230, palm, V((0, 1, -0.05)), V((0, 0, -1)), 1.0, 'low')
    W.hand(s_, 335, palm, V((0, 1, -0.05)), V((0, 0, -1)), 1.0, 'low')
W.lid_hold = {1: (0.10, 0.62), 40: (0.05, 0.45), 100: (0.02, 0.30), 170: (0.0, 0.12), 230: (0.0, 0.0),
              413: (0.0, 0.0), 1672: (0.0, 0.0), 1766: (0.04, 0.25), 1784: (0.10, 0.62)}
W.BLINKS = [150, 214, 400, 445, 1460, 1530, 1600, 1660]   # v206: no blink while the worm close-ups run (f290-398, f1672-1765)

# ---------------------------------------------------------------- WOMAN, exam (S4, S9), hands on her thighs
seat_hands(W, 413, fwd=0.24, z=0.555); seat_hands(W, 1671, fwd=0.24, z=0.555)
for f, a in ((413, (3, 0, 0, 0)), (440, (3, -4, -4, 2)), (470, (4, -2, 2, 0)), (499, (3, -2, 0, 0)),
             (1431, (3, -2, 0, 0)), (1460, (4, 0, 2, -2)), (1482, (2, -6, -2, 3)), (1500, (-2, -10, 0, 4)), (1530, (0, -4, -6, 2)),
             (1560, (3, 6, -4, 0)), (1590, (3, 2, -12, -3)), (1605, (3, 2, 12, 3)), (1620, (3, 3, -11, -2)), (1635, (3, 2, 10, 2)),
             (1650, (3, 3, -3, 0)), (1671, (4, 2, 0, 0))):
    W.body(f, *a)
for f, e, r in ((413, 'calm', 4), (440, 'concern', 8), (470, 'hopeful', 6),
                (1431, 'concern', 6), (1460, 'hopeful', 6), (1482, 'surprise', 4), (1500, 'strain', 6), (1530, 'hurt', 6), (1562, 'surprise', 6),
                (1588, 'sad_peak', 8), (1620, 'hurt', 6), (1648, 'strain', 6)):
    W.fb(f, e, r)

# v207: her reactions in the armchair intercut with the extraction and the cutaway
for f, a_ in ((736, (2, -6, -2, 3)), (757, (0, -9, 2, 4)), (1136, (2, -4, 4, 2)), (1152, (0, -10, -2, 4)), (1170, (1, -8, 2, 3))):
    W.body(f, *a_)
for f, e, r in ((736, 'surprise', 4), (746, 'strain', 6), (1136, 'concern', 4), (1146, 'hurt', 6), (1160, 'strain', 6)):
    W.fb(f, e, r)
# ---------------------------------------------------------------- MAIN, exam stool (S4, S9)
for f in (1, 413, 499, 519):
    seat_hands(M, f, z=0.76, fwd=0.32)   # stool values (checked in CantBlink S12/S17; the OR values sank into his thighs)
for f, a in ((413, (9, 3, 2, 0)), (430, (11, 5, -3, 2)), (450, (12, 6, 2, -2)), (470, (11, 3, -4, 0)), (499, (12, 5, 0, 0)), (519, (12, 4, 2, 0)),
             (601, (14, 7, 3, 0)), (625, (15, 8, -2, 2)), (655, (14, 6, 2, 0))):   # v207: the doctor at work during the extraction   # eyes on her eye, not his lap
    M.body(f, *a)
for f, e, r in ((413, 'focus', 6), (432, 'concentrate', 8), (452, 'squint', 6), (472, 'focus', 6), (490, 'concentrate', 6), (506, 'focus', 6), (601, 'concentrate', 6), (620, 'squint', 6), (640, 'focus', 6)):
    M.fb(f, e, r)
seat_hands(M, 1431, z=0.76, fwd=0.32); seat_hands(M, 1468, z=0.76, fwd=0.32)
# "inside her body": open palm offered toward her (the pose checked in CantBlink S17 from this same stool)
M.hand_local('R', 1484, (0.44, -0.14, 1.02), (1.0, 0.05, 0.15), (0, 0, 1), 1.0, 'low'); M.grip(1476, 'R', 'flat')
M.hand_local('R', 1522, (0.45, -0.13, 1.04), (1.0, 0.05, 0.15), (0, 0, 1), 1.0, 'low')
seat_hands(M, 1548, side='R', z=0.76, fwd=0.32); seat_hands(M, FEND, z=0.76, fwd=0.32)
for f, a in ((1431, (6, 4, 4, 0)), (1460, (8, 6, 2, 2)), (1484, (9, 4, 6, 0)), (1520, (8, 6, 4, 0)), (1560, (7, 4, 4, 0)),
             (1590, (7, 12, 4, 0)), (1604, (7, 2, 4, 0)), (1618, (7, 12, 4, 0)), (1632, (7, 2, 4, 0)), (1671, (7, 6, 4, 0))):
    M.body(f, *a)
for f, e, r in ((1431, 'concern', 6), (1456, 'explain', 6), (1480, 'explain_O', 6), (1500, 'knowing', 6), (1540, 'concern', 6),
                (1588, 'nod_ok', 6), (1630, 'concern', 6), (1660, 'warm', 6)):
    M.fb(f, e, r)

# ---------------------------------------------------------------- MAIN, desk: the dish (S6) and the globe (S8)
M.rest('R', 758); M.rest('L', 758)
# v207: the doctor explains at the desk, turned toward her ("enters the human body")
for f, a_ in ((996, (6, 2, -26, 0)), (1012, (6, 6, -30, 2)), (1035, (6, 2, -28, 0))):
    M.body(f, *a_)
for f, e, r in ((996, 'explain', 4), (1010, 'explain_O', 6), (1026, 'knowing', 6)):
    M.fb(f, e, r)
for f, a in ((758, (12, 26, -6, 0)), (790, (13, 28, -2, 2)), (821, (6, 2, -8, 0)), (836, (6, -4, -12, 2)), (848, (6, 3, -12, 0)),
             (860, (6, -3, -12, -2)), (880, (12, 24, -4, 0)), (905, (13, 28, -2, 0))):
    M.body(f, *a)
for f, e, r in ((758, 'calm', 6), (790, 'explain_O', 8), (818, 'aha', 6), (836, 'knowing', 6), (852, 'browsup_peak', 8), (880, 'calm', 6)):   # impressed, no teeth
    M.fb(f, e, r)
# globe: spin settles with Nigeria toward him, LEFT index fingertip on Nigeria (one contact), then withdraws to rest
bpy.context.view_layer.update()
GLB_.rotation_euler = (0, 0, 0)
NIG_LAT, NIG_LON, UK_LAT, UK_LON = 9.1, 8.7, 53.5, -1.8
def globe_world(lat, lon, rz, r=None):
    loc = latlon(lat, lon, r if r else GR_ * 1.004)
    return GPIV.matrix_world @ (Matrix.Rotation(rz, 4, 'Z') @ loc)
# rotate so Nigeria faces him (direction from the globe to his chest), computed in the pivot frame
to_main = (V((M_DESK[0], M_DESK[1], 1.0)) - GLOBE_C).normalized()
loc_n = latlon(NIG_LAT, NIG_LON)
best = min(range(0, 360, 2), key=lambda d: (globe_world(NIG_LAT, NIG_LON, math.radians(d)) - GLOBE_C).normalized().dot(-to_main))
RZ_END = math.radians(best) + math.radians(-14)   # a little toward the camera side (still reachable)
for f, z in ((1, RZ_END - 2.6), (1254, RZ_END - 0.9), (1262, RZ_END), (1700, RZ_END)):
    GLB_.rotation_euler.z = z; GLB_.keyframe_insert('rotation_euler', index=2, frame=f)
for fc in iter_fcurves(GLB_.animation_data.action):
    for k in fc.keyframe_points: k.interpolation = 'BEZIER'; k.easing = 'EASE_OUT'
TOUCH = globe_world(NIG_LAT, NIG_LON, RZ_END, GR_ * 1.0)
nrm = (TOUCH - GLOBE_C).normalized()
fing = (-nrm + V((0, 0, -0.25))).normalized()
palm_dn = V((0, 0, -1))
for f, a in ((1254, (14, 30, -10, 0)), (1262, (16, 32, -12, -2)), (1300, (16, 30, -8, 0)), (1322, (10, 14, -4, 0)), (1350, (8, 6, -20, 0)),
             (1380, (8, 10, -16, 2)), (1410, (8, 6, -22, 0)), (1430, (8, 8, -20, 0))):
    M.body(f, *a)
M.hand('L', 1238, M.W(1238, 0.30, 0.22, 0.95), fing, palm_dn, 0.6, 'low'); M.grip(1238, 'L', 'point')
M.hand('L', 1254, TOUCH - fing * 0.135 - nrm * 0.0, fing, palm_dn, 1.0, 'low')
M.hand('L', 1262, TOUCH - fing * 0.104, fing, palm_dn, 1.0, 'low')
M.hand('L', 1298, TOUCH - fing * 0.104, fing, palm_dn, 1.0, 'low')
M.hand('L', 1310, TOUCH - fing * 0.135 + nrm * 0.03, fing, palm_dn, 1.0, 'low')
M.hand('L', 1326, M.W(1326, 0.22, 0.20, 0.92), fing, palm_dn, 0.0, 'low'); M.grip(1326, 'L', 'relaxed'); M.rest('L', 1330)
M.rest('R', 1238)
for f, e, r in ((1254, 'focus', 6), (1266, 'knowing', 6), (1296, 'explain', 6), (1336, 'explain_O', 6), (1360, 'concern', 6),
                (1380, 'explain', 6), (1404, 'knowing', 6)):
    M.fb(f, e, r)
M.BLINKS = [430, 480, 800, 845, 890, 1280, 1345, 1395, 1450, 1505, 1575, 1645]
M.finish(FEND, 5); W.finish(FEND, 7)
# ---------------------------------------------------------------- v206: helpers on the finished rig
def eye_c(name, f):
    sc.frame_set(f); dg = bpy.context.evaluated_depsgraph_get(); o = OB[name]; e = o.evaluated_get(dg); me = e.to_mesh()
    vs = [o.matrix_world @ v.co for v in me.vertices]; e.to_mesh_clear(); return sum(vs, V()) / len(vs)
def head_axes(f):
    sc.frame_set(f); Mh = W.rig.matrix_world @ W.rig.pose.bones[P + 'Head'].matrix; R3 = Mh.to_3x3()
    return (R3 @ V((0, 0, 1))).normalized(), (R3 @ V((0, 1, 0))).normalized()
# S1 hook (director audit): on "something wriggling" (0.82-1.6 s) her RIGHT hand rises to the outer corner of her right eye,
# fingertips on the cheekbone below it (never on the eye), then lowers before she leans to the mirror
def hook_hand(f, lift=0.0, out=0.0):
    c = eye_c('Woman_Eye_R', f); cl = eye_c('Woman_Eye_L', f); fw, up = head_axes(f); sd = (c - cl).normalized()
    palm = c + sd * (0.050 + out) + up * (-0.052 + lift) + fw * 0.020
    fing = (up * 0.85 - sd * 0.35 + fw * 0.15).normalized(); pn = (-sd * 0.75 - fw * 0.45).normalized()
    return palm, fing, pn
W.hand('R', 46, *hook_hand(46, -0.25, 0.05), 0.0, 'out'); W.grip(46, 'R', 'relaxed')
for f, lift, out in ((62, -0.02, 0.012), (76, 0.0, 0.0), (100, 0.004, 0.002), (128, 0.0, 0.0), (150, -0.004, 0.003)):
    W.hand('R', f, *hook_hand(f, lift, out), 1.0, 'out')
W.grip(60, 'R', 'relaxed'); W.grip(150, 'R', 'relaxed')
W.hand('R', 172, *hook_hand(172, -0.20, 0.06), 1.0, 'out'); W.grip(172, 'R', 'relaxed')
W.rest('R', 188)
# the worm on her REAL right eye (under the clear membrane), riding the head bone; seen in the mirror in S2/S3 and the ending
REF = 380
cR = eye_c('Woman_Eye_R', REF); cL = eye_c('Woman_Eye_L', REF); FWD, UP = head_axes(REF); SD = (cR - cL).normalized()
RE = 0.0112 + 0.00025; WLEN_R = 0.0130
def rpt(th, ph): return cR + RE * (math.cos(ph) * (math.cos(th) * FWD + math.sin(th) * SD) + math.sin(ph) * UP)
def rworm(t, crawl):
    out = []
    for i in range(worm.NPTS):
        u = i / (worm.NPTS - 1); s_ = -WLEN_R / 2 + u * WLEN_R + crawl
        lat = 0.0008 * math.sin(2 * math.pi * (1.3 * u - 1.1 * t)) * (0.4 + 0.6 * math.sin(math.pi * u))
        h = math.radians(-12); th = 0.92 + (s_ * math.cos(h) - lat * math.sin(h)) / RE; ph = -0.05 + (s_ * math.sin(h) + lat * math.cos(h)) / RE
        out.append(rpt(th, ph))
    return out
RPIV = OB.new('EyeWormPivot', None); bpy.data.collections['WOMAN'].objects.link(RPIV)
child_of(RPIV, W.rig, P + 'Head', REF)
EWR = OB.new('EyeWormR', worm.make_curve('EyeWormR', 0.00055)); bpy.data.collections['WOMAN'].objects.link(EWR); EWR.parent = RPIV
mw = bpy.data.materials.new('WormUnderMembrane'); mw.use_nodes = True; pw = mw.node_tree.nodes['Principled BSDF']
pw.inputs['Base Color'].default_value = (0.93, 0.80, 0.72, 1); pw.inputs['Roughness'].default_value = 0.25; pw.inputs['Coat Weight'].default_value = 1.0
pw.inputs['Alpha'].default_value = 0.82
EWR.data.materials.clear(); EWR.data.materials.append(mw)
for f0, f1, c0, c1 in ((288, 412, 0.0016, -0.0008), (1672, FEND, -0.0010, 0.0014)):
    for f in range(f0, f1 + 1, 2):
        x = (f - f0) / (f1 - f0); x = x * x * (3 - 2 * x)
        worm.key_points(EWR, f, rworm((f - f0) / 60.0, c0 + (c1 - c0) * x))
key_hide_all(EWR, [(288, 412), (1672, FEND)])
print('V206_EYEWORM', tuple(round(v, 4) for v in cR), 'side', tuple(round(v, 3) for v in SD))

# ====================================================================== EYE macro: worm, incision, tools
ROOT = OB['EyeRoot']; LID = OB['EyeLidUpper']; BROW = OB['BrowCtl']; EB_ = OB['EyeBall']
WORM, CONJ = worm.build(ROOT)
E = V((0, 0, 1.5))
def em(dx, dy, dz): return E + V((dx, dy, dz))
def klid(keys):
    for f, v in keys:
        LID.rotation_euler.x = v; LID.keyframe_insert('rotation_euler', index=0, frame=f)
def kbrow(keys):
    for f, z in keys:
        BROW.location.z = z; BROW.location.y = -0.12 * z
        BROW.keyframe_insert('location', index=2, frame=f); BROW.keyframe_insert('location', index=1, frame=f)
def kgaze(keys):
    EB_.rotation_mode = 'XYZ'
    for f, (rx, rz) in keys:
        EB_.rotation_euler = (math.radians(rx), 0, math.radians(rz)); EB_.keyframe_insert('rotation_euler', frame=f)
OPEN, CLOSED = -0.50, 0.37
# S3 (336-412): wide open, darting, a strained brow; the lid closes 402-410 (blink swap to the clinic)
klid([(336, OPEN - 0.03), (380, OPEN - 0.05), (402, OPEN), (408, CLOSED), (412, CLOSED)])
kbrow([(336, 0.02), (360, 0.035), (390, 0.03), (412, 0.01)])
kgaze([(336, (0, 0)), (352, (-4, -10)), (366, (-3, -12)), (380, (2, -6)), (394, (-2, -10)), (412, (0, -8))])
# S5 (500-757): the eye holds still, looking up-left (away from the tools); the anaesthetised lid open
klid([(519, OPEN - 0.06), (757, OPEN - 0.06)]); kbrow([(519, 0.012), (757, 0.012)])
kgaze([(519, (8, -16)), (600, (7, -15)), (700, (8, -16)), (757, (8, -16))])
# S10 (1672-1710): the clean eye (healed slit), relaxed; blink closes 1702-1710
klid([(1671, OPEN), (1700, OPEN), (1706, CLOSED), (1712, CLOSED), (1722, OPEN - 0.04), (1765, OPEN - 0.05)])
kbrow([(1671, 0.006), (1710, 0.008), (1712, 0.02), (1765, 0.03)])
kgaze([(1671, (0, -2)), (1690, (-2, -6)), (1712, (0, 0)), (1730, (-3, 8)), (1750, (-2, 10)), (1765, (0, 6))])
for o in (LID, BROW, EB_):
    for fc in iter_fcurves(o.animation_data.action):
        for k in fc.keyframe_points: k.interpolation = 'BEZIER'

# the worm path: a fixed arc on the temporal sclera; the HEAD end (index 0) points to the incision site
WC = (0.98, -0.04); WH = math.radians(-12); WLEN = 0.125
def base_pt(s, lat=0.0, r=worm.R_EYE):
    """arc-length s from the worm centre along the path (+ = toward the outer corner), lat = sideways offset (m)"""
    dth = (s * math.cos(WH) - lat * math.sin(WH)) / r; dph = (s * math.sin(WH) + lat * math.cos(WH)) / r
    return worm.sph(WC[0] + dth, WC[1] + dph, r)
SLIT_S = -WLEN / 2 - 0.006                       # incision just ahead of the head end
SLIT_P = base_pt(SLIT_S, 0, worm.R_EYE + 0.0058)
def crawl_pts(t, crawl, amp=0.0075, k=1.3, speed=1.1):
    out = []
    for i in range(worm.NPTS):
        u = i / (worm.NPTS - 1); s = -WLEN / 2 + u * WLEN + crawl
        lat = amp * math.sin(2 * math.pi * (k * u - speed * t)) * (0.4 + 0.6 * math.sin(math.pi * u))
        out.append(base_pt(s, lat))
    return out
def kworm(f0, f1, c0, c1, step=2, **kw):
    for f in range(f0, f1 + 1, step):
        x = (f - f0) / max(1, f1 - f0); x = x * x * (3 - 2 * x)
        worm.key_points(WORM, f, crawl_pts((f - f0) / 60.0, c0 + (c1 - c0) * x, **kw))
kworm(336, 412, 0.012, -0.004)                   # S3: slides toward the iris side, under the membrane
kworm(500, 666, -0.004, -0.006, step=3, amp=0.005, speed=0.8)   # S5: wriggles in place while the slit is made
# extraction (668-712): forceps tip pulls the head out through the slit along direction D; the body slides along its path
TIPDIR = (base_pt(SLIT_S, 0).normalized() * 0.55 + V((0.55, -0.35, -0.25))).normalized()
def tip_at(f):
    if f <= 668: return SLIT_P
    p = min(1.0, (f - 668) / 44.0); p = p * p * (3 - 2 * p)
    q = max(0.0, (f - 712) / 45.0)
    return SLIT_P + TIPDIR * (WLEN * 1.02 * p + 0.025 * q) + V((0, 0, 0.03 * q))
def extract_pts(f):
    p = min(1.0, max(0.0, (f - 668) / 44.0)); p = p * p * (3 - 2 * p); pulled = WLEN * 1.02 * p
    tip = tip_at(f); t = (f - 668) / 60.0; out = []
    for i in range(worm.NPTS):
        u = i / (worm.NPTS - 1) * WLEN
        if u <= pulled or f > 712:
            d = u if f > 712 else u
            side = TIPDIR.cross(V((0, 0, 1))).normalized()
            wig = 0.010 * math.sin(2 * math.pi * (1.4 * u / WLEN - 1.8 * t)) * min(1.0, d / 0.02)
            sag = V((0, 0, -0.9 * d * d)) if f > 712 else V()
            out.append(tip - TIPDIR * d + side * wig + sag)
        else:
            s = SLIT_S + 0.006 + (u - pulled)
            out.append(base_pt(s - WLEN * 0.0, 0.004 * math.sin(2 * math.pi * (u / WLEN - t))))
    return out
for f in range(668, 758, 2):
    worm.key_points(WORM, f, extract_pts(f))
# flashback (S11): the worm under the membrane again, crawling the other way
kworm(1711, 1765, -0.010, 0.010, speed=-1.0)
key_hide_all(WORM, [(520, 757)])   # v206: macro eye only for the incision/extraction
WORM.pass_index = 1
# the incision: a short pale-pink slit across the membrane ahead of the worm's head (grows 512-540, stays, healed in S10)
cu = bpy.data.curves.new('Slit', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0011; cu.bevel_resolution = 2
sp = cu.splines.new('POLY'); sp.points.add(4)
for i, b in enumerate(sp.points):
    lat = (i / 4 - 0.5) * 0.026
    b.co = (*base_pt(SLIT_S, lat, worm.R_EYE + 0.0060), 1)
SLIT = OB.new('Slit', cu); ROOT.users_collection[0].objects.link(SLIT); SLIT.parent = ROOT
sm = bpy.data.materials.new('SlitEdge'); sm.use_nodes = True; ps = sm.node_tree.nodes['Principled BSDF']
ps.inputs['Base Color'].default_value = (*srgb('#F59AA8'), 1); ps.inputs['Roughness'].default_value = 0.3
ps.inputs['Emission Color'].default_value = (*srgb('#FF7FA0'), 1); ps.inputs['Emission Strength'].default_value = 0.6
cu.materials.append(sm)
for f, v in ((1, 0.0), (534, 0.0), (560, 1.0)):   # v206: incision on 'in the membrane' (story order)
    cu.bevel_factor_end = v; cu.keyframe_insert('bevel_factor_end', frame=f)
for f, v in ((1, 0.0011), (1671, 0.0011), (1672, 0.0005), (1710, 0.0005), (1711, 0.0)):
    cu.bevel_depth = v; cu.keyframe_insert('bevel_depth', frame=f)
key_hide_all(SLIT, [(534, 757)])
# needle + forceps (10x scale), steel; shafts leave the frame toward the lower right (the doctor's side, established in S4)
steel = flat('Steel', '#D9DEE3', 0.18, metal=1.0)
def rod(name, length, r0, r1, parent):
    bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=r1, radius2=r0, depth=length, location=(0, 0, 0))
    o = bpy.context.object; o.name = name
    for u in list(o.users_collection): u.objects.unlink(o)
    ROOT.users_collection[0].objects.link(o); o.parent = parent
    o.data.transform(Matrix.Translation(V((0, 0, length / 2))))     # tip at the origin, shaft along +Z
    o.data.materials.append(steel)
    for pl in o.data.polygons: pl.use_smooth = True
    return o
NCTL = OB.new('NeedleCtl', None); ROOT.users_collection[0].objects.link(NCTL); NCTL.parent = ROOT
NEED = rod('Needle', 0.9, 0.0006, 0.0055, NCTL)
FCTL = OB.new('ForcepsCtl', None); ROOT.users_collection[0].objects.link(FCTL); FCTL.parent = ROOT
PR = []
for sgn in (-1, 1):
    hpv = OB.new('ForcepsHinge%+d' % sgn, None); ROOT.users_collection[0].objects.link(hpv); hpv.parent = FCTL
    pr = rod('ForcepsProng%+d' % sgn, 0.9, 0.0016, 0.0085, hpv)
    pr.scale = (1.0, 0.45, 1.0); PR.append((hpv, sgn))
def aim(ctl, f, tip, d):
    ctl.location = tip; ctl.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    ctl.keyframe_insert('location', frame=f); ctl.keyframe_insert('rotation_euler', frame=f)
ND = (base_pt(SLIT_S, 0).normalized() * 0.5 + V((0.6, -0.45, -0.35))).normalized()
for f, tip in ((520, SLIT_P + ND * 0.30), (528, SLIT_P + ND * 0.06), (534, base_pt(SLIT_S, -0.013, worm.R_EYE + 0.006)),
               (560, base_pt(SLIT_S, 0.013, worm.R_EYE + 0.006)), (568, base_pt(SLIT_S, 0.013, worm.R_EYE + 0.006) + ND * 0.03),
               (595, SLIT_P + ND * 0.45)):
    aim(NCTL, f, tip, ND)
key_hide_all(NEED, [(520, 596)])
for f in range(640, 758, 2):
    tip = tip_at(f) if f >= 668 else SLIT_P + TIPDIR * (0.40 * max(0.0, (664 - f) / 24.0)) + V((0, 0, 0))
    aim(FCTL, f, tip + TIPDIR * 0.004, TIPDIR)
for hpv, sgn in PR:
    for f, ang in ((640, 9), (660, 9), (667, 1.2), (757, 1.2)):
        hpv.rotation_euler = (0, math.radians(sgn * ang), 0); hpv.keyframe_insert('rotation_euler', frame=f)
for hpv, sgn in PR:
    for ch in hpv.children: key_hide_all(ch, [(641, 757)])
# EYE set lights stay; the cutaway window of CantBlink stays closed (WINDOW = 0)

# ====================================================================== EXAM: dish worm (real scale), globe devices
DW = OB.new('DishWorm', worm.make_curve('DishWorm', 0.00055)); C_NEW.objects.link(DW); DW.pass_index = 1
x0 = RUL3.location.x - 0.015
for f in range(758, 906, 3):
    t = (f - 758) / 60.0
    pts = [V((x0 + 0.030 * (i / (worm.NPTS - 1)), RUL3.location.y + 0.006 + 0.0022 * math.sin(2 * math.pi * (1.2 * (i / (worm.NPTS - 1)) - 0.9 * t)) * math.sin(math.pi * i / (worm.NPTS - 1)), DISH_C.z + 0.0032)) for i in range(worm.NPTS)]
    worm.key_points(DW, f, pts)
RULG = RUL3; RULG.data.materials[0].node_tree.nodes['E'].inputs[1].default_value = 0.0
gl_ = RULG.data.materials[0].node_tree.nodes['E'].inputs[1]
for f, v in ((1, 6.0), (905, 6.0)):
    gl_.default_value = v; gl_.keyframe_insert('default_value', frame=f)
key_hide_all(RULG, [(806, 905)])   # pops on already lit (no dark strip)
# globe: Nigeria glow (green), the travel arc to the UK with a travelling dot, four year rings
def gpt(lat, lon, r=GR_ * 1.006):
    return latlon(lat, lon, r)
bpy.ops.mesh.primitive_circle_add(vertices=32, radius=0.022, fill_type='NGON')
NG = bpy.context.object; NG.name = 'NigeriaGlow'; link(NG, C_NEW); NG.parent = GLB_
n_ = gpt(NIG_LAT, NIG_LON).normalized(); NG.location = gpt(NIG_LAT, NIG_LON); NG.rotation_euler = n_.to_track_quat('Z', 'Y').to_euler()
NG.data.materials.append(emit_m('NigeriaGlow', '#3DFF6E', 0.0))
key_hide_all(NG, [])   # v206: no glowing disc on Nigeria (no circles)
ngs = NG.data.materials[0].node_tree.nodes['E'].inputs[1]
for f, v in ((1, 0.0), (1266, 0.0), (1274, 8.0), (1430, 6.0), (1431, 0.0)):
    ngs.default_value = v; ngs.keyframe_insert('default_value', frame=f)
cu = bpy.data.curves.new('TravelArc', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0028; cu.bevel_resolution = 2
sp = cu.splines.new('POLY'); NA = 24; sp.points.add(NA - 1)
a_ = gpt(NIG_LAT, NIG_LON).normalized(); b_ = gpt(UK_LAT, UK_LON).normalized()
qa = Quaternion(); arcp = []
for i in range(NA):
    t = i / (NA - 1); v_ = a_.slerp(b_, t) if hasattr(a_, 'slerp') else (a_ * (1 - t) + b_ * t).normalized()
    p_ = v_.normalized() * GR_ * (1.01 + 0.30 * math.sin(math.pi * t)); arcp.append(p_); sp.points[i].co = (*p_, 1)
ARC = OB.new('TravelArc', cu); C_NEW.objects.link(ARC); ARC.parent = GLB_
am = emit_m('TravelArc', '#FFFFFF', 7.0); cu.materials.append(am)
for f, v in ((1, 0.0), (1296, 0.0), (1338, 1.0)):
    cu.bevel_factor_end = v; cu.keyframe_insert('bevel_factor_end', frame=f)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.010, segments=16, ring_count=8)
DOT = bpy.context.object; DOT.name = 'TravelDot'; link(DOT, C_NEW); DOT.parent = GLB_; DOT.data.materials.append(emit_m('TravelDot', '#FFE14D', 12.0))
for i, f in enumerate(range(1296, 1339, 2)):
    t = (f - 1296) / 42.0; DOT.location = arcp[min(NA - 1, int(round(t * (NA - 1))))]; DOT.keyframe_insert('location', frame=f)
key_hide_all(DOT, []); key_hide_all(ARC, [(1296, 1430)])
# v206 (client Dec 28 highlight style): Nigeria's OWN outline glows neon while the VO says "Nigeria" (21.76-22.24 s), 0.3 s fades
NIG_POLY = [(6.4, 2.7), (9.0, 2.7), (10.5, 3.6), (11.7, 3.6), (13.4, 4.2), (13.9, 5.5), (13.0, 6.9), (13.3, 8.1), (12.8, 9.7), (13.4, 11.0),
            (13.1, 12.3), (13.7, 13.6), (12.4, 14.2), (11.6, 14.6), (10.0, 13.6), (9.0, 13.2), (8.4, 12.3), (7.0, 11.7), (7.1, 10.6),
            (6.3, 9.6), (4.9, 8.8), (4.5, 8.5), (4.4, 7.1), (4.3, 6.0), (5.6, 5.0), (6.4, 4.4), (6.4, 3.4)]
cu = bpy.data.curves.new('NigeriaOutline', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0013; cu.bevel_resolution = 2
sp = cu.splines.new('POLY'); sp.points.add(len(NIG_POLY) - 1); sp.use_cyclic_u = True
for pt, (la, lo) in zip(sp.points, NIG_POLY): pt.co = (*latlon(la, lo, GR_ * 1.007), 1)
NOUT = OB.new('NigeriaOutline', cu); C_NEW.objects.link(NOUT); NOUT.parent = GLB_
nm_ = emit_m('NigeriaNeon', '#3DFF6E', 0.0); cu.materials.append(nm_); ne_ = nm_.node_tree.nodes['E'].inputs[1]
for f, v in ((1, 0.0), (1289, 0.0), (1307, 9.0), (1336, 9.0), (1354, 0.0)):
    ne_.default_value = v; ne_.keyframe_insert('default_value', frame=f)
key_hide_all(NOUT, [(1289, 1354)])   # v206: no dot (no circles), the arc stays
RINGS = []
for k, f0 in enumerate((1336, 1356, 1376, 1396)):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.205, minor_radius=0.0035, major_segments=96, minor_segments=8)
    rg = bpy.context.object; rg.name = 'YearRing%d' % k; link(rg, C_NEW); rg.location = GLOBE_C + V((0, 0, -0.075 + 0.05 * k))
    rg.data.materials.append(emit_m('YearRing', '#FFFFFF', 6.0)); RINGS.append(rg)
    for f, s in ((1, 0.001), (f0, 0.001), (f0 + 6, 1.12), (f0 + 10, 1.0)):
        rg.scale = (s, s, s); rg.keyframe_insert('scale', frame=f)
    key_hide_all(rg, [])   # v206: no rings (client Dec 28: no circles/rings)

# ====================================================================== CUT: floating worm, fly, bite, larvae, gliding worm
def make_worm(name, radius, c):
    o = OB.new(name, worm.make_curve(name, radius)); c.objects.link(o); o.pass_index = 1
    return o
CW = make_worm('CutWorm', 0.016, C_CUT)
FW = CX + V((-0.38, -0.4545, 0.20))     # v206: the parasite in context, inside the fat layer on the cut face
for f in range(906, 1000, 3):
    t = (f - 906) / 60.0
    worm.key_points(CW, f, [FW + V((-0.21 + 0.42 * u + 0.03 * t, 0.0, 0.035 * math.sin(2 * math.pi * (1.2 * u - 1.2 * t))))
                            for u in [i / (worm.NPTS - 1) for i in range(worm.NPTS)]])
key_hide_all(CW, [(906, 995)])
# the fly: arrives from the top right, lands at the bite point near the cut edge, bites, lifts off to the top left
BITE = CX + V((0.18, -0.36, 0.40))   # fly lands with its feet ON the skin: pivot lowered 5.6 cm (measured lowest leg)
fly_keys = [(906, CX + V((2.4, -0.8, 2.4)), 0), (995, CX + V((1.3, -0.6, 1.5)), 10), (1045, CX + V((0.6, -0.42, 0.85)), 5),   # v206: fly arrives on 'through the bite'
           
            (1075, BITE + V((0, 0, -0.056)), 0), (1118, BITE + V((0, 0, -0.056)), 0), (1138, CX + V((-0.5, -0.5, 1.2)), -15), (1175, CX + V((-2.2, -0.6, 2.4)), -20)]
for f, loc, roll in fly_keys:
    FLY_PIV.location = loc; FLY_PIV.rotation_euler = (math.radians(roll * 0.5), math.radians(roll), math.radians(150))
    FLY_PIV.keyframe_insert('location', frame=f); FLY_PIV.keyframe_insert('rotation_euler', frame=f)
rng = random.Random(7)
for f in range(906, 1160, 2):       # flight buzz (small fast jitter) only while airborne
    if 1036 <= f <= 1100: continue
for f in list(range(906, 1036, 3)) + list(range(1102, 1160, 3)):
    pass
for o in fms: o.pass_index = 3
key_hide_all(FLY_PIV, [(906, 1160)])
for o in FLY_PIV.children_recursive: key_hide_all(o, [(906, 1160)])
# larvae: three tiny white curves slip down into the skin at the bite (on the cut face, so they read)
LARV = []
for k in range(3):
    lv = make_worm('Larva%d' % k, 0.006, C_CUT); LARV.append(lv)
    for f in range(1084, 1136, 2):
        t = (f - 1084) / 50.0; dz = -0.02 - 0.20 * min(1, max(0, t - k * 0.12))
        worm.key_points(lv, f, [V((BITE.x - 0.03 + 0.03 * k + 0.008 * math.sin(6 * u + 8 * t), -0.4535, BITE.z + dz - 0.05 * u))
                                for u in [i / (worm.NPTS - 1) for i in range(worm.NPTS)]])
    key_hide_all(lv, [(1086 + 6 * k, 1150)])
# the adult worm glides under the skin through the fat layer (cut face), growing out of the larvae
GW = make_worm('GlideWorm', 0.016, C_CUT)
for f in range(1136, 1254, 3):
    t = (f - 1136) / 60.0; x = (f - 1136) / 117.0; x = x * x * (3 - 2 * x); grow = min(1.0, 0.25 + (f - 1136) / 50.0)
    head = V((BITE.x - 0.05 - 0.75 * x, -0.4545, 0.21))
    worm.key_points(GW, f, [head + V((0.42 * grow * u, 0, 0.035 * math.sin(2 * math.pi * (1.2 * u - 1.4 * t)) * grow))
                            for u in [i / (worm.NPTS - 1) for i in range(worm.NPTS)]])
key_hide_all(GW, [(1136, 1253)])
SK.pass_index = 4

# ====================================================================== visibility per set / character
def apply_ranges():
    for cn, rr in SET_RANGES.items():
        for o in list(bpy.data.collections[cn].all_objects):
            if o is None or o.hide_render: continue
            ad = o.animation_data
            if ad and ad.action and any(fc.data_path == 'hide_render' for fc in iter_fcurves(ad.action)): continue
            key_hide_all(o, rr)
    for cn, rr in CHAR_RANGES.items():
        for o in list(bpy.data.collections[cn].all_objects):
            if o is None or o.type not in ('MESH', 'CURVE') or o.hide_render: continue
            key_hide_all(o, rr)
apply_ranges()
for o in MFRAME: o.pass_index = 2
OB['Woman_Eye_R'].pass_index = 5
import hair_v204; hair_v204.fix_main_hair()   # v204: MAIN's hair near-black, no silver sheen (director review round 3)
print('PERFORMANCE_DONE')
exec(open(os.path.join(HERE, 'camera.py')).read())
