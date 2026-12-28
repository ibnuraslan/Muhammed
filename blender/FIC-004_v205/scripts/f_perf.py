# ---- stage 2: props, performance (17 shots), prop attachments, set animation; camera framings are queued in CAMQ
from perf import child_of, follow, yawM
from hlib import key_hide, show_ranges
import sets as S
rnd = random.Random(404)
CH.EXPR['vic_smile'] = {'smile': 0.95, 'smile_L': 0.25, 'brows_up': 0.12}
CH.EXPR['vic_smile2'] = {'smile': 0.8, 'smile_R': 0.2, 'stubborn': 0.2}
P_ = 'mixamorig:'
C_PROP = coll('PROPS')
def W1(x, y, z=0.0): return O1 + V((x, y, z))
def W2(x, y, z=0.0): return O2 + V((x, y, z))
def W3(x, y, z=0.0): return O3 + V((x, y, z))
def W4(x, y, z=0.0): return O4 + V((x, y, z))
def W5(x, y, z=0.0): return O5 + V((x, y, z))
# ---------------- helpers
sc.frame_set(1); vl.update()
def _evc(name):
    dg = bpy.context.evaluated_depsgraph_get(); o = OB[name].evaluated_get(dg); me = o.to_mesh()
    c = sum((o.matrix_world @ v.co for v in me.vertices), V()) / len(me.vertices); o.to_mesh_clear(); return c
def _eye_rel(rig, pre):
    return (rig.matrix_world @ rig.pose.bones[P_ + 'Head'].matrix).inverted() @ ((_evc(pre + '_Eye_L') + _evc(pre + '_Eye_R')) / 2)
EYE_REL = {'dad': _eye_rel(FRIG, 'Main'), 'vic': _eye_rel(RRIG, 'Second')}
def EYES(act, f):
    sc.frame_set(f); M = act.rig.matrix_world @ act.rig.pose.bones[P_ + 'Head'].matrix; return M @ EYE_REL[act.name]
def BONE(act, bone, f, local=(0, 0, 0)):
    sc.frame_set(f); M = act.rig.matrix_world @ act.rig.pose.bones[P_ + bone].matrix; return M @ V(local)
def HAND(act, side, f): return BONE(act, ('Right' if side == 'R' else 'Left') + 'Hand', f, (0, 0.07, 0))
CAMQ = []
def ck(f, loc, tgt, lens, fs=2.8): CAMQ.append((f, loc, tgt, lens, fs))
def rel(fn, d): return lambda f, fn=fn, d=V(d): fn(f) + d
def eyes_of(act, d=(0, 0, 0)): return lambda f, act=act, d=V(d): EYES(act, f) + d
def hand_of(act, side, d=(0, 0, 0)): return lambda f, act=act, side=side, d=V(d): HAND(act, side, f) + d
def obj_at(o, d=(0, 0, 0)): return lambda f, o=o, d=V(d): (sc.frame_set(f), o.matrix_world @ d)[1]
def at_eyes(act, fwd, left, up, ff=None):
    """camera point relative to an actor's facing at frame ff (default: evaluated per frame)"""
    def g(f, act=act):
        fr = ff or f; e = EYES(act, fr); return e + act.WD(fr, (fwd, left, up))
    return g
SEQ = {'nervous': ['nervous', 'nervous2', 'squint', 'nervous'], 'fear': ['panic', 'panic2', 'flinch', 'horror', 'panic'],
       'sad': ['sad_s', 'regret_s', 'despair', 'sigh'], 'cold': ['cold', 'cold_blink', 'cold_lid', 'cold_smile'],
       'angry': ['angry_s', 'frown_s', 'angry_peak', 'stubborn_peak', 'angry_s'], 'confused': ['confused', 'frown_s', 'eyeswide', 'confused'],
       'hope': ['hopeful', 'nervous', 'hopeful', 'determined']}
def fseq(act, f0, f1, mood, step=18, seed=0):
    r = random.Random(f0 * 7 + seed); names = SEQ[mood]; f = f0; k = r.randint(0, 3)
    while f < f1:
        act.fb(f, names[k % len(names)], 6); k += 1; f += step + r.randint(-3, 4)
def blinks_every(act, f0, f1, mean=150):
    r = random.Random(f0); f = f0 + 25
    while f < f1 - 10: act.blink(f); f += int(mean * (0.7 + 0.6 * r.random()))
def head_drift(act, f0, f1, base=(0, 0, 0, 0), amp=(3, 6, 3), step=20, seed=1, lean=0.0):
    r = random.Random(seed + f0); f = f0
    while f <= f1:
        act.body(f, lean + base[0], base[1] + r.uniform(-amp[0], amp[0]), base[2] + r.uniform(-amp[1], amp[1]), base[3] + r.uniform(-amp[2], amp[2])); f += step + r.randint(-4, 4)
def plane_of(m):
    return next(o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] == m)
def states(m, seq, end=FEND):
    """seq = [(f_from, image_name), ...] -> one plane per state (copies), visibility keyed (hide_render+hide_viewport)."""
    base = plane_of(m); outs = []
    for i, (fa, img) in enumerate(seq):
        fb = seq[i + 1][0] - 1 if i + 1 < len(seq) else end
        if i == 0:
            S.swap_img(m, U(img)); o = base
        else:
            o = base.copy(); o.data = base.data.copy(); m2 = m.copy(); S.swap_img(m2, U(img)); o.data.materials[0] = m2
            if o.animation_data: o.animation_data_clear()
            for c in base.users_collection: c.objects.link(o)
            o.location = base.location + V((0, 0, 0)); o.name = base.name + f'_s{i}'
        show_ranges(o, [(fa if i else 1, fb)]); outs.append(o)
    return outs
def keyv(o, path, f, val, interp=None):
    setattr(o, path, val); o.keyframe_insert(path, frame=f)
def ev_key(node_input, f, v):
    node_input.default_value = v; node_input.keyframe_insert('default_value', frame=f)
def idle(act, f, grip='relaxed'):
    for side, sg in (('R', -1), ('L', 1)):
        act.handL(side, f, (0.05, sg * 0.215, 0.80), (0.05, -sg * 0.05, -1), (-0.2, -sg, 0), pk='back'); act.grip(f, side, grip)
def hide_actor(meshes, ranges_visible):
    for o in meshes: show_ranges(o, ranges_visible)

# =====================================================================================================
# STAGING (world coordinates)
SEAT_B = 0.17        # root z for the barber chairs (cushion top ~0.66)
SEAT_H = 0.02        # hospital armchair
SEAT_O = -0.06       # office swivel chair
# ---- DAD stances
DAD.stance(1, *W1(-2.35, -0.55)[:2], 0, 0)                 # S1 lobby, faces the ad screen (+X)
DAD.stance(759, *W1(-4.42, -2.02)[:2], 0, -90)             # S5 kiosk (faces -Y, the counter)
DAD.stance(1006, *W1(-3.88, -2.0)[:2], 0, -90)             # S6 counter
DAD.stance(1274, *W1(2.66, -1.35)[:2], SEAT_B, 180)        # S7 recipient chair (faces -X)
DAD.stance(1520, *W2(-0.72, -0.95)[:2], SEAT_H, 90)        # S8 bedside chair (faces +Y, the bed)
DAD.stance(1615, *W5(0, 0)[:2], 0, -40)                    # S8b dream void
DAD.stance(1835, *W5(0, 0)[:2], -30, 0)                    # hidden (POV/street)
DAD.stance(2120, *W5(0, 0)[:2], 0, 90)                     # S11 dream: faces the panel (+Y)
DAD.stance(2372, *W2(-0.72, -0.95)[:2], SEAT_H, 90)        # S12-13 bedside
DAD.stance(2909, *W2(-0.72, -0.80)[:2], 0, 180)            # S14 hospital walk out (-X)
DAD.walk(2909, 2952, (W2(-0.72, -0.80).x, W2(0, -0.80).y), (W2(-1.95, -1.25).x, W2(0, -1.25).y))
DAD.stance(2960, *W3(14.0, 4.9)[:2], 0, 22)                # S14 street run
DAD.walk(2960, 3036, (W3(14.0, 4.9).x, W3(0, 4.9).y), (W3(23.55, 8.55).x, W3(0, 8.55).y))
DAD.stance(3066, *W4(0, -2.55)[:2], 0, 90)                 # S15 penthouse: bursts in (+Y), stops on the ring
DAD.walk(3066, 3092, (W4(0, -2.55).x, W4(0, -2.55).y), (W4(0, -0.9).x, W4(0, -0.9).y))
# ---- VIC stances
VIC.stance(1, *W1(2.64, 1.25)[:2], SEAT_B, 180)            # S2 source chair
VIC.stance(3066, *W4(0.4, 2.52)[:2], SEAT_O, 90)           # S15 faces the window
for f, yaw in ((3168, 90), (3176, 60), (3184, 10), (3192, -45), (3200, -82), (3206, -90)):
    VIC.stance(f, *W4(0.4, 2.52)[:2], SEAT_O, yaw)
hide_actor(VIC_MESH, [(243, 488), (3066, FEND)])
for f in (3066, 3168, 3176, 3184, 3192, 3200, 3206, FEND):
    for side, sg in (('R', -1), ('L', 1)):
        VIC.handL(side, f, (0.12, sg * 0.25, 0.64 - SEAT_O), (1, sg * 0.05, -0.15), (0, 0, -1)); VIC.grip(f, side, 'relaxed')
hide_actor(DAD_MESH, [(1, 242), (759, 1834), (2120, FEND)])
# =====================================================================================================
# SHOT 1  f1-242  lobby: tight face lit by the LETHE ad, eyes widen; rack to the screen
states(CL['ad'], [(1, 'ad_0.png'), (60, 'ad_1.png'), (195, 'ad_2.png')])
DAD.legs(1, 'stand'); DAD.legs(758, 'stand'); idle(DAD, 1); idle(DAD, 758)
for f, yw, pt in ((1, -22, 4), (30, -12, 2), (60, 0, -1), (120, 4, -3), (190, 2, -2), (240, 0, -2)):
    DAD.body(f, lean=1, pitch=pt, yaw=yw)
DAD.fb(1, 'confused', 4); DAD.fb(40, 'eyeswide', 6); DAD.fb(70, 'hopeful', 10); DAD.fb(120, 'surprise_peak', 6); DAD.fb(150, 'nervous', 10); DAD.fb(190, 'nervous2', 6); DAD.fb(222, 'squint', 8)
DAD.blink(16, 104, 176)
ck(1, at_eyes(DAD, 0.58, -0.30, -0.02), eyes_of(DAD), 52, 2.8)
ck(60, at_eyes(DAD, 0.52, -0.42, 0.0), eyes_of(DAD), 52, 2.8)
ck(110, at_eyes(DAD, 0.30, -0.62, 0.02), eyes_of(DAD), 50, 2.8)
ck(111, at_eyes(DAD, -0.32, -0.40, 0.06, 140), CL['ad_c'] + V((0, 0, 0.05)), 40, 5.6)       # over his shoulder onto the ad
ck(170, at_eyes(DAD, -0.22, -0.36, 0.05, 170), CL['ad_c'] + V((0, 0, 0.08)), 42, 5.6)
ck(171, CL['ad_c'] + V((-1.3, 0.36, -0.06)), CL['ad_c'] + V((0, 0.42, -0.08)), 38, 8)            # the word GUILT outlined
ck(242, CL['ad_c'] + V((-1.0, 0.4, -0.06)), CL['ad_c'] + V((0, 0.42, -0.08)), 38, 8)
# =====================================================================================================
# SHOT 2  f243-488  cards, Victor in the source chair, motorised headset lowers, meter drains, red unit to the canister
states(CL['cards'], [(1, 'card_0.png'), (250, 'card_1.png'), (290, 'card_2.png'), (335, 'card_3.png')])
states(CL['meter'], [(1, 'meter_100.png'), (405, 'meter_80.png'), (420, 'meter_60.png'), (435, 'meter_40.png'), (450, 'meter_20.png'), (465, 'meter_0.png')])
VIC.legs(1, 'sit'); VIC.legs(FEND, 'sit')
for side, sg in (('R', -1), ('L', 1)):
    for f in (1, 3065):
        VIC.handL(side, f, (0.16, sg * 0.27, 0.66 - SEAT_B), (1, sg * 0.05, -0.15), (0, 0, -1)); VIC.grip(f, side, 'relaxed')
VIC.body(1, lean=-8, pitch=-6); VIC.body(380, lean=-8, pitch=-8); VIC.body(430, lean=-9, pitch=-2, tilt=3); VIC.body(470, lean=-8, pitch=-5, yaw=4)
VIC.fb(1, 'cold', 4); VIC.fb(380, 'frown_s', 8); VIC.fb(405, 'wince', 8); VIC.fb(432, 'neutral', 12); VIC.fb(470, 'vic_smile', 10); VIC.fb(486, 'vic_smile2', 6)
VIC.blink(300, 446)
ck(243, CL['cards_c'] + V((-0.9, -1.5, 0.1)), CL['cards_c'], 34, 8)
ck(290, CL['cards_c'] + V((-1.25, -0.95, 0.05)), CL['cards_c'], 38, 8)
ck(330, CL['cards_c'] + V((-1.35, -0.55, 0.0)), CL['cards_c'] + V((0, -0.05, 0)), 40, 8)
ck(331, eyes_of(VIC, (-0.95, -0.55, 0.55)), eyes_of(VIC, (0, 0, 0.05)), 32, 4)                 # Victor + the headset descending
ck(400, eyes_of(VIC, (-0.85, -0.50, 0.30)), eyes_of(VIC, (0, 0, 0.02)), 36, 4)
ck(401, CL['meter_c'] + V((-0.85, -0.35, 0.0)), CL['meter_c'], 40, 8)                          # the meter drains
ck(440, CL['meter_c'] + V((-0.75, -0.30, -0.02)), CL['meter_c'], 42, 8)
ck(441, eyes_of(VIC, (-0.62, -0.30, 0.05)), eyes_of(VIC), 50, 2.8)                                # his slack face -> smile
ck(488, eyes_of(VIC, (-0.50, -0.25, 0.04)), eyes_of(VIC), 54, 2.8)
# =====================================================================================================
# SHOT 3  f489-646  canister macro; console DELETE -> ERROR
states(CL['console'], [(1, 'console_idle.png'), (556, 'console_delete.png'), (575, 'console_error.png')])
U_ = CL['unit']; um = CL['unit_m'].node_tree.nodes['Principled BSDF']
keyv(U_, 'scale', 1, (0.01, 0.01, 0.01)); keyv(U_, 'scale', 440, (0.01, 0.01, 0.01)); keyv(U_, 'scale', 484, (1, 1, 1))
for f in range(489, 1006, 20): ev_key(um.inputs['Emission Strength'], f, 9.0 if (f // 20) % 2 else 14.0)
C0 = CL['can_c']
ck(489, C0 + V((-0.62, -0.38, 0.1)), C0, 50, 11)
ck(540, C0 + V((-0.6, 0.4, 0.14)), C0, 52, 11)
ck(552, C0 + V((-0.58, 0.44, 0.12)), C0, 52, 11)
ck(553, CL['console_c'] + V((-0.62, -0.08, 0.22)), CL['console_c'], 50, 11)
ck(646, CL['console_c'] + V((-0.52, 0.05, 0.18)), CL['console_c'], 54, 11)
# =====================================================================================================
# SHOT 4  f647-758  the pulse runs the cable to the empty recipient chair; RECIPIENT lights
pulse = CL['cable_pulse'].outputs[0]
ev_key(pulse, 1, -0.3); ev_key(pulse, 650, -0.2); ev_key(pulse, 700, 1.2); ev_key(pulse, 701, -0.3)
for f in range(702, 760, 18): ev_key(pulse, f, -0.2); ev_key(pulse, f + 14, 1.2); ev_key(pulse, f + 15, -0.3)
states(CL['RcpChair_label'], [(1, 'label_recipient_off.png'), (700, 'label_recipient_on.png')])
ck(647, W1(3.95, -0.25, 0.65), W1(3.0, -0.7, 0.1), 28, 8)
ck(690, W1(3.85, -0.95, 0.75), W1(2.95, -1.3, 0.5), 30, 8)
ck(691, CL['RcpChair_label_c'] + V((-0.9, 0.18, -0.15)), CL['RcpChair_label_c'], 40, 8)
ck(758, CL['RcpChair_label_c'] + V((-0.62, 0.12, -0.1)), CL['RcpChair_label_c'], 44, 8)
# =====================================================================================================
# HEADSETS (motorised, no hands): source lowers onto Victor f345-375; recipient sits on DAD f1274, lifts f1278-1300
HS_S, HS_R = CL['SrcChair_headset'], CL['RcpChair_headset']
sc.frame_set(1)
def crown(act, f):
    sc.frame_set(f); M = act.rig.matrix_world @ act.rig.pose.bones[P_ + 'Head'].matrix
    return M @ V((0, 0.19, 0.0))
# =====================================================================================================
# SHOT 5  f759-1005  pull out to the lobby; ticket, price board, eyes bug out; GUILT CARRIERS sign
disp = OB['Dispenser']; disp.location = W1(-4.72, -2.5, 1.17)
TK = CL['ticket']; TK.location = W1(-4.72, -2.405, 1.21)
states(CL['price'], [(1, 'price_0.png'), (880, 'price_1.png'), (888, 'price_2.png'), (896, 'price_3.png'), (905, 'price_4.png')])
states(CL['kiosk'], [(1, 'kiosk_0.png'), (970, 'kiosk_1.png')])
DAD.legs(759, 'stand'); DAD.legs(1273, 'stand')
DAD.body(759, lean=4, pitch=8, yaw=-8); DAD.body(790, lean=8, pitch=14, yaw=-18, twist=-10); DAD.body(812, lean=6, pitch=10, yaw=-12, twist=-6)
DAD.body(840, lean=2, pitch=16, yaw=-4); DAD.body(872, lean=0, pitch=-14, yaw=8); DAD.body(900, lean=-3, pitch=-18, yaw=6); DAD.body(935, lean=0, pitch=-6, yaw=0)
DAD.body(960, lean=2, pitch=-10, yaw=10); DAD.body(1000, lean=3, pitch=4, yaw=0)
# right hand: reach the ticket (pinch) f790-806, lift it to read at chest f830, low by f880; ticket hidden at 1000 (off camera)
tkp = TK.location.copy()
DAD.hand('R', 759, DAD.W(759, 0.05, -0.22, 0.86), DAD.WD(759, (0.15, 0, -1)), DAD.WD(759, (0, 1, 0))); DAD.grip(759, 'R', 'relaxed')
DAD.hand('R', 792, tkp + V((0.0, 0.035, -0.012)), V((0, -1, 0.35)), V((1, 0, 0))); DAD.grip(792, 'R', 'pinch')
DAD.hand('R', 806, tkp + V((0.0, 0.035, -0.012)), V((0, -1, 0.35)), V((1, 0, 0))); DAD.grip(806, 'R', 'pinch')
DAD.handL('R', 834, (0.34, -0.06, 1.18), (0.2, 0.35, 0.9), (-0.9, 0.2, 0.2)); DAD.grip(834, 'R', 'pinch')
DAD.handL('R', 868, (0.32, -0.05, 1.16), (0.2, 0.35, 0.9), (-0.9, 0.2, 0.2)); DAD.grip(868, 'R', 'pinch')
DAD.handL('R', 900, (0.20, -0.16, 0.98), (0.4, 0.1, 0.9), (-0.6, 0.6, 0.2)); DAD.grip(900, 'R', 'pinch')
DAD.handL('R', 999, (0.16, -0.18, 0.95), (0.4, 0.1, 0.9), (-0.6, 0.6, 0.2))
DAD.hand('L', 759, DAD.W(759, 0.02, 0.22, 0.86), DAD.WD(759, (0.15, 0, -1)), DAD.WD(759, (0, -1, 0))); DAD.grip(759, 'L', 'relaxed')
DAD.hand('L', 999, DAD.W(999, 0.02, 0.22, 0.86), DAD.WD(999, (0.15, 0, -1)), DAD.WD(999, (0, -1, 0)))
DAD.fb(759, 'nervous', 6); DAD.fb(800, 'focus', 8); DAD.fb(840, 'sad_s', 10); DAD.fb(875, 'confused', 6); DAD.fb(898, 'jawdrop', 5); DAD.fb(922, 'eyeswide', 10)
DAD.fb(950, 'hopeful', 10); DAD.fb(985, 'determined', 8)
DAD.blink(780, 860, 945)
ck(759, W1(1.3, 1.6, 1.45), W1(-0.5, 1.4, 1.4), 26, 8)                                    # backs out through the glass
ck(800, W1(-0.9, 1.1, 1.6), W1(-4.0, -2.2, 1.3), 24, 8)
ck(806, W1(-1.6, 0.6, 1.55), W1(-4.4, -2.4, 1.25), 26, 8)
ck(807, W1(-5.35, -2.15, 1.5), tkp + V((0.05, 0.05, 0.0)), 32, 8)                             # pinch on the ticket (hand side)
ck(840, at_eyes(DAD, 0.60, -0.35, -0.05), eyes_of(DAD, (0, 0, -0.08)), 40, 4)
ck(868, at_eyes(DAD, 0.55, -0.32, -0.02), eyes_of(DAD, (0, 0, -0.05)), 42, 4)
ck(869, CL['price_c'] + V((-0.35, 1.6, -0.45)), CL['price_c'], 36, 8)                          # whip up to the price board
ck(897, CL['price_c'] + V((-0.2, 1.3, -0.35)), CL['price_c'], 40, 8)
ck(898, at_eyes(DAD, 0.55, 0.18, 0.02, 898), eyes_of(DAD), 52, 2.8)                            # eyes bug out
ck(935, at_eyes(DAD, 0.48, 0.14, 0.02, 935), eyes_of(DAD), 56, 2.8)
ck(936, CL['kiosk_c'] + V((0.6, 2.2, -0.35)), CL['kiosk_c'] + V((0, 0, -0.05)), 30, 8)        # GUILT CARRIERS
ck(1005, CL['kiosk_c'] + V((0.35, 1.7, -0.3)), CL['kiosk_c'] + V((0, 0, -0.05)), 32, 8)
# =====================================================================================================
# SHOT 6  f1006-1273  invoice under the left palm, stylus signature, SIGNED, the thought panel (planted star)
TABO = CL['tablet_obj']; TABO.location = W1(-4.12, -2.6, 1.07)
INV = CL['invoice']; INV.location = W1(-3.62, -2.56, 1.032); INV.rotation_euler = (math.radians(-90), 0, math.radians(180 - 6))
STY = CL['stylus']
states(CL['tablet'], [(1, 'contract_0.png'), (1015, 'contract_3.png'), (1056, 'contract_1.png'), (1110, 'contract_2.png')])
vl.update(); sc.frame_set(1)
TM = TABO.matrix_world
def tab_pt(u, v): return TM @ V(((u - 0.5) * 0.28, -0.012, (0.5 - v) * 0.38))      # screen point (u right, v down)
SIG0, SIG1 = tab_pt(0.18, 0.80), tab_pt(0.62, 0.79)
TAB_N = (TM.to_3x3() @ V((0, -1, 0))).normalized()                                  # screen normal (toward the user)
STY.location = tab_pt(0.5, 1.14) + TAB_N * 0.01 + V((0, 0, -0.03)); STY.rotation_euler = (0, math.radians(90), math.radians(12))
_cz = 1.03 + 0.04; STY.location.z = _cz + 0.006
_cr = S.box('StylusCradle', V((STY.location.x, STY.location.y, 1.03 + 0.02)), (0.16, 0.035, 0.04), mat_basic('CradleTeal', '#2B9DA3', rough=0.35), C_PROP, 0.006); _cr.rotation_euler.z = math.radians(12)
DAD.body(1006, lean=12, pitch=22, yaw=-4); DAD.body(1060, lean=14, pitch=26, yaw=-8); DAD.body(1110, lean=10, pitch=16, yaw=-2)
DAD.body(1150, lean=6, pitch=2, yaw=0); DAD.body(1185, lean=4, pitch=-4, yaw=2, tilt=4); DAD.body(1273, lean=4, pitch=-2, yaw=0)
# left palm flat on the invoice (fingers forward = -Y), from 1012 to 1273
invp = INV.location.copy()
DAD.hand('L', 1006, invp + V((0.02, 0.06, 0.08)), V((0, -1, -0.15)), V((0, 0, -1))); DAD.grip(1006, 'L', 'flat')
DAD.hand('L', 1014, invp + V((0.02, 0.05, 0.028)), V((0, -1, -0.05)), V((0, 0, -1))); DAD.grip(1014, 'L', 'flat')
DAD.hand('L', 1273, invp + V((0.02, 0.05, 0.028)), V((0, -1, -0.05)), V((0, 0, -1)))
# right hand: picks the stylus (fist) 1030, tip on the screen 1056, writes to 1108, lifts 1118, rests on the counter
sp = STY.location.copy()
DAD.hand('R', 1006, sp + V((0.03, 0.18, 0.12)), V((0.1, -1, -0.3)), V((0, 0, -1))); DAD.grip(1006, 'R', 'relaxed')
DAD.hand('R', 1028, sp + V((0.0, 0.0, 0.035)), V((-0.2, -1, 0)), V((0, 0, -1))); DAD.grip(1028, 'R', 'relaxed'); DAD.grip(1032, 'R', 'fist')
for k, f in enumerate(range(1050, 1110, 6)):
    t = k / 9.0; p = SIG0.lerp(SIG1, t) + TAB_N * (0.11 + 0.008 * math.sin(k * 2.1)) + V((0, 0, 0.015 * math.sin(k * 1.7)))
    DAD.hand('R', f, p, -TAB_N * 0.4 + V((0, 0, 0.6)) + V((-0.6, 0, 0)), V((0, 0, -1)) * 0.5 - TAB_N * 0.5); DAD.grip(f, 'R', 'fist')
DAD.hand('R', 1120, SIG1 + TAB_N * 0.2 + V((0, 0, 0.06)), V((-0.6, -0.6, 0.3)), V((0, 0, -1))); DAD.grip(1120, 'R', 'fist')
DAD.hand('R', 1145, sp + V((0.0, 0.0, 0.035)), V((-0.2, -1, 0)), V((0, 0, -1))); DAD.grip(1145, 'R', 'fist')
DAD.grip(1150, 'R', 'relaxed'); DAD.hand('R', 1160, sp + V((0.05, 0.12, 0.06)), V((0.1, -1, -0.3)), V((0, 0, -1)))
DAD.hand('R', 1273, sp + V((0.05, 0.12, 0.06)), V((0.1, -1, -0.3)), V((0, 0, -1)))
DAD.fb(1006, 'panic2', 6); DAD.fb(1030, 'focus', 8); DAD.fb(1080, 'determined', 6); DAD.fb(1112, 'sigh', 10); DAD.fb(1150, 'hopeful', 10)
DAD.fb(1182, 'sad_s', 8); DAD.fb(1215, 'regret_s', 10); DAD.fb(1250, 'determined', 8)
DAD.blink(1040, 1130, 1205, 1262)
ck(1006, W1(-3.55, -2.05, 1.85), W1(-3.86, -2.58, 1.06), 32, 8)                               # top-down 3/4 on hands + papers
ck(1050, W1(-3.45, -2.12, 1.72), W1(-3.9, -2.58, 1.07), 34, 8)
ck(1051, W1(-4.42, -2.22, 1.32), SIG0.lerp(SIG1, 0.5), 45, 11)                                   # the signature (hand side)
ck(1108, W1(-4.38, -2.24, 1.30), SIG0.lerp(SIG1, 0.7), 48, 11)
ck(1109, W1(-3.3, -2.8, 1.6), eyes_of(DAD, (0, 0, -0.1)), 34, 4)                              # tilt up to his face
ck(1180, W1(-3.38, -2.92, 1.66), eyes_of(DAD), 38, 4)
ck(1181, W1(-3.0, -3.05, 1.72), eyes_of(DAD, (0, 0, 0.32)), 26, 5.6)                            # frame the thought panel
ck(1273, W1(-2.92, -3.08, 1.76), eyes_of(DAD, (0, 0, 0.34)), 28, 5.6)
THOUGHT = S.plane_uv('ThoughtPanel', 0.62, 0.62, C_PROP); THOUGHT_M = S.img_mat('ThoughtM', U('drawing_dad.png'), 1.4); THOUGHT.data.materials.append(THOUGHT_M)
TB = S.frame_border('ThoughtBorder', 0.62, 0.62, '#FFFFFF', C_PROP, 0.03, 4.0); TB.parent = THOUGHT; TB.location = (0, 0.004, 0)
THOUGHT.location = W1(-3.52, -1.98, 2.32); S.face_dir(THOUGHT, (0.6, -1, 0))
keyv(THOUGHT, 'scale', 1184, (0.05, 0.05, 0.05)); keyv(THOUGHT, 'scale', 1192, (1.1, 1.1, 1.1)); keyv(THOUGHT, 'scale', 1197, (1.0, 1.0, 1.0))
show_ranges(THOUGHT, [(1185, 1273)]); show_ranges(TB, [(1185, 1273)])
# =====================================================================================================
# SHOT 7  f1274-1519  recipient chair: TRANSFER COMPLETE, wristband, tears, ghosts of strangers
states(CL['xfer'], [(1, 'transfer_0.png'), (1285, 'transfer_1.png')])
DAD.legs(1274, 'sit'); DAD.legs(1519, 'sit')
for side, sg in (('R', -1), ('L', 1)):
    DAD.handL(side, 1274, (0.16, sg * 0.27, 0.66 - SEAT_B), (1, sg * 0.05, -0.15), (0, 0, -1)); DAD.grip(1274, side, 'relaxed')
    DAD.handL(side, 1325, (0.17, sg * 0.27, 0.66 - SEAT_B), (1, sg * 0.05, -0.2), (0, 0, -1)); DAD.grip(1330, side, 'fist')
    DAD.handL(side, 1519, (0.17, sg * 0.27, 0.66 - SEAT_B), (1, sg * 0.05, -0.2), (0, 0, -1)); DAD.grip(1519, side, 'fist')
DAD.body(1274, lean=-6, pitch=-4); DAD.body(1320, lean=-4, pitch=4, tilt=-4); DAD.body(1380, lean=2, pitch=10, yaw=-6); DAD.body(1440, lean=0, pitch=0, yaw=-24)
DAD.body(1470, lean=0, pitch=-2, yaw=22); DAD.body(1495, lean=4, pitch=12, yaw=0); DAD.body(1519, lean=5, pitch=12)
DAD.fb(1276, 'neutral', 6); DAD.fb(1290, 'confused', 8); DAD.fb(1320, 'frown_s', 8); DAD.fb(1350, 'sad_s', 8); DAD.fb(1380, 'sad_peak', 8)
DAD.fb(1410, 'despair', 8); DAD.fb(1440, 'panic', 8); DAD.fb(1470, 'horror', 8); DAD.fb(1495, 'sad_peak', 8)
DAD.blink(1300, 1362, 1452)
# wristband (cyan) around the left wrist, follows the hand bone from 1274
WB = bpy.data.objects.new('Wristband', bpy.data.meshes.new('Wristband')); C_PROP.objects.link(WB)
import bmesh as _bm
bm = _bm.new(); _bm.ops.create_circle(bm, cap_ends=False, radius=0.042, segments=32); bm.to_mesh(WB.data); bm.free()
WB.modifiers.new('S', 'SOLIDIFY').thickness = 0.016; WB.data.materials.append(S.img_mat('WristbandM', U('wristband.png'), 0.6, 0.4))
# ghosts drift up around him 1420-1500
for k, g in enumerate(GHOSTS):
    ang = math.radians(200 + k * 50); base = W1(2.66 + 1.25 * math.cos(ang), -1.35 + 1.25 * math.sin(ang), -0.1)
    g.location = base; g.rotation_euler = (0, 0, ang + math.pi + math.radians(rnd.uniform(-30, 30))); g.scale = (1, 1, 1)
    keyv(g, 'location', 1418 + k * 10, base); keyv(g, 'location', 1519, base + V((0, 0, 0.9)))
    show_ranges(g, [(1418 + k * 10, 1519)])
gf = GHM.node_tree.nodes['GHOST_FADE'].outputs[0]
ev_key(gf, 1418, 0.0); ev_key(gf, 1435, 1.0); ev_key(gf, 1495, 1.0); ev_key(gf, 1519, 0.0)
ck(1274, at_eyes(DAD, 1.45, 0.25, -0.30, 1290), eyes_of(DAD, (0, 0, -0.2)), 30, 4)           # medium: headset lifts, screen
ck(1330, at_eyes(DAD, 1.10, 0.20, -0.15, 1330), eyes_of(DAD, (0, 0, -0.12)), 34, 4)
ck(1331, at_eyes(DAD, 0.60, -0.15, 0.0, 1340), eyes_of(DAD), 50, 2.8)                          # push to the eyes (tears)
ck(1400, at_eyes(DAD, 0.42, -0.10, 0.0, 1400), eyes_of(DAD), 60, 2.8)
ck(1401, at_eyes(DAD, 2.2, 0.9, 0.15, 1430), eyes_of(DAD, (0, 0, -0.1)), 28, 4)              # orbit as the ghosts pass
ck(1460, at_eyes(DAD, 2.0, -0.4, 0.2, 1460), eyes_of(DAD, (0, 0, -0.1)), 28, 4)
ck(1519, at_eyes(DAD, 1.75, -1.0, 0.25, 1500), eyes_of(DAD, (0, 0, -0.05)), 30, 4)
# =====================================================================================================
# SHOT 8  f1520-1614 hospital doze  ->  f1615-1699 dream: crime panels drift, he looks at his palms
DAD.legs(1520, 'sit'); DAD.legs(1614, 'sit')
for side, sg in (('R', -1), ('L', 1)):
    for f in (1520, 1614):
        DAD.handL(side, f, (0.28, sg * 0.13, 0.62 - SEAT_H), (1, -sg * 0.3, -0.1), (0, 0, -1)); DAD.grip(f, side, 'relaxed')
DAD.body(1520, lean=-10, pitch=8, tilt=4); DAD.body(1560, lean=-12, pitch=16, tilt=12); DAD.body(1600, lean=-12, pitch=20, tilt=14)
DAD.fb(1520, 'sigh', 8); DAD.fb(1545, 'sad_s', 10)
for f in (1535, 1590): DAD.blink(f)
kb = FBODY.data.shape_keys.key_blocks
for f, v in ((1560, 0.0), (1572, 0.85), (1614, 0.85), (1616, 0.0)):              # eyes closed while dozing
    for k_ in ('blink_L', 'blink_R'): kb[k_].value = v; kb[k_].keyframe_insert('value', frame=f)
ck(1520, HO['star_c'] + V((-0.6, -0.32, 0.22)), HO['star_c'] + V((0.1, -0.2, 0.15)), 30, 8)                                 # backpack + star in the foreground
ck(1560, HO['star_c'] + V((-0.35, 0.25, 0.45)), eyes_of(DAD, (0, 0, 0.05)), 36, 5.6)
ck(1614, W2(-0.95, -0.38, 1.25), eyes_of(DAD, (0, 0, 0.12)), 50, 4)
DAD.legs(1615, 'stand'); DAD.legs(1834, 'stand')
for f, yw in ((1615, -40), (1650, -10), (1690, 20), (1699, 25)): DAD.stance(f, *W5(0, 0)[:2], 0, yw)
for side, sg in (('R', -1), ('L', 1)):
    DAD.handL(side, 1615, (0.36, sg * 0.14, 1.12), (0.7, 0, 0.5), (0, 0, 1)); DAD.grip(1615, side, 'flat')        # palms up, looking at them
    DAD.handL(side, 1690, (0.34, sg * 0.16, 1.1), (0.7, 0, 0.5), (0, 0, 1)); DAD.grip(1690, side, 'flat')
    idle(DAD, 1712, 'relaxed')
DAD.body(1615, lean=6, pitch=28); DAD.body(1650, lean=6, pitch=30, yaw=-10); DAD.body(1680, lean=3, pitch=10, yaw=30); DAD.body(1699, lean=2, pitch=0, yaw=0)
DAD.fb(1615, 'horror', 6); DAD.fb(1640, 'panic2', 8); DAD.fb(1665, 'confused', 8); DAD.fb(1690, 'panic', 8)
for k, (nm, a0, z) in enumerate((('panel_cash', 30, 1.55), ('panel_will', 150, 1.35), ('panel_shop', 270, 1.6))):
    pnl = DR[nm]
    for f in range(1600, 1840, 12):
        a = math.radians(a0 + (f - 1600) * 0.9); r = 2.3
        pnl.location = W5(r * math.cos(a), r * math.sin(a), z + 0.08 * math.sin(f / 23 + k)); pnl.rotation_euler = (0, 0, math.atan2(-math.cos(a), math.sin(a)))
        pnl.keyframe_insert('location', frame=f); pnl.keyframe_insert('rotation_euler', frame=f)
ck(1615, W5(-2.1, -1.6, 1.7), W5(0, 0, 1.25), 26, 5.6)
ck(1660, W5(-1.2, -2.5, 1.6), W5(0, 0, 1.3), 28, 5.6)
ck(1699, W5(0.6, -2.4, 1.55), W5(0, 0, 1.35), 30, 5.6)
# =====================================================================================================
# SHOT 9  f1700-1834  the crosswalk panel slides in and stops; lime outline; push through it
MEM = DR['panel_mem']; MEMB = DR['mem_border'].node_tree.nodes['E'].inputs['Strength']
for f, p in ((1, W5(4.5, 2.2, 1.55)), (1700, W5(4.5, 2.2, 1.55)), (1712, W5(1.6, 0.9, 1.55)), (1730, W5(1.05, 0.55, 1.55)), (1834, W5(1.0, 0.5, 1.56))):
    MEM.location = p; MEM.keyframe_insert('location', frame=f)
MEM.rotation_euler = (0, 0, math.atan2(-1.0, 0.5))           # faces DAD (front = -Y local -> toward -X+... )
DAD.stance(1700, *W5(0, 0)[:2], 0, 25)
DAD.body(1700, lean=0, pitch=0, yaw=0); DAD.body(1720, lean=4, pitch=2, yaw=4); DAD.body(1760, lean=12, pitch=4, yaw=6); DAD.body(1800, lean=14, pitch=2, yaw=4)
DAD.fb(1700, 'confused', 6); DAD.fb(1720, 'squint', 8); DAD.fb(1760, 'focus', 8); DAD.fb(1800, 'eyeswide', 6); DAD.fb(1815, 'panic', 8)
for side, sg in (('R', -1), ('L', 1)):
    idle(DAD, 1834)
ev_key(MEMB, 1, 0.0); ev_key(MEMB, 1789, 0.0); ev_key(MEMB, 1793, 14.0)
memc = W5(1.0, 0.5, 1.56)
ck(1700, at_eyes(DAD, -0.9, 0.55, 0.15, 1700), memc, 28, 5.6)                                  # over his shoulder
ck(1745, at_eyes(DAD, -0.75, 0.42, 0.12, 1745), memc, 30, 5.6)
ck(1746, at_eyes(DAD, 0.55, -0.30, 0.0, 1770), eyes_of(DAD), 50, 2.8)                          # squint, recognition flicker
ck(1805, at_eyes(DAD, 0.48, -0.26, 0.0, 1805), eyes_of(DAD), 54, 2.8)
ck(1806, at_eyes(DAD, -0.25, 0.22, 0.05, 1810), memc, 34, 8)                                   # push past his cheek into the panel
ck(1834, memc + (W5(0, 0, 1.56) - memc).normalized() * 0.55, memc, 30, 8)
# =====================================================================================================
# SHOT 10  f1835-2036  driver POV (memory), phone, brake, flare; aftermath on the asphalt
POV = bpy.data.objects.new('CarPOV', None); C_PROP.objects.link(POV)
for f, x in ((1835, -34.0), (1880, -21.0), (1905, -12.5), (1918, -8.6), (1928, -7.2), (1936, -7.0)):
    POV.location = W3(x, -1.9, 0); POV.keyframe_insert('location', frame=f)
for fc in iter_fcurves(POV.animation_data.action):
    for k_ in fc.keyframe_points: k_.interpolation = 'BEZIER'
# interior: dash, wheel rim (bottom of frame), phone on its mount, A-pillars, glossy black hood
dark = mat_basic('DashLeather', '#8A7C70', rough=0.55); blackg = mat_basic('HoodBlack', '#2C3440', rough=0.12, coat=1.0)
_pl = S.area('POVFill', (0, 0, 0), (1, 0, 0), 120, 1.0, '#FFF3E4', C_PROP); _pl.parent = POV; _pl.location = (0.1, 0, 1.6); _pl.rotation_euler = (0, math.radians(-60), 0)
def podd(name, loc, size, mat, bev=0.02):
    b = S.box(name, (0, 0, 0), size, mat, C_PROP, bev); b.parent = POV; b.location = loc; return b
podd('Dash', (0.62, 0, 0.88), (0.42, 1.6, 0.12), dark)
hood = podd('Hood', (1.75, 0, 0.82), (1.9, 1.7, 0.06), blackg, 0.06); hood.rotation_euler = (0, math.radians(-6), 0)
for s_ in (-1, 1):
    ap = podd(f'APillar{s_}', (0.75, s_ * 0.78, 1.32), (0.08, 0.08, 0.75), dark, 0.02); ap.rotation_euler = (0, math.radians(-38), 0)
podd('Roofline', (0.48, 0, 1.62), (0.2, 1.6, 0.05), dark, 0.01)
bpy.ops.mesh.primitive_torus_add(major_radius=0.19, minor_radius=0.018, location=(0, 0, 0)); whl = bpy.context.active_object; whl.name = 'Wheel'; link_to(whl, C_PROP)
whl.data.materials.append(dark); whl.parent = POV; whl.location = (0.40, 0.37, 0.93); whl.scale = (0.85, 0.85, 0.85); whl.rotation_euler = (0, math.radians(-65), 0)
ph_ = podd('Phone', (0.52, 0.06, 1.02), (0.012, 0.075, 0.15), mat_basic('PhoneBody', '#15171A', rough=0.2), 0.006); ph_.rotation_euler = (0, math.radians(-20), 0)
phs = S.plane_uv('PhoneScreen', 0.068, 0.14, C_PROP); phs.data.materials.append(S.img_mat('PhoneScreenM', U('phone_market.png'), 2.2)); phs.parent = ph_
phs.location = (-0.0065, 0, 0); phs.rotation_euler = (0, 0, math.radians(-90))
POV_PARTS = [o for o in C_PROP.objects if o.parent == POV] + [phs]
for o in POV_PARTS: show_ranges(o, [(1835, 1936)])
CAR = ST['car']; PARK = ST.get('car_parked')
if CAR:
    CAR.location = W3(-5.1, -1.9, 0); show_ranges(CAR, [(1937, 2119)])
if PARK: show_ranges(PARK, [(2960, 3065)])
def drv(f, d=(0, 0, 0)): sc.frame_set(f); return POV.matrix_world @ V((0.05, 0.37, 1.30)) + V(d)
ck(1835, lambda f: drv(f), lambda f: drv(f, (6, -0.1, -0.35)), 22, 8)
ck(1858, lambda f: drv(f), lambda f: drv(f, (6, -0.1, -0.4)), 22, 8)
ck(1880, lambda f: drv(f), lambda f: POV.matrix_world @ V((0.52, 0.06, 1.06)), 30, 8)          # eyes drop to the phone
ck(1898, lambda f: drv(f), lambda f: POV.matrix_world @ V((0.52, 0.06, 1.07)), 32, 8)
ck(1904, lambda f: drv(f), lambda f: drv(f, (6, -0.2, -0.45)), 22, 8)                          # snap up: crossing + WALK
ck(1936, lambda f: drv(f, (0.0, 0, 0.02)), lambda f: drv(f, (6, -0.3, -0.55)), 22, 8)
RBP = ST['road_bp']; RSP = ST['road_star_pivot']; RST = ST['road_star']
RBP.location = W3(0.5, -1.22, 0.3); RBP.rotation_euler = (0, math.radians(90), math.radians(30)); vl.update()
_bz = min((RBP.matrix_world @ V(b)).z for b in RBP.bound_box); RBP.location.z -= _bz - 0.002
for _o in (RBP, RST): show_ranges(_o, [(1937, 2119)])
for f in range(1937, 2120, 6):
    RSP.rotation_euler = (0, math.radians(14 * math.sin((f - 1937) / 9.0) * math.exp(-(f - 1937) / 120)), 0); RSP.keyframe_insert('rotation_euler', frame=f)
ck(1937, W3(1.25, -2.35, 0.38), W3(0.3, -1.5, 0.08), 36, 11)                                     # low on the asphalt, push to the backpack
ck(2000, W3(0.95, -2.15, 0.34), W3(0.27, -1.53, 0.08), 40, 11)
ck(2036, W3(0.78, -2.05, 0.32), W3(0.26, -1.55, 0.08), 44, 11)
# =====================================================================================================
# SHOT 11  f2037-2119 crane up from the plate; f2120-2371 dream: card flips -> SOURCE: VICTOR CROWE, PAID, RECIPIENT
ck(2037, W3(-1.5, -2.6, 0.45), W3(-2.65, -1.9, 0.45), 34, 11)                                    # plate CROWE 1
ck(2080, W3(-1.9, -2.6, 1.4), W3(-3.2, -1.9, 0.7), 32, 11)
ck(2119, W3(-2.5, -2.3, 2.6), W3(-4.5, -1.9, 0.6), 30, 11)                                       # over the glossy hood
for f, p in ((2120, W5(0, 1.25, 1.56)), (2371, W5(0, 1.25, 1.56))):
    MEM.location = p; MEM.keyframe_insert('location', frame=f)
rk = MEM.rotation_euler.copy()
MEM.rotation_euler = (0, 0, math.radians(0)); MEM.keyframe_insert('rotation_euler', frame=2120)
MEM.rotation_euler = rk; MEM.keyframe_insert('rotation_euler', frame=1700)
for f, sx in ((2120, 1.0), (2165, 1.0), (2170, 0.02), (2175, 1.0)):
    MEM.scale = (sx, 1, 1); MEM.keyframe_insert('scale', frame=f)
MEM.scale = (1, 1, 1); MEM.keyframe_insert('scale', frame=1)
DAD.body(2120, lean=2, pitch=0); DAD.body(2160, lean=4, pitch=2, yaw=3)
DAD.body(2200, lean=-6, pitch=-4); DAD.body(2260, lean=-4, pitch=0, yaw=-4); DAD.body(2320, lean=2, pitch=6); DAD.body(2371, lean=2, pitch=4)
for side, sg in (('R', -1), ('L', 1)):
    idle(DAD, 2120, 'relaxed')
    idle(DAD, 2371)
DAD.fb(2120, 'confused', 6); DAD.fb(2140, 'frown_s', 8); DAD.fb(2175, 'focus', 6); DAD.fb(2200, 'jawdrop', 5); DAD.fb(2230, 'horror', 8)
DAD.fb(2260, 'panic2', 8); DAD.fb(2290, 'confused', 8); DAD.fb(2320, 'horror', 6); DAD.fb(2350, 'despair', 8)
DAD.blink(2150, 2250, 2340)
ck(2120, W5(-0.2, -2.4, 1.75), W5(0, 0.6, 1.5), 26, 5.6)                                        # pull-out reveal: him + the card
ck(2180, W5(0.3, -1.85, 1.7), W5(0, 0.7, 1.52), 28, 5.6)
ck(2181, at_eyes(DAD, 0.62, 0.22, 0.0, 2200), eyes_of(DAD), 48, 2.8)                            # push on his face, card soft behind
ck(2299, at_eyes(DAD, 0.45, 0.16, 0.0, 2290), eyes_of(DAD), 54, 2.8)
ck(2300, W5(0.25, 0.15, 1.6), W5(0.12, 1.25, 1.56), 38, 8)                                       # the card text
ck(2371, W5(0.18, 0.35, 1.58), W5(0.15, 1.25, 1.53), 42, 8)
# =====================================================================================================
# SHOT 12  f2372-2595 wakes; match-move to the star; cups it from below
SP = HO['star_pivot']; STAR = HO['star']
DAD.legs(2372, 'sit'); DAD.legs(2639, 'sit')
DAD.body(2372, lean=-12, pitch=18, tilt=12); DAD.body(2380, lean=2, pitch=-8, tilt=0); DAD.body(2400, lean=0, pitch=-2); DAD.body(2440, lean=6, pitch=8, yaw=-14)
DAD.body(2480, lean=22, pitch=14, yaw=-18); DAD.body(2520, lean=24, pitch=8, yaw=-16); DAD.body(2560, lean=24, pitch=4, yaw=-14); DAD.body(2595, lean=22, pitch=6, yaw=-14)
for side, sg in (('R', -1), ('L', 1)):
    DAD.handL(side, 2372, (0.28, sg * 0.13, 0.62 - SEAT_H), (1, -sg * 0.3, -0.1), (0, 0, -1)); DAD.grip(2372, side, 'relaxed')
    DAD.handL(side, 2380, (0.18, sg * 0.27, 0.66 - SEAT_H), (1, 0, -0.1), (0, 0, -1)); DAD.grip(2380, side, 'flat')        # push on the armrests
DAD.handL('L', 2420, (0.26, 0.14, 0.62 - SEAT_H), (1, -0.3, -0.1), (0, 0, -1)); DAD.grip(2420, 'L', 'relaxed')
DAD.handL('L', 2639, (0.30, 0.12, 0.62 - SEAT_H), (1, -0.3, -0.1), (0, 0, -1))
sc.frame_set(1); vl.update(); starw = STAR.matrix_world.translation.copy()
DAD.handL('R', 2440, (0.30, -0.14, 0.64 - SEAT_H), (1, 0.3, -0.1), (0, 0, -1)); DAD.grip(2440, 'R', 'relaxed')
DAD.hand('R', 2482, starw + V((0.0, -0.07, -0.075)), V((0.15, 1, 0.15)), V((0, 0, 1))); DAD.grip(2482, 'R', 'cup')       # palm under the star
DAD.hand('R', 2600, starw + V((0.0, -0.07, -0.070)), V((0.15, 1, 0.15)), V((0, 0, 1))); DAD.grip(2600, 'R', 'cup')
DAD.hand('R', 2625, starw + V((0.08, -0.22, -0.2)), V((0.2, 1, -0.3)), V((0, 0, -1))); DAD.grip(2625, 'R', 'relaxed')
DAD.handL('R', 2639, (0.30, -0.12, 0.62 - SEAT_H), (1, 0.3, -0.1), (0, 0, -1))
for f in range(1, FEND, 8):
    if 2482 <= f <= 2600: a = 2.0 * math.sin(f / 17.0)
    elif 2600 < f < 2700: a = 10 * math.sin((f - 2600) / 7.0) * math.exp(-(f - 2600) / 40.0)
    else: a = 3.0 * math.sin(f / 31.0)
    SP.rotation_euler = (math.radians(a), math.radians(a * 0.4), 0); SP.keyframe_insert('rotation_euler', frame=f)
DAD.fb(2372, 'sigh', 2); DAD.fb(2380, 'flinch', 4); DAD.fb(2395, 'panic', 6); DAD.fb(2430, 'confused', 8); DAD.fb(2460, 'eyeswide', 6)
DAD.fb(2490, 'horror', 8); DAD.fb(2520, 'sad_s', 8); DAD.fb(2540, 'sad_peak', 6); DAD.fb(2570, 'despair', 8)
DAD.blink(2410, 2505, 2585)
for f, v in ((2372, 0.85), (2378, 0.0)):
    for k_ in ('blink_L', 'blink_R'): kb[k_].value = v; kb[k_].keyframe_insert('value', frame=f)
ck(2372, at_eyes(DAD, 0.85, 0.35, 0.05, 2385), eyes_of(DAD), 40, 4)
ck(2429, at_eyes(DAD, 0.80, 0.30, 0.04, 2425), eyes_of(DAD), 42, 4)
ck(2430, starw + V((-0.5, -0.32, 0.1)), starw, 50, 11)                                           # match-move: star in the same screen spot
ck(2470, starw + V((-0.46, -0.3, 0.1)), starw, 52, 11)
ck(2471, starw + V((-0.55, -0.35, 0.15)), starw + V((0, 0, -0.02)), 45, 11)                         # 2-shot: star sharp, his face behind
ck(2519, starw + V((-0.52, -0.33, 0.16)), starw, 48, 11)
ck(2520, starw + V((-0.6, -0.45, 0.5)), eyes_of(DAD), 34, 4)                                       # rack to his face
ck(2595, starw + V((-0.62, -0.5, 0.55)), eyes_of(DAD), 36, 4)
# =====================================================================================================
# SHOT 13  f2596-2908  the replay panel; the PAID stamp; he stands, rage builds
states(HO['clip_m'], [(1, 'invoice.png'), (2650, 'invoice_paid.png')])
REPLAY = S.plane_uv('ReplayPanel', 0.8, 0.5, C_PROP); REPLAY_M = S.img_mat('ReplayM', U('dcard_0.png'), 1.5); REPLAY.data.materials.append(REPLAY_M)
RB = S.frame_border('ReplayBorder', 0.8, 0.5, '#3CE6FF', C_PROP, 0.03, 8.0); RB.parent = REPLAY; RB.location = (0, 0.004, 0)
ER = S.plane_uv('ErasedBar', 0.8, 0.116, C_PROP); ER.data.materials.append(S.img_mat('ErasedM', U('erased.png'), 2.0)); ER.parent = REPLAY; ER.location = (0, -0.004, -0.33)
REPLAY.location = W2(0.25, -1.35, 1.75); S.face_dir(REPLAY, (-0.6, -1, 0))
for o in (REPLAY, RB, ER): show_ranges(o, [(2600, 2908)])
keyv(REPLAY, 'scale', 2600, (0.05, 0.05, 0.05)); keyv(REPLAY, 'scale', 2608, (1.08, 1.08, 1.08)); keyv(REPLAY, 'scale', 2613, (1, 1, 1))
show_ranges(ER, [(2700, 2908)])
# stand up 2640-2720: hips rise from the seat, feet planted
for f, z, kind in ((2639, SEAT_H, 'sit'), (2660, SEAT_H + 0.02, 'sit'), (2690, 0.0, 'stand'), (2720, 0.0, 'stand')):
    DAD.stance(f, *W2(-0.72, -0.95 if kind == 'sit' else -0.82)[:2], z, 90 + (0 if f < 2690 else 15))
DAD.legs(2660, 'sit'); DAD.legs(2676, 'stool'); DAD.legs(2690, 'stand'); DAD.legs(2908, 'stand')
DAD.body(2640, lean=24, pitch=0, yaw=-8); DAD.body(2660, lean=34, pitch=-12, yaw=0); DAD.body(2690, lean=10, pitch=-6, yaw=10); DAD.body(2720, lean=2, pitch=-4, yaw=18)
DAD.body(2780, lean=4, pitch=4, yaw=22); DAD.body(2860, lean=8, pitch=8, yaw=12); DAD.body(2908, lean=6, pitch=2, yaw=-20)
DAD.handL('L', 2650, (0.38, 0.12, 0.55), (1, -0.1, -0.4), (0, 0, -1)); DAD.grip(2650, 'L', 'flat')           # hands push off the thighs
DAD.handL('R', 2650, (0.38, -0.12, 0.55), (1, 0.1, -0.4), (0, 0, -1)); DAD.grip(2650, 'R', 'flat')
for side, sg in (('R', -1), ('L', 1)):
    idle(DAD, 2700, 'relaxed')
    idle(DAD, 2860, 'fist')
    idle(DAD, 2908)
DAD.fb(2600, 'despair', 8); DAD.fb(2640, 'frown_s', 8); DAD.fb(2700, 'angry_s', 8); DAD.fb(2740, 'frown_s', 8); DAD.fb(2780, 'angry_peak', 8)
DAD.fb(2820, 'stubborn_peak', 8); DAD.fb(2860, 'angry_peak', 6); DAD.fb(2890, 'stubborn_peak', 8)
DAD.blink(2630, 2752, 2830)
clipc = HO['clip_c']
ck(2596, W2(0.6, -2.05, 1.5), eyes_of(DAD, (0, 0, 0.1)), 30, 5.6)                                 # arc: DAD + replay panel
ck(2660, W2(0.75, -1.9, 1.6), eyes_of(DAD, (0, 0, 0.15)), 30, 5.6)
ck(2661, clipc + V((-0.35, -0.3, 0.32)), clipc, 45, 11)                                            # PAID — SPONSOR: V. CROWE
ck(2705, clipc + V((-0.3, -0.25, 0.3)), clipc, 48, 11)
ck(2706, W2(0.9, -2.15, 1.6), eyes_of(DAD, (0, 0, 0.05)), 32, 4)
ck(2780, W2(0.5, -2.3, 1.62), eyes_of(DAD), 36, 4)
ck(2781, at_eyes(DAD, 0.62, -0.28, 0.0, 2800), eyes_of(DAD), 50, 2.8)                              # push on the clenched face
ck(2908, at_eyes(DAD, 0.45, -0.20, 0.0, 2890), eyes_of(DAD), 56, 2.8)
# =====================================================================================================
# SHOT 14  f2909-3065  strides out -> street run -> revolving door
DAD.walk_cycle(2909, 2952, 'walk', 2.2)
idle(DAD, 2952); idle(DAD, 2960); DAD.legs(2953, 'stand'); DAD.walk_cycle(2960, 3036, 'stride', 2.8); DAD.legs(3037, 'stand'); DAD.legs(3065, 'stand')
for f in range(2909, 2953, 10): DAD.body(f, lean=10, pitch=0, yaw=0, twist=6 * math.sin(f / 5.0))
for f in range(2960, 3037, 8): DAD.body(f, lean=16, pitch=-4, yaw=0, twist=10 * math.sin(f / 4.0))
DAD.body(3040, lean=10, pitch=-2, yaw=-10); DAD.body(3065, lean=8, pitch=0)
for f in range(2909, 2953, 8):
    s_ = math.sin((f - 2909) / 60 * 2.2 * math.pi)
    DAD.handL('R', f, (0.06 + 0.12 * s_, -0.22, 0.84), (0.3 * s_, 0.05, -1), (-0.2, 1, 0), pk='back'); DAD.handL('L', f, (0.06 - 0.12 * s_, 0.22, 0.84), (-0.3 * s_, -0.05, -1), (-0.2, -1, 0), pk='back')
for f in range(2960, 3036, 6):
    s_ = math.sin((f - 2960) / 60 * 2.8 * math.pi)
    DAD.handL('R', f, (0.1 + 0.2 * s_, -0.22, 0.95), (0.7 * s_, 0, -0.8), (0, 1, 0), pk='back'); DAD.grip(f, 'R', 'fist')
    DAD.handL('L', f, (0.1 - 0.2 * s_, 0.22, 0.95), (-0.7 * s_, 0, -0.8), (0, -1, 0), pk='back'); DAD.grip(f, 'L', 'fist')
DAD.hand('R', 3042, ST['door_bar'] + V((0, -0.045, 0.0)), V((0, 0.1, 1)), V((0, 1, 0))); DAD.grip(3040, 'R', 'flat')     # palm on the push bar
DAD.hand('R', 3065, ST['door_bar'] + V((0.25, -0.0, 0.0)), V((0, 0.1, 1)), V((0, 1, 0)))
DAD.handL('L', 3042, (0.05, 0.215, 0.80), (0.05, -0.05, -1), (-0.2, -1, 0), pk='back'); DAD.grip(3042, 'L', 'relaxed')
DOOR = ST['door']
keyv(DOOR, 'rotation_euler', 1, (0, 0, 0)); keyv(DOOR, 'rotation_euler', 3043, (0, 0, 0)); keyv(DOOR, 'rotation_euler', 3065, (0, 0, math.radians(-38)))
DAD.fb(2909, 'angry_s', 6); DAD.fb(2950, 'stubborn_peak', 8); DAD.fb(2990, 'angry_peak', 8); DAD.fb(3030, 'shout', 6)
ck(2909, W2(-2.55, -1.55, 1.05), eyes_of(DAD, (0, 0, -0.35)), 28, 4)                              # hip-height follow toward camera
ck(2952, W2(-2.7, -1.6, 1.05), eyes_of(DAD, (0, 0, -0.35)), 30, 4)
ck(2953, lambda f: DAD.W(f, 0.2, -2.1, 1.2), eyes_of(DAD, (0, 0, -0.25)), 30, 4)      # side tracking along the run
ck(3000, lambda f: DAD.W(f, 0.5, -2.2, 1.25), eyes_of(DAD, (0, 0, -0.25)), 30, 4)
ck(3036, lambda f: DAD.W(f, 0.9, -2.0, 1.3), eyes_of(DAD, (0, 0, -0.2)), 30, 4)
ck(3037, ST['door_bar'] + V((-1.9, -2.6, 0.55)), ST['door_bar'] + V((0, 0, 0.25)), 28, 5.6)          # the door glass wipes the lens
ck(3065, ST['door_bar'] + V((-1.5, -2.1, 0.6)), ST['door_bar'] + V((0.1, 0.1, 0.3)), 28, 5.6)
# =====================================================================================================
# SHOT 15  f3066-3267  bursts in, stops on the ring, points; Victor swivels and smiles
CHV = PE['chair']
if CHV:
    keyv(CHV, 'rotation_euler', 1, (0, 0, math.radians(180))); keyv(CHV, 'rotation_euler', 3168, (0, 0, math.radians(180)))
    for f, yaw in ((3176, 60), (3184, 10), (3192, -45), (3200, -82), (3206, -90)): keyv(CHV, 'rotation_euler', f, (0, 0, math.radians(yaw + 90)))
DAD.walk_cycle(3066, 3092, 'stride', 2.6); DAD.legs(3093, 'stand'); DAD.legs(FEND, 'stand')
for f in range(3066, 3093, 8): DAD.body(f, lean=14, pitch=-4, twist=8 * math.sin(f / 4.0))
DAD.body(3096, lean=6, pitch=-4); DAD.body(3120, lean=10, pitch=-6, yaw=4); DAD.body(3160, lean=8, pitch=-4, yaw=2); DAD.body(3220, lean=0, pitch=-2, yaw=0, tilt=6)
DAD.body(3267, lean=-2, pitch=0)
for side, sg in (('R', -1), ('L', 1)):
    DAD.handL(side, 3066, (0.1, sg * 0.22, 0.95), (0.5, 0, -0.8), (0, -sg, 0), pk='back'); DAD.grip(3066, side, 'fist')
DAD.handL('L', 3096, (0.05, 0.215, 0.80), (0.05, -0.05, -1), (-0.2, -1, 0), pk='back'); DAD.grip(3096, 'L', 'fist'); DAD.handL('L', 3424, (0.05, 0.215, 0.80), (0.05, -0.05, -1), (-0.2, -1, 0), pk='back')
vicp = W4(0.4, 2.52, 1.1)
DAD.handL('R', 3100, (0.18, -0.26, 1.0), (0.6, 0, -0.6), (0, 1, 0)); DAD.grip(3100, 'R', 'fist')
def point_at(f, tgt):
    sh = DAD.W(f, 0.0, -0.2, 1.42); d = (tgt - sh).normalized(); return sh + d * 0.52, d
for f in (3118, 3200):
    p, d = point_at(f, vicp); DAD.hand('R', f, p, d, V((0, 0, -1))); DAD.grip(f, 'R', 'point')
DAD.handL('R', 3232, (0.1, -0.22, 0.84), (0.2, 0.05, -1), (-0.2, 1, 0), pk='back'); DAD.grip(3232, 'R', 'relaxed'); DAD.handL('R', 3424, (0.05, -0.215, 0.80), (0.05, 0.05, -1), (-0.2, 1, 0), pk='back')
DAD.fb(3066, 'angry_s', 4); DAD.fb(3092, 'shout_O', 6); DAD.fb(3120, 'shout', 6); DAD.fb(3150, 'angry_peak', 8); DAD.fb(3200, 'angry_s', 8); DAD.fb(3222, 'confused', 8); DAD.fb(3250, 'frown_s', 8)
VIC.body(3066, lean=-10, pitch=-4); VIC.body(3170, lean=-10, pitch=-2); VIC.body(3206, lean=-12, pitch=-6, tilt=4); VIC.body(3267, lean=-12, pitch=-5, yaw=-3)
VIC.fb(3066, 'calm', 4); VIC.fb(3190, 'vic_smile', 10); VIC.fb(3240, 'vic_smile2', 10); VIC.fb(3300, 'vic_smile', 12)
VIC.blink(3150, 3260, 3390, 3520, 3640)
ck(3066, W4(0.7, -1.2, 1.5), eyes_of(DAD, (0, 0, -0.1)), 26, 4)                                     # whip-follow him in
ck(3096, W4(0.55, 0.3, 1.55), eyes_of(DAD, (0, 0, -0.05)), 30, 4)
ck(3097, W4(-0.55, -1.75, 1.62), vicp + V((0, 0, 0.25)), 30, 5.6)                                    # over the pointing shoulder: both
ck(3168, W4(-0.45, -1.6, 1.6), vicp + V((0, 0, 0.25)), 32, 5.6)
ck(3169, eyes_of(VIC, (0.15, -1.1, 0.0)), eyes_of(VIC), 40, 2.8)                                     # push on the smile
ck(3267, eyes_of(VIC, (0.1, -0.7, 0.0)), eyes_of(VIC), 50, 2.8)
# =====================================================================================================
# SHOT 16  f3268-3424  rack to the display (PURCHASED); the ring lights; he looks down, feet held
states(PE['display'], [(1, 'display_0.png'), (3300, 'display_1.png'), (3312, 'display_2.png'), (3430, 'display_3.png'), (3520, 'display_4.png')])
RM = PE['ring_m'].node_tree.nodes['Principled BSDF']; DM = PE['disc_m'].node_tree.nodes['Principled BSDF']
ev_key(RM.inputs['Emission Strength'], 1, 0.0); ev_key(RM.inputs['Emission Strength'], 3358, 0.0); ev_key(RM.inputs['Emission Strength'], 3366, 14.0)
for f in range(3370, FEND, 14): ev_key(RM.inputs['Emission Strength'], f, 10.0 if (f // 14) % 2 else 16.0)
ev_key(DM.inputs['Emission Strength'], 1, 0.0); ev_key(DM.inputs['Emission Strength'], 3528, 0.0); ev_key(DM.inputs['Emission Strength'], 3560, 3.0); ev_key(DM.inputs['Emission Strength'], FEND, 4.0)
DAD.body(3268, lean=0, pitch=0); DAD.body(3330, lean=2, pitch=6, yaw=-20); DAD.body(3366, lean=14, pitch=34); DAD.body(3384, lean=-12, pitch=24); DAD.body(3400, lean=-8, pitch=10)
DAD.body(3424, lean=-4, pitch=0)
DAD.fb(3268, 'confused', 6); DAD.fb(3300, 'eyeswide', 6); DAD.fb(3364, 'panic', 6); DAD.fb(3382, 'horror', 6); DAD.fb(3405, 'panic2', 8)
dispc = PE['display_c']
ck(3268, eyes_of(VIC, (0.12, 0.45, 0.10)), dispc + V((0, 0, 0)), 34, 2.8)                              # past Victor's shoulder to the display
ck(3300, eyes_of(VIC, (0.15, 0.40, 0.12)), dispc, 40, 8)
ck(3338, eyes_of(VIC, (0.15, 0.36, 0.12)), dispc, 44, 8)
ck(3339, W4(0.9, -0.1, 1.25), PE['ring_c'] + V((0, 0, 0.1)), 26, 5.6)                                 # tilt down to the ring at his feet
ck(3384, W4(0.75, 0.05, 0.85), PE['ring_c'] + V((0, 0, 0.15)), 26, 5.6)
ck(3385, W4(0.6, 0.15, 1.45), eyes_of(DAD), 36, 2.8)                                                    # back up to his face
ck(3424, W4(0.5, 0.05, 1.55), eyes_of(DAD), 40, 2.8)
# =====================================================================================================
# SHOT 17  f3425-3715  RECIPIENT: SAM KOVAC; red glow climbs him; final 2-shot with the logo etched on the glass
AURA = S.cyl('Aura', W4(0, -0.9, 1.0), 0.58, 2.0, bpy.data.materials.new('AuraM'), C_PROP, 48)
am = AURA.data.materials[0]; am.use_nodes = True; N = am.node_tree.nodes; Lk = am.node_tree.links; N.remove(N['Principled BSDF'])
tc = N.new('ShaderNodeTexCoord'); sx = N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Generated'], sx.inputs[0])
hv = N.new('ShaderNodeValue'); hv.name = 'AURA_H'; hv.outputs[0].default_value = 0.0
sub = N.new('ShaderNodeMath'); sub.operation = 'SUBTRACT'; Lk.new(hv.outputs[0], sub.inputs[0]); Lk.new(sx.outputs['Z'], sub.inputs[1])
mr = N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.25; Lk.new(sub.outputs[0], mr.inputs['Value'])
fz = N.new('ShaderNodeMapRange'); fz.inputs['From Min'].default_value = 0.0; fz.inputs['From Max'].default_value = 1.0; fz.inputs['To Min'].default_value = 0.55; fz.inputs['To Max'].default_value = 0.0; Lk.new(sx.outputs['Z'], fz.inputs['Value'])
mu = N.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; Lk.new(mr.outputs['Result'], mu.inputs[0]); Lk.new(fz.outputs['Result'], mu.inputs[1])
e = N.new('ShaderNodeEmission'); e.inputs[0].default_value = (*srgb('#FF2A3A'), 1); e.inputs[1].default_value = 6.0
tr = N.new('ShaderNodeBsdfTransparent'); mx = N.new('ShaderNodeMixShader'); Lk.new(mu.outputs[0], mx.inputs[0]); Lk.new(tr.outputs[0], mx.inputs[1]); Lk.new(e.outputs[0], mx.inputs[2])
Lk.new(mx.outputs[0], N['Material Output'].inputs['Surface']); AURA.visible_shadow = False
for p_ in AURA.data.polygons:
    if abs(p_.normal.z) > 0.9: p_.material_index = 0
bpy.context.view_layer.objects.active = AURA
bm = _bm.new(); bm.from_mesh(AURA.data); _bm.ops.delete(bm, geom=[f_ for f_ in bm.faces if abs(f_.normal.z) > 0.9], context='FACES'); bm.to_mesh(AURA.data); bm.free()
ah = hv.outputs[0]; ev_key(ah, 1, 0.0); ev_key(ah, 3528, 0.0); ev_key(ah, 3640, 1.05); ev_key(ah, FEND, 1.1)
show_ranges(AURA, [(3528, FEND)])
DAD.body(3425, lean=-4, pitch=-2); DAD.body(3470, lean=-2, pitch=4, yaw=-10); DAD.body(3520, lean=-6, pitch=-4, yaw=-16); DAD.body(3560, lean=-2, pitch=10, tilt=-6)
DAD.body(3620, lean=2, pitch=6, yaw=4); DAD.body(3680, lean=0, pitch=4, yaw=2); DAD.body(FEND, lean=0, pitch=5)
for side, sg in (('R', -1), ('L', 1)):
    idle(DAD, 3440, 'relaxed')
    idle(DAD, FEND)
DAD.fb(3425, 'horror', 6); DAD.fb(3460, 'panic', 8); DAD.fb(3500, 'sad_peak', 8); DAD.fb(3530, 'despair', 8); DAD.fb(3560, 'horror', 6)
DAD.fb(3590, 'sad_peak', 8); DAD.fb(3620, 'sigh', 12); DAD.fb(3660, 'sad_s', 14)
DAD.blink(3470, 3585, 3690)
VIC.fb(3420, 'vic_smile', 12); VIC.fb(3560, 'vic_smile2', 14); VIC.fb(3620, 'vic_smile', 14)
ck(3425, at_eyes(DAD, 1.2, -0.25, -0.05, 3430), eyes_of(DAD), 36, 2.8)                               # slow push on him
ck(3518, at_eyes(DAD, 0.85, -0.18, -0.02, 3510), eyes_of(DAD), 42, 2.8)
ck(3519, W4(-0.1, 3.82, 1.5), W4(0.12, -1.6, 1.65), 24, 8)                                           # final 2-shot over Victor
ck(3640, W4(-0.14, 3.8, 1.5), W4(0.1, -1.8, 1.7), 24, 8)
ck(FEND, W4(-0.16, 3.72, 1.5), W4(0.1, -1.9, 1.72), 25, 8)
# =====================================================================================================
DAD.finalize(); VIC.finalize()
vl.update()
# headset follow-ups need the baked rigs
def place_headset(hs, act, f_land, f_from, f_to, z_up=1.1):
    land = crown(act, f_land); hs.location = land + V((0, 0, z_up)); hs.keyframe_insert('location', frame=f_from)
    hs.location = land; hs.keyframe_insert('location', frame=f_to)
place_headset(HS_S, VIC, 380, 345, 376)
hs_land = crown(DAD, 1276)
HS_R.location = hs_land + V((0, 0, 1.1)); HS_R.keyframe_insert('location', frame=1)
HS_R.location = hs_land; HS_R.keyframe_insert('location', frame=1273); HS_R.keyframe_insert('location', frame=1278)
HS_R.location = hs_land + V((0, 0, 0.9)); HS_R.keyframe_insert('location', frame=1302)
# wristband follows the left hand bone (rigid) from 1274 to the end
sc.frame_set(1274); vl.update()
Mh = FRIG.matrix_world @ FRIG.pose.bones[P_ + 'LeftHand'].matrix
WB.matrix_world = Mh @ Matrix.Translation((0, -0.01, 0)) @ Matrix.Rotation(math.radians(90), 4, 'X')
child_of(WB, FRIG, 'LeftHand', 1274); show_ranges(WB, [(1274, FEND)])
# stylus: in the right fist 1033-1146, back in its cradle after
child_of(STY, FRIG, 'RightHand', 1033, 1146)
# ticket follows the right hand from the pinch, hidden at 1000
sc.frame_set(806); vl.update(); child_of(TK, FRIG, 'RightHand', 806); show_ranges(TK, [(1, 999)])
print('PERF_DONE', len(CAMQ))
